# Project Handoff

## Current state

- Repo：`main` 與 `origin/main` 同步，GitHub repo 為 Private（2026-10-03 起）；GitHub Pages、Firebase Hosting、Netlify 都未啟用。
- 全域 skills：95 個在 `codex_symlink/skills`，三個 Agent 入口由 chezmoi 管理，description 皆 ≤ 90 字元。Codex 不該出現的 27 項（Claude 桌面版 `synced/`、waki-brain 子專案包）由 `check_skill_budget.py --fix-codex` 維護在 `~/.codex/config.toml` 的標記區塊，實際清單 94 項、0 截斷；收工時自動對帳。
- LazyPack 共 58 項：skill 內嵌 51 identical、knowledge 內嵌 11 identical、0 version pin，Obsidian 懶人包鏡像一致。
- 開工讀駕駛艙用 `startup-sync/scripts/cockpit_digest.py`（最新一筆先印）；收工用 `shutdown-sync/scripts/archive_cockpit.py` 把 30 天以前的紀錄搬到同資料夾的〈專案工作流程-工作紀錄封存〉。本專案與 readmoo_exporter、trivial_matters_of_work、trivial_matters_of_life、sensebar_ai_agent_subtitles、learn_from_meetings、tech_job_n_talk_subtitles 已封存，16 個專案的開工摘要都在 3.6k tokens 以下。
- HANDOFF 規則：〈Current state〉每次重寫成現況，〈Last verified〉只留最近三筆（2026-10-18 寫進 `shutdown-sync`）。
- 每週更新：轉接入口＋全域引擎 `weekly-update-check`＋本機 `weekly-update-check.conf`；2026-10-18 06:09 第一次正式更新，失敗 0／警告 0。報告裡的 npm 11→12 是 Homebrew 升 node 時換回內附 npm 再升回，不是新的大版本。
- `python3` 是 Homebrew 3.15；Homebrew 換預設版本時可能退回 macOS 內建 3.9，每週更新會檢查。
- Codex 已信任裝置＋時間 hook；Codex 的 `cloudflare-api` MCP 登入過期，待 Arry 重新登入。

## Next action

**待辦**

- [ ] Arry 本人：終端機執行 `ntn login`。完成後實測哪些 `ntn` 指令可用（`whoami`、`api`、`datasources`；`pages` 要 integration token），補進 `我的 AI 能幹清單.md`。
- [ ] Arry 本人：Codex 的 `cloudflare-api` MCP 重新登入（refresh token 被拒，invalid_grant）。
- [ ] 可選：OpenUsage 的 Settings → Privacy 關掉「Help Make OpenUsage Better」。
- 成果報告草稿 `100_Todo/drafts/reports/2026-10-17_外部教材整合成果.html` 依 repo 慣例留在草稿區、不 commit；要保存再移到 `100_Todo/archive/`。

**Colab 運算單元規則（Arry 2026-10-11 決定）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

- 免費單元已推送：Google One〈福利〉頁（one.google.com → 福利）列出 Colab。
- 餘額夠：`local_film_setup.py colab check` 的 `Current balance` 大於這一步的預估用量（見下方各步）。
- 餘額來源是方案：Colab 沒有任何購買紀錄（Arry 沒買過隨用隨付或 Colab Pro）；有購買紀錄就先停下問。

每一步開機前、`colab stop` 後各記一次餘額，算出實際用量寫進回報。

**Colab 測試短片（待 Arry 看到時執行，不設提醒）**——每一步會花單元的都先報花費、Arry 同意才加 `--yes`；全部指令都經 `local_film_setup.py`（以下簡寫 `S`）：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。全部測試預估約 8–10 個單元（每月 200 個的 5% 以內）。
- [ ] 2. 在本專案建 `100_Todo/projects/colab-test-film/`，寫 `TOOL_EVALUATION.md`（`gen-colab-ai-film` 選用、`gen-local-ai-film` unavailable），通過 `validate_tool_evaluation.py`；成片等大檔先加進 `.gitignore`。
- [ ] 3. `colab start --yes`：完整安裝，約 10.5 分鐘、約 1.5 單元。
- [ ] 4. `colab smoke --yes`：約 13 分鐘、約 2 單元；結果在副本 `setup/smoke_out_colab/`，除 RTX VSR（Linux 預期跳過）外全部 OK 才往下。
- [ ] 5. 範本短片〈被狗吃掉的作業〉：`colab film pipeline/template_local chars masters frames --yes` → 人工關卡：給 Arry 看首幀總覽 → `colab film pipeline/template_local voices h3 amb edl music ending cut review --yes` → 人工關卡：給 Arry 看成片（上游實測全程約 54 分鐘、約 8 單元，含安裝）。
- [ ] 6. `colab stop`，再跑一次 `colab check`，回報剩餘單元與本次實際用量；成片、`review/` 與挑音實際引擎複製到 `100_Todo/projects/colab-test-film/`；實測時間與單元數寫回 Item 50〈作者電腦的安裝結果〉並重新同步 LazyPack。

**審核橋接假資料測試（同樣只用每月免費單元，待 Arry 看到時執行，不設提醒）**——`D` 代表 `{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py`：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。預估約 1.5 單元（開機約 6 分鐘＋審核約 3 分鐘）。
- [ ] 2. `python3 "$D" local make_fake_data`（不含真人資料）。
- [ ] 3. `python3 "$D" bridge submit --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json --yes`（Arry 同意花費後才加 `--yes`）。
- [ ] 4. `python3 "$D" local score_fake <run_id>`：判定全部符合預期答案才算過。
- [ ] 5. `python3 "$D" bridge stop`，再 `bridge check` 回報剩餘單元與實際用量；結果寫回 Item 54〈作者電腦的安裝結果〉並重新同步 LazyPack。

**要在 Codex 處理 Item 54 的真資料前（不急）**：Arry 本人在 `~/colab-qwen-review-bridge` 開 Codex、選擇信任這個專案，再執行 `codex` 輸入 `/hooks`，信任 data-review-bridge 的 hook；之後 `review_bridge_setup.py status` 會顯示第①項已信任。

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。Notion 的 `ntn` 等 Arry 登入；Colab 測試等每月免費單元推送。

## Last verified

2026-10-18 08:50 CST，Claude（Opus 5.5）：無頭 Claude 真實開工測試 12 步完成（摘要與 skill 清單檢查都用到；指令核准類的 3 步因測試模式無法核准）；`--fix-codex --write` 實測把清單從 121 項／70 截斷修回 94 項／0 截斷，重跑 nothing to change；6 個駕駛艙封存皆逐行比對通過、重跑 NOTHING_TO_MOVE；LazyPack 51 identical、knowledge 11 identical、0 version pin。

2026-10-17 23:55 CST，Claude（Opus 5.5）：Codex `skills.config` 隱藏 27 項後，`codex debug prompt-input` 實際清單 94 項、0 截斷；`check_skill_budget.py` 與 `cockpit_digest.py` 在 macOS 內建 Python 3.9 與現行版本都可執行；駕駛艙拆成本篇加封存篇，原始內容逐行保留（只更新〈目前狀態〉4 行）。

2026-10-17 23:30 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、`add` 不需要、parity 三項 none、`CODEX_DESKTOP` custom；`MEMORY.md` ≈ 1,785 tokens、clean；新增 T2 記憶 3 則（索引 87 則）；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 51 identical／0 to change、knowledge 11 identical、0 version pin、懶人包鏡像一致；95 個 skill description 皆 ≤ 90 字元；今日 64 份備份已 `touch`，保留期清理 PRUNED=0。
