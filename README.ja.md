<p align="center">
  <img src="images/ui/ja/hero.svg" width="100%" alt="JinkraMineShader：MC のシェーダーを、Blender へ。">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <b>日本語</b>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/btn-download-dark.svg"><img src="images/ui/ja/btn-download-light.svg" width="200" alt="ダウンロード"></picture></a>
  <a href="#クイックスタート"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/btn-start-dark.svg"><img src="images/ui/ja/btn-start-light.svg" width="200" alt="クイックスタート"></picture></a>
  <a href="#作例"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/btn-gallery-dark.svg"><img src="images/ui/ja/btn-gallery-light.svg" width="200" alt="作例を見る"></picture></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/issues"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/btn-issue-dark.svg"><img src="images/ui/ja/btn-issue-light.svg" width="200" alt="問題を報告"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/Jinkra/JinkraMineShader/releases/latest"><img src="https://img.shields.io/github/v/release/Jinkra/JinkraMineShader?label=%E3%83%90%E3%83%BC%E3%82%B8%E3%83%A7%E3%83%B3&color=ff9d42&labelColor=2a1d16&style=flat-square" alt="バージョン"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/releases"><img src="https://img.shields.io/github/downloads/Jinkra/JinkraMineShader/total?label=%E3%83%80%E3%82%A6%E3%83%B3%E3%83%AD%E3%83%BC%E3%83%89&color=4fc79a&labelColor=2a1d16&style=flat-square" alt="ダウンロード"></a>
  <a href="#クイックスタート"><img src="https://img.shields.io/static/v1?label=Blender&message=4.2%2B&color=62b5ee&labelColor=2a1d16&style=flat-square" alt="Blender 4.2+"></a>
  <a href="#ライセンスと謝辞"><img src="https://img.shields.io/static/v1?label=%E3%83%A9%E3%82%A4%E3%82%BB%E3%83%B3%E3%82%B9&message=GPL-3.0&color=d9705b&labelColor=2a1d16&style=flat-square" alt="ライセンス"></a>
  <a href="https://github.com/Jinkra/JinkraMineShader/commits/main"><img src="https://img.shields.io/static/v1?label=%E9%95%B7%E6%9C%9F%E3%83%A1%E3%83%B3%E3%83%86%E3%83%8A%E3%83%B3%E3%82%B9&message=%E7%B6%99%E7%B6%9A%E7%9A%84%E3%81%AB%E6%9B%B4%E6%96%B0%E4%B8%AD&color=238636&labelColor=2a1d16&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgMi41IDQgNS42djUuOWMwIDQuOSAzLjMgOC4zIDggMTAgNC43LTEuNyA4LTUuMSA4LTEwVjUuNnoiLz48cGF0aCBkPSJNOC4zIDEybDIuNiAyLjYgNC44LTUiLz48L3N2Zz4%3D&style=flat-square" alt="長期メンテナンス：継続的に更新中"></a>
</p>

JinkraMineShader は Blender のアドオンです。Minecraft のシェーダーパックを選ぶと、ブロックのシーンに、それに合った空、日光、霧、雲、水面、ブルーム、色調整を付けます。

<p align="center">
  <a href="#シェーダーパックの設定"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-pack-dark.svg"><img src="images/ui/ja/scene-pack-light.svg" width="400" alt="シェーダーパックを読み込む：ZIP を選ぶだけで、空、日光、水面を自動で設定"></picture></a>
  <a href="#時間と天気"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-time-dark.svg"><img src="images/ui/ja/scene-time-light.svg" width="400" alt="昼から夜へ：時間を動かして、早朝から深夜まで"></picture></a>
  <a href="#時間と天気"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-weather-dark.svg"><img src="images/ui/ja/scene-weather-light.svg" width="400" alt="晴れ、雨、霧：空、雨すじ、見通しがまとめて変わる"></picture></a>
  <a href="#ブロック素材と光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-blocks-dark.svg"><img src="images/ui/ja/scene-blocks-light.svg" width="400" alt="28 種類のブロック素材：選んだ物に適用。1 ブロック 1 m で並ぶ"></picture></a>
  <a href="#ブロック素材と光"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-glow-dark.svg"><img src="images/ui/ja/scene-glow-light.svg" width="400" alt="光るブロック：明るさは 0〜15。周りを照らすこともできる"></picture></a>
  <a href="#そのほかの機能"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/scene-anim-dark.svg"><img src="images/ui/ja/scene-anim-light.svg" width="400" alt="昼夜のアニメーション：時間にキーフレームを打つと、レンダリングでも光が変わる"></picture></a>
</p>

