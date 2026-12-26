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
- Pillow：`scripts/validate_infographic.py --plate` 檢查底圖尺寸、`scripts/add_style.py` 正規化預覽圖時需要；共用工具包 `python-tools-python`（Item 34）已內建，所以這兩支用它執行。

三個下游 skill 都是選配，缺任何一個都不影響 brief 產出。

## 安裝

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`visual-prompt-kit`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- visual-prompt-kit ----
mkdir -p "{{SYNC_ROOT}}/skills/visual-prompt-kit"
# visual-prompt-kit/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_SKILL_MD_0E95F5A366'
---
name: visual-prompt-kit
description: "把文章或文案轉成 AI 生圖 brief 時使用。觸發：封面 Prompt、概念圖卡、系列圖卡、縮圖、$visual-prompt-kit。"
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
- `scripts/validate_infographic.py`：資訊圖規格驗證、原生疊字 SVG、AI 圖紀錄與確認紀錄核對、Chrome 轉 PNG。
- `scripts/validate_infographic_approvals.py`：正式生圖前驗證資訊圖的三次確認。
- `scripts/validate_visual_dna.py`：驗證 library 選擇的完整來源記錄、原始 Prompt 與共用 DNA schema，避免風格在示意或正式生圖前漂移。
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
  default_prompt: "使用 $visual-prompt-kit 將文章或 Landing Page 文案轉成具確認關卡的 Cover、Concept Card、輪播或分區圖卡視覺提案。"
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
使用者要求修改時把該項改為 `revisions-requested`，修訂後再次確認才改回 `confirmed`。
AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_APPROVAL_LOG_TEMPLATE_MD_09BC913B99

# visual-prompt-kit/assets/infographic-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-prompt-kit/assets/infographic-template.yaml" <<'AGENT_LAZYPACK_VISUAL_PROMPT_KIT_ASSETS_INFOGRAPHIC_TEMPLATE_YAML_DF709D697F'
schema: infographic-v1
canvas: {width: 1200, height: 900}
mode: plate
style_ref: visual-dna.yaml
palette: {text: "1F1F1F", background: "FFFFFF"}
# 依 visual-dna.yaml 的 typography 挑本機有裝的字型；轉點陣圖前會檢查，前面的沒裝才用後面的
font_family: ["PingFang TC", "Noto Sans TC"]
alt_text: "比較兩組示範次數，A為2、B為3；不是實際研究結果。"
sources:
  - id: S1
    title: "使用者提供的示範資料"
    locator: "data.csv，第2至3列"
datasets:
  - id: D1
    source_id: S1
    unit: 次
    values:
      - {label: A, value: 2}
      - {label: B, value: 3}
sections:
  - id: comparison
    relation: data
    layout: bar
    text: "示範比較"
    dataset_id: D1
    zone: {x: 80, y: 100, width: 1040, height: 650}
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
| 單畫布資訊圖 | `placements/infographic.md` | 多比例資料規格、精確原生SVG疊字與圖表；用 `../scripts/validate_infographic.py` 驗證，確認紀錄用 `../scripts/validate_infographic_approvals.py` |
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
   每個區塊的 `text` 與 `items`）、畫布像素（底圖必須剛好這個尺寸）、輸出路徑，以及「寫 AI 圖紀錄」的要求。
   下游回傳底圖路徑、實際像素與紀錄檔後，由本 skill 用 `validate_infographic.py --approvals … --plate … --render-svg …
   --rasterize …` 疊上原生文字、轉成最終 PNG；分區生成時每一區各自交棒與回傳。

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

在專案草稿建立 infographic.yaml，從 assets/infographic-template.yaml 起步。先定義畫布實際寬高、唯一讀者任務、語意關係與區塊，再依同一份 visual-dna.yaml 選風格。不另引入來源預設配色或生圖provider。`font_family` 依 visual DNA 的字體描述挑本機有裝的字型（可列多個，前面的沒裝才用後面的）。

