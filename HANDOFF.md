# 專案交接

## Current state

- Repo：`main`，GitHub Private（2026-10-03 起）；GitHub Pages、Firebase Hosting、Netlify 都未啟用。2026-10-23 開工時 `.git/index` 第二次不見（推測是 Google Drive 同步），已用 `git reset`（不加 --hard）從 HEAD 重建，檔案與歷史無損。
- 全域 skills：**101 個**在 `codex_symlink/skills`（2026-10-24 將 Engineering Methods Skill Suite 依上游 `mattpocock/skills` `5beb35b0` 由 22 個升級為 27 個：移除 `resolving-merge-conflicts`，將 `writing-great-skills` 改名為 `writing-for-agents`，新增 `implement-spec`、`pr`、`retro`、`wizard`、`to-questionnaire`、`wait-what`），description 皆 ≤ 90 字元；Codex 實際清單 96 項、0 截斷（17 個明確呼叫 skill 設 `allow_implicit_invocation: false`）。三 Agent 原生入口跟進 symlink 各 101 項。
- LazyPack 維持 59 項：Item 40 已更新為 27 個穩定 skills 並通過隔離暫存安裝驗證；Item 09、Item 11 與 README 同步更新。2026-10-24 亦完成既有 15 個技能的缺口補強（見 `100_Todo/archive/verification/20261024-技能整合驗收.md`）。`100_Todo/drafts/` 內過往比對與中繼資料夾及 `codex_symlink/backups/` 內備份已依 Arry 指示移至 macOS 垃圾桶。
- 聲音路線以 `codex_symlink/knowledge/聲音生成路由.md` 為準（2026-10-19 定案）：女聲 Anna Su → Edge 曉臻 → Apple Shufen → `say`；男聲 Edge 雲哲 → Apple Chenghan → 停。只在點名時用：Breeze Blue 公開聲音、BreezyVoice、Breeze TTS 2、VoxCPM2 聲音設計、Fish Audio Drama 3（`voice-reply --engine drama3`，0.3.1）。克隆聲音：Breeze Blue 雲端 → 本機 VoxCPM2。
- 這台 Mac 已移除 BreezyVoice 與 VoxCPM2 本機安裝（2026-10-19；垃圾桶 10-23 已由 Arry 清空，約 10 GB 已釋放）：克隆只剩 Breeze Blue 雲端，失敗就停，機密文字不能用克隆聲音。Breeze TTS 2 本來就沒裝。聲音 profile 不再鏡像進 Obsidian（`arry-assistant` 0.2.1）。
- Drama 3（`voice-reply` 0.3.1，點名才用）：雲端版暫停（2026-10-23 Arry 決定先不儲值）：金鑰與工具已備妥、額度 0、還沒選聲音。本機伺服器後端 `--drama3-backend local` 與 `drama3-local` 工具已寫進 skill 與 Item 37（不另開 Item）；只用假伺服器測過，這台 Mac 跑不動也不安裝。
- `code-animation-video` 0.4.2：0.4.0 整合三個上游 repo（最新 commit 都已比對，沒有新更新）；全新 Agent 驗收做出 51 秒片（PASS，−14.0 LUFS）後修成 0.4.1、0.4.2。HyperFrames 上游 10-21 停用 faceless-explainer，`hf_official.py` 改用最後一版 `207c8a4`，本機快取已對齊新安裝（官方測試 59/59）。`h3_runner.py` 還沒在真的 ComfyUI＋NVIDIA 上生成過。
- 克隆聲音短片台詞實測（2026-10-19，Breeze 7.9 點）：S1 口音怪、S3 自然，Arry 決定先不重念。
- 其他工具：Notion `ntn` 讀取可用（Agent 要加 `< /dev/null`）、Codex `cloudflare-api` MCP 已重新登入、審核橋接 hook 已信任；每週日 06:00 自動更新；`python3` 是 Homebrew 3.15。共用 EJS 已補齊；weekly-update-check 0.1.1 的中文報告變數邊界已修正，離線回歸與原失敗流程重跑通過。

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

**全新 Agent 驗收後的低嚴重度待修（2026-10-24；中等以上 11 項已修並推送 `de9c8e7`／`31e4c52`／`7cf3eff`，以下 Arry 決定先列待辦）**：