<p align="center">
  <a href="#対応するシェーダーパック"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-packs-dark.svg"><img src="images/ui/ja/nav-packs-light.svg" width="130" alt="対応パック"></picture></a>
  <a href="#仕組み"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-how-dark.svg"><img src="images/ui/ja/nav-how-light.svg" width="130" alt="仕組み"></picture></a>
  <a href="#更新"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-update-dark.svg"><img src="images/ui/ja/nav-update-light.svg" width="130" alt="更新"></picture></a>
  <a href="#よくある質問"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-faq-dark.svg"><img src="images/ui/ja/nav-faq-light.svg" width="130" alt="よくある質問"></picture></a>
  <a href="#制限"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-limits-dark.svg"><img src="images/ui/ja/nav-limits-light.svg" width="130" alt="制限"></picture></a>
  <a href="#ライセンスと謝辞"><picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/nav-license-dark.svg"><img src="images/ui/ja/nav-license-light.svg" width="130" alt="ライセンス"></picture></a>
</p>

## クイックスタート

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/steps-1-dark.svg"><img src="images/ui/ja/steps-1-light.svg" width="264" alt="1. Blender に入れる：ZIP をウィンドウへドラッグして確定"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/steps-2-dark.svg"><img src="images/ui/ja/steps-2-light.svg" width="264" alt="2. シェーダーパックを選ぶ：自動で適用され、レンダー表示に切り替わる"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/steps-3-dark.svg"><img src="images/ui/ja/steps-3-light.svg" width="264" alt="3. 時間と天気を調整：時間を動かし、晴れ、雨、霧を切り替え"></picture>
</p>

**必要なもの**：Blender 4.2 以降。シェーダーパックは Iris または OptiFine 形式の ZIP を、展開せずに使います。パックがなくても内蔵の光で使えます。アドオンの画面は簡体字中国語なので、ボタン名には訳を添えています。

