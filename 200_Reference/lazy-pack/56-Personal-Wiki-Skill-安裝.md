# 56-Personal Wiki Skill 安裝

> 2026-10-17 建立。依外部教材描述的「個人 Wiki」能力，以自己的話重寫成三 Agent 共用的 `personal-wiki`；
> 預設放進使用者的 Obsidian vault，預覽腳本自行撰寫、不含任何第三方品牌，另外支援只輸出公開條目的版本。

## 這個 Item 解決什麼

想讓 Agent 更了解「你是誰、為什麼這樣選」，又希望內容攤開來自己看得到、改得動。

本 Item 安裝 `personal-wiki`：把 2～3 份個人素材（文章、貼文、逐字稿、筆記、日記）整理成第三人稱的 Markdown 百科，每篇標明 `public` 或 `private`，公開條目附行內引用，並產生離線可開的本機預覽。分工：**Agent 負責讀、分類、連結與維護；你決定收什麼、什麼能公開、哪些判斷代表自己。**

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 讓 AI 學你的寫作語氣 | Item 44 `personal-style-loop` |
| 整理研究資料或外部知識 | Item 05 `secondbrain-research-digest` |
| 給 Agent 的協作偏好與長期記憶 | Item 09 助手資料層 |
| 部署成公開網站 | 不在本 skill；要另外同意並走部署流程 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3（預覽腳本只用標準函式庫）。
- 選配但推薦：Obsidian vault（Item 04／05），Wiki 放在 vault 裡 `[[連結]]` 直接能用。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