- [ ] Item 40／engineering-methods：`upstream-license.md` 的 baseline 還是舊的 `2ab95809`；integration-map 寫「Copyright (c) 2025」，上游 LICENSE 是 2026；`pr/references/CREDITS.md` 連結多一個空格（`github.com/ humanlayer/humanlayer`）；Item 40 開頭把 `implement-spec` 寫成「直接實作小規格」（實際負責整份 spec）、`wait-what` 寫成「假設稽核」（實際是白話重講上一則訊息）；「`deprecated/` 已移除」不準（上游仍有 `skills/deprecated/README.md`）；misc 說成 frozen reference material（上游原意是少用、不推廣）；Item 09 說 17 個 skill 的 description 都以「Use only when explicitly asked」開頭，`engineering-methods`、`grill-me` 不是。
- [ ] 待 Arry 判斷（Item 40）：`retro` 從「只列建議」改成「確認後直接改」、`implement-spec` 拿掉探索 subagent 與「回報前合回 integration branch」，和「保留上游核心方法」的說法有落差；`writing-for-agents`、`to-questionnaire` 幾乎逐字照上游（MIT 允許），和「改寫才整合」的關係要不要寫明。
- [ ] Item 28 `netlify-deploy`：部署後補 rewrite 再部署時，也要先取得 `--prod` 確認；各 Agent 用哪個瀏覽器工具看 console 沒寫。
- [ ] 小腳本：`check_youtube_runtime.py --out` 指到既有檔案會丟 traceback；`verify_python_tools.py --smoke` 預設資料夾每跑一次多一份；`apply_vocab.py` 會去掉檔尾換行；交接判讀用 `platform.node()`，macOS 主機名隨網路改變時可能誤報「不同裝置」；每週更新可考慮加「dry-run 跳過 CHECKS／`brew update`」的選項。
- [ ] SOIL 系列：`deck_helpers.js:139` 播放提示用 muted 色，深色頁對比只有 2.72:1，和「helper 會拒絕低於 4.5:1」不符；`cut_clips.py` 在編碼完才檢查封面參數（失敗會留下半成品，重跑被防覆寫擋住）；`project_html.py` 遇到 U+2028 會安全停止、做不出靜音副本；Item 19／21 驗證段只檢查檔案存在、沒跑 validator；Item 43 沒提資訊圖版位與 Pillow；soil-html-deck 說可用 CDN，但預設 `single_file` 會判 CDN 為 INVALID，`portability` 可選值沒寫；`visual-prompt-kit` 引用的 `validate_high_density_knowledge_card_plan.py` 其實在 image-generator。
- [ ] Items 27／30 仍寫「55 個 route」，validator 實際是 62。
- [ ] 既有問題：`build_type3_html_v3_soil_skill.py` 把成品寫進 skill 自己的 scripts 資料夾且會覆寫；`remove_bg.py` 原地覆寫圖檔。
- [ ] 決定要不要替 `codex_installation` 開 Dependabot alerts（目前回應 `Vulnerability alerts are disabled.`；repo 幾乎沒有套件相依，不急）。
- [ ] 第二輪複驗留下的低嚴重度（中等以上已修並推送 `d641f1a`／`a93278e`／`a549b44`）：Item 31 與 `youtube-transcript-collector` 驗證段的 `python3 -m pip install --user PyYAML` 在 Homebrew Python 3.15 會被 EXTERNALLY-MANAGED 擋下，改成只檢查 `import yaml`、缺了才走共用工具包；Item 31 說升級 yt-dlp「照 Item 58」，但別人的電腦要先把 Item 34 安裝器加進 `EXTRA_INSTALLERS`，Item 58 沒寫；`--js-runtime none` 名稱易誤會（實際只是不加參數，yt-dlp 仍預設啟用 Deno），前檢選 Deno 時 `node_option` 也不是空的；`video-creation-automation/references/gotchas.md` 還提到需要 `--confirm-cloud` 的舊 ElevenLabs adapter（`voice-reply` 沒有這個旗標），Item 30 也還寫「ElevenLabs adapters」；Item 59 照文件跑 unittest 時，沒設 `PYTHONDONTWRITEBYTECODE` 的電腦可能把 `__pycache__` 寫進 skill 資料夾。
- [ ] 第三輪複驗留下的低嚴重度（中等已修並推送 `64e4a97`／`bb53fde`）：
  - wizard：`.env` 裡的舊 secret 被搬到 secrets 資料夾後原行沒清、也沒警告；secret 檔尾端有換行時（例如別的工具存的），按 Enter 會被判成「不同值」而詢問覆寫；舊 bug 留下的 0 byte 檔會被當成不同值並產生空備份；`read -rs` 沒加 `IFS=`，前後空白會被去掉（以前就有）。
  - `check_upstream.py`：非淺層但過期的 clone 也回 6，提示卻說「改用完整 clone」（應該是 fetch）；跳過比對時仍印 `changed_path_count=0`；`--json` 只有 `null`、沒有 skipped 字樣；`manifest_drift=skipped …` 值含空格，和其他 key=value 行格式不同。`verify_suite.py` 遇到使用者自己同名的 skill 永遠 FAIL，Item 40 升級步驟沒有出口。
  - `fetch_zh_tw_subtitles.py`：直譯器自帶舊版 `yt_dlp` 模組時（這台的 `/usr/bin/python3` 是 2025.10.14）不會探測，每次 exit 2；exit 2 的提示一律說是直譯器問題（無效的 `--cookies` 也會 exit 2），完整 stderr 沒存 log；`--help` 探測逾時會被說成「版本太舊」；SKILL.md 沒寫 exit 2 代表環境問題、不能標記該列；新測試對 status.json 的檢查只在檔案存在時才做，`supports_option` 沒有直接測。
  - `weekly-update-check` SKILL.md 第 78 行驗收標準沒補 `claude mcp list`；`--help` 沒標出 brew update 與 MCP 檢查要看設定才會跑。
  - `productivity-coach/references/notebooklm-workflow.md:111` 驗證失敗時直接走 `nlm login`，沒附本人同意條件。
  - `code-animation-video`：`references/local-examples/teachers-day-mv/` 的 run-1／run-2 `TOOL_EVALUATION.md` 仍寫男聲退到 `say`、不帶性別的 `--engine say`（不隨 LazyPack 發布，但 SKILL 會引導 Agent 去讀，沒標註過時）；`scripts/` 約 15 支腳本的說明文字仍寫裸 `python`。
  - 措辭：範例評估把 `voice-macos-say` 寫成「last female fallback」，但 catalog 的定義也涵蓋 Chenghan；Item 30 驗收清單的男聲 mode 沒列點名才用的 `breeze-file`、`drama3-file`。

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。Colab 測試等每月免費單元。

