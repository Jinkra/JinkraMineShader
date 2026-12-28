# SPDX-License-Identifier: GPL-3.0-or-later
"""把光影包应用到 Blender 场景。

基于 Minecraft ShaderPack Bridge 0.5.0（作者 Jacob and OpenAI Codex，GPL-3.0-or-later）修改。
主要改动见仓库根目录的 NOTICE.md。
"""

from __future__ import annotations

import math
import random
import traceback
import uuid
from pathlib import Path

import bmesh
import bpy
from bpy.app.handlers import persistent
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import PropertyGroup
from mathutils import Vector

from . import blocks, look as look_module, mineimator_compat, settings_ui, sky as sky_module
from .parser import parse_shaderpack
from .shader_settings import apply_overrides
from .translator import LightingRecipe, build_recipe


WORLD_PREFIX = "MCSP World - "
COLLECTION_NAME = "MC ShaderPack Lighting"
REPORT_TEXT_NAME = "JinkraMineShader 报告"
TAG = "mcsp_bridge_owned"
FOG_MATERIAL = "MCSP Volume - Ground Atmosphere"

# 质量档位：最终采样、视图采样、体积采样、是否开启光线追踪反射
QUALITY = {
    "FAST": (32, 8, 32, False),
    "STANDARD": (96, 16, 64, True),
    "HIGH": (256, 32, 128, True),
}


def _on_live_settings_update(self, context) -> None:
    if self.live_updates and context is not None and context.scene is not None:
        _update_live_sun(context.scene, self)


def _on_rebuild_update(self, context) -> None:
    """天气、云和质量改变时重建已经应用过的场景。"""
    scene = getattr(context, "scene", None)
    if scene is not None and scene.get("mcsp_bridge_recipe") and self.live_updates:
        try:
            apply_to_scene(scene, self)
        except Exception as exc:
            traceback.print_exc()
            self.last_summary = f"更新失败: {exc}"


class MCSP_Settings(PropertyGroup):
    shaderpack_path: StringProperty(
        name="光影包",
        description="Iris/OptiFine 光影包的 ZIP 文件或解压后的文件夹。留空时使用内置的 Minecraft 光照",
        subtype="FILE_PATH",
    )
    apply_world: BoolProperty(name="天空", default=True)
    apply_sun: BoolProperty(name="太阳和月亮", default=True)
    apply_fog: BoolProperty(name="雾", default=True)
    apply_clouds: BoolProperty(name="云", default=True)
    apply_materials: BoolProperty(
        name="调整方块材质",
        description="按材质名识别水、玻璃、树叶和发光方块，并套用光影包的参数",
        default=True,
    )
    apply_compositor: BoolProperty(
        name="泛光和调色",
        description="已有自己的合成节点时会保留，不会覆盖",
        default=True,
    )
    replace_environment: BoolProperty(
        name="兼容 Mine-imator 场景",
        description="场景由 Mine-imator Suite 导入时，隐藏被光影替换的太阳、云和雾",
        default=True,
    )
    follow_mineimator_environment: BoolProperty(
        name="跟随 Mine-imator 的太阳",
        default=True,
    )
    auto_apply: BoolProperty(
        name="选择后立即应用",
        default=True,
    )
    live_updates: BoolProperty(
        name="实时更新",
        description="调整滑块时马上更新场景",
        default=True,
    )
    quality: EnumProperty(
        name="质量",
        items=(
            ("FAST", "快速", "采样少，适合预览和核显"),
            ("STANDARD", "标准", "适合大多数独立显卡"),
            ("HIGH", "高", "最终出图，渲染较慢"),
        ),
        default="STANDARD",
        update=_on_rebuild_update,
    )
    weather: EnumProperty(name="天气", items=look_module.WEATHER, default="CLEAR", update=_on_rebuild_update)
    cloud_style: EnumProperty(
        name="云的样式",
        items=(
            ("BLOCKY", "方块云", "Minecraft 原版样式，渲染快"),
            ("VOLUMETRIC", "体积云", "按光影包的云层参数生成，需要较好的显卡"),
        ),
        default="BLOCKY",
        update=_on_rebuild_update,
    )
    sun_control_mode: EnumProperty(
        name="太阳方向",
        items=(
            ("TIME", "游戏时间", "按 Minecraft 的昼夜移动太阳"),
            ("MANUAL", "手动", "直接设置高度和方位"),
        ),
        default="TIME",
        update=_on_live_settings_update,
    )
    time_of_day: FloatProperty(
        name="时间",
        description="0 日出，6000 正午，12000 日落，18000 午夜。可以插入关键帧做昼夜动画",
        default=3000.0,
        min=0.0,
        max=24000.0,
        step=10000,
        precision=0,
        update=_on_live_settings_update,
    )
    sun_heading_degrees: FloatProperty(
        name="日出朝向",
        description="把整条太阳轨迹绕场景旋转，用来调整光从哪边来",
        default=0.0,
        min=-360.0,
        max=360.0,
        step=500,
        precision=0,
        update=_on_live_settings_update,
    )
    world_day: IntProperty(
        name="天气日",
        description="部分光影包按游戏天数切换云和雾的预设",
        default=0,
        min=0,
        max=9,
    )
    sun_elevation_degrees: FloatProperty(
        name="太阳高度",
        default=40.0,
        min=-90.0,
        max=90.0,
        update=_on_live_settings_update,
    )
    sun_azimuth_degrees: FloatProperty(
        name="太阳方位",
        description="从 +Y 轴开始顺时针旋转",
        default=120.0,
        min=-360.0,
        max=360.0,
        update=_on_live_settings_update,
    )
    sun_strength_multiplier: FloatProperty(
        name="阳光强度",
        default=1.0,
        min=0.0,
        max=10.0,
        soft_max=3.0,
        update=_on_live_settings_update,
    )
    ambient_multiplier: FloatProperty(
        name="环境光",
        description="阴影处的亮度",
        default=1.0,
        min=0.0,
        max=10.0,
        soft_max=3.0,
        update=_on_live_settings_update,
    )
    fog_multiplier: FloatProperty(
        name="雾的浓度",
        default=1.0,
        min=0.0,
        max=20.0,
        soft_max=5.0,
        update=_on_live_settings_update,
    )
    exposure_offset: FloatProperty(
        name="曝光",
        description="在光影包的曝光基础上加减，单位为档",
        default=0.0,
        min=-5.0,
        max=5.0,
        update=_on_live_settings_update,
    )
    shadow_softness_multiplier: FloatProperty(
        name="阴影柔和度",
        default=1.0,
        min=0.01,
        max=10.0,
        soft_max=3.0,
        update=_on_live_settings_update,
    )
    viewport_compositor: EnumProperty(
        name="视图中的泛光和调色",
        items=(
            ("CAMERA", "相机视角", "从相机看时显示"),
            ("ALWAYS", "始终", "在所有渲染视图中显示"),
            ("DISABLED", "仅最终渲染", "视图中不显示"),
        ),
        default="ALWAYS",
    )
    last_pack: StringProperty(name="当前光影包", default="")
    last_summary: StringProperty(name="状态", default="还没有应用光影")


def _safe_name(name: str) -> str:
    return "".join(character if character.isalnum() or character in " -_" else "_" for character in name)[:48]


