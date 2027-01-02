# 專案交接

## Current state

快照（2027-01-02 08:30 週六技能自我檢查後更新）。這裡只寫下一次開工要知道的現況，每項一行；專案固定邊界在 `AGENTS.md`，待辦、不做的與只有本人能做的在 `100_Todo/backlog.md`，各次經過在 Obsidian 駕駛艙 `專案庫/codex_installation/專案工作流程.md`。

- **Repo 與 LazyPack**：main，GitHub Public。2027-01-02 08:30 內嵌與主版本逐檔相同、版本寫死 0、Obsidian 懶人包鏡像一致（發布規則見 `AGENTS.md`）。
- **上游核對**：各群組最近一輪都做完並推送（紀錄在 `codex_symlink/knowledge/upstream-sources.md`）；程式判斷不了、要人看的在 `100_Todo/backlog.md`〈已知限制〉。`math-classroom-kit` 上游回 404，本機副本與 straight-a 的雲端共用副本可能是僅存的，不要刪（`knowledge/REPOS.md`）。
- **排程**（都在 Claude）：週一 mathruffian、週三外部教材、週五 Engineering Methods、週六技能自我檢查、週日每週更新接 vendor／extra，加每日日記 `daily-diary`；自動執行範圍照 `upstream-refresh/references/auto-execute.md`，執行紀錄在 `~/.local/share/agent-tools/schedule-runs/`。
- **模型**：選型照 `core-rules.md`〈跨環境與腳本執行一致性規範〉；換模型用 `cross-device-sync/scripts/switch-agent-model.py`（見 Next action）。
- **安全防線**：三個 Agent 的危險指令 hook、deid 讀檔 hook 與 commit 機密掃描都已註冊並信任（`GUARDRAILS_RESULT=ok`）；細節與已知行為見 `cross-device-sync/references/agent-guardrails.md`。推送前檢查的紀錄約 01-15 看、紅旗詞計數約 01-29 看。
- **Drive 上的 git**：兩台不要同時在同一個 repo 跑 git；出現鎖檔或雲端硬碟副本時跑 `startup-sync/scripts/git_index_guard.py`。
- **聲音**：路由只寫在 `knowledge/聲音生成路由.md`；要扣點數的（Kie）先報點數、同意才送。
- **各技能現況**：看各技能的 `SKILL.md` 與 `references/`，這裡不列版本；個人風格主版本 `knowledge/arry-personal-style.yaml`，素材庫清單 `knowledge/<sfx|bgm|broll>-library/CATALOG.md`。用 deid 0.8.10 以前的版本處理過名單、圖片或一次多個檔的，要再看一遍。
- **MacBook Air**：有自己的每週排程 `weekly-update-check-air`（週日 08:00，只更新本機工具、不 commit）；那台待做的兩件見 Next action。
- **雲端與帳號**：Firestore `codex-4e80b` deny-all；工具與服務的接法見 `knowledge/我的工具清單.md`；nlm 在每週更新換了 Python 後要本人按一次鑰匙圈。
- **資料層**：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉）；`codex_symlink` 不在 Git，舊版靠 `backups/`（保留 7 天）與 LazyPack 的 Git 紀錄。
- **不測與視為通過**：Windows、Linux、iPad／iPhone 實機、Colab、要另外付錢的項目一律不測，逐項在 `100_Todo/backlog.md`〈依本人決定不做或不測〉；Linux 測試虛擬機已移除，不要重建。
- **精簡前的背景說明**（各技能版本與做過的事、兩台電腦的聲音與帳號設定、經過）：逐字在駕駛艙 `專案庫/codex_installation/交接檔背景說明.md`，是 2027-01-01 的快照，用到才讀。

## Next action

