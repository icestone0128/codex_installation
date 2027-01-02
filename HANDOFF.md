# 專案交接

## Current state

快照（2027-01-02 20:10 第三輪複驗與修正做完後更新）。這裡只寫下一次開工要知道的現況，每項一行；專案固定邊界在 `AGENTS.md`，待辦、不做的與只有本人能做的在 `100_Todo/backlog.md`，各次經過在 Obsidian 駕駛艙 `專案庫/codex_installation/專案工作流程.md`。

- **Repo 與 LazyPack**：main，GitHub Public。2027-01-02 20:10 內嵌與主版本逐檔相同、版本寫死 0、Obsidian 懶人包鏡像一致（發布規則見 `AGENTS.md`）。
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

- **決定紀錄在駕駛艙，這裡不逐條寫**：各輪「已自動決定」與 Arry 的決定在 Obsidian `專案庫/codex_installation/決策紀錄.md`（依日期分節，2026-12-12 至 2027-01-02 共 15 節）；都是做完的取捨、不是待辦，要改請說，沒說就下一輪不重問。要改某個決定或碰到相關技能時才讀。最近一輪新增：2027-01-02 Arry 兩次「全部照建議」與各組的實作取捨。
- **接著要做**：① **Arry 本人**在終端機更新防護的本機留存版（Agent 不代跑，因為新版相對留存版含放寬）：`python3 <codex_symlink>/skills/cross-device-sync/scripts/guardrails-launcher.py refresh`。雲端版是 1.5.10（`guard-放回-2` Arry 01-02 20:00 已套用，923 項 0 失敗，第 16 項已重嵌），留存版 20:05 查還是 1.5.7。`100_Todo/archive/技能自我檢查/20270102/` 裡的套用包全部套用過了，不要再跑。② 防護再加嚴兩條（見 `100_Todo/backlog.md`）。③ 20:10 這一筆（第三輪修正）沒有再派複驗。④ 看五個排程的執行紀錄（到 01-08）；每日日記 01-03 05:40 第一次用改過的提示詞與上鎖的存檔程式，看有沒有 `finish`、有沒有卡在鎖上（未驗）。細項：`100_Todo/backlog.md`〈獨立審核的結果〉。
- **01-02 20:10 這一筆做了什麼**（決定在 `決策紀錄.md`〈2027-01-02〉）：Arry 說「再一輪」，四位複驗者驗第二輪修正與兩個待套用包：已安裝的部分高 0、中 13、低約 43；舊的防護放回包有兩個高（起點在家目錄或金鑰資料夾上層時會交出金鑰檔、檔名樣式用改寫過的變數可繞過），Arry 18:55 已套用，所以直接在線上版收窄成 1.5.9。成立的都修了（清單在 Obsidian〈全域 Skills 同步〉同日晚上段）：檔名不再被拆、銷售頁短答不改、外層放行標記要擋、不是 SRT 的字幕不自動補、`@帳號` 後的句子照查、範例信箱尾數、點擊風險兩類、數字念法兩處；Kie 第四、第五包由 Arry 套用（`media-asset-kit` 0.43.6）。沒驗的：這一輪修正沒有再經複驗；對放回前那一版的防護交叉比對有 496 條只抽看；`rightproblem-coach` 1.1.10 盲測沒重跑；三個 Agent 實機都沒跑防護新規則；新的空白檢查仍沒拿真實成片專案與稿件跑。留意：`find ~ -name '*.md' -exec grep …` 這種從家目錄起跳的搜尋現在會被擋，起點要寫小一點。
- **01-02 17:10 這一筆做了什麼**（決定在 `決策紀錄.md`〈2027-01-02〉）：四位複驗者確認下午那一輪 92 條裡 74 條解決、其餘是預期內或部分，新找到中 14、低約 52，都是上一輪修正帶出來的；成立的都修了（清單在 Obsidian〈全域 Skills 同步〉同日傍晚段）：自動補空白不再改壞含中文的網址與路徑、只動技能自己寫的檔；字幕關卡對空白也改成擋（Arry 15:51 決定）；範例信箱的放寬收回；數字念法四處；防護五條加嚴（留存版已是 1.5.7）。沒驗的：這一輪修正沒有再經複驗；新的空白檢查沒拿真實成片專案與稿件跑，第一次出片、燒字幕或交付可能被擋一次（照提示自動補或寫理由）；`rightproblem-coach` 1.1.9 盲測沒重跑；三個 Agent 實機都沒跑防護新規則。
- **01-02 15:10 這一筆做了什麼**（決定在 `決策紀錄.md`〈2027-01-02〉）：六位獨立審核者找到高 4、中 34、低約 56，成立的都修了（清單在 Obsidian〈全域 Skills 同步〉同日段）：日記同時存檔不再無聲遺失、教練檢查的「假設」判斷、防護 15 條加嚴、數字念法、推送前檢查、影片類 18 條、空白檢查 13 支統一並改成「自動補、沒補就擋交付」、Kie 付費腳本 11 條（Arry 14:34 套用第三包，`media-asset-kit` 0.43.4）。刻意沒修：防護三條誤擋（Arry 決定維持現狀）、HDR 停在折衷值（Arry 決定結案）。沒驗的：三個 Agent 實機都沒跑防護新規則；新的空白檢查沒拿真實成片專案與稿件跑，第一次出片或交付可能被擋一次（照提示補或寫理由）；`rightproblem-coach` 1.1.8 的五題盲測沒重跑；Kie 只用本機假伺服器驗。
- **01-02 13:00 這一筆做了什麼**（決定在 `決策紀錄.md`〈2027-01-02〉）：中文字和英文字、數字之間留一個半形空白，主版本在 `core-rules.md`〈對話與輸出語言〉，50 個技能各加一句、18 個加只提醒的檢查（影片畫面字在成片前由 `spacing_check.py` 列出）；四個已知問題修掉（教練檢查誤算、報告頁指標、動畫片無字幕版、HDR 轉出偏暗）。沒驗的：新檢查沒拿真實稿件與成片專案跑，誤報率未知；無字幕版副本沒有實際算圖；真的手機 HLG／Dolby Vision 檔沒有樣本。
- **01-02 11:45 這一筆做了什麼**（決定在駕駛艙 `決策紀錄.md`〈2027-01-02〉）：`core-rules.md` 補回五條文字；新專案初始化加選填的安全考量文件；問題釐清教練收掉七處說明矛盾，五題盲測全過；混音前的缺口偵測補上有損編碼；安裝包 25 處行尾註解搬到區塊外並加回歸測試；公用音色不寫死；寫作風格檔的指標補齊；修正總表「部分」14 列逐列收掉（`100_Todo/archive/上游深度核對/20261229-course/部分各列收尾-20270102.md`，不進 git）；臺語教材工具整支安裝器在全新位置重跑通過。沒驗的：臺語套件取自本機快取、沒有真的重新下載；混音那一處只用合成聲音試；問題釐清教練兩份盲測規格書換色後沒跑對比、沒開瀏覽器看；HDR 轉出偏暗偏淡原因不明（樣本是合成的）。
- **01-02 09:55 這一批做了什麼**（修正總表留下的 12 題與週六自我檢查的修 1～9；決定與取捨在駕駛艙 `決策紀錄.md`〈2027-01-02〉）：防護三項加嚴已套用（`GUARDRAILS_RESULT=ok`）、近景額頭、預設色提醒、推送前檢查查個人資料、瀏覽器風險字、圖卡四種提醒、頁碼補零、數字念法、教練回覆檢查、臺語教材工具的聽寫讀檔。當場跑的：17 個技能 6,048 項、專案 127 項、臺語工具 55 項，0 失敗。沒驗的：
  - AntiGravity 寫檔工具的名稱，以及經啟動器的去識別化讀檔防護在真的 AntiGravity 裡擋不擋（只驗到啟動器這一端）。第一步：在 AntiGravity 開一個對話，請它改一個測試檔、讀一個去識別化對照檔名的假檔，看 hook 紀錄。
  - `productivity-coach` 的換名寫入對雲端硬碟分享連結與版本紀錄的影響：本機觀察不到，要到雲端硬碟網頁看。
