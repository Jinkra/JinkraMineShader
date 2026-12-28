"""Blender regression for tagged Mine-imator environment compatibility."""

import math
import sys
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import jinkra_mine_shader as extension
from jinkra_mine_shader import bridge as addon


def tagged_object(name, role, suite_id, collection, data=None):
    obj = bpy.data.objects.new(name, data)
    obj["mi_suite_id"] = suite_id
    obj["mi_suite_role"] = role
    collection.objects.link(obj)
    return obj


extension.register()

try:
    scene = bpy.context.scene
    suite_id = "Renamed Project Root"
    suite = bpy.data.collections.new("Arbitrary Renamed Environment")
    suite["mi_suite_active"] = True
    suite["mi_suite_id"] = suite_id
    scene.collection.children.link(suite)
    scene["mi_suite_active_id"] = suite_id

    source_world = bpy.data.worlds.new("User Renamed MI World")
    source_world["mi_suite_id"] = suite_id
    source_world["mi_suite_role"] = "world"
    source_world.use_nodes = True
    scene.world = source_world

    source_light_data = bpy.data.lights.new("Renamed Source Light Data", "SUN")
    source_sun = tagged_object("No Name Heuristics Here", "sun_light", suite_id, suite, source_light_data)
    source_sun["mi_sun_direction"] = [0.36, -0.48, 0.8]
    source_sun.hide_render = False
    source_sun.hide_viewport = False

    roles = {}
    for role in ("sky_root", "sun_disc", "moon_disc", "stars", "clouds", "fog", "ground"):
        roles[role] = tagged_object(f"renamed-{role}", role, suite_id, suite)

    settings = scene.mcsp_settings
    settings.cloud_style = "VOLUMETRIC"
    settings.auto_apply = False
    settings.apply_world = True
    settings.apply_sun = True
    settings.apply_clouds = True
    settings.apply_fog = True
    settings.apply_materials = False
    settings.apply_compositor = False
    settings.replace_environment = True
    settings.follow_mineimator_environment = True
    settings.shaderpack_path = str(ROOT / "tests" / "fixtures" / "hysteria_adapter")

    addon.apply_to_scene(scene, settings)

    assert scene.world is not source_world
    assert scene.world.get(addon.TAG)
    assert source_world.node_tree.nodes.get("Background") is not None
    generated_suns = [
        obj for obj in scene.objects
        if obj.get("mcsp_bridge_role") == "sun" and obj.get(addon.TAG)
    ]
    assert len(generated_suns) == 1
    generated_sun = generated_suns[0]
    assert source_sun.hide_render and source_sun.hide_viewport
    assert roles["sun_disc"].hide_render
    assert roles["clouds"].hide_render and roles["clouds"].hide_viewport
    assert roles["fog"].hide_render
    assert not roles["moon_disc"].hide_render
    assert not roles["stars"].hide_render
    assert not roles["ground"].hide_render
    assert len([obj for obj in scene.objects if obj.get("mcsp_bridge_role") == "cloud"]) == 3

    # Simulate a Mine-imator live environment update.  Its source light remains
    # hidden, while the shader Sun and Nishita sky follow the new direction.
    source_sun["mi_sun_direction"] = [-0.6, 0.0, 0.8]
    roles["clouds"].hide_render = False
    roles["clouds"].hide_viewport = False
    addon._mineimator_environment_sync(scene, None)
    sky = scene.world.node_tree.nodes["MCSP Atmospheric Sky"]
    assert math.isclose(sky.sun_elevation, math.asin(0.8), abs_tol=1e-6)
    assert math.isclose(sky.sun_rotation, math.pi, abs_tol=1e-6)
    assert roles["clouds"].hide_render and roles["clouds"].hide_viewport
    followed_rotation = tuple(generated_sun.rotation_euler)

    lighting_collection = generated_sun.users_collection[0]
    lighting_collection.hide_render = True
    addon._mineimator_environment_sync(scene, None)
    assert not roles["clouds"].hide_render
    lighting_collection.hide_render = False
    addon._mineimator_environment_sync(scene, None)
    assert roles["clouds"].hide_render

    source_sun["mi_sun_direction"] = [0.0, 0.6, 0.8]
    addon._mineimator_environment_sync(scene, None)
    assert any(abs(a - b) > 1e-4 for a, b in zip(followed_rotation, generated_sun.rotation_euler))

    # Rebuilding is idempotent, and disabling shader clouds restores the exact
    # Mine-imator cloud visibility instead of leaving both cloud systems active.
    addon.apply_to_scene(scene, settings)
    assert len([obj for obj in scene.objects if obj.get("mcsp_bridge_role") == "sun"]) == 1
    assert 0 < len([obj for obj in scene.objects if obj.get("mcsp_bridge_role") == "cloud_source"]) <= 3
    settings.apply_clouds = False
    addon.apply_to_scene(scene, settings)
    assert not roles["clouds"].hide_render
    assert not roles["clouds"].hide_viewport
    assert not [obj for obj in scene.objects if obj.get("mcsp_bridge_role") == "cloud"]
    assert not [obj for obj in scene.objects if obj.get("mcsp_bridge_role") == "cloud_source"]

    # Opting out restores all recorded source states while leaving ground alone.
    settings.replace_environment = False
    addon.apply_to_scene(scene, settings)
    assert not source_sun.hide_render
    assert not roles["sun_disc"].hide_render
    assert not roles["fog"].hide_render

    # Each Blender scene owns an isolated generated-lighting collection.
    other_scene = bpy.data.scenes.new("Second compatibility scene")
    other_settings = other_scene.mcsp_settings
    other_settings.auto_apply = False
    other_settings.apply_clouds = False
    other_settings.apply_fog = False
    other_settings.apply_materials = False
    other_settings.apply_compositor = False
    other_settings.shaderpack_path = settings.shaderpack_path
    addon.apply_to_scene(other_scene, other_settings)
    other_sun = next(obj for obj in other_scene.objects if obj.get("mcsp_bridge_role") == "sun")
    assert other_sun.users_collection[0] is not lighting_collection
    assert any(obj.get("mcsp_bridge_role") == "sun" for obj in scene.objects)

    print("BLENDER_MINEIMATOR_COMPAT_OK")
finally:
    extension.unregister()
