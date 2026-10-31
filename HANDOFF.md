# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層重整（10-31 雲端 session）：每個主題只留一個主版本，主題表在 `knowledge/agent-execution-strategy.md`〈主題主版本表〉。core-rules、Vault AGENTS.md、本 repo AGENTS.md 去重；arry-assistant 0.3.0 拆出 `references/`；startup-sync 改成固定必讀清單；shutdown-sync 新增 `check_context_budget.py` 把關預算、HANDOFF 形狀與跨檔重複；project-init-sync 不再複製全域規則與策略檔。10-31 下午在 Mac 補完（傍晚另完成 16 個專案的 AGENTS／HANDOFF／駕駛艙三層去重：駕駛艙固定資訊改指 AGENTS、狀態改指 HANDOFF，原文移到各自的封存筆記；開工必讀文件 39,035 → 約 18,900 token；全新 Agent 開工驗收通過）：`cross-device-sync`、`project-init-sync` master 已還原，LazyPack 與 knowledge 公開內嵌、懶人包與助手鏡像、駕駛艙去重都已完成，`check_context_budget.py` 0 警告。
- 資安（10-31）：全部 370 個 commit、knowledge、記憶、備份、Obsidian、本機與 GitHub 設定已複核，唯一發現（課程字樣）已由 Arry force push 清除，計數 0。報告在 `100_Todo/archive/security-audit/`（不進 Git）。
- 全域 skills 102 個、Codex 可見 97 項；LazyPack 59 項，0 version pin。Engineering Methods 27 個，個人專用 upstream-refresh 不進 LazyPack。
- 機密掃描器第十二輪（10-31）：回歸 396／396；16 個 repo 的 hook 共用掃描器，新 clone 須各跑 install，禁止略過 hook。10-31 另完成 `agent-weekly-review` 0.3.0（自動記憶外漏檢查）、`setup-engineering-methods` 文件補強、Codex 殼規則段落（在 `cross-device-sync/references/agent-guardrails.md`）。
- Firestore：`codex-4e80b` 已部署 deny-all 規則；本 repo `firebase use codex-4e80b`，全域 `/` 對應已移除。Jack 感恩餐會網站用另一個專案 `live-wordcloud-89273`（`trivial_matters_of_work` 整體指向 codex-4e80b，網站資料夾另有自己的對應），其 `app.js` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 聲音與影片：唱詞歌路由在 `media-asset-kit` 0.2.0；本機已移除 BreezyVoice／VoxCPM2，克隆只剩 Breeze Blue 雲端；真實 NVIDIA／ComfyUI H3 仍待設備。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新維持原設定。同步健康：chezmoi 與 Python bridge 正常；啟用 MCP 13 個（超過建議 10 個）。

## Next action

- 資料層重整只剩一個小尾巴（sensebar AGENTS 略超預算）：`100_Todo/backlog.md`〈資料層重整後續〉。
- 待 Arry 決定：自動記憶 5 則要不要併回共享層，見 `100_Todo/backlog.md`〈自動記憶外漏〉。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與低度項目：`100_Todo/backlog.md`〈上游比對提案〉〈機密掃描器低度項目〉〈其他選做〉。

## Blockers

Colab 測試等每月免費單元；Firebase 操作前仍先核對目標專案。

## Last verified

2026-10-31 16:4x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；16 份駕駛艙去重（開工摘要輸出 learn_from_meetings 9.4KB → 2.1KB、本專案 6.4KB → 3.1KB，其餘 0.7–4KB），5 份 HANDOFF 精簡、3 個 repo 新增 `100_Todo/backlog.md`；16 個專案 `check_context_budget.py --vault` 只剩 sensebar AGENTS 3067／3000；備份 `project-handoff-cockpit-dedupe-20261031-163338`。

2026-10-31 16:0x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；14 個專案 AGENTS 去重並逐一 `check_context_budget.py`（13 個 0 警告、sensebar 3067／3000），13 個 repo 推送、winnies 本機提交；開工重測與全新 Agent 唯讀開工驗收通過。

2026-10-31 15:5x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local，於分支 `claude/optimistic-cray-oevot7` 完成後合併回 main；補完資料層重整：master 還原、skills 內嵌 52 identical、knowledge 12 identical（更新 3 條去識別化規則）、0 version pin、懶人包與助手鏡像 `diff -qr` 一致、`check_context_budget.py` 0 警告；掃描器回歸 396／396。
