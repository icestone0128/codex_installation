# 22-Image-Generator-Skill-安裝

> 版本：2026-09-02 三 Agent 共用版
> 用途：建立 `image-generator` 全域 skill，讓使用者用自然語句在 Codex、Claude、AntiGravity 裡生圖、修圖、寫圖像提示與整理圖片資產。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/image-generator/`；預設優先當前 Agent 的原生生圖通道，缺少時再使用已核准 API／CLI／手動 fallback。

## 來源與歷史紀錄

- 初次同步日期：2026-05-25。
- 來源文件：`08-用Image Gen Skill在Codex生圖.md`。
- 三 Agent 共用全域 skill：`{{SYNC_ROOT}}/skills/image-generator/SKILL.md`。
- 這版定位：以當前 Agent 的原生 image generation capability 作為一般生圖與修圖入口；若該 Agent 沒有原生通道，依序改走已核准 API／CLI／手動流程。
- 2026-09-02：Concept Card 改採 DNA 優先交棒：四道確認（DNA、DNA 合併方案與比例、內容示意、中文最終 Prompt）完成後，才可正式生圖；內容示意一律是已選方案的單張樣本。

## 這版和來源文件的差異

| 項目 | 三 Agent 共用版調整 |
|---|---|
| 1 | 將來源工具路徑、命令與 frontmatter 假設轉成共用核心及三個 Agent adapter。 |
| 2 | 不預設要求 `OPENAI_API_KEY`；一般生圖、修圖與提示設計先走當前 Agent 的原生影像生成能力。 |
| 3 | 使用可攜式路徑 `{{SYNC_ROOT}}/skills/image-generator/`，不寫入個人電腦絕對路徑。 |
| 4 | 把新手教學整理成可由三 Agent 觸發的共用 workflow 與 reference 文件。 |

## 安裝方式

1. 打開本文文末「內建 Skill 完整安裝內容」。
2. 把整段安裝腳本複製到自己的環境執行。
3. 執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{HOME}}/.codex`。
4. 安裝後依 Item 16 確認三 Agent 原生入口，分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" && echo "image-generator SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md" && echo "image-generator reference ok"
```

合理結果是每一行都顯示 `ok`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 image-generator 幫我生成一張教學封面圖」
- 「幫我畫一張 16:9 的數學闖關遊戲背景圖」
- 「幫我把這張圖改成 YouTube 縮圖風格」
- 「幫我寫一段適合 Codex 生圖的提示詞」
- 「生成一個透明背景的課程徽章素材」

觸發語意包含：image-generator、generate image、生圖、修圖、圖片編輯、圖像提示、封面、插圖、角色、背景、透明背景素材、縮圖、漫畫分鏡、教學圖片。

## 預設工作流程

1. 判斷任務是生圖、修圖、提示詞撰寫，還是圖片資產整理。
2. 擷取用途、比例、主體、場景、風格、色彩、文字需求與限制。
3. 一般情況直接使用當前 Agent 的原生 image generation capability；缺少時才走已核准 fallback，不要無故要求使用者設定 API key。
4. 預設建議圖片不要含文字；重要文字後續用簡報、HTML、Canva 或其他編輯工具加入。
5. 若使用者指定專案或 Obsidian 位置，完成後才回報實際檔案路徑。

## 踩坑紀錄

### 1. 不要把 API key 當成新手必備

當前 Agent 的原生生圖和外部 API 是兩條路。一般生圖、修圖、教材視覺與圖片提示先用原生能力；只有缺少原生通道、大量批次、自動化或成本追蹤需求才考慮已核准 API／CLI。

### 2. 不要把來源工具專屬路徑帶進共用核心

正式版使用三 Agent 共用主版本 `{{SYNC_ROOT}}/skills/image-generator/`。來源工具命令或 metadata 改寫為共用規則與各 Agent adapter。

### 3. 圖中文字通常要保守

若圖片需要標題、按鈕字或精準中文，優先生成「無文字」視覺，再用簡報、HTML、Canva 或其他工具加文字。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/image-generator/SKILL.md` 存在。
- [ ] `{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md` 存在。
- [ ] package 共用核心沒有來源工具專屬路徑、單一 Agent frontmatter 或無條件 API key 要求。
- [ ] Codex、Claude、AntiGravity 重載後，都可用 `image-generator`、生圖、修圖或圖片提示相關語句觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`image-generator`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- image-generator ----
mkdir -p "{{SYNC_ROOT}}/skills/image-generator"
# image-generator/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SKILL_MD_0E95F5A366'
---
name: image-generator
description: "觸發：生圖、修圖、圖像提示、教學圖片、封面、插圖、角色、背景、去背素材、縮圖、漫畫分格。"
metadata:
  short-description: Generate and edit images across three agents
---

# Image Generator

Use this skill as the shared image-generation workflow for Codex, Claude, and
AntiGravity. It is a lightweight front door to the active agent's native image
capability or an approved shared fallback, not an automatic API-key setup.

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。
- 例外：選了風格庫裡的風格時，整張照該風格（`core-rules.md`〈個人風格優先序〉的例外）；沒選風格時才照上面的順序。

## Core Rule

- For ordinary image creation, style exploration, or image editing, use the
  active agent's native image generation capability when it is available.
- Do not ask the user to set `OPENAI_API_KEY` for normal image work.
- Do not create API scripts, billing setup, batch-generation workflows, or CLI
  routes unless the user explicitly asks for API automation.
- Keep the shared package under `{{SYNC_ROOT}}/skills/image-generator`; native
  metadata or commands belong only in the corresponding Agent adapter.
- Switching engines is the user's call (decided 2026-11-27): when the engine
  in use (the native tool, Codex or Gemini) is limited, for example the quota is
  used up, the login has lapsed or a safety check blocks it, stop and ask before
  using the next one (Gemini, local Qwen, or the Codex CLI route). Say why it
  failed and when it recovers, and offer: wait, allow the next engine, or (when
  blocked) rewrite the picture. The user may agree in advance for one long
  unattended job; that agreement covers that job only.
- Exception: on an Apple Silicon Mac where `media-asset-kit`'s `qwenedit`
  component is installed, the local edit route below is an approved shared
  route. It needs no API key and never uploads the image.
- Exception: the Codex and Gemini CLI route below (`scripts/codex_image.py`:
  Codex's own built-in image_gen through `codex exec` first, AntiGravity's
  built-in Gemini image model through `agy -p` second) is an approved shared
  route for an agent without a native image tool. It uses the user's ChatGPT
  or AntiGravity plan, needs no API key, and uploads the prompt and any
  reference images to OpenAI or Google.
- Exception: on an Apple Silicon Mac where `media-asset-kit`'s `qwenimage`
  component is installed, the local text-to-image route below is an approved
  shared route (Qwen-Image 2.1, non-commercial licence, nothing uploaded).

## Agent Execution Notes

- Shared steps: use the same visual brief, source images, safety rules, output
  format, placement path, and acceptance criteria.
- Codex adapter: use the active native image generation/editing tool. Do not
  require the user to select a model name or configure an API key for this
  route. When it is limited, ask before using Gemini or local Qwen.
- Claude adapter: use Claude's native image-capable tool when exposed. Without
  one, new images and edits go through the Codex and Gemini CLI route below
  (Codex first; Gemini, then local Qwen, only after the user agrees); images that
  must not be uploaded go through the local edit route (existing image) or the
  local text-to-image route (new image) when this Mac has them; otherwise use
  the approved shared image CLI/API or browser/manual route.
- AntiGravity adapter: use AntiGravity's native image tool (`nanobanana 2` model
  configuration when applicable); when it is unavailable or limited, ask before
  using the Codex and Gemini CLI route below or local Qwen.
- Fallback: ask before enabling a paid/API route; if no generation route is
  authorized, deliver the final prompt and exact placement/verification steps.
- Verification: confirm subject fidelity, dimensions/aspect ratio, text policy,
  requested edits, file readability, and final placement identically.

## 共用個人資產

產出使用者個人或品牌用途的圖像時，先查 `{{SYNC_ROOT}}/knowledge/個人資產索引.md`，
讀其中列出的視覺識別指標檔取得目前的視覺識別與角色資產（沒有這份索引就跳過）；一般性、非品牌的生圖需求不需要載入。

## When To Use

Use this skill when the user asks for:

- new images, illustrations, covers, thumbnails, backgrounds, teaching visuals,
  game assets, badges, icons, comics, storyboards, or social visuals;
- edits to an attached or referenced image, such as restyling, changing the
  background, adjusting composition, creating variants, or making transparent
  assets;
- image prompts for later generation;
- guidance on where generated images should be saved or copied inside a project,
  Obsidian vault, slide deck, website, or asset folder.

If the request is really a deterministic diagram, chart, UI mockup, PowerPoint
layout, SVG icon, or code-native canvas element, decide whether a code/vector
tool is more appropriate before using image generation.

## Workflow

1. Identify the output intent: image generation, image editing, prompt writing,
   or asset placement.
2. Extract the minimum useful prompt fields:
   - purpose;
   - aspect ratio or target size;
   - subject and scene;
   - style;
   - colors;
   - text policy;
   - constraints and exclusions.
3. If enough information is present, generate or edit directly. Ask a short
   clarification only when the missing detail changes the output materially.
4. Prefer "no text" for images unless the user explicitly needs text in the
   image. Important text is usually better added later in slides, HTML, Canva,
   or another editor.
5. After generation, report the useful result and any local path or project
   placement action that was actually completed.
6. An AI image that goes into a deliverable gets a record next to it (engine,
   prompt, references): read `references/ai-image-record.md`. A set of images that
   must look alike (deck pages, carousel, infographic zone plates) also follows
   `references/series-consistency.md` for the style reference, size and engine
   switches.

### Visual Prompt Kit｜Landing Page 圖卡

當上游 `visual-prompt-kit` 交出 Landing Page 圖卡的圖面示意或正式生圖時，先讀任務的
`visual-dna.yaml` 與對應 brief。這條路徑的目的不是把每張圖片重新設計一次，而是讓 Hero、
痛點、成果與流程圖在不同尺寸中保持同一個已確認的 Style Library DNA。

- **圖面示意**：只接收最高優先區塊的已選風格示意。`style.source=library` 時，先執行
  `{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py --library <styles.yaml> visual-dna.yaml`；未 PASS、缺少完整
  `style.library_record` 或缺少逐字 `style.reference_prompt` 時，不得生成。
- **正式生圖**：先執行 `{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_landing_page_approvals.py briefs/landing-page-approval-log.md`
  驗證四道確認，再執行相同的 DNA 驗證。僅接收每張都完整展開的 Prompt Stack，不能接受
  「同上 DNA」或只有 YAML 路徑的交棒。Claude 走 `codex_image.py` 時每張都加
  `--approval landing-page:briefs/landing-page-approval-log.md --style-library <styles.yaml>`，確認紀錄與 DNA 驗證都由腳本在
  呼叫引擎前跑（見〈Codex 與 Gemini CLI 生圖〉的核准閘門）。
- **每張 Prompt Stack** 必須具備：固定 Visual DNA 前綴（原始 `reference_prompt`、配色、字體、
  構圖與人物策略）／本張內容與佈局／固定風格與否定後綴（來源 `chars`、語言否定提示與共用禁項）。
  前綴與後綴必須逐張完全一致；中段才可隨區塊功能、比例和具體視覺錨點改變。
- **驗收**：回傳實際像素尺寸，逐張檢查比例、核准文字白名單、具體視覺錨點、完整 DNA 前後綴與
  無假文字。任一張偏離時，只重生該張，不裁切、拉伸或用下一張的風格覆蓋它。

生圖照〈Agent Execution Notes〉各 Agent 的路線（Claude 沒有內建生圖工具時，就是下方〈Codex 與 Gemini CLI 生圖〉）；
不因驗證需求另開 API 或新 provider，換引擎照〈Core Rule〉先問。

### Visual Prompt Kit｜圖面示意（所有圖卡共用）

除 Concept Card 外，所有由 `visual-prompt-kit` 交出的圖卡都先依
`references/visual-prompt-kit-preview-generation.md` 生成圖面示意：路徑 1／2／參考圖是 1 張、
路徑 3 是 3 張。示意只寫入 drafts，必須沿用已確認內容、比例、文字白名單與暫定 DNA，不能當成
正式圖或直接放進 Archive。使用者確認後，正式圖仍依最終 Prompt 重新生成。Concept Card 不走這個圖面示意
路徑：它先確認 DNA、DNA 合併方案與比例、中文格式化最終 Prompt，然後才單次生成正式圖。

### Visual Prompt Kit｜Concept Card（可選比例）

當上游 `visual-prompt-kit` 交出「Concept Card 正式生圖」時，這不是一般封面或長內容知識圖卡。
它只生成 **1 張使用者已確認比例的極簡手繪概念圖卡**，必須保持一個核心命題、單一視覺隱喻與大量留白。

開始前必須檢查交接包中的 `briefs/concept-card-approval-log.md`，並執行：

```text
{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py \
  briefs/concept-card-approval-log.md
```

只有 `PASS` 才能啟動原生生圖；缺少交接包、三道確認未完成，或 `person.mode` 不是 `none` 時，
停止並回到上游確認流程。Claude 走 `codex_image.py` 時一律加
`--approval concept-card:briefs/concept-card-approval-log.md`，腳本會在呼叫引擎前再跑一次這個驗證器，連同 DNA 驗證
（`--placement concept-card`）與方案驗證。不得用未確認的提案或其他 Concept Card 的內容代替。

交接包必須包含 `visual-dna.yaml`、已確認的 `briefs/concept-card-proposals.md`、唯一的
`briefs/concept-card-final.md`、圖中文字白名單、目標比例和指定輸出路徑。最終 Prompt 必須依同一份 DNA、
選定方案、比例與文字腳本完成確認，且不另產生內容示意。這條路徑是「文字例外」：主標、副標與最多三個必要標籤必須依白名單
逐字生成，不能因一般圖片的無文字偏好而移除或自行改寫；其他文字一律排除。

若 Concept Card 選定 Style Library，先以 `validate_visual_dna.py --placement concept-card` 驗證。
原始 `style.reference_prompt` 與完整 `style.library_record` 是稽核資料，生圖只使用
`style.resolved_design` 的有效風格描述、保留特徵與硬性排除；不得把相互衝突的原始風格特徵
直接送入 Prompt，再用後段文字嘗試覆寫。

生成後必須驗收：實際像素符合 `composition.aspect_ratio`、白名單以外的文字不存在、沒有任何人物／人臉／手部／剪影／人形
輪廓、沒有多欄資訊圖或複雜流程圖，且遮住文字後仍能看懂物件、動作與結果。任何一項失敗時，
只針對失敗項重生，不得裁切、拉伸或靜默交付。完整交接與驗收規格見
`references/concept-card-generation.md`。

### 全文章最高密度知識圖卡（9:16）

當使用者提供完整文章並明確要求「知識圖卡」、「盡量全部包含」或「最高密度」時，預設是
**單張 9:16 直式深度知識圖卡**，不是只放標題、金句與三個摘要的語錄卡。若使用者已指定
風格，直接沿用；未指定時才由上游視覺提案流程完成風格選擇。

生成前必須先建立可讀的內容覆蓋計畫，至少涵蓋原文中實際存在的：

1. 故事或問題情境；
2. 原因、心理機制或矛盾；
3. 核心框架、判斷法或關鍵區辨；
4. 行動方法、步驟或資源；
5. 結論或核心金句。

不可因插畫美感把其中任何一類縮成一句泛泛摘要。把所有會出現在卡上的文字以逐字清單放進
Prompt；插畫、分隔線、箭頭與小圖示只服務於閱讀順序，不得覆蓋、擠壓或取代知識文字。
使用 `scripts/validate_high_density_knowledge_card_plan.py` 先驗證計畫結構。接著依共同流程產出
路徑 1／2／參考圖的 1 張、或路徑 3 的 3 張 9:16 圖面示意；使用者確認後才接受完整 Prompt。
正式生圖前另執行 `{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py`
`briefs/knowledge-card-approval-log.md`（Claude 走 `codex_image.py` 時加
`--approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`，計畫、DNA 與確認紀錄會一起驗）。計畫驗證器會擋下沒填完的範本（`{…}` 佔位、範本原句、空白欄位）。
示意只能放 drafts，正式圖必須重新生成。

生成後依序檢查：文章五類內容是否真的都被呈現、逐字文本是否可讀且無憑空增寫、只有明列的
外語點綴文字、沒有敘事頁碼／Logo／浮水印，及實際像素是否符合目標比例。目標為 9:16 時，
使用 `scripts/validate_image_aspect.py --ratio 9:16 <image.png>`；不通過時只重生失敗成品，
不得裁切、拉伸或靜默交付。

