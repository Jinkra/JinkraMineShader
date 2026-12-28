"""Blender UI for the generic shaderpack settings model.

The module is intentionally isolated from the add-on's main panel.  ``CLASSES`` can
be appended to the root registration tuple, and ``register_scene_properties`` /
``unregister_scene_properties`` install the one collection used by the UI.
"""

from __future__ import annotations

import json
from pathlib import Path
import time
from typing import Any

import bpy
from bpy.props import BoolProperty, CollectionProperty, EnumProperty, FloatProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup

from .parser import ShaderPack, ShaderPackError, parse_shaderpack
from .shader_settings import (
    CONTROL_CHOICE,
    CONTROL_READ_ONLY,
    CONTROL_SLIDER,
    CONTROL_TOGGLE,
    build_settings_model,
    dumps_overrides,
    loads_overrides,
    profile_overrides,
)


COLLECTION_ATTR = "mcsp_shader_option_values"
OVERRIDES_KEY = "mcsp_shader_overrides_json"
OVERRIDES_SOURCE_KEY = "mcsp_shader_overrides_source"
OPTIONS_SIGNATURE_KEY = "mcsp_shader_options_signature"
CURRENT_SCREEN_KEY = "mcsp_shader_settings_screen"
SCREEN_STACK_KEY = "mcsp_shader_settings_stack"
DIRTY_KEY = "mcsp_shader_settings_dirty"

_PACK_CACHE: dict[str, tuple[str, ShaderPack]] = {}
_SIGNATURE_CACHE: dict[str, tuple[float, str]] = {}


def _json_value(payload: str, fallback: Any = None) -> Any:
    try:
        return json.loads(payload)
    except (TypeError, json.JSONDecodeError):
        return fallback


def _enum_items(item, _context):
    choices = _json_value(getattr(item, "choices_json", "[]"), [])
    labels = _json_value(getattr(item, "choice_labels_json", "[]"), [])
    if not choices:
        return [("0", "不可用", "光影包没有声明这个选项的可选值")]
    return [
        (
            str(index),
            str(labels[index]) if index < len(labels) else str(value),
            f"把 {getattr(item, 'label', item.option_name)} 设为 {value}",
        )
        for index, value in enumerate(choices)
    ]


def _item_value(item) -> object:
    if item.control == CONTROL_TOGGLE:
        return bool(item.bool_value)
    choices = _json_value(item.choices_json, [])
    if not choices:
        return _json_value(item.default_json)
    if item.control == CONTROL_SLIDER:
        index = round(max(0.0, min(1.0, item.slider_position)) * (len(choices) - 1))
    else:
        try:
            index = int(item.choice_index)
        except (TypeError, ValueError):
            index = 0
    return choices[max(0, min(len(choices) - 1, index))]


def _same_value(left: object, right: object) -> bool:
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return abs(float(left) - float(right)) <= 1e-12
    return left == right


def _on_item_changed(item, context) -> None:
    if item.syncing or context is None or context.scene is None:
        return
    scene = context.scene
    overrides = scene_overrides(scene)
    current = _item_value(item)
    default = _json_value(item.default_json)
    if _same_value(current, default):
        overrides.pop(item.option_name, None)
    else:
        overrides[item.option_name] = current
    set_scene_overrides(scene, overrides)
    scene[DIRTY_KEY] = True
    settings = getattr(scene, "mcsp_settings", None)
    if settings is not None:
        settings.last_summary = "光影包设置已修改，点“应用修改”生效"


class MCSP_ShaderOptionItem(PropertyGroup):
    option_name: StringProperty(options={"HIDDEN"})
    label: StringProperty(options={"HIDDEN"})
    description: StringProperty(options={"HIDDEN"})
    control: StringProperty(options={"HIDDEN"})
    support_status: StringProperty(options={"HIDDEN"})
    default_json: StringProperty(options={"HIDDEN"})
    choices_json: StringProperty(options={"HIDDEN"})
    choice_labels_json: StringProperty(options={"HIDDEN"})
    syncing: BoolProperty(default=False, options={"HIDDEN"})
    bool_value: BoolProperty(name="启用", update=_on_item_changed)
    slider_position: FloatProperty(
        name="数值", min=0.0, max=1.0, subtype="FACTOR", update=_on_item_changed
    )
    choice_index: EnumProperty(name="数值", items=_enum_items, update=_on_item_changed)


def scene_overrides(scene) -> dict[str, object]:
    return loads_overrides(str(scene.get(OVERRIDES_KEY, "")))