1. 對 Agent 說「幫我做個人 Wiki」。它應該先問三件事：哪 2～3 份素材、Wiki 放哪裡、每份素材是否公開。
2. 它先交「盤點報告」（素材、分類、建議的第一批條目、排除與待確認），**你確認前不寫任何條目**。
3. 確認後它建立 `INDEX.md`、`_sources.md`、`_pending.md`、`entries/`，再產生預覽：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" "<Wiki 根目錄>"
   python3 "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" "<Wiki 根目錄>" --public-only
   ```

## 驗證

- 混合或不確定來源的條目是 `private`；沒有任何條目被自動改成 `public`。
- 公開條目的關鍵日期、數字、引文與決定都有行內引用。
- `preview.html` 頂端標明含私人條目；`preview-public.html` 只含公開條目，連到私人條目的連結變成純文字。
- `--public-only` 遇到下列任一情況會拒絕產生（結束碼 1）：沒有 `_sources.md`、公開條目沒寫 `source_ids`、引用了沒登錄的 ID、引用的來源「已公開？」欄不是單純的「是」。

## 踩坑修正

- **`_sources.md` 欄位順序要照「ID｜位置｜已公開？｜公開網址」**，第三欄只有單純的「是」才算公開，「否（日記）」或空白都算私人。
- **`preview.html` 不能上傳**：它包含私人條目。要分享只用 `--public-only` 的版本，而且上傳前仍要逐篇看過。
- **Wiki 放在 Obsidian vault 時，改既有條目前先備份**。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`personal-wiki`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- personal-wiki ----
mkdir -p "{{SYNC_ROOT}}/skills/personal-wiki"
# personal-wiki/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md" <<'AGENT_LAZYPACK_PERSONAL_WIKI_SKILL_MD_0E95F5A366'
---
name: personal-wiki
description: "觸發：做個人 Wiki、把素材整理成百科、更新／健檢 Wiki、讓 AI 更認識我。輸出第三人稱條目與本機預覽。"
metadata:
  short-description: 把個人素材整理成有公開／私人標記的第三人稱 Wiki
  version: "0.1.1"
  last-updated: "2026-12-02"
---

# 個人 Wiki（personal-wiki）

把散在文章、貼文、逐字稿、筆記與日記裡的自己，整理成一座看得見、改得動、帶得走的 Markdown 百科。

分工只有一條：**Agent 負責讀、分類、交叉連結與維護；使用者決定收什麼、什麼能公開、哪些判斷代表自己。**

第一次只做一個小版本：2～3 份素材、3～6 篇條目。先能用，再擴大；不要第一次就掃整顆硬碟或整個雲端硬碟。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 何時使用

- 想讓 Agent 更了解「我是誰、為什麼這樣選」，又希望內容攤開來自己看得到、改得動。
- 手上有幾篇代表性的文章、訪談逐字稿或筆記，想整理成條目並互相連結。
- 已經有 Wiki，要收進新素材、問問題、例行維護或健檢。

## 何時不要用

- 要 Agent 學你的寫作語氣：用 `personal-style-loop`。
- 整理研究資料或外部知識：用 `secondbrain-research-digest` 或筆記庫流程。
- 要給 Agent 的協作偏好或長期記憶：寫進助手資料層（`arry-assistant` 的 `MEMORY.md` 與記憶分層），Wiki 不取代它。
- 要把 Wiki 部署成公開網站：本 skill 只產生本機檔案，部署交給部署流程，而且要使用者另外同意。

## 必要輸入

- **2～3 份素材**：檔案或資料夾位置、貼上的內容，已公開的附上公開網址。只讀使用者明確指定的位置。
- **Wiki 放哪裡**：有 Obsidian vault 時推薦放在 vault 裡的 `個人Wiki/`，`[[連結]]` 直接能用；沒有 vault 就放目前專案的 `200_Reference/personal-wiki/`。先問，不要自己決定。
- **每份素材是否公開**：一般人不用登入就讀得到才算公開。會員或付費內容、私人社群、Email、私訊、會議紀錄、日記一律算未公開。

## 檔案結構

```text
<Wiki 根目錄>/
├── INDEX.md              # 入口：依分類列出標題、公開與否、一句話摘要
├── _sources.md           # 來源登錄（ID｜位置｜已公開？｜公開網址），永遠視為私人
├── _pending.md           # 等使用者裁決的事：新條目、改寫、改公開、矛盾
├── entries/<分類>/<條目>.md
├── preview.html          # 本機預覽，含私人條目，不能上傳
└── preview-public.html   # 選配：只含公開條目
```

分類從素材裡長出來，不要先複製一整套龐大的目錄。

## 使用方式

| 使用者說 | 做什麼 |
| :-- | :-- |
| 建立個人 Wiki | 問素材與位置 → 交盤點報告 → 等確認 → 才寫入 |
| 把這些新素材收進 Wiki | 先交增量盤點（會新增或更新哪些條目），確認後才寫 |
| 用 Wiki 回答某個問題 | 只讀 `INDEX.md` 與相關條目；資料不夠就說不知道，不去翻原始私人素材補猜 |
| 例行維護 | 依〈維護分級〉處理，需要確認的列進 `_pending.md` |
| Wiki 健檢 | 只產出檢查報告，見 `references/entry-format.md`〈健檢清單〉 |
| Wiki 狀態 | 回報條目數、公開／私人、分類分布、有行內引用的公開條目數、孤兒與斷鏈、待確認數、最近一次預覽（`preview.html` 的修改時間，沒有就寫「尚未產生」），附檔名與數字；最後給 1～3 個建議下一步（例如先清 `_pending.md`、補哪類素材、重建預覽） |
| 打開 Wiki | 重建預覽並用本機瀏覽器打開 |

## 第一次建立

1. **先問**：要拿哪 2～3 份素材、Wiki 放哪裡、每份是否公開。使用者只說「資料都在某個硬碟」時，請他縮小到 2～3 份代表作，不要自己全碟掃描。
2. **先交盤點報告，不寫條目**：在對話裡列出每份素材（ID、名稱、是否公開、公開網址、建議用途、預設公開與否）、看到的分類與判斷依據、建議的第一批條目（每篇用哪些來源、為什麼值得獨立成篇），以及排除或待確認的內容（重複、臨時公告、資料不足、牽涉第三人隱私）。素材互相矛盾時列進待確認，不要自己挑一個版本。
3. **收到確認才寫**：建立上面的結構與條目，再跑預覽。

## 公開與私人

| 情況 | `visibility` |
| :-- | :-- |
| 條目的實質內容全部來自使用者已公開、一般人可直接讀到的來源，且關鍵主張有公開網址 | `public` |
| 任何實質內容來自日記、私訊、Email、內部文件、會員或付費內容、私人社群，或沒有公開網址的來源 | `private` |
| 同一篇混用兩種來源 | `private` |

- 題材敏感不代表不能公開；題材普通也不代表能公開。看的是**來源**是否已公開。
- **絕不自動把 `private` 改成 `public`**。想公開混合來源的條目，另寫一版只引用公開來源的內容，列出刪改差異，逐篇等使用者確認。
- 私人來源只在 frontmatter 用 `_sources.md` 的 ID 指向，不在正文寫出本機路徑，也不捏造網址。

條目格式、第三人稱百科體、行內引用與健檢清單見 `references/entry-format.md`。

## 維護分級

| 可以直接做，做完列一行 | 一定先列進 `_pending.md` 等確認 |
| :-- | :-- |
| 修斷掉或漏掉的 `[[連結]]` | 新增、合併、拆分、刪除或改名條目 |
| 重建 `INDEX.md` 與預覽檔 | 改寫既有條目的論點、因果、人物評價或人生敘事 |
| 為公開條目補上已確認的公開網址 | 把任何條目改成 `public` |
| 修錯字、日期格式、frontmatter 欄位順序 | 使用私人素材，或寫到家人、同事、客戶等在世第三人 |
| | 新來源和舊條目互相矛盾 |

「可以直接做」只在使用者第一次設定時同意過才自動執行，否則全部先回報再寫。Wiki 放在 Obsidian vault 時，改既有檔案前先備份（全域規則的 B 級）。每次只收能讓條目多一個面向的內容；重複觀點、只有互動數字或臨時公告不要硬塞。

## 預覽

條目寫好後執行：

```bash
python3 scripts/build_preview.py "<Wiki 根目錄>"                 # preview.html，含私人條目
python3 scripts/build_preview.py "<Wiki 根目錄>" --public-only   # preview-public.html，只含公開條目
```

單一檔案、離線可開、深淺色都能看，沒有任何第三方品牌。完整預覽頂端會標明含私人條目。公開版把連到私人條目的連結換成「〔未公開條目〕」，而且遇到下列任一情況就拒絕產生：沒有 `_sources.md`；某篇公開條目沒寫 `source_ids`；引用了 `_sources.md` 沒登錄的 ID；引用的來源在「已公開？」欄不是單純的「是」（例如「否（日記）」「部分」或空白都算私人）。交付時說清楚哪個檔案不能上傳。

## 停止條件

- 素材少於 2 份，或使用者想用一句話描述自己代替素材：說明做不出可信的條目，請他補素材。
- 素材含他人個資、客戶資料或未公開的金額與合約：先去識別化（`deid`），或排除那部分。
- 要判斷某段話是不是使用者真正的立場：停下來問他，不替他宣告。
- 要把任何條目改成公開、對外分享或部署：逐篇等使用者確認。
- 原始素材只讀：不修改、不搬移、不改名、不刪除使用者提供的素材檔；需要整理素材本身時停下來，請使用者自己處理或另外明確同意。

## 驗收標準

- 一開始有問素材在哪、放哪裡、是否公開，且只讀了指定的素材；讀之前先記下每份素材檔的修改時間（或雜湊值），交付前用來比對。
- 原始素材沒有被修改、搬移或刪除（交付前比對素材檔的修改時間或雜湊值與開始時相同）。
- 先交盤點報告，收到確認後才寫條目。
- 每篇都有 `visibility`，混合或不確定的來源是 `private`。
- 條目是第三人稱百科體；公開條目的關鍵日期、數字、引文與決定都有行內引用。
- 私人內容沒有出現在公開條目、`INDEX.md` 的公開摘要或預覽公開版裡。
- `INDEX.md`、`_sources.md`、`_pending.md`、`preview.html` 都存在，預覽能在本機打開。
- 沒有部署、推送，也沒有把私人條目送到外部服務。

## 三 Agent 執行

- 共用步驟：同一套檔案結構與 `scripts/build_preview.py`，三個 Agent 讀寫的是同一個資料夾。
- Codex adapter：`$personal-wiki`；Wiki 放在 vault 時，確認沙盒的可寫路徑包含 vault。
- Claude adapter：`/personal-wiki` 或自然語言觸發；有內建瀏覽器時用它開預覽。
- AntiGravity adapter：自然語言觸發；用內建瀏覽器或系統瀏覽器開預覽。
- Fallback：不能跑 Python 時照樣寫 Markdown 條目，跳過預覽並在回報中寫明；Obsidian 本身就能閱讀這些條目。
- 驗證：三個 Agent 產生的條目都符合 `references/entry-format.md`，預覽檔數量與 `INDEX.md` 一致。
AGENT_LAZYPACK_PERSONAL_WIKI_SKILL_MD_0E95F5A366

# personal-wiki/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/agents/openai.yaml" <<'AGENT_LAZYPACK_PERSONAL_WIKI_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "個人 Wiki"
  short_description: "把 2～3 份個人素材整理成有公開／私人標記的第三人稱 Wiki"
  default_prompt: "Use $personal-wiki to turn two or three of my source materials into a small personal wiki with public/private labels and a local preview."
AGENT_LAZYPACK_PERSONAL_WIKI_AGENTS_OPENAI_YAML_DEB9755D27

# personal-wiki/references/entry-format.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/references/entry-format.md")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/references/entry-format.md" <<'AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_ENTRY_FORMAT_MD_1C9BEF808F'
# 條目格式與寫法

## Frontmatter

```markdown
---
title: 條目標題
type: decision        # 例如 person、project、decision、belief、habit、turning-point
visibility: public    # public 或 private，沒寫一律當 private
source_ids:
  - src-001
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# 條目標題

