# 47-Agent Weekly Review Skill 安裝

> 2026-12-23 升到 0.4.0：週報會列出這台電腦上 Codex、Claude、AntiGravity 的本機排程有沒有照週期跑（`scripts/schedule_health.py`，唯讀，也可以單獨執行）。
> 2026-10-17 升到 0.2.0：補上資料層健檢、追上週、修剪、本機 session 紀錄來源，以及選配的一頁 HTML 版（用 Item 55 `report-page`）。
> 2026-09-18 建立。來源是外部教材的「每週復盤」流程，改寫為 Codex／Claude／AntiGravity 三 Agent 共用版本：
> 資料來源改為多 repo 的 git 紀錄、`HANDOFF.md`、踩坑筆記與 skills 預算，分區改用全域規則既有的 A～D 級，
> 並與筆記庫的每週整理流程串成同一份待拍板清單。

## 這個 Item 解決什麼

用 AI 工作一段時間後，這三個問題沒人回答得出來：

- 這週它重複犯了什麼錯？
- 哪條規則你已經重講第五次了？
- 哪個流程你每次都要從頭教一遍？

答案不在記憶裡，散在這週的 commit、`HANDOFF.md`、踩坑筆記與駕駛艙裡，**需要有人去數**。

本 Item 安裝 `agent-weekly-review`：AI 把這週的紀錄撈出來數清楚、分好類，最後只丟**最多三件**需要你拍板的事；
能自己處理的自己做完並列出來。分工只有一條：**AI 負責數，使用者負責判斷**。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 整理筆記庫、剪藏與知識索引 | 你自己的筆記庫每週整理流程（見〈與筆記庫整理的整合〉） |
| 單一專案的進度與下一步 | 該專案的 `HANDOFF.md` 與專案駕駛艙 |
| 把某個重複流程做成 skill | Item 11 `codex-skill-creator`（本 skill 只負責提出候選） |
| 這週幾乎沒用 Agent 工作 | 不要跑；沒有資料的復盤只會產出漂亮的廢話 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- 本機有 Python 3 與 PyYAML（skills 預算統計需要）。
- 用 Agent 實際工作過至少一週，且專案是 Git repo。
- 選配：Obsidian vault。用來看駕駛艙更新與存放週報；沒有 vault 時週報留在對話或自訂路徑。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。安裝前先依 README 設定 `{{SYNC_ROOT}}`；
package 只寫入共用主版本，Item 16 與 chezmoi 負責建立三個 Agent 的原生入口。

## 安裝後的第一次試跑

先只收集訊號，不產週報、不寫檔：

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" \
  --projects-root "<你放專案的資料夾>" \
  --sync-root "{{SYNC_ROOT}}" \
  --vault "<你的 Obsidian vault，可省略>" \
  --transcripts
```

輸出會包含：

- `METRICS` 一行數字：活躍 repo、commit 數、有紀錄天數、skill 數與 description 超標數、新增踩坑筆記數、常駐層行數（`core-rules.md`＋`MEMORY.md`）。
- `TRANSCRIPTS`（加 `--transcripts` 時）：本機 Claude Code 與 Codex session 紀錄裡，每天的使用者訊息數與疑似糾正的句子；Codex 自動審核注入的訊息不算。輸出只留在本機，週報只引幾個字。
- `LAST REPORT`（有 `--trend` 且同資料夾有上週週報時）：上週的待拍板與三件事，用來追蹤做了沒、有沒有再犯。
- 各 repo 的 commit 主旨、`HANDOFF.md` 日期、是否有未提交變更。
- 踩坑筆記中「第 N 次」之類的重複標記——只記症狀沒修來源的訊號。
- 這段期間被動到的專案駕駛艙。

數字對得上之後，再對 Agent 說「跑週報」走完整流程。

## 落點與寫檔規則

- 週報預設寫到 Obsidian `專案庫/<你的設定專案>/週報/YYYY-Www.md`，趨勢 `_trend.csv` 放同一層。
- **預設只在對話輸出，使用者明確同意才寫檔**；不覆蓋同名檔，同一週重跑改為追加「重跑紀錄」。
- 使用者同意保存週報，**不等於**同意執行裡面的修改建議；每個提案分開問。

## 與筆記庫整理的整合

筆記庫整理處理的是筆記，本 skill 盤點的是人與 AI 的協作，資料來源不重疊。固定順序是**先筆記庫、後協作**：

1. 跑完筆記庫的每週整理。
2. 接著跑 `agent-weekly-review`，把前者列出的待確認項目一併納入本週報的「需要你拍板」。
3. 兩份都完成後，在週報標明筆記庫整理已同步完成。

使用者只跑其中一個時不要自動補跑另一個，問一句就好。若你的全域規則有週日提醒，把兩件事寫在同一則提醒裡。

## 驗證

- 五個數字都有，且能用同一條指令重現。
- 資料缺口誠實寫出（例如「這週有 3 天沒有紀錄」），沒有用推測補滿。
- 待拍板 ≤3 件，每件都有證據與「為什麼需要你決定」；修剪提案也算在這 3 件裡。
- 上週的待拍板與三件事都有追蹤結果，資料層健檢（常駐層大小、安全紅線、skill 觸發抽查、封存層）都看過。
- 使用者未同意前沒有任何檔案被寫入或覆蓋。
- 新對話輸入 `$agent-weekly-review` 或「跑週報」能正確觸發。

## 踩坑修正

- **不要拿腳本數字當結論**：它只數得到 commit 與檔案，數不到「使用者這週重複糾正了什麼」。那部分讀對話與筆記，讀不到就寫沒有資料。
- **日期窗是包含今天在內的 N 個日曆天**，`--days 7` 是 7 天不是 8 天；回報有紀錄天數時分母要一致。
- **掃描範圍要先講出來再跑**，不要把家目錄或整台電腦當候選範圍。
- **寫入既有 Obsidian 檔案前先備份**，這在全域規則屬於要先備份的等級。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`agent-weekly-review`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- agent-weekly-review ----
mkdir -p "{{SYNC_ROOT}}/skills/agent-weekly-review"
# agent-weekly-review/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SKILL_MD_0E95F5A366'
---
name: agent-weekly-review
description: "觸發：跑週報、每週復盤、這週做了什麼、盤點 AI 協作。數數字、分區，最多 3 件待拍板。"
metadata:
  short-description: Weekly agent collaboration review
  version: 0.4.1
  last-updated: 2026-12-26
---

# Agent Weekly Review

每週盤點「人和 AI 這一週怎麼協作」，把摩擦變成規則、skill 或待辦。分工只有一條：

> **AI 負責數**——幾個 commit、幾天有紀錄、同一個坑犯幾次、哪個 description 超標。
> **使用者負責判斷**——這值不值得做、是不是真的偏好、下週要不要改。

判斷某件事該誰做，用 `core-rules.md`〈不可逆操作邊界〉的既有分級，不要另造一套：

- **D 級**（唯讀查詢、產出草稿、寫本次暫存檔）→ 直接做，在週報列一行。
- **C 級**（改既有規則條目、合併去重、對外發布）→ 只能提案，附 diff 摘要等使用者點頭。
- **B 級**（覆寫規則檔、記憶檔、skill 套件、Obsidian 既有筆記）→ 先備份再動，且要使用者同意。
- **A 級** → 不執行，寫進待拍板由使用者自己來。

拿不準等級時往上取一級。輔助問法：**改壞了，誰會發現、多久才發現？** 立刻會報錯的可以直接做；下週才會被發現的要附 diff 給人看；沒人會發現或發現時已經太晚的，只能提案。改 skill 的 `description` 屬於最後一種：改壞了會默默不觸發，不會報錯。

## 何時使用

- 使用者說「跑週報」「每週復盤」「這週做了什麼」「盤點一下 AI 協作」。
- 跑完 Obsidian 每週知識重整之後（見〈與每週知識重整的整合〉）。
- 連續三次糾正 AI 同一件事，想知道該補規則還是補 skill。

## 何時不要使用

- 這一週幾乎沒用 Agent 工作：沒有資料的復盤只會產出漂亮的廢話，直接說「資料不足，跳過這週」。
- 使用者要的是單一專案進度 → 讀該專案 `HANDOFF.md` 與駕駛艙就好。
- 使用者要的是筆記庫整理 → 那是 vault 的每週知識重整，不是本 skill。

## 必要輸入

- 專案根目錄（預設 `{{DRIVE}}/agentic_projects`）與共用資料層 `{{SYNC_ROOT}}`。
- 可選：Obsidian vault，用來看駕駛艙更新與寫週報。
- 日期窗預設最近 7 天，使用者可指定。

## 工作流程

0. **先把第 1～11 步列成清單，做完一步勾一步**，跳過的步驟才看得見。這次不用做的留在清單上，標「略過」和原因（例如「9 略過：`SECURITY_CHECKUP due=no`」）；在對話裡回報週報時，每個步驟編號都要有著落。三個 Agent 各用什麼列清單、沒有清單工具時怎麼辦，見 `../codex-skill-creator/SKILL.md`〈Design Quality Rules〉的 Checklist first。
1. **先確認範圍**：把要掃描的專案根目錄、`{{SYNC_ROOT}}` 與日期窗講出來給使用者確認。不要掃整台電腦或家目錄。
2. **收集訊號**（唯讀，不寫檔）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" \
     --projects-root "{{DRIVE}}/agentic_projects" \
     --sync-root "{{SYNC_ROOT}}" \
     --vault "{{OBSIDIAN_VAULT}}" \
     --trend "{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/週報/_trend.csv" \
     --transcripts
   ```

   它輸出：活躍 repo、commit 數、有紀錄天數、skill 數與超標 description 數、新增踩坑筆記數、常駐層行數（`core-rules.md`＋`MEMORY.md`）；各 repo 的 commit 主旨與 `HANDOFF.md` 日期、重複踩坑標記、被動到的駕駛艙；上週那一列趨勢與上週週報的待拍板和三件事；`SECURITY_CHECKUP` 說本月有沒有體檢紀錄（`due=yes` 就照〈每月資安體檢〉做）。`AUTO_MEMORY` 列出 Claude Code 原生自動記憶資料夾（`~/.claude/projects/*/memory/`；`~/.claude/settings.json` 有設 `autoMemoryDirectory` 時，也掃那個資料夾，標成 `autoMemoryDirectory`，只認絕對路徑或 `~/` 開頭）裡的筆記數、窗內新增或改過的檔、`MEMORY.md` 行數與大小（位元組照檔案實際大小算），以及 `autoMemoryEnabled`／`autoMemoryDirectory` 的設定值。`AGY_MEMORY` 只數 AntiGravity 原生記憶的兩個位置有沒有東西：`~/.gemini/config/memory.txt` 的非空行數，以及 `~/.gemini/antigravity/knowledge/` 底下的檔數（不算 `.lock`），不印內容。`SCHEDULES` 是這台電腦上三個 Agent 的排程有沒有照週期開始（`schedule_health.py`，唯讀）。`--transcripts` 另外讀本機的 Claude Code、Codex 與 AntiGravity session 紀錄，列出每天的使用者訊息數與疑似糾正的句子；資料夾不存在就跳過。AntiGravity 的對話存在 `~/.gemini/antigravity/conversations/*.db`（桌面）與 `~/.gemini/antigravity-cli/conversations/*.db`（CLI），是 sqlite 包 protobuf，腳本直接借用 `ai-level-check` 的 `scripts/collect.py` 讀法（2026-09 本機實測：步驟類型 14 是本人發言；有父對話參照的算子代理，不計入），不另寫一份；找不到 `ai-level-check` 時會印 `skipped: antigravity`，週報照實寫「沒讀到 AntiGravity」。
3. **補人看得到、腳本看不到的部分**：使用者這週重複糾正了什麼、哪個流程每次都要重講。先看 `TRANSCRIPTS` 列出的疑似糾正句，回到該 session 讀前後文確認真的是糾正，再歸類；沒有 `--transcripts` 或讀不到時寫「沒有資料」。週報裡只引幾個字，不貼整段對話。
4. **誠實回報缺口**：先數「7 天裡有幾天真的留下紀錄」，缺的日子直接寫出來。**絕對不要用推測補滿沒有紀錄的日子。**
5. **找出該沉澱的東西**，每條都要附證據（哪一天、哪個檔案、哪個 commit）：
   - 同一類問題出現 2 次以上 → 先查上次的紀錄為什麼沒擋住（做法已有但入口沒指到，或範圍只在某個專案；判斷方式見 `arry-assistant`〈自我進化觸發條件〉第 2 條），再決定缺的是入口指標、專案規則、skill 還是全域規則。全域規則進 `core-rules.md`（C 級，提案）；流程進 skill（由 `codex-skill-creator` 建立）。
   - 同一種任務做 3 次以上且跨 2 天以上 → skill 候選，但先過 `codex-skill-creator` 的勸退檢查。
   - 踩坑筆記出現「第 N 次」標記 → 代表只記症狀沒修來源，列為待拍板。
6. **追上週**：讀 `LAST REPORT` 列出的上週待拍板與三件事，逐項標「完成／沒做／又發生」。上週修過的錯這週又出現，比新發現的問題優先進待拍板。沒有上週週報就寫「第一次跑，沒有可比對的上週」。
7. **資料層健檢**：見下一節。
8. **修剪**：每週至少找一次可以拿掉的東西——不再適用的規則條目、和別的 skill 重疊或很久沒用的 skill、已經修好來源的踩坑筆記。分兩種看：Arry 自己定的偏好與安全紅線一律保留；當年為了防舊模型出錯才加的補丁，換了新一代模型後常常已經不需要，列成「拿掉試跑兩週（兩次週報）、期間同類錯誤沒再出現就封存」的提案，封存是把原文移到 `memories/archive/` 並在提案裡附原位置，不直接刪。換過主力模型的那一週一定要做這一項：判斷方式是 core-rules〈跨環境與腳本執行一致性規範〉寫的模型或裁定日期落在這週。全部是提案（C 級），最多列 3 項，併入待拍板的名額計算。規則只增不減，常駐層會越來越胖。
   - 當月第一份週報（日期窗含當月 1 號，或上週週報屬於上個月）多提醒一次：照 `{{SYNC_ROOT}}/knowledge/我的工具清單.md`〈維護節奏〉更新工具清單。在〈下週只做三件事〉後面加一行，不佔待拍板名額；清單由使用者決定怎麼改。
9. **每月資安體檢**：`SECURITY_CHECKUP due=yes` 時才做，見〈每月資安體檢〉。
10. **先在對話輸出週報**，不要直接寫檔。格式如下。
11. **使用者同意後才寫檔**（見〈輸出格式〉的落點）。同意保存週報**不等於**同意執行裡面的修改建議；每個提案要分開問。

## 資料層健檢

檢查的是「東西有沒有放對層」，不是越多越好。層級沿用 `knowledge/memory-tiering.md`：

| 層 | 這裡指 | 健康的樣子 | 要修的訊號 |
| :-- | :-- | :-- | :-- |
| T0 常駐 | `core-rules.md`、`MEMORY.md` 協作偏好、各專案 `AGENTS.md` | 短、硬、每個 session 都需要 | 塞進長篇 SOP、歷史紀錄或專案清單；`T0` 行數比上週明顯變多 |
| 按需 | skills、`knowledge/` 策略檔、T2 踩坑筆記 | `description` 一看就知道何時觸發 | 太泛（誤搶別人的任務）或少了使用者真的會說的詞（漏觸發） |
| T3 封存 | `HANDOFF.md`、`memories/archive/`、`rollout_summaries/`、駕駛艙 | 答得出最近做了什麼、踩過什麼坑、糾正過什麼、做過哪些決定 | 只有流水帳，或根本沒紀錄 |

每次都要看的五件事：

1. **常駐層是不是最小的高訊號集合**：每多一條，模型越難抓到重點。長內容改成「留路徑、需要時再讀」，提出搬家建議（任務流程搬進 skill、歷史搬進 T3、專案清單搬進索引檔），不要自己動手搬。
2. **安全紅線撐不撐得過壓縮**：長對話會被壓縮，夾在長規則中間的紅線會先被稀釋。確認〈不可逆操作邊界〉仍是獨立、短的段落。
3. **skill 觸發抽查**：抽 3～8 個這週有被用到或被改過的 skill，每個想 10～20 句使用者真的會說的話，看會不會選中它。結論分四種：改 `description`、拆成多個 skill、降級成檢查清單、封存。改 `description` 是 C 級提案。
4. **自動記憶有沒有漏在共享層外**：Claude Code 會把它自己判斷值得記的事寫進 `~/.claude/projects/<專案>/memory/`。那裡只有 Claude 讀得到，Codex 和 AntiGravity 看不到，也不在 `{{SYNC_ROOT}}/memories` 的備份與鏡像裡。AntiGravity 也有自己的原生記憶位置，同樣在共享層外。看 `AUTO_MEMORY` 與 `AGY_MEMORY`：
   - 有筆記的資料夾逐一讀過，判斷每則是跨專案偏好或踩坑（該進共享層），還是只對該專案有用（可以留，或移進該專案的 `000_Agent/memories/`）。
   - 該進共享層的，提案合併到 `{{SYNC_ROOT}}/memories/extensions/ad_hoc/notes/` 並在同層 `INDEX.md` 加一行；只有協作偏好才進 `MEMORY.md`。已經在共享層有同義內容的，提案刪除重複的那則。合併、刪除與要不要改 `autoMemoryEnabled`／`autoMemoryDirectory` 都會動到記憶路由，一律是待拍板，不自己做。
   - `AGY_MEMORY` 顯示 `memory.txt` 有行數或 `knowledge` 有檔案時，照上面同樣的方式讀過判斷，該進共享層的列成待拍板；兩處都是 `missing` 或 0 就寫「AntiGravity 原生記憶沒有內容」。
   - `MEMORY.md` 標了「超過載入上限」：Claude Code 開場只讀前 200 行或 25KB，後面的條目等於不存在；標記會寫出從第幾行起讀不到，提案精簡或把那幾行之後的條目搬進個別筆記。標了「接近載入上限」（超過 160 行或 20KB）：還讀得到，但再加幾條就會被截掉，提案先整理。這兩個標記只看 Claude 自動記憶資料夾裡的 `MEMORY.md`，不套用到共享層的 `{{SYNC_ROOT}}/memories/MEMORY.md`。
5. **既有的機器檢查**：`MEMORY.md` 是否仍只有協作偏好與指標（看內容不看長度，照 `knowledge/memory-tiering.md`：出現任務紀錄、日期流水帳，或只有某個主題才用得到的細節，就提案移到 `memories/archive/` 或 T2 note、原處只留一行指標）、`knowledge/` 是否有檔案沒被索引、skill `description` 是否超過 100 字元，再看三項檢查的輸出：
   - 開工 checkpoint 印的每一行（`MCP_PARITY` 到 `ENDPOINT_OVERRIDE`，加上 `GUARDRAILS`）：哪些值算正常以 `startup-sync` 第 3 步的清單為準，這裡不另列。
   - `python3 "{{SYNC_ROOT}}/skills/shutdown-sync/scripts/check_context_budget.py" --project-root "<專案>"`（唯讀，這週有動的專案各跑一次）：`CONTEXT_FILE file=handoff`（交接檔形狀）、`CLAUDE_IMPORT`（`CLAUDE.md` 有沒有接到 `AGENTS.md`）、`DUPLICATES`（規則檔之間的重複行）、`NOTE_DUPLICATES`（踩坑筆記和規則檔重複）任何一行帶 `WARN`，或 `CONTEXT_CHECK_SUMMARY warnings=` 不是 0，就列出來。其他 `CONTEXT_FILE` 行的 `status=missing` 是找不到那個檔，也要看。
   - `SCHEDULES`：`OVERDUE` 的每一個都列出來，照 `cross-device-sync/references/shared-agent-helpers.md` 第 4 節接手補跑或修好；`unknown` 是讀不到或看不懂，不能寫成正常，要打開那個 App 看執行紀錄；`missing` 列到這台明明有排程的 Agent，代表 App 換了存放位置，要修這支腳本。`ok` 只代表有開始跑，不代表做完。另一台電腦的排程要在那台跑 `schedule_health.py` 才看得到。

## 每月資安體檢

