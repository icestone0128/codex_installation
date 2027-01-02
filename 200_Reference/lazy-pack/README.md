# Codex 懶人包總目錄

> 版本：2026-09-22 可自行安裝版
> 用途：讓下載者從零開始設定 Codex、Claude、AntiGravity 共用的全域規則與 skills，以及 plugins、MCP、Obsidian、GitHub、Firebase、NotebookLM 與專案初始化流程。
> 原則：文件中的 `{{...}}` 都是下載者必須替換的值；公開懶人包、內嵌安裝腳本與 templates 不展示作者本機實體安裝目錄。

2027-01-02 更新：[[40-Engineering-Methods-Skill-Suite-安裝]] 跟上上游到 2027-01-02，並把 27 個技能整套重新核對過一次。① 跟著上游改的：`implement` 拿到票先認領、改變程式行為之前先載入 `tdd`；`codebase-design` 拿掉平行設計多種介面的那一頁（Agent 會自己把它當流程跑）；`setup-engineering-methods` 寫進專案的區塊改成「什麼時候打開哪個檔」；架構報告不再放寬 Mermaid 的安全等級。② 核對時補上的：三份票務範本都寫明票已經有人拿著時先問（GitLab 的認領指令會直接換掉原本的人）；本機票檔改用 `**Claimed:**` 一行認領，不再蓋掉分類狀態；`implement-spec` 換新對話也找得到上次的執行筆記，合併、續跑、放棄一張票各有一份說明，合併前會連分支歷史一起掃描，並用五張票的假專案由兩個 Agent 接力跑完過一次；`diagnosing-bugs` 只診斷時也會把除錯標記清掉；`handoff` 的機密掃描認得 `FAL_KEY` 這類變數名稱與更多服務的金鑰格式；`teach` 的測驗寫錯 class 名稱時會標出來。**更正**：`research` 的 Codex 研究員角色先前寫成「工具上就不能再派別人」，實測 Codex 不讀那些設定，現在改成照實說明並靠指示禁止；裝過的人請重跑 `research/scripts/install_agent_types.py`。已經用舊版設定過的專案，重跑 `$setup-engineering-methods` 會逐檔比對並提出修改。[[45-Agent-Dev-Coach-Skill-安裝]] 更新到 0.4.7：第 4 關會在票上記下做到一半的是哪張、commit 前先問一次，沒有行為可驗的改動不硬湊測試，帶著自己的規格進來也走得完。升級時先看 Item 40 的〈從舊版升級〉：這次多一個退役檔。

2027-01-01 第二次更新：① 新增三個 Item。[[72-新手第零步-環境健檢]]（不是 skill）：還沒照任何文件動手之前先跑一支唯讀的 `env_doctor.py`，逐項看作業系統、Git、GitHub 登入、Python、Node.js、三個 Agent 的命令列與雲端硬碟資料夾，每項印「有／沒有／版本太舊」和下一步該看哪一份文件；不安裝、不修改任何東西。[[73-Admin-Docs-Skill-安裝]]（`admin-docs`）：把一份 JSON 變成報價單、請款單、勞務報酬單或外包合約的草稿，金額在本機算；沒有外部服務，但稅率、起扣門檻與費率要先到官方網站查證並寫進規則檔，沒查證會擋下是預期行為；成品是草稿，合約簽署前建議給律師看，含個資的檔不上傳。[[74-Watch-Patrol-Skill-安裝]]（`watch-patrol`）：不叫模型的定時巡邏，看本機檔案、唯讀指令與公開網址，只把變了的寫進本機日報；不通知、不修東西，排程要自己設。② 既有項目多了功能或行為改了，請已經安裝的人更新。[[16-Codex-全域-Skills-跨裝置同步]]：第二層 hook 的保護位置清單擴大到系統資料夾、家目錄下指名的資料夾與雲端硬碟下的主要資料夾（Codex 的 hook 改過後要在 `/hooks` 重新信任）；每次 `git push` 前有沒有先跑推送前檢查會留紀錄（目前只記錄、不擋，`push_precheck_report.py` 看統計）；新對話開始時會附上你的協作慣例；多一支 `agent-handoff-probe.py`，實測三個 Agent 的非互動呼叫接不接得住工作（預設只印計畫，不花額度）。[[10-專案初始化工作模式]]：`repo_preflight.py before-push` 通過時會在 repo 之外留一個標記，給上面那份紀錄比對。[[47-Agent-Weekly-Review-Skill-安裝]]：排程可以自己記開始、提早停下與結束（`schedule_runlog.py`），週報會列出提早停下、沒跑完與該跑沒跑的；月復盤多一項系統備份檢查；另有金鑰位置檢查與工具盤點。[[33-Audio-to-Markdown-Skill-安裝]]：多兩種成品，語音備忘（短口述整理成待辦）與精華筆記（錄影、直播、課程），入口是 `audio_notes.py`。[[36-Voice-Input-Normalization]]：多一張個人聽錯詞表（`mishear_terms.py`，語音輸入、逐字稿校稿與字幕清字共用）；口述機密或個資時提醒改用本機聽寫；安裝器的稽核改成比規則內容，不只看標題在不在。[[29-Video-Processing-Automation-Skill-安裝]]：多來源組片（`assemble_sources.py`，不同尺寸、幀率、聲道與響度的來源先統一）；直式版可加 `--follow-face` 讓裁切框跟著臉走（預設仍然不裁切）；逐詞時間與聲音起點差多少的量測（`word_onset_check.py`，只出報告）；還在錄的時候可以先跑錄製檢查（`record_precheck.py`）。[[30-Video-Creation-Automation-Skill-安裝]] 與 [[51-Code-Animation-Video-Skill-安裝]]（要同一批更新）：疊層檢查的門檻改成對比低於 3 擋、低於 4.5 提醒，字級直式 40、其他 34 只提醒；直式短片安全區左界改成 56；照片慢推改成慢進慢出、上限 1.06（`photo_push.py`）；旁白多一種整段生成再切句的模式（`narrate_whole.py`）；另有成片節奏量測（`pace_check.py`）、修改回合的意見對帳（`revisions_check.py`，只提醒）、一張檢查項目總表，以及照參考圖量出版面再重建成可改的草稿（`layout_from_image.py`）。**舊專案重跑疊層檢查時，對比在 3 以下的會從提醒變成被擋。**[[70-Motion-Craft-Skill-安裝]]：多一支 `ref_breakdown.py`，把你給的本機參考片段密集抽格、量出動作起訖與節奏，寫成拆解草稿。[[11-Codex-Skill-Creator-工作流]]：技能要帶離這台電腦前先跑外帶檢查（`portability_check.py`，只提醒）；技能自己的觸發描述改成觸發語開頭，多認「整理成 SOP」「把這套做法變成技能」這類說法。[[12-外部工具整合工作流]]：多一份整合計畫範本與檢查（`check_integration_plan.py`，只提醒）。[[58-Weekly-Update-Check-Skill-安裝]]：排程說明補上「新設排程時接上執行紀錄」（有裝 Item 47 才用得到）。③ 手寫說明改正：Item 36 的安裝步驟原本寫了一支不存在的安裝腳本，改成直接執行文末的安裝區塊，並補上聽錯詞表的驗證指令；Item 16 補清楚 `CODEX hook trust:` 那一行什麼時候會印。④ **安裝區塊改成相容 macOS 內建的 bash**：先前版本在沒有另外安裝新版 bash 的 Mac 上重跑會失敗（首次安裝不受影響；同一個技能由好幾份文件安裝時，裝過其中一份再裝另一份也算重跑，會整份失敗），訊息會誤報成「要安裝的位置是符號連結」，沒有寫入任何檔。請用這一版的安裝區塊更新。[[16-Codex-全域-Skills-跨裝置同步]] 手寫段 Step 3、Step 4、Step 6 的指令也改成包在 `bash <<` 裡，條件不符時不再關掉終端機。序號不重排：新項目接在最後，舊序號不回收。

2027-01-01 更新：① 新增兩個 Item。[[70-Motion-Craft-Skill-安裝]]（`motion-craft`）：動態做法目錄，四百多條轉場、字卡、節奏、圖解與網頁動態的做法與原則，給做影片、簡報、網頁的技能在設計階段查；整理自公開的開源專案並用自己的話重寫，來源與授權在技能內，沒標「已實跑」的條目用之前要先過檢查。[[71-Reply-Drafter-Skill-安裝]]（`reply-drafter`）：讀懂來信、先分類給你確認再擬稿，只存草稿不寄出；本機 Google Workspace MCP 是選用的外部依賴，沒有也能走貼上來信的檔案路線。② 既有項目多了功能，請已經安裝的人更新：[[24-Diary-Interview-Assistant-Skill-安裝]] 多了每日日記流程（收當天足跡、寫成日記、只追加到當天的筆記）；[[18-Document-to-Markdown-Skill-安裝]] 多了長文件校對模式與新版複查；[[47-Agent-Weekly-Review-Skill-安裝]] 多了月復盤、年度復盤與選配的行事曆時數審計。③ [[16-Codex-全域-Skills-跨裝置同步]]：Claude 與 Codex 的第二層 hook 現在補擋三類（清空檔案的重導向、`git clean` 與改寫歷史、遞迴刪除到根目錄／家目錄／雲端硬碟根）；Codex 的 hook 改過後要在 `/hooks` 重新信任才會跑。④ 手寫說明和技能本文對不上的地方一併改正：Items 02、03（補「裝完開新終端機、App 整個退出再開」與求助範本）、09、10、11、12、25、44。⑤ **影片交付變嚴，舊專案第一次會被擋**：[[51-Code-Animation-Video-Skill-安裝]]、[[29-Video-Processing-Automation-Skill-安裝]]、[[30-Video-Creation-Automation-Skill-安裝]]、[[53-Media-Asset-Kit-Skill-安裝]] 要同一批一起更新。成片要先量測通過才放得進成品資料夾，字幕要過閘門才能燒與交付，直接算圖到成品資料夾會停下；略過關卡做出來的片會帶標記，放行要寫理由並留在成品資料夾的紀錄裡。被擋時訊息會說缺哪一步（剪輯技能的訊息附完整指令；動畫技能的交付腳本只說要先跑成片量測，指令在該 Item 的驗證步驟）。⑥ **安裝區塊會在這幾種情況直接停下、不寫任何檔**：安裝根目錄沒填、寫成相對路徑或還留著大括號；波浪號開頭的路徑沒有先展開；技能資料夾裡有指到資料夾外的符號連結（會列出是哪幾個，原檔不動）。整段安裝指令包在子殼裡，貼進 zsh 出錯時不會把終端機關掉。⑦ [[12-外部工具整合工作流]]、[[28-Netlify-Deploy-Skill-安裝]]：部署後的探測遇到首頁轉到別的主機就停下並標「未驗證」，不對那台主機發請求；部署前的資料夾檢查多認一批備份檔、資料庫側檔與工作筆記。序號不重排：新項目接在最後，舊序號不回收。

2026-12-29 更新：把昨天那批再請沒參與的人驗一次，找到的問題都修好，請已經安裝的人更新。① **重跑時不再弄丟你手改過的檔**：[[29-Video-Processing-Automation-Skill-安裝]]（1.4.0）、[[51-Code-Animation-Video-Skill-安裝]]（0.12.9）、[[53-Media-Asset-Kit-Skill-安裝]]（0.37.5）、[[30-Video-Creation-Automation-Skill-安裝]]、[[68-Google-Flow-Video-Skill-安裝]]（0.5.5）、[[69-Muse-Video-Skill-安裝]]（0.3.5）；改過的先改名成 `<檔名>.before-<時間>` 再寫新的，付費生成的一律留舊檔。`google-flow-video` 0.4.0～0.5.2 清暫存時會刪掉系統暫存資料夾裡名稱剛好以 `film_check_` 這類開頭的舊資料夾，請盡快更新。② [[41-Clasp-Apps-Script-Skill-安裝]]（0.5.0）：比對指定版本不同時，舊的提示會讓人蓋掉同事的線上修改，已改正。③ [[30-Video-Creation-Automation-Skill-安裝]]：直式短片（Type 04）與橫式講者長片（Type 05）的風格重新量測後更新。④ [[66-Mock-Exam-Builder-Skill-安裝]]（0.15.1）、[[65-Question-Bank-Builder-Skill-安裝]]（0.16.0）：學測新藍圖的難易比例照官方五年資料、會考照官方三年資料（以前國文、英語、社會排不出「難」題），每題配好題型卡；沒有瀏覽器的電腦也排得出斜體與上下標；自習頁的用時跟著每次作答存，瀏覽器當掉也不會歸零；看圖寫作題有圖。⑤ [[21-SOIL-General-Deck-Skill-安裝]]、[[19-SOIL-HTML-Deck-Skill-安裝]]：金鑰斷成兩行、寫在 JSON 或 HTML、連結的提示文字裡，或在程式碼裡拆成兩段都會擋；簡報裡有密碼時，檢查訊息不引用內容。[[20-SOIL-Image-Deck-Skill-安裝]]、[[38-YAML-Image-Deck-Skill-安裝]]：損毀或沒下載完的圖不會再被放進簡報。⑥ [[43-Visual-Prompt-Kit-Skill-安裝]]：資訊圖的檢查改成兩種量法都說有問題才擋，只有一種說有問題就提醒，少擋掉正常設計。⑦ [[37-Voice-Reply-Skill-安裝]]（0.8.2）：`--out` 已經有付費引擎做的或你自己錄的檔時，先移到 `_prev/` 再放新的；[[50-Local-AI-Short-Film-Skill-安裝]]（0.29.1）重念台詞時也不再先刪掉付費的原始聲音，要搭配這一版的 `voice-reply`。⑧ [[35-Taigi-Teaching-Agent-安裝]]：案例裡寫了不會印出來的欄位會報錯。⑨ **重跑安裝腳本前會自動備份**：所有內嵌技能的安裝區塊重新產生過。技能資料夾已經存在時，先整份複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>` 才覆寫，裝完印出備份位置、和舊版內容不同的檔、舊版有而新版沒有的檔（只列出，不刪除）；第一次安裝不受影響。以前重跑會直接覆寫、沒有任何訊息，自己改過技能檔的人請用這一版的安裝區塊更新。⑩ [[51-Code-Animation-Video-Skill-安裝]]：安裝與驗證步驟改成現行做法（HyperFrames CLI 經 `hf_cli.py`、開專案用 `explainer_build.py new`），不再叫人跑已退役的 `hf_official.py`；[[26-HyperFrames-Skill-安裝]] 改列必裝。[[30-Video-Creation-Automation-Skill-安裝]] 與 Item 51 補上「更新時要同一批一起更新的 Item」，安裝後的驗證改成先做不生成內容的路由測試。

2026-12-28 更新：每週上游核對，下面幾項請已經安裝的人更新。① [[41-Clasp-Apps-Script-Skill-安裝]]（`clasp-setup` 0.4.0）：clasp 內建的登入用戶端 **2027-03-01 停用**，之前要換成自己的 OAuth 用戶端（步驟在技能的 `references/own-oauth-client.md`）；部署前多一步 `clasp_online_compare.py`，把線上內容抓下來逐檔比，不一樣就停。② [[35-Taigi-Teaching-Agent-安裝]]：舊版會把沒有聲音的檔當成功、沒審核也能發，辭典音檔的舊主機也已失效；重新跑安裝器後，要過四個教師審核關卡才能放行，也不再把內容送到公開的生圖服務。③ [[66-Mock-Exam-Builder-Skill-安裝]]（0.13.0）、[[65-Question-Bank-Builder-Skill-安裝]]（0.15.1）、[[67-Learning-Diagnosis-Skill-安裝]]（0.4.1）：題本修掉多種印錯（矩陣印成行列式、`3/4²`、配合題左欄消失、變數和單位的斜體正體），會查答案和詳解是否矛盾，還能把卷子做成離線自習頁、答題卡與適性練習；用舊版切過會考或學測題目圖的，請重新匯入，最後一行選項可能被切掉。④ [[21-SOIL-General-Deck-Skill-安裝]]、[[19-SOIL-HTML-Deck-Skill-安裝]]、[[20-SOIL-Image-Deck-Skill-安裝]]、[[38-YAML-Image-Deck-Skill-安裝]]、[[43-Visual-Prompt-Kit-Skill-安裝]]、[[22-Image-Generator-Skill-安裝]]：交付前逐頁和規格比對，會指出漏字、疊字、圖表中文換了字型、兩頁用到同一張圖，也不會把頁面上的電話或密碼印在訊息裡；PptxGenJS 做的圖表在 Keynote 會整張不見，用新的 `repair_charts.py` 修。⑤ [[68-Google-Flow-Video-Skill-安裝]]、[[69-Muse-Video-Skill-安裝]]、[[51-Code-Animation-Video-Skill-安裝]]：交片前逐格量過，再由你看片簽核；配樂版用 `film --deliver <檔>` 量真正要交的那個檔。

2026-12-27 更新（三）：旁白與克隆的自動順序加入 Fish Audio，排在 Breeze Blue 前面。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.8.1）：有 Fish key 而且用 `fish-voice pick` 選好男女聲的電腦，`--use narration` 會先用 Fish Audio 的 S3 模型；克隆 profile 有 `fish_voice_id` 時才會用 Fish 的克隆聲音，用新指令 `fish-voice clone` 建立（要本人同意上傳）。沒設定的電腦和以前一樣，直接跳過。預設用不收費的 `s3-pro-free`，官方定位是測試與開發用；正式或營利用途請在 `engines.json` 改成付費的 `s3-pro`，或用 `"fish": {"enabled": false}` 關掉。文字會上傳，Fish 條款允許拿去訓練模型，機密文字一律用 `--engine say`。實測句首像「請用溫柔的語氣念下面這段：」會被當成指示而漏念，程式已自動避開，交付前仍要對稿。[[50-Local-AI-Short-Film-Skill-安裝]]（0.29.0）與 [[51-Code-Animation-Video-Skill-安裝]]（0.12.1）跟著認得這個引擎；Item 37 本文的引擎順序說明也改成現況。

2026-12-27 更新（二）：補跑一批平常沒測的功能，找到的問題都修好，請已經安裝的人更新下面幾項。① [[49-Deid-去識別化-Skill-安裝]] 0.8.10：名單和表格（Word、PowerPoint、圖片、掃描 PDF、文字檔）現在會看「姓名」那一欄的位置，以前約有兩成名字留在乾淨版；信用卡號後面接到期日的抓得到，成績表不再被當成卡號；一次處理好幾個檔、又有同一個跨行的號碼時，以前的版本會吃掉後面的文字。用舊版處理過名單，或一次丟過好幾個檔的，請再看一遍。② [[20-SOIL-Image-Deck-Skill-安裝]]、[[21-SOIL-General-Deck-Skill-安裝]]：有講者備註的簡報，Keynote 現在打得開。③ [[18-Document-to-Markdown-Skill-安裝]]：很淡的掃描考卷會建議重掃。④ [[26-HyperFrames-Skill-安裝]]：剪片頭改教 `timeline trim --start`（CLI 0.10.76 以上才正確）。其他：[[22-Image-Generator-Skill-安裝]] 分得出伺服器忙；[[62-Math-Practice-Kit-Skill-安裝]] 兩個遊戲在手機上的選項圓鈕、[[61-Math-Concept-Page-Skill-安裝]] 封面在平板上的翻頁提示。

2026-12-27 更新：每週上游核對，兩件事請已經安裝的人補做。① [[49-Deid-去識別化-Skill-安裝]] 0.8.9：舊版處理圖片與掃描 PDF 時會漏，而且報告不會提醒——韓文、阿拉伯文這類外文姓名原樣留下，很長或很寬的截圖上的號碼也可能留下；重新安裝後才會塗掉並列出第幾行，之前處理過這類圖片的請再看一遍。② [[07-連接-NotebookLM]]：`nlm` 要 0.21.2 以上，更舊的版本有已公開的安全漏洞；更新後要重新開啟三個 Agent，開著的 MCP 才會換成新版，而且透過 MCP 上傳本機檔案現在要第二次帶 `confirm=true`。其他：[[18-Document-to-Markdown-Skill-安裝]] 會標出整個消失的外文；[[37-Voice-Reply-Skill-安裝]] 的 Edge 語音被斷線時換寫法重試；[[30-Video-Creation-Automation-Skill-安裝]] 擋得到不透明卡片蓋住臉；[[26-HyperFrames-Skill-安裝]] 跟上背景算圖、預覽網址與雲端上限的改變。

2026-12-26 更新（三）：程式合成的音效從 10 種加到 49 種。[[51-Code-Animation-Video-Skill-安裝]] 的 `code-animation-video` 0.12.0 新增 `scripts/sfx_extra.py`：復古遊戲、警示與倒數、日常物品、鼓、卡通與影片強調、水與天氣，全部離線合成、同樣的指令永遠產生同一個檔；`sfx_synth.py list` 看全部。腳步、關門、人聲、動物合成起來很假，仍用錄音。

2026-12-26 更新（二）：AI 唱詞歌的選路與授權註明。[[53-Media-Asset-Kit-Skill-安裝]] 的 `media-asset-kit` 0.37.1：有 Kie.ai key 就能用 `kie_suno.py` 做歌，不必另有 Suno 方案；沒有 key 時走付費 Suno 網頁，再沒有就用 YuE2（不營利）或 ACE-Step（營利）。Suno 與 Kie.ai 的條款都沒寫明經 Kie.ai 生的歌可以公開或營利，授權未確認，要不要用在公開或營利作品由使用者自己決定並承擔風險；程式會在估價和下載後提醒，不會擋。[[51-Code-Animation-Video-Skill-安裝]]、[[60-Rap-Battle-Skill-安裝]] 與內嵌的 `video-tool-evaluation` 跟著改。

2026-12-26 更新：八個技能自我檢查後修正，多半是「有問題卻說沒問題」。[[01-Codex-必裝-Skills-與-Plugins]] 的 `pdf` 抓得到缺字、項目符號不見、只有底色的空白頁、被裁切的字與疊字；檢查用的套件多了 `pymupdf`、`fontTools`。[[15-Landing-Page-Skill-安裝]] 交付前一定要跑 `scripts/check_page.py`，會擋壞連結、缺圖、和 `answers.json` 不同的價格、過期的倒數與被改掉的 CMS 原文，看不準的只提醒。[[22-Image-Generator-Skill-安裝]] 的 `codex_image.py` 會擋存到一半的圖、讀不到的參考圖與沒確認的正式圖，參考圖路徑有逗號也送得到；圖畫好卻存不進去時回結束碼 5。[[25-Gemini-Free-API-Skill-安裝]] 認得 Google 新式 `AQ.` 開頭的金鑰。[[07-連接-NotebookLM]] 的兩支檢查會抓沒填完的框架與簡報規格，靈魂框架的標題寫成 `【身分設定】`、`## 身分設定` 也認得。[[53-Media-Asset-Kit-Skill-安裝]] 可以同時跑多件工作，中途停掉不留背景程序；付費的 `minimax_h3.py`（0.36.2）不再報錯價，重抽會保留舊片，下載不完整不算完成，`cancel` 不會刪掉還沒取回的片，重製舊片不會拿到別次的提示詞，送出途中改的提示詞不會被蓋掉。[[38-YAML-Image-Deck-Skill-安裝]] 的規格檢查一定要寫 `output_mode`，打包才會停的錯誤改成生圖前就擋，YAML 寫壞時會說停在第幾行，少一個引號而讓下一個顏色消失也會擋（[[20-SOIL-Image-Deck-Skill-安裝]] 相同）；[[21-SOIL-General-Deck-Skill-安裝]] 三個 Agent 一律在本機建檔，不用會把簡報放到雲端的 Presentations 外掛。各技能的金鑰掃描（Items 09、10、11、16、40、47、52）一起認得 `AQ.`，也抓得到 JSON 裡換行後面的金鑰；Items 50、51 修正參考圖路徑有逗號時漏圖。

