# 專案交接

## Current state

- Repo：`main`，GitHub Private（2026-10-03 起）；GitHub Pages、Firebase Hosting、Netlify 都未啟用；Dependabot alerts 已於 2026-10-24 開啟（API 回 204）。
- 全域 skills：101 個在 `codex_symlink/skills`，description 皆 ≤ 90 字元；Codex 實際清單 96 項、0 截斷；三 Agent 原生入口跟進 symlink。Engineering Methods 套件 27 個（上游 `5beb35b0`，manifest 已含退役清單與上游資料夾比對）。
- LazyPack 59 項，內嵌 52 identical、knowledge 12 identical、0 version pin，Obsidian 懶人包鏡像 `diff -qr` 一致。2026-10-24 比對外部教材 repo 到最新：沒有新增 item，取用的 Cloudflare 官方 CLI `cf` 路線（Item 12／46）與上線後資安體檢、平台停運搬遷（Item 09 的 security-review-checklist 第 9～11 節）已改寫整合。
- 2026-10-24 對這兩天 Codex／AntiGravity／Claude 的 commit 補做全新 Agent 唯讀驗收，並跑完三輪「修正→複驗」：中等以上問題全部修掉（Items 07／09／12／16／19／21／26／27／29／30／31／37／40／46／50／51／53／58／59、README），低嚴重度列在〈Next action〉。
- 聲音路線以 `codex_symlink/knowledge/聲音生成路由.md` 為準：女聲 Anna Su → Edge 曉臻 → Apple Shufen → `say`；男聲 Edge 雲哲 → Apple Chenghan → 停（不退到 `say`）；機密文字 `voice-reply --engine say --voice-gender female|male`。點名才用：Breeze Blue 公開聲音、BreezyVoice、Breeze TTS 2、VoxCPM2 聲音設計、Fish Audio Drama 3。這台 Mac 已移除 BreezyVoice 與 VoxCPM2 本機安裝，克隆只剩 Breeze Blue 雲端（失敗就停，機密文字不能用克隆聲音）。
- Drama 3（`voice-reply` 0.3.1）：雲端版暫停（Arry 決定先不儲值），接續步驟的草稿已隨 10-24 清理移到垃圾桶（`100_Todo/drafts/` 目前是空的），日後接續以 Item 37 為準；本機伺服器後端只用假伺服器測過。
- `code-animation-video` 0.4.2（全新 Agent 做出 51 秒片 PASS）；`h3_runner.py` 還沒在真的 ComfyUI＋NVIDIA 上生成過。
- YouTube 字幕：共用 runtime 只有 Node，抓字幕腳本會自動用同一個直譯器並加 `--js-runtimes node`；macOS 內建 `/usr/bin/python3` 帶舊版 yt_dlp（2025.10.14），不要用它跑。
- 2026-10-24 09:52 AntiGravity 依 Arry 指示把 `100_Todo/drafts/` 與當時的 `codex_symlink/backups/` 移到垃圾桶；之後當天整合與修正的備份都在 `codex_symlink/backups/`（`*.bak.20261024-*`）。
- 上游自動追蹤：個人專用 skill `upstream-refresh` ＋私有清單 `codex_symlink/knowledge/upstream-watch.json`；Claude 排程週一 6:00（mathruffian-dot 已對應 repo）、週三 6:00（外部教材）、週五 6:00（Engineering Methods 上游）。commit 前機密掃描 hook（`project-init-sync/scripts/commit_secret_scan.py`，pre-commit／pre-merge-commit／commit-msg）已裝在本 repo；私有字樣清單在 `codex_symlink/workflows/commit-scan-patterns.txt`，新電腦 Drive 同步後自動生效，但每個 clone 要各跑一次 `install`。`git commit --no-verify`／`-n` 已列入共用防護清單（2026-10-25）：Claude 任何位置都擋，Codex 只擋旗標在開頭的寫法。外部教材的 `live/`、`appendix/` 已於 2026-10-24 整份比對完（9 份整合進 Items 09／10／11／12／16，14 份略過，判定在私有登錄表），整份比對旗標已清除，之後週三只看 diff。整合後必經全新 Agent 唯讀驗收才提交；新 skill、規則檔與權限變更只寫成提案進〈Next action〉。
- 其他工具：Notion `ntn` 讀取可用（Agent 要加 `< /dev/null`）、Codex `cloudflare-api` MCP 已登入、每週日 06:00 自動更新（dry-run 也會跑 `brew update`、CHECKS 與 `claude mcp list`）；`python3` 是 Homebrew 3.15。