- **Kie 兩支付費腳本**：正式技能現在是 `media-asset-kit` 0.43.6（01-02 由 Arry 套用五次），沒有待套用的包。影片路線文件仍標「不能用」（Kie.ai 上查不到模型頁與價格），沒有片會走到。仍擋不到的寫在 `references/paid-cloud-video.md`、`song-vocals.md`：確認旗標（`--not-paid-as`、`--paid-as`）指錯、`tasks.json` 被清空或刪掉、付過的鏡改名而且提示詞也改了、兩台電腦同時送，都會再付一次。
- **週六自我檢查要 Arry 決定的六題已全部決定**（01-02 09:18，全部照建議；內容在 `決策紀錄.md`）。刻意不修、知道就好：提交閘門只認得執行它的那台電腦的帳號，讀不到圖片與 PDF 內嵌字型裡的字；沒有文字的圖示被同一張圖的短標籤連累會多問一次；更新前的 Kie `tasks.json` 沒存內容，鏡的資料夾改名會再送一次。
- **只有 Arry 本人能做的**：Claude CLI 登入 2027-01-16 03:45 到期前重新登入、兩步驟驗證方式（每月資安體檢時再提）、外接硬碟系統備份（已擱置）：`100_Todo/backlog.md`〈只有 Arry 本人能做〉。
- **外部教材全查留下的**（低項、B 級分類、動畫另審、防護已知缺口等）由修正組與另外兩位代理處理：`100_Todo/backlog.md`〈外部教材全查留下的〉。12-30 之後的上游新變更也在那一輪處理，沒做完的由週三排程接。
- **MacBook Air**：下次在那台開對話時，由那台的 Agent 做兩件：跑 `snapshot-data-layer.sh --verify`（12-27 那份快照跑超過 300 秒被停，是否完整沒確認；再逾時就在 `weekly-update-check.conf` 調高 `CHECK_TIMEOUT`）、套用 01-01 的讀金鑰防護到那台的 Claude 設定。Fish 旁白音質記視為通過；Fish 克隆與 Kie 金鑰等那台真的要用時再做。
  - 週日 08:00 的 `weekly-update-check-air` 會先用掉每週復盤提醒，所以當天在那台開工不會再問（12-28 決定維持 08:00）；Mac mini 開工照常會問。
