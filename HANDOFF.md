# 專案交接

## Current state

- Repo：main，GitHub Private，與 origin 同步。遠端只剩 main 與新雲端 session 的 `claude/funny-volta-4vej9b`（內容同 main）；Pages 未啟用，本 repo 無 Firebase Hosting 設定或 Netlify 連結。
- 資安掃描（10-31 03:05 AntiGravity）：完成全域 102 個 skills、LazyPack 69 檔、repo 工作區 113 檔的機密、A 級危險指令、提示注入與倉庫可見性審核；歷史部分只掃了 369 個 commit 訊息與最近 50 個 commit 的內容。0 個真實機密外洩、0 個違規 A 級危險指令、0 個未防護注入漏洞；GitHub 確認為 Private。Claude 同日複核：重掃全部 369 個 commit 內容（不跳過 allow 行），找到 87d4d6b（10-24）的 HANDOFF 曾寫入一個課程類私有字樣作為備份資料夾名，b33a5ee 已從檔案移除但仍留在歷史；其餘命中都是掃描器測試或誤擋範例。另查：agent 設定檔與 shell profile 無明文金鑰、`~/.codex/secrets` 為 700、Google Workspace MCP 只聽 127.0.0.1、5 個 Public repo 都是無自有 commit 的 fork、本 repo 無協作者／deploy key／webhook／Actions secret、hook 已安裝。原始報告在 `100_Todo/archive/security-audit/`（不進 Git）。
- doc-to-md 1.7.0：同一入口支援文字／選用本機 OCR／VLM、逐頁混合 PDF 分流、原文與註記分離、看圖校對紀錄及安全打包；主安裝指令已明列 --with-ocr。Item 18 完整內嵌 22 檔，含 8 支功能 Python、2 支測試、2 份依賴、兩平台安裝器與說明。
- 驗收：18 項回歸、繁中校準及混合 4 頁獨立 Agent 驗收通過；從 Item 18 重建的新 package／新 venv／新模型快取也通過 18 項測試，同一 4 頁樣本原始辨識結果與本機逐字相同。不是原樣執行兩平台 OS installer 的驗收；Windows 尚未實機驗證。
- OCR 邊界：稀疏數字誤判空白已修復，孤立數字仍可能辨識不到，會進需看圖關卡。手寫、直排、公式、複雜表格／多欄仍須看圖；不同 AI 或未來套件版本不保證逐字同結果。原始素材、頁圖和模型不進 Git。
- 全域 skills 102 個、Codex 可見 97 項；描述無解析錯誤或截斷。Engineering Methods 27 個，個人專用 upstream-refresh 不進 LazyPack。三 Agent 原生入口均指向共享主版本。
- LazyPack 59 項：skills 內嵌 52 identical、knowledge 公開內嵌 12 identical、0 version pin，懶人包與助手鏡像 `diff -qr` 一致（10-30 收工實跑）。
- 機密掃描器停在第十一輪（10-30，Arry 同意收手）：回歸 385／385（bash 3.2／5.3、Python 3.15／3.9），對 gitea／django／mastodon 的語系檔誤擋大減且語系檔外沒有放掉命中；最後一輪只做本機實測。16 個 repo 的 hook 共用掃描器，新 clone 須各跑 install，私有記憶 repo 刻意不裝；禁止略過 hook。剩餘低度項目見〈Next action〉。
- Firestore：`codex-4e80b` 已部署 deny-all 規則（10-30 20:22），未登入讀寫 `wordcloud_words`／`test_collection` 實測 `PERMISSION_DENIED`。Jack 感恩餐會網站在 `trivial_matters_of_work/200_Reference/docs/live-word-cloud/`，用另一個專案 `live-wordcloud-89273`，不受影響；那裡的 `app.js` 第 6 行 Firebase 網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 聲音依共享路由；本機已移除 BreezyVoice／VoxCPM2，克隆只剩 Breeze Blue 雲端，機密文字不能用；Drama 3 雲端暫停不儲值。code-animation-video 0.4.2 曾有 51 秒獨立範例，真實 NVIDIA／ComfyUI H3 仍待設備；YouTube 字幕沿用共用 runtime 與 Node。
- 上游週一／三／五 06:00 的 Claude 排程與每週日工具更新維持原設定；首次來源比對已於 10-24 完成。Homebrew bash 是預設，系統 /bin/bash 仍為 3.2。此次復盤依 Arry 選擇只留專案紀錄，不新增跨專案記憶。
- 同步健康：chezmoi bootstrap 與 Python bridge 正常、source clean，沒有 add／update；必要 MCP 無缺漏、Codex 無重複 plugin 或 override。啟用 MCP 13 個（超過建議 10 個）；Firebase MCP 作用中專案與本 repo 不同，操作須明確指定 codex-4e80b。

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

