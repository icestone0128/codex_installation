# 15-Landing-Page-Skill-安裝

> 2026-05-24 更新：本文件已改為自含式 Skill 安裝文件。請使用文末「內建 Skill 完整安裝內容」，不需要額外的舊版獨立 skills 子目錄。


> 版本：2026-06-14 三 Agent 共用版
> 用途：把 Landing Page 生成與既有文案轉 CMS HTML 流程安裝成 Codex、Claude、AntiGravity 共用全域 Skill，用來產生課程頁、銷售頁、活動報名頁、產品頁、名單收集頁，或把完整既有文案排版成可貼入 CMS 的 HTML。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/landing-page/`，再用自然語句觸發。

## 來源與授權

- 原始來源頁：`https://cc.lifehacker.tw`
- 原始 repo：`source-tool-mini-course`
- 原始 skill folder：`skills/landing-page/`
- 本次同步來源 snapshot：`b2cd801`
- 原作者：Raymond Hou / 雷蒙
- 原始授權：CC BY-NC-SA 4.0，個人使用、學習、分享自由，禁止商業用途。
- 本檔授權：本文件是上述 CC BY-NC-SA 4.0 內容的衍生作品，依 ShareAlike 條款**同以
  CC BY-NC-SA 4.0 釋出**。再散布時必須保留原作者署名、維持非商業用途，並以相同授權釋出。
- 來源凍結：本地整合 snapshot 為 `b2cd801`（2026-05-24）。上游自 2026-07-18 的 commit
  `ec7b3b8` 起變更授權，**該日之後的上游內容不得再取用或內嵌**；
  本檔內容全部取自授權變更前的 CC 版本。

本文件只做 三 Agent 相容改寫。若要商業使用，請先確認原始授權與作者授權。

## 這版和原始來源工具文件的差異

| 原始文件 | 三 Agent 共用版 |
|---|---|
| 安裝到來源工具的全域 skills 路徑 | 安裝到 `{{SYNC_ROOT}}/skills/landing-page` |
| 依賴 slash command 或特定工具選單 | Codex 依 `SKILL.md` metadata 與自然語句觸發 |
| 可選 UUPM 設計工具 | UUPM 為選用；未安裝時使用 bundled fallback design rules |
| 可能假設特定本機路徑 | 全部改成 `{{...}}` 佔位符 |
| 只描述 workflow | 這版補齊 question bank、CMS HTML layout mode、fallback design rules、HTML template 與 countdown script |

## 安裝方式

下載本懶人包後，讓 Codex 在你的設定專案根目錄執行：

```bash
mkdir -p "{{SYNC_ROOT}}/skills/landing-page"
# 請使用本文文末「內建 Skill 完整安裝內容」；不需要額外複製舊版獨立 skills 子目錄。
test -f "{{SYNC_ROOT}}/skills/landing-page/SKILL.md" && echo "landing-page installed"
```

安裝後對 Codex、Claude、AntiGravity 分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/landing-page/SKILL.md" && echo "SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/landing-page/references/question-bank.md" && echo "question bank ok"
test -f "{{SYNC_ROOT}}/skills/landing-page/references/cms-html-mode.md" && echo "cms html mode ok"
test -f "{{SYNC_ROOT}}/skills/landing-page/references/fallback-design-rules.md" && echo "fallback design rules ok"
test -f "{{SYNC_ROOT}}/skills/landing-page/templates/base.html" && echo "base template ok"
test -f "{{SYNC_ROOT}}/skills/landing-page/templates/countdown.js" && echo "countdown template ok"
```

合理結果是六行都顯示 `ok`。

## 使用方式

安裝後對 Codex、Claude、AntiGravity 分別重載 skill 清單，然後用下列任一方式觸發：

- `$landing-page`
- 「使用 landing-page skill 幫我做一頁課程銷售頁」
- 「幫我做 landing page」
- 「做一頁活動報名頁」
- 「做產品頁」
- 「把這個頁面重新套 landing-page 風格」
- 「把這份 landing page 文案轉成 CMS HTML」
- 「既有文案不要改，幫我排版成 HTML」

顯式呼叫必須使用實際 skill 名稱 `$landing-page`，不使用未安裝的 `$landing` 別名。重套風格時可說：「使用 `$landing-page`，讀取既有 `answers.json`，幫我 restyle `<slug>`。」

Codex 會先判斷模式：

- **引導生成模式**：從粗略 offer 訪談需求，再產生完整單頁 HTML。
- **CMS HTML layout mode**：已有完整文案時，不改寫原文，依圖片配置、風格校準與 CMS 模式分段輸出 HTML。

引導生成模式會產生：

```text
generated-pages/<slug>/
├── index.html
├── answers.json
└── design-system.md
```

CMS HTML layout mode 若需要寫入檔案，預設產生：

```text
generated-pages/<slug>/
├── cms-html/
│   ├── part-01.html
│   ├── part-02.html
│   └── ...
├── source-copy.md
├── layout-plan.md
└── design-system.md
```

## 預設工作流程

1. 先判斷模式：引導生成模式、快速貼資料模式、重套風格模式，或 CMS HTML layout mode。
2. 用 `references/question-bank.md` 收集產品定位、頁面內容、受眾、CTA、倒數計時與定價等資訊。
3. 若是 CMS HTML layout mode，改讀 `references/cms-html-mode.md`，依序收集完整文案、圖片配置表、風格校準、CMS 輸出模式與排版決策模式。
4. 檢查專案是否已有 `DESIGN.md`；若沒有，就使用 `references/fallback-design-rules.md` 或 CMS 模式的色票收斂規則。
5. 先提出 2 到 3 個視覺方向，等使用者選定後再產生 HTML；CMS express mode 可直接提出排版配置表。
6. 引導生成模式以 `templates/base.html` 產生單頁 HTML；需要倒數計時時才加入 `templates/countdown.js`。
7. CMS HTML layout mode 依 Part 分段輸出，保留原文、不使用 CSS framework，並依使用者選擇產出 embedded `<style>`、inline style 或兩種版本。
8. 若可行，使用瀏覽器檢查桌面與手機寬度，確認沒有空白畫面、明顯重疊或破版。

## 踩坑紀錄

### 1. UUPM 是選用，不是前置依賴

若找不到 `uipro` 或 `ui-ux-pro-max`，不要中斷流程。直接使用 bundled fallback design rules。

### 2. 不要自動部署或接付款

Landing Page skill 只產生本機 HTML、內容結構與設計方向。不要自動部署、建立表單後端、串金流、收 API key 或寫入正式金流設定。

### 3. CTA 連結需要使用者提供

若使用者沒有提供正式 CTA URL，先使用 `#` 或明確標示 placeholder，不要自行編造付款、報名或外部服務連結。

### 4. 使用者素材優先

頁面文案只能使用使用者提供的答案、來源文件或明確授權內容。不要用個人記憶補 testimonials、銷售數字、名人背書或保證條款。

### 5. 修改全域 skill 後要重啟或開新對話

三 Agent 都不一定會在同一個對話立刻載入新的 skill metadata。安裝或改名後，對三者分別開新對話或重載入口再測試。

### 6. CMS HTML mode 不等於重新寫銷售文案

使用者提供完整文案時，該文案是最高優先素材。只能轉成語義化 HTML、補圖片 placeholder、安排 layout pattern 與 CSS；不可摘要、刪段、改寫、合併 FAQ、補不存在的見證或自行編造 CTA。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/landing-page/SKILL.md` 存在。
- [ ] `SKILL.md` 的 `name` 是 `landing-page`。
- [ ] `metadata.short-description` 是 `Landing page generator and CMS HTML layout`。
- [ ] `references/question-bank.md` 存在。
- [ ] `references/cms-html-mode.md` 存在。
- [ ] `references/fallback-design-rules.md` 存在。
- [ ] `references/uupm-integration.md` 存在，且被視為選用。
- [ ] `templates/base.html` 存在。
- [ ] `templates/countdown.js` 存在。
- [ ] Codex、Claude、AntiGravity 重載後，用 `landing-page`、「landing page」、「銷售頁」、「報名頁」、「活動頁」、「既有文案轉 HTML」或「CMS HTML」都可觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`landing-page`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- landing-page ----
mkdir -p "{{SYNC_ROOT}}/skills/landing-page"
# landing-page/README.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/README.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/README.md" <<'AGENT_LAZYPACK_LANDING_PAGE_README_MD_B335630551'
# landing-page

Cross-agent landing page skill adapted from "引導式 Landing Page 生成 by 雷小蒙 / Raymond Hou" and extended with a CMS-ready layout mode for existing landing page copy.

## What It Does

- Runs a structured interview for course, event, service, product, or signup landing pages.
- Converts complete existing landing page copy into CMS-ready HTML while preserving the original copy.
- Generates `index.html` in the page output folder (`100_Todo/projects/<slug>/` when the project has `100_Todo/`, otherwise `generated-pages/<slug>/`).
- Checks the saved output (both workflows) with `scripts/check_page.py` before delivery.
- Saves `answers.json` for future rewrites or restyling.
- Saves `design-system.md` documenting the chosen visual direction.
- Supports optional countdown sections.
- Works without optional design tools by using bundled fallback design rules.

## Modes

### Guided Generation Mode

Use this when the user has only a rough offer, product, course, event, or signup goal. The Agent asks structured questions, proposes a visual direction, and generates a complete single-page HTML landing page.

### CMS HTML Layout Mode

Use this when the user already has full landing page copy and wants HTML for a CMS or HTML preview workflow. The Agent preserves the supplied copy, maps image placeholders, chooses section layout patterns, and outputs embedded-style or inline-style HTML in parts.

## Usage

Ask naturally, for example:

- `$landing-page`
- `使用 landing-page skill 幫我做一頁課程銷售頁`
- `幫我做 landing page`
- `幫我改版這個銷售頁`
- `用 landing-page 重新套風格`
- `把這份 landing page 文案轉成 CMS HTML`
- `既有文案不要改，幫我排版成 HTML`

Codex、Claude、AntiGravity 都以各自可用的 skill metadata、自然語意或明確名稱觸發。`$landing-page` 是支援此語法時的明確呼叫方式；不要依賴單一 Agent 的 slash-command 選單或未安裝的 `$landing` alias。

## Package Structure

```text
landing-page/
├── SKILL.md
├── README.md
├── references/
│   ├── question-bank.md
│   ├── cms-html-mode.md
│   ├── uupm-integration.md
│   └── fallback-design-rules.md
├── templates/
│   ├── base.html
│   └── countdown.js
├── scripts/
│   └── check_page.py
└── tests/
    └── test_check_page.py