三個 Agent 共用同一份內容覆蓋計畫、Prompt 與驗收結果：Codex 使用原生 image tool；Claude
沒有內建生圖工具，走〈Codex 與 Gemini CLI 生圖〉（`codex_image.py --shape portrait --size 1080x1920 --record`；
不加 `--size` 時 Codex 直圖常是 2:3，過不了上面的 9:16 驗證）；AntiGravity 使用其原生 image tool。換到下一個引擎前照〈Core Rule〉先問使用者。
工具不同不改變文字覆蓋、比例與驗收契約。

## Prompt Template

```text
Generate an image:
Purpose:
Aspect ratio:
Subject:
Scene:
Style:
Colors:
Text:
Constraints:
```

## Editing Images

When the user provides or references an image:

- preserve the user-specified subject, identity, composition, or object if they
  ask to keep it;
- state the intended edit in the prompt rather than rewriting the whole image
  from scratch;
- for transparent-background assets, request a clean isolated subject and avoid
  complex semi-transparent edges when possible;
- if the user needs project assets, copy or move the final file only when a
  concrete destination is requested and available.

### 本機改圖（Apple Silicon Mac）

Apple Silicon Mac（統一記憶體 48GB 以上）裝了 `media-asset-kit` 的 `qwenedit` 元件時，可以在本機用
Qwen-Image-Edit-2511 照中文指令改圖（2026-11-26 決定接入）。圖與指令都不離開這台電腦。

什麼時候走這條：

- Agent 沒有內建改圖工具（例如 Claude Code），使用者要改一張現有的圖；
- 圖不能上傳：學生、家人或客戶的照片、含個資或未公開的素材；
- 使用者點名要本機改。

不走這條：從文字生成新圖（這條只改現有的圖）；Agent 有內建工具、圖也不私密時，照〈Core Rule〉用內建工具。
這台沒裝或記憶體不夠時，回到內建工具或 Fallback，不替使用者下載模型。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" status                       # qwenedit 是不是已安裝
python3 "$K" edit --image in.png --prompt "把背景換成教室，人物的臉、衣服和姿勢都不變" --out out.png
python3 "$K" edit --image a.png --image b.png --prompt "把圖 2 的杯子放到圖 1 的桌上" --out out.png
```

- 指令寫清楚兩件事：要改什麼、哪些要保持不變。中文可以。
- 尺寸預設照第一張輸入圖，長邊縮到 1024 以內；要固定尺寸加 `--width`、`--height`。
- 品質：預設 20 步，最忠於原圖，1024×1024 一張約 11 分鐘（M5 Pro 64GB 實測）；長時間工作用背景執行。
  `--quality fast` 用 Lightning 4 步，約 3 分鐘，但整張顏色會被拉得過飽和，改動處旁可能有殘影，
  只用來先試方向，確定後用預設品質重跑一次再交付（2026-11-26 對照後決定）。
- 驗收：和原圖並排看，只有要改的地方變了，其他地方（臉、文字、構圖、顏色）沒有被一起改掉；實際像素符合要求。
  **有的圖會被整張重畫**：2026-11-26 實測一張山路照片加紅車，車加上了，但山形、彎道方向都和原圖不同（換尺寸重跑結果一樣）；
  同一天的海岸照片加熱氣球則只改了該改的地方。所以每張都要並排比，不能只看要改的東西有沒有出現。
  沒過就換一個 `--seed` 或改寫指令再跑，不裁切、不手動修補後當成功交付。
- 交付時寫明這張是本機改圖做的、用了哪一種品質模式。

### Codex 與 Gemini CLI 生圖（沒有內建生圖工具時）

Agent 沒有內建生圖工具（例如 Claude Code）時，借用 Codex CLI 自己的 image_gen 來畫，路線依序是 Codex、AntiGravity CLI 內建的 Gemini、下方的本機生圖（Qwen）（2026-11-26 決定）；往下一個換之前一律先問使用者（2026-11-27 決定）。Agent 只負責寫提示詞與驗收。用的是使用者 ChatGPT 與 AntiGravity 方案的額度，不需要 API key，也不另寫 API 程式。

```bash
G="{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py"
python3 "$G" --prompt "提示詞或文字檔路徑" --shape landscape --out cover.png
python3 "$G" --prompt "Keep exactly the same person as <image1> ..." --ref person.png --shape landscape --size 1344x768 --out frame.png
```

- 這就是 Claude 生圖的正式路線，照用不必另外問；要問的是往下換引擎（Gemini、本機 Qwen）的時候。
- 預設 `--engines codex`：只用使用者同意過的引擎。沒畫出來時印出原因和一行 `ASK：…` 並以 3 結束；Agent 照那行問使用者（等額度恢復、改用 Gemini、改用本機 Qwen，被擋就先改寫畫面），同意後才加 `--engines codex,gemini` 重跑。Gemini 由 `agy -p` 在 `--sandbox` 加 `--dangerously-skip-permissions` 的無人值守模式下、在新的暫存資料夾裡執行。
- 一次一張；`--ref` 可重複，依序對應 `<image1>`、`<image2>`…。**Codex 內建 image_gen 每次最多收 5 張參考圖**（2026-12-01 實測：給 6 張時 Codex 回 `referenced_image_paths must contain at most 5 paths`，整次沒畫，腳本只報「沒有生出圖」）；系列圖的風格樣張＋四個角色就滿了，身高對照圖改由樣張承擔或拿掉。`--shape` 選 `square`、`landscape`（16:9）、`portrait`（9:16）；要精確像素加 `--size 寬x高`，會置中裁切再縮放（要有 ffmpeg）。
- 引擎存出來的檔要是讀得到尺寸的 PNG、JPEG 或 WebP 才算成功（擋下用程式畫的佔位文字檔）；格式和 `--out` 副檔名不同時（例如 JPEG 存成 image.png）用 ffmpeg 轉成副檔名的格式。`--no-overwrite` 會在 `--out` 已存在時停下（回 2），要求「不得覆寫同名檔」的流程加這個並用版本化檔名。沒加 `--size` 時，實際比例和 `--shape` 差超過 3% 會印 `WARN`（Codex 的橫圖常是 3:2）；需要剛好的比例就加 `--size`。
- Codex 只負責畫，不叫它存檔或搬檔；腳本從這次執行自己的 session 資料夾（`$CODEX_HOME/generated_images/<session id>/`，id 印在 log 開頭）取圖。原因（2026-11-30 實測）：叫 Codex 自己把圖存成 `image.png` 時，它會去翻所有 session 的資料夾找最新的圖，好幾張同時跑時會搬到別張剛畫好的圖（媽媽的圖存成了女兒那張），也曾卡在找檔案 6 分鐘。改成只畫之後，一張約 20～25 秒。那個資料夾沒有圖時，失敗原因會寫明；工作資料夾裡若有 `image.png` 才退回用它。並行跑完後仍要比對檔案雜湊有沒有重複，並逐張看過人物有沒有放錯。
- **核准閘門**：visual-prompt-kit 交來的正式圖（不含圖面示意）一律加 `--approval <類型>:<確認紀錄>`，類型是
  `concept-card`、`landing-page`、`high-density-knowledge-card`、`infographic`、`cover`、`carousel`。腳本在呼叫引擎前，
  於同一行程跑完這個版位生圖前必跑的全部驗證器：
  - 確認紀錄：旁邊 visual-prompt-kit 的 `validate_<版位>_approvals.py --during-generation`（「正式生圖」是 `not-started`
    或 `in-progress` 都算通過，`done` 擋下）。
  - 所有類型：`validate_visual_dna.py <任務>/visual-dna.yaml`（Concept Card 加 `--placement concept-card`；
    `style.source=library` 時要帶 `--style-library <風格庫>/styles.yaml`，沒帶就不會過）。
  - Concept Card 另跑 `validate_concept_card_proposals.py <任務>/briefs/concept-card-proposals.md`；高密度知識圖卡另跑本 skill 的
    `validate_high_density_knowledge_card_plan.py <任務>/briefs/knowledge-card-content.md`；資訊圖另跑
    `validate_infographic.py <任務>/infographic.yaml`。
  - `<任務>` 是確認紀錄所在 `briefs/` 的上一層（visual-prompt-kit 的輸出結構）；檔案放在別處時加
    `--approval-input <鍵>=<路徑>`（鍵：`visual-dna`、`proposals`、`plan`、`spec`）。
  - 缺任何一個輸入、任何一支沒 PASS、找不到驗證器或驗證器出錯，都回 4，不呼叫任何引擎；所有問題一次列出。
    DNA 和資訊圖驗證要 PyYAML，用 `python-tools-python` 執行 `codex_image.py`（缺套件時會擋下並提示）。
  - 加 `--record` 時紀錄的 `options.approval` 會寫上類型。一般生圖不用加，行為不變。
- 加 `--record` 會在成功後寫 `<輸出檔>.ai.json`（引擎、提示詞、參考圖，格式見 `references/ai-image-record.md`）；預設不寫，以免影響其他技能的批次流程。要放進成品的圖都加。
- 成功印 `RESULT ok=yes engine=<codex|gemini> path=<檔>`；全部失敗印出各引擎的原因與 log 路徑，再印 `ASK` 回 3（Gemini 也失敗時，問的是改用本機 Qwen，這支腳本不會自己跑它）；參數錯誤回 2；核准閘門沒過回 4；原因從 log 讀出來，分得出額度用完（附幾點恢復）、登入失效、沒裝、逾時，其他才寫「看 log」。被擋時先改寫畫面，不靠換模型硬做。
- 提示詞和參考圖會送到 OpenAI（Codex）或 Google（Gemini）：私人照片、學生或客戶的臉、未公開素材不送，改走下方本機路線。
- 兩個 CLI 都沒裝或都不能用時，先問使用者；同意後 Apple Silicon Mac 走下方本機路線，其他電腦回到 Fallback。
- 驗收照〈Agent Execution Notes〉的 Verification，比例用 `scripts/validate_image_aspect.py` 量實際像素（`--size 1344x768` 是 7:4，用 `--ratio 7:4`）。
- 實測（2026-11-26）：附一張參考圖畫 1344×768，Codex 約 47 秒、Gemini 約 68 秒，人物、眼鏡、髮型、衣服都照參考圖。

### 本機生圖（Apple Silicon Mac）

Apple Silicon Mac（統一記憶體 48GB 以上）裝了 `media-asset-kit` 的 `qwenimage` 元件時，可以在本機用 Qwen-Image 2.1 從文字生成新圖（2026-11-26 決定接入），提示詞不離開這台電腦。**只能非商業使用**（Qwen RESEARCH LICENSE）。

什麼時候走這條：要畫新圖而內容不能上傳、使用者點名本機，或 Codex 與 Gemini 都畫不出來（沒登入、額度用完、被擋）而且使用者同意改用本機。營利用途（含收費課程）不走這條。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" image --prompt "Studio photo of ..., plain light grey background. No text, no watermark." --width 1024 --height 1024 --out out.png
```

- 預設 50 步（上游做法）；1024×1024 約 2.5 分鐘。英文、像攝影師描述畫面的長提示詞效果最好，房間裡的東西不要一樣一樣列（上游經驗，列太多畫面會亂）。
- 只畫新圖；要沿用某張圖裡的人或物，改走上方本機改圖。交付時寫明這張是本機 Qwen-Image 2.1 畫的、不能商用。
- 不能帶參考圖：系列圖（簡報、輪播）換到這條時風格可能和樣張不一致，問使用者時要先講（`references/series-consistency.md`）。
- 收費課程的教材、講義、簡報也算營利用途，不用這條的圖；生出的圖照 `references/ai-image-record.md` 記 `qwen-image`，
  收費成品跑 `ai_image_record.py check --commercial` 會擋下；`engine=other` 的圖在 `--commercial` 也一律擋下（授權是手填的，要人工確認條款後另行處理）。

### 資訊圖底圖（visual-prompt-kit infographic plate）

`visual-prompt-kit` 交出單畫布資訊圖的 plate 時：

- 先確認 `validate_infographic_approvals.py` 已 `PASS`（交接包會附確認紀錄）。
- 底圖像素要等於畫布：Claude 用 `codex_image.py --size <畫布寬>x<畫布高> --record --approval infographic:briefs/infographic-approval-log.md`；原生工具不能指定像素時存檔後量尺寸，不符就重生。
- 提示詞要逐字帶上 `visual-prompt-kit/references/placements/infographic.md` 的「plate 禁項段」，並寫 AI 圖紀錄；
  疊字前 `validate_infographic.py --plate` 會核對紀錄裡的提示詞有沒有帶到禁項段。
- 長圖分區生成時，每一區各自一張、各自一份紀錄，尺寸用該區的像素。

## Safety And Secrets

- Never ask the user to paste API keys into chat, `AGENTS.md`, Obsidian notes,
  or repo files.
- If an API route is explicitly requested, keep the key only in
  `{{CODEX_HOME}}/secrets/<service>_api_key` (folder `700`, file `600`) or load it
  from an environment variable; never in a repo, `.env`, LazyPack or notes.
- For public LazyPack documentation, keep paths portable with placeholders such
  as `{{CODEX_HOME}}`, `{{PROJECT_ROOT}}`, and `{{OBSIDIAN_VAULT}}`.

## Reference

Read `references/imagegen-codex-workflow.md` for examples, native adapter guidance,
and common pitfalls. Read `references/ai-image-record.md` for the per-image record
format and its checker, and `references/series-consistency.md` for a set of images
that must share one style (style reference per route, sizes, engine switches). For full-article 9:16 knowledge cards, read
`references/high-density-knowledge-card.md` and use its content-coverage template.
For a Concept Card with approved visual DNA, a DNA-merged proposal, and ratio from `visual-prompt-kit`, read
`references/concept-card-generation.md`.
AGENT_LAZYPACK_IMAGE_GENERATOR_SKILL_MD_0E95F5A366

# image-generator/references/ai-image-record.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/ai-image-record.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/ai-image-record.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_AI_IMAGE_RECORD_MD_873DA2A7BE'
# AI 圖紀錄格式（ai-image-record-v1）

每一張要交付或要放進成品的 AI 圖，都在圖旁邊放一份紀錄，記下用哪個引擎、送出的提示詞與參考圖。
這是三個 Agent、所有會生圖的技能共用的唯一格式：`soil-image-deck`、`yaml-image-deck`、
`visual-prompt-kit` 的資訊圖底圖，以及一般簡報裡用到的 AI 圖都沿用這一份，不另訂格式。

## 為什麼要記

- 事後查得到每張圖是哪個引擎畫的：本機 Qwen-Image 只能非商業使用，收費課程的教材不能用它的圖。
- 風格漂移或要重生時，拿得到當時的提示詞與參考圖，不必猜。
- 紀錄裡的 `sha256` 綁住圖檔本身；重生或改圖後沒重寫紀錄，檢查就會失敗，不會拿舊紀錄充數。

## 檔名與位置

- 圖 `<名稱>.<副檔名>` 的紀錄是同一資料夾的 `<名稱>.<副檔名>.ai.json`，例如 `page_01.png` → `page_01.png.ai.json`。
- 紀錄跟著圖走：把退件的圖移到別的資料夾（例如 `rejected/`）時，紀錄一起移。
- 只記 AI 生成或 AI 改過的圖。本機程式產生的圖（SVG 疊字、裁切副本、總覽圖）不記；資訊圖的成品
  `final.png` 是底圖加原生疊字，只記底圖。

## 欄位

| 欄位 | 內容 |
| :-- | :-- |
| `schema` | 固定 `ai-image-record-v1` |
| `image` | 圖檔名（不含資料夾） |
| `sha256` | 圖檔內容的雜湊；圖一改就對不上 |
| `format`、`width`、`height` | 從檔頭讀出的格式與實際像素 |
| `engine` | 下表其中一個 |
| `uploaded_to` | 提示詞與參考圖送去哪裡：`openai`、`google`、`meta`、`none`、`unknown`（由 `engine` 決定） |
| `license` | `provider-terms`（照該服務自己的條款）、`non-commercial`（只能非商業使用）、`unknown`（還沒確認） |
| `route` | 怎麼生的，例如 `image-generator/scripts/codex_image.py`、`native image tool`、`media_kit.py image` |
| `prompt` | 實際送出的完整提示詞，不是摘要 |
| `references` | 參考圖清單，每筆 `{file, sha256}`；黃金樣張也記在這裡 |
| `options` | 其他參數，例如 `shape`、`size` |
| `note` | 補充；`engine: other` 時必填，寫明是哪個工具或模型 |
| `created_at` | 寫入時間（含時區） |