每個重要主張連回有定位的來源；數據有單位、分母／樣本與日期。數字從datasets產圖，不交給AI猜。來源ID有連結只代表結構有效，仍需人工或研究流程核實內容。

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
- 最小renderer依這個值自動放大字級（標題 1.4 倍、metric 大數字再 2 倍），放不進 zone 就報錯；自己畫的疊字SVG，每段文字都要有明確 px 字級，小於下限就不過。

## plate 底圖的禁項

底圖不能自帶任何字、數字或像圖表的東西，否則疊上真資料後畫面會有真假兩套數據。交給 image-generator 的提示詞必須逐字帶上這一段（驗證器會核對）：

```text
PLATE RULES: text-free background only. No letters, numbers, words, labels, logos, watermarks, signatures, charts, graphs, axes, tick marks, tables, maps, UI elements, or screen, poster or device mockups. Keep the reserved zones calm and empty for overlay text.
```

- 底圖像素要等於畫布：Claude 用 `codex_image.py --size <寬>x<高> --record --approval infographic:briefs/infographic-approval-log.md`；其他路線存檔後量尺寸，不符就重生。
- 底圖要有 AI 圖紀錄（image-generator 的 `references/ai-image-record.md`）；疊字時 `--plate` 會核對紀錄和圖檔對得上、提示詞帶了上面那段。底圖是使用者自己的圖時加 `--user-plate`。
- 驗收時看底圖本身：沒有任何字、數字、假長條或座標刻度；有就重生，不靠疊字蓋掉。
- baked 成品同樣要有 AI 圖紀錄，提示詞要逐字列出每個區塊的 `text` 與 `items`。

## 長圖、分區與換比例

- 畫布長邊超過短邊 2 倍、或任一邊超過 4000px、或區塊很多時，不一次生整張底圖：每個 zone 各生一張（尺寸用該 zone 的像素，各自一份 AI 圖紀錄），在本機依 zone 座標貼回一張和畫布同尺寸的 plate，再疊字。
- 換比例＝重新規劃畫布與 zone，重跑驗證與確認關卡；不把一種比例裁成另一種。

## 確認關卡

和其他圖卡一樣走「內容 → 風格 → 示意 → 最終 Prompt → 正式生圖」，差別寫在 `references/card-generation-flow.md` 的版位表：

1. 資料與文字：infographic.yaml 過驗證後，請使用者確認區塊、items、數據與來源、alt text 與模式。
2. 風格與底圖示意：沿用已鎖定的 visual-dna.yaml，或走三條風格路徑；示意前與正式生圖前都先跑 `scripts/validate_visual_dna.py visual-dna.yaml`（`style.source=library` 時加 `--library <風格庫>/styles.yaml`），沒過不生圖；路徑 1／2／沿用 DNA 產 1 張、路徑 3 產 3 張底圖示意，只存 drafts。plate 示意用 `--draft --plate <示意底圖> --render-svg <drafts>/preview.svg` 疊上原生草稿字給使用者看；baked 直接給成品示意。
3. 最終 Prompt：plate 帶禁項段、baked 逐字列出全部可見文字，請使用者確認。
4. 在 `briefs/infographic-approval-log.md`（從 `assets/infographic-approval-log-template.md` 複製）記錄三道確認；交棒正式生圖前 `scripts/validate_infographic_approvals.py` 要 `PASS`。

使用者已明確指定的內容不重問。

## 指令與輸出

使用同一個已裝PyYAML／Pillow的共用Python：

```bash
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --render-svg <任務>/drafts/preview.svg
python-tools-python <skill>/scripts/validate_infographic_approvals.py <任務>/briefs/infographic-approval-log.md
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --approvals <任務>/briefs/infographic-approval-log.md \
  --plate <任務>/plate.png --render-svg <任務>/final.svg --rasterize <任務>/final.png
python-tools-python <skill>/scripts/validate_infographic.py <任務>/infographic.yaml --approvals <任務>/briefs/infographic-approval-log.md \
  --overlay <任務>/final.svg --artifact <任務>/final.png
```