```

## Installation

Install into the shared skills folder `{{SYNC_ROOT}}/skills/landing-page/` by running the "內建 Skill 完整安裝內容" block in `{{SETUP_REPO}}/200_Reference/lazy-pack/15-Landing-Page-Skill-安裝.md`.

Tests:

```bash
python3 -B -m unittest discover -s tests
```

若 skill metadata 沒有立即刷新，分別開啟新的 Codex、Claude、AntiGravity session；確認三個原生入口都解析到共享 package 後再判斷安裝失敗。

## License

Source attribution: 雷蒙三十 Starter Kit / Raymond Hou.

License: CC BY-NC-SA 4.0. Personal use, learning, and sharing are allowed; commercial use is not allowed under this license.
AGENT_LAZYPACK_LANDING_PAGE_README_MD_B335630551

# landing-page/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/SKILL.md" <<'AGENT_LAZYPACK_LANDING_PAGE_SKILL_MD_0E95F5A366'
---
name: landing-page
description: "觸發：$landing-page、銷售頁、報名頁、課程頁、活動頁、產品頁；建立、改寫或把文案轉成 landing page 時使用。"
metadata:
  short-description: Landing page generator and CMS HTML layout
---

# Landing Page Skill

Use this skill in two distinct modes:

- Guided generation mode: guide the user from a rough offer into a complete landing page.
- CMS HTML layout mode: preserve an existing landing page copy deck and convert it into semantic, CMS-ready HTML with layout decisions, image placeholders, and style options.

The source workflow was adapted into one shared package with native Codex, Claude, and AntiGravity entrypoints, so do not depend on one vendor's slash-command menu or installer.

Explicit invocation uses the installed name `$landing-page`. Do not use an uninstalled `$landing` alias. For restyling, use `$landing-page` with a request to read the existing `answers.json` and restyle the selected slug.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## Operating Rules

1. Use Traditional Chinese by default unless the user requests another language.
2. Ask one question at a time unless the user asks for a fast mode, pastes all material at once, or explicitly chooses CMS HTML layout mode.
3. Use only the user's answers and explicitly provided source files for the page content. Do not fill from memory, persona notes, or unrelated project context.
4. In CMS HTML layout mode, the user's provided landing page copy is the source of truth. Do not summarize, rewrite, delete, merge, embellish, or invent sales copy.
5. If the user is stuck, offer 3 draft options based only on the answers already collected.
6. Do not install optional design tools automatically. If a tool such as UUPM is unavailable, continue with fallback design rules.
7. Do not auto-deploy, wire payments, collect secrets, or create production forms. CTA links are plain links unless the user provides a safe target URL.
8. When output files are written, keep them in one folder per page. If the active project already has `100_Todo/`, use `100_Todo/projects/<slug>/` (global output-location rule); otherwise use `generated-pages/<slug>/`. The user may choose another folder. Never leave the deliverable only in an Agent scratch directory. Below, `<out>` means that folder.
9. After generating HTML for a local app or page, use available browser verification when practical, or report the exact file path for preview.

## Source Files

- `references/question-bank.md`: the guided staged interview (A positioning, B content, C countdown and CTA) and examples.
- `references/cms-html-mode.md`: existing-copy to CMS-ready HTML workflow, including copy-preservation, image placeholders, layout patterns, and inline-style constraints.
- `references/fallback-design-rules.md`: design rules to use when no external design system is available.
- `references/uupm-integration.md`: optional UUPM-compatible workflow. Treat this as optional; it applies to Codex, Claude, and AntiGravity alike.
- `templates/base.html`: single-page landing page skeleton.
- `templates/countdown.js`: countdown behavior for countdown-enabled pages. In `ended-state` it also greys out the CTA links (`cta-primary`, `nav-cta`, `cta-compact`), so keep those class names on signup buttons.
- `scripts/check_page.py`: required delivery check for both workflows (see step 6).

## Workflow

### 1. Decide The Mode

Use guided generation mode by default when the user has only a rough idea, offer, product, course, event, or signup goal:

- A. Product positioning: product type, industry, tone, slug.
- B. Page content: hero, hook, about, outcomes, testimonials, audience, info, pricing, FAQ, speaker or maker.
- C. Conversion layer: countdown, deadline behavior, CTA text, CTA URL.

Use fast mode when the user says they will paste everything at once. In fast mode, classify the pasted content into the same answer structure and ask only for missing critical fields.

Use restyle mode when the user asks to revise an existing generated page. First look for `<out>/answers.json` (check both `100_Todo/projects/<slug>/` and `generated-pages/<slug>/`); if it exists, reuse it and ask only what should change.

Use CMS HTML layout mode when any of these are true:

- The user already has complete landing page copy and asks to turn it into HTML.
- The user mentions CMS, inline style, embedded `<style>`, HTML preview, image placement table, image placeholders, or preserving original copy.
- The user references a workflow like `文案→配置→風格→HTML`.

In CMS HTML layout mode, read `references/cms-html-mode.md` before asking for inputs or outputting HTML. Do not use the guided question bank unless the user is missing core source material.

### 2. Collect Answers

For guided generation mode, read `references/question-bank.md` before asking detailed interview questions.

For each guided question:

- Show the question.
- Include short good and weak examples when useful.
- Accept `skip` only for optional sections.
- Accept "幫我生 3 個" and provide three concise choices based on prior answers.

Store the final structured answers as:

```json
{
  "product": {
    "type": "",
    "industry": "",
    "tone": [],
    "slug": ""
  },
  "content": {
    "hero": { "title": "", "subtitle": "" },
    "hook": "",
    "about": "",
    "learn": [],
    "testimonials": [],
    "audience": { "fit": [], "unfit": [] },
    "info": [],
    "pricing": [],
    "faq": [],
    "speaker": { "name": "", "bio": [], "photo": "" }
  },
  "countdown": {
    "enabled": false,
    "deadline": "",
    "onZero": "ended-state"
  },
  "cta": { "text": "", "href": "#" }
}
```

For CMS HTML layout mode, read `references/cms-html-mode.md`, then collect the required source material in this order:

1. Complete landing page copy.
2. Image placement table or image needs by section.
3. Style calibration input: representative image, written style description, or default palette.
4. CMS output mode: embedded `<style>`, inline style, or both.
5. Layout decision mode: interactive section-by-section or express mode.

If the user already provided one or more of these, acknowledge what is present and ask only for the next missing item.

### 3. Choose The Design Direction

For guided generation mode, first check whether the active project has a design guide:

- `DESIGN.md`
- `design.md`
- `200_Reference/docs/DESIGN.md`
- `brand/DESIGN.md`

If found, summarize the brand colors, typography, and tone, then ask whether to use it. If the user confirms, use it and skip optional design-system discovery.

If no design guide exists, check whether a shared UUPM installation is available by looking for a `uipro` command or a package named `ui-ux-pro-max` through the active Agent's skills entrypoint. If it is unavailable or fails, use `references/fallback-design-rules.md`.

Always present 2 or 3 style directions before writing the page. Each direction should include color, typography, layout mood, section rhythm, and why it fits the offer.

For CMS HTML layout mode, use the style calibration rules in `references/cms-html-mode.md`. Always converge to a small CSS variable set before writing HTML. If the user supplies a representative image, infer a practical palette from visible colors and describe it as an inference. If no style input is provided, offer the default Japanese knowledge-product palette.

### 4. Generate The Page

For guided generation mode, use `templates/base.html` as the base structure and `templates/countdown.js` only when countdown is enabled.

The generated page should include:

- Sticky navigation with section anchors.
- Hero with clear promise and CTA.
- Hook or pain-point section.
- About or mechanism section.
- Outcomes or what-you-get section.
- Optional testimonials.
- Fit and unfit audience section.
- Event, product, or offer information.
- Pricing or plan section.
- CTA section.
- Speaker, maker, or brand section.
- FAQ section.

Keep the HTML self-contained:

- Use CDN assets only when suitable and disclosed.
- Inline CSS for design tokens and custom layout.
- Inline countdown JavaScript only when needed.
- Use image URLs supplied by the user, or placeholders that are clearly marked.

For CMS HTML layout mode:

- Preserve all original copy inside the current output part.
- Output HTML in parts when the copy is long.
- Use semantic HTML and standard CSS only; do not use Tailwind, Bootstrap, Bulma, or other CSS frameworks for CMS-mode output.
- Include image placeholder comments in the form `<!-- [IMG-Name] | ratio | visual role -->`.
- Use English placeholder URLs such as `https://placehold.co/...`; never use Chinese placeholder text inside `src`.
- If inline style mode is selected, note that responsive behavior is limited because inline styles cannot contain `@media`.

### 5. Write Outputs

For guided generation mode, create:

```text
<out>/
├── index.html
├── answers.json
└── design-system.md
```

`design-system.md` should summarize the chosen visual direction, including colors, fonts, layout rules, and notable constraints. If no external design system was used, say it was generated from fallback rules.

For CMS HTML layout mode, default to conversational part-by-part HTML output. If the user asks for files, create:

```text
<out>/
├── cms-html/
│   ├── part-01.html
│   ├── part-02.html
│   └── ...
├── source-copy.md
├── layout-plan.md
└── design-system.md
```

When the user chose both output modes, keep one copy of the three `.md` files and put each version in its own folder; do not leave parts directly in `cms-html/`:

```text
<out>/cms-html/
├── embedded/part-01.html ...
└── inline/part-01.html ...
```

Only the parts go under `cms-html/`; preview pages belong outside it.

### 6. Verify

Before final response:

- Confirm `SKILL.md` support files were available if the skill package is being maintained.
- Run the delivery check from this skill folder and fix every `ERROR` before reporting the page as done (exit 0 pass, 1 errors, 2 layout not verified). Because the commands run from the skill folder, replace `<out>` with the absolute path of the output folder; a project-relative path is not found from there.

Guided mode (checks unfilled placeholders, required files and sections, anchors, images, countdown settings; `--render` opens the page at desktop and mobile width, measures overflow and headings, and saves screenshots):

```bash
python-tools-python -B scripts/check_page.py "<out>" --render --shots "<out>/preview"
```

CMS mode, when the parts are saved as files (checks that no source copy is missing or added, no CSS framework, no skip phrases, image comments, output mode). `--cms-mode` is `embedded`, `inline`, or `both` (the two-folder layout above). Add `--partial` until the last part is written; while only the embedded version exists, check it with `--cms-mode embedded --partial`. `--allow "text"` is for wording the user approved:

```bash
python3 -B scripts/check_page.py "<out>" --cms-mode embedded
```

Parts delivered only in chat cannot be checked by the script: use the self-check list in `references/cms-html-mode.md` and report that they were checked by reading, not by script.

- Open the screenshots and look at them yourself; the script cannot judge overlap, contrast, or taste. A font `WARN` means the capture may use a substitute font: check `{{SYNC_ROOT}}/knowledge/文件轉圖字型.md` before judging the typography.
- Agent adapters: Codex, Claude, and AntiGravity all run the same script. If `python-tools-python` is not on `PATH`, source `~/.config/agent-tools/python-tools.env` first. If it still cannot open a browser, run without `--render`, preview with the active Agent's browser tool, and report the layout as not script-verified.
- Report exact output paths and any verification not performed.

## Out Of Scope

- Payment processing.
- Form backend integration.
- Full deployment.
- Member portals or subscription apps.
- Refund or legal guarantee copy unless the user supplies exact text.
- Claims, testimonials, or credentials not provided by the user.

## Attribution

Adapted from "引導式 Landing Page 生成 by 雷小蒙 / Raymond Hou" under CC BY-NC-SA 4.0. Preserve attribution and non-commercial license notes when sharing this skill package.
AGENT_LAZYPACK_LANDING_PAGE_SKILL_MD_0E95F5A366

# landing-page/references/cms-html-mode.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/references/cms-html-mode.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/references/cms-html-mode.md" <<'AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_CMS_HTML_MODE_MD_324B53764B'
# CMS HTML Layout Mode

Use this mode when the user already has landing page copy and wants it converted into CMS-ready HTML.

The job is not to write new copy. The job is to preserve the supplied copy, decide the visual reading flow, map image placeholders, and produce semantic HTML that the user can paste into a CMS or HTML preview tool.

## Source Inputs

Collect these inputs in order:

1. Complete landing page copy in plain text or Markdown.
2. Image placement table, or a section-by-section description of image count, visual role, and ratio.
3. Style calibration input:
   - A. Representative image.
   - B. Written style description.
   - C. Default Japanese knowledge-product palette.
4. CMS output mode:
   - A. Embedded `<style>` version.
   - B. Inline style version.
   - C. Both versions.
5. Layout decision mode:
   - A. Interactive mode, one section at a time.
   - B. Express mode, AI chooses section layouts and explains briefly.

If some inputs were already provided, do not ask for them again. Acknowledge what is available and ask for the next missing item.

Handoff from `visual-prompt-kit` (`landing-page-html`, week 4): follow that placement's file for inherited inputs, auto style calibration and its own approval log. Use its task folder as `<out>`, save the parts as files (this replaces the chat part-by-part output and the "繼續" stop below), and run the same delivery check before it merges the parts.

## Copy Preservation Rules

The provided landing page copy is the source of truth.

Allowed transformations:

- Markdown headings to HTML headings.
- Paragraphs to `<p>`.
- Lists to `<ul>` or `<ol>`.
- Quotes or highlighted lines to `<blockquote>`, `<aside>`, or emphasis cards.
- Links to `<a>`.
- Image insertion points to placeholder `<img>` tags.

Forbidden transformations:

- Summarizing, shortening, rewriting, or merging copy.
- Deleting paragraphs, FAQ items, bullet lists, or examples.
- Inventing testimonials, claims, guarantees, prices, dates, credentials, or CTA copy.
- Using placeholders such as "以下略", "其餘同上", or "請自行補上" in place of supplied copy.
- Reordering the offer narrative unless the user confirms a new structure.

For long copy, create a part plan and output one part at a time.

## Section Mapping

After receiving the copy, identify sections and present a table:

| Order | Section | Function | Reading Stop |
|---|---|---|---|
| 1 | Hero | Capture attention and state the promise | Headline, primary visual, first CTA |
| 2 | Pain | Build recognition and urgency | Concrete pain list |

Ask the user to confirm the section list before proceeding unless the user explicitly requests express mode.

## Image Placeholder Rules

Map the image placement table to section placeholders:

- Single image: `[IMG-{SectionName}]`, such as `[IMG-Hero]`.
- Multiple images: `[IMG-{SectionName}-01]`, `[IMG-{SectionName}-02]`.
- Use short English section names: Hero, Pain, Result, Audience, Process, Bonus, FAQ, CTA.

Present a table:

| Section | Count | Placeholder | Visual Role | Ratio |
|---|---:|---|---|---|
| Hero | 1 | `[IMG-Hero]` | Main visual | 16:9 |

Every output placeholder must include a comment:

```html
<!-- [IMG-Hero] | 16:9 | Main visual for the first impression -->
<img src="https://placehold.co/1600x900/161233/9A96B8?text=IMG-Hero" alt="Hero visual">
```

Do not put Chinese text inside `src` URLs.

`alt`, `title`, `aria-label`, `<title>`, and CSS `content` text also count as copy: use a full source line, or for `alt` the placeholder name, its visual role from the comment, or the placeholder name without `IMG-` followed by ` visual` (for `[IMG-Pain-01]`: `Pain-01 visual`). `scripts/check_page.py` rejects anything else unless the user approved it (`--allow`).

## Style Calibration

Offer three paths:

- A. Representative image: infer a palette from the visible colors. Say clearly that the palette is inferred from the image.
- B. Written style description: map the description to a practical palette.
- C. Default Japanese knowledge-product palette.

Always converge to these variables:

```css
:root {
  --color-bg: #F5EFE6;
  --color-text: #3E2723;
  --color-accent: #A0522D;
  --color-muted: #7B6F5E;
  --color-placeholder-bg: #EBE3D5;
}
```

Default palette for path C:

| Variable | Purpose | Default |
|---|---|---|
| `--color-bg` | Page background | `#F5EFE6` |
| `--color-text` | Primary text | `#3E2723` |
| `--color-accent` | CTA and emphasis | `#A0522D` |
| `--color-muted` | Secondary text | `#7B6F5E` |
| `--color-placeholder-bg` | Image placeholder background | `#EBE3D5` |

Ask the user to confirm the palette before writing HTML unless they selected express mode.

## Layout Patterns

Available layout patterns:

| Pattern | Structure | Best For |
|---|---|---|
| Z-Pattern | Text and image alternate along a visual Z | Hero, CTA, single-action sections |
| F-Pattern | Image or anchor at left, text flows downward | Pain, long explanation, course introduction |
| Split-Screen | Two equal visual columns | Hero, maker, before-after |
| Asymmetric | One large and one small visual focus | Contrast, feature explanation |
| Card Grid | Repeated cards in 2x2, 3x1, or 4x1 | Benefits, modules, testimonials, bonuses |
| Zig-Zag | Multiple rows alternate image and text | Processes, sequential features |
| Single Column Cards | Narrow reading column with stacked cards | FAQ, dense objections |

Express mode decision rules:

- Hero: Split-Screen or Z-Pattern.
- Multi-image pain or benefit sections: Card Grid.
- Single-image long explanation: F-Pattern or Split-Screen.
- Process or steps: Zig-Zag.
- Maker, speaker, or testimonials: Split-Screen or Asymmetric.
- CTA: Z-Pattern or centered single column.
- FAQ: Single Column Cards or accordion-like cards without JavaScript.

Rhythm rules:

- Avoid using the same layout in adjacent sections.
- Avoid more than two Card Grid sections in a row.
- Insert a single-image or long-form section between dense multi-card sections when possible.

## CMS Output Modes

### Embedded Style

Use a single `<style>` block in Part 1. Later parts should not repeat the global CSS unless the user asks for independently pasteable parts.

Use semantic class names such as:

- `.lp-section`
- `.lp-container`
- `.layout-split`
- `.layout-grid`
- `.cta-button`
- `.image-placeholder`

Do not use CSS frameworks.

### Inline Style

Write styles directly on elements with `style="..."`.

At the top of the first code block, include an HTML comment explaining:

- This version is more CMS-compatible.
- Responsive behavior is limited because inline styles cannot contain `@media`.
- The user should test the output in their CMS preview.

### Both Versions

Finish all embedded-style parts first. Then start the inline-style parts. Do not mix both modes in the same response. When saving files, the two versions go in `cms-html/embedded/` and `cms-html/inline/`, and the delivery check runs with `--cms-mode both`.

## Part Output Format

Before generating HTML, create a part plan:

| Part | Section Range | Output |
|---|---|---|
| Part 1 | Hero + opening problem | HTML |
| Part 2 | Results + audience | HTML |

Each HTML response must use this format:

1. One short sentence explaining the current part range.
2. One `html` code block containing the complete HTML for that part.
3. One final sentence asking the user to reply "繼續" for the next part.

Do not use Markdown inside the HTML code block.

## Self Check Before Each HTML Part

Copy preservation:

- All source copy for this part is present.
- No source paragraphs, FAQ items, or list items were dropped.
- No invented testimonials, claims, dates, guarantees, or prices.
- No "以下略", "其餘同上", or "請自行補上".

CMS compatibility:

- Output matches the selected mode.
- No Tailwind, Bootstrap, Bulma, or other CSS framework.
- Placeholder image `src` values are English URLs.
- Inline-style mode does not rely on `@media`.

Maintainability:

- Sections have clear comments.
- Image placeholders include ID, ratio, and visual role.
- Class names are semantic in embedded-style mode.
- The part ends by waiting for "繼續".
AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_CMS_HTML_MODE_MD_324B53764B

# landing-page/references/fallback-design-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/references/fallback-design-rules.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/references/fallback-design-rules.md" <<'AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_FALLBACK_DESIGN_RULES_MD_E13A009BBA'
# Fallback Design Rules — shared fallback design mode

UUPM 未安裝或失敗時，Agent（Codex、Claude、AntiGravity 相同）直接依使用者答案產生視覺方向。沒有產業資料庫、沒有 anti-pattern 清單，但遵守以下三條鐵律不會難看。

---

## 鐵律 1：字體只配一組

**只允許這幾種組合之一，不要自由發揮：**

| 組合 | Headline | Body | 適合 |
|:--|:--|:--|:--|
| A. 襯線 + 無襯線 | Noto Serif TC | Noto Sans TC | 編輯感、沉穩、高客單 |
| B. 純無襯線（中） | Noto Sans TC 700 | Noto Sans TC 400 | 現代、SaaS、簡潔 |
| C. 雙無襯線 | Space Grotesk | Inter | 英文為主、科技感 |

**不允許：** 手寫體、裝飾字體、多於兩種字體混用。

選哪組根據 A3（調性關鍵字）：
- 「沉穩／專業／高級」→ A
- 「現代／清晰／SaaS」→ B
- 「科技／極簡／英文」→ C

### Google Fonts import 範本

```html
<!-- 組合 A -->
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@400;500;700&display=swap" rel="stylesheet">

<!-- 組合 B -->
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&display=swap" rel="stylesheet">

<!-- 組合 C -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">
```

---

## 鐵律 2：主色 + CTA 色 + 中性色三種內

**只允許 3 個主要顏色：**

```css
:root {
  --color-primary: /* 品牌主色 */;
  --color-cta: /* 按鈕／倒數／急迫元素 */;
  --color-text: /* 文字與中性色 */;

  /* 衍生色（從上面算出） */
  --color-bg: /* 背景，通常是主色的極淺色或白色 */;
  --color-muted: /* 次要文字，text 的 opacity 0.6 */;
  --color-border: /* 分隔線，text 的 opacity 0.1 */;
}
```

### 建議調色盤（依調性）

| 調性 | Primary | CTA | Text | Bg |
|:--|:--|:--|:--|:--|
| 沉穩專業 | `#1E3A5F`（深藍） | `#D4A017`（金） | `#1A1A1A` | `#FAFAF8` |
| 活力年輕 | `#FF5A5F`（珊瑚） | `#2B2D42`（炭） | `#1A1A1A` | `#FFFFFF` |
| 科技現代 | `#0F172A`（深炭） | `#3B82F6`（藍） | `#0F172A` | `#F8FAFC` |
| 高級編輯 | `#2D2A32`（黑紫） | `#C9A87C`（駝） | `#2D2A32` | `#FAF7F2` |
| 自然有機 | `#4A5D3A`（苔綠） | `#E07856`（陶） | `#2D2A32` | `#F5F2E8` |

根據 A3 調性關鍵字挑一組，或從這幾組衍生微調。

**禁止：**
- 超過 3 個主色（3 + 衍生色不算）
- 高飽和彩虹漸層（AI purple/pink gradient）
- 對比度低於 4.5:1

---

## 鐵律 3：間距走 8px base grid

**所有間距用 8 的倍數：**

| Token | px | Tailwind | 用途 |
|:--|:--|:--|:--|
| `space-1` | 4px | `p-1` | 微距（icon 旁） |
| `space-2` | 8px | `p-2` | 緊密 |
| `space-3` | 12px | `p-3` | 標準小 |
| `space-4` | 16px | `p-4` | 標準 |
| `space-6` | 24px | `p-6` | 區塊內 |
| `space-8` | 32px | `p-8` | 卡片 padding |
| `space-12` | 48px | `p-12` | section 間 |
| `space-16` | 64px | `p-16` | 大分隔 |
| `space-24` | 96px | `py-24` | section 垂直間距（桌機） |

### Section 垂直節奏

桌機：section 間 `py-24`（96px）
手機：section 間 `py-16`（64px）

Hero 區更大：桌機 `py-32`（128px），手機 `py-20`（80px）。

### Container 寬度

內容最大寬度：`max-w-2xl`（672px），閱讀型
宣傳／視覺：`max-w-4xl`（896px）
Grid／多欄：`max-w-5xl`（1024px）

**不允許：** 任意奇數間距（13px、17px、25px 之類）。

---

## 組合成 Tailwind 配置

生成 HTML 時把上面的規則注入成 inline `<style>` 或 Tailwind config：

```html
<script src="https://cdn.tailwindcss.com"></script>
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          primary: 'var(--color-primary)',
          cta: 'var(--color-cta)',
        },
        fontFamily: {
          headline: ['var(--font-headline)'],
          body: ['var(--font-body)'],
        },
      },
    },
  };
</script>
```

---

## 最終檢查（每次 fallback 生成後跑）

- [ ] 字體用了剛好兩種（或一種）
- [ ] 主色 + CTA + 中性色，共 3 個主色
- [ ] 所有 padding / margin 都是 8 的倍數
- [ ] 對比度 4.5:1 以上
- [ ] `prefers-reduced-motion` 尊重
- [ ] CTA 按鈕有 `cursor-pointer` + hover transition 200-300ms
- [ ] 響應式斷點：375 / 768 / 1024

任何一項不符合，在 Step 5 的輸出訊息裡附 ⚠️ 提醒。
AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_FALLBACK_DESIGN_RULES_MD_E13A009BBA

# landing-page/references/question-bank.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/references/question-bank.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/references/question-bank.md" <<'AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_QUESTION_BANK_MD_8F2EBC0C3A'
# Question Bank — 引導式問答完整題目

所有問題呈現時遵守這個樣板：

```
<編號>. <問題>

💡 <guardrail，好／壞範例>

🎯 你的答案：_______________

💬 或輸入：
   - skip 跳過（可選題才有這選項）
   - 幫我生 3 個 → AI 根據前面答案代生 3 版本
```

---

## 階段 A：產品定位（4 題，全部必填）

### A1. 你要做哪一種銷售頁？

```
A1. 你要做哪一種銷售頁？

💡 三種選一：
   1. 實體活動／工作坊／講座（有日期、地點、名額）
   2. 線上課程／自學課（無日期，隨時購買）
   3. 數位產品（模板、電子書、工具、訂閱包）

🎯 你的答案（1 / 2 / 3）：___
```

**用途：** 決定 info 區塊的欄位（活動要日期地點名額，線上課要模組數，數位產品要格式/規格）。

### A2. 你的產品屬於什麼產業／主題？

```
A2. 你的產品屬於什麼產業／主題？（中文自由描述）

💡 講清楚產品在做什麼、屬於什麼領域
   ✅ 「Notion 線上課程，教生產力管理」
   ✅ 「AI 寫作工具，幫自媒體寫文案」
   ✅ 「美容 spa，主打放鬆療程」
   ❌ 「很棒的課程」（太模糊）

AI 會自動翻譯成英文關鍵字去餵 UUPM，不用手動翻譯。

🎯 你的答案（中文）：_______________
```

**AI 處理邏輯：** 收到中文答案後，內部翻譯成 3-5 個英文關鍵字當 UUPM query。翻譯結果給使用者看一眼（「我會用 `xxx xxx xxx` 去搜 UUPM，OK 嗎？」），確認後才送。

### A3. 你的品牌調性 3 個關鍵字？

```
A3. 你的品牌調性 3 個關鍵字？

💡 這會輔助 UUPM 挑風格
   範例：
   - 「沉穩、專業、親和」→ 會選 Soft UI / Minimalism
   - 「活潑、年輕、大膽」→ 會選 Neubrutalism / Vibrant
   - 「高級、編輯感、留白」→ 會選 Exaggerated Minimalism

🎯 你的答案（3 個詞，逗號分隔）：_______________
```

### A4. 產品名稱 / slug？

```
A4. 產品名稱 / slug（英數字與連字號，會當資料夾名稱）

💡 格式：小寫英文 + 連字號
   ✅ notion-one-day
   ✅ ai-writing-system
   ❌ Notion 一日班（中文不能當 slug）
   ❌ Product Name With Spaces

🎯 你的答案：_______________
```

---

## 階段 B：內容填入（10 題）

### B1. 一句話說清楚你能帶給受眾的改變？

```
B1. 一句話說清楚你能帶給受眾的改變？（可加成果數字更具體）

💡 重點：不是描述產品，是描述「用了之後人會變怎樣」
   ✅ 「30 天把寫銷售頁從 3 天縮到 3 小時」（改變 + 數字）
   ✅ 「幫創作者把想法從腦袋搬到 IG 不再卡關」（改變 + 對象）
   ❌ 「Notion 一日入門實體班」（只是產品名）
   ❌ 「專業 Notion 教學課程」（形容詞堆疊）

🎯 你的答案：_______________
```

**對應區塊：** Hero title。

### B2. 受眾的痛點？他們深夜睡不著煩的事

```
B2. 你的受眾現在最痛的 2-3 件事？

💡 寫實、具體、可驗證
   ✅ 「想整理 Notion 但每次開了就不知道從哪下手，拖了半年」
   ✅ 「寫 IG 文案寫到凌晨三點，隔天還是沒貼」
   ❌ 「效率不夠好」（太抽象）

🎯 你的答案（2-3 點）：_______________
```

**對應區塊：** Hook section。

### B3. 產品／課程簡介（2-3 段）

```
B3. 用 2-3 段講清楚你的產品是什麼、怎麼運作、有什麼特別

💡 第一段：這是什麼
   第二段：怎麼跟別人不一樣
   第三段：你為什麼能做這個（你的 credibility）

🎯 你的答案：_______________
```

**對應區塊：** About section。

### B4. 學完／買完能具體做到 3-5 件事

```
B4. 使用者用完你的產品後，能具體做到哪 3-5 件事？

💡 動詞開頭、可驗證
   ✅ 「做出第一個可發布的 Notion 模板」
   ✅ 「寫出 5 支可發到 IG 的短影片腳本」
   ❌ 「變得更有效率」（無法驗證）

🎯 你的答案（3-5 點）：_______________
```

**對應區塊：** What you'll learn section。

### B5a. 要不要放學員見證？（Y/N）

```
B5a. 要不要放學員見證／使用者回饋？

💡 有 3 則以上再放、沒有就跳過（比擺假見證好太多）

🎯 你的答案（y / n）：___
```

### B5b.（若 B5a=Y）見證內容

```
B5b. 3-5 則見證，每則包含：姓名 / 角色 / 一段話

💡 好見證講「具體改變」而不是「很棒」
   ✅ 「上完課我把 4 個系統合併成 1 個 Notion，每天省 40 分鐘」— 小明／文字工作者
   ❌ 「老師很厲害，推薦大家上」— 小明

🎯 你的答案（一則一則貼，或 json 格式）：_______________
```

**對應區塊：** Testimonials section（可選）。

### B6. 適合誰？不適合誰？

```
B6. 明確標示：適合誰、不適合誰

💡 標不適合的人反而會提升轉換，讓適合的人感覺更確信
   適合：
   - [對象類型 1]
   - [對象類型 2]
   - [對象類型 3]
   不適合：
   - [類型 1]
   - [類型 2]

🎯 你的答案：_______________
```

**對應區塊：** Audience section。

### B7. 日期／規格／數量資訊

```
B7. 填入這場活動／課程／產品的硬資訊（會用 emoji icon 呈現）

💡 依 A1 的類型不同：
   實體活動：📅 日期時間 / ⏱️ 總時長 / 📍 地點 / 👥 名額 / 💻 攜帶設備
   線上課程：📦 模組數 / ⏱️ 總時長 / 📹 影片型式 / 👥 報名人數 / 🔄 更新政策
   數位產品：📦 格式 / 📄 頁數／檔案數 / 🔄 更新政策 / 💾 檔案大小

🎯 你的答案（label: value 一行一條）：_______________
```

**對應區塊：** Info section。

### B8. 價格方案

```
B8. 價格方案（可多方案：早鳥 / 原價 / VIP）

💡 每個方案包含：
   - 方案名稱（早鳥 / 原價 / VIP）
   - 價格
   - 備註（早鳥截止時間、VIP 加值內容等）

🎯 你的答案：_______________
```

**對應區塊：** Pricing section。

### B9. FAQ（至少 3 題）

```
B9. 列 3-7 則最常被問到的問題 + 回答

💡 問學員最可能猶豫的點：
   - 我真的學得來嗎？（適合度）
   - 跟 OO 有什麼不一樣？（對比）
   - 可以退款嗎？（風險感知）
   - 需要準備什麼？（準備成本）

🎯 你的答案（Q: ... / A: ... 格式）：_______________
```

**對應區塊：** FAQ section。

### B10. 講師／創作者介紹

```
B10. 關於你（或講師），姓名 + 3-5 點經歷 + 照片 URL（可 skip 照片）

💡 經歷選跟這個產品最相關的
   ✅ 賣 Notion 課 → 列 Notion 相關成就（教過幾人、做過什麼公司的系統）
   ❌ 賣 Notion 課 → 列 10 年 Photoshop 經驗（無關）

🎯 你的答案：
   姓名：___
   經歷（3-5 點）：
     - ___
     - ___
     - ___
   照片 URL（可 skip）：___
```

**對應區塊：** Speaker section。

---

## 階段 C：倒數與 CTA（3-4 題）

### C0. 要不要倒數計時？

