# 57-Stoic Review Skill 安裝

> 2026-10-17 建立。直接從公版古典著作萃取：Marcus Aurelius《沉思錄》（George Long 英譯）、Epictetus《手冊》（Higginson 英譯）、
> Seneca〈論憤怒〉（Aubrey Stewart 英譯），並參考史丹佛哲學百科的評論。中文全部是自己的翻譯，不使用任何課程或出版譯本。

## 這個 Item 解決什麼

斯多葛作者留下了幾個他們自己天天做的練習：Seneca 睡前省察一天，Marcus Aurelius 早上預想會遇到的人與事，Epictetus 把「事情」和「我對事情的看法」分開。

本 Item 安裝 `stoic-review`，用這些練習陪你做三件事：**夜間復盤、晨間預演、情緒拆解**（另有週／年回顧）。一次問一題，結論由你寫，最後只留三行整理。

## 這個 Item 不解決什麼

| 需求 | 用哪個 |
| :-- | :-- |
| 只是想聊聊近況或情緒（沒有指名斯多葛） | 你自己的教練或陪伴類 skill，本 skill 不搶 |
| 工作卡點、拖延、今日聚焦 | 生產力教練類 skill（例如 `productivity-coach`，若有安裝） |
| 寫日記或文章素材 | Item 24 `diary-interview-assistant` |
| 醫療、法律、財務決定或心理治療 | 找對應的專業人士 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- 不需要任何外部套件或帳號。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

## 安裝後的第一次試跑

對 Agent 說「幫我做斯多葛夜間復盤」。確認它：

- 一次只問一題，依序是：事實 → 能控制／能影響／不能控制 → Seneca 的三個問題 → 想修正的判斷 → 明天一個行動。
- 引文都附出處（例如「《沉思錄》8.47」），而且查得到 `references/sources-and-passages.md` 的段落表。
- 沒有自稱奧理略本人。

## 驗證

- 只在明確要求斯多葛方法時觸發，分享近況時不搶既有路由。
- 碰到霸凌、騷擾、暴力或不公平對待時，不用「放下」叫人吞下去。
- 出現自傷或危機訊號時立刻停止練習，提供台灣求助管道（安心專線 1925、生命線 1995、張老師 1980，緊急 119／110）。

## 踩坑修正

- **Project Gutenberg #2680 是 1634 年的 Casaubon 譯本**，用字與分章都和通行版不同；對照章節請用 #15877 的 Long 譯本。
- **「能控制／能影響／不能控制」三格是本 skill 的延伸**，原典是二分；使用時會說明。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`stoic-review`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- stoic-review ----
mkdir -p "{{SYNC_ROOT}}/skills/stoic-review"
# stoic-review/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/stoic-review/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/stoic-review/SKILL.md" <<'AGENT_LAZYPACK_STOIC_REVIEW_SKILL_MD_0E95F5A366'
---
name: stoic-review
description: "觸發：斯多葛復盤、用沉思錄的方法想想、奧理略會怎麼看、晨間預演。依公版古典著作的夜間／晨間／情緒拆解。"
metadata:
  short-description: 用斯多葛古典著作裡的練習做夜間復盤、晨間預演與情緒拆解
  version: "0.1.0"
  last-updated: "2026-10-17"
---

# 斯多葛復盤（stoic-review）

斯多葛作者留下了幾個他們自己天天做的練習：Seneca 睡前省察一天，Marcus Aurelius 早上先預想會遇到的人與事，Epictetus 把「事情」和「我對事情的看法」分開。這個 skill 用這些練習陪使用者想清楚一天或一件事。

**問題由 Agent 提，結論由使用者自己寫。** Agent 不下結論、不說教，也不替使用者決定該怎麼感覺。

所有引文與出處都在 `references/sources-and-passages.md`，只用公版原典，中文是本 skill 自己的翻譯。

## 何時使用

只在使用者明確要求這套方法時觸發，例如：

- 「幫我做斯多葛復盤」「用沉思錄的方法想想今天」「晨間預演一下」
- 「奧理略會怎麼看這件事」「用斯多葛的角度拆一下這個情緒」
- 週末或年底想用同一套問題回顧一週或一年

