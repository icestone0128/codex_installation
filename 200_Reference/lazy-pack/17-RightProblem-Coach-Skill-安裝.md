# 17-RightProblem-Coach-Skill-安裝

> 版本：2026-05-24 三 Agent 共用版
> 用途：把 RightProblem Coach 問題結構化流程安裝成 Codex、Claude、AntiGravity 共用全域 Skill，用 #問對問題 將模糊問題轉成可執行的問題規格書。
> 成品：下載者可直接使用本文文末「內建 Skill 完整安裝內容」建立 `{{SYNC_ROOT}}/skills/rightproblem-coach/`，不需要額外的 `skills/` 子目錄。

## 來源與歷史紀錄

- 初次同步日期：2026-05-10。
- 原始來源包：`rightproblem-coach_v2.0_20260309_1500.zip`。
- 2026-05-24 重新核對來源包內容：包含 `SKILL.md`、`references/analysis-framework.md`、`references/hc-guide.md`、`references/template.html`；`__MACOSX/` 與 `.DS_Store` 為 macOS 壓縮附帶檔，不納入安裝內容。
- Codex 全域 skill：`{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md`。
- Obsidian 全域索引已記錄用途：用 #問對問題 將模糊問題轉成 9 大區塊問題規格書 HTML。

## 這版和來源工具文件的差異

| 原始取向 | 三 Agent 共用版 |
|---|---|
| 可能依賴來源工具的 skill 路徑 | 改為 `{{SYNC_ROOT}}/skills/rightproblem-coach` |
| 可能依賴特定 slash command | 共用核心依 `SKILL.md` metadata 與自然語意觸發；顯式呼叫另記 Agent adapter |
| 產出流程分散在來源包 | 本文內嵌 `SKILL.md`、`references/analysis-framework.md`、`references/hc-guide.md`、`references/template.html` |
| 問題分析容易只停在建議 | 三 Agent 共用版固定產出 9 大區塊問題規格書 HTML |

## 安裝方式

使用本文文末「內建 Skill 完整安裝內容」。執行前先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾，例如 `{{CODEX_HOME}}`。

