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
- 上游自動追蹤：個人專用 skill `upstream-refresh` ＋私有清單 `codex_symlink/knowledge/upstream-watch.json`；Claude 排程週一 6:00（mathruffian-dot 已對應 repo）、週三 6:00（外部教材）、週五 6:00（Engineering Methods 上游）。commit 前機密掃描 hook（`project-init-sync/scripts/commit_secret_scan.py`，pre-commit／pre-merge-commit／commit-msg）已裝在本 repo；私有字樣清單在 `codex_symlink/workflows/commit-scan-patterns.txt`，新電腦 Drive 同步後自動生效，但每個 clone 要各跑一次 `install`。外部教材的 `live/`、`appendix/` 已於 2026-10-24 整份比對完（9 份整合進 Items 09／10／11／12／16，14 份略過，判定在私有登錄表），整份比對旗標已清除，之後週三只看 diff。整合後必經全新 Agent 唯讀驗收才提交；新 skill、規則檔與權限變更只寫成提案進〈Next action〉。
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

**commit 前機密掃描留下的低嚴重度（2026-10-25；三項提案已完成，中等以上已修）**：

- [ ] `commit_secret_scan.py` 未涵蓋：Python／TS 型別註記與 Go `:=`、Ruby `=>`、反引號字串的賦值；單獨出現的 Basic auth、Slack／Discord webhook、Telegram bot、`hf_`、`GOCSPX-`、`glpat-`、`npm_`、`SG.`、`ya29.`；含空格的 passphrase、短於 12 字的未加引號密碼、`DB_PASS`／`KEY_PASSPHRASE`、`redis://:pw@`、`curl -u`、`.netrc`；檔名 `.envrc`、`prod.env`、`token.json`、`*.key`、`*.jks`；UTF-16 文字檔；`.gitattributes` 設 `-diff` 時名稱規則失效。
- [ ] 誤擋：把 password 參數設成另一個變數或屬性（例如 self 開頭、雜湊後的變數名）、publicKey 設成函式呼叫結果、cacheKey／queryKey 的長字串、路徑型的值、f-string 組出的連線字串；超長 base64 單行掃描時間平方成長；`gitignore.template` 也擋 `id_rsa.pub`。
- [ ] 要不要在 Claude 的 deny 規則加 `Bash(git commit --no-verify:*)` 與 `-n`（會改設定檔，等 Arry 決定）。

**全新 Agent 驗收後的低嚴重度待修（2026-10-24；中等以上 11 項已修並推送 `de9c8e7`／`31e4c52`／`7cf3eff`，以下 Arry 決定先列待辦）**：

