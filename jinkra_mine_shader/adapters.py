"""Universal semantic translation for Iris and OptiFine shaderpack settings.

The module deliberately avoids pack-name checks. It reconstructs a Blender
recipe from option families and their relationships, so an unseen pack can use
the same atmosphere, cloud, grading, water, and lighting path as test packs.
"""

from __future__ import annotations

import math
import re
from typing import TYPE_CHECKING

from .parser import ShaderPack

if TYPE_CHECKING:
    from .translator import LightingRecipe


def _normalized(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _entry(pack: ShaderPack, *aliases: str):
    for alias in aliases:
        wanted = _normalized(alias)
        candidates = []
        for table in (pack.options, pack.constants):
            for name, entry in table.items():
                if _normalized(name) == wanted:
                    priority = 0 if "settings" in entry.source.lower() else 1
                    candidates.append((priority, entry))
        if candidates:
            return min(candidates, key=lambda item: item[0])[1]
        for name, value in pack.properties.items():
            if _normalized(name) == wanted:
                return value
    return None


def _raw(pack: ShaderPack, *aliases: str, default=None):
    entry = _entry(pack, *aliases)
    if entry is None:
        return default
    if hasattr(entry, "enabled"):
        return entry.value if entry.enabled else False
    return entry


def _number(pack: ShaderPack, *aliases: str, default: float) -> float:
    try:
        return float(_raw(pack, *aliases, default=default))
    except (TypeError, ValueError):
        return default


def _enabled(pack: ShaderPack, *aliases: str, default: bool = False) -> bool:
    value = _raw(pack, *aliases, default=default)
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "on", "yes", "1"}


def _present(pack: ShaderPack, *aliases: str) -> bool:
    return _entry(pack, *aliases) is not None


def _kelvin_to_rgb(kelvin: float) -> tuple[float, float, float]:
    temperature = max(1000.0, min(40000.0, kelvin)) / 100.0
    if temperature <= 66.0:
        red = 255.0
        green = 99.4708025861 * math.log(temperature) - 161.1195681661
        blue = 0.0 if temperature <= 19.0 else 138.5177312231 * math.log(temperature - 10.0) - 305.0447927307
    else:
        red = 329.698727446 * ((temperature - 60.0) ** -0.1332047592)
        green = 288.1221695283 * ((temperature - 60.0) ** -0.0755148492)
        blue = 255.0
    return tuple(max(0.0, min(255.0, channel)) / 255.0 for channel in (red, green, blue))


def _record(recipe: "LightingRecipe", target: str, source: str, raw, applied) -> None:
    from .translator import Mapping

    recipe.mappings = [mapping for mapping in recipe.mappings if mapping.target != target]
    recipe.mappings.append(Mapping(target, source, raw, applied, "semantic"))


def _rgb_channels(pack: ShaderPack, stems: tuple[str, ...]) -> tuple[float, float, float] | None:
    records = {**pack.constants, **pack.options}
    normalized_records = {_normalized(name): name for name in records}
    for stem in stems:
        wanted = _normalized(stem)
        names = tuple(normalized_records.get(wanted + channel.lower()) for channel in "RGB")
        if all(names):
            return tuple(_number(pack, name, default=1.0) for name in names)
    return None