def set_scene_overrides(scene, overrides: dict[str, object]) -> None:
    scene[OVERRIDES_KEY] = dumps_overrides(overrides)


def overrides_for_pack(scene, pack: ShaderPack) -> dict[str, object]:
    """Return overrides only when they belong to ``pack``.

    This guard is important for auto-apply: choosing a new ZIP can rebuild the scene
    before the settings panel has been drawn and synchronized.
    """

    source = str(Path(pack.source_path).resolve())
    previous_source = str(scene.get(OVERRIDES_SOURCE_KEY, ""))
    if previous_source and previous_source != source:
        set_scene_overrides(scene, {})
        scene[CURRENT_SCREEN_KEY] = ""
        scene[SCREEN_STACK_KEY] = "[]"
    scene[OVERRIDES_SOURCE_KEY] = source
    return scene_overrides(scene)


def _source_path(scene) -> str:
    settings = getattr(scene, "mcsp_settings", None)
    path = getattr(settings, "shaderpack_path", "") if settings is not None else ""
    return bpy.path.abspath(path) if path else ""


def _source_signature(source: str) -> str:
    now = time.monotonic()
    cached = _SIGNATURE_CACHE.get(source)
    if cached is not None and now - cached[0] < 5.0:
        return cached[1]
    path = Path(source).expanduser().resolve()
    if path.is_file():
        stat = path.stat()
        signature = f"{path}|{stat.st_size}|{stat.st_mtime_ns}"
    elif path.is_dir():
        newest = 0
        count = 0
        for item in path.rglob("*"):
            if not item.is_file() or item.suffix.lower() not in {
                ".properties",
                ".glsl",
                ".vsh",
                ".fsh",
                ".csh",
                ".lang",
            }:
                continue
            stat = item.stat()
            newest = max(newest, stat.st_mtime_ns)
            count += 1
        signature = f"{path}|{count}|{newest}"
    else:
        signature = str(path)
    _SIGNATURE_CACHE[source] = (now, signature)
    return signature


def scene_pack(scene) -> tuple[ShaderPack, str]:
    source = _source_path(scene)
    if not source:
        raise ShaderPackError("请先选择光影包")
    signature = _source_signature(source)
    cached = _PACK_CACHE.get(source)
    if cached is None or cached[0] != signature:
        cached = (signature, parse_shaderpack(source))
        _PACK_CACHE[source] = cached
    return cached[1], signature


def _choice_index(choices: list[object], value: object) -> int:
    return next(
        (index for index, choice in enumerate(choices) if _same_value(choice, value)), 0
    )


def sync_scene_options(scene, *, force: bool = False) -> ShaderPack:
    """Populate Blender UI values from the current pack and per-scene overrides."""

    pack, signature = scene_pack(scene)
    overrides = overrides_for_pack(scene, pack)

    collection = getattr(scene, COLLECTION_ATTR)
    if not force and str(scene.get(OPTIONS_SIGNATURE_KEY, "")) == signature and len(collection):
        return pack

    model = build_settings_model(pack, overrides)
    collection.clear()
    for setting in model.settings.values():
        item = collection.add()
        item.syncing = True
        item.option_name = setting.name
        item.label = setting.label
        item.description = setting.description
        item.control = setting.control
        item.support_status = setting.support_status
        item.default_json = json.dumps(setting.default_value)
        item.choices_json = json.dumps(setting.choices)
        item.choice_labels_json = json.dumps(setting.choice_labels)
        if setting.control == CONTROL_TOGGLE:
            item.bool_value = bool(setting.current_value)
        elif setting.choices:
            index = _choice_index(setting.choices, setting.current_value)
            item.choice_index = str(index)
            item.slider_position = index / max(1, len(setting.choices) - 1)
        item.syncing = False
    scene[OPTIONS_SIGNATURE_KEY] = signature
    current = str(scene.get(CURRENT_SCREEN_KEY, ""))
    if current not in model.menus:
        scene[CURRENT_SCREEN_KEY] = ""
        scene[SCREEN_STACK_KEY] = "[]"
    return pack


def _option_items(scene) -> dict[str, MCSP_ShaderOptionItem]:
    return {item.option_name: item for item in getattr(scene, COLLECTION_ATTR)}


