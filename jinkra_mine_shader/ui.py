# SPDX-License-Identifier: GPL-3.0-or-later
"""侧边栏面板、操作按钮和预设文件。"""

from __future__ import annotations

import json
import os
import traceback
from pathlib import Path

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty
from bpy.types import Operator, Panel
from bpy_extras.io_utils import ExportHelper, ImportHelper
from mathutils import Vector

from . import blocks, bridge, demo, mineimator_compat, settings_ui
from .parser import ShaderPackError

PRESET_FORMAT = 1
_ERRORS = (OSError, ShaderPackError, ValueError, RuntimeError)


def _apply(operator, context) -> set[str]:
    settings = context.scene.mcsp_settings
    try:
        pack, _recipe, _notes = bridge.apply_to_scene(context.scene, settings)
    except _ERRORS as exc:
        traceback.print_exc()
        operator.report({"ERROR"}, str(exc))
        return {"CANCELLED"}
    operator.report({"INFO"}, f"已应用 {settings.last_pack}")
    if pack is not None and pack.warnings:
        operator.report({"WARNING"}, pack.warnings[0])
    return {"FINISHED"}


def _show_rendered(context) -> None:
    """切到渲染视图，应用后马上能看到效果。"""
    screen = context.screen
    for area in screen.areas if screen else ():
        if area.type == "VIEW_3D":
            area.spaces.active.shading.type = "RENDERED"


class JINKRA_OT_choose(Operator, ImportHelper):
    bl_idname = "jinkra.choose_shaderpack"
    bl_label = "选择光影包"
    bl_description = "选择 Iris/OptiFine 光影包 ZIP，并应用到当前场景"

    filename_ext = ".zip"
    filter_glob: StringProperty(default="*.zip", options={"HIDDEN"})

    def invoke(self, context, event):
        # 默认打开 Minecraft 的光影包文件夹
        if not self.filepath:
            for folder in ("~/AppData/Roaming/.minecraft/shaderpacks", "~/Library/Application Support/minecraft/shaderpacks",
                           "~/.minecraft/shaderpacks", "~/Downloads"):
                folder = os.path.expanduser(folder)
                if os.path.isdir(folder):
                    self.filepath = os.path.join(folder, "")
                    break
        return ImportHelper.invoke(self, context, event)

    def execute(self, context):
        settings = context.scene.mcsp_settings
        previous = settings.shaderpack_path
        settings.shaderpack_path = self.filepath
        if not settings.auto_apply:
            return {"FINISHED"}
        result = _apply(self, context)
        if result == {"CANCELLED"}:
            settings.shaderpack_path = previous
        else:
            _show_rendered(context)
        return result


class JINKRA_OT_apply(Operator):
    bl_idname = "jinkra.apply"
    bl_label = "应用到场景"
    bl_description = "把光影应用到当前场景。没有选择光影包时使用内置的 Minecraft 光照"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        result = _apply(self, context)
        if result == {"FINISHED"}:
            _show_rendered(context)
        return result


class JINKRA_OT_clear_pack(Operator):
    bl_idname = "jinkra.clear_shaderpack"
    bl_label = "改用内置光照"
    bl_description = "取消选择的光影包"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        context.scene.mcsp_settings.shaderpack_path = ""
        return _apply(self, context)


class JINKRA_OT_demo(Operator):
    bl_idname = "jinkra.create_demo"
    bl_label = "创建示例场景"
    bl_description = "新建一个场景，放入方块小岛并应用当前光影，不影响现有场景"

    def execute(self, context):
        source = context.scene.mcsp_settings
        scene = bpy.data.scenes.new("方块小岛")
        scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
        scene.mcsp_settings.shaderpack_path = source.shaderpack_path
        scene.mcsp_settings.sun_heading_degrees = 60.0
        demo.create(scene)
        if context.window is not None:
            context.window.scene = scene
        try:
            bridge.apply_to_scene(scene, scene.mcsp_settings)
        except _ERRORS as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        add_block_lights(scene)
        _show_rendered(context)
        for area in context.screen.areas if context.screen else ():
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        return {"FINISHED"}


def _selected_meshes(context):
    return [obj for obj in context.selected_objects if obj.type == "MESH"]


class _NeedsMesh:
    @classmethod
    def poll(cls, context):
        if any(obj.type == "MESH" for obj in context.selected_objects):
            return True
        cls.poll_message_set("请先选中网格物体")
        return False


