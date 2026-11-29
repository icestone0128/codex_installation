# 33-Audio-to-Markdown-Skill-安裝

> 來源：`{{DOWNLOADS_DIR}}/audio-to-md-安裝包_v1.2.0.zip`。原始本機引擎是 faster-whisper `large-v3-turbo`；現行安裝版已升級為 v1.3.0，自動採 Groq 優先、faster-whisper 備援。

## 用途

這個 Skill 讓 Codex 協助處理影音轉逐字稿工作流：

- Phase 1 正式轉錄先用 Groq Whisper；Groq 無法使用或素材要求 local-only 時，自動改用本機 faster-whisper，把音訊或影片轉成 Markdown 逐字稿知識庫。
- 明確區分 Phase 1 轉錄與 Phase 2 AI 校稿、摘要、重點整理。
- 對長稿採用分檔與逐段校稿，避免 AI 把逐字稿縮成摘要。
- 支援會議、訪談、podcast、課程、Zoom 錄影與其他影音來源。
- 支援同一音檔的本機 Whisper / Groq 品質比較。
- 內嵌完整 Python 腳本、執行紀錄與踩坑，方便其他人用 LazyPack repo 重建同樣效果。

## 引擎優先序

1. Phase 1 正式轉錄一律先用 Groq `whisper-large-v3-turbo`。
2. 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材明確要求 local-only 時，立即改用本機 faster-whisper `large-v3-turbo`，不要反覆重試 Groq。
3. 若使用者或專案已同意 Groq 雲端上傳，可沿用該決定；尚無決定時只確認一次。
4. 兩種引擎只影響 Phase 1；產出 Markdown 後，Phase 2 校稿、摘要、自檢與另存 `_校稿.md` 的流程完全相同。

Groq 需要 `GROQ_API_KEY` 或 `{{SECRETS_DIR}}/groq_api_key`。每次交付要記錄實際引擎；若 fallback，另記 Groq 失敗原因。

## 本機引擎安裝狀態

共用自動路由與本機備援由安裝包內的 `install.sh` 安裝，固定路徑如下：

```text
{{CODEX_HOME}}/audio-to-md/
{{CODEX_HOME}}/audio-to-md/audio-to-md
~/Desktop/轉逐字稿.command
```

安裝器會建立 Python venv、安裝 `faster-whisper`，並下載
`large-v3-turbo` 模型；同時把 `audio-to-md` launcher 指向
`audio_to_md_auto.py`。本機 Whisper 轉錄不需要 API key，也不消耗 LLM
token；它現為 Groq 無法使用時的正式備援。

Groq 路線使用 Skill package 內的 `scripts/audio_to_md_groq.py`；本機引擎保留為第一備援。

## 使用方式

正式轉錄只需呼叫同一個 `audio-to-md` 入口；它先執行 Groq，符合 fallback
條件時自動改用本機 faster-whisper，並輸出實際使用的引擎與 fallback
原因。

桌面操作：雙擊 `轉逐字稿.command`，把影音檔拖進視窗後按 Enter。它也會
呼叫相同 Groq-first 自動路由；輸出會在原始檔旁邊，檔名通常是
`*_逐字稿知識庫.md` 或長稿分段檔。

正式手動方式：

```bash
audio-to-md "/path/to/audio-or-video.mp4"
```

不能上傳的素材（機密、個資、課程原音、他人聲音）一律加 `--local-only`：它會無視 `--allow-cloud`、環境變數和常駐的雲端同意檔，只走本機 faster-whisper，第一行會印 `local-only=yes upload=no`：

```bash
audio-to-md "/path/to/audio-or-video.mp4" --local-only
```

長稿（預設超過 35 分鐘）兩條路線都會自動分檔；校稿完成後跑 `scripts/check_proofread.py <原稿> <校稿>` 自檢（時間戳行數、字數、每段掉超過 10% 就重做），通過才交付。模型參數是 `--local-model`、`--groq-model`。

只有在診斷或品質比較時才直接呼叫 `audio_to_md_groq.py` 或
`audio_to_md.py`；一般工作流不要繞過自動路由。拿到 Markdown 後，再交給
當前 Agent 使用 `audio-to-md` skill 做 Phase 2：校稿、段落摘要、全篇重點
與自檢。這部分不分本機 Whisper 或 Groq。

## 執行紀錄與踩坑

安裝完成後請閱讀：

```text
{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md
```

其中保存：

- `install.sh` 實際安裝過程。
- 本機 Whisper 與 Groq 的實測指令與比較。
- `audio_to_md.py`、`audio_to_md_groq.py` 的 Python 內嵌方式。
- Groq API key、雲端上傳、segments 差異、LazyPack 內嵌與 Groq-first fallback 等踩坑紀錄。

### 2026-11-30 更新：兩條路線的校稿規則統一

- Groq 路線產生的逐字稿骨架，以前附的校稿規則比本機路線少（缺「一次回覆只交一段」、依句中角色挑專有名詞、沒有上網查的工具時全部標記、修改紀錄格式）。現在兩條路線共用 `audio_to_md_split.py` 的同一段規則，只有「文字從哪來」那幾句不同。
- Groq 路線跑完也會印下一步提示和 `[DONE]` 行。
- 舊版啟動器的 `--model`（等於 `--local-model`，只影響本機路線）和 `--auto` 照樣接受。
- Windows 安裝完成的說明改成「把影音檔拖到 `transcribe.bat` 上放開」，SKILL.md 補〈解除安裝〉。

## 注意事項

- Phase 1 正式轉錄預設 Groq；沒有既有雲端上傳決定時先確認一次，Groq 無法使用或素材要求 local-only 時改用 faster-whisper。
- 本機 Whisper 不上傳檔案；Groq 會上傳音訊/影片並需要 API key。
- 中文本機 Whisper 建議使用 `large-v3-turbo`，不要降級成 small/base。
- Phase 2 校稿不得刪除、合併或改寫逐字主體；只能做簡繁、確證錯字、標點、斷句與專名查證留痕。
- 長稿一次只處理一個 part 或一個時間段，避免輸出上限造成摘要化。

## 安裝三 Agent 共用 Skill

先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾；預設通常是 `{{HOME}}/.codex`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`audio-to-md`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- audio-to-md ----
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md"
# audio-to-md/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366'
---
name: audio-to-md
description: "要把錄音、podcast、會議、訪談、演講或課程錄影轉成帶時間戳的逐字稿 Markdown 時使用。"
---

# audio-to-md Skill

把「影音的聲音」變成「可檢索、整理好的文字知識庫」。
**核心理念（指揮 AI 的分工）**：聽打＝機械活 → 正式轉錄優先用 **Groq Whisper**；只有 Groq 無法使用或素材要求 local-only 時，才改用 **本機 faster-whisper**；
校稿、理解、抓重點＝判斷活 → 交給 **當前 Agent（Phase 2，花少量 token）**。把對的工序派給對的工具。

**和家族的分工：**
- `doc-to-md` → 文字檔的文字 ｜ `vlm-to-md` → 圖的視覺 ｜ **`audio-to-md` → 影音的聲音**

**兩階段架構（與家族一致）：**
- **Phase 1 auto router**：正式入口固定使用 `audio_to_md_auto.py`。它先呼叫 `audio_to_md_groq.py`；Groq 無法使用時，自動呼叫 `audio_to_md.py`，不再由人工挑錯入口。
- **Phase 1A（Groq 優先）**：`audio_to_md_groq.py` 使用 Groq `whisper-large-v3-turbo` 產生 Markdown 骨架、原始 JSON 與 manifest，長稿分檔與 🔸 低信心標記和本機路線相同。只要使用者／專案已有雲端上傳同意，且 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key` 可用，就直接使用，不必每次重問。**素材不能上傳時一律加 `--local-only`**（見下節）。
- **Phase 1B（本機 fallback）**：Groq 缺少／無效 key，發生 API、網路、額度、模型或上傳失敗，或加了 `--local-only` 時，`audio_to_md.py` 使用 faster-whisper `large-v3-turbo` 產生同樣的帶時間戳逐字稿骨架。優點是免費、0 token、0 API key、不上傳。
- **Phase 2（當前 Agent、花少量 token）**：校稿（簡繁→繁中、錯字、標點、斷句）＋填段落摘要＋抓全篇重點／待辦／金句。Codex、Claude、AntiGravity 都使用同一套驗收契約；**不需要付費 ASR、不需要 API key。**

> **⚠️ 比 doc-to-md 多一步：要先下載 Whisper turbo 模型（約 1.5GB）。** 安裝程式會幫忙預先下載。
> **中文一律用 `large-v3-turbo`，不要降級成 small/base**——小模型中文會糙到連校稿都救不回（這是品質底線）。弱機只是慢一點，照樣用 turbo。
> **安裝建議使用 Python 3.12。** Mac 舊系統上 Python 3.13+ 可能遇到 onnxruntime / faster-whisper wheel 相容性問題；安裝器會自動避開。

## 引擎優先序：Groq → faster-whisper

正式 Phase 1 固定依下列順序執行：

1. **Groq Whisper**：使用者／專案已接受雲端上傳，且 key 可用時，直接使用 `whisper-large-v3-turbo`。
2. **faster-whisper**：Groq 無法使用時，自動 fallback 到本機 `large-v3-turbo`，不必為 fallback 再次詢問。素材不能上傳不是 fallback：要一開始就加 `--local-only`，router 不會自己判斷素材能不能上傳。

Groq 無法使用包含：

- `GROQ_API_KEY` 與 `~/.codex/secrets/groq_api_key` 都不存在，或 key 驗證失敗。
- Groq API、網路、額度、模型或服務暫時不可用。
- 音訊壓縮後仍超過上傳限制，或上傳／轉錄失敗。
- 使用者明確要求本機、離線、0 API key，或素材被標記為不可上傳（這時要加 `--local-only`，見下節）。

若使用者／專案從未同意雲端上傳，在第一次使用 Groq 前只確認一次；拒絕或無法確認時直接使用 faster-whisper。不要為同一次 Groq 失敗反覆重試或阻塞任務；fallback 後回報實際使用的引擎與失敗原因（router 會印 `fallback=faster-whisper reason=groq-exit-N: <Groq 的錯誤訊息>`，照抄這行的原因）。

### 不能上傳的素材：一律加 `--local-only`

- 安裝時同意過雲端上傳的電腦，會有常駐同意檔 `~/.codex/audio-to-md/cloud-upload-approved`（Windows：`%USERPROFILE%\.audio-to-md\cloud-upload-approved`）。有這個檔時，**不加任何旗標，auto 也會直接上傳到 Groq**；拖檔啟動器同樣照這個檔走。
- 學生、家人、客戶的錄音、未公開會議、使用者說「不要上傳／只用本機」，或專案規則標成不可上傳的素材：改用指令並加 `--local-only`，不要用拖檔。`--local-only` 只跑本機 faster-whisper，會無視 `--allow-cloud`、`AUDIO_TO_MD_ALLOW_CLOUD` 與常駐同意檔；跑起來第一行印 `local-only=yes upload=no`。
- 既有的 `--engine faster-whisper` 也只走本機；`--local-only` 多一層保護：和 `--engine groq` 一起用會直接報錯，不會誤傳。
- 常駐同意檔保留，不要替使用者刪；要停用預設上傳，由使用者自己移除那個檔。

兩種引擎只影響 Phase 1 的「文字從哪裡來」。一旦產生 Markdown 骨架，Phase 2 的所有後續流程完全相同：逐字主體保留、簡繁/錯字/標點/斷句、段落摘要、全篇重點、自檢、另存 `_校稿.md`，不可因為來源是 Groq 就改成字幕工作流或影片上架工作流。

實測參考（一段 14 秒本人參考錄音 `ref_voice.wav`）：本機 Whisper 產生 4 個 segments，內容完整但簡體，且把「清楚發音」誤聽成「清除發音」；Groq 產生 1 個 segment / 55 words，直接繁中且正確輸出「清楚發音」。這段短中文乾淨錄音與後續固定語料測試都支持 Groq 作為速度優先的正式路線；faster-whisper 保留為可靠的本機 fallback。

## 可攜化與踩坑紀錄

維護、安裝、同步 LazyPack，或需要重現本次本機 Whisper / Groq 比較時，先讀：

- `references/execution-notes.md`

這份文件保存：

- 目前 `install.sh`（v1.4.0）的安裝結果，以及舊版 v1.2.0 安裝包的歷史紀錄。
- `audio_to_md_auto.py`、`audio_to_md.py`、`audio_to_md_groq.py`、`audio_to_md_split.py`、`check_proofread.py` 的 LazyPack 內嵌方式。
- 本人參考錄音 `ref_voice.wav` 的本機 Whisper / Groq 實測輸出與比較。
- Groq-first、faster-whisper fallback 的優先序與失敗條件。
- Groq API key、雲端上傳、segments 顆粒度、Python heredoc 內嵌等踩坑。

---

## Agent Execution Notes：Phase 1 必須在可執行本機 runtime 的環境跑

> **鐵則**：Phase 1 必須能讀取本機素材並執行 launcher；只有 Groq
> fallback 才需要本地 Whisper turbo 模型（約 1.5GB）。任一 Agent 如果
> 不能讀取本機路徑或不能執行 Terminal，就改用使用者電腦上的已安裝
> launcher。上傳到對話不等於沙箱可執行 Phase 1。

**絕對禁止的行為（會讓工具看起來壞掉、白繞一圈，正是 v1.0.3／v1.0.5 學員的鬼打牆）：**
- ❌ 不要在沙箱裡 `pip install faster-whisper` ＋ 跑轉錄 ＋ 下載模型——**幾乎必然卡在 HuggingFace 被封、模型載不下來**。
- ❌ 不要因為「使用者把檔案上傳了」就以為可以在沙箱轉。**上傳到對話 ≠ 能在沙箱做 Phase 1**，模型一樣下載不了。
- ❌ 不要說「我幫你產生 audio_to_md.py」「我重寫一個腳本」——本機已用安裝包裝好引擎，別重造。

**可直接執行的條件**：當前 Codex、Claude Code 或 AntiGravity 環境可使用本機終端、可讀取素材路徑，且有充足網路與磁碟空間時，可直接跑下方 bundled 腳本。否則使用專案或全域技能 `scripts/` 裡的 launcher，不因 Agent 不同改變產出格式。

### 該回給使用者什麼（Windows，最重要）

學員多半非技術背景，**首選「拖檔」、不要叫他打指令**。若正在標準四盒專案中工作，且專案已放置 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`，優先請使用者用專案內啟動器；否則用全域技能 `audio-to-md/scripts/` 裡的拖檔啟動器（Windows `transcribe.bat`、Mac `transcribe.command`）。安裝器不會自動在桌面放圖示；Windows 想放桌面可另跑 `scripts/place_desktop_launcher.ps1`。**素材不能上傳時不要用拖檔**，改用下方〈不能上傳的素材〉的 `--local-only` 指令。

例如使用者說：
> 幫我把這段影片轉成逐字稿知識庫：C:\Users\USER\OneDrive\Desktop\meeting.mp4
> （或：直接上傳了影片檔）

應回覆（**繁中、步驟化、首選拖檔**）：
```text
這段轉錄要在你自己的電腦上跑（免費、不花 token），我這邊的沙箱載不到語音模型。最簡單的做法：

【方法一 · 拖檔（推薦，不用打字）】
1. 如果這是專案素材，先到專案的 `200_Reference/scripts/` 找啟動器；找不到時，打開安裝包（全域技能 audio-to-md）的 scripts 資料夾，用 transcribe.bat（或桌面上的「🎤 拖檔轉逐字稿」，如果你放過）。
2. 把你的影片（meeting.mp4）直接拖到這個圖示上放開。
3. 等它跑完（第一次會久一點），它會自動打開輸出資料夾。
4. 把資料夾裡的「*_逐字稿知識庫.md」拖回來給我，我接著做校稿、段落摘要、全篇重點。

【方法二 · 貼指令（如果找不到圖示）】
開「命令提示字元」貼這行（路徑換成你的影片）：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "C:\Users\USER\OneDrive\Desktop\meeting.mp4"

這段錄音不能上傳到雲端（例如學生或客戶的錄音）時，不要拖檔，改貼：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "C:\Users\USER\OneDrive\Desktop\meeting.mp4"

找不到 audio-to-md.bat，代表本機引擎還沒裝 → 先去你下載的安裝包資料夾，雙擊 install.bat 裝一次（只需一次），再回到方法一。
```

### Mac

```text
這段轉錄要在你自己的 Mac 上跑（免費、不花 token）。
最簡單：如果專案有 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`，先雙擊專案內啟動器，把影片拖進視窗按 Enter；否則雙擊全域技能 audio-to-md/scripts/ 裡的 transcribe.command。
或開 Terminal 貼：audio-to-md "/Users/你/Desktop/meeting.m4a"
（找不到 audio-to-md 指令時改貼：~/.codex/audio-to-md/audio-to-md "/Users/你/Desktop/meeting.m4a"）
錄音不能上傳到雲端時，不要拖檔，改貼：audio-to-md --local-only "/Users/你/Desktop/meeting.m4a"
跑完把輸出的「*_逐字稿知識庫.md」傳回來給我做 Phase 2。
兩個指令都找不到 → 先到全域技能 audio-to-md/scripts/ 跑一次 install.sh。
```

> 拿到使用者傳回的 `*_逐字稿知識庫.md` 後，直接進 Phase 2（校稿、段落摘要、全篇重點），**不需要原始音訊／影片**。

---

## Step 1 — 找到本機啟動器（無 Terminal 權限時的共用 fallback）

### 本機啟動器（安裝包 install.bat / install.sh 已裝好）
- **專案內 Mac 拖檔**：標準四盒專案可優先使用 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`（專案裡的複本會改用下面的指令啟動器）
- **Windows 拖檔**：全域技能 `scripts\transcribe.bat`（安裝器另存一份在 `%USERPROFILE%\.audio-to-md\transcribe.bat`；`place_desktop_launcher.ps1` 可把它放到桌面成「🎤 拖檔轉逐字稿.bat」）
- **Windows 指令啟動器**：`%USERPROFILE%\.audio-to-md\audio-to-md.bat`
- **Mac 拖檔**：全域技能 `scripts/transcribe.command`（雙擊；和 router 在同一個資料夾，直接用主版本）
- **Mac 指令**：三 Agent 共用指令 `audio-to-md`（在 `~/.local/share/agent-tools/python-tools/bin/`；shell 沒載入時先 `source ~/.config/agent-tools/python-tools.env`），背後是 `~/.codex/audio-to-md/audio-to-md`。從技能資料夾安裝時，這個啟動器直接指向主版本 `scripts/audio_to_md_auto.py`，主版本更新後不必重裝

都不存在 → 請使用者先跑安裝包的 `install.bat` / `install.sh`（只需一次），**不要在沙箱重新產生腳本**。

### 進階：bundled 腳本（Codex／Claude／AntiGravity 任一可用本機終端的環境）
```bash
# 先確認本機已有 faster-whisper 執行環境：~/.codex/audio-to-md/venv（沒有就跑一次 scripts/install.sh，
# 不要直接 pip install 到系統 Python）。router 走本機路線時會用共用指令 audio-to-md-python 的 venv。
# 已有雲端上傳同意（常駐同意檔或使用者這次說可以）：Groq 優先，失敗改本機
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>"
# 素材不能上傳：只用本機 faster-whisper
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>" --local-only
```
`--allow-cloud` 只在「沒有常駐同意檔、使用者這次明確說這段可以上傳」時才加，不當預設。
> ⚠️ 第一次會下載 turbo 模型（~1.5GB）。**只要在 Desktop／網頁沙箱，這條一定失敗，不要嘗試——改回上面的本機啟動器。**

---

## Step 2 — 執行 Phase 1（Groq-first，失敗自動本機備援）

學員端最簡單就是**拖檔啟動器**：標準四盒專案優先用 `200_Reference/scripts/` 內的專案啟動器；沒有專案啟動器時，用全域技能 `scripts/` 裡的 `transcribe.bat`（Windows）或 `transcribe.command`（Mac）。拖檔會照常駐同意檔決定是否上傳，**不能上傳的素材改用下面加 `--local-only` 的指令**。
要手動下指令時（本機啟動器，**不是沙箱**）：

```bat
:: Windows（路徑換成自己的檔；不加 -o 時輸出在影片旁）
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "<音訊或影片>"
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "<音訊或影片>"
```
```bash
# Mac（三 Agent 共用指令；找不到時用 ~/.codex/audio-to-md/audio-to-md）
audio-to-md "<音訊或影片>"
audio-to-md --local-only "<音訊或影片>"     # 素材不能上傳
```

共用 auto router（第一次使用且尚無既有雲端上傳同意時，先確認一次；同意了才加 `--allow-cloud`）：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" \
  "<音訊或影片>" \
  -o "<輸出資料夾>" \
  --language auto
