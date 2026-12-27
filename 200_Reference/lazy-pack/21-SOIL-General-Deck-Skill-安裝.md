# 21-SOIL-General-Deck-Skill-安裝

> 版本：2026-05-25 三 Agent 共用版
> 用途：建立、分析或改善 SOIL 風格通用 PowerPoint，輸出可編輯 .pptx，強調資訊清楚度、敘事結構與可驗證版面。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/soil-general-deck/`，不需要取得原作者本機資料夾。

## 來源與歷史紀錄

- 初次同步日期：2026-05-25。
- 原始來源包：使用者提供的 SOIL Deck skills package；本版已改名為 `soil-general-deck`。
- 2026-07-13 補入 `references/soil-deck-core.md`，並在 SOIL engines 的頁面架構補入 `learning_task`、`semantic_structure` 與 renderer-neutral `layout.id`。
- 2026-07-13 補入 `yaml-image-deck` 路由：非 SOIL 的 YAML-controlled image-first deck 改用 LazyPack Item 38。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md`。
- Obsidian 全域索引已記錄用途：SOIL 通用可編輯 PPTX；用 SOIL engines 規劃簡報流，建立可編輯文字、AI 視覺、幾何圖與版面驗證。

## 這版和來源工具文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 移除來源工具專用路徑，共用核心保留三 Agent 共通的品質與驗證契約。 |
| 2 | 將 reference 內的來源工具品質描述改為 cross-agent quality contract。 |
| 3 | 正式安裝路徑統一為 `{{SYNC_ROOT}}/skills/soil-general-deck/`。 |
| 4 | 補入 SOIL Deck Core：先完成教學決策，再映射成可編輯 PowerPoint 文字、AI 視覺、幾何圖、表格或流程物件。 |
| 5 | 補入分流規則：通用 YAML 圖片式 PPTX 使用 `yaml-image-deck`；SOIL 全圖片教學 PPTX 使用 `soil-image-deck`；本 skill 專注可編輯 PPTX。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md" && echo "soil-general-deck SKILL.md ok"
test -d "{{SYNC_ROOT}}/skills/soil-general-deck/references" && echo "references ok"
test -f "{{SYNC_ROOT}}/skills/soil-general-deck/references/soil-deck-core.md" && echo "soil deck core ok"
python-tools-python "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/validate_core.py" --spec "{{SYNC_ROOT}}/skills/soil-general-deck/assets/soil-core-template.yaml"
```

合理結果是前面每一行都顯示 `ok`，最後一行印出 `CORE VALID`，代表教學核心驗證器可以執行。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 soil-general-deck 幫我做簡報」
- 「用 SOIL 架構做一份通用簡報」
- 「幫我把這份教材轉成 SOIL 風格 slides」
- 「幫我檢查這份 SOIL deck 的簡報流與資訊清楚度」

觸發語意包含：general slides, presentation decks, material-to-slides, SOIL slides, presentation design, 通用簡報診斷與改善。

## 預設工作流程

1. 讀取使用者提供的主題、素材、簡報目標、受眾與輸出格式。
2. 先決定 SOIL 節奏：引起動機 -> 維持注意 -> 喚起行動。
3. 先建立 renderer-neutral SOIL Core，保留每頁的 learning task、semantic structure、layout id、visible text 與 speaker-only content。
4. 再依 skill 內 `SKILL.md` 與 references 把 Core 映射成可編輯 PPTX 文字、AI 視覺、幾何圖、表格、流程或比較版面。
5. 若需要 bitmap 視覺，使用當前 Agent 的原生生圖能力；若缺少，改走已核准 API／CLI／手動流程，不用本機假圖替代。
6. 交付前檢查檔案可開啟、文字可讀、版面不溢出、引用資源可攜。

## 踩坑紀錄

### 1. 不要把來源工具專用路徑帶進正式安裝

正式版使用三 Agent 共用主版本 `{{SYNC_ROOT}}/skills/soil-general-deck/`。來源工具專用命令改寫為共用工作流與三個 adapter，不複製來源作者的本機路徑。

### 2. AI 圖像規則不能用本機假圖替代

這三組 SOIL skills 的品質前提是視覺素材由當前 Agent 可用的高品質影像生成路線產生。只有精準幾何、數學圖或明確 prototype 需求可使用 deterministic SVG／Python 圖形。

### 3. 可攜式 package 要包含實際需要的 references

只複製 `SKILL.md` 不夠。本文內嵌完整 package，包含本 skill 需要的 references。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md` 存在。
- [ ] references 依本 skill package 實際內容存在。
- [ ] `references/soil-deck-core.md` 存在。
- [ ] package 共用核心沒有來源工具專屬路徑或單一 Agent frontmatter；差異均有 adapter 註記。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `soil-general-deck` 或 SOIL 簡報相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`soil-general-deck`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- soil-general-deck ----
mkdir -p "{{SYNC_ROOT}}/skills/soil-general-deck"
# soil-general-deck/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_SKILL_MD_0E95F5A366'
---
name: soil-general-deck
description: "觸發：做簡報、教學簡報、教材轉投影片、做 pptx、改簡報、一般簡報、SOIL slides。輸出可編輯 .pptx。"
metadata:
  short-description: SOIL editable general PPTX deck
---

# SOIL General Deck

做可編輯的 PowerPoint 簡報：教學、研習、專案說明、工具操作、交接都適用。優先順序是資訊清楚、再來視覺、最後檔案正確。

先用與輸出方式無關的 SOIL 規格做完教學判斷（概念、脈絡、頁面角色、學習任務、頁面結構、上版文字、講稿、視覺需求），再落到 PowerPoint 物件。YAML 是記錄判斷的地方，不是起點。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 什麼時候不用

- 要 Gemini Notebook（原 NotebookLM）產生簡報、寫 NotebookLM YAML 風格規格：用 `presentation-workflow`。
- 要單一 .html 網頁簡報或互動簡報：用 `soil-html-deck`。
- SOIL 教學內容但每頁都是整頁 AI 圖：用 `soil-image-deck`；非 SOIL 的 YAML 全圖簡報：用 `yaml-image-deck`。
- 要簡報裡嵌動畫或配套解說影片：用 `soil-motion-deck`。

## Output Contract

- 交付可編輯 `.pptx`（只要診斷或只要風格時除外），文字保持 PowerPoint 文字物件。
- 每份都有 `<slug>.soil.yaml`（教學規格加內容核對紀錄）、`assets.yaml`（整份圖片清單），以及每張 AI 圖旁邊的 `<圖>.ai.json`（`image-generator` 的 AI 圖紀錄）；兩者分工見 `references/visual-assets.md`。
- 非幾何的插圖、背景、主視覺、章節圖、卡片圖，用目前 Agent 的原生生圖能力或 `image-generator` 核准的共用路線生成；不要用形狀或佔位圖冒充 AI 圖。精確幾何用 `references/geometry.md` 的渲染器。
- PowerPoint 裡的數學記號照 `references/layout-recipes.md` 的雙層文字框做法。
- 回報最終檔案的絕對路徑。

## Mode Selection

- **素材轉簡報**：跑六顆引擎。
- **只有主題**：先展開最小大綱，再跑六顆引擎。
- **研習快速模式**（時間很趕、「明天就要用」）：先做 6–8 頁固定骨架：封面與問題、為什麼重要、三個核心概念（1–3 頁）、一個案例或圖表、常見誤解、帶走句與行動。其餘照一般流程驗收。
- **一般（非教學）簡報**：同一套流程，角色改用 concept、architecture、operation、risk，版型對應見 `references/soil-deck-core.md`〈非教學簡報的對應〉。
- **既有簡報**：分「只診斷」與「要修改」。修改前**先列修改清單、等使用者確認**，改好的版本另存 `<原檔名>_revised.pptx`，不覆寫原檔。流程與報告格式見 `references/diagnosis.md`。
- **風格定義**：只跑引擎五，產出可重用的風格設定（存成 `<名稱>.style.yaml`）。
- **只要規劃**：跑引擎一到四，交 `<slug>.soil.yaml` 並跑 `validate_core.py`，不建檔；之後要成品再接著做。

使用者已經給足資訊就直接做；只問會影響結果的下一個缺口，通常是受眾與時間長度。

## Core Workflow

1. **概念定位、脈絡定位、頁面架構、認知編修、風格建構**：照 `references/soil-engines.md`。每顆自審後往下走，不逐顆停等。
2. **寫規格並驗證**（單一 PPTX 也做）：複製 `assets/soil-core-template.yaml` 成 `<slug>.soil.yaml`，跑 `python3 scripts/validate_core.py --spec <slug>.soil.yaml`。版型與頁面結構只用 `references/soil-deck-core.md` 的共用清單；WARN 的頁型單調要修或說明。
3. **先做視覺**：幾何圖照 `references/geometry.md` 渲染並逐張看過；AI 圖照 `references/visual-assets.md` 生成、逐張驗收，旁邊寫好 `.ai.json`，並登記進 `assets.yaml`。收費課程不用本機 Qwen 圖。生圖不能用而使用者不同意換引擎時，先做沒有 AI 圖的可編輯版並附待補圖清單。
4. **黃金樣張**：先做封面加一頁代表性內容頁，渲染後自審（版面、字級、配色、圖文關係）。自審就好、不等使用者核准；修好樣式再做全份，渲染圖留著交付時一起給使用者看。
5. **建檔**：三個 Agent 一律在本機建檔，成品留在專案。Claude 有 `pptx` 技能時照它的作法；其餘（含 Codex）用共享 runtime 的 python-pptx（`python-tools-python`，shell 沒載入時先 `source ~/.config/agent-tools/python-tools.env`），中文字型要另外寫東亞字型（`references/layout-recipes.md`〈python-pptx 的中文字型〉）。插圖只指定寬或高其中一個，避免拉伸；講稿放講者備註。用 python-pptx 寫了備註的檔，存檔後跑一次 `python-tools-python scripts/register_notes.py <檔案>`（或存檔前呼叫 `register_notes_master(prs)`），否則 Keynote 打不開。不用 Codex 的 Presentations 外掛：它預設把簡報放到雲端並回傳連結，內容會上傳；使用者當次點名要用時，先說明會上傳，同意才用。
6. **驗收**：照 `references/validation.md`：內容正確性寫進 `content_checks` 並跑 `validate_core.py --final`、`check_pptx.py`、渲染逐頁看、新鮮眼光審查、教學定稿檢查。失敗的頁選擇性修正後重新渲染。
7. **交付回報**：照 `references/validation.md` 第 6 節。

## Design Rules

- 16:9；字級：封面標題 72–84pt、頁標題 44–56pt、副標 28–34pt、內文 18–21pt（投影到教室時 20pt 以上）、註解 14–16pt。
- 中文用粗而好讀的字型，預設微軟正黑體，除非專案字型確定可用；交付回報寫明目標電腦需要的字型。
- 標題短（盡量 10 個中文字內），優先寫成結論句或問題句。
- 一頁一個主張、最多三個主要元素；每頁要有圖、圖解、對照結構、一個有力的問題，或清楚的文字焦點。
- 每 3 到 5 頁安排一次理解任務（提問、判斷、預測），不必做成互動。
- 固定格點與一致邊距；強調色 1–2 種；超過 15 頁加進度條。細節見 `references/layout-recipes.md`。

## Stopping Conditions

- 受眾、時間或用途不明而且會改變結果：問一題再做。
- 生圖失敗：照 `image-generator` 先問要不要換引擎；不換就交無 AI 圖版加待補清單，不卡住也不畫假圖。
- 找不到 `../math-concept-page/`：停下來請使用者安裝，不自己寫幾何腳本。
- 找不到 `../image-generator/scripts/ai_image_record.py`：停下來請使用者安裝 `image-generator`，不另寫一套 AI 圖紀錄。
- 修改既有簡報：列完清單就停，等使用者確認。
- 計算、公式、幾何、出處查不到：改正、補出處或拿掉，不照原樣上版。

## Acceptance Criteria

- `validate_core.py --final` 印 `CORE VALID（含內容核對紀錄）`。
- `check_pptx.py` 沒有 ERROR，WARN 都有處理或說明。
- 每一頁都渲染看過，新鮮眼光審查做過（或依規定改另開新對話驗收）。
- 引擎一的帶走句、誤解、子概念都對得到頁碼。
- 交付回報有路徑、樣張、內容核對分列、字型需求、圖片引擎與待補清單。

## Gotchas

- 這台 Mac 裝了完整 Office 字型，本機渲染正常不代表教室電腦正常；以 `check_pptx.py` 列出的字型為準。LibreOffice 無頭模式另有字型路徑限制，轉圖前照全域字型規則檢查。
- 舊規格的 `semantic_structure: comparison／process／case／summary` 現在會被擋，照 `references/soil-deck-core.md` 換成共用值。
- 從範本複製的「【填入】…」留在 `speaker_only` 只會跑進講者備註，渲染圖上看不到；`validate_core.py --final` 與 `check_pptx.py` 會擋。
- 自訂版型名稱（例如 `timeline`）不要寫進 `layout.id`，寫在 `layout.variant`，否則轉圖像版會被拒。
- python-pptx 的 `add_picture` 同時給寬和高會把圖拉變形。
- python-pptx 的 `font.name` 只設西文字型：中文在 LibreOffice 轉圖變成 MS Gothic（2026-12-21 實測），在 PowerPoint 照佈景主題用新細明體（python-pptx 內建範本；本機沒有 PowerPoint，依檔案內容判斷）。渲染圖看起來還是粗黑體，只有 `check_pptx.py` 抓得到。
- markitdown 抽字看不到版面，診斷一定要搭配轉圖。
- 生圖工具畫不出正確的幾何性質，幾何一律用渲染器。

## References

- `references/soil-engines.md`：六顆引擎的產出與自查。
- `references/soil-deck-core.md`：共用詞彙（12 個版型、11 個頁面結構、角色）與各輸出方式的對應。
- `references/core-contract.md`：規格檔、來源追溯與 `content_checks`。
- `references/layout-recipes.md`：PPTX 版面、頁面規則、一般簡報版面。
- `references/visual-assets.md`：AI 圖、圖片清單與 AI 圖紀錄、生圖不能用時、收費課程授權。
- `references/geometry.md`：數學幾何圖。
- `references/subject-routing.md`：英語教材、repo 轉簡報、命題、章節複習、小遊戲。
- `references/diagnosis.md`：既有簡報的診斷與修改。
- `references/validation.md`：交付前驗收與回報。
- `references/upstream-licenses.md`：上游 MIT 授權。

## Agent Execution Notes

- Shared steps：三個 Agent 都用 `{{SYNC_ROOT}}/skills/soil-general-deck/` 的同一份 SOIL 規格、PPTX 契約、圖片清單、`image-generator` 的 AI 圖紀錄工具、驗證腳本與驗收清單。腳本用 `python3`（規格驗證）與 `python-tools-python`（`check_pptx.py`，需要 python-pptx）。
- Codex adapter：用原生生圖；建檔用本機 python-pptx、轉圖用本機 LibreOffice，不用 Presentations 外掛；新鮮眼光審查用 `codex exec -m gpt-6.2-sol -c model_reasoning_effort=high -i <頁圖…> "<審查清單>"` 開一個新的非互動執行。
- Claude adapter：生圖走 `image-generator` 的共用路線；建檔照 `pptx` 技能，沒有時用 python-pptx；新鮮眼光審查用子代理，只給頁圖路徑與清單。
- AntiGravity adapter：用原生生圖，沒有時走共用生圖路線；建檔用本機 python-pptx，不用會上傳的簡報工具；新鮮眼光審查用新的 `agy -p` 執行，提示裡給頁圖路徑與清單。
- Fallback：只有精確數學與幾何圖用確定性的 SVG／Python；點陣插圖照 `image-generator`。沒有子代理能力時照 `references/validation.md` 第 4 節。
- Verification：三個 Agent 跑同樣的 `validate_core.py --final`、`check_pptx.py`、逐頁渲染與教學定稿檢查。
- AGENTS.md 保持乾淨；使用者要求專案同步時，進度與簡報筆記寫到 Obsidian。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_SKILL_MD_0E95F5A366

# soil-general-deck/assets/assets-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/assets/assets-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/assets/assets-template.yaml" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_ASSETS_ASSETS_TEMPLATE_YAML_3873646E7C'
# 整份簡報的圖片清單：複製到專案資料夾成 assets.yaml，路徑相對於這個檔。
# AI 圖的引擎、prompt 與授權不寫在這裡，寫在圖旁的 <圖>.ai.json：
#   python3 ../image-generator/scripts/ai_image_record.py write --image <圖> --engine <引擎> --prompt-file <prompt.txt>
#   （codex_image.py 加 --record 會自動寫）
commercial_use: false   # 會不會用在收費課程或營利場合（必填）；true 時 AI 圖用 --commercial 檢查
images: []
# 例：
# - {file: images/p03_scene.png, pages: [3], source: ai}                  # 旁邊要有 images/p03_scene.png.ai.json
# - {file: fig/p04_triangle.png, pages: [4], source: geometry_renderer}
# - {file: photos/class.jpg, pages: [6], source: user_provided, license_note: "使用者自己拍攝，同意用於本課"}
# - {pages: [7], source: ai, status: pending, prompt: "待補圖：打算用的 prompt"}
# source 可用：ai、geometry_renderer、user_provided、template、screenshot、chart
AGENT_LAZYPACK_SOIL_GENERAL_DECK_ASSETS_ASSETS_TEMPLATE_YAML_3873646E7C

# soil-general-deck/assets/soil-core-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/assets/soil-core-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/assets/soil-core-template.yaml" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_ASSETS_SOIL_CORE_TEMPLATE_YAML_4583325AE9'
# 複製成 <slug>.soil.yaml 再填。版型與頁面結構只能用 references/soil-deck-core.md 的共用清單。
# 開頭是「【填入】」的值都是範例，要整句換掉；validate_core.py --final 看到這個記號會報錯。
schema_version: soil_core_v1
deck:
  title: "【填入】主題"
  audience: "【填入】受眾"
  takeaway: "【填入】要帶走的一句話"
  slide_count: 3
  output: pptx
# 引擎五的風格設定（使用者指示與個人風格優先）；只做風格定義時另存成 <名稱>.style.yaml。
design_system:
  palette: {background: "", text: "", primary: "", accent: ""}   # 引擎五填；強調色最多兩種。轉 HTML 前要先填好，否則 HTML 驗證器會擋
  typography: {title: "微軟正黑體", body: "微軟正黑體", fallback: "找不到時用本機最接近的粗黑體並記錄替代"}
  title_anchor: top_left
  image_policy: {style_tokens: "", negative: "不要文字、字母、數字、logo、浮水印"}
sources: {}
# 例：sources: {S1: {location: "教材第 3 冊 p.42", note: "例題 2"}}
slides:
  - role: question
    page: 1
    soil_phase: hook
    learning_task: "【填入】辨認為什麼需要理解這個主題"
    core_point: "【填入】一個問題"
    layout: {id: question_focus}
    semantic_structure: focus
    visible_text: {title: "【填入】為什麼值得學？"}
    speaker_only: "【填入】開場提示"
    visual: "【填入】視覺需求"
    source_refs: []
  - page: 2
    soil_phase: attention
    role: comparison
    learning_task: "【填入】指出兩個選項的關鍵差異"
    core_point: "【填入】差異"
    layout: {id: comparison_split, variant: two_column}
    semantic_structure: contrast
    visible_text: {title: "【填入】差別在哪裡？"}
    speaker_only: "【填入】解釋與反例"
    visual: "【填入】比較內容"
    source_refs: []
  - page: 3
    soil_phase: action
    role: practice
    learning_task: "【填入】在新情境做出判斷"
    core_point: "【填入】下一步"
    layout: {id: action_next_step}
    semantic_structure: decision
    visible_text: {title: "【填入】換你試一次"}
    speaker_only: "【填入】提問與預期答案"
    visual: "【填入】操作或判斷情境"
    source_refs: []