2026-12-25 更新：[[40-Engineering-Methods-Skill-Suite-安裝]] 跟上上游到 2026-12-23，並補上實測找到的問題。`wizard` 重跑時不再弄壞設定檔裡已存的值：按 Enter 沿用舊值時檔案完全不動，看不懂的寫法不改、列給人處理，寫到一半按 Ctrl-C 也不會清空檔案，並附自動測試。`setup-engineering-methods` 的 GitHub、GitLab 範本改成內文一律走檔案（直接寫在雙引號裡時，反引號的字會被 shell 吃掉，結束碼仍是 0），GitLab 合併請求的留言改用新指令。已經用舊版設定過的專案，重跑 `$setup-engineering-methods` 就會逐條比對並提出修改。`triage` 執行陌生人的重現步驟或 PR 前要先讀完內容；`code-review` 讀得到中文檔名，也會進 submodule 看；`handoff` 的機密掃描改成腳本，補上許多沒有標籤的金鑰格式並附測試；`teach` 的測驗、`improve-codebase-architecture` 與 `pr` 的圖表也修了會無聲失效的寫法。[[45-Agent-Dev-Coach-Skill-安裝]] 更新到 0.4.4：審查範圍不再漏掉專案資料夾外的新檔，成功條件的模糊詞檢查減少誤擋，第 5 關寫明每張票與審查結果記在哪一欄。GitHub 範本的指令在真的測試 repo 跑過、GitLab 的在本機 GitLab CE 跑過，`wizard`、`handoff`、`agent-dev-coach` 的測試在 macOS 與 Linux 都通過；`grilling`、`to-questionnaire`、`wait-what`、`triage` 也照完整走過一次的結果補了說明。

2026-12-23 更新：新增 [[69-Muse-Video-Skill-安裝]]（`muse-video` 0.2.0，已用作者帳號實拍一鏡；用 Meta 的 Muse 拍短片）：首幀用 Muse Image 2、影片與原生聲音用 Muse Video 2（4–30 秒、720p），Agent 操作製片專用的 Chrome 視窗，一鏡一鏡先說明再送；`muse_stage.py` 檢查分鏡並產生每一步要送出的文字，收檔時擋下比例不對或沒聲音的檔案。瀏覽器視窗、收檔與組片和 Google Flow 共用，所以 [[68-Google-Flow-Video-Skill-安裝]] 一起更新到 0.3.1（專用視窗有自己的下載資料夾）：`assemble_flow.py` 可混用兩種來源、只取原檔的一段、換成固定旁白並保留一點原聲、輸出 1:1；`flow_stage.py collect` 可檢查比例。共用的 `video-tool-evaluation` 0.4.2 新增選填列 `paid-muse-video`（舊評估檔不用改），Items 26、27、29、30、50、51、53 的內嵌同步更新。

2026-12-23 更新：影片交付前多一道量測，字幕與剪接修正。[[51-Code-Animation-Video-Skill-安裝]] 的 `check_render.py` 會擋下畫面或聲音提早停、檔案中段壞掉、缺畫格、一兩格的閃白閃黑、整支沒聲音與像素比例錯誤，並可用 `--source` 對照來源檔、`--portrait` 查直式；`lyrics_timeline.py` 可把旁白講稿對上時間。[[29-Video-Processing-Automation-Skill-安裝]] 修正配樂剪掉片尾、剪段字幕漂移、斷句早切一個字，字幕驗證會比對文字，新增 `subtitle_lint.py` 與英文字幕路線（要先裝 Item 51）。[[30-Video-Creation-Automation-Skill-安裝]] 新增疊層字卡的關卡 `frame_check.py`（直接量截出來的畫面，出界、壓臉就擋；`record_html.py --png` 截對時的透明圖）與事前抓錯的 `overlay_check.py`、多支生活片段盤點 `clip_inventory.py`、真人片的人名確認關卡。[[33-Audio-to-Markdown-Skill-安裝]] 逐字稿會標出可能是聽寫編的句子（要一起裝 Item 29）。[[47-Agent-Weekly-Review-Skill-安裝]] 會列出沒照週期跑的本機排程。

2026-12-18 更新：影片技能擴充。[[53-Media-Asset-Kit-Skill-安裝]] 新增 `media_kit.py music`：Agent 從 Openverse 彙整的 Jamendo、Freesound、Wikimedia Commons 搜尋免費授權配樂，預設只收 CC0、公眾領域標示、CC BY，下載前先列出檔名、來源主機、大小讓使用者同意，署名自動寫進 `music_credits.json`。共用的 `video-tool-evaluation` 0.4.0 新增必填列 `asset-music-library`（必填 78 列；舊的評估檔要補這一列才會通過），Items 26、27、29、30、50、51、53、68 的內嵌同步更新。[[27-Video-Spec-Builder-Skill-安裝]] 新增 `media` 分類的照片與實拍元件（共 80 個元件、12 個分類），旁白語速改用實測值，`check_video_spec.py` 逐鏡核對旁白念不念得完（有旁白的規格要寫一行「旁白語速」，舊規格補上才會通過）；[[26-HyperFrames-Skill-安裝]] 的規格交接補上這些元件與語速回填的做法。[[51-Code-Animation-Video-Skill-安裝]] 沒有任何音訊時多一個「現成免費授權曲」選項。

2026-12-12 更新：安全與驗證補強。[[16-Codex-全域-Skills-跨裝置同步]] 的危險指令防護多一類「清空檔案」（`truncate`、`cp /dev/null`、`dd if=/dev/null`，以及左邊沒有輸出的重導向如 `: > 檔`；Claude 與 Codex 由 PreToolUse hook 擋、AntiGravity 由原本的 hook 擋；Claude 的 deny 規則實測比對不到重導向，所以不用它），開新對話時自動附上專案 `HANDOFF.md` 的 Next action（標成參考資料、金鑰樣式會遮罩），週日的復盤提醒改由 hook 每週帶出一次，稽核多一行端點覆寫警告（只印名稱不印值）。[[10-專案初始化工作模式]] 的忽略清單範本補上無副檔名的 `secrets`／`credentials`、`.npmrc`、`.pypirc`、Terraform 狀態與變數檔，並放行更多原始碼副檔名與範例檔。[[47-Agent-Weekly-Review-Skill-安裝]] 加每月資安體檢（每月第一次週報提醒；掃近 30 天對話紀錄的金鑰樣式，只印檔名、種類、次數）。[[55-Report-Page-Skill-安裝]] 0.3.2、[[29-Video-Processing-Automation-Skill-安裝]]（時間參數統一驗證、字幕字寬依字型實量、回饋頁三組瀏覽器測試）、[[30-Video-Creation-Automation-Skill-安裝]]（交片時打開成片、質感參考資源清單）、[[11-Codex-Skill-Creator-工作流]]（重疊檢查不再把標準函式庫 import 行算成重疊）。產品改名：技能說明加上 Gemini Notebook（NotebookLM 的新名稱）當觸發詞，「Codex App」改稱「ChatGPT 桌面 App 裡的 Codex」；技能代號、指令與檔名不變。

2026-12-07 更新：新增 [[68-Google-Flow-Video-Skill-安裝]]（`google-flow-video` 0.2.0，已用作者帳號實拍兩鏡驗收；純雲端 Google Flow 拍片）：定妝照、首幀、影片與角色聲音都在 Google Flow 生成，Agent 經官方 chrome-devtools MCP 操作一個 Flow 專用的 Chrome 視窗（固定本機埠 9334；macOS 會擋 `--autoConnect` 讀 Chrome 資料夾，所以預設不連平常的 Chrome），一鏡一鏡送出、每鏡點數先問使用者，最後用 ffmpeg 組成 16:9 或 9:16 成片（有台詞的鏡 −16 LUFS、只有環境音的鏡 −24 LUFS、字幕自動換行、1fps 審查總表）。`flow_setup.py` 一次裝好三個 Agent 的 MCP、專用視窗與上游參考副本；共用的 `video-tool-evaluation` 0.3.0 新增選填列 `paid-google-flow`（Items 26、27、29、30、50、51、53 的內嵌同步更新，舊評估檔不用改）。

2026-12-06 更新：[[65-Question-Bank-Builder-Skill-安裝]] 0.12.0 把整批標記時反覆手寫的步驟收成三支工具：`curriculum_import.py`（國教院領綱原檔逐列配對代碼與說明，Ⅴ／V 兩種寫法都認，`check` 對內附課綱、`patch` 重建高中學習內容）、`labels.py`（Agent 標記併進 `_labels`：驗代碼與題型卡、推學習表現、記信心並列出待抽查題、可不重建直接補題目檔）、`card_samples.py`（題型卡試產題匯出不含答案的盲解包、正規化比對、一致的卡補 `checked_by`）。

2026-12-05 更新（二）：出題可以指定範圍。[[65-Question-Bank-Builder-Skill-安裝]] 0.9.0 新增 `scope.py`（冊別、年級、分科、課綱代碼萬用字、題型卡、課本單元 → `SCOPE.json`；教材目錄檔 `toc new／suggest／check`；代碼對冊別預設表，不確定的標出來），`bank.py query --scope`；[[66-Mock-Exam-Builder-Skill-安裝]] 0.4.0 的 `plan`／`check`／`workflow` 照範圍取材與檢查（段考卷型範圍外判錯誤）；[[62-Math-Practice-Kit-Skill-安裝]] 0.5.1 的 `make_exam_docx.py`、`card_items.py` 與 [[61-Math-Concept-Page-Skill-安裝]] 0.4.1 的 `card_deck.py` 都加 `--scope`。

2026-12-05 更新：[[61-Math-Concept-Page-Skill-安裝]] 0.4.0 與 [[62-Math-Practice-Kit-Skill-安裝]] 0.5.0 改成由題型卡驅動、各科通用——觀念頁技能新增 `card_deck.py`（`question-bank-builder` 的題型卡直接產生觀念頁：每張卡「這類題在問什麼、解題路線、最常錯、試一題」四頁）與九個各科通用樣板（解題路線逐步揭示、✗／✓ 錯誤對照、選項各有回饋的小測、對照表、時間軸、因果鏈、短文逐步標記、實驗變因表、英語句型色塊）；練習技能新增 `card_items.py`（照題型卡出題的規格骨架、非數學科的結構檢查與原題指紋比對、盲測包與比對、做成選擇題小遊戲），分類進框補自然（實驗變因）、社會（法律責任）、國文（造字法則）、英語（動詞後接形式）內容，熟練練習補自然公式計算與社會時差、匯率。

2026-12-04 更新（六）：[[65-Question-Bank-Builder-Skill-安裝]] 0.8.0 與 [[66-Mock-Exam-Builder-Skill-安裝]] 0.3.0 擴充成國小、國中、高中都能用——題庫技能新增學測官方檔案匯入（`ceec_import.py`，多選、選填、混合題）、卷型基準（`official_baseline.py`）、語料量測（`corpus.py`）與原題指紋（`fingerprint.py`）；模擬卷技能新增學測七科與段考通用卷型、可接續的出卷流程（`workflow.py`，`NEXT.md`）、分學習階段的品質關卡（`gates.py`）、正式卷與段考版面＋PDF（`layout.py`）、版面檢查與出處標記（`layout_check.py`、`safe_render.py`）、圖表地圖照片（`figure.py`、`photo.py`）。做法參考 `alenhu2005/taiwan-cap-exam`（MIT），程式與文字重寫，不帶官方試題頁或字表。

2026-12-04 更新（五）：[[65-Question-Bank-Builder-Skill-安裝]] 0.7.0——會考匯入工具加上數學：數學學習內容代碼（`A-7-5` 這種年級碼）、非選擇題切圖、每年公告指引的官方評分指引寫進 `rubrics.json`、111 年起非選平均得分與各級分人數；修正 111～112 年試題分析表格（只有全體、基礎、待加強三群）讀不到各程度通過率與選項分析的問題（五科都受影響）。

2026-12-04 更新（四）：[[65-Question-Bank-Builder-Skill-安裝]] 0.6.0——新增會考官方檔案匯入工具 `cap_import.py`（列出、下載、解析、切圖、建庫，重建結果和原專案腳本逐檔相同）、`stats` 題型卡表、題型卡規定補上「先分類再寫卡」「代碼分散的科目以骨架＋材料成卡」「只考學習表現的題型」。

2026-12-04 更新（三）：先用心測中心 103～115 年官方資料實際建了會考國文、英語、社會、自然題庫，再照題型分析修改技能：[[65-Question-Bank-Builder-Skill-安裝]] 0.5.0（`traps` 誘答熱點、`subtopic` 細項、`content_none` 只考學習表現的題目、`new --fill-missing`、英語課綱補 5 個代碼、各科題型規律主版本）；[[67-Learning-Diagnosis-Skill-安裝]] 0.2.0（代碼＋細項、主題合併、學習表現追蹤）；[[66-Mock-Exam-Builder-Skill-安裝]] 0.2.1（補強卷帶細項與學習表現提示）；[[64-Homework-Grader-Skill-安裝]] 0.2.0（模式 D3 寫作測驗、`choice_errors.py`）；[[61-Math-Concept-Page-Skill-安裝]] 0.3.1 與 [[62-Math-Practice-Kit-Skill-安裝]] 0.4.1（各科頁型、誘答照官方錯誤選項寫）。

2026-12-04 更新（二）：新增 [[67-Learning-Diagnosis-Skill-安裝]]（`learning-diagnosis` 0.1.0，學習紀錄診斷，先行建置）。[[61-Math-Concept-Page-Skill-安裝]] 0.3.0 與 [[62-Math-Practice-Kit-Skill-安裝]] 0.4.0 擴充為各科適用（名稱不變；觀念頁右欄可放對照表、時間軸、實驗流程，出題 Word 卷與八型小遊戲各科可用，數學專用的驗算與遊戲引擎不變）；[[66-Mock-Exam-Builder-Skill-安裝]] 0.2.0 加補強卷（讀診斷結果）與數學非選分工檢查；[[65-Question-Bank-Builder-Skill-安裝]] 0.4.0 加各科查題 `query` 與課綱查詢 `lookup`；[[63-AI-Study-Commander-Skill-安裝]] 1.4.2 的段考模擬卷改交模擬卷技能。

2026-12-04 更新：新增 [[66-Mock-Exam-Builder-Skill-安裝]]（`mock-exam-builder` 0.1.0，模擬卷，各科）：照會考卷型與各題位全國通過率排藍圖、品質關卡、樣卷盲改、題本與答案卷、參考等級換算；卷型、通過率與字句指紋取自 `alenhu2005/taiwan-cap-exam`（MIT）。[[65-Question-Bank-Builder-Skill-安裝]] 0.3.0 內附五科官方課綱（國中與高中學習內容，同一來源，MIT），新增 `bank.py curriculum`（`--stage 高中` 可建學測、分科等高中題庫），高中內容不擋、國中題庫只提醒；[[62-Math-Practice-Kit-Skill-安裝]] 0.3.2 加上指向模擬卷技能的一行。

2026-12-03 更新：[[39-Coach-Skill-安裝]] 加入第五個教練 DiSC Coach（`disc-insight-coach`，外部 DiSC 課程提供給購課學員的課後助教）。和其他四個教練一樣只公開安裝器與驗證器；驗證器多檢查它的題庫、風格檢測與單元對照三個 reference 檔。課程內容不內嵌，其他購課學員照 Item 39 新增的〈其他購課學員怎麼裝 DiSC Coach〉放入自己取得的套件。

2026-12-03 更新（二）：新增 [[65-Question-Bank-Builder-Skill-安裝]]（`question-bank-builder` 0.1.0，題庫建置，各科通用）：依來源順序蒐集歷屆試題、整理成固定格式題庫、程式算卷面藍圖與出題率、做有佐證題號的題型卡，交給出卷、批改與讀書規劃技能。[[62-Math-Practice-Kit-Skill-安裝]] 0.3.1 加上指向它的一行。

2026-11-28 更新：新增 [[61-Math-Concept-Page-Skill-安裝]] 與 [[62-Math-Practice-Kit-Skill-安裝]]，以自己的話整合 `mathruffian-dot` 的國中數學教學與遊戲 repo（MIT 的照搬並保留授權，沒有授權檔的只取想法、程式重寫）：觀念教學頁（新寫的函數繪圖與一圖多鏡頭元件、七個視覺化樣板、可嵌入解說影片、等號鏈自動驗算）、出題（固定腳本產生 Word 題目卷與答案卷、SymPy 驗答案、Bloom 四級或六級）、單人遊戲（拖拉解題板、連線消除、坐標平面、十字交乘、根式湊數、密碼關、八型小遊戲）與「我的誤解紀錄」匯出。[[51-Code-Animation-Video-Skill-安裝]]（`code-animation-video` 0.5.4）新增數學錯題拆解卡做解題影片的說明；[[34-Python-Tools-全域工具包安裝]] 加入 `cairosvg` 與 Homebrew `cairo`（幾何圖 SVG 轉 PNG）。同日新增 [[63-AI-Study-Commander-Skill-安裝]]：各科讀書作戰計畫與錯題本質透視拆解。

2026-11-28 更新（二）：新增 [[64-Homework-Grader-Skill-安裝]]（`homework-grader` 0.1.0，批改作業，只做判讀與批改一件事）。[[61-Math-Concept-Page-Skill-安裝]] 0.2.0 加數線、統計圖、機率樹狀圖、枚舉表、兩欄證明、尺規作圖、展開圖與三視圖、線段圖、分數條等互動樣板，八種考卷用靜態圖與先備知識查詢；[[62-Math-Practice-Kit-Skill-安裝]] 0.2.0 加證明題四種題型、計算熟練練習、二次函數關卡與應用題列式；[[51-Code-Animation-Video-Skill-安裝]] 0.6.0 加數學畫面元件庫。

2026-11-28 更新（三）：Apple Silicon Mac 的一個指令做片（[[53-Media-Asset-Kit-Skill-安裝]]，`media-asset-kit` 0.23.0）改成照上游的人工關卡分段：短片四段（首幀、參考音、H3、剪接）、饒舌對決六段（選歌、聽歌與 DJ、定妝、首幀、H3、剪接），每段跑完自動跑上游規定的審片工具（拼圖首幀、手指、自己切鏡、閃爍、頓挫與來回抖、動作糊邊、顏色漂移、動作量、成片規格與響度、破音字、逐句聽寫、人聲破洞、音量），報告寫在 `out/review/qa/`，上游要修到 0 的沒修好就停；工具當掉、沒檢查完不算通過；只審成片用到的鏡；對決拍之前先檢查提示詞；`--ver` 保留每一版。另有上架字幕與台詞字卡（`film_subs.py`）、局部重唱逐句比對、Blender 布置圖總表。[[60-Rap-Battle-Skill-安裝]] 0.6.0、[[50-Local-AI-Short-Film-Skill-安裝]] 0.26.0（Colab 同樣把定妝與首幀分開）、[[59-SOIL-Motion-Deck-Skill-安裝]] 0.2.3 與 [[51-Code-Animation-Video-Skill-安裝]] 0.6.1（未組裝檢查、音效對時）、[[29-Video-Processing-Automation-Skill-安裝]]（轉錄預設帶音訊對齊、Groq 限流與伺服器錯誤各有結束碼、固定影格率、暫存資料夾、專有名詞檢查模式）一併更新。

2026-11-28 更新（四）：簡報、聲音、影像其他技能照上游重新清點並補齊。[[26-HyperFrames-Skill-安裝]] 照上游現在的結構重建成 4 個技能（`hyperframes`、`hyperframes-cli`、`hyperframes-registry`、`remotion-to-hyperframes`），舊的 11 個技能內容收進 `hyperframes/references/`，舊版升級後要把舊資料夾移除；文件裡失效的 CLI 指令、和上游規定相反的寫法、被吃掉斜線的網址與連結都已修好，CLI 改從共用 launcher 跑，共用 loader 設 `HYPERFRAMES_SKIP_SKILLS=1`、`HYPERFRAMES_NO_TELEMETRY=1`。簡報：[[21-SOIL-General-Deck-Skill-安裝]] 交付前要有內容正確性紀錄（數值、公式、幾何、出處），[[19-SOIL-HTML-Deck-Skill-安裝]] 會擋鍵盤點不到的互動，三種簡報統一版型詞彙；[[20-SOIL-Image-Deck-Skill-安裝]]、[[38-YAML-Image-Deck-Skill-安裝]] 的樣張真的送進生圖引擎、殘留檔不再多一頁；[[22-Image-Generator-Skill-安裝]] 定共用的 AI 圖紀錄（收費用途擋不能商用的圖）。聲音：[[37-Voice-Reply-Skill-安裝]] 0.5.0 遇到臺語稿會停下來問；[[33-Audio-to-Markdown-Skill-安裝]] 的 Groq 路線也會分檔，新增 `--local-only` 與校稿自檢。影片：[[51-Code-Animation-Video-Skill-安裝]] 0.7.0 與 [[30-Video-Creation-Automation-Skill-安裝]] 的數學正確性改成必過關卡。[[14-Social-Cards-Skill-安裝]] 截圖前會擋文字溢出、圖片裁切與沒換掉的佔位字，字型離線載入。另修好 Item 12、23、35 安裝器預設路徑寫成自己指自己的錯誤。