def _report_text(pack, recipe: LightingRecipe, apply_notes: list[str] | None = None) -> str:
    notes = apply_notes or []
    lines = [
        "JinkraMineShader 光影包报告",
        "=" * 38,
        f"光影包: {pack.name}",
        f"路径: {pack.source_path}",
        f"扫描的着色器文件: {pack.files_scanned}",
        f"识别的选项: {len(pack.options)}",
        f"识别的常量: {len(pack.constants)}",
        f"画质预设: {len(pack.profiles)}",
        f"翻译方式: {recipe.adapter_name}",
        "",
        "已转换的设置",
        "-------------------",
    ]
    if recipe.mappings:
        for mapping in recipe.mappings:
            lines.append(
                f"{mapping.target}: {mapping.source} = {mapping.raw_value!r}"
                f" -> {mapping.applied_value!r} （{mapping.confidence}）"
            )
    else:
        lines.append("没有识别到可转换的设置，使用默认的 Minecraft 光照。")
    lines.extend(["", "实际使用的参数", "--------------------", recipe.to_json()])
    if recipe.unmapped_effects:
        lines.extend(
            [
                "",
                "光影包里有、但 Blender 无法直接对应的效果",
                "--------------------------------------------------",
                *[f"- {effect}" for effect in recipe.unmapped_effects],
            ]
        )
    if pack.warnings:
        lines.extend(["", "解析时的提示", "---------------", *[f"- {item}" for item in pack.warnings]])
    if notes:
        lines.extend(["", "应用过程", "-----------", *[f"- {item}" for item in notes]])
    lines.extend(
        [
            "",
            "说明",
            "-----",
            "插件读取光影包的设置，用 Blender 的节点重建相近的画面，",
            "不直接运行光影包里的 GLSL 代码，所以不会和游戏里完全一样。",
        ]
    )
    return "\n".join(lines)


def _write_report(text: str) -> None:
    block = bpy.data.texts.get(REPORT_TEXT_NAME) or bpy.data.texts.new(REPORT_TEXT_NAME)
    block.clear()
    block.write(text)


def _direction_from_angles(elevation: float, azimuth: float) -> Vector:
    """方位从 +Y 顺时针计算，与天空节点的 sun_rotation 一致。"""
    return Vector((
        math.sin(azimuth) * math.cos(elevation),
        math.cos(azimuth) * math.cos(elevation),
        math.sin(elevation),
    ))


def _sun_direction(scene, settings: MCSP_Settings, rig=None) -> Vector:
    if settings.follow_mineimator_environment:
        angles = mineimator_compat.sky_angles(rig or mineimator_compat.find_active_rig(scene))
        if angles is not None:
            return _direction_from_angles(*angles)
    if settings.sun_control_mode == "MANUAL":
        return _direction_from_angles(math.radians(settings.sun_elevation_degrees), math.radians(settings.sun_azimuth_degrees))
    return Vector(look_module.sun_vector(settings.time_of_day, math.radians(settings.sun_heading_degrees)))


def _sky_angles(scene, settings: MCSP_Settings, direction: Vector) -> tuple[float, float]:
    if settings.follow_mineimator_environment:
        angles = mineimator_compat.sky_angles(mineimator_compat.find_active_rig(scene))
        if angles is not None:
            return angles
    if settings.sun_control_mode == "MANUAL":
        return math.radians(settings.sun_elevation_degrees), math.radians(settings.sun_azimuth_degrees)
    return math.asin(max(-1.0, min(1.0, direction.z))), math.atan2(direction.x, direction.y)


def scene_recipe(scene) -> LightingRecipe | None:
    payload = scene.get("mcsp_bridge_recipe")
    try:
        return LightingRecipe.from_json(payload) if payload else None
    except (TypeError, ValueError):
        return None


def _role_objects(scene, role: str):
    return [obj for obj in scene.objects if obj.get(TAG) and obj.get("mcsp_bridge_role") == role]


def _update_live_sun(scene, settings: MCSP_Settings) -> None:
    """按当前时间、天气和滑块更新太阳、天空、雾、云和曝光。"""
    recipe = scene_recipe(scene)
    if recipe is None:
        return
    rig = mineimator_compat.find_active_rig(scene) if settings.follow_mineimator_environment else None
    direction = _sun_direction(scene, settings, rig)
    current = look_module.look_at(recipe, direction.z, _is_morning(settings), settings.weather)
    light_direction = -direction if current.moonlight else direction

    sun = next(iter(_role_objects(scene, "sun")), None)
    if sun is not None and sun.type == "LIGHT":
        sun["mcsp_bridge_base_energy"] = current.light_energy
        sun.data.energy = current.light_energy * settings.sun_strength_multiplier
        sun.data.color = current.light_color
        sun.data.angle = max(math.radians(0.01), float(sun["mcsp_bridge_base_angle"]) * settings.shadow_softness_multiplier)
        rotation = mineimator_compat.sun_rotation(rig) if rig is not None else None
        sun.rotation_euler = rotation if rotation is not None and not current.moonlight else (-light_direction).to_track_quat("-Z", "Y").to_euler()

    anchor = scene.camera.matrix_world.translation if scene.camera else Vector((0.0, 0.0, 0.0))
    for moon in _role_objects(scene, "moon"):
        sky_module.place_moon(moon, -direction, anchor)
        sky_module.tint(moon, (0.86, 0.92, 1.0), 2.2 * current.stars)
        moon.hide_render = moon.hide_viewport = current.stars < 0.05

    world = scene.world
    if world is not None and world.get(TAG) and world.node_tree is not None:
        nodes = world.node_tree.nodes
        elevation, rotation = _sky_angles(scene, settings, direction)
        for name in ("MCSP Atmospheric Sky", "MCSP Ambient Sky"):
            sky = nodes.get(name)
            if sky is not None:
                sky.sun_elevation = elevation
                sky.sun_rotation = rotation
                sky.sun_size = max(math.radians(0.01), math.radians(recipe.sun_disc_angle_degrees) * settings.shadow_softness_multiplier)
        strengths = {
            "MCSP Visible Sky": (current.sky_strength, current.sky_tint),
            "MCSP Sky Light": (current.ambient_strength * settings.ambient_multiplier, current.ambient_tint),
        }
        for name, (strength, tint) in strengths.items():
            background = nodes.get(name)
            if background is None:
                continue
            background.inputs["Strength"].default_value = strength
            if nodes.get(name + " Tint"):
                nodes[name + " Tint"].inputs[7].default_value = (*tint, 1.0)
                # 底色单独给定亮度，抵消 Background 的强度
                scale = 1.0 / max(strength, 1e-4) * (1.0 if name == "MCSP Visible Sky" else 0.6 * settings.ambient_multiplier)
                nodes[name + " Base"].inputs[7].default_value = (*(channel * scale for channel in current.sky_base), 1.0)
        if nodes.get("MCSP Star Brightness"):
            nodes["MCSP Star Brightness"].inputs[1].default_value = 1.6 * current.stars / max(current.sky_strength, 1e-4)

    fog = bpy.data.materials.get(FOG_MATERIAL)
    if fog is not None and _role_objects(scene, "fog"):
        fog.node_tree.nodes["MCSP Fog Density"].inputs[1].default_value = current.fog_density * settings.fog_multiplier
        fog.node_tree.nodes["MCSP Fog Volume"].inputs["Color"].default_value = (*current.fog_color, 1.0)
    for cloud in _role_objects(scene, "cloud"):
        if "blocky" in cloud:
            sky_module.tint(cloud, current.cloud_color, current.cloud_glow)
    for rain in _role_objects(scene, "rain"):
        sky_module.tint(rain, current.fog_color, 1.0)

    scene.view_settings.exposure = recipe.exposure + settings.exposure_offset
    settings.last_summary = _summary(settings, current)


def _is_morning(settings: MCSP_Settings) -> bool:
    if settings.sun_control_mode == "MANUAL":
        return False
    return settings.time_of_day < 6000.0 or settings.time_of_day >= 18000.0


def _summary(settings: MCSP_Settings, current) -> str:
    weather = settings.bl_rna.properties["weather"].enum_items[settings.weather].name
    if settings.sun_control_mode == "MANUAL":
        return f"{weather}，手动太阳"
    minutes = int(((settings.time_of_day + 6000.0) % 24000.0) * 60 / 1000)
    return f"{weather}，{minutes // 60:02d}:{minutes % 60:02d}，{'月光' if current.moonlight else '阳光'}"