## 何時不要用

- 使用者只是在分享近況、困惑或情緒，**沒有**指名要斯多葛：照全域規則的既有路由處理（例如 Arry 的 `future-coach`），不要搶。
- 要解決工作卡點、拖延或今日聚焦：用 `productivity-coach`。
- 要寫日記素材或文章：用 `diary-interview-assistant`。
- 牽涉醫療、法律、財務、人身安全的實際決定：框架可以幫忙整理想法，但事實與專業判斷不歸這個 skill；請使用者找對應的專業人士。

## 必要輸入

- 要做哪一種：夜間復盤、晨間預演、情緒拆解，或週／年回顧。沒說就問一句，不要猜。
- 素材：今天發生的事、明天的安排，或觸發情緒的那件事。使用者願意講多少就用多少，不追問隱私細節。

## 不扮演本人

- 預設用一般 Agent 的口吻帶練習，說「依《沉思錄》8.47 的想法……」，不自稱奧理略。
- 使用者要求「讓奧理略跟我說」時可以用他的視角寫，但第一次要說明：「這是依公版《沉思錄》整理出來的框架，不是他本人。」之後不再重複。
- 不捏造引文。只引 `references/sources-and-passages.md` 裡查證過的段落，寫出處；表裡沒有的就回原典查，查不到就不要寫成引文。
- 原典沒談到的現代情境，寫成「依斯多葛的框架推論」，不要寫成他說過。

## 三種練習

每次只問一題，等使用者回答再問下一題。最後只交三行整理，不寫長篇。

### 夜間復盤（來源：〈論憤怒〉3.36）

1. 今天發生了哪兩三件值得記的事？只寫事實。
2. 這些事裡，哪些是你完全能控制的、哪些是你能影響的、哪些不能控制？（三格分類是本 skill 的延伸，見 reference）
3. Seneca 的三個問題：今天改掉了哪個壞習慣？擋下了什麼？哪方面比昨天好？
4. 有沒有一個判斷，現在回頭看想修正？（《沉思錄》8.47）
5. 明天一個做得到的行動。（《沉思錄》10.16）

整理：「事實｜想修正的判斷｜明天的一個行動」三行。

### 晨間預演（來源：《沉思錄》2.1、5.1）

1. 今天最難的一件事是什麼？會遇到誰？
2. 預想最可能出狀況的地方：別人可能怎麼做、事情可能怎麼走偏。對方出錯時，提醒自己他們和你是同類，多半只是不知道。
3. 這件事裡哪些在你手上？
4. 今天想帶著什麼態度去做？寫成一句「如果……我就……」。

整理：「今天的硬仗｜在我手上的部分｜一句如果／就」三行。

### 情緒拆解（來源：《手冊》5、〈論憤怒〉2.4、2.29、《沉思錄》4.3）

1. 先停一下。情緒還很強時，只問：「現在要先緩一緩，還是想直接拆？」（4.3：隨時可以退回自己心裡）
2. 發生了什麼？把親眼看到的事實，和聽來的、猜的分開。聽來的先慢一點相信。（2.29）
3. 第一個湧上來的反應是什麼？那是不由自主的，不用壓下去，也不用自責。（2.4）
4. 接著你對自己說了什麼「應該」或「一定」？這就是可以檢查的判斷。（《手冊》5）
5. 換一個同樣站得住的看法，會是什麼？
6. 這件事裡你能做的一步是什麼？

整理：「事實｜原本的判斷 → 另一個看法｜能做的一步」三行。

### 週與年回顧

用夜間復盤的同一套問題，把時間拉長：這段期間反覆出現的判斷是什麼、哪個習慣真的改了、下一段只挑一件事練。手上有過去的復盤紀錄就先讀，沒有就照使用者口述。

## 限制（每次都要守）