```
C0. 要不要放倒數計時器？

💡 有真實截止時間再放（否則會廉價）
   ✅ 早鳥價 5/20 23:59 截止
   ✅ 活動 5/25 開始，剩 XX 天
   ❌ 「限時優惠」但沒真的會調價

🎯 你的答案（y / n）：___
```

### C1.（若 C0=Y）倒數結束日期 + 時間

```
C1. 倒數結束的準確時間（ISO 8601 格式）

💡 格式：YYYY-MM-DDTHH:MM:SS+08:00
   範例：2026-04-30T23:59:00+08:00（2026/4/30 晚上 23:59）

🎯 你的答案：_______________
```

### C2.（若 C0=Y）倒數結束後的行為

```
C2. 時間到 0 時，倒數元件怎麼處理？

💡 選一：
   1. hide ， 整個倒數區塊消失
   2. ended-state ， 變成「本次活動已結束」文字
      （頁面還能看、但 CTA 按鈕變灰）

🎯 你的答案（1 / 2）：___
```

### C3. CTA 按鈕文字 + 連結

```
C3. CTA 按鈕上要寫什麼？連去哪裡？

💡 按鈕文字短、動詞開頭、對齊承諾
   ✅ 「立即報名」「加入購物車」「搶早鳥價」
   ✅ 「開始 30 天練習」「免費試看第一課」
   ❌ 「點擊這裡」「更多資訊」

🎯 按鈕文字：___
🎯 連結 URL：___
```

---

## 收集完後的確認

問完所有題目，整理成 `answers.json` 格式的預覽，讓使用者確認後進 Step 2。

如果使用者在任何題目回 `幫我生 3 個`，AI 根據前面已答的問題生 3 個候選，讓使用者挑一個或修改。

如果使用者說「我全部貼一次」、「熟練模式」，跳過 guardrails 展示，直接收整段文案後一次分類到對應區塊。
AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_QUESTION_BANK_MD_8F2EBC0C3A

# landing-page/references/uupm-integration.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/references/uupm-integration.md")"
cat > "{{SYNC_ROOT}}/skills/landing-page/references/uupm-integration.md" <<'AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_UUPM_INTEGRATION_MD_8CE0D8B781'
# UUPM Integration — Cross-Agent Optional Path

This reference adapts the upstream UUPM workflow for Codex, Claude, and AntiGravity. UUPM is optional; the `landing-page` skill must still work by using `fallback-design-rules.md` when UUPM is unavailable, unwanted, or failing.

Source snapshot checked: `source-tool-mini-course` commit `b2cd801`.

## 1. Detection

After the positioning questions, check only non-destructive signals:

```bash
if command -v uipro >/dev/null 2>&1; then
  echo "UUPM_COMMAND_AVAILABLE"
elif [ -d "{{SYNC_ROOT}}/skills/ui-ux-pro-max" ]; then
  echo "UUPM_SHARED_SKILL_AVAILABLE"
else
  echo "UUPM_NOT_AVAILABLE"
fi
```

不要建立來源工具的舊 skills 路徑；Codex、Claude、AntiGravity 都透過各自原生入口讀取 `{{SYNC_ROOT}}/skills/landing-page`。

## 2. When UUPM Is Unavailable

Use a concise note, not an installation prompt:

```text
我目前沒有偵測到可直接使用的 UUPM 設計系統工具。這不影響生成頁面；我會先用內建 fallback 設計規則產生 2-3 個風格方向。之後若你想整合 UUPM，可以另外開一個工具整合任務處理。
```

If the user asks to install UUPM, route that as a separate tool-integration task and verify the current shared package path plus the active Agent adapter before making changes.

## 3. Building A Query

Use the user's A-stage answers:

```text
query = "<industry keywords> <tone keywords> <product type>"
slug = "<user slug>"
```

If the answer is in Chinese, translate internally into 3-5 English search keywords and show the user the search phrase before using it.

Example:

```text
productivity notion online course education calm professional
```

## 4. Calling An Available UUPM Tool

Prefer a documented `uipro` command if present. If the only available integration is a shared `ui-ux-pro-max` skill folder, inspect that skill's current instructions and active Agent adapter before calling any script.

The upstream source-oriented flow expects a design-system Markdown output similar to `design-system/MASTER.md`. In the shared workflow, save or copy the chosen design summary into:

```text
<out>/design-system.md
```

`<out>` is the output folder defined in `SKILL.md` Operating Rules.

## 5. Parse Design-System Markdown

Look for these sections:

- Pattern or layout strategy.
- Colors.
- Typography.
- Effects.
- Anti-patterns.
- Pre-delivery checklist.

If parsing fails or the result lacks colors and typography, switch to fallback mode.

Expected shape:

```markdown
## Pattern
Hero-Centric + Social Proof

## Colors
Primary: #21A4B1
Secondary: #A8D5BA
CTA: #D4AF37
Background: #FFF5F5
Text: #2D3436

## Typography
Headline: Cormorant Garamond
Body: Montserrat

## Effects
Soft shadows, transitions 200-300ms
```

## 6. Convert To CSS Variables

Inject the selected design tokens into the generated page:

```css
:root {
  --color-primary: #21A4B1;
  --color-secondary: #A8D5BA;
  --color-cta: #D4AF37;
  --color-bg: #FFF5F5;
  --color-text: #2D3436;
  --font-headline: "Cormorant Garamond", serif;
  --font-body: "Montserrat", sans-serif;
  --transition-base: 250ms cubic-bezier(0.4, 0, 0.2, 1);
  --shadow-soft: 0 4px 12px rgba(0, 0, 0, 0.06);
  --shadow-hover: 0 8px 24px rgba(0, 0, 0, 0.10);
}
```

Only add external font links when the user accepts external CDN use or when the project already uses those fonts.

## 7. Present Style Options

Offer 2 or 3 style directions. Possible landing-page styles:

| # | Style | Use When |
|:--|:--|:--|
| 1 | Hero-Centric Design | The offer needs strong first-screen impact. |
| 2 | Conversion-Optimized | The page should drive signups or purchases quickly. |
| 3 | Feature-Rich Showcase | The product needs feature explanation. |
| 4 | Minimal & Direct | The audience already understands the offer. |
| 5 | Social Proof-Focused | Testimonials and credibility matter most. |
| 6 | Interactive Product Demo | The product is best understood by seeing it. |
| 7 | Trust & Authority | B2B, professional, or expert positioning. |
| 8 | Storytelling-Driven | A narrative arc sells the transformation. |

For each option, summarize color, type, layout, CTA rhythm, and tradeoff.

## 8. Delivery Checklist

After generating HTML, verify:

- Clickable links and buttons have pointer affordance.
- Hover transitions are 150-300ms where motion is used.
- Text contrast is readable.
- Layout works at 375, 768, 1024, and 1440 px widths when browser verification is available.
- Motion respects `prefers-reduced-motion`.

## 9. Fallback Conditions

Use fallback mode when:

- UUPM is unavailable.
- The user does not want external design tooling.
- UUPM output cannot be parsed.
- Any UUPM script or command fails.
- Browser or shell verification is unavailable.
AGENT_LAZYPACK_LANDING_PAGE_REFERENCES_UUPM_INTEGRATION_MD_8CE0D8B781

# landing-page/scripts/check_page.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/scripts/check_page.py")"
cat > "{{SYNC_ROOT}}/skills/landing-page/scripts/check_page.py" <<'AGENT_LAZYPACK_LANDING_PAGE_SCRIPTS_CHECK_PAGE_PY_675ED38098'
#!/usr/bin/env python3
"""交付前檢查 landing-page 的輸出資料夾；有 ERROR 就以 1 結束。

引導模式：<dir>/index.html、answers.json、design-system.md
CMS 模式：<dir>/cms-html/part-*.html（兩版都做時分成 cms-html/embedded/ 與 cms-html/inline/）、
source-copy.md、layout-plan.md、design-system.md
結束代碼：0 通過、1 有錯誤、2 要求 --render 但這台沒辦法開瀏覽器（未驗證）。
"""

from __future__ import annotations

import argparse
import html as htmllib
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

SECTIONS = ["hero", "hook", "about", "learn", "audience", "info", "pricing", "cta-final", "speaker", "faq"]
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PLACEHOLDER = re.compile(r"\{\{[^{}]*\}\}")
SKIP_PHRASES = ["以下略", "其餘同上", "請自行補上"]
FRAMEWORKS = re.compile(r"tailwind|bootstrap|bulma", re.I)  # 只比對載入的資源網址
IMG_COMMENT = re.compile(r"^\s*\[IMG-[A-Za-z0-9-]+\]\s*\|[^|]+\|[^|]+$")
DEADLINE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d{1,3})?)?(Z|[+-]\d\d:\d\d)$")  # 瀏覽器讀得懂的寫法
MEDIA = {"img", "iframe", "video", "audio", "svg", "picture", "canvas", "object", "embed"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "cite", "code", "data", "del", "dfn", "em", "font", "i", "ins", "kbd", "mark", "q",
          "rp", "rt", "ruby", "s", "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr"}
CTA_CLASSES = {"cta-primary", "cta-compact", "nav-cta"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, str]] = []
        self.ids: list[str] = []
        self.links: list[dict] = []
        self.open_link: dict | None = None
        self.imgs: list[tuple[dict, bool]] = []
        self.texts: list[str] = []
        self.blocks: list[str] = [""]  # 以區塊元素為界的可見文字
        self.attr_texts: list[tuple[str, str, str]] = []  # (來源, 文字, 前面的圖片註解)
        self.assets: list[str] = []
        self.css: list[str] = []
        self.countdowns: dict[str, dict] = {}
        self.sections: dict[str, dict] = {}
        self.scripts: list[str] = []
        self.styles = 0
        self.inline_media = False
        self.last_comment = ""

    def cut(self):
        if self.blocks[-1]:
            self.blocks.append("")

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag not in INLINE:
            self.cut()
        if a.get("id"):
            self.ids.append(a["id"])
            if tag == "section":
                self.sections[a["id"]] = {"body": "", "media": False}
            if a["id"] in ("countdown-big", "countdown-sticky"):
                self.countdowns[a["id"]] = a
        if tag == "a":
            self.open_link = {"href": a.get("href", ""), "classes": set(a.get("class", "").split()), "text": ""}
            self.links.append(self.open_link)
        comment = self.last_comment if IMG_COMMENT.match(self.last_comment) else ""
        if tag == "img":
            self.imgs.append((a, bool(comment)))
        if tag in MEDIA:
            for _, sid in self.stack:
                if sid in self.sections:
                    self.sections[sid]["media"] = True
        for key in ("alt", "title", "aria-label", "placeholder", "value"):
            if a.get(key, "").strip() and (key != "value" or (tag == "input" and a.get("type") in ("button", "submit"))):
                self.attr_texts.append((f"<{tag} {key}>", a[key], comment))
        if tag == "script" and a.get("src"):
            self.assets.append(a["src"])
        if tag == "link" and a.get("href"):
            self.assets.append(a["href"])
        if tag == "style":
            self.styles += 1
        if a.get("style"):
            self.css.append(a["style"])
        if "@media" in a.get("style", ""):
            self.inline_media = True
        if tag != "img":
            self.last_comment = ""
        if tag not in VOID:
            self.stack.append((tag, a.get("id", "")))

    def handle_endtag(self, tag):
        if tag not in INLINE:
            self.cut()
        if tag == "a":
            self.open_link = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_comment(self, data):
        self.last_comment = data.strip()

    def handle_data(self, data):
        tags = [t for t, _ in self.stack]
        if "script" in tags:
            self.scripts.append(data)
            return
        if "style" in tags:
            self.css.append(data)
            return
        if "title" in tags:
            if data.strip():
                self.attr_texts.append(("<title>", data, ""))
            return
        self.blocks[-1] += data
        if not data.strip():
            return
        self.last_comment = ""
        self.texts.append(data.strip())
        if self.open_link is not None:
            self.open_link["text"] += data.strip()
        if not ({"h1", "h2", "h3"} & set(tags)):
            for _, sid in self.stack:
                if sid in self.sections:
                    self.sections[sid]["body"] += data.strip()


def parse(html: str) -> Page:
    page = Page()
    page.feed(html)
    page.close()
    return page


def squash(text: str) -> str:
    return re.sub(r"\s+", "", text)