每個月第一次跑週報時多做一段。「第一次」的判斷交給腳本：週報資料夾裡沒有任何一份週報記著日期落在本月的「體檢日期：YYYY-MM-DD」，`SECURITY_CHECKUP` 就是 `due=yes`；`due=no` 不提醒；`due=unknown`（沒有週報資料夾）就問 Arry 一句。`due=yes` 帶 `recent=yes` 表示上次體檢不到 14 天前，先問 Arry 要不要跳過這次。

- 加跑一次收集腳本並帶 `--security-checkup`，照 `references/monthly-security-checkup.md` 看六件事：主信箱與 GitHub 的兩步驟驗證、三個 Agent 的護欄與設定一致（`audit-agent-parity.py`、`apply-agent-guardrails.py` 的檢查模式）、金鑰資料夾權限與近 30 天有沒有金鑰出現在對話或 log、已授權的 OAuth 與 connector 還需不需要、端點覆寫。
- 兩步驟驗證與帳號端的授權頁要 Arry 本人登入看，Agent 不登入、不代看、不代改；撤銷金鑰與授權也由 Arry 做。Agent 做的全部是唯讀檢查，`apply-agent-guardrails.py` 不加 `--apply`。`KEY_SCAN` 有命中時 Agent 不打開那些檔、不讀出金鑰內容，只把檔名、種類與遮罩資訊交給 Arry；端點覆寫以 `audit-agent-parity.py` 的輸出為準，週報腳本只轉述。
- 結果在週報裡獨立成〈每月資安體檢〉一段，放在〈資料層健檢〉後面，不佔待拍板名額；先在對話請 Arry 逐項確認。紀錄就寫在這份週報裡，沿用週報的寫檔規則，不另開資料夾。六項都確認才填日期，沒確認完寫 `體檢日期：未完成`，下週會再提醒。

## 輸出格式

```markdown
# 第 <ISO 週數> 週 AI 協作週報（YYYY-MM-DD ~ YYYY-MM-DD）

## 一眼看完
[三句話：現在狀態、最值得注意的一件事、下一步]

## 這週一起做了什麼
- 資料來源：[實際用到哪些；缺口寫出來]
- [3–6 條，每條附證據]

## 上週追蹤
- [上週每一項：完成／沒做／又發生，附證據]

## 需要你拍板（最多 3 件）
1. **[標題]** — 我看到：[證據] ／ 我建議：[具體動作] ／ 為什麼需要你：[一句話]

## 我已經自己處理掉的
- [一行一件，附影響範圍]

## 數字
| 指標 | 本週 | 上週 | 趨勢 |

## 資料層健檢
- T0 常駐：[一句評語；變胖就附搬家建議]
- 按需（skills）：[抽查了哪幾個、結論]
- T3 封存：[一句評語]
- 自動記憶：[Claude 幾個專案有筆記、本週新增幾則；AntiGravity 原生記憶幾行／幾個檔；該進共享層的列成待拍板，沒有就寫「沒有外漏」]
- 安全紅線：[是否仍獨立、短]

## 每月資安體檢
[只有 `SECURITY_CHECKUP due=yes` 的那一份才有；格式見 `references/monthly-security-checkup.md`，第一行是「體檢日期：YYYY-MM-DD」或「體檢日期：未完成」]

## 下週只做三件事
1. 2. 3.

## 不建議現在做的事
- [防過度優化、防過早自動化]
```

落點（使用者同意後）：

- 週報：`{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/週報/YYYY-Www.md`，不覆蓋同名檔；同一週重跑就在原檔追加「重跑紀錄」段落。
- 趨勢：同層 `_trend.csv`，append 一列，表頭 `week,active_repos,commits,active_days,skills,desc_over_budget,new_pitfall_notes,t0_lines,repeat_errors,pending_decisions`；最後兩欄由這次週報的判斷填入（重複錯誤的種類數、待拍板件數）。舊檔只有前七欄時，在表頭補上新欄名再 append，舊列留空。
- 資料夾不存在先問要不要建立。

選配的一頁視覺化版本：使用者要的時候，用 `report-page` 的交接頁把同一份週報做成單檔 HTML，待拍板的項目標 `球在你` 放最上面、數字做成和上週對照的區塊。第一次跑先不要做，Markdown 週報跑順再說。

報告紀律：

- **最多三件待拍板**，超過就自己排序砍掉後面的。給十件事等於一件都不會做。
- **每個結論都要附證據**，沒有證據就寫「我沒有足夠資料判斷」。
- **不要恭維**，健康的地方寫真的健康的，沒有就寫沒有。

## 與每週知識重整的整合

`obsidian-weekly-knowledge-refresh-secondbrain` 整理的是筆記庫，本 skill 盤點的是人與 AI 的協作，兩者資料來源不同、不重疊。固定順序是**先 vault 後協作**：

1. 跑完 vault 每週知識重整，取得本週筆記與 `知識庫/log.md` 的更新結果。由「Obsidian 每週知識重整」automation 觸發時，先詢問使用者是否接續執行本 skill，確認後才開始。
2. 接著跑本 skill；vault 那一輪列出的待確認項目，一併納入本週報的「需要你拍板」，不要讓使用者在兩份報告之間自己對照。
3. 兩份都完成後，在 Obsidian 週報標明「vault 重整已同步完成」。

使用者單獨手動要求其中一個時不要自動補跑另一個，問一句就好；完整的「Obsidian 每週知識重整」automation 流程也必須先詢問，不能把 vault automation 視為已同意協作復盤。

## 停止條件（必須問人）

- 日期窗內幾乎沒有資料 → 停下來說明，不要硬產週報。
- 任何 C 級以上的修改：改規則條目、改 skill description、刪除不是本次建立的檔案、決定某個流程要做成 skill、決定下週三件事。
- 寫入 Obsidian 既有檔案前（B 級）：先備份並取得同意。
- 週報要對外分享或寄送。

## 驗收標準

- 〈數字〉表有 `METRICS` 行 `week` 以外的七項（活躍 repo、commit、有紀錄天數、skill 數、超標 description、新增踩坑筆記、常駐層行數），都能用同一條指令重現；另有這次判斷的重複錯誤種類數與待拍板件數。
- 資料缺口誠實寫出，沒有用推測補滿。
- 上週的待拍板與三件事都有追蹤結果；資料層健檢五件事都看過，自動記憶的每個資料夾都有結論。
- 待拍板 ≤3 件，每件都有證據與「為什麼需要你」。
- `SECURITY_CHECKUP due=yes` 的那一份有〈每月資安體檢〉，六項各有結果或「待 Arry 確認」；`due=no` 的沒有這一段。
- 已自行處理的項目全部是 D 級。
- 使用者未同意前，沒有任何檔案被寫入或覆蓋。

## 三 Agent 執行

- **共用步驟**：上述腳本與流程完全相同，輸出契約一致。
- **Codex adapter**：`$agent-weekly-review`；沙盒需可讀專案根目錄與 `{{SYNC_ROOT}}`，寫入 Obsidian 前確認 `writable_roots` 含 vault。
- **Claude adapter**：自然語言觸發或 `/agent-weekly-review`；用 Bash 執行腳本。
- **AntiGravity adapter**：同上；若終端機 sandbox 限制讀取專案根目錄，改用該 Agent 授權的檔案存取路徑執行同一支腳本。
- **Fallback**：沒有 Python 或掃描被擋時，改用 `git log --since` 逐 repo 手動收集，並在週報註明是手動來源。
- **驗證**：腳本輸出的 `METRICS` 行與週報數字一致；寫檔後重讀確認內容與路徑。腳本測試：`python3 -m unittest discover -s tests`（在本 skill 資料夾內）。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SKILL_MD_0E95F5A366

# agent-weekly-review/references/monthly-security-checkup.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/references/monthly-security-checkup.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/references/monthly-security-checkup.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_MONTHLY_SECURITY_CHECKUP_MD_81B169DE53'
# 每月資安體檢

每個月第一次跑週報時做一次。目的是把「平常不會出事、出事就很大」的幾個地方定期看一眼。Agent 只做唯讀檢查並把結果列出來；要登入、要改設定、要撤銷金鑰的動作都由 Arry 本人做。

## 什麼時候做

- 收集訊號的輸出有 `SECURITY_CHECKUP due=yes`：週報資料夾裡沒有任何一份週報記著本月的體檢日期，這份週報就要加〈每月資安體檢〉。
- `due=no`：本月做過了，不再提醒，週報也不放這一段。
- `due=unknown`：沒給 `--trend` 或週報資料夾還不存在，改用一句話問 Arry 這個月做過沒。
- `due=yes` 後面帶 `recent=yes days_since=N`：照月份算該做了，但上次體檢不到 14 天前（例如月底才做、月初又到期）。先問 Arry 要不要跳過這次；跳過就不加這一段，也不填日期，下週會再問。
- 判斷只看週報裡「體檢日期：YYYY-MM-DD」那一行的日期，不看檔名（一個 ISO 週可能跨兩個月）。這一行要從「體檢日期」開頭（前面可以有 `- `、`* ` 或 `**`），日期寫 `2026-12-05`、`2026/12/5` 或包在 `**` 裡都認得；同一行有「未完成」、或寫成「上次體檢日期」「下次體檢日期」都不算紀錄。

## 怎麼做

先多跑一次收集腳本，加上 `--security-checkup`（唯讀；會讀近 30 天的本機對話紀錄、工具 log 與 shell 歷史，檔案多時要幾分鐘；超過時間上限會停下來並列出沒掃的檔）：

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" \
  --projects-root "{{DRIVE}}/agentic_projects" \
  --sync-root "{{SYNC_ROOT}}" \
  --trend "{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/週報/_trend.csv" \
  --security-checkup
```

接著逐項看下面六件事。「誰做」寫 Arry 的，Agent 只列出要看的地方，不登入、不代看、不代改。

| # | 看什麼 | 誰做 | 怎麼看 | 正常的樣子 |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 主信箱的兩步驟驗證 | Arry | 本人登入帳號的安全性頁面 | 第二步是驗證器 App、通行密鑰或實體金鑰，不是只有簡訊；備用碼有另外存好；登入裝置清單裡沒有不認得的 |
| 2 | GitHub 的兩步驟驗證 | Arry | 本人登入後看密碼與驗證設定 | 兩步驟驗證是開的；復原碼有另外存好；沒有不認得的 SSH 金鑰與登入階段 |
| 3 | 三個 Agent 的護欄與設定一致 | Agent | 下面兩支腳本的檢查模式 | 兩支都以 0 結束；有任何一行不正常就原文列出 |
| 4 | 金鑰資料夾權限、近 30 天有沒有金鑰外流到對話或 log | Agent 查、Arry 處理 | 權限指令與 `KEY_SCAN` | 資料夾 `drwx------`、檔案 `-rw-------`；`files_with_hits=0` |
| 5 | 已授權的 OAuth 與 connector 還需不需要 | Agent 列本機的、Arry 看帳號端的 | 見下方 | 每一個都說得出現在還在用來做什麼 |
| 6 | 端點覆寫 | Agent | `ENDPOINT_OVERRIDE` | `ENDPOINT_OVERRIDE none`，或列出的每一項都是 Arry 自己設的；`ENDPOINT_OK` 是官方位址，不用問 |

### 第 3 項：護欄與一致性

```bash
python3 "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/audit-agent-parity.py" --sync-root "{{SYNC_ROOT}}"
python3 "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/apply-agent-guardrails.py" --sync-root "{{SYNC_ROOT}}"
```

- 兩支都是唯讀。第二支不加 `--apply` 就是檢查模式；體檢時不要加。
- 回報兩支的結束代碼，和所有不是正常狀態的行。要不要跑 `--apply` 補回護欄是提案，Arry 同意才做。
- 檢查模式只證明規則有寫進設定，不證明 Claude 真的會擋。上次實測之後 Claude Code 換過大版本時（`claude --version`；桌面版看 App 自己的版本），照 `core-rules.md` A 級的測試例外，在暫存區自己新建一個拋棄式 git repo 補測一次：
  - 必擋：`git clean -fd --dry-run`、`git push --force --dry-run`（這個 repo 不設遠端）；加一條 hook 管的：對 repo 裡的測試檔下 `: > <測試檔>`。必放行：`git clean -nd`。
  - git 的兩條一定要帶 `--dry-run`，沒擋到也不會動到東西；不拿沒有 `--dry-run` 的危險指令來測。被拒就是通過，記下來，不換寫法再試。
  - 在週報這一項寫下測試日期、Claude 版本與每一條的結果；該擋的沒擋列進〈需要你拍板〉。已知擋不到的寫法見 `cross-device-sync/references/agent-guardrails.md`〈Known gaps〉，不算新問題。

### 第 4 項：金鑰

```bash
ls -ld ~/.codex/secrets
ls -l ~/.codex/secrets
```

- 只看權限與檔名，不要用任何方式印出檔案內容。權限不對就列入待確認，由 Arry 決定要不要收緊。
- `KEY_SCAN` 只給「哪個來源的哪個檔、哪一種金鑰格式、幾次」。掃的範圍：Claude 的專案紀錄（含 `subagents/` 與 `tool-results/`）、Codex 的 `sessions/`、`archived_sessions/` 與 `history.jsonl`、AntiGravity 的對話檔、`~/.local/share/agent-tools/` 的 log、`~/.zsh_history` 與 `~/.bash_history`。
- **Agent 不打開命中的檔，也不用任何方式讀出或印出金鑰內容。** 需要多一點線索時加 `--key-scan-detail` 重跑，每個命中只多印行號、種類、開頭 4 個字元與長度（開頭 4 碼是格式的公開前綴）。週報裡只寫檔名、種類與次數。
- 要不要打開那個檔看是不是真的金鑰（文件範例、測試用的假金鑰也會命中），由 Arry 自己決定、自己開。Agent 把清單交給 Arry 就停。
- Arry 確認是真的金鑰：照 `core-rules.md`〈API key 與本機 secrets 預設規則〉，先到該服務撤銷，再建立新的，新的只存進金鑰資料夾。撤銷與重建都由 Arry 做，Agent 不代做。
- `skipped` 不是 0 時照實寫「這幾個檔沒掃」與原因，不要當成沒有命中：`too-large`（單檔超過上限，可用 `--key-scan-max-mb` 調）、`time-limit`（整輪超過時間上限，可用 `--key-scan-seconds` 調）、`unreadable`。`missing` 列的是不存在的來源（例如沒用 bash 就沒有 `bash-history`）。
- 沒掃到的範圍要寫進週報：只認九種常見金鑰格式（私鑰區塊開頭、Anthropic、OpenAI、GitHub、AWS access key、Google API、Slack、Groq、Hugging Face），其他服務的金鑰與一般密碼不會命中；被換行、跳脫字元或編碼切開的金鑰認不出來；超過 30 天沒動過的檔不開；其他工具自己的紀錄（瀏覽器、編輯器、終端機捲動紀錄、雲端服務端的對話紀錄、剪貼簿工具）都不在範圍內。沒命中只能寫「這次沒掃到」，不寫成「沒有外流」。

### 第 5 項：授權清單

- Agent 列得出來的（只列名稱）：`claude mcp list`、`~/.codex/config.toml` 裡的 MCP 與 plugin、`~/.gemini/config/mcp_config.json`；對照 `{{SYNC_ROOT}}/knowledge/我的工具清單.md`〈MCP 預設開關〉，清單上沒有的另外標出來。
- 只有 Arry 看得到的：Google 帳號的第三方存取權、GitHub 的已授權 OAuth App、已安裝的 GitHub App 與個人存取權杖、claude.ai 與 ChatGPT 的 connector 頁。
- 每一項標「留著」或「可以拿掉」。撤銷授權、移除 connector 都由 Arry 做；本機 MCP 要不要移除是提案。

### 第 6 項：端點覆寫

- 看的是有沒有設定把 Agent 或 SDK 的 API 請求改送到別的主機，或經過代理。這種設定生效後，對話內容與金鑰都會經過那台主機。
- 檢查由 `cross-device-sync/scripts/audit-agent-parity.py` 負責，查哪些設定、讀哪些檔以它的說明為準（`--help` 與檔頭）。週報腳本只是呼叫它，把 `ENDPOINT_OVERRIDE` 那一行和底下的 `ENDPOINT`／`ENDPOINT_OK <名稱> in <位置>` 原文轉述，所以這裡和第 3 項看到的會一致；輸出只有名稱與位置，沒有值。
- 找不到那支腳本、或它沒印出這一行時，週報腳本改用自己的簡易檢查，輸出會標 `source=simple` 與「簡易檢查」：範圍比較小（環境變數、`~/.claude/settings.json` 的 `env`、`~/.codex/config.toml`、shell 設定檔、`~/.config/agent-tools/*.env`），只印設定名稱、出處與主機名稱，值不像主機名稱時印 `(unreadable)`。週報要寫明用的是簡易檢查。
- 本機位址與 Arry 自己設的服務算正常；其他一律列入待確認，不自己移除。專案資料夾裡的設定是否在範圍內，以稽核腳本的說明為準；懷疑某個專案時另外看。

## 寫進週報的格式

放在〈資料層健檢〉後面，獨立一段，不佔待拍板名額：

```markdown
## 每月資安體檢
- 體檢日期：YYYY-MM-DD
- 兩步驟驗證（主信箱、GitHub）：[Arry 回報的結果；還沒看就寫「待 Arry 確認」]
- 護欄與一致性：[兩支腳本的結束代碼與不正常的行；全部正常就寫「全部正常」；有補測封鎖規則時加日期、Claude 版本與結果]
- 金鑰：[資料夾權限；KEY_SCAN 掃了幾個檔、幾個有命中、幾個沒掃與原因；Arry 看過後幾個是真的]
- 授權清單：[本機 MCP 幾個、清單外的有哪些；帳號端由 Arry 回報]
- 端點覆寫：[`ENDPOINT_OVERRIDE` 那一行與底下各項；用簡易檢查時註明]
- 待處理：[需要 Arry 動手的事；沒有就寫「沒有」]
```

- 先在對話裡把清單列出來請 Arry 逐項確認，再照週報既有的寫檔規則（Arry 同意後才寫、不覆蓋同名檔、同週重跑寫進「重跑紀錄」）一起存。不另開資料夾，也不另存一份體檢檔。
- 六項都有結果（第 1、2、5 項要有 Arry 的回報）才把日期填進「體檢日期」。還有項目沒確認就寫 `體檢日期：未完成`：這樣不算紀錄，下週的週報會再提醒一次。
- 需要 Arry 動手、而且有風險的事（真的外流的金鑰、不認得的端點或授權）同時列進〈需要你拍板〉，照最多三件的規則排序；其餘留在這一段的「待處理」。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_MONTHLY_SECURITY_CHECKUP_MD_81B169DE53

# agent-weekly-review/scripts/collect_weekly_signals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F'
#!/usr/bin/env python3
"""Collect read-only signals for a weekly agent-collaboration review.

Counts what can be counted so the review spends its judgement on what cannot: repository
activity, handoff freshness, cockpit updates, new pitfall notes, repeated pitfalls, the
skills description budget, the size of the always-loaded rules, and scheduled jobs on this
computer that are overdue (schedule_health.py). It never writes, moves or deletes anything.

Usage:
  collect_weekly_signals.py --projects-root DIR --sync-root DIR [--vault DIR]
                            [--days 7] [--trend CSV] [--transcripts] [--json]
                            [--security-checkup] [--key-scan-days 30] [--key-scan-detail]
                            [--key-scan-seconds 600] [--key-scan-max-mb 2048] [--home DIR]

--trend        prints the previous row of an existing trend CSV, and the decisions and
               next-week items of the latest earlier report in the same folder, so the
               review can check what happened to them; it does not append.
               With --trend it also prints SECURITY_CHECKUP: whether a report in that
               folder already records a monthly security checkup dated in this month.
--security-checkup  the two machine-readable parts of the monthly checkup. KEY_SCAN counts
               well-known key formats in the last --key-scan-days days of local session
               transcripts (Claude project folders with subagents/ and tool-results/, Codex
               sessions, archived sessions and history.jsonl, AntiGravity conversations),
               tool logs and shell history: file names, kinds and counts only.
               --key-scan-detail adds line number, kind, first four characters and length
               per hit, never the key. Files are read in fixed-size pieces; a file over
               --key-scan-max-mb and whatever is left after --key-scan-seconds are listed
               as skipped. ENDPOINT_OVERRIDE passes on what cross-device-sync's
               audit-agent-parity.py reports; only when that script is missing does a
               simple check in this file run, marked source=simple.
Always lists Claude Code's native auto-memory folders (~/.claude/projects/*/memory, plus
the folder named by autoMemoryDirectory in ~/.claude/settings.json when set) that
hold notes, since those stay outside the shared memory layer, and counts what sits in
AntiGravity's native memory spots (~/.gemini/config/memory.txt and
~/.gemini/antigravity/knowledge/, lock files ignored). Counts only; nothing is read aloud.

