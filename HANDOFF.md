# 專案交接

## Current state

- Repo：main，GitHub Private，與 origin 同步，遠端只剩 main。10-31 已改寫歷史，87d4d6b 之後的 commit SHA 全部換新，其他電腦或雲端 session 的舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，本 repo 無 Firebase Hosting 或 Netlify。
- 資安（10-31）：AntiGravity 審核 skills、LazyPack、repo，但歷史只掃最近 50 個 commit 的內容；Claude 補掃全部 370 個 commit、knowledge／記憶／備份／Obsidian、本機設定與 GitHub 設定。唯一發現是一個課程類字樣留在舊 HANDOFF 歷史，已由 Arry force push 清除，本機 reflog 與 gc 也清過，計數 0。報告放在 `100_Todo/archive/security-audit/`（不進 Git）。
- 本機備份已依 Arry 指示清空：`codex_symlink/backups/` 142 項與歷史 bundle 已移到垃圾桶，10-31 11:0x Arry 回報兩邊垃圾桶都已清空，永久刪除；之後的 B 級備份照常寫進這個資料夾。
- doc-to-md 1.7.0：文字／選用本機 OCR／VLM、逐頁混合 PDF 分流、看圖校對與安全打包，Item 18 內嵌 22 檔；18 項回歸與乾淨環境重建都通過，Windows 尚未實機驗證。手寫、直排、公式、複雜表格與孤立數字仍須看圖。
- 全域 skills 102 個、Codex 可見 97 項；描述無解析錯誤或截斷。Engineering Methods 27 個，個人專用 upstream-refresh 不進 LazyPack。三 Agent 原生入口均指向共享主版本。
- LazyPack 59 項：skills 內嵌 52 identical（10-31 Item 16 帶入清理腳本的非 UTF-8 修正）、knowledge 公開內嵌 12 identical、0 version pin，懶人包鏡像 `diff -qr` 一致。
- 機密掃描器停在第十一輪（10-30，Arry 同意收手）：回歸 385／385（bash 3.2／5.3、Python 3.15／3.9），對 gitea／django／mastodon 的語系檔誤擋大減且語系檔外沒有放掉命中；最後一輪只做本機實測。16 個 repo 的 hook 共用掃描器，新 clone 須各跑 install，私有記憶 repo 刻意不裝；禁止略過 hook。剩餘低度項目見〈Next action〉。
- Firestore：`codex-4e80b` 已部署 deny-all 規則（10-30 20:22），未登入讀寫 `wordcloud_words`／`test_collection` 實測 `PERMISSION_DENIED`。Jack 感恩餐會網站在 `trivial_matters_of_work/200_Reference/docs/live-word-cloud/`，用另一個專案 `live-wordcloud-89273`，不受影響；那裡的 `app.js` 第 6 行 Firebase 網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 唱詞歌（10-31）：`media-asset-kit` 0.2.0 `references/song-vocals.md`：有 Suno 用 Suno；沒有時不營利 YuE2（CC BY-NC）、要營利或不確定 ACE-Step 1.5 XL（MIT）；兩者都要裝好上游 runtime 的 NVIDIA，只有 Colab 目前不行，這台 Mac 沒實際生成過。`code-animation-video` 0.4.3、`聲音生成路由` #9 已連動；`video-tool-evaluation` 新增 `audio-song-generation`（62 → 63），既有核准的評估沿用、新影片要補這列。
- 聲音依共享路由；本機已移除 BreezyVoice／VoxCPM2，克隆只剩 Breeze Blue 雲端，機密文字不能用；Drama 3 雲端暫停不儲值。code-animation-video 0.4.2 曾有 51 秒獨立範例，真實 NVIDIA／ComfyUI H3 仍待設備；YouTube 字幕沿用共用 runtime 與 Node。
- 上游週一／三／五 06:00 的 Claude 排程與每週日工具更新維持原設定；首次來源比對已於 10-24 完成。Homebrew bash 是預設，系統 /bin/bash 仍為 3.2。此次復盤依 Arry 選擇只留專案紀錄，不新增跨專案記憶。
- 同步健康：chezmoi bootstrap 與 Python bridge 正常、source clean，沒有 add／update；必要 MCP 無缺漏、Codex 無重複 plugin 或 override。啟用 MCP 13 個（超過建議 10 個）；Firebase：10-31 11:19 在本 repo 執行 `firebase use codex-4e80b`，CLI 與 firebase-tools MCP 在本 repo 目錄都解析為 codex-4e80b；11:22 依 Arry 指示移除全域 `/` → live-wordcloud-89273 的對應：沒有 `.firebaserc` 的資料夾不再有預設專案，live-word-cloud 現址靠自己的 `.firebaserc` 仍解析為 live-wordcloud-89273。

## Next action

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 饒舌對決技能＋`template_battle`（新 skill，要 Suno 或 YuE2＋Ming，上游預設會用付費的 Image 2.5 畫圖）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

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

**Engineering Methods 上游追蹤（2026-10-31 排程，基線已升到 `a496f551`）；沒有新 skill、刪除或改名需要 Arry 決定，剩下全新 Agent 提的低度建議，遇到再修**：

- [ ] `setup-engineering-methods/references/issue-tracker-github.md`：舊版 `gh` 的 fallback 只寫 endpoint 名稱，可補完整 `repos/<owner>/<repo>/issues/<n>/…` 路徑與 `blockedBy` 的 jq 篩選寫法。
- [ ] `setup-engineering-methods/SKILL.md`：步驟 4 的清單補上 remote 設定與 `git mv` 改名兩項，並寫明「repo 連不到就停」在步驟 5 寫入之前。
- [ ] 同檔「suite 只找 `GLOSSARY.md`」與其他 skill 仍接受舊 `CONTEXT.md` 的說法不一致，擇一統一。
- [ ] GitLab tracker 的 `--linked-issues`／`--link-type` 與 `glab mr list -O json` 依上游、未實跑（本機沒有 glab）。

