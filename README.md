<p align="center">
  <img src="images/ui/zh-CN/hero.svg" width="100%" alt="JinkraMineShader：把 MC 光影包，搬进 Blender。">
</p>

<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/btn-download-dark.svg"><img src="images/ui/zh-CN/btn-download-light.svg" width="200" alt="下载最新版"></picture></a>
  <a href="#快速开始"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/btn-start-dark.svg"><img src="images/ui/zh-CN/btn-start-light.svg" width="200" alt="快速开始"></picture></a>
  <a href="#效果展示"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/btn-gallery-dark.svg"><img src="images/ui/zh-CN/btn-gallery-light.svg" width="200" alt="看效果"></picture></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/issues"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/btn-issue-dark.svg"><img src="images/ui/zh-CN/btn-issue-light.svg" width="200" alt="反馈问题"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><img src="https://img.shields.io/github/v/release/Jinkra/JinkraMineShader?label=%E7%89%88%E6%9C%AC&color=ff9d42&labelColor=2a1d16&style=flat-square" alt="版本"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/releases"><img src="https://img.shields.io/github/downloads/Jinkra/JinkraMineShader/total?label=%E4%B8%8B%E8%BD%BD&color=4fc79a&labelColor=2a1d16&style=flat-square" alt="下载"></a>
  <a href="#快速开始"><img src="https://img.shields.io/static/v1?label=Blender&message=4.2%2B&color=62b5ee&labelColor=2a1d16&style=flat-square" alt="Blender 4.2+"></a>
  <a href="#许可证和致谢"><img src="https://img.shields.io/static/v1?label=%E8%AE%B8%E5%8F%AF%E8%AF%81&message=GPL-3.0&color=d9705b&labelColor=2a1d16&style=flat-square" alt="许可证"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/commits/main"><img src="https://img.shields.io/static/v1?label=%E9%95%BF%E6%9C%9F%E7%BB%B4%E6%8A%A4&message=%E6%8C%81%E7%BB%AD%E6%9B%B4%E6%96%B0%E4%B8%AD&color=238636&labelColor=2a1d16&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgMi41IDQgNS42djUuOWMwIDQuOSAzLjMgOC4zIDggMTAgNC43LTEuNyA4LTUuMSA4LTEwVjUuNnoiLz48cGF0aCBkPSJNOC4zIDEybDIuNiAyLjYgNC44LTUiLz48L3N2Zz4%3D&style=flat-square" alt="长期维护：持续更新中"></a>
</p>

JinkraMineShader 是 Blender 插件。选一个 Minecraft 光影包，它就给方块场景套上对应的天空、阳光、雾、云、水面、泛光和调色。

<p align="center">
  <a href="#光影包设置"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-pack-dark.svg"><img src="images/ui/zh-CN/scene-pack-light.svg" width="400" alt="加载光影包：选一个 ZIP，天空、阳光和水面自动配好"></picture></a>
  <a href="#时间和天气"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-time-dark.svg"><img src="images/ui/zh-CN/scene-time-light.svg" width="400" alt="昼夜变化：拖动时间，从清晨走到深夜"></picture></a>
  <a href="#时间和天气"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-weather-dark.svg"><img src="images/ui/zh-CN/scene-weather-light.svg" width="400" alt="晴天、雨天、雾天：天空、雨丝和能见度跟着一起变"></picture></a>
  <a href="#方块材质和发光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-blocks-dark.svg"><img src="images/ui/zh-CN/scene-blocks-light.svg" width="400" alt="28 种方块材质：选中物体就能换，贴图按 1 米一格平铺"></picture></a>
  <a href="#方块材质和发光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-glow-dark.svg"><img src="images/ui/zh-CN/scene-glow-light.svg" width="400" alt="发光方块：按 0–15 级发光，还能照亮周围"></picture></a>
  <a href="#其他功能"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/scene-anim-dark.svg"><img src="images/ui/zh-CN/scene-anim-light.svg" width="400" alt="昼夜动画：给时间插入关键帧，渲染时光照跟着变"></picture></a>
</p>

