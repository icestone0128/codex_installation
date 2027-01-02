# 13-Brainstorm-規劃模式

> 2026-05-24 更新：本文件已改為自含式 Skill 安裝文件。請使用文末「內建 Skill 完整安裝內容」，不需要額外的舊版獨立 skills 子目錄。


## 目標

把既有 `/brainstorm` 規劃流程與 RDQ 需求探索四象限法整合成三 Agent 共用的單一全域 skill，同時支援 Codex、Claude、AntiGravity。

這個 skill 用在「先想清楚再動手」的情境。每次觸發且使用者尚未指定模式時，先詢問要使用 Quick 或 RDQ：Quick 以最少互動完成假設、方案與計劃；RDQ 先用四象限釐清隱藏需求、風險與驗收條件，確認需求規格卡後再產出執行計劃。三 Agent 使用同一輸入／輸出契約，只有提問 UI 與可讀取的專案內容介面可以不同。

## 前置條件

- 已完成 `README.md` 的設定表。
- 已知道三 Agent 共用 skills 主版本：`{{SYNC_ROOT}}/skills`。
- 已完成或讀過 `11-Codex-Skill-Creator-工作流.md`。
- 若使用 Obsidian 全域 skill 索引，已知道位置：

```text
{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/全域 Skills/全域 Skills 同步.md
```

## 固定結論

- skill 名稱：`brainstorm`
- 正式安裝位置：

```text
{{SYNC_ROOT}}/skills/brainstorm/
```

- 本文件已內嵌可直接建立的 skill 原始檔：

```text
本文件文末內嵌內容：brainstorm/SKILL.md
本文件文末內嵌內容：brainstorm/agents/openai.yaml
本文件文末內嵌內容：brainstorm/references/rdq-method.md
本文件文末內嵌內容：brainstorm/references/rdq-question-bank.md
本文件文末內嵌內容：brainstorm/references/rdq-spec-template.md
本文件文末內嵌內容：brainstorm/references/rdq-method-positioning.md
本文件文末內嵌內容：brainstorm/references/source-adaptation.md
```

- 共用觸發方式是 skill metadata 與自然語意；當前 Agent 若支援顯式 skill 呼叫可作為 adapter，例如：
  - `$brainstorm`
  - `brainstorm 我想做一個記帳 App`
  - `/brainstorm 我想改善目前的工作流程`
  - `用 RDQ 幫我先釐清這個機構設計任務`
  - `先訪談我再做`
  - `先幫我規劃，不要直接執行`
  - `請先把這個想法整理成計劃`

## 直接安裝

下載本 repo 後，直接使用本文文末的內建安裝腳本建立到 `{{SYNC_ROOT}}/skills`：

```bash
mkdir -p "{{SYNC_ROOT}}/skills/brainstorm"
```

安裝請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。

如果你已經有同名 skill，先備份再覆蓋：

```bash
mkdir -p "{{SYNC_ROOT}}/backups"
B="{{SYNC_ROOT}}/backups/brainstorm.bak.$(date +%Y%m%d-%H%M%S)"
cp -R "{{SYNC_ROOT}}/skills/brainstorm" "$B" && touch "$B"
```

備份放 `backups/`，不要放在 `skills/` 裡：`skills/` 底下每個資料夾都會被三個 Agent 當成一個技能。安裝請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。

## 驗證安裝

檢查檔案存在：

```bash
find "{{SYNC_ROOT}}/skills/brainstorm" -maxdepth 3 -type f -print
```

應看到：

```text
{{SYNC_ROOT}}/skills/brainstorm/SKILL.md
{{SYNC_ROOT}}/skills/brainstorm/agents/openai.yaml
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-question-bank.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-spec-template.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method-positioning.md
{{SYNC_ROOT}}/skills/brainstorm/references/source-adaptation.md
```

檢查 frontmatter：

```bash
sed -n '1,12p' "{{SYNC_ROOT}}/skills/brainstorm/SKILL.md"
```

應包含：

```markdown
---
name: brainstorm
description: Use when the user says brainstorm, $brainstorm, /brainstorm, 規劃模式, 用 RDQ, 先訪談我...
metadata:
  short-description: 先選 Quick 或 RDQ，再確認需求與計劃
---
```

安裝後，對 Codex、Claude、AntiGravity 分別開新對話或重載 skill 清單。

## 何時會觸發

使用者提出以下需求時應使用：

- 「brainstorm 我想做一個新工具」
- `$brainstorm`
- 「/brainstorm 我想改善這個專案」
- 「用 RDQ 幫我釐清需求」
- 「先訪談我再做」
- 「先幫我規劃，不要執行」
- 「我有一個模糊想法，幫我釐清」
- 「先列方案比較，等我確認後再做」

不應用在：

- 使用者已經要求直接做一個明確的小修正。
- 單純查詢事實、翻譯、改一句文字。
- 已有清楚規格且使用者明確不要再討論方案。

## 工作流程

1. 若使用者尚未指定，第一個問題先詢問 Quick 或 RDQ。
2. Quick：輕量讀取上下文、回顯假設、最多問 5 個關鍵問題、比較方案、產出計劃。
3. RDQ：靜默選擇 RDQ Lite／Full，用四象限擷取已知、解答疑問、訪談隱藏需求、提出未知風險。
4. RDQ 先產出一頁 `draft` 需求規格卡；使用者確認後改為 `confirmed`。
5. confirmed 規格卡交回 Brainstorm 產出執行計劃，不重問已確認事項。
6. Quick 與 RDQ 都要等執行計劃確認後才開始做事。
7. 溝通深度預設半技術，依使用者語氣調整，不再增加另一輪開場選擇。
8. RDQ 原始 `lesson` 領域已替換為 `mechanical` 機構工程與產品開發題庫。

## 硬性閘門

在使用者確認計劃之前，不可以：

- 寫程式碼或修改既有檔案。
- 建立專案結構或 scaffold。
- 執行會改變狀態的安裝、設定、部署、刪除、搬移動作。
- 把初步假設當成已確認需求。

允許做的事：

- 讀取相關檔案。
- 檢查狀態。
- 詢問問題。
- 整理方案。
- 產出計劃書草稿。

## 計劃書位置

三 Agent 共用版不在安裝時固定 `PLANS_DIR`。使用 skill 時才依專案狀況決定：

1. 若目前專案有 `100_Todo/`，預設放在 `100_Todo/projects/brainstorm/`。
2. 若目前專案已有明確規劃目錄且使用者要求沿用，可放在該既有目錄。
3. 若使用者指定位置，以使用者指定為準。
4. 若使用者只想在對話中看計劃，不需要建立檔案。

檔名建議：

```text
YYYY-MM-DD-[主題關鍵字].md
```

## 同步 Obsidian 全域 Skill 索引

若你使用 Obsidian 記錄全域 skills，新增或更新這個 skill 後，同步：

```text
{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/全域 Skills/全域 Skills 同步.md
```

至少補三處：

1. 自訂全域 Skills 表格。
2. Skill 摘要段落。
3. 最近同步紀錄。

範例表格列：

```markdown
| `brainstorm` | `{{SYNC_ROOT}}/skills/brainstorm/SKILL.md` | Brainstorm 規劃模式；用引導式問答把模糊想法轉成可執行計劃，確認前不實作 | 已同步 |
```

## 來源工具 轉換重點

| 來源工具 原流程 | 三 Agent 相容做法 |
| --- | --- |
| `/brainstorm` slash command | 可保留為觸發語；顯式呼叫使用實際名稱 `$brainstorm` |
| 來源工具的全域 skills 路徑 | 需要全域觸發時改用 `{{CODEX_HOME}}/skills` |
| 來源工具的專案級 skills | 改放該專案 `000_Agent/skills`，只服務該專案 |
| `000_Agent/skills` symlink | 不建立；`000_Agent/skills` 是本地 skill 區，不等於 Codex 全域 skills |
| `AskUserQuestion` | 不當成共用依賴；三 Agent 有原生選項 UI 時使用，沒有時改為純文字編號 |
| 安裝時固定 `PLANS_DIR` | 使用 skill 時依專案決定 |
| RDQ 的 ChatGPT 與 Claude 分流 repo | 抽出共用四象限、互動預算與規格卡，差異只保留在 Agent execution notes 與 `agents/openai.yaml` |
| RDQ 原始 `lesson` 教材題庫 | 完整替換為 `mechanical` 機構工程與產品開發 |

## 踩坑修正

- 不要把原始 來源工具 安裝段落直接照貼到 Codex。
- 不要建立 來源工具的 skills 路徑或 command shim；專案級 skill 只放該專案 `000_Agent/skills`。
- 共用核心不假設 `/brainstorm` 會被任一 UI 特別處理；要在 `description` 寫清楚自然語意觸發，各 Agent 顯式呼叫另記 adapter。
- 不要另外安裝會競爭觸發的 `rdq` skill；RDQ 是 `brainstorm` 的內建深度模式。
- 頂層只詢問 Quick／RDQ；RDQ Lite／Full 由 Agent 靜默判定，不再詢問使用者。
- 安裝後通常要對三 Agent 分別開新對話或重載入口。
- 這個 skill 是規劃閘門，不是自動執行工具；使用者確認前不要動檔案。

## 設定範例

本機曾建立：

```text
{{SYNC_ROOT}}/skills/brainstorm/SKILL.md
{{SYNC_ROOT}}/skills/brainstorm/agents/openai.yaml
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-question-bank.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-spec-template.md
{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method-positioning.md
{{SYNC_ROOT}}/skills/brainstorm/references/source-adaptation.md
```

並已把原始 來源工具 `/brainstorm` 安裝劇本轉成 三 Agent 相容流程。下載者應使用自己的 `{{CODEX_HOME}}` 與自己的專案位置。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`brainstorm`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- brainstorm ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "brainstorm：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "brainstorm：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/brainstorm"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
references/agent-adapters.md
references/builder-check.md
references/quick-interview.md
references/quick-plan.md
references/rdq-method-positioning.md
references/rdq-method.md
references/rdq-question-bank.md
references/rdq-spec-template.md
references/source-adaptation.md
references/visual-companion.md
scripts/check_rdq_spec.py
scripts/visual_companion.py
tests/test_check_rdq_spec.py
tests/test_fix7.py
tests/test_spacing_core.py
tests/test_visual_companion.py'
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
    printf '%s\n' "brainstorm：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/brainstorm.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "brainstorm：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/brainstorm.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "brainstorm：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "brainstorm：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "brainstorm：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/brainstorm"
# brainstorm/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/SKILL.md" <<'AGENT_LAZYPACK_BRAINSTORM_SKILL_MD_0E95F5A366'
---
name: brainstorm
description: "觸發：brainstorm、$brainstorm、規劃模式、用 RDQ、需求訪談、先訪談我、先想清楚再動手。先確認需求與計劃再實作。"
metadata:
  short-description: 先確認需求與計劃（Quick 或 RDQ），同意後才實作
  version: "0.3.17"
  last-updated: "2027-01-02"
---

# Brainstorm：Quick／RDQ 規劃模式

把模糊想法轉成可確認的需求與可執行計劃。Codex、Claude 與 AntiGravity 共用這一個規劃入口；RDQ 是內建的深度模式，不另外安裝或觸發第二個 `rdq` skill。

## 開場：提案，或模式選擇題

本 skill 被觸發時，先判斷開場走哪一條；使用者已說「Quick」「用 RDQ」或等價語意就直接進該模式，下面都不用問。

1. **提案開場（不問模式）**：本 skill 是自己判斷觸發的（使用者沒有點名 brainstorm、規劃模式或要求先訪談）、你會推薦 Quick、需求加上專案內容（先照 Q2 讀）已經夠你提出一版設計時，開場只有兩樣東西：
   - 提案：用「如果交給我決定，我會這樣做」開頭，照使用者會碰到的樣子寫（看到什麼、怎麼操作、要緊的規則），三百字以內；他談過做法才寫做法上的選擇。結尾請他覺得可以就回「照這樣」。
   - 出口：「不需要規劃的話，說『直接做』就好；想先把細節對一遍，說『先訪談』。」
   - 他回「照這樣」：代表同意這個方向與設計。進 Quick，Q1–Q2 視為已完成、跳過 Q3–Q5，照提案寫 Q6 計劃（提案裡你自己補的仍歸「我替你決定的」），Q6.5 與 Q7 照舊。
   - 他只改其中幾點：照改後把改過的地方回顯一次，他同意就同上；改到方向都變了，進 Quick 從 Q3 走。
   - 他說先訪談、Quick 或 RDQ：進該模式（先訪談＝Quick 從 Q3 開始），不再出模式選擇題。
2. **小修短路徑（不問模式）**：使用者點名 brainstorm，但要處理的是小修或微調時，先照 Q2 讀上下文；改動貼得完就直接走〈Q2.5 短路徑〉。貼不完的處理寫在 Q2.5。
3. **模式選擇題**：其餘情況（使用者點名要規劃、自己觸發但提不出提案、或你會推薦 RDQ），第一個主要問題固定是：

```text
這次想用哪一種規劃？

1. Quick：快速釐清、比較方案、產出執行計劃；適合一般、可逆、單一產出的任務。
2. RDQ：先用四象限探索隱藏需求與風險，確認需求規格卡後再產出執行計劃；適合中大型、跨天、公開、花錢或不可逆的任務。
```

- 給一句推薦理由，選擇權留給使用者。該用 RDQ 的任務不附提案。
- 自己觸發時在選擇題後多加一行：「不需要規劃的話，說『直接做』就好。」使用者點名要規劃時不加這行。
- 使用者說「你決定」時：單一、可逆、半天內可完成的任務選 Quick；多產出、跨天、公開、花錢或不可逆的任務選 RDQ，並明說選擇結果。
- 這幾個條件怎麼算（本 skill 各處同一個意思）：「公開」是不必由使用者個別給權限就看得到（公開網址、社群貼文、公開 repo、上架）；只發給指名的一群人（例如一個班的家長）不算公開，但發出去收不回來，那一步照不可逆處理，先給使用者看過再發。「跨天」是你估做出成品要超過一個工作天，或中間要等別人回覆才能接著做；看的是製作的工夫，不是成品或活動本身多長，估不準就當成跨天。

三條開場共用：

- 自己觸發的時機：使用者要做新東西或會動到好幾處的改動，還有會改變成品的事沒定，而且不在下面的不觸發清單裡。
- 尚未進入 Quick／RDQ 時，使用者明確說「直接做」「不要規劃」，就退出本 skill，依一般任務流程處理；先用一行說出你替他決定的關鍵做法（平台、語言、媒材或工具），說完就開始、不另外等確認（他馬上回話就照改）；看過提案才說直接做的，照提案那一版做。已進入 RDQ 後的停止語依 `rdq-method.md` 收斂成規格卡，仍須完成確認閘門。
- 溝通深度預設為半技術模式；使用者指定小白或工程師模式時再切換，不另外增加一次開場選擇。
- 同一段對話裡使用者已經回絕過一次規劃，之後不要再自己觸發本 skill；他再點名才進來。
- 下列情況不自己觸發，照一般流程做：要做的是介紹 RDQ 或規劃方法本身的簡報、文章、影片（講方法不是跑方法）；需求已經完整、「照上次那樣做」；小修改、除錯、純查詢；正在執行的任務追加調整；開工、收工、專案初始化；另一個自帶訪談的技能（例如 `agent-dev-coach`、`rightproblem-coach`、影片技能的訪談）正在進行中。
- 一個檔案就做得完的獨立新東西（一支腳本、一次性小工具），沒交代的地方都有明顯預設時，也不自己觸發：直接做，做完說出各採用哪個預設，讓使用者指出要改的地方。

## 共用硬性閘門

在使用者完成目前模式要求的確認之前，不可以：

- 寫程式碼或修改既有檔案。
- 建立專案結構或 scaffold。
- 執行會改變狀態的安裝、設定、部署、刪除或搬移。
- 把初步假設當成已確認需求。

允許：讀取相關檔案、檢查狀態、查證使用者已提出的疑問、整理方案、在對話中產出規格卡或計劃草稿。使用者明確要求保存時才寫入規格卡或計劃檔。

例外：使用者明確同意的拋棄式試作（spike，用來試手感或確認做不做得到）可以先做，不寫測試、不走計劃。試作一律標成拋棄式，放在暫存位置（可以點的試用版放草稿區，見 `references/quick-interview.md`〈可以點的試用版〉）；做完把學到的帶回規劃。要保留或接著擴充試作成果，算新需求，重新回到本閘門。

整個改動能完整貼在一則訊息裡時，確認的對象是貼出來的改動本身（見 Quick〈Q2.5 短路徑〉）；使用者同意之前一樣不動手。

「聽起來不錯」「範圍可以」只代表同意你給他看過的那部分；還沒寫出來的計劃不算已核准，不能拿來當開工的依據。

## 共用溝通原則

- 全程使用繁體中文。規格卡、計劃與提問裡自己寫的句子，中文和英文字、數字之間留一個半形空白（「名額 20 人」「用 Google 表單」），全形標點旁邊不留；使用者的原話放引號照抄，程式碼、檔名、路徑與網址不動。規格卡沒留的地方 `check_rdq_spec.py` 會擋（`ERROR`、結束代碼 1）：加 `--fix-spacing` 直接補進檔案；正式名稱這類確定要照原樣留的，用 `--allow-spacing 片段 理由` 放行（片段照 ERROR 訊息列出的那一處寫，只寫「AI」這種太短的不放行；理由至少 4 個字、不收 `TODO`、`同上` 這類佔位詞；放行幾處會印出來）。網址、連結目標、`[[雙鏈]]`、`#標籤` 與路徑連同裡面的中文不算也不補；用 `-` 從標準輸入加 `--fix-spacing` 時，補好的全文印到標準輸出，其餘檢查照常做、結果印到標準錯誤。
- 不重問對話、附件、專案規則、`HANDOFF.md` 或現有檔案已經回答的事項。
- Quick 模式一次只問一個主要問題。
- RDQ 模式可在同一輪列出多個選項題與建議，題數與輪數照 `rdq-method.md` 的互動預算。
- 使用者連續說「你決定」「都可以」時停止追問，採合理預設並明列為假設；他明說「剩下的交給你」時說一次就算。四類決定不代決，照樣各自單獨問：成品或這次工作要花錢、會對外公開、會用到個資、會刪掉東西（你選的是不花錢、不公開、不收、不刪那一邊時可以代決）。
- 需求過大時先提出核心版本，把延伸內容列入「本次不納入」。

## Quick 模式

Quick 適合一般、可逆、單一產出的規劃。目標是用最少互動形成一份可執行計劃。

### Q1. 確認主題與任務類型

若主題已明確，先用一句話回顯；否則只問：「你想規劃什麼？用一句話描述就好。」

任務類型四選一：新東西（新功能、專案、工具）、解決問題（bug、錯誤、流程卡住）、改善現有東西（優化、重構、變好用）、還不確定（需要先找方向）。

歸成「解決問題」時多問一句：知道原因了嗎？還不知道就停在這裡，交給 `diagnosing-bugs` 先找根因，不進後面的訪談；找到根因、修法需要規劃時再回來。

### Q2. 輕量讀取上下文

依任務範圍按需讀取，不大範圍掃描：專案 `AGENTS.md`、`HANDOFF.md`、README 與使用者指定檔案；Git 狀態與最近幾筆 commit；根目錄主要檔案與相關功能；附件、連接資料、ChatGPT Project 或目前 Agent 可用的專案內容。

有既有專案或使用者指了檔案時，讀到你能說出「相關部分現在怎麼運作、這次會動到哪裡」為止再開口；讀到的東西已經回答的，不再問。

要做的是新的工具、網站或自動化流程時，回顯假設（Q3）之前先查別人是不是已經做好了：見 `references/quick-interview.md`〈先看有沒有現成的〉。小修、改既有作品、使用者已指定工具時不查。

### Q2.5 短路徑：改動貼得完就不寫計劃

讀完上下文後，如果這次只是小修或微調，而且實際要新增、修改的那幾行可以完整放進一則訊息：把改動直接貼出來，說明為什麼這樣改，請使用者回一句可以。貼出來的改動就是設計，他的同意就是確認；不問 Quick／RDQ、不走 Q3–Q7、不寫計劃、不做 Q6.5。同意後才動手；要加測試就和改動一起貼出，純文字或樣式的改動只做改前改後核對。

貼不完整，或貼的時候發現會牽動別處：告訴使用者這次要走完整流程。還沒選過模式的先出開場的模式選擇題；選 Quick 就用一句話補上 Q1 的回顯，從 Q3 接著走（Q2 不重讀）。

### Q3. 回顯假設

列出 3–6 個假設，涵蓋目標、範圍、使用者、產出、限制、本次不做的事，以及怎樣算做好（使用者看得到的結果，一句話）。下面幾條另外要求列出的（做法的選擇、工具類的五件事、後端與模型）不算在這 6 條裡，各一行、分組排在後面。只問：「這些理解有哪裡需要修正？」

- 分清楚來源：使用者說過的照他的話寫；你自己補的標成「我的提議」並附一句理由；從檔案或網路查來的標「查到的」（網路上的附連結；專案檔案裡讀到的要不要寫檔名照下一條）。
- 涉及「怎麼做出來」的選擇（平台、程式語言、函式庫、媒材、工具）時，一定要列進假設；這裡的平台指成品是什麼形態、在哪裡用（網頁、手機 App、試算表、本機腳本），不是選哪一家主機。使用者主動談做法或取捨，就把選項與你的推薦攤開；只談成果的，代表把做法交給你，由你決定並各用一行說出來。已有作品時沿用它現在用的東西。
- 讀到的發現寫成「這對你要的東西代表什麼」，先講最要緊的幾項，照使用者的叫法稱呼；他自己用了檔名、函式這類字眼才附出處。照他說的做達不到目的，就是你該問的問題；只是有個極限或還能多做，用一行備註帶過，不替他加大範圍。細則見 `references/quick-interview.md`〈發現怎麼寫〉。
- 回顯內容描述的是使用者會看到的東西（畫面、頁面、表格、版面、流程）時，旁邊附幾行文字草圖，讓他看得到再修正。外觀要由使用者決定、文字草圖不夠時，可以問他要不要開〈視覺輔助〉；這個詢問單獨一則訊息，回顯留到下一則。
- 要做的是工具、網站或 App 時，假設裡另外要有五件事各一行（誰用、在哪用、資料留不留、要不要登入、有沒有不能公開的東西），並寫明需不需要後端、每個會呼叫模型的功能為什麼需要模型：見 `references/quick-interview.md`〈做工具或網站時先定的五件事〉。
- 要定的是標題、文案口氣、配色、版面這類他說不出要求、看到才知道的東西時，不用問答逼近，先出三四個差異大的小樣：見 `references/quick-interview.md`〈先出小樣再選〉。
- 使用者說一半以上的假設都不對，代表主題本身就抓偏了：不逐條修補、也不進 Q4，回到 Q1 重新用一句話確認他要規劃的是什麼。

### Q4. 關鍵釐清

最多問 5 個會改變方案或造成返工的問題；已知事項不重問。若使用者想直接看方案，採合理預設並標示。

- 使用者沒說「為什麼要做」時：看得出用途就用「我的理解是……」說出判讀讓他糾正；看不出來才問，開放式、不附選項。
- 只有他知道的事（誰說了算、給誰用）點名問最吃重的一兩件，並說答案會怎麼改變成品。
- 能列出選項的決定不要只問「要哪一個？」：寫出每個選項、各自代價與你會選哪個。這三條的細則見 `references/quick-interview.md`〈動機與選項怎麼問〉。
- 只問答案會改變成品、而且對話與專案都沒回答的事。寫成文件、檔案放哪、要不要再查、怎麼呈現這類流程決定由你自己做，做了就說。
- 理解完一個部分（例如它給誰用、某個功能怎麼運作）就先簡短回放那一部分，再問下一部分；回放時同樣分清楚「他說的」與「我的提議」，結尾問哪裡不對或漏了。

### Q5. 方案比較

通常提出 2–3 個方案；簡單任務可只提出一個建議做法。每個方案至少寫做法、優點與限制、工作量與風險、適合情境，最後給推薦方案與理由。

方案比較單獨成一則訊息：先想出幾個真的不同的做法，刪掉違背使用者動機或被既有作品排除的，剩下的寫到看得出樣子。結尾請使用者選一個，選定後才寫 Q6 計劃。選定後他又改了先前確認過的事：寫計劃前用一兩行回顯改了什麼、連帶會變的地方，接著就寫計劃，不另外等確認、不重跑 Q3–Q5；改到方向都變了才回 Q3。使用者已把做法交給你時：方案只差在技術，直接說會用你推薦的那個；差在他看得到的樣子、之後每次要做的事或花費，仍請他選。真的只有一種合理做法時，就說只有一種，並說明其他做法為什麼不適合。

方案差在操作順序或畫面結構、要親手點過才分得出來時，可以提議做一個拋棄式的試用版：見 `references/quick-interview.md`〈可以點的試用版〉。

確定方案後用白話說這件事有多大（使用者可以推翻）。規劃途中發現範圍變大，停下來說明，並建議改用 RDQ；如果其實是幾個彼此獨立的專案，說出來、和使用者排好順序，一次只規劃一個。

### Q6. 產出 Quick 計劃

計劃至少包含：

```markdown
# [計劃名稱]

## 一句話版
## 全局限制
## 背景和動機
## 已確認的決策
## 我替你決定的（可推翻）
## 考慮過的方案與選擇
## 開工前要備齊的
## 具體步驟
## 預計成果
## 本次不包含
## 風險與處理
## 驗收方式
## 停止條件
## 交接紀錄（給執行的 Agent）
```

每一欄怎麼寫見 `references/quick-plan.md`〈各欄寫法〉，寫計劃前讀；同檔文末有一份填好的樣張，看寫到多細。不能省的幾條：

- 每一步都有輸入→產出與完成檢查；「開工前要備齊的」沒有也寫「無」；「停止條件」寫明做到哪裡收手。
- 本文不貼程式碼；檔案路徑只出現在最後的「交接紀錄」。
- 使用者明確說過或同意的才進「已確認的決策」；你替他選的一律放「我替你決定的（可推翻）」。

### Q6.5 接手者檢查（較大的計劃）

跨天、多產出或 RDQ Full 後的計劃，交給使用者前先做一次接手者檢查；三項都不符合就跳過，交計劃時用一行說明為什麼跳過。要做時先告訴使用者「交出前會先請一位審閱者讀一遍，可能回來問一次問題」。

做法：開一個沒有本次對話脈絡的新子代理（沒有子代理工具就自己用「沒看過這段對話的接手者」角度讀），只給計劃本文與 `references/builder-check.md` 的提示，請它列出動手前非問不可的問題。回來的問題分三堆處理（已回答的補進計劃、執行者能自己決定的你決定並標明、只有使用者能答的一次問完），更新計劃後再交出。這是檢查唯一的一輪提問，不反覆追問。提示全文與分堆判準見 `references/builder-check.md`，做之前讀。

### Q7. 確認

計劃完成後只提供：

1. 現在依計劃執行。
2. 先修改計劃。
3. 先保存，之後再做。

只有使用者選擇或明確表示執行時，才離開規劃開始實作。選 2：問清楚要改哪裡，改完只回顯改過的地方、重對檢查，再出這三個選項。選 3：照〈輸出與保存位置〉存檔後停下。Codex 規劃模式的核准按鈕與執行端重讀規則見 `references/agent-adapters.md`。

### Q7 之後：確認後怎麼接

使用者確認執行後，照 `references/quick-plan.md`〈確認後怎麼接〉選下一站（看長相才能拍板、實作新功能、根因未明、其餘四類），選了就用一行告訴他。執行途中自己補的決定與偏離計劃的地方要留紀錄、計劃有存檔時每步標記，照同檔〈執行途中的紀錄〉。只用目前環境已有的技能，缺的不在規劃流程裡自行安裝。

實作或修復告一段落時，回到計劃的「驗收方式」與「停止條件」逐條核對並回報每一條的結果；全部通過就收手，途中想到的改善只記進「後續想法」。

## 視覺輔助（選用）

`scripts/visual_companion.py` 在本機 `127.0.0.1` 開一頁瀏覽器畫面：Agent 推方案並排或版面草圖，使用者點「選這個」並留言，結果存成 JSON 給 Agent 讀。只用 Python 標準函式庫、不連外網。

- 用在 Q3 回顯畫面類內容、Q5 比較看得到的方案；一題一題判斷「用看的會不會比讀文字更快懂」。範圍、動機、技術選型、優缺點表這類答案是文字的問題不用。
- 第一次遇到適合的題目時才問要不要開（單獨一則訊息），不在開場問；他說不用就留在文字，除非他自己再提，之後不再問。
- 對話裡打的字永遠是主要回饋，頁面的選擇是補充；推畫面不等於使用者核准，閘門照舊。
- 開之前讀 `references/visual-companion.md`（指令、三個 Agent 的開法、安全設計），結束時一定 `stop`；沒有瀏覽器、起不來或使用者不想開就退回文字草圖，流程不變。

## RDQ 模式

RDQ 是需求探索層，適合中大型、高成本或不可逆任務。選定 RDQ 後必須直接讀取：

- `references/rdq-method.md`
- `references/rdq-question-bank.md` 的對應領域段落；任務要整理使用者自己的資料，或要對一批資料逐筆判斷時，照該檔〈加掛段判定〉再讀加掛段
- `references/rdq-spec-template.md`

只有公開介紹、研究或示範 RDQ 方法時，才讀 `references/rdq-method-positioning.md`。

RDQ 流程：

1. 靜默選擇內部 `RDQ Lite` 或 `RDQ Full`；不要再詢問使用者。
2. 用四象限擷取已知、解答疑問、訪談隱藏需求、提出未知風險與選項。
3. 產出一頁 `draft` 需求規格卡，用 `scripts/check_rdq_spec.py` 檢查格式後貼出，等待確認。
4. 規格卡確認後改為 `confirmed`。
5. 把 confirmed 規格卡當成 Quick 的已確認輸入：跳過 Q1–Q4，從 Q5 接。只有一種合理做法就直接寫 Q6 計劃；做法真的不同、會改變成本或成果時才照 Q5 單獨比較並等他選（這一次不算在 RDQ 的打擾次數裡）。
6. RDQ Full 的執行計劃在交出前做 Q6.5 接手者檢查。
7. 等使用者確認執行計劃後才實作或交棒。

需求確認與執行計劃確認是兩個不同閘門；前者確認「做什麼」，後者確認「怎麼做」。

## 機構工程領域

原始來源的 `lesson` 教材領域已換成 `mechanical`。任務涉及機構設計、材料製程、公差與裝配、EVT～MP 的測試與失效分析、圖面與 BOM 時讀題庫的 `mechanical` 段（判斷清單見 `references/rdq-question-bank.md`〈什麼任務算 mechanical〉）。跨領域任務以主要交付物選一個主領域，再從其他段落補最多一個真正會導致返工的問題。

## 輸出與保存位置

所有內容預設先完整顯示在對話中，使用者要求保存時才寫檔。專案已有規劃目錄或使用者指定位置就沿用；否則：

- Quick 計劃與 RDQ 後續計劃：`100_Todo/projects/brainstorm/YYYY-MM-DD-[主題].md`
- RDQ 規格卡：`100_Todo/projects/brainstorm/rdq/RDQ-spec-[主題]-YYYYMMDD.md`

不要在專案根目錄建立 `plans/` 或 `rdq/`。

## Agent execution notes

- Shared steps: 三個 Agent 共用同一套開場判斷、硬性閘門、RDQ 四象限、題庫、規格卡、計劃格式與驗收標準。
- Codex adapter、Claude adapter、AntiGravity adapter（怎麼判斷執行環境、提問介面、規劃模式與核准按鈕、Q6.5 子代理、視覺輔助的開法）：見 `references/agent-adapters.md`，要用到這幾樣而不確定該環境怎麼做時讀。
- Fallback: 任一 Agent 缺少結構化 UI 或本機檔案權限時，仍在同一則訊息提供簡潔編號選項，並把規格卡與計劃完整貼在對話中。
- Verification: 同一個任務在三個 Agent 走同一條開場；RDQ 輸出相同欄位的規格卡；確認前不得修改狀態；收到執行訊息後先照交接紀錄重讀原檔；已確認內容不得被下游重問。

## 自我檢查

交付規格卡或計劃前確認：

- 開場走對了路：提案開場與 Q2.5 短路徑沒有多問 Quick／RDQ；其餘情況已問過，或使用者已明確指定模式。
- 沒有把 `RDQ Lite／Full` 當成第二次模式選擇題。
- 沒有重問已知事項。
- RDQ 規格卡可在一個螢幕掃完。
- 計劃逐欄對過 `references/quick-plan.md`〈交出前逐欄檢查〉。
- 做工具、網站或 App 的任務，Q3 的假設有那五件事；每個會呼叫模型的功能有一句為什麼。
- 做新工具、網站或流程的任務，開口前查過現成的；沒查的有說原因（不能連網、已指定工具）。
- 使用者沒說過動機時：看得出用途的，有用「我的理解是」說出來讓他糾正；看不出來的，有先開放式問過。
- 沒有因為「他可能還需要更多」就加大範圍；多出來的只寫一行備註。
- 走 Q2.5 短路徑時，貼出的是完整改動，使用者同意後才動手。
- 方案比較是單獨一則訊息，使用者選定（或把做法交給你、或對開場提案回了「照這樣」）之後才寫計劃。
- 較大的計劃已做 Q6.5 接手者檢查，或說明為什麼跳過。
- 機構工程任務使用 `mechanical`，沒有套用原始 `lesson` 教材題庫。
- RDQ 規格卡貼出前跑過 `python3 "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py" -`（從標準輸入餵卡片全文），結果是 `RESULT ok`；交棒或產出計劃前對 confirmed 的卡片加 `--expect-status confirmed`（沒存檔就一樣從標準輸入餵）。
- 使用者確認前沒有寫檔或執行會改變狀態的動作（視覺輔助的工作階段資料夾是規劃用暫存，不算；使用者同意後做的試用版那一個檔也不算）。
- 開過視覺輔助的話，結束時已 `stop` 並確認回報 `server-stopped`、`port_released: true`（`not-found` 或 `stop-failed` 都不算停好）。

## 來源

來源整合與授權說明見 `references/source-adaptation.md`。
AGENT_LAZYPACK_BRAINSTORM_SKILL_MD_0E95F5A366

# brainstorm/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/agents/openai.yaml" <<'AGENT_LAZYPACK_BRAINSTORM_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Brainstorm — Quick / RDQ"
  short_description: "先確認需求與執行計劃（Quick 或 RDQ），同意後才實作"
  default_prompt: "Use $brainstorm to plan with me in Quick or RDQ mode, then produce a confirmed requirement and plan before implementation."

policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_BRAINSTORM_AGENTS_OPENAI_YAML_DEB9755D27

# brainstorm/references/agent-adapters.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/agent-adapters.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/agent-adapters.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_AGENT_ADAPTERS_MD_D28064CDC9'
# 三個 Agent 的 adapter

共用流程在 `SKILL.md`；這裡只寫 Codex、Claude、AntiGravity 各自不同的地方。要用到提問介面、規劃模式的核准、Q6.5 子代理或視覺輔助，而不確定目前環境怎麼做時讀。

## 共用

- 判斷執行環境: 目前是哪個 Agent、是否在規劃模式，照 `../../cross-device-sync/references/agent-execution-compatibility.md`〈Script Branching〉開頭那一句（看系統訊息與實際可用的工具，不看專案裡有哪些規則檔或技能資料夾）。
- Shared steps: 三個 Agent 共用相同的開場判斷（提案開場、小修短路徑或 Quick／RDQ 選擇題）、硬性閘門、RDQ 四象限、機構工程題庫、規格卡、計劃格式與驗收標準。
- 重讀規則：核准後換了新對話、清過上下文或換了 Agent，動手前先照交接紀錄重讀原檔；同一段對話接著做、檔案剛讀過就不必重讀。
- 交接紀錄的格式與執行端規則見 `../../cross-device-sync/references/agent-execution-compatibility.md`〈Plan-Mode Handoff〉。

## 各 Agent

- Codex adapter: 有結構化提問 UI 時可用；沒有時使用純文字編號選項。訪談與計劃在規劃模式進行、不寫檔（可以點的試用版也不在規劃模式裡做，改法見 `quick-interview.md`〈可以點的試用版〉最後一條）。Codex 不在規劃模式時，提醒使用者一次怎麼切到規劃模式（用 Codex 的模式切換；確切操作以當下介面為準），不重複催；使用者不切也可以繼續訪談，但在使用者確認計劃之前不寫任何檔。確認閘門依 Q7 交給「是，執行此計劃」按鈕：規劃模式裡計劃就是最終方案，請使用者直接按，不用另外切換模式；只有沒出現按鈕時才請他手動切回一般模式。執行端先讀交接紀錄。`agents/openai.yaml` 只提供 Codex／ChatGPT UI metadata，不改變共用流程。
- Claude adapter: 可使用原生結構化單選／多選提問能力；不可把該工具名稱寫成共用流程的必要依賴。使用 Claude Code 規劃模式且使用者選了會清除上下文的核准選項時，同樣先照交接紀錄重讀原檔。專案狀態以 `AGENTS.md` 與薄 `CLAUDE.md` adapter 為準。
- AntiGravity adapter: 使用可用的原生選項介面；沒有時使用相同的純文字編號格式。專案狀態以 `AGENTS.md` 與 `GEMINI.md` 入口為準。

## Q6.5 與視覺輔助

- Q6.5 接手者檢查: Claude 用 Agent／Task 工具開新子代理；Codex 與 AntiGravity 有原生子代理或可用 `claude -p`／`codex exec`／`agy -p` 非互動互調時用之，只帶計劃本文與檢查提示；都不可用時照 `builder-check.md`〈步驟〉第 4 步自己讀。三者的分堆方式與一輪提問上限相同。
- 視覺輔助: 三個 Agent 共用 `scripts/visual_companion.py`；Claude 直接 `start`（自己丟到背景），Codex 與 AntiGravity 遇到背景行程被回收時改用 `start --foreground` 搭配可長駐的終端機或背景執行機制；都不行就退回文字草圖。細節見 `references/visual-companion.md`〈三個 Agent 怎麼開〉。

## Fallback 與驗證