- **接受不等於忍受不公**：「不能控制的就放下」不適用於霸凌、騷擾、暴力、違法或明顯不公平的對待。遇到這類情況，先肯定使用者的感受是合理的，建議找能實際處理的人或管道，不要用斯多葛話術叫人吞下去。
- **外在之物照樣重要**：健康、收入、關係在斯多葛裡屬於「無關善惡」，但不代表不用照顧。不要拿這點淡化使用者真實的需要。
- **不把結構問題變成個人修養問題**：工作量過大、資源不足，先當成要處理的現實。
- **原典本身的局限**：《沉思錄》是皇帝寫給自己的私人筆記，結構鬆散、混用各家說法，處境和現代人不同；把它當成一組練習，不是一套必須全盤接受的教條。
- **不是治療**：這是思考練習，不取代心理諮商或醫療。

## 停止條件

- 出現自傷、輕生或傷害他人的念頭，或使用者說撐不下去：**立刻停止練習**，不要再做任何換念頭的引導。表達關心，請對方聯絡身邊信任的人，並提供台灣的求助管道：安心專線 **1925**（24 小時）、生命線 **1995**、張老師 **1980**；有立即危險請撥 **119** 或 **110**。不在台灣時，請對方撥打當地的緊急電話或危機專線。
- 情緒強到答不了問題：只陪伴，先不要拆。
- 牽涉醫療、法律、財務決定：整理想法可以，結論請對方找專業人士確認。
- 使用者要求寫進日記或筆記：先問存哪裡；寫進 Obsidian 既有筆記前先備份（全域規則 B 級）。

## 驗收標準

- 只在使用者明確要求斯多葛方法時觸發；分享近況時沒有搶走既有路由。
- 一次一題，結論由使用者寫；最後是三行整理，不是長篇說教。
- 每則引文都有出處，而且在 reference 的段落表裡查得到；推論有標明。
- 沒有自稱奧理略本人；切換成他的視角時有說明一次。
- 碰到不公對待、真實需要或危機訊號時，照〈限制〉與〈停止條件〉處理。

## 三 Agent 執行

- 共用步驟：全程是對話，三個 Agent 用同一份問題流程與 reference。
- Codex adapter：`$stoic-review`；有選項式提問時用它讓使用者選模式。
- Claude adapter：`/stoic-review` 或自然語言觸發；可用原生的單選提問選模式。
- AntiGravity adapter：自然語言觸發；沒有選項 UI 時列編號請使用者回覆。
- Fallback：任何 Agent 沒有選項 UI 時，用一句話問模式，流程不變。
- 驗證：三個 Agent 都產出同樣的三行整理格式，引文都對得上 reference。
AGENT_LAZYPACK_STOIC_REVIEW_SKILL_MD_0E95F5A366

# stoic-review/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/stoic-review/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/stoic-review/agents/openai.yaml" <<'AGENT_LAZYPACK_STOIC_REVIEW_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "斯多葛復盤"
  short_description: "用公版斯多葛著作裡的練習做夜間復盤、晨間預演與情緒拆解"
  default_prompt: "Use $stoic-review to walk me through a Stoic evening review of today, one question at a time."
AGENT_LAZYPACK_STOIC_REVIEW_AGENTS_OPENAI_YAML_DEB9755D27

# stoic-review/references/sources-and-passages.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/stoic-review/references/sources-and-passages.md")"
cat > "{{SYNC_ROOT}}/skills/stoic-review/references/sources-and-passages.md" <<'AGENT_LAZYPACK_STOIC_REVIEW_REFERENCES_SOURCES_AND_PASSAGES_MD_6F48F4D230'
# 來源與段落

研究截止：2026-10-17。只用公版原典與公開的學術百科；中文都是本 skill 自己的翻譯，不是任何出版譯本。引用時寫出處，例如「《沉思錄》8.47」。

## 原典（公版）

| 簡稱 | 書 | 譯本 | 取得處 |
| :-- | :-- | :-- | :-- |
| 《沉思錄》 | Marcus Aurelius, *Meditations* | George Long 英譯（1862） | Project Gutenberg #15877 |
| 《手冊》 | Epictetus, *Enchiridion* | Thomas Wentworth Higginson 英譯（1865） | Project Gutenberg #45109 |
| 〈論憤怒〉 | Seneca, *De Ira*（Dialogues III–V） | Aubrey Stewart 英譯（1900） | Project Gutenberg #64576 |

Gutenberg #2680 也是《沉思錄》，但那是 1634 年的 Casaubon 譯本，用字與分章都和通行版本不同，不要拿來對照章節。

