#!/usr/bin/env python3
"""生成 README 用的 SVG，只用标准库。改文字或配色后运行：python3 images/ui/build.py"""
import math
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
FONT = {
    'zh-CN': "'Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif",
    'zh-TW': "'Segoe UI','PingFang TC','Microsoft JhengHei','Noto Sans CJK TC',sans-serif",
    'ja': "'Segoe UI','Hiragino Sans','Yu Gothic UI','Meiryo','Noto Sans CJK JP',sans-serif",
    'en': "'Segoe UI',-apple-system,'Helvetica Neue','Noto Sans',Arial,sans-serif",
}
GOLD, GOOD, MAIN, ON_MAIN = '#ff9d42', '#4fc79a', '#ff9d42', '#2b1300'
THEME = {
    'dark': dict(ink='#faf4ee', soft='#b8aca2', acc='#ffab5c', top='#2b2523', left='#1d1817', right='#151110', line='#4d423d', off=('#6a615c', '#4a423e', '#36302d'), wire='#a07f66', dot='#ffe0c0'),
    'light': dict(ink='#2b201a', soft='#6f6058', acc='#b2540a', top='#faf3ec', left='#e6d9cd', right='#d4c3b4', line='#dccbbc', off=('#e2d7cd', '#c9bbae', '#b3a396'), wire='#c0906a', dot='#8f4206'),
}
TONE = {'gold': ('#ffe39a', '#ffb84a', '#d98516'), 'orange': ('#ffc58f', '#ff9d42', '#cf6c17'), 'sky': ('#bfe6ff', '#62b5ee', '#3680bd'), 'green': ('#a5dd6c', '#8a5a3a', '#6a4229'), 'soil': ('#a5734c', '#8a5a3a', '#6a4229'), 'leaf': ('#7cc455', '#4f9a37', '#3a7628'),
        'wood': ('#d9a066', '#b07a45', '#85582e'), 'brick': ('#e08a70', '#bb5b47', '#8e3f31'), 'white': ('#ffffff', '#e9dfd6', '#cbbcae'), 'water': ('#7fc8ff', '#3f8fdc', '#2b69ae'), 'stone': ('#c5c0bb', '#968f89', '#726b66'), 'lamp': ('#fff6cf', '#ffe08a', '#ffc24d'), 'sand': ('#f3e2b0', '#d8c084', '#b59d62')}
ICON = {
    'download': 'M12 4v11M7.5 10.5 12 15l4.5-4.5M4 20h16', 'start': 'M7 4.5v15l12-7.5z', 'gallery': 'M4 5h16v14H4zM4 16l5-5 4 4 2.5-2.5L20 17M15 9v.1',
    'issue': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7.5v5.5M12 16.4v.1', 'packs': 'M12 3 4 7v10l8 4 8-4V7zM4 7l8 4 8-4M12 11v10', 'how': 'M9 4h6v5H9zM3 15h6v5H3zM15 15h6v5h-6zM12 9v3M6 15v-3h12v3',
    'update': 'M20 11a8 8 0 1 0-1.5 6M20 5v6h-6', 'faq': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM9.5 9.5a2.5 2.5 0 1 1 3.6 2.2c-.8.4-1.1.9-1.1 1.8M12 16.6v.1',
    'limits': 'M12 4 2.8 20h18.4zM12 10v4.5M12 17.3v.1', 'license': 'M12 3 4.5 6v5.5c0 4.6 3 7.9 7.5 9.5 4.5-1.6 7.5-4.9 7.5-9.5V6zM8.8 12l2.3 2.3 4.2-4.4',
    'sliders': 'M4 7h9M17 7h3M4 12h3M11 12h9M4 17h10M18 17h2M15 5v4M9 10v4M16 15v4', 'report': 'M6 3h9l4 4v14H6zM9 11h7M9 15h7M9 7h3', 'moon': 'M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z',
    'sun': 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3 7 7M17 17l1.7 1.7M5.3 18.7 7 17M17 7l1.7-1.7',
}
SCENES, GROUPS = ['pack', 'time', 'weather', 'blocks', 'glow', 'anim'], ['steps', 'pack', 'blocks']
BTN, NAV, ARCH = ['download', 'start', 'gallery', 'issue'], ['packs', 'how', 'update', 'faq', 'limits', 'license'], ['orange', 'sky', 'gold', 'water', 'orange', 'leaf']
CSS_MORE = ('.w{animation:w 7s ease-in-out -3.2s infinite alternate}@keyframes w{0%,8%{transform:translateX(-150px)}92%,100%{transform:translateX(130px)}}'
            '.o{animation:o 8s linear infinite;transform-origin:200px 92px}@keyframes o{from{transform:rotate(-75deg)}to{transform:rotate(285deg)}}'
            '.q{animation:q 1.1s linear infinite}@keyframes q{from{transform:translateY(-12px);opacity:0}25%,75%{opacity:1}to{transform:translateY(34px);opacity:0}}'
            '.g{animation:g 4s ease-in-out infinite}@keyframes g{0%,100%{opacity:.45}50%{opacity:1}}'
            '.s{animation:s 5s linear infinite}@keyframes s{from{transform:translate(-40px,-20px)}to{transform:translate(44px,22px)}}')