- 第二行沒有 `--plate`，是原生草稿，不需要確認紀錄，不能當正式成品。帶 `--plate`、`--artifact` 或 `--rasterize` 就是正式成品，一定要附 `--approvals`，三道確認都 `confirmed` 才過；只有加 `--draft`（示意稿，輸出放 drafts）時才不查確認紀錄與 AI 圖紀錄。
- `--rasterize` 用 Chrome 無頭模式（直接讀系統字型、不連網）把疊字SVG轉成和畫布同尺寸的PNG：轉之前先查 `font_family` 有沒有裝（全域〈文件轉圖、截圖與列印的字型〉），第一個沒裝會印出改用哪一個，全部沒裝就停；不覆寫既有檔，轉完自動做成品檢查。找不到 Chrome 時設 `CHROME_PATH`，或用其他方式匯出同尺寸 PNG 再跑最後一行。
- SVG輸出拒絕覆寫，保留可編輯文字並內嵌底圖；最小bar只支援非負值。產出final.svg、最終點陣圖、規格、visual DNA、來源／資料表、alt text、確認紀錄與底圖的AI圖紀錄（實際生成prompt就在紀錄裡）。

驗證器檢查畫布、語意與版型配對、內容量、字數、縮圖字級、引用、有限數字、zone、指定文字／底色色票對比、確認紀錄與AI圖紀錄。SVG只接受最小renderer與靜態幾何子集，拒絕style、CSS跳脫、動畫、DTD、事件與外部資產；它不是通用SVG sanitizer。原生數據標籤使用「label: value unit」格式核對。它不核實來源數字、不測實際底圖上的對比、不判斷排版美醜。文字實際落在plate上時仍需目視比對與背景對比檢查。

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
"""單畫布資訊圖：規格驗證、最小精確 SVG 疊字、縮圖可讀性、確認紀錄與轉點陣圖。不呼叫生圖。

規格與流程見 references/placements/infographic.md。2026-11-28 補上：語意與版型配對、各版型內容量、字數上限、
區塊 items、依畫布換算的縮圖最小字級、plate 底圖的 AI 圖紀錄與禁項段、人工確認紀錄、Chrome 無頭轉點陣圖與字型檢查。
"""
import argparse
import base64
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import sys
import unicodedata
import xml.etree.ElementTree as ElementTree  # 解析前已拒絕 DOCTYPE／ENTITY，不會展開外部實體
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_infographic_approvals import check_approvals  # noqa: E402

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
GENERIC_FONTS = {"sans-serif", "serif", "monospace", "system-ui", "cursive", "fantasy"}
PLATE_RULES = ("PLATE RULES: text-free background only. No letters, numbers, words, labels, logos, watermarks, "
               "signatures, charts, graphs, axes, tick marks, tables, maps, UI elements, or screen, poster or device "
               "mockups. Keep the reserved zones calm and empty for overlay text.")
