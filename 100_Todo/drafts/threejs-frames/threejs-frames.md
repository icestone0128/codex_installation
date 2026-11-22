# 3D 格：在 A 模式裡用 three.js（2026-11-23 起）

通用的 HyperFrames × three.js 契約（照 `hf-seek` 畫、不用 `requestAnimationFrame`、資源先載好）以共用 `three` skill 為準，本檔只補 A 模式實際會踩的接法。**載入方式以本檔為準**：A 模式用本機的傳統 script 版 `three.min.js`，不用 `three` skill 示範的 CDN ES module 寫法。範本：`assets/explainer/three_scene.example.html`（一顆傾斜的星球、一根粗地軸、一個跟著物體走的標籤，鏡頭往前推近）。來源與授權見 [third-party-licenses.md](third-party-licenses.md)。

## 什麼時候排成 3D 格

內容本身是空間關係、2D 線稿只能畫投影時才用；2D 講得清楚就留在 2D。不用另外問使用者，但在 `BRIEF.md`「自行決定」寫一句理由。

| 內容 | 為什麼要 3D |
| :-- | :-- |
| 地形、等高線、剖面 | 要教的就是「平面圖 ↔ 立體」怎麼互換 |
| 分子、晶格、DNA | 結構在空間裡，平面只剩投影 |
| 公轉、自轉、月相、四季 | 角度與相對位置要轉著看才懂 |
| 立體圖形的展開、截面、旋轉體 | 靠連續變形把平面和立體連起來 |
| 拋體、單擺、場線 | 先把整段軌跡算好，再依時間查表 |

在 `shots.json` 該格的 `note` 寫 `3D`，派工時這一格的 worker 才知道要讀本檔與 `three` skill。

## 接法（每條都有人踩過）

1. **腳本放在這一格自己的 `<template>` 裡**：`<script src="assets/lib/three.min.js">` 寫在 `index.html` 的 `<head>` 會讓 lint 報 `missing_three_script`。用傳統 script 版（全域 `THREE`）：r149 是最後一個沒有棄用警告的版本；r150–r160 仍附 `build/three.min.js` 但會在 console 警告；r161 起只剩 ES module（2026-11-23 以 jsDelivr 檔案清單查證）。取得方式：在暫存資料夾跑 `npm pack` 下載 three 套件的 r149（npm 版號 0.149.0），解開後把 `package/build/three.min.js` 複製到專案的 `assets/lib/`，不要每次渲染去 CDN 抓。這是本 skill 刻意保留的相容上限（理由：較新版本沒有傳統 script 版，或會在 console 印棄用警告），不是一般的版本釘選；抓「最新版」會拿到只有 ES module 的套件，載不起來。
2. **`hf-seek` 帶的是整支片的時間**：一格如果從第 2 秒開始，全片 2.5 秒時收到的是 2.5，不是 0.5。沒減掉的話，3D 動畫會從半途開始播。起點從 `index.html` 裡同一個 composition id、帶 `data-start` 屬性的宿主節點讀出來（範本裡的 `host` 變數），`renderAt` 第一行就減掉。只有整支片只有一格、從 0 開始時才看不出這個錯。
3. **每個可見狀態都只由這一格的時間算出來**：鏡頭、位置、透明度、顏色全在 `renderAt(t)` 裡重算。渲染時每一幀會亂序分給不同 worker，任何累加狀態都會錯。物理或粒子在載入時先算成陣列，亂數固定 seed。
4. **renderer 開 `preserveDrawingBuffer: true`、`alpha: true`、透明清除色**，底色交給頁面，三色主題才換得到。
5. **註冊兩件事**：`window.__hf.buildReady["<id>"]` 放一個「字型與幾何都準備好」的 promise；照常放一條長度等於這一格的 GSAP 時間軸到 `window.__timelines["<id>"]`。
6. **顏色一律寫 `"#rrggbb"` 字串**（`new THREE.Color("#3E7CC9")`），取自 `frame.md` 的來源色票。`theme.py` 是在檔案裡換色碼字串，`0x3E7CC9` 這種數字它看不到，換主題後 3D 會留在舊色。
7. **要看得見的線用細圓柱**：WebGL 的線寬固定 1 px，1080p 上幾乎消失。段數多（等高線、軌跡）時用 `InstancedMesh`，每段一根圓柱，長度略放大一點蓋住接縫；上游一支片約 2,500 段，每幀重算矩陣仍順。
8. **標籤做成 HTML，不畫進 3D**：每幀把錨點 `project(camera)` 換成螢幕座標再設 `left`／`top`；投影後 `z ≥ 1`（跑到鏡頭後面）就隱藏。字級用 px（cqw 要有 container 祖先才準），不小於 32 px，避開字幕區。標籤用 `accent-*` class，`theme.py` 才會套強調色。
9. **貼著曲面畫的線會陷進表面**：把曲面材質的 `polygonOffset` 打開（兩個參數都設 3 左右），再讓線離表面高出一點點。
10. **立體與平面互換**：幾何的 y 存真實數值（例如公尺），畫的時候改 `mesh.scale.y`（1 → 0）。法線會跟著縮放修正，壓平時光線變均勻，看起來就是一張地圖。高度有誇大，畫面上要寫「示意・高度放大 N 倍」。
11. **燈光與材質**：一盞偏暖的主光（左上）、一盞偏冷的輪廓光（後方）、一盞半球光；材質用 `MeshLambertMaterial`，沒有 GPU 時比 Standard 快很多。
12. **擠在一起的數字標籤**：放在線距最寬的那一側，上下錯開；重點標籤出現時先把其他標籤收掉，否則 `hyperframes check` 報文字重疊。

## 鏡頭

- 每個鏡位寫成一組參數（俯角、方位角、距離、注視點、畫面偏移），轉場在兩組參數之間做緩動內插，時間點跟旁白的子句對齊（約 1.2–2.4 秒），停留時的漂移不超過約 4°。品味規則見 [motion-design.md](motion-design.md)〈3D 格〉。
- 正上方俯視（地圖）用 89° 多一點的俯角，剛好 90° 時 `lookAt` 會不穩。
- 旁邊要放字卡時，用 `camera.setViewOffset(W, H, 偏移, 0, W, H)` 把畫面推到一側，不要移動物體。

## 審查與渲染

- 3D 格的審查重點在 [review-loop.md](review-loop.md)〈3D 格〉：每一次鏡頭轉換都要截中間和結尾，不只截落定的畫面。
- 沒有獨立顯示卡也渲染得出來：Chrome 會改用軟體算 WebGL。時間估算見 [hardware.md](hardware.md)〈3D 格〉。