## Last verified

2026-10-24 09:52 CST，AntiGravity，device=Arrys-MacBook-Air.local；依 Arry 指示將 Engineering Methods Skill Suite（LazyPack Item 40）由上游 `mattpocock/skills` `2ab95809`（22 個 skills）更新至 `5beb35b040e3de97e54fa9e386d7e42d15c295c2`（27 個穩定 skills：移除 `resolving-merge-conflicts`，`writing-great-skills` 改名為 `writing-for-agents`，新增 `implement-spec`、`pr`、`retro`、`wizard`、`to-questionnaire`、`wait-what`），並將 `100_Todo/drafts/` 下全部 15 個比對／中繼資料夾與 `codex_symlink/backups/` 下全部備份移至 macOS 垃圾桶。實跑 `verify_suite.py --check-entrypoints` PASS（27/27）、`check_upstream.py --require-current` current、skills embeds 52 identical／0 drift、knowledge embeds 12 identical／0 drift、0 version pin、隔離安裝驗證 PASS；Codex 可見 96 項、0 截斷；懶人包與 Arry 助手鏡像 `diff -qr` 通過；commit 並 push 至 `origin/main`。

2026-10-24 08:34 CST，Codex，device=Arrys-MacBook-Air.local；依本人要求收工。功能整合、EJS 補裝與更新報告修正已分別推送 b41b585／68d09cb／404f720，本次再查 origin/main 無差異。收工實跑 skill embeds 52 identical、knowledge 12 identical、0 version pin；懶人包及助手過濾鏡像 diff 通過；Codex 可見 95 項、0 截斷、不需調整；chezmoi clean、add not needed、PRUNED=0、UNARCHIVED=0；MEMORY 約 1,785 tokens 且 clean，沒有新耐久記憶。

2026-10-24 08:28 CST，Codex，device=Arrys-MacBook-Air.local；weekly-update-check 修正 6 處訊息的變數邊界，正式回歸 9／9；同一組測試對備份舊引擎 9／9 失敗，對新版全部通過。原 EJS 單項流程 dry-run exit 0，結尾失敗 0／警告 0，EJS strict 前檢仍通過。前幾輪核准採用的 15 個技能整合與後續 EJS 補裝均已完成，未逐行審查所有 repo 或驗證雲端／特殊硬體；狀態界定見 `100_Todo/archive/verification/20261024-更新報告修正與整合結案.md`。
