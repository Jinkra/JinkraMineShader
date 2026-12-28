from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
package = types.ModuleType("jinkra_mine_shader")
package.__path__ = [str(ROOT / "jinkra_mine_shader")]
sys.modules["jinkra_mine_shader"] = package

from jinkra_mine_shader.parser import parse_shaderpack
from jinkra_mine_shader.translator import build_recipe
from jinkra_mine_shader.shader_settings import apply_overrides


def test_bright_multilayer_semantics():
    pack = parse_shaderpack(ROOT / "tests" / "fixtures" / "bliss_adapter")
    recipe = build_recipe(pack)
    assert recipe.adapter_name.startswith("Universal semantic")
    assert recipe.sky_model == "NISHITA"
    assert recipe.atmosphere_enabled
    assert recipe.clouds_enabled
    assert recipe.volumetric_clouds
    assert len(recipe.cloud_layers) == 1
    assert recipe.bloom_enabled
    assert recipe.water_enabled
    assert recipe.material_tuning
    assert recipe.sun_color[0] > 0.95
    assert recipe.sun_energy > 3.0
    assert recipe.fog_density < 0.001
    assert all(mapping.source != "LightColor_Amethyst" for mapping in recipe.mappings)


def test_dark_atmosphere_semantics():
    pack = parse_shaderpack(ROOT / "tests" / "fixtures" / "hysteria_adapter")
    recipe = build_recipe(pack)
    assert recipe.adapter_name.startswith("Universal semantic")
    assert recipe.atmosphere_enabled
    assert recipe.exposure < -0.3
    assert recipe.saturation == 0.7
    assert recipe.sun_energy < 1.5
    assert recipe.fog_density > 0.002
    assert recipe.vignette_enabled
    assert recipe.volumetric_clouds
    assert len(recipe.cloud_layers) == 3
    assert all(mapping.source != "lava_fog_density" for mapping in recipe.mappings)


def test_pack_settings_overrides_change_the_generic_recipe():
    pack = parse_shaderpack(ROOT / "tests" / "fixtures" / "bliss_adapter")
    baseline = build_recipe(pack)
    changed = build_recipe(apply_overrides(pack, {
        "Sky_Brightness": 0.5,
        "BLOOM_STRENGTH": 0.0,
        "CloudLayer0_coverage": 1.0,
    }))

    assert changed.sky_strength < baseline.sky_strength
    assert changed.bloom_strength < baseline.bloom_strength
    assert changed.cloud_layers[0].coverage == 1.0
    assert pack.options["Sky_Brightness"].value == 1.0


if __name__ == "__main__":
    test_bright_multilayer_semantics()
    test_dark_atmosphere_semantics()
    test_pack_settings_overrides_change_the_generic_recipe()
    print("CORE_TESTS_OK")