```

Groq 只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm；其他格式（mov、mkv、mts、aiff、wma、aac、opus…）和超過 24 MB 的檔，會先用 ffmpeg 轉成 16kHz mono mp3 再上傳，暫存檔用完即刪。找不到 ffmpeg 時不上傳，直接改走本機。

成功時會輸出 `engine_used=groq` 或 `engine_used=faster-whisper`。Groq
成功的附加輸出包括：

- `*_groq_逐字稿知識庫.md`（長稿是 `*_groq_逐字稿知識庫_part1ofN.md`… 加 `*_groq_長稿校稿說明.txt`）
- `*_groq.json`
- `*_groq_manifest.json`

要先看會走哪條路線、傳了哪些參數、不實際上傳或轉錄，加 `--dry-run`。

若使用者要求比較兩個引擎，對同一個音檔各跑一次本機 Whisper 與 Groq，再對照：

- 是否有漏字或多字。
- 簡繁、標點與錯字數量。
- 時間戳顆粒度是否適合後續校稿。
- 是否可接受雲端上傳與 API 成本。

**輸入**：音訊（mp3/m4a/wav/flac/aac…）或影片（mp4/mov/mts/mkv/webm…，自動抽音軌）。

| 旗標 | 效果 |
|------|------|
| `--local-only` | **素材不能上傳時必加**：只用本機 faster-whisper，無視 `--allow-cloud`、環境變數與常駐同意檔 |
| `--engine faster-whisper` | 只走本機（`auto` 是 Groq 優先、失敗改本機；`groq` 只走 Groq） |
| `--allow-cloud` | 這次確認可以上傳到 Groq（沒有常駐同意檔時才需要） |
| `--local-model large-v3-turbo` | 本機模型，**預設、且建議固定用這個**（約 1.5GB，中文品質底線）。不要降級成 small/base |
| `--groq-model whisper-large-v3-turbo` | Groq 模型（預設） |
| `--language zh` | 指定語言（預設 `auto` 自動偵測） |
| `--beam-size 1` | 本機更快（預設 5 品質較好） |
| `--chunk-min 6` | 逐字稿每段約 N 分鐘（每段一個摘要空格） |
| `--split-min 35` | 超過 N 分鐘自動分檔（兩條路線都適用；`0` 關閉） |
| `--part-min 18` | 分檔時每檔約 N 分鐘 |
| `--device cpu` | 預設 cpu（跨平台）；有 NVIDIA 可 `cuda` |
| `--dry-run` | 只印路線與指令，不上傳、不轉錄 |
| `--model`、`--auto` | 舊版啟動器的寫法照樣接受：`--model` 等於 `--local-model`（只影響本機路線），`--auto` 不改變行為 |

得到一份 `*_逐字稿知識庫.md`（＋ `*_manifest.json`）。

---

## 長稿自動分檔（v1.2 — 治本「太長被 AI 摘要」）

**為什麼**：長稿一次貼進一則回覆會撞輸出上限，AI 會偷偷改用「摘要」交差（時間戳掉、內文被壓縮）。這是**架構問題、不是提示詞能解**——解法是把「隔離」放在 Phase 1 的輸出。

**行為**：轉錄時長**超過 35 分鐘**（`--split-min`）時，Phase 1 會自動把骨架切成多個 **約 18 分鐘**（`--part-min`）的短檔：`*_逐字稿知識庫_part1ofN.md`、`part2ofN.md`…＋一份 `*_長稿校稿說明.txt`（Groq 路線檔名多一段 `_groq`）。Groq 與本機兩條路線用同一支 `scripts/audio_to_md_split.py`，router 會把 `--split-min`／`--part-min` 傳給兩邊（`--dry-run` 可以看到）。短稿（≤35 分鐘）維持單檔、流程不變。關閉分檔：`--split-min 0`。

**Phase 2 怎麼校（重點：一檔一次）**：
- 一個 part 檔一次交給當前 Agent 校稿（校稿鐵律仍適用），校完跑 `check_proofread.py <part 原稿> <part 校稿> --final`，PASS 才**換下一個 part**；**不要一次貼多個 part**。
- 每個 part 都短到能在一則回覆裡完整吐完 → 結構上不會被摘要。
- 全部校完後，依 part 順序首尾相接＝完整逐字稿（時間戳連續，直接接）。

> 這對任何缺少 subagent 或檔案分段寫入能力的 Agent UI 尤其重要：物理隔離由 Phase 1 把長稿切成短檔，不依賴某一 Agent 的 context 上限。

## Step 3 — 當前 Agent 做 Phase 2（校稿＋摘要＋重點）

> [!danger] 校稿鐵律（最重要，違反就是學員回報的「太長被 AI 摘要、掉時間戳、內文被改寫」）
> 1. **逐字主體 100% 保留**：每個 `**[時間戳]**` 行都要留，內容一字不刪、不合併、不改寫、不潤飾。能動的只有：簡繁、確證錯字、補標點、合理斷句、（多人時）句首標講者。
> 2. **斷句的硬邊界（可機械驗證）**：「合理斷句」＝只能在原句插入標點或換行，**不得增、刪、換任何一個字**。語助詞與口頭禪（嗯、然後、就是、那個、對對對）、重複、口吃、語病一律原樣保留。判準：把校稿後該行的標點與換行全部移除，必須與原稿該行去標點後**逐字相同**（僅簡繁、確證錯字、查證專名例外）。不同＝你刪改字了＝違規。
> 3. **錯字的硬定義**：只限 Whisper 同音／形近誤聽（如 在/再、的/得、企業重心→勤業眾信）。說話者本人的重複、口吃、冗詞**不是錯字**，不得以「修錯字」名義刪改。
> 4. **禁跨行搬移**：斷句／標點只能在同一 `**[時間戳]**` 行內進行，不得把某行的文字移到別的時間戳行底下。
> 5. **🔸 不是刪改許可**：🔸 只代表該行可能有聽寫錯誤、要優先複核用字，處理權限與一般行完全相同——不得因「信心低」而刪除、濃縮或改寫整行；真的聽不清才標「（聽不清）」，不得自行補寫。
> 6. **必須分段、且一次只輸出一段**：用 Edit 逐段填，**一次 Edit／一次回覆只能涵蓋一個 `## ⏱ 時間段`**。嚴禁在同一次輸出裡塞兩個以上時間段的逐字主體（即使你覺得「一次做完比較快」）——一次多段＝撞長度上限＝被截斷成摘要，這就是 bug 根因本身。處理完一段就停下等下一輪。某段單次放不下時，明說「本段過長，拆 a/b 續做」，嚴禁靜默縮寫帶過。
> 7. **完工自檢（用腳本，不自己數）**：跑 `scripts/check_proofread.py <原稿> <_校稿.md>`。它檢查 (a) 校稿 `**[` 行數 **≥ 原稿**、**≥ 原稿開頭 YAML 的 `segments`**（分檔時就是該 part 的段數；不要拿 manifest.json 的全片總數比 part 檔），且每個時間戳都還在；(b) 逐字主體中文字數 **≥ 原稿 ×0.95**，任一 `## ⏱ 時間段` 掉 >10% 就判 FAIL，重做該段。講者標示、查證留痕、`⚠️ 專名待查證` 不計入字數。結果是 `RESULT=PASS` 才算通過。有共用 `python-tools-python` 時用它跑（內含 OpenCC，簡繁統一後才列逐字差異），否則用 `python3`。
> 8. **逐段四數字回報**：每做完一段就跑一次腳本，把該段那一行「原稿行數／校稿行數／原稿字數／校稿字數」回報給使用者，該段是 OK 才進下一段。腳本列出的 `DIFF`（增字、刪字、長度不同的換字）逐一確認是確證錯字或查證專名（要有留痕），不是就改回原字。
> 9. **交付順序鎖**：驗收唯一基準是「逐字主體」，不是摘要欄。必須先逐段完成全部時間段的逐字校稿並通過上述自檢，**最後**才填段落摘要與全篇重點，然後加 `--final` 再跑一次（佔位都換掉才會 PASS）。逐字未全段通過前就填摘要欄＝視為以摘要代替逐字＝未完成。

先把 `*_逐字稿知識庫.md` 複製成 `*_逐字稿知識庫_校稿.md`（原檔不動），在校稿檔上依裡面提示完成：

1. **校稿（兩層）**
   - **Layer 1 語感校稿（鐵律不變）**：簡體→繁體（台灣用語）、修錯字、加標點、合理斷句、多人時標講者。**禁止**憑空改寫或新增講者沒說的內容；聽不清標「（聽不清）」，**不要編**。
   - **Layer 2 專名查證（新增）**：語感層抓不到「自信地把生僻專名聽成同音常見詞」——替換後通順但事實錯（如 企業重心→勤業眾信、串上閒絲→川上賢司、Tina Selig→Seelig）。改用**語法角色**而非信心分數篩候選：
     - 句子主語且後接需要行為者的動詞（「XX 觀察到…」）
     - 後接稱謂／類別詞（XX 教授・公司・遊戲・書）
     - 前有「叫做」「就是」等引介
     - 你對其真實性沒高把握的人名/地名/品牌/書名/機構
     - 標了 🔸（Phase 1 低信心）的片段優先複核
     篩出候選（通常 5-20 個）→ 逐一 **WebSearch 查證**：
     - 查到更可信版本 → 修正並**留痕**：`（查證：原聽寫「企業重心」→「勤業眾信」）`
     - 查不到 → 保留原字 + 標 `⚠️ 專名待查證`，交使用者判斷
     - **無 WebSearch 可用 → 全部標 `⚠️ 專名待查證`，不要憑空猜改**
     > 關鍵：修正**必須有外部查證依據＋全程留痕**——不違背「禁止憑空編造」，只是補上「可查證後修正」這一塊。篩選用語法角色避免每個詞都搜尋浪費 token。
2. **段落摘要**：每個 `## ⏱ 時間段` 下的 `段落摘要` 空格，填 2-3 句重點 ＋ 4-8 關鍵字。
3. **全篇重點**：最後的 `重點 / 待辦 / 金句` 空格填好；沒有待辦就寫「無」，不要留著「（若有）」。`--final` 會擋下沒填或被整欄刪掉的摘要、關鍵字、重點、待辦、金句欄。

只替換 placeholder 內容；時間戳、段落標題不動。**長逐字稿一律分段處理（見上方鐵律），禁止單趟全文重寫。**
🔸 標記 = Phase 1 模型對該片段信心較低，請優先複核（含可能的聽寫錯誤）。
低信心**不是**刪除或精簡的理由——🔸 行同樣適用「逐字主體 100% 保留」，只能改同音錯字／查證專名（留痕），內容一字不可少。

---

## Step 4 — 存檔（不覆寫原檔，保留 ground truth）

校稿輸出到**新檔** `{主題}_逐字稿知識庫_校稿.md`，**不要覆寫 Phase 1 原檔**。原檔（含全部原始時間戳與字數）是自檢的唯一可信對照源——一旦覆寫，「逐字有沒有變少」就永遠驗不出來（`check_proofread.py` 遇到原稿和校稿是同一個檔會直接拒絕）。交付前跑：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" "<原稿.md>" "<原稿>_校稿.md" --final
```

`RESULT=PASS` 才算完成；回報時附上腳本的段落四數字與 RESULT 行。全部通過後，才可由使用者決定是否刪除原檔。

- **自適應專案收納 (Adaptive Project Path Routing)**: 當在標準四盒專案（含有 `100_Todo/`）下執行時：
  - **過程素材與臨時檔** 應置於相對路徑 `100_Todo/drafts/<任務名>/`。
  - **產出逐字稿與校稿成品** 應直接置於 `100_Todo/projects/<任務名>/` 底下，**不得建立額外的 `output/` 中間層**。
  - 執行 Phase 1 轉錄時，應指定輸出路徑旗標為 `-o 100_Todo/projects/<任務名>/`。

---

## 和家族串接（完整 RAG 進料）
一場「有投影片＋有講解」的課程錄影：
1. `audio-to-md` → 講解的逐字稿知識庫
2. `vlm-to-md`（投影片截圖的視覺）／`doc-to-md`（PDF、簡報檔、文件的文字）
3. 合併 → 聲音＋圖＋文字都進得了 RAG

---

## 疑難排解

| 問題 | 解法 |
|------|------|
| 沙箱裡 `pip install` / 下載模型失敗（HuggingFace 被封） | **預期內，別重試**。Desktop／網頁本來就轉不了。改請使用者在自己電腦用專案 `200_Reference/scripts/` 啟動器、全域技能 `scripts/` 的拖檔啟動器或指令啟動器跑 Phase 1 |
| 使用者貼了 `C:\...` 或 `/Users/...` 本機路徑，或直接上傳了影音檔 | 兩種都一樣：請他優先用專案 `200_Reference/scripts/` 啟動器；沒有專案啟動器時，再用全域技能 `scripts/` 的 `transcribe.bat`／`transcribe.command` 或指令啟動器產生 `*_逐字稿知識庫.md`，再傳回來做 Phase 2。**不要在沙箱嘗試轉錄** |
| 素材不能上傳到雲端 | 不要拖檔；改用指令加 `--local-only`（Mac `audio-to-md --local-only "<檔>"`，Windows `audio-to-md.bat --local-only "<檔>"`）。第一行要印出 `local-only=yes upload=no` |
| 拖檔啟動器說「找不到本機引擎」 | 本機 venv 或 router 不在。到全域技能 `audio-to-md/scripts/` 跑一次 `install.sh`（Windows `install.bat`）；新版啟動器會先找同資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md` |
| 安裝時提示 Python 不相容 | 請安裝 Python 3.12，關閉 Terminal/視窗後重跑 `install.sh` / `install.bat` |
| 第一次很久 | 在下載 turbo 模型（~1.5GB）；之後就快。請耐心等，不要因此改用小模型 |
| 轉錄字有點糙 | 正常，turbo 已是品質底線；剩下交由當前 Agent 依 Phase 2 契約校稿修正 |
| 本機 Whisper 與 Groq 哪個比較好 | 正式轉錄預設 Groq；它通常更快，繁中與標點也較接近可讀狀態。Groq 無法使用或素材要求 local-only 時，改用 faster-whisper |
| Groq 找不到 API key | 檢查 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`；不要把 key 寫進 repo、Obsidian 或聊天 |
| Groq 不能用於這段音訊 | 立即 fallback 到本機 faster-whisper，並回報 router 印出的 `reason=groq-exit-N: …`（key／API／網路／額度／模型／上傳的實際原因）；素材是 local-only 時一開始就該加 `--local-only` |
| 機器很慢/記憶體小 | 用 `--beam-size 1` 加速；`--compute-type int8` 已是預設。**仍維持 turbo 模型** |
| 影片轉不出聲音 | 確認影片有音軌；faster-whisper 內含 PyAV 可直接抽，不需系統 ffmpeg |
| 多人對話分不出講者 | Whisper 不做語者分離；Phase 2 由當前 Agent 依語氣／內容標講者 |
| 轉錄出的 MD 檔太短、只有十幾分鐘（或少於實際長度） | **檢查音訊下載的完整性**。這通常不是 Groq/Whisper 限制，而是下載腳本（如使用 `curl`）在下載大檔案時遇到網路中斷。但轉碼工具（如 `ffmpeg`）仍會成功將截斷後的檔案轉成 MP3 且不報錯。解法：在下載腳本中比對 `Content-Length` Headers 以確保檔案大小完全一致，或使用自動重試機制。 |

## 解除安裝

本機引擎可以整個移除，技能本身（共用主版本）不受影響，之後重跑安裝器就能裝回來。

- Mac：把 `~/.codex/audio-to-md/` 整個移到垃圾桶（裡面有 venv、啟動器與雲端上傳同意檔）。若安裝時在 `~/.zshrc`（或 `~/.bash_profile`、`~/.bashrc`）加過 `# audio-to-md` 那兩行 PATH，一併刪掉；有共用 loader 的電腦不會加這兩行。
- Windows：刪掉 `%USERPROFILE%\.audio-to-md\` 資料夾；桌面若有放 `transcribe.bat` 也一起刪。
- 本機模型（約 1.5 GB）在 HuggingFace 快取：`~/.cache/huggingface/hub/` 底下名稱含 `faster-whisper-large-v3-turbo` 的資料夾（Windows 在 `%USERPROFILE%\.cache\huggingface\hub\`）。其他工具也可能共用這個快取，確定沒在用再刪。
- Groq 的 API key 存在 `~/.codex/secrets/`，其他技能也會用到，解除安裝時不要刪。
AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366

# audio-to-md/references/execution-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2'
# audio-to-md 執行紀錄、Python 內嵌與踩坑

本文件記錄 `audio-to-md` 在 Codex、Claude、AntiGravity／LazyPack 中的實際整合方式（目前安裝器 v1.4.0；v1.2.0 安裝包的經過留在〈歷史〉）。目標是讓其他人使用 `codex_installation` LazyPack repo 時，能重建相同效果：Phase 1 正式轉錄 Groq-first，Groq 無法使用或素材要求 local-only 時 fallback 到本機 faster-whisper；產出 Markdown 後由當前 Agent 依同一套 Phase 2 校稿契約處理。

## 目前 Skill Package

全域 skill 實體：

```text
{{SYNC_ROOT}}/skills/audio-to-md/
```

必要檔案：

```text
SKILL.md
references/usage-guide.md
references/execution-notes.md
scripts/audio_to_md_auto.py      # 正式入口：Groq-first router，--local-only 只走本機
scripts/audio_to_md_groq.py      # Groq 路線
scripts/audio_to_md.py           # 本機 faster-whisper 路線
scripts/audio_to_md_split.py     # 兩條路線共用的長稿分檔（被上面兩支 import）
scripts/check_proofread.py       # Phase 2 完工自檢
scripts/requirements.txt
scripts/install.sh               # Mac / Linux
scripts/install.bat              # Windows
scripts/transcribe.command       # Mac 拖檔啟動器（要有執行權限）
scripts/transcribe.bat           # Windows 拖檔啟動器
scripts/place_desktop_launcher.ps1
tests/test_audio_to_md.py
```

LazyPack 可攜化文件：

```text
{{SETUP_REPO}}/200_Reference/lazy-pack/33-Audio-to-Markdown-Skill-安裝.md
```

## Phase 1 優先序

規則：

- 正式轉錄預設 Groq `whisper-large-v3-turbo`。
- 使用者／專案已有雲端上傳同意時，不必每次重問；尚未同意時只在第一次使用前確認。
- Groq 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即 fallback 到本機 faster-whisper `large-v3-turbo`。
- 同一次 Groq 失敗不要無限重試；fallback 後回報實際引擎與原因。
- 兩種引擎只影響「文字從哪裡來」；Markdown 產出後，Phase 2 完全相同。

## 目前的安裝方式（install.sh v1.4.0）

在全域技能資料夾執行：

```bash
bash "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh"
```

安裝結果：

```text
~/.codex/audio-to-md/venv/            # faster-whisper 執行環境
~/.codex/audio-to-md/audio-to-md      # 指令啟動器，直接指向主版本 scripts/audio_to_md_auto.py
~/.codex/audio-to-md/cloud-upload-approved   # 只有安裝時回答 y 才會建立（常駐雲端同意）
```

- 從技能資料夾安裝時**不再複製腳本**：啟動器指向主版本，主版本更新後不必重裝，也不會出現「安裝資料夾裡是舊版」的分岔。只有從 `skill.zip` 暫時解壓安裝時，才把 router、兩條路線、`audio_to_md_split.py`、`check_proofread.py` 複製到安裝資料夾。
- **不建立桌面檔**：Mac 的拖檔啟動器就是技能 `scripts/transcribe.command`（雙擊；它先找同資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md`，最後才找舊版留下的複本）。專案要放啟動器時，複製 `transcribe.command` 到 `200_Reference/scripts/`，它會改用指令啟動器。
- 有三 Agent 共用 loader（`~/.config/agent-tools/python-tools.env`）時不改 shell profile；共用指令 `audio-to-md`、`audio-to-md-python` 在 `~/.local/share/agent-tools/python-tools/bin/`，由 LazyPack Item 34／16 建立。
- Windows 的 `install.bat` 仍複製腳本到 `%USERPROFILE%\.audio-to-md\`（含 `audio_to_md_split.py`，兩條路線都要 import 它）；主版本更新後要重跑一次 `install.bat`。

本機驗證指令：

```bash
~/.codex/audio-to-md/audio-to-md --help
audio-to-md "<任一音檔>" --dry-run              # 看會走哪條路線與傳了哪些參數
audio-to-md "<任一音檔>" --dry-run --local-only  # 必須沒有 route=groq
```

### 歷史：v1.2.0 安裝包（2026-06）

當時的安裝包是 `install.sh`＋`skill.zip`＋`assets/transcribe.command`，安裝器會複製 `audio_to_md.py`、建立桌面「轉逐字稿.command」並預先下載模型。之後改成 Groq-first 時，舊安裝資料夾裡只留著那份舊 `audio_to_md.py`，啟動器卻要找 `audio_to_md_auto.py`，拖檔啟動器因此報「找不到本機引擎」。後來的安裝器改成上面那種直接指向主版本的做法。

## 本機 Whisper 實測

測試音檔：

```text
~/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav
```

執行指令：

```bash
~/.codex/audio-to-md/audio-to-md \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh \
  --beam-size 1
