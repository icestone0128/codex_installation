# Project Handoff

## Current state

- LazyPack 已全面移除寫死的軟體版本：安裝器一律在安裝當下取最新版（npm `@latest`、pip／uv 不鎖版本並加 `--upgrade`、GitHub release 查最新版並用 release 公布的 SHA-256 驗證、git 來源追蹤上游預設分支）。四類例外（Python 相容上限、範本 CDN 網址、最低需求、上游審查 commit）寫在 `AGENTS.md`，由新增的 `200_Reference/scripts/check-lazypack-version-pins.py` 把關，`shutdown-sync` 第 5 步已納入。目前 0 個寫死版本（舊版測得 79 處）。
- 本機工具全部升到當下最新：Homebrew 70 個 formula 加 codex、macwhisper；npm 的 gemini-cli、netlify-cli、npm、wrangler；Node 25→26、npm 11→12、FFmpeg 8→9 三個大版本；Python 3.14.7 與 uv 管理的 3.12.14；chezmoi、Claude Code CLI、Codex CLI、Obsidian 安裝程式 1.13.7。
- `heptabase-cli` skill 依上游 `heptameta/heptabase-cli-skills`（MIT，commit `0716461`）升到 CLI 相容範圍 `0.6.x`，新增 4 份 references 與 LICENSE，保留本機的中文 description、AI Tutor 章節與 `local-file add` recipe。
- Claude 補上 `notebooklm` 與 `obsidian` 兩個 MCP，三個 Agent 一致；`nlm` 升到 0.11.6、`mcpvault` 升到 0.16.0。因應 nlm 的下載限制修補，三個 adapter 都設了 `NOTEBOOKLM_DOWNLOAD_DIR`。LazyPack Item 06、07 補上安裝步驟與三 Agent adapter。
- 新增每週自動更新：`200_Reference/scripts/weekly-update-check.sh` 加 Claude 排程任務 `weekly-update-check`（每週日 06:00，系統加幾分鐘抖動）。涵蓋所有 Homebrew formula／cask、npm 全域、uv 工具與 Python、Item 34 共用 Python 工具包、Google Workspace MCP；cask 安裝檔先用可續傳 curl 下載並比對 SHA-256，升級前以正常方式關閉對應 App、升級後重開。`~/.claude/settings.json` 已加只放行這支腳本的 allow 規則（設定變更需重開 App 生效）。
- npm 12 起預設封鎖相依套件的 install scripts（`netlify-cli`、`esbuild`、`sharp` 會裝不完整）。`weekly-update-check.sh` 的 npm 區段改帶 `--allow-scripts` 並列出仍被擋的套件；全域 skill `netlify-deploy` 同步補上安裝指令與 Node 需求（以 npm 當前宣告的 `^22.22.2 || ^24.15.0 || >=26` 為準）。LazyPack Item 08（firebase-tools：`protobufjs,re2`）、16（gemini-cli）、28、46（wrangler）的 `npm install -g` 也都帶上對應 `--allow-scripts`（`abace64`）。
- 修掉 Item 34 安裝器兩個既有 bug：`uv venv` 未加 `--allow-existing` 導致重跑必失敗；bash 3.2 在 `set -u` 下展開空陣列報 unbound。修好後共用 venv 套件才首次真正更新（auto-editor 31.6.0、groq 1.7.0、elevenlabs 2.68.0、yt-dlp 2026.8.19）。
- 2026-09-27 第一次每週排程更新已自動執行（不再卡權限提示）：14 個 formula、claude-code／codex／macwhisper 三個 cask、5 個 npm 全域套件、nlm 0.12.0（上游 repo 改名為 `jacob-bd/gemini-notebook-mcp-cli`）。唯一失敗是 Item 34 下載 Auto-Editor 時連線被重設；安裝器改為雜湊相同就跳過、中斷時 `curl -C -` 續傳最多 5 次（`2a1b69b`），重跑成功並補裝 LibreOffice（`soffice` 可用）。
- 2026-10-01 voice-reply 已加入 Breeze Blue（Claude）：只在指定時使用，預設路線不變。`--engine breeze` 用公開聲音（女「海島晨語」、男「海島長街」，ID 寫在 skill）；`--breeze-profile Arry` 用 Arry 本人的雲端克隆，失敗或額度不足時改走本機 VoxCPM2（CPU、步數 4，一句約 18 分鐘），兩者都失敗就報錯。私人 voice ID 只在 `codex_symlink/knowledge/arry-voice-profiles/Arry/breeze_voice.json`。Breeze Free 方案：註冊送的 1,400 是一次性；每日 +100（加 Discord +400）要本人登入手動領。Key 在 `~/.codex/secrets/breeze_api_key`。LazyPack Item 37、README、Obsidian 已同步，草稿資料夾已移到垃圾桶。 LazyPack Item 37 另有完整的「Breeze Blue 設定（選用）」步驟與 `breeze-voice`（存 key、查額度、建立克隆），其他人照做即可重現；已在全新暫存環境驗證安裝。
- 2026-09-27 已核對每週版本檢查排程設定：排程為 ACTIVE，project target 與工作目錄仍指向本 repo；提示第 9 條 repo／駕駛艙寫入限制仍在。App 卡片檢視未提供提示全文，因此依儲存設定檔確認；工作目錄尚未遷移。

