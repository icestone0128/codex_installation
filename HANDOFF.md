# 專案交接

## Current state

快照（2027-01-01 23:40 更新；各次經過在 Obsidian 駕駛艙與 `knowledge/upstream-sources.md`，舊版本文在 git）。待辦、不做的與只有本人能做的都在 `100_Todo/backlog.md`，這裡每項只留一行。

- **上游核對**：12-28 mathruffian、12-23 外部教材、12-25 Engineering Methods 到 `688f28b1`、12-27 vendor／extra 都做完並推送；12-28 留下的限制 12-29 凌晨全部補完並由沒參與的 Agent 驗收；程式判斷不了、要人看的列在 `100_Todo/backlog.md`〈已知限制〉。12-26 週六自我檢查 8 個技能做完，同日下午到晚上把留下的問題也修完；付費的 `minimax_h3.py`、`ai_video.py` 的真實 MiniMax 任務不測（2027-01-01 本人決定：要另外付錢的一律不做）。改這支程式會被外掛 `cc-plugin-privacy` 擋，做成腳本由 Arry 執行，不繞過。`mathruffian-dot/math-classroom-kit` 上游回 404，本機副本與 straight-a 的雲端共用副本停在 `0323847`、照舊可查，兩份可能是僅存的，不要刪（watch 檔、`knowledge/REPOS.md` 已註記）。外部教材上游預告 12-24 後再出正式版，下週三多半又有大改。
- **影片**：`code-animation-video` 0.12.9（合成音效 49 種，`sfx_synth.py list`）、`video-processing-automation` 1.4.0、`video-creation-automation` 交片前都要過 `check_render.py`（提早停、缺畫格、閃白閃黑、沒聲音就擋）。影音六個技能重跑時，手改過的檔先改名成 `<檔名>.before-<時間>` 留著（12-29）；`video-creation-automation` 的短片 A／B／C、長片 A1／A2／B／C 風格 12-29 重新量測更新。`local-ai-short-film` 0.29.1 重念台詞會保留付費的原始聲音。`muse-video` 0.3.5（LazyPack Item 69）與 `google-flow-video` 0.5.5 共用專用視窗；Muse 登入的是 Arry 平常用的帳號，拍片一律開副聊天室。試拍成功的一鏡放在 `100_Todo/archive/影片試拍/`（不進 git）。Meta 的 Muse 官方文件（規格、提示詞指南、條款）每週一自動比對。
- **換模型**：`cross-device-sync/scripts/switch-agent-model.py`（12-23 新增），三個 Agent 通用，見 Next action。
- **Repo 與 LazyPack**：main，GitHub Public（12-13 起；12-13 改寫全部歷史，那之前文件裡的 SHA 都是舊的）。LazyPack 74 份序號文件（01-01 新增 70–74），版本寫死 0（01-01 23:35 重跑）。全域技能 107 個（`skill_hygiene.py` errors 0）。01-01 第二批已推送（`90ec8b1`、`19bf392`）；之後還有技能在改，內嵌、鏡像與 Obsidian 技能表要等收工同步時重驗，現在不算一致。repo 明寫保留所有權利（`77c7288`）。
- **Claude 模型**：12-23 起 Opus 5.5 全部換成 Opus 5.6，思考強度不變（互動 high、`claude -p` 與排程 xhigh；Arry 指示）。已改 core-rules〈跨環境與腳本執行一致性規範〉第 4 點、Mac mini 的 `~/.claude/settings.json`、5 個排程、`math-practice-kit` 0.7.6，以及 7 個專案 repo 的程式、測試與說明；MacBook Air 也已由 Arry 改好（12-23 23:39 Arry 回報）。CLI 2.1.352 用 5.6 時 stderr 會多一行 `unrecognized_model`，不影響結果。
- **排程**（都在 Claude，每個排程自己設 Opus 5.6、effort xhigh，不吃互動預設）：週一 mathruffian、週三外部教材、週五 Engineering Methods、週六技能自我檢查、週日每週更新接 vendor／extra 上游核對，五個都在清晨 4:00～4:11 之間開始（12-23 查 App 實際設定）；2027-01-01 起五個都會寫執行紀錄，另加每日日記 `daily-diary`（每天 05:30 寫前一天，App 實際約 05:40；01-01 22:16 實跑一次，已有日記時不覆蓋）。每次都深度核對、有變更就 commit 並推送；提案、未實跑與低度問題當輪做完，只有 `upstream-refresh/references/auto-execute.md` 第 4 節的留給 Arry。
- **收工流程**：`shutdown-sync` 有第 10a 步清理與第 10b 步接手其他 Agent 已完成的工作（12-13 起）。
- **安全防線**：Claude 與 Codex 的第二層危險指令 hook 都管清空檔案、`git clean` 與改寫歷史，兩台都已信任（`GUARDRAILS_RESULT=ok`）；AntiGravity 用共用 hook `arry-guardrails`；deid 讀檔 hook 三個 Agent 都已註冊（含 Claude、AntiGravity 的 MCP）；機密掃描 `commit_secret_scan.py` 是共用 commit hook。2027-01-01：新增「遞迴刪除到保護位置」類別（保護清單 47 項）；Claude 與 Codex 兩台都已套用並信任，AntiGravity 兩台啟用本機留存版；略過權限檢查模式下 hook 照樣擋（23:23 本人在終端機實測）；hook 逾時或當掉時 Claude、AntiGravity 會放行（已知行為，見 `agent-guardrails.md`）。推送前檢查先記錄兩週（約 01-15 看）、紅旗詞計數四週（約 01-29 看）。兩台的 AntiGravity 遠端控制是本人刻意開啟，檢查看到不提醒。
- **Drive 上的 git**：`startup-sync/scripts/git_index_guard.py` 會處理停在 `.lock` 檔名的 git 檔與雲端硬碟副本（`X N`、`X (N)`，`FETCH_HEAD` 副本移到隔離區）。兩台不要同時在同一個 repo 跑 git（12-19 晚上同時提交，`.git` 三度出現副本；12-20 Air 10:11 跑 `git status` 留下的舊 index 晚兩個多小時才同步到 Mac mini，蓋掉 10:22 的修正，12:47 再用 `git read-tree HEAD` 重建）。
- **出卷與練習（12-28）**：`mock-exam-builder` 0.15.1 有逐題診斷、多人盲解、A／B 卷比較、教師複核頁，還有離線自習頁、答題卡與適性練習；練習紀錄接 `learning-diagnosis` 0.4.1，會影響下一份補強卷。題本修掉多種印錯（矩陣印成行列式、`3/4²`、配合題左欄、是非題括號），舊卷重排會看到的變化在該技能 `references/upgrade-notes.md`。題庫的題目圖與文字 12-29 全部可從官方試題本重建、逐欄逐圖相同；題型卡難度標籤照現行切點；學測藍圖比例照官方五年、會考照官方三年資料（12-29 Arry 決定）。改前備份在 `codex_symlink/backups/` 的 `question-bank-crops*`、`card-labels*`、`analysis-advice*`。
- **技能現況重點**：deid 0.8.10（12-27：0.8.9 起圖片與掃描 PDF 的外文姓名、長截圖、寬截圖、寫法特別的號碼都會塗；0.8.10 起名單與表格〔Word、PowerPoint、圖片、掃描 PDF、文字〕看「姓名」欄的位置，卡號後面接到期日也抓得到，成績表不再當成卡號。用更早的版本處理過名單、圖片，或一次丟好幾個檔的，要再看一遍）；聽寫 `--speakers auto` 數不出人數時停下、不上傳；voice-reply 0.7.9；media-asset-kit 0.37.1 有三個素材庫（音效庫 3,553 個，含 uisfx 的 936 個介面音效），清單在 `knowledge/<sfx|bgm|broll>-library/CATALOG.md`；同一台電腦可以平行收素材，兩台不要同時收；video-tool-evaluation 0.4.5 必填 78 列；report-page 0.3.4。個人風格主版本 `knowledge/arry-personal-style.yaml`（v4.9）；影片 Type 04 指名風格 A／B／C 就整支照該風格。
- **聲音**：路由只寫在 `knowledge/聲音生成路由.md`。Mac mini 開 Ming（`ask_ref`）、BreezyVoice 關、VoxCPM2 不用；MacBook Air 關 Ming、BreezyVoice、VoxCPM2。12-27 晚上起旁白與克隆都把 Fish Audio 接在 Breeze Blue 前（voice-reply 0.8.1，預設免費模型 `s3-pro-free`；Arry 的 Fish 私人克隆已建，23:20 試聽確認採用；要關掉這一站在 `engines.json` 把 `fish` 設成 `{"enabled": false}`）；Air 12-27 也選好旁白聲音（女詩涵 Shihan、男承翰 Chenghan），兩句都實際合成過。ElevenLabs 女 Anna Su、男 Juin 免費方案 API 叫不到（402）。Edge 男聲 YunJhe 12-19 起會被微軟端隨機斷線，voice-reply 0.7.9 改成換寫法重試後大多會成功（12-27）。唱詞歌走 Kie.ai 的 Suno API（Mac mini 有金鑰，每次 12 點；12-27 Arry 儲值後餘 1,068 點、不會過期，先留著，要做歌或影片時先報點數、同意才送），路由在 `media-asset-kit` 的 `references/song-vocals.md`〈選哪一條〉。台灣腔聲音收藏在 `knowledge/arry-voice-profiles/tw-refs/`。
- **MacBook Air**（M2、8 GB）：MCP 開關與 Mac mini 一致；素材庫四組金鑰已搬過去；deid matcher 與防護規則 12-19 補齊；12-20 起有自己的每週排程 `weekly-update-check-air`（Claude，週日 08:00，只更新本機工具：不改雲端硬碟上的檔、不 commit、不跑上游整合，上游新版交給 Mac mini 那輪）；12-20 08:47 首輪 `--apply` 失敗 0、警告 3（Edge 男聲、HyperFrames 上游新版〔Mac mini 已整合〕、nlm 用的 Python 被換〔12:44 Arry 跑 `nlm login --check`，登入有效〕）；12-27 深夜重裝 doc-to-md 1.10.6 與 deid 0.8.10，音效庫 3,553 個同步完（`sfxlib verify` 0 個問題）。
- **雲端與帳號**：Firestore `codex-4e80b` deny-all（本 repo `firebase use codex-4e80b`，firebase-tools 16 起要 Node 22 以上）；`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域（未確認）。Supabase MCP 三個 Agent 唯讀連通；Google Flow 用專用 Chrome 設定檔（本機埠 9334）；nlm 用 protected 模式（每週更新換了 Python 後要本人按一次鑰匙圈）；Colab 相關一律不測、不再詢問（2027-01-01 本人決定）。
- **Linux 測試虛擬機**：已移除（2027-01-01 Arry 決定 Linux 與 Windows 一律不實測；`testbox` 與 Lima 都已移除，不要重建）。
- **資料層**：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉）；`codex_symlink` 不在 Git，舊版靠 `backups/`（保留 7 天）與 LazyPack 的 Git 紀錄；Claude 自動記憶已關閉。
- **本機整合**：Excalidraw 遠端 MCP、Heptabase Explainer Studio CLI 已接三個 Agent（Item 02）；`antigravity-cli` 納入每週更新。
- **不測與視為通過（2027-01-01 本人決定）**：Windows、Linux、iPad／iPhone 實機、Colab、要另外付錢的項目一律不測；要人耳人眼判斷的記「本人指示視為通過」；Muse、Flow 的新功能隨真實案子驗。逐項在 `100_Todo/backlog.md`〈依本人決定不做或不測〉。

## Next action

- **今晚（2027-01-01）的狀態**：外部教材全查與 48 項決定都已提交並推送（`90ec8b1`、`19bf392`；經過在 `knowledge/upstream-sources.md`〈2026-12-30 週三外部教材群組〉，報告在 `100_Todo/archive/上游深度核對/20261229-course/`，不進 git）。真實素材實測做了八組（報告在 `100_Todo/drafts/實測-20270101/`），找到的問題由修正組在改，23:20 時 12 個技能還在修改中（影片六個、`deid`、`cross-device-sync`、`motion-craft`、`muse-video`、`google-flow-video`、`hyperframes-cli`）。
- **接著要做（Agent）**：① 修正組做完後，由沒參與修改的 Agent 獨立複驗；② 套用 `queue-from-hb` 的一筆（影片規劃時一併問個人風格檔裡還沒決定的事）；③ 跑 LazyPack 同步與比對（`tool-integration-workflow` 0.4.2、`voice-reply` 0.9.1 已改，對應的安裝包內嵌還沒同步）、版本寫死檢查、commit 與推送；④ 01-02 清晨後看五個排程的執行紀錄（`~/.local/share/agent-tools/schedule-runs/`，五個都跑過要到 01-08）。細項：`100_Todo/backlog.md`〈進行中與等時間或條件的〉。
- **只有 Arry 本人能做的**：Claude CLI 登入 2027-01-16 03:45 到期前重新登入、兩步驟驗證方式（每月資安體檢時再提）、外接硬碟系統備份（已擱置），`live-wordcloud-89273` 網頁 apiKey 的網域限制（01-01 已給步驟，等他回報）：`100_Todo/backlog.md`〈只有 Arry 本人能做〉。
- **交付變嚴，舊專案第一次會被擋**：成片沒量測、字幕沒過閘門、直接算圖到成品資料夾都會停下，訊息會說缺哪一步；剪輯單、音效設定、分鏡檔不認得的欄位會停下（自訂欄位改成底線開頭）。
- **外部教材全查留下的**（低項、B 級分類、動畫另審、防護已知缺口等）由修正組與另外兩位代理處理：`100_Todo/backlog.md`〈外部教材全查留下的〉。12-30 之後的上游新變更也在那一輪處理，沒做完的由週三排程接。
- **clasp 登入**：Mac mini 12-29 已換成 Arry 自己的 OAuth 用戶端（Personal、Desktop app），內建用戶端 2027-03-01 停用不影響這台。MacBook Air 不用 clasp（2027-01-01 23:30 本人決定，結案）。Mac mini 的登入或用戶端半年沒用會失效，要重新登入。
- **12-29 Arry 決定**：會考藍圖照官方難易比例（`mock-exam-builder` 0.15.0，113～115 年；學測同日已照做）。
- **12-29 Arry 決定**：個人風格與品牌設定照最近三支影片的重測修正（`arry-personal-style.yaml` v5.2：短片字幕改白底框逐字變深、大數字襯線粗體、語速每秒 5～6 字；長片語速每秒 5～6 字、只交中文字幕檔；Type 01–03 沒重測、不動）。樣片四支在 `100_Todo/archive/影片風格重測/20261229/samples/personal-*.mp4`（不進 git）；個人風格片不再精修（2027-01-01 本人決定），主版本現在是 v6.0。
- **12-28 mathruffian 已自動決定**（要改請說，下一輪不重問；各報告〈已自動決定〉有完整清單）：
  - 出卷：新檢查預設只提醒；補強卷依弱點出題，分科比例只提醒（另一個選項：照官方比例，排不進去的弱點略過）；兩位以上盲解是選用（另一個選項：會考、學測必做）。
  - 自習頁：填充寫法完全相同才自動算對，其他自己核對（另一個選項：程式判等值）；同一天同一題只算第一次；超過 3 小時沒碰就不算用時；不做班級分析與本機教師服務（另一個選項：照上游做）。
  - 簡報檢查：訊息裡 7 位以上的數字與密碼一律遮掉，正常的長數字也看不到值（另一個選項：只遮認得出的電話與卡號）；數字和規格不同只提醒（另一個選項：擋，會誤擋圖片裡的算式）。
  - 圖像簡報：整頁換字卻沒重畫才擋，部分不同只提醒；寬度不到 640 像素擋、1280 以下提醒。
  - 資訊圖：成品和來源 SVG 對不上就擋，別的工具匯出時加 `--other-exporter`（另一個選項：一律只提醒）；整台電腦同時最多開 2 個 Chrome。
  - Flow／Muse：交片前一定要過 `film_check.py` 並由你簽核；停格、忽亮忽暗、來回抖、糊邊、偏色只提醒（另一個選項：擋）。配樂版要用 `film --deliver <檔>` 量真正要交的檔。
  - 考卷字母：數字緊貼單位字母（`3m`、`300g`）沒有變數證據就當單位排正體，要斜體寫 `\mathit{m}`（另一個選項：預設當變數）。
  - 臺語教材（LazyPack 35）：整句用意傳、不用單詞接音；停用會送公開服務的自動生圖；拿掉亂數的發音評分；上游內建課綱條文不採用。
- **12-27 週日已自動決定**（要改請說，下一輪不重問）：
  - voice-reply：Edge 出聲前斷線時，同一句多加一個空白再送（存檔最多四次；直接播放時串流和改寫整檔各四次），字、聲音、引擎順序都不變（另一個選項：男聲改用別的聲音，或原樣重送）。
  - 疊層檢查：不透明的卡片或圖片蓋住臉（CLI 要到 20% 才報）連續兩格就擋，和字壓臉同一個標準（另一個選項：只提醒）。
  - doc-to-md：一行裡有沒讀到的筆畫就標「請檢查」（另一個選項：整頁「需看圖」）；由右到左的文字只標記、請人看圖（另一個選項：自己重排字序，或加裝阿拉伯文模型）。
  - deid（0.8.10）：看位置認出、但沒把握的名字只換那一格並請人確認（另一個選項：全文替換，位置看錯時普通的詞會整份變代號）；沒寫「信用卡」又切成兩碼或三碼一段的卡號不收（另一個選項：收，成績表會大量誤換）；很淡的大字底下是照片時只提醒不塗（另一個選項：塗，照片會整張變黑）。
  - deid（0.8.9）：讀不出的字寧可多塗整行（另一個選項：放寬，會多漏外文姓名）；塗黑後再讀才找到的個資，塗掉後輸出並提醒從頭看一遍（另一個選項：像以前整份拒絕）；多頁 TIFF 與字太小的圖拒絕輸出（另一個選項：能塗多少塗多少）。
  - nlm：`NOTEBOOKLM_ALLOWED_FILE_DIRS` 只寫成選用、沒加進三個 adapter（另一個選項：現在就加，限定可上傳的資料夾）；上傳預覽的路徑和你同意過的檔案相同就直接確認（另一個選項：每個檔案再問一次）。
  - HyperFrames 剪片頭：CLI 0.10.76 起 `timeline trim --start` 正確（12-27 傍晚用 0.10.78 逐格驗過），技能已改教這個；`timeline delete` 只留給釘在 0.10.75 以下的專案。剪完再搬片段時，GSAP 動畫不會跟著搬，要自己改（寫在 `hyperframes-cli`）。
- **12-26 深夜 Arry 決定的**（下一輪不重問）：經 Kie.ai 生的歌公開、營利都可以用，授權未確認、風險由 Arry 承擔；規則與程式只註明、不擋。依據在 `knowledge/music-generation-options.md` 同日紀錄；上游核對時不要拿掉這段註明（`knowledge/upstream-sources.md` 同日）。
- **12-26 深夜留下的三件都有結論**（2027-01-01）：39 種新合成音效記「本人指示視為通過」，聽到不像再調；Kie 局部重唱與 Seedance 不測、Suno 官方 MCP 不接（要另外付錢的一律不做）。
- **MacBook Air**：下次在那台開對話時，由那台的 Agent 做兩件：跑 `snapshot-data-layer.sh --verify`（12-27 那份快照跑超過 300 秒被停，是否完整沒確認；再逾時就在 `weekly-update-check.conf` 調高 `CHECK_TIMEOUT`）、套用 01-01 的讀金鑰防護到那台的 Claude 設定。Fish 旁白音質記視為通過；Fish 克隆與 Kie 金鑰等那台真的要用時再做。
  - 週日 08:00 的 `weekly-update-check-air` 會先用掉每週復盤提醒，所以當天在那台開工不會再問（12-28 決定維持 08:00）；Mac mini 開工照常會問。
- **12-26 下午到晚上的修正已自動決定**（要改請說，下一輪不重問；全部修完並推送到 `d8e0b54`，經過在 Obsidian 駕駛艙，各技能剩下的少見限制在 `100_Todo/archive/技能自我檢查/20261226/` 各報告文末；週一 mathruffian 那輪不用再做兩個簡報技能）：
  - `soil-general-deck`：當次點名要用 Codex 的 Presentations 外掛時，先說明內容會上傳、同意才用（另一個選項：一律不用）。
  - 圖像簡報規格檔：`重點 #1 光`、`3.10`、`NO`、`#1 重點` 沒加引號只提醒不擋（另一個選項：擋，但有些是刻意寫的，也會誤擋 `#待補`）。
  - 靈魂框架：整份只認一種主寫法、整段只有 emoji 算沒有內容（另一個選項：看到段落名就算，但少寫一段會漏掉）。
  - 圖卡計畫：整段樣板要在圍欄外另寫一句說明才放行（另一個選項：一律放行，但沒填的計畫會混過去）。
  - 生圖：引擎正常結束後留下的背景程序不去停（另一個選項：一律停，但 `agy` 可能共用背景伺服器）。
  - 雲端影片：片子和紀錄對不上時當成看不出來、不自動重做，要重做就刪掉 `clip.mp4`（另一個選項：照舊紀錄判斷，但可能重複付費）。`landing-page` 三種新提醒都只提醒不擋。