SVG_NAMESPACE = "http://www.w3.org/2000/svg"
STATIC_ELEMENTS = {"svg", "title", "desc", "rect", "image", "g", "text", "tspan",
                   "path", "circle", "ellipse", "line", "polyline", "polygon",
                   "defs", "linearGradient", "radialGradient", "stop", "clipPath", "mask"}
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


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
    if spec.get("mode") not in {"plate", "baked"} or not spec.get("alt_text"):
        raise ValueError("需要plate/baked模式與完整alt_text")
    style_ref = spec.get("style_ref")
    if not isinstance(style_ref, str) or not (base / style_ref).is_file():
        raise ValueError("style_ref必須指向現存的visual DNA")
    palette = spec.get("palette", {})
    if not isinstance(palette, dict):
        raise ValueError("palette必須是色票物件")
    for field in ("text", "background"):
        if not re.fullmatch("[0-9A-Fa-f]{6}", str(palette.get(field, ""))):
            raise ValueError("文字與底色必須是六碼RGB")
    if contrast(palette["text"], palette["background"]) < 4.5:
        raise ValueError("原生文字／底色對比不足4.5")
    if "font_family" in spec and not font_families(spec):
        raise ValueError("font_family要是字型名稱或名稱清單")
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
            if not isinstance(record, dict) or not record.get("label") or not finite_number(record.get("value")):
                raise ValueError("數據每列需要label與有限數值")
    sections = keyed(spec.get("sections", []), "sections")
    if not sections:
        raise ValueError("至少需要一個內容區塊")
    for section in sections.values():
        if section.get("relation") not in RELATIONS or section.get("layout") not in LAYOUTS:
            raise ValueError("未支援的語意／版型")
        if not section.get("text"):
            raise ValueError("區塊需要可編輯文字")
        zone = section.get("zone", {})
        if not isinstance(zone, dict):
            raise ValueError("zone必須是區域物件")
        if any(not finite_number(zone.get(field)) for field in ("x", "y", "width", "height")):
            raise ValueError("zone需要有限數值")
        if zone["x"] < 0 or zone["y"] < 0 or zone["width"] <= 0 or zone["height"] <= 0:
            raise ValueError("zone不得為負或空")
        if zone["x"] + zone["width"] > width or zone["y"] + zone["height"] > height:
            raise ValueError("zone超出畫布")
        if section.get("dataset_id") and section["dataset_id"] not in datasets:
            raise ValueError("區塊引用未知dataset")
        if section["layout"] in {"bar", "metric"} and section.get("dataset_id") not in datasets:
            raise ValueError("bar／metric需要dataset")
        if section["layout"] == "bar" and any(record["value"] < 0 for record in datasets[section["dataset_id"]]["values"]):
            raise ValueError("此bar renderer只支援非負值，負值需另選精確圖表工具")
        if spec["mode"] == "baked" and section.get("dataset_id"):
            raise ValueError("精確數據不可交給baked圖；改plate＋原生數值")
        check_section_shape(section, datasets)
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


def parse_font_size(value):
    match = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(px)?\s*", str(value))
    return float(match.group(1)) if match else None


def validate_svg(path, spec):
    if path.stat().st_size > 10_000_000:
        raise ValueError("SVG超過驗證大小上限")
    raw = path.read_bytes()
    if re.search(br"<!DOCTYPE|<!ENTITY|<\?(?!xml[ \t\r\n])", raw, re.IGNORECASE):
        raise ValueError("SVG不接受DTD、entity或外部樣式指令")
    root = ElementTree.fromstring(raw)
    if root.tag.split("}")[-1] != "svg":
        raise ValueError("overlay不是SVG")
    if root.get("viewBox") != f'0 0 {spec["canvas"]["width"]} {spec["canvas"]["height"]}':
        raise ValueError("SVG viewBox不符畫布")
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
            for reference in re.findall(r"url\(([^)]+)\)", value, re.IGNORECASE):
                if not reference.strip(" '\"").startswith("#"):
                    raise ValueError("SVG含外部CSS資產")
        if element.tag.split("}")[-1] == "style" and ("@import" in (element.text or "") or "url(" in (element.text or "")):
            raise ValueError("SVG style不可另載資產")
    check_thumbnail_scale(root, spec["canvas"]["width"])
    actual = "".join("".join(element.itertext()) for element in root.iter() if element.tag.split("}")[-1] == "text")
    for section in spec["sections"]:
        if section["text"] not in actual:
            raise ValueError("SVG缺少規格文字")
        for item in section.get("items") or []:
            if item not in actual:
                raise ValueError(f"SVG缺少區塊 {section['id']} 的項目「{item}」")
    used = {section.get("dataset_id") for section in spec["sections"]}
    for dataset in (item for item in spec.get("datasets", []) if item["id"] in used):
        for record in dataset["values"]:
            if f'{record["label"]}: {record["value"]} {dataset["unit"]}' not in actual:
                raise ValueError("SVG缺少精確數值或標籤")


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


