# 專案交接

## Current state

快照（2026-12-27 晚上更新；各次經過在 Obsidian 駕駛艙與 `knowledge/upstream-sources.md`，舊版本文在 git）。

- **上游核對**：12-21 mathruffian、12-23 外部教材、12-25 Engineering Methods 到 `688f28b1`、12-27 vendor／extra 都做完並推送，沒有未收完的項目。12-26 週六自我檢查 8 個技能做完，同日下午到晚上把留下的問題也修完；付費的 `minimax_h3.py`、`ai_video.py` 只剩真的 MiniMax 任務沒驗（要先有金鑰；第一次先送一鏡）。改這支程式會被外掛 `cc-plugin-privacy` 擋，做成腳本由 Arry 執行，不繞過。`mathruffian-dot/math-classroom-kit` 上游回 404，本機副本與 straight-a 的雲端共用副本停在 `0323847`、照舊可查，兩份可能是僅存的，不要刪（watch 檔、`knowledge/REPOS.md` 已註記）。外部教材上游預告 12-24 後再出正式版，下週三多半又有大改。
- **影片**：`code-animation-video` 0.12.0（合成音效 49 種，`sfx_synth.py list`）、`video-processing-automation` 1.3.7、`video-creation-automation` 交片前都要過 `check_render.py`（提早停、缺畫格、閃白閃黑、沒聲音就擋）。`muse-video` 0.2.0（LazyPack Item 69）與 `google-flow-video` 0.3.1 共用專用視窗；Muse 登入的是 Arry 平常用的帳號，拍片一律開副聊天室。試拍成功的一鏡放在 `100_Todo/archive/影片試拍/`（不進 git）。Meta 的 Muse 官方文件（規格、提示詞指南、條款）每週一自動比對。
- **換模型**：`cross-device-sync/scripts/switch-agent-model.py`（12-23 新增），三個 Agent 通用，見 Next action。
- **Repo 與 LazyPack**：main，GitHub Public（12-13 起；12-13 改寫全部歷史，那之前文件裡的 SHA 都是舊的）。LazyPack 69 份序號文件，內嵌 `0 to change`、版本寫死 0、knowledge 內嵌 12 個一致、懶人包鏡像一致。全域技能 103 個（含必裝 `pdf`、`playwright`），Obsidian〈全域 Skills 同步〉技能表 100 列已對齊。
- **Claude 模型**：12-23 起 Opus 5.5 全部換成 Opus 5.6，思考強度不變（互動 high、`claude -p` 與排程 xhigh；Arry 指示）。已改 core-rules〈跨環境與腳本執行一致性規範〉第 4 點、Mac mini 的 `~/.claude/settings.json`、5 個排程、`math-practice-kit` 0.7.6，以及 7 個專案 repo 的程式、測試與說明；MacBook Air 也已由 Arry 改好（12-23 23:39 Arry 回報）。CLI 2.1.352 用 5.6 時 stderr 會多一行 `unrecognized_model`，不影響結果。
- **排程**（都在 Claude，每個排程自己設 Opus 5.6、effort xhigh，不吃互動預設）：週一 mathruffian、週三外部教材、週五 Engineering Methods、週六技能自我檢查、週日每週更新接 vendor／extra 上游核對，五個都在清晨 4:00～4:11 之間開始（12-23 查 App 實際設定）。每次都深度核對、有變更就 commit 並推送；提案、未實跑與低度問題當輪做完，只有 `upstream-refresh/references/auto-execute.md` 第 4 節的留給 Arry。
- **收工流程**：`shutdown-sync` 有第 10a 步清理與第 10b 步接手其他 Agent 已完成的工作（12-13 起）。
- **安全防線**：Claude 與 Codex 的第二層危險指令 hook 都管清空檔案、`git clean` 與改寫歷史，兩台都已信任（`GUARDRAILS_RESULT=ok`）；AntiGravity 用共用 hook `arry-guardrails`；deid 讀檔 hook 三個 Agent 都已註冊（含 Claude、AntiGravity 的 MCP）；機密掃描 `commit_secret_scan.py` 是共用 commit hook。
- **Drive 上的 git**：`startup-sync/scripts/git_index_guard.py` 會處理停在 `.lock` 檔名的 git 檔與雲端硬碟副本（`X N`、`X (N)`，`FETCH_HEAD` 副本移到隔離區）。兩台不要同時在同一個 repo 跑 git（12-19 晚上同時提交，`.git` 三度出現副本；12-20 Air 10:11 跑 `git status` 留下的舊 index 晚兩個多小時才同步到 Mac mini，蓋掉 10:22 的修正，12:47 再用 `git read-tree HEAD` 重建）。
- **技能現況重點**：deid 0.8.10（12-27：0.8.9 起圖片與掃描 PDF 的外文姓名、長截圖、寬截圖、寫法特別的號碼都會塗；0.8.10 起名單與表格〔Word、PowerPoint、圖片、掃描 PDF、文字〕看「姓名」欄的位置，卡號後面接到期日也抓得到，成績表不再當成卡號。用更早的版本處理過名單、圖片，或一次丟好幾個檔的，要再看一遍）；聽寫 `--speakers auto` 數不出人數時停下、不上傳；voice-reply 0.7.9；media-asset-kit 0.37.1 有三個素材庫（音效庫 3,553 個，含 uisfx 的 936 個介面音效），清單在 `knowledge/<sfx|bgm|broll>-library/CATALOG.md`；同一台電腦可以平行收素材，兩台不要同時收；video-tool-evaluation 0.4.5 必填 78 列；report-page 0.3.4。個人風格主版本 `knowledge/arry-personal-style.yaml`（v4.9）；影片 Type 04 指名風格 A／B／C 就整支照該風格。
- **聲音**：路由只寫在 `knowledge/聲音生成路由.md`。Mac mini 開 Ming（`ask_ref`）、BreezyVoice 關、VoxCPM2 不用；MacBook Air 關 Ming、BreezyVoice、VoxCPM2。12-27 晚上起旁白與克隆都把 Fish Audio 接在 Breeze Blue 前（voice-reply 0.8.1，預設免費模型 `s3-pro-free`；Arry 的 Fish 私人克隆已建）；Air 要有 Fish 金鑰與選好的聲音才會用到，否則照舊從 Breeze Blue 起跑。ElevenLabs 女 Anna Su、男 Juin 免費方案 API 叫不到（402）。Edge 男聲 YunJhe 12-19 起會被微軟端隨機斷線，voice-reply 0.7.9 改成換寫法重試後大多會成功（12-27）。唱詞歌走 Kie.ai 的 Suno API（Mac mini 有金鑰，每次 12 點；12-27 Arry 儲值後餘 1,068 點、不會過期，先留著，要做歌或影片時先報點數、同意才送），路由在 `media-asset-kit` 的 `references/song-vocals.md`〈選哪一條〉。台灣腔聲音收藏在 `knowledge/arry-voice-profiles/tw-refs/`。
- **MacBook Air**（M2、8 GB）：MCP 開關與 Mac mini 一致；素材庫四組金鑰已搬過去；deid matcher 與防護規則 12-19 補齊；12-20 起有自己的每週排程 `weekly-update-check-air`（Claude，週日 08:00，只更新本機工具：不改雲端硬碟上的檔、不 commit、不跑上游整合，上游新版交給 Mac mini 那輪）；12-20 08:47 首輪 `--apply` 失敗 0、警告 3（Edge 男聲、HyperFrames 上游新版〔Mac mini 已整合〕、nlm 用的 Python 被換〔12:44 Arry 跑 `nlm login --check`，登入有效〕），doc-to-md 1.10.4 已部署到這台。
- **雲端與帳號**：Firestore `codex-4e80b` deny-all（本 repo `firebase use codex-4e80b`，firebase-tools 16 起要 Node 22 以上）；`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域（未確認）。Supabase MCP 三個 Agent 唯讀連通；Google Flow 用專用 Chrome 設定檔（本機埠 9334）；nlm 用 protected 模式（每週更新換了 Python 後要本人按一次鑰匙圈）；Colab 免費單元一直是 0。
- **Linux 測試虛擬機**（12-25 裝，只在 Mac mini）：Lima 的 `testbox`（Ubuntu 24.04，內含本機 GitLab CE），平常關著；用法在 `upstream-refresh/references/functional-smoke.md`〈2026-12-25 下午補的實跑〉與 `knowledge/我的工具清單.md`。
- **資料層**：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉）；`codex_symlink` 不在 Git，舊版靠 `backups/`（保留 7 天）與 LazyPack 的 Git 紀錄；Claude 自動記憶已關閉。
- **本機整合**：Excalidraw 遠端 MCP、Heptabase Explainer Studio CLI 已接三個 Agent（Item 02）；`antigravity-cli` 納入每週更新。
- **未實測（等真實環境）**：audio-to-md、doc-to-md 選檔視窗從 Finder 真滑鼠拖拉；兩個技能的 Windows `.bat`／`.ps1`；其餘略過的測試在 `100_Todo/backlog.md`〈略過的測試驗證（12-18）〉。

## Next action

- **12-27 週日已自動決定**（要改請說，下一輪不重問）：
  - voice-reply：Edge 出聲前斷線時，同一句多加一個空白再送（存檔最多四次；直接播放時串流和改寫整檔各四次），字、聲音、引擎順序都不變（另一個選項：男聲改用別的聲音，或原樣重送）。
  - 疊層檢查：不透明的卡片或圖片蓋住臉（CLI 要到 20% 才報）連續兩格就擋，和字壓臉同一個標準（另一個選項：只提醒）。
  - doc-to-md：一行裡有沒讀到的筆畫就標「請檢查」（另一個選項：整頁「需看圖」）；由右到左的文字只標記、請人看圖（另一個選項：自己重排字序，或加裝阿拉伯文模型）。
  - deid（0.8.10）：看位置認出、但沒把握的名字只換那一格並請人確認（另一個選項：全文替換，位置看錯時普通的詞會整份變代號）；沒寫「信用卡」又切成兩碼或三碼一段的卡號不收（另一個選項：收，成績表會大量誤換）；很淡的大字底下是照片時只提醒不塗（另一個選項：塗，照片會整張變黑）。
  - deid（0.8.9）：讀不出的字寧可多塗整行（另一個選項：放寬，會多漏外文姓名）；塗黑後再讀才找到的個資，塗掉後輸出並提醒從頭看一遍（另一個選項：像以前整份拒絕）；多頁 TIFF 與字太小的圖拒絕輸出（另一個選項：能塗多少塗多少）。
  - nlm：`NOTEBOOKLM_ALLOWED_FILE_DIRS` 只寫成選用、沒加進三個 adapter（另一個選項：現在就加，限定可上傳的資料夾）；上傳預覽的路徑和你同意過的檔案相同就直接確認（另一個選項：每個檔案再問一次）。
  - HyperFrames 剪片頭：CLI 0.10.76 起 `timeline trim --start` 正確（12-27 傍晚用 0.10.78 逐格驗過），技能已改教這個；`timeline delete` 只留給釘在 0.10.75 以下的專案。剪完再搬片段時，GSAP 動畫不會跟著搬，要自己改（寫在 `hyperframes-cli`）。
- **12-26 深夜 Arry 決定的**（下一輪不重問）：經 Kie.ai 生的歌公開、營利都可以用，授權未確認、風險由 Arry 承擔；規則與程式只註明、不擋。依據在 `knowledge/music-generation-options.md` 同日紀錄；上游核對時不要拿掉這段註明（`knowledge/upstream-sources.md` 同日）。
- **12-26 深夜留下、還沒驗的**：
  - 39 種新合成音效（`code-animation-video/scripts/sfx_extra.py`）只量測、看過頻譜，沒有人聽過；第一次用到時請 Arry 聽，不像就調。
  - Kie.ai 只實跑過整首生成；局部重唱（`kie_suno.py replace`）與 Seedance 影片還沒送過，第一次用先報點數。
  - Suno 官方 MCP（`https://api.suno.com/mcp`）查到了、還沒接；Arry 要接時由他登入，先測能不能下載。