第一段直接說這件事在這個人的生活或工作裡扮演什麼角色。

## 依主題下的小標

依意義與因果整理，不照素材日期逐則抄。真正相關的概念用 [[其他條目]] 連起來。

[^label]: [讀得懂的來源名稱](https://example.com)；這個來源支持哪個關鍵事實。
```

`_sources.md` 用表格登錄來源，欄位依序是「ID｜位置或名稱｜已公開？｜公開網址」。預覽腳本只把第三欄寫成單純「是」（或 yes、public、公開）的來源當成公開，其他寫法一律當私人；ID 外面的反引號會自動去掉。`source_ids` 可以寫成 YAML 清單、`[src-001, src-002]` 或單一值。

## 第三人稱百科體

- 用姓名、稱謂或「他／她／對方」，不用「我」。
- 語氣中立、可查證：先寫事實，再寫有出處的本人說法，不替當事人揣測動機。
- 一句只放一個主張。用日期、選項和行動取代「傳奇」「顛覆」「深刻」「非常成功」這類空話。
- 依主題分段，不要預設寫成「三月發生什麼、四月發生什麼」。
- 每篇直接引用最多兩句，讓引文承擔情緒，正文維持百科語氣。
- 回答的是「這件事對這個人代表什麼」，不是介紹那個外部人事物的一般知識。
- 寫不出至少三句有意義的內容，就先放進 `_pending.md`，不要做空殼頁。

## 行內引用

公開條目在三種地方掛註腳：

1. 關鍵日期、金額、比例等硬資訊。
2. 第一手的直接引文。
3. 重大決定、轉折或因果主張。

通常每篇 1～4 條。同一來源在支持某段主張時掛一次就好，不要每句都掛，也不要只在 frontmatter 列一串來源，讓讀者看不出哪個來源撐哪句話。私人條目沒有公開網址時，只在 frontmatter 留 `source_ids`。

## 健檢清單

健檢只產出報告，分成「可以直接修」與「要你決定」兩區，套用前照〈維護分級〉處理。至少看：

- 第一人稱、宣傳口吻、空泛形容詞與流水帳結構。
- 公開條目有沒有混進私人來源 ID、本機路徑或未公開細節。
- 關鍵日期、數字、引文有沒有行內來源。
- 斷掉的 `[[連結]]`、沒有任何條目連進來的孤兒條目、重複或過長的條目。
- 同一件事在不同條目裡是否互相矛盾。
- 過期：條目內容和較新的素材或其他條目對不上，或 `updated` 日期、正文裡的「目前」「今年」等時間說法已經明顯過舊；列出檔名與對不上的較新來源，交給使用者決定要不要改寫。
- `INDEX.md` 有沒有漏列條目。

不要寫「內容品質良好」這種無法驗證的結論，一律附檔名與數量。
AGENT_LAZYPACK_PERSONAL_WIKI_REFERENCES_ENTRY_FORMAT_MD_1C9BEF808F

# personal-wiki/scripts/build_preview.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py")"
cat > "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py" <<'AGENT_LAZYPACK_PERSONAL_WIKI_SCRIPTS_BUILD_PREVIEW_PY_66737A9965'
#!/usr/bin/env python3
"""Build a single-file HTML preview of a personal wiki.

Reads <wiki>/entries/**/*.md (frontmatter: title, type, visibility, source_ids, updated),
renders a small Markdown subset (headings, paragraphs, lists, quotes, bold, italic, code,
links, [[wikilinks]], [^footnotes]) and writes one offline HTML file with an index by
category, a filter box and light/dark themes. No network, no third-party branding.

  build_preview.py <wiki-root>                 -> <wiki-root>/preview.html (public + private)
  build_preview.py <wiki-root> --public-only   -> <wiki-root>/preview-public.html (public only)

The full preview shows private entries and carries a banner saying so; never upload it.
The public-only file drops every entry whose visibility is not exactly "public" and
replaces links to dropped entries with a neutral placeholder. It refuses to build (exit 1)
when _sources.md is missing, or when any public entry has no source_ids, cites an ID that
_sources.md does not list, or cites an ID whose "public?" column is anything but a plain yes.
source_ids may be a YAML list, an inline [a, b] list, a single value or comma-separated.
Standard library only; Python 3.9 compatible.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import sys
from pathlib import Path

FRONT = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.S)
WIKI = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
FOOTREF = re.compile(r"\[\^([^\]]+)\]")
FOOTDEF = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$")


def parse_front(text: str) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        return {}, text
    meta: dict = {}
    key = None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+-\s+", line) and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line.split("-", 1)[1].strip().strip("\"'"))
            continue
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            key, value = key.strip(), value.strip().strip("\"'")
            meta[key] = value if value else []
    return meta, text[m.end():]


def slug(name: str) -> str:
    return "e-" + re.sub(r"[^\w一-鿿-]+", "-", name.strip().lower()).strip("-")


HIDDEN = "〔未公開條目〕"
HIDDEN_TARGETS: set = set()  # lower-cased stems and titles left out of a public-only build


def inline(text: str, known: dict, notes: dict) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", out)

    def wiki(m):
        target, label = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        anchor = known.get(target.lower())
        if anchor:
            return f'<a href="#{anchor}">{label}</a>'
        if target.lower() in HIDDEN_TARGETS:
            return f'<span class="dead">{HIDDEN}</span>'
        return f'<span class="dead" title="還沒有這個條目">{label}</span>'

    out = WIKI.sub(wiki, out)
    out = LINK.sub(lambda m: f'<a href="{m.group(2)}" rel="noopener">{m.group(1)}</a>', out)

    def ref(m):
        key = m.group(1)
        notes.setdefault(key, len(notes) + 1)
        return f'<sup class="fn">[{notes[key]}]</sup>'

    return FOOTREF.sub(ref, out)


def render(body: str, known: dict) -> str:
    notes: dict = {}
    defs: dict = {}
    lines = []
    for line in body.splitlines():
        m = FOOTDEF.match(line.strip())
        if m:
            defs[m.group(1)] = m.group(2)
        else:
            lines.append(line)
    parts, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            parts.append("<p>" + inline(" ".join(para), known, notes) + "</p>")
        if items:
            tag = "ol" if kind == "ol" else "ul"
            parts.append(f"<{tag}>" + "".join(f"<li>{inline(i, known, notes)}</li>" for i in items) + f"</{tag}>")
        para, items, kind = [], [], None

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush()
            continue
        h = re.match(r"^(#{1,4})\s+(.*)$", line)
        if h:
            flush()
            level = min(len(h.group(1)) + 1, 5)  # the entry title is the page h2
            if level == 2:
                continue  # skip the in-body H1; the card header already shows it
            parts.append(f"<h{level}>{inline(h.group(2), known, notes)}</h{level}>")
            continue
        li = re.match(r"^\s*(?:[-*]|(\d+)\.)\s+(.*)$", line)
        if li:
            new_kind = "ol" if li.group(1) else "ul"
            if para or (items and kind != new_kind):
                flush()
            kind = new_kind
            items.append(li.group(2))
            continue
        if line.startswith(">"):
            flush()
            parts.append("<blockquote>" + inline(line.lstrip("> "), known, notes) + "</blockquote>")
            continue
        para.append(line.strip())
    flush()
    if notes:
        ordered = sorted(notes.items(), key=lambda kv: kv[1])
        parts.append('<ol class="notes">' + "".join(
            f"<li>{inline(defs.get(k, '（來源未寫出）'), known, {})}</li>" for k, _ in ordered) + "</ol>")
    return "\n".join(parts)


PUBLIC_YES = re.compile(r"^(是|yes|y|public|公開|已公開)$", re.I)


def clean_id(value: str) -> str:
    return value.strip().strip("`*\"' ").lower()