def render_svg(spec, output, plate=None):
    if spec["mode"] != "plate":
        raise ValueError("原生overlay renderer只用於plate模式")
    canvas_w, canvas_h = spec["canvas"]["width"], spec["canvas"]["height"]
    body = min_text_px(canvas_w)
    heading = math.ceil(body * 1.4)
    big = heading * 2
    families = font_families(spec)
    ElementTree.register_namespace("", SVG_NAMESPACE)
    root = ElementTree.Element(f"{{{SVG_NAMESPACE}}}svg", {
        "width": str(canvas_w), "height": str(canvas_h), "viewBox": f"0 0 {canvas_w} {canvas_h}", "role": "img",
        "font-family": ", ".join([*families, "sans-serif"]) if families else "sans-serif"})
    ElementTree.SubElement(root, "title").text = spec["alt_text"]
    ElementTree.SubElement(root, "rect", {"width": "100%", "height": "100%", "fill": "#" + spec["palette"]["background"]})
    if plate:
        from PIL import Image
        with Image.open(plate) as image:
            if image.size != (canvas_w, canvas_h):
                raise ValueError("plate實際像素不符畫布")
            mime = Image.MIME.get(image.format)
            if mime not in {"image/png", "image/jpeg", "image/webp"}:
                raise ValueError("plate使用PNG、JPEG或WebP")
        ElementTree.SubElement(root, "image", {"width": "100%", "height": "100%",
            "href": f"data:{mime};base64," + base64.b64encode(plate.read_bytes()).decode("ascii")})
    datasets = {dataset["id"]: dataset for dataset in spec.get("datasets", [])}
    colour = "#" + spec["palette"]["text"]
    for section in spec["sections"]:
        zone = section["zone"]
        group = ElementTree.SubElement(root, "g", {"id": section["id"], "fill": colour})
        lines = [(section["text"], heading, None)]
        dataset = datasets.get(section.get("dataset_id"))
        if dataset and section["layout"] == "metric":
            first = dataset["values"][0]
            lines.append((f'{first["value"]} {dataset["unit"]}', big, None))
        if dataset:
            maximum = max(record["value"] for record in dataset["values"]) or 1
            for record in dataset["values"]:
                ratio = record["value"] / maximum if section["layout"] == "bar" else None
                lines.append((f'{record["label"]}: {record["value"]} {dataset["unit"]}', body, ratio))
        for number, item in enumerate(section.get("items") or [], 1):
            lines.append(((f"{number}. " if section["layout"] == "steps" else "・") + item, body, None))
        cursor = zone["y"]
        for text, size, ratio in lines:
            if text_width_px(text, size) > zone["width"]:
                raise ValueError(f"區塊 {section['id']}：「{text[:12]}」寬度超出 zone；減字或放大 zone 寬度")
            baseline = cursor + size
            ElementTree.SubElement(group, "text", {"x": str(zone["x"]), "y": f"{baseline:g}", "font-size": str(size)}).text = text
            cursor = baseline + size * 0.45
            if ratio is not None:
                bar_h = max(4, round(body * 0.35))
                ElementTree.SubElement(group, "rect", {"x": str(zone["x"]), "y": f"{cursor:g}",
                    "width": f"{(zone['width'] - 10) * ratio:g}", "height": str(bar_h), "fill": colour})
                cursor += bar_h + body * 0.4
        if cursor > zone["y"] + zone["height"]:
            raise ValueError(f"區塊 {section['id']} 放不下：需要 {cursor - zone['y']:.0f}px 高，zone 只有 {zone['height']:g}px；"
                             "減資料或放大 zone")
    with output.open("xb") as stream:
        stream.write(ElementTree.tostring(root, encoding="utf-8", xml_declaration=True))


def _norm(text):
    return re.sub(r"\s+", " ", str(text)).strip().casefold()