1. [Releases](https://github.com/Jinkra/JinkraMineShader/releases/latest) から `jinkra_mine_shader-バージョン.zip` をダウンロードします。展開は不要です。
2. ZIP を Blender のウィンドウへドラッグして確定します。**編集 → プリファレンス** のエクステンション入手画面で、右上のメニューからディスクを指定してインストールすることもできます。
3. 3D ビューで `N` を押してサイドバーを開き、**MC 光影** タブに切り替えます。
4. **创建示例场景**（見本シーンを作成）を押すと、すぐに試せます。自分のシーンを使うなら飛ばしてかまいません。
5. **选择光影包**（シェーダーパックを選択）を押すと自動で適用され、レンダー表示に切り替わります。パックがなければ **应用到场景**（シーンに適用）を押します。

> [!IMPORTANT]
> 1.x を入れている場合は、先にプリファレンスで削除してください。

## 作例

<p align="center">
  <img src="docs/images/complementary-day.png" width="100%" alt="Complementary Reimagined、昼">
</p>

<table>
  <tr>
    <td width="50%" align="center"><b>BSL、夕焼け</b><br><img src="docs/images/bsl-sunset.png" width="100%" alt="BSL、夕焼け"></td>
    <td width="50%" align="center"><b>Complementary、夜</b><br><img src="docs/images/complementary-night.png" width="100%" alt="Complementary、夜"></td>
  </tr>
  <tr>
    <td width="50%" align="center"><b>Photon、昼</b><br><img src="docs/images/photon-day.png" width="100%" alt="Photon、昼"></td>
    <td width="50%" align="center"><b>Complementary、雨</b><br><img src="docs/images/complementary-rain.png" width="100%" alt="Complementary、雨"></td>
  </tr>
</table>

すべて付属の見本シーンです。Blender 5.3.1 の EEVEE で直接レンダリングし、後から加工していません。

## 時間と天気

**时间**（時間）を動かすと、太陽と月が Minecraft の昼夜に合わせて動きます。手動に切り替えて、太陽の高さと方向を直接決めることもできます。

| 天気 | 効果 |
|---|---|
| 晴天（晴れ） | パックの通常の見た目 |
| 雨天（雨） | 曇った空と雨すじ |
| 雾天（霧） | 遠くが見えない濃い霧 |

露出、日光、霧は個別に調整できます。

## シェーダーパックの設定

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/pack-1-dark.svg"><img src="images/ui/ja/pack-1-light.svg" width="264" alt="元のままの設定メニュー：パック独自の項目をBlender の中で変更"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/pack-2-dark.svg"><img src="images/ui/ja/pack-2-light.svg" width="264" alt="画質プリセット：パックに付属の段階をすぐに切り替え"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/pack-3-dark.svg"><img src="images/ui/ja/pack-3-light.svg" width="264" alt="変換レポート：使えた設定と使えなかった設定を一覧に"></picture>
</p>

パック独自の設定メニューを読み込みます。中国語訳があれば中国語で表示します。適用するたびに、テキストエディターの **JinkraMineShader 报告** に変換の結果が書かれます。

## ブロック素材と光

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/blocks-1-dark.svg"><img src="images/ui/ja/blocks-1-light.svg" width="264" alt="ブロック素材にする：物を選んで、メニューから選ぶ"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/blocks-2-dark.svg"><img src="images/ui/ja/blocks-2-light.svg" width="264" alt="明るさレベル：ゲームと同じ0 から 15 まで"></picture>
  <picture><source media="(prefers-color-scheme: dark)" srcset="images/ui/ja/blocks-3-dark.svg"><img src="images/ui/ja/blocks-3-light.svg" width="264" alt="名前で自動判別：読み込んだワールドの水、ガラス、光るブロック"></picture>
</p>

- **ブロック素材**：28 種類あり、選んだ物に適用します。テクスチャはアドオンが作ったもので、Minecraft の元のテクスチャは含みません。
- **让发光方块照亮周围**（光るブロックで周りを照らす）：光るブロックの位置に、最大 100 個の点光源を置きます。
- **読み込んだワールド**：jmc2obj、Mineways、MCprep などで読み込んだワールドでは、水、ガラス、葉、光るブロックを素材名で判別します。

## そのほかの機能

| 機能 | 説明 |
|---|---|
| 昼夜のアニメーション | **时间**（時間）の上で `I` を押すとキーフレームが入り、再生とレンダリングで光が変わる |
| 雲の種類 | 標準は速く描けるブロック状の雲。パックの設定に合わせた立体的な雲も選べるが、性能の良い GPU が必要 |
| 品質 | **快速**（速い）は確認や内蔵 GPU 用、**标准**（標準）は多くの GPU 用、**高** は最終出力用 |
| テクスチャをくっきり表示 | 読み込んだモデルのドット絵テクスチャのぼやけをなくす |
| プリセット | パックの場所と全設定を JSON に書き出し、別のプロジェクトで読み込む |

## 仕組み

<p align="center">
  <img src="images/ui/ja/arch.svg" width="100%" alt="シェーダーパック → 設定を読む → 空と天気 / 光と霧 / 水面と素材 → Blender ノード → あなたの画面">
</p>

パックの設定と色を読み取り、Blender のノードで近い見た目を作ります。**パックの GLSL コードは実行しません**。そのため雰囲気は近くても、ゲームと完全に同じにはなりません。

## 対応するシェーダーパック

| シェーダーパック | 状況 |
|---|---|
| Complementary Reimagined、BSL、Photon | テスト済み |
| ほかの Iris / OptiFine 用パック | 読み込めるが、見た目は個別に確認していない |

一般的な設定名を使うパックほど、正確に再現できます。シェーダーパックは付属しないので、各作者のページからダウンロードしてください。

## 更新

[Releases](https://github.com/Jinkra/JinkraMineShader/releases) から新しい ZIP をダウンロードし、もう一度 Blender へドラッグします。各バージョンの変更は[更新履歴（中国語）](CHANGELOG.md)をご覧ください。

## よくある質問

<details open>
<summary><b>レンダリングが遅い</b></summary>

**质量**（品質）を **快速**（速い）にし、雲は **方块云**（ブロック状の雲）を選びます。

</details>

<details open>
<summary><b>shaders フォルダーがないと表示される</b></summary>

シェーダーパックではないか、ZIP の中にさらに ZIP が入っています。

</details>

<details open>
<summary><b>ブルームと色調整が出ない</b></summary>

シーンに独自のコンポジットノードがある場合は、それを残し、上書きしません。

</details>

## 制限

- 画面は簡体字中国語だけです。
- パックが独自のコードで作る特殊効果は再現されません。使えなかった設定はレポートに載ります。
- 立体的な雲には、性能の良い GPU が必要です。
- 光るブロックで周りを照らす点光源は、最大 100 個です。

## ビルドとテスト

<details open>
<summary><b>ビルド、テスト、主なファイル</b></summary>

ビルド：

```bash
blender --command extension build --source-dir jinkra_mine_shader
```

テスト：

```bash
python3 tests/test_core.py && python3 tests/test_shader_settings.py
```

```bash
blender -b --factory-startup --python-exit-code 1 -P tests/test_blender_features.py
```

| 場所 | 内容 |
|---|---|
| `jinkra_mine_shader/` | アドオン本体 |
| `tests/` | 自動テスト |
| `docs/images/` | 作例 |
| `images/ui/build.py` | このページの図を作るスクリプト |

</details>

## フィードバック

問題があれば [Issue](https://github.com/Jinkra/JinkraMineShader/issues) を作り、Blender とアドオンのバージョン、シェーダーパックの名前とバージョンを書いてください。スクリーンショットと変換レポートがあると助かります。

## ライセンスと謝辞

このアドオンは **GPL-3.0-or-later** です。[LICENSE](LICENSE) をご覧ください。使用、改変、再配布ができます。改変版を配布する時は、同じライセンスを使い、ソースも公開してください。

シェーダーパックの解析と変換は [blender-shaderpack-renderer](https://github.com/notjacobwashere/blender-shaderpack-renderer)（GPL-3.0-or-later、作者 Jacob and OpenAI Codex）をもとにしています。変更点とほかの参考プロジェクトは [NOTICE.md](NOTICE.md) にあります。

シェーダーパックの著作権は各作者にあります。このプロジェクトは Mojang や Microsoft とは関係ありません。

<p align="center">© Made by <a href="https://github.com/Jinkra">Jinkra</a></p>