def read(path: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        errors.append(f"{path.name} 不是 UTF-8 編碼")
    except OSError as exc:
        errors.append(f"讀不到 {path.name}：{exc.strerror}")
    return None


def require_text(root: Path, name: str, errors: list[str]) -> None:
    if not (root / name).is_file():
        errors.append(f"缺 {name}")
        return
    text = read(root / name, errors)
    if text is not None and not text.strip():
        errors.append(f"{name} 內容是空的")


def check_common(name: str, html: str, page: Page, base: Path, root: Path, errors: list[str]) -> None:
    for found in sorted(set(PLACEHOLDER.findall(html))):
        errors.append(f"{name}: 範本佔位符沒填 {found}")
    for attrs, _ in page.imgs:
        src = attrs.get("src", "").strip()
        if not src:
            errors.append(f"{name}: <img> 沒有 src")
        elif re.match(r"^(https?:|//)", src, re.I):
            if not src.isascii():
                errors.append(f"{name}: 圖片網址含非 ASCII 字元 {src}")
        elif not src.lower().startswith("data:"):
            local = unquote(re.split(r"[?#]", src)[0])
            target = (base / local).resolve()
            if Path(local).is_absolute() or re.match(r"^[A-Za-z][\w+.-]*:", local) or not target.is_relative_to(root.resolve()):
                errors.append(f"{name}: 圖片指到輸出資料夾外面，別人打不開 {src}")
            elif not target.is_file():
                errors.append(f"{name}: 找不到本機圖片 {src}")
        if "alt" not in attrs:
            errors.append(f"{name}: <img> 沒有 alt（{src}）")


def load_answers(root: Path, errors: list[str]) -> dict:
    path = root / "answers.json"
    if not path.is_file():
        errors.append("缺 answers.json")
        return {}
    text = read(path, errors)
    if text is None:
        return {}
    try:
        data = json.loads(text)
    except ValueError as exc:
        errors.append(f"answers.json 不是合法 JSON：{exc}")
        return {}
    if not isinstance(data, dict):
        errors.append("answers.json 最外層必須是物件")
        return {}
    missing = [k for k in ("product", "content", "countdown", "cta") if not isinstance(data.get(k), dict)]
    if missing:
        errors.append(f"answers.json 缺區塊：{', '.join(missing)}")
        return {}
    if not isinstance(data["content"].get("hero"), dict):
        errors.append("answers.json: content.hero 必須是物件")
        return {}
    if not isinstance(data["countdown"].get("enabled"), bool):
        errors.append("answers.json: countdown.enabled 必須是 true 或 false")
        return {}
    return data


def check_guided(root: Path, errors: list[str], warnings: list[str]) -> None:
    require_text(root, "design-system.md", errors)
    answers = load_answers(root, errors)
    index = root / "index.html"
    if not index.is_file():
        errors.append("缺 index.html")
        return
    html = read(index, errors)
    if html is None:
        return
    page = parse(html)
    check_common("index.html", html, page, root, root, errors)
    if "countdown.js 內容注入這裡" in html:
        errors.append("index.html: countdown.js 沒有注入（佔位註解還在）")
    for sid in SECTIONS:
        if sid not in page.sections:
            errors.append(f"index.html: 缺必要區塊 #{sid}")
    for sid, info in page.sections.items():
        if not info["body"] and not info["media"]:
            errors.append(f"index.html: 區塊 #{sid} 除了標題沒有內容")
    for dup in sorted({i for i in page.ids if page.ids.count(i) > 1}):
        errors.append(f"index.html: id 重複 {dup}")
    for link in page.links:
        href = link["href"]
        if href.startswith("#") and len(href) > 1 and href[1:] not in page.ids:
            errors.append(f"index.html: 錨點 {href} 沒有對應的 id")
        if link["classes"] & CTA_CLASSES:
            if not href.strip():
                errors.append("index.html: CTA 連結是空的")
            elif href.strip() == "#":
                warnings.append("index.html: CTA 連結仍是 #，按了不會去任何地方")
    if not answers:
        return
    slug = str(answers["product"].get("slug", ""))
    if not SLUG.match(slug):
        errors.append(f"answers.json: slug 必須是小寫英數與連字號，現在是 {slug!r}")
    text = squash("".join(page.texts))
    title, label = answers["content"]["hero"].get("title"), answers["cta"].get("text")
    for key, value in (("content.hero.title", title), ("cta.text", label)):
        if not value:
            errors.append(f"answers.json: {key} 是空的")
        elif squash(str(value)) not in text:
            errors.append(f"index.html: 找不到 {key} 的文字「{value}」")
    href = str(answers["cta"].get("href", ""))
    if not any("cta-primary" in x["classes"] and x["href"] == href and squash(x["text"]) == squash(str(label))
               for x in page.links):
        errors.append(f"index.html: 沒有任何 cta-primary 連結的文字與網址同時符合 answers.json（{label} → {href}）")
    for link in page.links:
        if link["classes"] & CTA_CLASSES and link["href"] != href:
            warnings.append(f"index.html: CTA 網址和 answers.json 不同：{link['href']}")
    if "testimonials" in page.sections and not answers["content"].get("testimonials"):
        errors.append("index.html: 有見證區塊，但 answers.json 沒有任何見證")
    check_countdown(answers["countdown"], page, errors, warnings)


def check_countdown(countdown: dict, page: Page, errors: list[str], warnings: list[str]) -> None:
    if not countdown["enabled"]:
        if page.countdowns:
            errors.append(f"index.html: countdown 沒啟用，但頁面還有 {', '.join(page.countdowns)}")
        return
    if not page.countdowns:
        errors.append("index.html: countdown 已啟用，但頁面沒有倒數元件")
    if not any("getElementById('countdown-big')" in s or 'getElementById("countdown-big")' in s for s in page.scripts):
        errors.append("index.html: countdown 已啟用，但沒有倒數腳本")
    deadline = str(countdown.get("deadline", ""))
    try:
        if not DEADLINE.match(deadline):
            raise ValueError
        parsed = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"answers.json: countdown.deadline 要是含時區的 ISO 8601（YYYY-MM-DDTHH:MM:SS+08:00），現在是 {deadline!r}")
    else:
        if parsed.timestamp() <= datetime.now().timestamp():
            warnings.append(f"倒數截止時間已經過了：{deadline}")
    on_zero = countdown.get("onZero")
    if on_zero not in ("hide", "ended-state"):
        errors.append("answers.json: countdown.onZero 只能是 hide 或 ended-state")
    for element, attrs in page.countdowns.items():
        for name, expected in (("data-deadline", deadline), ("data-onzero", on_zero)):
            if name not in attrs:
                errors.append(f"index.html: #{element} 缺 {name}")
            elif attrs[name] != expected:
                errors.append(f"index.html: #{element} 的 {name} {attrs[name]!r} 和 answers.json 不一致")


def inline_markdown(line: str) -> str:
    kept: list[str] = []

    def keep(match):
        kept.append(match.group(1))
        return f"\x00{len(kept) - 1}\x00"

    line = re.sub(r"\\([!-/:-@\[-`{-~])", keep, line.rstrip().removesuffix("\\"))  # 反斜線跳脫先保護
    line = re.sub(r"!\[[^\]]*\](\([^)]*\)|\[[^\]]*\])", "", line)
    line = re.sub(r"\[([^\]]*)\](\([^)]*\)|\[[^\]]*\])", r"\1", line)
    line = re.sub(r"<((?:https?://|mailto:)[^<>\s]+|[^<>\s@]+@[^<>\s]+)>", r"\1", line)
    line = re.sub(r"</?[A-Za-z][^<>]*>", "", line)
    line = re.sub(r"(\*\*|__|~~|`)", "", line)
    line = re.sub(r"(?<![A-Za-z0-9*])\*(?!\s)([^*]+?)\*(?![A-Za-z0-9*])", r"\1", line)
    line = re.sub(r"(?<!\w)_(?!\s)([^_]+?)_(?!\w)", r"\1", line)
    line = htmllib.unescape(line)
    return re.sub("\x00(\\d+)\x00", lambda m: kept[int(m.group(1))], line).strip()


def source_units(markdown: str) -> list[tuple[str, str]]:
    """原文拆成 (文字, 保留清單編號的寫法)。表格一格一個單位。"""
    rows = re.sub(r"<!--.*?-->", "", markdown, flags=re.S).splitlines()
    delimiter = re.compile(r"^\s*\|?(\s*:?-+:?\s*\|)+(\s*:?-+:?)?\s*$")
    table: set[int] = set()
    for i, row in enumerate(rows):
        if "|" in row and delimiter.match(row) and i and "|" in rows[i - 1]:
            table.add(i - 1)
            j = i + 1
            while j < len(rows) and "|" in rows[j] and rows[j].strip():
                table.add(j)
                j += 1
    units: list[tuple[str, str]] = []
    fenced = False
    for i, raw in enumerate(rows):
        line = raw.strip()
        if re.match(r"^(```|~~~)", line):
            fenced = not fenced
            continue
        if fenced:
            if line:
                units.append((line, line))
            continue
        number = ""
        while True:  # 引用、清單、標題記號可以層層相疊
            found = re.match(r"^(>\s*|[-*+]\s+(\[[ xX]\]\s+)?|\d+[.)]\s+|#{1,6}(\s+|$))", line)
            if not found or re.match(r"^([-*_])(\s*\1){2,}$", line):
                break
            if line[0].isdigit():
                number = found.group(0)
            if line[0] == "#":
                line = re.sub(r"\s+#+$", "", line)
            line = line[found.end():]
        if (not line or re.match(r"^([-*_])(\s*\1){2,}$", line) or re.match(r"^(=+|-+)$", line)
                or delimiter.match(line) and "|" in line or re.match(r"^\[[^\]]+\]:\s*\S+", line)):
            continue
        if i in table or line.startswith("|"):
            cells = re.split(r"(?<!\\)\|", re.sub(r"^\||(?<!\\)\|$", "", line))
        else:
            cells = [line]
        for cell in cells:
            text = inline_markdown(cell.strip())
            if text:
                units.append((text, number + text))
    return units


def match_blocks(blocks: list[str], units: list[tuple[str, str]], allow: set[str]):
    """每段 HTML 區塊必須由完整的原文行組成（可併行、可把一行拆到相鄰區塊）。

    回傳 (原文沒有或多出次數的文字, 沒用到的原文行索引, 順序是否有變)。
    """
    lines = [tuple({squash(u), squash(marked)}) for u, marked in units]
    used = [False] * len(lines)
    extra: list[str] = []
    reordered: list[int] = []
    i, expected = 0, 0

    def attempt(i: int, j: int):
        left, right, b, n = "", "", i, j
        while not (left and left == right):
            if len(left) <= len(right):
                if b >= len(blocks):
                    return None
                left += blocks[b]
                b += 1
            else:
                if n >= len(lines) or used[n]:
                    return None
                options = [v for v in lines[n] if left.startswith(right + v) or (right + v).startswith(left)]
                if not options:
                    return None
                right += max(options, key=len)
                n += 1
            if not (left.startswith(right) or right.startswith(left)):
                return None
        return b, n

    while i < len(blocks):
        order = sorted(range(len(lines)), key=lambda j: (j < expected, j))
        for j in order:
            if used[j]:
                continue
            found = attempt(i, j)
            if found:
                end, stop = found
                for k in range(j, stop):
                    used[k] = True
                if j < expected:
                    reordered.append(j)
                i, expected = end, stop
                break
        else:
            if blocks[i] not in allow:
                extra.append(blocks[i])
            i += 1
    return extra, [k for k, done in enumerate(used) if not done], reordered


def css_strings(css: str) -> list[str]:
    found = []
    for value in re.findall(r"(?<![\w-])content\s*:\s*((?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|[^;}\"'])+)", css):
        for double, single in re.findall(r"\"((?:\\.|[^\"\\])*)\"|'((?:\\.|[^'\\])*)'", value):
            text = re.sub(r"\\([0-9a-fA-F]{1,6})\s?", lambda m: chr(min(int(m.group(1), 16), 0x10FFFF)), double or single)
            if any(c.isalnum() for c in text):
                found.append(re.sub(r"\\(.)", r"\1", text))
    return found


CMS_MODES = ("embedded", "inline")


def list_parts(folder: Path) -> list[Path]:
    return sorted((p for p in folder.glob("part-*.html") if p.is_file()),
                  key=lambda p: [int(n) for n in re.findall(r"\d+", p.stem)])


def linked_html(folder: Path) -> str | None:
    """Look behind a linked folder (following further links, each real folder once).
    Returns why it has to be reported, or None when there is no HTML behind it."""
    seen: set[str] = set()
    failed: list[OSError] = []
    for current, folders, files in os.walk(folder, followlinks=True, onerror=failed.append):
        real = os.path.realpath(current)
        if real in seen:
            folders[:] = []
            continue
        seen.add(real)
        if any(f.lower().endswith((".html", ".htm")) and not f.startswith(".") for f in files):
            return "裡面有 HTML，這些檔案查不到：改放實體資料夾"
    return "裡面有讀不到的資料夾，沒辦法確認有沒有 HTML" if failed else None


def cms_sets(root: Path, args, errors: list[str], warnings: list[str]) -> list[tuple[str, list[Path]]]:
    """Which parts to check as which output mode. One mode: cms-html/part-*.html. Both: one subfolder per mode.
    Every HTML file under cms-html/ has to belong to a set, so nothing gets pasted without having been read."""
    top = root / "cms-html"
    split = [m for m in CMS_MODES if (top / m).is_dir()]
    wanted = list(CMS_MODES) if args.cms_mode == "both" else [args.cms_mode]
    if split:
        folders = {m: top / m for m in CMS_MODES}
    elif args.cms_mode == "both":
        errors.append("兩版都要查時，分段要分開放在 cms-html/embedded/ 與 cms-html/inline/")
        return []
    else:
        folders = {args.cms_mode: top}
    covered = {p for m in split for p in list_parts(top / m)} if split else set(list_parts(top))
    for page in sorted([top, *top.rglob("*")]):
        if page.is_symlink() and page.is_dir():   # parts are never read through a link, so HTML behind one is unchecked
            reason = linked_html(page)
            if reason:
                errors.append(f"{page.relative_to(root).as_posix()} 是連到別處的資料夾，{reason}")
        elif page.is_file() and page.suffix.lower() in (".html", ".htm") and not page.name.startswith(".") \
                and page not in covered:
            errors.append(f"cms-html/{page.relative_to(top).as_posix()} 不在檢查範圍：分段要叫 part-NN.html"
                          "（兩版時放在 embedded/ 或 inline/），預覽頁放到 cms-html/ 外面")
    for other in split:
        if other not in wanted and list_parts(top / other):
            if args.partial:
                warnings.append(f"cms-html/{other}/ 也有分段，這次沒有查")
            else:
                errors.append(f"cms-html/{other}/ 也有分段：兩版都做了，交付前用 --cms-mode both")
    sets = []
    for mode in wanted:
        parts = list_parts(folders[mode])
        if parts:
            sets.append((mode, parts))
        else:
            errors.append(f"{folders[mode].relative_to(root).as_posix()}/ 沒有任何 part-*.html")
    return sets


def check_cms(root: Path, args, errors: list[str], warnings: list[str]) -> None:
    if args.cms_mode is None:
        errors.append("CMS 模式要指定 --cms-mode embedded、inline 或 both")
        return
    for name in ("source-copy.md", "layout-plan.md", "design-system.md"):
        require_text(root, name, errors)
    sets = cms_sets(root, args, errors, warnings)
    for mode, parts in sets:
        found: list[str] = []
        notes: list[str] = []
        check_parts(root, mode, parts, args, found, notes)
        label = f"[{mode}] " if args.cms_mode == "both" else ""
        errors.extend(label + item for item in found)
        warnings.extend(label + item for item in notes)


