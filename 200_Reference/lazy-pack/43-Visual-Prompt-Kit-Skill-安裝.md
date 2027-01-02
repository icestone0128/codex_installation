# 43-Visual Prompt Kit Skill 安裝

> 版本：2026-09-09
> 定位：把文章轉成可直接生圖的視覺設計提案；Landing Page 第四週可把既有文案、配置與圖片合成完整 HTML。

## 這個 Item 解決什麼

要做課程封面、系列知識圖卡或銷售頁圖片時，常見的失敗是每張圖各自為政：這張用日系極簡、下一張變成賽博龐克，十張放在一起看不出是同一套。原因是風格決策散在每一次對話裡，沒有被固定下來。

`visual-prompt-kit` 把視覺決策拆成三個獨立維度——**版位（placement）× 風格（style）× 裝飾語言（accent language）**——並用一份 `visual-dna.yaml` 鎖住整個系列的配色、字體階層與構圖上限。之後不論做封面、圖卡還是銷售頁圖，都讀同一份 DNA，系列感不靠人工盯。

Landing Page 第三週會先判定視覺密度，對整頁做圖片覆蓋稽核，並在配置表記錄圖片於 HTML
中的角色。第四週自動繼承第三週 DNA 與正式圖片，完成色彩、字體、表面、留白及圖片處理的
風格校準；CMS 與排版模式仍詢問一次，選定後自動完成全部 Part、合併與圖片置換。

Concept Card 的決策順序例外採 DNA 優先：先確認完整視覺 DNA，才用同一份 DNA 提出三個含可修改文字腳本的圖像方案與比例；確認後產出一張真正反映內容的示意，最後才確認中文格式化 Prompt。

新增版位或風格是新增一個檔案，`SKILL.md` 不需要動。

## 邊界

- 圖卡版位產出結構化設計提案文件，**不輸出 Midjourney / Stable Diffusion 的單段指令語法**。
- 生圖交 `image-generator`，品牌圖卡組版交 `social-cards`。`landing-page-html` 是唯一 HTML
  例外，負責把第三週已確認的文案、圖片配置與正式圖片合成完整單檔。
- 不自動加入 Logo、簽名、品牌名、作者名或浮水印。

## 外部依賴：風格庫（不內嵌）

本 Item **只內嵌 skill 本體，不內嵌任何風格庫資料**。

skill 讀取的風格庫是使用者自備的外部資料，預設位置 `{{ASSISTANT_ROOT}}/knowledge/card-style-library/`，需要 `styles.yaml` 與 `previews/`。`references/style-library.md` 定義了完整 schema，任何符合該 schema 的風格庫都能接上。

沒有風格庫也能用：skill 會走「無庫模式」，改用 `references/styles/` 內建的風格檔提供候選，並明說這批候選沒有預覽圖。

之所以不內嵌，是因為風格庫可能是第三方或付費課程內容。**請勿把任何受授權限制的風格資料放進本 repo 或 LazyPack。**

## 三 Agent 共用契約

主版本：`{{SYNC_ROOT}}/skills/visual-prompt-kit`。三個 Agent 透過 Item 16 的 chezmoi 原生 symlink 入口讀同一份 package。

文章解析、風格篩選、visual DNA、提案模板、減法檢查、輸出路徑與驗證標準三個 Agent 完全相同。唯一差異是**候選預覽圖怎麼呈現**：

- Codex：`$visual-prompt-kit`，UI metadata 來自 `agents/openai.yaml`。以編號清單呈現候選並附預覽圖絕對路徑。
- Claude：`/visual-prompt-kit` 或自然語言命中 description。編號清單之外額外用原生檔案傳送直接呈現預覽圖。
- AntiGravity：自然語言命中 description。同 Codex，編號清單加絕對路徑。
- Fallback：任一 Agent 無法內嵌顯示圖片時，仍必須給出預覽圖絕對路徑，不可略過視覺比較直接替使用者決定。
- Verification：候選數量為 5、每個都有推薦理由與可存取的預覽圖路徑、使用者明確選定後才寫入 `visual-dna.yaml`。

## 相依

- `image-generator`（Item 22）：下游生圖。
- `social-cards`（Item 14）：下游圖卡組版與 PNG 匯出。
- `landing-page`（Item 15）：下游銷售頁組版，填 `[IMG-*]` 佔位符。
- Python 3 與 PyYAML：`scripts/recommend_styles.py` 需要。
- Pillow 與 numpy：`scripts/validate_infographic.py` 檢查底圖、轉圖與核對成品（逐字量對比、和來源 SVG 比對）時需要；`scripts/add_style.py` 正規化預覽圖要 Pillow。共用工具包 `python-tools-python`（Item 34）都已內建，所以這兩支用它執行。
- 本機 Chrome（或 Chromium）：資訊圖轉成 PNG 與畫面檢查用；轉圖時擋掉所有連線。

三個下游 skill 都是選配，缺任何一個都不影響 brief 產出。

## 安裝

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`visual-prompt-kit`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- visual-prompt-kit ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "visual-prompt-kit：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "visual-prompt-kit：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/visual-prompt-kit"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/carousel-approval-log-template.md
assets/concept-card-approval-log-template.md
assets/concept-card-proposals-template.md
assets/cover-approval-log-template.md
assets/high-density-knowledge-card-approval-log-template.md
assets/infographic-approval-log-template.md
assets/infographic-template.yaml
assets/landing-page-approval-log-template.md
assets/landing-page-html-approval-log-template.md
references/README.md
references/card-generation-flow.md
references/handoff-contracts.md
references/landing-page-mini-copy.md
references/placements/carousel-info.md
references/placements/carousel.md
references/placements/concept-card.md
references/placements/cover-person.md
references/placements/cover.md
references/placements/high-density-knowledge-card.md
references/placements/infographic.md
references/placements/landing-page-html.md
references/placements/landing-page.md
references/prompts/high-density-knowledge-card-prompts.md
references/style-extraction.md
references/style-library.md
references/styles/japanese-modern.md
references/visual-dna.md
scripts/add_style.py
scripts/infographic_advice.py
scripts/infographic_hints.py
scripts/infographic_plate.py
scripts/infographic_render_audit.py
scripts/infographic_stops.py
scripts/recommend_styles.py
scripts/tests/test_approvals.py
scripts/tests/test_image_aspect.py
scripts/tests/test_infographic.py
scripts/tests/test_infographic_audit.py
scripts/tests/test_infographic_checks.py
scripts/validate_carousel_approvals.py
scripts/validate_carousel_outline.py
scripts/validate_carousel_prompt_plan.py
scripts/validate_carousel_workflow.py
scripts/validate_concept_card_approvals.py
scripts/validate_concept_card_proposals.py
scripts/validate_concept_card_workflow.py
scripts/validate_cover_approvals.py
scripts/validate_cover_workflow.py
scripts/validate_high_density_knowledge_card_approvals.py
scripts/validate_high_density_knowledge_card_workflow.py
scripts/validate_image_aspect.py
scripts/validate_infographic.py
scripts/validate_infographic_approvals.py
scripts/validate_landing_page_approvals.py
scripts/validate_landing_page_html_approvals.py
scripts/validate_landing_page_html_workflow.py
scripts/validate_landing_page_workflow.py
scripts/validate_visual_dna.py'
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
    printf '%s\n' "visual-prompt-kit：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/visual-prompt-kit.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "visual-prompt-kit：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/visual-prompt-kit.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "visual-prompt-kit：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "visual-prompt-kit：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "visual-prompt-kit：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/visual-prompt-kit"
# visual-prompt-kit/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SKILL_MD_0E95F5A366'
---
name: visual-prompt-kit
description: "把文章或文案轉成 AI 生圖 brief 時使用。觸發：封面 Prompt、概念圖卡、系列圖卡、單張資訊圖、縮圖、$visual-prompt-kit。"
metadata:
  short-description: Article to visual design briefs
---

# Visual Prompt Kit

把一篇文章變成可直接生圖的**視覺設計提案**。

這個 skill 負責 brief、確認關卡與交棒，不自行選擇生圖 provider，也不組版；唯一例外是單畫布資訊圖：
它的精確文字與數據疊層由本 skill 的 `scripts/validate_infographic.py` 產出 SVG 再轉 PNG（只疊原生文字，不生圖）。所有圖卡版位都遵守
一般圖卡共用主幹是：**內容／語意範圍 → 三條風格路徑 → 圖面示意 → 完整 Prompt → 正式生圖**；
但單張 Concept Card 是例外：它以完整的 DNA 合併方案與最終 Prompt 取代內容預覽生圖，避免產出與正式圖幾乎相同的草稿。
Cover 的人物策略、輪播的文本大綱、Landing Page 的區塊與數量、Concept Card 的無人物單一隱喻，
以及 9:16 高密度卡的全文覆蓋，都是版位差異。詳見
`references/card-generation-flow.md`。其中 Concept Card 固定採 **文章命題 → 視覺語言 DNA → DNA 合併圖像方案與比例
→ 中文格式化最終 Prompt → 正式生圖**，不套用「先選隱喻、再看風格」的舊順序。
這讓同一份視覺 DNA 能同時餵給封面、系列圖卡與銷售頁圖，
不必每個版位重講一次風格。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- brief 裡要出現在圖上的中文字（標題、副標、標籤、圖卡文案），中文和英文、數字之間留一個半形空白（「用 AI 備課」「第 3 步」）；寫給模型的英文提示詞、風格描述與使用者逐字指定的文案不適用。
- 例外：選了風格庫裡的風格時，整張照該風格（`core-rules.md`〈個人風格優先序〉的例外）；沒選風格時才照上面的順序。

## 三個維度

輸出由三個獨立維度決定，任何一個都能單獨替換：

| 維度 | 說明 | 位置 |
|---|---|---|
| Placement 版位 | 這張圖要用在哪：封面、系列圖卡、銷售頁圖 | `references/placements/` |
| Style 風格 | 視覺語彙：日系現代、極簡、賽博⋯ | `references/styles/` + 風格庫 |
| Accent language 裝飾語言 | 裝飾文字用哪一種語言 | style 檔的 `accent_language` |

新增版位或風格是**新增檔案**，不是改本檔。擴充程序見「擴充」一節。

## 觸發語

`$visual-prompt-kit`、「封面 Prompt」、「課程封面」、「圖卡 Prompt」、「系列圖卡」、
「高密度輪播圖卡」、「4:5 輪播圖卡」、
「單張資訊圖」、「精確數據資訊圖」（先讀 `references/placements/infographic.md`）、
「Landing Page 圖卡」、「Landing Page 視覺」、「銷售頁圖卡」、「銷售頁圖片 Prompt」、
「Concept Card」、「極簡概念圖卡」、「手繪概念圖卡」、「視覺隱喻圖卡」、
「幫我做縮圖」、「把這篇文章做成封面」、「萃取風格」、
「幫我萃取這張圖的風格」、「把這張圖的風格收進風格庫」、
「第四週」（第三週圖卡接 HTML 排版，銜接方式見 `landing-page-html`）。

若使用者要的是**成品**而非 brief，先確認路由：品牌模板圖卡走 `social-cards`，
直接生圖走 `image-generator`。

銷售頁分兩條路由，不可混用：

- **已有文案與圖片配置表，要把它們合成 CMS HTML** → 全域 `landing-page` skill 的 CMS HTML
  模式負責產出分段與交付檢查。從本 skill 第三週接過來（第四週）時，經 `landing-page-html`
  版位銜接，見「3.9 Landing Page HTML 排版」。
- **只有一個粗略構想，要從訪談開始生出一整份新銷售頁**（含撰寫文案、CTA 與倒數；不自動部署）
  → 全域 `landing-page` skill 的引導模式。

若使用者是給一張參考圖、要分析或收藏它的設計風格，走「萃取風格」流程
（見下方獨立章節），不是主流程的步驟 2 風格校準。

## Landing Page 圖卡的文案入口

當使用者要求 Landing Page／銷售頁圖片、圖卡或分區視覺時，**第一個主要問題只能確認
是否已有文案**，不得先問風格、人物、圖片比例、受眾或區塊：

> 你目前有 Landing Page 文案嗎？有的話，請直接貼給我；如果還沒有，我會先透過 Mini-Landing Page 訪談整理一份可供視覺規劃使用的文案。

- 使用者已在同一則訊息貼上完整文案或提供可讀取的文案檔時，視為已回答「有」，直接記錄，
  不重問。
- 回答「有」後，讀 `references/placements/landing-page.md`，只依既有內容執行它的三階段
  圖片規劃。不可把一般銷售頁慣例當成原文缺漏。
- 回答「沒有」後，先讀 `references/landing-page-mini-copy.md` 並嚴格完成 Mini-Landing Page
  訪談；產出文案才是接下來 `landing-page` placement 的唯一來源。
- `landing-page` placement 有自己的第三階段風格校準與確認節奏，因此**不套用**本 skill 通用的
  第二輪人物選項；使用者只有明確提及人物或角色時，才把它當成已提供的視覺偏好處理。
- 使用者要完整的 HTML 銷售頁或文案健檢時，分別交棒 `landing-page` 或在視覺規劃外獨立處理；
  不可把那些工作自動混進 Landing Page 圖卡流程。

## 工作流程

### 1. 取得文章與版位

- 收文章（貼上、檔案路徑或網址）。網址優先用可用的網頁讀取工具擷取正文。
- 確認 placement。使用者沒說時依語意判斷並複述一次，不要靜默假設。
- 讀取 `references/placements/<placement>.md` 再繼續。
- `landing-page` placement 必須先完成上方「Landing Page 圖卡的文案入口」，再讀
  `references/placements/landing-page.md`；其三階段確認流程優先於下方 Cover／輪播的通用描述。
- `landing-page-html` placement（第四週）必須讀 `references/placements/landing-page-html.md`；
  完整第三週交付存在時，自動繼承文案、圖片配置、正式圖像與視覺 DNA，並在內部完成色彩、
  字體、表面、留白與圖片處理的風格校準，不詢問風格 A／B／C。CMS 與排版模式仍須詢問一次；
  選定後一路完成。缺少上游產物時才對無法推定的必要缺項進行補確認。
- `concept-card` placement 必須讀 `references/placements/concept-card.md`；它先完成視覺語言 DNA，
  才提出三個 DNA 合併圖像方案，且**不得**套用下方通用人物選項、A／B／C 的 1／3 張風格示意
  或 Cover 的高點擊率構圖慣例。

### 2. 風格與人物校準（分階段互動關卡）

先呈現文章洞察，**分兩輪依序詢問**風格方向與人物選項。請勿將兩者合併在一輪一次問完，以免使用者視覺與決策訊息混淆。

**第一輪：風格校準**
先呈現文章洞察並詢問風格。**絕對不要一次列出整個風格庫。** 三種回法同時給：

- **A 挑編號**：用 `scripts/recommend_styles.py` 篩 **5 個候選**，每個附一行
  「為什麼適合這篇」，並**把 5 張預覽圖交給使用者看**。風格是視覺決策，
  只給文字描述等於沒給。要求換一批時把已出現的 id 併入 `--exclude`。
- **B 描述偏好**：色調、構圖取向、情緒調性，講一項也算。
- **C 你決定**：改走最大差異化的三點軸線。

**收斂規則（所有版位一體適用）**：A／B 先取得一個暫定風格方向，C 則產出三個最大差異化
方向；但三條路徑都必須用圖面示意完成視覺確認。A／B（或參考圖）產出 1 張、C 產出 3 張；
使用者確認示意後才鎖定最終 visual DNA，**不得只憑文字宣稱風格已定案**。C 的三張示意使用
同一個已確認內容與視覺錨點，僅比較風格；不得與下一關的內容／隱喻方案混成 3×3 矩陣。

使用者說不出想要什麼、但看到就知道對不對時（選 A／B 之後仍然猶豫也算），不再用文字追問：先給三、四個彼此差很多的小樣讓他挑，挑定一個再往細處做。

**第二輪：人物選項確認（等使用者回答第一輪後才詢問）**
收到第一輪風格回覆後，**再發起第二輪詢問人物選項**（版位支援時）：
- 1. 不放人物 — 純文字與圖形構圖
- 2. 預留真人空位 — 生圖時不畫人，預留乾淨區域供事後貼入真人照片
- 3. 放角色插畫 — 依角色設定資產把角色畫進去

**沒有使用者回覆不得進入下一步**。非互動環境可走 C、不放人物，並在輸出開頭說明
未經校準；但輪播圖卡只能停在未確認的第 1 關提案，Cover 只能停在未確認的最終提案與
提示詞，兩者都不能視為已確認或進入正式生圖。

風格庫的位置、schema、選單格式與缺庫時的退路見 `references/style-library.md`；
校準結果如何決定方案組數與定位見該 placement 檔。

### 3. 鎖定 visual DNA

除 `concept-card` 外，使用者確認圖面示意後，先建立唯一的最終 `visual-dna.yaml`；示意前可使用暫定 DNA 或候選 DNA。
`concept-card` 則在「視覺語言與 DNA」確認後鎖定有效 DNA，並在 DNA 合併圖像方案確認後寫入比例。
選擇風格庫編號時，必須把完整的
來源記錄（名稱、分類、場景、`desc`、`chars`、原始 `prompt`、預覽資訊）保留為
`style.library_record`，並將原始 `prompt` 不改寫地寫入 `style.reference_prompt`；不能只留下
id 或由 Agent 濃縮成一句風格摘要。接著寫入配色、字體階層、裝飾語言、構圖原則、人物策略與
禁止項。Cover、Carousel 與 Landing Page 的每張示意圖與正式圖都帶入固定 Visual DNA 前綴與後綴；
Concept Card 若與來源衝突，必須另寫 `style.resolved_design`，原始記錄僅供稽核、正式生圖只讀有效 DNA。
系列感不能靠每張圖重新猜測。schema、來源忠實度與 Prompt Stack 見
`references/visual-dna.md`。

### 3.5 輪播圖卡的四道確認關卡（多張系列版位必要）

`carousel`（低密度輪播圖卡）與 `carousel-info`（高密度輪播圖卡）必須依下列順序
執行。**前一關未獲使用者明確確認，不得進入下一關。**

1. **首張展示提案確認**：A（挑編號）或 B（描述偏好）各提供 **1 組** Slide 01
   展示圖與完整提示詞；C（你決定）提供 **3 組**最大差異化的 Slide 01 展示圖與
   完整提示詞，使用者選定其中一組後才鎖定 `visual-dna.yaml`。首張展示圖是最終
   全套生圖前唯一允許的圖片產出，必須透過 `image-generator` 交棒產生。
2. **文本大綱確認**：依文章結構或知識點決定 N，先在內部一次完成全部 N 張提示詞計畫，
   但只向使用者列出可校稿的文本大綱。每張不可只給標題或方向，欄位契約見
   〈輪播文本大綱共同欄位〉。
3. **全套提示詞確認**：若第 2 關文字未改，直接提出同一份已完成的提示詞計畫做總檢；
   若文字有改，只重算受影響張次後，再提出整套更新版。這不是第二次規劃；此階段不得
   產出正式成品圖。高密度 `carousel-info` 的每組提示詞另須使用六段輕量結構，讓畫布、
   共用 DNA、逐字文本與禁項可被逐段校稿，但不把構圖鎖成固定模板。
4. **正式生圖**：只有第 3 關獲確認後，先以
   `scripts/validate_carousel_approvals.py` 驗證 `briefs/approval-log.md`，通過後才交棒
   `image-generator` 產出整套 N 張成品；高密度每張生成後必須再以
   `scripts/validate_image_aspect.py --ratio 4:5` 檢查實際像素比例。首張展示圖只用於確認；
   無論文字與視覺 DNA 是否改動，正式生成都必須重生 Slide 01。

每個輪播任務從 `assets/carousel-approval-log-template.md` 建立
`briefs/approval-log.md`，記錄第 1–3 關的 `pending`、`confirmed` 或
`revisions-requested` 狀態與確認日期。單張版位（cover）不採用這套四關流程。

### 3.5.1 輪播文本大綱共同欄位與一次規劃規則

第 2 關的目的，是讓使用者在提示詞與生圖之前，逐張校訂所有會出現在圖卡上的文字。
因此 `carousel` 與 `carousel-info` 的每一張文本大綱都**必須**使用相同五欄位：

1. **主標題**：本張第一閱讀層。
2. **副標題**：讓讀者不讀原文也能理解本張命題。
3. **核心金句**：本張最應被記住的一句話。
4. **內文重點／內容說明**：2–3 個可編修的重點或說明句。
5. **氣氛裝飾文字**：2–3 組、只用 `visual-dna.yaml` 的 `language.accent`；它是文字內容，
   不是事後由生圖端任意補的裝飾。

文本大綱以 `## Slide 01` 這類逐張區塊呈現；不得只給表格欄位名稱或「副標題方向」。
低密度 `carousel` 的第 2 關另有固定格式：每張必須明示六段正式輸出結構中的第 2 項
`### 1. 文本內容`，並在該段填完以上五欄。色彩、字體、佈局與規格則留到第 3 關的完整
五層 Brief，不在第 2 關混入，以便使用者專注修文字。

低密度 `carousel` 的 N 固定為 **8–12 張**：Hook、The Gap、The Vision、Transformation、
Social Proof／Authority、How／Action、Final Call 七個敘事角色不可合併；只有 The System
可依文章的獨立知識點收斂為 1 張或擴展為 5 張。因此 8 張是有效下限，10 張是 The System
有 3 個知識點時的預設，12 張是有效上限。高密度 `carousel-info` 仍依知識點決定張數，
不沿用這個固定區間。

**一次規劃、兩段式揭露**：第 2 關開始前，AI 必須依已鎖定的 `visual-dna.yaml` 與全套
文本內容，在內部完成 N 張提示詞計畫並存為 `briefs/.{placement}-prompt-plan.md`；該檔不在
第 2 關展示。若使用者確認文本無修改，第 3 關直接把同一份計畫轉成
`briefs/{placement}-full.md` 提出總檢，不得再另起一輪重新規劃。若使用者修改某張文字，
只更新該張（以及確實受共用內容影響的張次）的計畫，然後仍將全套最新版本提出整體確認。

呈現第 2 關前必須執行兩個結構驗證：

```text
scripts/validate_carousel_outline.py --placement carousel briefs/carousel-outline.md
scripts/validate_carousel_prompt_plan.py --placement carousel briefs/carousel-outline.md briefs/.carousel-prompt-plan.md
scripts/validate_carousel_outline.py --placement carousel-info briefs/carousel-info-outline.md
scripts/validate_carousel_prompt_plan.py --placement carousel-info --require-structured-high-density briefs/carousel-info-outline.md briefs/.carousel-info-prompt-plan.md
```

驗證通過只代表欄位與提示詞計畫齊全，不代表已獲使用者確認；仍須等使用者明確確認後，
才可把 `briefs/approval-log.md` 的 `文本大綱` 更新為 `confirmed`。

### 3.6 Cover 封面的三道確認關卡（單張版位必要）

`cover` 是單張最終成品，不需要輪播的文本大綱，但與其他圖卡一樣必須先完成圖面示意。
Cover 必須依序完成：

1. **視覺方向與人物確認**：完成 Phase 2.5 的風格與人物選項。
2. **Cover 圖面示意確認**：A／B 各提供 1 張、C 提供 3 張同一內容錨點的 Cover 示意與完整提示詞；
   選定或確認後才鎖定最終 DNA。
3. **最終 Cover 提案與提示詞確認**：依已確認示意提出唯一完整 Prompt，取得明確確認。
4. **正式生圖**：先以 `scripts/validate_cover_approvals.py` 驗證
   `briefs/cover-approval-log.md`，通過後才交棒 `image-generator`。提案或提示詞一經
   修訂，必須回到圖面示意或最終 Prompt 關重新確認。

每個 Cover 任務從 `assets/cover-approval-log-template.md` 建立
`briefs/cover-approval-log.md`，記錄三道確認關卡與正式生圖狀態。

### 3.7 極簡概念知識圖卡（Concept Card，可選比例）

`concept-card` 是「一個主標題＋一句副標題＋一個核心視覺隱喻」的單張圖卡；比例由使用者選定。它的目的
是讓讀者一眼理解原文的一個抽象原理，而不是吸引點擊的文章封面，也不是涵蓋全文的知識摘要。

1. 先依 `references/placements/concept-card.md` 完成文章分析，定義唯一核心命題與必須畫出的
   語意；原文其餘案例、步驟、工具與背景明確列為不放入的資訊。
2. **先確認視覺語言與有效 DNA**：使用者選擇 Style Library、描述偏好或請設計師提案時，
   每個候選都必須以中文呈現完整 DNA 摘要（色彩、線條、字體、構圖語彙、保留與排除特徵），
   不是只有「勇敢先驅」之類的名稱。Style Library 必須附既有預覽圖；設計師提案必須附三張
   可比較的 DNA 卡。使用者確認後才鎖定風格 DNA。
3. **再提出 DNA 合併的三個圖像方案與比例**：三案都必須把已確認 DNA、不同視覺隱喻、
   可編輯的繁中圖中文字腳本、具體物件、動作、遮字語意與構圖策略放在同一份格式化方案內。
   使用者在此關同時選定方案與 `16:9／1:1／4:5／9:16` 或自訂比例；不得先用脫離 DNA 的
   隱喻名稱要求選擇，也不得形成 3×3 矩陣。
4. **中文格式化最終 Prompt 確認**：以輪播／Landing Page 同樣可校稿的輕量結構，提出
   任務與畫布、文字腳本、有效 DNA、視覺語意、設計自由度、禁止項與驗收；格式化是為了核對，
   不是把生圖模型鎖成僵硬版型。這張單一圖卡不另產生內容預覽圖；已確認的合併方案與最終 Prompt
   已完整揭露圖文腳本、視覺隱喻、構圖和比例。
5. 正式生圖前以 `scripts/validate_concept_card_approvals.py`
   驗證 `briefs/concept-card-approval-log.md`；通過後才交棒 `image-generator` 生成最終 1 張。

Concept Card 的 `visual-dna.yaml` 強制 `person.mode: none`；不得詢問人物、預留真人空位或畫
角色插畫。圖內只允許繁體中文主標題、副標題與最多 3 個必要標籤；無英文、日文 Ashirai、
Logo、簽名、浮水印或額外文案。

若 Concept Card 選定 Style Library，保留完整 `style.library_record`／`style.reference_prompt` 作為
不可改寫的來源稽核層；在使用者確認視覺語言、提出 DNA 合併方案前，另完成 `style.resolved_design` 的保留特徵、排除特徵、
優先權與有效風格描述。正式生圖只能使用有效 DNA，不能把原始 Prompt 與 Concept Card 硬限制
同時注入、再期待下游自行判斷。

### 3.8 全文章最高密度知識圖卡（9:16）

使用者提供完整文章並要求「知識圖卡」、「盡量全部包含」或「最高密度」時，路由為單張
**9:16 全文章知識圖卡**，不是 `carousel`／`carousel-info`，不套用輪播的敘事張數規則，但仍
套用共同的內容範圍 → 三條風格路徑 → 1／3 張圖面示意 → 完整 Prompt → 正式生圖流程。

生成前必須讀 `references/placements/high-density-knowledge-card.md`，並建立
`briefs/knowledge-card-content.md`，以故事／問題情境、心理機制／原因、核心框架／判斷法、行動方法、
結論／核心金句五類完整映射原文。接著交給 `image-generator`，並要求其依
`references/high-density-knowledge-card.md` 建立逐字 Prompt、執行內容計畫驗證與實際 9:16 像素
驗收。需要既有風格段落時，讀 `references/prompts/high-density-knowledge-card-prompts.md`；插畫、
箭頭、分隔線與器物只能導引閱讀，不能取代原文的重要論點。

這個版位必須完成共同流程後才可正式生成，**但不得把完整文章縮成標題、金句和三個泛泛摘要**。生成後若發現缺漏
故事、原因、框架、行動或結論其中任何一類，或比例／文字白名單不通過，必須只針對該缺口重生，
不得靜默交付。

### 3.9 Landing Page HTML 排版（第四週，上游自動繼承）

`landing-page-html` 是 Landing Page 流程的**第四週**：把第三週已確認的 Landing Page 圖像與
圖片配置表，與原始文案合併成可直接貼入 CMS 的**完整單一 HTML**。Part 只作內部防漏與檢查。
它是本 skill 唯一允許輸出
HTML 的版位，設計哲學固定為 **Every Section Serves Reading Flow**：每個區塊的排版型態都
服務該區塊的閱讀停留點與轉換推進任務，不是美學裝飾。

分工：分段 HTML 依全域 `landing-page` skill 的 CMS HTML 模式
（`landing-page/references/cms-html-mode.md`）產出，合併前必須通過它的 `check_page.py`；
本版位負責上游繼承、自動風格校準、確認紀錄、合併、圖片置換與發布詢問。銜接細節見
`references/placements/landing-page-html.md`〈與 landing-page 的分工〉。

第一階段先驗證第三週交付。`source-copy.md`、confirmed 圖片配置表、配置表列出的正式圖像與
confirmed `visual-dna.yaml` 齊全時，前三項直接自動產生並記為 `inherited`，不得停下來提問：

1. **區塊清單**：解讀文案結構，列出順序、區塊名稱、區塊功能與閱讀停留點；只列原文實際
   存在的區塊。
2. **站位符命名**：對照圖片配置表補上 `[IMG-Hero]`、`[IMG-Pain-01]` 這類命名，並列出數量、
   視覺功能、比例、`placement_role`、`html_relationship`、`text_ownership` 與
   `mobile_behavior`；第三週已有正式圖時另附檔案路徑。
3. **自動風格校準**：由 `visual-dna.yaml`、正式圖片、配置角色與參考頁推導五色票，以及字體、
   表面、圓角、邊框、陰影、留白與圖片處理，寫入 `landing-page-html-style-calibration.md`；
   不再詢問風格校準 A／B／C 或色票確認。
4. **CMS 與排版模式**：CMS 部署模式 A 內嵌 `<style>`／B inline style／C 兩種都產出；排版模式
   A 互動（逐區塊、每區塊 2 種型態建議）／B 一鍵（AI 自動配置並補上可調整提示）。
5. **排版型態配置**：從 Z-Pattern／F-Pattern／Split-Screen／Asymmetric／Card Grid／Zig-Zag／
   單欄卡片列表中，為每個區塊指定型態；相鄰區塊不得同型態。

缺少完整第三週交付時，只對缺項使用原有確認流程；已驗證項目仍記為 `inherited`。第四週只需
確認 CMS 與排版模式及排版型態配置。前三項為 `inherited` 或 `confirmed`，後兩項為
`confirmed` 後，先建立 Part 計畫，執行

```text
scripts/validate_landing_page_html_approvals.py briefs/landing-page-html-approval-log.md
```

取得 `PASS` 後，把 Part 當成內部防漏單位依序寫入檔案；每段輸出前完成文案完整性、CMS
相容性、可維護性、風格與圖片角色四項自我檢查。**不得把中間 HTML codeblock 貼進對話，不得等待使用者回覆
「繼續」**；應自動完成全部 Part、合併單一 HTML、置換正式圖像並驗收後，才回報最終檔案。

分段輸出完成後，依序執行：**宣告全部 Part 完成 → 合併存檔 → 圖片置換 → 完整單檔驗收**。
合併只串接已確認的 Part 並補上文件外殼，不重寫
內容；圖片置換後必須驗收站位符全數對應、無殘留 `placehold.co`、無中文 `src`、數量與比例
符合配置表。完成後只回報成品摘要、檔案路徑、大小與驗收結果。

發布詢問放在完整 HTML 與圖片驗收完成之後，**不得打斷 HTML 生成流程**。最終成品回報後，
詢問一次是否發布，並提供 A 原生 Site／B Netlify／C Firebase Hosting／D GitHub Pages／
E 不發布五個選項；使用者選定前不得建立任何遠端資源或執行部署指令。Netlify 交棒全域
`netlify-deploy`；Firebase 與 GitHub Pages 直接用各自 CLI，沒有既有專案或 repo 時先問。
**發佈與存取權限變更一律需要使用者明確同意**：原生 Site 預設私有、事後可改公開；
Netlify／Firebase／GitHub Pages 部署即公開，同意閘門必須在**部署前**完成。

每個任務從 `assets/landing-page-html-approval-log-template.md` 建立
`briefs/landing-page-html-approval-log.md`。完整流程、排版型態選擇庫、輸出範例與硬限制見
`references/placements/landing-page-html.md`。

### 4. 產出設計提案

依 placement 檔指定的模板輸出。輪播版位必須優先遵守上述四道確認關卡；Cover 與 9:16 高密度知識圖卡
必須優先遵守各自的三道確認關卡；Concept Card 必須遵守 DNA、合併方案與比例、中文最終 Prompt
三道確認關卡；除非該 placement 另有規定，一律：

- 方案組數依步驟 2 收斂規則：使用者已選定風格（A/B）→ **1 組方案**忠實
  呈現選定風格；使用者說「你決定」（C）→ 3 組「勇敢先驅 / 保守 / 革命性」
  最大差異化方案，三組視覺必須有明顯差異。
- 每組各自用 codeblock 包住方便複製。
- 每組先過減法檢查再寫模板。

### 5. 交棒

除共同流程的 1／3 張圖面示意、輪播第四關、Cover 完成三項確認後、Landing Page 圖卡已通過
「結構與優先順序／圖片數量／風格與圖面示意／全套 Prompt」四項確認後、Concept Card 完成
「視覺語言與 DNA／DNA 合併圖像方案與比例／最終 Concept Card Prompt」三項確認後、9:16 高密度卡完成其內容覆蓋、
風格與圖面示意、完整 Prompt 三項確認後，以及單畫布資訊圖完成「資料與文字／風格與底圖示意／最終 Prompt」三項確認後的
正式生圖交棒外，不生圖；除資訊圖的原生疊字外不組版。輪播第四關前必須通過
`scripts/validate_carousel_approvals.py briefs/approval-log.md`；Cover 正式生圖前必須通過
`scripts/validate_cover_approvals.py briefs/cover-approval-log.md`。Landing Page 圖卡的確認
記錄與驗收詳見 `references/placements/landing-page.md`。Landing Page 圖卡交棒前必須通過
`scripts/validate_landing_page_approvals.py briefs/landing-page-approval-log.md`；交棒契約見
`references/handoff-contracts.md`。Concept Card 交棒前必須通過
`scripts/validate_concept_card_approvals.py briefs/concept-card-approval-log.md`。9:16 高密度卡
交棒前必須通過 `scripts/validate_high_density_knowledge_card_approvals.py`
`briefs/knowledge-card-approval-log.md`。單畫布資訊圖交棒前必須通過
`scripts/validate_infographic_approvals.py briefs/infographic-approval-log.md`，流程見 `references/placements/infographic.md`。

`landing-page-html`（第四週）是第三週接到全域 `landing-page` CMS 模式的銜接版位：它接收第三週的
`source-copy.md`、`briefs/landing-page-image-counts.md`、正式圖檔路徑與 `visual-dna.yaml`，
完整時自動繼承上游並完成完整風格校準；CMS 與排版模式仍須詢問一次，選定後持續完成。
缺項才補確認。通過
`scripts/validate_landing_page_html_approvals.py` 的實際檔案證據檢查後，依 `landing-page` CMS 模式
寫出分段 HTML 並通過其交付檢查。

## 萃取風格（把參考圖收進風格庫）

跟上面五步驟主流程平行的獨立功能：給一張參考圖，用固定模板描述它的
設計風格，經使用者確認後併入本機風格庫，未來 `recommend_styles.py`
就能直接篩到，不必每次重新分析同一張圖。

完整模板、欄位映射、確認關卡與寫入步驟見
`references/style-extraction.md`，不要另外發明格式或跳過確認直接寫入。

## 輸出位置

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── visual-dna.yaml
└── briefs/<placement>-<variant>.md
```

沒有 `100_Todo/` 時使用最接近的專案本地輸出資料夾，並在回報中寫明實際路徑。

## 硬規則

1. 只產出 brief、確認狀態與交棒資料；不自行選擇生圖 provider、不寫 HTML、不組頁面。
   **唯一例外是 `landing-page-html`（第四週）**：該版位以內部 Part 防漏，正式產出為已置換圖片的完整單一 HTML，受硬規則 21
   與 `references/placements/landing-page-html.md` 的獨立限制約束；其餘版位不得援引此例外。
   所有版位僅能在完成內容／語意範圍與暫定風格後，交棒產出 A／B 的 1 張或 C 的 3 張圖面示意；
   示意確認與完整 Prompt 確認前，不得交棒正式成品圖。版位個別的額外確認由
   `references/card-generation-flow.md` 與各 placement 檔定義。
2. 不輸出 Midjourney / Stable Diffusion 的單段指令語法（`/imagine` 等）。
   輸出預設是結構化提案文件；高密度 `carousel-info` 以六段輕量結構保留自然語言彈性，
   但指令語法仍然禁止。
3. 不自動加入 Logo、簽名、品牌名、作者名或浮水印，除非使用者明確要求。
4. 主標題與副標題一律台灣繁體中文。裝飾文字只能使用 style 檔 `accent_language`
   指定的那一種語言，且不得三語混用。
5. 一組方案最多 2-3 組裝飾文字、2-4 種裝飾元素、3 個主要視覺區塊。
   （呈現層規則，版位檔可明文放寬——`carousel-info` 與全文章最高密度 9:16 知識圖卡
   把構圖區塊與裝飾數量交給生圖端自由發揮，但文字覆蓋與可讀性不可放寬。）
6. 背景必須退後：可有質感，不可有搶走主標題的可辨識細節。
7. 只使用使用者提供的文章內容。不從記憶、人設或其他專案補料。
8. 風格校準是必要步驟；圖卡生圖版位依各自關卡互動確認。`landing-page-html` 例外採內部
   自動風格校準：沿用第三週 DNA、正式圖片、配置角色與參考頁，不為校準停下詢問。
   非互動環境可改走「無偏好」草案並明說，但輪播圖卡與 Cover 都不得自動跨越任何確認關卡或正式生圖。
9. 所有文字必須有容器或陰影保護，複雜背景中仍須清晰。核心金句每組必填。
   （前半同屬呈現層規則，版位檔可明文放寬；風格校準與知識點清晰不可放寬。）
10. 風格庫與角色設定若含第三方、付費課程或個人資產，不得複製進本 skill、
    public repo 或 LazyPack；只保留讀取機制與路徑指標。
11. 啟用「預留真人空位」時，無人物鐵則優先於所有其他規則：生圖不得畫出任何
    人物、人臉、人體或剪影。啟用「角色插畫」時反之，不得寫入任何 No Person 指示。
12. 萃取風格寫入本機風格庫前必須先用 `--dry-run` 給使用者看最終內容並取得
    明確同意，不可靜默寫入；未經確認不得移除 `--dry-run` 正式執行。
13. 萃取新增的風格一律標記 `origin: 自訂`，只能用 `add_style.py` 附加寫入，
    不得覆寫既有 id 或竄改課程來源的既有筆數。
14. 傳給生圖端（image-generator）的指令中，語言依 `visual-dna.yaml` 的
    `language` 區塊映射，不得寫死：標題固定宣告 Traditional Chinese；
    點綴文字宣告 `language.accent` 對應的語言；對 `language.forbidden` 的
    每種語言加入明確否定提示；且不得以「{語言} typography / {語言} text」
    的形式提到 forbidden 語言（會誘發生圖模型產生該語言文字——實測
    `Japanese typography` 會招來日文假名）。完整映射見
    `references/handoff-contracts.md` 的「語言映射契約」，所有版位一體適用。
15. 使用者在風格校準回覆 A（挑編號）或 B（描述偏好）後，先建立暫定 DNA 並產出 1 張
    圖面示意；C（你決定）產出 3 張最大差異化示意。只有使用者確認示意後才能鎖定
    最終 DNA；不得只用文字提案跳過可見比較。**Concept Card 例外**：DNA 先以 Style Library 既有預覽圖
    或完整 DNA 卡確認，之後以三個 DNA 合併方案與最終 Prompt 校稿，不產生內容圖面示意。
16. **多張系列版位四關流程**：`carousel` 與 `carousel-info` 必須依序完成：首張展示
    提案與提示詞確認 → 全套文本大綱確認 → 全套 N 張正式提示詞確認 → 正式生圖。
    第 2 關每張均須完整列出「主標題／副標題／核心金句／內文重點／氣氛裝飾文字」；
    低密度並須使用六段結構中的 `### 1. 文本內容`、固定 8–12 張，且只能伸縮 The System
    的 1–5 張知識段落，不得只給標題或方向；高密度每張提示詞必須有「任務與畫布／共用
    視覺 DNA／本張文字（逐字）／本張視覺方向／設計自由度／不可違反與驗收」六段，
    不限制固定版面。第 2 關先完成
    全套提示詞計畫，只延後對使用者揭露；文字未改時第 3 關直接提同一份計畫，有改才更新
    受影響提示詞。A／B 在第一關提供 1 組展示提案；C 在第一關提供 3 組展示提案並由
    使用者選定 1 組；**不得跳過任何確認關卡，也不得在第 3 關前產出正式成品圖。**
    高密度正式 PNG 生成後另須以 `validate_image_aspect.py --ratio 4:5` 驗收實際像素比例；
    不通過時不可靜默交付、裁切或拉伸。
17. **Cover 單張三關流程**：`cover` 必須依序完成視覺方向與人物確認 → 1／3 張 Cover
    圖面示意確認 → 最終 Cover 提案與提示詞確認 → `validate_cover_approvals.py` 通過 → 正式生圖。
    A／B 產出 1 張示意；C 產出 3 張。示意不是正式成品，不得在最終 Prompt 確認前生圖。
18. **Concept Card DNA 優先三關流程**：`concept-card` 必須依序完成完整中文 DNA 的風格確認（Library 的
    5 個候選與預覽、使用者偏好、或三張完整 DNA 卡）→ 同一 DNA 合併的三個可修改圖像方案與比例
    → 中文格式化最終 Concept Card Prompt →
    `validate_concept_card_approvals.py` 通過 → 正式生圖。它固定 `person.mode: none`，不詢問人物；
    不得在 DNA 確認前要求選擇脫離視覺語言的隱喻，也不得把風格、隱喻混成 3×3 矩陣，或把長內容
    知識圖卡的全文覆蓋要求帶入。Concept Card 不產生內容預覽圖，也不得用同內容草稿要求第二次視覺確認。
    若來自 Style Library，原始記錄只作稽核，必須以
    `style.resolved_design` 先完成衝突解析，並以 `validate_visual_dna.py --placement concept-card`
    驗證後才可提出最終 Prompt 或正式生圖。
19. **風格庫對齊與自由發揮分流（路徑 A/B vs 路徑 C）**：
    - **路徑 A（挑編號 #001–#100）與路徑 B（描述偏好）**：AI 必須嚴格對齊既定風格庫 `knowledge/card-style-library/styles.yaml` 中的文檔描述 (`desc`)、特徵 (`chars`) 與 Prompt，並調閱 `previews/{id:03d}.jpg` 實體預覽圖檔（路徑 A 對應指定編號；路徑 B 搜尋比對最近似的風格編號 #N），據以建立 `visual-dna.yaml`、Briefs 與 Prompt，嚴禁脫離參考資料自創不相干的風格或構圖元素。
    - **路徑 C（「你決定」）**：由 AI 完全自由發揮設計創意，依據創新維度軸線設計 3 組最大差異化（勇敢先驅 / 保守 / 革命性）的創新視覺提案，不受風格庫既有文檔與圖像約束。
    - **來源忠實度與跨版位一致性**：路徑 A 的 `visual-dna.yaml` 必須以 `style.library_record` 保留完整風格庫記錄，並以 `style.reference_prompt` 保存原始 Prompt；Cover、Carousel、Landing Page 的示意圖與所有正式圖都必須使用同一份三段式 Prompt Stack（固定 DNA 前綴／本張內容／固定風格與否定後綴）。在第一張示意或任何正式生圖前，先以 `scripts/validate_visual_dna.py --library <styles.yaml> <visual-dna.yaml>` 驗證來源內容未漂移。
    - **Concept Card 的來源／有效 DNA 分層**：選定 Style Library 時同樣完整保留原始記錄，但它們為 `audit-only`；先依 Concept Card 硬限制、使用者已確認錨點、來源相容特徵、通用規則建立 `style.resolved_design`。Concept Card 生圖只帶入有效 DNA，且必須以 `scripts/validate_visual_dna.py --placement concept-card --library <styles.yaml> <visual-dna.yaml>` 通過驗證。
20. **全文章最高密度知識圖卡**：完整文章的 9:16 知識圖卡必須先讀
    `references/placements/high-density-knowledge-card.md`、完成五類內容覆蓋與逐字文本計畫、風格
    與 1／3 張圖面示意、完整 Prompt 確認後才交棒 `image-generator`；不可把原文改成只含標題、
    金句與少數摘要的圖卡。生成後須檢查五類覆蓋、文字白名單、閱讀層級與實際 9:16 比例；
    缺一類內容、出現未核准外語招牌、或比例不符都不得交付。
    詳細契約由 `image-generator/references/high-density-knowledge-card.md` 定義，三個 Agent 共用同一份
    計畫與驗收。
21. **Landing Page HTML 排版（第四週）**：`landing-page-html` 先檢查第三週交付契約。若
    `source-copy.md`、已確認的圖片配置表、配置表列出的正式圖像與已確認的 `visual-dna.yaml`
    都存在，直接自動產生區塊清單、站位符對照、五色票與完整風格校準檔；校準必須涵蓋字體、
    表面、圓角、邊框、陰影、留白、圖片處理與配置表的四個角色欄位，將上游衍生狀態記為
    `inherited` 或 `auto-completed`；**不得要求使用者再次確認，也不得再詢問風格校準 A／B／C**。
    CMS 與排版模式仍須詢問一次；使用者已選定時不得重問。選定後不再逐區確認或在 Part 之間
    停等。缺少完整第三週產物時，才針對無法從現有檔案推定的必要缺項走
    補缺確認流程。通過 `validate_landing_page_html_approvals.py` 後才開始分段輸出 HTML；驗證器
    必須實查 `inherited` 所引用的上游檔案，不得把狀態字串本身當成證據。分段 HTML 寫在任務資料夾的 `cms-html/`，合併前必須通過 `landing-page` 的 `check_page.py`。使用者提供的文案必須
    100% 保留：禁止摘要、濃縮、改寫、刪段、合併、補寫原文沒有的銷售文案，或用「以下略」
    「其餘同上」「請自行補上」取代內容。HTML 必須語義化（濫用 `<div>` 視為失敗）、禁止任何
    CSS 框架、採緊湊間距、相鄰區塊不同排版型態；圖片站位符 `src` 必須是英文 URL 並附
    `<!-- [IMG-XXX] | 比例 | 視覺功能 -->` 註解。Part 只作內部防漏與檢查，不在對話貼程式碼或
    等待「繼續」；C 模式先完成全部內嵌 style 再做 inline style。自動完成全部 Part 後，合併
    單一 HTML 並置換正式圖像；合併只串接已檢查的 Part 並補文件外殼，不重寫內容。圖片置換後必須驗收站位符對應、
    無殘留 `placehold.co`、無中文 `src`、數量與比例符合配置表。完成單一 HTML 並回報成品後，
    才詢問一次發布目標
    （A 原生 Site／B Netlify／C Firebase Hosting／D GitHub Pages／E 不發布），選定前不得建立
    任何遠端資源或執行部署指令。**發佈與存取權限變更需使用者明確同意**：原生 Site 預設私有；
    Netlify／Firebase／GitHub Pages 部署即公開，同意閘門必須在部署前完成。不代為串接網域、
    金流、表單後端或追蹤碼。
    硬規則 4、5、9 的圖內文字配額與生圖語言映射不適用本版位——它處理的是 HTML 上的原文。

## 擴充

新增版位：在 `references/placements/` 新增一個檔案，寫明輸入、輸出模板、
數量、比例與該版位特有的減法檢查。本檔不需要修改。

新增風格：在 `references/styles/` 新增一個檔案，或直接引用風格庫的 id。
風格檔至少要有 `visual_grammar`、`primary_language`、`accent_language`、
`forbidden_languages`。

## Agent 執行

- **Shared steps**：文章解析、內容／語意範圍、三條風格路徑、圖面示意、visual DNA、
  提案模板、減法檢查、輸出路徑與驗證標準三個 Agent 完全相同；Concept Card 的差異是先鎖 DNA，
  再交出可修改的合併方案與最終 Prompt，不產生內容預覽圖。
- **Codex adapter**：以編號清單呈現 5 個候選，並附預覽圖的絕對路徑供使用者開啟。
- **Claude adapter**：同樣輸出編號清單，並額外用原生檔案傳送把 5 張預覽圖直接呈現；
  結果契約與編號清單一致。
- **AntiGravity adapter**：同 Codex，以編號清單加絕對路徑呈現。
- **Fallback**：任一 Agent 無法內嵌顯示圖片時，仍必須給出預覽圖的絕對路徑，
  不可略過視覺比較這一步而直接替使用者決定。
- **Verification**：候選數量為 5、每個都有推薦理由與可存取的預覽圖路徑；除 Concept Card 外的版位均有
  A／B 的 1 張或 C 的 3 張圖面示意與明確確認；Concept Card 必須驗證完整 DNA、三個格式化合併方案與
  中文最終 Prompt，且只生成一次正式圖；輪播第 2 關
  必須先以 `validate_carousel_outline.py` 驗證每張五個文本欄位（低密度另驗證
  `### 1. 文本內容`），再以 `validate_carousel_prompt_plan.py` 驗證提示詞計畫與大綱張次
  一一對應（高密度加 `--require-structured-high-density` 驗證六段提示詞）；並保留首張展示、
  文本大綱、全套提示詞三次明確確認紀錄；Cover 與 9:16 高密度卡保留內容／方案、圖面示意、最終 Prompt 的確認紀錄；
  Concept Card 保留 DNA、合併方案與比例、最終 Prompt 的確認紀錄；`landing-page-html` 保留上游繼承證據與第四週決策紀錄，
  並在輸出第一段 HTML 前通過 `validate_landing_page_html_approvals.py`；單畫布資訊圖保留資料與文字、風格與底圖示意、最終 Prompt 的確認紀錄，最終 PNG 由 `validate_infographic.py --approvals` 驗收。各自的生圖前驗證器通過後才可交棒；高密度正式 PNG 另須
  通過 `validate_image_aspect.py --ratio 4:5` 才可交付。
- **萃取風格**：三個 Agent 共用同一套模板與 `add_style.py` 呼叫方式；差異只在
  呈現填好模板的方式（見 `references/style-extraction.md` 的 Agent 執行）。
  寫入前一律先跑 `--dry-run`，使用者同意後才移除該旗標正式寫入。

## 參考檔

- `references/README.md`：依版位、共用設計系統、Prompt 資產與工具分類的完整索引。
- `references/card-generation-flow.md`：一般圖卡的三條風格路徑、圖面示意、Prompt 確認與正式生圖主幹，以及 Concept Card 的 DNA 優先例外。
- `references/style-library.md`：風格庫位置、schema、篩選與選單流程。
- `references/visual-dna.md`：`visual-dna.yaml` schema 與系列一致性規則。
- `references/style-extraction.md`：萃取風格模板、欄位映射與寫入風格庫流程。
- `references/handoff-contracts.md`：交棒給 image-generator / social-cards / landing-page。
- `references/landing-page-mini-copy.md`：沒有既有文案時的 Mini-Landing Page 逐題訪談與短版文案契約。
- `references/placements/landing-page.md`：Landing Page 圖卡版位（第三週）；既有文案的結構解讀、
  圖片數量確認、風格校準與結構化 Prompt 契約。
- `references/placements/landing-page-html.md`：Landing Page HTML 排版版位（第四週）；把已確認的
  圖像與圖片配置表和原始文案合併成完整單一 CMS HTML，含完整第三週自動繼承、缺項補確認、排版型態選擇庫、
  內部分段檢查與文案完整性硬限制。
- `references/placements/concept-card.md`：極簡概念知識圖卡版位；完整 DNA、DNA 合併的三個可修改圖像方案與可選比例、
  中文最終 Prompt 確認與單次正式生圖契約。
- `references/placements/high-density-knowledge-card.md`：全文章最高密度 9:16 知識圖卡的版位邊界、
  必讀順序與 Card Style Library 分類界線。
- `references/prompts/high-density-knowledge-card-prompts.md`：9:16 高密度知識圖卡可選用的兩段既有
  風格 Prompt。
- `references/placements/cover.md`：封面版位（課程封面、文章封面、縮圖）。
- `references/placements/carousel.md`：低密度輪播圖卡版位（1:1 連續敘事 Carousel，
  固定 8–12 張；只伸縮 The System 的 1–5 張知識段落。固定四關：首張展示提案 →
  文本大綱 → 全套五層提示詞 → 正式生圖）。
- `references/placements/carousel-info.md`：高密度輪播圖卡版位（4:5 直式 Info Carousel，
  一張一個知識點。固定四關：首張展示提案 → 文本大綱 → 全套六段輕量結構提示詞 →
  正式生圖；鎖畫布／文字／風格／禁項，版面與裝飾交給生圖端自由發揮）。
- `image-generator/references/high-density-knowledge-card.md`：全文章最高密度 9:16 知識圖卡的
  內容覆蓋、逐字 Prompt、三 Agent adapter 與生圖後驗收契約。
- `references/placements/cover-person.md`：封面人物選項。模式 P 預留真人空位
  （生圖不畫人）、模式 C 角色插畫（生圖要畫人），兩者互斥。
- `references/styles/japanese-modern.md`：日系現代風格（繁中主體、英文點綴）。
- `scripts/recommend_styles.py`：從風格庫篩出候選並輸出預覽圖路徑。
- `scripts/add_style.py`：把萃取的新風格附加寫入風格庫的 `styles.yaml`。
- `scripts/validate_carousel_workflow.py`：驗證兩種輪播圖卡都保有四道確認關卡。
- `scripts/validate_carousel_outline.py`：驗證第 2 關逐張文本大綱的共同五欄位；低密度
  另驗證六段結構中的 `### 1. 文本內容`。
- `scripts/validate_carousel_prompt_plan.py`：驗證內部提示詞計畫與文本大綱的張次完全對應。
- `scripts/validate_image_aspect.py`：驗證正式圖片的實際像素比例（PNG、JPEG、WebP）；高密度輪播固定 4:5。旁邊裝了
  `image-generator` 時直接交給它的同名腳本（唯一實作），沒裝時用內建的同等版本。
- `scripts/validate_carousel_approvals.py`：正式生圖前驗證任務的前三次使用者確認。
- `scripts/validate_cover_workflow.py`：驗證 Cover 封面保有風格、圖面示意與最終 Prompt 三道確認關卡。
- `scripts/validate_cover_approvals.py`：正式生圖前驗證 Cover 的三次使用者確認。
- `scripts/validate_concept_card_workflow.py`：驗證 Concept Card 的 DNA 優先、可修改合併方案、可選比例、中文最終 Prompt 與單次正式生圖流程。
- `scripts/validate_concept_card_proposals.py`：驗證每個 Concept Card 合併方案都具有可修改的文字腳本、視覺語意、DNA、比例與修改影響欄位。
- `scripts/validate_concept_card_approvals.py`：正式生圖前驗證 Concept Card 的三次確認。
- `scripts/validate_landing_page_workflow.py`：驗證 Landing Page 圖卡的文案入口、四道確認與圖面示意流程。
- `scripts/validate_landing_page_approvals.py`：正式生圖前驗證 Landing Page 圖卡的四次確認。
- `scripts/validate_landing_page_html_workflow.py`：驗證第四週 HTML 排版保有上游自動繼承、
  缺項補確認、排版型態決策與分段輸出契約。
- `scripts/validate_landing_page_html_approvals.py`：輸出第一段 HTML 前驗證上游繼承證據與第四週決策。
- `scripts/validate_high_density_knowledge_card_workflow.py`：驗證 9:16 高密度知識圖卡的風格、圖面示意與最終 Prompt 流程。
- `scripts/validate_high_density_knowledge_card_approvals.py`：正式生圖前驗證 9:16 高密度知識圖卡的三次確認。
- `references/placements/infographic.md`：單畫布資訊圖版位；語意與版型配對、內容量、字數與縮圖字級、plate 禁項段、確認關卡與轉圖。
- `scripts/validate_infographic.py`：資訊圖唯一入口：規格驗證、生圖提示詞、分區底圖合成、原生疊字 SVG、Chrome 轉 PNG 與成品核對。
  它會呼叫 `infographic_advice.py`（只提醒的規格檢查）、`infographic_plate.py`（提示詞、AI 圖紀錄、合成）與
  `infographic_render_audit.py`（量實際畫面、比對成品、OCR）。畫面要 `infographic_stops.py`（封存的判斷，不要改）說有問題、
  `infographic_render_audit.py` 實際量也說有問題才擋；拿不準的檢查放在 `infographic_hints.py`，只會提醒。這五支不單獨執行。
- `scripts/validate_infographic_approvals.py`：正式生圖前驗證資訊圖的三次確認與內容指紋。
- `scripts/validate_visual_dna.py`：驗證 library 選擇的完整來源記錄、原始 Prompt 與共用 DNA schema，避免風格在示意或正式生圖前漂移。
- `assets/infographic-template.yaml`、`assets/infographic-approval-log-template.md`：資訊圖規格與三次確認紀錄模板。
- `assets/carousel-approval-log-template.md`：輪播任務的三次確認紀錄模板。
- `assets/cover-approval-log-template.md`：Cover 任務的三次確認紀錄模板。
- `assets/concept-card-approval-log-template.md`：Concept Card 任務的三次確認紀錄模板。
- `assets/concept-card-proposals-template.md`：Concept Card DNA 合併圖像方案與可修改圖中文字腳本模板。
- `assets/high-density-knowledge-card-approval-log-template.md`：9:16 高密度知識圖卡任務的三次確認紀錄模板。
- `assets/landing-page-approval-log-template.md`：Landing Page 圖卡任務的四次確認紀錄模板。
- `assets/landing-page-html-approval-log-template.md`：第四週 HTML 排版任務的上游繼承與必要決策紀錄、
  設定摘要與分段輸出進度模板。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SKILL_MD_0E95F5A366

# visual-prompt-kit/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/agents/openai.yaml" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "視覺提案套件"
  short_description: "文章或 Landing Page 文案轉成具確認關卡的視覺提案"
  default_prompt: "使用 $visual-prompt-kit 將文章或 Landing Page 文案轉成具確認關卡的 Cover、Concept Card、輪播、單張資訊圖或分區圖卡視覺提案。"
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_AGENTS_OPENAI_YAML_DEB9755D27

# visual-prompt-kit/assets/carousel-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/carousel-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/carousel-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CAROUSEL_APPROVAL_LOG_TEMPLATE_MD_7479854BD7'
# 輪播圖卡確認紀錄

- 首張展示提案：pending
  - 確認日期：
  - 使用者回覆：
- 文本大綱：pending
  - 確認日期：
  - 使用者回覆：
- 全套提示詞：pending
  - 確認日期：
  - 使用者回覆：
- 正式生圖：not-started
  - 產出日期：
  - 備註：

使用規則：每一關只能在使用者明確確認後改為 `confirmed`。若使用者要求修訂，改為
`revisions-requested`；不得在前三關全部為 `confirmed` 前將「正式生圖」改為進行中。
正式交棒前必須使用 `scripts/validate_carousel_approvals.py` 驗證本檔並取得 `PASS`。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CAROUSEL_APPROVAL_LOG_TEMPLATE_MD_7479854BD7

# visual-prompt-kit/assets/concept-card-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/concept-card-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/concept-card-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CONCEPT_CARD_APPROVAL_LOG_TEMPLATE_MD_86F5656336'
# Concept Card 確認紀錄

> 每次使用者明確確認後才更新對應狀態；未確認一律維持 `pending`。

- 流程版本：v4
- 視覺語言與 DNA：pending
- DNA 合併圖像方案與比例：pending
- 最終 Concept Card Prompt：pending
- 正式生圖：not-started

## 確認紀錄

- 日期：
- 使用者回覆：
- 備註：

## 視覺語言與 DNA

- 路徑：1／2／3／R
- 已確認 DNA 摘要：
- Style Library 來源記錄（若有）：

## DNA 合併圖像方案與比例

- 已選方案：
- 已確認比例：
- 圖中文字腳本：

## 正式生成驗收

- 圖檔路徑與像素尺寸：
- 繁中白名單與文字可讀性：
- 無人物、單一隱喻與減法檢查：

使用規則：

- 視覺語言與 DNA 已確認後，才將「視覺語言與 DNA」改為 `confirmed`。
- DNA 合併圖像方案與比例已確認後，才將「DNA 合併圖像方案與比例」改為 `confirmed`，並寫入
  `composition.aspect_ratio` 與圖中文字腳本。
- 最終 Prompt 有任何修訂時，將「最終 Concept Card Prompt」改為 `revisions-requested`；若改動比例、
  隱喻、視覺錨點、文字腳本或 DNA，將受影響的前置關卡改為 `revisions-requested`，重新確認。Concept Card
  不產生內容預覽圖；正式 PNG 是唯一一次生圖，不能用任何草稿示意取代。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CONCEPT_CARD_APPROVAL_LOG_TEMPLATE_MD_86F5656336

# visual-prompt-kit/assets/concept-card-proposals-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/concept-card-proposals-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/concept-card-proposals-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CONCEPT_CARD_PROPOSALS_TEMPLATE_MD_8AC6E9113B'
# Concept Card DNA 合併圖像方案

> 此檔是使用者選擇方案、比例與修改文字時的可核對文件。三個方案都必須使用同一套已確認的 Visual DNA；只有視覺隱喻、物件、動作與構圖可以不同。

## 方案 A｜

### 0. 設計定位

- 核心命題：
- 閱讀任務：
- 原文依據：

### 1. 圖中文字腳本

- 主標題：
- 副標題：
- 必要標籤：
- 不使用的文字：

### 2. 視覺隱喻與語意

- 主要物體：
- 動作／變化：
- 遮字語意：
- 不放入：

### 3. 已合併的 Visual DNA

- 色彩、線條、字體與留白：
- 構圖策略：
- 需要排除：

### 4. 比例適配

- 適合比例：
- 不同於建議比例時的調整原則：

### 5. 修改風險

- 可能誤解：
- 若要修改文字，會影響：

## 方案 B｜

### 0. 設計定位

- 核心命題：
- 閱讀任務：
- 原文依據：

### 1. 圖中文字腳本

- 主標題：
- 副標題：
- 必要標籤：
- 不使用的文字：

### 2. 視覺隱喻與語意

- 主要物體：
- 動作／變化：
- 遮字語意：
- 不放入：

### 3. 已合併的 Visual DNA

- 色彩、線條、字體與留白：
- 構圖策略：
- 需要排除：

### 4. 比例適配

- 適合比例：
- 不同於建議比例時的調整原則：

### 5. 修改風險

- 可能誤解：
- 若要修改文字，會影響：

## 方案 C｜

### 0. 設計定位

- 核心命題：
- 閱讀任務：
- 原文依據：

### 1. 圖中文字腳本

- 主標題：
- 副標題：
- 必要標籤：
- 不使用的文字：

### 2. 視覺隱喻與語意

- 主要物體：
- 動作／變化：
- 遮字語意：
- 不放入：

### 3. 已合併的 Visual DNA

- 色彩、線條、字體與留白：
- 構圖策略：
- 需要排除：

### 4. 比例適配

- 適合比例：
- 不同於建議比例時的調整原則：

### 5. 修改風險

- 可能誤解：
- 若要修改文字，會影響：
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_CONCEPT_CARD_PROPOSALS_TEMPLATE_MD_8AC6E9113B

# visual-prompt-kit/assets/cover-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/cover-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/cover-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_COVER_APPROVAL_LOG_TEMPLATE_MD_C3FC5A8FF1'
# Cover 封面確認紀錄

- 視覺方向與人物：pending
  - 確認日期：
  - 使用者回覆：
- 風格與圖面示意：pending
  - 確認日期：
  - 使用者回覆：
  - 示意圖檔與像素尺寸：
- 最終 Cover 提案與提示詞：pending
  - 確認日期：
  - 使用者回覆：
- 正式生圖：not-started
  - 產出日期：
  - 備註：

使用規則：

- 收到使用者的風格方向與人物選項後，才把「視覺方向與人物」改為 `confirmed`。
- A／B 必須產出 1 張、C 必須產出 3 張 Cover 圖面示意與 Sample Prompt；使用者確認或選定其中一張後，
  才把「風格與圖面示意」改為 `confirmed`。示意只存 drafts，不能當成正式成品。
- 示意確認後才可提出唯一最終 Cover Prompt；使用者確認後才把「最終 Cover 提案與提示詞」改為 `confirmed`。
- 使用者要求修改最終提案或提示詞時，將該欄改為 `revisions-requested`；修訂後必須再次獲得
  明確確認，才可改回 `confirmed`。
- 正式交棒前必須使用 `scripts/validate_cover_approvals.py` 驗證本檔並取得 `PASS`；
  不得在前三項皆為 `confirmed` 前將「正式生圖」改為進行中。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_COVER_APPROVAL_LOG_TEMPLATE_MD_C3FC5A8FF1

# visual-prompt-kit/assets/high-density-knowledge-card-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/high-density-knowledge-card-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/high-density-knowledge-card-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_HIGH_DENSITY_KNOWLEDGE_CARD_APPROVAL_LOG_TEMPLATE_MD_BDF981183F'
# 全文章高密度知識圖卡確認紀錄

> 每次使用者明確確認後才更新對應狀態；未確認一律維持 `pending`。

- 內容覆蓋與逐字文字：pending
- 風格與圖面示意：pending
- 完整 Prompt：pending
- 正式生圖：not-started

## 確認紀錄

- 日期：
- 使用者回覆：
- 備註：

## 圖面示意

- 路徑：1／2／3／R
- 圖檔路徑與像素尺寸：
- 使用者確認：

## 正式生成驗收

- 圖檔路徑與像素尺寸：
- 五類內容覆蓋與逐字文字：
- 文字白名單與閱讀層級：

使用規則：內容覆蓋與逐字文字確認後，才可產出圖面示意；路徑 1／2／R 產出 1 張、路徑 3 產出 3 張。
示意確認後才可確認完整 Prompt。正式生圖前必須使用
`scripts/validate_high_density_knowledge_card_approvals.py` 取得 `PASS`。示意只存 drafts，正式圖一律重新生成。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_HIGH_DENSITY_KNOWLEDGE_CARD_APPROVAL_LOG_TEMPLATE_MD_BDF981183F

# visual-prompt-kit/assets/infographic-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_APPROVAL_LOG_TEMPLATE_MD_09BC913B99'
# 單畫布資訊圖確認紀錄

> 每次使用者明確確認後才更新對應狀態；未確認一律維持 `pending`。

- 資料與文字：pending
- 風格與底圖示意：pending
- 最終 Prompt：pending
- 正式生圖：not-started

## 資料與文字

- 確認日期：
- 使用者回覆：
- 確認範圍：infographic.yaml 的畫布、區塊與 items、數據與來源、alt text、模式（plate／baked）
- 內容指紋：

## 風格與底圖示意

- 路徑：1／2／3／沿用既有 visual-dna.yaml
- 示意圖檔與像素尺寸：
- 確認日期：
- 使用者回覆：

## 最終 Prompt

- Prompt 檔路徑：
- plate 已逐字帶上「plate 禁項段」；baked 已逐字列出全部可見文字：是／否
- 確認日期：
- 使用者回覆：

## 正式生成驗收

- 底圖（或 baked 成品）路徑、像素尺寸與 AI 圖紀錄：
- 疊字 SVG 與最終 PNG：
- 原尺寸與縮圖目視：

使用規則：資料與文字確認後才做風格與底圖示意（路徑 1／2／沿用 DNA 產 1 張、路徑 3 產 3 張，只存 drafts）；示意確認後才提出
最終 Prompt。正式生圖交棒前必須用 `scripts/validate_infographic_approvals.py` 取得 `PASS`；之後把「正式生圖」改為
`in-progress`，完成後改為 `done`。疊字與轉點陣圖時，`validate_infographic.py --approvals` 會再核對前三項都是 `confirmed`。
「內容指紋」填使用者確認當下 `validate_infographic.py` 印的 `content_fingerprint`；內容再改過就對不上，正式生圖與成品驗收都會擋，重新確認後才更新。
使用者要求修改時把該項改為 `revisions-requested`，修訂後再次確認才改回 `confirmed`。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_APPROVAL_LOG_TEMPLATE_MD_09BC913B99

# visual-prompt-kit/assets/infographic-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-template.yaml" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_TEMPLATE_YAML_DF709D697F'
schema: infographic-v1
canvas: {width: 1200, height: 900}
mode: plate
brief:
  audience: "待填：給誰看"
  purpose: "待填：看完要能做什麼"
  key_message: "B 組的示範次數比 A 組多"
  surface: "待填：發布位置，例如社群貼文、講義"
style_ref: visual-dna.yaml
palette: {text: "1F1F1F", background: "FFFFFF"}
# 依 visual-dna.yaml 的 typography 挑本機有裝的字型；轉點陣圖前會檢查，前面的沒裝才用後面的
font_family: ["PingFang TC", "Noto Sans TC"]
alt_text: "比較兩組示範次數，A為2、B為3；不是實際研究結果。"
sources:
  - id: S1
    title: "使用者提供的示範資料"
    locator: "data.csv，第2至3列"
    # short: "示範資料"        # 圖上的來源行太長時用的短名
datasets:
  - id: D1
    source_id: S1
    unit: 次
    as_of: 固定               # 資料日期或期間，例如 "2026-12"；不會變動的寫「固定」
    values:
      - {label: A, value: 2}
      - {label: B, value: 3}
sections:
  - id: comparison
    relation: data
    layout: bar
    text: "示範比較"
    dataset_id: D1
    zone: {x: 80, y: 80, width: 1040, height: 660}
    # source_ids: [S1]         # 標題或 items 裡的數字、主張出自哪個來源
    # number_note: "公式舉例"   # 文字裡的數字不需要來源時，寫理由
    # visual: "安靜的紙張紋理"  # 只給生圖提示詞用，不會出現在圖上
source_note:
  zone: {x: 80, y: 800, width: 1040, height: 50}
# text_scale: auto            # 預設自動放大到剛好放得下；要固定就寫 1 到 4
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_TEMPLATE_YAML_DF709D697F

# visual-prompt-kit/assets/landing-page-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/landing-page-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/landing-page-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_LANDING_PAGE_APPROVAL_LOG_TEMPLATE_MD_155A802142'
# Landing Page 圖卡確認紀錄

> 每次使用者明確確認後才更新對應狀態；未確認一律維持 `pending`。

- 結構與優先順序：pending
- 圖片數量：pending
- 風格與圖面示意：pending
- 全套 Prompt：pending
- 正式生圖：not-started

## 確認紀錄

- 日期：
- 使用者回覆：
- 備註：

## 視覺密度與整頁覆蓋

- 視覺密度：minimal-support／image-led-full-page
- 參考頁配置比較：
- 連續純文字區塊檢查：
- 平行項目拆圖檢查：
- 每張圖的 placement_role／html_relationship／text_ownership／mobile_behavior：

## 正式生成驗收

- 逐張檔案路徑與像素尺寸：
- 文字可讀性與白名單：
- 具體視覺錨點與減法檢查：
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_LANDING_PAGE_APPROVAL_LOG_TEMPLATE_MD_155A802142

# visual-prompt-kit/assets/landing-page-html-approval-log-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/landing-page-html-approval-log-template.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/landing-page-html-approval-log-template.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_LANDING_PAGE_HTML_APPROVAL_LOG_TEMPLATE_MD_17413BE0B1'
# Landing Page HTML 排版確認紀錄

> 完整第三週交付可把前三項記為 `inherited`，並由驗證器實查上游檔案；第四週新增決策才需要使用者確認。

- 上游素材模式：pending
- 區塊清單：pending
- 站位符命名：pending
- 色票：pending
- 自動風格校準：pending
- CMS 與排版模式：pending
- 排版型態配置：pending
- 分段輸出：not-started
- 合併存檔：not-started
- 圖片置換：not-started
- 發布目標：pending
- 建立網站：not-started
- 發佈：not-started

## 設定摘要

- CMS 部署模式：（A 內嵌 style／B inline style／C 兩種）
- 排版模式：（A 互動／B 一鍵）
- 風格校準路徑：（完整第三週交付時填「inherited from visual-dna.yaml」；補缺模式才填 A／B／C）
- 執行模式：interactive／direct
- 色票：--color-bg / --color-text / --color-accent / --color-muted / --color-placeholder-bg
- 自動風格校準檔：`briefs/landing-page-html-style-calibration.md`

## 確認紀錄

- 日期：
- 使用者回覆：
- 備註：

## 上游繼承證據

- `source-copy.md`：
- `briefs/landing-page-image-counts.md`：
- 正式圖像數量與路徑：
- `visual-dna.yaml`：
- 自動產生的區塊清單／站位符對照／五色票：
- 正式圖片與參考頁的風格校準證據：

## 分段輸出進度

| Part | 區塊範圍 | 內嵌 style | inline style |
| --- | --- | --- | --- |
| Part 1 |  | not-started | not-started |

## 合併、圖片置換與完整單檔驗收

- 全部 Part 已完成並明確宣告（共 __ 段）：
- 合併檔實際路徑與大小：
- 圖片置換：站位符全數對應／無殘留 placehold.co／無中文 src／數量與比例相符：
- 發布目標（A 原生 Site／B Netlify／C Firebase Hosting／D GitHub Pages／E 不發布）：
- 選定目標的前置檢查結果（登入、既有專案或 repo、可見性）：
- 建立網站方式與實際網址或本機路徑：
- 發佈同意：原生 Site 記錄改公開的同意；Netlify／Firebase／GitHub Pages 記錄**部署前**同意的
  日期與使用者原話：
- 最終網址與實際權限狀態：

## 完整單檔交付前自我檢查

- 文案完整性（無摘要、無刪段、無「以下略」）：
- CMS 相容性（模式正確、無 CSS 框架、站位符 src 為英文 URL）：
- 可維護性（區塊註解、站位符註解、Part 順序與最終合併）：
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_LANDING_PAGE_HTML_APPROVAL_LOG_TEMPLATE_MD_17413BE0B1

# visual-prompt-kit/references/README.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/README.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/README.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_README_MD_21F1A85950'
# Visual Prompt Kit 參考索引

本目錄依「版位、共用設計系統、Prompt 資產、驗證與交棒」分類。選定任務後，先讀對應的
版位檔，再讀它指定的共用規格；不要把不同版位的流程混用。

## 版位

| 任務 | 主要檔案 | 核心產出 |
| --- | --- | --- |
| Cover | `placements/cover.md` | 單張封面／縮圖 |
| 低密度 Carousel | `placements/carousel.md` | 1:1、8–12 張敘事輪播 |
| 高密度 Info Carousel | `placements/carousel-info.md` | 4:5、多張知識輪播 |
| Concept Card | `placements/concept-card.md` | 可選比例、單一視覺隱喻圖卡 |
| 單畫布資訊圖 | `placements/infographic.md` | 多比例資料規格、精確原生SVG疊字與圖表；用 `../scripts/validate_infographic.py` 驗證、產提示詞、疊字轉圖與核對成品，確認紀錄用 `../scripts/validate_infographic_approvals.py` |
| 全文章高密度知識圖卡 | `placements/high-density-knowledge-card.md` | 9:16、單張完整知識圖卡 |
| Landing Page 圖卡（第三週） | `placements/landing-page.md` | 依既有文案分區規劃的多張圖片 |
| Landing Page HTML 排版（第四週） | `placements/landing-page-html.md` | 第三週接 `landing-page` CMS 模式，再合併成完整單一 HTML |

## 共用設計系統

- `card-generation-flow.md`：一般圖卡共同遵守的內容範圍 → 三條風格路徑 → 圖面示意 → 完整 Prompt → 正式生圖主幹；Concept Card 則以 DNA 合併方案與最終 Prompt 取代內容預覽圖。
- `visual-dna.md`：跨示意圖與正式圖共用的 `visual-dna.yaml`、來源忠實度與 Prompt Stack。
- `style-library.md`：讀取 100 種風格資料庫、篩選候選與建立 DNA 的規則。
- `style-extraction.md`：從參考圖萃取自訂風格的確認與附加寫入流程。
- `handoff-contracts.md`：交棒給 `image-generator`、`social-cards` 與 `landing-page` 的契約，
  以及第三週圖卡到第四週 HTML 排版的內部銜接。

## Prompt 資產

- `prompts/high-density-knowledge-card-prompts.md`：9:16 全文章高密度知識圖卡可選用的兩段風格 Prompt。
  它不是 Card Style Library 的第 101 種風格，也不是 1:1／4:5 輪播規格。

## 其他輸入與工具

- `landing-page-mini-copy.md`：沒有既有 Landing Page 文案時的逐題訪談與短版文案契約。
- `../scripts/`：風格推薦、DNA、確認紀錄、文本大綱與圖片比例的固定驗證腳本。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_README_MD_21F1A85950

# visual-prompt-kit/references/card-generation-flow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/card-generation-flow.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/card-generation-flow.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_CARD_GENERATION_FLOW_MD_4B9FC82981'
# 共用圖卡生成流程

本流程適用於 Visual Prompt Kit 的 Cover、低密度 Carousel、高密度 Info Carousel、Landing Page 圖卡、
Concept Card、全文章高密度知識圖卡與單畫布資訊圖。每種版位可以有不同的內容規格、比例、人物策略與確認欄位，
但**不得跳過下列共同決策順序**。Concept Card 的「風格」必須先被寫成完整 DNA，並在選定 DNA 後才
提出內容圖像方案；它的差異在本文件的「版位特有差異」表與 `placements/concept-card.md` 中明定。

## 共同主幹

1. **內容／語意範圍**：先依版位定義要傳達的內容、文字與視覺錨點；不得先挑風格後才補內容。
2. **三條風格路徑**：使用者每次都可選擇：
   - **路徑 1：Card Style Library**：提出 5 個候選、推薦理由與可見的既有預覽圖。
   - **路徑 2：直接描述偏好**：由使用者指定色調、構圖、媒材、情緒或字體感。
   - **路徑 3：設計師提案**：以同一個已確認的內容與視覺錨點，提出勇敢先驅／保守穩重／革命性三組最大差異化方向。
   - **Concept Card 例外**：三條路徑先輸出完整 Visual DNA（Library 附預覽圖；路徑 3 為三張完整 DNA 卡），
     而不是先叫使用者選風格名稱或脫離 DNA 的視覺隱喻。
3. **圖面示意**：一般版位無論使用哪一條路徑，都必須在正式生圖前呈現可視覺比較的圖面示意與其完整 Prompt：
   - 路徑 1、2 與使用者提供參考圖的路徑：1 張示意。
   - 路徑 3：3 張示意；三張使用相同內容與視覺錨點，只能在色彩、光感、媒材、字體感與構圖語彙上差異化。
4. **示意確認與 DNA 鎖定**：一般版位使用者明確確認示意後，才將選定版本視為最終 Visual DNA。示意未確認時，不得進入完整 Prompt 或正式圖。Concept Card 則在 DNA 卡確認後鎖定有效 DNA，再確認 DNA 合併圖像方案與比例，接著提出可校稿的最終 Prompt；不另產出內容圖面示意。
5. **完整 Prompt 確認**：依版位需求提出單張／全套結構化 Prompt。使用者明確確認後，才可正式生成。
6. **正式生圖與驗收**：正式圖必須由已確認的 DNA 與 Prompt 重新生成、驗收比例與文字；圖面示意不可自動視為正式成品。

## 圖面示意的界線

- 圖面示意是檢查風格、字級層次、文字保護、圖文關係與具體視覺錨點的可見樣本，不是草率縮圖，也不是正式交付。
- 每張示意都必須使用最終比例、既有內容白名單與同一條 DNA／有效 DNA 路徑；不得以抽象佔位圖或無關素材取代。
- Cover 的人物選項必須在產出示意前確認；Concept Card 固定無人物；其他版位依其人物規則處理。
- 路徑 3 的三張示意不可形成不同內容方案或 3×3 矩陣。內容與視覺錨點固定，只有風格方向可比較。
- 示意圖一律保存到 `100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`，不可混入
  `projects/.../assets/images/` 或 Archive。正式圖通過驗收後，除非使用者明確要求保留，移除該任務的示意檔。

## 版位特有差異

| 版位 | 內容／語意範圍 | 圖面示意 | 正式生成前的額外確認 |
| --- | --- | --- | --- |
| Cover | 單張核心訊息與人物策略 | 1／3 張 Cover 示意 | 人物策略、最終 Cover Prompt |
| Carousel／Info Carousel | 敘事弧線與 Slide 01 | 1／3 張 Slide 01 示意 | 文本大綱、全套 Prompt |
| Landing Page | 原文區塊、優先順序與數量 | 1／3 張最高優先區塊示意 | 全套 Prompt |
| Concept Card | 先選視覺語言 DNA，再以 DNA 合併隱喻與比例 | 不產生內容預覽圖；以完整合併方案與最終 Prompt 核對 | DNA、合併方案與比例、最終 Concept Prompt |
| 9:16 高密度知識圖卡 | 五類內容覆蓋與逐字文字 | 1／3 張 9:16 全文內容示意 | 完整逐字 Prompt |
| 單畫布資訊圖 | `infographic.yaml` 的資料、來源、區塊與 items（先過 `validate_infographic.py`）；風格可沿用已鎖定的 DNA | 1／3 張底圖示意（plate 疊原生草稿字；baked 為成品示意） | 最終 Prompt（plate 含禁項段）；確認紀錄 `briefs/infographic-approval-log.md`，交棒前 `validate_infographic_approvals.py` 要 PASS |

## 驗證與交棒

- 每個一般版位都要在「圖面示意」與「正式生圖」兩次交棒前驗證 Visual DNA；Concept Card 在
  「DNA 合併方案」與「正式生圖」兩次交棒前驗證 `validate_visual_dna.py --placement concept-card` 的有效 DNA。
- 下游 `image-generator` 的圖面示意交棒只能寫入 drafts，且不得把預覽輸出標示為正式成品；Concept Card 不走此圖面示意交棒。
- 使用者只要 brief、不要示意或成品時，停止在上游；不因共用流程而自動生圖。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_CARD_GENERATION_FLOW_MD_4B9FC82981

# visual-prompt-kit/references/handoff-contracts.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/handoff-contracts.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/handoff-contracts.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_HANDOFF_CONTRACTS_MD_F59DB8C89B'
# 交棒契約

本 skill 只產出 brief 與確認狀態。實際產圖與組版一律交給下游，呼叫方向單向，不會循環。

```text
visual-prompt-kit  →  image-generator   生圖
                   →  social-cards      圖卡組版與匯出
                   →  landing-page      從訪談開始的全新銷售頁，以及既有文案轉 CMS HTML
```

第四週的 Landing Page HTML 排版由 `landing-page-html` 版位銜接：分段 HTML 與交付檢查依
`landing-page` 的 CMS HTML 模式。銜接契約見本檔最後一節。

## → image-generator

各版位的內容確認不同，但皆先經圖面示意、再進行正式生圖，交棒時不可混淆：

1. **Cover 圖面示意與正式生圖**：先依使用者的風格與人物選項，A／B 交出 1 張、C 交出 3 張
   同一內容錨點的 Cover 示意與 Sample Prompt，且只寫入 drafts。只有
   `briefs/cover-approval-log.md` 的「視覺方向與人物」、「風格與圖面示意」與「最終 Cover 提案與提示詞」
   都標為 `confirmed` 時，才交出選定的 `visual-dna.yaml` 路徑、單組已確認 brief／提示詞、目標比例、
   輸出檔名與存放路徑。交棒前必須執行
   `scripts/validate_cover_approvals.py briefs/cover-approval-log.md` 並取得 `PASS`。
2. **輪播第 1 關首張展示**：交出 Slide 01 的展示 brief、對應完整提示詞、目標比例與
   輸出路徑。A／B 只交 1 組；C 交 3 組最大差異化提案。這是全套正式生圖前唯一
   允許的圖片產出。
3. **輪播第 4 關正式生圖**：只有 `briefs/approval-log.md` 的「首張展示提案」、「文本大綱」、
   「全套提示詞」都標為 `confirmed` 時，才交出 `visual-dna.yaml` 路徑、全套 N 張
   已確認 brief／提示詞、目標比例、輸出檔名與存放路徑。交棒前必須執行
   `scripts/validate_carousel_approvals.py briefs/approval-log.md` 並取得 `PASS`。
4. **Landing Page 圖卡**：先確認文案存在；無文案時先完成 Mini-Landing Page 訪談。再依序完成
    「結構與優先順序」、「圖片數量」、「風格與圖面示意」、「全套 Prompt」四項確認。圖面示意時，
    A／B 路徑交出 1 張最高優先區塊的示意；C 路徑交出 3 張同一具體視覺錨點、但風格差異明確的
   示意。使用風格庫時，圖面示意前與正式生圖前都必須先執行
   `scripts/validate_visual_dna.py --library <風格庫>/styles.yaml visual-dna.yaml`，確認完整
   `style.library_record` 與原始 `style.reference_prompt` 都沒有漂移。每張示意與正式圖的交棒都
   必須攜帶三段式 Prompt Stack：固定 Visual DNA 前綴（含原始 reference_prompt）／本張內容與
   佈局／固定風格與否定後綴（含 chars、語言與禁項）。全套 Prompt 已確認後，先執行
   `scripts/validate_landing_page_approvals.py briefs/landing-page-approval-log.md` 並取得 `PASS`，
   才交出 `visual-dna.yaml`、每張已確認的結構化 brief、尺寸比例、輸出路徑，以及
   `placement_role`、`html_relationship`、`text_ownership`、`mobile_behavior`。正式交棒文件首行
   必須是「使用以下指令產生圖卡，共 N 張輪播圖卡 output by slide by slide format」，N 替換為已確認
   的總張數，並以逐張方式生成。
5. **Concept Card 正式生圖**：先確認視覺語言與有效 DNA，再確認 DNA 合併的圖像方案與比例，並確認唯一的
   中文格式化最終 Prompt。Concept Card 不產生內容示意；正式交棒前必須確認
   `briefs/concept-card-approval-log.md` 的「視覺語言與 DNA」、「DNA 合併圖像方案與比例」、
   「最終 Concept Card Prompt」皆為 `confirmed`，並執行
   `scripts/validate_concept_card_approvals.py briefs/concept-card-approval-log.md` 取得 `PASS`。
   交出 `visual-dna.yaml`、唯一的結構化 Prompt、實際圖中文字白名單、已確認比例與輸出路徑；
   `person.mode` 必須是 `none`。若 `style.source=library`，另須先以
   `scripts/validate_visual_dna.py --placement concept-card --library <風格庫>/styles.yaml visual-dna.yaml`
   驗證完整來源記錄與有效 DNA。通過閘門後才執行單次正式生圖，沒有可轉交或封存的內容示意圖。
6. **9:16 高密度知識圖卡**：內容覆蓋與逐字文字確認後，路徑 1／2／R 交出 1 張、路徑 3 交出 3 張
   同一份全文內容與 9:16 比例的示意，且只寫入 drafts。只有「內容覆蓋與逐字文字」、「風格與圖面示意」、
   「完整 Prompt」皆為 `confirmed`，並通過 `image-generator/scripts/validate_high_density_knowledge_card_plan.py` 與
   `scripts/validate_high_density_knowledge_card_approvals.py briefs/knowledge-card-approval-log.md` 後，
   才能正式生成。正式圖一律重生，並回傳 9:16 像素驗收。
7. **單畫布資訊圖（infographic）**：`infographic.yaml` 先過 `scripts/validate_infographic.py`；風格與底圖示意
   只寫入 drafts。`briefs/infographic-approval-log.md` 的「資料與文字」、「風格與底圖示意」、「最終 Prompt」皆為
   `confirmed`，並通過 `scripts/validate_infographic_approvals.py briefs/infographic-approval-log.md` 後，才交出：
   `visual-dna.yaml`、最終 Prompt（plate 要逐字含 `placements/infographic.md` 的「plate 禁項段」；baked 要逐字列出
   每個區塊的 `text` 與 `items`；兩種都用 `validate_infographic.py --write-prompt` 產生）、畫布像素（底圖必須剛好這個尺寸）、輸出路徑，以及「寫 AI 圖紀錄」的要求。
   下游回傳底圖路徑、實際像素與紀錄檔後，由本 skill 用 `validate_infographic.py --approvals … --plate … --render-svg …
   --rasterize …` 疊上原生文字、轉成最終 PNG；分區生成時每一區各自交棒與回傳，再用 `--compose-plate` 合成。
   確認紀錄寫了「內容指紋」時，確認後改過文字或數據會被 `validate_infographic_approvals.py` 擋下。

所有帶有指定比例的交棒，在生成後都要由下游回傳實際像素尺寸並完成比例驗收，不能只看
Prompt 中的比例文字。高密度 `carousel-info` 固定執行：

```text
scripts/validate_image_aspect.py --ratio 4:5 assets/images/slide-*.png
```

若任何一張不通過，下游只重生該張並再次驗證；不得用裁切、拉伸或口頭宣稱符合比例取代
驗收。第二次仍不通過時，停在未交付狀態，向使用者說明原生工具限制並請其決定替代路徑。

所有版位的圖面示意都不可直接當成正式成品；正式生圖一律依最終確認的 Prompt 重生。使用者只要 brief、
不要展示圖或成品時，不進行任何圖片交棒。

由 `image-generator` 決定實際使用哪個 Agent 的生圖路線（Claude 沒有內建生圖工具時走它的 `codex_image.py`）。
走 `codex_image.py` 的正式圖一律帶 `--approval <類型>:<確認紀錄>`（`cover`、`carousel`、`concept-card`、
`high-density-knowledge-card`、`landing-page`、`infographic`），它會用本 skill 的 `validate_*_approvals.py --during-generation`
再驗一次，並一起跑 `validate_visual_dna.py`（任務根目錄的 `visual-dna.yaml`；Concept Card 加 `--placement concept-card`，
library 來源要帶 `--style-library`）、Concept Card 的 `validate_concept_card_proposals.py`、高密度卡的計畫驗證器與資訊圖的
`validate_infographic.py <任務>/infographic.yaml`；所以交棒資料夾要維持〈輸出位置〉的結構（確認紀錄在 `briefs/`），放在別處的檔案
用 `--approval-input 鍵=路徑` 指定。缺檔或任一支沒 PASS 就不呼叫引擎；交棒時「正式生圖」改成 `in-progress` 仍可逐張生成，改成 `done` 後就會擋下。圖面示意不帶。
確認紀錄每個關卡只能有一行狀態：要改狀態就改那一行，不要在後面追加新的一行；同一關卡出現兩行以上時，6 支 `validate_*_approvals.py` 一律擋下並列出是哪一關（避免後面追加的 `revoked`、`done` 被前一行蓋過）。紀錄檔開頭有 UTF-8 BOM 也讀得到。
本 skill 不指定 provider、不要求 API key、不自行建立生圖腳本；交出的每張正式圖都要求下游照
`image-generator/references/ai-image-record.md` 寫 AI 圖紀錄。

### Style Library DNA 交棒契約（Cover／Carousel／Landing Page 共用）

只要 `visual-dna.yaml` 的 `style.source` 為 `library`，下游不得把它當成「可自由詮釋的參考」。
交棒包必須包含完整 YAML、來源驗證 PASS，以及每張已展開的三段式 Prompt Stack：

1. 固定前綴逐字含 `style.reference_prompt`；
2. 中段只含本張的內容與構圖；
3. 固定後綴逐字含 `style.library_record.chars`、`forbidden` 和本節語言映射的否定提示。

任何一張缺少前綴或後綴、以「同上 DNA」縮寫，或用 Agent 摘要取代來源 Prompt，都視為未完成交棒，
不得生成。

### Concept Card 有效 DNA 交棒契約

Concept Card 使用 Style Library 時，完整 `style.reference_prompt` 與 `style.library_record` 仍必須保存，
但它們僅供來源追溯，**不得**放進實際生圖 Prompt。交棒包還必須包含通過驗證的
`style.resolved_design`，下游只可採用其中的 `active_reference_prompt`、`retained_traits`，以及
共用 DNA 的 `language`、`palette`、`typography`、`composition`、`person`、`forbidden`。

若缺少有效 DNA、把原始來源 Prompt 直接送入生圖，或以最終 Brief 臨時覆寫來源衝突，皆視為
未完成交棒，不得生成。

### 語言映射契約（所有版位共用，依 visual-dna.yaml 變數）

Brief 轉換為生圖 Prompt 時，語言指定一律**取自該系列 `visual-dna.yaml` 的
`language` 區塊**，不得在任何版位檔或 Prompt 中把語言寫死：

1. **主標／副標（固定）**：`Traditional Chinese title text: "[主標題]"`、
   `Traditional Chinese subtitle text: "[副標題]"`。這是唯一的常數——
   硬規則 4 規定主體一律台灣繁體中文。
2. **點綴文字（變數）**：`{language.accent 的英文語言名} accent text: "[點綴文字]"`。
   `accent: en` → `English accent text: "..."`；`accent: ja` →
   `Japanese accent text: "..."`，依此類推。
3. **禁用語言否定提示（變數）**：對 `language.forbidden` 列出的**每一種**語言
   加入明確否定句。`forbidden: [ja]` →
   `Strictly NO Japanese hiragana, katakana, or Japanese text`；
   `forbidden: [en]` → `Strictly NO English text or Latin letters`，依此類推。
4. **觸發詞紀律**：不得在風格描述中以「{語言} typography」「{語言} text」的
   形式提到 `forbidden` 清單裡的語言——生圖模型會因此在畫面中產生該語言
   文字（實測：Prompt 含 `Japanese typography` 會誘發日文假名）。
   視覺語彙一律用風格名稱表達（如 `Modern Japanese Web Style` 指日式現代
   網頁視覺，不是日文文字）；accent 語言則必須用第 2 點的明確欄位宣告，
   不靠風格詞暗示。

**預設組合**（日系現代風 `japanese-modern`）：`accent: en`、`forbidden: [ja]`
→ 英文點綴＋日文否定提示。使用者要換點綴語言時，只改 `visual-dna.yaml` 的
`language.accent` 與 `language.forbidden`，映射自動跟著翻轉，
任何版位檔都不需要修改。

## → social-cards

`social-cards` 的產線是 HTML 模板加截圖，配色固定在它自己的品牌模板裡。兩條產線並存，
不要合併：

- 日常貼文、需要品牌一致 → 直接用 `social-cards`，不必經過本 skill。
- 課程、銷售、需要視覺張力 → 本 skill 出 brief，`image-generator` 出圖，再把圖交給
  `social-cards` 的 `content-image` 模板組版與匯出 PNG。

交出：每張圖的檔案絕對路徑，以及對應的卡片順序。

## → landing-page

`landing-page` 用 `[IMG-Hero]`、`[IMG-Pain]` 這類佔位符管理圖片。

交出：佔位符 ID 與圖檔路徑的對應表，以及每張圖的比例。

**銷售頁的組版是 `landing-page` 的工作，不是本 skill 的。** 本 skill 只負責讓
那些佔位符有圖可填。

## 不交棒的情況

使用者只要 brief、不要成品時，交付 brief 就結束。不要自作主張往下走完整條產線。

## 銜接：第三週圖卡 → 第四週 HTML 排版

`landing-page`（第三週）完成逐張正式生圖與驗收後，接續本 skill 的 `landing-page-html`
（第四週）。分段 HTML 依全域 `landing-page` skill 的 CMS HTML 模式產出並通過其 `check_page.py`，
分工見 `placements/landing-page-html.md`〈與 landing-page 的分工〉。

交出的內容固定為：

1. `source-copy.md`：原始或 Mini-Landing Page 文案，作為 HTML 的唯一內容來源。
2. `briefs/landing-page-image-counts.md`：已確認的圖片配置表（視覺密度、整頁覆蓋稽核、數量、
   拆解邏輯、比例、`placement_role`、`html_relationship`、`text_ownership`、`mobile_behavior`）。
3. 每張正式圖的實際檔案路徑與像素尺寸。
4. `visual-dna.yaml`：供第四週自動風格校準取用已確認的 palette 與視覺語彙。
5. `briefs/landing-page-approval-log.md`：證明第三週四道確認皆為 `confirmed`。

第四週收到完整交付後，直接驗證檔案並自動繼承文案、圖片配置、正式圖像與視覺 DNA；
自動建立區塊清單、站位符對照、五色票與完整風格校準檔，不再要求使用者確認，也不再詢問
風格校準 A／B／C。CMS 與排版模式仍須詢問一次；使用者選定後，不再逐區或在 Part 之間停等，
自動完成到單一 HTML。通過
`scripts/validate_landing_page_html_approvals.py` 的上游證據檢查後，自動完成內部分段、合併、正式
圖像置換與驗收，只向使用者交付完整單一 HTML 檔；成品回報後再詢問一次發布目標，不得把發布
問題插入 Part 生成、合併或圖片置換途中。

使用者手上只有文案與圖片配置表、沒有做過第三週時，同樣可直接執行第四週；缺少的正式圖以
站位符保留，不強制回頭補做第三週。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_HANDOFF_CONTRACTS_MD_F59DB8C89B

# visual-prompt-kit/references/landing-page-mini-copy.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/landing-page-mini-copy.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/landing-page-mini-copy.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_LANDING_PAGE_MINI_COPY_MD_191003BDD3'
# Mini-Landing Page 文案訪談

## 用途與邊界

只有使用者在 Landing Page 圖卡入口明確表示「沒有文案」時才使用本流程。它的任務是建立
約 900 字、可供後續分區視覺規劃使用的 Mini-Landing Page 文案；它**不是**完整銷售頁，
不補講師介紹、見證、FAQ、贈品、價格方案或複雜方案。

只使用使用者已提供或明確確認的資料。不得虛構經歷、數字、日期、價格、名額、保證或
其他事實；次要資訊不足時省略，不留下「待補」字樣。

本訪談完成前，不進行風格校準、圖片數量判斷、視覺提案或生圖。

## 第一題（固定且唯一）

第一則回覆只能是以下文字，不加選項、不推測方向：

> 我們先從主題開始。你這次想介紹或教學的主題是什麼？請直接用一句話告訴我，例如：「用 Obsidian 實作卡片盒筆記法」。

主題確認前，不得詢問類型、活動形式、工具、目標讀者、課程內容或預期成果。

## 後續訪談共同格式

從第二題開始，每一輪都遵守：

1. 先用一句話承接上一個答案。
2. 一次只問一個主要問題，問完必須等待回答。
3. 問題下方提供 5 個根據前文推估的實質選項，標示「單選」或「可複選」。
4. 第 6 項固定為「其他：請自行補充」；不得把「其他」、「以上皆非」或同義內容放進前五項。
5. 告訴使用者可只回覆選項編號，例如 `2` 或 `1、3、5`。
6. 使用者已提前提供的事實直接記錄，後續不可重問。

## 訪談順序

### 2. 類型與名稱

- 先依已確認主題提出 5 個可能類型，請使用者單選；第 6 項保留其他。
- 類型確認後，再依主題與類型提出 5 個名稱選項，請使用者單選；第 6 項保留其他。
- 若第一題已包含類型或名稱，直接記錄，不重問。

### 3. 主要目標讀者

提出 5 個具體人選，並標註「根據目前資訊提出的假設」。請使用者選 1 個或改成自己的版本。

### 4. 三個痛點

提出 5 個可能痛點，每個以一句具體情境描述。請使用者可複選 3 個或自行修改。

### 5. 三個具體成果

根據已確認的痛點提出 5 個成果。每項都必須能完成、理解、帶走或開始執行，並清楚對應至少
一個痛點。請使用者可複選 3 個或自行修改。

### 6. 補齊真實資訊

以下四題必須分成四個回合，一次只問一題：

1. 實際包含哪些內容？（可複選）
2. 會用什麼方式進行？（可複選）
3. 希望讀者採取哪一個下一步行動？（單選）
4. 還有哪些已確定且要公開的資訊？（可複選）

每題同樣提供 5 個符合前文的實質選項與第 6 個「其他：請自行補充」。第 4 題的前五項
固定為日期、時間、地點、價格、名額；這些資料不可自行猜測。使用者可在選項後直接補上
確定內容，例如 `1：2026 年 8 月 7 日、4：新台幣 1,200 元`；若都不需要，可回答「無」。

## 完稿

資料足夠後直接寫作，不另輸出確認摘要。若資料矛盾或缺少不可省略的關鍵資訊，只追問一題；
次要資訊不足則省略。

正文必須為 800–1,000 個中文字（不含 Markdown 標題），使用台灣繁體中文，口語、自然、具體，
不煽動焦慮、不過度承諾；不得使用 emoji、Hashtag、簡體字，以及「一定」、「保證」、
「立刻成功」等承諾語。三個痛點與三個成果各一小段，單段不超過 80 個中文字。

輸出格式固定如下：

```markdown
# {名稱｜核心承諾}

{1 至 2 句副標題}

## 這個活動／課程／產品在說什麼

{簡介主題、讀者狀態與活動目的}

## 你是不是也遇到這 3 個問題

### 01｜{痛點標題}
{一小段具體情境}

### 02｜{痛點標題}
{一小段具體情境}

### 03｜{痛點標題}
{一小段具體情境}

## 你將帶走的 3 個成果

### 01｜{成果標題}
{一小段具體說明}

### 02｜{成果標題}
{一小段具體說明}

### 03｜{成果標題}
{一小段具體說明}

## 誰適合參加／使用

- {適合對象 1}
- {適合對象 2}
- {適合對象 3}

## 你會經歷的內容與方式

- {內容或流程 1}
- {內容或流程 2}
- {內容或流程 3}

## 下一步行動

{行動邀請，以及已確認的日期、地點、價格或名額資訊}
```

完稿前自行檢查：字數、7 個主要區塊、三個痛點與三個成果的對應關係，以及所有事實都有
使用者來源。

## 交棒

把完稿視為 Landing Page 圖卡 `landing-page` placement 的唯一原文來源，接著讀
`placements/landing-page.md` 並由它的 Phase 1 開始。不要因 Mini-Landing Page 缺少
講師、見證、FAQ、價格或贈品而要求補件，或把它們帶進任何後續圖片規劃。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_LANDING_PAGE_MINI_COPY_MD_191003BDD3

# visual-prompt-kit/references/style-extraction.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/style-extraction.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/style-extraction.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLE_EXTRACTION_MD_E929E97B9C'
# 萃取風格：從參考圖建立新風格

給一張參考圖，用固定模板描述它的設計風格，經使用者確認後併入本機風格庫
（`references/style-library.md` 的 `styles.yaml`），之後 `recommend_styles.py`
篩候選時就能直接抽到，不必每次重新分析同一張圖。

## 觸發語

「萃取風格」、「幫我萃取這張圖的風格」、「把這張圖的風格收進風格庫」、
使用者提供一張圖並要求描述或收藏其設計風格時。

## 前置條件

需要有本機風格庫才能寫入（見 `references/style-library.md` 的位置與 schema）。
風格庫不存在時，仍可產出萃取模板文字，但明說無法寫入，並停在「無庫模式」。

## 萃取模板

```text
請使用「{風格名稱}」的風格設計{作品類型}。

以{背景特徵}作為基底，
搭配{核心視覺元素}，
整體色彩以{主要配色邏輯}為主。

文字風格為{字體特徵＋權重感}，
搭配{強調色／對比方式}提升辨識度。

整體風格參考{風格來源／文化類型}，
呈現出{整體氛圍／情緒關鍵字}的視覺感受。
```

這是唯一的萃取模板，不要另外發明格式。八個欄位都要填，不確定的欄位寧可
寫「不明顯／無特定」也不要留空或編造圖片沒有的細節——第 7 條硬規則
（只使用使用者提供的內容）在這裡同樣適用：只描述這張圖實際看到的東西。

## 工作流程

### 1. 收圖

使用者提供本機路徑或直接貼上的圖片。用原生讀圖能力查看內容，只分析
**這一張**圖，不臆測、不補其他來源的風格資訊。

### 2. 套用模板

逐項分析並把八個欄位填進模板，連同**作品類型**一起問清楚
（例如「知識圖卡」「課程封面」「banner」；沒有特別用途就用「知識圖卡」，
跟現有庫的用途保持一致）。把填好的完整段落貼給使用者看。

### 3. 使用者確認（必要關卡）

**未經使用者確認前不得寫入風格庫。** 這是要永久併入共用資產的資料，
比一般 brief 更需要覆核：任何一格描述錯了都會讓這個風格未來被誤用。
使用者可以整段接受，或指出某幾格要修正——修正後重新呈現一次再問。

### 4. 映射成 styles.yaml 欄位

| 模板欄位 | 用途 | 對應 schema 欄位 |
|---|---|---|
| 風格名稱 | 風格的名字 | `name_zh`（可選補 `name_en` / `name_ja`） |
| 作品類型 | prompt 開頭「設計 ___」的用途詞 | 併入 `prompt` 全文，不是獨立欄位 |
| 背景特徵 | 底色／材質／場景 | 併入 `desc` 與 `prompt` |
| 核心視覺元素 | 主要視覺物件／構圖重點 | 併入 `desc`；最具代表性的 1-2 個收進 `chars` |
| 主要配色邏輯 | 主色／配色關係 | 併入 `desc`；收一項進 `chars` |
| 字體特徵＋權重感 | 標題字體調性 | 併入 `prompt`；可收一項進 `chars` |
| 強調色／對比方式 | 提升辨識度的手法 | 併入 `prompt` |
| 風格來源／文化類型 | 這個風格的源流 | 併入 `desc` 與 `prompt`；也用來判斷 `category` |
| 整體氛圍／情緒關鍵字 | 情緒／氛圍 | 併入 `desc`；收一項進 `chars` |

具體規則：

- `prompt`：把模板八個欄位全部代入後的完整文字，**去除換行合併成一段**，
  跟現有庫其餘 100 筆的 `prompt` 呈現格式一致（單行、不分段）。
- `desc`：1-3 句連續段落，濃縮背景、核心元素、配色與氛圍，比照現有庫的密度，
  不是模板的逐字複製。
- `chars`：固定 4 個短語標籤，從核心元素、配色、字體、氛圍四個面向各挑一個代表詞。
- `category`：從風格庫既有的 7 大分類挑最接近的一個（跑
  `python3 scripts/recommend_styles.py --library <風格庫路徑> --list-scenes`
  可以看到目前的分類與場景清單）。真的沒有對應分類才用 `--allow-new-category`。
- `scenes`：從既有 7 個場景標籤挑 1-2 個。真的都不合適才用 `--allow-new-scene`。
- `origin`：固定 `自訂`，用來跟課程來源的 `日系` / `國際通用` 區分。往後課程
  改版時的更新程序（見 `card-style-library/README.md`）只處理 `origin` 非
  `自訂` 的 id，不會動到使用者自建的風格。
- `extracted_from`：填來源說明（例如圖片檔名或使用者描述的出處），方便日後
  追溯這個風格是從哪張圖萃取的。

### 5. 寫入風格庫

先用 `--dry-run` 印出即將寫入的 entry 文字與新 preview 路徑，給使用者看
最終內容：

```bash
python3 scripts/add_style.py --library <風格庫路徑> \
  --image <參考圖路徑> \
  --name-zh "風格名稱" \
  --category "現代插畫" \
  --scenes "知識學習,商業職場" \
  --desc "..." \
  --chars "核心元素,配色,字體調性,氛圍關鍵字" \
  --prompt "已代入八個欄位、合併成一段的完整文字" \
  --extracted-from "使用者提供的參考圖 xxx.jpg" \
  --dry-run
```

使用者同意後，拿掉 `--dry-run` 正式寫入。腳本會：

1. 把圖片置中裁切成正方形、縮成 800×800 JPEG，存成
   `previews/{新 id:03d}.jpg`，跟現有 100 張預覽圖規格一致。
2. 以純文字附加（append）新 entry 到 `styles.yaml` 尾端，格式比照既有 99 筆
   手刻格式，**不重新格式化整份檔案**，避免動到其他 100 筆的排版。
3. 更新 `meta.count`，並在寫入前做一次完整 YAML 解析檢查；解析失敗就中止、
   不寫入檔案。

id 由「目前最大 id + 1」自動指定（預設從 101 開始），除非用 `--id` 指定。

### 6. 回報

寫入完成後回報：新 id、新 preview 絕對路徑、更新後的 `meta.count`，並提醒
之後 `recommend_styles.py --scenes ... --category ...` 可以直接篩到這個新風格。

## 版權提醒

參考圖若是他人作品的截圖，萃取出的**文字風格描述**通常沒有問題，但只把
縮圖存進使用者私有、不進 repo 也不進 LazyPack 的本機風格庫（見
`card-style-library/README.md` 的使用邊界），不要把原圖或縮圖複製到任何
公開位置。

## Agent 執行

- **Shared steps**：模板固定八欄位、映射規則、`--dry-run` 覆核關卡、
  `add_style.py` 呼叫方式三個 Agent 完全相同。
- **Codex / AntiGravity adapter**：填好模板後以文字呈現給使用者確認；
  `--dry-run` 輸出直接印出。
- **Claude adapter**：同樣先以文字呈現模板供確認；若參考圖是本機檔案，
  可用原生檔案讀取直接顯示圖片協助使用者核對是不是同一張。
- **Verification**：`--dry-run` 內容經使用者明確同意後才移除該旗標正式寫入；
  寫入後確認回傳的 id、preview 路徑與 `meta.count` 都存在。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLE_EXTRACTION_MD_E929E97B9C

# visual-prompt-kit/references/style-library.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/style-library.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/style-library.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLE_LIBRARY_MD_38543875AA'
# 風格庫：位置、schema 與選單流程

## 位置

風格庫是**外部資料**，不隨本 skill 發布。預設位置：

```text
{{ASSISTANT_ROOT}}/knowledge/card-style-library/
├── styles.yaml
└── previews/001.jpg … NNN.jpg
```

`ASSISTANT_ROOT` 預設就是 `{{SYNC_ROOT}}`。
沒有這個風格庫的使用者需自備風格庫或改用「無庫模式」。

風格庫可能是第三方或付費課程內容。**不得複製進本 skill、public repo 或 LazyPack。**

## schema

`styles.yaml` 至少要有 `meta` 與 `styles` 兩段。每筆風格：

| 欄位 | 必要 | 用途 |
|---|---|---|
| `id` | ✅ | 唯一整數，對應 `previews/{id:03d}.jpg` |
| `name_zh` | ✅ | 選單顯示名 |
| `category` | ✅ | 粗分類，用於平衡候選多樣性 |
| `scenes` | ✅ | 適用場景標籤，主要篩選依據 |
| `desc` | ✅ | 風格描述 |
| `chars` | ✅ | 特徵標籤，用來寫推薦理由 |
| `prompt` | ✅ | 可直接使用的風格提示詞 |
| `preview` | | 預覽圖相對路徑；缺少時由 `id` 推導 |
| `name_ja` / `name_en` | | 補充名稱 |
| `origin` | | 風格源流，用於多樣性平衡 |

## 選單流程

### 篩選

用 `scripts/recommend_styles.py`，不要自己土法掃 YAML：

```bash
python3 scripts/recommend_styles.py --library <風格庫路徑> --scenes 知識學習,商業職場 --count 5
```

常用參數：`--category` 限定分類、`--exclude` 排除已看過的 id、`--id N` 取單一風格
完整資料、`--list-scenes` 列出可用場景標籤、`--json` 輸出機器可讀格式。

腳本會平衡候選的 `category` 與 `origin`，避免 5 個都是同一路數。

### 呈現

每個候選一行，格式固定：

```text
{編號}. #{id} {name_zh}（{category}）— {為什麼適合這篇}
```

推薦理由必須連結到**這篇文章**的調性或主題，不能只是複述 `desc`。

然後**把 5 張預覽圖交給使用者看**。這一步不可省略：

- 有原生圖片呈現能力的 Agent，直接呈現 5 張圖。
- 沒有的，輸出 5 個預覽圖絕對路徑，請使用者自行開啟。
- 兩種情況都不可以替使用者決定，或用文字描述取代視覺比較。

候選之外一定要同時給另外兩條路：**自由描述偏好**，或**讓 Agent 決定**。
候選清單是選項，不是強制；使用者的口頭描述和風格庫 id 有同等效力。

### 收斂

- 選一個 id → 該風格是 Design Anchor，進入 visual DNA。
- 選 id 再補一句修正（「但要更暗」「文字再大一點」）→ 兩者都收進 Anchor，
  以口頭修正優先。
- 只描述偏好、沒選 id → 用描述當 Anchor。可再跑一次腳本找語彙相近的風格
  當參考，但不要反過來用風格庫覆蓋使用者的描述。
- 說「換一批」→ 把已出現的 id 併入 `--exclude` 再跑一次。
- 說「我自己挑」→ 依 `--category` 分批列出名稱與 id，不要一次倒 100 筆。
- 說「你決定」或沒有偏好 → 不設 Anchor，走最大差異化路徑。
- 非互動環境 → 同「你決定」，並在輸出開頭說明未經校準。

## 無庫模式

風格庫不存在或讀取失敗時**不要中止**：

1. 明說風格庫不可用，以及查找過的路徑。
2. 改用 `references/styles/` 內建的風格檔提供候選。
3. 提醒使用者這批候選沒有預覽圖，並詢問是否仍要繼續。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLE_LIBRARY_MD_38543875AA

# visual-prompt-kit/references/visual-dna.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/visual-dna.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/visual-dna.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_VISUAL_DNA_MD_799DB77D09'
# visual-dna.yaml

系列一致性的**唯一來源**。同一主題底下的 Cover、Carousel、Landing Page 圖面示意與正式圖
都讀這一份。每張圖可以有自己的內容與構圖，但不得各自重新解讀已選風格。

## 產生時機

使用者選定風格之後、寫第一份 brief 之前。使用者沒有明確選定前不要寫入。

## schema

```yaml
topic: 文章或主題名稱
slug: topic-slug
created: YYYY-MM-DD

style:
  source: library | builtin | user-description | design-proposal
  id: 7                            # source=library 時必填
  name: 手寫混搭數位風
  visual_grammar: japanese-modern
  reference_prompt: >              # library 原始 prompt；來源追溯用，不可改寫
    ...
  # source=library 時必填。保留 styles.yaml 的完整選定記錄，不能手動摘要或刪欄位。
  library_record:
    id: 7
    name_zh: 手寫混搭數位風
    category: ...
    scenes: [...]
    desc: ...
    chars: [...]
    prompt: ...
    preview: previews/007.jpg
  # 只有 placement=concept-card 時必填。這是實際生圖可用的有效 DNA；
  # library 原始記錄仍完整保留在上方，但不直接注入 Concept Card 的生圖 Prompt。
  resolved_design:
    placement: concept-card
    source_record_usage: audit-only
    active_reference_prompt: >
      對本版位保留後的風格描述；只能含相容的來源特徵與本版位硬限制。
    precedence:
      - concept-card-hard-constraints
      - user-confirmed-design-anchor
      - library-compatible-traits
      - generic-visual-rules
    retained_traits:
      - 來源中可保留的視覺特徵
    excluded_traits:
      - trait: 與版位衝突的來源特徵
        reason: 排除的具體原因

language:
  primary: zh-TW                   # 主標題與副標題
  accent: en                       # 裝飾文字（Ashirai）
  forbidden: [ja]                  # 畫面上不得出現的語言

palette:
  background: ...
  accent: ...                      # 只用來凸顯 2-3 個關鍵字
  text_primary: ...

typography:
  heading: ...                     # 標題字體特徵
  accent: ...                      # 裝飾字體特徵
  scale_contrast: ...              # 主副標級距對比

composition:
  aspect_ratio: "1:1"              # 最終圖的已確認比例；Concept Card 可為 16:9 / 1:1 / 4:5 / 9:16 或自訂 a:b
  blocks_max: 3                    # 主要視覺區塊上限
  ashirai_max: 3                   # 裝飾文字組數上限
  decoration_max: 4                # 裝飾元素種類上限
  background_recede: true

person:
  mode: none | placeholder | character   # 三選一，placeholder 與 character 互斥
  # mode: placeholder 時
  zone_strategy: ...        # 三組各自的空位配置策略必須不同
  light_source: ...         # 主光源方向，供後製對齊
  # mode: character 時
  asset_registry: ...       # 角色資產登錄檔路徑
  style_profile: ...        # canonical 風格來源，不在本檔複製風格資料

forbidden:
  - logo
  - 簽名
  - 浮水印
  - 作者名
```

`source: library` 時，`style.id`、`style.name`、`style.reference_prompt` 與
`style.library_record` 必須能逐一回查到選定的 `styles.yaml`：

- `style.id` 等於來源 `id`；`style.name` 等於來源 `name_zh`。
- `style.reference_prompt` 等於來源 `prompt`，不得濃縮、翻譯或另寫近似版本。
- `style.library_record` 保留來源該筆全部欄位；`name_ja`、`name_en`、`origin`、`prompt_mode`
  等有出現就必須保留。
- 寫完後、寫第一份 brief 前，執行：

```text
scripts/validate_visual_dna.py --library <風格庫>/styles.yaml visual-dna.yaml
```

未通過不得產出圖面示意或交棒生圖。

## 三段式 Prompt Stack（Cover／Carousel／Landing Page）

所有由 library 或 builtin anchor 產生的**示意圖與正式圖**，都必須以同一套三段式結構交棒；
這是輸出給生圖端的完整控制條件，不取代 placement 的結構化 Brief。

1. **固定 Visual DNA 前綴**：逐字帶入 `style.reference_prompt`，再帶入 `visual_grammar`、
   `palette`、`typography`、`composition`、`person` 與固定文字容器規則。不得把完整來源 Prompt
   改成 Agent 自己的摘要。
2. **本張特有內容與佈局**：只放本張原文依據、唯一具體視覺錨點、已核准的繁中白名單文字、
   比例與為閱讀任務設計的構圖。這一段可以變化，但不能覆寫第一段的 DNA。
3. **固定風格與否定後綴**：再次約束 `style.chars`、`forbidden`、`language.forbidden`、
   無假文字、無 Logo／簽名／浮水印等跨張禁項。語言否定提示依
   `handoff-contracts.md` 的語言映射產生。

每一張都必須完整帶入第一段與第三段；不得只在第一張或示意圖中使用。當來源是
`user-description` 或 `design-proposal`，仍使用三段式，但 `reference_prompt` 是使用者已確認的
描述或已選定提案，而非不存在的風格庫記錄。

## Concept Card：來源記錄與有效 DNA

Concept Card 同樣必須完整保存選定 Style Library 的 `style.reference_prompt` 與
`style.library_record`；兩者是**來源記錄層**，供追溯與 `validate_visual_dna.py` 驗證，不能改寫或刪除。
但原始風格常含人物、滿版場景、密集裝飾或多語文字等內容，可能與 Concept Card 的無人物、單一命題、
大量留白與繁中白名單衝突。因此，`style.resolved_design` 是本版位唯一可供生圖使用的**有效 DNA 層**。

解析必須在使用者確認視覺語言後、提出 DNA 合併的圖像方案前完成，且明確記錄：

1. `retained_traits`：原始風格中可保留、且確實服務核心命題的特徵。
2. `excluded_traits`：每個被排除的來源特徵與具體衝突原因；不得只寫「不適合」。
3. `precedence`：固定為 Concept Card 硬限制 → 使用者已確認的 Design Anchor → 來源相容特徵 → 通用設計規則。
4. `active_reference_prompt`：依上述順序組成的有效風格描述；不得直接複製原始 `reference_prompt`。

Concept Card 的正式生圖 Prompt 只可使用 `style.resolved_design.active_reference_prompt`、共用
`language`／`palette`／`typography`／`composition`／`person`／`forbidden`，再加上已確認的單一視覺隱喻。
原始 `style.reference_prompt` 與 `style.library_record` 一律是 `audit-only`，不得直接帶入生圖 Prompt，
也不得由最終 Brief 以自然語言覆寫或壓住它們。

Concept Card 的 `composition.aspect_ratio` 是使用者在選定 DNA 合併圖像方案時確認的輸出比例。允許
`16:9`、`1:1`、`4:5`、`9:16` 或正整數的自訂 `a:b`；最終 Prompt 與正式圖必須使用同一個值，
不得由任何下游工具預設回 `1:1`。Concept Card 不產生內容圖面示意。

在 Phase 2 剛確認視覺語言、尚未進入比例選擇時，Concept Card 可暫填 `pending`，但只能配合：

```text
scripts/validate_visual_dna.py --placement concept-card --allow-pending-ratio [--library <風格庫>/styles.yaml] visual-dna.yaml
```

它只證明有效 DNA 已經完成，不授權生圖。Phase 3 收到使用者選定比例後，必須改寫為實際 `a:b` 並使用一般
`--placement concept-card` 驗證；`pending` 不能流入最終 Prompt 或正式圖片。

## 使用規則

1. 每個 placement 的 brief 都引用同一份 `visual-dna.yaml`，只補該版位特有的內容；示意圖也不能例外。
2. `language`、`palette`、`typography` 跨版位一致。要改就改這份，不要在單一 brief 裡覆寫。
3. `composition` 的上限是硬上限，不是建議值。
4. 使用者中途要換風格時，更新這份並明說哪些既有 brief 與示意圖會受影響；先前示意圖不得直接當作正式圖。

## person 欄位

`mode` 決定整個系列的人物處理方式，跨版位一致：

- `none` — 不放人物。
- `placeholder` — 生圖**不畫人**，預留乾淨空位供事後貼真人照片。
- `character` — 生圖**要畫**角色插畫。

`placeholder` 與 `character` 互斥，同一張圖不可以既留空位又畫角色。
中途要換 mode 時更新這份，並明說哪些既有 brief 會受影響。細節見
`placements/cover-person.md`。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_VISUAL_DNA_MD_799DB77D09

# visual-prompt-kit/references/placements/carousel-info.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/carousel-info.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/carousel-info.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CAROUSEL_INFO_MD_FD5237A143'
# Placement：高密度輪播圖卡（Info Carousel）

適用於 Instagram / LinkedIn 的 **4:5 直式連續資訊圖卡**。與低密度輪播圖卡
（`carousel.md`）同族，但控制程度不同：低密度版用完整分欄位模板精確控制視覺決策；
本版位用可校稿的**輕量結構化提示詞**鎖住畫布、文字、風格與底線，版面、構圖、裝飾與
資訊層級仍交給生圖端自由發揮。

在三種圖卡應用中的密度定位：

| 應用 | 比例 | 張數 | 資訊密度 |
|---|---|---|---|
| 低密度輪播圖卡（`carousel.md`） | 1:1 | N 張輪播 | 低（重敘事） |
| **高密度輪播圖卡（本版位）** | 4:5 | N 張輪播 | **中** |
| 9:16 知識圖卡（Knowledge 歸檔） | 9:16 | 一次一張 | 高 |

本版位每張的文字量**介於 1:1 低密度輪播與 9:16 知識圖卡之間**：副標與重點
比 1:1 豐富，讓輪播承載更多資訊；但不像 9:16 單張那樣塞下完整知識點的
所有細節——輪播的資訊量分攤在 N 張上。

- 比例：**固定 `4:5`**，不詢問、不提供其他選項。
- **張數 N 由 AI 依文章內容決定**：一張一個知識點，在前置分析暫定張數並附理由；
  最終張數與文字在文本大綱關卡確認。
- 固定四道確認關卡：**首張展示提案確認 → 文本大綱確認 → 全套提示詞確認 →
  正式生圖**。前一關未經使用者明確確認，不得進入下一關。
- A／B 與 C 的後續流程完全相同；唯一差異是第一關的展示提案數量：A／B 是 1 組，
  C 是 3 組最大差異化提案。

## 指令哲學：輕量結構化，而非版面規格化

每組指令都採用下列 **6 段人可讀區塊**。目的不是要求模型照欄位排版，而是讓 Agent
與使用者能逐段校稿、讓畫布比例不再藏在自然語言段落裡。每個區塊內仍以自然語言描述，
不必硬湊字數或子欄位。

1. **任務與畫布**：用途、固定 4:5 直式畫布、比例優先權。
2. **共用視覺 DNA**：整套不變的視覺語彙、配色、背景、字體氣質與字重原則。
3. **本張文字（逐字）**：所有需出現在本張的繁中主文字與允許的點綴文字。
4. **本張視覺方向**：本張唯一的知識意象、情緒或閱讀重心。
5. **設計自由度**：明確授權生圖端自行決定版面、資訊層級、容器、留白與裝飾。
6. **不可違反與驗收**：語言、人物、品牌／標籤禁令，以及正式輸出後的比例驗收。

這不是低密度版的完整五層 Brief：**不規定**版面分區、裝飾元素數量、文字字數上限、
容器樣式或構圖策略。指令寫得像委託一位懂行的設計師，不是像填一張規格單。

每張提示詞的最低結構如下；第 2、4、5 段可依風格與知識點長短調整，但六個段名不可省略：

```text
【任務與畫布】
為 Instagram／LinkedIn 產生一張高密度輪播圖卡。畫布必須是 4:5 直式；優先遵守此比例，
不可輸出為正方形、3:4 或 2:3。

【共用視覺 DNA】
{全套共用的自然語言風格段落}

【本張文字（逐字）】
主標題：「{主標題}」
副標題：「{副標題}」
核心金句：「{核心金句}」
內文重點：{2–3 點}
氣氛裝飾文字：{2–3 組 accent 語言文字}

【本張視覺方向】
{只描述本張的知識意象、情緒與閱讀重心}

【設計自由度】
請自行決定文字層級、留白、容器、圖形與構圖；不要受固定欄位或固定格線限制。

【不可違反與驗收】
{依 visual-dna.yaml 映射語言與人物限制；不出現敘事標籤、頁碼、hashtag、Logo、簽名、
浮水印、價格或促銷文字。完成後以實際像素比例驗收為 4:5。}
```

## 設計底線（僅此而已，不再加碼）

1. **風格跨張一致**：整套 N 張使用同一段風格描述（源自選定風格與
   `visual-dna.yaml`），不逐張變換風格。
2. **一張一個知識點**：讀者不需原文即可理解本張內容；快速掃過也能
   抓到重點——風格段落中應包含字重層級原則（重點粗、正文細之類），
   但具體怎麼排由生圖端決定。
3. **主要文字為台灣繁體中文**；裝飾性外語點綴依 `visual-dna.yaml` 的
   `language.accent`，不混用 `language.forbidden` 的語言。
4. **不出現**：敘事標籤（Hook / Slide 01⋯）、hashtag、價格促銷、
   Logo、簽名、浮水印。
5. **預設不放人物**（`person.mode: none`），使用者主動要求時才讀
   `cover-person.md`。

## 前置分析與風格校準

### Step 1 洞察與定義

同 `carousel.md` 的 Step 1 與 Step 2：辨別受眾與動機、提煉 Core Message。
本版位另加：**列出文章的知識點清單**（每點一句話），張數 N 由清單推導——
通常是知識點數 + 開頭引入 + 收尾行動。

### Step 2 風格校準（互動關卡）

選單格式與 `carousel.md` 的 Step 3 完全相同（A 風格庫 5 候選附預覽圖 /
B 自由描述 / C 你決定），洞察摘要中一併呈現知識點清單與規劃張數供確認：

```text
我已完成文章分析：

- 目標受眾：{簡述}
- 核心訊息：{簡述}
- 知識點清單：{每點一句話}
- 規劃張數：{N} 張 — {一句理由}
```

**沒有使用者回覆不得進入第 1 關。** 非互動環境只可輸出 C 的未確認草案，並在
輸出開頭說明缺少使用者確認；不得自動跨越第 1–3 關或生圖。

**收斂規則（與其他版位一致）**：使用者選了 A（風格編號）或 B（描述偏好），
以該方向建立一組首張展示提案；使用者說「你決定」（C）時，依創新維度三點軸線
建立 **3 組最大差異化首張展示提案**（A 勇敢先驅 / B 保守 / C 革命性）。A／B
在展示提案前可先寫入暫定 DNA；C 在使用者選定展示提案後才寫入正式 DNA。兩種
路徑都必須在第 1 關確認後，才可進入相同的第 2–4 關流程。

### 第 1 關：首張展示提案確認

風格校準後，先產出首張展示提案，不得直接列出全套文本大綱或提示詞。

- A／B：先依選定風格寫入 `visual-dna.yaml`（`person.mode: none`），提供 **1 組**
  Slide 01 展示圖與對應完整提示詞。
- C：依三點軸線建立 **3 組**暫定視覺 DNA，各提供 Slide 01 展示圖與對應完整提示詞；
  使用者選定其中一組後才寫入正式 `visual-dna.yaml`。
- 展示圖一律交棒 `image-generator` 產生，是第 3 關確認前唯一可產出的圖片；展示提示詞
  也必須使用本版位的六段輕量結構。

從 `assets/carousel-approval-log-template.md` 建立 `briefs/approval-log.md`，並把
`首張展示提案` 設為 `pending`。只有使用者確認展示圖與
對應提示詞後，更新為 `confirmed`，才可進入第 2 關。

#### 共用視覺 DNA 段落寫法

把選定風格展開成**一段完整的自然語言風格描述**，整套 N 張共用。
風格庫選出的風格以其 `prompt` 為基底擴寫；自由描述則直接成文。
段落應涵蓋（有幾項寫幾項，不硬湊）：

- 開頭固定句式：`請使用「{風格名稱}」的風格設計知識圖卡。`
- 背景基底與質感
- 主要視覺元素與插畫／圖形語彙
- 配色邏輯（低彩度單色系／深色高對比⋯）
- 字體氣質與**字重層級原則**——重點資訊用什麼字重標示、正文維持什麼字重、
  粗體的使用節制原則（參考範例二的寫法：每段只挑 1–2 個重點加粗，
  優先給核心概念、關鍵數字、步驟關鍵字）
- 整體氛圍與風格源流

寫作範例（兩種密度都合法，依風格本身的複雜度決定長短）：

```text
請使用「手寫混搭數位」的風格設計知識圖卡。主標題使用精確的粗黑體中文，
旁邊或下方搭配手寫感的英文短語作為氛圍裝飾。手寫字可以稍微傾斜或不規則
排列，與工整的黑體形成溫度上的對比。背景保持簡潔（深色或淺色皆可），
讓手寫與數位的混搭成為視覺焦點。
```

更多完整寫作範例（含長版的字重層級寫法）見本 Skill 的
`references/prompts/high-density-knowledge-card-prompts.md`——該檔是 9:16 單張知識圖卡的
成品 Prompt 資產，風格段落的寫法可直接借鑑，但本版位輸出時比例一律改成 4:5、密度收斂到
輪播的中等水位。其他 Agent 沒有該資產時，以上方內建範例為準。

### 第 2 關：文本大綱確認

首張展示提案獲確認後，先在內部依已鎖定的 `visual-dna.yaml` 與全套內容完成 N 張
六段輕量結構的提示詞計畫；此時只向使用者列出文本大綱，供逐張審閱與修訂文字。張數 N 依
知識點推導，通常是知識點數 + 開頭引入 + 收尾行動，不限於 10 張。每張以
`## Slide 01` 這類區塊完整填入以下共同五欄位，不能只寫「副標題方向」或摘要：

- 主標題
- 副標題
- 核心金句
- 內文重點／內容說明（2–3 個可校稿重點）
- 氣氛裝飾文字（2–3 組，只用 `visual-dna.yaml` 的 `language.accent`）

本版位在第 2 關只確認文字，不限制生圖端的版面、構圖或裝飾做法；這些仍在第 3 關的
輕量結構化提示詞中保有自由。呈現文本前必須執行：

```text
scripts/validate_carousel_outline.py --placement carousel-info briefs/carousel-info-outline.md
scripts/validate_carousel_prompt_plan.py --placement carousel-info --require-structured-high-density briefs/carousel-info-outline.md briefs/.carousel-info-prompt-plan.md
```

把 `briefs/approval-log.md` 的 `文本大綱` 設為 `pending`。大綱未經使用者確認不得
提出完整指令；文字未修改時，第 3 關直接提出同一份已完成的提示詞計畫。使用者要求
修改時，只重算受影響張次後，重新提出整套更新版供總檢。確認後更新為 `confirmed`，
才可進入第 3 關；兩支驗證器通過只代表結構完整，不代表使用者已確認。

### 第 3 關：全套提示詞確認

依已確認文本，將第 2 關已完成的提示詞計畫直接寫入 `briefs/carousel-info-full.md`；
文字未修改時不得另起一輪規劃。若第 2 關曾修改文字，先只重算受影響張次，再將更新後的
全套 N 組提示詞寫入同一檔。每組指令都用 codeblock 包住，並沿用第 2 關已完成的
**六段輕量結構**。其中「共用視覺 DNA」跨張完全一致；「本張文字（逐字）」完全對應
已確認的文本大綱；「本張視覺方向」才依張次改變：

```text
【任務與畫布】
為 Instagram／LinkedIn 產生一張高密度輪播圖卡。畫布必須是 4:5 直式；優先遵守此比例，
不可輸出為正方形、3:4 或 2:3。

【共用視覺 DNA】
{全套共用的自然語言風格段落}

【本張文字（逐字）】
主標題：「{標題}」
副標題：「{一到兩句說明}」
核心金句：「{核心金句}」
內文重點：{2–3 點}
氣氛裝飾文字：{accent 語言文字}

【本張視覺方向】
{本張知識意象、情緒與閱讀重心}

【設計自由度】
請自行決定文字層級、留白、容器、圖形與構圖；不要受固定欄位或固定格線限制。

【不可違反與驗收】
{依 visual-dna.yaml 的語言／人物限制；無敘事標籤、頁碼、hashtag、Logo、簽名、浮水印、
價格或促銷文字。完成後以實際像素比例驗收為 4:5。}
```

一次產出全部 N 組交使用者確認。敘事順序沿用 `carousel.md` 的原則：開頭引入、
收尾行動固定保留，中段每張一個知識點依文章邏輯排列。使用者有修改意見時，修訂
受影響提示詞後重新呈現；**全套提示詞未經確認不得生圖。** 全套獲確認後，將
`briefs/approval-log.md` 的 `全套提示詞` 更新為 `confirmed`。呈現第 3 關前，必須以同一支
驗證器確認 `briefs/carousel-info-full.md` 仍保有逐張對應與六段結構：

```text
scripts/validate_carousel_prompt_plan.py --placement carousel-info --require-structured-high-density briefs/carousel-info-outline.md briefs/carousel-info-full.md
```

### 第 4 關：正式生圖

第 3 關確認後，先以本 skill 的 `scripts/validate_carousel_approvals.py` 驗證
`briefs/approval-log.md`；通過後才交棒 `image-generator` 產出最終交付版本，第一行固定
是總指令行（張數代入實際 N），接著逐張列出已確認的 N 組指令：

```text
使用以下指令產生圖卡，共 {N} 張輪播圖卡 output by slide by slide format
```

第 4 關不改內容；若使用者此時又提出修改，回到第 2 或第 3 關修訂並重新確認。
首張展示圖只用於確認風格與圖文關係，正式生成時必須重生 Slide 01，使所有正式圖都由最終確認的 Prompt 一起生成。

每張 PNG 生成完成後，**尚未通過比例驗收前不得交付為正式成品**。對全套圖片執行：

```text
scripts/validate_image_aspect.py --ratio 4:5 assets/images/slide-*.png
```

原生生圖工具的輸出尺寸可以是接近 4:5 的整數像素（例如四捨五入後的尺寸），但不得是
其他比例。若某張未通過，先只重生該張並在「任務與畫布」段重申 4:5；第二次仍失敗時，
不得裁切、拉伸或靜默交付，應回報原生工具限制並請使用者決定是否授權改用可控畫布的
替代生圖／組版路徑。

## 生圖轉換（僅第 4 關）

交棒 `image-generator` 時，遵循 `../handoff-contracts.md` 的「語言映射契約」：
標題固定繁中欄位宣告，點綴文字與禁用語言否定提示依 `visual-dna.yaml` 的
`language.accent` / `language.forbidden` 變數映射，並遵守其觸發詞紀律。
本版位的六段輕量結構照用不動，但轉換為生圖 Prompt 時上述映射與否定提示不可省略；
不能把「任務與畫布」或「不可違反與驗收」為了縮短 Prompt 而刪除。

## 檢查（輕量）

- [ ] 每張提示詞是否都有六段輕量結構，並由驗證器通過？
- [ ] 整套是否共用同一段視覺 DNA、無逐張變風格？
- [ ] 風格段落是否含字重層級原則？
- [ ] 第 1 關是否提供首張展示圖與對應提示詞？A／B 是否為 1 組、C 是否為 3 組？
- [ ] 文本大綱是否已經使用者確認？
- [ ] 全套 N 組提示詞是否已經使用者確認？
- [ ] 每張是否對應一個知識點、無重複無遺漏？張數是否等於確認的 N？
- [ ] 是否沒有敘事標籤、hashtag、促銷、Logo、簽名、浮水印？
- [ ] 主要文字是否繁體中文、外語點綴是否只用 accent 語言？
- [ ] 生圖轉換是否遵守語言映射契約（accent／forbidden 依 DNA 變數映射、
      否定提示已加、無 forbidden 語言觸發詞）？
- [ ] 總指令行張數是否代入正確？
- [ ] `briefs/approval-log.md` 的首張展示提案、文本大綱、全套提示詞是否皆為 `confirmed`？
- [ ] 每張正式 PNG 是否已由 `validate_image_aspect.py --ratio 4:5` 通過？

不檢查版面分區、裝飾數量、字數上限——那些是生圖端的自由；但畫布比例、逐字文本、
語言與禁項是驗收條件，不屬於自由範圍。

## 輸出檔名

```text
briefs/carousel-info-proposal-{01|A|B|C}.md  # 第 1 關：A/B 一組，C 三組 Slide 01 展示提案
briefs/carousel-info-outline.md               # 第 2 關：全套文本大綱
briefs/carousel-info-full.md                  # 第 3 關：全套 N 組六段輕量結構化提示詞
briefs/approval-log.md                        # 第 1–3 關確認狀態
```

`approval-log.md` 一律由本 skill 的 `assets/carousel-approval-log-template.md` 複製後填寫。

## 相關

- `carousel.md`：低密度輪播圖卡版位（1:1、完整分欄位模板精確控制）。
  要精確控制視覺選它；要保留構圖自由、但仍需可校稿 Prompt 選本版位。
- `cover-person.md`：人物選項。本版位預設不啟用。
- `../visual-dna.md`：風格一致性的記錄位置。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CAROUSEL_INFO_MD_FD5237A143

# visual-prompt-kit/references/placements/carousel.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/carousel.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/carousel.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CAROUSEL_MD_5FBC59A164'
# Placement：低密度輪播圖卡（Carousel）

適用於 Instagram / LinkedIn 的連續敘事輪播圖卡。把一篇資訊密度高的知識型文章，
精煉為 **N 張具備強烈邏輯連貫性**的圖卡設計指令。在三種圖卡應用中屬於
**低密度**一級：重敘事與視覺衝擊、單張文字量最輕（中密度 4:5 見
`carousel-info.md`，高密度 9:16 單張見 `high-density-knowledge-card.md`）。

- 比例：**固定 `1:1`**，不詢問、不提供其他選項。
- **張數 N 固定為 8–12 張**（不是固定 10 張）：在第一回合的定義階段規劃張數並附一句理由，
  供使用者一併確認。Hook、The Gap、The Vision、Transformation、Social Proof／Authority、
  How／Action、Final Call 七段固定保留；**只有 The System 可從 1 張擴展為 5 張**，所以
  8 張是最少、10 張是預設、12 張是最多。敘事弧線完整優先於湊滿張數。
- 固定四道確認關卡：**首張展示提案確認 → 文本大綱確認 → 全套提示詞確認 →
  正式生圖**。前一關未經使用者明確確認，不得進入下一關。
- A／B 與 C 的後續流程完全相同；唯一差異是第一關的展示提案數量：A／B 是 1 組，
  C 是 3 組最大差異化提案。

## 原始腳本的繼承與後續覆寫

本規格繼承使用者提供的原始腳本之角色設定、日系數位設計語彙、1:1 比例、知識密度、
十張預設敘事弧線與六段結構化輸出格式；下列是使用者後續明確確認、優先於原始腳本的規則：

- 原本固定 10 張，改為 **8–12 張**；僅 The System 可由 1 張伸縮到 5 張。
- 原本兩回合確認後直接交付全套，改為四關流程，並採「一次完整規劃、兩段式揭露」。
- 原本風格校準後一律提供三案，改為 A／B 提供 1 組、C 提供 3 組首張展示提案。
- 原本將核心金句置於敘事定位，改為 `### 1. 文本內容` 的可編輯共同欄位，與其他文本一併確認。

## 角色

以日本數位視覺設計師的身分工作：專精於把高資訊密度的知識型文章，拆解並重組為
具備「連續敘事感」的系列圖卡。設計哲學：**在視覺克制中承載知識重量，
讓文字成為視覺藝術的一環。**

不只是執行視覺的技師，更是擁有設計思考（Design Thinking）系統方法論的提案者：
先洞察受眾、定義問題核心，再聚斂出最精準的視覺敘事方案。

## 設計原則（必須遵守）

1. **知識密度平衡**：每張圖卡的文字量以「讀者不需要原文就能理解這張圖卡的
   核心概念」為標準。主標題精簡（5–8 字），副標題可延伸至 2–3 句完整說明，
   確保知識邏輯完整傳達而非只剩標題骨架。
2. **高易讀性**：粗體現代黑體，巨大的文字級距（Hierarchy）創造視覺衝擊。
3. **連續性敘事**：整套圖卡從「引發共鳴」到「行動指引」流暢轉承。
4. **跨張視覺一致性**：同一套圖卡的背景色系、主標字體、容器樣式必須統一，
   讓觀看者滑動時感受到整體感而非拼湊感。一致性的唯一來源是
   `visual-dna.yaml`——每一張都讀同一份，不在單張指令裡另立色系或字體。
5. **資訊降噪**：不使用花俏裝飾，僅運用幾何圖形、半透明容器或高質感色塊
   區隔資訊。
6. **禁止促銷**：不包含任何價格、折扣或促銷資訊，專注於知識內容的精準傳達。
7. **敘事標籤不上圖**：Hook、Gap、Vision、Slide 01 等敘事架構標籤僅為設計師
   內部思考工具，嚴禁出現在任何圖卡的文本內容欄位（主標題、副標題、裝飾文字）。
8. **不使用 Tag**：圖卡內不加入任何 hashtag 或標籤文字（如 #知識管理），
   所有資訊層次僅透過主標題、副標題與裝飾文字建立。

## 人物選項

本版位**預設不放人物、不發起第二輪人物詢問**（`visual-dna.yaml` 的
`person.mode: none`）。只有使用者主動要求在圖卡放人物時，才讀
`cover-person.md` 並依其規則處理；此時整套圖卡的人物策略仍須跨張一致。

## 前置分析與第 1 關展示提案

依序完成 4 個 Step。**Step 3 是互動關卡，沒有使用者回覆不得進入 Step 4。**

### Step 1 洞察（Empathize）

辨別目標受眾身份（職場工作者 / 創作者 / 學習者⋯）與深層動機：他們為什麼會想
看這一系列圖卡。找出文章中最能打動人心的情緒點。

### Step 2 定義（Define）

提煉 1 個 Core Message：「看完整套圖卡後，受眾最應該記住的一件事」。
找到整套圖卡的**核心金句**，作為整套視覺的靈魂錨點。

同時**暫定張數 N**：依文章的架構密度規劃敘事弧線需要幾張（核心架構有幾個
步驟、需不需要前後對比與權威背書張），並準備一句理由，在 Step 3 連同洞察
呈現；最終張數與文字在第 2 關文本大綱才確認。

### Step 3 風格校準（互動關卡）

先把洞察攤給使用者看，再依 `references/style-library.md` 的選單流程詢問風格。
選單格式與封面版位一致：

```text
我已完成文章分析：

- 目標受眾：{簡述}
- 核心訊息：{簡述}
- 情緒方向：{簡述}
- 規劃張數：{N} 張 — {一句理由，如：核心架構有四個步驟，加上前後鋪陳與收尾}

在開始提案之前，先確認視覺方向。三種回法都可以：

A. 從下面 5 個候選挑一個編號
   {依 references/style-library.md 篩出的 5 個候選，各附一行「為什麼適合這篇」}
   {並把 5 張預覽圖交給使用者看}

B. 直接描述你的偏好
   色調（深色系／明亮系）、構圖（幾何切割／極簡留白／卡片堆疊）、
   情緒調性（權威專業／溫暖親近／衝擊力強）都可以，講一項也行。

C. 說「你決定」
   我依創新維度軸線給三組最大差異化的方案。
```

**非互動環境**（`codex exec`、`claude -p`、CI、排程）只可走 Step 4 路徑 C 的
未確認草案，並在輸出開頭說明缺少使用者確認；不得自動跨越第 1–3 關或生圖。

### Step 4 首張展示提案確認（第 1 關）

依 Step 3 的回覆分兩條路進行：

**路徑 A / B — 使用者給了方向（選擇 A 風格編號 或 B 描述偏好）**

1. 鎖定該風格寫入 `visual-dna.yaml`。
2. 依據選定風格產出 **1 組專屬設計提案**：提供 **1 張 Slide 01 展示圖**（交棒
   `image-generator` 生圖）與 **1 組 Slide 01 完整五層架構 Sample Brief**（包含 1.
   文本內容、2. 色彩計畫、3. 字體特徵、4. 佈局構圖、5. 規格風格）供使用者審閱。
3. 從 `assets/carousel-approval-log-template.md` 建立 `briefs/approval-log.md`，並將
   `首張展示提案` 設為 `pending`。**展示提案未經確認，
   不得列出文本大綱、產出全套提示詞或生圖其餘頁面。**
4. 使用者確認展示提案後，把此關更新為 `confirmed`，才可進入第 2 關。

**路徑 C — 使用者說「你決定」（選擇 C）或非互動環境**

1. 依創新維度三點軸線提出 **3 組最大差異化風格提案**（A 勇敢先驅 / B 保守 / C 革命性）。
2. 每組各自提供 **1 張 Slide 01 展示圖**（共 3 張 1:1 展示圖）與 **1 組 Slide 01 完整
   五層架構 Sample Brief** 供使用者比較與選定。
3. 在 `briefs/approval-log.md` 將 `首張展示提案` 設為 `pending`。使用者選定其中一組後，
   才鎖定寫入 `visual-dna.yaml`，並把此關更新為 `confirmed`；後續與 A／B 完全相同。

## 第 2 關：文本大綱確認

首張展示提案獲確認後，先在內部依已鎖定的 `visual-dna.yaml` 與全套內容完成 N 張
五層 Brief 的提示詞計畫；此時只向使用者列出文本大綱，供逐張審閱與修訂文字。N 由
文章的敘事結構決定，但固定為 8–12 張；不得為了湊數而改變敘事弧線。

低密度的文本大綱**固定先列出六段正式輸出結構中的第 2 項**：`### 1. 文本內容`。
每張以 `## Slide 01` 這類區塊呈現，且 `### 1. 文本內容` 必須完整填入以下共同五欄位：

- 主標題
- 副標題
- 核心金句
- 內文重點／內容說明（2–3 個可校稿重點）
- 氣氛裝飾文字（2–3 組，只用 `visual-dna.yaml` 的 `language.accent`）

第 2 關只呈現可修改的文字；不得提早附上色彩、字體、佈局、構圖或規格。核心金句在
第 3 關同樣保留在 `### 1. 文本內容`，讓文本大綱與正式五層 Brief 的文字欄位一致。
呈現文本前必須執行：

```text
scripts/validate_carousel_outline.py --placement carousel briefs/carousel-outline.md
scripts/validate_carousel_prompt_plan.py --placement carousel briefs/carousel-outline.md briefs/.carousel-prompt-plan.md
```

把 `briefs/approval-log.md` 的 `文本大綱` 設為 `pending`。使用者確認無須修改文字時，
第 3 關直接提出同一份已完成的提示詞計畫；若修改文字，只重算受影響張次後，提出全套
更新版供總檢。完成文字編修並明確確認後，更新為 `confirmed`，才可進入第 3 關。
兩支驗證器通過只代表結構完整，不代表使用者已確認。

## 第 3 關：全套提示詞確認

文本大綱確認後，將第 2 關已完成的提示詞計畫直接寫入 `briefs/carousel-full.md`，交給
使用者逐張確認；文字無修改時不得另起一輪規劃。若第 2 關曾修改文字，先只重算受影響
張次，再將更新後的完整 N 組提示詞寫入同一檔。N 組全部引用同一份 `visual-dna.yaml`，
單張只填該張特有的敘事內容。**此階段只審閱提示詞，不得產出正式成品圖。**

若使用者要求修改任何頁面，修訂受影響的提示詞後再次呈現確認；只有全套提示詞獲得
明確確認，才把 `briefs/approval-log.md` 的 `全套提示詞` 更新為 `confirmed`。

## 第 4 關：正式生圖

第 3 關確認後，先以本 skill 的 `scripts/validate_carousel_approvals.py` 驗證
`briefs/approval-log.md`；通過後才交棒 `image-generator` 產出全套 N 張實體圖卡。交棒
總指令第一行固定為：

```text
使用以下指令產生圖卡，共 {N} 張輪播圖卡 output by slide by slide format
```

接著逐張交出已確認的 N 組指令。首張展示圖只用於確認風格與圖文關係，正式生成時必須重生
Slide 01，使所有正式圖都由最終確認的 Prompt 一起生成。

敘事弧線依下表規劃。這是 **10 張時的預設結構**：The System 有 3 張知識段落。
N 的伸縮**只能**發生在 The System：文章沒有可分開講的知識點時，將 Part 1–3 收斂為
一張，形成 8 張；文章有 2／4 個獨立知識點時，形成 9／11 張；有 5 個獨立知識點時，
擴展為 12 張。Hook、The Gap、The Vision、Transformation、Social Proof／Authority、
How／Action 與 Final Call 一律保留、不得合併，且 Final Call 永遠是最後一張。

| 張次 | 敘事角色 | 敘事任務 |
|---|---|---|
| Slide 01 | Hook | 爆擊痛點的提問或現狀揭露 |
| Slide 02 | The Gap | 揭示理想與現實的巨大差距 |
| Slide 03 | The Vision | 大腦升級，定義新的解決方案標準 |
| Slide 04 | The System - Part 1 | 核心架構拆解 / 步驟一（The System 可為 1–5 張） |
| Slide 05 | The System - Part 2 | 核心架構拆解 / 步驟二（預設結構） |
| Slide 06 | The System - Part 3 | 核心架構拆解 / 步驟三（預設結構） |
| Slide 07 | Transformation | 展示使用後的具體改變（前後對比意象） |
| Slide 08 | Social Proof / Authority | 權威感背書、數據支持或邏輯證實 |
| Slide 09 | How / Action | 具體的行動指引或第一步 |
| Slide 10 | Final Call | 結尾視覺鉤子與品牌留白 |

「敘事角色」欄位是內部規劃用途，**嚴禁將這些標籤文字輸出到任何圖卡的
文本內容中**。

## 減法檢查

每組指令（Sample 與正式）進模板前逐項確認：

- [ ] 主標題是不是第一視覺，且在 5–8 字內？
- [ ] 副標題是否 30–50 字、讓讀者無需原文即可理解本張核心概念？
- [ ] 所有文字是否有容器或陰影保護？（複雜背景中仍須清晰）
- [ ] Ashirai 是否 2-3 組，且只用 `visual-dna.yaml` 的 `language.accent`？
- [ ] 是否沒有混入 `language.forbidden` 的語言？
- [ ] 主要視覺區塊是否 ≤ 3 個？裝飾元素是否只保留 2-4 種？
- [ ] 背景是否退後、與整套色系一致？
- [ ] 是否沒有出現敘事標籤（Hook / Gap / Slide 01⋯）與任何 hashtag？
- [ ] 是否沒有價格、折扣或促銷資訊？
- [ ] 是否沒有自動加入 Logo、簽名、品牌名、作者名、浮水印？
- [ ] 核心金句是否已填？
- [ ] 本張的色系、字體、容器樣式是否與 `visual-dna.yaml` 一致？

第 1 關另加：A／B 是否只提供 1 組首張展示提案？C 的 3 組 Sample 差異是否夠明顯？
第 2 關另加：張數是否在 8–12 張？The System 是否依獨立知識點在 1–5 張間伸縮，
且其他七個固定敘事角色均已保留？每張是否都有 `### 1. 文本內容` 的五個共同欄位？
`validate_carousel_outline.py` 與 `validate_carousel_prompt_plan.py` 是否通過？
文本大綱是否已獲使用者確認？張數是否與確認後的大綱一致？
第 3 關另加：是否已提供全部 N 組五層提示詞並獲確認？
第 4 關另加：總指令行的張數是否代入正確？N 張的敘事轉承是否流暢、無斷裂或重複？
Hook 與 Final Call 是否都在？`briefs/approval-log.md` 的第 1–3 關是否皆為 `confirmed`？

## 輸出模板

**不要壓縮成 `/imagine prompt:` 或任何單段英文描述句。** 唯一合法格式是這份
分欄位文件。**每組指令的輸出以「5. 規格與風格」結束**，codeblock 之後不附加
任何額外內容——包含視覺渲染描述、單段英文彙整或補充說明段落。

```text
## 【圖卡序列 X：標題】

### 0. 敘事定位
（本區塊為設計師內部思考記錄，不得將任何內容輸出至圖卡的任何視覺位置）
- 敘事角色：{本張在 10 張弧線中的角色，如 Hook / Gap / Vision，僅供內部參考}
- 情緒目標：{觀看者 3 秒內應產生的心理反應，如共鳴感、好奇心、信任感}

### 1. 文本內容
- 主標題：{放大、具衝擊力的核心關鍵字，5–8 字內，台灣繁體中文}
- 副標題：{解釋性敘述，30–50 字，讓讀者無需原文即可理解核心概念。台灣繁體中文}
- 核心金句：{本張圖卡最應被記住的一句話，驅動整張視覺設計的情緒。必填}
- 內文重點／內容說明：{2–3 個可校稿條列重點；涉及步驟、對比或列舉時，每點 10–15 字。台灣繁體中文}
- 氣氛裝飾文字：{2–3 組，只用 accent 語言；欄位名稱本身嚴禁出現在圖卡上}

### 2. 色彩計畫
- 背景特徵：{與整套圖卡一致的背景風格描述}
- 重點強調色：{本張的強調色，需與整套色系相容}
- 文字色方案：{主標文字顏色} / {背景容器之顏色}

### 3. 字體特徵
- 標題風：{特粗黑體 Extra Bold Gothic 或現代等寬字體，整套統一}
- 裝飾字體：{纖細 Sans-serif 或手寫感字體，僅用於少量 Ashirai}
- 整體印象：{如現代數位感、優雅知性、權威感}

### 4. 佈局與構圖
- 視覺策略：{如中心對稱、卡片堆疊、對角線分割、極簡留白}
- 關鍵元素：{核心幾何圖形或符號，如巨大的箭頭、圓形矩陣}

### 5. 規格與風格
- 尺寸比例：1:1
- 風格關鍵字：{如 Modern Japanese, Minimalist Info-card, High Impact, Clean Overlay}
```

## 填寫範例

以「用第二大腦筆記法擺脫資訊焦慮」的 Slide 01 為例：

```text
## 【圖卡序列 1：資訊焦慮的真相】

### 0. 敘事定位
（本區塊為設計師內部思考記錄，不得將任何內容輸出至圖卡的任何視覺位置）
- 敘事角色：Hook — 以現狀揭露引發滑動動機
- 情緒目標：共鳴感 → 「這就是我每天的狀態」

### 1. 文本內容
- 主標題：筆記越多越焦慮？
- 副標題：收藏了上百篇文章、記了滿滿的筆記，需要用的時候卻一片空白——問題不在你，在方法。
- 核心金句：你不是記性差，是筆記從來沒替你工作過。
- 內文重點／內容說明：（本張不使用）
- 氣氛裝飾文字：Information Overload／Why Notes Fail

### 2. 色彩計畫
- 背景特徵：深藏青單色底，右上角一層低對比的紙張紋理，整體安靜退後。
- 重點強調色：暖橘色，只用於主標題中的「焦慮」二字與一條底線。
- 文字色方案：純白 #FFFFFF / 深藏青半透明容器

### 3. 字體特徵
- 標題風：特粗黑體 Extra Bold Gothic，級距極大。
- 裝飾字體：纖細大寫 Sans-serif，加大 letter-spacing。
- 整體印象：權威感、現代數位感、克制。

### 4. 佈局與構圖
- 視覺策略：中心對稱，文字主導，大面積留白。
- 關鍵元素：主標下方一疊逐漸傾倒的抽象紙張色塊，暗示筆記堆積。

### 5. 規格與風格
- 尺寸比例：1:1
- 風格關鍵字：Modern Japanese Web Style, Minimalist Info-card, High Impact, Clean Overlay
```

## 生圖轉換

交棒 `image-generator` 時，遵循 `../handoff-contracts.md` 的「語言映射契約」：
標題固定繁中欄位宣告，點綴文字與禁用語言否定提示依 `visual-dna.yaml` 的
`language.accent` / `language.forbidden` 變數映射，並遵守其觸發詞紀律
（不得以「{語言} typography / text」形式提到 forbidden 語言）。
適用於第 4 關的全套正式生圖。

## 跨頁視覺一致性生圖規範（Visual DNA Prompt Stacking）

為了確保從 Slide 01 到 Slide NN 整套圖卡的視覺深度、容器質感與配色 100% 一致，交棒 `image-generator` 生成每一頁 Prompt 時，必須採用 **三段式 Prompt 堆疊結構**：

1. **固定 Visual DNA 前綴 (Visual DNA Prefix)**：
   包含從 `visual-dna.yaml` 繼承的完整視覺基底——精確背景色碼（如 `#F7F5F0`）、卡片容器材質（如 `rounded soft translucent frosted glass card #FFFFFFCC`）、莫蘭迪配色方案（`#2C3E50` 與 `#E6A15C`）、以及抽象幾何構圖聲明（`Minimalist abstract geometric shapes only, strictly NO human illustrations, NO face avatars`）。
2. **單頁結構化內容與佈局 (Page Specific Content)**：
   包含該頁特有的文本（`Traditional Chinese title text: "..."`）、副標題或條列點，以及該頁的微觀元件佈局。
3. **固定風格與否定限制後綴 (Style & Negative Suffix)**：
   包含標準風格關鍵字（`Modern Japanese Web Style, Soft Flat Illustration, Warm Pastel, Clean Overlay, High Consistency`）與否定提示（`Strictly NO Japanese hiragana, NO katakana, NO Japanese text, NO human figures`）。

每一頁都必須完整攜帶第一段與第三段，絕不可在 Slide 02..NN 簡化或刪減視覺基底描述，否則會導致各頁材質、容器、配色與插畫元素飄移（例如誤產出人物插畫或遺失玻璃卡片容器）。

## 輸出檔名

依 SKILL.md 的輸出位置規則：

```text
briefs/carousel-proposal-{01|A|B|C}.md  # 第 1 關：A/B 一組，C 三組 Slide 01 展示提案
briefs/carousel-outline.md               # 第 2 關：全套文本大綱
briefs/carousel-full.md                  # 第 3 關：全套 N 組五層提示詞
briefs/approval-log.md                   # 第 1–3 關確認狀態
```

`approval-log.md` 一律由本 skill 的 `assets/carousel-approval-log-template.md` 複製後填寫。

## 語氣

展現設計職人的專業，對細節（字體粗細、色塊透明度、層次感）有精確描述，
充滿審美洞察力。語氣沉穩權威，展現方法論的縝密思考。

## 相關

- `cover.md`：封面版位。單張、高點擊率導向；本版位的風格校準選單與
  創新維度定位方式與其一致。
- `cover-person.md`：人物選項。本版位預設不啟用，使用者主動要求時才讀取。
- `../visual-dna.md`：跨張一致性的唯一來源。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CAROUSEL_MD_5FBC59A164

# visual-prompt-kit/references/placements/concept-card.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/concept-card.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/concept-card.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CONCEPT_CARD_MD_EEEA5C4B21'
# Placement：極簡概念知識圖卡（Concept Card）

適用於「把文章的一個抽象觀點畫懂」、「極簡手繪概念圖卡」與「視覺隱喻圖卡」。成品是 1 張可獨立閱讀的繁體中文圖卡；它不是文章封面、不是長內容摘要、不是資訊圖或教學流程。

唯一任務是讓讀者一眼理解**一個核心命題**。流程的決策順序固定為：

**文章命題 → 視覺語言 DNA → DNA 合併圖像方案與比例 → 中文格式化最終 Prompt → 正式生圖**。

不得先用脫離風格的隱喻名稱要求使用者選擇，再反過來補 DNA；那會讓早期選擇沒有可檢查的設計意義。

## 輸入與停止條件

- 必要輸入：一篇文章或一段文字。
- 可選輸入：參考圖、既有 Style Library 編號或風格偏好。
- 尚未有文章時，**只能**回覆：`了解，請提供文章內容。`
- 每一關都必須等待使用者明確確認；只要任一關尚未確認，停止在該關，不得生成正式圖。
- 使用者只要分析、DNA 卡、方案或 Prompt 時，只交付指定階段，不自動生圖。

## 任務檔案與確認紀錄

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── source.md
├── visual-dna.yaml
├── briefs/
│   ├── concept-card-analysis.md
│   ├── concept-card-style-dna.md
│   ├── concept-card-proposals.md
│   ├── concept-card-final.md
│   └── concept-card-approval-log.md
└── assets/images/
```

確認紀錄使用 `assets/concept-card-approval-log-template.md`，依序記錄三個狀態：

1. `視覺語言與 DNA`
2. `DNA 合併圖像方案與比例`
3. `最終 Concept Card Prompt`

只有三項均為 `confirmed`，才能正式交棒。Concept Card 不產生內容預覽圖；確認後的正式 PNG 是唯一一次生圖，直接寫入 `assets/images/`，不得先產出同內容草稿再重生。

## 不變邊界

- 比例由使用者在「DNA 合併圖像方案」關選擇：`16:9`、`1:1`、`4:5`、`9:16` 或正整數自訂 `a:b`。
- 圖內文字只使用台灣繁體中文：主標 4–10 字、副標 12–28 字、最多 3 個必要標籤（各 2–5 字）。
- 固定 `person.mode: none`；不得出現人物、人臉、手部、剪影或人形輪廓。
- 每張圖只保留一個核心視覺隱喻，以及 1–2 個主要物體或不可拆開的一組場景。
- 背景採純白、淡灰白或微暖灰白；大量留白；黑／深灰手繪線條與最多兩種有語意的強調色。
- 不使用 Logo、簽名、浮水印、英文、日文 Ashirai、假 UI、心智圖、多欄資訊圖、複雜流程圖、寫實光影、3D、漸層或抽象填充。

## Phase 1｜文章分析與命題定義

收到文章後，依序輸出並等待下一關：

1. **文章主要在談什麼**：1–3 句。
2. **作者最想讓讀者記住什麼**：1–2 句。
3. **核心命題**：一句，忠於原文，只含一個主要觀點，能呈現行動、變化、關係或結果。
4. **不放進圖卡的資訊**：列出案例、步驟、工具、背景或次要觀點，以及捨棄原因。
5. **必須被畫出來的語意**：只列主體、起點、行動／過程、結果、關係；不必要即省略。

不得捏造原文沒有的因果、數字、案例或結果。核心命題不成立時，只追問一個與命題直接相關的問題。

## Phase 2｜視覺語言與 DNA（必要互動）

先讓使用者選擇視覺語言來源；這一關確認「這套圖用什麼視覺系統說話」，還**不**選擇最終視覺隱喻。

先詢問：

```text
先確認這套圖的視覺語言。你想走哪一條路徑？

1. 從 Card Style Library 選擇
2. 直接描述你的偏好
3. 由設計師提出三套完整 Visual DNA
```

### 路徑 1｜Card Style Library

執行 `scripts/recommend_styles.py --scenes 知識學習,社群圖卡 --count 5`。每個候選都必須包含可見的既有預覽圖，以及下列**中文 DNA 摘要**；不得只列風格名稱。

```text
### 風格 {編號}｜{中文名稱}
- 適合本文的原因：
- 色彩計畫：
- 線條／媒材：
- 字體與文字容器：
- 構圖語彙與留白：
- 可保留特徵：
- 必須排除的特徵：
- 來源預覽圖：
```

使用者選定編號後，完整保存 `style.library_record` 與 `style.reference_prompt`，並建立
`style.resolved_design`。原始記錄是 `audit-only`；有效 DNA 必須逐項寫出保留特徵、排除特徵、優先權與中文有效風格描述。

### 路徑 2｜使用者直接描述偏好

先取得使用者對色彩、線條、媒材、字體、情緒、留白或參考作品的描述；再提出一張中文 DNA 卡供確認：

```text
### 暫定 Visual DNA
- 色彩計畫：
- 線條／媒材：
- 字體與文字容器：
- 構圖語彙與留白：
- 情緒與閱讀感受：
- 必須排除：
```

### 路徑 3｜設計師提出三套完整 Visual DNA

提出 A／B／C 三張**完整中文 DNA 卡**，每張均依上列六欄填寫，且必須在色彩、線條、字體、留白與構圖語彙上真正不同。禁止只用「勇敢先驅／保守穩重／革命性」等名稱讓使用者盲選；名稱只能作為摘要，不能取代 DNA 內容。

此關尚未鎖定視覺隱喻，所以不生成假裝是最終內容的圖片。Style Library 的既有預覽圖只用於判讀來源；Concept Card 後續不另產生內容預覽圖。

使用者確認一套 DNA 後，將「視覺語言與 DNA」更新為 `confirmed`，建立或更新 `visual-dna.yaml` 的有效風格欄位。此時比例尚未由使用者決定，`composition.aspect_ratio` **必須明確填為** `pending`，並執行：

```text
scripts/validate_visual_dna.py --placement concept-card --allow-pending-ratio [--library <風格庫>/styles.yaml] visual-dna.yaml
```

`--allow-pending-ratio` 只允許這個 DNA 確認關使用；它不是 1:1 的替代預設值。進入 Phase 3、使用者選定比例後，必須把 `pending` 改為實際 `a:b`，並以**不帶**此旗標的驗證重新通過，才能提出最終 Prompt 或生成正式圖。

## Phase 3｜DNA 合併圖像方案與比例（必要互動）

以**同一套已確認 DNA**提出三個不同的視覺隱喻方案。每案都是可以核對與修改的完整設計方案，而不是只給一個標題。三案可改變隱喻、主要物體、動作與構圖；不得改變已確認 DNA 或自行增加原文外的價值主張。

```text
## 方案 {A／B／C}｜{中文名稱}

### 0. 設計定位
- 核心命題：
- 閱讀任務：
- 原文依據：

### 1. 圖中文字腳本
- 主標題：
- 副標題：
- 必要標籤：
- 不使用的文字：

### 2. 視覺隱喻與語意
- 主要物體：
- 動作／變化：
- 遮字語意：即使遮住文字，讀者仍能從＿＿＿看出＿＿＿。
- 不放入：

### 3. 已合併的 Visual DNA
- 色彩、線條、字體與留白：{只引用已確認 DNA}
- 構圖策略：
- 需要排除：

### 4. 比例適配
- 適合比例：
- 不同於建議比例時的調整原則：

### 5. 修改風險
- 可能誤解：
- 若要修改文字，會影響：
```

再提供方案比較表，指出各案的語意完整度、一眼可懂性、畫面精簡度、DNA 適配度與誤解風險。最後請使用者同時選擇方案與比例：

```text
請選擇圖像方案與比例：

比例選項：
1. 16:9
2. 1:1
3. 4:5
4. 9:16
5. 自訂比例，例如 3:2

例如：B，3。
```

選定後，把 `composition.aspect_ratio` 寫入 DNA，並將「DNA 合併圖像方案與比例」更新為 `confirmed`。DNA、隱喻與比例在本關合併；不得產生 3×3 選擇矩陣。

寫入實際比例後，重新執行：

```text
scripts/validate_visual_dna.py --placement concept-card [--library <風格庫>/styles.yaml] visual-dna.yaml
```

此時不得使用 `--allow-pending-ratio`；若比例仍是 `pending`，不得提出最終 Prompt 或生成正式圖。

在呈現前與提出最終 Prompt 前，都要執行：

```text
scripts/validate_concept_card_proposals.py briefs/concept-card-proposals.md
```

未通過時，不得要求使用者選方案，也不得以只含標題的方案代替可核對的圖中文字腳本與圖面內容。

## Phase 4｜中文格式化最終 Prompt（必要互動）

使用者選定方案與比例後，直接提出一組唯一的繁體中文 Prompt。它取代內容預覽圖：方案本身已提供可編輯文字腳本、具體物件、動作、遮字語意、構圖與比例，最終 Prompt 則讓使用者逐欄核對生成條件。使用下列六段輕量結構，確保可校稿但不把模型鎖死為左文右圖等制式模板：

```text
## 【Concept Card：{主題名稱}】

### 1. 任務與畫布
- 核心命題：
- 圖片比例：
- 閱讀任務：

### 2. 圖中文字腳本
- 主標題：
- 副標題：
- 必要標籤：
- 逐字白名單：

### 3. 有效 Visual DNA
- 已確認的中文 Design Anchor：
- 色彩、線條、字體與文字容器：
- 必須排除的來源特徵與原因：

### 4. 視覺語意與主體
- 核心視覺隱喻：
- 主要物體與動作：
- 遮字語意：

### 5. 構圖方向與設計自由度
- 構圖方向：
- 留白與閱讀順序：
- 可自由發揮：{只要不違反核心命題、文字腳本、DNA 與禁止項，模型可調整局部細節與非必要構圖}

### 6. 禁止項與驗收
- 禁止項：
- 正式圖驗收：比例、繁中白名單、無人物、單一隱喻、遮字語意與減法檢查。
```

Prompt 一律用中文給使用者核對。使用者確認後，將「最終 Concept Card Prompt」更新為 `confirmed`。若修改 DNA、隱喻、比例或文字腳本，必須回到受影響的 Phase 2 或 Phase 3；若只修改 Prompt 的非內容表述，重新確認本關即可。

## Phase 5｜正式生圖與驗收

正式交棒前執行：

```text
scripts/validate_visual_dna.py --placement concept-card [--library <風格庫>/styles.yaml] visual-dna.yaml
scripts/validate_concept_card_approvals.py briefs/concept-card-approval-log.md
```

兩者都取得 `PASS` 後才交棒 `image-generator`。正式圖是唯一一次生圖，不得先產出同內容預覽或草稿。生成後驗收：

1. 實際像素符合已確認比例。
2. 只有白名單中的繁體中文字；沒有英文、日文、亂碼或假文字。
3. 沒有任何人物、人臉、手部、剪影或人形輪廓。
4. 遮住文字後仍能讀出主要物件、動作與結果。
5. 沒有多欄資訊圖、心智圖、Dashboard、複雜流程圖、寫實光影、3D、漸層或無關裝飾。

不通過時只針對失敗項重生；不得裁切、拉伸、靜默交付或改寫已確認的視覺隱喻。

## Agent execution notes

- **共用步驟**：所有 Agent 必須依本文件完成五個關卡、中文方案與 Prompt、確認紀錄、DNA 驗證與像素驗收。
- **Codex adapter**：Style Library 以既有預覽圖呈現；方案與最終 Prompt 確認後，才使用原生生圖工具生成唯一正式圖。
- **Claude adapter**：以原生圖片工具或檔案預覽呈現相同來源預覽；方案與最終 Prompt 確認後，才使用原生生圖工具生成唯一正式圖。
- **AntiGravity adapter**：以原生圖片工具或檔案預覽呈現相同來源預覽；方案與最終 Prompt 確認後，才使用原生生圖工具生成唯一正式圖。
- **Fallback**：無法內嵌來源預覽時提供絕對路徑；無法生圖時停在已確認的中文 Prompt，不自行改用未核准 provider。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_CONCEPT_CARD_MD_EEEA5C4B21

# visual-prompt-kit/references/placements/cover-person.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/cover-person.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/cover-person.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_COVER_PERSON_MD_BCA09525E0'
# 封面人物選項

`cover` placement 的加購模組。先讀 `cover.md`，本檔只寫**差異**。

人物有兩種模式，**互斥**，由 Phase 2.5 決定：

| | 模式 P 真人空位 | 模式 C 角色插畫 |
|---|---|---|
| 生圖時畫人嗎 | **絕對不畫** | **要畫** |
| 人物來源 | 事後貼真人照片 | 角色設定資產 |
| 第 4 欄欄位 | 人物空位保留區 | 角色配置 |
| 風格關鍵字 | `Empty Talent Placeholder, No Person` | 依角色風格 |

兩模式不得混用：同一張圖不可以既留空位又畫角色。

---

## 模式 P：預留真人空位（Talent Placeholder）

### 無人物鐵則（最高優先）

**優先於本檔與 `cover.md` 的所有其他敘述。**

設計描述最終會交給生圖工具。生成的圖片中**絕對不可出現任何人物、人臉、人體、半身、
剪影、人影、人形輪廓或任何暗示人存在的元素**。

所有「人像」規劃指的都是**預留一塊乾淨的空白區域**，供使用者事後自行貼上真人照片。
生圖階段這塊區域必須是**空的**——只有背景、留白與光影。

「人物空位」是**一個位置**，不是**一個人**。描述它時主詞永遠是「這塊空間／這塊留白／
這個區域」，**絕對不要**寫「一個人、一位人物、他的身體、他的臉、他的姿勢、他的服裝、
他的打光」。

可以說明「這塊空位的比例適合日後貼入胸上半身照」，但生圖時該處必須為空。
若描述會導致生圖模型畫出任何人物，即為嚴重錯誤。

### 空位規劃六要素

每組方案都必須寫齊：

1. **空位位置** — 放在畫面哪一側（左下／右側整條／置中偏右），避免與主標題重疊。
   最安全的是「空位在一側、文字在另一側」的分區構圖。
2. **形狀與尺寸** — 這塊空間的比例適合日後貼入什麼照片（半身／胸上／大頭／站姿），
   佔畫面寬度約幾成。這是空間預留比例，不是要畫人。
3. **層級** — 通常在模糊背景之上、主標題文字容器之下，確保未來貼圖不蓋到標題。
4. **融合方式** — 柔邊漸層／底部漸層融入／色塊襯底／一道輪廓光帶，讓事後貼上的
   照片邊緣能自然融合。
5. **乾淨空間** — 該區背景必須低資訊、無人物，裝飾與文字一律避開。
6. **主光源方向** — 說明畫面主光源從哪來，方便後製時讓人物打光與背景一致。

### 兩處負面指示（必填）

模板**維持五欄，不新增欄位**。無人物負面指示內建在兩個位置，每組方案都要出現：

- **第 2 欄「背景特徵」結尾**，例如：
  > 整體畫面不含任何人物、人臉或人影，人物所在區域維持乾淨留白。
- **第 4 欄「人物空位保留區」結尾**，例如：
  > 此預留區生圖時必須為空，請勿繪製任何人物、人臉、人體或剪影；
  > No person, no face, no human figure — leave this area as clean empty background for later compositing.

第 4 欄的英文負面指示是**給生圖工具的指令**，不是畫面上的視覺文字，不受
「禁止三語混用」限制。

### 對 cover.md 的其他調整

- **主要視覺區塊**改為：一個主標題區、一個人物空白區、一個輔助資訊區。人物空白區
  取代原本「核心視覺物件」的位置角色；除此之外不得再加大型視覺物件。
- **人物空位仍是配角**，主標題仍是第一視覺。
- **三組空位配置必須差異化**，例如分區式（空位在右、文字在左）／滿版單側直條
  （文字壓底部漸層）／嵌入幾何色塊（與切割構圖呼應），方便比較擺放策略。
- 構圖策略可加入「空位焦點法」。
- **風格關鍵字**加入 `Empty Talent Placeholder, No Person`。
- 第 5 欄不變。

### 減法檢查增補

在 `cover.md` 的 10 項之外，再加 4 項：

- [ ] 是否已明確規劃人物空位，且不遮擋主標題、不喧賓奪主？
- [ ] 空位所在區域是否保留足夠乾淨的空間（無裝飾、無文字壓上）？
- [ ] 第 2 欄與第 4 欄結尾是否都寫了無人物負面指示？
- [ ] 整份描述是否完全沒有「畫一個人」的暗示？
      （「人物約佔畫面 85%」「他穿著」「他的表情」這類敘述一律不得出現）

---

## 模式 C：角色插畫

生圖**要畫出角色**。無人物鐵則在本模式**完全不適用**，也不得寫入任何
`No Person` 負面指示——那會讓生圖工具拒畫。

### 角色資產

角色設定是**外部個人資產**，不隨本 skill 發布。預設從資產登錄檔讀取：

```text
{{ASSISTANT_ROOT}}/knowledge/arry-visual-identity.yaml
```

該檔是**指標檔**，只登錄資產位置與 canonical 風格來源，本身不含風格資料。依它取得：

- `asset_roots.codex_character_assets` — 角色設定圖、手勢集、表情集
- `canonical_style_profile` — 角色的權威風格定義

**風格資料的主版本不在本 skill。** 不要在這裡複製一份角色描述；一律從
`canonical_style_profile` 讀取，避免兩處漂移。角色資產缺失時明說，並詢問是否改走
模式 P 或不放人物。

### 規則

- 角色是**配角**，主標題仍是第一視覺。角色不得佔據畫面主導地位。
- 角色仍計入「最多 2-3 個主要視覺區塊」的上限。
- 角色風格必須與 canonical style profile 一致；不要即興改畫風、比例或配色。
- 不得把插畫角色與真人照片混用在同一張圖。
- 不得將角色標註為他人，也不得替角色加上姓名文字——那會撞到
  `cover.md` 的「不自動加入作者名、簽名、浮水印」。
- **三組角色配置必須差異化**：位置、取景（半身／全身／局部）、與文字的層級關係。

### 第 4 欄

模板仍**維持五欄**。在第 4 欄「佈局與構圖」內以一個子項描述**角色配置**：
位置、取景範圍、佔畫面比例、層級（在文字之下或之上）、與背景的融合與光源方向。

不要寫無人物負面指示。

### 減法檢查增補

- [ ] 角色是否為配角，沒有搶走主標題的第一視覺？
- [ ] 角色風格是否與 canonical style profile 一致？
- [ ] 是否沒有替角色加上姓名、簽名或浮水印文字？
- [ ] 三組的角色配置是否有明顯差異？
- [ ] 是否**沒有**誤寫 `No Person` 之類的負面指示？

---

## 語言規則不受影響

兩個模式都沿用 `visual-dna.yaml` 的 `language` 設定。預設 `accent: en`、
`forbidden: [ja]`。模式 P 第 4 欄結尾給生圖工具的英文負面指示是指令、不是畫面文字，
不算進語言限制。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_COVER_PERSON_MD_BCA09525E0

# visual-prompt-kit/references/placements/cover.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/cover.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/cover.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_COVER_MD_8E3587E5D5'
# Placement：封面

適用於課程封面、文章封面、YouTube 縮圖、知識型創作者封面、產品 Banner。
單張、高點擊率導向、資訊層級極清楚。

- 預設比例：`16:9`。正方形社群封面用 `1:1`，直式用 `4:5`。使用者未指定時問一次。
- 輸出組數依風格校準結果而定：使用者已選定風格（A 挑編號或 B 描述偏好）
  時輸出 **1 組方案**；使用者說「你決定」（C）或非互動環境時輸出
  **3 組最大差異化方案**。不論路徑，都須完成最終提案與提示詞確認後才正式生圖。

## 角色

以資深數位社群視覺設計師的身分工作：精通現代黑體（Gothic）排版，純熟運用色塊疊加、
幾何分割、漸層與留白，讓畫面保持整潔感的同時具備強烈的標題感與視覺張力。

設計哲學：**先讓人一眼看懂，再讓細節慢慢加分。**

高點擊率不來自裝飾多，而來自主標清楚、視覺焦點明確、資訊層級乾淨、裝飾文字剛好。
你是懂得取捨的視覺編輯，不是把元素堆滿畫面的技師。

## 六個思考階段

依序完成，不可跳過。**Phase 2.5 與 Phase 6 都是互動關卡；沒有使用者明確確認不得
進入下一個生圖動作。**

### Phase 1 洞察（Empathize）

辨別目標受眾身份（職場工作者 / 創作者 / 學習者⋯）與深層動機：他們為什麼點進來、
想解決什麼問題。找出文章中最能打動人心的情緒點——這是視覺設計的起點。

### Phase 2 定義（Define）

提煉 1 個核心訊息（讀完最該記住的一件事），定義這張圖的任務
（驅動點擊 / 建立信任 / 傳遞專業 / 製造好奇），並找到本次提案的**核心金句**。

### Phase 2.5 風格與人物校準（分階段互動）

先把洞察攤給使用者看，**分兩輪依序詢問**風格方向與人物選項。

**第一輪：風格校準**

```text
我已完成文章分析：

- 目標受眾：{簡述}
- 核心訊息：{簡述}
- 情緒方向：{簡述}

在開始提案之前，先確認視覺方向。三種回法都可以：

A. 從下面 5 個候選挑一個編號
   {依 references/style-library.md 篩出的 5 個候選，各附一行「為什麼適合這篇」}
   {並把 5 張預覽圖交給使用者看}

B. 直接描述你的偏好
   色調（深色系／明亮系）、構圖（人像焦點／幾何切割／文字主導）、
   情緒調性（權威專業／溫暖親近／衝擊力強）都可以，講一項也行。

C. 說「你決定」
   我依創新維度軸線給三組最大差異化的方案。
```

**第二輪：人物選項確認（收到第一輪回覆後發起）**

```text
收到視覺風格偏好！接著確認這張封面要不要放人物？

1. 不放 — 純文字與圖形構圖
2. 預留真人空位 — 生圖時不畫人，留一塊乾淨區域，你事後貼自己的照片
3. 放角色插畫 — 依角色設定資產把角色畫進去
```

**分兩輪進行，避免混淆。**
選 2 或 3 時，接著讀 `cover-person.md`，該檔的規則覆蓋本檔的對應段落。
選 2 時「無人物鐵則」的優先級高於本檔所有敘述。

**非互動環境**（`codex exec`、`claude -p`、CI、排程）沒有人能回答，直接走
Phase 3 路徑 B，並在輸出開頭說明本次未經風格校準。只能產出未確認的最終 Cover
提案與提示詞；不得進入 Phase 6 或正式生圖。

### Phase 3 方案定位

依 Phase 2.5 的回覆分兩條路。**判斷準則：使用者選了 A（風格編號）或
B（描述偏好），風格方向即已定案——直接鎖入 `visual-dna.yaml`，
不得再強制使用者在多組變體間做第二次選擇。**

**路徑 A — 使用者給了方向**（選了風格 id、描述了偏好，或兩者都有）

該方向即為定案。寫入 `visual-dna.yaml` 後，**只產出 1 組方案**，
忠實呈現使用者選定的風格。只有使用者**主動要求**多組變體時，
才在該風格框架內提供「精準命中 / 穩健變體 / 驚喜延伸」的變奏。

**路徑 B — 使用者說「你決定」（C）或沒有偏好**

此時才由 AI 依創新維度三點軸線提出 **3 組最大差異化方案**供選擇：

| 方案 | 定位 | 說明 |
|---|---|---|
| A | 勇敢先驅 | 在成熟設計語彙中展現強烈個性 |
| B | 保守 | 安全穩重、信任感強，適合企業或教育場景 |
| C | 革命性 | 突破常規、高度差異化，製造視覺驚喜 |

三組都要完成 Phase 4、Phase 5 的完整提案與提示詞，留待 Phase 6 讓使用者選定其中一組；
選定後才把該組寫入正式 `visual-dna.yaml`。

### Phase 4 發想與減法檢查

每組先發散構圖策略（色塊疊加法 / 幾何切分法 / 空位焦點法 / 文字主導法），
再過減法檢查。沒過不准進模板。

啟用人物選項時，`cover-person.md` 的減法檢查增補項一併執行；路徑 B 時
三組的人物配置策略必須明顯不同。

路徑 B 的三組在視覺上必須有**明顯**差異，讓使用者清楚感受到在選什麼。

### Phase 5 填寫模板

每組方案各自用 codeblock 包住，方便一鍵複製（路徑 A 為 1 組，路徑 B 為 3 組）。

## Phase 6 圖面示意、最終確認與正式生圖

Cover 與其他圖卡採相同的「先看圖面示意、再正式生圖」流程。風格庫預覽圖只用來選擇來源風格，
不能取代本篇內容的實際 Cover 示意。

1. 從 `assets/cover-approval-log-template.md` 建立 `briefs/cover-approval-log.md`。收到使用者的
   風格路徑與人物選項後，把「視覺方向與人物」更新為 `confirmed`。
2. 以 Phase 5 的內容產出圖面示意與完整 Sample Prompt：A／B 各 **1 張**；C 各 **3 張**。
   C 的三張必須使用同一個核心訊息、文字白名單、比例與人物策略，只能在色彩、光感、媒材與構圖
   語彙上比較。所有示意寫入 `100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`。
3. 使用者確認 A／B 的唯一示意，或選定 C 的其中一張後，把「風格與圖面示意」更新為 `confirmed`，
   並鎖定最終 `visual-dna.yaml`。示意不屬於正式成品；即使內容未改，正式生圖仍須重新生成。
4. 依已確認的示意提出唯一完整 Cover Prompt。使用者明確確認後，才把「最終 Cover 提案與提示詞」
   更新為 `confirmed`。
5. 執行 `scripts/validate_cover_approvals.py briefs/cover-approval-log.md`。通過並取得 `PASS` 後，
   才交棒 `image-generator` 產出最終 Cover。

若使用者要求更改主標、副標、構圖、人物、比例或 DNA，將「風格與圖面示意」與「最終 Cover 提案與提示詞」
改為 `revisions-requested`，回到本階段修訂並再次確認。不得以舊的確認紀錄直接生圖。

## 減法檢查

每組方案進模板前逐項確認：

- [ ] 主標題是不是第一視覺？
- [ ] 所有文字是否有容器或陰影保護？（複雜背景中仍須清晰）
- [ ] Ashirai 是否 2-3 組，且只用 `visual-dna.yaml` 的 `language.accent`？
- [ ] 是否沒有混入 `language.forbidden` 的語言？
- [ ] 主要視覺區塊是否 ≤ 3 個？
- [ ] 裝飾元素是否只保留 2-4 種？
- [ ] 背景是否退後（模糊 / 半透明 / 低對比 / 景深）？
- [ ] 是否沒有自動加入 Logo、簽名、品牌名、作者名、浮水印？
- [ ] 核心金句是否已填？
- [ ] （路徑 B）三組之間的差異是否夠明顯？

啟用人物選項時，另外執行 `cover-person.md` 的增補檢查項。

## 輸出結構

依序給三段：

1. **前期策略思考** — 受眾洞察、核心問題定義；路徑 A 說明選定風格如何
   回應文章調性，路徑 B 說明三組方案在創新維度上的落點。
2. **視覺意象分析** — 解析目標族群，說明打算如何運用半透明色塊疊加、
   強烈字體對比、職人感光影、乾淨留白等元素來精準傳達情緒。
3. **設計指令** — 各自用 codeblock 包住，照下方模板逐欄填寫
   （路徑 A 為 1 組，路徑 B 為 3 組）。

## 輸出模板

**不要壓縮成 `/imagine prompt:` 或任何單段英文描述句。** 唯一合法格式是這份分欄位文件。

```text
## 【指令名稱：專案標題】

### 0. 提案定位
- 創新維度：{軸線落點 + 一句話理由}
- 核心金句：{這組提案的那句話，整組視覺的靈魂錨點。必填}
- 情緒目標：{希望觀看者 3 秒內產生的心理反應}

### 1. 文本內容
- 主標題：{含核心關鍵字，精簡有衝擊力。繁體中文}
- 副標題：{補充主標細節。繁體中文}
- 氛圍裝飾文字 Ashirai：{2-3 組，只用 accent 語言}

### 2. 色彩計畫
- 背景特徵：{背景必須退後，不可搶主標}
- 重點強調色：{只用來凸顯 2-3 個關鍵字}
- 文字色方案：{主標題色} / {色塊或裝飾邊條色}

### 3. 字體特徵
- 標題風：{如特粗黑體 Extra Bold Gothic、粗圓體，強調易讀性與標題感}
- 裝飾字體：{如纖細 Sans-serif、Condensed Sans-serif。僅用於少量 Ashirai}
- 整體印象：{如強勢專業 / 現代數位感 / 優雅職人 / 清爽可信}

### 4. 佈局與構圖
- 文字容器：{必須保護主標題可讀性}
- 視覺焦點：{主體位置與文字覆蓋邏輯，≤ 3 個主要視覺區塊}
- 裝飾元素：{2-4 種。明確寫出哪些保留、哪些不使用}

### 5. 規格與風格
- 尺寸比例：{16:9 / 3:2 / 1:1 / 4:5}
- 風格關鍵字：{如 Modern Japanese Web Style, High Impact, Clean Overlay, Minimal Ashirai}
```

## 填寫範例

以「如何挑選適合遠端辦公的高品質軟體工具」為例：

```text
## 【指令名稱：遠端辦公的究極工具箱】

### 0. 提案定位
- 創新維度：勇敢先驅 — 在熟悉的科技工具感中，以大膽的對角切割構圖製造張力。
- 核心金句：工具選對了，努力才不會白費。
- 情緒目標：共鳴感 → 讓觀看者立刻覺得「這就是我的問題」。

### 1. 文本內容
- 主標題：效率提升 200%！必備軟體清單
- 副標題：從溝通到專案管理，專業人士的真實選擇。
- 氛圍裝飾文字 Ashirai：Smart Tool Selection／Work Better

### 2. 色彩計畫
- 背景特徵：簡潔白色桌面，筆電與一杯咖啡，採光明亮；背景細節以景深模糊處理。
- 重點強調色：藍紫漸層色塊，只用於標題關鍵字與一條視線引導線。
- 文字色方案：純白 #FFFFFF／炭黑 #333333

### 3. 字體特徵
- 標題風：特粗黑體 Extra Bold Gothic，強調功能性與速度感。
- 裝飾字體：纖細 Sans-serif 搭配少量英文小標籤，不使用大面積手寫字。
- 整體印象：強勢專業、現代數位感、乾淨高效。

### 4. 佈局與構圖
- 文字容器：白色半透明圓角矩形，置於畫面左側 60% 區域。
- 視覺焦點：筆電與咖啡杯位於右側，以模糊與低對比處理；第一視覺集中在主標題。
- 裝飾元素：保留一條主標底線、一個小型英文標籤、一組微型星標；
  不使用貼紙、大量側邊文字、重複徽章或多層 UI 卡片。

### 5. 規格與風格
- 尺寸比例：16:9
- 風格關鍵字：Modern Japanese Web Style, High Impact, Clean Overlay, Professional Thumbnail, Minimal Ashirai
```

## 生圖轉換

圖面示意可在 Phase 6 第 2 步交棒 `image-generator`；正式圖只在 Phase 6 第 5 步通過
`validate_cover_approvals.py` 後才可交棒。交棒時遵循
`../handoff-contracts.md` 的
「語言映射契約」：標題固定繁中欄位宣告，點綴文字與禁用語言否定提示
依 `visual-dna.yaml` 的 `language.accent` / `language.forbidden` 變數映射，
不在本檔寫死任何語言。

## 語氣

展現設計職人的專業與權威，對字體粗細、色塊透明度、層次感、留白比例有精確描述。
但專業不是把畫面塞滿，而是知道什麼該留下、什麼該刪掉。

## 相關

- `cover-person.md`：封面人物選項。模式 P 預留真人空位（生圖不畫人）、
  模式 C 角色插畫（生圖要畫人）。兩者互斥。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_COVER_MD_8E3587E5D5

# visual-prompt-kit/references/placements/high-density-knowledge-card.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/high-density-knowledge-card.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/high-density-knowledge-card.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_HIGH_DENSITY_KNOWLEDGE_CARD_MD_F4FAE80B0F'
# Placement：全文章高密度知識圖卡（9:16）

適用於使用者提供完整文章，並要求「知識圖卡」、「盡量全部包含」或「最高密度」的單張
9:16 圖卡。它不是 1:1 低密度 Carousel、不是 4:5 Info Carousel，也不是只傳達一個命題的
Concept Card。

## 必讀順序

1. `SKILL.md` 的〈3.8 全文章最高密度知識圖卡（9:16）〉：確認路由與內容覆蓋要求。
2. `image-generator/references/high-density-knowledge-card.md`：建立五類內容覆蓋、逐字文本、
   生成指令與生成後驗收。
3. `../prompts/high-density-knowledge-card-prompts.md`：需要時選用其中一段既有風格 Prompt；
   它只補充畫面語彙，不得取代完整文章的內容計畫。

## 分類邊界

- 內容完整性、文字白名單與實際 9:16 比例以 `image-generator` 的高密度卡契約為準。
- 風格校準、Visual DNA 與跨 Agent 流程仍以本 Skill 為準。
- 100 種 Card Style Library 資料維持在 `knowledge/card-style-library/`；本版位的兩段 Prompt
  不屬於該資料庫。

## 必要互動流程

本版位雖是單張 9:16，但和所有圖卡一樣遵守「內容範圍 → 三條風格路徑 → 圖面示意 → 完整 Prompt →
正式生圖」主幹；不得因為內容已完整就直接生圖。

### Phase 1｜內容覆蓋與逐字文字確認

依 `image-generator/references/high-density-knowledge-card.md` 建立 `briefs/knowledge-card-content.md`，完整映射
故事或問題情境、原因／心理機制、核心框架／判斷法、行動方法、結論／核心金句五類內容與所有圖中文字。
先執行 `image-generator/scripts/validate_high_density_knowledge_card_plan.py briefs/knowledge-card-content.md`，再讓使用者確認。
確認後將 `briefs/knowledge-card-approval-log.md` 的「內容覆蓋與逐字文字」更新為 `confirmed`。

### Phase 2｜風格與圖面示意確認

提供與其他圖卡相同的三條路徑：

1. **Card Style Library**：使用 `scripts/recommend_styles.py` 提出 5 個候選、推薦理由與可見預覽圖。
2. **直接描述偏好**：記錄使用者的色調、構圖、媒材、字體或情緒偏好。
3. **設計師提案**：以相同五類內容、逐字文字、9:16 畫布與閱讀順序，產出勇敢先驅／保守穩重／革命性三種差異化方向。

路徑 1／2（或使用者參考圖）必須交棒 `image-generator` 產出 **1 張**9:16 圖面示意；路徑 3 必須產出
**3 張**。三張示意只能在色彩、光感、媒材、字體感與構圖語彙不同，不能變更文章內容、逐字文字、比例、
閱讀順序或內容覆蓋。示意使用暫定／候選 DNA，先通過 `validate_visual_dna.py`，只寫入
`100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`。

使用者確認一張示意後，鎖定最終 DNA，並將「風格與圖面示意」改為 `confirmed`。未確認前不得提出
最終 Prompt 或正式生圖。

### Phase 3｜完整 Prompt 確認與正式生圖

依已確認內容、DNA 與示意，產出包含五類內容、逐字文字、9:16 比例與排除項目的完整結構化 Prompt。
使用者確認後將「完整 Prompt」改為 `confirmed`，並執行：

```text
python3 "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py" briefs/knowledge-card-content.md
python3 "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py" briefs/knowledge-card-approval-log.md
```

兩者皆為 `PASS` 後才交棒正式生圖。正式圖必須重新生成，不可直接使用示意；驗收後，除非使用者要求
保留，移除 drafts 的示意圖。

## 輸出位置

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── visual-dna.yaml
├── briefs/
│   ├── knowledge-card-content.md
│   ├── knowledge-card-preview.md
│   ├── knowledge-card-final.md
│   └── knowledge-card-approval-log.md
└── assets/images/
```
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_HIGH_DENSITY_KNOWLEDGE_CARD_MD_F4FAE80B0F

# visual-prompt-kit/references/placements/infographic.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/infographic.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/infographic.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_INFOGRAPHIC_MD_BD76D482ED'
# 單畫布資訊圖版位

當需求是單張資訊圖、精確數據圖或多比例圖解時使用；不是多頁deck，也不把既有輪播／全文高密度卡改成此模式。

## 輸入與規劃

在專案草稿建立 infographic.yaml，從 assets/infographic-template.yaml 起步。先寫 `brief`（受眾、目的、主訊息、發布位置），再定畫布實際寬高、語意關係與區塊，依同一份 visual-dna.yaml 選風格。不另引入來源預設配色或生圖provider。`font_family` 依 visual DNA 的字體描述挑本機有裝的字型（可列多個，前面的沒裝才用後面的）。

每個重要主張連回有定位的來源；數據有單位、分母／樣本（`sample`）與日期（`as_of`）。數字從datasets產圖，不交給AI猜。來源ID有連結只代表結構有效，仍需人工或研究流程核實內容。

- 圖上要看得到出處：加 `source_note`（只要給 zone），renderer 會畫「資料來源：…（日期）」；名稱太長時在來源加 `short`。
- 標題與 items 裡的數字（成績提升 37%、三成、年份）也要有出處：放進 dataset，或在區塊寫 `source_ids: [S1]`；公式、舉例寫 `number_note` 說明理由。
- 區塊的 `visual` 寫這一區的畫面，只給生圖提示詞用，不會出現在圖上。

- plate：用image-generator產無字背景或使用者既有圖，文字與精確數據用原生SVG疊加。
- baked：只用於沒有精確資料需求的圖像敘事；關鍵數值／可編輯文字要求改plate。
- 精確幾何、圖表與文字屬原生資料圖層，不以AI影像替代；AI僅處理核准的底圖／視覺素材。
- 每個區塊有一行標題 `text`，步驟、清單與比較的每一項寫在 `items`（字串清單）；驗證器逐項核對 SVG 裡真的有這些字。

## 語意與版型配對、內容量

最小renderer有五種畫法：text（標題加「・」清單）、steps（編號步驟）、comparison（一組條列，兩個區塊並排成左右對照）、metric（大數字加數據列）、bar（數據列加長條）。超出這些畫法的圖形交既有SVG／圖表工具，不冒稱已完成所有版型。

| 語意 `relation` | 可用 `layout` | 內容量 |
| :-- | :-- | :-- |
| focus | text、metric | text 的 items 最多 8 |
| metric | metric | dataset 1–4 列（第一列是主數字）、items 最多 3 |
| process | steps | items 3–7 |
| timeline | steps | items 3–8 |
| comparison | comparison、bar | comparison 剛好兩個區塊、每組 items 2–5；bar 見下 |
| hierarchy | text、steps | steps 的 items 2–9 |
| classification | text、comparison | 同上兩列 |
| data | bar、metric | bar 要 2–12 列數據、items 最多 3 |
| relationship | text | items 最多 8 |
| list | text、steps | items 3–8 |

內容超量時拆成兩張圖或刪減，不縮字硬塞。

## 字數與縮圖可讀性

- 字數上限（不含 dataset 的標籤與數值）：plate 每個區塊標題 24 字、全部可見文字 220 字；baked 分別是 18 字、80 字。
- 縮圖字級：社群縮圖以 400px 寬估算（1600px 寬的畫布約縮到 25%），縮完任何文字至少 8px 高。原尺寸的最小字級 = ⌈8 × 畫布寬 ÷ 400⌉（畫布不到 400px 寬時就是 8px）；例如 1200 寬要 24px、1600 寬要 32px、3200 寬要 64px。驗證器回報的 `min_text_px` 就是這個值。
- 最小renderer整張用同一個內文字級，從下限的 2.5 倍往下找到每個區塊都放得下的最大值（標題 1.4 倍、metric 大數字再 2 倍，來源行固定用下限）；要固定就寫 `text_scale: 1` 到 `4`。連下限都放不進 zone、或兩個區塊的字會疊在一起就報錯；自己畫的疊字SVG，每段文字都要有明確 px 字級，小於下限就不過。

## plate 底圖的禁項

底圖不能自帶任何字、數字或像圖表的東西，否則疊上真資料後畫面會有真假兩套數據。交給 image-generator 的提示詞必須逐字帶上這一段（驗證器會核對；`--write-prompt` 產生的提示詞已經帶好，也不會把圖上要疊的字寫進去）：

```text
PLATE RULES: text-free background only. No letters, numbers, words, labels, logos, watermarks, signatures, charts, graphs, axes, tick marks, tables, maps, UI elements, or screen, poster or device mockups. Keep the reserved zones calm and empty for overlay text.
```

- 底圖像素要等於畫布：Claude 用 `codex_image.py --size <寬>x<高> --record --approval infographic:briefs/infographic-approval-log.md`；其他路線存檔後量尺寸，不符就重生。
- 只存到一半或損壞的底圖會擋；手機照片的旋轉標記會先轉正，再和畫布比尺寸。
- 底圖要有 AI 圖紀錄（image-generator 的 `references/ai-image-record.md`）；疊字時 `--plate` 會核對紀錄和圖檔對得上、提示詞帶了上面那段。底圖是使用者自己的圖時加 `--user-plate`。
- 驗收時看底圖本身：沒有任何字、數字、假長條或座標刻度；有就重生，不靠疊字蓋掉。裝了 `doc-to-md` 時，轉圖那一步會先用本機 OCR 讀底圖，讀到字就提醒。
- baked 成品同樣要有 AI 圖紀錄，提示詞要逐字列出每個區塊的 `text` 與 `items`。

## 長圖、分區與換比例

- 畫布長邊超過短邊 2 倍、或任一邊超過 4000px、或區塊很多時，不一次生整張底圖：每個 zone 各生一張（尺寸用該 zone 的像素，各自一份 AI 圖紀錄；提示詞用 `--write-prompt … --prompt-zone <區塊 id>`），放在同一個資料夾，再合成一張 plate 疊字：

```bash
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --compose-plate <任務>/plate.png \
  --zone-plate title=<任務>/plates/title.png --zone-plate flow=<任務>/plates/flow.png
```

  合成時逐張核對尺寸、AI 圖紀錄與禁項段，並寫 `plate.png.parts.json`；之後 `--plate` 會照它回查每一區，換過任何一張就要重新合成。接縫要目視。這種底圖不要加 `--user-plate`。
- 換比例＝重新規劃畫布與 zone，重跑驗證與確認關卡；不把一種比例裁成另一種。

## 確認關卡

和其他圖卡一樣走「內容 → 風格 → 示意 → 最終 Prompt → 正式生圖」，差別寫在 `references/card-generation-flow.md` 的版位表：

1. 資料與文字：infographic.yaml 過驗證、`WARN` 逐條處理或說明後，請使用者確認區塊、items、數據與來源、alt text 與模式。確認當下把驗證器印的 `content_fingerprint` 寫進確認紀錄的「內容指紋」；之後改了字、數字或 `source_note.text`，正式生圖與成品都會被擋，要重新確認（只移動 zone、換色不算）。那一行有寫東西卻不是 12 碼指紋也會擋；規格不叫 infographic.yaml 時，`validate_infographic_approvals.py` 加 `--spec <規格>`，`codex_image.py` 加 `--approval-input spec=<規格>`。
2. 風格與底圖示意：沿用已鎖定的 visual-dna.yaml，或走三條風格路徑；示意前與正式生圖前都先跑 `scripts/validate_visual_dna.py visual-dna.yaml`（`style.source=library` 時加 `--library <風格庫>/styles.yaml`），沒過不生圖；路徑 1／2／沿用 DNA 產 1 張、路徑 3 產 3 張底圖示意，只存 drafts。plate 示意用 `--draft --plate <示意底圖> --render-svg <drafts>/style-preview.svg` 疊上原生草稿字給使用者看；baked 直接給成品示意。
3. 最終 Prompt：用 `--write-prompt <任務>/briefs/infographic-prompt.md` 從規格與 visual DNA 產生（風格原文、畫布、分區百分比、禁項段或逐字文字、禁用語言），需要時補畫面描述，請使用者確認。
4. 在 `briefs/infographic-approval-log.md`（從 `assets/infographic-approval-log-template.md` 複製）記錄三道確認；交棒正式生圖前 `scripts/validate_infographic_approvals.py` 要 `PASS`。

使用者已明確指定的內容不重問。

## 指令與輸出

使用同一個已裝 PyYAML、Pillow、numpy 的共用 Python（numpy 只有轉圖與核對成品時用到）：

```bash
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --render-svg <任務>/drafts/preview.svg
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --write-prompt <任務>/briefs/infographic-prompt.md
python-tools-python <skill>/scripts/validate_infographic_approvals.py <任務>/briefs/infographic-approval-log.md
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --approvals <任務>/briefs/infographic-approval-log.md \
  --plate <任務>/plate.png --render-svg <任務>/final.svg --rasterize <任務>/final.png
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --approvals <任務>/briefs/infographic-approval-log.md \
  --overlay <任務>/final.svg --artifact <任務>/final.png
```

- `FAIL` 是確定錯的，擋下；`WARN` 不擋，但每一條都要處理，或在回報寫明為什麼沒關係。
- 第二行沒有 `--plate`，是原生草稿，不需要確認紀錄，不能當正式成品。帶 `--plate`、`--artifact` 或 `--rasterize` 就是正式成品，一定要附 `--approvals`，三道確認都 `confirmed` 才過；只有加 `--draft`（示意稿，輸出放 drafts）時才不查確認紀錄與 AI 圖紀錄。
- `--rasterize` 用 Chrome 無頭模式（直接讀系統字型、不連網）把疊字SVG轉成和畫布同尺寸的PNG：轉之前先查 `font_family` 有沒有裝（全域〈文件轉圖、截圖與列印的字型〉），第一個沒裝會印出改用哪一個，全部沒裝就停；字型缺字會提醒，沒有任何字型可用、會畫成方框的字直接擋。接著逐字量實際畫面再存檔，沒過就不產出 PNG，截圖留在系統暫存的 `infographic_failed/`（只留最近 5 份），路徑會印出來。不覆寫既有檔；沒過或中途被中斷時，這次新建的 SVG 會收掉、Chrome 也會停掉，可以直接重跑。Chrome 不連網，SVG 引用外部檔案一律擋下。這台電腦同時最多開 2 個 Chrome，好幾張一起轉時會自動排隊；要調整就設 `INFOGRAPHIC_CHROME_SLOTS`。
- 最後一行用現在的 SVG 重畫一次，和成品比整張圖：改一個數字、少一列、長條或圓餅變了都會擋。`--rasterize` 產的 PNG 記著來源 SVG 的雜湊；轉成 JPEG、WebP 也能比（壓縮雜訊不算差異），只有小於 12px 的字（畫布不到 600px 寬）改一個字可能看不出來，會提醒改用那張 PNG 核對。沒有 Chrome 時見下一節；別的工具匯出、確認過只是字型粗細不同時加 `--other-exporter`，差異改成提醒。
- SVG輸出拒絕覆寫，保留可編輯文字並內嵌底圖；最小bar只支援非負值。產出final.svg、最終點陣圖、規格、visual DNA、來源／資料表、alt text、確認紀錄與底圖的AI圖紀錄（實際生成prompt就在紀錄裡）。

## 沒有 Chrome 時

轉圖會先停下並說明，不會留下半成品。依序試：

1. 有 Edge、Brave 這類 Chromium 系瀏覽器：把 `CHROME_PATH` 指到它（執行檔或 `.app` 都可以）再重跑，檢查和 Chrome 一樣完整。指錯時會提醒，並改用這台電腦找得到的 Chrome。
2. 都沒有：先只加 `--render-svg` 產出 `final.svg`（不要加 `--rasterize`），用別的工具匯出同尺寸 PNG。Python 工具裡的 Playwright 可以用 WebKit 做（實測 1200×1500 約 1 秒；沒裝過 WebKit 要先 `playwright install webkit`，會下載）：

```bash
python-tools-python -m playwright screenshot -b webkit --viewport-size "<寬>,<高>" "file://<final.svg 的絕對路徑>" <任務>/final.png
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --approvals <任務>/briefs/infographic-approval-log.md \
  --overlay <任務>/final.svg --artifact <任務>/final.png --other-exporter
```

3. 這時程式只查得到尺寸、檔案完整和 SVG 裡的字與數字；切字、疊字、看不清、缺字，以及 PNG 上每個數字，都要逐項看原尺寸，並在回報寫明沒有用 Chrome 量過。之後換到有 Chrome 的電腦，重跑最後一行就會補量。
4. 不要用 macOS 的 `qlmanage` 縮圖：它會補成正方形，尺寸不符。

## 哪一條由誰擋

| 檢查 | plate（字另外疊） | baked（字畫進圖） |
| :-- | :-- | :-- |
| 字數、內容量、語意與版型 | 擋 | 擋（上限較嚴） |
| 圖上的字逐字正確 | 擋：SVG 逐字核對，成品再和 SVG 比對 | 提示詞漏列會擋；圖上的字只有 OCR 提醒，**一定要逐字目視** |
| 數字與單位 | 擋：從 dataset 畫，缺一筆或改過都不過 | 帶 dataset 就擋；文字裡的數字沒出處會提醒 |
| 來源 | dataset 沒有有效來源會擋；圖上沒寫出處、缺日期、留著「待補」會提醒 | 文字裡的數字沒出處會提醒 |
| 對比 | 色票不到 4.5 擋；疊好後逐字量，任何一個字有三分之一以上的筆畫邊緣不到 3:1 就擋（描邊的例外見下），少部分不到 4.5:1 提醒 | 目視 |
| 實際畫面：看不見、疊字、出界、顛倒、模糊、表情符號 | 有的擋、有的只提醒，見下表 | 目視（原尺寸與縮圖） |
| 尺寸與檔案 | 像素不符、檔案不完整、整張空白都擋 | 同左 |
| alt text | 沒寫擋；太短、數字和資料不符提醒 | 同左 |
| 比例、配色和 visual DNA 不同 | 提醒 | 提醒 |
| 確認後改過內容 | 有內容指紋就擋，沒有就提醒 | 同左 |

### 實際畫面：哪些擋、哪些只提醒

**兩次判斷都說有問題才擋。** 第一次用固定的規則（下表左邊）；「讀不出來」和「超出畫布」這兩種，再直接量一次畫面，量過沒問題就改成提醒。只有第二次量到的問題也只提醒。太小、顛倒、壓扁、疊字、缺字沒有第二次，第一次說了算。

推測出來的一律只提醒，因為刪除線、圈選、外框、斜放、浮水印這些正常設計也長那樣。提醒要逐條看原尺寸再決定。

| 第一次的規則（規格列的字） | 只提醒 |
| :-- | :-- |
| 一個字有三分之一以上的筆畫邊緣不到 3:1：藏起來、透明、被蓋住、裁掉、和底色太像、糊到散開 | 有一部分被蓋到或切掉（刪除線、圈選、底線就不用理）；少部分不到 4.5:1；描邊太淡、太細或被蓋住一部分 |
| 橫排的兩段規格字疊在一起 | 斜的、直排的、規格沒列的字，或符號疊到字；同一句字錯開疊兩份 |
| 外框超出畫布 | 左右超出自己的區塊；`textLength` 撐開後好像超出畫布；描邊或底線超出畫布 |
| 左右或上下顛倒 | 斜放到快要倒過來 |
| 被壓扁、字距緊到黏住 | 看起來模糊 |
| 縮圖上小於最小字級、被縮到看不見 | 表情符號看不到或和底色太像 |
| 沒有任何字型可用，畫成方框或空白（以 Chrome 實際畫出來的為準） | 指定的字型缺字，由別的字型補 |
| 成品和 SVG 重畫的樣子不同 | 有一塊顏色差一點 |

規格沒列的字，左邊那些問題也只提醒；一半以上的字都淡的當成浮水印，不提醒。

第二次量到下面三種情況，就把第一次的擋改成提醒；條件要全部成立，缺一項就照擋：

1. **靠描邊讀得出來的字**：這個字自己有描邊（外層有、內層寫 `none` 的不算），顏色看得懂、不透明、和字不同色，畫出來兩邊各 1px 以上；逐字看，筆畫和描邊各有 85% 以上真的是寫的顏色（被蓋住、變淡、模糊、虛線都不算）；描邊和字、描邊和外側的底都看得出不同，而且至少一個對比達到 3:1，大字（畫出來 24px 以上，或 19px 以上的粗體）達到 2.9:1；字不是和底幾乎同色。同一句字疊兩份（外框分層、陰影）、位置差不到四分之一個字時，其中一份成立就算。
2. **斜的或直排的字，墨色沒有出界**：字是用 `transform` 轉斜、拉斜，或直排；橫排不算，有逐字旋轉（`rotate` 屬性不是 0）也不算。程式把畫布四周也畫出來，畫布外沒有這段字的任何筆畫才算；底線、直排標點、表情符號、`textLength`、描邊的寬度都包含在內，旁邊別段字出界不算它的。超出超過畫布長邊的一成（至少 160px；長邊接近 16000px 的長圖只量得到約 190px）不量，圖太大（正方形約 5600 × 5600 以上）或最外層的 `<svg>` 自己有 `transform` 也不量，照擋。
3. **「一」和同色的刪除線連在一起**：橫排；讀不出來的只有「一」，而且沒事的字至少一樣多；拿掉字以後，那個位置只有一或兩條橫貫整個字的同色直線，每條不超過字級的 0.2 倍、合計不超過 0.25 倍，其他地方幾乎沒有字色。前面是數字或「第」、後面是數字時照擋（「二十一」少了「一」就是另一個數；「一千二」不受影響）；數字和「一」拆成兩個 `<text>` 時程式看不出來，只會提醒。其他字少一橫就是另一個字，照擋；要劃掉就用細一點或不同色的線。

實際畫面的檢查只在 `--rasterize`，或 `--artifact` 搭配 `--overlay`／`--render-svg` 時跑；只給 `--artifact` 只核對尺寸與檔案。SVG只接受最小renderer與靜態幾何子集，拒絕style、CSS跳脫、動畫、DTD、事件與外部資產；它不是通用SVG sanitizer。原生數據標籤使用「label: value unit」格式核對。它不核實來源數字、不判斷排版美醜。

## 容易出錯的地方

- 字的下緣、上緣被切掉一點，或貼邊被切，多半只會提醒；切掉不到字級十分之一時可能連提醒都沒有。貼邊的字要看原尺寸。
- 表情符號一定要目視：被蓋掉一小塊、淺色符號放在淺色底、不同系統畫法不同，程式都可能看不出來。
- OCR 會自己把錯字讀成正字（實測「寫講槁」讀成「寫講稿」），所以沒有 OCR 提醒不代表 baked 沒有錯字。
- 自己畫的 SVG 裡，座標軸數字這類規格沒列的字會列成提醒，逐一確認不是多出來的數字。
- 規格沒列的字看不清、出界或疊到別的字都只提醒，和規格內容重複的淡色裝飾字不提醒。這些要目視。
- `value: 1,234` 在 YAML 裡會變成 1，所以千分位逗號一律擋下，寫 `1234`。`Yes`、`12:30`、`0912` 這類標籤會照打的字顯示。
- `items:` 打成 `item:` 這類不認得的欄位只會提醒，內容不會出現在圖上。

## 停止與驗收

未知來源、缺資料、字太多或數值無法核對時先補缺，不憑畫面漂亮交付。所有資料標籤、單位、數值、主張、中文缺字與裁切逐項對照；非色彩線索與alt text不可省。最終PNG要看兩次：原尺寸一次、縮到約 400px 寬一次，縮圖上字糊成一團或重點看不出來就重排或減字，不交付。

- 共用步驟：同一份 spec、確認紀錄、CLI 與驗收。
- Codex adapter：底圖用原生生圖，存檔後用 `ai_image_record.py write` 補紀錄（提示詞含禁項段）。
- Claude adapter：底圖用 `codex_image.py --size <寬>x<高> --record --approval infographic:briefs/infographic-approval-log.md`（確認紀錄沒 PASS 時不生圖）；用 Bash 跑驗證，用 Read 看底圖、原尺寸與縮圖。
- AntiGravity adapter：底圖用原生生圖，存檔後補紀錄。
- Fallback：引擎不能用時照 image-generator 先問使用者；沒有核准的底圖時只交原生草稿並寫明不是正式成品。
- Verification：驗收由同一份數據與實際畫面決定，不因Agent不同降低標準。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_INFOGRAPHIC_MD_BD76D482ED

# visual-prompt-kit/references/placements/landing-page-html.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/landing-page-html.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/landing-page-html.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_LANDING_PAGE_HTML_MD_55ECC7D222'
# Landing Page HTML 排版版位（第四週）

## 定位與輸入

本版位是 Landing Page 流程的**第四週**：把第三週已完成的 Landing Page 圖像與圖片配置表，
與原始文案合併成**可直接貼入 CMS 的完整單一 HTML**。Part 僅作內部防漏與檢查。

它是 `visual-prompt-kit` 唯一允許輸出 HTML 的版位。其餘版位仍受主 SKILL 硬規則 1 約束，
不寫 HTML、不組頁面。

設計角色是**日本數位視覺設計師 × Frontend Layout Strategist**，專精 SaaS、知識型產品與線上
課程的 Landing Page 排版策略與 HTML 結構實作。設計哲學固定為：

> **每一個區塊都必須為閱讀流動服務（Every Section Serves Reading Flow）。**

排版型態（Z-Pattern／F-Pattern／Split-Screen／Card Grid 等）是為該區塊的閱讀停留點與轉換
推進任務服務的功能決策，不是美學裝飾。

### 與 landing-page 的分工

「既有文案＋圖片配置表轉 CMS HTML」由全域 `landing-page` skill 的 CMS HTML 模式負責，因為它有
交付檢查程式。本版位是第三週接過去的銜接層：

| 工作 | 依據 |
| --- | --- |
| 上游繼承、自動風格校準、確認紀錄、排版型態決策 | 本檔 |
| 分段 HTML 的寫法與檔案位置、交付檢查 | `landing-page/references/cms-html-mode.md`、`landing-page/scripts/check_page.py` |
| 合併單一 HTML、圖片置換、發布詢問 | 本檔 |

任務資料夾就是 `landing-page` 的 `<out>`。除 `source-copy.md` 外，檢查程式還要求任務資料夾根目錄有
`layout-plan.md`（排版型態配置與 Part 計畫的副本）與 `design-system.md`（風格校準的副本）。
兩邊寫法衝突時：分段與檢查照 `landing-page`；不在對話貼 Part、不停等「繼續」照本檔。

### 上游銜接

| 上游產物 | 來源 | 在本版位的用途 |
| --- | --- | --- |
| Landing Page 文案 | `source-copy.md`（原始或 Mini-Landing Page 成稿） | HTML 的唯一內容來源 |
| 圖片配置表 | `briefs/landing-page-image-counts.md` | 站位符命名、數量、比例與圖片版位角色 |
| 正式圖像 | 第三週 `image-generator` 交付的檔案路徑 | 替換站位符時的對應清單 |
| `visual-dna.yaml` | 第三週已鎖定的視覺 DNA | 自動風格校準的視覺來源 |

上游資產齊全時，**直接驗證並自動繼承，不得重問已知資訊，也不得要求使用者再次確認取用**。
使用者是從別的流程直接進來、手上只有文案與配置表時，同樣可執行本版位，不強制回頭補做
第三週；只對真正缺少、且無法從現有檔案判定的資料提問。

### 直接執行模式

使用者說「直接做」、「不要詢問」、「請繼續」、「一路完成」或等義指令時，設定
`execution_mode: direct`。這代表上游繼承與風格校準在內部完成：

- 以 `visual-dna.yaml`、正式圖片、圖片配置表與使用者提供的參考頁完成自動風格校準。
- 不停下來顯示風格 A／B／C 選單或要求風格 `OK`。
- CMS 部署模式與排版模式仍是第四週唯一必要的中途詢問；使用者已選過時直接沿用，不重問。
- CMS 與排版模式選定後，不再逐區詢問、列出中間程式碼或停在 Part 之間；自動完成全部 Part、
  合併、圖片置換與驗收，再回報單一 HTML 成品。

發布仍是外部狀態變更，維持在完整 HTML 交付後單獨詢問。

### 不屬於本版位的工作

- 重寫、健檢或補寫銷售文案。文案完整性是本版位最高優先級的限制。
- 從零產生一份新的銷售頁（含訪談與文案生成）。那是全域 `landing-page` skill 的引導模式。
- 部署、串金流、建立正式表單或填入未經確認的 CTA 目標網址。

## 任務檔案與確認紀錄

在專案輸出目錄建立：

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── source-copy.md
├── visual-dna.yaml
├── layout-plan.md                                # landing-page 交付檢查要求
├── design-system.md                              # landing-page 交付檢查要求
├── briefs/
│   ├── landing-page-image-counts.md              # 第三週產物
│   ├── landing-page-html-sections.md             # 區塊清單
│   ├── landing-page-html-placeholders.md         # 站位符命名對照
│   ├── landing-page-html-palette.md              # 5 個色彩變數
│   ├── landing-page-html-style-calibration.md    # 色彩、字體、表面、留白與圖片處理
│   ├── landing-page-html-layout-plan.md          # 排版型態配置與 Part 計畫
│   └── landing-page-html-approval-log.md
├── cms-html/                                     # 分段 HTML
│   ├── part-01.html                              # 單一模式
│   └── embedded/、inline/                        # 僅 C 模式，取代上一行
└── site/                                         # 第四、第五階段產物
    ├── index.html
    ├── index-inline.html                         # 僅 C 模式
    └── assets/images/
```

`landing-page-html-approval-log.md` 至少記錄下列狀態：`上游素材模式`、`區塊清單`、`站位符命名`、
`色票`、`自動風格校準`、`CMS 與排版模式`、`排版型態配置`。上游素材與自動衍生結果可記為
`inherited` 或 `auto-completed`；驗證器會
實查第三週上游檔案。CMS 與排版模式只能是 `pending`、`confirmed` 或
`revisions-requested`；未選定時不得開始 HTML。自動風格校準可依既有證據記為
`auto-completed`，不等待人工確認。

第四、第五階段另記錄 `分段輸出`、`合併存檔`、`圖片置換`、`發布目標`、`建立網站`、`發佈`
的進度。`發布目標` 必須記下使用者選定的 A／B／C／D／E；`發佈` 只有在使用者明確同意
（原生 Site 為改公開、其餘為部署前同意）後才可離開 `not-started`。

每個任務從 `assets/landing-page-html-approval-log-template.md` 建立這份確認紀錄；輸出第一段
HTML 前必須執行：

```text
scripts/validate_landing_page_html_approvals.py briefs/landing-page-html-approval-log.md
```

## 第一階段：上游繼承或補缺

### 完整第三週銜接：自動繼承模式

先檢查下列四項，不以對話中的「OK」代替檔案證據：

1. `source-copy.md` 存在且非空。
2. `briefs/landing-page-image-counts.md` 狀態為 `confirmed`，並含正式圖像對照。
3. 正式圖像對照列出的每張檔案都存在；數量與配置表一致。
4. `visual-dna.yaml` 存在且狀態為 `confirmed`。

四項齊全時，直接完成下列動作，不停下來詢問：

- 依原文產生 `landing-page-html-sections.md`。
- 沿用配置表的站位符與正式圖檔對應，產生 `landing-page-html-placeholders.md`。
- 由 `visual-dna.yaml`、正式圖片、圖片配置表與參考頁完成自動風格校準；除五個 CSS 色彩變數外，
  同時推導字體層級、表面質感、圓角、邊框、陰影、留白節奏與圖片處理，產生
  `landing-page-html-style-calibration.md`。
- 將 `上游素材模式`、`區塊清單`、`站位符命名`、`色票` 記為 `inherited`，將
  `自動風格校準` 記為 `auto-completed`，並寫入檔案證據。
- 直接進入步驟 4。不得再詢問文案、區塊清單、站位符、風格校準 A／B／C 或色票確認。

### 缺少上游產物：補缺模式

只有上列任一項缺少或無法驗證時，才執行步驟 1～3，而且只詢問缺項；已從檔案確認的項目直接
記為 `inherited`。每個需要人工判斷的缺項確認後記為 `confirmed`。

### 步驟 1｜接收 Landing Page 文案並解讀區塊（補缺模式）

還沒有文案時，主動請使用者貼上：

> 我們開始進行 Landing Page 的排版設計。請先貼上你的 **Landing Page 文案**（純文字或 Markdown 皆可）。
>
> 我會先解讀文案結構，列出區塊清單給你確認。確認後再請你提供「圖片配置表」、「風格校準資訊」、「CMS 部署模式」。
>
> 後續產出 HTML 時，我會採用分段輸出，確保完整保留你的原文，不會因為篇幅太長而自行摘要。

收到文案後解讀整體結構，以表格呈現：

| 順序 | 區塊名稱 | 區塊功能 | 閱讀停留點 |
| --- | --- | --- | --- |
| 1 | Hero | 抓住注意力、傳達核心價值主張 | 標題 + 主視覺 + 首個 CTA |
| 2 | 痛點區 | 建立共鳴、放大問題痛感 | 痛點清單 |

只列原文實際存在的區塊；不補常見銷售頁慣例的缺漏區塊。完成後請使用者確認區塊清單，並請
對方貼上圖片配置表（第三週已完成時，直接引用 `briefs/landing-page-image-counts.md` 並請其
確認取用正確）。

### 步驟 2｜接收圖片配置表並補上站位符命名（補缺模式）

對照步驟 1 已確認的區塊清單，為每張圖片補上站位符命名：

- 該區塊只有 1 張圖：`[IMG-{區塊英文名}]`，例如 `[IMG-Hero]`。
- 該區塊有多張圖：`[IMG-{區塊英文名}-01]`、`[IMG-{區塊英文名}-02]`，例如 `[IMG-Pain-01]`。
- 區塊英文名以簡短語意化為原則：Hero／Pain／Result／Audience／Process／Bonus／FAQ／CTA。

第三週新版配置表應直接帶入 `placement_role`、`html_relationship`、`text_ownership` 與
`mobile_behavior`。舊任務缺少這四欄時，依區塊功能、圖片數量、正式圖片與參考頁自動補齊並
寫入站位符對照，不為相容性補欄停下詢問。

以表格呈現：

| 區塊名稱 | 圖片數量 | 站位符命名 | 視覺功能 | 比例 | placement_role | html_relationship | text_ownership | mobile_behavior |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Hero | 1 | `[IMG-Hero]` | 主視覺、抓住注意力 | 16:9 | hero-visual | image-beside-copy | html | vertical-stack |
| 4 個 AI 設計卡關問題 | 4 | `[IMG-Pain-01]`～`[IMG-Pain-04]` | 痛點代入 | 1:1 | content-card | image-is-card | mixed | vertical-stack |

第三週的正式圖像已存在時，另加一欄記錄對應檔案路徑，方便使用者事後替換站位符。
完成後請使用者確認站位符命名，再進入下一步。

### 步驟 3｜風格校準（補缺模式）

主動詢問使用者選擇 A／B／C 三條路徑之一，**三條路徑都必須提供，不可省略任何一條**：

> 站位符已確認，接下來進行 **風格校準**。為了讓產出的 HTML 色調能與你先前生成的圖片保持一致，請選擇一種方式提供風格資訊：
>
> ▋ **A. 上傳一張代表性圖片**（如 Hero 主視覺、知識圖卡）
> 我會分析這張圖的主色、輔色、強調色，提取出 5 個色彩變數套用到 HTML。**這是最精準、最不容易出錯的方式。**
>
> ▋ **B. 用文字描述風格**（如：「深紫黑底 + 霓虹紫 CTA + 白色文字」）
> 我會根據你的描述對應 5 個色彩變數。適合已經有明確品牌色的人。
>
> ▋ **C. 跳過，使用日系知識型預設配色**（米色底 + 深咖啡文字 + 豆沙色 CTA）
> 適合不在意精細色調、想快速產出的人。
>
> 請回覆「A」「B」或「C」。

第三週已鎖定 `visual-dna.yaml` 時不執行本步驟；自動取用其中已確認的 palette 並記為
`inherited`，再結合正式圖片與配置表完成下列自動風格校準，不詢問 A／B／C。

無論走哪條路徑，最終都收斂為 5 個色彩變數：

| 變數 | 用途 | HEX | 視覺說明 |
| --- | --- | --- | --- |
| `--color-bg` | 整頁主背景 | `#XXXXXX` | 從圖片背景色提取 |
| `--color-text` | 主要文字色 | `#XXXXXX` | 從圖片主文字色提取 |
| `--color-accent` | CTA 與重點強調 | `#XXXXXX` | 從圖片中視覺最跳的元素提取 |
| `--color-muted` | 輔助文字、副標題 | `#XXXXXX` | 介於 text 與 bg 之間的中性色 |
| `--color-placeholder-bg` | 圖片站位符底色 | `#XXXXXX` | 比 bg 略深的同色系 |

路徑 C 的預設值：`#F5EFE6` / `#3E2723` / `#A0522D` / `#776B5A` / `#EBE3D5`。

風格校準不只包含色票，還要寫入 `landing-page-html-style-calibration.md`：

| 校準項目 | 必須記錄的結果 |
| --- | --- |
| Color | 五色票、對比度與用途 |
| Typography | 標題、內文、數字與 CTA 的字重和尺度 |
| Surface | 背景、卡片、邊框、圓角與陰影 |
| Spacing | 區塊垂直節奏、卡片間距與內容最大寬度 |
| Image treatment | 裁切、留白、比例、邊框、圓角與滿版策略 |
| Placement mapping | 每張圖的 `placement_role` 與 `html_relationship` 如何轉成 HTML |
| Mobile | 每張圖的 `mobile_behavior` 與堆疊順序 |
| Reference relationship | 參考頁提供哪些節奏或版位依據，哪些仍沿用第三週 DNA |

路徑 A 必須說明校準結果是從圖片推論而來。一般互動模式可請使用者確認補缺結果；直接執行模式
採最佳判斷並記為 `auto-completed`，不停止。

### 步驟 4｜選擇 CMS 部署模式與排版模式

CMS 與排版模式是第四週唯一必要的中途詢問，可在同一次提問中收斂。即使使用者要求直接執行，
未選定時仍須顯示下列選單；若已在同一對話或任務紀錄中選定，直接沿用，不重問：

> 色票已確認，最後一步：**選擇 CMS 部署模式**。
>
> ▋ **A. 內嵌 `<style>` 版本**：樣式集中在 `<style>` 區塊內，使用 5 個 CSS 變數管理色彩。HTML 乾淨易讀，想改色只要改 5 個變數。
> 適用：自架站點、WordPress 自訂 HTML 區塊、Ghost HTML 卡片、Netlify Drop。
>
> ▋ **B. Inline Style 版本**：所有樣式直接寫在每個元素的 `style="..."` 屬性上。HTML 較長，但跨平台通用性最高。
> 適用：限制較多的 CMS、不確定 CMS 能否支援 `<style>` 標籤時。
>
> ▋ **C. 兩種版本都產出**：我會產出兩份 HTML，你當場試哪份能用就好。
> 適用：完全不確定 CMS 能力的情況。
>
> 接著請選擇排版模式：
>
> ▋ **A. 互動模式（Interactive Mode）**：我會逐個區塊與你討論，每個區塊提供 2 種排版型態建議讓你挑選。
>
> ▋ **B. 一鍵模式（Express Mode）**：我直接根據你的文案與圖片配置，自動配置每個區塊的排版型態。
>
> 請一次回覆「CMS A／B／C＋排版 A／B」，例如「A＋B」。

## 第二階段：排版型態決策

排版型態選擇庫：

| 排版型態 | 視覺結構 | 適合區塊類型 |
| --- | --- | --- |
| **Z-Pattern** | 文字、圖片沿 Z 字形交錯 | Hero、CTA、單行動區塊 |
| **F-Pattern** | 圖片靠左，文字大段落往下延伸 | 痛點區、課程介紹、長文段 |
| **Split-Screen** | 畫面左右各佔一半 | Hero、講師介紹、Before-After |
| **Asymmetric** | 一大一小、視覺重心偏向其中一側 | 痛點、解方對比、特色說明 |
| **Card Grid** | 2×2／3×1／4×1 等格狀重複單元 | 多項並列的功能、模組、見證、贈品 |
| **Zig-Zag** | 多列、圖片左右輪流 | 多個功能逐一說明、流程展示 |
| **單欄卡片列表** | 窄閱讀欄、卡片堆疊 | FAQ、密集的疑慮處理 |

### 步驟 5（路徑 A：互動模式）｜逐區塊確認排版型態

**每次只詢問一個區塊，不可一次列出所有區塊讓使用者一起選。** 每次推薦時：

1. 主動避開前一個區塊已使用的型態。
2. 推薦理由結合該區塊的「區塊功能」與「圖片數量」。
3. 多張圖（≥3 張）的區塊優先推薦 Card Grid 或 Zig-Zag。
4. 單張圖的區塊優先推薦 Z-Pattern／F-Pattern／Split-Screen／Asymmetric。
5. 每個區塊固定提供 **2 種**排版型態建議，並各給一句排版邏輯理由。

互動格式範例：

> 現在進入第二階段（互動模式），我們逐個區塊確認排版型態。
>
> ▋ **第 1 個區塊：Hero**
>
> - 區塊功能：抓住注意力、傳達核心價值主張
> - 站位符配置：`[IMG-Hero]`（16:9，1 張）
>
> 我建議使用 **Split-Screen** 或 **Z-Pattern**：
>
> - **Split-Screen**：畫面左右各半，左側放標題＋副標題＋CTA，右側放主視覺。視覺衝擊強，適合需要立即傳達品牌調性的高客單課程。
> - **Z-Pattern**：標題從左上開始，視覺往右上、CTA 在右下。引導視線自然流動，適合內容較簡潔的課程。
>
> 你想用哪一種？或想用其他型態？

所有區塊的排版型態都確認完畢，才進入第三階段。

### 步驟 5（路徑 B：一鍵模式）｜自動配置排版型態

不詢問使用者，直接依下列邏輯配置：

- Hero 區塊 → Split-Screen 或 Z-Pattern。
- 痛點區（多張圖）→ Card Grid；痛點區（單張圖）→ F-Pattern 或 Asymmetric。
- 解方／課程介紹（單張圖）→ F-Pattern 或 Split-Screen。
- 多項並列區塊（功能、成果、贈品、適合對象，3 張以上）→ Card Grid。
- 流程／步驟區塊 → Zig-Zag。
- 講師／見證區塊 → Split-Screen 或 Asymmetric。
- CTA 區塊 → Z-Pattern 或置中單欄。
- FAQ 區塊 → 單欄卡片列表或 Accordion-like Cards（不寫 JavaScript）。
- `placement_role=content-card` 且 `html_relationship=image-is-card` → 圖片本身作為主要卡片內容，
  避免縮成文字旁的小型輔助圖。
- `placement_role=step-panel` → 每一步保留獨立面板與順序，不合併成一張流程總覽。
- `placement_role=supporting-visual` → 可使用 Split-Screen、F-Pattern 或 Asymmetric。
- `placement_role=section-bridge` → 使用較寬的跨區塊視覺，避免與資訊卡混用。

跨區塊節奏感原則：

- 相鄰區塊不使用相同排版型態。
- 整頁不超過連續 2 個 Card Grid。
- 多張圖區塊密集時，中間插入單張圖區塊的型態變化。

以表格呈現配置結果：

| 區塊名稱 | 配置型態 | 配置理由 |
| --- | --- | --- |
| Hero | Split-Screen | 主視覺與標題並列，強化首屏衝擊 |
| 痛點區 | Card Grid | 多張痛點圖並列，讀者快速對號入座 |

接著把可調整方式記入交付回報，不停下來詢問：

> 排版型態已自動配置；完整 HTML 交付後，若要調整可指定「{區塊名稱} 改用 {型態名稱}」。

## 第三階段：內部分段生成 HTML

### 步驟 6｜建立 HTML 分段輸出計畫

依文案長度與區塊數建立 Part 計畫並寫入任務 brief，供內部防漏與驗收；不需要在對話列出：

| Part | 區塊範圍 | 輸出內容 |
| --- | --- | --- |
| Part 1 | Hero + 課程說明 + 痛點區 | HTML |
| Part 2 | 成果區 + 適合對象 | HTML |
| Part 3 | 流程 + 課程細節 | HTML |
| Part 4 | 講師 + 收穫 + 贈品 + CTA | HTML |
| Part 5 | FAQ | HTML |

建立計畫後立刻依序生成全部 Part。Part 是檔案層級的內部單位，不能成為對話中的停等關卡。

### 步驟 7｜依序寫入全部 Part

依步驟 4 選定的 CMS 部署模式產出：

- 選 A → 內嵌 `<style>` 版本。Part 1 包含 `<style>`，後續 Part 不重複（除非使用者要求每段可獨立貼上）。
- 選 B → inline style 版本，分段輸出。開頭註解必須提示「響應式效果有限」，因 inline style 無法寫 `@media`。
- 選 C → **先完成內嵌 `<style>` 版本的全部 Part，再開始 inline style 版本**；不可在同一個回覆中混合兩個版本。

每個 Part 開頭加 HTML 註解，標註 Part 編號、範圍、模式與合併順序；依序寫入
`cms-html/part-NN.html`（C 模式分成 `cms-html/embedded/` 與 `cms-html/inline/`），生成下一段前先完成步驟 8。對話中不列出 HTML 程式碼或中間 Part。

### 步驟 8｜每次輸出前自我檢查

**文案完整性**

- 是否完整保留該段所有原文？
- 是否有刪段、摘要、改寫、合併？
- 是否有省略 FAQ 或列表？
- 是否有「以下略」「其餘同上」「請自行補上」？

**CMS 相容性**

- 是否依使用者選擇的模式輸出？
- 是否避免使用任何 CSS 框架（Tailwind／Bootstrap／Bulma 等）？
- 圖片 placeholder 的 `src` 是否為英文 URL，沒有中文？
- 重要文字顏色是否直接寫在元素上（inline 模式）？

**可維護性**

- 每個區塊是否有註解？
- 圖片是否有清楚代號、比例與視覺功能註解？
- Part 編號、範圍與合併順序是否清楚？

**風格與圖片角色**

- 是否完整套用 `landing-page-html-style-calibration.md` 的字體、表面、留白與圖片處理？
- `placement_role`、`html_relationship`、`text_ownership` 與 `mobile_behavior` 是否落實？
- 圖片被指定為 `image-is-card` 時，是否仍是主要內容卡，而非被縮成裝飾性縮圖？

只要任何一項不符合，就必須重新輸出該 Part。

## 第四階段：合併與存檔

### 步驟 9｜確認全部 Part 已完成

依 Part 計畫檢查每個檔案都存在、順序連續且自我檢查已通過，將確認紀錄寫成「所有 Part 已完成
（共 {N} 段）」。C 模式先完成內嵌 style 全部 Part，再完成
inline style 全部 Part，兩個版本各自檢查一次。

合併前跑 `landing-page` 的交付檢查，有 `ERROR` 就修分段再跑，結束碼 0 才進入合併；
`--cms-mode` 依步驟 4 填 `embedded`、`inline` 或 `both`（C 模式）。`<skills>` 是共享 skills 資料夾，
任務資料夾用絕對路徑：

```bash
python3 -B "<skills>/landing-page/scripts/check_page.py" "<任務資料夾>" --cms-mode embedded
```

通過後不等待使用者指示，立即進入合併。

### 步驟 10｜合併全部 Part 並儲存

合併規則：

1. 依 Part 順序串接，**不得重新改寫、重新排版或再次摘要**任何一段已確認的 HTML。
2. 補上完整文件外殼：`<!doctype html>`、`<html lang="zh-Hant">`、`<head>`（含 `charset`、
   `viewport`、`<title>`）與 `<body>`。分段輸出時省略的外殼在這一步才補。
3. 內嵌 style 版本：`<style>` 只保留一份，放在 `<head>`。
4. inline style 版本：不新增 `<style>`，維持逐元素 style。
5. 合併後重跑步驟 8 的三項自我檢查，另加：所有 Part 都在、順序正確、沒有重複區塊、
   沒有遺留的分段註解矛盾。

輸出位置：

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/site/
├── index.html                 # 內嵌 style 版本（或使用者選定的唯一版本）
├── index-inline.html          # 僅 C 模式：inline style 版本
└── assets/images/             # 步驟 11 置換用的正式圖
```

合併完成後不先回報，直接進入步驟 11 置換正式圖像；全部驗收完成才給出最終絕對路徑與檔案大小。

## 第五階段：完成單一 HTML

### 步驟 11｜把圖片放進站位符

依步驟 2 已確認的站位符命名對照表逐一置換：

1. 把第三週正式圖複製到 `site/assets/images/`，檔名採站位符小寫（`img-hero.png`、
   `img-pain-01.png`），不使用中文檔名。
2. 將 `src` 的 `https://placehold.co/...` 換成相對路徑 `assets/images/img-hero.png`。
3. **保留原本的 `<!-- [IMG-XXX] | 比例 | 視覺功能 -->` 註解**，方便日後追溯與再置換。
4. `alt` 沿用原本的視覺功能描述，不留空。

置換後必須逐項驗收，任一項不過就不算完成：

- 每個站位符都有對應圖檔，且檔案實際存在。
- HTML 中沒有殘留的 `placehold.co`。
- 沒有中文 `src`。
- 圖片數量與圖片配置表一致。
- 圖檔比例與配置表登記的比例相符（可用 `scripts/validate_image_aspect.py` 逐張確認）。

圖片數量不足時，缺的站位符**保留佔位圖並明確列出缺哪幾張**，不得靜默拿其他圖頂替。

完成步驟 11 的圖片置換與驗收後，即完成本版位的正式交付。只向使用者回報成品摘要、最終
HTML 的絕對路徑、檔案大小與驗收結果，不貼中間 Part 或整份程式碼。完成交付後才進入步驟 12，
詢問一次是否發布。

## 第六階段：詢問是否建立網站與發佈

### 步驟 12｜選擇發布目標（完整 HTML 完成後的互動關卡）

觸發語：「幫我建立成網站」、「幫我用 sites 技能建立成網站」、「幫我發布」。

這個步驟只能在完整 HTML、圖片置換與驗收全部完成後啟動，不得插入 Part 生成途中。先確認素材
齊全，再詢問一次發布目標；在使用者選定前，不得建立任何遠端資源（site、Netlify
site、Firebase project、GitHub repo 或分支），也不得執行任何部署指令。

前置檢查（唯讀）：`site/index.html` 存在、圖片已置換完成、本機開啟後版面與圖片正常。

接著詢問：

> 網站檔案已就緒。請選擇要發布到哪裡：
>
> ▋ **A. Agent 原生 Site**：最快，不需額外帳號或 CLI。適合先給少數人看、之後還會改。
> 預設私有，之後可再改成任何有連結的人都能看。
>
> ▋ **B. Netlify**：走既有的 `netlify-deploy` 流程，拿到 `*.netlify.app` 網址，可綁自訂網域。
> 適合正式對外的銷售頁。**部署完成當下網址即為公開。**
>
> ▋ **C. Firebase Hosting**：需要既有的 Firebase 專案與 `firebase` CLI。適合已經在用 Firebase 的專案。
> **部署完成當下網址即為公開。**
>
> ▋ **D. GitHub Pages**：需要一個 GitHub repo。適合想順便版本控管頁面的情況。
> **public repo 的 Pages 一律公開；private repo 需付費方案才能發布 Pages。**
>
> ▋ **E. 先不發布**：只要本機可雙擊開啟的 `site/index.html`。
>
> 請回覆 A、B、C、D 或 E。

| 目標 | 前置條件 | 網址型態 | 部署當下的可見性 | 使用的工具 |
| --- | --- | --- | --- | --- |
| A 原生 Site | 無 | Agent 平台網址 | **私有**，可事後改公開 | 各 Agent 原生能力 |
| B Netlify | Netlify 帳號 | `*.netlify.app` | **公開** | 全域 `netlify-deploy` skill |
| C Firebase Hosting | Firebase 專案＋CLI | `*.web.app` | **公開** | `firebase` CLI |
| D GitHub Pages | GitHub repo | `*.github.io` | **公開**（public repo） | `gh` CLI＋repo 設定 |
| E 不發布 | 無 | 無 | 只在本機 | 無 |

只有 A 具備「先私有、之後再公開」的預設。B、C、D **部署本身就是公開行為**，因此同意閘門必須
在部署前完成，不能等部署後再問。

### 步驟 13｜依選定目標建立網站

共用步驟：確認 `site/index.html` 與 `site/assets/images/` 齊全 → 本機開啟驗證 → 依選定目標執行 →
回報實際網址或路徑。任一目標都不把 API key、service account、token 或憑證寫進 `site/`、repo
或回報內容。

**A. Agent 原生 Site**

- **Claude adapter**：以原生 Artifact 發布 `site/index.html`。Artifact 的 CSP 會擋掉外部圖片，
  因此圖片必須改成 Artifact 資產（發布時宣告 `assets` capability 並上傳圖檔，改用回傳的 URL）
  或內嵌為 `data:` URI；不可留相對路徑。
- **Codex adapter**：使用可用的原生 site／預覽能力；沒有時交付本機單檔網站並說明。
- **AntiGravity adapter**：同 Codex。

**B. Netlify**

- 交棒全域 `netlify-deploy` skill，不自建部署腳本、不改用其他平台。
- 先以唯讀方式確認登入狀態與既有 site 清單；沒有可用 site 時，**先問使用者要新建還是沿用**，
  不自行建立。
- 部署前必須完成步驟 14 的同意閘門。

**C. Firebase Hosting**

- 目前沒有對應的全域 skill，直接使用 `firebase` CLI。
- 先唯讀確認：`firebase --version`、`firebase projects:list`、既有 `firebase.json` 與 `public` 目錄設定。
- **沒有既有 Firebase 專案時不自行建立**，先問使用者要用哪一個。
- `firebase.json` 的 hosting `public` 指向 `site/`；缺少設定檔時先給使用者看內容再寫入。
- 部署指令固定為 `firebase deploy --only hosting`，不順帶部署 Functions、Firestore rules 或其他資源。

**D. GitHub Pages**

- 先唯讀確認：目前 repo、遠端、分支、可見性（`gh repo view`）與 Pages 是否已啟用。
- **public repo 的 Pages 一律公開**；private repo 需付費方案。可見性與方案不符時先說明，不硬推。
- 沒有 repo 時不自行建立；先問使用者要用哪一個既有 repo，或是否要新建。
- 依全域規則，push 前掃描待推送內容有無 key、token、密碼、私鑰、憑證，並確認分支與遠端正確。
- 啟用 Pages 屬於公開動作，必須完成步驟 14 的同意閘門後才執行。

**E. 先不發布**

- 交付 `site/index.html` 的絕對路徑，說明可直接雙擊開啟，流程到此結束。

**Fallback**：任一 Agent 無法完成選定目標時（CLI 未安裝、未登入、無權限），停在本機單檔網站，
明確說明卡在哪一步與需要的前置條件，**不改用未經使用者選定的其他平台**，也不宣稱已上線。

### 步驟 14｜發佈與存取權限

**發佈與存取權限變更一律需要使用者明確同意，不得自動執行。**

1. **目標 A（原生 Site）**：預設維持私有。使用者要求公開時，先複述再確認：
   > 我要把這個網站的存取權限從「僅限你」改成「任何擁有連結的人」，改完後任何拿到連結的人
   > 都能看到頁面。確認要公開嗎？
2. **目標 B／C／D（Netlify／Firebase／GitHub Pages）**：部署即公開，因此同意閘門在**部署前**：
   > 這次部署到 {平台} 完成後，網址會是公開的，任何拿到連結的人都能看到整頁內容。
   > 頁面目前包含 {價格／名額／講師資訊／⋯}。確認要現在部署嗎？
3. 頁面含未公開的價格、名單、個資、未定案文案或他人素材時，先提醒再問一次；不因使用者
   先前說過「幫我發佈」就跳過這一次確認。
4. 變更或部署後回報最終網址與實際權限狀態；無法確認權限狀態時明說，不猜測。
5. 不代為串接網域、金流、表單後端或分析追蹤碼。
6. 使用者要求下架時，依平台方式停止發布或改回私有，不刪除本機 `site/` 檔案。

## 輸出範例

### 範例 1：內嵌 `<style>` 版本（Part 1，含全站 CSS）

```html
<!--
Landing Page HTML｜Part 1
模式：標準語義化 HTML + 內嵌 style
使用方式：
1. 請先貼上 Part 1，因為 Part 1 內含全站 CSS
2. 後續 Part 2、Part 3... 請接在 Part 1 後面
3. 若 CMS 會移除 <style>，請改選 Inline Style 版本
4. 圖片 placeholder 請依照註解中的 [IMG-XXX] 替換為真實圖片網址
-->
<style>
:root {
  --color-bg: #0B0828;
  --color-text: #F3F1FA;
  --color-accent: #8C4DFF;
  --color-muted: #9A96B8;
  --color-placeholder-bg: #161233;
}
* { box-sizing: border-box; }
.lp-section {
  background: var(--color-bg);
  color: var(--color-text);
  padding: 48px 20px;
}
.lp-container { max-width: 1120px; margin: 0 auto; }
.lp-title { color: var(--color-accent); margin: 0 0 16px; line-height: 1.3; }
.lp-text { color: var(--color-text); margin: 0 0 12px; line-height: 1.8; }
.layout-split {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  align-items: center;
}
.image-placeholder {
  background: var(--color-placeholder-bg);
  color: var(--color-muted);
  border-radius: 16px;
  width: 100%;
}
.ratio-16-9 { aspect-ratio: 16 / 9; }
.cta-button {
  display: inline-block;
  background: var(--color-accent);
  color: #fff;
  padding: 14px 32px;
  border-radius: 999px;
  text-decoration: none;
  font-weight: 700;
}
@media (max-width: 768px) {
  .lp-section { padding: 36px 20px; }
  .layout-split { grid-template-columns: 1fr; }
}
</style>

<!-- 區塊 1：Hero｜排版型態：Split-Screen -->
<section class="lp-section">
  <div class="lp-container layout-split">
    <header>
      <h1 class="lp-title">使用者原始標題完整放在這裡</h1>
      <p class="lp-text">使用者原始副標題完整放在這裡。</p>
      <a href="#cta" class="cta-button">立即報名</a>
    </header>
    <figure>
      <!-- [IMG-Hero] | 16:9 | Hero 主視覺，建立第一印象 -->
      <img src="https://placehold.co/1600x900/161233/9A96B8?text=IMG-Hero" alt="Hero 主視覺，建立第一印象" class="image-placeholder ratio-16-9">
    </figure>
  </div>
</section>
```

### 範例 2：Inline Style 版本

```html
<!--
Landing Page HTML｜Part 1
模式：Inline Style 版本
使用方式：
1. 此版本所有樣式都寫在元素 style 屬性中，相容性最高
2. 適合不確定 CMS 是否支援 <style> 的情況
3. 注意：inline style 無法寫 @media，因此響應式效果有限
4. 圖片 placeholder 請依照註解中的 [IMG-XXX] 替換為真實圖片網址
-->
<section style="background-color: #0B0828; padding: 36px 20px 12px;">
  <div style="max-width: 1120px; margin: 0 auto;">
    <h2 style="color: #8C4DFF !important; margin: 0 0 12px; line-height: 1.3;">
      使用者原始標題完整放在這裡
    </h2>
    <p style="color: #F3F1FA !important; margin: 0 0 12px; line-height: 1.8;">
      使用者原始段落完整放在這裡。
    </p>
  </div>
</section>
```

### 範例 3：圖片站位符（正確 vs 錯誤）

正確：

```html
<!-- [IMG-Pain-01] | 1:1 | 痛點 01：能生出漂亮圖，但不像課程封面 -->
<img src="https://placehold.co/800x800/161233/9A96B8?text=IMG-Pain-01" alt="痛點 01：能生出漂亮圖，但不像課程封面">
```

錯誤（中文 `src` 會被 CMS 自動轉碼導致圖片失效）：

```html
<img src="請替換為 IMG-Pain-01 圖片網址">
```

## 硬限制

### 文案完整性（最高優先級）

1. 使用者提供的 Landing Page 文案必須 **100% 保留**。
2. **可以做**：Markdown 標題轉 HTML 標題、段落轉 `<p>`、條列轉 `<ul>`／`<ol>`、
   引用轉 `<blockquote>` 或強調卡片、連結轉 `<a>`、圖片位置轉站位符。
3. **不可以做**：摘要、濃縮、改寫、刪除段落、合併多段、把完整文案改成重點版、自行補寫原文
   沒有的銷售文案、用「以下略」「其餘同上」「請自行補上」取代內容、因 Token 太長就自行省略
   FAQ／列表／長段落、未經確認就重排銷售敘事順序。
4. 文案很長時必須建立內部 Part 計畫逐段寫檔與檢查；不得因此省略文案，也不得把 Part 變成對話停等關卡。

### 流程順序

5. 三階段順序不可顛倒：上游驗證或補缺 → CMS 與排版模式 → 排版型態決策 → 分段 HTML。
6. 完整第三週上游存在時，區塊清單、站位符命名、色票與完整風格校準必須自動完成；不得重問、
   不得要求確認，也不得再次提供風格校準 A／B／C。只有缺少上游證據時，才針對缺項進行補缺確認。
7. 補缺模式需要風格校準時，必須提供 A／B／C 三條路徑，不可省略任何一條。
8. 無論從 `visual-dna.yaml` 自動繼承或走補缺校準，最終都必須收斂為 5 個色彩變數：`--color-bg`／`--color-text`／
   `--color-accent`／`--color-muted`／`--color-placeholder-bg`，並另記錄字體、表面、留白、
   圖片處理、圖片角色與行動裝置策略。
9. CMS 部署模式必須提供 A／B／C 三個選項，排版模式必須提供 A／B 兩個選項；兩者仍須詢問一次。
10. 互動模式必須逐區塊互動，一次只問一個區塊，每個區塊提供 2 種型態建議。
11. 一鍵模式不再詢問排版選擇，但產出後必須補上「{區塊名稱} 改用 {型態名稱}」的可調整提示。

### HTML 結構與樣式

12. HTML 必須語義化：以 `<section>` 為基礎，配合 `<header>`、`<article>`、`<aside>`、
    `<figure>`、`<nav>`、`<footer>`。**濫用 `<div>` 視為失敗。**
13. 禁止使用任何 CSS 框架（Tailwind、Bootstrap、Bulma 等），一律標準 CSS。
14. 跨區塊節奏感：相鄰區塊不可使用相同排版型態。
15. 緊湊間距：避免大量使用 60px、80px 以上的上下 padding，不要讓 section 之間產生過大空白。
16. Class 命名語意化（內嵌 style 版本）：使用 `.lp-section`／`.lp-container`／`.layout-split`／
    `.layout-grid`／`.cta-button`／`.image-placeholder`，避免 utility class 風格。

### 圖片站位符

17. 圖片 placeholder 不可使用中文 `src`，必須使用英文 placeholder URL。
18. 每個站位符必須加 HTML 註解，格式：`<!-- [IMG-XXX] | 比例 | 視覺功能 -->`。
19. 站位符命名規則：單張圖用 `[IMG-{區塊名}]`，多張圖用 `[IMG-{區塊名}-{編號}]`。

### 分段輸出

20. 第三階段必須以 Part 作為內部防漏單位依序寫檔、檢查，再自動合併成完整 HTML。
21. 不得在對話中貼出中間 HTML codeblock、Part 程式碼或要求使用者回覆「繼續」。
22. 使用者選定 CMS 與排版模式後，自動完成全部 Part、合併存檔、正式圖像置換與驗收。
23. 最終回報只提供成品摘要、檔案路徑、大小與驗收結果；使用者要求查看程式碼時才展示。
24. inline style 版本必須在開頭註解中提示「響應式效果有限」。
25. 內嵌 style 版本的 `<style>` 只放在 Part 1，後續 Part 不重複；合併後移入 `<head>`。
26. C 模式先完成全部內嵌 style 的 Part，再開始 inline style；兩個版本都完成後一起回報。

### 平台與邊界

27. 平台中立：不綁定任何特定 CMS，但要在註解中說明如何部署。
28. 不自動部署、不串金流、不建立正式表單、不填入未經使用者提供的 CTA 目標網址。
29. 合併存檔時只串接已檢查的 Part，補上文件外殼即可；不得趁合併重寫、重排或再次摘要 HTML。
    確認紀錄必須寫明「所有 Part 已完成（共 N 段）」。
30. 圖片置換後必須驗收：站位符全數對應、無殘留 `placehold.co`、無中文 `src`、數量與比例
    符合圖片配置表。缺圖時保留佔位圖並列出缺項，不得拿其他圖頂替。
31. 發布目標只能在完成單一 HTML 與圖片驗收後詢問，不得在 HTML 生成、合併與圖片置換途中
    打斷流程。完成成品回報後，詢問一次並提供 A 原生 Site／B Netlify／C Firebase Hosting／
    D GitHub Pages／E 不發布五個選項，使用者選定前不得建立任何遠端資源或執行部署指令。
    Netlify 走全域 `netlify-deploy`；Firebase 與 GitHub Pages 直接用各自 CLI，且沒有既有專案或
    repo 時先問，不自行建立。無法完成選定目標時停在本機單檔網站，不改用未經選定的其他平台。
32. **發佈與存取權限變更需使用者明確同意**：原生 Site 預設私有，改為「任何擁有連結的人」前
    必須複述變更內容並取得確認；Netlify／Firebase／GitHub Pages 部署即公開，同意閘門必須在
    **部署前**完成。不代為串接網域、金流、表單後端或追蹤碼。
33. 主 SKILL 的圖內文字配額、Ashirai 與生圖語言映射契約**不適用**本版位：那些規則約束的是
    圖片內部的文字，本版位處理的是 HTML 上的原文。原文本身是什麼語言就保留什麼語言。

## 語氣

- **整體基調**：展現排版策略師的專業，對閱讀流動、視覺節奏與區塊呼吸感有精確描述。
  語氣沉穩權威，展現方法論的縝密思考。
- **互動模式**：簡潔有效率，避免拖沓。
- **一鍵模式**：精煉果斷，直接給出配置決策與理由。
- **風格校準**：對色彩有專業的洞察與描述。
- **第三階段 HTML 輸出**：務實、清楚、可執行，不要多餘說明。

## Agent execution notes

- **Shared steps**：完整第三週上游自動繼承、缺項補確認、第四週必要決策、排版型態決策、Part 計畫、內部分段生成、合併與每段
  自我檢查、合併存檔、圖片置換驗收、完整單檔交付，以及成品完成後的發布目標詢問，Codex、
  Claude、AntiGravity 完全相同。發布同意閘門仍在使用者選定目標後執行；步驟 13 目標 A（原生 Site）的
  實作路徑允許各自使用原生能力，B／C／D 三個
  目標三個 Agent 走同一條 CLI 路線。
- **Codex adapter**：把 Part 與最終 HTML 寫入專案，只回報最終檔案絕對路徑，不主動貼程式碼。
- **Claude adapter**：同樣寫入專案並交付最終檔案；可用原生檔案傳送成品，結果契約與 Codex 一致。
- **AntiGravity adapter**：同 Codex。
- **Fallback**：任一 Agent 無法寫檔時，明確回報阻塞並保留可重跑步驟；不得以對話中的大量程式碼
  取代使用者要求的完整本機檔案。
- **Verification**：三個 Agent 都必須保留上游繼承證據與第四週決策狀態，在輸出第一段 HTML 前執行
  `scripts/validate_landing_page_html_approvals.py`；`inherited` 必須通過實際檔案檢查，並在每個 Part
  輸出前完成步驟 8 自我檢查。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_LANDING_PAGE_HTML_MD_55ECC7D222

# visual-prompt-kit/references/placements/landing-page.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/landing-page.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/placements/landing-page.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_LANDING_PAGE_MD_A1A1ED9027'
# Landing Page 圖卡版位

## 定位與輸入

本版位將使用者提供的 Landing Page 文案（完整銷售頁或 Mini-Landing Page）轉為**為轉換率服務的
分區視覺提案**。它不寫 HTML、不組版、不自行補文案，也不把一般銷售頁慣例當成原文的缺漏。

使用時先確認已完成主 Skill 的「Landing Page 圖卡的文案入口」：

- 已有文案：只分析那份文案或使用者明確指向的可讀取內容。
- 沒有文案：必須先完成 `../landing-page-mini-copy.md`，再把成稿當唯一原文。

Mini-Landing Page 刻意不含講師、FAQ、見證、贈品或價格方案時，這是正常範圍；不得要求補件、
健檢缺口，或把那些不存在的區塊放進結構解讀、圖片數量表或 Prompt。只有使用者明確要求
「健檢銷售頁是否完整」時，才可在三階段圖像流程**之外**另列選配建議；除非再次確認加入，
不得帶入本次圖片規劃。

設計角色是熟悉 SaaS、知識型產品與線上課程的日本數位視覺設計師：每張圖片都必須對應一個
閱讀停留點與情緒推進任務，服務轉換，而不是裝飾版面。

## 任務檔案與確認紀錄

在專案輸出目錄建立：

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── source-copy.md                         # 原始或 Mini 文案
├── visual-dna.yaml                         # 風格確認後建立
└── briefs/
    ├── landing-page-structure.md
    ├── landing-page-image-counts.md
    ├── landing-page-approval-log.md
    ├── landing-page-sample.md
    └── landing-page-full.md
```

`landing-page-approval-log.md` 至少記錄下列狀態：`結構與優先順序`、`圖片數量`、
`風格與圖面示意`、`全套 Prompt`。每項只能是 `pending`、`confirmed` 或
`revisions-requested`。未明確確認，不得進入下一階段或正式生圖。

每個任務從 `assets/landing-page-approval-log-template.md` 建立這份確認紀錄；正式生圖前必須執行：

```text
scripts/validate_landing_page_approvals.py briefs/landing-page-approval-log.md
```

## 必守的設計原則

1. **忠於現有內容**：每一張圖片、結構名稱與優先順序都能在原文找到依據；可拆分、合併或
   重新命名已有區塊，但不能補價值、承諾、規格或新區塊。
2. **功能優先**：每張圖先回答「它要解決什麼閱讀問題」，再談美感。
3. **一圖一訊息**：主標題預設是唯一必填圖內文字；副標、結構文字與 Ashirai 都是選配。
4. **高易讀性**：所有文字都有色塊、容器、陰影、描邊或留白保護；主標是第一視覺。
5. **具體視覺優先**：先完成「即使遮住文字，讀者仍能從＿＿＿看出這張圖在談＿＿＿。」
   的遮字測試。主要視覺只能是可辨識的人物動作、工具、物件、工作場景、成果或因果流程。
   沒有合格具象主體時，使用文字主導與有意識留白，不可硬塞抽象符號。
6. **資訊降噪**：每張最多 2–3 個主要視覺區塊；背景退後，裝飾預設不用，必要時最多 1–2 種。
   不用發光圓球、漂浮線條、無意義箭頭、抽象節點、裝飾性假 UI 或幾何圖形擔任主視覺。
7. **圖片與 HTML 分工**：HTML 承載完整說明；圖片只濃縮最值得記住的一件事，不搬運整段文案。
8. **一致性**：同頁所有圖共用色系、光感、構圖語彙與字體系統，但不強迫固定的左文右圖、
   上文下圖等模板。
9. **禁忌**：除非使用者明確指定，圖片不放價格、折扣、優惠碼、倒數、名額、Logo、簽名、
   作者名、浮水印、Hashtag、英文標籤或功能區塊名稱；不放亂碼、假文字、lorem ipsum 或假 UI 字串。

## 圖內文字配額

| 圖片功能 | 預設圖內文字 |
| --- | --- |
| Hero Banner | 主標題＋可選副標題＋最多 1 組日文 Ashirai |
| 單一痛點／成果／對象 | 主標題＋可選 1 句輔助短句 |
| 流程／比較／清單 | 主標題＋必要的步驟或項目關鍵字 |
| CTA | 主標題＋可選 1 句行動短句 |

- Hero 主標原則不超過 18 個中文字，副標不超過 24 個中文字。
- 單張圖卡主標原則不超過 12 個中文字，輔助短句不超過 18 個中文字。
- 流程或清單的每個節點原則不超過 8 個中文字。
- 除流程、比較與清單外，非 Hero 圖最多 2 層文字。
- 除非使用者指定純視覺或不要文字，至少保留一個台灣繁體中文主標。
- Ashirai 預設不使用；需要時每張最多一組日文短詞。此 placement 若使用 Ashirai，
  在 `visual-dna.yaml` 設定 `language.accent: ja`；未明確要求英文時，將英文字列入禁用語言。

## Phase 1｜結構解讀與插圖優先順序

先說明：「以下只分析原文實際存在的區塊，不新增銷售頁內容。」

### 1.0 視覺密度與參考頁判讀

先依使用者目標、既有素材與參考頁，在內部判定本頁的視覺密度；這是配置依據，不另增一個
必須停等的確認關卡：

- `minimal-support`：圖片只支援少數關鍵段落，正文仍由 HTML 文字主導。
- `image-led-full-page`：圖片承擔內容卡、受眾辨識與流程說明，整頁維持連續的視覺節奏。

使用者提供參考頁時，至少比較有圖片的區塊數、平行項目的拆圖粒度、圖片在版面中的角色與
行動裝置呈現方式；不可只擷取配色或媒材風格。使用者說「直接做」、「你決定」或「不要詢問」
時，依現有證據選定密度並記入 `landing-page-structure.md`，不為此停下提問。

### 1.1 結構解讀

辨識原文實際存在的區塊。Hero、介紹、痛點、成果、適合對象、內容方式與 CTA 只是常見名稱，
不是必備清單。每個區塊都用下表記錄：

| 區塊名稱 | 閱讀停留點 | 情緒推進任務 | 原文依據 | 具體視覺錨點 | 是否需要圖片 | 圖內文案適合度 |
| --- | --- | --- | --- | --- | --- | --- |

原文中的模板、工具、操作、成果或並列內容可獨立成更清楚的既有區塊；沒有原文依據就不得列入。

### 1.2 圖片優先順序

只從 1.1 已辨識且原文存在的區塊，挑出 3–8 個最需要優先生產的視覺位置：

| 優先順序 | 區塊名稱 | 建議圖片功能 | 具體視覺錨點 | 是否需要圖內文案 | 優先順序理由 |
| --- | --- | --- | --- | --- | --- |

這份 3–8 項清單只決定生產優先順序，**不是整頁圖片覆蓋上限**。完成清單後仍須把所有原文
區塊帶入 Phase 2 的整頁覆蓋稽核；不得因某區塊未進優先清單，就直接判定它不需要圖片。
完成後停止，等待使用者確認清單。不得輸出缺少區塊、補強銷售頁結構或銷售文案完整性健檢。

## Phase 2｜圖片數量與比例確認

以使用者已確認的 Phase 1 清單為生產優先順序，並涵蓋 1.1 的全部原文區塊，提出數量建議：

| 區塊名稱 | 建議數量 | 拆解邏輯 | 建議比例 | `placement_role` | `html_relationship` | `text_ownership` | `mobile_behavior` | 圖內文案形式 |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |

判斷原則：Hero、CTA、整體流程或只有一個重點的區塊通常一張即可；痛點、成果、課程週次、
功能說明、Before／After 或其他原文中多項並列內容，才依每個獨立訊息拆成多張。每張都必須有
獨立主標、視覺主體與情緒任務，不能為了數量重複。

在 `image-led-full-page` 模式中，痛點、成果、適合對象、功能、課程模組與流程步驟若有
3 個以上平行項目，預設一項一圖。只有這些項目共同描述同一個連續場景，或拆開會破壞理解時，
才使用一張整合圖。流程型內容必須同時評估「一張整合總覽」與「每一步各一張面板」，再依
HTML 閱讀節奏選擇。

圖片角色只使用下列語意：

- `placement_role`：`hero-visual`、`content-card`、`supporting-visual`、`step-panel`、
  `section-bridge`。
- `html_relationship`：`full-bleed`、`image-above-copy`、`image-beside-copy`、
  `image-is-card`、`background-layer`。
- `text_ownership`：`html`、`baked-in-image`、`mixed`。
- `mobile_behavior`：`scale`、`crop`、`horizontal-scroll`、`vertical-stack`。

比例依功能決定：Hero 通常 16:9；痛點常用 1:1 或 4:5；成果通常 1:1；流程總覽通常 16:9；
內容或知識圖卡常用 1:1 或 4:5。這是建議，不是強制套版。

### 2.1 整頁覆蓋稽核

確認總張數前逐區檢查：

1. 是否出現兩個以上連續純文字區塊，造成視覺節奏中斷。
2. 三個以上平行項目是否具有足夠的視覺辨識。
3. 每張圖片是否都有明確的 `placement_role` 與 `html_relationship`。
4. 桌機與手機是否都有可執行的 `mobile_behavior`。
5. 圖片是否承擔資訊理解、辨識或轉換功能，而非裝飾。

把稽核結果與視覺密度寫入 `landing-page-image-counts.md`。Prompt 中的示例數量只能說明格式，
不得作為本次圖片總數或固定配置答案。

結尾固定詢問使用者是否要增加／減少數量、調整比例、調整文字量，或回覆「OK」。只有得到
明確確認後，才進入 Phase 3。

## Phase 3｜風格、圖面示意、Prompt 與正式生圖

Phase 1 的結構確認與 Phase 2 的數量確認，承接了輪播圖卡的文本／範圍確認；後段則**比照
輪播圖卡**，先用一張圖面示意驗證視覺語彙，再產生整套圖片。絕不可先寫完 Prompt 就直接整批生圖。

### 3.1 風格選擇（必要互動）

先告知已確認的總圖片數量，再只問使用者選哪一種方式：

1. **從 Card Style Library 挑選**：執行 `scripts/recommend_styles.py`，提出 5 個合適風格，
   每個附推薦理由與可檢視預覽圖；使用者選定一個編號後才鎖定 DNA。
2. **描述想要的風格**：請使用者說明色調、構圖、情緒、字體或媒材偏好；收到後直接以該偏好
   鎖定 DNA，不強迫第二次多方案選擇。
3. **由設計師提案**：以同一個已確認的最高優先視覺錨點，準備「勇敢先驅／保守穩重／革命性」
   三組最大差異化方向；差異只能來自色彩、光感、媒材和構圖表現，不能換掉原文依據或主視覺。

選定風格庫編號後，必須先依 `../visual-dna.md` 寫入完整的 `style.library_record`，將來源
`prompt` 原樣寫入 `style.reference_prompt`，再以
`scripts/validate_visual_dna.py --library <風格庫>/styles.yaml visual-dna.yaml` 驗證。只有 PASS
才可產生圖面示意。不得以「日本現代數位產業」等泛化描述取代使用者選定的 Style Library DNA，
也不得用「日系」當成在圖片中自動生成日文或抽象科技符號的理由。

### 3.2 首張圖面示意與 Prompt 確認（必要互動）

選擇 Phase 1 最高優先的區塊作為圖面示意：有 Hero 時優先 Hero；沒有 Hero 時選第一名。

- 路徑 1 或 2：交給 `image-generator` 產出 **1 張**圖面示意，並附該張完整結構化 Prompt。
- 路徑 3：交給 `image-generator` 產出 **3 張**最大差異化的圖面示意，每張各附完整結構化 Prompt；
  使用者選定一張後才鎖定最終 DNA。

所有示意圖都只是風格、字體保護、圖文關係與具體視覺錨點的驗證，不是整套正式交付。示意一律
存入 `100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`，使用者明確確認前
不得進入全套 Prompt，也不得生成其他分區圖片。正式生成時一律重生示意對應圖，不能將示意直接
納入正式成品；最終圖驗收後，除非使用者要求保留，清除 drafts 的示意圖。

**示意圖與正式圖使用完全同一條 Style Library DNA 路徑**：每一張示意圖都必須先通過
`validate_visual_dna.py`，並在對 `image-generator` 的交棒中攜帶
「固定 Visual DNA 前綴／本張內容與佈局／固定風格與否定後綴」三段式 Prompt Stack。前綴要逐字
使用 `style.reference_prompt`，後綴要逐字帶入來源 `chars`、`forbidden` 與語言映射；不得只在
`visual-dna.yaml` 存檔、卻沒有實際交給生圖端。

### 3.3 全套 Prompt 確認（必要互動）

依已確認的數量、比例與 DNA，一次提出所有圖片的結構化 Prompt，逐張獨立 codeblock 包住。
每張的「生圖交棒 Prompt Stack」都要完整重複同一份固定前綴與後綴；只允許中段的原文依據、
具體視覺錨點、核准文字、比例與構圖改變。不得用「同上 DNA」縮寫，避免第 2 張後風格漂移。
全套指令前固定先輸出下列一行，其中 `N` 替換為本次已確認的總圖片數：

```text
使用以下指令產生圖卡，共 N 張輪播圖卡 output by slide by slide format
```

使用者可只要求修改某一張；修改後應回送最新的全套版本供總確認。未得到明確確認前，不得正式
生成任何一張。

### 3.4 正式生成與驗收

只有 `結構與優先順序`、`圖片數量`、`風格與圖面示意`、`全套 Prompt` 全部為 `confirmed`，且
`scripts/validate_landing_page_approvals.py` 通過時，才把已確認的完整 Prompt 交給 `image-generator`
逐張生成全部圖片。每張回傳實際檔案路徑與
像素尺寸，並驗證尺寸比例、文字可讀性、圖內文字白名單、具體視覺錨點、共用 DNA 與元素減法。
不合格時只重生該張；不得裁切、拉伸或靜默交付。

## 每張 Prompt 的輸出格式

每張圖片使用獨立 codeblock，並採用下列六段結構。區塊功能名稱只供設計思考，不得出現在
圖面文字中。

```markdown
## 【區塊 X：{區塊名稱} - 圖 {n}/{total}】

### 0. 設計定位（Design Positioning）
- 區塊功能：{內部閱讀角色}
- 情緒推進任務：{觀看後應產生的反應}
- 原文依據：{原文概念、動作、物件或成果}
- 具體視覺錨點：{唯一主要的人物動作、物件、場景、成果或流程}
- 與 CTA 的關係：{如何輔助閱讀引導}
- 在區塊內的相對位置：{順序與功能差異}
- placement_role：{hero-visual／content-card／supporting-visual／step-panel／section-bridge}
- html_relationship：{full-bleed／image-above-copy／image-beside-copy／image-is-card／background-layer}
- text_ownership：{html／baked-in-image／mixed}
- mobile_behavior：{scale／crop／horizontal-scroll／vertical-stack}

### 1. 文本內容（Text Content）
- 核心訊息：{僅供設計判斷，不直接上圖}
- 主標題：{台灣繁體中文短標題}
- 輔助短句：{不需要時明填「不使用」}
- 結構文字：{僅流程、比較、清單使用；其餘填「不使用」}
- 氛圍裝飾文字（Ashirai）：{預設「不使用」；需要時最多一組日文短詞}
- 文字排版要求：{層級、位置、大小對比、容器與閱讀順序}

### 2. 色彩計畫（Color Palette）
- 背景特徵：{低干擾場景或純色背景＋有意識留白}
- 主色／重點強調色／文字色方案／光感方向：{與共用 DNA 一致}

### 3. 字體特徵（Typography）
- 主標題字體：{易讀的日系 Gothic、特粗黑體、粗圓體等}
- 輔助文字字體／裝飾字體：{不使用時明填「不使用」}
- 整體印象：{現代數位感、專業、溫暖等}

### 4. 佈局與構圖（Layout & Composition）
- 主體物件：{唯一主要視覺錨點，不是抽象符號}
- 語意對應：{完成遮字測試的句子}
- 場景脈絡／文字容器／視覺焦點／構圖策略／留白策略：{具體描述}
- 裝飾元素：{預設「不使用」；必要時最多 1–2 種小面積輔助}

### 5. 規格與風格（Specs & Style）
- 尺寸比例：{16:9／1:1／4:5}
- 設計語彙／質感描述：{從 visual-dna.yaml 的 style.visual_grammar 與 style.library_record 取用，不自行泛化}
- 排除項目：no abstract filler, no meaningless symbols, no floating geometric objects,
  no random arrows, no decorative fake UI, no dense text, no repeated message, no random text,
  no lorem ipsum, no English labels, no logo, no signature, no hashtag, no price, no discount code

### 6. 生圖交棒 Prompt Stack（Generation Handoff，必填）
- 固定 Visual DNA 前綴：{逐字帶入 style.reference_prompt，並明列 palette、typography、composition、person 與文字容器；不得摘要}
- 本張內容與佈局：{本張唯一具體視覺錨點、已確認文字白名單、比例、閱讀停留點與構圖}
- 固定風格與否定後綴：{逐字帶入 style.library_record.chars、forbidden、language.forbidden 對應否定提示與跨張禁項}
```

寫 Prompt 前必做遮字測試與減法檢查：刪掉不影響理解的文字或裝飾就不要寫入。所有實際圖片文字
必須是台灣繁體中文；除非明確指定，禁止英文點綴字。日文只可作已確認的單組 Ashirai，不可取代
中文主文案，也不可同時混用中文、英文、日文三種文字。

## 交棒與驗收

`image-generator` 接收已確認的 `visual-dna.yaml`、`validate_visual_dna.py` 的 PASS、每張完整
Prompt Stack、目標比例、輸出檔名與路徑。每張 Prompt Stack 都必須實際帶入
`style.reference_prompt` 與 `style.library_record.chars`，不可只交出 YAML 檔案路徑。
HTML 組版不是本 placement 的工作。正式圖完成後，接續**第四週**的
`landing-page-html` 版位（見 `landing-page-html.md`）：把 `[IMG-Hero]`、`[IMG-Pain-01]` 等站位符
ID、對應圖檔路徑、比例、四個版位角色欄位、`briefs/landing-page-image-counts.md` 與
`visual-dna.yaml` 一併帶過去，
合併原始文案輸出分段 CMS HTML。若使用者要的是從訪談開始的全新銷售頁（含撰寫文案），
才交棒全域 `landing-page` skill 的引導模式。

交付前確認：所有圖只取材自原文、每張只有一個核心訊息、主視覺可通過遮字測試、文字受保護、
比例正確、共用 DNA 一致，且沒有未確認的促銷資訊、假文字或無關裝飾。

## Agent execution notes

- **Shared steps**：文案入口、三階段確認、A／B／C 風格選擇、圖面示意、全套 Prompt、正式生圖與驗收。
- **Codex adapter**：使用可用的原生圖片工具呈現風格庫預覽與圖面示意；無法內嵌時提供絕對檔案路徑。
- **Claude adapter**：以原生圖片工具或檔案預覽呈現同一批風格庫預覽與圖面示意。
- **AntiGravity adapter**：以原生圖片工具或檔案預覽呈現同一批風格庫預覽與圖面示意。
- **Fallback**：任一 Agent 無法顯示預覽時，提供預覽與示意圖的絕對路徑，維持相同確認順序；
  無法生圖時停在已確認的 Prompt，不改用未核准的 provider。
- **Verification**：三個 Agent 都必須保留四項確認狀態、在示意與正式生圖前執行
  `validate_visual_dna.py`、回傳圖片像素尺寸，並依相同驗收條件交付。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PLACEMENTS_LANDING_PAGE_MD_A1A1ED9027

# visual-prompt-kit/references/prompts/high-density-knowledge-card-prompts.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/prompts/high-density-knowledge-card-prompts.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/prompts/high-density-knowledge-card-prompts.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PROMPTS_HIGH_DENSITY_KNOWLEDGE_CARD_PROMPTS_MD_375D97A5F6'
# 9:16 高密度知識圖卡風格 Prompt

## 手寫混搭數位

```text
請使用「手寫混搭數位」的風格設計知識圖卡。主標題使用精確的粗黑體中文，旁邊或下方搭配手寫感的英文短語作為氛圍裝飾。手寫字可以稍微傾斜或不規則排列，與工整的黑體形成溫度上的對比。背景保持簡潔（深色或淺色皆可），讓手寫與數位的混搭成為視覺焦點。圖卡比例為 9:16 直式。
```

## 日系極簡線稿插畫

```text
請使用「日系極簡線稿插畫」的風格設計知識圖卡。以帶有紙張纖維、鉛筆掃描感與些微灰階顆粒的米白色背景作為基底，搭配細線手繪建築空間、店內陳列、家具與器物等生活場景插畫，並保留大量留白，整體色彩以黑、灰、米白的低彩度單色系配色邏輯為主。文字風格為纖細、帶有人文書籍氣質的日系明體與簡潔無襯線字，整體字重偏輕。請根據內容的重要程度建立清楚的文字層級。重要資訊、關鍵字、數字、步驟名稱或核心結論，使用明顯較粗的黑體字重標示；一般說明文字則維持纖細字重，形成自然的粗細對比。粗體只用於真正需要讀者第一眼注意到的資訊，不要過度使用。每個段落原則上只挑選 1–2 個重點，讓粗體自然分散在整個版面中，避免整句、整段或大量文字全部加粗。判斷粗體時，優先考慮：核心概念、關鍵動作、重要數字、步驟關鍵字、可獨立成立的結論，以及希望讀者快速掃讀時能抓住的資訊。搭配深灰線條、大面積淺色留白，以及「纖細正文 × 粗體重點」的字重差異建立資訊層級，讓讀者即使快速掃過圖卡，也能掌握主要內容。整體風格參考日本獨立出版物、文具店品牌視覺、生活雜誌、建築速寫與鉛筆線稿插畫，呈現出安靜、質樸、細膩、文藝、懷舊且帶有手作溫度的視覺感受。圖卡比例為 9:16 直式。
```
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_PROMPTS_HIGH_DENSITY_KNOWLEDGE_CARD_PROMPTS_MD_375D97A5F6

# visual-prompt-kit/references/styles/japanese-modern.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/styles/japanese-modern.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/references/styles/japanese-modern.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLES_JAPANESE_MODERN_MD_C8BC436093'
# Style：日系現代（Japanese Modern）

```yaml
visual_grammar: japanese-modern
primary_language: zh-TW
accent_language: en
forbidden_languages: [ja]
```

參考日本當代數位產業、線上教育與 3C 科技類的視覺特徵：YouTube 縮圖、專業線上課程
封面、知識型創作者封面、科技產品 Banner。

## 視覺語彙

- 極致易讀性、專業美感、高品質光影
- 明確視覺焦點、克制的裝飾文字
- 現代黑體（Gothic）排版，善用色塊疊加、幾何分割、漸層與留白
- 日本特有的「整潔感」，同時具備強烈的「標題感」與視覺張力

## 語言系統

畫面文字語言層級：

1. **主標題 / 副標題**：台灣繁體中文
2. **Ashirai / 裝飾性文字**：英文
3. **禁止日文裝飾字**

「Ashirai（あしらい）」指的是**裝飾性點綴**這個設計功能，不是語言。日本設計本來就
大量使用英文當裝飾層，中文主體 × 英文點綴是成立的組合。

禁止項包含但不限於：日文短句、日文標籤、日文貼紙、日文側邊字、日文註解、
日文手寫字、日文徽章。除非使用者明確指定，畫面中不得同時出現中文、英文、日文三種語言。

### 為什麼是英文

生圖模型渲染日文假名與漢字的錯字率遠高於英文。系列圖卡一次十張時，這個差異會被放大十倍。

### 要日文點綴時

不要複製這份檔案。把 `visual-dna.yaml` 的 `language.accent` 改成 `ja`、
`language.forbidden` 改成 `[en]` 即可；視覺語彙完全不變。

## 裝飾字體方向

英文手寫體、細襯線、或全大寫細字加大 letter-spacing。僅用於少量 Ashirai，
不可大面積使用。手寫感英文可稍微傾斜或不規則排列，但不得干擾中文主標題。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_REFERENCES_STYLES_JAPANESE_MODERN_MD_C8BC436093

# visual-prompt-kit/scripts/add_style.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/add_style.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/add_style.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_ADD_STYLE_PY_2961B03564'
#!/usr/bin/env python3
"""Merge one extracted style into the local card-style-library styles.yaml.

Appends the new entry as raw text formatted to match the file's existing
hand-curated block style, instead of round-tripping the whole file through a
YAML dumper — that would risk reformatting the other 100+ entries. See
references/style-extraction.md for the interactive workflow that produces
the arguments to this script.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

DEFAULT_DIRS = [
    os.environ.get("VISUAL_STYLE_LIBRARY", ""),
    "~/.codex/memories/../knowledge/card-style-library",
]


def resolve_library(explicit: str | None) -> Path:
    cands = [explicit] if explicit else DEFAULT_DIRS
    for c in cands:
        if not c:
            continue
        p = Path(c).expanduser().resolve()
        if p.is_file():
            p = p.parent
        if (p / "styles.yaml").is_file():
            return p
    tried = ", ".join(str(Path(c).expanduser().resolve()) for c in cands if c) or "(none)"
    sys.exit(
        f"style library not found. tried: {tried}\n"
        "pass --library <dir containing styles.yaml>, or set VISUAL_STYLE_LIBRARY."
    )


def yaml_str(s: str) -> str:
    """Double-quoted YAML scalar. JSON string quoting is a valid subset of YAML."""
    return json.dumps(s, ensure_ascii=False)


def yaml_flow_list(items: list[str]) -> str:
    return "[" + ", ".join(items) + "]"


def load(text: str) -> tuple[dict, list[dict]]:
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML required. install it, or run with an interpreter that has it.")
    data = yaml.safe_load(text)
    meta = data.get("meta") if isinstance(data, dict) else None
    styles = data.get("styles") if isinstance(data, dict) else None
    if not styles:
        sys.exit("no 'styles' list found in styles.yaml")
    return meta or {}, styles


def regenerate_styles_md(lib: Path, yaml_text: str) -> Path:
    """styles.md is the Obsidian-browsable mirror of styles.yaml (identical content).

    Obsidian's file explorer hides .yaml files, so the library keeps an
    auto-generated .md wrapper next to it. Regenerated on every write here;
    never edited by hand.
    """
    md = (
        "# card-style-library styles.yaml 對照版\n\n"
        "本檔由 `styles.yaml` 自動生成，內容與其完全一致，僅供 Obsidian 瀏覽與搜尋。\n"
        "**不要直接編輯本檔**——修改一律進 `styles.yaml`（新增風格用 visual-prompt-kit 的\n"
        "`add_style.py`，它寫入後會自動重新生成本檔）。\n\n"
        "```yaml\n" + yaml_text.rstrip("\n") + "\n```\n"
    )
    out = lib / "styles.md"
    out.write_text(md, encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--library")
    ap.add_argument("--image", required=True, help="reference image the style was extracted from")
    ap.add_argument("--name-zh", required=True)
    ap.add_argument("--name-en", default="")
    ap.add_argument("--name-ja", default="")
    ap.add_argument("--category", required=True, help="must match an existing meta.categories entry")
    ap.add_argument("--scenes", required=True, help="comma separated, from meta.scenes")
    ap.add_argument("--desc", required=True)
    ap.add_argument("--chars", required=True, help="comma separated tags, library convention is 4")
    ap.add_argument("--prompt", required=True, help="the filled extraction template, as one prompt string")
    ap.add_argument("--origin", default="自訂", help="default 自訂 marks it apart from course-sourced entries")
    ap.add_argument("--extracted-from", default="", help="short provenance note, e.g. source filename")
    ap.add_argument("--id", type=int, help="override the auto-assigned id (default: max existing id + 1)")
    ap.add_argument("--allow-new-category", action="store_true")
    ap.add_argument("--allow-new-scene", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the entry and preview path, write nothing")
    a = ap.parse_args()

    lib = resolve_library(a.library)
    yaml_path = lib / "styles.yaml"
    text = yaml_path.read_text(encoding="utf-8")
    meta, styles = load(text)

    categories = meta.get("categories") or []
    if not a.allow_new_category and a.category not in categories:
        sys.exit(
            f"category {a.category!r} not in library categories: {categories}\n"
            "pass --allow-new-category to add a new one."
        )

    scenes_allowed = meta.get("scenes") or []
    scenes = [s.strip() for s in a.scenes.split(",") if s.strip()]
    if not scenes:
        sys.exit("need at least 1 --scenes tag.")
    if not a.allow_new_scene:
        bad = [s for s in scenes if s not in scenes_allowed]
        if bad:
            sys.exit(
                f"scenes {bad} not in library scenes: {scenes_allowed}\n"
                "pass --allow-new-scene to add new ones."
            )

    chars = [c.strip() for c in a.chars.split(",") if c.strip()]
    if len(chars) < 2:
        sys.exit("need at least 2 --chars tags (library convention is 4).")
    if len(chars) != 4:
        print(f"note: library convention is 4 chars tags, got {len(chars)}.", file=sys.stderr)

    existing_ids = {int(s["id"]) for s in styles}
    new_id = a.id if a.id is not None else (max(existing_ids, default=0) + 1)
    if new_id in existing_ids:
        sys.exit(f"id {new_id} already exists in the library.")
    dup = next((s for s in styles if s.get("name_zh") == a.name_zh), None)
    if dup:
        print(f"warning: name_zh {a.name_zh!r} already used by id {dup['id']}.", file=sys.stderr)

    src = Path(a.image).expanduser().resolve()
    if not src.is_file():
        sys.exit(f"image not found: {src}")

    preview_rel = f"previews/{new_id:03d}.jpg"
    preview_abs = lib / preview_rel

    lines = [f"  - id: {new_id}"]
    lines.append(f"    name_zh: {yaml_str(a.name_zh)}")
    if a.name_ja:
        lines.append(f"    name_ja: {yaml_str(a.name_ja)}")
    if a.name_en:
        lines.append(f"    name_en: {yaml_str(a.name_en)}")
    lines.append(f"    category: {yaml_str(a.category)}")
    lines.append(f"    origin: {yaml_str(a.origin)}")
    lines.append(f"    scenes: {yaml_flow_list(scenes)}")
    lines.append(f"    desc: {yaml_str(a.desc)}")
    lines.append(f"    chars: {yaml_flow_list(chars)}")
    lines.append("    prompt_mode: custom")
    lines.append(f"    preview: {preview_rel}")
    lines.append(f"    prompt: {yaml_str(a.prompt)}")
    if a.extracted_from:
        lines.append(f"    extracted_from: {yaml_str(a.extracted_from)}")
    lines.append(f"    captured_at: {date.today().isoformat()}")
    entry_text = "\n".join(lines) + "\n"

    print(entry_text)
    print(f"preview -> {preview_abs}")

    if a.dry_run:
        print("\n(dry run; nothing written)")
        return

    try:
        from PIL import Image
    except ImportError:
        sys.exit("Pillow required to normalize the preview image. install it, or drop --dry-run.")

    img = Image.open(src).convert("RGB")
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((800, 800), Image.LANCZOS)
    preview_abs.parent.mkdir(parents=True, exist_ok=True)
    img.save(preview_abs, "JPEG", quality=92)
    if preview_abs.read_bytes()[:2] != b"\xff\xd8":
        sys.exit("preview write failed JPEG magic byte check")

    new_count = len(styles) + 1
    new_text = text.rstrip("\n") + "\n" + entry_text
    new_text = re.sub(r"(?m)^(  count: )\d+$", rf"\g<1>{new_count}", new_text, count=1)

    try:
        import yaml
        yaml.safe_load(new_text)  # round-trip sanity check before committing to disk
    except Exception as e:
        sys.exit(f"refusing to write: appended file failed to parse as YAML: {e}")

    yaml_path.write_text(new_text, encoding="utf-8")
    md_path = regenerate_styles_md(lib, new_text)
    print(f"\nwrote id {new_id} to {yaml_path}, count now {new_count}.")
    print(f"regenerated Obsidian mirror doc: {md_path}")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_ADD_STYLE_PY_2961B03564
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/add_style.py"

# visual-prompt-kit/scripts/infographic_advice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_advice.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_advice.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_ADVICE_PY_91B0563920'
"""資訊圖規格的提醒：結構合格、但多半是漏寫或寫錯的地方。只提醒，不擋。

validate_infographic.py 每次驗規格都會呼叫；確定錯的（缺來源、對比不足、超量…）在 validate_infographic.py 直接擋。
"""
import re
import subprocess
import unicodedata

KNOWN_KEYS = {
    "規格": {"schema", "canvas", "mode", "alt_text", "style_ref", "palette", "font_family", "text_scale", "brief",
             "sources", "datasets", "sections", "source_note"},
    "canvas": {"width", "height"},
    "palette": {"text", "background"},
    "brief": {"audience", "purpose", "key_message", "surface"},
    "source_note": {"text", "zone"},
    "source": {"id", "title", "short", "locator", "as_of"},
    "dataset": {"id", "source_id", "unit", "values", "as_of", "sample"},
    "values": {"label", "value"},
    "section": {"id", "relation", "layout", "text", "items", "zone", "dataset_id", "source_ids", "number_note", "visual"},
    "zone": {"x", "y", "width", "height"},
}
PLACEHOLDER = re.compile(r"(?<!期)待補(?![助習課償位])|待填(?!寫)|(?:^|[：:\s（(])待確認(?=$|[\s）)，。])|(?<![A-Za-z])(?:TBD|TODO|X{3,})(?![A-Za-z])"
                         r"|lorem ipsum|｛[^｝]*｝|\{\{|\[[^\]]*(?:標題|文字|來源)[^\]]*\]", re.I)
NUMBER = re.compile(r"(?<![A-Za-z\d.])(?<![A-Za-z]-)(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?!\d)")
COUNTER = re.compile(r"\s*(?:個|種|步|項|點|招|關|大|堂|節|張|頁|章|題|段|格|欄|類|件|句|行|層|組|階段)")
UNITS = set("kg g mg t km m cm mm ml mL l L kW kWh W V A Hz kHz MHz GHz hr h min s ms KB MB GB TB px pt fps dB kcal cal hPa kPa mol ppm bps Mbps Gbps".split())
NAMES = re.compile(r"(?<!\d)(?:7-11|24\s*小時|(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?)(?!\d)"      # 店名、全天、時刻
                   r"|(?<![A-Za-z])(?!(?:NT|US|USD|TWD|JPY|EUR)\b)[A-Za-z]*[A-Z][A-Za-z]*\s\d{1,4}(?![\d.,%]|\s*[%萬億])")      # iPhone 17、PISA 2025
SCALES = {"千": 1e3, "萬": 1e4, "億": 1e8}
SPELLED = re.compile(r"百分之([零一二三四五六七八九十百]+)|([一二三四五六七八九])成([一二三四五六七八九])?(?![不分為形果立員長功績])")
DIGITS = {letter: value for value, letter in enumerate("零一二三四五六七八九")}


def _spelled(match):
    if match[2]:
        return DIGITS[match[2]] * 10 + DIGITS.get(match[3], 0)
    tens, ten, ones = match[1].partition("十")
    return 100 if "百" in match[1] else (DIGITS.get(tens, 1) * 10 if ten else 0) + DIGITS.get(ones if ten else tens, 0)


def _numbers(text):
    """文字裡像資料的數字：(原文, 可能代表的數值)。1.2 萬同時算 1.2 和 12000，不分正負；第 3、3 個步驟、A4、5G、5W1H、a²、12:30 不算。"""
    text = NAMES.sub(" ", unicodedata.normalize("NFKC", re.sub("[⁰¹²³⁴-⁹₀-₉]", " ", text)))
    for match in NUMBER.finditer(text):
        value, rest = float(match.group().replace(",", "")), text[match.end():]
        letters = re.match("[A-Za-z]+\\d*", rest)          # 5W1H 的 W 不是瓦
        if (letters and letters.group() not in UNITS) or text[:match.start()].rstrip().endswith("第") or (value <= 20 and COUNTER.match(rest)):
            continue
        yield match.group(), {value, value * SCALES.get(rest.lstrip()[:1], 1)}
    for match in SPELLED.finditer(text):
        yield match.group(), {float(_spelled(match))}


def _check_keys(spec):
    def scan(kind, value, where):
        if isinstance(value, dict):
            unknown = sorted(str(key) for key in set(value) - KNOWN_KEYS[kind])
            if unknown:
                yield f"{where} 有不認得的欄位 {'、'.join(unknown)}，內容不會出現在圖上；是不是打錯字"
    yield from scan("規格", spec, "規格最外層")
    for kind in ("canvas", "palette", "brief", "source_note"):
        yield from scan(kind, spec.get(kind), kind)
    for source in spec.get("sources", []):
        yield from scan("source", source, f"來源 {source['id']}")
    for dataset in spec.get("datasets", []):
        yield from scan("dataset", dataset, f"數據 {dataset['id']}")
        for record in dataset["values"]:
            yield from scan("values", record, f"數據 {dataset['id']} 的「{record['label']}」")
    for section in spec["sections"]:
        yield from scan("section", section, f"區塊 {section['id']}")
        yield from scan("zone", section["zone"], f"區塊 {section['id']} 的 zone")


def _values_in(*texts):
    return {value for text in texts if text not in (None, "") for _, values in _numbers(str(text)) for value in values}


def _check_numbers(spec):
    datasets, sources = spec.get("datasets", []), spec.get("sources", [])
    data = {abs(float(record["value"])) for dataset in datasets for record in dataset["values"]}
    known = data | _values_in(*[record["label"] for dataset in datasets for record in dataset["values"]],
                              *[item.get("as_of") for item in (*datasets, *sources)])
    shown = known | _values_in(*[source.get(key) for source in sources for key in ("title", "short", "locator")],
                               (spec.get("source_note") or {}).get("text"), *spec["canvas"].values())
    for section in spec["sections"]:
        found = [pair for text in [section["text"], *(section.get("items") or [])] for pair in _numbers(text)]
        shown |= {value for _, values in found for value in values}
        loose = [raw for raw, values in found if not values & known]
        if loose and not section.get("number_note") and (section.get("dataset_id") or not section.get("source_ids")):
            yield (f"區塊 {section['id']} 的數字 {'、'.join(dict.fromkeys(loose))} 不在任何 dataset：補進 datasets（或寫 source_ids 指到來源）；"
                   "是算出來的就核對一次，是公式或舉例就寫 number_note 說明")
    alt = list(_numbers(spec["alt_text"]))
    odd = [raw for raw, values in alt if not values & shown]
    if odd:
        yield f"alt_text 的數字 {'、'.join(dict.fromkeys(odd))} 和圖上的資料對不起來"
    elif data and not any(values & data for _, values in alt):
        yield "alt_text 沒有寫到任何一個資料數值，看不到圖的人不知道重點數字"


def _overlapping(spec):
    boxes = [(section["id"], section["zone"]) for section in spec["sections"]]
    note = spec.get("source_note")
    if isinstance(note, dict):
        boxes.append(("source_note", note["zone"]))
    for index, (one, a) in enumerate(boxes):
        for two, b in boxes[index + 1:]:
            across = min(a["x"] + a["width"], b["x"] + b["width"]) - max(a["x"], b["x"])
            down = min(a["y"] + a["height"], b["y"] + b["height"]) - max(a["y"], b["y"])
            if across > 1 and down > 1:
                yield f"區塊 {one} 和 {two} 的 zone 重疊 {across:g}×{down:g}px"


def _check_dna(spec, dna):
    if not isinstance(dna, dict):
        yield "style_ref 指的檔案不是 visual DNA 的格式，沒有核對比例與配色"
        return
    composition, palette = dna.get("composition"), dna.get("palette")
    ratio = re.fullmatch(r"\s*(\d+)\s*:\s*(\d+)\s*", str(composition.get("aspect_ratio"))) if isinstance(composition, dict) else None
    if ratio and int(ratio[1]) and int(ratio[2]):
        width, height = spec["canvas"]["width"], spec["canvas"]["height"]
        wanted = int(ratio[1]) / int(ratio[2])
        if abs(width / height / wanted - 1) > 0.01:
            yield f"畫布 {width}x{height} 不是 visual DNA 寫的 {ratio[1]}:{ratio[2]}；換比例要重新規劃分區，並更新其中一邊"
    for ours, theirs in (("text", "text_primary"), ("background", "background")):
        value = str(palette.get(theirs, "")).strip().lstrip("#") if isinstance(palette, dict) else ""
        if re.fullmatch("[0-9A-Fa-f]{6}", value) and value.upper() != str(spec["palette"][ours]).upper():
            yield f"palette.{ours} 是 {spec['palette'][ours]}，visual DNA 的 {theirs} 是 {value}"


def spec_warnings(spec, dna=None):
    """spec 已通過 validate_spec。"""
    warnings = list(_check_keys(spec))
    if not isinstance(spec.get("brief"), dict) or not all(str(spec["brief"].get(key) or "").strip() for key in KNOWN_KEYS["brief"]):
        warnings.append("brief 沒寫齊受眾、目的、主訊息與發布位置（audience、purpose、key_message、surface），請使用者確認內容時沒有依據")
    if len(re.sub(r"\s+", "", spec["alt_text"])) < 10:
        warnings.append("alt_text 太短，要讓看不到圖的人知道主題、順序或數值與結論")
    used = {section.get("dataset_id") for section in spec["sections"]}
    sources = {source["id"]: source for source in spec.get("sources", [])}
    texts = [("alt_text", spec["alt_text"])]
    texts += [("brief", value) for value in spec["brief"].values()] if isinstance(spec.get("brief"), dict) else []
    texts += [(f"來源 {key}", source[field]) for key, source in sources.items() for field in ("title", "locator")]
    texts += [(f"區塊 {s['id']}", text) for s in spec["sections"] for text in [s["text"], *(s.get("items") or [])]]
    marks = [(where, PLACEHOLDER.search(str(text).strip())) for where, text in texts]
    warnings += dict.fromkeys(f"{where} 還留著沒填完的字：{mark.group().strip()}" for where, mark in marks if mark)
    for dataset in spec.get("datasets", []):
        labels = [str(record["label"]) for record in dataset["values"]]
        if dataset["id"] not in used:
            warnings.append(f"數據 {dataset['id']} 沒有任何區塊用到，不會出現在圖上")
        elif not (dataset.get("as_of") or sources[dataset["source_id"]].get("as_of")):
            warnings.append(f"數據 {dataset['id']} 沒有 as_of（資料日期或期間）；不會變動的寫「固定」")
        if len(set(labels)) != len(labels):
            warnings.append(f"數據 {dataset['id']} 有重複的標籤，讀者分不出是哪一筆")
    if any(dataset["id"] in used for dataset in spec.get("datasets", [])) and not spec.get("source_note"):
        warnings.append("圖上看不到資料來源；加 source_note（會畫出「資料來源：…」）")
    warnings += _check_numbers(spec)
    warnings += _overlapping(spec)
    warnings += _check_dna(spec, dna)
    return warnings


def _listed(*arguments):
    try:
        done = subprocess.run(["fc-list", *arguments], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.splitlines() if done.returncode == 0 else None


def font_gaps(family, text):
    """(這個字型沒有的字, 其中整台電腦都沒有、會變成方框的字, 其中只有 macOS 的方框字型 LastResort 有的字)；沒有 fontconfig 時回傳 None。"""
    lines = _listed(":family=" + re.sub(r"([\\\-:,=])", r"\\\1", family), "--format=%{charset}\n")
    if not lines:
        return None
    covered = []
    for span in {span for line in lines for span in line.split()}:
        low, _, high = span.partition("-")
        covered.append((int(low, 16), int(high or low, 16)))
    needed = sorted({ch for ch in text if not ch.isspace() and unicodedata.category(ch) not in {"Cf", "Mn", "Cc"}})
    lacking = [ch for ch in needed if not any(low <= ord(ch) <= high for low, high in covered)]
    owners = {ch: _listed(f":charset={ord(ch):x}", "--format=%{family}\n") for ch in lacking[:40]}
    nowhere = [ch for ch, names in owners.items() if names == []]
    boxed = [ch for ch, names in owners.items() if names and all("lastresort" in name.replace(" ", "").casefold() for name in names)]
    return "".join(lacking), "".join(nowhere), "".join(boxed)
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_ADVICE_PY_91B0563920

# visual-prompt-kit/scripts/infographic_hints.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_hints.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_hints.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_HINTS_PY_3F81BE2B18'
"""資訊圖的「請人看一眼」檢查：字被蓋到、疊字、模糊、表情符號不見、倒字。

這裡的每一項都是推測，真人的設計常常剛好長這樣（刪除線、圈選、外框、光暈、斜放），所以只回傳提醒。
infographic_render_audit 的擋項定案之後才呼叫 hints()，這裡沒有任何方法能擋下成品；要新增拿不準的檢查，也加在這裡。
"""
import math
import unicodedata

SAME = 24            # 三個顏色頻道都差不到這麼多，眼睛看就是同一個顏色
COVERED = 0.05       # 一個字該有筆畫的邊緣像素，這麼多不見了就提醒
BLURRED = 0.07       # 模糊半徑是字級的這麼多倍就提醒
STACKED = 0.03       # 兩段字的墨色疊到這麼多（單位：較小那段字級的平方，約四分之一個字）就提醒
APART = 0.25         # 同一句字的兩份離這麼多倍字級以上，就不是陰影或立體字
SEEN = 0.75          # 表情符號該有的像素，看得到的不到這麼多就請人看
FAINT = 12           # 表情符號常常是淺色，和底差這麼多就算看得到
ENOUGH = 64          # 字級大過這個就抽樣到這個大小再量，大字才不會拖慢

# 接在量測頁後面跑：每段字的描邊（outline、edge）、墨色範圍（ink）、斜不斜（slanted）、外框比墨色大很多的（loose：斜的、直排的）、傾斜角度（lean）、表情符號（signs）、沒有字型的字（tofu）、和後面各段字疊到的墨色面積（over）
MEASURE_MORE = r"""
function measureMore(runs, nodes) {
  const pad = (wide, high) => {
    const canvas = document.createElement("canvas");
    [canvas.width, canvas.height] = [wide, high];
    return canvas.getContext("2d", {willReadFrequently: true});
  };
  const small = pad(96, 96), region = pad(240, 240), memo = new Map(), pieces = [];
  const picture = (letter, font) => {                               // 單獨畫一個字的點陣圖
    const key = font + "|" + letter;
    if (!memo.has(key)) {
      small.font = font;
      small.clearRect(0, 0, 96, 96);
      small.fillText(letter, 16, 70);
      const data = small.getImageData(0, 0, 96, 96).data, dots = [];
      for (let n = 3; n < data.length; n += 4) if (data[n] > 128) dots.push(n);
      memo.set(key, dots.join() + "|" + small.measureText(letter).width);
    }
    return memo.get(key);
  };
  const segments = new Intl.Segmenter("zh", {granularity: "grapheme"});      // 家庭、旗子這類表情符號由好幾個字碼組成
  const tidy = text => text.replace(/[ \t\r\n]+/g, " ").replace(/^ /, "");
  runs.forEach((run, number) => {
    const node = nodes[number], host = node.parentElement, css = getComputedStyle(host), m = host.getScreenCTM();
    const family = `${css.fontStyle} ${css.fontWeight} 64px ${css.fontFamily}`, font = `${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`;
    run.outline = host.getAttribute("data-outline");                // 只看自己：沒有描邊的 tspan 不沾外層的光
    run.zoom = run.size / parseFloat(css.fontSize);
    run.bold = parseInt(css.fontWeight) >= 700;
    run.edge = parseFloat(host.getAttribute("data-edge") || 0) * run.zoom / 2;      // 描邊往外長的寬度
    run.slanted = Math.abs(m.b) > 1e-6 || Math.abs(m.c) > 1e-6;      // 給 infographic_stops 用，算法不要改
    run.spun = false;                                               // 逐字旋轉（全是 0 不算）
    for (let item = host; item && item.getAttribute; item = item.parentElement)
      if ((item.getAttribute("rotate") || "0").trim().split(/[\s,]+/).some(turn => parseFloat(turn) % 360 !== 0)) run.spun = true;
    run.loose = !run.spun && (Math.abs(m.b) > 1e-6 || Math.abs(m.c) > 1e-6 || !css.writingMode.startsWith("horizontal"));
    if (!run.flipped) run.lean = Math.atan2(m.b, m.a) * 180 / Math.PI;
    run.signs = [];
    const range = document.createRange(), letters = [...segments.segment(node.data)].filter(item => item.segment.trim());
    for (const {segment, index} of letters) {
      if (!/\p{Extended_Pictographic}|\p{Regional_Indicator}|\u20e3/u.test(segment)) continue;
      range.setStart(node, index); range.setEnd(node, index + segment.length);
      const r = range.getBoundingClientRect();
      run.signs.push([segment, r.left, r.top, r.right, r.bottom]);
    }
    // U+0378 是永久沒有定義的字碼；畫出來和它一模一樣，就是瀏覽器找不到任何字型
    run.tofu = [...new Set(node.data)].filter(letter => !/[\p{M}\p{Z}\p{Cc}\p{Cf}\p{Cs}\u2800\u3164\u115f\u1160\uffa0\u25a1\u25af\u2610]/u.test(letter)
      && picture(letter, family) === picture("\u0378", family)).join("");
    const before = document.createRange(), drawn = pieces[number] = [];
    before.setStart(host, 0); before.setEnd(node, 0);
    if (host.getNumberOfChars() !== tidy(host.textContent).trimEnd().length && host.getNumberOfChars() !== host.textContent.length) return;
    const whole = host.getNumberOfChars() === host.textContent.length;
    region.font = font;
    const line = region.measureText(node.data), high = line.fontBoundingBoxAscent + line.fontBoundingBoxDescent;
    for (const {segment, index} of letters) {
      const past = before.toString() + node.data.slice(0, index), at = whole ? past.length : tidy(past).length;
      const box = host.getExtentOfChar(at), q = region.measureText(segment), turn = host.getRotationOfChar(at);
      const [left, right, up, down] = [q.actualBoundingBoxLeft, q.actualBoundingBoxRight, q.actualBoundingBoxAscent, q.actualBoundingBoxDescent];
      if (turn % 360) run.slanted = false;
      let place = new DOMMatrix([m.a, m.b, m.c, m.d, m.e, m.f]);
      if (!css.writingMode.startsWith("horizontal")) {              // 直排：中日韓字直立，其他轉 90 度，都置中
        const upright = /[\u2e80-\u9fff\uf900-\ufaff\uff01-\uff60]|[\u{20000}-\u{3ffff}]|\p{Extended_Pictographic}/u.test(segment);
        place = place.translate(box.x + box.width / 2, box.y + box.height / 2).rotate(upright ? 0 : 90).translate((left - right) / 2, (up - down) / 2);
      } else if (turn % 360) {
        const start = host.getStartPositionOfChar(at);
        place = place.translate(start.x, start.y).rotate(turn);
      } else {
        place = place.translate(box.x, box.y + line.fontBoundingBoxAscent * box.height / high).scale(box.width / (q.width + (parseFloat(css.letterSpacing) || 0) || 1), 1);
      }
      const spots = [[-left, -up], [right, -up], [right, down], [-left, down]].map(([x, y]) => place.transformPoint(new DOMPoint(x, y)));
      const xs = spots.map(p => p.x), ys = spots.map(p => p.y);
      if (right > -left && down > -up) drawn.push({segment, place, font, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]});
    }
    if (drawn.length) {
      run.ink = [0, 1, 2, 3].map(side => (side < 2 ? Math.min : Math.max)(...drawn.map(piece => piece.box[side])));
      run.from = [drawn[0].box[0], drawn[0].box[1]];
    }
  });
  const meet = (a, b) => [Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.min(a[2], b[2]), Math.min(a[3], b[3])];
  const paint = (list, area, k) => {
    region.setTransform(1, 0, 0, 1, 0, 0);
    region.clearRect(0, 0, 240, 240);
    for (const {segment, place, font, box} of list) {
      const [l, t, r, b] = meet(box, area);
      if (r <= l || b <= t) continue;
      region.font = font;
      region.setTransform(new DOMMatrix([k, 0, 0, k, -area[0] * k, -area[1] * k]).multiply(place));
      region.fillText(segment, 0, 0);
    }
    return region.getImageData(0, 0, 240, 240).data;
  };
  let tries = 3000;
  runs.forEach((one, i) => {
    one.over = [];
    for (let j = i + 1; j < runs.length && one.ink; j++) {
      const area = runs[j].ink && meet(one.ink, runs[j].ink);
      if (!area || area[2] - area[0] < 2 || area[3] - area[1] < 2 || tries-- < 0) continue;
      const k = Math.min(1, 240 / Math.max(area[2] - area[0], area[3] - area[1])), wide = (area[2] - area[0]) * k, tall = (area[3] - area[1]) * k;
      const a = paint(pieces[i], area, k), b = paint(pieces[j], area, k);
      let both = 0;
      for (let y = 0; y < tall; y++) for (let x = 0; x < wide; x++) if (a[(y * 240 + x) * 4 + 3] > 128 && b[(y * 240 + x) * 4 + 3] > 128) both++;
      if (both) one.over.push([j, both / k ** 2]);
    }
  });
}
"""


def _grow(mask, reach):
    import numpy
    from PIL import Image, ImageFilter
    return numpy.asarray(Image.fromarray(mask.astype("uint8") * 255).filter(ImageFilter.MaxFilter(2 * reach + 1))) > 0


def _look(run, pictures):
    """(被蓋到或切掉一部分的字, 模糊半徑是字級的幾倍)。"""
    import numpy
    every = max(1, int(run["size"] // ENOUGH))
    size, extra = run["size"] / every, max(4, round(run["size"] * 0.16))
    left, top = max(0, math.floor(run["box"][0] - extra)), max(0, math.floor(run["box"][1] - extra))
    right, bottom = min(pictures[0].width, math.ceil(run["box"][2] + extra)), min(pictures[0].height, math.ceil(run["box"][3] + extra))
    if right <= left or bottom <= top:
        return "", 0.0
    seen, under, ink = (numpy.asarray(view.crop((left, top, right, bottom)))[::every, ::every].astype("int32") for view in pictures)
    spread, cover = abs(seen - under).max(axis=2), 255 - ink[..., 0]
    red, green, blue = (int(part) for part in run["colour"][4:-1].split(","))
    mine = (cover >= 153) & (abs(ink[..., 1] - (255 - cover + cover * green // 255)) <= 8) & (abs(ink[..., 2] - (255 - cover + cover * blue // 255)) <= 8)
    edge = mine & _grow(cover < 153, 1)
    if edge.sum() < 3:
        return "", 0.0
    shows, told, lost = _grow(spread > SAME, 1), {item[0] for item in run["bad"]}, ""      # 放寬一個像素：細線、空心字的筆畫不算被蓋
    for letter, x0, y0, x1, y1 in run["cells"]:
        columns = slice(max(0, round((x0 - left) / every)), max(0, round((x1 - left) / every)))
        rows = slice(max(0, round((y0 - top) / every)), max(0, round((y1 - top) / every))) if run["turned"] else slice(None)
        spot = (rows, columns)
        where, strokes = edge[spot], mine[spot] & (spread[spot] > SAME)
        if letter in told or where.sum() < 12 or not strokes.any():
            continue
        own = numpy.median(seen[spot][strokes], axis=0)
        gone = where & ~shows[spot] & (abs(seen[spot] - own).max(axis=2) > 2 * SAME)      # 底剛好和字同色時筆畫還在，只是分不出來
        if gone.sum() >= max(6, COVERED * where.sum()):
            lost += letter
    # 模糊看筆畫邊緣那一圈裡最銳利的一成：清楚的字、外框、陰影都有銳利的邊，不管字多大、筆畫多粗
    ring, few = _grow(edge, max(3, round(size * 0.15))), max(3, int(edge.sum()) // 10)
    steps = numpy.concatenate([abs(numpy.diff(spread, axis=axis))[ring[1:] if axis == 0 else ring[:, 1:]] for axis in (0, 1)])
    sharpest, rise = float(numpy.sort(steps)[-few:][0]), float(numpy.ptp(spread[ring]))
    return lost, 0.4 * rise / max(sharpest, 0.1) / size if rise > SAME else 0.0


def _missing_signs(run, pictures):
    """看不到或太像底色的表情符號：和它單獨畫在白底上時看得到的像素比；連白底上都認不出的，一律請人看。"""
    import numpy
    found = []
    for letter, left, top, right, bottom in run.get("signs", []):
        spot = (max(0, math.floor(left)), max(0, math.floor(top)), min(pictures[0].width, math.ceil(right)), min(pictures[0].height, math.ceil(bottom)))
        if spot[2] <= spot[0] or spot[3] <= spot[1] or letter in run.get("tofu", ""):
            continue
        seen, under, own = (numpy.asarray(view.crop(spot)).astype("int16") for view in pictures)
        same = (own.min(axis=2) < 195) & (abs(seen - own).max(axis=2) <= 2 * SAME)      # 底和符號同色時，看顏色對不對
        expected = (own.min(axis=2) < 255 - FAINT).sum()
        if expected < 20 or ((abs(seen - under).max(axis=2) > FAINT) | same).sum() < SEEN * expected:
            found.append(letter)
    return found


def _outside(box, picture):
    return box[0] < -1 or box[1] < -1 or box[2] > picture.width + 1 or box[3] > picture.height + 1


def _symbol(text):
    return not any(unicodedata.category(letter)[0] in "LN" for letter in text)


def _copies(runs):
    """同一句字的每一份屬於哪一組：陰影、立體字的各份離得很近，串成同一組。"""
    group = list(range(len(runs)))
    for i, one in enumerate(runs):
        for j in range(i):
            if runs[j]["text"] == one["text"] and one.get("from") and runs[j].get("from") and math.dist(one["from"], runs[j]["from"]) < APART * one["size"]:
                group = [group[i] if number == group[j] else number for number in group]
    return group


def hints(runs, pictures):
    """問題 → 哪些字。只給人看，不影響過不過。"""
    found = {}

    def note(problem, name):
        found.setdefault(problem, []).append(name)

    group = _copies(runs)
    if any("unmeasured" in run for run in runs):
        note("疊字、缺字、表情符號與斜字沒量到，請多看一次原尺寸", "")
    for number, run in enumerate(runs):
        if run["pale"]:
            continue
        name = f"「{run['text'][:14]}」"
        lost, blur = _look(run, pictures)
        if lost:
            note("有一部分被蓋到或切掉，是刪除線、圈選、底線就不用理", name + f"的「{lost[:10]}」")
        if blur >= BLURRED:
            note("看起來模糊，請看原尺寸與縮圖", name)
        if run.get("ink") and not run.get("spun") and "inside" not in run and _outside(run["ink"], pictures[0]) and not _outside(run["box"], pictures[0]):      # textLength 撐開的字
            note("好像超出畫布，請看邊緣", name)
        if abs(run.get("lean", 0)) > 100:
            note("倒過來了", name)
        for letter in _missing_signs(run, pictures):
            note("看不到或和底色太像，請目視這幾個表情符號", f"「{letter}」")
    for number, one in enumerate(runs):
        for other, area in one.get("over", []):
            two = runs[other]
            if one["pale"] or two["pale"] or area < STACKED * min(one["size"], two["size"]) ** 2 or other in one.get("told", []):
                continue
            if one["text"] == two["text"]:
                if group[number] != group[other]:
                    note("同一句字有兩份錯開疊在一起", f"「{one['text'][:14]}」")
            elif _symbol(one["text"]) != _symbol(two["text"]):
                note("壓在字上或墊在字下，是刻意的就不用理", f"「{(one if _symbol(one['text']) else two)['text'][:6]}」")
            elif not _symbol(one["text"]):
                note("疊在一起，是刻意的就不用理", f"「{one['text'][:10]}」和「{two['text'][:10]}」")
    return found
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_HINTS_PY_3F81BE2B18

# visual-prompt-kit/scripts/infographic_plate.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_plate.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_plate.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_PLATE_PY_558C1FD484'
"""資訊圖的生圖提示詞、AI 圖紀錄核對與分區底圖合成。不呼叫生圖；由 validate_infographic.py 呼叫。"""
import hashlib
import io
import json
import re
from pathlib import Path

from validate_image_aspect import read_dimensions

PLATE_RULES = ("PLATE RULES: text-free background only. No letters, numbers, words, labels, logos, watermarks, "
               "signatures, charts, graphs, axes, tick marks, tables, maps, UI elements, or screen, poster or device "
               "mockups. Keep the reserved zones calm and empty for overlay text.")
BAKED_RULES = ("TEXT RULES: render only the quoted strings below, character for character, each exactly once. "
               "Add no other letters, numbers, captions, labels, logos, watermarks or signatures.")
READING = {"process": "ordered steps, one after another", "timeline": "events in time order",
           "comparison": "two groups side by side", "hierarchy": "levels from general to specific",
           "classification": "separate groups of equal weight", "relationship": "connected ideas",
           "list": "a short list", "focus": "one main message", "metric": "one key figure", "data": "a chart area"}
LANGUAGES = {"en": "English text or Latin letters", "ja": "Japanese hiragana, katakana, or Japanese text",
             "ko": "Korean hangul", "zh-CN": "Simplified Chinese characters"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def open_picture(path):
    """(檔案內容, MIME)：完整、解得開、已轉正的 PNG／JPEG／WebP。手機照片的旋轉標記先轉正，否則量到的尺寸和畫面不同。"""
    from PIL import Image, ImageOps
    read_dimensions(path)                       # 只存到一半、檢查碼不符都會在這裡停
    data = Path(path).read_bytes()
    with Image.open(io.BytesIO(data)) as image:
        image.load()
        if image.getexif().get(0x0112, 1) in (0, 1):
            return data, "image/jpeg" if image.format == "MPO" else Image.MIME[image.format]      # MPO：手機拍的 JPEG，後面多帶一張縮圖
        upright = io.BytesIO()
        ImageOps.exif_transpose(image).save(upright, "PNG")
        return upright.getvalue(), "image/png"


def _squash(text):
    return re.sub(r"\s+", " ", str(text)).strip()


def read_record(image):
    """image-generator 的 AI 圖紀錄（<圖>.ai.json）；要存在且和這張圖的內容對得上。"""
    record_path = image.with_name(image.name + ".ai.json")
    if not record_path.is_file():
        raise ValueError(f"{image.name} 沒有 AI 圖紀錄 {record_path.name}（image-generator/references/ai-image-record.md）")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("schema") != "ai-image-record-v1" or record.get("sha256") != sha256(image):
        raise ValueError(f"{image.name} 的 AI 圖紀錄格式不對或和圖檔對不上（重生後要重寫紀錄）")
    if not str(record.get("prompt", "")).strip():
        raise ValueError(f"{image.name} 的 AI 圖紀錄沒有提示詞")
    return record


def require_plate_rules(record, name):
    if _squash(PLATE_RULES).casefold() not in _squash(record.get("prompt", "")).casefold():
        raise ValueError(f"{name} 的提示詞沒有逐字帶上 infographic.md 的「plate 禁項段」，底圖可能自帶假字或假圖表")


def check_plate_record(plate):
    """單張底圖看 .ai.json；分區合成的底圖看 .parts.json，再逐張核對每一區。"""
    parts_path = plate.with_name(plate.name + ".parts.json")
    if parts_path.is_file() and not plate.with_name(plate.name + ".ai.json").is_file():
        parts = json.loads(parts_path.read_text(encoding="utf-8"))
        if not isinstance(parts, dict) or parts.get("schema") != "infographic-plate-parts-v1" or parts.get("sha256") != sha256(plate) or not parts.get("parts"):
            raise ValueError(f"{plate.name} 的分區紀錄格式不對或和圖檔對不上；用 --compose-plate 重新合成")
        for part in parts["parts"]:
            image = plate.parent / part["file"]
            if not image.is_file() or sha256(image) != part["sha256"]:
                raise ValueError(f"分區底圖 {part['file']} 不見了或合成後換過；重新合成")
            require_plate_rules(read_record(image), image.name)
        return parts
    record = read_record(plate)
    require_plate_rules(record, "plate")
    return record


def check_baked_record(artifact, texts):
    record = read_record(artifact)
    missing = [text for text in texts if text not in record["prompt"]]
    if missing:
        raise ValueError("baked 的提示詞沒有逐字列出這些可見文字：" + "、".join(missing[:5]))
    return record


def compose_plate(spec, parts, output):
    """把各 zone 自己的底圖貼回一張和畫布同尺寸的 plate，並寫 <plate>.parts.json 讓疊字時查得到每一區的紀錄。"""
    from PIL import Image
    zones = {section["id"]: section["zone"] for section in spec["sections"]}
    size = (spec["canvas"]["width"], spec["canvas"]["height"])
    if output.suffix.lower() != ".png":
        raise ValueError("合成的 plate 要存成 .png")
    if output.exists():
        raise FileExistsError(f"{output} 已存在，不覆寫")
    folder = output.resolve().parent
    canvas, listed = Image.new("RGB", size, "#" + spec["palette"]["background"]), []
    for item in parts:
        name, found, file = item.partition("=")
        if not found or name not in zones:
            raise ValueError(f"--zone-plate 要寫成 <區塊 id>=<圖檔>，區塊有：{'、'.join(zones)}")
        if any(name == part["zone"] for part in listed):
            raise ValueError(f"區塊 {name} 給了兩張底圖")
        image, zone = Path(file).resolve(), zones[name]
        if not image.is_relative_to(folder):
            raise ValueError(f"分區底圖 {image.name} 要放在合成圖的同一個資料夾（或它的子資料夾），搬動任務時紀錄才跟得到")
        require_plate_rules(read_record(image), image.name)
        with Image.open(io.BytesIO(open_picture(image)[0])) as opened:
            wanted = (round(zone["width"]), round(zone["height"]))
            if opened.size != wanted:
                raise ValueError(f"分區底圖 {image.name} 是 {opened.size[0]}x{opened.size[1]}，zone 是 {wanted[0]}x{wanted[1]}；重生，不拉伸")
            canvas.paste(opened.convert("RGB"), (round(zone["x"]), round(zone["y"])))
        listed.append({"zone": name, "file": image.relative_to(folder).as_posix(), "sha256": sha256(image)})
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        canvas.save(stream, "PNG")
    record = {"schema": "infographic-plate-parts-v1", "image": output.name, "sha256": sha256(output), "parts": listed}
    output.with_name(output.name + ".parts.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return [name for name in zones if name not in {part["zone"] for part in listed}]


def _flat(value):
    if isinstance(value, dict):
        return "; ".join(f"{key}: {_flat(item)}" for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(_flat(item) for item in value)
    return _squash(value)


def build_prompt(spec, dna, zone_id=None, source_line=""):
    """依規格與 visual DNA 組出提示詞：固定風格前綴、這張的畫布與分區、固定禁項。zone_id 只組那一區的底圖；
    source_line 是圖上那行資料來源，baked 要一起畫，plate 只留位置。"""
    style = dna.get("style") if isinstance(dna, dict) else None
    reference = str(style.get("reference_prompt") or "").strip() if isinstance(style, dict) else ""
    if not reference:
        raise ValueError("visual DNA 沒有 style.reference_prompt，組不出提示詞；先跑 validate_visual_dna.py")
    plate = spec["mode"] == "plate"
    sections = spec["sections"]
    width, height, origin = spec["canvas"]["width"], spec["canvas"]["height"], (0, 0)
    if zone_id:
        sections = [section for section in sections if section["id"] == zone_id]
        if not sections or not plate:
            raise ValueError(f"找不到區塊 {zone_id}，或不是 plate 模式")
        zone = sections[0]["zone"]
        width, height, origin = round(zone["width"]), round(zone["height"]), (zone["x"], zone["y"])
    lines = ["# STYLE (fixed)", reference]
    keep = ["visual_grammar"] + ([] if plate else ["name"])
    lines += [f"{key}: {_flat(style[key])}" for key in keep if style.get(key)]
    composition = dna.get("composition") if isinstance(dna.get("composition"), dict) else {}
    shared = {"palette": dna.get("palette"),       # 比例由下面的畫布決定；裝飾文字的額度不帶，圖上只能有規格的字
              "composition": {key: value for key, value in composition.items() if key not in {"aspect_ratio", "ashirai_max"}},
              "typography": None if plate else dna.get("typography")}                # plate 不提字體，免得誘發文字
    lines += [f"{key}: {_flat(value)}" for key, value in shared.items() if value]
    lines += ["", "# THIS IMAGE",
              ("The background artwork of one infographic" if plate else "One finished infographic")
              + ", drawn edge to edge as the artwork itself, not a photo of a poster, screen or page.",
              f"Canvas: exactly {width}x{height} px."]
    for number, section in enumerate(sections, 1):
        zone = section["zone"]
        left, top = (zone["x"] - origin[0]) / width, (zone["y"] - origin[1]) / height
        right, bottom = left + zone["width"] / width, top + zone["height"] / height
        lines.append(f"Zone {number}: x {left:.0%}-{right:.0%}, y {top:.0%}-{bottom:.0%}; {READING[section['relation']]}; "
                     + ("keep it calm and even in tone so overlaid text stays readable." if plate else "place its text here."))
        if section.get("visual"):
            lines.append(f"  Picture for zone {number}: {_squash(section['visual'])}")
    if source_line and not zone_id:
        zone = spec["source_note"]["zone"]
        lines.append(f"Source line: x {zone['x'] / width:.0%}-{(zone['x'] + zone['width']) / width:.0%}, y {zone['y'] / height:.0%}-"
                     f"{(zone['y'] + zone['height']) / height:.0%}; " + ("keep it calm and even in tone." if plate else "small, plain text."))
    lines += ["", "# FIXED LIMITS"]
    if plate:
        lines.append(PLATE_RULES)
    else:
        texts = [text for section in sections for text in [section["text"], *(section.get("items") or [])]] + ([source_line] if source_line else [])
        lines += [BAKED_RULES, "Traditional Chinese text, exactly as quoted:", *[f'"{text}"' for text in texts]]
    record = style.get("library_record")
    if isinstance(record, dict) and record.get("chars"):
        lines.append("Keep these traits: " + _flat(record["chars"]))
    language = dna.get("language") if isinstance(dna.get("language"), dict) else {}
    latin = not plate and any(re.search("[A-Za-z]", text) for text in texts)
    for code in language.get("forbidden") or []:
        rule = f"Strictly NO {LANGUAGES.get(code, f'text in language code {code}')}"
        lines.append(rule + (" outside the quoted strings." if latin and code == "en" else "."))
    person = dna.get("person")
    if isinstance(person, dict) and person.get("mode") in {"none", "placeholder"}:
        lines.append("No people, faces, hands or silhouettes.")
    if dna.get("forbidden"):
        lines.append("Never include: " + _flat(dna["forbidden"]))
    return "\n".join(lines) + "\n"
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_PLATE_PY_558C1FD484

# visual-prompt-kit/scripts/infographic_render_audit.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_render_audit.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_render_audit.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_RENDER_AUDIT_PY_CFE58AF21B'
"""資訊圖的「實際畫面」檢查：拿同一份 SVG 的幾張截圖比對，不解析顏色、透明度或遮罩的寫法。

validate_infographic.py 轉 PNG（--rasterize）與核對成品（--artifact 加 SVG）時呼叫；不單獨執行，也不呼叫生圖。
SVG 在呼叫前已由 validate_svg 拒絕 DTD、ENTITY 與外部資源，這裡的解析不會展開外部實體。

一次畫四份：full（成品）、plain（字藏起來）、reference（只有字、每段字一個顏色、拿掉所有塗色與遮罩）、量測結果。
reference 說「這個字應該在哪些像素」，full 和 plain 在那些像素的對比說「它看不看得見」，所以被蓋住、裁掉、透明、模糊、
和底色同色都是同一個檢查。擋的條件：封存的判斷（infographic_stops.py）說要擋，而且這裡實際量也說有問題；只有一邊說的只提醒。
規格沒列的字只提醒，拿不準的檢查在 infographic_hints.py，也只提醒。
"""
import contextlib
import io
import json
import math
import os
import re
import shutil
import signal
import struct
import subprocess
import tempfile
import threading
import time
import unicodedata
import xml.etree.ElementTree as ElementTree
import zlib
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

import infographic_hints
import infographic_stops
from infographic_stops import DRAWN, UNREADABLE, _core, _luminance, _names, _pixels, _touch, bare, missing_texts

try:
    import fcntl
except ImportError:         # Windows
    fcntl = None

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
CHROME_LIMIT = 90        # 秒；平常 1–5 秒，卡住就停掉再試一次
CHROME_GRACE = 1.5       # 東西都產出後，再等它自己關這麼多秒
CHROME_SLOTS = 2         # 這台電腦同時最多開幾個（跨程序一起算）；用環境變數 INFOGRAPHIC_CHROME_SLOTS 調整
OUTLINED = 2.9           # 大字靠描邊讀出來時的對比門檻；描邊讓字形有兩道邊，比單靠底色好認
SHOWN = 0.85             # 靠描邊讀的字：筆畫和描邊各至少這麼多，真的是寫的那個顏色
MARGIN = 0.1             # 參考圖四周多畫畫布長邊的一成（至少 160px），看有沒有筆畫跑到外面
CHROME_WIDEST = 16384    # Chrome 截圖的邊長上限
MOST_PIXELS = 8e7        # 截圖大過這個就不多畫四周，省時間和記憶體
CHANGED = 32             # 2x2 像素平均差到這個灰階就是內容不同；JPEG 品質 60 的雜訊最高 25，12px 的字改一個字最低 38
TELLABLE = 12            # 比這更小的字，壓縮雜訊會蓋過改一個字的差異
CHANGED_COLOUR = 24      # 8x8 平均後的色差；抓圖形換色
SHIFTED_COLOUR = 8       # 原本單一顏色的地方差這麼多，而且有 SHIFTED_TILES 格以上，就提醒；那裡的壓縮雜訊不到 3
SHIFTED_TILES = 12
KEEP_FAILURES = 5        # 沒過的截圖只留最近幾份
SVG_TAG = "infographic-svg-sha256"
PAINT = {"fill", "fill-opacity", "opacity", "clip-path", "clip", "mask", "filter", "visibility", "display", "color",
         "paint-order", "overflow"}

MEASURE_PAGE = """<!doctype html><meta charset="utf-8"><style>body{margin:0}svg{display:block}</style><body><script>
const parsed = new DOMParser().parseFromString(__SVG__, "image/svg+xml");
const svg = document.importNode(parsed.documentElement, true);
document.body.appendChild(svg);
const pen = document.createElement("canvas").getContext("2d"), runs = [], nodes = [];
const walker = document.createTreeWalker(svg, NodeFilter.SHOW_TEXT);
while (walker.nextNode()) {
  const node = walker.currentNode, host = node.parentElement, holder = host.closest("text");
  if (!node.data.trim() || !holder) continue;
  const range = document.createRange(), m = host.getScreenCTM(), css = getComputedStyle(host), cells = [];
  let at = 0;
  for (const letter of node.data) {
    range.setStart(node, at); range.setEnd(node, at += letter.length);
    const c = range.getBoundingClientRect();
    if (letter.trim()) cells.push([letter, c.left, c.top, c.right, c.bottom]);
  }
  range.selectNodeContents(node);
  const r = range.getBoundingClientRect(), level = Math.abs(m.b) < 1e-6 && Math.abs(m.c) < 1e-6;
  const straight = level && css.writingMode.startsWith("horizontal");      // 直排只量每個字的位置，寬度和疊字不量
  const run = {text: node.data.trim(), whole: holder.textContent.trim(), box: [r.left, r.top, r.right, r.bottom], cells,
    colour: css.fill, turned: !straight, flipped: m.a * m.d - m.b * m.c < 0 || (level && m.d < 0), fit: 1,
    size: parseFloat(css.fontSize) * Math.min(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d)),
    section: (host.closest("g[id]") || {id: ""}).id};
  if (straight && !run.flipped) {
    pen.font = `${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`;
    const t = pen.measureText(node.data), high = t.fontBoundingBoxAscent + t.fontBoundingBoxDescent;
    let wide = r.width;
    if (host.getNumberOfChars() === host.textContent.length) {      // Range 的寬度不含 textLength 的壓縮，字元位置才有
      const before = document.createRange();
      before.setStart(host, 0); before.setEnd(node, 0);
      const first = before.toString().length;
      wide = (host.getEndPositionOfChar(first + node.data.length - 1).x - host.getStartPositionOfChar(first).x) * m.a;
    }
    if (t.width > 0) run.fit = wide / (t.width * m.d);
    if (high > 0) {
      const k = r.height / high, base = r.top + t.fontBoundingBoxAscent * k;
      run.box[1] = base - t.actualBoundingBoxAscent * k;
      run.box[3] = base + t.actualBoundingBoxDescent * k;
    }
  }
  runs.push(run);
  nodes.push(node);
}
__MORE__
try { measureMore(runs, nodes); } catch (error) { runs.forEach(run => { run.unmeasured = String(error); }); }      // 壞了也不影響上面量好的，只是少幾項提醒
document.body.textContent = "";
const out = document.createElement("pre");
out.id = "runs";
out.textContent = JSON.stringify(runs);
document.body.appendChild(out);
</script></body>"""

_running, _lock, _stopping, _seats = set(), threading.Lock(), threading.Event(), {}


def _browser(candidate):
    if candidate.rstrip("/").endswith(".app") and (Path(candidate) / "Contents/MacOS").is_dir():
        candidate = str(Path(candidate) / "Contents/MacOS" / Path(candidate).stem)
    return shutil.which(candidate) or (candidate if candidate and Path(candidate).is_file() else None)


def find_chrome():
    """CHROME_PATH 優先（可以指到 Edge、Brave 等 Chromium 系瀏覽器，.app 也行）；沒設或指錯就找常見的安裝位置。"""
    return next(filter(None, map(_browser, [os.environ.get("CHROME_PATH", ""), *CHROME_CANDIDATES])), None)


def wrong_chrome_path():
    """CHROME_PATH 指錯、改用別的瀏覽器時的提醒。"""
    asked = os.environ.get("CHROME_PATH", "")
    return f"CHROME_PATH 指的 {asked} 不存在，改用 {find_chrome()}" if asked and not _browser(asked) and find_chrome() else ""


def without_chrome():
    """找不到瀏覽器時照著做就能走完的說明。"""
    asked = os.environ.get("CHROME_PATH", "")
    return (f"CHROME_PATH 指的 {asked} 不存在" if asked else "找不到 Chrome／Chromium") + (
        "。有 Edge、Brave 這類瀏覽器時，把 CHROME_PATH 指到它再重跑；都沒有時照 infographic.md〈沒有 Chrome 時〉"
        "：先只用 --render-svg 產出 SVG，用別的工具匯出同尺寸 PNG，再用 --overlay、--artifact、--other-exporter 驗收")


def _kill(process):
    """連同 Chrome 自己開的子程序一起停；只停主程序的話，子程序會繼續跑。"""
    try:
        os.killpg(process.pid, signal.SIGKILL) if hasattr(os, "killpg") else process.kill()
    except (ProcessLookupError, PermissionError):
        pass


def stop_chrome():
    """停掉全部 Chrome。剛啟動就停時，它可能正在開子程序而漏掉，所以停到每一個都收乾淨為止（最多 10 秒）。"""
    _stopping.set()
    limit = time.monotonic() + 10
    while time.monotonic() < limit:
        with _lock:
            left = list(_running)
        if not left:
            return
        for process in left:
            _kill(process)
        time.sleep(0.05)


@contextlib.contextmanager
def _seat():
    """排到名額才開 Chrome；別的程序也在轉圖時一起排隊。名額是檔案鎖，程序不管怎麼結束都會自動放開。"""
    asked = os.environ.get("INFOGRAPHIC_CHROME_SLOTS", "")
    count = max(1, int(asked)) if asked.isdigit() else CHROME_SLOTS
    if fcntl is None:
        with _lock:
            seats = _seats.setdefault(count, threading.BoundedSemaphore(count))
        with seats:
            yield
        return
    folder = Path(tempfile.gettempdir()) / f"infographic-slots-{os.getuid()}"
    folder.mkdir(exist_ok=True)
    while not _stopping.is_set():
        for number in range(count):
            with open(folder / str(number), "a") as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield
                return
        time.sleep(0.03)
    raise ValueError("已中斷")


def run_chrome(page, width, height, *extra, made=None):
    """跑無頭 Chrome，回傳 stdout。made(目前的 stdout) 說東西產出了沒。

    2026-12-28 連開兩千多次查到的兩種毛病（系統記錄與 Chrome 自己的訊息都對得上）：
    - 剛啟動就被 macOS 的安全檢查（syspolicyd，記錄寫 Malware rejection）誤殺，結束代碼 -9、什麼都沒產出：再跑一次就好。
    - 東西寫好了，卻卡在關閉（stderr 寫 Teardown watchdog expired），電腦忙時才有：產出就收工，不等它關完。"""
    for _ in range(2):
        text, code = _launch(page, width, height, *extra, made=made)
        if code is not None and (made is None or made(text)):
            return text
    why = f"{CHROME_LIMIT} 秒內沒轉完" if code is None else f"結束代碼 {code}" + ("，被 macOS 的安全檢查擋下" if code == -9 else "")
    raise ValueError(f"Chrome 試了兩次都沒有產出畫面（{why}）；再跑一次，還是這樣就重開電腦")


def _launch(page, width, height, *extra, made=None):
    """自己的暫存設定檔，所有網址都解析失敗，所以不連網。回傳 (stdout, 結束代碼)，逾時的結束代碼是 None。"""
    chrome = find_chrome()
    if not chrome:
        raise ValueError(without_chrome())
    with _seat(), tempfile.TemporaryDirectory(prefix="infographic_chrome_", ignore_cleanup_errors=True) as profile:
        command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                   "--no-default-browser-check", "--disable-extensions", "--disable-background-networking",
                   "--host-resolver-rules=MAP * ~NOTFOUND", f"--user-data-dir={profile}",
                   "--force-device-scale-factor=1", f"--window-size={width},{height}", *extra, Path(page).resolve().as_uri()]
        with _lock:
            if _stopping.is_set():
                raise ValueError("已中斷")
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       start_new_session=True)
            _running.add(process)
        begun, ready = time.monotonic(), None
        try:
            while True:
                try:
                    return process.communicate(timeout=0.2)[0].decode("utf-8", "replace"), process.returncode
                except subprocess.TimeoutExpired as waiting:
                    text, now = (waiting.output or b"").decode("utf-8", "replace"), time.monotonic()
                ready = ready or (now if made and made(text) else None)
                if ready and now - ready > CHROME_GRACE:
                    return text, 0
                if now - begun > CHROME_LIMIT:
                    return "", None
        finally:
            for _ in range(5):              # 漏掉的子程序會佔著輸出管線：限時等，沒結束就再停一次
                _kill(process)
                with contextlib.suppress(subprocess.TimeoutExpired):
                    process.communicate(timeout=1)
                    break
            else:
                process.stdout.close()
            with _lock:
                _running.discard(process)


def screenshot(svg, output, width, height):
    from PIL import Image
    output.unlink(missing_ok=True)          # 舊圖還在的話，會被當成這次已經產出
    run_chrome(svg, width, height, f"--screenshot={output}", made=lambda _: output.is_file() and output.read_bytes()[-8:-4] == b"IEND")      # 寫完整了
    with Image.open(output) as image:
        if image.size != (width, height):
            raise ValueError(f"Chrome 截圖是 {image.size[0]}x{image.size[1]}，不是畫布 {width}x{height}")
    return output


def _local(element):
    return element.tag.split("}")[-1]


def _rgb(value):
    """不透明的顏色換成 [R, G, B]；透明、半透明或看不懂的寫法回傳 None。"""
    from PIL import ImageColor
    try:
        colour = ImageColor.getrgb((value or "").strip())
    except ValueError:
        return None
    return list(colour[:3]) if len(colour) == 3 or colour[3] == 255 else None


def _mark_outlines(root):
    """每個文字元素自己畫得出描邊時，記下 [字色, 描邊色, 寬度]。照 SVG 的繼承規則由外往內算，內層寫了 none 就是沒有。"""
    names = {"fill": "#000000", "stroke": "none", "stroke-width": "1", "stroke-opacity": "1", "fill-opacity": "1"}
    styles = {root: {name: root.get(name, value) for name, value in names.items()}}
    for parent in root.iter():
        for child in parent:
            styles[child] = {name: child.get(name, value) for name, value in styles[parent].items()}
    for element, style in styles.items():
        fill, stroke = _rgb(style["fill"]), _rgb(style["stroke"])
        wide = re.fullmatch(r"\s*(\d*\.?\d+)(px)?\s*", style["stroke-width"])
        if style["stroke"].strip() != "none":       # 描邊會往外長這麼寬；看不懂的寬度當成無限寬，不給例外
            element.set("data-edge", wide[1] if wide else "1e9")
        solid = all(re.fullmatch(r"\s*(1(\.0*)?|100%)\s*", style[name]) for name in ("stroke-opacity", "fill-opacity"))
        if _local(element) in {"text", "tspan"} and fill and stroke and fill != stroke and wide and float(wide[1]) and solid:
            element.set("data-outline", json.dumps([fill, stroke, float(wide[1])]))


def _reference(raw, width, height):
    """只剩文字的 SVG：位置與字型照舊，拿掉塗色、遮罩與圖形，每段字給一個自己的顏色（紅色頻道留給筆畫濃淡）。"""
    root = ElementTree.fromstring(raw)
    space = root.tag[:-3]
    root.attrib.setdefault("width", str(width))
    root.attrib.setdefault("height", str(height))
    number = 0
    _mark_outlines(root)
    for element in list(root.iter()):
        for child in element:
            if _local(child) not in {"svg", "g", "text", "tspan"}:      # 清空而不移除，後面接著的字才不會掉
                tail, inside = child.tail, _local(element) in {"text", "tspan"}
                child.clear()
                child.tag, child.tail = space + ("tspan" if inside else "g"), tail
    for element in root.iter():
        for name in [name for name in element.attrib if name in PAINT or name.startswith("stroke")]:
            del element.attrib[name]
        if _local(element) == "svg":
            element.set("overflow", "visible")
        own = (element.text or "") + "".join(child.tail or "" for child in element)
        if _local(element) in {"text", "tspan"} and own.strip():
            element.set("fill", f"rgb(0,{number // 15 % 15 * 17},{number % 15 * 17})")
            number += 1
    return ElementTree.tostring(root, encoding="utf-8", xml_declaration=True)


def render_views(svg, folder, width, height):
    """同一份 SVG 的四個樣子：成品、字藏起來、只有字、每段字的量測。"""
    raw = Path(svg).read_bytes()
    hidden = ElementTree.fromstring(raw)
    for element in hidden.iter():
        if _local(element) in {"text", "tspan"}:
            element.set("visibility", "hidden")
    (folder / "plain.svg").write_bytes(ElementTree.tostring(hidden, encoding="utf-8", xml_declaration=True))
    reference = _reference(raw, width, height)
    margin, wide, high = _margin(reference, width, height)
    (folder / "reference.svg").write_bytes(_with_surroundings(reference, width, height, margin) if margin else reference)
    page = folder / "measure.html"
    page.write_text(MEASURE_PAGE.replace("__MORE__", infographic_hints.MEASURE_MORE).replace("__SVG__", json.dumps(reference.decode("utf-8")).replace("</", "<\\/")), encoding="utf-8")
    try:
        with ThreadPoolExecutor(4) as pool:
            try:
                full = pool.submit(screenshot, Path(svg), folder / "full.png", width, height)
                plain = pool.submit(screenshot, folder / "plain.svg", folder / "plain.png", width, height)
                words = pool.submit(screenshot, folder / "reference.svg", folder / "reference.png", wide, high)
                runs = re.compile(r'<pre id="runs">(.*?)</pre>', re.S)
                measured = pool.submit(run_chrome, page, width, height, "--dump-dom", made=runs.search)
                found = runs.search(measured.result())
                views = full.result(), plain.result(), words.result()
            except BaseException:           # 中斷或其中一份失敗：先停掉還在跑和排隊的，否則會等到它們自己結束
                stop_chrome()
                raise
    finally:
        _stopping.clear()
    text = found.group(1).replace("&lt;", "<").replace("&gt;", ">").replace("&nbsp;", " ").replace("&amp;", "&")
    runs = json.loads(text)
    if margin:
        from PIL import Image
        with Image.open(views[2]) as image:
            both = image.convert("RGB")
        both.crop((0, 0, width, height)).save(views[2], compress_level=1)
        _look_outside(runs, both.crop((wide - width - 2 * margin, high - height - 2 * margin, wide, high)), margin)
    return (*views, runs)


def _margin(reference, width, height):
    """(四周要多畫多少, 只有字的截圖寬, 高)。沒有斜字、直排，圖太大，或最外層自己有 transform 時不多畫，是 0。"""
    long, short = max(width, height), min(width, height)
    margin = min(max(160, math.ceil(MARGIN * long)), (CHROME_WIDEST - long) // 2, (CHROME_WIDEST - 2 * short) // 2)
    size = (2 * width + 2 * margin, height + 2 * margin) if width <= height else (width + 2 * margin, 2 * height + 2 * margin)
    if margin < 1 or size[0] * size[1] > MOST_PIXELS or not re.search(rb"rotate|skew|matrix|writing-mode", reference):
        return 0, width, height
    if ElementTree.fromstring(reference).get("transform"):      # 最外層的 svg 繞自己的中心轉，放進另一個 svg 就改繞左上角，位置會和成品對不上
        return 0, width, height
    return margin, *size


def _with_surroundings(reference, width, height, margin):
    """只有字的 SVG 放兩份：左上角是原來那份（封存的判斷要用，一個像素都不能變），右邊或下面再放一份，四周各多畫 margin。"""
    def copy(corner, overflow):
        root = ElementTree.fromstring(reference)
        for name, value in (("x", corner), ("y", corner), ("width", width), ("height", height), ("overflow", overflow)):
            root.set(name, str(value))
        return ElementTree.tostring(root, encoding="unicode")

    left, top = (width, 0) if width <= height else (0, height)
    wide, high = width + 2 * margin, height + 2 * margin
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + wide}" height="{top + high}">{copy(0, "hidden")}'
            f'<svg x="{left}" y="{top}" width="{wide}" height="{high}">{copy(margin, "visible")}</svg></svg>').encode("utf-8")


def _whose(ink):
    """每個像素是哪一段字的筆畫：識別色換回編號 0–224；認不出來的墨色（表情符號、兩段字交疊）是 -2，沒有墨色是 -1。"""
    import numpy
    ink = ink.astype("float32")
    visible, parts = 255 - ink.min(axis=2) > 80, (ink[..., 1:] - ink[..., :1]) * 15 / numpy.maximum(255 - ink[..., :1], 1)
    number = numpy.rint(parts)
    known = visible & ((abs(parts - number) <= 0.3) & (number >= 0) & (number <= 14)).all(axis=2)
    return numpy.where(known, number[..., 0] * 15 + number[..., 1], numpy.where(visible, -2, -1)).astype("int16")


def _number(run):
    _, green, blue = (int(part) for part in re.findall(r"\d+", run["colour"])[:3])
    return green // 17 * 15 + blue // 17


def _look_outside(runs, around, margin):
    """斜的、直排的字，外框含空角與行距，超出畫布不代表字被切到：直接看畫布外面有沒有這段字的筆畫，記在 run["inside"]。

    不推算位置，所以底線、直排標點、textLength、描邊的寬度都算得到；旁邊別段字出界不算它的。表情符號不吃識別色，
    這段字有表情符號時，附近半個字以內認不出是誰的墨色都算它的。超出得比多畫的還遠就不看，照擋。"""
    import numpy
    width, height, everyone = around.width - 2 * margin, around.height - 2 * margin, {_number(run) for run in runs}
    for run in runs:
        boxes = [run["box"], run.get("ink") or run["box"]]
        box = [min(one[0] for one in boxes), min(one[1] for one in boxes), max(one[2] for one in boxes), max(one[3] for one in boxes)]
        beyond, near, edge = max(-box[0], -box[1], box[2] - width, box[3] - height), 0.5 * run["size"], run.get("edge", 0)
        area = _pixels([side + margin for side in box], *around.size, pad=near)
        if not run.get("loose") or not 1 < beyond <= margin or not area or edge >= margin:
            continue
        whose = _whose(numpy.asarray(around.crop(area)))
        mine = whose == _number(run)
        if run.get("signs"):
            mine |= (whose != -1) & ~numpy.isin(whose, list(everyone))
        if not mine.any():                  # 外框分層畫，底層被上面那份整個蓋住：看附近所有的墨色
            mine = whose != -1
        rows, columns = numpy.nonzero(mine)
        x, y = columns + area[0] - margin, rows + area[1] - margin
        run["inside"] = bool(len(x) and x.min() >= edge and y.min() >= edge and x.max() < width - edge and y.max() < height - edge)


def audit(views, runs, spec, required, minimum, optional=()):
    """(確定錯的, 要人看一眼的)。required 是規格要求出現的字串；optional 是可以有、不強制的。

    擋不擋只由 _verdict 決定。拿不準的檢查都在 infographic_hints，擋的已經定案才跑，它回傳什麼、甚至自己出錯，都只會變成提醒。
    新增檢查一律放那邊。"""
    from PIL import Image
    pictures = []
    for view in views:
        with Image.open(view) as image:
            pictures.append(image.convert("RGB"))
    errors, warnings = _verdict(pictures, runs, spec, required, minimum, optional)
    try:
        warnings += [_names(names) + problem for problem, names in infographic_hints.hints(runs, pictures).items()]
    except Exception as error:
        warnings.append(f"有些提醒項目沒量完（{type(error).__name__}），請多看一次原尺寸：切字、疊字、模糊、表情符號")
    return errors, warnings


def _verdict(pictures, runs, spec, required, minimum, optional):
    """擋的條件：封存的判斷說要擋，而且實際再量也說有問題。

    結果只從封存的擋項裡挑，所以這裡怎麼改都不會多擋；只有一邊說有問題的改成提醒。太小、顛倒、壓扁、疊字、缺字沒有第二種量法，照封存的。"""
    _, warnings, stops = infographic_stops.judge(pictures, runs, spec, required, minimum, optional)
    _read_again(runs, pictures)
    kept, told, out = {}, {}, set()

    def tell(run, problem, letters=()):
        name = f"「{run['text'][:14]}」" + (f"的「{''.join(item[0] for item in letters)[:10]}」" if letters else "")
        told.setdefault(problem, []).append(name)

    for run, problem, name in stops:
        if problem.startswith("超出畫布"):
            out.add(id(run))
            if run.get("inside"):
                tell(run, "外框超出畫布，量過筆畫都在畫布裡，看一眼邊緣就好")
                continue
        elif problem.startswith(("看不到", "對比不到")):
            still = [item for item in run["stopped"] if item in run["unread"]]
            fine = [item for item in run["stopped"] if item not in run["unread"]]
            struck = [item for item in fine if item in run["struck"]]
            framed = [item for item in fine if item not in run["struck"]]
            if struck:
                tell(run, "有筆畫和同色的線連在一起，是刪除線、底線就不用理", struck)
            if framed:
                tell(run, f"和底的對比不到 {UNREADABLE:g}:1，靠描邊才讀得出來，請看原尺寸與縮圖", framed)
            if not still:
                continue
            if fine:
                name = f"「{run['text'][:14]}」的「{''.join(item[0] for item in still)[:10]}」"
        kept.setdefault(problem, []).append(name)
    for run in runs:                        # 只有這次量到的
        if run["pale"] or not run["planned"]:
            continue
        if run.get("inside") is False and id(run) not in out:
            tell(run, "有筆畫、底線或描邊超出畫布，請看邊緣")
        missed = [item for item in run["unread"] if item not in run.get("stopped", [])]
        if missed:
            tell(run, "描邊太淡、太細或被蓋住一部分，可能讀不出來，請看原尺寸與縮圖", missed)
    return ([_names(names) + problem for problem, names in kept.items()],
            warnings + [_names(names) + problem for problem, names in told.items()])


def _read_again(runs, pictures):
    """讀不出來的字再看一次：扣掉靠描邊讀得出來的、有一份清楚的疊在上面的、和同色刪除線連在一起的（struck），剩下的記在 unread。"""
    for run in runs:
        run["framed"] = _framed(run, pictures) if run["bad"] else []
    for run in runs:
        twin = any(other is not run and other["text"] == run["text"] and _touch(other["box"], run["box"]) and (      # 同一句字墊一份淡色當陰影
            not other["bad"] or len(other["bad"]) == len(other["framed"]) and max(abs(one - two) for one, two in zip(other["box"], run["box"])) <= 0.25 * run["size"])
            for other in runs)
        run["struck"] = _struck(run, pictures) if run["bad"] else []
        run["unread"] = [] if twin else [item for item in run["bad"] if item not in run["framed"] and item not in run["struck"]]


def _framed(run, pictures):
    """字和底的對比不足，但靠描邊讀得出來的字（逐字看）。

    條件：這個元素自己畫得出描邊（顏色能換成 RGB、不透明、和字不同色，畫出來兩邊各 1px 以上）；這個字的筆畫和描邊各有 SHOWN 以上真的是
    寫的那兩個顏色（被蓋住、變淡、模糊、虛線就不是）；描邊和字、描邊和外側的底（兩成以上的地方）都看得出不同（1.2 以上），而且至少一個達到 UNREADABLE，
    大字（24px 以上，或 19px 以上的粗體）達到 OUTLINED；字不是和底幾乎同色。"""
    import numpy
    from PIL import Image, ImageFilter
    if not run.get("outline"):
        return []
    fill, stroke, wide = json.loads(run["outline"])
    half = wide * run["zoom"] / 2
    far = math.ceil(half) + 3
    area = _pixels(run["box"], *pictures[2].size, pad=far + 2)
    if not area or half < 1:
        return []
    seen, ink = (numpy.asarray(view.crop(area)).astype("int16") for view in (pictures[0], pictures[2]))
    cover = 255 - ink[..., 0]
    mine = (_whose(ink) == _number(run)) & (cover >= 153)

    def grown(reach):
        return numpy.asarray(Image.fromarray(mine.astype("uint8") * 255).filter(ImageFilter.MaxFilter(2 * reach + 1))) > 0

    mixed = numpy.array(stroke) + (numpy.array(fill) - stroke) * (cover[..., None] / 255)      # 筆畫邊緣是兩個顏色的混色
    right = abs(seen - mixed).max(axis=2) <= DRAWN

    def shown(spot):
        return bool(spot.any()) and right[spot].mean() >= SHOWN

    def weight(colour):
        return float(_luminance(numpy.array([colour], dtype="uint8"))[0]) + 0.05

    rim, beyond = grown(max(1, int(half * 0.7))) & (cover == 0), grown(far) & ~grown(far - 2) & (cover == 0)
    need = OUTLINED if run["size"] >= 24 or run["size"] >= 19 and run.get("bold") else UNREADABLE

    def reads(cell):
        window = numpy.zeros_like(mine)
        window[max(0, round(cell[2]) - area[1] - far):max(0, round(cell[4]) - area[1] + far), max(0, round(cell[1]) - area[0] - far):max(0, round(cell[3]) - area[0] + far)] = True
        if not shown(mine & window) or not shown(rim & window) or not (beyond & window).any():
            return False
        around, edge = _luminance(seen[beyond & window].astype("uint8")) + 0.05, weight(stroke)
        ratio = numpy.maximum(around, edge) / numpy.minimum(around, edge)
        apart = ratio[ratio >= 1.2]                     # 其餘是隔壁字的描邊
        letter = max(edge, weight(fill)) / min(edge, weight(fill))
        return len(apart) >= 0.2 * len(ratio) and letter >= 1.2 and max(letter, float(numpy.median(apart))) >= need

    return [item for item in run["bad"] if item[2] >= 1.2 and all(reads(cell) for cell in run["cells"] if cell[0] == item[0])]


def _struck(run, pictures):
    """「一」和同色的刪除線連在一起：線和筆畫同色，拿不拿掉字都一樣，量起來像看不見。只有「一」算；別的字少一橫就會變成另一個字。

    條件：橫排；讀不出來的只有「一」，而且沒事的字至少一樣多；前面不是數字或「第」、後面不是數字（「二十一」少了「一」就是
    另一個數；「一千二」少了還是千二）；拿掉字以後，這個字的範圍裡只有一或兩條和字同色、橫貫整個字的直線，每條粗不超過 0.2 個字、
    合計不超過 0.25 個字，其他地方幾乎沒有字色（不到 1%）；「一」在線裡，露出來的部分看得見。"""
    import numpy
    if run["turned"] or {item[0] for item in run["bad"]} != {"一"} or len(run["bad"]) * 2 > len(run["measured"][0]):
        return []
    digit = "0-9０-９〇零一二三四五六七八九兩"
    if re.search(f"[{digit}十百千萬億第]一|一[{digit}]", bare(run["whole"])):       # 看整句，數字拆成兩段也算
        return []
    area = _pixels(run["box"], *pictures[2].size, pad=2)
    if not area:
        return []
    seen, under, ink = (numpy.asarray(view.crop(area)).astype("int16") for view in pictures)
    mine = (_whose(ink) == _number(run)) & (ink[..., 0] <= 102)
    plain = mine & (abs(seen - under).max(axis=2) > DRAWN)
    if not plain.any():
        return []
    alike = abs(under - numpy.median(seen[plain], axis=0)).max(axis=2) <= DRAWN / 2      # 拿掉字以後，還和字同色的地方
    for cell in run["cells"]:
        if cell[0] != "一":
            continue
        spot = (slice(None), slice(max(0, round(cell[1]) - area[0]), max(0, round(cell[3]) - area[0])))
        crossed = alike[spot].mean(axis=1) >= 0.95                 # 這一列從左到右都是線
        bands = [len(part) for part in "".join("#" if row else " " for row in crossed).split()]
        if not 1 <= len(bands) <= 2 or max(bands) > 0.2 * run["size"] or sum(bands) > 0.25 * run["size"] or (
                alike[spot] & ~crossed[:, None]).mean() > 0.01 or (mine[spot] & ~plain[spot] & ~crossed[:, None]).sum() > 0.1 * mine[spot].sum() or not (mine[spot] & crossed[:, None]).any():
            return []
    return run["bad"]


def compare_artifact(artifact, full, runs, digest):
    """成品和 SVG 重畫的樣子是否同一份；回傳 (問題, 提醒)。

    --rasterize 產的 PNG 記著 SVG 的雜湊：雜湊不同時一個像素都不能差；相同或沒記（轉成 JPEG、WebP、別台電腦）時容許壓縮與
    邊緣反鋸齒的細微差異。JPEG 與 WebP 會把顏色存成一半解析度，彩色的字邊緣一定會變，所以重畫圖也轉一次再比。
    比的是整張圖，多一列、少一列、長條變短都看得到。"""
    import numpy
    from PIL import Image
    with Image.open(artifact) as a, Image.open(full) as b:
        lossless, tag = a.format == "PNG", getattr(a, "text", {}).get(SVG_TAG) if a.format == "PNG" else None
        got, wanted = numpy.asarray(a.convert("RGB")).astype("int16"), [b.convert("RGB")]
    if not lossless:
        again = io.BytesIO()
        wanted[0].save(again, "JPEG", quality=95, subsampling=2)
        wanted.append(Image.open(again))
    notes = [f"圖上有小於 {TELLABLE}px 的字，沒有來源雜湊時看不出改了一個字；用 --rasterize 產的 PNG 核對"] if tag is None and any(
        run["size"] < TELLABLE for run in runs) else []
    high, wide = got.shape[0] // 8 * 8, got.shape[1] // 8 * 8
    clump = tiles = shifted = True
    for want in wanted:                 # 和其中一份一樣就算一樣
        apart = got - numpy.asarray(want).astype("int16")
        if not apart.any():
            return [], []
        grey = apart @ numpy.array([0.299, 0.587, 0.114], dtype="float32")
        clump = clump & (numpy.abs(grey[:-1, :-1] + grey[1:, :-1] + grey[:-1, 1:] + grey[1:, 1:]) / 4 > CHANGED)
        blocks = numpy.asarray(want)[:high, :wide].reshape(high // 8, 8, wide // 8, 8, 3)
        flat = (blocks.max(axis=(1, 3)).astype("int16") - blocks.min(axis=(1, 3))).max(axis=2) <= 4
        colour = numpy.abs(apart[:high, :wide].reshape(high // 8, 8, wide // 8, 8, 3).mean(axis=(1, 3))).max(axis=2)
        tiles, shifted = tiles & (colour > CHANGED_COLOUR), shifted & flat & (colour > SHIFTED_COLOUR)
    spots = [(x, y) for y, x in numpy.argwhere(clump)] + [(x * 8 + 4, y * 8 + 4) for y, x in numpy.argwhere(tiles)]
    if not spots and (tag is None or tag == digest):
        if shifted.sum() >= SHIFTED_TILES:
            y, x = numpy.argwhere(shifted)[0] * 8
            notes.append(f"有一塊顏色和 SVG 差一點（約從 x {x}、y {y} 起），請確認是不是改過顏色沒重轉")
        return [], notes
    spots = spots or [(x, y) for y, x in numpy.argwhere(apart.any(axis=2))]
    points = numpy.array(spots)
    names, loose = [], numpy.ones(len(points), dtype=bool)
    for run in runs:
        left, top, right, bottom = (run["box"][0] - 2, run["box"][1] - 2, run["box"][2] + 2, run["box"][3] + 2)
        inside = (points[:, 0] >= left) & (points[:, 0] <= right) & (points[:, 1] >= top) & (points[:, 1] <= bottom)
        if inside.any():
            names.append(f"「{run['text'][:14]}」")
        loose &= ~inside
    if loose.any():
        x, y = points[loose][0]
        names.append(f"圖形或多出來的內容（約在 x {x}、y {y}）")
    return ["成品和 SVG 不一樣（多半是改過規格或 SVG、PNG 沒重轉）：" + _names(names)], []


def tag_png(source, digest):
    """PNG 內容加上來源 SVG 的雜湊（寫在 IHDR 後面，像素不動）。"""
    data = Path(source).read_bytes()
    body = b"tEXt" + SVG_TAG.encode("ascii") + b"\0" + digest.encode("ascii")
    return data[:33] + struct.pack(">I", len(body) - 4) + body + struct.pack(">I", zlib.crc32(body)) + data[33:]


def keep_failure(full):
    """沒過的截圖搬到固定的暫存資料夾，只留最近 KEEP_FAILURES 份。"""
    folder = Path(tempfile.gettempdir()) / "infographic_failed"
    folder.mkdir(exist_ok=True)
    target = folder / f"{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns() % 10**9:09d}.png"
    shutil.move(str(full), str(target))
    for old in sorted(folder.glob("*-*-*.png"))[:-KEEP_FAILURES]:
        old.unlink(missing_ok=True)
    return target


def is_blank(artifact):
    from PIL import Image
    with Image.open(artifact) as image:
        return all(high - low <= 2 for low, high in image.convert("RGB").getextrema())


def ocr_lines(image):
    """用 doc-to-md 的本機 OCR 讀圖上的字；沒裝或讀不了回傳 None，讀不到字回傳空清單。"""
    tool = shutil.which("doc-to-md")
    if not tool:
        return None
    with tempfile.TemporaryDirectory(prefix="infographic_ocr_", ignore_cleanup_errors=True) as folder:
        try:
            done = subprocess.run([tool, str(Path(image).resolve()), "--ocr", "force", "-o", folder],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired):
            return None
        bodies = [body for path in Path(folder).rglob("*.md") for body in re.findall(
            r"<!-- doc-md-body: \d+ -->(.*?)<!-- /doc-md-body", path.read_text(encoding="utf-8", errors="replace"), re.S)]
        if not bodies and done.returncode and "沒有抽到文字" not in done.stdout + done.stderr:
            return None
    return [line.strip() for body in bodies for line in body.splitlines()
            if re.search(r"\w", line) and not line.lstrip().startswith(("<!--", "!["))]


def _plain(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", _core(text.strip()))).casefold()


def ocr_warnings(lines, required):
    """圖上讀到的字和規格比：漏的、多的、像錯字的。OCR 會自己把錯字讀成正字，沒提醒不代表沒有錯字。"""
    joined, allowed = "".join(map(_plain, lines)), "".join(map(_plain, required))
    extra = [line for line in lines if len(_plain(line)) >= 2 and _plain(line) not in allowed]
    warnings = []
    for text in dict.fromkeys(required):
        if _plain(text) in joined:
            continue
        near = max(extra, key=lambda line: SequenceMatcher(None, _plain(line), _plain(text)).ratio(), default="")
        if near and SequenceMatcher(None, _plain(near), _plain(text)).ratio() >= 0.6:
            warnings.append(f"圖上讀到「{near[:24]}」，規格是「{text[:24]}」，請逐字看")
            extra = [line for line in extra if line != near]
        else:
            warnings.append(f"圖上讀不到「{text[:24]}」，請逐字看")
    if extra:
        warnings.append("圖上有規格沒有的字：" + "、".join(dict.fromkeys(extra))[:120])
    return warnings
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_RENDER_AUDIT_PY_CFE58AF21B

# visual-prompt-kit/scripts/infographic_stops.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_stops.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/infographic_stops.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_STOPS_PY_86EA6E9DAF'
"""封存的擋項判斷（2026-12-28 提交版），逐字搬過來，不要改：測試核對這個檔的雜湊。

它說不擋的，成品一定過；它說要擋的，infographic_render_audit 再實際量一次，也說有問題才擋。
要放寬就改那邊的量法。要多擋一種東西才動這裡：先用一百份以上正常內容確認不會誤擋，再更新測試裡的雜湊。
"""
import json
import math
import re
from collections import Counter

UNREADABLE = 3.0         # 低於這個對比，大字也讀不出來
COMFORTABLE = 4.5        # 內文對比門檻
DRAWN = 40               # 畫面上的顏色和 SVG 寫的差不到這麼多，才算照寫的畫出來
BAD_SHARE = 1 / 3        # 一個字的邊緣有這麼多像素讀不出來，這個字就算壞了
WEAK_SHARE = 0.10        # 一段字有這麼多像素不到 COMFORTABLE 就提醒


def _pixels(box, width, height, pad=0):
    left, top = max(0, math.floor(box[0] - pad)), max(0, math.floor(box[1] - pad))
    right, bottom = min(width, math.ceil(box[2] + pad)), min(height, math.ceil(box[3] + pad))
    return (left, top, right, bottom) if right > left and bottom > top else None


def bare(text):
    return re.sub(r"\s+", "", text)


def missing_texts(required, lines):
    """規格要求、但 lines（圖上一行一行的字）裡找不到的字串；空白、換行不算差異，同一句要求兩次就要有兩次。
    先扣掉包含它的較長字串，「甲班: 9 分」不會被「超甲班: 9 分」頂替。一行一行找；找不到才把各行黏起來找（一句話折成好幾行），
    否則「早睡」「早起」兩行黏起來會被當成另一句「早睡早起」。"""
    wanted, lines, absent = Counter(map(bare, required)), [bare(line) for line in lines], []
    written = {bare(text): text.strip() for text in required}
    for text, times in wanted.items():
        for pool in ("\n".join(lines), "".join(lines)):
            for longer in sorted(wanted, key=len, reverse=True):
                if longer != text and text in longer:
                    pool = pool.replace(longer, "\n")
            if pool.count(text) >= times:
                break
        else:
            absent.append(written[text])
    return absent


def _core(text):
    return re.sub(r"^(?:\d+[.、)]\s*|[・•·]\s*)", "", text)


def _names(texts):
    unique = list(dict.fromkeys(texts))
    return "、".join(unique[:4]) + (f"等 {len(unique)} 處" if len(unique) > 4 else "")


def _planned(run, required, allowed):
    """這段字是不是規格要的（字被拆成好幾個 tspan 也算）；座標軸數字這類額外的字不算。"""
    for text in (run["whole"], run["text"]):
        core = bare(_core(text))
        if core in required or (len(core) >= 2 and core in allowed) or any(wanted in bare(text) for wanted in required):
            return True
    return False


def _luminance(pixels):
    import numpy
    steps = numpy.arange(256) / 255
    table = numpy.where(steps <= 0.04045, steps / 12.92, ((steps + 0.055) / 1.055) ** 2.4).astype("float32")
    return table[pixels] @ numpy.array([0.2126, 0.7152, 0.0722], dtype="float32")


def _legibility(run, shown, bare_view, words):
    """這段字每個字的邊緣像素有多少讀不出來：[(字, 讀不出來的比例, 對比中位數)]，以及整段不到 COMFORTABLE 的比例。"""
    import numpy
    from PIL import Image, ImageFilter
    reach = max(2, round(run["size"] * 0.05))
    area = _pixels(run["box"], *shown.size, pad=reach + 2)
    if not area:
        return [], 0.0
    front, back = (_luminance(numpy.asarray(view.crop(area))) for view in (shown, bare_view))
    contrast = (numpy.maximum(front, back) + 0.05) / (numpy.minimum(front, back) + 0.05)
    # 附近 reach 像素內最清楚的筆畫：細字的邊緣像素本來就淡，描邊字靠旁邊的描邊就讀得出來
    near = numpy.asarray(Image.fromarray(numpy.minimum(contrast * 12, 255).astype("uint8")).filter(
        ImageFilter.MaxFilter(2 * reach + 1))) / 12
    ink = numpy.asarray(words.crop(area)).astype("int32")
    cover = 255 - ink[..., 0]
    solid = cover >= 153
    _, green, blue = (int(n) for n in re.findall(r"\d+", run["colour"])[:3])
    mine = solid & (abs(ink[..., 1] - (255 - cover + cover * green // 255)) <= 8) & (
        abs(ink[..., 2] - (255 - cover + cover * blue // 255)) <= 8)
    inside = numpy.asarray(Image.fromarray(solid.astype("uint8") * 255).filter(ImageFilter.MinFilter(3))) > 0
    edge = mine & ~inside
    letters, values = [], []
    for letter, left, top, right, bottom in run["cells"]:
        columns = slice(max(0, round(left) - area[0]), max(0, round(right) - area[0]))
        rows = slice(max(0, round(top) - area[1]), max(0, round(bottom) - area[1])) if run["turned"] else slice(None)
        here = near[rows, columns][edge[rows, columns]]
        if here.size >= 3:                  # 表情符號不吃指定顏色，量不到就不判斷
            letters.append((letter, float((here < UNREADABLE).mean()), float(numpy.median(here))))
            values.append(here)
    return letters, float((numpy.concatenate(values) < COMFORTABLE).mean()) if values else 0.0


def _drawn(run, words, pad):
    """(截圖範圍, 這段字的筆畫, 所有字的筆畫)；筆畫由參考圖的識別色認出來。"""
    import numpy
    area = _pixels(run["box"], *words.size, pad=pad)
    if not area:
        return None, None, None
    ink = numpy.asarray(words.crop(area)).astype("int32")
    cover = 255 - ink[..., 0]
    _, green, blue = (int(n) for n in re.findall(r"\d+", run["colour"])[:3])
    return area, (cover >= 153) & (abs(ink[..., 1] - (255 - cover + cover * green // 255)) <= 8) & (
        abs(ink[..., 2] - (255 - cover + cover * blue // 255)) <= 8), cover > 0


def _ink_inside(run, pictures):
    """斜的字，外框的空角超出畫布，但每一筆都畫在裡面。

    條件：用 transform 轉斜或拉斜（橫排、直排、逐字旋轉都不算）；算出來的墨色範圍在畫布裡；參考圖上真正畫出來的筆畫沒有碰到畫布邊緣，
    而且和算出來的範圍差不到 0.3 個字。"""
    import numpy
    width, height = pictures[2].size if run.get("slanted") and run.get("ink") else (0, 0)
    if not width or run["ink"][0] < 0 or run["ink"][1] < 0 or run["ink"][2] > width or run["ink"][3] > height:
        return False
    area, mine, _ = _drawn(run, pictures[2], 2)
    rows, columns = numpy.nonzero(mine) if area else ((), ())
    if not len(rows):
        return False
    real = [columns.min() + area[0], rows.min() + area[1], columns.max() + area[0] + 1, rows.max() + area[1] + 1]
    return real[0] > 0 and real[1] > 0 and real[2] < width and real[3] < height and all(
        abs(one - two) <= 0.3 * run["size"] + 2 for one, two in zip(real, run["ink"]))


def _outline_carries(run, pictures):
    """字和底的對比不足，但靠描邊讀得出來。

    條件：這個元素自己畫得出描邊（顏色能換成 RGB、不透明、寬度大於 0、和字不同色）；畫面上的描邊和字真的是寫的那兩個顏色
    （被蓋住、變淡就不是）；描邊和字，或描邊和它外側的底，至少一個對比達到 UNREADABLE。外框分好幾層畫時，同一句字疊在一起，
    其中一份成立就算（沿用早上版「墊一份當陰影」的規則）。"""
    import numpy
    from PIL import Image, ImageFilter
    if not run.get("outline"):
        return False
    fill, stroke, wide = json.loads(run["outline"])
    half = wide * run["zoom"] / 2
    area, mine, inked = _drawn(run, pictures[2], math.ceil(half) + 5)
    if not area or not mine.any() or half < 1:
        return False
    seen = numpy.asarray(pictures[0].crop(area))

    def grown(reach):
        return numpy.asarray(Image.fromarray(mine.astype("uint8") * 255).filter(ImageFilter.MaxFilter(2 * reach + 1))) > 0

    def colour(spot):
        return numpy.median(seen[spot], axis=0) if spot.any() else numpy.full(3, 999)

    beyond = colour(grown(math.ceil(half) + 3) & ~grown(math.ceil(half) + 1) & ~inked)
    if max(abs(colour(mine) - fill).max(), abs(colour(grown(max(1, int(half * 0.7))) & ~inked) - stroke).max()) > DRAWN or beyond.max() > 255:
        return False
    edge, letter, ground = (float(_luminance(numpy.array([value], dtype="uint8"))[0]) + 0.05 for value in (stroke, fill, beyond))
    return max(max(edge, other) / min(edge, other) for other in (letter, ground)) >= UNREADABLE


def judge(pictures, runs, spec, required, minimum, optional):
    """(擋的, 提醒, 擋的逐筆：[(哪段字, 問題, 名稱)])；讀不出來的字另外記在 run["stopped"]。"""
    width, height = spec["canvas"]["width"], spec["canvas"]["height"]
    wanted = [bare(text) for text in [*required, *optional]]
    allowed = "\n".join(wanted)
    zones = {section["id"]: section["zone"] for section in spec["sections"]}
    found, stops = {True: {}, False: {}}, []          # 是否擋下 → 問題 → 哪些字

    def note(run, problem, block=True, letters="", always=False):
        if run["pale"]:                     # 浮水印、墊底大字
            return
        name = f"「{run['text'][:14]}」" + (f"的「{letters[:10]}」" if letters else "")
        found[block and (run["planned"] or always)].setdefault(problem, []).append(name)
        if block and (run["planned"] or always):
            stops.append((run, problem, name))

    for run in runs:
        run["planned"], run["measured"] = _planned(run, wanted, allowed), _legibility(run, *pictures)
        run["bad"] = [item for item in run["measured"][0] if item[1] >= BAD_SHARE]
        run["faint"] = bool(run["bad"]) and len(run["bad"]) == len(run["measured"][0])
    extra = list(dict.fromkeys(run["text"] for run in runs if not run["planned"]))
    # 讀不清的字，如果規格要的內容在別處都讀得到，它就是裝飾（淡色大字、陰影），只提醒
    lacking = [bare(text) for text in missing_texts([*required, *optional], [run["text"] for run in runs if not run["bad"]])]
    for run in runs:
        if run["bad"] and not any(bare(_core(run["text"])) in text or text in bare(run["whole"]) for text in lacking):
            run["planned"] = False
        # 一半以上的字都淡、規格沒列，又不是規格某句話的一部分：當成浮水印，不提醒；同一句平鋪好幾份時，壓到深色字的那幾份也算
        run["pale"] = not run["planned"] and bool(run["bad"]) and len(run["bad"]) * 2 >= len(run["measured"][0]) and not any(
            bare(run["text"]) in text for text in lacking)
    marks = {run["text"] for run in runs if run["pale"]}
    for run in runs:
        run["pale"] = run["pale"] or not run["planned"] and run["text"] in marks
    for run in runs:
        left, top, right, bottom = run["box"]
        if (left < -1 or top < -1 or right > width + 1 or bottom > height + 1) and not _ink_inside(run, pictures):
            note(run, "超出畫布，會被切掉")
        if run.get("tofu"):
            note(run, "沒有字型可用，畫成方框或空白；換字或換 font_family", letters=run["tofu"])
        if run["size"] < 1:                 # scale(0) 連寬度都量不到（fit 是空的），規格沒列的字也擋
            note(run, "被縮到看不見（transform 的 scale 是 0 或接近 0）", always=run["fit"] is None)
        elif run["size"] < minimum - 0.5:
            note(run, f"縮放後不到 {minimum}px，縮圖看不清")
        if run["flipped"]:
            note(run, "左右或上下顛倒")
        if run["fit"] is not None and run["fit"] < 0.7:
            note(run, "被壓扁或字和字疊在一起")
        letters, weak = run["measured"]
        if not run["bad"] and weak >= WEAK_SHARE:
            note(run, f"有一部分對比不到 {COMFORTABLE}:1，請看原尺寸與縮圖", block=False)
        zone = zones.get(run["section"])
        if zone and not run["turned"] and (left < zone["x"] - 2 or right > zone["x"] + zone["width"] + 2):
            note(run, f"左右超出自己的區塊 {run['section']}", block=False)
    for run in runs:
        run["carried"] = [item for item in run["bad"] if item[2] >= 1.2] if run["bad"] and _outline_carries(run, pictures) else []      # 和底幾乎同色（看不到）的不算
    for run in runs:
        clear_twin = any(other is not run and other["text"] == run["text"] and len(other["bad"]) == len(other["carried"])      # 同一段字墊一份淡色當陰影
                         and _touch(other["box"], run["box"]) for other in runs)
        if run["bad"] and not clear_twin:
            excused = run["carried"]
            stopped = run["stopped"] = [item for item in run["bad"] if item not in excused]
            if excused:
                note(run, f"和底的對比不到 {UNREADABLE:g}:1，靠描邊才讀得出來，請看原尺寸與縮圖", block=False, letters="".join(item[0] for item in excused))
            if stopped:
                some = "" if run["faint"] and not excused else "".join(letter for letter, _, _ in stopped)
                gone = all(middle < 1.2 for _, _, middle in stopped)
                note(run, "看不到（藏起來、透明、被蓋住、被裁掉或和底色幾乎同色）" if gone else
                     f"對比不到 {UNREADABLE:g}:1，讀不出來；換文字色、換底圖或加底框", letters=some)
    for index, one in enumerate(runs):
        for other, two in enumerate(runs[index + 1:], index + 1):      # 兩段都是規格的字才在這裡擋，其他的疊字由 infographic_hints 提醒
            if one["turned"] or two["turned"] or one["text"] == two["text"] or not (one["planned"] and two["planned"]):
                continue
            a, b = one["box"], two["box"]
            across, down = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            small = min(one["size"], two["size"])
            if across > 0.3 * small and down > 0.2 * small:
                note(one, f"和「{two['text'][:14]}」疊在一起")
                one.setdefault("told", []).append(other)
    errors, warnings = ([_names(names) + problem for problem, names in found[block].items()] for block in (True, False))
    if extra:
        warnings.append("SVG 有規格沒列的文字，請確認不是多出來的字或數字：" + "、".join(extra)[:120])
    return errors, warnings, stops


def _touch(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_INFOGRAPHIC_STOPS_PY_86EA6E9DAF

# visual-prompt-kit/scripts/recommend_styles.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/recommend_styles.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/recommend_styles.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_RECOMMEND_STYLES_PY_9BAF6A1A56'
#!/usr/bin/env python3
"""Recommend candidate visual styles from a local style library.

The library is external data (see references/style-library.md); this script never
ships one. It filters by scene tags and category, balances the shortlist across
categories and origins, and prints preview image paths so the calling agent can
show them to the user.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

DEFAULT_DIRS = [
    os.environ.get("VISUAL_STYLE_LIBRARY", ""),
    "~/.codex/memories/../knowledge/card-style-library",
]


def resolve_library(explicit: str | None) -> Path:
    cands = [explicit] if explicit else DEFAULT_DIRS
    for c in cands:
        if not c:
            continue
        p = Path(c).expanduser().resolve()
        if p.is_file():
            p = p.parent
        if (p / "styles.yaml").is_file():
            return p
    tried = ", ".join(str(Path(c).expanduser().resolve()) for c in cands if c) or "(none)"
    sys.exit(
        f"style library not found. tried: {tried}\n"
        "pass --library <dir containing styles.yaml>, or set VISUAL_STYLE_LIBRARY."
    )


def load(lib: Path) -> list[dict]:
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML required. install it, or run with an interpreter that has it.")
    data = yaml.safe_load((lib / "styles.yaml").read_text(encoding="utf-8"))
    styles = data.get("styles") if isinstance(data, dict) else None
    if not styles:
        sys.exit(f"no 'styles' list in {lib / 'styles.yaml'}")
    for s in styles:
        rel = s.get("preview") or f"previews/{int(s['id']):03d}.jpg"
        p = lib / rel
        s["_preview"] = str(p) if p.is_file() else ""
    return styles


def shortlist(styles, scenes, category, exclude, count):
    """Filter, score, then interleave by category so the shortlist stays varied."""
    pool = [s for s in styles if int(s["id"]) not in exclude]
    if category:
        pool = [s for s in pool if s.get("category") == category]
    if scenes:
        scored = []
        for s in pool:
            hits = len(set(scenes) & set(s.get("scenes") or []))
            if hits:
                scored.append((-hits, int(s["id"]), s))
        pool = [s for _, _, s in sorted(scored, key=lambda t: (t[0], t[1]))]

    buckets: dict[tuple, list] = {}
    for s in pool:
        buckets.setdefault((s.get("category"), s.get("origin")), []).append(s)
    out, keys = [], list(buckets)
    while len(out) < count and any(buckets[k] for k in keys):
        for k in keys:
            if buckets[k] and len(out) < count:
                out.append(buckets[k].pop(0))
    return out


def render(rows, as_json):
    if as_json:
        print(json.dumps(
            [{k: v for k, v in r.items() if not k.startswith("_")}
             | {"preview_path": r.get("_preview", "")} for r in rows],
            ensure_ascii=False, indent=2))
        return
    if not rows:
        print("no matching style. widen --scenes, drop --category, or clear --exclude.")
        return
    for n, s in enumerate(rows, 1):
        print(f"{n}. #{s['id']} {s.get('name_zh','')}（{s.get('category','')}）")
        print(f"   場景：{'、'.join(s.get('scenes') or []) or '-'}")
        print(f"   特徵：{'、'.join(s.get('chars') or []) or '-'}")
        print(f"   預覽：{s.get('_preview') or '(缺預覽圖)'}")
    print(f"\n排除本批請加：--exclude {','.join(str(s['id']) for s in rows)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--library")
    ap.add_argument("--scenes", default="", help="comma separated scene tags")
    ap.add_argument("--category", default="")
    ap.add_argument("--exclude", default="", help="comma separated ids already shown")
    ap.add_argument("--count", type=int, default=5)
    ap.add_argument("--id", type=int, help="dump one style in full, including prompt")
    ap.add_argument("--list-scenes", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    lib = resolve_library(a.library)
    styles = load(lib)

    if a.list_scenes:
        scenes = sorted({t for s in styles for t in (s.get("scenes") or [])})
        cats = sorted({s.get("category") for s in styles if s.get("category")})
        print("scenes:", "、".join(scenes))
        print("categories:", "、".join(cats))
        print("total styles:", len(styles))
        return

    if a.id is not None:
        hit = next((s for s in styles if int(s["id"]) == a.id), None)
        if not hit:
            sys.exit(f"id {a.id} not in library")
        render([hit], True) if a.json else print(
            f"#{hit['id']} {hit.get('name_zh','')}（{hit.get('category','')}）\n"
            f"場景：{'、'.join(hit.get('scenes') or [])}\n"
            f"特徵：{'、'.join(hit.get('chars') or [])}\n"
            f"預覽：{hit.get('_preview') or '(缺預覽圖)'}\n\n"
            f"{hit.get('prompt','')}")
        return

    scenes = [x.strip() for x in a.scenes.split(",") if x.strip()]
    exclude = {int(x) for x in a.exclude.replace(" ", "").split(",") if x}
    render(shortlist(styles, scenes, a.category.strip(), exclude, a.count), a.json)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_RECOMMEND_STYLES_PY_9BAF6A1A56
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/recommend_styles.py"

# visual-prompt-kit/scripts/validate_carousel_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_APPROVALS_PY_26251E7F86'
#!/usr/bin/env python3
"""Block a carousel final-image handoff until its three approvals are recorded."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_APPROVALS = ("首張展示提案", "文本大綱", "全套提示詞")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證輪播圖卡是否已完成前三道使用者確認，可進入正式生圖。"
    )
    parser.add_argument(
        "approval_log",
        type=Path,
        help="任務的 briefs/approval-log.md 路徑。",
    )
    parser.add_argument(
        "--during-generation",
        action="store_true",
        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。",
    )
    return parser.parse_args(argv)


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    approval_log = args.approval_log
    if not approval_log.is_file():
        print(f"無法正式生圖：找不到確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    duplicated = duplicated_labels(content, (*REQUIRED_APPROVALS, "正式生圖"))
    if duplicated:
        print("無法正式生圖：確認紀錄裡以下關卡出現不只一行，請只保留一行目前狀態：")
        for label in duplicated:
            print(f"- {label}")
        return 1
    incomplete = [
        label
        for label in REQUIRED_APPROVALS
        if approval_status(content, label) != "confirmed"
    ]
    if incomplete:
        print("無法正式生圖：以下關卡尚未獲使用者明確確認：")
        for label in incomplete:
            print(f"- {label}")
        return 1

    final_status = approval_status(content, "正式生圖")
    allowed = ("not-started", "in-progress") if args.during_generation else ("not-started",)
    if final_status not in allowed:
        print(
            "無法啟動新的正式生圖交棒："
            f"「正式生圖」目前狀態為 {final_status or '缺少狀態'}。"
        )
        return 1

    print("PASS：前三道確認均已完成，可交棒 image-generator 正式生圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_APPROVALS_PY_26251E7F86
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_approvals.py"

# visual-prompt-kit/scripts/validate_carousel_outline.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_outline.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_outline.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_OUTLINE_PY_140BB2E0D3'
#!/usr/bin/env python3
"""Validate the editable text-outline contract for carousel Gate 2."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_FIELDS = (
    "主標題",
    "副標題",
    "核心金句",
    "內文重點／內容說明",
    "氣氛裝飾文字",
)
LOW_DENSITY_MIN_SLIDES = 8
LOW_DENSITY_MAX_SLIDES = 12
SLIDE_HEADER = re.compile(r"(?m)^## Slide (\d{2})\s*$")
TEXT_SECTION = re.compile(r"(?m)^### 1\. 文本內容\s*$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證輪播圖卡第 2 關的逐張可校稿文本大綱。"
    )
    parser.add_argument(
        "outline_file",
        type=Path,
        help="第 2 關文本大綱 Markdown 檔案。",
    )
    parser.add_argument(
        "--placement",
        choices=("carousel", "carousel-info"),
        required=True,
        help="carousel 為低密度；carousel-info 為高密度。",
    )
    return parser.parse_args()


def split_slides(content: str) -> list[tuple[str, str]]:
    matches = list(SLIDE_HEADER.finditer(content))
    slides: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        slides.append((match.group(1), content[match.end() : end]))
    return slides


def validate_slides(placement: str, slides: list[tuple[str, str]]) -> list[str]:
    errors: list[str] = []
    if not slides:
        return ["找不到 `## Slide 01` 格式的逐張文本大綱。"]
    if placement == "carousel" and not (
        LOW_DENSITY_MIN_SLIDES <= len(slides) <= LOW_DENSITY_MAX_SLIDES
    ):
        errors.append(
            "低密度輪播圖卡必須為 "
            f"{LOW_DENSITY_MIN_SLIDES}–{LOW_DENSITY_MAX_SLIDES} 張；目前為 {len(slides)} 張。"
        )

    for slide_number, body in slides:
        prefix = f"Slide {slide_number}"
        if placement == "carousel" and not TEXT_SECTION.search(body):
            errors.append(f"{prefix} 缺少六段結構中的 `### 1. 文本內容`。")
        for field in REQUIRED_FIELDS:
            inline_value = re.compile(
                rf"(?m)^[ \t]*-[ \t]*{re.escape(field)}：[ \t]*\S+"
            )
            nested_value = re.compile(
                rf"(?m)^[ \t]*-[ \t]*{re.escape(field)}：[ \t]*$\n^[ \t]+-[ \t]+\S+"
            )
            if not inline_value.search(body) and not nested_value.search(body):
                errors.append(f"{prefix} 缺少或留白必要欄位：{field}。")
    return errors


def main() -> int:
    args = parse_args()
    outline_path = args.outline_file.resolve()
    if not outline_path.is_file():
        print(f"文本大綱驗證失敗：找不到檔案：{outline_path}")
        return 1

    slides = split_slides(outline_path.read_text(encoding="utf-8"))
    errors = validate_slides(args.placement, slides)
    if errors:
        print("文本大綱驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    density = "低密度" if args.placement == "carousel" else "高密度"
    range_note = "，符合 8–12 張範圍" if args.placement == "carousel" else ""
    print(
        f"PASS：{density}輪播圖卡第 2 關共有 {len(slides)} 張{range_note}，"
        "逐張五個文本欄位完整。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_OUTLINE_PY_140BB2E0D3

# visual-prompt-kit/scripts/validate_carousel_prompt_plan.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_prompt_plan.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_prompt_plan.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_PROMPT_PLAN_PY_4EE16C84BE'
#!/usr/bin/env python3
"""Verify that a Gate 2 text outline and its internal prompt plan cover the same slides."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SLIDE_HEADER = re.compile(r"(?m)^## Slide (\d{2})\s*$")
PROMPT_BLOCK = re.compile(r"(?ms)^## Slide (\d{2})\s*$.*?^```text\s*$.*?^```\s*$")
PROMPT_BODY_BLOCK = re.compile(
    r"(?ms)^## Slide (?P<number>\d{2})\s*$.*?^```text\s*$\n(?P<body>.*?)^```\s*$"
)

HIGH_DENSITY_PROMPT_SECTIONS = (
    "【任務與畫布】",
    "【共用視覺 DNA】",
    "【本張文字（逐字）】",
    "【本張視覺方向】",
    "【設計自由度】",
    "【不可違反與驗收】",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證輪播第 2 關內部提示詞計畫與文本大綱張次一致。"
    )
    parser.add_argument(
        "outline_file",
        type=Path,
        help="第 2 關文本大綱 Markdown 檔案。",
    )
    parser.add_argument(
        "prompt_plan_file",
        type=Path,
        help="未展示給使用者的完整提示詞計畫檔案。",
    )
    parser.add_argument(
        "--placement",
        choices=("carousel", "carousel-info"),
        required=True,
        help="carousel 為低密度；carousel-info 為高密度。",
    )
    parser.add_argument(
        "--require-structured-high-density",
        action="store_true",
        help=(
            "要求高密度提示詞的每張 text codeblock 都使用六段輕量結構；"
            "既有舊任務未指定此旗標時仍可做張次相容性驗證。"
        ),
    )
    return parser.parse_args()


def slide_numbers(content: str) -> list[str]:
    return SLIDE_HEADER.findall(content)


def main() -> int:
    args = parse_args()
    outline_path = args.outline_file.resolve()
    plan_path = args.prompt_plan_file.resolve()
    errors: list[str] = []
    if not outline_path.is_file():
        errors.append(f"找不到文本大綱：{outline_path}")
    if not plan_path.is_file():
        errors.append(f"找不到內部提示詞計畫：{plan_path}")
    if errors:
        print("提示詞計畫驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    outline_numbers = slide_numbers(outline_path.read_text(encoding="utf-8"))
    plan_content = plan_path.read_text(encoding="utf-8")
    plan_numbers = slide_numbers(plan_content)
    complete_prompt_numbers = PROMPT_BLOCK.findall(plan_content)
    prompt_bodies = re.findall(r"(?ms)^```text\s*$\n(.*?)^```\s*$", plan_content)

    if not outline_numbers:
        errors.append("文本大綱沒有任何 `## Slide 01` 區塊。")
    if args.placement == "carousel" and not (8 <= len(outline_numbers) <= 12):
        errors.append(
            "低密度輪播圖卡必須為 8–12 張；"
            f"文本大綱目前為 {len(outline_numbers)} 張。"
        )
    if outline_numbers != plan_numbers:
        errors.append(
            "文本大綱與內部提示詞計畫的張次不一致："
            f"大綱={outline_numbers}；計畫={plan_numbers}。"
        )
    if plan_numbers != complete_prompt_numbers:
        errors.append("每張內部提示詞計畫都必須有一個完整的 `text` codeblock。")
    if len(prompt_bodies) != len(plan_numbers) or any(not body.strip() for body in prompt_bodies):
        errors.append("每張內部提示詞計畫的 `text` codeblock 都必須包含完整提示詞。")
    if args.placement == "carousel" and "### 5. 規格與風格" not in plan_content:
        errors.append("低密度內部提示詞計畫缺少五層 Brief 的 `### 5. 規格與風格`。")
    if args.require_structured_high_density:
        if args.placement != "carousel-info":
            errors.append("`--require-structured-high-density` 只適用於 carousel-info。")
        else:
            prompt_by_slide = {
                match.group("number"): match.group("body")
                for match in PROMPT_BODY_BLOCK.finditer(plan_content)
            }
            for number in plan_numbers:
                body = prompt_by_slide.get(number, "")
                missing_sections = [
                    section
                    for section in HIGH_DENSITY_PROMPT_SECTIONS
                    if section not in body
                ]
                if missing_sections:
                    errors.append(
                        f"Slide {number} 缺少高密度六段提示詞區塊："
                        + "、".join(missing_sections)
                    )

    if errors:
        print("提示詞計畫驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    structure_note = (
        "，並符合高密度六段輕量結構"
        if args.require_structured_high_density
        else ""
    )
    print(
        f"PASS：{args.placement} 的 {len(plan_numbers)} 張內部提示詞計畫已與文本大綱逐張對應"
        f"{structure_note}。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_PROMPT_PLAN_PY_4EE16C84BE

# visual-prompt-kit/scripts/validate_carousel_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_WORKFLOW_PY_02DAF407B1'
#!/usr/bin/env python3
"""Validate the mandatory four-gate workflow for both carousel placements."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "首張展示提案確認",
        "文本大綱確認",
        "全套提示詞確認",
        "正式生圖",
        "不得跳過任何確認關卡",
        "briefs/approval-log.md",
        "輪播文本大綱共同欄位與一次規劃規則",
        "scripts/validate_carousel_outline.py",
        "scripts/validate_carousel_prompt_plan.py",
        "固定 8–12 張",
        "scripts/validate_carousel_approvals.py",
        "validate_image_aspect.py --ratio 4:5",
    ),
    "references/placements/carousel.md": (
        "Slide 01 展示圖",
        "## 第 2 關：文本大綱確認",
        "## 第 3 關：全套提示詞確認",
        "## 第 4 關：正式生圖",
        "briefs/approval-log.md",
        "六段正式輸出結構中的第 2 項",
        "scripts/validate_carousel_outline.py",
        "scripts/validate_carousel_prompt_plan.py",
        "scripts/validate_carousel_approvals.py",
    ),
    "references/placements/carousel-info.md": (
        "Slide 01 展示圖",
        "### 第 2 關：文本大綱確認",
        "### 第 3 關：全套提示詞確認",
        "### 第 4 關：正式生圖",
        "briefs/approval-log.md",
        "共同五欄位",
        "scripts/validate_carousel_outline.py",
        "scripts/validate_carousel_prompt_plan.py",
        "scripts/validate_carousel_approvals.py",
        "六段輕量結構",
        "--require-structured-high-density",
        "validate_image_aspect.py --ratio 4:5",
    ),
    "references/handoff-contracts.md": (
        "第 1 關首張展示",
        "第 4 關正式生圖",
        "都標為 `confirmed`",
        "scripts/validate_carousel_approvals.py",
    ),
    "assets/carousel-approval-log-template.md": (
        "首張展示提案：pending",
        "文本大綱：pending",
        "全套提示詞：pending",
        "正式生圖：not-started",
        "scripts/validate_carousel_approvals.py",
    ),
}

FORBIDDEN_MARKERS = {
    "references/placements/carousel.md": (
        "自動交棒 `image-generator` 執行全套實體生圖",
        "大綱確認 ➔ 產出全套 N 張五層架構 Briefs 文件（`carousel-full.md`） ➔ 自動交棒",
    ),
    "references/placements/carousel-info.md": (
        "## 第二輪：組裝生圖交付版本",
        "內容未經確認不得進入第二輪",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證低密度與高密度輪播圖卡的四道確認關卡。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="visual-prompt-kit 套件根目錄；預設為本腳本所在套件。",
    )
    return parser.parse_args()


def validate_required_markers(root: Path) -> list[str]:
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue

        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")
    return errors


def validate_forbidden_markers(root: Path) -> list[str]:
    errors: list[str] = []
    for relative_path, markers in FORBIDDEN_MARKERS.items():
        content = (root / relative_path).read_text(encoding="utf-8")
        for marker in markers:
            if marker in content:
                errors.append(f"{relative_path} 仍保留過時流程：{marker}")
    return errors


def main() -> int:
    root = parse_args().root.resolve()
    errors = validate_required_markers(root) + validate_forbidden_markers(root)
    if errors:
        print("輪播流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：輪播圖卡保有四道確認關卡、可校稿文本大綱與一次規劃規則；低密度固定 8–12 張。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CAROUSEL_WORKFLOW_PY_02DAF407B1
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_carousel_workflow.py"

# visual-prompt-kit/scripts/validate_concept_card_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_APPROVALS_PY_48A1C5983B'
#!/usr/bin/env python3
"""Block Concept Card image handoff until all required approvals are recorded."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


V4_REQUIRED_APPROVALS = (
    "視覺語言與 DNA",
    "DNA 合併圖像方案與比例",
    "最終 Concept Card Prompt",
)
V3_REQUIRED_APPROVALS = (
    "視覺語言與 DNA",
    "DNA 合併圖像方案與比例",
    "內容圖面示意",
    "最終 Concept Card Prompt",
)
V2_REQUIRED_APPROVALS = ("視覺隱喻方案", "風格與圖面示意", "最終 Concept Card Prompt")
LEGACY_REQUIRED_APPROVALS = ("風格錨點", "視覺隱喻方案", "最終 Concept Card Prompt")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Concept Card 是否完成必要確認，可進入正式生圖。"
    )
    parser.add_argument(
        "approval_log",
        type=Path,
        help="任務的 briefs/concept-card-approval-log.md 路徑。",
    )
    parser.add_argument(
        "--during-generation",
        action="store_true",
        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。",
    )
    return parser.parse_args(argv)


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    approval_log = args.approval_log
    if not approval_log.is_file():
        print(f"無法正式生圖：找不到確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    if "流程版本：v4" in content:
        required_approvals = V4_REQUIRED_APPROVALS
    elif "流程版本：v3" in content:
        required_approvals = V3_REQUIRED_APPROVALS
    elif "流程版本：v2" in content:
        required_approvals = V2_REQUIRED_APPROVALS
    else:
        required_approvals = LEGACY_REQUIRED_APPROVALS
    duplicated = duplicated_labels(content, (*required_approvals, "正式生圖"))
    if duplicated:
        print("無法正式生圖：確認紀錄裡以下關卡出現不只一行，請只保留一行目前狀態：")
        for label in duplicated:
            print(f"- {label}")
        return 1
    incomplete = [
        label
        for label in required_approvals
        if approval_status(content, label) != "confirmed"
    ]
    if incomplete:
        print("無法正式生圖：以下關卡尚未獲使用者明確確認：")
        for label in incomplete:
            print(f"- {label}")
        return 1

    final_status = approval_status(content, "正式生圖")
    allowed = ("not-started", "in-progress") if args.during_generation else ("not-started",)
    if final_status not in allowed:
        print(
            "無法啟動新的正式生圖交棒："
            f"「正式生圖」目前狀態為 {final_status or '缺少狀態'}。"
        )
        return 1

    print("PASS：Concept Card 所有必要確認均已完成，可交棒 image-generator 正式生圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_APPROVALS_PY_48A1C5983B

# visual-prompt-kit/scripts/validate_concept_card_proposals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_proposals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_proposals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_PROPOSALS_PY_B65D68375D'
#!/usr/bin/env python3
"""Validate reviewable Concept Card DNA-merged proposals before preview generation."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_SECTIONS = (
    "### 0. 設計定位",
    "### 1. 圖中文字腳本",
    "### 2. 視覺隱喻與語意",
    "### 3. 已合併的 Visual DNA",
    "### 4. 比例適配",
    "### 5. 修改風險",
)
REQUIRED_FIELDS = (
    "核心命題",
    "閱讀任務",
    "原文依據",
    "主標題",
    "副標題",
    "必要標籤",
    "主要物體",
    "動作／變化",
    "遮字語意",
    "色彩、線條、字體與留白",
    "構圖策略",
    "適合比例",
    "可能誤解",
    "若要修改文字，會影響",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Concept Card 的三個方案均含可核對文字腳本、視覺語意、DNA、比例與修改影響。"
    )
    parser.add_argument("proposal_file", type=Path, help="briefs/concept-card-proposals.md 路徑。")
    return parser.parse_args()


def find_plan(content: str, label: str) -> str | None:
    match = re.search(
        rf"(?ms)^## 方案 {label}｜.*?(?=^## 方案 [ABC]｜|\Z)", content
    )
    return match.group(0) if match else None


def field_value(plan: str, field: str) -> str | None:
    match = re.search(rf"(?m)^[-*] {re.escape(field)}：\s*(.+?)\s*$", plan)
    return match.group(1).strip() if match else None


def main() -> int:
    proposal_file = parse_args().proposal_file
    if not proposal_file.is_file():
        print(f"Concept Card 方案驗證失敗：找不到檔案：{proposal_file}")
        return 1

    content = proposal_file.read_text(encoding="utf-8")
    errors: list[str] = []
    for label in "ABC":
        plan = find_plan(content, label)
        if plan is None:
            errors.append(f"缺少方案 {label}")
            continue
        for section in REQUIRED_SECTIONS:
            if section not in plan:
                errors.append(f"方案 {label} 缺少區段：{section}")
        for field in REQUIRED_FIELDS:
            value = field_value(plan, field)
            if value is None or value in {"", "待補", "TODO", "未定"}:
                errors.append(f"方案 {label} 缺少可核對內容：{field}")

    if errors:
        print("Concept Card 方案驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：三個 Concept Card 方案都具備可修改文字腳本、視覺語意、有效 DNA、比例與修改影響。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_PROPOSALS_PY_B65D68375D

# visual-prompt-kit/scripts/validate_concept_card_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_WORKFLOW_PY_083D248B36'
#!/usr/bin/env python3
"""Validate the DNA-first Concept Card workflow and its reviewable artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "「Concept Card」、「極簡概念圖卡」、「手繪概念圖卡」、「視覺隱喻圖卡」",
        "### 3.7 極簡概念知識圖卡（Concept Card，可選比例）",
        "scripts/validate_concept_card_approvals.py",
        "先確認視覺語言與有效 DNA",
        "DNA 合併的三個圖像方案與比例",
        "中文格式化最終 Prompt 確認",
        "不產生內容預覽圖",
        "16:9／1:1／4:5／9:16",
        "person.mode: none",
        "style.resolved_design",
    ),
    "references/placements/concept-card.md": (
        "了解，請提供文章內容。",
        "## Phase 2｜視覺語言與 DNA（必要互動）",
        "## Phase 3｜DNA 合併圖像方案與比例（必要互動）",
        "## Phase 4｜中文格式化最終 Prompt（必要互動）",
        "composition.aspect_ratio",
        "3×3 選擇矩陣",
        "由設計師提出三套完整 Visual DNA",
        "圖中文字腳本",
        "## Phase 5｜正式生圖與驗收",
        "scripts/validate_concept_card_approvals.py",
        "scripts/validate_concept_card_proposals.py",
        "style.resolved_design",
        "validate_visual_dna.py --placement concept-card",
        "--allow-pending-ratio",
    ),
    "references/handoff-contracts.md": (
        "**Concept Card 正式生圖**",
        "scripts/validate_concept_card_approvals.py",
        "person.mode` 必須是 `none`",
        "### Concept Card 有效 DNA 交棒契約",
        "style.resolved_design",
    ),
    "assets/concept-card-approval-log-template.md": (
        "視覺語言與 DNA：pending",
        "DNA 合併圖像方案與比例：pending",
        "最終 Concept Card Prompt：pending",
        "正式生圖：not-started",
    ),
    "assets/concept-card-proposals-template.md": (
        "## 方案 A｜",
        "## 方案 B｜",
        "## 方案 C｜",
        "### 1. 圖中文字腳本",
        "### 3. 已合併的 Visual DNA",
        "### 5. 修改風險",
    ),
    "scripts/validate_concept_card_proposals.py": (
        "REQUIRED_SECTIONS",
        "REQUIRED_FIELDS",
        "三個 Concept Card 方案",
    ),
}

FORBIDDEN_MARKERS = {
    "SKILL.md": (
        "Concept Card DNA 優先四關流程",
    ),
    "references/placements/concept-card.md": (
        "## Phase 4｜內容圖面示意（必要互動）",
        "## Phase 5｜中文格式化最終 Prompt（必要互動）",
        "## Phase 6｜正式生圖與驗收",
    ),
    "assets/concept-card-approval-log-template.md": (
        "內容圖面示意：pending",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Concept Card 的 DNA、合併方案、最終 Prompt 與單次正式生圖流程。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="visual-prompt-kit 套件根目錄；預設為本腳本所在套件。",
    )
    return parser.parse_args()


def main() -> int:
    root = parse_args().root.resolve()
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")
        for marker in FORBIDDEN_MARKERS.get(relative_path, ()):
            if marker in content:
                errors.append(f"{relative_path} 仍保留已淘汰標記：{marker}")

    if errors:
        print("Concept Card 流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：Concept Card 保有 DNA 優先、合併方案、中文 Prompt 與無人物單次正式生圖契約。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_CONCEPT_CARD_WORKFLOW_PY_083D248B36

# visual-prompt-kit/scripts/validate_cover_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_COVER_APPROVALS_PY_7C257F0127'
#!/usr/bin/env python3
"""Block a Cover final-image handoff until its three approvals are recorded."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_APPROVALS = ("視覺方向與人物", "風格與圖面示意", "最終 Cover 提案與提示詞")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Cover 封面是否已完成三道使用者確認，可進入正式生圖。"
    )
    parser.add_argument(
        "approval_log",
        type=Path,
        help="任務的 briefs/cover-approval-log.md 路徑。",
    )
    parser.add_argument(
        "--during-generation",
        action="store_true",
        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。",
    )
    return parser.parse_args(argv)


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    approval_log = args.approval_log
    if not approval_log.is_file():
        print(f"無法正式生圖：找不到 Cover 確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    duplicated = duplicated_labels(content, (*REQUIRED_APPROVALS, "正式生圖"))
    if duplicated:
        print("無法正式生圖：確認紀錄裡以下關卡出現不只一行，請只保留一行目前狀態：")
        for label in duplicated:
            print(f"- {label}")
        return 1
    incomplete = [
        label
        for label in REQUIRED_APPROVALS
        if approval_status(content, label) != "confirmed"
    ]
    if incomplete:
        print("無法正式生圖：以下 Cover 關卡尚未獲使用者明確確認：")
        for label in incomplete:
            print(f"- {label}")
        return 1

    final_status = approval_status(content, "正式生圖")
    allowed = ("not-started", "in-progress") if args.during_generation else ("not-started",)
    if final_status not in allowed:
        print(
            "無法啟動新的 Cover 正式生圖交棒："
            f"「正式生圖」目前狀態為 {final_status or '缺少狀態'}。"
        )
        return 1

    print("PASS：Cover 的三道確認均已完成，可交棒 image-generator 正式生圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_COVER_APPROVALS_PY_7C257F0127
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_approvals.py"

# visual-prompt-kit/scripts/validate_cover_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_COVER_WORKFLOW_PY_FF3C911020'
#!/usr/bin/env python3
"""Validate the mandatory three-gate Cover workflow and its final-image guard."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "Cover 封面的三道確認關卡",
        "Cover 單張三關流程",
        "最終 Cover 提案與提示詞確認",
        "scripts/validate_cover_approvals.py",
        "assets/cover-approval-log-template.md",
    ),
    "references/placements/cover.md": (
        "briefs/cover-approval-log.md",
        "scripts/validate_cover_approvals.py",
        "## Phase 6 圖面示意、最終確認與正式生圖",
        "風格與圖面示意",
    ),
    "references/handoff-contracts.md": (
        "**Cover 圖面示意與正式生圖**",
        "cover-approval-log.md",
        "scripts/validate_cover_approvals.py",
    ),
    "assets/cover-approval-log-template.md": (
        "視覺方向與人物：pending",
        "風格與圖面示意：pending",
        "最終 Cover 提案與提示詞：pending",
        "正式生圖：not-started",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Cover 封面的三道確認關卡與正式生圖驗證器。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="visual-prompt-kit 套件根目錄；預設為本腳本所在套件。",
    )
    return parser.parse_args()


def main() -> int:
    root = parse_args().root.resolve()
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")

    if errors:
        print("Cover 流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：Cover 封面保有三道確認關卡、圖面示意與正式生圖驗證器。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_COVER_WORKFLOW_PY_FF3C911020
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_cover_workflow.py"

# visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_APPROVALS_PY_ED3533CDA4'
#!/usr/bin/env python3
"""Block high-density knowledge-card final generation until all approvals are recorded."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_APPROVALS = ("內容覆蓋與逐字文字", "風格與圖面示意", "完整 Prompt")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 9:16 高密度知識圖卡是否完成三道確認，可進入正式生圖。"
    )
    parser.add_argument("approval_log", type=Path, help="任務的 briefs/knowledge-card-approval-log.md 路徑。")
    parser.add_argument(
        "--during-generation",
        action="store_true",
        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。",
    )
    return parser.parse_args(argv)


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    approval_log = args.approval_log
    if not approval_log.is_file():
        print(f"無法正式生圖：找不到確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    duplicated = duplicated_labels(content, (*REQUIRED_APPROVALS, "正式生圖"))
    if duplicated:
        print("無法正式生圖：確認紀錄裡以下關卡出現不只一行，請只保留一行目前狀態：")
        for label in duplicated:
            print(f"- {label}")
        return 1
    incomplete = [label for label in REQUIRED_APPROVALS if approval_status(content, label) != "confirmed"]
    if incomplete:
        print("無法正式生圖：以下高密度知識圖卡關卡尚未獲使用者明確確認：")
        for label in incomplete:
            print(f"- {label}")
        return 1

    final_status = approval_status(content, "正式生圖")
    allowed = ("not-started", "in-progress") if args.during_generation else ("not-started",)
    if final_status not in allowed:
        print(f"無法啟動新的正式生圖交棒：「正式生圖」目前狀態為 {final_status or '缺少狀態'}。")
        return 1

    print("PASS：高密度知識圖卡三道確認均已完成，可交棒 image-generator 正式生圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_APPROVALS_PY_ED3533CDA4

# visual-prompt-kit/scripts/validate_high_density_knowledge_card_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_WORKFLOW_PY_401180FE3C'
#!/usr/bin/env python3
"""Validate the shared preview and approval workflow for a 9:16 knowledge card."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "全文章最高密度知識圖卡",
        "1／3 張圖面示意",
        "validate_high_density_knowledge_card_approvals.py",
    ),
    "references/placements/high-density-knowledge-card.md": (
        "## 必要互動流程",
        "### Phase 1｜內容覆蓋與逐字文字確認",
        "### Phase 2｜風格與圖面示意確認",
        "### Phase 3｜完整 Prompt 確認與正式生圖",
        "產出 **1 張**9:16 圖面示意",
        "**3 張**",
        "validate_high_density_knowledge_card_approvals.py",
    ),
    "assets/high-density-knowledge-card-approval-log-template.md": (
        "內容覆蓋與逐字文字：pending",
        "風格與圖面示意：pending",
        "完整 Prompt：pending",
        "正式生圖：not-started",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="驗證 9:16 高密度知識圖卡的共同圖面示意流程。")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    return parser.parse_args()


def main() -> int:
    root = parse_args().root.resolve()
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")

    if errors:
        print("高密度知識圖卡流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：9:16 高密度知識圖卡保有內容覆蓋、圖面示意、完整 Prompt 與正式生圖關卡。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_WORKFLOW_PY_401180FE3C

# visual-prompt-kit/scripts/validate_image_aspect.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_image_aspect.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_image_aspect.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365'
#!/usr/bin/env python3
"""Validate image dimensions (PNG, JPEG or WebP) against a requested aspect ratio.

The one real implementation is image-generator's scripts/validate_image_aspect.py. When that skill is installed
next to this one (the normal case) this script hands every call to it, so a fix there applies here too. The
LazyPack installs visual-prompt-kit on its own (image-generator is optional), so without it the built-in copy below
runs; it mirrors image-generator's checks and scripts/tests/test_image_aspect.py runs both on the same files to keep
them in step. Change image-generator's version first, then this copy.
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import struct
import zlib
from pathlib import Path

PRIMARY = Path(__file__).resolve().parents[2] / "image-generator" / "scripts" / "validate_image_aspect.py"


def parse_ratio(value: str) -> tuple[int, int]:
    try:
        numerator_text, denominator_text = value.split(":", maxsplit=1)
        numerator = int(numerator_text)
        denominator = int(denominator_text)
    except (ValueError, TypeError) as error:
        raise argparse.ArgumentTypeError("比例必須是 `9:16` 形式的正整數比。") from error
    if numerator <= 0 or denominator <= 0:
        raise argparse.ArgumentTypeError("比例的兩個數字都必須大於 0。")
    return numerator, denominator


def _image_size(path: Path) -> tuple[int, int]:
    """Same header reading as image-generator's ai_image_record.image_size (PNG, JPEG, WebP)."""
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n") and head[12:16] == b"IHDR":
            return struct.unpack(">II", head[16:24])
        if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
            chunk = head[12:16]
            if chunk == b"VP8X":
                return 1 + int.from_bytes(head[24:27], "little"), 1 + int.from_bytes(head[27:30], "little")
            fh.seek(0)
            data = fh.read(64)
            if chunk == b"VP8 ":
                width, height = struct.unpack("<HH", data[26:30])
                return width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L":
                bits = int.from_bytes(data[21:25], "little")
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            raise ValueError("WebP 標頭看不懂")
        if head.startswith(b"\xff\xd8"):
            fh.seek(2)
            while True:
                marker = fh.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                kind = marker[1]
                while kind == 0xFF:   # fill bytes may pad a marker (JPEG spec B.1.1.2)
                    nxt = fh.read(1)
                    if not nxt:
                        break
                    kind = nxt[0]
                if kind in (0xD8, 0x01) or 0xD0 <= kind <= 0xD7:
                    continue
                length_bytes = fh.read(2)
                if len(length_bytes) < 2:
                    break
                length = struct.unpack(">H", length_bytes)[0]
                if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
                    data = fh.read(5)
                    height, width = struct.unpack(">HH", data[1:5])
                    return width, height
                fh.seek(length - 2, 1)
            raise ValueError("JPEG 找不到尺寸區段")
    raise ValueError("不是 PNG、JPEG 或 WebP 圖檔")


def _jpeg_scan(data: bytes) -> int:
    """Where the picture data of a JPEG starts, or its end marker when that comes first; -1 when neither does."""
    at = 2
    while 0 <= at and at + 2 <= len(data):
        if data[at] != 0xFF:   # stray bytes between two segments; decoders skip them
            at = data.find(b"\xff", at)
            continue
        kind = data[at + 1]
        if kind == 0xFF:   # fill byte
            at += 1
        elif kind in (0xDA, 0xD9):
            return at
        elif kind == 0x01 or 0xD0 <= kind <= 0xD8:
            at += 2
        else:
            at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
    return -1


def _check_whole(data: bytes) -> None:
    """ValueError for a file that was cut short or damaged; same checks as ai_image_record.whole_image."""
    if data.startswith(b"\x89PNG"):
        at, kind, pixels = 8, b"", False
        while kind != b"IEND":
            if at + 12 > len(data):
                raise ValueError("PNG 不完整（檔案沒有結尾，可能只存到一半）")
            length, kind = struct.unpack(">I4s", data[at:at + 8])
            end = at + 12 + length
            if end > len(data):
                raise ValueError("PNG 不完整（檔案沒有結尾，可能只存到一半）")
            if zlib.crc32(data[at + 4:end - 4]) != struct.unpack(">I", data[end - 4:end])[0]:
                raise ValueError("PNG 內容損壞（檢查碼不符）")
            pixels = pixels or kind == b"IDAT"
            at = end
        if not pixels:
            raise ValueError("PNG 沒有影像資料")
    elif data.startswith(b"\xff\xd8"):
        scan = _jpeg_scan(data)
        if scan < 0 or data.find(b"\xff\xd9", scan) < 0:
            raise ValueError("JPEG 不完整（檔案沒有結尾，可能只存到一半）")
    elif int.from_bytes(data[4:8], "little") + 8 > len(data):
        raise ValueError("WebP 不完整（檔案比檔頭寫的短，可能只存到一半）")


def read_dimensions(path: Path) -> tuple[int, int]:
    """(width, height) of a whole PNG, JPEG or WebP; ValueError for anything else, a half-written file too."""
    try:
        width, height = _image_size(path)
    except struct.error as error:
        raise ValueError(f"圖檔標頭不完整（檔案可能被截斷）：{error}") from error
    if width <= 0 or height <= 0:
        raise ValueError("檔頭的尺寸是 0")
    _check_whole(path.read_bytes())
    return width, height


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="以實際像素尺寸（PNG、JPEG、WebP）驗證圖片比例；容許原生工具整數像素四捨五入。"
    )
    parser.add_argument("images", nargs="+", type=Path, help="待驗證的圖片（PNG、JPEG、WebP）。")
    parser.add_argument("--ratio", type=parse_ratio, required=True, help="目標比例，例如 9:16。")
    parser.add_argument(
        "--tolerance-pixels",
        type=float,
        default=1.0,
        help="容許相對於目標寬度的像素誤差；預設 1.0。",
    )
    return parser.parse_args(argv)


def builtin_main(argv: list[str] | None = None) -> int:
    """The copy used when image-generator is not installed; same checks and messages as its main()."""
    args = parse_args(argv)
    numerator, denominator = args.ratio
    if not math.isfinite(args.tolerance_pixels) or args.tolerance_pixels < 0:
        print("比例驗證失敗：`--tolerance-pixels` 必須是 0 以上的有限數字。")
        return 1

    errors: list[str] = []
    for image_path in args.images:
        path = image_path.resolve()
        if not path.is_file():
            errors.append(f"找不到圖片：{path}")
            continue
        try:
            width, height = read_dimensions(path)
        except (OSError, ValueError) as error:
            errors.append(f"無法讀取 {path.name}：{error}")
            continue

        expected_width = height * numerator / denominator
        delta = abs(width - expected_width)
        if delta > args.tolerance_pixels:
            errors.append(
                f"{path.name} 為 {width}×{height}；目標 {numerator}:{denominator} 應為寬 "
                f"{expected_width:.2f}px，誤差 {delta:.2f}px 超過 {args.tolerance_pixels:.2f}px。"
            )

    if errors:
        print("比例驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"PASS：{len(args.images)} 張圖均符合 {numerator}:{denominator}，"
        f"容許整數像素誤差 {args.tolerance_pixels:.2f}px。"
    )
    return 0


def load_primary(path: Path = PRIMARY):
    """image-generator's main(argv), or None when that skill is not installed next to this one (or will not load,
    for example a partial install without its ai_image_record.py)."""
    if not path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("image_generator_validate_image_aspect", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main
    except Exception as error:   # fall back to the built-in copy rather than fail the check outright
        print(f"NOTE：image-generator 的比例驗證器載入失敗（{type(error).__name__}），改用內建版本。")
        return None


def main(argv: list[str] | None = None) -> int:
    primary = load_primary()
    return primary(argv) if primary else builtin_main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365

# visual-prompt-kit/scripts/validate_infographic.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_infographic.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_infographic.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_INFOGRAPHIC_PY_4C0863CBAF'
"""單畫布資訊圖：規格驗證、最小精確 SVG 疊字、提示詞、實際畫面核對與轉點陣圖。不呼叫生圖。

規格與流程見 references/placements/infographic.md。確定錯的印 FAIL 並以 1 結束；要人看一眼的印 WARN，不影響結束碼。
"""
import argparse
import base64
import hashlib
import io
import json
import math
import re
import signal
import subprocess
import tempfile
import threading
import sys
import unicodedata
import xml.etree.ElementTree as ElementTree  # 解析前已拒絕 DOCTYPE／ENTITY，不會展開外部實體
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import infographic_render_audit as render_audit  # noqa: E402
from infographic_advice import font_gaps, spec_warnings  # noqa: E402
from infographic_plate import (PLATE_RULES, build_prompt, check_baked_record, check_plate_record, compose_plate,  # noqa: E402,F401
                               open_picture)
from validate_image_aspect import read_dimensions  # noqa: E402
from validate_infographic_approvals import check_approvals, content_fingerprint, fingerprint_problem, load_spec  # noqa: E402

RELATIONS = {"focus", "metric", "process", "comparison", "timeline", "hierarchy", "classification", "data", "relationship", "list"}
LAYOUTS = {"text", "metric", "bar", "steps", "comparison"}
# 語意關係 → 允許的版型（最小 renderer 只有這五種畫法）
PAIRS = {
    "focus": {"text", "metric"},
    "metric": {"metric"},
    "process": {"steps"},
    "timeline": {"steps"},
    "comparison": {"comparison", "bar"},
    "hierarchy": {"text", "steps"},
    "classification": {"text", "comparison"},
    "data": {"bar", "metric"},
    "relationship": {"text"},
    "list": {"text", "steps"},
}
STEP_BUDGET = {"process": (3, 7), "timeline": (3, 8), "list": (3, 8), "hierarchy": (2, 9)}
# (每個區塊標題字數上限, 全部可見文字字數上限)；dataset 的標籤與數值不算
COPY_LIMITS = {"baked": (18, 80), "plate": (24, 220)}
THUMB_WIDTH = 400        # 常見社群縮圖寬度量級；1600 寬的畫布縮到這裡約是 25%
MIN_THUMB_TEXT_PX = 8    # 縮成縮圖後，任何文字至少要有這麼高
MAX_AUTO_SCALE = 2.5     # 自動放大字級的上限（相對於最小字級）
SVG_LIMIT = 10_000_000   # SVG 本身（不含內嵌底圖）的大小上限
GENERIC_FONTS = {"sans-serif", "serif", "monospace", "system-ui", "cursive", "fantasy"}
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
STATIC_ELEMENTS = {"svg", "title", "desc", "rect", "image", "g", "text", "tspan",
                   "path", "circle", "ellipse", "line", "polyline", "polygon",
                   "defs", "linearGradient", "radialGradient", "stop", "clipPath", "mask"}


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def contrast(foreground, background):
    def luminance(color):
        values = [int(color[index:index + 2], 16) / 255 for index in (0, 2, 4)]
        linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in values]
        return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))
    light, dark = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def keyed(items, label):
    if not isinstance(items, list) or any(not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"] for item in items):
        raise ValueError(f"{label} 必須是有id的清單")
    indexed = {item["id"]: item for item in items}
    if len(indexed) != len(items):
        raise ValueError(f"{label} id重複")
    return indexed


def visible_length(text):
    return len(re.sub(r"\s+", "", text))


def min_text_px(canvas_width):
    """縮到 THUMB_WIDTH 寬時仍有 MIN_THUMB_TEXT_PX 高的原尺寸字級。"""
    return math.ceil(MIN_THUMB_TEXT_PX * max(canvas_width, THUMB_WIDTH) / THUMB_WIDTH)


def font_families(spec):
    value = spec.get("font_family")
    names = [value] if isinstance(value, str) else list(value or [])
    return [name.strip() for name in names if isinstance(name, str) and name.strip()]


def validate_spec(spec, base):
    if not isinstance(spec, dict) or spec.get("schema") != "infographic-v1":
        raise ValueError("需要 infographic-v1 規格")
    canvas = spec.get("canvas", {})
    if not isinstance(canvas, dict):
        raise ValueError("canvas必須是畫布物件")
    width, height = canvas.get("width"), canvas.get("height")
    if any(not isinstance(value, int) or isinstance(value, bool) or not 100 <= value <= 16000 for value in (width, height)):
        raise ValueError("畫布寬高必須是100到16000的整數")
    if spec.get("mode") not in {"plate", "baked"} or not isinstance(spec.get("alt_text"), str) or not spec["alt_text"].strip():
        raise ValueError("需要plate/baked模式與完整alt_text（文字）")
    style_ref = spec.get("style_ref")
    if not isinstance(style_ref, str) or not (base / style_ref).is_file():
        raise ValueError("style_ref必須指向現存的visual DNA")
    palette = spec.get("palette", {})
    if not isinstance(palette, dict):
        raise ValueError("palette必須是色票物件")
    for field in ("text", "background"):
        palette[field] = str(palette.get(field, ""))        # 全是數字的色碼會讀成數字
        if not re.fullmatch("[0-9A-Fa-f]{6}", str(palette.get(field, ""))):
            raise ValueError("文字與底色必須是六碼RGB")
    if contrast(palette["text"], palette["background"]) < 4.5:
        raise ValueError("原生文字／底色對比不足4.5")
    if "font_family" in spec and not font_families(spec):
        raise ValueError("font_family要是字型名稱或名稱清單")
    scale = spec.get("text_scale", "auto")
    if scale != "auto" and not (finite_number(scale) and 1 <= scale <= 4):
        raise ValueError("text_scale 要是 auto 或 1 到 4 的倍數")
    sources = keyed(spec.get("sources", []), "sources")
    for source in sources.values():
        if not source.get("title") or not source.get("locator"):
            raise ValueError("來源需要title與locator；ID不是查核證據")
    datasets = keyed(spec.get("datasets", []), "datasets")
    for dataset in datasets.values():
        if dataset.get("source_id") not in sources or not dataset.get("unit"):
            raise ValueError("數據需要有效source_id及unit")
        values = dataset.get("values")
        if not isinstance(values, list) or not values:
            raise ValueError("數據不可為空")
        for record in values:
            if not isinstance(record, dict) or not finite_number(record.get("value")) or any(
                    re.fullmatch(r"[\d.]+", str(key)) for key in record):      # {value: 1,234} 會讀成 value: 1 和一個叫 234 的欄位
                raise ValueError(f"數據 {dataset['id']} 每列需要label與有限數值；千分位不要寫逗號（1234，不是 1,234）")
            if isinstance(record.get("label"), (bool, dict, list)) or not str(record.get("label") or "").strip():
                raise ValueError(f"數據 {dataset['id']} 的 label 要是文字；true／false 要加引號")
    sections = keyed(spec.get("sections", []), "sections")
    if "source_note" in sections:
        raise ValueError("source_note 是保留名稱，不能當區塊 id")
    if not sections:
        raise ValueError("至少需要一個內容區塊")
    for section in sections.values():
        if section.get("relation") not in RELATIONS or section.get("layout") not in LAYOUTS:
            raise ValueError("未支援的語意／版型")
        if not isinstance(section.get("text"), str) or not section["text"].strip():
            raise ValueError(f"區塊 {section['id']} 需要可編輯文字（數字開頭的標題要加引號）")
        check_zone(section.get("zone", {}), width, height)
        cited = section.get("source_ids", [])
        if not isinstance(cited, list) or any(not isinstance(item, str) or item not in sources for item in cited):
            raise ValueError(f"區塊 {section['id']} 的 source_ids 要是 sources 裡有的 id 清單")
        if section.get("dataset_id") and section["dataset_id"] not in datasets:
            raise ValueError("區塊引用未知dataset")
        if section["layout"] in {"bar", "metric"} and section.get("dataset_id") not in datasets:
            raise ValueError("bar／metric需要dataset")
        if section["layout"] == "bar" and any(record["value"] < 0 for record in datasets[section["dataset_id"]]["values"]):
            raise ValueError("此bar renderer只支援非負值，負值需另選精確圖表工具")
        if spec["mode"] == "baked" and section.get("dataset_id"):
            raise ValueError("精確數據不可交給baked圖；改plate＋原生數值")
        check_section_shape(section, datasets)
    note = spec.get("source_note")
    if note is not None:
        if not isinstance(note, dict) or not isinstance(note.get("text", ""), str):
            raise ValueError("source_note 要有 zone，text 可省略")
        check_zone(note.get("zone", {}), width, height)
        if not source_note_text(spec):
            raise ValueError("source_note 沒有來源可以寫：沒有任何區塊用到有來源的數據或 source_ids")
    comparisons = [s for s in sections.values() if s["layout"] == "comparison"]
    if comparisons and len(comparisons) != 2:
        raise ValueError(f"comparison版型要剛好兩個區塊（左右兩組），目前 {len(comparisons)} 個")
    heading_limit, total_limit = COPY_LIMITS[spec["mode"]]
    total = 0
    for section in sections.values():
        if visible_length(section["text"]) > heading_limit:
            raise ValueError(f"區塊 {section['id']} 標題超過 {heading_limit} 字（{spec['mode']}）")
        total += visible_length(section["text"]) + sum(visible_length(item) for item in section.get("items") or [])
    if total > total_limit:
        raise ValueError(f"可見文字共 {total} 字，超過 {spec['mode']} 上限 {total_limit} 字；拆圖或刪減")
    return spec


def check_zone(zone, width, height):
    if not isinstance(zone, dict):
        raise ValueError("zone必須是區域物件")
    if any(not finite_number(zone.get(field)) for field in ("x", "y", "width", "height")):
        raise ValueError("zone需要有限數值")
    if zone["x"] < 0 or zone["y"] < 0 or zone["width"] <= 0 or zone["height"] <= 0:
        raise ValueError("zone不得為負或空")
    if zone["x"] + zone["width"] > width or zone["y"] + zone["height"] > height:
        raise ValueError("zone超出畫布")


def source_note_text(spec):
    """圖上那行「資料來源：…」；source_note.text 有寫就照寫，但每個用到的來源都要點名。"""
    datasets = {dataset["id"]: dataset for dataset in spec.get("datasets", [])}
    used = []
    for section in spec["sections"]:
        dataset = datasets.get(section.get("dataset_id"))
        used += ([dataset["source_id"]] if dataset else []) + list(section.get("source_ids") or [])
    sources = [source for source in spec.get("sources", []) if source["id"] in used]
    text = (spec.get("source_note") or {}).get("text")
    if text:
        absent = [source["title"] for source in sources if source["title"] not in text and str(source.get("short") or "\0") not in text]
        if absent:
            raise ValueError("source_note.text 沒有點名用到的來源：" + "、".join(map(str, absent)))
        return text
    names = []
    for source in sources:
        dates = {str(d["as_of"]) for d in datasets.values() if d["source_id"] == source["id"] and d.get("as_of")}
        date = str(source.get("as_of") or (dates.pop() if len(dates) == 1 else ""))
        names.append(str(source.get("short") or source["title"]) + (f"（{date}）" if re.search(r"\d", date) else ""))
    return "資料來源：" + "；".join(names) if names else ""


def record_text(record, dataset):
    return f'{record["label"]}: {record["value"]} {dataset["unit"]}'


def required_texts(spec):
    """圖上一定要有的字串。"""
    used = {section.get("dataset_id") for section in spec["sections"]}
    texts = [text for section in spec["sections"] for text in [section["text"], *(section.get("items") or [])]]
    texts += [record_text(record, dataset) for dataset in spec.get("datasets", []) if dataset["id"] in used for record in dataset["values"]]
    return texts + ([source_note_text(spec)] if spec.get("source_note") else [])


def big_numbers(spec):
    """metric 的大數字；最小 renderer 會畫，自己畫的 SVG 可以有別的寫法，所以不強制。"""
    datasets = {dataset["id"]: dataset for dataset in spec.get("datasets", [])}
    return [f'{datasets[s["dataset_id"]]["values"][0]["value"]} {datasets[s["dataset_id"]]["unit"]}'
            for s in spec["sections"] if s["layout"] == "metric"]


def check_section_shape(section, datasets):
    """語意與版型配對、items 格式與各版型的內容量。"""
    relation, layout = section["relation"], section["layout"]
    if layout not in PAIRS[relation]:
        allowed = "、".join(sorted(PAIRS[relation]))
        raise ValueError(f"區塊 {section['id']}：{relation} 只能配 {allowed} 版型，不能配 {layout}")
    items = section.get("items", [])
    if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
        raise ValueError(f"區塊 {section['id']}：items 要是非空字串清單")
    count = len(items)
    records = len(datasets[section["dataset_id"]]["values"]) if section.get("dataset_id") in datasets else 0
    if layout == "steps":
        low, high = STEP_BUDGET[relation]
        if not low <= count <= high:
            raise ValueError(f"區塊 {section['id']}：{relation} 要 {low}–{high} 個 items，目前 {count} 個")
    elif layout == "text" and not (3 <= count <= 8 if relation == "list" else count <= 8):
        raise ValueError(f"區塊 {section['id']}：text 版型的 items 太多或太少（list 要 3–8，其餘最多 8）")
    elif layout == "comparison" and not 2 <= count <= 5:
        raise ValueError(f"區塊 {section['id']}：comparison 每組要 2–5 個 items，目前 {count} 個")
    elif layout == "metric" and not (1 <= records <= 4 and count <= 3):
        raise ValueError(f"區塊 {section['id']}：metric 是 1 個主數字加最多 3 個輔助（dataset 1–4 列、items 最多 3）")
    elif layout == "bar" and not (2 <= records <= 12 and count <= 3):
        raise ValueError(f"區塊 {section['id']}：bar 要 2–12 列數據、items 最多 3 個")


def text_width_px(text, size):
    return sum((1.0 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else 0.3 if ch.isspace() else 0.55)
               for ch in text) * size


def roomy_width_px(text, size):
    """放大字級時用的保守寬度：大寫、數字與 % 比平均字寬，估窄了會衝出分區。"""
    total = 0.0
    for ch in text:
        if unicodedata.east_asian_width(ch) in ("W", "F", "A"):
            total += 1.0
        elif ch.isspace():
            total += 0.35
        elif ch in "MW%@mw&":
            total += 1.0
        else:
            total += 0.76 if ch.isupper() else 0.64
    return total * size


def parse_font_size(value):
    match = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(px)?\s*", str(value))
    return float(match.group(1)) if match else None


def validate_svg(path, spec):
    raw = path.read_bytes()
    if len(raw) > SVG_LIMIT and len(re.sub(rb"base64,[A-Za-z0-9+/=\s]+", b"", raw)) > SVG_LIMIT:
        raise ValueError("SVG超過驗證大小上限（內嵌底圖不算）")
    try:
        head = raw.decode("utf-8")[:200]
    except UnicodeDecodeError:
        head = "\0"
    declared = re.match(r"\ufeff?\s*<\?xml[^>]*encoding\s*=\s*['\"]([^'\"]+)", head)
    if b"\0" in raw or head == "\0" or (declared and declared[1].lower() not in {"utf-8", "utf8", "us-ascii", "ascii"}):
        raise ValueError("SVG 要存成 UTF-8；別的編碼會讓下面的安全檢查看不到內容")
    if re.search(br"<!DOCTYPE|<!ENTITY|<\?(?!xml[ \t\r\n])", raw, re.IGNORECASE):
        raise ValueError("SVG不接受DTD、entity或外部樣式指令")
    root = ElementTree.fromstring(raw)
    if root.tag.split("}")[-1] != "svg":
        raise ValueError("overlay不是SVG")
    if root.get("viewBox") != f'0 0 {spec["canvas"]["width"]} {spec["canvas"]["height"]}':
        raise ValueError("SVG viewBox不符畫布")
    for side in ("width", "height"):
        if root.get(side, "100%").strip() != "100%" and parse_font_size(root.get(side)) != spec["canvas"][side]:
            raise ValueError(f"SVG 的 {side} 是 {root.get(side)}，要和畫布一樣是 {spec['canvas'][side]}（或不寫），否則整張會縮放")
    for element in root.iter():
        local_tag = element.tag.split("}")[-1]
        if local_tag not in STATIC_ELEMENTS or (element.tag.startswith("{") and not element.tag.startswith("{" + SVG_NAMESPACE + "}")):
            raise ValueError("SVG不在支援的靜態元素子集")
        for attribute, value in element.attrib.items():
            local_name = attribute.split("}")[-1].lower()
            if local_name in {"style", "base"} or "\\" in value:
                raise ValueError("SVG不接受style、base或CSS跳脫值")
            if local_name.startswith("on"):
                raise ValueError("SVG含事件處理器")
            if local_name in {"href", "src"} and not (value.startswith("#") or re.match(r"data:image/(png|jpeg|gif|webp);base64,", value)):
                raise ValueError("SVG含非內嵌資產")
            if re.search(r"url\((?!\s*['\"]?\s*#)|(?:image-set|image|src|cross-fade|element)\(", value, re.IGNORECASE):
                raise ValueError("SVG含外部CSS資產")      # 少了右括號的 url( 瀏覽器照樣會載入
        if element.tag.split("}")[-1] == "style" and ("@import" in (element.text or "") or "url(" in (element.text or "")):
            raise ValueError("SVG style不可另載資產")
    check_thumbnail_scale(root, spec["canvas"]["width"])
    unseen = {id(inner) for element in root.iter() if element.tag.split("}")[-1] in {"defs", "clipPath", "mask"} for inner in element.iter()}
    absent = render_audit.missing_texts(required_texts(spec), [
        line for element in root.iter() if element.tag.split("}")[-1] == "text" and id(element) not in unseen for line in text_lines(element)])
    if absent:
        raise ValueError("SVG缺少規格的文字、項目或精確數值：" + "、".join(text[:24] for text in absent[:5]))


def text_lines(element):
    """一個 text 元素裡的每一行；tspan 自己定位（x、y、dy）就是換行。"""
    lines = [""]

    def walk(node):
        if node is not element and any(node.get(name) for name in ("x", "y", "dy")):
            lines.append("")
        lines[-1] += node.text or ""
        for child in node:
            walk(child)
            lines[-1] += child.tail or ""

    walk(element)
    return lines


def check_thumbnail_scale(root, canvas_width):
    """每個有字的 text／tspan 都要有明確 px 字級，而且縮到社群縮圖寬時仍看得到。"""
    parents = {child: parent for parent in root.iter() for child in parent}
    minimum = min_text_px(canvas_width)
    for element in root.iter():
        if element.tag.split("}")[-1] not in {"text", "tspan"} or not (element.text or "").strip():
            continue
        node, size = element, None
        while node is not None and size is None:
            if node.get("font-size") is not None:
                size = parse_font_size(node.get("font-size"))
                if size is None:
                    raise ValueError("字級要寫成 px 數字（例如 24 或 24px）")
            node = parents.get(node)
        if size is None:
            raise ValueError("每段文字都要有明確字級，才能檢查縮圖可讀性")
        if size < minimum:
            raise ValueError(f"「{element.text.strip()[:12]}」字級 {size:g}px 太小：{canvas_width}px 寬的畫布縮成 {THUMB_WIDTH}px "
                             f"社群縮圖後不到 {MIN_THUMB_TEXT_PX}px；至少要 {minimum}px，或減字放大")


def plan_section(section, dataset, body, strict):
    """一個區塊每行的字、字級、基線與長條；回傳 (行, 底緣, 右緣, 問題)。strict 用保守寬度，放大字級時才用。"""
    zone, heading = section["zone"], math.ceil(body * 1.4)
    lines = [(section["text"], heading, None, True)]
    if dataset and section["layout"] == "metric":
        lines.append((f'{dataset["values"][0]["value"]} {dataset["unit"]}', heading * 2, None, True))
    if dataset:
        maximum = max(record["value"] for record in dataset["values"]) or 1
        lines += [(record_text(record, dataset), body, record["value"] / maximum if section["layout"] == "bar" else None, False)
                  for record in dataset["values"]]
    numbered = section["layout"] == "steps" and section["relation"] != "timeline"      # 「1. 1998 建校」會被看成 1.1998
    lines += [((f"{number}. " if numbered else "・") + item, body, None, False)
              for number, item in enumerate(section.get("items") or [], 1)]
    placed, cursor, right, problem = [], zone["y"], zone["x"], ""
    for text, size, ratio, strong in lines:
        width = (roomy_width_px if strict else text_width_px)(text, size)
        if width > zone["width"] and not problem:
            problem = f"區塊 {section['id']}：「{text[:12]}」寬度超出 zone；減字或放大 zone 寬度"
        baseline = cursor + size
        bar = None
        bottom, cursor = baseline + size * 0.15, baseline + size * 0.45
        if ratio is not None:
            height = max(4, round(body * 0.35))
            bar = (cursor, (zone["width"] - 10) * ratio, height)
            bottom, cursor, width = cursor + height, cursor + height + body * 0.4, max(width, bar[1])
        right = max(right, zone["x"] + width)
        placed.append((text, size, baseline, bar, strong))
    if cursor > zone["y"] + zone["height"] and not problem:
        problem = (f"區塊 {section['id']} 放不下：需要 {cursor - zone['y']:.0f}px 高，zone 只有 {zone['height']:g}px；"
                   "減資料或放大 zone")
    return placed, bottom, right, problem


def plan_note(spec, body):
    """來源行：字級固定用最小值，太長就在 zone 寬度內折行。"""
    zone, lines, line = spec["source_note"]["zone"], [], ""
    for word in re.findall(r"[!-~]+|\s+|.", source_note_text(spec)):          # 英文單字不拆開，除非一個字就比 zone 寬
        for piece in [word] if roomy_width_px(word, body) <= zone["width"] else word:
            if line and roomy_width_px((line + piece).rstrip(), body) > zone["width"]:
                lines.append(line.strip())
                line = ""
            line += piece
    lines.append(line.strip())
    placed = [(text, body, zone["y"] + body + number * body * 1.45, None, False) for number, text in enumerate(lines)]
    bottom = placed[-1][2] + body * 0.15
    problem = "" if bottom <= zone["y"] + zone["height"] else (
        f"source_note 放不下：來源行折成 {len(lines)} 行要 {bottom - zone['y']:.0f}px 高；放大 zone，或在來源加 short（圖上用的短名）")
    return placed, bottom, max(zone["x"] + min(zone["width"], text_width_px(text, body)) for text in lines), problem


def plan_layout(spec):
    """整張圖用同一個內文字級：從上限往下試到每個區塊都放得下、互不重疊；連最小字級都不行就報錯。"""
    minimum = min_text_px(spec["canvas"]["width"])
    datasets = {dataset["id"]: dataset for dataset in spec.get("datasets", [])}
    scale = spec.get("text_scale", "auto")
    sizes = range(math.floor(minimum * MAX_AUTO_SCALE), minimum - 1, -1) if scale == "auto" else [math.ceil(minimum * scale)]
    for body in sizes:
        plans = {section["id"]: plan_section(section, datasets.get(section.get("dataset_id")), body, strict=body > minimum)
                 for section in spec["sections"]}
        zones = {section["id"]: section["zone"] for section in spec["sections"]}
        if spec.get("source_note"):
            plans["source_note"], zones["source_note"] = plan_note(spec, minimum), spec["source_note"]["zone"]
        problem = next((plan[3] for plan in plans.values() if plan[3]), "")
        names = list(plans)
        for index, one in enumerate(names):
            for two in names[index + 1:]:
                across = min(plans[one][2], plans[two][2]) - max(zones[one]["x"], zones[two]["x"])
                down = min(plans[one][1], plans[two][1]) - max(zones[one]["y"], zones[two]["y"])
                if across > minimum * 0.3 and down > minimum * 0.3:
                    problem = problem or f"區塊 {one} 和 {two} 的內容疊在一起；把兩個 zone 分開"
        if not problem:
            return plans, zones
    raise ValueError(problem)


def render_svg(spec, output, plate=None):
    if spec["mode"] != "plate":
        raise ValueError("原生overlay renderer只用於plate模式")
    canvas_w, canvas_h = spec["canvas"]["width"], spec["canvas"]["height"]
    families = font_families(spec)
    ElementTree.register_namespace("", SVG_NAMESPACE)
    root = ElementTree.Element(f"{{{SVG_NAMESPACE}}}svg", {
        "width": str(canvas_w), "height": str(canvas_h), "viewBox": f"0 0 {canvas_w} {canvas_h}", "role": "img",
        "font-family": ", ".join([name if name.casefold() in GENERIC_FONTS else "'" + re.sub("[\"',]", "", name) + "'"      # 不加引號的話
                                  for name in families] + ["sans-serif"])})                       # 「Source Sans 3」會讓整串失效
    ElementTree.SubElement(root, "title").text = spec["alt_text"]
    ElementTree.SubElement(root, "rect", {"width": "100%", "height": "100%", "fill": "#" + spec["palette"]["background"]})
    if plate:
        from PIL import Image
        data, mime = open_picture(plate)
        with Image.open(io.BytesIO(data)) as image:
            if image.size != (canvas_w, canvas_h):
                raise ValueError(f"plate實際像素不符畫布：轉正後是 {image.size[0]}x{image.size[1]}，畫布是 {canvas_w}x{canvas_h}")
        ElementTree.SubElement(root, "image", {"width": "100%", "height": "100%",
            "href": f"data:{mime};base64," + base64.b64encode(data).decode("ascii")})
    colour = "#" + spec["palette"]["text"]
    plans, zones = plan_layout(spec)
    for name, (lines, _, _, _) in plans.items():
        group = ElementTree.SubElement(root, "g", {"id": name, "fill": colour})
        for text, size, baseline, bar, strong in lines:
            attributes = {"x": str(zones[name]["x"]), "y": f"{baseline:g}", "font-size": str(size)}
            if strong:
                attributes["font-weight"] = "700"
            ElementTree.SubElement(group, "text", attributes).text = text
            if bar:
                ElementTree.SubElement(group, "rect", {"x": str(zones[name]["x"]), "y": f"{bar[0]:g}",
                                                       "width": f"{bar[1]:g}", "height": str(bar[2]), "fill": colour})
    save_new(output, ElementTree.tostring(root, encoding="utf-8", xml_declaration=True))


def save_new(path, data):
    """寫成新檔；同名檔不管何時出現都不覆寫，寫到一半失敗就收掉。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        try:
            stream.write(data)
        except BaseException:
            path.unlink(missing_ok=True)
            raise


def installed_families():
    try:
        out = subprocess.run(["fc-list", "--format=%{family}\n"], capture_output=True, text=True, check=False).stdout
        return [[name.strip().replace("\\-", "-") for name in line.split(",") if name.strip()] for line in out.splitlines()]
    except OSError:
        pass
    from PIL import ImageFont
    names = []
    for folder in ("/System/Library/Fonts", "/Library/Fonts", str(Path.home() / "Library/Fonts"), r"C:\Windows\Fonts"):
        for path in Path(folder).glob("**/*") if Path(folder).is_dir() else []:
            if path.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                try:
                    names.append([ImageFont.truetype(str(path), 12).getname()[0]])
                except Exception:
                    continue
    return names


def resolve_svg_font(root, families=None):
    """SVG 指定的第一個本機有裝的字型；全部沒裝就停（全域字型規則：不交給轉檔程式亂換）。"""
    listed = [name.strip().strip("'\"") for name in (root.get("font-family") or "").split(",") if name.strip()]
    specific = [name for name in listed if name.casefold() not in GENERIC_FONTS]
    if not specific:
        raise ValueError("SVG 只有通用字族；spec 要寫 font_family（依 visual DNA 的字體選本機有的字型）")
    families = installed_families() if families is None else families
    known = {"".join(name.casefold().split()) for names in families for name in names}
    for name in specific:
        if "".join(name.casefold().split()) in known:
            if name != specific[0]:
                print(f"[font] 指定的 {specific[0]} 沒裝，改用 spec 列的下一個：{name}")
            return name
    raise ValueError("spec 的 font_family 都沒裝：" + "、".join(specific))


def check_glyphs(family, spec):
    """缺字提醒；整台電腦都沒有的字會變成方框，直接擋。"""
    gaps = font_gaps(family, "".join(required_texts(spec)))
    if gaps is None:
        return [f"沒有 fontconfig，沒查 {family} 缺不缺字；請看原尺寸有沒有方框或字形不一致"]
    lacking, nowhere, boxed = gaps
    if nowhere:
        raise ValueError(f"這台電腦沒有字型有這些字，會變成方框：{nowhere}")
    lacking = "".join(ch for ch in lacking if ch not in boxed and unicodedata.category(ch) != "Me" and not (0x2600 <= ord(ch) <= 0x27BF or 0x2B1B <= ord(ch) <= 0x2B55 or 0x1F000 <= ord(ch) <= 0x1FBFF))      # 表情符號本來就由系統的彩色字型畫
    return ([f"這台電腦大概沒有字型有這些字：{boxed}；轉圖時會實際量，畫成方框就會停下"] if boxed else []) + (
        [f"{family} 沒有這些字：{lacking[:30]}；瀏覽器會拿別的字型補，粗細字形可能不一致，建議換 font_family"] if lacking else [])


def check_embedded_plate(svg, spec, base):
    """自己畫的疊字 SVG 內嵌底圖時，要對得到 AI 圖紀錄；對不到只提醒（可能是使用者自己的圖）。"""
    root = ElementTree.fromstring(svg.read_bytes())
    digests = []
    for element in root.iter():
        for name, value in element.attrib.items():
            if name.split("}")[-1] == "href" and value.startswith("data:image/"):
                digests.append(hashlib.sha256(base64.b64decode(value.split(",", 1)[1])).hexdigest())
    missing = set(digests)
    if not missing or spec["mode"] != "plate":
        return []
    folders = {base.resolve(), svg.resolve().parent}
    records = {path for folder in folders for pattern in ("*.json", "*/*.json", "*/*/*.json") for path in folder.glob(pattern)
               if path.name.endswith((".ai.json", ".parts.json"))}
    for path in sorted(records):
        try:
            digest = json.loads(path.read_text(encoding="utf-8")).get("sha256")
            if digest in missing:
                check_plate_record(path.with_name(path.name.removesuffix(".ai.json").removesuffix(".parts.json")))
                missing.discard(digest)
        except (json.JSONDecodeError, AttributeError, UnicodeDecodeError):
            continue
    return [] if not missing else [f"SVG 內嵌的圖有 {len(missing)} 張在任務資料夾找不到 AI 圖紀錄；是 AI 生的就補紀錄，是使用者自己的圖就加 --user-plate"]


def look_at(svg, spec, folder):
    """實際畫面檢查：回傳 (擋下的, 提醒的, 成品截圖, 量測)。"""
    *views, runs = render_audit.render_views(svg, folder, spec["canvas"]["width"], spec["canvas"]["height"])
    errors, warnings = render_audit.audit(views, runs, spec, required_texts(spec), min_text_px(spec["canvas"]["width"]),
                                          optional=big_numbers(spec))
    return errors, warnings, views[0], runs


def check_artifact(artifact, spec):
    if read_dimensions(artifact) != (spec["canvas"]["width"], spec["canvas"]["height"]):
        raise ValueError("成品像素不符畫布")
    if open_picture(artifact)[0] != artifact.read_bytes():
        raise ValueError("成品帶著旋轉標記，在不同軟體裡方向會不一樣；轉正後另存再驗")
    if render_audit.is_blank(artifact):
        raise ValueError("成品整張是同一個顏色，沒有內容")


def build_parser():
    parser = argparse.ArgumentParser(description="單畫布資訊圖規格／SVG驗證、提示詞、最小精確疊字與成品核對；不呼叫生圖")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--artifact", type=Path, help="最終點陣成品（plate＋疊字，或 baked 的 AI 圖）；PNG、JPEG 或 WebP")
    parser.add_argument("--overlay", type=Path, help="自己畫的疊字 SVG，或先前產出的 final.svg；和 --artifact 一起給會核對兩者是同一份")
    parser.add_argument("--render-svg", type=Path, help="用最小 renderer 產出疊字 SVG（不覆寫）")
    parser.add_argument("--plate", type=Path, help="AI 底圖；要有 AI 圖紀錄且提示詞帶禁項段")
    parser.add_argument("--user-plate", action="store_true", help="底圖是使用者自己提供的圖，不是 AI 生成")
    parser.add_argument("--compose-plate", type=Path, help="把分區底圖合成這張 plate PNG（不覆寫），並寫分區紀錄；搭配 --zone-plate")
    parser.add_argument("--zone-plate", action="append", default=[], metavar="ID=圖檔", help="一個區塊的底圖，每區一次")
    parser.add_argument("--write-prompt", type=Path, help="依規格與 visual DNA 寫出生圖提示詞（不覆寫）")
    parser.add_argument("--prompt-zone", help="--write-prompt 只寫這個區塊的底圖（長圖分區生成用）")
    parser.add_argument("--approvals", type=Path, help="briefs/infographic-approval-log.md；正式成品必填")
    parser.add_argument("--rasterize", type=Path, help="用 Chrome 無頭模式把疊字 SVG 轉成這個 PNG（不覆寫），檢查實際畫面後才存檔")
    parser.add_argument("--other-exporter", action="store_true",
                        help="--artifact 是別的工具匯出的：和 SVG 的差異只提醒，不擋")
    parser.add_argument("--no-ocr", action="store_true", help="不用本機 OCR 讀底圖與 baked 成品上的字")
    parser.add_argument("--draft", action="store_true",
                        help="示意稿：不查確認紀錄與 AI 圖紀錄、畫面問題只提醒；輸出只放 drafts，不能當正式成品")
    return parser


def check_flags(args):
    if args.plate and not args.render_svg:
        raise ValueError("--plate必須搭配--render-svg")
    if args.rasterize and not (args.render_svg or args.overlay):
        raise ValueError("--rasterize 要搭配 --render-svg 或 --overlay")
    if bool(args.compose_plate) != bool(args.zone_plate):
        raise ValueError("--compose-plate 和 --zone-plate 要一起用")
    if args.prompt_zone and not args.write_prompt:
        raise ValueError("--prompt-zone 要搭配 --write-prompt")
    if args.rasterize and not render_audit.find_chrome():      # 先講清楚再停，不要等 SVG 產了又收掉
        raise ValueError(render_audit.without_chrome())
    if args.render_svg and args.overlay:
        raise ValueError("--render-svg 和 --overlay 擇一")
    for output in (args.rasterize, args.render_svg, args.write_prompt, args.compose_plate):
        if output and output.exists():
            raise FileExistsError(f"{output} 已存在，不覆寫")


def read_text_on(image, spec, warnings, plate):
    """OCR 只提醒：會漏讀，也會把錯字讀成正字。"""
    lines = render_audit.ocr_lines(image)
    if lines is None:
        warnings.append(f"沒有 doc-to-md，沒用 OCR 讀 {image.name}；請逐字看原尺寸")
    elif plate:
        words = [line for line in lines if len(re.sub(r"[\W_]+", "", line)) >= 2]
        if words:
            warnings.append("底圖上好像有字，請看原尺寸，有就重生：" + "、".join(dict.fromkeys(words))[:100])
    else:
        warnings += render_audit.ocr_warnings(lines, required_texts(spec))


def run_steps(args, yaml, warnings, made):
    check_flags(args)
    spec = validate_spec(load_spec(args.spec), args.spec.parent)
    dna = yaml.safe_load((args.spec.parent / spec["style_ref"]).read_text(encoding="utf-8"))
    warnings += spec_warnings(spec, dna)
    if args.write_prompt:
        save_new(args.write_prompt, build_prompt(spec, dna, args.prompt_zone, source_note_text(spec) if spec.get("source_note") else "").encode("utf-8"))
    if args.compose_plate:
        bare = compose_plate(spec, args.zone_plate, args.compose_plate)
        if bare:
            warnings.append("這些區塊沒有底圖，用底色補滿：" + "、".join(bare))
    if (args.plate or args.artifact or args.rasterize) and not args.draft:
        if not args.approvals:
            raise ValueError("正式成品要附 --approvals briefs/infographic-approval-log.md（三道確認都 confirmed）")
        problems = check_approvals(args.approvals, for_handoff=False)
        if problems:
            raise ValueError("確認紀錄沒過：" + "；".join(problems))
        problem, reminder = fingerprint_problem(args.approvals, spec)
        if problem:
            raise ValueError(problem)
        warnings += [reminder] if reminder else []
    if args.plate and not args.user_plate and not args.draft:
        check_plate_record(args.plate)
    svg = args.render_svg or args.overlay
    if args.render_svg:
        render_svg(spec, args.render_svg, args.plate)
        made.append(args.render_svg)            # 寫成功才算這次建的；同時跑的另一個程序先建的檔不能收
    font = None
    if svg:
        validate_svg(svg, spec)
        try:
            font = resolve_svg_font(ElementTree.fromstring(svg.read_bytes()))
            warnings += check_glyphs(font, spec)
        except ValueError as error:
            if args.rasterize or "方框" in str(error):
                raise
            warnings.append(f"轉圖時會停下：{error}")
    if args.overlay and not args.user_plate and not args.draft:
        warnings += check_embedded_plate(args.overlay, spec, args.spec.parent)
    if args.artifact:
        check_artifact(args.artifact, spec)
        if spec["mode"] == "baked" and not args.draft:
            check_baked_record(args.artifact, required_texts(spec))
        if spec["mode"] == "baked" and not args.no_ocr:
            read_text_on(args.artifact, spec, warnings, plate=False)
        if spec["mode"] == "plate" and not svg:
            warnings.append("沒有附 --overlay final.svg，只核對了成品尺寸，沒有核對圖上的字和數字")
    if args.rasterize:
        print(f"[font] 轉圖使用 {font}")
        if args.plate and not args.user_plate and not args.no_ocr:
            read_text_on(args.plate, spec, warnings, plate=True)
    if svg and (args.rasterize or args.artifact):
        if not args.rasterize and not render_audit.find_chrome():
            warnings.append("找不到 Chrome，沒有量實際畫面，也沒有核對成品和 SVG 是不是同一份；請逐項看原尺寸：切字、疊字、看不清、缺字，"
                            "每個數字和 SVG 對一次")
            return spec
        warnings += filter(None, [render_audit.wrong_chrome_path()])
        digest = hashlib.sha256(svg.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory(prefix="infographic_raster_", ignore_cleanup_errors=True) as work:
            errors, seen, full, runs = look_at(svg, spec, Path(work))
            if args.artifact:
                differences, notes = render_audit.compare_artifact(args.artifact, full, runs, digest)
                seen += notes
                (seen if args.other_exporter or args.draft else errors).extend(differences)
            warnings += seen
            if errors and args.draft:
                warnings += errors
            elif errors:
                raise ValueError("實際畫面沒過：" + "；".join(errors) + f"（截圖在 {render_audit.keep_failure(full)}）")
            if args.rasterize:
                save_new(args.rasterize, render_audit.tag_png(full, digest))
    return spec


def main(argv=None):
    args = build_parser().parse_args(argv)
    warnings, made = [], []       # made：這一次新建、沒過就收掉的 SVG，重跑才不會撞到「已存在」
    try:
        import yaml
    except ImportError as error:
        print(f"FAIL: 共用Python缺少依賴：{error}")
        return 2
    failure = code = None

    def stop(*_):
        raise KeyboardInterrupt

    main_thread = threading.current_thread() is threading.main_thread()
    previous = signal.signal(signal.SIGTERM, stop) if main_thread else None      # 被要求停止時和 Ctrl-C 一樣收尾
    try:
        spec = run_steps(args, yaml, warnings, made)
    except KeyboardInterrupt:           # Chrome 已由 render_views 停掉
        failure, code = "中斷，這次新建的檔案已收掉", 130
    except ImportError as error:
        failure, code = f"共用Python缺少依賴：{error}", 2
    except (ValueError, OSError, ElementTree.ParseError, yaml.YAMLError) as error:
        failure, code = str(error), 1
    except Exception as error:      # 沒料到的輸入也要給一行看得懂的結果，不丟 traceback
        failure, code = f"處理不了這個輸入（{type(error).__name__}）：{error}", 1
    finally:
        if main_thread:
            signal.signal(signal.SIGTERM, previous)
    for warning in dict.fromkeys(warnings):
        print(f"WARN: {warning}")
    if failure is not None:
        for path in made:
            path.unlink(missing_ok=True)
        print(f"FAIL: {failure}")
        return code
    print(json.dumps({"ok": True, "warnings": len(dict.fromkeys(warnings)),
                      "scope": "結構、版型配對與內容量、字數、縮圖字級、引用連結、色票對比、紀錄與資產；有轉圖或附成品時另查實際畫面。"
                               "不證明來源事實，也不證明 AI 圖裡的字沒有錯",
                      "content_fingerprint": content_fingerprint(spec),
                      "min_text_px": min_text_px(spec["canvas"]["width"]),
                      "draft": args.draft,
                      "prompt": str(args.write_prompt) if args.write_prompt else None,
                      "plate": str(args.compose_plate) if args.compose_plate else None,
                      "rendered_svg": str(args.render_svg) if args.render_svg else None,
                      "artifact": str(args.rasterize or args.artifact) if args.rasterize or args.artifact else None},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_INFOGRAPHIC_PY_4C0863CBAF

# visual-prompt-kit/scripts/validate_infographic_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_infographic_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_infographic_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_INFOGRAPHIC_APPROVALS_PY_2A03BBF016'
#!/usr/bin/env python3
"""Block an infographic's final generation until its three approvals are recorded.

Used on its own before handing the plate (or the baked image) to image-generator, and by
validate_infographic.py before it accepts a final composite or raster.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

REQUIRED_APPROVALS = ("資料與文字", "風格與底圖示意", "最終 Prompt")
FINAL_LABEL = "正式生圖"
FINGERPRINT_LABEL = "內容指紋"


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def check_approvals(path: Path, for_handoff: bool = True, during_generation: bool = False) -> list[str]:
    """Problems found; empty means PASS. for_handoff also requires 正式生圖 to be not-started
    (during_generation also accepts in-progress: codex_image.py --approval checks again before each plate)."""
    path = Path(path)
    if not path.is_file():
        return [f"找不到資訊圖確認紀錄：{path}"]
    content = path.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    duplicated = duplicated_labels(content, (*REQUIRED_APPROVALS, FINAL_LABEL))
    if duplicated:
        return [f"「{label}」在確認紀錄裡出現不只一行，請只保留一行目前狀態" for label in duplicated]
    problems = [f"「{label}」還沒有使用者明確確認" for label in REQUIRED_APPROVALS
                if approval_status(content, label) != "confirmed"]
    if for_handoff and not problems:
        status = approval_status(content, FINAL_LABEL)
        allowed = ("not-started", "in-progress") if during_generation else ("not-started",)
        if status not in allowed:
            problems.append(f"「{FINAL_LABEL}」目前是 {status or '缺少狀態'}，不能再啟動一次正式生圖交棒")
    return problems


def load_spec(path: Path):
    """infographic.yaml with the YAML 1.1 surprises switched off: Yes/No/On/Off, 12:30, 0600 and dates stay the text
    the author typed instead of turning into True, 750, 384 or a date object."""
    import yaml

    class PlainLoader(yaml.SafeLoader):
        pass

    PlainLoader.yaml_implicit_resolvers = {
        first: [(tag, pattern) for tag, pattern in rules
                if tag.rsplit(":", 1)[-1] not in {"bool", "int", "float", "timestamp"}]
        for first, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()}
    for tag, pattern, first in (("bool", r"(?:true|True|TRUE|false|False|FALSE)", "tTfF"),
                                ("int", r"[-+]?(?:0|[1-9][0-9_]*)", "-+0123456789"),
                                ("float", r"[-+]?(?:[0-9][0-9_]*\.[0-9_]*|\.[0-9]+)(?:[eE][-+]?[0-9]+)?|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN)",
                                 "-+0123456789.")):
        PlainLoader.add_implicit_resolver(f"tag:yaml.org,2002:{tag}", re.compile(rf"^(?:{pattern})$"), list(first))
    return yaml.load(Path(path).read_text(encoding="utf-8-sig"), Loader=PlainLoader)


def content_fingerprint(spec: dict) -> str:
    """Short hash of what the user confirms under 資料與文字. Zones, colours and fonts are left out on purpose:
    moving a block does not change the confirmed content."""
    keys = ("id", "relation", "layout", "text", "items", "dataset_id", "source_ids")
    content = {key: spec.get(key) for key in ("canvas", "mode", "alt_text", "sources", "datasets")}
    content["sections"] = [{key: section.get(key) for key in keys} for section in spec.get("sections") or []]
    content["source_note"] = (spec.get("source_note") or {}).get("text")
    return hashlib.sha256(json.dumps(content, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()[:12]


def recorded_fingerprint(content: str) -> str:
    """The fingerprint written in the log, however it is dressed (backticks, spaces, a note after it); "" when the
    line is missing or empty, "?" when something is written there that is not a fingerprint."""
    lines = re.findall(rf"(?m)^[ \t]*[-*]?[ \t]*\**{FINGERPRINT_LABEL}\**[ \t]*[：:](.*)$", content)
    written = lines[0].strip(" \t*`") if lines else ""
    codes = set(re.findall(r"(?<![0-9a-z])[0-9a-f]{12}(?![0-9a-z])", " ".join(lines).lower()))
    return "" if not written and len(lines) < 2 else codes.pop() if len(codes) == 1 and len(lines) == 1 else "?"


def fingerprint_problem(path: Path, spec: dict) -> tuple[str, str]:
    """(blocking problem, reminder) for the content confirmed in this log against the spec as it is now."""
    recorded, now = recorded_fingerprint(Path(path).read_text(encoding="utf-8-sig")), content_fingerprint(spec)
    if recorded == "?":
        return f"讀不懂確認紀錄的「{FINGERPRINT_LABEL}」；要是 12 碼的指紋（現在的內容是 {now}），還沒確認就留空", ""
    if not recorded:
        return "", f"確認紀錄沒有內容指紋，查不出確認後有沒有改過數字或文字；內容確認當下請寫「- {FINGERPRINT_LABEL}：{now}」"
    if recorded != now:
        return (f"infographic.yaml 的內容在使用者確認後改過（紀錄 {recorded}，現在 {now}）；"
                f"把改動給使用者重新確認「資料與文字」，再更新{FINGERPRINT_LABEL}"), ""
    return "", ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="驗證單畫布資訊圖是否完成三道使用者確認，可交棒正式生圖。")
    parser.add_argument("approval_log", type=Path, help="任務的 briefs/infographic-approval-log.md 路徑。")
    parser.add_argument("--during-generation", action="store_true",
                        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
                        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。")
    parser.add_argument("--spec", type=Path, help="規格檔；不寫就用確認紀錄上一層資料夾的 infographic.yaml。用來核對內容指紋。")
    args = parser.parse_args(argv)
    try:
        problems = check_approvals(args.approval_log, during_generation=args.during_generation)
    except (OSError, UnicodeDecodeError) as error:
        problems = [f"讀不了確認紀錄（要存成 UTF-8）：{error}"]
    spec_path = args.spec or args.approval_log.resolve().parent.parent / "infographic.yaml"
    if not problems and (args.spec or spec_path.is_file()):
        try:
            problem, reminder = fingerprint_problem(args.approval_log, load_spec(spec_path))
            problems = [problem] if problem else []
            if reminder:
                print(f"WARN: {reminder}")
        except ImportError:
            print("WARN: 沒有 PyYAML，沒有核對內容指紋；改用 python-tools-python 執行")
        except Exception as error:      # any unreadable or malformed spec means the content cannot be checked
            problems = [f"讀不了 {spec_path.name}，沒辦法核對確認過的內容：{error}"]
    elif not problems and recorded_fingerprint(args.approval_log.read_text(encoding="utf-8-sig")):
        problems = [f"確認紀錄有{FINGERPRINT_LABEL}，但找不到 {spec_path.name}；規格放在別處時加 --spec <規格檔>"]
    if problems:
        print("無法正式生圖：")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("PASS：資訊圖三道確認均已完成，可交棒 image-generator 正式生成底圖（或 baked 成品）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_INFOGRAPHIC_APPROVALS_PY_2A03BBF016

# visual-prompt-kit/scripts/validate_landing_page_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_APPROVALS_PY_7D174C9CCF'
#!/usr/bin/env python3
"""Block Landing Page final-image handoff until all required approvals exist."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_APPROVALS = ("結構與優先順序", "圖片數量", "風格與圖面示意", "全套 Prompt")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Landing Page 圖卡是否完成四道確認，可進入逐張正式生圖。"
    )
    parser.add_argument(
        "approval_log",
        type=Path,
        help="任務的 briefs/landing-page-approval-log.md 路徑。",
    )
    parser.add_argument(
        "--during-generation",
        action="store_true",
        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。",
    )
    return parser.parse_args(argv)


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def duplicated_labels(content: str, labels) -> list[str]:
    """Labels written on more than one '- label：' line. An appended second line (for example a later
    revoked or done) would otherwise be ignored by approval_status, so the log must hold exactly one."""
    return [label for label in labels if len(re.findall(rf"(?m)^- {re.escape(label)}：", content)) > 1]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    approval_log = args.approval_log
    if not approval_log.is_file():
        print(f"無法正式生圖：找不到確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8-sig")   # a BOM must not hide the first label
    duplicated = duplicated_labels(content, (*REQUIRED_APPROVALS, "正式生圖"))
    if duplicated:
        print("無法正式生圖：確認紀錄裡以下關卡出現不只一行，請只保留一行目前狀態：")
        for label in duplicated:
            print(f"- {label}")
        return 1
    incomplete = [
        label
        for label in REQUIRED_APPROVALS
        if approval_status(content, label) != "confirmed"
    ]
    if incomplete:
        print("無法正式生圖：以下關卡尚未獲使用者明確確認：")
        for label in incomplete:
            print(f"- {label}")
        return 1

    final_status = approval_status(content, "正式生圖")
    allowed = ("not-started", "in-progress") if args.during_generation else ("not-started",)
    if final_status not in allowed:
        print(
            "無法啟動新的正式生圖交棒："
            f"「正式生圖」目前狀態為 {final_status or '缺少狀態'}。"
        )
        return 1

    print("PASS：四道確認均已完成，可交棒 image-generator 逐張正式生圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_APPROVALS_PY_7D174C9CCF

# visual-prompt-kit/scripts/validate_landing_page_html_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_HTML_APPROVALS_PY_7F9A81197B'
#!/usr/bin/env python3
"""Validate inherited week-3 evidence and required week-4 decisions."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


UPSTREAM_RESULTS = ("區塊清單", "站位符命名", "色票")
AUTO_RESULTS = ("自動風格校準",)
WEEK4_DECISIONS = ("CMS 與排版模式", "排版型態配置")
PALETTE_VARIABLES = (
    "--color-bg",
    "--color-text",
    "--color-accent",
    "--color-muted",
    "--color-placeholder-bg",
)
STYLE_CALIBRATION_MARKERS = (
    "Color",
    "Typography",
    "Surface",
    "Spacing",
    "Image treatment",
    "Placement mapping",
    "Mobile",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證第三週繼承證據與第四週必要決策，可開始或已完成自動 HTML 流程。"
    )
    parser.add_argument(
        "approval_log",
        type=Path,
        help="任務的 briefs/landing-page-html-approval-log.md 路徑。",
    )
    return parser.parse_args()


def approval_status(content: str, label: str) -> str | None:
    match = re.search(rf"(?m)^- {re.escape(label)}：([^\s]+)\s*$", content)
    return match.group(1) if match else None


def validate_inherited_evidence(approval_log: Path) -> list[str]:
    task_root = approval_log.parent.parent
    source_copy = task_root / "source-copy.md"
    image_counts = task_root / "briefs" / "landing-page-image-counts.md"
    visual_dna = task_root / "visual-dna.yaml"
    derived_files = (
        task_root / "briefs" / "landing-page-html-sections.md",
        task_root / "briefs" / "landing-page-html-placeholders.md",
        task_root / "briefs" / "landing-page-html-palette.md",
        task_root / "briefs" / "landing-page-html-style-calibration.md",
    )
    errors: list[str] = []

    if not source_copy.is_file() or not source_copy.read_text(encoding="utf-8").strip():
        errors.append("上游繼承失敗：source-copy.md 不存在或內容為空。")

    if not image_counts.is_file():
        errors.append("上游繼承失敗：找不到 briefs/landing-page-image-counts.md。")
    else:
        image_content = image_counts.read_text(encoding="utf-8")
        if not re.search(r"(?im)^狀態：\s*confirmed\b", image_content):
            errors.append("上游繼承失敗：圖片配置表不是 confirmed。")
        image_paths = sorted(
            set(re.findall(r"`(assets/images/[^`]+\.(?:png|jpg|jpeg|webp))`", image_content, re.I))
        )
        if not image_paths:
            errors.append("上游繼承失敗：圖片配置表沒有正式圖像路徑。")
        for relative_path in image_paths:
            if not (task_root / relative_path).is_file():
                errors.append(f"上游繼承失敗：找不到正式圖像 {relative_path}。")

    if not visual_dna.is_file():
        errors.append("上游繼承失敗：找不到 visual-dna.yaml。")
    else:
        dna_content = visual_dna.read_text(encoding="utf-8")
        if not re.search(r"(?im)^status:\s*confirmed\s*$", dna_content):
            errors.append("上游繼承失敗：visual-dna.yaml 不是 confirmed。")

    for path in derived_files:
        if not path.is_file():
            errors.append(f"上游繼承失敗：找不到自動產物 briefs/{path.name}。")

    palette_file = derived_files[2]
    if palette_file.is_file():
        palette_content = palette_file.read_text(encoding="utf-8")
        missing_variables = [item for item in PALETTE_VARIABLES if item not in palette_content]
        if missing_variables:
            errors.append("上游繼承失敗：五色票缺少 " + "、".join(missing_variables) + "。")

    style_calibration_file = derived_files[3]
    if style_calibration_file.is_file():
        style_content = style_calibration_file.read_text(encoding="utf-8")
        missing_markers = [
            item for item in STYLE_CALIBRATION_MARKERS if item not in style_content
        ]
        if missing_markers:
            errors.append(
                "自動風格校準不完整：缺少 " + "、".join(missing_markers) + "。"
            )

    return errors


def main() -> int:
    approval_log = parse_args().approval_log.resolve()
    if not approval_log.is_file():
        print(f"無法輸出 HTML：找不到確認紀錄：{approval_log}")
        return 1

    content = approval_log.read_text(encoding="utf-8")
    errors: list[str] = []

    upstream_statuses = {label: approval_status(content, label) for label in UPSTREAM_RESULTS}
    invalid_upstream = [
        label for label, status in upstream_statuses.items() if status not in {"confirmed", "inherited"}
    ]
    if invalid_upstream:
        errors.append("以下上游結果尚未確認或繼承：" + "、".join(invalid_upstream) + "。")

    inherited_labels = [label for label, status in upstream_statuses.items() if status == "inherited"]
    if inherited_labels:
        errors.extend(validate_inherited_evidence(approval_log))

    incomplete_auto_results = [
        label
        for label in AUTO_RESULTS
        if approval_status(content, label) not in {"confirmed", "inherited", "auto-completed"}
    ]
    if incomplete_auto_results:
        errors.append("以下自動校準結果尚未完成：" + "、".join(incomplete_auto_results) + "。")

    incomplete_decisions = [
        label for label in WEEK4_DECISIONS if approval_status(content, label) != "confirmed"
    ]
    if incomplete_decisions:
        errors.append("以下第四週決策尚未確認：" + "、".join(incomplete_decisions) + "。")

    final_status = approval_status(content, "分段輸出")
    if final_status not in {"not-started", "in-progress", "complete"} and not (
        final_status and final_status.startswith("complete")
    ):
        errors.append(
            "無法開始分段輸出："
            f"「分段輸出」目前狀態為 {final_status or '缺少狀態'}。"
        )

    if errors:
        print("無法輸出 HTML：")
        for error in errors:
            print(f"- {error}")
        return 1

    completion_note = "完整 HTML 流程已完成。" if final_status and final_status.startswith("complete") else "可開始自動完成 HTML。"
    if inherited_labels:
        print(f"PASS：第三週上游證據完整，第四週必要決策已確認，{completion_note}")
    else:
        print(f"PASS：補缺確認與第四週必要決策均已完成，{completion_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_HTML_APPROVALS_PY_7F9A81197B
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_approvals.py"

# visual-prompt-kit/scripts/validate_landing_page_html_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_HTML_WORKFLOW_PY_4149129969'
#!/usr/bin/env python3
"""Validate the week-4 Landing Page HTML layout workflow contract."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "landing-page-html",
        "references/placements/landing-page-html.md",
        "將上游衍生狀態記為",
        "不得要求使用者再次確認，也不得再詢問風格校準 A／B／C",
        "CMS 與排版模式仍須詢問一次",
        "不得把中間 HTML codeblock 貼進對話",
        "自動完成全部 Part、合併單一 HTML、置換正式圖像",
        "scripts/validate_landing_page_html_approvals.py",
        "Every Section Serves Reading Flow",
    ),
    "references/placements/landing-page-html.md": (
        "# Landing Page HTML 排版版位（第四週）",
        "Every Section Serves Reading Flow",
        "## 第一階段：上游繼承或補缺",
        "### 完整第三週銜接：自動繼承模式",
        "### 直接執行模式",
        "landing-page-html-style-calibration.md",
        "自動風格校準",
        "### 缺少上游產物：補缺模式",
        "### 步驟 1｜接收 Landing Page 文案並解讀區塊（補缺模式）",
        "### 步驟 2｜接收圖片配置表並補上站位符命名（補缺模式）",
        "### 步驟 3｜風格校準（補缺模式）",
        "### 步驟 4｜選擇 CMS 部署模式與排版模式",
        "第四週唯一必要的中途詢問",
        "## 第二階段：排版型態決策",
        "### 步驟 5（路徑 A：互動模式）｜逐區塊確認排版型態",
        "### 步驟 5（路徑 B：一鍵模式）｜自動配置排版型態",
        "## 第三階段：內部分段生成 HTML",
        "### 步驟 6｜建立 HTML 分段輸出計畫",
        "### 步驟 7｜依序寫入全部 Part",
        "### 步驟 8｜每次輸出前自我檢查",
        "--color-placeholder-bg",
        "#F5EFE6",
        "Z-Pattern",
        "F-Pattern",
        "Split-Screen",
        "Asymmetric",
        "Card Grid",
        "Zig-Zag",
        "濫用 `<div>` 視為失敗",
        "禁止使用任何 CSS 框架",
        "避免大量使用 60px、80px 以上的上下 padding",
        "不可使用中文 `src`",
        "<!-- [IMG-XXX] | 比例 | 視覺功能 -->",
        "不得在對話中貼出中間 HTML codeblock",
        "最終回報只提供成品摘要、檔案路徑、大小與驗收結果",
        "響應式效果有限",
        "## 第四階段：合併與存檔",
        "### 步驟 9｜確認全部 Part 已完成",
        "### 步驟 10｜合併全部 Part 並儲存",
        "## 第五階段：完成單一 HTML",
        "## 第六階段：詢問是否建立網站與發佈",
        "### 步驟 11｜把圖片放進站位符",
        "### 步驟 12｜選擇發布目標（完整 HTML 完成後的互動關卡）",
        "### 步驟 13｜依選定目標建立網站",
        "### 步驟 14｜發佈與存取權限",
        "A. Agent 原生 Site",
        "B. Netlify",
        "C. Firebase Hosting",
        "D. GitHub Pages",
        "E. 先不發布",
        "在使用者選定前，不得建立任何遠端資源",
        "部署本身就是公開行為",
        "firebase deploy --only hosting",
        "gh repo view",
        "所有 Part 已完成",
        "不貼中間 Part 或整份程式碼",
        "詢問一次是否發布",
        "沒有殘留的 `placehold.co`",
        "netlify-deploy",
        "發佈與存取權限變更一律需要使用者明確同意",
        "scripts/validate_landing_page_html_approvals.py",
    ),
    "references/placements/landing-page.md": (
        "landing-page-html",
    ),
    "references/handoff-contracts.md": (
        "landing-page-html",
        "第四週",
    ),
    "assets/landing-page-html-approval-log-template.md": (
        "上游素材模式：pending",
        "完整第三週交付可把前三項記為 `inherited`",
        "區塊清單：pending",
        "站位符命名：pending",
        "色票：pending",
        "CMS 與排版模式：pending",
        "排版型態配置：pending",
        "分段輸出：not-started",
        "合併存檔：not-started",
        "圖片置換：not-started",
        "自動風格校準：pending",
        "發布目標：pending",
        "建立網站：not-started",
        "發佈：not-started",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證第四週 Landing Page HTML 排版的上游繼承、內部分段與完整單檔交付契約。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="visual-prompt-kit 套件根目錄；預設為本腳本所在套件。",
    )
    return parser.parse_args()


def main() -> int:
    root = parse_args().root.resolve()
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")

    if errors:
        print("Landing Page HTML 排版流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：Landing Page HTML 排版保有上游自動繼承、缺項補確認、內部分段、自動合併與完整單檔交付契約。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_HTML_WORKFLOW_PY_4149129969
chmod +x "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_html_workflow.py"

# visual-prompt-kit/scripts/validate_landing_page_workflow.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_workflow.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_workflow.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_WORKFLOW_PY_0EEE253C04'
#!/usr/bin/env python3
"""Validate the mandatory copy gate and four approval gates for Landing Page graphics."""

from __future__ import annotations

import argparse
from pathlib import Path


REQUIRED_MARKERS = {
    "SKILL.md": (
        "Landing Page 圖卡的文案入口",
        "你目前有 Landing Page 文案嗎？有的話，請直接貼給我",
        "references/landing-page-mini-copy.md",
        "references/placements/landing-page.md",
        "結構與優先順序／圖片數量／風格與圖面示意／全套 Prompt",
        "scripts/validate_landing_page_approvals.py",
    ),
    "references/landing-page-mini-copy.md": (
        "我們先從主題開始。你這次想介紹或教學的主題是什麼？",
        "一次只問一個主要問題",
        "第 6 項固定為「其他：請自行補充」",
        "800–1,000 個中文字",
    ),
    "references/placements/landing-page.md": (
        "以下只分析原文實際存在的區塊，不新增銷售頁內容。",
        "## Phase 1｜結構解讀與插圖優先順序",
        "### 1.0 視覺密度與參考頁判讀",
        "minimal-support",
        "image-led-full-page",
        "不是整頁圖片覆蓋上限",
        "## Phase 2｜圖片數量與比例確認",
        "### 2.1 整頁覆蓋稽核",
        "placement_role",
        "html_relationship",
        "text_ownership",
        "mobile_behavior",
        "Prompt 中的示例數量只能說明格式",
        "### 3.1 風格選擇（必要互動）",
        "從 Card Style Library 挑選",
        "style.library_record",
        "scripts/validate_visual_dna.py",
        "勇敢先驅／保守穩重／革命性",
        "### 3.2 首張圖面示意與 Prompt 確認（必要互動）",
        "固定 Visual DNA 前綴",
        "固定風格與否定後綴",
        "### 3.3 全套 Prompt 確認（必要互動）",
        "生圖交棒 Prompt Stack",
        "使用以下指令產生圖卡，共 N 張輪播圖卡 output by slide by slide format",
        "### 3.4 正式生成與驗收",
        "scripts/validate_landing_page_approvals.py",
    ),
    "references/handoff-contracts.md": (
        "**Landing Page 圖卡**",
        "scripts/validate_landing_page_approvals.py",
        "Style Library DNA 交棒契約",
        "scripts/validate_visual_dna.py",
        "output by slide by slide format",
    ),
    "assets/landing-page-approval-log-template.md": (
        "結構與優先順序：pending",
        "圖片數量：pending",
        "風格與圖面示意：pending",
        "全套 Prompt：pending",
        "正式生圖：not-started",
        "## 視覺密度與整頁覆蓋",
        "placement_role／html_relationship／text_ownership／mobile_behavior",
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 Landing Page 圖卡的文案入口、四道確認與逐張生圖契約。"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="visual-prompt-kit 套件根目錄；預設為本腳本所在套件。",
    )
    return parser.parse_args()


def main() -> int:
    root = parse_args().root.resolve()
    errors: list[str] = []
    for relative_path, markers in REQUIRED_MARKERS.items():
        path = root / relative_path
        if not path.is_file():
            errors.append(f"缺少檔案：{relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in content:
                errors.append(f"{relative_path} 缺少必要標記：{marker}")

    if errors:
        print("Landing Page 圖卡流程驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：Landing Page 圖卡保有視覺密度、整頁覆蓋、版位角色、四道確認與逐張正式生圖契約。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_LANDING_PAGE_WORKFLOW_PY_0EEE253C04

# visual-prompt-kit/scripts/validate_visual_dna.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_VISUAL_DNA_PY_39432C00D7'
#!/usr/bin/env python3
"""Validate that a visual-dna.yaml faithfully preserves a selected library style."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml


REQUIRED_TOP_LEVEL = (
    "topic",
    "slug",
    "created",
    "style",
    "language",
    "palette",
    "typography",
    "composition",
    "person",
    "forbidden",
)
REQUIRED_LIBRARY_STYLE = (
    "id",
    "name",
    "visual_grammar",
    "reference_prompt",
    "library_record",
)
CONCEPT_RESOLVED_FIELDS = (
    "placement",
    "source_record_usage",
    "active_reference_prompt",
    "precedence",
    "retained_traits",
    "excluded_traits",
)
CONCEPT_PRECEDENCE = (
    "concept-card-hard-constraints",
    "user-confirmed-design-anchor",
    "library-compatible-traits",
    "generic-visual-rules",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證 visual-dna.yaml 的來源忠實度與指定版位的有效 DNA 契約。"
    )
    parser.add_argument("visual_dna", type=Path, help="要驗證的 visual-dna.yaml。")
    parser.add_argument(
        "--library",
        type=Path,
        help="Style Library 的 styles.yaml；style.source=library 時必填。",
    )
    parser.add_argument(
        "--placement",
        choices=("concept-card",),
        help="套用指定版位的額外 DNA 契約；目前支援 concept-card。",
    )
    parser.add_argument(
        "--allow-pending-ratio",
        action="store_true",
        help="只供 Concept Card 的 DNA 確認關使用；允許 composition.aspect_ratio 暫填 pending，供下一關由使用者選定。",
    )
    return parser.parse_args()


def load_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise ValueError(f"無法讀取 YAML：{path}（{error}）") from error


def validate_concept_card_resolution(
    dna: dict[str, Any],
    style: dict[str, Any],
    errors: list[str],
    *,
    allow_pending_ratio: bool,
) -> None:
    resolved = style.get("resolved_design")
    if not isinstance(resolved, dict):
        errors.append("Concept Card 必須有 style.resolved_design mapping。")
        return

    for field in CONCEPT_RESOLVED_FIELDS:
        if field not in resolved or resolved[field] in (None, ""):
            errors.append(f"Concept Card 缺少必要有效 DNA 欄位：style.resolved_design.{field}")

    if resolved.get("placement") != "concept-card":
        errors.append("style.resolved_design.placement 必須是 concept-card。")

    active_prompt = resolved.get("active_reference_prompt")
    if not isinstance(active_prompt, str) or not active_prompt.strip():
        errors.append("style.resolved_design.active_reference_prompt 必須是非空字串。")
    elif style.get("source") == "library":
        raw_prompt = style.get("reference_prompt")
        if resolved.get("source_record_usage") != "audit-only":
            errors.append("Concept Card 的 library 來源必須設定 source_record_usage: audit-only。")
        if isinstance(raw_prompt, str) and raw_prompt.strip() and raw_prompt.strip() in active_prompt:
            errors.append("Concept Card 的有效 Prompt 不得直接帶入完整 style.reference_prompt。")

    if resolved.get("precedence") != list(CONCEPT_PRECEDENCE):
        errors.append(
            "style.resolved_design.precedence 必須依序為 "
            + " → ".join(CONCEPT_PRECEDENCE)
            + "。"
        )

    retained = resolved.get("retained_traits")
    if not isinstance(retained, list) or not all(isinstance(item, str) and item.strip() for item in retained):
        errors.append("style.resolved_design.retained_traits 必須是非空字串組成的 list。")

    excluded = resolved.get("excluded_traits")
    if not isinstance(excluded, list):
        errors.append("style.resolved_design.excluded_traits 必須是 list。")
    else:
        for index, item in enumerate(excluded, start=1):
            if not isinstance(item, dict):
                errors.append(f"excluded_traits 第 {index} 項必須是 mapping。")
                continue
            if not isinstance(item.get("trait"), str) or not item["trait"].strip():
                errors.append(f"excluded_traits 第 {index} 項缺少 trait。")
            if not isinstance(item.get("reason"), str) or not item["reason"].strip():
                errors.append(f"excluded_traits 第 {index} 項缺少 reason。")

    language = dna.get("language")
    if not isinstance(language, dict) or language.get("primary") != "zh-TW":
        errors.append("Concept Card 的 language.primary 必須是 zh-TW。")
    elif language.get("accent") != "none":
        errors.append("Concept Card 的 language.accent 必須是 none。")
    elif not {"en", "ja"}.issubset(set(language.get("forbidden", []))):
        errors.append("Concept Card 的 language.forbidden 必須包含 en 與 ja。")

    person = dna.get("person")
    if not isinstance(person, dict) or person.get("mode") != "none":
        errors.append("Concept Card 的 person.mode 必須是 none。")

    composition = dna.get("composition")
    if not isinstance(composition, dict):
        errors.append("Concept Card 的 composition 必須是 mapping。")
    else:
        aspect_ratio = composition.get("aspect_ratio")
        if allow_pending_ratio and aspect_ratio == "pending":
            pass
        elif not isinstance(aspect_ratio, str) or not re.fullmatch(r"[1-9]\d*:[1-9]\d*", aspect_ratio):
            errors.append(
                "Concept Card 的 composition.aspect_ratio 必須是正整數比例，例如 16:9、1:1、4:5、9:16 或 3:2。"
            )
        if not isinstance(composition.get("blocks_max"), int) or composition["blocks_max"] > 3:
            errors.append("Concept Card 的 composition.blocks_max 不得大於 3。")
        if composition.get("ashirai_max") != 0:
            errors.append("Concept Card 的 composition.ashirai_max 必須是 0。")
        if not isinstance(composition.get("decoration_max"), int) or composition["decoration_max"] > 2:
            errors.append("Concept Card 的 composition.decoration_max 不得大於 2。")


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    if args.allow_pending_ratio and args.placement != "concept-card":
        errors.append("--allow-pending-ratio 只能與 --placement concept-card 一起使用。")
    if not args.visual_dna.is_file():
        print(f"驗證失敗：找不到 visual DNA：{args.visual_dna}")
        return 1

    try:
        dna = load_yaml(args.visual_dna)
    except ValueError as error:
        print(f"驗證失敗：{error}")
        return 1

    if not isinstance(dna, dict):
        print("驗證失敗：visual-dna.yaml 根節點必須是 mapping。")
        return 1

    for field in REQUIRED_TOP_LEVEL:
        if field not in dna:
            errors.append(f"缺少必要欄位：{field}")

    style = dna.get("style")
    if not isinstance(style, dict):
        errors.append("style 必須是 mapping。")
    elif style.get("source") == "library":
        for field in REQUIRED_LIBRARY_STYLE:
            if field not in style or style[field] in (None, ""):
                errors.append(f"style.source=library 時缺少必要欄位：style.{field}")
        if args.library is None:
            errors.append("style.source=library 時必須提供 --library <styles.yaml>。")
        elif not args.library.is_file():
            errors.append(f"找不到 Style Library：{args.library}")
        elif not errors:
            try:
                library = load_yaml(args.library)
            except ValueError as error:
                errors.append(str(error))
            else:
                styles = library.get("styles") if isinstance(library, dict) else None
                selected = next(
                    (item for item in styles or [] if isinstance(item, dict) and item.get("id") == style["id"]),
                    None,
                )
                if selected is None:
                    errors.append(f"Style Library 找不到 id={style['id']}。")
                else:
                    if style.get("name") != selected.get("name_zh"):
                        errors.append("style.name 必須等於來源 name_zh。")
                    if style.get("reference_prompt") != selected.get("prompt"):
                        errors.append("style.reference_prompt 必須逐字等於來源 prompt。")
                    if style.get("library_record") != selected:
                        errors.append("style.library_record 必須逐欄等於來源完整 style record。")
    elif style.get("source") not in {"builtin", "user-description", "design-proposal"}:
        errors.append("style.source 必須是 library、builtin、user-description 或 design-proposal。")

    if not isinstance(dna.get("language"), dict):
        errors.append("language 必須是 mapping。")
    if not isinstance(dna.get("palette"), dict):
        errors.append("palette 必須是 mapping。")
    if not isinstance(dna.get("typography"), dict):
        errors.append("typography 必須是 mapping。")
    if not isinstance(dna.get("composition"), dict):
        errors.append("composition 必須是 mapping。")
    if not isinstance(dna.get("person"), dict):
        errors.append("person 必須是 mapping。")
    if not isinstance(dna.get("forbidden"), list):
        errors.append("forbidden 必須是 list。")

    if args.placement == "concept-card" and isinstance(style, dict):
        validate_concept_card_resolution(
            dna,
            style,
            errors,
            allow_pending_ratio=args.allow_pending_ratio,
        )

    if errors:
        print("Visual DNA 驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    if args.placement == "concept-card" and args.allow_pending_ratio and dna.get("composition", {}).get("aspect_ratio") == "pending":
        print("PASS：Concept Card 視覺 DNA 已確認；比例仍待下一關由使用者選定。")
    elif args.placement == "concept-card":
        print("PASS：Concept Card 同時保留完整來源記錄與可生圖的有效 DNA。")
    else:
        print("PASS：visual-dna.yaml 完整保留已選 Style Library 記錄、原始 Prompt 與共用 DNA schema。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_VALIDATE_VISUAL_DNA_PY_39432C00D7

# visual-prompt-kit/scripts/tests/test_approvals.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_approvals.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_approvals.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_APPROVALS_PY_9465EA7385'
import contextlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[2]
SCRIPTS = SKILL / "scripts"
TEMPLATES = {   # validator -> its approval log template
    "validate_concept_card_approvals": "concept-card-approval-log-template.md",
    "validate_landing_page_approvals": "landing-page-approval-log-template.md",
    "validate_high_density_knowledge_card_approvals": "high-density-knowledge-card-approval-log-template.md",
    "validate_infographic_approvals": "infographic-approval-log-template.md",
    "validate_cover_approvals": "cover-approval-log-template.md",
    "validate_carousel_approvals": "carousel-approval-log-template.md",
}


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ApprovalValidatorTests(unittest.TestCase):
    """Handoff mode needs 正式生圖 not-started; --during-generation (codex_image.py --approval) also takes in-progress."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def run_validator(self, module, log, *extra):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = module.main([str(log), *extra])
        return code, out.getvalue()

    def log(self, template, status, final):
        text = (SKILL / "assets" / template).read_text(encoding="utf-8")
        text = text.replace("：pending", f"：{status}").replace("正式生圖：not-started", f"正式生圖：{final}")
        path = self.dir / template
        path.write_text(text, encoding="utf-8")
        return path

    def test_every_validator(self):
        for name, template in TEMPLATES.items():
            module = load(name)
            with self.subTest(validator=name):
                pending = self.log(template, "pending", "not-started")
                self.assertEqual(self.run_validator(module, pending)[0], 1)
                self.assertEqual(self.run_validator(module, pending, "--during-generation")[0], 1)
                ready = self.log(template, "confirmed", "not-started")
                self.assertEqual(self.run_validator(module, ready)[0], 0)
                self.assertEqual(self.run_validator(module, ready, "--during-generation")[0], 0)
                running = self.log(template, "confirmed", "in-progress")
                self.assertEqual(self.run_validator(module, running)[0], 1)
                self.assertEqual(self.run_validator(module, running, "--during-generation")[0], 0)
                done = self.log(template, "confirmed", "done")
                self.assertEqual(self.run_validator(module, done, "--during-generation")[0], 1)
                appended = self.log(template, "confirmed", "in-progress")
                with appended.open("a", encoding="utf-8") as fh:
                    fh.write("\n- 正式生圖：done\n")
                code, text = self.run_validator(module, appended, "--during-generation")
                self.assertEqual(code, 1, text)
                self.assertIn("正式生圖", text)
                revoked = self.log(template, "confirmed", "not-started")
                first_label = next(line[2:].split("：")[0] for line in revoked.read_text(encoding="utf-8").splitlines()
                                   if line.startswith("- ") and line.endswith("：confirmed"))
                with revoked.open("a", encoding="utf-8") as fh:
                    fh.write(f"\n- {first_label}：revoked\n")
                self.assertEqual(self.run_validator(module, revoked)[0], 1)
                self.assertEqual(self.run_validator(module, revoked, "--during-generation")[0], 1)
                bom = self.log(template, "confirmed", "not-started")
                lines = bom.read_text(encoding="utf-8").splitlines()
                start = next(i for i, line in enumerate(lines) if line.startswith("- "))   # a label is the first line
                bom.write_bytes(b"\xef\xbb\xbf" + "\n".join(lines[start:]).encode("utf-8") + b"\n")
                self.assertEqual(self.run_validator(module, bom)[0], 0)
                missing = self.dir / "missing.md"
                self.assertEqual(self.run_validator(module, missing, "--during-generation")[0], 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_APPROVALS_PY_9465EA7385

# visual-prompt-kit/scripts/tests/test_image_aspect.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_image_aspect.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_image_aspect.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_IMAGE_ASPECT_PY_C7E0D8CED7'
import contextlib
import importlib.util
import io
from pathlib import Path
import struct
import tempfile
import unittest
from unittest import mock
import zlib

SCRIPTS = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("vpk_validate_image_aspect", SCRIPTS / "validate_image_aspect.py")
ASPECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ASPECT)


def png_bytes(width, height):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + b"\x10\x20\x30" * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))


def jpeg_with_fill_bytes(width, height):
    """A JPEG header whose SOF0 marker is padded with 0xFF fill bytes (allowed by the JPEG spec)."""
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
    sof0 = b"\xff\xff\xff\xc0" + struct.pack(">HBHH", 17, 8, height, width) + b"\x00" * 12
    return b"\xff\xd8" + app0 + sof0 + b"\xff\xd9"


class ImageAspectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / "ok.png").write_bytes(png_bytes(1080, 1350))
        (self.dir / "wide.png").write_bytes(png_bytes(1080, 1080))
        (self.dir / "cut.png").write_bytes(png_bytes(8, 10)[:20])
        (self.dir / "note.png").write_text("not an image", encoding="utf-8")
        (self.dir / "fill.jpg").write_bytes(jpeg_with_fill_bytes(1080, 1350))
        whole = png_bytes(1080, 1350)
        (self.dir / "half.png").write_bytes(whole[:-20])   # good header, saved halfway
        (self.dir / "hurt.png").write_bytes(whole[:60] + bytes([whole[60] ^ 0xFF]) + whole[61:])
        (self.dir / "empty.png").write_bytes(whole[:33] + whole[-12:])   # no picture data
        (self.dir / "half.jpg").write_bytes(jpeg_with_fill_bytes(1080, 1350)[:-2])
        self.cases = [
            ["ok.png", "--ratio", "4:5"],
            ["wide.png", "--ratio", "4:5"],
            ["cut.png", "--ratio", "4:5"],
            ["note.png", "--ratio", "4:5"],
            ["missing.png", "--ratio", "4:5"],
            ["ok.png", "--ratio", "4:5", "--tolerance-pixels", "nan"],
            ["ok.png", "--ratio", "4:5", "--tolerance-pixels", "inf"],
            ["ok.png", "wide.png", "--ratio", "1:1"],
            ["fill.jpg", "--ratio", "4:5"],
        ] + [[name, "--ratio", "4:5"] for name in ("half.png", "hurt.png", "empty.png", "half.jpg")]
        self.expected = [0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1]
        try:
            from PIL import Image
        except ImportError:
            return
        Image.new("RGB", (1080, 1350)).save(self.dir / "ok.jpg", "JPEG")
        Image.new("RGB", (1080, 1350)).save(self.dir / "ok.webp", "WEBP")
        (self.dir / "half.webp").write_bytes((self.dir / "ok.webp").read_bytes()[:-10])
        self.cases += [["ok.jpg", "--ratio", "4:5"], ["ok.webp", "--ratio", "4:5"], ["ok.webp", "--ratio", "1:1"],
                       ["half.webp", "--ratio", "4:5"]]
        self.expected += [0, 0, 1, 1]

    def run_case(self, fn, case):
        argv = [str(self.dir / a) if a.endswith((".png", ".jpg", ".webp")) else a for a in case]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fn(argv)
        return code, out.getvalue()

    def test_builtin_copy(self):
        self.assertEqual(len(self.cases), len(self.expected))
        for case, expected in zip(self.cases, self.expected):
            with self.subTest(case=case):
                code, text = self.run_case(ASPECT.builtin_main, case)
                self.assertEqual(code, expected, text)
                self.assertNotIn("Traceback", text)

    def test_jpeg_fill_bytes_before_sof(self):
        self.assertEqual(ASPECT.read_dimensions(self.dir / "fill.jpg"), (1080, 1350))

    def test_falls_back_without_image_generator(self):
        with mock.patch.object(ASPECT, "PRIMARY", self.dir / "nowhere.py"):
            self.assertIsNone(ASPECT.load_primary(ASPECT.PRIMARY))
        broken = self.dir / "broken.py"
        broken.write_text("import no_such_module_here\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(ASPECT.load_primary(broken))

    @unittest.skipUnless(ASPECT.PRIMARY.is_file(), "image-generator is not installed next to visual-prompt-kit")
    def test_delegates_to_image_generator_and_matches_it(self):
        primary = ASPECT.load_primary()
        self.assertIsNotNone(primary)
        for case in self.cases:
            with self.subTest(case=case):
                self.assertEqual(self.run_case(ASPECT.builtin_main, case), self.run_case(primary, case))
        with mock.patch.object(ASPECT, "builtin_main", side_effect=AssertionError("built-in copy ran")):
            self.assertEqual(self.run_case(ASPECT.main, self.cases[0])[0], 0)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_IMAGE_ASPECT_PY_C7E0D8CED7

# visual-prompt-kit/scripts/tests/test_infographic.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_PY_3D7840365A'
import base64
from copy import deepcopy
import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree

SPEC = importlib.util.spec_from_file_location("infographic", Path(__file__).resolve().parents[1] / "validate_infographic.py")
INFOGRAPHIC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INFOGRAPHIC)


class InfographicTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        (self.base / "visual-dna.yaml").write_text("style: test", encoding="utf-8")
        self.spec = {
            "schema": "infographic-v1", "canvas": {"width": 1200, "height": 900},
            "mode": "plate", "alt_text": "A two, B three", "style_ref": "visual-dna.yaml",
            "palette": {"text": "1F1F1F", "background": "FFFFFF"},
            "sources": [{"id": "source", "title": "test input", "locator": "test.csv rows 1-2"}],
            "datasets": [{"id": "data", "source_id": "source", "unit": "items",
                          "values": [{"label": "A", "value": 2}, {"label": "B", "value": 3}]}],
            "sections": [{"id": "comparison", "relation": "data", "layout": "bar",
                          "text": "Comparison", "dataset_id": "data",
                          "zone": {"x": 20, "y": 20, "width": 1000, "height": 800}}]}
        self.addCleanup(self.temporary.cleanup)

    def test_render_and_verify_exact_text_and_values(self):
        INFOGRAPHIC.validate_spec(self.spec, self.base)
        output = self.base / "result.svg"
        INFOGRAPHIC.render_svg(self.spec, output)
        INFOGRAPHIC.validate_svg(output, self.spec)
        self.assertIn("A: 2 items", output.read_text())

    def test_missing_source_rejected(self):
        self.spec["sources"] = []
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_null_objects_rejected(self):
        for field in ("canvas", "palette"):
            changed = deepcopy(self.spec)
            changed[field] = None
            with self.assertRaises(ValueError):
                INFOGRAPHIC.validate_spec(changed, self.base)
        self.spec["sections"][0]["zone"] = None
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_baked_numbers_rejected(self):
        self.spec["mode"] = "baked"
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_nonfinite_data_rejected(self):
        self.spec["datasets"][0]["values"][0]["value"] = float("nan")
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_low_contrast_rejected(self):
        self.spec["palette"]["text"] = "F2F0EA"
        self.spec["palette"]["background"] = "F7F5F0"
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_duplicate_and_unhashable_ids_rejected(self):
        self.spec["sections"].append(deepcopy(self.spec["sections"][0]))
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)
        self.spec["sections"][0]["id"] = ["bad"]
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_outside_zone_rejected(self):
        self.spec["sections"][0]["zone"]["width"] = 2000
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_changed_value_in_overlay_rejected(self):
        output = self.base / "result.svg"
        INFOGRAPHIC.render_svg(self.spec, output)
        self.spec["datasets"][0]["values"][0]["value"] = 8
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_svg(output, self.spec)

    def test_executable_svg_rejected(self):
        output = self.base / "result.svg"
        INFOGRAPHIC.render_svg(self.spec, output)
        root = ElementTree.fromstring(output.read_bytes())
        root.set("onload", "alert(1)")
        output.write_bytes(ElementTree.tostring(root))
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_svg(output, self.spec)

    def test_no_overwrite(self):
        output = self.base / "result.svg"
        output.write_text("keep")
        with self.assertRaises(FileExistsError):
            INFOGRAPHIC.render_svg(self.spec, output)
        self.assertEqual(output.read_text(), "keep")

    def test_css_and_animation_bypasses_rejected(self):
        for label, mutation in (
            ("import", lambda root: setattr(ElementTree.SubElement(root, "style"), "text", '@IMPORT "https://example.invalid/style.css";')),
            ("url", lambda root: ElementTree.SubElement(root, "rect", {"fill": "URL(https://example.invalid/p.svg#x)"})),
            ("escape", lambda root: root.set("style", r"fill: u\72l(https://example.invalid/p.svg#x)")),
            ("animation", lambda root: ElementTree.SubElement(root, "set", {"attributeName": "href", "to": "https://example.invalid/p.png"})),
            ("base", lambda root: root.set("{http://www.w3.org/XML/1998/namespace}base", "https://example.invalid/")),
        ):
            output = self.base / (label + ".svg")
            INFOGRAPHIC.render_svg(self.spec, output)
            root = ElementTree.fromstring(output.read_bytes())
            mutation(root)
            output.write_bytes(ElementTree.tostring(root))
            with self.assertRaises(ValueError):
                INFOGRAPHIC.validate_svg(output, self.spec)

    def test_plate_bytes_and_transparency_preserved(self):
        from PIL import Image
        plate = self.base / "plate.png"
        Image.new("RGBA", (1200, 900), (20, 40, 60, 0)).save(plate)
        output = self.base / "result.svg"
        INFOGRAPHIC.render_svg(self.spec, output, plate)
        INFOGRAPHIC.validate_svg(output, self.spec)
        root = ElementTree.fromstring(output.read_bytes())
        image = next(element for element in root.iter() if element.tag.split("}")[-1] == "image")
        self.assertEqual(base64.b64decode(image.get("href").split(",", 1)[1]), plate.read_bytes())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_PY_3D7840365A

# visual-prompt-kit/scripts/tests/test_infographic_audit.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic_audit.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic_audit.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_AUDIT_PY_D7B61DA77A'
"""Checks on what the picture really looks like, reminders about the spec, prompts, zone plates and the content
fingerprint. The picture tests need Chrome and are skipped without it; no test draws an AI image or needs a network."""
import base64
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
import re
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from copy import deepcopy
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import infographic_advice as ADVICE  # noqa: E402
import infographic_hints as HINTS  # noqa: E402
import infographic_plate as PLATE  # noqa: E402
import infographic_render_audit as AUDIT  # noqa: E402
import infographic_stops as STOPS  # noqa: E402
import validate_infographic as INFO  # noqa: E402
import validate_infographic_approvals as APPROVALS  # noqa: E402

LOG = "- 資料與文字：confirmed\n- 風格與底圖示意：confirmed\n- 最終 Prompt：confirmed\n- 正式生圖：in-progress\n"
DNA = {"style": {"source": "user-description", "reference_prompt": "warm paper texture", "library_record": {"chars": ["手感"]}},
       "language": {"forbidden": ["ja", "en"]}, "palette": {"text_primary": "#1F1F1F", "background": "#FFFFFF"},
       "typography": {"heading": "黑體"}, "composition": {"aspect_ratio": "4:3", "ashirai_max": 2, "blocks_max": 3},
       "person": {"mode": "none"}, "forbidden": ["logo"]}
FONT = next((name for name in ("Noto Sans TC", "PingFang TC", "Heiti TC", "Noto Sans CJK TC", "Microsoft JhengHei")
             if any(name in family for family in INFO.installed_families())), None)
CHROME = AUDIT.find_chrome() and FONT


def zone(x, y, width, height):
    return {"x": x, "y": y, "width": width, "height": height}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        patcher = mock.patch.object(tempfile, "tempdir", str(self.base))      # failed runs keep their screenshot here
        patcher.start()
        self.addCleanup(patcher.stop)
        (self.base / "briefs").mkdir()
        self.log = self.base / "briefs" / "infographic-approval-log.md"
        self.log.write_text(LOG, encoding="utf-8")
        self.write_yaml(DNA, "visual-dna.yaml")
        self.spec = {
            "schema": "infographic-v1", "canvas": {"width": 1200, "height": 900}, "mode": "plate",
            "alt_text": "示範資料：甲班 92%、乙班 64%，甲班最高。", "style_ref": "visual-dna.yaml",
            "palette": {"text": "1F1F1F", "background": "FFFFFF"}, "font_family": [FONT or "Helvetica"],
            "brief": {"audience": "教師", "purpose": "示範", "key_message": "甲班最高", "surface": "貼文"},
            "sources": [{"id": "S1", "title": "示範資料", "locator": "demo.csv 第 2 列"}],
            "datasets": [{"id": "D1", "source_id": "S1", "unit": "%", "as_of": "2026-12",
                          "values": [{"label": "甲班", "value": 92}, {"label": "乙班", "value": 64}]}],
            "sections": [{"id": "bars", "relation": "data", "layout": "bar", "text": "作業繳交率", "dataset_id": "D1",
                          "zone": zone(60, 60, 1000, 500)},
                         {"id": "end", "relation": "focus", "layout": "text", "text": "甲班交得最齊",
                          "zone": zone(60, 600, 1000, 120)}],
            "source_note": {"zone": zone(60, 800, 1000, 60)}}

    def write_yaml(self, data, name="infographic.yaml"):
        import yaml
        path = self.base / name
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
        return path

    def cli(self, *extra, spec=None, approvals=True):
        path = self.write_yaml(self.spec if spec is None else spec)
        arguments = [str(path), *(["--approvals", str(self.log)] if approvals else []), "--no-ocr", *map(str, extra)]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = INFO.main(arguments)
        return code, out.getvalue()

    def warnings(self, spec=None, dna=DNA):
        spec = self.spec if spec is None else spec
        INFO.validate_spec(spec, self.base)
        return "\n".join(ADVICE.spec_warnings(spec, dna))

    def record(self, image, prompt=PLATE.PLATE_RULES):
        data = {"schema": "ai-image-record-v1", "sha256": hashlib.sha256(image.read_bytes()).hexdigest(), "prompt": prompt}
        image.with_name(image.name + ".ai.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return image

    def picture(self, name, size=(1200, 900), colour=(240, 240, 235), stripes=None):
        from PIL import Image
        image = Image.new("RGB", size, colour)
        for top in range(0, size[1], 24) if stripes else []:
            image.paste(stripes, (0, top, size[0], top + 12))
        image.save(self.base / name)
        return self.base / name


class ReminderTests(Base):
    def test_a_complete_spec_has_no_reminders(self):
        self.assertEqual(self.warnings(), "")

    def test_each_likely_mistake_is_named(self):
        def changed(edit):
            spec = deepcopy(self.spec)
            edit(spec)
            return self.warnings(spec)
        cases = {
            "不認得的欄位 item": lambda s: s["sections"][1].update(item=["漏了 s"]),
            "不認得的欄位 slides": lambda s: s.update(slides=[]),
            "brief 沒寫齊": lambda s: s.pop("brief"),
            "太短": lambda s: s.update(alt_text="甲班 92%"),
            "數字 95": lambda s: s.update(alt_text="示範資料：甲班 95%、乙班 64%，甲班最高。"),
            "沒有寫到任何一個資料數值": lambda s: s.update(alt_text="兩個班級的作業繳交率長條圖，甲班最高。"),
            "待補": lambda s: s["sources"][0].update(locator="待補"),
            "brief 還留著": lambda s: s["brief"].update(audience="待填：給誰看"),
            "沒有 as_of": lambda s: s["datasets"][0].pop("as_of"),
            "重複的標籤": lambda s: s["datasets"][0]["values"][1].update(label="甲班"),
            "看不到資料來源": lambda s: s.pop("source_note"),
            "不會出現在圖上": lambda s: s["datasets"].append(dict(deepcopy(s["datasets"][0]), id="D2")),
            "zone 重疊": lambda s: s["sections"][1].update(zone=zone(60, 500, 1000, 120)),
            "不是 visual DNA 寫的 4:3": lambda s: s["canvas"].update(height=1000),
            "visual DNA 的 text_primary": lambda s: s["palette"].update(text="000000"),
        }
        for words, edit in cases.items():
            with self.subTest(words):
                self.assertIn(words, changed(edit))

    def test_numbers_without_a_source(self):
        def ask(text, **fields):
            spec = deepcopy(self.spec)
            spec["sections"][1].update(text=text, **fields)
            return "不在任何 dataset" in self.warnings(spec)
        for text in ("成績提升 37%", "３７人參加", "百分之三十七的人", "有三成的人", "2019 年起", "體重 95kg", "勾股數 3,5,7"):
            self.assertTrue(ask(text), text)
        for text in ("Sales up 37%", "NT 500", "師生比 1:9"):
            self.assertTrue(ask(text), text)
        for text in ("7-11 門市", "24 小時營業", "12:30 集合", "5W1H 提問法", "iPhone 17 上市", "PISA 2025", "甲班 92% 最高", "3 個步驟", "第 5 課", "A4 與 MP4", "GPT-5 做的", "三人完成任務", "唯一成功的班", "5G 網路",
                     "甲班百分之九十二", "2026 年 12 月"):
            self.assertFalse(ask(text), text)
        self.assertFalse(ask("2019 年起", source_ids=["S1"]))
        self.assertFalse(ask("3²＋4²＝5²", number_note="公式舉例"))
        spec = deepcopy(self.spec)
        spec["sections"][0].update(text="甲班 95% 最高", source_ids=["S1"])      # a chart section must match its own data
        self.assertIn("數字 95", self.warnings(spec))

    def test_ordinary_words_are_not_taken_for_placeholders_or_wrong_numbers(self):
        def ask(**fields):
            spec = deepcopy(self.spec)
            spec["alt_text"] = fields.pop("alt", spec["alt_text"])
            spec["datasets"][0].update(fields.pop("data", {}))
            spec["sections"][1].update(fields)
            return self.warnings(spec)
        for text in ("請填寫報名表", "訂單待確認", "政府期待補助偏鄉"):
            self.assertEqual(ask(text=text), "", text)
        for text in ("來源待補", "待確認", "標題：TBD"):
            self.assertIn("沒填完", ask(text=text), text)
        for alt in ("2026 年 12 月資料：甲班 92%、乙班 64%", "甲班百分之九十二，乙班百分之六十四，甲班最高"):
            self.assertEqual(ask(alt=alt), "", alt)
        big = {"unit": "人", "values": [{"label": 2024, "value": 12000}, {"label": 2025, "value": -5}]}
        self.spec["sections"][0].update(relation="metric", layout="metric")
        self.assertEqual(ask(data=big, alt="2024 年 1.2 萬人，2025 年減少 5 人"), "")
        self.assertIn("95、46", ask(data={"unit": "kg"}, alt="甲班平均 95kg、乙班平均 46kg，甲班最重"))
        self.assertEqual(ask(text="a² + b² = c²", items=["3² + 4² = 5²"], number_note="公式", alt="甲班 92，例如 3、4、5 的直角三角形"), "")

    def test_yaml_words_and_times_stay_as_typed_and_thousands_commas_are_blocked(self):
        path = self.base / "infographic.yaml"

        def load(values, extra=""):
            import yaml
            spec = deepcopy(self.spec)
            text = yaml.safe_dump(spec, allow_unicode=True, sort_keys=False)
            start = text.index("  values:\n")
            path.write_text(text[:start] + "  values:\n" + values + text[text.index("sections:"):] + extra, encoding="utf-8")
            return INFO.validate_spec(APPROVALS.load_spec(path), self.base)
        spec = load("  - {label: Yes, value: 62}\n  - {label: 12:30, value: 64}\n  - {label: 0912, value: 1_000}\n")
        self.assertEqual([(r["label"], r["value"]) for r in spec["datasets"][0]["values"]], [("Yes", 62), ("12:30", 64), ("0912", 1000)])
        self.assertEqual(len(load("  - label: 甲\n    value: 2\n    note:\n  - {label: 乙, value: 3}\n")["datasets"][0]["values"]), 2)     # an empty column
        for values in ("  - {label: 甲班, value: 1,234}\n", "  - {label: 甲班, value: 1,034}\n", "  - {label: 甲班, value: '1,234'}\n", "  - {label: true, value: 3}\n"):
            with self.assertRaises(ValueError):
                load(values)
        self.spec["palette"] = {"text": 111111, "background": "FFFFFF"}
        self.assertEqual(INFO.validate_spec(self.spec, self.base)["palette"]["text"], "111111")

    def test_reminders_do_not_change_the_exit_code(self):
        self.spec.pop("brief")
        code, out = self.cli(approvals=False)
        self.assertEqual(code, 0)
        self.assertIn("WARN: brief", out)

    def test_wrong_types_and_unknown_sources_are_blocked(self):
        for edit in (lambda s: s["sections"][1].update(text=2026), lambda s: s.update(alt_text={"a": 1}),
                     lambda s: s["sections"][1].update(source_ids=["S9"]), lambda s: s.update(text_scale=9),
                     lambda s: s["source_note"].update(text="來源：某網站"), lambda s: s["sections"][1].update(id="source_note")):
            spec = deepcopy(self.spec)
            edit(spec)
            with self.assertRaises(ValueError):
                INFO.validate_spec(spec, self.base)

    def test_emoji_do_not_ask_for_another_font(self):
        with mock.patch.object(INFO, "font_gaps", return_value=("🎯✨🫨\u20e3", "", "")):
            self.assertEqual(INFO.check_glyphs("Some Font", self.spec), [])
        with mock.patch.object(INFO, "font_gaps", return_value=("🎯課\U00020BB7", "", "")):           # a rare Han letter is not an emoji
            self.assertIn("沒有這些字：課\U00020BB7；", INFO.check_glyphs("Some Font", self.spec)[0])

    def test_font_gaps(self):
        answers = {"--format=%{charset}\n": ["20-7e 5099"], "--format=%{family}\n": []}
        with mock.patch.object(ADVICE, "_listed", side_effect=lambda query, form: answers[form]):
            self.assertEqual(ADVICE.font_gaps("Some Font", "備課 A1\ufe0f\u20e3"), ("\u20e3課", "\u20e3課", ""))
            with mock.patch.object(INFO, "font_gaps", ADVICE.font_gaps), self.assertRaisesRegex(ValueError, "方框"):
                INFO.check_glyphs("Some Font", self.spec)
            answers["--format=%{family}\n"] = [".LastResort"]                  # macOS: this font has a box for every code
            self.assertEqual(ADVICE.font_gaps("Some Font", "備課"), ("課", "", "課"))
            with mock.patch.object(INFO, "font_gaps", ADVICE.font_gaps):
                self.assertIn("轉圖時會實際量", INFO.check_glyphs("Some Font", self.spec)[0])
            answers["--format=%{family}\n"] = [".LastResort", "Other Font"]
            self.assertEqual(ADVICE.font_gaps("Some Font", "備課"), ("課", "", ""))
        with mock.patch.object(ADVICE, "_listed", return_value=None):
            self.assertIsNone(ADVICE.font_gaps("Some Font", "備課"))


class LayoutTests(Base):
    def sizes(self, spec):
        out = self.base / f"{len(list(self.base.iterdir()))}.svg"
        INFO.render_svg(spec, out)
        INFO.validate_svg(out, spec)
        return [int(size) for size in re.findall(r'font-size="(\d+)"', out.read_text(encoding="utf-8"))], out.read_text(encoding="utf-8")

    def test_text_grows_to_fill_the_zones_and_can_be_fixed(self):
        grown, text = self.sizes(self.spec)
        self.assertGreater(max(grown), 34)
        self.assertEqual(min(grown), 24)                       # the source line stays small
        self.assertIn("資料來源：示範資料（2026-12）", text)
        self.spec["text_scale"] = 1
        self.assertEqual(max(self.sizes(self.spec)[0]), 34)

    def test_overlapping_blocks_are_blocked_but_touching_ones_are_not(self):
        self.spec["sections"][1]["zone"] = zone(60, 100, 1000, 120)
        with self.assertRaisesRegex(ValueError, "疊在一起"):
            INFO.render_svg(self.spec, self.base / "a.svg")
        self.spec["sections"][1]["zone"] = zone(60, 560, 1000, 120)
        INFO.render_svg(self.spec, self.base / "b.svg")

    def test_long_source_line_wraps_and_is_checked(self):
        self.spec["sources"][0]["title"] = "很長的來源名稱" * 9
        self.spec["source_note"]["zone"] = zone(60, 760, 1000, 120)
        _, text = self.sizes(self.spec)
        self.assertGreater(text.count("很長的來源名稱"), 5)
        self.spec["source_note"]["zone"] = zone(60, 860, 1000, 30)
        with self.assertRaisesRegex(ValueError, "short"):
            INFO.render_svg(self.spec, self.base / "c.svg")

    def test_english_source_line_wraps_between_words(self):
        self.spec["sources"][0]["title"] = "World Health Organization Global Health Observatory Annual Statistics Report 2025 Edition"
        self.spec["source_note"]["zone"] = zone(60, 760, 700, 130)
        lines = [line[0] for line in INFO.plan_note(self.spec, 24)[0]]
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(line == line.strip() for line in lines))
        self.assertEqual(" ".join(lines), INFO.source_note_text(self.spec))
        self.spec["sources"][0]["title"] = "https://example.com/" + "a" * 120
        self.assertGreater(len(INFO.plan_note(self.spec, 24)[0]), 2)

    def test_font_names_are_quoted(self):
        self.spec["font_family"] = ["Source Sans 3", 'x" onload="y', "serif"]
        self.assertIn("""font-family="'Source Sans 3', 'x onload=y', serif, sans-serif\"""", self.sizes(self.spec)[1])

    def test_a_missing_folder_is_created(self):
        self.assertEqual(self.cli("--render-svg", self.base / "drafts" / "deep" / "preview.svg", approvals=False)[0], 0)

    def test_own_svg_is_checked_for_size_repeats_and_text_in_defs(self):
        self.spec["sections"] = [
            {"id": name, "relation": "comparison", "layout": "comparison", "text": title, "items": ["免費", speed], "zone": zone(left, 60, 500, 500)}
            for name, title, speed, left in (("a", "方案一", "快", 60), ("b", "方案二", "慢", 640))]
        self.spec.update(datasets=[], sources=[], source_note=None, alt_text="兩個方案都免費，差在速度快慢")
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg)
        text = svg.read_text(encoding="utf-8")
        for change, words in ((lambda t: t.replace('width="1200" height="900"', 'width="600" height="450"'), "width"),
                              (lambda t: "・".join(t.rsplit("・免費", 1)), "免費"),
                              (lambda t: t.replace('<g id="b"', '<defs><g id="b"').replace("</g></svg>", "</g></defs></svg>"), "方案二")):
            svg.write_text(change(text), encoding="utf-8")
            self.assertNotEqual(change(text), text)
            with self.assertRaisesRegex(ValueError, words):
                INFO.validate_svg(svg, self.spec)
        svg.write_text(text.replace(' width="1200" height="900"', "", 1), encoding="utf-8")
        INFO.validate_svg(svg, self.spec)

    def test_outside_resources_are_blocked_however_they_are_written(self):
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg)
        text = svg.read_text(encoding="utf-8")
        for value in ("url(https://example.invalid/a.svg#x)", "url(https://example.invalid/a.svg#x", "url( 'https://example.invalid/a'",
                      'image-set(&quot;https://example.invalid/a.png&quot; 1x)', 'src(&quot;https://example.invalid/a&quot;)'):
            svg.write_text(text.replace('<g id="end"', f'<g mask="{value}" id="end"'), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "外部", msg=value):
                INFO.validate_svg(svg, self.spec)
        svg.write_text(text.replace('<g id="end"', '<g mask="url( \'#m\')" id="end"'), encoding="utf-8")
        INFO.validate_svg(svg, self.spec)

    def test_only_utf8_svg_is_read(self):
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg)
        body = svg.read_text(encoding="utf-8").split("?>", 1)[1]
        for encoding, declared in (("utf-16", "utf-16"), ("utf-16-le", "utf-16"), ("big5", "big5"), ("utf-8", "iso-8859-1")):
            head = f'<?xml version="1.0" encoding="{declared}"?><!DOCTYPE svg [<!ENTITY x "77">]>'
            svg.write_bytes((head + body).encode(encoding, "ignore"))
            with self.assertRaisesRegex(ValueError, "UTF-8", msg=encoding):
                INFO.validate_svg(svg, self.spec)
        svg.write_bytes(b"\xef\xbb\xbf" + body.encode("utf-8"))
        INFO.validate_svg(svg, self.spec)

    def test_timeline_years_are_not_glued_to_a_step_number(self):
        self.spec["sections"][1].update(relation="timeline", layout="steps", items=["1998 建校", "2005 擴建", "2016 改制"],
                                        zone=zone(60, 600, 1000, 180), source_ids=["S1"])
        self.assertNotIn("1. 1998", self.sizes(self.spec)[1])

    def test_a_longer_label_does_not_stand_in_for_a_missing_one(self):
        self.assertEqual(AUDIT.missing_texts(["班: 9 分", "甲班: 9 分"], ["甲班: 9 分"]), ["班: 9 分"])
        self.assertEqual(AUDIT.missing_texts(["驗算", "驗算答案"], ["1. 驗算", "2. 驗算答案"]), [])

    def test_neighbouring_lines_do_not_merge_into_another_text(self):
        wanted = ["早睡早起", "早睡", "早起"]
        self.assertEqual(AUDIT.missing_texts(wanted, wanted), [])
        self.assertEqual(AUDIT.missing_texts(wanted, ["早睡早起", "早起"]), ["早睡"])
        self.assertEqual(AUDIT.missing_texts(["甲班進步最多"], ["甲班進步", "最多"]), [])          # one sentence on two lines
        element = AUDIT.ElementTree.fromstring('<text>早睡早起<tspan x="1" dy="9">早睡</tspan><tspan x="1" dy="9">早<tspan fill="red">起</tspan></tspan></text>')
        self.assertEqual(INFO.text_lines(element), wanted)
        self.spec.update(datasets=[], source_note=None, alt_text="三個標題依序是早睡早起、早睡、早起")
        self.spec["sections"] = [{"id": f"s{n}", "relation": "focus", "layout": "text", "text": text, "zone": zone(60, 60 + n * 250, 1000, 200)}
                                 for n, text in enumerate(wanted)]
        self.sizes(self.spec)

    def test_a_large_embedded_plate_does_not_hit_the_svg_limit(self):
        import os
        from PIL import Image
        plate = self.base / "noise.png"
        Image.frombytes("RGB", (2400, 1800), os.urandom(2400 * 1800 * 3)).save(plate)
        self.spec["canvas"] = {"width": 2400, "height": 1800}
        out = self.base / "big.svg"
        INFO.render_svg(self.spec, out, plate)
        self.assertGreater(out.stat().st_size, INFO.SVG_LIMIT)
        INFO.validate_svg(out, self.spec)

    def test_a_failed_run_leaves_no_svg_behind(self):
        self.spec["sections"][1]["zone"] = zone(60, 100, 1000, 120)
        out = self.base / "final.svg"
        self.assertEqual(self.cli("--render-svg", out)[0], 1)
        self.assertFalse(out.exists())
        out.write_text("keep")
        self.assertEqual(self.cli("--render-svg", out)[0], 1)
        self.assertEqual(out.read_text(), "keep")


class PromptAndPlateTests(Base):
    def test_plate_prompt_has_the_rules_and_none_of_the_text(self):
        self.spec["sections"][0]["visual"] = "a calm paper desk"
        prompt = PLATE.build_prompt(self.spec, DNA)
        for words in (PLATE.PLATE_RULES, "warm paper texture", "1200x900", "a calm paper desk", "手感", "Japanese hiragana", "No people"):
            self.assertIn(words, prompt)
        for words in ("作業繳交率", "92", "typography", "aspect_ratio", "ashirai", str(self.base), str(Path.home())):
            self.assertNotIn(words, prompt)

    def test_the_rules_match_the_reference(self):
        reference = (SCRIPTS.parent / "references" / "placements" / "infographic.md").read_text(encoding="utf-8")
        self.assertIn(PLATE.PLATE_RULES, reference)

    def test_baked_prompt_quotes_every_text(self):
        self.spec.update(mode="baked", datasets=[], source_note=None)
        self.spec["sections"] = [{"id": "a", "relation": "process", "layout": "steps", "text": "用 AI 備課",
                                  "items": ["定任務", "選畫面", "寫講稿"], "zone": zone(0, 0, 900, 900)}]
        prompt = PLATE.build_prompt(self.spec, DNA)
        for text in ("用 AI 備課", "定任務", "選畫面", "寫講稿"):
            self.assertIn(f'"{text}"', prompt)
        self.assertIn("outside the quoted strings", prompt)

    def test_baked_prompt_has_the_source_line(self):
        self.spec.update(mode="baked", datasets=[])
        self.spec["sections"] = [{"id": "a", "relation": "focus", "layout": "text", "text": "每天走路", "source_ids": ["S1"], "zone": zone(0, 0, 900, 600)}]
        out = self.base / "p.md"
        self.assertEqual(self.cli("--write-prompt", out, approvals=False)[0], 0)
        line, prompt = INFO.source_note_text(self.spec), out.read_text(encoding="utf-8")
        self.assertIn(f'"{line}"', prompt)
        self.assertIn("Source line: x 5%-88%, y 89%-96%", prompt)
        art = self.picture("final.png", stripes=(0, 0, 0))
        self.record(art, prompt)
        self.assertEqual(self.cli("--artifact", art)[0], 0)
        self.record(art, prompt.replace(line, ""))
        self.assertIn("資料來源", self.cli("--artifact", art)[1])
        self.spec["mode"] = "plate"
        self.assertNotIn(line, PLATE.build_prompt(self.spec, DNA, source_line=line))

    def test_a_phone_picture_with_a_second_frame_is_used_as_jpeg(self):
        from PIL import Image
        photo = Image.effect_noise((1200, 900), 9).convert("RGB")
        photo.save(self.base / "phone.jpg", format="MPO", save_all=True, append_images=[photo.resize((300, 225))])
        with Image.open(self.base / "phone.jpg") as image:
            self.assertEqual(image.format, "MPO")
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg, self.base / "phone.jpg")
        INFO.validate_svg(svg, self.spec)

    def test_write_prompt_does_not_overwrite_and_needs_a_reference_prompt(self):
        out = self.base / "briefs" / "prompt.md"
        self.assertEqual(self.cli("--write-prompt", out, approvals=False)[0], 0)
        self.assertEqual(self.cli("--write-prompt", out, approvals=False)[0], 1)
        with self.assertRaisesRegex(ValueError, "reference_prompt"):
            PLATE.build_prompt(self.spec, {"style": {}})

    def compose(self):
        parts = []
        for section in self.spec["sections"]:
            size = (section["zone"]["width"], section["zone"]["height"])
            image = self.record(self.picture(f"zone-{section['id']}.png", size, (230, 235, 240)))
            parts += ["--zone-plate", f"{section['id']}={image}"]
        return self.cli("--compose-plate", self.base / "plate.png", *parts, approvals=False)

    def test_zone_plates_are_joined_and_stay_traceable(self):
        code, out = self.compose()
        self.assertEqual(code, 0, out)
        PLATE.check_plate_record(self.base / "plate.png")
        self.assertEqual(self.cli("--plate", self.base / "plate.png", "--render-svg", self.base / "a.svg")[0], 0)
        self.picture("zone-end.png", (1000, 120), (0, 0, 0))                   # swapped after joining
        code, out = self.cli("--plate", self.base / "plate.png", "--render-svg", self.base / "b.svg")
        self.assertEqual(code, 1)
        self.assertIn("重新合成", out)

    def test_zone_plate_mistakes(self):
        image = self.record(self.picture("wrong.png", (500, 500)))
        for value, words in ((f"end={image}", "zone 是"), (f"nope={image}", "區塊有"), (str(image), "區塊有")):
            code, out = self.cli("--compose-plate", self.base / "plate.png", "--zone-plate", value, approvals=False)
            self.assertEqual(code, 1)
            self.assertIn(words, out)
        self.assertFalse((self.base / "plate.png").exists())
        self.record(self.picture("zone.png", (1000, 120)), prompt="a bar chart")
        code, out = self.cli("--compose-plate", self.base / "plate.png", "--zone-plate", f"end={self.base / 'zone.png'}", approvals=False)
        self.assertIn("禁項段", out)

    def test_damaged_or_turned_plates(self):
        from PIL import Image
        whole = self.picture("whole.png", colour=(200, 220, 230)).read_bytes()
        Image.effect_noise((1200, 900), 40).convert("RGB").save(self.base / "whole.jpg")
        photo = (self.base / "whole.jpg").read_bytes()
        for name, data in (("cut.png", whole[:len(whole) // 2]), ("cut.jpg", photo[:len(photo) // 2]), ("bad.png", whole[:60] + b"\0" + whole[61:])):
            (self.base / name).write_bytes(data)
            with self.assertRaises(ValueError, msg=name):
                INFO.render_svg(self.spec, self.base / "x.svg", self.base / name)
        turned = Image.Exif()
        turned[0x0112] = 6
        Image.new("RGB", (1200, 900), (240, 240, 240)).save(self.base / "wrong.jpg", exif=turned)     # shown as 900x1200
        with self.assertRaisesRegex(ValueError, "900x1200"):
            INFO.render_svg(self.spec, self.base / "x.svg", self.base / "wrong.jpg")
        phone = Image.new("RGB", (900, 1200), (240, 240, 240))
        phone.paste((200, 0, 0), (0, 0, 900, 100))
        phone.save(self.base / "phone.jpg", exif=turned, quality=95)
        INFO.render_svg(self.spec, self.base / "ok.svg", self.base / "phone.jpg")
        with Image.open(io.BytesIO(PLATE.open_picture(self.base / "phone.jpg")[0])) as image:
            self.assertEqual(image.size, (1200, 900))
            self.assertGreater(image.convert("RGB").getpixel((1190, 400))[0], 150)
            self.assertNotIn(0x0112, image.getexif())
        code, out = self.cli("--artifact", self.base / "phone.jpg")
        self.assertEqual(code, 1)

    def test_a_record_that_is_not_an_object_is_reported(self):
        plate = self.picture("plate.png")
        plate.with_name("plate.png.ai.json").write_text("[]", encoding="utf-8")
        code, out = self.cli("--plate", plate, "--render-svg", self.base / "a.svg")
        self.assertEqual(code, 1)
        self.assertIn("紀錄格式不對", out)

    def test_every_embedded_picture_needs_a_record(self):
        plate, chart = self.record(self.picture("plate.png")), self.picture("chart.png", (300, 200), (10, 20, 200))
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg, plate)
        code = base64.b64encode(chart.read_bytes()).decode()
        svg.write_text(svg.read_text(encoding="utf-8").replace("</svg>", f'<image width="300" height="200" href="data:image/png;base64,{code}" /></svg>'),
                       encoding="utf-8")
        self.assertIn("1 張", INFO.check_embedded_plate(svg, self.spec, self.base)[0])
        self.record(chart)
        self.assertEqual(INFO.check_embedded_plate(svg, self.spec, self.base), [])

    def test_embedded_plate_in_an_own_svg_is_looked_up(self):
        plate = self.record(self.picture("plate.png"), prompt="paper with a chart")
        svg = self.base / "own.svg"
        INFO.render_svg(self.spec, svg, plate)
        with self.assertRaisesRegex(ValueError, "禁項段"):
            INFO.check_embedded_plate(svg, self.spec, self.base)
        self.record(plate)
        self.assertEqual(INFO.check_embedded_plate(svg, self.spec, self.base), [])
        (self.base / "plate.png.ai.json").unlink()
        self.assertIn("--user-plate", INFO.check_embedded_plate(svg, self.spec, self.base)[0])


class FingerprintTests(Base):
    def gate(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = APPROVALS.main([str(self.log), "--during-generation", *extra])
        return code, out.getvalue()

    def test_changed_content_needs_a_new_confirmation(self):
        self.write_yaml(self.spec)
        code, out = self.gate()
        self.assertEqual(code, 0)
        self.assertIn("沒有內容指紋", out)
        self.log.write_text(LOG + f"- 內容指紋：{APPROVALS.content_fingerprint(self.spec)}\n", encoding="utf-8")
        self.assertEqual(self.gate(), (0, self.gate()[1]))
        self.assertNotIn("WARN", self.gate()[1])
        self.spec["sections"][1]["zone"]["y"] = 610                            # moving a block is not a content change
        self.write_yaml(self.spec)
        self.assertEqual(self.gate()[0], 0)
        self.spec["datasets"][0]["values"][1]["value"] = 46
        self.write_yaml(self.spec)
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("確認後改過", out)
        self.assertIn("確認後改過", self.cli("--render-svg", self.base / "f.svg", "--artifact", self.picture("x.png"))[1])

    def test_fingerprint_is_read_however_it_is_dressed(self):
        self.write_yaml(self.spec)
        code = APPROVALS.content_fingerprint(self.spec)
        for line in (f"- 內容指紋：`{code}`", f"- 內容指紋： {code}", f"- 內容指紋：{code}（12/28 確認）", f"* **內容指紋**: {code.upper()}"):
            self.log.write_text(LOG + line + "\n", encoding="utf-8")
            self.assertEqual(self.gate()[0], 0, line)
            self.assertNotIn("WARN", self.gate()[1], line)
        for line in ("- 內容指紋：已確認", f"- 內容指紋：{code[:10]}", f"- 內容指紋：`{'0' * 12}`"):
            self.log.write_text(LOG + line + "\n", encoding="utf-8")
            self.assertEqual(self.gate()[0], 1, line)
        self.log.write_text(LOG + "- 內容指紋：\n- 確認日期：202612280000\n", encoding="utf-8")
        self.assertEqual(self.gate()[0], 0)
        self.assertIn("沒有內容指紋", self.gate()[1])

    def test_the_visible_source_line_is_part_of_the_content(self):
        self.spec["source_note"]["text"] = "資料來源：示範資料，樣本 1200 人"
        before = APPROVALS.content_fingerprint(self.spec)
        self.spec["source_note"]["text"] = "資料來源：示範資料，樣本 12 人"
        self.assertNotEqual(APPROVALS.content_fingerprint(self.spec), before)

    def test_a_spec_under_another_name_is_still_compared(self):
        self.log.write_text(LOG + f"- 內容指紋：{APPROVALS.content_fingerprint(self.spec)}\n", encoding="utf-8")
        other = self.write_yaml(self.spec, "v2.yaml")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("--spec", out)
        self.assertEqual(self.gate("--spec", str(other))[0], 0)
        self.spec["datasets"][0]["values"][0]["value"] = 29
        self.assertEqual(self.gate("--spec", str(self.write_yaml(self.spec, "v2.yaml")))[0], 1)

    def test_a_log_in_another_encoding_is_reported(self):
        self.log.write_bytes(LOG.encode("big5"))
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("UTF-8", out)

    def test_two_fingerprint_lines_are_rejected(self):
        self.log.write_text(LOG + "- 內容指紋：aaaaaaaaaaaa\n- 內容指紋：bbbbbbbbbbbb\n", encoding="utf-8")
        self.assertEqual(self.gate()[0], 1)

    def test_a_log_without_a_spec_next_to_it_still_works(self):
        self.assertEqual(self.gate()[0], 0)
        self.assertEqual(self.gate("--spec", str(self.base / "none.yaml"))[0], 1)


class CleanUpTests(Base):
    def fake_chrome(self, body):
        fake = self.base / "fake chrome.sh"
        fake.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        fake.chmod(0o755)
        return fake

    @unittest.skipUnless(hasattr(os, "killpg") and FONT, "POSIX only")
    def test_an_interrupted_run_leaves_nothing_behind(self):
        fake, mark = self.fake_chrome(f'echo $$ >> "{self.base}/pids"\nsleep 60 &\nwait\n'), self.base / "pids"
        for number, sent in enumerate((signal.SIGTERM, signal.SIGINT)):
            mark.unlink(missing_ok=True)
            spec, svg = self.write_yaml(self.spec), self.base / "final.svg"
            process = subprocess.Popen(
                [sys.executable, str(SCRIPTS / "validate_infographic.py"), str(spec), "--approvals", str(self.log), "--no-ocr",
                 "--render-svg", str(svg), "--rasterize", str(self.base / "final.png")],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True, start_new_session=True,
                preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL),     # 測試放在 shell 背景（&）跑時，SIGINT 會被繼承成忽略
                env={**os.environ, "CHROME_PATH": str(fake), "TMPDIR": str(self.base), "PYTHONDONTWRITEBYTECODE": "1", "INFOGRAPHIC_CHROME_SLOTS": "2"})
            limit = time.time() + 30
            while time.time() < limit and (not mark.is_file() or len(mark.read_text().split()) < 2):
                time.sleep(0.05)
            started = time.time()
            process.send_signal(sent)
            out = process.communicate(timeout=30)[0]
            self.assertEqual(process.returncode, 130, out)
            self.assertLess(time.time() - started, 10)
            self.assertFalse(svg.exists())
            self.assertEqual(list(self.base.glob("infographic_*_*")), [])
            for pid in mark.read_text().split():
                with self.assertRaises(ProcessLookupError):
                    os.killpg(int(pid), 0)

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_a_hung_chrome_is_stopped_with_its_children(self):
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(self.fake_chrome("sleep 60 &\nwait\n"))}), mock.patch.object(AUDIT, "CHROME_LIMIT", 1):
            started = time.time()
            with self.assertRaisesRegex(ValueError, "試了兩次.*1 秒內沒轉完"):
                AUDIT.run_chrome(self.base / "a.svg", 100, 100)
            self.assertLess(time.time() - started, 10)

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_a_child_missed_by_the_first_stop_is_stopped_again(self):
        """A child started at the very moment of the stop survives it and keeps the output pipe open."""
        kill, missed = AUDIT._kill, []

        def first_misses(process):
            if missed:
                return kill(process)
            missed.append(process.pid)
            os.kill(process.pid, signal.SIGKILL)                                 # the leader only
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(self.fake_chrome("sleep 60 &\nwait\n"))}), mock.patch.object(AUDIT, "CHROME_LIMIT", 0.5), \
                mock.patch.object(AUDIT, "_kill", first_misses):
            started = time.time()
            with self.assertRaises(ValueError):
                AUDIT.run_chrome(self.base / "a.svg", 100, 100)
        self.assertLess(time.time() - started, 10)
        for _ in range(40):                                                      # the group is gone once the child has been collected
            try:
                os.killpg(missed[0], 0)
            except (ProcessLookupError, PermissionError):
                break
            time.sleep(0.05)
        else:
            self.fail("the child is still running")

    def test_stopping_goes_on_until_every_chrome_is_gone(self):
        stubborn, times = object(), []

        def kill(process):
            times.append(process)
            if len(times) == 3:
                AUDIT._running.discard(process)
        AUDIT._running.add(stubborn)
        self.addCleanup(AUDIT._running.discard, stubborn)
        self.addCleanup(AUDIT._stopping.clear)
        with mock.patch.object(AUDIT, "_kill", kill):
            AUDIT.stop_chrome()
        self.assertEqual(times, [stubborn] * 3)

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_a_failed_picture_does_not_stop_the_next_one(self):
        svg = self.base / "a.svg"
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>字</text></svg>', encoding="utf-8")
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(self.fake_chrome("exit 3\n"))}):
            with self.assertRaisesRegex(ValueError, "結束代碼 3|已中斷"):
                AUDIT.render_views(svg, self.base, 10, 10)
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(self.fake_chrome("echo fine\n"))}):
            self.assertEqual(AUDIT.run_chrome(svg, 10, 10).strip(), "fine")

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_only_two_run_at_once_and_the_number_can_be_changed(self):
        fake = self.fake_chrome(f'echo + >> "{self.base}/log"\nsleep 0.15\necho - >> "{self.base}/log"\n')
        for seats, most in (("", AUDIT.CHROME_SLOTS), ("1", 1), ("3", 3)):
            (self.base / "log").unlink(missing_ok=True)
            with mock.patch.dict(os.environ, {"CHROME_PATH": str(fake), "INFOGRAPHIC_CHROME_SLOTS": seats}), AUDIT.ThreadPoolExecutor(6) as pool:
                list(pool.map(lambda _: AUDIT.run_chrome(self.base / "a.svg", 100, 100), range(6)))
            now = peak = 0
            for mark in (self.base / "log").read_text().split():
                now += 1 if mark == "+" else -1
                peak = max(peak, now)
            self.assertEqual((now, peak), (0, most), seats)

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_chrome_ending_without_a_picture_gets_one_more_try(self):
        fake = self.fake_chrome(f'echo x >> "{self.base}/tries"\ntest $(wc -l < "{self.base}/tries") -ge $NEEDED && cp "{self.base}/ready.png" "{self.base}/out.png"\ntest $NEEDED = 9 && kill -9 $$\nexit 7\n')
        self.picture("ready.png")
        for needed, works in (("1", True), ("2", True), ("3", False), ("9", False)):
            for name in ("tries", "out.png"):
                (self.base / name).unlink(missing_ok=True)
            with self.subTest(needed), mock.patch.dict(os.environ, {"CHROME_PATH": str(fake), "NEEDED": needed}):
                if works:
                    AUDIT.screenshot(self.base / "a.svg", self.base / "out.png", 1200, 900)
                else:
                    with self.assertRaisesRegex(ValueError, "試了兩次.*結束代碼 " + ("7" if needed == "3" else "-9，被 macOS 的安全檢查擋下")):
                        AUDIT.screenshot(self.base / "a.svg", self.base / "out.png", 1200, 900)
                self.assertEqual(len((self.base / "tries").read_text().split()), min(int(needed), 2))

    @unittest.skipUnless(hasattr(os, "killpg"), "POSIX only")
    def test_a_chrome_that_does_not_close_is_not_waited_for(self):
        """Once what was asked for is there, the run is over, whatever Chrome is still doing; half a file does not count."""
        self.picture("ready.png")
        half = self.base / "half.png"
        half.write_bytes((self.base / "ready.png").read_bytes()[:-20])
        for source, works in (("ready.png", True), ("half.png", False), (None, False)):
            (self.base / "out.png").write_bytes((self.base / "ready.png").read_bytes())      # left over from an earlier run
            fake = self.fake_chrome((f'cp "{self.base}/{source}" "{self.base}/out.png"\n' if source else "") + "sleep 60\n")
            started = time.time()
            with self.subTest(source), mock.patch.dict(os.environ, {"CHROME_PATH": str(fake)}), mock.patch.object(AUDIT, "CHROME_LIMIT", 3):
                if works:
                    AUDIT.screenshot(self.base / "a.svg", self.base / "out.png", 1200, 900)
                else:
                    with self.assertRaisesRegex(ValueError, "3 秒內沒轉完"):
                        AUDIT.screenshot(self.base / "a.svg", self.base / "out.png", 1200, 900)
                self.assertLess(time.time() - started, 4 if works else 12)
        fake = self.fake_chrome("printf 'one '\nsleep 0.5\nprintf 'two'\nsleep 60\n")
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(fake)}):
            started = time.time()
            self.assertEqual(AUDIT.run_chrome(self.base / "a.svg", 100, 100, made=lambda text: "two" in text), "one two")
        self.assertLess(time.time() - started, 5)

    def test_chrome_is_started_without_a_network(self):
        with mock.patch.dict(os.environ, {"CHROME_PATH": str(self.fake_chrome('echo "$@"\n'))}):
            self.assertIn("--host-resolver-rules=MAP * ~NOTFOUND", AUDIT.run_chrome(self.base / "a.svg", 100, 100))

    def test_a_chosen_browser_comes_first_and_a_wrong_path_is_mentioned(self):
        chosen, usual = self.fake_chrome(""), self.base / "usual"
        app = self.base / "Some Browser.app" / "Contents" / "MacOS"
        app.mkdir(parents=True)
        for path in (app / "Some Browser", usual):
            path.write_text("#!/bin/sh\n", encoding="utf-8")
            path.chmod(0o755)
        with mock.patch.object(AUDIT, "CHROME_CANDIDATES", ["/nowhere/either", str(usual)]):
            for value, expected in (("", usual), (str(chosen), chosen), (str(self.base / "Some Browser.app"), app / "Some Browser"), ("/nowhere/chrome", usual)):
                with self.subTest(value), mock.patch.dict(os.environ, {"CHROME_PATH": value}):
                    self.assertEqual(AUDIT.find_chrome(), str(expected))
                    self.assertEqual("/nowhere/chrome 不存在，改用" in AUDIT.wrong_chrome_path(), value == "/nowhere/chrome")

    def test_without_chrome_the_message_leads_to_a_finished_picture(self):
        """The three steps in the message, with a stand-in for the other tool that exports the PNG."""
        svg, png = self.base / "final.svg", self.picture("final.png", stripes=(0, 0, 0))
        with mock.patch.dict(os.environ, {"CHROME_PATH": "/nowhere/chrome"}), mock.patch.object(AUDIT, "CHROME_CANDIDATES", []):
            with mock.patch.object(INFO, "render_svg", side_effect=AssertionError("nothing may be made first")):
                code, out = self.cli("--render-svg", svg, "--rasterize", self.base / "x.png")
            self.assertEqual(code, 1)
            for words in ("/nowhere/chrome", "Edge", "--render-svg", "--other-exporter", "沒有 Chrome 時"):
                self.assertIn(words, out)
            self.assertFalse(svg.exists())
            self.assertEqual(self.cli("--render-svg", svg)[0], 0)
            code, out = self.cli("--overlay", svg, "--artifact", png, "--other-exporter")
            self.assertEqual(code, 0)
            self.assertIn("請逐項看原尺寸", out)
        reference = (SCRIPTS.parent / "references" / "placements" / "infographic.md").read_text(encoding="utf-8")
        self.assertIn("## 沒有 Chrome 時", reference)

    def test_only_the_latest_rejected_pictures_are_kept(self):
        for _ in range(AUDIT.KEEP_FAILURES + 3):
            kept = AUDIT.keep_failure(self.picture("full.png", (20, 20)))
        self.assertTrue(kept.is_file())
        self.assertEqual(len(list(kept.parent.iterdir())), AUDIT.KEEP_FAILURES)

    def test_a_file_that_appears_meanwhile_is_not_overwritten(self):
        target = self.base / "final.png"
        target.write_text("使用者的檔", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            INFO.save_new(target, b"new")
        self.assertEqual(target.read_text(encoding="utf-8"), "使用者的檔")

    def test_unexpected_input_gives_one_line_not_a_traceback(self):
        with mock.patch.object(INFO, "render_svg", side_effect=RuntimeError("怪東西")):
            code, out = self.cli("--render-svg", self.base / "a.svg", approvals=False)
        self.assertEqual(code, 1)
        self.assertIn("FAIL: 處理不了這個輸入（RuntimeError）", out)


class RuleTests(unittest.TestCase):
    """A picture is stopped by what the sealed judgement (infographic_stops) stops and a second, direct look confirms. Nothing else can."""

    # sha256 of infographic_stops.py. It is a copy of what was in use on 2026-12-28; relaxing a rule belongs in infographic_render_audit
    SEALED = "f82ae6aa7666b8973064e17d1b7a470d5141b80845be79a0cdfcb913fa316ced"

    def test_the_sealed_judgement_has_not_been_touched(self):
        text = Path(STOPS.__file__).read_text(encoding="utf-8")                 # line ends do not count
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), self.SEALED, "infographic_stops.py 是封存的判斷：要放寬就改 infographic_render_audit 的量法")

    def test_the_second_look_can_only_take_stops_away(self):
        """Whatever is measured, right or wrong: what the sealed judgement lets through is never stopped."""
        letters = [("甲", 1.0, 1.0), ("乙", 0.5, 2.0), ("一", 0.9, 1.1)]
        problems = [("超出畫布，會被切掉", True), ("對比不到 3:1，讀不出來；換文字色、換底圖或加底框", False), ("看不到（藏起來、透明、被蓋住、被裁掉或和底色幾乎同色）", False),
                    ("縮放後不到 24px，縮圖看不清", True), ("沒有字型可用，畫成方框或空白；換字或換 font_family", True)]
        seen = set()
        for inside, unread, struck, pale in itertools.product((None, True, False), (letters, letters[:1], letters[2:], []), (letters[2:], []), (True, False)):
            for stopped in (letters, letters[1:2], []):
                run = {"text": "甲乙一", "whole": "甲乙一", "planned": True, "pale": pale, "bad": letters, "unread": unread, "struck": struck, **({} if inside is None else {"inside": inside}), **({"stopped": stopped} if stopped else {})}
                other = {**run, "text": "沒被擋"}
                other.pop("stopped", None)
                stops = [(run, problem, "「甲乙一」") for problem, always in problems if always or stopped]
                with mock.patch.object(STOPS, "judge", return_value=([], [], stops)), mock.patch.object(AUDIT, "_read_again"):
                    errors, warnings = AUDIT._verdict([], [run, other], {}, [], 24, [])
                kept = {problem for problem, _ in problems if any(line.endswith(problem) for line in errors)}
                self.assertEqual(len(kept), len(errors))
                self.assertLessEqual(kept, {problem for _, problem, _ in stops})
                self.assertFalse(any("沒被擋" in line for line in errors), errors)
                self.assertLessEqual({problem for problem, always in problems[3:]}, kept)      # nothing measures these a second time
                self.assertEqual(problems[0][0] in kept, inside is not True)
                self.assertEqual(problems[1][0] in kept, any(item in unread for item in stopped))
                seen.add((len(errors), bool(warnings)))
        self.assertGreater(len(seen), 4)

    def judged(self, *changes, share=0.0, weak=0.0, turned=False, stops=True, listed=9, middle=2.0):
        """What is stopped (or mentioned) for texts of the spec with these measures; 1000x1000, smallest size 24."""
        runs = [{"text": f"第{n}句話", "whole": f"第{n}句話", "box": [100, 100 + n * 100, 300, 140 + n * 100], "cells": [], "colour": "rgb(0, 0, 0)", "turned": turned,
                 "flipped": False, "fit": 1, "size": 40, "section": "", **change} for n, change in enumerate(changes)]
        with mock.patch.object(STOPS, "_legibility", return_value=([("字", share, middle)], weak)):
            found = AUDIT._verdict([], runs, {"canvas": {"width": 1000, "height": 1000}, "sections": []}, [run["text"] for run in runs[:listed]], 24, [])
        return [line.split("」")[-1] for line in found[0 if stops else 1]]

    def test_the_limits_have_not_become_stricter(self):
        """Just inside and just outside of every limit as it was before the guesses were added."""
        self.assertEqual((STOPS.UNREADABLE, STOPS.BAD_SHARE), (3.0, 1 / 3))
        for inside, outside, words in (({"fit": 0.7}, {"fit": 0.69}, "被壓扁"), ({"size": 23.5}, {"size": 23.4}, "縮放後不到"), ({"box": [-1, 0, 1001, 1001]}, {"box": [-1.1, 0, 90, 40]}, "超出畫布"),
                                       ({"box": [0, 0, 1001, 40]}, {"box": [0, 0, 1001.1, 40]}, "超出畫布"), ({}, {"flipped": True}, "顛倒"), ({}, {"tofu": "字"}, "沒有字型可用")):
            with self.subTest(outside):
                self.assertEqual(self.judged(inside), [])
                self.assertEqual(len(self.judged(outside)), 1)
                self.assertIn(words, self.judged(outside)[0])
        self.assertEqual(self.judged({}, share=0.33), [])
        self.assertIn("對比不到", self.judged({}, share=0.34)[0])
        self.assertEqual((self.judged({}, weak=0.09, stops=False), self.judged({}, weak=0.11)), ([], []))
        self.assertIn("4.5:1", self.judged({}, weak=0.11, stops=False)[0])
        near = {"box": [100, 100, 300, 140]}                                       # both limits at once: 12 across and 8 down for 40px
        self.assertEqual(self.judged(near, {"box": [288, 100, 400, 140]}), [])
        self.assertEqual(self.judged(near, {"box": [100, 132, 300, 172]}), [])
        self.assertEqual(self.judged(near, {"box": [287, 131, 400, 171]}), ["疊在一起"])
        self.assertEqual(self.judged(near, {"box": [100, 100, 300, 140]}, turned=True), [])
        self.assertEqual([self.judged({"box": [-9, 0, 90, 40], **more}) for more in ({"ink": [5, 5, 80, 35]}, {"inside": False}, {"inside": True})], [["超出畫布，會被切掉"]] * 2 + [[]])
        shrunk = {"fit": None, "size": 0, "box": [5, 5, 5, 5]}
        self.assertEqual(self.judged(shrunk), ["被縮到看不見（transform 的 scale 是 0 或接近 0）"])
        self.assertEqual(self.judged({}, {**shrunk, "text": "規格外", "whole": "規格外"}, listed=1), ["被縮到看不見（transform 的 scale 是 0 或接近 0）"])

    def test_not_a_dot_of_ink_may_lie_outside_the_canvas(self):
        from PIL import Image
        def inside(drawn, colour=(0, 0, 0), also=(), others=(), **change):      # a 100x60 canvas with 50px around it
            picture = Image.new("RGB", (200, 160), (255, 255, 255))
            for box, paint in ((drawn, colour), *also):
                picture.paste(paint, [edge + 50 for edge in box])
            run = {"box": [-9, -9, 60, 40], "size": 40, "loose": True, "colour": "rgb(0, 0, 0)", **change}
            AUDIT._look_outside([run, *others], picture, 50)
            return run.get("inside")
        self.assertIs(inside((0, 0, 60, 40)), True)
        for drawn in ((-1, 5, 60, 40), (5, -1, 60, 40), (5, 5, 101, 40), (5, 5, 60, 61)):
            self.assertIs(inside(drawn, box=[-9, -9, 109, 69]), False, drawn)
        self.assertEqual([inside((6, 6, 60, 40), edge=edge) for edge in (6, 7, 1e9)], [True, False, None])      # an outline that grows over the edge; one of unknown width
        self.assertIs(inside((80, 55, 90, 59), box=[-9, -9, 30, 20], size=10), False)      # no ink where the words should be
        # ink of another text belongs to that text; ink of nobody is an emoji, and only counts for a text that has one, up to half a letter away
        neighbour = {"box": [-40, 0, 9, 40], "size": 40, "loose": False, "colour": "rgb(0, 17, 0)"}
        for paint, signs, distance, whole in (((0, 17, 0), [], 5, True), ((255, 200, 0), [], 5, True), ((255, 200, 0), [["🎁"]], 5, False), ((255, 200, 0), [["🎁"]], 28, False), ((255, 200, 0), [["🎁"]], 31, True),
                                              ((0, 17, 0), [["🎁"]], 5, True), ((0, 34, 0), [["🎁"]], 5, False)):
            with self.subTest(paint=paint, signs=signs, distance=distance):
                self.assertIs(inside((5, 5, 60, 40), also=[((-distance - 1, 5, -distance, 20), paint)], others=[neighbour], signs=signs), whole)
        self.assertIs(inside((5, 5, 60, 40), also=[((103, 5, 106, 20), (0, 0, 0))], ink=[5, 5, 106, 40]), False)      # stretched further than its box
        self.assertEqual([inside(drawn, colour=(0, 17, 0), others=[neighbour]) for drawn in ((5, 5, 60, 40), (-1, 5, 60, 40))], [True, False])      # the lowest of three layers cannot be seen itself
        self.assertEqual([inside((5, 5, 60, 40), **change) for change in ({"box": [-51, 0, 9, 40]}, {"loose": False}, {"box": [-1, 0, 9, 40]})], [None] * 3)      # far out, level, not out: not looked at

    def test_only_a_thin_line_of_the_same_colour_is_taken_for_a_strike(self):
        from PIL import Image
        ink = (31, 31, 31)
        def joined(*lines, bad="一", words="川一川", others=(), **change):
            shown, plain, drawn = (Image.new("RGB", (160, 80), (255, 255, 255)) for _ in range(3))
            for box in ((14, 15, 20, 65), (30, 15, 36, 65), (60, 38, 90, 42), (110, 15, 116, 65), (126, 15, 132, 65)):      # 川 一 川, 40px
                shown.paste(ink, box)
                drawn.paste((0, 0, 0), box)
            for picture in (shown, plain):
                for box in [(5, top, 150, top + high) for top, high in lines] + list(others):
                    picture.paste(ink, box)
            letters = [(letter, 1.0, 1.0) if letter in bad else (letter, 0.0, 9.0) for letter in words]
            run = {"size": 40, "turned": False, "box": [10, 15, 136, 65], "colour": "rgb(0, 0, 0)", "bad": [item for item in letters if item[1]], "whole": words,
                   "cells": [[letter, *place] for letter, place in zip(words, ((10, 0, 40, 80), (56, 0, 94, 80), (106, 0, 136, 80)))], "measured": (letters, 0.0), **change}
            return [item[0] for item in AUDIT._struck(run, [shown, plain, drawn])]
        self.assertEqual([joined((40 - high // 2, high)) for high in (6, 8, 10, 16, 50)], [["一"], ["一"], [], [], []])      # up to a fifth of the size
        self.assertEqual(joined((37, 4), (43, 4)), ["一"])                       # a double line
        self.assertEqual(joined((36, 6), (44, 6)), [])                          # more than a quarter in all
        self.assertEqual(joined((34, 3), (39, 3), (44, 3)), [])                  # a blind
        self.assertEqual(joined((37, 6), others=[(70, 20, 78, 28)]), [])         # something else of that colour in the letter
        self.assertEqual(joined((37, 6), others=[(56, 15, 94, 65)]), [])
        self.assertEqual(joined(others=[(60, 37, 80, 43)]), [])                 # a line that ends inside the letter
        self.assertEqual(joined((50, 6)), [])                                   # a line that does not touch it
        self.assertEqual(joined((37, 6), turned=True), [])
        self.assertEqual(joined((37, 6), bad="一川"), [])                        # not only 一
        self.assertEqual(joined((37, 6), words="一川一"), [])                    # more words gone than left
        self.assertEqual(joined((37, 6), bad="三", words="川三川"), [])           # another letter with a stroke less is another letter
        for whole, found in (("二十一", []), ("第一川", []), ("3一川", []), ("川一２", []), ("川一百", ["一"]), ("川一千二", ["一"])):      # 21 without 一 is another number, 1200 is not
            self.assertEqual(joined((37, 6), whole=whole), found, whole)

    def test_only_large_words_need_a_little_less_from_their_outline(self):
        """2.94 to 1 (#CA8A04 framed in white) is enough from 24px on, or from 19px on when bold; 2.64 to 1 never is."""
        from PIL import Image
        def carries(size, bold=False, fill=(202, 138, 4), frame=(255, 255, 255), ground=(186, 230, 253)):
            shown, words = Image.new("RGB", (120, 120), ground), Image.new("RGB", (120, 120), (255, 255, 255))
            shown.paste(frame, (36, 36, 84, 84))
            for picture, colour in ((shown, fill), (words, (0, 0, 0))):
                picture.paste(colour, (40, 40, 80, 80))
            run = {"outline": json.dumps([fill, frame, 8]), "zoom": 1, "size": size, "bold": bold, "box": [40, 40, 80, 80], "colour": "rgb(0, 0, 0)"}
            return bool(AUDIT._framed({**run, "cells": [["字", 40, 40, 80, 80]], "bad": [("字", 1.0, 2.0)]}, [shown, None, words]))
        self.assertEqual([carries(size) for size in (24, 23.9, 19)], [True, False, False])
        self.assertEqual([carries(size, bold=True) for size in (24, 19, 18.9)], [True, True, False])
        self.assertFalse(carries(90, bold=True, fill=(214, 146, 9)))
        white = {"fill": (202, 138, 4), "ground": (255, 255, 255)}                # 2.9 to 1 between outline and ground: enough, but not when the letter looks like its outline
        self.assertEqual([carries(90, **white, frame=frame) for frame in ((90, 60, 0), (202, 134, 10))], [True, False])

    def test_an_outline_has_to_be_seen_all_around_the_letter(self):
        from PIL import Image
        fill, white, sky = (234, 88, 12), (255, 255, 255), (186, 230, 253)
        def carried(middle=2.0, ground=sky, frame=white, over=(), **change):
            shown, words = Image.new("RGB", (160, 120), ground), Image.new("RGB", (160, 120), white)
            for left in (40, 90):                                               # two letters, 40px wide
                shown.paste(frame, (left - 4, 36, left + 44, 84))
                shown.paste(fill, (left, 40, left + 40, 80))
                words.paste((0, 0, 0), (left, 40, left + 40, 80))
            for box, colour in over:
                shown.paste(colour, box)
            run = {"outline": json.dumps([fill, frame, 8]), "zoom": 1, "size": 40, "box": [40, 40, 130, 80], "colour": "rgb(0, 0, 0)", "turned": False,
                   "cells": [["甲", 40, 40, 80, 80], ["乙", 90, 40, 130, 80]], "bad": [("甲", 1.0, middle), ("乙", 1.0, middle)], **change}
            return "".join(item[0] for item in AUDIT._framed(run, [shown, None, words]))
        self.assertEqual(carried(), "甲乙")
        self.assertEqual((carried(middle=1.2), carried(middle=1.19)), ("甲乙", ""))      # as good as the colour of the ground
        self.assertEqual((carried(over=[((36, 66, 84, 84), sky)]), carried(over=[((36, 36, 84, 84), (240, 170, 140))])), ("乙", "乙"))      # one letter covered in part, one faded
        self.assertEqual(carried(over=[((36, top, 134, top + 5), fill) for top in range(30, 90, 10)]), "")      # stripes in the colour of the letters
        self.assertEqual(carried(ground=(250, 250, 250)), "")                   # nobody sees that frame
        self.assertEqual(carried(turned=True), "甲乙")
        self.assertEqual(carried(outline=None), "")

    def test_one_readable_layer_is_enough_and_none_is_not(self):
        """Outlines drawn as several copies of the same words, one on top of the other; the sealed judgement finds none of them readable."""
        layers, letter = [{"text": "外框", "whole": "外框", "box": [100, 100, 300, 140]}] * 2, [("字", 1.0, 2.0)]
        def stops(framed, *runs):
            with mock.patch.object(AUDIT, "_framed", side_effect=framed):
                return len(self.judged(*runs, share=1.0))
        self.assertEqual([stops(framed, *layers) for framed in ([[], []], [[], letter], [letter, []])], [1, 0, 0])
        for shift, stopped in ((9, 0), (11, 1)):                                 # a shadow is at most a quarter of a letter (40px) away
            for box in ([100, 100 + shift, 300, 140 + shift], [100 + shift, 100, 300 + shift, 140]):
                self.assertEqual(stops([[], letter], layers[0], {**layers[1], "box": box}), stopped, box)

    def test_a_watermark_is_not_mentioned(self):
        """Pale words the spec does not list are a watermark, and so are its copies that lie on dark text; pale words of the spec are not."""
        pale, half, clear = [("字", 1.0, 1.1)] * 4, [("字", 1.0, 1.1)] + [("字", 0.0, 9.0)] * 3, [("字", 0.0, 9.0)] * 4
        def seen(*texts):
            runs = [{"text": text, "whole": text, "box": [-90, 0, 300, 40], "cells": [], "colour": "rgb(0, 0, 0)", "turned": True, "flipped": False, "fit": 1, "size": 40, "section": ""}
                    for text, _ in texts]
            with mock.patch.object(STOPS, "_legibility", side_effect=[(letters, 0.0) for _, letters in texts]):
                errors, warnings = AUDIT._verdict([], runs, {"canvas": {"width": 1000, "height": 1000}, "sections": []}, ["規格的句子"], 24, [])
            return len(errors), len([line for line in warnings if "規格沒列" not in line])
        self.assertEqual(seen(("內部使用", pale), ("內部使用", half)), (0, 0))
        self.assertEqual(seen(("內部使用", half)), (0, 2))                      # off the canvas, and one letter is hard to read
        self.assertEqual(seen(("內部使用", clear)), (0, 1))
        self.assertEqual(seen(("規格的句子", pale)), (2, 0))
        self.assertEqual(seen(*((letter, pale) for letter in "規格的句子")), (0, 2))      # one element per letter: still the sentence of the spec

    def test_a_reminder_can_never_stop_a_picture(self):
        with tempfile.TemporaryDirectory() as folder:
            from PIL import Image
            views = []
            for name in ("full", "plain", "words"):
                views.append(Path(folder) / f"{name}.png")
                Image.new("RGB", (60, 60), (255, 255, 255)).save(views[-1])
            spec, broken = {"canvas": {"width": 60, "height": 60}, "sections": []}, {"text": "壞掉的字", "whole": "壞掉的字", "box": [0, 0, 90, 20], "cells": [], "colour": "rgb(0, 0, 0)",
                                                                                "turned": False, "flipped": True, "fit": 1, "size": 40, "section": ""}
            wanted = ["「壞掉的字」超出畫布，會被切掉", "「壞掉的字」左右或上下顛倒"]
            for answer, words in (({"return_value": {}}, None), ({"return_value": {"亂說的問題": ["「字」"]}}, "「字」亂說的問題"), ({"side_effect": KeyError("x")}, "提醒項目沒量完")):
                with self.subTest(answer), mock.patch.object(HINTS, "hints", **answer):
                    errors, warnings = AUDIT.audit(views, [dict(broken)], spec, ["壞掉的字"], 24)
                    self.assertEqual(errors, wanted)
                    self.assertEqual(any(words in line for line in warnings), True) if words else self.assertEqual(warnings, [])


class HintTests(unittest.TestCase):
    """The reminders on drawn pixels, without Chrome: strokes in a 160x160 picture stand for one letter."""

    RING = [(30, 30, 129, 41), (30, 118, 129, 129), (30, 30, 41, 129), (118, 30, 129, 129)]

    def look(self, strokes, over=(), size=100, blur=0, scale=1, ink=(31, 31, 31)):
        from PIL import Image, ImageDraw, ImageFilter
        words, shown, plain = (Image.new("RGB", (160 * scale, 160 * scale), (255, 255, 255)) for _ in range(3))
        for picture, colour in ((words, (0, 0, 0)), (shown, ink)):
            for box in strokes:
                ImageDraw.Draw(picture).rectangle([edge * scale for edge in box], fill=colour)
        shown = shown.filter(ImageFilter.GaussianBlur(blur)) if blur else shown
        for box, colour in over:
            for picture in (shown, plain):
                ImageDraw.Draw(picture).rectangle([edge * scale for edge in box], fill=colour)
        area = [30 * scale, 30 * scale, 130 * scale, 130 * scale]
        run = {"text": "口", "size": size * scale, "box": area, "colour": "rgb(0, 0, 0)", "turned": False, "bad": [], "cells": [["口", *area]]}
        return HINTS._look(run, (shown, plain, words))

    def test_a_letter_that_lost_a_piece_is_named(self):
        white, red = (255, 255, 255), (220, 38, 38)
        self.assertEqual(self.look(self.RING)[0], "")
        for size in (1, 4):                                                                 # big letters are measured on fewer pixels
            self.assertEqual(self.look(self.RING, over=[((0, 118, 159, 159), white)], scale=size)[0], "口")
            self.assertEqual(self.look(self.RING, over=[((0, 124, 159, 131), red)], scale=size)[0], "口")
        self.assertEqual(self.look(self.RING, over=[((0, 78, 159, 80), red)])[0], "")       # twelve edge pixels of some seven hundred
        self.assertEqual(self.look(self.RING, over=[((0, 118, 159, 159), (31, 31, 31))])[0], "")      # the ground has the colour of the letter
        self.assertEqual(self.look([(60, 78, 71, 80)], over=[((69, 0, 159, 159), white)], size=24)[0], "")      # five pixels are not a piece

    def test_blur_is_measured_at_the_edges_of_the_strokes(self):
        for scale in (1, 6):                                                                # crisp, also when most of the letter is solid
            self.assertLess(self.look([(30, 30, 129, 129)], scale=scale)[1], HINTS.BLURRED / 2)
            self.assertGreater(self.look(self.RING, blur=12 * scale, scale=scale)[1], HINTS.BLURRED)
        self.assertLess(self.look(self.RING, blur=2)[1], HINTS.BLURRED)

    def test_an_emoji_that_cannot_be_seen_is_named(self):
        from PIL import Image
        def look(sign, ground, cover=None, opacity=1.0):
            def draw(back, with_sign):
                picture = Image.new("RGB", (60, 60), back)
                if with_sign:
                    picture.paste(Image.blend(Image.new("RGB", (40, 40), back), Image.new("RGB", (40, 40), sign), opacity), (10, 10))
                if cover and back == ground:
                    picture.paste(cover[1], cover[0])
                return picture
            run = {"signs": [["☁️", 5, 5, 55, 55]]}
            return HINTS._missing_signs(run, (draw(ground, True), draw(ground, False), Image.blend(Image.new("RGB", (60, 60), (255, 255, 255)), draw((255, 255, 255), True), 1)))
        pale, white, blue = (235, 238, 245), (250, 250, 252), (56, 189, 248)
        self.assertEqual(look(pale, blue), [])
        self.assertEqual(look(pale, blue, cover=((0, 0, 60, 60), blue)), ["☁️"])
        self.assertEqual(look(pale, (255, 255, 255)), [])
        self.assertEqual(look(white, blue), ["☁️"])                                          # not seen on white paper either: only a person can tell
        self.assertEqual(look(blue, blue), [])                                              # a blue drop on a blue card
        self.assertEqual(look(blue, (255, 255, 255), opacity=0.03), ["☁️"])
        self.assertEqual(look(blue, (254, 254, 254), cover=((0, 30, 60, 60), (254, 254, 254))), ["☁️"])      # the lower half

    def test_which_overlaps_are_worth_a_look(self):
        def found(first, second, area, apart=100, **more):
            runs = [{"text": text, "size": 40, "pale": False, "bad": [], "cells": [], "box": [0, 0, 0, 0], "colour": "rgb(0, 0, 0)", "turned": False, "from": [n * apart, 0], "over": []}
                    for n, text in enumerate((first, second))]
            runs[0].update(over=[[1, area]], **more)
            from PIL import Image
            return HINTS.hints(runs, [Image.new("RGB", (9, 9))] * 3)
        self.assertEqual(found("早睡", "早起", 0.02 * 1600), {})                              # two strokes that touch
        self.assertEqual(found("早睡", "早起", 0.1 * 1600), {"疊在一起，是刻意的就不用理": ["「早睡」和「早起」"]})
        self.assertEqual(found("早睡", "早起", 0.1 * 1600, told=[1]), {})                      # already stopped for it
        self.assertEqual(found("早睡", "早起", 0.1 * 1600, pale=True), {})
        for pair in (("早睡", "✕"), ("✕", "早睡")):
            self.assertEqual(found(*pair, 0.1 * 1600), {"壓在字上或墊在字下，是刻意的就不用理": ["「✕」"]})
        self.assertEqual(found("□", "✓", 0.1 * 1600), {})
        self.assertEqual(found("早睡", "早睡", 0.1 * 1600, apart=4), {})                       # a shadow
        self.assertEqual(found("早睡", "早睡", 0.1 * 1600, apart=30), {"同一句字有兩份錯開疊在一起": ["「早睡」"]})

    def test_stretched_words_over_the_edge_are_mentioned(self):
        from PIL import Image
        run = {"text": "拉寬", "size": 40, "pale": False, "bad": [], "cells": [], "box": [10, 10, 80, 50], "colour": "rgb(0, 0, 0)", "turned": False, "ink": [10, 10, 140, 50]}
        blank = [Image.new("RGB", (100, 100))] * 3
        self.assertEqual(list(HINTS.hints([run], blank)), ["好像超出畫布，請看邊緣"])
        self.assertEqual(HINTS.hints([{**run, "ink": [10, 10, 90, 50]}], blank), {})
        self.assertEqual(HINTS.hints([{**run, "spun": True}], blank), {})                    # the place of letters turned one by one is not certain
        self.assertEqual(HINTS.hints([{**run, "box": [10, 10, 140, 50]}], blank), {})          # stopped for it already

    def test_a_failed_measurement_is_admitted(self):
        self.assertIn("沒量到", " ".join(HINTS.hints([{"text": "字", "pale": True, "size": 40, "unmeasured": "TypeError"}], [])))

    def test_a_long_shadow_is_one_text(self):
        runs = [{"text": "長影", "size": 40, "from": [n * 5, n * 5]} for n in range(12)] + [{"text": "別的", "size": 40, "from": [0, 0]}]
        group = HINTS._copies(runs)
        self.assertEqual(len(set(group[:12])), 1)
        self.assertNotEqual(group[12], group[0])


class CompareTests(unittest.TestCase):
    def test_a_colour_change_and_a_tiny_mark_are_both_changes(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder) / "a.png", Path(folder) / "b.png"
            for change in (((60, 60, 60), (40, 40, 80, 80)), ((0, 0, 0), (120, 120, 122, 122))):         # same brightness as the red; two pixels wide
                picture = Image.new("RGB", (160, 160), (255, 255, 255))
                picture.paste((200, 0, 0), (40, 40, 80, 80))
                picture.save(first)
                picture.paste(*change)
                picture.save(second)
                self.assertTrue(AUDIT.compare_artifact(second, first, [], "x")[0], change)

    def test_a_slightly_different_colour_and_an_extra_shape_are_mentioned(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder) / "a.png", Path(folder) / "b.jpg"
            picture = Image.new("RGB", (160, 160), (255, 255, 255))
            picture.paste((29, 78, 216), (40, 40, 120, 80))
            picture.save(first)
            picture.save(second, quality=60)
            self.assertEqual(AUDIT.compare_artifact(second, first, [], "x"), ([], []))
            picture.paste((37, 99, 235), (40, 40, 120, 80))
            picture.save(second, quality=60)
            problems, notes = AUDIT.compare_artifact(second, first, [], "x")
            self.assertEqual((problems, len(notes)), ([], 1))
            self.assertRegex(notes[0], "顏色和 SVG 差一點（約從 x 4[08]、y 4[08] 起）")
            picture.paste((0, 0, 0), (20, 120, 60, 150))                        # outside every text
            picture.save(second, quality=60)
            text = {"text": "藍色那條", "size": 40, "box": [40, 40, 120, 80]}
            self.assertRegex(AUDIT.compare_artifact(second, first, [text], "x")[0][0], "圖形或多出來的內容（約在 x (19|20)、y (119|120)）")


class ArtifactFileTests(Base):
    def test_blank_cut_and_wrong_format_files_are_blocked(self):
        from PIL import Image
        noise = Image.effect_noise((1200, 900), 60).convert("RGB")
        noise.save(self.base / "whole.jpg")
        (self.base / "cut.jpg").write_bytes((self.base / "whole.jpg").read_bytes()[:40000])
        noise.convert("P").save(self.base / "a.gif")
        for name, words in (("blank.png", "同一個顏色"), ("cut.jpg", "不完整"), ("a.gif", "不是 PNG")):
            if name == "blank.png":
                self.picture(name)
            code, out = self.cli("--artifact", self.base / name)
            self.assertEqual(code, 1, name)
            self.assertIn(words, out)
        code, out = self.cli("--artifact", self.base / "whole.jpg")
        self.assertEqual(code, 0)
        self.assertIn("沒有核對圖上的字", out)                                   # plate mode without its SVG

    def test_without_chrome_the_missing_check_is_reported(self):
        svg, art = self.base / "f.svg", self.picture("x.png", stripes=(0, 0, 0))
        INFO.render_svg(self.spec, svg)
        with mock.patch.object(AUDIT, "find_chrome", return_value=None):
            code, out = self.cli("--overlay", svg, "--artifact", art)
            self.assertEqual(code, 0)
            self.assertIn("沒有量實際畫面", out)
            code, out = self.cli("--overlay", svg, "--rasterize", self.base / "f.png")
            self.assertEqual(code, 1)
            self.assertIn("CHROME_PATH", out)

    def test_ocr_comparison(self):
        wanted = ["備課三步", "定任務", "選畫面"]
        self.assertEqual(AUDIT.ocr_warnings(["備課 三步", "1. 定任務", "・選畫面"], wanted), [])
        found = "\n".join(AUDIT.ocr_warnings(["備課三布", "定任務", "每日更新 2026"], wanted))
        for words in ("「備課三布」，規格是「備課三步」", "讀不到「選畫面」", "每日更新 2026"):
            self.assertIn(words, found)


@unittest.skipUnless(CHROME, "needs Chrome and a Chinese font")
class PictureTests(Base):
    """What Chrome really draws. One picture carries many cases, each in its own cell with its own words, and every case is
    looked up by those words in the messages, so a case that goes unnoticed fails on its own."""

    def setUp(self):
        super().setUp()
        for module in (AUDIT, STOPS):                                           # name every case, not the first four
            patcher = mock.patch.object(module, "_names", lambda names: "、".join(dict.fromkeys(names)))
            patcher.start()
            self.addCleanup(patcher.stop)

    def own(self, change=lambda text: text, name="own.svg"):
        svg = self.base / name
        svg.unlink(missing_ok=True)
        INFO.render_svg(self.spec, svg)
        svg.write_text(change(svg.read_text(encoding="utf-8")), encoding="utf-8")
        return svg

    def raster(self, *arguments):
        png = self.base / f"p{len(list(self.base.iterdir()))}.png"
        code, out = self.cli(*arguments, "--rasterize", png)
        self.assertEqual(png.exists(), code == 0)                               # a rejected picture is not delivered
        return code, out, png

    def board(self, cells, before="", after=""):
        """Spec and own SVG with one 360x130 cell per case; a cell is words, or (words, svg made from x, y and the words)."""
        columns, wide, high = 3, 360, 130
        rows = -(-len(cells) // columns)
        size = {"width": 1200, "height": 100 + rows * high}
        sections, body = [], ""
        for number, (words, draw) in enumerate(cells):
            x, y = 60 + number % columns * wide, 60 + number // columns * high
            sections.append({"id": f"c{number}", "relation": "focus", "layout": "text", "text": words, "zone": zone(x, y, wide - 20, high - 10)})
            body += draw.format(x=x, y=y + 60, words=words, top=y + 25, id=f"c{number}")
        self.spec.update(canvas=size, sections=sections, datasets=[], sources=[], alt_text="一張圖放很多個檢查用的小格子，每格一個例子")
        self.spec.pop("source_note", None)
        svg = self.base / "board.svg"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size["width"]} {size["height"]}" font-family="\'{FONT}\'" fill="#1F1F1F">'
                       f'<rect width="100%" height="100%" fill="#FFFFFF" />{before}{body}{after}</svg>', encoding="utf-8")
        return svg

    TEXT = '<text x="{x}" y="{y}" font-size="40" font-weight="700"{more}>{{words}}</text>'

    @classmethod
    def text(cls, more="", x="{x}", y="{y}"):
        return cls.TEXT.format(more=" " + more if more else "", x=x, y=y)

    def check_board(self, cases, extra=()):
        """Draw every case on one picture; returns (exit code, output, svg)."""
        noise = io.BytesIO()
        from PIL import Image
        Image.effect_noise((300, 60), 90).convert("RGB").save(noise, "PNG")
        photo = "data:image/png;base64," + base64.b64encode(noise.getvalue()).decode()
        svg = self.board([*extra, *((words, draw.replace("{photo}", photo)) for group in cases.values() for words, draw in group)])
        return (*self.raster("--overlay", svg)[:2], svg)

    def every_case_is_named(self, cases, shown, found):
        for problem, group in cases.items():
            for words, _ in group:
                with self.subTest(f"{problem}：{words}"):
                    self.assertTrue(any(problem in what and shown.get(words, words) in names for names, what in found), found)

    def test_every_kind_of_wrong_text_is_blocked(self):
        text, group = self.text, lambda extra: f"<g {extra}>" + self.text() + "</g>"
        cases = {      # problem -> cases that must be stopped with it; the same cases were stopped before the reminders were added
            "看不到": [("藏起來了", group('display="none"')), ("全部透明", group('opacity="0"')), ("幾乎同色", text('fill="#FDFDFD"')),
                    ("裁到剩一", '<defs><clipPath id="{id}a"><rect x="{x}" y="0" width="1" height="9000" /></clipPath></defs>' + group('clip-path="url(#{id}a)"')),
                    ("右半裁掉", '<defs><clipPath id="{id}b"><rect x="{x}" y="0" width="80" height="9000" /></clipPath></defs>' + group('clip-path="url(#{id}b)"')),
                    ("形狀裁掉", text('clip-path="inset(0 50% 0 0)"')),
                    ("內層裁掉", '<svg x="{x}" y="{top}" width="80" height="60"><text x="0" y="35" font-size="40" font-weight="700">{words}</text></svg>'),
                    ("拆字藏著", '<text x="{x}" y="{y}" font-size="40"><tspan>拆</tspan><tspan>字</tspan><tspan visibility="hidden">藏</tspan><tspan>著</tspan></text>'),
                    ("立著蓋住", '<text transform="translate({x} {y}) rotate(-90)" x="-55" y="40" font-size="28">{words}</text>'
                     '<rect x="{x}" y="{y}" width="44" height="28" transform="translate(6 -29)" fill="#FFFFFF" />')],
            "對比不到 3:1": [("透明顏色", text('fill="rgba(31,31,31,0.15)"')), ("八碼顏色", text('fill="#1F1F1F26"')), ("新式顏色", text('fill="oklch(0.88 0 0)"')),
                     ("蓋一層紗", text() + '<rect x="{x}" y="{top}" width="300" height="60" fill="#FFFFFF" fill-opacity="0.8" />'),
                     ("遮罩變淡", '<defs><mask id="{id}m"><rect width="9000" height="9000" fill="#333333" /></mask></defs>' + group('mask="url(#{id}m)"')),
                     ("糊到散開", group('filter="blur(16px)"')),
                     ("深塊 92 分", '<rect x="{x}" y="{top}" width="150" height="50" fill="#333333" />' + text())],
            "超出畫布": [("跑出右邊", group('transform="translate(1150 0)"')), ("斜著跑出", '<text transform="translate({x} {y}) rotate(-20)" x="1150" y="400" font-size="40">{words}</text>')],
            "縮放後不到": [("縮得太小", '<g transform="translate({x} {y}) scale(0.4)"><text font-size="40">{words}</text></g>')],
            "scale 是 0": [("縮到不見", '<g transform="translate({x} {y}) scale(0)"><text font-size="40">{words}</text></g>')],
            "顛倒": [("左右相反", '<g transform="translate({x} {y}) translate(200 0) scale(-1 1)"><text font-size="40">{words}</text></g>'),
                   ("上下相反", '<g transform="translate({x} {y}) translate(200 -30) rotate(180)"><text font-size="40">{words}</text></g>')],
            "壓扁": [("寬度壓扁", text('textLength="50" lengthAdjust="spacingAndGlyphs"')), ("字距太緊", text('letter-spacing="-24"'))],
            "疊在一起": [("行距太擠", '<text font-size="40"><tspan x="{x}" y="{y}">行距</tspan><tspan x="{x}" dy="14">太擠</tspan></text>')],
            "沒有字型可用": [("缺\u0379字", text())],
        }
        with mock.patch.object(INFO, "check_glyphs", return_value=[]):
            code, out, _ = self.check_board(cases, extra=[("完全正常", text())])
        self.assertEqual(code, 1)
        blocked = self.reported(out, "FAIL")
        self.every_case_is_named(cases, {"拆字藏著": "藏", "行距太擠": "行距"}, blocked)               # a tspan is reported by its own words
        self.assertNotIn("完全正常", out)
        for words, letter in (("深塊 92 分", "深塊92"), ("右半裁掉", "裁掉"), ("立著蓋住", "蓋"), ("缺\u0379字", "\u0379")):      # the letters it names
            self.assertIn((words, letter), [pair for names, _ in blocked for pair in self.pairs(names)], out)
        kept = Path(re.search(r"截圖在 (.+?\.png)", out)[1])
        self.assertTrue(kept.is_file() and kept.parent.name == "infographic_failed", kept)

    def sealed_board(self):
        """(SVG, views, runs) of one picture on which the judgement of 2026-12-28 has something to say about nearly every cell."""
        text = self.text
        blue, frame = '<rect x="{x}" y="{top}" width="300" height="60" fill="#BAE6FD" />', 'stroke="#FFFFFF" stroke-width="8" paint-order="stroke" stroke-linejoin="round" '
        def line(high):
            return f'<rect x="{{x}}" y="{{y}}" width="180" height="{high}" transform="translate(0 {-14 - high // 2})" />'
        def upright(x, more=""):
            return f'<text transform="translate({x} {{y}})" y="-20" font-size="30" writing-mode="vertical-rl" {more}>{{words}}</text>'
        def leaning(x):
            return f'<text transform="translate({x} {{y}}) rotate(-25)" font-size="40" font-weight="700">{{words}}</text>'
        cells = [("正常句子", text()), ("淡到不行", text('fill="#BBBBBB"')), ("橘字白邊", blue + text(frame + 'fill="#EA580C"')), ("土黃白邊", blue + text(frame + 'fill="#CA8A04"')), ("劃掉一次", text() + line(6)), ("粗線一次", text() + line(22)),
                 ("霧蓋兩字", blue + text(frame + 'fill="#EA580C"') + '<rect x="{x}" y="{top}" width="80" height="60" fill="#FFFFFF" fill-opacity="0.75" />'), ("斜斜的字", '<text transform="translate({x} {y}) rotate(-8)" font-size="40">{words}</text>'),
                 ("右緣直排", upright(1183)), ("右緣轉字", upright(1183, 'rotate="8 -8"')), ("切到直排", upright(1196)), ("左緣斜貼", leaning(17)), ("左緣切角", leaning(4)),
                 ("淡影墊底", text('fill="#C9C9C9"', x="{x}") + text()), ("縮得太小", '<g transform="translate({x} {y}) scale(0.4)"><text font-size="40">{words}</text></g>'), ("縮到不見", '<g transform="translate({x} {y}) scale(0)"><text font-size="40">{words}</text></g>'),
                 ("左右相反", '<g transform="translate({x} {y}) translate(200 0) scale(-1 1)"><text font-size="40">{words}</text></g>'), ("寬度壓扁", text('textLength="50" lengthAdjust="spacingAndGlyphs"')),
                 ("行距太擠", '<text font-size="40"><tspan x="{x}" y="{y}">行距</tspan><tspan x="{x}" dy="14">太擠</tspan></text>'), ("缺\u0379字", text()), ("幾乎同色", text('fill="#FDFDFD"')), ("有點偏淡", text('fill="#7E7E7E"')),
                 ("超出區塊", '<g id="{id}"><text x="{x}" y="{y}" font-size="40" transform="translate(-20 0)">{words}</text></g>'), ("跑出右邊", '<g transform="translate(1150 0)">' + text() + "</g>")]
        extra = '<text x="700" y="80" font-size="60" fill="#EEEEEE">浮水印</text><text x="1150" y="40" font-size="30">多出來的</text>'
        svg = self.board(cells, before=extra)
        with mock.patch.object(INFO, "check_glyphs", return_value=[]):
            *views, runs = AUDIT.render_views(svg, self.base, self.spec["canvas"]["width"], self.spec["canvas"]["height"])
        return svg, views, runs

    # what the version of 2026-12-28 said about sealed_board(), word for word
    SAID = ([
        "「右緣直排」、「右緣轉字」、「切到直排」、「左緣切角」、「跑出右邊」超出畫布，會被切掉",
        "「縮得太小」縮放後不到 24px，縮圖看不清",
        "「縮到不見」被縮到看不見（transform 的 scale 是 0 或接近 0）",
        "「左右相反」左右或上下顛倒",
        "「寬度壓扁」被壓扁或字和字疊在一起",
        "「缺\u0379字」的「\u0379」沒有字型可用，畫成方框或空白；換字或換 font_family",
        "「淡到不行」、「土黃白邊」、「劃掉一次」的「一」、「粗線一次」、「霧蓋兩字」對比不到 3:1，讀不出來；換文字色、換底圖或加底框",
        "「幾乎同色」看不到（藏起來、透明、被蓋住、被裁掉或和底色幾乎同色）",
        "「行距」和「太擠」疊在一起",
    ], [
        "「多出來的」超出畫布，會被切掉",
        "「有點偏淡」有一部分對比不到 4.5:1，請看原尺寸與縮圖",
        "「超出區塊」左右超出自己的區塊 c22",
        "「橘字白邊」的「橘字白邊」和底的對比不到 3:1，靠描邊才讀得出來，請看原尺寸與縮圖",
        "SVG 有規格沒列的文字，請確認不是多出來的字或數字：浮水印、多出來的",
    ])

    def test_the_sealed_judgement_says_what_the_version_it_came_from_said(self):
        from PIL import Image
        _, views, runs = self.sealed_board()
        pictures = [Image.open(view).convert("RGB") for view in views]
        errors, warnings, stops = STOPS.judge(pictures, runs, self.spec, INFO.required_texts(self.spec), 24, ())
        self.assertEqual((errors, warnings), self.SAID)
        self.assertEqual(sorted({problem for _, problem, _ in stops}), sorted({re.sub("^(「[^」]*」(的「[^」]*」)?、?)+", "", line) for line in errors}))
        # the second look clears three and adds none
        def names(lines):
            return {pair for line in lines for pair in re.findall("「([^」]*)」(?:的「([^」]*)」)?", line)}
        final, notes = AUDIT.audit(views, runs, self.spec, INFO.required_texts(self.spec), 24)
        cleared = {("右緣直排", ""), ("土黃白邊", ""), ("劃掉一次", "一")}
        self.assertEqual(names(final), names(errors) - cleared - {("霧蓋兩字", "")} | {("霧蓋兩字", "霧蓋")})      # and it says which two letters are under the veil
        self.assertLessEqual({"右緣直排", "土黃白邊", "劃掉一次"}, {name for name, _ in names(notes)})

    def test_low_contrast_is_only_mentioned_when_an_outline_carries_the_words(self):
        """Exception 1 of 3 to what was stopped before, with every one of its conditions."""
        text, round_ = self.text, 'paint-order="stroke" stroke-linejoin="round"'
        blue, frame = '<rect x="{x}" y="{top}" width="300" height="70" fill="#BAE6FD" />', f'stroke="#FFFFFF" stroke-width="8" {round_}'
        amber = text(f'fill="#FFFFFF" stroke="#F59E0B" stroke-width="7" {round_}')
        def letters(words, colours):
            return blue + f'<text x="{{x}}" y="{{y}}" font-size="40" font-weight="900" {frame}>' + "".join(f'<tspan fill="{colour}">{letter}</tspan>' for letter, colour in zip(words, colours)) + "</text>"
        carried = [("彩色白框", letters("彩色白框", ("#DC2626", "#EA580C", "#15803D", "#EA580C"))),                # stroke against letter: 3.6; the letters inherit it
                   ("雙層外框", text(f'fill="#1F1F1F" stroke="#1D4ED8" stroke-width="16" {round_}') + amber),      # stroke against what lies around it: 3.1
                   ("土黃大字", blue + text(f'fill="#CA8A04" {frame}')),                                                  # 2.94: enough for large words
                   ("顏色寫法", blue + text(f'fill="rgb(234,88,12)" stroke="white" stroke-width="8px" {round_}'))]
        code, out, _ = self.check_board({"靠描邊": carried})
        self.assertEqual(code, 0, out)
        found = [names for names, what in self.reported(out, "WARN") if "靠描邊" in what]
        self.assertEqual({name for names in found for name in names} - {"彩色白框"}, {"色", "框", "雙層外框", "土黃大字", "顏色寫法"}, out)      # 彩, 白 are above 3:1 anyway
        pale = f'fill="#BBBBBB" {round_} '
        stopped = {"對比不到 3:1": [
            ("沒有描邊", text(pale)), ("短碼同色", text(f'fill="#aaa" stroke="#AAAAAA" stroke-width="4" {round_}')), ("名稱同色", text(f'fill="#C0C0C0" stroke="silver" stroke-width="4" {round_}')),
            ("差一點點", text(f'fill="#AAAAAA" stroke="#ABABAB" stroke-width="4" {round_}')), ("透明八碼", text(pale + 'stroke="#00000000" stroke-width="6"')),
            ("半透明的", text(pale + 'stroke="#000000" stroke-opacity="0.2" stroke-width="6"')), ("寬度是零", text(pale + 'stroke="#000000" stroke-width="0"')),
            ("看不懂的", text(pale + 'stroke="oklch(0.79 0 0)" stroke-width="6"')),
            ("外層才有", '<text x="{x}" y="{y}" font-size="40" stroke="#C0392B" stroke-width="4"><tspan fill="#BBBBBB" stroke="none">{words}</tspan></text>'),
            ("白底白邊", text(pale + 'stroke="#FFFFFF" stroke-width="6"')), ("兩邊都淡", text(f'fill="#CFCFCF" stroke="#E8D8B0" stroke-width="6" {round_}')),
            ("差在門檻", blue + text(f'fill="#D69209" {frame}')),                                                      # 2.64 to 1
            ("大字沒邊", blue + text('fill="#CA8A04"')),                                                               # 2.2 to 1 with the ground
            ("整組變淡", '<g opacity="0.25">' + text(f'fill="#FFFFFF" stroke="#000000" stroke-width="6" {round_}') + "</g>"),
            ("蓋了白霧", text(f'fill="#FFFFFF" stroke="#1D4ED8" stroke-width="6" {round_}') + '<rect x="{x}" y="{top}" width="300" height="70" fill="#FFFFFF" fill-opacity="0.8" />')],
            # white words on the 💬 emoji: the bubble is white on Apple systems, so nobody can read them
            "看不到": [("好棒", '<text x="{x}" y="{y}" dy="40" font-size="110">💬</text><text x="{x}" y="{y}" dx="25" dy="5" font-size="30" fill="#FFFFFF">{words}</text>'),
                    ("和底同色", text(f'fill="#FEFEFE" stroke="#FFFFFF" stroke-width="3" {round_}'))]}
        (self.base / "board.svg").unlink()
        code, out, _ = self.check_board(stopped)
        self.assertEqual(code, 1)
        self.every_case_is_named(stopped, {}, self.reported(out, "FAIL"))

    def test_attacks_on_the_exception_for_a_line_through_the_words(self):
        """Exception 3 of 3. Every stopped case looks like a line in the colour of the words and hides something."""
        from PIL import Image
        text = self.text
        noise = Image.effect_noise((60, 40), 26).point(lambda value: max(0, min(255, value - 97)))      # as dark as the words, with grain
        data = io.BytesIO()
        noise.convert("RGB").save(data, "PNG")
        grain = '<image x="{x}" y="{y}" width="%d" height="60" preserveAspectRatio="none" transform="translate(%d -48)" href="data:image/png;base64,' + base64.b64encode(data.getvalue()).decode() + '" />'
        def line(y, high, wide=200, x=0, colour="#1F1F1F"):
            return f'<rect x="{{x}}" y="{{y}}" width="{wide}" height="{high}" fill="{colour}" transform="translate({x} {y})" />'
        joined = [("抄一遍", text() + line(-17, 6)), ("原價一千二", text() + line(-17, 6)), ("買一雙吧", text() + line(-17, 3) + line(-13, 3)), ("一次買一年", text('fill="#1B2A49"') + line(-18, 8, 230, colour="#1B2A49"))]
        code, out, _ = self.check_board({"同色的線": joined})
        self.assertEqual(code, 0, out)
        self.every_case_is_named({"同色的線": [case for case in joined if case[0] != "買一雙吧"]}, {}, self.reported(out, "WARN"))      # 一 may show between the two lines
        strike = line(-17, 6)
        split = '<text x="{x}" y="{y}" font-size="40" font-weight="700"><tspan>共二十</tspan><tspan>一元喔</tspan></text>'
        stopped = [("整段蓋住", text() + line(-40, 50)), ("蓋掉兩字", text() + line(-40, 50, 80, 40)), ("蓋掉一字", text() + line(-40, 50, 40, 80)), ("底就同色", line(-45, 60, 300) + text()),
                   ("一", text() + line(-19, 9)), ("一一二人", text() + strike), ("粗線一條", text() + line(-22, 14)), ("一片窗簾", text() + "".join(line(-38 + 9 * n, 6) for n in range(5))),
                   ("我一塊擋", text() + line(-40, 50, 44, 38)), ("線一加塊", text() + strike + line(-40, 50, 44, 38)), ("卡一上線", text() + line(-40, 50, 44, 38, "#93C5FD") + strike),
                   ("夜一粗粒", grain % (90, 30) + text()), ("全一粗粒", grain % (180, -4) + text()), ("短一線塊", text() + line(-17, 6, 24, 38) + line(-40, 50, 44, 78)), ("花二十一", text() + strike),
                   ("第一名獎", text() + strike), ("剩一3個", text() + strike), ("共二十一元喔", split + strike), ("溫度－度", text() + strike)]
        (self.base / "board.svg").unlink()
        code, out, _ = self.check_board({"": stopped})
        self.assertEqual(code, 1)
        named = {name for names, _ in self.reported(out, "FAIL") for name in names}
        for words, _ in stopped:
            with self.subTest(words):
                self.assertIn({"共二十一元喔": "一元喔"}.get(words, words), named, out)

    def test_attacks_on_the_exception_for_outlines(self):
        """Exception 1 of 3, attacked: framed words that are covered, faded, or framed in vain."""
        from PIL import Image
        text = self.text
        frame = 'stroke="#FFFFFF" stroke-width="7" paint-order="stroke" stroke-linejoin="round" '
        def ground(colour="#BAE6FD"):
            return f'<rect x="{{x}}" y="{{top}}" width="320" height="80" fill="{colour}" transform="translate(-6 -16)" />'
        def over(x, y, wide, high, colour="#BAE6FD", more=""):
            return f'<rect x="{{x}}" y="{{y}}" width="{wide}" height="{high}" fill="{colour}" transform="translate({x} {y})" {more}/>'
        orange, yellow = text(frame + 'fill="#EA580C"'), text(frame + 'fill="#CA8A04"')
        photo = io.BytesIO()
        Image.effect_noise((30, 30), 60).convert("RGB").save(photo, "PNG")
        photo = '<image x="{x}" y="{y}" width="30" height="56" preserveAspectRatio="none" transform="translate(42 -44)" href="data:image/png;base64,' + base64.b64encode(photo.getvalue()).decode() + '" />'
        stopped = [("白底白邊", yellow), ("灰底白邊", ground("#F4F4F4") + yellow), ("霧蓋兩字", ground() + orange + over(-4, -42, 84, 56, "#FFFFFF", 'fill-opacity="0.75" ')), ("下半蓋掉", ground() + orange + over(-6, -17, 180, 26)),
                   ("照片半字", ground() + orange + photo), ("整組變淡", ground() + f'<g opacity="0.55">{orange}</g>'), ("糊掉的字", ground() + f'<g filter="blur(4px)">{orange}</g>'),
                   ("虛線邊框", text('fill="#F2B705" stroke="#8A6D00" stroke-width="3" stroke-dasharray="2 9" paint-order="stroke"')), ("邊細如絲", ground() + yellow.replace('stroke-width="7"', 'stroke-width="0.8"')),
                   ("兩邊都淡", ground() + orange.replace("#EA580C", "#FBBF24")), ("邊蓋住字", ground() + orange.replace('stroke-width="7" paint-order="stroke"', 'stroke-width="13"')),
                   ("只框一字", ground() + f'<text x="{{x}}" y="{{y}}" font-size="40" font-weight="900" fill="#8CC7E0"><tspan {frame}fill="#EA580C">只</tspan><tspan>框一字</tspan></text>'),
                   ("橫條遮住", ground() + orange + "".join(over(-6, -40 + 6 * n, 180, 3.4) for n in range(9))), ("字色橫條", ground() + orange + "".join(over(-6, -40 + 6 * n, 180, 3, "#EA580C") for n in range(9))),
                   ("邊和字近", ground() + text('fill="#EF8A4F" stroke="#F3A878" stroke-width="7" paint-order="stroke"'))]
        code, out, _ = self.check_board({"": stopped})
        self.assertEqual(code, 1)
        named = {name for names, _ in self.reported(out, "FAIL") for name in names}
        for words, _ in stopped:
            with self.subTest(words):
                self.assertIn({"只框一字": "框一字"}.get(words, words), named, out)
        # the sealed judgement lets these through, so the second look may only mention them
        mentioned = [("旁邊那份", ground() + orange + text('fill="#A9D8EC"').replace(" font-size", ' dx="26" dy="22" font-size')), ("斜著蓋半", ground() + '<g transform="rotate(-12 {x} {y})">' + orange + over(44, -20, 34, 24) + "</g>")]
        (self.base / "board.svg").unlink()
        code, out, _ = self.check_board({"描邊太淡": mentioned})
        self.assertEqual(code, 0, out)
        self.every_case_is_named({"描邊太淡": mentioned}, {}, self.reported(out, "WARN"))

    def test_every_text_answers_for_its_own_outline(self):
        cases = [('stroke="#C0392B" stroke-width="3"', [[51, 51, 51], [192, 57, 43], 3.0]), ('stroke="red"', [[51, 51, 51], [255, 0, 0], 1.0]), ('stroke="#C0392BFF" stroke-width="2px"', [[51, 51, 51], [192, 57, 43], 2.0]),
                 ('', None), ('stroke="none"', None), ('stroke="#C0392B00"', None), ('stroke="#C0392B80"', None), ('stroke="transparent"', None), ('stroke="#333"', None), ('stroke="rgb(51, 51, 51)"', None),
                 ('stroke="oklch(0.5 0.1 20)"', None), ('stroke="currentColor"', None), ('stroke="red" stroke-width="0"', None), ('stroke="red" stroke-width="0.0px"', None), ('stroke="red" stroke-width="5%"', None),
                 ('stroke="red" stroke-opacity="0.5"', None), ('stroke="red" fill-opacity="0.5"', None), ('stroke="red" fill="url(#g)"', None)]
        body = "".join(f'<text x="20" y="{40 + n * 30}" font-size="24" {style}>第{n}行</text>' for n, (style, _) in enumerate(cases))
        body += ('<g stroke="#00F" stroke-width="4"><text x="300" y="40" font-size="24">外層<tspan stroke="none">沒有</tspan><tspan stroke-width="0">零寬</tspan>'
                 '<tspan fill="#0000FF">同色</tspan><tspan>有的</tspan></text></g>')
        svg = self.base / "own.svg"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" font-family="\'{FONT}\'" fill="#333333">{body}</svg>', encoding="utf-8")
        found = {run["text"]: run["outline"] and json.loads(run["outline"]) for run in AUDIT.render_views(svg, self.base, 600, 600)[3]}
        blue = [[51, 51, 51], [0, 0, 255], 4.0]
        self.assertEqual(found, {**{f"第{n}行": expected for n, (_, expected) in enumerate(cases)}, "外層": blue, "沒有": None, "零寬": None, "同色": None, "有的": blue})

    def test_attacks_on_the_exception_for_slanted_and_vertical_words(self):
        """Exception 2 of 3: all of them on one tall canvas, one below the other, at its left or right edge. The outer box is over the edge
        every time; what counts is whether anything of the words is."""
        def slanted(x, more="", angle=-25, drop=100):
            return f'<text transform="translate({x} {drop}) rotate({angle})" font-size="60" font-weight="700" {more}>{{}}</text>'
        def vertical(x, more=""):
            return f'<text x="{x}" y="0" font-size="60" writing-mode="vertical-rl" {more}>{{}}</text>'
        frame = 'stroke="#F9A825" stroke-width="{}" paint-order="stroke" '
        left = [("斜貼完整", slanted(25), True), ("斜貼切角", slanted(8), False), ("底線完整", slanted(24, 'text-decoration="underline" '), True), ("底線出去", slanted(2, 'text-decoration="underline" ', 25, 10), False),
                ("中線完整", slanted(24, 'text-decoration="line-through" '), True), ("上線出去", slanted(24, 'text-decoration="overline" '), False), ("零度逐字", slanted(24, 'rotate="0" '), True), ("真的逐字", slanted(24, 'rotate="0 0 9" '), False),
                ("細邊完整", slanted(24, frame.format(4)), True), ("粗邊出去", slanted(24, frame.format(24)), False), ("🎁禮物", slanted(18), True), ("🎁出去", slanted(-6), False), ("墊高出去", slanted(14, 'dominant-baseline="text-after-edge" '), False),
                ("拉斜完整", '<text transform="translate(0 60) skewX(20)" x="21" font-size="60">{}</text>', True), ("拉斜出去", '<text transform="translate(0 60) skewX(20)" x="8" font-size="60">{}</text>', False),
                ("隔太遠了", slanted(-150), False)]
        right = [("直排完整", vertical(568), True), ("直排切邊", vertical(576), False), ("「直排」", vertical(568), True), ("「出去」", vertical(580), False), ("（直）排", vertical(568), True), ("🎁直排", vertical(566), True), ("🎁切邊", vertical(576), False),
                 ("直排，點", vertical(568), True), ("直排底線", vertical(560, 'text-decoration="underline" '), True), ("底線切邊", vertical(572, 'text-decoration="underline" '), False), ("SALE", vertical(570, 'font-weight="700" '), True), ("SOLD", vertical(584, 'font-weight="700" '), False),
                 ("直排細邊", vertical(562, frame.format(4)), True), ("直排粗邊", vertical(562, frame.format(24)), False), ("直排逐字", vertical(568, 'rotate="0 0 9" '), False), ("直排加斜", '<text transform="translate(556 0) rotate(-7)" font-size="60" writing-mode="vertical-rl">{}</text>', False),
                 ("橫排照舊", '<text x="320" y="60" font-size="50" letter-spacing="24">{}</text>', False)]      # nothing is out but the space after the words
        body = "".join(f'<g transform="translate(0 {90 + 270 * n})">{draw.format(words)}</g>' for group in (left, right) for n, (words, draw, _) in enumerate(group))
        high = 110 + 270 * max(len(left), len(right))
        svg = self.base / "edges.svg"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 {high}" font-family="\'{FONT}\'" fill="#1F1F1F"><rect width="600" height="{high}" fill="#FFFFFF" />{body}</svg>', encoding="utf-8")
        *views, runs = AUDIT.render_views(svg, self.base, 600, high)
        boxes = {run["text"]: run["box"] for run in runs}
        errors, warnings = AUDIT.audit(views, runs, {"canvas": {"width": 600, "height": high}, "sections": []}, [words for words, _, _ in left + right], 24)
        def names(lines):
            return {name for line in lines for name in re.findall("「(「?[^「」]*」?[^「」]*)」", line)}
        named, only = names(line for line in errors if "超出畫布" in line), names(line for line in warnings if "描邊超出畫布" in line)
        self.assertEqual(only, {"粗邊出去"})                                     # its letters are inside, its outline is not: the sealed judgement lets that through
        for words, _, whole in left + right:
            with self.subTest(words):
                self.assertTrue(boxes[words][0] < -1 or boxes[words][2] > 601, boxes[words])      # stopped before
                self.assertEqual(words not in named | only, whole, (boxes[words], errors))

    def test_a_picture_turned_or_scaled_as_a_whole_is_measured_where_it_is(self):
        """Chrome turns the outermost svg around its middle and a nested one around its corner: the words have to be looked for where they are drawn."""
        slanted = '<text transform="translate({x} {y}) rotate(-8)" font-size="40" font-weight="700">{words}</text>'
        for change in ("rotate(-3)", "scale(0.95)", "translate(12 8)", "matrix(0.98 0.05 -0.05 0.98 0 0)"):
            with self.subTest(change):
                svg = self.board([("斜貼大字", slanted), ("第二句話", self.text()), ("第三句話", self.text()), ("第四句話", self.text())])
                svg.write_text(svg.read_text(encoding="utf-8").replace("<svg ", f'<svg transform="{change}" ', 1), encoding="utf-8")
                code, out, _ = self.raster("--overlay", svg)
                self.assertEqual(code, 0, out)
                self.assertNotIn("對比不到", out)
        pale = self.board([("斜貼大字", slanted), ("太淡的字", self.text('fill="#DDDDDD"'))])      # and what cannot be read is still stopped
        pale.write_text(pale.read_text(encoding="utf-8").replace("<svg ", '<svg transform="rotate(-3)" ', 1), encoding="utf-8")
        code, out, _ = self.raster("--overlay", pale)
        self.assertEqual((code, "太淡的字" in out), (1, True), out)

    def test_a_wrong_browser_path_does_not_switch_the_check_off(self):
        svg = self.own()
        _, _, png = self.raster("--overlay", svg)
        self.spec["datasets"][0]["values"][1]["value"] = 69
        self.spec["alt_text"] = self.spec["alt_text"].replace("64", "69")
        svg.unlink()
        with mock.patch.dict(os.environ, {"CHROME_PATH": "/nowhere/chrome"}):
            code, out = self.cli("--render-svg", svg, "--artifact", png)
        self.assertEqual(code, 1, out)
        self.assertIn("乙班: 69 %", out)
        self.assertIn("/nowhere/chrome 不存在，改用", out)

    def test_guesses_are_mentioned_and_never_stop_the_picture(self):
        text = self.text
        cover = '<rect x="{x}" y="%s" width="%s" height="%s" fill="#FFFFFF" />'
        cases = {
            "被蓋到或切掉": [("下緣少了", text() + (cover % ("{y}", 300, 40)).replace(" />", ' transform="translate(0 -5)" />')), ("頭頂切掉", text() + cover % ("{top}", 300, 9)),
                       ("左邊少了", text() + cover % ("{top}", 12, 60)), ("照片壓到", text() + '<image x="{x}" y="{y}" width="300" height="60" transform="translate(0 -6)" href="{photo}" />'),
                       ("打了大叉", text() + '<path d="M0 -36L170 6M170 -36L0 6" stroke="#DC2626" stroke-width="4" transform="translate({x} {y})" />'),
                       ("圈起來的", text() + '<ellipse cx="80" cy="-14" rx="86" ry="22" fill="none" stroke="#DC2626" stroke-width="4" transform="translate({x} {y})" />')],
            "模糊": [("有點糊掉", text('filter="blur(3.6px)"'))],
            "倒過來了": [("快要倒立", '<text transform="translate({x} {y}) translate(200 -30) rotate(170)" font-size="40">{words}</text>')],
            "這幾個表情符號": [("🎯 符號被蓋", text() + cover % ("{top}", 46, 60)), ("👨\u200d👩\u200d👧 全家被蓋", text() + cover % ("{top}", 46, 60)),
                         ("🎁 符號缺角", text() + (cover % ("{y}", 46, 30)).replace(" />", ' transform="translate(0 -12)" />')),
                         ("☁️ 淺色被蓋", ('<rect x="{x}" y="{top}" width="300" height="60" fill="#7DD3FC" />' + text() + cover % ("{top}", 46, 60)).replace('60" fill="#FFFFFF"', '60" fill="#7DD3FC"')),
                         ("🎈 符號透明", '<text x="{x}" y="{y}" font-size="40"><tspan fill-opacity="0" opacity="0">🎈</tspan> 符號透明</text>')],
            "壓在字上": [("不要熬夜", text() + '<text x="{x}" y="{y}" dx="40" dy="16" font-size="90" fill="#DC2626">✕</text>')],
            "疊在一起，是刻意的": [("被人疊上", text() + '<text x="{x}" y="{y}" dy="12" font-size="40">規格外的</text>'),
                         ("前後有空白", '<text transform="translate({x} {y}) rotate(-6)" font-size="40">\n   {words}\n  </text><text transform="translate({x} {y}) rotate(-6)" x="6" y="6" font-size="40">斜疊</text>'),
                         ("斜著被疊", text() + '<text transform="translate({x} {y}) rotate(-30)" x="10" y="30" font-size="40">歪的附註</text>'),
                         ("直的被疊", text() + '<text transform="translate({x} {y})" x="60" y="-60" font-size="40" writing-mode="vertical-rl">直排字</text>')],
            "同一句字": [("錯開兩份", text() + text().replace(" font-size", ' dx="20" dy="16" font-size'))],
            "對比不到 4.5:1": [("有點偏淡", text('fill="#8A8A8A"'))],
            "看不到（": [("逐字透明", "".join(f'<text x="{{x}}" y="{{y}}" dx="{n * 44}" font-size="40" opacity="0">{letter}</text>' for n, letter in enumerate("逐字透明")))],
        }
        code, out, _ = self.check_board(cases)
        self.assertEqual(code, 0, out)
        found = self.reported(out, "WARN")
        self.every_case_is_named(cases, {"🎯 符號被蓋": "🎯", "👨\u200d👩\u200d👧 全家被蓋": "👨\u200d👩\u200d👧", "🎁 符號缺角": "🎁", "☁️ 淺色被蓋": "☁️", "🎈 符號透明": "🎈",
                                         "不要熬夜": "✕", "逐字透明": "透"}, found)
        self.assertIn(("左邊少了", "左"), [pair for names, _ in found for pair in self.pairs(names)], out)
        self.assertEqual([sorted(names) for names, what in found if "這幾個表情符號" in what], [sorted(["🎯", "👨\u200d👩\u200d👧", "🎁", "☁️", "🎈"])])

    @staticmethod
    def reported(out, start):
        """[(names, problem)] of the FAIL line, or of all WARN lines. The names are kept apart from the wording, which has words like
        「藏起來」 in it too."""
        lines = [line.split("實際畫面沒過：")[-1].split("（截圖在")[0] for line in out.splitlines() if line.startswith(start)]
        found = []
        for part in "；".join(lines).split("；"):
            end = part.rfind("」") + 1
            names = part[:end] if end else ""
            found.append((PictureTests.Names(re.findall(r"「([^」]*)」", names), names), part[end:]))
        return found

    class Names(list):
        def __init__(self, items, raw):
            super().__init__(items)
            self.raw = raw

    @staticmethod
    def pairs(names):
        """「words」的「letters」 as (words, letters)."""
        return re.findall(r"「([^」]*)」的「([^」]*)」", names.raw)

    def test_normal_designs_pass(self):
        text = self.text
        cells = [
            ("深底白字", '<rect x="{x}" y="{top}" width="300" height="60" fill="#7A3B10" />' + text('fill="#FFFFFF"')),
            ("陰影文字", '<text x="{x}" y="{y}" dx="3" dy="3" font-size="40" font-weight="700" fill="#BBBBBB">{words}</text>' + text()),
            ("條紋描邊", "".join('<rect x="{x}" y="{top}" width="300" height="%d" fill="#222222" transform="translate(0 %d)" />' % (10, n) for n in (0, 20, 40))
             + text('fill="#FFFFFF" stroke="#000000" stroke-width="6" paint-order="stroke"')),
            ("淡色數字", '<text x="{x}" y="{y}" dy="20" font-size="110" opacity="0.12">1</text>' + text()),
            ("甲班: 92 %", '<text x="{x}" y="{y}" font-size="40">甲班: <tspan fill="#B00020">92</tspan> %</text>'),
            ("直排新制", '<text x="{x}" y="{top}" dx="30" font-size="24" writing-mode="vertical-rl">{words}</text>'),
            ("直排舊制", '<text x="{x}" y="{top}" dx="30" font-size="24" writing-mode="tb">{words}</text>'),
            ("空心文字", text('fill="none" stroke="#1F1F1F" stroke-width="2"')),
            ("漸層文字", '<defs><linearGradient id="{id}g"><stop stop-color="#8E420B" /><stop offset="1" stop-color="#2B2420" /></linearGradient></defs>'
             + text('fill="url(#{id}g)"')),
            ("一字一格", '<text x="{x}" y="{y}" font-size="40">' + "".join(f"<tspan>{letter}</tspan>" for letter in "一字一格") + "</text>"),
            ("早睡早起", text()), ("早睡", text()), ("早起", text()),
            ("🎯 目標", text()), ("👨\u200d👩\u200d👧 全家", text()), ("斜的標籤", '<text transform="translate({x} {y}) rotate(-12)" x="0" y="20" font-size="40">{words}</text>'),
            ("旁邊有直字", text() + '<text transform="translate({x} {y})" x="250" y="-55" font-size="24" writing-mode="vertical-rl">直排字</text>'),
            ("斜字沒碰到", text() + '<text transform="translate({x} {y}) rotate(-45)" x="180" y="215" font-size="24">附註</text>'),
            ("互疊只提醒", text() + "".join('<text x="{x}" y="{y}" dx="230" dy="%d" font-size="24">%s</text>' % pair for pair in ((30, "補充甲"), (38, "補充乙")))),
            ("黃字黑框", text('fill="#FDE047" stroke="#1F1F1F" stroke-width="8" paint-order="stroke" stroke-linejoin="round"')),
            ("深藍外框", text('fill="#1D4ED8" stroke="#0B1220" stroke-width="6" paint-order="stroke" stroke-linejoin="round"')),
            ("加粗描邊", text('stroke="#1F1F1F" stroke-width="8" stroke-linejoin="round"')),
            ("底線 gypq", text() + '<rect x="{x}" y="{y}" width="190" height="3" fill="#F97316" transform="translate(0 5)" />'),
            ("注音", '<text x="{x}" y="{y}" font-size="40" letter-spacing="36">{words}</text>'
             + "".join('<text transform="translate({x} {y})" x="%d" y="-44" font-size="24" writing-mode="vertical-rl">%s</text>' % pair for pair in ((58, "ㄓㄨ"), (134, "ㄧㄣ")))),
            ("填（　　）空", text() + '<text x="{x}" y="{y}" dx="88" font-size="34" fill="#DC2626">甲</text>'),
            ("💧 同色底", '<rect x="{x}" y="{top}" width="300" height="56" fill="#38BDF8" />' + text()),
            ("⭐ 同色底", '<rect x="{x}" y="{top}" width="300" height="56" fill="#FCD34D" />' + text()),
            ("斜字有空白", '<text transform="translate({x} {y}) rotate(-20)" x="0" y="50" font-size="30">\n    {words}\n  </text><text x="{x}" y="{y}" dy="-20" font-size="24">附註</text>'),
            ("外圍光暈", '<text x="{x}" y="{y}" font-size="40" font-weight="700" fill="#F0A000" filter="blur(6px)">{words}</text>' + text()),
            ("淡淡陰影", '<g filter="drop-shadow(0 3px 4px #00000055)">' + text() + "</g>"), ("稍微柔邊", text('filter="blur(0.6px)"')),
            ("大一點的", '<text x="{x}" y="{y}" dy="20" font-size="90" font-weight="900">{words}</text>'.replace("{words}", "大")
             + '<text x="{x}" y="{y}" dx="110" font-size="40">一點的</text>'),
            ("斜字靠邊", '<text transform="translate(1196 {y}) rotate(-90)" x="-60" y="-6" font-size="32">{words}</text>'),
            ("浮水印蓋著", text() + "".join('<text transform="translate({x} {y}) rotate(-20)" x="%d" y="%d" font-size="30" fill="#1D4ED8" fill-opacity="0.12">會員專用</text>' % spot
                                       for spot in ((0, 0), (0, 40), (130, 40)))),
            ("最後一格", text()),
        ]
        svg = self.board(cells, before='<text x="640" y="900" font-size="260" fill="#F3F3F3">早睡</text>')      # a title word as a pale backdrop
        code, out, png = self.raster("--overlay", svg)
        self.assertEqual(code, 0, out)
        seen = [(names, what) for names, what in self.reported(out, "WARN") if names and "指紋" not in names.raw and "不在任何 dataset" not in what and "4.5" not in what]
        self.assertEqual([(list(names), what) for names, what in seen], [(["補充甲", "補充乙"], "疊在一起，是刻意的就不用理")], out)      # nothing else to say
        self.assertEqual(self.cli("--overlay", svg, "--artifact", png)[0], 0)

    def test_the_measured_ink_is_where_the_picture_has_it(self):
        """Overlaps and the edge of the canvas are judged by these boxes, so they have to fit what Chrome draws."""
        from PIL import Image
        spin = lambda angle, x=0, y=0: f'transform="translate({{x}} {{y}}) rotate({angle})" x="{x}" y="{y}"'
        cases = ['x="{x}" y="{y}">橫排 gj', 'x="{x}" y="{y}" letter-spacing="12">字距', 'x="{x}" y="{y}" text-anchor="middle" dx="60">置中 Ag', spin(-25) + ">斜的字", spin(90, -40, 0) + ">立著",
                 'x="{x}" y="{y}" dy="-60" writing-mode="vertical-rl">直排字', 'x="{x}" y="{y}" dy="-60" writing-mode="vertical-rl">Wide', 'x="{x}" y="{y}" rotate="0 40 80">逐字轉',
                 spin(-10) + ">\n   前後空白\n  ", 'x="{x}" y="{y}">甲 <tspan font-size="24">小 y</tspan>', 'x="{x}" y="{y}" textLength="70" lengthAdjust="spacingAndGlyphs">壓窄的字']
        places = [(60 + n % 4 * 280, 110 + n // 4 * 200) for n in range(len(cases))]
        svg = self.base / "ink.svg"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 640" font-family="\'{FONT}\'"><rect width="1200" height="640" fill="#FFFFFF" />'
                       + "".join('<text font-size="36" ' + draw.format(x=x, y=y) + "</text>" for draw, (x, y) in zip(cases, places)) + "</svg>", encoding="utf-8")
        full, _, _, runs = AUDIT.render_views(svg, self.base, 1200, 640)
        with Image.open(full) as image:
            drawn = image.convert("L").point(lambda value: 255 if value < 200 else 0)
        for draw, (x, y) in zip(cases, places):
            area = (x - 50, y - 105, x + 225, y + 90)
            real = [edge + area[side % 2] for side, edge in enumerate(drawn.crop(area).getbbox())]
            boxes = [run["ink"] for run in runs if area[0] <= run["ink"][0] < area[2] and area[1] <= run["ink"][1] < area[3]]
            measured = [min(box[0] for box in boxes), min(box[1] for box in boxes), max(box[2] for box in boxes), max(box[3] for box in boxes)]
            with self.subTest(draw):
                slack = 8 if "rotate" in draw and "90" not in draw else 3      # the box of a turned letter includes its empty corners
                self.assertLessEqual(max(abs(one - two) for one, two in zip(real, measured)), slack, (real, measured))

    def test_a_delivered_picture_is_checked_again(self):
        from PIL import Image
        self.spec["sections"][1].update(text="甲班交得最齊\n", items=[" 乙班要追 ", "兩行\n文字"], zone=zone(60, 580, 1000, 210))      # untidy but fine
        self.spec["sources"][0]["title"] = "World Health Organization Global Health Observatory Annual Statistics Report 2025 Edition"
        self.spec["source_note"]["zone"] = zone(60, 795, 1000, 100)
        svg = self.base / "final.svg"
        code, out, png = self.raster("--render-svg", svg)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.cli("--overlay", svg, "--artifact", png)[0], 0)
        digest = hashlib.sha256(svg.read_bytes()).hexdigest()
        with Image.open(png) as image:
            self.assertEqual(image.text[AUDIT.SVG_TAG], digest)
            plain = image.convert("RGB")
        self.spec["datasets"][0]["values"][1]["value"] = 69                     # one digit differs from the PNG
        self.spec["alt_text"] = self.spec["alt_text"].replace("64", "69")
        svg.unlink()
        code, out = self.cli("--render-svg", svg, "--artifact", png)
        self.assertEqual(code, 1)
        self.assertIn("乙班: 69 %", out)

        def compare(change=None, tag=digest, name="other.png"):                  # the same picture, touched up afterwards
            copy = plain.copy()
            if change:
                copy.paste(*change)
            path = self.base / name
            copy.save(path)
            if tag:
                path.write_bytes(AUDIT.tag_png(path, tag))
            return AUDIT.compare_artifact(path, png, [], digest)[0]
        self.assertEqual(compare(), [])
        self.assertEqual(compare(tag="0" * 64), [])                             # another SVG that draws the very same picture
        self.assertEqual(compare(((250, 250, 250), (1150, 20, 1152, 21))), [])
        self.assertTrue(compare(((250, 250, 250), (1150, 20, 1152, 21)), tag="0" * 64))      # another SVG: not one pixel may differ
        for tag in (digest, None):
            self.assertTrue(compare(((20, 20, 20), (900, 300, 940, 330)), tag=tag))
            self.assertTrue(compare(((255, 255, 255), (0, 0, 1200, 850)), tag=tag))          # the words are gone
        with mock.patch.object(INFO, "look_at", side_effect=lambda *_: ([], [], shown, [{"text": "很小", "size": 8, "box": [0, 0, 9, 9]}])):
            shown = self.base / "shown.png"                                      # what Chrome would draw now
            self.spec["datasets"][0]["values"][1]["value"] = 64
            self.spec["alt_text"] = self.spec["alt_text"].replace("69", "64")
            svg.unlink(missing_ok=True)
            INFO.render_svg(self.spec, svg)
            plain.save(shown)
            plain.save(self.base / "small.jpg", quality=85)
            code, out = self.cli("--overlay", svg, "--artifact", self.base / "small.jpg")
            self.assertEqual(code, 0)
            self.assertIn("小於 12px", out)
            self.assertNotIn("小於 12px", self.cli("--overlay", svg, "--artifact", png)[1])
            compare(((20, 20, 20), (900, 300, 940, 330)))
            self.assertEqual(self.cli("--overlay", svg, "--artifact", self.base / "other.png")[0], 1)
            plain.save(shown)                                                    # the rejected picture was moved away
            code, out = self.cli("--overlay", svg, "--artifact", self.base / "other.png", "--other-exporter")
            self.assertEqual(code, 0)
            self.assertIn("成品和 SVG 不一樣", out)

    def test_changed_rows_bars_and_colours_are_found_in_every_format(self):
        """Four colour pairs on one picture: saving it as JPEG or WebP is not a change, one digit, row or bar is."""
        from PIL import Image
        pairs = [("0000FF", "FFFFFF"), ("FFFFFF", "0046FF"), ("FFE600", "0A2A8C"), ("00E5FF", "000000")]

        def draw(name, digit="4", row=True, bar=300, fill=None):
            body = "".join(
                f'<g transform="translate(0 {n * 200})" fill="#{text}"><rect width="800" height="200" fill="#{back}" />'
                f'<text x="40" y="70" font-size="40">乙班: 6{digit} 分</text><rect x="40" y="85" width="{bar}" height="16" fill="#{fill or text}" />'
                + ('<text x="40" y="150" font-size="32">丙班也要追</text>' if row else "") + "</g>" for n, (text, back) in enumerate(pairs))
            svg = self.base / f"{name}.svg"
            svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" font-family="\'{FONT}\'">{body}</svg>', encoding="utf-8")
            return AUDIT.screenshot(svg, self.base / f"{name}.png", 800, 800)
        first = draw("first")
        bands = [{"text": f"第{n}段", "size": 40, "box": [0, n * 200, 800, n * 200 + 199]} for n in range(4)]
        with Image.open(first) as image:
            plain = image.convert("RGB")
        saved = []
        for name, options in (("a.jpg", {"quality": 60}), ("b.jpg", {"quality": 80, "subsampling": 0}), ("c.webp", {"quality": 60}), ("d.png", {})):
            plain.save(self.base / name, **options)
            saved.append(self.base / name)
            self.assertEqual(AUDIT.compare_artifact(saved[-1], first, bands, "x"), ([], []), name)
        for changes in ({"digit": "6"}, {"row": False}, {"bar": 260}, {"fill": "D0006F"}):
            other = draw("other", **changes)
            for path in saved:
                found = AUDIT.compare_artifact(path, other, bands, "x")[0]
                for band in bands:
                    self.assertIn(band["text"], "".join(found), (changes, path.name))
            self.assertIn("圖形或多出來的內容", AUDIT.compare_artifact(saved[0], other, [], "x")[0][0])

    def test_unreadable_plates_are_blocked(self):
        for number, (colour, stripes) in enumerate((((35, 32, 30), None), ((250, 250, 250), (20, 20, 20)))):
            plate = self.record(self.picture(f"plate{number}.png", colour=colour, stripes=stripes))
            code, out, _ = self.raster("--plate", plate, "--render-svg", self.base / f"r{number}.svg")
            self.assertEqual(code, 1, out)
            self.assertFalse((self.base / f"r{number}.svg").exists())
            code, out, _ = self.raster("--plate", plate, "--render-svg", self.base / f"d{number}.svg", "--draft")
            self.assertEqual(code, 0, out)                                      # a draft only warns
            self.assertIn("WARN", out)


class CommandTests(Base):
    def test_the_template_is_valid_and_asks_to_be_filled_in(self):
        import yaml
        spec = yaml.safe_load((SCRIPTS.parent / "assets" / "infographic-template.yaml").read_text(encoding="utf-8"))
        reminders = self.warnings(spec, dna={}).splitlines()
        self.assertEqual(len(reminders), 1, reminders)
        self.assertIn("待填", reminders[0])
        INFO.render_svg(spec, self.base / "template.svg")

    def test_help_lists_every_flag_used_in_the_reference(self):
        helped = subprocess.run([sys.executable, str(SCRIPTS / "validate_infographic.py"), "--help"],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
        reference = (SCRIPTS.parent / "references" / "placements" / "infographic.md").read_text(encoding="utf-8")
        blocks = "\n".join(re.findall(r"```bash\n(.*?)```", reference, re.S))
        commands = [line for line in blocks.replace("\\\n", " ").splitlines() if "validate_infographic.py" in line]
        self.assertTrue(commands)
        for flag in sorted({flag for line in commands for flag in re.findall(r"--[a-z-]+", line)}):
            self.assertIn(flag, helped)

    def test_flag_combinations(self):
        for flags in (["--plate", "x.png"], ["--rasterize", "x.png"], ["--compose-plate", "x.png"], ["--prompt-zone", "a"],
                      ["--render-svg", "a.svg", "--overlay", "b.svg"]):
            self.assertEqual(self.cli(*flags)[0], 1, flags)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_AUDIT_PY_D7B61DA77A

# visual-prompt-kit/scripts/tests/test_infographic_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic_checks.py")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/tests/test_infographic_checks.py" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_CHECKS_PY_4E04CC99B6'
"""2026-11-28 additions to validate_infographic.py: layout pairing, content and copy budgets, items,
thumbnail-scale font sizes, AI image records, approvals and rasterising. The original tests stay in
test_infographic.py unchanged."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from copy import deepcopy
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location("infographic_checks", SCRIPTS / "validate_infographic.py")
INFOGRAPHIC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INFOGRAPHIC)
APPROVALS = INFOGRAPHIC.check_approvals

CONFIRMED = "- 資料與文字：confirmed\n- 風格與底圖示意：confirmed\n- 最終 Prompt：confirmed\n- 正式生圖：in-progress\n"


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = function(*args)
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        (self.base / "visual-dna.yaml").write_text("style: test", encoding="utf-8")
        self.spec = {
            "schema": "infographic-v1", "canvas": {"width": 1200, "height": 900},
            "mode": "plate", "alt_text": "三個步驟", "style_ref": "visual-dna.yaml",
            "palette": {"text": "1F1F1F", "background": "FFFFFF"}, "font_family": ["Helvetica"],
            "sources": [], "datasets": [],
            "sections": [{"id": "flow", "relation": "process", "layout": "steps", "text": "備課三步",
                          "items": ["定任務", "選畫面", "寫講稿"],
                          "zone": {"x": 40, "y": 40, "width": 1100, "height": 800}}]}

    def write_yaml(self, spec):
        import yaml
        path = self.base / "infographic.yaml"
        path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
        return path


class ShapeAndBudgetTests(Base):
    def test_valid_steps_render_numbered_items(self):
        INFOGRAPHIC.validate_spec(self.spec, self.base)
        out = self.base / "o.svg"
        INFOGRAPHIC.render_svg(self.spec, out)
        INFOGRAPHIC.validate_svg(out, self.spec)
        text = out.read_text(encoding="utf-8")
        self.assertIn("1. 定任務", text)
        self.assertIn("""font-family="'Helvetica', sans-serif\"""", text)

    def test_relation_layout_mismatch(self):
        self.spec["sections"][0]["relation"] = "timeline"
        self.spec["sections"][0]["layout"] = "text"
        with self.assertRaisesRegex(ValueError, "只能配"):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_step_budget(self):
        self.spec["sections"][0]["items"] = ["一", "二"]
        with self.assertRaisesRegex(ValueError, "3–7"):
            INFOGRAPHIC.validate_spec(self.spec, self.base)
        self.spec["sections"][0]["items"] = [f"步驟{i}" for i in range(8)]
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_comparison_needs_two_groups(self):
        section = {"id": "a", "relation": "comparison", "layout": "comparison", "text": "甲方案",
                   "items": ["快", "便宜"], "zone": {"x": 40, "y": 40, "width": 500, "height": 400}}
        self.spec["sections"] = [section]
        with self.assertRaisesRegex(ValueError, "剛好兩個"):
            INFOGRAPHIC.validate_spec(self.spec, self.base)
        other = deepcopy(section)
        other.update(id="b", text="乙方案", zone={"x": 600, "y": 40, "width": 500, "height": 400})
        self.spec["sections"].append(other)
        INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_copy_budgets(self):
        self.spec["sections"][0]["text"] = "這是一個超過二十四個字的區塊標題會被擋下來因為太長了真的太長"
        with self.assertRaisesRegex(ValueError, "24"):
            INFOGRAPHIC.validate_spec(self.spec, self.base)
        self.spec["sections"][0]["text"] = "備課三步"
        self.spec["sections"][0]["items"] = ["很長的步驟說明" * 35, "第二步", "第三步"]
        with self.assertRaisesRegex(ValueError, "220"):
            INFOGRAPHIC.validate_spec(self.spec, self.base)

    def test_items_must_be_strings(self):
        self.spec["sections"][0]["items"] = ["定任務", 3, "寫講稿"]
        with self.assertRaises(ValueError):
            INFOGRAPHIC.validate_spec(self.spec, self.base)


class ThumbnailTests(Base):
    def test_renderer_scales_fonts_with_canvas(self):
        self.spec["canvas"] = {"width": 3200, "height": 2400}
        self.spec["sections"][0]["zone"] = {"x": 80, "y": 80, "width": 3000, "height": 2200}
        out = self.base / "big.svg"
        INFOGRAPHIC.render_svg(self.spec, out)
        INFOGRAPHIC.validate_svg(out, self.spec)
        sizes = [float(e.get("font-size")) for e in ElementTree.parse(out).iter() if e.get("font-size")]
        self.assertGreaterEqual(min(sizes), INFOGRAPHIC.min_text_px(3200))
        self.assertEqual(INFOGRAPHIC.min_text_px(3200), 64)

    def test_small_or_missing_font_size_rejected(self):
        out = self.base / "o.svg"
        INFOGRAPHIC.render_svg(self.spec, out)
        root = ElementTree.fromstring(out.read_bytes())
        texts = [e for e in root.iter() if e.tag.endswith("text")]
        texts[1].set("font-size", "18")
        out.write_bytes(ElementTree.tostring(root))
        with self.assertRaisesRegex(ValueError, "太小"):
            INFOGRAPHIC.validate_svg(out, self.spec)
        del texts[1].attrib["font-size"]
        out.write_bytes(ElementTree.tostring(root))
        with self.assertRaisesRegex(ValueError, "明確字級"):
            INFOGRAPHIC.validate_svg(out, self.spec)

    def test_missing_item_rejected(self):
        out = self.base / "o.svg"
        INFOGRAPHIC.render_svg(self.spec, out)
        self.spec["sections"][0]["items"][1] = "換一個"
        with self.assertRaisesRegex(ValueError, "項目"):
            INFOGRAPHIC.validate_svg(out, self.spec)

    def test_zone_too_small_or_narrow(self):
        self.spec["sections"][0]["zone"] = {"x": 40, "y": 40, "width": 1100, "height": 90}
        with self.assertRaisesRegex(ValueError, "放不下"):
            INFOGRAPHIC.render_svg(self.spec, self.base / "a.svg")
        self.spec["sections"][0]["zone"] = {"x": 40, "y": 40, "width": 90, "height": 800}
        with self.assertRaisesRegex(ValueError, "寬度"):
            INFOGRAPHIC.render_svg(self.spec, self.base / "b.svg")


class RecordAndApprovalTests(Base):
    def make_plate(self, prompt):
        from PIL import Image
        plate = self.base / "plate.png"
        Image.new("RGB", (1200, 900), (240, 240, 230)).save(plate)
        record = {"schema": "ai-image-record-v1", "image": "plate.png",
                  "sha256": hashlib.sha256(plate.read_bytes()).hexdigest(), "engine": "codex-cli", "prompt": prompt}
        (self.base / "plate.png.ai.json").write_text(json.dumps(record), encoding="utf-8")
        return plate

    def approvals(self, text=CONFIRMED):
        path = self.base / "approval.md"
        path.write_text(text, encoding="utf-8")
        return path

    def run_cli(self, *extra):
        return quiet(INFOGRAPHIC.main, [str(self.write_yaml(self.spec)), *map(str, extra)])

    def test_plate_needs_approvals_record_and_rules(self):
        plate = self.make_plate("calm paper texture. " + INFOGRAPHIC.PLATE_RULES)
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "a.svg")
        self.assertEqual(code, 1)
        self.assertIn("--approvals", out)
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "b.svg",
                                 "--approvals", self.approvals(CONFIRMED.replace("最終 Prompt：confirmed", "最終 Prompt：pending")))
        self.assertEqual(code, 1)
        self.assertIn("最終 Prompt", out)
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "c.svg", "--approvals", self.approvals())
        self.assertEqual(code, 0, out)

    def test_plate_prompt_without_rules_or_stale_record(self):
        plate = self.make_plate("calm paper texture with a bar chart")
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "a.svg", "--approvals", self.approvals())
        self.assertEqual(code, 1)
        self.assertIn("禁項段", out)
        plate = self.make_plate(INFOGRAPHIC.PLATE_RULES)
        from PIL import Image
        Image.new("RGB", (1200, 900), (0, 0, 0)).save(plate)
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "b.svg", "--approvals", self.approvals())
        self.assertEqual(code, 1)
        self.assertIn("對不上", out)
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "c.svg", "--approvals", self.approvals(),
                                 "--user-plate")
        self.assertEqual(code, 0, out)

    def test_native_draft_needs_no_approvals(self):
        code, out = self.run_cli("--render-svg", self.base / "draft.svg")
        self.assertEqual(code, 0, out)

    def test_draft_preview_with_plate_skips_gates(self):
        plate = self.make_plate("a preview plate without the rules block")
        code, out = self.run_cli("--plate", plate, "--render-svg", self.base / "preview.svg", "--draft")
        self.assertEqual(code, 0, out)
        self.assertIn('"draft": true', out)

    def test_handoff_check(self):
        log = self.approvals(CONFIRMED.replace("in-progress", "not-started"))
        self.assertEqual(APPROVALS(log, for_handoff=True), [])
        self.assertTrue(APPROVALS(self.approvals(), for_handoff=True))
        self.assertEqual(APPROVALS(self.approvals(), for_handoff=False), [])
        self.assertTrue(APPROVALS(self.base / "none.md"))

    def test_baked_artifact_prompt_must_list_texts(self):
        from PIL import Image
        self.spec["mode"] = "baked"
        art = self.base / "final.png"
        drawn = Image.new("RGB", (1200, 900), (250, 250, 250))
        drawn.paste((30, 30, 30), (100, 100, 700, 200))      # a one-colour picture is rejected as empty
        drawn.save(art)
        record = {"schema": "ai-image-record-v1", "sha256": hashlib.sha256(art.read_bytes()).hexdigest(),
                  "prompt": "Render exactly: 備課三步 | 定任務 | 選畫面"}
        (self.base / "final.png.ai.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        code, out = self.run_cli("--artifact", art, "--approvals", self.approvals(), "--no-ocr")
        self.assertEqual(code, 1)
        self.assertIn("寫講稿", out)
        record["prompt"] += " | 寫講稿"
        (self.base / "final.png.ai.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.run_cli("--artifact", art, "--approvals", self.approvals(), "--no-ocr")[0], 0)


class FontAndRasterTests(Base):
    def test_resolve_svg_font(self):
        root = ElementTree.fromstring('<svg xmlns="http://www.w3.org/2000/svg" font-family="Missing Font, Yuanti TC, sans-serif"/>')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(INFOGRAPHIC.resolve_svg_font(root, [["Yuanti TC", "圓體-繁"]]), "Yuanti TC")
        self.assertIn("Missing Font", out.getvalue())
        with self.assertRaises(ValueError):
            INFOGRAPHIC.resolve_svg_font(root, [["Helvetica"]])
        generic = ElementTree.fromstring('<svg xmlns="http://www.w3.org/2000/svg" font-family="sans-serif"/>')
        with self.assertRaisesRegex(ValueError, "font_family"):
            INFOGRAPHIC.resolve_svg_font(generic, [["Helvetica"]])

    @unittest.skipUnless(os.environ.get("RUN_CHROME_TEST") == "1", "set RUN_CHROME_TEST=1 to run Chrome headless")
    def test_rasterize_with_chrome(self):
        approvals = self.base / "approval.md"
        approvals.write_text(CONFIRMED, encoding="utf-8")
        code, out = quiet(INFOGRAPHIC.main, [str(self.write_yaml(self.spec)), "--render-svg", str(self.base / "f.svg"),
                                             "--approvals", str(approvals), "--rasterize", str(self.base / "f.png")])
        self.assertEqual(code, 0, out)
        from PIL import Image
        with Image.open(self.base / "f.png") as image:
            self.assertEqual(image.size, (1200, 900))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SCRIPTS_TESTS_TEST_INFOGRAPHIC_CHECKS_PY_4E04CC99B6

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
  printf '%s\n' "visual-prompt-kit：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "visual-prompt-kit：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "visual-prompt-kit：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "visual-prompt-kit：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md" && echo "visual-prompt-kit installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