| `engine` | 是什麼 | 送到 | 授權類別 |
| :-- | :-- | :-- | :-- |
| `codex-native` | Codex 對話裡的內建生圖 | openai | provider-terms |
| `codex-cli` | `codex_image.py` 的 codex 引擎 | openai | provider-terms |
| `gemini-cli` | `codex_image.py` 的 gemini 引擎（AntiGravity CLI） | google | provider-terms |
| `antigravity-native` | AntiGravity 對話裡的內建生圖 | google | provider-terms |
| `muse-image-gen` | Meta Muse 對話裡的內建生圖 | meta | provider-terms |
| `qwen-image` | `media-asset-kit` 本機 Qwen-Image 生圖 | none | non-commercial |
| `qwen-image-edit` | `media-asset-kit` 本機 Qwen-Image-Edit 改圖 | none | non-commercial |
| `other` | 其他工具；`note` 要寫明 | unknown | 預設 unknown，可用 `--license` 記下；但 `--commercial` 一律擋下 `other` |

授權類別只是分類，不是法律意見；`provider-terms` 代表要照該服務當下的條款。

## 怎麼寫

`codex_image.py` 加 `--record` 會在成功後自動寫好紀錄（預設不寫，避免影響其他技能的批次流程）：

```bash
G="{{SYNC_ROOT}}/skills/image-generator/scripts"
python3 "$G/codex_image.py" --prompt prompt.txt --ref slides/images/page_02.png \
  --shape landscape --size 1920x1080 --out slides/images/page_03.png --record
```

原生工具或本機 Qwen 生的圖，存進專案後補寫一筆：

```bash
python3 "$G/ai_image_record.py" write --image slides/images/page_01.png \
  --engine codex-native --prompt-file prompts/page_01.txt --ref slides/images/page_02.png
```

## 怎麼查

交付前對成品用到的圖跑一次；收費課程或任何營利用途加 `--commercial`：

```bash
python3 "$G/ai_image_record.py" check slides/images --commercial
```

資料夾只看第一層的 png、jpg、jpeg、webp。任何一張沒有紀錄、紀錄對不上、沒有提示詞，或（加
`--commercial` 時）用了 `non-commercial`／`unknown` 引擎或任何 `engine: other` 的圖，就回 `FAIL` 並以 1 結束。
`other` 的授權是手填的，紀錄改得動，所以收費成品不靠它放行：先人工確認該工具的條款，再決定要不要改用清單內的引擎重生。
已知引擎的 `license`、`uploaded_to` 由引擎決定，手改紀錄會被擋下。最後一行列出各引擎各幾張，
交付回報照抄這一行。

## 驗收

- 成品用到的每張 AI 圖都 `OK`，最後一行是 `PASS`。
- 收費課程的成品加跑 `--commercial` 也是 `PASS`；不通過就重生那幾張，不換成沒有紀錄的圖。
- 交付回報寫出各引擎張數；有用到 `qwen-*` 的要寫明「只能非商業使用」。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_AI_IMAGE_RECORD_MD_873DA2A7BE

# image-generator/references/concept-card-generation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/concept-card-generation.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/concept-card-generation.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_CONCEPT_CARD_GENERATION_MD_7ED610DB59'
# Concept Card 正式生圖交接規格

此規格只處理由 `visual-prompt-kit` 已確認後交出的 **單張、使用者已確認比例的極簡概念圖卡**。它不是 Cover，
不保留封面人物；也不是高密度知識圖卡，不摘要全文或加入步驟、列表與多欄資訊。

## 最終 Prompt 交接（正式生圖前）

Concept Card 的風格確認不是直接生圖。上游必須先確認完整有效 DNA，再以同一份 DNA 提出三個含
文字腳本的圖像方案，並由使用者選定方案與 `composition.aspect_ratio`，最後確認唯一的中文格式化
最終 Prompt。Concept Card 不產生內容圖面示意；完成三道確認後才可進行**1 張**正式生圖。

- 只讀已確認的 `briefs/concept-card-proposals.md` 中之已選方案、`visual-dna.yaml`、比例與圖中文字白名單；
  不得用未選方案、只有風格名稱的描述或其他任務內容補足。
- 不依路徑 1／2／3 分別產出 1／3 張內容圖。路徑差異已在 DNA 選擇階段結束；這一關只核對**已選內容方案的唯一最終 Prompt**。
- 先執行 `validate_concept_card_proposals.py briefs/concept-card-proposals.md` 與
  `validate_visual_dna.py --placement concept-card`；使用風格庫時加上 `--library`。
- 遮字語意、無人物、逐字文字白名單與已確認比例必須寫入最終 Prompt，並在正式圖完成後驗收。
- 使用者未確認「最終 Concept Card Prompt」前，停止在此關；不得先生成草稿、預覽圖或 Archive 圖檔。

## 啟動閘門

下游只接受下列任務結構：

```text
100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/
├── visual-dna.yaml
├── briefs/
│   ├── concept-card-final.md
│   ├── concept-card-proposals.md
│   └── concept-card-approval-log.md
└── assets/images/
```

執行前在任務目錄中驗證：

```text
{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_visual_dna.py \
  --placement concept-card \
  [--library <風格庫>/styles.yaml] \
  visual-dna.yaml

{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_proposals.py \
  briefs/concept-card-proposals.md

{{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_concept_card_approvals.py \
  briefs/concept-card-approval-log.md
```

三個驗證都必須通過。若不通過、缺少 `concept-card-final.md`、缺少 `concept-card-proposals.md`、缺少 `visual-dna.yaml`，或 `person.mode` 不是 `none`，
不得生成；清楚指出哪個閘門未通過，回到上游流程。

## 生圖輸入契約

以 `concept-card-final.md` 為唯一內容來源，不自行擴寫文章。原生生圖 Prompt 至少逐項轉入：

- 核心命題、核心視覺隱喻、主要物體、動作／變化與語意驗證；
- `composition.aspect_ratio` 的畫布、依比例調整的單一圖解與大量乾淨留白；
- 背景、手繪線條、色彩與字體的 Design Anchor；
- 主標、副標、必要標籤的逐字繁中白名單；
- `person.mode: none` 與所有排除項目。

若 `style.source=library`，原始 `style.reference_prompt` 與 `style.library_record` 只供稽核，
不得直接放進生圖 Prompt。必須使用 `style.resolved_design.active_reference_prompt`、
`retained_traits` 與共用 DNA 欄位作為有效視覺來源；`excluded_traits` 是強制排除清單，
不得以最後一段自然語言覆寫取代。

Prompt 必須明示：只有白名單的台灣繁體中文文字可以出現；禁止英文、日文、Logo、署名、
浮水印、假文字與未核准標籤。主標與副標不是選配，不得因「少文字」而省略；然而不得加入
完整段落、方法清單、案例、日期或促銷資訊。

## 原生生圖與檔案落點

1. Codex、AntiGravity 使用原生生圖工具；Claude 沒有內建生圖工具，走 `SKILL.md`〈Codex 與 Gemini CLI 生圖〉
   的 `codex_image.py`（這是 Claude 的正式路線，不必另外問）。不要求 API key 或模型名稱；換到下一個引擎前先問。
2. 一次只生成 1 張最終圖。正式圖是唯一一次內容生圖，沒有可轉交、封存或重用的內容示意圖。
3. 若使用者指定存檔，或成品將被專案引用，將選定成品放到：

   ```text
   100_Todo/projects/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/images/
   ```

   不得覆寫同名既有圖檔；重生使用版本化檔名。Claude 走 `codex_image.py` 時加 `--no-overwrite`，檔名已存在會停下（回 2）；
   並加 `--approval concept-card:briefs/concept-card-approval-log.md`（選了 Style Library 再加 `--style-library <styles.yaml>`）：
   確認紀錄、`validate_visual_dna.py --placement concept-card` 與 `validate_concept_card_proposals.py` 任一沒 PASS 或缺檔時不呼叫引擎（回 4）。
4. 若該路線無法保留指定文字、比例或無人物規格，回報限制並等待使用者決定是否換到下一個已核准的
   引擎；不得私自換用付費 API 或改變已確認內容。

## 驗收與重生

完成後依序檢查：

1. 以 `scripts/validate_image_aspect.py --ratio <composition.aspect_ratio> <image.png>` 驗證實際像素。
2. 只出現白名單內的繁體中文字；沒有英文、日文、亂碼或假文字。
3. 沒有任何人物、人臉、手部、剪影或人形輪廓。
4. 只有一個主要物件或不可拆分的一組場景；沒有多欄資訊圖、心智圖、Dashboard、複雜流程圖。
5. 畫面保留大量留白，具備黑／深灰手繪線條與最多兩種有語意的強調色；沒有寫實光影、3D、漸層
   或無關裝飾。
6. 遮住文字後，仍可從物件、動作與結果讀出核心命題。

有任一失敗時，僅重生該張圖片並重做完整驗收。不得以裁切、拉伸、人工補入未確認文字或
口頭聲稱通過取代驗收。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_CONCEPT_CARD_GENERATION_MD_7ED610DB59

# image-generator/references/high-density-knowledge-card.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/high-density-knowledge-card.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/high-density-knowledge-card.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_HIGH_DENSITY_KNOWLEDGE_CARD_MD_1A517138D5'
# 全文章最高密度知識圖卡契約

適用於使用者提供一篇完整文章，並要求「知識圖卡」、「盡量全部包含」或「最高密度」時。
成品是**一張 9:16 直式、可獨立閱讀的深度知識圖卡**；它不是輪播圖卡，也不是只放一則
金句的海報。

## 先做內容覆蓋，而非先想插畫

先從原文抽出所有可獨立理解的論點，按下列五類映射到圖卡。若原文沒有某一類，可明確標記
「原文無此類」，不可捏造；若有，就不能為了畫面簡潔而刪成泛泛摘要。

| 覆蓋類別 | 要回答的問題 |
|---|---|
| 故事或問題情境 | 發生了什麼？讀者正卡在哪裡？ |
| 原因／心理機制 | 為什麼會發生？彼此各處於什麼狀態？ |
| 核心框架／判斷法 | 用什麼概念重新理解問題？ |
| 行動方法 | 下一步怎麼做？順序或邊界是什麼？ |
| 結論／核心金句 | 最後必須帶走的判斷或提醒是什麼？ |

## 生成前計畫檔

在任務目錄建立 `briefs/knowledge-card-content.md`，再執行：

```text
scripts/validate_high_density_knowledge_card_plan.py briefs/knowledge-card-content.md
```

使用下列格式；每個區塊都要有具體內容。卡片文字可以依讀性拆成多個小段，但必須忠於下方
覆蓋內容。

```markdown
# 全文章最高密度 9:16 知識圖卡計畫

## 文章內容覆蓋

### 故事或問題情境
- {從原文保留的情境、衝突或痛點}

### 心理機制或原因
- {從原文保留的因果、心理狀態或矛盾}

### 核心框架或判斷法
- {從原文保留的概念、模型、區辨或原則}

### 行動方法
- {從原文保留的具體步驟、順序、資源或邊界}

### 結論或核心金句
- {從原文保留的最終結論}

## 卡片文字（逐字）

- 主標題：{台灣繁體中文}
- 副標題：{台灣繁體中文}
- 內文區塊：{依五類覆蓋整理的所有正文、對比、步驟與金句}
- 允許的外語點綴：{若無則寫「無」}

## 視覺裝飾與閱讀順序

- {由上到下的閱讀順序；每個插畫／箭頭／分隔線如何協助哪一段文字}

## 生成限制與驗收

- 目標比例：9:16
- 文字規則：台灣繁體中文；只允許上方明列的外語點綴。
- 禁止：不在清單內的外語招牌或文字、敘事頁碼、hashtag、Logo、簽名、浮水印、價格、促銷。
- 驗收：五類文章內容均可在成品中讀到；圖像不遮文字；逐字文本、禁項與實際像素比例均已檢查。
```

## 生圖 Prompt 的必要結構

用可讀的標示區塊寫 Prompt，而非單段堆疊形容詞：

1. **Use case / Asset type**：明示「ultra-high-density 9:16 knowledge card」。
2. **文章內容完整性**：列出五類內容與它們的關係；說明這是可獨立閱讀的完整論述。
3. **風格與插畫**：描述風格、色彩、紙張／材質；逐項說明裝飾只協助閱讀。
4. **構圖與文字層級**：指定連續閱讀順序與高密度、但不可犧牲可讀性的原則。
5. **Text (verbatim)**：列出每一段實際文字；不能只說「加上本文重點」。
6. **Constraints**：外語白名單、禁止項、無額外招牌文字、比例與驗收。

可用細線、留白、分隔線、箭頭、器物、抽象符號、人物或空間插畫作裝飾；人物只有在原文情境
或使用者方向確實需要時才加入。**插畫是閱讀導航，不是主角。**

## 圖面示意與正式生圖

依 `visual-prompt-kit` 的共同圖卡流程，內容覆蓋與逐字文字確認後，必須先完成風格圖面示意：

- 路徑 1、2 或參考圖：1 張；路徑 3：3 張同一份內容、逐字文字、比例與閱讀順序的 9:16 示意。
- 示意只寫入 `100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/`，並回傳像素尺寸；
  不能放入正式圖目錄或 Archive。
- 使用者確認示意後，才提出完整 Prompt 並確認。正式圖必須以最終 Prompt 重新生成，示意不能直接升格。
- 正式生成前，除了內容計畫驗證，還要執行：

  ```text
  {{SYNC_ROOT}}/skills/visual-prompt-kit/scripts/validate_high_density_knowledge_card_approvals.py briefs/knowledge-card-approval-log.md
  ```

  未取得 `PASS` 不得正式生成。Claude 走 `codex_image.py` 時加
  `--approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`，腳本在呼叫引擎前會再驗一次確認紀錄，
  並一起跑 `briefs/knowledge-card-content.md` 的計畫驗證與 `visual-dna.yaml` 的 DNA 驗證（任一沒過或缺檔就回 4）。

## 生成後驗收與修正

1. 逐區對照內容覆蓋計畫，確認五類內容沒有缺漏或被錯誤合併。
2. 檢視可讀性：主標／區塊標／正文／步驟有明顯層級，線稿與裝飾不蓋住文字。
3. 對照 `Text (verbatim)`：不得有錯字、任意改寫、額外英文／日文招牌，或未核准的頁碼、Logo、
   浮水印。
4. 以實際檔案驗證比例：

   ```text
   scripts/validate_image_aspect.py --ratio 9:16 assets/images/<filename>.png
   ```

5. 缺的是內容或文字 → 以完整文字／內容覆蓋為唯一目標重生；缺的是比例 → 以畫布比例為唯一目標
   重生。一次只修正一個明確問題，避免把已正確的內容帶偏。

## 三 Agent 執行契約

- **Shared steps**：同一份計畫、同一份逐字文字、同一個比例、1／3 張圖面示意與同一套驗收。
- **Codex adapter**：使用原生 image tool；輸出後保存到任務目錄並跑驗證。
- **Claude adapter**：沒有內建生圖工具，走 `SKILL.md`〈Codex 與 Gemini CLI 生圖〉（`codex_image.py --shape portrait --size 1080x1920 --record --approval high-density-knowledge-card:briefs/knowledge-card-approval-log.md`）；輸出後保存到任務目錄並跑同一驗證。
- **AntiGravity adapter**：使用原生 image tool；輸出後保存到任務目錄並跑同一驗證。
- **Fallback**：上述路線不可用（額度、登入、被擋）時，保留同一份 Prompt 與驗收清單，照 `SKILL.md`〈Core Rule〉
  先問使用者，同意後才換下一個引擎。
- **Verification**：沒有通過內容覆蓋、可讀性、文字白名單與實際比例，不得稱為正式交付。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_HIGH_DENSITY_KNOWLEDGE_CARD_MD_1A517138D5

# image-generator/references/imagegen-codex-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/imagegen-codex-workflow.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_IMAGEGEN_CODEX_WORKFLOW_MD_502FEBA26E'
# Image Generator Reference: Three-Agent Image Workflow

This reference rewrites an external teaching guide on built-in image generation
into a workflow shared by Codex, Claude, and AntiGravity.

## Positioning

There are two possible image routes:

| Route | Best for | API key |
|---|---|---|
| Active Agent native image generation | ordinary image creation, teaching visuals, covers, thumbnails, image edits, simple assets | normally not required |
| Approved shared CLI/API/browser route | native tool unavailable, large batches, programmatic pipelines, or explicit cost tracking | depends on selected route and requires consent |

Default to the active Agent's native route. Mention a paid or key-based API only
when the user explicitly approves automation, large-scale generation, or API control.

## Beginner Requests

Useful prompt patterns:

```text
Generate a 16:9 teaching slide cover about AI helping teachers prepare lessons.
Style: bright modern illustration, warm classroom, clean composition.
Text: no text.
Constraints: no watermark, no futuristic UI, no clutter.
```

```text
Generate a transparent-background badge for a math game.
Subject: equation-solving champion badge.
Style: friendly classroom game asset.
Text: no text.
Constraints: clean silhouette, readable at small size.
```