def _apply_grading(pack: ShaderPack, recipe: "LightingRecipe") -> int:
    features = 0
    brightness = None
    for aliases in (("GRADE_BRIGHTNESS",), ("TONEMAP_BRIGHTNESS",), ("EXPOSURE_MULTIPLIER",)):
        if _present(pack, *aliases):
            brightness = _number(pack, *aliases, default=1.0)
            break
    stop_bias = 0.0
    auto_raw = _raw(pack, "AUTO_EXPOSURE", default=False)
    auto_enabled = auto_raw not in (False, 0, "0") and "off" not in str(auto_raw).lower()
    if auto_enabled and _present(pack, "AUTO_EXPOSURE_BIAS"):
        stop_bias = _number(pack, "AUTO_EXPOSURE_BIAS", default=0.0)
    elif not auto_enabled and _present(pack, "MANUAL_EXPOSURE_VALUE"):
        stop_bias = _number(pack, "MANUAL_EXPOSURE_VALUE", default=0.0)
    if brightness is not None:
        recipe.exposure = stop_bias + math.log2(max(0.01, brightness))
        _record(recipe, "exposure", "semantic brightness + exposure bias", (brightness, stop_bias), recipe.exposure)
        features += 1
    elif stop_bias:
        recipe.exposure = stop_bias
        _record(recipe, "exposure", "semantic exposure bias", stop_bias, recipe.exposure)
        features += 1

    for aliases in (("GRADE_SATURATION",), ("SATURATION",), ("COLOR_SATURATION",)):
        if _present(pack, *aliases):
            raw_saturation = _number(pack, *aliases, default=1.0)
            if aliases == ("SATURATION",):
                raw_saturation += 1.0
            recipe.saturation = max(0.15, min(2.0, raw_saturation))
            _record(recipe, "saturation", aliases[0], _raw(pack, *aliases), recipe.saturation)
            features += 1
            break
    for aliases in (("GRADE_CONTRAST",), ("TONEMAP_CONTRAST",), ("CONTRAST",)):
        if _present(pack, *aliases):
            recipe.contrast = max(0.5, min(1.8, _number(pack, *aliases, default=1.0)))
            _record(recipe, "contrast", aliases[0], _raw(pack, *aliases), recipe.contrast)
            features += 1
            break

    if _present(pack, "TONEMAP", "TONE_MAPPING", "TONEMAP_OPERATOR"):
        tonemap = str(_raw(pack, "TONEMAP", "TONE_MAPPING", "TONEMAP_OPERATOR", default=""))
        lowered = _normalized(tonemap)
        if "agx" in lowered:
            recipe.contrast_look = "AgX - Medium High Contrast"
            # Several Minecraft AgX implementations include a small display
            # saturation stage that is separate from the user's saturation
            # modifier. Preserve that character in Blender's compositor.
            recipe.saturation = min(2.0, recipe.saturation * 1.18)
        elif any(token in lowered for token in ("filmic", "uncharted", "hejl")):
            recipe.contrast_look = "AgX - Medium High Contrast"
        _record(recipe, "contrast_look", "TONEMAP", tonemap, recipe.contrast_look)
        features += 1

    white_balance = _number(pack, "GRADE_WHITE_BALANCE", "WHITE_BALANCE", "SUN_TEMP", default=6500.0)
    if _present(pack, "GRADE_WHITE_BALANCE", "WHITE_BALANCE", "SUN_TEMP"):
        recipe.white_balance_kelvin = white_balance
        recipe.sun_color = _kelvin_to_rgb(white_balance)
        _record(recipe, "white_balance_kelvin", "white balance / sun temperature", white_balance, white_balance)
        features += 1

    if _present(pack, "VIGNETTE"):
        recipe.vignette_enabled = _enabled(pack, "VIGNETTE", default=False)
        recipe.vignette_strength = 0.32 * _number(pack, "VIGNETTE_INTENSITY", default=1.0)
        features += int(recipe.vignette_enabled)
    recipe.sharpening = _number(pack, "CAS_INTENSITY", "SHARPENING", default=recipe.sharpening)
    return features


def _selected_time_period(pack: ShaderPack) -> str:
    time = float(pack.properties.get("mcsp.timeOfDay", 6000.0)) % 24000.0
    periods = (("Morning", 0.0), ("Noon", 6000.0), ("Evening", 12000.0), ("Night", 18000.0))
    return min(periods, key=lambda item: min(abs(time - item[1]), 24000.0 - abs(time - item[1])))[0]


def _runtime_fog(pack: ShaderPack) -> tuple[str, float] | None:
    if _enabled(pack, "DAILY_WEATHER", "DYNAMIC_WEATHER", default=False):
        day = int(float(pack.properties.get("mcsp.worldDay", 0))) % 10
        uniform_name = f"DAY{day}_UFOG_DENSITY"
        cloudy_name = f"DAY{day}_CFOG_DENSITY"
        if _present(pack, uniform_name, cloudy_name):
            uniform = _number(pack, uniform_name, default=0.0)
            cloudy = _number(pack, cloudy_name, default=0.0)
            return f"weather day {day} fog", uniform + cloudy * 0.35
    period = _selected_time_period(pack)
    uniform_name = f"{period}_UNIFORM_FOG"
    cloudy_name = f"{period}_CLOUDY_FOG"
    if _present(pack, uniform_name, cloudy_name):
        uniform = _number(pack, uniform_name, default=0.0)
        cloudy = _number(pack, cloudy_name, default=0.0)
        return f"{period.lower()} fog", uniform + cloudy * 0.35
    return None