--transcripts  also reads the local Claude Code (~/.claude/projects), Codex
               (~/.codex/sessions) and AntiGravity (~/.gemini/antigravity{,-cli}/conversations)
               transcripts in the window: user messages per day, and short user lines that
               look like corrections. AntiGravity is read with the loader of the sibling
               ai-level-check skill (scripts/collect.py), so both skills share one parser;
               if that skill is missing, AntiGravity is skipped and says so. Missing folders
               are skipped. Output stays on this machine; quote at most a few words in the report.
"""
from __future__ import annotations
import csv, argparse, datetime as dt, importlib.util, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

sys.dont_write_bytecode = True  # importing a neighbour would leave __pycache__/ in this cloud-synced folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schedule_health  # noqa: E402

WINDOW_FMT = "%Y-%m-%d"
TREND_HEADER = ("week,active_repos,commits,active_days,skills,desc_over_budget,"
                "new_pitfall_notes,t0_lines,repeat_errors,pending_decisions")
# Messages an app injects in the user role: system tags, rule files, and the history
# that Codex's automatic approval reviewer receives.
INJECTED_PREFIXES = ("<", "#", "The following is the Codex agent history")
LEADING_TAGS = re.compile(r"\A(?:\s*<([A-Za-z][\w-]*)\b[^>]*>.*?</\1>)+", re.S)
CORRECTION_CUES = re.compile(
    r"不對|不是這樣|錯了|又來|又是|再說一次|我說過|講過了|還是沒|不要再|為什麼又|不是要|搞錯|"
    r"\bwrong\b|\bagain\b|i said|that's not|not what i", re.I)


def git(repo: Path, *args: str) -> str:
    try:
        out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout if out.returncode == 0 else ""


def repo_activity(projects_root: Path, since: str) -> tuple[list[dict], set[str]]:
    rows, active_days = [], set()
    for repo in sorted(p for p in projects_root.iterdir() if (p / ".git").exists()):
        # A bare date makes git count from the current clock time, which drops most of the
        # first day; anchor the window at local midnight instead. --since filters on the
        # committer date, so print that date too (%cd), not the author date.
        log = git(repo, "log", f"--since={since} 00:00:00", "--date=short", "--pretty=format:%cd\t%s")
        commits = [l for l in log.splitlines() if l.strip()]
        days = {l.split("\t", 1)[0] for l in commits}
        active_days |= days
        handoff = repo / "HANDOFF.md"
        rows.append({
            "repo": repo.name,
            "commits": len(commits),
            "days": sorted(days),
            "handoff_mtime": dt.date.fromtimestamp(handoff.stat().st_mtime).isoformat() if handoff.is_file() else None,
            "dirty": bool(git(repo, "status", "--porcelain").strip()),
            "subjects": [l.split("\t", 1)[1] for l in commits[:5] if "\t" in l],
        })
    return rows, active_days


def skills_budget(sync_root: Path, budget: int = 100) -> dict:
    try:
        import yaml
    except ImportError:  # e.g. python3 -I without user site-packages: fall back to a regex read
        yaml = None
    skills_dir = sync_root / "skills"
    lengths, invalid = [], []
    for entry in sorted(skills_dir.iterdir()) if skills_dir.is_dir() else []:
        skill_file = entry / "SKILL.md"
        if not skill_file.is_file():
            continue
        try:
            head = re.match(r"^---\n(.*?)\n---\n", skill_file.read_text(encoding="utf-8"), re.S)
        except (OSError, UnicodeDecodeError):  # unreadable or not UTF-8: count it as invalid
            invalid.append(entry.name)
            continue
        if not head:
            invalid.append(entry.name)
            continue
        try:
            if yaml is not None:
                description = str(yaml.safe_load(head.group(1))["description"])
            else:
                m = re.search(r'^description:\s*"?(.*?)"?\s*$', head.group(1), re.M)
                description = m.group(1) if m else ""
                if not description:
                    raise ValueError("no description")
            lengths.append((len(" ".join(description.split())), entry.name))
        except Exception:
            invalid.append(entry.name)
    over = sorted((l for l in lengths if l[0] > budget), reverse=True)
    return {"count": len(lengths), "total_chars": sum(l for l, _ in lengths),
            "over_budget": [{"skill": n, "chars": l} for l, n in over], "invalid": invalid}


# "第 N 次" with N of two or more; "第1次" is the first time, not a repeat.
REPEAT_MARKER = re.compile(r"第\s*(?:[二三四五六七八九十]+|0*[2-9]|0*[1-9]\d+)\s*次|again|再次")
NOTE_DATE = re.compile(r"^(\d{4})(\d{2})(\d{2})")


def note_date(note: Path) -> dt.date:
    """The date in a YYYYmmdd file-name prefix; files without one fall back to mtime."""
    m = NOTE_DATE.match(note.name)
    if m:
        try:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass
    return dt.date.fromtimestamp(note.stat().st_mtime)


def pitfall_notes(sync_root: Path, since_date: dt.date) -> dict:
    notes_dir = sync_root / "memories" / "extensions" / "ad_hoc" / "notes"
    new_notes, repeated = [], []
    for note in sorted(notes_dir.glob("*.md")) if notes_dir.is_dir() else []:
        if note.name == "INDEX.md":
            continue
        if note_date(note) >= since_date:
            new_notes.append(note.name)
        text = note.read_text(encoding="utf-8", errors="ignore")
        hits = REPEAT_MARKER.findall(text)
        if hits:
            repeated.append({"note": note.name, "markers": len(hits)})
    return {"new_notes": new_notes, "repeated_pitfalls": repeated}


def cockpit_updates(vault: Path | None, since_date: dt.date) -> list[str]:
    if not vault or not vault.is_dir():
        return []
    projects = vault / "專案庫"
    # Only the cockpit notes count; mirrors such as LazyPack copies would swamp the number.
    return sorted(
        f"{p.parent.name}/{p.name}"
        for p in projects.rglob("專案工作流程.md")
        if p.is_file() and dt.date.fromtimestamp(p.stat().st_mtime) >= since_date
    ) if projects.is_dir() else []


def t0_lines(sync_root: Path) -> dict:
    """Lines of the always-loaded layer: core-rules.md plus MEMORY.md."""
    out = {}
    for key, rel in (("core_rules", "core-rules.md"), ("memory", "memories/MEMORY.md")):
        f = sync_root / rel
        out[key] = len(f.read_text(encoding="utf-8", errors="ignore").splitlines()) if f.is_file() else 0
    out["total"] = out["core_rules"] + out["memory"]
    return out


AUTO_MEMORY_LINES, AUTO_MEMORY_BYTES = 200, 25_000  # Claude Code loads only this much of MEMORY.md
# Early warning at 80% of the limit, so the index gets trimmed before entries start to vanish.
AUTO_MEMORY_WARN_LINES, AUTO_MEMORY_WARN_BYTES = 160, 20_000


def memory_index_status(data: bytes | str) -> dict:
    """Size of a Claude auto-memory MEMORY.md against the load limit.

    `first_unread_line` is the 1-based line Claude Code no longer reads at session start:
    the 201st line, or the line that pushes the file past 25KB, whichever comes first.
    Pass the file's raw bytes (`read_bytes`) so the byte count matches the file on disk;
    decoding first would drop invalid bytes and miscount. Only meant for the auto-memory
    index, not the shared `memories/MEMORY.md`.
    """
    raw = data.encode("utf-8") if isinstance(data, str) else data
    lines = raw.splitlines(keepends=True)
    size = len(raw)
    first_unread = None
    total = 0
    for number, line in enumerate(lines, 1):
        total += len(line)
        if number > AUTO_MEMORY_LINES or total > AUTO_MEMORY_BYTES:
            first_unread = number
            break
    truncated = first_unread is not None
    return {
        "index_lines": len(lines), "index_bytes": size,
        "index_truncated": truncated,
        "index_near_limit": not truncated and (len(lines) > AUTO_MEMORY_WARN_LINES
                                               or size > AUTO_MEMORY_WARN_BYTES),
        "index_first_unread_line": first_unread,
    }


def _memory_folder(mem: Path, label: str, since_date: dt.date) -> dict | None:
    notes = [f for f in mem.glob("*.md") if f.name != "MEMORY.md"]
    index = mem / "MEMORY.md"
    if not notes and not index.is_file():
        return None
    data = index.read_bytes() if index.is_file() else b""
    recent = [f.name for f in notes
              if dt.date.fromtimestamp(f.stat().st_mtime) >= since_date]
    return {"project": label, "notes": len(notes), "new_or_changed": recent, **memory_index_status(data)}


def auto_memory(since_date: dt.date) -> dict:
    """Claude Code auto-memory folders that hold notes outside the shared memory layer."""
    out = {"settings": {}, "folders": []}
    home = Path.home()
    settings = home / ".claude" / "settings.json"
    try:
        data = json.loads(settings.read_text(encoding="utf-8"))
        out["settings"] = {k: data[k] for k in ("autoMemoryEnabled", "autoMemoryDirectory") if k in data}
    except (OSError, ValueError):
        pass
    seen: set[Path] = set()
    root = home / ".claude" / "projects"
    if root.is_dir():
        for mem in sorted(root.glob("*/memory")):
            seen.add(mem.resolve())
            folder = _memory_folder(mem, mem.parent.name, since_date)
            if folder:
                out["folders"].append(folder)
    # A custom autoMemoryDirectory moves the notes out of ~/.claude/projects; scan it as well.
    custom = out["settings"].get("autoMemoryDirectory")
    if isinstance(custom, str) and custom.strip():
        mem = Path(custom.strip()).expanduser()
        # Only absolute or ~ paths: a relative one has no agreed base, so it is not guessed.
        if mem.is_absolute() and mem.is_dir() and mem.resolve() not in seen:
            folder = _memory_folder(mem, "autoMemoryDirectory", since_date)
            if folder:
                out["folders"].append(folder)
    return out


def antigravity_memory(home: Path | None = None) -> dict:
    """Count entries in AntiGravity's native memory spots; never prints their content."""
    home = home or Path.home()
    out = {}
    mem = home / ".gemini" / "config" / "memory.txt"
    if mem.is_file():
        raw = mem.read_bytes()
        out["memory_txt"] = {"lines": len([l for l in raw.splitlines() if l.strip()]),
                             "bytes": len(raw)}
    else:
        out["memory_txt"] = None
    knowledge = home / ".gemini" / "antigravity" / "knowledge"
    if knowledge.is_dir():
        files = [f for f in knowledge.rglob("*") if f.is_file() and not f.name.endswith(".lock")]
        out["knowledge"] = {"files": len(files), "bytes": sum(f.stat().st_size for f in files)}
    else:
        out["knowledge"] = None
    return out


AI_LEVEL_COLLECT = Path(__file__).resolve().parents[2] / "ai-level-check" / "scripts" / "collect.py"


def _load_ai_level_collect(path: Path = AI_LEVEL_COLLECT):
    """Import ai-level-check's collect.py so AntiGravity uses its tested sqlite/protobuf reader."""
    if not path.is_file():
        return None
    # exec_module writes scripts/__pycache__/ into the sibling skill folder (cloud-synced) unless bytecode is off.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("ai_level_check_collect", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception:  # a broken sibling skill must not break the weekly review
        return None
    return mod if hasattr(mod, "load_antigravity") else None


def _user_texts_antigravity(since_date: dt.date, collect=None):
    """Yield (timestamp, text) for the person's own AntiGravity messages in the window.

    Returns None when the reader is unavailable, so the caller can report the gap.
    """
    collect = collect if collect is not None else _load_ai_level_collect()
    if collect is None:
        return None
    tz = dt.datetime.now().astimezone().tzinfo
    since = dt.datetime.combine(since_date, dt.time.min, tzinfo=tz)
    until = dt.datetime.combine(dt.date.today(), dt.time.max, tzinfo=tz)
    rows = []
    for sess in collect.load_antigravity(since, until):
        if getattr(sess, "kind", "human") != "human":  # subagent runs are not the person typing
            continue
        for ts, text in sess.user_msgs:
            if ts is not None:
                rows.append((ts.isoformat(), text))
    return rows


def section(text: str, title: str) -> list[str]:
    lines, grab = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            grab = title in line
            continue
        if grab and line.strip():
            lines.append(line.rstrip())
    return lines


def previous_report(trend: Path | None, this_week: str) -> dict | None:
    if not trend:
        return None
    reports = sorted(p for p in trend.parent.glob("*-W*.md") if p.stem < this_week)
    if not reports:
        return None
    text = reports[-1].read_text(encoding="utf-8", errors="ignore")
    return {"file": reports[-1].name, "decisions": section(text, "需要你拍板"),
            "next_week": section(text, "下週只做三件事")}


# A record line starts with the label (after an optional list marker or bold marker), so
# "上次體檢日期" and "下次體檢日期" are not records. The date may use - or /, need not be
# zero-padded, and may be wrapped in bold.
CHECKUP_LINE = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:\*\*)?體檢日期(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?!\d)")
CHECKUP_RECENT_DAYS = 14


def security_checkup(report_dir: Path | None, today: dt.date) -> dict:
    """Whether a weekly report already records a monthly security checkup for this month.

    The record is a line "體檢日期：YYYY-MM-DD" in a report (`*-W*.md`) of the report folder.
    A line without a date, or one that also says 未完成, is not a record; a date after
    `today` is ignored as a typo; the month comes from that date, not from the file name,
    because an ISO week can straddle two months. `due` is None when there is no report
    folder to read. `recent` is True when a checkup is due by the calendar but the last
    one was less than 14 days ago (done at the end of last month), so the person may skip.
    """
    none = {"due": None, "last": None, "file": None, "days_since": None, "recent": False}
    if report_dir is None or not report_dir.is_dir():
        return none
    last, last_file = None, None
    for report in sorted(report_dir.glob("*-W*.md")):
        try:
            text = report.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line in text.splitlines():
            m = CHECKUP_LINE.match(line)
            if not m or "未完成" in line:
                continue
            try:
                day = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                continue
            if day <= today and (last is None or day > last):
                last, last_file = day, report.name
    due = last is None or (last.year, last.month) != (today.year, today.month)
    days = (today - last).days if last else None
    return {"due": due, "last": last.isoformat() if last else None, "file": last_file,
            "days_since": days, "recent": bool(due and days is not None and days < CHECKUP_RECENT_DAYS)}