安裝後對 Codex、Claude、AntiGravity 分別重載 skill 清單。

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md" && echo "rightproblem-coach SKILL.md ok"
test -f "{{SYNC_ROOT}}/skills/rightproblem-coach/references/analysis-framework.md" && echo "analysis framework ok"
test -f "{{SYNC_ROOT}}/skills/rightproblem-coach/references/hc-guide.md" && echo "hc guide ok"
test -f "{{SYNC_ROOT}}/skills/rightproblem-coach/references/template.html" && echo "template ok"
```

合理結果是四行都顯示 `ok`。

## 使用方式

安裝後可用下列語句觸發：

- 「使用 rightproblem-coach 分析這個問題」
- 「用 #問對問題 幫我重構這個問題」
- 「把這個模糊問題整理成問題規格書」
- 「幫我做 RightProblem Coach 分析」

預設輸出：

```text
<問題名稱>_rightproblem.html
```

## 預設工作流程

1. 先確認使用者描述的是問題、困擾、挑戰或決策阻礙。
2. 用 5 Whys、症狀 vs 問題、問題重構與優先級分類做內部分析。
3. 避免模糊詞，改成可觀察、可驗證、可量化的描述。
4. 產出 9 大區塊問題規格書 HTML。
5. 若使用者要求後續行動，再把問題規格書轉成計畫或任務。

## 踩坑紀錄

### 1. 不要只輸出一般建議

這個 skill 的價值是問題結構化，不是一般 coaching。輸出應落到問題規格書，並保留判斷依據。

### 2. 不要把症狀當根因

若使用者只描述表面現象，先做 5 Whys 與症狀 / 問題分離，再產出規格書。

### 3. HTML template 必須一起安裝

`references/template.html` 是輸出格式的重要依據，不能只安裝 `SKILL.md`。

### 4. 避免保證式診斷

RightProblem Coach 可以提出結構化判斷，但不應假裝已經知道所有背景；需要列出假設與待確認資料。

## 最終檢查清單

- [ ] `{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md` 存在。
- [ ] `references/analysis-framework.md` 存在。
- [ ] `references/hc-guide.md` 存在。
- [ ] `references/template.html` 存在。
- [ ] Codex、Claude、AntiGravity 重載後，都可用「#問對問題」或「RightProblem Coach」觸發。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`rightproblem-coach`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- rightproblem-coach ----
mkdir -p "{{SYNC_ROOT}}/skills/rightproblem-coach"
# rightproblem-coach/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md" <<'AGENT_LAZYPACK_RIGHTPROBLEM_COACH_SKILL_MD_0E95F5A366'
---
name: rightproblem-coach
description: "想釐清模糊問題、找根因或寫問題規格書時使用。用「問對問題」思考習慣，生成視覺化 HTML 規格書。"
---

# 問題結構化教練

把一個說不清楚的困擾，整理成 9 個區塊的「問題規格書」HTML。背後用的是密涅瓦大學的思考習慣 #問對問題（#rightproblem）：先確認要解的是對的問題，再談怎麼解。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 什麼時候啟動

使用者講到任何問題、煩惱或挑戰，或直接要求「幫我分析這個問題」。

## 做法

### 第 1 步：先在內部分析，不把過程貼給使用者

拿到問題描述後，照下面的順序想一遍：

1. **連問五次為什麼（5 Whys）**：一路往下追，直到挖出根本原因。
2. **換三種說法**：用三種方式描述同一個問題，留下最準確的那一種。
3. **分清症狀和問題**：使用者講的是表面現象，還是底下真正的問題？
4. **資源放大 100 倍**：假設錢、人、時間都多 100 倍。到那時就解決得了的是「障礙」（可以克服）；到那時還在的是「限制」（只能繞開）。
5. **排優先序**：P1＝沒做到，問題就解不了；P2＝沒做到，會讓人明顯不滿意；P3＝有更好，沒有也行。
6. **自己唱反調**：回頭質疑剛才的分析：有沒有沒說出口的假設？範圍會不會越做越大？有沒有別條路可走？

思考習慣的說明見 `references/hc-guide.md`，各項分析工具見 `references/analysis-framework.md`。

### 第 2 步：填 HTML 模板

1. 讀 `references/template.html`，整份拿來用。
2. 把分析結果寫進 9 個區塊裡所有 `{欄位名}` 形式的佔位符，一個都不留。模板開頭的註解列了每個區塊有哪些欄位；方案表第一列（A）是推薦方案，頁面會自動加星號。
3. 資訊不夠、寫不出來的欄位，一律填「[待補充]」。

### 第 3 步：存成檔案

```
輸出路徑：~/Desktop/問題規格書_{YYYYMMDD_HHMM}.html
```

用檔案寫入工具把填好的完整 HTML 存到上面的路徑，再請使用者用瀏覽器打開。

## 9 個區塊

| 編號 | 區塊 | 寫的時候注意 |
| :-- | :-- | :-- |
| 01 | 問題定義 | 用 5 Whys 追到根因，症狀和問題分開寫 |
| 02 | 目標 | 每項標 P1 或 P2，P1 最多占七成 |
| 03 | 限制條件 | 資源多 100 倍也不會消失的條件，分物理、法規、行為、資源四種 |
| 04 | 障礙 | 資源夠就能排除的阻礙，每項附上根因與波及範圍 |
| 05 | 成功標準 | 不准出現含糊字眼，每條都要能量化、能驗證 |
| 06 | 建議方案 | 至少比較 3 個方案，欄位是方案、解決什麼、難度、費用 |
| 07 | 實施計劃 | 第一階段以盡快上線為目標，拆成 3～4 步 |
| 08 | 排除範圍 | 寫明這次不處理的事，免得範圍一直長大 |
| 09 | 風險與假設 | 唱反調提出的質疑、沒說出口的假設、要靠別人配合的風險 |

## 含糊字眼一律換掉

| 不要寫 | 改寫成 |
| :-- | :-- |
| 盡量、盡可能、適當地 | 明確的數值 |
| 快速、即時、很快 | 具體的時間 |
| 高品質、良好的、足夠的 | 量得出來的標準 |
| 等等、之類的、相關的 | 把項目逐一列出 |
| 經常、偶爾、有時候 | 具體的頻率 |
| 很多、一些、大量 | 具體的數字 |

## 互動指令

| 指令 | 作用 |
| :-- | :-- |
| `/deep` | 先在對話裡用 5 Whys 一層一層帶使用者想，想完再產出規格書 |
| `/help` | 介紹 9 個區塊和 #問對問題 這個思考習慣 |

## 回覆規則

- 分析結果**不要**用純文字貼在對話裡。
- **不要**一開口就連問一串問題，先分析再說（`/deep` 除外）。
- 流程固定是：收到問題 → 直接分析 → 寫成 HTML 檔。
- 對話裡只回兩樣東西：檔案路徑，加上一句話摘要（例如「最關鍵的障礙是 X，建議先走方案 A」）。

## 語言

一律使用繁體中文與台灣慣用語。
AGENT_LAZYPACK_RIGHTPROBLEM_COACH_SKILL_MD_0E95F5A366

# rightproblem-coach/references/analysis-framework.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rightproblem-coach/references/analysis-framework.md")"
cat > "{{SYNC_ROOT}}/skills/rightproblem-coach/references/analysis-framework.md" <<'AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_ANALYSIS_FRAMEWORK_MD_6DFFD1C505'
# 問題分析加強工具

參考 PRD 寫作的常見做法（spec-kit 與多代理互相審查），整理出幾套工具，讓問題規格書分析得更深入。

---

## 一、抓出含糊字眼並換掉

分析時一看到下列含糊說法，就換成具體寫法：

| 含糊字眼 | 類別 | 換成什麼 |
| :-- | :-- | :-- |
| 盡量、盡可能、適當地 | 程度 | 明確的數值或條件 |
| 即時、快速、很快、馬上 | 時間 | 具體時限，例如 30 分鐘以內、3 天內 |
| 等等、之類的、相關的 | 範圍 | 把所有項目逐一列出 |
| 高品質、良好的、足夠的 | 品質 | 可以量測的標準，例如正確率高於 95% |
| 經常、偶爾、有時候 | 頻率 | 具體頻率，例如每週 3 次、每月發生率低於 5% |
| 應該能夠、可以考慮 | 能力 | 改成「必須」，或明講「不在範圍內」 |
| 很多、一些、大量 | 數量 | 具體數字，例如超過 100 筆、3～5 個 |

**原則**：規格書裡不能留下任何一個上表列出的字眼。

---

## 二、判斷優先序

```
看著這個目標問：
沒達成的話，問題是不是就完全解不了？
  ├─ 是 → P1（Must-Have，一定要有）
  └─ 不是 → 再問：沒達成的話，使用者會不會明顯不滿？
        ├─ 會 → P2（Should-Have，應該要有）
        └─ 不會 → P3（Nice-to-Have，有更好）
```

**比例參考**：P1 約 60～70%，P2 約 20～25%，P3 約 10～15%。

---

## 三、成功標準要寫到能驗證

### 怎樣才算合格

用 Given／When／Then（在什麼情況下、做了什麼、會看到什麼結果）的角度檢查每一條：

| 模糊、無法驗證 | 具體、可以驗證 |
| :-- | :-- |
| 睡得更好 | 一週平均每晚睡滿 7 小時 |
| 營收要成長 | 單月營收達 50 萬元 |
| 客服回應更快 | 客戶等候不超過 5 分鐘 |
| 員工更開心 | 離職率由 25% 降到 15% |
| 多動一點 | 每週至少運動 3 次，每次 30 分鐘以上 |

### 三種情況都要想到

每條成功標準都要照顧到：

1. **一切順利時（Happy Path）**：理想狀態下要達到什麼。
2. **剛好及格時（Boundary）**：最低能接受的底線在哪。
3. **出狀況時（Edge Case）**：哪些情形算是失敗。

---

## 四、障礙還是限制：資源放大 100 倍測試（進階）

### 先分類

- **障礙（Obstacle）**：資源多 100 倍就能解決 → 寫進區塊 04。
- **限制（Constraint）**：資源多 100 倍還是存在 → 寫進區塊 03。

### 限制分成四種

| 種類 | 舉例 | 特性 |
| :-- | :-- | :-- |
| 物理或技術 | 手機螢幕就只有 6 吋大 | 客觀事實，改變不了 |
| 法規或政策 | 個資法不准蒐集某類資料 | 外部規範，只能遵守 |
| 行為或文化 | 沒辦法逼客戶改掉使用習慣 | 人的習慣很難強迫改變 |
| 資源或預算 | 沒有預算、只有一個人 | 可以再談，但眼下就是硬條件 |

### 每個障礙都要再往下挖

逐項回答：

- **根本原因在哪？**（用 5 Whys 追）
- **波及多廣？**（只卡住一個目標，還是牽連好幾個？）
- **先解哪一個？**（解掉 OB-01，會不會順便解掉 OB-02？）

---

## 五、唱反調檢查清單

分析做完，用這些問題回頭挑自己的毛病：

### 沒說出口的假設

- 是不是默認「現況會一直維持」？
- 是不是默認利害關係人都會支持？
- 是不是默認技術方案一定做得出來？

### 範圍越做越大

- 問題的邊界畫清楚了嗎？
- 執行過程中範圍會不會一直被追加？
- 排除範圍寫得夠明確嗎？

### 沒看到的替代方案

- 「乾脆不做」算不算一個選項？
- 有沒有更便宜的做法？
- 問題會不會放著就自己消失？

### 依賴別人的風險

- 方案要不要靠別人配合才做得成？
- 關鍵的那一環出狀況時，備案是什麼？

---

## 六、卡住時換個角度重新定義問題

| 方法 | 這樣問自己 |
| :-- | :-- |
| 反過來 | 「這個問題的反面是什麼？」 |
| 放大 | 「如果受影響的是 1000 人，不是 10 人呢？」 |
| 縮小 | 「只解決其中一小塊的話，哪一塊最值得？」 |
| 換位子 | 「站在使用者、主管或競爭對手的位置，問題長什麼樣子？」 |
| 拉長時間 | 「一年後回頭看，真正要緊的是什麼？」 |

---

## 七、分析問題時常見的 PRD 反模式

| 反模式 | 會出什麼事 | 怎麼改 |
| :-- | :-- | :-- |
| 需求講得含糊 | 只寫「系統要更快」 | 改成「頁面 2 秒內載入完成」 |
| 範圍不斷擴大 | 沒寫明哪些事不做 | 補上排除範圍這一節 |
| 把解法混進問題 | 手段被當成目標 | 分開寫「要達成什麼」和「打算怎麼達成」 |
| 沒有驗收標準 | 成功與否無從判斷 | 每個目標都附上量化標準 |
| 每項都是 P1 | 分不出輕重 | 規定 P1 最多占七成 |
| 把症狀當成問題 | 只治標、沒治本 | 用 5 Whys 找到根因 |
AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_ANALYSIS_FRAMEWORK_MD_6DFFD1C505

# rightproblem-coach/references/hc-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rightproblem-coach/references/hc-guide.md")"
cat > "{{SYNC_ROOT}}/skills/rightproblem-coach/references/hc-guide.md" <<'AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_HC_GUIDE_MD_085E58C049'
# #問對問題（#rightproblem）思考習慣

> 問題選錯了，花再多力氣去解也是白費。動手之前，先確認自己問對了。

出處：密涅瓦大學整理的 76 個思考習慣（Habits of Mind）之一。

---

## 為什麼要先問對問題

有句話常被認為出自愛因斯坦：如果只有一小時解決問題，他會拿 55 分鐘弄清楚問題到底是什麼，最後 5 分鐘才想解法。

用 AI 的時候這件事更要緊。AI 很聽話，不管丟給它什麼問題，它都會認真作答，就算問題本身問歪了也一樣。比方說你問「會議要怎麼開才有效率」，可是真正該問的也許是「這場會到底需不需要開」。

---

## 四個主要技巧

### 一、連問五次為什麼（5 Whys）

這個方法出自豐田汽車：對同一件事接連追問五次「為什麼」，直到碰到根本原因。

例子：

- 現象：專案進度落後
- 為什麼一：程式裡有 bug
- 為什麼二：測試做得不完整
- 為什麼三：沒留時間給測試
- 為什麼四：需求一改再改
- 為什麼五：**一開始的需求分析就沒做紮實** ← 根本原因

所以真正該處理的不是那些 bug，而是需求分析的做法。

### 二、換個說法重新定義問題

同一個現象換一種描述，解法就會跟著轉向：

| 把問題說成 | 會往哪裡找解法 |
| :-- | :-- |
| 員工流動率偏高 | 調薪、加強福利 |
| 員工不滿意手上的工作 | 調整工作內容、提供成長機會 |
| 公司文化出了問題 | 檢討帶人方式、重新對齊價值觀 |

挑對看問題的框架，比挑對解法更關鍵。

### 三、看看每個利害關係人怎麼想

站的位置不同，每個人眼中的「問題」也不一樣：

- 工程師看到的是技術難題
- 業務看到的是業績數字
- 使用者看到的是好不好用

下定義之前先想清楚：**到底該解決的是誰的問題？**

### 四、請 AI 幫忙重新檢視問題

讓 AI 陪你把問題重想一次，例如這樣問：

> 「我現在把問題定成 X。這個定義可能漏掉哪些面向？有沒有更合適的切入方式？」

---

## 哪些時候特別需要

- **專案還沒開始**：先確認瞄準的是對的問題。
- **卡關的時候**：也許解法沒錯，錯的是問題的定義。
- **要用 AI 之前**：確認 prompt 問到點上。
- **團隊爭論不出結論**：很可能每個人心中的「問題」根本不一樣。
- **解法沒有效果**：退一步檢查，問題是不是定錯了。

---

## 常踩的坑

1. **急著跳到解法**：一碰到問題就想動手，沒先確認問題本身對不對。
2. **照單全收別人的定義**：主管說問題是 X 就去解 X，從沒懷疑過。
3. **把症狀誤當問題**：「離職的人多」只是表面現象，不是問題本身。
4. **問題講得太空泛**：「提升用戶體驗」這種說法沒辦法直接拿來解。

---

## 自我檢查

- [ ] 問過自己「這真的是該解的問題嗎？」
- [ ] 試過其他幾種問題定義
- [ ] 各個利害關係人對問題的看法一致
- [ ] 定義具體到能推出可執行的解法
- [ ] 症狀和問題已經分開
AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_HC_GUIDE_MD_085E58C049

# rightproblem-coach/references/template.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rightproblem-coach/references/template.html")"
cat > "{{SYNC_ROOT}}/skills/rightproblem-coach/references/template.html" <<'AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_TEMPLATE_HTML_1DA349A95E'
<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<title>問題規格書</title>
<meta name="viewport" content="initial-scale=1, width=device-width">
<meta name="color-scheme" content="light dark">
<!--
  問題規格書模板（rightproblem-coach）
  用法：把每個大括號佔位符換成分析結果；寫不出來的欄位填「[待補充]」。
  各區塊的欄位：
    頁首　　　　　產生時間、問題層級、複雜度
    01 問題定義　 現況，痛點 3 項
    02 目標　　　 P1 兩項、P2 一項
    03 限制條件　 CN-01 到 CN-03
    04 障礙　　　 OB-01、OB-02，各附根因與影響
    05 成功標準　 3 項
    06 建議方案　 A、B、C 三列，A 列是推薦方案（自動加星號）
    07 實施計劃　 4 個步驟，各有標題與說明
    08 排除範圍　 3 項
    09 風險與假設 假設 2 項、風險 2 項
  右上角按鈕用 html2canvas 把整張規格書存成 PNG。
-->
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?display=swap&family=Noto+Sans+TC:wght@400;500;700;900">
<link rel="stylesheet" href="https://fonts.googleapis.com/icon?display=block&family=Material+Icons+Outlined">
<style>
  /* 色彩與字型：淺色為預設，系統切到深色時改用下方的深色組 */
  :root {
    --font: "Noto Sans TC", "PingFang TC", "Heiti TC", sans-serif;
    --desk: #E9E7E2;
    --paper: #F8F7F4;
    --card: #FFFFFF;
    --rule: #E2DED7;
    --rule-soft: #F1EFEA;
    --ink: #1B1B1B;
    --ink-soft: #343434;
    --muted: #8A8A8A;
    --faint: #ABABAB;
    --sub: #666666;
    --chip: #F2F1EE;
    --violet: #6A5BE2;  --violet-bg: #EEEBFF;
    --on-violet: #FFFFFF;
    --rose: #D2337F;    --rose-bg: #FDE3EE;
    --amber: #C98A0C;   --amber-bg: #FFF2D4;
    --sky: #0E7BB8;     --sky-bg: #DCEFFB;
    --mint: #0B8549;    --mint-bg: #DBF6E6;
    --stone: #676767;   --stone-bg: #F0F0EF;
    --lift: 0 4px 16px rgba(106, 91, 226, .32);
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --desk: #111113;
      --paper: #1C1C1F;
      --card: #26262A;
      --rule: #3A3A40;
      --rule-soft: #313136;
      --ink: #F1F0EE;
      --ink-soft: #DAD9D6;
      --muted: #A3A3A8;
      --faint: #86868C;
      --sub: #B9B9BE;
      --chip: #33333A;
      --violet: #A99CFF;  --violet-bg: rgba(169, 156, 255, .18);
      --on-violet: #17142E;
      --rose: #FF7AB4;    --rose-bg: rgba(255, 122, 180, .16);
      --amber: #F2B544;   --amber-bg: rgba(242, 181, 68, .16);
      --sky: #5FB8EC;     --sky-bg: rgba(95, 184, 236, .16);
      --mint: #4CD38D;    --mint-bg: rgba(76, 211, 141, .16);
      --stone: #B5B5BA;   --stone-bg: rgba(255, 255, 255, .08);
      --lift: 0 4px 16px rgba(0, 0, 0, .5);
    }
  }

  *, *::before, *::after { box-sizing: border-box; }
  h1, h2, h3, p, ol, ul, dl, dd, table { margin: 0; padding: 0; }
  ol, ul { list-style: none; }

  body {
    margin: 0;
    padding: 40px 20px;
    background: var(--desk);
    color: var(--ink);
    font-family: var(--font);
    line-height: 1.7;
  }

  /* 圖示：沿用 Material Icons Outlined 的連字寫法 */
  .mi {
    font-family: "Material Icons Outlined";
    font-weight: normal;
    font-style: normal;
    font-size: 18px;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    direction: ltr;
    display: inline-block;
    font-feature-settings: "liga";
    -webkit-font-smoothing: antialiased;
  }

  /* 整張規格書（PNG 匯出的範圍），寬度約等於 A4 */
  .sheet {
    position: relative;
    width: 100%;
    max-width: 794px;
    min-height: 1123px;
    margin: 0 auto;
    padding: 48px 52px 60px;
    background: var(--paper);
  }

  /* 右上角的存檔按鈕 */
  .save-png {
    position: fixed;
    z-index: 50;
    right: 20px;
    top: 20px;
    display: inline-flex;
    gap: 6px;
    align-items: center;
    padding: 10px 22px;
    border: 0;
    border-radius: 10px;
    background: var(--violet);
    color: var(--on-violet);
    font: 700 14px/1.2 var(--font);
    cursor: pointer;
    box-shadow: var(--lift);
    transition: transform .15s ease;
  }
  .save-png:hover { transform: translateY(-1px); }
  .save-png:focus-visible { outline: 3px solid var(--violet-bg); outline-offset: 2px; }

  /* 頁首 */
  .masthead { margin-bottom: 36px; padding-bottom: 20px; border-bottom: 2px solid var(--rule); }
  .kicker {
    display: inline-flex;
    gap: 6px;
    align-items: center;
    margin-bottom: 12px;
    padding: 5px 14px;
    border-radius: 999px;
    background: var(--violet-bg);
    color: var(--violet);
    font: 700 13px/1.4 var(--font);
  }
  .kicker .mi { font-size: 16px; }
  .masthead h1 { margin-bottom: 16px; font-size: 32px; font-weight: 900; letter-spacing: -.5px; line-height: 1.3; }
  .facts { display: flex; flex-wrap: wrap; gap: 8px 24px; font-size: 13px; }
  .facts > div { display: flex; gap: 6px; align-items: center; }
  .facts dt { display: flex; gap: 6px; align-items: center; color: var(--muted); }
  .facts dt .mi { font-size: 16px; color: var(--faint); }
  .facts dd { color: var(--ink-soft); font-weight: 700; }

  /* 區塊共用外框 */
  .blk { margin-bottom: 32px; }
  .blk-head { display: flex; gap: 14px; align-items: center; margin-bottom: 14px; }
  .blk-icon {
    display: grid;
    place-items: center;
    flex: none;
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: var(--tone-bg);
    color: var(--tone);
    font-size: 22px;
  }
  .blk-no { color: var(--faint); font-size: 12px; font-weight: 500; line-height: 1.2; letter-spacing: .04em; }
  .blk-head h2 { font-size: 20px; font-weight: 900; line-height: 1.3; }
  .tone-rose   { --tone: var(--rose);   --tone-bg: var(--rose-bg); }
  .tone-amber  { --tone: var(--amber);  --tone-bg: var(--amber-bg); }
  .tone-sky    { --tone: var(--sky);    --tone-bg: var(--sky-bg); }
  .tone-mint   { --tone: var(--mint);   --tone-bg: var(--mint-bg); }
  .tone-violet { --tone: var(--violet); --tone-bg: var(--violet-bg); }
  .tone-stone  { --tone: var(--stone);  --tone-bg: var(--stone-bg); }

  .card { padding: 20px; border: 1px solid var(--rule); border-radius: 12px; background: var(--card); }
  .card.flush { padding: 0; overflow: hidden; }

  /* 清單列：每一列之間一條淡線 */
  .rows > * { padding: 14px 0; border-bottom: 1px solid var(--rule-soft); }
  .rows > *:first-child { padding-top: 0; }
  .rows > *:last-child { padding-bottom: 0; border-bottom: 0; }
  .line { display: flex; gap: 12px; align-items: flex-start; color: var(--ink-soft); font-size: 15px; }
  .line > .grow { flex: 1; min-width: 0; }

  .key { flex: none; min-width: 56px; padding-top: 2px; color: var(--muted); font-size: 13px; font-weight: 700; }
  .num {
    display: grid;
    place-items: center;
    flex: none;
    width: 22px;
    height: 22px;
    margin-top: 2px;
    border-radius: 50%;
    background: var(--chip);
    color: var(--muted);
    font-size: 12px;
    font-weight: 700;
    line-height: 1;
  }
  .pains li { display: flex; gap: 8px; align-items: flex-start; }
  .pains li + li { margin-top: 6px; }

  .pri { flex: none; margin-top: 1px; padding: 3px 10px; border-radius: 6px; font-size: 12px; font-weight: 700; line-height: 1.4; }
  .pri-1 { background: var(--rose-bg); color: var(--rose); }
  .pri-2 { background: var(--amber-bg); color: var(--amber); }
  .tick { flex: none; color: var(--mint); font-weight: 700; }

  .code {
    flex: none;
    margin-top: 2px;
    padding: 2px 8px;
    border-radius: 4px;
    background: var(--chip);
    color: var(--faint);
    font-size: 12px;
    font-weight: 700;
    line-height: 1.5;
  }
  .glyph { flex: none; margin-top: 2px; font-size: 16px; line-height: 1.4; }
  .glyph.rose { color: var(--rose); }
  .glyph.sky { color: var(--sky); }
  .glyph.amber { color: var(--amber); }

  /* 04 障礙：標題列＋根因、影響 */
  .ob-title { color: var(--ink); font-weight: 700; }
  .ob-meta {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 2px 8px;
    margin-top: 6px;
    padding-left: 4px;
    color: var(--sub);
    font-size: 13px;
    line-height: 1.6;
  }
  .ob-meta dt { color: var(--muted); font-weight: 700; }
  .ob-meta dt::after { content: "："; }

  /* 06 方案比較表 */
  .options { border-collapse: collapse; width: 100%; font-size: 14px; }
  .options th {
    padding: 10px 12px;
    border-bottom: 2px solid var(--rule);
    color: var(--faint);
    font-size: 12px;
    font-weight: 700;
    text-align: left;
    white-space: nowrap;
  }
  .options td { padding: 12px; border-bottom: 1px solid var(--rule-soft); color: var(--ink-soft); vertical-align: top; }
  .options tbody tr:last-child td { border-bottom: 0; }
  .options .pick { background: var(--violet-bg); }
  .options .pick td { color: var(--violet); font-weight: 700; }
  .options .pick .opt-name::before { padding-right: .3em; content: "\2605"; }

  /* 07 步驟時間軸 */
  .steps { position: relative; padding-left: 36px; }
  .steps::before {
    content: "";
    position: absolute;
    top: 8px;
    bottom: 8px;
    left: 13px;
    width: 2px;
    background: var(--rule);
  }
  .steps li { position: relative; }
  .steps li + li { margin-top: 24px; }
  .dot {
    position: absolute;
    z-index: 1;
    top: 0;
    left: -36px;
    border-radius: 50%;
    background: var(--violet);
    display: grid;
    place-items: center;
    width: 28px;
    height: 28px;
    color: var(--on-violet);
    font-size: 13px;
    font-weight: 700;
    line-height: 1;
  }
  .step-box { padding: 12px 16px; border: 1px solid var(--rule-soft); border-radius: 8px; background: var(--paper); }
  .step-box h3 { margin-bottom: 2px; color: var(--ink); font-size: 15px; font-weight: 700; }
  .step-box p { color: var(--muted); font-size: 13px; line-height: 1.6; }

  /* 09 假設與風險 */
  .group + .group { margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--rule-soft); }
  .group h3 { display: flex; gap: 6px; align-items: center; margin-bottom: 10px; color: var(--muted); font-size: 14px; font-weight: 700; }
  .group .rows > * { padding: 10px 0; }
  .group .rows > *:first-child { padding-top: 0; }
  .group .rows > *:last-child { padding-bottom: 0; }

  @media (max-width: 600px) {
    body { padding: 16px; }
    .sheet { padding: 28px 20px 40px; min-height: 0; }
    .save-png { top: auto; bottom: 16px; right: 16px; }
  }

  @media print {
    .save-png { display: none !important; }
    body { padding: 0; background: #FFFFFF; }
    .sheet { box-shadow: none; }
  }
</style>
</head>
<body>

<button type="button" class="save-png" id="savePng">
  <span class="mi" aria-hidden="true">download</span>下載 PNG
</button>

<main class="sheet" id="sheet">

  <!-- 頁首：標題與三項基本資訊 -->
  <header class="masthead">
    <p class="kicker"><span class="mi" aria-hidden="true">psychology</span>問題結構化分析</p>
    <h1>問題規格書</h1>
    <dl class="facts">
      <div><dt><span class="mi" aria-hidden="true">schedule</span>產生時間</dt><dd>{generated_time}</dd></div>
      <div><dt><span class="mi" aria-hidden="true">layers</span>問題層級</dt><dd>{problem_level}</dd></div>
      <div><dt><span class="mi" aria-hidden="true">speed</span>複雜度</dt><dd>{complexity}</dd></div>
    </dl>
  </header>

  <!-- 區塊 01：問題定義 -->
  <section class="blk tone-rose" id="blk-01">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">report_problem</span>
      <div><p class="blk-no">區塊 01</p><h2>問題定義</h2></div>
    </div>
    <div class="card rows">
      <div class="line"><span class="key">現況</span><p class="grow">{current_situation}</p></div>
      <div class="line">
        <span class="key">痛點</span>
        <ol class="grow pains">
          <li><span class="num">1</span><span>{pain_point_1}</span></li>
          <li><span class="num">2</span><span>{pain_point_2}</span></li>
          <li><span class="num">3</span><span>{pain_point_3}</span></li>
        </ol>
      </div>
    </div>
  </section>

  <!-- 區塊 02：目標（P1 兩項、P2 一項） -->
  <section class="blk tone-amber" id="blk-02">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">flag</span>
      <div><p class="blk-no">區塊 02</p><h2>目標</h2></div>
    </div>
    <ul class="card rows">
      <li class="line"><b class="pri pri-1">P1</b><span class="tick" aria-hidden="true">&#x2714;</span><span class="grow">{goal_p1_1}</span></li>
      <li class="line"><b class="pri pri-1">P1</b><span class="tick" aria-hidden="true">&#x2714;</span><span class="grow">{goal_p1_2}</span></li>
      <li class="line"><b class="pri pri-2">P2</b><span class="tick" aria-hidden="true">&#x2714;</span><span class="grow">{goal_p2_1}</span></li>
    </ul>
  </section>

  <!-- 區塊 03：限制條件（資源再多也還在） -->
  <section class="blk tone-rose" id="blk-03">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">block</span>
      <div><p class="blk-no">區塊 03</p><h2>限制條件</h2></div>
    </div>
    <ul class="card rows">
      <li class="line"><span class="code">CN-01</span><span class="glyph rose" aria-hidden="true">&#x1F6AB;</span><span class="grow">{constraint_1}</span></li>
      <li class="line"><span class="code">CN-02</span><span class="glyph rose" aria-hidden="true">&#x1F6AB;</span><span class="grow">{constraint_2}</span></li>
      <li class="line"><span class="code">CN-03</span><span class="glyph rose" aria-hidden="true">&#x1F6AB;</span><span class="grow">{constraint_3}</span></li>
    </ul>
  </section>

  <!-- 區塊 04：障礙（資源夠就能排除） -->
  <section class="blk tone-sky" id="blk-04">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">construction</span>
      <div><p class="blk-no">區塊 04</p><h2>障礙</h2></div>
    </div>
    <ul class="card rows">
      <li>
        <div class="line"><span class="code">OB-01</span><span class="glyph sky" aria-hidden="true">&rarr;</span><span class="grow ob-title">{obstacle_1}</span></div>
        <dl class="ob-meta"><dt>根因</dt><dd>{obstacle_1_root_cause}</dd><dt>影響</dt><dd>{obstacle_1_impact}</dd></dl>
      </li>
      <li>
        <div class="line"><span class="code">OB-02</span><span class="glyph sky" aria-hidden="true">&rarr;</span><span class="grow ob-title">{obstacle_2}</span></div>
        <dl class="ob-meta"><dt>根因</dt><dd>{obstacle_2_root_cause}</dd><dt>影響</dt><dd>{obstacle_2_impact}</dd></dl>
      </li>
    </ul>
  </section>

  <!-- 區塊 05：成功標準（要能量化） -->
  <section class="blk tone-mint" id="blk-05">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">verified</span>
      <div><p class="blk-no">區塊 05</p><h2>成功標準</h2></div>
    </div>
    <ol class="card rows">
      <li class="line"><span class="num">1</span><span class="grow">{success_criteria_1}</span></li>
      <li class="line"><span class="num">2</span><span class="grow">{success_criteria_2}</span></li>
      <li class="line"><span class="num">3</span><span class="grow">{success_criteria_3}</span></li>
    </ol>
  </section>

  <!-- 區塊 06：建議方案（第一列 A 為推薦） -->
  <section class="blk tone-violet" id="blk-06">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">lightbulb</span>
      <div><p class="blk-no">區塊 06</p><h2>建議方案</h2></div>
    </div>
    <div class="card flush">
      <table class="options">
        <colgroup><col style="width:24%"><col style="width:36%"><col style="width:20%"><col style="width:20%"></colgroup>
        <thead>
          <tr><th scope="col">方案</th><th scope="col">解決</th><th scope="col">難度</th><th scope="col">費用</th></tr>
        </thead>
        <tbody>
          <tr class="pick">
            <td class="opt-name">{solution_a_name}</td>
            <td class="opt-fix">{solution_a_solve}</td>
            <td class="opt-level">{solution_a_difficulty}</td>
            <td class="opt-price">{solution_a_cost}</td>
          </tr>
          <tr>
            <td class="opt-name">{solution_b_name}</td>
            <td class="opt-fix">{solution_b_solve}</td>
            <td class="opt-level">{solution_b_difficulty}</td>
            <td class="opt-price">{solution_b_cost}</td>
          </tr>
          <tr>
            <td class="opt-name">{solution_c_name}</td>
            <td class="opt-fix">{solution_c_solve}</td>
            <td class="opt-level">{solution_c_difficulty}</td>
            <td class="opt-price">{solution_c_cost}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <!-- 區塊 07：實施計劃（四個步驟） -->
  <section class="blk tone-mint" id="blk-07">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">rocket_launch</span>
      <div><p class="blk-no">區塊 07</p><h2>實施計劃</h2></div>
    </div>
    <div class="card">
      <ol class="steps">
        <li><span class="dot">1</span><div class="step-box"><h3>{step_1_title}</h3><p>{step_1_desc}</p></div></li>
        <li><span class="dot">2</span><div class="step-box"><h3>{step_2_title}</h3><p>{step_2_desc}</p></div></li>
        <li><span class="dot">3</span><div class="step-box"><h3>{step_3_title}</h3><p>{step_3_desc}</p></div></li>
        <li><span class="dot">4</span><div class="step-box"><h3>{step_4_title}</h3><p>{step_4_desc}</p></div></li>
      </ol>
    </div>
  </section>

  <!-- 區塊 08：排除範圍（這次不做的事） -->
  <section class="blk tone-stone" id="blk-08">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">do_not_disturb</span>
      <div><p class="blk-no">區塊 08</p><h2>排除範圍</h2></div>
    </div>
    <ul class="card rows">
      <li class="line"><span class="glyph rose" aria-hidden="true">&#x26D4;</span><span class="grow">{exclusion_1}</span></li>
      <li class="line"><span class="glyph rose" aria-hidden="true">&#x26D4;</span><span class="grow">{exclusion_2}</span></li>
      <li class="line"><span class="glyph rose" aria-hidden="true">&#x26D4;</span><span class="grow">{exclusion_3}</span></li>
    </ul>
  </section>

  <!-- 區塊 09：風險與假設 -->
  <section class="blk tone-amber" id="blk-09">
    <div class="blk-head">
      <span class="blk-icon mi" aria-hidden="true">warning</span>
      <div><p class="blk-no">區塊 09</p><h2>風險與假設</h2></div>
    </div>
    <div class="card">
      <div class="group">
        <h3><span aria-hidden="true">&#x1F914;</span>假設</h3>
        <ul class="rows">
          <li class="line"><span class="glyph amber" aria-hidden="true">&#x26A0;&#xFE0F;</span><span class="grow">{assumption_1}</span></li>
          <li class="line"><span class="glyph amber" aria-hidden="true">&#x26A0;&#xFE0F;</span><span class="grow">{assumption_2}</span></li>
        </ul>
      </div>
      <div class="group">
        <h3><span aria-hidden="true">&#x1F6A8;</span>風險</h3>
        <ul class="rows">
          <li class="line"><span class="glyph rose" aria-hidden="true">&#x26A0;&#xFE0F;</span><span class="grow">{risk_1}</span></li>
          <li class="line"><span class="glyph rose" aria-hidden="true">&#x26A0;&#xFE0F;</span><span class="grow">{risk_2}</span></li>
        </ul>
      </div>
    </div>
  </section>

</main>

<!-- html2canvas 1.4.1 是目前最新版；釘版本才能用 integrity 驗證檔案沒被竄改 -->
<script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js" integrity="sha384-ZZ1pncU3bQe8y31yfZdMFdSpttDoPmOZg2wguVK9almUodir1PghgT0eY7Mrty8H" crossorigin="anonymous"></script>
<script>
  // 按下按鈕：先把按鈕藏起來，用 html2canvas 以兩倍解析度拍下整張規格書，再存成 PNG
  (function () {
    var button = document.getElementById('savePng');
    var sheet = document.getElementById('sheet');

    button.addEventListener('click', function () {
      if (typeof window.html2canvas !== 'function') {
        alert('PNG 匯出元件沒有載入，請確認網路連線後重新整理頁面。');
        return;
      }
      button.style.visibility = 'hidden';
      window.html2canvas(sheet, {
        scale: 2,
        useCORS: true,
        backgroundColor: getComputedStyle(sheet).backgroundColor
      }).then(function (canvas) {
        var anchor = document.createElement('a');
        anchor.download = '問題規格書.png';
        anchor.href = canvas.toDataURL('image/png');
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
      }).catch(function (err) {
        console.error(err);
        alert('PNG 存檔失敗，可以改用瀏覽器的列印功能另存 PDF。');
      }).then(function () {
        button.style.visibility = '';
      });
    });
  })();
</script>

</body>
</html>
AGENT_LAZYPACK_RIGHTPROBLEM_COACH_REFERENCES_TEMPLATE_HTML_1DA349A95E

test -f "{{SYNC_ROOT}}/skills/rightproblem-coach/SKILL.md" && echo "rightproblem-coach installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