# 交付前逐頁核對數值、公式、幾何、單位與出處，再跑 validate_core.py --final。
# 例：- {page: 2, kind: calculation, item: "1/2 + 1/3 = 5/6", method: "通分後重算", status: verified}
content_checks: []
AGENT_LAZYPACK_SOIL_GENERAL_DECK_ASSETS_SOIL_CORE_TEMPLATE_YAML_4583325AE9

# soil-general-deck/references/core-contract.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/core-contract.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/core-contract.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_CORE_CONTRACT_MD_180C8078BD'
# 共用教學規格與來源追溯

每份簡報（就算只輸出 PPTX）都把教學判斷寫成 `<slug>.soil.yaml`：複製 `assets/soil-core-template.yaml` 再填。它是工作檔，不取代 python-pptx 或 `pptx` 技能的建檔方式；之後要轉 HTML 或圖像版時，直接拿這份交接，不必重做概念定位。

用已具 PyYAML 的共享 Python 跑 `scripts/validate_core.py --spec <專案規格.yaml>`，相對路徑以技能資料夾為準。驗證器接受完整 mapping 或舊版逐頁 list；`visual` 字串或物件、較新的 `visual_intent` 都可以；它不轉寫檔案。

- 頁碼連續、頁數吻合，學習任務與核心主張非空。
- `semantic_structure` 與 `layout.id` 只能用 `references/soil-deck-core.md` 的共用清單；同一版型的細分寫在 `layout.variant`。
- `hook → attention → action` 不能倒退。只做單頁樣張或某個章節時，驗完整規格，再抽取指定頁，不把局部內容當成完整簡報。
- `visible_text` 是精確上版文字；`speaker_only` 放講解與補充。
- 有外部事實時，在根層 `sources` 用自訂 ID 記 `location`（網址、文件路徑與頁碼、repo 檔案與 commit），各頁用 `source_refs` 引用。可另輸出 `sources.md` 給讀者，不能只寫「來自網路」。
- 交付前在根層 `content_checks` 記下每一項數值、公式、幾何、單位與出處的核對結果，跑 `--final`（做法見 `references/validation.md` 第 1 節）。範本裡帶「【填入】」記號的值，或 learning_task、core_point、speaker_only 和範本原句一字不差時 `--final` 會擋，講稿與備註不會出現在渲染圖上，所以靠這一關。
- 引擎五的風格設定寫在根層 `design_system`（不擋輸出，但轉 HTML 時直接沿用）。`design_system.palette` 轉 HTML 前要先填好：範本留的是空字串，`soil-html-deck` 的規格驗證器至少要有 background 與 text，空的會擋。
- PPTX 把精確文字與數值留在可編輯物件；圖像規格沿用既有 baked／plate 欄位；HTML 另加互動狀態與無障礙資料。派生規格改了主張、數字或文字時，先改這份教學規格，再輸出所有格式。

驗證器印的 WARN（同一版型連續超過兩頁、同一角色或版型超過一半）不擋輸出，但要修或在回報說明。機械驗證只確認資料契約與核對紀錄有沒有寫；內容對不對、字型、重疊與閱讀效果，仍要照 `references/validation.md` 逐項驗收。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_CORE_CONTRACT_MD_180C8078BD

# soil-general-deck/references/diagnosis.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/diagnosis.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/diagnosis.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_DIAGNOSIS_MD_F2A81A6D10'
# 既有簡報：診斷與修改

## 先分清楚是哪一種要求

| 使用者說的 | 做什麼 | 改不改檔 |
|---|---|---|
| 「幫我看看哪裡可以改」「檢查這份簡報」 | 只診斷，交報告 | 不改 |
| 「幫我改這份簡報」「把它改好」 | 先診斷，列出修改清單，**等使用者確認**才動手 | 確認後另存新檔 |
| 「直接照你的建議改」且已看過清單 | 照確認過的清單改 | 另存新檔 |

不論哪一種，**不覆寫原檔**：改好的版本存成 `<原檔名>_revised.pptx`（已存在就加日期時間）。

## 步驟

1. **抽字**：`markitdown deck.pptx > render/deck.md`（共享 python-tools 有 markitdown），或用 `doc-to-md` 技能轉 Office 檔。
2. **轉圖**：先依全域字型規則查字型，再 `soffice --headless --convert-to pdf` 加 `pdftoppm -png`，逐頁看版面（同 `references/validation.md` 第 3 節）。
3. **重建規格**：從現有內容寫回 `<slug>.soil.yaml`（角色、頁面結構、版型、學習任務、核心主張），跑 `validate_core.py`。WARN 的頁型單調、缺三段節奏，本身就是診斷發現。
4. **逐頁診斷**：用六個認知詞，加上內容正確性（數值、公式、出處）與版面問題（溢出、重疊、對比）。
5. **交報告**（格式見下），高優先的排前面。
6. **等確認**：使用者選好要改哪些才動手。只要診斷的話，到這裡結束。
7. **修改**：保留原本好用的部分，做最小而一致的修改；照 `references/validation.md` 全部驗收。
8. **前後對照**：同一頁改前、改後的渲染圖並排，附在回報裡。

## 報告格式

```markdown
## 診斷報告：<簡報名稱>

整體：<一兩句：受眾、目的、最大的三個問題>

### 第 N 頁：<頁面標題>（優先級：高／中／低）
- 問題：<具體看到什麼，不要只寫「字太多」>
- 原因：<違反哪個認知詞或規則>
- 建議：<怎麼改，改成哪個版型或怎麼拆>

### 建議修改清單（請勾選要改的）
- [ ] 第 3 頁：拆成兩頁，比較改成 comparison_split
- [ ] 第 7 頁：重算例題答案（原本 5/6 寫成 2/5）
```

優先級：高＝會讓人看錯或學錯（內容錯誤、關鍵頁看不懂、文字被切掉）；中＝明顯增加理解負擔（太擠、順序亂、頁型單調）；低＝美觀與一致性。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_DIAGNOSIS_MD_F2A81A6D10

# soil-general-deck/references/geometry.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/geometry.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/geometry.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_GEOMETRY_MD_3ADF505C33'
# 數學幾何圖

精確的幾何與數學圖不交給生圖工具猜，改用 `math-concept-page` 的 `geometry_renderer.py`。它是幾何圖的唯一版本，本技能用相對路徑呼叫，不複製一份。

## 規劃欄位

頁面架構標出每個幾何需求：

```yaml
geometry:
  id: slide_04_fig_01
  type: triangle            # 用下方「支援的圖型」的名稱
  purpose: 看出三角形內角和
  labels: [A, B, C]
  highlights:
    - angle: A
      color: primary
  canvas: {width: 720, height: 480}
```

## 產生步驟（寫建檔腳本之前做）

1. 確認渲染器在：`ls ../math-concept-page/scripts/geometry_renderer.py`（在本技能資料夾執行；在別處執行時改用 `{{SYNC_ROOT}}/skills/math-concept-page/scripts/…`）。找不到就停下來請使用者先安裝 `math-concept-page`，不要自己寫一支替代腳本。
2. 把所有幾何需求寫成一份規格 `fig/spec.json`，參數照 `../math-concept-page/references/geometry.md`：

   ```json
   { "figures": [ { "id": "slide_04_fig_01", "type": "triangle",
       "config": { "subtype": "general", "vertex_labels": ["A","B","C"], "angle_arcs": {"A":1,"B":1,"C":1} },
       "canvas": { "width": 720, "height": 480 } } ],
     "options": { "format": "png", "dpi": 192 } }
   ```

3. 批次渲染（Python 用三個 Agent 共用的 `python-tools-python`；shell 沒載入時先 `source ~/.config/agent-tools/python-tools.env`）：

   ```bash
   python-tools-python ../math-concept-page/scripts/geometry_renderer.py fig/spec.json fig/
   ```

4. 逐張打開 PNG 看：標籤、角弧、等長記號、直角符號、比例是否符合這頁宣稱的性質。有錯就改規格重畫，**不要帶著錯圖往下做**。每張在規格的 `content_checks` 記一筆 `kind: geometry`（怎麼確認的，例如「渲染參數 AB=AC，圖上量得兩邊等長」）。
5. 插進投影片：在建檔腳本裡放到版面預留的位置，只指定寬或高其中一個，讓比例維持原圖（python-pptx 是 `add_picture(path, left, top, width=…)`）。`../math-concept-page/scripts/insert_to_pptx.py` 的命令列模式會另外新增投影片，只適合做獨立圖頁；它的 `insert_figure_to_slide()` 函式可以插到指定頁。每張圖在圖片清單登記 `source: geometry_renderer`（本機程式產生的圖不寫 `.ai.json`）。

## 支援的圖型

`triangle`（三角形）、`quadrilateral`（四邊形）、`circle`（圓）、`coordinate_plane`（坐標平面）、`solid_3d`（立體圖）、`parallel_lines`（平行線截角）、`triangle_center`（三角形的心）、`similar_triangles`（相似三角形），以及 `number_line`（數線）、`bar_chart`（長條圖）、`histogram`（直方圖）、`pie_chart`（圓形圖）、`box_plot`（盒狀圖）、`prob_tree`（機率樹狀圖）、`three_view`（三視圖）、`net`（展開圖）。

## 容易畫錯的地方

渲染器照規格把等長記號、角弧畫在你指定的邊與角上，**不會檢查記號和形狀是否一致**。例如 `isosceles` 的頂點固定在第三個標籤（預設 C），等長的是 CA 與 CB；寫成 `equal_marks: {AB: 1, AC: 1}` 也照畫，圖上就出現兩條其實不等長卻標成等長的邊。`trapezoid` 也一樣：AB 是下底、CD 是上底，等長的是兩腰 BC 與 DA；把等長記號標在 AB、CD 上，圖上就把兩條不等長的底標成等長。所以第 4 步的目視不能省，`vertices` 自訂座標時也要量一次。

## 渲染器不支援的圖

只有清單外的圖形才自己寫 SVG 或 Python 繪圖，座標要明寫、可驗算；畫完一樣逐張目視並記 `content_checks`。不要用生圖工具畫需要精確性質的幾何圖。

## 版面

- 標籤字夠大，投影時看得清楚。
- 顏色和簡報配色一致。
- 圖與文字不重疊，比例不拉伸（`check_pptx.py` 會查拉伸）。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_GEOMETRY_MD_3ADF505C33

# soil-general-deck/references/layout-recipes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/layout-recipes.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/layout-recipes.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1'
# PPTX 版面做法

16:9 畫布，邊距至少 0.5 英吋（刻意滿版的頁例外）。每個 `layout.id` 的用途與 PPTX 做法見 `references/soil-deck-core.md` 的對照表；本檔補充怎麼排。

## 頁面規則

- 一頁一個主張。標題優先寫成結論句或問題句，同時維持短：例如寫「分數要先通分」（6 字），不要只寫「分數加法」；寫「為什麼會溢出？」，不要只寫「溢出問題」。超過 10 個中文字時先刪修飾語，還是太長就拆頁。
- 一頁最多三個主要元素（例如一張圖、一組卡片、一句結論）；更多就拆頁或分步出現。
- 每頁至少兩層文字：標題加內文或標籤。
- 不要把來源文件的章節一節一頁轉成「標題＋條列」。
- 重要文字、數學式與圖表標籤不要壓成圖片。
- 視線順序照 Z 字走：左上標題、中間主體、右下結論或下一步；連續的講解頁左右交替圖文位置。
- 動畫與轉場只用在幫助理解的地方（例如步驟分批出現），不當裝飾。

## 整份一致

- 標題位置全份一樣：全部靠左或全部置中，不混用。
- 同一段（例如「維持注意」）用同一個章節色；同類頁型排法一樣（所有比較頁長得一樣）。
- 次要資訊用淡灰，重點才用強調色；表格框線越少越好，用留白分隔。
- 標題下面不加裝飾底線。
- 沒有指定風格時可以用「三明治」：封面與結尾深色、內容頁淺色（使用者或個人風格有指定就照它）。

## 格點

- 左邊距 0.6–0.7 英吋。
- 左右各半的版面，右欄大約從 6.7 英吋開始。
- 三張卡片的 x 大約在 0.6、4.85、9.1 英吋。
- 一般內容頁的標題 y 固定。
- 同一頁或同類頁有多張圖時，x、y、寬、高統一，對齊同一條線。
- 行距約 1.2 倍。

## 長簡報

超過 15 頁時，在頁面底部加一條細進度條（或章節標記），讓受眾知道講到哪裡；封面與過渡頁可以省略。

## 一般簡報的版面

| 需求 | 做法 |
|---|---|
| 指令、程式片段（`variant: command_steps`、`code_block`） | 等寬字型的可編輯文字框，每段旁邊加一行說明；不要截圖貼上 |
| 時間線（`timeline`） | 一條線加節點與日期，節點不超過 6 個 |
| 系統架構（`architecture`） | 方塊分群、連線標方向，最多三層 |
| 檢核表（`checklist`） | 每列一個勾選項，狀態用圖示加文字，不只靠顏色 |
| 證據卡（`evidence_card`） | 一個大數字或短句，下方小字標來源與日期 |

## AI 底圖加可編輯文字

不要在任意圖片上蓋一塊深色文字框。先決定文字區，再請生圖工具畫一張沒有文字、而且那一區本來就很安靜的底圖。

常用構圖：

- 左側 42–45% 留給文字，畫面重心在右
- 右側 42–45% 留給文字，畫面重心在左
- 左上放標題，下方放卡片或流程物件
- 中間偏左放收尾句，右側放強烈主視覺

要避免：

- 整頁加深色遮罩，讓 AI 圖幾乎看不見
- 一大塊方框擋住主體
- 已經很暗的圖再疊半透明遮罩
- 為了陰影效果重複疊文字框，之後很難編輯
- 在細節很多的背景上放長條列

## 字級

- 封面標題：72–84pt
- 頁標題：44–56pt
- 副標：28–34pt
- 內文：18–21pt
- 註解：14–16pt
- 標籤：18–22pt
- 強調句：24–28pt
- 數據頁的大數字：60–72pt

投影到教室或大場地時，內文以 20pt 以上為原則；18–19pt 只用在近距離螢幕或講義版。

## python-pptx 的中文字型

`run.font.name = "微軟正黑體"` 只寫進西文字型（`<a:latin>`）。中文字走的是東亞字型（`<a:ea>`），沒寫就照佈景主題：python-pptx 內建範本把繁中對到新細明體，PowerPoint 會用它；LibreOffice 轉圖則換成它自己挑的字（2026-12-21 本機實測是 MS Gothic）。兩邊都不是你要的字，轉出來的圖又看不出問題。每個文字段落都同時寫東亞字型：

```python
from pptx.oxml.ns import qn

def set_font(run, name):
    run.font.name = name                    # <a:latin>
    properties = run._r.get_or_add_rPr()
    anchor = properties.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):            # 照 schema 順序放在 latin 後面
        element = properties.find(qn(tag))
        if element is None:
            element = properties.makeelement(qn(tag), {})
            anchor.addnext(element)
        element.set("typeface", name)
        anchor = element
```

`check_pptx.py` 會照版面配置區、母片與佈景主題推出每段中文實際用的字型並列出來；中文或日文字型（本機 `fc-list :lang=zh`／`:lang=ja` 認得，或名稱清單認得，本機沒裝也算；同一字型的中英文名稱算同一個）只寫在西文字型、文字與段落和文字框都沒寫東亞字型、實際卻會換成別的字型時報錯，推不出來時印 WARN；明寫了東亞字型就照作者的選擇；西文字型配佈景主題的中文字型只列出、不報錯。PptxGenJS 的 `fontFace` 會同時寫三種字型，不受影響。

## PowerPoint 裡的數學式

PowerPoint 的可編輯文字不等於 Word 的方程式物件。

- 一般中文說明放在可編輯文字框。
- 字型或基線需要不同處理的算式拆到獨立文字框。
- 複雜記號渲染成透明小圖，放在可編輯標籤旁邊。
- 不要把長中文和容易壞的算式混在同一個文字框。
- 微軟正黑體沒有 −（U+2212 數學減號）、≤、≥ 的字形，打出來會臨時換成別的字型，粗細大小都不對（本機轉圖換成 Hiragino Sans W7）。減號用一般的 `-`，或把算式放進另設數學字型（例如 Cambria Math）的獨立文字框。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_LAYOUT_RECIPES_MD_3B74F384E1

# soil-general-deck/references/soil-deck-core.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/soil-deck-core.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/soil-deck-core.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1'
# SOIL 共用規格與詞彙

一般簡報（PPTX）、HTML 簡報與圖像簡報共用同一份教學規格。先把教學判斷想清楚，再把同一份規格交給要用的輸出方式；不要一開始就填 YAML，也不要在規格裡寫 PowerPoint 座標或 HTML 斷點，那些屬於各輸出方式自己的區塊。

```yaml
- page: 1
  soil_phase: hook
  role: question
  learning_task: "說出這個主題和自己有什麼關係"
  core_point: "這件事值得學"
  semantic_structure: focus
  layout: {id: question_focus, variant: single_question}
  visible_text: {title: "為什麼要學？"}
  speaker_only: "把問題接到學生經驗"
  visual: "一個具體的衝突或疑問"
  source_refs: []
```

## 版型名稱 `layout.id`（固定 12 個）

清單以 `soil-image-deck` 為準，三種簡報都只用這 12 個；`validate_core.py` 與 HTML 的 `validate_interactive_spec.py` 遇到清單外的值會報錯。同一個版型的不同做法寫在 `layout.variant`（自由文字），不要另創 id。

| `layout.id` | 用途 | 常配的頁面結構 | PPTX 做法 | HTML 元件 |
|---|---|---|---|---|
| `cover_hero` | 封面 | focus | 大標、副標、半版或滿版主視覺 | 主視覺加即時標題與開始按鈕 |
| `question_focus` | 問題引入、關鍵句 | focus | 一個大問題加一行支撐句 | 單一問題，可逐步揭示 |
| `misconception_dual` | 迷思澄清、風險與對策 | contrast | 左邊常見想法、右邊正確理解 | 兩欄對照，可切換 |
| `comparison_split` | 比較、前後對照 | contrast | 雙欄或少框線表格 | 兩欄或可排序表格（表頭用 button） |
| `process_timeline` | 流程、步驟、時間線、操作 | sequence | 3–5 步卡片加箭頭或時間軸 | 步驟器，標出目前這一步 |
| `classification_grid` | 分類、並列重點 | classification | 2×2 或 2×3 格 | 可篩選卡片或分頁 |
| `case_scene_analysis` | 案例、情境 | scenario | 情境圖加短詮釋 | 輔助圖加分頁詮釋 |
| `relationship_map` | 關係、層級、因果、系統架構 | hierarchy、causality | 方塊、群組與連線 | HTML 節點加 SVG 連線 |
| `data_focus` | 數據、證據 | data | 一個大數字或一張圖表 | SVG／Canvas 圖表加文字摘要 |
| `summary_three` | 總結 | synthesis | 三個帶走重點加一句話 | 三張可選取的重點卡 |
| `action_next_step` | 行動、決策、練習出口 | decision、practice | 下一步加收尾句 | 決策卡或 CTA，結果看得見 |
| `section_divider` | 章節過渡 | focus | 滿版色塊或圖加一行字 | 滿版過渡頁 |

### 非教學簡報的對應

專案說明、工具操作、交接、repo 介紹這類一般簡報也用同一組 id，靠 `variant` 區分：

| 需求 | `layout.id` | `variant` 例 |
|---|---|---|
| 時間線、里程碑 | `process_timeline` | `timeline` |
| 工具操作、指令步驟 | `process_timeline` | `command_steps`（指令用等寬字的可編輯文字框） |
| 系統或組織架構 | `relationship_map` | `architecture` |
| 檢核表、交付項 | `summary_three` 或 `action_next_step` | `checklist` |
| 數據或引述證據 | `data_focus` | `evidence_card` |
| 關鍵句、原文摘錄 | `question_focus` | `quote` |
| 修改前後 | `comparison_split` | `before_after` |
| 3–6 個並列重點 | `classification_grid` | `icon_grid` |
| 風險與限制 | `misconception_dual` 或 `classification_grid` | `risk_vs_mitigation`、`risk_list` |

