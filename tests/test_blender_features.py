"""操作按钮、时间、天气、材质、预设和动画。

python 之外需要 Blender：blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
"""

import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import jinkra_mine_shader as extension
from jinkra_mine_shader import blocks, bridge, look, ui

extension.register()
scene = bpy.context.scene
settings = scene.mcsp_settings


def role(name):
    return [obj for obj in bpy.context.scene.objects if obj.get("mcsp_bridge_role") == name]


def fog_density():
    return bpy.data.materials[bridge.FOG_MATERIAL].node_tree.nodes["MCSP Fog Density"].inputs[1].default_value


# 不选光影包也能用，重复应用不会产生多余物体
assert bpy.ops.jinkra.apply() == {"FINISHED"}
count = len(scene.objects)
assert bpy.ops.jinkra.apply() == {"FINISHED"}
assert len(scene.objects) == count
assert len(role("sun")) == len(role("moon")) == len(role("cloud")) == 1
assert not role("rain")

# 昼夜：太阳灯和天空方向一致，夜晚换成月光
sun = role("sun")[0]
sky = scene.world.node_tree.nodes["MCSP Atmospheric Sky"]
for time in (1000.0, 6000.0, 11000.0):
    settings.time_of_day = time
    x, y, z = look.sun_vector(time)
    assert math.isclose(sky.sun_elevation, math.asin(z), abs_tol=1e-4)
    assert math.isclose(math.sin(sky.sun_rotation), x / math.hypot(x, y), abs_tol=1e-3)
    down = sun.rotation_euler.to_matrix() @ Vector((0, 0, -1))
    assert (down + Vector((x, y, z))).length < 1e-3
settings.time_of_day = 6000.0
noon = sun.data.energy
settings.time_of_day = 18000.0
assert 0.0 < sun.data.energy < noon * 0.6 and sun.data.color.b > sun.data.color.r
assert not role("moon")[0].hide_render

# 天气
settings.time_of_day = 6000.0
settings.weather = "RAIN"
assert len(role("rain")) == 1 and role("sun")[0].data.energy < noon * 0.3
settings.weather = "FOG"
assert not role("rain")
assert fog_density() >= 0.015
settings.weather = "CLEAR"
assert fog_density() < 0.002

# 关键帧动画
settings.time_of_day = 1000.0
settings.keyframe_insert("time_of_day", frame=1)
settings.time_of_day = 18000.0
settings.keyframe_insert("time_of_day", frame=50)
scene.frame_set(1)
morning = role("sun")[0].data.energy
scene.frame_set(50)
assert role("sun")[0].data.energy < morning
scene.animation_data_clear()

# 方块材质和发光
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.5, 0.5, 0.5))
for block in blocks.BLOCKS:
    assert bpy.ops.jinkra.block_material(block=block) == {"FINISHED"}
cube = bpy.context.object
assert bpy.ops.jinkra.block_material(block="stone") == {"FINISHED"}
assert bpy.ops.jinkra.light_level(level=12) == {"FINISHED"}
assert cube.active_material[blocks.LEVEL_KEY] == 12
assert bpy.ops.jinkra.block_lights() == {"FINISHED"}
assert len([obj for obj in scene.objects if obj.get("jinkra_role") == ui.LIGHT_ROLE]) == 1
assert bpy.ops.jinkra.pixelate() == {"FINISHED"}

# 光影包和预设
settings.shaderpack_path = str(ROOT / "tests" / "fixtures" / "bliss_adapter")
assert bpy.ops.jinkra.apply() == {"FINISHED"}
options = {item.option_name: item for item in scene.mcsp_shader_option_values}
changed_option = next(item for name, item in options.items() if item.control == "toggle" and "cloud" not in name.lower())
changed_option.bool_value = not changed_option.bool_value
changed_name = changed_option.option_name
assert changed_name in extension.settings_ui.scene_overrides(scene)
settings.cloud_style = "VOLUMETRIC"
assert "blocky" not in role("cloud")[0]
settings.weather = "RAIN"
settings.exposure_offset = 0.5
with tempfile.TemporaryDirectory() as folder:
    preset = str(Path(folder) / "预设.json")
    assert bpy.ops.jinkra.export_preset(filepath=preset) == {"FINISHED"}
    settings.weather = "CLEAR"
    settings.exposure_offset = 0.0
    settings.shaderpack_path = str(ROOT / "tests" / "fixtures" / "hysteria_adapter")
    assert bpy.ops.jinkra.apply() == {"FINISHED"}
    assert bpy.ops.jinkra.import_preset(filepath=preset) == {"FINISHED"}
    assert settings.weather == "RAIN" and settings.exposure_offset == 0.5
    assert settings.shaderpack_path.endswith("bliss_adapter")
    assert changed_name in extension.settings_ui.scene_overrides(scene)

    data = json.loads(Path(preset).read_text(encoding="utf-8"))
    data["settings"]["shaderpack_path"] = "C:\\不存在\\某光影.zip"
    assert any("某光影.zip" in warning for warning in ui.load_preset(scene, data))
    for broken in ("[]", "{}", "不是 JSON"):
        Path(preset).write_text(broken, encoding="utf-8")
        try:
            bpy.ops.jinkra.import_preset(filepath=preset)
        except RuntimeError:
            pass
        else:
            raise AssertionError("损坏的预设应当报错")

    # 选错文件时报错，并保留之前的光影包
    before = settings.shaderpack_path
    bad = Path(folder) / "坏文件.zip"
    bad.write_text("not a zip")
    try:
        bpy.ops.jinkra.choose_shaderpack(filepath=str(bad))
    except RuntimeError as exc:
        assert "ZIP 文件已损坏" in str(exc)
    assert settings.shaderpack_path == before

# 示例场景不影响原场景
objects = set(scene.objects)
assert bpy.ops.jinkra.create_demo() == {"FINISHED"}
assert set(scene.objects) == objects
assert len(bpy.data.scenes) == 2

# 面板都在同一个侧边栏标签里
for cls in (*ui.CLASSES, *extension.settings_ui.CLASSES):
    assert cls.is_registered, cls
    if issubclass(cls, bpy.types.Panel):
        assert cls.bl_category == "MC 光影"

extension.unregister()
extension.register()
extension.unregister()
print("BLENDER_FEATURES_OK")