DEFS = ('<linearGradient id="b" x2="1" y2=".8"><stop stop-color="#14100f"/><stop offset=".55" stop-color="#2a1c15"/><stop offset="1" stop-color="#6b3716"/></linearGradient>'
        '<radialGradient id="g" cx=".92" cy=".12" r=".55"><stop stop-color="#ffb35c" stop-opacity=".6"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>')

T = {
 'zh-CN': dict(name='JinkraMineShader', size=46, sub='Blender 的 Minecraft 光影包插件', slogan=('把 MC 光影包，', '搬进 Blender。'), foot='Blender 4.2 及以上  ·  支持 Iris / OptiFine 格式  ·  GPL-3.0',
    cards=[('加载光影包', '选一个 ZIP，', '天空、阳光和水面自动配好'), ('昼夜变化', '拖动时间，', '从清晨走到深夜'), ('晴天、雨天、雾天', '天空、雨丝和能见度', '跟着一起变'), ('28 种方块材质', '选中物体就能换，', '贴图按 1 米一格平铺'), ('发光方块', '按 0–15 级发光，', '还能照亮周围'), ('昼夜动画', '给时间插入关键帧，', '渲染时光照跟着变')],
    steps=[('装进 Blender', '把 ZIP 拖进窗口，', '点确定'), ('选择光影包', '自动应用，', '并切到渲染视图'), ('调时间和天气', '拖动时间，', '切换晴、雨、雾')],
    pack=[('原样的设置菜单', '光影包自己的选项，', '直接在 Blender 里改'), ('画质预设', '一键切换', '光影包自带的档位'), ('转换报告', '哪些设置用上了，', '哪些没有，都列出来')],
    blocks=[('设为方块材质', '选中物体，', '从菜单里挑一种'), ('设置发光等级', '和游戏一样，', '从 0 到 15'), ('自动识别', '导入的世界里，水、玻璃', '和发光方块按名字认出')],
    btn=('下载最新版', '快速开始', '看效果', '反馈问题'), nav=('支持的光影包', '工作方式', '更新', '常见问题', '已知限制', '许可证和致谢'),
    arch=('光影包', 'ZIP', '读取设置', '选项和颜色', '天空和天气', '云 · 星空 · 雨丝', '光照和雾', '太阳 · 月亮 · 环境光', '水面和材质', '按材质名识别', 'Blender 节点', '泛光 · 调色', '你的画面', 'EEVEE 渲染')),
 'zh-TW': dict(name='JinkraMineShader', size=46, sub='Blender 的 Minecraft 光影包外掛', slogan=('把 MC 光影包，', '搬進 Blender。'), foot='Blender 4.2 以上  ·  支援 Iris / OptiFine 格式  ·  GPL-3.0',
    cards=[('載入光影包', '選一個 ZIP，', '天空、陽光和水面自動配好'), ('晝夜變化', '拖曳時間，', '從清晨走到深夜'), ('晴天、雨天、霧天', '天空、雨絲和能見度', '跟著一起變'), ('28 種方塊材質', '選取物件就能換，', '貼圖按 1 公尺一格平鋪'), ('發光方塊', '按 0–15 級發光，', '還能照亮周圍'), ('晝夜動畫', '替時間插入關鍵影格，', '算圖時光照跟著變')],
    steps=[('裝進 Blender', '把 ZIP 拖進視窗，', '按確定'), ('選擇光影包', '自動套用，', '並切到算圖檢視'), ('調時間和天氣', '拖曳時間，', '切換晴、雨、霧')],
    pack=[('原樣的設定選單', '光影包自己的選項，', '直接在 Blender 裡改'), ('畫質預設', '一鍵切換', '光影包內建的檔位'), ('轉換報告', '哪些設定用上了，', '哪些沒有，都列出來')],
    blocks=[('設為方塊材質', '選取物件，', '從選單裡挑一種'), ('設定發光等級', '和遊戲一樣，', '從 0 到 15'), ('自動辨識', '匯入的世界裡，水、玻璃', '和發光方塊按名稱認出')],
    btn=('下載最新版', '快速開始', '看效果', '回報問題'), nav=('支援的光影包', '運作方式', '更新', '常見問題', '已知限制', '授權和致謝'),
    arch=('光影包', 'ZIP', '讀取設定', '選項和顏色', '天空和天氣', '雲 · 星空 · 雨絲', '光照和霧', '太陽 · 月亮 · 環境光', '水面和材質', '按材質名辨識', 'Blender 節點', '泛光 · 調色', '你的畫面', 'EEVEE 算圖')),
 'en': dict(name='JinkraMineShader', size=42, sub='Minecraft shader packs for Blender', slogan=('Your favorite shaders,', 'now in Blender.'), foot='Blender 4.2 or later  ·  Iris / OptiFine packs  ·  GPL-3.0',
    cards=[('Load a shader pack', 'Pick a ZIP. Sky, sunlight and', 'water are set up for you'), ('Day to night', 'Drag the time from early', 'morning to midnight'), ('Clear, rain or fog', 'The sky, rain and visibility', 'change together'), ('28 block materials', 'Apply one to any selected object,', 'tiled at 1 meter per block'), ('Glowing blocks', 'Light levels from 0 to 15 that', 'can light up what’s around'), ('Animated daylight', 'Keyframe the time and the', 'lighting follows in the render')],
    steps=[('Add it to Blender', 'Drag the ZIP into', 'the window and confirm'), ('Pick a shader pack', 'It’s applied right away', 'in rendered view'), ('Set time and weather', 'Drag the time, switch', 'between clear, rain and fog')],
    pack=[('The pack’s own menu', 'Change its original options', 'right inside Blender'), ('Quality profiles', 'Switch between the', 'pack’s built-in presets'), ('Conversion report', 'See which settings were', 'used and which weren’t')],
    blocks=[('Block materials', 'Select an object and', 'choose one from the menu'), ('Light levels', 'From 0 to 15,', 'just like the game'), ('Recognized by name', 'Water, glass and glowing', 'blocks in imported worlds')],
    btn=('Download', 'Quick start', 'Gallery', 'Get help'), nav=('Shader packs', 'How it works', 'Updating', 'FAQ', 'Limits', 'License'),
    arch=('Shader pack', 'ZIP', 'Read settings', 'options and colors', 'Sky and weather', 'clouds · stars · rain', 'Light and fog', 'sun · moon · ambient', 'Water and materials', 'found by name', 'Blender nodes', 'bloom · grading', 'Your render', 'EEVEE')),
 'ja': dict(name='JinkraMineShader', size=42, sub='Blender 用 Minecraft シェーダーパックアドオン', slogan=('MC のシェーダーを、', 'Blender へ。'), foot='Blender 4.2 以降  ·  Iris / OptiFine 形式  ·  GPL-3.0',
    cards=[('シェーダーパックを読み込む', 'ZIP を選ぶだけで、', '空、日光、水面を自動で設定'), ('昼から夜へ', '時間を動かして、', '早朝から深夜まで'), ('晴れ、雨、霧', '空、雨すじ、見通しが', 'まとめて変わる'), ('28 種類のブロック素材', '選んだ物に適用。', '1 ブロック 1 m で並ぶ'), ('光るブロック', '明るさは 0〜15。', '周りを照らすこともできる'), ('昼夜のアニメーション', '時間にキーフレームを打つと、', 'レンダリングでも光が変わる')],
    steps=[('Blender に入れる', 'ZIP をウィンドウへ', 'ドラッグして確定'), ('シェーダーパックを選ぶ', '自動で適用され、', 'レンダー表示に切り替わる'), ('時間と天気を調整', '時間を動かし、', '晴れ、雨、霧を切り替え')],
    pack=[('元のままの設定メニュー', 'パック独自の項目を', 'Blender の中で変更'), ('画質プリセット', 'パックに付属の段階を', 'すぐに切り替え'), ('変換レポート', '使えた設定と', '使えなかった設定を一覧に')],
    blocks=[('ブロック素材にする', '物を選んで、', 'メニューから選ぶ'), ('明るさレベル', 'ゲームと同じ', '0 から 15 まで'), ('名前で自動判別', '読み込んだワールドの', '水、ガラス、光るブロック')],
    btn=('ダウンロード', 'クイックスタート', '作例を見る', '問題を報告'), nav=('対応パック', '仕組み', '更新', 'よくある質問', '制限', 'ライセンス'),
    arch=('シェーダーパック', 'ZIP', '設定を読む', '項目と色', '空と天気', '雲 · 星空 · 雨', '光と霧', '太陽 · 月 · 環境光', '水面と素材', '素材名で判別', 'Blender ノード', 'ブルーム · 色調整', 'あなたの画面', 'EEVEE でレンダリング')),
}

