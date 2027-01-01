<p align="center">
  <img src="images/ui/zh-TW/hero.svg" width="100%" alt="JinkraMineShader：把 MC 光影包，搬進 Blender。">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <b>繁體中文</b> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/btn-download-dark.svg"><img src="images/ui/zh-TW/btn-download-light.svg" width="200" alt="下載最新版"></picture></a>
  <a href="#快速開始"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/btn-start-dark.svg"><img src="images/ui/zh-TW/btn-start-light.svg" width="200" alt="快速開始"></picture></a>
  <a href="#效果展示"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/btn-gallery-dark.svg"><img src="images/ui/zh-TW/btn-gallery-light.svg" width="200" alt="看效果"></picture></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/issues"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/btn-issue-dark.svg"><img src="images/ui/zh-TW/btn-issue-light.svg" width="200" alt="回報問題"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><img src="https://img.shields.io/github/v/release/Jinkra/JinkraMineShader?label=%E7%89%88%E6%9C%AC&color=ff9d42&labelColor=2a1d16&style=flat-square" alt="版本"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/releases"><img src="https://img.shields.io/github/downloads/Jinkra/JinkraMineShader/total?label=%E4%B8%8B%E8%BC%89&color=4fc79a&labelColor=2a1d16&style=flat-square" alt="下載"></a>
  <a href="#快速開始"><img src="https://img.shields.io/static/v1?label=Blender&message=4.2%2B&color=62b5ee&labelColor=2a1d16&style=flat-square" alt="Blender 4.2+"></a>
  <a href="#授權和致謝"><img src="https://img.shields.io/static/v1?label=%E6%8E%88%E6%AC%8A&message=GPL-3.0&color=d9705b&labelColor=2a1d16&style=flat-square" alt="授權"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/commits/main"><img src="https://img.shields.io/static/v1?label=%E9%95%B7%E6%9C%9F%E7%B6%AD%E8%AD%B7&message=%E6%8C%81%E7%BA%8C%E6%9B%B4%E6%96%B0%E4%B8%AD&color=238636&labelColor=2a1d16&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgMi41IDQgNS42djUuOWMwIDQuOSAzLjMgOC4zIDggMTAgNC43LTEuNyA4LTUuMSA4LTEwVjUuNnoiLz48cGF0aCBkPSJNOC4zIDEybDIuNiAyLjYgNC44LTUiLz48L3N2Zz4%3D&style=flat-square" alt="長期維護：持續更新中"></a>
</p>

JinkraMineShader 是 Blender 外掛。選一個 Minecraft 光影包，它就替方塊場景套上對應的天空、陽光、霧、雲、水面、泛光和調色。

<p align="center">
  <a href="#光影包設定"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-pack-dark.svg"><img src="images/ui/zh-TW/scene-pack-light.svg" width="400" alt="載入光影包：選一個 ZIP，天空、陽光和水面自動配好"></picture></a>
  <a href="#時間和天氣"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-time-dark.svg"><img src="images/ui/zh-TW/scene-time-light.svg" width="400" alt="晝夜變化：拖曳時間，從清晨走到深夜"></picture></a>
  <a href="#時間和天氣"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-weather-dark.svg"><img src="images/ui/zh-TW/scene-weather-light.svg" width="400" alt="晴天、雨天、霧天：天空、雨絲和能見度跟著一起變"></picture></a>
  <a href="#方塊材質和發光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-blocks-dark.svg"><img src="images/ui/zh-TW/scene-blocks-light.svg" width="400" alt="28 種方塊材質：選取物件就能換，貼圖按 1 公尺一格平鋪"></picture></a>
  <a href="#方塊材質和發光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-glow-dark.svg"><img src="images/ui/zh-TW/scene-glow-light.svg" width="400" alt="發光方塊：按 0–15 級發光，還能照亮周圍"></picture></a>
  <a href="#其他功能"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/scene-anim-dark.svg"><img src="images/ui/zh-TW/scene-anim-light.svg" width="400" alt="晝夜動畫：替時間插入關鍵影格，算圖時光照跟著變"></picture></a>
</p>