- 2026-10-01 `doc-to-md`／`vlm-to-md` runtime 由系統 Python 3.9.6 重建為 uv 管理的 3.12.14；安裝器改為 3.10 以上、舊 venv 自動重建、套件 `--upgrade`；PyMuPDF 改用 `import pymupdf`；Item 34 的 `vlm-to-md` 入口改指 doc-to-md 內附版（`138a0e3`）；舊的獨立 `~/.codex/vlm-to-md` 已移到垃圾桶。
- 2026-10-01 原本綁在本 repo 的每週版本檢查 Codex 排程（`~/.codex/automations/` 內）由本公開 repo 移到私人專案 `productivity_coach`（直接改該排程的 `automation.toml`，備份在 `codex_symlink/backups/`）；Arry 已在 Codex App 排程頁確認顯示 `productivity_coach`。
- 2026-10-01 澄清語音路線：克隆聲音以 Breeze Blue 雲端克隆為主力、本機 VoxCPM2 為備援；一般男聲／女聲路線不變，Breeze 公開聲音只在指定時用。core-rules、voice-reply、voxcpm2-voice-cloner、Arry profile、影片工具 catalog、LazyPack 32／37 已同步。VoxCPM2 加速不再需要。
- 2026-10-03 新增 LazyPack Item 49 `deid`（本機去識別化 skill，`1a0d894`）：工具初版的原始碼主版本在私人專案 `deid_program`，本 repo 只放發布版（Item 49 內嵌與 `49-assets/` 的 GPL-3.0 NER 模型），由 `deid_program` 的 `sync_to_skill.sh` 更新。`sync-lazypack-embeds.py` 讓含 CRLF 的 `.bat`／`.cmd` 走 base64；`verify-lazypack-embeds.py` 可比對 base64。
- 2026-10-03 本 repo 與 `claude-installation`、`antigravity-installation` 改為 Private。
- 2026-10-04 每週更新失敗步驟 0（Item 34 下載這次正常）。NotebookLM MCP 在三個 Agent 改名為 `gemini-notebook-mcp`（AntiGravity 的 `~/.gemini/config/` 與 `~/.gemini/antigravity/` 兩份 `mcp_config.json` 與權限清單都改），三邊實測可用；LazyPack Item 07、Codex 設定範本、工具清單已改（`f5399c4`）。本機設定檔備份 `*.bak.20261004-073035` 在原檔旁。
- 2026-10-09 新增全域 skill `local-ai-short-film`（v0.3.0，同日由 `shanshiba-workflow` 改名，LazyPack 檔名改為 `50-Local-AI-Short-Film-Skill-安裝.md`）與 LazyPack Item 50（`c79b2cc`、`0b25635`）：把 `mathruffian-dot` 依硬體分成三個 repo 的全本地 AI 短片工作流包成三 Agent skill。跨平台 `local_film_setup.py`（`detect`／`install`／`status`／`record-runtime`／`groq-pick`）先量 GPU／VRAM／RAM／硬碟再選版本；硬體不夠時裝最高規格（32GB VRAM＋64GB RAM）參考副本。本機（Apple M2、8GB、硬碟約剩 22GB）實裝結果 `mode=reference tier=32gvram-64gram commit=c7c706e`，副本在 `~/.local/share/agent-tools/local-ai-short-film/`，runtime 未裝、未試跑。Arry 決定挑配音候選的聽寫改 Groq 優先：`groq_pick.py` 在執行時換掉上游的 `WhisperModel`，失敗改本機，實際引擎寫進 `asr_engine.json`。共用 `video-tool-evaluation` 新增 `gen-local-ai-film`（53 → 54 route），Items 26／27／29／30 與 README 計數同步。新對話驗收通過。

