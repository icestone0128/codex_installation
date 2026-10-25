# 專案交接

## Current state

- Repo：main，GitHub Private；2026-10-25 Claude 的 9 筆 commit 已在 origin/main（最新 e2ada7b）。本輪由 Codex 補齊收工紀錄，沒有重做 Claude 的實作。GitHub Pages 未啟用；本 repo 無 Firebase Hosting 設定或 Netlify 連結；Dependabot alerts 已於 2026-10-24 開啟。
- 全域 skills：102 個，Codex 可見 97 項，description 最長 90 字元、無解析錯誤或截斷；三 Agent 原生入口均指向共享主版本。Engineering Methods 套件 27 個；個人專用 upstream-refresh 不進 LazyPack。
- LazyPack 59 項；本輪重跑得 52 組技能內嵌一致、12 組知識內嵌一致、0 version pin；Obsidian 懶人包與助手過濾鏡像均以 diff -qr 複驗一致。
- 2026-10-25 已清空先前低嚴重度待修，補上 npm view --json 陣列輸出說明、wizard 的 bash 3.2／5.3 補測、影片與簡報等既有技能修正。逐輪內容與證據保留在 Obsidian 工作紀錄。
- 機密掃描器完成第八輪；Claude 記錄回歸 317／317（bash 3.2／5.3、Python 3.15／3.9），全量 0 新增誤擋；最後一輪修正只做本機實測，尚未由全新 Agent 獨立複驗。本輪 Codex 只驗證同步與紀錄，未重跑該回歸。16 個 repo 的 hook 共用同一支掃描器；每個新 clone 仍須各跑 install，私有記憶 repo 刻意不裝。
- 掃描器已知限制：完全不含數字的隨機 key 可能被當成程式變數放行；不加引號、只有字母的短密碼不擋；password（非 passphrase）值含空白且全是單字時可能放行。三 Agent 已禁止略過 commit hook；Claude 任意位置都擋，Codex 只擋旗標在開頭的寫法，AntiGravity 靠共用規則。
- 聲音生成依 knowledge/聲音生成路由.md；一般 TTS 使用 voice-reply。這台 Mac 已移除 BreezyVoice／VoxCPM2，克隆只剩 Breeze Blue 雲端，失敗就停；機密文字不能用雲端克隆。Drama 3 雲端暫停（不儲值），本機伺服器僅假伺服器驗證；日後接續看 Item 37，舊草稿已移到垃圾桶。
- code-animation-video 0.4.2 曾由全新 Agent 做出 51 秒影片；h3_runner.py 尚未在真實 ComfyUI＋NVIDIA 生成。YouTube 字幕沿用共用 runtime 與 Node，不用 macOS 內建 Python 所帶的舊 yt_dlp。
- 上游追蹤：週一／三／五早上 06:00 的 Claude 排程分別處理 mathruffian、外部教材與 Engineering Methods；私有清單與來源登錄在共享 knowledge。2026-10-24 已完成首次 mathruffian 執行及外部教材整份比對，後續只看 diff。每週日工具更新入口維持既有腳本；Homebrew bash 為預設，系統 /bin/bash 仍是 3.2。
- 收工健康檢查：chezmoi bootstrap 正常、source clean，未執行 add 或 update；三 Agent 必要 MCP 無缺漏、Codex 無重複 plugin 或規則 override。啟用 MCP 11 個（超過建議 10 個）；Firebase MCP 作用中專案是另一專案，操作本 repo 時須明確指定 codex-4e80b（CLI 已確認 ACTIVE）。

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

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

Colab 測試仍等每月免費單元；其餘紀錄與同步無技術阻塞。Firebase MCP 作用中專案與本 repo 不同，任何 Firebase 操作都必須先核對目標。

## Last verified

2026-10-25 15:50 UTC+08:00，Codex，device=Arrys-MacBook-Air.local；依 Arry 指示代 Claude 補收工：核對今日 9 筆 commit 與遠端、更新交接／駕駛艙／Skills 索引；重跑技能與知識內嵌、版本鎖定、鏡像、skill 預算與 chezmoi checkpoint。未重跑機密掃描器 317 項回歸，亦未新增獨立驗收結論。

2026-10-25 15:30 CST，Claude，device=Arrys-MacBook-Air.local；機密掃描器第八輪：修掉第六、七輪複驗的 8 條中等（`bypass` 等一般單字、說明表格、npm `_auth`、陣列、介面文字誤擋；Cookie 字典、全形冒號、nodemailer `pass` 漏擋）與低度項目，readmoo 的 `pagination_key` 不再誤擋；回歸 317／317（bash 3.2／5.3、Python 3.15／3.9），repo、skills、標準函式庫全量 0 新增誤擋；這輪修正只做本機實測。

2026-10-25 12:55 CST，Claude，device=Arrys-MacBook-Air.local；機密掃描器第七輪：補空白分隔設定（setx、setenv、fish、launchctl、aws configure、gh secret）、Makefile `?=`、R `<-`、陣列、三引號、HCL heredoc、Markdown 表格、全小寫與非英文密碼名稱、auth tuple、PowerShell、meta、Cookie、npm `_auth`、Shopify／DigitalOcean／xAI／Stripe test／PuTTY；回歸 267／267（bash 3.2／5.3、Python 3.15／3.9），全量 0 誤擋。hook 裝到 15 個專案 repo。
