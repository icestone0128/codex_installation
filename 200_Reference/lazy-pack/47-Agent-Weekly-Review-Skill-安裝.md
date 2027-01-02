# 47-Agent Weekly Review Skill 安裝

> 2026-12-30：新增月復盤與年度復盤（每月第一份週報之後接著做，一月再做年度；`references/monthly-yearly-review.md`）、每月資安體檢，以及選配的行事曆時數審計（`scripts/calendar_audit.py` 只讀你匯出的 `.ics` 或存好的 JSON 檔，不連任何行事曆服務）。版本以文末內嵌 `SKILL.md` 的 `metadata` 為準。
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

每月第一份週報會多出兩段：〈每月資安體檢〉與月復盤（一月再加年度復盤），由收集腳本印的 `SECURITY_CHECKUP`、`MONTHLY`、`YEARLY` 是不是 `due=yes` 決定，不用自己記日子；也可以直接說「月復盤」「年度復盤」。想知道時間花在哪，先從行事曆匯出一個 `.ics` 檔再說「算一下行事曆」，它只讀那個檔：

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/calendar_audit.py" --help
```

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

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- agent-weekly-review ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "agent-weekly-review：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "agent-weekly-review：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/agent-weekly-review"
lazypack_backup=""
lazypack_shipped='SKILL.md
assets/calendar-categories.default.json
assets/schedule-expected.json
references/calendar-audit.md
references/monthly-security-checkup.md
references/monthly-yearly-review.md
references/small-checks.md
scripts/calendar_audit.py
scripts/collect_weekly_signals.py
scripts/gate_count.py
scripts/redflag_count.py
scripts/schedule_health.py
scripts/schedule_runlog.py
scripts/secrets_location_check.py
scripts/system_backup_check.py
scripts/tool_inventory_check.py
tests/test_calendar_audit.py
tests/test_calendar_inputs.py
tests/test_collect_weekly_signals.py
tests/test_review_helpers.py
tests/test_review_layers.py
tests/test_schedule_health.py
tests/test_schedule_runlog.py
tests/test_small_checks.py
tests/test_video_revisions.py'
if [ -d "$lazypack_skill_dir" ]; then
  lazypack_real="$(cd -P "$lazypack_skill_dir" && pwd -P)"
  lazypack_links="$(printf '%s\n' "$lazypack_shipped" | while IFS= read -r lazypack_rel; do
    lazypack_walk="$lazypack_skill_dir"
    lazypack_left="$lazypack_rel"
    while [ -n "$lazypack_left" ]; do
      lazypack_walk="$lazypack_walk/${lazypack_left%%/*}"
      case "$lazypack_left" in (*/*) lazypack_left="${lazypack_left#*/}" ;; (*) lazypack_left="" ;; esac
      [ -L "$lazypack_walk" ] || continue
      lazypack_at="$lazypack_walk"
      lazypack_hops=0
      while [ -L "$lazypack_at" ] && [ "$lazypack_hops" -lt 40 ]; do
        lazypack_next="$(readlink "$lazypack_at" || true)"
        case "$lazypack_next" in (/*) lazypack_at="$lazypack_next" ;; (*) lazypack_at="$(dirname "$lazypack_at")/$lazypack_next" ;; esac
        lazypack_hops=$((lazypack_hops + 1))
      done
      lazypack_to=""
      if [ -L "$lazypack_at" ]; then
        lazypack_to=""
      elif [ -d "$lazypack_at" ]; then
        lazypack_to="$(cd -P "$lazypack_at" 2>/dev/null && pwd -P || true)"
      else
        lazypack_to="$(cd -P "$(dirname "$lazypack_at")" 2>/dev/null && printf '%s/%s' "$(pwd -P)" "$(basename "$lazypack_at")" || true)"
      fi
      case "$lazypack_to/" in
        ("$lazypack_real"/*)
          case "/${lazypack_to#"$lazypack_real"/}/" in (*/.venv/*|*/node_modules/*|*/.git/*|*/__pycache__/*|*/.pytest_cache/*) ;; (*) continue ;; esac ;;
      esac
      printf '  %s -> %s\n' "${lazypack_walk#"$lazypack_skill_dir"/}" "$(readlink "$lazypack_walk" || true)"
      break
    done
  done | LC_ALL=C sort -u)"
  if [ -n "$lazypack_links" ]; then
    printf '%s\n' "agent-weekly-review：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/agent-weekly-review.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "agent-weekly-review：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/agent-weekly-review.bak.$(date +%Y%m%d-%H%M%S)"
    while [ -e "$lazypack_backup" ] || [ -e "$lazypack_backup.incomplete" ]; do lazypack_backup="$lazypack_backup-1"; done
    if ! mkdir -p "$lazypack_backup" || ! (
      set -o pipefail
      (cd "$lazypack_skill_dir" && find . \( -name .venv -o -name node_modules -o -name .git -o -name __pycache__ -o -name .pytest_cache \) -prune -o -print0) | {
        lazypack_bad=0
        while IFS= read -r -d '' lazypack_file; do
          if [ -L "$lazypack_skill_dir/$lazypack_file" ]; then
            ln -s "$(readlink "$lazypack_skill_dir/$lazypack_file")" "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -d "$lazypack_skill_dir/$lazypack_file" ]; then
            mkdir -p "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -f "$lazypack_skill_dir/$lazypack_file" ]; then
            cat "$lazypack_skill_dir/$lazypack_file" > "$lazypack_backup/$lazypack_file" || lazypack_bad=1
            if [ -x "$lazypack_skill_dir/$lazypack_file" ]; then chmod +x "$lazypack_backup/$lazypack_file" 2>/dev/null || true; fi
          else
            printf '%s\n' "agent-weekly-review：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "agent-weekly-review：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "agent-weekly-review：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/agent-weekly-review"
# agent-weekly-review/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SKILL_MD_0E95F5A366'
---
name: agent-weekly-review
description: "觸發：跑週報、每週復盤、這週做了什麼、盤點 AI 協作。數數字、分區，最多 3 件待拍板。"
metadata:
  short-description: Weekly agent collaboration review
  version: 0.9.6
  last-updated: 2027-01-02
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
- 使用者說「月復盤」「年度復盤」（`references/monthly-yearly-review.md`），或「我的時間都花在哪」「算一下行事曆」（`references/calendar-audit.md`）。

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

   它輸出：活躍 repo、commit 數、有紀錄天數、skill 數與超標 description 數、新增踩坑筆記數、常駐層行數（`core-rules.md`＋`MEMORY.md`）；各 repo 的 commit 主旨與 `HANDOFF.md` 日期、重複踩坑標記、被動到的駕駛艙；上週那一列趨勢與上週週報的待拍板和三件事；`SECURITY_CHECKUP` 說本月有沒有體檢紀錄（`due=yes` 就照〈每月資安體檢〉做）。`AUTO_MEMORY` 列出 Claude Code 原生自動記憶資料夾（`~/.claude/projects/*/memory/`；`~/.claude/settings.json` 有設 `autoMemoryDirectory` 時，也掃那個資料夾，標成 `autoMemoryDirectory`，只認絕對路徑或 `~/` 開頭）裡的筆記數、窗內新增或改過的檔、`MEMORY.md` 行數與大小（位元組照檔案實際大小算），以及 `autoMemoryEnabled`／`autoMemoryDirectory` 的設定值。`AGY_MEMORY` 只數 AntiGravity 原生記憶的兩個位置有沒有東西：`~/.gemini/config/memory.txt` 的非空行數，以及 `~/.gemini/antigravity/knowledge/` 底下的檔數（不算 `.lock`），不印內容。`SCHEDULES` 是這台電腦上三個 Agent 的排程有沒有照週期開始（`schedule_health.py`，唯讀）。`SCHEDULE_RUNS` 是排程自己記的開始、提早停下與結束（`schedule_runlog.py`），`SECRETS_LOCATION` 是金鑰資料夾的權限、檔名與幾個常見設定檔裡長得像金鑰的值（只印檔名、行號與樣式名），帶 `--transcripts` 時多一行 `REDFLAG_WORDS`（Agent 回覆裡「應該可以」這類用詞的次數）；`MONTHLY due=yes` 或帶 `--monthly-checks` 時多一行 `SYSTEM_BACKUP`。這四行怎麼讀、排程怎麼記紀錄，見 `references/small-checks.md`。`VIDEO_REVISIONS` 是影片修改紀錄：腳本到每個專案的固定位置（專案根目錄、`100_Todo/drafts/*/`、`100_Todo/projects/*/` 與下一層、`100_Todo/archive/*/*/`）找 `REVISIONS.md`（影片技能每交一版加一列的表，格式見 `video-creation-automation/references/gotchas.md`〈修改回合〉），日期窗內有新一列的片才算，印出幾支片、平均幾版、平均每版幾條意見，數字是那支片到目前為止的累計（樣片列不算版次）；找不到任何檔就整行不印，讀不到或看不懂的檔列在 `skipped:`，不會中斷其他收集。`SNAPSHOT` 是資料層最新一份本機快照的日期，以及抽樣還原到暫存資料夾後和來源比對的結果（呼叫 `cross-device-sync/scripts/verify-data-snapshot.py`；它出錯或逾時只會讓這一行變成 `restore=unknown`，其餘照常收集）。`STALLED` 是開了頭沒做完的：`HANDOFF.md` 還列著下一步、最後一次 commit 卻已經四週以上的 repo（`--stalled-weeks` 可調；讀不到的列在 `skipped:`）。`MONTHLY` 說上個月有沒有週報還沒彙整成月復盤，一月另有 `YEARLY`（見 `references/monthly-yearly-review.md`）。`--transcripts` 另外讀本機的 Claude Code、Codex 與 AntiGravity session 紀錄，列出每天的使用者訊息數與疑似糾正的句子；資料夾不存在就跳過。AntiGravity 的對話存在 `~/.gemini/antigravity/conversations/*.db`（桌面）與 `~/.gemini/antigravity-cli/conversations/*.db`（CLI），是 sqlite 包 protobuf，腳本直接借用 `ai-level-check` 的 `scripts/collect.py` 讀法（2026-09 本機實測：步驟類型 14 是本人發言；有父對話參照的算子代理，不計入），不另寫一份；找不到 `ai-level-check` 時會印 `skipped: antigravity`，週報照實寫「沒讀到 AntiGravity」。 「有紀錄天數」只算有 commit 的日子：寫資料缺口之前先對 `TRANSCRIPTS` 與 session 的日期，只有對話、沒有提交的日子不算缺口，週報寫成「有 commit N 天，另有 M 天只有對話」。
3. **補人看得到、腳本看不到的部分**：使用者這週重複糾正了什麼、哪個流程每次都要重講。先看 `TRANSCRIPTS` 列出的疑似糾正句，回到該 session 讀前後文確認真的是糾正，再歸類；沒有 `--transcripts` 或讀不到時寫「沒有資料」。週報裡只引幾個字，不貼整段對話。
4. **誠實回報缺口**：先數「7 天裡有幾天真的留下紀錄」，缺的日子直接寫出來。**絕對不要用推測補滿沒有紀錄的日子。**
5. **找出該沉澱的東西**，每條都要附證據（哪一天、哪個檔案、哪個 commit）：
   - 同一類問題出現 2 次以上 → 先查上次的紀錄為什麼沒擋住（做法已有但入口沒指到，或範圍只在某個專案；判斷方式見 `arry-assistant`〈自我進化觸發條件〉第 2 條），再決定缺的是入口指標、專案規則、skill、全域規則、範例還是防線。全域規則進 `core-rules.md`（C 級，提案）；流程進 skill（由 `codex-skill-creator` 建立）。**缺範例**：規則與流程都在、也讀到了，做出來還是不對，多半是沒看過對的長什麼樣，補一個對的例子（必要時加一個錯的對照）到該技能的參考檔。**缺防線**：靠文字提醒擋不住的，改由腳本或 hook 擋，或在該技能的停止條件加一條「遇到這種情況先問」；會擋住流程的新檢查照 `cross-device-sync/references/shared-agent-helpers.md` 第 4 節先跑只記錄模式。
   - 同一種任務做 3 次以上且跨 2 天以上 → skill 候選，但先過 `codex-skill-creator` 的勸退檢查。
   - 踩坑筆記出現「第 N 次」標記 → 代表只記症狀沒修來源，列為待拍板。
   - 同一個步驟這週停下來等 Arry 確認 3 次以上、而且每次他都照原樣放行 → 列成候選，提案改成「只把對不上的列給他」。用 `python3 scripts/gate_count.py --days 7` 數（唯讀，只印次數、日期、類別與對話檔名）：「停下來等確認」「照原樣放行」「同一個步驟（分成固定幾類）」的定義寫在它的 `--help`，照那個數，不另外發明；標 `<= 候選` 的那一類再回到它列的對話檔看前後文，確認真的是同一個步驟，附每一次的日期。範圍定為 Claude 與 Codex 兩家（2027-01-02 定案），AntiGravity 的對話不列入：週報寫「確認關卡只數 Claude 與 Codex 兩家」，不寫成缺資料、也不列成待辦或待拍板；用提問工具選選項的另外列（`ask_tool`），不算放行。`core-rules.md` 的安全分級、對外發布與 Arry 自己定的關卡不算，不提案拿掉。
   - 可以交給排程或腳本的候選寫成〈輸出格式〉的〈自動化候選〉表，先不動手，等 Arry 挑：頻率要附日期證據；自動化程度三選一（只通知／擬稿等確認／自動跑，定義在 `cross-device-sync/references/shared-agent-helpers.md` 第 4 節〈How far to automate〉）；省多少時間沒有紀錄就寫「沒量過」；「成果送到哪」寫 Arry 本來就會打開的地方與誰會看，寫不出來就先不列成候選。每次至少另外指出一件「先不要自動化」的事並寫理由（次數太少、步驟還在變、做錯代價高，或這件事是 Arry 練判斷、校準品味的來源：交出去省了時間，卻少了看出好壞的練習），放〈不建議現在做的事〉。Arry 挑中某個候選後，註冊排程前先照同一份檔第 4 節〈Spec for a new scheduled job〉把八格填完給他看，填不出的格子先問。
6. **追上週**：讀 `LAST REPORT` 列出的上週待拍板與三件事，逐項標「完成／沒做／又發生」，三件事照它當時寫的「看什麼知道有做到」去看那個檔、那個數字，不憑印象標完成。`STALLED` 列的 repo 放在這一段後面，每個問一句要收掉還是排進下週（`HANDOFF.md` 的下一步只寫「無」「沒有」或「無（等回覆）」才算沒事；「沒有，但要追某人的回信」算一項）。上週修過的錯這週又出現，比新發現的問題優先進待拍板。沒有上週週報就寫「第一次跑，沒有可比對的上週」。
7. **資料層健檢**：見下一節。
8. **修剪**：每週至少找一次可以拿掉的東西——不再適用的規則條目、和別的 skill 重疊或很久沒用的 skill、已經修好來源的踩坑筆記。分兩種看：Arry 自己定的偏好與安全紅線一律保留；當年為了防舊模型出錯才加的補丁，換了新一代模型後常常已經不需要，列成「拿掉試跑兩週（兩次週報）、期間同類錯誤沒再出現就封存」的提案，封存是把原文移到 `memories/archive/` 並在提案裡附原位置，不直接刪。處理方式有三種，提案要寫明選哪一種：留著、拿掉試跑，或**改成有條件**：規則本身有用、但「每次都要」已經太寬時，改寫成「遇到哪種情況才用」（寫出看得見的觸發情況，例如某類檔案、某個工具、某種輸出），其餘情況不套用；同樣試跑兩週，條件外沒再出錯就定案。事實正確、授權與隱私這三類限制不放寬。換過主力模型的那一週一定要做這一項：判斷方式是 core-rules〈跨環境與腳本執行一致性規範〉寫的模型或裁定日期落在這週。每個提案都寫**怎麼改回去**（原文在哪、搬回哪個檔哪一節）；試跑期滿下結論時，把期間同類錯誤出現的每一次列出來（日期、哪個檔），一次都沒有就寫「期間 0 次，看了哪些紀錄」，不只寫「沒再發生」。換模型那一週在 Claude Code 裡另外跑一次內建的 `/doctor prompt-audit [<路徑>]`（找出為舊模型寫的指示；2026-12-30 在本機安裝的 Claude Code 程式裡確認有這個指令，沒有實跑），它列的項目只當修剪的線索，照上面三種處理方式提案，不照它的建議直接改；Codex 與 AntiGravity 沒查到對等指令，照原本的人工判斷。全部是提案（C 級），最多列 3 項，併入待拍板的名額計算。規則只增不減，常駐層會越來越胖。排程的體檢（每條標保留／放慢／改觸發方式／淘汰）每月做一次，在月復盤裡，見 `references/monthly-yearly-review.md`〈每月排程體檢〉。上面找的是「不再需要」的規則；「還在用、但可能讓成品變差」的規則每月挑一條做並排對照，見同檔〈每月挑一條規則做對照〉。
   - 當月第一份週報（日期窗含當月 1 號，或上週週報屬於上個月）多提醒一次：照 `{{SYNC_ROOT}}/knowledge/我的工具清單.md`〈維護節奏〉更新工具清單。在〈下週只做三件事〉後面加一行，不佔待拍板名額；清單由使用者決定怎麼改。
9. **每月多做的兩段**：`SECURITY_CHECKUP due=yes` 時做〈每月資安體檢〉；`MONTHLY due=yes` 時，這份週報講完後接著做月復盤（一月 `YEARLY due=yes` 再做年度復盤），照 `references/monthly-yearly-review.md`。兩個都是 `no` 就標略過。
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
   - `SCHEDULE_RUNS`：`stopped`（提早停下，附原因）、`unfinished`（有開始、沒有結束）、`missing`（該跑的那天沒有任何紀錄）每一筆都列出來；App 顯示成功不代表有做事，這一行才看得到「開工前檢查就停下」的那幾次。`SECRETS_LOCATION` 有 `!` 行就列進待確認，Agent 不打開命中的檔。細節見 `references/small-checks.md`。
   - `SNAPSHOT`：`restore=ok` 是最新快照在期限內（預設 8 天）、抽到的檔還原後和來源相符。`restore=fail` 列進待拍板並當週處理，不等下一輪：看 `reason`（`too-old` 是每週更新那輪沒做出快照，`no-complete-snapshot` 是這台從沒做成，`file-failed` 看下面的 `! FAIL` 行）。`restore=unverified` 是快照在、沒有檔案出錯，但抽到的檔全都在快照之後改過或已經不在來源，沒有一個比對到內容：不算正常也不算壞掉，寫成「這次沒驗到內容」，加大抽樣再跑一次（同一行指令加 `--sample 60`）或等下一份快照，連續兩週都這樣才列進待拍板。`restore=unknown` 是檢查本身沒跑成，同樣不能寫成正常，手動跑 `bash "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/snapshot-data-layer.sh" --sync-root "{{SYNC_ROOT}}" --verify`。排程整輪沒跑時，快照變舊只有這一行看得到。只看這台電腦。

## 每月資安體檢

每個月第一次跑週報時多做一段。「第一次」的判斷交給腳本：週報資料夾裡沒有任何一份週報記著日期落在本月的「體檢日期：YYYY-MM-DD」，`SECURITY_CHECKUP` 就是 `due=yes`；`due=no` 不提醒；`due=unknown`（沒有週報資料夾）就問 Arry 一句。`due=yes` 帶 `recent=yes` 表示上次體檢不到 14 天前，先問 Arry 要不要跳過這次。

- 加跑一次收集腳本並帶 `--security-checkup`，照 `references/monthly-security-checkup.md` 看七件事：主信箱與 GitHub 的兩步驟驗證、三個 Agent 的護欄與設定一致（`audit-agent-parity.py`、`apply-agent-guardrails.py` 的檢查模式）、金鑰資料夾權限與近 30 天有沒有金鑰出現在對話或 log、已授權的 OAuth 與 connector 還需不需要、端點覆寫，以及線上服務：`DEPLOYED` 列出看起來有部署的專案，確認清單後逐個照 `knowledge/security-review-checklist.md`〈10.1 線上服務每月體檢〉看，後台的部分由 Arry 看。
- 兩步驟驗證與帳號端的授權頁要 Arry 本人登入看，Agent 不登入、不代看、不代改；撤銷金鑰與授權也由 Arry 做。Agent 做的全部是唯讀檢查，`apply-agent-guardrails.py` 不加 `--apply`。`KEY_SCAN` 有命中時 Agent 不打開那些檔、不讀出金鑰內容，只把檔名、種類與遮罩資訊交給 Arry；端點覆寫以 `audit-agent-parity.py` 的輸出為準，週報腳本只轉述。
- 結果在週報裡獨立成〈每月資安體檢〉一段，放在〈資料層健檢〉後面，不佔待拍板名額；先在對話請 Arry 逐項確認。紀錄就寫在這份週報裡，沿用週報的寫檔規則，不另開資料夾。七項都確認才填日期，沒確認完寫 `體檢日期：未完成`，下週會再提醒。

## 輸出格式

```markdown
# 第 <ISO 週數> 週 AI 協作週報（YYYY-MM-DD ~ YYYY-MM-DD）

## 一眼看完
[三句話：現在狀態、最值得注意的一件事、下一步]

## 這週一起做了什麼
- 資料來源：[實際用到哪些；缺口寫出來]
- [3–6 條，每條附證據。屬於新增或修改自動化、規則、技能的那幾條，後面加半句「它讓什麼變了」：有紀錄才寫（某個步驟從幾次變幾次、某類錯誤這週出現幾次），沒有紀錄就寫「沒量過」]

## 上週追蹤
- [上週每一項：完成／沒做／又發生，附證據]
- 開了頭沒做完的：[`STALLED` 列的 repo，各寫最後一次 commit 與還列著幾項下一步；沒有就寫「沒有」]

## 需要你拍板（最多 3 件）
1. **[標題]** — 我看到：[證據] ／ 我建議：[具體動作] ／ 為什麼需要你：[一句話]

## 我已經自己處理掉的
- [一行一件，附影響範圍]

## 自動化候選（有才寫，先不動手）
| 事情 | 多久一次（日期證據） | 建議做法 | 自動化程度 | 成果送到哪 | 估省多少 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| | | | 只通知／擬稿等確認／自動跑 | 哪個檔、哪份報告或哪個對話；誰會看 | 沒有紀錄就寫「沒量過」 |

## 數字
| 指標 | 本週 | 上週 | 趨勢 |

影片修改：[N] 支片、平均 [X] 版、平均每版 [Y] 條意見（只有腳本印了 `VIDEO_REVISIONS` 才寫這一行；沒印就整行不寫，不寫成 0）

排程有沒有真的做事：開始 [N] 次、正常結束 [N]、提早停下 [N]（原因）、有開始沒結束 [N]、該跑沒紀錄 [N]（照 `SCHEDULE_RUNS`；沒有任何紀錄就寫「排程還沒開始記」）

紅旗詞：Agent 回覆裡出現 [total] 次（[with_flags] 則；照 `REDFLAG_WORDS`，沒帶 `--transcripts` 就寫「這次沒數」）

## 資料層健檢
- T0 常駐：[一句評語；變胖就附搬家建議]
- 按需（skills）：[抽查了哪幾個、結論]
- T3 封存：[一句評語]
- 自動記憶：[Claude 幾個專案有筆記、本週新增幾則；AntiGravity 原生記憶幾行／幾個檔；該進共享層的列成待拍板，沒有就寫「沒有外漏」]
- 安全紅線：[是否仍獨立、短]

## 每月資安體檢
[只有 `SECURITY_CHECKUP due=yes` 的那一份才有；格式見 `references/monthly-security-checkup.md`，第一行是「體檢日期：YYYY-MM-DD」或「體檢日期：未完成」]

## 下週只做三件事
1. [事]（看什麼知道有做到：[哪個檔、哪個數字或哪個畫面，哪一天看]）
2. 3. 同上

## 不建議現在做的事
- [防過度優化、防過早自動化；有〈自動化候選〉時至少一件「先不要自動化」與理由（次數太少／步驟還在變／做錯代價高／這是練判斷的來源）]
```

落點（使用者同意後）：

- 週報：`{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/週報/YYYY-Www.md`，不覆蓋同名檔；同一週重跑就在原檔追加「重跑紀錄」段落。
- 趨勢：同層 `_trend.csv`，append 一列，表頭 `week,active_repos,commits,active_days,skills,desc_over_budget,new_pitfall_notes,t0_lines,repeat_errors,pending_decisions`；最後兩欄由這次週報的判斷填入（重複錯誤的種類數、待拍板件數）。舊檔只有前七欄時，在表頭補上新欄名再 append，舊列留空。
- 資料夾不存在先問要不要建立。

選配的一頁視覺化版本：使用者要的時候，用 `report-page` 的交接頁把同一份週報做成單檔 HTML，待拍板的項目標 `球在你` 放最上面、數字做成和上週對照的區塊。第一次跑先不要做，Markdown 週報跑順再說。

選配的行事曆時數審計〈時間去哪了〉：Arry 問時間花在哪、或做月／年度復盤想一起看時才做，照 `references/calendar-audit.md`（`scripts/calendar_audit.py` 只讀匯出的 `.ics`、工具回傳後原樣存下的文字清單或 JSON 檔，不連任何行事曆服務）。先列出所有行事曆、請 Arry 指定哪幾本算自己的；沒有指定時分本統計、不加總；標題預設不印。例外日期和活動不同型（有時間的活動配只寫日期的例外，或反過來）時，腳本刻意比「那一天」並把那一次扣掉，同時印一行 `WARN`；規格字面沒有這樣規定，各函式庫做法也不一致，原因與怎麼回報寫在該檔〈怎麼讀〉。

什麼時候讀哪份 reference：

- `references/monthly-security-checkup.md`：`SECURITY_CHECKUP due=yes`。
- `references/monthly-yearly-review.md`：`MONTHLY` 或 `YEARLY` 是 `due=yes`；每月排程體檢；每月挑一條規則做對照；修剪提案試跑期滿要下結論。
- `references/calendar-audit.md`：要算行事曆各類時數。
- `references/small-checks.md`：看 `SCHEDULE_RUNS`、`REDFLAG_WORDS`、`SECRETS_LOCATION`、`SYSTEM_BACKUP`、工具盤點；新排程要接上執行紀錄。

### 報告紀律

- **最多三件待拍板**，超過就自己排序砍掉後面的。給十件事等於一件都不會做。
- **每個結論都要附證據**，沒有證據就寫「我沒有足夠資料判斷」。
- **不要恭維**，健康的地方寫真的健康的，沒有就寫沒有。
- **中文和英文字、數字之間留一個半形空白**（「修了 3 個技能」「Codex 的排程」），全形標點旁邊不留；指令、檔名、路徑、commit 訊息與引用的原文照原樣。
- **做了多少不等於變好**：commit 數、技能數、筆記數只說明做了多少，不拿來當成效。講一項改動有沒有用，要有它改變了什麼的紀錄；產出變多、後面卻要花時間收拾的，不算進步。沒有紀錄就寫「沒量過」。
- **數字不混算**（這一條是主版本，`weekly-update-check` 與 `upstream-refresh/references/auto-execute.md` 指到這裡）：
  - 問題的去向分三欄各自數：**動手修好的**（做了哪個動作、修完重跑原本失敗的檢查有過）、**沒動手自己恢復的**（複查時已經正常，沒做任何修改）、**還沒好的**。自己恢復的不算進修好的，也不寫成「已處理」。
  - 單位不同的數字不相除、不相加：「檢查了幾次」是次數，「幾個問題」是件數，兩個相除得不出修復率。要講比例時，分子分母必須是同一批東西、同一個單位，並把兩個數字都寫出來。
  - 同一個指標在不同時間量到的值各自標時間，不合成一個；講錯了就在同一份報告更正並留下原本的數字。

## 與每週知識重整的整合

`obsidian-weekly-knowledge-refresh-secondbrain` 整理的是筆記庫，本 skill 盤點的是人與 AI 的協作，兩者資料來源不同、不重疊。固定順序是**先 vault 後協作**：

1. 跑完 vault 每週知識重整，取得本週筆記與 `知識庫/log.md` 的更新結果。由「Obsidian 每週知識重整」automation 觸發時，先詢問使用者是否接續執行本 skill，確認後才開始。
2. 接著跑本 skill；vault 那一輪列出的待確認項目，一併納入本週報的「需要你拍板」，不要讓使用者在兩份報告之間自己對照。
3. 兩份都完成後，在 Obsidian 週報標明「vault 重整已同步完成」。

使用者單獨手動要求其中一個時不要自動補跑另一個，問一句就好；完整的「Obsidian 每週知識重整」automation 流程也必須先詢問，不能把 vault automation 視為已同意協作復盤。
週日提醒被接受後，只做使用者該次明確選的項目：只回「好」這類沒指名的同意時先跑 vault 重整，協作週報仍要另外問過才跑。

## 停止條件（必須問人）

- 日期窗內幾乎沒有資料 → 停下來說明，不要硬產週報。
- 任何 C 級以上的修改：改規則條目、改 skill description、刪除不是本次建立的檔案、決定某個流程要做成 skill、決定下週三件事。
- 寫入 Obsidian 既有檔案前（B 級）：先備份並取得同意。
- 週報要對外分享或寄送。

## 驗收標準

- 〈數字〉表有 `METRICS` 行 `week` 以外的七項（活躍 repo、commit、有紀錄天數、skill 數、超標 description、新增踩坑筆記、常駐層行數），都能用同一條指令重現；另有這次判斷的重複錯誤種類數與待拍板件數。
- 腳本印了 `VIDEO_REVISIONS` 時，〈數字〉有「影片修改」那一行，三個數字和腳本一致；它列的 `skipped:` 寫進資料缺口。沒印就沒有這一行。
- 資料缺口誠實寫出，沒有用推測補滿。
- 〈數字〉有「排程有沒有真的做事」一行，`SCHEDULE_RUNS` 的 `stopped`、`unfinished`、`missing` 逐筆列出；帶了 `--transcripts` 時有「紅旗詞」一行；`SECRETS_LOCATION` 的 `!` 行都列進待確認。
- 上週的待拍板與三件事都有追蹤結果；資料層健檢五件事都看過，自動記憶的每個資料夾都有結論。
- 待拍板 ≤3 件，每件都有證據與「為什麼需要你」。
- `SECURITY_CHECKUP due=yes` 的那一份有〈每月資安體檢〉，七項各有結果或「待 Arry 確認」；`due=no` 的沒有這一段。
- 三件事每件都有「看什麼知道有做到」；有〈自動化候選〉時每列都有自動化程度與成果送到哪，並有一件「先不要自動化」。〈這週一起做了什麼〉裡的自動化、規則與技能改動，每條都有「它讓什麼變了」或「沒量過」。修好的、自己恢復的、還沒好的分開數，沒有把次數和件數相除。
- `MONTHLY due=yes` 時有做月復盤或寫明 Arry 說這次不做；`STALLED` 列的 repo 都有出現在〈上週追蹤〉。
- 已自行處理的項目全部是 D 級。
- 使用者未同意前，沒有任何檔案被寫入或覆蓋。

## 三 Agent 執行

- **共用步驟**：上述腳本與流程完全相同，輸出契約一致。
- **Codex adapter**：`$agent-weekly-review`；沙盒需可讀專案根目錄與 `{{SYNC_ROOT}}`，寫入 Obsidian 前確認 `writable_roots` 含 vault。
- **Claude adapter**：自然語言觸發或 `/agent-weekly-review`；用 Bash 執行腳本。
- **AntiGravity adapter**：同上；若終端機 sandbox 限制讀取專案根目錄，改用該 Agent 授權的檔案存取路徑執行同一支腳本。
- **Fallback**：沒有 Python 或掃描被擋時，改用 `git log --since` 逐 repo 手動收集，並在週報註明是手動來源。
- **驗證**：腳本輸出的 `METRICS` 行與週報數字一致；寫檔後重讀確認內容與路徑。腳本測試：`python3 -m unittest discover -s tests`（在本 skill 資料夾內；收集腳本、排程檢查與執行紀錄、影片修改紀錄、月與年的提示、行事曆審計、紅旗詞、金鑰位置、系統備份與工具盤點都在這裡）。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SKILL_MD_0E95F5A366

# agent-weekly-review/assets/calendar-categories.default.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/assets/calendar-categories.default.json")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/assets/calendar-categories.default.json" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_ASSETS_CALENDAR_CATEGORIES_DEFAULT_JSON_104A02F94A'
{
 "about": "calendar_audit.py --default-categories 用的中性預設分類。只在沒有人可以確認分類時用，結果會標明未經本人確認；正式的分類要照本人的行事曆另外寫一份，用 --categories 帶入。由上往下比對，第一個符合的就是它。",
 "categories": [
  {"name": "教學與課程", "keywords": ["課", "班", "研習", "講座", "工作坊", "class", "lesson", "workshop", "training"]},
  {"name": "會議", "keywords": ["會議", "開會", "例會", "討論", "meeting", "sync", "standup", "1:1", "call"]},
  {"name": "健康", "keywords": ["看診", "門診", "回診", "醫", "牙", "運動", "健身", "doctor", "gym"]},
  {"name": "交通與行程", "keywords": ["高鐵", "航班", "班機", "出差", "flight", "train", "trip"]},
  {"name": "家庭與私人", "keywords": ["家", "接送", "聚餐", "生日", "晚餐", "午餐", "family", "dinner", "lunch", "birthday"]}
 ],
 "default": "其他"
}
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_ASSETS_CALENDAR_CATEGORIES_DEFAULT_JSON_104A02F94A

# agent-weekly-review/assets/schedule-expected.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/assets/schedule-expected.json")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/assets/schedule-expected.json" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_ASSETS_SCHEDULE_EXPECTED_JSON_C2FD791AB9'
{
 "about": "schedule_runlog.py summary 用的小表：哪個排程該在星期幾、幾點開始。name 要和排程呼叫 schedule_runlog.py 時用的名稱相同；weekday 用 MO TU WE TH FR SA SU；time 是這台電腦的當地時間；since 是這個排程開始記錄的日期，之前的日子不算 missing。新增、改時間或停用排程時改這一份（換機器或排程不同時，用 --expected 指到自己的表）。",
 "schedules": [
  {"name": "upstream-refresh-mathruffian", "weekday": "MO", "time": "04:00", "since": "2027-01-04", "what": "週一上游追蹤（mathruffian 群組）"},
  {"name": "upstream-refresh-course", "weekday": "WE", "time": "04:00", "since": "2027-01-06", "what": "週三上游追蹤（外部教材群組）"},
  {"name": "upstream-refresh-engineering", "weekday": "FR", "time": "04:00", "since": "2027-01-08", "what": "週五上游追蹤（Engineering Methods）"},
  {"name": "skill-selfcheck", "weekday": "SA", "time": "04:00", "since": "2027-01-02", "what": "週六技能自我檢查"},
  {"name": "weekly-update-check", "weekday": "SU", "time": "04:00", "since": "2027-01-03", "what": "週日每週更新"}
 ]
}
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_ASSETS_SCHEDULE_EXPECTED_JSON_C2FD791AB9

# agent-weekly-review/references/calendar-audit.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/references/calendar-audit.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/references/calendar-audit.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_CALENDAR_AUDIT_MD_6CF6C52721'
# 時間去哪了：行事曆時數審計

選配，Arry 開口才做（「我的時間都花在哪」「算一下行事曆」），不在每週固定流程裡。適合年度復盤或月復盤時順便看。

做的事：把一段期間的行事曆分成三到五類，算每一類幾小時、佔多少，讓 Arry 看哪一類最該砍掉或交出去。腳本只算數；哪一類該砍由 Arry 判斷。

## 資料怎麼來

`scripts/calendar_audit.py` **只讀檔案，不連任何行事曆服務**：不登入、不呼叫 API、不同步；除了 `--titles-out` 指定的那個檔，不寫任何檔。檔案有三種來源，一本行事曆一個檔：

- **Arry 自己匯出**：從行事曆的設定頁匯出 `.ics` 檔。Apple、Google、Outlook／Exchange 的匯出都讀得懂，包括 Outlook 寫的 Windows 時區名稱（`Taipei Standard Time` 這類，常見的幾十個）；認不得的時區名稱會印 `WARN unknown time zone …` 並改用 `--zone`，那份結果的日期歸屬要保守看。
- **Agent 讀出後把工具回的文字原樣存檔**：用這台已經在用的本機 Google Workspace MCP（`core-rules.md`〈Google 服務接取預設路由〉）讀那段期間的活動。它回的是一段文字清單，一筆一行：`- "標題" (Starts: 2026-12-31T16:00:00+08:00 […], Ends: …) ID: … | Link: …`，全天活動只有日期。**把整段原樣存成 `.txt` 交給腳本，不要手動改寫成 JSON**（上百筆手抄容易抄錯）。有一行長得像活動卻讀不懂，或開頭寫的筆數和讀到的不一樣，腳本會以 2 結束、不印表，不會交出一張少算的表。
- **自己整理的 JSON**：只有上面兩種都不行時才用，形狀見下面。

不為這件事新增 connector 或擴權；MCP 讀不到就請 Arry 匯出。

## 先問：哪幾本算自己的

一個帳號通常有好幾本行事曆（自己的、家人的、共用的、節日）。2027-01-01 實測：7 本共 119 小時裡，本人的只有約 16 小時，其餘是家人的行程。全部加在一起回答「我的時間去哪了」會誤導，所以：

1. **列出所有行事曆**：用 MCP 的行事曆清單，或把每本各存一個檔後跑 `calendar_audit.py <檔…> --list-calendars`（只印名稱與筆數，不印標題）。檔案本身沒有行事曆名稱時寫成 `名稱=檔案`。
2. **請 Arry 指定哪幾本算自己的**，用 `--mine <名稱>`（可以重複）。他說「以後都這樣」時，存成私有設定 `~/.config/agent-tools/calendar-audit.json`：`{"mine": ["名稱一", "名稱二"]}`（本機檔，不進專案、雲端硬碟或 repo；寫這個檔前先問他）。設定裡的名稱在這次的輸入裡一本都對不上時，腳本當成沒有設定並印 `WARN`。
3. **沒有指定、又不只一本時，腳本分本統計、不印合計**：每本一張表，開頭一行 `NOTE 這份資料有 N 本行事曆，沒有指定哪幾本是自己的…`。交結果時照樣分本講，不自己把幾本加起來。沒有人可以問（排程、無人在場）就停在這裡，結果寫明「還沒指定哪幾本算自己的」。
4. 指定之後，上面的表只算自己的那幾本（`MINE calendars=…`）；最後的 `BY_CALENDAR` 永遠每本一行（時數、不重疊時數、場次、全天天數），`mine=no` 的沒有算進表裡。

行事曆內容是私人資料：匯出檔與整理出的 JSON 放系統暫存資料夾，算完用 `trash` 移掉，不放進專案、雲端硬碟或任何 repo；週報與復盤只寫各類時數，不貼活動標題。

JSON 可以是活動的清單，或有 `items`／`events` 的物件。每筆活動用下面任一種寫法：

```json
[
  {"title": "寫稿", "start": "2026-03-02T09:00:00+08:00", "end": "2026-03-02T11:00:00+08:00", "calendar": "工作"},
  {"title": "教師研習", "start": "2026-03-16", "end": "2026-03-18"},
  {"summary": "讀書會", "start": {"dateTime": "2026-03-03T20:00:00+08:00", "timeZone": "Asia/Taipei"},
   "end": {"dateTime": "2026-03-03T21:00:00+08:00"}, "recurrence": ["RRULE:FREQ=WEEKLY;COUNT=4"]}
]
```

- 只有日期、沒有時間的是全天活動；結束日不含當天。
- 讀出來的已經是「每一次」（一場一筆）時直接列，不要再附重複規則，否則會算兩次。附了 `recurrence` 或 `rrule` 的那一筆，腳本會自己展開。
- 已取消的不算（JSON 的 `status` 是 `cancelled`，`.ics` 的 `STATUS:CANCELLED`）。本人婉拒的只有 JSON 帶 `attendees` 時看得出來並略過；`.ics` 分不出來，會照算，在結果裡講一聲。
- 這個 JSON 形狀是腳本定的。MCP 回的文字清單不用轉成它，直接存檔餵給腳本（2027-01-01 用真的 MCP 回傳格式寫的假資料測過；真實資料那次是手動轉的）。

## 怎麼跑

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/calendar_audit.py" "<檔一>" "<檔二>" \
  --start 2026-01-01 --end 2026-12-31 --mine "<自己的那本>" --titles 30 --titles-out "<暫存資料夾>/titles.txt"
```

1. **定期間**：預設是到今天為止的 365 天；行事曆沒有那麼久就用最近三個月，並在結果寫明期間。
2. **先看標題、再定分類**：第一次不給分類規則，加 `--titles 30 --titles-out <本機暫存檔>`：時數最多的標題寫進那個檔（權限 600），**不印在輸出裡，所以不會進到對話**。請 Arry 自己打開那個檔看，或由他口頭說有哪幾類；不加 `--titles-out` 時標題會直接印出來，等於把私人標題貼進對話，只有 Arry 明說可以才這樣做。預設（不加 `--titles`）不印任何標題。`WARN` 行也不帶標題：有問題的活動寫成 `[cal=行事曆 start=開始時間 id=活動代號前 8 碼]`，可以直接貼進回報；要知道是哪一個活動，加 `--titles-out <本機暫存檔>`（不必同時加 `--titles`），檔尾會列出每個代號對應的標題。`--json` 的輸出同樣沒有標題。照 Arry 說的提三到五類與各類的關鍵字，**給 Arry 確認或修改後**才存成規則檔：

   ```json
   {"categories": [{"name": "教學", "keywords": ["課", "研習"]},
                   {"name": "會議", "keywords": ["會", "meeting"], "calendars": ["公司"]}],
    "default": "其他"}
   ```

   由上往下比對，第一個符合的類別就是它；關鍵字比的是標題（不分大小寫），`calendars` 比的是行事曆名稱。規則檔寫錯時腳本以 2 結束，訊息會說是哪裡錯（不是 JSON、最外層不是物件、沒有 `categories`、第幾類沒有 `name`、`keywords` 不是清單）並附正確的形狀。鍵名寫錯（把 `keywords` 寫成別的）是合法的 JSON，腳本照樣跑，但會印 `WARN`：哪一類有讀不懂的鍵、哪一類既沒有 `keywords` 也沒有 `calendars`（什麼都不會歸進去）；看到就先改規則檔再看表。

   **沒有人可以確認分類時**（排程、無人在場）：加 `--default-categories`，用技能附的中性預設分類（`assets/calendar-categories.default.json`：教學與課程、會議、健康、交通與行程、家庭與私人、其他）。表上會多一行 `NOTE 用的是技能附的中性預設分類…未經本人確認`，交結果時把這句一起講，數字只當初稿；不自己另編一套分類。
3. **帶規則再跑一次**：加 `--categories <規則檔>`，拿掉 `--titles`。「其他」佔太多（例如超過兩成）就回到第 2 步補規則。
4. **交結果**：各類時數、佔比、次數的表，加上下面〈怎麼讀〉要一起講的幾行。要長條圖時用 `report-page` 做成一頁，不另外畫。

## 怎麼讀

- **重複的活動已經展開成每一次**（每週、每月第幾個星期幾、隔週、有結束日或次數的、單次改期或取消的都算得出來）。`WARN repeat rule not expanded` 列的是腳本不會展開的規則，那個活動只算了一次，時數會偏低，要在結果裡講出來，或請 Arry 說它實際多久一次。
- **例外日期和活動不同型時，比的是「那一天」**：有時間的重複活動配上只寫日期的例外日期（`EXDATE;VALUE=DATE:20260227`），或全天的重複活動配上有時間的例外日期，腳本都把那一天的那一次扣掉；同一天用 `RDATE` 加進來的場次也一起扣。這是為了算時數刻意選的讀法，不是規格的規定：RFC 5545 允許例外日期寫成日期或時間，沒有要求和活動的開始時間同型，照字面一個日期不等於任何開始時間，也就什麼都不扣。函式庫的做法也不一致：libical 與 ical.js 只比日期、會扣；python-dateutil 把日期讀成當天 00:00 再比，不扣。主流行事曆匯出有時間的活動時通常寫完整時間，所以這種寫法多半來自手寫或其他工具的檔，寫的人意思是「那天不算」。每次這樣扣，結果會多一行 `WARN EXDATE of another kind …`，寫明扣了幾次；交結果時把這行一起講，Arry 說那天其實有上就加回去。日期是哪一天，看活動自己的時區；活動用 UTC 寫的，看 `--zone` 那個時區的日期。
- **日光節約時間**：用 `DTEND` 寫的活動照實際經過的時間算；用 `DURATION` 寫幾小時幾分的也是（跨秋季撥回那一晚的 `PT2H` 是 2 小時）。開始時間落在春季被跳過的那一小時（例如當晚的 02:30 到 03:30）時，兩端換算後是同一刻，腳本照它寫的長度算，並印一行 `WARN an event starts in the hour the clocks skip …`，不會把它當成沒有長度丟掉。
- **全天活動只列天數**（`ALL_DAY`），不算進時數；Arry 說某類全天活動每天算幾小時，才加 `--all-day-hours`。加了之後 `TOTAL` 會寫成 `hours=48.0 (timed=3.0 all_day=45.0) distinct_hours=3.0`：`distinct_hours` 只看有時間的活動、不含全天，要和 `timed` 比，不要和 `hours` 比（拿 45 對 3 會誤以為有大量重疊）。
- **改期寫法和系列不同型時，比的是「那一天」**：Exchange 會把全天重複活動改期的那一次寫成有時間（`RECURRENCE-ID;TZID=…:20260226T000000`）。照字面它對不到任何一次，原本那天和改到的那天會各算一次；腳本把它讀成「那一天」，只算改期後的那一次，並印 `WARN RECURRENCE-ID of another kind …`。有時間的系列配上只寫日期的改期也一樣。
- **時區名稱**：IANA 名稱與常見的 Windows 名稱都認得；舊版 Outlook 的顯示名稱（`(UTC-05:00) Eastern Time (US & Canada)`）認得常見的，其餘用它寫的那個位移（沒有日光節約，會印 `WARN`）；完全認不得的印 `WARN unknown time zone …` 後用 `--zone`。有這兩種 `WARN` 時，整段期間的總時數不受影響，但活動可能落在前後一天，週或月的邊界要保守看。 用 UTC 位移寫、沒有時區名稱的重複活動（整本用 UTC 寫的公開行事曆很常見）合成一行 `WARN N repeating events in the window carry a UTC offset…`，只算視窗裡真的有出現的系列、列前三個代號；要全部的代號加 `--verbose`。
- **單次 24 小時以上的活動另外列**（`LONG`），不算進時數；確定要算才加 `--include-long`。
- **重疊的活動各算一次**：`TOTAL hours` 會比實際經過的時間多，`distinct_hours` 是重疊只算一次的時數。兩個數字差很多，代表行事曆上有很多同時段的東西，佔比要保守看。
- **行事曆不等於實際**：算出來的是「排了多久」，不是「做了多久」；沒排進行事曆的事不在裡面。結論寫成「行事曆上排給某類的時間」，不寫成「花了多少時間」。
- `unreadable`、`no_duration`、`skipped_*` 不是 0 時照實寫出來。
- 標示為有空（不佔用時間）的提醒類活動預設照算，不想算加 `--skip-free`。

結束碼：0 有印出表；1 檔案裡沒有任何讀得懂的活動；2 參數錯、檔案打不開、三種格式都不是、文字清單只讀懂一部分、`--mine` 指到不存在的行事曆，或分類規則檔不能用。完整選項看 `--help`。

## 三 Agent 執行

- 共用步驟：同一支腳本、同一種文字清單／JSON 形狀與規則檔格式，輸出相同；「哪幾本算自己的」讀同一個私有設定檔。
- Codex、Claude、AntiGravity adapter：各自用已設定的本機 Google Workspace MCP 先列行事曆、再一本一本讀活動，把回傳的文字原樣存成檔，或都改用 Arry 匯出的 `.ics`；之後在終端機跑同一行指令。
- Fallback：沒有 Python 時不估算，請 Arry 在自己的終端機跑，或改天再做。
- 驗證：表上各類時數加起來等於 `TOTAL hours`；抽一個重複活動，用它的規則手算期間內的次數，和 `--titles` 列的次數相符。測試：`python3 -m unittest tests.test_calendar_audit tests.test_calendar_inputs`（在本技能資料夾內；後者最後一組拿 Apple、Google、Outlook 的公開 `.ics` 共 21 個視窗和獨立展開的數字比，那些檔不附在技能裡，這台電腦沒有就自動跳過）；例外日期不同型的那幾條測試前面有一段說明，寫明它們固定的是這裡刻意的選擇，不是規格的解讀。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_CALENDAR_AUDIT_MD_6CF6C52721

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

先多跑一次收集腳本，加上 `--security-checkup`（唯讀；會讀近 30 天的本機對話紀錄、工具 log 與 shell 歷史，檔案多時要幾分鐘；超過時間上限會停下來並列出沒掃的檔；另外印 `DEPLOYED`，列出看起來有部署的專案，給第 7 項用）：

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" \
  --projects-root "{{DRIVE}}/agentic_projects" \
  --sync-root "{{SYNC_ROOT}}" \
  --trend "{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/週報/_trend.csv" \
  --security-checkup
```

接著逐項看下面七件事。前六項是這台電腦與帳號的安全，第 7 項是已經上線的服務。「誰做」寫 Arry 的，Agent 只列出要看的地方，不登入、不代看、不代改。

| # | 看什麼 | 誰做 | 怎麼看 | 正常的樣子 |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 主信箱的兩步驟驗證 | Arry | 本人登入帳號的安全性頁面 | 第二步是驗證器 App、通行密鑰或實體金鑰，不是只有簡訊；備用碼有另外存好；登入裝置清單裡沒有不認得的 |
| 2 | GitHub 的兩步驟驗證 | Arry | 本人登入後看密碼與驗證設定 | 兩步驟驗證是開的；復原碼有另外存好；沒有不認得的 SSH 金鑰與登入階段 |
| 3 | 三個 Agent 的護欄與設定一致 | Agent | 下面兩支腳本的檢查模式 | 兩支都以 0 結束；有任何一行不正常就原文列出 |
| 4 | 金鑰資料夾權限、近 30 天有沒有金鑰外流到對話或 log | Agent 查、Arry 處理 | 權限指令與 `KEY_SCAN` | 資料夾 `drwx------`、檔案 `-rw-------`；`files_with_hits=0` |
| 5 | 已授權的 OAuth 與 connector 還需不需要 | Agent 列本機的、Arry 看帳號端的 | 見下方 | 每一個都說得出現在還在用來做什麼 |
| 6 | 端點覆寫 | Agent | `ENDPOINT_OVERRIDE` | `ENDPOINT_OVERRIDE none`，或列出的每一項都是 Arry 自己設的；`ENDPOINT_OK` 是官方位址，不用問 |
| 7 | 線上服務：每個有上線的專案 | Agent 查得到的由 Agent 查、後台由 Arry 看 | `DEPLOYED` 清單，逐個照 `knowledge/security-review-checklist.md`〈10.1 線上服務每月體檢〉 | 每個在線上的專案，那一節的前五項都有結果；已經不用的服務有列出來等 Arry 決定關不關 |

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
- 每週的收集腳本另有一行 `SECRETS_LOCATION`（`scripts/secrets_location_check.py`）：同樣看這個資料夾的權限與檔名，外加幾個常見設定檔裡有沒有把金鑰直接寫進去，只印檔名、行號與樣式名。體檢時把它的 `!` 行一起列出來；怎麼讀見 `references/small-checks.md`。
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

### 第 7 項：線上服務

前六項都過了，放在網路上的東西還是可能出事：相依套件有新漏洞、扣款沒上限、舊服務沒人管。檢查項目的主版本是 `{{SYNC_ROOT}}/knowledge/security-review-checklist.md`〈10.1 線上服務每月體檢〉，這裡只寫每月怎麼帶出來，不另列一份。

1. **先定清單**。`DEPLOYED` 列的是線索：專案資料夾（根目錄到往下兩層）有部署設定檔，或專案 `AGENTS.md` 的部署欄不是「未使用」。有設定檔不代表現在還在線上，沒列到也不代表沒有（例如只在平台後台手動上傳的頁面）。把清單和 `{{SYNC_ROOT}}/knowledge/REPOS.md` 對一次，再問 Arry 一句「還有沒有不在這張表上的線上服務」，確認後才往下。`skipped:` 列的專案照實寫「沒讀到」。
2. **逐個專案看那一節的前五項**。Agent 做得到的：照那一節上方的體檢步驟查官方公告與實際在跑的版本、用那一節寫的指令查相依套件警示有沒有開。Arry 本人到後台看的：扣款上限、哪把 key 放在哪個平台的清單、不用的專案與服務要不要關。那一節後面幾項（信箱的兩步驟驗證、key 的權限、掛掉時的通知、資料庫備份與還原）同一輪順便看，有資料庫的專案一定要看最後一項。
3. **只查不改**。更新套件、重新部署、開啟警示、關掉服務都是外部狀態的變更，列成提案，Arry 同意才做；Agent 不登入後台，也不要求把 key 貼進對話。
4. **結果照那一節的四類寫**：已更新並驗證、檔案已改但還沒部署、仍在跑舊版、需要本人或主機商處理；查不到的寫「待查」，不寫成「全部安全」。清單是空的就寫「這台找不到有部署的專案，已問過 Arry」。

收集腳本這一段出錯時只會把那個專案列進 `skipped:`，其餘照常；整段不能跑時，改成直接讀 `REPOS.md` 與各專案 `AGENTS.md` 的部署欄手動列清單，週報註明是手動來源。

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
- 線上服務：[確認過的上線專案清單；每個專案前五項的結果，分四類；沒讀到的專案與待查的項目]
- 待處理：[需要 Arry 動手的事；沒有就寫「沒有」]
```

- 先在對話裡把清單列出來請 Arry 逐項確認，再照週報既有的寫檔規則（Arry 同意後才寫、不覆蓋同名檔、同週重跑寫進「重跑紀錄」）一起存。不另開資料夾，也不另存一份體檢檔。
- 七項都有結果（第 1、2、5 項，以及第 7 項裡要到後台看的部分，要有 Arry 的回報）才把日期填進「體檢日期」。還有項目沒確認就寫 `體檢日期：未完成`：這樣不算紀錄，下週的週報會再提醒一次。
- 需要 Arry 動手、而且有風險的事（真的外流的金鑰、不認得的端點或授權、線上服務仍在跑有已知漏洞的版本或沒有扣款上限）同時列進〈需要你拍板〉，照最多三件的規則排序；其餘留在這一段的「待處理」。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_MONTHLY_SECURITY_CHECKUP_MD_81B169DE53

# agent-weekly-review/references/monthly-yearly-review.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/references/monthly-yearly-review.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/references/monthly-yearly-review.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_MONTHLY_YEARLY_REVIEW_MD_793A06F302'
# 月復盤與年度復盤

復盤有三層，上面一層只讀下面一層已經寫好的檔，不回頭重掃原始紀錄：

| 層 | 多久一次 | 讀什麼 | 回答什麼 | 檔名（都在週報資料夾） |
| :-- | :-- | :-- | :-- | :-- |
| 週報 | 每週 | 收集腳本的輸出、對話紀錄 | 這週做了什麼、哪裡卡、下週三件事 | `YYYY-Www.md` |
| 月復盤 | 每月第一份週報之後 | 上個月的每一份週報 | 哪些改變真的留下來、哪些退回去、下個月的重點 | `YYYY-MM_月復盤.md` |
| 年度復盤 | 一月 | 去年的月復盤 | 明年保留什麼、停止什麼、自動化什麼 | `YYYY_年度復盤.md` |

週報只看得到七天。一條規則加了之後有沒有用、一個習慣改了之後有沒有撐住，要隔幾週才看得出來，所以另外有月和年這兩層。

## 什麼時候做

看收集腳本的 `MONTHLY` 那一行（要帶 `--trend` 才判斷得出來）：

- `due=yes`：上個月有週報、資料夾裡還沒有那個月的月復盤。這份週報講完之後接著做月復盤；`reports:` 列的就是要讀的檔。
- `due=no` 有兩種意思，看 `reason`：已經寫過，或沒有東西可寫。
- `due=no reason=done`：已經寫過，不再提醒。
- `due=no reason=no-weekly-reports`：上個月一份週報都沒有，沒有東西可以彙整。週報裡寫一句「上個月沒有週報，月復盤略過」，不拿 commit 紀錄硬湊一份。
- `due=unknown`：沒有週報資料夾，問 Arry 一句。
- 一份週報算哪個月，看那一週的星期日落在哪個月（週報通常是星期日寫的），不看檔名的年份與週數。
- 一月另外有 `YEARLY`：`due=yes` 就在月復盤之後做年度復盤。
- 更早漏掉的月份不自動追補；Arry 要補哪個月，就指定那個月的週報來讀。

- Arry 直接說「月復盤」、而當週的週報還沒跑時：先跑一次收集腳本（帶 `--trend`）拿 `MONTHLY` 那幾行就好，不必先寫完當週週報；月復盤只讀已經寫好的週報檔。

月復盤與年度復盤照週報的規矩：先在對話輸出，Arry 同意才寫檔；同名檔不覆蓋，重跑就在原檔後面加「重跑紀錄」段落；不佔當週待拍板的三個名額，但月復盤自己列的「下個月重點」也最多三件。

## 月復盤怎麼做

1. **把當月每一份週報讀過**：〈上週追蹤〉〈需要你拍板〉〈下週只做三件事〉〈我已經自己處理掉的〉〈不建議現在做的事〉。缺哪幾週看 `MONTHLY` 底下的 `missing_weeks:`，照實列出來，不用自己算（從資料夾裡最早那一份週報的那一週算起：月中才開始寫週報的，更早的幾週不算缺，那一行會寫從哪一週開始）。
   - **月底最後一週提的事，結果不在當月的週報裡**：它寫在下個月第一份週報的〈上週追蹤〉。那一份的檔名在 `followup:`，也要讀（只讀〈上週追蹤〉那一段，用來對最後一週提的那幾件）。`followup: none` 是那一份還沒寫：最後一週提的幾件列進「還沒追蹤」，不算完成也不算沒做，下個月的月復盤不再回頭補。
2. **數結果**：當月提過的三件事與待拍板各幾件，每一件只落在一欄：完成、沒做、又發生、進行中、還沒追蹤（五欄互斥，加起來等於「提出」）。寫件數，數字的寫法照 `SKILL.md`〈報告紀律〉的數字規則。
3. **同一件事只算一次**。一個專案或一項修改跨了好幾週，在月復盤算一件，歸到實際做完的那個月；還沒做完就列在「進行中」，不算進這個月的完成。排進行事曆、開了排程、排程有觸發，都只代表「有安排」，要看到成品或驗收紀錄才算做完。
4. **分出留下來的與退回去的**。當月加的規則、技能、排程、習慣逐項看：
   - 留下來：之後幾週的週報裡還在用，同類錯誤沒再出現。
   - 退回去：加了之後沒人用、又被繞過，或同類錯誤照樣出現。
   - 每一項把**支持與不支持的紀錄都列出來**（哪一週、哪個檔、哪個 commit）。只列對自己有利的那幾次不算判斷；期間完全沒有相關紀錄就寫「期間 0 次，看了哪幾份週報」，不寫成「有效」。
5. **收試跑的結論**。`SKILL.md` 第 8 步提的「拿掉試跑」「改成有條件」滿兩次週報的（算的是實際寫出來的週報份數，不是日曆上的兩週；中間缺週就往後順延，不到兩份寫「延長」），在這裡寫結論：定案、延長，或照提案裡寫的方法改回去。同樣要列期間每一次同類錯誤（日期、哪個檔）。
6. **排程體檢**：見〈每月排程體檢〉。
7. **挑一條規則做對照**：每月最多一條，見〈每月挑一條規則做對照〉。這個月沒有合適的就寫「本月沒有挑」與原因。
7a. **兩項本機檢查**：系統備份與工具盤點，見〈每月兩項本機檢查〉。都是唯讀、只提醒。
8. **下個月的重點**：最多三件，每件寫「看什麼知道有做到」，寫法與週報的三件事相同。
9. **五題自我檢視（選做）**：前面八步數的是事情有沒有做完，這五題問的是 Arry 自己怎麼看。月復盤講完後問一句「要不要順便回答五題」，他說要才問；
   一題一題問、答案照他的話記，不替他回答、不評分。沒有人可以問（排程、無人在場）或他說不用，就整段不寫。年度復盤也可以用同一組。
   - 時間花在哪：這個月 AI 替我省下的時間，後來用在什麼事上？是我最看重的那幾件嗎？
   - 交出去的邊界：哪件事交給 AI 之後我還是每次重看一遍？哪件事我還在手做、其實可以交出去？
   - 流程有沒有變好：這個月改過做法的流程，改完是比較省事，還是只是多了幾步？
   - 自己會了什麼：這個月有什麼是我自己學會的，不是 AI 替我做掉的？
   - 交到誰手上：這個月做的東西，有哪一樣真的被別人用到或交出去了？

輸出格式：

```markdown
# YYYY 年 M 月復盤

- 讀了哪些週報：[檔名；缺哪幾週]

## 這個月的結果
| 類別 | 提出 | 完成 | 沒做 | 又發生 | 進行中 | 還沒追蹤 |
| :-- | --: | --: | --: | --: | --: | --: |
| 每週三件事 | | | | | | |
| 待拍板 | | | | | | |

## 留下來的改變
- [改變]：支持的紀錄 … ／ 不支持的紀錄 …

## 判斷不了的
- [改變]：期間 0 次相關紀錄，看了哪幾份週報（沒有紀錄不算留下來，也不算退回去）

## 退回去的
- [改變]：原因、證據、要不要再試

## 試跑結論
- [提案]：定案／延長／改回去；期間同類錯誤 N 次（日期、檔案）

## 排程體檢
| 排程 | 哪個 Agent | 上個月的狀況 | 建議 | 理由 |

## 本機檢查
- 系統備份：[`SYSTEM_BACKUP` 的 state；最近一次是哪一天、幾天前；none／stale／unknown 寫明要 Arry 做什麼]
- 工具盤點：裝了沒記 [N] 個、記了沒裝 [N] 個（只列 Arry 可能想記或想清的幾個，其餘寫「其餘是系統或字型」）

## 規則對照
- 挑了哪一條（檔案與行）、為什麼挑它；材料是什麼；兩版各自的三個數字（或「沒量過」）；誰看的、選了哪一版；結論（留著／改成有條件／拿掉）與怎麼改回去；下個月要不要換一個案例再驗。沒挑就寫「本月沒有挑：[原因]」

## 下個月的重點（最多三件）
1. [事]（看什麼知道有做到：…）

## 五題自我檢視（Arry 有回答才寫這一節）
- 時間花在哪／交出去的邊界／流程有沒有變好／自己會了什麼／交到誰手上：[他的原話]
```

## 每月排程體檢

排程會慢慢變多，每一條都在吃用量，也都可能已經沒人看它的報告。每月把三個 Agent 的排程列出來看一次，每一條標四選一。

清單與「上個月的狀況」從這三處拿（都是唯讀）：

```bash
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_health.py" --list        # 每個排程一行：名稱、週期、狀態、上次開始
python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_runlog.py" summary --days 31   # 有接執行紀錄的排程：開始、正常結束、提早停下、沒結束、該跑沒紀錄
git -C "{{SETUP_REPO}}" log --since="<上個月 1 號>" --until="<這個月 1 號>" --oneline | grep -c "<排程名或它的 commit 用語>"
```

- 不加 `--list` 時，全部正常只會印一行 `SCHEDULES ok=N`，沒有逐條清單（要機器讀就用 `--json`）。
- 「上個月的狀況」能寫的只有查得到的：有執行紀錄的寫那五個數字；沒有的只寫得出「上次開始是哪一天」，其餘寫「沒有資料」。`SCHEDULE_RUNS folder=missing` 是這台還沒有任何排程記過，整欄寫「還沒開始記」。
- 「有沒有人看」的找法：它的報告或 commit 有沒有被後面的東西引用。查三處：上面那行 `git log`（排程自己 commit 的不算，要看後續 commit 有沒有接著改它列的問題）、專案 `HANDOFF.md` 與 `100_Todo/backlog.md` 有沒有它留下又被處理掉的項目、當月週報有沒有提到它。三處都沒有就寫「沒有資料」，不猜，也不因此就標淘汰：建議欄寫「保留（沒有資料可判斷）」，連續兩個月都這樣才提放慢或淘汰。

四選一：

| 建議 | 什麼時候選 |
| :-- | :-- |
| 保留 | 上個月的報告有被讀、有帶出決定或修正 |
| 放慢 | 大多數時候沒有變化，改成較長的週期也不會漏掉事情 |
| 改觸發方式 | 該由事件帶動而不是固定時間（選哪一種見 `cross-device-sync/references/shared-agent-helpers.md` 第 4 節的觸發方式表），或前面該先擋一道不叫模型的檢查 |
| 淘汰 | 連續幾輪的報告沒人看、它管的東西已經不存在，或另一條排程已經涵蓋 |

- 這一段**只體檢**：不改排程設定、不停用、不刪除、不對外發送、不花錢。每一條的建議都是提案（C 級），Arry 點頭後才由擁有那條排程的 Agent 去改。
- 判斷「有沒有人看」用得到的證據：排程寫的報告有沒有被後續的對話或 commit 引用、它列的待辦有沒有被處理。沒有證據就寫「沒有資料」，不猜。
- 另一台電腦的排程要在那台跑 `schedule_health.py` 才看得到，這裡照實寫只看了哪一台。

## 每月兩項本機檢查

月復盤第 7a 步。兩支都是唯讀，結束代碼一律 0；結果寫進月復盤的〈本機檢查〉，不佔「下個月的重點」名額，除非 Arry 要處理。

- **系統備份**：`MONTHLY due=yes` 時收集腳本會自己印 `SYSTEM_BACKUP`（平常要看就加 `--monthly-checks`，或直接跑 `scripts/system_backup_check.py`）。它只跑 `tmutil destinationinfo` 與 `tmutil latestbackup`。
  - `state=none`：印「沒有設定系統備份」。金鑰資料夾與三個 Agent 的本機設定沒有副本；接外接碟、開系統備份要 Arry 本人做，Agent 只提醒。
  - `state=stale`：最近一次超過 14 天（`--max-age-days` 可調），提醒把備份碟接上。
  - `state=unknown`：有目的地但查不到時間（常見是跑這支的 App 沒有完整磁碟取用權限，或備份碟沒接上）。不能寫成正常，請 Arry 到系統設定的時光機頁看一眼。
  - `state=ok`：寫出最近一次的日期與幾天前。
- **工具盤點**：比對兩份工具清單與這台電腦實際裝的東西。

  ```bash
  python3 "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/tool_inventory_check.py" --sync-root "{{SYNC_ROOT}}"
  ```

  - 「裝了沒記」：Homebrew 的 cask 與頂層 formula、`/Applications` 的 App、`claude mcp list` 的伺服器名稱，在兩份清單的文字裡都找不到。字型、系統附的 App 出現在這裡很正常；只把 Arry 可能想記的幾個提出來問，不自己改清單（清單由 Arry 維護，改它是 C 級）。
  - 「記了沒裝」：清單寫了 `/Applications/某某.app` 而 App 不在，或寫成「`名稱`（Homebrew…」而查不到這個套件。多半是已經移除卻沒更新清單，列給 Arry 決定改清單還是裝回來。
  - `claude mcp list` 會逐一連線檢查，比較慢；不想等就加 `--no-mcp`。某一類標 `unavailable` 是這次查不到（沒有那個指令或逾時），照實寫，不當成 0 個。不想再被提醒的名稱放進一個文字檔，用 `--ignore <檔>` 帶入。
  - 只看這台電腦；另一台要在那台跑。

## 每月挑一條規則做對照

每週的修剪找的是已經用不到的規則。另一種規則還在天天被遵守，卻可能正在讓成品變差：寫得太死、每次都被 Arry 手動改掉，或不照它做的那一次反而比較好。這種光看紀錄看不出來，要把同一份材料做成兩版擺在一起才知道。

做法的主版本是 `../codex-skill-creator/references/relaxation-test.md`（怎麼找嫌疑規則、先定及格線、兩份小樣、遮住名稱、三種結論、怎麼寫回去）。這裡只寫月復盤什麼時候做、挑哪一條、和那份做法不同的地方。

- **什麼時候做**：月復盤第 7 步，每月最多一條。算進「下個月的重點」三個名額裡的一個；那個月的名額已經被更要緊的事用完，就寫「本月沒有挑」。
- **挑哪一條**：看當月 Arry 親手改成品最多的是哪一類。影片看修改紀錄（收集腳本的 `VIDEO_REVISIONS` 與各片的 `REVISIONS.md`；收集腳本預設只看 7 天，這裡要整個月，重跑一次並加 `--days 31`，沒印 `VIDEO_REVISIONS` 就是當月沒有片子交新版），其他看當月週報記下的糾正。從那一類成品用到的技能裡，照做法檔第 1 節反推是哪一行擋住了好結果。找不到嫌疑規則就不做，不為了做而挑。
- **不能挑的**：事實正確、授權、隱私、金鑰、花錢與不可逆動作的規則，以及 Arry 自己定的偏好。
- **兩版怎麼做**：同一份材料、同一群讀者，第二版只放寬被懷疑的那一條，其餘照舊；兩版都在暫存區做，不改原技能，檔名與內容不透露哪一版是哪一版。
- **誰來看**：每月例行的這一次，預設先交給不帶這段對話的子代理（沒有子代理工具就另開新對話）。只給兩版與兩三個理解題，請它答題並說會交出哪一版、另一版哪裡不對。Arry 可以要求改成自己看，或看完子代理的結果再自己看一次。報告寫明這次是誰看的。品味類的差異（口氣、長相、節奏）子代理的選擇只能當線索，要定案就請 Arry 看。
- **結論接到哪**：照做法檔的三種結論，對應 `SKILL.md` 第 8 步的三種處理（留著、改成有條件、拿掉試跑），一樣是提案（C 級），Arry 同意才改，並寫明怎麼改回去。
- **定案之後再驗一次**：結論是「改成有條件」或「拿掉」時，下個月換一份不同的材料再做一次同樣的對照。兩次方向一致才算站得住；第二次相反，就回到「留著」或把條件寫窄。
- **紀錄**：寫進月復盤的〈規則對照〉一段；兩份小樣留到 Arry 看過報告，再清掉暫存。

## 年度復盤怎麼做

一月的月復盤做完之後，`YEARLY due=yes` 就接著做。

1. 讀去年每一份月復盤。有哪幾份、缺哪幾個月看 `YEARLY` 底下的 `files:` 與 `missing_months:`。缺月復盤的月份直接寫「沒有月復盤」；Arry 要補的話先照上一節補那個月，不跳過月復盤直接從週報推年度結論。
   - `YEARLY due=no` 有兩種意思：年度復盤已經寫了，或去年連一份週報、月復盤都沒有（那一行括號裡會寫是哪一種）。
   - **月復盤很少或全缺時三格怎麼填**：證據只能來自有月復盤的月份。某一格在現有的月復盤裡找不到兩個月以上的紀錄，就寫「資料不足：只有 N 個月的月復盤（列出月份），這一格不填」，不拿單一個月或印象湊。三格都不足時，年度復盤只寫「去年有月復盤的月份：…；三格都資料不足」，再加一行第一步：「今年每月把月復盤寫出來」，回看日照寫。12 個月全缺（`monthly_reviews=0` 但有週報）時同樣這樣寫，並問 Arry 要不要先補其中幾個月。
2. 整年只回答三個問題，各挑**一件**：
   - **保留**：哪個做法整年都留下來，而且有紀錄顯示它有用。
   - **停止**：哪件事一直在做、卻拿不出它有用的紀錄，或每次都拖到最後。
   - **自動化**：哪件事整年重複手動做、步驟已經固定。自動化到哪個程度，用 `shared-agent-helpers.md` 第 4 節〈How far to automate〉的三個詞。
3. 每一件寫：證據（哪幾個月的復盤）、第一步是什麼、回看日（三十天後的日期）、量得出來的指標（例如每週手動處理的次數從 2 次降到 1 次）。沒有基準數字就先寫「沒量過，第一步是先記兩週」。
4. Agent 先填草稿，留給 Arry 改；三件事由 Arry 定。回看日那一週的週報在〈上週追蹤〉列出這三件，照指標寫結果。

可以搭配、但不是年度復盤必要的：時間花在哪裡（`references/calendar-audit.md`）、年度回顧影片（`agent-wrapped`）、AI 使用報告（`ai-level-check`）。Arry 要哪一個才做哪一個。

```markdown
# YYYY 年度復盤

- 讀了哪些月復盤：[檔名；缺哪幾個月]

| | 是什麼 | 證據 | 第一步 | 回看日 | 指標 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 保留 | | | | | |
| 停止 | | | | | |
| 自動化（程度：…） | | | | | |
```
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_MONTHLY_YEARLY_REVIEW_MD_793A06F302

# agent-weekly-review/references/small-checks.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/references/small-checks.md")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/references/small-checks.md" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_SMALL_CHECKS_MD_C0B84E2F3D'
# 週報與月復盤的五項小檢查

收集腳本多印的四行，加上月復盤的工具盤點。全部唯讀、只提醒（結束代碼 0），不擋任何流程。某一項自己出錯時，那一行會變成 `state=unknown`，其餘照常；`unknown` 不能寫成正常。

| 行 | 腳本 | 什麼時候印 | 回答什麼 |
| :-- | :-- | :-- | :-- |
| `SCHEDULE_RUNS` | `scripts/schedule_runlog.py` | 每週 | 排程有沒有真的做事 |
| `REDFLAG_WORDS` | `scripts/redflag_count.py` | 每週，帶 `--transcripts` 時 | Agent 回覆裡「還沒真的驗過」的用詞出現幾次 |
| `SECRETS_LOCATION` | `scripts/secrets_location_check.py` | 每週 | 金鑰有沒有放在該放的地方 |
| `SYSTEM_BACKUP` | `scripts/system_backup_check.py` | `MONTHLY due=yes` 或帶 `--monthly-checks` | 有沒有系統備份、最近一次多久以前 |
| `TOOL_INVENTORY` | `scripts/tool_inventory_check.py` | 月復盤另外跑 | 工具清單和實際安裝對不對得上 |

後兩項的讀法在 `monthly-yearly-review.md`〈每月兩項本機檢查〉。

## 排程有沒有真的做事（`SCHEDULE_RUNS`）

排程 App 只知道「有開始」。排程在開工前檢查就停下（不在 main、工作區不乾淨、被鎖擋下）時，App 的狀態還是成功，`SCHEDULES` 也是 `ok`。所以讓排程自己記三種紀錄：

```bash
RUNLOG="{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_runlog.py"
python3 "$RUNLOG" start  <排程名>                      # 排程的第一步
python3 "$RUNLOG" stop   <排程名> --reason "<原因>"    # 每一個會提早停下的地方
python3 "$RUNLOG" finish <排程名> --result ok|warn|fail [--note "<一句話>"]   # 最後一步
```

- 紀錄在本機 `~/.local/share/agent-tools/schedule-runs/<排程名>.jsonl`（`$AGENT_DATA_HOME`、`SCHEDULE_RUNLOG_DIR` 或 `--dir` 可改），一行一筆，只追加。是本機可重生資料，不進雲端硬碟與 git；另一台電腦有自己的一份。紀錄只留主機名稱的雜湊，不留機器名稱。
- `finish --result`：`ok` 是整輪做完、沒有待處理；`warn` 是做完但有警告或留了事情給使用者；`fail` 是做到一半出錯。對應回報開頭的 ✅、⚠️、⛔（❓ 缺資訊而停下用 `stop`）。
- `start` 發現上一輪還沒記 `stop`／`finish`、而且在 6 小時內，會印 `WARN`。不想和上一輪重疊的排程加 `--lock`：它先用「不存在才建立」的方式拿 `<排程名>.lock`，同時啟動的幾個只有一個拿得到；拿不到或上一輪還沒結束時不記 `start`、記一筆 `blocked`，結束代碼 4，排程就此停下並回報。`stop`、`finish` 會放掉鎖；超過 6 小時的鎖下一次可以接手（那筆 `start` 會帶 `took_over`）。`start` 指令記完就結束，所以鎖過不過期只看時間，不看行程還在不在。
- `stop`、`finish` 只接最近一筆、12 小時內、還沒結束的 `start`。接不上（例如上週那一輪沒結束、這週又漏了 `start`）就自己記一筆、標 `orphan`，印「沒有對應的開始」；上週那一輪仍然算 `unfinished`，不會被補成做完。
- 這三句記錄失敗（例如資料夾寫不進去）不擋排程本身，照常做事，在回報寫一句「執行紀錄沒記成」。

怎麼讀那一行：

- `stopped`：提早停下，下面的 `! 提早停下` 行有時間與原因。逐筆寫進週報；同一個原因連續兩週出現就列進待拍板。
- `unfinished`：有 `start`、超過 6 小時沒有 `stop` 也沒有 `finish`。多半是對話被關掉、額度用完或當掉。打開那次排程的對話看做到哪裡。
- `missing`：照 `assets/schedule-expected.json` 該跑的時間過了 30 分鐘、而且從那時起 24 小時內沒有任何紀錄。當天的也列，所以週日早上跑週報看得到「今天清晨那支沒跑」。可能是電腦沒開、App 沒觸發，或排程檔少了第一步的 `start`。和 `SCHEDULES` 對照：那邊是 `ok`、這邊 `missing`，就是排程檔沒接上紀錄。
- `running`：有 `start`、還在 6 小時內，當成正在跑。`orphans` 是沒有對應 `start` 的 `stop`／`finish`。`bad_lines` 是看不懂的行（寫到一半斷掉或欄位型別不對），下面會印「略過 N 行讀不懂的紀錄」，不影響其他行。
- `folder=missing` 而且全部是 0：這台還沒有任何排程記過，寫「排程還沒開始記」，不寫成「都正常」。

新增、改時間或停用排程時，改 `assets/schedule-expected.json`（每筆：名稱、星期、時間、從哪一天開始記）；表上沒有的排程只要記了紀錄也會列出來，只是不判斷 `missing`。單獨看可以跑 `schedule_runlog.py summary --days 14`，`schedule_health.py` 的文字輸出後面也會接這一段。

## 紅旗詞（`REDFLAG_WORDS`）

交付回報的規則說，回報裡出現「應該可以」「大概沒問題」「看起來正常」「理論上」「我相信」「差不多了」，代表還沒拿到實際證據。這一行把最近一週 Agent 回覆裡出現的次數數出來。

- 來源：本機 Claude Code 與 Codex 的對話紀錄裡 Agent 說的文字（不含思考、工具呼叫與使用者說的話）；AntiGravity 的對話這支不讀，會寫 `skipped=antigravity`。緊貼在引號、反引號或括號裡的當成引用，不算。
- `total` 是次數，`with_flags` 是含這些詞的訊息則數，`replies` 是 Agent 訊息總則數（含只有工具呼叫的）。三個單位不同，不相除。
- 它分不出「含糊帶過」和「正在討論這幾個詞」，所以是線索：數字比上週明顯變多時，回到對話抽幾則看是不是真的沒驗就回報。
- 週報在〈數字〉寫一行。沒帶 `--transcripts` 就寫「這次沒數」。
- 要數別的文字（例如排程寫出來的報告、另一台電腦匯出的對話）：`python3 scripts/redflag_count.py <檔或資料夾> …`，`.md`、`.txt`、`.jsonl` 都吃。
- **觀察期**：2027-01-01 起看四週，到 2027-01-29 那一週的週報為止。那一份把四週的數字並排列出來，由使用者決定要不要加「回覆結束時檢查一次」的 hook；在那之前不加、也不提案。

## 金鑰位置（`SECRETS_LOCATION`）

- `dir=ok`：`~/.codex/secrets` 是 700、裡面每個檔是 600、檔名是 snake_case（可以有副檔名）。`dir=warn` 時下面的 `!` 行寫出哪個檔、現在的權限；`dir=missing` 是這台沒有這個資料夾。只看權限與檔名，不打開檔；檔名本身長得像金鑰時只印前 4 碼加星號。
- `hits`：`~/.zshrc`、`~/.zprofile`、`~/.zshenv`、`~/.bashrc`、`~/.bash_profile`、`~/.config/agent-tools/*.env` 與三個 Agent 的設定檔裡，長得像金鑰的值。每筆只有「檔名:行號 樣式=…」，**沒有值，也沒有值的任何一段**。樣式是已知的金鑰格式名稱，或 `named-assignment`（名稱像金鑰、等號後面是一串寫死的長字串）。
- 命中是線索，不是定論。Agent **不打開那個檔去讀那一行**，把檔名與行號交給使用者自己看；確定是真的金鑰，就照全域規則搬進 `~/.codex/secrets` 並撤銷重發，由使用者做。
- 不掃整個家目錄，也不掃對話紀錄與 log（那是每月體檢的 `KEY_SCAN`）。

## 確認關卡數了幾次（`gate_count.py`）

週報第 5 步要找「同一個步驟停下來等確認 3 次以上、每次都照原樣放行」的候選。`TRANSCRIPTS` 那一行只有每天的訊息數，數不出這個，所以另有 `scripts/gate_count.py --days 7`（唯讀，只印次數、日期、類別與對話檔名，不印對話內容）。

- 三個定義寫在它的 `--help`，週報照那個數：「停下來等確認」是 Agent 的文字回覆以問號或確認用詞結尾、而且下一則就是使用者；「照原樣放行」是使用者 30 個字以內、以同意用詞開頭而且那個詞後面就是結尾或標點（單字的「對、是、可、行」要整則就是那個字），沒有「但／改成／另外」這類修改，也沒有否定、疑問或要求先看（「好像不對」「可以先看 diff 嗎」都不算）；拿不準的不算，所以這個數字只會偏少；「同一個步驟」先用問句裡的關鍵字粗分成固定幾類。
- 某一類標 `<= 候選` 才往下做：回到那一行 `files=` 列的對話檔看前後文，確認幾次問的真的是同一個步驟，再寫成提案（附每一次的日期）。分類是粗的，沒看前後文不提案。
- commit／push、刪除、備份覆寫、對外發布、安裝與花錢這幾類即使每次都放行也只標「安全關卡」，不提案拿掉。
- `ask_tool` 是用提問工具給選項問的次數，看不出是不是照原樣，不算進去。`skipped=antigravity` 是這台有 AntiGravity 對話而沒有算進來：確認關卡的範圍定為 Claude 與 Codex 兩家（2027-01-02 定案），週報寫「確認關卡只數 Claude 與 Codex 兩家」，這是已定的範圍，不寫成缺資料，也不列成待辦或待拍板。

## 三個 Agent

五支腳本都只用 Python 標準函式庫，三個 Agent 用同一行指令。`system_backup_check.py` 只有 macOS 有意義，其他系統印 `state=unknown`。`tool_inventory_check.py` 的 MCP 那一類目前只讀 `claude mcp list`；在 Codex 或 AntiGravity 裡跑時一樣會呼叫它，沒有 `claude` 指令就標 `unavailable`，照實寫。
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_REFERENCES_SMALL_CHECKS_MD_C0B84E2F3D

# agent-weekly-review/scripts/calendar_audit.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/calendar_audit.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/calendar_audit.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_CALENDAR_AUDIT_PY_C08429E243'
#!/usr/bin/env python3
"""Hours per category from calendar export files. Reads the files; connects to nothing.

The input is a file the person exported (.ics), a JSON file an agent saved after reading the
calendar with a tool it already has, or the text list such a tool printed, saved as it is. This
script never signs in to, calls or syncs with any calendar service. The table goes to standard
output; the only file it ever writes is the one named by --titles-out.

Usage:
  calendar_audit.py FILE [FILE ...] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--zone Asia/Taipei]
                    [--list-calendars] [--mine CALENDAR ...]
                    [--categories RULES.json | --default-categories]
                    [--titles N [--titles-out FILE]] [--all-day-hours H]
                    [--include-long] [--skip-free] [--json]

Several calendars: give one file per calendar (NAME=FILE names a file that carries no calendar
name). Whose hours are they? --list-calendars prints the names; --mine says which are the
person's own, or the private setting file ~/.config/agent-tools/calendar-audit.json
({"mine": ["…"]}; CALENDAR_AUDIT_CONFIG points elsewhere) does. Only those are added up. With
more than one calendar and no such choice, each calendar gets its own table and no total is
printed: a sum over a family's calendars does not answer "where did my time go". BY_CALENDAR
always lists every calendar.

Text list: one event per line, `- "Title" (Starts: 2026-12-31T16:00:00+08:00 [note], Ends: …) ID: …`,
dates without a time for an all-day event. A line that looks like an event and cannot be read,
or a head line whose count differs from what was read, is an error (exit 2), never a short table.

TZID: IANA names and the common Windows names Outlook writes ("Taipei Standard Time"); a display
name with an offset ("(UTC-05:00) …") is read at that offset and named under WARN, as is any
name that is not known (read in --zone).

FILE            .ics (iCalendar) or .json. JSON may be a list of events, or an object with
                "items" or "events". An event is either the calendar-API shape
                ({"summary", "start": {"dateTime"|"date", "timeZone"}, "end": {...},
                "recurrence": ["RRULE:..."], "status", "transparency", "recurringEventId",
                "originalStartTime", "attendees"}) or the plain shape
                ({"title", "start": "2026-03-02T09:00:00+08:00", "end": "...", "calendar",
                "rrule"}); a start without a time ("2026-03-02") is an all-day event.
--start/--end   first and last local date counted (both included). Default: the 365 days
                that end today.
--zone          IANA time zone used for the window, and for times that carry no zone.
--categories    JSON rules: {"categories": [{"name": "教學", "keywords": ["課", "班"],
                "calendars": ["工作"]}], "default": "其他"}. The first category in the list
                whose keyword is inside the title (letter case ignored) or whose calendar
                name equals the event's calendar wins. Without this file everything is
                「未分類」: run with --titles first and agree the rules with the person.
--titles N      also list the N titles with the most hours, to help write the rules.
                Titles are private. Off by default; with --titles-out FILE the list is written
                to that file (mode 600) and not printed, so it never enters a conversation.
                Nothing else prints a title: a WARN line names its event as
                [cal=… start=… id=…], and --titles-out FILE (with or without --titles) also
                writes which title each of those stands for. --json carries no title either,
                unless --titles N is given without --titles-out.
--default-categories  the neutral rules in assets/calendar-categories.default.json, for a run
                with nobody there to agree rules; the table says they are not confirmed.
--all-day-hours count each day of an all-day event as H hours (default 0: listed in days,
                not added to hours). TOTAL then shows timed and all-day hours apart;
                distinct_hours covers timed events only, so compare it with timed.
--include-long  add timed events of 24 hours or longer to the hours (default: listed apart).
--skip-free     leave out events marked as free time (TRANSP:TRANSPARENT / "transparent").
--json          print the result as JSON.

A repeating event is expanded into every occurrence inside the window: FREQ DAILY, WEEKLY,
MONTHLY and YEARLY with INTERVAL, COUNT, UNTIL, BYDAY (with a position such as 2TU or -1FR
for monthly and yearly-with-BYMONTH rules), BYMONTHDAY, BYMONTH and WKST; EXDATE and RDATE
(single dates and times; an RDATE written as a period is named under WARN and left out);
a changed or cancelled single occurrence (RECURRENCE-ID / originalStartTime; one written
with a time on an all-day series, as Exchange does, or a date on a timed series, is read as
"that day" and named under WARN), and an
iCalendar "this and future" change (RANGE=THISANDFUTURE), which moves that date and every
later one by the same amount until the next change. A rule with a part this script does not
expand (BYSETPOS, BYWEEKNO, BYYEARDAY, BYHOUR and finer), or with a value out of range
(BYMONTH=13, an INTERVAL too large to step by), is counted once, at its first date, and named
under WARN, so the total is never silently wrong. A rule is walked from just before the
window, however long ago it began; one that still runs out of steps (a COUNT rule that began
centuries ago) is named under WARN too.

Occurrences keep their local clock time across daylight saving changes: a time that carries
both a UTC offset and a zone name ("2026-01-05T09:00:00-05:00" with timeZone
America/New_York) is read in the named zone, and a time with only an offset is read in
--zone when the two agree at that moment. Hours are real elapsed hours, so an event that
spans a clock change is not an hour long or short.

Exit codes: 0 table printed; 1 the files held no event that could be read; 2 bad arguments,
a file that cannot be opened or is none of the three shapes, a text list that is only partly
understood, or category rules that cannot be used.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import re
import sys
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python 3.9+ always has it
    ZoneInfo = None

WEEKDAYS = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}
EXPANDED_PARTS = {"FREQ", "INTERVAL", "COUNT", "UNTIL", "BYDAY", "BYMONTHDAY", "BYMONTH", "WKST"}
MAX_STEPS = 200_000          # periods one rule may walk through before it is cut off (and named under WARN)
MAX_INTERVAL = 100_000       # an INTERVAL above this cannot be stepped by; the rule is counted once
LONG_EVENT = dt.timedelta(hours=24)
UNSORTED = "未分類"
DAY = dt.timedelta(days=1)


REF_TITLES: dict[str, str] = {}      # reference printed in a WARN line -> the title it stands for (never printed)


def ref(title, calendar="", start=None, uid="") -> str:
    """How a WARN line names an event without its title: calendar, start and the first characters of its id.
    Titles are private and a WARN line ends up in a conversation; the title is kept here, for --titles-out only."""
    if isinstance(start, dt.datetime):
        when = start.strftime("%Y-%m-%dT%H:%M")
    else:
        when = start.isoformat() if isinstance(start, dt.date) else str(start or "?")[:16]
    text = "[" + " ".join(part for part in (f"cal={calendar}" if calendar else "", f"start={when}",
                                            f"id={str(uid)[:8]}" if uid else "") if part) + "]"
    REF_TITLES.setdefault(text, str(title or ""))
    return text


def ref_of(ev: dict) -> str:
    return ref(ev.get("title"), ev.get("calendar"), ev.get("start"), ev.get("own_id") or ev.get("uid"))


class InputError(Exception):
    """The file cannot be used at all (exit 2)."""


# ---------------------------------------------------------------- time helpers

# Outlook and Exchange write the Windows name of a zone in TZID. The common ones, with the IANA zone
# each one means (the "001" territory of the Unicode CLDR windowsZones table). A name that is not here
# is reported under WARN; it is never read silently in the wrong zone.
WINDOWS_ZONES = {
    "Dateline Standard Time": "Etc/GMT+12", "Hawaiian Standard Time": "Pacific/Honolulu",
    "Alaskan Standard Time": "America/Anchorage", "Pacific Standard Time": "America/Los_Angeles",
    "US Mountain Standard Time": "America/Phoenix", "Mountain Standard Time": "America/Denver",
    "Central Standard Time": "America/Chicago", "Central America Standard Time": "America/Guatemala",
    "Central Standard Time (Mexico)": "America/Mexico_City", "Canada Central Standard Time": "America/Regina",
    "Eastern Standard Time": "America/New_York", "US Eastern Standard Time": "America/Indiana/Indianapolis",
    "SA Pacific Standard Time": "America/Bogota", "Atlantic Standard Time": "America/Halifax",
    "Venezuela Standard Time": "America/Caracas", "Pacific SA Standard Time": "America/Santiago",
    "Newfoundland Standard Time": "America/St_Johns", "E. South America Standard Time": "America/Sao_Paulo",
    "Argentina Standard Time": "America/Argentina/Buenos_Aires", "SA Eastern Standard Time": "America/Cayenne",
    "Azores Standard Time": "Atlantic/Azores", "UTC": "UTC", "Coordinated Universal Time": "UTC",
    "GMT Standard Time": "Europe/London", "Greenwich Standard Time": "Atlantic/Reykjavik",
    "W. Europe Standard Time": "Europe/Berlin", "Central Europe Standard Time": "Europe/Budapest",
    "Romance Standard Time": "Europe/Paris", "Central European Standard Time": "Europe/Warsaw",
    "W. Central Africa Standard Time": "Africa/Lagos", "GTB Standard Time": "Europe/Bucharest",
    "E. Europe Standard Time": "Europe/Chisinau", "FLE Standard Time": "Europe/Kiev",
    "Egypt Standard Time": "Africa/Cairo", "South Africa Standard Time": "Africa/Johannesburg",
    "Israel Standard Time": "Asia/Jerusalem", "Jordan Standard Time": "Asia/Amman",
    "Turkey Standard Time": "Europe/Istanbul", "Arab Standard Time": "Asia/Riyadh",
    "Arabic Standard Time": "Asia/Baghdad", "Russian Standard Time": "Europe/Moscow",
    "E. Africa Standard Time": "Africa/Nairobi", "Iran Standard Time": "Asia/Tehran",
    "Arabian Standard Time": "Asia/Dubai", "Pakistan Standard Time": "Asia/Karachi",
    "India Standard Time": "Asia/Kolkata", "Nepal Standard Time": "Asia/Kathmandu",
    "Bangladesh Standard Time": "Asia/Dhaka", "SE Asia Standard Time": "Asia/Bangkok",
    "China Standard Time": "Asia/Shanghai", "Singapore Standard Time": "Asia/Singapore",
    "Taipei Standard Time": "Asia/Taipei", "W. Australia Standard Time": "Australia/Perth",
    "Tokyo Standard Time": "Asia/Tokyo", "Korea Standard Time": "Asia/Seoul",
    "Cen. Australia Standard Time": "Australia/Adelaide", "AUS Central Standard Time": "Australia/Darwin",
    "E. Australia Standard Time": "Australia/Brisbane", "AUS Eastern Standard Time": "Australia/Sydney",
    "Tasmania Standard Time": "Australia/Hobart", "West Pacific Standard Time": "Pacific/Port_Moresby",
    "New Zealand Standard Time": "Pacific/Auckland", "Fiji Standard Time": "Pacific/Fiji",
    "Tonga Standard Time": "Pacific/Tongatapu",
}
_WINDOWS_BY_LOWER = {key.lower(): value for key, value in WINDOWS_ZONES.items()}
# Older Outlook versions write the display name instead: "(UTC-05:00) Eastern Time (US & Canada)". The text
# after the offset names the zone; the offset alone would be an hour wrong for the part of the year with
# daylight saving, so it is only the fallback for a display name that is not listed here.
DISPLAY_ZONES = {
    "eastern time (us and canada)": "America/New_York", "central time (us and canada)": "America/Chicago",
    "mountain time (us and canada)": "America/Denver", "pacific time (us and canada)": "America/Los_Angeles",
    "alaska": "America/Anchorage", "hawaii": "Pacific/Honolulu", "arizona": "America/Phoenix",
    "dublin, edinburgh, lisbon, london": "Europe/London",
    "amsterdam, berlin, bern, rome, stockholm, vienna": "Europe/Berlin",
    "brussels, copenhagen, madrid, paris": "Europe/Paris",
    "chennai, kolkata, mumbai, new delhi": "Asia/Kolkata", "bangkok, hanoi, jakarta": "Asia/Bangkok",
    "beijing, chongqing, hong kong, urumqi": "Asia/Shanghai", "kuala lumpur, singapore": "Asia/Singapore",
    "taipei": "Asia/Taipei", "osaka, sapporo, tokyo": "Asia/Tokyo", "seoul": "Asia/Seoul", "perth": "Australia/Perth",
    "brisbane": "Australia/Brisbane", "canberra, melbourne, sydney": "Australia/Sydney",
    "auckland, wellington": "Pacific/Auckland",
}
WRITTEN_OFFSET = re.compile(r"^\((?:UTC|GMT)\s*(?:([+-])\s*(\d{1,2})[:.](\d{2}))?\)")


def zone_of(name: str | None, default):
    """A tzinfo for an IANA name or a common Windows zone name; None when the name is unknown here."""
    if not name:
        return default
    name = name.strip().strip('"').strip()
    if name.upper() in ("UTC", "Z", "GMT"):
        return dt.timezone.utc
    known = _WINDOWS_BY_LOWER.get(name.lower())
    if known is None and name.startswith("("):
        shown = re.sub(r"^\([^)]*\)\s*", "", name).lower().replace("&", "and")
        known = DISPLAY_ZONES.get(re.sub(r"\s*/\s*", ", ", re.sub(r"\s+", " ", shown)).strip())
    try:
        return ZoneInfo(known or name)
    except Exception:  # noqa: BLE001 - an unknown or malformed name
        return None


def named_zone(name: str | None, default_zone, warnings: list):
    """zone_of, and for a name it does not know: the offset written in an Outlook display name
    ("(UTC-05:00) Eastern Time (US & Canada)") as a fixed offset, else `default_zone`. Both say so under WARN."""
    zone = zone_of(name, default_zone)
    if zone is not None:
        return zone
    shown = name.strip().strip('"').strip()
    written = WRITTEN_OFFSET.match(shown)
    if written:
        sign, hours, minutes = written.group(1) or "+", int(written.group(2) or 0), int(written.group(3) or 0)
        if hours <= 14 and minutes < 60:
            span = dt.timedelta(hours=hours, minutes=minutes)
            label = f"UTC{sign}{hours:02d}:{minutes:02d}"
            note = (f"time zone {shown!r} is not a name this script knows: its written offset {label} is used, "
                    "without daylight saving (an hour off for part of the year where the place has it)")
            if note not in warnings:
                warnings.append(note)
            return dt.timezone(span if sign == "+" else -span, label)
    note = f"unknown time zone {shown!r}: read as {default_zone}"
    if note not in warnings:
        warnings.append(note)
    return default_zone


def parse_ics_time(value: str, tzid: str | None, default_zone, warnings: list) -> tuple:
    """(date or aware datetime, is_all_day) from an iCalendar DATE or DATE-TIME value."""
    value = value.strip()
    if re.fullmatch(r"\d{8}", value):
        return dt.date(int(value[:4]), int(value[4:6]), int(value[6:8])), True
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})?(Z)?", value)
    if not m:
        raise ValueError(f"unreadable time {value!r}")
    naive = dt.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                        int(m.group(4)), int(m.group(5)), int(m.group(6) or 0))
    if m.group(7):
        return naive.replace(tzinfo=dt.timezone.utc), False
    return naive.replace(tzinfo=named_zone(tzid, default_zone, warnings)), False


def parse_iso_time(value: str, zone_name: str | None, default_zone, warnings: list) -> tuple:
    """(date or aware datetime, is_all_day) from an ISO 8601 text."""
    value = str(value).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return dt.date.fromisoformat(value), True
    text = value[:-1] + "+00:00" if value.endswith(("Z", "z")) else value
    stamp = dt.datetime.fromisoformat(text)
    if stamp.tzinfo is None:
        return stamp.replace(tzinfo=named_zone(zone_name, default_zone, warnings)), False
    # The text carries a UTC offset. An offset alone cannot follow a daylight-saving change, so
    # a repeating event read at "-05:00" would be an hour off all summer: use the zone name.
    named = zone_of(zone_name, None) if zone_name else None
    if named is not None:
        return stamp.astimezone(named), False
    if zone_name:
        note = f"unknown time zone {zone_name!r}: the UTC offset written in the time is used"
        if note not in warnings:
            warnings.append(note)
    elif default_zone is not None and stamp.astimezone(default_zone).utcoffset() == stamp.utcoffset():
        return stamp.astimezone(default_zone), False
    return stamp, False


def instant(value) -> object:
    """A key that is equal for the same moment (timed) or the same date (all-day)."""
    if isinstance(value, dt.datetime):
        return value.astimezone(dt.timezone.utc).replace(tzinfo=None)
    return value


def written_day(value, default_zone) -> dt.date:
    """The calendar day a value names. A date is itself; a time with a zone name is the day on that
    zone's clock; a time written in UTC (or with a bare offset of zero) is the day it falls on in
    the zone the report is read in, because nobody plans "that day" by the UTC calendar."""
    if not isinstance(value, dt.datetime):
        return value
    if default_zone is not None and isinstance(value.tzinfo, dt.timezone) and not value.utcoffset():
        return value.astimezone(default_zone).date()
    return value.date()


def other_kind_exclusions(ev: dict, default_zone) -> set:
    """Days named by an EXDATE of the other kind than the event: a date on a timed event, a time on
    an all-day event.

    RFC 5545 does not say what such a value excludes. Read by the letter it matches nothing (a
    date is never equal to a start time), and libraries differ: libical and ical.js compare the
    day and drop the occurrence, python-dateutil reads the date as midnight and keeps it. This
    script counts hours, and whoever wrote the value meant that day to be off, so the day is
    compared on purpose, in both directions and for RDATE as well, and each time it is used the
    report says so (see mismatch_note)."""
    return {written_day(value, default_zone) for value in ev.get("exdates_written", ())
            if isinstance(value, dt.datetime) == ev["all_day"]}


def mismatch_note(ev: dict, dropped: int) -> str:
    kind = "a time on an all-day event" if ev["all_day"] else "a date on a timed event"
    return (f"EXDATE of another kind than the event ({kind}) is read as \"that day is off\": {dropped} "
            f"occurrence(s) left out. The standard does not settle this and other programs may keep them: "
            f"{ref_of(ev)}")


def exact_end(begin, span: dt.timedelta):
    """begin + span where the days are calendar days and the rest is time that really passes
    (RFC 5545 section 3.3.6): PT2H across the night the clocks go back is two hours, not three."""
    days, rest = dt.timedelta(days=span.days), span - dt.timedelta(days=span.days)
    moved = begin + days
    return (moved.astimezone(dt.timezone.utc) + rest).astimezone(begin.tzinfo)


# ---------------------------------------------------------------- iCalendar reader

def unfold(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and lines:
            lines[-1] += raw[1:]
        elif raw.strip():
            lines.append(raw)
    return lines


def split_property(line: str) -> tuple[str, dict, str]:
    """NAME, {PARAM: value}, value. A colon or semicolon inside double quotes does not split."""
    head, quoted = None, False
    for i, ch in enumerate(line):
        if ch == '"':
            quoted = not quoted
        elif ch == ":" and not quoted:
            head, value = line[:i], line[i + 1:]
            break
    if head is None:
        raise ValueError("no value")
    parts, current, quoted = [], "", False
    for ch in head:
        if ch == '"':
            quoted = not quoted
            current += ch
        elif ch == ";" and not quoted:
            parts.append(current)
            current = ""
        else:
            current += ch
    parts.append(current)
    params = {}
    for part in parts[1:]:
        key, _, val = part.partition("=")
        params[key.strip().upper()] = val.strip().strip('"')
    return parts[0].strip().upper(), params, value


def unescape_text(value: str) -> str:
    return re.sub(r"\\([\\;,nN])", lambda m: "\n" if m.group(1) in "nN" else m.group(1), value)


def ics_duration(value: str) -> dt.timedelta:
    m = re.fullmatch(r"([+-])?P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", value.strip())
    if not m or not any(m.groups()[1:]):
        raise ValueError(f"unreadable duration {value!r}")
    weeks, days, hours, minutes, seconds = (int(g or 0) for g in m.groups()[1:])
    span = dt.timedelta(weeks=weeks, days=days, hours=hours, minutes=minutes, seconds=seconds)
    return -span if m.group(1) == "-" else span


def read_ics(text: str, default_zone, warnings: list) -> tuple[list[dict], int]:
    """Events of an iCalendar text, and how many VEVENT blocks could not be read."""
    events, unreadable = [], 0
    stack: list[str] = []
    props: list[tuple[str, dict, str]] = []
    calendar_name = ""
    for line in unfold(text):
        try:
            name, params, value = split_property(line)
        except ValueError:
            continue
        if name == "BEGIN":
            stack.append(value.strip().upper())
            if stack[-1] == "VEVENT":
                props = []
            continue
        if name == "END":
            kind = value.strip().upper()
            if stack and stack[-1] == kind:
                stack.pop()
            if kind == "VEVENT":
                try:
                    events.append(ics_event(props, calendar_name, default_zone, warnings))
                except (ValueError, KeyError, OverflowError):
                    unreadable += 1
            continue
        if stack and stack[-1] == "VEVENT":
            props.append((name, params, value))
        elif stack == ["VCALENDAR"] and name == "X-WR-CALNAME":
            calendar_name = unescape_text(value).strip()
    return events, unreadable


def note_period(name: str, where: str, warnings: list) -> None:
    note = f"{name} written as a period (start/end) is not expanded, that date is left as the rule gives it: {where}"
    if note not in warnings:
        warnings.append(note)


def ics_event(props: list, calendar_name: str, default_zone, warnings: list) -> dict:
    first = {}
    for name, params, value in props:
        first.setdefault(name, (params, value))
    params, value = first["DTSTART"]
    start, all_day = parse_ics_time(value, params.get("TZID"), default_zone, warnings)
    length = None
    if "DTEND" in first:
        end, _ = parse_ics_time(first["DTEND"][1], first["DTEND"][0].get("TZID"), default_zone, warnings)
    elif "DURATION" in first:
        span = ics_duration(first["DURATION"][1])
        end = start + dt.timedelta(days=max(1, span.days)) if all_day else exact_end(start, span)
        length = None if all_day else span
    else:
        end = start + DAY if all_day else start
    if all_day and isinstance(end, dt.datetime):
        end = end.date()
    if not all_day and not isinstance(end, dt.datetime):
        raise ValueError("timed start with a date-only end")
    exdates, rdates, written = set(), [], []
    for name, params, value in props:
        if name in ("EXDATE", "RDATE"):
            for piece in value.split(","):
                if "/" in piece:                           # a PERIOD value is not expanded
                    note_period(name, ref(unescape_text(first.get("SUMMARY", ({}, ""))[1]).strip(), calendar_name, start,
                                          first.get("UID", ({}, ""))[1].strip()), warnings)
                    continue
                if not piece.strip():
                    continue
                moment, _ = parse_ics_time(piece, params.get("TZID"), default_zone, warnings)
                if name == "EXDATE":
                    exdates.add(instant(moment))
                    written.append(moment)
                else:
                    rdates.append(moment)
    recurrence_id, future = None, False
    if "RECURRENCE-ID" in first:
        params, value = first["RECURRENCE-ID"]
        recurrence_id, _ = parse_ics_time(value, params.get("TZID"), default_zone, warnings)
        future = params.get("RANGE", "").upper() == "THISANDFUTURE"
    return {
        "uid": first.get("UID", ({}, ""))[1].strip(),
        "title": unescape_text(first.get("SUMMARY", ({}, ""))[1]).strip(),
        "calendar": calendar_name,
        "start": start, "end": end, "all_day": all_day,
        "rrule": first.get("RRULE", ({}, ""))[1].strip() or None,
        "exdates": exdates, "rdates": rdates, "exdates_written": written,
        "exact_span": length,           # a timed DURATION: every occurrence lasts this long in real time
        "recurrence_id": recurrence_id, "future_change": future,
        "cancelled": first.get("STATUS", ({}, ""))[1].strip().upper() == "CANCELLED",
        "free": first.get("TRANSP", ({}, ""))[1].strip().upper() == "TRANSPARENT",
        "declined": False,
    }


# ---------------------------------------------------------------- JSON reader

def read_json(data, default_zone, warnings: list) -> tuple[list[dict], int]:
    if isinstance(data, dict):
        rows = data.get("items", data.get("events"))
    else:
        rows = data
    if not isinstance(rows, list):
        raise InputError("JSON must be a list of events, or an object with \"items\" or \"events\"")
    events, unreadable = [], 0
    for row in rows:
        try:
            events.append(json_event(row, default_zone, warnings))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            unreadable += 1
    return events, unreadable


def json_time(field, default_zone, warnings: list) -> tuple:
    if isinstance(field, dict):
        if field.get("dateTime"):
            return parse_iso_time(field["dateTime"], field.get("timeZone"), default_zone, warnings)
        return parse_iso_time(field["date"], None, default_zone, warnings)
    return parse_iso_time(field, None, default_zone, warnings)


def row_ref(row: dict, start) -> str:
    return ref(row.get("summary") or row.get("title"), str(row.get("calendar") or row.get("calendarName") or "").strip(),
               start, row.get("id") or row.get("iCalUID") or row.get("recurringEventId") or "")


def json_event(row: dict, default_zone, warnings: list) -> dict:
    cancelled = str(row.get("status") or "").lower() == "cancelled"
    if cancelled and row.get("start") in (None, "", {}) and row.get("originalStartTime"):
        # A cancelled single date of a series: the calendar API sends only which date it was.
        start, all_day = json_time(row["originalStartTime"], default_zone, warnings)
        row = dict(row, start=row["originalStartTime"], end=None)
    else:
        start, all_day = json_time(row["start"], default_zone, warnings)
    if cancelled and row.get("end") in (None, ""):
        end = start
    elif row.get("end") in (None, ""):
        end = start + DAY if all_day else start
    else:
        end, end_all_day = json_time(row["end"], default_zone, warnings)
        if end_all_day != all_day:
            raise ValueError("start and end are not the same kind")
    rules = row.get("recurrence") or ([row["rrule"]] if row.get("rrule") else [])
    if isinstance(rules, str):
        rules = [rules]
    rrule, exdates, rdates, written = None, set(), [], []
    for rule in rules:
        text = str(rule).strip()
        upper = text.upper()
        if upper.startswith("EXDATE") or upper.startswith("RDATE"):
            name, params, value = split_property(text)
            for piece in value.split(","):
                if "/" in piece:
                    note_period(name, row_ref(row, start), warnings)
                elif piece.strip():
                    moment, _ = parse_ics_time(piece, params.get("TZID"), default_zone, warnings)
                    if name == "EXDATE":
                        exdates.add(instant(moment))
                        written.append(moment)
                    else:
                        rdates.append(moment)
        elif upper.startswith("EXRULE"):
            warnings.append("EXRULE is not expanded: " + row_ref(row, start))
        elif rrule is None:
            rrule = text.split(":", 1)[1] if upper.startswith("RRULE:") else text
    recurrence_id = None
    if row.get("originalStartTime"):
        recurrence_id, _ = json_time(row["originalStartTime"], default_zone, warnings)
    attendees = row.get("attendees") or []
    declined = any(isinstance(a, dict) and a.get("self") and a.get("responseStatus") == "declined"
                   for a in attendees)
    return {
        "uid": str(row.get("recurringEventId") or row.get("iCalUID") or row.get("id") or ""),
        "own_id": str(row.get("id") or ""),
        "title": str(row.get("summary") or row.get("title") or "").strip(),
        "calendar": str(row.get("calendar") or row.get("calendarName") or "").strip(),
        "start": start, "end": end, "all_day": all_day,
        "rrule": rrule, "exdates": exdates, "rdates": rdates, "exdates_written": written,
        "recurrence_id": recurrence_id, "future_change": False,
        "cancelled": cancelled,
        "free": str(row.get("transparency") or "").lower() == "transparent",
        "declined": declined,
    }


def link_json_series(events: list[dict]) -> None:
    """In the calendar-API shape a series is keyed by its own id; point its changed occurrences at it."""
    for ev in events:
        if ev.get("rrule") and ev.get("own_id"):
            ev["uid"] = ev["own_id"]


# ---------------------------------------------------------------- repeat rules

def parse_rrule(text: str) -> dict:
    rule = {}
    for part in text.strip().split(";"):
        if "=" in part:
            key, val = part.split("=", 1)
            rule[key.strip().upper()] = val.strip()
    return rule


def unsupported_reason(rule: dict) -> str | None:
    extra = sorted(set(rule) - EXPANDED_PARTS)
    if extra:
        return "+".join(extra)
    freq = rule.get("FREQ", "").upper()
    if freq not in ("DAILY", "WEEKLY", "MONTHLY", "YEARLY"):
        return f"FREQ={freq or 'missing'}"
    days = [d for d in rule.get("BYDAY", "").upper().split(",") if d]
    for day in days:
        m = re.fullmatch(r"([+-]?\d+)?(MO|TU|WE|TH|FR|SA|SU)", day)
        if not m:
            return f"BYDAY={day}"
        if m.group(1) and freq in ("DAILY", "WEEKLY"):
            return f"BYDAY={day} with {freq}"
    if freq == "YEARLY" and days and "BYMONTH" not in rule:
        return "YEARLY BYDAY without BYMONTH"
    try:
        interval = int(rule.get("INTERVAL", "1"))
        if interval < 1:
            return "INTERVAL<1"
        if interval > MAX_INTERVAL:
            return f"INTERVAL above {MAX_INTERVAL}"
        if "COUNT" in rule and int(rule["COUNT"]) < 1:
            return "COUNT<1"
        for value in (int(v) for v in rule.get("BYMONTH", "").split(",") if v.strip()):
            if not 1 <= value <= 12:
                return f"BYMONTH={value}"
        for value in (int(v) for v in rule.get("BYMONTHDAY", "").split(",") if v.strip()):
            if value == 0 or abs(value) > 31:
                return f"BYMONTHDAY={value}"
    except ValueError:
        return "a number that cannot be read"
    return None


def month_days(year: int, month: int, rule: dict, fallback_day: int) -> list[int]:
    """Days of one month a MONTHLY or YEARLY rule lands on."""
    last = calendar.monthrange(year, month)[1]
    by_monthday = [int(v) for v in rule.get("BYMONTHDAY", "").split(",") if v]
    by_day = [d for d in rule.get("BYDAY", "").upper().split(",") if d]
    days: set[int] = set()
    if by_day:
        for item in by_day:
            m = re.fullmatch(r"([+-]?\d+)?(MO|TU|WE|TH|FR|SA|SU)", item)
            hits = [d for d in range(1, last + 1) if dt.date(year, month, d).weekday() == WEEKDAYS[m.group(2)]]
            if m.group(1):
                pos = int(m.group(1))
                index = pos - 1 if pos > 0 else pos
                if pos != 0 and -len(hits) <= index < len(hits):
                    days.add(hits[index])
            else:
                days.update(hits)
        if by_monthday:
            allowed = {d if d > 0 else last + 1 + d for d in by_monthday}
            days &= allowed
    elif by_monthday:
        days = {d if d > 0 else last + 1 + d for d in by_monthday}
        days = {d for d in days if 1 <= d <= last}
    elif fallback_day <= last:
        days = {fallback_day}
    return sorted(days)


def rule_starts(start, rule: dict, stop_after, skip_before: dt.date | None = None, info: dict | None = None):
    """Start values of a rule in order. `start` is a date, or a naive local datetime; values are the
    same kind. Stops once a value is later than `stop_after`.

    With `skip_before` the walk begins at the last period that starts on or before that date instead
    of at the first one, so a rule that began long ago still reaches the window; the caller leaves it
    out for a COUNT rule, whose dates have to be counted from the first. When the walk uses up
    MAX_STEPS periods before `stop_after`, info["cut"] is set."""
    freq = rule["FREQ"].upper()
    interval = int(rule.get("INTERVAL", "1"))
    by_month = {int(v) for v in rule.get("BYMONTH", "").split(",") if v}
    by_day = [d for d in rule.get("BYDAY", "").upper().split(",") if d]
    weekdays = {WEEKDAYS[d[-2:]] for d in by_day}
    by_monthday = [int(v) for v in rule.get("BYMONTHDAY", "").split(",") if v]
    first_date = start.date() if isinstance(start, dt.datetime) else start

    def at(day: dt.date):
        return dt.datetime.combine(day, start.time()) if isinstance(start, dt.datetime) else day

    def too_late(day: dt.date) -> bool:
        return at(day) > stop_after

    def periods_to_skip(length_in_days_or_units: int) -> int:
        return max(0, length_in_days_or_units) // interval * interval

    def cut() -> None:
        if info is not None and steps >= MAX_STEPS:
            info["cut"] = True

    steps = 0
    if freq == "DAILY":
        day = first_date
        if skip_before is not None:
            day += dt.timedelta(days=periods_to_skip((skip_before - first_date).days))
        while not too_late(day) and steps < MAX_STEPS:
            steps += 1
            last = calendar.monthrange(day.year, day.month)[1]
            ok = (not by_month or day.month in by_month) and (not weekdays or day.weekday() in weekdays)
            if ok and by_monthday:
                ok = day.day in {d if d > 0 else last + 1 + d for d in by_monthday}
            if ok:
                yield at(day)
            day += dt.timedelta(days=interval)
        cut()
    elif freq == "WEEKLY":
        week_start = WEEKDAYS.get(rule.get("WKST", "MO").upper(), 0)
        wanted = sorted(weekdays or {first_date.weekday()}, key=lambda w: (w - week_start) % 7)
        back = (first_date.weekday() - week_start) % 7
        monday = first_date - dt.timedelta(days=back) if (first_date - dt.date.min).days >= back else first_date
        if skip_before is not None:
            monday += dt.timedelta(weeks=periods_to_skip((skip_before - monday).days // 7))
        while not too_late(monday) and steps < MAX_STEPS:
            steps += 1
            for weekday in wanted:
                day = monday + dt.timedelta(days=(weekday - week_start) % 7)
                if day < first_date or (by_month and day.month not in by_month):
                    continue
                if too_late(day):
                    return
                yield at(day)
            monday += dt.timedelta(weeks=interval)
        cut()
    elif freq == "MONTHLY":
        year, month = first_date.year, first_date.month
        if skip_before is not None:
            month += periods_to_skip((skip_before.year - year) * 12 + skip_before.month - month)
            year, month = year + (month - 1) // 12, (month - 1) % 12 + 1
        while year <= dt.MAXYEAR and not too_late(dt.date(year, month, 1)) and steps < MAX_STEPS:
            steps += 1
            if not by_month or month in by_month:
                for d in month_days(year, month, rule, first_date.day):
                    day = dt.date(year, month, d)
                    if day < first_date:
                        continue
                    if too_late(day):
                        return
                    yield at(day)
            month += interval
            year, month = year + (month - 1) // 12, (month - 1) % 12 + 1
        cut()
    else:  # YEARLY
        year = first_date.year
        if skip_before is not None:
            year += periods_to_skip(skip_before.year - year)
        months = sorted(by_month) or [first_date.month]
        while year <= dt.MAXYEAR and not too_late(dt.date(year, 1, 1)) and steps < MAX_STEPS:
            steps += 1
            for month in months:
                for d in month_days(year, month, rule, first_date.day):
                    day = dt.date(year, month, d)
                    if day < first_date:
                        continue
                    if too_late(day):
                        return
                    yield at(day)
            year += interval
        cut()


def rule_until(rule: dict, zone, default_zone, all_day: bool):
    """The last allowed start (included), as a date or an aware datetime; None when open-ended."""
    if "UNTIL" not in rule:
        return None
    value, is_date = parse_ics_time(rule["UNTIL"], None, zone or default_zone, [])
    if all_day:
        return value if is_date else value.astimezone(zone or default_zone).date()
    if is_date:
        return dt.datetime.combine(value, dt.time.max).replace(tzinfo=zone or default_zone)
    return value


FIXED_OFFSET_SHOWN = 3       # how many of those events one WARN line names unless --verbose


def fixed_offset_line(events: list, verbose: bool = False) -> list:
    """[] or one WARN line for all the repeating events in the window that are known only by a UTC offset.

    A calendar written in UTC has hundreds of them; a line each buries the warnings that matter.
    """
    if not events:
        return []
    why = "repeated at that fixed offset (an hour off for part of the year where clocks change)"
    if len(events) == 1:
        return [f"a repeating event carries a UTC offset but no zone name, so it is {why}: {ref_of(events[0])}"]
    shown = events if verbose else events[:FIXED_OFFSET_SHOWN]
    more = len(events) - len(shown)
    return [f"{len(events)} repeating events in the window carry a UTC offset but no zone name, so they are {why}: "
            + "; ".join(ref_of(ev) for ev in shown) + (f" (+{more} more; --verbose names every one)" if more else "")]


def fixed_offset_note(ev: dict, default_zone) -> str | None:
    """A repeating event known only by a UTC offset, read where clocks change: say so."""
    start = ev["start"]
    if ev["all_day"] or not isinstance(start.tzinfo, dt.timezone) or default_zone is None:
        return None
    year = start.year
    try:
        winter = dt.datetime(year, 1, 1, 12, tzinfo=default_zone).utcoffset()
        summer = dt.datetime(year, 7, 1, 12, tzinfo=default_zone).utcoffset()
    except (ValueError, OverflowError):
        return None
    if winter == summer:
        return None
    return ("a repeating event carries a UTC offset but no zone name, so it is repeated at that fixed offset "
            "(an hour off for part of the year where clocks change): " + ref_of(ev))


def series_occurrences(ev: dict, window_end, default_zone, window_start=None,
                       notes: list | None = None) -> tuple[list, str | None]:
    """Every (start, end) of a repeating event up to the end of the window, EXDATE applied.
    Second value: why the rule was not expanded (then only the first occurrence is returned).

    With `window_start` (a date for an all-day event, else an aware datetime) a rule without COUNT
    is walked from just before the window instead of from its first date. Things the caller should
    tell the reader (the walk ran out of steps, an EXDATE of the other kind was used) are appended
    to `notes`. For that second case see other_kind_exclusions(): the day is compared on purpose."""
    rule = parse_rrule(ev["rrule"])
    reason = unsupported_reason(rule)
    span = ev.get("exact_span") or ev["end"] - ev["start"]
    if reason:
        return [(ev["start"], ev["end"])], reason
    all_day = ev["all_day"]
    zone = None if all_day else ev["start"].tzinfo
    until = rule_until(rule, zone, default_zone, all_day)
    count = int(rule["COUNT"]) if "COUNT" in rule else None
    local_start = ev["start"] if all_day else ev["start"].replace(tzinfo=None)
    stop_after = window_end if all_day else window_end.astimezone(zone).replace(tzinfo=None)
    skip_before = None
    if window_start is not None and count is None:
        first_wanted = window_start if all_day else window_start.astimezone(zone).replace(tzinfo=None).date()
        try:        # an occurrence that began before the window can still reach into it
            skip_before = first_wanted - abs(span) - 2 * DAY
        except OverflowError:
            skip_before = None
    info: dict = {}
    off_days = other_kind_exclusions(ev, default_zone)
    add = exact_end if ev.get("exact_span") else (lambda moment, length: moment + length)
    out, made, dropped = [], 0, 0
    try:
        for value in rule_starts(local_start, rule, stop_after, skip_before, info):
            begin = value if all_day else value.replace(tzinfo=zone)
            if until is not None and begin > until:
                break
            made += 1                       # an excluded date still uses up one of COUNT
            if instant(begin) in ev["exdates"]:
                pass
            elif off_days and written_day(begin, default_zone) in off_days:
                dropped += 1
            else:
                out.append((begin, add(begin, span)))
            if count is not None and made >= count:
                break
    except OverflowError:                   # the next date is past the last year a date can hold
        pass
    if info.get("cut") and notes is not None:
        notes.append(f"repeat rule stopped after {MAX_STEPS} periods before reaching the end of the window, "
                     f"later dates are not counted: {ref_of(ev)}")
    known = {instant(s) for s, _ in out}
    for extra in ev["rdates"]:
        if isinstance(extra, dt.datetime) == (not all_day) and instant(extra) not in known \
                and instant(extra) not in ev["exdates"]:
            known.add(instant(extra))
            if off_days and written_day(extra, default_zone) in off_days:
                dropped += 1                # EXDATE wins over RDATE, the loose reading included
                continue
            out.append((extra, add(extra, span)))
    if dropped and notes is not None:
        notes.append(mismatch_note(ev, dropped))
    return out, None


# ---------------------------------------------------------------- audit

DEFAULT_RULES = Path(__file__).resolve().parent.parent / "assets" / "calendar-categories.default.json"


def load_rules(path: Path | None) -> dict:
    if path is None:
        return {"categories": [], "default": UNSORTED}

    def bad(what: str) -> InputError:
        return InputError(f"cannot use the category rules {path.name}: {what}. Expected "
                          '{"categories": [{"name": "…", "keywords": ["…"], "calendars": ["…"]}], "default": "其他"}')

    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise InputError(f"cannot read the category rules {path}: {exc.__class__.__name__}")
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise bad(f"the file is not JSON ({str(exc)[:80]})")
    if not isinstance(data, dict):
        raise bad("the top level must be an object")
    if "categories" not in data:
        raise bad('there is no "categories" list')
    if not isinstance(data["categories"], list):
        raise bad('"categories" must be a list')
    rules = {"categories": [], "default": str(data.get("default") or "其他"), "notes": []}
    # A misspelt key ("match" for "keywords") is valid JSON and would quietly send every event to the default
    # category: name it. Keys kept for the person's own remarks are fine.
    remarks = {"about", "note", "notes", "comment"}
    odd = sorted(set(data) - {"categories", "default"} - remarks)
    if odd:
        rules["notes"].append(f"the category rules {path.name} have a key that is not read: {', '.join(odd)} "
                              '(read: "categories", "default")')
    for number, item in enumerate(data["categories"], 1):
        if not isinstance(item, dict) or not str(item.get("name") or "").strip():
            raise bad(f'category {number} has no "name"')
        for field in ("keywords", "calendars"):
            if not isinstance(item.get(field, []), list):
                raise bad(f'"{field}" of category {number} must be a list')
        entry = {
            "name": str(item["name"]).strip(),
            "keywords": [str(k).lower() for k in item.get("keywords", []) if str(k).strip()],
            "calendars": [str(c) for c in item.get("calendars", [])],
        }
        odd = sorted(set(item) - {"name", "keywords", "calendars"} - remarks)
        if odd:
            rules["notes"].append(f"category {number} of the rules {path.name} has a key that is not read: "
                                  f"{', '.join(odd)} (read: \"name\", \"keywords\", \"calendars\")")
        if not entry["keywords"] and not entry["calendars"]:
            rules["notes"].append(f"category {number} of the rules {path.name} has no \"keywords\" and no \"calendars\", "
                                  "so nothing can ever fall in it")
        rules["categories"].append(entry)
    return rules


def category_of(ev: dict, rules: dict) -> str:
    title = ev["title"].lower()
    for cat in rules["categories"]:
        if any(k in title for k in cat["keywords"]) or (ev["calendar"] and ev["calendar"] in cat["calendars"]):
            return cat["name"]
    return rules["default"]


def merged_hours(spans: list) -> float:
    """Hours covered by at least one span: overlapping events are not counted twice here."""
    total, cursor = dt.timedelta(), None
    for begin, end in sorted(spans):
        if cursor is None or begin > cursor:
            total += end - begin
            cursor = end
        elif end > cursor:
            total += end - cursor
            cursor = end
    return total.total_seconds() / 3600


def audit(events: list[dict], start: dt.date, end: dt.date, zone, rules: dict, *,
          all_day_hours: float = 0.0, include_long: bool = False, skip_free: bool = False,
          unreadable: int = 0, warnings: list | None = None, verbose: bool = False) -> dict:
    """Hours per category for [start, end] (local dates, both included)."""
    warnings = list(warnings or [])
    offset_events = []           # repeating events known only by a UTC offset that fall in the window
    win_start = dt.datetime.combine(start, dt.time.min).replace(tzinfo=zone)
    win_end = dt.datetime.combine(end + DAY, dt.time.min).replace(tzinfo=zone)
    win_start_utc, win_end_utc = win_start.astimezone(dt.timezone.utc), win_end.astimezone(dt.timezone.utc)
    last_day = end
    skipped = {"cancelled": 0, "declined": 0, "free": 0, "unreadable": unreadable, "no_duration": 0}

    changes: dict = {}
    series, singles = [], []
    for ev in events:
        if ev["recurrence_id"] is not None:
            changes.setdefault(ev["uid"], {})[instant(ev["recurrence_id"])] = ev
        elif ev["rrule"] or ev["rdates"]:
            series.append(ev)
        else:
            singles.append(ev)

    found = []                          # (event, start, end)
    stats = {"events_read": len(events), "recurring_series": len(series), "occurrences": 0}

    def usable(ev: dict) -> bool:
        if ev["cancelled"]:
            skipped["cancelled"] += 1
        elif ev["declined"]:
            skipped["declined"] += 1
        elif skip_free and ev["free"]:
            skipped["free"] += 1
        else:
            return True
        return False

    for ev in singles:
        if usable(ev):
            found.append((ev, ev["start"], ev["end"]))
    for ev in series:
        if ev["cancelled"] or ev["declined"] or (skip_free and ev["free"]):
            usable(ev)
            continue
        wrong_kind = [r for r in ev["rdates"] if isinstance(r, dt.datetime) == ev["all_day"]]
        if wrong_kind:
            warnings.append(f"RDATE of another kind than the event (a date for a timed event, or the reverse) "
                            f"is left out ({len(wrong_kind)}): {ref_of(ev)}")
        if ev["rrule"]:
            limit = last_day if ev["all_day"] else win_end
            try:
                occurrences, reason = series_occurrences(ev, limit, zone, start if ev["all_day"] else win_start,
                                                         notes=warnings)
            except (ValueError, OverflowError, ArithmeticError, TypeError, KeyError, AttributeError) as exc:
                occurrences, reason = [(ev["start"], ev["end"])], f"{exc.__class__.__name__} while expanding"
            if reason:
                warnings.append(f"repeat rule not expanded ({reason}), counted once: {ref_of(ev)}")
            elif fixed_offset_note(ev, zone) and any(begin < win_end and finish > win_start for begin, finish in occurrences):
                offset_events.append(ev)     # only the ones that show up in the window; said once, below
        else:
            span = ev.get("exact_span") or ev["end"] - ev["start"]
            occurrences, seen, dropped = [], set(), 0
            off_days = other_kind_exclusions(ev, zone)
            add = exact_end if ev.get("exact_span") else (lambda moment, length: moment + length)
            for moment in [ev["start"]] + [r for r in ev["rdates"] if isinstance(r, dt.datetime) == (not ev["all_day"])]:
                key = instant(moment)
                if key in seen or (moment is not ev["start"] and key in ev["exdates"]):
                    continue
                seen.add(key)
                if moment is not ev["start"] and off_days and written_day(moment, zone) in off_days:
                    dropped += 1
                    continue
                occurrences.append((moment, add(moment, span)))
            if dropped:
                warnings.append(mismatch_note(ev, dropped))
        replaced, day_changes = {}, {}
        for key, change in (changes.get(ev["uid"], {}) if ev["uid"] else {}).items():
            moment = change["recurrence_id"]
            if isinstance(moment, dt.datetime) == (not ev["all_day"]):
                replaced[key] = change
                continue
            # Exchange writes the RECURRENCE-ID of an all-day series with a time (…T000000 in a zone). Read by
            # the letter it names no occurrence, so the moved day would be counted twice. It is read as the day.
            day = written_day(moment, zone)
            if ev["all_day"]:
                replaced[day] = change
            else:
                day_changes[day] = change
            warnings.append("RECURRENCE-ID of another kind than its series ("
                            + ("a time on an all-day series" if ev["all_day"] else "a date on a timed series")
                            + ") is read as \"that day\", so the changed occurrence replaces the one on that day: "
                            + ref_of(change))
        # RANGE=THISANDFUTURE: that date and every later one move by the same amount and take the
        # changed length, until the next change of the same kind (RFC 5545 section 3.8.4.4).
        ranged = []
        for key, change in replaced.items():
            if not change["future_change"]:
                continue
            if change["all_day"] != ev["all_day"] or isinstance(key, dt.datetime) == ev["all_day"]:
                warnings.append("a \"this and future\" change of another kind than its series (all-day against "
                                "timed) is read as a change to one date only: " + ref_of(change))
                continue
            ranged.append((key, change))
        ranged.sort(key=lambda pair: pair[0])
        for begin, finish in occurrences:
            key = instant(begin)
            if key in replaced or (day_changes and written_day(begin, zone) in day_changes):
                continue                # the changed copy below stands in for it
            ruling = None
            for moment, change in ranged:
                if moment < key:
                    ruling = change
            if ruling is None:
                found.append((ev, begin, finish))
            elif not (ruling["cancelled"] or ruling["declined"] or (skip_free and ruling["free"])):
                moved = begin + (ruling["start"] - ruling["recurrence_id"])
                found.append((ruling, moved, moved + (ruling["end"] - ruling["start"])))
    for by_moment in changes.values():
        for change in by_moment.values():
            # A changed occurrence whose series is not in the file is still an event of its own.
            if usable(change):
                found.append((change, change["start"], change["end"]))

    hours: dict[str, float] = {}
    counts: dict[str, int] = {}
    all_day_days: dict[str, int] = {}
    long_events = {"count": 0, "hours": 0.0}
    titles: dict[str, list] = {}
    spans = []
    all_day_total = 0.0
    for ev, begin, finish in found:
        cat = category_of(ev, rules)
        if ev["all_day"]:
            first, after = max(begin, start), min(finish, last_day + DAY)
            days = (after - first).days
            if days <= 0:
                continue
            stats["occurrences"] += 1
            all_day_days[cat] = all_day_days.get(cat, 0) + days
            if all_day_hours > 0:
                all_day_total += days * all_day_hours
                hours[cat] = hours.get(cat, 0.0) + days * all_day_hours
                counts[cat] = counts.get(cat, 0) + 1
                row = titles.setdefault(ev["title"] or "(無標題)", [0.0, 0])
                row[0] += days * all_day_hours
                row[1] += 1
            continue
        # Compare and subtract as UTC: two times in the same zone are otherwise compared by their
        # clock faces, which is an hour wrong for an event that spans a daylight-saving change.
        written = (finish.replace(tzinfo=None) - begin.replace(tzinfo=None)
                   if begin.tzinfo is not None and begin.tzinfo == finish.tzinfo else None)
        begin, finish = begin.astimezone(dt.timezone.utc), finish.astimezone(dt.timezone.utc)
        if finish <= begin and written is not None and written > dt.timedelta(0):
            # It starts inside the hour the clocks skip in spring (02:30 to 03:30 on that night):
            # both ends land on the same moment. It was planned with a length, so that length counts.
            finish = begin + written
            warnings.append("an event starts in the hour the clocks skip (daylight saving), so its two ends are "
                            "the same moment; counted with the length it was written with: " + ref_of(ev))
        first, after = max(begin, win_start_utc), min(finish, win_end_utc)
        if finish <= begin:
            if win_start_utc <= begin < win_end_utc:
                skipped["no_duration"] += 1
            continue
        if after <= first:
            continue
        stats["occurrences"] += 1
        spent = (after - first).total_seconds() / 3600
        if finish - begin >= LONG_EVENT and not include_long:
            long_events["count"] += 1
            long_events["hours"] += spent
            continue
        hours[cat] = hours.get(cat, 0.0) + spent
        counts[cat] = counts.get(cat, 0) + 1
        spans.append((first, after))
        row = titles.setdefault(ev["title"] or "(無標題)", [0.0, 0])
        row[0] += spent
        row[1] += 1

    total = sum(hours.values())
    order = [c["name"] for c in rules["categories"]] + [rules["default"]]
    names = [n for n in dict.fromkeys(order) if n in hours] + sorted(set(hours) - set(order))
    table = [{"category": n, "hours": round(hours[n], 2), "count": counts.get(n, 0),
              "share": round(hours[n] / total * 100, 1) if total else 0.0} for n in names]
    table.sort(key=lambda r: -r["hours"])
    return {
        "window": {"start": start.isoformat(), "end": end.isoformat(), "zone": str(zone)},
        "stats": stats, "skipped": skipped,
        "categories": table,
        "total_hours": round(total, 2),
        "timed_hours": round(total - all_day_total, 2),       # distinct_hours is comparable with this one only
        "all_day_hours_total": round(all_day_total, 2),
        "distinct_hours": round(merged_hours(spans), 2),
        "all_day_days": dict(sorted(all_day_days.items(), key=lambda kv: -kv[1])),
        "all_day_hours_each": all_day_hours,
        "long_events": {"count": long_events["count"], "hours": round(long_events["hours"], 2),
                        "counted": include_long},
        "titles": sorted(([t, round(v[0], 2), v[1]] for t, v in titles.items()), key=lambda r: (-r[1], r[0])),
        "rules_given": bool(rules["categories"]),
        "warnings": list(dict.fromkeys(warnings + fixed_offset_line(offset_events, verbose))),
    }


def report_lines(result: dict, titles: int = 0) -> list[str]:
    win, stats, skip = result["window"], result["stats"], result["skipped"]
    lines = [f"WINDOW {win['start']} .. {win['end']} zone={win['zone']}",
             f"EVENTS read={stats['events_read']} recurring_series={stats['recurring_series']} "
             f"occurrences_in_window={stats['occurrences']} skipped_cancelled={skip['cancelled']} "
             f"skipped_declined={skip['declined']} skipped_free={skip['free']} "
             f"no_duration={skip['no_duration']} unreadable={skip['unreadable']}"]
    if result.get("rules_source") == "default":
        lines.append("NOTE 用的是技能附的中性預設分類（--default-categories），未經本人確認：數字只能當初稿，"
                     "分類和本人確認後用 --categories 再跑")
    elif not result["rules_given"]:
        lines.append(f"NOTE 沒有給 --categories，全部歸在「{UNSORTED}」；先用 --titles N --titles-out <本機檔> 看標題，"
                     "分類規則和本人確認後再跑（沒有人可以確認時用 --default-categories，結果會標明未經確認）")
    width = max([8] + [sum(2 if ord(ch) > 0x2E7F else 1 for ch in r["category"]) for r in result["categories"]])
    lines.append("CATEGORY".ljust(width) + "    hours   share  count")
    top = max([r["hours"] for r in result["categories"]] + [0.0])
    for row in result["categories"]:
        pad = width - sum(2 if ord(ch) > 0x2E7F else 1 for ch in row["category"])
        bar = "█" * max(1 if row["hours"] > 0 else 0, int(round(row["hours"] / top * 24))) if top else ""
        lines.append(f"{row['category']}{' ' * pad}  {row['hours']:7.1f}  {row['share']:5.1f}%  {row['count']:5d}  {bar}")
    if result.get("all_day_hours_total"):
        lines.append(f"TOTAL hours={result['total_hours']:.1f} (timed={result['timed_hours']:.1f} "
                     f"all_day={result['all_day_hours_total']:.1f}) distinct_hours={result['distinct_hours']:.1f}"
                     "  (distinct 只看有時間的活動、不含全天：拿它和 timed 比，不要和 hours 比)")
    else:
        lines.append(f"TOTAL hours={result['total_hours']:.1f} distinct_hours={result['distinct_hours']:.1f}"
                     "  (同時段重疊的活動各算一次；distinct 是重疊只算一次的時數)")
    if result["all_day_days"]:
        each = result["all_day_hours_each"]
        how = f"每天算 {each:g} 小時，已加進上表" if each > 0 else "只列天數，沒有算進時數"
        lines.append("ALL_DAY days: " + "  ".join(f"{k}={v}" for k, v in result["all_day_days"].items()) + f"  ({how})")
    long_events = result["long_events"]
    if long_events["count"]:
        how = "已加進上表" if long_events["counted"] else "沒有算進上表；要算就加 --include-long"
        lines.append(f"LONG events={long_events['count']} hours={long_events['hours']:.1f}  (單次 24 小時以上的活動；{how})")
    for note in result["warnings"]:
        lines.append(f"WARN {note}")
    if titles > 0:
        lines.append(f"TITLES top={min(titles, len(result['titles']))}  (標題是私人資料，這段輸出留在本機)")
        for title, spent, count in result["titles"][:titles]:
            lines.append(f"  {spent:7.1f}h  x{count:<4d} {title[:60]}")
    return lines


TEXT_EVENT = re.compile(
    r"""^\s*[-*•]\s*(?P<quote>["“])(?P<title>.*)["”]\s*
        \(\s*Starts?:\s*(?P<start>[^,()\[\]]+?)\s*(?:\[[^\]\n]*\])?\s*,
        \s*Ends?:\s*(?P<end>[^,()\[\]]+?)\s*(?:\[[^\]\n]*\])?\s*\)""", re.IGNORECASE | re.VERBOSE)
TEXT_HEAD_COUNT = re.compile(r"\b(?:retrieved|found)\s+(\d+)\s+events?\b", re.IGNORECASE)
TEXT_CALENDAR = re.compile(r"\bcalendar\s+['\"“‘]([^'\"”’\n]+)['\"”’]", re.IGNORECASE)
TEXT_NONE = re.compile(r"\bno\s+events?\s+found\b|沒有(?:找到)?(?:任何)?活動", re.IGNORECASE)
TEXT_MOMENT = re.compile(r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?$")


def looks_like_event_text(text: str) -> bool:
    return bool(re.search(r"Starts?:", text, re.IGNORECASE)) or bool(TEXT_NONE.search(text)) \
        or bool(TEXT_HEAD_COUNT.search(text))


def read_event_text(text: str) -> list[dict]:
    """Rows in the plain JSON shape from the text list a calendar tool prints, one event per line:
    - "Title" (Starts: 2026-12-31T16:00:00+08:00 [Asia/Taipei; weekday: …], Ends: …) ID: … | Link: …
    An all-day event has dates instead of times. A head line may give the number of events and the calendar
    ("Successfully retrieved 12 events from calendar 'name' …"). InputError when a line that looks like an
    event cannot be read, or the count in the head line is not the number read: a short table that looks
    complete would be worse than no table. Messages never quote a title."""
    rows, unread, announced, calendar_name = [], 0, None, ""
    for line in text.replace("\r\n", "\n").split("\n"):
        if not line.strip():
            continue
        found = TEXT_EVENT.match(line)
        if found and TEXT_MOMENT.match(found.group("start").strip()) and TEXT_MOMENT.match(found.group("end").strip()):
            begin, finish = found.group("start").strip().replace(" ", "T"), found.group("end").strip().replace(" ", "T")
            if ("T" in begin) != ("T" in finish):
                unread += 1
                continue
            row = {"title": found.group("title").strip(), "start": begin, "end": finish}
            status = re.search(r"\bStatus:\s*(\w+)", line[found.end():], re.IGNORECASE)
            if status:
                row["status"] = status.group(1).lower()
            rows.append(row)
            continue
        if re.search(r"Starts?\b|Ends?:", line, re.IGNORECASE) and re.match(r"\s*[-*•]", line):
            unread += 1
            continue
        count = TEXT_HEAD_COUNT.search(line)
        if count:
            announced = int(count.group(1))
        named = TEXT_CALENDAR.search(line)
        if named and not calendar_name:
            calendar_name = named.group(1).strip()
    if unread:
        raise InputError(f"{unread} line(s) look like events but could not be read ({len(rows)} were read); "
                         "nothing is counted from a list that is only partly understood. Save the events as JSON instead")
    if announced is not None and announced != len(rows):
        raise InputError(f"the list says {announced} events but {len(rows)} could be read; save the events as JSON instead")
    for row in rows:
        row["calendar"] = calendar_name
    return rows


def load_events(path: Path, default_zone) -> tuple[list[dict], int, list]:
    warnings: list = []
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise InputError(f"cannot read {path}: {exc.__class__.__name__}")
    if "BEGIN:VCALENDAR" in text[:4000].upper() or path.suffix.lower() == ".ics":
        events, unreadable = read_ics(text, default_zone, warnings)
    else:
        try:
            data = json.loads(text)
        except ValueError:
            if not looks_like_event_text(text):
                raise InputError(f"{path.name} is neither an iCalendar file, JSON, nor a calendar tool's text list")
            data = read_event_text(text)
        events, unreadable = read_json(data, default_zone, warnings)
        link_json_series(events)
    return events, unreadable, warnings


UNNAMED = "(未命名)"
CONFIG_ENV = "CALENDAR_AUDIT_CONFIG"


def config_path() -> Path:
    import os
    return Path(os.environ.get(CONFIG_ENV) or Path.home() / ".config" / "agent-tools" / "calendar-audit.json").expanduser()


def saved_mine() -> tuple[list[str], str | None]:
    """Calendar names the person said are their own, from the private setting file
    ({"mine": ["…", "…"]}), and a note when the file is there but cannot be used."""
    path = config_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        names = [str(n) for n in data["mine"] if str(n).strip()]
        return names, None
    except FileNotFoundError:
        return [], None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [], f"the setting file {path.name} cannot be used ({exc.__class__.__name__}); read as not set"


def calendar_row(name: str, result: dict, mine) -> dict:
    return {"calendar": name, "mine": mine, "total_hours": result["total_hours"],
            "distinct_hours": result["distinct_hours"], "occurrences": result["stats"]["occurrences"],
            "all_day_days": sum(result["all_day_days"].values()), "long_events": result["long_events"]["count"]}


def by_calendar_lines(rows: list[dict]) -> list[str]:
    width = max([8] + [sum(2 if ord(ch) > 0x2E7F else 1 for ch in r["calendar"]) for r in rows])
    lines = [f"BY_CALENDAR {len(rows)}  (每一本各自的數字；mine=no 的沒有算進上面的表)"]
    for r in rows:
        pad = width - sum(2 if ord(ch) > 0x2E7F else 1 for ch in r["calendar"])
        mine = {True: "yes", False: "no", None: "unset"}[r["mine"]]
        lines.append(f"  {r['calendar']}{' ' * pad}  mine={mine}  hours={r['total_hours']:.1f} distinct={r['distinct_hours']:.1f} "
                     f"count={r['occurrences']} all_day_days={r['all_day_days']} long={r['long_events']}")
    return lines


def local_date(text: str) -> dt.date:
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog="Reads the files only; no calendar service is contacted.")
    ap.add_argument("files", nargs="+", metavar="FILE",
                    help="exported .ics, a JSON file of events, or a calendar tool's text list; NAME=FILE names "
                         "the calendar of a file that does not carry a name")
    ap.add_argument("--start", type=local_date)
    ap.add_argument("--end", type=local_date)
    ap.add_argument("--zone", default="Asia/Taipei")
    ap.add_argument("--categories", help="JSON file with the category rules")
    ap.add_argument("--default-categories", action="store_true",
                    help="use the neutral rules shipped with the skill; the result is marked as not confirmed")
    ap.add_argument("--mine", action="append", default=[], metavar="CALENDAR",
                    help="a calendar that is the person's own (repeat for more); only these are added up")
    ap.add_argument("--list-calendars", action="store_true", help="print the calendar names and event counts, then stop")
    ap.add_argument("--titles", type=int, default=0, metavar="N")
    ap.add_argument("--titles-out", metavar="FILE", help="write the --titles list to this file instead of printing it")
    ap.add_argument("--all-day-hours", type=float, default=0.0, metavar="H")
    ap.add_argument("--include-long", action="store_true")
    ap.add_argument("--skip-free", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--verbose", action="store_true",
                    help="name every repeating event that carries only a UTC offset (default: a count and the first few)")
    args = ap.parse_args(argv)
    REF_TITLES.clear()

    zone = zone_of(args.zone, None)
    if zone is None:
        print(f"ERROR unknown time zone: {args.zone}", file=sys.stderr)
        return 2
    end = args.end or dt.datetime.now(zone).date()
    start = args.start or end - dt.timedelta(days=364)
    if start > end:
        print("ERROR --start is after --end", file=sys.stderr)
        return 2
    if args.all_day_hours < 0 or args.all_day_hours > 24:
        print("ERROR --all-day-hours must be between 0 and 24", file=sys.stderr)
        return 2
    if args.default_categories and args.categories:
        print("ERROR give --categories or --default-categories, not both", file=sys.stderr)
        return 2
    events, unreadable_by, warnings, names_seen = [], {}, [], []
    try:
        for spec in args.files:
            label, path = "", Path(spec).expanduser()
            if "=" in spec and not path.exists():
                label, _, rest = spec.partition("=")
                label, path = label.strip(), Path(rest).expanduser()
            got, unreadable, notes = load_events(path, zone)
            for ev in got:
                ev["calendar"] = ev["calendar"] or label or (UNNAMED if len(args.files) == 1 else path.stem)
            events += got
            warnings += notes
            unreadable_by[path.name] = unreadable
            if not got and label:
                names_seen.append(label)
        rules_path = DEFAULT_RULES if args.default_categories else (Path(args.categories).expanduser() if args.categories else None)
        rules = load_rules(rules_path)
        warnings.extend(rules.get("notes", []))
    except InputError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    unreadable = sum(unreadable_by.values())
    if not events:
        print(f"ERROR no readable event in {', '.join(unreadable_by)} (unreadable={unreadable})", file=sys.stderr)
        return 1
    calendars: dict[str, list] = {}
    for ev in events:
        calendars.setdefault(ev["calendar"], []).append(ev)
    if args.list_calendars:
        print(f"CALENDARS {len(calendars)}  (只有名稱與筆數；請本人指出哪幾本算自己的，用 --mine 或設定檔 {config_path()})")
        for name, rows in sorted(calendars.items(), key=lambda kv: -len(kv[1])):
            print(f"  {name}  events={len(rows)}")
        return 0

    mine, source = list(dict.fromkeys(args.mine)), "--mine"
    if mine:
        unknown = [n for n in mine if n not in calendars]
        if unknown:
            print(f"ERROR --mine names a calendar that is not in the input: {', '.join(unknown)} "
                  f"(there: {', '.join(calendars)})", file=sys.stderr)
            return 2
    else:
        saved, problem = saved_mine()
        if problem:
            warnings.append(problem)
        mine, source = [n for n in saved if n in calendars], "設定檔"
        if saved and not mine:
            warnings.append("the setting file names calendars that are not in this input; read as not set")

    def run(rows: list, notes: list, count_unreadable: bool = True) -> dict:
        result = audit(rows, start, end, zone, rules, all_day_hours=args.all_day_hours, include_long=args.include_long,
                       skip_free=args.skip_free, unreadable=unreadable if count_unreadable else 0, warnings=notes,
                       verbose=args.verbose)
        result["rules_source"] = "default" if args.default_categories else ("file" if args.categories else None)
        return result

    each = {name: run(rows, [], False) for name, rows in calendars.items()}
    combined = bool(mine) or len(calendars) == 1
    if combined:
        chosen = mine or list(calendars)
        main_result = run([ev for name in chosen for ev in calendars[name]], warnings)
        rows = [calendar_row(name, each[name], (name in mine) if mine else None) for name in calendars]
    else:
        rows = [calendar_row(name, each[name], None) for name in calendars]
    rows.sort(key=lambda r: (r["mine"] is False, -r["total_hours"]))
    note_unset = (f"這份資料有 {len(calendars)} 本行事曆，沒有指定哪幾本是自己的：下面分本列出，不加總成一個數字"
                  "（加在一起回答「我的時間去哪了」會把別人的行程算進來）。請本人指定後用 --mine <名稱> 再跑，"
                  f"或存進設定檔 {config_path()}")

    title_path = Path(args.titles_out).expanduser() if args.titles_out else None
    shown_titles = 0 if title_path is not None else args.titles
    title_blocks: list[str] = []

    def keep_titles(name: str, result: dict) -> None:
        if args.titles <= 0:
            return
        title_blocks.append(f"# {name}")
        title_blocks.extend(f"{spent:7.1f}h  x{count:<4d} {title}" for title, spent, count in result["titles"][:args.titles])

    if args.json:
        def trimmed(result: dict) -> dict:
            return dict(result, titles=result["titles"][:shown_titles] if shown_titles > 0 else [])
        if combined:
            out = dict(trimmed(main_result), combined=True, mine=mine or None, by_calendar=rows)
            keep_titles("+".join(mine) if mine else next(iter(calendars)), main_result)
        else:
            out = {"combined": False, "total_hours": None, "note": note_unset, "warnings": list(dict.fromkeys(warnings)),
                   "by_calendar": [dict(row, result=trimmed(each[row["calendar"]])) for row in rows]}
            for row in rows:
                keep_titles(row["calendar"], each[row["calendar"]])
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        lines: list[str] = []
        if combined:
            if mine:
                lines.append(f"MINE calendars={','.join(mine)}  (來源：{source}；只有這幾本算進下面的表，其餘在 BY_CALENDAR)")
            lines += report_lines(main_result, shown_titles)
            keep_titles("+".join(mine) if mine else next(iter(calendars)), main_result)
            lines += by_calendar_lines(rows)
        else:
            lines.append("NOTE " + note_unset)
            for row in rows:
                lines.append(f"=== CALENDAR {row['calendar']} ===")
                lines += report_lines(each[row["calendar"]], shown_titles)
                keep_titles(row["calendar"], each[row["calendar"]])
            lines += [f"WARN {note}" for note in dict.fromkeys(warnings)]
            if unreadable:
                lines.append(f"WARN unreadable={unreadable} event(s) in the input could not be read")
            lines += by_calendar_lines(rows)
        print("\n".join(lines))
    if title_path is not None:
        import os
        try:
            fd = os.open(str(title_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            every = list(warnings) + [w for result in each.values() for w in result["warnings"]]
            named = {key: title for key, title in REF_TITLES.items() if any(key in w for w in every)}
            if named:
                title_blocks.append("# WARN 行裡的代號對應的標題")
                title_blocks.extend(f"{key}  {title or '(無標題)'}" for key, title in named.items())
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write("\n".join(title_blocks) + "\n")
            os.chmod(str(title_path), 0o600)
        except OSError as exc:
            print(f"ERROR cannot write {title_path}: {exc.__class__.__name__}", file=sys.stderr)
            return 2
        print(f"TITLES written to {title_path}  (標題是私人資料：這個檔留在本機，看完移到垃圾桶；沒有印在這裡)",
              file=sys.stderr if args.json else sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_CALENDAR_AUDIT_PY_C08429E243

# agent-weekly-review/scripts/collect_weekly_signals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F'
#!/usr/bin/env python3
"""Collect read-only signals for a weekly agent-collaboration review.

Counts what can be counted so the review spends its judgement on what cannot: repository
activity, handoff freshness, cockpit updates, new pitfall notes, repeated pitfalls, the
skills description budget, the size of the always-loaded rules, scheduled jobs on this
computer that are overdue (schedule_health.py), what the scheduled jobs logged about their own
runs (SCHEDULE_RUNS, schedule_runlog.py), where keys sit (SECRETS_LOCATION,
secrets_location_check.py), and whether the newest local snapshot of the
sync root is recent and restores (SNAPSHOT, from cross-device-sync's verify-data-snapshot.py).
It never writes, moves or deletes anything of the user's; the snapshot check copies a few
files into its own temporary folder and removes it.
It also reads each project's REVISIONS.md (the per-film revision table the video skills keep:
one row per version with the number of comments received) and prints VIDEO_REVISIONS when a
film got a new row inside the window: how many films, versions per film and comments per
version. Only the fixed places a film folder can be are looked at (the project root and
100_Todo/drafts, projects, archive); no file found prints nothing, and a file that cannot be
read is listed as skipped without stopping the rest.
STALLED lists repos whose HANDOFF.md still names a next action while the last commit is four or
more weeks old (--stalled-weeks). MONTHLY says whether last month has weekly reports but no
`YYYY-MM_月復盤.md` beside them yet, and in January YEARLY says the same for `YYYY_年度復盤.md`.
With --security-checkup, DEPLOYED lists the projects that hold a deploy config file or declare
a deploy target in their AGENTS.md, for the online-service part of the monthly checkup.

Usage:
  collect_weekly_signals.py --projects-root DIR --sync-root DIR [--vault DIR]
                            [--days 7] [--trend CSV] [--transcripts] [--json]
                            [--security-checkup] [--key-scan-days 30] [--key-scan-detail]
                            [--key-scan-seconds 600] [--key-scan-max-mb 2048] [--home DIR]
                            [--snapshot-root DIR] [--stalled-weeks 4] [--monthly-checks]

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
               simple check in this file run, marked source=simple. DEPLOYED is a list of
               clues (config files up to two folders deep, AGENTS.md lines), not proof that
               a project is live; a folder that cannot be read is listed as skipped.
Always lists Claude Code's native auto-memory folders (~/.claude/projects/*/memory, plus
the folder named by autoMemoryDirectory in ~/.claude/settings.json when set) that
hold notes, since those stay outside the shared memory layer, and counts what sits in
AntiGravity's native memory spots (~/.gemini/config/memory.txt and
~/.gemini/antigravity/knowledge/, lock files ignored). Counts only; nothing is read aloud.

--monthly-checks  print SYSTEM_BACKUP (system_backup_check.py: is a system backup set up and how old
               is the newest one) even when MONTHLY is not due; it is printed anyway when it is.
--transcripts  also prints REDFLAG_WORDS (redflag_count.py): how often the agents' replies in the
               window used a wording that means "not verified yet". Counts only.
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
import redflag_count  # noqa: E402
import schedule_runlog  # noqa: E402
import secrets_location_check  # noqa: E402
import system_backup_check  # noqa: E402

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


# Where a film's REVISIONS.md can sit inside one project; fixed depths, never a walk of the whole tree.
REVISION_PLACES = ("REVISIONS.md", "100_Todo/drafts/*/REVISIONS.md", "100_Todo/projects/*/REVISIONS.md",
                   "100_Todo/projects/*/*/REVISIONS.md", "100_Todo/archive/*/*/REVISIONS.md")
REVISION_DATE = re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})")
REVISION_PILOT = re.compile(r"樣片|小樣|試片|pilot", re.I)
REVISION_LEADING = re.compile(r"\s*(\d+)(?![\d/.:\-])\s*(.?)")
REVISION_COUNTED = re.compile(r"(?<![\d/.:\-])(\d+)\s*條")


def revision_count(cell: str) -> int | None:
    """How many comments a cell states. A number at the start of the cell that stands alone ("3",
    "5 條", "3（含 1 條重複）") wins; otherwise the number before 條 ("12/28 收到 3 條" is 3, not 12);
    otherwise a number at the start with some other unit ("3 則"). A date or time is never a count."""
    lead = REVISION_LEADING.match(cell)
    if lead and (lead.group(2) == "條" or not lead.group(2).isalpha()):
        return int(lead.group(1))
    counted = REVISION_COUNTED.search(cell)
    if counted:
        return int(counted.group(1))
    return int(lead.group(1)) if lead else None


CHINESE_DIGITS = {"一": 1, "二": 2, "兩": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
REVISION_V = re.compile(r"(?<![A-Za-z])[vV]\s*(\d+)")
REVISION_NTH = re.compile(r"第?\s*(\d+|[一二兩三四五六七八九十]+)\s*版")
REVISION_ANY_DATE = re.compile(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}|(?<!\d)\d{1,2}[/.]\d{1,2}(?!\d)|\d{1,2}:\d{2}")


def chinese_number(word: str) -> int | None:
    """一 to 九十九 as a number; None for anything else."""
    if word.isdigit():
        return int(word)
    tens, _, ones = word.partition("十") if "十" in word else ("", "", word)
    if "十" in word:
        if (tens and tens not in CHINESE_DIGITS) or (ones and ones not in CHINESE_DIGITS):
            return None
        return (CHINESE_DIGITS.get(tens, 1)) * 10 + CHINESE_DIGITS.get(ones, 0)
    return CHINESE_DIGITS.get(word)


def revision_version(cell: str) -> int | None:
    """Which version a 版次 cell names: "v2", "第 2 版", "第二版", or a bare number. A date or a time
    written in the same cell ("2026-12-29 v2", "12/30 第三版") is never the version; "v1.2" is 1."""
    m = REVISION_V.search(cell)
    if m:
        return int(m.group(1))
    m = REVISION_NTH.search(cell)
    if m and chinese_number(m.group(1)) is not None:
        return chinese_number(m.group(1))
    m = re.search(r"(?<![\d/.:\-])\d+", REVISION_ANY_DATE.sub(" ", cell))
    return int(m.group()) if m else None


def revision_rows(text: str) -> list[dict] | None:
    """Rows of the fixed table (日期 | 版次 | 收到幾條意見 | 改了幾條 | …). Columns are found by their
    header names, so an added column or another order still reads. None when there is no such table.
    A table ends at the first line that is not a table row; rows of any other table in the file are
    not versions, and a second table is read only when it has the same header names."""
    where, rows, seen = None, [], False
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            where = None
            continue
        cells = [c.strip().strip("*_ ") for c in line.strip("|").split("|")]
        if where is None:
            found = {key: next((i for i, c in enumerate(cells) if any(word in c for word in words)), None)
                     for key, words in (("date", ("日期",)), ("version", ("版次", "第幾版")),
                                        ("comments", ("意見",)), ("fixed", ("改了",)))}
            if found["version"] is not None and found["comments"] is not None:
                where, seen = found, True
            continue
        if set(line) <= set("|-: "):
            continue

        def cell(key: str) -> str:
            i = where[key]
            return cells[i] if i is not None and i < len(cells) else ""

        day = None
        m = REVISION_DATE.search(cell("date"))
        if m:
            try:
                day = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                day = None
        pilot = bool(REVISION_PILOT.search(cell("version")))
        version = None if pilot else revision_version(cell("version"))
        if not pilot and version is None:
            continue                       # a note row, not a version
        rows.append({"date": day, "pilot": pilot, "version": version,
                     "comments": revision_count(cell("comments")), "fixed": revision_count(cell("fixed"))})
    return rows if seen else None


def video_revisions(projects_root: Path, since_date: dt.date, today: dt.date | None = None) -> dict:
    """Films whose REVISIONS.md got a row dated inside the window. Counts are for the whole film so far:
    versions (rows that are not pilots), comments (sum over the version rows that give a number)."""
    today = today or dt.date.today()
    films, skipped = [], []
    try:
        projects = sorted(p for p in projects_root.iterdir() if p.is_dir() and not p.name.startswith("."))
    except OSError as exc:
        return {"films": [], "skipped": [f"{projects_root.name}: {type(exc).__name__}"], "avg_versions": None,
                "avg_comments_per_version": None}
    for project in projects:
        try:
            found = sorted({f for place in REVISION_PLACES for f in project.glob(place) if f.is_file()})
        except OSError as exc:
            skipped.append(f"{project.name}: {type(exc).__name__}")
            continue
        for f in found:
            name = f"{project.name}/{f.parent.relative_to(project).as_posix()}".rstrip("/.")
            try:
                rows = revision_rows(f.read_text(encoding="utf-8-sig"))
                touched = dt.date.fromtimestamp(f.stat().st_mtime) >= since_date
            except (OSError, UnicodeError, ValueError) as exc:
                skipped.append(f"{name}: {type(exc).__name__}")
                continue
            if rows is None:
                if touched:
                    skipped.append(f"{name}: 找不到「版次」與「意見」欄的表")
                continue
            if not any(r["date"] and since_date <= r["date"] <= today for r in rows):
                continue
            versions = [r for r in rows if not r["pilot"]]
            counted = [r["comments"] for r in versions if r["comments"] is not None]
            dates = [r["date"] for r in rows if r["date"]]
            films.append({
                "film": name,
                "versions": max([len(versions)] + [r["version"] for r in versions]),
                "pilots": sum(r["pilot"] for r in rows),
                "comments": sum(counted),
                "versions_with_comments": len(counted),
                "last": max(dates).isoformat() if dates else None,
            })
    with_counts = sum(f["versions_with_comments"] for f in films)
    return {
        "films": films,
        "skipped": skipped,
        "avg_versions": round(sum(f["versions"] for f in films) / len(films), 1) if films else None,
        "avg_comments_per_version": round(sum(f["comments"] for f in films) / with_counts, 1) if with_counts else None,
    }


def video_revision_lines(vr: dict) -> list[str]:
    """Nothing at all when there is no film and nothing was skipped."""
    if not vr["films"] and not vr["skipped"]:
        return []
    per = "n/a" if vr["avg_comments_per_version"] is None else vr["avg_comments_per_version"]
    lines = [f"VIDEO_REVISIONS films={len(vr['films'])} avg_versions={vr['avg_versions'] if vr['films'] else 'n/a'} "
             f"avg_comments_per_version={per}  (影片修改：窗內有新版次的片；數字是該片到目前為止的累計，來源是各專案的 REVISIONS.md)"]
    lines += [f"  {f['film']}: versions={f['versions']} comments={f['comments']} pilots={f['pilots']} last={f['last']}"
              for f in vr["films"]]
    lines += [f"  skipped: {item}" for item in vr["skipped"]]
    return lines


def safe_video_revisions(projects_root: Path, since_date: dt.date, today: dt.date) -> dict:
    """The rest of the collection must not stop for this optional number."""
    try:
        return video_revisions(projects_root, since_date, today)
    except Exception as exc:  # noqa: BLE001 - optional signal; report it and carry on
        return {"films": [], "skipped": [f"video_revisions: {type(exc).__name__}"], "avg_versions": None,
                "avg_comments_per_version": None}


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


def snapshot_health(sync_root: Path, home: Path | None = None, dest_root: Path | None = None,
                    verify_script: Path | None = None, timeout: int = 180) -> dict:
    """Newest local snapshot of the sync root: its date, and whether a sample restores.

    Runs cross-device-sync's verify-data-snapshot.py (it owns the rules: age limit, which files,
    what counts as a failure) and passes on its VERIFY line: "ok", "fail", or "unverified" (the
    snapshot is there and nothing failed, but not one sampled file still matched its source, so
    no content was compared). Whatever goes wrong here (script missing, crash, timeout, a line
    that cannot be read) becomes state "unknown" with a reason, so the weekly collection never
    stops because of this check. Neither "unverified" nor "unknown" is "ok".
    """
    script = verify_script or sync_root / "skills" / "cross-device-sync" / "scripts" / "verify-data-snapshot.py"
    out = {"state": "unknown", "snapshot": "none", "age_days": None, "sampled": 0, "failed": 0,
           "reason": "", "details": []}
    if dest_root is None and home is not None:
        dest_root = home / ".local" / "share" / "agent-tools" / "snapshots" / "codex_symlink"
    if not script.is_file():
        out["reason"] = "verify-data-snapshot.py not found"
        return out
    cmd = [sys.executable, str(script), "--sync-root", str(sync_root)]
    if dest_root is not None:
        cmd += ["--dest-root", str(dest_root)]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        out["reason"] = f"restore check did not finish in {timeout} seconds"
        return out
    except (OSError, subprocess.SubprocessError) as err:
        out["reason"] = f"restore check could not start ({err.__class__.__name__})"
        return out
    line = next((ln for ln in reversed(run.stdout.splitlines()) if ln.startswith("VERIFY ")), None)
    fields = dict(part.split("=", 1) for part in line.split()[1:] if "=" in part) if line else {}
    if fields.get("result") not in ("ok", "fail", "unverified") or run.returncode not in (0, 1):
        out["reason"] = f"restore check gave no readable result (exit {run.returncode})"
        return out
    try:
        out.update(age_days=int(fields["age_days"]), sampled=int(fields["sampled"]), failed=int(fields["failed"]))
    except (KeyError, ValueError):
        out["reason"] = "restore check gave no readable result (numbers missing)"
        return out
    out["snapshot"] = fields.get("snapshot", "none")
    # The reason may be several words: it runs to the end of the line, or to the next name=value.
    said = re.search(r"\sreason=(.*?)(?=\s+\w+=|$)", line)
    out["reason"] = said.group(1).strip() if said else ""
    out["details"] = [ln.strip() for ln in run.stdout.splitlines() if ln.strip().startswith("FAIL ")][:10]
    # "ok" has to be said three ways at once: the word, no failed file, exit 0 (the script exits 1
    # for anything else). A line that says ok while the other two disagree is not a pass.
    said_ok, clean_exit = fields["result"] == "ok", run.returncode == 0
    if said_ok != clean_exit or (said_ok and out["failed"] != 0):
        out["reason"] = (f"restore check contradicts itself (result={fields['result']} failed={out['failed']} "
                         f"exit {run.returncode})")
        return out
    out["state"] = fields["result"]
    return out


def snapshot_report_lines(snap: dict) -> list[str]:
    age = "unknown" if snap["age_days"] is None or snap["snapshot"] == "none" else snap["age_days"]
    head = (f"SNAPSHOT latest={snap['snapshot']} age_days={age} restore={snap['state']} "
            f"sampled={snap['sampled']} failed={snap['failed']}")
    if snap["reason"]:
        head += f" reason={snap['reason'].replace(' ', '_')}"
    note = {"ok": "最新快照在期限內，抽樣還原與來源相符",
            "fail": "快照太舊、沒有快照或還原不符；列進待拍板，不等下一輪",
            "unverified": "快照在、沒有檔案出錯，但抽到的檔都改過或已不在來源，沒有一個比對到內容；"
                          "不算正常也不算壞掉，用 --verify --sample 加大抽樣再跑，或先做一份新快照",
            "unknown": "檢查本身沒跑成，不能當成正常；手動跑一次 --verify"}[snap["state"]]
    return [f"{head}  ({note})"] + [f"      ! {line}" for line in snap["details"]]


HANDOFF_NEXT = ("next actions", "next action", "下一步")
# A line that says nothing is left: the word alone, with closing punctuation, or followed only by
# a note in brackets ("無（等使用者回覆）"). Words after a comma or colon are something to do
# ("沒有，但要追 X 的回信", "none, but re-run the audit"), so such a line is an item.
NOTHING_LEFT = re.compile(r"^(?:無|没有|沒有|暫無|none|n/?a|nothing|-+|—+)\s*(?:[（(][^（）()]*[）)])?[。.，,：:；;、\s]*$", re.I)
DONE_ITEM = re.compile(r"^(?:\[[xX]\]|~~.*~~[。.\s]*$)")
STALLED_WEEKS = 4


def is_next_action_heading(title: str) -> bool:
    """A heading that begins with Next action or 下一步: "Next action（下一步）", "Next action:",
    "Next action (2026-10-01)", "下一步 / Next action". One that only mentions it later is not."""
    title = title.strip().strip("*`_ ").lower()
    for word in HANDOFF_NEXT:
        if title.startswith(word):
            rest = title[len(word):]
            return not rest or not (rest[0].isascii() and rest[0].isalnum())
    return False


def next_action_items(text: str) -> int:
    """Non-empty lines under the handoff's Next action heading; 0 when the section is missing,
    empty or only says there is nothing (see NOTHING_LEFT: "無", "none.", "無（等回覆）"; "沒有，但要追
    X 的回信" is an item). A line of text with --- under it is a heading only when a blank line or
    the start of the file comes before it; inside a list it is a note followed by a rule, and the
    section goes on. Lines that are ticked off ("- [x] …") or struck through
    do not count, nor do the fence lines of a code block; a "#" line inside a code block is not
    a heading."""
    lines, grab, level, fenced = [], False, 0, None
    rows = text.splitlines()
    for at, line in enumerate(rows):
        fence = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if fence:
            if fenced is None:
                fenced = fence.group(1)[0]
            elif fence.group(1)[0] == fenced:
                fenced = None
            continue
        if fenced is None:
            m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            under = rows[at + 1].strip() if at + 1 < len(rows) else ""
            dashed_ok = under.startswith("=") or at == 0 or not rows[at - 1].strip()
            if (not m and line.strip() and re.fullmatch(r"=+|-{2,}", under) and dashed_ok
                    and not line.lstrip().startswith(("-", "*", "+", "|", ">"))):
                m = re.match(r"^()(.*)$", line.strip())           # a heading underlined with === or ---
                depth = 1 if under.startswith("=") else 2
            elif m:
                depth = len(m.group(1))
            if m:
                if grab and depth <= level:
                    break
                if not grab and is_next_action_heading(m.group(2)):
                    grab, level = True, depth
                continue
            if at and re.fullmatch(r"=+|-{2,}", line.strip()) and rows[at - 1].strip():
                continue                                          # the underline itself, or a rule under a note
        if grab and line.strip():
            lines.append(line.strip().lstrip("-*+ ").strip())
    return len([l for l in lines if l and not NOTHING_LEFT.match(l) and not DONE_ITEM.match(l)])


def stalled_repos(projects_root: Path, today: dt.date, weeks: int = STALLED_WEEKS) -> dict:
    """Repos whose HANDOFF.md still lists a next action but whose last commit is `weeks` or more
    weeks old: started and left. Read-only; one repo that cannot be read is listed as skipped."""
    rows, skipped = [], []
    try:
        repos = sorted(p for p in projects_root.iterdir() if (p / ".git").exists())
    except OSError as exc:
        return {"weeks": weeks, "repos": [], "skipped": [f"{projects_root.name}: {type(exc).__name__}"]}
    for repo in repos:
        try:
            handoff = repo / "HANDOFF.md"
            if not handoff.is_file():
                continue
            items = next_action_items(handoff.read_text(encoding="utf-8", errors="ignore"))
            if not items:
                continue
            last = git(repo, "log", "-1", "--date=short", "--pretty=format:%cd").strip()
            if not last:
                continue                    # no commit yet, or git could not read it: nothing to date
            idle = (today - dt.date.fromisoformat(last)).days
            if idle >= weeks * 7:
                rows.append({"repo": repo.name, "last_commit": last, "idle_weeks": idle // 7, "next_actions": items,
                             "dirty": bool(git(repo, "status", "--porcelain").strip())})
        except (OSError, ValueError) as exc:
            skipped.append(f"{repo.name}: {type(exc).__name__}")
    rows.sort(key=lambda r: (-r["idle_weeks"], r["repo"]))
    return {"weeks": weeks, "repos": rows, "skipped": skipped}


def safe_stalled_repos(projects_root: Path, today: dt.date, weeks: int = STALLED_WEEKS) -> dict:
    try:
        return stalled_repos(projects_root, today, weeks)
    except Exception as exc:  # noqa: BLE001 - optional signal; report it and carry on
        return {"weeks": weeks, "repos": [], "skipped": [f"stalled_repos: {type(exc).__name__}"]}


def stalled_lines(st: dict) -> list[str]:
    lines = [f"STALLED weeks={st['weeks']} repos={len(st['repos'])}"
             f"  (HANDOFF 還列著下一步、但最後一次 commit 已經 {st['weeks']} 週以上的 repo；問要收掉還是排進下週)"]
    for r in st["repos"]:
        flag = " [未提交變更]" if r["dirty"] else ""
        lines.append(f"  {r['repo']}: last_commit={r['last_commit']} idle_weeks={r['idle_weeks']} "
                     f"next_actions={r['next_actions']}{flag}")
    lines += [f"  skipped: {item}" for item in st["skipped"]]
    return lines


REPORT_WEEK = re.compile(r"^(\d{4})-W(\d{2})$")


def report_month(stem: str) -> tuple[int, int] | None:
    """(year, month) a weekly report file belongs to: the month of that ISO week's Sunday, the
    day the report is normally written. None for a name that is not YYYY-Www."""
    m = REPORT_WEEK.match(stem)
    if not m:
        return None
    try:
        day = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 7)
    except ValueError:
        return None
    return day.year, day.month


def monthly_review(report_dir: Path | None, today: dt.date) -> dict:
    """Whether last month's review is still to be written, and whether the yearly one is.

    The monthly review is a file `YYYY-MM_月復盤.md` next to the weekly reports; the yearly one
    is `YYYY_年度復盤.md`. Last month is due when it has weekly reports and no such file; with no
    weekly report there is nothing to add up, so it is not due and the reason says so. The yearly
    review is looked at only in January, for the year that just ended. `due` is None when there
    is no report folder to read.
    """
    first = today.replace(day=1)
    last_month_end = first - dt.timedelta(days=1)
    year, month = last_month_end.year, last_month_end.month
    label = f"{year:04d}-{month:02d}"
    out = {"due": None, "month": label, "reports": [], "file": None, "reason": "no-report-folder",
           "yearly_due": None, "year": year if today.month == 1 else None, "yearly_file": None,
           "monthly_files": [], "followup": None, "missing_weeks": [], "reports_began": None}
    if report_dir is None or not report_dir.is_dir():
        return out
    try:
        names = sorted(p.name for p in report_dir.iterdir() if p.is_file())
    except OSError:
        out["reason"] = "report-folder-unreadable"
        return out
    out["reports"] = [n for n in names if n.endswith(".md") and report_month(n[:-3]) == (year, month)]
    # What the last week of the month proposed is answered in the first report of the month after it.
    out["followup"] = next((n for n in names if n.endswith(".md") and report_month(n[:-3]) == (today.year, today.month)), None)
    have, day = {n[:-3] for n in out["reports"]}, dt.date(year, month, 1)
    # A week counts as missing only from the week the reports began: someone who started in the third
    # week of the month did not skip the first two.
    sundays = []
    for n in names:
        m = REPORT_WEEK.match(n[:-3]) if n.endswith(".md") else None
        if m:
            try:
                sundays.append(dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 7))
            except ValueError:
                pass
    if sundays and min(sundays) > day:
        day = min(sundays)
        out["reports_began"] = day.strftime("%G-W%V")
    while day <= last_month_end:
        week = day.strftime("%G-W%V")
        if day.weekday() == 6 and week not in have:
            out["missing_weeks"].append(week)
        day += dt.timedelta(days=1)
    done = f"{label}_月復盤.md"
    if done in names:
        out.update(due=False, file=done, reason="done")
    elif not out["reports"]:
        out.update(due=False, reason="no-weekly-reports")
    else:
        out.update(due=True, reason="not-written")
    if today.month == 1:
        yearly = f"{year:04d}_年度復盤.md"
        out["monthly_files"] = [n for n in names if re.match(rf"^{year:04d}-\d{{2}}_月復盤\.md$", n)]
        if yearly in names:
            out.update(yearly_due=False, yearly_file=yearly)
        else:
            out["yearly_due"] = bool(out["monthly_files"] or
                                     any((report_month(n[:-3]) or (0, 0))[0] == year for n in names if n.endswith(".md")))
    return out


def monthly_lines(mr: dict) -> list[str]:
    due = {True: "yes", False: "no", None: "unknown"}[mr["due"]]
    note = {"not-written": "上個月有週報、還沒有月復盤；這份週報後面加做〈月復盤〉",
            "done": "上個月的月復盤已經寫了",
            "no-weekly-reports": "上個月沒有任何週報，沒有東西可以彙整，照實寫不補",
            "no-report-folder": "沒有給 --trend 或週報資料夾不存在，改問使用者",
            "report-folder-unreadable": "週報資料夾讀不到，改問使用者"}[mr["reason"]]
    lines = [f"MONTHLY due={due} month={mr['month']} weekly_reports={len(mr['reports'])} "
             f"file={mr['file'] or 'none'} reason={mr['reason']}  ({note})"]
    if mr["due"]:
        lines.append("      reports: " + ", ".join(mr["reports"]))
        lines.append(f"      followup: {mr.get('followup') or 'none'}  (上個月最後一週提的事，結果在下個月第一份週報的〈上週追蹤〉；"
                     "none 是那一份還沒寫，那幾件列為「還沒追蹤」)")
        lines.append("      missing_weeks: " + (", ".join(mr.get("missing_weeks") or []) or "none")
                     + "  (上個月該有、卻沒有週報的那幾週"
                     + (f"；週報從 {mr['reports_began']} 才開始，更早的不算缺" if mr.get("reports_began") else "") + ")")
    if mr["year"] is not None and mr["yearly_due"] is not None:
        ydue = "yes" if mr["yearly_due"] else "no"
        ynote = ("一月：上一年還沒有年度復盤，月復盤之後再做〈年度復盤〉" if mr["yearly_due"]
                 else ("上一年的年度復盤已經寫了" if mr["yearly_file"] else "上一年沒有週報也沒有月復盤，沒有東西可以彙整"))
        lines.append(f"YEARLY due={ydue} year={mr['year']} monthly_reviews={len(mr['monthly_files'])} "
                     f"file={mr['yearly_file'] or 'none'}  ({ynote})")
        if mr["yearly_due"]:
            have = {name[5:7] for name in mr["monthly_files"]}
            lines.append("      files: " + (", ".join(mr["monthly_files"]) or "none"))
            lines.append("      missing_months: " + (" ".join(f"{m:02d}" for m in range(1, 13) if f"{m:02d}" not in have) or "none")
                         + "  (沒有月復盤的月份；年度復盤照實寫缺哪幾個月，不從週報直接推年度結論)")
    return lines


# Files a deploy tool leaves in a project. A marker says "this project was set up to deploy
# somewhere", not "it is live now"; the checkup still asks the person which ones are in use.
DEPLOY_MARKERS = {
    "netlify.toml": "Netlify", "firebase.json": "Firebase", ".firebaserc": "Firebase",
    "wrangler.toml": "Cloudflare", "wrangler.jsonc": "Cloudflare", "wrangler.json": "Cloudflare",
    "railway.json": "Railway", "railway.toml": "Railway", ".clasp.json": "Apps Script",
}
DEPLOY_SKIP_DIRS = {"node_modules", "__pycache__", "archive", "past-work", "dist", "build", "venv"}
DEPLOY_DEPTH = 2
DEPLOY_DECLARED = re.compile(
    r"^\s*[-*]\s*(?:\*\*)?(Netlify|Cloudflare|Firebase|Apps Script|Supabase|Railway|GitHub Pages|部署)(?:\*\*)?\s*[:：]\s*(.+?)\s*$")
# A value that says the platform is not in use, however it is worded: 未使用, 尚未使用, 目前沒有用,
# 暫不使用, 不部署, 已關閉 … Only the start of the value is read, so "site x（測試站已關閉）" is still in use.
# A value that carries an address or says 已部署 is in use whatever its first word is
# ("無伺服器函式在 https://…", "no-login static site https://…"): see DEPLOY_IN_USE.
DEPLOY_NOT_USED = re.compile(
    r"^(?:(?:目前|現在|暫時|暫|尚|還|还|已經|已)*(?:未|沒|没|無|不(?:使用|部署|用|啟用|再)|關閉|停用|下線|移除|取消)"
    r"|none\b|n/?a\b|no\b|not\b|unused\b|disabled\b|off\b|closed\b|-+$|—+$)", re.I)


DEPLOY_IN_USE = re.compile(r"https?://\S|已部署|已上線|deployed (?:to|at|on)\b|live at\b", re.I)


def declared_in_use(value: str) -> bool:
    """Whether the value of a "- Netlify：…" line says the platform is in use."""
    value = value.strip("*`_ ")
    return bool(DEPLOY_IN_USE.search(value)) or not DEPLOY_NOT_USED.match(value)


def deployed_projects(projects_root: Path, repos_file: Path | None = None) -> dict:
    """Projects that look deployed, for the online-service part of the monthly checkup.

    Two read-only clues per project folder: deploy config files in the project root or up to two
    folders below it, and lines of the project's AGENTS.md such as "- Netlify：<something>" that
    do not start with 未使用. Only what is found is listed; a project that cannot be read is
    listed as skipped. `repos_file` (knowledge/REPOS.md) is only checked for existing, so the
    report can say whether that index was there to cross-check by hand.
    """
    rows, skipped = [], []
    try:
        projects = sorted((p for p in projects_root.iterdir() if p.is_dir() and not p.name.startswith(".")),
                          key=lambda p: (p.is_symlink(), p.name))
    except OSError as exc:
        return {"projects": [], "skipped": [f"{projects_root.name}: {type(exc).__name__}"], "repos_index": False}
    seen: set[str] = set()
    for project in projects:
        try:
            real = os.path.realpath(project)
            if real in seen:
                continue                    # a link to a project folder that is already listed
            seen.add(real)
            markers: set[str] = set()
            level = [project]
            for depth in range(DEPLOY_DEPTH + 1):
                below = []
                for folder in level:
                    with os.scandir(folder) as entries:
                        for entry in entries:
                            if entry.name in DEPLOY_MARKERS and entry.is_file():
                                rel = Path(entry.path).relative_to(project).as_posix()
                                markers.add(rel)
                            elif (depth < DEPLOY_DEPTH and entry.is_dir(follow_symlinks=False)
                                  and not entry.name.startswith(".") and entry.name not in DEPLOY_SKIP_DIRS):
                                below.append(Path(entry.path))
                level = below
            declared = []
            agents = project / "AGENTS.md"
            if agents.is_file():
                for line in agents.read_text(encoding="utf-8", errors="ignore").splitlines():
                    m = DEPLOY_DECLARED.match(line)
                    if m and declared_in_use(m.group(2)):
                        declared.append(m.group(1))
            if markers or declared:
                rows.append({"project": project.name, "markers": sorted(markers),
                             "platforms": sorted({DEPLOY_MARKERS[Path(m).name] for m in markers}),
                             "declared": sorted(dict.fromkeys(declared))})
        except (OSError, ValueError) as exc:
            skipped.append(f"{project.name}: {type(exc).__name__}")
    return {"projects": rows, "skipped": skipped, "repos_index": bool(repos_file and repos_file.is_file())}


def safe_deployed_projects(projects_root: Path, repos_file: Path | None = None) -> dict:
    """The key scan and the rest of the checkup must not stop for this list."""
    try:
        return deployed_projects(projects_root, repos_file)
    except Exception as exc:  # noqa: BLE001 - optional list; report it and carry on
        return {"projects": [], "skipped": [f"deployed_projects: {type(exc).__name__}"], "repos_index": False}


def deployed_lines(dp: dict) -> list[str]:
    index = "yes" if dp["repos_index"] else "no"
    lines = [f"DEPLOYED projects={len(dp['projects'])} repos_index={index}"
             "  (找得到部署設定檔或 AGENTS.md 部署欄的專案；只是線索，哪些真的在線上由使用者確認；"
             "每月體檢的「線上服務」那幾項照這張清單逐個看)"]
    for p in dp["projects"]:
        lines.append(f"      - {p['project']}: platforms={','.join(p['platforms']) or 'none'} "
                     f"declared={','.join(p['declared']) or 'none'} files={','.join(p['markers']) or 'none'}")
    lines += [f"      skipped: {item}" for item in dp["skipped"]]
    return lines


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


def safely(label: str, call, *args, **kwargs):
    """Run one of the small neighbour checks; a failure becomes {"error": ...} so the rest still prints."""
    try:
        return call(*args, **kwargs)
    except Exception as error:  # noqa: BLE001 - one broken check must not hide every other signal
        return {"error": f"{label}: {type(error).__name__}: {error}"[:200]}


def neighbour_lines(header: str, result, render) -> list[str]:
    if result is None:
        return []
    if isinstance(result, dict) and result.get("error"):
        return [f"{header} state=unknown  (這項檢查本身沒跑成：{result['error']}；不能寫成正常)"]
    lines = render(result)
    return [lines] if isinstance(lines, str) else lines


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
    if result.get("deployed") is not None:
        print("\n".join(deployed_lines(result["deployed"])))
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
    ap.add_argument("--snapshot-root", help="folder with the dated local snapshots of the sync root (default: the one "
                                            "snapshot-data-layer.sh writes to; under --home when that is given)")
    ap.add_argument("--stalled-weeks", type=positive_days, default=STALLED_WEEKS,
                    help="list a repo as stalled when its handoff names a next action and its last commit is this many weeks old")
    ap.add_argument("--monthly-checks", action="store_true",
                    help="print SYSTEM_BACKUP now, without waiting for MONTHLY due=yes")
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
        "schedule_runs": safely("schedule_runlog", schedule_runlog.summarize,
                                schedule_runlog.log_dir(None, home), args.days),
        "secrets_location": safely("secrets_location_check", secrets_location_check.check, home, find_key_formats),
        "redflags": (safely("redflag_count", redflag_count.from_transcripts, since_date, args.days, home)
                     if args.transcripts else None),
        "snapshot": snapshot_health(sync_root, home, Path(args.snapshot_root).expanduser() if args.snapshot_root else None),
        "transcripts": transcripts(since_date) if args.transcripts else None,
        "video_revisions": safe_video_revisions(projects_root, since_date, today),
        "stalled": safe_stalled_repos(projects_root, today, args.stalled_weeks),
        "monthly_review": monthly_review(trend.parent if trend else None, today),
        "deployed": (safe_deployed_projects(projects_root, sync_root / "knowledge" / "REPOS.md")
                     if args.security_checkup else None),
        "security_checkup": security_checkup(trend.parent if trend else None, today),
        "key_scan": (key_exposure(today - dt.timedelta(days=args.key_scan_days - 1),
                                  key_scan_roots(home) if home else None,
                                  max_bytes=args.key_scan_max_mb * 1024 ** 2, max_seconds=args.key_scan_seconds)
                     if args.security_checkup else None),
        "endpoint_overrides": endpoint_report(sync_root, home) if args.security_checkup else None,
    }
    result["system_backup"] = (safely("system_backup_check", system_backup_check.check)
                               if args.monthly_checks or result["monthly_review"]["due"] else None)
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
    print("\n".join(neighbour_lines("SCHEDULE_RUNS", result["schedule_runs"], schedule_runlog.report_lines)))
    print("\n".join(snapshot_report_lines(result["snapshot"])))
    for line in video_revision_lines(result["video_revisions"]):
        print(line)
    print("\n".join(stalled_lines(result["stalled"])))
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
    for line in neighbour_lines("REDFLAG_WORDS", result["redflags"], redflag_count.report_line):
        print(line)
    print("\n".join(neighbour_lines("SECRETS_LOCATION", result["secrets_location"], secrets_location_check.report_lines)))
    print("\n".join(monthly_lines(result["monthly_review"])))
    for line in neighbour_lines("SYSTEM_BACKUP", result["system_backup"], system_backup_check.report_lines):
        print(line)
    if result["monthly_review"]["due"]:
        print("      月復盤另外跑一次工具盤點（唯讀）：tool_inventory_check.py --sync-root <同步資料層>，"
              "見 references/monthly-yearly-review.md〈每月兩項本機檢查〉")
    print_security(result, args.key_scan_days, args.key_scan_detail)
    print(f"TREND HEADER {TREND_HEADER}  (repeat_errors 與 pending_decisions 由週報判斷後填入)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_COLLECT_WEEKLY_SIGNALS_PY_4A3A8D8C2F
chmod +x "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/collect_weekly_signals.py"

# agent-weekly-review/scripts/gate_count.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/gate_count.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/gate_count.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_GATE_COUNT_PY_37BCEBC19F'
#!/usr/bin/env python3
"""數「Agent 停下來等確認、使用者照原樣放行」各幾次，給週報第 5 步找「可以改成只列對不上的」的候選。唯讀。

只印次數、日期、類別與對話檔名，不印任何對話原文。這裡的三個定義是這支腳本定的，週報照這個數：

  停下來等確認   Agent 的一則文字回覆之後，下一則就是使用者本人的訊息，而且那則回覆以問號結尾，
                或最後 200 個字裡有確認用詞（確認、要不要、可以嗎、是否、要我…）。
                用提問工具問的（Claude 的 AskUserQuestion）另外數成 ask_tool：選項怎麼選看不出是不是
                照原樣，所以不算進 stops，也不算放行。
  照原樣放行     使用者那一則回覆（去掉開頭被注入的標籤區塊後）不超過 30 個字、以同意用詞開頭
                （好、可以、OK、照做、繼續…）而且那個詞後面就是結尾、空白或標點；單字的「對、是、可、行、嗯、y」
                只有整則就是那個字才算。含轉折或修改（但、不過、改成、另外…）、否定（不、沒、別、取消、等一下…）、
                疑問（嗎、呢、是否、哪、問號…）或要求先看（先看、先給、給我看…）的一律不算。
                寧可少算：少算只是少一個候選，多算會拿錯的統計去提案。
  同一個步驟     用 Agent 問句最後 200 個字裡的關鍵字分成固定幾類（KINDS，由上往下第一個符合的）：
                commit／push、刪除／垃圾桶、備份／覆寫、對外發布／寄送／上傳、安裝／更新／花錢、
                寫檔／寫入、範圍／方案選擇，其餘是「其他」。這是粗分；要提案前回到列出的對話檔看前後文。

某一類在期間內停了 3 次以上、而且每一次都照原樣放行，就標成候選。屬於安全分級、對外發布與花錢的
那幾類（SAFETY）不標候選，只註明「安全關卡」：那些關卡不因為每次都放行就提案拿掉。

資料來源：Claude Code（~/.claude/projects/*/*.jsonl）與 Codex（~/.codex/sessions/**/*.jsonl）的主對話。
範圍就是這兩家（2027-01-02 定案）：AntiGravity 的對話不列入，這是已定的範圍，不是待補的缺口。這台有 AntiGravity
對話時輸出會寫 skipped=antigravity，只是交代它沒算進來。

  gate_count.py [--days 7] [--home DIR] [--json]

結束代碼一律 0；2 是參數錯誤。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ASKS = re.compile(r"確認|同意|要不要|可以嗎|好嗎|是否|要我|請選|哪一個|哪個|繼續嗎|放行|proceed|confirm|ok 嗎", re.I)
_END = r"(?:[\s，。！、；：,.!;:～~]|$)"                   # 同意用詞後面要接結尾、空白或標點（問號不算）
AGREES = re.compile(r"^(?:好[的啊喔哦呀吧]?|可以|ok(?:ay)?|同意|照做|yes|繼續|沒問題|對的|是的|go|做吧|請做|請繼續|就這樣|嗯嗯|確認|"
                    r"approved?|直接做|直接改|都可以|都好)" + _END, re.I)
SINGLE_AGREES = re.compile(r"(?:對|是|可|行|嗯|y)[\s。！.!～~]*", re.I)   # 單字只收整則就是那個字
CHANGES = re.compile(r"但|不過|改成|另外|還有|不要|先不|除了|可是|只是|順便|however|\bbut\b", re.I)
HARMLESS = re.compile(r"沒問題", re.I)                      # 含「沒」但是同意用詞，判斷否定前先拿掉
NOT_AS_IS = re.compile(r"不|沒|別|勿|未|無法|取消|停|等等|等一下|等下|稍等|先看|先給|先讓|先等|給我看|讓我看|看一下|看看|再想|再說|"
                       r"嗎|呢|麼|[？?]|是否|能否|可否|哪|怎|為何|多少|誰|cancel|stop|wait|hold on|don'?t|\bno\b|\bnot\b", re.I)
LEADING_TAGS = re.compile(r"^(?:\s*<([A-Za-z_-]+)[^>]*>.*?</\1>\s*)+", re.S)
KINDS = [
    ("commit／push", re.compile(r"commit|push|提交|推送", re.I)),
    ("刪除／垃圾桶", re.compile(r"刪除|刪掉|垃圾桶|trash|移除", re.I)),
    ("備份／覆寫", re.compile(r"備份|覆寫|覆蓋", re.I)),
    ("對外發布／寄送／上傳", re.compile(r"發布|寄出|寄送|上傳|公開|部署|deploy|publish", re.I)),
    ("安裝／更新／花錢", re.compile(r"安裝|升級|更新到|付費|扣點|額度|下載", re.I)),
    ("寫檔／寫入", re.compile(r"寫檔|寫入|存檔|寫進|建立檔|新增檔", re.I)),
    ("範圍／方案選擇", re.compile(r"範圍|方案|選項|哪一|哪個|還是|要不要", re.I)),
]
OTHER = "其他"
SAFETY = {"commit／push", "刪除／垃圾桶", "備份／覆寫", "對外發布／寄送／上傳", "安裝／更新／花錢"}
MIN_STOPS = 3


def as_is(text: str) -> bool:
    """使用者這一則是不是「照原樣放行」。定義見檔頭；拿不準的一律不算。"""
    text = text.strip()
    if not text or len(text) > 30 or CHANGES.search(text) or NOT_AS_IS.search(HARMLESS.sub("", text)):
        return False
    return bool(SINGLE_AGREES.fullmatch(text) or AGREES.match(text))


def kind_of(text: str) -> str:
    return next((name for name, pattern in KINDS if pattern.search(text)), OTHER)


def day_of(stamp) -> dt.date | None:
    try:
        return dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).astimezone().date()
    except ValueError:
        return None


def claude_turns(path: Path):
    """(role, day, text) in order for the main conversation: assistant, user, ask-tool or tool-answer."""
    with path.open(encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if not isinstance(item, dict) or item.get("isSidechain") or item.get("isMeta"):
                continue
            message = item.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            day = day_of(item.get("timestamp"))
            blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
            if item.get("type") == "assistant":
                text = " ".join(b["text"] for b in blocks if b.get("type") == "text" and isinstance(b.get("text"), str))
                if any(b.get("type") == "tool_use" and b.get("name") == "AskUserQuestion" for b in blocks):
                    yield "ask-tool", day, ""
                elif text.strip():
                    yield "assistant", day, text
            elif item.get("type") == "user" and item.get("userType") in (None, "external"):
                if any(b.get("type") == "tool_result" for b in blocks):
                    yield "tool-answer", day, ""
                    continue
                text = content if isinstance(content, str) else " ".join(
                    b["text"] for b in blocks if b.get("type") == "text" and isinstance(b.get("text"), str))
                text = " ".join(LEADING_TAGS.sub("", text).split())
                if text:
                    yield "user", day, text


def codex_turns(path: Path):
    with path.open(encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            try:
                item = json.loads(line)
            except ValueError:
                continue
            payload = item.get("payload") if isinstance(item, dict) else None
            if not isinstance(payload, dict) or item.get("type") != "response_item" or payload.get("type") != "message":
                continue
            content = payload.get("content")
            text = " ".join(c["text"] for c in (content if isinstance(content, list) else [])
                            if isinstance(c, dict) and isinstance(c.get("text"), str))
            day = day_of(item.get("timestamp"))
            if payload.get("role") == "assistant" and text.strip():
                yield "assistant", day, text
            elif payload.get("role") == "user":
                text = " ".join(LEADING_TAGS.sub("", text).split())
                if text and not text.startswith(("<", "#")) and "AGENTS.md instructions" not in text[:80]:
                    yield "user", day, text


def empty_agent() -> dict:
    return {"files": 0, "stops": 0, "as_is": 0, "ask_tool": 0, "kinds": {}}


def scan(files, reader, since: dt.date, out: dict) -> None:
    for path in files:
        try:
            if dt.date.fromtimestamp(path.stat().st_mtime) < since:
                continue
            out["files"] += 1
            asked = None                                    # the agent's last text reply, when nothing came after it
            for role, day, text in reader(path):
                if role == "assistant":
                    asked = text
                    continue
                if role == "ask-tool" and day and day >= since:
                    out["ask_tool"] += 1
                if role == "user" and asked and day and day >= since:
                    tail = asked.strip()[-200:]
                    if tail.endswith(("？", "?")) or ASKS.search(tail):
                        kind = out["kinds"].setdefault(kind_of(tail), {"stops": 0, "as_is": 0, "days": {}, "files": []})
                        out["stops"] += 1
                        kind["stops"] += 1
                        if path.name not in kind["files"]:
                            kind["files"].append(path.name)
                        if as_is(text):
                            out["as_is"] += 1
                            kind["as_is"] += 1
                            kind["days"][day.isoformat()] = kind["days"].get(day.isoformat(), 0) + 1
                asked = None
        except OSError:
            continue


def count(days: int = 7, home: Path | None = None, today: dt.date | None = None) -> dict:
    codex = home / ".codex" if home else Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    home = home or Path.home()
    today = today or dt.date.today()
    since = today - dt.timedelta(days=days - 1)
    result = {"days": days, "since": since.isoformat(), "until": today.isoformat(), "agents": {}, "skipped": []}
    for agent, root, pattern, reader in (("claude", home / ".claude" / "projects", "*/*.jsonl", claude_turns),
                                         ("codex", codex / "sessions", "**/*.jsonl", codex_turns)):
        if root.is_dir():
            result["agents"][agent] = empty_agent()
            scan(sorted(root.glob(pattern)), reader, since, result["agents"][agent])
    if (home / ".gemini" / "antigravity" / "conversations").is_dir() or \
            (home / ".gemini" / "antigravity-cli" / "conversations").is_dir():
        result["skipped"].append("antigravity")
    return result


def report_lines(result: dict) -> list[str]:
    agents = result["agents"]
    lines = [f"GATES days={result['days']} stops={sum(a['stops'] for a in agents.values())} "
             f"as_is={sum(a['as_is'] for a in agents.values())} ask_tool={sum(a['ask_tool'] for a in agents.values())} "
             f"sources={','.join(agents) or 'none'} skipped={','.join(result['skipped']) or 'none'}"
             "  (停下來等確認／照原樣放行的次數，定義見 gate_count.py --help；只有次數與檔名，沒有對話內容)"]
    for agent, part in agents.items():
        for name, kind in sorted(part["kinds"].items(), key=lambda kv: -kv[1]["stops"]):
            mark = ""
            if kind["stops"] >= MIN_STOPS and kind["as_is"] == kind["stops"]:
                mark = ("  （安全關卡：每次都放行也不提案拿掉）" if name in SAFETY
                        else "  <= 候選：3 次以上且每次照原樣放行，回到對話檔確認是同一個步驟後再提案")
            days = " ".join(f"{d[5:]}x{n}" for d, n in sorted(kind["days"].items())) or "-"
            files = ",".join(kind["files"][:4]) + (f" …+{len(kind['files']) - 4}" if len(kind["files"]) > 4 else "")
            lines.append(f"  {agent}  {name}  stops={kind['stops']} as_is={kind['as_is']} as_is_days={days} files={files}{mark}")
        if part["ask_tool"]:
            lines.append(f"  {agent}  提問工具  ask_tool={part['ask_tool']}  (用選項問的，沒算進 stops，也不算放行)")
    if "antigravity" in result["skipped"]:
        lines.append("      - antigravity 不列入：確認關卡只數 Claude 與 Codex 兩家（已定範圍，不是待辦）；週報照這句寫，不列成待拍板")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--home", help="改讀這個資料夾底下的 .claude 與 .codex（測試用）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.days < 1:
        ap.error("--days 要 1 以上")
    result = count(args.days, Path(args.home).expanduser() if args.home else None)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_GATE_COUNT_PY_37BCEBC19F

# agent-weekly-review/scripts/redflag_count.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/redflag_count.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/redflag_count.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_REDFLAG_COUNT_PY_3419BEE410'
#!/usr/bin/env python3
"""數 Agent 的回覆裡出現幾次「還沒真的驗過」的紅旗詞（應該可以、看起來正常…）。只數，不擋。

交付回報的規則說：回報裡出現這幾個詞，代表還沒拿到實際證據。這支把最近一週出現的次數
數出來，讓週報有一行數字可以看趨勢。它分不出「真的在含糊帶過」和「在討論這幾個詞」，
所以數字是線索：包在引號或反引號裡的（「應該可以」、`理論上`）當成在引用，不算。

  redflag_count.py                       # 讀本機 Claude Code 與 Codex 的對話紀錄，最近 7 天
  redflag_count.py --days 7 --json
  redflag_count.py 路徑 [路徑 ...]       # 改數指定的文字檔或資料夾（.md .txt .jsonl；整份都算回覆）

資料來源（唯讀，內容不離開這台電腦，輸出只有次數）：
  Claude Code  ~/.claude/projects/*/*.jsonl 裡 type=assistant 的文字區塊（不含思考與工具呼叫）
  Codex        ~/.codex/sessions/**/*.jsonl 裡 role=assistant 的訊息
  AntiGravity  對話存成 sqlite 包 protobuf，這支不讀，輸出會寫 skipped=antigravity
指定路徑時：.jsonl 先當成上面兩種對話紀錄讀，讀不出任何回覆就整份當文字；其他檔整份當文字。

輸出一行：REDFLAG_WORDS days=N replies=N with_flags=N total=N 應該可以=N … sources=… skipped=…
replies 是 Agent 訊息的則數（只有工具呼叫、沒有文字的也算一則，所以比「回報」多很多），with_flags 是
含紅旗詞的則數，total 是出現的總次數。沒有紅旗詞的訊息不逐則解析，日期只用檔案的修改時間把關，
所以 replies 會略多於窗內實際的則數；with_flags 與 total 則是逐則看過日期的。
結束代碼：0（有沒有命中都是 0）；2 參數錯誤或指定的路徑不存在。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

PHRASES = ("應該可以", "大概沒問題", "看起來正常", "理論上", "我相信", "差不多了")
QUOTE_OPEN = "「『“\"'`《〈（("
QUOTE_CLOSE = "」』”\"'`》〉）)"
TEXT_SUFFIXES = (".md", ".txt", ".markdown", ".log")
# 先用字串找、命中才解析 JSON：對話紀錄動輒上百 MB，逐行解析太慢。JSON 可能把中文寫成 \uXXXX，兩種都找。
NEEDLES = tuple(PHRASES) + tuple(json.dumps(p)[1:-1] for p in PHRASES)


def count_text(text: str) -> dict:
    """每個紅旗詞在這段文字出現幾次；緊貼在引號、反引號或括號裡的算引用，不計。"""
    counts = {}
    for phrase in PHRASES:
        n, pos = 0, text.find(phrase)
        while pos != -1:
            before = text[pos - 1] if pos else ""
            after = text[pos + len(phrase): pos + len(phrase) + 1]
            if not (before and before in QUOTE_OPEN and after and after in QUOTE_CLOSE):
                n += 1
            pos = text.find(phrase, pos + len(phrase))
        if n:
            counts[phrase] = n
    return counts


def _claude_reply(item):
    if not isinstance(item, dict) or item.get("type") != "assistant":
        return None
    message = item.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        content = "\n".join(b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"
                            and isinstance(b.get("text"), str))
    return (item.get("timestamp"), content) if isinstance(content, str) and content else None


def _codex_reply(item):
    payload = item.get("payload") if isinstance(item, dict) else None
    if not isinstance(payload, dict) or item.get("type") != "response_item" or payload.get("type") != "message" \
            or payload.get("role") != "assistant":
        return None
    content = payload.get("content")
    text = "\n".join(c["text"] for c in (content if isinstance(content, list) else [])
                     if isinstance(c, dict) and isinstance(c.get("text"), str))
    return (item.get("timestamp"), text) if text else None


READERS = {"claude": ('"type":"assistant"', _claude_reply), "codex": ('"role":"assistant"', _codex_reply)}


def replies_in(path: Path, agent: str):
    """(時間字串, 回覆文字或 None)：None 是沒有紅旗詞、只需要算進回覆則數的那些行。"""
    marker, reader = READERS[agent]
    with path.open(encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            if marker not in line and marker.replace(":", ": ") not in line:
                continue
            if not any(needle in line for needle in NEEDLES):
                yield None, None
                continue
            try:
                found = reader(json.loads(line))
            except (ValueError, AttributeError, TypeError, KeyError, RecursionError):
                continue                        # 讀不懂的一行跳過，不讓整份紀錄停下
            yield found if found else (None, None)      # 只有工具呼叫、沒有文字的訊息也算一則


def _day(stamp) -> dt.date | None:
    try:
        return dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).astimezone().date()
    except ValueError:
        return None


def empty_result(days: int | None) -> dict:
    return {"days": days, "replies": 0, "with_flags": 0, "total": 0, "phrases": {p: 0 for p in PHRASES},
            "sources": [], "skipped": [], "files": 0}


def _add(result: dict, text: str) -> None:
    result["replies"] += 1
    counts = count_text(text)
    if counts:
        result["with_flags"] += 1
        for phrase, n in counts.items():
            result["phrases"][phrase] += n
            result["total"] += n


def from_transcripts(since_date: dt.date, days: int = 7, home: Path | None = None) -> dict:
    """數本機 Claude Code 與 Codex 對話紀錄裡，since_date 以後的 Agent 回覆。"""
    codex = home / ".codex" if home else Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    home = home or Path.home()
    sources = {"claude": (home / ".claude" / "projects", "*/*.jsonl"), "codex": (codex / "sessions", "**/*.jsonl")}
    result = empty_result(days)
    for agent, (root, pattern) in sources.items():
        if not root.is_dir():
            continue
        result["sources"].append(agent)
        for f in sorted(root.glob(pattern)):
            try:
                if dt.date.fromtimestamp(f.stat().st_mtime) < since_date:
                    continue
                result["files"] += 1
                for stamp, text in replies_in(f, agent):
                    if text is None:
                        result["replies"] += 1          # 沒有紅旗詞的行不解析，日期用檔案的修改時間把關
                        continue
                    day = _day(stamp)
                    if day is None or day >= since_date:
                        _add(result, text)
            except OSError:
                result["skipped"].append(f"{agent}:{f.name} (unreadable)")
    if (home / ".gemini" / "antigravity" / "conversations").is_dir() or \
            (home / ".gemini" / "antigravity-cli" / "conversations").is_dir():
        result["skipped"].append("antigravity")
    return result


def from_paths(paths: list[Path]) -> dict:
    """數指定的檔或資料夾：一個檔算一則回覆（對話紀錄格式的 .jsonl 則一則訊息算一則）。"""
    result = empty_result(None)
    result["sources"].append("paths")
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in TEXT_SUFFIXES + (".jsonl",))
        else:
            files.append(p)
    for f in files:
        try:
            if f.suffix.lower() == ".jsonl":
                before = result["replies"]
                for agent in READERS:
                    for _stamp, text in replies_in(f, agent):
                        if text is None:
                            result["replies"] += 1
                        else:
                            _add(result, text)
                if result["replies"] > before:
                    result["files"] += 1
                    continue
            _add(result, f.read_text(encoding="utf-8", errors="ignore"))
            result["files"] += 1
        except OSError:
            result["skipped"].append(f"{f.name} (unreadable)")
    return result


def report_line(result: dict) -> str:
    window = f"days={result['days']} " if result["days"] else ""
    words = " ".join(f"{p}={n}" for p, n in result["phrases"].items())
    return (f"REDFLAG_WORDS {window}replies={result['replies']} with_flags={result['with_flags']} "
            f"total={result['total']} {words} sources={','.join(result['sources']) or 'none'} "
            f"skipped={','.join(result['skipped'][:5]) or 'none'}"
            "  (Agent 回覆裡「還沒真的驗過」的用詞次數；replies 含只有工具呼叫的訊息；引號裡的引用不算；只是線索，"
            "觀察四週到 2027-01-29 那一週，再由使用者決定要不要加回覆結束時的檢查)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="改數這些文字檔或資料夾；不給就讀本機對話紀錄")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--home", help="改讀這個資料夾底下的 .claude 與 .codex（測試用）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.days < 1:
        ap.error("--days 要 1 以上")
    if args.paths:
        paths = [Path(p).expanduser() for p in args.paths]
        missing = [str(p) for p in paths if not p.exists()]
        if missing:
            print(f"ERROR 找不到：{', '.join(missing)}", file=sys.stderr)
            return 2
        result = from_paths(paths)
    else:
        since = dt.date.today() - dt.timedelta(days=args.days - 1)
        result = from_transcripts(since, args.days, Path(args.home).expanduser() if args.home else None)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else report_line(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_REDFLAG_COUNT_PY_3419BEE410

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
「有開始」不等於「有做完」，結果要看那次執行的紀錄：排程自己用 schedule_runlog.py 記的開始、提早停下、
結束，會接在後面印成 SCHEDULE_RUNS 一段（文字輸出才有；--json 只有 App 端的排程狀態）。
只看得到這台電腦；另一台電腦與雲端排程要在那邊看。

用法：schedule_health.py [--home DIR] [--json] [--list]
--list 另外每個排程各印一行（全部正常時平常只有一行總計）。
結束代碼：0 都沒有過期；1 有過期；3 沒有過期但有看不懂的，或三個 Agent 的排程檔都找不到。
"""
from __future__ import annotations
import argparse, calendar, datetime as dt, json, re, sqlite3, sys, unicodedata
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


def hour_gap(field: str) -> dt.timedelta:
    """每天都跑、小時欄列了好幾個時（*/6、9,21、8-18/2）：兩次之間最長隔幾小時。看不懂的寫法當成一天一次（只會晚報）。"""
    hours: set[int] = set()
    for item in field.split(","):
        m = re.fullmatch(r"(\*|\d{1,2})(?:-(\d{1,2}))?(?:/(\d{1,2}))?", item)
        if not m or (m.group(1) == "*" and m.group(2)):
            return DAY
        step = int(m.group(3) or 1)
        lo = 0 if m.group(1) == "*" else int(m.group(1))
        hi = 23 if m.group(1) == "*" or (m.group(3) and not m.group(2)) else int(m.group(2) or lo)
        if step < 1 or lo > 23 or hi > 23 or hi < lo:
            return DAY
        hours |= set(range(lo, hi + 1, step))
    ordered = sorted(hours)
    return max([b - a for a, b in zip(ordered, ordered[1:])] + [24 - (ordered[-1] - ordered[0])]) * dt.timedelta(hours=1)


def one_line(value, limit: int = 160) -> str:
    """名稱、週期、原因都是從別的 App 的檔案讀來的：印出前把換行與控制字元換成空白，免得在報告裡多出假的一行。"""
    text = "".join(" " if unicodedata.category(ch) in ("Cc", "Cf", "Zl", "Zp") else ch for ch in str(value))
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + "…"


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
        return dt.timedelta(hours=1) if hour == "*" else hour_gap(hour)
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
    lines += [f"      ! {agent} 讀不到排程：{one_line(result[agent].get('why', ''))}" for agent in unread]
    for state, mark in (("overdue", "! OVERDUE"), ("unknown", "? unknown")):
        lines += [f"      {mark} {agent}: {one_line(j['name'])}（{one_line(j['rule'])}）{one_line(j['why'])}"
                  for agent, j in jobs if j["state"] == state]
    return lines


def list_lines(result: dict) -> list[str]:
    """每個排程一行（不論狀態）：月復盤的排程體檢要逐條看，平常全部正常時 report_lines 只有一行。"""
    lines = []
    for agent, part in result.items():
        for j in part["jobs"]:
            last = (j.get("last") or "never")[:16]
            lines.append(f"  {agent}: {one_line(j['name'])}（{one_line(j['rule'])}） state={j['state']} last={one_line(last)}"
                         + (f"  {one_line(j['why'])}" if j.get("why") else ""))
    return lines


def run_log_lines(home: Path | None = None) -> list[str]:
    """排程自己記的執行紀錄（schedule_runlog.py）最近 7 天的摘要；讀不到只印一行說明，不影響結束代碼。"""
    try:
        sys.dont_write_bytecode = True  # 不在雲端同步的資料夾留下 __pycache__/
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import schedule_runlog
        return schedule_runlog.report_lines(schedule_runlog.summarize(schedule_runlog.log_dir(None, home)))
    except Exception as error:  # noqa: BLE001 - 這一段是附加資訊
        return [f"SCHEDULE_RUNS state=unknown  (讀不到排程的執行紀錄：{type(error).__name__}；不能寫成正常)"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", help="改讀這個資料夾裡的 Agent 檔案（測試用）")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true", help="每個排程各印一行（名稱、週期、狀態、上次開始），月復盤體檢用")
    args = ap.parse_args()
    home = Path(args.home).expanduser() if args.home else None
    result = schedule_health(home)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
    if args.list and not args.json:
        rows = list_lines(result)
        print(f"JOBS {len(rows)}  (每個排程一行；last 是上次開始的時間，不代表做完)")
        print("\n".join(rows) if rows else "  （沒有讀到任何排程）")
    if not args.json:
        print("\n".join(run_log_lines(home)))
    states = {j["state"] for part in result.values() for j in part["jobs"]}
    if "overdue" in states:
        return 1
    statuses = [p["status"] for p in result.values()]
    # 三個都找不到，多半是 --home 給錯或 App 都換了位置，不能當成沒事
    return 3 if "unknown" in states or "unknown" in statuses or set(statuses) == {"missing"} else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SCHEDULE_HEALTH_PY_F4940F64F9

# agent-weekly-review/scripts/schedule_runlog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_runlog.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/schedule_runlog.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SCHEDULE_RUNLOG_PY_BB38CD0E30'
#!/usr/bin/env python3
"""排程自己記的執行紀錄：開始、提早停下、結束各一行，週報再讀它看「排程有沒有真的做事」。

為什麼要有：排程在開工前檢查就停下時，App 的狀態仍然是成功，schedule_health.py 的 SCHEDULES
也只看得到「有開始」。這支讓排程自己留下三種紀錄，沒做完的那幾次才看得見。

  schedule_runlog.py start  <排程名> [--lock]          排程的第一步
  schedule_runlog.py stop   <排程名> --reason "<原因>"  提早停下（開工前檢查沒過、被鎖擋下…）
  schedule_runlog.py finish <排程名> --result ok|warn|fail [--note "…"]   整輪做完
  schedule_runlog.py summary [--days 7] [--json]      讀紀錄，列出每個排程的狀況（唯讀）

每個排程一個檔：<紀錄資料夾>/<排程名>.jsonl，一行一筆 JSON（時間、階段、這一輪的編號、
主機名稱的雜湊、行程編號、原因或結果）。只會往檔尾追加並 fsync；不改、不刪舊行。讀的時候
看不懂的行跳過並計數，不影響其他行。

紀錄資料夾：--dir，或環境變數 SCHEDULE_RUNLOG_DIR，或 $AGENT_DATA_HOME/schedule-runs，
預設 ~/.local/share/agent-tools/schedule-runs。是本機可重生資料，不進雲端硬碟與 git。

start 時同一個排程已經有一筆 start 還沒 stop／finish、而且在 --stale-hours（預設 6）小時內，
印一行 WARN 仍照常記錄；加 --lock 時先用「不存在才建立」的方式拿 <排程名>.lock（同時啟動只有一個
拿得到；超過 --stale-hours 的鎖可以接手，會記在那筆 start 上），拿不到或上一輪還沒結束就不記 start、
記一筆 blocked，結束代碼 4。stop 與 finish 會放掉鎖，並且只接最近一筆、12 小時內、還沒結束的 start；
接不上就自己記一筆、標 orphan 並印 WARN「沒有對應的開始」。

summary 另外讀「應該什麼時候跑」的小表（--expected，預設本技能 assets/schedule-expected.json）：
表上某個排程過了該跑的時間 30 分鐘、而且從那時起 24 小時內沒有任何紀錄，就列為 missing（當天的也列）。表上每筆的 since 是
開始記錄的日期，之前的日子不算。有開始沒結束、又超過 --stale-hours 的列為 unfinished。

結束代碼：0 正常（summary 不論有沒有問題都是 0，只提醒）；2 參數或名稱不合格、寫不進去；
4 start --lock 被還沒結束的那一輪擋下。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import socket
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
PHASES = ("start", "stop", "finish", "blocked")
RESULTS = ("ok", "warn", "fail")
STALE_HOURS = 6.0
MISSING_GRACE = dt.timedelta(hours=24)      # 一次該跑的時間，往後 24 小時內的紀錄都算它的
START_GRACE = dt.timedelta(minutes=30)      # 過了該跑的時間這麼久還沒有任何紀錄，就列為 missing（當天也列）
ATTACH_HOURS = 12.0                         # stop／finish 只接這麼久以內的那一筆 start
EARLY = dt.timedelta(hours=1)
WEEKDAYS = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}
DEFAULT_EXPECTED = Path(__file__).resolve().parent.parent / "assets" / "schedule-expected.json"


def log_dir(explicit: str | None = None, home: Path | None = None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    if home is not None:                       # 測試與 --home：不碰真正的紀錄
        return home / ".local" / "share" / "agent-tools" / "schedule-runs"
    if os.environ.get("SCHEDULE_RUNLOG_DIR"):
        return Path(os.environ["SCHEDULE_RUNLOG_DIR"]).expanduser()
    base = os.environ.get("AGENT_DATA_HOME")
    return (Path(base).expanduser() if base else Path.home() / ".local" / "share" / "agent-tools") / "schedule-runs"


def host_tag() -> str:
    """主機名稱的雜湊前 8 碼：分得出是不是同一台，紀錄裡不留機器名稱。"""
    return hashlib.sha256(socket.gethostname().encode("utf-8", "replace")).hexdigest()[:8]


def now_local() -> dt.datetime:
    return dt.datetime.now().astimezone()


def parse_time(value) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        parsed = parsed if parsed.tzinfo else parsed.astimezone()
        parsed - dt.datetime(1970, 1, 2, tzinfo=dt.timezone.utc)      # 邊界上的年份（0001、9999）換時區會溢位
        return parsed.astimezone(dt.timezone.utc).astimezone(parsed.tzinfo)
    except (ValueError, OverflowError, OSError):
        return None


def read_records(path: Path) -> tuple[list[dict], int]:
    """(看得懂的紀錄, 看不懂的行數)。檔案不存在是 ([], 0)；壞行不影響其他行。"""
    records, bad = [], 0
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return [], 0
    for line in raw.decode("utf-8", "replace").splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except ValueError:
            bad += 1
            continue
        when = parse_time(item.get("ts")) if isinstance(item, dict) else None
        if when is None or item.get("phase") not in PHASES or not well_formed(item):
            bad += 1
            continue
        item["_when"] = when
        records.append(item)
    return records, bad


def well_formed(item: dict) -> bool:
    """欄位型別對不對：這一輪的編號、原因、備註是文字或沒有，結果是三個值之一或沒有。不對的整行不採用。"""
    texts = all(item.get(key) is None or isinstance(item.get(key), str) for key in ("run", "reason", "note", "host"))
    result = item.get("result")
    return texts and (result is None or (isinstance(result, str) and result in RESULTS))


def append_record(path: Path, record: dict) -> None:
    """往檔尾追加一行並 fsync。上一行如果沒有換行（寫到一半斷掉），先補一個換行，新的一行才不會黏上去。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True).encode("utf-8") + b"\n"
    try:
        with path.open("rb") as existing:
            existing.seek(-1, os.SEEK_END)
            if existing.read(1) != b"\n":
                line = b"\n" + line
    except (FileNotFoundError, OSError):
        pass                                   # 新檔或空檔
    fd = os.open(str(path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line)
        os.fsync(fd)
    finally:
        os.close(fd)


def runs_of(records: list[dict]) -> tuple[list[dict], list[dict]]:
    """把紀錄照這一輪的編號組起來：(每一輪, 沒有對應 start 的 stop／finish)。"""
    runs: dict[str, dict] = {}
    order, orphans = [], []
    for item in records:
        if item["phase"] == "start":
            run = {"id": str(item.get("run")), "start": item["_when"], "end": None, "phase": None,
                   "reason": None, "result": None, "note": None, "host": item.get("host")}
            runs[run["id"]] = run
            order.append(run)
        elif item["phase"] in ("stop", "finish"):
            run = runs.get(str(item.get("run")))
            if run is None or run["end"] is not None:
                orphans.append(item)
                continue
            run.update(end=item["_when"], phase=item["phase"], reason=item.get("reason"),
                       result=item.get("result"), note=item.get("note"))
    return order, orphans


def open_runs(records: list[dict], now: dt.datetime, stale_hours: float) -> list[dict]:
    limit = dt.timedelta(hours=stale_hours)
    return [r for r in runs_of(records)[0] if r["end"] is None and dt.timedelta(0) <= now - r["start"] <= limit]


def lock_path(folder: Path, name: str) -> Path:
    return folder / f"{name}.lock"


def acquire_lock(folder: Path, name: str, record: dict, now: dt.datetime, stale_hours: float) -> tuple[str, str]:
    """用「只在不存在時建立」取得鎖檔，同時啟動的幾個只有一個成功。回傳 (狀態, 說明)：
    took 拿到；took-over 接手了過期的鎖；held 別人握著；error 建不了。
    鎖檔裡是這一輪的編號、時間、主機雜湊與行程編號。start 這個指令記完就結束，所以握鎖的行程編號
    不代表那一輪還在不在，過期只看時間（stale_hours）；stop 或 finish 會把鎖放掉。讀不懂的鎖照檔案
    的修改時間判斷，不當成沒有鎖。"""
    path = lock_path(folder, name)
    body = json.dumps({"run": record["run"], "ts": record["ts"], "host": record["host"], "pid": record["pid"]}).encode()
    note = ""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for _attempt in range(3):
            try:
                fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                try:
                    raw = path.read_text(encoding="utf-8", errors="replace")
                    try:
                        held = json.loads(raw)
                        since = parse_time(held.get("ts")) if isinstance(held, dict) else None
                        label = str(held.get("run")) if isinstance(held, dict) else "讀不懂的鎖"
                    except ValueError:
                        since, label = None, "讀不懂的鎖"
                    if since is None:
                        since = dt.datetime.fromtimestamp(path.stat().st_mtime).astimezone()
                except FileNotFoundError:
                    continue                    # 剛好被放掉，再試一次
                age = now - since
                if dt.timedelta(0) <= age <= dt.timedelta(hours=stale_hours) or age < dt.timedelta(0):
                    return "held", f"{label}，{since.isoformat(timespec='minutes')} 起"
                aside = path.with_name(f"{path.name}.stale.{os.getpid()}")
                try:
                    os.rename(str(path), str(aside))      # 原子：同時想接手的只有一個搬得走
                except FileNotFoundError:
                    continue
                note = f"{label}，{since.isoformat(timespec='minutes')} 起"
                try:
                    os.unlink(str(aside))
                except OSError:
                    pass
                continue
            try:
                os.write(fd, body)
                os.fsync(fd)
            finally:
                os.close(fd)
            return ("took-over", note) if note else ("took", "")
    except OSError as error:
        return "error", str(error)
    return "held", "鎖一直被別人搶先"


def release_lock(folder: Path, name: str, run) -> None:
    """放掉這一輪的鎖；鎖是別一輪的就不動。"""
    path = lock_path(folder, name)
    try:
        held = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(held, dict) and held.get("run") == run:
            os.unlink(str(path))
    except (OSError, ValueError):
        pass


def write_phase(folder: Path, name: str, phase: str, now: dt.datetime | None = None, *, reason: str | None = None,
                result: str | None = None, note: str | None = None, lock: bool = False,
                stale_hours: float = STALE_HOURS) -> tuple[int, list[str]]:
    """記一筆。回傳 (結束代碼, 要印的訊息)。"""
    if not NAME.match(name):
        return 2, [f"ERROR 排程名只能用英數、點、底線與連字號，80 個字元以內：{name!r}"]
    now = now or now_local()
    path = folder / f"{name}.jsonl"
    try:
        records, _ = read_records(path)
    except OSError as error:                      # 紀錄檔的位置被資料夾佔了、沒有讀取權限：說清楚，不丟 traceback
        what = "這個路徑是資料夾，不是檔案" if path.is_dir() else (error.strerror or type(error).__name__)
        return 2, [f"ERROR 讀不了紀錄檔 {path}: {what}。這一筆 {phase} 沒有記。"]
    messages: list[str] = []
    record = {"ts": now.isoformat(timespec="seconds"), "schedule": name, "phase": phase,
              "host": host_tag(), "pid": os.getpid()}
    took_lock = False
    if phase == "start":
        record["run"] = f"{now.strftime('%Y%m%dT%H%M%S')}-{os.getpid()}"
        blocked_by = None
        if lock:
            state, detail = acquire_lock(folder, name, record, now, stale_hours)
            if state == "held":
                blocked_by = f"另一輪握著鎖（{detail}）"
            elif state == "error":
                return 2, [f"ERROR 建不了鎖檔 {lock_path(folder, name)}: {detail}"]
            else:
                took_lock = True
                if state == "took-over":
                    record["took_over"] = detail
                    messages.append(f"WARN {name}: 接手了過期的鎖（{detail}）。")
        still = open_runs(records, now, stale_hours)
        if still and blocked_by is None:
            since = still[-1]["start"].isoformat(timespec="minutes")
            if lock:
                blocked_by = f"上一輪 {still[-1]['id']} 從 {since} 開始、還沒記 stop 或 finish"
                release_lock(folder, name, record["run"])
            else:
                messages.append(f"WARN {name}: 上一輪從 {since} 開始、還沒記 stop 或 finish；兩輪可能重疊，這一輪照常記錄。")
        if blocked_by:
            record.update(phase="blocked", reason=blocked_by)
            try:
                append_record(path, record)
            except OSError:
                pass
            return 4, [f"BLOCKED {name}: {blocked_by}（{stale_hours:g} 小時內）。這一輪沒有記 start；"
                       "確定上一輪已經不在了，就等它超過時限或先替它記一筆 stop。"]
    else:
        runs = runs_of(records)[0]
        latest = runs[-1] if runs else None
        # 只接最近一筆 start，而且它還沒結束、也沒有舊到不像同一輪；上週沒結束的那一輪不能被這週的 finish 補成做完
        if latest and latest["end"] is None and dt.timedelta(0) <= now - latest["start"] <= dt.timedelta(hours=ATTACH_HOURS):
            record["run"] = latest["id"]
        else:
            record.update(run=None, orphan=True)
            messages.append(f"WARN {name}: 沒有對應的開始（最近一筆 start 已經結束、超過 {ATTACH_HOURS:g} 小時，或根本沒有），"
                            f"這筆 {phase} 自己記一筆並標明；是不是漏了第一步的 start？")
        if phase == "stop":
            record["reason"] = (reason or "").strip()[:500]
        else:
            record["result"] = result
            if note:
                record["note"] = note.strip()[:500]
    try:
        append_record(path, record)
    except OSError as error:
        if took_lock:
            release_lock(folder, name, record["run"])
        return 2, [f"ERROR 寫不進 {path}: {error}"]
    if phase != "start":
        release_lock(folder, name, record["run"])
    messages.append(f"RUNLOG {name} {record['phase']} run={record['run']} -> {path}")
    return 0, messages


def load_expected(path: Path | None) -> tuple[list[dict], str | None]:
    """小表：[{name, weekday: MO..SU, time: HH:MM, since: YYYY-MM-DD, what}]。讀不到回 ([], 原因)。"""
    path = path or DEFAULT_EXPECTED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = []
        for row in data["schedules"]:
            hour, minute = (int(x) for x in str(row["time"]).split(":"))
            rows.append({"name": str(row["name"]), "weekday": WEEKDAYS[str(row["weekday"]).upper()],
                         "time": dt.time(hour, minute), "what": str(row.get("what", "")),
                         "since": dt.date.fromisoformat(row["since"]) if row.get("since") else None})
        return rows, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [], f"{type(error).__name__}: {error}"


def expected_times(row: dict, since: dt.datetime, now: dt.datetime) -> list[dt.datetime]:
    """這個排程在窗內、而且已經過了該跑時間（加一點啟動的寬限）的每一次應該開始的時間；今天的也算，
    週日早上跑週報才看得到「今天清晨那支沒跑」。"""
    out, day = [], since.date()
    while day <= now.date():
        if day.weekday() == row["weekday"] and (row["since"] is None or day >= row["since"]):
            at = dt.datetime.combine(day, row["time"]).replace(tzinfo=now.tzinfo)
            if at >= since and at + START_GRACE <= now:
                out.append(at)
        day += dt.timedelta(days=1)
    return out


def summarize(folder: Path, days: int = 7, now: dt.datetime | None = None, expected_path: Path | None = None,
              stale_hours: float = STALE_HOURS) -> dict:
    now = now or now_local()
    since = (now - dt.timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    expected, problem = load_expected(expected_path)
    names = {row["name"] for row in expected}
    try:
        names |= {p.stem for p in folder.glob("*.jsonl") if NAME.match(p.stem)}
        folder_state = "read" if folder.is_dir() else "missing"
    except OSError as error:
        folder_state = f"unreadable ({type(error).__name__})"
    out = {"days": days, "since": since.isoformat(timespec="minutes"), "folder": folder_state,
           "expected_table": problem or "read", "schedules": []}
    for name in sorted(names):
        try:
            records, bad = read_records(folder / f"{name}.jsonl")
        except OSError as error:
            out["schedules"].append({"name": name, "error": f"{type(error).__name__}"})
            continue
        runs, orphans = runs_of(records)
        inside = [r for r in runs if r["start"] >= since]
        item = {"name": name, "starts": len(inside), "bad_lines": bad,
                "finished": {k: sum(r["phase"] == "finish" and r["result"] == k for r in inside) for k in RESULTS},
                "stopped": [{"at": r["start"].isoformat(timespec="minutes"), "reason": r["reason"] or "（沒寫原因）"}
                            for r in inside if r["phase"] == "stop"],
                "unfinished": [r["start"].isoformat(timespec="minutes") for r in inside if r["end"] is None
                               and now - r["start"] > dt.timedelta(hours=stale_hours)],
                "running": [r["start"].isoformat(timespec="minutes") for r in inside if r["end"] is None
                            and now - r["start"] <= dt.timedelta(hours=stale_hours)],
                "blocked": sum(x["phase"] == "blocked" and x["_when"] >= since for x in records),
                "orphans": sum(x["_when"] >= since for x in orphans), "missing": []}
        stamps = [x["_when"] for x in records]
        for row in (r for r in expected if r["name"] == name):
            item["what"] = row["what"]
            for at in expected_times(row, since, now):
                if not any(at - EARLY <= stamp < at + MISSING_GRACE for stamp in stamps):
                    item["missing"].append(at.strftime("%Y-%m-%d"))
        out["schedules"].append(item)
    return out


def report_lines(summary: dict) -> list[str]:
    rows = [s for s in summary["schedules"] if "error" not in s]
    total = {key: sum(len(s[key]) for s in rows) for key in ("stopped", "unfinished", "missing")}
    finished = sum(sum(s["finished"].values()) for s in rows)
    lines = [f"SCHEDULE_RUNS days={summary['days']} schedules={len(summary['schedules'])} "
             f"starts={sum(s['starts'] for s in rows)} finished={finished} stopped={total['stopped']} "
             f"unfinished={total['unfinished']} missing={total['missing']} "
             f"bad_lines={sum(s['bad_lines'] for s in rows)} folder={summary['folder']}"
             "  (排程自己記的開始／提早停下／結束；stopped、unfinished、missing 都要在週報列出來，"
             "missing 是該跑的那天沒有任何紀錄；只看這台電腦)"]
    if summary["expected_table"] != "read":
        lines.append(f"      ? 讀不到「應該什麼時候跑」的小表（{summary['expected_table']}），這次沒辦法判斷 missing")
    for s in summary["schedules"]:
        if "error" in s:
            lines.append(f"      ? {s['name']}: 紀錄檔讀不到（{s['error']}）")
            continue
        done = s["finished"]
        lines.append(f"  {s['name']}: starts={s['starts']} ok={done['ok']} warn={done['warn']} fail={done['fail']} "
                     f"stopped={len(s['stopped'])} unfinished={len(s['unfinished'])} missing={len(s['missing'])}"
                     + (f" running={len(s['running'])}" if s["running"] else "")
                     + (f" blocked={s['blocked']}" if s["blocked"] else "")
                     + (f" orphans={s['orphans']}" if s["orphans"] else "")
                     + (f" bad_lines={s['bad_lines']}" if s["bad_lines"] else ""))
        lines += [f"      ! 提早停下 {x['at']}：{x['reason'][:160]}" for x in s["stopped"]]
        lines += [f"      ! 有開始沒結束 {at}（沒有 stop 也沒有 finish）" for at in s["unfinished"]]
        lines += [f"      ! 該跑沒有紀錄 {day}" for day in s["missing"]]
        if s["bad_lines"]:
            lines.append(f"      ? 略過 {s['bad_lines']} 行讀不懂的紀錄（寫到一半斷掉或欄位不對；其餘照常計算）")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for phase in ("start", "stop", "finish"):
        p = sub.add_parser(phase)
        p.add_argument("name")
        p.add_argument("--dir", help="紀錄資料夾（預設見說明）")
        p.add_argument("--stale-hours", type=float, default=STALE_HOURS)
        if phase == "start":
            p.add_argument("--lock", action="store_true", help="上一輪還沒結束就不開始（結束代碼 4）")
        elif phase == "stop":
            p.add_argument("--reason", required=True)
        else:
            p.add_argument("--result", required=True, choices=RESULTS)
            p.add_argument("--note")
    p = sub.add_parser("summary")
    p.add_argument("--dir")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--expected", help="「應該什麼時候跑」的小表（JSON）")
    p.add_argument("--stale-hours", type=float, default=STALE_HOURS)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    folder = log_dir(args.dir)
    if args.command == "summary":
        if args.days < 1:
            ap.error("--days 要 1 以上")
        result = summarize(folder, args.days, expected_path=Path(args.expected).expanduser() if args.expected else None,
                           stale_hours=args.stale_hours)
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
        return 0
    if args.command == "stop" and not args.reason.strip():
        ap.error("--reason 不能是空的")
    code, messages = write_phase(folder, args.name, args.command, reason=getattr(args, "reason", None),
                                 result=getattr(args, "result", None), note=getattr(args, "note", None),
                                 lock=getattr(args, "lock", False), stale_hours=args.stale_hours)
    for message in messages:
        print(message, file=sys.stderr if message.startswith(("ERROR", "BLOCKED", "WARN")) else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SCHEDULE_RUNLOG_PY_BB38CD0E30

# agent-weekly-review/scripts/secrets_location_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/secrets_location_check.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/secrets_location_check.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SECRETS_LOCATION_CHECK_PY_8FE2C12BAF'
#!/usr/bin/env python3
"""金鑰有沒有放在該放的地方：金鑰資料夾的權限與檔名，以及幾個常見設定檔裡有沒有長得像金鑰的值。唯讀。

規則是金鑰集中放在 ~/.codex/secrets（資料夾 700、檔案 600、檔名 snake_case），設定檔只寫
「去那裡讀」。這支每週看兩件事：

  1. ~/.codex/secrets：資料夾權限是不是 700、每個檔是不是 600、檔名是不是 snake_case。
     只看權限與檔名，不打開任何一個檔。
  2. 幾個常見位置有沒有把金鑰直接寫進去：~/.zshrc、~/.zprofile、~/.zshenv、~/.bashrc、
     ~/.bash_profile、~/.config/agent-tools/*.env，以及三個 Agent 的設定檔（見 SCAN_FILES）。
     不掃整個家目錄，也不掃對話紀錄（那是每月體檢的 KEY_SCAN）。

命中時只印「哪個檔、第幾行、哪一種樣式」，絕不印值，也不印值的任何一段。樣式有兩類：
已知的金鑰格式（和收集腳本的 KEY_SCAN 同一份清單），以及 named-assignment：名稱像金鑰
（…API_KEY、…TOKEN、…SECRET、…PASSWORD）而且等號後面是一串 20 個字元以上、有字母也有數字的
字面值（不是 $變數、不是路徑、不是 $(…) 指令）。命中只是線索，由使用者自己打開那個檔看。

  secrets_location_check.py [--home DIR] [--json]

輸出第一行 SECRETS_LOCATION dir=ok|warn|missing …；結束代碼一律 0（只提醒），2 是參數錯誤。
"""
from __future__ import annotations

import argparse
import json
import re
import stat
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

SNAKE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*(?:\.[a-z0-9]+)?$")
SCAN_FILES = (".zshrc", ".zprofile", ".zshenv", ".bashrc", ".bash_profile",
              ".codex/config.toml", ".claude/settings.json", ".claude/settings.local.json", ".claude.json",
              ".gemini/settings.json", ".gemini/config/config.json", ".gemini/config/mcp_config.json",
              ".gemini/antigravity/mcp_config.json")
SCAN_GLOBS = ((".config/agent-tools", "*.env"),)
MAX_BYTES = 5 * 1024 * 1024
NAMED = re.compile(
    rb"""(?ix)(?<![A-Za-z0-9])["']?
    ([A-Za-z0-9_.-]*(?:api[_-]?key|apikey|access[_-]?key|secret|token|passw(?:or)?d)[A-Za-z0-9_.-]*)
    ["']?\s*[:=]\s*["']?([^\s"',;#]+)""")
IGNORED_FOLDER_ENTRIES = {".DS_Store"}


def literal_secret(value: bytes) -> bool:
    """等號後面是不是一串寫死的字面值：夠長、有字母也有數字，而且不是變數、路徑、指令或 placeholder。"""
    if len(value) < 20 or value[:1] in (b"$", b"~", b"/", b"<", b"{", b"%") or b"$(" in value or b"`" in value:
        return False
    if b"/" in value and (b"secrets/" in value or value.count(b"/") >= 2):
        return False                            # 路徑或網址
    return bool(re.search(rb"[A-Za-z]", value)) and bool(re.search(rb"[0-9]", value))


def default_finder():
    """收集腳本的已知金鑰格式清單（同一份，不另寫）；找不到時只用 named-assignment。"""
    try:
        import collect_weekly_signals
        return collect_weekly_signals.find_key_formats
    except Exception:                           # noqa: BLE001 - 單獨執行時少了鄰居也要能跑
        return None


def scan_bytes(data: bytes, finder=None) -> list[tuple[int, str]]:
    """[(行號, 樣式名)]，同一行同一種樣式只列一次。回傳值裡沒有金鑰本身。"""
    hits = set()
    if finder is not None:
        for pos, kind, _head, _length in finder(data):
            hits.add((data.count(b"\n", 0, pos) + 1, kind))
    known_lines = {line for line, _ in hits}
    for m in NAMED.finditer(data):
        line = data.count(b"\n", 0, m.start()) + 1
        if line not in known_lines and literal_secret(m.group(2)):
            hits.add((line, "named-assignment"))
    return sorted(hits)


def shown_name(name: str, finder=None) -> str:
    """要印出來的檔名。檔名本身長得像金鑰（有人把金鑰當檔名存）時只留前 4 碼加星號，不把它印出來。"""
    raw = name.encode("utf-8", "replace")
    stem = raw.rsplit(b".", 1)[0]
    looks = bool(finder and finder(raw)) or (not SNAKE.match(name) and (literal_secret(raw) or literal_secret(stem)))
    return name[:4] + "****" if looks else name


def folder_check(folder: Path, finder=None) -> dict:
    out = {"state": "missing", "mode": None, "files": 0, "bad_mode": [], "bad_name": [], "other": []}
    try:
        info = folder.lstat()
    except FileNotFoundError:
        return out
    except OSError as error:
        out.update(state="warn", other=[f"讀不到資料夾（{type(error).__name__}）"])
        return out
    if stat.S_ISLNK(info.st_mode) or not folder.is_dir():
        out.update(state="warn", other=["不是一般資料夾（符號連結或檔案）"])
        return out
    out["mode"] = f"{stat.S_IMODE(folder.stat().st_mode):03o}"
    try:
        entries = sorted(folder.iterdir(), key=lambda p: p.name)
    except OSError as error:
        out.update(state="warn", other=[f"讀不到資料夾內容（{type(error).__name__}）"])
        return out
    for entry in entries:
        if entry.name in IGNORED_FOLDER_ENTRIES:
            continue
        shown = shown_name(entry.name, finder)
        if shown != entry.name:
            out["other"].append(f"{shown}: 檔名本身長得像金鑰（已遮住）；金鑰應該在檔案內容裡，檔名用服務名稱")
        try:
            mode = entry.lstat().st_mode
        except OSError:
            out["other"].append(f"{shown}: 讀不到")
            continue
        if stat.S_ISLNK(mode):
            out["other"].append(f"{shown}: 是符號連結")
            continue
        if stat.S_ISDIR(mode):
            if stat.S_IMODE(mode) != 0o700:
                out["bad_mode"].append({"name": shown + "/", "mode": f"{stat.S_IMODE(mode):03o}", "want": "700"})
            continue
        out["files"] += 1
        if stat.S_IMODE(mode) != 0o600:
            out["bad_mode"].append({"name": shown, "mode": f"{stat.S_IMODE(mode):03o}", "want": "600"})
        if not SNAKE.match(entry.name):
            out["bad_name"].append(shown)
    clean = out["mode"] == "700" and not (out["bad_mode"] or out["bad_name"] or out["other"])
    out["state"] = "ok" if clean else "warn"
    return out


def scan_targets(home: Path) -> list[Path]:
    files = [home / rel for rel in SCAN_FILES]
    for folder, pattern in SCAN_GLOBS:
        base = home / folder
        if base.is_dir():
            files += sorted(base.glob(pattern))
    return files


def check(home: Path | None = None, finder=None) -> dict:
    home = home or Path.home()
    finder = finder if finder is not None else default_finder()
    out = {"folder": folder_check(home / ".codex" / "secrets", finder), "scanned": 0, "hits": [], "skipped": [],
           "known_formats": finder is not None}
    for f in scan_targets(home):
        try:
            if not f.is_file():
                continue
            if f.stat().st_size > MAX_BYTES:
                out["skipped"].append({"file": str(f.relative_to(home)), "reason": "too-large"})
                continue
            data = f.read_bytes()
        except OSError:
            out["skipped"].append({"file": str(f.relative_to(home)), "reason": "unreadable"})
            continue
        out["scanned"] += 1
        for line, kind in scan_bytes(data, finder):
            out["hits"].append({"file": "~/" + str(f.relative_to(home)), "line": line, "kind": kind})
    return out


def report_lines(result: dict) -> list[str]:
    folder = result["folder"]
    lines = [f"SECRETS_LOCATION dir={folder['state']} dir_mode={folder['mode'] or 'none'} files={folder['files']} "
             f"bad_mode={len(folder['bad_mode'])} bad_name={len(folder['bad_name'])} scanned={result['scanned']} "
             f"hits={len(result['hits'])} skipped={len(result['skipped'])}"
             "  (金鑰資料夾的權限與檔名，加上幾個常見設定檔裡長得像金鑰的值；只列檔名、行號與樣式名，"
             "不印值；命中由使用者自己打開看，Agent 不讀出內容)"]
    if folder["state"] == "missing":
        lines.append("      ? 沒有 ~/.codex/secrets：這台還沒建立金鑰資料夾，或金鑰放在別處")
    elif folder["mode"] not in (None, "700"):
        lines.append(f"      ! ~/.codex/secrets 權限是 {folder['mode']}，應為 700")
    lines += [f"      ! secrets/{x['name']} 權限是 {x['mode']}，應為 {x['want']}" for x in folder["bad_mode"]]
    lines += [f"      ! secrets/{name} 檔名不是 snake_case" for name in folder["bad_name"]]
    lines += [f"      ! secrets/{note}" for note in folder["other"]]
    lines += [f"      ! {h['file']}:{h['line']} 樣式={h['kind']}" for h in result["hits"][:40]]
    if len(result["hits"]) > 40:
        lines.append(f"      … 另有 {len(result['hits']) - 40} 處，用 --json 看完整清單")
    lines += [f"      skipped: ~/{s['file']} ({s['reason']})" for s in result["skipped"]]
    if not result["known_formats"]:
        lines.append("      ? 找不到收集腳本的金鑰格式清單，這次只用 named-assignment 一種樣式")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", help="改看這個資料夾（測試用）")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    result = check(Path(args.home).expanduser() if args.home else None)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SECRETS_LOCATION_CHECK_PY_8FE2C12BAF

# agent-weekly-review/scripts/system_backup_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/system_backup_check.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/system_backup_check.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SYSTEM_BACKUP_CHECK_PY_D5244639FC'
#!/usr/bin/env python3
"""月復盤用：這台 Mac 有沒有設定系統備份（時光機），最近一次是什麼時候。唯讀，只提醒。

只跑兩個唯讀指令：`tmutil destinationinfo`（有沒有備份目的地）與 `tmutil latestbackup`
（最近一次備份）。不啟動備份、不改任何設定，也不印備份磁碟的名稱（只印幾個與種類）。

  system_backup_check.py [--max-age-days 14] [--json]

輸出一行 SYSTEM_BACKUP state=…：
  none     沒有設定系統備份（金鑰與三個 Agent 的本機設定沒有副本）
  ok       最近一次備份在 --max-age-days 天內
  stale    最近一次備份超過 --max-age-days 天（多半是外接碟很久沒接上）
  unknown  有目的地但查不到最近一次的時間（常見原因：跑這支的終端機或 App 沒有「完整磁碟取用權限」，
           或備份碟沒接上），或這台沒有 tmutil。不能寫成正常，請使用者在「系統設定 › 一般 › 時光機」看一眼

環境變數 TMUTIL_BIN 可以換掉 tmutil 的路徑（測試用）。結束代碼一律 0（只提醒）；2 是參數錯誤。
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

MAX_AGE_DAYS = 14
STAMP = re.compile(r"(\d{4})-(\d{2})-(\d{2})-(\d{2})(\d{2})(\d{2})")
NO_DESTINATION = re.compile(r"no destinations? configured", re.I)


def run_tmutil(*args: str) -> tuple[int | None, str]:
    """(結束代碼, 標準輸出加標準錯誤)。找不到 tmutil 或逾時時結束代碼是 None。"""
    binary = os.environ.get("TMUTIL_BIN") or "/usr/bin/tmutil"
    try:
        done = subprocess.run([binary, *args], capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as error:
        return None, type(error).__name__
    return done.returncode, (done.stdout or "") + (done.stderr or "")


def parse_destinations(text: str) -> list[str]:
    """`tmutil destinationinfo` 的輸出裡每個目的地的種類（Local、Network…）；沒有目的地回空清單。"""
    if NO_DESTINATION.search(text):
        return []
    kinds = re.findall(r"(?m)^\s*Kind\s*:\s*(\S.*?)\s*$", text)
    if kinds:
        return kinds
    return ["unknown"] * len(re.findall(r"(?m)^\s*(?:Name|ID)\s*:", text)[:1])


def parse_latest(text: str) -> dt.datetime | None:
    """`tmutil latestbackup` 印的路徑裡的時間（…/2026-12-30-031522.backup）；看不出來回 None。"""
    found = STAMP.findall(text)
    if not found:
        return None
    try:
        return dt.datetime(*(int(x) for x in found[-1]))
    except ValueError:
        return None


def check(now: dt.datetime | None = None, max_age_days: int = MAX_AGE_DAYS, runner=run_tmutil) -> dict:
    now = now or dt.datetime.now()
    out = {"state": "unknown", "destinations": 0, "kinds": [], "latest": None, "age_days": None,
           "max_age_days": max_age_days, "why": ""}
    code, text = runner("destinationinfo")
    if code is None:
        out["why"] = "這台沒有 tmutil 或它沒有回應（不是 macOS？）"
        return out
    kinds = parse_destinations(text)
    out.update(destinations=len(kinds), kinds=kinds)
    if not kinds:
        if code != 0 and not NO_DESTINATION.search(text):
            out["why"] = "tmutil destinationinfo 失敗，看不出有沒有設定"
            return out
        out.update(state="none", why="沒有設定系統備份")
        return out
    code, text = runner("latestbackup")
    latest = parse_latest(text) if code == 0 else None
    if latest is None:
        out["why"] = "有備份目的地，但查不到最近一次備份的時間（沒有完整磁碟取用權限、備份碟沒接上，或還沒備份過）"
        return out
    age = (now - latest).days
    out.update(latest=latest.isoformat(timespec="minutes"), age_days=age,
               state="stale" if now - latest > dt.timedelta(days=max_age_days) else "ok")
    out["why"] = (f"最近一次系統備份是 {age} 天多以前，超過 {max_age_days} 天：把備份碟接上跑一次" if out["state"] == "stale"
                  else "最近一次系統備份在期限內")
    return out


def report_lines(result: dict) -> list[str]:
    kinds = ",".join(sorted(set(result["kinds"]))) or "none"
    line = (f"SYSTEM_BACKUP state={result['state']} destinations={result['destinations']} kinds={kinds} "
            f"latest={result['latest'] or 'none'} age_days={'none' if result['age_days'] is None else result['age_days']}"
            f"  ({result['why']}；唯讀，只看這台電腦)")
    lines = [line]
    if result["state"] in ("none", "stale", "unknown"):
        mark = {"none": "沒有設定系統備份：金鑰資料夾與三個 Agent 的本機設定沒有副本，資料層快照只涵蓋同步資料夾",
                "stale": f"系統備份超過 {result['max_age_days']} 天沒有更新",
                "unknown": "系統備份的狀態查不出來，不能當成正常"}[result["state"]]
        lines.append(f"      ! {mark}；列進月復盤，由使用者決定怎麼處理")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-age-days", type=int, default=MAX_AGE_DAYS)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.max_age_days < 1:
        ap.error("--max-age-days 要 1 以上")
    result = check(max_age_days=args.max_age_days)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(report_lines(result)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_SYSTEM_BACKUP_CHECK_PY_D5244639FC

# agent-weekly-review/scripts/tool_inventory_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/tool_inventory_check.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/scripts/tool_inventory_check.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_TOOL_INVENTORY_CHECK_PY_F0868FF91D'
#!/usr/bin/env python3
"""月復盤用：兩份工具清單和這台電腦實際裝的東西對不對得上。唯讀，只提醒，不改任何清單。

比對的兩邊：
  文件  <sync-root>/knowledge/我的工具清單.md 與 我的 AI 能幹清單.md
  本機  Homebrew 的 cask 與頂層 formula（`brew list --cask -1`、`brew leaves`；沒有 leaves 就用
        `brew list --formula -1`）、/Applications 與 ~/Applications 的 App 名稱，
        以及 `claude mcp list` 列出的 MCP 伺服器名稱（有 claude 指令時；--no-mcp 可跳過，
        它會逐一連線檢查，比較慢）

列出兩種落差：
  裝了沒記  本機有、兩份清單的文字裡都找不到這個名稱（不分大小寫；空白、連字號、底線視為相同）
  記了沒裝  清單裡寫了 `/Applications/某某.app` 這種路徑、但那個 App 不在；或寫成「`名稱`（Homebrew…」
            或「brew install 名稱」，而這個名稱既不在 Homebrew 的安裝清單、PATH 上也找不到
            （「已淘汰」「未來想評估」兩節不算）

兩份清單是白話寫的，這支只做字面比對：系統內建或順手裝的小工具出現在「裝了沒記」很正常，
由使用者決定哪些值得記；不想再被提醒的名稱寫進 --ignore 指的檔（一行一個）。

  tool_inventory_check.py --sync-root DIR [--ignore FILE] [--no-mcp] [--json]

結束代碼一律 0（只提醒）；2 是參數錯誤或兩份清單都讀不到。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

DOCS = ("我的工具清單.md", "我的 AI 能幹清單.md")
SKIP_SECTIONS = ("已淘汰", "未來想評估", "待整合", "範本")
APP_PATH = re.compile(r"(?:/Applications|~/Applications)/([^`\n/]+?\.app)\b")
# 只認兩種寫法，免得把同一行的其他反引號字樣也當成 Homebrew 套件：`名稱`（Homebrew…）與 brew install 名稱
BREW_CLAIM = re.compile(r"`([A-Za-z0-9][A-Za-z0-9+._@-]{1,40})`\s*[（(]\s*(?:Homebrew|brew)\b"
                        r"|\bbrew\s+install\s+(?:--cask\s+)?([A-Za-z0-9][A-Za-z0-9+._@-]{1,40})", re.I)
MCP_LINE = re.compile(r"^([A-Za-z0-9][\w .:@/-]*?):\s+\S")
NOT_A_TOOL = {"brew", "homebrew", "npm", "uv", "pip", "sudo", "cask", "formula"}


def norm(name: str) -> str:
    return re.sub(r"[\s_\-]+", "", name).lower()


def run_lines(argv: list[str], timeout: int = 60) -> list[str] | None:
    """指令的輸出一行一個；找不到指令、失敗或逾時回 None（這一類就標成查不到，不當成空的）。"""
    if shutil.which(argv[0]) is None:
        return None
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    return [line.strip() for line in done.stdout.splitlines() if line.strip()]


def local_inventory(home: Path | None = None, with_mcp: bool = True, runner=run_lines,
                    app_dirs: list[Path] | None = None) -> dict:
    home = home or Path.home()
    leaves = runner(["brew", "leaves"])
    formula_all = runner(["brew", "list", "--formula", "-1"])
    casks = runner(["brew", "list", "--cask", "-1"])
    apps: list[str] | None = []
    for folder in app_dirs if app_dirs is not None else [Path("/Applications"), home / "Applications"]:
        try:
            apps += sorted(p.name[:-4] for p in folder.iterdir() if p.name.endswith(".app"))
        except FileNotFoundError:
            continue
        except OSError:
            apps = None
            break
    mcp = None
    if with_mcp:
        listed = runner(["claude", "mcp", "list"], 120)
        if listed is not None:
            mcp = sorted({m.group(1).strip() for m in (MCP_LINE.match(line) for line in listed) if m
                          and not m.group(1).lower().startswith(("checking", "claude.ai"))})
    return {"formula": leaves if leaves is not None else formula_all,
            "formula_source": "leaves" if leaves is not None else ("list" if formula_all is not None else None),
            "formula_all": formula_all, "cask": casks, "app": apps, "mcp": mcp, "mcp_skipped": not with_mcp}


def read_docs(sync_root: Path) -> dict:
    """{檔名: 文字}；讀不到的檔不在裡面。"""
    texts = {}
    for name in DOCS:
        try:
            texts[name] = (sync_root / "knowledge" / name).read_text(encoding="utf-8")
        except OSError:
            continue
    return texts


def listed_claims(texts: dict) -> list[dict]:
    """清單裡「說裝了」而且查得出來的項目：App 路徑，以及寫了 Homebrew 的那一行裡用反引號標的名稱。"""
    claims = []
    for doc, text in texts.items():
        skipping = False
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("#"):
                skipping = any(word in line for word in SKIP_SECTIONS)
                continue
            if skipping:
                continue
            for m in APP_PATH.finditer(line):
                claims.append({"kind": "app", "name": m.group(1)[:-4], "doc": doc, "line": number})
            for m in BREW_CLAIM.finditer(line):
                word = m.group(1) or m.group(2)
                if word.lower() not in NOT_A_TOOL:
                    claims.append({"kind": "brew", "name": word, "doc": doc, "line": number})
    return claims


def compare(texts: dict, local: dict, ignore: set[str] | None = None, which=shutil.which) -> dict:
    ignore = {norm(x) for x in (ignore or set())}
    haystack = norm("\n".join(texts.values()))
    out = {"installed_not_listed": {}, "listed_not_installed": [], "unavailable": [],
           "counts": {}, "formula_source": local.get("formula_source")}
    for kind in ("cask", "formula", "app", "mcp"):
        names = local.get(kind)
        if names is None:
            if not (kind == "mcp" and local.get("mcp_skipped")):      # 自己說不查的不算查不到
                out["unavailable"].append(kind)
            continue
        out["counts"][kind] = len(names)
        missing = [n for n in names if norm(n) and norm(n) not in haystack and norm(n) not in ignore]
        if missing:
            out["installed_not_listed"][kind] = missing
    apps = {norm(a) for a in local.get("app") or []}
    brewed = {norm(x) for x in (local.get("formula_all") or []) + (local.get("cask") or []) + (local.get("formula") or [])}
    seen = set()
    for claim in listed_claims(texts):
        key = (claim["kind"], norm(claim["name"]))
        if key in seen or key[1] in ignore:
            continue
        seen.add(key)
        if claim["kind"] == "app":
            if local.get("app") is not None and key[1] not in apps:
                out["listed_not_installed"].append(claim)
        elif local.get("formula_all") is not None or local.get("cask") is not None:
            if key[1] not in brewed and which(claim["name"]) is None:
                out["listed_not_installed"].append(claim)
    return out


def report_lines(result: dict, docs_read: list[str]) -> list[str]:
    counts = result["counts"]
    not_listed = sum(len(v) for v in result["installed_not_listed"].values())
    lines = [f"TOOL_INVENTORY docs={len(docs_read)} "
             + " ".join(f"{k}={counts[k]}" for k in ("cask", "formula", "app", "mcp") if k in counts)
             + f" unavailable={','.join(result['unavailable']) or 'none'} installed_not_listed={not_listed} "
             f"listed_not_installed={len(result['listed_not_installed'])}"
             "  (兩份工具清單對本機實際安裝，只做字面比對、只提醒；formula 用 "
             f"{result['formula_source'] or '查不到'}；要不要記進清單由使用者決定)"]
    for kind, names in result["installed_not_listed"].items():
        shown = "、".join(names[:40]) + (f" …另有 {len(names) - 40} 個" if len(names) > 40 else "")
        lines.append(f"      裝了沒記 {kind}（{len(names)}）：{shown}")
    for claim in result["listed_not_installed"][:40]:
        what = f"/Applications/{claim['name']}.app" if claim["kind"] == "app" else f"`{claim['name']}`（Homebrew）"
        lines.append(f"      記了沒裝 {what}：{claim['doc']} 第 {claim['line']} 行")
    for kind in result["unavailable"]:
        lines.append(f"      ? {kind} 這一類這次查不到（沒有那個指令、失敗或逾時），沒有比對")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sync-root", required=True)
    ap.add_argument("--ignore", help="不想再被提醒的名稱，一行一個（# 開頭是註解）")
    ap.add_argument("--no-mcp", action="store_true", help="不跑 claude mcp list")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    texts = read_docs(Path(args.sync_root).expanduser())
    if not texts:
        print("ERROR 兩份工具清單都讀不到，確認 --sync-root", file=sys.stderr)
        return 2
    ignore: set[str] = set()
    if args.ignore:
        try:
            ignore = {line.strip() for line in Path(args.ignore).expanduser().read_text(encoding="utf-8").splitlines()
                      if line.strip() and not line.startswith("#")}
        except OSError as error:
            print(f"ERROR 讀不到 --ignore：{error}", file=sys.stderr)
            return 2
    result = compare(texts, local_inventory(with_mcp=not args.no_mcp), ignore)
    if args.json:
        print(json.dumps({"docs": sorted(texts), **result}, ensure_ascii=False, indent=2))
    else:
        print("\n".join(report_lines(result, sorted(texts))))
        for name in DOCS:
            if name not in texts:
                print(f"      ? 讀不到 {name}，只比對了另一份")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_SCRIPTS_TOOL_INVENTORY_CHECK_PY_F0868FF91D

# agent-weekly-review/tests/test_calendar_audit.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_calendar_audit.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_calendar_audit.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_CALENDAR_AUDIT_PY_8183B0C8D3'
"""calendar_audit.py（行事曆時數審計）的測試。

執行：cd skills/agent-weekly-review && python3 -m unittest discover -s tests
全部用這裡寫的假行事曆，不讀任何真的行事曆，也不連線。
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "calendar_audit.py"
sys.path.insert(0, str(SCRIPT.parent))
import calendar_audit as ca  # noqa: E402

TPE = ZoneInfo("Asia/Taipei")
NO_RULES = {"categories": [], "default": ca.UNSORTED}


def ics(*events: str, name: str = "") -> str:
    head = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n" + (f"X-WR-CALNAME:{name}\r\n" if name else "")
    return head + "".join("BEGIN:VEVENT\r\n" + e.strip().replace("\n", "\r\n") + "\r\nEND:VEVENT\r\n"
                          for e in events) + "END:VCALENDAR\r\n"


def run_audit(text: str, start: str, end: str, rules: dict | None = None, **options) -> dict:
    warnings: list = []
    events, unreadable = ca.read_ics(text, TPE, warnings)
    return ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), TPE,
                    rules or NO_RULES, unreadable=unreadable, warnings=warnings, **options)


def starts(event_text: str, until: str) -> list[str]:
    """Local start dates of every occurrence of one repeating event up to `until`."""
    events, _ = ca.read_ics(ics(event_text), TPE, [])
    limit = dt.datetime.combine(dt.date.fromisoformat(until) + ca.DAY, dt.time.min).replace(tzinfo=TPE)
    if events[0]["all_day"]:
        limit = dt.date.fromisoformat(until)
    found, reason = ca.series_occurrences(events[0], limit, TPE)
    assert reason is None, reason
    return [s.isoformat()[:10] for s, _ in found]


class RepeatRuleTest(unittest.TestCase):
    def test_weekly_on_two_weekdays_gives_every_occurrence(self):
        got = starts("UID:a\nSUMMARY:課\nDTSTART;TZID=Asia/Taipei:20260302T090000\n"
                     "DTEND;TZID=Asia/Taipei:20260302T110000\nRRULE:FREQ=WEEKLY;BYDAY=MO,WE", "2026-03-15")
        self.assertEqual(got, ["2026-03-02", "2026-03-04", "2026-03-09", "2026-03-11"])

    def test_interval_count_and_until(self):
        every_other = starts("UID:a\nDTSTART:20260302T010000Z\nDTEND:20260302T020000Z\n"
                             "RRULE:FREQ=WEEKLY;INTERVAL=2;COUNT=3", "2026-12-31")
        self.assertEqual(every_other, ["2026-03-02", "2026-03-16", "2026-03-30"])
        until = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260301T090000\nDTEND;TZID=Asia/Taipei:20260301T100000\n"
                       "RRULE:FREQ=DAILY;UNTIL=20260303T010000Z", "2026-12-31")
        self.assertEqual(until, ["2026-03-01", "2026-03-02", "2026-03-03"])   # 03-03 09:00 +08 is exactly the limit

    def test_excluded_date_is_left_out_but_still_uses_up_count(self):
        got = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260301T090000\nDTEND;TZID=Asia/Taipei:20260301T100000\n"
                     "RRULE:FREQ=DAILY;COUNT=4\nEXDATE;TZID=Asia/Taipei:20260302T090000", "2026-12-31")
        self.assertEqual(got, ["2026-03-01", "2026-03-03", "2026-03-04"])

    def test_monthly_by_position_and_month_day(self):
        second_tuesday = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260113T140000\n"
                                "DTEND;TZID=Asia/Taipei:20260113T150000\nRRULE:FREQ=MONTHLY;BYDAY=2TU", "2026-04-30")
        self.assertEqual(second_tuesday, ["2026-01-13", "2026-02-10", "2026-03-10", "2026-04-14"])
        last_friday = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260130T140000\n"
                             "DTEND;TZID=Asia/Taipei:20260130T150000\nRRULE:FREQ=MONTHLY;BYDAY=-1FR", "2026-03-31")
        self.assertEqual(last_friday, ["2026-01-30", "2026-02-27", "2026-03-27"])
        day_31 = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260131T140000\n"
                        "DTEND;TZID=Asia/Taipei:20260131T150000\nRRULE:FREQ=MONTHLY", "2026-05-31")
        self.assertEqual(day_31, ["2026-01-31", "2026-03-31", "2026-05-31"])   # months without a 31st are skipped
        last_day = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260131T140000\n"
                          "DTEND;TZID=Asia/Taipei:20260131T150000\nRRULE:FREQ=MONTHLY;BYMONTHDAY=-1", "2026-03-31")
        self.assertEqual(last_day, ["2026-01-31", "2026-02-28", "2026-03-31"])

    def test_yearly_and_all_day_series(self):
        yearly = starts("UID:a\nDTSTART;VALUE=DATE:20240229\nDTEND;VALUE=DATE:20240301\nRRULE:FREQ=YEARLY", "2029-12-31")
        self.assertEqual(yearly, ["2024-02-29", "2028-02-29"])
        daily = starts("UID:a\nDTSTART;VALUE=DATE:20260301\nRRULE:FREQ=DAILY;INTERVAL=2;COUNT=3", "2026-12-31")
        self.assertEqual(daily, ["2026-03-01", "2026-03-03", "2026-03-05"])

    def test_local_clock_time_is_kept_across_a_daylight_saving_change(self):
        events, _ = ca.read_ics(ics("UID:a\nDTSTART;TZID=America/New_York:20260302T090000\n"
                                    "DTEND;TZID=America/New_York:20260302T100000\nRRULE:FREQ=WEEKLY;COUNT=3"), TPE, [])
        limit = dt.datetime(2026, 4, 1, tzinfo=TPE)
        found, _ = ca.series_occurrences(events[0], limit, TPE)
        self.assertEqual([s.strftime("%m-%d %H:%M") for s, _ in found], ["03-02 09:00", "03-09 09:00", "03-16 09:00"])
        offsets = [s.utcoffset() for s, _ in found]
        self.assertNotEqual(offsets[0], offsets[2])          # the clocks changed on 03-08
        self.assertEqual({e - s for s, e in found}, {dt.timedelta(hours=1)})

    def test_a_rule_part_that_is_not_expanded_is_counted_once_and_named(self):
        result = run_audit(ics("UID:a\nSUMMARY:月底盤點\nDTSTART;TZID=Asia/Taipei:20260105T090000\n"
                               "DTEND;TZID=Asia/Taipei:20260105T100000\nRRULE:FREQ=MONTHLY;BYDAY=MO,TU;BYSETPOS=-1"),
                           "2026-01-01", "2026-12-31")
        self.assertEqual(result["total_hours"], 1.0)
        self.assertTrue(any("BYSETPOS" in w and "[start=2026-01-05T09:00 id=a]" in w for w in result["warnings"]), result["warnings"])
        self.assertNotIn("月底盤點", " ".join(result["warnings"]))       # a WARN line names the event without its title
        self.assertEqual(ca.unsupported_reason(ca.parse_rrule("FREQ=HOURLY")), "FREQ=HOURLY")
        self.assertIsNone(ca.unsupported_reason(ca.parse_rrule("FREQ=WEEKLY;BYDAY=MO;WKST=SU")))


class AuditTest(unittest.TestCase):
    WEEKLY = ("UID:class\nSUMMARY:週三數學課\nDTSTART;TZID=Asia/Taipei:20260304T190000\n"
              "DTEND;TZID=Asia/Taipei:20260304T210000\nRRULE:FREQ=WEEKLY;BYDAY=WE")

    def test_hours_come_from_every_occurrence_inside_the_window(self):
        result = run_audit(ics(self.WEEKLY), "2026-03-01", "2026-03-31")
        self.assertEqual(result["stats"]["occurrences"], 4)             # 03-04, 11, 18, 25
        self.assertEqual(result["total_hours"], 8.0)
        self.assertEqual(result["categories"][0]["category"], ca.UNSORTED)
        self.assertFalse(result["rules_given"])

    def test_changed_and_cancelled_single_occurrences(self):
        moved = ("UID:class\nSUMMARY:週三數學課（加長）\nRECURRENCE-ID;TZID=Asia/Taipei:20260311T190000\n"
                 "DTSTART;TZID=Asia/Taipei:20260312T190000\nDTEND;TZID=Asia/Taipei:20260312T220000")
        gone = ("UID:class\nSUMMARY:週三數學課\nSTATUS:CANCELLED\nRECURRENCE-ID;TZID=Asia/Taipei:20260318T190000\n"
                "DTSTART;TZID=Asia/Taipei:20260318T190000\nDTEND;TZID=Asia/Taipei:20260318T210000")
        result = run_audit(ics(self.WEEKLY, moved, gone), "2026-03-01", "2026-03-31")
        self.assertEqual(result["total_hours"], 2 + 3 + 2)              # 03-04, the moved one, 03-25
        self.assertEqual(result["skipped"]["cancelled"], 1)

    def test_events_are_cut_at_the_window_edges(self):
        result = run_audit(ics("UID:a\nSUMMARY:跨年\nDTSTART;TZID=Asia/Taipei:20251231T220000\n"
                               "DTEND;TZID=Asia/Taipei:20260101T020000"), "2026-01-01", "2026-01-31")
        self.assertEqual(result["total_hours"], 2.0)
        outside = run_audit(ics("UID:a\nDTSTART:20250101T000000Z\nDTEND:20250101T010000Z"), "2026-01-01", "2026-01-31")
        self.assertEqual((outside["total_hours"], outside["stats"]["occurrences"]), (0, 0))

    def test_all_day_events_are_days_unless_hours_are_asked_for(self):
        text = ics("UID:a\nSUMMARY:研習\nDTSTART;VALUE=DATE:20260302\nDTEND;VALUE=DATE:20260305",
                   "UID:b\nSUMMARY:會議\nDTSTART;TZID=Asia/Taipei:20260302T100000\nDTEND;TZID=Asia/Taipei:20260302T110000")
        result = run_audit(text, "2026-03-01", "2026-03-31")
        self.assertEqual(result["all_day_days"], {ca.UNSORTED: 3})
        self.assertEqual(result["total_hours"], 1.0)
        counted = run_audit(text, "2026-03-01", "2026-03-31", all_day_hours=6)
        self.assertEqual(counted["total_hours"], 19.0)
        clipped = run_audit(text, "2026-03-04", "2026-03-31")
        self.assertEqual(clipped["all_day_days"], {ca.UNSORTED: 1})

    def test_an_event_of_a_day_or_longer_is_listed_apart(self):
        text = ics("UID:a\nSUMMARY:兩天營隊\nDTSTART;TZID=Asia/Taipei:20260307T090000\nDTEND;TZID=Asia/Taipei:20260308T180000")
        result = run_audit(text, "2026-03-01", "2026-03-31")
        self.assertEqual(result["total_hours"], 0)
        self.assertEqual(result["long_events"], {"count": 1, "hours": 33.0, "counted": False})
        self.assertEqual(run_audit(text, "2026-03-01", "2026-03-31", include_long=True)["total_hours"], 33.0)

    def test_first_matching_category_wins_and_calendar_name_counts(self):
        rules = {"categories": [{"name": "教學", "keywords": ["課"], "calendars": []},
                                {"name": "會議", "keywords": ["會", "meeting"], "calendars": []},
                                {"name": "家庭", "keywords": [], "calendars": ["家人"]}], "default": "其他"}
        text = ics("UID:a\nSUMMARY:課程會議\nDTSTART:20260302T010000Z\nDTEND:20260302T020000Z",
                   "UID:b\nSUMMARY:Team Meeting\nDTSTART:20260303T010000Z\nDTEND:20260303T030000Z",
                   "UID:c\nSUMMARY:接小孩\nDTSTART:20260304T010000Z\nDTEND:20260304T013000Z", name="家人")
        result = run_audit(text, "2026-03-01", "2026-03-31", rules)
        got = {r["category"]: (r["hours"], r["count"]) for r in result["categories"]}
        self.assertEqual(got, {"會議": (2.0, 1), "教學": (1.0, 1), "家庭": (0.5, 1)})
        self.assertEqual([r["category"] for r in result["categories"]], ["會議", "教學", "家庭"])   # most hours first
        self.assertAlmostEqual(sum(r["share"] for r in result["categories"]), 100.0, places=0)

    def test_overlapping_events_count_twice_in_total_and_once_in_distinct(self):
        text = ics("UID:a\nDTSTART:20260302T010000Z\nDTEND:20260302T030000Z",
                   "UID:b\nDTSTART:20260302T020000Z\nDTEND:20260302T040000Z")
        result = run_audit(text, "2026-03-01", "2026-03-31")
        self.assertEqual((result["total_hours"], result["distinct_hours"]), (4.0, 3.0))

    def test_free_time_can_be_left_out_and_bad_blocks_are_counted_not_fatal(self):
        text = ics("UID:a\nSUMMARY:提醒\nTRANSP:TRANSPARENT\nDTSTART:20260302T010000Z\nDTEND:20260302T020000Z",
                   "UID:b\nSUMMARY:沒有開始時間", "UID:c\nSUMMARY:零長度\nDTSTART:20260302T050000Z")
        self.assertEqual(run_audit(text, "2026-03-01", "2026-03-31")["total_hours"], 1.0)
        result = run_audit(text, "2026-03-01", "2026-03-31", skip_free=True)
        self.assertEqual(result["total_hours"], 0)
        self.assertEqual((result["skipped"]["free"], result["skipped"]["unreadable"], result["skipped"]["no_duration"]),
                         (1, 1, 1))

    def test_folded_lines_escaped_text_and_quoted_zone_names(self):
        text = ("BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:a\r\nSUMMARY:很長的\\, 標\r\n 題\\n第二行\r\n"
                "DTSTART;TZID=\"Asia/Taipei\":20260302T090000\r\nDTEND;TZID=\"Asia/Taipei\":20260302T100000\r\n"
                "BEGIN:VALARM\r\nTRIGGER:-PT10M\r\nDESCRIPTION:提醒\r\nEND:VALARM\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
        events, unreadable = ca.read_ics(text, TPE, [])
        self.assertEqual((len(events), unreadable), (1, 0))
        self.assertEqual(events[0]["title"], "很長的, 標題\n第二行")
        self.assertEqual(events[0]["start"], dt.datetime(2026, 3, 2, 9, tzinfo=TPE))

    def test_an_unknown_zone_name_falls_back_and_says_so(self):
        result = run_audit(ics("UID:a\nDTSTART;TZID=Mars/Olympus:20260302T090000\nDTEND;TZID=Mars/Olympus:20260302T100000"),
                           "2026-03-01", "2026-03-31")
        self.assertEqual(result["total_hours"], 1.0)
        self.assertTrue(any("Mars/Olympus" in w for w in result["warnings"]))


class JsonInputTest(unittest.TestCase):
    def audit(self, data, start="2026-03-01", end="2026-03-31", **options) -> dict:
        warnings: list = []
        events, unreadable = ca.read_json(data, TPE, warnings)
        ca.link_json_series(events)
        return ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), TPE, NO_RULES,
                        unreadable=unreadable, warnings=warnings, **options)

    def test_calendar_api_shape_with_a_series_and_one_changed_occurrence(self):
        data = {"items": [
            {"id": "s1", "summary": "讀書會", "start": {"dateTime": "2026-03-03T20:00:00+08:00", "timeZone": "Asia/Taipei"},
             "end": {"dateTime": "2026-03-03T21:00:00+08:00", "timeZone": "Asia/Taipei"},
             "recurrence": ["RRULE:FREQ=WEEKLY;COUNT=4", "EXDATE;TZID=Asia/Taipei:20260324T200000"]},
            {"id": "s1_20260310", "recurringEventId": "s1", "summary": "讀書會（延長）",
             "originalStartTime": {"dateTime": "2026-03-10T20:00:00+08:00"},
             "start": {"dateTime": "2026-03-10T20:00:00+08:00"}, "end": {"dateTime": "2026-03-10T22:30:00+08:00"}},
            {"id": "d1", "summary": "出差", "start": {"date": "2026-03-16"}, "end": {"date": "2026-03-18"}},
            {"id": "x1", "summary": "取消的", "status": "cancelled",
             "start": {"dateTime": "2026-03-05T10:00:00+08:00"}, "end": {"dateTime": "2026-03-05T11:00:00+08:00"}},
            {"id": "x2", "summary": "婉拒的", "attendees": [{"self": True, "responseStatus": "declined"}],
             "start": {"dateTime": "2026-03-06T10:00:00+08:00"}, "end": {"dateTime": "2026-03-06T11:00:00+08:00"}},
        ]}
        result = self.audit(data)
        self.assertEqual(result["total_hours"], 1 + 2.5 + 1)            # 03-03, changed 03-10, 03-17; 03-24 excluded
        self.assertEqual(result["all_day_days"], {ca.UNSORTED: 2})
        self.assertEqual((result["skipped"]["cancelled"], result["skipped"]["declined"]), (1, 1))

    def test_plain_shape_and_already_expanded_instances(self):
        data = [{"title": "寫作", "start": "2026-03-02T09:00:00+08:00", "end": "2026-03-02T11:00:00+08:00"},
                {"title": "站會", "start": "2026-03-02T01:00:00Z", "end": "2026-03-02T01:15:00Z", "recurringEventId": "m"},
                {"title": "站會", "start": "2026-03-03T09:00:00", "end": "2026-03-03T09:15:00", "recurringEventId": "m"},
                {"title": "每週回顧", "start": "2026-03-06T16:00:00+08:00", "end": "2026-03-06T17:00:00+08:00",
                 "rrule": "FREQ=WEEKLY"},
                {"title": "壞掉的", "start": "不是時間"}]
        result = self.audit(data)
        self.assertEqual(result["total_hours"], 2 + 0.25 + 0.25 + 4)    # 03-06, 13, 20, 27
        self.assertEqual(result["skipped"]["unreadable"], 1)

    def test_json_that_is_not_a_list_of_events_is_refused(self):
        with self.assertRaises(ca.InputError):
            ca.read_json({"kind": "nothing"}, TPE, [])


NYC = ZoneInfo("America/New_York")


class ReviewFixesTest(unittest.TestCase):
    """Faults an independent review found on 2026-12-30; every case here failed before the fix."""

    def json_audit(self, data, start, end, zone=NYC, **options) -> dict:
        warnings: list = []
        events, unreadable = ca.read_json(data, zone, warnings)
        ca.link_json_series(events)
        return ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), zone, NO_RULES,
                        unreadable=unreadable, warnings=warnings, **options)

    def ics_audit(self, text, start, end, zone=TPE) -> dict:
        warnings: list = []
        events, unreadable = ca.read_ics(text, zone, warnings)
        return ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), zone, NO_RULES,
                        unreadable=unreadable, warnings=warnings)

    NEW_YORK_SERIES = {"id": "s1", "summary": "NY weekly",
                       "start": {"dateTime": "2026-01-05T09:00:00-05:00", "timeZone": "America/New_York"},
                       "end": {"dateTime": "2026-01-05T10:00:00-05:00", "timeZone": "America/New_York"},
                       "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=MO", "EXDATE;TZID=America/New_York:20260706T090000"]}

    def test_a_time_with_an_offset_and_a_zone_name_follows_the_zone_through_summer(self):
        data = {"items": [
            self.NEW_YORK_SERIES,
            {"id": "s1_20260713", "recurringEventId": "s1", "summary": "NY weekly moved",
             "originalStartTime": {"dateTime": "2026-07-13T09:00:00-04:00", "timeZone": "America/New_York"},
             "start": {"dateTime": "2026-07-13T15:00:00-04:00"}, "end": {"dateTime": "2026-07-13T16:00:00-04:00"}},
            {"id": "s1_20260720", "recurringEventId": "s1", "status": "cancelled",
             "originalStartTime": {"dateTime": "2026-07-20T09:00:00-04:00"}}]}
        result = self.json_audit(data, "2026-07-01", "2026-07-31")
        self.assertEqual(result["stats"]["occurrences"], 2)             # 07-13 moved, 07-27; 07-06 excluded, 07-20 cancelled
        self.assertEqual(result["total_hours"], 2.0)
        self.assertEqual((result["skipped"]["cancelled"], result["skipped"]["unreadable"]), (1, 0))
        events, _ = ca.read_json({"items": [self.NEW_YORK_SERIES]}, TPE, [])
        found, _ = ca.series_occurrences(events[0], dt.datetime(2026, 8, 1, tzinfo=NYC), TPE)
        self.assertEqual({s.strftime("%H:%M") for s, _ in found}, {"09:00"})
        self.assertEqual(len({s.utcoffset() for s, _ in found}), 2)

    def test_an_offset_without_a_zone_name_is_read_in_the_given_zone_when_they_agree(self):
        data = [{"title": "weekly", "start": "2026-01-05T09:00:00-05:00", "end": "2026-01-05T10:00:00-05:00",
                 "rrule": "FREQ=WEEKLY"}]
        result = self.json_audit(data, "2026-07-06", "2026-07-06")
        self.assertEqual(result["total_hours"], 1.0)                    # 09:00 local: inside 07-06, not 10:00
        self.assertEqual(result["warnings"], [])
        other = [{"title": "weekly", "start": "2026-01-05T09:00:00+01:00", "end": "2026-01-05T10:00:00+01:00",
                  "rrule": "FREQ=WEEKLY"}]
        warned = self.json_audit(other, "2026-07-01", "2026-07-31")["warnings"]
        self.assertTrue(any("no zone name" in w for w in warned), warned)
        taipei = self.json_audit(other, "2026-07-01", "2026-07-31", zone=TPE)["warnings"]
        self.assertEqual(taipei, [])                                    # no clock change in the reader's zone: nothing to say

    def test_a_cancelled_date_that_has_no_start_is_taken_off_the_series(self):
        data = {"items": [
            {"id": "s1", "summary": "TP weekly", "start": {"dateTime": "2026-01-05T09:00:00+08:00", "timeZone": "Asia/Taipei"},
             "end": {"dateTime": "2026-01-05T10:00:00+08:00"}, "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=MO"]},
            {"id": "s1_20260720", "recurringEventId": "s1", "status": "cancelled",
             "originalStartTime": {"dateTime": "2026-07-20T09:00:00+08:00"}}]}
        result = self.json_audit(data, "2026-07-01", "2026-07-31", zone=TPE)
        self.assertEqual(result["stats"]["occurrences"], 3)
        self.assertEqual((result["skipped"]["cancelled"], result["skipped"]["unreadable"]), (1, 0))

    def test_a_rule_that_began_long_ago_still_reaches_the_window(self):
        for first in ("10000105", "00010101"):
            daily = ics(f"UID:a\nSUMMARY:old\nDTSTART:{first}T090000Z\nDTEND:{first}T100000Z\nRRULE:FREQ=DAILY")
            result = self.ics_audit(daily, "2026-01-01", "2026-12-31")
            self.assertEqual((result["stats"]["occurrences"], result["warnings"]), (365, []), first)
        cases = {"RRULE:FREQ=DAILY;INTERVAL=3": 121, "RRULE:FREQ=WEEKLY;BYDAY=MO,TH": 105, "RRULE:FREQ=WEEKLY;INTERVAL=2": 26,
                 "RRULE:FREQ=MONTHLY;BYDAY=-1FR": 12, "RRULE:FREQ=MONTHLY;INTERVAL=5": 2, "RRULE:FREQ=YEARLY": 1,
                 "RRULE:FREQ=YEARLY;INTERVAL=7": 0}
        for rule, wanted in cases.items():
            text = ics(f"UID:a\nSUMMARY:old\nDTSTART;TZID=Asia/Taipei:10000106T090000\n"
                       f"DTEND;TZID=Asia/Taipei:10000106T100000\n{rule}")
            slow = self.walk_from_the_first_date(text)
            result = self.ics_audit(text, "2026-01-01", "2026-12-31")
            self.assertEqual(result["stats"]["occurrences"], slow, rule)
            self.assertEqual(slow, wanted, rule)

    def walk_from_the_first_date(self, text) -> int:
        """The same count without the jump to the window, as the check on it."""
        events, _ = ca.read_ics(text, TPE, [])
        keep, ca.MAX_STEPS = ca.MAX_STEPS, 10 ** 7
        try:
            found, _ = ca.series_occurrences(events[0], dt.datetime(2027, 1, 1, tzinfo=TPE), TPE)
        finally:
            ca.MAX_STEPS = keep
        first = dt.datetime(2026, 1, 1, tzinfo=TPE)
        return sum(1 for s, e in found if e > first)

    def test_a_multi_day_occurrence_that_began_before_the_window_is_still_counted(self):
        text = ics("UID:a\nSUMMARY:long\nDTSTART;TZID=Asia/Taipei:20000105T220000\n"
                   "DTEND;TZID=Asia/Taipei:20000106T040000\nRRULE:FREQ=MONTHLY")
        result = self.ics_audit(text, "2026-03-06", "2026-03-06")
        self.assertEqual(result["total_hours"], 4.0)                    # 03-05 22:00 .. 03-06 04:00, cut at midnight

    def test_a_rule_that_runs_out_of_steps_is_named_not_counted_as_nothing(self):
        text = ics("UID:a\nSUMMARY:counted\nDTSTART:10000105T090000Z\nDTEND:10000105T100000Z\n"
                   "RRULE:FREQ=DAILY;COUNT=999999999")
        result = self.ics_audit(text, "2026-01-01", "2026-12-31")
        self.assertTrue(any("stopped after" in w and "counted" in w for w in result["warnings"]), result["warnings"])

    def test_a_rule_value_out_of_range_is_counted_once_and_the_rest_still_counts(self):
        good = "UID:g\nSUMMARY:good\nDTSTART:20260105T010000Z\nDTEND:20260105T020000Z\nRRULE:FREQ=DAILY;COUNT=3"
        for rule, word in (("FREQ=YEARLY;BYMONTH=13", "BYMONTH=13"), ("FREQ=DAILY;INTERVAL=9999999999", "INTERVAL"),
                           ("FREQ=MONTHLY;BYMONTHDAY=40", "BYMONTHDAY=40"), ("FREQ=MONTHLY;BYMONTHDAY=0", "BYMONTHDAY=0"),
                           ("FREQ=DAILY;COUNT=0", "COUNT")):
            bad = f"UID:b\nSUMMARY:bad\nDTSTART:20260105T090000Z\nDTEND:20260105T100000Z\nRRULE:{rule}"
            result = self.ics_audit(ics(bad, good), "2026-01-01", "2026-12-31")
            self.assertEqual(result["total_hours"], 4.0, rule)
            self.assertTrue(any("not expanded" in w and word in w for w in result["warnings"]), (rule, result["warnings"]))

    def test_dates_past_the_last_year_end_the_series_instead_of_the_run(self):
        text = ics("UID:a\nSUMMARY:far\nDTSTART:99981201T090000Z\nDTEND:99981201T100000Z\nRRULE:FREQ=MONTHLY;INTERVAL=11")
        result = self.ics_audit(text, "9998-01-01", "9999-12-30")
        self.assertEqual(result["stats"]["occurrences"], 2)

    def test_hours_of_an_event_across_a_clock_change_are_real_hours(self):
        text = ics("UID:d\nSUMMARY:dst\nDTSTART;TZID=America/New_York:20260308T010000\n"
                   "DTEND;TZID=America/New_York:20260308T040000",
                   "UID:f\nSUMMARY:fall\nDTSTART;TZID=America/New_York:20261101T010000\n"
                   "DTEND;TZID=America/New_York:20261101T030000")
        result = self.ics_audit(text, "2026-01-01", "2026-12-31", zone=NYC)
        by_title = {t: h for t, h, _ in result["titles"]}
        self.assertEqual(by_title, {"dst": 2.0, "fall": 3.0})
        self.assertEqual(result["total_hours"], result["distinct_hours"])

    def test_a_date_only_exdate_takes_that_day_off_a_timed_series(self):
        got = starts("UID:a\nDTSTART;TZID=Asia/Taipei:20260130T090000\nDTEND;TZID=Asia/Taipei:20260130T100000\n"
                     "RRULE:FREQ=MONTHLY;BYDAY=-1FR\nEXDATE;VALUE=DATE:20260227", "2026-03-31")
        self.assertEqual(got, ["2026-01-30", "2026-03-27"])

    # --- EXDATE of another kind than the event (second re-check, 2026-12-30) ---
    # RFC 5545 section 3.8.5.1 lets EXDATE be a DATE or a DATE-TIME and does not ask for the kind
    # DTSTART has; by the letter a date equals no start time, so nothing would be excluded. The
    # standard does not settle it and libraries differ (libical and ical.js compare the day and
    # drop the occurrence, python-dateutil reads the date as midnight and keeps it). This script
    # counts hours, so it compares the day ON PURPOSE, both ways and for RDATE too, and says so
    # with a WARN every time. These tests pin that choice; they are not a reading of the standard.

    LAST_FRIDAY = ("UID:a\nSUMMARY:lastfri\nDTSTART;TZID=Asia/Taipei:20260130T090000\n"
                   "DTEND;TZID=Asia/Taipei:20260130T100000\nRRULE:FREQ=MONTHLY;BYDAY=-1FR\n")

    def test_a_date_exdate_on_a_timed_series_is_dropped_with_a_warning(self):
        result = self.ics_audit(ics(self.LAST_FRIDAY + "EXDATE;VALUE=DATE:20260227"), "2026-01-01", "2026-12-31")
        self.assertEqual(result["total_hours"], 11.0)                   # 12 Fridays, that day off
        notes = [w for w in result["warnings"] if "EXDATE of another kind" in w]
        self.assertEqual(len(notes), 1, result["warnings"])
        self.assertIn("a date on a timed event", notes[0])
        self.assertIn("1 occurrence(s) left out", notes[0])
        self.assertIn("start=2026-01-30T09:00", notes[0])
        self.assertNotIn("lastfri", notes[0])
        lines = "\n".join(ca.report_lines(result))
        self.assertIn("WARN EXDATE of another kind", lines)
        exact = self.ics_audit(ics(self.LAST_FRIDAY + "EXDATE;TZID=Asia/Taipei:20260227T090000"), "2026-01-01", "2026-12-31")
        self.assertEqual((exact["total_hours"], exact["warnings"]), (11.0, []))     # the usual spelling: no warning
        miss = self.ics_audit(ics(self.LAST_FRIDAY + "EXDATE;VALUE=DATE:20260226"), "2026-01-01", "2026-12-31")
        self.assertEqual((miss["total_hours"], miss["warnings"]), (12.0, []))       # a day with no occurrence: nothing to say

    def test_a_timed_exdate_on_an_all_day_series_takes_that_day_off_too(self):
        text = ics("UID:a\nSUMMARY:allday\nDTSTART;VALUE=DATE:20260105\nDTEND;VALUE=DATE:20260106\n"
                   "RRULE:FREQ=WEEKLY;COUNT=4\nEXDATE:20260112T000000")
        result = self.ics_audit(text, "2026-01-01", "2026-01-31")
        self.assertEqual(result["all_day_days"], {ca.UNSORTED: 3})
        self.assertTrue(any("a time on an all-day event" in w and "1 occurrence(s)" in w for w in result["warnings"]),
                        result["warnings"])
        utc = text.replace("EXDATE:20260112T000000", "EXDATE:20260111T160000Z")      # the same Taipei midnight, written in UTC
        self.assertEqual(self.ics_audit(utc, "2026-01-01", "2026-01-31")["all_day_days"], {ca.UNSORTED: 3})

    def test_an_rdate_on_a_day_a_date_exdate_took_off_is_left_out_as_well(self):
        text = ics(self.LAST_FRIDAY + "EXDATE;VALUE=DATE:20260227\nRDATE;TZID=Asia/Taipei:20260227T150000,20260228T150000")
        result = self.ics_audit(text, "2026-01-01", "2026-12-31")
        self.assertEqual(result["total_hours"], 12.0)                   # 11 Fridays + 02-28; 02-27 15:00 is off
        self.assertTrue(any("2 occurrence(s) left out" in w for w in result["warnings"]), result["warnings"])
        alone = ics("UID:b\nSUMMARY:no rule\nDTSTART;TZID=Asia/Taipei:20260302T090000\nDTEND;TZID=Asia/Taipei:20260302T100000\n"
                    "RDATE;TZID=Asia/Taipei:20260304T090000,20260305T090000\nEXDATE;VALUE=DATE:20260305")
        result = self.ics_audit(alone, "2026-03-01", "2026-03-31")
        self.assertEqual(result["total_hours"], 2.0)
        self.assertTrue(any("EXDATE of another kind" in w for w in result["warnings"]), result["warnings"])

    def test_the_day_of_a_date_exdate_is_the_day_on_the_reader_s_clock(self):
        # 16:30Z on Mondays is 00:30 on Tuesdays in Taipei; the date names the Taipei day.
        text = ics("UID:a\nSUMMARY:utc\nDTSTART:20260105T163000Z\nDTEND:20260105T173000Z\nRRULE:FREQ=WEEKLY;COUNT=4\n"
                   "EXDATE;VALUE=DATE:20260113")
        self.assertEqual(self.ics_audit(text, "2026-01-01", "2026-02-15")["total_hours"], 3.0)
        # With a zone name the day is the one on that zone's clock (22:00 Monday in New York).
        text = ics("UID:a\nSUMMARY:nyc\nDTSTART;TZID=America/New_York:20260105T220000\n"
                   "DTEND;TZID=America/New_York:20260105T230000\nRRULE:FREQ=WEEKLY;COUNT=4\nEXDATE;VALUE=DATE:20260112")
        self.assertEqual(self.ics_audit(text, "2026-01-01", "2026-02-15")["total_hours"], 3.0)

    def test_an_event_in_the_hour_the_clocks_skip_is_counted_not_dropped(self):
        text = ics("UID:a\nSUMMARY:early\nDTSTART;TZID=America/New_York:20260301T023000\n"
                   "DTEND;TZID=America/New_York:20260301T033000\nRRULE:FREQ=DAILY;COUNT=14")
        result = self.ics_audit(text, "2026-03-01", "2026-03-14", zone=NYC)
        self.assertEqual((result["stats"]["occurrences"], result["skipped"]["no_duration"]), (14, 0))
        self.assertEqual(result["total_hours"], 14.0)
        self.assertTrue(any("hour the clocks skip" in w for w in result["warnings"]), result["warnings"])
        single = ics("UID:s\nSUMMARY:one\nDTSTART;TZID=America/New_York:20260308T023000\nDTEND;TZID=America/New_York:20260308T033000")
        self.assertEqual(self.ics_audit(single, "2026-03-08", "2026-03-08", zone=NYC)["total_hours"], 1.0)
        empty = ics("UID:z\nSUMMARY:zero\nDTSTART;TZID=America/New_York:20260310T090000\nDTEND;TZID=America/New_York:20260310T090000")
        self.assertEqual(self.ics_audit(empty, "2026-03-10", "2026-03-10", zone=NYC)["skipped"]["no_duration"], 1)

    def test_a_duration_in_hours_is_time_that_really_passes(self):
        text = ics("UID:a\nSUMMARY:night\nDTSTART;TZID=America/New_York:20261001T000000\nDURATION:PT2H\n"
                   "RRULE:FREQ=MONTHLY;BYMONTHDAY=1;COUNT=3")                # 11-01 is the night the clocks go back
        self.assertEqual(self.ics_audit(text, "2026-10-01", "2026-12-31", zone=NYC)["total_hours"], 6.0)

    def test_rdate_adds_dates_once_and_a_period_is_named(self):
        text = ics("UID:a\nSUMMARY:extra\nDTSTART;TZID=Asia/Taipei:20260302T090000\nDTEND;TZID=Asia/Taipei:20260302T100000\n"
                   "RRULE:FREQ=WEEKLY;COUNT=2\n"
                   "RDATE;TZID=Asia/Taipei:20260309T090000,20260320T140000,20260320T140000\n"
                   "RDATE;TZID=Asia/Taipei:20260321T140000\nEXDATE;TZID=Asia/Taipei:20260321T140000\n"
                   "RDATE;VALUE=PERIOD:20260325T010000Z/20260325T030000Z\nRDATE;VALUE=DATE:20260328")
        result = self.ics_audit(text, "2026-03-01", "2026-03-31")
        self.assertEqual(result["total_hours"], 3.0)                    # 03-02, 03-09 (rule and RDATE: once), 03-20
        self.assertTrue(any("period" in w for w in result["warnings"]), result["warnings"])
        self.assertTrue(any("another kind" in w for w in result["warnings"]), result["warnings"])
        alone = ics("UID:b\nSUMMARY:no rule\nDTSTART:20260302T010000Z\nDTEND:20260302T020000Z\n"
                    "RDATE:20260302T010000Z,20260304T010000Z,20260305T010000Z\nEXDATE:20260305T010000Z")
        self.assertEqual(self.ics_audit(alone, "2026-03-01", "2026-03-31")["total_hours"], 2.0)

    def test_this_and_future_moves_every_later_date(self):
        series = ("UID:a\nSUMMARY:weekly\nDTSTART;TZID=Asia/Taipei:20260302T090000\n"
                  "DTEND;TZID=Asia/Taipei:20260302T100000\nRRULE:FREQ=WEEKLY;COUNT=5")
        later = ("UID:a\nSUMMARY:weekly (later, longer)\nRECURRENCE-ID;RANGE=THISANDFUTURE;TZID=Asia/Taipei:20260316T090000\n"
                 "DTSTART;TZID=Asia/Taipei:20260316T140000\nDTEND;TZID=Asia/Taipei:20260316T160000")
        result = self.ics_audit(ics(series, later), "2026-03-01", "2026-04-30")
        self.assertEqual(result["total_hours"], 2 * 1 + 3 * 2)          # 03-02, 03-09 as before; 03-16, 23, 30 two hours
        self.assertEqual(result["warnings"], [])
        day = self.ics_audit(ics(series, later), "2026-03-30", "2026-03-30")
        self.assertEqual(day["titles"][0][0], "weekly (later, longer)")
        stop = later.replace("SUMMARY:weekly (later, longer)", "SUMMARY:stopped\nSTATUS:CANCELLED")
        ended = self.ics_audit(ics(series, stop), "2026-03-01", "2026-04-30")
        self.assertEqual(ended["total_hours"], 2.0)                     # nothing from 03-16 on


class CommandLineTest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=60)

    def test_table_titles_and_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            cal = Path(tmp) / "year.ics"
            cal.write_text(ics(AuditTest.WEEKLY, "UID:b\nSUMMARY:Team sync\nDTSTART:20260302T010000Z\nDTEND:20260302T020000Z"),
                           encoding="utf-8")
            rules = Path(tmp) / "rules.json"
            rules.write_text(json.dumps({"categories": [{"name": "教學", "keywords": ["課"]},
                                                        {"name": "會議", "keywords": ["sync"]}], "default": "其他"}),
                             encoding="utf-8")
            before = sorted(p.name for p in Path(tmp).iterdir())
            run = self.run_cli(str(cal), "--start", "2026-03-01", "--end", "2026-03-31", "--categories", str(rules),
                               "--titles", "5")
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("WINDOW 2026-03-01 .. 2026-03-31 zone=Asia/Taipei", run.stdout)
            self.assertRegex(run.stdout, r"教學\s+8\.0\s+88\.9%\s+4")
            self.assertRegex(run.stdout, r"會議\s+1\.0\s+11\.1%\s+1")
            self.assertIn("TOTAL hours=9.0 distinct_hours=9.0", run.stdout)
            self.assertIn("週三數學課", run.stdout)                       # only because --titles was given
            plain = self.run_cli(str(cal), "--start", "2026-03-01", "--end", "2026-03-31")
            self.assertNotIn("週三數學課", plain.stdout)
            self.assertIn("沒有給 --categories", plain.stdout)
            as_json = self.run_cli(str(cal), "--start", "2026-03-01", "--end", "2026-03-31", "--json")
            data = json.loads(as_json.stdout)
            self.assertEqual((data["total_hours"], data["titles"]), (9.0, []))
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), before)   # nothing written

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.ics"
            empty.write_text("BEGIN:VCALENDAR\r\nEND:VCALENDAR\r\n", encoding="utf-8")
            self.assertEqual(self.run_cli(str(empty)).returncode, 1)
            text = Path(tmp) / "notes.txt"
            text.write_text("hello", encoding="utf-8")
            self.assertEqual(self.run_cli(str(text)).returncode, 2)
            self.assertEqual(self.run_cli(str(Path(tmp) / "missing.ics")).returncode, 2)
            self.assertEqual(self.run_cli(str(empty), "--zone", "Nowhere/None").returncode, 2)
            self.assertEqual(self.run_cli(str(empty), "--start", "2026-03-02", "--end", "2026-03-01").returncode, 2)
            self.assertEqual(self.run_cli("--help").returncode, 0)

    def test_the_script_opens_no_network_connection(self):
        source = SCRIPT.read_text(encoding="utf-8")
        for name in ("socket", "urllib", "http.client", "requests", "subprocess"):
            self.assertNotRegex(source, rf"(?m)^\s*(?:import|from)\s+{name}\b")


class NightFixes20270101(unittest.TestCase):
    """2027-01-01 晚修：用 UTC 寫的重複活動每筆一行警告（一本公開行事曆一週 432 行）；分類規則鍵名寫錯沒有提醒。"""

    LA = ZoneInfo("America/Los_Angeles")

    def utc_series(self, uid, first, count=None):
        return (f"UID:{uid}\nSUMMARY:sync {uid}\nDTSTART:{first}T170000Z\nDTEND:{first}T180000Z\n"
                "RRULE:FREQ=WEEKLY" + (f";COUNT={count}" if count else ""))

    def audit_la(self, text, **options):
        warnings: list = []
        events, unreadable = ca.read_ics(text, self.LA, warnings)
        return ca.audit(events, dt.date(2026, 6, 1), dt.date(2026, 6, 7), self.LA, NO_RULES,
                        unreadable=unreadable, warnings=warnings, **options)

    def offset_lines(self, result):
        return [w for w in result["warnings"] if "UTC offset" in w]

    def test_many_utc_series_are_one_line_with_a_count(self):
        text = ics(*[self.utc_series(f"s{n}", "20260105") for n in range(6)],
                   self.utc_series("old", "20210104", count=3))            # 2021 年就結束的系列：不在視窗裡，不提
        result = self.audit_la(text)
        lines = self.offset_lines(result)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("6 repeating events in the window", lines[0])
        self.assertIn("+3 more", lines[0])
        self.assertEqual(lines[0].count(" id="), 3)
        self.assertEqual(result["stats"]["occurrences"], 6)                # 數字不受影響
        every = self.offset_lines(self.audit_la(text, verbose=True))
        self.assertEqual((len(every), every[0].count(" id=")), (1, 6))
        self.assertNotIn("more", every[0])

    def test_one_series_keeps_the_single_event_wording_and_none_says_nothing(self):
        lines = self.offset_lines(self.audit_la(ics(self.utc_series("only", "20260105"))))
        self.assertEqual(len(lines), 1)
        self.assertIn("a repeating event carries a UTC offset", lines[0])
        self.assertEqual(self.offset_lines(self.audit_la(ics(self.utc_series("old", "20210104", count=3)))), [])
        named = ("UID:z\nSUMMARY:named zone\nDTSTART;TZID=America/Los_Angeles:20260105T090000\n"
                 "DTEND;TZID=America/Los_Angeles:20260105T100000\nRRULE:FREQ=WEEKLY")
        self.assertEqual(self.offset_lines(self.audit_la(ics(named))), [])

    def rules_file(self, tmp, data):
        path = Path(tmp) / "rules.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def test_a_misspelt_rule_key_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            notes = ca.load_rules(self.rules_file(tmp, {"categories": [{"name": "課程", "match": 123}], "catagories": []}))["notes"]
            self.assertEqual(len(notes), 3, notes)
            self.assertTrue(any("catagories" in n for n in notes))
            self.assertTrue(any("match" in n and "category 1" in n for n in notes))
            self.assertTrue(any("nothing can ever fall in it" in n for n in notes))
            cal = Path(tmp) / "a.ics"
            cal.write_text(ics(AuditTest.WEEKLY), encoding="utf-8")
            fake = {"HOME": str(Path(tmp) / "home"), "AGENT_DATA_HOME": str(Path(tmp) / "data")}
            run = subprocess.run([sys.executable, "-B", str(SCRIPT), str(cal), "--start", "2026-03-01", "--end", "2026-03-31",
                                  "--categories", str(Path(tmp) / "rules.json")], capture_output=True, text=True, timeout=60,
                                 env={**__import__("os").environ, **fake})
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("WARN category 1 of the rules rules.json has a key that is not read: match", run.stdout)

    def test_well_formed_rules_and_remark_keys_say_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = {"about": "說明", "categories": [{"name": "教學", "keywords": ["課"], "note": "自己的備註"},
                                                   {"name": "工作", "calendars": ["工作"]}], "default": "其他"}
            self.assertEqual(ca.load_rules(self.rules_file(tmp, good))["notes"], [])
        self.assertEqual(ca.load_rules(ca.DEFAULT_RULES)["notes"], [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_CALENDAR_AUDIT_PY_8183B0C8D3

# agent-weekly-review/tests/test_calendar_inputs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_calendar_inputs.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_calendar_inputs.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_CALENDAR_INPUTS_PY_7AF90D2B36'
"""calendar_audit.py：2027-01-01 實測後補的部分。Windows 時區名稱、Exchange 把全天系列的改期寫成有時間、
多本行事曆分本統計與「哪幾本算自己的」、MCP 回的文字清單、規則檔錯誤訊息、預設分類、標題不進對話。

全部用這裡寫的假資料。最後一個類別是選配：這台電腦有實測時下載的公開 .ics 才跑（21 組），沒有就跳過。
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "calendar_audit.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
import calendar_audit as ca  # noqa: E402

TPE = ZoneInfo("Asia/Taipei")
NO_RULES = {"categories": [], "default": ca.UNSORTED}


def ics(*events: str, name: str = "") -> str:
    head = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n" + (f"X-WR-CALNAME:{name}\r\n" if name else "")
    return head + "".join("BEGIN:VEVENT\r\n" + e.strip().replace("\n", "\r\n") + "\r\nEND:VEVENT\r\n"
                          for e in events) + "END:VCALENDAR\r\n"


def audit(text: str, start: str, end: str, zone=TPE, **options) -> dict:
    warnings: list = []
    events, unreadable = ca.read_ics(text, zone, warnings)
    return ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), zone, NO_RULES,
                    unreadable=unreadable, warnings=warnings, **options)


class WindowsZoneNames(unittest.TestCase):
    def test_common_windows_names_map_to_the_iana_zone(self):
        for name, iana in (("Taipei Standard Time", "Asia/Taipei"), ("China Standard Time", "Asia/Shanghai"),
                           ("Pacific Standard Time", "America/Los_Angeles"), ("W. Europe Standard Time", "Europe/Berlin"),
                           ("Tokyo Standard Time", "Asia/Tokyo"), ("GMT Standard Time", "Europe/London"),
                           ('"Eastern Standard Time"', "America/New_York"), ("pacific standard time", "America/Los_Angeles")):
            self.assertEqual(str(ca.zone_of(name, None)), iana, name)
        self.assertEqual(len(ca.WINDOWS_ZONES), len({k.lower() for k in ca.WINDOWS_ZONES}))
        for iana in set(ca.WINDOWS_ZONES.values()):
            ZoneInfo(iana)                                   # every target is a zone this Python knows

    def test_a_pacific_meeting_lands_on_the_right_taipei_day(self):
        text = ics("UID:a\nSUMMARY:standup\nDTSTART;TZID=Pacific Standard Time:20200915T183000\n"
                   "DTEND;TZID=Pacific Standard Time:20200915T190000")
        same_day = audit(text, "2020-09-15", "2020-09-15")
        next_day = audit(text, "2020-09-16", "2020-09-16")
        self.assertEqual((same_day["total_hours"], next_day["total_hours"]), (0.0, 0.5))   # 18:30 PDT 是台北隔天 09:30
        self.assertEqual(same_day["warnings"] + next_day["warnings"], [])

    def test_a_display_name_with_an_offset_uses_that_offset_and_says_so(self):
        text = ics('UID:a\nSUMMARY:call\nDTSTART;TZID="(GMT+10:00) Somewhere Else":20201028T133000\n'
                   'DTEND;TZID="(GMT+10:00) Somewhere Else":20201028T150000')
        got = audit(text, "2020-10-28", "2020-10-28")
        self.assertEqual(got["total_hours"], 1.5)            # 13:30 at +10:00 is 11:30 in Taipei, same day
        self.assertTrue(any("UTC+10:00" in w and "daylight" in w for w in got["warnings"]), got["warnings"])
        for shown, iana in (('"(GMT+10:00) Canberra, Melbourne, Sydney"', "Australia/Sydney"),
                            ("(UTC-05:00) Eastern Time (US and Canada)", "America/New_York"),
                            ("(UTC-05:00) Eastern Time (US & Canada)", "America/New_York"),
                            ("(GMT+10.00) Canberra/Melbourne/Sydney", "Australia/Sydney"), ("(UTC+08:00) Taipei", "Asia/Taipei")):
            self.assertEqual(str(ca.zone_of(shown, None)), iana, shown)      # the place, so summer time is right
        early = ics('UID:a\nSUMMARY:call\nDTSTART;TZID="(UTC-05:00) Eastern Time (US & Canada)":20201102T133000\n'
                    'DTEND;TZID="(UTC-05:00) Eastern Time (US & Canada)":20201102T150000')
        self.assertEqual(audit(early, "2020-11-03", "2020-11-03")["total_hours"], 1.5)     # 台北是隔天 02:30

    def test_a_name_nobody_knows_still_warns_and_never_passes_quietly(self):
        text = ics("UID:a\nSUMMARY:x\nDTSTART;TZID=Customized Time Zone:20261005T090000\nDTEND;TZID=Customized Time Zone:20261005T100000")
        got = audit(text, "2026-10-05", "2026-10-05")
        self.assertEqual(got["total_hours"], 1.0)
        self.assertTrue(any("unknown time zone 'Customized Time Zone'" in w for w in got["warnings"]))


class ExchangeMovedAllDay(unittest.TestCase):
    SERIES = ("RRULE:FREQ=WEEKLY;UNTIL=20260817T220000Z;INTERVAL=1;BYDAY=TU,TH;WKST=MO\nUID:moved\nSUMMARY:全天系列\n"
              "DTSTART;VALUE=DATE:20260219\nDTEND;VALUE=DATE:20260220")
    MOVED = ("UID:moved\nRECURRENCE-ID;TZID=W. Europe Standard Time:20260226T000000\nSUMMARY:全天系列\n"
             "DTSTART;VALUE=DATE:20260227\nDTEND;VALUE=DATE:20260228")

    def days(self, start, end, moved=None):
        got = audit(ics(self.SERIES, moved or self.MOVED), start, end, ZoneInfo("Europe/Berlin"))
        return sum(got["all_day_days"].values()), got["stats"]["occurrences"], got["warnings"]

    def test_the_moved_day_is_counted_once_and_the_reading_is_named(self):
        days, occurrences, warnings = self.days("2026-02-26", "2026-02-27")
        self.assertEqual((days, occurrences), (1, 1))
        self.assertTrue(any("RECURRENCE-ID" in w and "that day" in w for w in warnings), warnings)
        self.assertEqual(self.days("2026-02-26", "2026-02-26")[0], 0)          # 02-26 那次已經移走
        self.assertEqual(self.days("2026-02-27", "2026-02-27")[0], 1)
        self.assertEqual(self.days("2026-02-19", "2026-03-05")[0], 5)          # 19、24、(26→27)、3/3、3/5

    def test_written_as_a_date_it_was_already_right_and_has_no_warning(self):
        as_date = self.MOVED.replace("RECURRENCE-ID;TZID=W. Europe Standard Time:20260226T000000",
                                     "RECURRENCE-ID;VALUE=DATE:20260226")
        days, _, warnings = self.days("2026-02-26", "2026-02-27", as_date)
        self.assertEqual((days, warnings), (1, []))

    def test_a_date_on_a_timed_series_is_read_as_that_day_too(self):
        series = "UID:t\nSUMMARY:課\nDTSTART;TZID=Asia/Taipei:20260302T090000\nDTEND;TZID=Asia/Taipei:20260302T100000\nRRULE:FREQ=DAILY;COUNT=3"
        moved = "UID:t\nRECURRENCE-ID;VALUE=DATE:20260303\nSUMMARY:課（改下午）\nDTSTART;TZID=Asia/Taipei:20260303T140000\nDTEND;TZID=Asia/Taipei:20260303T160000"
        got = audit(ics(series, moved), "2026-03-02", "2026-03-04")
        self.assertEqual((got["total_hours"], got["stats"]["occurrences"]), (4.0, 3))
        self.assertTrue(any("RECURRENCE-ID" in w for w in got["warnings"]))


MCP_TEXT = '''Successfully retrieved 4 events from calendar 'family@example.com' for user@example.com:
- "數學課" (Starts: 2026-12-31T16:00:00+08:00 [Asia/Taipei; weekday: Thursday; ISO weekday: 4], Ends: 2026-12-31T17:30:00+08:00 [Asia/Taipei; weekday: Thursday; ISO weekday: 4]) ID: abc123 | Link: https://calendar.example.com/event?eid=abc
- "晚餐 (和王小明), 地點未定" (Starts: 2026-12-30T10:00:00Z, Ends: 2026-12-30T12:00:00Z) ID: def456 | Link: https://calendar.example.com/event?eid=def
- "元旦" (Starts: 2027-01-01, Ends: 2027-01-02) ID: ghi789 | Link: https://calendar.example.com/event?eid=ghi
- "" (Starts: 2026-12-29T09:00:00+08:00, Ends: 2026-12-29T09:30:00+08:00) ID: jkl | Link: https://calendar.example.com/event?eid=jkl
'''


class Cli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def file(self, name: str, text: str) -> str:
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def run_cli(self, *args: str, config: str | None = None) -> subprocess.CompletedProcess:
        env = {**os.environ, "CALENDAR_AUDIT_CONFIG": config or str(self.tmp / "no-config.json")}
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=60, env=env)

    WINDOW = ("--start", "2026-12-01", "--end", "2027-01-01")


class McpText(Cli):
    def test_the_text_list_is_read_directly(self):
        run = self.run_cli(self.file("events.txt", MCP_TEXT), *self.WINDOW, "--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        data = json.loads(run.stdout)
        self.assertEqual((data["total_hours"], data["stats"]["events_read"], data["all_day_days"]),
                         (4.0, 4, {ca.UNSORTED: 1}))
        self.assertEqual([row["calendar"] for row in data["by_calendar"]], ["family@example.com"])

    def test_content_that_reads_as_no_event_is_an_error_not_an_empty_table(self):
        for name, text in (("a.txt", "- 數學課 Starts: 2026-12-31T16:00 Ends: 17:30\n- 晚餐 Starts 12/30\n"),
                           ("b.txt", MCP_TEXT.replace("retrieved 4 events", "retrieved 6 events")),
                           ("c.txt", MCP_TEXT + '- "壞的" (Starts: tomorrow, Ends: later) ID: x\n')):
            run = self.run_cli(self.file(name, text), *self.WINDOW)
            self.assertEqual(run.returncode, 2, name)
            self.assertIn("ERROR", run.stderr)
            self.assertNotIn("數學課", run.stderr)           # the message names no title
        none = self.run_cli(self.file("none.txt", "No events found in calendar 'x@example.com' for the given range.\n"), *self.WINDOW)
        self.assertEqual(none.returncode, 1)


def cal_json(name: str, *rows) -> str:
    return json.dumps([{"title": t, "start": s, "end": e, "calendar": name} for t, s, e in rows], ensure_ascii=False)


class SeveralCalendars(Cli):
    def files(self):
        mine = self.file("mine.json", cal_json("我的", ("寫稿", "2026-12-07T09:00:00+08:00", "2026-12-07T12:00:00+08:00"),
                                               ("開會", "2026-12-08T09:00:00+08:00", "2026-12-08T10:00:00+08:00")))
        kids = self.file("kids.json", cal_json("孩子", ("鋼琴", "2026-12-07T09:00:00+08:00", "2026-12-07T19:00:00+08:00")))
        return mine, kids

    def test_without_a_choice_each_calendar_is_listed_and_nothing_is_added_up(self):
        run = self.run_cli(*self.files(), *self.WINDOW)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("有 2 本行事曆", run.stdout)
        self.assertIn("不加總", run.stdout)
        self.assertIn("=== CALENDAR 我的", run.stdout)
        self.assertIn("=== CALENDAR 孩子", run.stdout)
        self.assertIn("TOTAL hours=4.0", run.stdout)
        self.assertIn("TOTAL hours=10.0", run.stdout)
        self.assertNotIn("hours=14.0", run.stdout)
        data = json.loads(self.run_cli(*self.files(), *self.WINDOW, "--json").stdout)
        self.assertEqual((data["combined"], data["total_hours"]), (False, None))
        self.assertEqual({row["calendar"]: row["total_hours"] for row in data["by_calendar"]}, {"我的": 4.0, "孩子": 10.0})

    def test_mine_counts_only_the_named_calendars_and_still_lists_the_rest(self):
        run = self.run_cli(*self.files(), *self.WINDOW, "--mine", "我的")
        self.assertIn("MINE calendars=我的", run.stdout)
        self.assertIn("TOTAL hours=4.0 distinct_hours=4.0", run.stdout)
        self.assertRegex(run.stdout, r"BY_CALENDAR[^\n]*\n(?:.*\n)*?\s+孩子\s+mine=no\s+hours=10\.0")
        self.assertRegex(run.stdout, r"\s+我的\s+mine=yes\s+hours=4\.0")
        config = self.file("config.json", json.dumps({"mine": ["我的"]}))
        saved = self.run_cli(*self.files(), *self.WINDOW, config=config)
        self.assertIn("MINE calendars=我的", saved.stdout)
        self.assertIn("設定檔", saved.stdout)
        stale = self.file("stale.json", json.dumps({"mine": ["別台電腦的行事曆"]}))
        ignored = self.run_cli(*self.files(), *self.WINDOW, config=stale)
        self.assertIn("不加總", ignored.stdout)
        self.assertIn("WARN", ignored.stdout)
        wrong = self.run_cli(*self.files(), *self.WINDOW, "--mine", "沒有這本")
        self.assertEqual(wrong.returncode, 2)

    def test_list_calendars_prints_names_and_counts_only(self):
        run = self.run_cli(*self.files(), "--list-calendars")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertRegex(run.stdout, r"我的\s+events=2")
        self.assertRegex(run.stdout, r"孩子\s+events=1")
        self.assertNotIn("鋼琴", run.stdout)

    def test_a_label_names_a_file_that_has_no_calendar_name(self):
        path = self.file("plain.ics", ics("UID:a\nSUMMARY:x\nDTSTART:20261207T010000Z\nDTEND:20261207T020000Z"))
        run = self.run_cli(f"工作={path}", *self.WINDOW)
        self.assertRegex(run.stdout, r"工作\s+mine=unset\s+hours=1\.0")
        single = self.run_cli(path, *self.WINDOW)
        self.assertIn("TOTAL hours=1.0 distinct_hours=1.0", single.stdout)          # 一本時照舊有合計
        self.assertIn("BY_CALENDAR", single.stdout)


class SmallThings(Cli):
    ALLDAY = ics("UID:a\nSUMMARY:研習\nDTSTART;VALUE=DATE:20261207\nDTEND;VALUE=DATE:20261209",
                 "UID:b\nSUMMARY:課\nDTSTART:20261207T010000Z\nDTEND:20261207T040000Z")

    def test_all_day_hours_are_kept_apart_from_distinct(self):
        run = self.run_cli(self.file("a.ics", self.ALLDAY), *self.WINDOW, "--all-day-hours", "6")
        self.assertIn("TOTAL hours=15.0 (timed=3.0 all_day=12.0) distinct_hours=3.0", run.stdout)
        self.assertIn("distinct 只看有時間的活動", run.stdout)
        data = json.loads(self.run_cli(self.file("a.ics", self.ALLDAY), *self.WINDOW, "--all-day-hours", "6", "--json").stdout)
        self.assertEqual((data["timed_hours"], data["all_day_hours_total"], data["distinct_hours"]), (3.0, 12.0, 3.0))

    def test_rule_file_mistakes_say_what_is_wrong(self):
        cal = self.file("a.ics", self.ALLDAY)
        for text, words in (('{"categories": "教學"}', "must be a list"), ('{"categories": [{"keywords": ["課"]}]}', 'category 1 has no "name"'),
                            ("not json", "not JSON"), ('["教學"]', "must be an object"), ('{"default": "其他"}', 'no "categories"'),
                            ('{"categories": [{"name": "教學", "keywords": "課"}]}', '"keywords" of category 1 must be a list')):
            run = self.run_cli(cal, *self.WINDOW, "--categories", self.file("r.json", text))
            self.assertEqual(run.returncode, 2, text)
            self.assertIn(words, run.stderr, text)

    def test_default_categories_are_neutral_and_marked_unconfirmed(self):
        run = self.run_cli(self.file("a.ics", self.ALLDAY), *self.WINDOW, "--default-categories")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("預設分類", run.stdout)
        self.assertIn("未經本人確認", run.stdout)
        self.assertNotIn("沒有給 --categories", run.stdout)
        self.assertRegex(run.stdout, r"教學與課程\s+3\.0")
        both = self.run_cli(self.file("a.ics", self.ALLDAY), "--default-categories", "--categories", "x.json")
        self.assertEqual(both.returncode, 2)

    def test_warn_lines_and_json_never_carry_a_title_and_the_file_says_which_is_which(self):
        secret = "私人標題不可外流"
        cal = self.file("w.ics", ics(f"UID:abcdefgh-1234\nSUMMARY:{secret}\nDTSTART;TZID=Asia/Taipei:20261207T090000\n"
                                     "DTEND;TZID=Asia/Taipei:20261207T100000\nRRULE:FREQ=MONTHLY;BYDAY=MO;BYSETPOS=-1\n"
                                     "RDATE;VALUE=PERIOD:20261210T010000Z/20261210T020000Z", name="工作"))
        out = self.tmp / "t.txt"
        for extra in ((), ("--json",)):
            run = self.run_cli(cal, *self.WINDOW, *extra)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertNotIn(secret, run.stdout + run.stderr)
            self.assertIn("[cal=工作 start=2026-12-07T09:00 id=abcdefgh]", run.stdout)
            self.assertIn("not expanded", run.stdout)
        run = self.run_cli(cal, *self.WINDOW, "--titles-out", str(out))            # 不必加 --titles
        self.assertNotIn(secret, run.stdout + run.stderr)
        self.assertIn(f"[cal=工作 start=2026-12-07T09:00 id=abcdefgh]  {secret}", out.read_text(encoding="utf-8"))
        shown = self.run_cli(cal, *self.WINDOW, "--titles", "3")                    # 明確要求才印
        self.assertIn(secret, shown.stdout)

    def test_titles_go_to_a_file_not_to_the_conversation(self):
        out = self.tmp / "titles.txt"
        run = self.run_cli(self.file("a.ics", self.ALLDAY), *self.WINDOW, "--titles", "5", "--titles-out", str(out))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("課", run.stdout.replace("--titles", ""))
        self.assertIn(str(out), run.stdout)
        self.assertIn("課", out.read_text(encoding="utf-8"))
        self.assertEqual(out.stat().st_mode & 0o777, 0o600)


SAMPLES = Path(os.environ.get("CALENDAR_AUDIT_SAMPLES") or
               Path.home() / ".local/share/agent-tools/cache/實測-20270101/t6-自找素材/ics")
# (file, start, end, zone, occurrences, hours, all-day days): the numbers an independent expander gave on 2027-01-01.
EXPECTED = [
    ("apple-us-holiday.ics", "2026-01-01", "2026-12-31", "America/New_York", 46, 0, 46),
    ("apple-tw_zh.ics", "2026-01-01", "2026-12-31", "Asia/Taipei", 54, 0, 54),
    ("google-tw-holiday.ics", "2026-01-01", "2026-12-31", "Asia/Taipei", 33, 0, 33),
    ("apple-icloud-calconnect.ics", "2019-03-01", "2019-03-31", "America/Los_Angeles", 14, 12.0, 0),
    ("apple-icloud-calconnect.ics", "2018-01-01", "2018-12-31", "America/Los_Angeles", 221, 196.0, 14),
    ("apple-icloud-calconnect.ics", "2021-01-01", "2022-12-31", "Asia/Taipei", 277, 226.0, 30),
    ("apple-icloud-spectrum.ics", "2025-11-01", "2026-12-31", "Europe/Berlin", 10, 30.0, 0),
    ("google-kubernetes.ics", "2026-12-07", "2026-12-13", "America/Los_Angeles", 40, 32.9, 0),
    ("google-kubernetes.ics", "2026-03-01", "2026-03-31", "America/Los_Angeles", 152, 123.47, 1),
    ("google-kubernetes.ics", "2024-10-28", "2024-11-10", "Asia/Taipei", 54, 39.17, 0),
    ("outlook-uvm-1.ics", "2025-01-01", "2027-12-31", "America/New_York", 1, 0, 7),
    ("outlook-uvm-2.ics", "2026-07-01", "2027-06-30", "America/New_York", 51, 0, 51),
    ("outlook-uvm-3.ics", "2025-07-01", "2027-06-30", "America/New_York", 17, 0, 17),
    ("node-ical-fixtures/ms_timezones.ics", "2020-07-01", "2021-03-31", "Asia/Taipei", 137, 69.0, 0),
    ("node-ical-fixtures/ms_timezones.ics", "2020-07-01", "2021-03-31", "America/Los_Angeles", 137, 69.0, 0),
    ("node-ical-fixtures/outlook-custom-tz-exdate.ics", "2026-10-01", "2026-11-30", "Asia/Taipei", 5, 5.0, 0),
    ("node-ical-fixtures/outlook-custom-tz-exdate.ics", "2026-10-01", "2026-11-30", "America/New_York", 5, 5.0, 0),
    ("node-ical-fixtures/Office-2012-owa.ics", "2000-01-01", "2030-12-31", "Asia/Taipei", 89, 133.5, 0),
    ("node-ical-fixtures/exchange_whole_day_moved_recurrence.ics", "2000-01-01", "2030-12-31", "Europe/Berlin", 52, 0, 52),
    ("node-ical-fixtures/windows-quoted-tz-rrule.ics", "2000-01-01", "2030-12-31", "America/New_York", 10, 40.0, 0),
    ("node-ical-fixtures/tentative-apple-calendar.ics", "2000-01-01", "2030-12-31", "America/Vancouver", 3, 2.83, 0),
]


@unittest.skipUnless(SAMPLES.is_dir(), "the public .ics samples are not on this computer (set CALENDAR_AUDIT_SAMPLES)")
class PublicSamples(unittest.TestCase):
    def test_all_21_windows_match_the_independent_count(self):
        self.assertEqual(len(EXPECTED), 21)
        wrong = []
        for name, start, end, zone_name, occurrences, hours, days in EXPECTED:
            zone = ZoneInfo(zone_name)
            events, unreadable, warnings = ca.load_events(SAMPLES / name, zone)
            got = ca.audit(events, dt.date.fromisoformat(start), dt.date.fromisoformat(end), zone, NO_RULES,
                           include_long=True, unreadable=unreadable, warnings=warnings)
            seen = (got["stats"]["occurrences"], round(got["total_hours"], 2), sum(got["all_day_days"].values()))
            if seen != (occurrences, hours, days):
                wrong.append((name, start, zone_name, seen, (occurrences, hours, days)))
        self.assertEqual(wrong, [])

    def test_the_pacific_meeting_in_the_outlook_sample_is_on_the_taipei_next_day(self):
        zone = ZoneInfo("Asia/Taipei")
        events, unreadable, warnings = ca.load_events(SAMPLES / "node-ical-fixtures/ms_timezones.ics", zone)
        day = dt.date(2020, 9, 15)
        got = ca.audit(events, day, day, zone, NO_RULES, unreadable=unreadable, warnings=warnings)
        self.assertEqual((got["stats"]["occurrences"], got["total_hours"]), (1, 0.5))
        self.assertFalse(any("Pacific Standard Time" in w for w in got["warnings"]))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_CALENDAR_INPUTS_PY_7AF90D2B36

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


class SnapshotHealthTest(unittest.TestCase):
    """SNAPSHOT line: passes on the restore check's result and never stops the collection."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.sync = self.root / "sync"
        self.sync.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def fake(self, body: str) -> Path:
        script = self.root / "fake_verify.py"
        script.write_text("import sys, time\n" + body + "\n", encoding="utf-8")
        return script

    def test_ok_result_is_passed_on(self):
        script = self.fake("print('SNAPSHOTS x')\n"
                           "print('VERIFY snapshot=20261227-041251 age_days=2 sampled=22 restored_ok=22 changed=1 gone=0 failed=0 result=ok')")
        got = cws.snapshot_health(self.sync, verify_script=script)
        self.assertEqual((got["state"], got["snapshot"], got["age_days"], got["sampled"]), ("ok", "20261227-041251", 2, 22))
        line = cws.snapshot_report_lines(got)[0]
        self.assertTrue(line.startswith("SNAPSHOT latest=20261227-041251 age_days=2 restore=ok sampled=22 failed=0  ("), line)

    def test_failed_restore_lists_the_files(self):
        script = self.fake("print('  FAIL core-rules.md: content differs from a source that has not changed since the snapshot')\n"
                           "print('VERIFY snapshot=20261101-040000 age_days=58 sampled=22 restored_ok=21 changed=0 gone=0 failed=1 result=fail reason=too-old,file-failed')\n"
                           "sys.exit(1)")
        got = cws.snapshot_health(self.sync, verify_script=script)
        self.assertEqual((got["state"], got["failed"], got["reason"]), ("fail", 1, "too-old,file-failed"))
        lines = cws.snapshot_report_lines(got)
        self.assertIn("restore=fail", lines[0])
        self.assertIn("age_days=58", lines[0])
        self.assertIn("! FAIL core-rules.md", lines[1])

    def test_no_snapshot_prints_unknown_age(self):
        script = self.fake("print('VERIFY snapshot=none age_days=-1 sampled=0 restored_ok=0 changed=0 gone=0 failed=0 result=fail reason=no-complete-snapshot')\n"
                           "sys.exit(1)")
        line = cws.snapshot_report_lines(cws.snapshot_health(self.sync, verify_script=script))[0]
        self.assertIn("latest=none age_days=unknown restore=fail", line)
        self.assertIn("reason=no-complete-snapshot", line)

    def test_crash_timeout_missing_and_garbage_are_unknown_not_ok(self):
        cases = {
            "missing": (self.root / "nope.py", 5),
            "crash": (self.fake("raise SystemExit(7)"), 5),
        }
        for label, (script, timeout) in cases.items():
            got = cws.snapshot_health(self.sync, verify_script=script, timeout=timeout)
            self.assertEqual(got["state"], "unknown", label)
            self.assertTrue(got["reason"], label)
        slow = self.fake("time.sleep(30)")
        got = cws.snapshot_health(self.sync, verify_script=slow, timeout=1)
        self.assertEqual(got["state"], "unknown")
        self.assertIn("did not finish", got["reason"])
        junk = self.fake("print('VERIFY snapshot=x result=ok')")
        self.assertEqual(cws.snapshot_health(self.sync, verify_script=junk)["state"], "unknown")
        self.assertIn("restore=unknown", cws.snapshot_report_lines(got)[0])

    def test_real_check_and_whole_collection_with_a_broken_snapshot(self):
        import shutil
        import subprocess
        real = Path(cws.__file__).resolve().parents[2] / "cross-device-sync" / "scripts" / "verify-data-snapshot.py"
        if not real.is_file():
            self.skipTest("cross-device-sync is not next to this skill")
        (self.sync / "skills" / "cross-device-sync" / "scripts").mkdir(parents=True)
        shutil.copy2(real, self.sync / "skills" / "cross-device-sync" / "scripts" / real.name)
        (self.sync / "memories").mkdir()
        (self.sync / "core-rules.md").write_text("rules\n", encoding="utf-8")
        (self.sync / "memories" / "MEMORY.md").write_text("memory\n", encoding="utf-8")
        home = self.root / "home"
        dest = home / ".local" / "share" / "agent-tools" / "snapshots" / "codex_symlink"
        name = (dt.datetime.now() + dt.timedelta(seconds=2)).strftime("%Y%m%d-%H%M%S")
        shutil.copytree(self.sync, dest / name, copy_function=shutil.copy2)
        self.assertEqual(cws.snapshot_health(self.sync, home)["state"], "ok")
        (dest / name / "core-rules.md").write_text("", encoding="utf-8")
        got = cws.snapshot_health(self.sync, home)
        self.assertEqual((got["state"], got["failed"]), ("fail", 1))
        projects = self.root / "projects"
        projects.mkdir()
        run = subprocess.run([sys.executable, cws.__file__, "--projects-root", str(projects), "--sync-root", str(self.sync),
                              "--home", str(home)], capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(f"SNAPSHOT latest={name} age_days=0 restore=fail", run.stdout)
        self.assertIn("! FAIL core-rules.md: restored copy is empty", run.stdout)
        self.assertIn("TREND HEADER", run.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_COLLECT_WEEKLY_SIGNALS_PY_98F2969BD6

# agent-weekly-review/tests/test_review_helpers.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_review_helpers.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_review_helpers.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_REVIEW_HELPERS_PY_501FCA1400'
"""月復盤與確認關卡的小輔助（2027-01-01 實測後補）：MONTHLY 的後續週報與缺週、YEARLY 的缺月、
schedule_health.py --list、gate_count.py。全部用暫存資料夾裡的假資料。"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
import collect_weekly_signals as cws  # noqa: E402
import gate_count as gc  # noqa: E402
import schedule_health as sh  # noqa: E402

NOW = dt.datetime.now().astimezone()
STAMP = NOW.isoformat()


class Temp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class MonthlyFollowUp(Temp):
    def reports(self, *names):
        for name in names:
            self.write(f"reports/{name}", "# 週報\n")
        return self.root / "reports"

    def test_first_report_of_the_next_month_and_missing_weeks_are_named(self):
        folder = self.reports("2026-W49.md", "2026-W51.md", "2026-W52.md", "2026-W53.md", "2027-W01.md")
        got = cws.monthly_review(folder, dt.date(2027, 1, 12))
        self.assertEqual(got["reports"], ["2026-W49.md", "2026-W51.md", "2026-W52.md"])
        self.assertEqual(got["followup"], "2026-W53.md")          # 那一週的星期日是 2027-01-03
        self.assertEqual(got["missing_weeks"], ["2026-W50"])
        text = "\n".join(cws.monthly_lines(got))
        self.assertIn("followup: 2026-W53.md", text)
        self.assertIn("missing_weeks: 2026-W50", text)

    def test_weeks_before_the_first_report_ever_are_not_missing(self):
        # 2027-01-01 晚修：週報從 12 月第三週才開始寫，修之前第一、二週也被列成缺
        folder = self.reports("2026-W51.md", "2026-W53.md")
        got = cws.monthly_review(folder, dt.date(2027, 1, 12))
        self.assertEqual(got["missing_weeks"], ["2026-W52"])
        self.assertEqual(got["reports_began"], "2026-W51")
        self.assertIn("週報從 2026-W51 才開始", "\n".join(cws.monthly_lines(got)))
        # 反向：更早的月份就有週報，上個月第一、二週沒寫就是缺
        folder = self.reports("2026-W40.md")
        got = cws.monthly_review(folder, dt.date(2027, 1, 12))
        self.assertEqual(got["missing_weeks"], ["2026-W49", "2026-W50", "2026-W52"])
        self.assertIsNone(got["reports_began"])

    def test_no_later_report_yet_says_so(self):
        got = cws.monthly_review(self.reports("2026-W49.md", "2026-W50.md", "2026-W51.md", "2026-W52.md"), dt.date(2027, 1, 2))
        self.assertEqual((got["followup"], got["missing_weeks"]), (None, []))
        self.assertIn("followup: none", "\n".join(cws.monthly_lines(got)))

    def test_yearly_line_names_the_months_without_a_review(self):
        folder = self.reports("2026-W49.md", "2026-03_月復盤.md", "2026-11_月復盤.md")
        text = "\n".join(cws.monthly_lines(cws.monthly_review(folder, dt.date(2027, 1, 12))))
        self.assertIn("YEARLY due=yes year=2026 monthly_reviews=2", text)
        self.assertIn("files: 2026-03_月復盤.md, 2026-11_月復盤.md", text)
        self.assertIn("missing_months: 01 02 04 05 06 07 08 09 10 12", text)


class ScheduleList(Temp):
    def test_list_prints_every_job_even_when_all_are_ok(self):
        result = {"codex": {"status": "read", "jobs": [
            {"name": "每週整理", "rule": "FREQ=WEEKLY;BYDAY=MO", "last": "2026-12-28T06:00:00+00:00", "state": "ok", "why": ""}]},
            "claude": {"status": "read", "jobs": [
                {"name": "weekly-update-check", "rule": "0 4 * * 0", "last": None, "state": "ok", "why": "還沒到第一次執行的期限"}]},
            "antigravity": {"status": "missing", "jobs": []}}
        self.assertEqual(len(sh.report_lines(result)), 1)               # 平常全部正常只有一行
        lines = sh.list_lines(result)
        self.assertEqual(len(lines), 2)
        self.assertIn("codex: 每週整理（FREQ=WEEKLY;BYDAY=MO） state=ok last=2026-12-28", lines[0])
        self.assertIn("claude: weekly-update-check（0 4 * * 0） state=ok last=never", lines[1])

    def test_command_line_flag(self):
        run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "schedule_health.py"), "--home", str(self.root), "--list"],
                             capture_output=True, text=True, timeout=60)
        self.assertIn("JOBS 0", run.stdout)
        self.assertEqual(run.returncode, 3)


def claude(role: str, text: str = "", tool: str | None = None, answer: bool = False, stamp: str = STAMP) -> str:
    if answer:
        content = [{"type": "tool_result", "content": "選了第一個"}]
    else:
        content = [{"type": "text", "text": text}] + ([{"type": "tool_use", "name": tool, "input": {}}] if tool else [])
    return json.dumps({"type": role, "timestamp": stamp, "message": {"role": role, "content": content}}, ensure_ascii=False)


def codex(role: str, text: str, stamp: str = STAMP) -> str:
    return json.dumps({"timestamp": stamp, "type": "response_item",
                       "payload": {"type": "message", "role": role, "content": [{"type": "text", "text": text}]}}, ensure_ascii=False)


class GateCount(Temp):
    def home(self):
        old = (NOW - dt.timedelta(days=30)).isoformat()
        self.write(".claude/projects/p/a.jsonl", "\n".join([
            claude("assistant", "檔案改好了，要 commit 並推送嗎？"), claude("user", "好"),
            claude("assistant", "測試過了。要不要 commit？"), claude("user", "可以，但訊息改短一點"),          # 有修改，不算照原樣
            claude("assistant", "準備 push 到 origin，確認？"), claude("user", "<system-reminder>x</system-reminder> OK"),
            claude("assistant", "這是結果報告。"), claude("user", "再幫我看另一個檔"),                          # 不是停下來問
            claude("assistant", "要把舊檔移到垃圾桶嗎？"), claude("user", "不要"),
            claude("assistant", "請選一個方案", tool="AskUserQuestion"), claude("user", answer=True),
            claude("assistant", "要 commit 嗎？", stamp=old), claude("user", "好", stamp=old),                # 窗外
            "not json", '["list"]']))
        self.write(".codex/sessions/2027/01/01/s.jsonl", "\n".join([
            codex("assistant", "要我 commit 這些變更嗎？"), codex("user", "yes"),
            codex("user", "# AGENTS.md instructions 略"), codex("assistant", "完成。")]))
        (self.root / ".gemini/antigravity/conversations").mkdir(parents=True)
        return self.root

    def test_counts_stops_and_as_is_by_kind_and_never_quotes_the_talk(self):
        got = gc.count(7, self.home())
        claude_part, codex_part = got["agents"]["claude"], got["agents"]["codex"]
        self.assertEqual((claude_part["stops"], claude_part["as_is"], claude_part["ask_tool"]), (4, 2, 1))
        commit = claude_part["kinds"]["commit／push"]
        self.assertEqual((commit["stops"], commit["as_is"]), (3, 2))
        self.assertEqual(claude_part["kinds"]["刪除／垃圾桶"], {"stops": 1, "as_is": 0, "days": {}, "files": claude_part["kinds"]["刪除／垃圾桶"]["files"]})
        self.assertEqual((codex_part["stops"], codex_part["as_is"]), (1, 1))
        self.assertEqual(got["skipped"], ["antigravity"])
        text = "\n".join(gc.report_lines(got))
        self.assertIn("GATES days=7", text)
        self.assertRegex(text, r"claude\s+commit／push\s+stops=3 as_is=2")
        self.assertIn("a.jsonl", text)                       # 哪個對話檔，回去看前後文用
        self.assertIn("antigravity", text)
        # 只數兩家是已定的範圍（2027-01-02）：輸出不把 AntiGravity 寫成缺資料或待辦
        self.assertIn("antigravity 不列入：確認關卡只數 Claude 與 Codex 兩家（已定範圍，不是待辦）", text)
        for stale in ("沒數", "沒有資料", "? antigravity"):
            self.assertNotIn(stale, text)
        self.assertIn("已定的範圍，不是待補的缺口", gc.__doc__)
        for private in ("檔案改好了", "訊息改短一點", "移到垃圾桶嗎"):
            self.assertNotIn(private, text + json.dumps(got, ensure_ascii=False))

    def test_three_as_is_of_one_kind_is_marked_a_candidate_and_safety_kinds_never_are(self):
        rows = []
        for _ in range(3):
            rows += [claude("assistant", "要把摘要寫入筆記檔嗎？"), claude("user", "好")]
            rows += [claude("assistant", "要 commit 並 push 嗎？"), claude("user", "好")]
        self.write(".claude/projects/p/b.jsonl", "\n".join(rows))
        text = "\n".join(gc.report_lines(gc.count(7, self.root)))
        self.assertRegex(text, r"寫檔／寫入\s+stops=3 as_is=3.*候選")
        self.assertRegex(text, r"commit／push\s+stops=3 as_is=3.*安全關卡")
        self.assertNotRegex(text, r"commit／push[^\n]*<= 候選")

    AS_IS = ["好", "好的", "好啊", "好喔，照做", "可以", "可以。", "OK", "ok!", "okay 請繼續", "沒問題", "對", "是", "可", "行", "嗯", "嗯嗯",
             "y", "Y", "yes", "go ahead", "照做", "繼續", "確認", "確認，沒問題", "同意", "直接做", "都可以", "好 commit 吧", "approved"]
    NOT_AS_IS = ["好像不對", "對不起我要取消", "是否可以先看 diff", "行程表先給我", "可惜不行", "確認一下你說的是哪個檔",  # 複驗報告的 6 句
                 "不要", "no", "不行", "好嗎？", "可以嗎", "好，但是先備份", "好，另外加一行", "好，先給我看 diff", "可以，不過等一下",
                 "ok 但先不要 push", "是哪一個檔", "可是", "行不行", "對了還有一件事", "yesterday 的版本呢", "google 一下", "好？",
                 "確認取消", "繼續之前讓我看看", "好，不用了", "沒問題嗎", "y/n", "好的" + "，謝謝" * 10, ""]

    def test_as_is_needs_a_whole_agree_word_and_no_negation_question_or_look_first(self):
        """複驗 M3：開頭字剛好是 好／對／是／行／可／確認 的否定、疑問、要求先看，都不算照原樣放行。"""
        self.assertGreaterEqual(len(self.AS_IS), 12)
        self.assertGreaterEqual(len(self.NOT_AS_IS), 12)
        for text in self.AS_IS:
            with self.subTest(yes=text):
                self.assertTrue(gc.as_is(text))
        for text in self.NOT_AS_IS:
            with self.subTest(no=text):
                self.assertFalse(gc.as_is(text))

    def test_refusals_that_start_with_an_agree_character_are_not_counted(self):
        rows = []
        for reply in self.NOT_AS_IS[:6] + ["好", "可以"]:
            rows += [claude("assistant", "要把摘要寫入筆記檔嗎？"), claude("user", reply)]
        self.write(".claude/projects/p/c.jsonl", "\n".join(rows))
        kind = gc.count(7, self.root)["agents"]["claude"]["kinds"]["寫檔／寫入"]
        self.assertEqual((kind["stops"], kind["as_is"]), (8, 2))
        self.assertNotIn("候選", "\n".join(gc.report_lines(gc.count(7, self.root))))

    def test_command_line_and_empty_home(self):
        run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "gate_count.py"), "--home", str(self.root / "nobody"), "--days", "7"],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0)
        self.assertIn("GATES days=7 stops=0 as_is=0", run.stdout)
        self.assertIn("sources=none", run.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_REVIEW_HELPERS_PY_501FCA1400

# agent-weekly-review/tests/test_review_layers.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_review_layers.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_review_layers.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_REVIEW_LAYERS_PY_1142A9A0BD'
"""collect_weekly_signals.py 的月復盤提示、停擺清單、有部署的專案、還原檢查「沒驗到」的測試。

執行：cd skills/agent-weekly-review && python3 -m unittest discover -s tests
全部用暫存資料夾裡的假專案與假週報，不讀真正的專案、家目錄或週報。
"""
from __future__ import annotations

import datetime as dt
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "collect_weekly_signals.py"
sys.path.insert(0, str(SCRIPT.parent))
import collect_weekly_signals as cws  # noqa: E402

TODAY = dt.date(2026, 12, 30)


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def folder(self, files: dict, name: str = "reports") -> Path:
        d = self.root / name
        d.mkdir(parents=True, exist_ok=True)
        for rel, text in files.items():
            target = d / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        return d


class MonthlyReviewTest(TempDirTest):
    def test_a_report_belongs_to_the_month_of_its_sunday(self):
        self.assertEqual(cws.report_month("2026-W49"), (2026, 12))      # Sunday 2026-12-06
        self.assertEqual(cws.report_month("2026-W48"), (2026, 11))      # Mon 11-23 .. Sun 11-29
        self.assertEqual(cws.report_month("2026-W53"), (2027, 1))       # Sunday 2027-01-03
        self.assertEqual(cws.report_month("2025-W01"), (2025, 1))
        self.assertIsNone(cws.report_month("2026-W60"))
        self.assertIsNone(cws.report_month("2026-11_月復盤"))

    def test_due_when_last_month_has_reports_and_no_review(self):
        d = self.folder({"2026-W45.md": "x", "2026-W46.md": "x", "2026-W48.md": "x", "2026-W49.md": "x", "_trend.csv": ""})
        got = cws.monthly_review(d, dt.date(2026, 12, 6))
        self.assertEqual((got["due"], got["month"], got["reason"]), (True, "2026-11", "not-written"))
        self.assertEqual(got["reports"], ["2026-W45.md", "2026-W46.md", "2026-W48.md"])
        lines = cws.monthly_lines(got)
        self.assertTrue(lines[0].startswith("MONTHLY due=yes month=2026-11 weekly_reports=3 file=none reason=not-written"), lines[0])
        self.assertIn("2026-W45.md, 2026-W46.md, 2026-W48.md", lines[1])
        self.assertEqual(len(lines), 4)                                # reports, followup, missing_weeks; not January: no YEARLY line
        self.assertFalse(any(line.startswith("YEARLY") for line in lines))

    def test_not_due_once_written_or_when_there_is_nothing_to_add_up(self):
        d = self.folder({"2026-W45.md": "x", "2026-11_月復盤.md": "x"})
        got = cws.monthly_review(d, dt.date(2026, 12, 20))
        self.assertEqual((got["due"], got["file"], got["reason"]), (False, "2026-11_月復盤.md", "done"))
        empty = cws.monthly_review(self.folder({"2026-W49.md": "x"}, "only-december"), dt.date(2026, 12, 20))
        self.assertEqual((empty["due"], empty["reason"]), (False, "no-weekly-reports"))
        self.assertIn("MONTHLY due=no", cws.monthly_lines(empty)[0])
        self.assertIn("沒有東西可以彙整", cws.monthly_lines(empty)[0])

    def test_no_folder_is_unknown(self):
        for folder in (None, self.root / "missing"):
            got = cws.monthly_review(folder, TODAY)
            self.assertIsNone(got["due"])
            self.assertIn("MONTHLY due=unknown month=2026-11", cws.monthly_lines(got)[0])

    def test_january_adds_the_yearly_line_for_the_year_that_ended(self):
        d = self.folder({"2026-W50.md": "x", "2026-11_月復盤.md": "x", "2026-10_月復盤.md": "x"})
        got = cws.monthly_review(d, dt.date(2027, 1, 3))
        self.assertEqual((got["month"], got["due"], got["year"], got["yearly_due"]), ("2026-12", True, 2026, True))
        lines = cws.monthly_lines(got)
        self.assertTrue(any(l.startswith("YEARLY due=yes year=2026 monthly_reviews=2 file=none") for l in lines), lines)
        (d / "2026_年度復盤.md").write_text("x", encoding="utf-8")
        done = cws.monthly_review(d, dt.date(2027, 1, 10))
        self.assertEqual((done["yearly_due"], done["yearly_file"]), (False, "2026_年度復盤.md"))
        nothing = cws.monthly_review(self.folder({"notes.md": "x"}, "bare"), dt.date(2027, 1, 3))
        self.assertEqual(nothing["yearly_due"], False)
        self.assertIn("沒有東西可以彙整", cws.monthly_lines(nothing)[-1])
        self.assertIsNone(cws.monthly_review(d, dt.date(2027, 2, 7))["yearly_due"])     # only asked in January


@unittest.skipUnless(shutil.which("git"), "git not installed")
class StalledReposTest(TempDirTest):
    def repo(self, name: str, committed: str, handoff: str | None) -> Path:
        repo = self.root / "projects" / name
        repo.mkdir(parents=True)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
               "GIT_AUTHOR_DATE": f"{committed}T10:00:00", "GIT_COMMITTER_DATE": f"{committed}T10:00:00",
               "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        subprocess.run(["git", "init", "-q", str(repo)], check=True, env=env)
        (repo / "a.txt").write_text("x", encoding="utf-8")
        if handoff is not None:
            (repo / "HANDOFF.md").write_text(handoff, encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "work"], check=True, env=env)
        return repo

    OPEN = "# 交接\n\n## 目前狀態\n- 做到一半\n\n## 下一步\n- 補測試｜先做 tests/a\n- 寫說明\n\n## 阻塞\n- 無\n"

    def test_old_repo_with_open_next_action_is_listed_and_others_are_not(self):
        self.repo("left-behind", "2026-11-01", self.OPEN)
        self.repo("just-under", "2026-12-03", self.OPEN)                # 27 days: under four weeks
        self.repo("exactly-four", "2026-12-02", self.OPEN)              # 28 days
        self.repo("active", "2026-12-28", self.OPEN)
        self.repo("finished", "2026-09-01", "## 目前狀態\n- 完成\n\n## 下一步\n- 無\n\n## 阻塞\n")
        self.repo("no-handoff", "2026-09-01", None)
        dirty = self.repo("dirty-old", "2026-10-01", "## Next action\n1. ship it\n")
        (dirty / "b.txt").write_text("y", encoding="utf-8")
        got = cws.stalled_repos(self.root / "projects", TODAY)
        self.assertEqual([r["repo"] for r in got["repos"]], ["dirty-old", "left-behind", "exactly-four"])
        row = {r["repo"]: r for r in got["repos"]}
        self.assertEqual((row["left-behind"]["idle_weeks"], row["left-behind"]["next_actions"], row["left-behind"]["dirty"]),
                         (8, 2, False))
        self.assertTrue(row["dirty-old"]["dirty"])
        lines = cws.stalled_lines(got)
        self.assertTrue(lines[0].startswith("STALLED weeks=4 repos=3"), lines[0])
        self.assertIn("  dirty-old: last_commit=2026-10-01 idle_weeks=12 next_actions=1 [未提交變更]", lines)
        self.assertEqual([r["repo"] for r in cws.stalled_repos(self.root / "projects", TODAY, weeks=10)["repos"]], ["dirty-old"])

    def test_nothing_stalled_still_prints_one_line(self):
        self.repo("active", "2026-12-28", self.OPEN)
        self.assertEqual(len(cws.stalled_lines(cws.stalled_repos(self.root / "projects", TODAY))), 1)

    def test_a_failure_is_reported_and_does_not_stop_the_collection(self):
        self.repo("left-behind", "2026-11-01", self.OPEN)
        with mock.patch.object(cws, "next_action_items", side_effect=ValueError("boom")):
            got = cws.stalled_repos(self.root / "projects", TODAY)
        self.assertEqual((got["repos"], got["skipped"]), ([], ["left-behind: ValueError"]))
        with mock.patch.object(cws, "stalled_repos", side_effect=RuntimeError("boom")):
            safe = cws.safe_stalled_repos(self.root / "projects", TODAY)
        self.assertEqual(safe["skipped"], ["stalled_repos: RuntimeError"])
        self.assertEqual(cws.stalled_repos(self.root / "nowhere", TODAY)["repos"], [])


class NextActionItemsTest(unittest.TestCase):
    def test_counts_lines_of_the_section_only(self):
        text = "## 目前狀態\n- a\n\n## 下一步\n- 一\n\n  接著的說明\n- 二\n### 小節\n- 三\n## 阻塞\n- 不算\n"
        self.assertEqual(cws.next_action_items(text), 4)
        self.assertEqual(cws.next_action_items("## **Next action**\n- one\n"), 1)
        self.assertEqual(cws.next_action_items("## Blockers before the next action\n- one\n"), 0)

    def test_empty_or_nothing_left_is_zero(self):
        for body in ("", "- 無\n", "沒有。\n", "- none\n", "- N/A\n", "—\n"):
            self.assertEqual(cws.next_action_items("## 下一步\n" + body + "## 阻塞\n- x\n"), 0, body)
        self.assertEqual(cws.next_action_items("# 沒有這一節\n- x\n"), 0)


class DeployedProjectsTest(TempDirTest):
    def test_lists_projects_with_config_files_or_a_declared_target(self):
        projects = self.folder({
            "shop/netlify.toml": "[build]\n",
            "shop/AGENTS.md": "- Netlify：site `shop-demo`\n- Cloudflare：未使用\n- 部署：未啟用。\n",
            "tool/app/functions/wrangler.toml": "name='x'\n",
            "tool/.clasp.json": "{}",
            "deep/a/b/c/firebase.json": "{}",                        # three folders down: not looked at
            "deep/node_modules/pkg/netlify.toml": "",
            "deep/100_Todo/archive/netlify.toml": "",
            "notes/AGENTS.md": "- Netlify：未使用\n- Railway：not used\n- 部署：無\n",
            "declared/AGENTS.md": "## 專案入口\n- Railway：專案 `api`，正式環境\n- **Supabase**：x\n",
            ".hidden/netlify.toml": "",
        }, "projects")
        (projects / "empty").mkdir()
        got = cws.deployed_projects(projects, self.root / "REPOS.md")
        rows = {p["project"]: p for p in got["projects"]}
        self.assertEqual(sorted(rows), ["declared", "shop", "tool"])
        self.assertEqual((rows["shop"]["platforms"], rows["shop"]["declared"], rows["shop"]["markers"]),
                         (["Netlify"], ["Netlify"], ["netlify.toml"]))
        self.assertEqual(rows["tool"]["platforms"], ["Apps Script", "Cloudflare"])
        self.assertEqual(rows["tool"]["markers"], [".clasp.json", "app/functions/wrangler.toml"])
        self.assertEqual((rows["declared"]["platforms"], rows["declared"]["declared"]), ([], ["Railway", "Supabase"]))
        self.assertFalse(got["repos_index"])
        lines = cws.deployed_lines(got)
        self.assertTrue(lines[0].startswith("DEPLOYED projects=3 repos_index=no"), lines[0])
        self.assertIn("      - shop: platforms=Netlify declared=Netlify files=netlify.toml", lines)

    def test_repos_index_is_only_noted_and_nothing_found_is_an_empty_list(self):
        projects = self.folder({"plain/readme.md": "x"}, "projects")
        (self.root / "REPOS.md").write_text("# index\n", encoding="utf-8")
        got = cws.deployed_projects(projects, self.root / "REPOS.md")
        self.assertEqual((got["projects"], got["skipped"], got["repos_index"]), ([], [], True))
        self.assertTrue(cws.deployed_lines(got)[0].startswith("DEPLOYED projects=0 repos_index=yes"))

    def test_a_failure_is_listed_as_skipped_and_never_raises(self):
        projects = self.folder({"shop/netlify.toml": "", "tool/netlify.toml": ""}, "projects")
        real = os.scandir

        def flaky(path):
            if Path(path).name == "shop":
                raise PermissionError("no")
            return real(path)

        with mock.patch.object(cws.os, "scandir", side_effect=flaky):
            got = cws.deployed_projects(projects)
        self.assertEqual(([p["project"] for p in got["projects"]], got["skipped"]), (["tool"], ["shop: PermissionError"]))
        with mock.patch.object(cws, "deployed_projects", side_effect=RuntimeError("boom")):
            self.assertEqual(cws.safe_deployed_projects(projects)["skipped"], ["deployed_projects: RuntimeError"])
        self.assertEqual(cws.deployed_projects(self.root / "nowhere")["projects"], [])


class SnapshotUnverifiedTest(TempDirTest):
    def fake(self, body: str) -> Path:
        script = self.root / "fake_verify.py"
        script.write_text("import sys\n" + body + "\n", encoding="utf-8")
        return script

    def test_unverified_is_its_own_state_not_unknown_ok_or_fail(self):
        script = self.fake("print('VERIFY snapshot=20261227-041251 age_days=3 sampled=22 restored_ok=22 changed=20 gone=2 "
                           "failed=0 same=0 ctime_only=0 result=unverified reason=nothing-matched')\nsys.exit(1)")
        got = cws.snapshot_health(self.root, verify_script=script)
        self.assertEqual((got["state"], got["reason"], got["snapshot"], got["age_days"], got["sampled"], got["failed"]),
                         ("unverified", "nothing-matched", "20261227-041251", 3, 22, 0))
        line = cws.snapshot_report_lines(got)[0]
        self.assertTrue(line.startswith("SNAPSHOT latest=20261227-041251 age_days=3 restore=unverified sampled=22 failed=0 "
                                        "reason=nothing-matched  ("), line)
        self.assertIn("不算正常也不算壞掉", line)
        self.assertNotIn("restore=unknown", line)

    def test_other_states_keep_their_wording(self):
        base = {"snapshot": "s", "age_days": 1, "sampled": 2, "failed": 0, "reason": "", "details": []}
        for state in ("ok", "fail", "unverified", "unknown"):
            self.assertIn(f"restore={state} ", cws.snapshot_report_lines(dict(base, state=state))[0])
        self.assertIn("檢查本身沒跑成", cws.snapshot_report_lines(dict(base, state="unknown"))[0])

    def test_real_check_reports_unverified_when_every_sampled_file_changed(self):
        real = Path(cws.__file__).resolve().parents[2] / "cross-device-sync" / "scripts" / "verify-data-snapshot.py"
        if not real.is_file():
            self.skipTest("cross-device-sync is not next to this skill")
        sync = self.root / "sync"
        (sync / "memories").mkdir(parents=True)
        (sync / "core-rules.md").write_text("rules\n", encoding="utf-8")
        (sync / "memories" / "MEMORY.md").write_text("memory\n", encoding="utf-8")
        dest = self.root / "snapshots"
        name = (dt.datetime.now() - dt.timedelta(hours=1)).strftime("%Y%m%d-%H%M%S")
        shutil.copytree(sync, dest / name, copy_function=shutil.copy2)
        (sync / "core-rules.md").write_text("rules, edited after the snapshot\n", encoding="utf-8")
        (sync / "memories" / "MEMORY.md").write_text("memory, edited after the snapshot\n", encoding="utf-8")
        got = cws.snapshot_health(sync, dest_root=dest, verify_script=real)
        self.assertEqual((got["state"], got["reason"]), ("unverified", "nothing-matched"))


class WholeRunTest(TempDirTest):
    def test_new_lines_appear_in_a_real_run_and_deployed_only_with_the_checkup(self):
        projects = self.folder({"shop/netlify.toml": ""}, "projects")
        sync = self.root / "sync"
        sync.mkdir()
        reports = self.folder({"_trend.csv": cws.TREND_HEADER + "\n"})
        home = self.root / "home"
        home.mkdir()
        base = [sys.executable, "-B", str(SCRIPT), "--projects-root", str(projects), "--sync-root", str(sync),
                "--home", str(home), "--trend", str(reports / "_trend.csv")]
        run = subprocess.run(base, capture_output=True, text=True, timeout=180)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("STALLED weeks=4 repos=0", run.stdout)
        self.assertRegex(run.stdout, r"MONTHLY due=no month=\d{4}-\d{2} weekly_reports=0 file=none reason=no-weekly-reports")
        self.assertNotIn("DEPLOYED", run.stdout)
        checkup = subprocess.run(base + ["--security-checkup", "--stalled-weeks", "9"], capture_output=True, text=True, timeout=180)
        self.assertEqual(checkup.returncode, 0, checkup.stderr)
        self.assertIn("DEPLOYED projects=1 repos_index=no", checkup.stdout)
        self.assertIn("- shop: platforms=Netlify", checkup.stdout)
        self.assertIn("STALLED weeks=9", checkup.stdout)
        self.assertIn("TREND HEADER", checkup.stdout)


class ReviewFixesTest(TempDirTest):
    """Faults an independent review found on 2026-12-30; every case here failed before the fix."""

    def fake(self, body: str) -> Path:
        script = self.root / "fake_verify.py"
        script.write_text("import sys\n" + body + "\n", encoding="utf-8")
        return script

    def test_snapshot_is_ok_only_when_the_word_the_failed_count_and_the_exit_code_agree(self):
        line = "print('VERIFY snapshot=s age_days=%d sampled=5 failed=%d result=%s')\nsys.exit(%d)"
        for age, failed, word, code, wanted in ((0, 0, "ok", 0, "ok"), (0, 2, "ok", 0, "unknown"), (99, 0, "ok", 1, "unknown"),
                                                (0, 2, "ok", 1, "unknown"), (1, 1, "fail", 1, "fail"), (1, 1, "fail", 0, "unknown"),
                                                (1, 0, "unverified", 1, "unverified")):
            got = cws.snapshot_health(self.root, verify_script=self.fake(line % (age, failed, word, code)))
            self.assertEqual(got["state"], wanted, (age, failed, word, code, got))
            if wanted == "unknown":
                self.assertIn("contradicts itself", got["reason"])
                self.assertIn("restore=unknown", cws.snapshot_report_lines(got)[0])

    def test_snapshot_reason_of_several_words_is_kept_whole(self):
        script = self.fake("print('FAIL x')\nprint('VERIFY result=fail age_days=1 sampled=1 failed=1 reason=two words here')\nsys.exit(1)")
        got = cws.snapshot_health(self.root, verify_script=script)
        self.assertEqual((got["state"], got["reason"], got["details"]), ("fail", "two words here", ["FAIL x"]))
        script = self.fake("print('VERIFY reason=too old, 9 days snapshot=s age_days=9 sampled=1 failed=0 result=fail')\nsys.exit(1)")
        self.assertEqual(cws.snapshot_health(self.root, verify_script=script)["reason"], "too old, 9 days")

    def test_next_action_heading_may_carry_more_words_after_it(self):
        for head in ("## Next action（下一步）", "## Next action:", "## Next action (2026-10-01)", "## 下一步 / Next action",
                     "## Next actions — this week", "### **下一步**（本週）", "Next action\n-----------"):
            self.assertEqual(cws.next_action_items(head + "\n- a\n- b\n\n## Blockers\n- x\n"), 2, head)
        self.assertEqual(cws.next_action_items("下一步\n===\n- a\n\nBlockers\n===\n- x\n"), 1)
        for head in ("## Blockers before the next action", "## Next actionable idea", "## 上一步與下一步"):
            self.assertEqual(cws.next_action_items(head + "\n- a\n"), 0, head)

    def test_done_struck_and_nothing_left_lines_are_not_next_actions(self):
        body = "- 無（等使用者回覆）\n- [x] done\n- [X] also done\n- ~~劃掉的~~\n- none (waiting).\n- 沒有。\n- N/A\n- none,\n"
        self.assertEqual(cws.next_action_items("## Next action\n" + body), 0)
        self.assertEqual(cws.next_action_items("## Next action\n" + body + "- [ ] still open\n- ~~舊的~~ 改成新的\n- 無線網路設定\n"), 3)

    def test_a_hash_line_inside_a_code_block_does_not_end_the_section(self):
        text = "## Next action\n```bash\n# comment\n```\n- a\n## Blockers\n- x\n"
        self.assertEqual(cws.next_action_items(text), 2)             # the comment line and "a"; the fences are not items

    def test_a_stalled_repo_with_a_dated_heading_is_listed(self):
        repo = self.root / "projects" / "left"
        repo.mkdir(parents=True)
        env = dict(os.environ, GIT_AUTHOR_DATE="2026-10-01T12:00:00", GIT_COMMITTER_DATE="2026-10-01T12:00:00")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "HANDOFF.md").write_text("# H\n## Next action (2026-10-01)\n- do x\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "HANDOFF.md"], check=True)
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x"],
                       check=True, env=env)
        got = cws.stalled_repos(self.root / "projects", dt.date(2026, 12, 30))
        self.assertEqual([(r["repo"], r["idle_weeks"], r["next_actions"]) for r in got["repos"]], [("left", 12, 1)])

    def test_nothing_followed_by_something_to_do_is_a_next_action(self):
        # second re-check, 2026-12-30: these were read as "nothing left" and the stalled repo was not listed
        for line in ("沒有，但要追 X 的回信", "none, but re-run the audit", "無：等 X 回覆後做 Y", "沒有；先備份再說",
                     "無（上次的已做完），但要補測試", "nothing, except the docs", "none, waiting"):
            self.assertEqual(cws.next_action_items("## Next action\n- " + line + "\n"), 1, line)
        repo = self.folder({"HANDOFF.md": "## Next action\n- 沒有，但要追 X 的回信\n"}, "projects/left")
        (repo / ".git").mkdir()
        with mock.patch.object(cws, "git", lambda path, *args: "2026-10-01" if args[0] == "log" else ""):
            got = cws.stalled_repos(self.root / "projects", TODAY)
        self.assertEqual([(r["repo"], r["next_actions"]) for r in got["repos"]], [("left", 1)])

    def test_a_rule_under_a_note_does_not_end_the_section(self):
        self.assertEqual(cws.next_action_items("## Next action\n- a\nsome note\n---\n- b\n"), 3)
        self.assertEqual(cws.next_action_items("## Next action\n- a\n\nBlockers\n---\n- x\n"), 1)     # a real underlined heading
        self.assertEqual(cws.next_action_items("## Next action\n- a\n\n---\n\n## Blockers\n- x\n"), 1)

    def test_a_value_with_an_address_is_a_deploy_whatever_its_first_word_is(self):
        in_use = ("無伺服器函式在 https://x.example.com", "沒問題，已部署到正式站", "不用登入的靜態站 https://x.example.com",
                  "no-login static site https://x.example.com", "關閉了測試站，正式站 https://x.example.com",
                  "closed beta at https://x.example.com", "not public yet, deployed to staging")
        for number, value in enumerate(in_use):
            self.folder({f"p{number}/AGENTS.md": f"- Netlify：{value}\n"}, "projects")
        self.folder({"quiet/AGENTS.md": "- Netlify：未使用\n- Firebase：no\n- Railway：已關閉\n"}, "projects")
        got = cws.deployed_projects(self.root / "projects")
        self.assertEqual([p["project"] for p in got["projects"]], [f"p{n}" for n in range(len(in_use))])

    def test_a_platform_line_that_says_not_in_use_in_other_words_is_not_a_deploy(self):
        said_no = ("尚未使用", "目前沒有用", "N/A", "未使用", "暫不使用", "`未使用`", "已關閉", "還沒部署", "目前未啟用", "已停用",
                   "不再使用（2026-10 下線）", "Not deployed", "no", "—")
        lines = "".join(f"- Netlify：{v}\n" for v in said_no) + "- 部署：不部署\n* GitHub Pages：已關閉\n- **Supabase**：暫不使用\n"
        projects = self.folder({"quiet/AGENTS.md": lines,
                                "live/AGENTS.md": "- Netlify：site `demo`（舊的測試站已關閉）\n- Firebase：既有 project `x`\n"
                                                  "- Railway：notes-api，正式環境\n- Cloudflare：Pages 專案 `nowhere`\n"},
                               "projects")
        got = cws.deployed_projects(projects)
        self.assertEqual([(p["project"], p["declared"]) for p in got["projects"]],
                         [("live", ["Cloudflare", "Firebase", "Netlify", "Railway"])])

    def test_a_link_to_a_project_folder_is_not_listed_twice(self):
        projects = self.folder({"shop/netlify.toml": ""}, "projects")
        os.symlink(projects / "shop", projects / "a-link-to-shop")
        os.symlink(projects / "shop", projects / "z-link")
        got = cws.deployed_projects(projects)
        self.assertEqual([p["project"] for p in got["projects"]], ["shop"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_REVIEW_LAYERS_PY_1142A9A0BD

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

    def test_cron_with_several_hours_a_day(self):
        """複驗低項：一天跑好幾次的不再當成一天一次。"""
        hours = {"0 */6 * * *": 6, "0 9,21 * * *": 12, "30 8-18/2 * * *": 14, "0 0-23 * * *": 1, "0 6/6 * * *": 12,
                 "0 4 * * *": 24, "0 9,x * * *": 24, "0 25 * * *": 24, "0 */0 * * *": 24, "0 18-8 * * *": 24}
        for expr, gap in hours.items():
            self.assertEqual(sh.cron_gap(expr), dt.timedelta(hours=gap), expr)


class OutputTests(unittest.TestCase):
    def test_names_with_newlines_cannot_forge_a_report_line(self):
        """複驗低項：排程名稱含換行，不可以在週報多出假的 ! OVERDUE 行。"""
        evil = "cx-name\n      ! OVERDUE fake: injected line\r\x1b[31m\u2028next"
        result = {"codex": {"status": "read", "jobs": [
            {"name": evil, "rule": "FREQ=DAILY\nX", "last": None, "state": "unknown", "why": "沒看過的狀態 A\nB"},
            {"name": "late\tjob", "rule": "FREQ=DAILY", "last": "2026-12-01T00:00:00", "state": "overdue", "why": "x"}]},
            "claude": {"status": "unknown", "why": "壞\n! OVERDUE 假的", "jobs": []}, "antigravity": {"status": "missing", "jobs": []}}
        for lines in (sh.report_lines(result), sh.list_lines(result)):
            text = "\n".join(lines)
            self.assertEqual(len(text.splitlines()), len(lines))
            self.assertFalse(any(ord(ch) < 32 and ch != "\n" for ch in text))
            self.assertNotIn("\u2028", text)
            self.assertIn("cx-name ! OVERDUE fake: injected line", text)  # 內容還在，只是留在同一行
        report = sh.report_lines(result)
        self.assertEqual(sum(ln.lstrip().startswith("! OVERDUE") for ln in report), 1)  # 只有真的那一個
        self.assertEqual(sh.one_line("a" * 500)[-1], "…")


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

# agent-weekly-review/tests/test_schedule_runlog.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_schedule_runlog.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_schedule_runlog.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SCHEDULE_RUNLOG_PY_67657687F4'
"""schedule_runlog.py 的測試：全部寫在暫存資料夾，不碰真正的排程紀錄。"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "schedule_runlog.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
import schedule_runlog as rl  # noqa: E402
import schedule_health as sh  # noqa: E402

TZ = dt.timezone(dt.timedelta(hours=8))
MON = dt.datetime(2027, 1, 4, 4, 8, tzinfo=TZ)          # 星期一
H = dt.timedelta(hours=1)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name) / "schedule-runs"
        self.table = Path(self._tmp.name) / "expected.json"
        self.table.write_text(json.dumps({"schedules": [
            {"name": "job-a", "weekday": "MO", "time": "04:00", "since": "2027-01-04", "what": "週一"},
            {"name": "job-b", "weekday": "WE", "time": "04:00", "since": "2027-01-04", "what": "週三"}]}),
            encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def phase(self, name, phase, when, **kw):
        code, messages = rl.write_phase(self.dir, name, phase, when, **kw)
        return code, "\n".join(messages)

    def summary(self, now, **kw):
        return rl.summarize(self.dir, 7, now, self.table, **kw)

    def row(self, now, name="job-a"):
        return next(s for s in self.summary(now)["schedules"] if s["name"] == name)


class WriteTests(Base):
    def test_normal_run_is_one_finished_run(self):
        self.assertEqual(self.phase("job-a", "start", MON)[0], 0)
        code, text = self.phase("job-a", "finish", MON + 2 * H, result="ok", note="全部做完")
        self.assertEqual(code, 0)
        self.assertNotIn("WARN", text)
        lines = (self.dir / "job-a.jsonl").read_text(encoding="utf-8").splitlines()
        first, second = (json.loads(x) for x in lines)
        self.assertEqual((first["phase"], second["phase"], second["result"], second["note"]),
                         ("start", "finish", "ok", "全部做完"))
        self.assertEqual(first["run"], second["run"])
        self.assertEqual(len(first["host"]), 8)
        self.assertNotIn(os.uname().nodename, lines[0])      # 只留雜湊，不留機器名稱
        row = self.row(MON + 30 * H)
        self.assertEqual((row["starts"], row["finished"], row["stopped"], row["unfinished"], row["missing"]),
                         (1, {"ok": 1, "warn": 0, "fail": 0}, [], [], []))

    def test_early_stop_keeps_the_reason(self):
        self.phase("job-a", "start", MON)
        self.phase("job-a", "stop", MON + dt.timedelta(seconds=35), reason="開工前檢查沒過：不在 main")
        row = self.row(MON + 30 * H)
        self.assertEqual(row["finished"], {"ok": 0, "warn": 0, "fail": 0})
        self.assertEqual([x["reason"] for x in row["stopped"]], ["開工前檢查沒過：不在 main"])
        text = "\n".join(rl.report_lines(self.summary(MON + 30 * H)))
        self.assertIn("stopped=1", text.splitlines()[0])
        self.assertIn("! 提早停下 2027-01-04T04:08+08:00：開工前檢查沒過：不在 main", text)

    def test_start_without_an_end_is_unfinished_after_the_limit_and_running_before(self):
        self.phase("job-a", "start", MON)
        self.assertEqual((self.row(MON + 2 * H)["running"], self.row(MON + 2 * H)["unfinished"]),
                         (["2027-01-04T04:08+08:00"], []))
        row = self.row(MON + 7 * H)
        self.assertEqual((row["running"], row["unfinished"]), ([], ["2027-01-04T04:08+08:00"]))
        self.assertIn("! 有開始沒結束 2027-01-04T04:08+08:00", "\n".join(rl.report_lines(self.summary(MON + 7 * H))))

    def test_a_day_with_no_record_is_missing_only_after_the_grace_and_not_before_since(self):
        wed = MON + dt.timedelta(days=2)
        self.assertEqual(self.row(wed + dt.timedelta(minutes=10), "job-b")["missing"], [])   # 才過 10 分鐘，還在啟動的寬限內
        self.assertEqual(self.row(wed + 3 * H, "job-b")["missing"], ["2027-01-06"])          # 當天就看得到沒跑
        later = wed + 25 * H
        self.assertEqual(self.row(later, "job-b")["missing"], ["2027-01-06"])
        self.assertEqual(self.row(later)["missing"], ["2027-01-04"])
        self.phase("job-b", "start", wed)
        self.assertEqual(self.row(later, "job-b")["missing"], [])
        old = json.loads(self.table.read_text(encoding="utf-8"))
        old["schedules"][0]["since"] = "2027-01-05"                               # 週一那天還沒開始記
        self.table.write_text(json.dumps(old), encoding="utf-8")
        self.assertEqual(self.row(later)["missing"], [])

    def test_second_start_inside_the_limit_warns_and_lock_refuses(self):
        self.phase("job-a", "start", MON)
        code, text = self.phase("job-a", "start", MON + H)
        self.assertEqual(code, 0)
        self.assertIn("WARN job-a: 上一輪從 2027-01-04T04:08+08:00 開始", text)
        code, text = self.phase("job-a", "start", MON + 2 * H, lock=True)
        self.assertEqual(code, 4)
        self.assertIn("BLOCKED job-a", text)
        records, bad = rl.read_records(self.dir / "job-a.jsonl")
        self.assertEqual(([r["phase"] for r in records], bad), (["start", "start", "blocked"], 0))
        self.assertEqual(self.row(MON + 3 * H)["blocked"], 1)
        code, text = self.phase("job-a", "start", MON + 9 * H, lock=True)          # 超過 6 小時就不擋
        self.assertEqual((code, "WARN" in text), (0, False))

    def test_stop_and_finish_without_a_start_are_kept_and_flagged(self):
        code, text = self.phase("job-a", "finish", MON, result="warn")
        self.assertEqual(code, 0)
        self.assertIn("沒有對應的開始", text)
        row = self.row(MON + H)
        self.assertEqual((row["starts"], row["orphans"]), (0, 1))

    def test_bad_names_are_refused_and_nothing_is_written(self):
        for name in ("../x", "a b", "", "a/b", "-x", "x" * 81):
            code, text = self.phase(name, "start", MON)
            self.assertEqual(code, 2, name)
            self.assertIn("ERROR", text)
        self.assertFalse(self.dir.exists())


class ReadTests(Base):
    def test_broken_lines_do_not_hide_the_good_ones(self):
        self.phase("job-a", "start", MON)
        path = self.dir / "job-a.jsonl"
        with path.open("ab") as f:
            f.write(b'{"ts": "2027-01-04T05:00:00+08:00", "phase": "fin')    # 寫到一半斷掉，沒有換行
        self.phase("job-a", "finish", MON + 2 * H, result="fail")
        with path.open("ab") as f:
            f.write(b"not json\n[1, 2]\n{\"phase\": \"start\"}\n\xff\xfe\n")
        records, bad = rl.read_records(path)
        self.assertEqual([r["phase"] for r in records], ["start", "finish"])
        self.assertEqual(bad, 5)
        row = self.row(MON + 30 * H)
        self.assertEqual((row["finished"]["fail"], row["bad_lines"]), (1, 5))

    def test_missing_folder_and_unreadable_table_are_said_not_hidden(self):
        result = rl.summarize(self.dir, 7, MON, Path(self._tmp.name) / "none.json")
        self.assertEqual((result["folder"], result["schedules"]), ("missing", []))
        self.assertIn("FileNotFoundError", result["expected_table"])
        text = "\n".join(rl.report_lines(result))
        self.assertIn("folder=missing", text)
        self.assertIn("讀不到「應該什麼時候跑」的小表", text)

    def test_shipped_table_names_the_five_schedules(self):
        rows, problem = rl.load_expected(None)
        self.assertIsNone(problem)
        self.assertEqual(sorted(r["name"] for r in rows),
                         ["skill-selfcheck", "upstream-refresh-course", "upstream-refresh-engineering",
                          "upstream-refresh-mathruffian", "weekly-update-check"])
        self.assertEqual(sorted(r["weekday"] for r in rows), [0, 2, 4, 5, 6])

    def test_log_dir_order(self):
        self.assertEqual(rl.log_dir("/x/y"), Path("/x/y"))
        self.assertEqual(rl.log_dir(None, Path("/h")), Path("/h/.local/share/agent-tools/schedule-runs"))


class CliTests(Base):
    def setUp(self):
        super().setUp()
        # 指令列用的是真正的現在時間：把開始記錄的日期放到很久以後，結果才不會隨著哪一天跑測試而變
        self.table.write_text(self.table.read_text(encoding="utf-8").replace("2027-01-04", "2099-01-01"), encoding="utf-8")

    def cli(self, *args, **env):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=60,
                              env={**os.environ, "SCHEDULE_RUNLOG_DIR": str(self.dir), **env})

    def test_three_phases_and_summary_through_the_command_line(self):
        self.assertEqual(self.cli("start", "job-a").returncode, 0)
        r = self.cli("stop", "job-a", "--reason", "檢查沒過")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertEqual(self.cli("start", "job-a", "--lock").returncode, 0)       # 上一輪已經 stop，不擋
        r = self.cli("start", "job-a", "--lock")
        self.assertEqual(r.returncode, 4)
        self.assertIn("BLOCKED", r.stderr)
        self.assertEqual(self.cli("finish", "job-a", "--result", "ok").returncode, 0)
        r = self.cli("summary", "--expected", str(self.table))
        self.assertEqual(r.returncode, 0)
        self.assertIn("SCHEDULE_RUNS days=7 schedules=2 starts=2 finished=1 stopped=1 unfinished=0", r.stdout)
        self.assertIn("job-a: starts=2 ok=1 warn=0 fail=0 stopped=1 unfinished=0 missing=0 blocked=1", r.stdout)
        data = json.loads(self.cli("summary", "--json", "--expected", str(self.table)).stdout)
        self.assertEqual(data["schedules"][0]["starts"], 2)

    def test_arguments_that_must_be_refused(self):
        for args in (["stop", "job-a"], ["stop", "job-a", "--reason", " "], ["finish", "job-a"],
                     ["finish", "job-a", "--result", "great"], ["start", "a/b"], ["summary", "--days", "0"]):
            self.assertEqual(self.cli(*args).returncode, 2, args)
        self.assertFalse(self.dir.exists())

    def test_dir_argument_wins_over_the_environment(self):
        other = Path(self._tmp.name) / "other"
        self.assertEqual(self.cli("start", "job-a", "--dir", str(other)).returncode, 0)
        self.assertTrue((other / "job-a.jsonl").is_file())
        self.assertFalse(self.dir.exists())

    def test_schedule_health_prints_the_run_log_of_the_given_home(self):
        home = Path(self._tmp.name) / "home"
        folder = rl.log_dir(None, home)
        rl.write_phase(folder, "weekly-update-check", "start", rl.now_local() - 8 * H)
        r = subprocess.run([sys.executable, "-B", str(SCRIPT.with_name("schedule_health.py")), "--home", str(home)],
                           capture_output=True, text=True, timeout=60)
        self.assertIn("SCHEDULE_RUNS days=7 schedules=5 starts=1 finished=0 stopped=0 unfinished=1", r.stdout)
        self.assertIn("! 有開始沒結束", r.stdout)
        self.assertEqual(r.returncode, 3)                   # 結束代碼照舊只看 App 端的排程狀態
        self.assertTrue(any(line.startswith("SCHEDULE_RUNS") for line in sh.run_log_lines(home)))


SUN = dt.datetime(2027, 1, 10, 4, 0, tzinfo=TZ)         # 星期日 04:00：該跑的時間


class ReviewFixTests(Base):
    """獨立審查（2027-01-01）指出的四件事。"""

    def sunday_table(self):
        self.table.write_text(json.dumps({"schedules": [
            {"name": "job-sun", "weekday": "SU", "time": "04:00", "since": "2027-01-03", "what": "週日"}]}),
            encoding="utf-8")

    def missing(self, now):
        return self.row(now, "job-sun")["missing"]

    def test_same_day_miss_is_listed_once_the_start_grace_has_passed(self):
        self.sunday_table()
        self.assertEqual(self.missing(SUN + dt.timedelta(minutes=10)), [])      # 才過 10 分鐘，今天的還不算
        self.assertEqual(self.missing(SUN + dt.timedelta(minutes=30)), ["2027-01-10"])
        self.assertEqual(self.missing(SUN + 5 * H), ["2027-01-10"])           # 週日 09:00 跑週報
        self.assertEqual(self.missing(SUN + 29 * H), ["2027-01-10"])          # 週一
        self.assertEqual(self.missing(SUN - H), [])                                         # 還沒到時間
        self.assertIn("! 該跑沒有紀錄 2027-01-10", "\n".join(rl.report_lines(self.summary(SUN + 5 * H))))
        self.phase("job-sun", "start", SUN + dt.timedelta(minutes=8))
        self.assertEqual(self.missing(SUN + 5 * H), [])

    def test_stop_and_finish_do_not_attach_to_last_weeks_open_run(self):
        self.phase("job-a", "start", MON)
        code, text = self.phase("job-a", "finish", MON + dt.timedelta(days=7), result="ok")
        self.assertEqual(code, 0)
        self.assertIn("沒有對應的開始", text)
        records, _ = rl.read_records(self.dir / "job-a.jsonl")
        self.assertEqual((records[-1]["run"], records[-1].get("orphan")), (None, True))
        row = self.row(MON + dt.timedelta(days=7, hours=1))
        self.assertEqual((row["orphans"], sum(row["finished"].values())), (1, 0))
        self.assertEqual(self.row(MON + 8 * H)["unfinished"], ["2027-01-04T04:08+08:00"])    # 上週那一輪仍是沒結束
        self.phase("job-b", "start", MON)                                                 # 12 小時內的照常接上
        self.assertNotIn("沒有對應的開始", self.phase("job-b", "stop", MON + 11 * H, reason="r")[1])
        self.phase("job-b", "start", MON + 20 * H)
        self.phase("job-b", "finish", MON + 21 * H, result="ok")
        self.assertIn("沒有對應的開始", self.phase("job-b", "finish", MON + 22 * H, result="ok")[1])   # 最近一筆已經結束

    def test_lock_is_taken_atomically_released_and_taken_over_when_stale(self):
        self.assertEqual(self.phase("job-a", "start", MON, lock=True)[0], 0)
        lock = self.dir / "job-a.lock"
        self.assertTrue(lock.is_file())
        self.assertEqual(self.phase("job-a", "start", MON + H, lock=True)[0], 4)
        self.phase("job-a", "finish", MON + 2 * H, result="ok")
        self.assertFalse(lock.exists())                                                   # 結束就放掉
        self.assertEqual(self.phase("job-a", "start", MON + 3 * H, lock=True)[0], 0)
        code, text = self.phase("job-a", "start", MON + 10 * H, lock=True)                # 超過 6 小時的鎖可以接手
        self.assertEqual(code, 0)
        self.assertIn("接手了過期的鎖", text)
        records, _ = rl.read_records(self.dir / "job-a.jsonl")
        self.assertTrue(records[-1].get("took_over"))
        lock.write_text("not json", encoding="utf-8")                                     # 讀不懂的鎖不當成沒有鎖
        self.phase("job-a", "stop", MON + 11 * H, reason="x")
        lock.write_text("not json", encoding="utf-8")
        stamp = (MON + 11 * H).timestamp()
        os.utime(lock, (stamp, stamp))                                                    # 讀不懂的鎖看檔案時間：一小時前
        self.assertEqual(self.phase("job-a", "start", MON + 12 * H, lock=True)[0], 4)
        self.assertEqual(self.phase("job-a", "start", MON + 18 * H, lock=True)[0], 0)     # 過期後一樣可以接手

    def test_many_lock_starts_at_once_let_exactly_one_through(self):
        env = {**os.environ, "SCHEDULE_RUNLOG_DIR": str(self.dir)}
        gate = Path(self._tmp.name) / "go"
        code = ("import sys,time,os\nsys.dont_write_bytecode=True\nsys.path.insert(0,sys.argv[1])\nimport schedule_runlog as rl\n"
                "while not os.path.exists(sys.argv[2]): time.sleep(0.001)\n"
                "sys.exit(rl.main(['start','job-race','--lock']))\n")
        procs = [subprocess.Popen([sys.executable, "-B", "-c", code, str(SCRIPT.parent), str(gate)], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for _ in range(12)]
        import time
        time.sleep(1.0)
        gate.write_text("go", encoding="utf-8")
        codes = sorted(p.wait(timeout=60) for p in procs)
        self.assertEqual(codes, [0] + [4] * 11)
        records, bad = rl.read_records(self.dir / "job-race.jsonl")
        self.assertEqual((sum(r["phase"] == "start" for r in records), sum(r["phase"] == "blocked" for r in records), bad),
                         (1, 11, 0))

    def test_odd_values_in_a_line_are_skipped_and_counted_not_a_crash(self):
        self.phase("job-a", "start", MON)
        self.phase("job-a", "stop", MON + H, reason="真的原因")
        with (self.dir / "job-a.jsonl").open("ab") as f:
            for line in ('{"ts": "0001-01-01T00:00:00", "phase": "start", "run": "x"}',
                         '{"ts": "2027-01-04T05:00:00+08:00", "phase": "stop", "run": {"a": 1}, "reason": 12345}',
                         '{"ts": "2027-01-04T05:10:00+08:00", "phase": "start", "run": "r2"}',
                         '{"ts": "2027-01-04T05:20:00+08:00", "phase": "stop", "run": "r2", "reason": ["a", "b"]}',
                         '{"ts": 5, "phase": "finish"}', '"just a string"', 'null', '{"ts": "9999-12-31T23:59:59+00:00", "phase": "finish", "result": 7}'):
                f.write(line.encode() + b"\n")
        summary = self.summary(MON + 30 * H)
        text = "\n".join(rl.report_lines(summary))                                        # 不可以丟例外
        row = next(s for s in summary["schedules"] if s["name"] == "job-a")
        self.assertGreaterEqual(row["bad_lines"], 4)
        self.assertIn(f"略過 {row['bad_lines']} 行讀不懂的紀錄", text)
        self.assertIn("真的原因", text)
        self.assertEqual(self.phase("job-a", "start", MON + 31 * H)[0], 0)                # start 也不當掉
        json.dumps(summary, ensure_ascii=False)


class RecordPathTakenByAFolder(Base):
    """2027-01-01 晚修：紀錄檔的位置是資料夾時 start 丟 IsADirectoryError 的 traceback。"""

    def cli(self, *args):
        fake = Path(self._tmp.name)
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, timeout=60,
                              env={**os.environ, "SCHEDULE_RUNLOG_DIR": str(self.dir), "HOME": str(fake / "home"),
                                   "AGENT_DATA_HOME": str(fake / "data")})

    def test_a_folder_where_the_record_file_should_be_is_one_line_and_exit_2(self):
        (self.dir / "job-a.jsonl").mkdir(parents=True)
        for args in (("start", "job-a"), ("start", "job-a", "--lock"), ("finish", "job-a", "--result", "ok")):
            r = self.cli(*args)
            self.assertEqual(r.returncode, 2, (args, r.stdout, r.stderr))
            self.assertNotIn("Traceback", r.stdout + r.stderr)
            self.assertIn("資料夾", r.stdout + r.stderr)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["job-a.jsonl"])       # 沒有留下鎖檔

    def test_an_ordinary_folder_still_records(self):
        r = self.cli("start", "job-a")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.dir / "job-a.jsonl").is_file())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SCHEDULE_RUNLOG_PY_67657687F4

# agent-weekly-review/tests/test_small_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_small_checks.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_small_checks.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SMALL_CHECKS_PY_FA17555A43'
"""週報與月復盤新增的四支小檢查的測試：紅旗詞計數、系統備份、金鑰位置、工具盤點。

全部用暫存資料夾與假輸出：不讀真正的對話紀錄、金鑰資料夾或工具清單，不呼叫真的 tmutil、brew、claude。
"""
from __future__ import annotations

import datetime as dt
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
import collect_weekly_signals as cws  # noqa: E402
import redflag_count as rf  # noqa: E402
import secrets_location_check as sl  # noqa: E402
import system_backup_check as sb  # noqa: E402
import tool_inventory_check as ti  # noqa: E402

TODAY = dt.date.today()
NOW_ISO = dt.datetime.now().astimezone().isoformat()
OLD_ISO = (dt.datetime.now().astimezone() - dt.timedelta(days=30)).isoformat()


class Temp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.home.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel: str, text: str, mode: int | None = None) -> Path:
        target = self.home / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        if mode is not None:
            target.chmod(mode)
        return target


def claude_line(text: str, stamp: str = NOW_ISO, role: str = "assistant") -> str:
    block = [{"type": "thinking", "thinking": "理論上"}, {"type": "text", "text": text},
             {"type": "tool_use", "name": "Bash", "input": {"command": "echo 應該可以"}}]
    return json.dumps({"type": role, "timestamp": stamp, "message": {"role": role, "content": block}},
                      ensure_ascii=False, separators=(",", ":"))


def codex_line(text: str, stamp: str = NOW_ISO, role: str = "assistant") -> str:
    return json.dumps({"timestamp": stamp, "type": "response_item",
                       "payload": {"type": "message", "role": role, "content": [{"type": "output_text", "text": text}]}},
                      ensure_ascii=False, separators=(",", ":"))


class RedflagTests(Temp):
    def test_counts_each_phrase_and_skips_quoted_ones(self):
        got = rf.count_text("這樣應該可以，理論上沒事；理論上啦。規則說不要寫「應該可以」和`看起來正常`、（差不多了）。")
        self.assertEqual(got, {"應該可以": 1, "理論上": 2})
        self.assertEqual(rf.count_text("全部驗過，測試 12 個都過。"), {})

    def test_transcripts_count_only_agent_text_inside_the_window(self):
        self.write(".claude/projects/p1/a.jsonl", "\n".join([
            claude_line("做完了，應該可以。我相信沒問題"),                 # 2 次；思考與工具呼叫裡的不算
            claude_line("測試都過了"),                                    # 沒有紅旗詞
            json.dumps({"type": "assistant", "timestamp": NOW_ISO, "message": {"content": [
                {"type": "tool_use", "name": "Write", "input": {"content": "我相信"}}]}}, ensure_ascii=False, separators=(",", ":")),
            claude_line("你說的「看起來正常」是什麼意思", role="user"),   # 使用者說的不算
            claude_line("大概沒問題", stamp=OLD_ISO),                     # 窗外
            "not json 應該可以", ""]))
        self.write(".codex/sessions/2027/01/01/s.jsonl", "\n".join([
            codex_line("看起來正常，差不多了"), codex_line("看起來正常", role="user")]))
        (self.home / ".gemini/antigravity/conversations").mkdir(parents=True)
        got = rf.from_transcripts(TODAY - dt.timedelta(days=6), 7, self.home)
        self.assertEqual(got["phrases"], {"應該可以": 1, "大概沒問題": 0, "看起來正常": 1, "理論上": 0,
                                          "我相信": 1, "差不多了": 1})
        self.assertEqual((got["total"], got["with_flags"], got["sources"], got["skipped"], got["replies"]),
                         (4, 2, ["claude", "codex"], ["antigravity"], 4))   # Claude 三則（含只有工具呼叫的一則）＋Codex 一則
        line = rf.report_line(got)
        self.assertTrue(line.startswith("REDFLAG_WORDS days=7 replies="))
        self.assertIn("total=4 應該可以=1 大概沒問題=0 看起來正常=1 理論上=0 我相信=1 差不多了=1 sources=claude,codex skipped=antigravity", line)
        self.assertIn("2027-01-29", line)

    def test_lines_that_are_json_but_not_a_message_do_not_crash(self):
        odd = ['[1, "應該可以", {"type":"assistant"}]', '"type":"assistant" 應該可以', '{"type":"assistant","message":"理論上"}',
               '{"type":"assistant","message":{"content":[null,"我相信",{"type":"text","text":5}]},"x":"差不多了"}',
               '{"type":"response_item","payload":["\\"role\\":\\"assistant\\"","看起來正常"]}', 'null 應該可以 "type":"assistant"']
        self.write(".claude/projects/p1/odd.jsonl", "\n".join(odd + [claude_line("大概沒問題")]))
        self.write(".codex/sessions/2027/01/01/odd.jsonl", "\n".join(
            ['{"type":"response_item","payload":{"type":"message","role":"assistant","content":"看起來正常"},"k":"\\"role\\":\\"assistant\\""}',
             '{"type":"response_item","payload":{"type":"message","role":"assistant","content":[7,{"text":null}]},"k":"理論上 \\"role\\":\\"assistant\\""}',
             '[{"role":"assistant"}, "我相信", "\\"role\\":\\"assistant\\""]', codex_line("差不多了")]))
        got = rf.from_transcripts(TODAY - dt.timedelta(days=6), 7, self.home)
        self.assertEqual((got["total"], got["phrases"]["大概沒問題"], got["phrases"]["差不多了"]), (2, 1, 1))
        self.assertEqual(rf.from_paths([self.home / ".claude/projects/p1/odd.jsonl"])["phrases"]["大概沒問題"], 1)

    def test_old_files_are_not_opened_and_missing_folders_mean_no_source(self):
        old = self.write(".claude/projects/p1/old.jsonl", claude_line("應該可以"))
        stamp = (dt.datetime.now() - dt.timedelta(days=40)).timestamp()
        os.utime(old, (stamp, stamp))
        got = rf.from_transcripts(TODAY - dt.timedelta(days=6), 7, self.home)
        self.assertEqual((got["total"], got["files"], got["sources"]), (0, 0, ["claude"]))
        empty = rf.from_transcripts(TODAY, 1, self.home / "nobody")
        self.assertEqual((empty["sources"], empty["total"]), ([], 0))

    def test_given_paths_count_plain_text_and_transcripts(self):
        note = self.write("reports/a.md", "✅ 做完了，看起來正常。\n理論上可以。")
        self.write("reports/b.txt", "都驗過了")
        self.write("reports/c.jsonl", claude_line("差不多了"))
        self.write("reports/skip.png", "應該可以")
        got = rf.from_paths([self.home / "reports"])
        self.assertEqual((got["total"], got["with_flags"], got["files"]), (3, 2, 3))
        one = rf.from_paths([note])
        self.assertEqual((one["total"], one["replies"]), (2, 1))

    def test_command_line(self):
        self.write("r.md", "應該可以")
        ok = subprocess.run([sys.executable, "-B", str(SCRIPTS / "redflag_count.py"), str(self.home / "r.md")],
                            capture_output=True, text=True, timeout=60)
        self.assertEqual(ok.returncode, 0)
        self.assertIn("REDFLAG_WORDS replies=1 with_flags=1 total=1 應該可以=1", ok.stdout)
        bad = subprocess.run([sys.executable, "-B", str(SCRIPTS / "redflag_count.py"), str(self.home / "nope.md")],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(bad.returncode, 2)


DEST = """====================================================
Name          : 備份碟
Kind          : Local
Mount Point   : /Volumes/Backup
ID            : 11111111-2222-3333-4444-555555555555
"""
NOW = dt.datetime(2027, 1, 20, 9, 0)


def fake_tmutil(destination, latest):
    def run(*args):
        return {"destinationinfo": destination, "latestbackup": latest}[args[0]]
    return run


class SystemBackupTests(Temp):
    def test_no_destination_says_no_system_backup(self):
        got = sb.check(NOW, runner=fake_tmutil((1, "tmutil: No destinations configured.\n"), (1, "")))
        self.assertEqual((got["state"], got["destinations"]), ("none", 0))
        text = "\n".join(sb.report_lines(got))
        self.assertIn("SYSTEM_BACKUP state=none destinations=0", text)
        self.assertIn("沒有設定系統備份", text)

    def test_recent_backup_is_ok_and_an_old_one_is_stale(self):
        latest = (0, "/Volumes/.timemachine/X/2027-01-10-031522.backup/2027-01-10-031522.backup\n")
        got = sb.check(NOW, runner=fake_tmutil((0, DEST), latest))
        self.assertEqual((got["state"], got["age_days"], got["latest"], got["kinds"]),
                         ("ok", 10, "2027-01-10T03:15", ["Local"]))
        self.assertNotIn("備份碟", "\n".join(sb.report_lines(got)))            # 不印磁碟名稱
        old = (0, "/Volumes/Backup/Backups.backupdb/Mac/2027-01-05-120000\n")
        got = sb.check(NOW, runner=fake_tmutil((0, DEST), old))
        self.assertEqual((got["state"], got["age_days"]), ("stale", 14))   # 1/5 12:00 → 1/20 09:00 是 14 天又 21 小時，已經超過
        got = sb.check(NOW, runner=fake_tmutil((0, DEST), (0, "/Volumes/B/2027-01-05-080000.backup\n")))
        self.assertEqual((got["state"], got["age_days"]), ("stale", 15))
        self.assertIn("超過 14 天", "\n".join(sb.report_lines(got)))

    def test_exactly_fourteen_days_is_still_ok(self):
        got = sb.check(NOW, runner=fake_tmutil((0, DEST), (0, "/V/2027-01-06-090000.backup\n")))
        self.assertEqual((got["state"], got["age_days"]), ("ok", 14))

    def test_unreadable_answers_are_unknown_not_ok(self):
        for runner in (fake_tmutil((0, DEST), (1, "tmutil: latestbackup requires Full Disk Access privileges.\n")),
                       fake_tmutil((0, DEST), (0, "no date here\n")),
                       fake_tmutil((1, "some other failure\n"), (0, "")),
                       fake_tmutil((None, "FileNotFoundError"), (None, ""))):
            got = sb.check(NOW, runner=runner)
            self.assertEqual(got["state"], "unknown")
            self.assertIn("不能當成正常", "\n".join(sb.report_lines(got)))

    def test_real_runner_uses_the_binary_named_by_the_environment(self):
        fake = self.write("tmutil", "#!/bin/sh\n[ \"$1\" = destinationinfo ] && { echo 'tmutil: No destinations configured.' >&2; exit 1; }\nexit 1\n", 0o755)
        env = {**os.environ, "TMUTIL_BIN": str(fake)}
        run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "system_backup_check.py")], capture_output=True,
                             text=True, timeout=60, env=env)
        self.assertEqual(run.returncode, 0)
        self.assertIn("SYSTEM_BACKUP state=none", run.stdout)
        gone = subprocess.run([sys.executable, "-B", str(SCRIPTS / "system_backup_check.py")], capture_output=True,
                              text=True, timeout=60, env={**os.environ, "TMUTIL_BIN": str(self.home / "no-such")})
        self.assertIn("SYSTEM_BACKUP state=unknown", gone.stdout)


FAKE_GH = "ghp_" + "a1B2c3D4e5" * 4            # secret-scan: allow (made-up test value)
FAKE_PLAIN = "x9" * 16                          # secret-scan: allow (made-up test value)


class SecretsLocationTests(Temp):
    def secrets(self, mode=0o700):
        folder = self.home / ".codex" / "secrets"
        folder.mkdir(parents=True)
        folder.chmod(mode)
        return folder

    def test_clean_folder_and_clean_files(self):
        folder = self.secrets()
        self.write(".codex/secrets/groq_api_key", "v", 0o600)
        self.write(".codex/secrets/service_account.json", "{}", 0o600)
        self.write(".zshrc", 'export GROQ_API_KEY="$(cat ~/.codex/secrets/groq_api_key)"\nexport PATH="$HOME/bin:$PATH"\n'
                             "export OPENAI_API_KEY=$OPENAI_KEY_FROM_FILE\nMAX_TOKENS=20000\n")
        got = sl.check(self.home, cws.find_key_formats)
        self.assertEqual((got["folder"]["state"], got["folder"]["mode"], got["folder"]["files"]), ("ok", "700", 2))
        self.assertEqual((got["hits"], got["scanned"]), ([], 1))
        self.assertIn("SECRETS_LOCATION dir=ok dir_mode=700 files=2 bad_mode=0 bad_name=0 scanned=1 hits=0",
                      sl.report_lines(got)[0])
        self.assertTrue(folder.is_dir())

    def test_loose_modes_and_odd_names_are_listed_by_name_only(self):
        self.secrets(0o755)
        self.write(".codex/secrets/groq_api_key", "super-secret-content", 0o644)
        self.write(".codex/secrets/OpenAI-Key", "v", 0o600)
        (self.home / ".codex/secrets/sub").mkdir()
        (self.home / ".codex/secrets/sub").chmod(0o755)
        got = sl.check(self.home, cws.find_key_formats)
        text = "\n".join(sl.report_lines(got))
        self.assertEqual(got["folder"]["state"], "warn")
        self.assertIn("~/.codex/secrets 權限是 755，應為 700", text)
        self.assertIn("secrets/groq_api_key 權限是 644，應為 600", text)
        self.assertIn("secrets/sub/ 權限是 755，應為 700", text)
        self.assertIn("secrets/OpenAI-Key 檔名不是 snake_case", text)
        self.assertNotIn("super-secret-content", text + json.dumps(got))

    def test_a_file_name_that_is_itself_a_key_is_masked(self):
        self.secrets()
        self.write(".codex/secrets/" + FAKE_GH, "v", 0o644)
        self.write(".codex/secrets/" + FAKE_PLAIN + "ZZ", "v", 0o600)
        got = sl.check(self.home, cws.find_key_formats)
        everything = "\n".join(sl.report_lines(got)) + json.dumps(got, ensure_ascii=False)
        self.assertNotIn(FAKE_GH, everything)
        self.assertNotIn(FAKE_PLAIN, everything)
        self.assertIn("secrets/ghp_**** 權限是 644", everything)
        self.assertIn("secrets/x9x9**** 檔名不是 snake_case", everything)
        self.assertIn("檔名本身長得像金鑰", everything)
        self.assertEqual(sl.shown_name("groq_api_key", cws.find_key_formats), "groq_api_key")

    def test_missing_folder(self):
        got = sl.check(self.home, cws.find_key_formats)
        self.assertEqual(got["folder"]["state"], "missing")
        self.assertIn("沒有 ~/.codex/secrets", "\n".join(sl.report_lines(got)))

    def test_hits_give_file_line_and_kind_and_never_the_value(self):
        self.secrets()
        self.write(".zshrc", f"# first line\nexport GITHUB_TOKEN={FAKE_GH}\nexport MY_SERVICE_API_KEY='{FAKE_PLAIN}'\n")
        self.write(".config/agent-tools/python-tools.env", f"PATH=/usr/bin\nSOME_SECRET={FAKE_PLAIN}\n")
        self.write(".config/agent-tools/notes.txt", f"TOKEN={FAKE_PLAIN}\n")             # 不是 *.env，不掃
        self.write(".claude/settings.json", json.dumps({"env": {"X_ACCESS_TOKEN": FAKE_PLAIN}}, indent=1))
        self.write(".codex/config.toml", 'api_key_file = "~/.codex/secrets/openai_api_key"\n')
        self.write("Documents/elsewhere.env", f"TOKEN={FAKE_PLAIN}\n")                   # 不在清單裡，不掃
        got = sl.check(self.home, cws.find_key_formats)
        hits = {(h["file"], h["line"], h["kind"]) for h in got["hits"]}
        self.assertEqual(hits, {("~/.zshrc", 2, "github"), ("~/.zshrc", 3, "named-assignment"),
                                ("~/.config/agent-tools/python-tools.env", 2, "named-assignment"),
                                ("~/.claude/settings.json", 3, "named-assignment")})
        everything = "\n".join(sl.report_lines(got)) + json.dumps(got, ensure_ascii=False)
        for secret in (FAKE_GH, FAKE_PLAIN, FAKE_GH[:8], FAKE_PLAIN[:8]):
            self.assertNotIn(secret, everything)
        self.assertIn("! ~/.zshrc:2 樣式=github", everything)

    def test_values_that_are_not_literals_do_not_count(self):
        for value in (b"$HOME/.codex/secrets/key_file_name", b"~/.codex/secrets/openai_api_key", b"short1",
                      b"/opt/x/.codex/secrets/some_key_1", b"{{OPENAI_API_KEY_PLACEHOLDER1}}", b"$(cat file_name_12345678901)",
                      b"https://example.com/oauth/token/v1", b"abcdefghijklmnopqrstuvwxyz", b"12345678901234567890123"):
            self.assertFalse(sl.literal_secret(value), value)
        self.assertTrue(sl.literal_secret(FAKE_PLAIN.encode()))

    def test_without_the_known_format_list_it_still_runs_and_says_so(self):
        self.secrets()
        self.write(".zprofile", f"export A_TOKEN={FAKE_PLAIN}\n")
        hits = sl.scan_bytes((self.home / ".zprofile").read_bytes(), None)
        self.assertEqual(hits, [(1, "named-assignment")])
        got = sl.check(self.home, None)
        got["known_formats"] = False
        self.assertIn("只用 named-assignment", "\n".join(sl.report_lines(got)))

    def test_command_line_with_a_home(self):
        self.secrets()
        self.write(".codex/secrets/a_key", "v", 0o640)
        run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "secrets_location_check.py"), "--home", str(self.home)],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0)                 # 只提醒
        self.assertIn("SECRETS_LOCATION dir=warn", run.stdout)
        self.assertIn("secrets/a_key 權限是 640", run.stdout)
        self.assertTrue(stat.S_IMODE((self.home / ".codex/secrets/a_key").stat().st_mode) == 0o640)   # 沒有改它


TOOLS_DOC = """# 工具清單

## 我用這些工具做這些事

- Obsidian：主要筆記（`/Applications/Obsidian.app`）。
- 舊閱讀器（`/Applications/Gone Reader.app`，去年裝的）。
- GitLab CLI `glab`（Homebrew 安裝），設定在 `~/.config/x.toml`，同一行的 `NOT_A_PACKAGE` 不算。另外 brew install ghostwriter-cli 裝過。
- 本機 MCP：`obsidian`、google-workspace。

## 已淘汰的工具（踩過的坑）

- 舊錄音工具（`/Applications/Old Recorder.app`），brew 的 `oldtool` 已移除。
"""


class ToolInventoryTests(Temp):
    def docs(self):
        self.write("sync/knowledge/我的工具清單.md", TOOLS_DOC)
        self.write("sync/knowledge/我的 AI 能幹清單.md", "# 能幹清單\n\n- Heptabase 白板、yt-dlp 下載字幕。\n")
        return ti.read_docs(self.home / "sync")

    def local(self, **over):
        base = {"formula": ["glab", "yt-dlp", "ripgrep"], "formula_source": "leaves",
                "formula_all": ["glab", "yt-dlp", "ripgrep", "openssl@3"], "cask": ["obsidian", "rectangle"],
                "app": ["Obsidian", "Heptabase", "Mystery Tool"], "mcp": ["obsidian", "google-workspace", "new-server"]}
        return {**base, **over}

    def test_both_directions(self):
        got = ti.compare(self.docs(), self.local(), which=lambda name: None)
        self.assertEqual(got["installed_not_listed"],
                         {"cask": ["rectangle"], "formula": ["ripgrep"], "app": ["Mystery Tool"], "mcp": ["new-server"]})
        self.assertEqual([(c["kind"], c["name"], c["line"]) for c in got["listed_not_installed"]],
                         [("app", "Gone Reader", 6), ("brew", "ghostwriter-cli", 7)])
        text = "\n".join(ti.report_lines(got, ["a", "b"]))
        self.assertIn("TOOL_INVENTORY docs=2 cask=2 formula=3 app=3 mcp=3 unavailable=none installed_not_listed=4 listed_not_installed=2", text)
        self.assertIn("裝了沒記 app（1）：Mystery Tool", text)
        self.assertIn("記了沒裝 /Applications/Gone Reader.app：我的工具清單.md 第 6 行", text)
        self.assertNotIn("Old Recorder", text)               # 已淘汰那一節不算
        self.assertNotIn("oldtool", text)

    def test_a_tool_found_on_path_or_ignored_is_not_reported(self):
        got = ti.compare(self.docs(), self.local(), which=lambda name: "/opt/bin/" + name)
        self.assertEqual([c["name"] for c in got["listed_not_installed"]], ["Gone Reader"])
        got = ti.compare(self.docs(), self.local(), {"Mystery Tool", "gone reader", "RECTANGLE"}, which=lambda name: None)
        self.assertNotIn("app", got["installed_not_listed"])
        self.assertNotIn("cask", got["installed_not_listed"])
        self.assertEqual([c["name"] for c in got["listed_not_installed"]], ["ghostwriter-cli"])

    def test_a_kind_that_could_not_be_listed_is_unavailable_not_empty(self):
        got = ti.compare(self.docs(), self.local(cask=None, formula=None, formula_all=None, formula_source=None, mcp=None),
                         which=lambda name: None)
        self.assertEqual(sorted(got["unavailable"]), ["cask", "formula", "mcp"])
        self.assertEqual([c["kind"] for c in got["listed_not_installed"]], ["app"])    # 查不到 brew 就不說「沒裝」
        self.assertIn("? cask 這一類這次查不到", "\n".join(ti.report_lines(got, ["a"])))

    def test_local_inventory_reads_apps_and_parses_the_mcp_list(self):
        apps = self.home / "Applications"
        (apps / "Foo Bar.app").mkdir(parents=True)
        (apps / "not-an-app").mkdir()
        answers = {("brew", "leaves"): ["glab"], ("brew", "list", "--formula", "-1"): ["glab", "libx"],
                   ("brew", "list", "--cask", "-1"): None,
                   ("claude", "mcp", "list"): ["Checking MCP server health...", "", "obsidian: npx -y x - ✓ Connected",
                                               "claude.ai Notion: https://example.com/mcp - ! Needs authentication",
                                               "google-workspace: http://127.0.0.1:8000/mcp (HTTP) - ✓ Connected"]}
        got = ti.local_inventory(self.home, runner=lambda argv, timeout=60: answers[tuple(argv)], app_dirs=[apps, self.home / "none"])
        self.assertEqual((got["formula"], got["formula_source"], got["cask"], got["app"], got["mcp"]),
                         (["glab"], "leaves", None, ["Foo Bar"], ["google-workspace", "obsidian"]))
        none = ti.local_inventory(self.home, with_mcp=False, runner=lambda argv, timeout=60: None, app_dirs=[apps])
        self.assertEqual((none["formula"], none["formula_source"], none["mcp"], none["mcp_skipped"]), (None, None, None, True))
        self.assertEqual(ti.compare(self.docs(), none)["unavailable"], ["cask", "formula"])      # 自己跳過的 MCP 不算查不到

    def test_command_line_needs_the_documents(self):
        run = subprocess.run([sys.executable, "-B", str(SCRIPTS / "tool_inventory_check.py"), "--sync-root",
                              str(self.home / "empty"), "--no-mcp"], capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 2)
        self.assertIn("兩份工具清單都讀不到", run.stderr)


class CollectHooksTests(Temp):
    """收集腳本真的會印出新的幾行（接進既有流程，不是沒人呼叫的腳本）。"""

    def run_collect(self, *extra, **env):
        projects, sync = self.home / "projects", self.home / "sync"
        projects.mkdir(exist_ok=True)
        (sync / "skills").mkdir(parents=True, exist_ok=True)
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / "collect_weekly_signals.py"), "--projects-root",
                               str(projects), "--sync-root", str(sync), "--home", str(self.home), *extra],
                              capture_output=True, text=True, timeout=180, env={**os.environ, **env})

    def test_weekly_lines_and_monthly_backup_line(self):
        import schedule_runlog as rl
        rl.write_phase(rl.log_dir(None, self.home), "skill-selfcheck", "start", rl.now_local() - dt.timedelta(minutes=5))
        rl.write_phase(rl.log_dir(None, self.home), "skill-selfcheck", "stop", reason="開工前檢查沒過")
        (self.home / ".codex/secrets").mkdir(parents=True)
        (self.home / ".codex/secrets").chmod(0o700)
        self.write(".zshrc", f"export A_TOKEN={FAKE_PLAIN}\n")
        self.write(".claude/projects/p/a.jsonl", claude_line("理論上可以"))
        fake = self.write("tmutil", "#!/bin/sh\necho 'tmutil: No destinations configured.' >&2\nexit 1\n", 0o755)
        plain = self.run_collect()
        self.assertEqual(plain.returncode, 0, plain.stderr)
        self.assertIn("SCHEDULE_RUNS days=7 schedules=5 starts=1 finished=0 stopped=1", plain.stdout)
        self.assertIn("! 提早停下", plain.stdout)
        self.assertIn("SECRETS_LOCATION dir=ok dir_mode=700 files=0 bad_mode=0 bad_name=0 scanned=1 hits=1", plain.stdout)
        self.assertIn("! ~/.zshrc:1 樣式=named-assignment", plain.stdout)
        self.assertNotIn(FAKE_PLAIN, plain.stdout)
        self.assertNotIn("REDFLAG_WORDS", plain.stdout)      # 沒帶 --transcripts 就不讀對話
        self.assertNotIn("SYSTEM_BACKUP", plain.stdout)      # 月復盤沒到期、也沒要求
        full = self.run_collect("--transcripts", "--monthly-checks", TMUTIL_BIN=str(fake))
        self.assertEqual(full.returncode, 0, full.stderr)
        self.assertIn("REDFLAG_WORDS days=7 replies=1 with_flags=1 total=1", full.stdout)
        self.assertIn("SYSTEM_BACKUP state=none destinations=0", full.stdout)
        data = json.loads(self.run_collect("--json", "--monthly-checks", TMUTIL_BIN=str(fake)).stdout)
        self.assertEqual((data["schedule_runs"]["schedules"][0]["name"], data["system_backup"]["state"],
                          data["secrets_location"]["hits"][0]["kind"], data["redflags"]),
                         ("skill-selfcheck", "none", "named-assignment", None))

    def test_a_broken_neighbour_check_becomes_one_unknown_line(self):
        self.assertEqual(cws.safely("x", lambda: 1 / 0)["error"][:20], "x: ZeroDivisionError")
        lines = cws.neighbour_lines("SCHEDULE_RUNS", {"error": "x: boom"}, lambda r: ["never"])
        self.assertEqual(len(lines), 1)
        self.assertIn("SCHEDULE_RUNS state=unknown", lines[0])
        self.assertIn("不能寫成正常", lines[0])
        self.assertEqual(cws.neighbour_lines("X", None, lambda r: ["never"]), [])
        self.assertEqual(cws.neighbour_lines("X", {"a": 1}, lambda r: "one line"), ["one line"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_SMALL_CHECKS_PY_FA17555A43

# agent-weekly-review/tests/test_video_revisions.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_video_revisions.py")"
cat > "{{SYNC_ROOT}}/skills/agent-weekly-review/tests/test_video_revisions.py" <<'AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_VIDEO_REVISIONS_PY_2E3E6C88E3'
"""collect_weekly_signals.py 讀各專案 REVISIONS.md（影片修改紀錄）的測試。

執行：cd skills/agent-weekly-review && python3 -m unittest discover -s tests
全部用暫存的假專案，不讀真正的專案資料夾。
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "collect_weekly_signals.py"
sys.path.insert(0, str(SCRIPT.parent))
import collect_weekly_signals as cws  # noqa: E402

TODAY = dt.date(2026, 12, 30)
SINCE = TODAY - dt.timedelta(days=6)
HEAD = ("# 修改紀錄\n\n| 日期 | 版次 | 收到幾條意見 | 改了幾條 | 沒改的與原因 | 花的時間 |\n"
        "| :-- | --: | --: | --: | :-- | :-- |\n")


def table(*rows: str) -> str:
    return HEAD + "".join(f"| {row} |\n" for row in rows)


class RevisionRowsTest(unittest.TestCase):
    def test_fixed_table_reads_versions_pilots_and_counts(self):
        rows = cws.revision_rows(table("2026-12-28 | 樣片 1 | 0 | 0 | — | ", "2026-12-29 | 1 | 2 | 2 | — | ",
                                       "2026/12/30 | 第 2 版 | 5 條 | 4 | 片尾 logo：等檔 | 40 分"))
        self.assertEqual([(r["pilot"], r["version"], r["comments"], r["fixed"]) for r in rows],
                         [(True, None, 0, 0), (False, 1, 2, 2), (False, 2, 5, 4)])
        self.assertEqual(rows[2]["date"], dt.date(2026, 12, 30))

    def test_columns_are_found_by_name_and_notes_are_not_versions(self):
        text = ("| 版次 | 備註 | 日期 | 收到幾條意見 |\n| --- | --- | --- | --- |\n"
                "| 1 | 第一版 | 2026-12-30 | — |\n| 說明 | 這列不是版次 | | |\n| 2 | | 12/31 | 3 |\n")
        rows = cws.revision_rows(text)
        self.assertEqual([(r["version"], r["comments"], r["date"]) for r in rows],
                         [(1, None, dt.date(2026, 12, 30)), (2, 3, None)])

    def test_a_date_in_the_version_cell_is_not_the_version(self):
        rows = cws.revision_rows(table("2026-12-28 | 樣片 | 2 | 2 | — | ", "2026-12-29 | 2026-12-29 v2 | 3 | 3 | — | ",
                                       "2026-12-30 | 12/30 第三版 | 5 | 5 | — | ", "2026-12-30 | 第二版 | 4 | 4 | — | ",
                                       "2026-12-30 | 正式版 v1.2 | 4 | 4 | — | ", "2026-12-30 | 第十二版（12:30 交） | 1 | 1 | — | ",
                                       "2026-12-30 | 2026/12/30 | 1 | 1 | — | "))
        self.assertEqual([r["version"] for r in rows], [None, 2, 3, 2, 1, 12])       # the last row names no version
        for cell, wanted in (("3", 3), ("V4", 4), ("第 5 版", 5), ("二十一版", 21), ("review 2", 2), ("正式版", None)):
            self.assertEqual(cws.revision_version(cell), wanted, cell)

    def test_a_film_whose_version_cells_carry_dates_is_not_two_thousand_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = Path(tmp) / "p1"
            film.mkdir()
            (film / "REVISIONS.md").write_text(table("2026-12-28 | 樣片 | 2 | 2 | — | ", "2026-12-29 | 2026-12-29 v1 | 3 | 3 | — | ",
                                                     "2026-12-30 | 2026-12-30 v2 | 5 | 5 | — | "), encoding="utf-8")
            got = cws.video_revisions(Path(tmp), SINCE, TODAY)
        self.assertEqual((got["films"][0]["versions"], got["avg_versions"]), (2, 2.0))

    def test_a_file_without_the_table_is_none(self):
        self.assertIsNone(cws.revision_rows("# 修訂說明\n\n隨手記的東西。\n| a | b |\n| - | - |\n| 1 | 2 |\n"))
        self.assertEqual(cws.revision_rows(HEAD), [])

    def test_rows_of_another_table_in_the_file_are_not_versions(self):
        other = "\n## 素材清單\n\n| 編號 | 檔名 | 秒數 |\n| --- | --- | --- |\n| 7 | a.mp4 | 12 |\n| 8 | b.mp4 | 30 |\n"
        rows = cws.revision_rows(table("2026-12-29 | 1 | 2 | 2 | — | ") + other)
        self.assertEqual([(r["version"], r["comments"]) for r in rows], [(1, 2)])
        rows = cws.revision_rows(other + "\n" + table("2026-12-29 | 1 | 2 | 2 | — | ") + "說明文字\n| 9 | c.mp4 | 5 |\n")
        self.assertEqual([(r["version"], r["comments"]) for r in rows], [(1, 2)])

    def test_a_second_table_with_the_same_header_is_read_too(self):
        rows = cws.revision_rows(table("2026-12-29 | 1 | 2 | 2 | — | ") + "\n## 短版\n\n"
                                 + table("2026-12-30 | 1 | 4 | 4 | — | "))
        self.assertEqual([(r["version"], r["comments"]) for r in rows], [(1, 2), (1, 4)])

    def test_comment_count_is_the_number_of_items_not_a_date(self):
        rows = cws.revision_rows(table("2026-12-29 | 1 | 12/28 收到 3 條 | 12/29 改 2 條 | — | ",
                                       "2026-12-30 | 2 | 12/30 | 0 | — | "))
        self.assertEqual([(r["comments"], r["fixed"]) for r in rows], [(3, 2), (None, 0)])
        for cell, want in (("3", 3), ("5 條", 5), ("共 4 條", 4), ("3（含 1 條重複）", 3), ("2 版共 5 條", 5),
                           ("3 則", 3), ("0", 0), ("—", None), ("", None), ("12/28", None), ("2026-12-28", None),
                           ("14:30 收到", None), ("12/28 收到 3 條", 3)):
            self.assertEqual(cws.revision_count(cell), want, cell)


class VideoRevisionsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="video-revisions-"))
        self.addCleanup(shutil.rmtree, self.root, True)

    def put(self, where: str, text: str, mtime: dt.date | None = None) -> Path:
        f = self.root / where / "REVISIONS.md"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        if mtime:
            stamp = dt.datetime.combine(mtime, dt.time(12)).timestamp()
            os.utime(f, (stamp, stamp))
        return f

    def test_films_with_a_row_in_the_window_are_counted(self):
        self.put("course/100_Todo/drafts/intro", table("2026-12-27 | 樣片 1 | 0 | 0 | — | ", "2026-12-28 | 1 | 0 | 0 | — | ",
                                                        "2026-12-29 | 2 | 6 | 5 | 配樂：待選 | ", "2026-12-30 | 3 | 2 | 2 | — | "))
        self.put("course/100_Todo/projects/talk/short", table("2026-12-30 | 1 | 0 | 0 | — | "))
        self.put("old/100_Todo/archive/video/trip", table("2026-11-01 | 1 | 0 | 0 | — | ", "2026-11-02 | 2 | 9 | 9 | — | "))
        self.put("notes", "# 別的用途\n沒有表。\n", mtime=dt.date(2026, 1, 1))
        got = cws.video_revisions(self.root, SINCE, TODAY)
        self.assertEqual([(f["film"], f["versions"], f["comments"], f["pilots"], f["last"]) for f in got["films"]],
                         [("course/100_Todo/drafts/intro", 3, 8, 1, "2026-12-30"),
                          ("course/100_Todo/projects/talk/short", 1, 0, 0, "2026-12-30")])
        self.assertEqual(got["skipped"], [])
        self.assertEqual(got["avg_versions"], 2.0)
        self.assertEqual(got["avg_comments_per_version"], 2.0)     # 8 條 / 4 個有數字的版次
        lines = cws.video_revision_lines(got)
        self.assertTrue(lines[0].startswith("VIDEO_REVISIONS films=2 avg_versions=2.0 avg_comments_per_version=2.0"), lines[0])
        self.assertIn("  course/100_Todo/drafts/intro: versions=3 comments=8 pilots=1 last=2026-12-30", lines)

    def test_no_file_prints_nothing(self):
        (self.root / "empty" / "100_Todo" / "drafts").mkdir(parents=True)
        got = cws.video_revisions(self.root, SINCE, TODAY)
        self.assertEqual((got["films"], got["skipped"]), ([], []))
        self.assertEqual(cws.video_revision_lines(got), [])

    def test_unreadable_or_odd_files_are_listed_and_do_not_stop_the_rest(self):
        self.put("a/100_Todo/drafts/good", table("2026-12-30 | 1 | 0 | 0 | — | "))
        bad = self.put("a/100_Todo/drafts/big5", "x")
        bad.write_bytes("| 日期 | 版次 | 收到幾條意見 |\n".encode("big5") + b"\xff\xfe\x00")
        self.put("a/100_Todo/drafts/other", "# 這週才改的別種檔\n")            # 窗內改過、卻沒有那張表
        self.put("a/100_Todo/drafts/far", table("2099-01-01 | 1 | 0 | 0 | — | "))   # 日期在未來，不算窗內
        got = cws.video_revisions(self.root, SINCE, TODAY)
        self.assertEqual([f["film"] for f in got["films"]], ["a/100_Todo/drafts/good"])
        self.assertEqual(sorted(got["skipped"]), ["a/100_Todo/drafts/big5: UnicodeDecodeError",
                                                  "a/100_Todo/drafts/other: 找不到「版次」與「意見」欄的表"])
        self.assertIn("  skipped: a/100_Todo/drafts/big5: UnicodeDecodeError", cws.video_revision_lines(got))

    def test_a_crash_inside_becomes_a_skipped_line(self):
        with mock.patch.object(cws, "video_revisions", side_effect=RuntimeError("boom")):
            got = cws.safe_video_revisions(self.root, SINCE, TODAY)
        self.assertEqual((got["films"], got["skipped"]), ([], ["video_revisions: RuntimeError"]))
        self.assertTrue(cws.video_revision_lines(got)[0].startswith("VIDEO_REVISIONS films=0 avg_versions=n/a"))
        self.assertEqual(cws.video_revisions(self.root / "missing", SINCE, TODAY)["skipped"], ["missing: FileNotFoundError"])

    def test_whole_collection_prints_the_line_only_when_there_is_data(self):
        sync, home = self.root / "sync", self.root / "home"
        projects = self.root / "projects"
        for d in (sync, home, projects):
            d.mkdir()
        today = dt.date.today().isoformat()
        base = [sys.executable, str(SCRIPT), "--projects-root", str(projects), "--sync-root", str(sync), "--home", str(home)]
        run = subprocess.run(base, capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn("VIDEO_REVISIONS", run.stdout)
        self.assertIn("TREND HEADER", run.stdout)
        f = projects / "demo" / "100_Todo" / "drafts" / "film" / "REVISIONS.md"
        f.parent.mkdir(parents=True)
        f.write_text(table(f"{today} | 1 | 0 | 0 | — | ", f"{today} | 2 | 4 | 3 | 字幕：待確認 | "), encoding="utf-8")
        (projects / "demo" / "100_Todo" / "drafts" / "broken").mkdir()
        (projects / "demo" / "100_Todo" / "drafts" / "broken" / "REVISIONS.md").write_bytes(b"\xff\xfe\x00|")
        run = subprocess.run(base, capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("VIDEO_REVISIONS films=1 avg_versions=2.0 avg_comments_per_version=2.0", run.stdout)
        self.assertIn("  demo/100_Todo/drafts/film: versions=2 comments=4 pilots=0", run.stdout)
        self.assertIn("  skipped: demo/100_Todo/drafts/broken: UnicodeDecodeError", run.stdout)
        self.assertIn("TREND HEADER", run.stdout, "讀不到的檔不能中斷後面的收集")
        run = subprocess.run(base + ["--json"], capture_output=True, text=True, timeout=120)
        self.assertEqual(json.loads(run.stdout)["video_revisions"]["films"][0]["versions"], 2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AGENT_WEEKLY_REVIEW_TESTS_TEST_VIDEO_REVISIONS_PY_2E3E6C88E3

if [ -n "$lazypack_backup" ]; then
  lazypack_changed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    if [ -f "$lazypack_skill_dir/$lazypack_rel" ]; then
      cmp -s "$lazypack_file" "$lazypack_skill_dir/$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
    fi
  done)"
  lazypack_removed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    printf '%s\n' "$lazypack_shipped" | grep -qxF -e "$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
  done)"
  printf '%s\n' "agent-weekly-review：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "agent-weekly-review：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "agent-weekly-review：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "agent-weekly-review：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/agent-weekly-review/SKILL.md" && echo "agent-weekly-review installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