def _add_stars(nodes, link, color, y: float):
    """夜空的星星，只出现在地平线以上。"""
    coordinates = nodes.new("ShaderNodeTexCoord")
    coordinates.location = (-900, y + 330)
    stars = nodes.new("ShaderNodeTexVoronoi")
    stars.location = (-700, y + 330)
    stars.inputs["Scale"].default_value = 95.0
    dot = nodes.new("ShaderNodeMath")
    dot.operation = "LESS_THAN"
    dot.inputs[1].default_value = 0.085
    dot.location = (-500, y + 400)
    vary = nodes.new("ShaderNodeSeparateColor")
    vary.location = (-500, y + 240)
    power = nodes.new("ShaderNodeMath")
    power.operation = "POWER"
    power.inputs[1].default_value = 5.0
    power.location = (-320, y + 240)
    split = nodes.new("ShaderNodeSeparateXYZ")
    split.location = (-700, y + 560)
    above = nodes.new("ShaderNodeMath")
    above.operation = "GREATER_THAN"
    above.inputs[1].default_value = 0.02
    above.location = (-500, y + 560)
    first = nodes.new("ShaderNodeMath")
    first.operation = "MULTIPLY"
    first.location = (-150, y + 330)
    second = nodes.new("ShaderNodeMath")
    second.operation = "MULTIPLY"
    second.location = (20, y + 330)
    brightness = nodes.new("ShaderNodeMath")
    brightness.name = "MCSP Star Brightness"
    brightness.operation = "MULTIPLY"
    brightness.location = (190, y + 330)
    brightness.inputs[1].default_value = 0.0
    add = nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs[0].default_value = 1.0
    add.location = (350, y)
    link(coordinates.outputs["Generated"], stars.inputs["Vector"])
    link(coordinates.outputs["Generated"], split.inputs[0])
    link(stars.outputs["Distance"], dot.inputs[0])
    link(stars.outputs["Color"], vary.inputs[0])
    link(vary.outputs[0], power.inputs[0])
    link(split.outputs["Z"], above.inputs[0])
    link(dot.outputs[0], first.inputs[0])
    link(power.outputs[0], first.inputs[1])
    link(first.outputs[0], second.inputs[0])
    link(above.outputs[0], second.inputs[1])
    link(second.outputs[0], brightness.inputs[0])
    link(color, add.inputs[6])
    link(brightness.outputs[0], add.inputs[7])
    return add.outputs[2]


def _apply_world(scene, recipe: LightingRecipe, settings: MCSP_Settings, notes: list[str], rig=None) -> None:
    world_name = WORLD_PREFIX + _safe_name(recipe.pack_name)
    world = bpy.data.worlds.get(world_name) or bpy.data.worlds.new(world_name)
    world[TAG] = True
    if settings.replace_environment and rig is not None and rig.world is not None:
        world["mcsp_bridge_mineimator_source_world"] = rig.world.name
        notes.append(f"已保留 Mine-imator 原来的天空 {rig.world.name}")
    world.use_nodes = True
    nodes = world.node_tree.nodes
    nodes.clear()

    link = world.node_tree.links.new
    output = nodes.new("ShaderNodeOutputWorld")
    output.name = "MCSP World Output"
    output.location = (920, 20)
    light_path = nodes.new("ShaderNodeLightPath")
    light_path.location = (500, 380)
    background_mix = nodes.new("ShaderNodeMixShader")
    background_mix.location = (720, 100)
    link(light_path.outputs["Is Camera Ray"], background_mix.inputs[0])
    link(background_mix.outputs["Shader"], output.inputs["Surface"])

    elevation, rotation = _sky_angles(scene, settings, _sun_direction(scene, settings, rig))
    # 照亮场景的天空不含太阳圆盘，否则会和太阳灯重复照明
    for index, (background_name, sky_name, label) in enumerate((
        ("MCSP Sky Light", "MCSP Ambient Sky", "照亮场景"),
        ("MCSP Visible Sky", "MCSP Atmospheric Sky", "相机看到的天空"),
    )):
        y = -260 + index * 620
        sky = nodes.new("ShaderNodeTexSky")
        sky.name = sky_name
        sky.label = label
        sky.location = (-280, y)
        sky_types = {item.identifier for item in sky.bl_rna.properties["sky_type"].enum_items}
        sky.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in sky_types else "NISHITA"
        sky.sun_elevation = elevation
        sky.sun_rotation = rotation
        sky.sun_disc = index == 1
        sky.sun_size = math.radians(recipe.sun_disc_angle_degrees)
        sky.sun_intensity = recipe.sun_disc_intensity
        sky.air_density = recipe.sky_air_density
        if hasattr(sky, "aerosol_density"):
            sky.aerosol_density = recipe.sky_dust_density
        elif hasattr(sky, "dust_density"):
            sky.dust_density = recipe.sky_dust_density
        sky.ozone_density = recipe.sky_ozone_density
        color = sky.outputs["Color"]
        for suffix, blend, x in ((" Tint", "MULTIPLY", 0), (" Base", "ADD", 200)):
            mix = nodes.new("ShaderNodeMix")
            mix.name = background_name + suffix
            mix.data_type = "RGBA"
            mix.blend_type = blend
            mix.inputs[0].default_value = 1.0
            mix.location = (x, y)
            link(color, mix.inputs[6])
            color = mix.outputs[2]
        background = nodes.new("ShaderNodeBackground")
        background.name = background_name
        background.label = label
        background.location = (500, y)
        if index == 1:
            color = _add_stars(nodes, link, color, y)
        link(color, background.inputs["Color"])
        link(background.outputs["Background"], background_mix.inputs[1 + index])

    if hasattr(world, "sun_threshold"):
        world.sun_threshold = 0.0  # 不从天空再提取一个太阳
    scene.world = world
    scene["mcsp_bridge_world_name"] = world.name
    notes.append("已创建天空")


def _lighting_collection(scene):
    scene_id = str(scene.get("mcsp_bridge_scene_id", ""))
    if not scene_id:
        scene_id = uuid.uuid4().hex
        scene["mcsp_bridge_scene_id"] = scene_id
    collection = next(
        (candidate for candidate in bpy.data.collections if candidate.get("mcsp_bridge_scene_id") == scene_id),
        None,
    )
    if collection is None:
        legacy = bpy.data.collections.get(COLLECTION_NAME)
        if legacy is not None and not legacy.get("mcsp_bridge_scene_id"):
            collection = legacy
        else:
            collection = bpy.data.collections.new(COLLECTION_NAME)
        collection["mcsp_bridge_scene_id"] = scene_id
        scene.collection.children.link(collection)
    elif collection.name not in {child.name for child in scene.collection.children_recursive}:
        scene.collection.children.link(collection)
    return collection


def _apply_sun(scene, recipe: LightingRecipe, settings: MCSP_Settings, notes: list[str], rig=None) -> None:
    collection = _lighting_collection(scene)
    for role in ("sun", "moon"):
        _remove_generated_role(scene, role)

    light_data = bpy.data.lights.new("MCSP Sun", type="SUN")
    light_data[TAG] = True
    if hasattr(light_data, "use_shadow"):
        light_data.use_shadow = True
    sun = bpy.data.objects.new("MCSP Sun", light_data)
    sun[TAG] = True
    sun["mcsp_bridge_role"] = "sun"
    sun["mcsp_bridge_base_angle"] = math.radians(min(recipe.sun_angle_degrees, 3.0))
    if rig is not None and rig.sun is not None and settings.follow_mineimator_environment:
        sun["mcsp_bridge_mineimator_suite"] = rig.suite_id
        notes.append(f"太阳跟随 Mine-imator 环境 {rig.suite_id}")
    else:
        # Mine-imator 场景自带月亮
        moon = sky_module.create_moon()
        moon[TAG] = True
        moon["mcsp_bridge_role"] = "moon"
        collection.objects.link(moon)
        notes.append("已创建太阳和月亮")
    collection.objects.link(sun)


def _hide_legacy_conflicting_environment(scene, notes: list[str]) -> None:
    environment_terms = ("cloud", "fog", "moon", "sky", "star", "sun")
    hidden = []
    for obj in scene.objects:
        lowered = obj.name.lower()
        if "mine-imator" not in lowered or not any(term in lowered for term in environment_terms):
            continue
        if "mcsp_bridge_original_hide_render" not in obj:
            obj["mcsp_bridge_original_hide_render"] = bool(obj.hide_render)
        obj.hide_render = True
        hidden.append(obj.name)
    if hidden:
        notes.append(f"已隐藏 {len(hidden)} 个冲突的 Mine-imator 环境物体")