- **Fish 聲音**：Arry 的 Fish 克隆 12-27 23:20 試聽確認「像，就用這個」，順序不變、不重問。旁白的詩涵、承翰（免費模型）試聽檔已給，Arry 沒有另外表示意見；要關掉這一站就在 `engines.json` 把 `fish` 設成 `{"enabled": false}`。
- **MacBook Air 要補**：Fish 金鑰已有（12-27 23:22 Arry 回報），克隆可直接用；旁白還要在那台選聲音（每台各自存）：`fish-voice pick --gender female --name Shihan`、`fish-voice pick --gender male --name Chenghan`，再用 `voice-reply --engine fish --voice-gender male --dry-run "測試"` 確認印 `mode=fish-file`；跑一次 `media_kit.py sfxlib sync`（12-26 加的 985 個音效）；重跑 doc-to-md 的 `install.sh --with-ocr`（1.10.6）與 deid 的安裝（0.8.10；12-27 晚上又都改了程式，要重新部署才會生效）；要在那台做歌時，Arry 另存 Kie 金鑰（`kie_suno.py save-key`）。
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
- **`muse-video` 還沒試過的功能**：接續前一支、多張參考圖（角色設定圖）、聲音樣本、直式、長句與多人對白、用影片編號修改；環境音門檻（−8、−35 LUFS、10 LU）也要用真素材校。等 Arry 有真的片要做時，第一次用到就先做一鏡，結果寫回 `references/prompting.md`。每一鏡都要先問。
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
- **12-21 mathruffian 留給 Arry 的**：沒有要你提供或決定的。① 驗收查到一筆舊的出處字樣（`video-creation-automation` 的課堂操作卡寫了工作坊與學校名稱，12-21 前就已推上公開 repo）：本輪已改成「外部教材」並重嵌 LazyPack 30；git 歷史裡的舊版要清得改寫歷史，屬 A 級，排程不做，你若想清再自己決定。② 略過 4 項要真實環境才能驗的測試，已加進 `100_Todo/backlog.md`〈略過的測試驗證（12-18）〉。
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
- **12-19 還開著、要 Arry 本人的**：① ChatGPT App 打開 Codex 的 waki 排程看一眼，確認讀到 12-19 中午改的 `automation.toml`（備份 `codex_symlink/backups/schedule-prompts.bak.20261219-121635/`）。② 每週更新後每次多留一份舊的 uv Python 修補版，要不要自動清等 Arry 想到再說（12-20 這輪 uv 0.14 原地重裝同版號，沒有多留）。③（選做）future-coach 只寫在 Skill 裡的個人細節要不要搬進記憶檔。略過、要你本人或真實素材才能驗的 8 項測試在 `100_Todo/backlog.md`〈略過的測試驗證（12-18）〉。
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
- **12-16 已自動決定**（要改請說，下一輪不重問）：歷史有敏感檔名時每次推送都擋，確認過的用 `--allow-history` 放行並記進專案 `AGENTS.md`（另一個選項：只在第一次推送或改公開前擋）；抓取網址是別的 repo 時 `commit_gate.py` 擋、`before-push` 只提示（另一個選項：兩邊都擋）；官方網域的端點設定改印 `ENDPOINT_OK`、不算警告（另一個選項：照舊每次開工都問）；`make_vertical.py` 沒給 `--background` 一律印 WARN（另一個選項：看檔名猜）；直式字幕預設照三個平台共同範圍（另一個選項：加平台參數）；燒字幕、混音、切片腳本遇到輸出等於輸入時停下（另一個選項：照舊覆寫）；`apply_vocab.py` 等可能刻意寫回原檔的腳本不動。
- **12-14 mathruffian 已自動決定**（要改請說，下一輪不重問）：
  - 已自動決定：voice-reply 播放失敗就停下並保留音檔（另一個選項：換下一個引擎重念）；`--out --play` 播放失敗仍以 0 結束（另一個選項：以 1 結束）；沒有 `--out` 時合成前先確認有播放器（另一個選項：合成後才停）；stdin 安靜 30 秒就用已收到的內容、沒內容以 2 結束（另一個選項：一直等）；短回覆播放器提早以 0 結束：12-14 晚上 Arry 指示修完，改成用位元組數估長度判斷（原本只寫明限制）。
  - 已自動決定：code-animation-video 的 `build` 遇到音效時機問題或被略過的音效以 1 結束（另一個選項：只警告）；`place_media` 遇錯整批不放、錨點只收區塊元素白名單（另一個選項：只警告其他照放／照瀏覽器規則支援任意元素）；`find_images` 預設只列圖片（另一個選項：連文件一起列）；沒有 `theme.json` 以 1 結束（另一個選項：用 `frame.md` 的顏色）；預覽舊截圖移到 `_prev/`（另一個選項：刪掉）。
  - 已自動決定：video-processing-automation 的靜音留白照上游做並把上一段結束最多延 0.35 秒（另一個選項：時間碼完全不動）；英文規則誤傷只列出、照樣替換（另一個選項：預設跳過）；`validate_srt --video` 讀不到片長判失敗（另一個選項：只警告）；Groq key 檔的 `GROQ_API_KEY=…`、引號自動拿掉、一定要 `gsk_` 開頭、多個不同值就停（另一個選項：原樣送出；12-14 晚上再收緊成 `gsk_` 後至少 16 個英數並擋範例字樣）；非互動交接維持 Markdown 停點（另一個選項：上游的 `state/*.json`）；安裝本體也裝 whisper-cpp（另一個選項：`--check` 不算 whisper-cli）；沒有逐字時間就不做留白；重複段比前 6 段；舊逐字 JSON 改名 `.prev.json` 保留（另一個選項：刪除）。
  - 已自動決定：數學技能不做「5 秒內答錯提示可能在猜」；`roots` 只在題目寫了才跑；錯題複習維持三次（另一個選項：上游精熟評量的五級節奏）；最近 30 題只記在當次頁面。
