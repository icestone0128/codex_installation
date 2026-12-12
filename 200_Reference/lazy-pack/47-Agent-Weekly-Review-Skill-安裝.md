# 47-Agent Weekly Review Skill 安裝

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
  version: 0.3.6
  last-updated: 2026-12-12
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

   它輸出：活躍 repo、commit 數、有紀錄天數、skill 數與超標 description 數、新增踩坑筆記數、常駐層行數（`core-rules.md`＋`MEMORY.md`）；各 repo 的 commit 主旨與 `HANDOFF.md` 日期、重複踩坑標記、被動到的駕駛艙；上週那一列趨勢與上週週報的待拍板和三件事。`AUTO_MEMORY` 列出 Claude Code 原生自動記憶資料夾（`~/.claude/projects/*/memory/`；`~/.claude/settings.json` 有設 `autoMemoryDirectory` 時，也掃那個資料夾，標成 `autoMemoryDirectory`，只認絕對路徑或 `~/` 開頭）裡的筆記數、窗內新增或改過的檔、`MEMORY.md` 行數與大小（位元組照檔案實際大小算），以及 `autoMemoryEnabled`／`autoMemoryDirectory` 的設定值。`AGY_MEMORY` 只數 AntiGravity 原生記憶的兩個位置有沒有東西：`~/.gemini/config/memory.txt` 的非空行數，以及 `~/.gemini/antigravity/knowledge/` 底下的檔數（不算 `.lock`），不印內容。`--transcripts` 另外讀本機的 Claude Code、Codex 與 AntiGravity session 紀錄，列出每天的使用者訊息數與疑似糾正的句子；資料夾不存在就跳過。AntiGravity 的對話存在 `~/.gemini/antigravity/conversations/*.db`（桌面）與 `~/.gemini/antigravity-cli/conversations/*.db`（CLI），是 sqlite 包 protobuf，腳本直接借用 `ai-level-check` 的 `scripts/collect.py` 讀法（2026-09 本機實測：步驟類型 14 是本人發言；有父對話參照的算子代理，不計入），不另寫一份；找不到 `ai-level-check` 時會印 `skipped: antigravity`，週報照實寫「沒讀到 AntiGravity」。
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
9. **先在對話輸出週報**，不要直接寫檔。格式如下。
10. **使用者同意後才寫檔**（見〈輸出格式〉的落點）。同意保存週報**不等於**同意執行裡面的修改建議；每個提案要分開問。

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
5. **既有的機器檢查**：`MEMORY.md` 是否仍只有協作偏好與指標（看內容不看長度，照 `knowledge/memory-tiering.md`：出現任務紀錄、日期流水帳，或只有某個主題才用得到的細節，就提案移到 `memories/archive/` 或 T2 note、原處只留一行指標）、`knowledge/` 是否有檔案沒被索引、skill `description` 是否超過 100 字元、開工 checkpoint 的 `MCP_PARITY`／`CODEX_DUP`／`OVERRIDE`／`CODEX_DESKTOP` 是否都正常。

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
- 已自行處理的項目全部是 D 級。
- 使用者未同意前，沒有任何檔案被寫入或覆蓋。

## 三 Agent 執行

- **共用步驟**：上述腳本與流程完全相同，輸出契約一致。
- **Codex adapter**：`$agent-weekly-review`；沙盒需可讀專案根目錄與 `{{SYNC_ROOT}}`，寫入 Obsidian 前確認 `writable_roots` 含 vault。
- **Claude adapter**：自然語言觸發或 `/agent-weekly-review`；用 Bash 執行腳本。
- **AntiGravity adapter**：同上；若終端機 sandbox 限制讀取專案根目錄，改用該 Agent 授權的檔案存取路徑執行同一支腳本。
- **Fallback**：沒有 Python 或掃描被擋時，改用 `git log --since` 逐 repo 手動收集，並在週報註明是手動來源。
- **驗證**：腳本輸出的 `METRICS` 行與週報數字一致；寫檔後重讀確認內容與路徑。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SKILL_MD_0E95F5A366

# agent-weekly-review/scripts/collect_weekly_signals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F'
#!/usr/bin/env python3
"""Collect read-only signals for a weekly agent-collaboration review.

Counts what can be counted so the review spends its judgement on what cannot: repository
activity, handoff freshness, cockpit updates, new pitfall notes, repeated pitfalls, the
skills description budget and the size of the always-loaded rules. It never writes, moves
or deletes anything.

Usage:
  collect_weekly_signals.py --projects-root DIR --sync-root DIR [--vault DIR]
                            [--days 7] [--trend CSV] [--transcripts] [--json]

--trend        prints the previous row of an existing trend CSV, and the decisions and
               next-week items of the latest earlier report in the same folder, so the
               review can check what happened to them; it does not append.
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
import csv, argparse, datetime as dt, importlib.util, json, os, re, subprocess, sys
from pathlib import Path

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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects-root", required=True)
    ap.add_argument("--sync-root", required=True)
    ap.add_argument("--vault")
    ap.add_argument("--days", type=positive_days, default=7, help="calendar days in the window, including today")
    ap.add_argument("--trend")
    ap.add_argument("--transcripts", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    today = dt.date.today()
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
        "transcripts": transcripts(since_date) if args.transcripts else None,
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
    print(f"TREND HEADER {TREND_HEADER}  (repeat_errors 與 pending_decisions 由週報判斷後填入)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F
chmod +x "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py"

# agent-weekly-review/tests/test_collect_weekly_signals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_collect_weekly_signals.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_collect_weekly_signals.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_COLLECT_WEEKLY_SIGNALS_PY_98F2969BD6'
"""collect_weekly_signals.py 的 AntiGravity 相關測試。

執行：cd skills/agent-weekly-review && python3 -m unittest discover -s tests
全部用暫存的假家目錄，不讀真正的 ~/.gemini。
"""
import datetime as dt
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


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_COLLECT_WEEKLY_SIGNALS_PY_98F2969BD6

test -f "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md" && echo "agent-weekly-review installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