**Git 歷史私有字樣（2026-10-31 Claude 複核發現，低嚴重度，Arry 決定是否處理）**：87d4d6b 的 HANDOFF 曾寫入一個課程類字樣當備份資料夾名，現行檔案已移除，只剩歷史；repo 是 Private。要清掉得改寫全部歷史並 force push（A 級，只能 Arry 自己在終端機做）。已實測 `cross-device-sync/scripts/prepare-history-scrub.sh` 可產生只改這 2 處、369 個 commit、最新樹不變的重寫副本（規則檔一行：`<字樣>-integration<TAB>integration`，放 repo 外）。做之前先 commit 並 push 所有本機變更；force push 後要刪掉遠端 `claude/funny-volta-4vej9b`（仍帶舊歷史），各 clone 再 `git fetch` 對齊。同日也修了該腳本與 `scrub-history.pl` 遇到非 UTF-8 檔案會中止或改壞位元組的問題。

**機密掃描器停在第十一輪（2026-10-30，Arry 同意收手）；剩下的低度項目，遇到再修**：

- [ ] 漏擋：三段點號組成的值（`"Abc.Def.Ghi9"`）、只有字母的長 key（約 0.15%）、名稱是 `password`（非 passphrase）且值是不含數字的多字句、`ADMIN_PASSWORD_TYPE` 這類名稱配全字母值、含冒號或點號的 key（`tenant:prod:…`）、`locales/` 裡含點號的兩段式 key。
- [ ] 誤擋：gitea 測試資料的公開 WebAuthn credential ID、django `INTERNAL_RESET_SESSION_TOKEN = "_password_reset_token"`、分頁游標 base64、`"test@example.com"` 名稱與值成對、Django `IDENTIFIED BY "%(password)s"` 佔位字與 MySQL 說明註解。<!-- secret-scan: allow（這行是誤擋範例清單） -->
- [ ] 16 位 hex 的放行不分名稱（`set -x API_TOKEN 4aee18f83afdeb23` 會過）；1 MB 的超長單行約 15 秒（線性，不會卡死）。

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

Colab 測試仍等每月免費單元；其餘紀錄與同步無技術阻塞。Firebase MCP 作用中專案與本 repo 不同，任何 Firebase 操作都必須先核對目標。

## Last verified

2026-10-31 03:05 CST，AntiGravity，device=Arrys-MacBook-Air；完成全域 Skills、LazyPack、Repo 工作目錄與 Git 歷史全方位資安審核（機密、A 級危險指令、提示注入、歷史 commit），確認無洩漏與注入風險；Repo 為 Private。

2026-10-30 23:58 CST，Claude，device=Arrys-MacBook-Air.local；依 Arry 指示收工：skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致、Codex 可見 97 項 0 截斷；機密掃描器停在第十一輪，Firestore 規則已部署，兩條已合併的遠端分支已刪除。

2026-10-30 20:20 CST，Claude，device=Arrys-MacBook-Air.local；機密掃描器第十一輪：修掉第十輪複驗的 2 高 5 中（句子規則回溯爆炸、語系路徑太寬讓真密碼過、帶數字的 passphrase、點號名稱、翻譯複合字、佔位字接數字被欄位名放行、Rails 不加引號的翻譯）；回歸 385／385（bash 3.2／5.3、Python 3.15／3.9，含 40 項清單 3 秒內的時間上限）。真實專案對 e2ada7b：gitea 少 374、mastodon 少 214 筆，全在語系檔，語系檔以外 0 筆消失；這輪修正只做本機實測，依 Arry 同意的節奏停在這輪。另 pull 雲端 2 個 commit（`firestore.rules` 移除公開讀寫），20:22 已部署到 Firebase `codex-4e80b`，未登入讀寫 `wordcloud_words`／`test_collection` 實測回 `PERMISSION_DENIED`；Jack 感恩餐會網站用的是另一個專案 `live-wordcloud-89273`，不受影響。
