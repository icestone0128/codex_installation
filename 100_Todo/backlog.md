# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## 上游比對提案（10-31）

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 饒舌對決技能＋`template_battle`（新 skill，要 Suno 或 YuE2＋Ming，上游預設會用付費的 Image 2.5 畫圖）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## Colab 運算單元規則

**Colab 運算單元規則（Arry 2026-10-11 決定。2026-10-24 01:2x（推算的 24 日當天）查餘額仍是 0 單元；「每月 24 日發放」只是從方案加入日 2025-09-24 推算，實際扣款日沒確認，而且 Colab 權益可能還沒推送到帳號）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

- 免費單元已推送：Google One〈福利〉頁（one.google.com → 福利）列出 Colab。
- 餘額夠：`local_film_setup.py colab check` 的 `Current balance` 大於這一步的預估用量（見下方各步）。
- 餘額來源是方案：Colab 沒有任何購買紀錄（Arry 沒買過隨用隨付或 Colab Pro）；有購買紀錄就先停下問。

每一步開機前、`colab stop` 後各記一次餘額，算出實際用量寫進回報。

## Colab 測試短片

**Colab 測試短片（待 Arry 看到時執行，不設提醒）**——每一步會花單元的都先報花費、Arry 同意才加 `--yes`；全部指令都經 `local_film_setup.py`（以下簡寫 `S`）：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。全部測試預估約 8–10 個單元（每月 200 個的 5% 以內）。
- [ ] 2. 在本專案建 `100_Todo/projects/colab-test-film/`，寫 `TOOL_EVALUATION.md`（`gen-colab-ai-film` 選用、`gen-local-ai-film` unavailable），通過 `validate_tool_evaluation.py`；成片等大檔先加進 `.gitignore`。
- [ ] 3. `colab start --yes`：完整安裝，約 10.5 分鐘、約 1.5 單元。
- [ ] 4. `colab smoke --yes`：約 13 分鐘、約 2 單元；結果在副本 `setup/smoke_out_colab/`，除 RTX VSR（Linux 預期跳過）外全部 OK 才往下。
- [ ] 5. 範本短片〈被狗吃掉的作業〉：`colab film pipeline/template_local chars masters frames --yes` → 人工關卡：給 Arry 看首幀總覽 → `colab film pipeline/template_local voices h3 amb edl music ending cut review --yes` → 人工關卡：給 Arry 看成片（上游實測全程約 54 分鐘、約 8 單元，含安裝）。
- [ ] 6. `colab stop`，再跑一次 `colab check`，回報剩餘單元與本次實際用量；成片、`review/` 與挑音實際引擎複製到 `100_Todo/projects/colab-test-film/`；實測時間與單元數寫回 Item 50〈作者電腦的安裝結果〉並重新同步 LazyPack。

## 審核橋接假資料測試

**審核橋接假資料測試（同樣只用每月免費單元，待 Arry 看到時執行，不設提醒）**——`D` 代表 `{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py`：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。預估約 1.5 單元（開機約 6 分鐘＋審核約 3 分鐘）。
- [ ] 2. `python3 "$D" local make_fake_data`（不含真人資料）。
- [ ] 3. `python3 "$D" bridge submit --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json --yes`（Arry 同意花費後才加 `--yes`）。
- [ ] 4. `python3 "$D" local score_fake <run_id>`：判定全部符合預期答案才算過。
- [ ] 5. `python3 "$D" bridge stop`，再 `bridge check` 回報剩餘單元與實際用量；結果寫回 Item 54〈作者電腦的安裝結果〉並重新同步 LazyPack。

## 機密掃描器低度項目

**第十二輪（2026-10-31）已修 passphrase、16 位 hex token、SQL 佔位字、識別字值、分頁游標與測試資料 `*_id`；回歸 396／396。刻意保留、遇到再修**：

- [ ] 漏擋：三段點號的值（`"Abc.Def.Ghi9"`）、15 字元以下的 `.key` 值、只有字母的長 key（約 0.15%）。
- [ ] 1 MB 的超長單行約 15 秒（線性，不會卡死）。

## 自動記憶外漏（待 Arry 決定）

- [ ] 本機 2 個專案的 `~/.claude/projects/*/memory/` 共 5 則筆記不在共享層（`codex_installation` 3 則、`readmoo-exporter` 2 則），`autoMemoryEnabled`／`autoMemoryDirectory` 都沒設。要不要設定、合併到 `memories/extensions/ad_hoc/notes/`＋`INDEX.md` 由 Arry 決定（記憶路由變更）；`agent-weekly-review` 0.3.0 的 `AUTO_MEMORY` 每週會列出。

## 其他選做

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## 資料層重整後續（2026-10-31）

10-31 下午已在 Mac 完成：還原 `cross-device-sync`／`project-init-sync` master、LazyPack 09／10／16 與 knowledge 公開內嵌（新檔 `context-management-evidence.md`、`個人資產索引.md` 不進公開版）、懶人包與助手鏡像、駕駛艙去重、README 改 Private、`check_context_budget.py` 0 警告。剩下：

- [ ] 其他專案的 `AGENTS.md`、`HANDOFF.md` 依新架構去重（Arry 10-31 要求，在 Mac 上做）：全域規則改一行指標、目前狀態只留 HANDOFF、多主題待辦移 `100_Todo/backlog.md`；每份先 B 級備份，改完用 `check_context_budget.py --project-root <專案>` 驗證。Arry 的優先順序：**去重複是目的，精簡到多少不是目標**，字數沒降到預期也沒關係，不為了數字刪內容。

- [ ] 用 `100_Todo/drafts/startup-context-audit-20261031/audit.py` 照 10-31 的範圍重測開工 context（`check_context_budget.py` 已 0 警告），再開全新對話驗收開工能接續工作。
- [ ] 其他專案的 `AGENTS.md` 也有全域規則副本（舊版 `project-init-sync` 寫入的），逐一改成指標；vault 舊版開工規範提到的 `customer_only_transcripts/`、`english_learning_materials/` 鏡像規則，要確認是否已寫在該專案自己的 `AGENTS.md`。