def check_parts(root: Path, mode: str, parts: list[Path], args, errors: list[str], warnings: list[str]) -> None:
    source = (read(root / "source-copy.md", errors) or "") if (root / "source-copy.md").is_file() else ""
    units = source_units(source)
    allow = {squash(a) for a in args.allow}
    whole = allow | {squash(v) for unit in units for v in unit}
    blocks: list[str] = []
    styles = 0
    for part in parts:
        html = read(part, errors)
        if html is None:
            continue
        page = parse(html)
        check_common(part.name, html, page, part.parent, root, errors)
        styles += page.styles
        own = [squash(b) for b in page.blocks if squash(b)]
        blocks.extend(own)
        if not own and not page.imgs:
            errors.append(f"{part.name}: 沒有任何文案或圖片，是空的")
        css = "\n".join(page.css)
        assets = page.assets + re.findall(r"@import\s+(?:url\()?\s*[\"']?([^\"')\s;]+)", css)
        if any(FRAMEWORKS.search(url) for url in assets):
            errors.append(f"{part.name}: CMS 模式不可以用 CSS framework")
        if "```" in html:
            errors.append(f"{part.name}: HTML 裡有 Markdown code fence")
        for phrase in SKIP_PHRASES:
            if phrase in html and phrase not in source:
                errors.append(f"{part.name}: 出現省略字樣「{phrase}」")
        for attrs, commented in page.imgs:
            if not commented:
                errors.append(f"{part.name}: 圖片前缺 <!-- [IMG-Name] | ratio | role --> 註解（{attrs.get('src', '')}）")
        hidden = page.attr_texts + [("CSS content", s, "") for s in css_strings(css)]
        for where, value, comment in hidden:
            ok = set(whole)
            if comment:  # alt 可以照圖片註解寫：名稱、角色，或「<名稱> visual」
                name, _, role = [c.strip() for c in comment.split("|", 2)]
                short = name.strip("[]").removeprefix("IMG-")
                ok |= {squash(x) for x in (role, name, name.strip("[]"), f"{short} visual")}
            if squash(value) and squash(value) not in ok:
                errors.append(f"{part.name}: {where} 有原文沒有的文字：「{value.strip()[:60]}」")
        if mode == "inline" and (page.styles or page.inline_media):
            errors.append(f"{part.name}: inline 模式不可以有 <style> 或 @media")
    if mode == "embedded" and not styles:
        errors.append("embedded 模式找不到任何 <style>")
    if not units:
        errors.append("source-copy.md 沒有可比對的文案")
        return
    extra, unused, reordered = match_blocks(blocks, units, allow)
    for block in extra:
        errors.append(f"HTML 有原文沒有的文字，或出現次數比原文多：「{block[:60]}」（使用者確認要加的用 --allow）")
    if args.partial:
        warnings.append("--partial：只查了多寫的文字，沒有查原文是否全部放進來")
        return
    for k in unused:
        errors.append(f"原文遺漏或被改寫：「{units[k][0][:60]}」")
    for k in reordered:
        warnings.append(f"順序和原文不同（要使用者同意）：「{units[k][0][:40]}」")


MEASURE = """() => {
  const vw = document.documentElement.clientWidth, bad = [];
  const scroller = el => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
    if (['auto','scroll'].includes(getComputedStyle(p).overflowX)) return true; } return false; };
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT','STYLE'].includes(el.tagName)) continue;
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || cs.visibility === 'hidden') continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const range = document.createRange(); range.selectNodeContents(el);
    const right = own ? Math.max(r.right, range.getBoundingClientRect().right) : r.right;
    const clipped = own && ['hidden','clip'].includes(cs.overflowX) && el.scrollWidth > el.clientWidth + 1;
    if (((right > vw + 1 || r.left < -1) && !scroller(el)) || clipped)
      bad.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + '「' + el.textContent.trim().slice(0, 24) + '」');
  }
  const size = s => { const e = document.querySelector(s); return e ? parseFloat(getComputedStyle(e).fontSize) : 0; };
  const family = getComputedStyle(document.body).fontFamily.split(',')[0].trim();
  return { bad: bad.slice(0, 8), overflow: document.documentElement.scrollWidth - vw,
    h1: size('h1'), body: size('body'), text: document.body.innerText.trim().length,
    broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.getAttribute('src')),
    family, fontOk: document.fonts.check('16px ' + family, '測A') &&
      [...document.fonts].some(f => f.family.replace(/"/g, '') === family.replace(/"/g, '') && f.status === 'loaded') };
}"""


def render(files: list[Path], shots: Path, errors: list[str], warnings: list[str]) -> bool:
    """用本機瀏覽器開頁面、量版面並截圖。回傳 False 代表沒辦法驗證。"""
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("UNVERIFIED 沒有 Python playwright；改用 python-tools-python 執行本腳本")
        return False
    try:
        shots.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"UNVERIFIED --shots 不能當資料夾：{shots}（{exc.strerror}）")
        return False
    with sync_playwright() as p:
        try:
            try:
                browser = p.chromium.launch(channel="chrome")
            except Error:
                browser = p.chromium.launch()
        except Error as exc:
            print(f"UNVERIFIED 開不了瀏覽器：{str(exc).splitlines()[0]}")
            return False
        for path in files:
            for label, width, height in (("desktop", 1280, 800), ("mobile", 375, 812)):
                tab = browser.new_page(viewport={"width": width, "height": height})
                try:
                    crashes: list[str] = []
                    tab.on("pageerror", lambda e: crashes.append(str(e)))
                    tab.goto(path.resolve().as_uri(), wait_until="load", timeout=30000)
                    try:
                        tab.wait_for_load_state("networkidle", timeout=10000)
                    except Error:
                        warnings.append(f"{path.name} {label}: 網路資源 10 秒內沒有載完")
                    tab.evaluate("document.fonts.ready.then(() => true)")
                    m = tab.evaluate(MEASURE)
                    shot = shots / f"{path.stem}-{label}.png"
                    tab.screenshot(path=str(shot), full_page=True)
                    print(f"SHOT {shot}")
                except (Error, OSError) as exc:
                    errors.append(f"{path.name} {label}: 開頁失敗 {str(exc).splitlines()[0]}")
                    continue
                finally:
                    tab.close()
                where = f"{path.name} {label}({width}px)"
                errors.extend(f"{where}: 頁面腳本錯誤 {c}" for c in crashes)
                if not m["text"]:
                    errors.append(f"{where}: 畫面是空的")
                if m["overflow"] > 1 or m["bad"]:
                    errors.append(f"{where}: 內容超出畫面 {m['overflow']}px {' '.join(m['bad'])}")
                if m["h1"] and m["h1"] <= m["body"]:
                    errors.append(f"{where}: h1 字級 {m['h1']}px 沒有大於內文，標題樣式被蓋掉")
                errors.extend(f"{where}: 圖片載不出來 {src}" for src in m["broken"])
                if not m["fontOk"]:
                    warnings.append(f"{where}: 指定字型 {m['family']} 沒有以網頁字型載入，截圖可能是替代字型")
        browser.close()
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="輸出資料夾（含 index.html 或 cms-html/）")
    parser.add_argument("--mode", choices=["auto", "guided", "cms"], default="auto")
    parser.add_argument("--cms-mode", choices=["embedded", "inline", "both"],
                        help="CMS 輸出模式；兩版都做用 both（分段分在 cms-html/embedded/ 與 inline/）")
    parser.add_argument("--partial", action="store_true", help="CMS 分段還沒做完：不要求原文全部出現")
    parser.add_argument("--allow", action="append", default=[], help="使用者確認可以加的原文以外文字，可重複")
    parser.add_argument("--render", action="store_true", help="用本機瀏覽器量桌面與手機版面並截圖（只限引導模式）")
    parser.add_argument("--shots", type=Path, help="截圖資料夾；預設是系統暫存資料夾")
    args = parser.parse_args(argv)
    root = args.folder
    if not root.is_dir():
        print(f"ERROR 找不到資料夾 {root}")
        return 1
    mode = args.mode
    if mode == "auto":
        mode = "cms" if (root / "cms-html").is_dir() else "guided"
    errors: list[str] = []
    warnings: list[str] = []
    verified = True
    if mode == "guided":
        check_guided(root, errors, warnings)
        if args.render and (root / "index.html").is_file():
            shots = args.shots or Path(tempfile.mkdtemp(prefix="landing-page-shots-"))
            verified = render([root / "index.html"], shots, errors, warnings)
    else:
        check_cms(root, args, errors, warnings)
        if args.render:
            print("UNVERIFIED CMS 分段不是完整頁面，請貼進 CMS 預覽確認版面")
            verified = False
    for item in warnings:
        print(f"WARN {item}")
    for item in errors:
        print(f"ERROR {item}")
    print(f"{mode}: errors={len(errors)} warnings={len(warnings)}")
    if errors:
        return 1
    return 0 if verified else 2


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_LANDING_PAGE_SCRIPTS_CHECK_PAGE_PY_675ED38098