def _apply_atmosphere(pack: ShaderPack, recipe: "LightingRecipe") -> int:
    rayleigh = _number(pack, "AIR_FOG_RAYLEIGH_DENSITY", "RAYLEIGH_DENSITY", default=0.0)
    period = _selected_time_period(pack).upper()
    mie_density_aliases = (
        f"AIR_FOG_MIE_DENSITY_{period}", "AIR_FOG_MIE_DENSITY_NOON",
        "ATMOSPHERE_MIE_DENSITY", "MIE_DENSITY",
    )
    mie_density = _number(pack, *mie_density_aliases, default=0.0)
    haze = _number(pack, "HAZE_AMOUNT", default=0.0) if _present(pack, "HAZE_AMOUNT") else 0.0
    rayleigh_rgb = _rgb_channels(pack, (
        "AIR_FOG_RAYLEIGH", "FOG_COEFFICIENT_RAYLEIGH",
        "SKY_COEFFICIENT_RAYLEIGH", "RAYLEIGH_COEFFICIENT", "RAYLEIGH",
    ))
    mie_rgb = _rgb_channels(pack, (
        "AIR_FOG_MIE", "FOG_COEFFICIENT_MIE", "SKY_COEFFICIENT_MIE",
        "MIE_COEFFICIENT", "MIE",
    ))
    atmosphere_markers = (
        rayleigh > 0.0 or mie_density > 0.0 or haze > 0.0 or rayleigh_rgb is not None or mie_rgb is not None
        or any(any(token in _normalized(name) for token in ("atmosphere", "rayleigh", "mie")) for name in pack.options)
    )
    if not atmosphere_markers:
        return 0

    recipe.atmosphere_enabled = True
    recipe.sky_model = "NISHITA"
    if rayleigh > 0.0:
        recipe.sky_air_density = max(0.35, min(4.0, rayleigh / 0.0007))
    else:
        recipe.sky_air_density = 1.0
    # Aerial Mie/haze belongs in the sky model. It must not automatically
    # create an opaque ground-fog box, which was the source of the gray veil.
    recipe.sky_dust_density = max(0.15, min(2.5, 0.28 + haze * 0.42))
    recipe.sky_ozone_density = 0.85

    if rayleigh_rgb:
        coefficients = rayleigh_rgb
        # Some packs store G/B in ten-times-smaller display units. Detect the
        # coefficient shape rather than a pack name.
        if max(coefficients) <= 10.0 and coefficients[1] < coefficients[0] and coefficients[2] < coefficients[0]:
            coefficients = (coefficients[0], coefficients[1] * 10.0, coefficients[2] * 10.0)
        maximum = max(coefficients) or 1.0
        normalized = tuple(channel / maximum for channel in coefficients)
        recipe.fog_color = tuple(max(0.055, min(0.82, 0.24 + channel * 0.58)) for channel in normalized)

    recipe.fog_anisotropy = max(0.0, min(0.9, _number(
        pack, "AIR_FOG_RAYLEIGH_G", "FOG_ANISOTROPY", "SKY_MIE_G", "FOG_MIE_G", "SKY_MIEG", default=0.42
    )))
    recipe.fog_height = max(24.0, min(500.0, _number(
        pack, "FOG_START_HEIGHT", "FOG_HEIGHT", "AIR_FOG_RAYLEIGH_FALLOFF_HALF_LIFE", default=90.0
    )))
    recipe.fog_noise = 0.35 if _enabled(pack, "AIR_FOG_CLOUDY_NOISE", default=False) else 0.12
    runtime_fog = _runtime_fog(pack)
    fog_toggle_present = _present(pack, "TOGGLE_VL_FOG", "VOLUMETRIC_FOG", "FOG_ENABLED")
    fog_enabled = _enabled(pack, "TOGGLE_VL_FOG", "VOLUMETRIC_FOG", "FOG_ENABLED", default=True)
    if fog_toggle_present and not fog_enabled:
        recipe.fog_density = 0.0
    elif runtime_fog is not None:
        source, raw = runtime_fog
        recipe.fog_density = max(0.0, min(0.012, raw * 0.01))
        _record(recipe, "fog_density", source, raw, recipe.fog_density)
    elif rayleigh > 0.0 or mie_density > 0.0:
        recipe.fog_density = max(0.0, min(0.012, rayleigh * 2.0 + mie_density * 0.075))
        _record(recipe, "fog_density", "semantic air-fog densities", (rayleigh, mie_density), recipe.fog_density)

    _record(recipe, "sky_air_density", "semantic Rayleigh coefficients", rayleigh_rgb or rayleigh, recipe.sky_air_density)
    _record(recipe, "sky_dust_density", "semantic Mie/haze", mie_rgb or haze, recipe.sky_dust_density)
    return 1