```

輸出：

```text
ref_voice_逐字稿知識庫.md
ref_voice_manifest.json
```

實測結果：

```text
時長：00:14
語言：zh
segments：4
低信心：0
```

本機 Whisper 原始逐字：

```text
今天我正在录制一段授权的参考声音
这段录音会用于本机语音合成测试
我会保持自然语速、清除发音
并完整朗读与逐字稿相同的内容
```

觀察：

- 字數完整。
- 輸出是簡體，需要 Phase 2 轉繁中。
- 「清楚發音」被聽成「清除發音」，需要 Phase 2 依原始逐字稿或語意修正。
- 本機輸出 4 個 segments，較適合逐行校稿。

## Groq 雲端 STT 整合

Groq 路線原本存在於 `video-processing-automation` 的 `transcribe_groq.py`，用途是影片字幕 JSON/SRT。這次整合時不要直接把 video-processing 的字幕流程搬進來，而是新增 `audio-to-md` 專用腳本：

```text
scripts/audio_to_md_groq.py
```

這支腳本做三件事：

- 讀取 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`。
- 上傳音訊/影片到 Groq OpenAI-compatible transcription endpoint。
- 直接輸出 audio-to-md 相同語意的 Markdown 骨架、Groq JSON 與 manifest。

Groq key 規則：

```text
~/.codex/secrets/groq_api_key
```

權限應為：

```text
600
```

不要把 key 寫進 repo、LazyPack、Obsidian、聊天、shell snapshot 或截圖。

Groq 執行指令：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh
```

輸出：

```text
ref_voice_groq_逐字稿知識庫.md
ref_voice_groq.json
ref_voice_groq_manifest.json
```

實測中先用 `video-processing-automation/scripts/transcribe_groq.py` 驗證 Groq STT 可用，得到：

```text
55 words / 1 segment / 14.0s
```

Groq 原始逐字：

```text
今天,我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試。我會保持自然語速、清楚發音,並完整朗讀與逐字稿相同的內容。
```

觀察：

- 直接輸出繁中。
- 正確辨識「清楚發音」。
- 標點接近可讀狀態。
- 短音檔只輸出 1 個 segment，逐段校稿顆粒較粗；長音檔可依 chunk 分段或後續再調整。

## 比較結果

測試逐字稿 ground truth：

```text
今天我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試，我會保持自然語速、清楚發音，並完整朗讀與逐字稿相同的內容。
```

比較：

| 項目 | 本機 Whisper | Groq |
| --- | --- | --- |
| 是否完整 | 完整 | 完整 |
| 簡繁 | 簡體 | 繁中 |
| 錯字 | 「清楚」誤成「清除」 | 正確 |
| 標點 | 幾乎無標點 | 有基本標點 |
| segments | 4 | 1 |
| 隱私 | 不上傳 | 會上傳到 Groq |
| API key | 不需要 | 需要 |

結論：

- 在這段 14 秒短中文乾淨錄音上，Groq 產出品質較優。
- 目前正式路由以 Groq 優先。
- faster-whisper 保留為 Groq 無法使用或 local-only 的 fallback。

## Phase 2 共用流程

不論 Phase 1 來自本機 Whisper 或 Groq，Markdown 產出後一律走同一套流程：

1. 不覆寫原始骨架，另存 `_校稿.md`。
2. 保留每個 `**[時間戳]**` 行。
3. 只做簡繁、確證錯字、標點、斷句、講者標示與專名查證留痕。
4. 補每段摘要與關鍵字。
5. 補全篇重點、待辦、金句。
6. 跑 `scripts/check_proofread.py <原稿> <校稿> --final`，它會檢查：
   - 校稿後時間戳行數 >= 原稿行數，也 >= 原稿 YAML `segments`（分檔時是該 part 的段數，不是 manifest 的全片總數）
   - 每個時間戳都還在、每個時間段都還在
   - 逐字主體中文字數 >= 原稿 x 0.95，任一時間段掉超過 10% 就 FAIL
   - `--final` 時摘要與重點的佔位都已換掉，原稿每個要填的欄位（摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）都還在且有內容；沒有待辦寫「無」
7. `RESULT=PASS` 才算完成；`DIFF` 列出的增刪字要逐一確認是確證錯字或查證專名。

本次 Phase 2 測試另存：

```text
100_Todo/projects/<任務名>/ref_voice_逐字稿知識庫_校稿.md
```

自檢結果：

```text
raw timestamp lines: 4
edited timestamp lines: 4
manifest segments: 4
```

## LazyPack Python 內嵌方式

`lazy-pack/33-Audio-to-Markdown-Skill-安裝.md` 必須內嵌完整 skill package，讓其他人只靠 LazyPack repo 就能安裝：

內容就是上方〈必要檔案〉整個資料夾（由 `sync-lazypack-embeds.py` 依技能資料夾自動產生，不手動挑檔）。

內嵌使用 Bash heredoc：

```bash
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md/scripts"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY'
# Python source here
AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY
```

踩坑：

- 新增腳本（例如 `audio_to_md_groq.py`、`audio_to_md_split.py`、`check_proofread.py`）後，若只更新全域 skill、不重建 LazyPack Item 33，第二台電腦安裝時會缺檔；`audio_to_md_split.py` 缺了兩條路線都會 import 失敗。
- Groq 是 cloud route，不能把 API key 寫進 LazyPack；LazyPack 只能寫 key 檔路徑與權限規則。
- 若 top-level 文件中的 shell example 用反斜線續行，產生器字串要避免 Python 把反斜線吃掉；可用獨立 fenced code block 直接寫多行。
- `audio_to_md.py` 內部的模型、beam size、chunk size 是本機 fallback 的技術預設；不要與 Groq-first 的引擎優先序混淆。

## 主要踩坑與固定規則

### 1. Groq 是正式轉錄預設

使用者／專案已有雲端上傳同意且 key 可用時，直接使用 Groq，不需每次重問。

### 2. faster-whisper 是第一 fallback

Groq 缺 key、驗證失敗、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即改用 faster-whisper。若從未取得雲端上傳同意，第一次使用 Groq 前先確認；拒絕時也直接走 faster-whisper。

### 3. 產出文字後流程完全相同

不要因為 Groq 來源來自 `video-processing-automation`，就把後續改成 SRT 清理、影片字幕燒錄或影片上架流程。`audio-to-md` 的後處理永遠是 Markdown 逐字稿知識庫流程。

### 4. Desktop / Web 沙箱不是本機轉錄位置

若使用者在任一 Agent Desktop／網頁／沙箱上傳影音檔，不代表當前環境可以下載 Whisper 模型或執行本機 runtime。除非當前 Codex、Claude 或 AntiGravity 環境可使用本機終端且有外網，否則本機 Whisper 應由使用者電腦上的 launcher 執行。

### 5. Groq 大檔案需要壓縮或切段

Groq 上傳有大小限制，也只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm。`audio_to_md_groq.py` 在超過安全大小（24 MB）或格式不在清單時，先用 ffmpeg 轉成 16kHz mono 32kbps mp3 再上傳（2026-11-29 起；之前 mov、aiff 這類會原樣上傳、被拒絕後才改走本機，等於白傳一次）；暫存 mp3 不論成功失敗都會刪。壓縮後仍太大時，要手動切段。key 檔是空的時不上傳，直接改走本機。

### 6. Groq segments 可能比本機少

短檔 Groq 可能回傳 1 個 segment，但 word-level JSON 仍可完整。比較品質時不要只看 segment 數；要同時看完整性、錯字、標點、簡繁和可校稿性。

### 7. 本機 Whisper 可能輸出簡體或常見同音錯字

這是 Phase 2 需要處理的正常情況。素材是 local-only 而走本機時，不要為了追求完美而改用 Groq；交給 Phase 2 校稿修正。

### 8. 常駐同意檔會讓所有素材預設上傳

安裝時回答 y 會建立 `cloud-upload-approved`，之後 auto 與拖檔啟動器都會先上傳 Groq。不能上傳的素材一律加 `--local-only`（只跑本機，無視同意檔與 `--allow-cloud`）。

### 9. bash 3.2 會把緊接在變數後的中文吃進變數名

macOS 內建 `/bin/bash` 是 3.2，`"$PY，"` 這種寫法會把全形標點的位元組當成變數名的一部分，印出亂碼或空字串。腳本裡變數後面緊接中文時一律寫 `${PY}`。

## 安裝後驗證清單

```bash
S="{{SYNC_ROOT}}/skills/audio-to-md"
for f in SKILL.md references/usage-guide.md references/execution-notes.md \
         scripts/audio_to_md_auto.py scripts/audio_to_md_groq.py scripts/audio_to_md.py \
         scripts/audio_to_md_split.py scripts/check_proofread.py; do
  test -f "$S/$f" || echo "缺 $f"
done
test -x "$S/scripts/transcribe.command" || echo "transcribe.command 沒有執行權限（chmod +x）"
(cd "$S" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests)
~/.codex/audio-to-md/audio-to-md --help
```

Groq route 驗證前先確認：

```bash
test -f ~/.codex/secrets/groq_api_key
stat -f '%Sp %N' ~/.codex/secrets/groq_api_key
```

權限應為 `-rw-------`。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2

# audio-to-md/references/usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC'
# audio-to-md 參考：三 Agent 共用 Phase 2 指引

逐字稿骨架 `*_逐字稿知識庫.md` 可由 Groq Whisper 或本機 faster-whisper 產生（帶時間戳）。正式 Phase 1 固定 Groq-first；Groq 缺 key、驗證失敗、API／網路／額度／模型／上傳失敗時，立即 fallback 到 faster-whisper。Groq 會上傳音檔；若使用者／專案尚未同意，只在第一次使用前確認一次。素材不能上傳時，Phase 1 一律加 `--local-only`（只跑本機，無視常駐同意檔）。

不論 Phase 1 來源是哪一個，輸出 Markdown 後的 Phase 2 完全相同。當前 Codex、Claude 或 AntiGravity 在 Phase 2 都做三件事：

## 1. 校稿（兩層；最重要）
### Layer 1 — 語感校稿（鐵律不變）
對每段時間戳逐字做：
- 簡體 → 繁體（台灣用語）。
- 修 Whisper 錯字、加標點、合理斷句。斷句只能在同一個 `**[時間戳]**` 行內加標點或換行：每個時間戳行都要留，不合併、不跨行搬字（鐵律全文見 `SKILL.md`〈Step 3〉）。
- 多人對話：依語氣／內容標講者（如 **講者A：** / **講者B：**），Whisper 不做語者分離。
- **鐵律**：只做上述。**禁止**憑空改寫語意或新增講者沒說的話；聽不清標「（聽不清）」，**絕不編造**。

### Layer 2 — 專名查證（新增；解決「自信地把生僻專名聽成同音常見詞」）
語感層抓不到「替換後通順但事實錯」的專名（企業重心→勤業眾信、串上閒絲→川上賢司、鬼舞者→鬼武者、Tina Selig→Seelig）。
這是 ASR 機率特性：生僻人名/機構/譯名在模型候選裡沒有正確答案，機率集中到常見同音詞，信心反而很高（avg_logprob 看起來健康）——**不是不確定，是自信地選錯**，所以靠語感與信心分數都抓不到。
做法：用**語法角色**篩候選（與信心分數無關）——
- 句子主語且後接需要行為者的動詞；後接稱謂/類別詞（XX 教授・公司・遊戲・書）；前有「叫做」「就是」引介；你對其真實性沒高把握的人名/地名/品牌/書名/機構；標 🔸 的片段優先。
篩出候選（通常 5-20 個）→ 逐一 **WebSearch 查證**：查到更可信版本→修正並留痕 `（查證：原「企業重心」→「勤業眾信」）`；查不到→保留原字＋標 `⚠️ 專名待查證`；無 WebSearch→全部標 `⚠️ 專名待查證`，不憑空猜改。
**修正必須有外部依據＋留痕**（精細化鐵律而非放寬：使用者隨時看得到「改了什麼、為什麼」）。
🔸 = Phase 1 低信心片段（avg_logprob 偏低），優先複核。

## 2. 段落摘要
每個 `## ⏱ 時間段` 下的 `段落摘要` 空格：填 2-3 句該段重點 ＋ 4-8 個檢索關鍵字。

## 3. 全篇重點
最後 `重點 / 待辦 / 金句` 空格：3-5 個重點、待辦／行動項（沒有就寫「無」）、1-3 句可摘金句。`check_proofread.py --final` 會擋下留著佔位或被刪掉的欄位。

## 規則
- 引擎路由只影響 Phase 1；文字輸出後不要切換成 video-processing 的字幕工作流。
- 正式轉錄優先 Groq；Groq 無法使用或素材要求 local-only 時，自動改用 faster-whisper。只有缺少既有雲端上傳同意時才在第一次使用前確認。
- 只替換 placeholder 內容；時間戳、段落標題、frontmatter 不動。
- 長逐字稿分段處理、可多輪；每段做完跑 `scripts/check_proofread.py <原稿> <校稿>` 回報該段四個數字，交付前加 `--final` 再跑一次，`RESULT=PASS` 才算完成。
- 繁中（台灣用語）。
- 校稿是「花少量 token 的判斷活」——轉錄（重活）已由 Groq-first
  auto router 完成；Groq 無法使用時才由本機 faster-whisper 接手。

## 引擎比較基準

同一份音檔若需要比較本機 Whisper 與 Groq，依序看：

- 完整性：是否漏字、多字、吞掉語助詞或時間戳行。
- 正確性：是否有同音錯字、簡繁錯誤、專名錯誤。
- 可讀性：標點、斷句、繁中輸出是否接近可校稿狀態。
- 時間戳：segments 是否足夠細，是否適合後續逐段校稿。
- 隱私與成本：是否可接受雲端上傳、API key 與服務成本。

本人參考錄音 `ref_voice.wav`（14 秒）實測：本機 Whisper 完整但輸出簡體，且將「清楚發音」聽成「清除發音」；Groq 直接輸出繁中並正確辨識「清楚發音」。因此目前正式路由以 Groq 優先，faster-whisper 作為本機 fallback。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC

# audio-to-md/scripts/audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130'
#!/usr/bin/env python3
"""
audio_to_md.py  v1.3.0 ── audio-to-md｜Phase 1：本地把「影音的聲音」轉成逐字稿骨架
─────────────────────────────────────────────────────────────────────────────
把音訊或影片（直接讀，自動抽音軌）用**本地 Whisper** 轉成一份帶時間戳的
Markdown 逐字稿骨架——留好「校稿、段落摘要、重點」空格，交給當前 Codex、Claude 或 AntiGravity（Phase 2）填。

設計哲學（沿襲 doc-to-md / vlm-to-md 家族）＋ 指揮 AI 的分工：
  • 「聽打」這種機械重活 → 本地 Whisper（免費、離線、0 token、0 API key）
  • 「校稿、理解、抓重點、寫摘要」→ 交給當前 Agent（Phase 2，花少量 token）
  把對的工序派給對的工具，就是最省 token 的 AI 指揮。

引擎：faster-whisper（跨平台、CPU 友善、內含 PyAV 解碼，不需系統 ffmpeg）。
與家族分工：
  • doc-to-md → 文字檔的文字 ｜ vlm-to-md → 圖的視覺 ｜ audio-to-md → 影音的聲音
─────────────────────────────────────────────────────────────────────────────
"""
import argparse
import datetime
import json
import os
import re
import sys

from audio_to_md_split import DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, proofread_header, write_transcripts

# === Windows 中文輸出修正（v: cp1252 fix）===
# Windows 預設 stdout 編碼為 cp1252，輸出中文（argparse --help / log 進度）會 UnicodeEncodeError。
# 強制 stdout/stderr 改 UTF-8（被導向 >/dev/null 或檔案時尤其重要）。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    from faster_whisper import WhisperModel
    HAS_FW = True
except ImportError:
    HAS_FW = False

AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"}
VIDEO_EXTS = {".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"}

DEFAULT_MODEL = "large-v3-turbo"   # 中文品質底線；弱機也維持 turbo（改 --beam-size 1 加速），不要降級成 small / base
DEFAULT_CHUNK_MIN = 6              # 逐字稿依時間切段，每段約 N 分鐘 + 一個段落摘要空格
LOWCONF_THRESHOLD = -0.8          # 片段 avg_logprob 低於此值 → 標 🔸（模型較不確定，Phase 2 優先複核）
# 長稿分檔的門檻（DEFAULT_SPLIT_MIN、DEFAULT_PART_MIN）在 audio_to_md_split.py，Groq 路線用同一份。


def log(msg: str):
    print(msg, flush=True)


def safe_stem(path: str) -> str:
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = re.sub(r"[^\w一-鿿\-]+", "_", stem).strip("_")
    return stem or "audio"


def fmt_ts(sec: float, with_hour: bool) -> str:
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if with_hour else f"{m:02d}:{s:02d}"


PLACEHOLDER_SUMMARY = (
    "> [!note] 段落摘要\n"
    "> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）\n"
    "> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）"
)