- Fallback: 任一 Agent 缺少結構化 UI 或本機檔案權限時，仍在同一則訊息提供簡潔編號選項，並把規格卡與計劃完整貼在對話中。
- Verification: 同一個任務在三個 Agent 走同一條開場（提案開場與 Q2.5 短路徑不問 Quick／RDQ，其餘先取得 Quick／RDQ 選擇）；RDQ 輸出相同欄位的規格卡；確認前不得修改狀態；已確認內容不得被下游重問。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_AGENT_ADAPTERS_MD_D28064CDC9

# brainstorm/references/builder-check.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/builder-check.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/builder-check.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_BUILDER_CHECK_MD_7C4726113C'
# Q6.5 接手者檢查：提示與分堆

`SKILL.md`〈Q6.5〉說明什麼時候做（跨天、多產出或 RDQ Full 後的計劃；小改動跳過）。做之前先告訴使用者「交出前會先請一位審閱者讀一遍，可能回來問一次問題」。

## 步驟

1. 開一個沒有本次對話脈絡的新子代理，給它計劃本文（或檔案路徑）與下面這段提示（`[領域]` 填實際領域，例如軟體工程師、活動企劃、機構工程師）：

   ```text
   你是一位能幹的[領域]。有人交給你一份計劃，要你照著準備動手，而你沒辦法聯絡寫計劃的人。
   請讀完計劃，只列出你動手前還必須問清楚的問題：也就是你得用猜的、而且猜錯會影響結果的地方。
   每題寫出問題本身，以及答案會怎麼改變做法，依重要性排序。
   計劃已明說交給執行者決定的、你自己就能合理決定的、只是措辭問題的，都不要列。
   沒有重要問題就回答「沒有重要問題」。
   ```

2. 把回來的問題分三堆：對話或專案已經回答的，把答案補進計劃；合理的執行者可以自己決定、不影響成品的，你決定並標進「我替你決定的（可推翻）」；只有使用者能回答、而且會改變成品的，整理成一則訊息、最重要的放前面，一次問完。
3. 依回答更新計劃後再交出，並附上你做了哪些決定的短清單，方便使用者邊讀邊檢查。這是檢查唯一的一輪提問，不反覆追問。
4. 環境沒有子代理工具時，自己用「沒看過這段對話的接手者」角度讀一遍，照同樣三堆處理。

## 三個 Agent 怎麼開子代理

- Q6.5 接手者檢查: Claude 用 Agent／Task 工具開新子代理；Codex 與 AntiGravity 有原生子代理或可用 `claude -p`／`codex exec`／`agy -p` 非互動互調時用之，只帶計劃本文與檢查提示；都不可用時照上面〈步驟〉第 4 步自己讀。三者的分堆方式與一輪提問上限相同。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_BUILDER_CHECK_MD_7C4726113C

# brainstorm/references/quick-interview.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/quick-interview.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/quick-interview.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_QUICK_INTERVIEW_MD_9993F64545'
# Quick 訪談細則：查現成的、發現怎麼寫、動機與選項怎麼問、小樣、試用版、工具類必定的事

`SKILL.md`〈Q3〉〈Q4〉各留了一行摘要；這裡是完整寫法。第一次跑 Quick、或回顯與提問寫得不順時讀；要定的是標題、文案、版面這類看了才知道的東西時讀〈先出小樣再選〉；要做的是工具、網站或 App 時讀〈先看有沒有現成的〉與〈做工具或網站時先定的五件事〉；方案要親手點過才選得出來時讀〈可以點的試用版〉。

## 先看有沒有現成的（Q2）

要做的是新的工具、網站或自動化流程時，回顯假設之前先花幾分鐘查：這件事是不是已經有人做好了。

- 找兩到三個最接近的現成產品或開源專案。每一個都真的開過它的頁面才列，各寫一行：連結、照現在的樣子拿來用行不行、有沒有哪個設計可以學。
- 其中一個已經夠用時直說，把「就用它」和「照樣自己做」並排讓使用者挑。他挑就用它：這次規劃到此為止，改成帶他裝好、設定好（安裝與設定照樣等他同意才動手）。
- 查的時候關鍵字只描述功能。使用者的名字、客戶名、公司內部的事、檔案裡的內容都不送進搜尋。
- 沒有連網工具，或查不到像樣的：照實講，不靠記憶列產品名，也不編網址；流程照常往下，他想自己先查過再決定就等他。這一條管的是「有沒有現成的可以直接用」，Q3 要列的建置平台與語言照常由你提。
- 查到的東西進 Q3 時標「查到的」並附連結。查到不等於採用：要引進新工具或新服務，照 `tool-integration-workflow` 另外評估。

不查的情況：小修或改既有作品、使用者已經指定用什麼、要做的不是工具（文件、活動、學習計劃）。

## 發現怎麼寫（Q3）

- 讀到的發現要寫成「這對你要的東西代表什麼」，先講最要緊的幾項，其餘說一聲還有、他要看再給。每個部分照使用者訊息裡的叫法稱呼：他自己用了檔名、函式、指令或單號，才在發現後面用括號註明出自哪個檔、哪個函式或設定；他沒用這類字眼，就照他看得到的樣子叫（登入頁、書單），不出現檔名與程式名稱。
- 讀到會影響需求的事（限制、衝突、更省事的路）要直說，並分兩種：照他說的做達不到他要的目的，這就是你該問的問題；只是他要的東西有個極限，或還能多做一點，用一行備註帶過，範圍照他說的，不替他加大。

## 動機與選項怎麼問（Q4）

- 使用者沒說「為什麼要做」時：需求和專案內容已經看得出用途，就用「我的理解是……」一句話說出你的判讀讓他糾正，不另外問（這句判讀算「我的提議」：他說對或改過，就當成他說的，寫進計劃的「背景和動機」；他沒有回應，一樣寫進那一欄，句尾標「我的判讀，未確認」）；兩邊都看不出來才問，問你看不到的那一塊，開放式、用他的用語、不附選項（選項會把答案帶偏）。
- 還沒定的是只有他知道的事（誰說了算、給誰用）時，點名問設計最吃重的那一兩件，並說出答案會怎麼改變你要做的東西。
- 要開放式問動機時，請他講最近一次實際碰到的經過（那天在做什麼、卡在哪、後來怎麼收場），比直接問「為什麼想做」容易問到能用的答案。
- 知道動機之後，遇到能列出選項的決定，不要只問「要哪一個？」：把每個選項具體寫出來、各自的代價，以及你會選哪個。
- 附了推薦的選擇題，寫成他只回一個「好」就算採用推薦（例如結尾寫「我會選二；可以的話回『好』」），不讓他還得把選項重打一次。
- 他說剩下的都交給你時：停止提問，把你替他定的每一項列成清單給他看，之後放進計劃的「我替你決定的（可推翻）」。`SKILL.md`〈共用溝通原則〉列的四類（花錢、對外公開、個資、刪除）不在內：先把其中還沒定的各自單獨問完（題數不夠時這幾題優先），再列代決清單。

## 回顯或方案是看得到的東西時（Q3、Q5）

要不要用瀏覽器並排給使用者看、什麼時候問，照 `SKILL.md`〈視覺輔助（選用）〉；開之前讀 `visual-companion.md`〈什麼時候開〉。這裡不另外寫一份判準。

## 先出小樣再選

有些決定使用者說不出要求，但一看就知道對不對：標題、一段文案的口氣、配色、版面、圖的畫風、角色長相。這類主觀品味的決定不用問答去逼近，改成先做三到四個小樣讓他挑。產出型技能（網頁、圖卡、生圖提示、圖片）遇到這種決定也照這一節，各技能只留一行指標。

- **什麼時候用**：他給的形容詞沒辦法驗收（「有質感」「活潑一點」），或你問了一題他回「看到才知道」。有明確規格、有既有品牌設定或個人風格檔可循的，不用。他已經說過剩下的都交給你時也不出小樣：你選一版，用一句可以驗收的話寫進代決清單；他看了成品不滿意，再照這一節出小樣。
- **小樣要小**：一個標題、一段開頭、一個區塊、一張縮圖大小的草稿就好，不做完整成品。做一個要花錢或花很久的（生圖、算圖），先用文字描述或低成本的草稿，他點了方向再做真的。
- **彼此差異要大**：每個小樣走不同方向（正式與口語、極簡與熱鬧、冷色與暖色），不是同一個版本改幾個字。每個各寫一行「這一版押的是什麼」。
- **怎麼給**：文字類直接貼在對話、編號；看得到的照 `SKILL.md`〈視覺輔助（選用）〉並排，或確認後交給 `report-page`。請他選一個，或說「二的口氣配三的版面」；都不要時問他最不喜歡哪一個、為什麼，再出一輪，最多兩輪。
- **選完之後**：他選的寫進「已確認的決策」，並把看得出來的理由記成一句可以驗收的話（例如「標題不超過十二個字、不用問句」），之後照這句做，不再回去猜形容詞。

## 可以點的試用版（Q5）

方案之間差的是操作順序或畫面結構（先做哪一步、一頁放完還是分幾步走），文字草圖與並排畫面看不出手感時用（不必先開過視覺輔助）。差在價格、風險、功能多寡的不用這個，那種照 `quick-plan.md`〈確認後怎麼接〉交給 `report-page` 並排。

先問一句要不要做，他同意才做。這屬於 `SKILL.md`〈共用硬性閘門〉的拋棄式試作例外，所以：

- 只新增一個獨立的 HTML 檔；不動任何既有檔、不裝東西、不碰正式的服務與資料。
- 放在專案的 `100_Todo/drafts/brainstorm-demo/`（草稿區；沒有專案就放使用者指定的位置），檔名用 `<主題>-demo.html`。
- 同一個檔裡放兩到三版，頁首有切換鈕；雙擊就能開，沒有網路也能用。
- 每版的流程骨架要不一樣；只換顏色、字體或文案的不算一版。
- 每版只走通一條主線，從進來到完成。管理端、其他角色的畫面、錯誤與例外狀況都不做。
- 資料全部虛構，夠走完主線就好，頁面上明寫這是試用、資料是假的。
- 交出去之前每版從頭走到尾一次：有瀏覽器工具就真的點；沒有就照程式逐步對過，並在交付時說明沒有實際點過。
- 交付時每版一行「比較適合哪種人」，並標出你推薦哪版；他可以挑一版，也可以要甲版的某一段接乙版的另一段。

之後：

- 他挑好了只代表方向定了，不算核准計劃。把挑了什麼、為什麼寫進 Q6 計劃的「考慮過的方案與選擇」，Q7 照常。
- 正式版從頭做，不拿試用版的檔改一改就上線；試用版留在草稿區當紀錄。
- 規劃模式不能寫檔時（例如 Codex 的規劃模式）：先用幾行文字畫出各版的畫面順序給他看。他還是想親手點，就先交一份很短的計劃，內容只有「做出這幾個試用版、做完停下來等他選」與試用版怎樣算做好；他選定後再回來寫正式版的計劃。

## 做工具或網站時先定的五件事

任務是做一個工具、網站或 App 時，Q3 回顯的假設裡這五件事各要有一行。對話或專案已經回答的照寫、不重問；不知道的由你提一個預設並標「我的提議」，使用者看了再改。這樣不用讀 RDQ 題庫，Quick 也不會漏掉。

1. **誰用**：只有自己、給認識的幾個人，還是公開給任何人。
2. **在哪用**：電腦、手機，或兩邊都要；最差的那台裝置與網路是什麼。
3. **資料留不留**：關掉再開之後，哪些東西要還在；只在這台裝置上，還是換裝置也要看得到。
4. **要不要登入**：不用、一組共用的通行碼，還是每個人自己的帳號。
5. **有沒有不能公開的東西**：金鑰、別人的資料、沒公開的內容。

- **需不需要後端**：碰到以下任一種，就在假設裡寫明「這需要一段在伺服器上跑的程式」，並說它讓成本與維護多了什麼：有金鑰或機密不能交到使用者的瀏覽器裡；資料要跨裝置或多人共用；不同人看得到的東西不同；沒有人開著頁面時也要執行；要處理大檔或跑很久的工作。五種都沒有，就提議做成不需要伺服器的版本。確定需要時，假設裡只寫到「需要伺服器」這一行為止；放在哪一家主機照 `tool-integration-workflow/references/integration-route-checklist.md`〈Choosing a host by runtime shape〉，在計劃的步驟裡處理，不在訪談時比較。使用者自己點名了主機，就照他說的寫進假設。
- **每個會呼叫模型的功能寫一句為什麼**：方案裡凡是要呼叫 AI 模型的功能，各寫一句「這裡固定規則做不到的是什麼」（例如輸入是自由文字、要判斷語意、要生成內容）。寫不出來，那個功能就改成一般程式：比較快、每次結果一樣、不花錢。寫得出來的，順便寫誰負擔費用與金鑰放哪。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_QUICK_INTERVIEW_MD_9993F64545

# brainstorm/references/quick-plan.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/quick-plan.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/quick-plan.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_QUICK_PLAN_MD_6896D6E513'
# Quick 計劃：各欄寫法、交出前檢查、確認後分流與執行途中的紀錄

`SKILL.md`〈Q6〉列了計劃的欄位與不能省的幾條；這裡是完整寫法。寫 Q6 計劃前讀〈各欄寫法〉（第一次寫、或不確定寫多細時先看文末〈填好的樣張〉），交出前對〈交出前逐欄檢查〉，使用者確認執行後看〈確認後怎麼接〉，開始照計劃做之後看〈執行途中的紀錄〉。

## 各欄寫法

- 「全局限制」緊接在一句話版後面，把每一步都要遵守的條件（不能動的範圍、預算、期限、不可逆動作的界線）集中寫一次；後面的步驟不再逐條重複。成品會公開、會交給別人用，或會碰到帳號、金鑰與個資時，這一欄另外要有兩行：哪些資料不能出現在成品或公開的地方（沒有就寫「沒有」），以及成品怎麼交到使用者手上（只留在這台電腦、給一個公開網址、上架到某個平台）。這兩行寫不出來就回 Q4 問，不留空。
- 「開工前要備齊的」列出動手前就得到位的東西：素材、帳號或權限、要用到的檔案、還等使用者決定的事。每一項標明已經有了還是還缺；缺的寫誰去補。沒有就寫「無」，不要省略這一欄。
- 「具體步驟」每一步都寫三件事：吃進什麼、交出什麼（輸入→產出），以及怎麼算這一步做完（要做的檢查與預期看到的結果）。完成條件寫不出來的步驟就是還沒想清楚，回頭補，不留「之後再補」。
- 「驗收方式」寫使用者自己做得到、看得到結果的檢查。成品是會被操作的東西（工具、網頁、表單、腳本）時至少三條：照正常流程從頭走一次；故意給一個錯的或空的輸入，看它怎麼反應；有儲存的話，關掉重開（或重新整理）後該留的還在。成品要給別人用時再加一條：請一位沒參與製作的人只看說明走一次，卡在哪裡就記哪裡。找誰由使用者決定；找不到人時改用不帶這段對話的子代理照說明走，並在回報寫明這不是真人試用。哪一條沒做，回報照實寫沒做。
- 「停止條件」寫明做到哪裡就收手、交回給使用者看；執行途中冒出的改善點子只記在這一欄下方的「後續想法」，本次不做。
- 計劃本文用白話描述要解決的問題與做完後看得到的結果，不貼程式碼片段，也不在步驟裡用檔案路徑寫死做法；檔案路徑只出現在最後的「交接紀錄」，當作接手者重讀的索引。

「交接紀錄」放在計劃最後，照 Plan-Mode Handoff 的四欄寫：第一步（先重讀下面兩項再動手）、本 skill 的 `SKILL.md` 路徑（用執行端實際讀得到的路徑）、規劃時讀過且實作要依據的檔案（附 commit 或修改日），以及已確認的決策全文。決策全文在「已確認的決策」已經寫過時，交接紀錄寫「見〈已確認的決策〉全文」即可，不抄第二份。RDQ 規格卡沒有存檔時，把 confirmed 卡片全文貼在交接紀錄裡並標「只存在對話中」。格式與執行端規則見 `../../cross-device-sync/references/agent-execution-compatibility.md`〈Plan-Mode Handoff〉。核准執行可能會開一個只帶計劃本文的新對話，這段是新對話找回原文的唯一線索。使用者這次指定過溝通深度（小白或工程師模式）時，交接紀錄多寫一行「溝通深度：…」；沒指定就不寫。

- 「已確認的決策」只放使用者明確說過或同意的；你替他做的選擇（包括他把做法交給你時你挑的平台、語言、工具）一律放「我替你決定的（可推翻）」，不可混進已確認。分界：Q3 回顯時標成「我的提議」而他沒有特別回應的、開場提案裡你自己補的而他只回「照這樣」的、RDQ 規格卡「待確認假設」裡你猜的預設值，仍放「我替你決定的」；他親口選的方案、他修正過或明說同意的那幾條才進已確認。
- 「考慮過的方案與選擇」寫 Q5 的 2–3 個做法、各自代價、使用者選了哪個與理由。走開場提案（使用者回「照這樣」、跳過 Q3–Q5）這條路時，這一欄寫提案本身，並註明沒有另外比較其他做法；因為沒經過 Q5，在「一句話版」後面補一句這件事有多大。

## 交出前逐欄檢查

- 計劃最後有交接紀錄，列出的檔案路徑實際存在。
- 計劃開頭有「全局限制」；有「開工前要備齊的」（沒有也寫「無」）；每一步都有「輸入→產出」與完成檢查；有「停止條件」，後續想法只列不做。
- 計劃本文沒有程式碼片段，檔案路徑只出現在交接紀錄。
- 你自己做的選擇都在「我替你決定的（可推翻）」，沒有混進「已確認的決策」；涉及平台、語言或媒材時有明說。
- Quick 步驟通常為 3–8 步（RDQ 規格卡另看是否一個螢幕掃得完）。
- 沒有未標示的 TBD、矛盾或無法驗收的描述。
- 已列出本次不包含與必要風險。
- 成品會公開、給別人用或碰到帳號與個資時，「全局限制」有寫不能公開的資料與交付方式。
- 「驗收方式」每一條都是使用者做得到的動作與看得到的結果；會被操作的成品有正常流程、錯誤輸入、（有儲存時）重開後還在這三條；給別人用的有「沒參與的人走一次」。

## 確認後怎麼接

使用者確認執行後，依計劃的性質選下一站，選了就用一行告訴他：

- 方案之間差在長相（版面、配色、呈現方式），要看到才拍板：先交給 `report-page` 做一頁並排比較，使用者選定後再實作。
- 確認的計劃本身只寫「做試用版」（多半來自不能寫檔的規劃模式）：照 `quick-interview.md`〈可以點的試用版〉做完，給連結與推薦就停下來等他選，不接著做正式版；他選定後回 Q6 寫正式版的計劃，再確認一次才實作。
- 要實作新功能：一次只做一個做完就看得到的行為，讓使用者確認後再做下一個；使用者想先寫測試時交給 `tdd`。專案在 git 裡時，每個行為經使用者確認就留一個存檔點：照 `core-rules.md`〈commit 與 push 的現行處理〉的檢查做一次 commit，只加這個行為的檔。下一個行為改壞了，用 `git revert` 退回，或先確認該路徑沒有要留的修改再用 `git restore --source`；不用會整包丟掉未提交修改的指令。不在 git 裡的專案，動手前照 B 級備份留一份。
- 東西壞了但還不知道原因：不用規劃去猜，交給 `diagnosing-bugs` 先找根因；找到根因而且修法會改到計劃範圍時，再回本 skill 更新計劃。這也適用 Q1 被歸成「解決問題」、但其實根因未明的任務。
- 其餘（文件、活動、不寫程式而是帶使用者自己操作的計劃）：照計劃的步驟一步一步產出，每一步做完對它的完成檢查。
- 只用目前環境已有的技能；缺少的技能不在規劃流程裡自行安裝，需要時先問使用者。
- 實作或修復告一段落時，回到計劃的「驗收方式」與「停止條件」逐條核對並回報每一條的結果。全部通過就收手交回給使用者；途中想到的改善只記進「後續想法」，不順手多做。
- 收手的回報最後加一句：後續想法先不排，請使用者實際用幾天再回來挑。訪談時想不到的需求用過才會出現，所以不主動把後續想法寫成下一版計劃；他回來點了哪幾項，再照新需求走一次規劃。

## 執行途中的紀錄

計劃確認之後、照著做的這一段，兩件事要留下痕跡，接手的人與之後的自己才知道成品為什麼和計劃不一樣。

- **自己補的決定與偏離計劃的地方逐條記**。計劃沒寫到、你當場替使用者選的，以及做法和計劃不同的地方，各記一行：選了什麼、沒選什麼、為什麼。會改變成品樣子、花費或不可逆的偏離不在此列：那種要先停下來問，不是做完再記。完成回報時把這份清單列出來，放在驗收結果後面；一條都沒有就寫「沒有偏離計劃」。
- **計劃有存檔時，檔案跟著工作走**。照〈輸出與保存位置〉存了檔、而且工作會跨對話或換 Agent 時：每做完一步就在檔內那一步標「完成」與日期；要改方向，先改計劃檔（舊的寫法劃掉留著，旁邊寫為什麼改）再動手；上一條的紀錄也寫在檔內最後，節名用「執行紀錄」。計劃只貼在對話、沒有存檔時不另外建檔，進度照專案慣例寫進 `HANDOFF.md`，紀錄留在完成回報。
- 做到一半停下來回報時，照計劃的步驟說哪幾步做完、哪幾步還沒、接下來做哪一步；不把「回報了」當成「做完了」。

## 填好的樣張

只示範「全局限制」與「具體步驟」兩欄寫到多細，內容是虛構的（替社團把紙本報名改成線上表單）。看長相用，不要照抄內容；其餘各欄照〈各欄寫法〉。

**全局限制**

- 不動的範圍：現有的社團名單試算表只讀不改；學校首頁不在這次範圍。
- 期限與花費：下週五招生說明會前可用；只用已經有的帳號，不新增付費服務。
- 不可逆的界線：寄信給家長、把表單公開，都先給你看過再做。
- 不能出現在公開處的資料：學生姓名、家長電話只留在回覆表，公告頁只寫各社團剩餘名額。
- 成品怎麼交到你手上：一個表單連結與一份回覆表，擁有者都是你的帳號。

**具體步驟**

| 步驟 | 輸入 → 產出 | 怎麼算做完 |
| :-- | :-- | :-- |
| 1. 定表單欄位 | 去年的紙本報名單 → 欄位清單（必填與選填分開） | 你看過清單，回覆可以，或指出要增刪哪幾欄 |
| 2. 建表單與回覆表 | 欄位清單 → 可填寫的表單與自動收集的回覆表 | 用假資料「王小明」填一筆，回覆表多一列，每一欄都落在對的位置 |

寫到這個程度的判準：每一條限制都說得出「違反時看得出來」；每一步的完成檢查是做得到的動作加看得到的結果，不是「確認沒問題」。

AGENT_LAZYPACK_BRAINSTORM_REFERENCES_QUICK_PLAN_MD_6896D6E513

# brainstorm/references/rdq-method-positioning.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method-positioning.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method-positioning.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_METHOD_POSITIONING_MD_9D7297F165'
# RDQ Method 的來源與研究定位

## 對外表述

對外介紹 RDQ 時要講清楚：Known／Unknown 的四格分類與需求工程都不是 RDQ 發明的。RDQ 做的是把既有的知識分類、後來學界對 Unknown Knowns 的討論，以及需求工程裡的需求擷取（Requirements Elicitation）串起來，改寫成 AI Agent、AI Skill 與專案前期可以照著跑的需求探索流程，目前仍在實驗。

英文場合可以說：RDQ is an experimental workflow that combines the known–unknown framing with requirements-elicitation practice for AI agent and skill projects; it does not originate either idea.

需要逐字引用原作者的中英文聲明時，引用上游 README〈原創性與來源聲明〉並標出處（`mathruffian-dot/rdq-skill`，MIT）。

## 目前定位

- 實驗性方法。
- 可稱為整合型方法、實務框架或 AI 專案前期需求建構流程。
- 不宜稱為已驗證的學術理論、國際標準或通用 Agent 標準。
- 不得在沒有對照組時宣稱能降低特定百分比的修改次數。
- 規格卡 telemetry 是單臂描述性資料，存在任務難度與自選偏誤。

## 認識論限制

AI 無法真正判定使用者「知不知道自己知道」。RDQ 以「使用者現在當場答得出來嗎？」作為 Unknown Knowns 的操作型近似，必須如實說明。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_METHOD_POSITIONING_MD_9D7297F165

# brainstorm/references/rdq-method.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-method.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_METHOD_MD_3B1247A411'
# RDQ 共用方法

本文件只在使用者選擇 `RDQ` 模式後讀取。RDQ 是 Brainstorm 的深度需求探索層，不是另一個 skill ID。

## 四象限

每個象限使用專屬動詞，不可越界：

| 象限 | 使用者狀態 | 動作 | 不可做 |
|---|---|---|---|
| Ⅰ Known Knowns | 已經明說或環境已知 | 只擷取、回顯 | 不提問 |
| Ⅱ Known Unknowns | 使用者主動提出的疑問 | 先解答、查證 | 不把問題丟回使用者 |
| Ⅲ Unknown Knowns | 使用者知道但沒想到要說 | 只訪談 | 不問當場答不出的事 |
| Ⅳ Unknown Unknowns | 尚未想到的風險、選項與替代方案 | 主動提出並標代價 | 不問開放式問題 |

判別規則：

- 使用者現在當場答得出來 → 象限Ⅲ，用具體選項詢問。
- 使用者需要先取得資訊才能判斷 → 象限Ⅳ，提供選項、影響與代價。

永遠不要問「你還有什麼沒想到的嗎？」

## RDQ 內部互動預算

使用者只選擇頂層 `Quick` 或 `RDQ`。進入 RDQ 後，由 Agent 靜默選擇：

| 內部模式 | 適用情況 | 訪談 | 建議 | 確認 |
|---|---|---|---|---|
| RDQ Lite | 單一成品、製作工作量半天內可完成 | 1 輪，最多 3 題 | 同輪 3–5 項 | 1 次規格卡確認 |
| RDQ Full | 多產出、跨天、公開、花錢或不可逆 | 最多 2 輪，每輪最多 4 題 | 可獨立 1 輪 | 1 次規格卡確認 |

- 打擾使用者的次數（不算 Brainstorm 開頭的模式選擇與後面的計劃確認）：Lite 共 2 次（訪談連同建議 1 次＋規格卡確認 1 次）；Full 共 3 次（訪談、建議、確認各 1 次），第一輪開出新分支要加第二輪時，把象限Ⅳ建議併進第二輪，總數仍是 3 次。
- 「半天內」看的是做出成品要花的工夫，不是活動或成品本身多長。訪談後才知道要花錢、公開或不可逆時，可以從 Lite 改判 Full（改一次、不回頭問使用者）。
- 判斷不出 Lite 還是 Full 時用 Lite，把拿不準的那個面向多出一題放進第一輪。
- Full 第二輪只在第一輪答案開啟新分支時使用。
- 一輪內過半答案為「都可以／你決定」時停止追加訪談。
- 使用者說「直接做」「不用問了」「先給我初版」時，停止訪談，以現有資訊產出規格卡。
- 必要資訊已完整時可以零題坍縮，直接產出規格卡。

## 紅黃綠燈

| 等級 | 判準 | 動作 |
|---|---|---|
| 紅燈 | 答案不同會造成重做、成本、合規或不可逆影響 | 優先詢問 |
| 黃燈 | 有合理預設值 | 不詢問，列為待確認假設 |
| 綠燈 | 不影響成果是否可用 | 自行決定 |

紅燈題超出互動預算時，降級為規格卡上的待確認假設，不無限追問。

## 執行流程

### 1. 象限Ⅰ：回顯已知資訊

在目前介面、權限與任務範圍允許時，讀取：

- 使用者訊息與本對話已確認內容。
- 附件、連接資料、ChatGPT Project 或其他 Agent 可見的專案內容。
- 專案 `AGENTS.md`、薄 `CLAUDE.md`／`GEMINI.md` 入口、README、設定檔與 `HANDOFF.md`。
- 當前相關檔案與既有 RDQ 規格卡。

回顯目標、對象、產出與限制；回顯與象限Ⅱ的解答放在第一輪訪談那一則訊息的開頭，不單獨發一則等回覆（零題坍縮時放在規格卡前面）。語音輸入中推測還原的人名、日期、數字、檔名與路徑必須醒目標示。

### 2. 象限Ⅱ：先解答疑問

找出使用者已經主動提出的問題，先回答或查證；不要讓使用者帶著未解疑問進入訪談。

### 3. 象限Ⅲ：訪談

1. 讀 `rdq-question-bank.md` 的對應領域段落；符合該檔〈加掛段判定〉的再讀加掛段。
2. 依紅黃綠燈篩題，先問最可能導致返工的問題。
3. 已知資訊不可重問。
4. 選項必須具體到可以直接寫入規格，涵蓋光譜兩端與「不確定／其他」。
5. 題目本身只問事實，不偷渡你的推薦；推薦留到象限Ⅳ。
6. 環境或對話已經有答案、只是不確定還算不算數的，改成一句「我理解是 X，對嗎？」的確認題，或乾脆不問。
7. 每輪最後一題附「先這樣，直接開始」；使用者在自由填答寫「你決定」「夠了」也算選了它。
8. 回答「不知道」「都可以」的題目，寫進待確認假設並附你的預設值，不再追問同一題。
9. RDQ Lite 最多 3 題；第 4 個紅燈題改列為待確認假設。

#### 題庫沒有這個領域時

題庫只涵蓋六個領域。遇到法律、醫護、電商、行銷、非營利這類沒有段落的領域，不要硬套不相干的段，也不要只靠通用段幾題帶過，改成現場出題：

1. 用通用段的八個面向當骨架（交給誰、絕對不能發生什麼、在哪裡用、何時要、能不能花錢、怎樣算成功、一次性或重複、現在的起點）。
2. 用紅黃綠燈篩：在這一行，哪些答案不同會讓成品整份重做？只問這些。
3. 用「當場答得出來嗎」分流：答得出來的進象限Ⅲ問；要先有資訊才能判斷的，做成象限Ⅳ的建議讓他勾。
4. 象限Ⅳ的材料從這一行的不可逆決定、法規與資安紅線、最常見的失敗原因去找。
5. 選項一樣要具體到能寫進規格，並附「不確定／其他」與「先這樣，直接開始」。

同一個領域之後還會再遇到時，規格卡確認後建議使用者把這次好用的題目補成題庫新段落（寫法見 `rdq-question-bank.md`〈補一個新領域〉），不自動改題庫。

### 4. 象限Ⅳ：主動提供建議

提出 3–5 項真正有用的風險、選項或替代方案。每項格式：

```text
建議 — 代價或影響
```

- 用多選讓使用者勾要納入的：有原生多選介面就用（Claude 的結構化提問可開多選），沒有就列編號請他回覆要採納的編號。
- 不預設採納，選項一開始全部不勾。
- 全部不採納也能繼續。
- 未採納的項目列為「本次不納入」，不解讀為永久反對。
- RDQ Lite 必須與象限Ⅲ放在同一則訊息中。

### 5. 需求規格卡

依 `rdq-spec-template.md` 產出一頁 `draft` 規格卡：

- 貼出前把全文餵給 `python3 "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py" -` 檢查格式（frontmatter 欄位、domain、驗收條件 2–4 項、行數、一段式規格不依賴上文），有 `ERROR` 先修好。
- 一律先完整貼在對話中。
- 未問到但會影響成果的內容列為待確認假設。
- 使用者要求保存時，才寫入專案規劃資料夾。

### 6. 需求確認

在使用者明確確認前，不產出執行計劃、不實作。提供：

1. 照這份需求繼續規劃。
2. 有地方要改。
3. 再問一輪（只有 RDQ Full 而且只用過一輪訪談時才列這一項）。

使用者沒說過為什麼要做時，把你對動機的判讀寫成一條待確認假設（「我的理解是……」），不另外開一題問。

請使用者確認時，點名請他特別看三處：待確認假設（你替他猜的預設值）、本次不納入、粗體的人名日期數字檔名（語音輸入的同音錯字最後在這裡被抓到）。

需要修改時只改規格卡並再次確認，不重跑整套訪談。確認後改為 `status: confirmed`。規格卡有存檔時，確認之後使用者每要求一次修改，`telemetry.revisions` 加 1。

在之後的對話、換了 Agent 或換了模型時讀到既有的 `draft` 規格卡，不能當成已確認需求：先貼出來請使用者確認，再往下規劃。

`status` 是可攜式流程契約，不宣稱是跨所有產品自動執行的機器鎖。

### 7. 交給 Brainstorm 規劃

confirmed 規格卡是後續計劃的唯一需求輸入：

- 不重問已確認事項。
- 從 Quick 的 Q5 接（Q1–Q4 不做）。只在不同做法會實質改變成本、風險或成果時比較方案並等使用者選；這一次不算在上面的打擾次數裡。只有一種合理做法就直接寫計劃。
- 規格卡「待確認假設」裡你猜的預設值，在計劃裡放「我替你決定的（可推翻）」。
- 產出執行計劃並等待第二個確認閘門。
- 只有計劃也獲得確認，才開始實作或交給下游技能。
- 要交給的下游技能必須是目前環境真的裝著的（看可用技能清單）；沒有就由計劃自己執行，不假設某個技能存在。
- 產出計劃或交棒前跑 `python3 "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py" <檔> --expect-status confirmed`（規格卡沒存檔就把 `<檔>` 換成 `-`，從標準輸入餵卡片全文），不是 `RESULT ok` 就停下來找使用者確認。沒存檔的卡片全文要貼進計劃的交接紀錄。
- 專案 `HANDOFF.md` 不在這一步寫；規格卡路徑與下一步由收工流程記錄。

交棒聲明：

> 需求已經過 RDQ 訪談與使用者確認。請勿重複詢問已確認事項；仍須遵守執行計劃與下游產出本身的必要確認關卡。

## 示範與研究模式

只有使用者說「示範 RDQ」「demo RDQ」或要公開介紹方法時，才：

- 顯示每個象限名稱。
- 為空象限顯示簡短佔位。
- 說明環境掃描實際找到哪些資訊。
- 讀取 `rdq-method-positioning.md` 並附上來源與研究定位。

日常使用不要增加這些儀式性內容。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_METHOD_MD_3B1247A411

# brainstorm/references/rdq-question-bank.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-question-bank.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-question-bank.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_QUESTION_BANK_MD_1DAA75CC7D'
# RDQ 題庫：象限Ⅲ訪談與象限Ⅳ建議

只讀取任務對應領域；通用段只補充領域段沒有的問題。概念重複時只保留較具體的一版。

## 目錄