```text
Edit the attached image into a YouTube thumbnail style.
Preserve the main person.
Change the background to a bright classroom.
Text: no text.
```

## Prompt Fields

Use these fields when the user needs help writing a prompt:

- Purpose: where the image will be used.
- Aspect ratio: 16:9, 1:1, 4:5, 9:16, transparent asset, etc.
- Subject: main person, object, scene, or concept.
- Scene: environment and composition.
- Style: photo, watercolor, modern anime illustration, flat editorial, etc.
- Colors: key palette or mood.
- Text: no text, or exact requested text if unavoidable.
- Constraints: no watermark, no logo, no clutter, no sci-fi UI, no fake text.

## Common Pitfalls

| Problem | Cause | Practical fix |
|---|---|---|
| User is unsure which quota is used | built-in image generation and API billing are separate systems | Use built-in image generation by default; API is only for explicit automation |
| Image contains poor text | image models may render text inaccurately | 一般圖片可改為無文字後製；但高密度知識圖卡或已確認的 Concept Card，必須保留逐字文字、逐區檢視並重生有缺字／錯字的成品，不可未經同意把文字改交外部排版 |
| 完整文章被做成少量摘要 | 先想畫面、沒有逐段盤點文章論點 | 建立五類內容覆蓋與逐字文本計畫；缺少故事、原因、框架、行動、結論任一類即重生 |
| Prompt 寫了比例但成品不對 | 只相信模型理解，沒有讀檔驗證 | 生成後以 `scripts/validate_image_aspect.py --ratio <比例>` 驗證實際像素（PNG、JPEG、WebP） |
| 出現未要求的英文／日文招牌 | 插畫場景自行補出環境文字 | 在 Prompt 建立外語白名單；生成後逐一檢視，未核准文字不可交付 |
| Transparent edges look messy | hair, smoke, glass, or semi-transparent objects are hard | Use a clean isolated subject and simple edges |
| Asset is hard to reuse | image stays only in generated output location | Copy it into the project or Obsidian attachment folder when requested |
| Prompt is too detailed without purpose | image loses focus | Start from purpose and composition, then add style and constraints |

## Project Placement

When the user wants the generated image saved into a standard four-box project,
prefer a task package under `100_Todo/projects/<image-task>/assets/images/`.
Use `200_Reference/docs/images/` only for deployable/static site assets and
`200_Reference/templates/images/` only for reusable templates. Do not create
project-root `assets/`, `public/`, or `src/` folders just for generated images.

- `{{PROJECT_ROOT}}/100_Todo/projects/<image-task>/assets/images/`
- `{{PROJECT_ROOT}}/200_Reference/docs/images/`
- `{{PROJECT_ROOT}}/200_Reference/templates/images/`
- `{{OBSIDIAN_VAULT}}/<note-folder>/attachments/`

Report the final path only after the file has actually been copied or created.

## Agent Execution Compatibility

- Keep the skill source in `{{SYNC_ROOT}}/skills/image-generator/`; each Agent
  reads it through its native skills entrypoint.
- Codex and AntiGravity use their native image tools. Claude has no native image
  tool, so its normal route is `scripts/codex_image.py` (SKILL.md〈Codex 與 Gemini
  CLI 生圖〉); moving to the next engine still needs the user's say. Use another
  approved shared CLI/API/browser route only when these are unavailable.
- Keep native metadata and commands in the corresponding adapter without forking
  the prompt, output, safety, or verification contract.
- Do not require API keys for normal image work.
- 當使用者要求全文章最高密度 9:16 知識圖卡時，三個 Agent 必須共用
  `references/high-density-knowledge-card.md` 的內容覆蓋、逐字文本與驗收契約；不可因原生工具不同
  而改成摘要卡或跳過實際比例驗證。
- 當上游 `visual-prompt-kit` 交出已確認的 Concept Card 時，三個 Agent 必須共用
  `references/concept-card-generation.md` 的三道確認、DNA 合併方案、繁中白名單、無人物、已確認比例、單次正式生圖與實際像素驗收；
  不產生內容圖面示意，也不可把最終圖改成封面或長內容資訊圖。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_IMAGEGEN_CODEX_WORKFLOW_MD_502FEBA26E

# image-generator/references/series-consistency.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/series-consistency.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/series-consistency.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_SERIES_CONSISTENCY_MD_C854B67AE0'
# 系列圖：風格參考圖、尺寸與中途換引擎

一組要看起來是同一套的多張圖（圖像簡報每一頁、輪播、資訊圖的分區底圖），共用這份規則。
各技能只寫自己特有的部分，這裡是主版本。

## 1. 風格參考圖（黃金樣張）要真的送進引擎

先做一張代表頁當樣張，使用者或 Agent 驗收後，後面每一張都要把樣張「當成圖」送進生圖引擎，
不能只在 YAML 寫路徑、提示詞寫一句「照樣張風格」。每次生圖都是新的一次呼叫，引擎不會記得上一張。

提示詞裡寫清楚樣張只管風格，不管內容（英文提示詞效果較穩定）：

```text
<image1> is the approved style reference for this series. Match its palette, materials, lighting,
line quality and lettering feel. Do not copy its layout, objects or text.
```

| 路線 | 怎麼帶樣張 | 狀態 |
| :-- | :-- | :-- |
| Claude（沒有內建生圖工具） | `codex_image.py --ref <樣張>`，樣張放第一個 `--ref`，提示詞用 `<image1>` 指它 | 已實測可附參考圖（`SKILL.md`〈Codex 與 Gemini CLI 生圖〉的 2026-11-26 實測） |
| Codex 原生生圖 | 先用看圖工具開啟樣張，讓它進入同一段對話，再要求以它為風格參考生圖 | **未實測**：原生工具會不會真的拿它當參考圖。第一次用時先畫一頁比對；不行就問使用者，同意後改用 `codex_image.py --ref`（同一個 Codex 引擎與額度，只是改從 CLI 附圖） |
| AntiGravity 原生生圖 | 在生圖請求裡附上樣張檔並說明它是風格參考 | **未實測**：原生工具能不能附圖。第一次用時先畫一頁比對；不行就問使用者，同意後改用 `codex_image.py --engines gemini --ref`（同一個 Gemini 模型，CLI 附圖已實測） |
| 本機 Qwen-Image（`media_kit.py image`） | **不能帶參考圖**，只能靠文字描述 | 換到這條時風格很可能漂移，問使用者時要先講 |

`media_kit.py edit`（本機改圖）雖然收得下圖，但它是改那張圖本身，拿樣張去「畫新頁」會沿用樣張的構圖，不當成參考圖路線用。

## 2. 尺寸

- 圖像簡報要剛好 16:9：Claude 路線用 `--shape landscape --size 1920x1080`。引擎原生的橫圖多半不是 16:9
  （Codex 常見 3:2），`--size` 會置中裁切再縮放，上下或左右會被切掉一些，重要內容要留在 YAML 的 safe area 內。
- 資訊圖底圖要和畫布同尺寸：`--size <畫布寬>x<畫布高>`，`--shape` 選最接近的方向。
- 原生工具不能指定像素時，存檔後量實際像素（`scripts/validate_image_aspect.py`），不符就重生，不拉伸。

## 3. 一組圖做到一半要換引擎

額度用完、登入失效或被擋時，照 `SKILL.md`〈Core Rule〉**每次換引擎都先問使用者**，不因為「這份簡報已經做一半」就自己換。問的時候一次講清楚：

- 哪幾張已完成、哪幾張還沒畫；
- 原因與恢復時間（`codex_image.py` 會印出來）；
- 要換到哪個引擎、提示詞與參考圖會送到哪裡；
- 風格風險：Gemini 仍可帶樣張；本機 Qwen 不能帶樣張，畫出來可能和前面不一致，而且**只能非商業使用**；
- 選項：等額度恢復、換引擎只補待補的張、換引擎並把已完成的也重畫（連樣張一起重做）以求一致。

使用者不同意換引擎時就停下，回報已完成與待補的張數與檔名，等使用者決定；不自己換、不交半套冒充完成。
使用者可以事先同意「這一份」整套無人值守做完時才可以照預先同意的順序換，同意只涵蓋那一份。

## 4. 授權與紀錄

- 收費課程的教材、講義、簡報，以及任何營利用途，**不用本機 Qwen 的圖**（Qwen RESEARCH LICENSE，只能非商業使用）。
- 每一張都照 `references/ai-image-record.md` 寫紀錄；交付前跑 `ai_image_record.py check`，收費課程加 `--commercial`。
- 交付回報寫出各引擎各幾張，以及中途有沒有換過引擎、從第幾張開始換。

## 驗收

- 第 2 張起的每一張，紀錄的 `references` 都有樣張（原生路線補寫紀錄時用 `--ref` 記下樣張）。
- 換過引擎的話，回報裡有使用者同意的那一次問答與換的位置。
- 總覽圖看過一遍，風格明顯不一致的張只重生那幾張。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_SERIES_CONSISTENCY_MD_C854B67AE0

# image-generator/references/visual-prompt-kit-preview-generation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/references/visual-prompt-kit-preview-generation.md")"
cat > "{{SYNC_ROOT}}/skills/image-generator/references/visual-prompt-kit-preview-generation.md" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_VISUAL_PROMPT_KIT_PREVIEW_GENERATION_MD_23FB568095'
# Visual Prompt Kit 圖面示意交接規格

適用於 Cover、Carousel、Info Carousel、Landing Page 圖卡與 9:16 高密度知識圖卡。Concept Card 不使用本內容
示意流程；它採 DNA 優先、方案與最終 Prompt 確認後單次正式生圖，另依 `concept-card-generation.md` 執行。
圖面示意是正式生圖前的可見校準樣本，不是正式成品，也不能寫入正式 `assets/images/` 或 Archive。

## 可接受的交接

上游必須交出：

- 已確認的內容／語意範圍、具體視覺錨點、比例與圖中文字白名單；
- 完整 Preview Prompt；
- 暫定 Visual DNA 或 C 路徑的候選 DNA；
- 圖面示意的輸出路徑：

  ```text
  100_Todo/drafts/visual-prompt-kit/YYYY-MM-DD-{topic-slug}/assets/style-samples/
  ```

- 路徑 1、2 或參考圖：1 張示意；路徑 3：3 張同一內容錨點的差異化示意。

若是 Style Library，先執行 `validate_visual_dna.py`。未通過時不得生成。

## 生成邊界

- 三個路徑中的 Preview Prompt 均使用最終比例，且所有圖中文字只能使用上游白名單。
- 路徑 3 的三張不可以改變內容、視覺隱喻、比例、人物策略或文字；只比較色彩、光感、媒材、字體感與構圖語彙。
- 回傳每張示意的實際檔案路徑與像素尺寸，並檢查比例、文字白名單、具體視覺錨點與 DNA 是否相符。
- 不以「preview」「sample」等字樣寫入圖面，也不得標示為正式成品。
- 使用者未確認圖面示意前，禁止產出其他正式圖或全套成品。

## 完成後清理

正式圖通過驗收後，預設移除該任務的 drafts 圖面示意；使用者明確要求保留時才留存。正式圖必須以
最終確認的 Prompt 重新生成，示意不可自動轉為正式圖。
AGENT_LAZYPACK_IMAGE_GENERATOR_REFERENCES_VISUAL_PROMPT_KIT_PREVIEW_GENERATION_MD_23FB568095

# image-generator/scripts/ai_image_record.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/ai_image_record.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/ai_image_record.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_AI_IMAGE_RECORD_PY_02BF7811C5'
#!/usr/bin/env python3
"""Write or check the record kept next to every AI-generated image (engine, prompt, references).

The format is defined in references/ai-image-record.md. Each image <name>.<ext> gets a sidecar
<name>.<ext>.ai.json; the sha256 inside ties the record to those exact bytes, so a regenerated image
with a stale record fails the check.

  write  python3 ai_image_record.py write --image page_01.png --engine codex-native --prompt-file p.txt
                                         [--ref style.png] [--route "..."] [--note "..."]
  check  python3 ai_image_record.py check slides/images [other.png ...] [--commercial]

`check` scans folders non-recursively (png, jpg, jpeg, webp) and exits 1 when any image has no
valid record. `--commercial` (paid courses or any money-making use) also fails images from engines
whose licence is non-commercial or unknown, and every engine=other image (its licence is only typed in). Standard library only (Python 3.9+).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from datetime import datetime
from pathlib import Path

SCHEMA = "ai-image-record-v1"
SUFFIX = ".ai.json"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}

# engine -> (where the prompt and references were sent, licence class)
# Licence classes: provider-terms = follow that provider's own terms; non-commercial = research licence,
# no paid or money-making use (Qwen-Image, see image-generator SKILL.md); unknown = must be confirmed first.
ENGINES = {
    "codex-native": ("openai", "provider-terms"),
    "codex-cli": ("openai", "provider-terms"),
    "gemini-cli": ("google", "provider-terms"),
    "antigravity-native": ("google", "provider-terms"),
    "muse-image-gen": ("meta", "provider-terms"),
    "qwen-image": ("none", "non-commercial"),
    "qwen-image-edit": ("none", "non-commercial"),
    "other": ("unknown", "unknown"),
}
LICENCES = {"provider-terms", "non-commercial", "unknown"}


def image_size(path: Path) -> tuple[str, int, int]:
    """(format, width, height) read from the file header; raises ValueError when it is not a PNG, JPEG or WebP
    (a truncated header too, so callers only need to catch OSError and ValueError)."""
    try:
        return _image_size(path)
    except struct.error as error:
        raise ValueError(f"圖檔標頭不完整（檔案可能被截斷）：{error}") from error


def _image_size(path: Path) -> tuple[str, int, int]:
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n") and head[12:16] == b"IHDR":
            width, height = struct.unpack(">II", head[16:24])
            return "png", width, height
        if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
            chunk = head[12:16]
            if chunk == b"VP8X":
                width = 1 + int.from_bytes(head[24:27], "little")
                height = 1 + int.from_bytes(head[27:30], "little")
                return "webp", width, height
            fh.seek(0)
            data = fh.read(64)
            if chunk == b"VP8 ":
                width, height = struct.unpack("<HH", data[26:30])
                return "webp", width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L":
                bits = int.from_bytes(data[21:25], "little")
                return "webp", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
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
                    return "jpeg", width, height
                fh.seek(length - 2, 1)
            raise ValueError("JPEG 找不到尺寸區段")
    raise ValueError("不是 PNG、JPEG 或 WebP 圖檔")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def record_path(image: Path) -> Path:
    return image.with_name(image.name + SUFFIX)


def _ref_entry(ref: Path, image: Path) -> dict:
    ref = ref.resolve()
    try:
        name = str(ref.relative_to(image.resolve().parent))
    except ValueError:
        name = ref.name
    return {"file": name, "sha256": sha256(ref)}


def write_record(image: Path, *, engine: str, prompt: str, refs: list[Path] | None = None, route: str = "",
                 options: dict | None = None, note: str = "", licence: str | None = None) -> Path:
    """Write <image>.ai.json for the image as it is now; returns the record path."""
    image = Path(image)
    if engine not in ENGINES:
        raise ValueError(f"engine 只能是 {', '.join(ENGINES)}")
    if not prompt or not prompt.strip():
        raise ValueError("prompt 不能是空的：要記下實際送出的提示詞")
    uploaded, default_licence = ENGINES[engine]
    if licence and engine != "other":
        raise ValueError("--license 只用在 engine=other；其他引擎的授權類別固定")
    if engine == "other" and not note.strip():
        raise ValueError("engine=other 要用 --note 寫明是哪個工具或模型")
    licence = licence or default_licence
    if licence not in LICENCES:
        raise ValueError(f"license 只能是 {', '.join(sorted(LICENCES))}")
    fmt, width, height = image_size(image)
    record = {
        "schema": SCHEMA,
        "image": image.name,
        "sha256": sha256(image),
        "format": fmt,
        "width": width,
        "height": height,
        "engine": engine,
        "uploaded_to": uploaded,
        "license": licence,
        "route": route,
        "prompt": prompt.strip(),
        "references": [_ref_entry(Path(r), image) for r in (refs or [])],
        "options": options or {},
        "note": note,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    path = record_path(image)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def check_image(image: Path, commercial: bool = False) -> tuple[bool, str, dict | None]:
    """(ok, message, record) for one image."""
    path = record_path(image)
    if not path.is_file():
        return False, f"沒有紀錄檔 {path.name}", None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return False, f"紀錄檔讀不了：{error}", None
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        return False, f"紀錄檔不是 {SCHEMA}", None
    if record.get("image") != image.name:
        return False, f"紀錄寫的是 {record.get('image')}，不是這張", record
    if record.get("sha256") != sha256(image):
        return False, "圖檔和紀錄對不上（重生或改過圖後沒重寫紀錄）", record
    engine = record.get("engine")
    if not isinstance(engine, str) or engine not in ENGINES:
        return False, f"engine={engine} 不在清單內", record
    if not str(record.get("prompt", "")).strip():
        return False, "沒有記下提示詞", record
    licence = record.get("license")
    if not isinstance(licence, str) or licence not in LICENCES:
        return False, f"license={licence} 不在清單內", record
    # The licence and upload target of a known engine are fixed; a hand-edited record must not turn a
    # non-commercial engine into a commercial one (that would slip past --commercial).
    uploaded, default_licence = ENGINES[engine]
    if engine != "other":
        if licence != default_licence:
            return False, f"engine={engine} 的 license 固定是 {default_licence}，紀錄卻寫 {licence}", record
        if record.get("uploaded_to") != uploaded:
            return False, f"engine={engine} 的 uploaded_to 固定是 {uploaded}，紀錄卻寫 {record.get('uploaded_to')}", record
    elif not str(record.get("note", "")).strip():
        return False, "engine=other 沒有用 note 寫明是哪個工具或模型", record
    if commercial and engine == "other":
        # The licence of an "other" engine is only what someone typed; a paid product needs a person to
        # confirm that tool's terms and handle the image outside this check.
        return False, "engine=other 的授權只是手填的，收費課程或營利用途一律擋下；先人工確認該工具條款再另行處理", record
    if commercial and licence != "provider-terms":
        why = "只能非商業使用" if licence == "non-commercial" else "授權未確認"
        return False, f"engine={engine} {why}，收費課程或營利用途不能用這張", record
    return True, f"engine={engine} license={licence}", record


def collect(targets: list[Path]) -> list[Path]:
    images: list[Path] = []
    for target in targets:
        if target.is_dir():
            images += sorted(p for p in target.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
        elif target.is_file():
            images.append(target)
        else:
            raise FileNotFoundError(str(target))
    return images


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    w = sub.add_parser("write", help="寫入（或重寫）一張圖的紀錄")
    w.add_argument("--image", type=Path, required=True)
    w.add_argument("--engine", required=True, choices=list(ENGINES))
    group = w.add_mutually_exclusive_group(required=True)
    group.add_argument("--prompt", help="實際送出的提示詞")
    group.add_argument("--prompt-file", type=Path, help="存著實際提示詞的 UTF-8 文字檔")
    w.add_argument("--ref", type=Path, action="append", default=[], help="參考圖（可重複，照順序）")
    w.add_argument("--route", default="", help="怎麼生的，例如 native image tool、media_kit.py image")
    w.add_argument("--note", default="", help="補充；engine=other 時必填")
    w.add_argument("--license", dest="licence", choices=sorted(LICENCES), help="只用在 engine=other")
    c = sub.add_parser("check", help="檢查圖都有對得上的紀錄")
    c.add_argument("targets", nargs="+", type=Path, help="圖檔或資料夾（資料夾只看第一層）")
    c.add_argument("--commercial", action="store_true", help="收費課程或營利用途：擋下不能商用或授權未知的圖")
    a = ap.parse_args(argv)

    if a.command == "write":
        try:
            prompt = a.prompt if a.prompt is not None else a.prompt_file.read_text(encoding="utf-8")
            missing = [str(r) for r in a.ref if not r.is_file()]
            if missing:
                raise ValueError("找不到參考圖：" + "、".join(missing))
            replaced = record_path(a.image).exists()
            path = write_record(a.image, engine=a.engine, prompt=prompt, refs=a.ref, route=a.route,
                                note=a.note, licence=a.licence)
        except (OSError, ValueError) as error:
            print(f"FAIL：{error}")
            return 1
        print(f"RECORD {'replaced' if replaced else 'written'} path={path}")
        return 0

    try:
        images = collect(a.targets)
    except FileNotFoundError as error:
        print(f"FAIL：找不到 {error}")
        return 1
    if not images:
        print("FAIL：沒有找到任何圖檔")
        return 1
    failed = 0
    engines: dict[str, int] = {}
    for image in images:
        ok, message, record = check_image(image, a.commercial)
        print(f"{'OK  ' if ok else 'FAIL'} {image.name}：{message}")
        if ok and record:
            engines[record["engine"]] = engines.get(record["engine"], 0) + 1
        failed += not ok
    summary = "、".join(f"{k} {v} 張" for k, v in sorted(engines.items())) or "無"
    print(f"{'PASS' if not failed else 'FAIL'}：{len(images)} 張，紀錄有效 {len(images) - failed} 張（{summary}）")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_AI_IMAGE_RECORD_PY_02BF7811C5

# image-generator/scripts/codex_image.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_CODEX_IMAGE_PY_1825934439'
#!/usr/bin/env python3
"""Draw one image through another agent's built-in image tool: Codex CLI first, Gemini second.