def _remove_generated_role(scene, role: str) -> None:
    collection = _lighting_collection(scene)
    roles = {role, "cloud_source"} if role == "cloud" else {role}
    for obj in list(collection.objects):
        if obj.get(TAG) and obj.get("mcsp_bridge_role") in roles:
            bpy.data.objects.remove(obj, do_unlink=True)


def _layer_collection_rendered(layer_collection, target, parent_enabled: bool = True) -> bool:
    if layer_collection is None:
        return False
    enabled = parent_enabled and not layer_collection.exclude
    if layer_collection.collection == target:
        return enabled
    return any(
        _layer_collection_rendered(child, target, enabled)
        for child in layer_collection.children
    )


def _generated_role_is_rendered(scene, role: str) -> bool:
    scene_id = str(scene.get("mcsp_bridge_scene_id", ""))
    collection = next(
        (
            candidate
            for candidate in bpy.data.collections
            if scene_id and candidate.get("mcsp_bridge_scene_id") == scene_id
        ),
        None,
    )
    if collection is None or collection.hide_render:
        return False
    layer_roots = [layer.layer_collection for layer in scene.view_layers if layer.layer_collection is not None]
    if layer_roots and not any(_layer_collection_rendered(root, collection) for root in layer_roots):
        return False
    return any(
        obj.get(TAG)
        and obj.get("mcsp_bridge_role") == role
        and not obj.hide_render
        for obj in collection.objects
    )


def _shader_sun_disc_is_rendered(scene) -> bool:
    if scene.world is None or not scene.world.get(TAG) or scene.world.node_tree is None:
        return False
    sky = scene.world.node_tree.nodes.get("MCSP Atmospheric Sky")
    return sky is not None and bool(sky.sun_disc)


def _reconcile_mineimator_environment(
    scene,
    settings: MCSP_Settings,
    rig,
    *,
    shader_sun: bool,
    shader_sun_disc: bool,
    shader_clouds: bool,
    shader_fog: bool,
    notes: list[str] | None = None,
) -> None:
    replacements = {
        "sun_light": settings.replace_environment and shader_sun,
        "sun_disc": settings.replace_environment and shader_sun_disc,
        # Keep the imported moon and stars so Mine-imator night scenes still
        # retain their authored celestial objects.
        "moon_disc": False,
        "stars": False,
        "clouds": settings.replace_environment and shader_clouds,
        "fog": settings.replace_environment and shader_fog,
    }
    hidden = mineimator_compat.reconcile_visibility(rig, replacements, scene)
    scene["mcsp_bridge_mi_sun_replaced"] = replacements["sun_light"]
    scene["mcsp_bridge_mi_sun_disc_replaced"] = replacements["sun_disc"]
    scene["mcsp_bridge_mi_clouds_replaced"] = replacements["clouds"]
    scene["mcsp_bridge_mi_fog_replaced"] = replacements["fog"]
    scene["mcsp_bridge_mi_suite"] = rig.suite_id if rig is not None else ""
    if notes is not None and rig is not None:
        notes.append(f"已隐藏 {hidden} 个被光影替换的 Mine-imator 物体")