- [領域判定](#領域判定)
- [什麼任務算 mechanical](#什麼任務算-mechanical)
- [研習、演講與內部訓練](#研習演講與內部訓練)
- [簡報與投影片](#簡報與投影片)
- [機構工程與產品開發](#機構工程與產品開發)
- [影片內容](#影片內容)
- [程式與網頁專案](#程式與網頁專案)
- [通用](#通用)
- [加掛段判定](#加掛段判定)
- [加掛：只有本人知道的資料口徑](#加掛只有本人知道的資料口徑)
- [加掛：批次判斷與分類](#加掛批次判斷與分類)

## 使用規則

- 象限Ⅲ依「不問會導致多少返工」排序。
- 選項附「不確定／其他」；每輪提供「先這樣，直接開始」。
- 象限Ⅳ每次選 3–5 項，每項附代價，不預設採納。
- 題庫是選題來源，不是每次全部詢問的清單。
- 題庫會長大：實際任務裡問出的好題或新踩到的坑，經使用者同意後補進對應段落並註記日期。

## 領域判定

| 任務主要成品 | domain | 讀取段落 |
|---|---|---|
| 研習、演講、工作坊、內部訓練 | `workshop` | 研習、演講與內部訓練 |
| PPTX、Google Slides、PDF、互動簡報 | `slides` | 簡報與投影片 |
| 機構設計、圖面、驗證、DFM、量產改善 | `mechanical` | 機構工程與產品開發 |
| YouTube、Shorts、直播、影片素材 | `video` | 影片內容 |
| 網頁、工具、資料庫、部署 | `dev` | 程式與網頁專案 |
| 以上皆非或尚不明確 | `general` | 通用 |

跨領域任務以主要交付物為主，另一段只補充會導致返工的問題。無法判斷時用通用段，優先確認產出形態與成功標準。

## 加掛段判定

加掛段不是領域，規格卡的 `domain` 照上表填；任務符合下列情況時，在領域段之外**再讀**對應的加掛段，同樣只挑會導致返工的題目問。

| 任務裡有這件事 | 再讀 |
|---|---|
| 要讀、整理、搬移、統計或同步使用者自己累積的資料（表單回覆、信件、筆記、帳務、影片或文章清單、客戶名單） | 加掛：只有本人知道的資料口徑 |
| 同一種判斷要對幾十筆以上的資料各做一次（分類、篩選、審核、評分、標記要不要處理） | 加掛：批次判斷與分類 |

## 什麼任務算 mechanical

任務涉及下列內容時，領域取 `mechanical`、讀〈機構工程與產品開發〉段：

- 機構設計、產品結構、外觀件、內部堆疊或介面。
- 材料、製程、表面處理、成本、重量、厚度或強度取捨。
- 公差分析、基準、配合、裝配、DFM／DFA 或供應商可製造性。
- EVT／DVT／PVT／MP、可靠度、測試、失效分析、DFMEA、ECN／ECR。
- 2D／3D、BOM、規格、設計審查或量產問題。

## 研習、演講與內部訓練

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 參與者的背景與程度？ | 新手／有基礎／熟手／程度落差大 | 起點錯誤會重排內容與示範深度 |
| 能否登入、安裝或操作指定工具？ | 個人帳號／公司帳號受限／不能安裝／尚未確認 | 實作環節可能整段失效 |
| 裝置、網路與場地條件？ | 個人筆電／受管制電腦／只有手機／尚未實測 | 工具與互動方式可能無法執行 |
| 時間與活動比例？ | 60–90 分鐘示範／半天含實作／全天／系列活動 | 內容容量與流程差異巨大 |
| 是否錄影、公開或涉及公司機密？ | 不錄影／內部留存／未列出／公開 | 素材、案例與保密處理完全不同 |
| 主辦或主管要求的交付物？ | 投影片／講義／操作手冊／參與者成品 | 最終格式錯誤會整份重做 |

### 象限Ⅳ建議

- 為登入與安裝步驟準備短操作影片及完成品備案 — 多 1–2 小時準備，但能避免現場卡關。
- 準備斷網可用的離線或純文字版本 — 需要維護兩版，但現場故障時仍能完成。
- 事前確認錄影、入鏡、公司資料及第三方素材範圍 — 多一次溝通，降低外洩或重剪風險。
- 為程度落差準備核心路徑與進階加碼題 — 增加設計時間，但不會讓新手掉隊或熟手無聊。
- 設定活動後的具體行動與回收方式 — 增加追蹤成本，但能確認是否真正落地。

## 簡報與投影片

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 誰使用、誰觀看？ | 自己講／交給同事講／主管決策／客戶審查／留檔自讀 | 資訊密度與敘事方式不同 |
| 最終檔案？ | HTML／PPTX／Google Slides／PDF | 平台與播放方式不同 |
| 現場網路與播放設備？ | 穩定／不能連外／主辦電腦／尚未實測 | 媒體、字級與互動可能失效 |
| 是否需要即時互動？ | 不需要／口頭／手機 QR／系統內操作 | 決定是否需要後端與部署 |
| 簡報時間與決策目的？ | 10 分鐘提案／30 分鐘評審／60 分鐘說明／自讀 | 頁數與論證結構不同 |
| 是否包含機密或客戶資料？ | 公開／公司內部／NDA／尚未確認 | 分享範圍錯誤可能無法回收 |

### 象限Ⅳ建議

- 鎖定最小字級並用縮圖檢查可讀性 — 內容量下降，但遠距觀看更可靠。
- 不讓顏色成為唯一資訊來源 — 增加標記工作，但提升無障礙與投影容錯。
- 做離線降級版並將必要媒體存成本機檔 — 檔案變大，但不依賴網路。
- 分成現場版與可獨立閱讀的留檔版 — 需要維護兩版，但事後閱讀不依賴講者。
- 公開前做機密、客戶資訊與授權素材掃描 — 多一道檢查，降低不可逆外洩。

## 機構工程與產品開發

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 專案目前在哪個階段？ | 概念／EVT／DVT／PVT／MP／量產維護 | 可改動自由度、證據要求與時程完全不同 |
| 這次最優先的設計目標？ | 厚度／重量／強度／外觀／成本／可靠度／組裝效率 | 最佳化方向互相衝突，選錯會整體重設計 |
| 既有 envelope、keep-out 與介面凍結到什麼程度？ | 全未定／部分凍結／客戶凍結／量產規格不可改 | 接口判斷錯誤會造成跨模組重工或 ECN |
| 預計材料、製程與產量？ | CNC／鈑金／沖壓／塑膠射出／壓鑄／擠型／複合製程；試作或量產 | 肉厚、拔模、R 角、公差、模具與成本架構不同 |
| 主要載荷、環境與壽命條件？ | 靜載／跌落／衝擊／振動／溫循／濕熱／循環壽命／未定 | 驗證條件不完整會導致假安全或過度設計 |
| 這次交付物與設計基線？ | 概念報告／3D／2D／BOM／公差分析／DFMEA／驗證報告／ECN | 交付深度錯誤會漏掉審查或製造所需證據 |
| 關鍵尺寸、基準與配合由誰主導？ | 本模組／對接模組／供應商／客戶規格／尚未對齊 | 基準鏈不一致會造成裝配干涉與量產良率問題 |
| 驗收與量產判準？ | 尺寸公差／功能測試／可靠度標準／Cpk／良率／客訴門檻 | 沒有 pass/fail 標準，DVT 或量產結論無法成立 |

### 象限Ⅳ建議

- 先建立介面、keep-out、基準與變更責任矩陣 — 多一次跨部門對齊，但能避免模組間互相假設。
- 對 CTQ 做公差堆疊並明確區分 RSS、Worst Case 與量產能力 — 增加分析時間，但能在開模前發現裝配與良率風險。
- 在凍結材料與製程前，和供應商做 DFM／DFA 與模具風險審查 — 需要提前投入供應商資源，但可降低後期改模。
- 將模擬、試作與實測串成同一份驗證矩陣，明列樣本數與 pass/fail — 增加測試規劃成本，但避免只憑單點結果下結論。
- 對高風險項目建立 DFMEA、失效機制與 detection plan — 前期文件較多，但能把量產與客訴風險提前。
- 準備至少一組材料／製程替代方案及成本、重量、可靠度 trade-off — 增加評估工作，但供應或成本變動時不必從零重來。

## 影片內容

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 觀眾已經知道什麼？ | 專業熟手／一般使用者／AI 新手／管理決策者 | 腳本密度與例子不同 |
| 畫面有無敏感內容？ | 全部自製／公司資料／客戶資料／第三方素材／金鑰與通知 | 公開後可能無法補救 |
| 單支、系列、短片或直播？ | 8–15 分鐘／系列／Shorts／直播 | 命名、模板與腳本結構不同 |
| 畫面怎麼產生？ | 螢幕錄影／真人出鏡／生成素材與配音／重剪舊片 | 工時與逐字稿需求差異大 |
| 上架範圍？ | 公開／未列出／公司內部／現場離線 | SEO、保密與長期連結策略不同 |
| 看完要採取什麼行動？ | 留下印象／跟做／轉發／點擊或報名 | 節奏與配套素材不同 |

### 象限Ⅳ建議

- 上片前逐段檢查金鑰、分頁、檔名、通知、公司與客戶資料 — 多 5–10 分鐘，避免敏感資訊被截圖。
- 保存音樂、圖片及第三方素材的授權證明 — 素材選擇變少，但降低下架風險。
- 重要影片先未列出，請 2–3 人試看後再公開 — 延後一天，但能在網址與觀看資料累積前修正。
- 開頭先展示成品與觀看收穫 — 增加腳本設計時間，但提高理解速度。
- 腳本預留可獨立切成短片的段落與章節時間碼 — 前期較慢，但同一素材可重複使用。

## 程式與網頁專案

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 同時使用人數？ | 個人／小團隊／大型活動／公開服務／離線工具 | 併發與後端需求不同 |
| 是否呼叫 AI、誰負擔金鑰？ | 不需要／個人本機／共用金鑰／使用者自備 | 金鑰與費用架構不同 |
| 資料重整後是否保留？ | 不保留／同裝置／跨裝置／需匯出 | 決定儲存層與資料模型 |
| 是否需要身分？ | 匿名／活動碼／公司 SSO／正式登入 | 身分層牽動個資與安全規則 |
| 如何交付？ | 單一 HTML／靜態網站／伺服器／既有系統子頁 | 純前端與後端部署分歧 |
| 最差裝置與網路？ | 桌機／舊手機／大型共用 Wi-Fi／完全離線 | 版面與同步策略不同 |

### 象限Ⅳ建議

- 不把 API key 放在前端或 Git 歷史 — 增加代理層複雜度，但避免金鑰外洩。
- 設定用量上限與帳務警示 — 限制彈性，但避免費用失控。
- 一開始就設定資料庫安全規則與用量估算 — 多花設定時間，降低公開讀寫風險。
- 規劃資料刪除期限與最小化原則 — 減少長期分析資料，但降低隱私責任。
- 用最差裝置與網路做實測 — 增加測試時間，避免現場部分裝置失效。
- 從第一版提供標準格式匯出 — 多一段資料處理，但平台更換時能帶走資料。

## 通用

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 最後交給誰？ | 自己／固定熟人／不特定使用者／審查單位 | 防呆、說明、授權與格式不同 |
| 絕對不能發生什麼？ | 可重做／不能覆蓋原檔／內容不能外流／有明文規定 | 不可逆錯誤代價高 |
| 在哪裡使用？ | 自己電腦／他人裝置／現場且網路不穩／長期網路存取 | 技術與交付方式不同 |
| 何時要可用？ | 今天／本週／固定死線／無死線 | 完整度與範圍選擇不同 |
| 可以花錢嗎？ | 完全免費／既有訂閱／小額／公司預算 | 工具選型可能整組更換 |
| 怎樣算成功？ | 自己認可／別人可自行完成／具體數字／通過審查 | 沒有驗收標準容易整體重做 |
| 一次性或重複使用？ | 一次／偶爾手改／固定套用／多人共用 | 過度或不足模板化 |
| 現在有什麼起點？ | 從零／零散素材／半成品／舊版改造 | 容易做出不相容的新版本 |

### 象限Ⅳ建議

- 先做結構完整但細節從簡的粗胚 — 第一版較陽春，但能提早修正方向。
- 準備壞掉時的離線、靜態或純文字備案 — 多維護一份替代品，降低中斷風險。
- 交付前檢查個資、機密、授權素材與公開範圍 — 多一道掃描，避免難以回收的外洩。
- 明確列出本次不做的功能 — 本次範圍較小，但更容易準時完成。
- 盤點既有檔案、模板、技能或專案後再決定是否重做 — 增加短暫盤點時間，可能大幅減少重工。

## 加掛：只有本人知道的資料口徑

資料怎麼算、哪一筆算哪一筆，檔案裡看不出來，只有天天用它的人知道。這幾題沒問，程式跑得出結果、數字卻是錯的，而且錯得很像對的。答案確認後寫進規格卡的「已確認」，會重複用到的另外寫進專案 `AGENTS.md`，下一個 Agent 才不用重問。（2026-12-30 補）

### 象限Ⅲ訪談題

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 一筆資料的單位是什麼？ | 一列就是一筆／一天一筆／一個人一筆／一個檔一筆／要幾列合起來才算一筆 | 單位認錯，筆數與統計全部偏掉 |
| 用哪個欄位認定「這兩筆是同一筆」？ | 編號／日期／網址／名稱加日期／沒有固定欄位、靠人看 | 同一天的兩筆被當成重複刪掉，或同一筆換了網址被算成兩筆 |
| 哪些看起來是你的，其實不算？反過來呢？ | 共用信箱或帳號寄出的／別人代發的／轉寄與副本／測試與範例資料／掛別人名字但是你做的 | 把別人的算進來，或漏掉自己的；歸屬有疑問的要有第二個來源佐證才算 |
| 數字的口徑含不含這些？ | 取消與退回的／未完成的／重複報名的／試算與草稿／含稅或未稅 | 和使用者自己手算的對不起來，整份成果不被信任 |
| 期間怎麼切？ | 照建立日／照發生日／照結案日；週從週一或週日起算；跨日照哪個時區 | 邊界上的資料被算到隔壁那一期 |
| 欄位裡的空白、「無」、0 各代表什麼？ | 沒填／不適用／真的是零／之後才補 | 空白被當成零或被整筆丟掉 |

### 象限Ⅳ建議

- 全量處理前，先拿 20～30 筆請本人看「歸類與合併對不對」 — 多一輪往返，但口徑錯在這裡就會現形，不必整批重跑。
- 成果附一張對帳表：來源各類幾筆、成品各類幾筆、沒處理的有哪幾類 — 多一張表，但「0 個錯」不再只代表檢查過的那部分沒錯。
- 歸屬或單位判斷不了的資料標「待人工」，不猜 — 會留一小堆要人看，但不會把錯的悄悄混進去。
- 把這次確認的口徑寫成專案裡的一小段固定說明 — 多幾分鐘，之後每次整理都不用再解釋一次。

## 加掛：批次判斷與分類

把一堆資料各判一次（要不要回、屬於哪一類、有沒有問題）時，規格就是一張**判斷卡**。象限Ⅲ的題目就是卡上的欄位：哪一欄答不出來，那一欄就是還沒想清楚的地方。個資與能否公開的審核另有專用流程，用 `data-review-bridge`（題目寫法見它的 `references/criteria-guide.md`），不在這裡重寫。（2026-12-30 補）

### 象限Ⅲ訪談題（判斷卡的欄位）

| 題目 | 具體選項方向 | 不問的風險 |
|---|---|---|
| 判完要拿結果做什麼？ | 排優先順序／決定回不回／分給不同的人／只是統計 | 用途不同，容許的錯也不同；規格會整張重寫 |
| 一筆資料長什麼樣？（請給兩三筆真的） | 一則留言／一封信／一列訂單／一個檔案；多長、有哪些欄位 | 照想像的格式寫，遇到真資料就判不動 |
| 每一題的命題是什麼？什麼算「是」、什麼算「否」？ | 一題只判一件事，各附一個「是」與一個「否」的實例 | 一題問兩件事，或問成程度（多嚴重、多不滿），結果時準時不準 |
| 選項之外的怎麼辦？ | 每題都有「其他」與「資訊不足」／硬選一個 | 沒有出口時，判不了的會被塞進最近的那一類 |
| 結果分成哪幾堆？各自接什麼動作？ | 把握高的自動處理／中間的交給人／把握低的略過；門檻各是多少 | 沒先講好，灰色地帶不是全部自動做，就是全部丟回給人 |
| 哪些直接用程式算，不拿去問模型？ | 重複的／金額與數量／日期與期限／黑白名單 | 算得出來的拿去問，又慢又會錯 |
| 哪些動作絕對不能自動做？ | 寄出與回覆／刪除與搬移／付款與退款／改權限 | 判錯一筆就是一次收不回來的動作 |

### 象限Ⅳ建議

- 動手前本人先標 30 筆答案當對照 — 多半小時，但之後每改一次題目都能馬上知道變好還是變壞。
- 門檻做成檔案最上面的參數，並用同一批真實紀錄列出各門檻「正確略過幾筆、誤略過幾筆」再選 — 多做一張表，但門檻是選你願意承擔哪一種錯，不是猜一個數字。
- 讀不到、逾時或回傳格式不對的一律歸「請人看」，最多重試一次 — 人工那一堆會變大一點，但失敗不會被當成通過。
- 幾十筆以上交給腳本跑，Agent 只看彙總表與抽樣 — 要先寫一支小程式，但不會把上下文塞滿，也不會跑到一半開始偷懶。
- 先跑前 30 筆核對，再跑全部；跑完印出總筆數、各堆筆數與花費 — 慢一步，但錯的題目只浪費 30 筆。

### 寫題目時的提醒

- **題目就是作業程序。** 前幾十筆錯很多時，先回頭改命題與「是／否」的例子，不是先換模型或加規則；改完用同一批對照重跑。
- **程度題不準，分類題準。** 「這個人多生氣」改成「有沒有要求退款」「有沒有提到期限」這種看得到的事。
- **比的對象是現在真的在用的做法**（人工看、關鍵字規則），不是理想中的滿分；比現況好、錯的方向能接受，才值得換。
- **讓它審，不讓它主導。** 拿它挑草稿的毛病、把可疑的挑出來，比讓它直接決定可靠；最後一關留給人或寫死的規則。

## 補一個新領域

沒有對應段落時，訪談當下照 `rdq-method.md`〈題庫沒有這個領域時〉現場出題。同一個領域反覆出現，再經使用者同意補成新段落：

- 象限Ⅲ只收「答案不同就得重做」的題目；寫不出「不問的風險」那一欄，這題多半不夠重要。
- 題目口語、短（約 25 字內），不夾帶推薦；選項 2–4 個，寫到能直接抄進規格，兩端都要有。
- 象限Ⅳ收對方可能真的沒想過的：不可逆決定、法規與資安紅線、這類事常見的失敗原因、他不知道有的替代做法；每條標代價，大家都知道的常識不收。
- 補完到〈領域判定〉表加一列（主要成品、`domain` 小寫英文值、段落名），並同步更新 `rdq-spec-template.md` 的 `domain` 清單與 `scripts/check_rdq_spec.py` 的 `DOMAINS`（測試會比對兩者一致）。

不是新領域、而是好幾個領域都會遇到的同一類問題（像〈加掛：只有本人知道的資料口徑〉），補成加掛段：格式相同，並在〈加掛段判定〉加一列；加掛段沒有自己的 `domain` 值，不必改模板與檢查程式。

段落格式照本檔現有領域段：`## 領域名`，底下 `### 象限Ⅲ訪談題`（題目／具體選項方向／不問的風險三欄表）與 `### 象限Ⅳ建議`（`- 建議 — 代價`）。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_QUESTION_BANK_MD_1DAA75CC7D

# brainstorm/references/rdq-spec-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-spec-template.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/rdq-spec-template.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_SPEC_TEMPLATE_MD_44F6FA8BE8'
# RDQ 需求規格卡模板

本文（frontmatter 之後、不算空行）最多 40 行，讓使用者能在一個螢幕掃完；`check_rdq_spec.py` 超過 40 行判錯。

## 交付與儲存

- 一律先完整貼在對話中。
- 只有使用者要求保存時，才寫入 `100_Todo/projects/brainstorm/rdq/RDQ-spec-<任務slug>-<YYYYMMDD>.md`。
- 若專案已有規劃目錄或使用者指定位置，沿用該位置。
- 沒有檔案系統時，只使用對話內 Markdown。
- `status` 是工作流程契約，不是跨所有產品自動執行的機器鎖。
- 貼出或存檔前用 `python3 "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py" -`（標準輸入）或 `<檔>` 檢查格式；交棒前加 `--expect-status confirmed`。

## 模板

```markdown
---
rdq_version: 1
edition: cross-agent-brainstorm
task: <一句話任務，30 字內>
domain: <workshop|slides|mechanical|video|dev|general>
date: <YYYY-MM-DD>
status: draft
telemetry:
  mode: <lite|full>
  rounds: <訪談輪數>
  questions: <總題數>
  q4_adopted: <象限Ⅳ採納條數>
  revisions: 0
downstream: brainstorm
---

# RDQ 需求規格：<任務名>

## 一句話任務
<一句能單獨看懂的任務描述>

## 已確認
- <使用者明說、環境掃描或訪談確認的需求>（Ⅰ）

## 待確認假設
- <未詢問或跳過的項目> → 預設採 <值>

## 已採納建議
- <象限Ⅳ採納的建議>

## 本次不納入
- <這次明確不做或未採納的項目>

## 一段式需求規格
<能獨立交給 Brainstorm 規劃的完整一段話；人名、日期、數字、檔名與路徑使用粗體>

## 驗收條件
- [ ] <可實際檢查的條件，2–4 項>
```

## 欄位規則

- `draft`：尚未取得使用者明確確認，不得產出執行計劃或製作成品。
- `confirmed`：使用者已確認，可交回 Brainstorm 產出執行計劃。
- `telemetry`：只作描述性紀錄，不作為效果因果證據；沒有持久檔案時可省略。
- `revisions`：只有規格卡持久保存且能更新時才維護；確認之後使用者每要求一次修改加 1。
- 「已確認」每條行尾標來源：（Ⅰ）使用者明說或環境讀到、（Ⅱ）回答他的疑問後定案、（Ⅲ）訪談問出來的。讓使用者一眼看出哪些是他自己說的。
- 「本次不納入」代表本次範圍決定，不代表永久反對。

## 寫作要求

- 使用繁體中文。
- 關鍵詞醒目標示，讓語音輸入的同音錯字有最後一道人工確認。
- 未問到但會影響成果的內容必須列入待確認假設。
- 一段式需求規格不可使用「如上」「同前」等依賴上文的說法。
- 日常模式省略空段落；示範模式才保留空象限。
- 機構工程任務使用 `domain: mechanical`，不要使用原始來源的 `lesson`。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_RDQ_SPEC_TEMPLATE_MD_44F6FA8BE8

# brainstorm/references/source-adaptation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/source-adaptation.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/source-adaptation.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40'
# Brainstorm／RDQ 來源轉換說明

## 現行架構

- 唯一 skill ID：`brainstorm`。
- 使用者入口：Quick 或 RDQ。
- Quick 保留既有 Brainstorm 的假設回顯、方案比較、計劃書與確認閘門。
- RDQ 作為內建深度模式，使用四象限需求探索、互動預算、紅黃綠燈與需求規格卡。
- 共用 package 安裝在 `{{SYNC_ROOT}}/skills/brainstorm/`；Codex、Claude、AntiGravity 使用各自原生入口讀取同一主版本。

## 來源

### 既有 Brainstorm

- 來源摘要：`04-brainstorm.md`、「AI 規劃模式 by 雷小蒙」與 `obra/superpowers` brainstorming skill。
- 保留：先釐清再實作、假設回顯、方案比較、計劃書與確認閘門。
- 授權紀錄：原始說明標示雷小蒙版本為 CC BY-NC-SA 4.0；`obra/superpowers` 為 MIT。現行檔案只保存三 Agent 共用的改編流程與摘要，不複製原始安裝全文。
- `obra/superpowers` 深度核對：2026-11-29 對 `skills/brainstorming/`（`SKILL.md`、`builder-check-prompt.md`、`visual-companion.md`）核對 commit `22f0b463e7a5e579904dd6211a520321035526f7`（v7.0.2）。以自己的話補進：自動觸發時的一行「直接做」提示與直接做前說出關鍵做法、拋棄式試作例外、「聽起來不錯」不等於核准、讀到能說出現況再開口、先開放式問動機、可列選項時附代價與推薦、流程決定自己做、分段回放、方案比較單獨一則並等使用者選、範圍變大或拆成獨立專案、計劃分開「已確認」與「我替你決定的」、接手者檢查（Q6.5，提示為改寫）。
- 2026-12-13 核對 commit `522986dabe61efd8bee711a6ffe30df679cf6195`（v7.1.0），以自己的話補進（0.3.5）：自己觸發時附一版「如果交給我決定」的提案，使用者回「照這樣」就直接寫計劃；改動貼得完就以貼出的改動為確認對象（Q2.5 短路徑）；單檔獨立小工具且預設明顯時不自己觸發；發現用使用者的叫法寫、分「該問的問題」與「一行備註」；看得出用途時說出判讀而不是問；只有他知道的事點名問一兩件；視覺輔助的詢問單獨一則、被回絕後不再問。視覺輔助程式補鍵盤操作與 `aria-pressed`（自己寫，未沿用上游 `helper.js`）、`--dir` 空字串報錯。
- 2026-12-13 第二輪（0.3.6）：`SKILL.md` 瘦身到 20,000 bytes 以下，細則移到 `quick-plan.md`、`quick-interview.md`、`builder-check.md`、`agent-adapters.md` 與題庫〈什麼任務算 mechanical〉；視覺輔助 `push` 不再替打錯的 `--dir` 建立資料夾、選項裡的連結與 `<summary>` 不再切換外層選項、片段連結跟著主題色，並補上用 playwright 在瀏覽器實跑的測試。
- 2026-12-13 第二輪審查後（0.3.7）：視覺輔助的 `read`、`status`、`stop`、`push` 對不是工作階段的資料夾回同一種 `not-found`；`stop` 重複執行回 `server-stopped`；`screens/` 是符號連結時拒絕；選項裡的文字輸入、連結與 `<details>` 不觸發選取。
- 2026-12-13 不跟：設計文件「只 commit 指定路徑」的指令（本 skill 不 commit 設計文件，commit 規則由全域規則管）；Cursor 自動改前景（三個 Agent 不含 Cursor，`start --foreground` 已涵蓋）；`.card-image` 直向堆疊（本版沒有這個樣式，卡片本來就是直向排列，草圖區塊自帶捲動）。
- 不跟：上游「需求很清楚就直接做、不問模式」（本 skill 除提案開場與 Q2.5 短路徑外仍先問 Quick／RDQ，見下方〈使用者專屬調整〉）；設計文件固定寫進 `docs/superpowers/specs/` 並 commit（本 skill 只在使用者要求時保存到 `100_Todo/projects/brainstorm/`）；交棒給上游 `writing-plans`（本 skill 的 Q6 計劃即為對等產出）。
- 視覺輔助（visual companion）：2026-11-29 Arry 核准後**參考上游概念自製**本機輕量版 `scripts/visual_companion.py`（Python 標準函式庫，測試在 `tests/test_visual_companion.py`），未沿用上游 `server.cjs`、`helper.js`、`frame-template.html`、`start-server.sh`／`stop-server.sh` 的程式碼，上游腳本只讀不執行，因此不需附上游 MIT 授權檔。用法見 `visual-companion.md`。和上游刻意不同的地方：只綁 `127.0.0.1`、不提供 `--host`；用輪詢取代 WebSocket；畫面依檔名序號（`NNNN-名稱.html`）而不是修改時間決定最新（Google Drive 的 mtime 不可靠）；回饋改成「點選＋留言＋送出」並依畫面分開保存在 `state/feedback.json`，推新畫面不刪舊回饋；外部網路由 CSP 擋下（上游範例用 Unsplash 圖片，本版改放 `files/`）。
- 視覺輔助對上游踩坑的處理（對應核對報告 B 級 10 條）：
  - 1-1 金鑰：每個工作階段一把隨機金鑰，網址 `?key=` 或 HttpOnly＋SameSite=Strict cookie 才放行，常數時間比對；另加 Host 檢查（擋 DNS rebinding）與 POST 的 Origin、JSON 型別、64 KB 上限。金鑰與 `server.json` 權限 600。
  - 1-2 外框：`push` 的片段自動套進外框頁（主題、連線狀態、留言框、選這個）；完整 HTML 只取 `<body>`。
  - 1-3 回饋：上游寫 `events` 並在推新畫面時清空；本版依畫面保存全部送出，`read` 預設只回目前畫面，效果同樣不會讀到舊畫面的選擇。
  - 1-4 閒置與重連：預設 240 分鐘閒置自動停（`--idle-minutes`），停止時保留埠與金鑰；同一個 `--dir` 再 `start` 沿用同一個埠，頁面顯示中斷遮罩並自動接回。
  - 2-1 手動啟停與各 Agent 背景執行：`start`（預設背景）、`start --foreground`、`status`、`stop`；三個 Agent 的開法寫在 `visual-companion.md`。
  - 6-9 相對路徑：`--dir` 一律先轉絕對路徑，背景行程拿到的是絕對路徑（有測試）。
  - 6-10 macOS resource fork：只認 `NNNN-名稱.html`，點檔（含 `._`）、暫存檔與符號連結都忽略；檔案服務也拒絕點檔、符號連結與路徑穿越（有測試）。
  - 6-11 Node 22 ESM：不適用，本版是 Python。
  - 6-13 EPERM 誤判：`pid_alive` 把 EPERM 當成行程仍在（有測試）；`--owner-pid` 為選用，預設只靠閒置計時。
  - 7-1 上游 Node 伺服器：以本機 Python 版取代，不執行上游程式。
  - 另外照上游 release notes 補上：停止時確認真的停了（關機請求 → SIGTERM → SIGKILL，回報 `port_released`）、`no-store` 與禁止被嵌入框架的標頭。
  - 6-12 Windows／MSYS：不適用（本機 macOS）。
- 取用範圍：沿用文字的 CC 側內容只取自 2026-07-18 授權變更（上游 commit `ec7b3b8`）之前的版本；凡實際沿用 CC BY-NC-SA 內容的部分，本檔同以 CC BY-NC-SA 4.0 釋出（ShareAlike）。授權變更之後的上游內容不沿用文字，但會定期比對它的更新，做法合適才用自己的話整合。
- 授權變更後整合過的做法（都是自己的話，逐次紀錄在 `{{SYNC_ROOT}}/knowledge/upstream-sources.md`）：2026-12-02（0.3.1）計劃欄位、回 Q1、確認後分流、判斷 Agent 的依據；2026-12-12（0.3.3）計劃的「開工前要備齊的」、做完回頭對驗收；2027-01-01（0.3.11）做新工具前先查現成的、假設多一種「查到的」來源、動機改問最近一次的經過、推薦題回「好」即採用、交給你決定時四類不代決、可以點的試用版（放草稿區，不沿用上游的資料夾名）。
- 2027-01-01 不跟：訪談結束後再用五行把答案對一次（Q3 回顯已含同樣五項、Q4 每部分有回放，再加一輪違背 Quick 的最少互動）。上游這一版自述另外參考了三個公開的 MIT 技能庫，其中兩個本機本來就各自追蹤；第三個沒有另外讀，也不追。

### RDQ ChatGPT／Codex 版

- Repo：`https://github.com/mathruffian-dot/rdq-skill-chatgpt-app`
- 參考 commit：`ad893a6153a7991f45a05912c6f648446ad39dca`
- 授權：MIT。
- 採用：ChatGPT Project／附件／連接資料能力感知、無結構化 UI 時的純文字同輪降級、可攜式 `status` 說明、`agents/openai.yaml`。

### RDQ Claude 版

- Repo：`https://github.com/mathruffian-dot/rdq-skill`
- 參考 commit：`4d5785bd575d2b41a6d09ccb594edb7d8d6b7b80`（2026-12-01 深度核對；原整合時為 `c8ea601`）
- 授權：MIT。現行檔案是自己的改寫（`check_source_overlap.py` 對上游 0 段 ≥40 字），未照搬原文，因此不附上游授權檔；逐字引用原作者聲明時標出處。
- 採用：象限動詞鎖定、紅黃綠燈、互動預算、停止條件、跨領域補題方法與 confirmed spec 交棒契約。
- 2026-12-01 逐條核對後補進（全部自己的話）：description 加「用 RDQ」「需求訪談」觸發詞；同一對話回絕過就不再自行觸發與不觸發情境；判斷不出 Lite／Full 時用 Lite；打擾次數上限；題目不偷渡推薦、已知事項改確認題、自由填答「你決定」算逃生、「都可以」轉假設；題庫沒有的領域現場出題五步與〈補一個新領域〉；象限Ⅳ用多選勾、預設全不勾；確認時點名看三處；讀到舊 `draft` 不當已確認；`revisions` 何時加 1；「已確認」標來源象限；下游技能要真的裝著才交棒；規格卡格式檢查程式 `scripts/check_rdq_spec.py`（測試 `tests/test_check_rdq_spec.py`）。
- 不跟：上游把專案 `handoff.md` 在交棒時立即補記（本機規則是收工才更新 `HANDOFF.md`）；不在專案資料夾時主動問「要存檔嗎」（本 skill 只在使用者要求時保存）；安裝到 `~/.claude/skills/rdq` 與 Windows PowerShell 安裝段（本機只有 `brainstorm` 單一入口）；引用原作者個人全域設定與專案模板庫踩坑表的句子；教學專屬 `lesson` 領域與教育類下游技能清單；Lite／Full 不再問使用者之外的上游 `AskUserQuestion` 工具名綁定（改為三 Agent adapter）。
- 上游自相矛盾：Full 模式寫「打擾總次數 3 次」又允許第二輪訪談＋獨立一輪建議＋確認（可達 4 次）；本 skill 規定加第二輪時把建議併進第二輪，總數維持 3 次。

## 三 Agent 轉換

- 移除只適用單一 Agent 的全域 skill 路徑與安裝命令。
- 不把 Claude 的結構化提問工具當成共用依賴；Codex、Claude、AntiGravity 有原生選項 UI 時使用，沒有時一律降級成純文字編號。
- 不硬編碼來源 repo 的教育類下游 skills；confirmed 規格卡先交回 Brainstorm 產出計劃，再依目前環境路由到真正存在的執行 skill。
- ChatGPT／Codex 的 `agents/openai.yaml` 只作 UI adapter，不改變 Claude 或 AntiGravity 的行為。
- 專案規則以 `AGENTS.md` 為共用主版本；Claude 與 AntiGravity 只使用各自的薄入口 adapter。

## 使用者專屬調整

- 未指定模式時，第一個問題固定詢問 Quick 或 RDQ；兩個例外不問（2026-12-13 Arry 決定，0.3.6）：自己觸發且提得出「如果交給我決定」的提案時，開場只有提案與「直接做」「先訪談」的出口；使用者點名 brainstorm 處理小修、改動貼得完時直接走 Q2.5 短路徑。
- 原本 Brainstorm 的溝通深度選擇改為預設半技術並自動調整，避免連續兩次模式詢問。
- RDQ 來源中的 `lesson` 教材領域已完整移除，改為 `mechanical` 機構工程與產品開發。
- mechanical 題庫涵蓋產品階段、設計目標、介面、材料製程、載荷環境、基準公差、驗收、DFM／DFA、DFMEA 與量產風險。
- 規格卡與計劃只有在使用者要求保存時才寫入 `100_Todo/projects/brainstorm/`，不在專案根目錄建立 `rdq/` 或 `plans/`。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_SOURCE_ADAPTATION_MD_6047167E40

# brainstorm/references/visual-companion.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/references/visual-companion.md")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/references/visual-companion.md" <<'AGENT_LAZYPACK_BRAINSTORM_REFERENCES_VISUAL_COMPANION_MD_0D90938CB0'
# 視覺輔助（瀏覽器並排比較）

`scripts/visual_companion.py` 是本機的小伺服器：Agent 推一頁畫面，使用者在瀏覽器看方案並排、點「選這個」、留言，結果存成 JSON 讓 Agent 下一輪讀。只用 Python 標準函式庫，不用安裝任何東西。

## 什麼時候開

一題一題判斷，不是整場都開。判準：**這一題用看的會比讀文字更快懂嗎？**

開：

- 版面、畫面、導覽結構的草圖（Q3 回顯「使用者會看到的東西」、Q5 方案比較）。
- 兩三種外觀方向並排（配色、排版、卡片樣式）。
- 流程圖、狀態轉換、元件關係這類空間關係。

不開，留在對話用文字：

- 範圍、需求、動機這類答案是文字的問題。
- 用文字就能說清楚的 A／B／C 做法、優缺點表、技術選型。
- 「主題跟畫面有關」不等於「這題要用看的」：問「要哪種精靈流程」是概念題；問「這三個精靈版面哪個順眼」才是視覺題。

第一次遇到適合用看的題目時才問（不在開場先問），而且這一句單獨一則訊息：「這題用瀏覽器並排給你看比較清楚，要開嗎？」同意才啟動；他說不用就留在文字，除非他自己再提，之後不再問。

## 流程

`V={{SYNC_ROOT}}/skills/brainstorm/scripts/visual_companion.py`。工作階段資料夾放專案的 `100_Todo/drafts/brainstorm-visual/<時間>/`（在專案根目錄執行 `start` 不帶 `--dir` 就是這裡）或使用者指定的位置，不放 Agent 私有沙盒。

1. 啟動：`python3 "$V" start [--dir <資料夾>] [--open]`，印出 JSON，記下 `dir` 與 `url`。網址帶 `?key=`，一定給使用者**完整網址**，不要刪掉問號後面。等 10 秒還沒起來就回 `type: start-failed`、結束代碼 1，並把這次起的背景行程結束掉，不會留在背景；原因看 `log` 指到的 `state/server.log`，同一個 `--dir` 可以直接再 `start`。等待途中被中斷（Ctrl+C 或 SIGTERM）同樣會先結束它，結束代碼 130 或 143。同一個 `--dir` 同時被 `start` 兩次時只會留一個伺服器，另一邊回同一個網址並帶 `reused: true`。
2. 推畫面（每次都是新檔，不覆寫）。`push` 不會建立工作階段：`--dir` 必須是 `start` 建立過的資料夾（裡面有真的 `screens/` 與 `state/`），否則回 `type: not-found`、結束代碼 1、不建立任何東西（多半是路徑打錯，或還沒 `start`）；`read` 與 `status` 用同一個判準，所以 `not-found` 不是「還沒有回饋」也不是「伺服器停了」，先回頭核對 `--dir`。伺服器閒置停了或 `stop` 之後，同一個資料夾仍可先 `push` 再 `start`，這時回 `server_running: false`：
   - 方案並排：`python3 "$V" push --dir <dir> --title "報名頁版面比較" --options 方案.json`
   - 文字與草圖：`--markdown 檔案.md`（``` 區塊會變成等寬的文字草圖）
   - 自己寫的 HTML 片段：`--html 片段.html`；帶 `data-choice="x"` 的元素都能點選，外層加 `data-multiselect` 可複選
   - 圖片放 `<dir>/files/`，頁面用 `/files/<檔名>` 引用（只接受 png、jpg、gif、svg、webp、css）
3. 告訴使用者畫面上有什麼（一兩句）、再貼一次網址，請他看完「點選＋留言，或直接在對話打字」，然後結束這一輪。
4. 下一輪：`python3 "$V" read --dir <dir>` 讀目前畫面的回饋；`latest` 是最後一次送出，`clicks` 是點選過程（來回點代表猶豫，值得問）。**對話裡打的字是主要回饋**，JSON 是補充；`count` 是 0 就只看對話。可加 `--wait 秒數` 等**新的**送出：開始時記下該頁已有幾筆（`count_before_wait`），筆數增加才返回；已有舊回饋也會繼續等。逾時照樣回傳現況，`new_submission: false` 代表這段時間沒有新送出。
5. 回饋改變了這一頁就推新版（`--name layout-v2`），確認了才往下一題。
6. 下一題不需要看圖時推等待頁：`python3 "$V" push --dir <dir> --waiting`，避免使用者盯著已經決定的舊畫面。
7. 結束：`python3 "$V" stop --dir <dir>`，成功是 `type: server-stopped`、`port_released: true`、結束代碼 0。已經停好的工作階段再 `stop` 一次，同樣回 `server-stopped`，多一個 `already_stopped: true`。`not-found`（結束代碼 1）代表該資料夾不是工作階段或從來沒啟動過，多半是 `--dir` 打錯，不算停好；`stop-failed` 代表埠上的行程不是這個工作階段的伺服器或沒停下來，此時不會送金鑰、也不會結束任何行程，要回報使用者。畫面與 `feedback.json` 留在資料夾當紀錄。

每一步之前先 `python3 "$V" status --dir <dir>`（活著結束代碼 0）。伺服器閒置 4 小時自動停（`--idle-minutes` 可改）。只有 push 新畫面、使用者送出回饋、載入或重新整理頁面算活動；分頁每 1.5 秒的輪詢與 `status` 的 health 檢查不算，所以分頁一直開著也會照時間停。停了就用同一個 `--dir` 再 `start`，會沿用同一個埠與金鑰，已開的分頁會自己接回，不用給新網址。

`--options` JSON 格式：

```json
{"question": "哪個版面比較好？", "multiselect": false,
 "options": [
  {"id": "a", "title": "單欄", "summary": "一句話", "sketch": "+----+\n|    |\n+----+",
   "markdown": "補充說明", "pros": ["優點"], "cons": ["代價"]}
 ]}
```

一頁 2～4 個方案；每頁標題寫清楚要使用者決定什麼。草圖做多細跟著問題走：問版面用線框就夠，問質感才做細；內容本身會影響判斷時放真實內容（圖片放 `files/`），不要全用假字。

鍵盤與讀報軟體：`--options` 產生的每張卡片都有一顆「選這個」按鈕，Tab 到它按 Enter 或空白鍵就能選。`--html` 片段裡帶 `data-choice` 的非按鈕元素（例如 `div`），外框頁會自動補上 `role="button"`、`tabindex="0"` 與 Enter／空白鍵操作；選取狀態用 `aria-pressed` 標示，「已選」那一行會即時念出。選項裡自己有動作的東西（連結、`<summary>`、下拉選單、文字輸入框、可編輯區塊、影音控制列）被點或在上面按 Enter／空白鍵時，只做它自己的事，不會切換外層選項；選項裡的按鈕（`<button>` 與 `<input type="button">` 這類）、勾選框與單選鈕則算「選這個方案」。選項裡沒有自己動作的元素（例如只加了 `tabindex` 的 `span`）用滑鼠點會選到外層選項，但焦點在它上面按鍵不會；要讓鍵盤也能選，放一顆真的按鈕。片段裡的連結顏色跟著主題走，深色模式也看得清楚。`--dir` 少了值或是空字串（多半是沒設定的 shell 變數）會馬上報錯，不會改用預設資料夾。

## 三個 Agent 怎麼開

- 共用步驟：上面的流程、資料夾位置、JSON 格式、`read` 的判讀與 fallback 都一樣。
- Claude adapter：直接 `start`（預設自己丟到背景，Bash 工具返回後仍在跑）。有內建瀏覽器或 Claude in Chrome 時可以幫忙開網址檢查畫面，但使用者看的是他自己的瀏覽器。
- Codex adapter：Codex 會回收背景行程。先試 `start`，下一輪 `status` 不是 0 就改成在可長駐的終端機分頁跑 `start --foreground`（或請使用者在自己的終端機貼上同一行），Agent 只用 `push`／`read`／`stop`。
- AntiGravity adapter：`start` 通常可用；環境會回收背景行程時，用 `start --foreground` 搭配該環境的背景執行選項。
- Fallback：沒有瀏覽器、遠端／容器環境連不到 127.0.0.1、伺服器起不來，或使用者不想開，就退回對話裡的文字草圖（Q3 的幾行版面圖、Q5 的方案表），流程照常，不卡住。本工具不提供綁其他網路介面的選項；遠端環境一律用文字草圖。
- 驗證：`cd {{SYNC_ROOT}}/skills/brainstorm && python3 -m unittest discover -s tests`。瀏覽器裡的鍵盤與點擊行為（`BrowserBehaviourTests`）需要 playwright：改用 `python-tools-python -m unittest discover -s tests`（shell 沒載入 profile 時先 `. ~/.config/agent-tools/python-tools.env`）；沒有 playwright 或找不到 Chromium／Chrome 時這一組會自動略過，不算失敗。

## 安全與隱私

- 只綁 `127.0.0.1`；每個工作階段一把隨機金鑰，沒帶金鑰（網址或 HttpOnly cookie）的請求一律 403，唯一例外是 `/api/health`（只回 pid 與埠，讓 `stop`／`status` 送金鑰前先確認埠上是自己）；金鑰或 cookie 含非 ASCII 字元也是 403；`Host` 不是本機名稱也拒絕（擋 DNS rebinding）。POST：請求帶 `Origin` 時必須同源（`127.0.0.1` 或 `localhost` 加目前埠）；沒帶 `Origin` 時靠金鑰、`SameSite=Strict` cookie 與 JSON 型別把關；`Content-Type` 的媒體型別必須正好是 `application/json`（可帶 `; charset=` 之類參數），內容上限 64 KB。
- 頁面的 Content-Security-Policy 只允許同源，頁面不會向外網發請求（外部圖片也載不到，要用就放 `files/`）；不收集遙測、不寫存取紀錄；背景執行時的啟動與錯誤訊息寫在 `state/server.log`，裡面可能有含金鑰的網址，所以和金鑰檔一樣權限 600，`stop` 後保留供排錯，不要分享或 commit。
- 金鑰與 `server.json` 權限 600，`state/` 權限 700 並自帶 `.gitignore`；`stop` 確認停好後才清掉金鑰與 `server.json`；閒置停止則保留，方便同資料夾再 `start` 接回。`stop` 只對確認是本工具的行程（命令列含 `visual_companion.py`，且 health 回報的 pid 相符）送 SIGTERM／SIGKILL。
- 只服務白名單檔名；點檔、macOS `._` resource fork、符號連結與跳出資料夾的路徑一律 404。工作階段裡的 `screens/`、`files/`、`state/` 必須是真的資料夾：是符號連結時 `start` 直接報錯，`push`／`read`／`status` 回 `not-found`，不會順著連結把畫面寫到別處（`--dir` 本身是符號連結沒關係）。
AGENT_LAZYPACK_BRAINSTORM_REFERENCES_VISUAL_COMPANION_MD_0D90938CB0

# brainstorm/scripts/check_rdq_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/scripts/check_rdq_spec.py" <<'AGENT_LAZYPACK_BRAINSTORM_SCRIPTS_CHECK_RDQ_SPEC_PY_885DFAC1E3'
#!/usr/bin/env python3
"""檢查 RDQ 需求規格卡是否符合 references/rdq-spec-template.md 的格式。

用法：
  python3 check_rdq_spec.py <規格卡.md>
  python3 check_rdq_spec.py - < 規格卡.md        # 還沒存檔時從標準輸入讀
  python3 check_rdq_spec.py <檔> --expect-status confirmed   # 交棒前確認不是 draft

  python3 check_rdq_spec.py <檔> --fix-spacing               # 把中文緊貼英文、數字的地方補上半形空白，寫回檔案再檢查
  python3 check_rdq_spec.py <檔> --allow-spacing 片段 理由    # 確定要照原樣留的片段；理由至少 4 個字、不收佔位詞，可重複

本文裡中文字緊貼英文字母或數字是 ERROR。不算的：frontmatter、「」『』裡的原話、> 引用行、反引號與成對 ``` 裡的程式碼、
網址、連結目標、[[雙鏈]]、#標籤、信箱、路徑與檔名（連同裡面的中文）。落單的一行 ``` 不當程式碼，後面照常檢查，另印一行 WARN。
--fix-spacing 只插入半形空白，其他位元組不動；用 - 從標準輸入讀時，補好的全文印到標準輸出，其餘檢查照常對補好的內容做，
ERROR、WARN、RESULT 印到標準錯誤，結束代碼照常。
--allow-spacing 的片段照 ERROR 訊息列出的那一處寫（整段，或至少含交界兩側各一個字），只放行片段裡面的交界；
片段太短（只寫「AI」「3」）或理由說不通（空的、不到 4 個字、TODO 這類佔位詞）不放行、算 ERROR（這時 --fix-spacing 也不補）；WARN 會寫放行了幾處、在檔案第幾行。

結束代碼：0 通過（可能有 WARN）、1 有 ERROR、2 用法或讀檔錯誤。
只用 Python 標準函式庫，不連網；只有加了 --fix-spacing 才改檔。
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

DOMAINS = ("workshop", "slides", "mechanical", "video", "dev", "general")
STATUSES = ("draft", "confirmed")
REQUIRED_KEYS = ("rdq_version", "task", "domain", "date", "status", "downstream")
REQUIRED_SECTIONS = ("一句話任務", "已確認", "一段式需求規格", "驗收條件")
MAX_TASK_CHARS = 30
MAX_BODY_LINES = 40
BANNED_BACKREFS = ("如上", "同前", "同上", "如前所述")
PLACEHOLDER = re.compile(r"<[^<>\n]{1,200}>")
HTML_TAG = re.compile(r"^</?([a-zA-Z][a-zA-Z0-9]*)(\s[^<>]*)?/?>$")
HTML_TAGS = {"a", "b", "br", "code", "del", "div", "em", "i", "img", "ins", "kbd", "mark",
             "p", "s", "small", "span", "strong", "sub", "sup", "u"}
CHECKBOX = re.compile(r"^\s*[-*]\s+\[[ xX]\]\s+\S")
SOURCE_TAG = re.compile(r"[（(]\s*(Ⅰ|Ⅱ|Ⅲ|I{1,3})\s*[)）]\s*$")


def is_html_tag(s: str) -> bool:
    m = HTML_TAG.match(s)
    return bool(m) and m.group(1).lower() in HTML_TAGS


def split_frontmatter(text: str):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], lines[i + 1:]
    return None, lines


def parse_frontmatter(fm_lines):
    """只解析本模板用到的簡單 YAML：頂層 key: value 與一層縮排的子欄位。"""
    data: dict = {}
    parent = None
    for raw in fm_lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = re.sub(r"\s+#(\s.*)?$", "", raw.rstrip())  # 只去掉「空白＋#＋空白」開頭的行尾註解
        indent = len(line) - len(line.lstrip())
        if ":" not in line:
            continue
        key, _, value = line.strip().partition(":")
        value = value.strip().strip('"').strip("'")
        if indent and parent is not None:
            data[parent][key] = value
            continue
        if value == "":
            data[key] = {}
            parent = key
        else:
            data[key] = value
            parent = None
    return data


def split_sections(body_lines):
    sections: dict = {}
    current = None
    for line in body_lines:
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return sections


def find_section(sections, name):
    for title, content in sections.items():
        # 去掉標題前的符號（例如上游的 ✅），其餘必須完全相同
        if re.sub(r"^[^\w]+", "", title) == name:
            return content
    return None


# 中文字緊貼英文字母或數字（兩個方向都算、隔著 ** 粗體記號也算）是 ERROR，補上半形空白才過（--fix-spacing 會補）。
# 判斷用下面這段各技能共用的核心；這支另外不看開頭的 frontmatter（task 是檔名用的短名）。
# ==== spacing-core:text begin ====
# 中文和英文字母、數字之間的半形空白：每支檢查逐字相同的一段（各技能自己帶一份，不跨技能匯入）。
# 改這一段要每一份一起改；各技能的測試用這一段的雜湊與同一張案例表把關。
# 規則：中文字緊貼英文字母或數字（兩個方向、隔著 ** 粗體記號也算）就是一處；全形英數先當成半形再判，訊息用原文。
# 不算的：成對的 ``` 程式碼區塊（落單的一行 ``` 不當程式碼，用 spacing_lone_fence 找出來提醒）、> 引用行、反引號、
# $…$ 與 \(…\) 算式、{{樣板}}、{欄位}、「」『』裡照抄的原話、〔？聽不準的詞〕、<!-- 註解 -->、Markdown 裡的 HTML 標籤、信箱，
# 以及下面這些「整個本體連同裡面的中文」：網址（主機那一段只有英數，第一個 / ? # 之後到空白或全形標點為止；
# example.com/… 這種沒寫協定的也算）、Markdown 連結與圖片的目標 (…)、[[雙鏈]]、#標籤（不是數字開頭）、
# @帳號（英數開頭的只算英數那一段；中文開頭的要整串到空白為止都沒有英文字母才算，例如 @王小明3號）、
# ~/ ./ ../ 或 / 開頭的路徑（到空白或全形標點為止）、其他路徑（中文那一段後面還有 / 或有副檔名才算路徑的一部分；
# 檔名或結尾的 / 前面緊貼的中文路徑段也算，例如 素材/第3週/圖1.png、第3章/）、檔名與網域。
# 中文名稱接數字的檔名（圖3.png、附件2.pdf、錄音001.wav）要是常見的副檔名才算檔名。
# 要報的：日期與比例（3/31、24/7）、量詞（共3堂）、一般引號 "…" 裡的字、AI/ML、pull/push 這類斜線並列的詞、
# 1.AI、Mr.Wang 這種不是檔名的寫法、連結文字兩側（[ 與 ](…) 當成透明的）、排名#1 這種數字開頭的、
# 帳號或主機名稱後面直接接的中文句子（@arry看更多AI工具、https://example.com我們來看第3章）。
# 分不出來而照舊不動的：網址第一個 / 之後直接接的中文（https://example.com/我們來看第3章 當成網址的一部分）、
# ](…) 裡的字（當成連結目標）、沒有副檔名也沒有結尾 / 的中文路徑（素材/第3週 照報）。
# 每一步都只往前掃一次，長而沒有空白的輸入不會變慢。
import bisect as _sp_bisect
import re as _sp_re

SP_CJK = "\u3400-\u4dbf\u4e00-\u9fff"
SP_WIDE = "\u3000-\u303f\uff00-\uffef"
SP_SHOWN = 30      # 每次最多列幾處，其餘只報「還有 N 處」
SP_HALF = {code: code - 0xFEE0 for lo, hi in ((0xFF10, 0xFF1A), (0xFF21, 0xFF3B), (0xFF41, 0xFF5B)) for code in range(lo, hi)}
SP_FENCE = _sp_re.compile(r"^[ \t]*(```|~~~)[^\n]*", _sp_re.M)
SP_QUOTE_LINE = _sp_re.compile(r"^[ \t]*>[^\n]*", _sp_re.M)
# 成對記號：每一條的內文都不含自己的開頭記號，配不到時只掃到下一個開頭就放棄。
SP_SPANS = _sp_re.compile(
    r"`[^`\n]*`"
    r"|\$\$[^$]*\$\$"
    r"|\$[^$\n" + SP_WIDE + SP_CJK + r"]+\$"
    r"|\\\([^\\\n]*(?:\\(?![()])[^\\\n]*)*\\\)"
    r"|\\\[[^\\\n]*(?:\\(?![\[\]])[^\\\n]*)*\\\]"
    r"|\$?\{\{[^{}\n]*\}\}|\$\{[^{}\n]*\}|\{[^{}\s]+\}"
    r"|「[^「」\n]*」|『[^『』\n]*』|〔？[^〔〕\n]*〕"
    r"|<!--[^<\-]*(?:(?:-(?!->)|<(?!!--))[^<\-]*)*-->"
    r"|\[\[[^\[\]\n]*\]\]"
    r"|\[(?=[^\[\]\n]*\]\()"
    r"|\]\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\)"
    r"|</?[A-Za-z][A-Za-z0-9:\-]*(?:[ \t][^<>\n]*)?/?>"
    r"|(?:https?://|www\.)[^\s<>\"()/?#\x00\x01" + SP_WIDE + SP_CJK + r"]*"
    r"(?:[/?#](?:[^\s<>\"()\x00\x01" + SP_WIDE + r"]+|\([^\s<>\"()\x00\x01" + SP_WIDE + r"]*\))*)?"
    r"|#(?<![A-Za-z0-9_/&#@].)[A-Za-z_" + SP_CJK + r"][A-Za-z0-9_" + SP_CJK + r"]*(?:[.\-/][A-Za-z0-9_" + SP_CJK + r"]+)*"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[" + SP_CJK + r"][0-9_" + SP_CJK + r"]*(?:[.\-/][0-9_" + SP_CJK + r"]+)*"
    r"(?![A-Za-z0-9_.\-/" + SP_CJK + r"])"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-/][A-Za-z0-9_]+)*"
    r"|@(?<=[" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-][A-Za-z0-9_]+)*", _sp_re.I)
SP_CHUNK = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%]+")
SP_MAIL = _sp_re.compile(r"[A-Za-z0-9_.%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+\Z")
SP_HASH = _sp_re.compile(r"#[A-Za-z0-9_.\-]+\Z")
SP_SEGMENT = _sp_re.compile(r"[a-z][a-z0-9\-]{2,}\Z")
SP_EXT = _sp_re.compile(r"(?:[a-z][a-z0-9]{1,4}|[A-Z][A-Z0-9]{1,4})\Z")
SP_STEM = _sp_re.compile(r"[A-Za-z0-9_\-" + SP_CJK + r"]")
SP_HAN = _sp_re.compile("[" + SP_CJK + "]")
# 中文名稱接數字的檔名（圖3.png）只認這些副檔名：步驟1.open、第1.AI 這種編號後面接英文字的寫法照報。
SP_FILE_EXT = frozenset("png jpg jpeg gif webp svg heic bmp tif tiff pdf doc docx xls xlsx ppt pptx csv tsv txt md json yaml yml xml html htm "
                        "zip rar mp3 mp4 m4a m4v mov wav aac flac ogg webm mkv avi srt vtt py js ts sh key epub psd".split())
SP_BACK = 200      # 檔名前面緊貼的路徑段最多往回看幾個字
SP_ROOT = _sp_re.compile(r"~/|\.\.?/")
SP_DOMAIN = _sp_re.compile(r"(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}/")
SP_TAIL = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%?=&:" + SP_CJK + r"]*")
SP_TAIL_FILE = _sp_re.compile(r"[^/]*?\.[A-Za-z][A-Za-z0-9]{1,4}(?![A-Za-z0-9_\-])")
SP_BEFORE_ROOT = _sp_re.compile(r"[A-Za-z0-9_" + SP_CJK + r"]")
# [ 與 ](…) 蓋成 \x01：交界照樣隔著它們判（連結文字兩側要留空白），其餘蓋成 \x00。
SP_GAP = _sp_re.compile(r"(?=([" + SP_CJK + r"](?:[A-Za-z0-9]|[*\x01]\*{0,2}\x01*\*{0,3}[A-Za-z0-9])"
                        r"|[A-Za-z0-9](?:[" + SP_CJK + r"]|[*\x01]\*{0,2}\x01*\*{0,3}[" + SP_CJK + r"])))")
SP_STOP = "\x00，。；：！？、,;:!?（）()「」『』｜|"


def _sp_exempt(chunk, before=""):
    """一串英數與 . / @ # 這類符號裡，開頭幾個字不用補空白（信箱、路徑、檔名、網域）；0 是照常判斷。before 是這一串前面那個字。"""
    core = chunk.rstrip(".")
    if not core or core[0] == "@":
        return 0
    if core[0] == "#":  # 數字開頭的色碼與標籤（#4AB897）；只有數字的 #1 是排名，照常判斷
        return len(core) if SP_HASH.match(core) and core.upper() != core.lower() else 0
    if "@" in core:
        return len(core) if SP_MAIL.match(core) else 0
    if "/" in core:
        # 路徑至少要有英文字母（3/31、2027/1/2、24/7 是日期與比例），而且看得出是路徑：
        # / ~ . 開頭、/ 結尾、含 . 或 _，或有兩個以上的 / 而且有一段是三個字以上的小寫字
        # （AI/ML、A/B、iOS/Android、pull/push 是並列的詞）。
        if core.upper() == core.lower():
            return 0
        if core[0] in "/~." or core[-1] == "/" or "." in core or "_" in core:
            return len(core)
        parts = core.split("/", 8)[:8]
        return len(core) if len(parts) > 2 and any(SP_SEGMENT.match(part) for part in parts) else 0
    if "~" in core or "+" in core or "#" in core or "%" in core or ".." in core:
        return 0
    # 檔名與網域：名稱.副檔名（副檔名是字母開頭的 2 到 5 個英數字，全小寫或全大寫；名稱要有字母）。
    # 1.AI、2.GPT 是編號，Mr.Wang 是稱呼，vs.AI 是兩個詞；.env 這類點開頭的檔名要全小寫（.NET 不算）。
    cut = core.rfind(".")
    if cut < 0 or not SP_EXT.match(core, cut + 1):
        return 0
    if cut == 0:
        return len(core) if core[1:].islower() else 0
    stem = core[:cut]
    if stem.upper() == stem.lower():
        # 名稱沒有字母：前面緊貼中文字而且是常見副檔名才是檔名（圖3.png、附件2.pdf）；1.AI、第1.AI 是編號
        return len(core) if before and SP_HAN.match(before) and core[cut + 1:].lower() in SP_FILE_EXT else 0
    if core[cut + 1].isupper() and stem != stem.upper():
        return 0  # 小寫名稱配大寫副檔名（vs.AI）
    return len(core)


def _sp_path_end(masked, end, rooted):
    """路徑的英數那一串到 end：連同後面的中文一起算到哪裡。rooted 是 ~/ ./ ../ / 開頭或網域開頭（整串到空白為止）。"""
    tail = SP_TAIL.match(masked, end).group(0)
    if rooted:
        return end + len(tail.rstrip("."))
    keep = tail.rfind("/") + 1  # 中文那一段後面還有 / 才算路徑的一部分
    named = SP_TAIL_FILE.match(tail, keep)  # 或最後一段有副檔名
    return end + (named.end() if named else keep)


def _sp_path_start(masked, at, floor):
    """at 前面緊貼的路徑段（素材/第3週/）從哪裡開始；沒有跨過任何 / 就回 at。
    只跨過有一側是中文字的 /（3/4、2027/1/2 是日期與比例，AI/ML 是並列的詞）。"""
    floor, lo, start = max(floor, at - SP_BACK), at, at
    while lo > floor:
        ch = masked[lo - 1]
        if ch == "/":
            if not ((lo > 1 and SP_HAN.match(masked[lo - 2])) or (lo < len(masked) and SP_HAN.match(masked[lo]))):
                break
            start = lo - 1
        elif not SP_STEM.match(ch):
            break
        lo -= 1
    return lo if start < at else at


def _sp_masked(text, spans, fill="\x00"):
    """把 spans（(起, 迄)，照起點排好）蓋成等長的 fill。"""
    out, at = [], 0
    for lo, hi in spans:
        if hi <= at:
            continue
        lo = max(lo, at)
        out.append(text[at:lo])
        out.append(fill * (hi - lo))
        at = hi
    out.append(text[at:])
    return "".join(out)


def _sp_word(ch):
    return ch.isascii() and ch.isalnum()


def spacing_points(text, hide=(), allow=(), quote_lines=True, used=None):
    """(蓋掉不算的片段之後的文字, 每一處交界 [(起點, 長度, 該插入空白的位置)])。

    hide：另外不看的 (起, 迄)。allow：放行的片段，整個落在某一次出現裡面的交界不算（片段邊上的交界照算）。
    quote_lines=False：行首的 > 不是引用行（HTML 的文字節點）。
    used 給一個 list 就記下放行掉的 (第幾個片段, 那一次出現的位置)；同一次出現放掉幾個交界都只記一筆。"""
    masked = text.translate(SP_HALF)
    spans, allowed = list(hide), []
    for index, piece in enumerate(allow):
        piece = piece.translate(SP_HALF)
        at = masked.find(piece) if piece else -1
        while at >= 0:
            stop = at + len(piece)
            # 片段開頭或結尾是英數時，不算更長的英數詞裡面的那一次（放行「3堂」不連「13堂」一起放）
            if not ((at and _sp_word(piece[0]) and _sp_word(masked[at - 1]))
                    or (stop < len(masked) and _sp_word(piece[-1]) and _sp_word(masked[stop]))):
                allowed.append((at, stop, index))
            at = masked.find(piece, stop)
    fence = None
    for match in SP_FENCE.finditer(masked):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            spans.append((fence[1], match.end()))
            fence = None
    if quote_lines:
        spans.extend(match.span() for match in SP_QUOTE_LINE.finditer(masked))
    if spans:
        masked = _sp_masked(masked, sorted(spans))
    spans, clear = [], []
    for match in SP_SPANS.finditer(masked):
        first = masked[match.start()]
        link = first == "]" or (first == "[" and match.end() - match.start() == 1)
        (clear if link else spans).append(match.span())
    if spans:
        masked = _sp_masked(masked, spans)
    if clear:
        masked = _sp_masked(masked, clear, "\x01")
    spans, done = [], 0
    for match in SP_CHUNK.finditer(masked):
        lo, end, chunk = match.start(), match.end(), match.group(0)
        if lo < done or ("/" not in chunk and "." not in chunk and "@" not in chunk and chunk[0] != "#"):
            continue
        size = _sp_exempt(chunk, masked[lo - 1] if lo else "")
        rooted = SP_ROOT.match(chunk) or (chunk[0] == "/" and not (lo and SP_BEFORE_ROOT.match(masked[lo - 1])))
        if "/" in chunk and (size == len(chunk) or (rooted and not size)):
            hi = _sp_path_end(masked, end, rooted or SP_DOMAIN.match(chunk))
            if not size and hi == end:
                continue  # 只有 ./ ../ / 而後面沒有東西：不是路徑
            if chunk[0] == "/" and not rooted:
                lo = min(lo, _sp_path_start(masked, lo + 1, done))  # 「素材/第3週/img/a.png」：/ 前面的中文路徑段
        elif size:
            hi = lo + size
            if masked[lo] == "." and lo:
                # 「第3章.md」「報告v2.md」：副檔名前面緊貼的中英數字是檔名的一部分
                floor = max(done, lo - 40)
                while lo > floor and SP_STEM.match(masked[lo - 1]):
                    lo -= 1
            if "@" not in chunk and chunk[0] != "#":
                lo = _sp_path_start(masked, lo, done)  # 「素材/第3週/圖1.png」：檔名前面的中文路徑段
        elif (chunk == "/" and lo and SP_HAN.match(masked[lo - 1])
              and (end == len(masked) or masked[end].isspace() or masked[end] in SP_STOP)):
            hi, lo = end, _sp_path_start(masked, end, done)  # 「第3章/」「素材/第3週/」：結尾的 / 是資料夾
        else:
            continue
        spans.append((lo, hi))
        done = hi
    if spans:
        masked = _sp_masked(masked, spans)
    points = []
    for match in SP_GAP.finditer(masked):
        at, stop = match.span(1)
        points.append((at, stop - at, at + 1 if masked[at] > "\u2fff" else stop - 1))
    if allowed and points:
        allowed.sort()
        starts, widest = [], []
        for span in allowed:
            starts.append(span[0])
            widest.append(span if not widest or span[1] > widest[-1][1] else widest[-1])
        kept = []
        for point in points:
            k = _sp_bisect.bisect_right(starts, point[0]) - 1
            if k >= 0 and widest[k][1] >= point[0] + point[1]:
                if used is not None and (not used or used[-1] != (widest[k][2], widest[k][0])):
                    used.append((widest[k][2], widest[k][0]))
            else:
                kept.append(point)
        points = kept
    return masked, points


def spacing_lone_fence(text):
    """落單的 ``` 或 ~~~（沒有成對的那一行）在第幾行；都成對回 0。落單的不當程式碼，後面的字照常檢查。"""
    fence = None
    for match in SP_FENCE.finditer(text):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            fence = None
    return text.count("\n", 0, fence[1]) + 1 if fence else 0


def _sp_snippets(text, masked, points):
    found, seen_to, end = [], 0, len(masked)
    for at, size, _ in points:
        if at < seen_to:
            continue
        lo, hi = at, at + size
        while lo > seen_to and at - lo < 5 and not masked[lo - 1].isspace() and masked[lo - 1] not in SP_STOP:
            lo -= 1
        while hi < end and hi - at < 7 and not masked[hi].isspace() and masked[hi] not in SP_STOP:
            hi += 1
        while hi < end and hi - at < 24 and masked[hi].isascii() and masked[hi].isalnum():
            hi += 1  # 把這個英文詞或數字列完，緊接的中文字一起列
        stars = hi
        while stars < end and stars - hi < 3 and masked[stars] == "*":
            stars += 1  # 粗體記號後面緊接的中文字也一起列
        if stars < end and "\u3400" <= masked[stars] <= "\u9fff":
            hi = stars + 1
        found.append((at, text[lo:hi]))
        seen_to = hi
    return found


def spacing_gaps(text, hide=(), allow=(), used=None):
    """[(位置, 前後一小段原文)]：擠在一起的幾個交界（「用AI做圖」）合成一處。used 給一個 list 就記下放行掉的 (第幾個片段, 行號)。"""
    dropped = None if used is None else []
    masked, points = spacing_points(text, hide, allow, True, dropped)
    if dropped:
        used.extend(zip((which for which, _ in dropped), spacing_lines(text, [at for _, at in dropped])))
    return _sp_snippets(text, masked, points)


def spacing_fix(text, hide=(), allow=()):
    """(補好空白的文字, 補了幾處)：只在該報的交界插入一個半形空白，其他字元不動。"""
    points = spacing_points(text, hide, allow)[1]
    out, last = [], 0
    for _, _, cut in points:
        out.append(text[last:cut])
        last = cut
    out.append(text[last:])
    return " ".join(out), len(points)


def spacing_lines(text, offsets):
    """各個位置在第幾行（一次算好，不逐處重數）。"""
    breaks = [match.start() for match in _sp_re.finditer("\n", text)]
    return [_sp_bisect.bisect_left(breaks, offset) + 1 for offset in offsets]


def spacing_listed(spots, joiner="、"):
    """最多列 SP_SHOWN 處，其餘寫「還有 N 處」。"""
    spots = list(spots)
    more = len(spots) - SP_SHOWN
    return joiner.join(spots[:SP_SHOWN]) + (f"…還有 {more} 處" if more > 0 else "")


SP_REASON_MIN = 4  # 放行理由至少幾個字（不算空白與標點）
SP_REASON_EMPTY = frozenset("x xx xxx xxxx ok okay yes no na none null nil todo tbd fixme wip tmp temp test testing asdf asdfg qwer qwert "
                            "abc abcd aaaa same ditto reason why because skip ignore allow pass 同上 待補 待定 待填 待確認 理由 原因 沒有 "
                            "沒有理由 不知道 略 無 測試 隨便 就是這樣 不用 不需要 放行 略過 忽略".split())
SP_REASON_LEAD = ("todo", "tbd", "fixme", "待補", "待定", "待填", "同上")


def spacing_reason_gap(reason):
    """放行理由說不通的原因（空字串是可以）：不算空白與標點至少 SP_REASON_MIN 個字，而且不是 x、ok、TODO、n/a、同上、待補這類佔位詞。"""
    bare = "".join(ch for ch in (reason or "").translate(SP_HALF).lower() if ch.isalnum())
    if not bare:
        return "是空的"
    if bare in SP_REASON_EMPTY or bare.startswith(SP_REASON_LEAD) or len(set(bare)) == 1:
        return f"「{reason.strip()}」只是佔位詞：請寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    if len(bare) < SP_REASON_MIN:
        return f"「{reason.strip()}」太短：至少 {SP_REASON_MIN} 個字，寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    return ""


def spacing_allowances(pairs):
    """放行參數 [(片段, 理由)] → (放行的片段, 說不通的參數)。片段是空的、理由說不通（spacing_reason_gap）、
    片段本身沒有緊貼處（只寫 AI、3）不放行。"""
    fine, wrong = [], []
    for piece, reason in pairs:
        if not (piece and piece.strip()):
            wrong.append("放行參數沒有寫片段")
        elif not (reason and reason.strip()):
            wrong.append(f"「{piece}」的放行理由是空的")
        elif not spacing_points(piece)[1]:
            wrong.append(f"「{piece}」太短：片段要照檢查訊息列出的那一處寫，至少含交界兩側各一個字（例如「用AI」），只寫「AI」「3」不放行")
        elif spacing_reason_gap(reason):
            wrong.append(f"「{piece}」的放行理由{spacing_reason_gap(reason)}")
        else:
            fine.append(piece)
    return fine, wrong


def spacing_allowed(pieces, used):
    """每個放行片段放掉幾處（片段出現而且真的放掉交界的地方，一次出現算一處）、在哪：[(片段, 幾處, 「第 3、7 行」或空字串)]。
    used 是 spacing_gaps／spacing_html_scan 記下的 (第幾個片段, 行號)。"""
    out = []
    for index, piece in enumerate(pieces):
        lines = [line for which, line in used if which == index]
        shown = sorted(set(lines))
        out.append((piece, len(lines), "第 " + "、".join(str(line) for line in shown[:SP_SHOWN]) + " 行" if shown else ""))
    return out
# ==== spacing-core:text end ====

FRONTMATTER_SPAN = re.compile(r"\A\ufeff?---[ \t]*\r?\n(?:[^\n]*\n)*?---[ \t]*(?:\r?\n|\Z)")


def _spacing_hidden(text: str) -> list:
    front = FRONTMATTER_SPAN.match(text)
    return [front.span()] if front else []


def missing_spaces(body: str, allow=(), used=None) -> list[str]:
    """本文裡中文和英文字母、數字之間沒有半形空白的每一小段（body 不含 frontmatter）。used：記下放行掉的 (第幾個片段, 本文行號)。"""
    return [piece for _, piece in spacing_gaps(body, (), allow, used)]


def fix_spaces(text: str, allow=()) -> tuple:
    """(補好半形空白的整張規格卡, 補了幾處)：只動本文，frontmatter、引號裡的原話、程式碼、網址、檔名不動。"""
    return spacing_fix(text, _spacing_hidden(text), allow)


def check(text: str, expect_status: str | None = None, allow_spacing=()):
    """allow_spacing：[(片段, 理由)]，這幾段中英緊貼的字確定要照原樣留。"""
    errors: list[str] = []
    warnings: list[str] = []
    text = text.lstrip("\ufeff")
    fm_lines, body = split_frontmatter(text)
    if fm_lines is None:
        errors.append("缺少開頭的 --- frontmatter 區塊")
        return errors, warnings
    fm = parse_frontmatter(fm_lines)
    for key in REQUIRED_KEYS:
        if not isinstance(fm.get(key), str) or not fm.get(key):
            errors.append(f"frontmatter 缺 `{key}`")
    domain = fm.get("domain")
    if isinstance(domain, str) and domain:
        if domain == "lesson":
            errors.append("domain 不可用 lesson（已改為 mechanical 等領域，見 rdq-question-bank.md）")
        elif domain not in DOMAINS:
            errors.append(f"domain `{domain}` 不在 {'|'.join(DOMAINS)} 之內")
    status = fm.get("status")
    if isinstance(status, str) and status and status not in STATUSES:
        errors.append(f"status `{status}` 只能是 draft 或 confirmed")
    if expect_status and status != expect_status:
        errors.append(f"status 是 `{status}`，不是 `{expect_status}`：draft 規格卡不得產出執行計劃或交棒，先請使用者確認")
    d = fm.get("date")
    if isinstance(d, str) and d:
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                raise ValueError
            date.fromisoformat(d)
        except ValueError:
            errors.append(f"date `{d}` 不是 YYYY-MM-DD")
    task = fm.get("task")
    if isinstance(task, str) and len(task) > MAX_TASK_CHARS:
        errors.append(f"task 有 {len(task)} 字，超過 {MAX_TASK_CHARS} 字")

    holders = sorted({m.group(0) for m in PLACEHOLDER.finditer(text)
                      if not is_html_tag(m.group(0))})
    if holders:
        errors.append("還有沒填的模板佔位：" + "、".join(holders[:5]))

    content_lines = [ln for ln in body if ln.strip()]
    if len(content_lines) > MAX_BODY_LINES:
        errors.append(f"本文有 {len(content_lines)} 行（不含空行與 frontmatter），超過 {MAX_BODY_LINES} 行，不能一個螢幕掃完")

    sections = split_sections(body)
    for name in REQUIRED_SECTIONS:
        content = find_section(sections, name)
        if content is None or not any(ln.strip() for ln in content):
            errors.append(f"缺少或空白的段落：## {name}")

    acceptance = find_section(sections, "驗收條件") or []
    boxes = [ln for ln in acceptance if CHECKBOX.match(ln)]
    if acceptance and not 2 <= len(boxes) <= 4:
        errors.append(f"驗收條件有 {len(boxes)} 項核取方塊，應為 2–4 項 `- [ ] …`")

    para = find_section(sections, "一段式需求規格") or []
    para_text = "\n".join(para)
    hits = [w for w in BANNED_BACKREFS if w in para_text]
    if hits:
        errors.append("一段式需求規格不能依賴上文：出現 " + "、".join(hits))
    if para_text.strip() and "**" not in para_text:
        warnings.append("一段式需求規格沒有粗體關鍵詞（人名、日期、數字、檔名、路徑要用 **粗體**）")

    confirmed = find_section(sections, "已確認") or []
    untagged = [ln.strip() for ln in confirmed
                if re.match(r"^\s*[-*]\s+\S", ln) and not SOURCE_TAG.search(ln.strip())]
    if untagged:
        warnings.append(f"已確認有 {len(untagged)} 條沒標來源象限（行尾加（Ⅰ）／（Ⅱ）／（Ⅲ））")
    allowed, wrong = spacing_allowances(allow_spacing)
    errors.extend(f"--allow-spacing：{why}，不放行" for why in wrong)
    used: list = []
    gaps = missing_spaces("\n".join(body), allowed, used)
    shift = len(fm_lines) + 2  # frontmatter 佔掉的行數：訊息裡的行號是檔案的行號
    used = [(which, line + shift) for which, line in used]
    lone = spacing_lone_fence("\n".join(body))
    if lone:
        warnings.append(f"檔案第 {lone + shift} 行的 ``` 沒有成對，不當成程式碼，後面的字照常檢查了中英空白")
    if gaps:
        errors.append(f"中文和英文、數字之間沒有半形空白 {len(gaps)} 處：" + spacing_listed(f"「{g}」" for g in gaps)
                      + "（加 --fix-spacing 會直接補進規格卡；使用者的原話放進「」就不算，程式碼、網址、檔名也不算；"
                        "確定要照原樣留的加 --allow-spacing 片段 理由）")
    reasons = [reason.strip() for piece, reason in allow_spacing if not spacing_allowances([(piece, reason)])[1]]
    warnings.extend(f"中英緊貼照原樣放行：「{piece}」（理由：{reason}）："
                    + (f"放行 {count} 處（檔案{where}）" if count else "沒有對到任何一處，片段要和 ERROR 訊息列出的那一處相同")
                    for (piece, count, where), reason in zip(spacing_allowed(allowed, used), reasons))
    return errors, warnings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="檢查 RDQ 需求規格卡格式（rdq-spec-template.md）。")
    ap.add_argument("path", help="規格卡 Markdown 檔；用 - 從標準輸入讀")
    ap.add_argument("--expect-status", choices=STATUSES,
                    help="要求 status 必須是這個值（交棒或產出計劃前用 confirmed）")
    ap.add_argument("--fix-spacing", action="store_true",
                    help="先把本文裡中文緊貼英文、數字的地方補上半形空白（只插入空白）：給檔案就寫回檔案再檢查；"
                         "用 - 時把補好的全文印到標準輸出，檢查結果印到標準錯誤")
    ap.add_argument("--allow-spacing", nargs=2, action="append", default=[], metavar=("片段", "理由"),
                    help="這一段中英緊貼的字確定要照原樣留（例如正式名稱）；片段要含緊貼處、理由至少 4 個字、不收 TODO 這類佔位詞，可重複")
    args = ap.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            text = Path(args.path).read_bytes().decode("utf-8")  # BOM 與 CRLF 都留著，寫回時其他位元組才不變
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: 讀不到規格卡：{exc}", file=sys.stderr)
        return 2
    report = sys.stdout
    if args.fix_spacing:
        allowed, refused = spacing_allowances(args.allow_spacing)
        text, added = (text, 0) if refused else fix_spaces(text, allowed)   # 放行參數不算時不補：想留的那一段也會被補上空白
        if args.path == "-":
            sys.stdout.write(text)  # 補好的全文給呼叫的人替換；檢查結果另外印到標準錯誤，不混進全文
            sys.stdout.flush()
            report = sys.stderr
        elif added:
            try:
                Path(args.path).write_bytes(text.encode("utf-8"))
            except OSError as exc:
                print(f"ERROR: 寫不回規格卡：{exc}", file=sys.stderr)
                return 2
        print(f"FIXED: 沒有補：有放行參數不算，先改好再補（不然想留的那一段也會被補上空白）" if refused else
              f"FIXED: 補了 {added} 處半形空白" + ("" if args.path == "-" else f"，已寫回 {args.path}" if added else "，檔案沒有改"),
              file=report)
    errors, warnings = check(text.replace("\r\n", "\n").replace("\r", "\n"), args.expect_status, args.allow_spacing)
    for e in errors:
        print(f"ERROR: {e}", file=report)
    for w in warnings:
        print(f"WARN: {w}", file=report)
    print(f"RESULT {'fail' if errors else 'ok'} errors={len(errors)} warnings={len(warnings)}", file=report)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_BRAINSTORM_SCRIPTS_CHECK_RDQ_SPEC_PY_885DFAC1E3

# brainstorm/scripts/visual_companion.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/scripts/visual_companion.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/scripts/visual_companion.py" <<'AGENT_LAZYPACK_BRAINSTORM_SCRIPTS_VISUAL_COMPANION_PY_429D814C5A'
#!/usr/bin/env python3
"""Brainstorm 視覺輔助：本機輕量瀏覽器頁，給 Agent 推畫面、讓使用者點選與留言。

只用 Python 標準函式庫；只綁 127.0.0.1；不連外網、不收集遙測。
參考 obra/superpowers brainstorming 的 visual companion 概念自行撰寫，未沿用其程式碼。

子指令：
  start   啟動伺服器（預設丟到背景），印出含金鑰的網址 JSON
  push    推一頁新畫面（HTML 片段、Markdown、方案比較 JSON 或等待頁）
  read    讀使用者在頁面上的選擇與留言（JSON）
  status  看伺服器是否還活著
  stop    停止伺服器並確認埠已釋放
  serve   前景執行伺服器（start --foreground 等同）

每個子指令都可加 --help 看完整參數。
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import hmac
import html
import json
import os
import re
import secrets
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

try:
    import fcntl
except ImportError:  # Windows 沒有
    fcntl = None

HOST = "127.0.0.1"  # 刻意寫死：不提供綁其他介面的選項
SCREEN_RE = re.compile(r"^(\d{4})-[a-z0-9][a-z0-9-]{0,59}\.html$")
ASSET_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,80}\.(png|jpe?g|gif|svg|webp|css)$")
ASSET_TYPES = {  # 素材副檔名 → Content-Type
    "css": "text/css; charset=utf-8", "webp": "image/webp", "svg": "image/svg+xml",
    "gif": "image/gif", "png": "image/png", "jpeg": "image/jpeg", "jpg": "image/jpeg",
}
MAX_BODY = 64 * 1024
MAX_COMMENT = 4000
DEFAULT_IDLE_MINUTES = 240
START_SECONDS = 10  # start 最多等背景伺服器這麼久，超過就算啟動失敗
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
       "script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; "
       "form-action 'none'; base-uri 'none'")
FIXED_HEADERS = {  # 每個回應都帶
    "Content-Security-Policy": CSP, "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store",
}


# ---------------------------------------------------------------- 路徑與狀態

class Session:
    """一個工作階段資料夾：screens/ 放畫面、files/ 放圖片素材、state/ 放狀態。"""

    def __init__(self, root: str | os.PathLike):
        # 一律先轉絕對路徑（上游踩過相對路徑讓伺服器起不來的坑）
        self.root = Path(os.path.abspath(os.path.expanduser(str(root))))
        self.screens = self.root / "screens"
        self.files = self.root / "files"
        self.state = self.root / "state"
        self.info_file = self.state / "server.json"
        self.key_file = self.state / "key"
        self.feedback_file = self.state / "feedback.json"
        self.stopped_file = self.state / "stopped.json"
        self.log_file = self.state / "server.log"

    def is_session(self) -> bool:
        """start 建立過的工作階段資料夾：screens/ 與 state/ 都是真的資料夾（符號連結不算，免得畫面寫到別處）。"""
        return all(d.is_dir() and not d.is_symlink() for d in (self.screens, self.state))

    def ensure(self) -> None:
        for d in (self.screens, self.files, self.state):
            if d.is_symlink():
                raise SystemExit(f"{d} 是符號連結；工作階段的 screens/、files/、state/ 必須是真的資料夾，請換一個 --dir。")
            d.mkdir(parents=True, exist_ok=True)
        os.chmod(self.state, 0o700)
        gi = self.state / ".gitignore"
        if not gi.exists():
            gi.write_text("# 本機金鑰與執行狀態，不進 Git\nkey\nserver.json\nserver.log\nstart.lock\n", encoding="utf-8")

    def load_or_create_key(self) -> str:
        if self.key_file.exists():
            key = self.key_file.read_text(encoding="utf-8").strip()
            if len(key) >= 20:
                return key
        key = secrets.token_urlsafe(24)
        write_private(self.key_file, key + "\n")
        return key

    def read_info(self) -> dict | None:
        try:
            return json.loads(self.info_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def list_screens(self) -> list[Path]:
        """只認 NNNN-名稱.html；點檔（含 macOS ._ resource fork）與符號連結一律忽略。"""
        if not self.screens.is_dir():
            return []
        out = []
        for p in self.screens.iterdir():
            if p.name.startswith(".") or not SCREEN_RE.match(p.name):
                continue
            if p.is_symlink() or not p.is_file():
                continue
            out.append(p)
        return sorted(out, key=lambda p: p.name)

    def current_screen(self) -> Path | None:
        screens = self.list_screens()
        return screens[-1] if screens else None


def write_private(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(path, 0o600)


def write_json_atomic(path: Path, data, private: bool = False) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if private:
        write_private(tmp, text)
    else:
        tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def pid_alive(pid: int | None) -> bool:
    """EPERM 代表行程存在但屬於別人，算活著（上游踩過把 EPERM 當死掉而誤關的坑）。"""
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
    except OSError as e:
        return e.errno == errno.EPERM
    return True


def port_open(port: int, timeout: float = 0.3) -> bool:
    try:
        with socket.create_connection((HOST, int(port)), timeout=timeout):
            return True
    except OSError:
        return False


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s or "screen")[:40].strip("-") or "screen"


# ---------------------------------------------------------------- 畫面產生

def md_inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return t


def markdown_to_html(md: str) -> str:
    """極簡 Markdown：標題、清單、段落、``` 區塊（文字草圖用）、行內 code 與粗體。一律跳脫 HTML。"""
    out: list[str] = []
    para: list[str] = []
    items: list[str] = []
    code: list[str] | None = None

    def flush():
        if para:
            out.append("<p>" + md_inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{md_inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in md.splitlines():
        if code is not None:
            if line.strip().startswith("```"):
                out.append('<pre class="sketch">' + html.escape("\n".join(code)) + "</pre>")
                code = None
            else:
                code.append(line)
            continue
        s = line.strip()
        if s.startswith("```"):
            flush()
            code = []
        elif not s:
            flush()
        elif m := re.match(r"^(#{1,3})\s+(.*)$", s):
            flush()
            level = len(m.group(1)) + 1  # h2～h4，h1 留給頁首
            out.append(f"<h{level}>{md_inline(m.group(2))}</h{level}>")
        elif m := re.match(r"^[-*]\s+(.*)$", s):
            if para:
                out.append("<p>" + md_inline(" ".join(para)) + "</p>")
                para.clear()
            items.append(m.group(1))
        else:
            if items:
                flush()
            para.append(s)
    if code is not None:
        out.append('<pre class="sketch">' + html.escape("\n".join(code)) + "</pre>")
    flush()
    return "\n".join(out)


def options_to_html(spec: dict) -> str:
    """方案比較 JSON → 並排卡片。spec: {question, multiselect?, options:[{id,title,summary?,markdown?,sketch?,pros?,cons?}]}"""
    if not isinstance(spec, dict):
        raise ValueError("最外層要是物件：{\"question\": ..., \"options\": [...]}")
    opts = spec.get("options") or []
    if not isinstance(opts, list) or not (1 <= len(opts) <= 6):
        raise ValueError("options 需要 1～6 個方案（建議 2～4 個）")
    seen = set()
    cards = []
    for i, o in enumerate(opts):
        if not isinstance(o, dict) or not o.get("title"):
            raise ValueError(f"第 {i + 1} 個方案缺 title")
        oid = str(o.get("id") or chr(ord("a") + i))
        if not re.match(r"^[A-Za-z0-9_-]{1,32}$", oid) or oid in seen:
            raise ValueError(f"方案 id 不合法或重複：{oid!r}")
        seen.add(oid)
        parts = [f'<div class="letter">{html.escape(oid.upper())}</div>',
                 f"<h3>{html.escape(str(o['title']))}</h3>"]
        if o.get("summary"):
            parts.append(f'<p class="summary">{md_inline(str(o["summary"]))}</p>')
        if o.get("sketch"):
            parts.append('<pre class="sketch">' + html.escape(str(o["sketch"])) + "</pre>")
        if o.get("markdown"):
            parts.append(markdown_to_html(str(o["markdown"])))
        for key, label, cls in (("pros", "優點", "pros"), ("cons", "代價", "cons")):
            vals = o.get(key) or []
            if vals:
                lis = "".join(f"<li>{md_inline(str(v))}</li>" for v in vals)
                parts.append(f'<div class="{cls}"><h4>{label}</h4><ul>{lis}</ul></div>')
        parts.append('<button type="button" class="pick">選這個</button>')
        cards.append(f'<div class="option" data-choice="{html.escape(oid)}">' + "".join(parts) + "</div>")
    multi = " data-multiselect" if spec.get("multiselect") else ""
    head = ""
    if spec.get("question"):
        head = f'<p class="question">{md_inline(str(spec["question"]))}</p>'
    return head + f'<div class="options"{multi}>' + "".join(cards) + "</div>"


def extract_fragment(text: str) -> str:
    """完整 HTML 文件只取 <body> 內容；片段原樣使用。"""
    if re.match(r"^\s*(<!doctype|<html)", text, re.I):
        m = re.search(r"<body[^>]*>(.*)</body>", text, re.S | re.I)
        return m.group(1) if m else text
    return text


WAITING_HTML = '<div class="waiting"><p>回到對話中繼續……</p><p class="hint">這一頁已經處理完，有新畫面會自動出現。</p></div>'


def build_screen(title: str, body_html: str, ask_comment: bool = True) -> str:
    meta = json.dumps({"title": title, "comment": ask_comment}, ensure_ascii=False)
    return f"<!-- bvc-meta {html.escape(meta, quote=False)} -->\n{body_html}\n"


def screen_meta(path: Path) -> dict:
    try:
        first = path.read_text(encoding="utf-8").split("\n", 1)[0]
        m = re.match(r"^<!-- bvc-meta (.*) -->$", first)
        if m:
            return json.loads(html.unescape(m.group(1)))
    except (OSError, ValueError):
        pass
    return {"title": path.stem, "comment": True}


# ---------------------------------------------------------------- 外框頁

PAGE = r"""<!doctype html>
<html lang="zh-Hant" dir="ltr"><head><meta charset="utf-8">
<title>Brainstorm 視覺輔助</title>
<meta name="viewport" content="initial-scale=1, width=device-width">
<style>
:root{--bg:#f6f6f4;--card:#fff;--line:#d9d9d4;--text:#1f2328;--muted:#6b6f76;--accent:#2563eb;--sel:#e8f0fe;--ok:#15803d;--warn:#b45309}
@media (prefers-color-scheme:dark){:root{--bg:#18191b;--card:#232427;--line:#3a3b3f;--text:#ececec;--muted:#a0a3a8;--accent:#60a5fa;--sel:#1e2a3d;--ok:#4ade80;--warn:#fbbf24}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC",system-ui,sans-serif}
header{display:flex;gap:12px;align-items:center;padding:10px 16px;justify-content:space-between;position:sticky;top:0;z-index:2;background:var(--card);border-bottom:1px solid var(--line)}
header h1{font-size:16px;margin:0}#status{font-size:13px;color:var(--muted)}#status.ok::before{content:"● ";color:var(--ok)}#status.down::before{content:"● ";color:var(--warn)}
main{max-width:1200px;margin:0 auto;padding:16px}
h2,h3,h4{line-height:1.3}a{color:var(--accent)}.question{font-size:18px;font-weight:600}
.options{margin:12px 0;gap:14px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.option{background:var(--card);border:2px solid var(--line);border-radius:12px;padding:14px;cursor:pointer;display:flex;flex-direction:column;gap:6px}
.option.selected{border-color:var(--accent);background:var(--sel)}
.option .letter{font-weight:700;color:var(--accent)}.option h3{margin:0}
.pick{margin-top:auto;padding:8px 12px;border-radius:8px;border:1px solid var(--accent);background:transparent;color:var(--accent);font-size:15px;cursor:pointer}
.option.selected .pick{background:var(--accent);color:#fff}
[data-choice]:focus-visible,.pick:focus-visible{outline:3px solid var(--accent);outline-offset:1px}
.pros h4{color:var(--ok);margin:6px 0 0}.cons h4{color:var(--warn);margin:6px 0 0}ul{margin:4px 0;padding-left:20px}
pre.sketch{background:var(--bg);border:1px dashed var(--line);border-radius:8px;padding:10px;overflow:auto;font:13px/1.35 ui-monospace,Menlo,monospace}
.split{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
.mockup{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
#feedback{margin-top:18px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
#feedback textarea{width:100%;min-height:80px;font:inherit;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--text)}
#send{margin-top:8px;padding:9px 18px;border:0;border-radius:8px;background:var(--accent);color:#fff;font-size:15px;cursor:pointer}
#sent{margin-left:10px;color:var(--ok)}#picked{color:var(--muted);font-size:14px}
.waiting{display:flex;min-height:50vh;color:var(--muted);align-items:center;flex-direction:column;justify-content:center}.hint{font-size:14px}
#overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:5;justify-content:center;color:#fff;align-items:center;font-size:18px}
@media (max-width:600px){main{padding:12px}}
</style></head><body>
<header><h1 id="title">Brainstorm 視覺輔助</h1><span id="status">連線中</span></header>
<main><div id="screen"><div class="waiting"><p>等待 Agent 推第一頁畫面……</p></div></div>
<section id="feedback" hidden>
<div id="picked" aria-live="polite">還沒選方案（可以只留言）</div>
<label for="comment">想補充或修改的地方：</label>
<textarea id="comment" maxlength="4000" placeholder="例如：B 的版面比較好，但標題要大一點"></textarea>
<button id="send" type="button">送出給 Agent</button><span id="sent"></span>
</section></main>
<div id="overlay">伺服器已停止或連不上；重新啟動後這頁會自動接回。</div>
<script>
(function(){
  var current=null, choices=[], clicks=[];
  var $=function(id){return document.getElementById(id)};
  function setStatus(ok){var s=$("status");s.className=ok?"ok":"down";s.textContent=ok?"已連線":"連線中斷";$("overlay").style.display=ok?"none":"flex";}
  function renderPicked(){$("picked").textContent=choices.length?("已選："+choices.join("、")):"還沒選方案（可以只留言）";}
  var NATIVE="button,a,input,select,textarea", PICK="button.pick";
  // 選項裡自己有預設動作的東西：點它（或在它上面按 Enter／空白鍵，瀏覽器會轉成 click）是在操作它，不是在選方案。
  // 按鈕與勾選框、單選鈕不列：片段是用 innerHTML 放進頁面的，裡面的 <script> 不會執行（onclick 這類屬性仍會，片段由 Agent 自己產生），所以它們在選項裡的用途就是選這個方案
  // （<input type=button|submit|reset|image> 也是按鈕；<summary> 只有 <details> 的第一個才會收合）
  var OWN="a[href],details>summary:first-of-type,select,textarea,input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]):not([type=reset]):not([type=image]),[contenteditable]:not([contenteditable=false]),audio[controls],video[controls]";
  // 讀報軟體看 aria-pressed：原生按鈕標在自己身上；裡面有「選這個」按鈕的標在那顆按鈕；其餘標在元素本身
  // （.pick 只認真的 <button>：掛在 span 之類上的不能用鍵盤按，也不該拿來標狀態）
  function pressedTarget(el){
    if(el.matches(NATIVE))return el.tagName==="BUTTON"?el:null;
    return el.querySelector(PICK)||el;
  }
  function syncPressed(){
    document.querySelectorAll("#screen [data-choice]").forEach(function(el){
      var t=pressedTarget(el); if(t)t.setAttribute("aria-pressed",el.classList.contains("selected")?"true":"false");
    });
  }
  function wire(){
    var box=document.querySelector("#screen [data-multiselect]");
    document.querySelectorAll("#screen [data-choice]").forEach(function(el){
      el.addEventListener("click",function(e){
        // 巢狀選項只算最內層：否則單選時點內層會變成選到外層
        if(e.target.closest("[data-choice]")!==el)return;
        var own=e.target.closest(OWN); if(own&&own!==el&&el.contains(own))return;
        // 沒寫 <summary> 的 <details>：瀏覽器自己補的那一行點下去，事件目標是 <details> 本身
        var dt=e.target; if(dt!==el&&dt.tagName==="DETAILS"&&!dt.querySelector(":scope>summary"))return;
        // <label> 會把點擊轉給它的控制項、再冒泡一次；這一次先不算，免得複選被切換兩次等於沒選
        var lb=e.target.closest("label"), ctl=lb&&lb.control;
        if(ctl&&!ctl.disabled&&e.target!==ctl&&el.contains(ctl)&&!e.target.closest(NATIVE))return;
        var c=el.getAttribute("data-choice"); clicks.push({choice:c,at:Date.now()});
        if(box&&box.contains(el)){var i=choices.indexOf(c); if(i>=0)choices.splice(i,1); else choices.push(c); el.classList.toggle("selected");}
        else{choices=[c];document.querySelectorAll("#screen [data-choice]").forEach(function(o){o.classList.toggle("selected",o===el);});}
        renderPicked(); syncPressed();
      });
      // 不是原生控制項、裡面也沒有「選這個」按鈕的可點元素（自訂 HTML 片段的 div 之類）：補上鍵盤操作
      if(!el.matches(NATIVE)&&!el.querySelector(PICK)){
        [["role","button"],["tabindex","0"]].forEach(function(kv){if(!el.hasAttribute(kv[0]))el.setAttribute(kv[0],kv[1]);});
        el.addEventListener("keydown",function(e){
          if(e.defaultPrevented||(e.key!=="Enter"&&e.key!==" ")||e.altKey||e.ctrlKey||e.metaKey)return;
          // 只處理焦點在選項本身的按鍵：裡面能拿到焦點的東西（連結、輸入框、<summary>、
          // 帶 tabindex 或 role 的元素、巢狀選項）自己處理按鍵；選項本身可編輯時也不攔
          if(e.target!==el||el.isContentEditable)return;
          if(e.key===" ")e.preventDefault();
          if(!e.repeat)el.click();
        });
      }
    });
    syncPressed();
  }
  function load(info){
    fetch("/screen/"+encodeURIComponent(info.id),{cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.text();}).then(function(t){
      current=info.id; choices=[]; clicks=[]; $("screen").innerHTML=t; $("title").textContent=info.title||"Brainstorm 視覺輔助";
      document.title=(info.title||"Brainstorm")+"｜視覺輔助"; $("comment").value=""; $("sent").textContent="";
      $("feedback").hidden=!info.comment; renderPicked(); wire(); window.scrollTo(0,0);
    }).catch(function(){});
  }
  function poll(){
    fetch("/api/current",{cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(info){
      setStatus(true); if(info.id&&info.id!==current)load(info);
    }).catch(function(){setStatus(false);}).finally(function(){setTimeout(poll,1500);});
  }
  $("send").addEventListener("click",function(){
    if(!current)return;
    var body={screen:current,choices:choices,comment:$("comment").value,clicks:clicks};
    fetch("/api/feedback",{headers:{"Content-Type":"application/json"},method:"POST",body:JSON.stringify(body)})
      .then(function(r){$("sent").textContent=r.ok?"已送出，回到對話跟 Agent 說一聲就好":"送出失敗，請改在對話裡打字";})
      .catch(function(){$("sent").textContent="送出失敗，請改在對話裡打字";});
  });
  poll();
})();
</script></body></html>
"""


# ---------------------------------------------------------------- 伺服器

class CompanionServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, session: Session, key: str, port: int, idle_seconds: float,
                 owner_pid: int | None = None):
        self.session = session
        self.key = key
        self.idle_seconds = idle_seconds
        self.owner_pid = owner_pid if pid_alive(owner_pid) else None
        self.last_activity = time.time()
        self.lock = threading.Lock()
        self.stop_reason = None
        super().__init__((HOST, port), Handler)
        self.port = self.server_address[1]
        self.cookie_name = f"bvc-{self.port}"

    def server_bind(self) -> None:
        """綁埠時不反查 127.0.0.1 的名稱。標準的 HTTPServer 會查，而且卡在「已占住埠、還不能連」
        的時候；系統的名稱服務一慢，start 就等到逾時。"""
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]

    def url(self) -> str:
        return f"http://{HOST}:{self.port}/?key={self.key}"

    def touch(self) -> None:
        self.last_activity = time.time()

    def record_feedback(self, entry: dict) -> None:
        with self.lock:
            data = {"screens": {}}
            if self.session.feedback_file.exists():
                try:
                    data = json.loads(self.session.feedback_file.read_text(encoding="utf-8"))
                except ValueError:
                    data = {"screens": {}}
            data.setdefault("screens", {}).setdefault(entry["screen"], []).append(entry)
            write_json_atomic(self.session.feedback_file, data)

    def watchdog(self) -> None:
        while self.stop_reason is None:
            time.sleep(min(5.0, max(0.2, self.idle_seconds / 4)))
            cur = self.session.current_screen()
            if cur is not None:  # push 也算活動
                try:
                    self.last_activity = max(self.last_activity, cur.stat().st_mtime)
                except OSError:
                    pass
            if self.owner_pid and not pid_alive(self.owner_pid):
                self.request_stop("owner process exited")
            elif time.time() - self.last_activity > self.idle_seconds:
                self.request_stop("idle timeout")

    def request_stop(self, reason: str) -> None:
        if self.stop_reason is None:
            self.stop_reason = reason
            threading.Thread(target=self.shutdown, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    server: CompanionServer
    server_version = "bvc"
    sys_version = ""

    def log_message(self, fmt, *args):  # 不輸出存取紀錄（避免金鑰進 log）
        pass

    # ---- 共用
    def _headers(self, status: int, ctype: str, length: int, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        for k, v in [*FIXED_HEADERS.items(), *(extra or {}).items()]:
            self.send_header(k, v)
        self.end_headers()

    def _send(self, status: int, body: bytes | str, ctype="text/plain; charset=utf-8", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self._headers(status, ctype, len(body), extra)
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, data) -> None:
        self._send(status, json.dumps(data, ensure_ascii=False), "application/json; charset=utf-8")

    def _host_ok(self) -> bool:
        # 擋 DNS rebinding：Host 只接受本機名稱與目前埠
        host = (self.headers.get("Host") or "").lower()
        return host in (f"127.0.0.1:{self.server.port}", f"localhost:{self.server.port}")

    def _key_from_query(self) -> str | None:
        q = parse_qs(urlsplit(self.path).query)
        return (q.get("key") or [None])[0]

    def _authorized(self) -> bool:
        # 用 bytes 比較：str 版 compare_digest 遇到非 ASCII 會拋 TypeError、連線直接被切
        k = self.server.key.encode("utf-8")
        for cand in (self._key_from_query(), self.headers.get("X-Companion-Key"), self._cookie()):
            if cand and hmac.compare_digest(str(cand).encode("utf-8", "surrogateescape"), k):
                return True
        return False

    def _cookie(self) -> str | None:
        raw = self.headers.get("Cookie") or ""
        for part in raw.split(";"):
            name, _, val = part.strip().partition("=")
            if name == self.server.cookie_name:
                return val
        return None

    def _gate(self, need_key: bool = True) -> bool:
        # 這裡不算活動：分頁每 1.5 秒輪詢 /api/current、status 打 /api/health 都會經過，
        # 算進去的話分頁開著就永遠不會閒置停止。活動只算 push、POST 回饋與載入 /。
        if not self._host_ok():
            self._send(403, "Host 不符")
            return False
        if need_key and not self._authorized():
            self._send(403, "需要完整網址（含 ?key=）才能開啟這一頁。請回到對話複製完整網址。")
            return False
        return True

    # ---- GET
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/health":
            # 不需金鑰：stop／status 先用它確認埠上真的是這個伺服器（比對 pid）才送金鑰。
            # 只回 pid 與埠；瀏覽器跨源讀不到（沒有 CORS），Host 檢查照樣擋 DNS rebinding。
            if self._gate(need_key=False):
                self._json(200, {"ok": True, "app": "bvc", "port": self.server.port, "pid": os.getpid()})
            return
        if not self._gate():
            return
        s = self.server.session
        if path == "/":
            self.server.touch()  # 載入／重新整理頁面算活動
            cookie = f"{self.server.cookie_name}={self.server.key}; HttpOnly; SameSite=Strict; Path=/"
            self._send(200, PAGE, "text/html; charset=utf-8", {"Set-Cookie": cookie})
        elif path == "/api/current":
            cur = s.current_screen()
            if cur is None:
                self._json(200, {"id": None})
            else:
                meta = screen_meta(cur)
                self._json(200, {"id": cur.name, "title": meta.get("title"), "comment": meta.get("comment", True)})
        elif path.startswith("/screen/"):
            self._serve_file(s.screens, path[len("/screen/"):], SCREEN_RE, "text/html; charset=utf-8", strip_meta=True)
        elif path.startswith("/files/"):
            name = path[len("/files/"):]
            m = ASSET_RE.match(name)
            ctype = ASSET_TYPES.get(m.group(1).lower()) if m else None
            self._serve_file(s.files, name, ASSET_RE, ctype or "application/octet-stream")
        else:
            self._send(404, "not found")

    def _serve_file(self, base: Path, name: str, pattern: re.Pattern, ctype: str, strip_meta=False):
        # 只接受白名單檔名；拒絕點檔、符號連結與任何跳出資料夾的路徑
        if not name or name.startswith(".") or "/" in name or "\\" in name or not pattern.match(name):
            self._send(404, "not found")
            return
        fp = base / name
        try:
            if fp.is_symlink() or not fp.is_file():
                raise FileNotFoundError
            real_base = os.path.realpath(base)
            if os.path.commonpath([real_base, os.path.realpath(fp)]) != real_base:
                raise FileNotFoundError
            data = fp.read_bytes()
        except OSError:
            self._send(404, "not found")
            return
        if strip_meta and data.startswith(b"<!-- bvc-meta "):
            data = data.split(b"\n", 1)[1] if b"\n" in data else b""
        self._send(200, data, ctype)

    # ---- POST
    def do_POST(self):
        if not self._gate():
            return
        origin = self.headers.get("Origin")
        if origin and origin not in (f"http://127.0.0.1:{self.server.port}", f"http://localhost:{self.server.port}"):
            self._send(403, "Origin 不符")
            return
        path = urlsplit(self.path).path
        if path == "/api/shutdown":
            self._json(200, {"ok": True})
            self.server.request_stop("stop command")
            return
        if path != "/api/feedback":
            self._send(404, "not found")
            return
        media_type = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if media_type != "application/json":
            self._send(415, "需要 application/json")
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length <= 0 or length > MAX_BODY:
            self._send(413, "內容太大或空白")
            return
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._send(400, "JSON 格式錯誤")
            return
        screen = body.get("screen") if isinstance(body, dict) else None
        if not isinstance(screen, str) or not SCREEN_RE.match(screen) or not (self.server.session.screens / screen).is_file():
            self._send(400, "畫面不存在")
            return
        choices = body.get("choices") or []
        if not isinstance(choices, list):
            choices = []
        choices = [str(c)[:32] for c in choices][:10]
        comment = str(body.get("comment") or "")[:MAX_COMMENT]
        clicks = body.get("clicks") if isinstance(body.get("clicks"), list) else []
        clicks = [{"choice": str(c.get("choice", ""))[:32], "at": c.get("at")} for c in clicks[:50] if isinstance(c, dict)]
        entry = {"screen": screen, "choices": choices, "comment": comment, "clicks": clicks,
                 "submitted_at": datetime.now().astimezone().isoformat(timespec="seconds")}
        self.server.record_feedback(entry)
        self.server.touch()  # 使用者送出回饋算活動
        self._json(200, {"ok": True})


def serve(session: Session, port: int, idle_minutes: float, owner_pid: int | None = None,
          ready_stream=None) -> int:
    session.ensure()
    key = session.load_or_create_key()
    try:
        srv = CompanionServer(session, key, port, idle_minutes * 60, owner_pid)
    except OSError as e:
        if port and e.errno == errno.EADDRINUSE:
            srv = CompanionServer(session, key, 0, idle_minutes * 60, owner_pid)
        else:
            raise
    other = alive_info(session)
    if other:  # 同一個資料夾剛好有另一個 start 先起來了：用它的，不搶走 server.json（否則它會變成沒人管的伺服器）
        srv.server_close()
        if ready_stream is not None:
            print(json.dumps(dict(other, reused=True), ensure_ascii=False), file=ready_stream, flush=True)
        return 0
    if session.stopped_file.exists():
        session.stopped_file.unlink()
    info = {"type": "server-started", "url": srv.url(), "port": srv.port, "pid": os.getpid(),
            "dir": str(session.root), "screens": str(session.screens), "files": str(session.files),
            "feedback": str(session.feedback_file), "idle_minutes": idle_minutes}
    write_json_atomic(session.info_file, info, private=True)
    if ready_stream is not None:
        print(json.dumps(info, ensure_ascii=False), file=ready_stream, flush=True)

    def on_signal(signum, _frame):
        srv.request_stop(f"signal {signum}")
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    threading.Thread(target=srv.watchdog, daemon=True).start()
    try:
        srv.serve_forever(poll_interval=0.25)
    finally:
        srv.server_close()
        reason = srv.stop_reason or "exited"
        write_json_atomic(session.stopped_file, {"type": "server-stopped", "reason": reason, "port": srv.port,
                                                  "at": datetime.now().astimezone().isoformat(timespec="seconds")})
        info_now = session.read_info()
        if info_now and info_now.get("pid") == os.getpid():
            # 閒置停止時保留 port 與金鑰，下次 start 沿用同埠、已開的分頁會自動接回
            info_now["type"] = "server-stopped"
            write_json_atomic(session.info_file, info_now, private=True)
    return 0


# ---------------------------------------------------------------- CLI 動作

def default_dir() -> Path:
    cwd = Path.cwd()
    if (cwd / "100_Todo").is_dir():
        return cwd / "100_Todo" / "drafts" / "brainstorm-visual" / datetime.now().strftime("%Y%m%d-%H%M%S")
    raise SystemExit("找不到 100_Todo/；請用 --dir 指定工作階段資料夾（專案暫存區或使用者指定位置）。")


def resolve_dir(arg: str | None, create: bool) -> Session:
    if arg is not None and not arg.strip():
        # 多半是沒設定的 shell 變數展開成空字串；不要悄悄改用預設資料夾
        raise SystemExit("--dir 是空字串；請給 start 時印出的工作階段資料夾路徑。")
    if arg:
        return Session(arg)
    if create:
        return Session(default_dir())
    raise SystemExit("請用 --dir 指定 start 時印出的工作階段資料夾。")


def health_pid(port) -> int | None:
    """不帶金鑰問 /api/health，回傳埠上伺服器自報的 pid；不是本工具或連不上回 None。"""
    try:
        req = urllib.request.Request(f"http://{HOST}:{int(port)}/api/health")
        with urllib.request.urlopen(req, timeout=1.5) as r:
            data = json.loads(r.read())
    except (OSError, ValueError, TypeError, urllib.error.URLError):
        return None
    if not isinstance(data, dict) or data.get("app") != "bvc":
        return None
    pid = data.get("pid")
    return pid if isinstance(pid, int) else None


def alive_info(session: Session) -> dict | None:
    info = session.read_info()
    if not info or info.get("type") != "server-started":
        return None
    if not pid_alive(info.get("pid")) or not port_open(info.get("port", 0)):
        return None
    return info if health_pid(info["port"]) == info.get("pid") else None


def end_child(proc: subprocess.Popen, patience: float = 2.0) -> None:
    """結束 start 自己起的背景行程：先 SIGTERM，等不到再 SIGKILL。"""
    for send in (proc.terminate, proc.kill):
        if proc.poll() is not None:
            return
        send()
        try:
            proc.wait(timeout=patience)
        except subprocess.TimeoutExpired:
            pass


@contextlib.contextmanager
def one_start_at_a_time(session: Session):
    """同一個資料夾同時被 start 兩次時排隊，後到的等前一個起好、直接沿用。行程結束鎖就自動放開；
    不支援檔案鎖的環境照常往下走，靠 serve 的讓開與 await_server 的最後確認收尾。"""
    with open(session.state / "start.lock", "ab") as handle:
        if fcntl:
            with contextlib.suppress(OSError):
                fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def cmd_start(a) -> int:
    session = resolve_dir(a.dir, create=True)
    session.ensure()
    if a.foreground:
        return start_server(session, a)  # 會一直跑到停止，不能占著鎖
    with one_start_at_a_time(session):
        return start_server(session, a)


def start_server(session: Session, a) -> int:
    running = alive_info(session)
    if running:
        running = dict(running, reused=True)
        print(json.dumps(running, ensure_ascii=False))
        return 0
    port = a.port
    if port == 0:  # 沒指定時沿用上次的埠，讓已開的分頁自動接回
        prev = session.read_info()
        if prev and prev.get("port") and not port_open(prev["port"]):
            port = int(prev["port"])
    if a.foreground:
        return serve(session, port, a.idle_minutes, a.owner_pid, ready_stream=sys.stdout)
    cmd = [sys.executable, os.path.abspath(__file__), "serve", "--dir", str(session.root),
           "--port", str(port), "--idle-minutes", str(a.idle_minutes)]
    if a.owner_pid:
        cmd += ["--owner-pid", str(a.owner_pid)]
    # The log can hold the keyed URL the server prints, so keep it owner-only like the key file.
    log = os.fdopen(os.open(session.log_file, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "ab")
    os.chmod(session.log_file, 0o600)
    # 等待時收到中斷只先記下來，由迴圈收尾：伺服器在自己的 session 裡，不會跟著這個行程一起結束
    signals = []
    before = {number: signal.signal(number, lambda received, _frame: signals.append(received))
              for number in (signal.SIGINT, signal.SIGTERM)}
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                start_new_session=True, close_fds=True)
        return await_server(session, proc, signals, log, a.open)
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)
        log.close()


def await_server(session: Session, proc: subprocess.Popen, signals: list, log, show: bool) -> int:
    """等背景伺服器就緒並印出結果。沒有用到 proc 就離開的每一條路，都先把它結束掉，
    否則它晚一點才起來時，會變成沒人知道的伺服器。"""
    def ready() -> dict | None:
        info = session.read_info()
        ours = info and info.get("pid") == proc.pid and info.get("type") == "server-started"
        return info if ours and port_open(info["port"]) else None

    began = time.time()
    info = None
    while not info and not signals and proc.poll() is None and time.time() - began < START_SECONDS:
        time.sleep(0.1)
        info = ready()
    if info and not signals:
        print(json.dumps(info, ensure_ascii=False))
        if show:
            open_browser(info["url"])
        return 0
    timed_out = proc.poll() is None
    end_child(proc)
    if signals:
        print(f"start 被中斷，已結束背景伺服器（pid {proc.pid}）", file=sys.stderr)
        return 128 + signals[0]
    other = alive_info(session)
    if other:  # 同時有別人 start 了同一個資料夾，而且已經在跑
        print(json.dumps(dict(other, reused=True), ensure_ascii=False))
        return 0
    if timed_out:
        log.write(f"[start] 等了 {START_SECONDS:g} 秒伺服器還沒就緒，已結束 pid {proc.pid}\n".encode("utf-8"))
    print(json.dumps({"type": "start-failed", "log": str(session.log_file)}, ensure_ascii=False))
    return 1


def open_browser(url: str) -> None:
    opener = "open" if sys.platform == "darwin" else ("xdg-open" if sys.platform.startswith("linux") else None)
    if opener:
        try:
            subprocess.Popen([opener, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass


def cmd_serve(a) -> int:
    return serve(resolve_dir(a.dir, create=False), a.port, a.idle_minutes, a.owner_pid,
                 ready_stream=sys.stdout)


NOT_A_SESSION = ("這不是 start 建立過的工作階段資料夾（缺 screens/ 或 state/，或它們是符號連結）；"
                 "請確認 --dir 是 start 印出的資料夾，還沒啟動就先 start")


def not_found(session: Session, reason: str = NOT_A_SESSION, **extra) -> int:
    """push／read／status／stop 共用：--dir 不是工作階段時回同一種 JSON、結束代碼 1、不建立任何東西。"""
    print(json.dumps({"type": "not-found", "dir": str(session.root), "reason": reason, **extra},
                     ensure_ascii=False))
    return 1


def cmd_push(a) -> int:
    session = resolve_dir(a.dir, create=False)
    if not session.is_session():
        # push 不負責建立工作階段：--dir 打錯時悄悄建一個新資料夾，畫面就推到沒人在看的地方
        return not_found(session)
    title = a.title
    if a.waiting:
        body, title, comment = WAITING_HTML, title or "回到對話", False
    else:
        if not title:
            raise SystemExit("push 需要 --title（一句話說這頁要使用者看什麼）")
        if a.options:
            try:
                body = options_to_html(json.loads(read_input(a.options)))
            except ValueError as e:  # JSON 壞掉或欄位不合：講清楚，不丟一整段 traceback
                raise SystemExit(f"--options 的 JSON 不合格式：{e}")
        elif a.markdown:
            body = markdown_to_html(read_input(a.markdown))
        elif a.html:
            body = extract_fragment(read_input(a.html))
        else:
            raise SystemExit("請給 --html、--markdown、--options 或 --waiting 其中一個")
        comment = not a.no_comment
    screens = session.list_screens()
    seq = int(SCREEN_RE.match(screens[-1].name).group(1)) + 1 if screens else 1
    name = f"{seq:04d}-{slugify(a.name or title)}.html"
    tmp = session.screens / f".{name}.tmp"
    tmp.write_text(build_screen(title, body, comment), encoding="utf-8")
    os.replace(tmp, session.screens / name)  # 先寫點檔再改名，伺服器不會讀到半份
    info = alive_info(session)
    print(json.dumps({"type": "screen-pushed", "screen": name, "title": title,
                      "server_running": bool(info), "url": info["url"] if info else None},
                     ensure_ascii=False))
    return 0


def read_input(src: str) -> str:
    if src == "-":
        return sys.stdin.read()
    return Path(src).read_text(encoding="utf-8")


def cmd_read(a) -> int:
    session = resolve_dir(a.dir, create=False)
    if not session.is_session():
        # 不是工作階段資料夾（多半是 --dir 打錯）：回「沒有回饋」會被當成使用者還沒送出，跟 push 用同一個判準
        return not_found(session)

    def snapshot():
        try:
            data = json.loads(session.feedback_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {"screens": {}}
        return data.get("screens", {})

    cur = session.current_screen()
    target = a.screen or (cur.name if cur else None)
    screens = snapshot()
    # --wait 等的是「開始等之後的新送出」：先記下開始時的筆數，筆數增加才返回；
    # 該頁已有舊回饋時不會立刻返回（否則永遠讀到上一輪的答案）。
    baseline = len(screens.get(target, [])) if target else 0
    deadline = time.time() + max(0.0, a.wait)
    while not (a.all or target is None) and time.time() < deadline:
        if len(screens.get(target, [])) > baseline:
            break
        time.sleep(0.5)
        screens = snapshot()
    if a.all:
        out = {"current": cur.name if cur else None, "screens": screens}
    else:
        subs = screens.get(target, []) if target else []
        out = {"screen": target, "count": len(subs), "latest": subs[-1] if subs else None,
               "submissions": subs}
        if a.wait > 0:
            out["new_submission"] = len(subs) > baseline  # false＝等到逾時都沒有新送出
            out["count_before_wait"] = baseline
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_status(a) -> int:
    session = resolve_dir(a.dir, create=False)
    if not session.is_session():
        # --dir 打錯時只回 running=false 會被讀成「伺服器停了」，接著對著錯的資料夾再 start
        return not_found(session, running=False)
    info = alive_info(session)
    if info:
        print(json.dumps(dict(info, running=True), ensure_ascii=False))
        return 0
    stopped = None
    try:
        stopped = json.loads(session.stopped_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    print(json.dumps({"running": False, "dir": str(session.root), "last_stop": stopped}, ensure_ascii=False))
    return 1


def cmd_stop(a) -> int:
    session = resolve_dir(a.dir, create=False)
    info = session.read_info()
    if not info and session.is_session():
        # 已經 stop 過（server.json 已清掉）再 stop 一次：用伺服器結束時記下的埠照樣確認，不要說成資料夾打錯
        try:
            last = json.loads(session.stopped_file.read_text(encoding="utf-8"))
            if isinstance(last, dict) and last.get("type") == "server-stopped" and isinstance(last.get("port"), int):
                info = {"type": "server-stopped", "port": last["port"], "pid": None}
        except (OSError, ValueError):
            pass
    if not info:
        # 沒有 server.json＝這個資料夾沒有本工具啟動過的伺服器（多半是 --dir 打錯）。
        # 不能回報 port_released，否則看起來像「已停止」的假通過。
        return not_found(session, "找不到 state/server.json；請確認 --dir 是 start 印出的資料夾")
    port, pid = info.get("port"), info.get("pid")

    def fail(reason: str) -> int:
        print(json.dumps({"type": "stop-failed", "port": port, "pid": pid, "port_released": False,
                          "reason": reason, "dir": str(session.root)}, ensure_ascii=False))
        return 1

    ours = bool(pid) and pid_alive(pid) and is_our_server(pid)
    if port and port_open(port):
        # 送金鑰前先確認埠上的是自己：不帶金鑰問 health，pid 要相符且行程確實是本工具
        if health_pid(port) != pid or not ours:
            return fail("埠上的行程不是這個工作階段的伺服器；沒有送金鑰、沒有結束任何行程")
        try:
            key = session.key_file.read_text(encoding="utf-8").strip()
            req = urllib.request.Request(f"http://{HOST}:{port}/api/shutdown", data=b"{}", method="POST",
                                         headers={"X-Companion-Key": key, "Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=2).read()
        except (OSError, urllib.error.URLError):
            pass
    # 確認真的停了：等 3 秒 → SIGTERM → 再等 2 秒 → SIGKILL；只對確認是本工具的 pid 送訊號
    for sig, wait in ((None, 3.0), (signal.SIGTERM, 2.0), (signal.SIGKILL, 1.0)):
        if sig and ours and pid_alive(pid) and is_our_server(pid):
            try:
                os.kill(int(pid), sig)
            except OSError:
                pass
        end = time.time() + wait
        while time.time() < end and ((ours and port and port_open(port)) or (ours and pid_alive(pid) and is_our_server(pid))):
            time.sleep(0.1)
        if not (ours and pid_alive(pid) and is_our_server(pid)) and not (port and port_open(port)):
            break
    if ours and pid_alive(pid) and is_our_server(pid):
        return fail("伺服器行程沒有結束")
    released = not (port and port_open(port))
    if not released:
        return fail("伺服器已結束，但埠被其他行程佔用")
    for f in (session.key_file, session.info_file):
        if f.exists():
            f.unlink()  # 本工具自己產生的執行狀態，不是使用者檔案
    print(json.dumps({"type": "server-stopped", "port": port, "port_released": True,
                      "already_stopped": info.get("type") != "server-started" or not ours,
                      "dir": str(session.root)}, ensure_ascii=False))
    return 0


def is_our_server(pid) -> bool:
    try:
        out = subprocess.run(["ps", "-o", "command=", "-p", str(int(pid))], capture_output=True, text=True, timeout=2)
        return "visual_companion.py" in out.stdout
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


# ---------------------------------------------------------------- 參數

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="visual_companion.py",
        description="Brainstorm 視覺輔助：本機 127.0.0.1 小伺服器，讓 Agent 推畫面（方案並排、版面草圖），"
                    "使用者在瀏覽器點「選這個」並留言，結果存成 JSON 給 Agent 讀。只用 Python 標準函式庫，不連外網。",
        epilog="典型流程：start → push --options 方案.json → 使用者點選留言 → read → stop。"
               "工作階段資料夾內：screens/ 畫面、files/ 圖片素材（頁面用 /files/<檔名> 引用）、"
               "state/feedback.json 使用者回饋、state/server.json 網址與埠（含金鑰，權限 600）。",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, required_dir: bool):
        sp.add_argument("--dir", required=required_dir,
                        help="工作階段資料夾（會轉成絕對路徑）。start 省略時用目前專案的 "
                             "100_Todo/drafts/brainstorm-visual/<時間>/" if not required_dir else
                        "start 印出的工作階段資料夾")

    s = sub.add_parser("start", help="啟動伺服器並印出網址 JSON（預設丟到背景）",
                       description="啟動伺服器。已在跑就直接回報同一個網址（reused=true）。"
                                   "沒指定埠時沿用上次的埠，讓已開的分頁自動接回。")
    common(s, False)
    s.add_argument("--port", type=int, default=0, help="指定埠；0（預設）＝沿用上次或隨機")
    s.add_argument("--idle-minutes", type=float, default=DEFAULT_IDLE_MINUTES,
                   help=f"閒置多久自動停止（分鐘，預設 {DEFAULT_IDLE_MINUTES}）")
    s.add_argument("--owner-pid", type=int, help="這個行程結束時伺服器跟著停（選用）")
    s.add_argument("--foreground", action="store_true",
                   help="前景執行（會佔住指令；給會回收背景行程的環境，搭配該環境的背景執行機制）")
    s.add_argument("--open", action="store_true", help="啟動後用系統預設瀏覽器開網址（macOS open）")
    s.set_defaults(func=cmd_start)

    sv = sub.add_parser("serve", help="前景執行伺服器（內部用；等同 start --foreground）")
    common(sv, True)
    sv.add_argument("--port", type=int, default=0)
    sv.add_argument("--idle-minutes", type=float, default=DEFAULT_IDLE_MINUTES)
    sv.add_argument("--owner-pid", type=int)
    sv.set_defaults(func=cmd_serve)

    pu = sub.add_parser("push", help="推一頁新畫面（每次都是新檔，不覆寫舊頁）",
                        description="推新畫面。四選一：--options（方案比較 JSON，並排卡片＋選這個）、"
                                    "--markdown（文字與 ``` 文字草圖）、--html（HTML 片段；完整文件只取 body）、"
                                    "--waiting（回到對話時清掉舊畫面）。來源給 - 代表從 stdin 讀。",
                        epilog='--options JSON 格式：{"question":"哪個版面比較好？","multiselect":false,'
                               '"options":[{"id":"a","title":"單欄","summary":"...","sketch":"+----+\\n|    |",'
                               '"markdown":"...","pros":["..."],"cons":["..."]}]}。'
                               'HTML 片段裡任何帶 data-choice="x" 的元素都可點選；外層加 data-multiselect 可複選。',
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    common(pu, True)
    pu.add_argument("--title", help="頁首標題：一句話說這頁要使用者看什麼、決定什麼")
    pu.add_argument("--name", help="檔名用的英文短名（預設由標題產生）")
    g = pu.add_mutually_exclusive_group()
    g.add_argument("--options", metavar="JSON檔", help="方案比較 JSON")
    g.add_argument("--markdown", metavar="MD檔", help="Markdown 檔")
    g.add_argument("--html", metavar="HTML檔", help="HTML 片段檔")
    g.add_argument("--waiting", action="store_true", help="推「回到對話中繼續」等待頁")
    pu.add_argument("--no-comment", action="store_true", help="這頁不顯示留言框")
    pu.set_defaults(func=cmd_push)

    r = sub.add_parser("read", help="讀使用者的選擇與留言（JSON）",
                       description="預設讀目前畫面的回饋；latest 是最後一次送出。沒有送出時 count=0，"
                                   "以使用者在對話裡打的字為準。")
    common(r, True)
    r.add_argument("--screen", help="指定畫面檔名（預設目前畫面）")
    r.add_argument("--all", action="store_true", help="列出所有畫面的回饋")
    r.add_argument("--wait", type=float, default=0, help="最多等幾秒直到有新送出（預設不等）")
    r.set_defaults(func=cmd_read)

    st = sub.add_parser("status", help="伺服器是否還活著（活著結束代碼 0，否則 1）")
    common(st, True)
    st.set_defaults(func=cmd_status)

    sp = sub.add_parser("stop", help="停止伺服器並確認埠已釋放")
    common(sp, True)
    sp.set_defaults(func=cmd_stop)
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_BRAINSTORM_SCRIPTS_VISUAL_COMPANION_PY_429D814C5A

# brainstorm/tests/test_check_rdq_spec.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/tests/test_check_rdq_spec.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/tests/test_check_rdq_spec.py" <<'AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_CHECK_RDQ_SPEC_PY_48D45C3564'
"""check_rdq_spec.py 的測試。執行：cd skills/brainstorm && python3 -m unittest discover -s tests"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SCRIPT = SKILL / "scripts" / "check_rdq_spec.py"
TEMPLATE = SKILL / "references" / "rdq-spec-template.md"
sys.path.insert(0, str(SCRIPT.parent))
import check_rdq_spec as crs  # noqa: E402

GOOD = """---
rdq_version: 1
edition: cross-agent-brainstorm
task: 社區讀書會報名表單
domain: dev
date: 2026-12-01
status: draft
telemetry:
  mode: lite
  rounds: 1
  questions: 3
  q4_adopted: 1
  revisions: 0
downstream: brainstorm
---

# RDQ 需求規格：社區讀書會報名表單

## 一句話任務
做一個讓社區居民報名每月讀書會的單頁表單。

## 已確認
- 每月一場，名額 **20** 人（Ⅰ）
- 只收姓名與手機末三碼（Ⅲ）

## 待確認假設
- 額滿後是否候補 → 預設採不候補

## 本次不納入
- 付費與金流

## 一段式需求規格
為社區讀書會做一個單頁報名表單，每月一場、名額 **20** 人，只收姓名與手機末三碼，額滿即關閉報名，不做候補與金流。

## 驗收條件
- [ ] 第 21 位報名時看到額滿訊息
- [ ] 表單只出現姓名與手機末三碼兩欄
"""


def run_cli(*args, stdin=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                          text=True, input=stdin, timeout=30)


def template_block():
    text = TEMPLATE.read_text(encoding="utf-8")
    return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)


class SpacingTests(unittest.TestCase):
    """中文和英文、數字之間的半形空白：沒補就 ERROR；--fix-spacing 會補；--allow-spacing 寫理由放行。"""

    def hits(self, sentence):
        card = GOOD.replace("做一個讓社區居民報名每月讀書會的單頁表單。", sentence)
        return crs.missing_spaces(card.split("---", 2)[2])

    def test_reports_all_four_directions(self):
        for sentence in ("用Google表單收件", "用 Google表單收件", "名額20 人", "名額 20人", "名額**20**人", "用**Notion**記錄"):
            self.assertEqual(len(self.hits(sentence)), 1, sentence)

    def test_not_reported(self):
        for sentence in ("用 Google 表單收件，名額 **20** 人。", "印成 A4，影片是 MP4、1080p。", "欄位叫`phone_tail`就好",
                         "居民說「想用LINE報名」", "見https://example.com/form的範例", "存成signup.csv備查",
                         "放在200_Reference/scripts/裡", "寄到host@example.com確認", "<!-- 內部備註abc -->",
                         "官網是example.com喔", "> 居民原話：想用LINE報名"):
            self.assertEqual(self.hits(sentence), [], sentence)

    def test_dates_and_full_width_are_reported_as_written(self):
        self.assertEqual(self.hits("報名到3/31止"), ["報名到3/31止"])
        self.assertEqual(self.hits("名額２０人"), ["名額２０人"])

    def test_a_gap_is_an_error(self):
        errors, warnings = crs.check(GOOD.replace("做一個讓社區居民", "用Google表單做一個讓社區居民"))
        self.assertEqual(len(errors), 1)
        self.assertIn("半形空白 1 處", errors[0])
        self.assertIn("用Google表", errors[0])
        self.assertIn("--fix-spacing", errors[0])
        self.assertEqual(warnings, [])
        done = run_cli("-", stdin=GOOD.replace("名額 **20** 人（Ⅰ）", "名額**20**人（Ⅰ）"))
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("ERROR: 中文和英文、數字之間沒有半形空白", done.stdout)

    def test_frontmatter_is_not_checked_or_fixed(self):
        card = GOOD.replace("task: 社區讀書會報名表單", "task: 讀書會Google表單")
        self.assertEqual(crs.check(card), ([], []))
        self.assertEqual(crs.fix_spaces(card), (card, 0))

    def test_the_list_is_capped(self):
        card = GOOD.replace("- 付費與金流", "- 付費與金流\n" + "\n".join(f"- 第{n}期不做" for n in range(1, 34)))
        hit = next(e for e in crs.check(card)[0] if "半形空白" in e)
        self.assertIn("33 處", hit)
        self.assertIn("還有 3 處", hit)

    def test_fix_only_adds_spaces_in_the_body(self):
        card = GOOD.replace("task: 社區讀書會報名表單", "task: 讀書會Google表單").replace(
            "做一個讓社區居民報名每月讀書會的單頁表單。",
            "用Google表單做，名額**20**人；居民說「想用LINE報名」，欄位叫`phone尾碼`，存成signup.csv備查。")
        fixed, added = crs.fix_spaces(card)
        self.assertEqual(added, 4)
        self.assertEqual(fixed, card.replace("用Google表單做，名額**20**人", "用 Google 表單做，名額 **20** 人"))
        self.assertEqual(crs.check(fixed), ([], []))

    def test_cli_fixes_the_file_in_place_and_keeps_every_other_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "card.md"
            raw = ("\ufeff" + GOOD.replace("名額 **20** 人（Ⅰ）", "名額**20**人（Ⅰ）")).replace("\n", "\r\n").encode("utf-8")
            path.write_bytes(raw)
            self.assertEqual(run_cli(str(path)).returncode, 1)
            self.assertEqual(path.read_bytes(), raw)                                  # 沒加 --fix-spacing 不改檔
            done = run_cli(str(path), "--fix-spacing")
            self.assertEqual(done.returncode, 0, done.stdout)
            self.assertIn("FIXED: 補了 2 處半形空白", done.stdout)
            self.assertEqual(path.read_bytes(), raw.replace("名額**20**人（Ⅰ）".encode(), "名額 **20** 人（Ⅰ）".encode()))
            again = run_cli(str(path), "--fix-spacing")
            self.assertIn("補了 0 處半形空白，檔案沒有改", again.stdout)
        piped = run_cli("-", "--fix-spacing", stdin=GOOD.replace("名額 **20** 人（Ⅰ）", "名額**20**人（Ⅰ）"))
        self.assertEqual((piped.returncode, piped.stdout), (0, GOOD))

    def test_allow_needs_a_reason(self):
        card = GOOD.replace("做一個讓社區居民", "配合 iPhone15發表會，做一個讓社區居民")
        self.assertEqual(run_cli("-", stdin=card).returncode, 1)
        empty = run_cli("-", "--allow-spacing", "iPhone15發表會", " ", stdin=card)
        self.assertEqual(empty.returncode, 1)
        self.assertIn("放行理由是空的", empty.stdout)
        self.assertIn("半形空白 1 處", empty.stdout)
        fine = run_cli("-", "--allow-spacing", "iPhone15發表會", "活動的正式名稱", stdin=card)
        self.assertEqual(fine.returncode, 0, fine.stdout)
        self.assertRegex(fine.stdout, r"WARN: 中英緊貼照原樣放行：「iPhone15發表會」（理由：活動的正式名稱）：放行 1 處（檔案第 \d+ 行）")

    def test_links_tags_and_paths_with_chinese_are_left_alone(self):
        """複驗 N1：含中文的網址、連結目標、雙鏈、標籤與路徑以前會被擋，--fix-spacing 還會把它們拆開。"""
        sentence = ("見 <https://example.com/第3章> 與 ![圖](../素材/第3週/)，筆記在 [[第3章筆記]]，標籤 #第3週 ，"
                    "檔案 ~/Documents/第3章/a.txt ，網站 www.example.com/第3章 ，名額20人。")
        self.assertEqual(self.hits(sentence), ["名額20人"])
        card = GOOD.replace("做一個讓社區居民報名每月讀書會的單頁表單。", sentence)
        self.assertEqual(crs.fix_spaces(card)[0], card.replace("名額20人", "名額 20 人"))

    def test_ordinary_words_with_a_slash_or_a_dot_are_still_reported(self):
        """複驗 N5，以及上一輪修好的 AI/ML、3/31 不能因為路徑的豁免又漏掉。"""
        for sentence in ("用AI/ML工具", "報名到3/31止", "1.AI工具很好用", "Mr.Wang說好", "用pull/push模式", "排名#1的工具",
                         "用[Google](https://example.com)表單", "我們用AI寫.NET程式"):
            self.assertTrue(self.hits(sentence), sentence)

    def test_an_allowance_must_hold_a_gap_and_says_what_it_let_through(self):
        """複驗 N3：只寫「AI」會把每個 AI 兩側都放掉，也不說放了幾處。"""
        card = GOOD.replace("做一個讓社區居民", "先用AI整理，AI很快，共13頁，做一個讓社區居民")
        short = run_cli("-", "--allow-spacing", "AI", "縮寫", stdin=card)
        self.assertEqual(short.returncode, 1)
        self.assertIn("「AI」太短", short.stdout)
        self.assertIn("半形空白 3 處", short.stdout)
        fine = run_cli("-", "--allow-spacing", "先用AI整", "使用者的說法", "--allow-spacing", "第9章", "沒有這一段", stdin=card)
        self.assertRegex(fine.stdout, r"「先用AI整」（理由：使用者的說法）：放行 1 處（檔案第 \d+ 行）")
        self.assertIn("「第9章」（理由：沒有這一段）：沒有對到任何一處", fine.stdout)
        self.assertIn("半形空白 2 處", fine.stdout)

    def test_a_refused_allowance_stops_the_fix(self):
        card = GOOD.replace("做一個讓社區居民", "先用AI整理，做一個讓社區居民")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "card.md"
            path.write_text(card, encoding="utf-8")
            done = run_cli(str(path), "--fix-spacing", "--allow-spacing", "AI", "縮寫")
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertIn("FIXED: 沒有補", done.stdout)
            self.assertEqual(path.read_text(encoding="utf-8"), card, "想留的那一段不能被補上空白")

    def test_a_lone_fence_hides_nothing_and_is_pointed_out(self):
        """複驗 N6：一行落單的 ``` 之後整份不查也不說。"""
        card = GOOD.replace("做一個讓社區居民報名每月讀書會的單頁表單。", "第一段用AI\n```\n第二段用AI做圖")
        self.assertEqual(crs.missing_spaces(card.split("---", 2)[2]), ["第一段用AI", "第二段用AI做圖"])
        errors, warnings = crs.check(card)
        self.assertTrue(any("半形空白 2 處" in e for e in errors), errors)
        self.assertTrue(any("``` 沒有成對" in w for w in warnings), warnings)
        closed = GOOD.replace("做一個讓社區居民報名每月讀書會的單頁表單。", "做一個表單。\n```\n用AI\n```")
        self.assertEqual(crs.check(closed), ([], []))

    def test_fix_on_stdin_still_runs_every_other_check(self):
        """複驗 N10：從標準輸入補空白時只印全文、結束代碼 0，別的檢查都沒做。"""
        gap = GOOD.replace("名額 **20** 人（Ⅰ）", "名額**20**人（Ⅰ）")
        fine = run_cli("-", "--fix-spacing", stdin=gap)
        self.assertEqual((fine.returncode, fine.stdout), (0, GOOD))
        self.assertIn("RESULT ok", fine.stderr)
        broken = gap.replace("status: confirmed", "status: done") if "status: confirmed" in gap else gap.replace("status: draft", "status: done")
        bad = run_cli("-", "--fix-spacing", stdin=broken)
        self.assertEqual(bad.returncode, 1, "補得了空白，但別的檢查沒過，結束代碼不能是 0")
        self.assertEqual(bad.stdout, broken.replace("名額**20**人（Ⅰ）", "名額 **20** 人（Ⅰ）"))
        self.assertIn("ERROR: status `done`", bad.stderr)
        self.assertIn("RESULT fail", bad.stderr)

    def test_the_skill_s_own_template_has_no_gap(self):
        self.assertEqual(crs.missing_spaces(template_block().split("---", 2)[2]), [])


class CheckTests(unittest.TestCase):
    def test_good_card_passes_without_warnings(self):
        errors, warnings = crs.check(GOOD)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_unfilled_template_fails_on_placeholders(self):
        errors, _ = crs.check(template_block())
        self.assertTrue(any("佔位" in e for e in errors), errors)

    def test_template_matches_checker_sections_and_domains(self):
        block = template_block()
        for name in crs.REQUIRED_SECTIONS:
            self.assertIn(f"## {name}", block)
        for key in crs.REQUIRED_KEYS:
            self.assertIn(f"{key}:", block)
        self.assertIn("|".join(crs.DOMAINS), block)

    def test_question_bank_domains_match_checker(self):
        bank = (SKILL / "references" / "rdq-question-bank.md").read_text(encoding="utf-8")
        table = bank.split("## 領域判定", 1)[1].split("\n## ", 1)[0]
        found = tuple(re.findall(r"^\|[^|]+\|\s*`([a-z]+)`\s*\|", table, re.M))
        self.assertEqual(found, crs.DOMAINS)

    def test_missing_frontmatter(self):
        errors, _ = crs.check("# 只有標題\n")
        self.assertEqual(errors, ["缺少開頭的 --- frontmatter 區塊"])

    def test_lesson_domain_rejected(self):
        errors, _ = crs.check(GOOD.replace("domain: dev", "domain: lesson"))
        self.assertTrue(any("lesson" in e for e in errors), errors)

    def test_unknown_domain_and_status(self):
        errors, _ = crs.check(GOOD.replace("domain: dev", "domain: legal").replace("status: draft", "status: done"))
        self.assertTrue(any("legal" in e for e in errors))
        self.assertTrue(any("done" in e for e in errors))

    def test_bad_date(self):
        for bad in ("2026-13-01", "2026/12/01", "2026-2-1"):
            errors, _ = crs.check(GOOD.replace("2026-12-01", bad))
            self.assertTrue(any("YYYY-MM-DD" in e for e in errors), bad)

    def test_task_too_long(self):
        errors, _ = crs.check(GOOD.replace("社區讀書會報名表單\n", "長" * 31 + "\n", 1))
        self.assertTrue(any("超過 30 字" in e for e in errors), errors)

    def test_missing_required_key(self):
        errors, _ = crs.check(GOOD.replace("downstream: brainstorm\n", ""))
        self.assertIn("frontmatter 缺 `downstream`", errors)

    def test_inline_comment_stripped(self):
        errors, _ = crs.check(GOOD.replace("status: draft", "status: draft          # 確認後改 confirmed"))
        self.assertEqual(errors, [])

    def test_missing_section(self):
        errors, _ = crs.check(GOOD.replace("## 驗收條件", "## 其他"))
        self.assertTrue(any("驗收條件" in e for e in errors), errors)

    def test_acceptance_count(self):
        one = GOOD.replace("- [ ] 表單只出現姓名與手機末三碼兩欄\n", "")
        errors, _ = crs.check(one)
        self.assertTrue(any("1 項" in e for e in errors), errors)
        five = GOOD + "".join(f"- [ ] 條件 {i}\n" for i in range(3))
        errors, _ = crs.check(five)
        self.assertTrue(any("5 項" in e for e in errors), errors)
        done = GOOD.replace("- [ ] 第 21", "- [x] 第 21")
        self.assertEqual(crs.check(done)[0], [])

    def test_too_long_body(self):
        long_card = GOOD.replace("## 本次不納入\n", "## 本次不納入\n" + "".join(f"- 項目 {i}\n" for i in range(30)))
        errors, _ = crs.check(long_card)
        self.assertTrue(any("一個螢幕" in e for e in errors), errors)

    def test_backreference_in_paragraph(self):
        errors, _ = crs.check(GOOD.replace("不做候補與金流。", "其餘如上。"))
        self.assertTrue(any("如上" in e for e in errors), errors)

    def test_warnings_for_bold_and_source_tag(self):
        text = GOOD.replace("名額 **20** 人，只收", "名額 20 人，只收").replace("（Ⅲ）", "")
        errors, warnings = crs.check(text)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 2, warnings)

    def test_every_template_placeholder_is_caught(self):
        # 審查 5：模板最長的佔位超過 40 字，留在卡片裡也要被抓到
        holders = set(crs.PLACEHOLDER.findall(template_block()))
        self.assertTrue(any(len(h) > 40 for h in holders))
        for h in holders:
            if h.startswith("<workshop") or h == "<YYYY-MM-DD>":
                continue  # 這兩個放進 frontmatter 會先觸發 domain／date 錯誤
            text = GOOD.replace("為社區讀書會做", h + "為社區讀書會做")
            errors, _ = crs.check(text)
            self.assertTrue(any("佔位" in e for e in errors), h)

    def test_utf8_bom(self):
        # 審查 6
        self.assertEqual(crs.check("﻿" + GOOD)[0], [])
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "bom.md"
            f.write_bytes(GOOD.encode("utf-8-sig"))
            self.assertEqual(run_cli(str(f)).returncode, 0)

    def test_hash_inside_value_kept(self):
        # 審查 7
        fm = crs.parse_frontmatter(["task: 第 #3 場讀書會", "status: draft # 註解"])
        self.assertEqual(fm["task"], "第 #3 場讀書會")
        self.assertEqual(fm["status"], "draft")

    def test_html_tags_not_placeholders(self):
        # 審查 8
        text = GOOD.replace("不做候補與金流。", "不做候補<br>與<span class=\"x\">金流</span>。")
        self.assertEqual(crs.check(text)[0], [])
        errors, _ = crs.check(GOOD.replace("不做候補與金流。", "<lite|full>"))
        self.assertTrue(any("佔位" in e for e in errors))

    def test_section_name_exact(self):
        # 審查 9
        errors, _ = crs.check(GOOD.replace("## 已確認", "## 尚未已確認"))
        self.assertIn("缺少或空白的段落：## 已確認", errors)
        emoji = GOOD.replace("## 已確認", "## ✅ 已確認")
        self.assertEqual(crs.check(emoji)[0], [])

    def test_body_limit_documented(self):
        # 審查 10：文件與程式的上限一致
        doc = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(f"最多 {crs.MAX_BODY_LINES} 行", doc)

    def test_expect_status(self):
        errors, _ = crs.check(GOOD, expect_status="confirmed")
        self.assertTrue(any("draft" in e for e in errors), errors)
        confirmed = GOOD.replace("status: draft", "status: confirmed")
        self.assertEqual(crs.check(confirmed, expect_status="confirmed")[0], [])


class CliTests(unittest.TestCase):
    def test_help(self):
        p = run_cli("--help")
        self.assertEqual(p.returncode, 0)
        self.assertIn("--expect-status", p.stdout)

    def test_file_and_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "RDQ-spec-test-20261201.md"
            f.write_text(GOOD, encoding="utf-8")
            p = run_cli(str(f))
            self.assertEqual(p.returncode, 0, p.stdout)
            self.assertIn("RESULT ok errors=0 warnings=0", p.stdout)
            p = run_cli(str(f), "--expect-status", "confirmed")
            self.assertEqual(p.returncode, 1)
            self.assertIn("RESULT fail", p.stdout)
        p = run_cli("-", stdin=GOOD)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_missing_file_exit_2(self):
        p = run_cli("/nonexistent/card.md")
        self.assertEqual(p.returncode, 2)

    def test_template_cli_fails(self):
        p = run_cli("-", stdin=template_block())
        self.assertEqual(p.returncode, 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_CHECK_RDQ_SPEC_PY_48D45C3564

# brainstorm/tests/test_fix7.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/tests/test_fix7.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/tests/test_fix7.py" <<'AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_FIX7_PY_F18D0ACC22'
#!/usr/bin/env python3
"""第三輪複驗（2027-01-02）的修正：A1 檔名不拆開；A3 放行理由；B9 放行訊息的行號是檔案的行號。"""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_rdq_spec.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("check_rdq_spec_fix7", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

BODY = "<p>我們用 AI 做圖，共 3 堂課，第 3 章的內容很多。</p>" * 12


class Cards(unittest.TestCase):
    def test_file_names_are_left_alone_and_numbering_is_still_reported(self):
        card = "---\ntask: x\n---\n請看 附件2.pdf 與 圖3.png，放在 素材/第3週/圖1.png。\n1.AI工具\n"
        fixed, count = mod.fix_spaces(card)
        self.assertEqual(count, 1)
        self.assertEqual(fixed, card.replace("1.AI工具", "1.AI 工具"))

    def test_a_placeholder_reason_is_not_an_allowance(self):
        for reason in ("x", "TODO", "ok", "同上", "待補", "n/a", "asdf"):
            with self.subTest(reason=reason):
                fine, wrong = mod.spacing_allowances([("iPhone15發表會", reason)])
                self.assertEqual(fine, [])
                self.assertEqual(len(wrong), 1)

    def test_the_line_number_is_the_file_s(self):
        card = "---\na: 1\nb: 2\nc: 3\n---\n第一行\n配合 iPhone15發表會\n"
        _, warnings = mod.check(card, None, [("iPhone15發表會", "活動的正式名稱")])
        self.assertTrue(any("放行 1 處（檔案第 7 行）" in item for item in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_FIX7_PY_F18D0ACC22

# brainstorm/tests/test_spacing_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/tests/test_spacing_core.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/tests/test_spacing_core.py" <<'AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_SPACING_CORE_PY_CD0A062751'
#!/usr/bin/env python3
"""中英空白共用核心：和其他技能同一張案例表、同一段核心（用雜湊核對）、長而沒有空白的輸入不會卡住。

這個檔由同一份樣板產生，每個帶 spacing-core 的技能各有一份；案例表或核心要改時，每一份一起改。
"""
import hashlib
import importlib.util
import json
import sys
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_rdq_spec.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("spacing_core_under_test_brainstorm", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

TEXT_CORE_SHA256 = "1b5c10573b10f9582c5a576b1ea31532f7fccfc85e58bdafefb91d4e1ac786a3"
HTML_CORE_SHA256 = "95d35d83d0ab067674bfcb09ef1e1f8f10c85c4505a212fd6e8e4c2c4fcd019b"
HAS_HTML = False
# [輸入, 該列出的片段, 補好空白的結果]
TEXT_CASES = json.loads(r'''[
[
"我們用AI做圖",
[
"我們用AI做圖"
],
"我們用 AI 做圖"
],
[
"Claude很好用",
[
"Claude很好用"
],
"Claude 很好用"
],
[
"第3章",
[
"第3章"
],
"第 3 章"
],
[
"共3堂課",
[
"共3堂課"
],
"共 3 堂課"
],
[
"我們用 AI 做圖，第 3 章",
[],
"我們用 AI 做圖，第 3 章"
],
[
"用3D列印",
[
"用3D列印"
],
"用 3D 列印"
],
[
"買A4紙",
[
"買A4紙"
],
"買 A4 紙"
],
[
"看1080p影片",
[
"看1080p影片"
],
"看 1080p 影片"
],
[
"これはAIです",
[],
"これはAIです"
],
[
"報名到3/31止，1/15開課，24/7客服",
[
"報名到3/31止",
"1/15開課",
"24/7客服"
],
"報名到 3/31 止，1/15 開課，24/7 客服"
],
[
"有3/4的人用AI/ML工具",
[
"有3/4的人用AI",
"/ML工具"
],
"有 3/4 的人用 AI/ML 工具"
],
[
"2027/1/2開課",
[
"27/1/2開課"
],
"2027/1/2 開課"
],
[
"下午3:30開始",
[
"下午3",
"30開始"
],
"下午 3:30 開始"
],
[
"時速60km/h的車",
[
"時速60km/h的"
],
"時速 60km/h 的車"
],
[
"#AI工具用AI做圖第3章都沒空白",
[],
"#AI工具用AI做圖第3章都沒空白"
],
[
"#AI工具 很好用",
[],
"#AI工具 很好用"
],
[
"排名#1的AI工具用AI做圖",
[
"排名#1的AI工具用AI做"
],
"排名#1 的 AI 工具用 AI 做圖"
],
[
"追蹤@arry老師用AI",
[
"老師用AI"
],
"追蹤@arry老師用 AI"
],
[
"原價$3000的AI課，早鳥$2000起",
[
"價$3000的AI課",
"鳥$2000起"
],
"原價$3000 的 AI 課，早鳥$2000 起"
],
[
"$x^2+1$是算式",
[],
"$x^2+1$是算式"
],
[
"用\\(x_1\\)算",
[],
"用\\(x_1\\)算"
],
[
"請到example.com報名",
[],
"請到example.com報名"
],
[
"請到www.example.com報名",
[],
"請到www.example.com報名"
],
[
"到https://example.com/a?b=1報名",
[],
"到https://example.com/a?b=1報名"
],
[
"寄到amy@example.com就好",
[],
"寄到amy@example.com就好"
],
[
"放在scripts/run.py裡面",
[],
"放在scripts/run.py裡面"
],
[
"放在drive/quotes/底下",
[],
"放在drive/quotes/底下"
],
[
"放在~/Documents/a.txt裡",
[],
"放在~/Documents/a.txt裡"
],
[
"在knowledge/REPOS裡",
[
"在knowledge",
"/REPOS裡"
],
"在 knowledge/REPOS 裡"
],
[
"看report.md裡",
[],
"看report.md裡"
],
[
"看報告v2.md裡",
[],
"看報告v2.md裡"
],
[
"放在第3章.md裡",
[],
"放在第3章.md裡"
],
[
"在.env裡",
[],
"在.env裡"
],
[
"用Node.js寫",
[],
"用Node.js寫"
],
[
"他說「用AI做圖」很快",
[],
"他說「用AI做圖」很快"
],
[
"他說『用AI做圖』很快",
[],
"他說『用AI做圖』很快"
],
[
"他說\"用AI做圖\"很快",
[
"他說\"用AI做圖\"很快"
],
"他說\"用 AI 做圖\"很快"
],
[
"他說“用AI做圖”很快",
[
"他說“用AI做圖”很快"
],
"他說“用 AI 做圖”很快"
],
[
"用**Zoom**上課",
[
"用**Zoom**上"
],
"用 **Zoom** 上課"
],
[
"先用**GTD**整理",
[
"先用**GTD**整"
],
"先用 **GTD** 整理"
],
[
"`用AI`做圖",
[],
"`用AI`做圖"
],
[
"{{name}}好，{title}好",
[],
"{{name}}好，{title}好"
],
[
"〔？用AI〕聽不清",
[],
"〔？用AI〕聽不清"
],
[
"<!-- 用AI -->好",
[],
"<!-- 用AI -->好"
],
[
"> 對方說用AI做圖\n我回用AI做圖",
[
"我回用AI做圖"
],
"> 對方說用AI做圖\n我回用 AI 做圖"
],
[
"```\n用AI\n```\n外面用AI",
[
"外面用AI"
],
"```\n用AI\n```\n外面用 AI"
],
[
"費用是１，２００元",
[
"費用是１",
"２００元"
],
"費用是 １，２００ 元"
],
[
"我們用ＡＩ做圖",
[
"我們用ＡＩ做圖"
],
"我們用 ＡＩ 做圖"
],
[
"第３章",
[
"第３章"
],
"第 ３ 章"
],
[
"我們用\nAI做圖",
[
"AI做圖"
],
"我們用\nAI 做圖"
],
[
"第一行\n第二行用AI",
[
"第二行用AI"
],
"第一行\n第二行用 AI"
],
[
"<https://example.com/第3章>",
[],
"<https://example.com/第3章>"
],
[
"看 https://example.com/第3章 的說明",
[],
"看 https://example.com/第3章 的說明"
],
[
"(https://example.com/a)用AI",
[
"用AI"
],
"(https://example.com/a)用 AI"
],
[
"https://zh.example.org/wiki/AI_(第3版)",
[],
"https://zh.example.org/wiki/AI_(第3版)"
],
[
"www.example.com/第3章",
[],
"www.example.com/第3章"
],
[
"example.com/第3章",
[],
"example.com/第3章"
],
[
"![圖](../素材/第3週/)",
[],
"![圖](../素材/第3週/)"
],
[
"[說明](第3章/筆記.md)",
[],
"[說明](第3章/筆記.md)"
],
[
"[[第3章筆記]]",
[],
"[[第3章筆記]]"
],
[
"[[筆記#第3節|看這裡]]",
[],
"[[筆記#第3節|看這裡]]"
],
[
"#第3週",
[],
"#第3週"
],
[
"#AI工具 很好用，用AI做圖",
[
"用AI做圖"
],
"#AI工具 很好用，用 AI 做圖"
],
[
"加上#AI標籤",
[],
"加上#AI標籤"
],
[
"看#第3週的筆記 ，用AI",
[
"用AI"
],
"看#第3週的筆記 ，用 AI"
],
[
"請 @王小明3號 看",
[],
"請 @王小明3號 看"
],
[
"C#很好用，寄 a@b.com用AI",
[
"用AI"
],
"C#很好用，寄 a@b.com用 AI"
],
[
"色碼#4AB897很亮，#E27F2E也亮",
[],
"色碼#4AB897很亮，#E27F2E也亮"
],
[
"排名#123的工具",
[
"排名#123的工具"
],
"排名#123 的工具"
],
[
"~/Documents/第3章/a.txt",
[],
"~/Documents/第3章/a.txt"
],
[
"請看 ./第3章/筆記 這份",
[],
"請看 ./第3章/筆記 這份"
],
[
"../素材/第3週/",
[],
"../素材/第3週/"
],
[
"看 /素材/第3週/ 裡",
[],
"看 /素材/第3週/ 裡"
],
[
"scripts/第3章/run.py裡",
[],
"scripts/第3章/run.py裡"
],
[
"docs/第3章.md裡面",
[],
"docs/第3章.md裡面"
],
[
"放在drive/quotes/底下用AI",
[
"底下用AI"
],
"放在drive/quotes/底下用 AI"
],
[
"在/usr/local/第3章/裡用AI",
[
"裡用AI"
],
"在/usr/local/第3章/裡用 AI"
],
[
"看<span title=\"第3章\">這裡</span>用AI",
[
"用AI"
],
"看<span title=\"第3章\">這裡</span>用 AI"
],
[
"A / B測試",
[
"B測試"
],
"A / B 測試"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"1.AI工具很好用",
[
"1.AI工具很好用"
],
"1.AI 工具很好用"
],
[
"2.GPT很強",
[
"2.GPT很強"
],
"2.GPT 很強"
],
[
"Mr.Wang說好",
[
"r.Wang說好"
],
"Mr.Wang 說好"
],
[
"用pull/push模式",
[
"用pull/push模"
],
"用 pull/push 模式"
],
[
"用input/output裝置",
[
"用input/output裝"
],
"用 input/output 裝置"
],
[
"排名#1的工具",
[
"排名#1的工具"
],
"排名#1 的工具"
],
[
"用[Claude](https://claude.ai)做圖",
[
"用[Claude"
],
"用 [Claude](https://claude.ai) 做圖"
],
[
"用**[Claude](https://claude.ai)**做圖",
[
"用**[Claude"
],
"用 **[Claude](https://claude.ai)** 做圖"
],
[
"參考[1]的做法",
[],
"參考[1]的做法"
],
[
"我們公司用AI寫.NET程式",
[
"我們公司用AI寫.NET程"
],
"我們公司用 AI 寫.NET 程式"
],
[
"vs.AI的差別",
[
"vs.AI的差別"
],
"vs.AI 的差別"
],
[
"讀README.MD裡",
[],
"讀README.MD裡"
],
[
"第一段用AI\n```\n第二段用AI做圖",
[
"第一段用AI",
"第二段用AI做圖"
],
"第一段用 AI\n```\n第二段用 AI 做圖"
],
[
"```\n用AI\n```\n中間用AI\n```\n後面用AI",
[
"中間用AI",
"後面用AI"
],
"```\n用AI\n```\n中間用 AI\n```\n後面用 AI"
],
[
"開啟 圖3.png 看",
[],
"開啟 圖3.png 看"
],
[
"附件2.pdf請查收",
[],
"附件2.pdf請查收"
],
[
"會議3.m4a",
[],
"會議3.m4a"
],
[
"錄音001.wav",
[],
"錄音001.wav"
],
[
"報告2027.pdf",
[],
"報告2027.pdf"
],
[
"表1.csv",
[],
"表1.csv"
],
[
"照片3.JPG在這",
[],
"照片3.JPG在這"
],
[
"放在 素材/第3週/圖1.png 這裡",
[],
"放在 素材/第3週/圖1.png 這裡"
],
[
"素材/第3週/img/圖1.png",
[],
"素材/第3週/img/圖1.png"
],
[
"第3章/",
[],
"第3章/"
],
[
"素材/第3週/ 裡面",
[],
"素材/第3週/ 裡面"
],
[
"花3/4的時間讀圖3.png",
[
"花3/4的時間讀"
],
"花 3/4 的時間讀圖3.png"
],
[
"用AI/ML工具看表1.csv",
[
"用AI/ML工具"
],
"用 AI/ML 工具看表1.csv"
],
[
"第1.AI工具",
[
"第1.AI工具"
],
"第 1.AI 工具"
],
[
"步驟1.open設定",
[
"步驟1.open設"
],
"步驟 1.open 設定"
],
[
"1.mp4是影片",
[
"1.mp4是影片"
],
"1.mp4 是影片"
],
[
"共3.5小時",
[
"共3.5小時"
],
"共 3.5 小時"
],
[
"版本1.2.3已發布",
[
"版本1.2.3已發"
],
"版本 1.2.3 已發布"
],
[
"素材/第3週",
[
"素材/第3週"
],
"素材/第 3 週"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"@帳號看更多AI工具",
[
"@帳號看更多AI工具"
],
"@帳號看更多 AI 工具"
],
[
"追蹤 @arry看更多AI工具",
[
"看更多AI工具"
],
"追蹤 @arry看更多 AI 工具"
],
[
"請 @王小明3號 看第3章",
[
"看第3章"
],
"請 @王小明3號 看第 3 章"
],
[
"@org/repo用AI",
[
"用AI"
],
"@org/repo用 AI"
],
[
"網址是https://example.com我們來看第3章",
[
"我們來看第3章"
],
"網址是https://example.com我們來看第 3 章"
],
[
"到www.example.com報名第3梯",
[
"報名第3梯"
],
"到www.example.com報名第 3 梯"
],
[
"網址是https://example.com/我們來看第3章",
[],
"網址是https://example.com/我們來看第3章"
],
[
"步驟[a](打開Claude)做圖用AI",
[
"步驟[a](打開",
"de)做圖用AI"
],
"步驟 [a](打開Claude) 做圖用 AI"
]
]''')
# [輸入, [[行號, 片段]], 補好空白的結果, 沒關上的略過元素]
HTML_CASES = json.loads(r'''[]''')
# 長而沒有空白的輸入：以前會平方級變慢的樣式
LONG_TEXT = ["a", "中", "a.", "_", "{", "\\(", "中a", "「", "$", "#a", "a@", "中.md", "a*中", "/",
             "[a](", " #中a", "../中a/", "www.a(中", "[中](a)b", "\n```"]
LONG_HTML = ["<a ", "<a \"", "<li>x", "<b>", "<", "&#x41;", "<p class=\"a b\" data-x>中a",
             "<span class=\"n\">1</span>中", "<b>中</b>a"]
LIMITS = ((50_000, 0.2), (2_000_000, 2.0))
# 這個技能自己的入口（整支檢查實際會呼叫的那一個）也要一樣快
ENTRIES = {"missing_spaces": (mod.missing_spaces, "{}"), "fix_spaces": (mod.fix_spaces, "---\\ntask: x\\n---\\n{}"), "check": (mod.check, "---\\nrdq_version: 1\\n---\\n## 一句話任務\\n{}")}


def block(name):
    source = SCRIPT.read_text(encoding="utf-8")
    begin, end = f"# ==== spacing-core:{name} begin ====", f"# ==== spacing-core:{name} end ===="
    return source[source.index(begin):source.index(end) + len(end)]


def fastest(call, arg, limit, tries=3):
    """用掉的處理器時間（不受同時在跑的其他測試影響）；第一次就在限制內就不重跑。"""
    best = None
    for _ in range(tries):
        started = time.process_time()
        call(arg)
        spent = time.process_time() - started
        best = spent if best is None else min(best, spent)
        if best < limit:
            break
    return best


class SameCore(unittest.TestCase):
    def test_the_text_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("text").encode("utf-8")).hexdigest(), TEXT_CORE_SHA256,
                         "spacing-core:text 和其他技能不同了；要改就每一份一起改，並更新每一份測試的雜湊")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_the_html_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("html").encode("utf-8")).hexdigest(), HTML_CORE_SHA256)


class SameAnswers(unittest.TestCase):
    def test_text_cases(self):
        for text, pieces, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], pieces)
                self.assertEqual(mod.spacing_fix(text)[0], fixed)
                self.assertEqual(mod.spacing_gaps(fixed), [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), text.replace(" ", ""), "只能多出半形空白")

    def test_the_fix_count_is_the_number_of_spaces_added(self):
        for text, _, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_fix(text)[1], len(fixed) - len(text))

    def test_full_width_pieces_are_quoted_as_written(self):
        self.assertEqual([piece for _, piece in mod.spacing_gaps("共３堂ＡＩ課")], ["共３堂ＡＩ課"])

    def test_the_offset_is_where_the_gap_is(self):
        text = "第一行沒事\n第二行沒事\n第三行有第3章"
        offsets = [offset for offset, _ in mod.spacing_gaps(text)]
        self.assertEqual(mod.spacing_lines(text, offsets), [3])

    def test_an_allowed_piece_is_left_alone(self):
        text = "我們用AI做圖，第3章"
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text, (), ["用AI做"])], ["第3章"])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI做"])[0], "我們用AI做圖，第 3 章")

    def test_an_allowance_needs_a_piece_and_a_reason(self):
        fine, wrong = mod.spacing_allowances([("iPhone15發表會", "活動正式名稱"), ("用AI", ""), ("用AI", "  "), ("", "理由")])
        self.assertEqual(fine, ["iPhone15發表會"])
        self.assertEqual(len(wrong), 3)

    def test_a_piece_with_no_gap_of_its_own_is_not_an_allowance(self):
        fine, wrong = mod.spacing_allowances([("AI", "英文縮寫照寫"), ("3", "數字照原樣"), ("用AI", "使用者的原話")])
        self.assertEqual(fine, ["用AI"])
        self.assertEqual(len(wrong), 2)
        self.assertIn("太短", wrong[0])

    def test_an_allowance_reason_has_to_say_something(self):
        # A3：理由至少 4 個字，佔位詞不算
        for reason in ("x", "ok", "TODO", "n/a", "N/A", "同上", "asdf", "待補", "TODO: 之後補", "品名", "aaaa", "。。。。", "ＯＫ"):
            with self.subTest(reason=reason):
                self.assertTrue(mod.spacing_reason_gap(reason))
                fine, wrong = mod.spacing_allowances([("iPhone15發表會", reason)])
                self.assertEqual((fine, len(wrong)), ([], 1))
        for reason in ("產品正式名稱", "brand name", "使用者的原話", "客戶指定寫法"):
            with self.subTest(reason=reason):
                self.assertEqual(mod.spacing_reason_gap(reason), "")

    def test_an_allowed_piece_does_not_reach_into_a_longer_word(self):
        # B9：放行「3堂」不連「13堂」一起放
        self.assertEqual(mod.spacing_fix("3堂和13堂共3堂", (), ["3堂"])[0], "3堂和 13 堂共 3堂")
        self.assertEqual(mod.spacing_fix("我們用AI做圖用AIX", (), ["用AI"])[0], "我們用AI 做圖用 AIX")

    def test_a_chinese_name_with_a_number_is_still_a_file_name(self):
        # A1：圖3.png 不拆開、不報；1.AI 這種編號照報
        for text in ("開啟 圖3.png 看", "附件2.pdf請查收", "會議3.m4a", "錄音001.wav", "放在 素材/第3週/圖1.png 這裡", "報告v2.md", "第3章.md"):
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_gaps(text), [])
                self.assertEqual(mod.spacing_fix(text), (text, 0))
        self.assertEqual(mod.spacing_fix("1.AI工具")[0], "1.AI 工具")
        self.assertEqual(mod.spacing_fix("第1.AI工具")[0], "第 1.AI 工具")
        self.assertEqual(mod.spacing_fix("步驟1.open設定")[0], "步驟 1.open 設定")

    def test_the_sentence_after_a_handle_or_a_host_is_still_checked(self):
        self.assertEqual(mod.spacing_fix("@帳號看更多AI工具")[0], "@帳號看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("追蹤 @arry看更多AI工具")[0], "追蹤 @arry看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("網址是https://example.com我們來看第3章")[0], "網址是https://example.com我們來看第 3 章")
        self.assertEqual(mod.spacing_fix("請 @王小明3號 看 https://example.com/第3章/筆記"), ("請 @王小明3號 看 https://example.com/第3章/筆記", 0))

    def test_an_allowance_only_covers_the_gaps_inside_it_and_says_where(self):
        text = "我們用AI做圖\n第二行也用AI做圖，13頁"
        used = []
        self.assertEqual(len(mod.spacing_gaps(text, (), ["用AI"], used)), 3, "片段邊上的「I做」與別處的「13頁」照報")
        self.assertEqual(used, [(0, 1), (0, 2)])
        self.assertEqual(mod.spacing_allowed(["用AI", "第3章"], used), [("用AI", 2, "第 1、2 行"), ("第3章", 0, "")])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI"])[0], "我們用AI 做圖\n第二行也用AI 做圖，13 頁")

    def test_a_lone_fence_is_not_code_and_is_pointed_out(self):
        text = "第一段\n```\n第二段用AI"
        self.assertEqual(mod.spacing_lone_fence(text), 2)
        self.assertEqual(mod.spacing_lone_fence("```\n用AI\n```\n好"), 0)
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], ["第二段用AI"])

    def test_the_list_stops_at_the_limit_and_says_how_many_more(self):
        spots = [f"「第{n}章」" for n in range(mod.SP_SHOWN + 5)]
        listed = mod.spacing_listed(spots)
        self.assertIn(spots[mod.SP_SHOWN - 1], listed)
        self.assertNotIn(spots[mod.SP_SHOWN], listed)
        self.assertTrue(listed.endswith("還有 5 處"))
        self.assertNotIn("還有", mod.spacing_listed(spots[:mod.SP_SHOWN]))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_cases(self):
        for source, gaps, fixed, unclosed in HTML_CASES:
            with self.subTest(source=source):
                found, cuts, left_open = mod.spacing_html_scan(source)
                self.assertEqual([list(gap) for gap in found], gaps)
                self.assertEqual(list(left_open) if left_open else None, unclosed)
                self.assertEqual(mod.spacing_html_fix(source), (fixed, len(cuts)))
                self.assertEqual(mod.spacing_html_scan(fixed)[0], [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), source.replace(" ", ""), "只能多出半形空白")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_fix_only_touches_text_nodes(self):
        source = ('<p class="用AI" title="第3章" data-x=用AI>我們用<b class="k">AI</b>做圖<code>用AI</code>'
                  '<script>var s = "用AI";</script><style>.a::after{content:"第3章"}</style><!-- 用AI --></p>')
        fixed, count = mod.spacing_html_fix(source)
        self.assertEqual(count, 2)
        self.assertEqual(fixed, source.replace('我們用<b class="k">AI</b>做圖', '我們用 <b class="k">AI</b> 做圖'))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_elements_marked_as_not_checked_are_listed(self):
        # A3：data-verbatim、data-spacing-ignore 要留痕跡（幾個、在第幾行）
        note, blocked = mod.spacing_html_marks('<p>第一行</p>\n<p data-spacing-ignore="x">共3堂</p>\n<h1 data-verbatim>用AI做圖卡</h1>\n'
                                               '<p data-verbatim="false">好</p><blockquote>引文</blockquote><span aria-hidden="true">x</span>')
        self.assertEqual(blocked, [])
        self.assertIn("有 2 個元素", note)
        self.assertIn("第 2 行 <p data-spacing-ignore>（3 個字）", note)
        self.assertIn("第 3 行 <h1 data-verbatim>（6 個字）", note)
        self.assertEqual(mod.spacing_html_marks("<p>我們用 AI 做圖</p>"), ("", []))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_marking_the_whole_page_as_not_checked_is_refused(self):
        body = "<p>我們用AI做圖，共3堂課，第3章的內容很多。</p>" * 12
        for page in ("<html><body data-spacing-ignore>" + body + "</body></html>", '<body data-verbatim="x">' + body + "</body>",
                     '<html data-verbatim><body>' + body, '<body class="verbatim">' + body + "</body>", "<body><main data-verbatim><p>共3堂</p></main></body>",
                     '<body><div class="wrap" data-spacing-ignore>' + body + "</div><p>頁尾</p></body>"):
            with self.subTest(page=page[:40]):
                self.assertEqual(len(mod.spacing_html_marks(page)[1]), 1)
        # 一小段照抄的區塊不算整頁
        self.assertEqual(mod.spacing_html_marks("<body><div data-verbatim>使用者的原話用AI</div>" + body + "</body>")[1], [])

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_allowance(self):
        used = []
        self.assertEqual(mod.spacing_html_scan("<p>第一行</p>\n<p>我們用<b>AI</b>做圖，第3章</p>", ["用AI做"], used)[0], [(2, "第3章")])
        self.assertEqual(used, [(0, 2)], "一次出現放掉兩個交界，只算一處")