- **12-26 自我檢查已自動決定**（要改請說，下一輪不重問；完整清單在 `100_Todo/archive/技能自我檢查/20261226/` 各報告〈已自動決定〉）：
  - 檢查程式共同原則：只有確定錯的才擋，推測的只提醒，並以改之前的版本當底線（另一個選項：一律擋，正常內容會被誤擋）。用在 `landing-page` 的 `check_page.py`、圖卡計畫驗證器、NotebookLM 框架與 YAML 檢查。
  - `image-generator`：參考圖超過 5 張、`--shape` 與 `--size` 方向相反、任務資料夾有確認紀錄、正式圖（`assets/images/`）卻沒加 `--approval`，都停下（另一個選項：只警告）；圖畫好卻存不進去用新的結束碼 5、不叫人換引擎。
  - `gemini-free-api`：免費層的內容會被用來改善 Google 產品，個資不走免費層；圖片、PDF、Office 檔不掃金鑰。
  - `pdf`：表單文字被切掉算錯誤，白字白底與最後一頁只剩頁首算警告。`obsidian-weekly`：週一到週三跑的算上一週，週四起算本週並提醒上週缺（另一個選項：只有週一算上週）。
  - `presentation-workflow`：Codex 健檢簡報一律本機轉圖，不用 Presentations 外掛（另一個選項：用外掛，但簡報可能上傳雲端）。
  - `media-asset-kit`：`film.json` 的 `commercial` 看不出真假就停下問；`remove` 一律要完整編號；等鎖 30 秒就放棄不寫。
  - 金鑰掃描認得 Google 新式 `AQ.` 金鑰（後段要含數字才算）；共用格式清單不做，各支各自維護（另一個選項：抽成一份共用檔）。