- **12-14 晚上修正的已自動決定**（要改請說）：video-processing-automation 安裝步驟找不到 whisper-cli 改成非 0 結束（另一個選項：維持 0、只印提示）；`validate_srt.py --intro 0` 視同沒給（另一個選項：拒收 0）；`shift_srt.py --prepend` 容許片頭字幕超出 0.25 秒、可用 `--intro-tolerance` 調（另一個選項：0.05 秒）；Groq key 遮罩門檻 8 字元。math-practice-kit `check_game.py --strict` 預設不開、只建議交付前加（另一個選項：預設開）；「附圖數據」用語維持。voice-reply 的 `say` 估長度規則（中日韓每秒 2 字、表情符號每個 2 秒、網址每秒 3 字，上限再乘 1.5 加 10 秒）；預設 BreezyVoice 與 `reuses_output: true` 的 runner 仍直接寫 `--out`（依規格沿用既有輸出，取消時可能留下不完整的檔）；雲端合成請求中斷不了，只保證主程序 2 秒內結束。
- **要 Arry 拍板或本人做的測試驗證：一律略過、不再詢問**（Arry 12-18 22:18 指示）：等實作出問題時再決定。原本在這裡的 13 則（Colab、Google Flow、實機觸控、真實素材、評測終判、帳戶後台核對等）原文移到 `100_Todo/backlog.md`〈略過的測試驗證（12-18）〉；排程也照 `upstream-refresh/references/auto-execute.md` 第 4 節，不再把這類項目寫進這裡。
- **ElevenLabs `api-default`**：11-29 Arry 決定等 Default 聲音 2026-12-31 停用後再決定怎麼處理，到時再提。
- **金鑰**：kie 只有 Mac mini 有（12-26 建）；minimax、runpod、notion token 兩台都還沒建。
- **12-18 下午已自動決定**（Arry 指示「現在一起修」後的兩支程式，要改請說）：`verify_suite.py` 的 frontmatter 與 `openai.yaml` 不收 tab、控制字元、NEL、別名、明確標籤與超過 20 層的巢狀，兩種讀法一律報看不懂（另一個選項：照 YAML 規格逐一支援）；加了引號的 `"false"` 不算關掉自動觸發（另一個選項：當成 false）；agent-dev-coach 給了 `--spec` 就重新排版逐字比對，換版後沒重跑 render 的舊頁面也會 FAIL（另一個選項：只檢查頁面本身）；render 排出來的頁面過不了驗收就不寫檔；spec 與 schema 超過 2 MB、整數超過 4300 位、非 void 標籤寫成 `<名稱/>` 都算不合格；自訂樣板不能帶外部網址或 CSS 的 `url(`、`@import`（另一個選項：自訂樣板一律信任）。
- **12-18 已自動決定**（要改請說，下一輪不重問）：agent-dev-coach 驗收器改白名單，頁面的 `<style>` 要和內附樣板一字不差、不准 `style` 屬性（另一個選項：維持黑名單淨化，兩位審查者都繞過了）；render 遇到型別錯的規格直接 FAIL、不排版（另一個選項：照舊排版交給驗收）；`verify_suite.py` 沒有 PyYAML 時看不懂的 frontmatter 一律 FAIL（另一個選項：盡量猜）；成功條件含數字門檻也照樣擋模糊詞（另一個選項：降成提醒）；teach 舊工作區只在再次引用時重開網址（另一個選項：每次接著上課都重開整份 `RESOURCES.md`）；agent-dev-coach 第 4 關把重構移出紅綠循環、留到第 5 關審查後，跟本機 `$tdd` 一致（另一個選項：保留紅綠重構三段式，還原 `references/04-implement.md` 第 10、34 行）；精靈的多行金鑰存檔時不帶結尾換行，需要時讀檔再補（另一個選項：存檔就帶換行，但每次重跑都會被當成不同值）。
- **12-18 晚上已自動決定**（Arry 指示三個影片技能「以最大功能去擴充」，要改請說）：免費音樂庫程式獨立成 `media-asset-kit/scripts/music_library.py`、由 `media_kit.py music` 轉呼叫（另一個選項：併進 `media_kit.py`）；預設只收 CC0、公眾領域標示、CC BY，BY-SA／NC／ND 各有旗標，ND 只在 `--not-for-video` 下載（另一個選項：ND 一律拒絕）；授權欄位互相矛盾或 CC BY 沒有作者一律不列不下載；同意綁在計畫碼 `--approved-plan`，大小、主機、署名任何一項變了就停（另一個選項：只綁大小與主機）；`--max-mb` 預設 200；`get --yes` 要求評估列是 selected 或 fallback；`code-animation-video` 的現成免費授權曲是使用者選了才走，不改「Music 3 優先」。video-spec-builder 新分類叫 `media`（另一個選項：`broll-footage`）；真人旁白用各檔下緣當預設，沒量過的合成聲音用 3.5 字/秒（另一個選項：一律用檔位預設）；每鏡多出 15% 以內警告、超過才擋；合成聲音預設數字錯會擋、檔位預設數字錯只警告；沒寫誰要求的裁切與一鏡兩個 `media` 主體都擋（另一個選項：只警告）；出處只認明寫形式（「畫面：中文名」要改寫成「出處：…」）；紀錄型七到九成比例不由程式查、範例照做（另一個選項：加警告）；範例照 3.5 字/秒刪字（另一個選項：拉長鏡頭）。有旁白的舊規格要補「旁白語速」一行、舊評估檔要補 `asset-music-library` 一列才會通過；其他專案 archive 裡 5 份舊評估與舊規格沒有改。
- **`find_images.py` 有沒有個人信箱（Arry 12-19 回「先不要」，不主動再提）**：12-18 子代理讀 `code-animation-video/scripts/find_images.py` 時被隱私外掛擋下，理由是檔內有帳號 email；這支有內嵌在公開的 Item 51。沒有換方法去讀；Arry 之後要確認時，只數出現次數、不印內容。
- **Claude CLI 登入 2027-01-16 03:45（台北）到期**（Mac mini；12-18 22:08 Arry 在終端機跑 `claude auth login` 重新登入，`claude auth status` 查到）：到期前請 Arry 自己再登入一次；排程與 `claude -p` 互調會用到。
- **Engineering Methods 舊注意事項**：implement-spec 的主 checkout 路徑與續跑規則（12-12）只以單元測試與真 pytest 報告驗證過，第一次實際用 `$implement-spec` 跑多票 spec 時要特別留意；research-worker 換電腦要跑 `research/scripts/install_agent_types.py`（加 MCP 後也要重跑）。
- **12-12 外部教材提案（剩下等 Arry 的）**：① 本人確認主信箱與 GitHub 的兩步驟驗證方式；② 第一次每月資安體檢時處理金鑰掃描命中的檔。
- 外部教材其他沒做完的（選做）：`100_Todo/backlog.md`〈外部教材：其他沒做完的〉。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，下次週日再提醒，建議一次跑完、涵蓋 11-01 起。