- **決定紀錄在駕駛艙，這裡不逐條寫**：各輪「已自動決定」與 Arry 的決定在 Obsidian `專案庫/codex_installation/決策紀錄.md`（依日期分節，2026-12-12 至 2027-01-02 共 15 節）；都是做完的取捨、不是待辦，要改請說，沒說就下一輪不重問。要改某個決定或碰到相關技能時才讀。最近一輪新增：2027-01-02 週六技能自我檢查 8 項。
- **接著要做（Agent）**：① 01-02 03:23 提交的第四批（防護 hook、`deid`、影片臉框）還沒有獨立複驗，那個對話裡也有一題等 Arry 回答（沒有臉框資料的直式片燒字幕後要寫理由才能交付，要維持嗎）；② 看五個排程的執行紀錄（`~/.local/share/agent-tools/schedule-runs/`，五個都跑過要到 01-08）；每日日記 01-03 05:40 第一次用改過的提示詞，看那一輪有沒有 `finish`（未驗）；③ 安裝包第 30 項 `e5f72cc` 提交後，Obsidian `懶人包/` 那一份還是舊版：先備份再複製過去，完成＝`diff -qr` 沒有差異。細項：`100_Todo/backlog.md`〈進行中與等時間或條件的〉。
- **01-02 週六自我檢查與 Kie 實測留下的修復：交給週三那個對話（外部教材）一起做**（Arry 01-02 09:08 指示）。報告、審查、重現腳本、試聽檔都在 `100_Todo/archive/技能自我檢查/20270102/`（不進 git，`重現腳本/` 的子資料夾名就是各報告裡的代號，報告寫的暫存區路徑改到這裡找）；改之前的版本在 `codex_symlink/backups/upstream-selfcheck.bak.20270102-041257/`（保留 7 天）。動手前先看各技能有沒有別的未提交修改。
  - **修 1｜獨立複驗最後一輪小修**（沒有人複驗過）：`media-asset-kit` 0.43.1 的 `kie_video.py`（專案搬家後認內容）與 `media_kit.py`（`av_that_fits`、`note:` 轉印）、`voice-reply` 0.9.4 的 `spoken_text.py`（數字念法）、`productivity-coach` 的 `check_reply.py`、`playwright` 的 SVG 文字判斷、`visual_note_size.py split` 的訊息。第一步：派沒參與的 Agent，只給 `複驗-rc-mak.md`、`驗收-acc.md` 與這串檔名。完成＝每條都有這次跑出來的「已處理」或新問題；不用停。
  - **修 2｜臺語教材工具的本機聽寫讀不了音檔**（安裝包第 35 項）：它的環境是 PyAV 19.1.0，faster-whisper 1.2.1 開檔會失敗（01-02 實測；整條聽寫流程未驗），`src/stt/generator.py` 直接把檔案路徑交給它。第一步：安裝器照 `media_kit.py` 的 `av_that_fits` 退版，或照 `audio-to-md/scripts/audio_to_md.py` 改餵 ffmpeg 解出的陣列。完成＝那個環境真的讀完一段 wav、第 35 項同步。正式聽寫（WhisperX、`audio-to-md`）查過不受影響；不用停。
  - **修 3｜`project-init-sync`**：推送前檢查也查個人資料（現在只有 `upstream-refresh` 的提交閘門查，漏掉就沒有第二道）；commit 訊息剪刀線（`# --- >8 ---`）之後也掃。第一步：看能不能共用 `commit_gate.py` 找本機帳號與信箱的那一段。完成＝兩種假資料都被擋、正常提交誤擋 0、第 10 項同步；不用停。
  - **修 4｜`playwright` 風險字不夠**：退款、提領、登出、停用帳號、解除綁定、退訂、核准、送審、清空購物車、Unsubscribe、Refund、Withdraw、Cancel subscription、Empty trash 的按鈕現在會直接點下去（01-02 逐字實測）。完成＝這些字都要先同意、原本 104 個正常操作誤擋 0、第 01 項同步；不用停。
  - **修 5｜`social-cards` 四種壞卡仍算通過**：字被不透明色塊蓋住、字色和底色幾乎相同、小圖放大變糊、只剩一組佔位字（標題只寫「標題」）。只做提醒、不擋。完成＝四種都印提醒、48 張正常卡不受影響、第 14 項同步；不用停。
  - **修 6｜`visual-note-generator`**：`split` 拆 10 頁以上時頁碼沒補零，照檔名排序會亂。完成＝12 頁的 TIFF 拆出來順序正確、第 23 項同步；不用停。
  - **修 7｜`media-asset-kit` 小項**：`stems` 找不到檔時是一長串英文錯誤（01-02 實測）；`lora-dataset --ref` 指到不存在的圖會試 12 次才停、`tts --jobs` 空白台詞沒檢查（這兩項只看過程式，未驗）；共用同一個環境的元件有一個壞掉時，提醒其他也要重驗；`kie_suno.py` 重唱的估價仍寫「不知道點數」（官網 5 點，實扣 5；這支改檔會被隱私外掛擋，見決 2）。完成＝各有一條測試、第 53 項同步；不用停。
  - **修 8｜事實更新**：`knowledge/影片素材庫.md` 寫 Openverse 432 首，清單實際是 438 首。完成＝數字相同、助手鏡像同步；不用停。
  - **修 9｜補驗**：`rightproblem-coach` 最後一版檢查程式之後，`references/tests.md` 五題沒有整輪重跑；`write_rule.py` 改成換名寫入後，雲端硬碟上那個檔的分享連結與版本紀錄會不會變（用名稱帶「測試-可刪」的檔試）。完成＝五題結果寫進 `tests.md`、雲端硬碟結果寫進 `SKILL.md`；不用停。
  - 刻意不修、知道就好：提交閘門只認得執行它的那台電腦的帳號，讀不到圖片與 PDF 內嵌字型裡的字；完全沒有文字的 SVG 按鈕照舊放行；兩台電腦同時寫同一個雲端檔仍可能互蓋；更新前的 Kie `tasks.json` 沒存內容，鏡的資料夾改名會再送一次。