class LongLines(unittest.TestCase):
    def check(self, call, samples, wrap="{}"):
        for size, limit in LIMITS:
            for unit in samples:
                text = wrap.format((unit * (size // len(unit) + 1))[:size])
                with self.subTest(size=size, unit=unit):
                    self.assertLess(fastest(call, text, limit), limit)

    def test_text_core(self):
        self.check(mod.spacing_gaps, LONG_TEXT)
        self.check(mod.spacing_fix, LONG_TEXT)

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_core(self):
        self.check(mod.spacing_html_scan, LONG_TEXT, "<p>{}</p>")
        self.check(mod.spacing_html_scan, LONG_HTML)

    def test_this_skill_s_own_entry(self):
        for name, (call, wrap) in ENTRIES.items():
            with self.subTest(entry=name):
                self.check(call, LONG_TEXT, wrap)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_SPACING_CORE_PY_CD0A062751

# brainstorm/tests/test_visual_companion.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/brainstorm/tests/test_visual_companion.py")"
cat > "{{SYNC_ROOT}}/skills/brainstorm/tests/test_visual_companion.py" <<'AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_VISUAL_COMPANION_PY_9B4E03AE02'
"""visual_companion.py 的測試。執行：cd skills/brainstorm && python3 -m unittest discover -s tests"""
import contextlib
import errno
import io
import json
import os
import re
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "visual_companion.py"
sys.path.insert(0, str(SCRIPT.parent))
import visual_companion as vc  # noqa: E402


def run_cli(*args, stdin=None, check=True):
    p = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                       input=stdin, timeout=30)
    if check and p.returncode != 0:
        raise AssertionError(f"exit {p.returncode}: {p.stdout}\n{p.stderr}")
    return p


def http(method, url, headers=None, data=None):
    req = urllib.request.Request(url, method=method, headers=headers or {}, data=data)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        with e:
            return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def raw_request(port, request_bytes):
    """送原始位元組請求；連線被切時回 (None, b"")。"""
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(request_bytes)
        buf = b""
        try:
            while chunk := s.recv(65536):
                buf += chunk
        except ConnectionResetError:
            pass
    if not buf:
        return None, buf
    return int(buf.split(b" ", 2)[1]), buf


def raw_get(port, path, host=None, cookie=None):
    """不經 urllib 正規化路徑，直接送原始請求列（測路徑穿越）。"""
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        lines = [f"GET {path} HTTP/1.1", f"Host: {host or f'127.0.0.1:{port}'}", "Connection: close"]
        if cookie:
            lines.append(f"Cookie: {cookie}")
        s.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        buf = b""
        while chunk := s.recv(65536):
            buf += chunk
    return int(buf.split(b" ", 2)[1]), buf


class PureFunctionTests(unittest.TestCase):
    def test_markdown_escapes_html_and_keeps_sketch(self):
        out = vc.markdown_to_html("# 標題\n\n<script>x</script>\n\n```\n+--+\n|<>|\n```\n- **重點** `code`")
        self.assertIn("<h2>標題</h2>", out)
        self.assertNotIn("<script>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn('<pre class="sketch">+--+\n|&lt;&gt;|</pre>', out)
        self.assertIn("<li><strong>重點</strong> <code>code</code></li>", out)

    def test_options_render_side_by_side_with_pick_buttons(self):
        out = vc.options_to_html({"question": "哪個好？", "options": [
            {"id": "a", "title": "單欄", "pros": ["好讀"], "cons": ["空白多"]},
            {"id": "b", "title": "<b>雙欄</b>", "sketch": "|a|b|"}]})
        self.assertEqual(out.count('class="option"'), 2)
        self.assertEqual(out.count("選這個"), 2)
        self.assertIn('data-choice="b"', out)
        self.assertIn("&lt;b&gt;雙欄&lt;/b&gt;", out)
        self.assertIn("代價", out)

    def test_options_validation(self):
        with self.assertRaises(ValueError):
            vc.options_to_html({"options": []})
        with self.assertRaises(ValueError):
            vc.options_to_html({"options": [{"id": "a", "title": "x"}, {"id": "a", "title": "y"}]})
        with self.assertRaises(ValueError):
            vc.options_to_html({"options": [{"id": "a b\"", "title": "x"}]})
        with self.assertRaises(ValueError):
            vc.options_to_html({"options": [{"id": "a"}]})

    def test_full_document_reduced_to_body(self):
        self.assertEqual(vc.extract_fragment("<!DOCTYPE html><html><body><p>x</p></body></html>"), "<p>x</p>")
        self.assertEqual(vc.extract_fragment("<p>y</p>"), "<p>y</p>")

    def test_slugify(self):
        self.assertEqual(vc.slugify("Layout Options!"), "layout-options")
        self.assertEqual(vc.slugify("版面比較"), "screen")

    def test_pid_alive_treats_eperm_as_alive(self):
        with mock.patch("os.kill", side_effect=PermissionError(errno.EPERM, "denied")):
            self.assertTrue(vc.pid_alive(1))
        with mock.patch("os.kill", side_effect=ProcessLookupError(errno.ESRCH, "gone")):
            self.assertFalse(vc.pid_alive(999999))
        self.assertFalse(vc.pid_alive(None))
        self.assertTrue(vc.pid_alive(os.getpid()))


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)  # 測試自己建立的暫存

    def test_relative_dir_becomes_absolute(self):
        old = os.getcwd()
        try:
            os.chdir(self.tmp)
            s = vc.Session("rel/session")
            self.assertTrue(s.root.is_absolute())
            self.assertEqual(os.path.realpath(s.root), os.path.realpath(self.tmp / "rel" / "session"))
        finally:
            os.chdir(old)

    def test_list_screens_ignores_dotfiles_resource_forks_and_symlinks(self):
        s = vc.Session(self.tmp / "s")
        s.ensure()
        (s.screens / "0001-a.html").write_text("a")
        (s.screens / "._0002-b.html").write_text("fork")
        (s.screens / ".0003-c.html.tmp").write_text("tmp")
        (s.screens / "notes.html").write_text("x")
        (s.screens / "0004-link.html").symlink_to(s.screens / "0001-a.html")
        self.assertEqual([p.name for p in s.list_screens()], ["0001-a.html"])

    def test_key_and_state_are_owner_only_and_gitignored(self):
        s = vc.Session(self.tmp / "s")
        s.ensure()
        key = s.load_or_create_key()
        self.assertGreaterEqual(len(key), 20)
        self.assertEqual(stat.S_IMODE(s.key_file.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(s.state.stat().st_mode), 0o700)
        self.assertIn("key", (s.state / ".gitignore").read_text())
        self.assertEqual(s.load_or_create_key(), key)  # 重啟沿用同一把

    def test_server_binds_loopback_only(self):
        s = vc.Session(self.tmp / "s")
        s.ensure()
        srv = vc.CompanionServer(s, "k" * 24, 0, 60)
        try:
            self.assertEqual(srv.server_address[0], "127.0.0.1")
            self.assertTrue(srv.url().startswith(f"http://127.0.0.1:{srv.port}/?key="))
        finally:
            srv.server_close()


class ActivityTests(unittest.TestCase):
    """哪些請求算活動（重設閒置計時）：只有 push、POST 回饋、載入 /；輪詢與 health 不算。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-act-"))
        self.s = vc.Session(self.tmp / "s")
        self.s.ensure()
        (self.s.screens / "0001-a.html").write_text("x")
        self.key = "k" * 24
        self.srv = vc.CompanionServer(self.s, self.key, 0, 3600)
        self.t = threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        self.t.start()
        self.base = f"http://127.0.0.1:{self.srv.port}"
        self.k = {"X-Companion-Key": self.key}

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_polling_and_health_do_not_reset_idle_timer(self):
        self.srv.last_activity = 1.0
        for _ in range(3):
            self.assertEqual(http("GET", self.base + "/api/current", self.k)[0], 200)
            self.assertEqual(http("GET", self.base + "/api/health")[0], 200)
            self.assertEqual(http("GET", self.base + "/screen/0001-a.html", self.k)[0], 200)
        self.assertEqual(self.srv.last_activity, 1.0)

    def test_page_load_and_feedback_reset_idle_timer(self):
        self.srv.last_activity = 1.0
        self.assertEqual(http("GET", self.base + "/?key=" + self.key)[0], 200)
        self.assertGreater(self.srv.last_activity, 1.0)
        self.srv.last_activity = 1.0
        st, _, _ = http("POST", self.base + "/api/feedback", {**self.k, "Content-Type": "application/json"},
                        json.dumps({"screen": "0001-a.html", "choices": ["a"]}).encode())
        self.assertEqual(st, 200)
        self.assertGreater(self.srv.last_activity, 1.0)

    def test_open_tab_polling_still_idles_out(self):
        """重現：分頁每 1.5 秒輪詢時，舊版永遠不會閒置停止。"""
        srv = vc.CompanionServer(self.s, self.key, 0, 0.6)
        t = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        t.start()
        threading.Thread(target=srv.watchdog, daemon=True).start()
        base = f"http://127.0.0.1:{srv.port}"
        os.utime(self.s.screens / "0001-a.html", (1, 1))  # 讓 push 的 mtime 不影響
        deadline = time.time() + 8
        try:
            while time.time() < deadline and srv.stop_reason is None:
                try:
                    http("GET", base + "/api/current", self.k)
                    http("GET", base + "/api/health")
                except OSError:
                    pass
                time.sleep(0.1)
            self.assertEqual(srv.stop_reason, "idle timeout")
        finally:
            t.join(timeout=5)
            srv.server_close()

    def test_non_ascii_key_or_cookie_gets_403_not_reset(self):
        port = self.srv.port
        for extra in ("X-Companion-Key: \u00e9\u00e9".encode("latin-1"),
                      f"Cookie: bvc-{port}=\u00e9t\u00e9".encode("latin-1"),
                      "X-Companion-Key: 中文".encode("utf-8")):
            req = (f"GET /api/current HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n").encode() \
                + extra + b"\r\n\r\n"
            st, _ = raw_request(port, req)
            self.assertEqual(st, 403, extra)
        st, _ = raw_request(port, (f"GET /api/current?key=%E4%B8%AD%E6%96%87 HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
                                   "Connection: close\r\n\r\n").encode())
        self.assertEqual(st, 403)

    def test_content_type_must_be_json_media_type(self):
        body = json.dumps({"screen": "0001-a.html"}).encode()
        for ctype in ("text/plain; x=application/json", "application/jsonx", "text/application/json", ""):
            st, _, _ = http("POST", self.base + "/api/feedback", {**self.k, "Content-Type": ctype}, body)
            self.assertEqual(st, 415, ctype)
        for ctype in ("application/json", "Application/JSON; charset=utf-8"):
            st, _, _ = http("POST", self.base + "/api/feedback", {**self.k, "Content-Type": ctype}, body)
            self.assertEqual(st, 200, ctype)

    def test_health_needs_no_key_but_checks_host(self):
        st, _, body = http("GET", self.base + "/api/health")
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(body)["pid"], os.getpid())
        self.assertNotIn(self.key, body)
        st, _ = raw_get(self.srv.port, "/api/health", host="evil.example:80")
        self.assertEqual(st, 403)


class _FakeHandler(vc.BaseHTTPRequestHandler):
    """假冒的埠佔用者：health 回別的 pid，並記下收到的標頭。"""
    seen: list = []
    health_pid = 1

    def log_message(self, *a):
        pass

    def _reply(self):
        type(self).seen.append((self.command, self.path, dict(self.headers)))
        body = json.dumps({"ok": True, "app": "bvc", "pid": type(self).health_pid}).encode()
        self.send_response(200)
        self.send_header("Connection", "close")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = _reply


class StopSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-stop-"))
        self.s = vc.Session(self.tmp / "s")
        self.s.ensure()
        self.key = self.s.load_or_create_key()
        self.victim = subprocess.Popen(["sleep", "60"])  # 不是本工具的行程

    def tearDown(self):
        self.victim.kill()
        self.victim.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_info(self, port, pid):
        vc.write_json_atomic(self.s.info_file, {"type": "server-started", "port": port, "pid": pid}, private=True)

    def test_stop_missing_server_json_reports_not_found(self):
        p = run_cli("stop", "--dir", str(self.tmp / "no-such-dir"), check=False)
        self.assertEqual(p.returncode, 1)
        out = json.loads(p.stdout)
        self.assertEqual(out["type"], "not-found")
        self.assertNotIn("port_released", out)
        p = run_cli("stop", "--dir", str(self.s.root), check=False)  # 資料夾在但沒 server.json
        self.assertEqual((p.returncode, json.loads(p.stdout)["type"]), (1, "not-found"))

    def test_stop_refuses_impostor_on_port(self):
        _FakeHandler.seen = []
        for health_pid in (self.victim.pid, 1):  # health pid 相符但行程不是本工具／pid 不符
            _FakeHandler.health_pid = health_pid
            fake = vc.ThreadingHTTPServer(("127.0.0.1", 0), _FakeHandler)
            threading.Thread(target=fake.serve_forever, daemon=True).start()
            try:
                self.write_info(fake.server_address[1], self.victim.pid)
                p = run_cli("stop", "--dir", str(self.s.root), check=False)
                out = json.loads(p.stdout)
                self.assertEqual((p.returncode, out["type"]), (1, "stop-failed"), health_pid)
                self.assertIsNone(self.victim.poll(), "不得結束別人的行程")
                self.assertTrue(self.s.key_file.exists())
            finally:
                fake.shutdown()
                fake.server_close()
        for method, path, headers in _FakeHandler.seen:
            self.assertNotIn("X-Companion-Key", headers)
            self.assertNotIn(self.key, json.dumps(headers))
            self.assertNotEqual(path, "/api/shutdown")

    def test_stop_does_not_signal_foreign_pid_when_port_closed(self):
        with socket.socket() as so:
            so.bind(("127.0.0.1", 0))
            closed_port = so.getsockname()[1]
        self.write_info(closed_port, self.victim.pid)
        p = run_cli("stop", "--dir", str(self.s.root), check=False)
        self.assertEqual(p.returncode, 0)
        self.assertTrue(json.loads(p.stdout)["already_stopped"])
        self.assertIsNone(self.victim.poll(), "不得對非本工具的 pid 送 SIGTERM／SIGKILL")


class CliIntegrationTests(unittest.TestCase):
    """真的啟動背景伺服器，走完 start → push → 回饋 → read → stop。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-int-"))
        self.dir = str(self.tmp / "session")
        self.info = json.loads(run_cli("start", "--dir", self.dir).stdout)
        self.port = self.info["port"]
        self.key = Path(self.dir, "state", "key").read_text().strip()
        self.base = f"http://127.0.0.1:{self.port}"
        self.k = {"X-Companion-Key": self.key}

    def tearDown(self):
        run_cli("stop", "--dir", self.dir, check=False)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def push_options(self):
        spec = {"question": "哪個版面？", "options": [
            {"id": "a", "title": "單欄", "pros": ["好讀"]},
            {"id": "b", "title": "雙欄", "sketch": "+--+--+\n|  |  |"}]}
        return json.loads(run_cli("push", "--dir", self.dir, "--title", "版面比較", "--name", "layout",
                                  "--options", "-", stdin=json.dumps(spec)).stdout)

    def post_feedback(self, body, headers=None):
        h = {"Content-Type": "application/json", **self.k, **(headers or {})}
        return http("POST", self.base + "/api/feedback", h, json.dumps(body).encode())

    def test_start_prints_loopback_url_and_private_state(self):
        self.assertEqual(self.info["type"], "server-started")
        self.assertTrue(self.info["url"].startswith(f"http://127.0.0.1:{self.port}/?key={self.key}"))
        self.assertTrue(os.path.isabs(self.info["dir"]))
        self.assertEqual(stat.S_IMODE(Path(self.dir, "state", "server.json").stat().st_mode), 0o600)
        log_file = Path(self.dir, "state", "server.log")
        if log_file.exists():
            self.assertEqual(stat.S_IMODE(log_file.stat().st_mode), 0o600)
        lsof = shutil.which("lsof")
        if lsof:
            out = subprocess.run([lsof, "-nP", f"-iTCP:{self.port}", "-sTCP:LISTEN"],
                                 capture_output=True, text=True).stdout
            self.assertIn(f"127.0.0.1:{self.port}", out)
            self.assertNotIn(f"*:{self.port}", out)

    def test_start_again_reuses_running_server(self):
        again = json.loads(run_cli("start", "--dir", self.dir).stdout)
        self.assertTrue(again.get("reused"))
        self.assertEqual(again["port"], self.port)

    def test_key_required_and_cookie_issued(self):
        st, _, _ = http("GET", self.base + "/")
        self.assertEqual(st, 403)
        st, _, _ = http("GET", self.base + "/?key=wrong")
        self.assertEqual(st, 403)
        st, headers, body = http("GET", self.info["url"])
        self.assertEqual(st, 200)
        self.assertIn("送出給 Agent", body)
        self.assertIn("HttpOnly", headers.get("Set-Cookie", ""))
        self.assertIn("SameSite=Strict", headers.get("Set-Cookie", ""))
        self.assertEqual(headers.get("X-Frame-Options"), "DENY")
        self.assertIn("connect-src 'self'", headers.get("Content-Security-Policy", ""))
        cookie = headers["Set-Cookie"].split(";")[0]
        st, _, _ = http("GET", self.base + "/api/current", {"Cookie": cookie})
        self.assertEqual(st, 200)

    def test_bad_host_header_rejected(self):
        st, _ = raw_get(self.port, f"/api/current?key={self.key}", host="evil.example:80")
        self.assertEqual(st, 403)

    def test_push_then_current_and_screen_content(self):
        pushed = self.push_options()
        self.assertEqual(pushed["screen"], "0001-layout.html")
        self.assertTrue(pushed["server_running"])
        st, _, body = http("GET", self.base + "/api/current", self.k)
        cur = json.loads(body)
        self.assertEqual((cur["id"], cur["title"], cur["comment"]), ("0001-layout.html", "版面比較", True))
        st, _, body = http("GET", self.base + "/screen/0001-layout.html", self.k)
        self.assertEqual(st, 200)
        self.assertNotIn("bvc-meta", body)
        self.assertEqual(body.count("選這個"), 2)
        second = json.loads(run_cli("push", "--dir", self.dir, "--waiting").stdout)
        self.assertEqual(second["screen"], "0002-screen.html")
        cur = json.loads(http("GET", self.base + "/api/current", self.k)[2])
        self.assertFalse(cur["comment"])

    def test_path_traversal_and_dotfiles_blocked(self):
        self.push_options()
        files = Path(self.dir, "files")
        (files / "ok.png").write_bytes(b"\x89PNG")
        (files / ".hidden.png").write_bytes(b"x")
        outside = self.tmp / "secret.png"
        outside.write_bytes(b"secret")
        (files / "link.png").symlink_to(outside)
        st, _, _ = http("GET", self.base + "/files/ok.png", self.k)
        self.assertEqual(st, 200)
        cookie = f"bvc-{self.port}={self.key}"
        for path in ("/screen/../state/key", "/screen/..%2Fstate%2Fkey", "/files/../state/key",
                     "/files/..%2F..%2Fsecret.png", "/files/.hidden.png", "/files/link.png",
                     "/screen/%2E%2E/state/server.json", "/files/", "/screen/"):
            st, buf = raw_get(self.port, path, cookie=cookie)
            self.assertEqual(st, 404, path)
            self.assertNotIn(self.key.encode(), buf, path)

    def test_feedback_roundtrip_and_read(self):
        self.push_options()
        empty = json.loads(run_cli("read", "--dir", self.dir).stdout)
        self.assertEqual(empty["count"], 0)
        st, _, _ = self.post_feedback({"screen": "0001-layout.html", "choices": ["b"],
                                       "comment": "B 好，但標題大一點", "clicks": [{"choice": "a", "at": 1}, {"choice": "b", "at": 2}]})
        self.assertEqual(st, 200)
        got = json.loads(run_cli("read", "--dir", self.dir).stdout)
        self.assertEqual(got["count"], 1)
        self.assertEqual(got["latest"]["choices"], ["b"])
        self.assertEqual(got["latest"]["comment"], "B 好，但標題大一點")
        self.assertEqual([c["choice"] for c in got["latest"]["clicks"]], ["a", "b"])
        data = json.loads(Path(self.dir, "state", "feedback.json").read_text())
        self.assertIn("0001-layout.html", data["screens"])
        run_cli("push", "--dir", self.dir, "--title", "下一題", "--markdown", "-", stdin="# 下一題\n內容")
        self.assertEqual(json.loads(run_cli("read", "--dir", self.dir).stdout)["count"], 0)
        allfb = json.loads(run_cli("read", "--dir", self.dir, "--all").stdout)
        self.assertEqual(allfb["current"], "0002-screen.html")
        self.assertEqual(len(allfb["screens"]["0001-layout.html"]), 1)

    def test_read_wait_returns_when_feedback_arrives(self):
        self.push_options()
        proc = subprocess.Popen([sys.executable, str(SCRIPT), "read", "--dir", self.dir, "--wait", "10"],
                                stdout=subprocess.PIPE, text=True)
        time.sleep(0.8)
        self.post_feedback({"screen": "0001-layout.html", "choices": ["a"], "comment": ""})
        out, _ = proc.communicate(timeout=15)
        self.assertEqual(json.loads(out)["latest"]["choices"], ["a"])

    def test_read_wait_ignores_old_feedback_and_waits_for_new(self):
        self.push_options()
        self.post_feedback({"screen": "0001-layout.html", "choices": ["a"], "comment": "舊的"})
        proc = subprocess.Popen([sys.executable, str(SCRIPT), "read", "--dir", self.dir, "--wait", "15"],
                                stdout=subprocess.PIPE, text=True)
        try:
            time.sleep(1.5)
            self.assertIsNone(proc.poll(), "已有舊回饋時不該立刻返回")
            self.post_feedback({"screen": "0001-layout.html", "choices": ["b"], "comment": "新的"})
            out, _ = proc.communicate(timeout=15)
        finally:
            if proc.poll() is None:
                proc.kill()
        got = json.loads(out)
        self.assertEqual((got["count"], got["count_before_wait"], got["new_submission"]), (2, 1, True))
        self.assertEqual(got["latest"]["comment"], "新的")

    def test_read_wait_timeout_marks_no_new_submission(self):
        self.push_options()
        self.post_feedback({"screen": "0001-layout.html", "choices": ["a"]})
        t0 = time.time()
        got = json.loads(run_cli("read", "--dir", self.dir, "--wait", "1.2").stdout)
        self.assertGreaterEqual(time.time() - t0, 1.0)
        self.assertEqual((got["count"], got["new_submission"]), (1, False))

    def test_feedback_rejections(self):
        self.push_options()
        st, _, _ = self.post_feedback({"screen": "0009-nope.html"})
        self.assertEqual(st, 400)
        st, _, _ = self.post_feedback({"screen": "../state/key"})
        self.assertEqual(st, 400)
        st, _, _ = self.post_feedback({"screen": "0001-layout.html"}, {"Origin": "http://evil.example"})
        self.assertEqual(st, 403)
        st, _, _ = http("POST", self.base + "/api/feedback", {**self.k, "Content-Type": "text/plain"}, b"{}")
        self.assertEqual(st, 415)
        st, _, _ = http("POST", self.base + "/api/feedback", {"Content-Type": "application/json"},
                        json.dumps({"screen": "0001-layout.html"}).encode())
        self.assertEqual(st, 403)
        big = json.dumps({"screen": "0001-layout.html", "comment": "x" * 70000}).encode()
        st, _, _ = http("POST", self.base + "/api/feedback", {**self.k, "Content-Type": "application/json"}, big)
        self.assertEqual(st, 413)

    def test_stop_twice_and_commands_after_stop(self):
        """stop 之後：再 stop 一次仍回報已停好（不是「--dir 打錯」）；push／read 照常、status 說停了。"""
        first = json.loads(run_cli("stop", "--dir", self.dir).stdout)
        self.assertEqual((first["type"], first["already_stopped"]), ("server-stopped", False))
        p = run_cli("stop", "--dir", self.dir, check=False)
        again = json.loads(p.stdout)
        self.assertEqual((p.returncode, again["type"], again["port"], again["port_released"], again["already_stopped"]),
                         (0, "server-stopped", self.port, True, True))
        pushed = json.loads(run_cli("push", "--dir", self.dir, "--waiting").stdout)
        self.assertEqual((pushed["type"], pushed["server_running"]), ("screen-pushed", False))
        self.assertEqual(json.loads(run_cli("read", "--dir", self.dir).stdout)["count"], 0)
        p = run_cli("status", "--dir", self.dir, check=False)
        st = json.loads(p.stdout)
        self.assertEqual((p.returncode, st["running"], st["last_stop"]["reason"]), (1, False, "stop command"))
        self.assertNotIn("type", st)

    def test_status_stop_releases_port_and_restart_reuses_port(self):
        self.assertEqual(run_cli("status", "--dir", self.dir).returncode, 0)
        stopped = json.loads(run_cli("stop", "--dir", self.dir).stdout)
        self.assertTrue(stopped["port_released"])
        self.assertFalse(vc.port_open(self.port))
        self.assertEqual(run_cli("status", "--dir", self.dir, check=False).returncode, 1)
        self.assertFalse(Path(self.dir, "state", "key").exists())
        again = json.loads(run_cli("start", "--dir", self.dir, "--port", str(self.port)).stdout)
        self.assertEqual(again["port"], self.port)
        self.key = Path(self.dir, "state", "key").read_text().strip()


def companions(folder):
    """命令列帶著這個工作階段資料夾、還活著的伺服器行程。"""
    listing = subprocess.run(["ps", "-axww", "-o", "pid=,command="], capture_output=True, text=True, check=True)
    found = []
    for line in listing.stdout.splitlines():
        pid, _, command = line.strip().partition(" ")
        if "visual_companion.py serve" in command and str(folder) in command:
            found.append(int(pid))
    return found


class StartupTests(unittest.TestCase):
    """啟動不反查名稱；判定啟動失敗時不留下背景行程。用 sitecustomize 讓子行程變慢來重現。"""

    SLOW_LOOKUP = "socket.getfqdn = lambda name='': time.sleep(60) or name\n"
    SLOW_BIND = ("bind = socketserver.TCPServer.server_bind\n"
                 "socketserver.TCPServer.server_bind = lambda self: time.sleep(60) or bind(self)\n")
    DEAF = "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-start-"))
        self.dir = self.tmp / "session"

    def tearDown(self):
        for pid in companions(self.dir):
            with contextlib.suppress(OSError):
                os.kill(pid, signal.SIGKILL)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def slow_down(self, slow):
        """寫好讓子行程變慢的設定，回傳要放進 PYTHONPATH 的資料夾。"""
        patch = self.tmp / "patch"
        patch.mkdir(exist_ok=True)
        with contextlib.suppress(FileNotFoundError):
            (patch / "loaded").unlink()
        (patch / "sitecustomize.py").write_text(
            "import pathlib, signal, socket, socketserver, time\n" + slow +
            "pathlib.Path(__file__).with_name('loaded').touch()\n", encoding="utf-8")
        return patch

    def start(self, slow="", wait=None):
        """在這個行程裡跑 start，回傳 (結束代碼, 印出的 JSON)；背景伺服器仍是真的子行程。"""
        patch = self.slow_down(slow)
        out = io.StringIO()
        with mock.patch.dict(os.environ, PYTHONPATH=str(patch)), contextlib.redirect_stdout(out), \
                mock.patch.object(vc, "START_SECONDS", wait or getattr(vc, "START_SECONDS", 10), create=True):
            code = vc.main(["start", "--dir", str(self.dir)])
        self.assertTrue((patch / "loaded").exists(), "子行程沒有載入變慢的設定，這個測試沒測到東西")
        return code, json.loads(out.getvalue())

    def test_binding_never_looks_up_a_name(self):
        session = vc.Session(self.dir)
        session.ensure()
        with mock.patch("socket.getfqdn", side_effect=AssertionError("反查了名稱")):
            srv = vc.CompanionServer(session, "k" * 24, 0, 60)
        self.addCleanup(srv.server_close)
        self.assertEqual((srv.server_name, srv.server_port), srv.server_address[:2])

    def test_start_succeeds_while_name_lookups_hang(self):
        code, info = self.start(self.SLOW_LOOKUP)
        self.assertEqual((code, info["type"]), (0, "server-started"), info)
        self.assertEqual(companions(self.dir), [info["pid"]])

    def test_failed_start_leaves_no_process_and_can_be_retried(self):
        for slow in (self.SLOW_BIND, self.DEAF + self.SLOW_BIND):
            with self.subTest(ignores_sigterm=slow.startswith(self.DEAF)):
                code, info = self.start(slow, wait=1.5)
                self.assertEqual((code, info["type"]), (1, "start-failed"))
                self.assertEqual(companions(self.dir), [])
        code, info = self.start()
        self.assertEqual((code, info["type"]), (0, "server-started"), info)
        self.assertEqual(companions(self.dir), [info["pid"]])
        self.assertTrue(json.loads(run_cli("stop", "--dir", str(self.dir)).stdout)["port_released"])


    def start_process(self, **env):
        return subprocess.Popen([sys.executable, str(SCRIPT), "start", "--dir", str(self.dir)], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, **env})

    def test_two_starts_at_once_share_one_server(self):
        for _ in range(3):
            began = time.monotonic()
            answers = []
            for proc in [self.start_process() for _ in range(2)]:
                out, err = proc.communicate(timeout=30)
                self.assertEqual(proc.returncode, 0, out + err)
                answers.append(json.loads(out))
            self.assertEqual([answer["type"] for answer in answers], ["server-started"] * 2)
            self.assertEqual(len({answer["pid"] for answer in answers}), 1, answers)
            self.assertEqual(companions(self.dir), [answers[0]["pid"]], "只能留一個伺服器")
            self.assertLess(time.monotonic() - began, 8, "後到的那個不用等到逾時")
            run_cli("stop", "--dir", str(self.dir))

    def test_a_start_that_times_out_uses_the_server_someone_else_started(self):
        others = []

        def other_start():
            time.sleep(0.5)                          # 第一個 start 已經查過「沒有人在跑」；前景執行不排隊
            env = {name: value for name, value in os.environ.items() if name != "PYTHONPATH"}
            others.append(subprocess.Popen([sys.executable, str(SCRIPT), "start", "--foreground", "--dir",
                                            str(self.dir)], stdout=subprocess.DEVNULL, env=env))
        thread = threading.Thread(target=other_start)
        thread.start()
        try:
            code, info = self.start(self.SLOW_BIND, wait=2.5)
            thread.join()
            self.assertEqual((code, info["type"], info.get("reused")), (0, "server-started", True), info)
            self.assertEqual(info["pid"], others[0].pid)
            self.assertEqual(companions(self.dir), [], "自己起的那個要結束掉")
        finally:
            thread.join()
            others[0].kill()
            others[0].wait()

    def test_a_second_server_steps_aside_instead_of_taking_over_the_session(self):
        info = json.loads(run_cli("start", "--dir", str(self.dir)).stdout)
        run_cli("serve", "--dir", str(self.dir))     # 沒有讓開的話會一直跑，run_cli 逾時
        self.assertEqual(companions(self.dir), [info["pid"]])
        self.assertEqual(vc.Session(self.dir).read_info()["pid"], info["pid"])
        self.assertEqual(run_cli("status", "--dir", str(self.dir)).returncode, 0)

    def test_timeout_is_explained_in_the_log(self):
        code, info = self.start(self.SLOW_BIND, wait=1.5)
        self.assertEqual(code, 1)
        log = Path(info["log"]).read_text(encoding="utf-8")
        self.assertIn("1.5 秒", log)
        self.assertFalse(vc.pid_alive(int(re.search(r"pid (\d+)", log).group(1))))

    def test_interrupting_a_waiting_start_takes_its_server_down_too(self):
        slow = "bind = socketserver.TCPServer.server_bind\n" \
               "socketserver.TCPServer.server_bind = lambda self: time.sleep(3) or bind(self)\n"
        patch = self.slow_down(slow)
        for sent in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=sent.name):
                proc = self.start_process(PYTHONPATH=str(patch))
                limit = time.monotonic() + 10
                while not companions(self.dir) and time.monotonic() < limit:
                    time.sleep(0.05)
                time.sleep(0.3)
                self.assertEqual(len(companions(self.dir)), 1)
                proc.send_signal(sent)
                _, err = proc.communicate(timeout=10)
                self.assertEqual(proc.returncode, 128 + sent, err)
                self.assertNotIn("Traceback", err)
                self.assertEqual(companions(self.dir), [])