2026-11-29 更新：[[14-Social-Cards-Skill-安裝]] 補齊 Noto Sans TC 的 500、900 字重（模板用到的字重都有實檔，不再落到相近字重），安裝時從官方 noto-cjk 下載四個字重。[[41-Clasp-Apps-Script-Skill-安裝]] 補上兩個會讓部署悄悄失敗的坑：Apps Script 網頁要用 `google.script.run` 呼叫後端；`appsscript.json` 改過又沒加 `--force` 時 `clasp push` 只印一行就以 0 結束、什麼都沒上傳，新增 `scripts/clasp_output_check.py` 判讀 clasp 的輸出（clasp 好幾種失敗都以 0 結束）。

2026-11-27 第三次更新：[[02-Codex-MCP-Essentials]] 新增選裝的〈Blender MCP〉（`ahujasid/blender-mcp`，MIT）與安裝器 `02-assets/blender-mcp/install.py`：外掛裝進 Blender 並啟用、三個 Agent 註冊 `blender`、關閉資料回傳，讓 Agent 能在開著的 Blender 裡即時排場景。[[34-Python-Tools-全域工具包安裝]] 的套件加上 `opencv-python-headless` 與 `playwright`，無頭 Chromium 用 `INSTALL_PLAYWRIGHT_BROWSER=1` 下載。[[30-Video-Creation-Automation-Skill-安裝]] 新增 `record_html.py`（離線網頁逐格錄成 H.264 MP4）；[[29-Video-Processing-Automation-Skill-安裝]] 的 OpenCV 備援燒字幕改輸出 H.264；[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.20.1）讓上游寫死 `.cuda()` 的工具在 Mac 留在 CPU（`poly_check --audio` 跑通），Blender 鏡位影片當 H3 參考實測可用，14 步實測約慢 1.4 倍。

2026-11-27 第二次更新：[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.23.1）採用上游的外部審核（`codex-review`）：交給人看完整成片前，用上游 `codex_review.py` 請 Codex CLI 唯讀審一輪，模型用全域預設（`--model gpt-6.1-sol`），Codex 是主 Agent 時改由 `claude -p` 或 `agy -p` 審；附件裡的本機路徑先換成檔名，`--attach`、`--image` 各寫一次接全部檔案。[[60-Rap-Battle-Skill-安裝]]（`rap-battle` 0.4.1）的自審指向同一節。

2026-11-27 更新：影像類上游全面核對後整合，目標是別台 Apple Silicon Mac 照著裝也能得到和上游一樣的結果。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.20.0）的 `film_mac.py` 新增 `tool` 子指令，用同一套環境跑上游任何一支審片或對決工具（framecheck、clipcheck、stutter、blurcheck、preflight、pron_guard、lyric_audit、dj_align 等），沒加 `--h3-size` 卻要剪接時會擋下試拍尺寸的片段，片資料夾在雲端同步位置時會提醒，上游副本也一併抓 `agent/`、`docs/`，讓 Mac 讀到的規則和實際跑的程式同一版。[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.23.0）改成三段式跑法、多人鏡只給首幀、慢推改用 `push_end`，並補〈上架包〉與〈外部審核〉兩節；[[60-Rap-Battle-Skill-安裝]]（`rap-battle` 0.4.0）歌詞與曲風一律用 `songtext` 的產出，修正 `yue_bpm` 的順序。[[51-Code-Animation-Video-Skill-安裝]]（`code-animation-video` 0.5.0）的解說片 AI 影片可在 Mac 本機 H3 拍（`--runner h3local`）；[[59-SOIL-Motion-Deck-Skill-安裝]]（`soil-motion-deck` 0.2.0）新增 `check_pptx_media.py` 離線核對影片與封面是否真的嵌進簡報；[[29-Video-Processing-Automation-Skill-安裝]] 剪片先寫本機再複製、剪後掃黑畫面、專有名詞勘誤改成必經關卡、燒字幕前逐字檢查字型、可選的 9:16 模糊背景版；[[30-Video-Creation-Automation-Skill-安裝]] 成片要驗 yuv420p、交付說明要寫 AI 參與。

2026-11-26 第八次更新：[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.19.0）的 `film_mac.py` 接上上游的 BreezyVoice 路線：短片在台詞設 `"voice_mode": "fixed"`、饒舌對決加 `DJ_TTS=breezyvoice`，就照上游用 Edge-TTS 答案卷、BreezyVoice 每句 8 個候選、聽寫加腔調挑選（文字會送到微軟 Edge-TTS；腔調比對用 MMS_FA，不能營利）。短片實測跑通；對決 DJ 有兩句 8 個候選都沒過上游的聽寫關卡，所以 Mac 的 DJ 仍先用 Ming。[[60-Rap-Battle-Skill-安裝]]（`rap-battle` 0.3.1）與 [[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.22.1）跟著補寫法。

2026-11-26 第七次更新：[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.18.1）的 Mac 版 Ming 改照上游分段：用參考聲音或內建聲音時一段最多 50 字（mlx-audio 預設 24 字，段尾的字會被收短；聲音設計仍是 24 字）。饒舌對決迷你場的 DJ 開場口白因此不再把「…微積分？」的「分」切短，重念後自審的 DJ 句尾檢查沒有再報。

2026-11-26 第六次更新：統一記憶體 64GB 的 Apple Silicon Mac 可以一個指令做整支短片或整場饒舌對決，不開 Colab。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.18.0）新增 `film_mac.py`（`check`、`new`、`run`）：原封不動地跑上游的 `make_film.py`／`make_battle.py`，只把只能在 NVIDIA 上跑的工具換成 Mac 本機元件（生圖 Codex CLI → Gemini → 本機 Qwen、Breeze TTS 2 與 Ming 用 mlx、YuE2 用 mlx-Yue、H3 用 GGUF、放大用 Apple 內建與 FlashVSR+、聽寫照上游走 faster-whisper），新增元件 `vcswap` 兼做聽寫與對齊環境，`h3motion` 加上多人白模（SAM 3.1）。實測三鏡短片 39 分鐘跑完 11 個階段、對決迷你場 13 個階段都跑完。[[60-Rap-Battle-Skill-安裝]]（`rap-battle` 0.3.0）〈跑在哪裡〉加上 Mac 本機這條，[[50-Local-AI-Short-Film-Skill-安裝]] 的 Mac 做片流程指向它。

2026-11-26 第五次更新：統一記憶體 64GB 的 Apple Silicon Mac 可以整支短片在本機做。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.17.0）的 Mac 本機元件補齊到十四個，新增〈Apple Silicon Mac 本機元件〉一節（門檻、下載量、能不能營利、安裝順序、踩坑）：`h3local`（MiniMax H3，unsloth GGUF＋ComfyUI，預設 DMAD 4 步）、`h3motion`（上游的舞蹈白模、動作 LoRA、換角色）、`h3facerefine`（遠景小臉修補）、`vcswap`（台詞換字）、`loratrain`（AI Toolkit 練角色 LoRA）、`upscale`、`breezetts`、`yue2`、`qwenimage` 等。上游的 H3 工具由 `h3_upstream.py`、換字由 `vc_swap_mac.py` 原封不動地執行，只在送出前換成 Mac 能跑的模型與節點；ComfyUI 核心節點在 MPS 的問題由 `comfy_mac_compat.py` 修補。[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.22.0）的〈Apple Silicon Mac 本機做片〉補上這些步驟。

2026-11-26 第四次更新：MiniMax Music 3 改成照上游只做純器樂配樂，不再用來唱詞歌。查過上游 `shanshiba-workflow`（2026-11-25 版）：配樂用 Music 3（YuE2 會夾人聲又不能商用），有人聲的歌照 Suno → YuE2 → ACE-Step。所以 [[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.12.0）的 `media_kit.py song` 改回只用 ACE-Step（拿掉第三次更新加的 `--engine` 與 Music 3 優先），新增 `media_kit.py score`，照上游 `music_scenes.py` 的做法做配樂：歌詞欄放約 14 個 `[Instrumental]` 標籤，caption 寫明不要人聲，做 3 版後用人聲分離挑人聲殘留最低的那一版。作者 Mac mini 實測：需要 60 秒的一段做 3 版連挑版約 13 分鐘，峰值 16.3GB。授權補正：Music 3 授權第 11 條要求公開發布的內容要清楚標示是機器生成，不論營利與否；營利作品另要標示「MiniMax-Music3」。`song-vocals.md` 改回第三次更新前的樣子，只加一句 Music 3 不用在唱詞歌；各項內嵌的 `video-tool-evaluation` catalog 同步。

2026-11-26 第三次更新：Mac 唱詞歌改成 MiniMax Music 3 優先，Ming 與本機 Drama 3 每次生成前先問參考音。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.11.0）新增 `music3` 元件：用 mlx-audio 跑社群轉好的 MiniMax Music 3（約 14GB），統一記憶體 32GB 以上，沒加 `--yes` 只列下載量。可商用，但營利作品要在畫面或片尾標示「MiniMax-Music3」。`media_kit.py song` 裝了 Music 3 就先用它，沒做出任何一版才自動改用 ACE-Step，`--engine acestep` 直接指定 ACE-Step。`--secs` 對 Music 3 是上限（最多 360 秒），模型唱完就停。作者 Mac mini 實測：8 句歌詞、上限 90 秒，兩版各約 2 分鐘，歌長 32–38 秒，記憶體峰值 16.9GB，8 句都唱到；兩版結尾都多唱一小段歌詞以外的聲音，要聽過再剪。`song-vocals.md` 與各項內嵌的 `video-tool-evaluation` catalog 同步。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.12）新增「沒有台灣腔可選時先問參考音」：Ming 與本機 Drama 3 沒有台灣腔的內建聲音，`engines.json` 設 `ask_ref: true` 的電腦，每次用它們生成前都會停下來（`stop=ref-ask`，exit 3），等使用者用 `--ref-set`（`engines.json` 的 `ref_sets`）或 `--ref-audio`／`--ref-text` 指定參考音；批次念稿可用環境變數 `VOICE_REPLY_REF_SET`。另有 `--list-ref-sets`、`--save-ref-set`。Ming 用文字描述做出的聲音只給 Ming 自己用，不當其他模型的參考音。[[09-個人助手設定]] 內嵌的聲音生成路由同步。離線測試新增 9 項，共 67 項通過。

2026-11-26 第二次更新：Fish Audio Drama 3 可以在 Apple Silicon Mac 本機念。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.10.0）新增 `drama3` 元件與 `media_kit.py drama3`：用 mlx-audio 跑社群轉好的 Drama 3 4-bit（約 24GB，Fish Audio Community License：年營收 50 萬美元以下可商用，要保留授權聲明與浮水印），統一記憶體 48GB 以上才裝（32GB 只放得下 3-bit，不在本流程內），沒加 `--yes` 只列下載量；裝好後離線執行，不開伺服器。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.11）的 `--engine drama3 --drama3-backend local` 多了 `mlx` 這種本機類型：`drama3-local check` 在 48GB 以上的 Apple Silicon Mac 回報 `route=mlx`（以前 Mac 一律停下），`plan` 印出 Mac 的安裝步驟，`voice --server mlx` 登記男女各一段參考聲音，`ping` 檢查本機是否裝好；文字不離開這台 Mac，失敗只退回 Apple 本機聲音，一樣只在點名時才用。[[09-個人助手設定]] 內嵌的聲音生成路由同步補上這條。作者 Mac mini（64GB）實測：每句含載入約 7 秒、記憶體峰值 25.8GB；繁體字直接念、Whisper 聽寫全對，`[語氣溫柔]` 這類指示有照著演、不會被念出來；用設計出來的台灣腔聲音當參考音，台灣腔有保留。離線測試新增 8 項，共 58 項通過。

2026-11-26 更新：Apple Silicon Mac 可以在本機改圖。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.9.0）新增 `qwenedit` 元件與 `media_kit.py edit`：用 mflux 跑社群轉好的 Qwen-Image-Edit-2511 q4（Apache-2.0，約 29GB），統一記憶體 48GB 以上才裝，沒加 `--yes` 只列下載量；裝好後完全離線，也不把提示詞寫進 PNG。注意 `--base-model` 要寫 `qwen-image-edit-2511`：模型卡範例寫的 `qwen-image-edit` 會套 2509 的設定，mflux 原始碼註明改動會糊掉或沒改到。預設 20 步，最忠於原圖（1024×1024 約 11 分鐘）；`--quality fast` 加 Lightning 4 步 LoRA（Apache-2.0，0.85GB），約 3 分鐘，但顏色會過飽和、改動旁可能有殘影，只用來試方向。mflux 預設把 LoRA 烘進 q4 權重時只保留 57%，結果更差，所以快速模式一律不烘焙。[[22-Image-Generator-Skill-安裝]] 新增〈本機改圖〉路線：Agent 沒有內建改圖工具、照片不能上傳或點名本機時用，只改現有的圖；實測有的照片會被整張重畫，所以驗收一定要和原圖並排比。各項內嵌的 `video-tool-evaluation` catalog 也補上這條路線。

2026-11-25 第四次更新：Apple Silicon Mac 可以在本機做唱詞歌。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.8.0）新增 `acestep` 元件與 `media_kit.py song`：用 ACE-Step 官方程式（MIT）跑 1.5 XL turbo，DiT、VAE 與 LM 都用 MLX；統一記憶體 32GB 以上才裝，48GB 以上再加 4B LM，下載量在安裝當下向 Hugging Face 查（約 30–38GB），沒加 `--yes` 只列大小。官方伺服器沒指定 LM 時會自己下載，所以 `song` 一律指定本機已有的 LM；伺服器只聽 127.0.0.1，做完自己關。`song-vocals.md` 的選路補上：不營利但這台跑不了 YuE2 時改用 ACE-Step；Mac 沒有上游的 `pick_song.py`，初篩改成先分出人聲再切窗聽寫。[[51-Code-Animation-Video-Skill-安裝]]（`code-animation-video` 0.4.8）與各項內嵌的 `video-tool-evaluation` catalog 改成以 `song-vocals.md`〈在哪裡跑〉為準，不再寫 Mac 不行。作者 Mac mini（64GB）實測：60 秒的歌每版約 72 秒，給的 BPM 與調性模型照用；兩版裡有一版副歌大半沒唱，所以要多做幾版再挑。

2026-11-25 第三次更新：Ming 的旁白可以有台灣腔。Ming 的約 70 個內建中文聲音都是中國口音，[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.7.1）的 `media_kit.py ming` 新增 `--instruct`（聲音設計，用文字描述聲音，例如台灣腔）。同一段描述每次跑出來的聲音都不同，所以只拿來試聽：使用者挑中的那一段存成 `engines.json` 的 `narration_refs` 參考音，之後每句旁白都照它克隆，整支片同一個聲音；[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.10）補上這個用法。設計出來的是合成聲音，當參考音不需要本人同意。作者 Mac mini 實測：男女各兩句新句子，每句約 2.3 秒，Whisper 聽寫全對，試聽確認克隆出來的句子台灣腔仍在。

2026-11-25 第二次更新：Apple Silicon Mac 可以在本機跑 Ming 3.0 配音。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.7.0）新增 `ming` 元件與 `media_kit.py ming`：用 mlx-audio 跑社群轉好的 `Ming-3.0-tts-0.5B-8bit`（MIT，約 1.5GB），念 6–8 秒的中文約 2 秒；Ming 遇到繁體字會念錯，所以送進模型前自動逐字轉簡體、數字轉國字，字幕與原稿不動。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.9）在 `engines.json` 打開 `ming` 又沒填 `command` 時自動用這個 runner；旁白沒有參考音時，可用 `ming.voices` 指定男女各一個內建聲音（使用者試聽後挑選，沒挑就跳過 Ming），克隆路線一律用本人參考音、不會換成內建聲音。作者 Mac mini 實測：離線測試 50 項通過，旁白與本機克隆各走一次真實流程，Whisper 聽寫一字不差。

2026-11-25 更新：[[54-Data-Review-Bridge-Skill-安裝]]（`data-review-bridge` 0.3.0）加上 Apple Silicon 本機審核路線：統一記憶體 48GB 以上的 Mac 用 Homebrew 的 llama.cpp 起兩個只聽本機的伺服器（Qwen3.8-27B 看文字圖片、Qwen3-ASR 聽錄音），資料不離開這台電腦、不花 Colab 單元。新增 `server download`（列出檔名與大小，同意才下載，下載後比對 sha256）、`server start`／`stop`／`status` 與 `review <run_id>`；上游 `bridge run --local` 不做語音辨識，實測會把含學號電話的語音留言判成通過，所以 Apple 上改用 `review`。另外補上本機審 PDF／xlsx 要的套件，macOS 的假資料改用內建中文語音與黑體。作者 Mac mini 實測：假資料 11/11、保留測試 6/6；防讀取 hook 沒有改動。

2026-11-23 更新：[[51-Code-Animation-Video-Skill-安裝]]（`code-animation-video` 0.4.7；0.4.6 是同日稍早不含 3D 的版本）A 模式可以做 3D 格：地形、分子、天體、立體圖形這類 2D 講不清楚的內容直接排成 three.js 格，接法在 `references/threejs-frames.md`、範本 `assets/explainer/three_scene.example.html`（three 用傳統 script 版的相容上限 r149，r161 起上游已拿掉這種格式）；`codex_images.py` 可用 `"_style"` 定畫風、`"refs"` 附定裝圖讓人物前後一致（參考圖限專案內）；`unify_frames.py` 重跑不再弄壞 worker 自己寫的字型規則；審查加上「配樂開／關 A/B 聽寫」與音效時間。[[59-SOIL-Motion-Deck-Skill-安裝]]（`soil-motion-deck` 0.1.3）選動畫頁時提示 3D 內容改用 code-animation-video 的 three.js 格；存檔改用 helper 的 `save()`，並新增 `fix_cjk_fonts.py`，避免表格中文在 PowerPoint 編輯畫面變成方框；兩者都不覆寫既有檔案。

2026-11-22 更新：[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.17.0）新增 RunPod 備案：Colab 開不到 G4 時，用使用者自己儲值的 RunPod 只跑 H3。新增 `runpod`、`runpod-ack` 兩個子指令，會扣錢的 `start`、`batch` 有四道關卡：先確認授權地區、看過預估金額再加 `--yes`、`batch` 要寫明 `--stop-after` 或 `--keep-running`、上一次沒正常結束（或上游換掉了原本的機器）時要先到 RunPod 網頁確認沒有沒人管的機器。金鑰只用 `~/.codex/secrets/runpod_api_key`（權限 600，腳本不讀內容）。說明在 `colab-cloud.md`〈Colab 開不到 G4 時：RunPod〉。

2026-11-17 第二次更新：[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.6.3）的 `kie_suno.py` 修好四個小問題：任務檔寫不進去時印出的救回內容改成純 ASCII，Windows 主控台遇到 emoji 歌名也不會中斷；歌名過長會自動截短，tag 最多 40 字元；下載檔名改成 `<歌名>+<tag>_v1.mp3`，不同歌名與 tag 不會再撞成同一個檔名（舊任務重跑 poll 會用新檔名再下載一份）；下載途中斷線改回報 `NET_FAIL`，重跑 poll 即可。

2026-11-17 更新：整合 11-16 上游比對的三項提案。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.6.2）的 `song-vocals.md`〈寫完歌詞先掃讀音〉補：辭典讀音、語音並列的字，以及辭典定的台灣音和大陸預設不同的字，判斷時看整個詞條，pypinyin 給的是大陸預設；音和大陸預設不同時，送去生成前先換成讀音明確的同音字，字幕維持原字。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.8）的〈Misread Words〉第 6、7 步寫明：念稿前先查表、交付前專門聽，都只算本機紀錄，其他團隊的紀錄只當候選。[[09-個人助手設定]] 內嵌的聲音生成路由改成 `local-ai-short-film` 念錯的修法與順序見該 skill。

2026-11-16 更新：每週上游比對。[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.16.2）的 `production-flow.md` 補：自己混音用 ffmpeg `loudnorm` 兩段式時，`linear=true` 做不到會自動退回動態模式，要固定增益就自己算增益加 `alimiter`、分段量響度；讀音檢查的兩個盲點（音高看不出聲母韻母、帶提示的聽寫會把錯字拉回）；克隆聲音念句首「AI」後的字容易歪的寫法。

2026-11-15 更新：改寫整合原專案團隊公開教學影片第 4–5 集。[[50-Local-AI-Short-Film-Skill-安裝]]（`local-ai-short-film` 0.16.1）新增〈審片與發布前的補充〉：開拍前請第一次讀的人看故事文字、手部動作鏡每秒看六格、念錯過的字交片前專門聽、成片分遍看，`licenses-and-limits.md` 新增〈公開前逐項查核〉（模型、經手服務、發布平台各查一次並記日期）；另定案三條：台詞與動作都完成後 H3 才自己換鏡時可剪掉鏡尾、念錯的句子先請人錄再用 Ming（限角色參考音本來就是那個人的錄音）、道具上的少量字可在首幀畫並逐字核對。[[53-Media-Asset-Kit-Skill-安裝]]（`media-asset-kit` 0.6.1）的 `song-vocals.md` 新增〈教材歌與修字的補充〉：先定教材範圍與順序、實測拍速、唱錯先在同一首借字、自測段答案唱到才出現；〈接回定稿〉定下順序：局部重唱回來的新版先整段連音樂換，試聽檢查沒過才改成只換人聲、伴奏不動。[[37-Voice-Reply-Skill-安裝]]（`voice-reply` 0.4.7）的〈Misread Words〉補不帶提示詞聽寫，並新增交付前專門聽換字表記過的字。

2026-11-13 第六次更新：[[53-Media-Asset-Kit-Skill-安裝]] 的 `media-asset-kit` 升到 0.5.0，把影片去人聲定成固定做法。分離一律用完整品質，`--fast` 只用在快速試聽。全片只用同一條伴奏，要保留的人聲從人聲軌依時間窗疊回。另外會補回節目在有人說話時壓低的配樂，否則人聲移除後背景會忽大忽小。新增 `scripts/vocal_bed.py`，輸出底軌與報告（對齊檢查、補回前後差距、峰值），程序、參數與驗證寫在 `references/dialogue-bed.md`。

2026-11-13 第五次更新：[[30-Video-Creation-Automation-Skill-安裝]] 的 `video-creation-automation` 踩坑清單新增〈Narration, Real Recordings And Music〉與〈Cloned Narration〉：空白依實際有聲起訖排列、旁白與真聲比「說話時音量」而非整體響度、補停頓不要插全靜音、配樂先做短樣本決定壓低方式、真聲本身有伴奏時與配樂交叉淡化、克隆旁白整份生成與跨版本拼接。共用的 `video-tool-evaluation` 工具目錄 `verify-hyperframes` 加註：`hyperframes snapshot` 在有 `GEMINI_API_KEY` 時預設把截圖送 Gemini 描述，私人素材加 `--describe false`；因此內嵌它的 Item 26、27、29、30、50、51、53 一併重新內嵌。

2026-11-13 第四次更新：[[37-Voice-Reply-Skill-安裝]] 的 `voice-reply` 升到 0.4.5，新增 `--breeze-speaker-boost`（或環境變數 `VOICE_REPLY_BREEZE_SPEAKER_BOOST=1`）：Breeze Blue 合成時送出 `voice_settings.use_speaker_boost`，讓克隆聲音更貼近樣本；預設關閉，log 會顯示 `speaker_boost=on|off`。

2026-11-13 第三次更新：Item 50（`local-ai-short-film` 0.14.9）與 Item 60（`rap-battle` 0.2.2）：叫人到別台電腦跑 `dj_redo` 的提示與說明，回程除了 `out/voice/ming`，在那台改過的 `battle.json` 也要帶回來蓋掉這台的（下一趟整個取代時，那台的改動會被移走）。

2026-11-13 第二次更新：Item 50（`local-ai-short-film` 0.14.8）與 Item 60（`rap-battle` 0.2.1）：叫人到有本機 runtime 的別台電腦跑 `dj_redo` 的提示與說明，改成帶過去時用這台的片資料夾整個取代那台的舊資料夾、做完再用那台的 `out/voice/ming` 整個取代這台的，兩邊都不合併；缺參考音時的換聲音提示另外寫明每一趟帶什麼，重念與 `--rebuild` 在那台接著做完。

2026-11-13 第一次更新：Item 60（`rap-battle` 0.2.0）加入 `scripts/dj_redo.py`：重念 DJ 口白時照順序做完重念、聽寫檢查、重新對齊、更新 `dj_align_orig.json` 與重插停頓，不再叫人手動清共用的對齊檔，中途停下時只重念沒過聽寫的句子，也能用 `--abandon` 把沒做完的一輪放回開始前的樣子；Item 50（`local-ai-short-film` 0.14.7）的 DJ 提示改指向它，對決片的 `colab film` 開跑前，本機有 `out/voice/ming/` 時讓本機改過的 DJ 口白、候選與對齊檔重新上傳、移走的不再被拿回來（整個資料夾不在時不比對，比對不了就先停下）；缺參考音卻已有口白時擋下含 `dj` 的 `film`，`pause_settings.json` 或 Ming 的 `asr_picks.json` 壞掉時先停下。

2026-11-12 第六次更新：Item 50（`local-ai-short-film` 0.14.6）重裝提示寫出重裝會更新或重新下載副本、重寫安裝狀態；`batch`、`hybrid` 的鏡頭路徑和上游一樣不展開 `~`；`HYBRID_KEEP` 那條補上同名舊機器的提醒。

2026-11-12 第五次更新：Item 50（`local-ai-short-film` 0.14.5）本機版缺 Colab CLI 或找不到副本時，照原本的版本加 `--colab-cli` 重裝；不會開雲端的 `hybrid` 在花費關卡與同意行的說法一致；`HYBRID_CHUNK`、`HYBRID_CLOUD_SHARE` 讀不懂時先停下。

2026-11-12 第四次更新：Item 50（`local-ai-short-film` 0.14.4）`install`、`status`、`record-runtime` 印的重跑指令也帶 `--home`；Windows 上含特殊字元的名稱與路徑改用雙引號；`hybrid` 的說明照 `COLAB_REUSE`、`HYBRID_KEEP` 的實際行為寫，接力鏡以外的鏡頭太少、不會開雲端時直接說明，中斷時的說明改成中斷後該做的事。

2026-11-12 第三次更新：Item 50（`local-ai-short-film` 0.14.3）`hybrid` 開跑前先查同名機器，查到開著的那台就不列進關機指令（上游不會用也不會關它）；用 `--home` 執行 `colab` 時，印出的下一步指令也帶上 `--home`；session 名稱被擋時，提醒同名的舊機器照樣扣單元。

2026-11-12 第二次更新：Item 50（`local-ai-short-film` 0.14.2）用 `--name` 開的機器，提示裡的 `pull`、`batch-pull`、`start`、`forget` 也帶上同一個 `--name`；會開機的指令只接受簡單的 session 名稱，`--name` 只能寫一次；`forget` 提示寫出片資料夾與檔案；`hybrid` 照 `COLAB_NAME` 列出每台的關機指令，並提醒開機安裝失敗時不會自動關機。

2026-11-12 更新：Item 50（`local-ai-short-film` 0.14.1）修正雲端狀態檢查的讀取時間差、film 中途停下與 `batch-pull` 遇 `--stop-after` 的提示，並把重傳的說明寫精確；用 `--name` 開的機器，腳本印出的 `stop`、`forget`、`status` 指令都會帶上同一個 `--name`。

2026-11-11 第四次更新：Item 50（`local-ai-short-film` 0.14.0）的 `film` 與完整安裝也在背景監看雲端：film 上傳後沒開跑或跑到一半死掉、完整安裝的程式死掉、或機器不在時，結束上游最多 2 小時的空等並說明下一步（重裝要先報價）；`batch` 監看不再把上游印出重試字樣的重傳誤判成沒解開；`batch --stop-after` 先檢查同一台機器上還沒拿回的片，`batch-pull` 拿回正常跑完的整批後照 `--stop-after` 關機。

2026-11-11 第三次更新：Item 50（`local-ai-short-film` 0.13.1）的上游 `start` 結束後腳本再查一次雲端，完整安裝與只裝 H3 失敗時各自給出正確的下一步；`batch` 上傳後雲端沒開跑、批次程式停了或跑太久時不再無限等，`batch-pull` 雲端還在跑時先拿回拍好的鏡、多半分得出機器已經換過一台；film 中途停了時 `pull` 拿回做好的部分；Item 50 安裝步驟補上不另外問花費的指令與沿革。

2026-11-11 第二次更新：Item 50（`local-ai-short-film` 0.13.0）的 `colab start`、`full-setup`、`smoke`、`batch`、`film` 開跑前先查雲端，上一次被中斷的安裝或 smoke 還在跑就等它跑完，不再起第二份；完整安裝有步驟失敗時停下讓使用者決定（`--accept-setup-failures`）；`batch` 加上中斷紀錄與新指令 `colab batch-pull`，同一台機器上的其他片還沒拿回時 `film` 也會擋下。Item 60（`rap-battle` 0.1.2）補上中斷後重跑的說明。

2026-11-11 更新：Item 50（`local-ai-short-film` 0.12.1）的 `colab pull` 會扣掉這一段已經跑過的時間，要繼續等時加 `--wait <分鐘>`；機器被收回時改認 Colab CLI 實際印的字樣，不再誤判成連不上而空等；審片約 15 分鐘內回來才留著機器（原本誤寫 4 分鐘），超過先 `keepalive`；腳本印出的指令一律寫成 `local_film_setup.py colab …`。Item 60（`rap-battle` 0.1.1）修正換歌時要重拍哪些鏡、補上可先移走的 H3 原始輸出與署名網址，相依補上 Item 09；聲音路由的 rap-battle 列補上營利作品用真人錄音的克隆條件。

2026-11-10 更新：新增 [[60-Rap-Battle-Skill-安裝]]，提供 rap-battle 饒舌對決影片流程；依賴 Items 09、50、53，只內嵌薄技能，範本由上游副本提供。同時 Item 50（`local-ai-short-film` 0.12.0）的 `colab` 加上對決資料夾關卡、`pull`、`forget`，Item 53（`media-asset-kit` 0.4.2）補 YuE2 的下載條件，工具評估表的唱詞歌那一列補上對決資料夾。

2026-10-31 更新（二）：要有人唱出歌詞的歌有了固定選路，放在 [[53-Media-Asset-Kit-Skill-安裝]] 的 `media-asset-kit` 0.2.0（`references/song-vocals.md`）：有 Suno 用 Suno；沒有時不營利用 YuE2（CC BY-NC 4.0），要營利或用途不確定用 ACE-Step 1.5 XL（MIT）。兩個開源模型都跑在 [[50-Local-AI-Short-Film-Skill-安裝]] 的上游副本，要一台裝好上游 runtime 的 NVIDIA 電腦；只有 Colab 的電腦目前不行。不接非官方 Suno API。共用 `video-tool-evaluation` 新增 `audio-song-generation` route（62 → 63），[[51-Code-Animation-Video-Skill-安裝]] 的歌詞 MV 流程與工具評估表同步，Items 26、27、29、30、50、51、53 的內嵌一併重建。

2026-10-31 更新：[[50-Local-AI-Short-Film-Skill-安裝]] 的 `local-ai-short-film` 升到 0.9.0：角色台詞改成照上游的軟體預設。有 Colab 或 NVIDIA 時，參考音由上游 Breeze TTS 2 設計或用有權利的錄音，H3 拿參考音自念，念錯的句子用 Ming、再用 BreezyVoice；工具無法使用時，參考音與台詞才改走 `voice-reply` 與 Breeze Blue 真人克隆。（同日稍早的 0.8.2 已加入本機＋Colab 預留鏡頭、雲端只補傳缺的檔，以及不把 API 金鑰與多個 Colab 帳號設定傳給上游腳本的防護。）

2026-10-24 更新（二）：[[58-Weekly-Update-Check-Skill-安裝]] 修正 shell 變數緊接中文標點時的解析錯誤，涵蓋報告結尾、檢查警告／失敗、Python 版本、npm 與 App 訊息。附 9 項離線回歸，確認成功／警告／失敗的計數與退出碼，以及 dry-run 不執行安裝器；沒有因此執行整機更新。

2026-10-24 更新：完成多輪缺口補強，沿用既有 15 個共用 skills，不增加新的技能入口。簡報補上 SOIL core／互動規格檢查、離線 HTML 起手式與無損素材內嵌；動畫簡報修正 HTML 保留、主題對比、中文字型與靜音剪片安全檢查；影片後製加入保守字幕切分、逐段人工校詞及 VFR 處理；短片強化時間軸報告、檔案雜湊與參數防繞過，另可用既有素材產生本機讀本。其餘補上學術與研究證據鏈、Gem 匯出轉接、資訊圖表分層與靜態 SVG 檢查、交接裝置判讀、YouTube 執行環境預檢、網站深層路由驗收與文件工具 smoke。NotebookLM 登入與 Google Workspace OAuth 分開診斷，資料庫政策只在已核准測試環境驗證。未自動安裝選用平台、升級本機 runtime、啟用雲端生成或擴權；來源基準與取捨保留於私有登錄。

2026-10-23 更新（九）：[[29-Video-Processing-Automation-Skill-安裝]] 的影片後製技能補上字幕孤尾修正、可選 `--audio` 靜音對齊，以及跨相鄰 SRT 區塊的詞彙校正（保留區塊數、編號與時間碼）。[[50-Local-AI-Short-Film-Skill-安裝]] 加入 `voice_mode` 安全檢查：使用 `voice-reply` 時各台詞鏡頭必須解析為 `fixed`，不繼承上游 `h3_ref` 預設。來源 commit 與刻意不採用項目記於私有 `knowledge/upstream-sources.md`。

2026-10-23 更新（八）：[[51-Code-Animation-Video-Skill-安裝]] 的 `code-animation-video` 修正為 0.4.2，旁白說明跟上 [[37-Voice-Reply-Skill-安裝]] 的 voice-reply 0.3.1：ElevenLabs 失敗的原因不再被截在 HTTP 標頭，`engines.json` 會記下完整的 `elevenlabs-failed:402:paid_plan_required:<說明>`，`DELIVERY.md` 照抄即可；想先確認 ElevenLabs 能不能用，跑 `voice-reply --engine elevenlabs --voice-gender female --no-fallback "測試一句"`，失敗就以 exit 1 結束，不會換成別的聲音。腳本沒有改動。

2026-10-23 更新（七）：[[37-Voice-Reply-Skill-安裝]] 的 `voice-reply` 修正為 0.3.1。ElevenLabs 失敗的原因以前被截在 HTTP 標頭、看不到本文，現在寫成 `elevenlabs-failed:<狀態碼>:<錯誤代碼>:<說明>`，例如 `402:paid_plan_required`（免費方案不能透過 API 使用 Anna Su 這類 library voice）；API key 一樣遮掉。新增 `--no-fallback`：只跑起點引擎，失敗就印原因並以 exit 1 結束，不會換成別的聲音，三個 Agent 用同一個參數。附離線單元測試 `scripts/tests/test_voice_reply.py`（用假的錯誤物件，不呼叫任何 TTS 服務）。

2026-10-23 更新（六）：[[51-Code-Animation-Video-Skill-安裝]] 的 `code-animation-video` 修正為 0.4.1。用一個全新 Agent 從零做一支 51 秒、6 格的解說片驗收，把它找到的問題修掉：平行製作的每一格可以在組裝前先看自己套色後的畫面（`preview_frames.py --frame`）；派工範本最後一節把和官方規則衝突的地方逐條講定，另附 preset 的繁中覆寫範本；照片圖說與來源字樣預設 32／28 px，手機讀得到；AI 影片沒有首幀也能先寫提示詞、先估價；`check_render.py` 不再把只有小元素在動的片段判成靜止；`subset_fonts.py --check` 列出字型缺的字；`find_images.py` 印出完整檔名。另外 HyperFrames 上游 10-21 退役了解說片依賴的官方工作流，`hf_official.py fetch` 改成自動使用最後一個還有它的版本、可用 `--ref` 釘版本，不會再蓋掉能用的快取。

2026-10-23 更新（五）：[[59-SOIL-Motion-Deck-Skill-安裝]] 新增 soil-motion-deck，整合 SOIL 教學規劃、配音動畫影片與可編輯 PPTX；依賴 Items 21、26、37、51，內嵌新技能、腳本與簡報範本。

2026-10-23 更新（四）：[[37-Voice-Reply-Skill-安裝]] 的 `voice-reply` 升到 0.3.0，Drama 3 多了本機伺服器用法：`--engine drama3 --drama3-backend local` 連到自己架在 NVIDIA 主機上的 Drama 3（官方 fish-speech＋FP8 權重要 48GB 以上顯示記憶體，或 SGLang-Omni＋官方 int4 權重，約 32GB 級顯卡），一樣只在點名時才用。新增 `drama3-local` 指令：先檢查主機跑不跑得動（不夠就停、不下載權重）、印出安裝指令、登記本人同意的參考聲音、確認伺服器。伺服器在同一台電腦時文字不離開；本機失敗只退回 Apple 本機聲音，不碰任何雲端。Item 37 本文新增〈Fish Audio Drama 3 設定〉，雲端與本機都寫在同一節。Mac 跑不動本機版；只用假伺服器驗證過，沒在真的 NVIDIA 主機上跑過。

2026-10-23 更新（三）：[[51-Code-Animation-Video-Skill-安裝]] 的 `code-animation-video` 升到 0.4.0，補上三個上游 repo 在 10-18 晚間的更新：ComfyUI 參考 runner `h3_runner.py`（本機或另一台電腦的 NVIDIA GPU 生成 AI 影片，`--check` 先查伺服器、節點和模型檔，`"draft": true` 快約 4 倍）、`review_times.py`（自動算每個子句結束前 0.15 秒的審查截圖時間）、Windows 相容（終端機不支援中文時腳本不會當掉；`codex_images.py` 改從 stdin 傳任務給 Codex）、`theme.py` 新增強調線條、`find_images.py` 記下授權網址並註明已裁切調色、全形冒號也切子句，以及 `theme.json` 欄位說明與六條新踩坑紀錄。

2026-10-23 更新（二）：[[37-Voice-Reply-Skill-安裝]] 的 `voice-reply` 升到 0.2.0，新增 Fish Audio Drama 3 雲端引擎 `--engine drama3`（文字會上傳，機密文字不能用），比照 Breeze Blue 只在使用者點名時才用，不進預設的男聲／女聲路線；金鑰用 `fish-voice` 存到本機 secrets，API 額度要另外儲值（網頁版每月免費額度不能給 API 用）。[[09-個人助手設定]] 公開版規則與聲音生成路由同步加上這一條。

2026-10-23 更新：[[09-個人助手設定]] 的 `arry-assistant` 升到 0.2.1，Obsidian 鏡像預設排除 `knowledge/` 底下的聲音 profile 資料夾：裡面有參考錄音，屬於生物特徵資料，不放進筆記庫。[[10-專案初始化工作模式]] 的說明一起更新。

2026-10-19 更新（四）：[[50-Local-AI-Short-Film-Skill-安裝]] 的 `local-ai-short-film` 升到 0.7.0，由真人擔任的角色可以直接配音：`film_voice_reply.py make` 加 `--profile 角色=<name>`，那個角色經 `voice-reply --breeze-profile` 用本人同意的克隆聲音念台詞，不用再先跑上游 `voices` 再手動換檔。其他角色照舊全片一個引擎，每個克隆角色自己用一個克隆引擎。Breeze Blue 失敗時幾秒內停下、保留念好的句子，由使用者選擇自己領額度後接著念，或加 `--local-clone` 讓整個角色改用本機 VoxCPM2（很慢）。機密台詞直接走本機，兩條都不通就停，不換成別人的聲音。片尾名單沒有標示 AI 克隆聲音時 `check` 會擋下。私人 voice ID 不寫進片資料夾。用假的 voice-reply 驗證過，沒花 Breeze 額度。

2026-10-19 更新（三）：[[50-Local-AI-Short-Film-Skill-安裝]] 的 `local-ai-short-film` 升到 0.6.0，角色台詞可以改用 `voice-reply`。新的 `film_voice_reply.py make` 依每個角色的男女聲逐句產生台詞，寫出上游後續步驟讀的 `out/voice_picks.json`，取代上游只會叫 BreezyVoice 的 `voices`；上游程式不用改。全片只用一個引擎（全是女聲從 ElevenLabs 開始，有男聲就用 Edge-TTS，機密台詞用本機語音），同一個角色不會中途換聲音。`check` 照上游算法核對 H3 秒數、時間軸、字幕起訖與片尾名單；`colab film` 會擋沒給 stage、含 `voices` 或沒通過檢查的呼叫。用範本片在本機模擬 H3 與剪接驗證過，沒開 Colab。Breeze 路線仍要使用者明確選才用。

2026-10-19 更新（二）：[[09-個人助手設定]] 內嵌的全域規則〈STT／TTS 全域選用偏好〉跟著 voice-reply 改寫：女聲 Edge 之後是本機 Apple 神經語音 Shufen，再來才是 `say`（Meijia）；男聲 Edge 之後是本機神經語音 Chenghan，沒有就停下來報錯、不用 Eloquence 聲音；機密文字用 `voice-reply --engine say --voice-gender female|male`，只用本機聲音。

2026-10-19 更新：[[37-Voice-Reply-Skill-安裝]] 的本機聲音改成試聽後選定的 Apple 神經語音：男聲 Chenghan、女聲 Shufen（系統設定顯示「聲音1」「聲音2」）。`say` 叫不到這兩個聲音，所以新增 `scripts/macos_voice.js`，用 `osascript` 合成（實測合成時沒有網路連線，`--engine say` 仍是不上傳的路線）。Eloquence 的聲音（Eddy、Reed、Flo 等）一律不用：男聲沒裝 Chenghan 時停下來報錯，不換成別的聲音；女聲沒裝 Shufen 時才退回 `say` 的 Meijia。新模式叫 `macos-neural`，Edge 失敗那一行改印 `fallback=macos`。[[51-Code-Animation-Video-Skill-安裝]] 跟著升到 0.3.2：旁白說明改成新路線，`narrate_lines.py` 落到任何本機聲音都會警告。

2026-10-19 更新：聲音生成路由定案。[[09-個人助手設定]] 新增知識檔 `聲音生成路由.md`（聲音種類、要先問什麼、引擎順序、指定人物、各 skill 呼叫點），公開版規則加一行指標；H3 首幀模式鏡頭有台詞時先告知並詢問（Items 50、51、53）；移除 `video-creation-automation` 直接呼叫 ElevenLabs 的 `elevenlabs_tts.py`，旁白一律走 `voice-reply`；7 個 skill 的備援順序補上 Apple 神經語音 Shufen／Chenghan、男聲最後停止報錯（Items 26、27、29、30、50、51、53）；[[27-Video-Spec-Builder-Skill-安裝]] 的 `video-spec-builder` 全面改為台灣繁體。

2026-10-18 更新（七）：[[51-Code-Animation-Video-Skill-安裝]] 改版為 0.3.1。voice-reply 修好後（更新（五）），`narrate_lines.py` 拿掉兩個暫時繞道：不再擋掉播放器（`voice-reply --out` 現在只存檔），也不再自己找台灣男聲（voice-reply 的男聲路線已會用）；`--play` 改成每句寫好後用 `afplay` 播一次，`engines.json` 另記 voice-reply 的 `warn=` 訊息。

2026-10-18 更新（七）：依「Breeze TTS 2、BreezyVoice 只在使用者明確要求時用」的規則，[[50-Local-AI-Short-Film-Skill-安裝]] 的 `local-ai-short-film` 升到 0.5.2：做短片不再自動走上游 Breeze 配音，跑配音階段前先問；改走 `voice-reply` 目前還不支援，選了就停在配音這一步。沒有 NVIDIA、H3 走雲端時，台詞預設 `voice-reply`，明確要求台灣腔才用 BreezyVoice。Item 09 公開版規則與 [[51-Code-Animation-Video-Skill-安裝]] 也同步加上這條規則。

2026-10-18 更新（六）：[[51-Code-Animation-Video-Skill-安裝]] 與 skill 的 `references/narration.md` 補上〈進階〉：Windows＋NVIDIA 電腦要用 Breeze TTS 2 配旁白時，照 [[50-Local-AI-Short-Film-Skill-安裝]] 的本機安裝；它是非商用授權，成片不能營利，預設旁白仍走 `voice-reply`。

2026-10-18 更新（五）：[[37-Voice-Reply-Skill-安裝]] 修三個實測問題。男聲路線的 macOS `say` 備援改用第一個已安裝的台灣男聲（Eddy、Reed、Rocko、Grandpa，以完整名稱指定），都沒有才用 Meijia 並警告，不再男聲變女聲；`--out` 在每條路線都只存檔、不播放（原本 Edge 整檔路線仍會播出來）；Edge 失敗時回報 edge-tts 版本，遇到 HTTP 403 另附升級指令。文件新增〈定期更新〉：voice-reply 的獨立 venv 不會被 Homebrew、npm、uv 更新，過舊的 edge-tts 會被微軟擋下而默默改用 `say`，建議每週重跑安裝器（例如加進 [[58-Weekly-Update-Check-Skill-安裝]] 的 `EXTRA_INSTALLERS`，排在 Item 34 前面）。（此段為當時紀錄，男聲的 `say` 備援已由 2026-10-19 定案的聲音路由取代：男聲在 Apple Chenghan 之後停止，不退到 `say`。）

2026-10-18 更新（四）：共用 `video-tool-evaluation` 新增 `asset-wikimedia-commons` route（61 → 62）：Wikimedia Commons 的自由授權照片，由 [[51-Code-Animation-Video-Skill-安裝]] 的 `find_images.py` 取得，只收公有領域、CC0、CC BY、CC BY-SA；作者、授權、來源寫進 `CREDITS.md` 並放上畫面，CC BY-SA 照片裁切或套色後仍是 CC BY-SA。之前這類照片只能在 `TOOL_EVALUATION.md` 多寫一列給人看，驗證腳本不會檢查；現在每支新影片都要評估這一列。`code-animation-video` 解說片流程的工具評估表同步改用正式 route，Items 26、27、29、30、50、51、53 的內嵌一併重建。

2026-10-18 更新（三）：[[51-Code-Animation-Video-Skill-安裝]] 改版為 0.3.0。以三個開源（MIT）的原理解說動畫工作流為主體，新增**旁白解說片**模式：一句旁白一格、畫面跟著子句揭示，用 HyperFrames 官方 faceless-explainer 腳本組裝，三色主題加單一字型（源石黑體），可加 Wikimedia 授權照片、生成圖與 MiniMax H3 AI 影片，每個子句截圖自我審查，成品另量響度；原本的歌詞 MV 與配樂短片保留為第二種模式。官方 skills 改放共用資料區、不跑 `hyperframes skills update`（它會寫進三個 Agent 共用的 skills 主版本），旁白一律走 voice-reply 男聲／女聲路線，字型一律取最新版。共用 `video-tool-evaluation` 的 `route-code-animation` 描述同步更新，Items 26、27、29、30、50、51、53 的內嵌一併重建。

2026-10-18 更新（二）：[[12-外部工具整合工作流]] 的 Notion `ntn` 路線依實際登入後的測試修正：`ntn pages get` 只靠 `ntn login` 就能讀成 Markdown（help 寫要 integration token 已不準，token 只在無人值守或寫入被拒時才建）；Agent 在非互動 shell 執行 `ntn` 要加 `< /dev/null`，否則 `ntn api` 會一直等輸入。

2026-10-18 更新：[[10-專案初始化工作模式]] 的 `shutdown-sync` 新增 `archive_cockpit.py`（收工時把 30 天以前的駕駛艙紀錄搬到同資料夾的封存篇；預設只預覽，內容不改、先備份並逐行比對），並規定 `HANDOFF.md`〈Current state〉每次重寫、不往下加；`check_skill_budget.py` 加 `--fix-codex`，收工時自動維護 Codex `config.toml` 裡的 `[[skills.config]]` 標記區塊（新出現的多餘項目加進去、失效路徑清掉）；`cockpit_digest.py` 改成最新一筆先印。[[11-Codex-Skill-Creator-工作流]] 改寫 description 截斷說明：截在幾個字要看清單項目數。

2026-10-17 更新（四）：[[10-專案初始化工作模式]] 的 `startup-sync` 新增兩支腳本：`check_skill_budget.py` 量共用資料夾的 skill description 與 Codex 實際收到的清單（項目太多時 Codex 會把每個 description 截短），`cockpit_digest.py` 開工時只讀駕駛艙開頭與最新一筆；踩坑修正補上駕駛艙封存，以及用 `[[skills.config]]` 隱藏 Claude 桌面版 `synced/` 與巢狀 `SKILL.md`。

2026-10-17 更新（三）：[[09-個人助手設定]] 新增〈第一次見面：稱呼、取名與協作慣例〉。`arry-assistant` 升到 0.2.0：首次啟用訪談第一題先問怎麼稱呼使用者、讓使用者自選說明方式（白話優先／半技術／專業精簡）、最後替助手取名；新增協作規則範本 `collaboration-block.template.md`（寫進 `MEMORY.md` 並在全域規則檔加一行指標），以及每次協作的慣例：先說計畫、說做不到之前先查、技術說明先畫 ASCII 圖、只打招呼時用名字回應並只提一件事；收尾改成請使用者開新對話叫助手名字打招呼。

2026-10-17 更新（二）：新增 [[58-Weekly-Update-Check-Skill-安裝]]，把作者自己的每週更新腳本改成可設定的可攜版本：通用引擎進全域 skill，本機專屬的安裝器、重啟、檢查與 npm 放行清單都放在設定檔（`--init-config` 建立、`--print-config` 檢查）；同日依新對話驗收修正 Item 47、55、56、57 的問題，並把 [[57-Stoic-Review-Skill-安裝]] 升到 0.2.0。

2026-10-17 更新：新增 [[55-Report-Page-Skill-安裝]]（把研究、方案比較或成果做成一頁可離線的視覺化 HTML，附範本、本機寫回存檔伺服器與規格檢查腳本）、[[56-Personal-Wiki-Skill-安裝]]（把 2～3 份個人素材整理成有公開／私人標記的第三人稱 Wiki，預覽可只輸出公開條目並擋下私人來源外洩）與 [[57-Stoic-Review-Skill-安裝]]（直接取材公版《沉思錄》《手冊》〈論憤怒〉的夜間復盤、晨間預演與情緒拆解，含危機停止條件）。[[47-Agent-Weekly-Review-Skill-安裝]] 升到 0.2.0：補上資料層健檢、追上週、修剪與本機 session 紀錄來源。[[09-個人助手設定]] 補上 `REPOS.md`、`我的工具清單.md`、`我的 AI 能幹清單.md` 三份範本，對應全域規則要求先查的三份索引檔。同日另有：Item 12 改用 Notion 官方 CLI `ntn` 並新增 Railway 路線、Item 16 新增裝置與時間 hook、額度監控與手機遠端說明，以及規劃模式交棒的交接紀錄。

2026-10-12 更新：[[50-Local-AI-Short-Film-Skill-安裝]]（0.5.1）與 [[54-Data-Review-Bridge-Skill-安裝]]（0.2.0）驗收後修正。兩支腳本的花費關卡原本可以用 `--na`、`--conf` 這類縮寫參數繞過，現在子指令前只接受完整寫法。Item 54 另外加上 Claude Code 與 Codex 共用的加強防讀取 hook（擋列目錄樹、萬用字元、沒給路徑的搜尋與 MCP 檔案工具，Python 啟動不了也擋）、上游錯誤訊息裡的檔名遮蔽、上游更新先審閱（`--accept-upstream`），以及本機審核的去向檢查。Codex 要信任專案並在 `/hooks` 信任 hook 才會執行。

2026-10-11 更新（二）：新增 [[54-Data-Review-Bridge-Skill-安裝]]。把一個私密資料審核橋接工具包成三 Agent 共用的 `data-review-bridge`：AI Agent 幫忙批次審核文字、表格、圖片、影片、錄音，但讀不到資料；判斷由開源模型千問在本機（NVIDIA 16GB 以上）或 Google Colab 上做，Agent 只寫審核標準、搬運資料、轉交編號與判定。安裝時拒絕把工作資料夾放在雲端同步資料夾，修好上游 Claude Code hook 在 macOS／Linux 不生效的問題並實測，開 Colab 或上傳資料前要使用者同意（`--yes`）。

2026-10-11 更新：[[50-Local-AI-Short-Film-Skill-安裝]] 加入上游第四個 repo「Google Colab 雲端版」。電腦跑不動 MiniMax H3（Mac、一般筆電、小顯卡）時，`install` 自動改裝 Colab 版：clone 副本並用 uv 裝 Google 官方的 Colab CLI；之後用 `local_film_setup.py colab` 把 H3 或整支片送到 Colab 的 G4 顯卡跑。腳本加了三道關卡：沒登入就停（登入由使用者本人在終端機做）、使用者沒確認 H3 授權地區風險就停（Colab G4 機房實測都在美國或歐盟，屬 H3 授權排除地區）、會花運算單元的指令沒有 `--yes` 就停。共用 `video-tool-evaluation` 新增 `gen-colab-ai-film`（route 60 → 61），Items 26、27、29、30、51、53 的內嵌同步更新。

2026-10-10 更新（三）：新增 [[53-Media-Asset-Kit-Skill-安裝]]。把做影片與聲音常用的五個元件包成三 Agent 共用的 `media-asset-kit`（影音素材工具箱）：CC0 音效庫、人聲／伴奏分離、MiniMax H3 雲端影片、BreezyVoice 台灣腔配音、Blender，沒有 NVIDIA 顯卡的電腦也能用。共用 `video-tool-evaluation` 新增五個 route，影片規劃的評估項目由 55 個變成 60 個；Item 50 的參考副本電腦改指向這裡的雲端 H3。

2026-10-10 更新（二）：新增 [[52-AI-Level-Check-Skill-安裝]]。把 Raymond Hou（雷蒙三十）的「AI 幾級了」評估工作流包成 Codex／Claude／AntiGravity 三 Agent 共用的 `ai-level-check` skill：掃本機對話紀錄（Claude Code、Codex、AntiGravity），含第 0 步隱私同意閘門、LV0–LV5 使用等級判準、四項系統驗證與 16 型人物誌分型，最後交付單檔 HTML 報告書。

2026-10-10 更新：新增 [[51-Code-Animation-Video-Skill-安裝]]。把作者自己寫的「用程式做動畫影片」需求範本做成 `code-animation-video` skill：給主題（可附歌曲與歌詞），Agent 自己先量音檔、寫逐鏡表、用 SVG／Canvas／HTML 時間軸做動畫，先算試片再算全片，最後用量測數字與抽查畫面驗收，交付 MP4、原始專案、SRT 與交付說明。同日共用 `video-tool-evaluation` 新增 `route-code-animation`，影片規劃的評估項目由 54 個變成 55 個。

2026-10-09 更新：新增 [[50-Local-AI-Short-Film-Skill-安裝]]。把一套依硬體分成三個 repo 的全本地 AI 短片工作流包成 `local-ai-short-film` skill：安裝前先量 VRAM 與 RAM，自動選對應版本；硬體不夠（例如 Mac）時先裝最高規格的參考副本，換到夠力的 Windows＋NVIDIA 電腦再重跑即可。同日共用 `video-tool-evaluation` 新增 `gen-local-ai-film` route，影片規劃的評估項目由 53 個變成 54 個。

2026-10-03 更新：新增 [[49-Deid-去識別化-Skill-安裝]]。作者自製的本機去識別化工具初版，包成三 Agent 共用的 `deid` skill：處理含個資的檔案時只用路徑呼叫本機工具、只讀乾淨版。人名補抓用的 CKIP 中文 NER 模型（GPL-3.0，約 16 MB）放在 `49-assets/`，不內嵌在文件裡；套件不鎖版本。同日 `sync-lazypack-embeds.py` 改為讓含 CRLF 的 `.bat`／`.cmd` 以 base64 原樣內嵌，`verify-lazypack-embeds.py` 也能比對 base64 區塊。本 repo 同日改為 Private。

2026-09-22 更新：[[48-Supabase-CLI-部署基礎安裝]] 升為 v1.1，補齊上游 Item 04 的逐項採用／替換／延後對照、非互動終端機的 `JSON output mode` 登入備援、macOS 剪貼簿安全流程、完整 PAT 外洩撤銷、未 link project 的空清單判讀，以及本次實測版本與 0 雲端變更基線。

2026-09-21 更新：新增 [[48-Supabase-CLI-部署基礎安裝]]。它依官方 CLI 與 Dashboard 實測重寫 MIT 上游 Item 04：以官方 CLI、原生憑證儲存、migration `--dry-run` 與明確部署確認為主；不安裝高權限 Supabase MCP、不要求 `service_role` key、不自動建立雲端專案。Dashboard 目前沒有 Google 登入按鈕，帳號可使用當下可見的 GitHub、ChatGPT、SSO 或 email/password 路線登入。

2026-09-20 更新：`agent-weekly-review` 已與 Obsidian 每週知識重整 automation 串接；automation 完成 vault 重整後先詢問是否執行協作復盤，確認後才執行，並仍只在對話輸出週報，使用者同意才寫檔。

2026-09-15 更新：新增 [[46-Cloudflare-D1-OAuth-安裝]]，將 `mathruffian-dot/cloudflare-d1-oauth-agent-guide` v1.1 與實際安裝經驗整合成一份可重跑的讀寫版 runbook。Wrangler 限定 `account:read`、`user:read`、`d1:write`，憑證存成加密檔、金鑰放在 OS keychain；Cloudflare API MCP 只核准 User、Account、Offline access、D1 Metadata Read、D1 Read、D1 Write 六項。驗收仍為 GET-only，空 D1 清單也算通過，不為證明寫入權限而建立或修改雲端資源。

2026-07-21 更新：Item 10 將 `HANDOFF.md` 收為開工必讀、收工必寫；Item 16 加入共享 `session-sync-checkpoint.sh`、三 Agent Python-tools 中立 bridge 與安全 shell loader，以可驗證 gate 執行 `chezmoi update`，並限制 `chezmoi add` 只用於新增白名單入口；Item 34 成為每台電腦重建共用 Python runtime 的主線項目。共享全域 skill 主版本固定為 `{{SYNC_ROOT}}/skills`，專案 skill 固定為 `<project-root>/000_Agent/skills`。

2026-07-28 更新：新增 [[39-Coach-Skill-安裝]]，把 Life Coach（實際 ID `future-coach`）、Voice Coach、Waki Brain、Productivity Coach 整理成私人新電腦安裝群組。Item 39 只公開安全安裝器與驗證器；四個私人 Skill 本體必須先由私人雲端同步到 `{{SYNC_ROOT}}`，不會內嵌到 public LazyPack。

2026-07-30 更新：新增 [[40-Engineering-Methods-Skill-Suite-安裝]]，把 `mattpocock/skills` 的 22 個穩定 engineering／productivity 方法改寫成 Codex、Claude、AntiGravity 共用套件；內建 `engineering-methods` 路由、`grill-me`、規格／ticket／TDD／review／debug／handoff 等 skills，以及只讀上游版本檢查與完整 41 項 manifest。19 個 deprecated、in-progress、misc、personal 項目只追蹤、不安裝。

2026-09-17 更新（二）：Item 09 改為內嵌維護者實際使用的全域規則公開版 `core-rules.md`（已有規則檔不覆蓋，另存範本比對）、上游來源登錄表範本，並新增兩個安裝決定（外部教材改寫後可否整合、出處記在哪）；Item 02 新增三個安裝決定（接哪些 Agent、開哪些服務與權限、Codex 同義 plugins）、擴權步驟與踩坑、`--check` 依實際權限驗證；Item 03 新增 `core.quotepath off`、commit 前三項檢查與選用的 Git 歷史字樣清除流程；Item 11 新增外部教材改寫比對腳本 `check_source_overlap.py` 並放寬 skill 驗證器的觸發語句判斷；Item 16 新增 `prepare-history-scrub.sh`。

2026-09-17 更新：Item 02 的 Google Workspace MCP 改為 Codex、Claude、AntiGravity 三 Agent 共用，安裝腳本新增 `--agent all|claude|codex|antigravity`，Codex 同義 Google plugins 改為停用，權限範圍加入 Docs、Sheets、Slides；Item 16 開工／收工 checkpoint 新增三 Agent MCP 一致性與 `AGENTS.override.md` 檢查。

2026-07-30 更新：Item 02 新增 Claude-first Google Workspace MCP 必要項。公開 LazyPack 內建 pinned `workspace-mcp` installer、loopback runner 與 macOS LaunchAgent template，預設只開 Drive／Gmail／Calendar core read-only；Codex 有官方 Google plugins 時不重複註冊同義 MCP，Claude 與 AntiGravity 使用各自原生 adapter。

2026-08-26 更新：新增 [[45-Agent-Dev-Coach-Skill-安裝]]，把「我想做一個 agent」帶成能跑的程式型 agent。五關各有出口交付物：需求拷問（一次一題、附建議答案）→ 規格書（成功標準可驗證、禁模糊詞）→ 切票（tracer bullet 垂直切片、標 `Blocked by`）→ TDD 實作（在工具與 prompt-vs-code 的縫上先寫失敗測試）→ 雙軸審查（Standards 與 Spec 分開審、不跨軸重排序），另附隨時可用的 PRD 打包。內嵌 `SKILL.md`、六份關卡 reference、spec schema、HTML 樣板、renderer／validator 與 Codex UI adapter。**相對上游來源修正了腳本路徑**：原版用相對路徑呼叫 `scripts/`，在學員專案內必定解析失敗；本 Item 改為腳本自我定位＋`SKILL.md` 先解析 skill root，三個 Agent 共用同一段解析法。

2026-08-25 更新：新增 [[44-Personal-Style-Loop-Skill-安裝]]，把「用我的語氣寫」變成可驗證的迴圈。校準題給 AI 的是當年的點子或提綱，真實發布版本由使用者保留當對照，AI 拿到題目但拿不到答案；保留題是沒寫過的新點子，測規則能否遷移。回饋採收斂式追問（三選一 → 二選一 → 只問一個具體句子），不問開放式的「哪裡不像」。內嵌 `SKILL.md`、風格素材庫 schema 與 Codex UI adapter。**使用者的作品本身不內嵌**：素材放各專案本地 `200_Reference/writing-samples/`，安裝時是空的，skill 會要求先補齊 2～3 篇再開始。

2026-08-22 更新：新增 [[43-Visual-Prompt-Kit-Skill-安裝]]，把文章轉成可直接生圖的視覺設計提案。以版位 × 風格 × 裝飾語言三個獨立維度組合，並用 `visual-dna.yaml` 鎖住整個系列的配色、字體階層與構圖上限；新增版位或風格是新增檔案，`SKILL.md` 不需要動。內嵌 `SKILL.md`、封面版位、日系現代風格、visual DNA schema、交棒契約與風格推薦腳本。**風格庫本身不內嵌**：skill 讀取的是使用者自備的外部風格庫，缺庫時走內建風格的無庫模式；受授權限制的風格資料不得放進本 repo。

2026-08-13 更新：新增 [[42-Speak-Human-TW-Skill-安裝]]，內嵌 MIT 授權的上游 `Raymondhou0917/speak-human-tw` v1.4.0，提供繁體中文對外文字的去 AI 味審稿與改寫。內嵌 `SKILL.md`、38 種痕跡模式庫、台灣在地化層、保護清單與 42 條 benchmark；上游 README 圖片、star history 腳本與 `.github/` 不內嵌。安裝版本把上游放在 frontmatter 頂層的 `version`、`author`、`tags`、`changelog` 收進 `metadata:` 以通過 Codex skill 驗證器，正文規則一字未改。

2026-08-12 更新：新增 [[41-Clasp-Apps-Script-Skill-安裝]]，將 clasp v3、Apps Script 原始碼同步、push 安全閘門與 Web App deployment 從 Item 28 抽成獨立 `clasp-setup`。Item 28 現在只負責 Netlify 與已驗證 GAS 後端的交接；預設 CLI-first，Clasp MCP 保留為明確要求才啟用的實驗路線。

## 先填這張設定表

開始前，先決定自己的路徑與帳號。後續所有文件都引用這張表。

| 變數 | 說明 | 範例 |
| --- | --- | --- |
| `{{USER_NAME}}` | 你的系統使用者名稱 | `alex` |
| `{{HOME}}` | 使用者家目錄 | 你的 home folder |
| `{{CODEX_HOME}}` | Codex 設定資料夾 | `{{HOME}}/.codex` |
| `{{CODEX_CONFIG}}` | Codex MCP 設定檔 | `{{CODEX_HOME}}/config.toml` |
| `{{CLAUDE_HOME}}` | Claude 設定資料夾 | `{{HOME}}/.claude` |
| `{{GEMINI_HOME}}` | AntiGravity / Gemini 家目錄 | `{{HOME}}/.gemini` |
| `{{GEMINI_CONFIG}}` | AntiGravity / Gemini 相容設定資料夾 | `{{GEMINI_HOME}}/config` |
| `{{CHEZMOI_SOURCE}}` | chezmoi source state | `{{HOME}}/.local/share/chezmoi` |
| `{{PYTHON_TOOLS_HOME}}` | 每台電腦的本機 Python tools runtime | `{{CODEX_HOME}}/python-tools` |
| `{{WORK_ROOT}}` | 專案工作根目錄 | `{{HOME}}/Projects` 或雲端硬碟內的工作資料夾 |
| `{{PROJECT_ROOT}}` | 目前要操作的單一專案資料夾 | `{{WORK_ROOT}}/my-project` |
| `{{SETUP_REPO}}` | 這份懶人包所在專案 | `{{WORK_ROOT}}/codex_installation` |
| `{{SETUP_REPO_NAME}}` | 這份懶人包 repo 名稱 | `codex_installation` |
| `{{ANTIGRAVITY_SETUP_REPO}}` | AntiGravity 懶人包所在專案 | `{{WORK_ROOT}}/antigravity_installation` |
| `{{SYNC_ROOT}}` | 三 Agent 共用的雲端內容主版本 | Google Drive／iCloud／Dropbox 內的同步資料夾（可沿用 `codex_symlink` 既有名稱） |
| `{{GLOBAL_RULES}}` | 可攜式全域核心規則主檔 | `{{SYNC_ROOT}}/core-rules.md` |
| `{{BACKUP_ROOT}}` | 本機備份位置 | `{{HOME}}` |
| `{{SECRETS_DIR}}` | 本機 secrets 資料夾 | `{{CODEX_HOME}}/secrets` |
| `{{LOCAL_BIN}}` | 使用者本機 CLI wrapper 資料夾 | `{{HOME}}` 底下的本機 bin 資料夾 |
| `{{DOWNLOADS_DIR}}` | 下載資料夾 | `{{HOME}}` 底下的下載資料夾 |
| `{{LOCAL_FILE_PATH}}` | 使用者貼上的單一檔案或資料夾路徑 | 只作為 placeholder，不寫作者實體路徑 |
| `{{OBSIDIAN_VAULT}}` | Obsidian vault 絕對路徑 | `{{HOME}}/Obsidian/secondbrain` |
| `{{OBSIDIAN_PROJECTS}}` | Obsidian 專案庫資料夾 | `{{OBSIDIAN_VAULT}}/專案庫` |
| `{{NOTEBOOKLM_OUTPUT}}` | NotebookLM 成品下載整理資料夾 | `{{HOME}}/Documents/NotebookLM` |
| `{{NOTEBOOKLM_MCP_COMMAND}}` | NotebookLM MCP 可執行檔 | `{{HOME}}/.local/bin/notebooklm-mcp` |
| `{{GITHUB_USER}}` | GitHub 帳號 | `alex-dev` |
| `{{GITHUB_EMAIL}}` | Git commit email | `123456+alex-dev@users.noreply.github.com` |
| `{{REPO_NAME}}` | GitHub repo 名稱 | `my-project` |
| `{{GOOGLE_ACCOUNT}}` | Google 帳號 | `alex@example.com` |
| `{{CLOUDFLARE_ACCOUNT_NAME}}` | 要授權的 Cloudflare Account 顯示名稱 | 只在本機核對，不把 email 或 Account ID 寫入公開文件 |
| `{{GOOGLE_WORKSPACE_MCP_CLIENT_ID_PATH}}` | Google Workspace MCP OAuth client ID 本機檔案 | `{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_id` |
| `{{GOOGLE_WORKSPACE_MCP_CLIENT_SECRET_PATH}}` | Google Workspace MCP OAuth client secret 本機檔案 | `{{CODEX_HOME}}/secrets/google_workspace_mcp_oauth_client_secret` |
| `{{GOOGLE_WORKSPACE_MCP_CREDENTIALS_DIR}}` | Google Workspace MCP OAuth token 本機目錄 | `{{CODEX_HOME}}/secrets/google_workspace_mcp_credentials` |
| `{{FIREBASE_PROJECT_ID}}` | Firebase 專案 ID | `my-project-12345` |
| `{{FIRECRAWL_API_KEY_SECRET_PATH}}` | Firecrawl API key 本機檔案 | `{{CODEX_HOME}}/secrets/firecrawl_api_key`；不寫進 repo |
| `{{FILESYSTEM_ALLOWED_DIR}}` | Filesystem MCP 最小授權資料夾 | `{{HOME}}/Documents` |
| `{{HOMEBREW_PREFIX}}` | Homebrew 安裝前綴 | 由 `brew --prefix` 取得 |
| `{{MCPVAULT_COMMAND}}` | Obsidian MCP 可執行檔 | `{{HOMEBREW_PREFIX}}/bin/mcpvault` |
| `{{ASSISTANT_NAME}}` | 個人助手名稱 | `我的助手` |
| `{{ASSISTANT_SKILL_NAME}}` | 個人助手 skill 名稱 | `my-assistant` |
| `{{ASSISTANT_ROOT}}` | 個人助手全域資料層 | `{{SYNC_ROOT}}` |
| `{{ASSISTANT_MEMORY}}` | 個人助手跨專案記憶 | `{{ASSISTANT_ROOT}}/memories/MEMORY.md` |
| `{{ASSISTANT_WORKFLOWS}}` | 個人助手跨專案 workflow 草稿 | `{{ASSISTANT_ROOT}}/workflows` |
| `{{SETUP_PROJECT_NAME}}` | 設定專案在 Obsidian 的名稱 | `codex_installation` |

後續文件若出現範例值，只能作為格式參考；下載者必須替換成自己的實際路徑與帳號。維護者新增或更新 LazyPack 時，必須把公開文件、內嵌 installer、scripts 與 templates 內的本機路徑改成上表 placeholder，並在完成前掃描確認沒有實體安裝目錄或帳號字串殘留。

## 安裝主線

照這個順序做，下載者可以從空白環境建立 Codex、Claude、AntiGravity 共用專案架構。即使當下尚未安裝其中某個 Agent，Item 16 仍會預先建好入口。不確定電腦現在缺什麼，先跑第零步 [[72-新手第零步-環境健檢]]（唯讀，不安裝任何東西）：

1. [[01-Codex-必裝-Skills-與-Plugins]]
2. [[02-Codex-MCP-Essentials]]（含三 Agent 共用 Google Workspace 與 Excalidraw MCP 必裝項）
3. [[03-連接-GitHub]]
4. [[04-建立第二大腦-Obsidian]]
5. [[05-第二大腦設定指南]]
6. [[06-連接-GitHub-與-Obsidian]]
7. [[07-連接-NotebookLM]]
8. [[08-連接-Firebase-資料庫]]
9. [[16-Codex-全域-Skills-跨裝置同步]]（chezmoi 必裝；建立 Agent 全域入口與三 Agent 共用 Python bridge）
10. [[34-Python-Tools-全域工具包安裝]]（每台電腦重建本機 runtime；不要同步 venv）
11. [[09-個人助手設定]]
12. [[10-專案初始化工作模式]]

## 進階模組

主線完成後，再依需求安裝：

12. [[11-Codex-Skill-Creator-工作流]]
13. [[12-外部工具整合工作流]]
14. [[13-Brainstorm-規劃模式]]
14. [[14-Social-Cards-Skill-安裝]]
15. [[15-Landing-Page-Skill-安裝]]
16. [[16-Codex-全域-Skills-跨裝置同步]]
17. [[17-RightProblem-Coach-Skill-安裝]]
18. [[18-Document-to-Markdown-Skill-安裝]]
19. [[19-SOIL-HTML-Deck-Skill-安裝]]
20. [[20-SOIL-Image-Deck-Skill-安裝]]
21. [[21-SOIL-General-Deck-Skill-安裝]]
22. [[22-Image-Generator-Skill-安裝]]
23. [[23-Visual-Note-Generator-Skill-安裝]]
24. [[24-Diary-Interview-Assistant-Skill-安裝]]
25. [[25-Gemini-Free-API-Skill-安裝]]
26. [[26-HyperFrames-Skill-安裝]]
27. [[27-Video-Spec-Builder-Skill-安裝]]
28. [[28-Netlify-Deploy-Skill-安裝]]
29. [[29-Video-Processing-Automation-Skill-安裝]]
30. [[30-Video-Creation-Automation-Skill-安裝]]
31. [[31-YouTube-Transcript-Collector-Skill-安裝]]
32. [[32-VoxCPM2-Voice-Cloner-Skill-安裝]]
33. [[33-Audio-to-Markdown-Skill-安裝]]
34. [[34-Python-Tools-全域工具包安裝]]
35. [[35-Taigi-Teaching-Agent-安裝]]
36. [[36-Voice-Input-Normalization]]
37. [[37-Voice-Reply-Skill-安裝]]
38. [[38-YAML-Image-Deck-Skill-安裝]]
39. [[39-Coach-Skill-安裝]]
40. [[40-Engineering-Methods-Skill-Suite-安裝]]
41. [[41-Clasp-Apps-Script-Skill-安裝]]
42. [[42-Speak-Human-TW-Skill-安裝]]
43. [[43-Visual-Prompt-Kit-Skill-安裝]]
44. [[44-Personal-Style-Loop-Skill-安裝]]
45. [[45-Agent-Dev-Coach-Skill-安裝]]
46. [[46-Cloudflare-D1-OAuth-安裝]]
47. [[47-Agent-Weekly-Review-Skill-安裝]]
48. [[48-Supabase-CLI-部署基礎安裝]]
49. [[49-Deid-去識別化-Skill-安裝]]
50. [[50-Local-AI-Short-Film-Skill-安裝]]
51. [[51-Code-Animation-Video-Skill-安裝]]
52. [[52-AI-Level-Check-Skill-安裝]]
53. [[53-Media-Asset-Kit-Skill-安裝]]
54. [[54-Data-Review-Bridge-Skill-安裝]]
55. [[55-Report-Page-Skill-安裝]]
56. [[56-Personal-Wiki-Skill-安裝]]
57. [[57-Stoic-Review-Skill-安裝]]
58. [[58-Weekly-Update-Check-Skill-安裝]]
59. [[59-SOIL-Motion-Deck-Skill-安裝]]
60. [[60-Rap-Battle-Skill-安裝]]
61. [[61-Math-Concept-Page-Skill-安裝]]
62. [[62-Math-Practice-Kit-Skill-安裝]]
63. [[63-AI-Study-Commander-Skill-安裝]]
64. [[64-Homework-Grader-Skill-安裝]]
65. [[65-Question-Bank-Builder-Skill-安裝]]
66. [[66-Mock-Exam-Builder-Skill-安裝]]
67. [[67-Learning-Diagnosis-Skill-安裝]]
68. [[68-Google-Flow-Video-Skill-安裝]]
69. [[69-Muse-Video-Skill-安裝]]
70. [[70-Motion-Craft-Skill-安裝]]
71. [[71-Reply-Drafter-Skill-安裝]]
72. [[72-新手第零步-環境健檢]]（不是 skill；開始前的唯讀健檢，建議最先跑）
73. [[73-Admin-Docs-Skill-安裝]]
74. [[74-Watch-Patrol-Skill-安裝]]

## 全域 Skills 安裝總表

公開可散布的全域 skill 完整內容已內嵌在對應的有序號懶人包文件中，不再另外提供獨立的 `skills/` 子目錄。安裝時請打開對應編號文件，使用文末「內建 Skill 完整安裝內容」。Item 39 是明確例外：它是私人來源橋接型安裝群組，只內建公開安全的 installer／verifier，不內嵌私人身份、記憶或購課內容。Item 40 則是公開的上游改寫套件，完整內嵌 27 個穩定 skills 與版本追蹤工具。Items 46、48 不是 skill，而是會修改本機或外部 OAuth 狀態的互動式安裝 runbook，不能當成無人值守腳本執行。

各文件手寫段落裡的指令片段，有些帶 `#` 開頭的說明行。macOS 預設的 zsh 在互動式終端機不把它當註解，貼上後會多印一行 `zsh: command not found: #`；這不影響其他行的結果，可以不理會（想讓它安靜，先執行一次 `setopt interactivecomments`）。會在條件不符時停下的片段（含 `set -e` 或 `exit`）都包在 `bash <<'…'` 到結尾那個字之間，整段一起複製，停下時只結束那一小段，不會關掉你的終端機。

```text
01：三 Agent 共用 `pdf`、`playwright` skills，並對 Codex／Claude／AntiGravity 各自的 plugins、connectors、MCP 與原生 browser 能力做 adapter 檢查
02：MCP / 外部工具 / CLI 連線，例如 Firecrawl、Filesystem、heptabase-cli，以及 pinned `workspace-mcp` 的 Drive／Gmail／Calendar core read-only 安裝資產
05：secondbrain-research-digest
07：notebooklm-architecture、presentation-workflow
09：arry-assistant
10：project-init-sync、startup-sync、shutdown-sync；開工必讀、收工必寫 `HANDOFF.md`，共用 Item 16 checkpoint
11：codex-skill-creator
12：tool-integration-workflow、cli-anything；包含「通道 x 鑰匙」判斷、Google Workspace 個人資料 OAuth 規則、常見服務路線、跨 Agent 設定入口，以及沒有現成工具時的 CLI-Anything 安裝與 fallback 指引
13：brainstorm；內建 Quick 規劃與 RDQ 四象限需求探索，原始 `lesson` 題庫已替換為機構工程 `mechanical`
14：social-cards
15：landing-page
16：cross-device-sync；chezmoi 必裝，負責 Codex／Claude／AntiGravity 原生入口與三 Agent 共用 Python-tools 中立 bridge／env loader／shell profile 標記區塊的 dry-run、備份、apply、驗證與新電腦重建；內建 session checkpoint、受控 update 與新入口 add 規則，不同步 venv
17：rightproblem-coach
18：doc-to-md
19：soil-html-deck
20：soil-image-deck
21：soil-general-deck
22：image-generator
23：visual-note-generator
24：diary-interview-assistant
25：gemini-free-api
26：HyperFrames 官方 skill suite + 共用 `video-tool-evaluation`：`hyperframes`、`hyperframes-cli`、`hyperframes-media`、`hyperframes-registry`、`website-to-hyperframes`、`remotion-to-hyperframes`、`gsap`、`animejs`、`css-animations`、`lottie`、`tailwind`、`three`、`typegpu`、`waapi`、`contribute-catalog`
27：video-tool-evaluation + video-spec-builder
28：netlify-deploy；官方 Netlify MCP／CLI、前端部署，以及與已驗證 Apps Script Web App 的交接邊界；不再擁有 clasp OAuth、push 或 deployment
29：video-tool-evaluation + video-processing-automation
30：video-tool-evaluation + video-creation-automation
31：youtube-transcript-collector
32：voxcpm2-voice-cloner
33：audio-to-md
34：Python teaching file tools global runtime；不是 skill，安裝 Word / Excel / PPT / PDF / OCR / 圖表 / 影音輔助 Python 套件，建立跨專案 wrapper，並在 macOS/Homebrew 上安裝 Tesseract、Ghostscript、Poppler、ffmpeg 等系統工具；技能 runtime 仍各自放在 `{{CODEX_HOME}}/<skill-name>`
35：Taigi Teaching Agent；不是 skill，安裝 `mathruffian-dot/taigi-teaching-agent` 臺語教材產生器、Python 3.12 專用 venv 與 Mac 入口 `taigi-teaching-agent`（辭典錄音與意傳語音、四個教師審核關卡，沒審完不能放行）
36：voice-input-normalization；語音輸入文字正規化跨 Agent 安裝，包含 Codex / Claude Code / AntiGravity-Gemini / OpenCode 的 dry-run、apply、remove、備份與 idempotent upsert；跨 Agent 全域設定規範已併入 Item 16 `cross-device-sync`
37：voice-reply；三 Agent 共用的 macOS 語音回覆 skill，優先 ElevenLabs，無法使用時自動切換 Edge-TTS，女聲最後退到 macOS `say` 離線備援、男聲在 Apple Chenghan 之後停止；Breeze Blue 公開聲音只在指定 `--engine breeze` 時使用；經本人同意的克隆聲音用 `--breeze-profile` 指定，先走 Breeze 雲端克隆、不足時改走本機 VoxCPM2；本機 runtime 沿用 `{{CODEX_HOME}}/voice-reply/.venv` 與 `{{CODEX_HOME}}/python-tools/bin`，但三個 Agent 都呼叫同一 wrapper
38：yaml-image-deck；通用 YAML-controlled image-first deck，不限定 SOIL；用固定視覺語法、受控版型、黃金樣張與逐頁 YAML 內容產生 NotebookLM-style 圖片式簡報
39：Coach Skill；私人來源橋接型安裝群組，驗證並啟用 `future-coach`、`voice-coach`、`waki-brain`、`productivity-coach`、`disc-insight-coach`；需要私人 `{{SYNC_ROOT}}`，公開 Item 不含五套私人 corpus
40：Engineering Methods Skill Suite；完整內嵌 `engineering-methods`、`grill-me` 與其他 25 個穩定工程／生產力 skills（共 27 個），追蹤 `mattpocock/skills` 全部 39 項來源，提供只讀更新檢查、跨 Agent adapters 與隔離驗證器
41：clasp-setup；共用 clasp v3 CLI 管理 Apps Script clone／pull、manifest、push 與 Web App deployment，包含專案 target、備份、上傳清單、OAuth／憑證檔與公開存取安全閘門
42：speak-human-tw；完整內嵌 MIT 授權上游 v1.4.0 的繁體中文去 AI 味 skill，含 38 種痕跡模式庫、誤殺邊界、台灣在地化層、五情境力度表、保護清單與 42 條 benchmark；強制「先列編號清單、等使用者勾選、才動筆或動檔案」
43：visual-prompt-kit；完整內嵌文章轉視覺設計提案的 skill，含封面、輪播、Concept Card、Landing Page 圖卡與第四週 HTML 版位；一般版位只出 brief，生圖交 image-generator。第四週直接繼承第三週已確認的文案、圖片配置、正式圖像與 visual DNA，不重複詢問上游內容或風格；Part 僅作內部防漏，會自動完成全部 Part、合併、圖片置換與驗收，只交付完整單一 CMS HTML，成品完成後才詢問一次發布目標。**風格庫為外部依賴、不內嵌**，缺庫時走內建風格的無庫模式
44：personal-style-loop；完整內嵌個人寫作風格訓練迴圈，含校準題／保留題的 Style Harness、收斂式回饋協議、風格素材庫 schema（`use_for`／`do_not_use_for` 與去識別化規則）與 Codex UI adapter；只學使用者自己的聲音，不模仿特定創作者。**使用者作品為外部依賴、不內嵌**，素材放各專案本地 `200_Reference/writing-samples/`，不足 2 篇時 skill 會停下來要求補齊
45：agent-dev-coach；完整內嵌 agent 開發五關教練，含六份關卡 reference（拷問／規格／切票／TDD／雙軸審查／PRD 打包）、`spec.schema.json`、HTML 樣板、renderer 與 validator（模糊詞與 schema 雙重把關）與 Codex UI adapter；腳本已改為自我定位，可從學員專案任意工作目錄以絕對路徑呼叫。與 Item 40 的邊界：Item 40 是使用者自己做事的工具箱，本 Item 是帶人的單一連續流程，多了教練話術、HC 標籤、`.agent-flow/` 狀態機與每關必須明確同意才前進的閘門
47：每週 AI 協作復盤 skill `agent-weekly-review`；跨 repo 收集 git 紀錄、HANDOFF、踩坑筆記與 skills 預算，數字＋分區＋最多三件待拍板，可與筆記庫每週整理串成同一份清單
46：Cloudflare + D1 OAuth 讀寫安裝；不是 skill，整合 Wrangler CLI、Cloudflare API MCP、Codex／Claude／AntiGravity adapters、六項 MCP 權限、OAuth 逾時防重複、新對話 GET-only 驗收與撤銷流程。為複製實測效果而授予 D1 Write，但安裝驗收不使用寫入能力
48：Supabase CLI 部署基礎；不是 skill，使用官方 CLI、Dashboard 登入與 CLI 原生憑證儲存，建立 `init → link → db push --remote --dry-run → 明確確認後部署` 的跨 Agent 共用路線（CLI v3 不加 `--remote` 會打本機 stack；shell 裡不可有 `SUPABASE_YES`）；含上游內容對照、非互動登入、PAT 外洩撤銷、空 project 清單判讀與實測基線；不安裝 MCP、不傳遞 `service_role` key、不自動建立雲端專案
49：deid；本機去識別化工具＋三 Agent 共用 skill。把姓名、電話、身分證、Email、車牌、地址、出生日期換成代號，健康、家庭、事件、金額與機構名稱刻意保留；不可逆、不留對照表、不連網。內嵌完整 macOS／Linux／Windows 安裝器與 skill，NER 模型（GPL-3.0）以 `49-assets/` 附檔提供
50：local-ai-short-film；AI 短劇工作流（Qwen 首幀、MiniMax H3 影片與角色自念台詞、Music 3 配樂）的三 Agent skill。跨平台硬體偵測決定 32GB／16GB VRAM 三個本機版中的哪一個，跑不動就改裝 Google Colab 雲端版（含 Colab CLI 與登入、授權地區、花費三道關卡）；新增 `video-tool-evaluation` 的 `gen-local-ai-film` 與 `gen-colab-ai-film` route；文字改寫自 CC BY-NC 4.0 上游，非商業使用
51：code-animation-video；用程式畫面做會動的影片，兩種模式：旁白解說片（子句對畫面、三色主題、授權照片與 AI 影片層、子句截圖審查與響度量測）與歌詞 MV／配樂短片（先量音檔、逐句時間表只用原稿、原創配樂、試片），自主完成並自我檢查；共用 `video-tool-evaluation` 的 `route-code-animation` 與 `asset-wikimedia-commons`
52：ai-level-check；讀本機真實的 AI 對話紀錄（Claude Code、Codex、AntiGravity），產出有證據、可追溯的 AI 使用能力報告。含第 0 步隱私同意閘門、collect.py 跨 Agent 紀錄掃描、LV0–LV5 使用等級判準、四項系統驗證、16 型人物誌（風格不是分數）與 report-skeleton.html 單檔 HTML 報告交付
53：media-asset-kit；影音素材工具箱，一支安裝腳本把元件（四個基本，Apple Silicon Mac 另有十四個）裝到每台機器的 `MEDIA_KIT_HOME`：58 個 CC0 真實錄音音效、BS-RoFormer 人聲／伴奏分離、BreezyVoice 台灣腔配音（Mac 用 CPU）、Ming 3.0 配音、Fish Audio Drama 3 配音、ACE-Step 1.5 唱詞歌、MiniMax Music 3 純器樂配樂、Qwen-Image-Edit-2511 本機改圖（後五個只限 Apple Silicon Mac，Drama 3 與改圖要 48GB 以上）、Blender，加上 MiniMax H3 雲端影片（先估價、使用者同意才送出）；`video-tool-evaluation` 新增五個 route
54：data-review-bridge；私密資料審核橋接，讓本機（Apple Silicon 48GB 以上用內建的 llama.cpp 路線，含語音辨識；NVIDIA 自己起伺服器）或 Colab 的千問（Qwen3.8-27B＋Qwen3-ASR）照 yes／no 審核標準審文字、圖片、影片、錄音，Agent 只看得到編號與判定。安裝腳本 clone 上游工作資料夾到本機（拒絕雲端同步資料夾，上游更新先審閱）、建 venv、修正上游 Claude Code hook 並加上 Claude Code 與 Codex 共用的加強 hook、實測 8 種讀法、需要時裝 Colab CLI、跑離線測試；Apple 路線另有模型下載（同意才下載、比對 sha256）與本機伺服器啟停；文字改寫自 CC BY-NC 4.0 上游，非商業使用
55：report-page；把要人決定或驗收的事排成一頁離線 HTML（挑選頁／交接頁／釐清頁，每項標球在誰手上），含深淺色與修字模式範本、只綁本機的寫回存檔伺服器與規格檢查腳本
56：personal-wiki；把 2～3 份個人素材整理成第三人稱、標明公開／私人並附行內引用的 Markdown Wiki，含離線預覽與只輸出公開條目的版本
57：stoic-review；依公版斯多葛原典（《沉思錄》《手冊》〈論憤怒〉）帶夜間復盤、晨間預演與情緒拆解，一次一題、結論由使用者寫，含危機停止條件
58：weekly-update-check；每週把 Homebrew formula 與 cask、npm 全域套件、uv 工具與 Python 更新到最新，再跑設定檔裡自訂的安裝器、重啟與檢查並產生報告；cask 先續傳下載並比對 SHA-256，App 正常關閉後重開，從不用 sudo
59：soil-motion-deck；依 SOIL 規劃教學，製作同內容的動畫影片與可編輯 PPTX，含靜音剪輯、封面與逐頁縮圖工具；需 Items 21、26、37、51，以及 Node.js、FFmpeg、Python、PptxGenJS
60：rap-battle；兩位人物各唱一首互嗆的橫式饒舌對決影片，接上游副本的編劇技能與範本，加上聲音路線、人工關卡與 Colab 授權花費關卡；需 Items 09、50、53，以及本機 runtime、Colab 單元或統一記憶體 64GB 的 Apple Silicon Mac
```

Coach Skill 的五個成員都屬擁有者的私人 Skill：`future-coach` 含個人身份與記憶路由，`voice-coach`、`waki-brain`、`productivity-coach`、`disc-insight-coach` 含私人課程或購課內容。它們只存在私人 `{{SYNC_ROOT}}/skills` 與 Obsidian 全域索引；Item 39 只提供安裝／驗證橋接，不提供可重建 corpus。這是隱私與內容權利邊界，不是 Agent 相容性限制。

路徑邊界固定如下：

| 類型 | 正式位置 | 用途 |
| --- | --- | --- |
| 可攜式全域核心規則 | `{{GLOBAL_RULES}}` | Codex、Claude、AntiGravity 共用的唯一內容主版本 |
| 跨 Agent 全域 skills | `{{SYNC_ROOT}}/skills` | 三個 Agent 共用的 skill package 主版本 |
| Chezmoi bootstrap | `{{CHEZMOI_SOURCE}}` | 維護三個 Agent 的原生規則／skills 入口 templates；不保存 secrets |
| Agent 原生入口 | `{{CODEX_HOME}}/*`、`{{CLAUDE_HOME}}/*`、`{{GEMINI_HOME}}/*` | symlink 到共享主版本，不複製內容 |
| LazyPack 安裝文件 | `{{SETUP_REPO}}/200_Reference/lazy-pack/<序號>-主題.md` | Items 01～50 依各文件標示內嵌公開可散布內容或提供可重跑 runbook；Item 39 只含私人來源橋接 installer／verifier |
| 全域 Python 工具 runtime | `{{CODEX_HOME}}/python-tools` | 每台電腦本機重建的 Python 工具 venv 與 wrapper；供 Codex／Claude／AntiGravity 和所有專案共用，Google Workspace MCP 也使用這個 runtime，不放模型或技能專屬 runtime |
| 三 Agent Python 中立入口 | `{{HOME}}/.local/share/agent-tools/python-tools` | Item 16 的 chezmoi symlink，指向該機器的 Python tools runtime；三個 Agent 都從它的 `bin` 呼叫相同 wrapper |
| 三 Agent Python env loader | `{{HOME}}/.config/agent-tools/python-tools.env` | Item 16 建立；透過不覆蓋既有內容的 `.zshenv`／`.zprofile`／`.profile`／`.bash_profile` 標記區塊載入 PATH |
| 個人助手全域入口 | `{{SYNC_ROOT}}/skills/{{ASSISTANT_SKILL_NAME}}` | 每次專案初始化都要帶入，用來讀取個人助手資料層並協助判斷 skill 歸屬 |
| 個人助手跨專案記憶 | `{{ASSISTANT_ROOT}}/memories` | 個人偏好、踩坑、跨專案可重用決策 |
| 個人助手跨專案 workflow | `{{ASSISTANT_ROOT}}/workflows` | 尚未升級成全域 skill 的 workflow 草稿 |
| 專案本地 skills | 各專案 `000_Agent/skills` | 只服務該專案的 assistant skill 或 workflow；這個資料夾本身就是專案可攜式 skill 包 |

不要把專案 `000_Agent/skills` symlink 到全域 skills。只有 `{{SYNC_ROOT}}/skills` 是共享主版本，各 Agent home 只保留 chezmoi 管理的原生入口。

任何新建或修改的 skill 都要做成可攜式版本：

- 全域 skill：同步 `{{SYNC_ROOT}}/skills/<skill-name>`、對應序號懶人包文件的內嵌安裝內容，與 Obsidian 全域 Skills 索引。
- 專案 skill：放在 `<project-root>/000_Agent/skills/<skill-name>`，保留完整 `SKILL.md`、references、scripts、assets；若該專案使用 Git，這個資料夾應跟著專案版本化。

維護者更新任何已內嵌的 source skills 後，執行 `python3 200_Reference/scripts/sync-lazypack-embeds.py` 重建自含式安裝區塊；若 source skills 不在 repo 同層的 `codex_symlink/skills`，先設定 `SYNC_SKILLS_ROOT`。重跑前後內容應保持 idempotent，完成後仍要做隔離安裝驗證。

公開可散布的有序號懶人包文件應自含需要安裝的 `SKILL.md`、`references/`、`scripts/`、`templates/`、`assets/`、`agents/` 或 package 檔內容。一般情況下，`node_modules/` 這類可重建相依套件不內嵌，改由安裝者在自己的電腦重建；但 `social-cards/node_modules/` 是本使用者指定保留的可攜式執行依賴特例。Item 39 因私人身份、記憶與購課授權，採「公開 installer／verifier＋私人 `{{SYNC_ROOT}}`」模式，不把私人 package 內嵌到公開文件。

建議安裝順序（這張表是「要裝時的先後」，不是要你從第一列一路裝到最後一列：前幾列的基礎項目先裝，其餘等真的要用到那件事再裝，裝了卻沒用過的技能只會讓 Agent 更難選對）：

| 順序 | Skill | 對應懶人包 | 狀態 |
| --- | --- | --- | --- |
| 1 | `cross-device-sync` | [[16-Codex-全域-Skills-跨裝置同步]] | 先設定 `{{SYNC_ROOT}}`；chezmoi 必裝，建立 Codex／Claude／AntiGravity 原生入口、Python-tools 中立 bridge 與 shell loader；含換模型腳本 |
| 2 | `codex-skill-creator` | [[11-Codex-Skill-Creator-工作流]] | 為相容舊觸發語意保留此 ID；產出必須同時支援三 Agent |
| 3 | `project-init-sync` | [[10-專案初始化工作模式]] | 可直接安裝；Agent profile 固定為 Codex＋Claude＋AntiGravity，不刪除未安裝者 |
| 4 | `startup-sync` | [[10-專案初始化工作模式]] | 必讀 `HANDOFF.md`，執行受控 chezmoi checkpoint，再以 live state 為準 |
| 5 | `shutdown-sync` | [[10-專案初始化工作模式]] | 必建／必更新 `HANDOFF.md`，執行 chezmoi status checkpoint；commit／push 照全域規則檔，沒寫就先問 |
| 6 | `arry-assistant` | [[09-個人助手設定]] | 個人助手模板；含 `agent-execution-strategy.md` 策略總入口，安裝時需改名與替換資料層路徑 |
| 7 | `secondbrain-research-digest` | [[05-第二大腦設定指南]] | 需設定 `{{OBSIDIAN_VAULT}}` |
| 8 | `tool-integration-workflow` / `cli-anything` | [[12-外部工具整合工作流]] | `tool-integration-workflow` 可直接安裝；`cli-anything` 同樣從 Item 12 文末內嵌內容安裝成三 Agent 共用 skill；`200_Reference/scripts/cli-anything/install_cli_anything.sh` 只裝 CLI-Hub 與參考用的上游原始碼，不動技能 |
| 9 | `brainstorm` | [[13-Brainstorm-規劃模式]] | 可直接安裝；單一入口先選 Quick／RDQ，RDQ 含機構工程題庫 |
| 10 | `heptabase-cli`／Explainer Studio | [[02-Codex-MCP-Essentials]] | 前者需 Heptabase 桌面版；後者有獨立 CLI 安裝器與外部官方依賴，三 Agent 共用 |
| 10a | Excalidraw MCP | [[02-Codex-MCP-Essentials]] | 三 Agent 必裝；Item 02 附可重跑的安裝器；互動畫面需客戶端支援 MCP Apps |
| 11 | Notion connector／plugin／MCP | [[01-Codex-必裝-Skills-與-Plugins]] | 分別使用三 Agent 的原生通道；缺少時記錄已核准 fallback |
| 12 | `pdf`／`playwright` skills 與 PDF／Browser 原生能力 | [[01-Codex-必裝-Skills-與-Plugins]] | `pdf` 與 `playwright` 列為三 Agent 共用必裝 skills；各 Agent 原生 PDF／browser 能力另做 adapter 檢查 |
| 13 | `rightproblem-coach` | [[17-RightProblem-Coach-Skill-安裝]] | 可直接安裝；包含問題規格書模板、HC 指南與分析框架 |
| 14 | `doc-to-md` | [[18-Document-to-Markdown-Skill-安裝]] | 完整內嵌安裝；文字／選用本機 OCR／VLM 自動分流，含逐頁校對、原文保護與安全打包 |
| 15 | `landing-page` | [[15-Landing-Page-Skill-安裝]] | 可直接安裝；支援引導生成與既有文案轉 CMS HTML，fallback 設計規則內建，UUPM 為選用 |
| 16 | `soil-html-deck` | [[19-SOIL-HTML-Deck-Skill-安裝]] | 可直接安裝；SOIL 互動 HTML 簡報 |
| 17 | `soil-image-deck` | [[20-SOIL-Image-Deck-Skill-安裝]] | 可直接安裝；SOIL 全圖像 PPTX |
| 18 | `soil-general-deck` | [[21-SOIL-General-Deck-Skill-安裝]] | 可直接安裝；SOIL 通用可編輯 PPTX |
| 19 | `yaml-image-deck` | [[38-YAML-Image-Deck-Skill-安裝]] | 可直接安裝；通用 YAML-controlled image-first deck，適合 NotebookLM-style 圖片式簡報、固定視覺語法、受控版型與黃金樣張，不限定 SOIL |
| 20 | `image-generator` | [[22-Image-Generator-Skill-安裝]] | 可直接安裝；優先當前 Agent 原生生圖／修圖能力，缺少時走已核准 fallback；Apple Silicon Mac 裝了 Item 53 的 `qwenedit` 時可在本機離線改圖 |
| 21 | `visual-note-generator` | [[23-Visual-Note-Generator-Skill-安裝]] | 可直接安裝；固定手繪筆記 Workflow、可替換 Style Profile、內建暖色教育型手繪預設風格（不含個人簽名）與 16:9／2K 驗收 |
| 22 | `diary-interview-assistant` | [[24-Diary-Interview-Assistant-Skill-安裝]] | 可直接安裝；間歇式日記訪談、寫作洞察與文章草稿提示 |
| 23 | `gemini-free-api` | [[25-Gemini-Free-API-Skill-安裝]] | 可直接安裝；Gemini API Free Tier、`GEMINI_API_KEY` 安全儲存、收費邊界與後端整合 |
| 24 | HyperFrames skill suite | [[26-HyperFrames-Skill-安裝]] | 可直接安裝；`hyperframes`、`hyperframes-cli`、`hyperframes-registry`、`remotion-to-hyperframes`、`agent-wrapped`（個人 AI 年度回顧片，第一次建置從 HeyGen CDN 下載素材）與共用 `video-tool-evaluation`，新影片與多步驟 composition 在實作前逐項評估工具 route（數量以 `--self-test` 為準）；HTML/CSS/media/seekable animation 到 MP4，實際 render 需 Node.js 22+ 與 FFmpeg |
| 25 | Video Spec Builder | [[27-Video-Spec-Builder-Skill-安裝]] | 可直接安裝；含共用工具評估（route 數以 `--self-test` 為準），追問影片需求、拆分鏡、產出 `TOOL_EVALUATION.md` 與可交給 HyperFrames 的 `video-spec.md` |
| 26 | `netlify-deploy` | [[28-Netlify-Deploy-Skill-安裝]] | 可直接安裝；官方 Netlify MCP／CLI、Netlify 前端部署，以及與 Item 41 已驗證 Apps Script Web App 的交接邊界 |
| 27 | `video-processing-automation` | [[29-Video-Processing-Automation-Skill-安裝]] | 要連同 Item 51 一起裝（成片量測與總覽圖在那裡）；先以共用 `video-tool-evaluation` 逐項評估工具 route（數量以 `--self-test` 為準），再把原始影片處理成上架包；正式轉錄照 Groq → 本機 WhisperX → faster-whisper → MacWhisper 的順序（兩人以上說話者不經 Groq），另含 Auto-Editor、FFmpeg Full 字幕／drawtext、BGM ducking、封面、metadata 與 ffprobe 驗收；不預設直式裁切 |
| 28 | `video-creation-automation` | [[30-Video-Creation-Automation-Skill-安裝]] | 要連同 Item 51 一起裝；沒有現成影片時先以共用 `video-tool-evaluation` 逐項評估工具 route（數量以 `--self-test` 為準），再生成腳本、設計、素材、旁白與 HyperFrames composition；含固定 TTS route、ImageMagick 與 Pexels；不預設直式裁切；已有影片多半轉用 `video-processing-automation`，有固定風格的真人片與多支生活片段合成一支留在這裡 |
| 29 | `youtube-transcript-collector` | [[31-YouTube-Transcript-Collector-Skill-安裝]] | 可直接安裝；頻道搜尋同時抓 `/videos` 與 `/streams` 並去重，先匯入 YouTube 影片總表，再判斷直播/中文字幕狀態，逐支抓取 `zh-TW` / `zh-Hant` 字幕 MD；web client 看不到字幕時可用 android player client fallback，並讓 `字幕 MD` 欄只放實際檔案連結 |
| 30 | `voxcpm2-voice-cloner` | [[32-VoxCPM2-Voice-Cloner-Skill-安裝]] | 可直接安裝；授權聲音克隆、合成聲音設計、Apple Silicon MPS／CUDA／CPU、本機 runtime／模型快取路由與 consent gate |
| 31 | `audio-to-md` | [[33-Audio-to-Markdown-Skill-安裝]] | 可直接安裝；Phase 1 正式轉錄照 Groq Whisper → 本機 WhisperX → faster-whisper → MacWhisper 的順序（素材要求 local-only 時跳過 Groq；兩人以上說話者不經 Groq、直接用 WhisperX；WhisperX 與 MacWhisper 是選配的本機備援，不由本 Item 安裝），將音訊／影片轉成 Markdown 逐字稿知識庫；Phase 2 由當前 Agent 依同一契約做逐段校稿、摘要與重點整理，需要的差異腳本記在 adapter |
| 32 | Python teaching file tools runtime | [[34-Python-Tools-全域工具包安裝]] | 可直接安裝；每台電腦建立 `{{CODEX_HOME}}/python-tools`，透過 Item 16 中立 bridge 供 Codex／Claude／AntiGravity 與所有專案共用 Word／Excel／PPT／PDF／OCR／圖表／影音輔助 Python 套件和 wrapper；內含完整 wrapper 來源矩陣，額外功能由 Items 12／18／32／33／35／37 補齊；macOS/Homebrew 會安裝 Tesseract、Ghostscript、Poppler、ffmpeg，LibreOffice 可用 `INSTALL_OFFICE_TOOLS=1` 按需安裝 |
| 33 | Taigi Teaching Agent | [[35-Taigi-Teaching-Agent-安裝]] | 可直接安裝；建立 `{{CODEX_HOME}}/python-tools/taigi-teaching-agent`、專用 Python 3.12 venv 與 `taigi-teaching-agent` wrapper，用於臺羅標音、辭典錄音與意傳語音、整套教材草稿，以及教師審核後才放行 |
| 34 | Voice Input Normalization | [[36-Voice-Input-Normalization]] | 可直接安裝；包含 `voice-input-normalization`，提供 Codex / Claude Code / AntiGravity-Gemini / OpenCode 的 dry-run、apply、remove、備份與 idempotent upsert；跨 Agent 全域設定規範歸 Item 16 `cross-device-sync` |
| 35 | Voice Reply | [[37-Voice-Reply-Skill-安裝]] | 可直接安裝；三 Agent 共用 macOS 語音回覆 wrapper；一般回覆從 Edge-TTS 開始，再用 Apple 神經語音，女聲最後退到 macOS `say`，男聲不退到 `say`；旁白與克隆另有引擎順序 |
| 36 | Coach Skill | [[39-Coach-Skill-安裝]] | 私人來源橋接；先同步私人 `{{SYNC_ROOT}}`，再一次驗證並啟用 `future-coach`、`voice-coach`、`waki-brain`、`productivity-coach`、`disc-insight-coach`，不從 public repo 下載私人 corpus |
| 37 | Engineering Methods Skill Suite | [[40-Engineering-Methods-Skill-Suite-安裝]] | 可直接安裝；27 個穩定工程／生產力 skills、跨 Agent adapters、完整上游 manifest 與只讀更新檢查；`grill-me` 是套件成員，`engineering-methods` 是統一路由 |
| 38 | `clasp-setup` | [[41-Clasp-Apps-Script-Skill-安裝]] | 可直接安裝；clasp v3 CLI-first，支援 Apps Script 既有／新專案、原始碼同步、push 閘門、deployment 與 API 返回 Web App URL；MCP 僅為明確要求才評估的實驗路線 |
| 39 | Cloudflare + D1 OAuth | [[46-Cloudflare-D1-OAuth-安裝]] | 互動式安裝 runbook；Wrangler 與 Cloudflare API MCP 取得 D1 讀寫權限，但驗收只列出 D1、只使用 GET；內含帳號衝突、keychain、六項選權、OAuth 逾時重試與三 Agent adapter |
| 40 | `agent-weekly-review` | [[47-Agent-Weekly-Review-Skill-安裝]] | 可直接安裝；每週協作復盤，唯讀收集跨 repo git 紀錄、HANDOFF、踩坑筆記與 skills 預算，預設只在對話輸出週報，使用者同意才寫檔 |
| 41 | Supabase CLI 部署基礎 | [[48-Supabase-CLI-部署基礎安裝]] | 可重跑安裝 runbook；含互動／非互動登入、PAT 安全處置、空清單判讀與上游對照，先 `--remote --dry-run` 預覽 migration、確認沒有 `SUPABASE_YES` 再部署，不預設安裝 MCP 或建立雲端專案 |
| 42 | `deid` | [[49-Deid-去識別化-Skill-安裝]] | 可直接安裝；先跑內嵌腳本寫入 skill，再執行 `install_deid.sh` 安裝 `~/.deid` 本機工具與桌面圖示；Agent 只用路徑呼叫、只讀乾淨版 |
| 43 | `local-ai-short-film` | [[50-Local-AI-Short-Film-Skill-安裝]] | 可直接安裝 skill；先跑 `local_film_setup.py detect` 量 GPU／VRAM／RAM／硬碟，`install` 依硬體 clone 對應版本的上游 repo。Windows＋NVIDIA 達標時才在使用者確認後照上游 `AGENT_SETUP.md` 安裝約 150GB 的 runtime；硬體不夠時改裝 Colab 版並用 uv 裝 Google Colab CLI，使用者本人登入、確認 H3 授權地區風險、同意每次花費後，才用 `colab` 子指令在 Colab G4 上跑；統一記憶體 64GB 的 Apple Silicon Mac 另可用 Item 53 的本機元件一個階段一個階段做；外部依賴：Google AI 方案或 Colab 運算單元 |
| 44 | `code-animation-video` | [[51-Code-Animation-Video-Skill-安裝]] | 可直接安裝；需要 Node.js 22 以上、FFmpeg、git。旁白解說片要 voice-reply（先問男聲女聲），AI 影片雲端 runner 要 media-asset-kit。給主題就自主做完：解說片子句對畫面、三色主題、子句截圖審查與響度量測；歌詞 MV 先量音檔、時間表只用原稿、先試片再全片；`check_render.py` 量測驗收。官方 HyperFrames skills 只放快取，所有指令加 `HYPERFRAMES_SKIP_SKILLS=1`，畫面預覽走不上傳的 `preview_frames.py` |
| 45 | `ai-level-check` | [[52-AI-Level-Check-Skill-安裝]] | 可直接安裝；只用 Python 3 標準庫。掃描本機對話紀錄，人打的字與自動化分開，依真實證據定級 LV0–LV5、系統驗證與 16 型人物誌，產出單檔可攜 HTML 報告書 |
| 46 | `media-asset-kit` | [[53-Media-Asset-Kit-Skill-安裝]] | 可直接安裝 skill；`media_kit.py install` 依元件安裝到 `MEDIA_KIT_HOME`，每個元件先檢查硬碟、下載可續傳並驗證（Apple Silicon Mac 另有十四個本機元件：配音 `ming`／`drama3`／`breezetts`、唱詞歌與配樂 `yue2`／`acestep`／`music3`、生圖改圖 `qwenimage`／`qwenedit`、`upscale`、H3 `h3local`／`h3motion`／`h3facerefine`、`vcswap`、`loratrain`；大元件不加 `--yes` 只列下載量，門檻與順序見 Item 53〈Apple Silicon Mac 本機元件〉）；MiniMax 需要使用者自己的付費金鑰，送出前一定先估價；另附 AI 唱詞歌選路（Suno → 不營利 YuE2 → 營利 ACE-Step 1.5 XL；NVIDIA 電腦跑在 Item 50 的上游副本，Apple Silicon Mac 用本工具箱的 `media_kit.py song` 跑 ACE-Step） |
| 47 | `data-review-bridge` | [[54-Data-Review-Bridge-Skill-安裝]] | 可直接安裝 skill；`review_bridge_setup.py install` 把上游工作資料夾 clone 到本機（不能在雲端同步資料夾）、建 venv、修正上游 hook 並加上 Claude Code 與 Codex 共用的加強 hook（Codex 要在 `/hooks` 信任）、實測 8 種讀法、跑離線測試；Apple Silicon 48GB 以上用 `server download`／`server start`／`review` 在本機審（模型檔同意才下載，約 23–32GB），NVIDIA 16GB 以上可自己起審核伺服器，否則用 uv 裝 Google Colab CLI，由使用者本人登入、同意每次花費與資料去向後才在 Colab G4 上審核；外部依賴：ffmpeg、llama.cpp（Apple 本機審核時）、Colab 運算單元（用 Colab 時） |
| 48 | `report-page` | [[55-Report-Page-Skill-安裝]] | 可直接安裝；只用 Python 3 標準庫。單檔 HTML 範本、`check_report.py` 規格檢查、`serve_report.py` 本機寫回存檔（只綁 127.0.0.1、覆蓋前備份） |
| 49 | `personal-wiki` | [[56-Personal-Wiki-Skill-安裝]] | 可直接安裝；只用 Python 3 標準庫。推薦放在 Obsidian vault；`build_preview.py` 產生本機預覽與只含公開條目的版本 |
| 50 | `stoic-review` | [[57-Stoic-Review-Skill-安裝]] | 可直接安裝；純對話，不需要外部套件；來源為公版原典與自行翻譯 |
| 51 | `weekly-update-check` | [[58-Weekly-Update-Check-Skill-安裝]] | 可直接安裝；macOS＋Homebrew。`--init-config` 建立設定檔，先 `--dry-run` 再 `--apply`；排程可用 Claude／Codex 排程任務或 launchd 範本 |
| 52 | `social-cards` | [[14-Social-Cards-Skill-安裝]] | 可直接安裝；把文章、筆記或網址轉成品牌風格的社群圖卡（CC BY-NC-SA 衍生，非商業） |
| 53 | `speak-human-tw` | [[42-Speak-Human-TW-Skill-安裝]] | 可直接安裝；內嵌 MIT 上游，繁體中文去 AI 味審稿與改寫 |
| 54 | `visual-prompt-kit` | [[43-Visual-Prompt-Kit-Skill-安裝]] | 可直接安裝；文章轉生圖設計提案，風格庫由使用者自備 |
| 55 | `personal-style-loop` | [[44-Personal-Style-Loop-Skill-安裝]] | 可直接安裝；用校準題與保留題訓練個人寫作風格，作品留在各專案本地，安裝時是空的 |
| 56 | `agent-dev-coach` | [[45-Agent-Dev-Coach-Skill-安裝]] | 可直接安裝；agent 開發五關教練（拷問、規格、切票、TDD、審查） |
| 57 | 其他內容製作類 skills | 對應序號文件 | 視需求安裝 |
| 58 | `soil-motion-deck` | [[59-SOIL-Motion-Deck-Skill-安裝]] | 可直接安裝技能包；完整製作需先安裝 Items 21／26／37／51（SOIL 簡報、HyperFrames／工具評估、voice-reply、code-animation-video）；Node.js 22 以上、FFmpeg、Python 3.10 以上；npm 於新簡報資料夾安裝 PptxGenJS；Windows 用 PowerPoint，macOS／Linux 用 LibreOffice＋Poppler 預覽 |
| 59 | `rap-battle` | [[60-Rap-Battle-Skill-安裝]] | 可直接安裝技能包；完整製作需先安裝 Items 09／50／53（聲音路由、上游副本與 Colab 關卡、唱詞歌），以及本機 runtime、Colab 單元或統一記憶體 64GB 的 Apple Silicon Mac（Item 53 的 Mac 本機元件） |
| 60 | `math-concept-page` | [[61-Math-Concept-Page-Skill-安裝]] | 可直接安裝；各科觀念教學頁（一頁一重點、離線可開；題型卡直接產生觀念頁；數學另有滑桿繪圖與幾何配圖）、一題教學、幾何配圖、教材 repo 查詢；Python 3.10、Node.js，Item 34 的 playwright／cairosvg；不需要 API key |
| 61 | `math-practice-kit` | [[62-Math-Practice-Kit-Skill-安裝]] | 需先安裝 Item 61（幾何配圖與教材查詢的唯一版本）；出題（各科 Word＋雙向細目表；照題型卡出題與盲測；數學另有 SymPy 驗答案）、八型小遊戲、單人理解型遊戲（分類進框各科可用）、熟練練習（數學、自然、社會）與誤解紀錄匯出；Item 34 的 python-docx、LibreOffice、Node.js；不需要 API key |
| 62 | `ai-study-commander` | [[63-AI-Study-Commander-Skill-安裝]] | 可直接安裝；純對話，不需要外部套件。各科讀書作戰計畫（戰場總覽、80/20 戰情室、SOP、逆推番茄鐘排程）與錯題本質透視拆解 |
| 63 | `homework-grader` | [[64-Homework-Grader-Skill-安裝]] | 可直接安裝；批改作業：考卷作答痕跡判讀（老師紅筆分開）、練習批改、作業與規準批改、證明題與學生畫圖的批改、會考寫作 0～6 級分、單選錯誤選項對到誘答與官方選答比例；答案等價由程式判斷，看不清不猜、低信心標需覆核；Item 34 的 sympy、Pillow；不需要 API key |
| 64 | `question-bank-builder` | [[65-Question-Bank-Builder-Skill-安裝]] | 可直接安裝；各科題庫建置（國小到高中，會考、學測、段考）：依來源順序蒐集歷屆試題（下載前先問）、整理成固定格式題庫、程式算卷面藍圖與出題率、誘答熱點、題型卡並試產驗卡；會考（`cap_import.py`）與學測（`ceec_import.py`）官方檔案匯入、卷型基準（`official_baseline.py`）、語料量測（`corpus.py`）、原題指紋（`fingerprint.py`）、出題範圍（`scope.py`：冊別、分科、代碼、題型卡、課本單元）、課綱原檔核對（`curriculum_import.py`）、整批標記合併（`labels.py`）、試產題盲解比對（`card_samples.py`）；讀 PDF 需要 Item 34 的 PyMuPDF |
| 65 | `mock-exam-builder` | [[66-Mock-Exam-Builder-Skill-安裝]] | 建議先安裝 Item 65（官方課綱、題庫、指紋與基準）；各科整份卷（國小到高中）：會考、學測、段考卷型排藍圖（可指定範圍，段考卷範圍外判錯誤）、可接續的出卷流程（`NEXT.md`）、分學習階段品質關卡、樣卷盲改、正式卷與段考版面 HTML／PDF＋QR＋版面檢查與出處標記、圖表地圖照片、考完換算會考參考等級；數學卷可交 Item 62 產生 Word；PDF 與照片需要 Item 34 的 playwright、PyMuPDF、Pillow 或本機 Chrome |
| 66 | `learning-diagnosis` | [[67-Learning-Diagnosis-Skill-安裝]] | 建議搭配 Items 64、66；學習紀錄診斷：彙整批改結果、卷子、練習遊戲與錯題總表，依學習內容代碼（英語國文分細項、社會自然合併主題、探究題看學習表現）找弱點、持續的誤解與走勢，產出補強卷代碼、建議交給哪個技能與複習日；只用 Python 標準函式庫；不需要 API key（先行建置，待真實紀錄校準） |
| 67 | `google-flow-video` | [[68-Google-Flow-Video-Skill-安裝]] | 可直接安裝 skill（同時內嵌 `video-tool-evaluation`）；`flow_setup.py install` 註冊三個 Agent 的 chrome-devtools MCP 並 clone 上游參考副本，`flow_setup.py chrome` 開 Flow 專用 Chrome 視窗，使用者在裡面自己登入 Google；外部依賴：Google AI Pro 或 Ultra（影片扣 Flow 點數）、Chrome 144 以上、Node.js 20 以上、ffmpeg；台詞交付前驗證選用 Item 37，上游審查工具選用 Item 34 的 numpy；說明文字為 CC BY-NC 4.0 衍生，非商業 |
| 68 | `muse-video` | [[69-Muse-Video-Skill-安裝]] | 可直接安裝 skill（同時內嵌共用的 `google-flow-video` 與 `video-tool-evaluation`，已裝 Item 68 的會更新到同一版）；`flow_setup.py install --skip-upstream` 註冊三個 Agent 的 chrome-devtools MCP，`flow_setup.py chrome --url https://muse.ai/` 開製片專用 Chrome 視窗，使用者在裡面自己登入 Muse；外部依賴：Muse 帳號（年滿 18 歲，用每週用量）、Chrome 144 以上、Node.js 20 以上、ffmpeg；固定中文旁白選用 Item 37，長鏡上字幕選用 Item 29，成片量測選用 Item 51；部分說明文字為 CC BY-NC 4.0 衍生，非商業 |
| 69 | `motion-craft` | [[70-Motion-Craft-Skill-安裝]] | 可直接安裝（完整內嵌，含約 1 MB 的純文字目錄資料）；只用 Python 3.9 以上的標準庫，唯讀、不連網、不需要 API key。動態做法目錄：`motion_pick.py` 依情境查轉場、字卡、節奏、圖解與網頁動態，`motion_review.py` 自查，`validate_catalog.py` 檢查目錄。做法整理自公開的開源專案並用自己的話重寫，來源與授權在技能內的 `references/`；沒標「已實跑」的條目用之前要先過 lint 並抽格看。只提供目錄，不產出成品；實作由 Items 51／30／29／59／19／15／55／61 等對應媒介的技能負責（選用） |
| 70 | `reply-drafter` | [[71-Reply-Drafter-Skill-安裝]] | 可直接安裝（完整內嵌）；只用 Python 3.9 以上的標準庫。讀懂來信、分類清單先給使用者確認、擬回信，只存草稿不寄出；`check_reply_draft.py` 本機檢查待填、稱呼與多出來的事實。外部依賴（選用）：Item 02 的本機 Google Workspace MCP（讀信與建立草稿；本 Item 不安裝它），沒有時走貼上來信、草稿寫成檔案的路線；語氣規則選用 Items 42、44。經信箱連線讀信與建立草稿尚未在真實信箱實跑 |
| 71 | 新手第零步：環境健檢（不是 skill） | [[72-新手第零步-環境健檢]] | 唯讀檢查，不安裝任何東西；文內內嵌 `env_doctor.py`（只用 Python 3.9 以上的標準庫）。逐項印「有／沒有／版本太舊／注意」與下一步該看的文件：作業系統、shell、git、`gh` 與登入狀態、Python、Node.js、npm、Homebrew、uv、chezmoi、三個 Agent 的命令列、雲端硬碟資料夾、設定資料夾與金鑰資料夾權限 |
| 72 | `admin-docs` | [[73-Admin-Docs-Skill-安裝]] | 可直接安裝（完整內嵌）；只用 Python 3.9 以上的標準庫，程式不連網，沒有外部服務。報價單、請款單、勞務報酬單與外包合約草稿（Markdown 加可列印的單檔 HTML）：`admin_docs.py` 算金額並自查，`rules.py` 管理要先查證的規則。外部前提：用含稅、扣繳或補充保費前，要先到官方網站查現行規定並寫入規則檔，沒查證會停下（結束代碼 2，預期行為）。成品是草稿；合約簽署前建議給律師看；含個資的檔不上傳。選用 Item 49 |
| 73 | `watch-patrol` | [[74-Watch-Patrol-Skill-安裝]] | 可直接安裝（完整內嵌）；只用 Python 3.9 以上的標準庫，沒有外部服務（只有自己列的公開網址會被 GET）。`patrol.py` 的 `validate`、`run`、`report`：看本機檔案、唯讀指令與公開網址，和上一輪比，只把變了的寫進本機日報。不叫模型、不通知、不修東西；安裝不建立排程，排程要自己設（做法在內嵌的 `references/scheduling.md`） |

## 共用前置條件

- 三 Agent 中至少一個目前可用，且可以開啟本機工作資料夾；Item 16 會預先建好三者入口。
- macOS / Linux / WSL 皆可參考；Windows 原生路徑需要自行改寫。
- 已安裝 Git。
- 需要 GitHub 時，安裝 GitHub CLI `gh` 並登入。
- 需要 Firebase 時，準備 Firebase / Google 帳號與一個 Firebase project。
- 需要 Firecrawl 時，準備 Firecrawl API key。
- 需要 Cloudflare + D1 時，準備本人可登入的 Cloudflare 帳號；D1 不需另外註冊，詳見 [[46-Cloudflare-D1-OAuth-安裝]]。
- 需要 Supabase 時，準備本人可登入的 Supabase Dashboard 帳號；登入提供者以 Dashboard 當下可見選項為準，詳見 [[48-Supabase-CLI-部署基礎安裝]]。
- 需要 Claude 使用 Google Drive／Gmail／Calendar 時，Item 02 的 Google Workspace MCP 是必要安裝；要先準備 `uv`、Python 3.12、Google Cloud OAuth Desktop client，並只啟用三個對應 API。
- Codex、Claude、AntiGravity 的 Google Drive／Gmail／Calendar 一律走 Item 02 的同一個本機 MCP；Codex 已啟用的 Google 官方 plugins 改為停用，避免同義工具並存；AntiGravity 以 `serverUrl` 連同一個 loopback endpoint。

## 共同安全規則

- 不把 `.env`、API key、token、密碼、Admin 憑證、個資或敏感資料寫入 repo 或 Obsidian 筆記。
- 需要 API key 的 MCP 只能記錄遮蔽範例，例如 `fc-***`。
- 「內建 Skill 完整安裝內容」的安裝腳本從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 是一整段，要一起複製貼上。腳本交給 bash 執行（macOS 與一般 Linux 內建），所以貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉你的終端機。
- 重跑任何 Item 的「內建 Skill 完整安裝內容」都會覆寫該技能的檔案。安裝腳本在覆寫前會把已存在的技能資料夾備份到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不備份；內容和上一份備份相同時沿用那一份，所以連續跑幾個含同一技能的 Item 不會各備一份），裝完列出和舊版內容不同的檔與舊版有而新版沒有的檔（不會刪除）；它不會合併你的修改。備份做不完時（例如技能裡有讀不了的檔）不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。個人設定（品牌、風格、詞彙、提示語）建議放在技能資料夾以外，例如專案資料夾或 `{{SYNC_ROOT}}/knowledge/`，更新時才不用搬回去；確定用不到的備份自己移到垃圾桶。
- Google Workspace OAuth client secret 與 OAuth token 只放在 `{{CODEX_HOME}}/secrets`；公開 LazyPack 只包含 installer 與 placeholder，不包含任何人的 OAuth client 或帳號授權。
- Cloudflare OAuth 由 Wrangler（加密憑證檔＋OS keychain 裡的金鑰）與各 Agent 客戶端自行管理；不複製、不讀取、不同步憑證檔或 keychain 內容。
- Supabase CLI PAT 由 CLI 的 OS 原生憑證儲存管理；不複製到 `{{SECRETS_DIR}}`、repo、MCP 設定、LazyPack 或任何 Agent 設定檔。
- 專案固定規則寫在專案根目錄 `AGENTS.md`。
- 可攜式全域核心規則寫在 `{{GLOBAL_RULES}}`；三個 Agent 的原生規則入口由 chezmoi 指向同一份主檔。
- 不要另外維護 `{{SYNC_ROOT}}/agents/AGENTS.md`，也不要在 Agent home 複製內容。
- 專案 `AGENTS.md` 是跨 Agent 規則主版本；Claude 專案 `CLAUDE.md` 只含 `@AGENTS.md`。共用專案用 `HANDOFF.md` 做最小現況交接。
- 實際進度、踩坑與下一步寫在 Obsidian 專案駕駛艙，不寫進專案 `AGENTS.md`。
- Obsidian 專案駕駛艙一律放在 `{{OBSIDIAN_PROJECTS}}/<專案名稱>/專案工作流程.md`。
- MCP 或 skills 設定改完後，通常要開新 Agent 對話或重啟對應 App 才會載入。
- MCP 共用服務契約保留目的、package、權限、secret 路由與驗證；Codex 使用 `{{CODEX_CONFIG}}`，Claude 與 AntiGravity 使用各自原生設定，不直接 symlink 不相容格式。
- 外部 / 第三方文件只作為轉換來源；需要全域觸發的正式 skill 放在 `{{SYNC_ROOT}}/skills`，專案本地 skills 放在對應的 `000_Agent/skills`。

## 檢查下載者是否已替換成功

設定前先搜尋整包：

```bash
rg -n "<舊使用者名稱>|<舊 GitHub 帳號>|<舊 Firebase project id>|<舊雲端硬碟路徑>" lazy-pack
```

合理結果：

- `{{...}}` 會出現在模板說明中。
- 不應該在你自己的設定檔、`AGENTS.md` 或實際專案檔裡留下別人的帳號、路徑或 Firebase project ID。

## 本版共同修正

- 專案名稱與資料夾盡量使用無空格命名，例如 `codex_installation`。
- Firebase Project ID 不能改名；資料夾改名後要同步更新 Firebase MCP 的 project directory。
- 個人助手設定以 `09-個人助手設定` 為準；舊 Agent Folder 文檔只作為轉換來源，不直接照做。
- Skill Creator 啟動包以 [[11-Codex-Skill-Creator-工作流]] 為準；外部／第三方 skill 教學只作為轉換來源，不直接照做。此項也支援把成功對話、prompt 或重複工作流萃取成三 Agent 共用 skill。
- 外部工具整合以 [[12-外部工具整合工作流]] 為準。
- Cloudflare + D1 OAuth 讀寫安裝與 GET-only 驗收以 [[46-Cloudflare-D1-OAuth-安裝]] 為準。
- Supabase CLI 安裝、登入、migration 預覽與部署安全閘門以 [[48-Supabase-CLI-部署基礎安裝]] 為準。
- Brainstorm 規劃模式以 [[13-Brainstorm-規劃模式]] 為準；`brainstorm` 是唯一入口，Quick 與 RDQ 為內建模式。
- Social Cards Skill 以 [[14-Social-Cards-Skill-安裝]] 為準。
- Landing Page skill 以 [[15-Landing-Page-Skill-安裝]] 為準。
- Codex 全域 skills 跨裝置同步與多 Agent 相容性健檢以 [[16-Codex-全域-Skills-跨裝置同步]] 為準。
- RightProblem Coach skill 以 [[17-RightProblem-Coach-Skill-安裝]] 為準。
- Document to Markdown skill 以 [[18-Document-to-Markdown-Skill-安裝]] 為準。
- SOIL HTML Deck skill 以 [[19-SOIL-HTML-Deck-Skill-安裝]] 為準。
- SOIL Image Deck skill 以 [[20-SOIL-Image-Deck-Skill-安裝]] 為準。
- SOIL General Deck skill 以 [[21-SOIL-General-Deck-Skill-安裝]] 為準。
- YAML Image Deck skill 以 [[38-YAML-Image-Deck-Skill-安裝]] 為準；它是通用 YAML 圖片式簡報，不取代 SOIL 三組 skills。
- Coach Skill 私人教練安裝群組以 [[39-Coach-Skill-安裝]] 為準；公開文件只提供安裝與驗證橋接，五個私人 Skill 本體必須由擁有者的私人 `{{SYNC_ROOT}}` 同步。
- Image Generator skill 以 [[22-Image-Generator-Skill-安裝]] 為準。
- 2026-05-24 起，公開可散布的有序號懶人包文件本身內嵌對應全域 skill 的完整安裝內容；Item 39 是私人來源例外，必須先取得擁有者自己的私人雲端 `{{SYNC_ROOT}}`，public repo 不提供五套私人 corpus。
- Diary Interview Assistant Skill 以 [[24-Diary-Interview-Assistant-Skill-安裝]] 為準。
- Gemini Free API Skill 以 [[25-Gemini-Free-API-Skill-安裝]] 為準。
- HyperFrames Skill suite 以 [[26-HyperFrames-Skill-安裝]] 為準。
- Video Spec Builder Skill 以 [[27-Video-Spec-Builder-Skill-安裝]] 為準。
- Netlify Deploy Skill 以 [[28-Netlify-Deploy-Skill-安裝]] 為準。
- Clasp + Apps Script Skill 以 [[41-Clasp-Apps-Script-Skill-安裝]] 為準；Item 28 只接收已驗證 Web App URL 與 HTTP contract。
- Video Processing Automation Skill 以 [[29-Video-Processing-Automation-Skill-安裝]] 為準。
- Video Creation Automation Skill 以 [[30-Video-Creation-Automation-Skill-安裝]] 為準。
- YouTube Transcript Collector Skill 以 [[31-YouTube-Transcript-Collector-Skill-安裝]] 為準。
- VoxCPM2 Voice Cloner Skill 以 [[32-VoxCPM2-Voice-Cloner-Skill-安裝]] 為準；runtime／模型快取放本機 Codex runtime，reusable voice profile 放全域助手資產，生成音檔放當次專案資料夾並排除 Git。
