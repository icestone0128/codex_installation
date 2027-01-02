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
- **開工檢查會印 `GUARD_REG … antigravity=differs`，是誤報**：AntiGravity 的防護 hook 01-01 改成經本機啟動器註冊，`cross-device-sync/scripts/audit-agent-parity.py` 的 `guardrail_registration` 只認直接註冊那一種；01-02 08:33 用 `apply-agent-guardrails.py`（唯讀）核對是 `match (through the local launcher)`、自我測試通過。第一步：讓那個函式兩種註冊都算 `ok`，照 `apply-agent-guardrails.py` 現有的判斷。完成＝checkpoint 印 `antigravity=ok`、測試通過、安裝包第 16 項同步；停在：不用停。
- **等 Arry 決定去留**：`codex_symlink/backups/` 有 4 份超過 7 天的備份，裡面的圖片或影音別處找不到，所以沒有自動清掉；用 `cross-device-sync/scripts/prune-session-artifacts.py --interactive --apply` 逐一回答。完成＝checkpoint 印 `PENDING=0`；停在：每一份都要本人回答。
- **只有 Arry 本人能做的**：Claude CLI 登入 2027-01-16 03:45 到期前重新登入、兩步驟驗證方式（每月資安體檢時再提）、外接硬碟系統備份（已擱置）：`100_Todo/backlog.md`〈只有 Arry 本人能做〉。
- **外部教材全查留下的**（低項、B 級分類、動畫另審、防護已知缺口等）由修正組與另外兩位代理處理：`100_Todo/backlog.md`〈外部教材全查留下的〉。12-30 之後的上游新變更也在那一輪處理，沒做完的由週三排程接。
- **MacBook Air**：下次在那台開對話時，由那台的 Agent 做兩件：跑 `snapshot-data-layer.sh --verify`（12-27 那份快照跑超過 300 秒被停，是否完整沒確認；再逾時就在 `weekly-update-check.conf` 調高 `CHECK_TIMEOUT`）、套用 01-01 的讀金鑰防護到那台的 Claude 設定。Fish 旁白音質記視為通過；Fish 克隆與 Kie 金鑰等那台真的要用時再做。
  - 週日 08:00 的 `weekly-update-check-air` 會先用掉每週復盤提醒，所以當天在那台開工不會再問（12-28 決定維持 08:00）；Mac mini 開工照常會問。
- **換模型改用腳本**（Arry 12-23 19:00 指示，已完成）：說「把 X 換成 Y」時照 `cross-device-sync/references/switch-agent-model.md` 做。真實檔案的副本完整彩排過（25 個檔改、核對、還原），**還沒在正式檔案上實際換過一次**。第一次用時，先看 `plan` 列出的 `DIRTY`／`REPO`：12-23 19:50 時只剩 `tech_job_n_talk_subtitles` 有未提交的修改；`gpt_to_notion`、`readmoo_exporter` 的 git 紀錄已修好（備份在本機 `~/.local/share/agent-tools/git-repair-backup/20261223-194925`）。`readmoo_exporter` 當時另一台電腦還在執行，要等它做完再換。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29、12-13、12-20 週日開工提醒，Arry 都決定當天不跑，12-27 沒問到（提醒被 Air 的排程用掉），下次週日在 Mac mini 開工時再提醒（Air 不會提醒，要 Arry 自己提），建議一次跑完、涵蓋 11-01 起。

## Blockers

沒有阻塞。Firebase 操作前仍先核對目標專案；開工檢查只要出現 `ENDPOINT_OVERRIDE` 的 `warn=` 就要查（經過在駕駛艙 `交接檔背景說明.md`）。

## Last verified

- 2027-01-02 08:34，Claude Code（claude-opus-5-6），device=Mac-mini；每日日記排程與收工：69 項安裝包內嵌、12 個 knowledge 內嵌都不用改，版本寫死 0，chezmoi 乾淨，`GUARDRAILS_RESULT=ok`，收工前本機與遠端 main 一致。沒驗的：每日日記的新提示詞還沒真的跑過。
- 前一次：2027-01-02 08:30，週六排程：8 個技能自我檢查，報告在 `100_Todo/archive/技能自我檢查/20270102/`（不進 git）。當場跑的：12 個技能測試 4,121 項（含 Arry 套用 Kie.ai 修正、真任務實測後重跑的 `media-asset-kit` 859 項）、專案測試 127 項，0 失敗；10 個安裝包內嵌逐檔相同（494 檔）、版本寫死 0；`skill_hygiene.py` 107 個技能 errors 0。Kie.ai 歌曲 08:40 起用真任務實測通過（17 點，餘 1,051 點）。沒驗的：Kie.ai 影片（官網找不到 Seedance 的頁面與價格）、MiniMax 真任務（要花錢）、附加到真瀏覽器的清除檢查、第四批修正的獨立複驗、另一台電腦的狀態。
- 再前一次：2027-01-01 23:40 逐行盤點本檔與 `100_Todo/backlog.md` 共 162 列。
- 上一次完整驗證：2026-12-29 08:45（12-28 留下的限制全部做完並由沒參與修改的 Agent 驗收）。