- **換模型改用腳本**（Arry 12-23 19:00 指示，已完成）：說「把 X 換成 Y」時照 `cross-device-sync/references/switch-agent-model.md` 做。真實檔案的副本完整彩排過（25 個檔改、核對、還原），**還沒在正式檔案上實際換過一次**。第一次用時，先看 `plan` 列出的 `DIRTY`／`REPO`：12-23 19:50 時只剩 `tech_job_n_talk_subtitles` 有未提交的修改；`gpt_to_notion`、`readmoo_exporter` 的 git 紀錄已修好（備份在本機 `~/.local/share/agent-tools/git-repair-backup/20261223-194925`）。`readmoo_exporter` 當時另一台電腦還在執行，要等它做完再換。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，12-27 沒問到（提醒被 Air 的排程用掉），下次週日在 Mac mini 開工時再提醒（Air 不會提醒，要 Arry 自己提），建議一次跑完、涵蓋 11-01 起。

- **外部分享頁（某位開發者公開貼文的 12 個用法）已對照完**：只整合第 8 則（專案安全考量文件）；放寬權限模式那則由 Arry 自己決定，Agent 不代做。出處在私有的上游來源表。

## Blockers

沒有阻塞。Firebase 操作前仍先核對目標專案；開工檢查只要出現 `ENDPOINT_OVERRIDE` 的 `warn=` 就要查（經過在駕駛艙 `交接檔背景說明.md`）。

## Last verified