# landing-page/templates/base.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/templates/base.html")"
cat > "{{SYNC_ROOT}}/skills/landing-page/templates/base.html" <<'AGENT_LAZYPACK_LANDING_PAGE_TEMPLATES_BASE_HTML_690B81FAD8'
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{title}}</title>
  <meta name="description" content="{{hero.subtitle}}">

  <!-- Tailwind CDN -->
  <script src="https://cdn.tailwindcss.com"></script>

  <!-- Google Fonts — 由產生時依 design system 決定 -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{{fonts.googleFontsUrl}}" rel="stylesheet">

  <style>
    :root {
      --color-primary: {{colors.primary}};
      --color-cta: {{colors.cta}};
      --color-text: {{colors.text}};
      --color-bg: {{colors.bg}};
      --color-muted: {{colors.muted}};
      --color-border: {{colors.border}};
      --font-headline: {{fonts.headline}};
      --font-body: {{fonts.body}};
      --transition: 250ms cubic-bezier(0.4, 0, 0.2, 1);
      --shadow-soft: 0 4px 12px rgba(0, 0, 0, 0.06);
      --shadow-hover: 0 8px 24px rgba(0, 0, 0, 0.10);
    }

    /* Tailwind CDN 的 preflight 會在這個 style 之後注入並把標題字級歸零，
       所以元素樣式一律加父層選擇器提高優先序。 */
    html { scroll-behavior: smooth; }
    html body {
      font-family: var(--font-body);
      color: var(--color-text);
      background: var(--color-bg);
      line-height: 1.7;
    }

    body h1, body h2, body h3 { font-family: var(--font-headline); font-weight: 700; line-height: 1.25; overflow-wrap: anywhere; text-wrap: balance; }
    body h1 { font-size: clamp(2rem, 5vw, 3.5rem); margin-bottom: 1rem; }
    body h2 { font-size: clamp(1.5rem, 3.5vw, 2.25rem); margin-bottom: 1rem; }
    body h3 { font-size: 1.25rem; margin-bottom: 0.75rem; }
    #hero p { margin-bottom: 2rem; }
    #learn ul, #audience ul, #speaker ul { list-style: disc; padding-left: 1.25rem; }
    section[id], #top { scroll-margin-top: 7rem; }

    .site-nav {
      position: sticky; top: 0; z-index: 40;
      background: var(--color-bg);
      border-bottom: 1px solid var(--color-border);
    }
    .nav-inner {
      max-width: 1024px; margin: 0 auto; padding: 0.75rem 1.5rem;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.5rem 1.5rem;
    }
    .nav-brand { font-weight: 700; color: var(--color-text); text-decoration: none; }
    .site-nav .nav-links { display: flex; flex-wrap: wrap; gap: 1.25rem; font-size: 0.95rem; }
    .nav-links a { color: var(--color-text); text-decoration: none; }
    .nav-cta {
      background: var(--color-cta); color: #fff; padding: 0.4rem 1rem;
      border-radius: 6px; font-weight: 600; text-decoration: none; white-space: nowrap;
    }
    @media (max-width: 767px) {
      .site-nav .nav-links { order: 3; width: 100%; flex-wrap: nowrap; overflow-x: auto; white-space: nowrap; gap: 1rem; }
    }
    body:has(#countdown-sticky) { padding-bottom: 5rem; }
    a.cta-ended { background: #9a9a9a !important; cursor: default; pointer-events: none; box-shadow: none; transform: none; }

    .container-tight { max-width: 672px; margin: 0 auto; padding: 0 1.5rem; }
    .container-wide { max-width: 896px; margin: 0 auto; padding: 0 1.5rem; }
    section { padding: 4rem 0; }
    @media (min-width: 768px) { section { padding: 6rem 0; } }
    #hero { padding: 5rem 0 4rem; }
    @media (min-width: 768px) { #hero { padding: 8rem 0 6rem; } }

    .cta-primary {
      display: inline-block;
      background: var(--color-cta);
      color: #fff;
      padding: 1rem 2rem;
      border-radius: 8px;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      transition: all var(--transition);
      box-shadow: var(--shadow-soft);
    }
    .cta-primary:hover { transform: translateY(-2px); box-shadow: var(--shadow-hover); }
    .cta-primary:focus-visible { outline: 3px solid var(--color-primary); outline-offset: 3px; }

    /* Hero 大型倒數 */
    #countdown-big {
      display: flex;
      gap: 12px;
      justify-content: center;
      margin: 2rem 0;
      font-variant-numeric: tabular-nums;
    }
    #countdown-big .unit {
      background: rgba(0, 0, 0, 0.04);
      border: 1px solid var(--color-border);
      padding: 12px 16px;
      border-radius: 8px;
      min-width: 72px;
      text-align: center;
    }
    #countdown-big .num { font-size: 2rem; font-weight: 700; color: var(--color-primary); }
    #countdown-big .label { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 2px; color: var(--color-muted); }

    /* 底部 sticky */
    #countdown-sticky {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: var(--color-text);
      color: #fff;
      padding: 0.75rem 1.5rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 1rem;
      z-index: 50;
      transform: translateY(100%);
      transition: transform var(--transition);
      box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);
    }
    #countdown-sticky.visible { transform: translateY(0); }
    #countdown-sticky .cta-compact {
      background: var(--color-cta);
      color: #fff;
      padding: 0.5rem 1.25rem;
      border-radius: 6px;
      font-weight: 600;
      text-decoration: none;
      white-space: nowrap;
      cursor: pointer;
      transition: opacity var(--transition);
    }
    #countdown-sticky .cta-compact:hover { opacity: 0.9; }
    @media (max-width: 640px) {
      #countdown-sticky { padding: 0.5rem 1rem; font-size: 0.85rem; }
      #countdown-sticky .cta-compact { padding: 0.4rem 0.9rem; font-size: 0.85rem; }
    }

    /* 其他 section */
    #hook p, #about p { font-size: 1.1rem; margin-bottom: 1rem; }
    .info-item { display: flex; gap: 0.75rem; padding: 0.75rem 0; border-bottom: 1px solid var(--color-border); }
    .info-item:last-child { border-bottom: none; }
    .info-label { font-weight: 600; min-width: 140px; }

    .pricing-card {
      background: #fff;
      border: 1px solid var(--color-border);
      border-radius: 12px;
      padding: 2rem;
      box-shadow: var(--shadow-soft);
      transition: all var(--transition);
    }
    .pricing-card.highlighted {
      border: 2px solid var(--color-cta);
      transform: scale(1.02);
    }
    .pricing-price { font-size: 2rem; font-weight: 700; color: var(--color-primary); }

    .testimonial {
      background: #fff;
      border-radius: 12px;
      padding: 1.5rem;
      box-shadow: var(--shadow-soft);
    }
    .testimonial .quote { font-style: italic; margin-bottom: 1rem; }
    .testimonial .author { font-size: 0.9rem; color: var(--color-muted); }

    .faq-item {
      border-bottom: 1px solid var(--color-border);
      padding: 1rem 0;
    }
    .faq-item summary {
      cursor: pointer;
      font-weight: 600;
      padding: 0.5rem 0;
      list-style: none;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .faq-item summary::after {
      content: "+";
      font-size: 1.5rem;
      transition: transform var(--transition);
    }
    .faq-item[open] summary::after { transform: rotate(45deg); }
    .faq-item p { padding: 0.75rem 0; color: var(--color-muted); }

    .speaker-card { display: flex; gap: 1.5rem; align-items: flex-start; }
    .speaker-photo {
      width: 120px; height: 120px;
      border-radius: 50%;
      object-fit: cover;
      flex-shrink: 0;
    }
    @media (max-width: 640px) {
      .speaker-card { flex-direction: column; align-items: center; text-align: center; }
    }

    @media (prefers-reduced-motion: reduce) {
      * { transition: none !important; animation: none !important; }
    }
  </style>
</head>
<body>

  <!-- ===== Nav（必要、sticky top） -->
  <nav class="site-nav" id="siteNav">
    <div class="nav-inner">
      <a class="nav-brand" href="#top">{{nav.brandText}}</a>
      <ul class="nav-links">
        <li><a href="#about">{{nav.linkAbout}}</a></li>
        <li><a href="#learn">{{nav.linkLearn}}</a></li>
        <li><a href="#audience">{{nav.linkAudience}}</a></li>
        <li><a href="#pricing">{{nav.linkPricing}}</a></li>
        <li><a href="#speaker">{{nav.linkSpeaker}}</a></li>
        <li><a href="#faq">{{nav.linkFaq}}</a></li>
      </ul>
      <a class="nav-cta" href="{{cta.href}}">{{nav.ctaShort}}</a>
    </div>
  </nav>

  <a id="top"></a>

  <!-- 1. Hero（必要） -->
  <section id="hero">
    <div class="container-tight text-center">
      <h1>{{hero.title}}</h1>
      <p class="text-xl text-gray-600" style="color: var(--color-muted);">{{hero.subtitle}}</p>

      <!-- {{COUNTDOWN_BIG_START}} 只在 countdown.enabled 時保留 -->
      <div id="countdown-big" data-deadline="{{countdown.deadline}}" data-onzero="{{countdown.onZero}}">
        <div class="unit"><div class="num" data-unit="days">00</div><div class="label">天</div></div>
        <div class="unit"><div class="num" data-unit="hours">00</div><div class="label">時</div></div>
        <div class="unit"><div class="num" data-unit="mins">00</div><div class="label">分</div></div>
        <div class="unit"><div class="num" data-unit="secs">00</div><div class="label">秒</div></div>
      </div>
      <!-- {{COUNTDOWN_BIG_END}} -->

      <a class="cta-primary" href="{{cta.href}}">{{cta.text}}</a>
    </div>
  </section>

  <!-- 2. Hook（必要） -->
  <section id="hook">
    <div class="container-tight">
      <h2>{{hook.heading}}</h2>
      {{hook.paragraphs}}
    </div>
  </section>

  <!-- 3. About（必要） -->
  <section id="about">
    <div class="container-tight">
      <h2>{{about.heading}}</h2>
      {{about.paragraphs}}
    </div>
  </section>

  <!-- 4. What you'll learn（必要） -->
  <section id="learn">
    <div class="container-tight">
      <h2>{{learn.heading}}</h2>
      <ul class="space-y-3 text-lg">
        {{learn.items}}
      </ul>
    </div>
  </section>

  <!-- {{TESTIMONIALS_START}} 只在 testimonials 有內容時保留 -->
  <!-- 5. Testimonials（可選） -->
  <section id="testimonials">
    <div class="container-wide">
      <h2 class="text-center">{{testimonials.heading}}</h2>
      <div class="grid md:grid-cols-2 gap-6 mt-8">
        {{testimonials.items}}
      </div>
    </div>
  </section>
  <!-- {{TESTIMONIALS_END}} -->

  <!-- 6. Audience（必要） -->
  <section id="audience">
    <div class="container-tight">
      <h2>{{audience.heading}}</h2>
      <div class="grid md:grid-cols-2 gap-6 mt-6">
        <div>
          <h3>✓ 適合你，如果…</h3>
          <ul class="space-y-2">{{audience.fit}}</ul>
        </div>
        <div>
          <h3>✗ 不適合你，如果…</h3>
          <ul class="space-y-2" style="color: var(--color-muted);">{{audience.unfit}}</ul>
        </div>
      </div>
    </div>
  </section>

  <!-- 7. Info（必要） -->
  <section id="info">
    <div class="container-tight">
      <h2>{{info.heading}}</h2>
      <div class="mt-6">
        {{info.items}}
      </div>
    </div>
  </section>

  <!-- 8. Pricing（必要） -->
  <section id="pricing">
    <div class="container-wide">
      <h2 class="text-center">{{pricing.heading}}</h2>
      <div class="grid md:grid-cols-{{pricing.columnCount}} gap-6 mt-8">
        {{pricing.cards}}
      </div>
    </div>
  </section>

  <!-- 9. Final CTA（必要） -->
  <section id="cta-final">
    <div class="container-tight text-center">
      <h2>{{finalCta.heading}}</h2>
      <p class="text-lg mb-6" style="color: var(--color-muted);">{{finalCta.body}}</p>
      <a class="cta-primary" href="{{cta.href}}">{{cta.text}}</a>
    </div>
  </section>

  <!-- 10. Speaker（必要） -->
  <section id="speaker">
    <div class="container-tight">
      <h2>{{speaker.heading}}</h2>
      <div class="speaker-card mt-6">
        {{#if speaker.photo}}
          <img src="{{speaker.photo}}" alt="{{speaker.name}}" class="speaker-photo">
        {{/if}}
        <div>
          <h3>{{speaker.name}}</h3>
          <ul class="space-y-1">{{speaker.bioItems}}</ul>
        </div>
      </div>
    </div>
  </section>

  <!-- 11. FAQ（必要） -->
  <section id="faq">
    <div class="container-tight">
      <h2>{{faq.heading}}</h2>
      <div class="mt-6">
        {{faq.items}}
      </div>
    </div>
  </section>

  <!-- {{COUNTDOWN_STICKY_START}} 只在 countdown.enabled 時保留 -->
  <div id="countdown-sticky" data-deadline="{{countdown.deadline}}" data-onzero="{{countdown.onZero}}">
    <span>倒數 <strong class="time"></strong></span>
    <a class="cta-compact" href="{{cta.href}}">{{cta.text}} →</a>
  </div>
  <!-- {{COUNTDOWN_STICKY_END}} -->

  <!-- {{COUNTDOWN_JS_START}} 只在 countdown.enabled 時保留 -->
  <script>/* countdown.js 內容注入這裡 */</script>
  <!-- {{COUNTDOWN_JS_END}} -->

</body>
</html>
AGENT_LAZYPACK_LANDING_PAGE_TEMPLATES_BASE_HTML_690B81FAD8

# landing-page/templates/countdown.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/templates/countdown.js")"
cat > "{{SYNC_ROOT}}/skills/landing-page/templates/countdown.js" <<'AGENT_LAZYPACK_LANDING_PAGE_TEMPLATES_COUNTDOWN_JS_E64F359D7F'
(function () {
  'use strict';

  var bigEl = document.getElementById('countdown-big');
  var stickyEl = document.getElementById('countdown-sticky');
  var heroEl = document.getElementById('hero');

  if (!bigEl && !stickyEl) return;

  var deadlineStr = (bigEl || stickyEl).getAttribute('data-deadline');
  var onZero = (bigEl || stickyEl).getAttribute('data-onzero') || 'ended-state';
  var deadline = new Date(deadlineStr).getTime();

  if (isNaN(deadline)) {
    console.warn('[countdown] invalid deadline:', deadlineStr);
    return;
  }

  function pad(n) {
    return String(n).padStart(2, '0');
  }

  function tick() {
    var now = Date.now();
    var diff = deadline - now;

    if (diff <= 0) {
      handleZero();
      return false;
    }

    var days = Math.floor(diff / 86400000);
    var hours = Math.floor((diff % 86400000) / 3600000);
    var mins = Math.floor((diff % 3600000) / 60000);
    var secs = Math.floor((diff % 60000) / 1000);

    if (bigEl) {
      var units = { days: days, hours: hours, mins: mins, secs: secs };
      bigEl.querySelectorAll('[data-unit]').forEach(function (el) {
        el.textContent = pad(units[el.dataset.unit] || 0);
      });
    }

    if (stickyEl) {
      var timeEl = stickyEl.querySelector('.time');
      if (timeEl) {
        timeEl.textContent = days + '天 ' + pad(hours) + ':' + pad(mins) + ':' + pad(secs);
      }
    }

    return true;
  }

  function handleZero() {
    if (onZero === 'hide') {
      if (bigEl) bigEl.remove();
      if (stickyEl) stickyEl.remove();
    } else {
      var msg = '<div style="text-align:center;opacity:0.6;padding:1rem;">本次活動已結束</div>';
      if (bigEl) bigEl.innerHTML = msg;
      if (stickyEl) {
        stickyEl.innerHTML = '<span style="width:100%;text-align:center;">本次活動已結束</span>';
        stickyEl.classList.add('visible');
      }
      disableCtas();
    }
  }

  // 結束狀態：報名按鈕變灰且不能再點
  function disableCtas() {
    document.querySelectorAll('a.cta-primary, a.nav-cta, a.cta-compact').forEach(function (a) {
      a.removeAttribute('href');
      a.setAttribute('aria-disabled', 'true');
      a.classList.add('cta-ended');
    });
  }

  // 滾動偵測：滾過 Hero 才顯示 sticky（已過期就不用偵測，保持結束訊息）
  if (heroEl && stickyEl && deadline > Date.now()) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        stickyEl.classList.toggle('visible', !entry.isIntersecting);
      });
    }, { threshold: 0 });
    observer.observe(heroEl);
  }

  // 啟動
  if (tick()) {
    var interval = setInterval(function () {
      if (!tick()) clearInterval(interval);
    }, 1000);
  }
})();
AGENT_LAZYPACK_LANDING_PAGE_TEMPLATES_COUNTDOWN_JS_E64F359D7F

# landing-page/tests/test_check_page.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/landing-page/tests/test_check_page.py")"
cat > "{{SYNC_ROOT}}/skills/landing-page/tests/test_check_page.py" <<'AGENT_LAZYPACK_LANDING_PAGE_TESTS_TEST_CHECK_PAGE_PY_20F76AB36D'
"""check_page.py 與範本、countdown.js 的測試：python3 -B -m unittest discover -s tests"""

import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_page", ROOT / "scripts" / "check_page.py")
check_page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_page)

ANSWERS = {
    "product": {"slug": "demo-page"},
    "content": {"hero": {"title": "三十天寫完一頁"}, "testimonials": []},
    "countdown": {"enabled": False},
    "cta": {"text": "立即報名", "href": "https://example.com"},
}


def page_html(extra=""):
    body = "".join(
        f'<section id="{s}"><h2>{s}</h2><p>內容</p></section>' for s in check_page.SECTIONS if s != "hero"
    )
    return (
        '<!DOCTYPE html><html><body><a href="#faq">FAQ</a>'
        '<section id="hero"><h1>三十天寫完一頁</h1>'
        '<a class="cta-primary" href="https://example.com">立即報名</a></section>'
        f"{body}{extra}</body></html>"
    )


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_page.main([str(a) for a in args])
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class Guided(Base):
    def build(self, html=None, answers=None):
        self.put("index.html", html or page_html())
        self.put("answers.json", json.dumps(answers or ANSWERS, ensure_ascii=False))
        self.put("design-system.md", "fallback")

    def assert_fails(self, needle):
        code, out = run(self.dir)
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def test_good_page_passes(self):
        self.build()
        self.assertEqual(run(self.dir)[0], 0, run(self.dir)[1])

    def test_unfilled_template_fails(self):
        self.build((ROOT / "templates" / "base.html").read_text(encoding="utf-8"))
        self.assert_fails("佔位符沒填 {{title}}")
        self.assert_fails("countdown.js 沒有注入")

    def test_missing_files_fail(self):
        self.assert_fails("缺 index.html")
        self.assert_fails("缺 answers.json")

    def test_broken_anchor_image_and_empty_section(self):
        self.build(page_html('<a href="#nope">x</a><img src="a.png" alt="a"><section id="x"><h2>x</h2></section>'))
        self.assert_fails("錨點 #nope")
        self.assert_fails("找不到本機圖片 a.png")
        self.assert_fails("#x 除了標題沒有內容")

    def test_invented_testimonials(self):
        self.build(page_html('<section id="testimonials"><p>很棒</p></section>'))
        self.assert_fails("沒有任何見證")

    def test_countdown_needs_timezone_and_script(self):
        answers = dict(ANSWERS, countdown={"enabled": True, "deadline": "2030-01-01T00:00:00", "onZero": "x"})
        self.build(answers=answers)
        for needle in ("沒有倒數元件", "沒有倒數腳本", "含時區", "onZero"):
            self.assert_fails(needle)


