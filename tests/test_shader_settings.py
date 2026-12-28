from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
package = sys.modules.get("jinkra_mine_shader")
if package is None:
    package = types.ModuleType("jinkra_mine_shader")
    package.__path__ = [str(ROOT / "jinkra_mine_shader")]
    sys.modules["jinkra_mine_shader"] = package

from jinkra_mine_shader.parser import parse_shaderpack
from jinkra_mine_shader.shader_settings import (
    CONTROL_CHOICE,
    CONTROL_SLIDER,
    CONTROL_TOGGLE,
    apply_overrides,
    build_settings_model,
    dumps_overrides,
    loads_overrides,
    profile_overrides,
    validate_overrides,
)


FIXTURE = ROOT / "tests" / "fixtures" / "settings_ui"


def test_parses_screen_hierarchy_sliders_constants_and_language():
    pack = parse_shaderpack(FIXTURE)

    assert list(pack.screens) == ["", "LIGHTING", "ATMOSPHERE", "CLOUDS"]
    assert pack.screens[""].columns == 3
    assert pack.screens["LIGHTING"].columns == 1
    assert [entry.kind for entry in pack.screens[""].entries] == [
        "spacer",
        "profile",
        "screen",
        "screen",
    ]
    assert pack.sliders == ["SHADOW_QUALITY", "FOG_DENSITY"]
    assert pack.constants["shadowMapResolution"].choices == ["512", "1024", "2048", "4096"]
    assert pack.option_labels["ENABLE_SHADOWS"] == "Direct Shadows"
    assert pack.value_labels["SHADOW_QUALITY"]["0.5"] == "Low"
    assert pack.screen_labels["ATMOSPHERE"] == "World & Fog"
    assert pack.screen_labels["CLOUDS"] == "Cloud Settings"
    assert pack.screen_comments["CLOUDS"] == "Layered cloud controls from this pack."
    assert pack.profile_labels["LOW"] == "Fast"
    assert pack.language == "en_us"


def test_builds_minecraft_style_controls_and_expands_remaining_options():
    pack = parse_shaderpack(FIXTURE)
    model = build_settings_model(pack)

    assert model.settings["ENABLE_SHADOWS"].control == CONTROL_TOGGLE
    assert model.settings["SHADOW_QUALITY"].control == CONTROL_SLIDER
    assert model.settings["COLOR_MODE"].control == CONTROL_CHOICE
    assert model.settings["CLOUDS"].current_value is False
    assert model.settings["SHADOW_QUALITY"].choice_labels == [
        "Low quality",
        "Balanced quality",
        "Cinematic quality",
    ]
    assert model.menus["LIGHTING"].label == "Direct Light"
    lighting_names = [entry.name for entry in model.menus["LIGHTING"].entries]
    assert "UNPLACED_OPTION" in lighting_names
    assert "shadowMapResolution" in lighting_names


def test_profiles_resolve_includes_and_user_overrides_are_typed():
    pack = parse_shaderpack(FIXTURE)
    low, warnings = profile_overrides(pack, "LOW")

    assert not warnings
    assert low == {
        "CLOUDS": False,
        "COLOR_MODE": 0,
        "ENABLE_SHADOWS": False,
        "SHADOW_QUALITY": 0.5,
    }
    applied = apply_overrides(pack, low)
    assert applied.options["ENABLE_SHADOWS"].enabled is False
    assert applied.options["CLOUDS"].enabled is False
    assert applied.options["COLOR_MODE"].value == 0
    assert applied.options["SHADOW_QUALITY"].value == 0.5
    assert pack.options["ENABLE_SHADOWS"].enabled is True
    assert pack.options["SHADOW_QUALITY"].value == 1.0
    assert build_settings_model(pack, low).active_profile == "LOW"

    ultra, warnings = profile_overrides(pack, "ULTRA")
    assert not warnings
    assert ultra["SHADOW_QUALITY"] == 3.0
    ultra_model = build_settings_model(pack, ultra)
    assert ultra_model.active_profile == "ULTRA"
    assert ultra_model.settings["SHADOW_QUALITY"].choices[-1] == 3.0


def test_invalid_and_stale_overrides_are_ignored_safely():
    pack = parse_shaderpack(FIXTURE)
    valid, warnings = validate_overrides(
        pack, {"SHADOW_QUALITY": 99, "REMOVED_SETTING": True, "CLOUDS": "on"}
    )

    assert valid == {"CLOUDS": True}
    assert len(warnings) == 2
    payload = dumps_overrides(valid)
    assert loads_overrides(payload) == valid
    assert loads_overrides("not json") == {}


if __name__ == "__main__":
    test_parses_screen_hierarchy_sliders_constants_and_language()
    test_builds_minecraft_style_controls_and_expands_remaining_options()
    test_profiles_resolve_includes_and_user_overrides_are_typed()
    test_invalid_and_stale_overrides_are_ignored_safely()
    print("SHADER_SETTINGS_TESTS_OK")