- 2027-01-02 20:10，Claude Code（claude-fable-5-2），device=Mac-mini：67 個技能測試 13,458 項（略過 94）、`social-cards` 80、`playwright` 55、`hyperframes` 本機改編 10、`ai-level-check` 評測 127、`project-init-sync` 兩支 shell 測試 473／315、專案測試 136 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像 `diff -qr` 無差異；`GUARDRAILS_RESULT=ok`。20:05 補：Arry 套用 `guard-放回-2` 後 `cross-device-sync` 1.5.10 全部測試 923 項 0 失敗、第 16 項重嵌後 69 份一致、鏡像無差異；本機留存版仍是 1.5.7，等本人更新。沒驗的：見 Next action。
- 2027-01-02 17:10，Claude Code（claude-fable-5-2），device=Mac-mini：45 個技能測試 11,641 項（略過 78）、`social-cards` 77、`playwright` 51、`hyperframes` 本機改編 10、`ai-level-check` 評測、`project-init-sync` 兩支 shell 測試 473／315、專案測試 136 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像 `diff -qr` 無差異；`GUARDRAILS_RESULT=ok`，留存版 1.5.7 與雲端版一致。兩個套用包只跑過只核對模式（都通過）。沒驗的：見 Next action。
- 2027-01-02 15:10，Claude Code（claude-fable-5-2），device=Mac-mini：45 個技能測試 11,417 項（略過 78）、`media-asset-kit` 第三包套用後 892 項、`social-cards` 73、`playwright` 47、`hyperframes` 本機改編 10、`ai-level-check` 評測、`project-init-sync` 兩支 shell 測試 473／315、專案測試 136 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像 `diff -qr` 無差異；`GUARDRAILS_RESULT=ok`，兩份留存版與雲端版一致（防護 1.5.6、去識別化 0.9.6）。沒驗的：見 Next action。
- 2027-01-02 13:00，Claude Code（claude-fable-5-2），device=Mac-mini：43 個技能測試 10,030 項（略過 27）、`social-cards` 58 項、`ai-level-check` 評測、`hyperframes` 本機改編 10 項、專案測試 132 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像 `diff -qr` 無差異。`media-asset-kit` 沒有重跑（等 Kie 套用）。沒驗的：見 Next action。
- 2027-01-02 11:45，Claude Code（claude-fable-5-2），device=Mac-mini：這一筆改過的 5 個技能測試 1,495 項（`video-processing-automation` 975、`reply-drafter` 120、`rightproblem-coach` 62、`project-init-sync` 66、`upstream-refresh` 272）、專案測試 132 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像與助手鏡像 `diff -qr` 無差異。沒重跑的：其餘 12 個技能（照 09:55 那一筆）、防護檢查。沒驗的：見 Next action。
- 2027-01-02 11:10，Claude Code（claude-fable-5-2），device=Mac-mini：補跑 `playwright` 全部測試 43 項、`social-cards` 全部測試 55 項（含截圖整合），0 失敗；Kie 影片重新編號的重現仍會送第二次（本機假伺服器，沒連網、沒扣點）。其餘沒有重跑，照下一筆。
- 2027-01-02 09:55，Claude Code（claude-fable-5-2），device=Mac-mini：17 個技能測試 6,048 項、專案測試 127 項、臺語工具 55 項，0 失敗；69 項安裝包內嵌逐檔相同、12 個 knowledge 內嵌不用改、版本寫死 0；Obsidian 懶人包鏡像與助手鏡像 `diff -qr` 無差異；`GUARDRAILS_RESULT=ok`、`GUARD_REG` 三家 ok。沒驗的：見 Next action「這一批做了什麼」。
- 2027-01-02 09:11，Claude Code（claude-opus-5-6），device=Mac-mini；週六技能自我檢查收工：12 個技能測試 4,121 項、專案測試 127 項，0 失敗；這一輪改的 10 份安裝包內嵌逐檔相同、版本寫死 0；Kie.ai 歌曲真任務實測通過（17 點，餘 1,051 點）；chezmoi 乾淨、`GUARDRAILS_RESULT=ok`、三家 `GUARD_REG` 都是 ok。沒驗的：見上面修 1、修 2、修 9 與決 5；第四批修正的獨立複驗；另一個對話還沒提交的技能修改（9 份安裝包內嵌因此和主版本不同，由它同步）。