<p align="center">
  <a href="#支援的光影包"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-packs-dark.svg"><img src="images/ui/zh-TW/nav-packs-light.svg" width="130" alt="支援的光影包"></picture></a>
  <a href="#運作方式"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-how-dark.svg"><img src="images/ui/zh-TW/nav-how-light.svg" width="130" alt="運作方式"></picture></a>
  <a href="#更新"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-update-dark.svg"><img src="images/ui/zh-TW/nav-update-light.svg" width="130" alt="更新"></picture></a>
  <a href="#常見問題"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-faq-dark.svg"><img src="images/ui/zh-TW/nav-faq-light.svg" width="130" alt="常見問題"></picture></a>
  <a href="#已知限制"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-limits-dark.svg"><img src="images/ui/zh-TW/nav-limits-light.svg" width="130" alt="已知限制"></picture></a>
  <a href="#授權和致謝"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/nav-license-dark.svg"><img src="images/ui/zh-TW/nav-license-light.svg" width="130" alt="授權和致謝"></picture></a>
</p>

## 快速開始

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/steps-1-dark.svg"><img src="images/ui/zh-TW/steps-1-light.svg" width="264" alt="1. 裝進 Blender：把 ZIP 拖進視窗，按確定"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/steps-2-dark.svg"><img src="images/ui/zh-TW/steps-2-light.svg" width="264" alt="2. 選擇光影包：自動套用，並切到算圖檢視"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/steps-3-dark.svg"><img src="images/ui/zh-TW/steps-3-light.svg" width="264" alt="3. 調時間和天氣：拖曳時間，切換晴、雨、霧"></picture>
</p>

**你需要**：Blender 4.2 以上。光影包選 Iris 或 OptiFine 格式的 ZIP，不用解壓縮；沒有光影包也能用內建光照。外掛介面是簡體中文，下面的按鈕名稱照介面寫。

