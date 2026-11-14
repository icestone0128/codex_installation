# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉），`check_context_budget.py` 只把關 HANDOFF 形狀與跨檔重複（11-01 拿掉所有檔案大小預算）；16 個專案三層去重已完成。Claude 自動記憶已關閉（`autoMemoryEnabled: false`），5 則已分流回共享層與 readmoo 專案。
- 三 Agent 契約：`core-rules.md` 定案三 Agent 終端機互調規格（`codex exec`、`claude -p`、`agy -p`）。本機已安裝 `antigravity-cli`（11-08 每週更新後為 1.5.3），實測指令通訊正常，納入每週更新排程。
- 資安（10-31）：全部 commit 與資料層複核完成，報告在 `100_Todo/archive/security-audit/`（不進 Git）；機密掃描器第十三輪（11-01）補三段點號密碼、10–19 字元亂碼 key、純字母 key，1 MB 分隔符長行 15 秒→0.7 秒；回歸 411／411，16 個 repo 實檔新舊比對 0 增 0 減，共用 hook。
- 全域 skills 103 個、Codex 可見 98 項；LazyPack 60 項，0 version pin。
- LazyPack 去識別化（11-12，commit 3ff409c）：`Arry` 從 167 處降到 33 處，只剩 Item 09 的範例名稱「Arry 助手」；skill 主版本改成中性說法，視覺筆記的個人風格（簽名、作品集）移到私有的 `knowledge/visual-note-style-profile.yaml`，skill 會優先讀它。
- 聲音路由（11-01 定案）：三條路線與引擎順序只寫在 `knowledge/聲音生成路由.md`。`voice-reply` 0.4.6：性別必填、克隆輸出不印私人 voice ID、機密克隆只跑標記本機的 runner、走到 ElevenLabs 先 exit 3 問 Arry；11-13 加 `--breeze-speaker-boost`；11-14 加〈Misread Words〉念錯字的讀音換字（只改送給引擎的文字、字幕留原字、依引擎記進 `knowledge/讀音換字表.md`），短劇與影片處理都指向它。
- AI 影片新手課第 1–3 集（11-14，commit 3f94c68、a371799）：原專案團隊公開教學影片的經驗已改寫整合，`local-ai-short-film` 0.15.1（首幀關卡風格檢查、〈角色、空間與聲音的補充〉、範本混音設定）、`media-asset-kit` 0.5.1（提示音時間、雲端 H3 估價乘 2）；三項和現行規則衝突的沒改，第 4–5 集尚未上架。
- 影片（11-13，commit dfb9861）：`video-creation-automation` gotchas 補旁白混音規則；`hyperframes snapshot` 有 `GEMINI_API_KEY` 時預設把畫面上傳給 Gemini，私密素材加 `--describe false`。
- 本機引擎開關：`~/.codex/voice-reply/engines.json` 關閉 Ming、BreezyVoice、VoxCPM2，這台旁白從 Breeze Blue 起跑；ElevenLabs 女 Anna Su、男 Juin 都是聲音庫聲音，免費方案 API 叫不到（402），網頁可用（11-01 Claude in Chrome 實測，扣免費額度）。
- 去人聲對白底軌（`media-asset-kit` 0.5.0 起，11-13）：`scripts/vocal_bed.py` 預設高品質分離、整段共用一條伴奏、要留的人聲依時間窗疊回並補償廣播式壓低；說明在 `references/dialogue-bed.md`。
- 唱詞歌（`media-asset-kit`）：先要有付費 Suno（免費方案等於沒有，11-01 定案）；有 Kie.ai key 走 `kie_suno.py`（11-06 起可 `replace` 局部重唱），沒有 key 才代操作網頁；沒有付費 Suno 依營利選 YuE2／ACE-Step。尚無 Kie key。YuE2 在 Windows 標準 runtime 要另外下載約 3.96 GB，先問（11-11）。
- 短劇（`local-ai-short-film` 0.15.1、`rap-battle` 0.2.2）：DJ 重念工具第九版（`rap-battle` 的 `scripts/dj_redo.py`）11-13 納入正式版，Arry 決定修到這版為止，剩 2 個低級為選做；草稿與驗收在 `100_Todo/drafts/dj-align-refresh/v9/`。換角色／換頭只限 Windows＋NVIDIA 本機 runtime；Colab 開機前估算、手寫 spec、`vc_swap.py` 換字、Gemini Omni 修壞鏡、同帳號第二台 Colab 都已納入；片資料夾有 `battle.json` 時走 `rap-battle`（Item 60）。
- 清理（11-12、11-13、11-14）：11-14 收工後把這次工作自己的 26 項備份移到垃圾桶、刪掉自己的暫存；`backups/` 剩其他工作階段今天的 31 項，7 天後自動清。三次清單都在 `100_Todo/archive/cleanup/`（不進 Git，要從垃圾桶還原時查這裡）。垃圾桶還沒清空（約 2 GiB 加這次 26 項），要永久刪由 Arry 自己清。
- Colab：11-14 `colab check` 仍是 0.00 單元（10-24 也是 0），免費單元可能沒推送到帳號；本機 Colab CLI 0.7.5，有 0.8.0 可更新（每週更新會處理）。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新（11-08 跑完 0 失敗）。chezmoi 與 Python bridge 正常；MCP 設定 12 個（含需要登入、沒在用的 claude.ai Microsoft 365；門檻 12 個以內）。

## Next action

- 聲音路由後續：ElevenLabs `api-default` 要不要拿掉（Default 聲音 12-31 停用，Agent 建議拿掉，等 Arry 決定）、Kie key 實測、GPU runner 實測（含繁轉簡確認）：`100_Todo/backlog.md`〈聲音路由後續〉。
- Colab：請 Arry 到 one.google.com〈福利〉確認有沒有 Colab；之後才做 Colab 測試短片與審核橋接假資料測試：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- AI 影片新手課：第 4–5 集上架後整合，以及第 1–3 集三項待決定規則：`100_Todo/backlog.md`〈AI 影片新手課：後續集數與待決定規則〉。
- 上游比對提案與低度項目：`100_Todo/backlog.md`〈上游比對提案（10-31）〉〈kie_suno.py 低度後續（11-06）〉〈其他選做〉。
- 11-09 上游提案的實跑驗證與剩下的 2 個低級（DJ 重念第九版為止）：`100_Todo/backlog.md`〈上游比對提案（11-09）〉。
- 11-12 清理刻意保留、要逐案判斷的三類中繼資料（Readmoo `archive_validation` 約 623 MiB、Readmoo `runs`、工作筆記 runtime）：`100_Todo/archive/cleanup/20261112-全專案清理/清理清單.md`〈暫時保留〉。
- 每週復盤（vault 重整 → 協作週報）11-01、11-08 都還沒跑；建議 11-15 週日一次跑完、涵蓋 11-01 起，Arry 還沒回覆。

## Blockers

Colab 免費單元一直是 0（等 Arry 確認 Google One 福利）；Firebase 操作前仍先核對目標專案。

## Last verified

- 2026-11-14 19:38，Claude Code（claude-opus-5-5），device=Arrys-MacBook-Air；整合 AI 影片新手課第 1–3 集與 voice-reply 讀音換字（commit 3f94c68、a371799，全新 Agent 驗收通過）；LazyPack 53 identical／0 to change、knowledge 內嵌 12 identical、0 version pin，懶人包與 Arry 助手鏡像 `diff -qr` 一致；skills 103／Codex 98、0 截斷；chezmoi 開工時 Already up to date。