- **`muse-video` 還沒試過的功能**（接續前一支、多張參考圖、聲音樣本、直式、長句與多人對白、用影片編號修改、環境音門檻校正）：隨真實案子驗（2027-01-01 本人決定），第一次用到先做一鏡、結果寫回 `references/prompting.md`；每一鏡都要先問。
- **12-25 Engineering Methods 已自動決定**（要改請說，下一輪不重問）：
  - `wizard`：看不懂的設定檔一律不動，列進結尾清單請人改，精靈繼續往下走（另一個選項：停下來）；同檔有沒加引號的 `V=it's` 時仍可寫別的變數（另一個選項：整個檔不動）；macOS 上超過 1000 位元組的隱藏輸入拒收、改走檔案（另一個選項：改終端機模式，Backspace 會失效）。
  - GitLab MR 留言預設不開討論串（另一個選項：照上游開，專案要求全部解決時會擋住合併）；本機票檔做完寫 `Status: resolved`（另一個選項：另用 `done`）。
  - `handoff` 機密掃描改成腳本、只印行號；下午起表格與「密碼是 xxx」也抓，只看標籤後第一個值像不像密碼（另一個選項：不抓，誤報更少）。
- **12-23 外部教材已自動決定**（要改請說，下一輪不重問）：
  - 成片量測：畫面和聲音差超過 0.5 秒、缺畫格 0.5 秒以上、不到 0.09 秒的全黑全白都擋；轉場旁的閃白、來源本來就缺的只警告（另一個選項：一律擋）。`explainer_build.py` 沒寫 `reads` 只警告（另一個選項：擋下，舊專案會不能重跑）。
  - 字幕：連續 3 段更像隔壁段、或一成以上改到認不出來就擋；真人校稿 183 份裡會誤擋 3 份，用 `--no-text-check` 放行（另一個選項：只警告）。Groq 逐字時間重疊 1 秒內自動夾齊，超過才擋（另一個選項：一律擋，Groq 全部過不了）。確認表重跑時內容不同就改名保留舊檔（另一個選項：停下來問）。
  - 混音：配樂預設淡出 1 秒；人聲比畫面長時保留到講完、只警告；響度目標不在 −70 到 −5 就停。長片沒有配樂也先調到 −14 LUFS 再往下做。
  - 影片製作：臉高超過畫面三分之一不再推近（暫定值）；安全區沿用三平台交集，不採上游較寬的數字；風格 B、C 的配樂差距取原本範圍內的 21、23 dB。
  - 外掛與遠端：AntiGravity 的常駐遠端與外掛匯入，Agent 一律不代開、不代裝。
  - 疊層關卡（`frame_check.py`）：滿版橫條、底板、柔邊漸層本身不算出界，只看上面的字；底板上認不出來的單一符號只警告（另一個選項：擋，會誤殺箭頭與圖示）；標誌放在外面要用 `--allow` 列出來。HyperFrames 專案裡不透明的卡片蓋住臉 12-27 起由 `overlay_check.py --hf-check` 擋；半透明面板 CLI 仍量不到，要抽格看。
  - 逐字稿：可疑句只加記號、不刪；兩人輪流講同一句短話，第四次起才標。純文字稿接行時分不清是不是同一個詞就空一格（另一個選項：黏起來，會改掉數字）。