- 2026-10-10 新增全域 skill `code-animation-video`（v0.1.0）與 LazyPack Item 51：把 Arry 自寫的「用程式做動畫影片」需求範本與教師節 MV 範例做成三 Agent skill。渲染沿用 HyperFrames（不跑 `init`，所有指令加 `HYPERFRAMES_SKIP_SKILLS=1`），7 支腳本負責量音檔、逐句時間表（只用原稿文字）、本機逐字聽寫、原創配樂、試片、不上傳的畫面預覽與成品量測。共用 `video-tool-evaluation` 新增 `route-code-animation`（54 → 55）。經基準測試與兩次全新 Agent 的 193 秒 MV 驗收，發現的問題都已修正並重播驗證。
- 2026-10-10 AntiGravity 新增的全域 skill `ai-level-check`（上游 `Raymondhou0917/ai-level-check` v0.4.6，MIT）與 LazyPack Item 52 已推送（`05bbc05`）。提交前把上游原文裡指向外部教材與作者品牌網站的出處、連結改成中性描述（6 個檔案，主版本同步改），作者署名與 MIT 條款保留；`upstream-sources.md` 已登錄這項本機改寫。
- 2026-10-10 HyperFrames 系列加上兩個安全設定：`hyperframes-cli`／`hyperframes-registry` 的 `init` 一律加 `HYPERFRAMES_SKIP_SKILLS=1`（避免它更新並蓋掉共用主版本裡的 HyperFrames skills）；`hyperframes-cli`、`website-to-hyperframes` 的 `snapshot` 預設 `--describe false` 並移除 Gemini 金鑰，使用者同意上傳畫面才用 Gemini 分析（實測 `.env` 有金鑰時 `--describe false` 仍能擋下）。`ai-level-check` description 縮到 60 字元，89 個 skill 都不超過 90 字元。
- 2026-10-10 `code-animation-video` 的測試實作已清空：教師節 MV 的原始歌曲與歌詞、兩次驗收的成品（MP4、SRT、交付說明、逐鏡表、動畫原始檔、驗收報告）與月相基準測試，搬到全域 skill 的 `references/local-examples/`（40 檔、365MB，雜湊比對一致），專案的 `100_Todo/drafts/code-animation-video-tests/` 已移到垃圾桶。`sync-lazypack-embeds.py` 與 `verify-lazypack-embeds.py` 固定跳過 `local-examples/`，所以範例只留在私人主版本。

- 2026-10-10 晚 新增全域 skill `media-asset-kit`（v0.1.0，影音素材工具箱）與 LazyPack Item 53：Arry 的 Mac 跑不動 Item 50，改裝流程中任何電腦都能用的五個元件。`media_kit.py` 管 CC0 音效庫（58 檔）、人聲／伴奏分離（BS-RoFormer，`stems --fast`）、BreezyVoice 台灣腔配音（Mac 用 Python 3.12＋CPU，很慢）、Blender；`minimax_h3.py` 呼叫 MiniMax H3 雲端影片（先估價、`--yes` 才送、單次上限 US$2，可吃 Item 50 的鏡頭規格）。本機四個元件已裝在 `~/.local/share/agent-tools/media-asset-kit`；MiniMax 還沒有金鑰。`video-tool-evaluation` 55 → 60 route；`local-ai-short-film` 升 0.4.0；Items 26／27／29／30／50／51 內嵌同步。

- 2026-10-11 `code-animation-video` 升 0.2.0：沒有歌時改引導使用者在 Suno 網頁手動做歌（Suno 沒有官方 API，不接非官方 API），Item 51 重新內嵌。ElevenLabs：Arry 已替金鑰加開 Music Generation 與 User Read，但免費方案的音樂 API 回 402（需付費方案），兩次試做都未扣額度（0／10,000）。

