"""Translate parsed shader-pack values into conservative Blender settings."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
import re
from typing import Any

from .parser import ShaderPack


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _normalized(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


@dataclass
class Mapping:
    target: str
    source: str
    raw_value: object
    applied_value: object
    confidence: str


@dataclass
class CloudLayer:
    """Blender-native approximation of one shaderpack cloud stratum."""

    name: str
    altitude: float
    thickness: float
    coverage: float
    density: float
    scale: float
    detail: float
    erosion: float = 0.35
    wind_speed: float = 1.0
    wind_angle_degrees: float = 0.0
    color: tuple[float, float, float] = (0.82, 0.86, 0.90)
    anisotropy: float = 0.35


@dataclass
class LightingRecipe:
    pack_name: str
    adapter_name: str = "Generic"
    world_color: tuple[float, float, float] = (0.055, 0.085, 0.14)
    world_strength: float = 0.35
    sky_model: str = "COLOR"
    atmosphere_enabled: bool = False
    sky_strength: float = 0.35
    sky_air_density: float = 1.0
    sky_dust_density: float = 1.0
    sky_ozone_density: float = 1.0
    sun_disc_intensity: float = 1.0
    sun_disc_angle_degrees: float = 0.545
    sun_color: tuple[float, float, float] = (1.0, 0.82, 0.62)
    sun_energy: float = 3.0
    sun_angle_degrees: float = 2.5
    sun_rotation_degrees: tuple[float, float, float] = (28.0, 0.0, -35.0)
    fog_color: tuple[float, float, float] = (0.46, 0.58, 0.72)
    fog_density: float = 0.0
    fog_anisotropy: float = 0.0
    fog_height: float = 90.0
    fog_noise: float = 0.25
    exposure: float = 0.0
    contrast_look: str = "AgX - Medium High Contrast"
    saturation: float = 1.0
    contrast: float = 1.0
    sharpening: float = 0.0
    grade_tint: tuple[float, float, float] = (1.0, 1.0, 1.0)
    grade_tint_strength: float = 0.0
    white_balance_kelvin: float = 6500.0
    vignette_enabled: bool = False
    vignette_strength: float = 0.0
    bloom_enabled: bool = False
    bloom_threshold: float = 1.0
    bloom_strength: float = 0.15
    shadow_resolution: int = 2048
    clouds_enabled: bool = False
    cloud_coverage: float = 0.5
    cloud_density: float = 0.5
    cloud_altitude: float = 250.0
    cloud_speed: float = 1.0
    cloud_scale: float = 0.006
    cloud_detail: float = 4.0
    volumetric_clouds: bool = False
    cloud_shadows_enabled: bool = True
    cloud_shadow_strength: float = 1.0
    cloud_layers: list[CloudLayer] = field(default_factory=list)
    material_tuning: bool = False
    water_enabled: bool = False
    water_roughness: float = 0.08
    water_ior: float = 1.333
    water_tint: tuple[float, float, float] = (0.04, 0.22, 0.32)
    emissive_strength: float = 3.0
    block_light_color: tuple[float, float, float] = (1.0, 0.66, 0.36)
    palette: dict = field(default_factory=dict)
    ambient_occlusion: float = 1.0
    mappings: list[Mapping] = field(default_factory=list)
    unmapped_effects: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)

    @classmethod
    def from_json(cls, payload: str) -> "LightingRecipe":
        data = json.loads(payload)
        data["cloud_layers"] = [CloudLayer(**layer) for layer in data.get("cloud_layers", [])]
        data["mappings"] = [Mapping(**mapping) for mapping in data.get("mappings", [])]
        known = cls.__dataclass_fields__
        return cls(**{key: tuple(value) if isinstance(value, list) and key not in {"cloud_layers", "mappings", "unmapped_effects"} else value
                      for key, value in data.items() if key in known})


def _all_values(pack: ShaderPack) -> dict[str, tuple[str, object]]:
    values: dict[str, tuple[str, object]] = {}
    for name, option in pack.constants.items():
        values[_normalized(name)] = (name, option.value)
    for name, option in pack.options.items():
        values[_normalized(name)] = (name, option.value if option.enabled else False)
    for name, value in pack.properties.items():
        values.setdefault(_normalized(name), (name, value))
    return values


def _number(value: object) -> float | None:
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except ValueError:
        return None


def _boolean(value: object) -> bool | None:
    if isinstance(value, bool):
        return value
    lowered = str(value).strip().lower()
    if lowered in {"true", "on", "yes", "1"}:
        return True
    if lowered in {"false", "off", "no", "0"}:
        return False
    return None


def _find(
    values: dict[str, tuple[str, object]], aliases: tuple[str, ...], *, fuzzy: bool = True
) -> tuple[str, object, str] | None:
    normalized_aliases = tuple(_normalized(alias) for alias in aliases)
    for alias in normalized_aliases:
        if alias in values:
            name, value = values[alias]
            return name, value, "high"
    if fuzzy:
        for key, (name, value) in values.items():
            if any(alias in key for alias in normalized_aliases):
                return name, value, "medium"
    return None


def _color(pack: ShaderPack, aliases: tuple[str, ...]) -> tuple[str, tuple[float, float, float], str] | None:
    normalized_aliases = tuple(_normalized(alias) for alias in aliases)
    items = [(_normalized(name), name, value) for name, value in pack.colors.items()]
    chosen = None
    for alias in normalized_aliases:
        chosen = next((item for item in items if item[0] == alias), None)
        if chosen:
            confidence = "high"
            break
    if chosen is None:
        chosen = next((item for item in items if any(alias in item[0] for alias in normalized_aliases)), None)
        confidence = "medium"
    if chosen is None:
        return None
    _, name, raw = chosen
    scale = 255.0 if max(raw) > 2.0 else 1.0
    color = tuple(_clamp(channel / scale, 0.0, 1.0) for channel in raw)
    return name, color, confidence


def build_recipe(pack: ShaderPack) -> LightingRecipe:
    recipe = LightingRecipe(pack_name=pack.name)
    values = _all_values(pack)

    color_targets = (
        ("world_color", ("ambientColor", "skyColor", "worldColor")),
        ("sun_color", ("sunlightColor", "sunColor")),
        ("fog_color", ("fogColor", "atmosphereColor")),
    )
    for target, aliases in color_targets:
        result = _color(pack, aliases)
        if result:
            source, value, confidence = result
            setattr(recipe, target, value)
            recipe.mappings.append(Mapping(target, source, pack.colors[source], value, confidence))

    scalar_targets: tuple[tuple[str, tuple[str, ...], Any, bool], ...] = (
        (
            "sun_energy",
            ("sunBrightness", "sunlightStrength", "directLightStrength", "sunIntensity"),
            lambda value: _clamp(float(value) * 3.0, 0.05, 25.0),
            True,
        ),
        (
            "world_strength",
            ("ambientBrightness", "ambientLightStrength", "minimumLight", "skyLightStrength"),
            lambda value: _clamp(float(value) * 0.35, 0.005, 5.0),
            True,
        ),
        (
            "sun_angle_degrees",
            ("shadowSoftness", "sunAngularDiameter", "penumbraSize"),
            lambda value: _clamp(float(value) * 2.5, 0.05, 15.0),
            True,
        ),
        (
            "exposure",
            ("exposure", "tonemapExposure", "manualExposureValue"),
            lambda value: _clamp(math.log2(max(float(value), 0.001)), -5.0, 5.0),
            False,
        ),
        (
            "shadow_resolution",
            ("shadowMapResolution", "shadowResolution"),
            lambda value: int(_clamp(float(value), 128.0, 8192.0)),
            False,
        ),
        (
            "bloom_threshold",
            ("bloomThreshold",),
            lambda value: _clamp(float(value), 0.0, 20.0),
            False,
        ),
        (
            "bloom_strength",
            ("bloomStrength", "bloomIntensity", "bloomAmount"),
            lambda value: _clamp(float(value) * 0.15, 0.0, 1.0),
            False,
        ),
        (
            "fog_density",
            ("fogDensity", "volumetricFogDensity", "mistDensity", "uniformFogDensity"),
            lambda value: _clamp(float(value) * 0.01, 0.0, 0.2),
            False,
        ),
    )
    for target, aliases, convert, fuzzy in scalar_targets:
        result = _find(values, aliases, fuzzy=fuzzy)
        if not result:
            continue
        source, raw_value, confidence = result
        numeric = _number(raw_value)
        if numeric is None:
            continue
        applied = convert(numeric)
        setattr(recipe, target, applied)
        recipe.mappings.append(Mapping(target, source, raw_value, applied, confidence))

    bloom = _find(values, ("bloom", "bloomEnabled", "enableBloom"))
    if bloom:
        source, raw_value, confidence = bloom
        enabled = _boolean(raw_value)
        if enabled is not None:
            recipe.bloom_enabled = enabled
            recipe.mappings.append(Mapping("bloom_enabled", source, raw_value, enabled, confidence))
        elif any(mapping.target == "bloom_strength" for mapping in recipe.mappings):
            recipe.bloom_enabled = recipe.bloom_strength > 0.0
    elif any(mapping.target == "bloom_strength" for mapping in recipe.mappings):
        recipe.bloom_enabled = recipe.bloom_strength > 0.0

    fog = _find(values, ("fog", "volumetricFog", "atmosphericFog"))
    if fog:
        source, raw_value, confidence = fog
        enabled = _boolean(raw_value)
        if enabled and recipe.fog_density == 0.0:
            recipe.fog_density = 0.008
            recipe.mappings.append(Mapping("fog_density", source, raw_value, 0.008, confidence))

    unsupported_markers = {
        "screen-space reflections": ("ssr", "screenspacereflection"),
        "voxel/path-traced lighting": ("voxel", "pathtrace", "raytrace"),
        "temporal anti-aliasing": ("taa", "temporalaa"),
        "cloud simulation": ("volumetriccloud", "cloudquality"),
        "water simulation": ("waterwaves", "watercaustics"),
    }
    keys = tuple(values)
    for label, markers in unsupported_markers.items():
        if any(any(marker in key for marker in markers) for key in keys):
            recipe.unmapped_effects.append(label)

    from .adapters import apply_semantic_translation
    from .look import calibrate

    return calibrate(pack, apply_semantic_translation(pack, recipe))