- **換模型改用腳本**（Arry 12-23 19:00 指示，已完成）：說「把 X 換成 Y」時照 `cross-device-sync/references/switch-agent-model.md` 做。真實檔案的副本完整彩排過（25 個檔改、核對、還原），**還沒在正式檔案上實際換過一次**。第一次用時，先看 `plan` 列出的 `DIRTY`／`REPO`：12-23 19:50 時只剩 `tech_job_n_talk_subtitles` 有未提交的修改；`gpt_to_notion`、`readmoo_exporter` 的 git 紀錄已修好（備份在本機 `~/.local/share/agent-tools/git-repair-backup/20261223-194925`）。`readmoo_exporter` 當時另一台電腦還在執行，要等它做完再換。
- **12-21 mathruffian 留給 Arry 的**：沒有要你提供或決定的。① 驗收查到一筆舊的出處字樣（`video-creation-automation` 的課堂操作卡寫了工作坊與學校名稱，12-21 前就已推上公開 repo）：本輪已改成「外部教材」並重嵌 LazyPack 30；git 歷史裡的舊版要清得改寫歷史並強制推送，屬 A 級，任何 Agent 都不做；2027-01-01 23:30 本人決定不清（現行檔已乾淨），結案、不再提。② 略過 4 項要真實環境才能驗的測試，已加進 `100_Todo/backlog.md`〈依本人決定不做或不測〉。
- **12-21 mathruffian 已自動決定**（要改請說，下一輪不重問）：
  - `math-classroom-kit` 上游 404：保留追蹤與 baseline，每週列 `error`、教材檢查照跑（另一個選項：移出追蹤清單）。`math-concept-page` 的 `sync`：一次刪超過 20 個且超過 5% 的檔要加 `--allow-deletions`（另一個選項：不設門檻）；沒有終端機時呼叫端自己設的 askpass 照用（另一個選項：一律關掉）；單步逾時 240 秒。
  - `soil-image-deck`：沒有 fontconfig 時轉檔字型一律判 `UNVERIFIED`（另一個選項：用 fontTools 讀字型檔核對，下輪接著做）；baked 每頁畫進圖的字超過 20 個算錯誤（另一個選項：只警告）；`output_mode` 必填；數值寫 null 當成沒寫；`--output` 只收一般 `.pptx` 檔，舊檔移到 `_prev/`。
  - `soil-motion-deck`：公開 NOTICE 不加 SOIL 方法的人名（另一個選項：照上游加）；靜音版算圖帶 `--fps 30`；Keynote 檢查只認「新出現、名稱相符、未存檔、投影片數相符」的那份（另一個選項：只看名稱）；失敗的複本改名 `.incomplete-<時間>` 留著不刪。
  - SOIL 簡報：範本範例值改用「【填入】」記號，範本原句比對只用在 `learning_task`、`core_point`、`speaker_only`（另一個選項：保留「填入」開頭加允許清單）；中日文字型判定是名稱清單或 fc-list 任一命中；`portability` 只收 `single_file`／`online`；一般 `<a href>` 不算互動控制項。
  - 影片：雲端短於 4 秒擋下、本機 runner 只警告（另一個選項：一律擋）；提示詞過期看內容雜湊，舊專案沒紀錄時 `--keep-edits` 要 `--only` 點名才收；下載過又刪掉 `clip.mp4` 的照常重送；ComfyUI 參考 runner 不加進 `video-tool-evaluation` 必評路線（加了舊評估檔會過不了）。