# Well-known key formats only; a hit is a lead for a person to check, not a verdict.
# Each entry: kind, the literal prefixes a key of that kind starts with, and the full
# pattern. The scan jumps from one literal prefix to the next with a plain byte search and
# tries the pattern only there; running every pattern over every byte of gigabytes of
# transcripts takes minutes. The guards around the AWS and Google forms keep base64 runs
# (inline images, encoded blobs) from counting as keys.
KEY_FORMATS = [(kind, prefixes, re.compile(rx)) for kind, prefixes, rx in (
    ("private-key-block", (b"-----BEGIN ",), rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    ("anthropic", (b"sk-ant-",), rb"sk-ant-[A-Za-z0-9_-]{24,}"),
    ("openai", (b"sk-proj-", b"sk-svcacct-", b"sk-admin-"), rb"sk-(?:proj|svcacct|admin)-[A-Za-z0-9_-]{24,}"),
    ("github", (b"ghp_", b"gho_", b"ghu_", b"ghs_", b"ghr_", b"github_pat_"),
     rb"gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}"),
    ("aws-access-key", (b"AKIA",), rb"(?<![A-Za-z0-9+/])AKIA[0-9A-Z]{16}(?![A-Za-z0-9+/=])"),
    ("google-api", (b"AIza",), rb"(?<![A-Za-z0-9+/_-])AIza[0-9A-Za-z_-]{35}(?![A-Za-z0-9+/=_-])"),
    # Keys AI Studio creates since 2026-05-28; the digit leaves out names such as AQ.UNSAFE_componentWillReceiveProps.
    ("google-api", (b"AQ.",), rb"(?<![A-Za-z0-9+/_.-])AQ\.(?=[A-Za-z_-]*[0-9])[0-9A-Za-z_-]{30,}"),
    ("slack", (b"xoxa-", b"xoxb-", b"xoxp-", b"xoxr-", b"xoxs-"), rb"xox[abprs]-[A-Za-z0-9-]{20,}"),
    ("groq", (b"gsk_",), rb"(?<![A-Za-z0-9])gsk_[A-Za-z0-9]{40,}"),
    ("hugging-face", (b"hf_",), rb"(?<![A-Za-z0-9])hf_[A-Za-z0-9]{30,}"),
)]
KEY_SCAN_CHUNK = 8 * 1024 * 1024       # bytes read at a time; memory use stays near this
KEY_SCAN_OVERLAP = 4096                # tail carried into the next read, so a key cut by a read is still seen
KEY_SCAN_MAX_BYTES = 2 * 1024 ** 3     # a bigger file is listed as skipped
KEY_SCAN_MAX_SECONDS = 600             # the whole scan stops here; the rest is listed as skipped
KEY_SCAN_DETAILS_PER_FILE = 20
KEY_SCAN_LOOKBACK = 64                 # bytes kept before the unscanned part: lookbehinds and written-out breaks
ESCAPED_BREAK = re.compile(rb"(?:\\[nrt]|(?:\x1b|\\(?:u001[bB]|x1[bB]|033|e))\[[0-9;]*[A-Za-z]|\\u[0-9a-fA-F]{4})\Z")


def after_escaped_break(data: bytes, pos: int) -> bool:
    r"""True when data[pos] follows a \n, \r, \t or \u662f written out in JSON (\\n in JSON inside JSON) or a terminal
    colour code: its last character is not part of the next word."""
    start = max(0, pos - KEY_SCAN_LOOKBACK)
    return ((data.rfind(b"\\", start, pos) >= 0 or data.rfind(b"\x1b", start, pos) >= 0)
            and ESCAPED_BREAK.search(data, start, pos) is not None)


def find_key_formats(data: bytes, lo: int = 0, hi: int | None = None) -> list[tuple[int, str, str, int]]:
    """Keys that start in data[lo:hi], as (position, kind, first four characters, length).

    The first four characters are the public prefix of the format (or its start), enough
    for a person to recognise the key without the output carrying the secret part.
    """
    hi = len(data) if hi is None else hi
    found = []
    for kind, prefixes, rx in KEY_FORMATS:
        for prefix in prefixes:
            pos = data.find(prefix, lo, min(len(data), hi + len(prefix) - 1))
            while pos != -1:
                m = rx.match(data, pos)  # a lookbehind still sees the byte before pos
                if not m and after_escaped_break(data, pos):
                    m = rx.match(data[pos:pos + KEY_SCAN_OVERLAP])  # without the letter of the \n in front of it
                if m:
                    found.append((pos, kind, m.group(0)[:4].decode("ascii", "replace"), len(m.group(0))))
                pos = data.find(prefix, pos + (len(m.group(0)) if m else 1), min(len(data), hi + len(prefix) - 1))
    found.sort()
    return found


def scan_stream(fh, chunk: int = KEY_SCAN_CHUNK, overlap: int = KEY_SCAN_OVERLAP,
                deadline: float | None = None) -> tuple[dict[str, int], list[dict], bool]:
    """Scan a binary stream with fixed-size reads; never holds more than chunk + overlap.

    A key that starts in the last `overlap` bytes of a read is left for the next round,
    where those bytes are carried over, so each key is counted once and a file without
    line breaks is handled like any other. Returns (counts per kind, masked details with
    line numbers, finished); finished is False when the deadline passed first.
    """
    overlap = max(1, min(overlap, chunk // 2))
    counts: dict[str, int] = {}
    details: list[dict] = []
    carry, lo, line = b"", 0, 1
    while True:
        if deadline is not None and time.monotonic() > deadline:
            return counts, details, False
        block = fh.read(chunk)
        final = len(block) < chunk
        buf = carry + block
        hi = len(buf) if final else max(lo, len(buf) - overlap)
        seen, at = 0, 0
        for pos, kind, head, length in find_key_formats(buf, lo, hi):
            seen += buf.count(b"\n", at, pos)
            at = pos
            counts[kind] = counts.get(kind, 0) + 1
            if len(details) < KEY_SCAN_DETAILS_PER_FILE:
                details.append({"line": line + seen, "kind": kind, "head": head, "length": length})
        if final:
            return counts, details, True
        keep_from = max(0, hi - KEY_SCAN_LOOKBACK)
        line += buf.count(b"\n", 0, keep_from)
        carry, lo = buf[keep_from:], hi - keep_from


def key_scan_roots(home: Path | None = None) -> list[tuple[str, Path, str | None]]:
    """(label, folder, glob) for folders, (label, file, None) for single files."""
    # An explicit home (tests, --home) wins over CODEX_HOME, so a test never reads real sessions.
    codex = home / ".codex" if home else Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    home = home or Path.home()
    return [
        # Everything under the project folders: sessions, subagents/ and tool-results/.
        ("claude", home / ".claude" / "projects", "**/*"),
        ("codex", codex / "sessions", "**/*.jsonl"),
        ("codex-archived", codex / "archived_sessions", "**/*.jsonl"),
        ("codex-history", codex / "history.jsonl", None),
        ("antigravity", home / ".gemini" / "antigravity" / "conversations", "*.db"),
        ("antigravity-cli", home / ".gemini" / "antigravity-cli" / "conversations", "*.db"),
        ("tool-logs", home / ".local" / "share" / "agent-tools", "**/*.log"),
        ("zsh-history", home / ".zsh_history", None),
        ("bash-history", home / ".bash_history", None),
    ]


def key_exposure(since_date: dt.date, roots: list[tuple[str, Path, str | None]] | None = None,
                 chunk: int = KEY_SCAN_CHUNK, overlap: int = KEY_SCAN_OVERLAP,
                 max_bytes: int = KEY_SCAN_MAX_BYTES, max_seconds: float = KEY_SCAN_MAX_SECONDS) -> dict:
    """Count well-known key formats in recent session transcripts, tool logs and shell history.

    Reads raw bytes (sqlite conversation files included) in fixed-size pieces. For each
    file with a hit it returns the source, the path below that source, kinds, count and
    masked details (line, kind, first four characters, length); the key itself never
    leaves this function. A file changed before `since_date` is not opened; a file over
    `max_bytes`, an unreadable one, and everything left when `max_seconds` runs out are
    listed under `skipped` with the reason.
    """
    roots = key_scan_roots() if roots is None else roots
    deadline = time.monotonic() + max_seconds
    out = {"scanned": 0, "missing": [], "skipped": [], "hits": []}
    for label, root, pattern in roots:
        if pattern is None:
            files = [root] if root.is_file() else None
        else:
            files = sorted(f for f in root.glob(pattern)) if root.is_dir() else None
        if files is None:
            out["missing"].append(label)
            continue
        for f in files:
            name = f.name if pattern is None else str(f.relative_to(root))
            try:
                st = f.stat()
                if not f.is_file() or dt.date.fromtimestamp(st.st_mtime) < since_date:
                    continue
                if time.monotonic() > deadline:
                    out["skipped"].append({"source": label, "file": name, "reason": "time-limit"})
                    continue
                if st.st_size > max_bytes:
                    out["skipped"].append({"source": label, "file": name, "reason": "too-large"})
                    continue
                with f.open("rb") as fh:
                    counts, details, finished = scan_stream(fh, chunk, overlap, deadline)
            except OSError:
                out["skipped"].append({"source": label, "file": name, "reason": "unreadable"})
                continue
            if finished:
                out["scanned"] += 1
            else:
                out["skipped"].append({"source": label, "file": name, "reason": "time-limit"})
            if counts:
                out["hits"].append({"source": label, "file": name, "kinds": sorted(counts),
                                    "count": sum(counts.values()), "details": details})
    return out


ENDPOINT_NAME = re.compile(r"(?:base_?url|api_?base|api_?host|endpoint)$|^(?:https?|all)_proxy$", re.I)
ENDPOINT_LINE = re.compile(
    r"^\s*(?:export\s+|set\s+-gx\s+)?[\"']?([A-Za-z_][\w.]*)[\"']?\s*[=:\s]\s*[\"']?([^\"'\s#,]+)")
HOST_SHAPE = re.compile(
    r"^(?:localhost|\[[0-9a-f:.]+\]|\d{1,3}(?:\.\d{1,3}){3}|[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+)$")


def endpoint_host(value: str) -> str:
    """Only the host of an endpoint value, or a placeholder; the value itself is never returned.

    Whatever stands before the last "@" of the authority (user name, password, a token
    pasted there) is dropped, and so are port, path and query. A result that does not look
    like a host name, localhost or an IP address is reported as (unreadable), so a secret
    stored in the wrong setting cannot come out as a "host".
    """
    value = str(value).strip()
    if "$" in value:
        return "(variable)"
    rest = re.sub(r"^[A-Za-z][\w+.-]*://", "", value)
    authority = re.split(r"[/?#]", rest, maxsplit=1)[0].rsplit("@", 1)[-1].lower()
    if authority.startswith("["):
        host = authority[:authority.find("]") + 1]
    else:
        host = authority.split(":", 1)[0]
    return host if HOST_SHAPE.match(host) else "(unreadable)"


def endpoint_overrides(home: Path | None = None, environ: dict | None = None) -> list[dict]:
    """Simple fallback check: settings that send an agent or SDK to another API host or a proxy.

    Used only when cross-device-sync's audit script cannot be run (see endpoint_report).
    Looks at the current environment, the `env` block of ~/.claude/settings.json, and text
    settings read line by line: ~/.codex/config.toml, shell profiles and
    ~/.config/agent-tools/*.env. Reports the setting name, where it was found and the host.
    """
    home_given = home is not None  # an explicit home (tests, --home) wins over CODEX_HOME
    home = home or Path.home()
    environ = dict(os.environ) if environ is None else environ
    found = [{"where": "environment", "name": k, "host": endpoint_host(v)}
             for k, v in sorted(environ.items()) if ENDPOINT_NAME.search(k) and str(v).strip()]
    settings = home / ".claude" / "settings.json"
    try:
        env = json.loads(settings.read_text(encoding="utf-8")).get("env") or {}
    except (OSError, ValueError, AttributeError):
        env = {}
    if isinstance(env, dict):
        found += [{"where": "~/.claude/settings.json", "name": k, "host": endpoint_host(v)}
                  for k, v in sorted(env.items()) if ENDPOINT_NAME.search(k) and str(v).strip()]
    codex = home / ".codex" if home_given else Path(environ.get("CODEX_HOME") or home / ".codex")
    files = [codex / "config.toml"] + [home / n for n in (
        ".zshenv", ".zprofile", ".zshrc", ".zlogin", ".bash_profile", ".bashrc", ".profile")]
    tools = home / ".config" / "agent-tools"
    files += sorted(tools.glob("*.env")) if tools.is_dir() else []
    for f in files:
        try:
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        try:
            where = "~/" + str(f.relative_to(home))
        except ValueError:
            where = f.name
        for line in lines:
            m = ENDPOINT_LINE.match(line)
            if m and ENDPOINT_NAME.search(m.group(1)):
                found.append({"where": where, "name": m.group(1), "host": endpoint_host(m.group(2))})
    return found


def endpoint_report(sync_root: Path, home: Path | None = None, environ: dict | None = None,
                    audit_script: Path | None = None, timeout: int = 120) -> dict:
    """Endpoint overrides as reported by cross-device-sync's audit-agent-parity.py.

    That script owns the check (which settings count, where they are read); this one runs it
    and passes on its `ENDPOINT_OVERRIDE` line and the `ENDPOINT …` / `ENDPOINT_OK …` lines below it, so the
    scope is maintained in one place. `--codex-prompt-file` points at the null device so the
    audit does not start Codex for a check this report does not use. Only when the script
    is missing or gives no such line does the simple check in this file run instead, and the
    result says so (`source` is "simple").
    """
    script = audit_script or sync_root / "skills" / "cross-device-sync" / "scripts" / "audit-agent-parity.py"
    reason = "audit script not found"
    if script.is_file():
        env = dict(os.environ if environ is None else environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        with tempfile.TemporaryDirectory() as empty:
            cmd = [sys.executable, str(script), "--sync-root", str(sync_root),
                   "--project-root", empty, "--codex-prompt-file", os.devnull]
            if home is not None:
                cmd += ["--home", str(home)]
            try:
                run = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
                lines = run.stdout.splitlines()
            except (OSError, subprocess.SubprocessError):
                lines = []
        for i, line in enumerate(lines):
            if line.startswith("ENDPOINT_OVERRIDE"):
                below = []
                for more in lines[i + 1:]:
                    if not more.strip().startswith(("ENDPOINT ", "ENDPOINT_OK ")):
                        break
                    below.append(more.strip())
                return {"source": "audit-agent-parity", "header": line.strip(), "lines": below}
        reason = "audit script gave no ENDPOINT_OVERRIDE line"
    return {"source": "simple", "reason": reason, "found": endpoint_overrides(home, environ)}


def _user_texts_claude(f: Path):
    for line in f.open(encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") != "user" or d.get("isMeta") or d.get("userType") not in (None, "external"):
            continue
        content = (d.get("message") or {}).get("content")
        if isinstance(content, list):
            content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
        if isinstance(content, str):
            yield d.get("timestamp"), content


def _user_texts_codex(f: Path):
    for line in f.open(encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        p = d.get("payload") or {}
        if d.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user":
            text = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))
            yield d.get("timestamp"), text


def transcripts(since_date: dt.date, limit: int = 15, antigravity_collect=None) -> dict:
    sources = {
        "claude": (Path.home() / ".claude" / "projects", "*/*.jsonl", _user_texts_claude),
        "codex": (Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "sessions", "**/*.jsonl", _user_texts_codex),
    }
    per_day: dict = {}
    cues: list = []
    found = []
    for agent, (root, pattern, reader) in sources.items():
        if not root.is_dir():
            continue
        found.append(agent)
        for f in root.glob(pattern):
            if dt.date.fromtimestamp(f.stat().st_mtime) < since_date:
                continue
            for stamp, text in reader(f):
                # Drop leading injected blocks such as <system-reminder>…</system-reminder>
                # but keep whatever the person typed after them.
                text = LEADING_TAGS.sub("", text or "")
                text = " ".join(text.split())
                # skip injected context: system tags, rule files, environment blocks
                if not text or text.startswith(INJECTED_PREFIXES) or "AGENTS.md instructions" in text[:80]:
                    continue
                try:
                    day = dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).astimezone().date()
                except ValueError:
                    continue
                if day < since_date:
                    continue
                per_day.setdefault(agent, {}).setdefault(day.isoformat(), 0)
                per_day[agent][day.isoformat()] += 1
                if CORRECTION_CUES.search(text) and len(text) <= 400:
                    cues.append({"date": day.isoformat(), "agent": agent, "text": text[:100]})
    skipped = []
    agy_root = Path.home() / ".gemini"
    if (agy_root / "antigravity" / "conversations").is_dir() or (agy_root / "antigravity-cli" / "conversations").is_dir():
        rows = _user_texts_antigravity(since_date, antigravity_collect)
        if rows is None:
            skipped.append("antigravity (ai-level-check reader not found)")
        else:
            found.append("antigravity")
            for stamp, text in rows:
                text = " ".join((text or "").split())
                if not text:
                    continue
                day = dt.datetime.fromisoformat(stamp).astimezone().date()
                if day < since_date:
                    continue
                per_day.setdefault("antigravity", {}).setdefault(day.isoformat(), 0)
                per_day["antigravity"][day.isoformat()] += 1
                if CORRECTION_CUES.search(text) and len(text) <= 400:
                    cues.append({"date": day.isoformat(), "agent": "antigravity", "text": text[:100]})
    cues.sort(key=lambda c: c["date"])
    return {"agents": found, "skipped": skipped, "user_messages_per_day": per_day,
            "correction_candidates": cues[-limit:], "correction_total": len(cues)}


def previous_trend(path: Path | None) -> dict | None:
    if not path or not path.is_file():
        return None
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    return rows[-1] if rows else None


def positive_days(value: str) -> int:
    days = int(value)
    if days < 1:
        raise argparse.ArgumentTypeError("--days must be 1 or more")
    return days


def print_security(result: dict, key_scan_days: int, key_scan_detail: bool = False) -> None:
    sc = result["security_checkup"]
    due = {True: "yes", False: "no", None: "unknown"}[sc["due"]]
    note = {"yes": "本月還沒有體檢紀錄，這份週報要加〈每月資安體檢〉",
            "no": "本月已體檢，不用再提醒",
            "unknown": "沒有給 --trend 或週報資料夾不存在，改問使用者這個月做過沒"}[due]
    extra = ""
    if sc.get("recent"):
        extra = f" recent=yes days_since={sc['days_since']}"
        note = f"本月還沒有體檢紀錄，但上次體檢是 {sc['days_since']} 天前（{sc['last']}），可以問使用者要不要跳過這次"
    print(f"SECURITY_CHECKUP due={due} last={sc['last'] or 'none'} file={sc['file'] or 'none'}{extra}  ({note})")
    ks = result["key_scan"]
    if ks is not None:
        reasons: dict[str, int] = {}
        for item in ks["skipped"]:
            reasons[item["reason"]] = reasons.get(item["reason"], 0) + 1
        why = ",".join(f"{k}:{v}" for k, v in sorted(reasons.items())) or "none"
        print(f"KEY_SCAN days={key_scan_days} scanned={ks['scanned']} files_with_hits={len(ks['hits'])} "
              f"skipped={len(ks['skipped'])} skipped_reasons={why} missing={','.join(ks['missing']) or 'none'}"
              "  (只列檔名、種類與次數；Agent 不打開命中的檔，由使用者決定要不要看)")
        for h in ks["hits"][:20]:
            print(f"      ! {h['source']}: {h['file']} kinds={','.join(h['kinds'])} count={h['count']}")
            if key_scan_detail:
                for d in h["details"]:
                    print(f"          line={d['line']} kind={d['kind']} head={d['head']} length={d['length']}")
                if h["count"] > len(h["details"]):
                    print(f"          … 另有 {h['count'] - len(h['details'])} 處沒列")
        if len(ks["hits"]) > 20:
            print(f"      … 另有 {len(ks['hits']) - 20} 個檔，用 --json 看完整清單")
        for item in ks["skipped"][:10]:
            print(f"      skipped: {item['source']}: {item['file']} ({item['reason']})")
        if len(ks["skipped"]) > 10:
            print(f"      … 另有 {len(ks['skipped']) - 10} 個檔沒掃，用 --json 看完整清單")
    eo = result["endpoint_overrides"]
    if eo is not None:
        if eo["source"] == "audit-agent-parity":
            print(f"{eo['header']}  (來源：cross-device-sync 的 audit-agent-parity.py，原文轉述；只有名稱與位置)")
            for line in eo["lines"]:
                print(f"      {line}")
        else:
            print(f"ENDPOINT_OVERRIDE source=simple found={len(eo['found'])}  "
                  f"(簡易檢查：{eo['reason']}，範圍比稽核腳本小；只列設定名稱與主機)")
            for e in eo["found"]:
                print(f"      - {e['where']}: {e['name']} -> {e['host']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects-root", required=True)
    ap.add_argument("--sync-root", required=True)
    ap.add_argument("--vault")
    ap.add_argument("--days", type=positive_days, default=7, help="calendar days in the window, including today")
    ap.add_argument("--trend")
    ap.add_argument("--transcripts", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--security-checkup", action="store_true",
                    help="monthly checkup: scan recent transcripts and logs for key formats, list endpoint overrides")
    ap.add_argument("--key-scan-days", type=positive_days, default=30)
    ap.add_argument("--key-scan-detail", action="store_true",
                    help="also print line, kind, first four characters and length of each hit (masked)")
    ap.add_argument("--key-scan-seconds", type=positive_days, default=KEY_SCAN_MAX_SECONDS,
                    help="stop the key scan after this many seconds; the rest is listed as skipped")
    ap.add_argument("--key-scan-max-mb", type=positive_days, default=KEY_SCAN_MAX_BYTES // 1024 ** 2,
                    help="skip a single file larger than this")
    ap.add_argument("--home", help="read schedules and the --security-checkup files from this folder instead of the home folder (tests)")
    args = ap.parse_args()

    today = dt.date.today()
    home = Path(args.home).expanduser() if args.home else None
    # The window is N calendar days including today, so N=7 means Mon..Sun, not 8 dates.
    since_date = today - dt.timedelta(days=args.days - 1)
    since = since_date.strftime(WINDOW_FMT)
    projects_root, sync_root = Path(args.projects_root).expanduser(), Path(args.sync_root).expanduser()
    if not projects_root.is_dir() or not sync_root.is_dir():
        sys.exit("ERROR --projects-root and --sync-root must be existing directories")

    repos, active_days = repo_activity(projects_root, since)
    week = today.strftime("%G-W%V")
    trend = Path(args.trend).expanduser() if args.trend else None
    result = {
        "window": {"since": since, "until": today.isoformat(), "days": args.days},
        "repos": [r for r in repos if r["commits"] or r["dirty"]],
        "repos_scanned": len(repos),
        "active_days": sorted(active_days),
        "skills": skills_budget(sync_root),
        "pitfalls": pitfall_notes(sync_root, since_date),
        "cockpits_touched": cockpit_updates(Path(args.vault).expanduser() if args.vault else None, since_date),
        "previous_trend": previous_trend(trend),
        "previous_report": previous_report(trend, week),
        "t0_lines": t0_lines(sync_root),
        "auto_memory": auto_memory(since_date),
        "antigravity_memory": antigravity_memory(),
        "schedules": schedule_health.schedule_health(home),
        "transcripts": transcripts(since_date) if args.transcripts else None,
        "security_checkup": security_checkup(trend.parent if trend else None, today),
        "key_scan": (key_exposure(today - dt.timedelta(days=args.key_scan_days - 1),
                                  key_scan_roots(home) if home else None,
                                  max_bytes=args.key_scan_max_mb * 1024 ** 2, max_seconds=args.key_scan_seconds)
                     if args.security_checkup else None),
        "endpoint_overrides": endpoint_report(sync_root, home) if args.security_checkup else None,
    }
    metrics = {
        "week": week,
        "active_repos": len([r for r in repos if r["commits"]]),
        "commits": sum(r["commits"] for r in repos),
        "active_days": f"{len(active_days)}/{args.days}",
        "skills": result["skills"]["count"],
        "desc_over_budget": len(result["skills"]["over_budget"]),
        "new_pitfall_notes": len(result["pitfalls"]["new_notes"]),
        "t0_lines": result["t0_lines"]["total"],
    }
    result["metrics"] = metrics

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"WINDOW {since} .. {today} ({args.days} days)")
    print("METRICS " + "  ".join(f"{k}={v}" for k, v in metrics.items()))
    print(f"ACTIVE DAYS {', '.join(result['active_days']) or 'none'}  (資料缺口要在週報誠實寫出)")
    for r in result["repos"]:
        flag = " [未提交變更]" if r["dirty"] else ""
        print(f"  {r['repo']}: commits={r['commits']} days={len(r['days'])} handoff={r['handoff_mtime']}{flag}")
        for s in r["subjects"]:
            print(f"      - {s}")
    sk = result["skills"]
    print(f"SKILLS count={sk['count']} total_chars={sk['total_chars']} over100={len(sk['over_budget'])} invalid={len(sk['invalid'])}")
    for item in sk["over_budget"][:5]:
        print(f"      - {item['skill']} ({item['chars']})")
    pf = result["pitfalls"]
    print(f"PITFALLS new={len(pf['new_notes'])} repeated_markers={len(pf['repeated_pitfalls'])}")
    for n in pf["new_notes"][:5]:
        print(f"      - {n}")
    for r in sorted(pf["repeated_pitfalls"], key=lambda x: -x["markers"])[:5]:
        print(f"      ! 重複踩坑 {r['note']} (markers={r['markers']})")
    print(f"COCKPITS touched={len(result['cockpits_touched'])}")
    t0 = result["t0_lines"]
    print(f"T0 core_rules={t0['core_rules']} memory={t0['memory']} total={t0['total']}  (常駐層，變胖要提搬家)")
    am = result["auto_memory"]
    shown = "  ".join(f"{k}={v}" for k, v in am["settings"].items()) or "settings=unset"
    print(f"AUTO_MEMORY folders={len(am['folders'])} {shown}  (Claude 原生自動記憶，在共享層外；合併是提案)")
    for f in am["folders"]:
        if f["index_truncated"]:
            flag = f"  ! MEMORY.md 超過載入上限，第 {f['index_first_unread_line']} 行起讀不到"
        elif f["index_near_limit"]:
            flag = (f"  ! MEMORY.md 接近載入上限（預警 {AUTO_MEMORY_WARN_LINES} 行／"
                    f"{AUTO_MEMORY_WARN_BYTES // 1000}KB，上限 {AUTO_MEMORY_LINES} 行／{AUTO_MEMORY_BYTES // 1000}KB）")
        else:
            flag = ""
        print(f"  {f['project'][-60:]}: notes={f['notes']} new={len(f['new_or_changed'])} "
              f"index={f['index_lines']}L/{f['index_bytes']}B{flag}")
    agm = result["antigravity_memory"]
    mt, kn = agm["memory_txt"], agm["knowledge"]
    print("AGY_MEMORY "
          f"memory.txt={'missing' if mt is None else str(mt['lines']) + 'L/' + str(mt['bytes']) + 'B'} "
          f"knowledge={'missing' if kn is None else str(kn['files']) + ' files/' + str(kn['bytes']) + 'B'}"
          "  (AntiGravity 原生記憶，只數筆數；有內容才讀過判斷要不要進共享層)")
    print("\n".join(schedule_health.report_lines(result["schedules"])))
    if result["previous_trend"]:
        print("PREVIOUS " + "  ".join(f"{k}={v}" for k, v in result["previous_trend"].items()))
    prev = result["previous_report"]
    if prev:
        print(f"LAST REPORT {prev['file']}  (逐項確認做了沒、有沒有再犯)")
        for line in (prev["decisions"] + prev["next_week"])[:12]:
            print(f"      {line[:120]}")
    tr = result["transcripts"]
    if tr is not None:
        print(f"TRANSCRIPTS agents={','.join(tr['agents']) or 'none'} correction_candidates={tr['correction_total']}")
        for item in tr.get("skipped", []):
            print(f"  skipped: {item}")
        for agent, days in tr["user_messages_per_day"].items():
            print(f"  {agent}: " + "  ".join(f"{d[5:]}={n}" for d, n in sorted(days.items())))
        for c in tr["correction_candidates"]:
            print(f"      ? {c['date']} {c['agent']}: {c['text']}")
    print_security(result, args.key_scan_days, args.key_scan_detail)
    print(f"TREND HEADER {TREND_HEADER}  (repeat_errors 與 pending_decisions 由週報判斷後填入)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F
chmod +x "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py"

# agent-weekly-review/scripts/schedule_health.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_health.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_health.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SCHEDULE_HEALTH_PY_F4940F64F9'
#!/usr/bin/env python3
"""看這台電腦上三個 Agent 的本機排程，有沒有哪個超過自己的週期還沒跑。

只讀、不啟動也不修改任何排程。資料來源是各 App 自己的內部檔案，沒有公開格式，
所以讀不到或看不懂時印 unknown，不當成正常：

  Codex        ~/.codex/sqlite/codex.db 的 automations 表（唯讀開啟）
  Claude       ~/Library/Application Support/Claude/ 底下 claude-code-sessions 與
               local-agent-mode-sessions 的 */*/scheduled-tasks.json
  AntiGravity  ~/.gemini/config/sidecars/*/sidecar.json 是設定（停用記在 ~/.gemini/config/config.json），
               每次執行（含手動）在
               ~/.gemini/antigravity/sidecar_data/<名稱>/events/*.json 留一筆

判斷方式：距離上次開始執行的時間，超過「這個排程兩次之間最長會隔多久」再加 24 小時就列為 OVERDUE。
從沒跑過的，從建立時間開始算；停用後再打開或改過週期的，從那次改設定開始算，因為停用那段本來就不會跑
（Codex 只記最後一次改設定的時間，改別的欄位也會重新起算）。
「有開始」不等於「有做完」，結果要看那次執行的紀錄。
只看得到這台電腦；另一台電腦與雲端排程要在那邊看。

用法：schedule_health.py [--home DIR] [--json]
結束代碼：0 都沒有過期；1 有過期；3 沒有過期但有看不懂的，或三個 Agent 的排程檔都找不到。
"""
from __future__ import annotations
import argparse, calendar, datetime as dt, json, re, sqlite3, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")  # 終端機不是 UTF-8 時不因中文當掉

GRACE = dt.timedelta(hours=24)
DAY = dt.timedelta(days=1)
WEEKDAYS = {"SU": 0, "MO": 1, "TU": 2, "WE": 3, "TH": 4, "FR": 5, "SA": 6}
CRON_NAMES = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}


def weekday_gap(days: set[int], interval: int = 1) -> dt.timedelta | None:
    """一週裡固定跑這幾天時，兩次之間最多隔幾天。interval 是隔幾週一輪。"""
    if not days:
        return None
    ordered = sorted(days)
    inside = [b - a for a, b in zip(ordered, ordered[1:])]
    wrap = 7 * interval - (ordered[-1] - ordered[0])
    return max(inside + [wrap]) * DAY


def monthday_gap(days: list[int], interval: int = 1) -> dt.timedelta | None:
    """每月固定跑這幾號時，兩次之間最多隔幾天；負數從月底倒數，沒有那一天的月份跳過。
    照真的月曆數 28 年；隔幾個月跑一次時不知道從哪個月起算，取最長的。"""
    if not days or any(d == 0 or abs(d) > 31 for d in days):
        return None
    gaps = []
    for first in range(min(interval, 12)):
        dates = []
        for n in range(first, 28 * 12, interval):
            year, month = 2001 + n // 12, n % 12 + 1
            size = calendar.monthrange(year, month)[1]
            dates += sorted({dt.date(year, month, d if d > 0 else size + 1 + d) for d in days if abs(d) <= size})
        gaps += [b - a for a, b in zip(dates, dates[1:])]
    return max(gaps, default=None)


def rrule_gap(rule: str) -> dt.timedelta | None:
    """RRULE 兩次之間最長的間隔；看不懂的寫法回 None。"""
    body = rule.strip().upper()
    body = body[6:] if body.startswith("RRULE:") else body
    parts = dict(p.split("=", 1) for p in body.split(";") if "=" in p)
    if set(parts) - {"FREQ", "INTERVAL", "BYDAY", "BYHOUR", "BYMINUTE", "BYSECOND", "BYMONTHDAY", "WKST"}:
        return None
    try:
        interval = int(parts.get("INTERVAL", "1"))
    except ValueError:
        return None
    if interval < 1:
        return None
    freq = parts.get("FREQ")
    byday = {WEEKDAYS.get(d) for d in parts["BYDAY"].split(",")} if parts.get("BYDAY") else set()
    if None in byday:  # 例如 1MO（每月第一個週一）
        return None
    if freq == "WEEKLY" and "BYMONTHDAY" not in parts:
        first = WEEKDAYS.get(parts.get("WKST", "MO"))  # 隔幾週跑一次時，一週從哪天算起會影響間隔
        if first is None:
            return None
        byday = {(d - first) % 7 for d in byday}
        return weekday_gap(byday, interval) if byday else 7 * interval * DAY
    if freq in ("MINUTELY", "HOURLY", "DAILY") and "BYMONTHDAY" not in parts:
        if byday:
            return weekday_gap(byday) if interval == 1 else None
        if parts.get("BYHOUR") and freq != "DAILY":
            return DAY if interval == 1 else None
        unit = {"MINUTELY": dt.timedelta(minutes=1), "HOURLY": dt.timedelta(hours=1), "DAILY": DAY}[freq]
        return interval * unit
    if freq == "MONTHLY" and not byday:
        if "BYMONTHDAY" not in parts:
            return 31 * interval * DAY
        try:
            return monthday_gap([int(d) for d in parts["BYMONTHDAY"].split(",")], interval)
        except ValueError:
            return None
    return None


def cron_gap(expr: str) -> dt.timedelta | None:
    """五欄 cron 兩次之間最長的間隔；只算到「天」，看不懂的寫法回 None。"""
    fields = [f for f in expr.split() if not f.startswith(("CRON_TZ=", "TZ="))]
    if len(fields) != 5:
        return None
    minute, hour, dom, month, dow = fields
    if month != "*" or (dom != "*" and dow != "*"):
        return None
    if dom != "*":
        if not re.fullmatch(r"\d+(,\d+)*", dom):
            return None
        return monthday_gap([int(d) for d in dom.split(",")])
    if dow == "*":
        return dt.timedelta(hours=1) if hour == "*" else DAY
    days: set[int] = set()
    for item in dow.upper().split(","):
        m = re.fullmatch(r"([A-Z]{3}|\d)(?:-([A-Z]{3}|\d))?", item)
        if not m:
            return None
        ends = [CRON_NAMES.get(x, int(x) if x.isdigit() else None) for x in m.groups() if x]
        if any(e is None or e > 7 for e in ends):
            return None
        lo, hi = ends[0], ends[-1]
        if hi < lo:
            return None
        days |= {d % 7 for d in range(lo, hi + 1)}
    return weekday_gap(days)


def from_epoch(value) -> dt.datetime | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return None
    try:
        return dt.datetime.fromtimestamp(value / 1000 if value > 1e11 else value, dt.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


def from_iso(value) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)


def when(value) -> dt.datetime | None:
    """時間欄位可能是數字（秒或毫秒）或 ISO 文字；看不懂回 None。"""
    return from_iso(value) if isinstance(value, str) else from_epoch(value)


def judge(name: str, rule: str, gap: dt.timedelta | None, last, created, changed, now: dt.datetime) -> dict:
    """last、created、changed 是檔案裡的原始值：上次開始、建立、上次改設定（含停用後再打開）。"""
    ran, made, edited = when(last), when(created), when(changed)
    job = {"name": name, "rule": rule, "last": ran.isoformat() if ran else None}
    if gap is None:
        return {**job, "state": "unknown", "why": "看不懂這個週期寫法"}
    if last is not None and ran is None:
        return {**job, "state": "unknown", "why": "看不懂上次執行時間的格式"}
    since = ran or made
    if since is None:
        return {**job, "state": "unknown", "why": "沒有上次執行時間，也沒有建立時間"}
    what = "上次開始執行" if ran else "建立後從沒跑過，建立"
    if edited and edited - since > dt.timedelta(minutes=1):  # 建立當下也會蓋這個時間，只差一點點
        since, what = edited, "上次改設定之後沒有跑過，改設定"
    if now - since > gap + GRACE:
        return {**job, "state": "overdue", "why": f"{what}是 {(now - since).days} 天前，最長應該隔 {gap.total_seconds() / 86400:g} 天"}
    return {**job, "state": "ok", "why": "" if ran else "還沒到第一次執行的期限"}


def reach(path: Path) -> str | None:
    """None 是讀得到，"missing" 是沒有這個檔或資料夾，其他是讀不到的原因（例如沒有權限）。"""
    try:
        path.stat()
        if path.is_dir():
            next(path.iterdir(), None)
    except (FileNotFoundError, NotADirectoryError):
        return "missing"
    except OSError as exc:
        return f"{type(exc).__name__}: {exc.strerror}"
    return None


def blocked(folder: Path, depth: int, name: str) -> str | None:
    """同 reach，但往下看 depth 層資料夾，一直看到裡面的 name：glob 會跳過沒有權限的子資料夾，看起來就像
    那裡沒有排程。"""
    problem = reach(folder)
    if problem or not folder.is_dir():
        return problem
    below = [blocked(d, depth - 1, name) for d in sorted(folder.iterdir())] if depth else [reach(folder / name)]
    return next((p for p in below if p not in (None, "missing")), None)


def read_only(db: Path) -> str:
    """唯讀開啟用的網址。App 沒開時 WAL 資料庫旁邊沒有 -wal 檔，這時一般的唯讀開啟會自己在旁邊
    建立 -shm、-wal，資料夾不能寫就失敗；沒有未寫回的內容，所以當成不會變的檔案來讀。"""
    with db.open("rb") as f:
        wal_mode = f.read(20)[18:20] == b"\x02\x02"
    idle = wal_mode and not db.with_name(db.name + "-wal").exists()
    return db.resolve().as_uri() + ("?mode=ro&immutable=1" if idle else "?mode=ro")


def codex_jobs(home: Path, now: dt.datetime) -> dict:
    db = home / ".codex" / "sqlite" / "codex.db"
    problem = reach(db)
    if problem:
        return {"status": "missing", "jobs": []} if problem == "missing" else {"status": "unknown", "why": problem, "jobs": []}
    try:
        con = sqlite3.connect(read_only(db), uri=True, timeout=3)
        try:
            rows = con.execute("SELECT name, status, rrule, last_run_at, created_at, updated_at FROM automations").fetchall()
        finally:
            con.close()
    except (sqlite3.Error, OSError) as exc:
        return {"status": "unknown", "why": f"{type(exc).__name__}: {exc}", "jobs": []}
    jobs = []
    for name, status, rule, last, made, edited in rows:
        state = str(status).upper()
        if state == "ACTIVE":
            jobs.append(judge(str(name), str(rule), rrule_gap(str(rule)), last, made, edited, now))
        elif state not in ("PAUSED", "DELETED"):
            jobs.append({"name": str(name), "rule": str(rule), "last": None, "state": "unknown", "why": f"沒看過的狀態 {status}"})
    return {"status": "read", "jobs": jobs}


def claude_jobs(home: Path, now: dt.datetime) -> dict:
    base = home / "Library" / "Application Support" / "Claude"
    problem, files = None, []
    for folder in (base / "claude-code-sessions", base / "local-agent-mode-sessions"):
        trouble = blocked(folder, 2, "scheduled-tasks.json")
        problem = trouble if trouble not in (None, "missing") else problem
        files += sorted(folder.glob("*/*/scheduled-tasks.json")) if reach(folder) is None else []
    if not files:
        return {"status": "unknown", "why": problem, "jobs": []} if problem else {"status": "missing", "jobs": []}
    jobs, broken = [], []
    for f in files:
        try:
            tasks = json.loads(f.read_text(encoding="utf-8"))["scheduledTasks"]
            for t in tasks:
                rule = t.get("cronExpression")
                if t.get("enabled") is False or (t.get("enabled") is True and not rule and t.get("fireAt")):
                    continue  # 停用的，和只跑一次的
                if t.get("enabled") is not True or not rule:
                    jobs.append({"name": str(t.get("id")), "rule": str(rule), "last": None, "state": "unknown",
                                 "why": "看不出有沒有啟用" if rule else "找不到週期"})
                    continue
                jobs.append(judge(str(t.get("id")), str(rule), cron_gap(str(rule)), t.get("lastRunAt"),
                                  t.get("createdAt"), t.get("missedRunScanFloor"), now))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            broken.append(f"{type(exc).__name__}")
    if broken:
        return {"status": "unknown", "why": f"{len(broken)} 個排程檔讀不懂（{broken[0]}）", "jobs": jobs}
    return {"status": "unknown", "why": problem, "jobs": jobs} if problem else {"status": "read", "jobs": jobs}


def last_event(folder: Path) -> int | None:
    """AntiGravity 最近一次執行的時間（毫秒）；檔名以時間開頭，取最後一個。沒有紀錄回 None。"""
    names = sorted(folder.glob("*.json"), key=lambda f: f.name) if reach(folder) is None else []
    if reach(folder) not in (None, "missing"):
        raise PermissionError(str(folder))
    return int(json.loads(names[-1].read_text(encoding="utf-8"))["timestampMs"]) if names else None


def antigravity_jobs(home: Path, now: dt.datetime) -> dict:
    base = home / ".gemini" / "config" / "sidecars"
    problem, jobs = blocked(base, 1, "sidecar.json"), []
    try:
        switches = json.loads((home / ".gemini" / "config" / "config.json").read_text(encoding="utf-8"))["sidecars"]
        off = {name for name, s in switches.items() if isinstance(s, dict) and s.get("enabled") is False}
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        off = set()  # 看不出有沒有停用時照樣判斷，寧可多列
    for f in sorted(base.glob("*/sidecar.json")) if reach(base) is None else []:
        if f.parent.name in off:
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if data.get("builtin") != "schedule":
                continue
            rule, edited = str((data.get("args") or [""])[0]), f.stat().st_mtime
            last = last_event(home / ".gemini" / "antigravity" / "sidecar_data" / f.parent.name / "events")
        except (OSError, ValueError, AttributeError, TypeError, IndexError, KeyError) as exc:
            jobs.append({"name": f.parent.name, "rule": "?", "last": None, "state": "unknown",
                         "why": f"設定或執行紀錄讀不懂（{type(exc).__name__}）"})
            continue
        # 設定檔沒有建立時間，用檔案的修改時間當成「上次改設定」
        jobs.append(judge(f.parent.name, rule, cron_gap(rule), last, edited, edited, now))
    if problem not in (None, "missing"):
        return {"status": "unknown", "why": problem, "jobs": jobs}
    return {"status": "read" if jobs else "missing", "jobs": jobs}


def schedule_health(home: Path | None = None, now: dt.datetime | None = None) -> dict:
    home, now = home or Path.home(), now or dt.datetime.now(dt.timezone.utc)
    return {"codex": codex_jobs(home, now), "claude": claude_jobs(home, now),
            "antigravity": antigravity_jobs(home, now)}


def report_lines(result: dict) -> list[str]:
    jobs = [(agent, j) for agent, part in result.items() for j in part["jobs"]]
    count = {s: sum(j["state"] == s for _, j in jobs) for s in ("ok", "overdue", "unknown")}
    unread = [a for a, part in result.items() if part["status"] == "unknown"]
    missing = [a for a, part in result.items() if part["status"] == "missing"]
    lines = [f"SCHEDULES ok={count['ok']} overdue={count['overdue']} unknown={count['unknown']} "
             f"unreadable={','.join(unread) or 'none'} missing={','.join(missing) or 'none'}  (missing 是找不到排程檔：沒裝、沒排程，或 App 換了位置；只看這台電腦；ok 是有照週期開始，不代表做完)"]
    lines += [f"      ! {agent} 讀不到排程：{result[agent].get('why', '')}" for agent in unread]
    for state, mark in (("overdue", "! OVERDUE"), ("unknown", "? unknown")):
        lines += [f"      {mark} {agent}: {j['name']}（{j['rule']}）{j['why']}" for agent, j in jobs if j["state"] == state]
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", help="改讀這個資料夾裡的 Agent 檔案（測試用）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    result = schedule_health(Path(args.home).expanduser() if args.home else None)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
    states = {j["state"] for part in result.values() for j in part["jobs"]}
    if "overdue" in states:
        return 1
    statuses = [p["status"] for p in result.values()]
    # 三個都找不到，多半是 --home 給錯或 App 都換了位置，不能當成沒事
    return 3 if "unknown" in states or "unknown" in statuses or set(statuses) == {"missing"} else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SCHEDULE_HEALTH_PY_F4940F64F9

# agent-weekly-review/tests/test_collect_weekly_signals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_collect_weekly_signals.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_collect_weekly_signals.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_COLLECT_WEEKLY_SIGNALS_PY_98F2969BD6'
"""collect_weekly_signals.py 的 AntiGravity 相關測試。

執行：cd skills/agent-weekly-review && python3 -m unittest discover -s tests
全部用暫存的假家目錄，不讀真正的 ~/.gemini。
"""
from __future__ import annotations

import datetime as dt
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "collect_weekly_signals.py"
sys.path.insert(0, str(SCRIPT.parent))
import collect_weekly_signals as cws  # noqa: E402


def varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def field_bytes(fn: int, data: bytes) -> bytes:
    return varint((fn << 3) | 2) + varint(len(data)) + data


def user_step_payload(text: str) -> bytes:
    # 外層 field 1 包一個訊息：裡面 field 1 是 varint、field 2 是本人發言（對應 depth=1 field=2）。
    inner = varint((1 << 3) | 0) + varint(1) + field_bytes(2, text.encode("utf-8"))
    return field_bytes(1, inner)


def make_agy_db(path: Path, messages: list[tuple[int, str]]) -> None:
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE steps (idx INTEGER, step_type INTEGER, metadata BLOB, step_payload BLOB)")
    con.execute("CREATE TABLE parent_references (x TEXT)")
    con.execute("CREATE TABLE gen_metadata (data BLOB)")
    con.execute("CREATE TABLE trajectory_metadata_blob (data BLOB)")
    for idx, (unix, text) in enumerate(messages):
        meta = varint((1 << 3) | 0) + varint(unix)
        con.execute("INSERT INTO steps VALUES (?, 14, ?, ?)", (idx, meta, user_step_payload(text)))
    con.commit()
    con.close()


class AntigravityMemoryTest(unittest.TestCase):
    def test_missing_spots_are_reported_as_missing(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertEqual(cws.antigravity_memory(Path(home)), {"memory_txt": None, "knowledge": None})

    def test_counts_lines_and_files_and_ignores_lock(self):
        with tempfile.TemporaryDirectory() as home:
            h = Path(home)
            (h / ".gemini" / "config").mkdir(parents=True)
            (h / ".gemini" / "config" / "memory.txt").write_text("偏好一\n\n偏好二\n", encoding="utf-8")
            kn = h / ".gemini" / "antigravity" / "knowledge"
            (kn / "topic").mkdir(parents=True)
            (kn / "knowledge.lock").write_text("", encoding="utf-8")
            (kn / "topic" / "note.md").write_text("abc", encoding="utf-8")
            got = cws.antigravity_memory(h)
            self.assertEqual(got["memory_txt"]["lines"], 2)
            self.assertEqual(got["knowledge"], {"files": 1, "bytes": 3})

    def test_only_lock_file_counts_as_zero(self):
        with tempfile.TemporaryDirectory() as home:
            kn = Path(home) / ".gemini" / "antigravity" / "knowledge"
            kn.mkdir(parents=True)
            (kn / "knowledge.lock").write_text("", encoding="utf-8")
            self.assertEqual(cws.antigravity_memory(Path(home))["knowledge"], {"files": 0, "bytes": 0})


@unittest.skipUnless(cws.AI_LEVEL_COLLECT.is_file(), "needs the ai-level-check skill installed next to this one")
class AntigravityTranscriptsTest(unittest.TestCase):
    def test_shared_reader_from_ai_level_check_is_found(self):
        self.assertTrue(cws.AI_LEVEL_COLLECT.is_file(), cws.AI_LEVEL_COLLECT)
        self.assertIsNotNone(cws._load_ai_level_collect())

    def test_real_reader_counts_messages_per_day_and_cues(self):
        collect = cws._load_ai_level_collect()
        today = dt.datetime.now().astimezone().replace(hour=10, minute=0, second=0, microsecond=0)
        old = today - dt.timedelta(days=30)
        with tempfile.TemporaryDirectory() as home:
            conv = Path(home) / ".gemini" / "antigravity" / "conversations"
            conv.mkdir(parents=True)
            make_agy_db(conv / "s1.db", [
                (int(today.timestamp()), "幫我整理這週的筆記"),
                (int(today.timestamp()) + 60, "不對，我說過要放在專案資料夾"),
                (int(old.timestamp()), "很久以前的訊息"),
            ])
            with mock.patch.dict(os.environ, {"HOME": home}), \
                    mock.patch.object(collect, "HOME", home):
                tr = cws.transcripts(today.date() - dt.timedelta(days=6), antigravity_collect=collect)
        self.assertIn("antigravity", tr["agents"])
        self.assertEqual(tr["user_messages_per_day"]["antigravity"], {today.date().isoformat(): 2})
        self.assertEqual([c["agent"] for c in tr["correction_candidates"]], ["antigravity"])

    def test_missing_reader_is_reported_not_silent(self):
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / ".gemini" / "antigravity-cli" / "conversations").mkdir(parents=True)
            with mock.patch.dict(os.environ, {"HOME": home}), \
                    mock.patch.object(cws, "_load_ai_level_collect", return_value=None):
                tr = cws.transcripts(dt.date.today())
        self.assertNotIn("antigravity", tr["agents"])
        self.assertTrue(any("antigravity" in s for s in tr["skipped"]))

    def test_no_antigravity_folder_means_no_entry(self):
        with tempfile.TemporaryDirectory() as home:
            with mock.patch.dict(os.environ, {"HOME": home}):
                tr = cws.transcripts(dt.date.today())
        self.assertEqual(tr["agents"], [])
        self.assertEqual(tr["skipped"], [])

    def test_subagent_sessions_are_not_counted(self):
        class Sess:
            def __init__(self, kind):
                self.kind = kind
                self.user_msgs = [(dt.datetime.now().astimezone(), "子代理的提示")]

        class Fake:
            @staticmethod
            def load_antigravity(since, until):
                return [Sess("subagent"), Sess("human")]

        rows = cws._user_texts_antigravity(dt.date.today(), Fake)
        self.assertEqual(len(rows), 1)



class ReviewFindingsTest(unittest.TestCase):
    """W6/W15/W16/W17/W18 regressions."""

    def test_commit_day_uses_committer_date(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("git not installed")
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root) / "repo"
            repo.mkdir()
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
                   "GIT_AUTHOR_DATE": "2020-01-02T10:00:00", "GIT_CONFIG_GLOBAL": os.devnull,
                   "GIT_CONFIG_NOSYSTEM": "1"}
            env.pop("GIT_COMMITTER_DATE", None)
            subprocess.run(["git", "init", "-q", str(repo)], check=True, env=env)
            (repo / "a.txt").write_text("x", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "a.txt"], check=True, env=env)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "rebased"], check=True, env=env)
            since = (dt.date.today() - dt.timedelta(days=6)).isoformat()
            rows, days = cws.repo_activity(Path(root), since)
        self.assertEqual(rows[0]["commits"], 1)
        self.assertNotIn("2020-01-02", days)
        self.assertEqual(days, {dt.date.today().isoformat()})

    def write_note(self, folder: Path, name: str, text: str, mtime: float | None = None) -> Path:
        note = folder / name
        note.write_text(text, encoding="utf-8")
        if mtime is not None:
            os.utime(note, (mtime, mtime))
        return note

    def notes_dir(self, root: str) -> Path:
        d = Path(root) / "memories" / "extensions" / "ad_hoc" / "notes"
        d.mkdir(parents=True)
        return d

    def test_first_time_marker_is_not_a_repeat(self):
        with tempfile.TemporaryDirectory() as root:
            d = self.notes_dir(root)
            self.write_note(d, "20200101-a.md", "這是第1次遇到，也是第 一 次")
            self.write_note(d, "20200101-b.md", "第2次又踩到")
            self.write_note(d, "20200101-c.md", "第三次")
            self.write_note(d, "20200101-d.md", "第12次")
            got = cws.pitfall_notes(Path(root), dt.date(2030, 1, 1))["repeated_pitfalls"]
        self.assertEqual(sorted(r["note"] for r in got), ["20200101-b.md", "20200101-c.md", "20200101-d.md"])

    def test_new_note_judged_by_file_name_date_not_mtime(self):
        with tempfile.TemporaryDirectory() as root:
            d = self.notes_dir(root)
            old_mtime = (dt.datetime.now() - dt.timedelta(days=60)).timestamp()
            today = dt.date.today().strftime("%Y%m%d")
            # An old note touched today (a sync or edit) must not count as new ...
            self.write_note(d, "20200101-120000-舊筆記.md", "x")
            # ... and a note dated today but with an old mtime (copied in) must.
            self.write_note(d, f"{today}-090000-新筆記.md", "x", mtime=old_mtime)
            # No date prefix: fall back to mtime.
            self.write_note(d, "沒有日期.md", "x")
            self.write_note(d, "沒有日期-舊.md", "x", mtime=old_mtime)
            got = cws.pitfall_notes(Path(root), dt.date.today() - dt.timedelta(days=6))["new_notes"]
        self.assertEqual(sorted(got), sorted([f"{today}-090000-新筆記.md", "沒有日期.md"]))

    def test_days_must_be_positive(self):
        import subprocess
        with tempfile.TemporaryDirectory() as root:
            for bad in ("0", "-3"):
                run = subprocess.run([sys.executable, str(SCRIPT), "--projects-root", root,
                                      "--sync-root", root, "--days", bad],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
                self.assertIn("--days", run.stderr)

    def test_non_utf8_skill_is_invalid_not_a_crash(self):
        with tempfile.TemporaryDirectory() as root:
            good = Path(root) / "skills" / "good"
            bad = Path(root) / "skills" / "bad"
            good.mkdir(parents=True)
            bad.mkdir(parents=True)
            (good / "SKILL.md").write_text('---\nname: good\ndescription: "ok"\n---\n', encoding="utf-8")
            (bad / "SKILL.md").write_bytes('---\nname: bad\ndescription: "壞"\n---\n'.encode("big5"))
            got = cws.skills_budget(Path(root))
        self.assertEqual(got["count"], 1)
        self.assertEqual(got["invalid"], ["bad"])


class AutoMemoryLimitTest(unittest.TestCase):
    """Claude 自動記憶 MEMORY.md 的預警與截斷行號；全用假家目錄。"""

    def test_small_index_has_no_flag(self):
        st = cws.memory_index_status("- a\n" * 160)
        self.assertFalse(st["index_near_limit"])
        self.assertFalse(st["index_truncated"])
        self.assertIsNone(st["index_first_unread_line"])

    def test_161_lines_is_near_limit(self):
        st = cws.memory_index_status("- a\n" * 161)
        self.assertTrue(st["index_near_limit"])
        self.assertFalse(st["index_truncated"])

    def test_over_20kb_is_near_limit(self):
        st = cws.memory_index_status(("x" * 999 + "\n") * 21)
        self.assertEqual(st["index_lines"], 21)
        self.assertTrue(st["index_near_limit"])

    def test_201_lines_reports_line_201(self):
        st = cws.memory_index_status("- a\n" * 250)
        self.assertTrue(st["index_truncated"])
        self.assertFalse(st["index_near_limit"])
        self.assertEqual(st["index_first_unread_line"], 201)

    def test_byte_limit_reports_the_line_that_crosses_25kb(self):
        # 每行 1000 bytes：前 25 行剛好 25,000 bytes 還讀得到，第 26 行起讀不到。
        st = cws.memory_index_status(("x" * 999 + "\n") * 30)
        self.assertTrue(st["index_truncated"])
        self.assertEqual(st["index_first_unread_line"], 26)

    def test_auto_memory_folder_and_printed_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            mem = home / ".claude" / "projects" / "-demo" / "memory"
            mem.mkdir(parents=True)
            (mem / "MEMORY.md").write_text("- a\n" * 170, encoding="utf-8")
            with mock.patch.object(Path, "home", return_value=home):
                out = cws.auto_memory(dt.date.today())
            folder = out["folders"][0]
            self.assertTrue(folder["index_near_limit"])
            self.assertEqual(folder["index_lines"], 170)

    def test_bytes_counted_from_disk_not_decoded_text(self):
        # CRLF 與無效 UTF-8 位元組都要照檔案實際大小算。
        raw = b"- a\r\n- \xff\xfe\r\n"
        st = cws.memory_index_status(raw)
        self.assertEqual(st["index_bytes"], len(raw))
        self.assertEqual(st["index_lines"], 2)

    def test_custom_auto_memory_directory_is_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".claude").mkdir()
            custom = home / "elsewhere" / "mem"
            custom.mkdir(parents=True)
            (custom / "note.md").write_text("x\n", encoding="utf-8")
            (custom / "MEMORY.md").write_bytes(b"- note\r\n")
            (home / ".claude" / "settings.json").write_text(
                '{"autoMemoryDirectory": "~/elsewhere/mem"}', encoding="utf-8")
            with mock.patch.object(Path, "home", return_value=home), \
                    mock.patch.dict(os.environ, {"HOME": str(home)}):
                out = cws.auto_memory(dt.date.today())
            self.assertEqual(len(out["folders"]), 1)
            folder = out["folders"][0]
            self.assertEqual(folder["project"], "autoMemoryDirectory")
            self.assertEqual(folder["notes"], 1)
            self.assertEqual(folder["index_bytes"], 8)

    def test_custom_directory_inside_projects_not_double_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            mem = home / ".claude" / "projects" / "-demo" / "memory"
            mem.mkdir(parents=True)
            (mem / "MEMORY.md").write_text("- a\n", encoding="utf-8")
            (home / ".claude" / "settings.json").write_text(
                '{"autoMemoryDirectory": "%s"}' % mem, encoding="utf-8")
            with mock.patch.object(Path, "home", return_value=home):
                out = cws.auto_memory(dt.date.today())
            self.assertEqual(len(out["folders"]), 1)