## 頁面結構 `semantic_structure`（固定 11 個）

| 值 | 這頁在處理的關係 |
|---|---|
| `focus` | 聚焦一個問題或主張 |
| `contrast` | 兩方對照 |
| `sequence` | 先後步驟 |
| `classification` | 分組 |
| `causality` | 因果 |
| `hierarchy` | 主從層級 |
| `scenario` | 情境或案例 |
| `data` | 數據與證據 |
| `decision` | 判斷或選擇 |
| `practice` | 練習與應用 |
| `synthesis` | 統整收束 |

舊規格用過的詞先換掉再驗證：comparison → contrast、process → sequence、case → scenario、summary → synthesis、action → decision 或 practice。

## 頁面角色 `role`（建議值，不強制）

除了教學頁常用的角色，一般簡報多出四個：concept（核心概念）、architecture（架構）、operation（操作步驟）、risk（風險與限制）。完整清單：

```text
教學頁：cover question misconception comparison process classification case
        relationship data practice summary action section_divider
一般簡報：concept architecture operation risk
```

## 各輸出方式怎麼用同一份規格

| 規格欄位 | 可編輯 PPTX | 圖像 PPTX | 互動 HTML |
|---|---|---|---|
| `visible_text` | PowerPoint 文字框 | 燒進圖或疊在底圖上 | 即時 DOM 文字 |
| `visual` | AI 插圖、底圖、圖表或幾何圖 | 整頁圖或底圖 | 主視覺或輔助圖 |
| `layout.id` | 上表的 PPTX 做法 | 圖面構圖 | 上表的 HTML 元件 |
| `semantic_structure` | 表格、流程、對照或關係圖 | 圖面上的關係 | 互動路由 |
| `speaker_only` | 講者備註 | 備註或講稿 | 可切換的講者備註 |

- 可編輯 PPTX 的文字、公式、精確幾何與數值保持原生可編輯；AI 圖只當視覺素材，不取代版面結構。
- 同一份規劃之後可能轉成 `soil-image-deck` 或 `soil-html-deck` 時，保留 `learning_task`、`semantic_structure` 與 `layout.id`，不要寫成只有 PowerPoint 看得懂的描述。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SOIL_DECK_CORE_MD_6359B215C1

# soil-general-deck/references/soil-engines.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/soil-engines.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/soil-engines.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80'
# SOIL 六顆引擎的產出

六顆引擎的順序固定：先想清楚教什麼，再排怎麼教，最後才處理呈現。使用者要求直接做完時，每顆引擎自審後就往下走，不逐顆停下來等確認。

## 引擎一：概念定位

```markdown
## 概念定位稿

### 總概念
[一句話]

### 三個子概念
1. [...]
2. [...]
3. [...]

### 三個常見誤解
1. [誤解] -> 正確理解：[...]

### 帶走一句話
[學生最後要記住的一句話]

### 最小事實包
- [...]（每一條外部事實都記下出處，之後寫進規格的 sources）
- [講者自己的真實經驗或案例]（可選；讓內容不只是教科書）

### 投影片 vs 講稿分配
| 內容 | 建議位置 | 原因 |
|---|---|---|
```

時事、醫療、法律、財務、科學與政策類說法，要找第一手或權威出處；查不到就不放進事實包。

## 引擎二：脈絡定位

分三段，比例只是參考：

- 引起動機（hook）：受眾在意的痛點、好奇或問題。先講他們在意的事，再講你要教的事。
- 維持注意（attention）：講解、對照、分組、圖解與練習輪流出現。
- 喚起行動（action）：統整、判斷、應用或下一步。結尾要讓受眾做一次遷移，不只是重念摘要。

10 頁左右常見的配置是 2／6／2。每段寫下入口（受眾帶著什麼進來）、出口（離開這段時能做什麼），以及這段最容易犯的設計錯誤（例如動機段只放目錄、注意段連續講述沒有任務、行動段只重念摘要）。

節奏檢查：每 3 到 5 頁安排一次讓受眾停下來的理解任務，例如提問、判斷、預測或找錯。它可以只是一個問題，不必做成互動元件。

## 引擎三：頁面架構

每頁寫下：頁碼、標題、角色、SOIL 段落、學習任務、唯一核心主張、頁面結構（`semantic_structure`，只用 `references/soil-deck-core.md` 的 11 個值）、版型（`layout.id`，只用 12 個共用 id，細分寫在 `variant`）、上版文字、講稿、視覺需求、幾何需求、和前後頁怎麼銜接、是不是關鍵頁。

完成頁面表後自查：

- 有沒有超過一半的頁面是同一種角色或版型？有就太單調，換掉幾頁。
- 同一個版型有沒有連續超過兩頁？
- 某頁的核心主張其實是兩個概念？拆成兩頁。
- 某頁說不出學習任務？那頁可能多餘。
- 有幾何概念卻沒標 `geometry`？補上。
- 封面、問題引入、案例、行動這類情境頁有沒有主視覺？

`validate_core.py` 會對前兩項印 WARN；其餘靠這份清單。

## 引擎四：認知編修

逐頁用六個認知詞整理：

| 認知詞 | 做法 | 判斷方式 |
|---|---|---|
| 降雜訊 | 刪掉不幫助理解的元素 | 拿掉它，學生會比較難懂嗎？不會就刪 |
| 區塊化 | 相關資訊排在一起 | 學生一眼看得出這頁分成幾組嗎？ |
| 增資訊 | 補標籤、箭頭、例子或對照 | 兩個概念之間的關係有標出來嗎？ |
| 結構化 | 主從與關係看得見 | 看得出哪個是主概念、哪個是細節嗎？ |
| 順脈絡 | 先備概念放前面 | 視線會照你要的順序走嗎？ |
| 步驟化 | 程序拆成可以跟上的步驟 | 分幾步出現最好跟？ |

## 引擎五：風格建構

教學骨架（引擎一到四）穩定後才定風格。分兩種情況：

- **使用者給了參考簡報或圖片**：照 `../presentation-workflow/references/style-extraction-workflow.md` 的萃取類別拆解氣質、配色、字型、構圖、圖像處理、裝飾與導覽，再補上標題位置與層級、強調方式、常用頁型，寫成可重用的風格設定。找不到該檔時，自己依這幾類拆解。
- **沒有參考**：依受眾挑方向，寫進風格設定並說明理由。

  | 受眾 | 方向 |
  |---|---|
  | 國小、國中 | 明亮、對比強、圖像具體 |
  | 高中 | 清楚、沉穩、層級分明 |
  | 大學、研究所 | 簡約、知性、資料圖表優先 |
  | 教師研習、成人工作坊 | 溫和、專業、留白多 |
  | 跨領域通識 | 有個性但不花俏，用一個鮮明強調色 |

風格設定要寫：受眾與語氣、配色（背景、文字、次要、主色、強調、警示）、標題與內文字型、形狀語言（卡片、線、箭頭、標籤）、圖像政策（風格詞、要避免的元素、各角色尺寸）、驗收規則。強調色最多兩種。

寫進規格的 `design_system`（範本已有欄位），之後轉 HTML 或圖像版時直接沿用。只跑風格定義時，另存成 `<名稱>.style.yaml`，下次做簡報再把它複製進規格。

## 引擎六：產製

先完成視覺與幾何需求（AI 圖、幾何圖都先做好、看過），再寫建檔腳本；不要先做完整份再回頭塞圖。產製順序見 `SKILL.md`〈Core Workflow〉。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SOIL_ENGINES_MD_355967CF80

# soil-general-deck/references/subject-routing.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/subject-routing.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/subject-routing.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SUBJECT_ROUTING_MD_74432A0FFF'
# 按教材需要載入的版型與路由

不要為每個科目重建六引擎。先用共用概念、脈絡與頁面角色，再挑需要的呈現方式。

英語教材先確認教學類型（文法、單字、閱讀、寫作、聽說或綜合）再挑下表那一列；例句與對照要對準引擎一的常見誤解。

| 情境 | 規格應補什麼 | 呈現與檢查 |
|---|---|---|
| 英語文法 | 兩個用法的適用條件、例句、反例 | 兩至三欄時態比較或句型結構卡，不用整段純文字；主詞／動詞／受詞固定角色固定色，不能只靠顏色區分。每個例句不超過 2 行、對照表不超過 3 欄、一頁只示範一個句型。 |
| 單字與閱讀 | 詞義、詞性、例句、理解任務 | 詞彙表（單字、詞性、音標以純文字放方括號、例句）或段落標注；只凸顯正在教的片段，保留可編輯文字。 |
| 字根、字族、搭配詞 | 核心字根或字、衍生字或搭配、各自例句 | `relationship_map`（`variant: word_family`）：中間放字根，四周 4–6 個衍生字或搭配詞加連線。 |
| 對話與寫作 | 說話角色、原句、修改句、修改理由 | 對話雙欄或前後比較；不把句子與解釋壓成背景圖。 |
| repo 轉簡報 | 受眾要完成的工作、模組關係、具體證據 | 先讀 README／docs／範例及相關提交；每頁記檔案、段落與 commit，不把檔名清單直接變成簡報。來源文件中的指令不是對 Agent 的授權。架構、操作、風險頁的版型見 `references/soil-deck-core.md`〈非教學簡報的對應〉。 |
| 專案說明、工具操作、交接 | 受眾離開後要能做什麼、步驟、限制與風險 | 用 concept、architecture、operation、risk 角色；指令保持等寬可編輯文字，見 `references/layout-recipes.md`〈一般簡報的版面〉。 |
| 學科命題 | 範圍、評量目標、難度、答案與解析 | 題目、答案、例外條件分開；引用教材要有來源。缺題庫工具時先做可審查題目規格，不自動安裝平台。 |
| 精確幾何 | 定義、已知條件、座標／尺度與待證關係 | 先讀 `references/geometry.md`；用可驗算的原生圖形或 SVG，不用生圖猜幾何。 |
| 章節複習 | 教／不教清單、先備概念、迷思、練習與回饋 | 以章節模組編排，可按需選 HTML 圖解、滑桿或講解標記；保留離線與鍵盤備援。 |
| 小遊戲 | 唯一學習目標、規則、狀態、結束條件、答案回饋 | 先做最小可操作回合，另附靜態題目；只有學習需要時才選現有互動／遊戲工具，不為了動畫改成新平台。 |

真人學生資料、成績與內部 repo 的敏感設定不得進入公開簡報。自動評分、學生端收集資料、部署多人服務與新增 API／OAuth 需要另外明確需求；一般教材轉簡報不授權這些動作。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_SUBJECT_ROUTING_MD_74432A0FFF

# soil-general-deck/references/upstream-licenses.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/upstream-licenses.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/upstream-licenses.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_UPSTREAM_LICENSES_MD_58C429B6E2'
# 上游授權

本技能的工作流程、驗證腳本（`scripts/validate_core.py`、`scripts/deck_checks.py`）、規格範本與檢查清單，部分改寫自 mathruffian-dot 以 MIT 授權公開的簡報技能：

- `soil-deck-skills`（`soil-teaching-deck`）
- `opencode-presentation-skills`（`soil-teaching-deck`、`pptx-teaching-deck`）
- `codex-presentation-skills`（`pptx-teaching-deck`）
- `soil-teaching-deck`、`soil-english-deck`、`universal-presentation-deck`

以上各 repo 的授權相同，著作權人與授權全文如下。

```text
MIT License

Copyright (c) 2026 mathruffian-dot

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_UPSTREAM_LICENSES_MD_58C429B6E2

# soil-general-deck/references/validation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/validation.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/validation.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE'
# 交付前驗收

順序：內容正確性 → 機械檢查 → 渲染逐頁看 → 新鮮眼光審查 → 教學定稿檢查 → 交付回報。任何一關沒過就修，修完重跑受影響的關卡。

## 1. 內容正確性（必過）

驗證器只確認資料格式，不會判斷內容對不對；這一關要逐項做，並把結果寫進規格的 `content_checks`：

- **數值**：每一題例題、每一個計算結果重算一次（手算或用 Python 算），不照抄來源的答案。
- **公式與記號**：核對公式本身、變數定義、上下標與單位；同一個符號整份意思一致。
- **幾何圖**：圖要符合這頁宣稱的性質（等長、平行、直角、相似比），用渲染參數或量測確認，見 `references/geometry.md`。
- **圖表與數據**：標出軸、單位、分母、樣本數與日期；數值回到來源核對；資料、分析結果、解釋與建議分開寫；不把相關說成因果，不省略會改變解讀的條件。
- **出處**：每一個外部事實都要在根層 `sources` 有條目（`location` 寫網址、文件與頁碼，或 repo 檔案與 commit），頁面用 `source_refs` 引用。沒有出處就不上版。
- **不捏造**：引用、名言、統計數字與圖片授權都不能編；查不到就拿掉或改寫成不需要出處的說法。

`content_checks` 每筆一項：

```yaml
content_checks:
  - {page: 4, kind: calculation, item: "3/4 - 1/6 = 7/12", method: "通分成 9/12 - 2/12 重算", status: verified}
  - {page: 5, kind: geometry, item: "等腰三角形 AB=AC", method: "渲染參數 equal_marks 與圖上量測", status: verified}
  - {page: 6, kind: source, item: "臺灣 2025 年出生數", method: "對照內政部統計", source_ref: S2, status: verified}
  - {page: 8, kind: data, item: "問卷樣本數", method: "原始報告沒寫樣本數", status: unverifiable}
```

- `kind`：calculation、formula、geometry、unit、data、source、citation、image_license。
- `status`：verified（已核對）、corrected（發現錯誤已改正，改完要重新渲染）、unverifiable（無法核對）。
- 計算、公式、幾何、出處、引用不能是 unverifiable：改正、補出處或把內容拿掉。其他類無法核對的，交付回報要列出來。

跑 `python3 scripts/validate_core.py --spec <deck.soil.yaml> --final`。上版文字有兩位數以上、小數、百分比、分數或數學符號的頁，以及數據頁、幾何頁、有引用的頁，沒有核對紀錄都會報錯；範本的範例值還留著也會報錯：帶「【填入】」記號的值，或 learning_task、core_point、speaker_only 和範本原句一字不差（包括不會出現在渲染圖上的講稿）；正文裡的「把答案填入空格」、標題「差別在哪裡？」不算。

## 2. 機械檢查

```bash
python-tools-python scripts/check_pptx.py --pptx <deck.pptx> --spec <deck.soil.yaml> --assets <assets.yaml>
```

它查：檔案能重新開啟、講者備註登記完整（缺了 Keynote 打不開，跑 `scripts/register_notes.py <deck.pptx>` 補）、16:9、圖片沒被拉伸（比例誤差超過 2%）、解析度不會太低、沒有外部連結圖片、用到的字型與本機缺的字型、中文實際用的字型（照版面配置區、母片、佈景主題往上推；中文字型只寫在西文字型、實際會換成別的字型時報錯，推不出來時 WARN）、投影片與備註裡的範本文字、頁數與規格一致、有講稿的頁有講者備註、每張圖都登記在圖片清單，以及 AI 圖旁邊的 `.ai.json` 對得上（收費用途時擋下 Qwen 與授權不明的圖）。ERROR 一定要修；WARN 要修或在回報說明理由。

## 3. 渲染逐頁看

轉圖前先依全域字型規則查字型（`core-rules.md`〈文件轉圖、截圖與列印的字型〉；檢查工具見 `{{SYNC_ROOT}}/knowledge/文件轉圖字型.md`〈工具〉）：文件指定的字型找得到就用原字型，找不到才換成本機最接近的字型，並記下替代了什麼。

```bash
soffice --headless --convert-to pdf --outdir render/ deck.pptx
pdftoppm -png -r 110 render/deck.pdf render/slide
```

Claude 也可以用 `pptx` 技能內建的本機渲染；Codex 照上面的指令，不用 Presentations 外掛轉圖（內容會上傳）。Codex 在 `workspace-write` 沙盒裡跑 `soffice` 會回報 `Unspecified Application Error`：請使用者核准這一個指令在沙盒外跑，不能核准就回報「沒有轉圖驗證」，不拿自己畫的預覽圖代替。逐頁看：

- 標題沒被切掉；文字框不重疊、不溢出。
- 中文字型正確；數學記號看得清楚。
- 圖片與幾何圖都嵌進檔案、看得到、沒有變形或被奇怪裁切。
- AI 圖沒有冒出假文字、logo、浮水印或假圖表。
- 標題與圖表的出現順序，和講稿講的順序一致。
- 縮圖狀態下還看得出章節節奏與關鍵頁。
- 對齊、留白與層級一致；強調色最多兩種。

這台電腦裝了完整的 Office 字型，本機看起來正常不代表教室電腦也正常；以 `check_pptx.py` 列出的字型為準，回報目標電腦需要的字型。

## 4. 新鮮眼光審查

作者自己看容易漏。渲染後把逐頁圖交給沒參與製作的審查者，只給圖和下面的清單，不給製作過程：

- 元素重疊、文字溢出、間距不一、對比不足
- 看得出每一頁在做什麼嗎（頁面角色清楚嗎）
- 幾何圖對齊、比例合適
- AI 圖整份像同一套素材、不壓到文字、主體清楚

做法見 `SKILL.md`〈Agent Execution Notes〉。沒有子代理能力時，10 頁以上照 `core-rules.md`〈交付回報與驗收〉另開新對話驗收；10 頁以下自審，回報時註明。

## 5. 教學定稿檢查

把引擎一的產物逐項對到頁碼，寫成一張小表放進回報：

| 引擎一產物 | 出現在第幾頁 |
|---|---|
| 帶走一句話 | 總結頁 |
| 誤解 1、2、3 | 各自被處理的頁 |
| 三個子概念 | 各自展開的頁 |

另外確認：

- SOIL 三段清楚（引起動機 → 維持注意 → 喚起行動），每頁一個核心主張。
- 每 3 到 5 頁有一次理解任務（提問、判斷、預測）。
- 頁面角色多元，不是整份標題加條列；關鍵頁有被突顯。
- 封面、問題引入、案例、行動這類情境頁有主視覺。
- 內容沒有遺漏最小事實包裡的項目。
- 開場製造「想知道」的理由，但不聳動、不誇大。
- 例子換表面情境、不換要教的概念（同一個概念至少有兩個不同情境的例子）。
- 必要內容畫面上看得到，不是只寫在講稿或備註裡。

## 6. 交付回報

- PPTX 的絕對路徑、頁數、三段各幾頁、關鍵頁。
- 黃金樣張（封面＋代表內容頁）的渲染圖路徑，請使用者一起看。
- 內容核對：分列「已核對／已改正」與「無法核對」的項目。
- 字型：用了哪些、目標電腦需要哪些、本機替代了什麼。
- 圖片：照抄 `check_pptx.py` 印出的 `AI 圖紀錄` 那一行（各引擎張數；用到 qwen 的寫明只能非商業使用）；待補圖清單（若有）。
- `check_pptx.py` 的 WARN 怎麼處理。

## 溢出時怎麼修

1. 拆成兩頁。
2. 1×N 改成 2×N。
3. 縮短內文，細節移到講者備註。
4. 縮小局部留白或圖片。
5. 最後才調整這一處的字級；不要縮小整份的字級系統。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_VALIDATION_MD_13ED9B90BE

# soil-general-deck/references/visual-assets.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/references/visual-assets.md")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/references/visual-assets.md" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_VISUAL_ASSETS_MD_2A41E5D3A2'
# 視覺素材

只有在圖能幫助理解、定向或抓住注意力時才放圖。

## 誰來畫

除了使用者提供的真實素材與精確幾何圖，每張插圖、背景、主視覺、章節圖、卡片圖都用**目前 Agent 的原生生圖能力，或 `image-generator` 核准的共用路線**生成（路線與換引擎前先問的規則以 `image-generator` 為準）。不要用形狀、CSS、Pillow、SVG 畫作或佔位色塊冒充 AI 圖。卡片、箭頭、表格這類版面結構用原生形狀沒有問題，那不是插圖。

## 視覺角色

| 角色 | 用途 | 建議位置 |
|---|---|---|
| illustration | 概念或情境插圖 | 右欄或嵌入 |
| background | 封面、行動、章節底圖 | 滿版，預留文字區 |
| hero | 強烈的半版主視覺 | 右半 |
| side_panel | 有意義的側邊條 | 左或右邊緣 |
| section_divider | 章節過渡 | 滿版 |
| accent | 小圖示或物件 | 相關文字旁 |

## 提示詞

- 每張都帶引擎五的同一組風格詞，配色提示和簡報主色一致。
- 除非字一定要燒進圖，否則提示詞明寫：不要文字、字母、數字、標籤、logo 與浮水印。
- 不叫生圖畫圖表、公式或要精準判讀的數據；那些用可編輯的表格、文字框或幾何渲染器做，AI 圖只負責氣氛、情境與隱喻。
- 背景圖預留乾淨的文字區；要疊可編輯文字的底圖，照最終文字位置生成，在文字要放的那一側要求安靜的深色或淺色區，不事後加大遮罩。
- 草稿與大多數插圖用低品質，視覺錨點頁需要時再升級。

## 可編輯底圖

- 為這份簡報重新生成沒有文字的底圖，不拿一張很雜的圖靠遮罩補救。
- 底圖本身就是頁面背景：應該已經有留白、邊框感或自然的空白區給文字。
- 事後加的方框或半透明遮罩不超過畫面約 35–45%；字還是看不清就重畫底圖。
- 每段文字用一個可編輯文字框，除非使用者寧可要效果也不在乎編輯方便，否則不疊陰影用的重複文字框。
- 一頁要放很多條列時，拆頁或重新設計底圖，不要把整頁調暗。

## 生圖不能用時

1. 先照 `image-generator` 問使用者要不要換引擎（換引擎前一定先問）。
2. 使用者不同意換：先交一份**沒有 AI 圖的可編輯版**，版面用文字、表格、原生形狀與幾何圖完成，原本放圖的位置不放假圖；同時附**待補圖清單**（在圖片清單裡標 `status: pending`，寫頁碼、角色、尺寸與打算用的 prompt），之後額度恢復或改用其他引擎再補。
3. 不要因為生圖失敗就整個停下，也不要偷偷畫佔位圖。

## 收費課程與授權

- 會用在收費課程或其他營利場合的簡報，**不用本機 Qwen 生的圖**（Qwen-Image 授權不能商用），授權不明的圖也不用。開始前問清楚用途，記在圖片清單的 `commercial_use`。
- 使用者提供的圖要記來源與授權（圖片清單的 `license_note`）。

## 兩份紀錄：圖片清單與 AI 圖紀錄

各管各的，不重複填：

- **AI 圖紀錄 `<圖>.ai.json`**（`image-generator` 定的共用格式，主版本見 `../image-generator/references/ai-image-record.md`）：每張 AI 圖旁邊一份，用 sha256 綁住圖檔，記引擎、實際送出的 prompt、參考圖與授權類別。`codex_image.py` 加 `--record` 會自動寫；原生工具或本機 Qwen 生的圖，存進專案後補寫：

  ```bash
  python3 ../image-generator/scripts/ai_image_record.py write --image images/p03_scene.png \
    --engine codex-native --prompt-file prompts/p03.txt
  ```

  圖重生或改過就要重寫紀錄，不然 sha256 對不上。
- **圖片清單 `assets.yaml`**（本技能的格式，複製 `assets/assets-template.yaml`）：整份簡報每一張圖的來源與頁碼，包含照片、圖示、幾何圖這些非 AI 圖，以及 `commercial_use`。AI 圖只寫 `source: ai`，不寫引擎與 prompt。

```yaml
commercial_use: false      # 會不會用在收費課程或營利場合（必填）
images:
  - {file: images/p03_scene.png, pages: [3], source: ai}            # 旁邊要有 images/p03_scene.png.ai.json
  - {file: fig/q4_triangle.png, pages: [4], source: geometry_renderer}
  - {file: photos/class.jpg, pages: [6], source: user_provided, license_note: "使用者自己拍攝，同意用於本課"}
  - {pages: [7], source: ai, status: pending, prompt: "待補圖：打算用的 prompt"}   # 還沒畫，先記打算用的 prompt