CSS = ('.f{animation:f 1.6s linear infinite}@keyframes f{to{stroke-dashoffset:-24}}'
       '.p{animation:p 3.2s linear infinite}@keyframes p{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}'
       '.u{animation:u 5s ease-in-out infinite}@keyframes u{50%{transform:translateY(-7px)}}'
       '.d{animation:d 6s cubic-bezier(.3,.8,.4,1) infinite backwards}@keyframes d{0%{transform:translateY(-28px);opacity:0}9%,86%{transform:none;opacity:1}94%,100%{opacity:0}}'
       '.l{animation:l 6s linear infinite backwards}@keyframes l{0%,6%{opacity:0}12%,80%{opacity:1}88%,100%{opacity:0}}'
       '.r{animation:r 3s ease-out infinite backwards;transform-box:fill-box;transform-origin:center}@keyframes r{0%{transform:scale(.35);opacity:.9}100%{transform:scale(1);opacity:0}}'
       + CSS_MORE + '@media(prefers-reduced-motion:reduce){*{animation:none!important}}')

def text(x, y, s, size, fill, weight=400, anchor='start', extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'

def icon(name, x, y, size, color, wide=1.7):
    return f'<path transform="translate({x} {y}) scale({size/24:.3f})" d="{ICON[name]}" fill="none" stroke="{color}" stroke-width="{wide}" stroke-linecap="round" stroke-linejoin="round"/>'

def svg(lang, w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" lang="{lang}" xml:lang="{lang}" aria-label="{escape(label, True)}" '
            f'font-family="{FONT[lang]}"><style>{CSS}</style>{body}</svg>\n')

def cube(x, y, s, tone, h=None, cls='', style=''):
    """等距方块，(x, y) 是底面中心，s 是半宽，h 是高"""
    h, (t, l, r), k = h or s * 1.1, TONE[tone] if isinstance(tone, str) else tone, s / 2
    f = lambda pts, c: f'<path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}Z" fill="{c}"{edge}/>'
    edge = ' stroke="#9fb5c5" stroke-width=".8" stroke-linejoin="round"' if tone == 'white' else ''
    return (f'<g class="{cls}" style="{style}">' + f([(x - s, y), (x, y + k), (x, y + k - h), (x - s, y - h)], l) + f([(x + s, y), (x, y + k), (x, y + k - h), (x + s, y - h)], r)
            + f([(x - s, y - h), (x, y - k - h), (x + s, y - h), (x, y + k - h)], t) + '</g>')

def plate(x, y, w, c, d=9):
    h = w / 2
    return (f'<path d="M{x-w} {y}L{x} {y+h}V{y+h+d}L{x-w} {y+d}Z" fill="{c["left"]}"/><path d="M{x+w} {y}L{x} {y+h}V{y+h+d}L{x+w} {y+d}Z" fill="{c["right"]}"/>'
            f'<path d="M{x-w} {y}L{x} {y-h}L{x+w} {y}L{x} {y+h}Z" fill="{c["top"]}" stroke="{c["line"]}"/>')

def flow(d, c, n=1, wide=2.2):
    return (f'<path class="f" d="{d}" fill="none" stroke="{c["wire"]}" stroke-width="{wide}" stroke-dasharray="7 5"/>'
            + ''.join(f'<path class="p" style="animation-delay:-{i*3.2/n:.1f}s" pathLength="100" d="{d}" fill="none" stroke="{c["dot"]}" stroke-width="{wide*1.9:.1f}" stroke-linecap="round" stroke-dasharray="3 97"/>' for i in range(n)))

def ripple(x, y, w, color=GOOD):
    return ''.join(f'<ellipse class="r" style="animation-delay:{i*1.5}s" cx="{x}" cy="{y}" rx="{w}" ry="{w/2}" fill="none" stroke="{color}" stroke-width="2"/>' for i in range(2))

YES = 'M-5 0l3.5 3.5L5 -4'
def badge(x, y, c, color=GOOD, d=YES):
    return f'<circle cx="{x}" cy="{y}" r="13" fill="{c["top"]}" stroke="{color}" stroke-width="2"/><path d="{d}" transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'

def ghost(x, y, s, h, c):
    """虚线方框"""
    return f'<path d="M{x-s} {y}V{y-h}L{x} {y-h-s/2}L{x+s} {y-h}V{y}L{x} {y+s/2}ZM{x-s} {y-h}L{x} {y-h+s/2}L{x+s} {y-h}M{x} {y-h+s/2}V{y+s/2}" fill="none" stroke="{c["wire"]}" stroke-width="1.5" stroke-dasharray="4 3"/>'

GRAY = {k: tuple('#' + ('%02x' % round(64 + .5 * (int(v[1:3], 16) * .3 + int(v[3:5], 16) * .59 + int(v[5:], 16) * .11))) * 3 for v in t) for k, t in TONE.items()}

def island():
    """小岛的方块：{(x, y, z): 颜色}，x 向右下、y 向左下、z 向上"""
    v = {}
    for x in range(9):
        for y in range(9):
            if (x, y) in ((0, 0), (8, 8), (0, 8), (8, 0)): continue
            wet = x >= 6 and y >= 4
            v[x, y, 0] = 'water' if wet else 'sand' if x >= 5 and y >= 3 else 'green'
            v[x, y, -1] = 'soil'
            for k, zs in ((1, (-2, -3)), (2, (-4,)), (3, (-5,))):
                if k <= x <= 8 - k and k <= y <= 8 - k:
                    for z in zs: v[x, y, z] = 'stone'
    for z in (1, 2, 3):
        for x in range(1, 5):
            for y in range(1, 5): v[x, y, z] = 'wood'
    v[4, 2, 2] = v[4, 3, 2] = v[2, 4, 2] = 'lamp'; v[3, 4, 1] = v[3, 4, 2] = 'stone'
    for i in range(2):
        for x in range(1 + i, 5 - i):
            for y in range(1, 5): v[x, y, 4 + i] = 'brick'
    for z in (1, 2): v[1, 7, z] = 'wood'
    for x in range(0, 3):
        for y in range(6, 9):
            for z in (3, 4):
                if z == 3 or (x, y) != (0, 8): v[x, y, z] = 'leaf'
    v[1, 7, 5] = 'leaf'
    for p in ((6, 2), (5, 7)): v[p[0], p[1], 1] = 'wood'; v[p[0], p[1], 2] = 'lamp'
    return v

def voxels(v, X, Y, s, tones):
    o = []
    for (x, y, z), t in sorted(v.items(), key=lambda i: (i[0][0] + i[0][1], i[0][2])):
        if (x + 1, y, z) in v and (x, y + 1, z) in v and (x, y, z + 1) in v: continue
        o.append(cube(round(X + (x - y) * s, 1), round(Y + (x + y) * s / 2 - z * s * 1.1, 1), s, tones[t], s * 1.1).replace(' class="" style=""', ''))
    return ''.join(o)

def hero_art(c):
    v, X, Y, s = island(), 890, 170, 22
    mid = 890
    lit, gray = voxels(v, X, Y, s, TONE), voxels(v, X, Y, s, GRAY)
    sun = ''.join(f'<path d="M1200 -20L{x} 480H{x+70}Z" fill="#ffd79a" opacity=".06"/>' for x in (720, 860, 1010, 1130))
    return (f'<rect width="1200" height="480" fill="url(#g)"/>{sun}<clipPath id="k"><rect class="w" x="{mid}" y="-10" width="700" height="500"/></clipPath>'
            f'<g class="u">{gray}<g clip-path="url(#k)">{lit}</g></g><g class="w"><path d="M{mid} 0V480" stroke="#ffcf96" stroke-width="2.5"/><path d="M{mid} 0V480" stroke="#ff9d42" stroke-width="12" stroke-opacity=".22"/>'
            f'<circle cx="{mid}" cy="452" r="15" fill="#ffab5c"/><path d="M{mid-3} 446l-6 6 6 6M{mid+3} 446l6 6-6 6" fill="none" stroke="#2b1300" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>')

def hut(x, y, s, tones=TONE):
    return cube(x, y, s, tones['wood'], s) + cube(x, y - s, s * 1.25, tones['brick'], s * .4) + cube(x, y - s * 1.4, s * .75, tones['brick'], s * .4)

def cloud(x, y, c):
    return ''.join(cube(x + a, y + b, 15, 'white', 12) for a, b in ((-15, -7), (15, -7), (0, 0), (30, 0)))

def draw(name, c):
    X, Y = 200, 98
    if name == 'pack':
        ring = [(-62, 0, 'sky'), (0, -31, 'gold'), (62, 0, 'water'), (0, 31, 'leaf')]
        o = [flow(f'M{X+a} {Y+b}L{X} {Y}', c, 1, 1.8) for a, b, t in ring] + [cube(X + a, Y + b, 13, t, 14, 'l', f'animation-delay:{i*.5-3:.1f}s') for i, (a, b, t) in enumerate(ring[:3])]
        return ''.join(o) + cube(X, Y, 22, 'orange', 26, 'u') + cube(X, Y + 31, 13, 'leaf', 14)
    if name == 'time':
        return (f'<path d="M{X-96} 92A96 74 0 0 1 {X+96} 92" fill="none" stroke="{c["wire"]}" stroke-width="2" stroke-dasharray="4 5"/>' + hut(X, Y + 10, 24)
                + f'<g class="u"><circle cx="{X+64}" cy="34" r="15" fill="#ffc24d"/><circle cx="{X+64}" cy="34" r="22" fill="#ffc24d" opacity=".25"/></g>' + icon('moon', X - 90, 22, 34, c['acc'], 2))
    if name == 'weather':
        rain = ''.join(f'<path class="q" style="animation-delay:-{(i*37%11)/10:.1f}s" d="M{X-62+i*15} {62+(i%3)*9}v12" stroke="#62b5ee" stroke-width="2.6" stroke-linecap="round"/>' for i in range(6))
        return cube(X - 44, Y + 4, 19, 'leaf', 20) + cube(X + 8, Y + 22, 15, 'stone', 14) + f'<g class="u">{cloud(X-40, 42, c)}</g>' + rain + f'<g class="g">{icon("sun", 268, 14, 46, c["acc"], 2)}</g>'
    if name == 'blocks':
        t = ['green', 'stone', 'wood', 'brick', 'gold', 'leaf', 'sand', 'water', 'white']
        return ''.join(cube(X + (i % 3 - i // 3) * 31, Y + (i % 3 + i // 3 - 2) * 15.5, 21, k, 22, 'l' if i in (1, 4, 6) else '', f'animation-delay:{i*.4-3:.1f}s' if i in (1, 4, 6) else '') for i, k in enumerate(t))
    if name == 'glow':
        o = []
        for i in range(5):
            x, y = X - 64 + i * 32, Y - 32 + i * 16
            o += [f'<ellipse class="g" cx="{x}" cy="{y}" rx="{10+i*9}" ry="{5+i*4.5}" fill="#ffc24d" opacity="{.15+i*.1:.2f}"/>', cube(x, y, 13, c['off'] if i == 0 else 'wood' if i == 1 else ['orange', 'gold', 'lamp'][i - 2], 20)]
        return ''.join(o) + text(282, 42, '15', 24, c['acc'], 800, 'middle')
    return (f'<path d="M{X-76} {Y-12}l128 64" stroke="{c["line"]}" stroke-width="12" stroke-linecap="round"/>' + ''.join(f'<path d="M{X-60+i*48} {Y-12+i*24}l8 4-8 4-8-4z" fill="{c["acc"]}" stroke="{c["acc"]}" stroke-width="3" stroke-linejoin="round"/>' for i in range(3))
            + f'<g class="s"><path d="M{X-12} {Y+20}v-44" stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round"/></g>' + hut(X + 40, Y - 14, 17) + icon('sun', 84, 16, 32, c['acc'], 2) + icon('moon', 290, 18, 30, c['acc'], 2))

def small(kind, i, c):
    X, Y = 132, 76
    if kind == 'steps':
        if i == 0: return ghost(X, Y, 25, 32, c) + cube(X, Y, 25, 'orange', 32, 'd')
        if i == 1: return cube(X - 26, Y - 2, 17, 'sky', 22) + cube(X + 26, Y - 2, 17, 'leaf', 22) + cube(X, Y + 10, 17, 'orange', 26, 'u')
        return hut(X, Y + 8, 19) + f'<g class="g">{icon("sun", 166, 8, 36, c["acc"], 2)}</g>'
    if kind == 'pack':
        if i == 0: return cube(X, Y, 23, 'orange', 22) + f'<g class="u">{icon("sliders", 166, 8, 36, c["acc"], 2)}</g>'
        if i == 1: return ''.join(cube(X - 36 + k * 24, Y - 18 + k * 12, 11, c['off'], 14 + k * 9) + cube(X - 36 + k * 24, Y - 18 + k * 12, 11, 'gold' if k == 3 else 'sky', 14 + k * 9, 'l', f'animation-delay:{k*.6-3:.1f}s') for k in range(4))
        return cube(X - 8, Y, 22, 'white', 26) + icon('report', 160, 10, 36, c['acc'], 1.9) + badge(206, 52, c)
    if i == 0: return cube(X, Y, 25, c['off'], 30) + cube(X, Y, 25, 'brick', 30, 'l', 'animation-delay:-3s')
    if i == 1: return f'<ellipse class="g" cx="{X}" cy="{Y}" rx="62" ry="31" fill="#ffc24d" opacity=".5"/>' + cube(X, Y, 22, 'lamp', 28) + text(190, 34, '15', 22, c['acc'], 800, 'middle')
    return cube(X - 36, Y - 4, 16, 'water', 12) + cube(X + 2, Y + 14, 16, 'white', 24) + cube(X + 34, Y - 6, 15, 'lamp', 22) + badge(196, 26, c)

def frame(lang, W, H, body, label, r):
    return svg(lang, W, H, f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="{r}"/></clipPath>{DEFS}</defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#b)"/>{body}</g>'
               f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{r-.5}" fill="none" stroke="{THEME["dark"]["line"]}"/>', label)

def hero(lang):
    t, c, k = T[lang], THEME['dark'], T[lang]['size']
    o = [hero_art(c), text(72, 118, t['name'], 42, '#fff', 750), text(72, 156, t['sub'], 19, c['soft']), text(72, 252, t['slogan'][0], k, '#fff', 750),
         text(72, 252 + round(k * 1.36), t['slogan'][1], k, c['acc'], 750), text(72, 424, t['foot'], 16, c['soft'])]
    return frame(lang, 1200, 480, ''.join(o), f'{t["name"]}: {t["slogan"][0]} {t["slogan"][1]}', 20)

def scene(lang, i, theme):
    c, (t, a, b) = THEME[theme], T[lang]['cards'][i]
    return svg(lang, 400, 262, plate(200, 98, 122, c) + draw(SCENES[i], c) + text(200, 200, t, 18, c['ink'], 700, 'middle') + text(200, 224, a, 14, c['soft'], anchor='middle') + text(200, 244, b, 14, c['soft'], anchor='middle'), f'{t}: {a} {b}')

def card(lang, kind, i, theme):
    c, (t, a, b) = THEME[theme], T[lang][kind][i]
    o = [flow('M132 76H268', c) if i < 2 else '', flow('M-4 76H132', c) if i else ''] if kind == 'steps' else []
    o += [plate(132, 76, 74, c, 7), small(kind, i, c)]
    name = f'<tspan fill="{c["acc"]}">{i+1}</tspan>  {escape(t)}' if kind == 'steps' else escape(t)
    return svg(lang, 264, 200, ''.join(o) + f'<text x="132" y="148" font-size="17" font-weight="700" text-anchor="middle" fill="{c["ink"]}">{name}</text>'
               + text(132, 171, a, 13.5, c['soft'], anchor='middle') + text(132, 190, b, 13.5, c['soft'], anchor='middle'), f'{t}: {a} {b}')

def button(lang, i, theme):
    s, main, c = T[lang]['btn'][i], i == 0, THEME[theme]
    x = 100 - (28 + sum(15.5 if ord(k) > 0x2e7f else 8.6 for k in s)) / 2
    return svg(lang, 200, 48, f'<rect x="1" y="1" width="198" height="46" rx="23" fill="{MAIN if main else "none"}" stroke="{MAIN if main else c["wire"]}" stroke-width="1.5"/>'
               + icon(BTN[i], round(x), 14, 20, ON_MAIN if main else c['acc']) + text(round(x) + 28, 29.5, s, 15.5, ON_MAIN if main else c['ink'], 650), s)

def nav(lang, i, theme):
    s, c = T[lang]['nav'][i], THEME[theme]
    return svg(lang, 130, 64, icon(NAV[i], 53, 6, 24, c['acc']) + text(65, 52, s, 13, c['ink'], 600, 'middle'), s)

def arch(lang):
    """一进、一分三、再汇合的流程图"""
    a, c = T[lang]['arch'], THEME['dark']
    L, D, F, O, mid, o = (98, 234), (296, 234), (732, 234), (900, 234), [(514, 84), (514, 234), (514, 384)], []
    o.append(flow(f'M{L[0]} 234H{D[0]}', c))
    for x, y in mid: o += [flow(f'M{D[0]} 234H396V{y}H{x}' if y != 234 else f'M{D[0]} 234H{x}', c), flow(f'M{x} {y}H636V234H{F[0]}' if y != 234 else f'M{x} 234H{F[0]}', c)]
    o.append(flow(f'M{F[0]} 234H{O[0]}', c))
    def node(p, name, sub, tone, s=24, h=30):
        x, y = p
        return plate(x, y, 50, c, 6) + cube(x, y, s, tone, h) + text(x, y + 57, name, 16, c['ink'], 700, 'middle') + (text(x, y + 76, sub, 13, c['soft'], anchor='middle') if sub else '')
    o += [node(L, a[0], a[1], 'white', 20, 20), node(D, a[2], a[3], ARCH[0])] + [node(mid[i], a[4 + i * 2], a[5 + i * 2], ARCH[1 + i], 22, 24) for i in range(3)] + [node(F, a[10], a[11], ARCH[4], 24, 38), node(O, a[12], a[13], ARCH[5], 22, 22)]
    return frame(lang, 1000, 484, ''.join(o), ' → '.join([a[0], a[2], ' / '.join(a[4:10:2]), a[10], a[12]]), 17)

if __name__ == '__main__':
    for lang in T:
        d = HERE / lang; d.mkdir(exist_ok=True)
        for f in d.glob('*.svg'): f.unlink()
        out = {'hero': hero(lang), 'arch': arch(lang)}
        for th in THEME:
            out |= {f'scene-{n}-{th}': scene(lang, i, th) for i, n in enumerate(SCENES)}
            out |= {f'{k}-{i+1}-{th}': card(lang, k, i, th) for k in GROUPS for i in range(3)}
            out |= {f'btn-{n}-{th}': button(lang, i, th) for i, n in enumerate(BTN)}
            out |= {f'nav-{n}-{th}': nav(lang, i, th) for i, n in enumerate(NAV)}
        for n, s in out.items(): (d / f'{n}.svg').write_text(s, encoding='utf-8', newline='\n')
        print(lang, len(out))