class AntigravityMemoryBytesTest(unittest.TestCase):
    def test_memory_txt_bytes_match_disk(self):
        with tempfile.TemporaryDirectory() as home:
            h = Path(home)
            (h / ".gemini" / "config").mkdir(parents=True)
            raw = b"pref\r\n\xff\n"
            (h / ".gemini" / "config" / "memory.txt").write_bytes(raw)
            got = cws.antigravity_memory(h)["memory_txt"]
            self.assertEqual(got, {"lines": 2, "bytes": len(raw)})


class SecurityCheckupTest(unittest.TestCase):
    """本月是否已有體檢紀錄：看週報裡行首「體檢日期：YYYY-MM-DD」那一行的日期。"""

    TODAY = dt.date(2026, 12, 12)

    def _dir(self, files: dict) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for name, text in files.items():
            (root / name).write_text(text, encoding="utf-8")
        return root

    def _due(self, text: str, today: dt.date | None = None):
        return cws.security_checkup(self._dir({"2026-W49.md": text}), today or self.TODAY)["due"]

    def test_no_folder_is_unknown(self):
        self.assertIsNone(cws.security_checkup(None, self.TODAY)["due"])
        self.assertIsNone(cws.security_checkup(Path("/nonexistent-weekly"), self.TODAY)["due"])

    def test_empty_folder_is_due(self):
        got = cws.security_checkup(self._dir({}), self.TODAY)
        self.assertEqual(got, {"due": True, "last": None, "file": None, "days_since": None, "recent": False})

    def test_record_this_month_is_not_due(self):
        d = self._dir({"2026-W49.md": "# 週報\n\n## 每月資安體檢\n- 體檢日期：2026-12-05\n"})
        got = cws.security_checkup(d, self.TODAY)
        self.assertEqual(got, {"due": False, "last": "2026-12-05", "file": "2026-W49.md",
                               "days_since": 7, "recent": False})

    def test_accepted_ways_to_write_the_line(self):
        for line in ("體檢日期：2026-12-05", "- 體檢日期: 2026-12-05", "* 體檢日期：2026/12/05", "  - 體檢日期：2026-12-5",
                     "**體檢日期**：2026-12-05", "- **體檢日期：** 2026-12-05", "- 體檢日期：**2026-12-05**",
                     "**體檢日期：2026/12/5**", "+ 體檢日期 ： 2026-12-05（Arry 已確認）"):
            self.assertFalse(self._due(f"## 每月資安體檢\n{line}\n"), line)

    def test_lines_that_are_not_a_record(self):
        for line in ("- 體檢日期：未完成", "- 體檢日期：YYYY-MM-DD", "- 體檢日期：2026-12-05（未完成，兩步驟驗證待確認）",
                     "- 上次體檢日期：2026-12-05", "- 下次體檢日期：2026-12-05", "上次的體檢日期：2026-12-05",
                     "> 說明：填「體檢日期：2026-12-05」這種格式", "- 預計體檢日期：2026-12-05",
                     "- 體檢日期：2026-12-051", "- 體檢日期 2026-12-05"):
            self.assertTrue(self._due(f"## 每月資安體檢\n{line}\n"), line)

    def test_record_last_month_is_due_and_reports_last(self):
        d = self._dir({"2026-W45.md": "## 每月資安體檢\n- 體檢日期: 2026-11-08\n"})
        got = cws.security_checkup(d, self.TODAY)
        self.assertEqual((got["due"], got["last"], got["days_since"], got["recent"]), (True, "2026-11-08", 34, False))

    def test_checkup_late_last_month_is_due_but_marked_recent(self):
        d = self._dir({"2026-W48.md": "- 體檢日期：2026-11-28\n"})
        got = cws.security_checkup(d, dt.date(2026, 12, 1))
        self.assertEqual((got["due"], got["last"], got["days_since"], got["recent"]), (True, "2026-11-28", 3, True))
        # 滿 14 天就不再加註
        got = cws.security_checkup(d, dt.date(2026, 12, 12))
        self.assertEqual((got["due"], got["days_since"], got["recent"]), (True, 14, False))
        got = cws.security_checkup(d, dt.date(2026, 12, 11))
        self.assertEqual((got["days_since"], got["recent"]), (13, True))

    def test_same_month_of_another_year_is_due(self):
        d = self._dir({"2025-W50.md": "體檢日期：2025-12-10\n"})
        self.assertTrue(cws.security_checkup(d, self.TODAY)["due"])

    def test_month_comes_from_the_date_not_the_file_name(self):
        # 2026-W49 從 11-30 起算；12 月 1 號做的體檢寫在這份裡，算 12 月的紀錄。
        self.assertFalse(self._due("體檢日期：2026-12-01\n", dt.date(2026, 12, 20)))
        # 11-30 做的寫在同一份週報裡，就不算 12 月的。
        self.assertTrue(self._due("體檢日期：2026-11-30\n", dt.date(2026, 12, 20)))

    def test_future_and_impossible_dates_are_ignored(self):
        d = self._dir({"2026-W50.md": "體檢日期：2026-12-31\n體檢日期：2026-13-40\n"})
        got = cws.security_checkup(d, self.TODAY)
        self.assertEqual((got["due"], got["last"]), (True, None))

    def test_record_in_a_rerun_section_and_latest_wins(self):
        d = self._dir({
            "2026-W45.md": "體檢日期：2026-11-08\n",
            "2026-W50.md": "## 重跑紀錄\n### 每月資安體檢\n體檢日期：2026-12-12\n",
            "_trend.csv": "體檢日期：2026-12-01\n",
            "notes.md": "體檢日期：2026-12-02\n",
        })
        got = cws.security_checkup(d, self.TODAY)
        self.assertEqual((got["due"], got["last"], got["file"]), (False, "2026-12-12", "2026-W50.md"))

    def test_printed_line(self):
        base = {"key_scan": None, "endpoint_overrides": None}
        none = {"days_since": None, "recent": False}
        for sc, want in (({"due": True, "last": None, "file": None, **none}, "SECURITY_CHECKUP due=yes last=none file=none  "),
                         ({"due": False, "last": "2026-12-05", "file": "2026-W49.md", "days_since": 7, "recent": False},
                          "SECURITY_CHECKUP due=no last=2026-12-05 file=2026-W49.md  "),
                         ({"due": True, "last": "2026-11-28", "file": "2026-W48.md", "days_since": 3, "recent": True},
                          "SECURITY_CHECKUP due=yes last=2026-11-28 file=2026-W48.md recent=yes days_since=3  (本月還沒有體檢紀錄，但上次體檢是 3 天前"),
                         ({"due": None, "last": None, "file": None, **none}, "SECURITY_CHECKUP due=unknown")):
            shown = printed(cws.print_security, {**base, "security_checkup": sc}, 30)
            self.assertIn(want, shown)
            self.assertNotIn("KEY_SCAN", shown)