class IdleTimeoutTests(unittest.TestCase):
    def test_idle_timeout_stops_and_keeps_port_for_restart(self):
        tmp = Path(tempfile.mkdtemp(prefix="bvc-idle-"))
        d = str(tmp / "s")
        try:
            info = json.loads(run_cli("start", "--dir", d, "--idle-minutes", "0.01").stdout)
            deadline = time.time() + 10
            while time.time() < deadline and vc.port_open(info["port"]):
                time.sleep(0.2)
            self.assertFalse(vc.port_open(info["port"]))
            time.sleep(0.3)
            stopped = json.loads(Path(d, "state", "stopped.json").read_text())
            self.assertEqual(stopped["reason"], "idle timeout")
            again = json.loads(run_cli("start", "--dir", d).stdout)  # 沒指定埠 → 沿用上次
            self.assertEqual(again["port"], info["port"])
        finally:
            run_cli("stop", "--dir", d, check=False)
            shutil.rmtree(tmp, ignore_errors=True)

    def test_idle_restart_keeps_key_and_old_cookie_reconnects(self):
        tmp = Path(tempfile.mkdtemp(prefix="bvc-idle2-"))
        d = str(tmp / "s")
        try:
            info = json.loads(run_cli("start", "--dir", d, "--idle-minutes", "0.01").stdout)
            key = Path(d, "state", "key").read_text().strip()
            port = info["port"]
            st, headers, _ = http("GET", info["url"])  # 使用者先打開過分頁，拿到 cookie
            self.assertEqual(st, 200)
            cookie = headers["Set-Cookie"].split(";")[0]
            deadline = time.time() + 10
            while time.time() < deadline and vc.port_open(port):
                time.sleep(0.2)
            self.assertFalse(vc.port_open(port))
            time.sleep(0.3)
            self.assertTrue(Path(d, "state", "key").exists(), "閒置停止不該刪金鑰")
            again = json.loads(run_cli("start", "--dir", d).stdout)
            self.assertEqual(again["port"], port)
            self.assertEqual(Path(d, "state", "key").read_text().strip(), key)
            self.assertEqual(again["url"], info["url"])
            st, _, body = http("GET", f"http://127.0.0.1:{port}/api/current", {"Cookie": cookie})
            self.assertEqual(st, 200, "舊分頁的 cookie 應能接回")
            self.assertIn("id", json.loads(body))
        finally:
            run_cli("stop", "--dir", d, check=False)
            shutil.rmtree(tmp, ignore_errors=True)