- [ ] Item 40／engineering-methods：`upstream-license.md` 的 baseline 還是舊的 `2ab95809`；integration-map 寫「Copyright (c) 2025」，上游 LICENSE 是 2026；`pr/references/CREDITS.md` 連結多一個空格（`github.com/ humanlayer/humanlayer`）；「`deprecated/` 已移除」不準（上游仍有 `skills/deprecated/README.md`）；misc 說成 frozen reference material（上游原意是少用、不推廣）；Item 09 說 17 個 skill 的 description 都以「Use only when explicitly asked」開頭，`engineering-methods`、`grill-me` 不是。
- [ ] Item 28 `netlify-deploy`：部署後補 rewrite 再部署時，也要先取得 `--prod` 確認；各 Agent 用哪個瀏覽器工具看 console 沒寫。
- [ ] 小腳本：`check_youtube_runtime.py --out` 指到既有檔案會丟 traceback；`verify_python_tools.py --smoke` 預設資料夾每跑一次多一份；`apply_vocab.py` 會去掉檔尾換行；交接判讀用 `platform.node()`，macOS 主機名隨網路改變時可能誤報「不同裝置」；每週更新可考慮加「dry-run 跳過 CHECKS／`brew update`」的選項。
- [ ] SOIL 系列：`deck_helpers.js:139` 播放提示用 muted 色，深色頁對比只有 2.72:1，和「helper 會拒絕低於 4.5:1」不符；`cut_clips.py` 在編碼完才檢查封面參數（失敗會留下半成品，重跑被防覆寫擋住）；`project_html.py` 遇到 U+2028 會安全停止、做不出靜音副本；Item 19／21 驗證段只檢查檔案存在、沒跑 validator；Item 43 沒提資訊圖版位與 Pillow；soil-html-deck 說可用 CDN，但預設 `single_file` 會判 CDN 為 INVALID，`portability` 可選值沒寫；`visual-prompt-kit` 引用的 `validate_high_density_knowledge_card_plan.py` 其實在 image-generator。
- [ ] Items 27／30 仍寫「55 個 route」，validator 實際是 62。
- [ ] 既有問題：`build_type3_html_v3_soil_skill.py` 把成品寫進 skill 自己的 scripts 資料夾且會覆寫；`remove_bg.py` 原地覆寫圖檔。
- [ ] 第二輪複驗留下的低嚴重度（中等以上已修並推送 `d641f1a`／`a93278e`／`a549b44`）：Item 31 與 `youtube-transcript-collector` 驗證段的 `python3 -m pip install --user PyYAML` 在 Homebrew Python 3.15 會被 EXTERNALLY-MANAGED 擋下，改成只檢查 `import yaml`、缺了才走共用工具包；Item 31 說升級 yt-dlp「照 Item 58」，但別人的電腦要先把 Item 34 安裝器加進 `EXTRA_INSTALLERS`，Item 58 沒寫；`--js-runtime none` 名稱易誤會（實際只是不加參數，yt-dlp 仍預設啟用 Deno），前檢選 Deno 時 `node_option` 也不是空的；`video-creation-automation/references/gotchas.md` 還提到需要 `--confirm-cloud` 的舊 ElevenLabs adapter（`voice-reply` 沒有這個旗標），Item 30 也還寫「ElevenLabs adapters」；Item 59 照文件跑 unittest 時，沒設 `PYTHONDONTWRITEBYTECODE` 的電腦可能把 `__pycache__` 寫進 skill 資料夾。
- [ ] 第三輪複驗留下的低嚴重度（中等已修並推送 `64e4a97`／`bb53fde`）：
  - wizard：`.env` 裡的舊 secret 被搬到 secrets 資料夾後原行沒清、也沒警告；`_existing` 在 bash 3.2 把 `'\''` 還原成 `\'`，含單引號的公開值每重跑一次就多一個反斜線，從 `.env` 帶入的舊 secret 也會帶著反斜線存進 secrets 資料夾（沿用上游的既有行為）；保留名稱只在 `write_secret_file` 擋，`ask`／`ask_secret`／`write_env` 用 `SECRETS_DIR`、`ENV_FILE` 或已 export 的變數名（如 `GH_TOKEN`）仍會改掉設定；回答 n 之後 `$NAME` 變回舊值、後面的 `set_secret` 送的也是舊值，值未變更時不會收緊過寬的權限，這些都沒寫進文件；舊 bug 留下的 0 byte 檔會被當成不同值並產生空備份；`read -rs` 沒加 `IFS=`，前後空白會被去掉（以前就有）。
  - `check_upstream.py`：非淺層但過期的 clone 也回 6，提示卻說「改用完整 clone」（應該是 fetch）；跳過比對時仍印 `changed_path_count=0`；`--json` 只有 `null`、沒有 skipped 字樣；`manifest_drift=skipped …` 值含空格，和其他 key=value 行格式不同。`verify_suite.py` 遇到使用者自己同名的 skill 永遠 FAIL，Item 40 升級步驟沒有出口。
  - `fetch_zh_tw_subtitles.py`：直譯器自帶舊版 `yt_dlp` 模組時（這台的 `/usr/bin/python3` 是 2025.10.14）不會探測，每次 exit 2；exit 2 的提示一律說是直譯器問題（無效的 `--cookies` 也會 exit 2），完整 stderr 沒存 log；`--help` 探測逾時會被說成「版本太舊」；SKILL.md 沒寫 exit 2 代表環境問題、不能標記該列；新測試對 status.json 的檢查只在檔案存在時才做，`supports_option` 沒有直接測。
  - `weekly-update-check` SKILL.md 第 78 行驗收標準沒補 `claude mcp list`；`--help` 沒標出 brew update 與 MCP 檢查要看設定才會跑。
  - `productivity-coach/references/notebooklm-workflow.md:111` 驗證失敗時直接走 `nlm login`，沒附本人同意條件。
  - `code-animation-video`：`references/local-examples/teachers-day-mv/` 的 run-1／run-2 `TOOL_EVALUATION.md` 仍寫男聲退到 `say`、不帶性別的 `--engine say`（不隨 LazyPack 發布，但 SKILL 會引導 Agent 去讀，沒標註過時）；`scripts/` 約 15 支腳本的說明文字仍寫裸 `python`。
  - `retro`：上游的「檔案之間的隱藏相依」「移除或釐清既有 reviewer 規則」「把 AGENTS.md 的指示移到 coding standards 或檢查」三點沒寫進來，integration-map 也沒說明；Codex 的 session 紀錄多為 `.jsonl.zst`，skill 沒提要先解壓。`implement-spec` 的發布關卡已補上（`git branch -d`、`git worktree remove`、commit 照專案規則）。
  - 聲音：`knowledge/聲音生成路由.md` 第 8 列的機密指令沒帶性別（內嵌於 Item 09，表格內要寫「`female` 或 `male`」）；`code-animation-video` 教師節範例的 `INDEX.md` 沒註明聲音欄位已過時；Obsidian〈全域 Skills 同步〉07-29 的 `video-creation-automation` 舊條目沒標「已取代」。
  - 措辭：範例評估把 `voice-macos-say` 寫成「last female fallback」，但 catalog 的定義也涵蓋 Chenghan；Item 30 驗收清單的男聲 mode 沒列點名才用的 `breeze-file`、`drama3-file`。