## Next action

**Colab 運算單元規則（Arry 2026-10-11 決定。2026-10-24 01:2x（推算的 24 日當天）查餘額仍是 0 單元；「每月 24 日發放」只是從方案加入日 2025-09-24 推算，實際扣款日沒確認，而且 Colab 權益可能還沒推送到帳號）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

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

**機密掃描器剩下的低嚴重度（2026-10-25；中等以上已修，最後一輪修正只做本機實測：回歸測試 139／139、全量 0 誤擋）**：

- [ ] 漏擋：單獨的 `KEY`／`pwd`／`PASS`／`auth` 名稱、docker `config.json` 的 `auth`、`Authorization: token X`；XML／`.properties`／Dockerfile `ENV NAME value`／跳脫 JSON；`_KEY` 結尾但值只有 20–23 字、值以 `-` 開頭；全字母的值；超過 4000 字的單行只查固定格式；沒有 BOM 的 UTF-16；Django `SECRET_KEY` 含特殊字元時會斷開；短於 16 字的旗標密碼（`mysql -p`、`sshpass -p`）。
- [ ] 誤擋：Web Push `publicKey`、Stripe `pk_test_`、本機 `postgres:postgres@localhost`、`input[name=passwd]` 這類 selector。
- [ ] 效能：每個檔案開 3 個 git 程序，兩千多個檔要一分多鐘；可改 `git cat-file --batch`。
- [ ] wizard 只在 bash 3.2 實測過；這台沒有 Homebrew bash，要不要裝來補測 bash 5 由 Arry 決定。
- [ ] `local-ai-short-film/scripts/__pycache__/`（2026-10-24 18:57 產生，疑似週一排程補跑留下）留在 skill 資料夾裡，可移到垃圾桶。

**上游追蹤提案（2026-10-24 週一上游追蹤補跑；只提案、未動手）**：

- [ ] `local-ai-short-film`：上游新增選用的遠景小臉精修 `tools/face_refine.py`（臉小於約 50 px 時用 H3 低強度重畫臉再貼回）。要 Arry 決定是否納入，因為需要另裝 ComfyUI 節點、下載約 23 GB 模型、用到 AGPL 的 ultralytics，而且其中一個節點沒有授權檔；上游只在 ComfyUI 0.40＋RTX 5090 實測過。

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。Colab 測試等每月免費單元。

## Last verified

2026-10-25 09:20 CST，Claude，device=Arrys-MacBook-Air.local；HANDOFF 所列低嚴重度待修全部處理（Items 09／10／12／19／21／26～31／34／40／43／50／51／53／58／59），全新 Agent 驗收中等以上 0；機密掃描器再經三輪全新 Agent 複驗，最後一輪的 1 高 1 中修正後只做本機實測（139／139、Python 3.15 與 3.9）。

2026-10-25 00:05 CST，Claude，device=Arrys-MacBook-Air.local；三項提案完成（commit 前機密掃描 hook、worktree 路徑陷阱、MCP 設定不寫死 key，Items 09／10／12）。全新 Agent 驗收三輪，中等以上逐輪修正；最後一輪的 3 條中等（測試腳本被自身 hook 擋、特殊換行字元漏掃、submodule 被誤擋）修正後只做本機實測：回歸測試 76／76（Python 3.15 與 3.9）、repo 與全域 skills 全量掃描 0 誤擋，沒有再派全新 Agent 複驗。

2026-10-24 23:05 CST，Claude，device=Arrys-MacBook-Air.local；外部教材 `live/`、`appendix/` 整份比對整合（Items 09／10／11／12／16）。全新 Agent 唯讀驗收找到 4 條中等，修正後另一個全新 Agent 複驗通過（中等以上 0）；實跑 skills 內嵌 52 identical、knowledge 12 identical、0 version pin、改寫重疊 0 段 ≥40 字、懶人包與 Arry 助手鏡像 `diff -qr` 通過。
