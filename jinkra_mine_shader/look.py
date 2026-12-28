# SPDX-License-Identifier: GPL-3.0-or-later
"""画面校准，以及随时间、天气变化的光照。

translator/adapters 负责从光影包里找出选项，这里负责把数值换算成 Blender 里合适的强度：
同名选项在不同光影包中含义不同（例如 EXPOSURE 有的是倍数，有的是曝光档位），要结合可选值判断。
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .parser import ShaderPack
from .translator import LightingRecipe, Mapping

Color = tuple[float, float, float]

# 光影包没有声明时使用的四个时段光色，最后一项是强度倍数
_BASE_LIGHT = {
    "morning": (1.0, 0.56, 0.27, 1.0),
    "day": (1.0, 0.93, 0.84, 1.0),
    "evening": (1.0, 0.50, 0.23, 1.0),
    "night": (0.42, 0.58, 1.0, 1.0),
}
_PERIOD_NAMES = {
    # 时段: (BSL 系列后缀, Complementary 系列后缀)
    "morning": ("M", "MORNING"), "day": ("D", "NOON"), "evening": ("E", "MORNING"), "night": ("N", "NIGHT"),
}
# BSL 系列各时段强度的常用默认值，除以它得到“相对默认亮度”
_TYPICAL_INTENSITY = {"morning": 1.2, "day": 1.4, "evening": 1.2, "night": 1.0}
_TYPICAL_AMBIENT = {"morning": 0.35, "day": 0.6, "evening": 0.35, "night": 0.6}


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _smooth(low: float, high: float, value: float) -> float:
    t = _clamp((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _mix(a, b, factor: float):
    return tuple(x + (y - x) * factor for x, y in zip(a, b))


def _linear(color) -> Color:
    return tuple(max(0.0, channel) ** 2.2 for channel in color)


class _Options:
    """按名字读取数值选项，大小写不敏感。"""

    def __init__(self, pack: ShaderPack):
        self.items = {name.upper(): option for name, option in {**pack.constants, **pack.options}.items()}

    def number(self, *names: str) -> float | None:
        for name in names:
            option = self.items.get(name)
            if option is None or not option.enabled or isinstance(option.value, bool):
                continue
            try:
                return float(option.value)
            except (TypeError, ValueError):
                continue
        return None

    def on(self, name: str) -> bool:
        option = self.items.get(name)
        return option is not None and option.enabled and option.value not in (False, 0, "0", "false")

    def choices(self, name: str) -> list[float]:
        values = []
        for choice in getattr(self.items.get(name), "choices", None) or []:
            try:
                values.append(float(choice))
            except (TypeError, ValueError):
                return []
        return values

    def rgb(self, pattern: str) -> Color | None:
        values = [self.number(pattern.format(channel)) for channel in "RGB"]
        if any(value is None for value in values):
            return None
        if any(max(self.choices(pattern.format(channel)) or [0.0]) > 100.0 for channel in "RGB") or max(values) > 10.0:
            values = [value / 255.0 for value in values]
        return tuple(values)


def _palette(options: _Options) -> dict[str, list[float]]:
    palette: dict[str, list[float]] = {}
    for period, (short, long) in _PERIOD_NAMES.items():
        base = _BASE_LIGHT[period]
        color, strength = base[:3], 1.0
        absolute = options.rgb(f"LIGHT_{short}{{}}")
        if absolute:
            color = _linear(absolute)
            strength = (options.number(f"LIGHT_{short}I") or _TYPICAL_INTENSITY[period]) / _TYPICAL_INTENSITY[period]
        elif options.on("LIGHT_COLOR_MULTS"):
            multiplier = options.rgb(f"LIGHT_{long}_{{}}")
            if multiplier:
                color = tuple(a * b for a, b in zip(color, multiplier))
                strength = options.number(f"LIGHT_{long}_I") or 1.0
        elif period != "night":
            multiplier = options.rgb("SUN_{}".format({"morning": "M", "day": "N", "evening": "E"}[period]) + "{}")
            if multiplier:
                color = tuple(a * b for a, b in zip(color, multiplier))
                strength = options.number("SUN_I") or 1.0
        peak = max(max(color), 1e-4)
        palette[period] = [*(channel / peak for channel in color), _clamp(strength, 0.05, 4.0)]

        ambient = options.rgb(f"AMBIENT_{short}{{}}")
        if ambient:
            linear = _linear(ambient)
            peak = max(max(linear), 1e-4)
            relative = (options.number(f"AMBIENT_{short}I") or _TYPICAL_AMBIENT[period]) / _TYPICAL_AMBIENT[period]
            palette["ambient_" + period] = [*(channel / peak for channel in linear), _clamp(relative, 0.05, 4.0)]
    sky = options.rgb("SKY_{}")
    if sky:
        linear = _linear(sky)
        peak = max(max(linear), 1e-4)
        palette["sky"] = [*(channel / peak for channel in linear), _clamp(options.number("SKY_I") or 1.0, 0.1, 3.0)]
    return palette


def calibrate(pack: ShaderPack, recipe: LightingRecipe) -> LightingRecipe:
    """修正翻译结果中与时间无关的部分，并取出各时段的光色。"""
    options = _Options(pack)

    def record(target: str, source: str, raw, applied) -> None:
        recipe.mappings = [mapping for mapping in recipe.mappings if mapping.target != target]
        recipe.mappings.append(Mapping(target, source, raw, applied, "calibrated"))

    # 每个光影包都有天空
    recipe.atmosphere_enabled = True
    recipe.sky_model = "NISHITA"
    recipe.palette = _palette(options)

    exposure = options.number("EXPOSURE")
    choices = options.choices("EXPOSURE")
    if exposure is not None and (exposure <= 0.0 or (choices and min(choices) < 0.0)):
        recipe.exposure = _clamp(exposure, -3.0, 3.0)  # 曝光档位，0 为中性
        record("exposure", "EXPOSURE", exposure, recipe.exposure)
    else:
        multiplier = options.number("TM_EXPOSURE", "T_EXPOSURE")
        if multiplier is not None:
            recipe.exposure = _clamp(math.log2(max(0.05, multiplier)), -3.0, 3.0)
            record("exposure", "TM_EXPOSURE", multiplier, recipe.exposure)

    for name in ("SATURATION", "T_SATURATION"):
        saturation, choices = options.number(name), options.choices(name)
        if saturation is not None and choices and min(choices) >= 0.0:  # 倍数，1 为中性
            vibrance = options.number("VIBRANCE", "T_VIBRANCE")
            saturation += 0.5 * ((vibrance if vibrance is not None else 1.0) - 1.0)
            recipe.saturation = _clamp(saturation, 0.0, 2.0)
            record("saturation", name, saturation, recipe.saturation)
            break
    contrast = options.number("TM_CONTRAST", "T_CONTRAST")
    if contrast is not None:
        recipe.contrast = _clamp(contrast, 0.6, 1.6)
        record("contrast", "TM_CONTRAST", contrast, recipe.contrast)

    # 锐化过强会给方块描黑边
    level = options.number("IMAGE_SHARPENING")
    recipe.sharpening = _clamp(level / 10.0 if level is not None else recipe.sharpening, 0.0, 1.0) * 0.12

    if recipe.bloom_enabled:
        bloom = options.number("BLOOM_INTENSITY", "BLOOM_STRENGTH")
        bloom = 1.0 if bloom is None else bloom / 0.12 if bloom < 0.3 else bloom
        recipe.bloom_strength = _clamp(0.22 * bloom ** 0.7, 0.0, 0.8)
        recipe.bloom_threshold = max(1.5, recipe.bloom_threshold)  # 只让真正的亮处发光，避免整张画面发白

    fog = next((mapping for mapping in recipe.mappings if mapping.target == "fog_density"), None)
    if fog is None or fog.confidence != "semantic":
        multiplier = options.number("FOG_DENSITY")
        recipe.fog_density = 0.0002 * _clamp(1.0 if multiplier is None else multiplier, 0.0, 6.0)
        record("fog_density", "FOG_DENSITY", multiplier, recipe.fog_density)
    elif recipe.fog_density < 0.0015:
        recipe.fog_density *= 0.25
    recipe.fog_anisotropy = _clamp(recipe.fog_anisotropy, 0.3, 0.7)

    recipe.water_enabled = True
    water = options.rgb("WATER_{}")
    if water:
        recipe.water_tint = _linear(water)
        record("water_tint", "WATER_R/G/B", water, recipe.water_tint)
    elif options.rgb("WATERCOLOR_{}"):
        recipe.water_tint = tuple(base * (options.number(f"WATERCOLOR_{channel}") or 100.0) / 100.0
                                  for base, channel in zip((0.05, 0.24, 0.40), "RGB"))
        record("water_tint", "WATERCOLOR_R/G/B", options.rgb("WATERCOLOR_{}"), recipe.water_tint)
    recipe.water_roughness = min(recipe.water_roughness, 0.08)
    recipe.material_tuning = True

    block_light = options.rgb("BLOCKLIGHT_{}")
    if block_light:
        recipe.block_light_color = _linear(block_light)
    strength = options.number("BLOCKLIGHT_I")
    recipe.emissive_strength = _clamp(1.8 * (1.0 if strength is None else strength), 0.5, 12.0)

    for layer in recipe.cloud_layers:
        name = layer.name.upper().replace(" ", "_") + "_COVERAGE"
        choices = options.choices(name)
        if choices and max(choices) >= 1.5:  # 覆盖率倍数，1 为默认
            layer.coverage = _clamp(layer.coverage * 0.5, 0.05, 1.0)
    return recipe


def default_recipe() -> LightingRecipe:
    """没有选择光影包时使用的 Minecraft 风格光照。"""
    pack = ShaderPack(source_path="", name="Minecraft 默认光照")
    recipe = LightingRecipe(pack_name=pack.name, adapter_name="内置", bloom_enabled=True)
    return calibrate(pack, recipe)


# ---------------------------------------------------------------- 时间与天气

WEATHER = (
    ("CLEAR", "晴天", "光影包的正常效果"),
    ("RAIN", "雨天", "阴沉的天空和雨丝"),
    ("FOG", "雾天", "浓雾，远处看不清"),
)


@dataclass
class Look:
    """某个时间和天气下的光照。"""

    moonlight: bool
    light_color: Color
    light_energy: float
    ambient_strength: float
    ambient_tint: Color
    sky_strength: float
    sky_tint: Color
    sky_base: Color
    stars: float
    fog_density: float
    fog_color: Color
    cloud_color: Color
    cloud_glow: float


def sun_vector(time_of_day: float, heading: float = 0.0, tilt: float = math.radians(30.0)) -> Color:
    """指向太阳的方向。0 日出（东，+X），6000 正午，12000 日落（西）。"""
    angle = time_of_day / 24000.0 * 2.0 * math.pi
    x, y, z = math.cos(angle), -math.sin(tilt) * math.sin(angle), math.cos(tilt) * math.sin(angle)
    c, s = math.cos(-heading), math.sin(-heading)
    return x * c - y * s, x * s + y * c, z


def look_at(recipe: LightingRecipe, elevation: float, morning: bool, weather: str) -> Look:
    """根据太阳高度（sin 值）计算光照。"""
    palette = recipe.palette or {key: list(value) for key, value in _BASE_LIGHT.items()}
    night = _smooth(0.02, -0.16, elevation)
    day = _smooth(0.06, 0.42, elevation)
    twilight = "morning" if morning else "evening"

    color = _mix(palette[twilight], palette["day"], day)
    moonlight = elevation < -0.03
    if moonlight:
        color = palette["night"]
        energy = 1.7 * color[3] * _smooth(0.03, 0.22, -elevation)
    else:
        energy = 5.0 * color[3] * _smooth(-0.03, 0.22, elevation) * (recipe.sun_energy / 3.0) ** 0.25

    def ambient(period: str):
        return palette.get("ambient_" + period, [1.0, 1.0, 1.0, 1.0])

    ambient_color = _mix(_mix(ambient(twilight), ambient("day"), day), ambient("night"), night)
    sky = palette.get("sky", [1.0, 1.0, 1.0, 1.0])
    world = _clamp(recipe.world_strength / 0.35, 0.4, 2.0) ** 0.5

    look = Look(
        moonlight=moonlight,
        light_color=tuple(color[:3]),
        light_energy=energy,
        ambient_strength=0.075 * world * ambient_color[3] ** 0.5,
        ambient_tint=_mix((1.0, 1.0, 1.0), ambient_color[:3], 0.35),
        sky_strength=0.15 * _clamp(recipe.sky_strength / 0.35, 0.4, 2.0) * sky[3],
        sky_tint=_mix((1.0, 1.0, 1.0), sky[:3], 0.3 * day),
        sky_base=tuple(channel * night for channel in (0.020, 0.036, 0.085)),
        stars=night,
        fog_density=recipe.fog_density * (1.0 + 1.0 * (1.0 - day)),
        fog_color=_mix(_mix((1.0, 0.72, 0.5), (0.62, 0.76, 0.95), day), (0.10, 0.15, 0.28), night),
        cloud_color=_mix(_mix((1.0, 0.80, 0.68), (1.0, 1.0, 1.0), day), (0.10, 0.14, 0.26), night),
        cloud_glow=0.25 + 0.5 * day,
    )
    if weather == "RAIN":
        grey = (0.62, 0.68, 0.76)
        look.light_energy *= 0.12
        look.light_color = _mix(look.light_color, grey, 0.7)
        look.ambient_strength *= 0.75
        look.sky_strength *= 0.45
        look.sky_tint = grey
        look.stars = 0.0
        look.sky_base = _mix((0.15, 0.17, 0.20), (0.010, 0.014, 0.024), night)
        look.fog_density = max(look.fog_density * 4.0, 0.0035)
        look.fog_color = _mix((0.42, 0.47, 0.53), (0.05, 0.07, 0.11), night)
        look.cloud_color = _mix((0.36, 0.39, 0.44), (0.05, 0.06, 0.09), night)
    elif weather == "FOG":
        look.light_energy *= 0.45
        look.stars *= 0.2
        look.sky_strength *= 0.5
        look.sky_base = _mix((0.42, 0.46, 0.50), (0.010, 0.014, 0.022), night)
        look.fog_density = max(look.fog_density * 8.0, 0.016)
        look.fog_color = _mix(look.fog_color, (0.75, 0.79, 0.83), 0.6 * (1.0 - night))
    return look
