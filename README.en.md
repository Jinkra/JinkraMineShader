<p align="center">
  <img src="images/ui/en/hero.svg" width="100%" alt="JinkraMineShader: Your favorite shaders, now in Blender.">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/btn-download-dark.svg"><img src="images/ui/en/btn-download-light.svg" width="200" alt="Download"></picture></a>
  <a href="#quick-start"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/btn-start-dark.svg"><img src="images/ui/en/btn-start-light.svg" width="200" alt="Quick start"></picture></a>
  <a href="#gallery"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/btn-gallery-dark.svg"><img src="images/ui/en/btn-gallery-light.svg" width="200" alt="Gallery"></picture></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/issues"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/btn-issue-dark.svg"><img src="images/ui/en/btn-issue-light.svg" width="200" alt="Get help"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><img src="https://img.shields.io/github/v/release/Jinkra/JinkraMineShader?label=version&color=ff9d42&labelColor=2a1d16&style=flat-square" alt="version"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/releases"><img src="https://img.shields.io/github/downloads/Jinkra/JinkraMineShader/total?label=downloads&color=4fc79a&labelColor=2a1d16&style=flat-square" alt="downloads"></a>
  <a href="#quick-start"><img src="https://img.shields.io/static/v1?label=Blender&message=4.2%2B&color=62b5ee&labelColor=2a1d16&style=flat-square" alt="Blender 4.2+"></a>
  <a href="#license-and-credits"><img src="https://img.shields.io/static/v1?label=license&message=GPL-3.0&color=d9705b&labelColor=2a1d16&style=flat-square" alt="license"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/commits/main"><img src="https://img.shields.io/static/v1?label=maintained&message=actively%20updated&color=238636&labelColor=2a1d16&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgMi41IDQgNS42djUuOWMwIDQuOSAzLjMgOC4zIDggMTAgNC43LTEuNyA4LTUuMSA4LTEwVjUuNnoiLz48cGF0aCBkPSJNOC4zIDEybDIuNiAyLjYgNC44LTUiLz48L3N2Zz4%3D&style=flat-square" alt="maintained: actively updated"></a>
</p>

JinkraMineShader is a Blender add-on. Pick a Minecraft shader pack and it gives your block scene a matching sky, sunlight, fog, clouds, water, bloom and color grading.

<p align="center">
  <a href="#shader-pack-settings"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-pack-dark.svg"><img src="images/ui/en/scene-pack-light.svg" width="400" alt="Load a shader pack: Pick a ZIP. Sky, sunlight and water are set up for you"></picture></a>
  <a href="#time-and-weather"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-time-dark.svg"><img src="images/ui/en/scene-time-light.svg" width="400" alt="Day to night: Drag the time from early morning to midnight"></picture></a>
  <a href="#time-and-weather"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-weather-dark.svg"><img src="images/ui/en/scene-weather-light.svg" width="400" alt="Clear, rain or fog: The sky, rain and visibility change together"></picture></a>
  <a href="#block-materials-and-glow"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-blocks-dark.svg"><img src="images/ui/en/scene-blocks-light.svg" width="400" alt="28 block materials: Apply one to any selected object, tiled at 1 meter per block"></picture></a>
  <a href="#block-materials-and-glow"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-glow-dark.svg"><img src="images/ui/en/scene-glow-light.svg" width="400" alt="Glowing blocks: Light levels from 0 to 15 that can light up what’s around"></picture></a>
  <a href="#more-features"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/scene-anim-dark.svg"><img src="images/ui/en/scene-anim-light.svg" width="400" alt="Animated daylight: Keyframe the time and the lighting follows in the render"></picture></a>
</p>

<p align="center">
  <a href="#supported-shader-packs"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-packs-dark.svg"><img src="images/ui/en/nav-packs-light.svg" width="130" alt="Shader packs"></picture></a>
  <a href="#how-it-works"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-how-dark.svg"><img src="images/ui/en/nav-how-light.svg" width="130" alt="How it works"></picture></a>
  <a href="#updating"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-update-dark.svg"><img src="images/ui/en/nav-update-light.svg" width="130" alt="Updating"></picture></a>
  <a href="#faq"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-faq-dark.svg"><img src="images/ui/en/nav-faq-light.svg" width="130" alt="FAQ"></picture></a>
  <a href="#limits"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-limits-dark.svg"><img src="images/ui/en/nav-limits-light.svg" width="130" alt="Limits"></picture></a>
  <a href="#license-and-credits"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/nav-license-dark.svg"><img src="images/ui/en/nav-license-light.svg" width="130" alt="License"></picture></a>