def build_scaffold(stem: str, source: str, model: str, language: str,
                   duration: float, segments: list, chunk_min: int,
                   lowconf_threshold: float = LOWCONF_THRESHOLD,
                   part_info: dict = None) -> str:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with_hour = duration >= 3600
    dur_str = fmt_ts(duration, duration >= 3600)
    n_words = sum(len(s["text"]) for s in segments)

    yaml = (
        "---\n"
        f'title: "{stem.replace("_", " ")}"\n'
        f'source: "{source}"\n'
        "type: AV-transcript-pending\n"
        f"model: faster-whisper / {model}\n"
        f"language: {language}\n"
        f"duration: \"{dur_str}\"\n"
        f"segments: {len(segments)}\n"
        f'generated_at: "{now}"\n'
        "lang_out: zh-TW\n"
        "---\n\n"
    )

    head = f"# {stem.replace('_', ' ')}｜影音逐字稿知識庫\n\n"
    if part_info:
        head += (
            f"> [!important] 📄 長稿分檔：第 {part_info['idx']} / {part_info['total']} 部分"
            f"（{part_info['start']}–{part_info['end']}）\n"
            f"> **只校「這一個檔」**，校完換下一個 part；最後依 part 順序首尾相接＝完整稿。"
            f"做法見 `{part_info['guide']}`。\n\n"
        )
    head += proofread_header("local")

    # 依時間切段
    body = ""
    chunk_sec = max(1, int(chunk_min)) * 60
    cur_chunk = -1
    for s in segments:
        idx = int(s["start"] // chunk_sec)
        if idx != cur_chunk:
            cur_chunk = idx
            cstart = fmt_ts(idx * chunk_sec, with_hour)
            cend = fmt_ts(min((idx + 1) * chunk_sec, duration), with_hour)
            body += f"\n## ⏱ {cstart}–{cend}\n\n"
            body += PLACEHOLDER_SUMMARY + "\n\n"
            body += "<!-- 原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；每個 **[時間戳]** 行獨立保留 -->\n\n"
        lp = s.get("avg_logprob")
        mark = "🔸" if (lp is not None and lp < lowconf_threshold) else ""
        body += f"**[{fmt_ts(s['start'], with_hour)}]** {mark}{s['text'].strip()}\n\n"

    tail = (
        "\n---\n\n"
        "## 📌 全篇重點（當前 Agent 填）\n\n"
        "> [!note] 重點 / 待辦 / 金句\n"
        "> **3-5 個重點**：（當前 Agent 將填入）\n"
        "> **待辦或行動項**：（若有）\n"
        "> **可摘金句**：（1-3 句）\n"
    )
    return yaml + head + body + tail


def transcribe(input_path: str, model: str, language: str, device: str,
               compute_type: str, beam_size: int) -> tuple:
    log(f"🎧 載入 Whisper 模型：{model}（device={device}, compute={compute_type}）")
    log("   （第一次使用會自動下載模型，turbo 約 1.5GB，需幾分鐘）")
    if any(m in model.lower() for m in ("tiny", "base", "small")):
        log("⚠ 你指定了較小的模型——中文品質會明顯變差、連校稿都難救回。"
            "強烈建議改用 large-v3-turbo（本工具品質底線）。")
    wm = WhisperModel(model, device=device, compute_type=compute_type)
    log(f"🗣️  開始轉錄：{os.path.basename(input_path)}")
    seg_iter, info = wm.transcribe(
        input_path,
        language=(None if language in ("auto", "", None) else language),
        vad_filter=True,
        beam_size=beam_size,
    )
    segments = []
    for seg in seg_iter:   # 這個迴圈才真正執行轉錄
        segments.append({"start": seg.start, "end": seg.end, "text": seg.text,
                         "avg_logprob": getattr(seg, "avg_logprob", None)})
        if len(segments) % 25 == 0:
            log(f"   …已轉錄到 {fmt_ts(seg.end, info.duration >= 3600)}")
    return segments, info


def process(input_path: str, out_dir: str, model: str, language: str,
            device: str, compute_type: str, beam_size: int, chunk_min: int,
            lowconf_threshold: float = LOWCONF_THRESHOLD,
            split_min: int = DEFAULT_SPLIT_MIN, part_min: int = DEFAULT_PART_MIN) -> int:
    if not os.path.exists(input_path):
        log(f"❌ 找不到輸入：{input_path}")
        return 1
    ext = os.path.splitext(input_path)[1].lower()
    if ext not in AUDIO_EXTS and ext not in VIDEO_EXTS:
        log(f"❌ 不支援的格式：{ext}。支援音訊 {sorted(AUDIO_EXTS)} / 影片 {sorted(VIDEO_EXTS)}")
        return 1
    if not HAS_FW:
        log("❌ 需要 faster-whisper：pip install -r scripts/requirements.txt")
        return 1

    os.makedirs(out_dir, exist_ok=True)
    kind = "影片" if ext in VIDEO_EXTS else "音訊"
    log(f"🎬 輸入：{os.path.basename(input_path)}（{kind}；影片會自動抽音軌）")

    segments, info = transcribe(input_path, model, language, device, compute_type, beam_size)
    if not segments:
        log("❌ 沒有轉錄出任何內容（檔案可能沒有語音或全是靜音）。")
        return 1

    stem = safe_stem(input_path)
    lang = getattr(info, "language", language) or "auto"
    duration = float(getattr(info, "duration", segments[-1]["end"]))
    n_low = sum(1 for s in segments if (s.get("avg_logprob") is not None and s["avg_logprob"] < lowconf_threshold))
    with_hour = duration >= 3600
    src = os.path.basename(input_path)

    # 長稿自動分檔：把「隔離」放在 Phase 1 輸出。每個短檔都能在一次校稿裡完整吐完，
    # 不會撞輸出上限而被摘要；分檔規則與 Groq 路線共用 audio_to_md_split.py。
    def _render(pseg: list, part_info: dict = None) -> str:
        return build_scaffold(stem, src, model, lang, duration, pseg, chunk_min,
                              lowconf_threshold, part_info)

    result = write_transcripts(
        out_dir, f"{stem}_逐字稿知識庫", f"{stem}_長稿校稿說明.txt", segments, duration,
        chunk_min, split_min, part_min, _render, lambda sec: fmt_ts(sec, with_hour))
    do_split = result["split"]
    written = result["written"]

    manifest = {
        "source": input_path, "kind": kind, "engine": "faster-whisper", "model": model, "language": lang,
        "duration_sec": round(duration, 1), "segments": len(segments),
        "split": do_split, "parts": [w[0] for w in written],
        "generated_at": datetime.datetime.now().isoformat(),
    }
    with open(os.path.join(out_dir, f"{stem}_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    log("")
    log("✅ Phase 1 完成（本地、0 token）")
    log(f"   • 時長：{fmt_ts(duration, with_hour)}　語言：{lang}　段落：{len(segments)}　🔸低信心：{n_low}")
    if do_split:
        log(f"   • 長稿已自動切成 {len(written)} 個短檔（每檔約 {result['part_minutes']} 分鐘），避免被 AI 摘要：")
        for name, ns, ps, pe in written:
            log(f"     - {name}（{ps}–{pe}，{ns} 段）")
        log(f"   • 校稿說明：{stem}_長稿校稿說明.txt")
        log("")
        log("👉 下一步（Phase 2）：一個 part 檔交給當前 Agent 校稿一次，校完換下一個，最後依序接起來。")
        log('   對每個檔說：「幫我校稿這份逐字稿，逐字不要摘要、保留每個時間戳：<part 路徑>」')
    else:
        out_path = os.path.join(out_dir, written[0][0])
        log(f"   • 逐字稿骨架：{out_path}")
        log("")
        log("👉 下一步（Phase 2，花少量 token）：在當前 Codex、Claude 或 AntiGravity 裡說")
        log(f'   「幫我校稿並完成這份逐字稿知識庫（逐字不要摘要、保留時間戳）：{out_path}」')
    log(f"[DONE] Phase 1 done. output dir: {out_dir}")
    return 0


def main():
    ap = argparse.ArgumentParser(
        description="audio-to-md Phase 1：本地 Whisper 把影音轉成逐字稿 Markdown 骨架（免費、0 token、0 API key）")
    ap.add_argument("input", help="音訊或影片檔（mp3/m4a/wav/mp4/mov/mts… 影片會自動抽音軌）")
    ap.add_argument("-o", "--output", default=None, help="輸出資料夾（預設：輸入檔所在目錄）")
    ap.add_argument("--auto", action="store_true", help="便捷旗標（與家族一致）")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help=f"Whisper 模型（建議固定用預設 {DEFAULT_MODEL}＝中文品質底線；不建議降級成 small/base）")
    ap.add_argument("--language", default="auto", help="語言代碼（預設 auto 自動偵測；中文可指定 zh）")
    ap.add_argument("--device", default="cpu", help="cpu（預設、跨平台）或 cuda")
    ap.add_argument("--compute-type", default="int8", help="int8（預設、省記憶體）/ int8_float16 / float16")
    ap.add_argument("--beam-size", type=int, default=5, help="beam size（預設 5；想更快可設 1）")
    ap.add_argument("--chunk-min", type=int, default=DEFAULT_CHUNK_MIN,
                    help=f"逐字稿依時間切段，每段約 N 分鐘（預設 {DEFAULT_CHUNK_MIN}）")
    ap.add_argument("--lowconf-threshold", type=float, default=LOWCONF_THRESHOLD,
                    help=f"avg_logprob 低於此值的片段標 🔸 供 Phase 2 優先複核（預設 {LOWCONF_THRESHOLD}）")
    ap.add_argument("--split-min", type=int, default=DEFAULT_SPLIT_MIN,
                    help=f"時長超過 N 分鐘 → 自動切成多個短檔避免長稿被 AI 摘要（預設 {DEFAULT_SPLIT_MIN}；0=不分檔）")
    ap.add_argument("--part-min", type=int, default=DEFAULT_PART_MIN,
                    help=f"分檔時每檔約 N 分鐘（會對齊到 chunk-min 倍數；預設 {DEFAULT_PART_MIN}）")
    args = ap.parse_args()

    out_dir = args.output or os.path.dirname(os.path.abspath(args.input))
    sys.exit(process(args.input, out_dir, args.model, args.language,
                     args.device, args.compute_type, args.beam_size, args.chunk_min,
                     args.lowconf_threshold, args.split_min, args.part_min))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130

# audio-to-md/scripts/audio_to_md_auto.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B'
#!/usr/bin/env python3
"""Route audio-to-md through Groq first and faster-whisper as fallback.

--local-only (or --engine faster-whisper) never uploads anything, even when a
standing cloud-upload approval file exists or --allow-cloud is given. Both routes
receive the same long-transcript split settings (--split-min / --part-min).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
GROQ_SCRIPT = SCRIPT_DIR / "audio_to_md_groq.py"
LOCAL_SCRIPT = SCRIPT_DIR / "audio_to_md.py"

for _stream in (sys.stdout, sys.stderr):
    try:
        # line_buffering：router 自己印的 local-only／route／fallback 行要排在子程序輸出之前，
        # 被 Agent 擷取（管線）時也一樣，不然「第一行是 local-only=yes upload=no」會跑到最後。
        _stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    except Exception:
        pass


def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def cloud_is_approved(args: argparse.Namespace) -> bool:
    if args.local_only:
        return False
    if args.allow_cloud:
        return True
    if os.environ.get("AUDIO_TO_MD_ALLOW_CLOUD", "").lower() in {
        "1",
        "true",
        "yes",
    }:
        return True
    approval_files = (
        Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
        Path.home() / ".audio-to-md" / "cloud-upload-approved",
    )
    return any(path.is_file() for path in approval_files)


def run_command(command: list[str], dry_run: bool, capture_stderr: bool = False) -> tuple[int, str]:
    """Run a Phase 1 script. stdout always streams; stderr is echoed after the run when captured."""
    if dry_run:
        print("dry-run command=" + shlex.join(command))
        return 0, ""
    if not capture_stderr:
        return subprocess.run(command, check=False).returncode, ""
    proc = subprocess.run(
        command,
        check=False,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.stderr:
        sys.stderr.write(proc.stderr)
        sys.stderr.flush()
    return proc.returncode, proc.stderr or ""


def groq_failure_reason(stderr: str, code: int) -> str:
    """Turn the Groq script's last [ERR] line (or last stderr line) into a one-line reason."""
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    errors = [line for line in lines if line.startswith("[ERR]")]
    picked = errors[-1] if errors else (lines[-1] if lines else "")
    if not picked:
        return f"groq-exit-{code}"
    if picked.startswith("[ERR]"):
        picked = picked[len("[ERR]"):]
    picked = re.sub(r"\s+", " ", picked).strip()
    if len(picked) > 200:
        picked = picked[:197] + "..."
    return f"groq-exit-{code}: {picked}"


def split_args(args: argparse.Namespace) -> list[str]:
    return [
        "--chunk-min",
        str(args.chunk_min),
        "--split-min",
        str(args.split_min),
        "--part-min",
        str(args.part_min),
        "--lowconf-threshold",
        str(args.lowconf_threshold),
    ]


def groq_command(args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        str(GROQ_SCRIPT),
        str(args.input),
        "--model",
        args.groq_model,
        "--language",
        args.language,
        *split_args(args),
        "--prompt",
        args.prompt,
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def local_command(args: argparse.Namespace) -> list[str]:
    local_python = shutil.which("audio-to-md-python") or sys.executable
    command = [
        local_python,
        str(LOCAL_SCRIPT),
        str(args.input),
        "--model",
        args.local_model,
        "--language",
        args.language,
        "--device",
        args.device,
        "--compute-type",
        args.compute_type,
        "--beam-size",
        str(args.beam_size),
        *split_args(args),
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "audio-to-md preferred route: Groq whisper-large-v3-turbo first, "
            "then local faster-whisper large-v3-turbo. --local-only never uploads."
        )
    )
    parser.add_argument("input", type=Path, help="Audio or video input")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument(
        "--engine",
        choices=("auto", "groq", "faster-whisper"),
        default="auto",
        help="auto = Groq first, local fallback; faster-whisper = local only.",
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help=(
            "Material must not be uploaded: run local faster-whisper only, ignoring "
            "--allow-cloud, AUDIO_TO_MD_ALLOW_CLOUD and the standing approval file."
        ),
    )
    parser.add_argument(
        "--allow-cloud",
        action="store_true",
        help="Confirm that this input may be uploaded to Groq.",
    )
    parser.add_argument("--language", default="auto")
    parser.add_argument("--groq-model", default="whisper-large-v3-turbo")
    parser.add_argument("--local-model", "--model", dest="local_model", default="large-v3-turbo",
                        help="Local faster-whisper model; --model is the older name and only affects the local route.")
    parser.add_argument("--chunk-min", type=positive_int, default=6)
    parser.add_argument(
        "--prompt",
        default=(
            "以下可能包含繁體中文、英文或混合語言。繁體中文請保留繁體。"
            "專有名詞：Codex、ChatGPT、OpenAI、NotebookLM、Gemini、"
            "Groq、Whisper、GitHub、Obsidian、Firebase、Netlify、"
            "Python、JavaScript。"
        ),
    )
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--beam-size", type=positive_int, default=5)
    parser.add_argument("--lowconf-threshold", type=float, default=-0.8)
    parser.add_argument("--split-min", type=non_negative_int, default=35)
    parser.add_argument("--part-min", type=positive_int, default=18)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--auto", action="store_true",
                        help="Accepted for older launchers; routing is automatic either way.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.local_only:
        if args.engine == "groq":
            print("--local-only cannot be combined with --engine groq.", file=sys.stderr)
            return 2
        args.engine = "faster-whisper"
        ignored = " (ignored --allow-cloud)" if args.allow_cloud else ""
        print(f"local-only=yes upload=no{ignored}")

    if not args.input.is_file():
        if not args.dry_run:
            print(f"Input file does not exist: {args.input}", file=sys.stderr)
            return 2
        print(f"warning=input-missing path={args.input}")

    if args.engine in {"auto", "groq"} and not cloud_is_approved(args):
        if args.engine == "groq":
            print(
                "Cloud upload approval is required. Use --allow-cloud or "
                "AUDIO_TO_MD_ALLOW_CLOUD=1.",
                file=sys.stderr,
            )
            return 2
        print("skip=groq reason=cloud-upload-not-approved")
    elif args.engine in {"auto", "groq"}:
        print(f"route=groq model={args.groq_model}")
        groq_result, groq_stderr = run_command(groq_command(args), args.dry_run, capture_stderr=True)
        if groq_result == 0:
            print("engine_planned=groq" if args.dry_run else "engine_used=groq")
            return 0
        if args.engine == "groq":
            return groq_result
        print(f"fallback=faster-whisper reason={groq_failure_reason(groq_stderr, groq_result)}")

    print(f"route=faster-whisper model={args.local_model}")
    local_result, _ = run_command(local_command(args), args.dry_run)
    if local_result == 0:
        print(
            "engine_planned=faster-whisper"
            if args.dry_run
            else "engine_used=faster-whisper"
        )
    return local_result


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py"

# audio-to-md/scripts/audio_to_md_groq.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099'
#!/usr/bin/env python3
"""
audio_to_md_groq.py -- Groq cloud STT route for audio-to-md.

This script uploads an audio/video file to Groq's OpenAI-compatible
transcription endpoint and writes the same Markdown knowledge-base scaffold as
the local Whisper route, including the same long-transcript splitting
(audio_to_md_split.py) and the same 🔸 low-confidence marks. Use it only when
the user accepts cloud transcription; never for material marked local-only.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from audio_to_md_split import DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, proofread_header, write_transcripts

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
DEFAULT_MODEL = "whisper-large-v3-turbo"
DEFAULT_CHUNK_MIN = 6
SIZE_LIMIT_MB = 24.0
LOWCONF_THRESHOLD = -0.8   # 和本機路線同一個門檻：avg_logprob 低於此值標 🔸

AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"}
VIDEO_EXTS = {".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"}
# Groq 轉錄端點接受的格式（官方文件：flac mp3 mp4 mpeg mpga m4a ogg wav webm）。其他格式
# （mov、mkv、mts、aiff、wma、aac、opus…）原樣上傳只會被拒絕、白傳一次，所以先用 ffmpeg 轉成 mp3。
GROQ_NATIVE_EXTS = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def log(msg: str) -> None:
    print(msg, flush=True)


def safe_stem(path: str) -> str:
    stem = os.path.splitext(os.path.basename(path))[0]
    stem = re.sub(r"[^\w一-鿿\-]+", "_", stem).strip("_")
    return stem or "audio"


def fmt_ts(sec: float, with_hour: bool) -> str:
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if with_hour else f"{m:02d}:{s:02d}"


def load_api_key() -> str:
    env_key = os.environ.get("GROQ_API_KEY")
    if env_key is not None and env_key != "":
        if env_key.strip():
            return env_key.strip()
        sys.exit("[ERR] GROQ_API_KEY 只有空白：不上傳，改走本機。")
    key_file = Path.home() / ".codex" / "secrets" / "groq_api_key"
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        if key:
            return key
        sys.exit("[ERR] ~/.codex/secrets/groq_api_key 是空的：不上傳，改走本機。")
    sys.exit(
        "[ERR] 找不到 Groq 憑證：請設定 Groq 轉錄憑證，或存到 "
        "~/.codex/secrets/groq_api_key 並設為 600 權限。"
    )


def needs_transcode(path: Path, size_mb: float) -> bool:
    return size_mb > SIZE_LIMIT_MB or path.suffix.lower() not in GROQ_NATIVE_EXTS


def compress_audio(src: Path, tmp: Path) -> Path:
    """壓成 16kHz mono 32kbps mp3 寫到 tmp（呼叫端負責刪）。"""
    if not shutil.which("ffmpeg"):
        sys.exit("[ERR] 檔案超過 Groq 上傳大小或格式 Groq 不收，需要 ffmpeg 轉檔，但找不到 ffmpeg。")
    cmd = [
        "ffmpeg", "-i", str(src),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k",
        "-y", str(tmp),
    ]
    log("[INFO] 先轉成 16kHz mono 32kbps mp3（檔案較大或格式 Groq 不收）...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"[ERR] ffmpeg 壓縮失敗：\n{result.stderr[-800:]}")
    size_mb = tmp.stat().st_size / 1024 / 1024
    log(f"[INFO] 壓縮完成：{size_mb:.1f} MB")
    return tmp


def build_multipart(audio_path: Path, model: str, language: str, prompt: str) -> tuple[bytes, str]:
    boundary = "----AudioToMdGroqBoundary7MA4YWxkTrZu0gW"
    crlf = b"\r\n"
    parts: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        parts.append(b"")
        parts.append(value.encode("utf-8"))

    add_field("model", model)
    add_field("response_format", "verbose_json")
    add_field("timestamp_granularities[]", "segment")
    add_field("timestamp_granularities[]", "word")
    if language and language != "auto":
        add_field("language", language)
    if prompt:
        add_field("prompt", prompt)

    safe_name = "audio" + audio_path.suffix.lower()
    parts.append(f"--{boundary}".encode())
    parts.append(
        (
            f'Content-Disposition: form-data; name="file"; '
            f'filename="{safe_name}"'
        ).encode("utf-8")
    )
    parts.append(b"Content-Type: application/octet-stream")
    parts.append(b"")
    parts.append(audio_path.read_bytes())
    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    return crlf.join(parts), f"multipart/form-data; boundary={boundary}"


def transcribe_groq(input_path: Path, model: str, language: str, prompt: str) -> dict:
    """上傳並回傳 Groq JSON。轉檔產生的暫存 mp3 不論成功、失敗或中途結束都會刪掉。"""
    api_key = load_api_key()
    size_mb = input_path.stat().st_size / 1024 / 1024
    log(f"[INFO] Groq STT：{input_path.name}，{size_mb:.1f} MB，模型 {model}")
    if not needs_transcode(input_path, size_mb):
        return _post(input_path, api_key, model, language, prompt)
    fd, name = tempfile.mkstemp(prefix="audio-to-md-groq-", suffix=".mp3")
    os.close(fd)
    tmp_path = Path(name)
    try:
        compress_audio(input_path, tmp_path)
        if tmp_path.stat().st_size / 1024 / 1024 > SIZE_LIMIT_MB:
            sys.exit("[ERR] 壓縮後仍超過上傳上限，請先手動切段。")
        return _post(tmp_path, api_key, model, language, prompt)
    finally:
        try:
            tmp_path.unlink()
        except OSError:
            pass


def _post(upload_path: Path, api_key: str, model: str, language: str, prompt: str) -> dict:
    body, content_type = build_multipart(upload_path, model, language, prompt)
    req = urllib.request.Request(
        GROQ_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
            "User-Agent": "audio-to-md-groq/1.0",
            "Accept": "application/json",
        },
        method="POST",
    )
    log("[INFO] 上傳到 Groq 轉錄中...")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        sys.exit(f"[ERR] Groq API 錯誤 {e.code}：{err_body}")
    except urllib.error.URLError as e:
        sys.exit(f"[ERR] 網路錯誤：{e}")


def normalize_segments(data: dict) -> list[dict]:
    segments = data.get("segments") or []
    if segments:
        normalized = []
        for s in segments:
            text = str(s.get("text", "")).strip()
            if not text:
                continue
            logprob = s.get("avg_logprob")
            normalized.append({
                "start": float(s.get("start", 0)),
                "end": float(s.get("end", 0)),
                "text": text,
                "avg_logprob": float(logprob) if isinstance(logprob, (int, float)) else None,
            })
        return normalized
    text = str(data.get("text", "")).strip()
    duration = float(data.get("duration") or 0)
    return [{"start": 0.0, "end": duration, "text": text, "avg_logprob": None}] if text else []


def is_low_confidence(segment: dict, threshold: float) -> bool:
    logprob = segment.get("avg_logprob")
    return logprob is not None and logprob < threshold


def build_scaffold(
    stem: str,
    source: str,
    model: str,
    language: str,
    duration: float,
    segments: list[dict],
    chunk_min: int,
    lowconf_threshold: float = LOWCONF_THRESHOLD,
    part_info: dict | None = None,
) -> str:
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    with_hour = duration >= 3600
    dur_str = fmt_ts(duration, with_hour)
    yaml = (
        "---\n"
        f'title: "{stem.replace("_", " ")}"\n'
        f'source: "{source}"\n'
        "type: AV-transcript-pending\n"
        f"model: groq / {model}\n"
        f"language: {language}\n"
        f"duration: \"{dur_str}\"\n"
        f"segments: {len(segments)}\n"
        f'generated_at: "{now}"\n'
        "lang_out: zh-TW\n"
        "---\n\n"
    )
    head = f"# {stem.replace('_', ' ')}｜影音逐字稿知識庫\n\n"
    if part_info:
        head += (
            f"> [!important] 📄 長稿分檔：第 {part_info['idx']} / {part_info['total']} 部分"
            f"（{part_info['start']}–{part_info['end']}）\n"
            f"> **只校「這一個檔」**，校完換下一個 part；最後依 part 順序首尾相接＝完整稿。"
            f"做法見 `{part_info['guide']}`。\n\n"
        )
    head += proofread_header("groq")
    body = ""
    chunk_sec = max(1, int(chunk_min)) * 60
    cur_chunk = -1
    placeholder = (
        "> [!note] 段落摘要\n"
        "> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）\n"
        "> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）"
    )
    for s in segments:
        idx = int(s["start"] // chunk_sec)
        if idx != cur_chunk:
            cur_chunk = idx
            cstart = fmt_ts(idx * chunk_sec, with_hour)
            cend = fmt_ts(min((idx + 1) * chunk_sec, duration), with_hour)
            body += f"\n## ⏱ {cstart}–{cend}\n\n{placeholder}\n\n"
            body += "<!-- 原始逐字：逐行校稿，禁止刪句或跨時間戳搬移文字 -->\n\n"
        mark = "🔸" if is_low_confidence(s, lowconf_threshold) else ""
        body += f"**[{fmt_ts(s['start'], with_hour)}]** {mark}{s['text']}\n\n"
    tail = (
        "\n---\n\n"
        "## 📌 全篇重點（當前 Agent 填）\n\n"
        "> [!note] 重點 / 待辦 / 金句\n"
        "> **3-5 個重點**：（當前 Agent 將填入）\n"
        "> **待辦或行動項**：（若有）\n"
        "> **可摘金句**：（1-3 句）\n"
    )
    return yaml + head + body + tail


def process(args: argparse.Namespace) -> int:
    input_path = Path(args.input).expanduser()
    if not input_path.exists():
        sys.exit(f"[ERR] 找不到輸入檔：{input_path}")
    ext = input_path.suffix.lower()
    if ext not in AUDIO_EXTS and ext not in VIDEO_EXTS:
        sys.exit(f"[ERR] 不支援的格式：{ext}")
    out_dir = Path(args.output).expanduser() if args.output else input_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    data = transcribe_groq(input_path, args.model, args.language, args.prompt)
    stem = safe_stem(str(input_path))
    segments = normalize_segments(data)
    if not segments:
        sys.exit("[ERR] Groq 沒有回傳可用轉錄內容。")
    duration = float(data.get("duration") or max(s["end"] for s in segments))
    lang = args.language if args.language != "auto" else data.get("language", "auto")
    with_hour = duration >= 3600
    n_low = sum(1 for s in segments if is_low_confidence(s, args.lowconf_threshold))

    def _render(pseg: list, part_info: dict | None) -> str:
        return build_scaffold(stem, input_path.name, args.model, lang, duration, pseg,
                              args.chunk_min, args.lowconf_threshold, part_info)

    result = write_transcripts(
        str(out_dir), f"{stem}_groq_逐字稿知識庫", f"{stem}_groq_長稿校稿說明.txt",
        segments, duration, args.chunk_min, args.split_min, args.part_min,
        _render, lambda sec: fmt_ts(sec, with_hour))
    written = result["written"]

    json_path = out_dir / f"{stem}_groq.json"
    manifest_path = out_dir / f"{stem}_groq_manifest.json"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    outputs = [w[0] for w in written] + ([result["guide"]] if result["guide"] else []) + [json_path.name]
    manifest = {
        "source": str(input_path),
        "kind": "影片" if ext in VIDEO_EXTS else "音訊",
        "engine": "groq",
        "model": args.model,
        "language": lang,
        "duration_sec": round(duration, 1),
        "segments": len(segments),
        "lowconf_segments": n_low,
        "words": len(data.get("words") or []),
        "split": result["split"],
        "parts": [w[0] for w in written],
        "generated_at": datetime.datetime.now().isoformat(),
        "outputs": outputs,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    log("")
    log("✅ Phase 1 完成（Groq 雲端 STT）")
    log(f"   • 時長：{fmt_ts(duration, with_hour)}　語言：{lang}　段落：{len(segments)}　🔸低信心：{n_low}")
    if result["split"]:
        log(f"   • 長稿已自動切成 {len(written)} 個短檔（每檔約 {result['part_minutes']} 分鐘），避免被 AI 摘要：")
        for name, count, start, end in written:
            log(f"     - {name}（{start}–{end}，{count} 段）")
        log(f"   • 校稿說明：{result['guide']}")
    else:
        log(f"   • 逐字稿骨架：{out_dir / written[0][0]}")
    log(f"   • Groq JSON：{json_path}")
    log("")
    if result["split"]:
        log("👉 接著做 Phase 2：part 檔一份一份交給當前 Agent 校稿，全部校完再依序接起來。")
        log('   每份都說：「幫我校稿這份逐字稿，逐字保留、不要摘要、每個時間戳都留著：<part 路徑>」')
    else:
        log("👉 接著做 Phase 2：在當前 Codex、Claude 或 AntiGravity 裡說")
        log(f'   「幫我校稿並完成這份逐字稿知識庫（逐字保留、不要摘要、時間戳都留著）：{out_dir / written[0][0]}」')
    log(f"[DONE] Phase 1 done. output dir: {out_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="audio-to-md Phase 1：Groq 雲端 STT 把影音轉成 Markdown 逐字稿骨架。"
    )
    ap.add_argument("input", help="音訊或影片檔")
    ap.add_argument("-o", "--output", default=None, help="輸出資料夾（預設：輸入檔所在目錄）")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Groq STT 模型（預設 {DEFAULT_MODEL}）")
    ap.add_argument("--language", default="zh", help="語言代碼（中文建議 zh；也可 auto）")
    ap.add_argument("--chunk-min", type=int, default=DEFAULT_CHUNK_MIN, help="每段約 N 分鐘")
    ap.add_argument("--split-min", type=int, default=DEFAULT_SPLIT_MIN,
                    help=f"時長超過 N 分鐘 → 自動切成多個短檔（預設 {DEFAULT_SPLIT_MIN}；0=不分檔）")
    ap.add_argument("--part-min", type=int, default=DEFAULT_PART_MIN,
                    help=f"分檔時每檔約 N 分鐘（對齊到 chunk-min 倍數；預設 {DEFAULT_PART_MIN}）")
    ap.add_argument("--lowconf-threshold", type=float, default=LOWCONF_THRESHOLD,
                    help=f"avg_logprob 低於此值的片段標 🔸（預設 {LOWCONF_THRESHOLD}）")
    ap.add_argument(
        "--prompt",
        default=(
            "以下為繁體中文口語內容。專有名詞：Codex、ChatGPT、OpenAI、"
            "NotebookLM、Gemini、Groq、Whisper、GitHub、Obsidian、"
            "Firebase、Netlify、Python、JavaScript。"
        ),
        help="傳給 Groq Whisper 的詞彙提示。",
    )
    return ap


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099

# audio-to-md/scripts/audio_to_md_split.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA'
#!/usr/bin/env python3
"""audio-to-md 長稿分檔：本機 faster-whisper 與 Groq 兩條路線共用同一套規則。

只用標準函式庫，兩支 Phase 1 腳本都 import 這個檔，所以安裝時要和它們放在同一個資料夾。

規則：轉錄時長超過 split_min 分鐘時，依 part_min（對齊到 chunk_min 的倍數）切成多個短檔，
另寫一份給人看的「長稿校稿說明」；split_min 為 0 時不分檔。

這裡也放兩條路線共用的骨架開頭（校稿規則與兩層校稿），只有「Phase 1 文字從哪來」那幾句依引擎不同，
避免一條路線的規則改了、另一條沒跟上。
"""
from __future__ import annotations

import os
from typing import Callable

DEFAULT_SPLIT_MIN = 35   # 時長超過 N 分鐘 → 自動切成多個短檔；0 = 不分檔
DEFAULT_PART_MIN = 18    # 分檔時每檔約 N 分鐘（會對齊到 chunk-min 的倍數）


def plan_parts(segments: list, duration: float, chunk_min: int,
               split_min: int, part_min: int) -> tuple[bool, int, list[list]]:
    """回傳 (是否分檔, 每檔分鐘數, 各檔的 segments)。不分檔時只有一份，就是全部 segments。"""
    chunk_min = max(1, int(chunk_min))
    part_chunks = max(1, round(part_min / chunk_min)) if part_min > 0 else 1
    part_minutes = part_chunks * chunk_min
    do_split = split_min > 0 and duration > split_min * 60
    if not do_split:
        return False, part_minutes, [list(segments)]
    part_sec = part_minutes * 60
    buckets: dict[int, list] = {}
    for seg in segments:
        buckets.setdefault(int(seg["start"] // part_sec), []).append(seg)
    return True, part_minutes, [buckets[key] for key in sorted(buckets)]


def build_guide(duration: float, written: list) -> str:
    """長稿分檔後給使用者的純文字說明（一檔一次、校完自檢、最後依序串接）。"""
    dur_min = int(round(duration / 60))
    lines = [
        "【長稿分檔校稿說明】",
        "",
        f"你的錄音較長（約 {dur_min} 分鐘），已自動切成 {len(written)} 個短檔，",
        "目的是避免「太長 → AI 自行摘要、掉時間戳、內文被改寫」。",
        "",
        "檔案清單（依順序）：",
    ]
    for name, _count, start, end in written:
        lines.append(f"  {name}　（{start}–{end}）")
    lines += [
        "",
        "怎麼做（重點：一個檔一次，不要一次貼多個 part）：",
        "  1. 把 part1 檔交給當前 Agent，說：",
        "     「幫我校稿這份逐字稿，逐字不要摘要、保留每個時間戳：<part1 路徑>」",
        "  2. 校好後存成 part1 的 _校稿.md，並跑完工自檢：",
        "     python3 <audio-to-md>/scripts/check_proofread.py <part1 原稿> <part1 _校稿.md> --final",
        "     結果是 RESULT=PASS 才算這個 part 完成。",
        "  3. 換 part2，重複步驟 1–2……直到所有 part 都校完。",
        "  4. 最後把各 part 的校稿版「依 part 順序」首尾接起來＝完整逐字稿。",
        "     （時間戳是連續的，直接相接即可。）",
        "",
        "為什麼要分檔：",
        "  長稿一次塞進一則回覆會超過長度上限，AI 會偷偷改用「摘要」交差，",
        "  於是時間戳掉了、整段被壓縮。切成短檔後，每檔都短到能一次完整校完，",
        "  逐字稿就不會被壓縮——這是架構上的解法，不是靠提示詞硬撐。",
    ]
    return "\n".join(lines) + "\n"


def write_transcripts(
    out_dir: str,
    md_base: str,
    guide_name: str,
    segments: list,
    duration: float,
    chunk_min: int,
    split_min: int,
    part_min: int,
    render: Callable[[list, dict | None], str],
    fmt: Callable[[float], str],
) -> dict:
    """寫出逐字稿骨架（短稿一檔、長稿多檔＋說明），回傳寫了哪些檔。

    md_base：不含副檔名的檔名主體，例如 `<stem>_逐字稿知識庫` 或 `<stem>_groq_逐字稿知識庫`。
    render(該檔的 segments, part_info 或 None)：回傳該檔的 Markdown。
    fmt(秒數)：時間戳字串。
    """
    os.makedirs(out_dir, exist_ok=True)
    do_split, part_minutes, parts = plan_parts(segments, duration, chunk_min, split_min, part_min)
    written = []

    def _write(text: str, name: str) -> None:
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as handle:
            handle.write(text)

    if do_split:
        total = len(parts)
        for idx, part in enumerate(parts, 1):
            start, end = fmt(part[0]["start"]), fmt(part[-1]["end"])
            info = {"idx": idx, "total": total, "start": start, "end": end, "guide": guide_name}
            name = f"{md_base}_part{idx}of{total}.md"
            _write(render(part, info), name)
            written.append((name, len(part), start, end))
        _write(build_guide(duration, written), guide_name)
    else:
        name = f"{md_base}.md"
        _write(render(list(segments), None), name)
        written.append((name, len(segments), fmt(0), fmt(duration)))

    return {
        "split": do_split,
        "part_minutes": part_minutes,
        "written": written,
        "guide": guide_name if do_split else None,
    }


# ── 兩條路線共用的骨架開頭 ─────────────────────────────────────────────
# 骨架裡的佔位字「（當前 Agent 將填入」與留痕格式「（查證：原「…」→「…」）」是
# check_proofread.py 判斷的依據，改字前先改那支檢查器。

_RULES = (
    "> [!danger] 先讀這一段：逐字稿只校不縮\n"
    "> 稿子可能很長，Phase 2 的工作是**校對**，不是寫摘要。\n"
    "> 1. **每一行時間戳都留著**：`**[時間戳]**` 開頭的行一行都不能少，行內的話不刪、不併到別行、"
    "不改寫成書面語。能改的只有五件事：簡體轉繁體、確定是錯的字、標點、斷句、多人對話時在句首標講者。\n"
    "> 2. **摘要是加上去的，不是換上去的**：重點只寫在每段的「段落摘要」欄，原本的逐字一句都不拿掉。\n"
    "> 3. **一段一段改**：每次只動一個 `## ⏱ 時間段`，用 Edit 逐段處理；不要整份重寫——"
    "長稿一次輸出會碰到長度上限，模型就會悄悄改成摘要、時間戳也跟著掉。\n"
    "> 4. **一次回覆只交一段**：同一次回覆不塞兩段以上。斷句只加標點和換行，不增、不減、不換任何字，"
    "語助詞、重複、口頭禪都照留。\n"
    "> 5. **收尾自檢兩個數字**：校稿後 `**[` 開頭的行數不能少於原稿，也不能少於開頭 YAML 的 `segments`；"
    "中文字數至少是原稿的 0.95 倍，任何一段少了一成以上就是被縮寫了，那段重做。"
    "跑 `scripts/check_proofread.py <原稿> <校稿> --final`，看到 RESULT=PASS 才算完成。\n"
    "> 6. **另存新檔**：校好的版本存成 `_校稿.md`，原始骨架留著給自檢比對。\n\n"
)

_SOURCE = {
    "local": (
        "> [!info] Phase 1 已在本機做完，接下來交給當前 Agent\n"
        "> 本機 faster-whisper 已把聲音轉成文字（沒有上傳、不花 token）。"
        "接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "groq": (
        "> [!warning] 這份是雲端轉錄的\n"
        "> 音訊或影片已上傳到 Groq 轉成文字。只在使用者同意雲端轉錄時走這條路；"
        "不能上傳的素材請改用本機轉錄（`--local-only`）。\n\n"
        "> [!info] Phase 1 已由 Groq 做完，接下來交給當前 Agent\n"
        "> 之後的步驟和本機轉錄出來的骨架完全一樣，在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
}

_TODO = (
    "> 1) 校對：簡轉繁（台灣用語）、改錯字、補標點、斷句，意思不能變。\n"
    "> 2) 填好每段的「段落摘要」。3) 最後寫「全篇重點／待辦／金句」。\n\n"
)

_TWO_LAYERS = (
    "> [!tip] 兩層校對：先順語句，再查專有名詞\n"
    "> **第一層（語句）**：簡繁、錯字、標點、斷句、講者。不替講者補話、不改寫他沒說的內容；"
    "聽不清楚就標「（聽不清）」。\n"
    "> **第二層（專有名詞）**：轉錄最常出錯的是把少見的名字自信地寫成發音相近的常見詞。"
    "挑候選時看這個詞在句子裡扮演什麼角色，不是看信心分數："
    "當主詞而且後面接的是要人去做的動作、後面跟著「教授／公司／遊戲／書」這類身分或類別、"
    "前面有「叫做」「就是」帶出來、你自己也不確定真的存在的人名地名品牌書名機構，以及標了 🔸 的片段。\n"
    "> 候選通常有 5 到 20 個，逐一上網查：查到更可信的寫法才改，並留下紀錄，"
    "例如 `（查證：原「蒙特梭力」→「蒙特梭利」）`；查不到就保留原字，標 `⚠️ 專名待查證`；"
    "沒有上網查的工具就全部標 `⚠️ 專名待查證`，不要憑感覺改。每一處修改都要有外部依據和紀錄。\n"
)

_LOWCONF = {
    "local": "> 🔸 表示 Whisper 對這一句把握較低（avg_logprob 偏低），先看這些句子。\n\n",
    "groq": "> 🔸 表示 Groq 回傳的 avg_logprob 偏低，先看這些句子；把握低不代表可以刪改。\n\n",
}


def proofread_header(engine: str) -> str:
    """骨架開頭的校稿規則；engine 是 "local"（faster-whisper）或 "groq"。"""
    if engine not in _SOURCE:
        raise ValueError(f"unknown engine: {engine}")
    return _RULES + _SOURCE[engine] + _TODO + _TWO_LAYERS + _LOWCONF[engine]
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA

# audio-to-md/scripts/check_proofread.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4'
#!/usr/bin/env python3
"""audio-to-md Phase 2 完工自檢：比對 Phase 1 原稿與 `_校稿.md`，判斷有沒有被摘要或吃掉時間戳。

用法：
  python3 check_proofread.py <Phase 1 原稿.md> <_校稿.md> [--final] [--strict]

判斷（任一不符就 RESULT=FAIL，結束碼 1）：
  - 校稿的 `**[` 時間戳行數 ≥ 原稿，也 ≥ 原稿開頭 YAML 的 `segments`（分檔時就是該 part 的段數）。
  - 原稿的每個時間戳在校稿裡都還在（同一時間戳出現幾次就要留幾次）。
  - 原稿的每個 `## ⏱ 時間段` 在校稿裡都還在，而且該段時間戳行數 ≥ 原稿。
  - 逐字主體的中文字元數：全文 ≥ 原稿 ×0.95；任一時間段 ≥ 原稿 ×0.90（掉超過 10% 要重做該段）。
  - `--final`：摘要欄與重點欄的「（當前 Agent 將填入…）」都要換掉；原稿每個要填的欄位
    （摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）在校稿裡都要還在、而且有內容，
    留著（若有）（1-3 句）或整欄刪掉都算沒填完。沒有待辦就寫「無」。
  - `--strict`：逐字差異（增字、刪字、長度不同的換字）也算失敗。

字數只算時間戳行（含同一行內斷句換行）的文字，不算摘要欄；校稿加上的講者標示、
`（查證：…）`、`⚠️ 專名待查證`、`（聽不清）` 不計入，避免用加註掩蓋刪字。
逐字差異：去掉標點、空白與上述標註後逐段比對；有 OpenCC 時先把簡繁統一再比。
同長度的換字（確證錯字、查證專名）不列，加 `--show-replacements` 才列。
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

TS_LINE = re.compile(r"^\*\*\[(\d{1,2}:\d{2}(?::\d{2})?)\]\*\*")
SECTION = re.compile(r"^##\s*⏱\s*(.+?)\s*$")
OTHER_HEADING = re.compile(r"^#{1,6}\s")
CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿\U00020000-\U0002ebef]")
SEGMENTS_YAML = re.compile(r"^segments:\s*(\d+)\s*$", re.M)
PLACEHOLDER = "（當前 Agent 將填入"
# 骨架裡要 Phase 2 填的欄位：`> **欄名**：（佔位）`。全篇重點的「待辦」「金句」佔位是（若有）（1-3 句），
# 不含 PLACEHOLDER 字串，所以另外列；沒有待辦就寫「無」。
FIELD_LINE = re.compile(r"^>\s*\*\*([^*\n]{1,20})\*\*[:：]\s*(.*?)\s*$")
FIELD_PLACEHOLDERS = ("（若有）", "（1-3 句）")
ANNOTATIONS = (
    re.compile(r"[（(]\s*查證[:：][^）)]*[）)]"),
    re.compile(r"⚠️?\s*專名待查證"),
    re.compile(r"[（(]\s*聽不清\s*[）)]"),
    re.compile(r"\*\*[^*\n]{1,12}[：:]\*\*"),   # **講者A：**
    re.compile(r"🔸"),
)
NON_WORD = re.compile(r"[\W_]+", re.UNICODE)
SECTION_RATIO = 0.90
TOTAL_RATIO = 0.95


def _load_converter():
    try:
        import opencc  # type: ignore
    except ImportError:
        return None
    for config in ("s2t", "s2t.json"):
        try:
            converter = opencc.OpenCC(config)
            converter.convert("测试")
            return converter
        except Exception:
            continue
    return None


def split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            close = text.find("\n", end + 1)
            return text[4:end], text[close + 1:] if close != -1 else ""
    return "", text


def _squash(text: str) -> str:
    """NFKC＋去空白：半形 (若有)、少空格的（1-3句）都和骨架的佔位比得起來。"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


_PLACEHOLDER_KEY = _squash(PLACEHOLDER)
_FIELD_PLACEHOLDER_KEYS = {_squash(p) for p in FIELD_PLACEHOLDERS}


def is_placeholder_value(value: str) -> bool:
    key = _squash(value)
    return not key or key.startswith(_PLACEHOLDER_KEY) or key in _FIELD_PLACEHOLDER_KEYS


def field_values(body: str) -> list[tuple[str, str]]:
    """回傳 (欄名, 內容)。欄名後同一行是空的時，把接下來連續、非空、不是新欄位或新區塊的 `>` 行
    （例如 `> - 重點一` 條列）算進內容。"""
    lines = [line.strip() for line in body.splitlines()]
    out = []
    for i, line in enumerate(lines):
        field = FIELD_LINE.match(line)
        if not field:
            continue
        value = field.group(2)
        if not value.strip():
            extra = []
            for nxt in lines[i + 1:]:
                if not nxt.startswith(">") or FIELD_LINE.match(nxt):
                    break
                inner = nxt[1:].strip()
                if not inner or inner.startswith("[!"):
                    break
                extra.append(inner)
            value = " ".join(extra)
        out.append((field.group(1).strip(), value))
    return out


def unfilled_fields(raw: "Doc", proof: "Doc") -> list[str]:
    """原稿每個要填的欄位，校稿都要有同樣多個、而且填了內容（刪掉欄位不算填完）。"""
    problems = []
    for name, (raw_placeholders, raw_filled) in raw.fields.items():
        need = raw_placeholders + raw_filled
        if not raw_placeholders:
            continue
        filled = proof.fields.get(name, [0, 0])[1]
        if filled < need:
            problems.append(f"「{name}」要填 {need} 個，只填了 {filled} 個")
    return problems


class Doc:
    """時間段 → 時間戳條目 (ts, 文字) 的有序結構，加上全文時間戳行數與佔位數。"""

    def __init__(self, text: str):
        front, body = split_frontmatter(text)
        match = SEGMENTS_YAML.search(front)
        self.yaml_segments = int(match.group(1)) if match else None
        self.placeholders = body.count(PLACEHOLDER)
        # 欄名 → [佔位欄數, 已填欄數]
        self.fields: "dict[str, list[int]]" = {}
        for name, value in field_values(body):
            counts = self.fields.setdefault(name, [0, 0])
            if is_placeholder_value(value):
                counts[0] += 1
            else:
                counts[1] += 1
        self.sections: "OrderedDict[str, list[list[str]]]" = OrderedDict()
        self.ts_lines = 0
        current = None
        for raw_line in body.splitlines():
            line = raw_line.strip()
            section = SECTION.match(line)
            if section:
                current = self.sections.setdefault(section.group(1), [])
                continue
            if OTHER_HEADING.match(line):
                current = None
                continue
            ts = TS_LINE.match(line)
            if ts:
                self.ts_lines += 1
                if current is None:
                    current = self.sections.setdefault("（時間段之外）", [])
                current.append([ts.group(1), line[ts.end():].strip()])
                continue
            if (not line or line.startswith((">", "<!--", "---")) or current is None or not current):
                continue
            current[-1][1] += line   # 同一時間戳內的斷句換行

    def section_text(self, label: str) -> str:
        return "".join(entry[1] for entry in self.sections.get(label, []))


def strip_annotations(text: str) -> str:
    for pattern in ANNOTATIONS:
        text = pattern.sub("", text)
    return text


def cjk_count(text: str) -> int:
    return len(CJK.findall(strip_annotations(text)))


def normalize(text: str, converter) -> str:
    text = NON_WORD.sub("", strip_annotations(text)).lower()
    return converter.convert(text) if converter else text


def grouped(entries: list[list[str]]) -> "OrderedDict[str, str]":
    groups: "OrderedDict[str, str]" = OrderedDict()
    for ts, text in entries:
        groups[ts] = groups.get(ts, "") + text
    return groups


def diff_entries(label, raw_entries, proof_entries, converter, show_replacements):
    notes = []
    raw_groups, proof_groups = grouped(raw_entries), grouped(proof_entries)
    for ts, raw_text in raw_groups.items():
        if ts not in proof_groups:
            continue
        a, b = normalize(raw_text, converter), normalize(proof_groups[ts], converter)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            if tag == "delete":
                notes.append(f"DIFF {label} [{ts}] 刪「{a[i1:i2]}」")
            elif tag == "insert":
                notes.append(f"DIFF {label} [{ts}] 增「{b[j1:j2]}」")
            elif (i2 - i1) != (j2 - j1) or show_replacements:
                notes.append(f"DIFF {label} [{ts}] 換「{a[i1:i2]}」→「{b[j1:j2]}」")
    for ts in proof_groups:
        if ts not in raw_groups:
            notes.append(f"DIFF {label} [{ts}] 原稿沒有這個時間戳（不要自己新增時間戳）")
    return notes


def check(raw_text: str, proof_text: str, final: bool = False, strict: bool = False,
          show_replacements: bool = False, converter=None) -> tuple[bool, list[str]]:
    raw, proof = Doc(raw_text), Doc(proof_text)
    out: list[str] = []
    failures: list[str] = []

    out.append(f"opencc={'on' if converter else 'unavailable（簡繁沒有統一，同長度換字一律不列）'}")
    yaml_segments = raw.yaml_segments
    out.append(f"原稿 YAML segments={yaml_segments if yaml_segments is not None else '（沒有）'}　"
               f"時間戳行數：原稿 {raw.ts_lines}／校稿 {proof.ts_lines}")
    if proof.ts_lines < raw.ts_lines:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於原稿 {raw.ts_lines}")
    if yaml_segments is not None and proof.ts_lines < yaml_segments:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於 YAML segments {yaml_segments}")

    raw_total = sum(cjk_count(raw.section_text(label)) for label in raw.sections)
    proof_total = sum(cjk_count(proof.section_text(label)) for label in proof.sections)
    total_ratio = proof_total / raw_total if raw_total else 1.0
    out.append(f"逐字主體中文字數：原稿 {raw_total}／校稿 {proof_total}（{total_ratio:.0%}，需 ≥ {TOTAL_RATIO:.0%}）")
    if raw_total and proof_total < raw_total * TOTAL_RATIO:
        failures.append(f"全文中文字數只剩原稿的 {total_ratio:.0%}（需 ≥ {TOTAL_RATIO:.0%}）")

    diffs: list[str] = []
    for label, raw_entries in raw.sections.items():
        proof_entries = proof.sections.get(label)
        if proof_entries is None:
            failures.append(f"校稿少了時間段「{label}」")
            out.append(f"段 {label}：校稿沒有這一段 FAIL")
            continue
        raw_chars, proof_chars = cjk_count(raw.section_text(label)), cjk_count(proof.section_text(label))
        ratio = proof_chars / raw_chars if raw_chars else 1.0
        ok = len(proof_entries) >= len(raw_entries) and (not raw_chars or proof_chars >= raw_chars * SECTION_RATIO)
        out.append(f"段 {label}：原稿行數 {len(raw_entries)}／校稿行數 {len(proof_entries)}／"
                   f"原稿字數 {raw_chars}／校稿字數 {proof_chars}（{ratio:.0%}）{'OK' if ok else 'FAIL'}")
        if len(proof_entries) < len(raw_entries):
            failures.append(f"時間段「{label}」時間戳行數 {len(proof_entries)} 少於原稿 {len(raw_entries)}")
        if raw_chars and proof_chars < raw_chars * SECTION_RATIO:
            failures.append(f"時間段「{label}」字數掉到原稿的 {ratio:.0%}（掉超過 10%，重做這一段）")
        missing = Counter(ts for ts, _ in raw_entries) - Counter(ts for ts, _ in proof_entries)
        if missing:
            failures.append(f"時間段「{label}」少了時間戳：{', '.join(sorted(missing.elements()))}")
        diffs.extend(diff_entries(label, raw_entries, proof_entries, converter, show_replacements))

    missing_fields = unfilled_fields(raw, proof)
    if final and proof.placeholders:
        failures.append(f"還有 {proof.placeholders} 個「（當前 Agent 將填入…）」沒換掉（段落摘要或全篇重點）")
    if final and missing_fields:
        failures.append("摘要／重點欄沒填完或被刪掉：" + "；".join(missing_fields)
                        + "（待辦沒有就寫「無」，不要留（若有））")
    out.append(f"摘要／重點佔位剩 {proof.placeholders} 個，未填欄位 {len(missing_fields)} 種"
               + ("" if final else "（加 --final 時都必須是 0）"))

    shown = diffs[:60]
    if diffs:
        out.append(f"逐字差異 {len(diffs)} 處（每一處都要能說明是確證錯字或查證專名，否則改回原字）：")
        out.extend(shown)
        if len(diffs) > len(shown):
            out.append(f"…另有 {len(diffs) - len(shown)} 處未列出")
    if strict and diffs:
        failures.append(f"--strict：有 {len(diffs)} 處逐字差異")

    for failure in failures:
        out.append(f"FAIL：{failure}")
    out.append("RESULT=" + ("FAIL" if failures else "PASS"))
    return not failures, out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="audio-to-md Phase 2 完工自檢（原稿 vs 校稿）")
    parser.add_argument("raw", type=Path, help="Phase 1 產生的原始逐字稿骨架（或某個 part 檔）")
    parser.add_argument("proofread", type=Path, help="校稿後另存的 _校稿.md")
    parser.add_argument("--final", action="store_true", help="交付前：摘要欄與重點欄的佔位都要填完")
    parser.add_argument("--strict", action="store_true", help="逐字差異也算失敗")
    parser.add_argument("--show-replacements", action="store_true", help="也列出同長度的換字")
    args = parser.parse_args(argv)
    for path in (args.raw, args.proofread):
        if not path.is_file():
            print(f"找不到檔案：{path}", file=sys.stderr)
            return 2
    if args.raw.resolve() == args.proofread.resolve():
        print("原稿和校稿是同一個檔案：校稿要另存新檔，不覆寫原稿。", file=sys.stderr)
        return 2
    ok, lines = check(args.raw.read_text(encoding="utf-8"), args.proofread.read_text(encoding="utf-8"),
                      final=args.final, strict=args.strict, show_replacements=args.show_replacements,
                      converter=_load_converter())
    print(f"check_proofread：原稿 {args.raw.name}　校稿 {args.proofread.name}")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4

# audio-to-md/scripts/install.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819'
@echo off
chcp 65001 >nul 2>nul
setlocal EnableExtensions EnableDelayedExpansion
rem ASCII-ONLY: a .bat with Chinese bytes mis-parses on Big5/zh-TW (DBCS) consoles.
rem PYTHONUTF8 so embedded python -c Chinese output won't UnicodeEncodeError on cp1252.
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
title audio-to-md installer v1.4.0

echo.
echo ============================================================
echo   audio-to-md installer v1.4.0
echo   audio/video -^> transcript knowledge base (Groq-first)
echo ============================================================
echo.

set "INSTALL_DIR=%USERPROFILE%\.audio-to-md"
set "SCRIPT_DIR=%~dp0"
set "EXTRACT_DIR="
set "VENV_PY=%INSTALL_DIR%\venv\Scripts\python.exe"
set "WHISPER_MODEL=large-v3-turbo"

rem Self-contained install: detect whether we run inside the skill folder.
set "SKILL_SRC=%SCRIPT_DIR%.."
if not exist "%SKILL_SRC%\SKILL.md" (
    if exist "%SCRIPT_DIR%audio_to_md.py" (
        set "SKILL_SRC=%SCRIPT_DIR%"
    ) else (
        if not exist "%SCRIPT_DIR%skill.zip" (
            echo skill.zip not found. Please extract the whole installer package first.
            pause & exit /b 1
        )
        set "EXTRACT_DIR=%TEMP%\audio-to-md-skill-%RANDOM%%RANDOM%"
        set "ATM_ZIP=%SCRIPT_DIR%skill.zip"
        set "ATM_EXTRACT=!EXTRACT_DIR!"
        echo [prep] extracting skill files...
        powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath $env:ATM_ZIP -DestinationPath $env:ATM_EXTRACT -Force" >nul
        if errorlevel 1 ( echo Failed to extract skill.zip. Extract the whole package first. & pause & exit /b 1 )
        set "SKILL_SRC=!EXTRACT_DIR!\skill"
    )
)
if not exist "%SKILL_SRC%\scripts\requirements.txt" (
    echo Not found: %SKILL_SRC%\scripts\requirements.txt . Package incomplete.
    pause & exit /b 1
)

echo [Step 1/4] Checking Python...
set "PY_CMD="
set "PY_VER="
call :try_python py -3.12
call :try_python py -3.11
call :try_python py -3.10
call :try_python py -3.9
call :try_python py -3.14
call :try_python py -3.13
call :try_python py -3
call :try_python python
call :try_python python3
if "%PY_CMD%"=="" (
    echo No compatible Python found. Install Python 3.12 from https://www.python.org/downloads/
    echo Tick "Add Python to PATH", reopen this window, then run again.
    start https://www.python.org/downloads/
    pause & exit /b 1
)
echo    Found Python %PY_VER%: %PY_CMD%

echo.
echo [Step 2/4] Creating virtual environment...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
if exist "%VENV_PY%" (
    "%VENV_PY%" -c "import sys; raise SystemExit(0 if (3,9) <= sys.version_info[:2] <= (3,14) else 1)" >nul 2>nul
    if errorlevel 1 ( echo    old env invalid, rebuilding... & rmdir /S /Q "%INSTALL_DIR%\venv" >nul 2>nul ) else ( echo    exists, skip )
)
if not exist "%VENV_PY%" (
    %PY_CMD% -m venv "%INSTALL_DIR%\venv"
    if errorlevel 1 ( echo    venv creation failed, screenshot for teacher. & pause & exit /b 1 )
)

echo.
echo [Step 3/4] Installing faster-whisper (may take 1-3 min)...
"%VENV_PY%" -m pip install --upgrade pip --quiet
"%VENV_PY%" -m pip install --upgrade -r "%SKILL_SRC%\scripts\requirements.txt" --quiet
if errorlevel 1 ( echo    install failed, screenshot for teacher. & pause & exit /b 1 )
echo    packages installed

copy /Y "%SKILL_SRC%\scripts\audio_to_md.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy audio_to_md.py failed, screenshot for teacher. & pause & exit /b 1 )
copy /Y "%SKILL_SRC%\scripts\audio_to_md_groq.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy audio_to_md_groq.py failed, screenshot for teacher. & pause & exit /b 1 )
copy /Y "%SKILL_SRC%\scripts\audio_to_md_auto.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy audio_to_md_auto.py failed, screenshot for teacher. & pause & exit /b 1 )
rem audio_to_md.py and audio_to_md_groq.py import audio_to_md_split.py, so it must sit next to them.
copy /Y "%SKILL_SRC%\scripts\audio_to_md_split.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy audio_to_md_split.py failed, screenshot for teacher. & pause & exit /b 1 )
copy /Y "%SKILL_SRC%\scripts\check_proofread.py" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy check_proofread.py failed, screenshot for teacher. & pause & exit /b 1 )
copy /Y "%SKILL_SRC%\scripts\requirements.txt" "%INSTALL_DIR%\" >nul
if errorlevel 1 ( echo    copy requirements.txt failed, screenshot for teacher. & pause & exit /b 1 )
if not exist "%INSTALL_DIR%\audio_to_md_auto.py" ( echo    installed audio_to_md_auto.py missing, screenshot for teacher. & pause & exit /b 1 )
(
echo @echo off
echo "%VENV_PY%" "%INSTALL_DIR%\audio_to_md_auto.py" %%*
) > "%INSTALL_DIR%\audio-to-md.bat"

if not exist "%INSTALL_DIR%\cloud-upload-approved" (
    set "CLOUD_REPLY="
    set /P "CLOUD_REPLY=Allow Groq-first cloud STT, with local fallback? [y/N] "
    if /I "!CLOUD_REPLY!"=="Y" >"%INSTALL_DIR%\cloud-upload-approved" echo approved
    if /I "!CLOUD_REPLY!"=="YES" >"%INSTALL_DIR%\cloud-upload-approved" echo approved
)

rem Windows: keep a copy of transcribe.bat next to the engine; do not force it onto the desktop or a project.
if exist "%SKILL_SRC%\scripts\transcribe.bat" (
    copy /Y "%SKILL_SRC%\scripts\transcribe.bat" "%INSTALL_DIR%\" >nul
)

echo.
echo [Step 4/4] Downloading Whisper turbo model (large-v3-turbo, ~1.5GB)...
echo    First time takes a few minutes, please wait.
"%VENV_PY%" -c "from faster_whisper import WhisperModel; WhisperModel('%WHISPER_MODEL%', device='cpu', compute_type='int8'); print('   model ready: %WHISPER_MODEL%')"
if errorlevel 1 ( echo    model download failed - network issue? will auto-download on first use. )

echo.
echo Verifying...
"%VENV_PY%" -c "import faster_whisper, av, ctranslate2; print('   core packages OK')"
if errorlevel 1 ( echo    package import failed, screenshot for teacher. & pause & exit /b 1 )
"%VENV_PY%" "%INSTALL_DIR%\audio_to_md_auto.py" --help >nul
if errorlevel 1 ( echo    audio_to_md_auto.py verify failed, screenshot for teacher. & pause & exit /b 1 )
if defined EXTRACT_DIR rmdir /S /Q "%EXTRACT_DIR%" >nul 2>nul

echo    Verified!
echo.
echo ============================================================
echo   Installation complete!
echo ============================================================
echo.
echo This install has TWO parts (both needed):
echo.
echo [Part 1 - local engine] Done (this is what install.bat did).
echo    Easiest use: drag a video/audio file ONTO the launcher and release:
echo    --^> scripts\transcribe.bat
echo    Double-clicking the launcher alone does not pick a file.
echo    Material that must not be uploaded: run audio-to-md.bat --local-only "file" instead.
echo.
echo [Part 2 - three-agent shared skill]
echo    1. Run LazyPack Item 16 to prepare Codex, Claude, and AntiGravity entrypoints.
echo    2. Reload each installed Agent.
echo    3. Confirm "audio-to-md" appears in each Agent's Skills list.
echo.
pause
exit /b 0

:try_python
if defined PY_CMD exit /b 0
for /f "usebackq tokens=1,2 delims=|" %%v in (`%* -c "import sys; exe=sys.executable; ok=(3,9) <= sys.version_info[:2] <= (3,14) and 'WindowsApps' not in exe; print(f'{sys.version_info.major}.{sys.version_info.minor}|{exe}' if ok else '')" 2^>nul`) do (
    set "PY_CMD=%*"
    set "PY_VER=%%v"
)
exit /b 0
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819

# audio-to-md/scripts/install.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8'
#!/bin/bash
# ╔════════════════════════════════════════════════╗
# ║   audio-to-md 一鍵安裝器（Mac / Linux）          ║
# ║   Groq-first：把影音的聲音轉成 Markdown 逐字稿  ║
# ╚════════════════════════════════════════════════╝
#
# 使用方式：打開 Terminal → 輸入 bash 加空格 → 拖入此檔案 → 按 Enter

set -e
trap 'if [ -n "${EXTRACT_DIR:-}" ]; then rm -rf "$EXTRACT_DIR"; fi' EXIT

INSTALL_DIR="$HOME/.codex/audio-to-md"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
EXTRACT_DIR=""
WHISPER_MODEL="large-v3-turbo"

# 支援自足安裝：偵測是否在技能資料夾中執行
if [ -f "$(dirname "$SCRIPT_DIR")/SKILL.md" ]; then
    SKILL_SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
else
    # Fallback 舊安裝包或解壓縮模式
    if [ ! -f "$SCRIPT_DIR/skill.zip" ] && [ -f "$SCRIPT_DIR/audio_to_md.py" ]; then
        SKILL_SRC="$SCRIPT_DIR"
    else
        if [ ! -f "$SCRIPT_DIR/skill.zip" ]; then
            echo "找不到 skill.zip，請確認安裝包已完整解壓縮。"; exit 1
        fi
        EXTRACT_DIR="$(mktemp -d "${TMPDIR:-/tmp}/audio-to-md-skill.XXXXXX")"
        echo "📦 解壓縮技能檔..."
        unzip -q "$SCRIPT_DIR/skill.zip" -d "$EXTRACT_DIR"
        SKILL_SRC="$EXTRACT_DIR/skill"
    fi
fi

if [ ! -f "$SKILL_SRC/scripts/requirements.txt" ]; then
    echo "找不到 $SKILL_SRC/scripts/requirements.txt，請確認安裝包完整。"; exit 1
fi

echo ""
echo "╔════════════════════════════════════════════╗"
echo "║   audio-to-md 安裝程式 v1.4.0              ║"
echo "║   影音 → 逐字稿知識庫（Groq → 本機備援）     ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# ── Step 1/4：Python ───────────────────────────────────────────────────────
echo "🔍 Step 1/4：檢查 Python 版本..."
PY=""

OS_NAME="$(uname -s 2>/dev/null || echo unknown)"
MAC_MAJOR=0
if [ "$OS_NAME" = "Darwin" ] && command -v sw_vers >/dev/null 2>&1; then
    MAC_MAJOR="$(sw_vers -productVersion 2>/dev/null | cut -d. -f1)"
fi
MAX_PY_MINOR=14
if [ "$OS_NAME" = "Darwin" ] && [ "${MAC_MAJOR:-0}" -lt 14 ] 2>/dev/null; then
    # onnxruntime/faster-whisper wheels are most reliable on older macOS with Python 3.9-3.12.
    MAX_PY_MINOR=12
fi

supports_python_version() {
    major="$1"
    minor="$2"
    [ "$major" -eq 3 ] 2>/dev/null && [ "$minor" -ge 9 ] 2>/dev/null && [ "$minor" -le "$MAX_PY_MINOR" ] 2>/dev/null
}

for cmd in python3.12 python3.11 python3.10 python3.9 python3.14 python3.13 python3; do
    if command -v "$cmd" &>/dev/null; then
        ver=$("$cmd" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null)
        major=$(echo "$ver" | cut -d. -f1); minor=$(echo "$ver" | cut -d. -f2)
        if supports_python_version "$major" "$minor"; then
            PY="$cmd"; echo "   ✅ 找到 $cmd (Python $ver)"; break
        else
            echo "   ⏭️  $cmd 版本 $ver 不在本工具支援範圍，跳過"
        fi
    fi
done
if [ -z "$PY" ]; then
    echo "   ❌ 找不到相容的 Python"
    echo "   👉 前往 https://www.python.org/downloads/ 下載 Python 3.12，裝完重開 Terminal 再執行"
    if [ "$OS_NAME" = "Darwin" ] && [ "${MAC_MAJOR:-0}" -lt 14 ] 2>/dev/null; then
        echo "   ℹ️  你的 macOS 較舊，請使用 Python 3.12，避免 3.13+ 的 onnxruntime 相容性問題。"
    fi
    open "https://www.python.org/downloads/" 2>/dev/null || true; exit 1
fi

# ── Step 2/4：venv ─────────────────────────────────────────────────────────
echo ""
echo "📦 Step 2/4：建立虛擬環境..."
mkdir -p "$INSTALL_DIR"
if [ -x "$INSTALL_DIR/venv/bin/python3" ]; then
    venv_ver=$("$INSTALL_DIR/venv/bin/python3" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null || echo "0.0")
    venv_major=$(echo "$venv_ver" | cut -d. -f1); venv_minor=$(echo "$venv_ver" | cut -d. -f2)
    if supports_python_version "$venv_major" "$venv_minor"; then
        echo "   ⏭️  虛擬環境已存在，跳過"
    else
        echo "   ⚠ 舊虛擬環境 Python $venv_ver 不相容，重新建立..."
        rm -rf "$INSTALL_DIR/venv"
    fi
elif [ -d "$INSTALL_DIR/venv" ]; then
    echo "   ⚠ 舊虛擬環境不完整，重新建立..."
    rm -rf "$INSTALL_DIR/venv"
fi
if [ ! -x "$INSTALL_DIR/venv/bin/python3" ]; then
    "$PY" -m venv "$INSTALL_DIR/venv"
    echo "   ✅ $INSTALL_DIR/venv"
fi

# ── Step 3/4：套件（faster-whisper，內含 PyAV 可直接解影音）──────────────────
echo ""
echo "📥 Step 3/4：安裝 faster-whisper（含影音解碼，可能 1-3 分鐘）..."
# 用 python3 -m pip，不直接叫 bin/pip：venv 搬過位置時 bin/pip 的 shebang 會指到舊路徑而無法執行（2026-11-29 實測）。
"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip --quiet 2>/dev/null || true
if ! "$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade -r "$SKILL_SRC/scripts/requirements.txt" --quiet; then
    echo "   ❌ 套件安裝失敗。請確認 Python 版本為 3.12，或截圖回報老師。"
    exit 1
fi
echo "   ✅ 套件安裝完成"

# 啟動器：從技能資料夾安裝時直接指向主版本 scripts/，主版本更新後不必重裝、不會版本分岔。
# 只有從 skill.zip 暫時解壓安裝（暫存資料夾結束後會刪掉）時，才把腳本複製到安裝資料夾。
ROUTER_FILES="audio_to_md_auto.py audio_to_md_groq.py audio_to_md.py audio_to_md_split.py check_proofread.py requirements.txt"
if [ -n "$EXTRACT_DIR" ]; then
    for name in $ROUTER_FILES; do
        cp "$SKILL_SRC/scripts/$name" "$INSTALL_DIR/"
    done
    ROUTER_PATH="$INSTALL_DIR/audio_to_md_auto.py"
else
    ROUTER_PATH="$SKILL_SRC/scripts/audio_to_md_auto.py"
fi
{
    echo '#!/bin/bash'
    echo 'DIR="$HOME/.codex/audio-to-md"'
    printf 'ROUTER=%q\n' "$ROUTER_PATH"
    echo 'if [ ! -f "$ROUTER" ]; then'
    echo '    echo "找不到 audio-to-md router：${ROUTER}。請重跑全域技能 audio-to-md/scripts/install.sh。" >&2'
    echo '    exit 1'
    echo 'fi'
    echo 'exec "$DIR/venv/bin/python3" "$ROUTER" "$@"'
} > "$INSTALL_DIR/audio-to-md"
chmod +x "$INSTALL_DIR/audio-to-md"
echo "   ✅ 啟動器 $INSTALL_DIR/audio-to-md → $ROUTER_PATH"

if [ ! -f "$INSTALL_DIR/cloud-upload-approved" ] && [ -t 0 ]; then
    printf "正式轉錄是否允許先上傳到 Groq，再於失敗時改用本機 faster-whisper？[y/N] "
    read -r AUDIO_TO_MD_CLOUD_REPLY
    case "$AUDIO_TO_MD_CLOUD_REPLY" in
        y|Y|yes|YES)
            printf "approved\n" > "$INSTALL_DIR/cloud-upload-approved"
            chmod 600 "$INSTALL_DIR/cloud-upload-approved"
            ;;
    esac
fi

# 確保技能目錄 scripts/ 下的 transcribe.command 擁有可執行權限
if [ -f "$SKILL_SRC/scripts/transcribe.command" ]; then
    chmod +x "$SKILL_SRC/scripts/transcribe.command"
fi

# 已有三 Agent 共用的 Python 工具 loader（chezmoi 管理）時，不改 shell profile：
# 共用指令 audio-to-md 由 python-tools 的 bin/ 提供，PATH 由 loader 負責。
SHARED_LOADER="$HOME/.config/agent-tools/python-tools.env"
if [ -f "$SHARED_LOADER" ]; then
    echo "   ⏭️  偵測到共用 loader（${SHARED_LOADER}），不修改 shell profile；請用共用指令 audio-to-md。"
else
    SHELL_RC=""
    if [ -f "$HOME/.zshrc" ]; then SHELL_RC="$HOME/.zshrc"
    elif [ -f "$HOME/.bash_profile" ]; then SHELL_RC="$HOME/.bash_profile"
    elif [ -f "$HOME/.bashrc" ]; then SHELL_RC="$HOME/.bashrc"; fi
    if [ -n "$SHELL_RC" ] && ! grep -q "audio-to-md" "$SHELL_RC" 2>/dev/null; then
        { echo ""; echo '# audio-to-md'; echo 'export PATH="$HOME/.codex/audio-to-md:$PATH"'; } >> "$SHELL_RC"
    fi
fi

# ── Step 4/4：預先下載 Whisper turbo 模型（約 1.5GB）─────────────────────────
echo ""
echo "🧠 Step 4/4：下載 Whisper turbo 模型（large-v3-turbo，約 1.5GB）..."
echo "   ⏳ 這是 audio-to-md 比文字工具多的一步，第一次需要幾分鐘，請耐心等。"
echo "      （中文一律用 turbo＝品質底線，不降級成小模型）"
set +e   # 模型下載失敗（網路中斷）不應中止整個安裝；第一次使用時會自動補下載
"$INSTALL_DIR/venv/bin/python3" - "$WHISPER_MODEL" << 'PYDL'
import sys
from faster_whisper import WhisperModel
WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
print("   ✅ 模型已就緒：" + sys.argv[1])
PYDL
DL_RC=$?
set -e
if [ "$DL_RC" -ne 0 ]; then
    echo "   ⚠ 模型這次沒下載完（多半是網路）——不影響安裝，第一次轉檔時會自動補下載，或重跑本安裝程式。"
fi

# ── 驗證 ────────────────────────────────────────────────────────────────────
echo ""
echo "🧪 驗證安裝..."
"$INSTALL_DIR/venv/bin/python3" -c "import faster_whisper, av, ctranslate2; print('   核心套件 OK')"
"$INSTALL_DIR/audio-to-md" --help >/dev/null 2>&1 && echo "   ✅ 驗證通過！"

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                      🎉 安裝完成！                          ║"
echo "╠══════════════════════════════════════════════════════════════╣"
echo "║  三 Agent 共用 Skill 已安裝到共用主版本。                 ║"
echo "║  請依 LazyPack Item 16 確認 Codex / Claude / AntiGravity 入口。 ║"
echo "║  各 Agent 重載後用同一份 Markdown 做 Phase 2。             ║"
echo "║                                                            ║"
echo "║  最簡單用法：                                               ║"
echo "║  直接在全域技能的 scripts/ 目錄下雙擊執行：                 ║"
echo "║  👉 transcribe.command (轉逐字稿.command)                   ║"
echo "║  把影音拖進視窗按 Enter 即可，成品會直接生成於原始檔旁。      ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "  拿到 .md 後交給當前 Codex、Claude 或 AntiGravity，說「幫我校稿並完成這份逐字稿知識庫」。"
echo "  🔧 也可手動：$INSTALL_DIR/audio-to-md ~/Desktop/錄音.m4a"
echo "  🔒 素材不能上傳時：$INSTALL_DIR/audio-to-md --local-only ~/Desktop/錄音.m4a"
echo ""
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8

# audio-to-md/scripts/place_desktop_launcher.ps1
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737'
# 把拖檔啟動器「直接放到桌面」成一個可拖放的 .bat（不用捷徑 .lnk）。
# 為什麼不用捷徑：把檔案拖到「.bat 本體」上，Windows 才會可靠地把它當 %1 參數傳入；
# 拖到「指向 .bat 的捷徑」在實機上不一定會傳參數（學員回報：視窗一閃就關、沒輸出）。
# 本檔以 UTF-8 (含 BOM) 儲存，讓 Windows PowerShell 5.1 也能正確讀中文/emoji。
# 用 GetFolderPath('Desktop') 取正確桌面（含 OneDrive 重新導向）；Copy-Item 為 Unicode-safe。
$ErrorActionPreference = 'Stop'
$installDir = Join-Path $env:USERPROFILE '.audio-to-md'
$src        = Join-Path $installDir 'transcribe.bat'
try {
    if (-not (Test-Path $src)) {
        Write-Host "   找不到 $src，略過放桌面啟動器。"
        exit 0
    }
    $desktop = [Environment]::GetFolderPath('Desktop')
    if ([string]::IsNullOrEmpty($desktop)) { $desktop = Join-Path $env:USERPROFILE 'Desktop' }
    # 清掉舊版留下的壞捷徑(.lnk)：否則桌面會同時有 .lnk 和 .bat，隱藏副檔名時看起來一樣、學員會點到壞的那個。
    $oldLnk = Join-Path $desktop '🎤 拖檔轉逐字稿.lnk'
    if (Test-Path -LiteralPath $oldLnk) { Remove-Item -LiteralPath $oldLnk -Force -ErrorAction SilentlyContinue; Write-Host "   （已移除舊版桌面捷徑 .lnk）" }
    $dest = Join-Path $desktop '🎤 拖檔轉逐字稿.bat'
    Copy-Item -LiteralPath $src -Destination $dest -Force
    Write-Host "   ✅ 桌面已放可拖放啟動器：🎤 拖檔轉逐字稿.bat"
} catch {
    Write-Host "   （桌面啟動器沒放成功，不影響使用：$($_.Exception.Message)）"
    Write-Host "   你仍可用：$src（把檔案拖上去）"
    exit 0
}
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737

# audio-to-md/scripts/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94'
faster-whisper
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94

# audio-to-md/scripts/transcribe.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413'
@echo off
chcp 65001 >nul 2>nul
setlocal EnableExtensions
title Drag-to-Transcribe (audio-to-md)

rem ASCII-ONLY on purpose. A .bat that contains Chinese bytes mis-parses on Big5/zh-TW
rem (DBCS codepage) consoles: cmd reads the file under the system codepage and the
rem multibyte sequences desync line parsing (setlocal -> "tlocal", echo -> "ho", etc).
rem Rich Chinese guidance is printed by audio_to_md.py (UTF-8 safe). chcp 65001 here is
rem only so Python's Chinese OUTPUT displays correctly; this .bat itself stays ASCII.

set "DIR=%USERPROFILE%\.audio-to-md"
set "PY=%DIR%\venv\Scripts\python.exe"
set "LOG=%DIR%\last_run.log"
set "FAIL=0"
set "DONE=0"
>"%LOG%" echo [start] %DATE% %TIME% first="%~1" 2>nul

if not exist "%PY%" (
    call :logf "[error] engine-missing" "%PY%"
    echo.
    echo Engine not found at: %DIR%
    echo Please run install.bat once first, then use this launcher.
    echo.
    pause
    exit /b 1
)

if "%~1"=="" (
    >>"%LOG%" echo [info] no file dropped 2>nul
    echo.
    echo HOW TO USE: drag a video/audio file ONTO this file and release.
    echo Use drag-and-drop. Double-click does NOT pass a file.
    echo.
    pause
    exit /b 0
)

:loop
if "%~1"=="" goto done
call :logf "[file]" "%~nx1"
echo.
echo ============================================================
call :show "Transcribing" "%~nx1"
echo (First run downloads the speech model ~1.5GB; please wait.)
echo ============================================================
rem Strip trailing backslash from %~dp1: otherwise -o "C:\folder\" makes \" an escaped
rem quote and Python gets an invalid path (Windows C-runtime quoting trap).
set "ODIR=%~dp1"
if "%ODIR:~-1%"=="\" set "ODIR=%ODIR:~0,-1%"
"%PY%" "%DIR%\audio_to_md_auto.py" "%~1" -o "%ODIR%"
if errorlevel 1 (
    call :logf "[fail]" "%~nx1"
    call :show "[X] FAILED" "%~nx1"
    set /a FAIL+=1
) else (
    call :logf "[ok]" "%~nx1"
    call :show "[OK] done" "%~nx1"
    set /a DONE+=1
    start "" "%ODIR%"
)
shift
goto loop

:done
>>"%LOG%" echo [done] DONE=%DONE% FAIL=%FAIL% 2>nul
echo.
echo ------------------------------------------------------------
if %FAIL% gtr 0 (
    echo Done %DONE%, failed %FAIL%. Please screenshot this window for your teacher.
    echo Details: %LOG%
) else (
    echo All done ^(%DONE% file^(s^)^).
)
echo The transcript .md is saved NEXT TO your original file.
echo Next step: give that .md to the current Codex, Claude, or AntiGravity Agent for Phase 2.
echo ------------------------------------------------------------
echo.
pause
exit /b 0

rem -- safe display of "label: name" (name may contain & ^| ^< ^>) --
:show
setlocal EnableDelayedExpansion
set "label=%~1"
set "name=%~2"
echo !label!: !name!
endlocal
goto :eof

rem -- safe log append (caller quotes the name; safe even inside () blocks / names with ) ) --
:logf
>>"%LOG%" echo %~1 %~2 2>nul
goto :eof
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413

# audio-to-md/scripts/transcribe.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D'
#!/bin/bash
# audio-to-md｜雙擊我，把影片/錄音檔拖進視窗按 Enter，就會轉成逐字稿知識庫。
# 素材不能上傳到雲端時，不要用拖檔；改在 Terminal 跑：audio-to-md --local-only "<檔案>"
# 或直接帶參數執行本檔：transcribe.command --local-only（其餘參數會原樣交給 router）。
#
# 找 router 的順序（不再假設安裝資料夾裡有一份複本）：
#   1. 和本檔同一個資料夾的 audio_to_md_auto.py（在全域技能 scripts/ 裡雙擊時，就是主版本）
#   2. install.sh 建的啟動器 ~/.codex/audio-to-md/audio-to-md（指向主版本或安裝時的複本）
#   3. 舊版安裝留下的 ~/.codex/audio-to-md/audio_to_md_auto.py
DIR="$HOME/.codex/audio-to-md"
SELF_DIR="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
PY="$DIR/venv/bin/python3"
RUN=()

if [ -x "$PY" ] && [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/audio_to_md_auto.py" ]; then
    RUN=("$PY" "$SELF_DIR/audio_to_md_auto.py")
elif [ -x "$DIR/audio-to-md" ]; then
    RUN=("$DIR/audio-to-md")
elif [ -x "$PY" ] && [ -f "$DIR/audio_to_md_auto.py" ]; then
    RUN=("$PY" "$DIR/audio_to_md_auto.py")
fi

if [ "${#RUN[@]}" -eq 0 ]; then
    echo "找不到本機引擎：沒有 ${PY}，或找不到 audio_to_md_auto.py。"
    echo "請先在全域技能 audio-to-md/scripts/ 跑一次 install.sh，再用這個檔。"
    read -r -p "按 Enter 關閉..." _
    exit 1
fi

echo "============================================================"
echo " audio-to-md 拖檔轉逐字稿"
echo "============================================================"
echo "把影片或錄音檔『拖進這個視窗』，然後按 Enter："
read -r -e f

# 去掉拖檔可能帶上的外層引號；否則把反斜線跳脫（空格/括號/&/'…）還原
f="${f# }"; f="${f% }"
if [ "${f#\"}" != "$f" ] && [ "${f%\"}" != "$f" ]; then
    f="${f#\"}"; f="${f%\"}"
elif [ "${f#\'}" != "$f" ] && [ "${f%\'}" != "$f" ]; then
    f="${f#\'}"; f="${f%\'}"
else
    # Terminal 拖檔會把空格、括號、&、單引號等用反斜線跳脫 → 一律還原
    f="$(printf '%s' "$f" | sed -E 's/\\(.)/\1/g')"
fi

if [ -z "$f" ] || [ ! -f "$f" ]; then
    echo "沒有收到有效的檔案路徑。"
    read -r -p "按 Enter 關閉..." _
    exit 1
fi

outdir="$(dirname "$f")"
echo ""
echo "轉錄中：$(basename "$f")"
echo "（Groq 優先；本機備援第一次會下載語音模型約 1.5GB，需幾分鐘）"
"${RUN[@]}" "$f" -o "$outdir" "$@"
rc=$?
echo ""
if [ "$rc" -eq 0 ]; then
    if [ -z "${AUDIO_TO_MD_NO_OPEN:-}" ]; then
        open "$outdir" 2>/dev/null
    fi
    echo "✅ 完成。輸出的『*_逐字稿知識庫.md』就在原始檔旁邊。"
    echo "下一步：把那個 .md 交給當前 Codex、Claude 或 AntiGravity，說"
    echo "「幫我校稿並完成這份逐字稿知識庫（簡繁/錯字/斷句＋段落摘要＋重點）」"
else
    echo "⚠ 轉檔沒成功，請截圖這個視窗回報老師。"
fi
echo ""
read -r -p "按 Enter 關閉..." _
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command"

# audio-to-md/tests/test_audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1'
"""audio-to-md 腳本測試：分檔、Groq 路線、router、校稿自檢、拖檔啟動器、文件旗標一致性。

不上傳、不轉錄、不下載模型：Groq 呼叫用假資料取代，啟動器用假的 venv python。
執行：python3 -m unittest discover -s tests（在 audio-to-md 資料夾裡）
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

import audio_to_md_split as split  # noqa: E402
import audio_to_md_groq as groq  # noqa: E402
import audio_to_md_auto as router  # noqa: E402
import check_proofread as proof  # noqa: E402


def make_segments(minutes: int, step_sec: int = 30, logprob: float = -0.3) -> list[dict]:
    segs = []
    for start in range(0, minutes * 60, step_sec):
        segs.append({"start": float(start), "end": float(start + step_sec - 1),
                     "text": f"第{start}秒這一句話", "avg_logprob": logprob})
    return segs


class SplitTests(unittest.TestCase):
    def test_short_audio_is_not_split(self):
        segs = make_segments(20)
        do_split, minutes, parts = split.plan_parts(segs, 20 * 60, 6, 35, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)
        self.assertEqual(len(parts[0]), len(segs))
        self.assertEqual(minutes, 18)

    def test_long_audio_splits_into_aligned_parts(self):
        segs = make_segments(50)
        do_split, minutes, parts = split.plan_parts(segs, 50 * 60, 6, 35, 18)
        self.assertTrue(do_split)
        self.assertEqual(minutes, 18)
        self.assertEqual(len(parts), 3)
        self.assertEqual(sum(len(p) for p in parts), len(segs))
        self.assertTrue(all(s["start"] < 18 * 60 for s in parts[0]))

    def test_split_min_zero_disables_splitting(self):
        segs = make_segments(90)
        do_split, _, parts = split.plan_parts(segs, 90 * 60, 6, 0, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)

    def test_write_transcripts_writes_parts_and_guide(self):
        segs = make_segments(40)
        with tempfile.TemporaryDirectory() as tmp:
            result = split.write_transcripts(
                tmp, "demo_逐字稿知識庫", "demo_長稿校稿說明.txt", segs, 40 * 60, 6, 35, 18,
                lambda pseg, info: f"parts={len(pseg)} info={bool(info)}\n", lambda sec: f"{int(sec)}s")
            names = sorted(os.listdir(tmp))
            self.assertTrue(result["split"])
            self.assertIn("demo_逐字稿知識庫_part1of3.md", names)
            self.assertIn("demo_長稿校稿說明.txt", names)
            guide = Path(tmp, "demo_長稿校稿說明.txt").read_text(encoding="utf-8")
            self.assertIn("check_proofread.py", guide)


class GroqRouteTests(unittest.TestCase):
    def test_normalize_keeps_avg_logprob(self):
        data = {"segments": [{"start": 0, "end": 2, "text": " 你好 ", "avg_logprob": -1.2},
                             {"start": 2, "end": 3, "text": "  "}]}
        segs = groq.normalize_segments(data)
        self.assertEqual(len(segs), 1)
        self.assertEqual(segs[0]["avg_logprob"], -1.2)

    def test_scaffold_marks_low_confidence(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "清楚發音", "avg_logprob": -1.5},
                {"start": 3.0, "end": 5.0, "text": "正常一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("demo", "demo.m4a", "m", "zh", 5.0, segs, 6)
        self.assertIn("**[00:00]** 🔸清楚發音", md)
        self.assertIn("**[00:03]** 正常一句", md)

    def _run_process(self, minutes: int, extra: list[str]) -> tuple[Path, dict]:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "lecture.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": minutes * 60.0, "language": "zh",
                "segments": make_segments(minutes, logprob=-0.2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out"), *extra])
        with mock.patch.object(groq, "transcribe_groq", return_value=data), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.process(args), 0)
        manifest = json.loads((tmp / "out" / "lecture_groq_manifest.json").read_text(encoding="utf-8"))
        return tmp / "out", manifest

    def test_groq_long_audio_is_split_like_local_route(self):
        out, manifest = self._run_process(60, [])
        self.assertTrue(manifest["split"])
        self.assertEqual(len(manifest["parts"]), 4)
        self.assertTrue((out / "lecture_groq_逐字稿知識庫_part1of4.md").is_file())
        self.assertTrue((out / "lecture_groq_長稿校稿說明.txt").is_file())
        part = (out / "lecture_groq_逐字稿知識庫_part2of4.md").read_text(encoding="utf-8")
        self.assertIn("長稿分檔：第 2 / 4 部分", part)

    def test_groq_short_audio_stays_single_file(self):
        out, manifest = self._run_process(10, [])
        self.assertFalse(manifest["split"])
        self.assertTrue((out / "lecture_groq_逐字稿知識庫.md").is_file())

    def test_groq_split_can_be_disabled(self):
        _, manifest = self._run_process(60, ["--split-min", "0"])
        self.assertFalse(manifest["split"])


    def test_unsupported_format_is_transcoded_and_temp_removed_on_failure(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.aiff"
        audio.write_bytes(b"fake")
        self.assertTrue(groq.needs_transcode(audio, 0.1))
        self.assertFalse(groq.needs_transcode(tmp / "memo.m4a", 0.1))
        self.assertTrue(groq.needs_transcode(tmp / "memo.m4a", groq.SIZE_LIMIT_MB + 1))
        made: list[Path] = []
        uploaded: list[Path] = []

        def fake_compress(src, dst):
            made.append(dst)
            dst.write_bytes(b"mp3")
            return dst

        def fake_post(path, *rest):
            uploaded.append(path)
            raise SystemExit("[ERR] Groq API 錯誤 401：bad key")

        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio", side_effect=fake_compress), \
                mock.patch.object(groq, "_post", side_effect=fake_post), \
                redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                groq.transcribe_groq(audio, "m", "zh", "")
        self.assertEqual(uploaded, made, "aiff 要先轉檔，上傳的是轉好的 mp3，不是原檔")
        self.assertFalse(made[0].exists(), "上傳失敗也要刪掉暫存 mp3")

    def test_native_format_is_uploaded_as_is(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.m4a"
        audio.write_bytes(b"fake")
        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio") as compress, \
                mock.patch.object(groq, "_post", return_value={"text": "x"}) as post, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.transcribe_groq(audio, "m", "zh", ""), {"text": "x"})
        compress.assert_not_called()
        self.assertEqual(post.call_args[0][0], audio)

    def test_blank_env_key_stops_before_upload(self):
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": "   \n"}):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": " k1 "}):
            self.assertEqual(groq.load_api_key(), "k1")

    def test_empty_key_file_stops_before_upload(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "secrets").mkdir(parents=True)
        (home / ".codex" / "secrets" / "groq_api_key").write_text("\n")
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(groq.Path, "home", return_value=home):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))

    def test_zero_chunk_min_does_not_crash_scaffold(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))


