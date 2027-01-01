# 專案交接

## Current state

快照（2027-01-02 00:02 分層後更新）。這裡只寫下一次開工要知道的現況，每項一行；專案固定邊界在 `AGENTS.md`，待辦、不做的與只有本人能做的在 `100_Todo/backlog.md`，各次經過在 Obsidian 駕駛艙 `專案庫/codex_installation/專案工作流程.md`。

- **Repo 與 LazyPack**：main，GitHub Public。2027-01-01 晚上還有技能在改，LazyPack 內嵌、Obsidian 鏡像與技能表要等收工同步時重驗，現在不算一致（發布規則見 `AGENTS.md`）。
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

- **決定紀錄在駕駛艙，這裡不逐條寫**：各輪「已自動決定」與 Arry 的決定在 Obsidian `專案庫/codex_installation/決策紀錄.md`（依日期分節，2026-12-12 至 2027-01-01 共 14 節）；都是做完的取捨、不是待辦，要改請說，沒說就下一輪不重問。要改某個決定或碰到相關技能時才讀。最近一輪新增：無。
- **今晚（2027-01-01）的狀態**：外部教材全查與 48 項決定都已提交並推送（`90ec8b1`、`19bf392`；經過在 `knowledge/upstream-sources.md`〈2026-12-30 週三外部教材群組〉，報告在 `100_Todo/archive/上游深度核對/20261229-course/`，不進 git）。真實素材實測做了八組（報告在 `100_Todo/drafts/實測-20270101/`），找到的問題由修正組在改，23:20 時 12 個技能還在修改中（影片六個、`deid`、`cross-device-sync`、`motion-craft`、`muse-video`、`google-flow-video`、`hyperframes-cli`）。
- **接著要做（Agent）**：① 修正組做完後，由沒參與修改的 Agent 獨立複驗；② 套用 `queue-from-hb` 的一筆（影片規劃時一併問個人風格檔裡還沒決定的事）；③ 跑 LazyPack 同步與比對（`tool-integration-workflow` 0.4.2、`voice-reply` 0.9.1 已改，對應的安裝包內嵌還沒同步）、版本寫死檢查、commit 與推送；④ 01-02 清晨後看五個排程的執行紀錄（`~/.local/share/agent-tools/schedule-runs/`，五個都跑過要到 01-08）。細項：`100_Todo/backlog.md`〈進行中與等時間或條件的〉。
- **只有 Arry 本人能做的**：Claude CLI 登入 2027-01-16 03:45 到期前重新登入、兩步驟驗證方式（每月資安體檢時再提）、外接硬碟系統備份（已擱置）：`100_Todo/backlog.md`〈只有 Arry 本人能做〉。
- **外部教材全查留下的**（低項、B 級分類、動畫另審、防護已知缺口等）由修正組與另外兩位代理處理：`100_Todo/backlog.md`〈外部教材全查留下的〉。12-30 之後的上游新變更也在那一輪處理，沒做完的由週三排程接。
- **MacBook Air**：下次在那台開對話時，由那台的 Agent 做兩件：跑 `snapshot-data-layer.sh --verify`（12-27 那份快照跑超過 300 秒被停，是否完整沒確認；再逾時就在 `weekly-update-check.conf` 調高 `CHECK_TIMEOUT`）、套用 01-01 的讀金鑰防護到那台的 Claude 設定。Fish 旁白音質記視為通過；Fish 克隆與 Kie 金鑰等那台真的要用時再做。
  - 週日 08:00 的 `weekly-update-check-air` 會先用掉每週復盤提醒，所以當天在那台開工不會再問（12-28 決定維持 08:00）；Mac mini 開工照常會問。
- **換模型改用腳本**（Arry 12-23 19:00 指示，已完成）：說「把 X 換成 Y」時照 `cross-device-sync/references/switch-agent-model.md` 做。真實檔案的副本完整彩排過（25 個檔改、核對、還原），**還沒在正式檔案上實際換過一次**。第一次用時，先看 `plan` 列出的 `DIRTY`／`REPO`：12-23 19:50 時只剩 `tech_job_n_talk_subtitles` 有未提交的修改；`gpt_to_notion`、`readmoo_exporter` 的 git 紀錄已修好（備份在本機 `~/.local/share/agent-tools/git-repair-backup/20261223-194925`）。`readmoo_exporter` 當時另一台電腦還在執行，要等它做完再換。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，12-27 沒問到（提醒被 Air 的排程用掉），下次週日在 Mac mini 開工時再提醒（Air 不會提醒，要 Arry 自己提），建議一次跑完、涵蓋 11-01 起。

## Blockers

沒有阻塞。Firebase 操作前仍先核對目標專案；開工檢查只要出現 `ENDPOINT_OVERRIDE` 的 `warn=` 就要查（經過在駕駛艙 `交接檔背景說明.md`）。

## Last verified

- 2027-01-01 23:40，Claude Code，device=Mac-mini：逐行盤點本檔與 `100_Todo/backlog.md` 共 162 列，每一列都有結論（盤點表在當次暫存區，結論已寫回兩個檔）。當場查的：`git log` 最新 `19bf392`、工作區在這次修改前是乾淨的；LazyPack 序號文件 74 份、版本寫死 0；`skill_hygiene.py` 107 個技能 errors 0；`tool-integration-workflow` 0.4.2 測試 76 項、`voice-reply` 0.9.1 測試 354 項都 0 失敗；`claude auth status` 到期時間；排程執行紀錄只有 `daily-diary` 一筆。沒驗的：LazyPack 內嵌與鏡像一致性（還有技能在改）、另一台電腦的狀態、今晚修正組的修改（待獨立複驗）。
- 上一次完整驗證：2026-12-29 08:45（12-28 留下的限制全部做完並由沒參與修改的 Agent 驗收）。