- **要 Arry 決定的（週三那個對話彙整後一次問；標「建議」的是這一輪的看法）**：
  - **決 1｜Kie.ai 影片路線怎麼辦**。影響：`kie_video.py` 用的 Seedance 在 Kie.ai 上找不到模型頁與價格，本機拍不好的複雜動作鏡目前沒有雲端替代；沒有期限。選項：① 程式留著、文件標「目前不能用」，等真的有片要修再查（建議：現在沒有片在等，文件已標好）；② 改接 Kie.ai 上的別家模型（例如 Kling 4.5 preview，01-02 價目表 480p 每秒 11.8 點），要改程式並花點數實測；③ 整條移除。
  - **決 2｜隱私外掛會擋 Agent 修改付費腳本**（12-26、01-02 各一次）。影響：`kie_suno.py`、`kie_video.py` 每次要修都得由 Arry 執行一次套用腳本，修 7 的估價文字也卡在這裡。選項：① 維持現狀，累積到有必要的修正再一起給套用腳本（建議：不放寬安全設定，次數也少）；② 由 Arry 在外掛設定放行這兩個檔。
  - **決 3｜三個上游排程檔各有一句舊寫法**（`upstream-refresh-course` 第 21 行、`-engineering` 與 `-mathruffian` 第 20 行寫「下載大型模型除外」，和 `auto-execute.md` 的「5 GB 以下可直接下載」不同）。影響：幾乎沒有，排程開頭已指定以 `auto-execute.md` 為準。選項：① 同意 Agent 把那一句改成「照 `auto-execute.md` 第 3、4 節」（建議：免得之後讀錯）；② 不改。
  - **決 4｜提交閘門要不要查手機號碼與身分證字號**。影響：現在不查，文件也沒宣稱會查；含個資的文件走 `deid`。選項：① 不查（建議：測試資料常有這類數字，會誤擋）；② 只提醒、不擋。
  - **決 5｜附加到 Arry 平常用的 Chrome 時「清除 cookie 要先同意」那一關沒有實測**。影響：沒驗過的話，真的附加時有可能把網站登出。選項：① 略過，第一次真的要附加時再試（建議：平常不用這個功能）；② 約時間用一個不重要的網站試。
  - **決 6｜三段聲音沒有人聽過**：`試聽/換字-修好的一句.wav` 的接縫、`kie-實測/` 的原曲與重唱。影響：只當測試，不影響成品。選項：① 照 01-01 的決定記「視為通過」（建議）；② 聽過再說。
  - **已自動決定的 8 組不用回**，在駕駛艙 `決策紀錄.md`〈2027-01-02〉，想改哪一組再說。
