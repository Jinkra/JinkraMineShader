# SPDX-License-Identifier: GPL-3.0-or-later
"""天空里的物体：方块云、方形月亮和雨丝。"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector, noise

CLOUD_CELL = 12.0
CLOUD_THICKNESS = 4.0


def _box(vertices, faces, low, high) -> None:
    start = len(vertices)
    (x0, y0, z0), (x1, y1, z1) = low, high
    vertices.extend(((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                     (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))
    faces.extend(tuple(start + index for index in face) for face in
                 ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))


def _new_object(name: str, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.hide_select = True
    return obj


def _emissive_material(name: str, alpha: float, diffuse: bool = False):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    clear = nodes.new("ShaderNodeBsdfTransparent")
    glow = nodes.new("ShaderNodeEmission")
    glow.name = "MCSP Glow"
    surface = glow.outputs[0]
    if diffuse:
        shade = nodes.new("ShaderNodeBsdfDiffuse")
        shade.name = "MCSP Shade"
        add = nodes.new("ShaderNodeAddShader")
        links.new(shade.outputs[0], add.inputs[0])
        links.new(glow.outputs[0], add.inputs[1])
        surface = add.outputs[0]
    links.new(clear.outputs[0], mix.inputs[1])
    links.new(surface, mix.inputs[2])
    links.new(mix.outputs[0], output.inputs[0])
    if hasattr(material, "surface_render_method"):
        material.surface_render_method = "DITHERED"
    return material


def tint(obj, color, strength: float) -> None:
    """给云、月亮或雨设置颜色。"""
    for slot in obj.material_slots:
        nodes = slot.material.node_tree.nodes
        nodes["MCSP Glow"].inputs["Color"].default_value = (*color, 1.0)
        nodes["MCSP Glow"].inputs["Strength"].default_value = strength
        if "MCSP Shade" in nodes:
            nodes["MCSP Shade"].inputs["Color"].default_value = (*(min(1.0, channel) for channel in color), 1.0)


def create_block_clouds(coverage: float, altitude: float, anchor):
    """Minecraft 原版样式的方块云，随时间缓慢飘动。"""
    size = 90
    limit = 0.34 - 0.62 * max(0.0, min(1.0, coverage))
    filled = {
        (x, y)
        for x in range(-size, size) for y in range(-size, size)
        if noise.noise(Vector((x * 0.13, y * 0.13, 4.7))) + 0.45 * noise.noise(Vector((x * 0.42, y * 0.42, 9.1))) > limit
    }
    vertices, faces = [], []
    remaining = set(filled)
    for x, y in sorted(filled):
        if (x, y) not in remaining:
            continue
        end = x
        while (end + 1, y) in remaining and end - x < 24:
            end += 1
        for column in range(x, end + 1):
            remaining.discard((column, y))
        _box(vertices, faces, (x * CLOUD_CELL, y * CLOUD_CELL, 0.0),
             ((end + 1) * CLOUD_CELL, (y + 1) * CLOUD_CELL, CLOUD_THICKNESS))
    obj = _new_object("MCSP Block Clouds", vertices, faces, _emissive_material("MCSP Block Clouds", 0.86, diffuse=True))
    obj.location = (anchor[0], anchor[1], altitude)
    obj.driver_add("location", 0).driver.expression = f"{anchor[0]:.3f} + (frame * 0.025) % 240"
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    return obj


def create_moon():
    half = 95.0
    obj = _new_object("MCSP Moon", [(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)],
                      [(0, 1, 2, 3)], _emissive_material("MCSP Moon", 1.0))
    obj.visible_shadow = False
    return obj


def place_moon(obj, direction, anchor) -> None:
    direction = Vector(direction).normalized()
    obj.location = Vector(anchor) + direction * 2600.0
    obj.rotation_euler = (-direction).to_track_quat("Z", "Y").to_euler()


def create_rain(anchor, count: int = 5200, radius: float = 34.0, height: float = 30.0):
    """相机周围的雨丝。上下两份相同的雨丝循环下落，动画可以无缝衔接。"""
    rng = random.Random(11)
    vertices, faces = [], []
    for _ in range(count):
        angle, distance = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
        if distance < 1.5:
            continue
        x, y, z = math.cos(angle) * distance, math.sin(angle) * distance, rng.uniform(0, height)
        width, length = 0.012, rng.uniform(0.6, 1.3)
        dx, dy = -math.sin(angle) * width, math.cos(angle) * width
        for copy in (0.0, height):
            start = len(vertices)
            vertices.extend(((x - dx, y - dy, z + copy), (x + dx, y + dy, z + copy),
                             (x + dx, y + dy, z + copy + length), (x - dx, y - dy, z + copy + length)))
            faces.append((start, start + 1, start + 2, start + 3))
    obj = _new_object("MCSP Rain", vertices, faces, _emissive_material("MCSP Rain", 0.3))
    base = anchor[2] - height * 0.5
    obj.location = (anchor[0], anchor[1], base)
    obj.driver_add("location", 2).driver.expression = f"{base:.3f} - (frame * 0.75) % {height}"
    obj.visible_shadow = False
    return obj