_CLOUD_SUFFIXES = (
    "DETAIL_STRENGTH", "WIND_ANGLE", "WIND_SPEED", "CURL_STRENGTH",
    "ALTITUDE", "COVERAGE", "THICKNESS", "DENSITY", "HEIGHT", "WIDTH", "DETAIL", "SCALE", "SIZE",
)


def _cloud_groups(pack: ShaderPack) -> dict[str, dict[str, float]]:
    groups: dict[str, dict[str, float]] = {}
    suffix_pattern = "|".join(sorted(_CLOUD_SUFFIXES, key=len, reverse=True))
    pattern = re.compile(rf"^(?P<prefix>.*(?:CLOUD|CLOUDS|CUMULUS|CIRRUS|STRATUS|CONGESTUS|WISPS?|CLOUDLAYER\d*))_(?P<field>{suffix_pattern})$", re.IGNORECASE)
    for name, entry in pack.options.items():
        if not entry.enabled:
            continue
        match = pattern.match(name)
        if not match:
            continue
        try:
            value = float(entry.value)
        except (TypeError, ValueError):
            continue
        prefix = match.group("prefix").upper()
        if prefix.startswith("WEATHER_") or "SHADOW" in prefix:
            continue
        groups.setdefault(prefix, {})[match.group("field").upper()] = value
    return groups


def _cloud_enabled(pack: ShaderPack, prefix: str) -> bool:
    if _present(pack, prefix):
        return _enabled(pack, prefix, default=False)
    return _enabled(pack, "VOLUMETRIC_CLOUDS", "CLOUDS", "CLOUDS_ENABLED", default=True)


def _weather_cloud_values(pack: ShaderPack, prefix: str) -> tuple[float, float] | None:
    """Resolve the active numbered weather slot when a pack declares one."""
    if not _enabled(pack, "DAILY_WEATHER", "DYNAMIC_WEATHER", default=False):
        return None
    index_match = re.search(r"(\d+)$", prefix)
    if not index_match:
        return None
    layer_index = int(index_match.group(1))
    day = int(float(pack.properties.get("mcsp.worldDay", 0))) % 10
    coverage_name = f"DAY{day}_L{layer_index}_COVERAGE"
    density_name = f"DAY{day}_L{layer_index}_DENSITY"
    if not _present(pack, coverage_name, density_name):
        return None
    return (
        _number(pack, coverage_name, default=0.0),
        _number(pack, density_name, default=0.0),
    )


