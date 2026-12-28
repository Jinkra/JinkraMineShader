# 第三方代码与署名

JinkraMineShader 按 GPL-3.0-or-later 发布，全文见 [LICENSE](LICENSE)。

## Minecraft ShaderPack Bridge

- 项目：[blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer) 0.5.0
- 作者：Jacob and OpenAI Codex
- 许可证：GPL-3.0-or-later

本插件的光影包解析、参数翻译和 Blender 场景生成以它为基础。以下文件来自该项目，并在 2026 年 12 月由 Jinkra 修改：

| 文件 | 主要修改 |
|---|---|
| `bridge.py`（原 `__init__.py`） | 重写昼夜光照、夜空、方块云、雨雾天气和质量档位；界面移到 `ui.py` |
| `parser.py` | 优先读取光影包的简体中文翻译；损坏或加密的 ZIP 给出明确提示 |
| `translator.py` | 增加配方的保存与读取，并接入 `look.py` 的数值校准 |
| `settings_ui.py` | 界面改为中文；修复面板在新场景中无法显示的问题 |
| `adapters.py`、`shader_settings.py`、`mineimator_compat.py` | 未修改 |
| `tests/` 中除 `test_blender_features.py` 外的文件 | 调整导入路径和断言 |

`look.py`、`sky.py`、`blocks.py`、`demo.py`、`ui.py` 为本项目新写。

## 参考过但没有使用代码的项目

- [MCprep](https://github.com/Moo-Ack-Productions/MCprep)（GPL-3.0）：方块材质按名称识别的做法
- [labpbr_bsdf](https://github.com/tsumi7/labpbr_bsdf)（CC0）：LabPBR 材质参数的含义

方块贴图由插件程序生成，不包含 Minecraft 原版贴图。插件不附带任何光影包，光影包的版权归各自作者所有。
