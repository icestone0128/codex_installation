# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層重整（10-31 雲端 session）：每個主題只留一個主版本，主題表在 `knowledge/agent-execution-strategy.md`〈主題主版本表〉。core-rules、Vault AGENTS.md、本 repo AGENTS.md 去重；arry-assistant 0.3.0 拆出 `references/`；startup-sync 改成固定必讀清單；shutdown-sync 新增 `check_context_budget.py` 把關預算、HANDOFF 形狀與跨檔重複；project-init-sync 不再複製全域規則與策略檔。**Drive master 只完成一部分（雲端 session 中途停止）**：core-rules、MEMORY、vault AGENTS、4 份 knowledge、arry-assistant、startup-sync、shutdown-sync 已換新；`cross-device-sync/references/agent-execution-compatibility.md` 目前缺檔，`cross-device-sync/SKILL.md`、`project-init-sync/SKILL.md` 仍是舊版，新版在 repo LazyPack 16／10 的內嵌裡。
- 資安（10-31）：全部 370 個 commit、knowledge、記憶、備份、Obsidian、本機與 GitHub 設定已複核，唯一發現（課程字樣）已由 Arry force push 清除，計數 0。報告在 `100_Todo/archive/security-audit/`（不進 Git）。
- 全域 skills 102 個、Codex 可見 97 項；LazyPack 59 項，0 version pin。Engineering Methods 27 個，個人專用 upstream-refresh 不進 LazyPack。
- 機密掃描器停在第十一輪（10-30，Arry 同意收手），16 個 repo 的 hook 共用掃描器，新 clone 須各跑 install，禁止略過 hook。
- Firestore：`codex-4e80b` 已部署 deny-all 規則；本 repo `firebase use codex-4e80b`，全域 `/` 對應已移除。Jack 感恩餐會網站用另一個專案 `live-wordcloud-89273`，其 `app.js` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 聲音與影片：唱詞歌路由在 `media-asset-kit` 0.2.0；本機已移除 BreezyVoice／VoxCPM2，克隆只剩 Breeze Blue 雲端；真實 NVIDIA／ComfyUI H3 仍待設備。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新維持原設定。同步健康：chezmoi 與 Python bridge 正常；啟用 MCP 13 個（超過建議 10 個）。

## Next action

- **先做**：從 LazyPack 16／10 內嵌把 `cross-device-sync`（含 `references/agent-execution-compatibility.md`）與 `project-init-sync` 還原到 Drive master，再跑 `sync-lazypack-embeds.py`；順序反過來會用舊 master 蓋掉新版內嵌。
- 資料層重整後續（knowledge 公開內嵌、Obsidian 鏡像、駕駛艙去重、其他專案 AGENTS.md／HANDOFF.md 去重、重測）：`100_Todo/backlog.md`〈資料層重整後續〉。
- 待 Arry 決定：prompt-defense 殼程式段落的去留，見同段最後幾項。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與追蹤的低度項目：`100_Todo/backlog.md`〈上游比對提案〉〈Engineering Methods 上游追蹤〉〈外部教材上游追蹤〉〈機密掃描器低度項目〉〈其他選做〉。

## Blockers

Colab 測試等每月免費單元；資料層重整的後續同步需要 Mac（Drive 本機路徑、Obsidian、`workflows/` 腳本）。Firebase 操作前仍先核對目標專案。

## Last verified

2026-10-31 雲端 session，Claude（Arry 在場，中途要求停止），device=claude-code-remote container；14 個原檔備份在 `codex_symlink/backups/*.bak.20261031-131012`，其中 11 個已換新、Drive 上傳逐檔核對位元組數；repo LazyPack 09／10／16 內嵌由新版 skill 重產並逐檔驗證 IDENTICAL、0 version pin；`check_context_budget.py` 6 項單元測試通過、新版配置 0 警告；knowledge 公開內嵌與 Obsidian 鏡像未跑（需 Mac）。

2026-10-31 11:2x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；唱詞歌路由：`media-asset-kit` 0.2.0、`code-animation-video` 0.4.3、`video-tool-evaluation` 63 route；三個 skill quick_validate VALID、相容性 0、validator 63/63；skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致。

2026-10-31 10:4x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；`local-ai-short-film` 0.9.0 角色台詞改照上游軟體預設，core-rules 加例外；skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致；全新 Agent 六輪驗收。