def _apply_clouds(pack: ShaderPack, recipe: "LightingRecipe") -> int:
    from .translator import CloudLayer

    groups = _cloud_groups(pack)
    candidates = []
    for prefix, values in groups.items():
        altitude = values.get("ALTITUDE", values.get("HEIGHT"))
        if altitude is None or not _cloud_enabled(pack, prefix):
            continue
        raw_coverage = values.get("COVERAGE", 0.75)
        raw_density = values.get("DENSITY", 0.35)
        weather = _weather_cloud_values(pack, prefix)
        if weather is not None:
            raw_coverage, raw_density = weather
        coverage = max(0.0, min(1.0, raw_coverage))
        density = max(0.0, min(1.0, raw_density))
        if coverage <= 0.001 or density <= 0.001:
            continue
        raw_thickness = values.get("THICKNESS", values.get("WIDTH", 100.0))
        thickness = 70.0 + raw_thickness * 55.0 if raw_thickness <= 2.0 else raw_thickness
        size = values.get("SIZE", values.get("SCALE", 3.0))
        detail = values.get("DETAIL_STRENGTH", values.get("DETAIL", 4.0))
        wind_speed = values.get("WIND_SPEED", 20.0) / 20.0
        wind_angle = values.get("WIND_ANGLE", 25.0)
        lowered = prefix.lower()
        if "cirrus" in lowered or "wisps" in lowered:
            density *= 0.42
            thickness = min(thickness, 55.0)
            erosion = 0.72
        elif "alto" in lowered:
            density *= 0.62
            thickness = min(thickness, 90.0)
            erosion = 0.60
        else:
            erosion = 0.48
        if altitude >= 1200.0 and density <= 0.2:
            thickness = min(thickness, 36.0)
            erosion = max(erosion, 0.68)
        candidates.append((altitude, CloudLayer(
            name=prefix.replace("_", " ").title(),
            altitude=altitude,
            thickness=max(12.0, min(220.0, thickness)),
            coverage=coverage,
            density=density,
            scale=max(1.2, min(12.0, size)),
            detail=max(2.0, min(7.0, detail * 2.5 if detail <= 2.0 else detail)),
            erosion=erosion,
            wind_speed=wind_speed,
            wind_angle_degrees=wind_angle,
            color=(0.68, 0.72, 0.76),
            anisotropy=0.48,
        )))
    candidates.sort(key=lambda item: item[0])
    layers = []
    for altitude, layer in candidates:
        if layers and abs(altitude - layers[-1].altitude) < 25.0:
            continue
        layers.append(layer)
        if len(layers) == 4:
            break

    cloud_marker = any("cloud" in _normalized(name) for name in pack.options)
    global_enabled = _enabled(pack, "VOLUMETRIC_CLOUDS", "CLOUDS", "CLOUDS_ENABLED", default=cloud_marker)
    if not layers and global_enabled:
        coverage = _number(pack, "CLOUD_COVERAGE", "CLOUDLAYER0_COVERAGE", default=0.55)
        density = _number(pack, "CLOUD_DENSITY", "CLOUDLAYER0_DENSITY", default=0.45)
        altitude = _number(pack, "CLOUD_HEIGHT", "CLOUD_ALTITUDE", "CLOUDLAYER0_HEIGHT", default=250.0)
        layers = [CloudLayer(
            name="Volumetric Clouds", altitude=altitude, thickness=115.0,
            coverage=max(0.1, min(0.9, coverage)), density=max(0.12, min(0.9, density)),
            scale=3.0, detail=5.0,
        )]
    if not layers:
        return 0

    muted = recipe.saturation < 0.85 or recipe.exposure < -0.35
    for index, layer in enumerate(layers):
        if muted:
            layer.color = (0.42 + index * 0.025, 0.47 + index * 0.02, 0.49 + index * 0.02)
        else:
            layer.color = (0.82 - index * 0.03, 0.86 - index * 0.02, 0.92 - index * 0.01)
    recipe.clouds_enabled = True
    recipe.volumetric_clouds = True
    recipe.cloud_layers = layers
    recipe.cloud_altitude = layers[0].altitude
    recipe.cloud_coverage = layers[0].coverage
    recipe.cloud_density = layers[0].density
    recipe.cloud_speed = layers[0].wind_speed
    recipe.cloud_scale = layers[0].scale
    recipe.cloud_detail = layers[0].detail
    _record(recipe, "volumetric_clouds", "semantic cloud layer families", [layer.name for layer in layers], True)
    return len(layers)