class JINKRA_OT_block_material(_NeedsMesh, Operator):
    bl_idname = "jinkra.block_material"
    bl_label = "设为方块材质"
    bl_description = "给选中的物体换上方块材质，贴图按 1 米一格平铺"
    bl_options = {"REGISTER", "UNDO"}

    block: EnumProperty(name="方块", items=[(key, value[0], "") for key, value in blocks.BLOCKS.items()])

    def execute(self, context):
        recipe = bridge.scene_recipe(context.scene)
        material = blocks.block_material(self.block, recipe.emissive_strength if recipe else 1.8)
        meshes = {obj.data for obj in _selected_meshes(context)}
        try:
            for mesh in meshes:
                blocks.project_uv(mesh)
                mesh.materials.clear()
                mesh.materials.append(material)
        except RuntimeError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


class JINKRA_OT_light_level(_NeedsMesh, Operator):
    bl_idname = "jinkra.light_level"
    bl_label = "设置发光等级"
    bl_description = "按 Minecraft 的 0–15 级设置选中物体材质的自发光"
    bl_options = {"REGISTER", "UNDO"}

    level: IntProperty(name="发光等级", default=15, min=0, max=15)

    def execute(self, context):
        recipe = bridge.scene_recipe(context.scene)
        strength = recipe.emissive_strength if recipe else 1.8
        materials = {slot.material for obj in _selected_meshes(context) for slot in obj.material_slots if slot.material}
        changed = sum(blocks.set_light_level(material, self.level, strength) for material in materials)
        if not changed:
            self.report({"WARNING"}, "选中的物体没有使用原理化 BSDF 的材质")
            return {"CANCELLED"}
        self.report({"INFO"}, f"已设置 {changed} 个材质")
        return {"FINISHED"}


class JINKRA_OT_pixelate(_NeedsMesh, Operator):
    bl_idname = "jinkra.pixelate"
    bl_label = "贴图去模糊"
    bl_description = "让选中物体的贴图按像素清晰显示，适合导入的 Minecraft 模型"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        materials = {slot.material for obj in _selected_meshes(context) for slot in obj.material_slots}
        self.report({"INFO"}, f"已修改 {blocks.pixelate(materials)} 张贴图")
        return {"FINISHED"}


LIGHT_ROLE = "block_light"
MAX_BLOCK_LIGHTS = 100