def source_list(value) -> list:
    """Accept a YAML list, an inline [a, b] list, a single value or a comma list."""
    items = value if isinstance(value, list) else [value or ""]
    out = []
    for item in items:
        for part in re.split(r"[,，]", str(item).strip().strip("[]")):
            if clean_id(part):
                out.append(clean_id(part))
    return out


def source_registry(wiki: Path):
    """Map source ID -> True when the third column says plainly that it is public.

    Returns None when _sources.md does not exist. Anything other than a plain yes
    (for example "否（日記）", "partly", or an empty cell) counts as private.
    """
    f = wiki / "_sources.md"
    if not f.is_file():
        return None
    registry = {}
    for line in f.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^src-[\w-]+$", clean_id(cells[0])):
            continue
        registry[clean_id(cells[0])] = bool(PUBLIC_YES.match(clean_id(cells[2])))
    return registry


PAGE = """<!doctype html>
<!-- personal-wiki local preview -->
<html lang="zh-Hant" dir="ltr"><head><meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="initial-scale=1, width=device-width">
<title>{title}</title>
<style>
:root{{--bg:#f6f5f1;--card:#fff;--text:#23241f;--muted:#686961;--rule:rgba(0,0,0,.12);--accent:#1f6f78;--soft:rgba(31,111,120,.1);--priv:#8a4b1c;color-scheme:light}}
@media screen and (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#161714;--card:#1f201c;--text:#e8e7e1;--muted:#a3a39a;--rule:rgba(255,255,255,.13);--accent:#6cc3cb;--soft:rgba(108,195,203,.13);--priv:#e3a46d;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#161714;--card:#1f201c;--text:#e8e7e1;--muted:#a3a39a;--rule:rgba(255,255,255,.13);--accent:#6cc3cb;--soft:rgba(108,195,203,.13);--priv:#e3a46d;color-scheme:dark}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--text);font:16px/1.8 -apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}}
.layout{{display:grid;grid-template-columns:240px 1fr;gap:28px;max-width:1120px;margin:0 auto;padding:28px 16px 64px}}
nav{{position:sticky;top:16px;align-self:start;max-height:calc(100vh - 32px);overflow:auto;font-size:.9rem}}
nav h3{{font-size:.8rem;color:var(--muted);margin:16px 0 4px;letter-spacing:.04em}} nav a{{display:block;color:var(--text);text-decoration:none;padding:2px 0}}
nav a:hover{{color:var(--accent)}} input{{width:100%;font:inherit;padding:6px 10px;border:1px solid var(--rule);border-radius:8px;background:var(--card);color:var(--text)}}
.banner{{border:1px solid var(--priv);color:var(--priv);border-radius:10px;padding:8px 12px;margin-bottom:18px;font-size:.9rem}}
article{{margin-bottom:18px;padding:18px 20px;border:1px solid var(--rule);border-radius:14px;background:var(--card)}}
article h2{{margin:0 0 4px;font-size:1.25rem}} .meta{{color:var(--muted);font-size:.82rem;margin-bottom:10px}}
.tag{{display:inline-block;font-size:.75rem;border:1px solid currentColor;border-radius:999px;padding:0 8px;margin-right:6px}}
.tag.private{{color:var(--priv)}} .tag.public{{color:var(--accent)}}
a{{color:var(--accent)}} .dead{{color:var(--muted);text-decoration:underline dotted}} code{{background:var(--soft);padding:0 4px;border-radius:4px}}
blockquote{{margin:10px 0;padding:4px 14px;border:1px solid var(--rule);border-radius:10px;color:var(--muted)}}
.notes{{font-size:.84rem;color:var(--muted);border-top:1px solid var(--rule);padding-top:8px}} .fn{{color:var(--accent)}}
.theme{{position:fixed;top:12px;right:12px;width:34px;height:34px;border-radius:50%;border:1px solid var(--rule);background:var(--card);color:var(--text);cursor:pointer}}
footer{{color:var(--muted);font-size:.8rem;margin-top:24px}}
@media (max-width:760px){{.layout{{grid-template-columns:1fr}} nav{{position:static;max-height:none}} nav input{{width:calc(100% - 48px)}}}}
</style></head><body>
<button class="theme" type="button" data-theme-toggle aria-label="切換淺色或深色">◐</button>
<div class="layout">
<nav><input id="q" type="search" placeholder="篩選條目" aria-label="篩選條目">{nav}</nav>
<main><div class="banner">{banner}</div>{articles}
<footer>產生於 {built}｜{count} 篇條目｜由 personal-wiki 的 build_preview.py 產生</footer></main>
</div>
<script>
(function(){{"use strict";var root=document.documentElement,K="wiki-theme";
function load(){{try{{return localStorage.getItem(K);}}catch(err){{return null;}}}}
function keep(v){{try{{localStorage.setItem(K,v);}}catch(err){{}}}}
function now(){{if(root.hasAttribute("data-theme"))return root.getAttribute("data-theme");var mq=window.matchMedia?window.matchMedia("(prefers-color-scheme: dark)"):null;return mq&&mq.matches?"dark":"light";}}
var first=load();if(first)root.setAttribute("data-theme",first);
document.querySelector("[data-theme-toggle]").onclick=function(){{var next=now()==="dark"?"light":"dark";root.setAttribute("data-theme",next);keep(next);}};
document.getElementById("q").oninput=function(){{var q=this.value.trim().toLowerCase();document.querySelectorAll("article").forEach(function(a){{a.style.display=!q||a.textContent.toLowerCase().indexOf(q)>=0?"":"none";}});document.querySelectorAll("nav a").forEach(function(a){{var t=document.getElementById(a.getAttribute("href").slice(1));a.style.display=!t||t.style.display!=="none"?"":"none";}});}};}})();
</script></body></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Build an offline HTML preview of a personal wiki.")
    ap.add_argument("wiki", help="wiki root folder (holds INDEX.md and entries/)")
    ap.add_argument("--public-only", action="store_true", help="drop every entry that is not public")
    ap.add_argument("--out", help="output file (default preview.html or preview-public.html in the wiki root)")
    args = ap.parse_args()
    wiki = Path(args.wiki).expanduser().resolve()
    entries_dir = wiki / "entries"
    if not entries_dir.is_dir():
        print(f"STOP no entries/ folder under {wiki}", file=sys.stderr)
        return 2

    entries = []
    for f in sorted(entries_dir.rglob("*.md")):
        meta, body = parse_front(f.read_text(encoding="utf-8"))
        h1 = re.search(r"^#\s+(.+)$", body, re.M)
        title = meta.get("title") or (h1.group(1).strip() if h1 else f.stem)
        visibility = str(meta.get("visibility") or "private").strip().lower()
        category = f.parent.name if f.parent != entries_dir else "未分類"
        entries.append({"file": f, "stem": f.stem, "title": title, "visibility": visibility,
                        "category": category, "type": meta.get("type", ""), "updated": meta.get("updated", ""),
                        "sources": source_list(meta.get("source_ids")), "body": body})

    if args.public_only:
        registry = source_registry(wiki)
        if registry is None:
            print("STOP _sources.md is missing; a public-only build cannot check where entries come from", file=sys.stderr)
            return 1
        problems = []
        for e in entries:
            if e["visibility"] != "public":
                continue
            path = e["file"].relative_to(wiki)
            if not e["sources"]:
                problems.append(f"public entry {path} lists no source_ids")
            for src in e["sources"]:
                if src not in registry:
                    problems.append(f"public entry {path} cites {src}, which _sources.md does not list")
                elif not registry[src]:
                    problems.append(f"public entry {path} cites private source {src}")
        if problems:
            for line in problems:
                print(f"STOP {line}", file=sys.stderr)
            return 1
        for e in entries:
            if e["visibility"] != "public":
                HIDDEN_TARGETS.update({e["stem"].lower(), str(e["title"]).lower()})
        entries = [e for e in entries if e["visibility"] == "public"]
        if HIDDEN_TARGETS:
            print(f"NOTE links to {len(HIDDEN_TARGETS) // 2 or 1} non-public entr(ies) shown as {HIDDEN}; "
                  "check that the public text around them reveals nothing private", file=sys.stderr)

    known = {}
    for e in entries:
        anchor = slug(e["stem"])
        known[e["stem"].lower()] = anchor
        known[str(e["title"]).lower()] = anchor
        e["anchor"] = anchor

    by_cat: dict = {}
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)
    nav = "".join(
        f"<h3>{html.escape(cat)}</h3>" + "".join(
            f'<a href="#{e["anchor"]}">{html.escape(str(e["title"]))}'
            f'{"" if e["visibility"] == "public" else "（私人）"}</a>' for e in items)
        for cat, items in sorted(by_cat.items()))
    articles = "".join(
        f'<article id="{e["anchor"]}"><h2>{html.escape(str(e["title"]))}</h2>'
        f'<div class="meta"><span class="tag {"public" if e["visibility"] == "public" else "private"}">'
        f'{"公開" if e["visibility"] == "public" else "私人"}</span>'
        f'{html.escape(e["category"])}{"｜" + html.escape(str(e["type"])) if e["type"] else ""}'
        f'{"｜更新 " + html.escape(str(e["updated"])) if e["updated"] else ""}</div>'
        f'{render(e["body"], known)}</article>'
        for e in entries)
    banner = ("只含公開條目，連到私人條目的連結已改成純文字；上傳前仍請逐篇看過。" if args.public_only
              else "本機預覽：包含私人條目，不要上傳或分享這個檔案。")
    page = PAGE.format(title="個人 Wiki 預覽" + ("（公開版）" if args.public_only else ""), nav=nav,
                       banner=banner, articles=articles or "<p>還沒有條目。</p>",
                       built=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), count=len(entries))
    out = Path(args.out).expanduser() if args.out else wiki / ("preview-public.html" if args.public_only else "preview.html")
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({len(entries)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_PERSONAL_WIKI_SCRIPTS_BUILD_PREVIEW_PY_66737A9965
chmod +x "{{SYNC_ROOT}}/skills/personal-wiki/scripts/build_preview.py"

test -f "{{SYNC_ROOT}}/skills/personal-wiki/SKILL.md" && echo "personal-wiki installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
