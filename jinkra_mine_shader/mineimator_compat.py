"""Compatibility helpers for the Mine-imator Suite + Import extension.

The integration deliberately uses the importer's persistent custom properties
instead of display names.  This keeps it working when Blender adds numeric name
suffixes or the user renames an imported object.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

import bpy
from mathutils import Vector


SUITE_ID_KEY = "mi_suite_id"
ROLE_KEY = "mi_suite_role"
ORIGINAL_RENDER_KEY = "mcsp_bridge_original_hide_render"
ORIGINAL_VIEWPORT_KEY = "mcsp_bridge_original_hide_viewport"


@dataclass
class MineimatorRig:
    suite_id: str
    objects: dict[str, bpy.types.Object]
    world: bpy.types.World | None
    legacy: bool = False

    @property
    def sun(self) -> bpy.types.Object | None:
        candidate = self.objects.get("sun_light")
        if candidate is not None and candidate.type == "LIGHT" and candidate.data.type == "SUN":
            return candidate
        return None


def _scene_environment(scene: bpy.types.Scene) -> Any | None:
    environment = getattr(scene, "mi_environment", None)
    if environment is not None and getattr(environment, "active", False):
        return environment
    return None


def find_active_rig(scene: bpy.types.Scene) -> MineimatorRig | None:
    """Return the active tagged Mine-imator environment without importing it."""
    environment = _scene_environment(scene)
    suite_id = str(getattr(environment, "suite_id", "") or scene.get("mi_suite_active_id", ""))
    if not suite_id:
        for collection in bpy.data.collections:
            if collection.get("mi_suite_active"):
                suite_id = str(collection.get(SUITE_ID_KEY, ""))
                if suite_id:
                    break

    if suite_id:
        objects = {
            str(obj.get(ROLE_KEY)): obj
            for obj in bpy.data.objects
            if obj.get(SUITE_ID_KEY) == suite_id and obj.get(ROLE_KEY)
        }
        world = next(
            (
                candidate
                for candidate in bpy.data.worlds
                if candidate.get(SUITE_ID_KEY) == suite_id and candidate.get(ROLE_KEY) == "world"
            ),
            None,
        )
        if world is None and environment is not None:
            world = bpy.data.worlds.get(str(getattr(environment, "world_name", "")))
        if objects or world is not None:
            return MineimatorRig(suite_id=suite_id, objects=objects, world=world)

    # Pre-suite Bridge imports had version tags but no stable suite roles.  Keep
    # this narrow so ordinary user objects called "Sun" are never commandeered.
    if not scene.get("mi_environment_source"):
        return None
    legacy_objects: dict[str, bpy.types.Object] = {}
    for obj in scene.objects:
        if not obj.get("mi_bridge_version"):
            continue
        lowered = obj.name.lower()
        if obj.type == "LIGHT" and obj.data.type == "SUN" and "sun" in lowered:
            legacy_objects["sun_light"] = obj
        elif "cloud" in lowered:
            legacy_objects["clouds"] = obj
        elif "fog" in lowered:
            legacy_objects["fog"] = obj
        elif "moon" in lowered:
            legacy_objects["moon_disc"] = obj
        elif "star" in lowered:
            legacy_objects["stars"] = obj
        elif "sun" in lowered:
            legacy_objects["sun_disc"] = obj
    if not legacy_objects:
        return None
    world = scene.world if scene.world and scene.world.get("mi_bridge_version") else None
    return MineimatorRig(suite_id="legacy", objects=legacy_objects, world=world, legacy=True)


def sun_direction(rig: MineimatorRig | None) -> Vector | None:
    """Return a normalized world-space vector pointing toward the MI sun."""
    if rig is None or rig.sun is None:
        return None
    stored = rig.sun.get("mi_sun_direction")
    if stored is not None and len(stored) >= 3:
        direction = Vector((float(stored[0]), float(stored[1]), float(stored[2])))
    else:
        direction = -(rig.sun.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0)))
    if direction.length_squared <= 1.0e-12:
        return None
    return direction.normalized()


def sky_angles(rig: MineimatorRig | None) -> tuple[float, float] | None:
    direction = sun_direction(rig)
    if direction is None:
        return None
    elevation = math.asin(max(-1.0, min(1.0, direction.z)))
    rotation = math.atan2(direction.y, direction.x)
    return elevation, rotation


def sun_rotation(rig: MineimatorRig | None):
    direction = sun_direction(rig)
    if direction is None:
        return None
    return (-direction).to_track_quat("-Z", "Y").to_euler()


def _source_hidden_state(scene: bpy.types.Scene | None, rig: MineimatorRig, role: str) -> bool | None:
    if scene is None:
        return None
    environment = _scene_environment(scene)
    if environment is None or str(getattr(environment, "suite_id", "")) != rig.suite_id:
        return None
    if role == "clouds":
        return not bool(getattr(environment, "clouds_show", True))
    if role == "fog":
        return not bool(getattr(environment, "fog_show", True))
    if role == "sun_light":
        return False
    if role == "sun_disc":
        direction = sun_direction(rig)
        return direction is not None and direction.z < -0.15
    return None


def _set_replaced(
    obj: bpy.types.Object,
    replaced: bool,
    *,
    source_hidden: bool | None = None,
) -> None:
    if replaced:
        if ORIGINAL_RENDER_KEY not in obj:
            obj[ORIGINAL_RENDER_KEY] = bool(obj.hide_render)
        if ORIGINAL_VIEWPORT_KEY not in obj:
            obj[ORIGINAL_VIEWPORT_KEY] = bool(obj.hide_viewport)
        obj.hide_render = True
        obj.hide_viewport = True
        return
    if ORIGINAL_RENDER_KEY in obj:
        obj.hide_render = source_hidden if source_hidden is not None else bool(obj[ORIGINAL_RENDER_KEY])
        del obj[ORIGINAL_RENDER_KEY]
    if ORIGINAL_VIEWPORT_KEY in obj:
        obj.hide_viewport = source_hidden if source_hidden is not None else bool(obj[ORIGINAL_VIEWPORT_KEY])
        del obj[ORIGINAL_VIEWPORT_KEY]


def reconcile_visibility(
    rig: MineimatorRig | None,
    replacements: dict[str, bool],
    scene: bpy.types.Scene | None = None,
) -> int:
    """Hide only MI roles currently replaced and restore all other saved roles."""
    if rig is None:
        return 0
    hidden = 0
    for role, obj in rig.objects.items():
        replaced = bool(replacements.get(role, False))
        _set_replaced(obj, replaced, source_hidden=_source_hidden_state(scene, rig, role))
        if replaced:
            hidden += 1
    return hidden


def fingerprint(rig: MineimatorRig | None, scene: bpy.types.Scene | None = None) -> str:
    """Small stable signature used by the depsgraph synchronization handler."""
    direction = sun_direction(rig)
    if rig is None:
        return ""
    values = () if direction is None else tuple(round(float(value), 7) for value in direction)
    world_pointer = rig.world.as_pointer() if rig.world is not None else 0
    environment = _scene_environment(scene) if scene is not None else None
    controls = () if environment is None else (
        round(float(getattr(environment, "time_hours", 0.0)), 6),
        round(float(getattr(environment, "sky_rotation", 0.0)), 6),
        bool(getattr(environment, "clouds_show", True)),
        bool(getattr(environment, "fog_show", True)),
    )
    return repr((rig.suite_id, world_pointer, values, controls))