## Blockers

Colab 免費單元一直是 0，相關測試 12-18 起略過（見 `100_Todo/backlog.md`〈略過的測試驗證（12-18）〉）；Firebase 操作前仍先核對目標專案。`ENDPOINT_OVERRIDE` 不再算阻塞：12-13 查到 Claude 桌面 App 帶入的 `ANTHROPIC_BASE_URL` 是官方位址，Arry 也讓 MacBook Air 的 `~/.zshenv` 設同一個值，12-16 起官方位址改印 `ENDPOINT_OK`、不算警告，Mac mini 實跑是 `none`；MacBook Air 同步後也應該是 `none`，之後兩台只要出現 `warn=` 就要查。

## Last verified

- 2026-12-27 22:50，Claude Code（Opus 5.6，Arry 指示把 Fish Audio 接在 Breeze Blue 前），device=Mac-mini；voice-reply 267、local-ai-short-film 257、code-animation-video 431 項測試 0 失敗；用筆電設定實跑旁白 10 段都由 Fish 念出、對稿無漏字；LazyPack 0 to change、版本寫死 0、knowledge 內嵌 12 個一致、懶人包鏡像一致。23:17 Fish 克隆建立並念兩段，對稿無誤，額度沒動。
- 2026-12-27 晚上，Claude Code（Opus 5.6，Arry 指示補跑舊測試與修完所有問題），device=Mac-mini；deid 0.8.10：`verify_project.sh` 24 OK／2141 PASS／0 FAIL，裝好的版本 15 支 2125 PASS；改過的技能測試全過（math-concept-page 127、soil-image-deck 111、image-generator 104、soil-general-deck 82、yaml-image-deck 22、doc-to-md 150、math-practice-kit 222＋174、deid 技能 138）；有備註的簡報兩種做法都在 Keynote 打開過；HyperFrames 剪片頭逐格驗過。沒驗：真實掃描檔與照片、手寫、Windows、PowerPoint 實機、MacBook Air。Heptabase CLI 讀取在 21:48 重開 App 後正常。同日早上的每週更新失敗 0、警告 2，12 個 MCP 連線正常；NotebookLM MCP 傍晚真的上傳、生成、修訂、下載過，正常。