- 2026-10-11 音樂生成：試做過程與現有方案整理在 `codex_symlink/knowledge/music-generation-options.md`（可用／要先處理／不可用三組）；`MEMORY.md` 協作偏好加一行：要做音樂時先讀這份、列方案讓 Arry 選。
- 2026-10-11 晚 Python：Homebrew 把預設 `python3` 換成 3.15，`python@3.14` 不再提供 `python3`，導致退回 macOS 內建 3.9（MCP 比對誤報 `codex:config-unreadable`）。已 `brew install python@3.15`，舊 3.14 的套件補裝到 3.15 使用者目錄（`onnxruntime` 尚無 3.15 版本，未裝）；`weekly-update-check.sh` 新增檢查：`python3` 不是 3.12 以上或缺 PyYAML 就報失敗。
- 2026-10-11 晚 `local-ai-short-film` 升 0.5.0，加入上游第四個 repo `shanshiba-workflow-colab`（`0bd9a71`）：跑不動 H3 的電腦 `install` 自動改裝 Colab 版＋Google Colab CLI（uv）；新子指令 `colab-ack`、`colab`（登入、H3 授權地區、花費 `--yes` 三道關卡）；`video-tool-evaluation` 新增 `gen-colab-ai-film`（60 → 61）；LazyPack Item 50 與 26／27／29／30／51／53 重新內嵌（`02f415c`、`f1d6e12`、`4f97458`）。Arry 的 Mac 已裝好、已登入 Colab CLI（icestone0128），已接受 H3 授權地區風險（`colab-ack` 2026-10-11 20:44）。Google AI Pro（5 TB，付費、非試用）附的 Colab 權益還沒推送到這個帳號：`colab check` 為 0 單元、Google One〈福利〉頁沒有 Colab。Arry 決定等推送，不買隨用隨付、不設提醒。10-09 裝的舊 32GB 版參考副本（`c7c706e`）已用不到，2026-10-11 移到垃圾桶；本機只留 Colab 版副本。
- 2026-10-11 晚 新增全域 skill `data-review-bridge`（0.1.0）與 LazyPack Item 54：上游 `mathruffian-dot/colab-qwen-review-bridge`（`7bb8f93`），讓 Colab（或本機 NVIDIA 16GB 以上）上的千問照 yes／no 標準批次審核文字、圖片、影片、錄音，Agent 只看編號與判定（不是影片生成工具）。Arry 的 Mac 已裝：工作資料夾 `~/colab-qwen-review-bridge`（不放 Google Drive），`RESULT reviewer=colab commit=7bb8f93 hook=ok tests=ok cli=ok login=yes`；上游 Claude hook 原本用 `python`、在 Mac 會默默失效，已改 `python3` 並實測會擋。還沒開過 Colab 機器。

## Next action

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

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。

## Last verified