class MCSP_OT_shader_settings_open(Operator):
    bl_idname = "mcsp.shader_settings_open"
    bl_label = "打开设置页"
    bl_options = {"INTERNAL"}

    screen_name: StringProperty()
    tooltip: StringProperty(options={"HIDDEN"})

    @classmethod
    def description(cls, _context, properties):
        return properties.tooltip or "打开这一页光影包设置"

    def execute(self, context):
        scene = context.scene
        current = str(scene.get(CURRENT_SCREEN_KEY, ""))
        stack = _json_value(str(scene.get(SCREEN_STACK_KEY, "[]")), [])
        if not isinstance(stack, list):
            stack = []
        stack.append(current)
        scene[SCREEN_STACK_KEY] = json.dumps(stack)
        scene[CURRENT_SCREEN_KEY] = self.screen_name
        return {"FINISHED"}


class MCSP_OT_shader_settings_back(Operator):
    bl_idname = "mcsp.shader_settings_back"
    bl_label = "返回"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        scene = context.scene
        stack = _json_value(str(scene.get(SCREEN_STACK_KEY, "[]")), [])
        if isinstance(stack, list) and stack:
            scene[CURRENT_SCREEN_KEY] = str(stack.pop())
            scene[SCREEN_STACK_KEY] = json.dumps(stack)
        else:
            scene[CURRENT_SCREEN_KEY] = ""
        return {"FINISHED"}


