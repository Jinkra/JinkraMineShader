# SPDX-License-Identifier: GPL-3.0-or-later
"""方块材质：程序生成的 16×16 像素贴图、PBR 参数和 0–15 级自发光。

贴图全部由代码绘制，不包含 Mojang 的素材。
"""

from __future__ import annotations

import random

import bpy

SIZE = 16
MATERIAL_PREFIX = "mc_"
LEVEL_KEY = "jinkra_light_level"
UV_NAME = "MC Block UV"

# 每一项：中文名、绘制方式、主色 (sRGB 0–255)、粗糙度、金属度、发光等级
BLOCKS = {
    "grass_block": ("草方块", "grass", (106, 158, 62), 0.95, 0.0, 0),
    "dirt": ("泥土", "noise", (134, 96, 67), 0.95, 0.0, 0),
    "stone": ("石头", "stone", (125, 125, 125), 0.85, 0.0, 0),
    "cobblestone": ("圆石", "cobble", (122, 122, 122), 0.9, 0.0, 0),
    "stone_bricks": ("石砖", "bricks_large", (122, 121, 122), 0.8, 0.0, 0),
    "bricks": ("红砖", "bricks", (151, 97, 83), 0.85, 0.0, 0),
    "sand": ("沙子", "noise", (219, 207, 163), 1.0, 0.0, 0),
    "snow_block": ("雪", "noise", (249, 254, 254), 0.7, 0.0, 0),
    "oak_log": ("橡木原木", "log", (109, 85, 50), 0.85, 0.0, 0),
    "oak_planks": ("橡木木板", "planks", (162, 130, 78), 0.75, 0.0, 0),
    "oak_leaves": ("橡树树叶", "leaves", (72, 118, 38), 0.8, 0.0, 0),
    "glass": ("玻璃", "glass", (200, 225, 230), 0.05, 0.0, 0),
    "water": ("水", "plain", (50, 95, 160), 0.05, 0.0, 0),
    "ice": ("冰", "stone", (145, 183, 253), 0.1, 0.0, 0),
    "obsidian": ("黑曜石", "stone", (24, 17, 36), 0.15, 0.0, 0),
    "coal_ore": ("煤矿石", "ore", (40, 40, 40), 0.85, 0.0, 0),
    "iron_ore": ("铁矿石", "ore", (216, 175, 147), 0.75, 0.0, 0),
    "gold_ore": ("金矿石", "ore", (252, 238, 75), 0.7, 0.0, 0),
    "redstone_ore": ("红石矿石", "ore", (255, 30, 20), 0.75, 0.0, 0),
    "lapis_ore": ("青金石矿石", "ore", (32, 70, 190), 0.75, 0.0, 0),
    "diamond_ore": ("钻石矿石", "ore", (92, 236, 230), 0.6, 0.0, 0),
    "iron_block": ("铁块", "metal", (220, 220, 220), 0.3, 1.0, 0),
    "gold_block": ("金块", "metal", (246, 208, 61), 0.22, 1.0, 0),
    "diamond_block": ("钻石块", "metal", (98, 237, 228), 0.12, 0.0, 0),
    "glowstone": ("荧石", "glow", (232, 184, 98), 0.7, 0.0, 15),
    "sea_lantern": ("海晶灯", "glow", (190, 222, 214), 0.5, 0.0, 15),
    "redstone_lamp": ("红石灯", "glow", (228, 158, 92), 0.6, 0.0, 15),
    "lava": ("岩浆", "glow", (232, 100, 18), 0.6, 0.0, 15),
}


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def _paint(block_id: str, style: str, color) -> list[tuple[float, float, float, float]]:
    """按行自下而上返回 256 个 sRGB 像素。"""
    rng = random.Random(block_id + style)
    base = [channel / 255.0 for channel in color]

    def shade(factor: float, tint=base, alpha: float = 1.0):
        return (_clamp(tint[0] * factor), _clamp(tint[1] * factor), _clamp(tint[2] * factor), alpha)

    noise = [[rng.choice((0.86, 0.93, 1.0, 1.0, 1.07, 1.12)) for _ in range(SIZE)] for _ in range(SIZE)]
    seeds = [(rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0.8, 1.15)) for _ in range(9)]
    gems = [(rng.randint(2, 13), rng.randint(2, 13)) for _ in range(6)]
    pixels = []
    for y in range(SIZE):
        for x in range(SIZE):
            n = noise[y][x]
            if style == "noise" or style == "grass":
                pixel = shade(n)
            elif style == "stone":
                pixel = shade(0.5 + 0.25 * noise[y][x // 3] + 0.25 * noise[y // 2][x // 5])
            elif style == "cobble":
                ranked = sorted((min(abs(x - sx), SIZE - abs(x - sx)) ** 2 + min(abs(y - sy), SIZE - abs(y - sy)) ** 2, tone)
                                for sx, sy, tone in seeds)
                pixel = shade(0.6 if ranked[1][0] - ranked[0][0] < 5 else ranked[0][1] * (0.94 + 0.06 * n))
            elif style in {"bricks", "bricks_large"}:
                height, width = (4, 8) if style == "bricks" else (8, 16)
                row = y // height
                mortar = y % height == 0 or (x + (width // 2) * (row % 2)) % width == 0
                pixel = shade(0.62 if mortar and style != "bricks" else n * 0.97)
                if mortar and style == "bricks":
                    pixel = shade(n * 0.95, (0.62, 0.6, 0.57))
            elif style == "log":
                pixel = shade((0.72, 1.0, 0.86, 1.1)[(x + (y // 5) * (x % 3 == 0)) % 4] * (0.95 + 0.05 * n))
            elif style == "log_top":
                ring = max(abs(x - 7.5), abs(y - 7.5))
                pixel = shade(0.8 if ring > 7 else (1.45 if int(ring) % 2 else 1.7))
            elif style == "planks":
                seam = y % 4 == 0 or (x == (5, 13, 2, 10)[y // 4] and y % 4)
                pixel = shade(0.68 if seam else 0.55 + 0.45 * noise[y][x // 4])
            elif style == "leaves":
                hole = rng.random() < 0.2
                pixel = shade(rng.choice((0.65, 0.85, 1.0, 1.2, 1.35)), alpha=0.0 if hole else 1.0)
            elif style == "glass":
                edge = x in (0, 15) or y in (0, 15)
                glint = (x + y in (9, 10, 21) and 2 < x < 13) and 3 < y < 13
                pixel = shade(1.0, alpha=1.0 if edge else 0.6 if glint else 0.12)
            elif style == "ore":
                near = min(abs(x - gx) + abs(y - gy) for gx, gy in gems)
                rock = 0.5 + 0.25 * noise[y][x // 3] + 0.25 * noise[y // 2][x // 5]
                pixel = shade(1.0 if near == 0 else 0.8) if near <= 1 else shade(rock, (0.49, 0.49, 0.49))
            elif style == "metal":
                edge = 0.8 if x == 15 or y == 0 else 1.1 if x == 0 or y == 15 else 1.0
                pixel = shade(edge * (0.98 if (y // 2) % 2 else 1.0))
            elif style == "glow":
                pixel = shade(0.55 + 0.55 * noise[y // 3][x // 3] * n)
            elif style == "grass_side":
                turf = y >= 13 - (noise[0][x] > 1.0) - (noise[1][x] > 1.05)
                pixel = shade(n) if turf else shade(n, (0.525, 0.376, 0.263))
            else:
                pixel = shade(1.0)
            pixels.append(pixel)
    return pixels


def _image(name: str, style: str, color):
    image = bpy.data.images.get(name)
    if image is not None:
        return image
    image = bpy.data.images.new(name, SIZE, SIZE, alpha=True)
    image.pixels = [channel for pixel in _paint(name, style, color) for channel in pixel]
    image.pack()
    return image


def principled(material):
    if material is None or material.node_tree is None:
        return None
    return next((node for node in material.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled"), None)


def set_light_level(material, level: int, full_strength: float = 3.0) -> bool:
    """按 Minecraft 的 0–15 级设置自发光。15 级的强度由当前光影决定。"""
    node = principled(material)
    if node is None:
        return False
    base = node.inputs["Base Color"]
    emission = node.inputs["Emission Color"]
    if not emission.is_linked:
        if base.is_linked:
            material.node_tree.links.new(base.links[0].from_socket, emission)
        else:
            emission.default_value = base.default_value
    # 游戏里每降一级亮度约为原来的 0.8 倍
    node.inputs["Emission Strength"].default_value = 0.0 if level <= 0 else full_strength * 0.8 ** (15 - level)
    material[LEVEL_KEY] = level
    return True


def block_material(block_id: str, full_strength: float = 3.0):
    """取得方块材质，已经存在时直接复用。"""
    label, style, color, roughness, metallic, level = BLOCKS[block_id]
    name = MATERIAL_PREFIX + block_id
    material = bpy.data.materials.get(name)
    if material is not None and material.get("jinkra_block") == block_id:
        return material
    material = bpy.data.materials.new(name)
    material["jinkra_block"] = block_id
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    nodes, link = tree.nodes, tree.links.new
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (620, 0)
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.location = (300, 0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    link(shader.outputs["BSDF"], output.inputs["Surface"])

    if style == "plain":  # 水
        shader.inputs["Base Color"].default_value = (*(((c / 255.0) ** 2.2) for c in color), 1.0)
        shader.inputs["IOR"].default_value = 1.333
        shader.inputs["Alpha"].default_value = 0.82
        shader.inputs["Transmission Weight"].default_value = 0.6
        ripple = nodes.new("ShaderNodeTexNoise")
        ripple.location = (-200, -300)
        ripple.noise_dimensions = "4D"
        ripple.inputs["Scale"].default_value = 1.6
        ripple.inputs["W"].driver_add("default_value").driver.expression = "frame * 0.012"
        position = nodes.new("ShaderNodeNewGeometry")
        position.location = (-420, -300)
        bump = nodes.new("ShaderNodeBump")
        bump.location = (60, -300)
        bump.inputs["Strength"].default_value = 0.12
        link(position.outputs["Position"], ripple.inputs["Vector"])
        link(ripple.outputs[0], bump.inputs["Height"])
        link(bump.outputs["Normal"], shader.inputs["Normal"])
    else:
        uv = nodes.new("ShaderNodeUVMap")
        uv.location = (-900, 0)
        uv.uv_map = UV_NAME

        def texture(suffix: str, paint_style: str, paint_color, y: float):
            node = nodes.new("ShaderNodeTexImage")
            node.image = _image(f"{name}{suffix}", paint_style, paint_color)
            node.interpolation = "Closest"
            node.location = (-680, y)
            link(uv.outputs["UV"], node.inputs["Vector"])
            return node

        side = texture("", "grass_side" if style == "grass" else style, color, 0)
        color_socket = side.outputs["Color"]
        if style in {"grass", "log"}:
            coordinates = nodes.new("ShaderNodeTexCoord")
            coordinates.location = (-900, 420)
            separate = nodes.new("ShaderNodeSeparateXYZ")
            separate.location = (-680, 420)
            link(coordinates.outputs["Normal"], separate.inputs["Vector"])
            faces = [("_top", "grass" if style == "grass" else "log_top", color, "GREATER_THAN", 0.5)]
            faces.append(("_bottom", "noise", BLOCKS["dirt"][2], "LESS_THAN", -0.5) if style == "grass"
                         else ("_top", "log_top", color, "LESS_THAN", -0.5))
            for index, (suffix, paint_style, paint_color, operation, limit) in enumerate(faces):
                face = texture(suffix, paint_style, paint_color, -300 * (index + 1))
                test = nodes.new("ShaderNodeMath")
                test.operation = operation
                test.inputs[1].default_value = limit
                test.location = (-440, 420 - 180 * index)
                link(separate.outputs["Z"], test.inputs[0])
                mix = nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.location = (-220 + 200 * index, 60)
                link(test.outputs[0], mix.inputs[0])
                link(color_socket, mix.inputs[6])
                link(face.outputs["Color"], mix.inputs[7])
                color_socket = mix.outputs[2]
        link(color_socket, shader.inputs["Base Color"])
        if style in {"leaves", "glass"}:
            link(side.outputs["Alpha"], shader.inputs["Alpha"])
        if style not in {"glass", "metal"}:
            bump = nodes.new("ShaderNodeBump")
            bump.location = (60, -300)
            bump.inputs["Strength"].default_value = 0.25
            bump.inputs["Distance"].default_value = 0.04
            link(color_socket, bump.inputs["Height"])
            link(bump.outputs["Normal"], shader.inputs["Normal"])
    if hasattr(material, "surface_render_method"):
        material.surface_render_method = "DITHERED"
    if style == "plain" and hasattr(material, "use_raytrace_refraction"):
        material.use_raytrace_refraction = True
    if level:
        set_light_level(material, level, full_strength)
    return material


def project_uv(mesh) -> None:
    """新建一层 UV，让贴图按 1 米一格铺满每个面，不改动原有 UV。"""
    layer = mesh.uv_layers.get(UV_NAME) or mesh.uv_layers.new(name=UV_NAME)
    if layer is None:
        raise RuntimeError(f"网格 {mesh.name} 的 UV 图层已满")
    vertices, loops = mesh.vertices, mesh.loops
    for polygon in mesh.polygons:
        x, y, z = (abs(value) for value in polygon.normal)
        origin = [min(vertices[index].co[axis] for index in polygon.vertices) for axis in range(3)]
        for loop_index in polygon.loop_indices:
            # 以每个面自己的角落为起点，方块不在整数坐标上也能对齐
            co = [vertices[loops[loop_index].vertex_index].co[axis] - origin[axis] for axis in range(3)]
            layer.data[loop_index].uv = (co[0], co[1]) if z >= x and z >= y else (co[1], co[2]) if x >= y else (co[0], co[2])


def has_texture(material) -> bool:
    return material is not None and material.node_tree is not None and any(
        node.bl_idname == "ShaderNodeTexImage" and node.image for node in material.node_tree.nodes)


def pixelate(materials) -> int:
    """让已有贴图按像素显示，去掉模糊。返回修改的贴图节点数。"""
    count = 0
    for material in materials:
        if material is None or material.node_tree is None:
            continue
        for node in material.node_tree.nodes:
            if node.bl_idname == "ShaderNodeTexImage" and node.interpolation != "Closest":
                node.interpolation = "Closest"
                count += 1
    return count
