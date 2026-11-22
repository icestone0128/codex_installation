# 草稿：code-animation-video 的 3D 格（three.js）

> 狀態：2026-11-23 Arry 決定在 AGENTS.md 加第五類版本例外，同日修好下列問題並整合進 `code-animation-video` 0.4.7；本資料夾只是歷史草稿，主版本在全域 skill。

2026-11-23 週一上游追蹤（mathruffian 群組）的整合草稿。全新 Agent 唯讀驗收兩輪後仍有中度以上問題，依 upstream-refresh 規則從 skill 還原，改成提案，草稿留在這裡。來源：mathruffian-dot/claude-motion-explainer（MIT）2026-11-16 的 3D 格做法；範本改編自上游，保留署名。

## 第二輪驗收還沒解決的問題

1. 高：範本 CSS 用 `#FRAME_ID-canvas`、`.FRAME_ID-lab`，本 skill 的格 id 以數字開頭（例如 `03-globe`），換掉後是無效選擇器，標籤會消失。要改成 `[id="…"]`／`[class~="…"]`。
2. 中：`dispatch_context.md` 的 Overrides 第 4 條限制 worker 能讀的檔，沒有把 `threejs-frames.md`、`three` skill、範本列進去。
3. 中：`three.min.js` 要由主控方在派工前放進 `assets/lib/`，`explainer-workflow.md` 第 7 節沒有這一步。
4. 中：需要 Arry 決定。three 的傳統 script 版只到 r160（2026-11-23 以 jsDelivr 檔案清單查證：r150–r160 有檔但會印棄用警告，r161 起移除），要用就得寫死 r149 之類的相容上限；專案 AGENTS.md 的版本例外只有四類，這不在其中。選項：(a) AGENTS.md 加第五類例外；(b) 改用 ES module 寫法並重新驗證 HyperFrames lint 是否接受。

另有低級：`three` skill 與本檔衝突時（載入、色碼、材質）要寫明以本檔為準。
