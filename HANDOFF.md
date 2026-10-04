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

## Next action

1. 看 10/4 08:00 一次性排程 `item34-resume-check-20261004` 的回報；當天每週更新 Item 34 已成功，預期無事。
2. 決定 `claude_installation`、`antigravity_installation` 文件裡指向本 repo 的連結要不要改（repo 改私人後外人打不開）。
3. 做影片前先用小樣本驗證 FFmpeg 9 的字幕燒錄、`loudnorm` 與 `sidechaincompress`。

## Blockers

沒有技術阻塞。

## Last verified

2026-10-04 08:15 CST，Claude（Opus 5.5）收工：每週更新 `--apply` 失敗步驟 0；`claude mcp list`、`codex mcp get`、`nlm setup list` 確認 `gemini-notebook-mcp`，Arry 確認 AntiGravity 實際列出 notebooks；chezmoi 收工 checkpoint clean、add 不需要；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 42 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；新增 T2 記憶一則並進 INDEX（共 73 則）。前一輪：
2026-10-03 14:15 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 42 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；Item 49 `verify-lazypack-embeds` IDENTICAL=58，實跑內嵌腳本與主版本一致；`deid` 以最新套件安裝 5 套測試 ALL GREEN；三個 installation repo 以 `gh repo view` 確認 PRIVATE。前一輪：
2026-10-01 18:15 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 41 identical／0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；懶人包鏡像 `diff -qr` 一致；doc-to-md 重建後 PDF／圖片轉換與 5 項 unittest 通過；voice-reply、voxcpm2-voice-cloner、video-tool-evaluation、cross-device-sync 四個 skill 驗證皆 VALID；新增 T2 記憶兩則並進 INDEX。前一輪：
2026-10-01 06:30 CST，Claude（Opus 5.5）收工：chezmoi 收工 checkpoint clean、parity 三項 none；Arry 助手鏡像 `diff -qr` 通過；`sync-lazypack-embeds.py` 0 to change、`lazypack-knowledge-embeds.py` 11 identical、0 version pin；新增 T2 記憶兩則並進 INDEX；`main` 與 `origin/main` 同步。前一輪：
2026-10-01 01:40 CST，Claude（Opus 5.5）：`voice-reply` dry-run 四條路線正確（預設男／女聲不碰 Breeze、`--engine breeze`、`--breeze-profile Arry`）；Breeze 雲端克隆與公開聲音實際合成成功；模擬 Breeze 缺 key 時正確切到 VoxCPM2，CPU 模式實際產出音檔；`quick_validate` 與 `package_claude_skill.py validate` 皆 VALID；`verify-lazypack-embeds.py` IDENTICAL=5；`check-lazypack-version-pins.py` 0 pin；懶人包 `diff -qr` 一致。前一輪：
2026-09-29 23:25 UTC，Claude（雲端 session，無 chezmoi／Obsidian／Google Drive，本機檢查點安全略過）：Breeze Blue 草稿安裝器在乾淨 `CODEX_HOME` 跑完（`breeze-blue` 已裝，Python 3.10+ 自動尋找有效）；dry-run 路由各情境正確；`--list-breeze-voices` 只查 `voice_type=default`（用假的 SDK 驗證）；真實 API 呼叫因容器網路政策未驗證；`check-lazypack-version-pins.py` repo LazyPack 與草稿資料夾皆 0 pin。前一輪：
2026-09-27 12:12 CST，Codex Desktop：已確認排程仍 ACTIVE、project target 對應 `codex_installation`，工作目錄指向本 repo，提示第 9 條限制仍存在；App 卡片 API 未回傳提示全文。本次核對前 `main` 與 `origin/main` 同步且工作目錄乾淨。
前一輪：2026-09-27 09:40 CST，Claude（Opus 5.5）：`install_python_tools.sh` 重跑 EXIT=0；`verify_python_tools.py` 全部 OK（含 soffice）；限速模擬遇到 connection reset 後成功續傳且 SHA-256 一致；`sync-lazypack-embeds.py --dry-run` 41 identical／0 to change；`check-lazypack-version-pins.py` 0 pin；repo LazyPack 與 Obsidian 懶人包 `diff -qr` 一致；`claude mcp list` 的 google-workspace、notebooklm、obsidian 皆 Connected。前一輪：
2026-09-24 00:05 CST，Claude（Opus 5.5）：用 `--allow-scripts` 重裝 wrangler 無 blocked 警告；`verify-lazypack-embeds.py` netlify-deploy IDENTICAL=4；Arry 助手鏡像 `diff -qr` 通過。前一輪 2026-09-23 23:53：`npm install --help` 確認 `--allow-scripts` 存在於 npm 12.1.0；`weekly-update-check.sh` `bash -n` 通過；`sync-lazypack-embeds.py --dry-run` 41 identical／0 to change；`lazypack-knowledge-embeds.py` 11 identical；`check-lazypack-version-pins.py` 0 version pin(s)；`netlify-deploy` 驗證 VALID；repo LazyPack 與 Obsidian 懶人包 `diff -qr` 一致；工作區乾淨，`main` 與 `origin/main` 同步（最新 `abace64`）。