</p>

## Quick start

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/steps-1-dark.svg"><img src="images/ui/en/steps-1-light.svg" width="264" alt="1. Add it to Blender: Drag the ZIP into the window and confirm"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/steps-2-dark.svg"><img src="images/ui/en/steps-2-light.svg" width="264" alt="2. Pick a shader pack: It’s applied right away in rendered view"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/steps-3-dark.svg"><img src="images/ui/en/steps-3-light.svg" width="264" alt="3. Set time and weather: Drag the time, switch between clear, rain and fog"></picture>
</p>

**You need** Blender 4.2 or later. Shader packs should be Iris or OptiFine ZIP files, left zipped. Without one, you can still use the built-in lighting. The add-on’s interface is in Simplified Chinese, so button names are shown here with a translation.

1. Download `jinkra_mine_shader-<version>.zip` from [Releases](https://github.com/Jinkra/JinkraMineShader/releases/latest). Don’t unzip it.
2. Drag the ZIP into the Blender window and confirm. You can also use **Edit → Preferences → Get Extensions** and choose **Install from Disk** from the menu at the top right.
3. In the 3D viewport, press `N` to open the sidebar and switch to the **MC 光影** tab.
4. Click **创建示例场景** (create sample scene) for something to look at, or skip this and use your own scene.
5. Click **选择光影包** (choose shader pack). It’s applied right away in rendered view. If you don’t have one, click **应用到场景** (apply to scene).

> [!IMPORTANT]
> If you have version 1.x, remove it in Preferences first.

## Gallery

<p align="center">
  <img src="docs/images/complementary-day.png" width="100%" alt="Complementary Reimagined by day">
</p>

<table>
  <tr>
    <td width="50%" align="center"><b>BSL at sunset</b><br><img src="docs/images/bsl-sunset.png" width="100%" alt="BSL at sunset"></td>
    <td width="50%" align="center"><b>Complementary at night</b><br><img src="docs/images/complementary-night.png" width="100%" alt="Complementary at night"></td>
  </tr>
  <tr>
    <td width="50%" align="center"><b>Photon by day</b><br><img src="docs/images/photon-day.png" width="100%" alt="Photon by day"></td>
    <td width="50%" align="center"><b>Complementary in the rain</b><br><img src="docs/images/complementary-rain.png" width="100%" alt="Complementary in the rain"></td>
  </tr>
</table>

These all show the sample scene, rendered directly with EEVEE in Blender 5.3.1 and not edited afterwards.

## Time and weather

Drag **时间** (time) and the sun and moon move as they do in Minecraft. You can also switch to manual and set the sun’s height and direction yourself.

| Weather | Effect |
|---|---|
| 晴天 (clear) | The pack’s normal look |
| 雨天 (rain) | Gray sky and falling rain |
| 雾天 (fog) | Thick fog that hides the distance |

Exposure, sunlight and fog can each be adjusted.

## Shader pack settings

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/pack-1-dark.svg"><img src="images/ui/en/pack-1-light.svg" width="264" alt="The pack’s own menu: Change its original options right inside Blender"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/pack-2-dark.svg"><img src="images/ui/en/pack-2-light.svg" width="264" alt="Quality profiles: Switch between the pack’s built-in presets"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/pack-3-dark.svg"><img src="images/ui/en/pack-3-light.svg" width="264" alt="Conversion report: See which settings were used and which weren’t"></picture>
</p>

The add-on reads the pack’s own settings menu and uses its Chinese translation if there is one. After each change, a text called **JinkraMineShader 报告** in Blender’s Text Editor tells you how the conversion went.

## Block materials and glow

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/blocks-1-dark.svg"><img src="images/ui/en/blocks-1-light.svg" width="264" alt="Block materials: Select an object and choose one from the menu"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/blocks-2-dark.svg"><img src="images/ui/en/blocks-2-light.svg" width="264" alt="Light levels: From 0 to 15, just like the game"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/en/blocks-3-dark.svg"><img src="images/ui/en/blocks-3-light.svg" width="264" alt="Recognized by name: Water, glass and glowing blocks in imported worlds"></picture>
</p>

- **Block materials**: there are 28, applied to the objects you select. The textures are generated by the add-on and aren’t Minecraft’s originals.
- **让发光方块照亮周围** (let glowing blocks light their surroundings): places up to 100 point lights at glowing blocks.
- **Imported worlds**: in worlds brought in with tools like jmc2obj, Mineways or MCprep, water, glass, leaves and glowing blocks are recognized by material name.

## More features

| Feature | Details |
|---|---|
| Animated daylight | Hover over **时间** (time) and press `I` to add a keyframe. The lighting follows in playback and renders |
| Cloud style | Blocky clouds are the default and render fast. Volumetric clouds follow the pack’s settings and need a good graphics card |
| Quality | **快速** (fast) for previews and integrated graphics, **标准** (standard) for most graphics cards, **高** (high) for final renders |
| Sharp textures | Shows pixel textures on imported models without blur |
| Presets | Export the pack path and all settings as JSON, then import them in another project |

## How it works

<p align="center">
  <img src="images/ui/en/arch.svg" width="100%" alt="Shader pack → Read settings → Sky and weather / Light and fog / Water and materials → Blender nodes → Your render">
</p>

The add-on reads the pack’s settings and colors and rebuilds a similar look with Blender nodes. **It doesn’t run the pack’s GLSL code**, so the style is close to the game but not identical.

## Supported shader packs

| Shader pack | Status |
|---|---|
| Complementary Reimagined, BSL, Photon | Tested |
| Other Iris / OptiFine packs | They load, but haven’t been checked one by one |

Packs that use common option names convert most accurately. No shader packs are included, so please download them from their authors’ pages.

## Updating

Download the new ZIP from [Releases](https://github.com/Jinkra/JinkraMineShader/releases) and drag it into Blender again. See the [changelog (Chinese)](CHANGELOG.md) for each version.

## FAQ

<details open>
<summary><b>Rendering is slow</b></summary>

Set **质量** (quality) to **快速** (fast) and use **方块云** (blocky clouds).

</details>

<details open>
<summary><b>It says there’s no shaders folder</b></summary>

The file isn’t a shader pack, or the pack is inside another ZIP.

</details>

<details open>
<summary><b>There’s no bloom or color grading</b></summary>

If your scene already has its own compositing nodes, the add-on keeps them and doesn’t replace them.

</details>

## Limits

- The interface is only in Simplified Chinese.
- Special effects that a pack creates with its own code won’t appear. Settings that couldn’t be used are listed in the report.
- Volumetric clouds need a good graphics card.
- Glowing blocks can add up to 100 point lights.

## Building and testing

<details open>
<summary><b>Build, tests and main files</b></summary>

Build:

```bash
blender --command extension build --source-dir jinkra_mine_shader
```

Test:

```bash
python3 tests/test_core.py && python3 tests/test_shader_settings.py
```

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
```

| Path | Contents |
|---|---|
| `jinkra_mine_shader/` | The add-on |
| `tests/` | Automated tests |
| `docs/images/` | Sample renders |
| `images/ui/build.py` | Generates the graphics on this page |

</details>

## Feedback

Please open an [issue](https://github.com/Jinkra/JinkraMineShader/issues) with your Blender version, the add-on version, and the shader pack’s name and version. Screenshots and the conversion report help a lot.

## License and credits

This add-on is licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE). You may use, modify and share it. If you share a modified version, it must use the same license and come with its source code.

Shader pack parsing and translation are based on [blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer) (GPL-3.0-or-later, by Jacob and OpenAI Codex). [NOTICE.md](NOTICE.md) lists the changes and other references.

Shader packs belong to their own authors. This project has no connection with Mojang or Microsoft.

<p align="center">© Made by <a href="https://github.com/Jinkra">Jinkra</a></p>