def read_record(image):
    """image-generator 的 AI 圖紀錄（<圖>.ai.json）；要存在且和這張圖的內容對得上。"""
    record_path = image.with_name(image.name + ".ai.json")
    if not record_path.is_file():
        raise ValueError(f"{image.name} 沒有 AI 圖紀錄 {record_path.name}（image-generator/references/ai-image-record.md）")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if record.get("schema") != "ai-image-record-v1" or record.get("sha256") != hashlib.sha256(image.read_bytes()).hexdigest():
        raise ValueError(f"{image.name} 的 AI 圖紀錄格式不對或和圖檔對不上（重生後要重寫紀錄）")
    if not str(record.get("prompt", "")).strip():
        raise ValueError(f"{image.name} 的 AI 圖紀錄沒有提示詞")
    return record


def check_plate_record(plate):
    record = read_record(plate)
    if _norm(PLATE_RULES) not in _norm(record["prompt"]):
        raise ValueError("plate 的提示詞沒有逐字帶上 infographic.md 的「plate 禁項段」，底圖可能自帶假字或假圖表")
    return record


def check_baked_record(artifact, spec):
    record = read_record(artifact)
    prompt = record["prompt"]
    missing = [text for section in spec["sections"] for text in [section["text"], *(section.get("items") or [])]
               if text not in prompt]
    if missing:
        raise ValueError("baked 的提示詞沒有逐字列出這些可見文字：" + "、".join(missing[:5]))
    return record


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


def find_chrome():
    import os
    for candidate in [os.environ.get("CHROME_PATH", ""), *CHROME_CANDIDATES]:
        if candidate and (shutil.which(candidate) or Path(candidate).is_file()):
            return shutil.which(candidate) or candidate
    return None


def rasterize(svg, output, width, height):
    """用 Chrome 無頭模式把 SVG 轉成 PNG（直接讀系統字型、不連網）；不覆寫既有檔。"""
    if output.exists():
        raise FileExistsError(f"{output} 已存在，不覆寫")
    chrome = find_chrome()
    if not chrome:
        raise ValueError("找不到 Chrome／Chromium；設定 CHROME_PATH，或用其他瀏覽器開 SVG 匯出同尺寸 PNG 後用 --artifact 驗收")
    work = Path(tempfile.mkdtemp(prefix="infographic_raster_"))
    shot = work / "shot.png"
    command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
               "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={work / 'profile'}",
               "--force-device-scale-factor=1", f"--window-size={width},{height}", f"--screenshot={shot}",
               svg.resolve().as_uri()]
    try:
        subprocess.run(command, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        raise ValueError("Chrome 3 分鐘內沒轉完")
    if not shot.is_file():
        raise ValueError("Chrome 沒有產生截圖")
    from PIL import Image
    with Image.open(shot) as image:
        if image.size != (width, height):
            raise ValueError(f"Chrome 截圖是 {image.size[0]}x{image.size[1]}，不是畫布 {width}x{height}")
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(shot), str(output))
    shutil.rmtree(work, ignore_errors=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="單畫布資訊圖規格／SVG驗證與最小精確疊字；不呼叫生圖")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--artifact", type=Path, help="最終點陣成品（plate＋疊字，或 baked 的 AI 圖）")
    parser.add_argument("--overlay", type=Path, help="自己畫的疊字 SVG")
    parser.add_argument("--render-svg", type=Path, help="用最小 renderer 產出疊字 SVG（不覆寫）")
    parser.add_argument("--plate", type=Path, help="AI 底圖；要有 AI 圖紀錄且提示詞帶禁項段")
    parser.add_argument("--user-plate", action="store_true", help="底圖是使用者自己提供的圖，不是 AI 生成")
    parser.add_argument("--approvals", type=Path, help="briefs/infographic-approval-log.md；正式成品必填")
    parser.add_argument("--rasterize", type=Path, help="用 Chrome 無頭模式把疊字 SVG 轉成這個 PNG（不覆寫），再驗收")
    parser.add_argument("--draft", action="store_true",
                        help="示意稿：不查確認紀錄與 AI 圖紀錄；輸出只放 drafts，不能當正式成品")
    args = parser.parse_args(argv)
    try:
        import yaml
        if args.plate and not args.render_svg:
            raise ValueError("--plate必須搭配--render-svg")
        if args.rasterize and not (args.render_svg or args.overlay):
            raise ValueError("--rasterize 要搭配 --render-svg 或 --overlay")
        spec = validate_spec(yaml.safe_load(args.spec.read_text(encoding="utf-8")), args.spec.parent)
        final_step = bool(args.plate or args.artifact or args.rasterize) and not args.draft
        if final_step:
            if not args.approvals:
                raise ValueError("正式成品要附 --approvals briefs/infographic-approval-log.md（三道確認都 confirmed）")
            problems = check_approvals(args.approvals, for_handoff=False)
            if problems:
                raise ValueError("確認紀錄沒過：" + "；".join(problems))
        if args.plate and not args.user_plate and not args.draft:
            check_plate_record(args.plate)
        if args.render_svg:
            render_svg(spec, args.render_svg, args.plate)
            validate_svg(args.render_svg, spec)
        if args.overlay:
            validate_svg(args.overlay, spec)
        artifact = args.artifact
        if args.rasterize:
            svg = args.render_svg or args.overlay
            font = resolve_svg_font(ElementTree.fromstring(svg.read_bytes()))
            print(f"[font] 轉圖使用 {font}")
            rasterize(svg, args.rasterize, spec["canvas"]["width"], spec["canvas"]["height"])
            artifact = args.rasterize
        if artifact:
            from PIL import Image
            with Image.open(artifact) as image:
                if image.size != (spec["canvas"]["width"], spec["canvas"]["height"]):
                    raise ValueError("成品像素不符畫布")
                image.verify()
            if spec["mode"] == "baked" and not args.draft:
                check_baked_record(artifact, spec)
        print(json.dumps({"ok": True, "scope": "結構、版型配對與內容量、字數、縮圖字級、引用連結、指定色票對比、紀錄與資產檢查；"
                                               "不證明來源事實或實際底圖對比",
                          "min_text_px": min_text_px(spec["canvas"]["width"]),
                          "draft": args.draft,
                          "rendered_svg": str(args.render_svg) if args.render_svg else None,
                          "artifact": str(artifact) if artifact else None}, ensure_ascii=False))
        return 0
    except ImportError as error:
        print(f"FAIL: 共用Python缺少依賴：{error}")
        return 2
    except (ValueError, OSError, TypeError, KeyError, ElementTree.ParseError, json.JSONDecodeError, yaml.YAMLError) as error:
        print(f"FAIL: {error}")
        return 1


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
import re
from pathlib import Path