def _apply_lighting_and_materials(pack: ShaderPack, recipe: "LightingRecipe") -> int:
    features = 0
    sun = None
    for alias in ("SUN_I", "SUN_INTENSITY", "SUNLIGHT_STRENGTH", "SUN_ILLUMINANCE"):
        if _present(pack, alias):
            sun = _number(pack, alias, default=1.0)
            break
    if sun is not None:
        recipe.sun_energy = 3.8 * (sun / 128000.0) ** 0.2 if sun > 1000.0 else sun * 1.45
        recipe.sun_energy = max(0.2, min(6.0, recipe.sun_energy))
        _record(recipe, "sun_energy", "semantic sunlight intensity", sun, recipe.sun_energy)
        if sun > 1000.0:
            recipe.sun_disc_intensity = max(1.0, min(8.0, 2.6 * (sun / 128000.0) ** 0.12))
        features += 1
    angle = _number(pack, "SUN_ANGULAR_SIZE", "SUN_ANGULAR_RADIUS", "SUN_ANGULAR_DIAMETER", "SHADOW_PENUMBRA_SCALE", default=recipe.sun_angle_degrees)
    if _present(pack, "SUN_ANGULAR_SIZE", "SUN_ANGULAR_RADIUS", "SUN_ANGULAR_DIAMETER", "SHADOW_PENUMBRA_SCALE"):
        recipe.sun_angle_degrees = max(0.2, min(8.0, angle))
        recipe.sun_disc_angle_degrees = recipe.sun_angle_degrees
        _record(recipe, "sun_angle_degrees", "semantic sun angular size", angle, recipe.sun_angle_degrees)

    sun_rgb = _rgb_channels(pack, ("SUN_COLOR", "SUNLIGHT_COLOR", "DIRECT_LIGHT"))
    color_selector = int(_number(pack, "COLOR_TYPE", "SUN_COLOR_TYPE", default=0.0))
    if color_selector == 1 and sun_rgb is not None:
        maximum = max(1.0, max(sun_rgb))
        recipe.sun_color = tuple(max(0.0, min(1.0, channel / maximum)) for channel in sun_rgb)
        _record(recipe, "sun_color", "semantic RGB sunlight", sun_rgb, recipe.sun_color)
    elif color_selector != 1 and _present(pack, "SUN_TEMP", "SUN_TEMPERATURE"):
        temperature = _number(pack, "SUN_TEMP", "SUN_TEMPERATURE", default=6500.0)
        recipe.sun_color = _kelvin_to_rgb(temperature)
        _record(recipe, "sun_color", "semantic blackbody sunlight", temperature, recipe.sun_color)
    elif sun_rgb is not None:
        maximum = max(1.0, max(sun_rgb))
        recipe.sun_color = tuple(max(0.0, min(1.0, channel / maximum)) for channel in sun_rgb)
        _record(recipe, "sun_color", "semantic RGB sunlight", sun_rgb, recipe.sun_color)

    ambient = _number(pack, "SKYLIGHT_I", "AMBIENT_BRIGHTNESS", "AMBIENT_LIGHT_STRENGTH", default=1.0)
    if _present(pack, "SKYLIGHT_I", "AMBIENT_BRIGHTNESS", "AMBIENT_LIGHT_STRENGTH"):
        recipe.world_strength = max(0.025, min(1.25, ambient * 0.18))
        _record(recipe, "world_strength", "semantic ambient intensity", ambient, recipe.world_strength)
    sky_brightness = _number(pack, "SKY_BRIGHTNESS", "SKY_EXPOSURE", default=1.0)
    if _present(pack, "SKY_BRIGHTNESS", "SKY_EXPOSURE"):
        # Nishita's physical sky is already HDR; shaderpack brightness 1 is a
        # neutral display setting, not Blender Background strength 1.
        recipe.sky_strength = max(0.08, min(1.2, sky_brightness * 0.5))
        _record(recipe, "sky_strength", "semantic visible sky brightness", sky_brightness, recipe.sky_strength)
    ambient_rgb = _rgb_channels(pack, ("AMBIENT_LIGHT", "AMBIENT_COLOR", "SKYLIGHT_COLOR"))
    if ambient_rgb is not None:
        maximum = max(1.0, max(ambient_rgb))
        recipe.world_color = tuple(max(0.0, min(1.0, channel / maximum)) for channel in ambient_rgb)
        _record(recipe, "world_color", "semantic ambient RGB", ambient_rgb, recipe.world_color)
    ao = _number(pack, "AO_STRENGTH", "AMBIENT_OCCLUSION_LEVEL", "SSAO_STRENGTH", default=recipe.ambient_occlusion)
    if _present(pack, "AO_STRENGTH", "AMBIENT_OCCLUSION_LEVEL", "SSAO_STRENGTH"):
        recipe.ambient_occlusion = max(0.0, min(2.0, ao))
        _record(recipe, "ambient_occlusion", "semantic ambient occlusion", ao, recipe.ambient_occlusion)

    bloom_present = _present(pack, "BLOOM", "BLOOM_ENABLED", "ENABLE_BLOOM", "BLOOM_INTENSITY", "BLOOM_STRENGTH")
    if bloom_present:
        recipe.bloom_enabled = _enabled(pack, "BLOOM", "BLOOM_ENABLED", "ENABLE_BLOOM", default=True)
        bloom = _number(pack, "BLOOM_INTENSITY", "BLOOM_STRENGTH", default=1.0)
        recipe.bloom_strength = max(0.04, min(1.0, bloom * 0.55))
        recipe.bloom_threshold = max(0.05, min(4.0, _number(pack, "BLOOM_THRESHOLD", default=0.32)))
        features += 1

    if _present(pack, "CLOUDS_SHADOWS", "CLOUD_SHADOWS", "CLOUD_SHADOWS_ENABLED"):
        recipe.cloud_shadows_enabled = _enabled(pack, "CLOUDS_SHADOWS", "CLOUD_SHADOWS", "CLOUD_SHADOWS_ENABLED", default=True)
        recipe.cloud_shadow_strength = max(0.0, min(2.0, _number(pack, "CLOUD_SHADOWS_STRENGTH", "CLOUD_SHADOW_STRENGTH", default=1.0)))
        _record(recipe, "cloud_shadows_enabled", "semantic cloud shadows", recipe.cloud_shadow_strength, recipe.cloud_shadows_enabled)

    absorption = _rgb_channels(pack, ("WATER_ABSORPTION",))
    water_marker = absorption is not None or any(
        _enabled(pack, name, default=False)
        for name in ("WATER_REFLECTIONS", "ENVIRONMENT_REFLECTIONS", "WATER_WAVES")
        if _present(pack, name)
    )
    if water_marker:
        recipe.water_enabled = True
        if absorption:
            inverse = tuple(1.0 / (0.08 + channel) for channel in absorption)
            maximum = max(inverse)
            recipe.water_tint = tuple(0.025 + 0.22 * channel / maximum for channel in inverse)
        recipe.water_roughness = max(0.035, min(0.2, 0.12 / max(0.5, _number(pack, "WATER_WAVE_STRENGTH", default=1.0))))
        features += 1
    recipe.emissive_strength = max(1.0, min(8.0, 2.6 * _number(pack, "EMISSION_STRENGTH", default=1.0)))
    recipe.material_tuning = features > 0 or _present(pack, "POM", "SPECULAR", "SSS")
    return features


def apply_semantic_translation(pack: ShaderPack, recipe: "LightingRecipe") -> "LightingRecipe":
    """Apply name-independent semantic analysis to any parsed shaderpack."""
    grading = _apply_grading(pack, recipe)
    atmosphere = _apply_atmosphere(pack, recipe)
    if recipe.saturation < 0.90:
        recipe.grade_tint = (0.82, 0.91, 0.86)
        recipe.grade_tint_strength = min(0.24, (0.90 - recipe.saturation) * 0.65)
        _record(recipe, "grade_tint_strength", "semantic muted-palette grade", recipe.saturation, recipe.grade_tint_strength)
    clouds = _apply_clouds(pack, recipe)
    lighting = _apply_lighting_and_materials(pack, recipe)
    translated = grading + atmosphere + clouds + lighting
    if translated:
        recipe.adapter_name = f"Universal semantic ({translated} systems)"
    if clouds:
        recipe.unmapped_effects = [effect for effect in recipe.unmapped_effects if effect != "cloud simulation"]
    if recipe.water_enabled:
        recipe.unmapped_effects = [effect for effect in recipe.unmapped_effects if effect != "water simulation"]
    return recipe
