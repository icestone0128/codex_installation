# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉），`check_context_budget.py` 把關預算、HANDOFF 形狀與跨檔重複；16 個專案三層去重已完成。Claude 自動記憶已關閉（`autoMemoryEnabled: false`），5 則已分流回共享層與 readmoo 專案。
- 資安（10-31）：全部 commit 與資料層複核完成，報告在 `100_Todo/archive/security-audit/`（不進 Git）；機密掃描器回歸 396／396，16 個 repo 共用 hook。
- 全域 skills 102 個、Codex 可見 97 項；LazyPack 59 項，0 version pin。
- 聲音路由（11-01 定案）：`knowledge/聲音生成路由.md` 只放一般回覆（Edge → Apple → say）、旁白與角色台詞（Ming → BreezyVoice → Breeze Blue → ElevenLabs → Edge → Apple）、克隆（Ming → BreezyVoice → Breeze Blue → VoxCPM2）三條；點名才用只有 Fish Drama 3、Fish／ElevenLabs 克隆。`voice-reply` 0.4.0 用 `--use narration` 切換，短劇 `film_voice_reply.py` 同一條流程；上游指定的工具寫在各 skill。
- 本機引擎開關：`~/.codex/voice-reply/engines.json` 關閉 Ming、BreezyVoice、VoxCPM2，這台旁白從 Breeze Blue 起跑；ElevenLabs 男聲未選，免費方案叫不到 Anna Su。
- 唱詞歌：有 Suno 時有 Kie.ai key 走 `media-asset-kit/scripts/kie_suno.py`（0.3.0），沒有 key 由 Agent 代操作 Suno 網頁；沒有 Suno 依營利選 YuE2／ACE-Step。尚無 Kie key。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新。chezmoi 與 Python bridge 正常；MCP 連線 11 個（超過建議 10 個）。

## Next action

- 聲音路由大改後另開新對話獨立驗收，以及兩個擱置項（Kie key 實測、ElevenLabs 男聲試聽）：`100_Todo/backlog.md`〈聲音路由後續〉。
- 資料層重整只剩一個小尾巴（sensebar AGENTS 略超預算）：`100_Todo/backlog.md`〈資料層重整後續〉。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與低度項目（shanshiba 新 commit `2b7704b` 待週一排程比對）：`100_Todo/backlog.md`〈上游比對提案〉〈機密掃描器低度項目〉〈其他選做〉。

## Blockers

Colab 測試等每月免費單元；Firebase 操作前仍先核對目標專案。

## Last verified

2026-11-01 08:0x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；收工：聲音路由三條重整、voice-reply 測試 24／24、local-ai-short-film 11／11；skills 內嵌 52 identical、knowledge 12 identical、0 version pin；Kie.ai 與 GPU runner 未實測。

2026-10-31 16:5x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；收工：16 個 repo 乾淨並與 GitHub 同步，GitHub 上只剩各 repo 的 main（刪 6 個分支，其中 2 個先合併）；skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致；chezmoi clean、MCP 一致；Codex skill 清單 0 變更；`check_context_budget.py` 0 警告。

2026-10-31 16:4x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；16 份駕駛艙去重（開工摘要輸出 learn_from_meetings 9.4KB → 2.1KB、本專案 6.4KB → 3.1KB，其餘 0.7–4KB），5 份 HANDOFF 精簡、3 個 repo 新增 `100_Todo/backlog.md`；16 個專案 `check_context_budget.py --vault` 只剩 sensebar AGENTS 3067／3000。