<p align="center">
  <a href="#支持的光影包"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-packs-dark.svg"><img src="images/ui/zh-CN/nav-packs-light.svg" width="130" alt="支持的光影包"></picture></a>
  <a href="#工作方式"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-how-dark.svg"><img src="images/ui/zh-CN/nav-how-light.svg" width="130" alt="工作方式"></picture></a>
  <a href="#更新"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-update-dark.svg"><img src="images/ui/zh-CN/nav-update-light.svg" width="130" alt="更新"></picture></a>
  <a href="#常见问题"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-faq-dark.svg"><img src="images/ui/zh-CN/nav-faq-light.svg" width="130" alt="常见问题"></picture></a>
  <a href="#已知限制"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-limits-dark.svg"><img src="images/ui/zh-CN/nav-limits-light.svg" width="130" alt="已知限制"></picture></a>
  <a href="#许可证和致谢"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/nav-license-dark.svg"><img src="images/ui/zh-CN/nav-license-light.svg" width="130" alt="许可证和致谢"></picture></a>
</p>

## 快速开始

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/steps-1-dark.svg"><img src="images/ui/zh-CN/steps-1-light.svg" width="264" alt="1. 装进 Blender：把 ZIP 拖进窗口，点确定"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/steps-2-dark.svg"><img src="images/ui/zh-CN/steps-2-light.svg" width="264" alt="2. 选择光影包：自动应用，并切到渲染视图"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/steps-3-dark.svg"><img src="images/ui/zh-CN/steps-3-light.svg" width="264" alt="3. 调时间和天气：拖动时间，切换晴、雨、雾"></picture>
</p>

**你需要**：Blender 4.2 或更高版本。光影包选 Iris 或 OptiFine 格式的 ZIP，不用解压；没有光影包也能用内置光照。