For an agent without a native image tool (for example Claude). The route is Codex first, Gemini second, and local
Qwen (media-asset-kit) last (decided 2026-11-26), but moving down the route needs the user's say (decided 2026-11-27):
--engines lists only the engines the user has agreed to, in that order, and defaults to codex alone. When they all
fail, the script prints why and an `ASK` line naming the next engine and exits 3; the agent asks the user (wait for
the quota, or allow the next engine) and runs it again. It never moves on by itself.
  codex   `codex exec` runs Codex's own imagegen skill (built-in image_gen) on the user's ChatGPT plan
  gemini  `agy -p` runs AntiGravity's built-in Gemini image model on the user's AntiGravity plan; it runs
          headless in --sandbox with --dangerously-skip-permissions inside a fresh scratch folder
Neither needs an API key or an API script. The prompt and every reference image are uploaded to OpenAI
(codex) or Google (gemini): only attach images the user may upload.
Codex is asked only to draw; the script takes the image from that run's own session folder
($CODEX_HOME/generated_images/<session id>/, the id is in the log header). Asking Codex to save the file itself made it
search other sessions' folders for the newest image: it could take minutes and, with parallel runs, return another
run's image (both seen 2026-11-30). An image.png in the work folder is still used when that folder has none.

  python3 codex_image.py --prompt "..." --out cover.png [--ref a.png --ref b.png] [--shape landscape]
                         [--size 1344x768] [--engines codex[,gemini]] [--record] [--no-overwrite]
                         [--approval concept-card:briefs/concept-card-approval-log.md]

--shape asks for square / landscape (16:9) / portrait (9:16); engines often return another aspect (a landscape
Codex image is usually 3:2), so without --size the script warns when the result is far from the shape. --size
centre-crops to that aspect and scales to exactly that many pixels with ffmpeg. The engine's file only counts when
it is a readable PNG, JPEG or WebP; when its format differs from the --out suffix it is converted with ffmpeg.
--record also writes <out>.ai.json (engine, prompt, references; format in references/ai-image-record.md).
--no-overwrite stops instead of replacing an existing --out.
--approval <type>:<approval log> is for the final image of a visual-prompt-kit placement that needs the user's
approvals first (types in APPROVAL_VALIDATORS). Before any engine, the script runs in this process that
placement's approval validator from the sibling visual-prompt-kit skill, with --during-generation (正式生圖 may be
not-started or in-progress, never done), plus the other pre-generation checks in TYPE_INPUTS: validate_visual_dna.py
on <task>/visual-dna.yaml for every type (--style-library adds --library), the Concept Card proposals, the
high-density card plan, the infographic spec. <task> is the folder above briefs/; --approval-input KEY=PATH points
at a file kept elsewhere. A missing input or anything short of PASS exits 4 and no engine runs. Ordinary images and
the preview images (圖面示意) leave it out. Prints `RESULT ok=yes engine=<engine> path=<out>`;
otherwise each engine's reason and log path, then `ASK …` with exit code 3 (after gemini the question is about
local Qwen, which this script does not run). Exit 2 is a bad argument, exit 4 a failed --approval gate. Standard library only (Python 3.9+);
--size and format conversion also need ffmpeg.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import inspect
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_image_record import image_size, write_record  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ENGINES = ("codex", "gemini")
ROUTE = ("codex", "gemini", "qwen")   # qwen is media-asset-kit's local image route, not run from here
ASK = 3                               # exit code: the user has to choose before another engine is used
BLOCKED = 4                           # exit code: the --approval gate did not PASS, no engine was run

# placement -> visual-prompt-kit approval validator; only these final images need --approval
APPROVAL_VALIDATORS = {
    "concept-card": "validate_concept_card_approvals.py",
    "landing-page": "validate_landing_page_approvals.py",
    "high-density-knowledge-card": "validate_high_density_knowledge_card_approvals.py",
    "infographic": "validate_infographic_approvals.py",
    "cover": "validate_cover_approvals.py",
    "carousel": "validate_carousel_approvals.py",
}
# The other checks visual-prompt-kit and this skill require before a final image, per input:
# key -> (default path inside the task folder, where the validator lives, validator script)
APPROVAL_INPUTS = {
    "visual-dna": ("visual-dna.yaml", "vpk", "validate_visual_dna.py"),
    "proposals": ("briefs/concept-card-proposals.md", "vpk", "validate_concept_card_proposals.py"),
    "plan": ("briefs/knowledge-card-content.md", "local", "validate_high_density_knowledge_card_plan.py"),
    "spec": ("infographic.yaml", "vpk", "validate_infographic.py"),
}
TYPE_INPUTS = {   # every placement locks one visual-dna.yaml before its final images (visual-prompt-kit rule)
    "concept-card": ("visual-dna", "proposals"),
    "landing-page": ("visual-dna",),
    "high-density-knowledge-card": ("visual-dna", "plan"),
    "infographic": ("visual-dna", "spec"),
    "cover": ("visual-dna",),
    "carousel": ("visual-dna",),
}
VALIDATOR_DIR = Path(__file__).resolve().parents[2] / "visual-prompt-kit" / "scripts"
LOCAL_DIR = Path(__file__).resolve().parent


def parse_approval(spec: str) -> tuple[str, Path] | None:
    """'<type>:<log>' split at the first colon (a Windows path keeps its drive colon); None when malformed."""
    kind, sep, log = spec.partition(":")
    kind, log = kind.strip(), log.strip()
    if not sep or kind not in APPROVAL_VALIDATORS or not log:
        return None
    return kind, Path(log).expanduser()


def task_folder(log: Path) -> Path:
    """The visual-prompt-kit task folder: approval logs live in <task>/briefs/, visual-dna.yaml in <task>/."""
    log = log.resolve()
    return log.parent.parent if log.parent.name == "briefs" else log.parent


def run_validator(script: Path, args: list[str]) -> bool:
    """Run one validator's main() in this process; True only when it returns or exits with the int 0.

    Fails closed: a missing script, a failed import (for example no PyYAML), an argparse exit, a non-int result
    (None, False) or any exception all count as not passed. The validator's folder is put first on sys.path while
    it runs, so it can import its sibling modules; sys.path is restored afterwards and those modules are dropped from sys.modules afterwards, so a
    same-named module from another skill's folder never answers for them."""
    if not script.is_file():
        print(f"STOP：找不到驗證器 {script}。")
        return False
    folder = str(script.parent.resolve())
    saved_argv, saved_path, saved_modules = sys.argv[:], sys.path[:], set(sys.modules)
    sys.path.insert(0, folder)
    try:
        sys.argv = [str(script), *args]   # validators whose main() takes no argv read sys.argv
        spec = importlib.util.spec_from_file_location(f"gate_{script.stem}", script)
        module = importlib.util.module_from_spec(spec)
        with contextlib.redirect_stderr(sys.stdout):   # argparse errors land next to the STOP line
            spec.loader.exec_module(module)
            code = module.main(args) if inspect.signature(module.main).parameters else module.main()
    except SystemExit as error:
        code = error.code
    except ModuleNotFoundError as error:
        print(f"STOP：{script.name} 需要 {error.name}；改用 python-tools-python 執行 codex_image.py。")
        return False
    except Exception as error:   # a broken validator must not open the gate
        print(f"STOP：{script.name} 執行失敗（{type(error).__name__}: {error}）。")
        return False
    finally:
        sys.argv = saved_argv
        sys.path[:] = saved_path   # also drops any sys.path.insert the validator made itself
        for name in set(sys.modules) - saved_modules:
            origin = getattr(sys.modules.get(name), "__file__", None) or ""
            if origin and str(Path(origin).resolve().parent) == folder:
                del sys.modules[name]
    return type(code) is int and code == 0   # False, None or a string never opens the gate


def approval_gate(kind: str, log: Path, inputs: dict[str, Path] | None = None, library: Path | None = None) -> bool:
    """Every check the placement needs before its final image; True only when all of them PASS.

    The approval validator runs with --during-generation; the other inputs default to fixed names in the task
    folder (APPROVAL_INPUTS) and a missing one blocks. All checks run so the user sees every problem at once."""
    folders = {"vpk": VALIDATOR_DIR, "local": LOCAL_DIR}
    ok = run_validator(VALIDATOR_DIR / APPROVAL_VALIDATORS[kind], [str(log), "--during-generation"])
    task = task_folder(log)
    for key in TYPE_INPUTS[kind]:
        default, where, script = APPROVAL_INPUTS[key]
        path = (inputs or {}).get(key) or task / default
        if not path.is_file():
            print(f"STOP：{kind} 的正式生圖要有 {key}（{path}）；檔案放在別處時加 --approval-input {key}=<路徑>。")
            ok = False
            continue
        args = [str(path)]
        if key == "visual-dna":
            if kind == "concept-card":
                args += ["--placement", "concept-card"]
            if library:
                args += ["--library", str(library)]
        ok = run_validator(folders[where] / script, args) and ok
    if not ok:
        print(f"STOP：{kind} 的生圖前驗證沒有全部 PASS（{log}），沒有呼叫任何引擎；回到 visual-prompt-kit 補完再重跑。")
    return ok


def ask_line(tried: list[str]) -> str | None:
    """The question for the user when every allowed engine failed, or None at the end of the route."""
    last = max(ROUTE.index(e) for e in tried if e in ROUTE)
    if last + 1 >= len(ROUTE):
        return None
    nxt = ROUTE[last + 1]   # the next step down the route after the furthest engine already tried
    how = (f"同意後加 --engines {','.join(tried + ['gemini'])} 重跑（提示詞與參考圖會送到 Google）" if nxt == "gemini" else
           "同意後改用 media-asset-kit 的本機生圖（Qwen，只能在 Apple Silicon Mac，不能商用）")
    return (f"ASK：{'、'.join(tried)} 沒畫出來。換到 {nxt} 之前要先問使用者：等額度恢復再重跑，或{how}。"
            "被安全機制擋下時，先改寫畫面再試。")
SHAPES = {"square": "Square image.", "landscape": "Wide landscape image (16:9).", "portrait": "Tall portrait image (9:16)."}
SHAPE_RATIOS = {"square": 1.0, "landscape": 16 / 9, "portrait": 9 / 16}
SHAPE_TOLERANCE = 0.03   # relative; Codex's usual 1536x1024 is about 16% off 16:9 and gets the warning
RECORD_ENGINES = {"codex": "codex-cli", "gemini": "gemini-cli"}


def task_text(engine: str, prompt: str, shape: str, refs: list[str]) -> str:
    tool = ("your imagegen skill (built-in image_gen tool, NOT a CLI or API fallback)" if engine == "codex"
            else "your built-in image generation tool (Gemini image model), not a script or API call")
    if not refs:
        note = ""
    elif engine == "codex":
        note = ("The attached images are references, in order: "
                + ", ".join(f"image{i}" for i in range(1, len(refs) + 1))
                + ". In the prompt, <imageN> or Image N means the N-th attached image.\n\n")
    else:
        note = ("The reference images are these files in the current working directory, in order: "
                + ", ".join(f"image{i} = {name}" for i, name in enumerate(refs, 1))
                + ". In the prompt, <imageN> or Image N means that file.\n\n")
    if engine == "codex":
        # The script takes the image from this session's own folder (codex_session_image). Asking Codex to save it
        # made it search every session's folder for the newest file: minutes lost, and sometimes another run's image.
        finish = ("Generate exactly one image with one call, then stop. Do not save, copy, move, convert or search "
                  "for any file, and do not run shell commands: the image is collected automatically from this session.")
        tail = ""
    else:
        finish = ("Generate exactly one image with one call, then save the final PNG in the current working "
                  "directory as image.png. Do not edit or create any other file.")
        tail = "\n\nFinally print the saved file path."
    return f"Use {tool}. {finish}\n\n{SHAPES[shape]}\n\n{note}Prompt:\n{prompt}{tail}"