- **12-21 上午已自動決定**（要改請說）：
  - `soil-html-deck`：APG 寫法要有靜態證據（屬性或頁內 script），完全沒有 script 的可聚焦 listbox 仍報錯（另一個選項：可聚焦就放行）；combobox 的彈出只認 listbox／menu（用 grid、tree 當彈出會被擋）。
  - `soil-image-deck`：讀字型檔的家族名收 Windows、Mac Roman、Unicode 平台（另一個選項：只收 Windows 平台）。`soil-motion-deck`：`keynote_check.py --timeout` 小於 25 秒直接拒絕；Ctrl-C 也只關自己認定的那份文件。
  - 影片：MiniMax 送出結果不明改用結束碼 7（還在跑維持 5），送出前先記 `submitting`；本機 h3local 失敗留下的片也改名 `clip.failed-…`。
  - 數學 sync：拿掉第一版的「同程序群組孤兒清理」（會誤殺不相干程序；另一個選項：保留但只限看過的程序）；`--state` 指定別的登錄表時也照樣守預設登錄表的副本。
  - `work_note_organization` 的字型檢查：`ALLOW_EA_MISMATCH=1` 只放行已報出不一致的簡報，完全沒寫字型、佈景主題又空白的中文簡報照舊 FAIL；`rerender_build.py` 預設照轉並把換字的檔列進報告（另一個選項：遇到就停，加 `--stop-on-ea-mismatch`）。