def run_router(args: list[str], env_extra: dict | None = None) -> subprocess.CompletedProcess:
    home = tempfile.mkdtemp()
    try:
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = home
        env.update(env_extra or {})
        return subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), *args],
                              capture_output=True, text=True, env=env, timeout=60)
    finally:
        shutil.rmtree(home, ignore_errors=True)


class RouterTests(unittest.TestCase):
    def test_groq_command_receives_split_settings(self):
        result = run_router(["talk.m4a", "--allow-cloud", "--dry-run", "--split-min", "40", "--part-min", "12"])
        self.assertEqual(result.returncode, 0, result.stderr)
        groq_line = next(l for l in result.stdout.splitlines() if "audio_to_md_groq.py" in l)
        self.assertIn("--split-min 40", groq_line)
        self.assertIn("--part-min 12", groq_line)
        self.assertIn("--lowconf-threshold", groq_line)

    def test_local_only_never_routes_to_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--allow-cloud", "--dry-run"],
                            {"AUDIO_TO_MD_ALLOW_CLOUD": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("local-only=yes upload=no", result.stdout)
        self.assertNotIn("route=groq", result.stdout)
        self.assertNotIn("audio_to_md_groq.py", result.stdout)
        self.assertIn("engine_planned=faster-whisper", result.stdout)

    def test_local_only_ignores_standing_approval_file(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "audio-to-md").mkdir(parents=True)
        (home / ".codex" / "audio-to-md" / "cloud-upload-approved").write_text("approved\n")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(home)
        base = [sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), "talk.m4a", "--dry-run"]
        with_approval = subprocess.run(base, capture_output=True, text=True, env=env, timeout=60)
        self.assertIn("route=groq", with_approval.stdout)
        local = subprocess.run(base + ["--local-only"], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotIn("route=groq", local.stdout)

    def test_local_only_conflicts_with_engine_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--engine", "groq", "--dry-run"])
        self.assertEqual(result.returncode, 2)

    def test_engine_faster_whisper_is_local(self):
        result = run_router(["talk.m4a", "--engine", "faster-whisper", "--allow-cloud", "--dry-run"])
        self.assertNotIn("route=groq", result.stdout)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md.py" in l)
        self.assertIn("--split-min 35", local_line)

    def test_router_lines_come_before_child_output_when_piped(self):
        # 子程序（本機路線）會因為格式不支援而失敗，但 router 的第一行一定要是 local-only=yes upload=no。
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bad = tmp / "notes.txt"
        bad.write_text("x")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(tmp)
        env["PATH"] = "/usr/bin:/bin"   # 不要找到真的 audio-to-md-python
        result = subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), str(bad), "--local-only",
                                 "-o", str(tmp / "out")], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "local-only=yes upload=no", result.stdout)
        self.assertEqual(lines[1], "route=faster-whisper model=large-v3-turbo", result.stdout)
        self.assertNotIn("engine_used", result.stdout)

    def test_invalid_numbers_are_rejected(self):
        for flags in (["--chunk-min", "0"], ["--part-min", "0"], ["--split-min", "-1"], ["--beam-size", "0"]):
            result = run_router(["talk.m4a", "--local-only", "--dry-run", *flags])
            self.assertEqual(result.returncode, 2, flags)
        self.assertEqual(run_router(["talk.m4a", "--local-only", "--dry-run", "--split-min", "0"]).returncode, 0)

    def test_dry_run_warns_about_missing_input(self):
        result = run_router(["no-such-file.m4a", "--local-only", "--dry-run"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning=input-missing", result.stdout)

    def test_failure_reason_uses_last_err_line(self):
        stderr = "[INFO] x\n[ERR] Groq API 錯誤 429：{\"error\": {\"message\": \"rate   limit\"}}\n"
        self.assertEqual(router.groq_failure_reason(stderr, 1),
                         'groq-exit-1: Groq API 錯誤 429：{"error": {"message": "rate limit"}}')
        self.assertEqual(router.groq_failure_reason("", 3), "groq-exit-3")
        self.assertTrue(router.groq_failure_reason("Traceback\nKeyError: 'x'\n", 1).endswith("KeyError: 'x'"))


RAW = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

> [!danger] 鐵律

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）
> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）

<!-- 原始逐字 -->

**[00:00]** 今天我们来谈谈怎么准备一场报告然后要先想清楚听众是谁

**[00:05]** 🔸然后呢就是那个结构要先讲结论再讲理由

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）

**[06:01]** 第二段我们讲声音的部分要注意停顿和重音

**[06:20]** 最后提醒大家每天练习十分钟就会有进步

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：（當前 Agent 將填入）
"""

GOOD = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：準備報告先想聽眾。
> **關鍵字**：報告、聽眾

**[00:00]** **講者A：** 今天我們來談談，怎麼準備一場報告？
然後要先想清楚：聽眾是誰。

**[00:05]** 🔸然後呢，就是那個結構，要先講結論，再講理由。

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：聲音要注意停頓。

**[06:01]** 第二段我們講聲音的部分，要注意停頓和重音。

**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：先想聽眾、先講結論。
"""


class ProofreadCheckTests(unittest.TestCase):
    def test_simplified_vs_traditional_is_not_a_diff_with_opencc(self):
        converter = proof._load_converter()
        if converter is None:
            self.skipTest("這個直譯器沒有 OpenCC（用 python-tools-python 跑才測得到）")
        _, lines = proof.check(RAW, GOOD, converter=converter)
        self.assertFalse([l for l in lines if l.startswith("DIFF")], "\n".join(lines))

    def test_good_proofread_passes_final(self):
        ok, lines = proof.check(RAW, GOOD, final=True)
        self.assertTrue(ok, "\n".join(lines))
        self.assertIn("RESULT=PASS", lines[-1])
        self.assertTrue(any("原稿行數 2／校稿行數 2" in l for l in lines))

    def test_missing_timestamp_fails(self):
        bad = GOOD.replace("**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。\n", "")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("少了時間戳：06:20" in l for l in lines))
        self.assertTrue(any("少於 YAML segments 4" in l for l in lines))

    def test_summarised_section_fails(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。", "談報告。")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("掉超過 10%" in l for l in lines))

    def test_annotations_do_not_mask_deletion(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。",
                           "今天談報告。（查證：原聽寫「一二三四五六七八九十一二三四五六七八九十」→「X」）")
        ok, _ = proof.check(RAW, bad)
        self.assertFalse(ok)

    def test_placeholders_block_final_only(self):
        unfinished = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：（當前 Agent 將填入這段的 2-3 句重點）")
        self.assertTrue(proof.check(RAW, unfinished)[0])
        ok, lines = proof.check(RAW, unfinished, final=True)
        self.assertFalse(ok)
        self.assertTrue(any("沒換掉" in l for l in lines))

    def test_deleted_filler_is_listed_and_strict_fails(self):
        raw = RAW.replace("🔸然后呢就是那个结构要先讲结论再讲理由", "🔸然後呢就是那個結構要先講結論再講理由")
        trimmed = GOOD.replace("🔸然後呢，就是那個結構", "🔸結構")
        ok, lines = proof.check(raw, trimmed)
        self.assertTrue(any(l.startswith("DIFF") and "刪" in l for l in lines), "\n".join(lines))
        strict_ok, _ = proof.check(raw, trimmed, strict=True)
        self.assertFalse(strict_ok)

    def test_final_requires_todo_and_quote_fields(self):
        raw = RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                          "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        left = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                            "> **3-5 個重點**：先想聽眾、先講結論。\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        ok, lines = proof.check(raw, left, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        self.assertTrue(proof.check(raw, left)[0], "沒加 --final 時不擋")
        filled = left.replace("**待辦或行動項**：（若有）", "**待辦或行動項**：無").replace(
            "**可摘金句**：（1-3 句）", "**可摘金句**：先講結論再講理由。")
        self.assertTrue(proof.check(raw, filled, final=True)[0])

    def _raw_with_todo(self):
        return RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                           "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")

    def test_final_accepts_bulleted_values_on_following_lines(self):
        bulleted = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                                "> **3-5 個重點**：\n> - 先想聽眾\n> - 先講結論\n"
                                "> **待辦或行動項**：\n> - 每天練十分鐘\n> **可摘金句**：先講結論再講理由。\n")
        ok, lines = proof.check(self._raw_with_todo(), bulleted, final=True)
        self.assertTrue(ok, "\n".join(lines))

    def test_final_empty_field_followed_by_next_field_is_unfilled(self):
        empty = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                             "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：\n> **可摘金句**：\n\n> 不相干的引言\n")
        ok, lines = proof.check(self._raw_with_todo(), empty, final=True)
        self.assertFalse(ok, "\n".join(lines))

    def test_final_catches_halfwidth_and_unspaced_placeholders(self):
        sloppy = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                              "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：(若有)\n> **可摘金句**：（1-3句）\n")
        ok, lines = proof.check(self._raw_with_todo(), sloppy, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        halfwidth = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：(當前Agent將填入這段的2-3句重點)")
        self.assertFalse(proof.check(RAW, halfwidth, final=True)[0])

    def test_final_fails_when_summary_fields_are_deleted(self):
        no_summary = GOOD.replace("> **摘要**：聲音要注意停頓。\n", "")
        ok, lines = proof.check(RAW, no_summary, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("「摘要」要填 2 個，只填了 1 個" in l for l in lines))
        no_points = GOOD.split("## 📌 全篇重點")[0]
        self.assertFalse(proof.check(RAW, no_points, final=True)[0])

    def test_cli_refuses_same_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "a.md")
            path.write_text(RAW, encoding="utf-8")
            self.assertEqual(proof.main([str(path), str(path)]), 2)