class HelpTests(unittest.TestCase):
    def test_help_for_every_subcommand(self):
        self.assertIn("127.0.0.1", run_cli("--help").stdout)
        for sub in ("start", "serve", "push", "read", "status", "stop"):
            self.assertEqual(run_cli(sub, "--help").returncode, 0, sub)

    def test_push_requires_title_and_source(self):
        tmp = Path(tempfile.mkdtemp(prefix="bvc-push-"))
        try:
            vc.Session(tmp).ensure()  # 要是真的工作階段，否則先被 not-found 擋掉、測不到這兩個檢查
            p = run_cli("push", "--dir", str(tmp), "--markdown", "-", stdin="x", check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("--title", p.stderr)
            p = run_cli("push", "--dir", str(tmp), "--title", "t", check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("--waiting", p.stderr)
            self.assertEqual(list((tmp / "screens").iterdir()), [])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class DirArgumentTests(unittest.TestCase):
    """--dir 少了值或是空字串時要馬上報錯，不能卡住、也不能悄悄用預設資料夾。"""

    def test_dir_flag_without_value_fails_fast(self):
        for args in (("start", "--dir"), ("start", "--dir", "--open"), ("stop", "--dir"),
                     ("read", "--dir"), ("status", "--dir")):
            p = run_cli(*args, check=False)
            self.assertEqual(p.returncode, 2, args)
            self.assertIn("--dir", p.stderr, args)

    def test_empty_dir_is_rejected_even_inside_a_project(self):
        tmp = Path(tempfile.mkdtemp(prefix="bvc-empty-"))
        try:
            (tmp / "100_Todo").mkdir()
            for sub in (("start",), ("serve",), ("stop",), ("read",), ("status",), ("push", "--waiting")):
                for empty in ("", "  "):
                    p = subprocess.run([sys.executable, str(SCRIPT), *sub, "--dir", empty], capture_output=True,
                                       text=True, timeout=30, cwd=tmp)
                    self.assertNotEqual(p.returncode, 0, sub)
                    self.assertIn("空字串", p.stderr + p.stdout, sub)
            self.assertEqual(list((tmp / "100_Todo").iterdir()), [], "不應建立預設工作階段資料夾")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_read_on_a_folder_that_is_not_a_session_reports_not_found(self):
        """--dir 打錯時 read 不能回 count=0（看起來像使用者還沒送出），--wait 也不能假裝等過。"""
        tmp = Path(tempfile.mkdtemp(prefix="bvc-readnf-"))
        try:
            for extra in ((), ("--wait", "5"), ("--all",)):
                for d in (tmp / "no-such-dir", tmp):
                    p = run_cli("read", "--dir", str(d), *extra, check=False)
                    self.assertEqual(p.returncode, 1, (d, extra))
                    out = json.loads(p.stdout)
                    self.assertEqual(out["type"], "not-found", (d, extra))
                    self.assertNotIn("count", out)
            self.assertFalse((tmp / "no-such-dir").exists(), "read 不該建立資料夾")
            s = vc.Session(tmp / "real")
            s.ensure()  # 真的工作階段但還沒有畫面：照舊回 count=0
            got = json.loads(run_cli("read", "--dir", str(s.root)).stdout)
            self.assertEqual((got["screen"], got["count"]), (None, 0))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class PushNeedsSessionTests(unittest.TestCase):
    """push 不建立工作階段：--dir 打錯要報找不到，不能悄悄建一個沒人看的資料夾。"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="bvc-pushnf-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_push_to_missing_or_plain_folder_reports_not_found_and_creates_nothing(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        (plain / "screens").mkdir()  # 只有 screens/、沒有 state/ 也不算工作階段
        for d in (self.tmp / "typo", plain):
            for src in (("--waiting",), ("--title", "t", "--markdown", "-")):
                p = run_cli("push", "--dir", str(d), *src, stdin="x", check=False)
                self.assertEqual(p.returncode, 1, (d, src))
                out = json.loads(p.stdout)
                self.assertEqual(out["type"], "not-found", (d, src))
                self.assertIn("start", out["reason"])
                self.assertNotIn("server_running", out)
        self.assertFalse((self.tmp / "typo").exists(), "push 不該建立資料夾")
        self.assertEqual([c.name for c in plain.iterdir()], ["screens"])
        self.assertEqual(list((plain / "screens").iterdir()), [])

    def make_odd_dirs(self):
        """不存在、是檔案、只有 screens/、只有 state/、screens/ 是指到別處的符號連結。"""
        (self.tmp / "afile").write_text("x", encoding="utf-8")
        (self.tmp / "only-screens" / "screens").mkdir(parents=True)
        (self.tmp / "only-state" / "state").mkdir(parents=True)
        (self.tmp / "elsewhere").mkdir()
        (self.tmp / "linked" / "state").mkdir(parents=True)
        os.symlink(self.tmp / "elsewhere", self.tmp / "linked" / "screens")
        return [self.tmp / n for n in ("typo", "afile", "only-screens", "only-state", "linked")]

    def test_push_read_status_stop_agree_on_what_is_not_a_session(self):
        """四個子指令對同一個不是工作階段的 --dir 都回 not-found、結束代碼 1，而且什麼都不建立、不寫。"""
        for d in self.make_odd_dirs():
            for sub in (("push", "--waiting"), ("read",), ("read", "--wait", "5"), ("status",), ("stop",)):
                started = time.time()
                p = run_cli(*sub, "--dir", str(d), check=False)
                out = json.loads(p.stdout)
                self.assertEqual((p.returncode, out["type"]), (1, "not-found"), (d.name, sub))
                for key in ("count", "port_released", "server_running"):
                    self.assertNotIn(key, out, (d.name, sub))
                self.assertLess(time.time() - started, 4, "不是工作階段時 --wait 不該真的去等")
            self.assertIs(json.loads(run_cli("status", "--dir", str(d), check=False).stdout)["running"], False)
        self.assertFalse((self.tmp / "typo").exists())
        self.assertEqual(list((self.tmp / "elsewhere").iterdir()), [], "不得順著符號連結把畫面寫到別處")
        self.assertEqual(list((self.tmp / "only-state" / "state").iterdir()), [])

    def test_start_refuses_a_symlinked_subfolder(self):
        self.make_odd_dirs()
        p = run_cli("start", "--dir", str(self.tmp / "linked"), check=False)
        if p.returncode == 0:  # 這個檢查被拿掉時會真的啟動：先停掉再讓 tearDown 刪資料夾，不留背景行程
            run_cli("stop", "--dir", str(self.tmp / "linked"), check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("符號連結", p.stderr)
        self.assertEqual(list((self.tmp / "elsewhere").iterdir()), [])
        self.assertFalse((self.tmp / "linked" / "state" / "server.json").exists())

    def test_session_reached_through_a_symlinked_dir_still_works(self):
        """--dir 本身是符號連結沒問題（macOS 的 /tmp、雲端硬碟路徑都是）；擋的只有裡面的子資料夾。"""
        vc.Session(self.tmp / "real").ensure()
        os.symlink(self.tmp / "real", self.tmp / "alias")
        out = json.loads(run_cli("push", "--dir", str(self.tmp / "alias"), "--waiting").stdout)
        self.assertTrue((self.tmp / "real" / "screens" / out["screen"]).is_file())
        self.assertEqual(json.loads(run_cli("read", "--dir", str(self.tmp / "alias")).stdout)["count"], 0)

    def test_bad_options_json_gets_a_message_not_a_traceback(self):
        s = vc.Session(self.tmp / "real")
        s.ensure()
        for bad in ("not json", "[1]", '{"options": []}', '{"options": [{"id": "a"}]}'):
            p = run_cli("push", "--dir", str(s.root), "--title", "t", "--options", "-", stdin=bad, check=False)
            self.assertNotEqual(p.returncode, 0, bad)
            self.assertIn("--options", p.stderr, bad)
            self.assertNotIn("Traceback", p.stderr, bad)
        self.assertEqual(list(s.screens.iterdir()), [], "格式不對時不該留下畫面或暫存檔")

    def test_push_to_a_stopped_session_still_works(self):
        """伺服器閒置停了、或 stop 之後，同一個工作階段資料夾仍可先推畫面再 start。"""
        s = vc.Session(self.tmp / "real")
        s.ensure()
        out = json.loads(run_cli("push", "--dir", str(s.root), "--waiting").stdout)
        self.assertEqual((out["type"], out["server_running"]), ("screen-pushed", False))
        self.assertTrue((s.screens / out["screen"]).is_file())


def _load_playwright():
    try:
        from playwright.sync_api import sync_playwright
    except Exception:  # 沒裝 playwright 的環境整組略過
        return None
    return sync_playwright


def _announce_skip(reason):
    """unittest 預設只印 skipped=N、不印原因；整組瀏覽器測試沒跑時要講明白，不能看起來像全部通過。"""
    print(f"\n[注意] BrowserBehaviourTests 整組略過（瀏覽器裡的鍵盤與點擊行為這次沒有驗證）：{reason}",
          file=sys.stderr, flush=True)


NO_PLAYWRIGHT = "沒有 playwright；用 python-tools-python 跑才會執行瀏覽器測試"
if _load_playwright() is None:
    _announce_skip(NO_PLAYWRIGHT)


@unittest.skipUnless(_load_playwright(), NO_PLAYWRIGHT)
class BrowserBehaviourTests(unittest.TestCase):
    """真的開 Chromium、送實體鍵盤與滑鼠事件，驗證外框頁的選取行為。"""

    FRAGMENT = (
        '<div data-choice="warm" id="warm">暖色 <a href="#more" id="lnk">看說明</a>'
        '<details id="det"><summary id="sum">更多</summary><p>細節</p></details>'
        '<input type="text" id="txt"></div>'
        '<div data-choice="cool" id="cool">冷色</div>'
        '<button type="button" data-choice="mono" id="mono">黑白</button>')

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="bvc-pw-"))
        cls.dir = str(cls.tmp / "session")
        cls.info = json.loads(run_cli("start", "--dir", cls.dir).stdout)
        cls.pw = cls.browser = None
        errors = []
        try:
            cls.pw = _load_playwright()().start()
        except Exception as e:
            errors.append(str(e).splitlines()[0])
        # 先用 playwright 自己的 Chromium；沒下載的話改用這台電腦已裝的 Chrome，都沒有才略過（不在測試裡下載瀏覽器）
        for opts in ({}, {"channel": "chrome"}):
            if cls.pw is None or cls.browser is not None:
                break
            try:
                cls.browser = cls.pw.chromium.launch(**opts)
            except Exception as e:
                errors.append(str(e).splitlines()[0])
        if cls.browser is None:
            cls.tearDownClass()
            _announce_skip("Chromium／Chrome 起不來：" + "；".join(errors))
            raise unittest.SkipTest("Chromium／Chrome 起不來：" + "；".join(errors))

    @classmethod
    def tearDownClass(cls):
        if cls.browser:
            cls.browser.close()
        if cls.pw:
            cls.pw.stop()
        run_cli("stop", "--dir", cls.dir, check=False)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def open(self, *push_args, stdin=None, selector="#screen [data-choice]"):
        pushed = json.loads(run_cli("push", "--dir", self.dir, *push_args, stdin=stdin).stdout)
        page = self.browser.new_page()
        self.addCleanup(page.close)
        page.goto(self.info["url"])
        page.wait_for_selector(selector)
        self.screen = pushed["screen"]
        return page

    @staticmethod
    def picked(page):
        return page.inner_text("#picked")

    @staticmethod
    def focus_id(page):
        return page.evaluate("document.activeElement.id || document.activeElement.className"
                             " || document.activeElement.tagName")

    def test_tab_order_and_keys_on_custom_fragment(self):
        page = self.open("--title", "配色", "--name", "kb", "--html", "-", stdin=self.FRAGMENT)
        order = []
        for _ in range(8):
            page.keyboard.press("Tab")
            order.append(self.focus_id(page))
        self.assertEqual(order, ["warm", "lnk", "sum", "txt", "cool", "mono", "comment", "send"])
        self.assertEqual(page.get_attribute("#warm", "role"), "button")
        self.assertEqual(page.get_attribute("#mono", "role"), None)  # 原生按鈕不多補 role

        page.focus("#cool")
        page.keyboard.press("Space")
        self.assertEqual(self.picked(page), "已選：cool")
        self.assertEqual(page.get_attribute("#cool", "aria-pressed"), "true")
        page.keyboard.press("Shift+Tab")  # 文字框
        page.keyboard.type("a b")
        page.keyboard.press("Enter")
        self.assertEqual(page.input_value("#txt"), "a b")
        page.keyboard.press("Shift+Tab")  # <summary>
        page.keyboard.press("Enter")
        self.assertTrue(page.evaluate("document.getElementById('det').open"))
        page.keyboard.press("Space")
        self.assertFalse(page.evaluate("document.getElementById('det').open"))
        page.keyboard.press("Shift+Tab")  # 連結
        page.keyboard.press("Enter")
        self.assertEqual(page.evaluate("location.hash"), "#more")
        self.assertEqual(self.picked(page), "已選：cool", "在選項裡的連結、summary、輸入框按鍵不該改選")

        page.keyboard.press("Shift+Tab")  # 選項本身
        self.assertEqual(self.focus_id(page), "warm")
        page.keyboard.press("Enter")
        self.assertEqual(self.picked(page), "已選：warm")
        self.assertEqual([page.get_attribute(s, "aria-pressed") for s in ("#warm", "#cool", "#mono")],
                         ["true", "false", "false"])
        page.focus("#mono")
        page.keyboard.press("Space")
        self.assertEqual(self.picked(page), "已選：mono")
        self.assertEqual([page.get_attribute(s, "aria-pressed") for s in ("#warm", "#mono")], ["false", "true"])

    def test_mouse_on_inner_link_summary_and_input_does_not_pick(self):
        page = self.open("--title", "配色", "--name", "mouse", "--html", "-", stdin=self.FRAGMENT)
        page.click("#cool")
        for sel in ("#lnk", "#sum", "#txt"):
            page.click(sel)
        self.assertTrue(page.evaluate("document.getElementById('det').open"))
        self.assertEqual(self.picked(page), "已選：cool")
        self.assertEqual(page.get_attribute("#warm", "aria-pressed"), "false")
        page.click("#warm", position={"x": 5, "y": 5})  # 選項自己的空白處照常可選
        self.assertEqual(self.picked(page), "已選：warm")

    def test_what_counts_as_its_own_control_inside_a_choice(self):
        """選項裡的東西逐一點：有自己動作的不選方案；按鈕類（含 <input type=button>）與沒有動作的照常選。"""
        cases = [  # (id, 內容, 點了會不會切換外層選項)
            ("nohref", '<a id="t">沒有 href 的 a</a>', True),
            ("lbtxt", '<label id="t">名字 <input type="text"></label>', False),
            ("sel", '<select id="t"><option>1</option></select>', False),
            ("ta", '<textarea id="t"></textarea>', False),
            ("ce", '<div contenteditable><b id="t">可編輯</b></div>', False),
            ("nest", '<details open><summary>外</summary><details><summary id="t">內</summary></details></details>', False),
            ("nosum", '<details id="t"><p>沒寫 summary</p></details>', False),
            ("orphan", '<summary id="t">不在 details 裡的 summary</summary>', True),
            ("ibtn", '<input type="button" id="t" value="選這個">', True),
            ("isub", '<input type="submit" id="t" value="選這個">', True),
            ("btn", '<button type="button" id="t">選這個</button>', True),
            ("radio", '<input type="radio" id="t">', True),
            ("range", '<input type="range" id="t">', False),
        ]
        frag = "<div data-multiselect>" + "".join(
            f'<div data-choice="{cid}" id="{cid}">X {inner.replace(chr(34) + "t" + chr(34), chr(34) + cid + "-t" + chr(34))}</div>'
            for cid, inner, _ in cases) + "</div>"
        page = self.open("--title", "各種控制項", "--name", "own", "--html", "-", stdin=frag)
        for cid, _, picks in cases:
            page.click(f"#{cid}-t", position={"x": 6, "y": 6})
            page.keyboard.press("Escape")  # 收掉下拉選單
            selected = page.evaluate(f"document.getElementById('{cid}').classList.contains('selected')")
            self.assertEqual(selected, picks, cid)
        self.assertTrue(page.evaluate("document.getElementById('nosum-t').open"), "沒寫 summary 的 details 仍要能展開")
        # 鍵盤與滑鼠一致：<input type=button> 上按 Enter／空白鍵等於點它，各切換一次
        page.focus("#ibtn-t")
        page.keyboard.press("Enter")
        self.assertFalse(page.evaluate("document.getElementById('ibtn').classList.contains('selected')"))
        page.keyboard.press("Space")
        self.assertTrue(page.evaluate("document.getElementById('ibtn').classList.contains('selected')"))
        self.assertEqual(self.picked(page), "已選：nohref、orphan、isub、btn、radio、ibtn")

    def test_focus_ring_is_three_pixels_for_keyboard_focus(self):
        page = self.open("--title", "配色", "--name", "ring", "--html", "-", stdin=self.FRAGMENT)
        page.keyboard.press("Tab")
        style = page.evaluate("(function(){var s=getComputedStyle(document.activeElement);"
                              "return [s.outlineStyle,s.outlineWidth,s.outlineOffset];})()")
        self.assertEqual(style, ["solid", "3px", "1px"])

    def test_links_in_a_fragment_follow_the_theme_colour_in_dark_mode(self):
        """片段裡的連結不能留瀏覽器預設的深藍：深色主題下幾乎看不到。"""
        run_cli("push", "--dir", self.dir, "--title", "配色", "--name", "dark", "--html", "-", stdin=self.FRAGMENT)
        page = self.browser.new_page(color_scheme="dark")
        self.addCleanup(page.close)
        page.goto(self.info["url"])
        page.wait_for_selector("#lnk")
        self.assertEqual(page.evaluate("getComputedStyle(document.getElementById('lnk')).color"),
                         "rgb(96, 165, 250)")

    def test_nested_choice_and_label_count_once(self):
        frag = ('<div data-multiselect><div data-choice="outer" id="outer">外層'
                '<div data-choice="inner" id="inner">內層</div></div>'
                '<div data-choice="lab" id="lab"><label id="lb"><input type="checkbox" id="cb"> 勾這個</label></div></div>')
        page = self.open("--title", "巢狀", "--name", "nested", "--html", "-", stdin=frag)
        page.click("#inner")
        self.assertEqual(self.picked(page), "已選：inner")
        self.assertEqual(page.get_attribute("#outer", "aria-pressed"), "false")
        page.click("#lb", position={"x": 60, "y": 8})  # 點標籤文字：瀏覽器會再轉送一次 click 給勾選框
        self.assertEqual(self.picked(page), "已選：inner、lab")
        self.assertTrue(page.is_checked("#cb"))
        page.focus("#cb")
        page.keyboard.press("Space")  # 在勾選框上按空白鍵：取消勾選，也取消選取
        self.assertEqual(self.picked(page), "已選：inner")
        self.assertFalse(page.is_checked("#cb"))

    def test_options_page_keyboard_multiselect_and_send(self):
        spec = {"question": "要哪些？", "multiselect": True, "options": [
            {"id": "a", "title": "甲"}, {"id": "b", "title": "乙"}]}
        page = self.open("--title", "複選", "--name", "multi", "--options", "-", stdin=json.dumps(spec))
        self.assertEqual(page.evaluate("document.querySelectorAll('#screen .option[tabindex]').length"), 0)
        page.keyboard.press("Tab")
        self.assertEqual(self.focus_id(page), "pick")
        page.keyboard.press("Space")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        self.assertEqual(self.picked(page), "已選：a、b")
        self.assertEqual(page.evaluate("Array.from(document.querySelectorAll('#screen .pick'))"
                                       ".map(function(b){return b.getAttribute('aria-pressed')})"), ["true", "true"])
        page.keyboard.press("Tab")
        page.keyboard.type("都要")
        page.keyboard.press("Tab")
        self.assertEqual(self.focus_id(page), "send")
        page.keyboard.press("Enter")
        deadline = time.time() + 5  # 頁面的 CSP 不准 eval，所以不用 wait_for_function
        while not page.inner_text("#sent").startswith("已送出") and time.time() < deadline:
            time.sleep(0.05)
        self.assertTrue(page.inner_text("#sent").startswith("已送出"))
        got = json.loads(run_cli("read", "--dir", self.dir, "--screen", self.screen).stdout)
        self.assertEqual((got["count"], got["latest"]["choices"], got["latest"]["comment"]), (1, ["a", "b"], "都要"))


class PageAccessibilityTests(unittest.TestCase):
    """外框頁的鍵盤與讀報支援（行為由 BrowserBehaviourTests 在瀏覽器實測；沒有 playwright 時這裡擋住整段被刪掉）。"""

    def test_page_wires_keyboard_and_pressed_state(self):
        page = vc.PAGE
        self.assertIn('[data-choice]:focus-visible', page)
        self.assertIn('id="picked" aria-live="polite"', page)
        self.assertIn('setAttribute("aria-pressed"', page)
        self.assertIn('[["role","button"],["tabindex","0"]]', page)
        self.assertIn('addEventListener("keydown"', page)
        self.assertIn("e.repeat", page)

    def test_keyboard_and_click_guards_stay_in_place(self):
        """瀏覽器實測過的四個錯誤路徑；這裡擋住修正被改回去。"""
        page = vc.PAGE
        # 焦點在選項裡的 <summary>、tabindex／role 元素時，Enter／空白鍵不該選到選項、也不該吃掉它們的動作
        self.assertIn("if(e.target!==el||el.isContentEditable)return;", page)
        self.assertNotIn("e.target.closest(NATIVE)||", page)
        # 掛著 .pick 的不是 <button> 時，選項仍要能用鍵盤操作，狀態也不標在它身上
        self.assertIn('PICK="button.pick"', page)
        self.assertNotIn('querySelector(".pick")', page)
        self.assertEqual(page.count("el.querySelector(PICK)"), 2)
        # 巢狀選項只算最內層；<label> 轉送的第二次點擊不重複算
        self.assertIn('if(e.target.closest("[data-choice]")!==el)return;', page)
        self.assertIn("lb.control", page)
        # 選項裡的連結、<summary>、文字輸入框被點（或按鍵轉成的 click）不算選方案
        self.assertIn('var own=e.target.closest(OWN); if(own&&own!==el&&el.contains(own))return;', page)
        self.assertIn('OWN="a[href],details>summary:first-of-type,', page)
        # <input type=button|submit|reset|image> 是按鈕，和 <button> 一樣算選方案；沒寫 <summary> 的 <details> 不算
        for kind in ("button", "submit", "reset", "image"):
            self.assertIn(f":not([type={kind}])", page)
        self.assertIn('dt.tagName==="DETAILS"', page)

    def test_generated_options_keep_a_native_button_per_card(self):
        out = vc.options_to_html({"options": [{"id": "a", "title": "甲"}, {"id": "b", "title": "乙"}]})
        self.assertEqual(out.count('<button type="button" class="pick">'), 2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_BRAINSTORM_TESTS_TEST_VISUAL_COMPANION_PY_9B4E03AE02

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
  printf '%s\n' "brainstorm：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "brainstorm：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "brainstorm：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "brainstorm：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/brainstorm/SKILL.md" && echo "brainstorm installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