def add_block_lights(scene) -> tuple[int, int]:
    """在发光方块的位置放点光源，返回（创建数量，超出上限而跳过的数量）。"""
    for obj in [obj for obj in scene.objects if obj.get("jinkra_role") == LIGHT_ROLE]:
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.lights.remove(data)
    recipe = bridge.scene_recipe(scene)
    tint = recipe.block_light_color if recipe else (1.0, 0.66, 0.36)
    scale = (recipe.emissive_strength if recipe else 1.8) / 1.8
    cells: dict[tuple[int, int, int], int] = {}
    for obj in scene.objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        levels = [int(slot.material.get(blocks.LEVEL_KEY, 0)) if slot.material else 0 for slot in obj.material_slots]
        if not any(levels):
            continue
        rotation = obj.matrix_world.to_3x3()
        for polygon in obj.data.polygons:
            level = levels[polygon.material_index] if polygon.material_index < len(levels) else 0
            if level:
                # 往面的内侧退半格，落在方块中心
                center = obj.matrix_world @ polygon.center - (rotation @ polygon.normal).normalized() * 0.5
                cell = tuple(int(value // 1) for value in center)
                cells[cell] = max(level, cells.get(cell, 0))
    collection = bridge._lighting_collection(scene)
    ordered = sorted(cells.items(), key=lambda item: -item[1])
    for (x, y, z), level in ordered[:MAX_BLOCK_LIGHTS]:
        data = bpy.data.lights.new("MC 方块灯光", "POINT")
        data.energy = 420.0 * scale * 0.8 ** (15 - level)
        data.color = tint
        data.shadow_soft_size = 0.5
        light = bpy.data.objects.new("MC 方块灯光", data)
        light["jinkra_role"] = LIGHT_ROLE
        light.location = Vector((x + 0.5, y + 0.5, z + 0.5))
        collection.objects.link(light)
        # 光源在方块内部，发光方块自己不投射阴影才能照出去
    for obj in scene.objects:
        if obj.type == "MESH" and any(slot.material and slot.material.get(blocks.LEVEL_KEY, 0) for slot in obj.material_slots):
            if len(obj.material_slots) == 1:
                obj.visible_shadow = False
    return min(len(ordered), MAX_BLOCK_LIGHTS), max(0, len(ordered) - MAX_BLOCK_LIGHTS)


class JINKRA_OT_block_lights(Operator):
    bl_idname = "jinkra.block_lights"
    bl_label = "让发光方块照亮周围"
    bl_description = "在设过发光等级的方块位置放置点光源。再次点击会重新生成"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        created, skipped = add_block_lights(context.scene)
        if not created:
            self.report({"WARNING"}, "场景里没有设过发光等级的方块")
            return {"CANCELLED"}
        self.report({"WARNING"} if skipped else {"INFO"},
                    f"已放置 {created} 个光源" + (f"，超出上限跳过 {skipped} 个" if skipped else ""))
        return {"FINISHED"}


# ---------------------------------------------------------------- 预设

_SKIPPED = {"rna_type", "name", "last_pack", "last_summary", "live_updates", "auto_apply"}


def preset_data(scene) -> dict:
    settings = scene.mcsp_settings
    values = {}
    for prop in settings.bl_rna.properties:
        if prop.identifier not in _SKIPPED and not prop.is_readonly:
            values[prop.identifier] = getattr(settings, prop.identifier)
    values["shaderpack_path"] = bpy.path.abspath(settings.shaderpack_path) if settings.shaderpack_path else ""
    return {"format": PRESET_FORMAT, "settings": values, "shader_options": settings_ui.scene_overrides(scene)}


def load_preset(scene, data: dict) -> list[str]:
    """套用预设，返回需要告诉用户的提示。"""
    if not isinstance(data, dict) or data.get("format") != PRESET_FORMAT or not isinstance(data.get("settings"), dict):
        raise ValueError("这不是 JinkraMineShader 的预设文件")
    settings, warnings = scene.mcsp_settings, []
    live = settings.live_updates
    settings.live_updates = False
    try:
        for name, value in data["settings"].items():
            if name in _SKIPPED or name not in settings.bl_rna.properties:
                continue
            if name == "shaderpack_path" and value and not os.path.exists(value):
                same_name = bpy.path.basename(settings.shaderpack_path) == os.path.basename(value.replace("\\", "/"))
                if not (same_name and settings.shaderpack_path):
                    warnings.append(f"找不到光影包 {os.path.basename(value.replace(chr(92), '/'))}，请重新选择")
                continue
            try:
                setattr(settings, name, value)
            except (TypeError, ValueError):
                warnings.append(f"跳过无效的设置 {name}")
        options = data.get("shader_options")
        settings_ui.set_scene_overrides(scene, options if isinstance(options, dict) else {})
        # 标明这些选项属于预设里的光影包，否则切换光影包时会被清空
        if settings.shaderpack_path:
            scene[settings_ui.OVERRIDES_SOURCE_KEY] = str(Path(bpy.path.abspath(settings.shaderpack_path)).resolve())
    finally:
        settings.live_updates = live
    return warnings


class JINKRA_OT_export_preset(Operator, ExportHelper):
    bl_idname = "jinkra.export_preset"
    bl_label = "导出预设"
    bl_description = "把当前光影包路径和全部设置保存为 JSON 文件"

    filename_ext = ".json"
    filter_glob: StringProperty(default="*.json", options={"HIDDEN"})

    def execute(self, context):
        try:
            with open(self.filepath, "w", encoding="utf-8") as file:
                json.dump(preset_data(context.scene), file, ensure_ascii=False, indent=2)
        except OSError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, f"已保存 {self.filepath}")
        return {"FINISHED"}


class JINKRA_OT_import_preset(Operator, ImportHelper):
    bl_idname = "jinkra.import_preset"
    bl_label = "导入预设"
    bl_description = "读取预设文件并应用到场景"
    bl_options = {"REGISTER", "UNDO"}

    filename_ext = ".json"
    filter_glob: StringProperty(default="*.json", options={"HIDDEN"})

    def execute(self, context):
        try:
            with open(self.filepath, encoding="utf-8") as file:
                warnings = load_preset(context.scene, json.load(file))
        except (OSError, ValueError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        result = _apply(self, context)
        for warning in warnings:
            self.report({"WARNING"}, warning)
        return result


# ---------------------------------------------------------------- 面板


class _Sidebar:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MC 光影"


class JINKRA_PT_main(_Sidebar, Panel):
    bl_idname = "JINKRA_PT_main"
    bl_label = "JinkraMineShader"
    bl_order = 0

    def draw(self, context):
        layout = self.layout
        settings = context.scene.mcsp_settings
        layout.operator("jinkra.choose_shaderpack", icon="FILE_FOLDER")
        if settings.shaderpack_path:
            row = layout.row(align=True)
            row.label(text=bpy.path.basename(settings.shaderpack_path), icon="PACKAGE")
            row.operator("jinkra.clear_shaderpack", text="", icon="X")
        else:
            layout.label(text="未选择，使用内置光照", icon="INFO")
        layout.operator("jinkra.apply", icon="LIGHT_SUN")
        layout.operator("jinkra.create_demo", icon="MESH_CUBE")
        layout.prop(settings, "quality")
        layout.label(text=settings.last_summary)


class JINKRA_PT_light(_Sidebar, Panel):
    bl_idname = "JINKRA_PT_light"
    bl_label = "时间和天气"
    bl_order = 1

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False
        settings = context.scene.mcsp_settings
        if not context.scene.get("mcsp_bridge_recipe"):
            layout.label(text="先点“应用到场景”", icon="INFO")
            return
        rig = mineimator_compat.find_active_rig(context.scene) if settings.follow_mineimator_environment else None
        layout.row().prop(settings, "weather", expand=True)
        if rig is not None and rig.sun is not None:
            layout.label(text="时间跟随 Mine-imator", icon="LINKED")
        else:
            layout.row().prop(settings, "sun_control_mode", expand=True)
            if settings.sun_control_mode == "TIME":
                layout.prop(settings, "time_of_day", slider=True)
                layout.prop(settings, "sun_heading_degrees")
            else:
                layout.prop(settings, "sun_elevation_degrees", slider=True)
                layout.prop(settings, "sun_azimuth_degrees")
        column = layout.column(align=True)
        for name in ("exposure_offset", "sun_strength_multiplier", "ambient_multiplier", "fog_multiplier", "shadow_softness_multiplier"):
            column.prop(settings, name, slider=True)


class JINKRA_PT_blocks(_Sidebar, Panel):
    bl_idname = "JINKRA_PT_blocks"
    bl_label = "方块材质"
    bl_order = 3
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, _context):
        layout = self.layout
        layout.operator_menu_enum("jinkra.block_material", "block", text="设为方块材质", icon="MATERIAL")
        row = layout.row(align=True)
        row.label(text="发光等级")
        for level in (0, 7, 11, 15):
            row.operator("jinkra.light_level", text=str(level)).level = level
        layout.operator("jinkra.block_lights", icon="LIGHT_POINT")
        layout.operator("jinkra.pixelate", icon="TEXTURE")


class JINKRA_PT_more(_Sidebar, Panel):
    bl_idname = "JINKRA_PT_more"
    bl_label = "预设和更多设置"
    bl_options = {"DEFAULT_CLOSED"}
    bl_order = 4

    def draw(self, context):
        layout = self.layout
        settings = context.scene.mcsp_settings
        row = layout.row(align=True)
        row.operator("jinkra.export_preset", icon="EXPORT")
        row.operator("jinkra.import_preset", icon="IMPORT")
        layout.prop(settings, "cloud_style")
        layout.prop(settings, "world_day")
        layout.prop(settings, "viewport_compositor", text="视图调色")
        column = layout.column(heading="应用时包含")
        for name in ("apply_world", "apply_sun", "apply_clouds", "apply_fog", "apply_materials", "apply_compositor"):
            column.prop(settings, name)
        column = layout.column()
        column.prop(settings, "replace_environment")
        if settings.replace_environment:
            column.prop(settings, "follow_mineimator_environment")
        column.prop(settings, "live_updates")
        column.prop(settings, "auto_apply")
        layout.label(text="转换详情见文本编辑器里的报告", icon="TEXT")


CLASSES = (
    JINKRA_OT_choose, JINKRA_OT_apply, JINKRA_OT_clear_pack, JINKRA_OT_demo,
    JINKRA_OT_block_material, JINKRA_OT_light_level, JINKRA_OT_pixelate, JINKRA_OT_block_lights,
    JINKRA_OT_export_preset, JINKRA_OT_import_preset,
    JINKRA_PT_main, JINKRA_PT_light, JINKRA_PT_blocks, JINKRA_PT_more,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