REQUIRED_APPROVALS = ("資料與文字", "風格與底圖示意", "最終 Prompt")
FINAL_LABEL = "正式生圖"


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="驗證單畫布資訊圖是否完成三道使用者確認，可交棒正式生圖。")
    parser.add_argument("approval_log", type=Path, help="任務的 briefs/infographic-approval-log.md 路徑。")
    parser.add_argument("--during-generation", action="store_true",
                        help="正式生圖進行中再核對一次（image-generator 的 codex_image.py --approval 用）："
                        "「正式生圖」是 not-started 或 in-progress 都算通過，done 仍擋下。")
    args = parser.parse_args(argv)
    problems = check_approvals(args.approval_log, during_generation=args.during_generation)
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
        self.assertIn('font-family="Helvetica, sans-serif"', text)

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
        Image.new("RGB", (1200, 900), (250, 250, 250)).save(art)
        record = {"schema": "ai-image-record-v1", "sha256": hashlib.sha256(art.read_bytes()).hexdigest(),
                  "prompt": "Render exactly: 備課三步 | 定任務 | 選畫面"}
        (self.base / "final.png.ai.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        code, out = self.run_cli("--artifact", art, "--approvals", self.approvals())
        self.assertEqual(code, 1)
        self.assertIn("寫講稿", out)
        record["prompt"] += " | 寫講稿"
        (self.base / "final.png.ai.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.run_cli("--artifact", art, "--approvals", self.approvals())[0], 0)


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

test -f "{{SYNC_ROOT}}/skills/visual-prompt-kit/SKILL.md" && echo "visual-prompt-kit installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