def run_engine(engine: str, prompt: str, shape: str, refs: list[Path], work: Path, effort: str,
               model: str = "") -> Path | None:
    """Run one engine in its own scratch folder; returns the PNG or None (the log stays in the folder)."""
    log = work / f"{engine}.log"
    if engine == "codex":
        exe = shutil.which("codex")   # codex.cmd on Windows
        if not exe:
            log.write_text("codex CLI not found", encoding="utf-8")
            return None
        cmd = [exe, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-c", f"model_reasoning_effort={effort}"]
        if model:
            cmd += ["-m", model]
        for r in refs:
            cmd += ["-i", str(r.resolve())]
        task = task_text(engine, prompt, shape, [r.name for r in refs])
        run = dict(args=cmd + ["-"], input=task.encode("utf-8"))   # stdin: codex.cmd mangles long arguments
    else:
        exe = shutil.which("agy")
        if not exe:
            log.write_text("agy (AntiGravity CLI) not found", encoding="utf-8")
            return None
        names = []
        for i, r in enumerate(refs, 1):   # agy reads references from its working folder
            name = f"ref{i}{r.suffix.lower()}"
            shutil.copyfile(r, work / name)
            names.append(name)
        task = task_text(engine, prompt, shape, names)
        run = dict(args=[exe, "--sandbox", "--dangerously-skip-permissions", "--print-timeout", "600s", "-p", task],
                   stdin=subprocess.DEVNULL)
    with open(log, "w", encoding="utf-8") as fh:
        try:
            subprocess.run(cwd=work, stdout=fh, stderr=subprocess.STDOUT, timeout=900, **run)
        except subprocess.TimeoutExpired:
            fh.write("\n[timeout]")
    if engine == "codex":
        own = codex_session_image(log)
        if own is not None:
            return own
    out = work / "image.png"
    return out if out.exists() and out.stat().st_size > 0 else None


def codex_session_image(log: Path) -> Path | None:
    """The newest image Codex saved in this run's own session folder; None when the log or the folder has none.

    Codex keeps each session's images in $CODEX_HOME/generated_images/<session id>/ and prints the id in the log
    header. The agent's own copy (image.png) is not trusted: when several runs finish within seconds of each other it
    may copy another session's newer image (2026-11-30, a mother's portrait came back as her daughter's)."""
    try:
        found = re.search(r"^session id:\s*([0-9a-fA-F-]{36})\s*$", log.read_text(encoding="utf-8", errors="replace"),
                          re.M)
    except OSError:
        return None
    if not found:
        return None
    folder = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser() / "generated_images" / found.group(1)
    images = [p for p in folder.glob("*") if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
    images = [p for p in images if p.stat().st_size > 0]
    return max(images, key=lambda p: p.stat().st_mtime) if images else None


def readable_image(path: Path | None) -> tuple[int, int] | None:
    """(width, height) when the file really is a PNG, JPEG or WebP; None otherwise (for example a text file)."""
    if path is None:
        return None
    try:
        _, width, height = image_size(path)
    except (OSError, ValueError):
        return None
    return (width, height) if width > 0 and height > 0 else None


def fit(raw: Path, dst: Path, w: int, h: int) -> bool:
    """Centre-crop raw to w:h and scale it to exactly w x h; False (never a traceback) when that fails."""
    size = readable_image(raw)
    if not size:
        return False
    sw, sh = size
    if sw / sh > w / h:
        cw, ch = round(sh * w / h), sh
    else:
        cw, ch = sw, round(sw * h / w)
    try:
        done = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf",
                               f"crop={cw}:{ch}:{(sw - cw) // 2}:{(sh - ch) // 2},scale={w}:{h}:flags=lanczos",
                               "-frames:v", "1", str(dst)])
    except OSError:
        return False
    return done.returncode == 0 and readable_image(dst) == (w, h)


SUFFIX_FORMATS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}


def place(raw: Path, dst: Path) -> bool:
    """Copy raw to dst; when the bytes are another format than dst's suffix (an engine may save a JPEG as
    image.png), convert with ffmpeg so out.png really is a PNG. False when that cannot be done."""
    try:
        fmt = image_size(raw)[0]
    except (OSError, ValueError):
        return False
    want = SUFFIX_FORMATS.get(dst.suffix.lower())
    if want is None or want == fmt:
        shutil.copyfile(raw, dst)
        return True
    try:
        done = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-frames:v", "1", str(dst)])
    except OSError:
        print(f"WARN：引擎存的是 {fmt}，要轉成 {dst.suffix} 需要 ffmpeg。")
        return False
    try:
        ok = done.returncode == 0 and image_size(dst)[0] == want
    except (OSError, ValueError):
        ok = False
    if ok:
        print(f"NOTE：引擎存的是 {fmt}，已轉成 {want} 存到 {dst.name}。")
    return ok


def shape_warning(size: tuple[int, int], shape: str) -> str | None:
    """A warning when the image is far from the requested shape (no --size given)."""
    width, height = size
    want = SHAPE_RATIOS[shape]
    off = abs(width / height - want) / want
    if off <= SHAPE_TOLERANCE:
        return None
    return (f"WARN：實際是 {width}x{height}，和 --shape {shape} 的比例差 {off:.0%}；"
            "需要剛好的比例時加 --size 寬x高 重跑，或交給後續流程裁切（裁切會切掉邊緣）。")