1. 從 [Releases](https://github.com/Jinkra/JinkraMineShader/releases/latest) 下載 `jinkra_mine_shader-版本號.zip`，不用解壓縮。
2. 把 ZIP 拖進 Blender 視窗，按確定。也可以在 Blender 偏好設定的「取得擴充功能」頁面，從右上角的選單選擇從磁碟安裝。
3. 在 3D 視圖按 `N` 開啟側邊欄，切到 **MC 光影** 標籤。
4. 按 **创建示例场景**，馬上有東西可看。用自己的場景可以跳過。
5. 按 **选择光影包**，外掛會自動套用，並切到算圖檢視。沒有光影包就按 **应用到场景**。

> [!IMPORTANT]
> 裝過 1.x 的話，先在偏好設定裡移除舊版。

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

都是外掛內建的範例場景，用 Blender 5.3.1 的 EEVEE 直接算圖，沒有後製。

## 時間和天氣

拖曳 **时间**，太陽和月亮會按 Minecraft 的晝夜移動。也可以改成手動，直接設定太陽的高度和方位。

| 天氣 | 效果 |
|---|---|
| 晴天 | 光影包的正常效果 |
| 雨天 | 陰沉的天空和雨絲 |
| 霧天（雾天） | 濃霧，遠處看不清 |

曝光、陽光和霧都可以單獨微調。

## 光影包設定

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/pack-1-dark.svg"><img src="images/ui/zh-TW/pack-1-light.svg" width="264" alt="原樣的設定選單：光影包自己的選項，直接在 Blender 裡改"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/pack-2-dark.svg"><img src="images/ui/zh-TW/pack-2-light.svg" width="264" alt="畫質預設：一鍵切換光影包內建的檔位"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/pack-3-dark.svg"><img src="images/ui/zh-TW/pack-3-light.svg" width="264" alt="轉換報告：哪些設定用上了，哪些沒有，都列出來"></picture>
</p>

外掛會讀出光影包自己的設定選單，有簡體中文翻譯時顯示中文。每次套用後，文字編輯器裡的 **JinkraMineShader 报告** 會寫明轉換結果。

## 方塊材質和發光

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/blocks-1-dark.svg"><img src="images/ui/zh-TW/blocks-1-light.svg" width="264" alt="設為方塊材質：選取物件，從選單裡挑一種"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/blocks-2-dark.svg"><img src="images/ui/zh-TW/blocks-2-light.svg" width="264" alt="設定發光等級：和遊戲一樣，從 0 到 15"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/zh-TW/blocks-3-dark.svg"><img src="images/ui/zh-TW/blocks-3-light.svg" width="264" alt="自動辨識：匯入的世界裡，水、玻璃和發光方塊按名稱認出"></picture>
</p>

- **方塊材質**：共 28 種，套用到選取的物件。貼圖由外掛產生，不含 Minecraft 原版貼圖。
- **让发光方块照亮周围**：在發光方塊處放置點光源，最多 100 個。
- **匯入的世界**：用 jmc2obj、Mineways 或 MCprep 等工具匯入的世界，會按材質名辨識水、玻璃、樹葉和發光方塊。

## 其他功能

| 功能 | 說明 |
|---|---|
| 晝夜動畫 | 滑鼠停在 **时间** 上按 `I` 插入關鍵影格，播放和算圖時光照跟著變化 |
| 雲的樣式 | 預設是方塊雲，算圖快；也可以換成按光影包參數產生的體積雲，需要較好的顯示卡 |
| 品質（质量） | **快速** 適合預覽和內建顯示，**标准** 適合大多數獨立顯示卡，**高** 用於最終出圖 |
| 貼圖去模糊 | 讓匯入模型的像素貼圖清晰顯示 |
| 預設 | 把光影包路徑和全部設定匯出成 JSON，換個專案再匯入 |

## 運作方式

<p align="center">
  <img src="images/ui/zh-TW/arch.svg" width="100%" alt="光影包 → 讀取設定 → 天空和天氣 / 光照和霧 / 水面和材質 → Blender 節點 → 你的畫面">
</p>

外掛讀取光影包的設定和顏色，用 Blender 的節點重建相近的畫面，**不會執行光影包裡的 GLSL 程式碼**。所以風格接近，但不會和遊戲完全一樣。

## 支援的光影包

| 光影包 | 情況 |
|---|---|
| Complementary Reimagined、BSL、Photon | 測試過 |
| 其他 Iris / OptiFine 光影包 | 可以載入，效果沒有逐一檢查 |

選項越常見的光影包，還原得越準。外掛不附帶光影包，請從各自作者的頁面下載。

## 更新

從 [Releases](https://github.com/Jinkra/JinkraMineShader/releases) 下載新版 ZIP，再拖進 Blender 一次。每個版本的變化見 [更新記錄（簡體中文）](CHANGELOG.md)。

## 常見問題

<details open>
<summary><b>算圖太慢？</b></summary>

把 **质量** 改成 **快速**，雲的樣式選 **方块云**。

</details>

<details open>
<summary><b>提示裡面沒有 shaders 資料夾？</b></summary>

選的不是光影包，或者 ZIP 外面又套了一層壓縮檔。

</details>

<details open>
<summary><b>畫面裡沒有泛光和調色？</b></summary>

場景已有自己的合成節點時，外掛會保留它們，不會覆蓋。

</details>

## 已知限制

- 介面只有簡體中文。
- 光影包用自己的程式碼實現的特殊效果不會出現，用不上的設定會列在報告裡。
- 體積雲需要較好的顯示卡。
- 讓發光方塊照亮周圍時，點光源最多 100 個。

## 從原始碼打包和測試

<details open>
<summary><b>打包、測試和主要檔案</b></summary>

打包：

```bash
blender --command extension build --source-dir jinkra_mine_shader
```

測試：

```bash
python3 tests/test_core.py && python3 tests/test_shader_settings.py
```

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
```

| 路徑 | 內容 |
|---|---|
| `jinkra_mine_shader/` | 外掛本體 |
| `tests/` | 自動測試 |
| `docs/images/` | 效果圖 |
| `images/ui/build.py` | 產生本頁的配圖 |

</details>

## 回報問題

遇到問題請提 [Issue](https://github.com/Jinkra/JinkraMineShader/issues)，寫上 Blender 版本、外掛版本、光影包名稱和版本，最好附上截圖和轉換報告。

## 授權和致謝

本外掛使用 **GPL-3.0-or-later**，見 [LICENSE](LICENSE)。你可以使用、修改和再發布，發布改過的版本時也要用同樣的授權並公開原始碼。

光影包的解析和翻譯基於 [blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer)（GPL-3.0-or-later，作者 Jacob and OpenAI Codex）。改動和其他參考專案見 [NOTICE.md](NOTICE.md)。

光影包的版權歸各自作者所有。本專案與 Mojang、Microsoft 無關。

<p align="center">© Made by <a href="https://github.com/Jinkra">Jinkra</a></p>