def filled_template(deadline="2999-01-01T00:00:00+08:00"):
    html = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{#if speaker\.photo\}\}.*?\{\{/if\}\}", "", html, flags=re.S)
    html = re.sub(r"[ \t]*<!-- \{\{TESTIMONIALS_START\}\}.*?\{\{TESTIMONIALS_END\}\} -->", "", html, flags=re.S)
    html = re.sub(r"<!-- \{\{COUNTDOWN_\w+\}\}.*?-->", "", html)
    html = html.replace("/* countdown.js 內容注入這裡 */", (ROOT / "templates" / "countdown.js").read_text(encoding="utf-8"))
    values = {"hero.title": "三十天寫完一頁", "cta.text": "立即報名", "cta.href": "https://example.com",
              "countdown.deadline": deadline, "countdown.onZero": "ended-state"}
    return re.sub(r"\{\{([^{}]*)\}\}", lambda m: values.get(m.group(1), "<li>內容</li>" if re.search(
        r"items|Items|fit|cards|paragraphs", m.group(1)) else "內容"), html)


class Filled(Base):
    DEADLINE = "2999-01-01T00:00:00+08:00"

    def build(self, html, deadline=DEADLINE, **changes):
        answers = dict(ANSWERS, countdown={"enabled": True, "deadline": deadline, "onZero": "ended-state"}, **changes)
        self.put("index.html", html)
        self.put("answers.json", json.dumps(answers, ensure_ascii=False))
        self.put("design-system.md", "d")

    def assert_fails(self, needle, *args):
        code, out = run(self.dir, *args)
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def test_filled_template_with_countdown_passes(self):
        self.build(filled_template())
        code, out = run(self.dir)
        self.assertEqual(code, 0, out)

    def test_countdown_attributes(self):
        good = filled_template()
        for html, needle in (
            (re.sub(r' data-deadline="[^"]*"', "", good), "缺 data-deadline"),
            (re.sub(r' data-onzero="[^"]*"', "", good), "缺 data-onzero"),
            (re.sub(r'data-deadline="[^"]*"', "data-deadline='2000-01-01T00:00:00+08:00'", good), "不一致"),
            (good.replace('data-onzero="ended-state"', 'data-onzero="hide"'), "不一致"),
        ):
            self.build(html)
            self.assert_fails(needle)
        self.build(filled_template("2030-01-01T00+08:00"), "2030-01-01T00+08:00")
        self.assert_fails("含時區")

    def test_cta_link_required(self):
        self.build(filled_template().replace('class="cta-primary"', 'class="x"'))
        self.assert_fails("沒有任何 cta-primary")
        self.build(filled_template(), cta={"text": "立即報名", "href": "https://other.example"})
        self.assert_fails("沒有任何 cta-primary")

    def test_media_only_section_and_image_paths(self):
        self.build(filled_template().replace("</body>", '<section id="v"><iframe src="https://example.com"></iframe></section>'
                                             '<img src="HTTPS://example.com/a.png" alt="a"></body>'))
        code, out = run(self.dir)
        self.assertEqual(code, 0, out)
        self.build(filled_template().replace("</body>", '<img src="/etc/hosts" alt="a"></body>'))
        self.assert_fails("輸出資料夾外面")

    def test_bad_input_reports_instead_of_traceback(self):
        self.build(filled_template())
        self.put("answers.json", "[]")
        self.assert_fails("最外層必須是物件")
        self.build(filled_template(), content={"hero": "x"})
        self.assert_fails("content.hero 必須是物件")
        self.build(filled_template())
        (self.dir / "index.html").write_bytes("中文".encode("big5"))
        self.assert_fails("不是 UTF-8")


class Render(Base):
    PAGE = ("<!DOCTYPE html><meta charset=utf-8><meta name=viewport content='width=device-width'>"
            "<style>body{font:16px sans-serif}h1{font-size:32px}</style><h1>標題</h1><p>內文</p>")

    def setUp(self):
        if importlib.util.find_spec("playwright") is None:
            self.skipTest("沒有 playwright")
        super().setUp()

    def render(self, html, shots="shots"):
        self.put("index.html", html)
        errors, warnings = [], []
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            done = check_page.render([self.dir / "index.html"], self.dir / shots, errors, warnings)
        if not done and "開不了瀏覽器" in out.getvalue():
            self.skipTest("開不了瀏覽器")
        return done, errors

    def test_overflow_and_screenshots(self):
        self.assertEqual(self.render(self.PAGE), (True, []))
        self.assertTrue((self.dir / "shots" / "index-mobile.png").is_file())
        done, errors = self.render(self.PAGE + "<div style='width:2000px'>寬</div>")
        self.assertTrue(any("超出畫面" in e for e in errors), errors)

    def test_shots_pointing_at_file(self):
        self.put("afile", "x")
        self.assertFalse(self.render(self.PAGE, "afile")[0])


class Cms(Base):
    SOURCE = "# 標題\n\n- 第一點 **重要**\n- 第二點\n\n[報名](https://example.com)\n"
    GOOD = (
        "<style>.a{}</style><section><h1>標題</h1><ul><li>第一點 <strong>重要</strong></li><li>第二點</li></ul>"
        '<!-- [IMG-Hero] | 16:9 | main --><img src="https://placehold.co/16x9?text=IMG" alt="Hero visual">'
        '<a href="https://example.com">報名</a></section>'
    )

    def build(self, html):
        self.put("source-copy.md", self.SOURCE)
        self.put("layout-plan.md", "p")
        self.put("design-system.md", "d")
        self.put("cms-html/part-01.html", html)

    def test_good_parts_pass(self):
        self.build(self.GOOD)
        code, out = run(self.dir, "--cms-mode", "embedded")
        self.assertEqual(code, 0, out)

    def test_dropped_and_invented_copy(self):
        self.build(self.GOOD.replace("<li>第二點</li>", "<li>保證三天見效</li>"))
        code, out = run(self.dir, "--cms-mode", "embedded")
        self.assertEqual(code, 1)
        self.assertIn("原文遺漏或被改寫：「第二點」", out)
        self.assertIn("出現次數比原文多：「保證三天見效」", out)

    def check(self, source, html, *args):
        self.build("<style></style>" + html)
        self.put("source-copy.md", source)
        return run(self.dir, "--cms-mode", "embedded", *args)

    def test_recombined_or_repeated_copy_is_invented(self):
        source = "限量 100 名\n\n本課程不保證收入\n"
        base = "<p>限量 100 名</p><p>本課程不保證收入</p>"
        for added in ("<p>保證收入</p>", "<p>10</p>", "<p>限量 100 名</p>"):
            code, out = self.check(source, base + added)
            self.assertEqual(code, 1, out)

    def test_hidden_copy(self):
        for html in ('<img src="https://x.co/a" alt="保證月入十萬">', "<title>限時五折</title>",
                     '<style>.a:after{content:"保證退費"}</style>', '<a aria-label="保證退費"></a>'):
            code, out = self.check("標題\n", "<p>標題</p>" + html)
            self.assertEqual(code, 1, out)
            self.assertIn("原文沒有的文字", out)
        code, out = self.check("標題\n", '<p>標題</p><style>li:before{content:"\\2022"}</style>'
                               '<!-- [IMG-Hero] | 16:9 | Main visual --><img src="https://x.co/a" alt="Hero visual">')
        self.assertEqual(code, 0, out)

    def test_legal_markdown(self):
        for source, html in (
            ("大標題\n===\n\n內文\n", "<h1>大標題</h1><p>內文</p>"),
            ("> - 第一點\n> ## 小標\n", "<blockquote><ul><li>第一點</li></ul><h2>小標</h2></blockquote>"),
            ("甲\n\n* * *\n\n乙\n", "<p>甲</p><hr><p>乙</p>"),
            ("方案 | 價格\n--- | ---\n基本 | 100\n",
             "<table><tr><th>方案</th><th>價格</th></tr><tr><td>基本</td><td>100</td></tr></table>"),
            ("請看 <https://example.com>\n", '<p>請看 <a href="https://example.com">https://example.com</a></p>'),
            ("價格\\*含稅\n\nA &amp; B\n", "<p>價格*含稅</p><p>A &amp; B</p>"),
            ("第一行\n第二行\n\n方案：基本\n\n1. 步驟\n", "<p>第一行\n第二行</p><h3>方案：</h3><p>基本</p><p>1. 步驟</p>"),
        ):
            code, out = self.check(source, html)
            self.assertEqual(code, 0, source + out)

    def test_empty_part_and_new_tailwind(self):
        self.build("")
        code, out = run(self.dir, "--cms-mode", "inline", "--partial")
        self.assertEqual(code, 1, out)
        code, out = self.check("標題\n", '<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script><p>標題</p>')
        self.assertIn("framework", out)

    def test_dropped_line_hidden_inside_longer_line(self):
        self.build("<style></style><p>名額有限，今天截止</p>")
        self.put("source-copy.md", "今天截止\n\n名額有限，今天截止\n")
        code, out = run(self.dir, "--cms-mode", "embedded")
        self.assertEqual(code, 1, out)
        self.assertIn("原文遺漏或被改寫：「今天截止」", out)

    def test_skip_phrase_framework_comment_inline(self):
        self.build('<script src="https://cdn.tailwindcss.com"></script><p>以下略</p><img src="https://x.co/a" alt="">'
                   "<style></style>")
        code, out = run(self.dir, "--cms-mode", "inline", "--partial")
        self.assertEqual(code, 1)
        for needle in ("framework", "省略字樣", "註解", "inline 模式"):
            self.assertIn(needle, out)

    def test_cms_mode_required(self):
        self.build(self.GOOD)
        self.assertEqual(run(self.dir)[0], 1)


class CmsBoth(Base):
    """2026-12-06: both output modes live in their own folders and every HTML file under cms-html/ gets checked."""

    EMBEDDED = '<style>.a{color:#111}</style><h1>課程標題</h1><p>第一段文案</p>'
    INLINE = '<h1 style="color:#111">課程標題</h1><p>第一段文案</p>'

    def setUp(self):
        super().setUp()
        self.put("source-copy.md", "# 課程標題\n\n第一段文案\n")
        self.put("layout-plan.md", "plan")
        self.put("design-system.md", "design")

    def both(self, embedded=None, inline=None):
        self.put("cms-html/embedded/part-01.html", embedded or self.EMBEDDED)
        self.put("cms-html/inline/part-01.html", inline or self.INLINE)

    def test_two_folders_pass_together(self):
        self.both()
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 0, out)

    def test_each_version_is_judged_by_its_own_mode_and_copy(self):
        self.both(inline=self.EMBEDDED + "<p>保證退費</p>")
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("[inline] part-01.html: inline 模式不可以有", out)
        self.assertIn("[inline] HTML 有原文沒有的文字", out)
        self.assertNotIn("[embedded]", out)

    def test_a_missing_version_fails(self):
        self.put("cms-html/embedded/part-01.html", self.EMBEDDED)
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("cms-html/inline/ 沒有任何 part-*.html", out)
        code, out = run(self.dir, "--cms-mode", "embedded")
        self.assertEqual(code, 0, out)

    def test_final_single_mode_check_cannot_skip_the_other_version(self):
        self.both()
        code, out = run(self.dir, "--cms-mode", "embedded")
        self.assertEqual(code, 1, out)
        self.assertIn("--cms-mode both", out)
        code, out = run(self.dir, "--cms-mode", "embedded", "--partial")
        self.assertEqual(code, 0, out)
        self.assertIn("cms-html/inline/ 也有分段", out)

    def test_linked_folder_is_reported(self):
        self.both()
        (self.dir / "elsewhere").mkdir()
        self.put("elsewhere/x.html", "<p>保證退費</p>")
        (self.dir / "cms-html" / "more").symlink_to(self.dir / "elsewhere")
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("cms-html/more 是連到別處的資料夾", out)

    def test_linked_folder_without_html_is_allowed(self):
        self.both()
        self.put("img/hero.txt", "x")
        (self.dir / "cms-html" / "img").symlink_to(Path("..") / "img")
        (self.dir / "img" / "loop").symlink_to(self.dir / "img")  # 自己連回自己也要停得下來
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 0, out)

    def test_html_deep_behind_links_is_reported(self):
        self.both()
        self.put("img/hero.txt", "x")
        self.put("far/a/b/OLD.HTM", "<p>保證退費</p>")
        (self.dir / "img" / "back").symlink_to(self.dir / "img")
        (self.dir / "img" / "more").symlink_to(self.dir / "far")
        (self.dir / "cms-html" / "img").symlink_to(Path("..") / "img")
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("cms-html/img 是連到別處的資料夾，裡面有 HTML", out)

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads everything")
    def test_unreadable_folder_behind_link_is_reported(self):
        self.both()
        locked = self.dir / "img" / "locked"
        locked.mkdir(parents=True)
        (self.dir / "cms-html" / "img").symlink_to(Path("..") / "img")
        locked.chmod(0)
        try:
            code, out = run(self.dir, "--cms-mode", "both")
        finally:
            locked.chmod(0o755)
        self.assertEqual(code, 1, out)
        self.assertIn("讀不到的資料夾", out)

    def test_flat_folder_cannot_be_both(self):
        self.put("cms-html/part-01.html", self.EMBEDDED)
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("分開放在", out)

    def test_html_outside_the_parts_is_reported(self):
        self.both()
        self.put("cms-html/part-01.html", "<p>舊版</p>")
        self.put("cms-html/inline/preview.html", "<p>預覽</p>")
        code, out = run(self.dir, "--cms-mode", "both")
        self.assertEqual(code, 1, out)
        self.assertIn("cms-html/part-01.html 不在檢查範圍", out)
        self.assertIn("cms-html/inline/preview.html 不在檢查範圍", out)


class Template(unittest.TestCase):
    def test_template_styles_nav_and_beats_preflight(self):
        html = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
        for needle in (".site-nav {", "position: sticky", "body h1 {", "html body {", "a.cta-ended"):
            self.assertIn(needle, html)


NODE = r"""
const fs = require('fs'), vm = require('vm');
function run(deadline, onZero) {
  const el = attrs => ({attrs: {...attrs}, innerHTML: '', removed: false, classes: new Set(),
    getAttribute(k) { return this.attrs[k] ?? null; }, setAttribute(k, v) { this.attrs[k] = v; },
    removeAttribute(k) { delete this.attrs[k]; }, remove() { this.removed = true; },
    get classList() { const c = this.classes; return {add: x => c.add(x), toggle: () => {}}; },
    querySelectorAll() { return []; }, querySelector() { return null; }});
  const big = el({'data-deadline': deadline, 'data-onzero': onZero}), cta = el({href: 'https://example.com'});
  vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), {Date, console, String, Math, isNaN,
    setInterval: () => 1, clearInterval() {}, IntersectionObserver: class { observe() {} },
    document: {getElementById: id => id === 'countdown-big' ? big : null, querySelectorAll: () => [cta]}});
  return {href: cta.attrs.href ?? null, ended: cta.classes.has('cta-ended'), removed: big.removed, html: big.innerHTML};
}
console.log(JSON.stringify([run('2000-01-01T00:00:00+08:00', 'ended-state'),
  run('2999-01-01T00:00:00+08:00', 'ended-state'), run('2000-01-01T00:00:00+08:00', 'hide')]));
"""


@unittest.skipUnless(shutil.which("node"), "沒有 node")
class Countdown(unittest.TestCase):
    def test_zero_states(self):
        done = subprocess.run(["node", "-e", NODE, str(ROOT / "templates" / "countdown.js")],
                              capture_output=True, text=True, check=True)
        ended, running, hidden = json.loads(done.stdout)
        self.assertEqual((ended["href"], ended["ended"]), (None, True))
        self.assertIn("本次活動已結束", ended["html"])
        self.assertEqual((running["href"], running["ended"]), ("https://example.com", False))
        self.assertTrue(hidden["removed"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_LANDING_PAGE_TESTS_TEST_CHECK_PAGE_PY_20F76AB36D

test -f "{{SYNC_ROOT}}/skills/landing-page/SKILL.md" && echo "landing-page installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