- **12-20 已自動決定**（要改請說，下一輪不重問）：
  - 收 HyperFrames 社群技能 `agent-wrapped` 成全域技能（另一個選項：不收，只列在 `video-tool-evaluation`）；不加必評 route（加了舊評估檔會過不了）。
  - agent-wrapped：點名哪個 App 或原版外觀就算〈個人風格優先序〉第 ① 順位、沒點名先問（另一個選項：在 core-rules 的「不適用」清單加 agent-wrapped，要你同意）；主題沒有的中文字型照第 ② 順位用個人風格檔的內文字型；在專案裡做時成品放 `100_Todo/projects/`，不在專案才放 `~/Movies/Agent-Wrapped/`（另一個選項：一律放 Movies）；`sdk-` 開頭的對話與非 human 訊息不算提示；Codex 資料庫沒開著時用 `immutable=1`、只剩 `-wal` 時 256 MB 以下先複製到暫存讀（另一個選項：一律就地讀，會留邊檔）；`--source` 指到 `~/.claude` 時請改指 `projects`，不自動往下讀。
  - HyperFrames：不收上游 `skills/.claude-plugin/plugin.json`（會改 launcher 的釘版）；usage 同意只在你點名看用量時問；`cloud.md` 保留上游「200 MB」原句另加本機註記（實際 2 GiB）。
  - code-animation-video：`hf render`、`make_pilot.py` 看到略過專案外檔案（含「引用沒能全部檢查」）就以 3 結束並把成片改名 `.incomplete`（另一個選項：只警告）；包裝不放行 `--include-outside-files`。
  - doc-to-md：讀不出字的外文只標出、不加 `--lang` 換模型；混合頁一律需看圖；行首尾或行中有空缺標 `gap-in-line`，信心高時最多「請檢查」（項目符號清單也可能被標）；網址拒收、不代下載；`file://其他主機` 拒收。
  - LazyPack 版本檢查：檔名型測試檔裡的範例版本、媒體與字型的內容定址雜湊算「不在規則範圍」，不改 `AGENTS.md` 的「例外只有五類」（另一個選項：在 AGENTS.md 補一行指向檢查程式的說明）；舊有限制：用 Python 串列寫的 `pip install` 仍抓不到。
  - weekly-update-check 0.6.3：同一輪 node 有升級時，npm 大版本跳動只比對上一份報告，不重讀說明。
  - video-creation-automation：常設同意只涵蓋它講到的（通常是推近與移位），去背、別人的臉、未成年人仍要本片同意，和 video-spec-builder 對齊（12-19 那則「給另一個對話」已處理）。
  - speak-human-tw：未改改寫規則，不跑 42 條評測。