**外部教材週三上游追蹤（2026-10-31，基線已推進）；已整合資安清單 key 撤銷與到期日、部署選型小節、skill 相對路徑。以下兩項驗收兩次仍有中等問題，已還原、改成提案**：

- [ ] `agent-weekly-review` 加「Claude Code 原生自動記憶漏在共享層外」檢查：開場只讀 `MEMORY.md` 前 200 行或 25KB；要同時改驗收條件（四件→五件）、輸出格式加欄位、合併目的地指到 `memories/extensions/ad_hoc/notes/`＋`INDEX.md`。本機目前有 2 個專案的 `~/.claude/projects/*/memory/` 有檔案，`autoMemoryDirectory`／`autoMemoryEnabled` 都沒設；要不要設定或併回共享記憶由 Arry 決定（記憶路由變更）。
- [ ] `prompt-defense-baseline.md` §4.2 補「不要把殼程式整類寫進 Codex `forbidden`」：檢查方式要改成直接掃規則檔第一個詞是殼（含 `zsh`、`sh`、`.exe` 與絕對路徑、帶 `-lc`／`-Command`／`/c` 旗標）的規則，`codex execpolicy check` 單測會漏判；並說明 `arry-dangerous-rules` 區塊要改 `agent-guardrails.json` 再重套。本機 `default.rules` 目前沒有這類規則。

**機密掃描器停在第十一輪（2026-10-30，Arry 同意收手）；剩下的低度項目，遇到再修**：

- [ ] 漏擋：三段點號組成的值（`"Abc.Def.Ghi9"`）、只有字母的長 key（約 0.15%）、名稱是 `password`（非 passphrase）且值是不含數字的多字句、`ADMIN_PASSWORD_TYPE` 這類名稱配全字母值、含冒號或點號的 key（`tenant:prod:…`）、`locales/` 裡含點號的兩段式 key。
- [ ] 誤擋：gitea 測試資料的公開 WebAuthn credential ID、django `INTERNAL_RESET_SESSION_TOKEN = "_password_reset_token"`、分頁游標 base64、`"test@example.com"` 名稱與值成對、Django `IDENTIFIED BY "%(password)s"` 佔位字與 MySQL 說明註解。<!-- secret-scan: allow（這行是誤擋範例清單） -->
- [ ] 16 位 hex 的放行不分名稱（`set -x API_TOKEN 4aee18f83afdeb23` 會過）；1 MB 的超長單行約 15 秒（線性，不會卡死）。

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

Colab 測試仍等每月免費單元；其餘紀錄與同步無技術阻塞。Firebase 操作前仍先核對目標專案（本 repo 已指向 codex-4e80b）。

## Last verified

2026-10-31 11:2x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；唱詞歌路由：`media-asset-kit` 0.2.0、`code-animation-video` 0.4.3、`video-tool-evaluation` 63 route；三個 skill quick_validate VALID、相容性 0、上游重疊最高 5.4%、validator 63/63；全新 Agent 兩輪驗收選路全對、12 處說明缺口已修；skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致。

2026-10-31 10:4x CST，Claude（Arry 在場），device=Arrys-MacBook-Air.local；`local-ai-short-film` 0.9.0 角色台詞改照上游軟體預設，core-rules 第 159 行加例外（備份 `backups/core-rules.md.bak.20261031-100315` 與 `upstream-mathruffian-align.bak.*`）；skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致；全新 Agent 六輪驗收。

2026-10-31 07:3x CST，Claude 排程 upstream-refresh-mathruffian（補跑），device=Arrys-MacBook-Air.local；shanshiba-workflow 四版 → 10-29 最新，`local-ai-short-film` 0.8.2 整合；測試 11/11、validate／quick_validate／相容性 0、skills 內嵌 52 identical、0 version pin、懶人包鏡像一致；全新 Agent 兩輪驗收，第二輪通過。

2026-10-31 05:25 CST，Claude 排程 upstream-refresh-engineering，device=Arrys-MacBook-Air.local；`mattpocock/skills` 5beb35b→a496f55 改寫整合 11 個檔並升級 27 個 skill 基線；verify_suite 與 Item 40 隔離安裝 27 PASS、skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致；全新 Agent 兩輪驗收，第二輪全 PASS。

2026-10-31 05:05 CST，Claude，device=Arrys-MacBook-Air.local；收工：資安複核與歷史清除完成並驗證（遠端與本機計數 0、fsck 正常）、本機備份清空、新增 2 則 T2 記憶、LazyPack 與鏡像重新同步。

2026-10-31 03:05 CST，AntiGravity，device=Arrys-MacBook-Air；完成全域 Skills、LazyPack、Repo 工作目錄與 Git 歷史全方位資安審核（機密、A 級危險指令、提示注入、歷史 commit），確認無洩漏與注入風險；Repo 為 Private。

2026-10-30 23:58 CST，Claude，device=Arrys-MacBook-Air.local；依 Arry 指示收工：skills 內嵌 52 identical、knowledge 12 identical、0 version pin、懶人包與助手鏡像一致、Codex 可見 97 項 0 截斷；機密掃描器停在第十一輪，Firestore 規則已部署，兩條已合併的遠端分支已刪除。
