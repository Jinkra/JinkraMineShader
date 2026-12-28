# JinkraMineShader

在 Blender 里加载 Minecraft 光影包，给方块场景套上对应的天空、阳光、雾、云、水面、泛光和调色。支持 Iris/OptiFine 格式的 ZIP，界面为中文。

![Complementary Reimagined 白天](docs/images/complementary-day.png)

| BSL 日落 | Complementary 夜晚 |
|---|---|
| ![BSL 日落](docs/images/bsl-sunset.png) | ![Complementary 夜晚](docs/images/complementary-night.png) |
| **Photon 白天** | **Complementary 雨天** |
| ![Photon 白天](docs/images/photon-day.png) | ![Complementary 雨天](docs/images/complementary-rain.png) |

以上均为插件自带的示例场景，用 Blender 5.3.1 EEVEE 直接渲染，没有后期处理。

## 安装

需要 Blender 4.2 或更高版本。

1. 从 [Releases](https://github.com/Jinkra/JinkraMineShader/releases) 下载 `jinkra_mine_shader-2.0.0.zip`，不用解压。
2. 把 ZIP 拖进 Blender 窗口，点确定。也可以在 **编辑 → 偏好设置 → 获取扩展** 右上角的菜单里选 **从磁盘安装**。
3. 在 3D 视图按 `N` 打开侧边栏，切到 **MC 光影** 标签。

装过 1.x 的话，先在偏好设置里删除旧版。

## 使用

1. 点 **创建示例场景**，马上能看到效果。用自己的场景可以跳过这一步。
2. 点 **选择光影包**，选一个光影包 ZIP。插件会自动应用，并切到渲染视图。
3. 拖动 **时间**，切换 **晴天、雨天、雾天**，或者微调曝光、阳光和雾。

没有光影包也能用：直接点 **应用到场景**，会使用内置的 Minecraft 光照。

### 其他功能

| 功能 | 说明 |
|---|---|
| 光影包设置 | 显示光影包自己的设置菜单和画质预设，有中文翻译时显示中文 |
| 方块材质 | 28 种方块材质，应用到选中的物体，贴图按 1 米一格平铺 |
| 发光等级 | 按 0–15 级设置自发光；**让发光方块照亮周围** 会在这些方块处放置点光源，最多 100 个 |
| 贴图去模糊 | 让导入模型的像素贴图清晰显示 |
| 预设 | 把光影包路径和全部设置导出为 JSON，换个工程再导入 |
| 云的样式 | 默认是方块云；也可换成按光影包参数生成的体积云，需要较好的显卡 |
| 昼夜动画 | 鼠标停在 **时间** 上按 `I` 插入关键帧，播放和渲染时光照跟着变化 |

导入的世界（例如用 jmc2obj、Mineways 或 MCprep 导入）会按材质名自动识别水、玻璃、树叶和发光方块。

## 和游戏里有什么不同

插件读取光影包的设置和颜色，用 Blender 的节点重建相近的画面，**不会运行光影包里的 GLSL 代码**，所以风格接近，但不会和游戏完全一样。选项越常见的光影包还原得越准。每次应用后，文本编辑器里的 **JinkraMineShader 报告** 会列出哪些设置用上了、哪些没有对应效果。

已用 Complementary Reimagined、BSL 和 Photon 测试。其他光影包可以加载，但效果没有逐个检查。

## 常见问题

**渲染太慢**：把 **质量** 改成 **快速**，云的样式选 **方块云**。

**提示“里面没有 shaders 文件夹”**：选的不是光影包，或者 ZIP 外面又套了一层压缩包。

**画面里没有泛光和调色**：场景已有自己的合成节点时，插件会保留它们，不会覆盖。

## 从源码打包和测试

```bash
blender --command extension build --source-dir jinkra_mine_shader
```

```bash
python3 tests/test_core.py && python3 tests/test_shader_settings.py
```

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
```

## 许可证

GPL-3.0-or-later，见 [LICENSE](LICENSE)。

光影包的解析和翻译基于 [blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer)（GPL-3.0-or-later，作者 Jacob and OpenAI Codex），改动和其他参考项目见 [NOTICE.md](NOTICE.md)。

本项目与 Mojang、Microsoft 无关。