class LocalScaffoldTests(unittest.TestCase):
    def test_local_scaffold_survives_zero_chunk_min(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))

    def test_local_manifest_names_engine(self):
        source = (SCRIPTS / "audio_to_md.py").read_text(encoding="utf-8")
        self.assertIn('"engine": "faster-whisper"', source)
        self.assertNotIn("弱機可改 small", source)



class ScaffoldParityTests(unittest.TestCase):
    """兩條路線的骨架要帶同一套校稿規則；以前 Groq 版少了好幾條。"""

    KEY_RULES = ("一次回覆只交一段", "（查證：原「", "⚠️ 專名待查證", "沒有上網查的工具",
                 "check_proofread.py", "_校稿.md", "看這個詞在句子裡扮演什麼角色")

    def test_both_engines_share_every_rule(self):
        for engine in ("local", "groq"):
            header = split.proofread_header(engine)
            for rule in self.KEY_RULES:
                self.assertIn(rule, header, f"{engine} 少了：{rule}")
        self.assertIn("Groq", split.proofread_header("groq"))
        self.assertNotIn("上傳到 Groq", split.proofread_header("local"))
        with self.assertRaises(ValueError):
            split.proofread_header("other")

    def test_groq_scaffold_uses_shared_header(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("groq"), md)

    def test_local_scaffold_uses_shared_header(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("local"), md)

    def test_groq_run_ends_with_next_step_and_done_line(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "talk.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": 120.0, "language": "zh", "segments": make_segments(2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out")])
        buf = io.StringIO()
        with mock.patch.object(groq, "transcribe_groq", return_value=data), redirect_stdout(buf):
            self.assertEqual(groq.process(args), 0)
        out = buf.getvalue()
        self.assertIn("Phase 2", out)
        self.assertIn("[DONE] Phase 1 done.", out.strip().splitlines()[-1])

    def test_router_accepts_older_flags(self):
        result = run_router(["talk.m4a", "--local-only", "--dry-run", "--auto", "--model", "large-v3"])
        self.assertEqual(result.returncode, 0, result.stderr)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md.py" in l)
        self.assertIn("--model large-v3", local_line)


class LauncherTests(unittest.TestCase):
    def _home_with_fake_python(self, tmp: Path) -> Path:
        venv_bin = tmp / "home" / ".codex" / "audio-to-md" / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        fake = venv_bin / "python3"
        fake.write_text('#!/bin/bash\nprintf "%s\\n" "$@" > "$HOME/argv.log"\nexit 0\n')
        fake.chmod(0o755)
        return tmp / "home"

    def _run(self, command: Path, home: Path, media: Path, *args: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "HOME": str(home), "AUDIO_TO_MD_NO_OPEN": "1"}
        return subprocess.run(["/bin/bash", str(command), *args], input=f"{media}\n\n", capture_output=True,
                              text=True, env=env, timeout=30)

    def test_uses_router_next_to_the_command(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        skill_scripts = tmp / "skill" / "scripts"
        skill_scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", skill_scripts / "transcribe.command")
        (skill_scripts / "audio_to_md_auto.py").write_text("# router\n")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(skill_scripts / "transcribe.command", home, media, "--local-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        argv = (home / "argv.log").read_text().splitlines()
        self.assertEqual(os.path.realpath(argv[0]), os.path.realpath(skill_scripts / "audio_to_md_auto.py"))
        self.assertIn(str(media), argv)
        self.assertEqual(argv[-1], "--local-only")

    def test_falls_back_to_installed_launcher(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        launcher = home / ".codex" / "audio-to-md" / "audio-to-md"
        launcher.write_text('#!/bin/bash\nprintf "%s\\n" launcher "$@" > "$HOME/argv.log"\n')
        launcher.chmod(0o755)
        project = tmp / "project" / "200_Reference" / "scripts"
        project.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", project / "transcribe.command")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(project / "transcribe.command", home, media)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((home / "argv.log").read_text().splitlines()[0], "launcher")

    def test_reports_missing_engine(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "home").mkdir()
        lone = tmp / "lone"
        lone.mkdir()
        shutil.copy(SCRIPTS / "transcribe.command", lone / "transcribe.command")
        result = self._run(lone / "transcribe.command", tmp / "home", tmp / "none.m4a")
        self.assertEqual(result.returncode, 1)
        self.assertIn("找不到本機引擎", result.stdout)

    def test_shell_scripts_parse_and_command_is_executable(self):
        for name in ("install.sh", "transcribe.command"):
            subprocess.run(["/bin/bash", "-n", str(SCRIPTS / name)], check=True)
        self.assertTrue(os.access(SCRIPTS / "transcribe.command", os.X_OK))
        install = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("audio_to_md_split.py", install)
        self.assertIn("audio_to_md_split.py", (SCRIPTS / "install.bat").read_text(encoding="utf-8"))


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_every_documented_router_flag_is_accepted(self):
        parser = router.build_parser()
        known = {opt for action in parser._actions for opt in action.option_strings}
        rows = [line for line in self.skill.splitlines() if line.startswith("| `--")]
        self.assertGreater(len(rows), 4)
        for row in rows:
            flag = re.match(r"\| `(--[a-z-]+)", row).group(1)
            self.assertIn(flag, known, f"SKILL.md 旗標表寫了 router 不接受的 {flag}")

    def test_local_only_route_is_documented(self):
        self.assertIn("--local-only", self.skill)
        self.assertIn("--engine faster-whisper", self.skill)
        self.assertIn("check_proofread.py", self.skill)

    def test_usage_guide_does_not_allow_merging_timestamp_lines(self):
        guide = (SKILL / "references" / "usage-guide.md").read_text(encoding="utf-8")
        self.assertNotIn("整併成通順段落", guide)
        self.assertIn("不合併", guide)

    def test_no_dangling_doc_vlm_pointer(self):
        self.assertNotIn("doc-vlm-to-md", self.skill)


class InstallerPipTests(unittest.TestCase):
    """A moved venv keeps a working python3 but bin/pip's shebang points at the old place (exit 126)."""

    def test_installer_runs_pip_through_python(self):
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertNotRegex(text, r'venv/bin/pip"\s')
        self.assertIn('venv/bin/python3" -m pip install --upgrade -r', text)

    def test_installer_runs_with_moved_venv(self):
        """Run the pip step of install.sh against a venv whose bin/pip has a dead shebang."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        venv_bin = tmp / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "pip").write_text("#!/nonexistent/python3\n", encoding="utf-8")
        (venv_bin / "pip").chmod(0o755)
        log = tmp / "calls.txt"
        fake = venv_bin / "python3"
        fake.write_text(f'#!/bin/bash\necho "$@" >> "{log}"\n', encoding="utf-8")
        fake.chmod(0o755)
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        start = text.index('"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip')
        end = text.index("fi", text.index("if ! ", start)) + 2
        snippet = "set -e\n" + text[start:end] + "\necho DONE\n"
        out = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True,
                             env={**os.environ, "INSTALL_DIR": str(tmp), "SKILL_SRC": str(SKILL)})
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("DONE", out.stdout)
        self.assertIn("-m pip install --upgrade -r", log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1

test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" && echo "audio-to-md installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
python3 -m py_compile "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
```

本機引擎驗證：

```bash
{{CODEX_HOME}}/audio-to-md/audio-to-md --help
```