def _volume_box(name: str, dimensions: tuple[float, float, float], location, collection, role: str):
    """Create a dependency-free volume container without changing selection state."""
    x, y, z = (0.5 * value for value in dimensions)
    vertices = (
        (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
        (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z),
    )
    faces = (
        (0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
        (1, 5, 6, 2), (2, 6, 7, 3), (4, 0, 3, 7),
    )
    mesh = bpy.data.meshes.new(name + " Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.display_type = "WIRE"
    obj.hide_select = True
    obj[TAG] = True
    obj["mcsp_bridge_role"] = role
    collection.objects.link(obj)
    return obj


def _cloud_volume_field(layer, altitude: float, anchor_x: float, anchor_y: float, collection):
    """Create a horizon-scale field with real silhouettes.

    Lower decks use distributed, overlapping closed forms so Eevee cannot turn
    their lower boundary into a flat white slab. Very high, sparse strata remain
    thin continuous sheets, matching the ray-marched decks used by many packs.
    """
    span = max(4200.0, min(10000.0, 5200.0 + layer.scale * 420.0))
    thickness = max(12.0, min(240.0, layer.thickness))
    if layer.altitude >= 1200.0 and layer.density <= 0.22:
        return _volume_box(
            f"MCSP {layer.name}", (span, span, thickness),
            (anchor_x, anchor_y, altitude + thickness * 0.5), collection, "cloud",
        )

    seed = sum((index + 1) * ord(character) for index, character in enumerate(layer.name))
    rng = random.Random(seed)
    mesh = bpy.data.meshes.new(f"MCSP {layer.name} Volume Mesh")
    bm = bmesh.new()
    cluster_count = 6 + int(layer.coverage * 12.0)
    for cluster in range(cluster_count):
        # A sunflower distribution covers the camera and horizon without the
        # empty center created by the old ring layout.
        radius = (span * 0.43) * math.sqrt((cluster + 0.15) / cluster_count)
        angle = cluster * 2.39996323 + rng.uniform(-0.16, 0.16)
        if cluster == 0:
            center_x, center_y = 0.0, 720.0
        else:
            center_x = math.cos(angle) * radius
            center_y = math.sin(angle) * radius
        center_z = rng.uniform(-thickness * 0.16, thickness * 0.16)
        for lobe in range(2 + cluster % 3):
            result = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
            radius_x = rng.uniform(180.0, 450.0) * (0.72 + layer.coverage * 0.55)
            radius_y = rng.uniform(145.0, 380.0) * (0.72 + layer.coverage * 0.55)
            radius_z = rng.uniform(0.22, 0.48) * thickness
            offset_x = rng.uniform(-radius_x * 0.48, radius_x * 0.48)
            offset_y = rng.uniform(-radius_y * 0.48, radius_y * 0.48)
            offset_z = rng.uniform(-radius_z * 0.24, radius_z * 0.24)
            for vertex in result["verts"]:
                vertex.co.x = vertex.co.x * radius_x + center_x + offset_x
                vertex.co.y = vertex.co.y * radius_y + center_y + offset_y
                vertex.co.z = vertex.co.z * radius_z + center_z + offset_z
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    source = bpy.data.objects.new(f"MCSP {layer.name} Source", mesh)
    source.location = (anchor_x, anchor_y, altitude + thickness * 0.5)
    source.display_type = "WIRE"
    source.hide_select = True
    source.hide_render = True
    source.hide_viewport = True
    source[TAG] = True
    source["mcsp_bridge_role"] = "cloud_source"
    collection.objects.link(source)

    volume_data = bpy.data.volumes.new(f"MCSP {layer.name} Volume")
    obj = bpy.data.objects.new(f"MCSP {layer.name}", volume_data)
    obj.display_type = "WIRE"
    obj.hide_select = True
    obj[TAG] = True
    obj["mcsp_bridge_role"] = "cloud"
    collection.objects.link(obj)
    voxelize = obj.modifiers.new("MCSP Cloud Voxel Union", "MESH_TO_VOLUME")
    voxelize.object = source
    voxelize.resolution_mode = "VOXEL_AMOUNT"
    voxelize.voxel_amount = 192
    voxelize.density = 1.0
    return obj


def _cloud_material(layer, index: int):
    name = f"MCSP Volume - {layer.name}"
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material[TAG] = True
    material.use_nodes = True
    if hasattr(material, "volume_intersection_method"):
        # Cloud formations intentionally contain overlapping closed lobes.
        # FAST treats those intersections as shells and produces hollow rings.
        material.volume_intersection_method = "ACCURATE"
    tree = material.node_tree
    tree.nodes.clear()
    nodes = tree.nodes

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (720, 40)
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.name = "MCSP Cloud Scattering"
    volume.location = (500, 40)
    volume.inputs["Color"].default_value = (*layer.color, 1.0)
    volume.inputs["Anisotropy"].default_value = layer.anisotropy

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-720, 20)
    mapping.vector_type = "POINT"
    # Generated coordinates cover the whole field. Pack scale/size controls the
    # number of large weather cells rather than being multiplied into noise.
    horizontal_frequency = max(8.0, layer.scale * 5.0)
    mapping.inputs["Scale"].default_value = (horizontal_frequency, horizontal_frequency, 1.0)
    mapping.inputs["Rotation"].default_value[2] = math.radians(layer.wind_angle_degrees)

    base_noise = nodes.new("ShaderNodeTexNoise")
    base_noise.name = "MCSP Cloud Shape"
    base_noise.location = (-500, 120)
    base_noise.noise_dimensions = "4D"
    base_noise.inputs["Scale"].default_value = 1.0
    base_noise.inputs["Detail"].default_value = min(8.0, layer.detail)
    base_noise.inputs["Roughness"].default_value = 0.62
    base_noise.inputs["Distortion"].default_value = 0.12
    base_noise.inputs["W"].default_value = index * 7.13
    driver = base_noise.inputs["W"].driver_add("default_value").driver
    driver.expression = f"{index * 7.13:.4f} + frame * {layer.wind_speed * 0.0012:.7f}"

    shape = nodes.new("ShaderNodeValToRGB")
    shape.location = (-250, 150)
    threshold = max(0.40, min(0.67, 0.69 - layer.coverage * 0.22))
    shape.color_ramp.elements[0].position = threshold
    shape.color_ramp.elements[1].position = min(0.88, threshold + 0.035)
    shape.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    shape.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    shape.color_ramp.interpolation = "B_SPLINE"

    detail_noise = nodes.new("ShaderNodeTexNoise")
    detail_noise.name = "MCSP Cloud Erosion"
    detail_noise.location = (-500, -100)
    detail_noise.noise_dimensions = "4D"
    detail_noise.inputs["Scale"].default_value = 4.8
    detail_noise.inputs["Detail"].default_value = min(6.0, max(2.0, layer.detail * 0.65))
    detail_noise.inputs["Roughness"].default_value = 0.7
    detail_noise.inputs["W"].default_value = index * 11.71
    erosion = nodes.new("ShaderNodeMapRange")
    erosion.location = (-250, -90)
    erosion.clamp = True
    erosion.inputs["From Min"].default_value = 0.0
    erosion.inputs["From Max"].default_value = 1.0
    erosion.inputs["To Min"].default_value = max(0.18, 1.0 - layer.erosion)
    erosion.inputs["To Max"].default_value = 1.0

    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry.location = (-900, -360)
    object_info = nodes.new("ShaderNodeObjectInfo")
    object_info.location = (-900, -500)
    local_position = nodes.new("ShaderNodeVectorMath")
    local_position.operation = "SUBTRACT"
    local_position.location = (-670, -390)
    normalized_position = nodes.new("ShaderNodeVectorMath")
    normalized_position.operation = "SCALE"
    normalized_position.inputs["Scale"].default_value = 1.0 / max(4200.0, min(10000.0, 5200.0 + layer.scale * 420.0))
    normalized_position.location = (-470, -210)
    separate = nodes.new("ShaderNodeSeparateXYZ")
    separate.location = (-470, -390)
    absolute = nodes.new("ShaderNodeMath")
    absolute.operation = "ABSOLUTE"
    absolute.location = (-260, -390)
    vertical = nodes.new("ShaderNodeMapRange")
    vertical.location = (-60, -330)
    vertical.clamp = True
    vertical.inputs["From Min"].default_value = 0.0
    vertical.inputs["From Max"].default_value = max(1.0, layer.thickness * 0.5)
    vertical.inputs["To Min"].default_value = 1.0
    vertical.inputs["To Max"].default_value = 0.0

    multiply_shape = nodes.new("ShaderNodeMath")
    multiply_shape.operation = "MULTIPLY"
    multiply_shape.location = (30, 100)
    multiply_vertical = nodes.new("ShaderNodeMath")
    multiply_vertical.operation = "MULTIPLY"
    multiply_vertical.location = (230, 80)
    density = nodes.new("ShaderNodeMath")
    density.operation = "MULTIPLY"
    # Principled Volume density is measured per Blender unit. Minecraft cloud
    # option values are shape weights, not extinction coefficients; applying
    # them literally turns a hundred-unit slab into an opaque flat ceiling.
    if layer.altitude >= 1200.0 and layer.density <= 0.22:
        # Long grazing paths through a horizon-scale sheet need far less
        # extinction than compact cumulus formations.
        extinction = max(0.000003, layer.density * 0.00008)
    else:
        extinction = max(0.002, layer.density * 0.12)
    density.inputs[1].default_value = extinction
    density.location = (390, 80)

    tree.links.new(normalized_position.outputs["Vector"], mapping.inputs["Vector"])
    tree.links.new(mapping.outputs["Vector"], base_noise.inputs["Vector"])
    tree.links.new(mapping.outputs["Vector"], detail_noise.inputs["Vector"])
    tree.links.new(base_noise.outputs["Fac"], shape.inputs["Fac"])
    tree.links.new(detail_noise.outputs["Fac"], erosion.inputs["Value"])
    tree.links.new(shape.outputs["Color"], multiply_shape.inputs[0])
    tree.links.new(erosion.outputs["Result"], multiply_shape.inputs[1])
    tree.links.new(geometry.outputs["Position"], local_position.inputs[0])
    tree.links.new(object_info.outputs["Location"], local_position.inputs[1])
    tree.links.new(local_position.outputs["Vector"], normalized_position.inputs[0])
    tree.links.new(local_position.outputs["Vector"], separate.inputs["Vector"])
    tree.links.new(separate.outputs["Z"], absolute.inputs[0])
    tree.links.new(absolute.outputs[0], vertical.inputs["Value"])
    if layer.altitude >= 1200.0 and layer.density <= 0.22:
        tree.links.new(multiply_shape.outputs[0], multiply_vertical.inputs[0])
        tree.links.new(vertical.outputs["Result"], multiply_vertical.inputs[1])
        tree.links.new(multiply_vertical.outputs[0], density.inputs[0])
    else:
        # Closed cumulus forms already provide their soft three-dimensional
        # boundary; using Object Info for a second fade is unreliable in Eevee
        # volume evaluation and can erase the entire layer.
        tree.links.new(multiply_shape.outputs[0], density.inputs[0])
    density_output = density.outputs[0]
    if not (layer.altitude >= 1200.0 and layer.density <= 0.22):
        volume_info = nodes.new("ShaderNodeVolumeInfo")
        volume_info.location = (250, -120)
        grid_density = nodes.new("ShaderNodeMath")
        grid_density.operation = "MULTIPLY"
        grid_density.location = (410, -60)
        tree.links.new(density_output, grid_density.inputs[0])
        tree.links.new(volume_info.outputs["Density"], grid_density.inputs[1])
        density_output = grid_density.outputs[0]
    tree.links.new(density_output, volume.inputs["Density"])
    tree.links.new(volume.outputs["Volume"], output.inputs["Volume"])
    return material


def _apply_clouds(scene, recipe: LightingRecipe, settings: MCSP_Settings, notes: list[str]) -> int:
    _remove_generated_role(scene, "cloud")
    collection = _lighting_collection(scene)
    anchor = scene.camera.matrix_world.translation if scene.camera else Vector((0.0, 0.0, 0.0))
    raining = settings.weather == "RAIN"
    if settings.cloud_style == "VOLUMETRIC" and recipe.cloud_layers:
        for index, layer in enumerate(recipe.cloud_layers):
            altitude = anchor.z + max(24.0, min(5000.0, layer.altitude))
            obj = _cloud_volume_field(layer, altitude, anchor.x, anchor.y, collection)
            obj.data.materials.append(_cloud_material(layer, index))
        notes.append(f"已创建 {len(recipe.cloud_layers)} 层体积云")
        count = len(recipe.cloud_layers)
    else:
        if settings.cloud_style == "VOLUMETRIC":
            notes.append("这个光影包没有可识别的体积云参数，改用方块云")
        coverage = recipe.cloud_layers[0].coverage if recipe.cloud_layers else 0.5
        clouds = sky_module.create_block_clouds(1.0 if raining else 0.35 + 0.3 * coverage, anchor.z + 105.0, anchor)
        clouds[TAG] = True
        clouds["mcsp_bridge_role"] = "cloud"
        clouds["blocky"] = True
        collection.objects.link(clouds)
        notes.append("已创建方块云")
        count = 1
    if scene.camera:
        scene.camera.data.clip_end = max(scene.camera.data.clip_end, 8000.0)
    return count


def _apply_rain(scene, settings: MCSP_Settings, notes: list[str]) -> None:
    _remove_generated_role(scene, "rain")
    if settings.weather != "RAIN":
        return
    anchor = scene.camera.matrix_world.translation if scene.camera else Vector((0.0, 0.0, 10.0))
    rain = sky_module.create_rain(anchor)
    rain[TAG] = True
    rain["mcsp_bridge_role"] = "rain"
    _lighting_collection(scene).objects.link(rain)
    notes.append("已在相机周围创建雨丝")


def _apply_fog_volume(scene, recipe: LightingRecipe, settings: MCSP_Settings, notes: list[str]) -> bool:
    collection = _lighting_collection(scene)
    for obj in list(collection.objects):
        if obj.get("mcsp_bridge_role") == "fog":
            bpy.data.objects.remove(obj, do_unlink=True)
    if recipe.fog_density <= 0.0 and settings.weather == "CLEAR":
        return False
    anchor_x, anchor_y, anchor_z = scene.camera.matrix_world.translation if scene.camera else (0.0, 0.0, 0.0)
    height = max(35.0, recipe.fog_height)
    fog = _volume_box(
        "MCSP Ground Atmosphere",
        (1400.0, 1400.0, height),
        (anchor_x, anchor_y, anchor_z + height * 0.32),
        collection,
        "fog",
    )
    material = bpy.data.materials.get(FOG_MATERIAL) or bpy.data.materials.new(FOG_MATERIAL)
    material[TAG] = True
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    volume = tree.nodes.new("ShaderNodeVolumePrincipled")
    volume.name = "MCSP Fog Volume"
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.72
    noise.inputs["W"].default_value = 2.7
    noise_driver = noise.inputs["W"].driver_add("default_value").driver
    noise_driver.expression = "2.7 + frame * 0.0007"
    variation = tree.nodes.new("ShaderNodeMapRange")
    variation.clamp = True
    variation.inputs["From Min"].default_value = 0.0
    variation.inputs["From Max"].default_value = 1.0
    variation.inputs["To Min"].default_value = max(0.15, 1.0 - recipe.fog_noise)
    variation.inputs["To Max"].default_value = 1.0
    density = tree.nodes.new("ShaderNodeMath")
    density.name = "MCSP Fog Density"
    density.operation = "MULTIPLY"
    density.inputs[1].default_value = recipe.fog_density
    volume.inputs["Color"].default_value = (*recipe.fog_color, 1.0)
    volume.inputs["Anisotropy"].default_value = recipe.fog_anisotropy
    tree.links.new(coordinates.outputs["Generated"], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], variation.inputs["Value"])
    tree.links.new(variation.outputs["Result"], density.inputs[0])
    tree.links.new(density.outputs[0], volume.inputs["Density"])
    tree.links.new(volume.outputs["Volume"], output.inputs["Volume"])
    fog.data.materials.append(material)
    notes.append("已创建雾")
    return True


def _material_principled(material):
    if not material.use_nodes or not material.node_tree:
        return None
    return next((node for node in material.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled"), None)


def _apply_materials(scene, recipe: LightingRecipe, notes: list[str]) -> None:
    tuned = water = emissive = 0
    water_terms = ("water", "ocean", "river")
    glass_terms = ("glass", "ice")
    emissive_terms = ("torch", "lantern", "lava", "fire", "glowstone", "sea_lantern", "redstone_lamp", "emissive", "end_rod", "magma")
    foliage_terms = ("tall_grass", "short_grass", "leaves", "vine", "plant", "flower")
    materials = {
        slot.material
        for obj in scene.objects
        for slot in obj.material_slots
        if slot.material is not None
    }
    environment_material_roles = {
        "sun_material", "moon_material", "stars_material", "clouds_material", "fog_material"
    }
    for material in materials:
        if material.get(TAG):
            continue
        if material.get("mi_suite_role") in environment_material_roles:
            continue
        principled = _material_principled(material)
        if principled is None:
            continue
        lowered = material.name.lower()
        is_water = any(term in lowered for term in water_terms)
        is_glass = any(term in lowered for term in glass_terms)
        # 用户在面板里设过发光等级的材质也算发光方块
        is_emissive = blocks.LEVEL_KEY in material or any(term in lowered for term in emissive_terms)
        is_foliage = any(term in lowered for term in foliage_terms)
        if not (is_water or is_glass or is_emissive or is_foliage):
            continue
        roughness = principled.inputs.get("Roughness")
        if is_water and recipe.water_enabled:
            if roughness and not roughness.is_linked:
                roughness.default_value = recipe.water_roughness
            ior = principled.inputs.get("IOR")
            transmission = principled.inputs.get("Transmission Weight")
            base = principled.inputs.get("Base Color")
            alpha = principled.inputs.get("Alpha")
            if ior:
                ior.default_value = recipe.water_ior
            if transmission:
                transmission.default_value = 0.6
            if base and not base.is_linked:
                base.default_value = (*recipe.water_tint, 1.0)
            if alpha:
                alpha.default_value = 0.82
            if hasattr(material, "surface_render_method"):
                material.surface_render_method = "DITHERED"
            water += 1
        elif is_glass:
            transmission = principled.inputs.get("Transmission Weight")
            if transmission:
                transmission.default_value = max(0.65, transmission.default_value)
            if roughness and not roughness.is_linked:
                roughness.default_value = 0.12
        if is_foliage:
            subsurface = principled.inputs.get("Subsurface Weight")
            if subsurface and not subsurface.is_linked:
                subsurface.default_value = max(0.08, subsurface.default_value)
        if is_emissive:
            emission_color = principled.inputs.get("Emission Color")
            base = principled.inputs.get("Base Color")
            level = material.get(blocks.LEVEL_KEY)
            if level is not None or (emission_color and base):
                blocks.set_light_level(material, 15 if level is None else int(level), recipe.emissive_strength)
            emissive += 1
        tuned += 1
    notes.append(f"已调整 {tuned} 个方块材质（水 {water}，发光 {emissive}）")


def _set_if_valid_enum(owner, property_name: str, preferred: str) -> bool:
    try:
        enum_items = owner.bl_rna.properties[property_name].enum_items
        identifiers = {item.identifier for item in enum_items}
        if preferred in identifiers:
            setattr(owner, property_name, preferred)
            return True
    except (AttributeError, KeyError, TypeError):
        pass
    return False


def _apply_color_management(scene, recipe: LightingRecipe, notes: list[str]) -> None:
    _set_if_valid_enum(scene.view_settings, "view_transform", "AgX")
    if not _set_if_valid_enum(scene.view_settings, "look", recipe.contrast_look):
        notes.append("当前 Blender 没有对应的 AgX 对比度预设，已保留原设置")


def _apply_render_quality(scene, recipe: LightingRecipe, settings: MCSP_Settings, notes: list[str]) -> None:
    engines = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    if not scene.render.engine.startswith("BLENDER_EEVEE") and scene.render.engine != "CYCLES":
        scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    render, viewport, volume, raytracing = QUALITY[settings.quality]
    if scene.render.engine == "CYCLES":
        cycles = scene.cycles
        cycles.samples = render * 2
        cycles.preview_samples = viewport * 2
        cycles.use_denoising = True
        cycles.use_preview_denoising = True
    else:
        far = 8000.0 if settings.cloud_style == "VOLUMETRIC" and recipe.cloud_layers and settings.apply_clouds else 400.0
        for name, value in (
            ("taa_render_samples", render),
            ("taa_samples", viewport),
            ("volumetric_samples", volume),
            ("volumetric_tile_size", "4" if settings.quality == "HIGH" else "8"),
            ("volumetric_end", far),
            ("use_volumetric_shadows", settings.quality != "FAST"),
            ("use_raytracing", raytracing),
            ("use_shadows", True),
        ):
            if hasattr(scene.eevee, name):
                setattr(scene.eevee, name, value)
    notes.append(f"渲染质量: {settings.quality}")


def _apply_viewport_compositor(settings: MCSP_Settings, notes: list[str]) -> None:
    changed = 0
    for window in getattr(bpy.context.window_manager, "windows", ()):
        screen = window.screen
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            shading = area.spaces.active.shading
            if hasattr(shading, "use_compositor"):
                try:
                    shading.use_compositor = settings.viewport_compositor
                    changed += 1
                except (TypeError, ValueError):
                    pass
    if changed:
        notes.append(f"已在 {changed} 个视图中开启泛光和调色预览")


def _apply_compositor(scene, recipe: LightingRecipe, notes: list[str], *, depth_haze: bool = True) -> None:
    if not (
        recipe.bloom_enabled
        or recipe.fog_density > 0.0
        or recipe.grade_tint_strength > 0.0
        or recipe.vignette_enabled
        or abs(recipe.saturation - 1.0) > 1e-4
        or abs(recipe.contrast - 1.0) > 1e-4
        or recipe.sharpening > 0.0
    ):
        notes.append("光影包没有启用泛光和调色")
        return
    modern = hasattr(scene, "compositing_node_group")
    if modern:
        tree = scene.compositing_node_group
        if tree is not None and not tree.get(TAG):
            notes.append("检测到自己的合成节点，已保留")
            return
        if tree is None:
            tree = bpy.data.node_groups.new("MCSP ShaderPack Compositor", "CompositorNodeTree")
            tree[TAG] = True
            scene.compositing_node_group = tree
        tree.nodes.clear()
        tree.interface.clear()
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    else:
        if not hasattr(scene, "use_nodes") or not hasattr(scene, "node_tree"):
            notes.append("当前 Blender 没有合成节点树，已跳过调色")
            return
        scene.use_nodes = True
        tree = scene.node_tree
        if tree is None:
            notes.append("无法创建合成节点树，已跳过调色")
            return
        custom_nodes = [node for node in tree.nodes if node.bl_idname not in {"CompositorNodeRLayers", "CompositorNodeComposite"}]
        if custom_nodes and not all(node.get(TAG) for node in custom_nodes):
            notes.append("检测到自己的合成节点，已保留")
            return
        tree.nodes.clear()
    render_layers = tree.nodes.new("CompositorNodeRLayers")
    fog_strength = tree.nodes.new("ShaderNodeMath" if modern else "CompositorNodeMath")
    fog_mix = tree.nodes.new("ShaderNodeMixRGB" if modern else "CompositorNodeMixRGB")
    glare = tree.nodes.new("CompositorNodeGlare")
    hue_sat = tree.nodes.new("CompositorNodeHueSat")
    bright_contrast = tree.nodes.new("CompositorNodeBrightContrast")
    tint = tree.nodes.new("ShaderNodeMixRGB" if modern else "CompositorNodeMixRGB")
    composite = tree.nodes.new("NodeGroupOutput" if modern else "CompositorNodeComposite")
    render_layers.location = (-600, 0)
    fog_strength.location = (-600, -180)
    fog_mix.location = (-340, 0)
    glare.location = (-80, 0)
    hue_sat.location = (170, 0)
    bright_contrast.location = (410, 0)
    tint.location = (620, 0)
    composite.location = (1080, 0)
    for node in (render_layers, fog_strength, fog_mix, glare, hue_sat, bright_contrast, tint, composite):
        node[TAG] = True
    fog_strength.operation = "MULTIPLY"
    fog_strength.inputs[1].default_value = max(0.04, min(0.18, recipe.fog_density * 45.0))
    fog_mix.blend_type = "MIX"
    fog_mix.inputs[2].default_value = (*recipe.fog_color, 1.0)
    if modern:
        glare.inputs["Type"].default_value = "Bloom"
        glare.inputs["Quality"].default_value = "High"
        glare.inputs["Threshold"].default_value = recipe.bloom_threshold
        glare.inputs["Strength"].default_value = recipe.bloom_strength if recipe.bloom_enabled else 0.0
    else:
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.threshold = recipe.bloom_threshold
        glare.mix = (-1.0 + 2.0 * recipe.bloom_strength) if recipe.bloom_enabled else -1.0
    hue_sat.inputs["Saturation"].default_value = recipe.saturation
    bright_contrast.inputs["Brightness" if modern else "Bright"].default_value = 0.0
    bright_contrast.inputs["Contrast"].default_value = (recipe.contrast - 1.0) * 100.0
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = recipe.grade_tint_strength
    tint.inputs[2].default_value = (*recipe.grade_tint, 1.0)
    if depth_haze and recipe.fog_density > 0.0 and "Mist" in render_layers.outputs:
        tree.links.new(render_layers.outputs["Mist"], fog_strength.inputs[0])
        tree.links.new(fog_strength.outputs[0], fog_mix.inputs[0])
        tree.links.new(render_layers.outputs["Image"], fog_mix.inputs[1])
        tree.links.new(fog_mix.outputs["Color" if modern else "Image"], glare.inputs["Image"])
    else:
        tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], hue_sat.inputs["Image"])
    tree.links.new(hue_sat.outputs["Image"], bright_contrast.inputs["Image"])
    grade_output = bright_contrast.outputs["Image"]
    if recipe.sharpening > 0.0:
        try:
            sharpen = tree.nodes.new("CompositorNodeFilter")
            sharpen[TAG] = True
            sharpen.location = (600, 150)
            if modern and "Type" in sharpen.inputs:
                sharpen.inputs["Type"].default_value = "Diamond Sharpen"
                sharpen.inputs["Factor"].default_value = max(0.0, min(1.0, recipe.sharpening))
            elif hasattr(sharpen, "filter_type"):
                sharpen.filter_type = "SHARPEN"
            tree.links.new(grade_output, sharpen.inputs["Image"])
            grade_output = sharpen.outputs["Image"]
        except (RuntimeError, TypeError, ValueError):
            notes.append("当前 Blender 不支持锐化节点，已跳过")
    tree.links.new(grade_output, tint.inputs[1])
    final_output = tint.outputs["Color" if modern else "Image"]
    if recipe.vignette_enabled and recipe.vignette_strength > 0.0:
        ellipse = tree.nodes.new("CompositorNodeEllipseMask")
        blur = tree.nodes.new("CompositorNodeBlur")
        invert = tree.nodes.new("CompositorNodeInvert")
        vignette_amount = tree.nodes.new("ShaderNodeMath" if modern else "CompositorNodeMath")
        vignette = tree.nodes.new("ShaderNodeMixRGB" if modern else "CompositorNodeMixRGB")
        for node in (ellipse, blur, invert, vignette_amount, vignette):
            node[TAG] = True
        ellipse.location = (600, -260)
        if modern:
            ellipse.inputs["Position"].default_value = (0.5, 0.5)
            ellipse.inputs["Size"].default_value = (0.78, 0.78)
        else:
            ellipse.width = 0.78
            ellipse.height = 0.78
        blur.location = (760, -260)
        if modern:
            blur.inputs["Type"].default_value = "Gaussian"
            blur.inputs["Size"].default_value = (160.0, 160.0)
        else:
            blur.filter_type = "GAUSS"
            blur.use_relative = True
            blur.factor_x = 0.12
            blur.factor_y = 0.12
        invert.location = (900, -260)
        vignette_amount.location = (930, -120)
        vignette_amount.operation = "MULTIPLY"
        vignette_amount.inputs[1].default_value = recipe.vignette_strength
        vignette.location = (850, 30)
        vignette.blend_type = "MULTIPLY"
        vignette.inputs[2].default_value = (0.08, 0.10, 0.11, 1.0)
        tree.links.new(ellipse.outputs["Mask"], blur.inputs["Image"])
        tree.links.new(blur.outputs["Image"], invert.inputs["Color"])
        tree.links.new(invert.outputs["Color"], vignette_amount.inputs[0])
        tree.links.new(vignette_amount.outputs[0], vignette.inputs[0])
        tree.links.new(final_output, vignette.inputs[1])
        final_output = vignette.outputs["Color" if modern else "Image"]
    tree.links.new(final_output, composite.inputs["Image"])
    notes.append("已创建泛光、调色和暗角")


def load_pack(scene):
    """读取场景选择的光影包并套用界面里的修改，没有选择时返回内置光照。"""
    settings = scene.mcsp_settings
    if not settings.shaderpack_path:
        return None, look_module.default_recipe()
    pack = parse_shaderpack(bpy.path.abspath(settings.shaderpack_path))
    pack = apply_overrides(pack, settings_ui.overrides_for_pack(scene, pack))
    # 游戏运行时才有的数值，供按天数或时间切换预设的光影包使用
    pack.properties["mcsp.worldDay"] = str(settings.world_day)
    pack.properties["mcsp.timeOfDay"] = str(settings.time_of_day)
    return pack, build_recipe(pack)


def apply_to_scene(scene, settings: MCSP_Settings):
    notes: list[str] = []
    pack, recipe = load_pack(scene)
    scene["mcsp_bridge_recipe"] = recipe.to_json()
    scene["mcsp_bridge_source"] = pack.source_path if pack else ""
    rig = mineimator_compat.find_active_rig(scene)
    if settings.apply_world:
        _apply_world(scene, recipe, settings, notes, rig if settings.replace_environment else None)
    if settings.apply_sun:
        _apply_sun(scene, recipe, settings, notes, rig)
    else:
        _remove_generated_role(scene, "sun")
        _remove_generated_role(scene, "moon")
    shader_cloud_count = 0
    if settings.apply_clouds:
        shader_cloud_count = _apply_clouds(scene, recipe, settings, notes)
    else:
        _remove_generated_role(scene, "cloud")
    shader_fog = False
    if settings.apply_fog:
        shader_fog = _apply_fog_volume(scene, recipe, settings, notes)
    else:
        _remove_generated_role(scene, "fog")
    _apply_rain(scene, settings, notes)
    if settings.apply_materials and recipe.material_tuning:
        _apply_materials(scene, recipe, notes)
    if rig is not None:
        _reconcile_mineimator_environment(
            scene,
            settings,
            rig,
            shader_sun=settings.apply_sun and _generated_role_is_rendered(scene, "sun"),
            shader_sun_disc=settings.apply_world and _shader_sun_disc_is_rendered(scene),
            shader_clouds=shader_cloud_count > 0 and _generated_role_is_rendered(scene, "cloud"),
            shader_fog=shader_fog and _generated_role_is_rendered(scene, "fog"),
            notes=notes,
        )
        scene["mcsp_bridge_mi_fingerprint"] = mineimator_compat.fingerprint(rig, scene)
    elif settings.replace_environment:
        _hide_legacy_conflicting_environment(scene, notes)
    _apply_color_management(scene, recipe, notes)
    _apply_render_quality(scene, recipe, settings, notes)
    if settings.apply_compositor:
        _apply_compositor(scene, recipe, notes, depth_haze=False)
        _apply_viewport_compositor(settings, notes)
    _update_live_sun(scene, settings)
    if pack is not None:
        _write_report(_report_text(pack, recipe, notes))
    if pack is not None:
        settings_ui.sync_scene_options(scene, force=True)
    settings.last_pack = recipe.pack_name
    scene[settings_ui.DIRTY_KEY] = False
    return pack, recipe, notes


_MI_SYNC_GUARD: set[str] = set()
_MI_REAPPLY_PENDING: set[str] = set()


def _reapply_pending_mineimator_scenes():
    pending = list(_MI_REAPPLY_PENDING)
    _MI_REAPPLY_PENDING.clear()
    for scene_name in pending:
        scene = bpy.data.scenes.get(scene_name)
        if scene is None or scene.name in _MI_SYNC_GUARD:
            continue
        settings = getattr(scene, "mcsp_settings", None)
        source = scene.get("mcsp_bridge_source")
        if settings is None or not source or not settings.auto_apply:
            continue
        resolved = Path(bpy.path.abspath(str(source)))
        if not resolved.exists():
            continue
        _MI_SYNC_GUARD.add(scene.name)
        try:
            settings.shaderpack_path = str(resolved)
            apply_to_scene(scene, settings)
        except Exception as exc:
            traceback.print_exc()
            settings.last_summary = f"更新 Mine-imator 场景失败: {exc}"
        finally:
            _MI_SYNC_GUARD.discard(scene.name)
    return None


@persistent
def _mineimator_environment_sync(_scene, _depsgraph) -> None:
    """Keep generated shader effects attached to live Mine-imator controls."""
    for scene in bpy.data.scenes:
        if scene.name in _MI_SYNC_GUARD or not scene.get("mcsp_bridge_source"):
            continue
        settings = getattr(scene, "mcsp_settings", None)
        if settings is None or not settings.replace_environment:
            continue
        rig = mineimator_compat.find_active_rig(scene)
        if rig is None:
            continue

        active_suite_changed = str(scene.get("mcsp_bridge_mi_suite", "")) != rig.suite_id
        expected_world = str(scene.get("mcsp_bridge_world_name", ""))
        shader_world_lost = bool(
            settings.apply_world
            and (
                scene.world is None
                or scene.world.name != expected_world
                or not scene.world.get(TAG)
            )
        )
        if settings.auto_apply and (active_suite_changed or shader_world_lost):
            _MI_REAPPLY_PENDING.add(scene.name)
            if not bpy.app.timers.is_registered(_reapply_pending_mineimator_scenes):
                bpy.app.timers.register(_reapply_pending_mineimator_scenes, first_interval=0.25)
            continue

        current_fingerprint = mineimator_compat.fingerprint(rig, scene)
        if current_fingerprint != str(scene.get("mcsp_bridge_mi_fingerprint", "")):
            _MI_SYNC_GUARD.add(scene.name)
            try:
                _update_live_sun(scene, settings)
                scene["mcsp_bridge_mi_fingerprint"] = current_fingerprint
            finally:
                _MI_SYNC_GUARD.discard(scene.name)

        _reconcile_mineimator_environment(
            scene,
            settings,
            rig,
            shader_sun=_generated_role_is_rendered(scene, "sun"),
            shader_sun_disc=_shader_sun_disc_is_rendered(scene),
            shader_clouds=_generated_role_is_rendered(scene, "cloud"),
            shader_fog=_generated_role_is_rendered(scene, "fog"),
        )


@persistent
def _follow_animation(scene, _depsgraph=None) -> None:
    """时间等滑块插入关键帧后，播放和渲染时跟着更新。"""
    if not scene.get("mcsp_bridge_recipe"):
        return
    animation = scene.animation_data
    if animation is None or (animation.action is None and not animation.drivers):
        return
    _update_live_sun(scene, scene.mcsp_settings)


def _refresh_after_update():
    """升级或重新启用插件后，用新版重建当前文件里已有的光影。"""
    for scene in bpy.data.scenes:
        settings = getattr(scene, "mcsp_settings", None)
        if settings is None or not scene.get("mcsp_bridge_recipe") or not settings.auto_apply:
            continue
        if settings.shaderpack_path and not Path(bpy.path.abspath(settings.shaderpack_path)).exists():
            settings.last_summary = "找不到之前的光影包，请重新选择"
            continue
        try:
            apply_to_scene(scene, settings)
        except Exception as exc:
            traceback.print_exc()
            settings.last_summary = f"更新失败: {exc}"
    return None


def register():
    bpy.utils.register_class(MCSP_Settings)
    bpy.types.Scene.mcsp_settings = PointerProperty(type=MCSP_Settings)
    bpy.app.handlers.depsgraph_update_post.append(_mineimator_environment_sync)
    bpy.app.handlers.frame_change_post.append(_follow_animation)
    bpy.app.timers.register(_refresh_after_update, first_interval=0.25)


def unregister():
    for timer in (_refresh_after_update, _reapply_pending_mineimator_scenes):
        if bpy.app.timers.is_registered(timer):
            bpy.app.timers.unregister(timer)
    bpy.app.handlers.frame_change_post.remove(_follow_animation)
    bpy.app.handlers.depsgraph_update_post.remove(_mineimator_environment_sync)
    del bpy.types.Scene.mcsp_settings
    bpy.utils.unregister_class(MCSP_Settings)
