# SPDX-License-Identifier: GPL-3.0-or-later
"""示例场景：一座方块小岛，用来马上看到光影效果。"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from .blocks import UV_NAME, block_material

COLLECTION = "JinkraMineShader 示例场景"
RADIUS = 26
WATER_LEVEL = 0

_FACES = (
    ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
    ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
    ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
    ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
    ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
    ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
)
_SEE_THROUGH = {"oak_leaves", "glass", "water"}


def _height(x: int, y: int) -> int:
    distance = math.hypot(x, y) / RADIUS
    hills = 2.2 * math.sin(x * 0.17 + 0.6) * math.cos(y * 0.15) + 1.4 * math.sin((x + y) * 0.11)
    ridge = 9.0 * math.exp(-((x + 13) ** 2 + (y - 13) ** 2) / 60.0)
    return round(3.4 + hills + ridge - 9.5 * distance ** 2.2)


def _world() -> dict[tuple[int, int, int], str]:
    rng = random.Random(20)
    world: dict[tuple[int, int, int], str] = {}
    tops: dict[tuple[int, int], int] = {}
    for x in range(-RADIUS, RADIUS):
        for y in range(-RADIUS, RADIUS):
            top = _height(x, y)
            if top < -6:
                continue
            tops[x, y] = top
            for z in range(max(-6, top - 7), top + 1):
                if top <= WATER_LEVEL + 1:
                    block = "sand"
                elif top >= 9 or z < top - 2:
                    block = "stone"
                else:
                    block = "grass_block" if z == top else "dirt"
                if block == "stone" and rng.random() < 0.035:
                    block = rng.choice(("coal_ore", "iron_ore", "gold_ore", "diamond_ore", "redstone_ore"))
                world[x, y, z] = block

    # 小屋
    floor = 4
    for x in range(-4, 4):
        for y in range(-3, 4):
            for z in range(-2, floor):
                world.setdefault((x, y, z), "cobblestone")
            for z in range(floor, floor + 10):
                world.pop((x, y, z), None)
            world[x, y, floor] = "oak_planks"
            edge_x, edge_y = x in (-4, 3), y in (-3, 3)
            if edge_x or edge_y:
                for z in range(floor + 1, floor + 5):
                    corner = edge_x and edge_y
                    window = z in (floor + 2, floor + 3) and not corner and (x in (-3, -2, 1, 2) if edge_y else y in (-1, 0, 1))
                    door = y == -3 and x in (-1, 0) and z < floor + 4
                    if not door:
                        world[x, y, z] = "oak_log" if corner else "glass" if window else "oak_planks"
    for step in range(5):
        for x in range(-5, 5):
            for y in (-4 + step, 4 - step):
                world[x, y, floor + 5 + step] = "stone_bricks" if x in (-5, 4) else "bricks"
        for x in (-4, 3):
            for y in range(-3 + step, 4 - step):
                world[x, y, floor + 5 + step] = "oak_planks"
    for position in ((-3, 2, floor + 1), (2, 2, floor + 1), (0, 0, floor + 5)):
        world[position] = "glowstone"

    # 门前石板路和路灯
    for y in range(-16, -3):
        for x in (-1, 0):
            if (x, y) in tops and tops[x, y] > WATER_LEVEL:
                world[x, y, tops[x, y]] = "cobblestone"
    for x, y in ((-3, -8), (2, -8), (-3, -14), (2, -14)):
        top = tops.get((x, y), 0)
        for z in range(1, 4):
            world[x, y, top + z] = "oak_log"
        world[x, y, top + 4] = "glowstone"

    # 树
    for x, y in ((9, -7), (12, 3), (-11, -5), (-9, 8), (8, 11), (15, -3), (-15, 2)):
        top = tops.get((x, y), -9)
        if top <= WATER_LEVEL + 1:
            continue
        trunk = rng.randint(4, 6)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(trunk - 2, trunk + 2):
                    spread = 2 if dz < trunk else 1
                    if abs(dx) <= spread and abs(dy) <= spread and not (abs(dx) == spread and abs(dy) == spread and rng.random() < 0.6):
                        world.setdefault((x + dx, y + dy, top + dz), "oak_leaves")
        for z in range(1, trunk + 1):
            world[x, y, top + z] = "oak_log"
    return world


def _build_mesh(block_id: str, positions, world, collection) -> None:
    vertices, faces, uvs = [], [], []
    for x, y, z in positions:
        for (nx, ny, nz), corners in _FACES:
            neighbour = world.get((x + nx, y + ny, z + nz))
            if neighbour is not None and (neighbour not in _SEE_THROUGH or neighbour == block_id == "glass"):
                continue
            start = len(vertices)
            vertices.extend((x + a, y + b, z + c) for a, b, c in corners)
            faces.append((start, start + 1, start + 2, start + 3))
            uvs.extend((0.0, 0.0, 1.0, 0.0, 1.0, 1.0, 0.0, 1.0))
    if not faces:
        return
    mesh = bpy.data.meshes.new(f"MC {block_id}")
    mesh.from_pydata(vertices, [], faces)
    mesh.uv_layers.new(name=UV_NAME).data.foreach_set("uv", uvs)
    mesh.materials.append(block_material(block_id))
    mesh.update()
    collection.objects.link(bpy.data.objects.new(f"MC {block_id}", mesh))


def create(scene):
    """在当前场景中生成示例，返回新建的集合。"""
    collection = bpy.data.collections.new(COLLECTION)
    scene.collection.children.link(collection)
    world = _world()
    grouped: dict[str, list] = {}
    for position, block_id in world.items():
        grouped.setdefault(block_id, []).append(position)
    for block_id, positions in grouped.items():
        _build_mesh(block_id, positions, world, collection)

    span = 400.0
    level = WATER_LEVEL + 0.88
    for name, size, z, block_id in (("MC 水面", span, level, "water"), ("MC 水底", span, -6.0, "sand")):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(-size, -size, z), (size, -size, z), (size, size, z), (-size, size, z)], [], [(0, 1, 2, 3)])
        mesh.uv_layers.new(name=UV_NAME).data.foreach_set("uv", [c * 2 * size for c in (0, 0, 1, 0, 1, 1, 0, 1)])
        mesh.materials.append(block_material(block_id))
        collection.objects.link(bpy.data.objects.new(name, mesh))

    data = bpy.data.cameras.new("MC 示例相机")
    data.lens = 30
    data.clip_end = 8000
    camera = bpy.data.objects.new("MC 示例相机", data)
    camera.location = (17.0, -31.0, 9.5)
    camera.rotation_euler = (Vector((-1.5, 0.0, 6.8)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(camera)
    scene.camera = camera
    return collection
