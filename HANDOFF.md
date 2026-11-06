# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉），`check_context_budget.py` 只把關 HANDOFF 形狀與跨檔重複（11-01 拿掉所有檔案大小預算）；16 個專案三層去重已完成。Claude 自動記憶已關閉（`autoMemoryEnabled: false`），5 則已分流回共享層與 readmoo 專案。
- 三 Agent 契約：`core-rules.md` 定案三 Agent 終端機互調規格（`codex exec`、`claude -p`、`agy -p`）。本機已安裝 `antigravity-cli`（`agy` 1.4.12），實測指令通訊正常，納入每週更新排程。
- 資安（10-31）：全部 commit 與資料層複核完成，報告在 `100_Todo/archive/security-audit/`（不進 Git）；機密掃描器第十三輪（11-01）補三段點號密碼、10–19 字元亂碼 key、純字母 key，1 MB 分隔符長行 15 秒→0.7 秒；回歸 411／411，16 個 repo 實檔新舊比對 0 增 0 減，共用 hook。
- 全域 skills 102 個、Codex 可見 97 項；LazyPack 59 項，0 version pin。
- 聲音路由（11-01 定案）：三條路線與引擎順序只寫在 `knowledge/聲音生成路由.md`。`voice-reply` 0.4.4：性別必填、克隆輸出不印私人 voice ID、機密克隆只跑標記本機的 runner、走到 ElevenLabs 先 exit 3 問 Arry；短劇與 `narrate_lines.py` 同樣在 exit 3 停下。三輪獨立驗收的高、中、低項目都已修完。
- 本機引擎開關：`~/.codex/voice-reply/engines.json` 關閉 Ming、BreezyVoice、VoxCPM2，這台旁白從 Breeze Blue 起跑；ElevenLabs 女 Anna Su、男 Juin 都是聲音庫聲音，免費方案 API 叫不到（402），網頁可用（11-01 Claude in Chrome 實測，扣免費額度）。
- 唱詞歌（`media-asset-kit` 0.4.0）：先要有付費 Suno（免費方案等於沒有，11-01 定案）；有 Kie.ai key 走 `kie_suno.py`（11-06 起可 `replace` 局部重唱，點數照 `kie.ai/suno-api` 報），沒有 key 才代操作網頁；沒有付費 Suno 依營利選 YuE2／ACE-Step。尚無 Kie key。
- 短劇（`local-ai-short-film` 0.10.0）：11-06 加入換角色／換頭選用流程，只限 Windows＋NVIDIA 本機 runtime，約 390MB LoRA 下載前先問。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新。chezmoi 與 Python bridge 正常；MCP 連線 11 個（門檻 12 個以內）。

## Next action

- 聲音路由後續（Kie key 實測、要用 API Default 聲音時先試聽選定、GPU runner 實測）：`100_Todo/backlog.md`〈聲音路由後續〉。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與低度項目（11-02 的兩項提案 11-06 已整合；shanshiba 11-02 之後的變更留給下週一排程）：`100_Todo/backlog.md`〈上游比對提案（10-31）〉〈kie_suno.py 低度後續（11-06）〉〈其他選做〉。
- 每週復盤（vault 重整 → 協作週報）11-01 週日尚未跑；下次開工先問 Arry 要不要補。

## Blockers

Colab 測試等每月免費單元；Firebase 操作前仍先核對目標專案。

## Last verified

2026-11-06 19:5x CST，Claude Code（Arry 在場），device=Arrys-MacBook-Air.local；收工：整合 11-02 兩項上游提案（commit 41115bb），全新 Agent 五輪驗收（第五輪 0 中高）；LazyPack 52 identical、knowledge 12 identical、0 version pin；懶人包與助手鏡像 diff -qr 一致；chezmoi clean；Codex skill 清單不需調整。