- **12-19 留下的三件**：① Codex 的 waki 排程：`automation.toml` 仍是 12-19 12:17 那一版，排程 12-26 05:59 照常跑過；App 畫面不看（2027-01-01 23:30 本人決定），結案。② 每週更新後留下的舊版 uv Python：不清，維持現狀。③ future-coach 只寫在技能裡的個人細節：不搬進記憶檔。（②③ 2027-01-01 23:31 本人決定，結案。）
- **12-19 selfcheck 已自動決定**（要改請說，下一輪不重問）：weekly-update-check 維持 `--greedy`、`:latest` 的 cask 報告寫「已重新安裝」（另一個選項：改 `--greedy-auto-updates`）；`--apply` 沒有設定檔就拒跑、設定檔不能改 `MODE`／`QUICK`／`IFS`；整批升級失敗才重查落後清單；說話者門檻改成每人 ≥ max(1 秒, min(總時間×3%, 30 秒))（另一個選項：原本的 10 秒且 3%）；探測失敗（含代碼 7、0 人）一律停下；MacWhisper 有 `--no-speakers` 就帶上、`MACWHISPER_DISABLE=1` 可整個停用；router 被停時把訊號轉給引擎本身、引擎留在 router 的程序群組；deid 的 `find` 往下走 8 層／2 萬個項目、超過就擋，hook 3 秒時間預算超過就擋，Office 圖片算「沒檢查」（結束碼 3）；waki-brain 匯入暫存放在 `{{SYNC_ROOT}}/.waki-brain-import-*`、`recovered-*` 備份不參與輪替、改檔名接著真正任務的句子不自動路由；media-asset-kit Ming 換字照上游「拼音含聲調逐字相同」才算念對、vc_swap 一律在 vcswap venv 以 `-I` 執行、付費上游工具（img25、sd25_shot、kie_suno、suno_replace）一律擋；`vt_upscale.swift` 維持舊 API（新 API 只有 macOS 27）。
- **12-19 上午後續修正已自動決定**（要改請說，下一輪不重問）：
  - deid `requirements-ner.txt` 加 `tokenizers<1` 相容上限。原因是 1.0 拿掉了 `Tokenizer.encode` 與字元位置；1.0 以前照樣自動升最新版，比照 AGENTS.md 的相容上限例外，版本寫死檢查是 0。另一個選項：改寫 `detect_ner.py` 的位置對應，就不需要上限。
  - deid 10 碼市話只收 02、04 開頭。另一個選項：任何區碼都收，但座號接學號會被換掉。
  - 號碼外面多包一層國碼時，保留原本的命中（國碼留在原文）。
  - hook 比對原檔名不分大小寫。
  - voice-reply 已開始出聲後，15 秒沒有新音訊、也沒有結束訊號，就判 `stalled`。
  - weekly-update-check 的時間上限：版本 60 秒、狀態 120 秒、檢查與重啟 300 秒、安裝 1800 秒、`claude mcp list` 120 秒。
  - waki-brain 的鎖與本機 ID 放在 `${AGENT_DATA_HOME:-~/.local/share/agent-tools}`（資料夾 700）。
- **12-19 下午「能做的全部執行」已自動決定**（要改請說，下一輪不重問）：
  - weekly-update-check 0.6.2：沒有 owner（或 owner 是空的）的 `takeover`，要同時符合下面全部條件才清：超過 600 秒沒動、整把鎖的那次執行已不在、`ps` 能用、這台沒有別的同名腳本在跑；判斷不了照舊擋。另一個選項：門檻 1 小時。
  - waki-brain：沒標 UTF-8 旗標的名稱，照嚴格 UTF-8 讀得通才收，讀不通的外層與巢狀一律拒收；Unicode Cf／Zl／Zp 字元與空檔名一律拒收。
  - deid 0.8.3：
    - 「ID」後面的小寫證號，檢查碼正確的照換。
    - 9 碼的 `07 1120012` 照換。
    - 二次檢查照舊回報 `item_09_12345678`。
    - 前面有電話語境時，不套用小數、版本號、識別碼這三種排除。
    - 括號區碼的市話信心值調成 0.85，讓殘留閘門也查。
    - 舊式居留證看檢查碼，第二碼只收 A～D。
  - deid hook：看起來是 JSON、卻讀不懂的 `Arguments` 字串，整段當文字判斷。
  - video-spec-builder：裁切寫「依…常設同意」時，前面一定要有主體；出現「以外、撤回、撤銷、取消、失效、不」就擋。檢查程式不另外認「常設同意」這個詞。
