# 23-Visual-Note-Generator-Skill-安裝

> 版本：2026-06-19 三 Agent 共用版
> 用途：使用固定、可攜的手繪筆記轉圖流程，搭配可替換的個人 Style Profile，生成方向正確、文字與版面忠實、16:9、至少 2K 的圖解作品。

## 設計原則

這個 Skill 將「通用流程」和「個人風格」分開：

| 檔案 | 責任 | 是否因使用者而改變 |
|---|---|---|
| `SKILL.md` | 觸發、載入順序、流程與 Style Profile 邊界 | 否 |
| `references/workflow-contract.md` | 方向校正、必要提問、生成步驟、輸出格式、作品集交付 | 否 |
| `references/generation-guardrails.md` | 內容與版面限制、提示結構、驗收、修復與踩坑 | 否 |
| `references/style-profile-guide.md` | Style Profile 欄位、優先序與替換方式 | 否 |
| `references/default-style-profile.yaml` | 預設風格；內建暖色教育型手繪風格，純文字即可使用，不含個人名字或簽名 | 是 |
| `references/style-profile-template.yaml` | 其他使用者建立個人風格的空白模板 | 是 |
| `agents/openai.yaml` | Codex UI 顯示名稱、簡介與預設啟動 prompt | 否；不是流程或風格來源 |

## 預設效果

所有 LazyPack 安裝者預設都會取得同一套文字化風格：近白暖底、黑色手繪線、低飽和粉彩、橘紅重點、大量留白、克制點綴、教育型 Q 版人物與手寫標題。

這個預設不依賴任何本機圖片路徑，也不會替主角簽名。若使用者本機有角色圖或作品集，可作為額外 fidelity reference；若沒有，仍使用 YAML 文字風格完成生成。

要用自己的風格或簽名，照 `style-profile-template.yaml` 建一份個人 profile，存成 `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`；它會優先於內建預設，之後更新 LazyPack 也不會被覆蓋。

## 固定 Workflow

- 先校正照片方向，再讀取文字與版面。
- 建立精確文字、版面、圖示與人物姿勢清單。
- 原稿有人物時，先確認保留、套用 Profile 角色，或建立其他 Q 版角色。
- 保留人物方向、角度、手勢與道具，不自行新增動作。
- 原文逐字保留，版塊只接受小幅挪移。
- 每次編修後重新檢查全部文字與版面。
- 成品固定 16:9，最終至少 2560 × 1440。
- 使用者確認成品後，才詢問是否存入作品集。

## 改成自己的風格

1. 複製 `references/style-profile-template.yaml`。
2. 依 3–8 張代表作品填入背景、線條、配色、字體、裝飾、角色與參考圖用途。
3. 將完成的內容存成新的 YAML，並在使用時明確選擇；若要成為預設，取代 `default-style-profile.yaml`。
4. 不要修改 `workflow-contract.md` 來改顏色、角色或手繪風格。
5. 本機資產路徑是選用項目；維持 `missing_asset_behavior: use_text_profile`。

## 安裝

本文件採自含式安裝；全域 skill 的實體主版本在 `{{SYNC_ROOT}}/skills/visual-note-generator/`，三個 Agent 的 skills 入口透過 symlink 指向這個主版本。LazyPack 不再維護舊式獨立 skill 子目錄。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`visual-note-generator`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- visual-note-generator ----
mkdir -p "{{SYNC_ROOT}}/skills/visual-note-generator"
# visual-note-generator/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SKILL_MD_0E95F5A366'
---
name: visual-note-generator
description: "觸發：手繪筆記、圖解筆記、白紙草圖、拍照筆記。轉成正立、忠於原稿的 16:9 圖解筆記。"
---

# Visual Note Generator

Create one finished raster visual note from one hand-drawn source. Keep the workflow portable and keep personal rendering style in a replaceable YAML Style Profile.

## 個人風格優先序

- 本技能不套個人風格（`core-rules.md`〈個人風格優先序〉的例外）：圖解筆記照原稿與本技能自己的 style profile。

## File Responsibilities

- `SKILL.md`: trigger, routing, loading order, and ownership boundaries.
- `references/workflow-contract.md`: process steps, required questions, output contract, and portfolio handoff.
- `references/generation-guardrails.md`: content/layout locks, prompt construction, validation, failure recovery, and learned pitfalls.
- `references/style-profile-guide.md`: Style Profile schema, precedence, customization, and portability rules.
- `references/default-style-profile.yaml`: bundled default style: a warm educational hand-drawn look that every LazyPack installation can reproduce without local image assets. It carries no personal name or signature.
- `references/style-profile-template.yaml`: blank portable starting point for another user's style.
- `scripts/visual_note_size.py`: measures real pixels. `check` (exactly 16:9 and at least 2560 × 1440), `fit` (pad to 16:9 with the paper colour, then uniform Lanczos upscale; never stretches, never crops), `orient` (bakes EXIF orientation into pixels and rotates a working copy).
- `tests/`: `python3 -m unittest discover -s tests` (Pillow needed for `fit`/`orient`; use `python-tools-python` when the default `python3` lacks it).
- `agents/openai.yaml`: Codex UI metadata only. Never treat it as workflow instructions, output rules, or style data.

## Mandatory Loading Order

Before analyzing or generating:

1. Read `references/workflow-contract.md` completely.
2. Read `references/generation-guardrails.md` completely.
3. Read `references/style-profile-guide.md` completely.
4. Resolve and read exactly one Style Profile:
   - explicit profile supplied or selected by the user;
   - otherwise the personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` when it exists (private, never bundled into LazyPack);
   - otherwise `references/default-style-profile.yaml`.

Do not merge Style Profile fields into the generic workflow files. Do not infer generic workflow rules from a personal profile.

## Style Profile Precedence

Use this order:

1. the user's explicit instructions for the current image;
2. a user-selected or attached Style Profile;
3. the personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` when it exists;
4. the bundled `default-style-profile.yaml`;
5. generic clean hand-drawn rendering only if no profile can be read.

User instructions may override style choices, but never override source-text fidelity or safety constraints unless the user explicitly corrects the source content.

## Execution

- Generate or edit the raster result through the route in〈Agent Execution Notes〉below.
- Treat the upright source image as the sole content and composition authority.
- Treat the selected Style Profile as rendering data only.
- Apply the workflow and guardrails independently of which Style Profile is selected.
- Orientation: make the upright working copy with `python3 scripts/visual_note_size.py orient <photo> --out <work>/upright.png [--clockwise 90|180|270]`, then view it before transcribing.
- Size: deliver exactly 16:9 and at least 2560 × 1440 pixels, measured by script, never by eye:
  1. Run `python3 scripts/visual_note_size.py check <native output>`.
  2. Not exactly 16:9 → regenerate once with the same prompt and an explicit 16:9 landscape request.
  3. Still not 16:9, or 16:9 but smaller than 2560 × 1440 → `python3 scripts/visual_note_size.py fit <native output> --out <final>.png`. It pads the short side with the source's own paper colour to the smallest exact 16:9 canvas, then upscales uniformly with Lanczos. Never stretch, never centre-crop (do not use `codex_image.py --size`, which crops), never resize width and height by different factors. If it warns about an uneven border, look at the result; when the seam shows, regenerate or ask the user.
  4. Run `check` again on the exact file you will show, save, or hand off. Only `PASS` counts.