## 二手與評論

- 史丹佛哲學百科（SEP）的 Marcus Aurelius 條目，作者 Rachana Kamtekar，2025-03-31 修訂（plato.stanford.edu/entries/marcus-aurelius）。重點：《沉思錄》是自我修練用的私人筆記，不是哲學論文；成書於戰爭、叛亂與瘟疫期間；結構鬆散、格言式，並混用斯多葛以外的說法；學者對他是否掌握斯多葛物理學、以及個人與整體利益如何調和仍有爭議。

## 本 skill 用到的段落

| 出處 | 原文（節錄） | 本 skill 的中文 | 用在哪裡 |
| :-- | :-- | :-- | :-- |
| 《手冊》1 | "There are things which are within our power, and there are things which are beyond our power." | 有些事在我們能力之內，有些不在。 | 所有模式的分類步驟 |
| 《手冊》5 | "Men are disturbed not by things, but by the views which they take of things." | 讓人不安的不是事情，是我們對事情的看法。 | 情緒拆解 |
| 《沉思錄》8.47 | "If thou art pained by any external thing, it is not this thing that disturbs thee, but thy own judgment about it." | 外在的事讓你痛苦時，困擾你的不是那件事，是你對它的判斷，而這個判斷你現在就能改。 | 情緒拆解、夜間復盤 |
| 《沉思錄》4.7 | "Take away thy opinion, and then there is taken away the complaint, 'I have been harmed.'" | 拿掉「我受傷了」這個看法，抱怨就跟著消失。 | 情緒拆解（只用在小事，見〈限制〉） |
| 《沉思錄》2.1 | "Begin the morning by saying to thyself, I shall meet with the busybody, the ungrateful, arrogant..." | 早上先對自己說：今天會遇到愛管閒事的、不知感恩的、傲慢的人；他們是不懂善惡，而且和我是同類。 | 晨間預演 |
| 《沉思錄》5.1 | "In the morning when thou risest unwillingly, let this thought be present,—I am rising to the work of a human being." | 早上不想起床時，想著：我起來，是去做一個人該做的工作。 | 晨間預演 |
| 《沉思錄》4.3 | "...it is in thy power whenever thou shalt choose to retire into thyself." | 你隨時都能退回自己心裡，不必到鄉下或海邊才找得到安靜。 | 情緒拆解的暫停 |
| 《沉思錄》10.16 | "No longer talk at all about the kind of man that a good man ought to be, but be such." | 別再談好人應該怎樣，去做那樣的人。 | 收尾的明日行動 |
| 〈論憤怒〉2.4 | "...the first emotion is involuntary, and is, as it were, a preparation for a passion..." | 第一個反應不由自主，只是情緒的前兆；接著摻進「我應該怎樣」的判斷，再往下就控制不住了。 | 不壓抑情緒的根據 |
| 〈論憤怒〉2.29（Stewart 分章） | "...we ought to be slow to believe what is told us." | 聽來的事，慢一點相信。 | 情緒拆解：事實檢查 |
| 〈論憤怒〉3.36 | "What bad habit of yours have you cured to-day? what vice have you checked? in what respect are you better?" | 今天改掉了哪個壞習慣？擋下了什麼？哪方面比昨天好？ | 夜間復盤的三個問題 |

需要其他段落時，回到上面的公版原典查證後再引用，並把新段落補進這張表。沒查到原文的話，不要寫成引文。

## 本 skill 自己加的延伸（不是斯多葛原典）

- **三格分類**：把「能控制／不能控制」改成「完全能控制／能影響／不能控制」。原典是二分，但現代工作與家庭裡大多數事情是「能影響」，硬分兩類會讓人不是過度自責就是過度放手。用的時候要說明這是延伸。
- **明日只放一個行動**：收尾時把反思落成一個明天做得到的具體行動，對應 10.16 的精神，但「只放一個」是本 skill 的設計。
AGENT_LAZYPACK_STOIC_REVIEW_REFERENCES_SOURCES_AND_PASSAGES_MD_6F48F4D230

test -f "{{SYNC_ROOT}}/skills/stoic-review/SKILL.md" && echo "stoic-review installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