- **12-19 傍晚「全部接著做」已自動決定**（要改請說，下一輪不重問）：
  - deid：人名要 2–4 字、常見姓氏開頭、不含狀態字（已、中、見、附…），英文要像「名＋姓」，地址要有路街與市縣區，純數字至少 6 碼，才會往同一批別的檔推；不符合的維持閘門拒絕（含「陳中和」這類含「中」的真名，請補名冊）。「陳老師」這種姓加稱謂會推。只有一個字的值不推。
  - deid：輸出先寫 `x_去識別化.txt.deid-pending`，整批確定才改正式名稱、才印「處理完成」；之前中斷的殘留只提醒、不自動刪。同一個檔在同一批放兩次只處理一次。同一支電話有多種寫法時，哪些檔被拒可能隨順序不同（不外洩）。
  - Claude hook：註冊 `git_clean`、`git_history` 兩族全部子類；Codex 19:51 Arry 選「Codex 也加」，已改成同一份清單。`--fail-open` 的解析補救最多 0.8 秒；長旗標任何長度的縮寫都算（`git push --f` 這種有歧義的 git 本來就會拒絕）。
  - report-page：`--record` 遇到元素變少預設拒寫，要 `--accept-fewer`；伺服器拒收「記錄前就開著」的分頁存檔（409）；唯讀檔與有硬連結的檔拒寫。
  - 版本檢查：「相容上限」只放行套件下載與 release 網址，而且前後 8 行內要寫出哪一版起拿掉；LazyPack 其他 Item 裡「以 CLI x.y.z 確認」的查證紀錄（21 行）屬審查紀錄例外，不加全域規則。
  - HyperFrames 說明裡的 `add` 範例一律帶 `--no-clipboard`；`catalog --human-friendly` 安裝時一定寫剪貼簿、沒有選項能關，已註明。
- **2026-12-14 至 12-18 的「已自動決定」六節**（12-14 mathruffian、12-14 晚上、12-16、12-18、12-18 下午、12-18 晚上）已逐字移到 `100_Todo/archive/交接檔舊紀錄/20270101-已自動決定-12-14至12-18.md`；是決定紀錄，不是待辦，要改請說。
- **要 Arry 拍板或本人做的測試驗證：一律略過、不再詢問**（Arry 12-18 22:18 指示）：等實作出問題時再決定。原本在這裡的 13 則（Colab、Google Flow、實機觸控、真實素材、評測終判、帳戶後台核對等）原文移到 `100_Todo/backlog.md`〈依本人決定不做或不測〉；排程也照 `upstream-refresh/references/auto-execute.md` 第 4 節，不再把這類項目寫進這裡。
- **ElevenLabs `api-default` 備用路線已拿掉**（Default 聲音 2026-12-31 停用；2027-01-01 23:31 本人決定不再備用）：`knowledge/聲音生成路由.md` 與 `voice-reply` 0.9.1 已改，詢問時不再列這個選項。
- **金鑰**：kie 只有 Mac mini 有（12-26 建）；minimax、runpod、notion token 都不建（2027-01-01 本人決定；前兩個屬要另外付錢的項目）。
- **`find_images.py` 有沒有個人信箱（Arry 12-19 回「先不要」，不主動再提）**：12-18 子代理讀 `code-animation-video/scripts/find_images.py` 時被隱私外掛擋下，理由是檔內有帳號 email；這支有內嵌在公開的 Item 51。沒有換方法去讀；Arry 之後要確認時，只數出現次數、不印內容。
- **Claude CLI 登入 2027-01-16 03:45（台北）到期**（Mac mini；12-18 22:08 Arry 在終端機跑 `claude auth login` 重新登入，`claude auth status` 查到）：到期前請 Arry 自己再登入一次；排程與 `claude -p` 互調會用到。
- **Engineering Methods 舊注意事項**：implement-spec 的主 checkout 路徑與續跑規則（12-12）只以單元測試與真 pytest 報告驗證過，第一次實際用 `$implement-spec` 跑多票 spec 時要特別留意；research-worker 換電腦要跑 `research/scripts/install_agent_types.py`（加 MCP 後也要重跑）。
- **12-12 外部教材提案**：兩步驟驗證方式留到每月資安體檢時再提（本人一節）；金鑰掃描命中的那一筆（`~/.claude.json`）01-01 查明是誤報，結案。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，12-27 沒問到（提醒被 Air 的排程用掉），下次週日在 Mac mini 開工時再提醒（Air 不會提醒，要 Arry 自己提），建議一次跑完、涵蓋 11-01 起。

## Blockers

沒有阻塞。Colab 不再算阻塞（2027-01-01 本人決定一律不測、不再詢問）；Firebase 操作前仍先核對目標專案。`ENDPOINT_OVERRIDE` 不再算阻塞：12-13 查到 Claude 桌面 App 帶入的 `ANTHROPIC_BASE_URL` 是官方位址，Arry 也讓 MacBook Air 的 `~/.zshenv` 設同一個值，12-16 起官方位址改印 `ENDPOINT_OK`、不算警告，兩台實跑都是 `none`（MacBook Air 12-27 確認），之後只要出現 `warn=` 就要查。

## Last verified

- 2027-01-01 23:40，Claude Code，device=Mac-mini：逐行盤點本檔與 `100_Todo/backlog.md` 共 162 列，每一列都有結論（盤點表在當次暫存區，結論已寫回兩個檔）。當場查的：`git log` 最新 `19bf392`、工作區在這次修改前是乾淨的；LazyPack 序號文件 74 份、版本寫死 0；`skill_hygiene.py` 107 個技能 errors 0；`tool-integration-workflow` 0.4.2 測試 76 項、`voice-reply` 0.9.1 測試 354 項都 0 失敗；`claude auth status` 到期時間；排程執行紀錄只有 `daily-diary` 一筆。沒驗的：LazyPack 內嵌與鏡像一致性（還有技能在改）、另一台電腦的狀態、今晚修正組的修改（待獨立複驗）。
- 上一次完整驗證：2026-12-29 08:45（12-28 留下的限制全部做完並由沒參與修改的 Agent 驗收）。