- Output location: save working copies and the final PNG in the project's `100_Todo/projects/<task-name>/` (or the destination the user names), never only in an agent sandbox or a tool's default folder.

## Agent Execution Notes

- Shared steps: one upright working copy, one source specification, one prompt built per `generation-guardrails.md`, one Style Profile, the size steps above, and the same validation checklist, whichever agent runs.
- Codex adapter: use the native image tool (`image_gen`) with the upright working copy as the source reference. The tool itself runs on OpenAI's servers. When it is limited (quota, login, safety block), stop and ask before switching to another engine.
- Claude adapter: Claude Code has no native image tool. Use `image-generator`'s CLI route: `python3 "{{SYNC_ROOT}}/skills/image-generator/scripts/codex_image.py" --prompt <prompt.txt> --ref <work>/upright.png --shape landscape --out <work>/native.png`. **This uploads the handwritten source and the prompt to OpenAI** (and to Google if the user later agrees to the Gemini fallback). Tell the user before the first call; if the note holds private material (student or family names, personal data, unreleased work), ask first. Switching engines is the user's call: on `ASK：` / exit 3, ask before adding Gemini; switching to the local `qwenedit` route (`media-asset-kit` `media_kit.py edit`, nothing uploaded, Apple Silicon Mac only) also needs the user's yes first. `qwenedit` edits the given photo and caps the long side near 1024 px, so its output will need `fit`; check it side by side against the source because it may redraw the whole image.
- AntiGravity adapter: use the native Gemini image tool with the upright working copy as reference (it runs on Google's servers). When it is limited, ask before switching to the Codex CLI route or local `qwenedit`.
- Fallback: when no route is authorized, deliver the source specification and the final prompt without an image.
- Verification: `visual_note_size.py check` prints `PASS` for the delivered file, and the validation checklist in `generation-guardrails.md` passes against the upright source.

## Portability

The bundled profile is textual and must work without any local asset folders. Local character sheets and portfolio images are optional fidelity references, not installation requirements.

Another user should keep the same Skill workflow and save a personal profile based on `style-profile-template.yaml` as `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`, so LazyPack updates never overwrite it. They must not rewrite `workflow-contract.md` merely to change colors, handwriting, characters, decorations, or visual mood.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SKILL_MD_0E95F5A366

# visual-note-generator/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/agents/openai.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "圖解筆記生成"
  short_description: "把手繪筆記套用可替換 Style Profile 生成圖解"
  default_prompt: "Use $visual-note-generator to turn this hand-drawn note into an upright, source-faithful 16:9 visual note using the selected Style Profile."

policy:
  allow_implicit_invocation: true
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_AGENTS_OPENAI_YAML_DEB9755D27

# visual-note-generator/references/default-style-profile.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/default-style-profile.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/default-style-profile.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_DEFAULT_STYLE_PROFILE_YAML_C1D1A71E43'
profile_version: "1.0"
profile_id: "warm-educational-default"
display_name: "Warm educational hand-drawn notes"
classification: "personal-rendering-style-only"

visual_style:
  canvas_mood:
    background: "very pale warm white or ivory, nearly white"
    white_space_ratio: "approximately 75-85 percent"
    texture: "subtle paper or marker texture; never tan, sepia, gray, or heavily shaded"
  line_language:
    primary: "clean black hand-marker or pen outlines"
    geometry: "slightly human and irregular, never sterile vector-perfect"
    fills: "light marker hatching or translucent pastel washes"
    arrows: "simple black hand-drawn arrows and braces"
  palette:
    primary_accent: "orange-red for title banners, flags, underlines, and key emphasis"
    secondary_accents:
      - "clear blue"
      - "soft purple"
      - "leaf green"
      - "yellow-orange"
      - "soft pink"
    fill_behavior: "low saturation, translucent, pale enough that white remains dominant"
    avoid:
      - "heavy gradients"
      - "dark shadows"
      - "muddy beige"
      - "neon colors"
      - "large saturated panels"
  typography:
    traditional_chinese: "clear handwritten marker lettering"
    english: "simple handwritten Latin lettering"
    body_color: "black"
    emphasis_colors:
      - "orange-red"
      - "dark blue"
    hierarchy: "large title, medium section labels, compact readable body text"
  composition_preferences:
    atmosphere: "clean sketchbook spread with generous breathing room"
    title_treatments:
      - "ribbon banner"
      - "outlined arrow banner"
      - "large handwritten title with underline"
    common_shapes:
      - "rounded rectangles"
      - "speech and thought bubbles"
      - "Venn circles"
      - "simple grids and axes"
      - "hand-drawn braces"
      - "mountains, roads, flags, keys, stars, and lightbulbs when supported by the source"
    decoration: "sparse stars, spark lines, clouds, tape strokes, and underlines; never decorate every empty area"
    density: "spacious, readable, educational, and warm rather than corporate"

character_profiles:
  main_character:
    role: "recurring professional Q-version educator"
    appearance:
      hair: "short black hair with soft layered bangs"
      eyes: "large warm dark-brown eyes"
      face: "round friendly face with light blush"
      outfit: "white inner shirt, light beige-orange striped overshirt, khaki pants, white sneakers"
      mood: "warm, optimistic, curious, calm, and helpful"
    rendering: "professional educational chibi; expressive but not babyish"
    pose_policy: "match the source pose, direction, gesture, visible face angle, and props instead of defaulting to a front-facing presenter"
    # No signature by default. A personal profile may set required: true and its own exact_text.
    signature:
      required: false
      exact_text: ""
      placement: "small handwritten signature beside the character without covering content"
  other_characters:
    rendering: "use the same professional educational chibi line language"
    identity_policy: "preserve supplied hair, glasses, clothing, role cues, and source pose"
    signature_policy: "never give another character the main character's signature"

reference_guidance:
  use_by_property:
    mountain_road_and_summit: "a portfolio work with a mountain road and summit motif"
    pale_palette_and_diagrams: "a portfolio work with a pale palette and diagrams"
    thinking_side_profile_and_boxes: "a portfolio work with a side-profile thinking pose and boxes"
    multi_character_role_scenes: "a portfolio work with several role characters"
    mixed_diagrams_and_restrained_decoration: "a portfolio work mixing diagrams with restrained decoration"
    rear_three_quarter_backpack_and_road: "a portfolio work with a rear three-quarter backpack figure on a road"
  selection_rule: "select references by one named property and do not copy unrelated content"

optional_asset_routes:
  character_assets: "{{SYNC_ROOT}}/knowledge/visual-identity/"
  visual_note_references: "{{SYNC_ROOT}}/knowledge/visual-note-references/"
  obsidian_portfolio: "{{OBSIDIAN_VAULT}}/創作庫/Visual-Note-References/"
  missing_asset_behavior: "use_text_profile"

rendering_snippet: "Render as a warm educational visual note: near-white warm ivory background, clean black hand-marker lines, slight human irregularity, sparse orange-red emphasis, pale blue/purple/green/yellow-orange/pink washes, generous whitespace, handwritten Traditional Chinese, restrained sketchbook decoration, and professional educational Q-version characters."
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_DEFAULT_STYLE_PROFILE_YAML_C1D1A71E43

# visual-note-generator/references/generation-guardrails.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/generation-guardrails.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/generation-guardrails.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_GENERATION_GUARDRAILS_MD_9CC057022D'
# Generation Guardrails and Failure Recovery

These rules apply to every Style Profile.

## Content and Composition Locks

- Use the upright source as the sole authority for concepts, wording, hierarchy, and visual logic.
- Preserve all text verbatim. Do not summarize, shorten, modernize, translate, or replace difficult words.
- Preserve relative block placement, reading order, character side, direction, pose, gesture, and props.
- Preserve small marks that carry meaning: dot anchors, slash direction, speech tails, thought marks, callout pointers, arrow direction, underlines, and emphasis strokes.
- Do not force a standard infographic layout over the source.
- Do not add unsupported concepts, labels, characters, metaphors, examples, or claims.
- Small spacing, scale, and alignment adjustments are allowed only for legibility and 16:9 fitting.

## Prompt Assembly Contract

Build generation or edit prompts in this order:

1. `REFERENCE ROLES`: state the role of every supplied image.
2. `EXACT TEXT`: list canonical strings verbatim.
3. `COMPOSITION INVARIANTS`: list locations, reading order, diagrams, and character direction/pose.
4. `SELECTED STYLE PROFILE`: translate only the relevant profile fields into rendering instructions.
5. `CHARACTER DECISION`: state the confirmed identity and any profile-defined signature rule.
6. `OUTPUT CONTRACT`: 16:9, highest native quality, final minimum 2560 × 1440.
7. `NEGATIVE CONSTRAINTS`: no new content, no layout redesign, no gesture invention, no copied reference text, no watermark.

When a reference is used for one property, explicitly forbid copying its unrelated text, objects, people, gestures, or layout.

## Validation Checklist

Compare the generated image with the upright source and selected Style Profile:

- orientation is correct;
- aspect ratio is exactly 16:9 and dimensions are at least 2560 × 1440, shown by `python3 scripts/visual_note_size.py check <file>` printing `PASS`;
- pixel dimensions were inspected after the latest generation, edit, upscale, and save operation;
- any padding added by `fit` blends with the paper and covers no content;
- every string, number, punctuation mark, Latin letter, and symbol is correct;
- title and blocks preserve relative placement and reading order;
- diagrams and arrows preserve their relationships;
- characters preserve direction, pose, visible face angle, gesture, clothing, and props;
- profile-specific identity marks or signatures are present;
- palette, line style, typography, decoration, and visual density match the selected profile;
- no reference-only content leaked into the image;
- no watermark, accidental crop, or unintended border appears.

## Failure Recovery

Make one targeted correction at a time. State the exact change and declare all other elements invariant. Re-run the full validation checklist after every edit.

Before every targeted correction, re-open or re-view the upright source crop that contains the issue. Do not correct from the previous generated image alone.

Treat the user's correction as evidence that the current source specification is wrong or incomplete. Update `EXACT TEXT` or `COMPOSITION INVARIANTS` first; do not convert the correction into a long negative-constraint list unless it prevents a repeated model error.

If two targeted edit attempts keep corrupting correct text or layout:

- stop repeating broad image edits;
- explain the unstable elements;
- use deterministic text overlay/compositing when appropriate, or ask the user which defect should be prioritized;
- never claim exact text fidelity without re-reading the image.

For background, paper tone, shadow, or warmth mismatches after content approval:

- compare against two to four selected portfolio references before changing the image;
- prefer deterministic pixel-level or compositing adjustment that affects only low-saturation paper/background areas;
- preserve text, line art, characters, props, and layout;
- re-check dimensions and aspect ratio after the adjustment.

## Learned Pitfalls

### Orientation Drift

Raw pixels and displayed EXIF orientation may differ. Rotate a working copy and inspect it before deciding left/right placement. If an image tool only changes EXIF metadata or produces a blank/black working copy, it is not a valid normalization step; create a new pixel-rotated working copy and view it before transcription.

### Handwriting Misread

Similar Chinese characters, abbreviations, or Latin letters are easily misread. Build a canonical text inventory and ask about uncertain strings before generation.

Do not treat visible but small marks as optional decoration. In source-faithful notes, items like `XXX`, small circles, slashes, tails, and horizontal thought lines may encode relationships and must be transcribed into the source specification.

### Correction Drift

User corrections often describe what is already in the source. They should repair the source specification and guide a fresh comparison with the upright image. Do not frame source-reading fixes as arbitrary hard constraints, and do not keep editing from memory of a previous failed generation.

### Character Drift

Style references can move a character to another side or invent a presenter gesture. Source pose and direction are hard invariants.

When replacing a simple source figure with a profile character, map the source figure's position, facing direction, expression, gesture, and prop directly onto the profile identity. Do not default to the profile's common presenter pose.

### Missing Identity Mark

A profile may require a signature or author mark. Treat it as identity data and validate it after every generation or edit.

### Style Profile Contamination

Do not copy workflow rules, output dimensions, or source text into a Style Profile. Do not copy palette or character identity into workflow files.

### Reference Contamination

A motif reference can introduce tunnels, flags, text, or props. Restrict every reference to one declared role.

### Missing Portfolio Calibration

When a Style Profile points to existing visual-note references, inspect representative portfolio images before generation. Same-series references and profile-named references are the best calibration source for background warmth, line density, character rendering, and accent restraint.

### Edit Regression

An edit may silently damage previously correct areas. Re-check all text and layout after every edit.

### Style-Only Regeneration Risk

Regenerating the whole image to fix paper tone, shadow, or subtle palette can damage correct text and layout. Once content is approved, prefer local background adjustment or compositing and then verify dimensions.

### False 2K Assumption

Do not treat “high resolution” as proof of 2K. Inspect pixel dimensions with `visual_note_size.py check` and run `fit` when required.

### Stretch or Crop to Fit

A native output such as 1536 × 1024 cannot become 2560 × 1440 by resizing alone without distortion, and a centre crop cuts source content. Use `visual_note_size.py fit` (pad with the paper colour, then uniform upscale); never resize width and height by different factors and never use a cropping `--size` option.

The dimension check must run on the actual file being shown, saved, or handed off, not only on an earlier generated version.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_GENERATION_GUARDRAILS_MD_9CC057022D

# visual-note-generator/references/style-profile-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-guide.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-guide.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_GUIDE_MD_6CDDFC8991'
# Style Profile Guide

A Style Profile is personal rendering data. It changes how a note looks without changing how the Skill works.

## What Belongs in a Style Profile

- background tone and texture;
- line weight, irregularity, and drawing medium;
- palette and fill behavior;
- typography appearance and emphasis colors;
- typical shapes and decorative vocabulary;
- whitespace and visual-density preferences;
- character identities, appearance, clothing, author marks, and signature rules;
- optional portfolio filenames and asset paths used only for fidelity;
- a concise rendering prompt snippet.

## What Must Not Be in a Style Profile

- orientation workflow;
- required user questions;
- source transcription rules;
- output aspect ratio, resolution, or file format;
- generic content/layout fidelity rules;
- validation procedure;
- failure recovery;
- save, overwrite, or portfolio handoff behavior.

Those belong in `workflow-contract.md` or `generation-guardrails.md`.

## Default and Custom Profiles

`default-style-profile.yaml` is the bundled textual style. It is the default for every LazyPack installation, carries no personal name or signature, and works without private or local image folders. A personal profile at `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` takes precedence when it exists.

To use another personal style:

1. Copy `style-profile-template.yaml` to `{{SYNC_ROOT}}/knowledge/` (as `visual-note-style-profile.yaml` for your personal default, or under another name for a profile you select explicitly). Do not save personal profiles inside this skill folder: LazyPack updates replace it.
2. Give it a unique `profile_id` and `display_name`.
3. Analyze three to eight representative works and fill only stable visual traits.
4. Add optional local asset paths if available; keep `missing_asset_behavior: use_text_profile`.
5. Select that file explicitly in the request, or save it as `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml` to make it your personal default without editing the bundled profile.
6. Keep workflow and guardrail files unchanged.

## Profile Precedence

1. current user instructions;
2. explicitly selected profile;
3. personal default `{{SYNC_ROOT}}/knowledge/visual-note-style-profile.yaml`, when it exists;
4. bundled default profile;
5. generic clean hand-drawn fallback.

## Asset Behavior

Asset paths are optional fidelity enhancements. A portable installation must still render from the YAML's textual traits when those paths are absent.

Never create another user's personal folder structure merely because an optional path is missing.

## Schema Stability

Keep these top-level keys:

- `profile_version`
- `profile_id`
- `display_name`
- `classification`
- `visual_style`
- `character_profiles`
- `reference_guidance`
- `optional_asset_routes`
- `rendering_snippet`

Additional style-only keys are allowed. Workflow keys are not.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_GUIDE_MD_6CDDFC8991

# visual-note-generator/references/style-profile-template.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-template.yaml")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/style-profile-template.yaml" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_TEMPLATE_YAML_07855E64EB'
profile_version: "1.0"
profile_id: "replace-with-unique-id"
display_name: "Replace with personal style name"
classification: "personal-rendering-style-only"

visual_style:
  canvas_mood:
    background: "Describe background color and brightness"
    white_space_ratio: "Describe desired whitespace"
    texture: "Describe paper, marker, watercolor, or other texture"
  line_language:
    primary: "Describe line color and medium"
    geometry: "Describe line regularity"
    fills: "Describe fill technique"
    arrows: "Describe arrow and connector style"
  palette:
    primary_accent: "Primary accent"
    secondary_accents:
      - "Accent 1"
      - "Accent 2"
    fill_behavior: "Describe saturation and opacity"
    avoid:
      - "Unwanted palette behavior"
  typography:
    traditional_chinese: "Describe Chinese lettering"
    english: "Describe Latin lettering"
    body_color: "Body text color"
    emphasis_colors:
      - "Emphasis color"
    hierarchy: "Describe title, section, and body hierarchy"
  composition_preferences:
    atmosphere: "Describe overall visual atmosphere"
    title_treatments:
      - "Preferred title treatment"
    common_shapes:
      - "Preferred shape vocabulary"
    decoration: "Describe allowed decoration and density"
    density: "Describe whitespace and information density"

character_profiles:
  default_character:
    role: "Describe recurring character role"
    appearance:
      hair: "Describe"
      eyes: "Describe"
      face: "Describe"
      outfit: "Describe"
      mood: "Describe"
    rendering: "Describe character illustration style"
    pose_policy: "Describe only style-specific pose tendencies; source pose remains authoritative"
    signature:
      required: false
      exact_text: ""
      placement: ""

reference_guidance:
  use_by_property: {}
  selection_rule: "select references by one named property and do not copy unrelated content"

optional_asset_routes:
  character_assets: ""
  visual_note_references: ""
  obsidian_portfolio: ""
  missing_asset_behavior: "use_text_profile"

rendering_snippet: "Write one concise paragraph that describes only the personal rendering style."
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_STYLE_PROFILE_TEMPLATE_YAML_07855E64EB

# visual-note-generator/references/workflow-contract.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/references/workflow-contract.md")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/references/workflow-contract.md" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_WORKFLOW_CONTRACT_MD_43267AFB66'
# Workflow Contract

This file defines the generic process and output behavior. It must remain valid when the personal Style Profile changes.

## Inputs

Required:

- one photographed or scanned hand-drawn note;
- a readable source or user corrections for ambiguous text.

Optional:

- a selected Style Profile;
- character identity references;
- portfolio images for style fidelity;
- a requested filename or destination (default: the project's `100_Todo/projects/<task-name>/`).

## Required Workflow

### 0. Normalize Orientation

- Inspect the raw image before transcription.
- If sideways or upside down, create a non-destructive upright working copy with pixels actually rotated, not merely an EXIF orientation tag changed.
- Apply the required clockwise or counterclockwise rotation exactly.
- View the working copy and confirm that text reads naturally before continuing. If the working copy renders blank, black, or otherwise invalid, remake it with another image tool before transcription.
- Use the upright working copy for all transcription, layout, and correction checks. Do not rely on the chat preview or memory of the original orientation.
- Never overwrite the original source image.
- Tool: `python3 scripts/visual_note_size.py orient <photo> --out <work>/upright.png --clockwise 90` (0, 90, 180 or 270; EXIF orientation is applied first). It prints the new pixel size and refuses a blank result.

### 1. Build a Source Specification

Record internally:

- every exact string, punctuation mark, number, Latin letter, and symbol;
- title, sections, diagrams, arrows, braces, icons, speech bubbles, and visual metaphor;
- relative positions, reading order, hierarchy, and whitespace;
- each character's location, direction, body angle, visible face angle, pose, gesture, clothing, and props.

User corrections are source-spec corrections, not extra style restrictions. Fold them back into the canonical transcription and composition notes, then continue to use the upright source as the placement authority.

Do not silently guess ambiguous handwriting. Ask only for the uncertain strings. User corrections become canonical.

### 2. Ask the Character Question When Needed

If a person appears in the source, ask whether to:

1. keep the original drawn character;
2. replace it with a character defined in the selected Style Profile;
3. create another Q-version character from a supplied reference.

Preserve the source direction, pose, gesture, props, and visible face angle. Allow only small shifts needed to prevent overlap. If no person appears, do not add one unless explicitly requested.

### 3. Resolve the Style Profile

- Use the profile precedence defined in `SKILL.md`.
- Read the profile before choosing reference images or writing the generation prompt.
- If optional asset paths do not exist, continue from the textual profile; do not fail and do not recreate another user's directory structure.
- If the user requests a different personal style, use or create a new profile based on `style-profile-template.yaml` rather than editing generic workflow files.

### 4. Select Reference Images

Use two to four references only when available and useful. Select by a named property such as palette, title treatment, diagram density, character angle, road/mountain rendering, or background paper tone.

When the selected profile points to a portfolio, inspect it before generation when available:

- the configured `visual_note_references` route from the selected Style Profile;
- the configured `obsidian_portfolio` route when accessible;
- same-series or nearby-numbered works first, then style matches named in `reference_guidance`.

Assign each image exactly one role:

- source image: content and composition authority;
- style reference: rendering only;
- character reference: identity only;
- motif reference: one named structural motif only.

### 5. Generate and Iterate

- Generate an upright 16:9 image at the highest native resolution available, through the route in `SKILL.md`〈Agent Execution Notes〉. Measure the native output with `python3 scripts/visual_note_size.py check` before judging it.
- Preserve source text and composition; allow only small spacing adjustments.
- Inspect the first result against the upright source, not only against the user's latest text description or a previous generated version.
- Correct one issue at a time. Each correction must restate the relevant source placement, symbol direction, arrow/tail relationship, or character prop from the upright source.
- After every edit, re-check the entire image against the upright source and selected profile for regressions.
- For style-only corrections such as background tone, paper warmth, shadow cleanup, or subtle palette matching, prefer local image adjustment/compositing on the approved image when it preserves text and layout better than regenerating the whole note.

### 6. Produce the Final Deliverable

The final image must be:

- exactly 16:9;
- at least 2560 × 1440 pixels;
- PNG unless the user requests another format;
- free of watermarks and unintended borders;
- visually checked after any required upscaling.

Inspect pixel dimensions with `python3 scripts/visual_note_size.py check` for every generated, edited, upscaled, and saved candidate that might be shown or handed off. Do not infer resolution from display size, filename, or "high quality" wording.

When the native output is not exactly 16:9 or is smaller than 2560 × 1440:

1. Not 16:9: regenerate once, restating the 16:9 landscape requirement.
2. Still not 16:9, or 16:9 but small: run `python3 scripts/visual_note_size.py fit <native> --out <final>.png`. It extends the paper background on the short side to the smallest exact 16:9 canvas (source pixels untouched), then upscales uniformly with Lanczos to at least 2560 × 1440.
3. Never stretch to 2560 × 1440, never centre-crop, and never cut content to reach 16:9. A cropping helper such as `codex_image.py --size` is not allowed here.
4. If `fit` warns that the border colour is uneven, view the result; regenerate or ask the user when the padded seam is visible.
5. Run `check` on the final file; only `PASS` meets the contract.

### Default Output Location

Save the upright working copy, intermediate generations and the final PNG under the project's `100_Todo/projects/<task-name>/` unless the user names another destination. Do not leave them only in an agent sandbox or an image tool's default folder.

### 7. Portfolio Handoff

- Iterate until the user explicitly confirms the image is correct.
- Only after confirmation, ask whether to save it as a future style reference.
- If yes, confirm the filename and destination.
- Do not overwrite an existing work without explicit approval.
- Verify the saved file exists and meets the output contract.

## Further Questions

Ask only when one of these affects the result materially:

- ambiguous handwriting;
- unclear rotation direction;
- a character is present and identity choice is required;
- conflicting placement instructions;
- the user requests a non-default style but has not supplied or selected a profile;
- the destination or overwrite decision is unresolved after final approval.

Do not ask again for details already visible in the source or already specified by the user.
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_REFERENCES_WORKFLOW_CONTRACT_MD_43267AFB66

# visual-note-generator/scripts/visual_note_size.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/scripts/visual_note_size.py" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SCRIPTS_VISUAL_NOTE_SIZE_PY_0C064BA601'
#!/usr/bin/env python3
"""visual-note-generator 的尺寸與方向工具：量實際像素，不靠看。

  check  <圖>                    剛好 16:9（寬×9 = 高×16）且至少 2560×1440 才 PASS
  fit    <圖> --out <新檔.png>   補成 16:9 再放大：不拉伸、不裁切
  orient <圖> --out <新檔.png> [--clockwise 90|180|270]
                                 先把 EXIF 方向寫進像素，再順時針轉；輸出不帶 EXIF 方向

fit 的做法（交付前的最後手段；先照 SKILL.md 重生一次）：
  1. 已是 16:9 且夠大 → 只轉存 PNG。
  2. 不是 16:9 → 以原圖置中，四周用原圖最外圈的中位數顏色（紙張底色）補到最小的 16k×9k 畫布；
     原圖像素一個都不動、不縮放、不裁切。
  3. 小於 2560×1440 → 整張等比 Lanczos 放大到 2560×1440（此時已是 16:9，等比＝不變形）。
  4. 最後用 check 的同一套規則驗收輸出檔。
邊緣顏色不一致（例如圖案碰到邊）時補邊會看得出接縫：腳本會警告，交付前要看圖確認。

check 先用檔頭讀尺寸；有 Pillow 時再完整解碼、套 EXIF 方向、擋單一顏色與截斷檔（沒有 Pillow 只驗檔頭並註明）；fit、orient 需要 Pillow
（沒有時改用三 Agent 共用的 python-tools-python 執行）。結束碼：0 通過、1 不通過、2 參數或讀檔錯誤。
"""
from __future__ import annotations

import argparse
import math
import shutil
import struct
import sys
from pathlib import Path

RATIO_W, RATIO_H = 16, 9
MIN_W, MIN_H = 2560, 1440
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _jpeg_size(data: bytes) -> tuple[int, int] | None:
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    return None


def read_size(path: Path) -> tuple[int, int]:
    """實際像素尺寸（不套 EXIF 旋轉）。PNG、JPEG 讀檔頭，其他格式用 Pillow。"""
    data = path.read_bytes()
    if data.startswith(PNG_SIGNATURE) and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        size = _jpeg_size(data)
        if size:
            return size
    try:
        from PIL import Image
    except ImportError as error:
        raise ValueError("不是 PNG／JPEG，且這個 Python 沒有 Pillow；改用 python-tools-python 執行") from error
    with Image.open(path) as image:
        return image.size


def is_single_color(image) -> bool:
    """每個通道的最小值＝最大值（含 alpha；16-bit 灰階不先轉 8-bit，調色盤先展開）。"""
    if image.mode in ("P", "PA"):
        image = image.convert("RGBA")
    extrema = image.getextrema()
    if extrema and isinstance(extrema[0], tuple):
        return all(lo == hi for lo, hi in extrema)
    return extrema[0] == extrema[1]


def decode_check(path: Path) -> tuple[tuple[int, int] | None, list[str]]:
    """完整解碼並套 EXIF 方向：回傳（實際顯示尺寸, 問題）。沒有 Pillow 時回傳 (None, [])。"""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return None, []
    try:
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened)
            image.load()
    except Exception as error:  # 截斷、損毀、偽造檔頭
        return None, [f"檔案無法完整解碼（{type(error).__name__}）：截斷或損毀"]
    problems = []
    if is_single_color(image):
        problems.append("整張圖是單一顏色（空白或全黑）")
    return image.size, problems


def check_size(width: int, height: int, min_w: int = MIN_W, min_h: int = MIN_H) -> list[str]:
    problems = []
    if width * RATIO_H != height * RATIO_W:
        problems.append(f"不是剛好 16:9（{width}×{height}，寬×9={width * RATIO_H}、高×16={height * RATIO_W}）")
    if width < min_w or height < min_h:
        problems.append(f"小於 {min_w}×{min_h}（{width}×{height}）")
    return problems


def padded_canvas(width: int, height: int) -> tuple[int, int]:
    """能完整裝下原圖的最小 16k×9k 畫布。"""
    k = max(math.ceil(width / RATIO_W), math.ceil(height / RATIO_H))
    return RATIO_W * k, RATIO_H * k


def border_color(image, ring: int = 2) -> tuple[tuple[int, int, int], float]:
    """最外圈像素的中位數顏色，以及和它相近（每色差 ≤ 24）的比例。"""
    rgb = image.convert("RGB")
    w, h = rgb.size
    ring = max(1, min(ring, w // 2, h // 2))
    pixels = []
    for box in ((0, 0, w, ring), (0, h - ring, w, h), (0, ring, ring, h - ring), (w - ring, ring, w, h - ring)):
        if box[2] > box[0] and box[3] > box[1]:
            data = rgb.crop(box).tobytes()
            pixels.extend(zip(data[0::3], data[1::3], data[2::3]))
    channels = list(zip(*pixels))
    median = tuple(sorted(c)[len(c) // 2] for c in channels)
    close = sum(1 for p in pixels if all(abs(p[i] - median[i]) <= 24 for i in range(3)))
    return median, close / len(pixels)


def _require_pillow():
    try:
        from PIL import Image, ImageOps  # noqa: F401
    except ImportError:
        print("這個 Python 沒有 Pillow；改用 python-tools-python 執行這支腳本。", file=sys.stderr)
        raise SystemExit(2)
    from PIL import Image, ImageOps
    return Image, ImageOps


def cmd_check(args) -> int:
    worst = 0
    for path in args.images:
        try:
            width, height = read_size(path)
        except (OSError, ValueError) as error:
            print(f"ERROR {path}: {error}")
            worst = max(worst, 2)
            continue
        shown, decode_problems = decode_check(path)
        if shown is not None and shown != (width, height):
            print(f"注意：{path.name} 帶 EXIF 方向，顯示尺寸 {shown[0]}×{shown[1]}（檔頭 {width}×{height}），以顯示尺寸驗收")
            width, height = shown
        problems = check_size(width, height, args.min_width, args.min_height) + decode_problems
        if problems:
            print(f"FAIL {path.name} {width}×{height}：" + "；".join(problems))
            worst = max(worst, 1)
        else:
            note = "" if shown is not None else "（沒有 Pillow：只驗檔頭，未解碼）"
            print(f"PASS {path.name} {width}×{height}（16:9，≥ {args.min_width}×{args.min_height}）{note}")
    return worst


def cmd_fit(args) -> int:
    Image, _ = _require_pillow()
    src, out = args.image, args.out
    if out.resolve() == src.resolve():
        print("輸出不能覆寫原檔；另存新檔。", file=sys.stderr)
        return 2
    with Image.open(src) as opened:
        image = opened.convert("RGBA") if opened.mode in ("RGBA", "LA", "P") else opened.convert("RGB")
    width, height = image.size
    steps = []
    if width * RATIO_H != height * RATIO_W:
        canvas_w, canvas_h = padded_canvas(width, height)
        if args.background == "auto":
            color, uniform = border_color(image)
            steps.append(f"補邊色＝原圖最外圈中位數 #{color[0]:02x}{color[1]:02x}{color[2]:02x}（{uniform:.0%} 的邊緣像素和它相近）")
            if uniform < 0.8:
                steps.append("警告：邊緣顏色不一致，補邊可能看得出接縫；交付前要看圖，必要時回頭重生")
        else:
            hexcode = args.background.lstrip("#")
            color = tuple(int(hexcode[i:i + 2], 16) for i in (0, 2, 4))
            steps.append(f"補邊色＝指定的 #{hexcode}")
        fill = color + ((255,) if image.mode == "RGBA" else ())
        canvas = Image.new(image.mode, (canvas_w, canvas_h), fill)
        left, top = (canvas_w - width) // 2, (canvas_h - height) // 2
        canvas.paste(image, (left, top))
        steps.append(f"補成 16:9：{width}×{height} 置中放在 {canvas_w}×{canvas_h}（左右各約 {left}px、上下各約 {top}px），原圖不縮放、不裁切")
        image, width, height = canvas, canvas_w, canvas_h
    if width < args.min_width or height < args.min_height:
        image = image.resize((args.min_width, args.min_height), Image.LANCZOS)
        steps.append(f"等比 Lanczos 放大：{width}×{height} → {args.min_width}×{args.min_height}")
        width, height = args.min_width, args.min_height
    out.parent.mkdir(parents=True, exist_ok=True)
    if not steps and src.suffix.lower() == ".png":
        shutil.copyfile(src, out)
        steps.append("原圖已是 16:9 且夠大，直接另存")
    else:
        if not steps:
            steps.append("原圖已是 16:9 且夠大，轉存成 PNG")
        image.save(out, "PNG")
    for step in steps:
        print(step)
    final_w, final_h = read_size(out)
    problems = check_size(final_w, final_h, args.min_width, args.min_height)
    print(("PASS" if not problems else "FAIL") + f" {out.name} {final_w}×{final_h}" + ("" if not problems else "：" + "；".join(problems)))
    return 0 if not problems else 1


def cmd_orient(args) -> int:
    Image, ImageOps = _require_pillow()
    src, out = args.image, args.out
    if out.resolve() == src.resolve():
        print("輸出不能覆寫原稿；另存工作複本。", file=sys.stderr)
        return 2
    with Image.open(src) as opened:
        raw_size = opened.size
        exif_orientation = opened.getexif().get(0x0112, 1)
        image = ImageOps.exif_transpose(opened)
        image.load()
    turns = {0: None, 90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}
    if turns[args.clockwise] is not None:
        image = image.transpose(turns[args.clockwise])
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, "PNG")
    print(f"原始像素 {raw_size[0]}×{raw_size[1]}，EXIF 方向 {exif_orientation}；已寫進像素並順時針轉 {args.clockwise}°")
    print(f"工作複本 {out.name}：{image.size[0]}×{image.size[1]}（不帶 EXIF 方向）")
    if is_single_color(image):
        print("警告：工作複本是單一顏色（空白或全黑），不能拿來轉寫；換工具重做")
        return 1
    print("下一步：打開工作複本確認文字是正的，再開始轉寫")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="visual-note-generator：16:9 與最小尺寸驗收、補邊放大、方向校正")
    sub = parser.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check", help="驗收：剛好 16:9 且至少 2560×1440")
    check.add_argument("images", nargs="+", type=Path)
    fit = sub.add_parser("fit", help="補成 16:9 再等比放大，不拉伸、不裁切")
    fit.add_argument("image", type=Path)
    fit.add_argument("--out", type=Path, required=True)
    fit.add_argument("--background", default="auto", help="補邊顏色：auto（原圖最外圈中位數）或 #RRGGBB")
    orient = sub.add_parser("orient", help="方向校正：EXIF 寫進像素後順時針旋轉")
    orient.add_argument("image", type=Path)
    orient.add_argument("--out", type=Path, required=True)
    orient.add_argument("--clockwise", type=int, choices=(0, 90, 180, 270), default=0)
    for p in (check, fit):
        p.add_argument("--min-width", type=int, default=MIN_W)
        p.add_argument("--min-height", type=int, default=MIN_H)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "fit" and args.background != "auto":
        code = args.background.lstrip("#")
        if len(code) != 6 or any(c not in "0123456789abcdefABCDEF" for c in code):
            print("--background 要是 auto 或 #RRGGBB", file=sys.stderr)
            return 2
    for path in ([args.image] if hasattr(args, "image") else args.images):
        if not path.is_file():
            print(f"找不到圖檔：{path}", file=sys.stderr)
            return 2
    return {"check": cmd_check, "fit": cmd_fit, "orient": cmd_orient}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_SCRIPTS_VISUAL_NOTE_SIZE_PY_0C064BA601

# visual-note-generator/tests/test_visual_note_size.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/visual-note-generator/tests/test_visual_note_size.py")"
cat > "{{SYNC_ROOT}}/skills/visual-note-generator/tests/test_visual_note_size.py" <<'AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_TESTS_TEST_VISUAL_NOTE_SIZE_PY_BD08CE549F'
"""visual_note_size.py 測試：16:9＋最小尺寸驗收、補邊放大不拉伸不裁切、方向校正。

執行：python3 -m unittest discover -s tests（在 visual-note-generator 資料夾裡；fit／orient 需要 Pillow）
"""
from __future__ import annotations

import io
import shutil
import struct
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import visual_note_size as vns  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


def png_header(path: Path, width: int, height: int) -> None:
    """只有檔頭的假 PNG：check 只讀檔頭，夠用。"""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    chunk = struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + struct.pack(">I", zlib.crc32(b"IHDR" + ihdr))
    path.write_bytes(vns.PNG_SIGNATURE + chunk)


def real_png(path: Path, width: int, height: int) -> None:
    """有內容的真 PNG（左半白、右半灰階漸層），check 會完整解碼。"""
    image = Image.new("L", (width, height), 255)
    image.paste(100, (width // 2, 0, width, height))
    image.save(path, "PNG")


def run(*argv: str) -> tuple[int, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = vns.main(list(argv))
    return code, buffer.getvalue()


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_exact_16_9_and_minimum_size(self):
        cases = {(2560, 1440): 0, (3840, 2160): 0, (1024, 576): 1, (1536, 1024): 1, (1344, 768): 1, (2561, 1440): 1}
        for (w, h), expected in cases.items():
            path = self.tmp / f"{w}x{h}.png"
            real_png(path, w, h)
            code, out = run("check", str(path))
            self.assertEqual(code, expected, out)
        self.assertIn("小於 2560×1440", run("check", str(self.tmp / "1024x576.png"))[1])
        self.assertIn("不是剛好 16:9", run("check", str(self.tmp / "1344x768.png"))[1])

    def test_truncated_fake_header_and_blank_images_fail(self):
        fake = self.tmp / "fake.png"
        png_header(fake, 2560, 1440)
        code, out = run("check", str(fake))
        self.assertEqual(code, 1, out)
        self.assertIn("無法完整解碼", out)
        good = self.tmp / "good.png"
        real_png(good, 2560, 1440)
        cut = self.tmp / "cut.png"
        cut.write_bytes(good.read_bytes()[:3000])
        self.assertEqual(run("check", str(cut))[0], 1)
        blank = self.tmp / "blank.png"
        Image.new("RGB", (2560, 1440), (0, 0, 0)).save(blank)
        code, out = run("check", str(blank))
        self.assertEqual(code, 1, out)
        self.assertIn("單一顏色", out)

    def test_16bit_gray_and_alpha_are_not_misjudged_as_single_color(self):
        gray = Image.new("I;16", (2560, 1440), 1000)
        gray.paste(60000, (0, 0, 1280, 1440))
        p16 = self.tmp / "g16.png"
        gray.save(p16)
        self.assertEqual(run("check", str(p16))[0], 0)
        rgba = Image.new("RGBA", (2560, 1440), (10, 20, 30, 255))
        rgba.putpixel((5, 5), (10, 20, 30, 0))
        pa = self.tmp / "alpha.png"
        rgba.save(pa)
        self.assertEqual(run("check", str(pa))[0], 0)
        flat = self.tmp / "flat16.png"
        Image.new("I;16", (2560, 1440), 40000).save(flat)
        self.assertEqual(run("check", str(flat))[0], 1)

    def test_exif_orientation_is_applied_before_checking(self):
        path = self.tmp / "rot.jpg"
        image = Image.new("L", (2560, 1440), 255)
        image.paste(90, (0, 0, 1280, 1440))
        exif = Image.Exif()
        exif[0x0112] = 6
        image.save(path, "JPEG", exif=exif)
        code, out = run("check", str(path))
        self.assertEqual(code, 1, out)
        self.assertIn("EXIF 方向", out)

    def test_custom_minimum(self):
        path = self.tmp / "small.png"
        real_png(path, 1920, 1080)
        self.assertEqual(run("check", str(path), "--min-width", "1920", "--min-height", "1080")[0], 0)

    def test_padded_canvas_is_smallest_16_9_that_holds_the_image(self):
        self.assertEqual(vns.padded_canvas(1536, 1024), (1824, 1026))
        self.assertEqual(vns.padded_canvas(1024, 1536), (2736, 1539))
        self.assertEqual(vns.padded_canvas(2560, 1440), (2560, 1440))

    def test_missing_file_is_usage_error(self):
        self.assertEqual(run("check", str(self.tmp / "none.png"))[0], 2)


@unittest.skipIf(Image is None, "這個 Python 沒有 Pillow（改用 python-tools-python）")
class FitAndOrientTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def make(self, name: str, size: tuple[int, int], paper=(250, 244, 230)) -> Path:
        image = Image.new("RGB", size, paper)
        w, h = size
        for x in range(w // 4, 3 * w // 4):           # 一條橫線當成「內容」
            for y in range(h // 2 - 2, h // 2 + 3):
                image.putpixel((x, y), (20, 20, 20))
        path = self.tmp / name
        image.save(path)
        return path

    def test_non_16_9_is_padded_then_upscaled_without_crop_or_stretch(self):
        src = self.make("native.png", (1536, 1024))
        out = self.tmp / "final.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("補成 16:9", log)
        self.assertIn("等比 Lanczos 放大", log)
        with Image.open(out) as result:
            self.assertEqual(result.size, (2560, 1440))
            scale = 2560 / 1824
            # 原圖的內容寬度等比保留：橫線長度 = 768 × scale（允許 Lanczos 邊緣 2px 誤差）
            row = [result.getpixel((x, 720))[0] for x in range(2560)]
            dark = [x for x, v in enumerate(row) if v < 128]
            self.assertAlmostEqual(dark[-1] - dark[0] + 1, 768 * scale, delta=3)
            # 補上的邊是紙色，不是黑邊
            self.assertGreater(result.getpixel((5, 720))[0], 240)
        self.assertEqual(vns.check_size(2560, 1440), [])

    def test_small_16_9_is_only_upscaled(self):
        src = self.make("small.png", (1024, 576))
        out = self.tmp / "big.png"
        code, log = run("fit", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertNotIn("補成 16:9", log)
        self.assertEqual(vns.read_size(out), (2560, 1440))

    def test_large_portrait_is_padded_and_not_downscaled(self):
        src = self.make("tall.png", (2000, 3000))
        out = self.tmp / "wide.png"
        self.assertEqual(run("fit", str(src), "--out", str(out))[0], 0)
        width, height = vns.read_size(out)
        self.assertEqual((width * 9, height), (height * 16, 3006))

    def test_uneven_border_warns(self):
        image = Image.new("RGB", (1200, 1000), (255, 255, 255))
        for x in range(1200):
            for y in range(0, 1000, 2):
                image.putpixel((x, y), (0, 0, 0) if (x // 3) % 2 else (255, 0, 0))
        src = self.tmp / "busy.png"
        image.save(src)
        code, log = run("fit", str(src), "--out", str(self.tmp / "busy_fit.png"))
        self.assertEqual(code, 0)
        self.assertIn("警告：邊緣顏色不一致", log)

    def test_fit_refuses_to_overwrite_source(self):
        src = self.make("same.png", (1000, 1000))
        self.assertEqual(run("fit", str(src), "--out", str(src))[0], 2)

    def test_orient_bakes_exif_and_rotates_pixels(self):
        image = Image.new("RGB", (400, 200), (255, 255, 255))
        image.putpixel((0, 0), (255, 0, 0))
        exif = Image.Exif()
        exif[0x0112] = 6  # 檢視時要順時針轉 90°
        src = self.tmp / "photo.jpg"
        image.save(src, exif=exif.tobytes(), quality=95)
        out = self.tmp / "upright.png"
        code, log = run("orient", str(src), "--out", str(out))
        self.assertEqual(code, 0, log)
        self.assertIn("EXIF 方向 6", log)
        with Image.open(out) as result:
            self.assertEqual(result.size, (200, 400))
            self.assertNotIn(0x0112, result.getexif())
        out2 = self.tmp / "turned.png"
        self.assertEqual(run("orient", str(out), "--out", str(out2), "--clockwise", "90")[0], 0)
        self.assertEqual(vns.read_size(out2), (400, 200))

    def test_orient_flags_blank_result(self):
        src = self.tmp / "blank.png"
        Image.new("RGB", (100, 50), (0, 0, 0)).save(src)
        code, log = run("orient", str(src), "--out", str(self.tmp / "blank_up.png"))
        self.assertEqual(code, 1)
        self.assertIn("單一顏色", log)


class DocumentationTests(unittest.TestCase):
    def test_docs_point_to_the_script_and_ask_before_switching_engines(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        contract = (SKILL / "references" / "workflow-contract.md").read_text(encoding="utf-8")
        self.assertIn("scripts/visual_note_size.py", skill)
        self.assertIn("codex_image.py", skill)
        self.assertIn("qwenedit", skill)
        self.assertIn("visual_note_size.py fit", contract)
        self.assertNotIn("Lanczos-upscaled version without changing composition or aspect ratio", contract)

    def test_profile_guide_matches_personal_profile_location(self):
        guide = (SKILL / "references" / "style-profile-guide.md").read_text(encoding="utf-8")
        self.assertNotIn("to a new YAML file in this `references/` directory", guide)
        profile = (SKILL / "references" / "default-style-profile.yaml").read_text(encoding="utf-8")
        self.assertNotIn("{{ASSISTANT_ROOT}}", profile)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_VISUAL_NOTE_GENERATOR_TESTS_TEST_VISUAL_NOTE_SIZE_PY_BD08CE549F

test -f "{{SYNC_ROOT}}/skills/visual-note-generator/SKILL.md" && echo "visual-note-generator installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 驗證

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" \
  "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator"

test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/SKILL.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/agents/openai.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/default-style-profile.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/generation-guardrails.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/style-profile-guide.md"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/style-profile-template.yaml"
test -f "${CODEX_HOME:-$HOME/.codex}/skills/visual-note-generator/references/workflow-contract.md"
```

更新全域 Skill 後，對 Codex、Claude、AntiGravity 分別開新對話或重載原生入口，讓 metadata 重新載入。