- **只有 Arry 本人能做的**：Claude CLI 登入 2027-01-16 03:45 到期前重新登入、兩步驟驗證方式（每月資安體檢時再提）、外接硬碟系統備份（已擱置）：`100_Todo/backlog.md`〈只有 Arry 本人能做〉。
- **外部教材全查留下的**（低項、B 級分類、動畫另審、防護已知缺口等）由修正組與另外兩位代理處理：`100_Todo/backlog.md`〈外部教材全查留下的〉。12-30 之後的上游新變更也在那一輪處理，沒做完的由週三排程接。
- **MacBook Air**：下次在那台開對話時，由那台的 Agent 做兩件：跑 `snapshot-data-layer.sh --verify`（12-27 那份快照跑超過 300 秒被停，是否完整沒確認；再逾時就在 `weekly-update-check.conf` 調高 `CHECK_TIMEOUT`）、套用 01-01 的讀金鑰防護到那台的 Claude 設定。Fish 旁白音質記視為通過；Fish 克隆與 Kie 金鑰等那台真的要用時再做。
  - 週日 08:00 的 `weekly-update-check-air` 會先用掉每週復盤提醒，所以當天在那台開工不會再問（12-28 決定維持 08:00）；Mac mini 開工照常會問。
- **換模型改用腳本**（Arry 12-23 19:00 指示，已完成）：說「把 X 換成 Y」時照 `cross-device-sync/references/switch-agent-model.md` 做。真實檔案的副本完整彩排過（25 個檔改、核對、還原），**還沒在正式檔案上實際換過一次**。第一次用時，先看 `plan` 列出的 `DIRTY`／`REPO`：12-23 19:50 時只剩 `tech_job_n_talk_subtitles` 有未提交的修改；`gpt_to_notion`、`readmoo_exporter` 的 git 紀錄已修好（備份在本機 `~/.local/share/agent-tools/git-repair-backup/20261223-194925`）。`readmoo_exporter` 當時另一台電腦還在執行，要等它做完再換。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，12-27 沒問到（提醒被 Air 的排程用掉），下次週日在 Mac mini 開工時再提醒（Air 不會提醒，要 Arry 自己提），建議一次跑完、涵蓋 11-01 起。

## Blockers

沒有阻塞。Firebase 操作前仍先核對目標專案；開工檢查只要出現 `ENDPOINT_OVERRIDE` 的 `warn=` 就要查（經過在駕駛艙 `交接檔背景說明.md`）。

## Last verified

- 2027-01-02 09:11，Claude Code（claude-opus-5-6），device=Mac-mini；週六技能自我檢查收工：12 個技能測試 4,121 項、專案測試 127 項，0 失敗；這一輪改的 10 份安裝包內嵌逐檔相同、版本寫死 0；Kie.ai 歌曲真任務實測通過（17 點，餘 1,051 點）；chezmoi 乾淨、`GUARDRAILS_RESULT=ok`、三家 `GUARD_REG` 都是 ok。沒驗的：見上面修 1、修 2、修 9 與決 5；第四批修正的獨立複驗；另一個對話還沒提交的技能修改（9 份安裝包內嵌因此和主版本不同，由它同步）。