class MCSP_OT_shader_profile_cycle(Operator):
    bl_idname = "mcsp.shader_profile_cycle"
    bl_label = "切换画质预设"
    bl_description = "切换到光影包自带的上一个或下一个画质预设"
    bl_options = {"INTERNAL", "UNDO"}

    direction: StringProperty(default="NEXT")

    def execute(self, context):
        scene = context.scene
        try:
            pack = sync_scene_options(scene)
        except (OSError, ShaderPackError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        model = build_settings_model(pack, scene_overrides(scene))
        if not model.profiles:
            self.report({"INFO"}, "这个光影包没有画质预设")
            return {"CANCELLED"}
        try:
            index = model.profiles.index(model.active_profile)
        except ValueError:
            index = -1 if self.direction == "NEXT" else 0
        delta = 1 if self.direction == "NEXT" else -1
        profile_name = model.profiles[(index + delta) % len(model.profiles)]
        profile, warnings = profile_overrides(pack, profile_name)
        overrides = scene_overrides(scene)
        overrides.update(profile)
        set_scene_overrides(scene, overrides)
        scene[DIRTY_KEY] = True
        sync_scene_options(scene, force=True)
        settings = getattr(scene, "mcsp_settings", None)
        if settings is not None:
            settings.last_summary = f"已选择画质预设 {profile_name}，点“应用修改”生效"
        for warning in warnings:
            self.report({"WARNING"}, warning)
        return {"FINISHED"}


class MCSP_OT_shader_settings_reset(Operator):
    bl_idname = "mcsp.shader_settings_reset"
    bl_label = "恢复光影包默认设置"
    bl_description = "把所有光影包选项恢复为作者的默认值"
    bl_options = {"UNDO"}

    def execute(self, context):
        set_scene_overrides(context.scene, {})
        context.scene[DIRTY_KEY] = True
        try:
            sync_scene_options(context.scene, force=True)
        except (OSError, ShaderPackError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        settings = getattr(context.scene, "mcsp_settings", None)
        if settings is not None:
            settings.last_summary = "已恢复默认设置，点“应用修改”生效"
        return {"FINISHED"}


class MCSP_OT_shader_settings_apply(Operator):
    bl_idname = "mcsp.shader_settings_apply"
    bl_label = "应用修改"
    bl_description = "用修改后的光影包设置重新生成画面"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        result = bpy.ops.jinkra.apply()
        if "FINISHED" in result:
            context.scene[DIRTY_KEY] = False
        return result


class MCSP_OT_shader_setting_info(Operator):
    bl_idname = "mcsp.shader_setting_info"
    bl_label = "选项说明"
    bl_options = {"INTERNAL"}

    message: StringProperty()

    @classmethod
    def description(cls, _context, properties):
        return properties.message or "光影包选项"

    def execute(self, _context):
        self.report({"INFO"}, self.message)
        return {"FINISHED"}


def _draw_profile(layout, model):
    row = layout.row(align=True)
    previous = row.operator("mcsp.shader_profile_cycle", text="", icon="TRIA_LEFT")
    previous.direction = "PREVIOUS"
    display = model.profile_labels.get(model.active_profile, model.active_profile)
    row.label(text=f"画质预设: {display}")
    following = row.operator("mcsp.shader_profile_cycle", text="", icon="TRIA_RIGHT")
    following.direction = "NEXT"


def _draw_setting(layout, item: MCSP_ShaderOptionItem) -> None:
    row = layout.row(align=True)
    if item.control == CONTROL_TOGGLE:
        row.prop(item, "bool_value", text=item.label, toggle=True)
    elif item.control == CONTROL_CHOICE:
        row.prop(item, "choice_index", text=item.label)
    elif item.control == CONTROL_SLIDER:
        row.prop(item, "slider_position", text=item.label, slider=True)
        choices = _json_value(item.choices_json, [])
        labels = _json_value(item.choice_labels_json, [])
        if choices:
            index = round(item.slider_position * (len(choices) - 1))
            row.label(text=str(labels[index] if index < len(labels) else choices[index]))
    elif item.control == CONTROL_READ_ONLY:
        row.label(text=item.label, icon="LOCKED")
    row.label(text="", icon="CHECKMARK" if item.support_status == "approximate" else "DOT")
    if item.description:
        info = row.operator("mcsp.shader_setting_info", text="", icon="INFO", emboss=False)
        info.message = item.description


class MCSP_PT_shader_settings(Panel):
    bl_label = "光影包设置"
    bl_idname = "MCSP_PT_shader_settings"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MC 光影"
    bl_order = 2
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        settings = getattr(context.scene, "mcsp_settings", None)
        return bool(settings and settings.shaderpack_path)

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        try:
            pack, signature = scene_pack(scene)
            # 绘制时不能修改场景，选项列表由“应用”更新
            if str(scene.get(OPTIONS_SIGNATURE_KEY, "")) != signature:
                layout.label(text="点“应用到场景”后显示", icon="INFO")
                return
            model = build_settings_model(pack, scene_overrides(scene))
        except (OSError, ShaderPackError, ValueError) as exc:
            layout.label(text=str(exc), icon="ERROR")
            return

        current_name = str(scene.get(CURRENT_SCREEN_KEY, ""))
        menu = model.menus.get(current_name, model.menus.get(""))
        if menu is None:
            layout.label(text="没有识别到光影包选项", icon="INFO")
            return

        header = layout.row(align=True)
        if current_name:
            header.operator("mcsp.shader_settings_back", text="", icon="BACK")
        header.label(text=menu.label, icon="PREFERENCES")
        if menu.description:
            layout.label(text=menu.description, icon="INFO")

        items = _option_items(scene)
        grid = layout.grid_flow(
            row_major=True,
            columns=max(1, menu.columns),
            even_columns=True,
            even_rows=False,
            align=True,
        )
        for entry in menu.entries:
            cell = grid.column(align=True)
            if entry.kind == "spacer":
                cell.separator()
            elif entry.kind == "profile":
                _draw_profile(cell, model)
            elif entry.kind == "screen":
                operator = cell.operator(
                    "mcsp.shader_settings_open", text=entry.label, icon="RIGHTARROW_THIN"
                )
                operator.screen_name = entry.name
                operator.tooltip = model.menus.get(entry.name).description if entry.name in model.menus else ""
            elif entry.kind == "option" and entry.name in items:
                _draw_setting(cell, items[entry.name])

        layout.separator()
        row = layout.row(align=True)
        row.operator("mcsp.shader_settings_reset", text="恢复默认", icon="LOOP_BACK")
        apply_row = row.row(align=True)
        apply_row.alert = bool(scene.get(DIRTY_KEY, False))
        apply_row.operator("mcsp.shader_settings_apply", icon="FILE_REFRESH")
        if model.warnings:
            layout.label(text=f"有 {len(model.warnings)} 条提示，详见报告", icon="INFO")
        layout.label(text="勾选图标的选项会影响 Blender 画面，圆点图标的不会", icon="INFO")


CLASSES = (
    MCSP_ShaderOptionItem,
    MCSP_OT_shader_settings_open,
    MCSP_OT_shader_settings_back,
    MCSP_OT_shader_profile_cycle,
    MCSP_OT_shader_settings_reset,
    MCSP_OT_shader_settings_apply,
    MCSP_OT_shader_setting_info,
    MCSP_PT_shader_settings,
)


def register_scene_properties() -> None:
    if not hasattr(bpy.types.Scene, COLLECTION_ATTR):
        setattr(
            bpy.types.Scene,
            COLLECTION_ATTR,
            CollectionProperty(type=MCSP_ShaderOptionItem),
        )


def unregister_scene_properties() -> None:
    if hasattr(bpy.types.Scene, COLLECTION_ATTR):
        delattr(bpy.types.Scene, COLLECTION_ATTR)