1. 从 [Releases](https://github.com/Jinkra/JinkraMineShader/releases/latest) 下载 `jinkra_mine_shader-版本号.zip`，不用解压。
2. 把 ZIP 拖进 Blender 窗口，点确定。也可以在 **编辑 → 偏好设置 → 获取扩展** 右上角的菜单里选 **从磁盘安装**。
3. 在 3D 视图按 `N` 打开侧边栏，切到 **MC 光影** 标签。
4. 点 **创建示例场景**，马上有东西可看。用自己的场景可以跳过。
5. 点 **选择光影包**，插件会自动应用，并切到渲染视图。没有光影包就点 **应用到场景**。

> [!IMPORTANT]
> 装过 1.x 的话，先在偏好设置里删除旧版。

## 效果展示

<p align="center">
  <img src="docs/images/complementary-day.png" width="100%" alt="Complementary Reimagined 白天">
</p>

<table>
  <tr>
    <td width="50%" align="center"><b>BSL 日落</b><br><img src="docs/images/bsl-sunset.png" width="100%" alt="BSL 日落"></td>
    <td width="50%" align="center"><b>Complementary 夜晚</b><br><img src="docs/images/complementary-night.png" width="100%" alt="Complementary 夜晚"></td>
  </tr>
  <tr>
    <td width="50%" align="center"><b>Photon 白天</b><br><img src="docs/images/photon-day.png" width="100%" alt="Photon 白天"></td>
    <td width="50%" align="center"><b>Complementary 雨天</b><br><img src="docs/images/complementary-rain.png" width="100%" alt="Complementary 雨天"></td>
  </tr>
</table>

都是插件自带的示例场景，用 Blender 5.3.1 的 EEVEE 直接渲染，没有后期处理。

## 时间和天气

拖动 **时间**，太阳和月亮会按 Minecraft 的昼夜移动。也可以改成手动，直接设置太阳的高度和方位。

| 天气 | 效果 |
|---|---|
| 晴天 | 光影包的正常效果 |
| 雨天 | 阴沉的天空和雨丝 |
| 雾天 | 浓雾，远处看不清 |

曝光、阳光和雾都可以单独微调。

## 光影包设置

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/pack-1-dark.svg"><img src="images/ui/zh-CN/pack-1-light.svg" width="264" alt="原样的设置菜单：光影包自己的选项，直接在 Blender 里改"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/pack-2-dark.svg"><img src="images/ui/zh-CN/pack-2-light.svg" width="264" alt="画质预设：一键切换光影包自带的档位"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/pack-3-dark.svg"><img src="images/ui/zh-CN/pack-3-light.svg" width="264" alt="转换报告：哪些设置用上了，哪些没有，都列出来"></picture>
</p>

插件会读出光影包自己的设置菜单，有中文翻译时显示中文。每次应用后，文本编辑器里的 **JinkraMineShader 报告** 会写明转换结果。

## 方块材质和发光

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/blocks-1-dark.svg"><img src="images/ui/zh-CN/blocks-1-light.svg" width="264" alt="设为方块材质：选中物体，从菜单里挑一种"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/blocks-2-dark.svg"><img src="images/ui/zh-CN/blocks-2-light.svg" width="264" alt="设置发光等级：和游戏一样，从 0 到 15"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-CN/blocks-3-dark.svg"><img src="images/ui/zh-CN/blocks-3-light.svg" width="264" alt="自动识别：导入的世界里，水、玻璃和发光方块按名字认出"></picture>
</p>

- **方块材质**：共 28 种，应用到选中的物体。贴图由插件生成，不含 Minecraft 原版贴图。
- **让发光方块照亮周围**：在这些方块处放置点光源，最多 100 个。
- **导入的世界**：用 jmc2obj、Mineways 或 MCprep 等工具导入的世界，会按材质名识别水、玻璃、树叶和发光方块。

## 其他功能

| 功能 | 说明 |
|---|---|
| 昼夜动画 | 鼠标停在 **时间** 上按 `I` 插入关键帧，播放和渲染时光照跟着变化 |
| 云的样式 | 默认是方块云，渲染快；也可以换成按光影包参数生成的体积云，需要较好的显卡 |
| 质量 | **快速** 适合预览和核显，**标准** 适合大多数独立显卡，**高** 用于最终出图 |
| 贴图去模糊 | 让导入模型的像素贴图清晰显示 |
| 预设 | 把光影包路径和全部设置导出成 JSON，换个工程再导入 |

## 工作方式

<p align="center">
  <img src="images/ui/zh-CN/arch.svg" width="100%" alt="光影包 → 读取设置 → 天空和天气 / 光照和雾 / 水面和材质 → Blender 节点 → 你的画面">
</p>

插件读取光影包的设置和颜色，用 Blender 的节点重建相近的画面，**不会运行光影包里的 GLSL 代码**。所以风格接近，但不会和游戏完全一样。

## 支持的光影包

| 光影包 | 情况 |
|---|---|
| Complementary Reimagined、BSL、Photon | 测试过 |
| 其他 Iris / OptiFine 光影包 | 可以加载，效果没有逐个检查 |

选项越常见的光影包，还原得越准。插件不附带光影包，请从各自作者的页面下载。

## 更新

从 [Releases](https://github.com/Jinkra/JinkraMineShader/releases) 下载新版 ZIP，再拖进 Blender 一次。每个版本的变化见 [更新记录](CHANGELOG.md)。

## 常见问题

<details open>
<summary><b>渲染太慢？</b></summary>

把 **质量** 改成 **快速**，云的样式选 **方块云**。

</details>

<details open>
<summary><b>提示里面没有 shaders 文件夹？</b></summary>

选的不是光影包，或者 ZIP 外面又套了一层压缩包。

</details>

<details open>
<summary><b>画面里没有泛光和调色？</b></summary>

场景已有自己的合成节点时，插件会保留它们，不会覆盖。

</details>

## 已知限制

- 界面只有中文。
- 光影包用自己的代码实现的特殊效果不会出现，用不上的设置会列在报告里。
- 体积云需要较好的显卡。
- 让发光方块照亮周围时，点光源最多 100 个。

## 从源码打包和测试

<details open>
<summary><b>打包、测试和主要文件</b></summary>

打包：

```bash
blender --command extension build --source-dir jinkra_mine_shader
```

测试：

```bash
python3 tests/test_core.py && python3 tests/test_shader_settings.py
```

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
```

| 路径 | 内容 |
|---|---|
| `jinkra_mine_shader/` | 插件本体 |
| `tests/` | 自动测试 |
| `docs/images/` | 效果图 |
| `images/ui/build.py` | 生成本页的配图 |

</details>

## 反馈

遇到问题请提 [Issue](https://github.com/Jinkra/JinkraMineShader/issues)，写上 Blender 版本、插件版本、光影包名称和版本，最好附上截图和转换报告。

## 许可证和致谢

本插件使用 **GPL-3.0-or-later**，见 [LICENSE](LICENSE)。你可以使用、修改和再发布，发布改过的版本时也要用同样的许可证并公开源码。

光影包的解析和翻译基于 [blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer)（GPL-3.0-or-later，作者 Jacob and OpenAI Codex）。改动和其他参考项目见 [NOTICE.md](NOTICE.md)。

光影包的版权归各自作者所有。本项目与 Mojang、Microsoft 无关。

<p align="center">© Made by <a href="https://github.com/Jinkra">Jinkra</a></p>