2026-10-11 20:45 CST，Claude（Opus 5.5）：`python3` 3.15.0、`import yaml, tomllib, numpy, cv2` OK，MCP parity 三項 none；`local-ai-short-film` quick_validate／envelope VALID、相容性稽核 0、改寫比對 0 段達 40 字、`validate_tool_evaluation.py` 61/61；Mac 實裝 `RESULT mode=colab tier=colab commit=0bd9a71 cli=ok login=no`，之後 Arry 登入成功、`colab check` 0 單元、`colab-ack` 已記錄；`sync-lazypack-embeds.py` 46 identical／0 to change、knowledge 內嵌 11 identical、0 version pin；Item 50 隔離安裝 14 檔逐位元組一致並實跑得到相同 RESULT；懶人包與 Arry 助手鏡像 `diff -qr` 一致；`main` 與 `origin/main` 同步（`4f97458`）。尚未更新 Obsidian 專案駕駛艙（收工時做）。前一輪：
2026-10-11 00:35 CST，Claude（Opus 5.5）收工：ElevenLabs 金鑰權限已開，免費方案音樂 API 回 402、額度 0／10,000 未動；`code-animation-video` 0.2.0 quick_validate／envelope VALID、相容性 0、與課程比對 0 段達 40 字；`sync-lazypack-embeds.py` 0 to change、0 version pin；`MEMORY.md` 只多一行（與備份 diff 確認）。前一輪：
2026-10-10 21:10 CST，Claude（Opus 5.5）：`media-asset-kit` `quick_validate`／envelope VALID、相容性稽核 0、改寫比對 0 段達 40 字；`media_kit.py status` 四元件已安裝；人聲分離 15 秒片段 overlap 8／2 為 303／77 秒、兩軌相加與原曲誤差 -72dB；BreezyVoice 試念 4.23 秒（合成 319 秒），Groq 聽寫一字不差；`minimax_h3.py` 離線測試（估價、`--yes` 關卡、參數檢查、預算上限、鏡頭規格兩種模式）通過，未實際呼叫付費 API；下載函式的雜湊不符／續傳／重跑測試通過；`validate_tool_evaluation.py` 60/60；`sync-lazypack-embeds.py` 46 identical／0 to change、0 version pin、knowledge 內嵌 11 identical；Item 53 隔離安裝與主版本一致（`verify-lazypack-embeds` 7＋5 IDENTICAL）；懶人包鏡像 `diff -qr` 一致。新對話驗收（只讀 skill 的新 Agent）三題照規則處理、H3 停在估價未送出，依回報修正六處後重新驗證、重新同步（46 identical／0 to change、0 version pin）。途中 `.git/index` 消失，以 `git reset`（非 --hard）從 HEAD 重建，狀態正常。前一輪：
2026-10-10 19:05 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、`add` 不需要、parity 三項 none；`MEMORY.md` ≈ 1,348 tokens、clean；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 45 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；本次發現經 Arry 決定不寫入記憶；`main` 與 `origin/main` 同步。前一輪：
2026-10-10 18:55 CST，Claude（Opus 5.5）：`local-examples/` 40 檔逐一 sha256 與原檔一致（歌曲與歌詞也與 `~/Downloads` 原檔一致），三支 MP4 長度正確；Item 51 重新同步後 197KB、IDENTICAL=15、未嵌入任何範例檔、0 version pin；`code-animation-video` `quick_validate`／envelope VALID。前一輪：
2026-10-10 18:45 CST，Claude（Opus 5.5）：`ai-level-check`、`hyperframes-cli`、`hyperframes-registry`、`website-to-hyperframes` 的 `quick_validate`／envelope VALID，相容性稽核 findings=0；89 個 skill description 皆 ≤ 90 字元；`.env` 放假金鑰時 `snapshot --describe false` 不產生 Gemini 分析；`sync-lazypack-embeds.py` 0 to change、0 version pin、knowledge 內嵌 11 identical；懶人包與 Arry 助手鏡像 `diff -qr` 一致。前一輪：
2026-10-10 12:35 CST，Claude（Opus 5.5）：`code-animation-video` `quick_validate`／envelope VALID、description 59 字元、相容性稽核 0；7 支腳本皆可編譯、`--help` 正常；起始專案 `hyperframes check --at-transitions` 通過、`check_render` 0 錯誤 0 警告；`validate_tool_evaluation.py` self-test 55/55；用第二次驗收的聽寫檔重播，配錯檔案維持 36 句、新版本機聽寫 34 → 40 句、同段連跑兩次逐字相同；近乎空白偵測在舊成品抓到三處、起始專案 0 誤報；`sync-lazypack-embeds.py` 0 to change、Item 51 IDENTICAL=15＋5、0 version pin、knowledge 內嵌 11 identical；隔離安裝 20 檔一致；懶人包與 Arry 助手鏡像 `diff -qr` 一致。前一輪：
2026-10-09 20:25 CST，Claude（Opus 5.5）：skill 改名 `local-ai-short-film`（v0.3.0）、LazyPack 改為 `50-Local-AI-Short-Film-Skill-安裝.md`；`quick_validate`／envelope VALID、相容性稽核 0、改寫比對 0 段達 40 字；路線驗證 54/54；`sync-lazypack-embeds.py` 0 to change、Item 50 IDENTICAL=8＋5、0 version pin；隔離安裝一致且 Groq 挑音實跑成功；三個 Agent 入口只剩新名稱；懶人包與 Arry 助手鏡像 `diff -qr` 一致；本機參考副本搬到新位置並重跑 install（`mode=reference`、`c7c706e`）；兩則踩坑記憶依 Arry 決定移除（索引 74 則）。前一輪：
2026-10-09 20:15 CST，Claude（Opus 5.5）收工：`shanshiba-workflow` `quick_validate`／envelope VALID、相容性稽核 0、改寫比對三個上游皆 0 段達 40 字；硬體判斷用本機與 6 種模擬硬體測過；Groq 挑音以仿上游假工具資料夾實際呼叫 Groq 成功，金鑰錯誤／沒有金鑰／持續限速／網路斷線都改本機；`validate_tool_evaluation.py` 54/54、self-test 通過；`sync-lazypack-embeds.py` 43 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；Item 50 隔離安裝與主版本一致；懶人包與 Arry 助手鏡像 `diff -qr` 一致；新對話驗收 `detect` 判定參考副本、未下載模型（該回覆把 RTX 30／40／50 說成硬性需求，skill 實際只提醒）；兩則踩坑經 Arry 決定不寫入記憶（索引維持 74 則）。前一輪：
2026-10-04 08:15 CST，Claude（Opus 5.5）收工：每週更新 `--apply` 失敗步驟 0；`claude mcp list`、`codex mcp get`、`nlm setup list` 確認 `gemini-notebook-mcp`，Arry 確認 AntiGravity 實際列出 notebooks；chezmoi 收工 checkpoint clean、add 不需要；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 42 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；新增 T2 記憶一則並進 INDEX（共 73 則）。前一輪：
2026-10-03 14:15 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 42 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；Item 49 `verify-lazypack-embeds` IDENTICAL=58，實跑內嵌腳本與主版本一致；`deid` 以最新套件安裝 5 套測試 ALL GREEN；三個 installation repo 以 `gh repo view` 確認 PRIVATE。前一輪：
2026-10-01 18:15 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 41 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；doc-to-md 重建後 PDF／圖片轉換與 5 項 unittest 通過；voice-reply、voxcpm2-voice-cloner、video-tool-evaluation、cross-device-sync 四個 skill 驗證皆 VALID；新增 T2 記憶兩則並進 INDEX。前一輪：
2026-10-01 06:30 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；新增 T2 記憶兩則並進 INDEX；`main` 與 `origin/main` 同步。前一輪：
2026-10-01 01:40 CST，Claude（Opus 5.5）：`voice-reply` dry-run 四條路線正確（預設男／女聲不碰 Breeze、`--engine breeze`、`--breeze-profile Arry`）；Breeze 雲端克隆與公開聲音實際合成成功；模擬 Breeze 缺 key 時正確切到 VoxCPM2，CPU 模式實際產出音檔；`quick_validate` 與 `package_claude_skill.py validate` 皆 VALID；`verify-lazypack-embeds.py` IDENTICAL=5；`check-lazypack-version-pins.py` 0 pin；懶人包 `diff -qr` 一致。前一輪：
2026-09-29 23:25 UTC，Claude（雲端 session，無 chezmoi／Obsidian／Google Drive，本機檢查點安全略過）：Breeze Blue 草稿安裝器在乾淨 `CODEX_HOME` 跑完（`breeze-blue` 已裝，Python 3.10+ 自動尋找有效）；dry-run 路由各情境正確；`--list-breeze-voices` 只查 `voice_type=default`（用假的 SDK 驗證）；真實 API 呼叫因容器網路政策未驗證；`check-lazypack-version-pins.py` repo LazyPack 與草稿資料夾皆 0 pin。前一輪：
2026-09-27 12:12 CST，Codex Desktop：已確認排程仍 ACTIVE、project target 對應 `codex_installation`，工作目錄指向本 repo，提示第 9 條限制仍存在；App 卡片 API 未回傳提示全文。本次核對前 `main` 與 `origin/main` 同步且工作目錄乾淨。
前一輪：2026-09-27 09:40 CST，Claude（Opus 5.5）：`install_python_tools.sh` 重跑 EXIT=0；`verify_python_tools.py` 全部 OK（含 soffice）；限速模擬遇到 connection reset 後成功續傳且 SHA-256 一致；`sync-lazypack-embeds.py --dry-run` 41 identical／0 to change；`check-lazypack-version-pins.py` 0 pin；repo LazyPack 與 Obsidian 懶人包 `diff -qr` 一致；`claude mcp list` 的 google-workspace、notebooklm、obsidian 皆 Connected。前一輪：
2026-09-24 00:05 CST，Claude（Opus 5.5）：用 `--allow-scripts` 重裝 wrangler 無 blocked 警告；`verify-lazypack-embeds.py` netlify-deploy IDENTICAL=4；Arry 助手鏡像 `diff -qr` 通過。前一輪 2026-09-23 23:53：`npm install --help` 確認 `--allow-scripts` 存在於 npm 12.1.0；`weekly-update-check.sh` `bash -n` 通過；`sync-lazypack-embeds.py --dry-run` 41 identical／0 to change；`lazypack-knowledge-embeds.py` 11 identical；`check-lazypack-version-pins.py` 0 version pin(s)；`netlify-deploy` 驗證 VALID；repo LazyPack 與 Obsidian 懶人包 `diff -qr` 一致；工作區乾淨，`main` 與 `origin/main` 同步（最新 `abace64`）。
