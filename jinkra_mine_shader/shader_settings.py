"""Generic Iris/OptiFine shaderpack settings model.

This module deliberately has no Blender dependency.  It turns the raw parser result
into a menu tree, validates user overrides, resolves profiles, and applies selected
values to a copy of a :class:`ShaderPack` before semantic translation.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import json
import math
import re
from typing import Any, Mapping

from .parser import ShaderOption, ShaderPack, _coerce_value


CONTROL_TOGGLE = "toggle"
CONTROL_SLIDER = "slider"
CONTROL_CHOICE = "choice"
CONTROL_READ_ONLY = "read_only"


@dataclass
class ShaderSetting:
    name: str
    label: str
    description: str
    control: str
    default_value: object
    current_value: object
    choices: list[object] = field(default_factory=list)
    choice_labels: list[str] = field(default_factory=list)
    prefix: str = ""
    suffix: str = ""
    source: str = ""
    is_overridden: bool = False
    support_status: str = "stored"


@dataclass
class SettingsMenuEntry:
    kind: str
    name: str = ""
    label: str = ""
    setting: ShaderSetting | None = None


@dataclass
class SettingsMenu:
    name: str
    label: str
    columns: int
    description: str = ""
    entries: list[SettingsMenuEntry] = field(default_factory=list)


@dataclass
class ShaderSettingsModel:
    pack_name: str
    menus: dict[str, SettingsMenu]
    settings: dict[str, ShaderSetting]
    profiles: list[str]
    active_profile: str
    profile_labels: dict[str, str] = field(default_factory=dict)
    profile_comment: str = ""
    warnings: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)


def _humanize(name: str) -> str:
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name).replace("_", " ").strip()
    return words or name


def _is_boolean(option: ShaderOption) -> bool:
    return isinstance(option.value, bool) and not option.choices


def _default_value(option: ShaderOption) -> object:
    if option.kind == "define" and _is_boolean(option):
        return bool(option.enabled)
    return option.value


def _typed_choice(raw: str, default: object) -> object:
    parsed = _coerce_value(raw)
    if isinstance(default, bool):
        if isinstance(parsed, bool):
            return parsed
        lowered = str(raw).strip().lower()
        if lowered in {"on", "yes", "1"}:
            return True
        if lowered in {"off", "no", "0"}:
            return False
    if isinstance(default, int) and not isinstance(default, bool):
        try:
            return int(float(str(raw).rstrip("fF")))
        except ValueError:
            return parsed
    if isinstance(default, float):
        try:
            return float(str(raw).rstrip("fF"))
        except ValueError:
            return parsed
    return parsed


def _same_value(left: object, right: object) -> bool:
    if isinstance(left, (int, float)) and not isinstance(left, bool):
        if isinstance(right, (int, float)) and not isinstance(right, bool):
            return math.isclose(float(left), float(right), rel_tol=1e-9, abs_tol=1e-12)
    return left == right


def _all_option_records(pack: ShaderPack) -> dict[str, ShaderOption]:
    records = dict(pack.options)
    for name, option in pack.constants.items():
        records.setdefault(name, option)
    return records


def _explicit_screen_options(pack: ShaderPack) -> set[str]:
    return {
        entry.name
        for screen in pack.screens.values()
        for entry in screen.entries
        if entry.kind == "option"
    }


def configurable_options(pack: ShaderPack) -> dict[str, ShaderOption]:
    """Return settings Minecraft would expose, in shader declaration order."""

    explicit = _explicit_screen_options(pack)
    result: dict[str, ShaderOption] = {}
    for name, option in _all_option_records(pack).items():
        if option.choices or _is_boolean(option) or name in explicit:
            result[name] = option
    return result


def normalize_override(
    option: ShaderOption,
    value: object,
    *,
    additional_choices: list[str] | None = None,
) -> object:
    """Validate and type one override, raising ``ValueError`` when invalid."""

    if _is_boolean(option):
        if isinstance(value, bool):
            return value
        lowered = str(value).strip().lower()
        if lowered in {"true", "on", "yes", "1"}:
            return True
        if lowered in {"false", "off", "no", "0"}:
            return False
        raise ValueError(f"{option.name} expects an on/off value")

    default = _default_value(option)
    if option.choices:
        raw_choices = list(option.choices)
        raw_choices.extend(
            choice for choice in (additional_choices or []) if choice not in raw_choices
        )
        typed_choices = [_typed_choice(choice, default) for choice in raw_choices]
        for typed in typed_choices:
            if _same_value(value, typed) or str(value) == str(typed):
                return typed
        # Profiles and serialized JSON commonly carry the original GLSL spelling.
        for raw, typed in zip(raw_choices, typed_choices):
            if str(value).strip() == raw:
                return typed
        raise ValueError(
            f"{option.name} must be one of: {', '.join(option.choices)}"
        )

    # Invalid/nonstandard packs sometimes put a macro on a screen without a value
    # list.  Preserve its original scalar type, but never evaluate arbitrary text.
    typed = _typed_choice(str(value), default)
    if isinstance(default, (bool, int, float)) and not isinstance(typed, type(default)):
        raise ValueError(f"{option.name} expects a {type(default).__name__} value")
    return typed


def validate_overrides(
    pack: ShaderPack, overrides: Mapping[str, object] | None
) -> tuple[dict[str, object], list[str]]:
    records = configurable_options(pack)
    valid: dict[str, object] = {}
    warnings: list[str] = []
    profile_choices: dict[str, list[str]] = {}
    for raw_profile in pack.profiles.values():
        for name, value in raw_profile.items():
            if name.startswith("__") or name.startswith("!program."):
                continue
            values = profile_choices.setdefault(name, [])
            if value not in values:
                values.append(value)
    for name, value in (overrides or {}).items():
        option = records.get(name)
        if option is None:
            warnings.append(f"Unknown shader setting ignored: {name}")
            continue
        try:
            valid[name] = normalize_override(
                option, value, additional_choices=profile_choices.get(name)
            )
        except ValueError as exc:
            warnings.append(str(exc))
    return valid, warnings


def apply_overrides(
    pack: ShaderPack, overrides: Mapping[str, object] | None
) -> ShaderPack:
    """Return an independent pack carrying the selected values.

    The parser's cached/default result is never mutated, which makes switching
    profiles and resetting to defaults deterministic.
    """

    result = deepcopy(pack)
    valid, warnings = validate_overrides(result, overrides)
    result.warnings.extend(warnings)
    for name, value in valid.items():
        if name in result.options:
            option = result.options[name]
            if option.kind == "define" and _is_boolean(option):
                option.enabled = bool(value)
            else:
                option.value = value
        elif name in result.constants:
            result.constants[name].value = value
    return result


def _resolve_profile(
    pack: ShaderPack,
    profile_name: str,
    chain: tuple[str, ...],
    warnings: list[str],
) -> dict[str, str]:
    if profile_name in chain:
        warnings.append("Cyclic shader profile ignored: " + " -> ".join((*chain, profile_name)))
        return {}
    raw = pack.profiles.get(profile_name)
    if raw is None:
        warnings.append(f"Unknown included shader profile ignored: {profile_name}")
        return {}
    resolved: dict[str, str] = {}
    includes = raw.get("__include__", "").split()
    for included in includes:
        resolved.update(_resolve_profile(pack, included, (*chain, profile_name), warnings))
    resolved.update(
        (name, value)
        for name, value in raw.items()
        if not name.startswith("__") and not name.startswith("!program.")
    )
    return resolved


def profile_overrides(pack: ShaderPack, profile_name: str) -> tuple[dict[str, object], list[str]]:
    warnings: list[str] = []
    raw = _resolve_profile(pack, profile_name, (), warnings)
    valid, validation_warnings = validate_overrides(pack, raw)
    warnings.extend(validation_warnings)
    return valid, warnings


def detect_active_profile(pack: ShaderPack, values: Mapping[str, object]) -> str:
    """Match the current values using the same exact-profile idea as Minecraft."""

    best_name = "Custom"
    best_specificity = -1
    for profile_name in pack.profiles:
        profile, _warnings = profile_overrides(pack, profile_name)
        if profile and all(
            name in values and _same_value(values[name], expected)
            for name, expected in profile.items()
        ):
            # Included/base profiles necessarily match their more specific children.
            # Prefer the profile constraining the greatest number of visible options.
            if len(profile) > best_specificity:
                best_name = profile_name
                best_specificity = len(profile)
    return best_name


def _choice_label(pack: ShaderPack, name: str, raw: str, typed: object) -> str:
    translated = pack.value_labels.get(name, {}).get(raw, str(typed))
    return f"{pack.value_prefixes.get(name, '')}{translated}{pack.value_suffixes.get(name, '')}"


def _setting(pack: ShaderPack, option: ShaderOption, overrides: Mapping[str, object]) -> ShaderSetting:
    default = _default_value(option)
    current = overrides.get(option.name, default)
    typed_choices = [_typed_choice(choice, default) for choice in option.choices]
    raw_choices = list(option.choices)
    if option.choices and not any(_same_value(current, choice) for choice in typed_choices):
        # Packs may intentionally reserve a quality value for a profile without
        # exposing it in the ordinary cycle/slider list (Hysteria's Ultra profile
        # is one real-world example).  Keep that selected value visible and usable.
        typed_choices.append(current)
        raw_choices.append(str(current))
    if _is_boolean(option):
        control = CONTROL_TOGGLE
    elif option.name in pack.sliders and option.choices:
        control = CONTROL_SLIDER
    elif option.choices:
        control = CONTROL_CHOICE
    else:
        control = CONTROL_READ_ONLY
    semantic_tokens = (
        "sun", "moon", "sky", "ambient", "shadow", "fog", "haze", "rayleigh", "mie",
        "cloud", "weather", "exposure", "bloom", "saturation", "contrast", "tonemap",
        "sharpen", "vignette", "whitebalance", "water", "emission", "ao", "occlusion",
    )
    support_status = "approximate" if any(token in re.sub(r"[^a-z0-9]", "", option.name.lower()) for token in semantic_tokens) else "stored"
    return ShaderSetting(
        name=option.name,
        label=pack.option_labels.get(option.name, _humanize(option.name)),
        description=pack.option_comments.get(option.name, option.description),
        control=control,
        default_value=default,
        current_value=current,
        choices=typed_choices,
        choice_labels=[
            _choice_label(pack, option.name, raw, typed)
            for raw, typed in zip(raw_choices, typed_choices)
        ],
        prefix=pack.value_prefixes.get(option.name, ""),
        suffix=pack.value_suffixes.get(option.name, ""),
        source=option.source,
        is_overridden=option.name in overrides,
        support_status=support_status,
    )


def build_settings_model(
    pack: ShaderPack, overrides: Mapping[str, object] | None = None
) -> ShaderSettingsModel:
    valid, warnings = validate_overrides(pack, overrides)
    records = configurable_options(pack)
    settings = {name: _setting(pack, option, valid) for name, option in records.items()}
    explicitly_placed = _explicit_screen_options(pack)
    remaining = [name for name in settings if name not in explicitly_placed]
    menus: dict[str, SettingsMenu] = {}

    for screen_name, screen in pack.screens.items():
        entries: list[SettingsMenuEntry] = []
        for raw_entry in screen.entries:
            if raw_entry.kind == "remaining":
                entries.extend(
                    SettingsMenuEntry("option", name, settings[name].label, settings[name])
                    for name in remaining
                )
            elif raw_entry.kind == "option":
                setting = settings.get(raw_entry.name)
                if setting is None:
                    warnings.append(
                        f"Screen {screen_name or '<root>'} references unknown option {raw_entry.name}"
                    )
                    continue
                entries.append(
                    SettingsMenuEntry("option", raw_entry.name, setting.label, setting)
                )
            elif raw_entry.kind == "screen":
                entries.append(
                    SettingsMenuEntry(
                        "screen",
                        raw_entry.name,
                        pack.screen_labels.get(raw_entry.name, _humanize(raw_entry.name)),
                    )
                )
            elif raw_entry.kind == "profile":
                entries.append(SettingsMenuEntry("profile", label="Profile"))
            else:
                entries.append(SettingsMenuEntry("spacer"))
        menus[screen_name] = SettingsMenu(
            name=screen_name,
            label=pack.screen_labels.get(
                screen_name, pack.name if not screen_name else _humanize(screen_name)
            ),
            columns=screen.columns,
            description=pack.screen_comments.get(screen_name, ""),
            entries=entries,
        )

    current_values = {name: item.current_value for name, item in settings.items()}
    return ShaderSettingsModel(
        pack_name=pack.name,
        menus=menus,
        settings=settings,
        profiles=list(pack.profiles),
        active_profile=detect_active_profile(pack, current_values),
        profile_labels=dict(pack.profile_labels),
        profile_comment=pack.profile_comment,
        warnings=list(dict.fromkeys(warnings)),
    )


def dumps_overrides(overrides: Mapping[str, object] | None) -> str:
    return json.dumps(dict(overrides or {}), separators=(",", ":"), sort_keys=True)


def loads_overrides(payload: str | None) -> dict[str, object]:
    if not payload:
        return {}
    try:
        value = json.loads(payload)
    except (TypeError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}