**上游追蹤提案（2026-10-24 週一上游追蹤補跑；只提案、未動手）**：

- [ ] `local-ai-short-film`：上游新增選用的遠景小臉精修 `tools/face_refine.py`（臉小於約 50 px 時用 H3 低強度重畫臉再貼回）。要 Arry 決定是否納入，因為需要另裝 ComfyUI 節點、下載約 23 GB 模型、用到 AGPL 的 ultralytics，而且其中一個節點沒有授權檔；上游只在 ComfyUI 0.40＋RTX 5090 實測過。

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。Colab 測試等每月免費單元。

## Last verified

2026-10-25 00:05 CST，Claude，device=Arrys-MacBook-Air.local；三項提案完成（commit 前機密掃描 hook、worktree 路徑陷阱、MCP 設定不寫死 key，Items 09／10／12）。全新 Agent 驗收三輪，中等以上逐輪修正；最後一輪的 3 條中等（測試腳本被自身 hook 擋、特殊換行字元漏掃、submodule 被誤擋）修正後只做本機實測：回歸測試 76／76（Python 3.15 與 3.9）、repo 與全域 skills 全量掃描 0 誤擋，沒有再派全新 Agent 複驗。

2026-10-24 23:05 CST，Claude，device=Arrys-MacBook-Air.local；外部教材 `live/`、`appendix/` 整份比對整合（Items 09／10／11／12／16）。全新 Agent 唯讀驗收找到 4 條中等，修正後另一個全新 Agent 複驗通過（中等以上 0）；實跑 skills 內嵌 52 identical、knowledge 12 identical、0 version pin、改寫重疊 0 段 ≥40 字、懶人包與 Arry 助手鏡像 `diff -qr` 通過。

2026-10-24 18:12 CST，Claude，device=Arrys-MacBook-Air.local；依本人要求收工。本 session 推送 13 個 commit（`df2aae7`～`9eb5b27`）：外部教材 repo 比對整合、Codex／AntiGravity commit 的全新 Agent 唯讀驗收，以及三輪修正與複驗。收工實跑 skills 內嵌 52 identical、knowledge 12 identical、0 version pin，懶人包與 Arry 助手鏡像 `diff -qr` 通過；最後一輪修正（`64e4a97`／`bb53fde`）只做了本機實測，還沒有全新 Agent 複驗。