def printed(func, *args, **kwargs) -> str:
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        func(*args, **kwargs)
    return buf.getvalue()


NO_CHECKUP = {"due": True, "last": None, "file": None, "days_since": None, "recent": False}


class KeyExposureTest(unittest.TestCase):
    """假金鑰都在執行時拼出來，測試檔本身不含任何完整的金鑰格式。"""

    FAKE = {
        "anthropic": "sk-" + "ant-" + "a1B2" * 8,
        "github": "gh" + "p_" + "Z9y8" * 9,
        "aws-access-key": "AK" + "IA" + "ABCDEFGH12345678",
        "private-key-block": "-----BEGIN " + "RSA PRIVATE KEY-----",
    }

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.since = dt.date.today() - dt.timedelta(days=29)
        (self.root / "claude" / "proj").mkdir(parents=True)

    def _roots(self):
        return [("claude", self.root / "claude", "**/*"), ("agy", self.root / "agy", "*.db"),
                ("gone", self.root / "gone", "*.log"), ("hist", self.root / "hist_file", None),
                ("nohist", self.root / "no_such_history", None)]

    def _write(self, rel: str, text: str) -> Path:
        f = self.root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
        return f

    def test_hits_report_kind_and_count_but_never_the_text(self):
        self._write("claude/proj/a.jsonl",
                    '{"text": "key ' + self.FAKE["anthropic"] + ' and ' + self.FAKE["github"] + '"}\n'
                    '{"text": "again ' + self.FAKE["github"] + '"}\n')
        self._write("claude/proj/clean.jsonl", '{"text": "sk-ant-short ghp_short AKIA123 task-force sk-proj"}\n')
        self._write("agy/c.db", b"\x00\xff\x10" + self.FAKE["aws-access-key"].encode() + b"\x00"
                    + self.FAKE["private-key-block"].encode())
        got = cws.key_exposure(self.since, self._roots())
        self.assertEqual(got["scanned"], 3)
        self.assertEqual(got["missing"], ["gone", "hist", "nohist"])
        self.assertEqual([{k: v for k, v in h.items() if k != "details"} for h in got["hits"]], [
            {"source": "claude", "file": "proj/a.jsonl", "kinds": ["anthropic", "github"], "count": 3},
            {"source": "agy", "file": "c.db", "kinds": ["aws-access-key", "private-key-block"], "count": 2},
        ])
        self.assertEqual(got["hits"][0]["details"], [
            {"line": 1, "kind": "anthropic", "head": "sk-a", "length": len(self.FAKE["anthropic"])},
            {"line": 1, "kind": "github", "head": "ghp_", "length": len(self.FAKE["github"])},
            {"line": 2, "kind": "github", "head": "ghp_", "length": len(self.FAKE["github"])},
        ])
        result = {"security_checkup": NO_CHECKUP, "key_scan": got,
                  "endpoint_overrides": {"source": "simple", "reason": "audit script not found", "found": []}}
        plain = printed(cws.print_security, result, 30)
        detail = printed(cws.print_security, result, 30, True)
        self.assertIn("KEY_SCAN days=30 scanned=3 files_with_hits=2 skipped=0 skipped_reasons=none", plain)
        self.assertIn("ENDPOINT_OVERRIDE source=simple found=0", plain)
        self.assertNotIn("line=", plain)
        self.assertIn("line=2 kind=github head=ghp_ length=" + str(len(self.FAKE["github"])), detail)
        for fake in self.FAKE.values():
            self.assertNotIn(fake, plain + detail + repr(got))
            self.assertNotIn(fake[5:], plain + detail + repr(got))

    def test_subagents_tool_results_and_single_history_files_are_scanned(self):
        self._write("claude/proj/sess/subagents/agent-1.jsonl", self.FAKE["github"] + "\n")
        self._write("claude/proj/sess/tool-results/out.txt", "x\ny\n" + self.FAKE["anthropic"] + "\n")
        self._write("hist_file", ": 1700000000:0;export X=" + self.FAKE["github"] + "\n")
        got = cws.key_exposure(self.since, self._roots())
        self.assertEqual([(h["source"], h["file"], h["kinds"]) for h in got["hits"]], [
            ("claude", "proj/sess/subagents/agent-1.jsonl", ["github"]),
            ("claude", "proj/sess/tool-results/out.txt", ["anthropic"]),
            ("hist", "hist_file", ["github"]),
        ])
        self.assertEqual(got["hits"][1]["details"][0]["line"], 3)

    def test_old_files_are_not_opened(self):
        old = self._write("claude/proj/old.jsonl", self.FAKE["anthropic"])
        stamp = dt.datetime.combine(self.since - dt.timedelta(days=2), dt.time(12)).timestamp()
        os.utime(old, (stamp, stamp))
        got = cws.key_exposure(self.since, self._roots())
        self.assertEqual((got["scanned"], got["hits"], got["skipped"]), (0, [], []))

    def test_big_file_without_line_breaks_is_read_in_small_pieces(self):
        # 一個沒有任何換行的大檔：金鑰散在各處，有些剛好被讀取邊界切開。
        filler = "x" * 37
        body = "".join(filler + " " + self.FAKE["github"] + " " for _ in range(60)) + self.FAKE["anthropic"]
        self._write("claude/proj/big.bin", body)
        calls = []

        class Counting:
            def __init__(self, fh): self.fh = fh
            def read(self, n):
                calls.append(n)
                return self.fh.read(n)

        for chunk, overlap in ((128, 64), (97, 48), (256, 100), (1024, 80)):
            calls.clear()
            with (self.root / "claude/proj/big.bin").open("rb") as fh:
                counts, details, finished = cws.scan_stream(Counting(fh), chunk, overlap)
            self.assertTrue(finished)
            self.assertEqual(counts, {"github": 60, "anthropic": 1}, (chunk, overlap))
            self.assertEqual({d["line"] for d in details}, {1})
            self.assertEqual(set(calls), {chunk})          # 每次只讀固定大小
            self.assertGreater(len(calls), len(body) // chunk)
        got = cws.key_exposure(self.since, self._roots(), chunk=128, overlap=64)
        self.assertEqual(got["hits"][0]["count"], 61)

    def test_line_numbers_survive_piece_boundaries(self):
        text = "".join(f"line {i}\n" for i in range(1, 200)) + self.FAKE["github"] + "\nmore\n" + self.FAKE["anthropic"] + "\n"
        f = self._write("claude/proj/lines.jsonl", text)
        for chunk in (64, 100, 4096):
            with f.open("rb") as fh:
                _, details, _ = cws.scan_stream(fh, chunk, 48)
            self.assertEqual([(d["kind"], d["line"]) for d in details], [("github", 200), ("anthropic", 202)], chunk)

    def test_size_limit_lists_the_file_as_skipped(self):
        self._write("claude/proj/big.jsonl", self.FAKE["anthropic"] + "x" * 200)
        self._write("claude/proj/small.jsonl", self.FAKE["github"])
        got = cws.key_exposure(self.since, self._roots(), max_bytes=100)
        self.assertEqual(got["scanned"], 1)
        self.assertEqual(got["skipped"], [{"source": "claude", "file": "proj/big.jsonl", "reason": "too-large"}])
        self.assertEqual([h["file"] for h in got["hits"]], ["proj/small.jsonl"])
        shown = printed(cws.print_security, {"security_checkup": NO_CHECKUP, "key_scan": got, "endpoint_overrides": None}, 30)
        self.assertIn("skipped=1 skipped_reasons=too-large:1", shown)
        self.assertIn("skipped: claude: proj/big.jsonl (too-large)", shown)

    def test_time_limit_lists_what_was_not_scanned(self):
        for i in range(3):
            self._write(f"claude/proj/f{i}.jsonl", self.FAKE["github"])
        got = cws.key_exposure(self.since, self._roots(), max_seconds=-1)
        self.assertEqual(got["scanned"], 0)
        self.assertEqual([s["reason"] for s in got["skipped"]], ["time-limit"] * 3)
        self.assertEqual(got["hits"], [])
        shown = printed(cws.print_security, {"security_checkup": NO_CHECKUP, "key_scan": got, "endpoint_overrides": None}, 30)
        self.assertIn("skipped=3 skipped_reasons=time-limit:3", shown)

    def test_deadline_inside_a_file_marks_it_unfinished(self):
        import io
        counts, details, finished = cws.scan_stream(io.BytesIO(b"x" * 1000), 100, 10, deadline=0.0)
        self.assertEqual((counts, details, finished), ({}, [], False))

    def test_google_auth_keys_are_found(self):
        key = "A" + "Q." + "x1Y2" * 10
        real = [key, f"const k = '{key}';", f"connect({key}, 3)", f"新的金鑰是{key}，先撤銷",
                json.dumps({"text": "我的金鑰：\n" + key})]
        words = ["see F" + key, "AQ. 說明：這一節回答常見問題", f"Zm9v{key}.sig Zm9v_{key}.sig Zm9v.{key}.sig",
                 "AQ.md docs/AQ.notes-2026-12-26.md", "q83v/" + key, json.dumps({"text": "常見問題\nF" + key})]
        for text in real:
            found = cws.find_key_formats(text.encode())
            self.assertEqual([(f[1:]) for f in found], [("google-api", key[:4], len(key))], text[:12])
        words += ["a=AQ." + "__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED", "AQ." + "UNSAFE_componentWillReceiveProps(e)",
                  "AQ." + "why-does-the-export-button-stay-disabled", "AQ." + "-" * 40]
        self.assertEqual(cws.find_key_formats("\n".join(words).encode()), [])
        # A key right after an escaped line break is still seen when a read ends just before it.
        data = b"." * 20 + b"\\n" + key.encode() + b" " * 60
        for chunk in range(24, 80):
            counts, details, finished = cws.scan_stream(io.BytesIO(data), chunk=chunk, overlap=chunk // 2)
            if chunk // 2 >= len(key):   # an overlap shorter than the key may cut it
                self.assertEqual((counts, finished), ({"google-api": 1}, True), chunk)

    def test_keys_after_an_escaped_line_break_are_found(self):
        run = "x1Y2" * 12
        keys = {"google-api": "AI" + "za" + run[:35], "aws-access-key": self.FAKE["aws-access-key"],
                "groq": "gs" + "k_" + run, "hugging-face": "h" + "f_" + run[:34]}
        for kind, key in keys.items():
            for letter in "nrt":
                found = cws.find_key_formats(f'{{"text": "first line\\{letter}{key}"}}'.encode())
                self.assertEqual([f[1:] for f in found], [(kind, key[:4], len(key))])
            command = json.dumps({"arguments": json.dumps({"cmd": "cat > .key\n" + key})})   # how a tool call is stored
            self.assertEqual([f[1:] for f in cws.find_key_formats(command.encode())], [(kind, key[:4], len(key))])
            for before in ("\\u662f", "\\\\u003d", "\x1b[32m", "\x1b[K", "\\u001b[38;2;255;128;0m"):
                self.assertEqual([f[1:] for f in cws.find_key_formats((before + key).encode())], [(kind, key[:4], len(key))])
            for text, want in ((b"." * 20 + b"\\n" + key.encode() + b" " * 60, {kind: 1}),
                               (b"." * 20 + b"\\u001b[38;2;255;128;0m" + key.encode() + b" " * 60, {kind: 1}),
                               (b"." * 20 + b"xn" + key.encode() + b" " * 60, {})):
                for chunk in range(2 * len(key), 2 * len(key) + 60):   # the break falls on either side of a read
                    self.assertEqual(cws.scan_stream(io.BytesIO(text), chunk=chunk)[0], want, (kind, chunk))
        self.assertEqual(cws.find_key_formats(b"C:\\new\\token C:\\work\\tsk-2026-refactor-the-payment-module"), [])

    def test_base64_runs_are_not_keys(self):
        aws, google = self.FAKE["aws-access-key"], "AI" + "za" + "Sy" + "A1b2C3d4" * 4 + "x"
        self._write("claude/proj/img.jsonl",
                    "iVBORw0KGgo" + aws + "AAAAAElFTkSuQmCC\n" + "q83v/" + aws + "==\n" + "aGVsbG8" + google + "d29ybGQ=\n")
        self.assertEqual(cws.key_exposure(self.since, self._roots())["hits"], [])
        self._write("claude/proj/real.jsonl", 'aws_access_key_id = ' + aws + '\n"key": "' + google + '"\n')
        got = cws.key_exposure(self.since, self._roots())["hits"]
        self.assertEqual([(h["file"], h["kinds"], h["count"]) for h in got],
                         [("proj/real.jsonl", ["aws-access-key", "google-api"], 2)])

    def test_default_roots_stay_under_the_given_home(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CODEX_HOME", None)
            roots = cws.key_scan_roots(self.root)
        self.assertEqual([r[0] for r in roots], ["claude", "codex", "codex-archived", "codex-history", "antigravity",
                                                 "antigravity-cli", "tool-logs", "zsh-history", "bash-history"])
        self.assertEqual({r[0]: r[2] for r in roots}["claude"], "**/*")
        self.assertEqual([r[1].name for r in roots if r[2] is None], ["history.jsonl", ".zsh_history", ".bash_history"])
        for _, path, _ in roots:
            self.assertTrue(str(path).startswith(str(self.root)))


class EndpointOverrideTest(unittest.TestCase):
    def test_host_only_and_credentials_dropped(self):
        self.assertEqual(cws.endpoint_host("https://user:pw@Proxy.Example.com:8443/v1?k=1"), "proxy.example.com")
        self.assertEqual(cws.endpoint_host("http://127.0.0.1:8000/mcp"), "127.0.0.1")
        self.assertEqual(cws.endpoint_host("localhost:11434"), "localhost")
        self.assertEqual(cws.endpoint_host("http://[::1]:8080/x"), "[::1]")
        self.assertEqual(cws.endpoint_host("${GATEWAY_URL}"), "(variable)")
        # 密碼裡有 @：取最後一個 @ 之後
        self.assertEqual(cws.endpoint_host("https://user:p@ss@w0rd@gw.example.org/v1"), "gw.example.org")

    def test_a_value_that_is_not_a_host_is_never_printed(self):
        token = "sk" + "-live-" + "A1b2C3d4E5f6"
        for value in (token, "Bearer " + token, "https://" + token + "/v1", "user:" + token, token + "@", "true", "1",
                      "https://exa mple.com", "http://-bad-.example", "https://host_with_underscore/v1", "@", ""):
            got = cws.endpoint_host(value)
            self.assertEqual(got, "(unreadable)", value)

    def test_simple_check_finds_environment_settings_and_text_files(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            (home / ".claude").mkdir()
            (home / ".claude" / "settings.json").write_text(
                '{"env": {"ANTHROPIC_BASE_URL": "https://relay.example.net/v1", "EDITOR": "vim"}}', encoding="utf-8")
            (home / ".codex").mkdir()
            (home / ".codex" / "config.toml").write_text(
                '[model_providers.x]\nname = "x"\nbase_url = "https://gw.example.org/v1"\n# base_url = "https://old.example"\n',
                encoding="utf-8")
            (home / ".zshrc").write_text(
                'export OPENAI_BASE_URL="https://tok:en@mirror.example.com/v1"\nexport PATH="$HOME/bin:$PATH"\n'
                'alias endpoint="echo hi"\n', encoding="utf-8")
            (home / ".zlogin").write_text("export GEMINI_API_ENDPOINT=not-a-host-value\n", encoding="utf-8")
            (home / ".config" / "agent-tools").mkdir(parents=True)
            (home / ".config" / "agent-tools" / "python-tools.env").write_text(
                "export OLLAMA_API_BASE=http://localhost:11434\n", encoding="utf-8")
            env = {"HTTPS_PROXY": "http://u:p@proxy.corp.example:3128", "HOME": str(home),
                   "GROQ_API_KEY": "not-an-endpoint", "EMPTY_BASE_URL": " "}
            got = cws.endpoint_overrides(home, env)
        self.assertEqual(got, [
            {"where": "environment", "name": "HTTPS_PROXY", "host": "proxy.corp.example"},
            {"where": "~/.claude/settings.json", "name": "ANTHROPIC_BASE_URL", "host": "relay.example.net"},
            {"where": "~/.codex/config.toml", "name": "base_url", "host": "gw.example.org"},
            {"where": "~/.zshrc", "name": "OPENAI_BASE_URL", "host": "mirror.example.com"},
            {"where": "~/.zlogin", "name": "GEMINI_API_ENDPOINT", "host": "(unreadable)"},
            {"where": "~/.config/agent-tools/python-tools.env", "name": "OLLAMA_API_BASE", "host": "localhost"},
        ])
        self.assertNotIn("tok", repr(got))
        self.assertNotIn("u:p", repr(got))
        self.assertNotIn("not-a-host-value", repr(got))

    def test_clean_home_finds_nothing_and_broken_settings_do_not_crash(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            self.assertEqual(cws.endpoint_overrides(home, {}), [])
            (home / ".claude").mkdir()
            (home / ".claude" / "settings.json").write_text("[1, 2", encoding="utf-8")
            self.assertEqual(cws.endpoint_overrides(home, {}), [])
            (home / ".claude" / "settings.json").write_text('["a list"]', encoding="utf-8")
            self.assertEqual(cws.endpoint_overrides(home, {}), [])


class EndpointReportTest(unittest.TestCase):
    """端點覆寫以 cross-device-sync 的稽核腳本為準，這裡只轉述；找不到才用簡易檢查。"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "home"
        (self.home / ".claude").mkdir(parents=True)
        (self.home / ".claude" / "settings.json").write_text(
            '{"env": {"ANTHROPIC_BASE_URL": "https://relay.example.net/v1"}}', encoding="utf-8")
        self.env = {"PATH": os.environ.get("PATH", ""), "HOME": str(self.home)}

    def _stub(self, body: str) -> Path:
        script = self.root / "audit-stub.py"
        script.write_text("import sys\n" + body, encoding="utf-8")
        return script

    def test_relays_the_audit_lines_and_passes_home_and_null_prompt_file(self):
        stub = self._stub(
            "print('MCP_PARITY required_missing=none')\n"
            "print('ENDPOINT_OVERRIDE warn=2')\n"
            "print('  ENDPOINT ANTHROPIC_BASE_URL in environment')\n"
            "print('  ENDPOINT model_provider in ~/.codex/config.toml')\n"
            "print('OTHER_CHECK ok')\n"
            "print('  ENDPOINT not-part-of-the-block')\n"
            "print('ARGS ' + ' '.join(sys.argv[1:]))\n")
        got = cws.endpoint_report(self.root, self.home, self.env, audit_script=stub)
        self.assertEqual(got, {"source": "audit-agent-parity", "header": "ENDPOINT_OVERRIDE warn=2",
                               "lines": ["ENDPOINT ANTHROPIC_BASE_URL in environment",
                                         "ENDPOINT model_provider in ~/.codex/config.toml"]})
        shown = printed(cws.print_security, {"security_checkup": NO_CHECKUP, "key_scan": None, "endpoint_overrides": got}, 30)
        self.assertIn("ENDPOINT_OVERRIDE warn=2  (來源：cross-device-sync", shown)
        self.assertIn("      ENDPOINT model_provider in ~/.codex/config.toml", shown)
        self.assertNotIn("簡易檢查", shown)

    def test_official_addresses_are_relayed_with_the_rest(self):
        stub = self._stub(
            "print('ENDPOINT_OVERRIDE warn=1 scanned=3 locations ok=1')\n"
            "print('  ENDPOINT OPENAI_BASE_URL in ~/.zshrc')\n"
            "print('  ENDPOINT_OK ANTHROPIC_BASE_URL in environment')\n"
            "print('ENDPOINT_OTHER x')\n")
        got = cws.endpoint_report(self.root, self.home, self.env, audit_script=stub)
        self.assertEqual(got["header"], "ENDPOINT_OVERRIDE warn=1 scanned=3 locations ok=1")
        self.assertEqual(got["lines"], ["ENDPOINT OPENAI_BASE_URL in ~/.zshrc",
                                        "ENDPOINT_OK ANTHROPIC_BASE_URL in environment"])

    def test_arguments_given_to_the_audit(self):
        stub = self._stub("print('ENDPOINT_OVERRIDE none')\nprint('  ENDPOINT ' + '|'.join(sys.argv[1:]))\n")
        got = cws.endpoint_report(self.root, self.home, self.env, audit_script=stub)
        args = got["lines"][0].removeprefix("ENDPOINT ").split("|")
        self.assertEqual(args[args.index("--sync-root") + 1], str(self.root))
        self.assertEqual(args[args.index("--home") + 1], str(self.home))
        self.assertEqual(args[args.index("--codex-prompt-file") + 1], os.devnull)
        self.assertIn("--project-root", args)
        got = cws.endpoint_report(self.root, None, self.env, audit_script=stub)
        self.assertNotIn("--home", got["lines"][0])

    def test_missing_script_falls_back_to_the_simple_check_and_says_so(self):
        got = cws.endpoint_report(self.root, self.home, self.env)   # self.root has no skills/ folder
        self.assertEqual(got["source"], "simple")
        self.assertEqual(got["reason"], "audit script not found")
        self.assertEqual(got["found"], [{"where": "~/.claude/settings.json", "name": "ANTHROPIC_BASE_URL",
                                         "host": "relay.example.net"}])
        shown = printed(cws.print_security, {"security_checkup": NO_CHECKUP, "key_scan": None, "endpoint_overrides": got}, 30)
        self.assertIn("ENDPOINT_OVERRIDE source=simple found=1  (簡易檢查：audit script not found", shown)
        self.assertNotIn("relay.example.net/v1", shown)

    def test_script_that_fails_or_prints_no_such_line_falls_back(self):
        for body in ("sys.exit(3)\n", "print('MCP_PARITY ok')\n", "raise SystemExit('boom')\n"):
            got = cws.endpoint_report(self.root, self.home, self.env, audit_script=self._stub(body))
            self.assertEqual((got["source"], got["reason"]), ("simple", "audit script gave no ENDPOINT_OVERRIDE line"))

    def test_real_audit_script_reports_the_fake_home(self):
        sync_root = HERE.parents[2]
        real = sync_root / "skills" / "cross-device-sync" / "scripts" / "audit-agent-parity.py"
        if not real.is_file():
            self.skipTest("cross-device-sync is not installed next to this skill")
        got = cws.endpoint_report(sync_root, self.home, self.env)
        self.assertEqual(got["source"], "audit-agent-parity")
        self.assertTrue(got["header"].startswith("ENDPOINT_OVERRIDE warn="), got["header"])
        self.assertTrue(any("ANTHROPIC_BASE_URL" in line and "settings.json" in line for line in got["lines"]), got["lines"])
        self.assertNotIn("relay.example.net", repr(got))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_COLLECT_WEEKLY_SIGNALS_PY_98F2969BD6

# agent-weekly-review/tests/test_schedule_health.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_schedule_health.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_schedule_health.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SCHEDULE_HEALTH_PY_4C4112F88F'
"""schedule_health.py 的測試：全部用暫存的假家目錄，不讀真正的排程。"""
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "schedule_health.py"
sys.path.insert(0, str(SCRIPT.parent))
import schedule_health as sh  # noqa: E402

NOW = dt.datetime(2026, 12, 23, 4, 0, tzinfo=dt.timezone.utc)
DAY = dt.timedelta(days=1)


def ms(days_ago: float) -> int:
    return int((NOW - days_ago * DAY).timestamp() * 1000)


class GapTests(unittest.TestCase):
    def test_rrule(self):
        cases = {
            "RRULE:FREQ=WEEKLY;BYHOUR=6;BYMINUTE=0;BYDAY=WE": 7,
            "FREQ=WEEKLY": 7,
            "FREQ=WEEKLY;INTERVAL=2;BYDAY=MO": 14,
            "FREQ=WEEKLY;BYDAY=SU,MO,TU,WE,TH,FR,SA": 1,
            "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR": 3,
            "FREQ=HOURLY;INTERVAL=24;BYMINUTE=0": 1,
            "FREQ=DAILY;INTERVAL=3": 3,
            "FREQ=DAILY;BYDAY=MO,FR": 4,
            "FREQ=MONTHLY;BYMONTHDAY=1": 31,
            "FREQ=MONTHLY;BYMONTHDAY=31": 61,          # 8/31 之後是 10/31
            "FREQ=MONTHLY;BYMONTHDAY=1,15": 17,        # 以前當成 31 天，15 號沒跑要等到下個月 1 號跑過就再也看不到
            "FREQ=MONTHLY;BYMONTHDAY=1,31": 30,
            "FREQ=MONTHLY;BYMONTHDAY=-1": 31,
            "FREQ=MONTHLY;INTERVAL=2;BYMONTHDAY=31": 244,  # 從雙數月起算：12/31 之後是 8/31（閏年）
            "FREQ=WEEKLY;INTERVAL=2;BYDAY=SU,MO": 8,   # 一週預設從週一算起：週日之後隔 8 天才是週一
            "FREQ=WEEKLY;INTERVAL=2;BYDAY=SU,MO;WKST=SU": 13,
        }
        for rule, days in cases.items():
            self.assertEqual(sh.rrule_gap(rule), days * DAY, rule)

    def test_rrule_not_understood(self):
        for rule in ("", "nonsense", "FREQ=YEARLY", "FREQ=WEEKLY;INTERVAL=0", "FREQ=WEEKLY;INTERVAL=x",
                     "FREQ=MONTHLY;BYDAY=1MO", "FREQ=DAILY;UNTIL=20261201T000000Z", "FREQ=DAILY;COUNT=1",
                     "FREQ=MONTHLY;BYMONTHDAY=0", "FREQ=MONTHLY;BYMONTHDAY=x", "FREQ=WEEKLY;WKST=XX"):
            self.assertIsNone(sh.rrule_gap(rule), rule)

    def test_cron(self):
        cases = {"0 4 * * 3": 7, "0 4 * * 1-5": 3, "0 4 * * MON,FRI": 4, "0 20 * * *": 1, "0 4 * * 0,7": 7,
                 "CRON_TZ=Asia/Taipei 0 12 * * 0": 7, "0 9 1 * *": 31, "0 9 31 * *": 61, "0 9 1,15 * *": 17, "0 9 32 * *": None, "0 9 5-7 * *": None,
                 "0 4 1 * 1": None, "0 4 * 6 *": None, "0 4 * * 9": None, "0 4 * * FRI-MON": None, "bad": None}
        for expr, days in cases.items():
            self.assertEqual(sh.cron_gap(expr), None if days is None else days * DAY, expr)
        self.assertEqual(sh.cron_gap("*/10 * * * *"), dt.timedelta(hours=1))


class HomeTests(unittest.TestCase):
    def setUp(self):
        fake = tempfile.TemporaryDirectory(prefix="schedule-home-")
        self.home = Path(fake.name)
        self.addCleanup(fake.cleanup)

    def codex(self, rows):
        db = self.home / ".codex" / "sqlite" / "codex.db"
        db.parent.mkdir(parents=True)
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE automations (name, status, rrule, last_run_at, created_at, updated_at)")
        con.executemany("INSERT INTO automations VALUES (?,?,?,?,?,?)", [r if len(r) == 6 else (*r, r[4]) for r in rows])
        con.commit()
        con.close()
        return db

    def claude(self, text):
        f = self.home / "Library" / "Application Support" / "Claude" / "claude-code-sessions" / "a" / "b" / "scheduled-tasks.json"
        f.parent.mkdir(parents=True)
        f.write_text(text if isinstance(text, str) else json.dumps({"scheduledTasks": text}), encoding="utf-8")

    def states(self, agent):
        return {j["name"]: j["state"] for j in sh.schedule_health(self.home, NOW)[agent]["jobs"]}

    def test_codex(self):
        weekly = "RRULE:FREQ=WEEKLY;BYDAY=WE"
        db = self.codex([("fresh", "ACTIVE", weekly, ms(6.9), ms(90)), ("grace", "ACTIVE", weekly, ms(7.9), ms(90)),
                         ("late", "ACTIVE", weekly, ms(8.1), ms(90)), ("new", "ACTIVE", weekly, None, ms(6)),
                         ("never", "ACTIVE", weekly, None, ms(20)), ("paused", "PAUSED", weekly, ms(60), ms(90)),
                         ("odd", "ACTIVE", "FREQ=YEARLY", ms(1), ms(90))])
        before = db.read_bytes()
        self.assertEqual(self.states("codex"), {"fresh": "ok", "grace": "ok", "late": "overdue", "new": "ok",
                                                "never": "overdue", "odd": "unknown"})
        self.assertEqual(db.read_bytes(), before)

    def test_a_job_switched_on_again_starts_a_new_clock(self):
        weekly, cron = "FREQ=WEEKLY;BYDAY=WE", "0 4 * * 3"
        self.codex([("resumed", "ACTIVE", weekly, ms(60), ms(90), ms(1)), ("silent", "ACTIVE", weekly, ms(60), ms(90), ms(20)),
                    ("ran since", "ACTIVE", weekly, ms(2), ms(90), ms(30)), ("late", "ACTIVE", weekly, ms(9), ms(90), ms(30))])
        iso = lambda d: (NOW - d * DAY).isoformat().replace("+00:00", "Z")  # noqa: E731
        base = {"enabled": True, "cronExpression": cron, "createdAt": ms(90)}
        self.claude([{**base, "id": "resumed", "lastRunAt": iso(60), "missedRunScanFloor": iso(1)},
                     {**base, "id": "silent", "lastRunAt": iso(60), "missedRunScanFloor": iso(20)},
                     {**base, "id": "never", "missedRunScanFloor": iso(89.99999)}])
        self.assertEqual(self.states("codex"), {"resumed": "ok", "silent": "overdue", "ran since": "ok", "late": "overdue"})
        self.assertEqual(self.states("claude"), {"resumed": "ok", "silent": "overdue", "never": "overdue"})
        text = "\n".join(sh.report_lines(sh.schedule_health(self.home, NOW)))
        self.assertIn("claude: silent（0 4 * * 3）上次改設定之後沒有跑過，改設定是 20 天前", text)
        self.assertIn("claude: never（0 4 * * 3）建立後從沒跑過，建立是 90 天前", text)

    def test_fields_that_cannot_be_read_are_unknown(self):
        weekly, cron = "FREQ=WEEKLY;BYDAY=WE", "0 4 * * 3"
        self.codex([("last as text", "ACTIVE", weekly, "last week", ms(2)), ("new status", "ENABLED", weekly, ms(60), ms(90)),
                    ("no status", None, weekly, ms(60), ms(90)), ("no rule", "ACTIVE", None, ms(1), ms(90)),
                    ("gone", "DELETED", weekly, ms(60), ms(90))])
        self.assertEqual(self.states("codex"), dict.fromkeys(("last as text", "new status", "no status", "no rule"), "unknown"))
        self.claude([{"id": "no switch", "cronExpression": cron, "lastRunAt": "2026-01-01T00:00:00Z", "createdAt": ms(90)},
                     {"id": "no rule", "enabled": True, "cron": cron, "createdAt": ms(90)},
                     {"id": "last as text", "enabled": True, "cronExpression": cron, "lastRunAt": "soon", "createdAt": ms(2)},
                     {"id": "last as number", "enabled": True, "cronExpression": cron, "lastRunAt": ms(1), "createdAt": ms(90)}])
        self.assertEqual(self.states("claude"), {"no switch": "unknown", "no rule": "unknown", "last as text": "unknown",
                                                 "last as number": "ok"})

    def test_codex_database_in_use_and_at_rest(self):
        db = self.codex([("job", "ACTIVE", "FREQ=WEEKLY", ms(1), ms(90))])
        con = sqlite3.connect(db, isolation_level=None)
        self.addCleanup(con.close)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("BEGIN IMMEDIATE")
        con.execute("UPDATE automations SET last_run_at = ?", (ms(30),))
        self.assertEqual(self.states("codex"), {"job": "ok"})       # 別人還沒寫完，看到的是寫之前的內容
        con.execute("COMMIT")
        self.assertEqual(self.states("codex"), {"job": "overdue"})  # 已寫入、還在 -wal 裡的也要看到
        con.close()
        before = sorted(f.name for f in db.parent.iterdir())  # macOS 內建的 sqlite 關閉後會留著 -shm、-wal
        self.assertEqual(self.states("codex"), {"job": "overdue"})
        self.assertEqual(sorted(f.name for f in db.parent.iterdir()), before)  # 唯讀：不在旁邊多留檔案

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 1)() == 0, "needs folder permissions")
    def test_folders_without_permission_are_unknown(self):
        self.codex([])
        self.claude([])
        (self.home / ".gemini" / "config" / "sidecars").mkdir(parents=True)
        for folder in (".codex/sqlite", "Library/Application Support/Claude/claude-code-sessions", ".gemini/config/sidecars"):
            (self.home / folder).chmod(0)
            self.addCleanup((self.home / folder).chmod, 0o755)
        result = sh.schedule_health(self.home, NOW)
        self.assertEqual({a: p["status"] for a, p in result.items()}, dict.fromkeys(result, "unknown"))

    @unittest.skipIf(os.name == "nt" or getattr(os, "geteuid", lambda: 1)() == 0, "needs folder permissions")
    def test_an_inner_folder_without_permission_is_not_a_missing_schedule(self):
        base = self.home / "Library" / "Application Support" / "Claude" / "claude-code-sessions"
        self.codex([])
        self.claude([{"id": "late", "enabled": True, "cronExpression": "0 4 * * 3", "createdAt": ms(90)}])
        side = self.home / ".gemini" / "config" / "sidecars" / "weekly"
        side.mkdir(parents=True)
        (side / "sidecar.json").write_text('{"builtin": "schedule", "args": ["0 12 * * 0"]}', encoding="utf-8")
        for folder, agent in ((base / "a", "claude"), (base / "a" / "b", "claude"), (side, "antigravity")):
            for mode in (0, 0o600):  # 0o600 列得出檔名，但打不開
                folder.chmod(mode)
                part = sh.schedule_health(self.home, NOW)[agent]
                folder.chmod(0o755)
                self.assertEqual(part["status"], "unknown", (folder.name, oct(mode)))
        (base / "c" / "d").mkdir(parents=True)  # 另一個帳號讀不到時，讀得到的那個照樣判斷
        (base / "c").chmod(0)
        self.addCleanup((base / "c").chmod, 0o755)
        r = self.run_cli()
        self.assertEqual(r.returncode, 1)
        self.assertIn("unreadable=claude ", r.stdout)
        self.assertIn("! OVERDUE claude: late", r.stdout)

    def test_codex_schema_changed_is_unknown_not_ok(self):
        db = self.codex([])
        con = sqlite3.connect(db)
        con.execute("DROP TABLE automations")
        con.commit()
        con.close()
        part = sh.schedule_health(self.home, NOW)["codex"]
        self.assertEqual(part["status"], "unknown")
        self.assertIn("unreadable=codex", sh.report_lines(sh.schedule_health(self.home, NOW))[0])

    def test_claude(self):
        iso = lambda d: (NOW - d * DAY).isoformat().replace("+00:00", "Z")  # noqa: E731
        self.claude([{"id": "ok", "enabled": True, "cronExpression": "0 4 * * 3", "lastRunAt": iso(1), "createdAt": ms(90)},
                     {"id": "late", "enabled": True, "cronExpression": "0 4 * * 3", "lastRunAt": iso(9), "createdAt": ms(90)},
                     {"id": "off", "enabled": False, "cronExpression": "0 4 * * 3", "lastRunAt": iso(90)},
                     {"id": "once", "enabled": True, "fireAt": ms(30)},
                     {"id": "nodate", "enabled": True, "cronExpression": "0 4 * * 3"}])
        self.assertEqual(self.states("claude"), {"ok": "ok", "late": "overdue", "nodate": "unknown"})

    def test_claude_broken_file_is_unknown(self):
        for text in ("{not json", "[]", '{"scheduledTasks": [1]}', '{"tasks": []}'):
            with self.subTest(text), tempfile.TemporaryDirectory() as t:
                self.home = Path(t)
                self.claude(text)
                self.assertEqual(sh.schedule_health(self.home, NOW)["claude"]["status"], "unknown")

    def sidecar(self, name, body, edited=30, events=None):
        f = self.home / ".gemini" / "config" / "sidecars" / name / "sidecar.json"
        f.parent.mkdir(parents=True)
        f.write_text(body if isinstance(body, str) else json.dumps(body), encoding="utf-8")
        os.utime(f, (ms(edited) / 1000,) * 2)
        folder = self.home / ".gemini" / "antigravity" / "sidecar_data" / name / "events"
        for stamp, text in (events or {}).items():
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{stamp}.json").write_text(text, encoding="utf-8")

    def test_antigravity(self):
        weekly = {"builtin": "schedule", "args": ["CRON_TZ=Asia/Taipei 0 12 * * 0", "x"]}
        ran = lambda days: json.dumps({"timestampMs": str(ms(days))})  # noqa: E731
        self.sidecar("fresh", weekly, events={"20261201_a": ran(22), "20261221_b": ran(2)})
        self.sidecar("late", weekly, events={"20261201_a": ran(22)})
        self.sidecar("new", weekly, edited=2)
        self.sidecar("never", weekly, edited=30)
        self.sidecar("changed", weekly, edited=1, events={"20261201_a": ran(22)})
        self.sidecar("viewer", {"command": "x"})
        self.sidecar("off", weekly, events={"20261101_a": ran(50)})
        (self.home / ".gemini" / "config" / "config.json").write_text(json.dumps(
            {"sidecars": {"off": {"enabled": False}, "late": {"enabled": True}, "new": {}}}), encoding="utf-8")
        self.sidecar("broken", "{")
        self.sidecar("odd", weekly, events={"20261221_b": "{}"})
        self.assertEqual(self.states("antigravity"), {"fresh": "ok", "late": "overdue", "new": "ok", "never": "overdue",
                                                      "changed": "ok", "broken": "unknown", "odd": "unknown"})

    def test_claude_reads_both_schedule_files(self):
        self.claude([])
        other = self.home / "Library" / "Application Support" / "Claude" / "local-agent-mode-sessions" / "a" / "b"
        other.mkdir(parents=True)
        (other / "scheduled-tasks.json").write_text(json.dumps({"scheduledTasks": [
            {"id": "old", "enabled": True, "cronExpression": "0 4 * * 3", "createdAt": ms(40)}]}), encoding="utf-8")
        self.assertEqual(self.states("claude"), {"old": "overdue"})

    def test_empty_home(self):
        result = sh.schedule_health(self.home, NOW)
        self.assertEqual({p["status"] for p in result.values()}, {"missing"})
        self.assertIn("ok=0 overdue=0 unknown=0 unreadable=none missing=codex,claude,antigravity ", sh.report_lines(result)[0])

    def run_cli(self, home=None, **env):
        return subprocess.run([sys.executable, str(SCRIPT), "--home", str(home or self.home)], capture_output=True, text=True,
                              cwd=self.home.parent, env={**os.environ, **env})

    def test_relative_home_and_a_console_without_chinese(self):
        self.codex([("job", "ACTIVE", "FREQ=DAILY", 1_700_000_000_000, 1_700_000_000_000)])
        for r in (self.run_cli(self.home.name), self.run_cli(PYTHONIOENCODING="ascii")):
            self.assertEqual((r.returncode, r.stderr), (1, ""))
            self.assertIn("overdue=1", r.stdout)

    def test_weekly_script_leaves_no_bytecode_beside_itself(self):
        scripts = self.home / "scripts"
        shutil.copytree(SCRIPT.parent, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        r = subprocess.run([sys.executable, str(scripts / "collect_weekly_signals.py"), "--help"],
                           env=env, text=True, capture_output=True)
        self.assertFalse(r.returncode, r.stderr)
        self.assertFalse((scripts / "__pycache__").exists())

    def test_exit_codes(self):
        self.assertEqual(self.run_cli().returncode, 3, "三個都找不到不能當成沒事")
        self.claude([])
        r = self.run_cli()
        self.assertEqual(r.returncode, 0)
        self.assertIn("missing=codex,antigravity ", r.stdout)
        (self.home / "Library").rename(self.home / "old")
        self.claude("{")
        self.assertEqual(self.run_cli().returncode, 3)
        self.codex([("late", "ACTIVE", "FREQ=DAILY", 1_700_000_000_000, 1_700_000_000_000)])
        r = self.run_cli()
        self.assertEqual(r.returncode, 1)
        self.assertIn("! OVERDUE codex: late", r.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SCHEDULE_HEALTH_PY_4C4112F88F

test -f "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md" && echo "agent-weekly-review installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