def why(log: Path, prompt: str) -> str:
    """Name the real reason from the engine's log, so a slow local fallback does not look like a hang.

    The prompt is echoed in the log, so it is removed first: words in it must not read as an error."""
    try:
        text = log.read_text(encoding="utf-8", errors="replace").replace(prompt, "")[-20000:]
    except OSError:
        return "沒有留下 log"
    if text.strip().endswith("not found") and len(text) < 200:
        return "這台沒有裝這個 CLI"
    if re.search(r"usage limit", text, re.I):   # Codex: "You've hit your usage limit ... try again at 10:28 PM."
        m = re.search(r"try again at ([^.\n]+)", text, re.I)
        return "額度用完" + (f"，{m.group(1).strip()} 後恢復" if m else "")
    if re.search(r"RESOURCE_EXHAUSTED|QUOTA_EXHAUSTED|429 Too Many|reset after \d", text):
        # Gemini 429; the agent words it differently each time: an ISO time "2026-11-27T15:44:25Z" when it
        # gives one, else the API's "reset after 3h2m52s", else any "1h27m41s"-style duration in its summary
        iso = re.search(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)Z", text)
        dur = re.search(r"reset after (\d+h\d+m\d+s|\d+m\d+s|\d+h|\d+m|\d+s)", text) or \
            re.search(r"(\d+h\d+m\d+s|\d+m\d+s)", text)
        when = ""
        if iso:
            import calendar
            when = time.strftime("%H:%M", time.localtime(calendar.timegm(time.strptime(iso.group(1), "%Y-%m-%dT%H:%M:%S"))))
        elif dur:
            secs = sum(int(n) * {"h": 3600, "m": 60, "s": 1}[u] for n, u in re.findall(r"(\d+)([hms])", dur.group(1)))
            when = time.strftime("%H:%M", time.localtime(log.stat().st_mtime + secs))
        return "額度用完" + (f"，{when} 後恢復" if when else "")
    if re.search(r"invalidated oauth token|token_revoked|refresh token was|Not logged in|log in again", text, re.I):
        return "登入失效，要重新登入（Codex 在終端機跑 codex login；AntiGravity 開 App 登入）"
    if text.rstrip().endswith("[timeout]"):
        return "15 分鐘內沒畫完"
    if re.search(r"^session id:", text, re.M):   # a Codex CLI log header line; that session's folder holds the image
        return ("Codex 有執行，但這次 session 的資料夾裡沒有圖：可能被安全機制擋下或沒畫成功，"
                "也可能 Codex 改了存圖位置（查 $CODEX_HOME/generated_images/<session id>/），細節看 log")
    return "沒裝、沒登入、額度用完或被安全機制擋下，細節看 log"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", required=True, help="prompt text, or a path to a UTF-8 text file")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ref", type=Path, action="append", default=[], help="reference image (repeat; order matters)")
    ap.add_argument("--shape", choices=list(SHAPES), default="landscape")
    ap.add_argument("--size", help="exact output size WxH, e.g. 1344x768 (centre crop + scale)")
    ap.add_argument("--engines", default="codex",
                    help="engines the user agreed to, in order (codex, gemini); the next one needs the user's say")
    ap.add_argument("--effort", default="medium", help="Codex reasoning effort")
    ap.add_argument("--model", default="",
                    help="Codex model for this call (e.g. gpt-6.2-astra); omit to use the Codex config default. "
                         "Only when the user asks for a specific model.")
    ap.add_argument("--record", action="store_true",
                    help="also write <out>.ai.json with the engine, prompt and references (references/ai-image-record.md)")
    ap.add_argument("--no-overwrite", action="store_true",
                    help="stop (exit 2) instead of replacing an existing --out file; use a versioned name to redo")
    ap.add_argument("--approval-input", action="append", default=[], metavar="KEY=PATH",
                    help="with --approval: a check input outside its default place in the task folder "
                         f"(keys: {', '.join(APPROVAL_INPUTS)})")
    ap.add_argument("--style-library", type=Path,
                    help="with --approval: the Style Library styles.yaml (needed when visual-dna.yaml has style.source=library)")
    ap.add_argument("--approval", metavar="TYPE:LOG",
                    help="final image of a placement that needs approvals: run its visual-prompt-kit validator first "
                         f"and stop (exit 4) unless PASS; TYPE is one of {', '.join(APPROVAL_VALIDATORS)}")
    a = ap.parse_args(argv)
    p = Path(a.prompt).expanduser()
    try:   # a long prompt is not a path: the OS refuses names over 255 bytes ("File name too long")
        is_file = len(a.prompt) < 1024 and p.is_file()
    except OSError:
        is_file = False
    prompt = p.read_text(encoding="utf-8").strip() if is_file else a.prompt
    engines = [e.strip() for e in a.engines.split(",") if e.strip()]
    bad = [e for e in engines if e not in ENGINES]
    if not engines or bad:
        print(f"STOP：--engines 只能是 {', '.join(ENGINES)}（逗號分隔）。")
        return 2
    missing = [str(r) for r in a.ref if not r.is_file()]
    if missing:
        print("STOP：找不到參考圖：" + "、".join(missing))
        return 2
    size = None
    if a.size:
        try:
            size = tuple(int(x) for x in a.size.lower().split("x"))
            assert len(size) == 2 and min(size) > 0
        except Exception:
            print("STOP：--size 要寫成 寬x高，例如 1344x768。")
            return 2
        if not shutil.which("ffmpeg"):
            print("STOP：--size 需要 ffmpeg。")
            return 2
    out = a.out.expanduser().resolve()
    if a.no_overwrite and out.exists():
        print(f"STOP：{out.name} 已存在，--no-overwrite 不覆寫；重生請用版本化檔名（例如加 _v2）。")
        return 2
    approval = None
    if a.approval is not None:
        approval = parse_approval(a.approval)
        if approval is None:
            print(f"STOP：--approval 要寫成 類型:核准紀錄檔，類型只能是 {', '.join(APPROVAL_VALIDATORS)}。")
            return 2
        inputs = {}
        for item in a.approval_input:
            key, sep, value = item.partition("=")
            if not sep or key.strip() not in TYPE_INPUTS[approval[0]] or not value.strip():
                print(f"STOP：--approval-input 要寫成 鍵=路徑；{approval[0]} 可用的鍵：{', '.join(TYPE_INPUTS[approval[0]])}。")
                return 2
            inputs[key.strip()] = Path(value.strip()).expanduser()
        library = a.style_library.expanduser() if a.style_library else None
        if not approval_gate(*approval, inputs=inputs, library=library):
            return BLOCKED
    elif a.approval_input or a.style_library:
        print("STOP：--approval-input 和 --style-library 只能搭配 --approval 使用。")
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    logs = []
    for engine in engines:
        work = Path(tempfile.mkdtemp(prefix=f"{engine}_image_"))
        raw = run_engine(engine, prompt, a.shape, a.ref, work, a.effort, a.model if engine == "codex" else "")
        got = readable_image(raw)
        ok = bool(got) and (fit(raw, out, *size) if size else place(raw, out))
        if ok:
            shutil.rmtree(work, ignore_errors=True)
            if not size:
                warning = shape_warning(got, a.shape)
                if warning:
                    print(warning)
            if a.record:
                try:
                    record = write_record(out, engine=RECORD_ENGINES[engine], prompt=prompt, refs=a.ref,
                                          route="image-generator/scripts/codex_image.py",
                                          options={"shape": a.shape, "size": a.size or "",
                                                   **({"model": a.model, "effort": a.effort}
                                                      if a.model and engine == "codex" else {}),
                                                   **({"approval": approval[0]} if approval else {})})
                    print(f"RECORD path={record}")
                except (OSError, ValueError) as error:
                    print(f"WARN：圖已存好，但紀錄沒寫成（{error}）；用 ai_image_record.py write 補寫。")
            print(f"RESULT ok=yes engine={engine} path={out}")
            return 0
        logs.append(work / f"{engine}.log")
        reason = why(logs[-1], prompt) if raw is None else (
            "存出來的不是可讀的圖檔" if not got else "裁切或縮放失敗（看 ffmpeg 訊息）")
        print(f"{engine}：沒有生出圖（{reason}），log：{logs[-1]}")
    question = ask_line(engines)
    if question:
        print(question)
        return ASK
    print("STOP：所有引擎都沒有生出圖。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_CODEX_IMAGE_PY_1825934439

# image-generator/scripts/validate_high_density_knowledge_card_plan.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_high_density_knowledge_card_plan.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_PLAN_PY_D146D4A14F'
#!/usr/bin/env python3
"""Validate that a full-article 9:16 knowledge-card plan has all coverage sections, filled in.

An unfilled copy of the template in references/high-density-knowledge-card.md must fail: `{…}`
placeholders, template sentences left as they are, and empty fields are rejected.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


REQUIRED_SECTIONS = (
    "## 文章內容覆蓋",
    "### 故事或問題情境",
    "### 心理機制或原因",
    "### 核心框架或判斷法",
    "### 行動方法",
    "### 結論或核心金句",
    "## 卡片文字（逐字）",
    "## 視覺裝飾與閱讀順序",
    "## 生成限制與驗收",
)

REQUIRED_TEXT_FIELDS = (
    "主標題：",
    "副標題：",
    "內文區塊：",
    "允許的外語點綴：",
)

COVERAGE_SECTIONS = REQUIRED_SECTIONS[1:6]
NOT_IN_SOURCE = "原文無此類"
PLACEHOLDER = re.compile(r"\{[^{}\n]*\}")
# Sentences that only exist in the template; finding one means that part was never filled in.
TEMPLATE_PHRASES = (
    "從原文保留的",
    "依五類覆蓋整理的所有正文",
    "若無則寫「無」",
    "由上到下的閱讀順序；每個插畫",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="驗證全文章最高密度 9:16 知識圖卡的內容覆蓋與逐字文本計畫。"
    )
    parser.add_argument("plan_file", type=Path, help="knowledge-card-content.md 計畫檔。")
    return parser.parse_args()


def section_body(content: str, heading: str) -> str:
    heading_level = len(heading.split(maxsplit=1)[0])
    lines = content.splitlines()
    for start_index, line in enumerate(lines):
        if line.strip() != heading:
            continue
        body: list[str] = []
        for candidate in lines[start_index + 1 :]:
            stripped = candidate.lstrip()
            if stripped.startswith("#"):
                candidate_level = len(stripped) - len(stripped.lstrip("#"))
                if candidate_level <= heading_level:
                    break
            body.append(candidate)
        return "\n".join(body).strip()
    return ""


def meaningful(text: str) -> str:
    """The text without list markers, whitespace and punctuation-only lines."""
    return re.sub(r"[\s\-–—*•・、，。：:；;（）()「」]+", "", text)


def field_value(card_text: str, field: str) -> str | None:
    """The value after `- 欄位：`, or the indented lines under it when the line itself is empty."""
    lines = card_text.splitlines()
    for index, line in enumerate(lines):
        stripped = line.strip().lstrip("-*•").strip()
        if not stripped.startswith(field):
            continue
        value = stripped[len(field):].strip()
        if value:
            return value
        nested = []
        for follow in lines[index + 1:]:
            if follow.strip() and not follow[:1].isspace():
                break
            nested.append(follow.strip())
        return "\n".join(nested).strip()
    return None


def check_plan(content: str) -> list[str]:
    errors: list[str] = []
    for heading in REQUIRED_SECTIONS:
        body = section_body(content, heading)
        if not body:
            errors.append(f"缺少或留白必要區塊：{heading}")

    placeholders = sorted(set(PLACEHOLDER.findall(content)))
    if placeholders:
        errors.append("還有沒填的範本佔位：" + "、".join(placeholders[:6]) + ("…" if len(placeholders) > 6 else ""))
    leftovers = [phrase for phrase in TEMPLATE_PHRASES if phrase in content]
    if leftovers:
        errors.append("還留著範本原句：" + "、".join(leftovers))

    for heading in COVERAGE_SECTIONS:
        body = section_body(content, heading)
        if body and NOT_IN_SOURCE not in body and len(meaningful(PLACEHOLDER.sub("", body))) < 4:
            errors.append(f"{heading} 要寫出原文的實際內容，或明寫「{NOT_IN_SOURCE}」")

    card_text = section_body(content, "## 卡片文字（逐字）")
    for field in REQUIRED_TEXT_FIELDS:
        value = field_value(card_text, field)
        if value is None:
            errors.append(f"`## 卡片文字（逐字）` 缺少欄位：{field}")
        elif not meaningful(PLACEHOLDER.sub("", value)):
            errors.append(f"`## 卡片文字（逐字）` 的 {field} 後面沒有實際文字")

    reading = section_body(content, "## 視覺裝飾與閱讀順序")
    if reading and len(meaningful(PLACEHOLDER.sub("", reading))) < 6:
        errors.append("`## 視覺裝飾與閱讀順序` 要寫出實際的閱讀順序與每個裝飾服務哪段文字")

    constraints = section_body(content, "## 生成限制與驗收")
    if "9:16" not in constraints:
        errors.append("`## 生成限制與驗收` 必須明示目標比例 `9:16`。")
    if "五類" not in constraints and "故事" not in constraints:
        errors.append("`## 生成限制與驗收` 必須包含文章內容覆蓋的驗收說明。")
    return errors


def main() -> int:
    args = parse_args()
    path = args.plan_file.resolve()
    if not path.is_file():
        print(f"知識圖卡計畫驗證失敗：找不到檔案：{path}")
        return 1

    errors = check_plan(path.read_text(encoding="utf-8"))
    if errors:
        print("知識圖卡計畫驗證失敗：")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS：全文章最高密度知識圖卡計畫具備五類內容覆蓋、逐字文本與 9:16 驗收條件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_HIGH_DENSITY_KNOWLEDGE_CARD_PLAN_PY_D146D4A14F

# image-generator/scripts/validate_image_aspect.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/scripts/validate_image_aspect.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365'
#!/usr/bin/env python3
"""Validate image dimensions (PNG, JPEG or WebP) against a requested aspect ratio."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai_image_record import image_size  # noqa: E402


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


def read_dimensions(path: Path) -> tuple[int, int]:
    """(width, height) from the file header; ValueError when it is not a readable PNG, JPEG or WebP."""
    _, width, height = image_size(path)
    if width <= 0 or height <= 0:
        raise ValueError("檔頭的尺寸是 0。")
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


def main(argv: list[str] | None = None) -> int:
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


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_IMAGE_GENERATOR_SCRIPTS_VALIDATE_IMAGE_ASPECT_PY_825F866365

# image-generator/tests/test_scripts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/image-generator/tests/test_scripts.py")"
cat > "{{SYNC_ROOT}}/skills/image-generator/tests/test_scripts.py" <<'AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SCRIPTS_PY_77D9A7B274'
import contextlib
import importlib.util
import io
import json
import os
import re
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RECORD = load("ai_image_record")
CODEX = load("codex_image")
PLAN = load("validate_high_density_knowledge_card_plan")
ASPECT = load("validate_image_aspect")


def png_bytes(width, height, colour=(200, 120, 40)):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + bytes(colour) * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.image = self.dir / "page_01.png"
        self.image.write_bytes(png_bytes(32, 18))

    def test_png_size(self):
        self.assertEqual(RECORD.image_size(self.image), ("png", 32, 18))

    def test_jpeg_and_webp_size(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        for fmt, suffix in (("JPEG", ".jpg"), ("WEBP", ".webp")):
            path = self.dir / f"x{suffix}"
            Image.new("RGB", (40, 30), (10, 20, 30)).save(path, fmt)
            self.assertEqual(RECORD.image_size(path)[1:], (40, 30))

    def test_jpeg_fill_bytes_before_sof(self):
        app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00" + b"\x00" * 9
        sof0 = b"\xff\xff\xff\xc0" + struct.pack(">HBHH", 17, 8, 1350, 1080) + b"\x00" * 12
        path = self.dir / "fill.jpg"
        path.write_bytes(b"\xff\xd8" + app0 + sof0 + b"\xff\xd9")
        self.assertEqual(RECORD.image_size(path), ("jpeg", 1080, 1350))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ASPECT.main([str(path), "--ratio", "4:5"]), 0)

    def test_text_file_is_not_an_image(self):
        fake = self.dir / "image.png"
        fake.write_text("placeholder", encoding="utf-8")
        with self.assertRaises(ValueError):
            RECORD.image_size(fake)

    def test_write_then_check_passes(self):
        style = self.dir / "page_02.png"
        style.write_bytes(png_bytes(32, 18, (1, 2, 3)))
        path = RECORD.write_record(self.image, engine="codex-cli", prompt="A calm slide", refs=[style])
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(path.name, "page_01.png.ai.json")
        self.assertEqual(data["references"][0]["file"], "page_02.png")
        self.assertEqual(data["uploaded_to"], "openai")
        ok, _, _ = RECORD.check_image(self.image)
        self.assertTrue(ok)

    def test_regenerated_image_with_old_record_fails(self):
        RECORD.write_record(self.image, engine="codex-native", prompt="first try")
        self.image.write_bytes(png_bytes(32, 18, (0, 0, 0)))
        ok, message, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        self.assertIn("對不上", message)

    def test_missing_record_and_empty_prompt(self):
        ok, _, _ = RECORD.check_image(self.image)
        self.assertFalse(ok)
        with self.assertRaises(ValueError):
            RECORD.write_record(self.image, engine="codex-cli", prompt="   ")

    def test_commercial_rejects_qwen_and_unknown(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.assertTrue(RECORD.check_image(self.image)[0])
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])
        RECORD.write_record(self.image, engine="other", prompt="x", note="some tool")
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])
        with self.assertRaises(ValueError):
            RECORD.write_record(self.image, engine="other", prompt="x")

    def tamper(self, **fields):
        path = RECORD.record_path(self.image)
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(fields)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_hand_edited_licence_cannot_pass_commercial(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.tamper(license="provider-terms", uploaded_to="openai")
        ok, message, _ = RECORD.check_image(self.image, commercial=True)
        self.assertFalse(ok)
        self.assertIn("固定是 non-commercial", message)

    def test_hand_edited_upload_target_fails(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(uploaded_to="none")
        self.assertFalse(RECORD.check_image(self.image)[0])

    def test_other_engine_record_without_note_fails(self):
        RECORD.write_record(self.image, engine="other", prompt="x", note="some tool")
        self.tamper(note="")
        self.assertFalse(RECORD.check_image(self.image)[0])

    def test_other_engine_never_passes_commercial(self):
        RECORD.write_record(self.image, engine="qwen-image", prompt="local draft")
        self.tamper(engine="other", license="provider-terms", uploaded_to="unknown", note="some tool")
        self.assertTrue(RECORD.check_image(self.image)[0])
        ok, message, _ = RECORD.check_image(self.image, commercial=True)
        self.assertFalse(ok)
        self.assertIn("engine=other", message)
        RECORD.write_record(self.image, engine="other", prompt="x", note="tool", licence="provider-terms")
        self.assertFalse(RECORD.check_image(self.image, commercial=True)[0])

    def test_non_string_engine_or_licence_fails_without_crash(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(engine=["codex-cli"])
        self.assertFalse(RECORD.check_image(self.image)[0])
        RECORD.write_record(self.image, engine="codex-cli", prompt="x")
        self.tamper(license={"a": 1})
        self.assertFalse(RECORD.check_image(self.image)[0])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(RECORD.main(["check", str(self.image)]), 1)
        self.assertIn("FAIL", out.getvalue())

    def test_truncated_headers_raise_value_error(self):
        full = png_bytes(32, 18)
        samples = {"cut.png": full[:20], "cut.webp": b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"\x00" * 4,
                   "cut.jpg": b"\xff\xd8\xff\xc0\x00\x11\x08"}
        for name, data in samples.items():
            path = self.dir / name
            path.write_bytes(data)
            with self.assertRaises(ValueError, msg=name):
                RECORD.image_size(path)
        self.assertIsNone(CODEX.readable_image(self.dir / "cut.png"))
        self.assertFalse(CODEX.place(self.dir / "cut.jpg", self.dir / "o.png"))

    def test_cli_check_scans_folder(self):
        RECORD.write_record(self.image, engine="codex-cli", prompt="ok")
        (self.dir / "page_02.png").write_bytes(png_bytes(32, 18))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = RECORD.main(["check", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("page_02.png", out.getvalue())


class CodexImageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_shape_warning(self):
        self.assertIsNotNone(CODEX.shape_warning((1536, 1024), "landscape"))
        self.assertIsNone(CODEX.shape_warning((1920, 1080), "landscape"))
        self.assertIsNone(CODEX.shape_warning((1024, 1024), "square"))

    def test_fit_returns_false_for_non_image(self):
        fake = self.dir / "image.png"
        fake.write_text("not an image", encoding="utf-8")
        self.assertFalse(CODEX.fit(fake, self.dir / "out.png", 16, 9))

    def run_main(self, produced, extra=()):
        def fake_engine(engine, prompt, shape, refs, work, effort):
            target = work / "image.png"
            target.write_bytes(produced)
            return target
        out = self.dir / "slide.png"
        with mock.patch.object(CODEX, "run_engine", fake_engine), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = CODEX.main(["--prompt", "A slide", "--out", str(out), "--shape", "landscape", *extra])
        return code, stdout.getvalue(), out

    def test_success_warns_and_records(self):
        code, text, out = self.run_main(png_bytes(30, 20), ["--record"])
        self.assertEqual(code, 0)
        self.assertIn("WARN", text)
        self.assertIn("RESULT ok=yes engine=codex", text)
        data = json.loads((self.dir / "slide.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(data["engine"], "codex-cli")
        self.assertEqual(data["prompt"], "A slide")

    def test_no_record_by_default(self):
        code, _, _ = self.run_main(png_bytes(32, 18))
        self.assertEqual(code, 0)
        self.assertFalse((self.dir / "slide.png.ai.json").exists())

    def test_non_image_output_is_a_failure(self):
        code, text, out = self.run_main(b"this is text, not a picture")
        self.assertEqual(code, CODEX.ASK)
        self.assertIn("不是可讀的圖檔", text)
        self.assertFalse(out.exists())

    def test_no_overwrite_stops_before_any_engine(self):
        out = self.dir / "slide.png"
        out.write_bytes(png_bytes(4, 4))
        called = []
        with mock.patch.object(CODEX, "run_engine", lambda *a: called.append(a)), \
                contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = CODEX.main(["--prompt", "x", "--out", str(out), "--no-overwrite"])
        self.assertEqual(code, 2)
        self.assertEqual(called, [])
        self.assertIn("已存在", stdout.getvalue())
        self.assertEqual(RECORD.image_size(out)[1:], (4, 4))

    def test_place_copies_matching_format(self):
        raw = self.dir / "image.png"
        raw.write_bytes(png_bytes(8, 6))
        dst = self.dir / "out.png"
        self.assertTrue(CODEX.place(raw, dst))
        self.assertEqual(dst.read_bytes(), raw.read_bytes())

    def test_place_converts_jpeg_saved_as_png(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        if not CODEX.shutil.which("ffmpeg"):
            self.skipTest("ffmpeg not installed")
        raw = self.dir / "image.png"
        Image.new("RGB", (40, 30), (10, 20, 30)).save(raw, "JPEG")
        dst = self.dir / "out.png"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(CODEX.place(raw, dst))
        self.assertEqual(RECORD.image_size(dst), ("png", 40, 30))

    def test_place_rejects_non_image(self):
        raw = self.dir / "image.png"
        raw.write_text("text", encoding="utf-8")
        self.assertFalse(CODEX.place(raw, self.dir / "out.png"))

    def run_codex_engine(self, header):
        """run_engine with a fake codex whose agent copies session B's image while its own session is A."""
        home = self.dir / "codex_home"
        own, other = "01a22900-0000-7000-8000-00000000000a", "01a22900-0000-7000-8000-00000000000b"
        for sid, colour in ((own, (255, 0, 0)), (other, (0, 0, 255))):
            folder = home / "generated_images" / sid
            folder.mkdir(parents=True)
            (folder / "exec-1.png").write_bytes(png_bytes(4, 4, colour))

        def fake_run(cwd, stdout, **kwargs):
            stdout.write(header.format(own=own))
            (Path(cwd) / "image.png").write_bytes((home / "generated_images" / other / "exec-1.png").read_bytes())

        work = self.dir / "work"
        work.mkdir()
        with mock.patch.object(CODEX.shutil, "which", lambda name: name), \
                mock.patch.object(CODEX.subprocess, "run", fake_run), \
                mock.patch.dict(os.environ, {"CODEX_HOME": str(home)}):
            raw = CODEX.run_engine("codex", "x", "square", [], work, "low")
        return raw, home / "generated_images" / own, work

    def test_codex_image_comes_from_its_own_session(self):
        # 2026-11-30: two parallel runs finished seconds apart and one saved the other's picture as image.png
        raw, own_folder, _ = self.run_codex_engine("OpenAI Codex\n--------\nsession id: {own}\n--------\n")
        self.assertEqual(raw.parent, own_folder)
        self.assertEqual(raw.read_bytes(), png_bytes(4, 4, (255, 0, 0)))

    def test_codex_without_session_id_uses_agent_copy(self):
        raw, _, work = self.run_codex_engine("OpenAI Codex\n(no session line)\n")
        self.assertEqual(raw, work / "image.png")

    def test_codex_is_asked_only_to_draw(self):
        # 2026-11-30: told to save image.png, Codex spent minutes searching other sessions' folders for its picture
        codex = CODEX.task_text("codex", "A red apple", "square", ["a.png"])
        self.assertIn("then stop", codex)
        self.assertNotIn("image.png", codex)
        self.assertIn("A red apple", codex)
        self.assertIn("image1", codex)
        gemini = CODEX.task_text("gemini", "A red apple", "square", ["ref1.png"])
        self.assertIn("image.png", gemini)

    def test_why_names_a_codex_session_without_image(self):
        log = self.dir / "codex.log"
        log.write_text("OpenAI Codex\n--------\nsession id: 01a22900-0000-7000-8000-00000000000a\n--------\n"
                       "user\nA red apple\ncodex\nDone.\n", encoding="utf-8")
        self.assertIn("session 的資料夾裡沒有圖", CODEX.why(log, "A red apple"))
        log.write_text("session id: 01a22900-0000-7000-8000-00000000000a\nYou've hit your usage limit. "
                       "Try again at 10:28 PM.\n", encoding="utf-8")
        self.assertTrue(CODEX.why(log, "x").startswith("額度用完"))


class AspectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = ASPECT.main(list(args))
        return code, out.getvalue()

    def test_exact_ratio_passes_and_wrong_ratio_fails(self):
        good = self.dir / "card.png"
        good.write_bytes(png_bytes(90, 160))
        bad = self.dir / "bad.png"
        bad.write_bytes(png_bytes(100, 160))
        self.assertEqual(self.run_cli("--ratio", "9:16", str(good))[0], 0)
        code, text = self.run_cli("--ratio", "9:16", str(good), str(bad))
        self.assertEqual(code, 1)
        self.assertIn("bad.png", text)

    def test_missing_and_non_image_fail(self):
        fake = self.dir / "fake.png"
        fake.write_text("x", encoding="utf-8")
        self.assertEqual(self.run_cli("--ratio", "1:1", str(fake))[0], 1)
        self.assertEqual(self.run_cli("--ratio", "1:1", str(self.dir / "nope.png"))[0], 1)

    def test_nan_or_infinite_tolerance_is_rejected(self):
        bad = self.dir / "bad.png"
        bad.write_bytes(png_bytes(100, 160))
        for value in ("nan", "inf"):
            code, text = self.run_cli("--ratio", "9:16", "--tolerance-pixels", value, str(bad))
            self.assertEqual(code, 1, value)
            self.assertIn("有限數字", text)

    def test_truncated_png_reports_instead_of_traceback(self):
        cut = self.dir / "cut.png"
        cut.write_bytes(png_bytes(90, 160)[:20])
        code, text = self.run_cli("--ratio", "9:16", str(cut))
        self.assertEqual(code, 1)
        self.assertIn("cut.png", text)

    def test_jpeg_and_webp_are_measured(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        paths = []
        for fmt, suffix in (("JPEG", ".jpg"), ("WEBP", ".webp")):
            path = self.dir / f"x{suffix}"
            Image.new("RGB", (90, 160), (10, 20, 30)).save(path, fmt)
            paths.append(str(path))
        self.assertEqual(self.run_cli("--ratio", "9:16", *paths)[0], 0)


PLAN_FILL = {
    "{從原文保留的情境、衝突或痛點}": "老師每天備課到深夜，卻覺得學生沒在聽",
    "{從原文保留的因果、心理狀態或矛盾}": "原文無此類",
    "{從原文保留的概念、模型、區辨或原則}": "先定學習任務，再決定畫面",
    "{從原文保留的具體步驟、順序、資源或邊界}": "一頁只放一個主張；口說內容放講稿",
    "{從原文保留的最終結論}": "少即是多",
    "主標題：{台灣繁體中文}": "主標題：備課不是做投影片",
    "副標題：{台灣繁體中文}": "副標題：先想學生要做什麼",
    "{依五類覆蓋整理的所有正文、對比、步驟與金句}": "\n  - 情境：備課到深夜\n  - 方法：一頁一主張",
    "{若無則寫「無」}": "無",
    "{由上到下的閱讀順序；每個插畫／箭頭／分隔線如何協助哪一段文字}": "由上而下：情境插畫帶出標題，箭頭連到方法區",
}


def plan_template():
    text = (SKILL / "references" / "high-density-knowledge-card.md").read_text(encoding="utf-8")
    return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)


def filled_plan():
    filled = plan_template()
    for old, new in PLAN_FILL.items():
        assert old in filled, old
        filled = filled.replace(old, new)
    return filled


class PlanTests(unittest.TestCase):
    def template(self):
        text = (SKILL / "references" / "high-density-knowledge-card.md").read_text(encoding="utf-8")
        return re.search(r"```markdown\n(.*?)```", text, re.S).group(1)

    def test_unfilled_template_fails(self):
        errors = PLAN.check_plan(self.template())
        self.assertTrue(any("佔位" in e for e in errors), errors)
        self.assertTrue(any("範本原句" in e for e in errors), errors)

    def test_filled_plan_passes(self):
        self.assertEqual(PLAN.check_plan(filled_plan()), [])

    def test_empty_field_fails(self):
        plan = self.template().replace("{台灣繁體中文}", "")
        self.assertTrue(any("主標題" in e for e in PLAN.check_plan(plan)))


VPK = SKILL.parent / "visual-prompt-kit"
TEMPLATES = {   # each approval type's log template in visual-prompt-kit/assets
    "concept-card": "concept-card-approval-log-template.md",
    "landing-page": "landing-page-approval-log-template.md",
    "high-density-knowledge-card": "high-density-knowledge-card-approval-log-template.md",
    "infographic": "infographic-approval-log-template.md",
    "cover": "cover-approval-log-template.md",
    "carousel": "carousel-approval-log-template.md",
}


class ApprovalGateTests(unittest.TestCase):
    """--approval runs every pre-generation check of the placement before any engine."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.task = self.dir / "task"
        (self.task / "briefs").mkdir(parents=True)
        self.calls = []

    def fake_engine(self, engine, prompt, shape, refs, work, effort):
        self.calls.append(engine)
        target = work / "image.png"
        target.write_bytes(png_bytes(32, 18))
        return target

    def run_main(self, extra, validator_dir=None):
        out = self.dir / "card.png"
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(CODEX, "run_engine", self.fake_engine))
            if validator_dir is not None:
                stack.enter_context(mock.patch.object(CODEX, "VALIDATOR_DIR", validator_dir))
                stack.enter_context(mock.patch.object(CODEX, "LOCAL_DIR", validator_dir))
            stdout = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            code = CODEX.main(["--prompt", "A card", "--out", str(out), *extra])
        return code, stdout.getvalue(), out

    def fake_validators(self, body, **special):
        """Every validator the gate can run, as one fake body (special: script name -> its own body)."""
        folder = self.dir / "validators"
        folder.mkdir(exist_ok=True)
        names = list(CODEX.APPROVAL_VALIDATORS.values()) + [v[2] for v in CODEX.APPROVAL_INPUTS.values()]
        for script in names:
            (folder / script).write_text(special.get(script, body), encoding="utf-8")
        return folder

    def touch_inputs(self, kind):
        for key in CODEX.TYPE_INPUTS[kind]:
            path = self.task / CODEX.APPROVAL_INPUTS[key][0]
            path.write_text("x", encoding="utf-8")
        log = self.task / "briefs" / "log.md"
        log.write_text("x", encoding="utf-8")
        return log

    def test_without_approval_nothing_changes(self):
        with mock.patch.object(CODEX, "approval_gate", side_effect=AssertionError("gate ran")):
            code, text, out = self.run_main([])
        self.assertEqual(code, 0)
        self.assertEqual(self.calls, ["codex"])
        self.assertTrue(out.exists())

    def test_pass_runs_engine_and_records_type(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n",
                                      **{"validate_cover_approvals.py":
                                         "def main(argv):\n    assert argv[1] == '--during-generation'\n    return 0\n"})
        log = self.touch_inputs("cover")
        code, text, out = self.run_main(["--approval", f"cover:{log}", "--record"], folder)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls, ["codex"])
        data = json.loads((self.dir / "card.png.ai.json").read_text(encoding="utf-8"))
        self.assertEqual(data["options"]["approval"], "cover")

    def test_each_type_runs_its_extra_checks(self):
        seen = self.dir / "seen.txt"
        body = ("import sys\ndef main():\n    with open(%r, 'a') as fh:\n        fh.write(' '.join(sys.argv) + '\\n')\n"
                "    return 0\n" % str(seen))
        folder = self.fake_validators(body)
        library = self.dir / "styles.yaml"
        for kind, inputs in CODEX.TYPE_INPUTS.items():
            with self.subTest(kind=kind):
                seen.write_text("", encoding="utf-8")
                log = self.touch_inputs(kind)
                code, text, _ = self.run_main(["--approval", f"{kind}:{log}", "--style-library", str(library)], folder)
                self.assertEqual(code, 0, text)
                lines = seen.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(lines), 1 + len(inputs))
                self.assertIn(CODEX.APPROVAL_VALIDATORS[kind], lines[0])
                self.assertIn("--during-generation", lines[0])
                dna = next(line for line in lines if "validate_visual_dna.py" in line)
                self.assertIn(str(self.task / "visual-dna.yaml"), dna)
                self.assertIn(f"--library {library}", dna)
                self.assertEqual("--placement concept-card" in dna, kind == "concept-card")
                for key in inputs:
                    self.assertTrue(any(CODEX.APPROVAL_INPUTS[key][2] in line
                                        and str(self.task / CODEX.APPROVAL_INPUTS[key][0]) in line for line in lines))
        self.assertNotIn("validate_visual_dna.py", " ".join(CODEX.sys.argv))   # sys.argv is restored

    def test_missing_input_blocks_and_override_finds_it(self):
        folder = self.fake_validators("def main(argv):\n    return 0\n")
        log = self.touch_inputs("high-density-knowledge-card")
        (self.task / "briefs" / "knowledge-card-content.md").unlink()
        code, text, _ = self.run_main(["--approval", f"high-density-knowledge-card:{log}"], folder)
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertIn("plan", text)
        self.assertEqual(self.calls, [])
        elsewhere = self.dir / "my-plan.md"
        elsewhere.write_text("x", encoding="utf-8")
        code, text, _ = self.run_main(["--approval", f"high-density-knowledge-card:{log}",
                                       "--approval-input", f"plan={elsewhere}"], folder)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls, ["codex"])

    def test_one_failing_extra_check_blocks(self):
        for script in ("validate_visual_dna.py", "validate_concept_card_proposals.py"):
            folder = self.fake_validators("def main(argv):\n    return 0\n",
                                          **{script: "def main():\n    print('EXTRA FAIL')\n    return 1\n"})
            log = self.touch_inputs("concept-card")
            code, text, out = self.run_main(["--approval", f"concept-card:{log}"], folder)
            self.assertEqual(code, CODEX.BLOCKED, script)
            self.assertIn("EXTRA FAIL", text)
        self.assertEqual(self.calls, [])

    def test_fail_blocks_every_engine(self):
        folder = self.fake_validators("def main(argv):\n    print('NOT YET')\n    return 1\n")
        log = self.touch_inputs("concept-card")
        code, text, out = self.run_main(["--approval", f"concept-card:{log}", "--engines", "codex,gemini"], folder)
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertEqual(self.calls, [])
        self.assertFalse(out.exists())
        self.assertIn("NOT YET", text)

    def test_broken_or_missing_validator_fails_closed(self):
        log = self.touch_inputs("infographic")
        for body in ("raise RuntimeError('boom')\n", "def main(argv):\n    raise SystemExit(2)\n",
                     "def main(argv):\n    return None\n", "import no_such_module_xyz\n"):
            folder = self.fake_validators(body)
            code, _, _ = self.run_main(["--approval", f"infographic:{log}"], folder)
            self.assertEqual(code, CODEX.BLOCKED, body)
        code, text, _ = self.run_main(["--approval", f"infographic:{log}"], self.dir / "no-such-skill")
        self.assertEqual(code, CODEX.BLOCKED)
        self.assertIn("找不到驗證器", text)
        self.assertEqual(self.calls, [])

    def test_only_the_int_zero_passes(self):
        script = self.dir / "v.py"
        for body, expected in (("def main(argv):\n    return 0\n", True),
                               ("def main(argv):\n    return False\n", False),
                               ("def main(argv):\n    return None\n", False),
                               ("def main(argv):\n    return '0'\n", False),
                               ("def main(argv):\n    raise SystemExit(0)\n", True),
                               ("def main(argv):\n    raise SystemExit(False)\n", False),
                               ("def main(argv):\n    raise SystemExit(None)\n", False),
                               ("def main(argv):\n    raise SystemExit(1)\n", False)):
            script.write_text(body, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIs(CODEX.run_validator(script, []), expected, body)

    def test_validator_imports_its_sibling_and_leaves_no_trace(self):
        before_path, names = sys.path[:], []
        for folder_name, answer in (("one", 0), ("two", 1)):   # same module name, different folders
            folder = self.dir / folder_name
            folder.mkdir()
            (folder / "gate_helper_mod.py").write_text(f"ANSWER = {answer}\n", encoding="utf-8")
            (folder / "v.py").write_text("import sys\nsys.path.insert(0, 'junk-entry')\n"
                                         "from gate_helper_mod import ANSWER\ndef main(argv):\n    return ANSWER\n",
                                         encoding="utf-8")
            names.append(folder / "v.py")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(CODEX.run_validator(names[0], []))
            self.assertFalse(CODEX.run_validator(names[1], []))   # not the cached module from folder one
        self.assertNotIn("需要", out.getvalue())
        self.assertNotIn("gate_helper_mod", sys.modules)
        self.assertEqual(sys.path, before_path)

    def test_bad_arguments(self):
        for extra in (["--approval", "concept-card"], ["--approval", "poster:log.md"], ["--approval", "cover:"],
                      ["--approval", ":log.md"], ["--approval", "cover:log.md", "--approval-input", "plan=x.md"],
                      ["--approval", "cover:log.md", "--approval-input", "visual-dna"],
                      ["--approval-input", "visual-dna=x.yaml"], ["--style-library", "styles.yaml"]):
            code, _, _ = self.run_main(extra)
            self.assertEqual(code, 2, extra)
        self.assertEqual(self.calls, [])

    def test_windows_path_keeps_its_drive_colon(self):
        self.assertEqual(CODEX.parse_approval(r"cover:C:\work\log.md"), ("cover", Path(r"C:\work\log.md")))

    def test_task_folder(self):
        self.assertEqual(CODEX.task_folder(self.task / "briefs" / "log.md"), self.task.resolve())
        self.assertEqual(CODEX.task_folder(self.dir / "log.md"), self.dir.resolve())

    def write_log(self, kind, status="confirmed", final="not-started"):
        text = (VPK / "assets" / TEMPLATES[kind]).read_text(encoding="utf-8")
        text = text.replace("：pending", f"：{status}").replace("正式生圖：not-started", f"正式生圖：{final}")
        log = self.task / "briefs" / f"{kind}-approval-log.md"
        log.write_text(text, encoding="utf-8")
        return log

    def write_real_inputs(self, kind):
        import yaml
        dna = {"topic": "t", "slug": "t", "created": "2026-11-29", "style": {"source": "builtin"},
               "language": {"primary": "zh-TW", "accent": "none", "forbidden": ["en", "ja"]},
               "palette": {"main": "#222222"}, "typography": {"title": "sans"}, "person": {"mode": "none"},
               "composition": {"aspect_ratio": "16:9", "blocks_max": 1, "ashirai_max": 0, "decoration_max": 1},
               "forbidden": ["watermark"]}
        if kind == "concept-card":
            dna["style"]["resolved_design"] = {
                "placement": "concept-card", "source_record_usage": "n/a", "active_reference_prompt": "hand drawn",
                "precedence": ["concept-card-hard-constraints", "user-confirmed-design-anchor",
                               "library-compatible-traits", "generic-visual-rules"],
                "retained_traits": ["thin ink lines"], "excluded_traits": []}
        (self.task / "visual-dna.yaml").write_text(yaml.safe_dump(dna, allow_unicode=True), encoding="utf-8")
        if kind == "concept-card":
            sections = "\n".join(["### 0. 設計定位", "### 1. 圖中文字腳本", "### 2. 視覺隱喻與語意",
                                  "### 3. 已合併的 Visual DNA", "### 4. 比例適配", "### 5. 修改風險"])
            fields = "\n".join(f"- {f}：內容" for f in (
                "核心命題", "閱讀任務", "原文依據", "主標題", "副標題", "必要標籤", "主要物體", "動作／變化", "遮字語意",
                "色彩、線條、字體與留白", "構圖策略", "適合比例", "可能誤解", "若要修改文字，會影響"))
            text = "\n\n".join(f"## 方案 {x}｜方案\n\n{sections}\n\n{fields}" for x in "ABC")
            (self.task / "briefs" / "concept-card-proposals.md").write_text(text, encoding="utf-8")
        if kind == "high-density-knowledge-card":
            (self.task / "briefs" / "knowledge-card-content.md").write_text(filled_plan(), encoding="utf-8")
        if kind == "infographic":
            spec = {"schema": "infographic-v1", "canvas": {"width": 1200, "height": 900}, "mode": "plate",
                    "alt_text": "A two, B three", "style_ref": "visual-dna.yaml",
                    "palette": {"text": "1F1F1F", "background": "FFFFFF"},
                    "sources": [{"id": "source", "title": "test input", "locator": "test.csv rows 1-2"}],
                    "datasets": [{"id": "data", "source_id": "source", "unit": "items",
                                  "values": [{"label": "A", "value": 2}, {"label": "B", "value": 3}]}],
                    "sections": [{"id": "comparison", "relation": "data", "layout": "bar", "text": "Comparison",
                                  "dataset_id": "data", "zone": {"x": 20, "y": 20, "width": 1000, "height": 800}}]}
            (self.task / "infographic.yaml").write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")

    @unittest.skipUnless(VPK.is_dir(), "visual-prompt-kit is not installed next to image-generator")
    def test_real_validators_for_every_type(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML not installed")
        self.assertEqual(set(TEMPLATES), set(CODEX.APPROVAL_VALIDATORS))
        for kind in TEMPLATES:
            with self.subTest(kind=kind):
                for path in [self.task / "visual-dna.yaml", self.task / "infographic.yaml",
                             *(self.task / "briefs").iterdir()]:
                    if path.exists():
                        path.unlink()
                self.calls.clear()
                ok = self.write_log(kind)
                self.assertEqual(self.run_main(["--approval", f"{kind}:{ok}"])[0], CODEX.BLOCKED)   # no inputs yet
                self.write_real_inputs(kind)
                pending = self.write_log(kind, status="pending")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{pending}"])[0], CODEX.BLOCKED)
                self.assertEqual(self.calls, [])
                for final in ("not-started", "in-progress"):
                    ok = self.write_log(kind, final=final)
                    code, text, _ = self.run_main(["--approval", f"{kind}:{ok}"])
                    self.assertEqual(code, 0, text)
                self.assertEqual(self.calls, ["codex", "codex"])
                done = self.write_log(kind, final="done")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{done}"])[0], CODEX.BLOCKED)
                ok = self.write_log(kind)
                (self.task / "visual-dna.yaml").write_text("style: [broken", encoding="utf-8")
                self.assertEqual(self.run_main(["--approval", f"{kind}:{ok}"])[0], CODEX.BLOCKED)
                self.assertEqual(self.calls, ["codex", "codex"])

if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_IMAGE_GENERATOR_TESTS_TEST_SCRIPTS_PY_77D9A7B274

test -f "{{SYNC_ROOT}}/skills/image-generator/SKILL.md" && echo "image-generator installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
