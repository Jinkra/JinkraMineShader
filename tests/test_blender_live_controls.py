"""Blender integration regression for reactive Sun and sky controls."""

import math
import sys
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import jinkra_mine_shader as extension
from jinkra_mine_shader import bridge as addon


extension.register()

try:
    scene = bpy.context.scene
    settings = scene.mcsp_settings
    settings.live_updates = True
    settings.auto_apply = True
    settings.apply_clouds = False
    settings.apply_fog = False
    settings.apply_materials = False
    settings.apply_compositor = False
    settings.shaderpack_path = str(ROOT / "tests" / "fixtures" / "hysteria_adapter")

    pack, _recipe, _notes = addon.apply_to_scene(scene, settings)
    collection = bpy.data.collections[addon.COLLECTION_NAME]
    sun = next(obj for obj in collection.objects if obj.get("mcsp_bridge_role") == "sun")

    base_energy = float(sun["mcsp_bridge_base_energy"])
    base_angle = float(sun["mcsp_bridge_base_angle"])
    settings.sun_strength_multiplier = 2.25
    assert math.isclose(sun.data.energy, base_energy * 2.25, rel_tol=1e-6)

    settings.shadow_softness_multiplier = 1.75
    assert math.isclose(sun.data.angle, base_angle * 1.75, rel_tol=1e-6)

    settings.sun_control_mode = "MANUAL"
    settings.sun_elevation_degrees = 18.0
    settings.sun_azimuth_degrees = 137.0
    sky = scene.world.node_tree.nodes["MCSP Atmospheric Sky"]
    assert math.isclose(sky.sun_elevation, math.radians(18.0), abs_tol=1e-6)
    assert math.isclose(sky.sun_rotation, math.radians(137.0), abs_tol=1e-6)

    manual_rotation = tuple(sun.rotation_euler)
    settings.sun_azimuth_degrees = 191.0
    assert any(abs(a - b) > 1e-4 for a, b in zip(manual_rotation, sun.rotation_euler))

    settings.sun_control_mode = "TIME"
    noon_rotation = tuple(sun.rotation_euler)
    settings.time_of_day = 12000.0
    assert any(abs(a - b) > 1e-4 for a, b in zip(noon_rotation, sun.rotation_euler))

    # A pre-0.3.1 saved scene had no role/base metadata on its generated Sun.
    sun["mcsp_bridge_role"] = "legacy"
    addon._refresh_after_update()
    migrated_sun = next(
        obj for obj in bpy.data.collections[addon.COLLECTION_NAME].objects
        if obj.get("mcsp_bridge_role") == "sun"
    )
    assert "mcsp_bridge_base_energy" in migrated_sun
    assert settings.last_pack == pack.name

    print("BLENDER_LIVE_CONTROLS_OK")
finally:
    extension.unregister()