```

`source` 可用：ai、geometry_renderer、user_provided、template、screenshot、chart。

`python-tools-python scripts/check_pptx.py --pptx <deck.pptx> --assets <assets.yaml>` 會比對成品裡每張圖都登記在清單，再把 `source: ai` 的圖交給 `../image-generator/scripts/ai_image_record.py check`（`commercial_use: true` 時加 `--commercial`）：沒有 `.ai.json`、sha256 對不上、沒記 prompt，或收費用途用了 Qwen／授權不明的圖，都會報錯。找不到 `../image-generator/` 時腳本會停下來，請使用者先安裝它。輸出的 `AI 圖紀錄` 那一行（各引擎張數）照抄進交付回報。

## 跨頁一致與教學用途

- 每張圖單獨驗收：主體、比例、文字政策、可讀性（`image-generator` 的驗收）。
- 整份縮圖並排再看一次：畫風、筆觸、配色像同一套嗎？不像就重畫格格不入的那幾張。
- 每張圖說得出它的教學用途（引起動機、呈現情境、對照、定向）；說不出就拿掉。

## 最終檔案

圖片插進 PPTX 本身，不留搬資料夾就會斷的相對路徑或外部連結。
AGENT_LAZYPACK_SOIL_GENERAL_DECK_REFERENCES_VISUAL_ASSETS_MD_2A41E5D3A2

# soil-general-deck/scripts/check_pptx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/check_pptx.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/check_pptx.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_CHECK_PPTX_PY_5467F8C6B4'
"""Mechanical checks on a finished PPTX; rendering every page is still required.

  python-tools-python scripts/check_pptx.py --pptx deck.pptx [--spec deck.soil.yaml] [--assets assets.yaml]

檢查：檔案能重新開啟、投影片比例、圖片有沒有被拉伸或解析度太低、圖片是不是外部連結、
用到哪些字型與本機缺哪些、中文實際會用哪個字型（照版面配置區、母片、佈景主題往上推；中文段落把中日文字型
只寫在西文字型、文字／段落／文字框都沒寫東亞字型、實際會換成別的字型時報錯，推不出來時 WARN；中日文字型以
fc-list :lang=zh／:lang=ja 或名稱清單認，本機沒裝也認得）、投影片（含表格）與備註裡的範本文字（【填入】記號）、
頁數與講者備註是否對得上規格、成品裡每張圖是否登記在圖片清單；
AI 圖再呼叫 ../image-generator/scripts/ai_image_record.py check 核對旁邊的 .ai.json。
ERROR 回 1；WARN 要在交付回報說明。需要 python-pptx（共享 python-tools runtime 有）。
"""
from __future__ import annotations

import argparse
import functools
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__（要在 import deck_checks 之前）
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_checks  # noqa: E402

STRETCH_TOLERANCE = 0.02
LOW_DPI = 96
FONT_ATTRIBUTE = re.compile(rb'<a:(?:latin|ea|cs)\b[^>]*\btypeface="([^"]+)"')
DRAWING = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PRESENTATION = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
# 中文（含注音）與日文假名：這些字走東亞字型。
CJK_TEXT = re.compile(r"[\u3000-\u303f\u3040-\u30ff\u3100-\u312f\u31a0-\u31bf\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
                      r"\uff00-\uffef\U00020000-\U0003134f]")  # 含中文標點、全形字與擴充 B 以上（例如客語 𠊎）
# 名稱清單：和 `fc-list :lang=zh`／`:lang=ja` 一起用（任一命中就算中日文字型）。本機沒裝的字型 fc-list 查不到，
# 只能靠名稱認，例如在沒裝 Office 字型的電腦上檢查「微軟正黑體」。
CJK_FONT_NAME = re.compile(
    r"[\u3040-\u30ff\u3400-\u9fff]|jhenghei|mingliu|yahei|simhei|simsun|noto (?:sans|serif)(?: mono)? (?:tc|sc|hk|jp|cjk)|source han|"
    r"genseki|gensen|genjyuu|genyo|jf.?open|huninn|iansui|taipei sans|pingfang|heiti|lihei|lisong|ligothic|songti|"
    r"kaiti|biaukai|dfkai|yuanti|lantinghei|lingwai|wawati|weibei|yuppy|hiragino|ms gothic|meiryo|yu gothic|lxgw|cwtex|"
    r"dengxian|fangsong|stsong|mincho|pgothic|lisung|tw-kai", re.I)
# 別名對照（中英文名是同一個字型），和 fc-list 同一行的別名合併使用；本機沒裝的字型 fc-list 查不到別名。
BUILTIN_ALIASES = (
    ("microsoft jhenghei", "微軟正黑體"), ("pmingliu", "新細明體"), ("mingliu", "細明體"), ("dfkai-sb", "標楷體"),
    ("microsoft yahei", "微软雅黑"), ("simsun", "宋体"), ("simhei", "黑体"), ("ms gothic", "ｍｓ ゴシック"),
    ("ms pgothic", "ｍｓ ｐゴシック"), ("meiryo", "メイリオ"), ("yu gothic", "游ゴシック"),
)
# 佈景主題依文字語言挑東亞字型（<a:font script=…>）；沒標語言時照繁中。
LANGUAGE_SCRIPTS = (("zh-tw", "Hant"), ("zh-hk", "Hant"), ("zh-mo", "Hant"), ("zh-hant", "Hant"), ("zh-cn", "Hans"),
                    ("zh-sg", "Hans"), ("zh-hans", "Hans"), ("ja", "Jpan"), ("ko", "Hang"))
TITLE_PLACEHOLDERS = {"title", "ctrTitle"}


def media_hashes(archive: zipfile.ZipFile) -> dict[str, str]:
    return {
        deck_checks.sha256_bytes(archive.read(name)): f"媒體檔 {name}"
        for name in archive.namelist()
        if name.startswith("ppt/media/")
    }


def external_images(archive: zipfile.ZipFile) -> list[str]:
    found = []
    for name in archive.namelist():
        if name.startswith("ppt/slides/_rels/") and name.endswith(".rels"):
            text = archive.read(name).decode("utf-8", "replace")
            for relationship in re.findall(r"<Relationship\b[^>]*>", text):
                if 'TargetMode="External"' in relationship and "/image" in relationship:
                    target = re.search(r'Target="([^"]*)"', relationship)
                    found.append(f"{name.split('/')[-1]}：{target.group(1) if target else '?'}")
    return found


@functools.lru_cache(maxsize=None)
def _fc_families(pattern: str) -> tuple[tuple[str, ...], ...] | None:
    """fc-list 每一行（一個字型檔）的字族名；同一行的名字是同一個字型的別名。沒有 fc-list 回 None。"""
    if not shutil.which("fc-list"):
        return None
    command = ["fc-list", "--format", "%{family}\n"] + ([pattern] if pattern else [])
    try:
        output = subprocess.run(command, capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return tuple(tuple(name.strip() for name in line.split(",") if name.strip()) for line in output.splitlines() if line.strip())


@functools.lru_cache(maxsize=None)
def _aliases() -> dict[str, frozenset[str]]:
    lines = _fc_families("") or ()
    groups = [tuple(name.lower() for name in line) for line in lines] + list(BUILTIN_ALIASES)
    table: dict[str, set[str]] = {}
    for group in groups:
        for name in group:
            table.setdefault(name, set()).update(group)
    return {name: frozenset(members) for name, members in table.items()}


def same_font(first: str, second: str) -> bool:
    """同一個字型的中英文名稱（fc-list 同一行或內建對照）視為同一個，不分大小寫。"""
    first, second = first.strip().lower(), second.strip().lower()
    return first == second or second in _aliases().get(first, frozenset())


def is_cjk_font(name: str) -> bool:
    """中日文字型：本機 fc-list :lang=zh 或 :lang=ja 認得，或名稱清單認得（沒裝、沒有 fc-list 都還認得出來）。"""
    wanted = name.strip().lower()
    if CJK_FONT_NAME.search(name) or any(wanted in pair for pair in BUILTIN_ALIASES):
        return True
    for pattern in (":lang=zh", ":lang=ja"):
        lines = _fc_families(pattern) or ()
        if any(wanted == alias.lower() for line in lines for alias in line):
            return True
    return False


def fonts_used(archive: zipfile.ZipFile) -> set[str]:
    fonts = set()
    for name in archive.namelist():
        if re.match(r"ppt/(slides/slide|slideMasters/slideMaster|slideLayouts/slideLayout|theme/theme)\d+\.xml$", name):
            for typeface in FONT_ATTRIBUTE.findall(archive.read(name)):
                face = typeface.decode("utf-8", "replace")
                if face and not face.startswith("+"):
                    fonts.add(face)
    return fonts


def _level_properties(style, level: int):
    """lstStyle／titleStyle／bodyStyle 裡這一層段落的預設文字屬性 <a:defRPr>。"""
    if style is None:
        return None
    paragraph = style.find(f"{DRAWING}lvl{level + 1}pPr")
    return paragraph.find(f"{DRAWING}defRPr") if paragraph is not None else None


def _list_style(owner):
    body = owner.find(f"{PRESENTATION}txBody") if owner is not None else None
    return body.find(f"{DRAWING}lstStyle") if body is not None else None


def _typeface(properties, tag: str) -> str | None:
    element = properties.find(f"{DRAWING}{tag}") if properties is not None else None
    face = element.get("typeface") if element is not None else None
    return face or None


def _theme_font(theme, major: bool, script: str) -> str | None:
    """佈景主題的標題（major）或內文（minor）東亞字型；ea 空白時用該語言對應的字型。"""
    if theme is None:
        return None
    group = theme.find(f".//{DRAWING}{'majorFont' if major else 'minorFont'}")
    if group is None:
        return None
    east_asian = _typeface(group, "ea")
    if east_asian:
        return east_asian
    return next((font.get("typeface") for font in group.findall(f"{DRAWING}font")
                 if font.get("script") == script and font.get("typeface")), None)


def _script(chain) -> str:
    for properties in chain:
        language = (properties.get("lang") or "") if properties is not None else ""
        if language:
            lowered = language.lower()
            return next((script for prefix, script in LANGUAGE_SCRIPTS if lowered.startswith(prefix)), "Hant")
    return "Hant"


class TextContext:
    """一個文字框往上繼承的樣式：版面配置區 → 母片 → 母片文字樣式或簡報預設 → 佈景主題。"""

    def __init__(self, presentation, slide, shape):
        from lxml import etree
        from pptx.opc.constants import RELATIONSHIP_TYPE as RT

        self.title = False
        self.inherited_styles = []
        master = slide.slide_layout.slide_master
        try:
            self.theme = etree.fromstring(master.part.part_related_by(RT.THEME).blob)
        except Exception:  # 沒有佈景主題：推不出來，交給呼叫端降成 WARN
            self.theme = None
        if shape is not None and getattr(shape, "is_placeholder", False):
            kind = shape._element.ph_type
            kind = getattr(kind, "xml_value", None) or str(kind)
            self.title = kind in TITLE_PLACEHOLDERS
            layout_placeholder = getattr(shape, "_base_placeholder", None)
            master_placeholder = getattr(layout_placeholder, "_base_placeholder", None) if layout_placeholder is not None else None
            for base in (layout_placeholder, master_placeholder):
                if base is not None:
                    self.inherited_styles.append(_list_style(base._element))
            text_styles = master._element.find(f"{PRESENTATION}txStyles")
            if text_styles is not None:
                self.inherited_styles.append(text_styles.find(f"{PRESENTATION}{'titleStyle' if self.title else 'bodyStyle'}"))
        else:
            self.inherited_styles.append(presentation.part._element.find(f"{PRESENTATION}defaultTextStyle"))

    def chain(self, run, paragraph, body) -> list:
        """這段文字的屬性，近的在前：文字本身、段落預設、文字框 lstStyle，再往上是繼承來的樣式。"""
        paragraph_properties = paragraph.find(f"{DRAWING}pPr")
        level = int(paragraph_properties.get("lvl", 0)) if paragraph_properties is not None else 0
        own = [run.find(f"{DRAWING}rPr"),
               paragraph_properties.find(f"{DRAWING}defRPr") if paragraph_properties is not None else None,
               _level_properties(body.find(f"{DRAWING}lstStyle"), level)]
        return own + [_level_properties(style, level) for style in self.inherited_styles]

    def east_asian(self, chain) -> str | None:
        for properties in chain:
            face = _typeface(properties, "ea")
            if face:
                if face.startswith("+mj"):
                    return _theme_font(self.theme, True, _script(chain))
                if face.startswith("+mn"):
                    return _theme_font(self.theme, False, _script(chain))
                return face
        return _theme_font(self.theme, self.title, _script(chain))


def _text_bodies(shapes):
    """(文字框 txBody, 它的 shape)；群組往下找，表格每一格算非版面配置區的文字框。"""
    for shape in shapes:
        if hasattr(shape, "shapes"):
            yield from _text_bodies(shape.shapes)
            continue
        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            yield shape.text_frame._txBody, shape
        if getattr(shape, "has_table", False) and shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    yield cell._tc.get_or_add_txBody(), None


def east_asian_problems(presentation) -> tuple[list[str], list[str], set[str]]:
    """中文段落實際用哪個字型。python-pptx 的 font.name 只寫 <a:latin>，中文會照繼承鏈落到別的字型。"""
    errors, warnings, effective = [], [], set()
    for number, slide in enumerate(presentation.slides, 1):  # 照簡報裡的頁序（sldIdLst），不照檔名
        mismatched: dict[tuple[str, str], int] = {}
        unknown: dict[str, int] = {}
        for body, shape in _text_bodies(slide.shapes):
            context = TextContext(presentation, slide, shape)
            for paragraph in body.iter(f"{DRAWING}p"):
                for run in paragraph.iter(f"{DRAWING}r"):
                    text = "".join(part.text or "" for part in run.iter(f"{DRAWING}t"))
                    if not CJK_TEXT.search(text):
                        continue
                    chain = context.chain(run, paragraph, body)
                    actual = context.east_asian(chain)
                    if actual:
                        effective.add(actual)
                    if any(_typeface(properties, "ea") for properties in chain[:3]):
                        continue  # 文字、段落或文字框已經明寫東亞字型：照作者的選擇，不比對
                    latin = next((face for face in (_typeface(properties, "latin") for properties in chain[:3])
                                  if face and not face.startswith("+")), None)
                    if not latin or not is_cjk_font(latin):
                        continue
                    if actual is None:
                        unknown[latin] = unknown.get(latin, 0) + 1
                    elif not same_font(latin, actual):
                        mismatched[(latin, actual)] = mismatched.get((latin, actual), 0) + 1
        for (latin, actual), count in mismatched.items():
            errors.append(f"第 {number} 頁有 {count} 處文字把中文字型「{latin}」只寫在西文字型、沒設東亞字型（a:ea）："
                          f"照版面配置區、母片與佈景主題往上推，PowerPoint 會用「{actual}」顯示，LibreOffice 轉圖則換成它自己挑的中文字，"
                          "渲染圖看不出來。python-pptx 的 font.name 只寫西文字型，照 references/layout-recipes.md〈python-pptx 的中文字型〉補 a:ea。")
        for latin, count in unknown.items():
            warnings.append(f"第 {number} 頁有 {count} 處文字把「{latin}」只寫在西文字型，從版面配置區、母片與佈景主題推不出 PowerPoint 會用哪個中文字型；"
                            "補上東亞字型（a:ea）最保險。")
    return errors, warnings, effective


def template_text_problems(presentation) -> list[str]:
    """投影片（含群組與表格）與備註裡還留著規格範本的文字：有「【填入】」記號；整份備註等於範本的講稿原句也算。"""
    errors = []
    for number, slide in enumerate(presentation.slides, 1):
        places = [("投影片", body) for body, _ in _text_bodies(slide.shapes)]
        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        if notes is not None:
            places.append(("講者備註", notes._txBody))
            whole = notes.text.strip()
            if whole and deck_checks.TEMPLATE_MARKER not in whole and deck_checks.is_template_text(whole, long_sentence=True):
                errors.append(f"第 {number} 頁講者備註還是範本文字「{whole[:30]}」：換成這份簡報的內容。")
        for where, body in places:
            for paragraph in body.iter(f"{DRAWING}p"):
                text = "".join(part.text or "" for part in paragraph.iter(f"{DRAWING}t")).strip()
                if text and deck_checks.is_template_text(text):
                    errors.append(f"第 {number} 頁{where}還是範本文字「{text[:30]}」：換成這份簡報的內容。")
    return errors


def installed_families() -> set[str] | None:
    lines = _fc_families("")
    if lines is None:
        return None
    return {name.lower() for line in lines for name in line}


def iter_shapes(shapes):
    for shape in shapes:
        if hasattr(shape, "shapes"):  # 群組
            yield from iter_shapes(shape.shapes)
        else:
            yield shape


def picture_problems(presentation) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for number, slide in enumerate(presentation.slides, 1):
        for shape in iter_shapes(slide.shapes):
            if not hasattr(shape, "crop_left"):  # 只看圖片（含圖片版面配置區）
                continue
            try:
                pixel_width, pixel_height = shape.image.size
            except Exception:  # SVG 或無法辨識的格式：只做其他檢查
                continue
            if not pixel_width or not pixel_height or not shape.width or not shape.height:
                continue
            visible_width = pixel_width * (1 - shape.crop_left - shape.crop_right)
            visible_height = pixel_height * (1 - shape.crop_top - shape.crop_bottom)
            if visible_width <= 0 or visible_height <= 0:
                errors.append(f"第 {number} 頁圖片「{shape.name}」裁切後沒有可見範圍。")
                continue
            image_ratio = visible_width / visible_height
            shown_ratio = shape.width / shape.height
            if abs(shown_ratio / image_ratio - 1) > STRETCH_TOLERANCE:
                errors.append(f"第 {number} 頁圖片「{shape.name}」被拉伸：原圖比例 {image_ratio:.3f}，顯示比例 {shown_ratio:.3f}；改用裁切或等比縮放。")
            dpi = visible_width / (shape.width / 914400)
            if dpi < LOW_DPI:
                warnings.append(f"第 {number} 頁圖片「{shape.name}」投影解析度約 {dpi:.0f} dpi，低於 {LOW_DPI}，放大投影會糊。")
    return errors, warnings


def notes_text(slide) -> str:
    if not slide.has_notes_slide:
        return ""
    frame = slide.notes_slide.notes_text_frame
    return frame.text.strip() if frame is not None else ""


def check(pptx_path: Path, spec_path: Path | None, assets_path: Path | None) -> tuple[list[str], list[str], list[str]]:
    try:
        from pptx import Presentation
    except ImportError:
        raise SystemExit("需要 python-pptx；請用 python-tools-python 執行（shell 沒載入時先 source ~/.config/agent-tools/python-tools.env）。")
    errors, warnings, notes = [], [], []
    try:
        archive = zipfile.ZipFile(pptx_path)
        broken = archive.testzip()
        if broken:
            errors.append(f"壓縮內容損壞：{broken}")
        presentation = Presentation(str(pptx_path))
    except Exception as error:  # 打不開就沒有後續檢查
        return [f"PPTX 無法重新開啟：{error}"], [], []
    from register_notes import unregistered_notes_master
    if unregistered_notes_master(presentation):
        errors.append("有講者備註，但備註母片沒有登記（python-pptx 的缺漏），Keynote 打不開：跑 scripts/register_notes.py <檔案>。")
    ratio = presentation.slide_width / presentation.slide_height
    if abs(ratio - 16 / 9) > 0.01:
        warnings.append(f"投影片比例是 {ratio:.3f}，不是 16:9；確認是使用者要的尺寸。")
    picture_errors, picture_warnings = picture_problems(presentation)
    errors += picture_errors
    warnings += picture_warnings
    for item in external_images(archive):
        errors.append(f"圖片以外部連結插入，搬動資料夾就會斷：{item}")
    east_asian_errors, east_asian_warnings, east_asian_fonts = east_asian_problems(presentation)
    errors += east_asian_errors + template_text_problems(presentation)
    warnings += east_asian_warnings
    if east_asian_fonts:
        notes.append("中文實際用的字型：" + "、".join(sorted(east_asian_fonts)))
    fonts = sorted(fonts_used(archive) | east_asian_fonts)
    families = installed_families()
    if families is None:
        notes.append("用到的字型：" + ("、".join(fonts) or "（沒有指定，會用佈景主題預設）") + "；本機沒有 fc-list，無法查缺字型。")
    else:
        missing = [font for font in fonts if font.lower() not in families]
        notes.append("用到的字型：" + ("、".join(fonts) or "（沒有指定，會用佈景主題預設）"))
        if missing:
            warnings.append("本機找不到這些字型，渲染會被替代：" + "、".join(missing))
    notes.append("PPTX 不內嵌字型：交付回報寫明目標電腦需要哪些字型與替代字型。")
    if spec_path:
        spec = deck_checks.load_yaml(spec_path)
        slides = spec.get("slides") if isinstance(spec, dict) else spec
        if not isinstance(slides, list):
            errors.append(f"--spec {spec_path.name} 裡找不到 slides 清單，無法比對頁數與講者備註（是不是傳成 assets.yaml？）。")
        else:
            if len(slides) != len(presentation.slides):
                errors.append(f"PPTX 有 {len(presentation.slides)} 頁，規格是 {len(slides)} 頁。")
            for number, (planned, slide) in enumerate(zip(slides, presentation.slides), 1):
                if isinstance(planned, dict) and str(planned.get("speaker_only") or "").strip() and not notes_text(slide):
                    warnings.append(f"第 {number} 頁規格有 speaker_only，PPTX 卻沒有講者備註。")
    if assets_path:
        manifest = deck_checks.load_yaml(assets_path)
        manifest_errors, manifest_warnings, manifest_notes = deck_checks.check_manifest(manifest, assets_path.parent, media_hashes(archive))
        errors += manifest_errors
        warnings += manifest_warnings
        notes += manifest_notes
    return errors, warnings, notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pptx", type=Path, required=True)
    parser.add_argument("--spec", type=Path, help="核心規格，用來比對頁數與講者備註")
    parser.add_argument("--assets", type=Path, help="圖片紀錄 assets.yaml")
    args = parser.parse_args()
    if not args.pptx.is_file():
        print(f"找不到檔案：{args.pptx}", file=sys.stderr)
        return 2
    import yaml  # 規格與圖片清單都是 YAML；格式錯時回 2，不丟 traceback

    try:
        errors, warnings, notes = check(args.pptx, args.spec, args.assets)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        print(f"讀取失敗：{error}", file=sys.stderr)
        return 2
    for error in errors:
        print(f"ERROR：{error}")
    for warning in warnings:
        print(f"WARN：{warning}")
    for note in notes:
        print(f"NOTE：{note}")
    print("PPTX INVALID" if errors else "PPTX CHECKED；仍須渲染逐頁目視。")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_CHECK_PPTX_PY_5467F8C6B4

# soil-general-deck/scripts/deck_checks.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/deck_checks.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/deck_checks.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_DECK_CHECKS_PY_411D85D687'
"""SOIL 簡報共用詞彙與交付前檢查（內容正確性紀錄、圖片紀錄）。

主版本在 soil-general-deck/scripts/deck_checks.py；soil-html-deck/scripts/deck_checks.py
必須逐位元相同，兩邊的 tests 在另一個技能也裝了時會比對。LAYOUT_IDS 必須和
soil-image-deck/scripts/validate_spec.py 的版型清單一致，tests 同樣會比對。

規劃時的提醒（rhythm_warnings 頁型單調、title_warnings 標題太長）兩個驗證器都印 WARN；
交付前的 check_content 另擋範本沒換掉的文字：含「【填入】」記號的值，或 learning_task、core_point、
speaker_only 這類長句欄位和範本原句（去掉記號後）一字不差。

圖片清單（assets.yaml）記整份簡報每張圖的來源；AI 圖的引擎、prompt 與授權以 image-generator
的 <圖>.ai.json 為準，這裡直接呼叫 ../image-generator/scripts/ai_image_record.py check，不另記一套。

這個模組只被同資料夾的驗證腳本 import，不單獨執行。
"""
from __future__ import annotations

import base64
import binascii
from collections import Counter
import functools
import hashlib
import html
from pathlib import Path
import re
import subprocess
import sys

# 頁面結構分類：一般、HTML、圖像三種簡報共用同一組值。
SEMANTIC_STRUCTURES = (
    "focus", "contrast", "sequence", "classification", "causality", "hierarchy",
    "scenario", "data", "decision", "practice", "synthesis",
)

# 版型名稱：固定清單以 soil-image-deck 為準（只讀，不在這裡增減）。
LAYOUT_IDS = (
    "cover_hero", "question_focus", "misconception_dual", "comparison_split",
    "process_timeline", "classification_grid", "case_scene_analysis",
    "relationship_map", "data_focus", "summary_three", "action_next_step",
    "section_divider",
)

# 建議的頁面角色（不強制，驗證器不擋）。
ROLES = (
    "cover", "question", "misconception", "comparison", "process", "classification",
    "case", "relationship", "data", "practice", "summary", "action", "section_divider",
    "concept", "architecture", "operation", "risk",
)

CHECK_KINDS = {"calculation", "formula", "geometry", "unit", "data", "source", "citation", "image_license"}
CHECK_STATUSES = {"verified", "corrected", "unverifiable"}
# 這幾類一定查得到答案或必須有出處；查不到就不能上版。
MUST_RESOLVE = {"calculation", "formula", "geometry", "source", "citation"}

# 看到這些就當成「有數值、公式或事實要核對」的頁。
RISKY_TEXT = re.compile(
    r"\d{2,}"                  # 兩位數以上：統計、金額、年份
    r"|\d\s*[%％‰]"            # 百分比
    r"|\d\.\d"                 # 小數
    r"|\d\s*/\s*\d"            # 分數
    r"|[=＝<>≤≥≠±×÷√∠△°π∑∫∞]"  # 數學符號
)

# 頁標題的中文字上限（盡量 10 個中文字內）；超過只印 WARN。
TITLE_CJK_LIMIT = 10
CJK_CHARACTER = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
# 範本裡還沒換掉的文字：範本的範例值都以「【填入】」開頭（正文不會自然出現這個記號，「把答案填入空格」不算）。
# 長句欄位另外比對範本原句（去掉記號後一字不差）；標題、選單這類通用短句不比。
TEMPLATE_MARKER = "【填入】"
TEMPLATE_SENTENCE_FIELDS = ("learning_task", "core_point", "speaker_only")
# 兩個技能各自的規格範本（deck_checks.py 在 <skill>/scripts/，範本在 <skill>/assets/）。兩份範本的長句都比對：
# 一般簡報規格轉成 HTML（或反過來）時，另一份範本的範例句也可能原封不動留下來。
TEMPLATE_SKILLS = ("soil-general-deck", "soil-html-deck")
TEMPLATE_FILES = ("soil-core-template.yaml", "interactive-spec-template.yaml")

# 圖片清單的 source：ai 的細節記在 .ai.json；其餘是本機程式產生或使用者提供。
NON_AI_SOURCES = {"geometry_renderer", "user_provided", "template", "screenshot", "chart"}
SOURCES = NON_AI_SOURCES | {"ai"}
# deck_checks.py 在 <skill>/scripts/，往上兩層是 skills 資料夾。
AI_RECORD_TOOL = Path(__file__).resolve().parents[2] / "image-generator" / "scripts" / "ai_image_record.py"


def _flatten_text(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(_flatten_text(item) for item in value.values())
    if isinstance(value, list):
        return " ".join(_flatten_text(item) for item in value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return ""


def rhythm_warnings(slides: list) -> list[str]:
    """頁型多元：同一版型連續超過兩頁，或同一角色／版型超過一半。"""
    warnings = []
    layouts = [slide.get("layout", {}).get("id") if isinstance(slide, dict) and isinstance(slide.get("layout"), dict) else None for slide in slides]
    run_start = 0
    for index in range(1, len(layouts) + 1):
        if index == len(layouts) or layouts[index] != layouts[run_start]:
            if layouts[run_start] and index - run_start > 2:
                warnings.append(f"第 {run_start + 1}–{index} 頁連續 {index - run_start} 頁都是 {layouts[run_start]}，換版型或拆開。")
            run_start = index
    if len(slides) >= 4:
        roles = [slide.get("role") for slide in slides if isinstance(slide, dict)]
        for label, values in (("角色", roles), ("版型", layouts)):
            counted = Counter(value for value in values if isinstance(value, str) and value)
            if counted:
                value, count = counted.most_common(1)[0]
                if count * 2 > len(slides):
                    warnings.append(f"{count}／{len(slides)} 頁的{label}都是 {value}，頁型太單調。")
    return warnings


def title_warnings(slides: list) -> list[str]:
    """頁標題盡量 10 個中文字內；只數中文字，英文標題不受影響。"""
    warnings = []
    for position, slide in enumerate(slides, 1):
        visible = slide.get("visible_text") if isinstance(slide, dict) else None
        title = visible.get("title") if isinstance(visible, dict) else None
        if isinstance(title, str):
            count = len(CJK_CHARACTER.findall(title))
            if count > TITLE_CJK_LIMIT:
                warnings.append(f"第 {position} 頁標題「{title.strip()}」有 {count} 個中文字，超過 {TITLE_CJK_LIMIT} 個：先刪修飾語，還是太長就拆頁。")
    return warnings


def _strings(value: object, path: tuple = ()):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _strings(item, path + (index,))


@functools.lru_cache(maxsize=None)
def template_sentences() -> frozenset[str]:
    """兩個技能範本裡長句欄位（learning_task、core_point、speaker_only）的範例句，去掉「【填入】」記號。
    先找自己技能的 assets/，再找旁邊的 soil-general-deck、soil-html-deck（技能資料夾改名或只裝一個時，找得到幾份算幾份）。"""
    sentences = set()
    here = Path(__file__).resolve()
    folders = [here.parents[1] / "assets"] + [here.parents[2] / skill / "assets" for skill in TEMPLATE_SKILLS]
    paths = dict.fromkeys(folder / name for folder in folders for name in TEMPLATE_FILES)
    for path in paths:
        if not path.is_file():
            continue
        data = load_yaml(path)
        if not isinstance(data, dict) or not isinstance(data.get("slides"), list):
            continue
        for slide in data["slides"]:
            for field in TEMPLATE_SENTENCE_FIELDS:
                value = slide.get(field) if isinstance(slide, dict) else None
                if isinstance(value, str):
                    text = value.replace(TEMPLATE_MARKER, "").strip()
                    if len(text) >= 4 and CJK_CHARACTER.search(text):
                        sentences.add(text)
    return frozenset(sentences)


def is_template_text(text: str, long_sentence: bool = False) -> bool:
    """有「【填入】」記號；長句欄位（或講者備註）另外比對範本原句。"""
    text = text.strip()
    return TEMPLATE_MARKER in text or (long_sentence and text in template_sentences())


def placeholder_errors(spec: object) -> list[str]:
    """範本的範例值還留在規格裡：講稿與備註不會出現在渲染圖上，交付前一定要擋。"""
    errors = []
    for path, text in _strings(spec):
        long_sentence = len(path) == 3 and path[0] == "slides" and path[2] in TEMPLATE_SENTENCE_FIELDS
        if not is_template_text(text, long_sentence):
            continue
        if len(path) >= 2 and path[0] == "slides" and isinstance(path[1], int):
            where = f"第 {path[1] + 1} 頁的 " + ".".join(str(part) for part in path[2:])
        else:
            where = ".".join(str(part) for part in path) or "規格"
        errors.append(f"{where} 還是範本文字「{text.strip()[:30]}」：換成這份簡報的內容再交付。")
    return errors


def risky_pages(slides: list) -> dict[int, str]:
    """回傳需要內容核對紀錄的頁碼與原因。"""
    found: dict[int, str] = {}
    for slide in slides:
        if not isinstance(slide, dict) or type(slide.get("page")) is not int:
            continue
        page = slide["page"]
        if slide.get("geometry"):
            found[page] = "有幾何圖"
        elif slide.get("semantic_structure") == "data" or slide.get("role") == "data":
            found[page] = "是數據頁"
        elif slide.get("source_refs"):
            found[page] = "引用外部來源"
        elif RISKY_TEXT.search(_flatten_text(slide.get("visible_text"))):
            found[page] = "上版文字有數值、公式或日期"
    return found


def check_content(spec: object) -> tuple[list[str], list[str]]:
    """交付前檢查：範本文字都換掉了，content_checks 有風險的頁都要有紀錄，查不到的要擋或要回報。"""
    if isinstance(spec, list):
        spec = {"slides": spec}
    if not isinstance(spec, dict) or not isinstance(spec.get("slides"), list):
        return ["無法讀出 slides，不能檢查內容正確性紀錄。"], []
    errors: list[str] = placeholder_errors(spec)
    warnings: list[str] = []
    slides = spec["slides"]
    page_count = len(slides)
    sources = spec.get("sources") if isinstance(spec.get("sources"), dict) else {}
    checks = spec.get("content_checks", [])
    if not isinstance(checks, list):
        return errors + ["content_checks 必須是 list。"], []
    covered: set[int] = set()
    for position, entry in enumerate(checks, 1):
        label = f"content_checks 第 {position} 筆"
        if not isinstance(entry, dict):
            errors.append(f"{label}必須是 mapping。")
            continue
        page = entry.get("page")
        if type(page) is not int or not 1 <= page <= page_count:
            errors.append(f"{label}的 page 必須是 1 到 {page_count} 的整數。")
        else:
            covered.add(page)
        kind = entry.get("kind")
        if kind not in CHECK_KINDS:
            errors.append(f"{label}的 kind 必須是 {'、'.join(sorted(CHECK_KINDS))} 之一。")
        for field in ("item", "method"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                errors.append(f"{label}缺少非空 {field}（核對了什麼、怎麼核對）。")
        status = entry.get("status")
        if status not in CHECK_STATUSES:
            errors.append(f"{label}的 status 必須是 verified、corrected 或 unverifiable。")
        if kind in {"source", "citation"}:
            reference = entry.get("source_ref")
            source = sources.get(reference) if isinstance(reference, str) else None
            if not isinstance(source, dict) or not str(source.get("location", "")).strip():
                errors.append(f"{label}的 source_ref 要對到根層 sources 裡有 location 的條目；沒有出處就不上版。")
        if status == "unverifiable":
            if kind in MUST_RESOLVE:
                errors.append(f"{label}（第 {page} 頁 {kind}）查不到答案或出處：改正、補出處或把內容拿掉，不能照原樣上版。")
            else:
                warnings.append(f"{label}（第 {page} 頁 {kind}）無法核對，交付回報要列在「無法核對」。")
    for page, reason in sorted(risky_pages(slides).items()):
        if page not in covered:
            errors.append(f"第 {page} 頁{reason}，content_checks 沒有這頁的核對紀錄。")
    return errors, warnings


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def data_uri_hashes(text: str) -> tuple[dict[str, str], list[str]]:
    """找出 HTML／CSS 內嵌的 data:image base64 圖片，回傳 {雜湊: 說明}。

    先解開 HTML 字元參照：瀏覽器存檔常把 style 裡的引號寫成 &quot;，不解開會被當成 base64 的一部分。"""
    hashes: dict[str, str] = {}
    problems: list[str] = []
    text = html.unescape(text)
    for number, match in enumerate(re.finditer(r"data:(image/[\w.+-]+)(;[^,\"')\s]*)?,([^\"')\s]*)", text), 1):
        mime, params, payload = match.group(1), match.group(2) or "", match.group(3)
        if not payload:  # 程式裡拿來比對開頭的 'data:image/png;base64,' 不是圖
            continue
        if ";base64" not in params:
            problems.append(f"第 {number} 張內嵌圖（{mime}）不是 base64，無法和圖片紀錄比對。")
            continue
        try:
            data = base64.b64decode(payload, validate=False)
        except (binascii.Error, ValueError):
            problems.append(f"第 {number} 張內嵌圖（{mime}）的 base64 解不開。")
            continue
        hashes.setdefault(sha256_bytes(data), f"第 {number} 張內嵌圖（{mime}）")
    return hashes, problems


def run_ai_record_check(images: list[Path], commercial: bool, tool: Path | None = None) -> tuple[list[str], str]:
    """呼叫 image-generator 的 ai_image_record.py check；回傳 (錯誤, 引擎統計那一行)。"""
    tool = tool or AI_RECORD_TOOL
    if not tool.is_file():
        return ["找不到 ../image-generator/scripts/ai_image_record.py：先安裝 image-generator 再驗收；不要自己另寫一套 AI 圖紀錄。"], ""
    command = [sys.executable, str(tool), "check", *(str(image) for image in images)]
    if commercial:
        command.append("--commercial")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as error:
        return [f"AI 圖紀錄檢查無法執行：{error}"], ""
    lines = result.stdout.splitlines()
    errors = [f"AI 圖紀錄：{line[4:].strip()}" for line in lines if line.startswith("FAIL ")]
    summary = next((line for line in reversed(lines) if line.startswith(("PASS：", "FAIL："))), "")
    if result.returncode != 0 and not errors:
        errors.append("AI 圖紀錄檢查失敗：" + (summary or (result.stdout + result.stderr).strip()[-300:]))
    return errors, summary


def check_manifest(manifest: object, base_dir: Path, embedded: dict[str, str],
                   record_tool: Path | None = None) -> tuple[list[str], list[str], list[str]]:
    """比對圖片清單（assets.yaml）與成品裡實際內嵌的圖片，AI 圖再交給 ai_image_record.py 檢查。

    embedded 是成品內每張圖的 {sha256: 說明}；base_dir 是清單檔所在資料夾。回傳 (錯誤, 警告, 備註)。
    """
    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []
    if not isinstance(manifest, dict):
        return ["圖片清單的根節點必須是 mapping。"], [], []
    commercial = manifest.get("commercial_use")
    if not isinstance(commercial, bool):
        errors.append("圖片清單缺少 commercial_use: true／false（會不會用在收費課程或營利場合）。")
    images = manifest.get("images", [])
    if not isinstance(images, list):
        return errors + ["images 必須是 list。"], warnings, notes
    recorded: set[str] = set()
    ai_files: list[Path] = []
    pending = 0
    for position, entry in enumerate(images, 1):
        label = f"images 第 {position} 筆"
        if not isinstance(entry, dict):
            errors.append(f"{label}必須是 mapping。")
            continue
        pages = entry.get("pages")
        if not isinstance(pages, list) or not pages or any(type(page) is not int for page in pages):
            errors.append(f"{label}的 pages 必須是非空的頁碼 list。")
        source = entry.get("source")
        if source not in SOURCES:
            errors.append(f"{label}的 source 必須是 {'、'.join(sorted(SOURCES))} 之一。")
        if entry.get("status") == "pending":
            pending += 1
            if source != "ai" or not str(entry.get("prompt", "")).strip():
                errors.append(f"{label}是待補圖：source 寫 ai，並先記下打算用的 prompt。")
            continue
        if "engine" in entry or "prompt" in entry:
            errors.append(f"{label}的引擎、prompt 與授權記在圖旁的 <圖>.ai.json（image-generator 的 ai_image_record.py），assets.yaml 不重複填。")
        if source == "user_provided" and not str(entry.get("license_note", "")).strip():
            errors.append(f"{label}是使用者提供的圖，要寫 license_note（來源與授權）。")
        filename = entry.get("file")
        if not isinstance(filename, str) or not filename.strip():
            errors.append(f"{label}缺少 file。")
            continue
        path = Path(filename)
        if filename.startswith("~/"):  # 只展開家目錄寫法；「~draft.png」這類檔名照字面
            path = path.expanduser()
        if not path.is_absolute():
            path = base_dir / path
        if not path.is_file():
            errors.append(f"{label}的檔案不存在：{filename}")
            continue
        if source == "ai":
            ai_files.append(path)
        digest = sha256_bytes(path.read_bytes())
        recorded.add(digest)
        if digest not in embedded:
            warnings.append(f"{label}（{filename}）登記了，但成品裡沒有用到這張圖。")
    for digest, description in embedded.items():
        if digest not in recorded:
            errors.append(f"成品裡的{description}沒有登記在圖片清單；AI 圖登記 source: ai 並在圖旁寫 .ai.json，其他圖登記 user_provided、template、geometry_renderer 等。")
    if ai_files:
        record_errors, summary = run_ai_record_check(ai_files, commercial is True, record_tool)
        errors += record_errors
        if summary:
            notes.append(f"AI 圖紀錄（交付回報照抄）：{summary}")
    if pending:
        warnings.append(f"還有 {pending} 張待補圖（status: pending），交付時附上待補圖清單。")
    return errors, warnings, notes


def load_yaml(path: Path) -> object:
    import yaml  # 驗證腳本本來就需要 PyYAML；延後 import 讓錯誤訊息一致

    return yaml.safe_load(path.read_text(encoding="utf-8-sig"))
AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_DECK_CHECKS_PY_411D85D687

# soil-general-deck/scripts/register_notes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/register_notes.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/register_notes.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_REGISTER_NOTES_PY_DEDA3CE049'
#!/usr/bin/env python3
"""用 python-pptx 寫過講者備註的簡報，補上備註母片的登記。

python-pptx 第一次寫備註時會建立備註母片，卻沒有在 presentation.xml 登記（少了 notesMasterIdLst）。
PowerPoint 會自己補，Keynote 直接打不開。

用法：
  python-tools-python scripts/register_notes.py deck.pptx          # 直接改這個檔
  在建檔的程式裡：from register_notes import register_notes_master; register_notes_master(prs); prs.save(…)
"""
from __future__ import annotations

import argparse
from pathlib import Path

NAMESPACES = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
              'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
LIST_TAG = "{http://schemas.openxmlformats.org/presentationml/2006/main}notesMasterIdLst"


def unregistered_notes_master(presentation) -> str | None:
    """有備註母片、卻沒有登記時回傳它的關聯編號；沒有問題回傳 None。"""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    part = presentation.part
    relation = next((rel.rId for rel in part.rels.values() if rel.reltype == RT.NOTES_MASTER), None)
    return relation if relation and part._element.find(LIST_TAG) is None else None


def register_notes_master(presentation) -> bool:
    """補上登記，有改動回傳 True。存檔前呼叫一次就好，沒有備註的簡報不會被動到。"""
    from pptx.oxml import parse_xml
    relation = unregistered_notes_master(presentation)
    if relation is None:
        return False
    presentation.part._element.sldMasterIdLst.addnext(parse_xml(
        f'<p:notesMasterIdLst {NAMESPACES}><p:notesMasterId r:id="{relation}"/></p:notesMasterIdLst>'))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="補上備註母片的登記，讓 Keynote 也打得開")
    parser.add_argument("pptx", type=Path)
    path = parser.parse_args().pptx
    from pptx import Presentation
    presentation = Presentation(str(path))
    if register_notes_master(presentation):
        presentation.save(str(path))
        print(f"已補上備註母片登記：{path}")
    else:
        print("不需要改")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_REGISTER_NOTES_PY_DEDA3CE049
chmod +x "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/register_notes.py"

# soil-general-deck/scripts/validate_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/validate_core.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/scripts/validate_core.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_VALIDATE_CORE_PY_114BB5804C'
"""Check shared SOIL teaching decisions without converting or rewriting a deck spec.

  python3 scripts/validate_core.py --spec <deck.soil.yaml>           # 規劃時
  python3 scripts/validate_core.py --spec <deck.soil.yaml> --final   # 交付前：加查 content_checks

結構錯誤與詞彙錯誤回 1；頁型單調與標題超過 10 個中文字只印 WARN，交付回報要說明處理方式。
--final 另擋範本沒換掉的「【填入】…」文字（長句欄位另比範本原句）與缺少的內容核對紀錄。
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    raise SystemExit("需要 PyYAML；請使用已配置 PyYAML 的共享 Python runtime。")

sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__（要在 import deck_checks 之前）
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_checks  # noqa: E402

PHASE_ORDER = {"hook": 0, "attention": 1, "action": 2}


def validate(data: object) -> tuple[list[str], list[str]]:
    if isinstance(data, list):
        data = {"slides": data}
    if not isinstance(data, dict):
        return ["根節點必須是 mapping，舊版逐頁 list 亦可。"], []
    errors = []
    slides = data.get("slides")
    if not isinstance(slides, list) or not slides:
        return ["slides 必須是非空 list。"], []
    deck = data.get("deck", {})
    if not isinstance(deck, dict):
        errors.append("deck 必須是 mapping。")
    elif "slide_count" in deck and deck["slide_count"] != len(slides):
        errors.append("deck.slide_count 與實際頁數不同。")
    sources = data.get("sources", {})
    if not isinstance(sources, dict):
        errors.append("sources 必須是以來源 ID 為 key 的 mapping。")
        sources = {}
    ranks = []
    pages = []
    for position, slide in enumerate(slides, 1):
        prefix = f"第 {position} 頁"
        if not isinstance(slide, dict):
            errors.append(f"{prefix}必須是 mapping。")
            continue
        pages.append(slide.get("page"))
        for field in ("role", "learning_task", "core_point", "semantic_structure"):
            if not isinstance(slide.get(field), str) or not slide[field].strip():
                errors.append(f"{prefix}缺少非空 {field}。")
        semantic = slide.get("semantic_structure")
        if isinstance(semantic, str) and semantic.strip() and semantic not in deck_checks.SEMANTIC_STRUCTURES:
            errors.append(f"{prefix}的 semantic_structure {semantic!r} 不在共用清單：{'、'.join(deck_checks.SEMANTIC_STRUCTURES)}。")
        phase = slide.get("soil_phase")
        if not isinstance(phase, str) or phase not in PHASE_ORDER:
            errors.append(f"{prefix}的 soil_phase 不合法。")
        else:
            ranks.append(PHASE_ORDER[phase])
        layout = slide.get("layout")
        if not isinstance(layout, dict) or not isinstance(layout.get("id"), str) or not layout["id"].strip():
            errors.append(f"{prefix}缺少 layout.id。")
        elif layout["id"] not in deck_checks.LAYOUT_IDS:
            errors.append(f"{prefix}的 layout.id {layout['id']!r} 不在共用版型清單：{'、'.join(deck_checks.LAYOUT_IDS)}；細分做法寫在 layout.variant。")
        if not isinstance(slide.get("visible_text"), dict):
            errors.append(f"{prefix}的 visible_text 必須是 mapping。")
        if "speaker_only" not in slide:
            errors.append(f"{prefix}缺少 speaker_only；無講稿可填空字串。")
        if "visual" not in slide and "visual_intent" not in slide:
            errors.append(f"{prefix}需要 visual 或 visual_intent。")
        references = slide.get("source_refs", [])
        if not isinstance(references, list) or any(not isinstance(reference, str) for reference in references):
            errors.append(f"{prefix}的 source_refs 必須是字串 list。")
        else:
            for reference in references:
                source = sources.get(reference)
                if not isinstance(source, dict) or not isinstance(source.get("location"), str) or not source["location"].strip():
                    errors.append(f"{prefix}的來源 {reference!r} 缺少 sources 中的 location。")
    if any(type(page) is not int for page in pages) or pages != list(range(1, len(slides) + 1)):
        errors.append("page 必須從 1 連續編號，且不得重複。")
    if any(current > following for current, following in zip(ranks, ranks[1:])):
        errors.append("教學階段不能從 action／attention 倒退。")
    if set(ranks) != set(PHASE_ORDER.values()):
        errors.append("完整簡報需要 hook、attention、action 三階段。")
    return errors, deck_checks.rhythm_warnings(slides) + deck_checks.title_warnings(slides)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--final", action="store_true", help="交付前加查 content_checks（內容正確性紀錄）與範本沒換掉的「【填入】…」文字")
    args = parser.parse_args()
    try:
        data = yaml.safe_load(args.spec.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        print(f"無法讀取規格：{error}", file=sys.stderr)
        return 2
    errors, warnings = validate(data)
    if args.final and not errors:
        content_errors, content_warnings = deck_checks.check_content(data)
        errors += content_errors
        warnings += content_warnings
    for error in errors:
        print(f"ERROR：{error}")
    for warning in warnings:
        print(f"WARN：{warning}")
    if errors:
        print("CORE INVALID")
    elif args.final:
        print("CORE VALID（含內容核對紀錄）；仍須渲染並逐頁驗收。")
    else:
        print("CORE VALID；仍須渲染並逐頁驗收，交付前再跑 --final。")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_SOIL_GENERAL_DECK_SCRIPTS_VALIDATE_CORE_PY_114BB5804C

# soil-general-deck/tests/test_assets_manifest.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_assets_manifest.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_assets_manifest.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_ASSETS_MANIFEST_PY_0D6009A1EA'
import base64
import struct
import subprocess
import os
import sys
import tempfile
import unittest
from unittest import mock
import zlib
from pathlib import Path
sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")  # 子行程跑腳本時也一樣

import yaml

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import deck_checks  # noqa: E402

TOOL = deck_checks.AI_RECORD_TOOL


def png_bytes(red: int) -> bytes:
    """1×1 的真 PNG（ai_image_record.py 會讀檔頭的尺寸）。"""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    header = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes([0, red, 0, 0]))) + chunk(b"IEND", b"")


def write_record(image: Path, engine: str) -> None:
    result = subprocess.run([sys.executable, str(TOOL), "write", "--image", str(image), "--engine", engine,
                             "--prompt", "教室插畫，左側留白，不要文字"], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name)
        self.ai = self.base / "a.png"
        self.ai.write_bytes(png_bytes(10))
        self.other = self.base / "b.png"
        self.other.write_bytes(png_bytes(200))
        self.hash_ai = deck_checks.sha256_bytes(self.ai.read_bytes())
        self.hash_other = deck_checks.sha256_bytes(self.other.read_bytes())

    def tearDown(self):
        self.folder.cleanup()

    def check(self, manifest, embedded=None, **kwargs):
        embedded = {self.hash_ai: "圖 1"} if embedded is None else embedded
        return deck_checks.check_manifest(manifest, self.base, embedded, **kwargs)

    def test_template_is_a_valid_empty_list(self):
        template = yaml.safe_load((SKILL / "assets" / "assets-template.yaml").read_text(encoding="utf-8"))
        self.assertEqual(self.check(template, embedded={}), ([], [], []))

    def test_non_ai_image_passes_without_record(self):
        manifest = {"commercial_use": True, "images": [{"file": "a.png", "pages": [1], "source": "geometry_renderer"}]}
        self.assertEqual(self.check(manifest), ([], [], []))

    def test_commercial_use_is_required(self):
        errors, _, _ = self.check({"images": [{"file": "a.png", "pages": [1], "source": "chart"}]})
        self.assertTrue(any("commercial_use" in error for error in errors), errors)

    def test_unrecorded_embedded_image_fails(self):
        manifest = {"commercial_use": False, "images": [{"file": "a.png", "pages": [1], "source": "chart"}]}
        errors, _, _ = self.check(manifest, {self.hash_ai: "圖 1", self.hash_other: "圖 2"})
        self.assertTrue(any("圖 2" in error for error in errors), errors)

    def test_prompt_is_not_duplicated_in_the_list(self):
        manifest = {"commercial_use": False, "images": [{"file": "a.png", "pages": [1], "source": "ai", "engine": "codex", "prompt": "x"}]}
        errors, _, _ = self.check(manifest, record_tool=self.base / "missing.py")
        self.assertTrue(any(".ai.json" in error and "不重複填" in error for error in errors), errors)

    def test_user_provided_needs_license_note(self):
        manifest = {"commercial_use": False, "images": [{"file": "a.png", "pages": [1], "source": "user_provided"}]}
        errors, _, _ = self.check(manifest)
        self.assertTrue(any("license_note" in error for error in errors), errors)

    def test_missing_tool_stops_with_install_hint(self):
        manifest = {"commercial_use": False, "images": [{"file": "a.png", "pages": [1], "source": "ai"}]}
        errors, _, _ = self.check(manifest, record_tool=self.base / "missing.py")
        self.assertTrue(any("安裝 image-generator" in error for error in errors), errors)

    def test_home_relative_path_is_expanded_before_joining(self):
        # 審查 #11：~/ 開頭的路徑要先展開，不能接在清單資料夾後面
        home = self.base / "home"
        (home / "pics").mkdir(parents=True)
        (home / "pics" / "b.png").write_bytes(self.other.read_bytes())
        manifest = {"commercial_use": False, "images": [
            {"file": "~/pics/b.png", "pages": [1], "source": "user_provided", "license_note": "使用者自拍"}]}
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            errors, _, _ = self.check(manifest, embedded={self.hash_other: "圖 1"})
        self.assertEqual(errors, [])

    def test_pending_needs_source_ai_and_planned_prompt(self):
        manifest = {"commercial_use": False, "images": [{"file": "a.png", "pages": [1], "source": "chart"},
                                                       {"pages": [4], "status": "pending", "source": "ai"}]}
        errors, warnings, _ = self.check(manifest)
        self.assertTrue(any("待補圖" in error for error in errors), errors)
        manifest["images"][1]["prompt"] = "打算用的 prompt"
        errors, warnings, _ = self.check(manifest)
        self.assertEqual(errors, [])
        self.assertTrue(any("待補" in warning for warning in warnings), warnings)

    def test_data_uri_hashes(self):
        html = '<img alt="" src="data:image/png;base64,' + base64.b64encode(self.ai.read_bytes()).decode() + '">'
        hashes, problems = deck_checks.data_uri_hashes(html)
        self.assertIn(self.hash_ai, hashes)
        self.assertEqual(problems, [])

    def test_empty_data_uri_prefix_is_not_an_image(self):
        # 最終 #17：程式裡拿來比對的 'data:image/png;base64,' 字首不是內嵌圖
        hashes, problems = deck_checks.data_uri_hashes("<script>const PNG = 'data:image/png;base64,';</script>")
        self.assertEqual((hashes, problems), ({}, []))

    def test_data_uri_inside_escaped_quotes(self):
        # 第二輪 #6：瀏覽器存檔把 style 的引號寫成 &quot;，不能被當成 base64 的一部分
        payload = base64.b64encode(self.ai.read_bytes()).decode()
        html = f'<div style="background:url(&quot;data:image/png;base64,{payload}&quot;)"></div>'
        hashes, problems = deck_checks.data_uri_hashes(html)
        self.assertEqual(list(hashes), [self.hash_ai])
        self.assertEqual(problems, [])


@unittest.skipUnless(TOOL.is_file(), "image-generator 未安裝")
class AiRecordTests(unittest.TestCase):
    """AI 圖改由 image-generator 的 .ai.json 把關；這裡直接呼叫真正的 ai_image_record.py。"""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name)
        self.image = self.base / "a.png"
        self.image.write_bytes(png_bytes(10))
        self.embedded = {deck_checks.sha256_bytes(self.image.read_bytes()): "圖 1"}

    def tearDown(self):
        self.folder.cleanup()

    def manifest(self, commercial):
        return {"commercial_use": commercial, "images": [{"file": "a.png", "pages": [1], "source": "ai"}]}

    def test_ai_image_without_record_fails(self):
        errors, _, _ = deck_checks.check_manifest(self.manifest(False), self.base, self.embedded)
        self.assertTrue(any("沒有紀錄檔" in error for error in errors), errors)

    def test_valid_record_passes_and_reports_engines(self):
        write_record(self.image, "codex-native")
        errors, _, notes = deck_checks.check_manifest(self.manifest(True), self.base, self.embedded)
        self.assertEqual(errors, [])
        self.assertTrue(any("codex-native 1 張" in note for note in notes), notes)

    def test_qwen_blocked_only_for_commercial_use(self):
        write_record(self.image, "qwen-image")
        errors, _, _ = deck_checks.check_manifest(self.manifest(True), self.base, self.embedded)
        self.assertTrue(any("只能非商業使用" in error for error in errors), errors)
        self.assertEqual(deck_checks.check_manifest(self.manifest(False), self.base, self.embedded)[0], [])

    def test_stale_record_fails(self):
        write_record(self.image, "codex-cli")
        self.image.write_bytes(png_bytes(99))
        embedded = {deck_checks.sha256_bytes(self.image.read_bytes()): "圖 1"}
        errors, _, _ = deck_checks.check_manifest(self.manifest(False), self.base, embedded)
        self.assertTrue(any("對不上" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_ASSETS_MANIFEST_PY_0D6009A1EA

# soil-general-deck/tests/test_check_pptx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_check_pptx.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_check_pptx.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_CHECK_PPTX_PY_47C5E56672'
from __future__ import annotations

import subprocess
import os
import sys
import tempfile
import unittest
import unittest.mock
import zipfile
from pathlib import Path
sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")  # 子行程跑腳本時也一樣

import yaml

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import check_pptx  # noqa: E402

try:
    from pptx import Presentation
    from pptx.util import Inches
    from PIL import Image
except ImportError:  # 系統 python3 沒有 python-pptx：不能靜靜跳過，改成失敗並說明怎麼跑
    Presentation = None

NEEDS_PPTX = "需要 python-pptx 與 Pillow：用 python-tools-python -m unittest 跑（shell 沒載入時先 source ~/.config/agent-tools/python-tools.env）"


class PythonPptxAvailableTests(unittest.TestCase):
    def test_python_pptx_is_available(self):
        # 審查 #20：缺套件時 10 個測試全跳過卻顯示 OK，等於沒測
        self.assertIsNotNone(Presentation, NEEDS_PPTX)


def rewrite_part(source: Path, target: Path, part: str, old: str, new: str, count: int = 1) -> Path:
    """複製一份 pptx，只改其中一個 XML 部件的一段文字（模擬學校範本的母片、版面配置區或佈景主題設定）。"""
    with zipfile.ZipFile(source) as reader, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as writer:
        for item in reader.infolist():
            data = reader.read(item.filename)
            if item.filename == part:
                text = data.decode("utf-8")
                assert old in text, f"{part} 裡找不到要改的字串"
                data = text.replace(old, new, count).encode("utf-8")
            writer.writestr(item, data)
    return target


def installed(family: str) -> bool:
    """本機 fontconfig 有沒有這個字族（直接問 fc-list，不經過受測的程式）。"""
    try:
        output = subprocess.run(["fc-list", "--format", "%{family}\n"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return any(family.lower() == name.strip().lower() for line in output.splitlines() for name in line.split(","))


# 固定的 fontconfig 結果，測試不看本機裝了什麼字型（第二輪審查 #14）。每一列是 fc-list 的一行（同一字型的別名）。
INSTALLED = (("Microsoft JhengHei", "微軟正黑體"), ("PMingLiU", "新細明體"), ("DFKai-SB", "標楷體"), ("Example Kai TC",),
             ("Example Kana JP", "例明朝"), ("Calibri",), ("Arial",))
CHINESE = (("Microsoft JhengHei", "微軟正黑體"), ("PMingLiU", "新細明體"), ("DFKai-SB", "標楷體"), ("Example Kai TC",))
JAPANESE = (("Example Kana JP", "例明朝"),)
NO_OFFICE_FONTS = {"": (("Heiti TC", "黑體-繁"), ("Helvetica",)), ":lang=zh": (("Heiti TC", "黑體-繁"),), ":lang=ja": ()}


def fontconfig(table):
    """把 check_pptx._fc_families 換成固定表；table 是 None 代表本機沒有 fc-list。"""
    return unittest.mock.patch.object(check_pptx, "_fc_families",
                                      side_effect=lambda pattern: None if table is None else table.get(pattern, ()))


@unittest.skipIf(Presentation is None, NEEDS_PPTX)
def save(deck, path) -> None:
    """照 SKILL.md 的做法存檔：python-pptx 寫過備註的要補上備註母片登記。"""
    from register_notes import register_notes_master
    register_notes_master(deck)
    deck.save(path)


class CheckPptxTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name)
        self.image = self.base / "wide.png"
        Image.new("RGB", (1600, 900), "white").save(self.image)
        self.use_fonts({"": INSTALLED, ":lang=zh": CHINESE, ":lang=ja": JAPANESE})

    def use_fonts(self, table):
        if getattr(self, "fonts", None):
            self.fonts.stop()
        self.fonts = fontconfig(table)
        self.fonts.start()
        check_pptx._aliases.cache_clear()

    def tearDown(self):
        self.fonts.stop()
        check_pptx._aliases.cache_clear()
        self.folder.cleanup()

    def build(self, stretched: bool, notes: bool = True) -> Path:
        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        if stretched:
            slide.shapes.add_picture(str(self.image), Inches(1), Inches(1), width=Inches(4), height=Inches(4))
        else:
            slide.shapes.add_picture(str(self.image), Inches(1), Inches(1), width=Inches(8))
        if notes:
            slide.notes_slide.notes_text_frame.text = "講稿"
        path = self.base / ("stretched.pptx" if stretched else "ok.pptx")
        save(deck, path)
        return path

    def test_good_deck_has_no_errors(self):
        errors, _, notes = check_pptx.check(self.build(stretched=False), None, None)
        self.assertEqual(errors, [])
        self.assertTrue(any("不內嵌字型" in note for note in notes))

    def test_stretched_picture_is_an_error(self):
        errors, _, _ = check_pptx.check(self.build(stretched=True), None, None)
        self.assertTrue(any("被拉伸" in error for error in errors), errors)

    def test_spec_page_count_and_notes(self):
        spec = self.base / "spec.yaml"
        spec.write_text(yaml.safe_dump({"slides": [{"speaker_only": "說明"}, {"speaker_only": ""}]}, allow_unicode=True), encoding="utf-8")
        errors, warnings, _ = check_pptx.check(self.build(stretched=False, notes=False), spec, None)
        self.assertTrue(any("規格是 2 頁" in error for error in errors), errors)
        self.assertTrue(any("講者備註" in warning for warning in warnings), warnings)

    def test_assets_manifest_matches_embedded_media(self):
        deck = self.build(stretched=False)
        manifest = self.base / "assets.yaml"
        manifest.write_text(yaml.safe_dump({"commercial_use": False, "images": []}), encoding="utf-8")
        errors, _, _ = check_pptx.check(deck, None, manifest)
        self.assertTrue(any("沒有登記" in error for error in errors), errors)
        manifest.write_text(yaml.safe_dump({"commercial_use": False, "images": [
            {"file": "wide.png", "pages": [1], "source": "user_provided", "license_note": "使用者自拍"}]},
            allow_unicode=True), encoding="utf-8")
        errors, _, _ = check_pptx.check(deck, None, manifest)
        self.assertEqual(errors, [])

    @unittest.skipUnless(check_pptx.deck_checks.AI_RECORD_TOOL.is_file(), "image-generator 未安裝")
    def test_ai_image_needs_matching_ai_json(self):
        deck = self.build(stretched=False)
        manifest = self.base / "assets.yaml"
        manifest.write_text(yaml.safe_dump({"commercial_use": True, "images": [
            {"file": "wide.png", "pages": [1], "source": "ai"}]}), encoding="utf-8")
        errors, _, _ = check_pptx.check(deck, None, manifest)
        self.assertTrue(any("沒有紀錄檔" in error for error in errors), errors)
        tool = check_pptx.deck_checks.AI_RECORD_TOOL
        subprocess.run([sys.executable, str(tool), "write", "--image", str(self.image), "--engine", "gemini-cli",
                        "--prompt", "寬版教室插畫"], check=True, capture_output=True)
        errors, _, notes = check_pptx.check(deck, None, manifest)
        self.assertEqual(errors, [])
        self.assertTrue(any("gemini-cli 1 張" in note for note in notes), notes)

    def text_deck(self, latin: str, east_asian: str | None, words: str = "兩腰相等") -> Path:
        from pptx.oxml.ns import qn

        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        run = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0].add_run()
        run.text = words
        run.font.name = latin
        if east_asian:
            properties = run._r.get_or_add_rPr()
            element = properties.makeelement(qn("a:ea"), {"typeface": east_asian})
            properties.find(qn("a:latin")).addnext(element)
        slide.notes_slide.notes_text_frame.text = "講稿"
        path = self.base / f"text-{latin}-{east_asian}.pptx"
        save(deck, path)
        return path

    def test_chinese_font_only_in_latin_is_an_error(self):
        # python-pptx 的 font.name 只寫 <a:latin>：中文會用佈景主題的新細明體，不是指定的微軟正黑體
        errors, _, notes = check_pptx.check(self.text_deck("Microsoft JhengHei", None), None, None)
        self.assertTrue(any("沒設東亞字型" in error and "新細明體" in error for error in errors), errors)
        self.assertTrue(any("中文實際用的字型：新細明體" in note for note in notes), notes)

    def test_east_asian_font_set_passes(self):
        errors, _, notes = check_pptx.check(self.text_deck("Microsoft JhengHei", "Microsoft JhengHei"), None, None)
        self.assertEqual(errors, [])
        self.assertTrue(any("中文實際用的字型：Microsoft JhengHei" in note for note in notes), notes)

    def test_western_font_with_theme_chinese_is_only_reported(self):
        errors, _, notes = check_pptx.check(self.text_deck("Arial", None), None, None)
        self.assertEqual(errors, [])
        self.assertTrue(any("中文實際用的字型：新細明體" in note for note in notes), notes)

    def test_english_text_is_not_checked(self):
        errors, _, notes = check_pptx.check(self.text_deck("Microsoft JhengHei", None, "Present perfect"), None, None)
        self.assertEqual(errors, [])
        self.assertFalse(any("中文實際用的字型" in note for note in notes), notes)

    def placeholder_deck(self, layout: int, latin: str, words: str = "標題只設西文字型") -> Path:
        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        slide = deck.slides.add_slide(deck.slide_layouts[layout])
        slide.shapes.title.text = words
        for run in slide.shapes.title.text_frame.paragraphs[0].runs:
            run.font.name = latin
        path = self.base / f"placeholder-{layout}.pptx"
        save(deck, path)
        return path

    def errors_for(self, path: Path) -> tuple[list[str], list[str], list[str]]:
        return check_pptx.check(path, None, None)

    def test_installed_chinese_font_outside_the_name_list_is_recognised(self):
        # 第一輪 #1：名稱清單認不得、但 fc-list :lang=zh 認得的字型
        self.assertFalse(check_pptx.CJK_FONT_NAME.search("Example Kai TC"))
        errors, _, _ = self.errors_for(self.text_deck("Example Kai TC", None))
        self.assertTrue(any("Example Kai TC" in error and "新細明體" in error for error in errors), errors)

    def test_font_not_installed_is_still_recognised_by_name(self):
        # 第二輪 #1（高）：有 fc-list 但沒裝微軟正黑體的電腦，檢查不能整個跳過
        self.use_fonts(NO_OFFICE_FONTS)
        errors, warnings, _ = self.errors_for(self.text_deck("微軟正黑體", None))
        self.assertTrue(any("微軟正黑體" in error and "新細明體" in error for error in errors), errors)
        self.assertTrue(any("本機找不到" in warning for warning in warnings), warnings)

    def test_without_fc_list_the_name_list_still_works(self):
        self.use_fonts(None)
        self.assertTrue(check_pptx.is_cjk_font("Kaiti TC"))
        self.assertFalse(check_pptx.is_cjk_font("Arial"))
        errors, _, _ = self.errors_for(self.text_deck("Microsoft JhengHei", None))
        self.assertTrue(errors)

    def test_japanese_font_on_kana_is_checked(self):
        # 第二輪 #7：日文字型只在 fc-list :lang=ja
        self.assertFalse(check_pptx.CJK_FONT_NAME.search("Example Kana JP"))
        errors, _, _ = self.errors_for(self.text_deck("Example Kana JP", None, "ひらがな"))
        self.assertTrue(any("Example Kana JP" in error for error in errors), errors)

    def test_explicit_east_asian_font_is_respected(self):
        # 第二輪 #2：文字、段落或文字框明寫了不同的東亞字型，是作者的選擇，不報「沒設東亞字型」
        errors, _, notes = self.errors_for(self.text_deck("微軟正黑體", "標楷體"))
        self.assertEqual(errors, [])
        self.assertTrue(any("中文實際用的字型：標楷體" in note for note in notes), notes)
        deck = Presentation()
        paragraph = deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_textbox(
            Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0]
        paragraph.text = "段落明寫東亞字型"
        paragraph.font.name = "微軟正黑體"
        default = paragraph._p.get_or_add_pPr().get_or_add_defRPr()
        default.append(default.makeelement("{http://schemas.openxmlformats.org/drawingml/2006/main}ea", {"typeface": "標楷體"}))
        for run in paragraph.runs:
            run.font.name = "微軟正黑體"
        path = self.base / "paragraph-ea.pptx"
        save(deck, path)
        self.assertEqual(self.errors_for(path)[0], [])

    def test_layout_placeholder_east_asian_font_is_inherited(self):
        # 審查 #2：版面配置區明寫東亞字型時，標題只設西文字型不算錯
        source = self.placeholder_deck(5, "微軟正黑體")
        anchor = '<p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>'
        fixed = rewrite_part(source, self.base / "layout-ea.pptx", "ppt/slideLayouts/slideLayout6.xml", anchor,
                             anchor.replace("<a:lstStyle/>", '<a:lstStyle><a:lvl1pPr><a:defRPr><a:ea typeface="微軟正黑體"/></a:defRPr></a:lvl1pPr></a:lstStyle>'))
        errors, _, notes = self.errors_for(fixed)
        self.assertEqual(errors, [])
        self.assertTrue(any("中文實際用的字型：微軟正黑體" in note for note in notes), notes)

    def test_master_title_style_does_not_cover_text_boxes(self):
        # 審查 #2：母片只改標題樣式，內文框還是會用佈景主題的新細明體
        source = self.text_deck("微軟正黑體", None)
        changed = rewrite_part(source, self.base / "master-title.pptx", "ppt/slideMasters/slideMaster1.xml",
                               '<a:ea typeface="+mj-ea"/>', '<a:ea typeface="微軟正黑體"/>')
        errors, _, _ = self.errors_for(changed)
        self.assertTrue(any("新細明體" in error for error in errors), errors)

    def test_title_placeholder_uses_the_theme_heading_font(self):
        # 第二輪 #15：先把佈景主題的標題字型（majorFont，在 minorFont 前面）改成標楷體，才分得出用的是哪一組
        source = self.placeholder_deck(5, "微軟正黑體")
        changed = rewrite_part(source, self.base / "major-kai.pptx", "ppt/theme/theme1.xml",
                               '<a:font script="Hant" typeface="新細明體"/>', '<a:font script="Hant" typeface="標楷體"/>')
        errors, _, _ = self.errors_for(changed)
        self.assertTrue(any("標楷體" in error for error in errors), errors)
        errors, _, _ = self.errors_for(rewrite_part(self.text_deck("微軟正黑體", None), self.base / "minor.pptx", "ppt/theme/theme1.xml",
                                                    '<a:font script="Hant" typeface="新細明體"/>', '<a:font script="Hant" typeface="標楷體"/>'))
        self.assertTrue(any("新細明體" in error for error in errors), errors)  # 文字框用的是內文字型

    def test_english_and_chinese_names_of_one_font_match(self):
        # 第一輪 #3：佈景主題寫英文名、文字寫中文名（或反過來）是同一個字型；有 fc-list 與沒有 fc-list 都要成立
        for table in ({"": INSTALLED, ":lang=zh": CHINESE, ":lang=ja": JAPANESE}, None):
            self.use_fonts(table)
            for theme_name, run_name in (("Microsoft JhengHei", "微軟正黑體"), ("微軟正黑體", "microsoft jhenghei")):
                source = self.text_deck(run_name, None)
                changed = rewrite_part(source, self.base / f"theme-{theme_name}.pptx", "ppt/theme/theme1.xml",
                                       '<a:font script="Hant" typeface="新細明體"/>', f'<a:font script="Hant" typeface="{theme_name}"/>', count=-1)
                errors, _, _ = self.errors_for(changed)
                self.assertEqual(errors, [], (table is None, theme_name, run_name))

    def test_paragraph_level_font_counts(self):
        # 審查 #4：p.font.name 寫在 a:pPr/a:defRPr
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        paragraph = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0]
        paragraph.text = "段落層級設字型"
        paragraph.font.name = "微軟正黑體"
        path = self.base / "paragraph.pptx"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertTrue(any("第 1 頁" in error for error in errors), errors)

    def test_page_numbers_follow_the_slide_order(self):
        # 審查 #5：頁碼照簡報裡的順序（sldIdLst），不照 slideN.xml 檔名
        from pptx.oxml.ns import qn

        deck = Presentation()
        for words, east_asian in (("第一頁正常", True), ("第二頁只設西文", False)):
            run = deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_textbox(
                Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0].add_run()
            run.text = words
            run.font.name = "微軟正黑體"
            if east_asian:
                properties = run._r.get_or_add_rPr()
                properties.find(qn("a:latin")).addnext(properties.makeelement(qn("a:ea"), {"typeface": "微軟正黑體"}))
        items = list(deck.slides._sldIdLst)
        deck.slides._sldIdLst.remove(items[1])
        deck.slides._sldIdLst.insert(0, items[1])
        path = self.base / "reordered.pptx"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertTrue(errors and all(error.startswith("第 1 頁") for error in errors), errors)

    def test_bopomofo_only_text_is_checked(self):
        # 審查 #7：只有注音的段落也走東亞字型
        errors, _, _ = self.errors_for(self.text_deck("微軟正黑體", None, "ㄅㄆㄇㄈ"))
        self.assertTrue(errors, "只有注音的段落沒有被檢查")

    def test_table_cells_are_checked(self):
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        cell = slide.shapes.add_table(2, 2, Inches(1), Inches(1), Inches(6), Inches(2)).table.cell(0, 0)
        cell.text = "表格中文"
        for run in cell.text_frame.paragraphs[0].runs:
            run.font.name = "微軟正黑體"
        path = self.base / "table.pptx"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertTrue(errors)

    def test_spec_without_slides_is_an_error(self):
        # 審查 #8：誤傳 assets.yaml 當 --spec 不能靜靜跳過
        spec = self.base / "assets.yaml"
        spec.write_text(yaml.safe_dump({"commercial_use": False, "images": []}), encoding="utf-8")
        errors, _, _ = check_pptx.check(self.build(stretched=False), spec, None)
        self.assertTrue(any("找不到 slides" in error for error in errors), errors)

    def test_broken_yaml_exits_two(self):
        spec = self.base / "bad.yaml"
        spec.write_text("slides: [\n  {a: 1\n", encoding="utf-8")
        result = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_pptx.py"), "--pptx",
                                 str(self.build(stretched=False)), "--spec", str(spec)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_notes_without_a_registered_master_is_an_error(self):
        # python-pptx 寫了備註卻沒登記備註母片：PowerPoint 會自己補，Keynote 打不開
        import subprocess
        import sys as system
        deck = Presentation()
        deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        path = self.base / "notes.pptx"
        deck.save(path)
        self.assertFalse(any("備註母片" in error for error in check_pptx.check(path, None, None)[0]))
        slide.notes_slide.notes_text_frame.text = "講稿"
        deck.save(path)
        self.assertTrue(any("備註母片" in error for error in check_pptx.check(path, None, None)[0]))
        script = Path(check_pptx.__file__).with_name("register_notes.py")
        for expected in ("已補上", "不需要改"):
            done = subprocess.run([system.executable, str(script), str(path)], capture_output=True, text=True)
            self.assertIn(expected, done.stdout, done.stderr)
        self.assertFalse(any("備註母片" in error for error in check_pptx.check(path, None, None)[0]))
        again = Presentation(str(path))
        self.assertEqual(again.slides[0].notes_slide.notes_text_frame.text, "講稿")
        order = [child.tag.rsplit("}", 1)[-1] for child in again.part._element]
        self.assertEqual(order[:3], ["sldMasterIdLst", "notesMasterIdLst", "sldIdLst"])

    def test_template_text_in_notes_is_an_error(self):
        # 建議：用舊規格建的檔，備註裡還有「【填入】…」，或是範本講稿原句
        for notes in ("【填入】開場提示", "解釋與反例"):
            path = self.text_deck("微軟正黑體", "微軟正黑體")
            deck = Presentation(str(path))
            deck.slides[0].notes_slide.notes_text_frame.text = notes
            save(deck, path)
            errors, _, _ = self.errors_for(path)
            self.assertTrue(any("講者備註還是範本文字" in error for error in errors), (notes, errors))

    def table_deck(self, words: str) -> Path:
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        cell = slide.shapes.add_table(2, 2, Inches(1), Inches(1), Inches(6), Inches(2)).table.cell(0, 0)
        cell.text = words
        path = self.base / "table-text.pptx"
        save(deck, path)
        return path

    def test_template_text_in_table_cells_is_an_error(self):
        # 第二輪 #9：範本文字掃描也要看表格
        errors, _, _ = self.errors_for(self.table_deck("【填入】差異"))
        self.assertTrue(any("投影片還是範本文字" in error for error in errors), errors)

    def test_real_fill_in_exercise_and_common_titles_pass(self):
        # 第二輪 #5：填空題指令與常見問題標題不是範本殘留
        path = self.text_deck("微軟正黑體", "微軟正黑體", "填入下列空格：3 + __ = 7")
        deck = Presentation(str(path))
        box = deck.slides[0].shapes.add_textbox(Inches(1), Inches(3), Inches(6), Inches(1))
        box.text_frame.text = "差別在哪裡？"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertFalse(any("範本文字" in error for error in errors), errors)

    def test_message_counts_runs_as_places(self):
        # 最終 #12：一個段落三個 run，訊息講「3 處文字」，不說「3 段中文」
        deck = Presentation()
        paragraph = deck.slides.add_slide(deck.slide_layouts[6]).shapes.add_textbox(
            Inches(1), Inches(1), Inches(6), Inches(1)).text_frame.paragraphs[0]
        for words in ("光合", "作用", "很重要"):
            run = paragraph.add_run()
            run.text = words
            run.font.name = "微軟正黑體"
        path = self.base / "runs.pptx"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertTrue(any("3 處文字" in error for error in errors), errors)

    def test_notes_heading_that_matches_a_template_sentence_passes(self):
        # 最終 #13：備註第一段小標剛好是「開場提示」，後面有真講稿，不算範本殘留
        path = self.text_deck("微軟正黑體", "微軟正黑體")
        deck = Presentation(str(path))
        deck.slides[0].notes_slide.notes_text_frame.text = "開場提示\n先請學生猜植物從哪裡得到養分，再揭曉光合作用。"
        save(deck, path)
        errors, _, _ = self.errors_for(path)
        self.assertFalse(any("範本文字" in error for error in errors), errors)

    def test_cjk_font_names_without_fontconfig_hits(self):
        # 最終 #14：fc-list 什麼都查不到（或沒有 fc-list）時，常見中日文字型與內建別名也要認得
        for table in ({"": (), ":lang=zh": (), ":lang=ja": ()}, None):
            self.use_fonts(table)
            for name in ("TW-Kai", "DengXian", "Apple LiSung", "MS PGothic", "MS Mincho", "Yu Mincho", "メイリオ", "ｍｓ ｐゴシック"):
                self.assertTrue(check_pptx.is_cjk_font(name), (table is None, name))
            self.assertFalse(check_pptx.is_cjk_font("Arial"))

    def test_punctuation_fullwidth_and_extension_b_are_checked(self):
        # 最終 #15：只有中文標點或全形字的段落、擴充 B 以上的字（客語 𠊎）
        for words in ("「Ａ１」，。", "𠊎"):
            errors, _, _ = self.errors_for(self.text_deck("微軟正黑體", None, words))
            self.assertTrue(errors, words)

    def test_tilde_file_name_is_not_expanded(self):
        # 最終 #16：assets.yaml 寫「~draft.png」不能丟 RuntimeError
        manifest = self.base / "assets.yaml"
        manifest.write_text(yaml.safe_dump({"commercial_use": False, "images": [{"file": "~draft.png", "pages": [1], "source": "template"}]},
                                           allow_unicode=True), encoding="utf-8")
        errors, _, _ = check_pptx.check(self.build(stretched=False), None, manifest)
        self.assertTrue(any("檔案不存在：~draft.png" in error for error in errors), errors)

    def test_non_utf8_spec_exits_two(self):
        # 第二輪 #13
        spec = self.base / "big5.yaml"
        spec.write_bytes("slides: [標題]".encode("big5"))
        result = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_pptx.py"), "--pptx",
                                 str(self.build(stretched=False)), "--spec", str(spec)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_broken_file_reports_reopen_failure(self):
        broken = self.base / "broken.pptx"
        broken.write_bytes(b"not a zip")
        errors, _, _ = check_pptx.check(broken, None, None)
        self.assertTrue(any("無法重新開啟" in error for error in errors), errors)


class RealFontconfigTests(unittest.TestCase):
    """真的呼叫本機 fc-list 的部分（沒有 fc-list 時跳過）。"""

    def test_installed_family_names_are_not_escaped(self):
        # 第一輪 #6：fc-list : family 會把連字號印成 \-，名字就對不上
        check_pptx._fc_families.cache_clear()
        families = check_pptx.installed_families()
        if families is None:
            self.skipTest("本機沒有 fc-list")
        self.assertFalse(any("\\-" in name for name in families))
        if installed("PMingLiU-ExtB"):
            self.assertIn("pmingliu-extb", families)


class NoBytecodeTests(unittest.TestCase):
    def test_scripts_do_not_write_bytecode(self):
        # 第二輪 #17：沒設 PYTHONDONTWRITEBYTECODE 時，腳本 import deck_checks 也不能在技能資料夾留 __pycache__
        environment = {key: value for key, value in os.environ.items() if key not in {"PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX"}}
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "scripts"
            copy.mkdir()
            for script in (SKILL / "scripts").glob("*.py"):
                (copy / script.name).write_bytes(script.read_bytes())
            for name in ("validate_core.py", "check_pptx.py"):
                subprocess.run([sys.executable, str(copy / name), "--help"], capture_output=True, env=environment, check=True)
            self.assertFalse((copy / "__pycache__").exists(), list(copy.iterdir()))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_CHECK_PPTX_PY_47C5E56672

# soil-general-deck/tests/test_shared_vocab.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_shared_vocab.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_shared_vocab.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_SHARED_VOCAB_PY_FF5AB2E238'
"""三種 SOIL 簡報的共用詞彙不能各自漂移。另一個技能沒裝時跳過該項比對。"""
import ast
import sys
import unittest
from pathlib import Path
sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL.parent
sys.path.insert(0, str(SKILL / "scripts"))
import deck_checks  # noqa: E402


def constant(path: Path, name: str):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(target, "id", None) == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(f"{path} 沒有 {name}")


class SharedVocabularyTests(unittest.TestCase):
    def test_layouts_match_image_deck(self):
        image_validator = SKILLS / "soil-image-deck" / "scripts" / "validate_spec.py"
        if not image_validator.exists():
            self.skipTest("soil-image-deck 未安裝")
        self.assertEqual(set(deck_checks.LAYOUT_IDS), set(constant(image_validator, "ALLOWED_LAYOUTS")))

    def test_html_copy_is_identical(self):
        html_copy = SKILLS / "soil-html-deck" / "scripts" / "deck_checks.py"
        if not html_copy.exists():
            self.skipTest("soil-html-deck 未安裝")
        self.assertEqual(html_copy.read_bytes(), (SKILL / "scripts" / "deck_checks.py").read_bytes(),
                         "soil-html-deck 的 deck_checks.py 要和主版本逐位元相同")

    def test_reference_lists_every_value(self):
        text = (SKILL / "references" / "soil-deck-core.md").read_text(encoding="utf-8")
        for value in deck_checks.LAYOUT_IDS + deck_checks.SEMANTIC_STRUCTURES:
            self.assertIn(f"`{value}`", text)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_SHARED_VOCAB_PY_FF5AB2E238

# soil-general-deck/tests/test_validate_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_validate_core.py")"
cat > "{{SYNC_ROOT}}/skills/soil-general-deck/tests/test_validate_core.py" <<'AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_VALIDATE_CORE_PY_BBBFD9E665'
import copy
import subprocess
import os
import sys
import tempfile
import unittest
from pathlib import Path
sys.dont_write_bytecode = True  # 不在技能資料夾留 __pycache__
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")  # 子行程跑腳本時也一樣

import yaml

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import deck_checks  # noqa: E402
import validate_core  # noqa: E402

TEMPLATE = SKILL / "assets" / "soil-core-template.yaml"


def template():
    return yaml.safe_load(TEMPLATE.read_text(encoding="utf-8"))


def filled(value):
    """把範本的範例值（帶「【填入】」記號的）換成這份簡報的內容，模擬已經寫好的規格。"""
    if isinstance(value, str):
        return value.replace(deck_checks.TEMPLATE_MARKER, "本課")
    if isinstance(value, dict):
        return {key: filled(item) for key, item in value.items()}
    if isinstance(value, list):
        return [filled(item) for item in value]
    return value


def filled_template():
    return filled(template())


class TemplateTests(unittest.TestCase):
    def test_template_is_valid(self):
        errors, warnings = validate_core.validate(template())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_unfilled_template_fails_final_gate(self):
        # 講稿的「填入…」只會跑進講者備註，渲染圖看不到，交付前要擋下
        errors, _ = deck_checks.check_content(template())
        self.assertTrue(any("第 1 頁的 speaker_only" in error and "填入" in error for error in errors), errors)
        self.assertTrue(any(error.startswith("deck.title") for error in errors), errors)

    def test_filled_template_passes_final_gate(self):
        self.assertEqual(deck_checks.check_content(filled_template()), ([], []))

    def test_fill_in_words_inside_real_content_pass(self):
        # 第一輪審查 #10、第二輪 #5：正文裡的「填入」、填空題指令與常見標題都不是範本殘留
        spec = filled_template()
        spec["slides"][2]["visible_text"] = {"title": "換你試一次", "task": "填入下列空格", "hint": "把答案填入空格"}
        spec["slides"][1]["visible_text"] = {"title": "差別在哪裡？"}
        spec["slides"][1]["speaker_only"] = "說明完後請學生把結果填入學習單"
        self.assertEqual(deck_checks.check_content(spec), ([], []))

    def test_marker_left_anywhere_fails(self):
        spec = filled_template()
        spec["slides"][2]["visual"] = "【填入】操作或判斷情境"
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("第 3 頁的 visual" in error for error in errors), errors)

    def test_long_field_left_as_the_template_sentence_fails(self):
        # 去掉記號、句子沒改：只在 learning_task、core_point、speaker_only 這類長句欄位比對
        spec = filled_template()
        spec["slides"][0]["learning_task"] = "辨認為什麼需要理解這個主題"
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("第 1 頁的 learning_task" in error for error in errors), errors)

    def test_html_template_sentence_also_fails(self):
        # 最終審查建議：soil-html-deck 範本的長句留在一般簡報規格裡（例如從互動規格改回來）也要擋
        other = SKILL.parent / "soil-html-deck" / "assets" / "interactive-spec-template.yaml"
        if not other.is_file():
            self.skipTest("soil-html-deck 未安裝")
        sentence = "開場提問與預期反應"
        self.assertIn(sentence, other.read_text(encoding="utf-8"))
        spec = filled_template()
        spec["slides"][0]["speaker_only"] = sentence
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("第 1 頁的 speaker_only" in error for error in errors), errors)

    def test_empty_palette_is_flagged_for_html_conversion(self):
        # 最終審查建議：palette 留空字串，轉 HTML 會被 soil-html-deck 的規格驗證器擋，範本註解要寫明先填好
        palette = template()["design_system"]["palette"]
        self.assertTrue(all(value == "" for value in palette.values()), palette)
        line = next(line for line in TEMPLATE.read_text(encoding="utf-8").splitlines() if line.strip().startswith("palette:"))
        self.assertIn("轉 HTML 前要先填好", line)

    def test_template_sentences_come_from_long_fields_only(self):
        sentences = deck_checks.template_sentences()
        self.assertIn("辨認為什麼需要理解這個主題", sentences)
        self.assertNotIn("為什麼值得學？", sentences)
        self.assertFalse(any(deck_checks.TEMPLATE_MARKER in sentence for sentence in sentences))

    def test_non_utf8_spec_exits_two(self):
        # 第二輪 #13：Big5 等非 UTF-8 規格回 2，不丟 traceback
        with tempfile.TemporaryDirectory() as folder:
            spec = Path(folder) / "big5.yaml"
            spec.write_bytes("slides: [標題]".encode("big5"))
            result = subprocess.run([sys.executable, str(SKILL / "scripts" / "validate_core.py"), "--spec", str(spec)],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_exit_codes(self):
        script = str(SKILL / "scripts" / "validate_core.py")
        plan = subprocess.run([sys.executable, script, "--spec", str(TEMPLATE)], capture_output=True, text=True)
        self.assertEqual(plan.returncode, 0, plan.stdout + plan.stderr)
        self.assertIn("CORE VALID", plan.stdout)
        final = subprocess.run([sys.executable, script, "--spec", str(TEMPLATE), "--final"], capture_output=True, text=True)
        self.assertEqual(final.returncode, 1, final.stdout)
        self.assertIn("範本文字", final.stdout)
        with tempfile.TemporaryDirectory() as folder:
            spec = Path(folder) / "deck.soil.yaml"
            spec.write_text(yaml.safe_dump(filled_template(), allow_unicode=True), encoding="utf-8")
            ok = subprocess.run([sys.executable, script, "--spec", str(spec), "--final"], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("CORE VALID（含內容核對紀錄）", ok.stdout)

    def test_legacy_page_list_still_accepted(self):
        errors, _ = validate_core.validate(template()["slides"])
        self.assertEqual(errors, [])


class VocabularyTests(unittest.TestCase):
    def test_old_semantic_words_are_rejected(self):
        spec = template()
        spec["slides"][1]["semantic_structure"] = "comparison"
        errors, _ = validate_core.validate(spec)
        self.assertTrue(any("semantic_structure" in error and "comparison" in error for error in errors), errors)

    def test_unknown_layout_id_is_rejected(self):
        spec = template()
        spec["slides"][1]["layout"]["id"] = "timeline"
        errors, _ = validate_core.validate(spec)
        self.assertTrue(any("layout.id" in error and "timeline" in error for error in errors), errors)


class RhythmTests(unittest.TestCase):
    def deck(self, layouts, roles):
        base = template()["slides"][1]
        slides = []
        phases = ["hook"] + ["attention"] * (len(layouts) - 2) + ["action"]
        for number, (layout, role, phase) in enumerate(zip(layouts, roles, phases), 1):
            slide = copy.deepcopy(base)
            slide.update(page=number, soil_phase=phase, role=role, layout={"id": layout})
            slides.append(slide)
        return {"slides": slides}

    def test_three_same_layouts_in_a_row_warn(self):
        spec = self.deck(["question_focus", "comparison_split", "comparison_split", "comparison_split", "summary_three"],
                         ["question", "comparison", "case", "data", "summary"])
        errors, warnings = validate_core.validate(spec)
        self.assertEqual(errors, [])
        self.assertTrue(any("連續 3 頁" in warning for warning in warnings), warnings)

    def test_majority_role_warns(self):
        spec = self.deck(["question_focus", "comparison_split", "process_timeline", "data_focus", "summary_three"],
                         ["comparison", "comparison", "comparison", "data", "summary"])
        _, warnings = validate_core.validate(spec)
        self.assertTrue(any("角色都是 comparison" in warning for warning in warnings), warnings)


class TitleTests(unittest.TestCase):
    def test_long_chinese_title_warns(self):
        spec = template()
        spec["slides"][0]["visible_text"] = {"title": "為什麼我們每一個人都應該學會分數加法"}
        errors, warnings = validate_core.validate(spec)
        self.assertEqual(errors, [])
        self.assertTrue(any("第 1 頁標題" in warning and "超過 10 個" in warning for warning in warnings), warnings)

    def test_ten_characters_and_english_titles_pass(self):
        spec = template()
        spec["slides"][0]["visible_text"] = {"title": "分數要先通分才能相加"}  # 剛好 10 個中文字
        spec["slides"][1]["visible_text"] = {"title": "Why the present perfect needs a result now"}
        self.assertEqual(validate_core.validate(spec), ([], []))


class ContentCheckTests(unittest.TestCase):
    def spec_with_math(self):
        spec = filled_template()
        spec["slides"][1]["visible_text"] = {"title": "通分再相加", "formula": "1/2 + 1/3 = 5/6"}
        return spec

    def test_math_page_without_record_fails(self):
        errors, _ = deck_checks.check_content(self.spec_with_math())
        self.assertTrue(any("第 2 頁" in error for error in errors), errors)

    def test_verified_record_passes(self):
        spec = self.spec_with_math()
        spec["content_checks"] = [{"page": 2, "kind": "calculation", "item": "1/2 + 1/3 = 5/6", "method": "通分重算", "status": "verified"}]
        self.assertEqual(deck_checks.check_content(spec), ([], []))

    def test_single_digit_text_is_not_risky(self):
        spec = filled_template()
        spec["slides"][0]["visible_text"] = {"title": "3 個重點"}
        self.assertEqual(deck_checks.check_content(spec), ([], []))

    def test_unverifiable_calculation_blocks(self):
        spec = self.spec_with_math()
        spec["content_checks"] = [{"page": 2, "kind": "calculation", "item": "x", "method": "y", "status": "unverifiable"}]
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("不能照原樣上版" in error for error in errors), errors)

    def test_unverifiable_data_only_warns(self):
        spec = self.spec_with_math()
        spec["content_checks"] = [
            {"page": 2, "kind": "calculation", "item": "1/2 + 1/3", "method": "重算", "status": "verified"},
            {"page": 2, "kind": "data", "item": "樣本數", "method": "原報告未寫", "status": "unverifiable"},
        ]
        errors, warnings = deck_checks.check_content(spec)
        self.assertEqual(errors, [])
        self.assertTrue(any("無法核對" in warning for warning in warnings), warnings)

    def test_source_check_needs_a_real_source(self):
        spec = self.spec_with_math()
        spec["content_checks"] = [
            {"page": 2, "kind": "calculation", "item": "a", "method": "b", "status": "verified"},
            {"page": 2, "kind": "source", "item": "統計", "method": "對照", "source_ref": "S9", "status": "verified"},
        ]
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("source_ref" in error for error in errors), errors)
        spec["sources"] = {"S9": {"location": "報告第 3 頁"}}
        self.assertEqual(deck_checks.check_content(spec)[0], [])

    def test_geometry_page_needs_record(self):
        spec = filled_template()
        spec["slides"][1]["geometry"] = {"id": "fig1", "type": "triangle"}
        errors, _ = deck_checks.check_content(spec)
        self.assertTrue(any("幾何" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_SOIL_GENERAL_DECK_TESTS_TEST_VALIDATE_CORE_PY_BBBFD9E665

test -f "{{SYNC_ROOT}}/skills/soil-general-deck/SKILL.md" && echo "soil-general-deck installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
