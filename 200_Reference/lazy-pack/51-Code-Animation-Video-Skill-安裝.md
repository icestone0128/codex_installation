# 51-Code Animation Video Skill 安裝

> 2026-10-09 建立。把作者自己寫的「用程式做動畫影片」需求範本做成 Codex／Claude／AntiGravity 三 Agent 共用的 `code-animation-video` skill。
> 2026-10-18 改版為 0.3.0：以三個開源（MIT）的「原理解說動畫」工作流為主體，加入**旁白解說片**模式（子句對畫面、三色主題、授權照片與 AI 影片層），原本的歌詞 MV、配樂短片保留為第二種模式。
> 2026-10-23 升級為 0.4.0：補上三個上游 repo 在 10-18 的更新——ComfyUI 參考 runner `h3_runner.py`（本機或另一台電腦的 NVIDIA GPU 生成 AI 影片）、自動算審查截圖時間的 `review_times.py`、Windows 相容（終端機不支援中文時腳本不會當掉；`codex_images.py` 改從 stdin 傳任務給 Codex）、強調線條、照片授權網址，以及 `theme.json` 欄位說明與六條新的踩坑紀錄。
> 2026-10-23 修正為 0.4.1：用一個全新 Agent 從零做一支 51 秒、6 格的解說片驗收，把它找到的問題修掉——平行製作的每一格可以先預覽自己套色後的畫面（`preview_frames.py --frame`）、派工說明與官方規則的衝突逐條講定、照片來源字樣放大到手機讀得到、AI 影片沒有首幀也能先估價、小元素在動不再被判成「畫面靜止」、字型缺字檢查。另外 HyperFrames 上游在 10-21 退役了 A 模式依賴的官方工作流，`hf_official.py fetch` 改成自動使用最後一個還有它的版本，不會再蓋掉能用的快取。
> 2026-10-23 修正為 0.4.2：旁白說明跟上 voice-reply 0.3.1。ElevenLabs 失敗的原因不再被截在 HTTP 標頭，`engines.json` 會記下完整的 `elevenlabs-failed:402:paid_plan_required:<說明>`，交付說明照抄即可；想先確認 ElevenLabs 能不能用，加 `--no-fallback` 只跑 ElevenLabs。腳本沒有改動。
> 給一個主題（可附歌曲、旁白、歌詞、照片），Agent 自己把整支片做完、自己驗收：交付 MP4、SRT、可修改的原始專案、素材清單、分鏡與交付說明。

## 這個 Item 解決什麼

直接把需求貼給 Agent 也能做出影片，但實測會反覆遇到同一批問題：畫面上傳給第三方分析、試片檔變成第二個主檔、SVG 物件跑出畫面、第 0 格空白、文字停留太短、檢查靠臨場發揮、歌詞字幕和原詞不一致或對不上拍、旁白片的字幕出現簡體或錯字、各段畫面看起來不像同一部片。這個 skill 把做法固定下來，分成兩種模式：

| 模式 | 用在 | 怎麼做 |
| :-- | :-- | :-- |
| **A 旁白解說片**（預設） | 原理、科普、教學、說明 | 一句旁白一格，畫面跟著「子句」揭示；用 HyperFrames 官方 faceless-explainer 腳本組裝；三色主題＋單一字型（源石黑體）；可加 Wikimedia 授權照片、生成圖與 MiniMax H3 AI 影片；每個子句截圖自我審查 |
| **B 單一主檔短片** | 歌詞 MV、祝福片、配樂短片 | 一個 HTML、一條時間軸；先量音檔，逐句時間表的字只用原稿；沒有音訊就生成原創配樂；先試片再全片 |

兩種模式共用品味規則（緩動、節奏、停留、中文排版，全附數字）、審查循環、成品量測與交付說明契約。

本 Item 安裝 `code-animation-video`（寫入 `{{SYNC_ROOT}}/skills/code-animation-video`）與它依賴的共用 `video-tool-evaluation`：

- **共用腳本**：`check_render.py`（量尺寸、fps、編碼、音軌、長度、截斷、黑畫面、靜止、近乎空白、靜音、破音，`--loudness` 另量響度與 true peak，並拼抽查畫面）、`preview_frames.py`（不渲染、不上傳，抓任意時間點；一定移除 `GEMINI_API_KEY`／`GOOGLE_API_KEY`）、`sheet.py`（contact sheet）、`hw_check.py`（依硬體建議 worker 數與 AI 影片路線）。
- **A 模式腳本**：
  - `hf_official.py`：把 HyperFrames 官方 skills 稀疏 clone 到共用資料區（不進任何 skills 目錄），並用 `HYPERFRAMES_SKIP_SKILLS=1` 開專案。
  - `fetch_fonts.py`：抓最新版源石黑體與 Latin 字型，記錄 SHA-256。
  - `narrate_lines.py`：逐句旁白，走共用 voice-reply，記錄實際引擎。
  - `voice_meta.py`：用原稿子句加停頓偵測對時間，`--gain-db` 調響度。
  - `fix_voice.py`：唸錯字時整句替換、等比伸縮回原長度。
  - `apply_shots.py`、`unify_frames.py`、`patch_captions.py`、`theme.py`（三色與字型，可反覆重套）、`subset_fonts.py`（字型瘦身）、`meta_srt.py`（SRT）。
  - 媒體層：`find_images.py`（Wikimedia，只收公有領域、CC0、CC BY、CC BY-SA）、`codex_images.py`、`treat_images.py`、`place_media.py`、`ai_video.py`（H3 提示詞、雲端估價或生成、抽格檢查）、`h3_runner.py`（ComfyUI 的 H3 參考 runner，伺服器可以在別台電腦）。
  - 審查：`review_times.py`（從組裝好的 index 與 `audio_meta.json` 算出每個子句結束前 0.15 秒的截圖時間）。
- **B 模式腳本**：`audio_probe.py`、`lyrics_timeline.py`（逐句時間表，字永遠用原稿）、`stt_words.py`（本機逐字聽寫）、`synth_score.py`（原創配樂）、`make_pilot.py`（試片）。
- **範本與起始專案**：`assets/explainer/`（三色主題、鏡頭、媒體、AI 影片規格、逐格派工說明、共用主角 SVG）、`assets/starter/`（B 模式可直接渲染的起始專案）。
- **參考文件**：兩種模式的完整流程、品味規則、審查循環、媒體層、旁白、硬體、兩份踩坑紀錄、填空範本、第三方授權。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 整支 AI 生成的寫實短劇 | 用 [[50-Local-AI-Short-Film-Skill-安裝]]。這裡的 AI 影片只當解說片的 2–4 段素材 |
| 剪輯既有影片 | 用 [[29-Video-Processing-Automation-Skill-安裝]] |
| 逐關審核腳本與設計、以圖庫素材或實拍為主 | 用 [[30-Video-Creation-Automation-Skill-安裝]] |
| 下載受版權保護的歌曲、圖片、影片 | 不代為下載；照片只收自由授權，其他由使用者提供並負責 |
| 9:16 直式 | 只有明確指定才做，不自動裁切 |
| 安裝 Breeze TTS 2 | 本 Item 不裝，旁白也不用它：一律走 `voice-reply` 的男聲／女聲路線。要和上游一樣的預設聲音，用 `voice-reply --engine edge --voice-gender female`（見 skill 的 `references/narration.md`）。Breeze TTS 2 在 Apple Silicon Mac 由 [[53-Media-Asset-Kit-Skill-安裝]] 安裝，只給短劇做角色參考音（非商用） |
| 沒有網路的電腦 | 第一次要從 npm 下載 HyperFrames、從 GitHub 抓官方腳本與字型、從 CDN 載入 GSAP；旁白的 Edge／ElevenLabs 也要連網 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`；已照 [[16-Codex-全域-Skills-跨裝置同步]] 建好三個 Agent 的 skills 入口。
- Node.js 22 以上（`npx` 跑 HyperFrames）。macOS：`brew install node`；Windows：`winget install OpenJS.NodeJS`。
- FFmpeg 與 ffprobe、git。
- Python 3.9 以上；A 模式的 `sheet.py`、`treat_images.py`、`subset_fonts.py` 要 Pillow 與 fontTools，[[34-Python-Tools-全域工具包安裝]] 的 `python-tools-python` 都有。
- A 模式旁白：[[37-Voice-Reply-Skill-安裝]]（男聲或女聲路線）。
- 建議一起裝：[[26-HyperFrames-Skill-安裝]]、[[29-Video-Processing-Automation-Skill-安裝]]（B 模式聽寫用的 `transcribe_preferred.py`）、[[53-Media-Asset-Kit-Skill-安裝]]（AI 影片的雲端 runner）、`image-generator`（生成圖）。
- 記憶體 8 GB 也能跑，但一次只跑一個渲染（`--workers 1`）。

## 安裝方式（共用步驟）

1. 複製文末「內建 Skill 完整安裝內容」整段腳本執行，把 `video-tool-evaluation` 與 `code-animation-video` 寫入 `{{SYNC_ROOT}}/skills/`。
2. 確認環境（只讀）：

   ```bash
   node --version
   ffmpeg -version | head -1
   HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1 npx --yes hyperframes@latest doctor
   python3 "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hw_check.py"
   ```

   `HYPERFRAMES_SKIP_SKILLS=1` 不能省：HyperFrames 的 `init` 與 `skills update` 會把官方 skills 寫進每個 Agent 的全域 skills 目錄，在三個 Agent 共用 skills 主版本的環境裡，會蓋掉改過的 skill，也會讓 Codex 的 skill 清單多出約 20 筆。

3. 取得官方腳本（A 模式用，放在 `~/.local/share/agent-tools/hyperframes-official`，不是 skill）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_official.py" fetch
   ```

4. 冒煙測試（B 模式起始專案）：

   ```bash
   SKILL="{{SYNC_ROOT}}/skills/code-animation-video"
   mkdir -p ~/cav-smoke && cp -R "$SKILL/assets/starter" ~/cav-smoke/project
   mkdir -p ~/cav-smoke/project/audio
   python3 "$SKILL/scripts/synth_score.py" --duration 12 --hits 0.4 --whoosh 5.2 --out ~/cav-smoke/project/audio/track.wav
   cd ~/cav-smoke/project
   HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest lint .
   HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@latest render . -q draft -o ~/cav-smoke/smoke.mp4
   python3 "$SKILL/scripts/check_render.py" ~/cav-smoke/smoke.mp4 --audio audio/track.wav --transitions 5.2
   ```

   預期：`lint` 0 錯誤，最後一行 `result=PASS`。冒煙測試的資料夾用完可以移到垃圾桶。

## 安裝後的驗證

- `python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" --self-test` 顯示 62/62。
- `python3 "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_official.py" path` 印出 `FE=` 與官方腳本的 commit。還沒有快取時先跑 `fetch`：上游已退役官方工作流，它會印出「using <commit>, the last commit that does」並改用最後一個還有它的版本。
- 開新的 Agent 對話，說「用 `$code-animation-video` 做一支 60 秒解說『為什麼月亮有圓缺』的動畫，男聲旁白」。Agent 應該先建資料夾與 `TOOL_EVALUATION.md`，再寫分鏡與旁白稿，不會只交分鏡或程式碼。

## 使用方式

完整填空範本在 skill 的 `references/brief-template.md`，附了一個教師節歌曲 MV 的寫法範例。最簡單的用法：

```text
用 $code-animation-video 上網查資料，做一支 90 秒、解說「為什麼飛機飛得起來」的動畫，給國中生上課用，女聲旁白。
```

```text
用 $code-animation-video 為附上的歌曲做歌詞 MV，歌詞以附上的文字檔為準。
```

沒填的欄位 Agent 會自己決定並寫進 `BRIEF.md`（例如三色預設黑底、米白字、橘色重點）。只有兩種情況會停下來問：要旁白卻不知道男聲女聲，或缺少無法替代的素材。

## 三 Agent adapter

- 共用步驟：三個 Agent 執行同一組腳本、同一份官方腳本快取、同一條 `npx hyperframes@latest` 渲染路線，產出相同的資料夾結構與 `DELIVERY.md`。
- Codex adapter：sandbox 要能連 github.com、api.github.com、registry.npmjs.org、cdn.jsdelivr.net、Google Fonts、commons.wikimedia.org（用 ComfyUI 生成 AI 影片時，還要能連到它的位址），並能寫入影片資料夾、`~/.npm`、`~/.cache/hyperframes`、`~/.local/share/agent-tools/` 與系統暫存資料夾（單格預覽）。抽查畫面用內建看圖工具；生圖用原生 image 工具；逐格製作有 subagent 時派工，沒有就依序做。
- Claude adapter：用 Bash 執行，渲染與旁白放背景；抽查畫面用 Read 開圖；逐格製作用 Agent 工具派 sub-agent（使用者同意 token 用量後），撞到用量上限時用 SendMessage 接續同一個 sub-agent，不重派。
- AntiGravity adapter：用終端機工具執行；抽查畫面用它的看圖或瀏覽器能力；生圖用它的原生圖像工具；平行 Agent 可用時逐格派工。
- Fallback：Agent 不能看圖時，交付說明要寫「抽查畫面未經目視」，請使用者自己開 contact sheet；沒有 shell 時，使用者照 skill 的流程文件自己執行指令；沒有 AI 影片生成器時，用 `ai_video.py prompt` 產出提示詞與首幀，到別處生成再放回。
- 驗證：`check_render.py` 的 `result=PASS` 與 `render_check.json`；A 另有 `--loudness` 的響度與 `audio_meta.json`，B 另有 `lyrics_timeline.py check` 的 `errors=0`。

## 整合報告

### 來源

- B 模式的需求範本與教師節 MV 範例是作者自己寫的。
- A 模式改編自三個開源 repo：`mathruffian-dot/claude-motion-explainer`、`claude-motion-explainer-images`、`claude-motion-explainer-video`（MIT，Copyright (c) 2026 mathruffian-dot）；其中品味規則與審查循環又改編自 `whaleyxbt/claude-motion`（MIT，Copyright (c) 2026 whaleyxbt）。兩份 MIT 授權全文保留在 skill 的 `references/third-party-licenses.md`。三個 repo 是包含關係（影片版包含圖片版，圖片版包含基本版，共用檔案內容相同），所以一起整合。
- 依賴 HeyGen 的 HyperFrames CLI 與官方 skills（Apache-2.0），官方 skills 只放在快取，不複製進 skill。
- A 模式的 3D 格（three.js）另外會讀 [[26-HyperFrames-Skill-安裝]] 裝好的 `three` skill，並由主控 Agent 在派工前把 three 的傳統 script 版放進專案 `assets/lib/`（相容上限 r149，見 `references/threejs-frames.md`）。

### 設計取捨

- **一個 skill、兩種模式**：上游每個 repo 拆成三個 skill（主流程、品味規則、審查循環）；這裡改成一個 skill 的參考文件，skill 資料夾裡只有一個 `SKILL.md`，Codex 清單不多出項目。
- **官方工作流已退役仍照用**：HyperFrames 上游 2026-10-21 移除了 `faceless-explainer` 等工作流 skill，改成七個知識型 skill。A 模式的組裝腳本（工作包、字幕、組裝、轉場）只在舊版有，所以 `hf_official.py fetch` 先驗證再換快取，缺了就用最後一個還有它的 commit；CLI 仍用最新版。長期要不要改成新結構，留待之後決定。
- **官方腳本放快取、不跑 `skills update`**：上游要求 `hyperframes skills update faceless-explainer`；實測它會寫進三個 Agent 共用的 skills 主版本。`hf_official.py` 改用稀疏 clone 放在共用資料區，`init` 一律加 `HYPERFRAMES_SKIP_SKILLS=1`，並換掉 `init` 產生的專案說明（它叫 Agent 跑 `skills update`）。
- **旁白走共用 voice-reply**：上游預設直接呼叫 edge-tts、進階用本機 NVIDIA 跑 Breeze TTS 2（產生的聲音限非商用）；這裡一律走男聲／女聲路線，不收那三支 TTS 腳本。Windows＋NVIDIA 電腦想用 Breeze TTS 2 時，照 Item 50 安裝，寫法見 `references/narration.md`〈進階〉。
- **保留自主**：上游開工前一次問完再等確認；這裡沿用作者範本的「不妨礙製作就自行決定」，只有男女聲一定要問。
- **不寫死版本**：上游的字型腳本寫死源石黑體 release 與 `@fontsource` 版本，改寫成每次取最新。
- **AI 影片四條路**：上游用 ComfyUI（約 26 GB VRAM），參考 runner `h3_runner.py` 照收，ComfyUI 可以在本機或租來的雲端 GPU；統一記憶體 64GB 的 Apple Silicon Mac 裝好 [[53-Media-Asset-Kit-Skill-安裝]] 的 `h3local` 後用 `--runner h3local` 在本機拍（672×384、3 秒一段實測約 3 分鐘，先報預估時間、加 `--yes` 才拍）；另外有 `--runner minimax-cloud`（同 Item 53，沒有 `--yes` 只估價），也可走 [[50-Local-AI-Short-Film-Skill-安裝]] 的 Colab。都沒有時只給提示詞、用靜態圖代替，或不放影片。
- **合併兩邊的檢查**：上游的子句截圖審查與響度目標，加上原本的 `check_render.py` 量測（新增 `--loudness`）與不上傳的預覽。
- 共用 `video-tool-evaluation` 的 `route-code-animation` 描述補上旁白解說片，Items 26、27、29、30、50、51、53 的內嵌同步更新。
- 同日共用 `video-tool-evaluation` 新增 `asset-wikimedia-commons`（route 61 → 62）：Wikimedia 照片原本只能在 `TOOL_EVALUATION.md` 多寫一列、驗證腳本不檢查，現在是正式 route；解說片流程的工具評估表同步改寫。

### 作者電腦的測試結果

2026-10-23（0.4.1，Apple Silicon、8 GB）：

- **全新 Agent 驗收**：一個沒看過製作過程的 Agent 只拿 skill，從零做「為什麼天空是藍色的」51 秒、6 格（6 個 sub-agent 平行製作，合計約 139 萬 token）。成片 `check_render.py --loudness` PASS、−14.0 LUFS；draft 1 分 12 秒、high 1 分 20 秒。它回報的問題就是這一版修掉的。
- **單格預覽**：把夕陽格的太陽改回紙色、重現驗收時的錯誤，`preview_frames.py --frame` 在組裝前就看到黑色圓盤；跑完臨時資料夾自動刪除、專案素材無損。派工範本的 GSAP 與 CustomEase 兩行標籤（附 SRI）實際載入成功。
- **重播組裝**：用新的官方最後可用版 `207c8a4` 在驗收專案的副本上跑完字幕、組裝、套色、轉場（5/5 驗證）、照片放置：`lint` 0 錯誤、`caption_track_kind_missing` 消失；`check` 通過，`text_below_floor` 從 2 條降到 1 條（剩下的是手做的下標數字）。
- **`check_render.py`**：驗收成片原本的「畫面靜止」警告改列為「只有小元素在動」（相鄰幀差 108），0 警告；另外合成一段 3 秒真正靜止的片段，仍然報警告。
- **`ai_video.py`**：沒有首幀時 `prompt` 照寫、雲端估價 US$0.40，加 `--yes` 在花錢前擋下。`subset_fonts.py --check` 抓到加進去的「₂」。`find_images.py` 印出完整長檔名。`hf_official.py fetch`：預設自動改用最後可用版、`--ref` 短 hash 可以釘版本、指到已退役的版本會停下且不動快取。
- skill 驗證（`quick_validate`、`package_claude_skill.py validate`）與三 Agent 相容性稽核（findings=0）都通過。
- **尚未做**：修正後沒有再用全新 Agent 從頭做一支片（逐格派工很花 token，這次只重播組裝與單支腳本）；Windows 實機仍未測。

2026-10-23（0.4.0，Apple Silicon、8 GB）：

- **Windows 相容**：25 支腳本在不支援中文的終端機（`PYTHONIOENCODING=ascii`）都能啟動；改之前的 `hw_check.py` 在同樣條件下直接 `UnicodeEncodeError` 當掉。
- **`review_times.py`**：在 0.3.0 的月相範例專案算出 9 個子句的截圖時間，`--table` 逐句對照正確。
- **`h3_runner.py`**：沒有 ComfyUI 時 `--check` 正確回報連不上；`--dry-run` 不用伺服器就組出官方模板的 workflow（5 秒 → 124 格，快速模式 4 步）。
- skill 驗證（`quick_validate`、`package_claude_skill.py validate`）與三 Agent 相容性稽核（findings=0）都通過。
- **尚未做**：`h3_runner.py` 沒有在真的 ComfyUI＋NVIDIA 上生成過（作者電腦是 Mac）；Windows 實機仍未測。

2026-10-18（0.3.0，Apple Silicon、8 GB）：

- **A 模式範例**：3 格、17 秒的「為什麼月亮有圓缺」，男聲旁白，含一張 NASA 公有領域照片的證據卡。`hyperframes lint` 0 錯誤；`check` 通過，對比 23/23；draft 約 24 秒、high 約 26 秒；`check_render.py --loudness` PASS、0 警告，響度 −14.1 LUFS、true peak −1.2 dBFS；源石黑體瘦身 15.0 MB → 78 KB。
- 範例中抓到並修好的問題：全片第一句字幕沒有高亮、先組裝後建字幕會漏字幕軌、套色原檔過期、voice-reply 的 Edge 路線回 403、男聲落到 `say` 時變女聲、加增益會改變子句時間。
- AI 影片層：`ai_video.py prompt` 產出官方六段格式；雲端 runner 估價 5 秒 US$0.40，沒有金鑰、沒有送出、沒有扣款。`fix_voice.py` 的試聽與整句替換、`codex_images.py --dry-run`、`preview_frames.py` 都實跑過。
- **B 模式冒煙測試**：起始專案 lint 0 錯誤，`check_render.py` PASS、0 警告。
- **尚未做**：沒有用全新 Agent 從零跑一支 A 模式長片；沒有測平行派 sub-agent；Windows 與 Linux 尚未實測。

2026-10-09～10（0.2.0，Apple M2、8 GB）：沒裝 skill 的基準測試 27 分鐘做出 30 秒月相片；兩次由全新 Agent 照教師節範例做 193 秒 MV，第二次量測 0 錯誤 0 警告。過程中修掉的問題列在下一節與 skill 的 `references/pitfalls.md`。

## 踩坑修正

- **`hyperframes init`／`skills update` 會改到全域 skills**：所有 `npx hyperframes` 指令前都加 `HYPERFRAMES_SKIP_SKILLS=1`；B 模式複製起始專案，A 模式用 `hf_official.py new`。
- **`hyperframes snapshot` 會上傳畫面**：設了 `GEMINI_API_KEY` 時預設送去 Gemini 分析。一律用 `preview_frames.py` 或 `sheet.py`。
- **`tl.set(..., 0)` 不會生效**：B 模式第 0 格因此空白；A 模式官方字幕把第一句的高亮排在 0 秒，整句都沒亮。`voice_meta.py` 把第一個子句挪到 0.05 秒。
- **字幕要先建好再組裝**、**`theme.py` 之後要重跑轉場與媒體擺放**：順序寫在 skill 的 `references/explainer-workflow.md`。
- **voice-reply 的 Edge 路線回 403**：它自己環境裡的 edge-tts 太舊，整組落到 `say`；升級後恢復。`narrate_lines.py` 會記錄每句實際引擎，並讓男聲路線的 `say` 也用男聲。（當時紀錄；現行路由男聲不再退到 `say`，改用 Apple Chenghan，失敗就停止。）
- **Chrome 啟動逾時**：8 GB 的電腦同時跑兩個渲染會發生，一次只跑一個。
- **HyperFrames 不能只算一段**：B 模式試片用 `make_pilot.py`，算完刪掉暫存檔。
- **唱歌的聽寫錯字多、會整段漏掉**：B 模式固定再跑一次本機整首聽寫，時間表只取聽寫的時間，字一律用原稿。
- **轉場蓋住副歌開頭**：`check_render.py` 的「近乎空白」檢查會抓出來。
- **縮放原點只寫一端**：元素會偏移數百像素，起始專案的 `popIn` 示範兩端都寫。
- **平行製作的格看不到自己的畫面**（0.4.1 驗收）：兩個視覺錯誤到第一次 draft 才發現。現在每格做完先用 `preview_frames.py --frame` 看套色後的畫面。
- **用紙色填的亮物體會變黑**、**轉場的 0.5 秒內移動會出殘影**、**源石黑體沒有「₂」**：寫進 `references/explainer-lessons.md` 第 52–54 條，缺字用 `subset_fonts.py --check` 查。
- **照片來源字樣 14 px 在手機上讀不到**：`place_media.py` 預設改成圖說 32 px、來源 28 px，可以調。
- **官方工作流被上游退役**：舊版 `hf_official.py fetch` 會抓到沒有它的版本並蓋掉能用的快取，現在先驗證再換。

## 移除

把 `{{SYNC_ROOT}}/skills/code-animation-video` 移到垃圾桶即可。`video-tool-evaluation` 其他影片 skill 也在用，不要一起刪。官方腳本快取 `~/.local/share/agent-tools/hyperframes-official`、字型快取 `~/.local/share/agent-tools/fonts/genseki`、HyperFrames 的瀏覽器快取 `~/.cache/hyperframes` 都可以重新產生，不用時也可以移到垃圾桶。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`code-animation-video`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

````bash
set -e

# ---- video-tool-evaluation ----
mkdir -p "{{SYNC_ROOT}}/skills/video-tool-evaluation"
# video-tool-evaluation/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SKILL_MD_0E95F5A366'
---
name: video-tool-evaluation
description: "規劃影片工作流、選影片工具或 provider、寫 VideoSpec 或 storyboard 時使用。先驗證 TOOL_EVALUATION.md。"
metadata:
  version: "0.3.1"
  last-updated: "2026-12-13"
---

# Video Tool Evaluation

Use one shared, full-catalog decision record across every planning-capable video
skill. The purpose is to evaluate every available route, not to force every
tool into one video.

## Trigger Boundary

Run the full workflow when any of these is true:

- the user asks for a plan, storyboard, VideoSpec, tool comparison, provider
  choice, new video, full processing package, website-to-video conversion, or
  Remotion-to-HyperFrames translation;
- the workflow will make multiple tool/provider decisions;
- `video-creation-automation`, `video-processing-automation`,
  `video-spec-builder`, `hyperframes` (including its website workflow),
  `remotion-to-hyperframes`, or `code-animation-video` reaches its planning gate.

For an exact one-command operation such as “lint this HyperFrames project”,
“burn this SRT with FFmpeg”, or “render this approved composition”, do not
create a full row set solely for ceremony. Consume the existing approved
`TOOL_EVALUATION.md` when present. If the operation would select a provider,
change framing, upload data, incur cost, or expand scope, run the full
evaluation first.

## Output Contract

Create `TOOL_EVALUATION.md` in the same draft/project folder as the plan,
`video-spec.md`, `SCRIPT.md`, or composition. Read
[references/tool-catalog.md](references/tool-catalog.md) and include every
required route ID exactly once (optional rows at most once). Use
[references/example-processing-evaluation.md](references/example-processing-evaluation.md)
as a complete processing example, not as reusable project reasoning.

Use exactly these columns:

```markdown
| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
```

Allowed statuses:

- `selected`
- `fallback`
- `not-needed`
- `unavailable`
- `excluded`

`not-needed` is a valid result. It must explain why that route adds no value to
this project. Never leave a route pending, silently omit it, or treat
installation as authorization to use it.

Cell rules the validator enforces (`MIN_TEXT_CHARS`, `MIN_TOOL_CHARS`):

- `project_reason` and `boundary_and_fallback` each need **at least 12
  characters**; `tool_or_route` needs at least 2. Every Chinese character,
  letter, digit, punctuation mark and space counts as 1, so 「維持靜態字幕」 is 6
  and fails while 「片中沒有逐字動態字幕，維持靜態字幕」 passes. The floor exists
  because shorter cells were bare verdicts (「不需要」, "not needed", 「本機即可」)
  that name nothing about the project and cannot be audited later. Short
  Chinese sentences hit it most often: say what in this project makes the route
  unnecessary, and what would bring it back.
- A cell that is only a placeholder is rejected whatever its length: 「待補」,
  「待定」, 「稍後補」, 「不需要」, `TBD`, `TODO`, `N/A`, `pending`, "fill in later",
  "not needed", `…` or `---`, alone or repeated with punctuation and spaces.
  The same words inside a real sentence pass (「字幕稍後由聽寫產生，不需要這條路線」,
  「待補素材由使用者提供…」).
- A template slot left in place (`<為什麼這支片要用>`, `<the price the user agreed
  to>`) is rejected anywhere in a cell; HTML tags without a space pass.

A rejected cell is reported with its line, route ID, column and the reason, for
example `Line 74 caption-hyperframes-dynamic … boundary_and_fallback is too
short: at least 12 characters, found 6`.

Three catalog rows are optional (`OPTIONAL_ROUTE_IDS` in the validator):
`paid-seedance-kie`, `paid-magi2-kie` and `paid-google-flow`, marked 需付費、需帳號
or 需訂閱、需帳號. A missing row
counts as `excluded`, so evaluations written before they existed stay valid;
a present row is validated like any other. Write the ID exactly (lower case, no
backticks, five cells): a row that only looks like one of them is rejected, not
read as missing. `media-asset-kit`'s
`kie_video.py submit --yes` runs only when the project's evaluation has the
row written as `selected` (missing or `excluded` stops with exit 6 and prints
the row to add); `google-flow-video`'s `flow_stage.py gate` checks
`paid-google-flow` before the first Flow video that spends credits and lets
`selected` or `fallback` through. Write a
row as `selected` only after the user has the account (and key) and has agreed
to the quoted price or credits. The HyperFrames cloud and Pro
rows stay required and default to `excluded`.

## Workflow

1. Identify the calling video skill and project output folder.
2. Inspect existing assets, project rules, prior approved evaluation, and
   non-secret local availability.
3. Evaluate all route IDs in `references/tool-catalog.md`.
4. Record project-specific reasoning plus the real privacy, cost, credential,
   attribution, framing, timing, timestamp, quality, and fallback boundaries
   that apply.
5. Run:

   ```bash
   python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" \
     "<project-path>/TOOL_EVALUATION.md"
   ```

6. Fix every missing, duplicate, invalid, or placeholder row.
7. Carry only `selected` and `fallback` routes into the downstream plan. Keep
   all other rows in the evaluation as the audit trail.
8. If the chosen route changes during execution, update the row with the
   actual route and fallback reason before delivery.

## Planning Safety

Planning authorizes read-only checks such as `--version`, `--help`, filter
inventory, key-file existence/permission, and API health checks that do not
expose the key.

Planning does not authorize:

- installing software or downloading models;
- spending paid credits or starting a large paid batch;
- uploading private audio, video, images, text, or source code;
- downloading stock assets;
- rendering or publishing;
- automatic vertical reframing, 9:16 crop, or source-media crop.

Ask only when a selected route crosses a cost, privacy, licensing, download,
upload, or material output boundary not already approved by the user/project.

## Shared Preferences

- STT formal order: Groq `whisper-large-v3-turbo` → faster-whisper
  `large-v3-turbo` → MacWhisper. whisper.cpp is explicit quick preview only.
  SenseVoice is supplementary analysis, not the timed final transcript.
- TTS first resolves female or male. Video narration runs `voice-reply --use narration`;
  plain replies drop `--use narration`. Engine order for both: `knowledge/聲音生成路由.md`.
  Sensitive content uses only local Apple voices
  (`voice-reply --engine say --voice-gender female|male`).
- Pexels requires a usable local key, quota check, source/creator tracking, and
  an approved download route.
- Use FFmpeg Full when `subtitles`, `ass`, or `drawtext` is selected.
- Kokoro stays removed. Python `openai-whisper`, the OpenAI Whisper API, and
  direct HyperFrames TTS/STT are not default speech routes.
- Preserve source aspect ratio and framing unless the user explicitly requests
  a change.

## Integration Rules

- `video-creation-automation`: validate before the SCRIPT approval gate.
- `video-processing-automation`: validate before smart cut, cloud upload, or
  any other mutation.
- `video-spec-builder`: create/update the evaluation beside `video-spec.md` and
  validate both before handoff.
- `hyperframes`: validate before composition HTML is written, unless this is a
  small direct edit using an already approved evaluation.
- `hyperframes` website workflow (`hyperframes/references/website/`, formerly
  `website-to-hyperframes`): validate after strategy is locked and before the
  storyboard/script gate.
- `remotion-to-hyperframes`: validate during translation planning and before
  generating HTML.
- `code-animation-video`: validate in its step 0, before composition HTML is
  written; update the affected rows when a route changes during the
  autonomous run (for example an STT fallback or a declared silent cut).
- `hyperframes-cli` and the local media steps in `hyperframes/references/media-local.md`
  (formerly `hyperframes-media`): consume the approved evaluation for direct
  operations; invoke this skill if they must choose a route/provider.

## Agent Execution Notes

- Shared steps: all three Agents use this same catalog, statuses, output shape,
  safety boundary, validator, and downstream handoff.
- Codex adapter: use available terminal/browser/native media tools for
  read-only checks and shared scripts for validation.
- Claude adapter: use the same package through the shared skills entrypoint and
  the available terminal/native adapters.
- AntiGravity adapter: use the same package through the shared skills
  entrypoint and the available terminal/native adapters.
- Fallback: if an Agent lacks a native capability, record it as unavailable or
  use the approved shared CLI/API/browser route; do not delete the route.
- Verification: every adapter must produce a validator-passing
  `TOOL_EVALUATION.md` with the same required route IDs.

## Verification

- `python3 scripts/validate_tool_evaluation.py --self-test` passes.
- A complete realistic evaluation passes.
- Removing one required route makes validation fail.
- A cell under 12 characters fails with the minimum, the actual count, the
  column and the row; a placeholder-only cell fails; a sentence that merely
  contains 待補 or 稍後 passes.
- The calling video skill names this shared package rather than maintaining a
  private copy of the catalog.
- All three native skill entrypoints resolve to the same global package.
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SKILL_MD_0E95F5A366

# video-tool-evaluation/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/agents/openai.yaml" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "Video Tool Evaluation"
  short_description: "Evaluate every video tool before choosing a workflow"
  default_prompt: "Use $video-tool-evaluation to assess every available video tool before selecting a video workflow."
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_AGENTS_OPENAI_YAML_DEB9755D27

# video-tool-evaluation/references/example-processing-evaluation.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/example-processing-evaluation.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/example-processing-evaluation.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_EXAMPLE_PROCESSING_EVALUATION_MD_4DB522276E'
# Example: 16:9 Talking-Head Processing Evaluation

Scenario: an existing 16:9 talking-head recording needs silence cleanup,
Traditional Chinese subtitles, BGM ducking, a cover, metadata, and a final
upload package. The speaker's original human voice is retained.

The two `paid-*-kie` rows are optional (a missing row counts as `excluded`); they are
kept here to show how to write them.

Each `project_reason` and `boundary_and_fallback` cell below is a full clause:
the validator needs at least 12 characters in each (a Chinese character counts
as 1) and rejects a cell that is only a placeholder such as 「待補」 or `TBD`.
Supplied music, including a track the person downloaded from a free-licence
music library, is recorded in `asset-user-provided`.

| route_id | tool_or_route | status | project_reason | boundary_and_fallback |
|---|---|---|---|---|
| route-video-creation | Video Creation Automation | not-needed | A complete source recording already exists, so rebuilding the video from an idea would duplicate work. | Keep the existing-video route; switch only if the recording is rejected and a new composition is requested. |
| route-video-processing | Video Processing Automation | selected | The requested smart cut, captions, audio mix, cover, metadata, and package are this workflow's direct outputs. | Preserve the 16:9 source and pause at title or short-candidate choices that require user input. |
| planning-direct | Processing workflow plan | selected | The processing skill already covers the required edit, subtitle, audio, cover, and packaging decisions. | Record the plan here before any cut or upload; escalate only if the creative scope becomes a new video. |
| planning-video-spec-builder | Video Spec Builder | not-needed | No new shot design or animated storyboard is needed for a straightforward talking-head edit. | Invoke VideoSpec only if new scenes, complex motion, or shot-level redesign is added. |
| route-website-to-hyperframes | HyperFrames website workflow | not-needed | No website is a source of brand evidence, messaging, or captured media for this recording. | If a product site becomes a required visual source, capture it only after URL and reuse scope are approved. |
| route-remotion-to-hyperframes | Remotion to HyperFrames | not-needed | The project contains video footage rather than a Remotion source-code composition. | Use the migration skill only after explicit Remotion source translation is requested. |
| route-code-animation | code-animation-video autonomous code-driven animation | not-needed | This job edits a recorded talking-head clip; no scene has to be drawn as SVG, Canvas or HTML animation. | Re-evaluate only if the user asks for a new animated segment such as an animated intro or lyric sequence; otherwise keep editing the footage. |
| gen-local-ai-film | local-ai-short-film local generative film | not-needed | Every shot already exists as recorded footage, so no scene has to be generated by MiniMax H3. | Re-evaluate only if the user asks for new generated shots and `local_film_setup.py status` reports an installed runtime; otherwise keep editing the footage. |
| gen-colab-ai-film | local-ai-short-film on a rented Colab G4 | not-needed | Every shot already exists as recorded footage, so no generated shots and no Colab compute units are needed. | Re-evaluate only if new generated shots are requested; the user must first accept the H3 licence-region risk of Colab and approve the printed cost before any `--yes` run. |
| gen-minimax-h3-cloud | media-asset-kit MiniMax H3 cloud shots | not-needed | Every shot already exists as recorded footage, so no paid cloud generation is needed for this edit. | Re-evaluate only if new generated shots are requested; then show `minimax_h3.py estimate` to the user and wait for approval before any `--yes` run. |
| paid-seedance-kie | Seedance 2.5 on Kie.ai via kie_video.py | excluded | Every shot already exists as recorded footage, so no paid complex-action shot has to be generated. | Needs a Kie.ai account, credits and a key; re-evaluate only if a generated action shot is requested, then show `kie_video.py estimate` and wait for a yes before `submit --yes`. |
| paid-magi2-kie | MAGI-2 on Kie.ai | excluded | No generated shot is needed, and this route has no adapter or confirmed price yet. | Mark `unavailable` if a cloud fallback is ever needed and re-check Kie.ai's official MAGI-2 docs and pricing first. |
| asset-user-provided | Existing recording and brand assets | selected | The source video, approved logo, vocabulary, and BGM are the authoritative production inputs. | Keep originals unchanged, work from local copies, and verify every referenced path before packaging. |
| asset-image-generator | Shared Image Generator | fallback | A generated cover background may help only if no suitable source frame can support the chosen title. | Do not generate before cover direction is approved; use the active Agent adapter and disclose limitations. |
| asset-pexels | Pexels photo and video search | not-needed | The talking-head package does not require B-roll, and stock media would add attribution and editorial review. | If B-roll is later requested, check key and quota, present a manifest, and download only selected originals. |
| asset-wikimedia-commons | Wikimedia Commons licensed photos via find_images.py | not-needed | Every visual comes from the source recording, and no fact or object in the talk needs a documentary photo. | If a real-world photo is later needed, run `find_images.py search`, download only the chosen file with `get`, show its CREDITS.md author, licence, and source on screen, and keep edited CC BY-SA images under CC BY-SA. |
| asset-website-capture | Browser website capture | not-needed | No web UI, product page, or live brand surface needs to appear in the final edit. | Capture only a user-approved URL and record whether screenshots may be redistributed. |
| asset-background-removal | HyperFrames u2net remove-background | not-needed | The speaker remains in the original scene, with no transparent overlay or text-behind-subject treatment. | If separation is added, distinguish subject cutout from hole-cut plate and do not claim true inpainting. |
| asset-sfx-cc0 | media-asset-kit CC0 sound-effect library | not-needed | The talking-head edit keeps its recorded room sound and adds only the approved BGM, so no extra effects are planned. | If a transition or cover reveal needs a sound, search `media_kit.py sfx` and record the Freesound id from `manifest.json`. |
| title-hyperframes-css | HyperFrames live titles | not-needed | The deliverable is a conventional processed video package rather than an HTML motion composition. | Use live titles only if the user adds an animated composition section and approves HyperFrames. |
| title-imagemagick | ImageMagick title card | fallback | A deterministic local title card can replace generated cover text or supply a simple intro if requested. | Verify Chinese font rendering and dimensions; otherwise use a clean cover background plus approved design tool. |
| voice-human | Original speaker recording | selected | Retaining the real speaker preserves identity, emotion, and natural timing without synthesis. | Do not replace or clone the voice; use cleaned original audio and measure the final mix. |
| voice-female-route | Female TTS route | not-needed | The project keeps the recorded speaker and has no missing female narration. | If female narration is added, confirm the choice and run `voice-reply --use narration --voice-gender female` (order in `knowledge/聲音生成路由.md`). |
| voice-male-route | Male TTS route | not-needed | The project keeps the recorded speaker and has no missing male narration. | If male narration is added, run `voice-reply --use narration --voice-gender male`; the male route ends at Apple neural Chenghan and stops instead of `say`. |
| voice-offline | Local private TTS route | not-needed | No synthetic reading is needed, so private text does not need local speech generation. | If confidential pickup lines are requested, use `voice-reply --engine say` with the narrator's `--voice-gender` (`female` or `male`; the on-device neural voice of that gender) and do not upload the text. |
| voice-ming | Ming 3.0 TTS | unavailable | No synthetic narration is needed, and this machine leaves Ming off in `engines.json`. | Only where `engines.json` switches it on with a runner that stays on that machine and consented reference voices. |
| voice-breeze-blue | Breeze Blue public voice | not-needed | The recorded speaker stays, so no Breeze Blue narration is generated. | Breeze uploads text and uses hand-claimed credits; use only after narration is approved, and stop for the user on same-gender voice clashes. |
| voice-elevenlabs-anna | ElevenLabs Anna Su | not-needed | No female synthetic narration is required for this human-voice edit. | Male narration only after a male voice is picked by listening; confirm credits before any later large batch. |
| voice-edge-hsiaochen | Edge-TTS HsiaoChen | not-needed | No female synthetic fallback is required while the original speaker audio is usable. | Edge uploads text; use only after a female TTS need is approved and the earlier narration engines are unavailable. |
| voice-edge-yunjhe | Edge-TTS YunJhe | not-needed | No male synthetic narration is required while the original speaker audio is retained. | Edge uploads text; use only after male TTS is requested, then Apple neural Chenghan; the male route stops with an error instead of falling back to say. |
| voice-macos-say | macOS say | not-needed | The current edit needs no synthetic pickup lines or privacy-only narration. | Keep it as the local last resort: neural Shufen or Chenghan first, and `say` Meijia only to end the female route; the male route never ends in `say`. |
| voice-voxcpm2 | VoxCPM2 voice cloning | excluded | The user did not request authorized cloning or voice design, and the human source audio is sufficient. | Do not load a cloning profile without explicit scope, consent, and authorized reference audio. |
| voice-breezyvoice | BreezyVoice through voice-reply | excluded | The speaker's own recorded voice is the narration and no character dialogue is generated. | Only where `engines.json` switches it on, with a consented reference voice; never substitute it for the speaker's real voice. |
| stt-groq | Groq whisper-large-v3-turbo | selected | It is the approved first formal STT route and provides strong multilingual transcription with timestamps. | Upload only under the standing project approval; fall back immediately on key, quota, network, model, or upload failure. |
| stt-faster-whisper | faster-whisper large-v3-turbo | fallback | It provides the required local formal transcript when Groq cannot be used. | Confirm the local model footprint before first download and report the fallback reason and elapsed time. |
| stt-whisper-cpp | whisper.cpp preview | not-needed | This job requires a final-quality transcript rather than an explicitly requested rapid preview. | Use only if the user asks for quick preview; never let it replace the formal local fallback silently. |
| stt-macwhisper | MacWhisper | fallback | It remains the final Whisper comparison route if Groq and faster-whisper cannot deliver usable timestamps. | Verify installed CLI entitlement and validate SRT timecodes before accepting its output. |
| stt-sensevoice | SenseVoice supplementary analysis | not-needed | The clear Mandarin talking-head audio needs timed captions, not emotion or sound-event tagging. | Use only as a Chinese or Cantonese cross-check; do not present its untimed text as final SRT. |
| edit-auto-editor | Auto-Editor smart cut | selected | Removing long pauses will tighten the talking-head pacing before transcript timestamps are generated. | Normalize VFR to CFR and verify stream order first; compare duration and inspect cuts for clipped words. |
| edit-ffmpeg-clip | FFmpeg deterministic trims | fallback | Manual trims can repair isolated cut errors or produce an approved highlight without another smart-cut pass. | Preserve source aspect ratio, map video and audio explicitly, and verify boundary frames. |
| compose-hyperframes | HyperFrames composition | not-needed | The requested package does not need new animated scenes or a seekable HTML composition. | Select it only if the scope adds motion graphics or redesigned scenes that cannot be simple overlays. |
| compose-playwright-ffmpeg | Browser capture and FFmpeg | not-needed | No browser-rendered fallback composition is needed for this conventional edit. | Use only if an approved HTML renderer is required and HyperFrames cannot meet the project constraint. |
| translate-remotion | Remotion translation | not-needed | There is no React or Remotion source code in the project. | If source code appears, lint it first and document unsupported patterns before translation. |
| motion-gsap | GSAP motion | not-needed | No new timeline-based motion graphics are required for the approved talking-head package. | If motion graphics are added, use deterministic seekable timelines and validate every scene. |
| motion-animejs | Anime.js motion | not-needed | The project has no animation requirement that benefits from Anime.js over the normal processing path. | Select only with an approved composition and a documented adapter reason. |
| motion-waapi-css | WAAPI or CSS motion | not-needed | A conventional cut and subtitle burn does not require lightweight browser animation. | Use only for an approved HTML overlay or composition with deterministic timing. |
| motion-lottie | Lottie assets | not-needed | No existing After Effects or dotLottie asset is part of the supplied materials. | Add only after licensing, local asset availability, looping, and render behavior are verified. |
| motion-three-webgl | Three.js or WebGL | not-needed | The talking-head edit has no 3D model, product rotation, or shader scene requirement. | Select only after a 3D asset and GPU-supported composition are explicitly approved. |
| motion-typegpu-webgpu | TypeGPU or WebGPU | not-needed | The requested output does not need an experimental GPU-rendered visual effect. | Require runtime support and a deterministic fallback before using WebGPU in a deliverable. |
| motion-audio-reactive | Audio-reactive animation | not-needed | BGM should support speech quietly rather than drive visible rhythmic animation. | If selected later, derive deterministic analysis data and keep captions legible during peaks. |
| grade-hyperframes-media-treatment | HyperFrames media-treatment and grade-compare | not-needed | The footage is graded in the processing route's FFmpeg pass and no HyperFrames composition holds it, so a `data-color-grading` treatment would add nothing. | If a HyperFrames composition is added, grade its footage with `media-treatment` locally, never a CSS filter. |
| previs-blender | Blender 3D previs | not-needed | The source is a single fixed talking-head camera, so there is no layout or camera move to rehearse. | Re-evaluate if new 3D scenes or complex generated camera moves are added. |
| audio-ffmpeg | FFmpeg Full audio processing | selected | The final package needs stream mapping, BGM fades, measured levels, and a verified audio stream. | Use FFmpeg Full, state the measurement basis, and remux instead of rerendering when only audio changes. |
| audio-mix-audio | mix_audio.py BGM ducking | selected | The requested background music must lower under speech without changing the approved 16:9 framing. | Record duck timing and target dB, then measure source, music bed, and final mix. |
| audio-song-generation | Suno, or media-asset-kit song-vocals (YuE2 / ACE-Step 1.5 XL) | not-needed | The video uses an approved instrumental BGM file and nobody sings on it. | If a sung track is requested later, ask about Suno first, then whether the use is commercial, before choosing YuE2 or ACE-Step. |
| audio-sfx-synth | code-animation-video sfx_synth.py (sfx_engine) | not-needed | The edit keeps the approved BGM and adds no designed sound effects. | If cuts, pop-ins or stickers later need effects, build a cue sheet from the cut list and render it offline. |
| audio-score-generation | media-asset-kit MiniMax Music 3 score, synth_score.py fallback | not-needed | The user already supplied an approved instrumental BGM file. | If no licensed music is available later, follow the music-options list before generating a bed. |
| audio-hyperframes-measure | HyperFrames audio, normalize-audio and beats | not-needed | Loudness and ducking are measured on the FFmpeg mix with `mix_audio.py` and ffmpeg loudnorm; there is no HyperFrames timeline to write volumes into. | Use `audio --json` with the default local quality if a HyperFrames composition is added; `--quality best` uploads to HeyGen and needs approval. |
| audio-stem-separation | media-asset-kit BS-RoFormer stems | not-needed | The approved BGM is an instrumental file and the speech track is clean, so nothing has to be separated. | If the only available music contains vocals, split it with `media_kit.py stems` and check the instrumental for artefacts before mixing. |
| caption-srt | Validated Traditional Chinese SRT | selected | A separate, editable timed subtitle file is required for accessibility and platform upload. | Generate after the final cut, apply vocabulary without changing timecodes, and run SRT validation. |
| caption-libass-drawtext | FFmpeg Full subtitles and drawtext | selected | The user wants a readable burned-caption master in addition to the separate SRT. | Confirm FFmpeg Full filters and font rendering; preserve a clean master without burned captions. |
| caption-opencv-pillow | OpenCV and Pillow subtitle fallback | fallback | It provides a cross-platform burner only if the required FFmpeg Full filters are unavailable. | Expect slower processing and verify Chinese fonts, sync, frame rate, audio remux, and output quality. |
| caption-hyperframes-dynamic | HyperFrames animated captions | not-needed | Static burned subtitles meet the brief; word-level animated captions would change the visual style. | Use only with a separately approved HyperFrames composition and verified word timestamps. |
| verify-hyperframes | HyperFrames quality checks | not-needed | No HyperFrames composition is selected for this conventional edit. | If scope changes, require `lint`, `check --json` (layout, motion, contrast, craft), `snapshot --review` without `--describe`, and playback review. |
| verify-ffprobe | ffprobe final media verification | selected | Resolution, aspect ratio, duration, codec, frame rate, and both streams must be confirmed before delivery. | Fail delivery if video or audio is missing, framing changed, or duration differs unexpectedly. |
| verify-remotion-ssim | Remotion SSIM comparison | not-needed | No Remotion baseline or HyperFrames translation exists to compare. | If migration is added, align pixel format and color space before measuring the correct tier threshold. |
| handoff-video-processing | Titles, cover, metadata, highlights, and package | selected | The final request explicitly includes a publish-ready folder beyond the edited video itself. | Pause for title and optional highlight selection, then package only approved artifacts and notes. |
| render-hyperframes-cloud | HyperFrames cloud, Lambda and Cloud Run rendering | excluded | Nothing is rendered by HyperFrames in this edit, and cloud rendering would upload the project and use an account or billing the user has not approved. | Local `render` is the route if a composition is added; cloud only after explicit approval of upload and cost. |
| share-hyperframes-review | HyperFrames share and publish | excluded | Delivery is the local package; a share link would upload the edit to HeyGen and publish it beyond the user. | Hand over local files; any share needs the user's go-ahead and audience choice. |
| paid-hyperframes-auto | HyperFrames auto (HeyGen talking-head effects) | excluded | The edit's captions come from the local transcript, and auto would send the recording's audio to HeyGen and bill an account the user has not approved. | Keep the local caption route; auto only after explicit approval of the upload and cost. |
| account-hyperframes-media-use | Upstream HyperFrames media-use (HeyGen) | excluded | The not-installed media-use skill needs a HeyGen sign-in, credits and uploads, and the local voice, STT, cutout and SFX routes already cover this edit. | Keep the local routes; installing or using media-use is a separate maintainer and user decision. |
| account-hyperframes-figma | Upstream HyperFrames figma | excluded | No Figma file is a source for this recording edit, and the not-installed skill would need a FIGMA_TOKEN. | Ask for exported frames if a design file becomes a source. |
| overlap-hyperframes-slideshow | Upstream HyperFrames slideshow | excluded | The deliverable is a video package, not a presentation deck, and HTML decks belong to soil-html-deck. | Route any deck request to soil-html-deck. |
| paid-hyperframes-reverse-any-video | Upstream HyperFrames reverse-any-video | excluded | Nothing is being rebuilt from another video; the not-installed skill needs a paid Pro plan and defaults to cloud rendering. | Keep editing the source footage; frame comparison of a port uses translate-remotion and verify-remotion-ssim. |
| paid-hyperframes-style-sampling | Upstream HyperFrames style-sampling | excluded | No Pro style template is needed for a talking-head edit, and the not-installed skill needs a paid Pro plan. | Plan any borrowed look locally with hyperframes `references/look.md`. |
| exclude-kokoro | Kokoro exclusion | excluded | Kokoro was removed from the approved TTS stack and must not reappear through an old example. | Use the gender-gated shared voice route if synthesis is later requested. |
| exclude-openai-whisper | openai-whisper and OpenAI API exclusion | excluded | These routes duplicate the approved Groq and faster-whisper stack without a project benefit. | Use them only for an explicit, separately approved comparison and record the resulting cost or model download. |
| exclude-hyperframes-built-in-speech | HyperFrames built-in speech exclusion | excluded | Direct built-in TTS and raw-audio STT would bypass the shared gender and Groq-first routing rules. | HyperFrames may normalize an approved transcript, but provider selection stays in the shared speech routes. |
| exclude-vertical-short | Automatic 9:16 crop exclusion | excluded | The user requires the original 16:9 composition and did not request reframing or a vertical variant. | Preserve source dimensions and framing; make any later format change an explicit, previewed decision. |
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_EXAMPLE_PROCESSING_EVALUATION_MD_4DB522276E

# video-tool-evaluation/references/tool-catalog.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/references/tool-catalog.md" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_TOOL_CATALOG_MD_6592FBEAB8'
# Shared Video Tool Catalog

Every planning-capable video workflow must assess every route below, except the
rows under "Optional paid routes", which may be left out. Selection
is not required; explicit, project-specific `not-needed`, `unavailable`, and
`excluded` decisions are valid.

## Required Route IDs

### Workflow routing

| route_id | Tool or decision to assess |
|---|---|
| `route-video-creation` | Use `video-creation-automation` when no source video exists and the work starts from an idea, script, or assets; also when the user's own recorded talk, interview or story should become a styled vertical short (live-action Type 04) or a styled landscape talk video (live-action Type 05). |
| `route-video-processing` | Use `video-processing-automation` when raw or finished video already exists and needs editing, captions, packaging, or enhancement; a live-action Type 04 or Type 05 only borrows its cut and transcription scripts and marks this row not-needed. |
| `planning-direct` | Use the calling skill's direct interview/plan when its existing gate is sufficient. |
| `planning-video-spec-builder` | Use `video-spec-builder` when shot-level requirements, capabilities, or storyboard decisions need deeper clarification. |
| `route-website-to-hyperframes` | Use the `hyperframes` skill's website workflow (`references/website/workflow.md`; formerly the `website-to-hyperframes` skill) when a live website is the source of brand/product evidence and capture assets; capture keeps `--skip-vision` unless uploading the captured images is approved. |
| `route-remotion-to-hyperframes` | Use `remotion-to-hyperframes` only for an explicit source-code migration from Remotion. |
| `route-code-animation` | Use `code-animation-video` when the video itself is a code-driven SVG/Canvas/HTML animation the agent should finish autonomously: a narrated explainer (clause-cued frames, three-color theme, optional licensed-photo and AI-clip layers) or a lyric MV, teaching or greeting animation (measured audio first, verbatim lyrics or specified text, a pilot render before the full render); both end in measured spot-checks and an honest delivery report. |
| `gen-local-ai-film` | Use `local-ai-short-film` for a generative 16:9 AI short drama (character sheets, scene masters and first frames drawn through `codex_frames.py`, each tried with the Codex CLI's built-in image_gen, then AntiGravity's Gemini, then local Qwen, with upstream's Qwen stages filling anything still missing; on an Apple Silicon Mac with 64 GB of unified memory the whole film, or a rap battle, is made locally with `media-asset-kit` `film_mac.py run`, which runs upstream's `make_film.py` / `make_battle.py` unchanged and only swaps the NVIDIA-only tools for this Mac's (upstream's `h3_shot.py` on a GGUF ComfyUI, DMAD 4 steps by default; Breeze TTS 2 reference voices; Music 3; faster-whisper on the CPU), stopping at each of upstream's human gates (film: first-frame sheet, reference voices, H3 frame check, finished film) after that gate's self-checks; single upstream tools go through `film_mac.py tool`, the white-model dance reference, character swap and small-face refine through `h3_upstream.py`, line fixes through `vc_swap_mac.py`, and `h3_local.py` only for quick prompt tests; the 1080p upscale runs through `media_kit.py upscale` (Apple's built-in scaler for near and medium shots, FlashVSR+ 2x for wide shots and dance) instead of RTX VSR; upstream dialogue defaults: a Breeze TTS 2 or rights-cleared reference voice, MiniMax H3 speaking the lines from it, misread lines on Ming-3.0-TTS then BreezyVoice; MiniMax H3 video, Music 3 score; the upload pack follows upstream's upload-pack sub-skill and its `check_pack.py`, not `handoff-video-processing`, while post-production the template cannot do (still-image push-ins, dissolves, title cards, room tone) goes to `route-video-processing`; record the dialogue route and engines in this row's reason) only when `local_film_setup.py status` reports an installed runtime on a qualifying Windows + NVIDIA machine, or on an Apple Silicon Mac with 64 GB of unified memory where `film_mac.py check` lists no missing component for the stages to run; assess its non-commercial components, the H3 licence region exclusions, and the required AI-generated disclosure. |
| `gen-colab-ai-film` | Use `local-ai-short-film` in Colab mode (`local_film_setup.py colab`) to run the same 16:9 AI short-drama workflow on a rented Google Colab G4 GPU when no qualifying local GPU exists: H3 shots only (`start --h3-only` then `batch`), the whole film in the cloud (`start`, `smoke`, then `film` one upstream gate segment per call), or local + Colab together (`hybrid`); on a 64 GB Apple Silicon Mac only when many shots must be finished fast, otherwise that Mac uses `gen-local-ai-film` through `film_mac.py`; character sheets, scene masters and first frames are drawn from the local machine with the Codex CLI first and Gemini second (`codex_frames.py`), and upstream's Qwen in the cloud only fills what both could not make; assess the user's Google AI plan or Colab compute units and the cost printed before each `--yes`, the recorded user acceptance that Colab G4 machines run in the US/EU (MiniMax H3 licence-excluded regions), that the film folder must live inside the upstream copy with deliverables copied back to the project, the non-commercial components, and the required AI-generated disclosure. |
| `gen-minimax-h3-cloud` | Use `media-asset-kit` `minimax_h3.py` to generate 4-15 s MiniMax H3 shots in the cloud (text, first frame, first+last frame, or reference images/video/audio) when no qualifying local GPU exists or only a few generated shots are needed; on an Apple Silicon Mac with 64 GB of unified memory where `media_kit.py status` shows `h3local` installed, the same row also covers local, offline first-frame H3 clips through `media-asset-kit` `h3_local.py` (DMAD 4 steps by default, 4-12 s per clip; `code-animation-video` calls it with `ai_video.py run --runner h3local`; measured on an M5 Pro 64 GB: 672x384 about 4 min per 3 s clip, 1344x768 about 3.5x; record "local h3local" in the reason; a whole AI short drama or rap battle on that Mac is `gen-local-ai-film` through `film_mac.py`, not this row); assess the per-second price shown by its estimate (cloud) or the time estimate (local) and get explicit user approval before `--yes`, the upload of prompt and inputs (cloud only), the first-frame versus reference-audio exclusivity, the H3 licence region exclusions, and the required AI-generated disclosure. |

### Assets and titles

| route_id | Tool or decision to assess |
|---|---|
| `asset-user-provided` | Existing photos, video, audio, screenshots, documents, logo, brand assets, fonts, music, and reference links. Music the person picks and downloads from a free-licence music library (免費音樂庫／免版稅配樂, for example YouTube Audio Library, Pixabay Music or Uppbeat) is recorded here: note the track's source page, its licence and any credit line it requires. The catalog has no route in which the agent searches or downloads library music. |
| `asset-image-generator` | Current Agent native image generation through the shared `image-generator` route; an agent without a native image tool (for example Claude) uses the Codex and Gemini CLI route (`image-generator/scripts/codex_image.py`: Codex's built-in image_gen first, AntiGravity's built-in Gemini image model second, on the user's own plans, no API key, prompt and references uploaded to OpenAI or Google), with local Qwen last; moving to the next engine always waits for the user's say. On an Apple Silicon Mac, `media-asset-kit` also runs edits of an existing image locally and offline (`qwenedit`, `media_kit.py edit`, about 11 min per 1024x1024 at the default 20 steps) and new images from text (`qwenimage`, `media_kit.py image`, Qwen-Image 2.1, non-commercial only, about 2.5 min per 1024x1024); assess whether the images may be uploaded, commercial use, and the time budget. |
| `asset-pexels` | Pexels photo/video search, live key/quota health, manifest review, source page, creator attribution, and unchanged framing. |
| `asset-wikimedia-commons` | Wikimedia Commons freely licensed photos (including NASA and other public-domain images) through `code-animation-video` `find_images.py`: keep only public domain, CC0, CC BY, or CC BY-SA (NC, ND, and fair-use files are dropped); `search` is a read-only query and `get` downloads only the chosen file; author, licence, and source URL go into `assets/images/web/CREDITS.md` and on screen beside the image; a cropped or recoloured CC BY-SA image is still CC BY-SA; check people, other brands' logos, and watermarks before use. |
| `asset-website-capture` | Website screenshot/DOM/style capture through the website workflow or approved browser route. |
| `asset-background-removal` | HyperFrames `remove-background`/u2net for transparent subject layers; distinguish cutout, hole-cut plate, and true inpainting. |
| `asset-sfx-cc0` | `media-asset-kit` CC0 sound-effect library (`media_kit.py sfx`): real Freesound recordings for footsteps, doors, paper, crowds and ambience; assess fit, CC0 provenance in `manifest.json`, and stray foreign speech in ambience beds. |
| `title-hyperframes-css` | HyperFrames/CSS live title and text treatment. |
| `title-imagemagick` | ImageMagick deterministic PNG title cards through `make_title_card.py`. |

### Voice and TTS

| route_id | Tool or decision to assess |
|---|---|
| `voice-human` | Existing or newly recorded human narration. |
| `voice-female-route` | Female narration route (`voice-reply --use narration --voice-gender female`; engine order in `knowledge/聲音生成路由.md`). |
| `voice-male-route` | Male narration route (`voice-reply --use narration --voice-gender male`; engine order in `knowledge/聲音生成路由.md`; it stops instead of ending in `say`). |
| `voice-offline` | Sensitive/private narration forced to local Apple voices (`voice-reply --engine say` with the narrator's `--voice-gender`, `female` or `male`). |
| `voice-ming` | Ming 3.0 TTS, the first narration and clone engine through `voice-reply`, only where `engines.json` switches it on with a runner command and consented reference voices (off on the 8 GB MacBook Air); assess the GPU host, whether the runner stays on this machine (a Colab runner uploads the text), and a listening check. |
| `voice-breeze-blue` | Breeze Blue public voice (female 海島晨語, male 海島長街) in the narration route through `voice-reply --use narration`; assess key, hand-claimed daily credits, cloud text upload, and same-gender voice clashes in multi-character work. |
| `voice-elevenlabs-anna` | ElevenLabs in the narration route (the id keeps its old name so existing evaluations stay valid): `voice-reply` stops with exit 3 and the user picks the website (library voice), the API Default voice or skip; assess plan, quota/credits, cloud text upload, and batch size. |
| `voice-edge-hsiaochen` | Edge-TTS `zh-TW-HsiaoChenNeural`, female reply default and narration fallback. |
| `voice-edge-yunjhe` | Edge-TTS `zh-TW-YunJheNeural`, male reply default and narration fallback. |
| `voice-macos-say` | Local Apple voices (neural Shufen/Chenghan, then `say` Meijia for female) as the last fallback and for private content. |
| `voice-voxcpm2` | Authorized cloned voice via `voice-reply --breeze-profile` (clone order in `knowledge/聲音生成路由.md`; local VoxCPM2 is its last engine); Fish Audio / ElevenLabs clones only when named; confidential text adds `--engine say`, which skips the Breeze Blue cloud clone; direct VoxCPM2 use only for creating or recording a profile, or designing a `local-ai-short-film` character reference voice. Explicit request and consent only. |
| `voice-breezyvoice` | BreezyVoice zero-shot Taiwanese-Mandarin line reading (`media-asset-kit` `media_kit.py tts`): the second narration and clone engine through `voice-reply`, only where `engines.json` switches it on (off on the 8 GB MacBook Air), and the `local-ai-short-film` upstream fallback for a line H3 keeps misreading when Ming is unavailable or still misreads it. Needs a consented reference voice and its verbatim transcript; the user's own voice only through the clone route (`voice-reply --breeze-profile`) or as a consented character reference in that upstream fallback; assess GPU/CPU speed and listen to several seeds. |

### Speech-to-text

| route_id | Tool or decision to assess |
|---|---|
| `stt-groq` | Formal STT first choice: Groq `whisper-large-v3-turbo`; assess upload permission, key, quota, network, and timestamps. |
| `stt-faster-whisper` | Formal local fallback: faster-whisper `large-v3-turbo`; assess local model size, speed, and compute. |
| `stt-whisper-cpp` | Explicit quick preview only; assess the local model and preview-quality tradeoff. |
| `stt-macwhisper` | Final Whisper option or GUI/manual comparison; validate CLI entitlement and timestamp output. |
| `stt-sensevoice` | Supplementary Chinese/Cantonese, emotion, and sound-event analysis only; not the timed final transcript. |

### Editing, composition, and motion

| route_id | Tool or decision to assess |
|---|---|
| `edit-auto-editor` | Auto-Editor through `smart_cut.py` for silence/pace cleanup; assess VFR/CFR and stream-order risk. |
| `edit-ffmpeg-clip` | FFmpeg/`clip_cut.py` for deterministic trims, splices, remuxing, or highlight extraction. |
| `compose-hyperframes` | Preferred seekable HTML composition and render route. |
| `compose-playwright-ffmpeg` | 瀏覽器擷取＋FFmpeg 的備援路線，用在 HyperFrames 不是選定 renderer 時。共用腳本 `video-creation-automation/scripts/record_html.py`，以 `python-tools-python` 執行：假時鐘逐格推進＋動畫對時＋截圖，ffmpeg 編成固定幀率的 H.264／`yuv420p`，可重現（用法見 `video-creation-automation` `references/gotchas.md`〈Playwright 擷取〉）；缺無頭 Chromium 時只提示安裝指令，不自動下載。評估 `<video>` 或不靠計時器驅動的畫面能否跟上假時鐘、WebGL 重的頁面的錄製時間，以及 HyperFrames 能否直接 seek 同一頁。 |
| `translate-remotion` | Remotion source lint, mechanical translation, escape hatch, and gap documentation. |
| `motion-gsap` | GSAP timeline animation and HyperFrames synchronization. |
| `motion-animejs` | Anime.js adapter when its timeline/property model better fits the approved composition. |
| `motion-waapi-css` | Web Animations API or CSS keyframes for lightweight deterministic motion. |
| `motion-lottie` | Lottie/dotLottie when an existing animation asset or lightweight loop is appropriate. A file captured from a site or received from someone plays on the light lottie-web build, which runs no expressions (`hyperframes/references/lottie.md`). |
| `motion-three-webgl` | Three.js/WebGL for 3D models, product rotation, shaders, or GPU scenes. |
| `motion-typegpu-webgpu` | TypeGPU/WebGPU for an approved GPU-rendered effect with supported runtime. |
| `motion-audio-reactive` | Audio analysis mapped to deterministic visual properties when music/voice should drive motion. |
| `previs-blender` | Blender (installed by `media-asset-kit`) for 3D layout and camera previs or 3D scene assets; a previs render can become an H3 reference video; assess setup time against the shot's difficulty. |

### Audio and captions

| route_id | Tool or decision to assess |
|---|---|
| `audio-ffmpeg` | FFmpeg Full muxing, fades, normalization, ducking filters, stream mapping, and audio-only revision/remux. |
| `audio-mix-audio` | `video-processing-automation/scripts/mix_audio.py` for BGM ducking without reframing. |
| `audio-stem-separation` | `media-asset-kit` BS-RoFormer vocal/instrumental separation (`media_kit.py stems`) for karaoke beds, removing a song's vocals, or isolating speech from music; assess the unlabeled model licence for public commercial use and listen for separation artefacts. |
| `audio-song-generation` | A sung song with lyrics when the user has none: with a paid Suno plan (a free plan cannot download, so it counts as no Suno), Kie.ai's Suno API via `media-asset-kit/scripts/kie_suno.py` when `key-check` says `KEY_OK` (quote credits, `--yes` only after consent), otherwise the agent drives the Suno web Custom mode in the user's signed-in browser (no other Suno relay services); without Suno, `media-asset-kit` `references/song-vocals.md` routes non-commercial work to YuE2 (CC BY-NC 4.0) and commercial or unsure use to ACE-Step 1.5 XL (MIT), both via the `local-ai-short-film` upstream copy on an NVIDIA machine with the upstream runtime (Colab-only machines can run YuE2 only inside a `rap-battle` film folder); an Apple Silicon Mac with 32 GB or more unified memory runs both locally through `media_kit.py song --engine yue2|acestep` (YuE2 through the community MLX port mlx-Yue with upstream's v14 settings; `install yue2` and `install acestep` only list the about 10 GB and 30-38 GB downloads until `--yes`), and non-commercial work on a machine that cannot run YuE2 switches to ACE-Step with the reason recorded; assess the commercial-use answer, the model licence, the ACE-Step download size, and that a person listened before choosing. Pure instrumental scores are not this route; MiniMax Music 3 is used only for those, the upstream way (on an Apple Silicon Mac `media_kit.py score`: 3 takes, least vocal residue wins; anything published must be disclosed as AI-generated, and commercial work also credits "MiniMax-Music3"). `code-animation-video` tries Music 3 first for a video with no audio and falls back to its own `synth_score.py` only when Music 3 cannot run; mark this row not-needed then and name the score source in the reason. |
| `audio-sfx-synth` | `code-animation-video/scripts/sfx_synth.py` (generators in `sfx_engine/`, MIT): offline, seeded UI and motion sounds — `whoosh`, `pop`, `click`, `blip`, `chime`, `riser`, `impact`, a `pad` bed — one at a time or from a JSON cue sheet mastered to -14 LUFS; covers cuts, pop-ins, sliding bars and stickers that the CC0 recordings do not. Place cues from the cut list and caption beats; keep effects clear of clause starts (`sfx_timing.py` rules: about 0.3 s lead, about 6 dB quieter under speech). |
| `audio-score-generation` | An instrumental music bed when the user has none: `media-asset-kit` MiniMax Music 3 (`media_kit.py score`, Apple Silicon 32 GB+, local; three takes, keep the one with the least vocal residue) first, `code-animation-video/scripts/synth_score.py` chord bed as the licence-free fallback. This row only generates music; a ready-made track from a free-licence music library belongs in `asset-user-provided`. Follow the person's music-options list before choosing; anything paid or credit-based needs a confirmed price. When the bed must match a measured reference style, the style file's `synth_score.py` recipe (mood, BPM, ffmpeg EQ, optional `sfx_synth.py` shaker layer) matched tempo and brightness better in the 2026-12-06 tests than single Music 3 takes, which ignored the requested BPM and swung 16–22 dB in level. |
| `caption-srt` | Timed SRT derived from the actual narration or human recording, with vocabulary cleanup and validation. |
| `caption-libass-drawtext` | FFmpeg Full `subtitles`/`ass` and `drawtext` burn-in or text overlay. |
| `caption-opencv-pillow` | OpenCV/Pillow subtitle burner only when FFmpeg Full/libass is unavailable. |
| `caption-hyperframes-dynamic` | HyperFrames timed, word-highlighted, karaoke, or other animated captions. |

### Verification and packaging

| route_id | Tool or decision to assess |
|---|---|
| `verify-hyperframes` | HyperFrames `lint` while writing and `check --json` as the gate (lint, runtime, layout, motion, contrast and craft warnings such as `line_unread`, `dead_stretch`, `film_silent`, `blank_span`), `snapshot --review` sheets with `REVIEW.md`, `keyframes --json` for motion, first/last-frame and playback review; `validate`, `inspect` and `layout` are deprecated aliases of `check`. `snapshot` keeps frames local unless `--describe` is passed (older releases also uploaded whenever `GEMINI_API_KEY` was set), so never pass `--describe` for private or unpublished material without approval; `code-animation-video`'s `preview_frames.py` also drops the keys, or pull single frames from the render with `ffmpeg -ss <s> -i <mp4> -frames:v 1`. An output folder with no `descriptions.md` confirms nothing was sent. |
| `verify-ffprobe` | Final resolution, duration, aspect ratio, frame rate, codec, video stream, and audio stream verification. |
| `verify-remotion-ssim` | Remotion-to-HyperFrames pixel-format alignment, SSIM diff, tier threshold, and frame-strip diagnosis. |
| `handoff-video-processing` | Subtitle cleanup, titles, cover, metadata/SEO, highlight clips, and upload-package handoff. |

### HyperFrames CLI routes added upstream

| route_id | Tool or decision to assess |
|---|---|
| `grade-hyperframes-media-treatment` | HyperFrames `media-treatment` (`--analyze`, `--apply`, `--capabilities`) and `grade-compare` for grades, LUTs, grain, blur and vignettes on footage or images, stored as `data-color-grading` and adjustable in Studio; local and free (`hyperframes` `references/media-local.md`). Assess whether the footage needs correction at all and that no CSS or SVG filter stands in for it. |
| `audio-hyperframes-measure` | HyperFrames `audio --json` (onsets, hits, loudness, silence on a file or the rendered film), `normalize-audio` (LUFS matching written into `data-volume`) and `beats` (beat grid for music cuts); local with the default `--quality local`. `audio --quality best` uploads to HeyGen and may bill: `excluded` unless the person approves. Record the measured targets (true peak, LUFS) in this row's reason. |
| `render-hyperframes-cloud` | HyperFrames `cloud render` (HeyGen-hosted), `lambda render` (the person's AWS) and `cloudrun render` (the person's GCP). Each needs an account or billing and uploads the project. Default `excluded`; local `render` is the route. `selected` only after the person explicitly asks and approves the upload and cost, recorded in this row; sign-in, keys and one-time codes stay with the person. |
| `share-hyperframes-review` | HyperFrames `share` (review links) and the legacy `publish`: upload the project or render to HeyGen and need `auth login`; `--public` opens it to anyone with the link. Default `excluded`; delivery is the local Studio URL or the rendered file. Any share is an outside publication that needs the person's explicit go-ahead and audience choice. |
| `paid-hyperframes-auto` | HyperFrames `auto` (`read`, `parts`, `place`, `run`, …): turns a talking-head clip into a plan of on-screen effects written into `index.html`. `auto read` sends the clip's audio to HeyGen for a transcript when no transcript sits beside it, and `auto run` calls the HeyGen Auto service and the cut-outs on the person's plan, so it uploads and is billed. Default `excluded`; captions and emphasis come from the local routes (`stt-groq`/`stt-faster-whisper`, `caption-hyperframes-dynamic`, hand-placed effects). `selected` only after the person explicitly approves the upload and the cost, recorded in this row. |

### Upstream HyperFrames skills not installed (account, paid or overlapping)

| route_id | Tool or decision to assess |
|---|---|
| `account-hyperframes-media-use` | Upstream HyperFrames `media-use` skill (not installed): `media-use resolve`/`generate` for the HeyGen music catalog, asset search, generated images, HeyGen voices, avatar video, HeyGen transcription and video cutouts. Needs a HeyGen sign-in (`hyperframes auth login`), spends HyperFrames credits and uploads prompts and media. Default `excluded`, since the local routes cover the job (`voice-female-route`/`voice-male-route`, `stt-groq`/`stt-faster-whisper`, `asset-background-removal`, `asset-sfx-cc0`, `hyperframes` `references/media-local.md`); `selected` only after the person explicitly approves the account, the credit cost and the upload, recorded in this row. Installing the skill is a maintainer decision, never a `skills update`. |
| `account-hyperframes-figma` | Upstream HyperFrames `figma` skill (not installed): Figma assets, colour and type tokens, components and motion brought into HyperFrames through `hyperframes figma`. Needs a `FIGMA_TOKEN` (motion also needs a Figma connector) and reads the person's Figma files. Default `excluded`, or `unavailable` without a token; the local alternative is frames or tokens the person exports. |
| `overlap-hyperframes-slideshow` | Upstream HyperFrames `slideshow` skill and `hyperframes present` (not installed): live presentation decks with fragments, hotspots and presenter mode. Runs locally with no account, but overlaps `soil-html-deck`, which owns HTML decks in this setup. Default `excluded` for video work; a deck request goes to `soil-html-deck`. |
| `paid-hyperframes-reverse-any-video` | Upstream HyperFrames `reverse-any-video` skill (not installed): rebuilds an existing video as an editable project and compares it frame by frame. Needs a paid HyperFrames Pro plan, re-shoots people on screen with HeyGen and defaults to `cloud render`, which uploads the project. Default `excluded`; local frame comparison of a port stays with `translate-remotion` / `verify-remotion-ssim` (`npx hyperframes diff`). |
| `paid-hyperframes-style-sampling` | Upstream HyperFrames `style-sampling` skill (not installed): a new episode built from one of the HyperFrames Pro style templates (`templates pull`). Needs a paid HyperFrames Pro plan. Default `excluded`; a film in a borrowed style is planned locally with `hyperframes` `references/look.md`. |

### Optional paid routes（選填）

These rows may be left out: a missing row counts as `excluded`, so older
evaluations stay valid. When present they are validated like every other row,
and the ID must be written exactly (lower case, no backticks, five cells); a row
that only resembles one is rejected instead of being read as missing.
A paid command that uses one (`kie_video.py submit --yes`) runs only when the
row is present and written as `selected`; a missing or `excluded` row stops it
with exit 6. `google-flow-video` checks its row the same way with
`flow_stage.py gate` before the first video that spends Flow credits
(`selected` or `fallback` passes).

| route_id | Tool or decision to assess |
|---|---|
| `paid-seedance-kie` | 需付費、需帳號（Kie.ai）. Seedance 2.5 (`bytedance/seedance-2-5`) through `media-asset-kit/scripts/kie_video.py` for the complex-action shots local H3 renders badly (catching or throwing, prying, carrying while walking, fighting), as upstream's drama workflow allows after the user agrees: one take per shot, split into shorter shots (4 s or more) instead of resending, a dialogue shot needs the speaker's reference voice and the line is re-spoken (transcribe again), no locked last frame, one speaker per shot. Needs a Kie.ai account with credits and an API key in `{{CODEX_HOME}}/secrets/kie_api_key`; the first frame and reference voice are uploaded to Kie.ai. Optional row: left out it counts as `excluded`. To use it show `kie_video.py estimate` (seconds, credits, US$; check https://kie.ai/seedance-2-5 and https://kie.ai/pricing first), get a yes, then add this row as `selected` before `submit --yes` (missing, `excluded` or `fallback` stop with exit 6). `submit --dry-run` prints the requests with no key and no network. |
| `paid-magi2-kie` | 需付費、需帳號（Kie.ai）. MAGI-2 (1080p 25 fps only) as upstream's cloud fallback for shots H3 cannot fix: upstream measured weaker voice likeness and drifting faces while talking, clearer dance and fast chases, and poor two-person prop fights. No adapter: upstream ships no code, and on 2026-12-07 Kie.ai's MAGI-2 documentation pages returned 404 and kie.ai/pricing listed no price, so `kie_video.py submit --route magi2` stops. Optional row: left out it counts as `excluded`; record `unavailable` when it would help, and re-check the official docs and price before anyone writes an adapter. Output would need converting to 24 fps and a width that is a multiple of 16. |
| `paid-google-flow` | 需訂閱、需帳號（Google AI Pro 或 Ultra）. Google Flow (flow.google.com) driven by `google-flow-video` in a dedicated Chrome profile the user signs in to once (`flow_setup.py chrome`, fixed loopback port, the official chrome-devtools MCP with `--browserUrl`; `--autoConnect` to the everyday Chrome is only an option and macOS blocks it; Claude in Chrome is a last resort with the user's consent): character sheets, first and last frames and the cover as Flow images (Nano Banana Pro, 0 credits at the time of writing, count locked to x 1), then each shot as a Flow video (Omni 1.2 Flash Ingredients with `@character` + `@Voice` for on-screen speech and off-screen narration; Frames with start or start+end frames for composition and transitions, no voice possible there; Veo 3.1 Lite only for Frames), one shot at a time, 4 s and at most about 12 Chinese characters per line, assembled with ffmpeg by `assemble_flow.py` (16:9 or 9:16). Spends Flow credits per video and uploads prompts and reference images to Google; the user picks each character's voice by ear and approves the credits Flow shows before every video; reCAPTCHA or unusual-activity prompts stop the run for the user. Optional row: left out it counts as `excluded`; `flow_stage.py gate` needs it `selected` (or `fallback`). Not for local or Colab H3 films (`gen-local-ai-film`, `gen-colab-ai-film`). |

### Explicit exclusions and format boundary

| route_id | Tool or decision to assess |
|---|---|
| `exclude-kokoro` | Kokoro is removed and must not return as a TTS route. |
| `exclude-openai-whisper` | Python `openai-whisper` and the OpenAI Whisper API are not defaults because they duplicate the approved STT stack. |
| `exclude-hyperframes-built-in-speech` | Direct HyperFrames built-in TTS/STT commands are not the default speech routes; use the shared `voice-reply` and STT routes. |
| `exclude-vertical-short` | No automatic vertical-short mode, 9:16 crop, or reframing; only explicit user requests may change format/framing. |

## Required Decision Detail

For each applicable row, record:

- why the tool changes or does not change this project's result;
- installed/runtime/credential readiness without exposing secrets;
- free, paid, quota, model-download, or compute implications;
- local/cloud execution and privacy;
- source, creator, attribution, or license duties;
- framing, crop, resolution, timing, transcript, and timestamp effects;
- the exact fallback or handoff.

`project_reason` and `boundary_and_fallback` need at least 12 characters each
(`tool_or_route` at least 2), counting every Chinese character, letter,
punctuation mark and space as 1; a shorter cell cannot name what in this project
decides the row. The validator reports the minimum, the actual count, the column
and the row.

A cell that is only a placeholder does not pass: “not needed”, `TBD`, `TODO`,
`N/A`, `pending`, 「待補」, 「待定」, 「稍後補」, 「不需要」, `…`, alone or repeated
with punctuation and spaces, or an empty cell. Those words inside a real
sentence are fine (「字幕稍後由聽寫產生，不需要這條路線」). Template slots (`<`
followed by Chinese, or by a lower-case English word with a space inside, such
as `<the price the user agreed to>`) fail anywhere in a cell. HTML tags without
a space (`<b>`, `<br/>`, `<video>`) are fine.
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_REFERENCES_TOOL_CATALOG_MD_6592FBEAB8

# video-tool-evaluation/scripts/validate_tool_evaluation.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py")"
cat > "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" <<'AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E'
#!/usr/bin/env python3
"""Validate the shared full-catalog video tool evaluation."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


REQUIRED_ROUTE_IDS = (
    "route-video-creation",
    "route-video-processing",
    "planning-direct",
    "planning-video-spec-builder",
    "route-website-to-hyperframes",
    "route-remotion-to-hyperframes",
    "route-code-animation",
    "gen-local-ai-film",
    "gen-colab-ai-film",
    "gen-minimax-h3-cloud",
    "asset-user-provided",
    "asset-image-generator",
    "asset-pexels",
    "asset-wikimedia-commons",
    "asset-website-capture",
    "asset-background-removal",
    "asset-sfx-cc0",
    "title-hyperframes-css",
    "title-imagemagick",
    "voice-human",
    "voice-female-route",
    "voice-male-route",
    "voice-offline",
    "voice-ming",
    "voice-breeze-blue",
    "voice-elevenlabs-anna",
    "voice-edge-hsiaochen",
    "voice-edge-yunjhe",
    "voice-macos-say",
    "voice-voxcpm2",
    "voice-breezyvoice",
    "stt-groq",
    "stt-faster-whisper",
    "stt-whisper-cpp",
    "stt-macwhisper",
    "stt-sensevoice",
    "edit-auto-editor",
    "edit-ffmpeg-clip",
    "compose-hyperframes",
    "compose-playwright-ffmpeg",
    "translate-remotion",
    "motion-gsap",
    "motion-animejs",
    "motion-waapi-css",
    "motion-lottie",
    "motion-three-webgl",
    "motion-typegpu-webgpu",
    "motion-audio-reactive",
    "grade-hyperframes-media-treatment",
    "previs-blender",
    "audio-ffmpeg",
    "audio-mix-audio",
    "audio-stem-separation",
    "audio-song-generation",
    "audio-sfx-synth",
    "audio-score-generation",
    "audio-hyperframes-measure",
    "caption-srt",
    "caption-libass-drawtext",
    "caption-opencv-pillow",
    "caption-hyperframes-dynamic",
    "verify-hyperframes",
    "verify-ffprobe",
    "verify-remotion-ssim",
    "handoff-video-processing",
    "render-hyperframes-cloud",
    "share-hyperframes-review",
    "paid-hyperframes-auto",
    "account-hyperframes-media-use",
    "account-hyperframes-figma",
    "overlap-hyperframes-slideshow",
    "paid-hyperframes-reverse-any-video",
    "paid-hyperframes-style-sampling",
    "exclude-kokoro",
    "exclude-openai-whisper",
    "exclude-hyperframes-built-in-speech",
    "exclude-vertical-short",
)
# Optional rows: checked like any other row when present; a missing one counts as `excluded`, so evaluations written
# before the row existed stay valid. A paid step that needs one must find it written as `selected`.
OPTIONAL_ROUTE_IDS = (
    "paid-seedance-kie",
    "paid-magi2-kie",
    "paid-google-flow",
)
ALLOWED_STATUSES = {
    "selected",
    "fallback",
    "not-needed",
    "unavailable",
    "excluded",
}
# Shortest accepted cell, counted with len(): one Chinese character, letter, digit, punctuation mark or space is 1.
# `project_reason` and `boundary_and_fallback` need a full clause that names something about this project; cells
# shorter than this were in practice bare verdicts ("不需要", "not needed", "本機即可") that say nothing to audit.
MIN_TEXT_CHARS = 12
MIN_TOOL_CHARS = 2
TEMPLATE_SLOT_PATTERN = re.compile(
    # <…> counts as a template slot left as is when `<` is followed by Chinese (<為什麼…>, <使用者同意的價格…>) or
    # by a lower-case English word with a space somewhere inside (<the price the user agreed to>, <why …>).
    # Tags with no space, such as <b>, <br/> or <video>, are HTML and pass. Matched anywhere in the cell.
    r"<\s*[\u4e00-\u9fff][^<>]*>|<[a-z]+\s[^<>]*>",
    re.IGNORECASE,
)
# Placeholder words only count when the whole cell is nothing else: the cell is stripped of punctuation, symbols
# and whitespace, lower-cased, and must then consist solely of these words (repeats included) or be empty.
# A real sentence that happens to contain 待補, 稍後, pending or fill passes.
PLACEHOLDER_ONLY_PATTERN = re.compile(
    r"(?:pending|tbd|todo|na|fillin|fill|later|notneeded"
    r"|待定|待補|待填|稍後再補|稍後補|稍後|之後再補|之後補|不需要|未定|未填)+"
)


def placeholder_kind(text: str) -> str | None:
    """Return why a cell counts as unfilled, or None when it holds real content."""
    slot = TEMPLATE_SLOT_PATTERN.search(text)
    if slot:
        return f"still contains the template slot `{slot.group(0)}`"
    core = "".join(ch for ch in text if ch.isalnum()).lower()
    if not core:
        return "is empty or only punctuation"
    if PLACEHOLDER_ONLY_PATTERN.fullmatch(core):
        return "is only a placeholder word"
    return None


def cell_problem(column: str, text: str, minimum: int) -> str | None:
    """Describe what is wrong with one cell, or None when it passes."""
    kind = placeholder_kind(text)
    if kind:
        return f"`{column}` {kind} (「{text}」)"
    if len(text) < minimum:
        return (
            f"`{column}` is too short: at least {minimum} characters, found {len(text)} "
            f"(至少 {minimum} 字元、目前 {len(text)} 字元：「{text}」)"
        )
    return None


def parse_rows(text: str) -> dict[str, tuple[str, str, str, str, int]]:
    rows: dict[str, tuple[str, str, str, str, int]] = {}
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        # An optional row is easy to write slightly wrong, and a row that is silently skipped would read as
        # "missing = excluded". Anything that normalises to an optional route ID must be written exactly.
        loose = re.sub(r"[`*\s]", "", cells[0]).lower() if cells else ""
        if loose in OPTIONAL_ROUTE_IDS and (len(cells) != 5 or cells[0] != loose):
            raise ValueError(
                f"Line {line_number}: optional route `{loose}` must be written exactly as `{loose}` "
                f"(no backticks, lower case) in a row of 5 cells; found {len(cells)} cells, id `{cells[0]}`."
            )
        if len(cells) != 5:
            continue
        route_id, tool, status, reason, boundary = cells
        if route_id not in REQUIRED_ROUTE_IDS and route_id not in OPTIONAL_ROUTE_IDS:
            continue
        if route_id in rows:
            raise ValueError(
                f"Duplicate route_id `{route_id}` on line {line_number}."
            )
        rows[route_id] = (
            tool,
            status.lower(),
            reason,
            boundary,
            line_number,
        )
    return rows


def validate_rows(
    rows: dict[str, tuple[str, str, str, str, int]],
) -> list[str]:
    errors: list[str] = []
    missing = [route_id for route_id in REQUIRED_ROUTE_IDS if route_id not in rows]
    if missing:
        errors.append("Missing route IDs: " + ", ".join(missing))

    for route_id, (tool, status, reason, boundary, line_number) in rows.items():
        if status not in ALLOWED_STATUSES:
            errors.append(
                f"Line {line_number} `{route_id}` has invalid status `{status}`."
            )
        for column, text, minimum, need in (
            ("tool_or_route", tool, MIN_TOOL_CHARS, "needs a concrete tool/route"),
            ("project_reason", reason, MIN_TEXT_CHARS, "needs a project-specific reason"),
            ("boundary_and_fallback", boundary, MIN_TEXT_CHARS, "needs boundary/fallback details"),
        ):
            problem = cell_problem(column, text, minimum)
            if problem:
                errors.append(f"Line {line_number} `{route_id}` {need}: {problem}.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a shared video TOOL_EVALUATION.md."
    )
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run an internal complete-catalog validator smoke test.",
    )
    args = parser.parse_args()

    if args.self_test:
        rows = {
            route_id: (
                "Representative tool or route",
                "selected",
                "Representative project-specific evaluation reason.",
                "Representative privacy, cost, framing, and fallback boundary.",
                index + 2,
            )
            for index, route_id in enumerate(REQUIRED_ROUTE_IDS)
        }
        errors = validate_rows(rows)
        if errors:
            for error in errors:
                print("ERROR: " + error, file=sys.stderr)
            return 1
        incomplete_rows = dict(rows)
        missing_route = REQUIRED_ROUTE_IDS[-1]
        incomplete_rows.pop(missing_route)
        incomplete_errors = validate_rows(incomplete_rows)
        if not any(
            error.startswith("Missing route IDs:") and missing_route in error
            for error in incomplete_errors
        ):
            print(
                "ERROR: self-test did not reject an incomplete catalog.",
                file=sys.stderr,
            )
            return 1
        for bad_line in (
            f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | extra | Representative reason here. | Boundary text here. |",
            f"| `{OPTIONAL_ROUTE_IDS[0]}` | Paid tool | selected | Representative reason here. | Boundary text here. |",
            f"| {OPTIONAL_ROUTE_IDS[0].upper()} | Paid tool | selected | Representative reason here. | Boundary text. |",
        ):
            try:
                parse_rows(bad_line)
            except ValueError:
                continue
            print(f"ERROR: self-test accepted a malformed optional row: {bad_line}", file=sys.stderr)
            return 1
        template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <why this film needs it> | "
                    "<the price the user agreed to> |")
        if not validate_rows({**rows, **parse_rows(template)}):
            print("ERROR: self-test accepted a template row with <…> slots.", file=sys.stderr)
            return 1
        zh_template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <為什麼這支片要用> | "
                       "<使用者同意的價格> |")
        if not validate_rows({**rows, **parse_rows(zh_template)}):
            print("ERROR: self-test accepted a Chinese template row.", file=sys.stderr)
            return 1
        en_template = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | <the price the user agreed to> | "
                       "<insert boundary here please> |")
        if not validate_rows({**rows, **parse_rows(en_template)}):
            print("ERROR: self-test accepted an English template row.", file=sys.stderr)
            return 1
        html_row = (f"| {OPTIONAL_ROUTE_IDS[0]} | Paid tool | selected | Shot 3 embeds a <video> element in the page. | "
                    "The <br/> and <b> tags in captions stay; user agreed to the quoted price. |")
        if validate_rows({**rows, **parse_rows(html_row)}):
            print("ERROR: self-test rejected HTML tags as placeholders.", file=sys.stderr)
            return 1
        with_optional = dict(rows)
        with_optional[OPTIONAL_ROUTE_IDS[0]] = ("Paid tool", "maybe", "Representative project-specific evaluation reason.",
                                                "Representative privacy, cost, framing, and fallback boundary.", 999)
        if not any(OPTIONAL_ROUTE_IDS[0] in error for error in validate_rows(with_optional)):
            print("ERROR: self-test did not check a present optional row.", file=sys.stderr)
            return 1
        probe = REQUIRED_ROUTE_IDS[0]
        good_tool, _, good_reason, good_boundary, probe_line = rows[probe]

        def probe_errors(reason: str = good_reason, boundary: str = good_boundary, tool: str = good_tool) -> list[str]:
            return validate_rows({**rows, probe: (tool, "selected", reason, boundary, probe_line)})

        # Whole-cell placeholders stay rejected, including ones long enough to clear the length floor.
        for unfilled in (
            "待補", "TBD", "稍後補", "…", "N/A", "不需要", "not needed", "todo",
            "待補……待補……待補……待補……", "TBD - TBD - TBD - TBD", "（稍後補）。。。。。。。。。。",
            "………………………………………………", "------------", "pending, fill in later",
        ):
            for found in (probe_errors(reason=unfilled), probe_errors(boundary=unfilled)):
                if not any(probe in error and ("placeholder" in error or "only punctuation" in error) for error in found):
                    print(f"ERROR: self-test accepted a placeholder-only cell: {unfilled!r}", file=sys.stderr)
                    return 1
        # Real sentences that merely contain those words pass.
        for sentence in (
            "字幕稍後由聽寫產生，不需要這條路線",
            "待補素材由使用者提供，這支片不另外找圖庫影片",
            "這支片全程用現場收音，所以這條配音路線不需要",
            "片長待定，但確定不會超過三分鐘所以不分段",
            "Approval is pending for B-roll, so fill shots come from the source recording.",
            "The TODO list in the brief names no 3D scene, so this route adds nothing.",
        ):
            for found in (probe_errors(reason=sentence), probe_errors(boundary=sentence)):
                if found:
                    print(f"ERROR: self-test rejected a real sentence: {sentence!r} -> {found}", file=sys.stderr)
                    return 1
        # The length floor names the minimum, the actual count, the column and the row.
        short = "維持靜態字幕"
        for column, found in (
            ("project_reason", probe_errors(reason=short)),
            ("boundary_and_fallback", probe_errors(boundary=short)),
        ):
            wanted = (f"Line {probe_line} `{probe}`", f"`{column}`", f"at least {MIN_TEXT_CHARS} characters",
                      f"found {len(short)}", f"至少 {MIN_TEXT_CHARS} 字元、目前 {len(short)} 字元")
            if len(found) != 1 or not all(part in found[0] for part in wanted):
                print(f"ERROR: self-test length message for {column} is missing details: {found}", file=sys.stderr)
                return 1
        if probe_errors(reason="字" * MIN_TEXT_CHARS) or not probe_errors(reason="字" * (MIN_TEXT_CHARS - 1)):
            print("ERROR: self-test length floor is not exactly MIN_TEXT_CHARS.", file=sys.stderr)
            return 1
        if not any("tool_or_route" in error for error in probe_errors(tool="X")) or probe_errors(tool="FF"):
            print("ERROR: self-test tool_or_route floor is not MIN_TOOL_CHARS.", file=sys.stderr)
            return 1
        print(
            "Self-test passed: "
            f"{len(rows)}/{len(REQUIRED_ROUTE_IDS)} routes assessed; "
            "incomplete catalog rejected; optional rows may be missing but are checked when present; "
            "malformed optional rows (cells, backticks, case) and <…> template slots rejected; HTML tags allowed; "
            "placeholder-only cells rejected while sentences containing those words pass; "
            f"short cells report the {MIN_TEXT_CHARS}-character floor, the actual length, the column and the row."
        )
        return 0

    if args.input is None:
        parser.error("input is required unless --self-test is used")
    if not args.input.is_file():
        print(f"Tool evaluation does not exist: {args.input}", file=sys.stderr)
        return 2

    try:
        rows = parse_rows(args.input.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    errors = validate_rows(rows)
    if errors:
        for error in errors:
            print("ERROR: " + error, file=sys.stderr)
        return 1

    required = sum(1 for route_id in rows if route_id in REQUIRED_ROUTE_IDS)
    optional = [route_id for route_id in OPTIONAL_ROUTE_IDS if route_id in rows]
    print(
        f"Tool evaluation valid: {required}/{len(REQUIRED_ROUTE_IDS)} routes assessed"
        + (f" (+{len(optional)} optional)." if optional else ".")
        + (" Missing optional rows count as excluded." if len(optional) < len(OPTIONAL_ROUTE_IDS) else "")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_VIDEO_TOOL_EVALUATION_SCRIPTS_VALIDATE_TOOL_EVALUATION_PY_4DEA47693E

test -f "{{SYNC_ROOT}}/skills/video-tool-evaluation/SKILL.md" && echo "video-tool-evaluation installed for Codex, Claude, and AntiGravity"

# ---- code-animation-video ----
mkdir -p "{{SYNC_ROOT}}/skills/code-animation-video"
# code-animation-video/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SKILL_MD_0E95F5A366'
---
name: code-animation-video
description: "觸發：做解說動畫、科普或原理動畫、歌詞 MV、祝福動畫；程式畫面配旁白字幕與三色主題，渲染 MP4 並自我審查。"
metadata:
  short-description: "用程式畫面做旁白解說動畫或歌詞 MV，渲染 MP4 並自我審查"
  version: "0.9.2"
  last-updated: "2026-12-07"
---

# 程式動畫影片

把一個主題做成**真的會動、可以播放的 MP4**，同時交付可修改的動畫原始專案。畫面一律由程式畫出來：SVG、Canvas、HTML/CSS 掛在 GSAP 時間軸上，用 HyperFrames 逐格渲染；需要時再疊一層授權照片、AI 生成圖或 AI 生成影片。聲音、字幕和指定文字以使用者給的版本為準，不改一個字。

這個 skill 的重點是**自己做完、自己驗收、誠實回報**：每一步都拿腳本量出來的數字和親眼看過的畫面當證據，沒看過目前這一版的畫面，就不說「完成」。

## 個人風格優先序

- 決定顏色、字型、元件樣式時依序取用：使用者當次指示 → `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時用到才讀，只用有定義的項目）→ 本技能的預設。
- 只換風格值，不改本技能的輸出格式、檔案類型、版型結構與流程，也不把設定檔的值抄進本技能或它的 references。完整規則見 `core-rules.md`〈個人風格優先序〉。

## 兩種模式

| 模式 | 什麼時候用 | 結構 | 細節 |
| :-- | :-- | :-- | :-- |
| **A 旁白解說片**（預設） | 原理、科普、教學、說明，聲音是旁白 | 一句旁白一格，畫面跟著「子句」揭示；照共用 `hyperframes` skill 的現行做法，用本 skill 的 `explainer_build.py` 組裝；三色主題＋單一字型；可加圖片層與 AI 影片層 | [references/explainer-workflow.md](references/explainer-workflow.md) |
| **B 單一主檔短片** | 歌詞 MV、祝福片、只有配樂的短片 | 一個 `index.html`、一條時間軸；逐句時間表的字只用原稿 | [references/production-workflow.md](references/production-workflow.md)、[references/music-video-mode.md](references/music-video-mode.md) |

判斷不了時：有歌曲就用 B；要用旁白把一件事講清楚就用 A；兩者都沒有、以畫面和氣氛為主的 30–60 秒短片用 B。

兩種模式共用：品味規則 [references/motion-design.md](references/motion-design.md)、審查循環 [references/review-loop.md](references/review-loop.md)、量測腳本 `check_render.py`、不上傳的畫面預覽 `preview_frames.py`、交付說明契約。踩過的坑：A 讀 [references/explainer-lessons.md](references/explainer-lessons.md)，兩種模式都要讀 [references/pitfalls.md](references/pitfalls.md)，開工前各掃一遍。A 模式的旁白路線與唸錯字修法在 [references/narration.md](references/narration.md)，硬體建議在 [references/hardware.md](references/hardware.md)，需要 3D 的格（three.js）照 [references/threejs-frames.md](references/threejs-frames.md)；主題含算式、幾何圖形或函數圖時，畫面動作、數學元件庫（數線、坐標與函數圖、分數條、等號鏈、幾何、統計圖、樹狀圖、表格）與必過的數學檢查（`math_check.py`）看 [references/math-visuals.md](references/math-visuals.md)。

## 什麼時候用

- 「做一支解說動畫／科普動畫／原理動畫／教學動畫」「上網查資料，做一支解說 X 的動畫」「explainer video」。
- 「幫我做動畫 MV／歌詞影片／祝福影片」，可能附歌曲、旁白、歌詞、照片、標誌。
- 使用者貼了〈填空範本〉（[references/brief-template.md](references/brief-template.md)）或類似的需求單。
- 解說片想加真實照片當證據、加 AI 生成的影片片段：仍然是這裡，見〈媒體層〉。

## 什麼時候不要用

- 已經有影片要剪、上字幕、做上架包：用 `video-processing-automation`。
- 想逐關審核腳本與設計、以圖庫素材或實拍為主的影片：用 `video-creation-automation`。
- 整支片都是 AI 生成的寫實畫面（人物演戲、短劇）：用 `local-ai-short-film`。這裡的 AI 影片只當解說片的 2–4 段素材。
- 只要分鏡或企劃、不要成片：用 `video-spec-builder`。
- 要直式 9:16：只有使用者明確指定才做，不自動裁切或改構圖。

## 需要的輸入

只有**主題**是必填。沒填的欄位自己決定，理由寫進 `BRIEF.md` 的「自行決定」，不逐項確認。預設值：

- 片長：A 60–90 秒（旁白每秒約 4–4.5 個中文字，寫稿時就照這個估）；B 30–60 秒，有歌曲時等於歌長。
- 畫面：16:9、1920×1080、30 fps、H.264 MP4、`yuv420p`。
- 三色（A）：背景 `#121212`、主色 `#F2F0EA`（文字與線稿）、強調 `#FF7A1A`（只給答案、結論、關鍵數字、章節卡）。字型：全片一種，源石黑體粗體（GenSeki Gothic Bold，OFL）。
- 互動：自主。需求摘要寫進 `BRIEF.md` 就開工，不等使用者確認（上游要先確認摘要；Arry 2026-11-28 確認維持）。使用者說要先看分鏡或先試聽時，改成協作模式，在分鏡與試聽兩處停下來等確認。

**一定要問的只有兩種情況**：

- 要旁白、卻不知道男聲或女聲（全域 TTS 規則）。和其他問題分開，一次只問這一件。
- 缺少無法替代的素材，例如說有附歌卻讀不到、要做歌詞 MV 卻沒有歌詞文字、主角是某個標誌或某位真人卻沒給素材。

想做有人聲的歌詞 MV 卻還沒有歌：Agent 寫歌詞與曲風描述；使用者有付費 Suno 方案時（免費方案等於沒有 Suno），有 Kie.ai key 就用 Kie.ai 生成，沒有 key 就由 Agent 代操作 Suno 網頁，見 [references/music-video-mode.md](references/music-video-mode.md)〈0. 還沒有歌〉。使用者沒有 Suno 或明講不用 Suno 時，改照 `media-asset-kit` 的 `references/song-vocals.md` 選路：不營利用 YuE2，要營利用 ACE-Step 1.5 XL；哪台電腦跑得了（NVIDIA 用上游 runtime，Apple Silicon Mac 統一記憶體 32GB 以上兩個都可在本機跑）、跑不了 YuE2 時怎麼辦，以該檔〈在哪裡跑〉與選路規則為準。

## 安全與費用邊界

- **不動全域 skills**：HyperFrames CLI 一律經 `scripts/hf_cli.py`（文件裡寫成 `hf`）：它走共用 launcher（`hyperframes/scripts/plugin-cli.mjs`），不在專案資料夾直接跑 `npx hyperframes`，免得專案的 `package.json`／`.npmrc` 換掉 CLI；帶上 `HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1`，只放行本流程用得到的子指令與旗標（允許清單，照上游的 argv 規則判斷），其餘一律拒絕；CLI 會讀的服務金鑰都設成空字串，專案有 `.env` 時停下（上游每個指令都會讀它）。A 模式開專案用 `explainer_build.py new`（`init --skip-skills`，換掉 init 產生的 AGENTS.md／CLAUDE.md）。上游 2026-10-21 已退役 faceless-explainer 工作流，不再抓任何官方副本，舊的 `hf_official.py` 已退役。理由與實測見 [references/pitfalls.md](references/pitfalls.md)〈隱私與全域設定〉。
- **畫面不上傳**：`snapshot` 只經 `hf_cli.py` 跑，它清空所有服務金鑰，`--describe` 只收 `false`（其他值會把每一格送去 Gemini）。看整支片用 `hf snapshot --review`，單格或放大字型用 `preview_frames.py`，看成品用 `sheet.py` 與 `check_render.py`。
- **旁白只走共用 `voice-reply`**：一律用 `scripts/narrate_lines.py`，它帶 `--use narration`，引擎順序見 `knowledge/聲音生成路由.md`。不直接呼叫 edge-tts、Kokoro、HeyGen 或 Breeze TTS 2。機密文字加 `--engine say`；使用者自己的克隆聲音用 `--breeze-profile <名稱>`，要有本人同意。
- **轉錄只走共用路線**：A 模式的念錯初篩 `voice_check.py` 呼叫 `video-processing-automation/scripts/transcribe_preferred.py`（Groq 優先、本機 faster-whisper 備援），機密旁白加 `--local-only`；B 模式的歌詞聽寫照 production-workflow。字幕文字一律用原稿。
- **會上傳、花錢或佔用機器很久的先問**：H3 雲端影片（先估價，拿到同意才加 `--yes`）；Mac 本機 H3（`--runner h3local`）不上傳、不花錢，但一段要等幾分鐘，先報預估時間再加 `--yes`；在 Codex 以外的 Agent 用 `codex_images.py` 會用到 Codex 額度；私人素材上傳聽寫前要有同意，沒有就改走本機。
- **授權**：照片只用公有領域、CC0、CC BY、CC BY-SA（`find_images.py` 會擋其他授權），畫面上標作者、授權、來源。AI 生成的畫面標「AI 生成示意圖」或「AI 生成影片」；程式自己畫的主角（共用 SVG 畫的車、機器、人物）代表真實東西時，畫面標「示意圖」。不用品牌官方照片、宣傳片與 logo，也不虛構真實人物肖像、校徽或商標。使用者指定的字型，先確認授權允許嵌進影片並公開散布（例如 SIL OFL），授權與下載來源寫進 `ASSETS.md`；確認不了就改用源石黑體或 Noto。
- **平行派 sub-agent 很耗 token**：一格約十幾萬到二十幾萬。4 格以下由主 Agent 依序做；更多格時先告訴使用者估計用量，同意後才平行派（上游有 sub-agent 就每格派一個平行做；Arry 2026-11-28 確認維持）。撞到方案用量上限時，等額度恢復後接續原本的 worker，不要重新派工（見 workflow §7）。

## 工作流程

### 共同的開頭

0. **資料夾、硬體、工具評估**：影片資料夾 `$V` 的結構見各模式的 workflow 文件；四格專案放 `100_Todo/projects/<影片名>/`。跑 `scripts/hw_check.py` 看建議（渲染 worker 數、sub-agent 要不要分批、AI 影片要走 Mac 本機 `h3local`、雲端、Colab 還是 ComfyUI；Apple Silicon 64 GB 已裝 `h3local` 時走本機）。用共用 `video-tool-evaluation` 寫 `planning/TOOL_EVALUATION.md`，validator 通過才往下做。
1. **研究與查證**：列出讀得到與讀不到的檔案。主題涉及真人、事件、數據時，至少查兩個獨立來源，寫進 `planning/SOURCES.md`。兩個來源的數字對不上時，把差異也寫進 `SOURCES.md`，採多數獨立來源一致的值；只有一個來源的數字不上畫面，非用不可就在畫面註明「單一來源」。A 模式的每個數字都標成「宣稱」「實測或報導」或「估算」，自己的估算一定拿現實比對；這也是教學片最有價值的部分。研究時順手記下圖片線索：前例、「老前輩」、公有領域的歷史或實驗照片，寫進 `SOURCES.md`，之後做照片證據卡就從這裡找。

### 模式 A：旁白解說片

指令、檔案格式與每一步的關卡都在 [references/explainer-workflow.md](references/explainer-workflow.md)；HyperFrames 本身的規則與手藝以共用 `hyperframes` skill 的 references 為準（解說片 `types/explainer.md`、故事 `story.md`、分鏡格式 `storyboard-format.md`、動作 `motion.md`、字幕 `captions.md`、審查 `review.md`）。

2. **建專案**：`explainer_build.py new "$V/project"` 開專案，寫 `BRIEF.md`（原文放 Source，三條故事線選一條）。`explainer_build.py preset --name <名稱>` 從共用 `hyperframes` skill 複製一個線稿清楚的 preset（例如 `cobalt-grid`）成 `frame.md` 與字幕皮膚，接上 `assets/explainer/frame-override.zh-TW.md` 覆寫 preset 和本 skill 衝突的規則。`fetch_fonts.py` 把字型放進 `assets/fonts/`（印出的 SHA-256 抄進 `ASSETS.md`），從 `assets/explainer/theme.example.json` 起手寫 `theme.json`；它要在建字幕之前寫好。
3. **分鏡與旁白稿**：寫 `STORYBOARD.md`（`Video direction` 照 `spec.md` 寫成數字）與 `SCRIPT.md`（一格一句）。旁白照「子句」切，每個逗號就是一個畫面揭示點；數字在旁白寫成國字，畫面上照常寫阿拉伯數字。會在多格出現的主角先畫成一個共用 SVG（`assets/explainer/shared-asset.example.svg`）。
4. **旁白**：`narrate_lines.py` 逐句產生 `assets/voice/raw/NN.wav`，先產前兩句。協作模式請使用者試聽，口音與情緒由人耳決定；自主模式繼續做，交付說明寫「旁白未經人耳試聽」（上游一律先請人試聽前兩句；Arry 2026-11-28 確認維持）。全片只用一個引擎，腳本看到混用或落到 macOS 本機聲音會警告。`voice_meta.py` 去頭尾靜音、用原稿子句加停頓偵測對時間（字幕不用聽寫），`voice_check.py` 轉錄一次比對原稿、標出可能漏字或念錯數字名字的句子，再跑 `explainer_build.py sync-durations`。
5. **鏡頭**：`shots.json` 寫「第幾個子句 → 畫面出現什麼」與每格的 `device`（`types/explainer.md` 的解釋裝置）、`motion`，`apply_shots.py` 換算成秒數寫回 `STORYBOARD.md`。先用 `hf catalog --query` 找現成元件。地形、分子、天體、立體圖形這類 2D 講不清楚的內容，直接排成 three.js 格（`note` 寫 `3D`），不用先問；派工前先把 `three.min.js` 放進專案。
6. **逐格製作**：`explainer_build.py packets` 產生每格的工作包，填好 `_dispatch_context.md`（從 `assets/explainer/dispatch_context.md` 複製；它是 worker 唯一的工作契約）。每格只讀自己的工作包，只寫自己的 `compositions/frames/NN-*.html`，做完用 `preview_frames.py --frame <id>` 看自己套色後的畫面才交；相鄰格要接同一個畫面時，先做完的那格把精確幾何轉給下一格。做完跑 `unify_frames.py`。
7. **組裝**：`explainer_build.py build` 依固定順序跑字幕 → 組裝 index → `theme.py` → 轉場注入與驗證 → `place_media.py`（有媒體層時），再 `hf lint`、`hf check --json`。改了東西之後一律重跑 `build`（轉場注入重跑結果相同，不會把格延長兩次）；要從哪一步開始，見 workflow 文件 §11。
8. **媒體層（選用）**：照片當證據卡、生成圖當開場收尾的氣氛背景，每支片 3–5 張；AI 影片 2–4 段，放在開場鉤子、一個拍不到但正好對上旁白的動作、收尾情緒。寫好 `media.json` 後跑 `build`（最後一步就是 `place_media.py`）。規則見 [references/media-layers.md](references/media-layers.md)。

### 模式 B：單一主檔短片

完整細節在 [references/production-workflow.md](references/production-workflow.md)，歌詞 MV 另讀 [references/music-video-mode.md](references/music-video-mode.md)。

2. **核心訊息與逐鏡表**：`planning/SCRIPT.md` 寫一句核心訊息，`planning/SHOTS.md` 每一鏡都寫「正在發生的動作」和「怎麼帶到下一鏡」。不准有只換靜態圖的鏡頭。
3. **聲音先行**：有歌或旁白錄音時，`audio_probe.py` 量長度，片長就是音檔長度；要對拍時看它估的強拍（每小節第一拍）與 drop（能量突然拉高並維持的那一小節），大轉場放在 drop；歌詞用 `lyrics_timeline.py` 建逐句時間表，聽寫跑主要結果（共用正式路線）加本機整首第二意見（`stt_words.py`），只取時間、字永遠用原稿。沒有音訊時配樂 MiniMax Music 3 優先（Apple Silicon Mac 用 `media-asset-kit` 的 `media_kit.py score`，NVIDIA 電腦用 `local-ai-short-film` 上游 runtime），不能用時才用 `synth_score.py` 生成原創配樂（2026-11-26 決定），做法見 production-workflow.md〈沒有任何音訊〉。不改原曲速度、音高與演唱。
4. **做動畫**：複製 `assets/starter/` 成 `project/`，所有動作、鏡頭、Canvas、字幕掛在同一條 seek 驅動的時間軸上。字幕只從 `timeline.js` 產生，指定文字逐字照抄 `BRIEF.md`。
5. **試片**：`make_pilot.py` 算 10–15 秒試片（有歌詞時延到第一句之後），跑 `check_render.py`，逐張看抽查畫面。

### 共同的收尾：審查、全片、交付

9. **審查循環**（[references/review-loop.md](references/review-loop.md)）：先 `hf check --json`，A 模式再看 `hf snapshot --review` 的三張審查圖（照共用 `hyperframes` 的 `references/review.md` 分 P0／P1／P2），用 draft 品質算全片，`sheet.py` 在每個子句（A）或每個轉場與副歌（B）截圖拼成 contact sheet，每一張都親眼看，對照檢查表與踩坑紀錄修正，修完重算重看，直到一輪都沒有問題；A 模式最後寫 `REVIEW.md`。B 模式超過 60 秒時，試片之外一定要算 draft 全片。畫面有算式、數字推導、幾何圖或函數圖時，同一輪逐鏡填 `checks/math_check.json`，`math_check.py stamp` 後 `verify` 要 `RESULT PASS`（必過，做法見 [references/math-visuals.md](references/math-visuals.md)〈交片前的數學檢查〉）。
10. **全片**：A 模式最後才跑 `subset_fonts.py`（改過任何文字、字幕、配色都要重跑），開 `hf preview --background` 把 Studio 網址給使用者，再用 high 品質渲染到 `01_Final_Output/<影片名>.mp4`。渲染輸出存成 log；0.9 版起 log 不再印 GSAP 與字型的內嵌訊息，改看抽查畫面確認動畫在動、字形正確。跑 `check_render.py`：A 加 `--loudness`（目標 −14 LUFS、true peak ≤ −1 dBFS），B 加 `--audio <原音檔>` 與轉場、副歌時間；有音效或配樂時加 `--beats <音效或拍點時間>`（`sfx_synth.py cues` 與 `audio_probe.py` 都會印 `check_render_beats=`），打開 `waveform.png` 確認尖峰落在橘線上。音效從哪裡來、先用哪個，見 [references/motion-design.md](references/motion-design.md)〈10. 聲音〉：點擊、彈出、轉場 whoosh 這類簡單音效先用本機合成的 `sfx_synth.py`。
11. **唸錯字**（A）：整支片做完才發現某個字唸錯時，不要整句重錄；用 `fix_voice.py audition`／`apply` 換掉那一句並等比伸縮回原長度，見 [references/narration.md](references/narration.md)。
12. **交付**：`01_Final_Output/` 放 MP4、SRT（A 用 `meta_srt.py` 從 `audio_meta.json` 產生；B 用 `lyrics_timeline.py srt`）與 `DELIVERY.md`。`DELIVERY.md` 分成「已渲染並檢查」與「仍需在其他環境完成」，列出實際用到的引擎與版本（含 TTS 實際引擎與 fallback 原因）、資料來源、哪些數字是宣稱或估算、和需求不一樣的地方、沒做的部分。範本在 [references/production-workflow.md](references/production-workflow.md)〈步驟 7〉。

## 停止條件

- 缺少無法替代的素材，或要旁白卻不知道男聲女聲：停下來，只問那一件。
- 渲染環境不能用（沒有 Node 22 以上、FFmpeg 或可啟動的 Chrome），或輸出環境放不下完整檔案：交付原始專案、能交的預覽與本機渲染步驟，`DELIVERY.md` 標「未渲染」，不可聲稱已完成。
- 讀不到音檔或無法聽寫（B）：先做動畫專案與逐鏡表，歌詞時間標為估計，不聲稱已音畫同步。
- `check_render.py` 回報 `FAIL`、抽查畫面有錯字、AI 影片有變形或冒出文字 logo：不能交付成「完成」，修好或如實列為未完成。
- 畫面有數學，`math_check.py verify` 卻不是 `RESULT PASS`（或根本沒做）：同上，不能交付成「完成」。
- H3 雲端估價還沒得到使用者同意、超過預算，或內容是機密：不送出生成。
- 使用者要用真人肖像、他人商標、受版權保護的歌曲或影片，卻無法確認來源與授權：不代為下載，請使用者提供。

## 驗收標準

- `planning/TOOL_EVALUATION.md` 通過 `video-tool-evaluation` 的 validator。
- 全片 `check_render.py` 結果是 `PASS`：尺寸、fps、編碼、音軌正確，沒有 1 秒以上的黑畫面；B 模式長度與原音檔一致、聲音沒被截斷；A 模式響度在目標 ±1 LU 內、true peak ≤ −1 dBFS，或在交付說明寫明理由。「畫面靜止」「近乎空白」警告都已修掉或寫明理由。
- 最後一版的 contact sheet 每一張都親眼看過：A 是每個子句落定的畫面，B 是開頭、中段、每個轉場、每段副歌與結尾。指定文字逐字正確，沒有簡體、缺字或豆腐字。
- A：每個數字在畫面上標了宣稱或估算；照片的作者與授權、AI 生成的標示都在畫面上；字型只有一種且已瘦身。
- 有數學（兩種模式都算）：最後一版的 `math_check.py verify` 是 `RESULT PASS`，`DELIVERY.md` 的「已渲染並檢查」抄了它的最後一行。
- 有旁白的檔案（試片也算）交給使用者前，照 `voice-reply`〈Verify Before Delivery〉跑完驗證，`RESULT PASS` 才交；`DELIVERY.md` 抄它的 RESULT 行與要人聽的句子。
- B：`lyrics_timeline.py check` 錯誤是 0，`needs-review` 的句子逐條列在 `DELIVERY.md`；SRT 與畫面字幕出自同一份 `timeline.json`；試片在全片之前算過也看過。
- 交付物齊全：MP4、`project/` 原始專案、`ASSETS.md` 素材清單（含授權）、分鏡或逐鏡表、需要時的 SRT，以及 `DELIVERY.md`。

## 三 Agent adapter

- 共用步驟：三個 Agent 跑同一組 `scripts/`（Python 3.9 以上、FFmpeg；`sheet.py`、`treat_images.py`、`subset_fonts.py`、`ai_video.py check` 要 Pillow 或 fontTools，用 `python-tools-python` 執行）與同一條 CLI 路線（`hf_cli.py` 呼叫共用 `hyperframes` skill 的 launcher，預設跑最新版 CLI；要 Node.js 22 以上）。preset 與字幕皮膚來自同一個本機 `hyperframes` skill。輸出的資料夾結構與 `DELIVERY.md` 契約相同。
- Codex adapter：sandbox 要能連 github.com、api.github.com（`fetch_fonts.py` 抓源石黑體最新 release）、registry.npmjs.org、cdn.jsdelivr.net、Google Fonts（B 模式與 HyperFrames 補字型）、commons.wikimedia.org（照片），並能寫入影片資料夾、`~/.npm`、`~/.cache/hyperframes`、`~/.local/share/agent-tools/` 與系統暫存資料夾（單格預覽）。抽查畫面用內建看圖工具；生圖用原生 image 工具（`image-generator`）；逐格製作有 subagent 功能時派工，沒有就依序做；中斷的 subagent 能續接就續接，不能就只重派沒做完的格。
- Claude adapter：用 Bash 跑腳本，渲染與旁白產生放背景執行。抽查畫面用 Read 開 PNG／JPG；查證用 WebSearch／WebFetch；逐格製作用 Agent 工具派 sub-agent（使用者同意 token 用量後），worker 撞到用量上限時用 SendMessage 接續同一個 agent。生圖走 `image-generator`；要用 `codex_images.py` 時先說會用到 Codex 額度。
- AntiGravity adapter：用終端機工具跑腳本與渲染；抽查畫面用它的看圖或瀏覽器能力；生圖用它的原生圖像工具（`image-generator`）；平行 Agent 可用時逐格派工，否則依序做；中斷的 Agent 只重派沒做完的格。
- Fallback：Agent 不能看圖時，`DELIVERY.md` 必須寫「抽查畫面未經目視」，並請使用者開 contact sheet。沒有 shell 時，把 workflow 文件裡的指令交給使用者在終端機執行。AI 影片沒有可用的生成器時，用 `ai_video.py prompt` 產出提示詞與首幀，請使用者在別處生成後放回 `clip.mp4`。
- 驗證：三條路徑都要產出 `check_render.py` 的 `render_check.json` 與看過的 contact sheet；A 另有 `audio_meta.json`、`theme.json`、`voice_check.json` 與 `REVIEW.md`，B 另有 `lyrics_timeline.py check` 的結果；畫面有數學時，三條路徑都另有 `verify` 通過的 `math_check.json`。

## 檔案

- 共用：`hf_cli.py`（文件裡的 `hf`：HyperFrames CLI 經共用 launcher，擋掉會上傳或改 skills 的指令）、`check_render.py`（成品量測與抽查畫面，`--loudness` 量響度；有音軌時畫 `waveform.png`，`--transitions`／`--beats` 的時間畫成橘線，看音效是否踩點）、`preview_frames.py`（不渲染、不上傳，抓任意時間點；`--frame` 在組裝前單獨看一格）、`sheet.py`（contact sheet）、`hw_check.py`（依硬體給建議）、`sfx_synth.py`（離線合成點擊、彈出、whoosh、漸強與撞擊音效，單一音效或 JSON cue sheet，引擎在 `scripts/sfx_engine/`）、`math_check.py`（必過的數學檢查紀錄：`init`、`stamp`、`verify`）；A 模式另有 `review_times.py`（每個子句結束前 0.15 秒的截圖時間）、`sfx_timing.py`（音效離下一個子句夠不夠遠、蓋到旁白時有沒有壓低）、`subset_fonts.py --check`（列出字型沒有的字）與 `h3_runner.py`（ComfyUI 的 H3 參考 runner）。
- A 模式：`explainer_build.py`（開專案、preset、長度同步、工作包、字幕、組裝、轉場；`build` 一次跑完組裝鏈）、`fetch_fonts.py`、`narrate_lines.py`、`voice_meta.py`、`voice_check.py`（轉錄比對原稿的念錯初篩）、`fix_voice.py`、`apply_shots.py`、`unify_frames.py`、`theme.py`、`subset_fonts.py`、`meta_srt.py`；舊專案才用的 `patch_captions.py`，以及已退役、執行只會印出新路線的 `hf_official.py`；媒體層 `find_images.py`、`codex_images.py`、`treat_images.py`、`place_media.py`、`ai_video.py`。範本在 `assets/explainer/`（派工說明 `dispatch_context.md`、preset 覆寫 `frame-override.zh-TW.md`、`theme.json`、鏡頭、媒體、共用 SVG、3D 格 `three_scene.example.html`、數學元件庫 `math-kit.js` 與數學格 `math_frame.example.html`）。
- B 模式：`audio_probe.py`（長度、靜音、能量段、拍點，以及強拍與 drop；`--print-beats` 直接產出 `--beats` 用的時間）、`lyrics_timeline.py`、`stt_words.py`、`synth_score.py`、`make_pilot.py`；起始專案 `assets/starter/`。
- `references/`：兩種模式的流程、品味規則、審查循環、媒體層、旁白、硬體、踩坑紀錄、填空範本，以及第三方授權 [references/third-party-licenses.md](references/third-party-licenses.md)。
- `references/local-examples/`：只在作者的 skills 主版本裡，不隨 LazyPack 發布。想看一支完整的 B 模式片實際怎麼做時，先讀它的 `INDEX.md`；資料夾不存在就略過。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SKILL_MD_0E95F5A366

# code-animation-video/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/agents/openai.yaml" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "程式動畫影片"
  short_description: "用程式畫面做旁白解說動畫或歌詞 MV，渲染 MP4 並自我審查"
  default_prompt: "用 $code-animation-video 為這個主題做一支約 60 秒、16:9 的旁白解說動畫，交付 MP4、SRT 與原始專案。"
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_AGENTS_OPENAI_YAML_DEB9755D27

# code-animation-video/assets/explainer/dispatch_context.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/dispatch_context.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/dispatch_context.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_DISPATCH_CONTEXT_MD_20B2907B38'
# Dispatch context (shared by every frame worker)

> Template (adapted from mathruffian-dot/claude-motion-explainer, MIT). `explainer_build.py packets` copies it to `<project>/.hyperframes/frame-packets/_dispatch_context.md`; fill every `<…>`.
> Each worker reads, in order: this file → its own packet (`<frame_id>.md` beside it) → `frame.md` → shared assets.
> This file is the whole worker contract (the retired workflow's `_role.md` is gone). HyperFrames' own rules: `<skills root>/hyperframes/SKILL.md` (Contract) and `<skills root>/hyperframes/references/format.md`; where they and this file disagree on a point settled under "Rules settled for this skill" at the end, this file wins.

- `PROJECT_DIR`: `<absolute project path>`
- Canvas: **<1920×1080>** (<16:9>). Display sizes in `cqw` per `frame.md` (1cqw = <19.2> px).
- Confirmed sketch on disk: **<no / yes>**.
- Captions: **enabled** — a root caption track owns the bottom 17%. **Keep-out:** every element stays at **y ≤ <896> px** (0.83 × height; the caption band itself starts at 900). The bottom hairline sits at **y = <880> px**, inside that limit; content may touch the hairline but never cross the keep-out. Never render the narration sentence as on-screen text.
- Read `frame.md` (palette, type, and its **Traditional Chinese override** section at the end — follow it exactly; it overrides the preset rules above it).
- Write ONLY your own `compositions/frames/NN-*.html` (the `src` in your packet). Do not edit STORYBOARD.md, frame.md, index.html, theme.json or other frames. Do not render.
- **Look at your own frame before you finish**:
  `python3 <skill>/scripts/preview_frames.py <PROJECT_DIR> --frame <frame_id> --at <times> --out <PROJECT_DIR>/../checks/preview/<frame_id>`
  It mounts only your frame in a temporary project (index.html untouched, other workers unaffected), re-colors it with `theme.json` the way the final film will look, and draws the caption keep-out as a dashed line. `--at` is frame-local seconds: take 0.3 s plus the end of each Scene. Open every PNG; fix and re-run until nothing is wrong. On an 8 GB machine run one preview at a time (Chrome start can time out while another one runs).
- Never run `hyperframes snapshot`, `render`, `skills update` or `init` yourself. Run any other HyperFrames command (for example `catalog`) only as `python3 <skill>/scripts/hf_cli.py <command>`, never `npx hyperframes` in the project: it uses the shared launcher, keeps skills untouched and refuses anything that uploads.

## Video direction (paste STORYBOARD.md's `## Video direction` block here verbatim)

<…>

## Color rules (how the orchestrator's theme.py re-colors your frame)

- Author in the `frame.md` palette: ink `<#1F2BE0>` for text, line art and anything that must end up in the main color; paper `<#F0EBDE>` only for things that must end up as the **background**. theme.py maps ink → main color, paper → background, ink-soft → a muted main color, and the grid's `rgba(<31,43,224>,α)` → main color at the same α.
- **Anything that should glow or read as bright (a sun, a lamp, a highlight) is filled with ink, not paper** — paper turns into the dark background and the object becomes a black disc.
- Never write `#fff` / `#FFF` (theme.py turns it into the background) or the keywords `white` / `black` for content.
- Any other hex code is left exactly as written. Use that only for colors that are the content itself (`<e.g. the light colours of a spectrum: …>`); list them here so every frame uses the same values: `<none / list>`.
- The accent is applied by class: give the element that carries the answer / key number / conclusion one of `accent-block` (accent background + background-colored text), `accent-fill` (accent background), `accent-text` (accent text and SVG fill) or `accent-stroke` (accent SVG line), still drawn in ink. Do not use the accent color yourself.

## Shared assets (mandatory where they appear)

`<assets/shared/<name>.svg>` is the ONE `<car / character / instrument>`. Copy its paths **verbatim** into an inline `<svg>` (inline so you can animate parts). Part ids and fixed coordinates: `<list ids, anchor points, which parts appear in which frames>`. (Example: `assets/explainer/shared-asset.example.svg`.)

- **Rigid parts** (`<ids>`): scale the whole group uniformly — never redraw or reshape them.
- **Linear parts** (`<ids, e.g. a ray, an axis, the road line — or "none">`): may be lengthened along their own direction to the length the frame needs; keep the end shapes (arrow heads) verbatim and uniformly scaled, and use stroke width `<n>` px on screen.
- Put the position on an outer `<g transform="translate(x,y)">` and animate an inner `<g>` (GSAP replaces a `transform` it tweens).

## Continuity between adjacent frames

`<e.g. "frame 08 starts on frame 07's final g-scale: 0 g at x=160, 400 px per g, axis top y=575, cells 34×56 on a 40 px pitch">` — the orchestrator relays exact geometry from whichever worker finishes first. You may open a neighbor's file **read-only** only when this section names it.

- Frames overlap for the **0.5 s crossfade**. A frame that starts on the previous frame's final picture must **hold that picture still for its first 0.5 s** and only then move or reveal; moving during the crossfade shows both positions at once (a ghost).

## 3D frames (three.js) — only when your packet's note says `3D`

Before writing, read `<skill>/references/threejs-frames.md` and `<skills root>/hyperframes/references/three.md` (where they disagree, threejs-frames.md wins — including which commands you may run); copy `<skill>/assets/explainer/three_scene.example.html` into your own frame file and rename its `FRAME_ID` placeholders to your composition id. (`<skill>` and `<skills root>` are absolute paths the orchestrator fills in; the template is not inside the project.)
- `assets/lib/three.min.js` is already in the project (the orchestrator put it there; do not download anything). Load it with a script tag placed in your frame's own `<template>`, next to the two GSAP tags. Putting it in the `<head>` of `index.html` makes lint report `missing_three_script`.
- The seek event carries the time of the whole film, not of your frame. Read your start from the host element in `index.html` (same composition id, has `data-start`) and subtract it first, or the 3D motion begins somewhere in the middle.
- Derive the camera, positions, opacity and colour from that frame time every call. Never keep a clock, a running counter or `requestAnimationFrame`; precompute simulations and use a fixed seed. Keep the drawing buffer (`preserveDrawingBuffer`) and clear to transparent.
- Write colours as `"#rrggbb"` strings taken from `frame.md`; hex numbers like `0x3E7CC9` are invisible to `theme.py`.
- Lines you want seen are thin cylinders, batched with `InstancedMesh` when there are many. Labels are HTML elements moved to the projected screen position each frame, at least 32 px, hidden behind the camera and outside the caption band. Select them in CSS with `[id="…"]` / `[class~="…"]` because your id starts with a digit.
- Publish a build-ready promise at `window.__hf.buildReady["<id>"]` and a paused GSAP timeline whose length equals your frame.

## Math frames (math-kit.js) — only when your packet's note says `math`

Before writing, read `<skill>/references/math-visuals.md` (its "數學元件庫" section lists every component, parameter and gotcha) and copy `<skill>/assets/explainer/math_frame.example.html` into your own frame file, renaming its `FRAME_ID` placeholders to your composition id.
- `assets/lib/math-kit.js` is already in the project (the orchestrator put it there). Keep its script tag inside your `<template>`, after the two GSAP tags, and keep the empty `<frame_id>-math` mount inside `#root`.
- Write `PAL` in your frame file with the `frame.md` hex codes (ink, ink-soft, paper): theme.py recolours your file, never the library.
- Build components first, then schedule them at your Scene start times (frame seconds), in time order. Anything that must already be on screen at t = 0 (continuing the previous frame) uses `MathKit.NOW` instead of a time.
- Accents come only from the library (`accent: true`, `\hl{}`, `highlight()`, `answer()`); list those elements in your final report as usual.

## Timing and motion rules (from `motion-design` — these numbers are the defaults)

- Load GSAP inside your `<template>` with exactly these two tags (the version `index.html` uses; the hashes were checked against the CDN files):
  `<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js" integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2" crossorigin="anonymous"></script>`
  `<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/CustomEase.min.js" integrity="sha384-Sjkr6w0fFKkxtEQY7MVGUGYK7lNjV5adCOLTzv8eBXdW2xDCLMNz5mo+iXchMXTh" crossorigin="anonymous"></script>`
  Then `gsap.registerPlugin(CustomEase)` before creating the eases.
- Register one paused GSAP timeline on `window.__timelines["<your composition id>"]`; every tween has an explicit position taken from your shot list's Scene start times (frame-relative seconds). Prefer `fromTo()`.
- Style the composition root with **`#root` only** — never `#root[data-composition-id="…"]` (the attribute no longer matches after mounting; every variable on it silently disappears).
- Eases: CustomEase `enter` = `0.16,1,0.3,1`, `exit` = `0.6,0,0.9,0.35`, `move` = `0.65,0,0.35,1`; built-in fallbacks `expo.out` / `power3.in` / `power2.inOut` / `back.out(1.4)`; continuous rotation/flow `none`.
- Staggers: Chinese per-character ~0.045 s, per phrase ~0.09 s, list items ~0.2 s, dots/arrows ~0.06 s.
- Mask reveal ≈ 0.8 s: `overflow:hidden` wrapper with `data-layout-allow-overflow`, inner starts at **`yPercent: 135, rotation: 3`** (100 leaks a glyph corner when rotated). CJK line boxes `line-height` 1.15–1.25.
- A bar that grows alongside a counter: place each cell at the **inverse of the counter's ease** (power2.out → `1 - Math.sqrt(1 - y)`), never a stagger with its own ease.
- **A counter has landed before its number is spoken.** When a value counts up or down to the number a clause says, the count finishes no later than 0.5 s after that clause starts — otherwise the narration says "sixteen" while the screen still shows 17. Make one element per value and switch between them at fixed timeline positions; do not rewrite the text inside `onUpdate`, because a seek-driven render jumps straight to a time and can show the wrong value.
- **Paths drawn with a dash animation use `stroke-linecap: butt`.** At dash length 0 a `square` (or `round`) cap is still painted, so a small dot sits at the start point before the stroke begins.
- **Flip cards:** the front and back faces occupy the same spot, which `hyperframes check` reports as overlapping text (an error). Mark the container of each face with `data-layout-allow-overlap`; putting it on the frame's root does nothing.
- **Tilted boxes** (e.g. a square standing on a hypotenuse): rotate one wrapper element once, statically, and tween only the elements inside it. Tweening the rotated wrapper itself makes GSAP write a new transform that drops the rotation.
- Exits ≈ half the entrance. Reading holds: a short phrase holds ≥ 1 s after it settles.
- **Final hold:** the last ≥ 1 s has no new reveals and no layout movement. A slow ambient drift (≤ ~6 px over the hold) or a wave's phase drift may continue — that is not a violation.
- Deterministic only: no `Math.random()` (seeded function instead), no `Date`, no timers, no CSS transitions/keyframes. Continuous motion = a linear tween across the frame on the same timeline.
- `tl.set(..., 0)` never fires in the seek-driven render: set initial states with `gsap.set()` at build time or a `fromTo` at position 0; move any "switch at 0 s" to ≥ 0.05 s.
- Fonts: only files in `assets/fonts/` (`@font-face` for each family you name; no Google Fonts `@import`). Write the path from the project root, `assets/fonts/<file>`, as HyperFrames' contract asks of sub-compositions too. Latin face first, CJK face second in every stack; the CJK face is `GenSekiGothic` → `GenSekiGothic2TW-B.otf`. The orchestrator's `theme.py` later sets that one face for all text, so a symbol it lacks renders wrong: check unusual symbols (₂, ⁴, µ…) with `python-tools-python <skill>/scripts/subset_fonts.py --project <PROJECT_DIR> --check` and write e.g. N₂ as `N` + a smaller `2`. Files present: `<list>`.
- Bottom hairline at **y = <880> px**, top at **<3cqw>** — same in every frame. Name them `<frame-id>-hair-top` / `<frame-id>-hair-bottom` (id or class) and position them with `top:` in a rule selected by that name, so `unify_frames.py` can align them.

## Rules settled for this skill

Where `frame.md`, the preset or a general HyperFrames habit points elsewhere, these points win:

1. **Preview** — you must run `preview_frames.py --frame` (above). Apart from a registry `catalog` search through `hf_cli.py`, it is the only CLI you run.
2. **Ids** — keep the `<frame_id>-` prefix on every authored id. Because frame ids start with a digit, select them with `[id="…"]` / `[class~="…"]` in CSS and `document.getElementById()` (or the element itself) in JS; never pass `"#03-…"` strings to GSAP or `querySelector`. lint then reports `id_requires_css_escape` / `id_override_reduced_specificity` for every id — expected, not your error.
3. **Hero within 0.5 s** — means the frame is never empty: at t ≤ 0.5 s its ground and anchor element (the shared subject, the axis, the previous frame's final picture) are visible. The focal element itself reveals on its narration clause, even when that is the 2nd or 3rd clause. Only the film's very first frame must show the topic at t = 0 (it is the thumbnail).
4. **What you may read** — your packet, `frame.md`, this file, the shared asset files named above, the list of `assets/fonts/`, a neighbor frame read-only when Continuity names it, and for HyperFrames mechanics `<skills root>/hyperframes/SKILL.md`, `references/format.md` and `references/motion.md`. When your packet's note says `3D`, you may also read `<skill>/references/threejs-frames.md`, `<skills root>/hyperframes/references/three.md` and `<skill>/assets/explainer/three_scene.example.html`. When it says `math`, you may also read `<skill>/references/math-visuals.md`, `<skill>/assets/explainer/math_frame.example.html` and `assets/lib/math-kit.js`. Nothing else.
5. **Motion** — your Scene lines decide what appears when; `motion.md` and the timing rules below give the mechanics (eases, draw-ons, holds). An element that carries the point (evidence arrows, a result) stays on screen unless a Scene line removes it. The packet's `device` and `motion` lines name the intent; old packets may also carry `blueprint` / `rules` ids from the retired workflow: read them as plain notes, there is nothing to look up.
6. **Keep-out** — the number in this file (y ≤ <896>) is the limit; the hairline at <880> is a drawn line, not a second limit.
7. **Sidecars / report** — in your final message list every element that should take the accent (id or class and which mode), any geometry the next frame must continue from, and anything you could not resolve.
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_DISPATCH_CONTEXT_MD_20B2907B38

# code-animation-video/assets/explainer/frame-override.zh-TW.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/frame-override.zh-TW.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/frame-override.zh-TW.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_FRAME_OVERRIDE_ZH_TW_MD_3A67613594'

## Traditional Chinese override (this project — follow exactly; overrides anything above)

> Appended to `frame.md` by the orchestrator (template: code-animation-video `assets/explainer/frame-override.zh-TW.md`). Fill every `<…>`; delete a line only when the preset above has no such rule.

- **Language:** all on-screen text is Traditional Chinese (zh-TW), full-width punctuation. Never Simplified glyphs. Any CJK pairing the preset names (e.g. Noto Serif SC / Noto Sans SC / a Japanese face) does NOT apply.
- **CJK face:** `GenSekiGothic` → `assets/fonts/GenSekiGothic2TW-B.otf` (weight 700); declare it as `url("assets/fonts/GenSekiGothic2TW-B.otf")` (path from the project root, also inside `compositions/frames/`). Every font stack: the preset's Latin face first, `"GenSekiGothic"` second. `theme.py` later sets GenSekiGothic Bold for all text, so design for a bold gothic CJK look, not a light serif.
- **Type sizes:** display CJK 96–120 px at 1920 wide (≈ 5–6.25cqw), ≤ ~12 characters per line, letter-spacing 0 to 0.02em (no negative tracking for CJK), line-height 1.15–1.25. Labels never below **32 px**; no reading text below 28 px (`hyperframes check` floor). A preset's smaller chrome size (page numbers, tags) is raised to these floors or dropped.
- **Shapes:** a preset rule against circles, curves or rounded shapes applies to its cards, frames and bars only. Science and diagram subjects keep their real shape: `<the sun, molecules, planets, wheels, an eye…>`.
- **Colors:** author in the preset palette below; the orchestrator re-colors to the three-color theme (background / main / accent). The preset's "strictly two colors / no accent / no second hue" becomes: three theme colors, plus the content colors listed in `_dispatch_context.md` when color is the subject itself (`<none / e.g. a light spectrum>`). Gradients only where they are content (a spectrum, a glow that explains something), never as decoration.
- **Persistent chrome:** only the top and bottom hairlines (top `<3cqw>`, bottom y = `<880>` px) and the grid. `<Drop / keep>` the preset's page number and meta labels; if kept they follow the 32 px floor.
- **Palette during authoring:** paper `<#F0EBDE>` / `<#E6E0CE>`, ink `<#1F2BE0>`, ink-soft `<#5560E5>`. Do not invent other hex codes except the content colors above. Bright or glowing objects are filled with ink (paper becomes the dark background).
- **One focal point per frame.** Everything else waits until the narration reaches it.
- **Caption band:** the bottom 17% (y > `<896>` px) belongs to the captions; keep every element above it.
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_FRAME_OVERRIDE_ZH_TW_MD_3A67613594

# code-animation-video/assets/explainer/gen_prompts.example.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/gen_prompts.example.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/gen_prompts.example.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_GEN_PROMPTS_EXAMPLE_JSON_DE24D20ED7'
{
  "_comment": "One prompt per generated image (codex_images.py adds the no-logo/no-text guard rails and the theme colours). A value is a prompt string, or {\"prompt\", \"refs\": [project paths], \"style\"}. \"_style\" sets the look of every image; without it the default is photoreal. The first two come from a car explainer; the last two show a drawn style where a character sheet is generated first and then attached as a reference.",
  "_style": "Cinematic photo-illustration, photoreal, high contrast, sharp.",
  "hook-loop": "Cinematic wide 16:9 photo-illustration. A sleek low two-seat electric hypercar driving UPSIDE DOWN along the inside ceiling of a giant curved concrete loop track at night. Faint white air streaks pulled from under the car. Keep the right third of the frame mostly empty dark space for text overlay.",
  "hover-jets": "Cinematic wide 16:9 photo-illustration. A sleek electric hypercar hovering about one metre above a dark wet runway at night, short bright white jets of compressed air blasting down from four nozzles under the body and kicking up mist. Keep the top half of the frame mostly empty dark sky for text overlay.",
  "keeper-sheet": {
    "prompt": "Character sheet of one stocky middle-aged lighthouse keeper in a thick knitted sweater and a flat cap, short dark beard: front, side and back views on a plain background. Square 1:1.",
    "style": "Ink-wash illustration on textured rice paper, soft grey washes, a single warm amber accent."
  },
  "keeper-lamp": {
    "prompt": "The same keeper polishing the great lens at the top of the lighthouse at dusk. Wide 16:9, keep the right third quiet for text.",
    "style": "Ink-wash illustration on textured rice paper, soft grey washes, a single warm amber accent.",
    "refs": [
      "assets/images/gen/keeper-sheet.png"
    ]
  }
}
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_GEN_PROMPTS_EXAMPLE_JSON_DE24D20ED7

# code-animation-video/assets/explainer/math-kit.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/math-kit.js")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/math-kit.js" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MATH_KIT_JS_9E558C1BA8'
/*
  math-kit.js: math visuals for code-animation-video mode A frames.
  Number line, coordinate plane with linear / quadratic graphs and shifts, fraction bar, equation chain,
  geometry (point, segment, line, polygon, circle, angle mark, equal-length and parallel marks), bar chart,
  histogram, pie chart, probability tree and table, plus text, arrow and brace helpers.

  Setup (references/math-visuals.md is the full guide):
    1. The orchestrator copies this file to <project>/assets/lib/math-kit.js before dispatch.
    2. Inside the frame's own <template>, after the two GSAP tags:
         <script src="assets/lib/math-kit.js"></script>
       and one empty mount element inside #root:  <div id="FRAME_ID-math"></div>
    3. In the frame script, with the frame.md source colours written in the FRAME file (theme.py recolours
       frame files only, never this library):
         const mk = MathKit.stage({ id: ID, tl, colors: { ink: "#1F2BE0", soft: "#5560E5", paper: "#F0EBDE" } });
    4. Build components, then schedule them with frame-local seconds, in time order:
         const nl = mk.numberLine({ x: 160, y: 420, width: 1600, min: -5, max: 5 });
         nl.show(C[0] + 0.1).interval(C[1], 2, Infinity, { openFrom: true, accent: true, label: "x > 2" });

  Rules this file keeps: every element starts hidden and appears only through a method call; every tween sits
  on the given paused timeline with an explicit position (seek-safe, no clocks, no random); colours come from
  `colors`, the accent only through accent-* classes that theme.py styles; shapes live in one SVG layer marked
  data-layout-ignore, all text is HTML (so hyperframes check measures it); ids carry the frame id prefix.
  Coordinates are frame pixels (1920x1080, y down). Original code for this skill (no third-party source).
*/
(function () {
  "use strict";
  if (window.MathKit) return;
  const NS = "http://www.w3.org/2000/svg";
  const STYLE_ID = "mathkit-style";
  const CSS = [
    ".mk-layer{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}",
    ".mk-t{position:absolute;white-space:nowrap;line-height:1.2;letter-spacing:0}",
    ".mk-frac{display:inline-flex;flex-direction:column;align-items:stretch;vertical-align:middle;text-align:center;font-size:max(.8em,28px);line-height:1.08;margin:0 .1em}",
    ".mk-num{padding:0 .14em .04em}",
    ".mk-den{padding:.06em .14em 0;border-top:max(.07em,3px) solid currentColor}",
    ".mk-rad{border-top:max(.07em,3px) solid currentColor;padding:0 .08em}",
    ".mk-t sup,.mk-t sub,.mk-eq sup,.mk-eq sub,.mk-cell sup,.mk-cell sub{font-size:max(.6em,28px);line-height:0;position:relative;vertical-align:baseline}",
    ".mk-t sup,.mk-eq sup,.mk-cell sup{top:-.6em}",
    ".mk-t sub,.mk-eq sub,.mk-cell sub{top:.3em}",
    ".mk-cancel{text-decoration:line-through;text-decoration-thickness:max(.08em,3px)}",
    ".mk-eq{position:absolute;left:0;width:100%;white-space:nowrap}",
    ".mk-eqside{position:absolute;top:0;height:100%;display:flex;align-items:center}",
    ".mk-eqpart{display:inline-flex;align-items:center;justify-content:center;height:100%;white-space:nowrap}",
    ".mk-cell{position:absolute;display:flex;align-items:center;justify-content:center;white-space:nowrap;border-radius:.16em}"
  ].join("\n");

  // ---------- pure helpers ----------
  const num = (v, d) => (typeof v === "number" && !isNaN(v) ? v : d);
  const isFin = (v) => typeof v === "number" && isFinite(v);
  function fmt(v) {
    if (typeof v === "string") return v;
    return String(Math.round(v * 100) / 100).replace("-", "−");
  }
  const clean = (v) => Math.round(v * 1e9) / 1e9;

  const SYM = { pi: "π", times: "×", div: "÷", pm: "±", le: "≤", ge: "≥", ne: "≠", approx: "≈", angle: "∠",
    triangle: "△", parallel: "∥", perp: "⊥", cong: "≅", sim: "∽", deg: "°", cdot: "·", infty: "∞",
    Rightarrow: "⇒", therefore: "∴", because: "∵", cdots: "⋯" };
  const ESC = { "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" };

  /* Mini TeX -> HTML. \frac{a}{b}  \sqrt{x}  x^2 x^{10} a_1  \hl{term} (accent)  \cancel{x}  \pi \times \le \cdots
     Plain "-" becomes the minus sign, "*" becomes ×, "<=" ">=" "!=" become ≤ ≥ ≠, three or more dots become
     the math ellipsis ⋯ (2026-11-28: the math check forbids "..." on screen). Unicode can be typed directly. */
  function tex(src) {
    src = String(src == null ? "" : src);
    let i = 0, out = "";
    const skip = () => { while (src[i] === " ") i++; };
    function group() {
      skip();
      if (src[i] !== "{") { const c = src[i] || ""; i++; return c; }
      let depth = 0;
      const start = i + 1;
      for (; i < src.length; i++) {
        const c = src[i];
        if (c === "\\") { i++; continue; }
        if (c === "{") depth++;
        else if (c === "}" && --depth === 0) { const s = src.slice(start, i); i++; return s; }
      }
      throw new Error("MathKit.tex: missing } in " + src);
    }
    while (i < src.length) {
      const c = src[i];
      if (c === "\\") {
        const m = /^[A-Za-z]+/.exec(src.slice(i + 1));
        if (!m) {
          const ch = src[i + 1] || "";
          i += 2;
          out += ch === "," ? " " : ESC[ch] || ch;
          continue;
        }
        const name = m[0];
        i += 1 + name.length;
        if (name === "frac") {
          const a = group(), b = group();
          out += '<span class="mk-frac"><span class="mk-num">' + tex(a) + '</span><span class="mk-den">' + tex(b) + "</span></span>";
        } else if (name === "sqrt") out += '<span class="mk-sqrt">√<span class="mk-rad">' + tex(group()) + "</span></span>";
        else if (name === "hl") out += '<span class="mk-hl accent-text">' + tex(group()) + "</span>";
        else if (name === "cancel") out += '<span class="mk-cancel">' + tex(group()) + "</span>";
        else if (name in SYM) out += SYM[name];
        else throw new Error("MathKit.tex: unknown command \\" + name + " in " + src);
        continue;
      }
      if (c === "^" || c === "_") {
        i++;
        const g = tex(group());
        out += c === "^" ? "<sup>" + g + "</sup>" : "<sub>" + g + "</sub>";
        continue;
      }
      if (c === "{") { out += tex(group()); continue; }
      if (src.substr(i, 3) === "...") {
        while (src[i] === ".") i++;
        out += "⋯";
        continue;
      }
      const two = src.substr(i, 2);
      if (two === "<=" || two === ">=" || two === "!=") {
        out += two === "<=" ? "≤" : two === ">=" ? "≥" : "≠";
        i += 2;
        continue;
      }
      out += c === "-" ? "−" : c === "*" ? "×" : ESC[c] || c;
      i++;
    }
    return out;
  }

  // Split "lhs = rhs" at the first top-level relation (= < > <= >= != ≤ ≥ ≠ ≈ \le \ge \ne \approx).
  function splitRel(s) {
    let depth = 0;
    for (let i = 0; i < s.length; i++) {
      const c = s[i];
      if (c === "{") depth++;
      else if (c === "}") depth--;
      if (depth) continue;
      if (c === "\\") {
        const m = /^\\(le|ge|ne|approx)(?![A-Za-z])/.exec(s.slice(i));
        if (m) return [s.slice(0, i), m[0], s.slice(i + m[0].length)];
        const n = /^\\[A-Za-z]+/.exec(s.slice(i));
        i += n ? n[0].length - 1 : 1;
        continue;
      }
      for (const r of ["<=", ">=", "!="]) if (s.startsWith(r, i)) return [s.slice(0, i), r, s.slice(i + 2)];
      if ("=<>≤≥≠≈".includes(c)) return [s.slice(0, i), c, s.slice(i + 1)];
    }
    return null;
  }

  const geo = {
    dist: (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]),
    mid: (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2],
    lerp: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t],
    // degrees measured the math way (counter-clockwise from +x on screen)
    polar: (o, r, deg) => [o[0] + r * Math.cos(deg * Math.PI / 180), o[1] - r * Math.sin(deg * Math.PI / 180)],
    intersect(a, b, c, d) {
      const ux = b[0] - a[0], uy = b[1] - a[1], vx = d[0] - c[0], vy = d[1] - c[1];
      const den = ux * vy - uy * vx;
      if (Math.abs(den) < 1e-9) return null;
      const t = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / den;
      return [a[0] + ux * t, a[1] + uy * t];
    },
    foot(p, a, b) {
      const ux = b[0] - a[0], uy = b[1] - a[1], t = ((p[0] - a[0]) * ux + (p[1] - a[1]) * uy) / (ux * ux + uy * uy);
      return [a[0] + ux * t, a[1] + uy * t];
    }
  };
  const P2 = (p) => (Array.isArray(p) ? p : [p.x, p.y]);
  const ptsPath = (pts, closed) =>
    pts.map((p, k) => (k ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ") + (closed ? " Z" : "");
  function ptsLen(pts, closed) {
    let L = 0;
    for (let k = 1; k < pts.length; k++) L += geo.dist(pts[k - 1], pts[k]);
    if (closed && pts.length > 2) L += geo.dist(pts[pts.length - 1], pts[0]);
    return L;
  }
  function quadPts(a, c, b, n) {
    const out = [];
    n = n || 24;
    for (let k = 0; k <= n; k++) {
      const t = k / n, u = 1 - t;
      out.push([u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]]);
    }
    return out;
  }
  function trimEnd(pts, len) {
    const out = pts.slice();
    while (out.length > 1 && len > 0) {
      const a = out[out.length - 2], b = out[out.length - 1], s = geo.dist(a, b);
      if (s > len) { out[out.length - 1] = geo.lerp(a, b, (s - len) / s); break; }
      out.pop();
      len -= s;
    }
    return out;
  }
  const trimBoth = (pts, a, b) => trimEnd(trimEnd(pts, b).reverse(), a).reverse();
  function niceStep(max) {
    if (!(max > 0)) return 1;
    const raw = max / 5, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    for (const m of [1, 2, 5, 10]) if (m * mag >= raw) return m * mag;
    return 10 * mag;
  }
  function linLabel(m, b) {
    m = clean(m); b = clean(b);
    if (m === 0) return "y = " + fmt(b);
    let s = "y = " + (m === 1 ? "" : m === -1 ? "-" : fmt(m)) + "x";
    if (b) s += (b > 0 ? " + " : " - ") + fmt(Math.abs(b));
    return s;
  }
  function quadLabel(a, h, k) {
    a = clean(a); h = clean(h); k = clean(k);
    let s = "y = " + (a === 1 ? "" : a === -1 ? "-" : fmt(a));
    s += h === 0 ? "x^2" : "(x " + (h > 0 ? "- " : "+ ") + fmt(Math.abs(h)) + ")^2";
    if (k) s += (k > 0 ? " + " : " - ") + fmt(Math.abs(k));
    return s;
  }
  const pairLabel = (a, b) => "(" + fmt(clean(a)) + ", " + fmt(clean(b)) + ")";
  const ANCHOR = { c: [-50, -50], l: [0, -50], r: [-100, -50], t: [-50, 0], b: [-50, -100],
    tl: [0, 0], tr: [-100, 0], bl: [0, -100], br: [-100, -100] };
  // label position around a point: n s e w ne nw se sw -> [x, y, anchor]
  function place(x, y, pos, d) {
    const k = d * 0.72;
    switch (pos) {
      case "n": return [x, y - d, "b"];
      case "s": return [x, y + d, "t"];
      case "e": return [x + d, y, "l"];
      case "w": return [x - d, y, "r"];
      case "nw": return [x - k, y - k, "br"];
      case "se": return [x + k, y + k, "tl"];
      case "sw": return [x - k, y + k, "tr"];
      default: return [x + k, y - k, "bl"];
    }
  }

  // ---------- stage ----------
  function stage(o) {
    if (!o || !o.id || !o.tl) throw new Error("MathKit.stage needs { id, tl, colors }");
    const col = o.colors || {};
    if (!col.ink || !col.paper)
      throw new Error("MathKit.stage: colors.ink and colors.paper are required; write the frame.md hex codes in the frame file so theme.py recolours them");
    const C = { ink: col.ink, soft: col.soft || col.ink, paper: col.paper };
    const tl = o.tl, ID = o.id, W = o.width || 1920, H = o.height || 1080;
    const mount = o.mount || document.getElementById(ID + "-math");
    if (!mount) throw new Error('MathKit.stage: add <div id="' + ID + '-math"></div> inside #root');
    if (!document.getElementById(STYLE_ID)) {
      const s = document.createElement("style");
      s.id = STYLE_ID;
      s.textContent = CSS;
      document.head.appendChild(s);
    }
    Object.assign(mount.style, { position: "absolute", left: "0px", top: "0px", width: W + "px", height: H + "px", pointerEvents: "none" });
    let seq = 0;
    const uid = (k) => ID + "-mk" + ++seq + (k ? "-" + k : "");

    function svgNode(tag, attrs, parent) {
      const e = document.createElementNS(NS, tag);
      for (const k in attrs) if (attrs[k] != null && attrs[k] !== false) e.setAttribute(k, attrs[k]);
      if (parent) parent.appendChild(e);
      return e;
    }
    const svg = svgNode("svg", { id: uid("svg"), width: W, height: H, viewBox: "0 0 " + W + " " + H, "data-layout-ignore": "" }, mount);
    svg.style.cssText = "position:absolute;left:0;top:0;overflow:visible";
    const layer = document.createElement("div");
    layer.id = uid("txt");
    layer.className = "mk-layer";
    mount.appendChild(layer);

    let enter = "expo.out", move = "power2.inOut";
    if (window.CustomEase) {
      gsap.registerPlugin(window.CustomEase);
      enter = window.CustomEase.create("mk-enter", "0.16,1,0.3,1");
      move = window.CustomEase.create("mk-move", "0.65,0,0.35,1");
    }

    // every reveal is a fromTo with immediateRender:false; the hidden start state is set at build time.
    // A time of MathKit.NOW (or anything derived from it, e.g. NOW + 0.3) applies the end state at build time
    // instead: the element is already there at t = 0 (first-frame thumbnail, continuing the previous frame).
    const now = (t) => t < -1000;
    function tw(el, from, to, t) {
      if (now(t)) { const v = Object.assign({}, to); delete v.duration; delete v.ease; delete v.immediateRender; delete v.smoothOrigin; gsap.set(el, v); }
      else tl.fromTo(el, from, Object.assign({ immediateRender: false }, to), t);
    }
    const A = {
      fade(el, t, d, to) { tw(el, { opacity: 0 }, { opacity: to == null ? 1 : to, duration: num(d, 0.5), ease: enter }, t); },
      rise(el, t, d, dy) { tw(el, { opacity: 0, y: num(dy, 20) }, { opacity: 1, y: 0, duration: num(d, 0.55), ease: enter }, t); },
      pop(el, t, d) {
        tw(el, { opacity: 0, scale: 0.3, transformOrigin: "50% 50%" },
          { opacity: 1, scale: 1, transformOrigin: "50% 50%", smoothOrigin: false, duration: num(d, 0.45), ease: "back.out(2)" }, t);
      },
      draw(el, t, d) {
        const L = +el.getAttribute("data-len");
        tw(el, { strokeDashoffset: L + 1 }, { strokeDashoffset: 0, duration: num(d, 0.8), ease: enter }, t);
      },
      to(el, t, vars) {
        if (now(t)) { const v = Object.assign({}, vars); delete v.duration; delete v.ease; gsap.set(el, v); }
        else tl.to(el, Object.assign({ duration: 0.5, ease: move }, vars), t);
      }
    };
    const hidden = (el) => { gsap.set(el, { opacity: 0 }); return el; };
    const grp = (parent) => svgNode("g", { id: uid() }, parent || svg);

    // a drawable stroke: solid lines are revealed by drawing, dashed ones by fading
    function strokePath(parent, pts, p) {
      p = p || {};
      const L = ptsLen(pts, p.closed);
      const e = svgNode("path", { id: uid(), d: ptsPath(pts, p.closed), fill: "none", stroke: p.color || C.ink,
        "stroke-width": p.w || 5, "stroke-opacity": p.opacity, "stroke-linecap": "butt", "stroke-linejoin": "round",
        "stroke-dasharray": p.dash, class: p.cls, "data-len": L.toFixed(1) }, parent);
      if (p.dash) hidden(e);
      else gsap.set(e, { strokeDasharray: L + " " + (L + 2), strokeDashoffset: L + 1 });
      return e;
    }
    const reveal = (e, t, d) => (e.getAttribute("stroke-dasharray") ? A.fade(e, t, d) : A.draw(e, t, d));
    function head(parent, tip, ang, p) {
      p = p || {};
      const s = p.size || 24, c = Math.cos(ang), sn = Math.sin(ang), hw = s * 0.48;
      const b = [tip[0] - s * c, tip[1] - s * sn];
      const pts = [tip, [b[0] - hw * sn, b[1] + hw * c], [b[0] + hw * sn, b[1] - hw * c]];
      return hidden(svgNode("path", { id: uid(), d: ptsPath(pts, true), fill: p.color || C.ink, class: p.cls }, parent));
    }
    function text(x, y, s, p) {
      p = p || {};
      const e = document.createElement("div");
      e.id = uid("t");
      e.className = "mk-t" + (p.accent ? " accent-" + p.accent : "") + (p.cls ? " " + p.cls : "");
      let css = "left:" + x.toFixed(1) + "px;top:" + y.toFixed(1) + "px;font-size:" + (p.size || 40) + "px;color:" + (p.color || C.ink);
      if (p.bg) css += ";background:" + C.paper + ";padding:0 .2em;border-radius:.16em";
      if (p.accent === "block") css += ";padding:.06em .32em;border-radius:.2em";
      e.style.cssText = css;
      e.innerHTML = tex(s);
      (p.parent || layer).appendChild(e);
      const an = ANCHOR[p.anchor || "c"] || ANCHOR.c;
      gsap.set(e, { xPercent: an[0], yPercent: an[1], opacity: 0 });
      return e;
    }
    // highlight a text element: an accent copy fades in on top, the original fades out (no doubled text)
    // (the copy and the original cross-fade on purpose, so the copy carries data-layout-allow-overlap)
    function accentCopy(el, mode, t, owner) {
      const ov = el.cloneNode(true);
      ov.id = uid("hl");
      ov.setAttribute("data-layout-allow-overlap", "");
      ov.classList.add("accent-" + mode);
      ov.querySelectorAll(".mk-hl").forEach((n) => n.classList.remove("accent-text"));
      if (mode === "block") { ov.style.padding = ".06em .32em"; ov.style.borderRadius = ".2em"; }
      el.parentNode.insertBefore(ov, el.nextSibling);
      gsap.set(ov, { opacity: 0 });
      A.fade(ov, t, 0.4);
      A.to(el, t, { opacity: 0, duration: 0.25 });
      if (owner) { owner.nodes = owner.nodes.filter((n) => n !== el); owner.nodes.push(ov); }
      return ov;
    }
    function handle(nodes) {
      const me = { nodes: nodes.filter(Boolean) };
      me.hide = function (t, d) { A.to(me.nodes, t, { opacity: 0, duration: num(d, 0.4) }); return me; };
      me.dim = function (t, to, d) { A.to(me.nodes, t, { opacity: num(to, 0.35), duration: num(d, 0.5) }); return me; };
      return me;
    }

    // ---------- text, arrow, brace, dot ----------
    function textItem(x, y, s, p) {
      p = p || {};
      const me = handle([]);
      me.el = text(x, y, s, p);
      me.nodes.push(me.el);
      me.show = function (t, mode, d) {
        mode = mode || p.mode || "rise";
        if (mode === "pop") A.pop(me.el, t, d); else if (mode === "fade") A.fade(me.el, t, d); else A.rise(me.el, t, d);
        return me;
      };
      me.highlight = function (t, mode) { me.el = accentCopy(me.el, mode || "text", t, me); return me; };
      me.swap = function (t, s2, q) {
        const e2 = text(x, y, s2, Object.assign({}, p, q));
        e2.setAttribute("data-layout-allow-overlap", "");
        A.to(me.el, t, { opacity: 0, duration: 0.3 });
        A.fade(e2, t + 0.2, 0.4);
        me.nodes = me.nodes.filter((n) => n !== me.el).concat([e2]);
        me.el = e2;
        return me;
      };
      return me;
    }
    function arrow(P, Q, p) {
      p = p || {};
      P = P2(P); Q = P2(Q);
      const g = grp();
      let pts = [P, Q];
      if (p.bend) {
        const M = geo.mid(P, Q), L0 = geo.dist(P, Q), nr = [(Q[1] - P[1]) / L0, -(Q[0] - P[0]) / L0];
        pts = quadPts(P, [M[0] + nr[0] * p.bend * 2, M[1] + nr[1] * p.bend * 2], Q, 32);
      }
      const last = pts[pts.length - 2], ang = Math.atan2(Q[1] - last[1], Q[0] - last[0]), hs = num(p.head, 24);
      const color = p.soft ? C.soft : C.ink;
      const e = strokePath(g, trimEnd(pts, hs * 0.7), { w: num(p.width, 5), color, cls: p.accent ? "accent-stroke" : null });
      const hd = head(g, Q, ang, { size: hs, color, cls: p.accent ? "accent-text" : null });
      const me = handle([e, hd]);
      me.show = function (t, d) { d = num(d, 0.6); A.draw(e, t, d); A.pop(hd, t + d * 0.85, 0.25); return me; };
      return me;
    }
    function makeBrace(x1, x2, y0, p) {
      p = p || {};
      const s = p.above ? -1 : 1, q = num(p.depth, 26) * s, m = (x1 + x2) / 2;
      const r = Math.min(Math.abs(q) / 2, (x2 - x1) / 4), yq = y0 + q / 2;
      const pts = [].concat(quadPts([x1, y0], [x1, yq], [x1 + r, yq], 8), quadPts([m - r, yq], [m, yq], [m, y0 + q], 8),
        quadPts([m, y0 + q], [m, yq], [m + r, yq], 8), quadPts([x2 - r, yq], [x2, yq], [x2, y0], 8));
      const e = strokePath(grp(), pts, { w: 4, cls: p.accent ? "accent-stroke" : null });
      const L = p.text != null ? text(m, y0 + q + 12 * s, p.text, { size: num(p.size, 38), anchor: s > 0 ? "t" : "b", accent: p.accent ? "text" : null }) : null;
      const me = handle([e, L]);
      me.show = function (t, d) { A.draw(e, t, num(d, 0.5)); if (L) A.rise(L, t + 0.25, 0.4, 10 * s); return me; };
      return me;
    }
    function dot(P, p) {
      p = p || {};
      P = P2(P);
      const c = hidden(svgNode("circle", { id: uid(), cx: P[0], cy: P[1], r: num(p.r, 10), fill: C.ink, class: p.accent ? "accent-text" : null }, grp()));
      let L = null;
      if (p.label) {
        const q = place(P[0], P[1], p.labelPos || "ne", num(p.labelGap, 30));
        L = text(q[0], q[1], p.label, { size: num(p.size, 40), anchor: q[2], accent: p.accent ? "text" : null });
      }
      const me = handle([c, L]);
      me.at = P;
      me.show = function (t) { A.pop(c, t, 0.4); if (L) A.rise(L, t + 0.12, 0.4, 10); return me; };
      return me;
    }

    // ---------- number line ----------
    function numberLine(o) {
      o = o || {};
      const x = num(o.x, 160), y = num(o.y, 420), w = num(o.width, 1600), min = num(o.min, -5), max = num(o.max, 5);
      const step = num(o.step, 1), lstep = num(o.labelStep, step), size = num(o.size, 36), pad = num(o.pad, 60);
      const X = (v) => x + pad + (v - min) / (max - min) * (w - 2 * pad);
      const g = grp(), base = grp(g), mid = grp(g), top = grp(g), end = x + w;
      const axis = strokePath(base, [[x, y], [end - 6, y]], { w: 5 });
      const ah = head(base, [end, y], 0);
      const ticks = [], labels = [];
      const N = Math.round((max - min) / step);
      for (let k = 0; k <= N; k++) {
        const v = clean(min + k * step), vx = X(v), r = v / lstep;
        ticks.push(strokePath(base, [[vx, y - 15], [vx, y + 15]], { w: 4 }));
        if (o.labels !== false && Math.abs(r - Math.round(r)) < 1e-6)
          labels.push(text(vx, y + 30, o.format ? o.format(v) : fmt(v), { size, anchor: "t" }));
      }
      const me = handle([axis, ah].concat(ticks, labels));
      me.X = X;
      me.y = y;
      me.show = function (t, d) {
        d = num(d, 0.9);
        A.draw(axis, t, d);
        A.pop(ah, t + d * 0.85, 0.3);
        ticks.forEach((e, k) => A.draw(e, t + 0.1 + k * d * 0.6 / ticks.length, 0.25));
        labels.forEach((e, k) => A.rise(e, t + 0.25 + k * d * 0.6 / Math.max(1, labels.length), 0.4, 10));
        return me;
      };
      me.point = function (t, v, p) {
        p = p || {};
        const vx = X(v), yy = y - num(p.lift, 0);
        const c = hidden(svgNode("circle", { id: uid(), cx: vx, cy: yy, r: num(p.r, 13), fill: p.open ? C.paper : C.ink, stroke: C.ink,
          "stroke-width": p.open ? 5 : 0, class: p.accent ? (p.open ? "accent-stroke" : "accent-text") : null }, top));
        A.pop(c, t, 0.4);
        me.nodes.push(c);
        if (p.label != null && p.label !== false) {
          const q = place(vx, yy, p.labelPos || "n", num(p.labelGap, 40));
          const L = text(q[0], q[1], p.label === true ? fmt(v) : p.label, { size: num(p.size, size + 4), anchor: q[2], accent: p.accent ? "text" : null, bg: true });
          A.rise(L, t + 0.12, 0.45, 10);
          me.nodes.push(L);
        }
        return me;
      };
      me.interval = function (t, a, b, p) {
        p = p || {};
        const lift = num(p.lift, 0), yy = y - lift, d = num(p.d, 0.8), fa = isFin(a), fb = isFin(b);
        const xa = fa ? X(a) : x + 8, xb = fb ? X(b) : end - (lift ? 8 : 30);
        const cls = p.accent ? "accent-stroke" : null;
        const pts = !fa && fb ? [[xb, yy], [xa, yy]] : [[xa, yy], [xb, yy]];
        const band = strokePath(mid, pts, { w: num(p.width, 12), cls });
        reveal(band, t + 0.15, d);
        me.nodes.push(band);
        if (lift) {
          [[fa, xa], [fb, xb]].forEach((q) => {
            if (!q[0]) return;
            const dl = strokePath(mid, [[q[1], yy], [q[1], y]], { w: 4, cls });
            A.draw(dl, t, 0.3);
            me.nodes.push(dl);
          });
          if (!fa || !fb) {
            const right = pts[1][0] > pts[0][0];
            const hd = head(mid, [pts[1][0] + (right ? 22 : -22), yy], right ? 0 : Math.PI, { size: 30, cls: p.accent ? "accent-text" : null });
            A.pop(hd, t + 0.15 + d * 0.85, 0.3);
            me.nodes.push(hd);
          }
        }
        if (fa) me.point(t, a, { open: !!p.openFrom, accent: p.accent, lift });
        if (fb) me.point(t, b, { open: !!p.openTo, accent: p.accent, lift });
        if (p.label) {
          const L = text((xa + xb) / 2, yy - 52, p.label, { size: num(p.size, size + 4), anchor: "b", accent: p.accent ? "text" : null, bg: true });
          A.rise(L, t + 0.15 + d * 0.6, 0.45, 10);
          me.nodes.push(L);
        }
        return me;
      };
      me.jump = function (t, a, b, p) {
        p = p || {};
        const x1 = X(a), x2 = X(b), d = num(p.d, 0.7), yy = y - 20;
        const hgt = num(p.height, Math.min(110, Math.abs(x2 - x1) * 0.28 + 30));
        const cp = [(x1 + x2) / 2, yy - 2 * hgt];
        const pts = quadPts([x1, yy], cp, [x2, yy], 32);
        const cls = p.accent ? "accent-stroke" : null;
        const arc = strokePath(mid, trimBoth(pts, 4, 16), { w: 5, cls });
        const hd = head(mid, [x2, yy], Math.atan2(yy - cp[1], x2 - cp[0]), { cls: p.accent ? "accent-text" : null });
        A.draw(arc, t, d);
        A.pop(hd, t + d * 0.85, 0.25);
        me.nodes.push(arc, hd);
        if (p.label) {
          const L = text(cp[0], yy - hgt - 14, p.label, { size: num(p.size, size + 4), anchor: "b", bg: true, accent: p.accent ? "text" : null });
          A.rise(L, t + d * 0.5, 0.4, 10);
          me.nodes.push(L);
        }
        return me;
      };
      return me;
    }

    // ---------- coordinate plane ----------
    function plane(o) {
      o = o || {};
      const x = num(o.x, 360), y = num(o.y, 110), w = num(o.width, 720), h = num(o.height, 720);
      const xmin = num(o.xmin, -5), xmax = num(o.xmax, 5), ymin = num(o.ymin, -5), ymax = num(o.ymax, 5);
      const xs = num(o.xstep, num(o.step, 1)), ys = num(o.ystep, num(o.step, 1));
      const xl = num(o.xLabelStep, num(o.labelStep, xs)), yl = num(o.yLabelStep, num(o.labelStep, ys)), size = num(o.size, 32);
      const ux = w / (xmax - xmin), uy = h / (ymax - ymin), rx = xmax - xmin, ry = ymax - ymin;
      if (Math.abs(ux - uy) > 0.5 && !o.stretch)
        console.warn("MathKit.plane " + ID + ": x unit " + ux.toFixed(1) + " px != y unit " + uy.toFixed(1) + " px (pass stretch: true if intended)");
      const PX = (v) => x + (v - xmin) * ux, PY = (v) => y + (ymax - v) * uy;
      const axY = ymin <= 0 && ymax >= 0 ? PY(0) : PY(ymin), axX = xmin <= 0 && xmax >= 0 ? PX(0) : PX(xmin);
      const g = grp(), gridG = grp(g), base = grp(g);
      const clip = svgNode("clipPath", { id: uid("clip") }, g);
      svgNode("rect", { x, y, width: w, height: h }, clip);
      const box = svgNode("g", { id: uid(), "clip-path": "url(#" + clip.id + ")" }, g);
      const top = grp(g);
      let gd = "", td = "";
      const labels = [];
      for (let k = Math.ceil(xmin / xs - 1e-9); k * xs <= xmax + 1e-9; k++) {
        const px = PX(clean(k * xs));
        if (Math.abs(px - axX) > 0.5) gd += "M" + px.toFixed(1) + " " + y + " V" + (y + h) + " ";
      }
      for (let k = Math.ceil(ymin / ys - 1e-9); k * ys <= ymax + 1e-9; k++) {
        const py = PY(clean(k * ys));
        if (Math.abs(py - axY) > 0.5) gd += "M" + x + " " + py.toFixed(1) + " H" + (x + w) + " ";
      }
      for (let k = Math.ceil(xmin / xl - 1e-9); k * xl <= xmax + 1e-9; k++) {
        const v = clean(k * xl), px = PX(v);
        if (v === 0 && axX === PX(0)) continue;
        td += "M" + px.toFixed(1) + " " + (axY - 8).toFixed(1) + " V" + (axY + 8).toFixed(1) + " ";
        if (o.labels !== false) labels.push(text(px, axY + 14, fmt(v), { size, anchor: "t" }));
      }
      for (let k = Math.ceil(ymin / yl - 1e-9); k * yl <= ymax + 1e-9; k++) {
        const v = clean(k * yl), py = PY(v);
        if (v === 0 && axY === PY(0)) continue;
        td += "M" + (axX - 8).toFixed(1) + " " + py.toFixed(1) + " H" + (axX + 8).toFixed(1) + " ";
        if (o.labels !== false) labels.push(text(axX - 14, py, fmt(v), { size, anchor: "r" }));
      }
      if (axX === PX(0) && axY === PY(0) && o.origin !== false) labels.push(text(axX - 12, axY + 10, "O", { size, anchor: "tr" }));
      const ext = 34;
      labels.push(text(x + w + ext + 4, axY + 10, o.xName || "x", { size: size + 4, anchor: "tl" }));
      labels.push(text(axX + 16, y - ext + 6, o.yName || "y", { size: size + 4, anchor: "l" }));
      const grid = o.grid !== false && gd
        ? hidden(svgNode("path", { id: uid(), d: gd.trim(), fill: "none", stroke: C.ink, "stroke-width": 2, "stroke-opacity": 0.22 }, gridG)) : null;
      const ticks = td ? hidden(svgNode("path", { id: uid(), d: td.trim(), fill: "none", stroke: C.ink, "stroke-width": 4 }, base)) : null;
      const xAxis = strokePath(base, [[x - 14, axY], [x + w + ext - 8, axY]], { w: 4 });
      const yAxis = strokePath(base, [[axX, y + h + 14], [axX, y - ext + 8]], { w: 4 });
      const hx = head(base, [x + w + ext, axY], 0, { size: 22 }), hy = head(base, [axX, y - ext], -Math.PI / 2, { size: 22 });
      const me = handle([grid, ticks, xAxis, yAxis, hx, hy].concat(labels));
      me.toPx = (xv, yv) => [PX(xv), PY(yv)];
      me.unit = [ux, uy];
      me.show = function (t, d) {
        d = num(d, 1);
        if (grid) A.fade(grid, t, 0.6);
        A.draw(xAxis, t + 0.1, d);
        A.draw(yAxis, t + 0.1, d);
        A.pop(hx, t + 0.1 + d * 0.85, 0.3);
        A.pop(hy, t + 0.1 + d * 0.85, 0.3);
        if (ticks) A.fade(ticks, t + 0.3, 0.4);
        labels.forEach((e, k) => A.fade(e, t + 0.35 + k * 0.5 / labels.length, 0.35));
        return me;
      };
      me.point = function (t, xv, yv, p) {
        p = p || {};
        const X0 = PX(xv), Y0 = PY(yv);
        let t1 = t;
        if (p.guides) {
          const g1 = strokePath(top, [[X0, Y0], [X0, axY]], { w: 3, color: C.soft, dash: "10 10" });
          const g2 = strokePath(top, [[X0, Y0], [axX, Y0]], { w: 3, color: C.soft, dash: "10 10" });
          A.fade(g1, t, 0.4);
          A.fade(g2, t, 0.4);
          me.nodes.push(g1, g2);
          t1 = t + 0.25;
        }
        const c = hidden(svgNode("circle", { id: uid(), cx: X0, cy: Y0, r: num(p.r, 12), fill: C.ink, class: p.accent ? "accent-text" : null }, top));
        A.pop(c, t1, 0.4);
        me.nodes.push(c);
        if (p.label !== false) {
          const s = typeof p.label === "string" ? p.label : (p.name || "") + pairLabel(xv, yv);
          const q = place(X0, Y0, p.labelPos || "ne", num(p.labelGap, 30));
          const L = text(q[0], q[1], s, { size: num(p.size, 34), anchor: q[2], bg: true, accent: p.accent ? "text" : null });
          A.rise(L, t1 + 0.12, 0.4, 10);
          me.nodes.push(L);
        }
        return me;
      };
      // f is drawn left to right by widening a clip rectangle; it is sampled well past the box so a later
      // shift() never runs out of curve. Returns a graph handle for shift().
      me.plot = function (t, f, p) {
        p = p || {};
        const d = num(p.d, 1.2), from = num(p.from, xmin - rx * 0.5), to = num(p.to, xmax + rx * 0.5), n = num(p.samples, 400);
        const lo = ymin - ry, hi = ymax + ry, segs = [];
        let cur = null;
        for (let k = 0; k <= n; k++) {
          const xv = from + (to - from) * k / n, yv = f(xv);
          if (!isFin(yv) || yv < lo || yv > hi) { cur = null; continue; }
          if (!cur) segs.push((cur = []));
          cur.push([PX(xv), PY(yv)]);
        }
        const dd = segs.filter((s) => s.length > 1).map((s) => ptsPath(s)).join(" ");
        const mv = svgNode("g", { id: uid() }, box);
        const rc = svgNode("clipPath", { id: uid("clip") }, mv);
        const left = PX(from) - 10, L0 = Math.max(0, x - left), L1 = Math.min(PX(to), x + w) - left + 4;
        const R = svgNode("rect", { x: left, y: PY(hi) - 10, width: L0, height: PY(lo) - PY(hi) + 20 }, rc);
        const gr = svgNode("g", { id: uid(), "clip-path": "url(#" + rc.id + ")" }, mv);
        const e = svgNode("path", { id: uid(), d: dd, fill: "none", stroke: p.soft ? C.soft : C.ink, "stroke-width": num(p.width, 6),
          "stroke-linecap": "round", "stroke-linejoin": "round", "stroke-dasharray": p.dashed ? "18 14" : null,
          class: p.accent ? "accent-stroke" : null }, gr);
        if (now(t)) R.setAttribute("width", PX(to) - left + 20);
        else {
          tl.fromTo(R, { attr: { width: L0 } }, { attr: { width: L1 }, duration: d, ease: "power1.inOut", immediateRender: false }, t);
          tl.to(R, { attr: { width: PX(to) - left + 20 }, duration: 0.01 }, t + d);
        }
        const hnd = { mv, path: e, f, kind: p.kind || "plot", params: p.params || null, dx: 0, dy: 0 };
        if (p.label) {
          const at = isFin(p.labelAt) ? p.labelAt : autoLabelX(f);
          const slope = (f(at + 0.01) - f(at - 0.01)) / 0.02;
          const q = place(PX(at), PY(f(at)), p.labelPos || (slope >= 0 ? "nw" : "ne"), num(p.labelGap, 30));
          hnd.labelEl = text(q[0], q[1], p.label, { size: num(p.size, 36), anchor: q[2], accent: p.accent ? "text" : null, bg: true });
          hnd.labelXY = q;
          hnd.labelAt = at;
          hnd.labelOpt = { size: num(p.size, 36), anchor: q[2], accent: p.accent ? "text" : null, bg: true };
          A.rise(hnd.labelEl, t + d * 0.75, 0.45, 10);
          me.nodes.push(hnd.labelEl);
        }
        me.nodes.push(e);
        return hnd;
      };
      function autoLabelX(f) {
        for (let u = 0.85; u >= 0.15; u -= 0.05) {
          const xv = xmin + rx * u, yv = f(xv);
          if (isFin(yv) && yv > ymin + 0.15 * ry && yv < ymax - 0.15 * ry) return xv;
        }
        return xmin + rx * 0.7;
      }
      me.line = function (t, m, b, p) {
        p = Object.assign({}, p, { kind: "line", params: { m, b } });
        if (p.label === true) p.label = linLabel(m, b);
        return me.plot(t, (xv) => m * xv + b, p);
      };
      me.parabola = function (t, a, h0, k0, p) {
        p = Object.assign({}, p, { kind: "parabola", params: { a, h: h0, k: k0 } });
        if (p.label === true) p.label = quadLabel(a, h0, k0);
        if (!isFin(p.labelAt)) {
          const yT = a > 0 ? ymax - 0.2 * ry : ymin + 0.2 * ry, s = (yT - k0) / a;
          p.labelAt = s > 0 ? h0 + Math.sqrt(s) : h0 + 1;
          if (p.labelAt > xmax - 0.1 * rx) p.labelAt = s > 0 ? h0 - Math.sqrt(s) : h0 - 1;
        }
        if (!p.labelPos) p.labelPos = p.labelAt >= h0 ? "e" : "w";
        const hnd = me.plot(t, (xv) => a * (xv - h0) * (xv - h0) + k0, p), d = num(p.d, 1.2);
        if (p.axis) {
          const ax = strokePath(hnd.mv, [[PX(h0), y - 20], [PX(h0), y + h + 20]], { w: 3, color: C.soft, dash: "12 10" });
          A.fade(ax, t + d, 0.4);
          me.nodes.push(ax);
        }
        if (p.vertex) {
          const v = hidden(svgNode("circle", { id: uid(), cx: PX(h0), cy: PY(k0), r: 12, fill: C.ink, class: p.accent ? "accent-text" : null }, hnd.mv));
          A.pop(v, t + d + 0.1, 0.4);
          // below a cup, above a cap; off to the right when the vertex sits on the y-axis (its tick labels)
          const q = place(PX(h0), PY(k0), p.vertexPos || (a > 0 ? "s" : "n") + (Math.abs(PX(h0) - axX) < 1 ? "e" : ""), 30);
          hnd.vertexEl = text(q[0], q[1], pairLabel(h0, k0), { size: 34, anchor: q[2], bg: true, accent: p.accent ? "text" : null });
          hnd.vertexXY = q;
          A.rise(hnd.vertexEl, t + d + 0.25, 0.4, 10);
          me.nodes.push(v, hnd.vertexEl);
        }
        return hnd;
      };
      // move a graph by (dx, dy) units: a dashed ghost stays behind, an arrow shows the move, auto labels update
      me.shift = function (t, hnd, dx, dy, p) {
        p = p || {};
        const d = num(p.d, 1.2), ox = hnd.dx, oy = hnd.dy, dpx = dx * ux, dpy = -dy * uy;
        if (p.ghost !== false && !hnd.ghost) {
          const gh = hnd.path.cloneNode(false);
          gh.id = uid();
          gh.removeAttribute("class");
          gh.setAttribute("stroke", C.soft);
          gh.setAttribute("stroke-width", 4);
          gh.setAttribute("stroke-dasharray", "14 12");
          box.insertBefore(gh, box.firstChild);
          hidden(gh);
          A.fade(gh, t, 0.35, 0.9);
          hnd.ghost = gh;
          me.nodes.push(gh);
        }
        hnd.dx += dx;
        hnd.dy += dy;
        A.to(hnd.mv, t, { x: hnd.dx * ux, y: -hnd.dy * uy, duration: d });
        if (p.arrow !== false) {
          let a0;
          if (hnd.kind === "parabola") a0 = [PX(hnd.params.h + ox), PY(hnd.params.k + oy)];
          else {
            const ax0 = isFin(p.anchorX) ? p.anchorX : isFin(hnd.labelAt) ? hnd.labelAt : xmin + rx * 0.6;
            a0 = [PX(ax0 + ox), PY(hnd.f(ax0) + oy)];
          }
          const a1 = [a0[0] + dpx, a0[1] + dpy];
          if (geo.dist(a0, a1) > 40) {
            const ar = strokePath(top, trimBoth([a0, a1], 16, 30), { w: 4, color: C.soft });
            const hd = head(top, trimEnd([a0, a1], 12)[1], Math.atan2(dpy, dpx), { size: 22, color: C.soft });
            A.draw(ar, t, d);
            A.pop(hd, t + d * 0.85, 0.25);
            me.nodes.push(ar, hd);
          }
        }
        const swap = (el, xy, opt, s) => {
          A.to(el, t, { opacity: 0, duration: 0.3 });
          const nxy = [xy[0] + dpx, xy[1] + dpy, xy[2]];
          const e2 = text(nxy[0], nxy[1], s, Object.assign({}, opt, { anchor: xy[2] }));
          e2.setAttribute("data-layout-allow-overlap", "");
          A.rise(e2, t + d - 0.1, 0.45, 10);
          me.nodes.push(e2);
          return [e2, nxy];
        };
        if (hnd.labelEl) {
          let s = p.label;
          if (s == null && hnd.kind === "parabola") s = quadLabel(hnd.params.a, hnd.params.h + hnd.dx, hnd.params.k + hnd.dy);
          if (s == null && hnd.kind === "line") s = linLabel(hnd.params.m, hnd.params.b - hnd.params.m * hnd.dx + hnd.dy);
          if (s == null || s === false) A.to(hnd.labelEl, t, { x: "+=" + dpx, y: "+=" + dpy, duration: d });
          else [hnd.labelEl, hnd.labelXY] = swap(hnd.labelEl, hnd.labelXY, hnd.labelOpt, s);
        }
        if (hnd.vertexEl)
          [hnd.vertexEl, hnd.vertexXY] = swap(hnd.vertexEl, hnd.vertexXY, { size: 34, bg: true },
            pairLabel(hnd.params.h + hnd.dx, hnd.params.k + hnd.dy));
        return me;
      };
      me.guide = function (t, p) {
        p = p || {};
        const pts = isFin(p.x) ? [[PX(p.x), y], [PX(p.x), y + h]] : [[x, PY(p.y)], [x + w, PY(p.y)]];
        const e = strokePath(top, pts, { w: 3, color: C.soft, dash: "12 10", cls: p.accent ? "accent-stroke" : null });
        A.fade(e, t, 0.5);
        me.nodes.push(e);
        if (p.label) {
          const st = p.labelAt === "start";  // default "end": top end of x = c, right end of y = c
          const L = isFin(p.x)
            ? text(PX(p.x) + 12, st ? y + h - 8 : y + 8, p.label, { size: 34, anchor: st ? "bl" : "tl", bg: true })
            : text(st ? x + 8 : x + w - 8, PY(p.y) - 10, p.label, { size: 34, anchor: st ? "bl" : "br", bg: true });
          A.rise(L, t + 0.2, 0.4, 10);
          me.nodes.push(L);
        }
        return me;
      };
      return me;
    }

    // ---------- fraction bar ----------
    function fractionBar(o) {
      o = o || {};
      const x = num(o.x, 360), y = num(o.y, 300), w = num(o.width, 1200), h = num(o.height, 100), size = num(o.size, 44);
      let parts = num(o.parts, 4), cells = [];
      const g = grp(), fills = grp(g), lines = grp(g);
      const outline = strokePath(lines, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], { closed: true, w: 5 });
      const me = handle([outline]);
      function build(n, old) {
        cells = [];
        const nd = [];
        for (let k = 0; k < n; k++) cells.push(hidden(svgNode("rect", { id: uid(), x: x + w * k / n, y, width: w / n, height: h, fill: C.soft }, fills)));
        for (let k = 1; k < n; k++) {
          if (old && (k * old) % n === 0) continue;
          const xx = x + w * k / n;
          nd.push(strokePath(lines, [[xx, y], [xx, y + h]], { w: 4 }));
        }
        me.nodes.push.apply(me.nodes, cells.concat(nd));
        return nd;
      }
      const divs = build(parts, 0);
      me.show = function (t, d) {
        d = num(d, 0.8);
        A.draw(outline, t, d);
        divs.forEach((e, k) => A.draw(e, t + d * 0.5 + k * 0.06, 0.3));
        return me;
      };
      me.shade = function (t, n, p) {
        p = p || {};
        const from = num(p.from, 0), st = num(p.stagger, 0.12);
        for (let k = 0; k < n; k++) {
          const c = cells[from + k];
          if (!c) break;
          if (p.accent) c.setAttribute("class", "accent-text");
          A.fade(c, t + k * st, 0.3);
        }
        return me;
      };
      me.split = function (t, k, p) {
        p = p || {};
        const nd = build(parts * k, parts);
        parts *= k;
        nd.forEach((e, j) => A.draw(e, t + j * num(p.stagger, 0.05), 0.3));
        return me;
      };
      me.label = function (t, s, p) {
        p = p || {};
        const pos = p.pos || "right";
        const q = pos === "left" ? [x - 40, y + h / 2, "r"] : pos === "above" ? [x + w / 2, y - 24, "b"] : pos === "below" ? [x + w / 2, y + h + 24, "t"] : [x + w + 40, y + h / 2, "l"];
        const L = text(q[0], q[1], s, { size: num(p.size, size), anchor: q[2], accent: p.accent ? "text" : null });
        A.rise(L, t, 0.5, 14);
        me.nodes.push(L);
        return me;
      };
      me.brace = function (t, from, to, p) {
        p = p || {};
        const b = makeBrace(x + w * from / parts, x + w * to / parts, p.above ? y - 12 : y + h + 12, p);
        b.show(t);
        me.nodes.push.apply(me.nodes, b.nodes);
        return me;
      };
      me.cellX = (k) => x + w * k / parts;
      return me;
    }

    // ---------- equation chain ----------
    // Lines stack downward; the relation sign of every line sits at eqX (the "=" never moves).
    function equationChain(o) {
      o = o || {};
      const eqX = num(o.eqX, 960), y0 = num(o.y, 220), size = num(o.size, 72), gap = num(o.gap, Math.round(size * 1.55));
      const half = num(o.relGap, size * 0.62), noteSize = num(o.noteSize, Math.max(36, Math.round(size * 0.5)));
      const noteX = num(o.noteX, eqX + 540), dimTo = num(o.dimTo, 0.4);
      const maxV = num(o.maxVisible, Math.max(1, Math.floor((num(o.bottom, 860) - y0) / gap) + 1));
      const wrap = document.createElement("div");
      wrap.id = uid("eqs");
      wrap.style.cssText = "position:absolute;left:0;top:0;width:" + W + "px;height:" + H + "px";
      layer.appendChild(wrap);
      function part(css, html, innerCss, cls) {
        const d = document.createElement("div");
        d.className = "mk-eqside";
        d.style.cssText = css;
        const s = document.createElement("span");
        s.className = "mk-eqpart" + (cls ? " " + cls : "");
        s.style.cssText = innerCss;
        s.innerHTML = "<span>" + html + "</span>";  // one flex item: a flex box would trim the spaces around \hl{} and fractions
        d.appendChild(s);
        return d;
      }
      const rows = (o.lines || []).map((ln, i) => {
        const spec = typeof ln === "string" ? { tex: ln } : ln;
        const sp = splitRel(spec.tex), lh = Math.round(size * (/\\frac/.test(spec.tex) ? 2.15 : 1.4));
        const el = document.createElement("div");
        el.id = uid("eq" + i);
        el.className = "mk-eq";
        el.style.cssText = "top:" + (y0 + i * gap - lh / 2) + "px;height:" + lh + "px;font-size:" + size + "px;color:" + C.ink;
        if (sp) {
          el.appendChild(part("right:" + (W - (eqX - half)) + "px", tex(sp[0]), "padding-left:.3em;border-radius:.2em 0 0 .2em"));
          el.appendChild(part("left:" + (eqX - half) + "px;width:" + 2 * half + "px", tex(sp[1]), "width:100%"));
          el.appendChild(part("left:" + (eqX + half) + "px", tex(sp[2]), "padding-right:.3em;border-radius:0 .2em .2em 0"));
        } else el.appendChild(part("left:" + eqX + "px;transform:translateX(-50%)", tex(spec.tex), "padding:0 .3em;border-radius:.2em"));
        wrap.appendChild(el);
        hidden(el);
        let note = null;
        if (spec.note) {
          note = document.createElement("div");
          note.id = uid("note" + i);
          note.className = "mk-eq";
          note.style.cssText = "top:" + (y0 + i * gap - lh / 2) + "px;height:" + lh + "px;font-size:" + noteSize + "px;color:" + C.soft;
          note.appendChild(part("left:" + noteX + "px", tex(spec.note), ""));
          wrap.appendChild(note);
          hidden(note);
        }
        return { el, note, i };
      });
      const me = handle([]);
      me.rows = rows;
      let scrolled = 0;
      me.step = function (t, i, p) {
        p = p || {};
        const r = rows[i];
        if (!r) throw new Error("MathKit.equationChain: no line " + i);
        A.rise(r.el, t, num(p.d, 0.6), 26);
        if (r.note) A.fade(r.note, t + 0.3, 0.45);
        me.nodes.push(r.el, r.note);
        me.nodes = me.nodes.filter(Boolean);
        if (p.dim !== false)
          rows.slice(0, i).forEach((q) => {
            if (q.dimmed || q.answered) return;
            A.to([q.el, q.note].filter(Boolean), t, { opacity: dimTo, duration: 0.5 });
            q.dimmed = true;
          });
        const need = Math.max(0, i - maxV + 1);
        if (need > scrolled) {
          A.to(wrap, t, { y: -need * gap, duration: 0.6 });
          rows.slice(0, need).forEach((q) => {
            if (q.gone) return;
            A.to([q.el, q.note].concat(q.ov || []).filter(Boolean), t, { opacity: 0, duration: 0.4 });
            q.gone = true;
          });
          scrolled = need;
        }
        return me;
      };
      me.showAll = function (t, st) {
        rows.forEach((r, i) => me.step(t + i * num(st, 0.9), i, { dim: false }));
        return me;
      };
      // the answer line becomes an accent block (accent background, background-coloured text)
      me.answer = function (t, i) {
        const r = rows[i];
        const ov = r.el.cloneNode(true);
        ov.id = uid("ans" + i);
        ov.setAttribute("data-layout-allow-overlap", "");
        ov.querySelectorAll(".mk-hl").forEach((n) => n.classList.remove("accent-text"));
        ov.querySelectorAll(".mk-eqpart").forEach((n) => n.classList.add("accent-block"));
        wrap.appendChild(ov);
        gsap.set(ov, { opacity: 0 });
        A.fade(ov, t, 0.4);
        A.to(r.el, t, { opacity: 0, duration: 0.25 });  // gone before the block is opaque (no light-on-accent text left under it)
        r.answered = true;
        r.ov = [ov];
        me.nodes = me.nodes.filter((n) => n !== r.el).concat([ov]);
        return me;
      };
      return me;
    }

    // ---------- geometry ----------
    function segment(P, Q, p) {
      p = p || {};
      P = P2(P); Q = P2(Q);
      const g = grp(), L0 = geo.dist(P, Q) || 1, u = [(Q[0] - P[0]) / L0, (Q[1] - P[1]) / L0], nr = [u[1], -u[0]], M = geo.mid(P, Q);
      const e = strokePath(g, [P, Q], { w: num(p.width, 5), color: p.soft ? C.soft : C.ink, cls: p.accent ? "accent-stroke" : null, dash: p.dashed ? "16 12" : null });
      const me = handle([e]);
      me.P = P; me.Q = Q; me.path = e;
      me.show = function (t, d) { reveal(e, t, num(d, 0.6)); return me; };
      me.ticks = function (t, n, q) {
        n = num(n, 1); q = q || {};
        for (let k = 0; k < n; k++) {
          const c = [M[0] + u[0] * (k - (n - 1) / 2) * 11, M[1] + u[1] * (k - (n - 1) / 2) * 11];
          const tk = strokePath(g, [[c[0] - nr[0] * 14, c[1] - nr[1] * 14], [c[0] + nr[0] * 14, c[1] + nr[1] * 14]], { w: 4, cls: q.accent ? "accent-stroke" : null });
          A.draw(tk, t + k * 0.08, 0.2);
          me.nodes.push(tk);
        }
        return me;
      };
      me.arrows = function (t, n, q) {
        n = num(n, 1); q = q || {};
        for (let k = 0; k < n; k++) {
          const c = [M[0] + u[0] * ((k - (n - 1) / 2) * 18 + 7), M[1] + u[1] * ((k - (n - 1) / 2) * 18 + 7)];
          const pts = [[c[0] - u[0] * 14 + nr[0] * 12, c[1] - u[1] * 14 + nr[1] * 12], c, [c[0] - u[0] * 14 - nr[0] * 12, c[1] - u[1] * 14 - nr[1] * 12]];
          const ch = strokePath(g, pts, { w: 4, cls: q.accent ? "accent-stroke" : null });
          A.draw(ch, t + k * 0.08, 0.25);
          me.nodes.push(ch);
        }
        return me;
      };
      me.label = function (t, s, q) {
        q = q || {};
        const side = num(q.side, 1), off = num(q.offset, 38);
        const L = text(M[0] + nr[0] * off * side, M[1] + nr[1] * off * side, s, { size: num(q.size, 38), anchor: "c", accent: q.accent ? "text" : null, bg: q.bg });
        A.rise(L, t, 0.4, 10);
        me.nodes.push(L);
        return me;
      };
      me.highlight = function (t, q) {
        q = q || {};
        const ov = strokePath(g, [P, Q], { w: num(p.width, 5) + 2, cls: "accent-stroke" });
        A.draw(ov, t, num(q.d, 0.5));
        me.nodes.push(ov);
        return me;
      };
      return me;
    }
    function lineThrough(P, Q, p) {
      p = p || {};
      P = P2(P); Q = P2(Q);
      const L0 = geo.dist(P, Q) || 1, u = [(Q[0] - P[0]) / L0, (Q[1] - P[1]) / L0], ext = num(p.ext, 200);
      return segment([P[0] - u[0] * ext, P[1] - u[1] * ext], [Q[0] + u[0] * ext, Q[1] + u[1] * ext], p);
    }
    function polygon(pts, p) {
      p = p || {};
      pts = pts.map(P2);
      const g = grp(), n = pts.length;
      const fillEl = p.fill ? hidden(svgNode("path", { id: uid(), d: ptsPath(pts, true), fill: C.soft, "fill-opacity": num(p.fillOpacity, 0.28), stroke: "none",
        class: p.fill === "accent" ? "accent-text" : null }, g)) : null;
      const e = strokePath(g, pts, { closed: true, w: num(p.width, 5), cls: p.accent ? "accent-stroke" : null });
      const cen = [pts.reduce((s, q) => s + q[0], 0) / n, pts.reduce((s, q) => s + q[1], 0) / n];
      const labs = (p.labels || []).map((s, k) => {
        if (!s || !pts[k]) return null;
        const v = pts[k], dd = geo.dist(cen, v) || 1, off = num(p.labelGap, 40);
        return text(v[0] + (v[0] - cen[0]) / dd * off, v[1] + (v[1] - cen[1]) / dd * off, s, { size: num(p.size, 42), anchor: "c" });
      });
      const me = handle([e, fillEl].concat(labs));
      me.pts = pts;
      me.show = function (t, d) {
        d = num(d, 1);
        if (fillEl) A.fade(fillEl, t + d * 0.6, 0.5);
        A.draw(e, t, d);
        labs.forEach((L, k) => L && A.pop(L, t + d * k / n, 0.35));
        return me;
      };
      me.side = (k) => segment(pts[k], pts[(k + 1) % n], { width: num(p.width, 5) });  // for marks only: never call show()
      me.vertex = (k) => pts[k];
      return me;
    }
    function circle(O, r, p) {
      p = p || {};
      O = P2(O);
      const g = grp(), a0 = -num(p.start, 90) * Math.PI / 180, n = Math.max(48, Math.ceil(2 * Math.PI * r / 8)), pts = [];
      for (let k = 0; k <= n; k++) { const a = a0 + 2 * Math.PI * k / n; pts.push([O[0] + r * Math.cos(a), O[1] + r * Math.sin(a)]); }
      const e = strokePath(g, pts, { w: num(p.width, 5), cls: p.accent ? "accent-stroke" : null });
      const cd = p.center === false ? null : hidden(svgNode("circle", { id: uid(), cx: O[0], cy: O[1], r: 8, fill: C.ink }, g));
      const cl = p.center === false ? null : text(O[0] - 16, O[1] + 10, p.center || "O", { size: 40, anchor: "tr" });
      const me = handle([e, cd, cl]);
      me.O = O; me.r = r;
      me.at = (deg) => geo.polar(O, r, deg);
      me.show = function (t, d) {
        d = num(d, 1);
        if (cd) { A.pop(cd, t, 0.3); A.rise(cl, t + 0.1, 0.4, 8); }
        A.draw(e, t + 0.1, d);
        return me;
      };
      me.radius = function (t, deg, q) {
        q = q || {};
        const s = segment(O, me.at(deg), q).show(t, num(q.d, 0.5));
        if (q.label) s.label(t + 0.3, q.label, { side: num(q.side, 1) });
        return s;
      };
      me.chord = function (t, d1, d2, q) { q = q || {}; return segment(me.at(d1), me.at(d2), q).show(t, num(q.d, 0.5)); };
      return me;
    }
    function angle(V, A1, A2, p) {
      p = p || {};
      V = P2(V); A1 = P2(A1); A2 = P2(A2);
      const a1 = Math.atan2(A1[1] - V[1], A1[0] - V[0]);
      let dl = Math.atan2(A2[1] - V[1], A2[0] - V[0]) - a1;
      while (dl <= -Math.PI) dl += 2 * Math.PI;
      while (dl > Math.PI) dl -= 2 * Math.PI;
      const r = num(p.r, 56), arcs = num(p.arcs, 1), g = grp(), els = [], cls = p.accent ? "accent-stroke" : null;
      const arcPts = (rr) => {
        const m = Math.max(8, Math.ceil(Math.abs(dl) * rr / 6)), out = [];
        for (let j = 0; j <= m; j++) { const a = a1 + dl * j / m; out.push([V[0] + rr * Math.cos(a), V[1] + rr * Math.sin(a)]); }
        return out;
      };
      let fillEl = null;
      if (p.fill) fillEl = hidden(svgNode("path", { id: uid(), d: ptsPath([V].concat(arcPts(r)), true), fill: C.soft, "fill-opacity": 0.35, stroke: "none",
        class: p.accent ? "accent-text" : null }, g));
      if (p.right) {
        const s = r * 0.5, u1 = [Math.cos(a1), Math.sin(a1)], u2 = [Math.cos(a1 + dl), Math.sin(a1 + dl)];
        els.push(strokePath(g, [[V[0] + u1[0] * s, V[1] + u1[1] * s], [V[0] + (u1[0] + u2[0]) * s, V[1] + (u1[1] + u2[1]) * s], [V[0] + u2[0] * s, V[1] + u2[1] * s]], { w: 4, cls }));
      } else for (let k = 0; k < arcs; k++) els.push(strokePath(g, arcPts(r + k * 11), { w: 4, cls }));
      let L = null;
      if (p.label) {
        const ab = a1 + dl / 2, dist = r + num(p.labelGap, 36) + (arcs - 1) * 11;
        L = text(V[0] + Math.cos(ab) * dist, V[1] + Math.sin(ab) * dist, p.label, { size: num(p.size, 38), anchor: "c", accent: p.accent ? "text" : null });
      }
      const me = handle(els.concat([L, fillEl]));
      me.show = function (t, d) {
        d = num(d, 0.5);
        if (fillEl) A.fade(fillEl, t, d);
        els.forEach((e, k) => A.draw(e, t + k * 0.1, d));
        if (L) A.pop(L, t + d * 0.6, 0.35);
        return me;
      };
      return me;
    }

    // ---------- statistics ----------
    function barChart(o) {
      o = o || {};
      const x = num(o.x, 300), y = num(o.y, 160), w = num(o.width, 1300), h = num(o.height, 560), size = num(o.size, 34);
      const hist = Array.isArray(o.edges), vals = hist ? o.counts : (o.data || []).map((d) => d.value);
      if (hist && o.edges.length !== vals.length + 1) throw new Error("MathKit.histogram: edges needs counts.length + 1 values");
      const n = vals.length, vmax = Math.max.apply(null, vals);
      const stp = num(o.step, niceStep(vmax)), top = num(o.max, Math.ceil(vmax / stp - 1e-9) * stp || stp);
      const PY = (v) => y + h - v / top * h, slot = w / n, bw = hist ? slot : slot * (1 - num(o.gap, 0.42));
      const g = grp(), gridG = grp(g), barsG = grp(g), axG = grp(g);
      const xAxis = strokePath(axG, [[x, y + h], [x + w + 24, y + h]], { w: 4 });
      const yAxis = strokePath(axG, [[x, y + h], [x, y - 24]], { w: 4 });
      let gd = "", td = "";
      const labs = [text(x - 18, y + h, "0", { size, anchor: "r" })];
      for (let k = 1; k * stp <= top + 1e-9; k++) {
        const v = clean(k * stp), py = PY(v);
        gd += "M" + x + " " + py.toFixed(1) + " H" + (x + w) + " ";
        td += "M" + (x - 10) + " " + py.toFixed(1) + " H" + x + " ";
        labs.push(text(x - 18, py, fmt(v), { size, anchor: "r" }));
      }
      const grid = o.grid === false ? null : hidden(svgNode("path", { id: uid(), d: gd.trim(), fill: "none", stroke: C.ink, "stroke-width": 2, "stroke-opacity": 0.18 }, gridG));
      const ticks = hidden(svgNode("path", { id: uid(), d: td.trim(), fill: "none", stroke: C.ink, "stroke-width": 4 }, axG));
      if (hist) o.edges.forEach((v, k) => labs.push(text(x + slot * k, y + h + 16, fmt(v), { size, anchor: "t" })));
      else o.data.forEach((d, k) => labs.push(text(x + slot * (k + 0.5), y + h + 16, d.label, { size, anchor: "t" })));
      if (o.xLabel) labs.push(text(x + w + 36, y + h, o.xLabel, { size, anchor: "l" }));
      if (o.yLabel) labs.push(text(x, y - 40, o.yLabel, { size, anchor: "b" }));
      const bars = vals.map((v, k) => {
        const bx = x + slot * k + (slot - bw) / 2, by = PY(v);
        return hidden(svgNode("rect", { id: uid(), x: bx, y: by, width: bw, height: y + h - by, fill: C.soft,
          stroke: hist ? C.paper : null, "stroke-width": hist ? 3 : null }, barsG));
      });
      const vl = o.values === false ? [] : vals.map((v, k) => text(x + slot * (k + 0.5), PY(v) - 12, fmt(v) + (o.unit || ""), { size, anchor: "b" }));
      const me = handle([xAxis, yAxis, ticks, grid].concat(labs, bars, vl));
      me.show = function (t, q) {
        q = q || {};
        const st = num(q.stagger, hist ? 0.12 : 0.18), d = num(q.d, 0.6);
        A.draw(xAxis, t, 0.6);
        A.draw(yAxis, t, 0.6);
        A.fade(ticks, t + 0.3, 0.3);
        if (grid) A.fade(grid, t + 0.2, 0.5);
        labs.forEach((e, k) => A.fade(e, t + 0.3 + k * 0.03, 0.35));
        bars.forEach((b, k) => {
          tw(b, { opacity: 1, scaleY: 0.001, transformOrigin: "50% 100%" },
            { opacity: 1, scaleY: 1, transformOrigin: "50% 100%", smoothOrigin: false, duration: d, ease: enter }, t + 0.5 + k * st);
          if (vl[k]) A.rise(vl[k], t + 0.5 + k * st + d * 0.7, 0.35, 10);
        });
        return me;
      };
      me.highlight = function (t, k) {
        const ov = bars[k].cloneNode(false);
        ov.id = uid();
        ov.removeAttribute("style");
        ov.setAttribute("class", "accent-text");
        bars[k].parentNode.appendChild(ov);
        hidden(ov);
        A.fade(ov, t, 0.4);
        me.nodes.push(ov);
        if (vl[k]) vl[k] = accentCopy(vl[k], "text", t, me);
        return me;
      };
      return me;
    }
    function histogram(o) { return barChart(Object.assign({}, o, { edges: o.edges, counts: o.counts })); }
    function pieChart(o) {
      o = o || {};
      const cx = num(o.cx, 760), cy = num(o.cy, 470), r = num(o.r, 250), size = num(o.size, 36), data = o.data || [];
      const total = data.reduce((s, d) => s + d.value, 0), start = num(o.start, -90);
      const shades = o.shades || [1, 0.7, 0.48, 0.32, 0.2, 0.12];
      const g = grp(), slicesG = grp(g), sepG = grp(g), rr = r / 2, CC = 2 * Math.PI * rr;
      let acc = 0;
      const sl = data.map((d, i) => {
        const frac = d.value / total, a0 = start + acc * 360, sw = frac * 360, arc = frac * CC;
        acc += frac;
        const mv = svgNode("g", { id: uid() }, slicesG);
        const c = svgNode("circle", { id: uid(), cx, cy, r: rr, fill: "none", stroke: C.ink, "stroke-opacity": shades[i % shades.length],
          "stroke-width": r, transform: "rotate(" + a0.toFixed(3) + " " + cx + " " + cy + ")" }, mv);
        gsap.set(c, { strokeDasharray: arc + " " + (CC + 2), strokeDashoffset: arc });
        const am = (a0 + sw / 2) * Math.PI / 180, pct = frac * 100;
        const ptxt = (o.decimals ? pct.toFixed(o.decimals) : Math.round(pct)) + "%";
        const lt = o.labels === "value" ? d.label + " " + fmt(d.value) + (o.unit || "") : o.labels === "label" ? d.label : (d.label ? d.label + " " : "") + ptxt;
        const lr = r + num(o.labelGap, 34), cs = Math.cos(am), sn = Math.sin(am);
        const L = text(cx + lr * cs, cy + lr * sn, lt, { size, anchor: cs > 0.35 ? "l" : cs < -0.35 ? "r" : sn > 0 ? "t" : "b" });
        return { mv, c, a0, frac, am, arc, L };
      });
      const seps = data.length > 1 ? sl.map((s) => {
        const a = s.a0 * Math.PI / 180;
        return strokePath(sepG, [[cx, cy], [cx + (r + 1) * Math.cos(a), cy + (r + 1) * Math.sin(a)]], { w: 4, color: C.paper });
      }) : [];
      const me = handle(sl.map((s) => s.c).concat(sl.map((s) => s.L), seps));
      me.show = function (t, q) {
        q = q || {};
        const d = num(q.d, 1.4);
        let a = 0;
        sl.forEach((s) => {
          tw(s.c, { strokeDashoffset: s.arc }, { strokeDashoffset: 0, duration: Math.max(0.05, d * s.frac), ease: "none" }, t + d * a);
          A.rise(s.L, t + d * (a + s.frac) - 0.05, 0.4, 10);
          a += s.frac;
        });
        seps.forEach((e) => A.draw(e, t + d, 0.25));
        return me;
      };
      me.highlight = function (t, i, q) {
        q = q || {};
        const s = sl[i], ov = s.c.cloneNode(false);
        ov.id = uid();
        ov.removeAttribute("style");
        ov.setAttribute("class", "accent-stroke");
        ov.setAttribute("stroke-opacity", 1);
        s.mv.appendChild(ov);
        gsap.set(ov, { strokeDasharray: s.arc + " " + (CC + 2), strokeDashoffset: 0, opacity: 0 });
        A.fade(ov, t, 0.4);
        const off = num(q.offset, 26);
        A.to(s.mv, t, { x: Math.cos(s.am) * off, y: Math.sin(s.am) * off, duration: 0.5 });
        me.nodes.push(ov);
        s.L = accentCopy(s.L, "text", t, me);
        return me;
      };
      return me;
    }

    // ---------- probability tree ----------
    function tree(o) {
      o = o || {};
      const x = num(o.x, 260), y = num(o.y, 140), w = num(o.width, 1000), h = num(o.height, 640), size = num(o.size, 40), ps = num(o.pSize, 34);
      const gap = num(o.nodeGap, 46), root = o.root || { children: o.children || [] };
      let depth = 0;
      const leaves = [], all = [];
      (function walk(nd, lv, par) {
        nd._lv = lv; nd._par = par;
        all.push(nd);
        depth = Math.max(depth, lv);
        const ch = nd.children || [];
        if (!ch.length) leaves.push(nd);
        ch.forEach((c) => walk(c, lv + 1, nd));
      })(root, 0, null);
      if (!depth) throw new Error("MathKit.tree: the root needs children");
      leaves.forEach((lf, i) => { lf._y = y + h * (i + 0.5) / leaves.length; });
      (function setY(nd) {
        const ch = nd.children || [];
        if (ch.length) { ch.forEach(setY); nd._y = ch.reduce((s, c) => s + c._y, 0) / ch.length; }
      })(root);
      all.forEach((nd) => { nd._x = x + nd._lv * w / depth; });
      const g = grp(), bG = grp(g);
      all.forEach((nd) => {
        if (nd.label) nd._el = text(nd._x, nd._y, nd.label, { size, anchor: "c", bg: true });
        else if (nd === root) nd._el = hidden(svgNode("circle", { id: uid(), cx: nd._x, cy: nd._y, r: 10, fill: C.ink }, g));
        if (nd._par) {
          const a = [nd._par._x, nd._par._y], b = [nd._x, nd._y], L0 = geo.dist(a, b), u = [(b[0] - a[0]) / L0, (b[1] - a[1]) / L0];
          const ga = nd._par === root && !root.label ? 12 : gap;
          nd._pa = [a[0] + u[0] * ga, a[1] + u[1] * ga];
          nd._pb = [b[0] - u[0] * gap, b[1] - u[1] * gap];
          nd._br = strokePath(bG, [nd._pa, nd._pb], { w: 4 });
          if (nd.p != null) {
            const m = geo.mid(nd._pa, nd._pb), off = num(o.pGap, /\\frac/.test(String(nd.p)) ? 46 : 30);
            // outside the fan: above a branch that climbs (or runs level), below one that falls
            let nn = [u[1], -u[0]];
            if ((u[1] > 0.05) !== (nn[1] > 0)) nn = [-nn[0], -nn[1]];
            nd._pl = text(m[0] + nn[0] * off, m[1] + nn[1] * off, nd.p, { size: ps, anchor: "c" });
          }
        }
        if (nd.result != null && !(nd.children || []).length)
          nd._res = text(x + w + num(o.resultGap, 80), nd._y, nd.result, { size: num(o.resultSize, size), anchor: "l" });
      });
      const me = handle([].concat.apply([], all.map((nd) => [nd._el, nd._br, nd._pl, nd._res])));
      me.leaves = leaves;
      me.level = function (t, lv, d) {
        d = num(d, 0.5);
        all.filter((nd) => nd._lv === lv).forEach((nd, k) => {
          const tt = t + k * 0.06;
          if (nd._br) A.draw(nd._br, tt, d);
          if (nd._pl) A.fade(nd._pl, tt + d * 0.6, 0.35);
          if (nd._el) A.pop(nd._el, tt + d * 0.85, 0.35);
        });
        return me;
      };
      me.results = function (t) {
        leaves.forEach((lf, k) => { if (lf._res) A.rise(lf._res, t + k * 0.08, 0.4, 10); });
        return me;
      };
      me.show = function (t, q) {
        q = q || {};
        const per = num(q.per, 0.9);
        let tt = t;
        if (root._el) { A.pop(root._el, t, 0.35); tt += 0.3; }
        for (let lv = 1; lv <= depth; lv++) me.level(tt + (lv - 1) * per, lv);
        if (q.results !== false) me.results(tt + depth * per);
        return me;
      };
      // light up one branch path from the root: idx lists the child index taken at each level
      me.path = function (t, idx, q) {
        q = q || {};
        const d = num(q.d, 0.35);
        let nd = root, tt = t;
        idx.forEach((k) => {
          nd = (nd.children || [])[k];
          if (!nd) throw new Error("MathKit.tree.path: bad index " + idx.join(","));
          const ov = strokePath(bG, [nd._pa, nd._pb], { w: 7, cls: "accent-stroke" });
          A.draw(ov, tt, d);
          me.nodes.push(ov);
          if (nd._el && nd._el.classList && nd._el.classList.contains("mk-t")) nd._el = accentCopy(nd._el, "block", tt + d * 0.8, me);
          tt += d;
        });
        if (nd._res) nd._res = accentCopy(nd._res, "text", tt, me);
        return me;
      };
      return me;
    }

    // ---------- table ----------
    function table(o) {
      o = o || {};
      const rows = o.rows || [], nR = rows.length, nC = Math.max.apply(null, rows.map((r) => r.length));
      const x = num(o.x, 360), y = num(o.y, 160), rh = num(o.rowHeight, 86), size = num(o.size, 38);
      const cols = o.cols || Array(nC).fill(num(o.width, 1200) / nC), cx = [x];
      cols.forEach((c, k) => cx.push(cx[k] + c));
      const Wt = cx[nC] - x, Ht = nR * rh, g = grp();
      const outline = strokePath(g, [[x, y], [x + Wt, y], [x + Wt, y + Ht], [x, y + Ht]], { closed: true, w: 4 });
      const inner = [];
      for (let r = 1; r < nR; r++) inner.push(strokePath(g, [[x, y + r * rh], [x + Wt, y + r * rh]], { w: r === 1 && o.header !== false ? 5 : 3 }));
      for (let c = 1; c < nC; c++) inner.push(strokePath(g, [[cx[c], y], [cx[c], y + Ht]], { w: c === 1 && o.rowHeader ? 5 : 3 }));
      const later = new Set((o.hidden || []).map((rc) => rc[0] + "," + rc[1]));
      const cells = rows.map((row, r) => row.map((v, c) => (v == null || v === "" ? null :
        text(cx[c] + cols[c] / 2, y + r * rh + rh / 2, String(v), { size, anchor: "c" }))));
      const me = handle([outline].concat(inner, [].concat.apply([], cells)));
      me.show = function (t, q) {
        q = q || {};
        const st = num(q.rowStagger, 0.22);
        A.draw(outline, t, 0.8);
        inner.forEach((e, k) => A.draw(e, t + 0.2 + k * 0.05, 0.4));
        cells.forEach((row, r) => row.forEach((e, c) => { if (e && !later.has(r + "," + c)) A.rise(e, t + 0.5 + r * st, 0.4, 10); }));
        return me;
      };
      me.reveal = function (t, r, c) { if (cells[r] && cells[r][c]) A.pop(cells[r][c], t, 0.4); return me; };
      // r and c: one cell; r only (c null): the whole row; c only (r null): the whole column
      me.highlight = function (t, r, c) {
        const list = [];
        if (r != null && c != null) list.push([r, c]);
        else if (r != null) for (let k = 0; k < nC; k++) list.push([r, k]);
        else for (let k = 0; k < nR; k++) list.push([k, c]);
        list.forEach((rc) => {
          const rr = rc[0], cc = rc[1], ov = document.createElement("div");
          ov.id = uid("cell");
          ov.className = "mk-cell accent-block";
          ov.setAttribute("data-layout-allow-overlap", "");
          ov.style.cssText = "left:" + (cx[cc] + 4) + "px;top:" + (y + rr * rh + 4) + "px;width:" + (cols[cc] - 8) + "px;height:" + (rh - 8) +
            "px;font-size:" + size + "px;color:" + C.ink;
          ov.innerHTML = "<span>" + (rows[rr][cc] == null ? "" : tex(String(rows[rr][cc]))) + "</span>";
          ov.querySelectorAll(".mk-hl").forEach((nn) => nn.classList.remove("accent-text"));
          layer.appendChild(ov);
          hidden(ov);
          A.fade(ov, t, 0.4);
          if (cells[rr][cc]) A.to(cells[rr][cc], t, { opacity: 0, duration: 0.4 });
          me.nodes.push(ov);
        });
        return me;
      };
      me.cellCenter = (r, c) => [cx[c] + cols[c] / 2, y + r * rh + rh / 2];
      return me;
    }

    return {
      id: ID, colors: C, svg, layer, tl, ease: { enter, move }, anim: A, tex,
      text: textItem, arrow, brace: makeBrace, dot,
      numberLine, plane, fractionBar, equationChain,
      segment, line: lineThrough, polygon, triangle: (a, b, c, p) => polygon([a, b, c], p), circle, angle,
      barChart, histogram, pieChart, tree, table
    };
  }

  window.MathKit = { version: "0.2.0", NOW: -1e6, stage, tex, fmt, geo };
})();
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MATH_KIT_JS_9E558C1BA8

# code-animation-video/assets/explainer/math_frame.example.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/math_frame.example.html")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/math_frame.example.html" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MATH_FRAME_EXAMPLE_HTML_415224914A'
<!--
  Math frame template for mode A (code-animation-video), built on assets/explainer/math-kit.js.
  Copy it to compositions/frames/NN-name.html, replace every FRAME_ID with this frame's composition id, set C
  (clause starts in frame seconds, from the shot list), DUR and the bg clip's data-duration, then rewrite the
  "scene" section. Components, parameters and which problem type uses which: references/math-visuals.md.
  Must keep: (1) the math-kit.js <script> inside this <template>, after the two GSAP tags (the orchestrator
  copies the library to assets/lib/math-kit.js before dispatch); (2) the empty FRAME_ID-math mount inside #root;
  (3) PAL written here as "#rrggbb" strings from frame.md (theme.py recolours this file, never the library);
  (4) every reveal scheduled through mk methods at frame-local times taken from C, in time order.
  In JS strings a TeX command needs a doubled backslash: "\\frac{3}{4}", "\\hl{3}".
  Example: solving 2x + 3 > 7 with an equation chain, then the answer x > 2 on a number line.
-->
<template>
<style>
@font-face { font-family: "GenSekiGothic"; src: url("assets/fonts/GenSekiGothic2TW-B.otf") format("opentype"); font-weight: 700; font-style: normal; }
#root { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: hidden; container-type: size;
  color: #1F2BE0; font-family: "Hanken Grotesk", "GenSekiGothic", sans-serif; font-weight: 700; }
[id="FRAME_ID-bg"] { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; background-color: #F0EBDE;
  background-image: linear-gradient(rgba(31,43,224,0.10) 1px, transparent 1px), linear-gradient(90deg, rgba(31,43,224,0.10) 1px, transparent 1px);
  background-size: 38.4px 38.4px; }
[class~="FRAME_ID-hair-top"] { top: 3cqw; position: absolute; left: 76.8px; right: 76.8px; height: 2px; background: #1F2BE0; }
[class~="FRAME_ID-hair-bottom"] { top: 880px; position: absolute; left: 76.8px; right: 76.8px; height: 2px; background: #1F2BE0; }
</style>
<div id="root" data-composition-id="FRAME_ID" data-width="1920" data-height="1080">
  <div id="FRAME_ID-bg" class="clip" data-start="0" data-duration="8" data-track-index="0"></div>
  <div id="FRAME_ID-hair-top" class="FRAME_ID-hair-top"></div>
  <div id="FRAME_ID-hair-bottom" class="FRAME_ID-hair-bottom"></div>
  <div id="FRAME_ID-math"></div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js" integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/CustomEase.min.js" integrity="sha384-Sjkr6w0fFKkxtEQY7MVGUGYK7lNjV5adCOLTzv8eBXdW2xDCLMNz5mo+iXchMXTh" crossorigin="anonymous"></script>
<script src="assets/lib/math-kit.js"></script>
<script>
(function () {
  const ID = "FRAME_ID";
  const C = [0.0, 1.3, 2.6, 3.8, 4.8];   // clause starts (frame seconds, from the shot list / audio_meta.json)
  const DUR = 8;                         // same as the bg clip's data-duration
  const PAL = { ink: "#1F2BE0", soft: "#5560E5", paper: "#F0EBDE" };   // frame.md source colours (theme.py swaps them)
  gsap.registerPlugin(CustomEase);
  const tl = gsap.timeline({ paused: true });
  const mk = MathKit.stage({ id: ID, tl, colors: PAL });

  // ---- scene: build first, then schedule (times are frame seconds) ----
  const eq = mk.equationChain({ eqX: 760, y: 190, size: 76, gap: 112, noteX: 1240, lines: [
    "2x + \\hl{3} > 7",
    { tex: "2x > 7 \\hl{- 3}", note: "兩邊同減 3" },
    "2x > 4",
    { tex: "x > 2", note: "兩邊同除以 2" }
  ] });
  const nl = mk.numberLine({ x: 200, y: 720, width: 1520, min: -2, max: 6 });

  eq.step(C[0] + 0.1, 0).step(C[1], 1).step(C[2], 2).step(C[3], 3).answer(C[3] + 0.8, 3);
  nl.show(C[4]).interval(C[4] + 0.9, 2, Infinity, { openFrom: true, accent: true, label: "x > 2" });
  // (MathKit.NOW instead of a time shows a part already in place at t = 0: first-frame thumbnail, or a
  //  frame that continues the previous frame's final picture and must hold still for 0.5 s)

  // keep the timeline as long as the frame (final hold: no new reveals in the last second)
  tl.to({}, { duration: DUR }, 0);
  window.__timelines = window.__timelines || {};
  window.__timelines[ID] = tl;
})();
</script>
</template>
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MATH_FRAME_EXAMPLE_HTML_415224914A

# code-animation-video/assets/explainer/media.example.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/media.example.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/media.example.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MEDIA_EXAMPLE_JSON_3E11C0FFA3'
{
  "_comment": "Image + video layer. web = licensed photos (credits in assets/images/web/CREDITS.md); gen = generated stills (image-generator or codex_images.py); assets/videos/gen/<name>/clip.mp4 = MiniMax H3 clips (ai_video.py: cloud runner, the local h3local runner on a 64 GB Apple Silicon Mac, a video_config.json runner, or Colab), first frame = the matching generated still. All AI media labelled AI 生成 on screen. Example from the upstream Tesla Roadster explainer (MIT).",
  "speirling": {
    "src": "assets/images/web/speirling.jpg",
    "crop": [
      40,
      400,
      1920,
      1620
    ],
    "size": [
      1200,
      780
    ],
    "mode": "duotone"
  },
  "mmu": {
    "src": "assets/images/web/mmu.jpg",
    "crop": [
      430,
      60,
      1590,
      1220
    ],
    "size": [
      900,
      900
    ],
    "mode": "duotone"
  },
  "hook-loop": {
    "src": "assets/images/gen/hook-loop.png",
    "size": [
      1920,
      1080
    ],
    "mode": "keep",
    "darken": 0.9
  },
  "hover-jets": {
    "src": "assets/images/gen/hover-jets.png",
    "size": [
      1920,
      1080
    ],
    "mode": "keep",
    "darken": 0.9
  },
  "placements": [
    {
      "frame": "01-hook",
      "video": "assets/videos/gen/v-hook/clip.mp4",
      "mode": "background",
      "after": "01-hook-bg",
      "opacity": 0.55,
      "at": 0.0,
      "duration": 8.22,
      "credit": "AI 生成影片（H3）"
    },
    {
      "frame": "03-suction",
      "image": "speirling",
      "mode": "card",
      "label_side": "right",
      "box": [
        700,
        96,
        420,
        273
      ],
      "text_width": 400,
      "at": 11.9,
      "label": "真的做得到：英國 McMurtry Spéirling 風扇吸地車，2022 年已實際倒掛行駛",
      "credit": "Photo: Calreyn88 · CC BY-SA 4.0 · Wikimedia Commons"
    },
    {
      "frame": "05-thrusters",
      "image": "mmu",
      "mode": "card",
      "box": [
        1520,
        430,
        320,
        320
      ],
      "at": 10.6,
      "label": "老前輩：NASA 載人機動裝置（1984）也用氮氣冷氣推進器",
      "credit": "Photo: NASA · Public domain"
    },
    {
      "frame": "09-recap",
      "video": "assets/videos/gen/v-hover/clip.mp4",
      "mode": "background",
      "after": "09-recap-ground",
      "opacity": 0.45,
      "at": 4.5,
      "duration": 5.7,
      "credit": "AI 生成影片（H3）",
      "hide": [
        "09-recap-car"
      ],
      "hide_at": 0.0
    },
    {
      "frame": "06-limits",
      "video": "assets/videos/gen/v-landing/clip.mp4",
      "mode": "card",
      "label_side": "right",
      "box": [
        90,
        90,
        560,
        315
      ],
      "text_width": 380,
      "at": 1.7,
      "duration": 5.0,
      "out": 6.2,
      "label": "氣瓶一空，推力就沒了：只能「跳一下」，然後落回地面",
      "credit": "AI 生成影片（H3）· 示意"
    }
  ]
}
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_MEDIA_EXAMPLE_JSON_3E11C0FFA3

# code-animation-video/assets/explainer/shared-asset.example.svg
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/shared-asset.example.svg")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/shared-asset.example.svg" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_SHARED_ASSET_EXAMPLE_SVG_6F4FF4A843'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" width="1000" height="300" fill="none" stroke="#1F2BE0" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
  <!-- Shared invented supercar side view (示意圖). No logo. ViewBox 0 0 1000 300; road line at y=262.
       Copy these paths verbatim into every frame that shows the car; scale the whole <g> uniformly.
       Rigid parts: #car, #car-cutaway (never reshape). Linear part: #road may be lengthened along x.
       List both kinds in _dispatch_context.md "Shared assets". -->
  <g id="car">
    <!-- body: low wedge, rear at left, nose at right -->
    <path id="car-body" d="M 60 222 L 60 168 C 60 152 76 142 104 140 L 360 132 C 410 104 460 98 520 98 C 580 98 620 110 668 134 L 898 176 C 934 184 950 198 950 210 L 946 222 L 834 222 A 54 54 0 1 0 726 222 L 284 222 A 54 54 0 1 0 176 222 Z"/>
    <!-- side window -->
    <path id="car-window" d="M 392 132 C 430 112 470 108 520 108 C 570 108 604 118 640 134 Z" stroke-width="2"/>
    <!-- wheels: rear (230,226) and front (780,226) -->
    <g id="car-wheels">
      <circle cx="230" cy="226" r="36"/><circle cx="230" cy="226" r="13" stroke-width="2"/>
      <circle cx="780" cy="226" r="36"/><circle cx="780" cy="226" r="13" stroke-width="2"/>
    </g>
  </g>
  <!-- cutaway parts: show only in cutaway frames -->
  <g id="car-cutaway" stroke-width="2">
    <!-- floor line (inner) -->
    <path id="car-floor" d="M 290 208 L 720 208"/>
    <!-- four fan rotors along the floor, centers (360,214) (450,214) (540,214) (630,214), r=12 -->
    <g id="car-fans">
      <circle cx="360" cy="214" r="12"/><path d="M 348 214 L 372 214 M 360 202 L 360 226"/>
      <circle cx="450" cy="214" r="12"/><path d="M 438 214 L 462 214 M 450 202 L 450 226"/>
      <circle cx="540" cy="214" r="12"/><path d="M 528 214 L 552 214 M 540 202 L 540 226"/>
      <circle cx="630" cy="214" r="12"/><path d="M 618 214 L 642 214 M 630 202 L 630 226"/>
    </g>
    <!-- skirts: rear (x 62..72) and front (x 934..944), from floor y=222 down to road y=260 -->
    <g id="car-skirts">
      <rect x="62" y="222" width="10" height="38"/>
      <rect x="934" y="222" width="10" height="38"/>
    </g>
    <!-- thruster nozzles: rear main (pointing back, at x=60) and corner down-thrusters -->
    <g id="car-thrusters">
      <path id="thr-rear" d="M 60 186 L 40 180 L 40 204 L 60 198 Z"/>
      <path id="thr-down-rear" d="M 112 222 L 106 236 L 130 236 L 124 222 Z"/>
      <path id="thr-down-front" d="M 878 222 L 872 236 L 896 236 L 890 222 Z"/>
    </g>
  </g>
  <!-- road line -->
  <path id="road" d="M 0 262 L 1000 262" stroke-width="2"/>
</svg>
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_SHARED_ASSET_EXAMPLE_SVG_6F4FF4A843

# code-animation-video/assets/explainer/shots.example.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/shots.example.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/shots.example.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_SHOTS_EXAMPLE_JSON_03EAAA9C3F'
{
  "_comment": "Example from the Tesla Roadster explainer: per frame, [clause index, what appears] pairs. Clause indexes point into audio_meta.json voices[].words. 'device' names how the frame explains (hyperframes references/types/explainer.md), 'motion' the moves in references/motion.md terms.",
  "1": {
    "device": "continuous transformation",
    "motion": "discrete text sequence, counting dynamic scale",
    "note": "keep the full-screen statement-per-beat build onto a payoff; the payoff is a question mark instead of a spring-pop logo",
    "focal": "三個大字事實（倒掛／飛起來／0.81 秒）與最後的問號",
    "roles": "graph-paper grid + top/bottom hairlines = background · fact words = foreground subject · 「0→60 mph ≈ 97 km/h · Tesla 宣稱」 chrome = supporting",
    "sfx": "soft whoosh on each fact, low thud on the question mark",
    "scenes": [
      [
        0,
        "Centered. Only the grid and hairlines; 「倒掛」 enters as one display-hero word, upside down, and flips 180° to upright on `move` ease as the VO says 倒掛 — the flip IS the idea."
      ],
      [
        1,
        "Hard-cut word swap: 「倒掛」 is replaced in place by 「飛起來」, which rises ~6% of frame height and settles (enter ease)."
      ],
      [
        2,
        "Swap again: a vbig-numeral 「0」 appears and counts up through 「0.81 秒」 across the 不到一秒 / 衝到時速九十七公里 clauses; the small chrome tag 「0→60 mph ≈ 97 km/h · Tesla 宣稱」 types in under it."
      ],
      [
        4,
        "The three facts collapse into a single left-aligned stack (倒掛 / 飛起來 / 0.81 秒, headline size) while a large 「？」 in inverted cobalt block lands right of center on the 這是一台車 cue; hold still to the end."
      ]
    ]
  },
  "2": {
    "device": "the object is the explanation",
    "motion": "svg path draw, dynamic content sequencing",
    "note": "frame-then-fill: the car silhouette draws on, then three numbered slots fill one by one",
    "focal": "跑車側面剪影（示意圖）",
    "roles": "grid = background · car line art = foreground subject (≈55% width, centered, upper half) · three numbered slots = supporting (row beneath the car) · source chrome = supporting",
    "sfx": "pen-scratch tick as the silhouette draws, three soft ticks for the slots",
    "scenes": [
      [
        0,
        "The car silhouette self-draws (SVG path draw, wheels last) across the 特斯拉…Roadster clause; DM Mono chrome 「2026/10/15 發表 · 示意圖」 appears top-left after the draw completes."
      ],
      [
        1,
        "Under the car three empty square slots appear with numerals ①②③ and the labels 倒掛／滯空／加速 (staggered ~0.2 s) as the VO says 三個神奇配備."
      ],
      [
        2,
        "On 國中理化學過的原理 each slot gains its principle in Newsreader/Noto Serif: 壓力差 → 作用力與反作用力 → 摩擦力, staggered; slot ① inverts briefly to cobalt as a pointer to the next chapter. Bottom-left chrome 「性能數字皆為 Tesla 發表會宣稱」. Hold."
      ]
    ]
  },
  "3": {
    "device": "one diagram that grows",
    "motion": "svg path draw, svg icon enrichment, dynamic content sequencing",
    "note": "cutaway diagram built layer by layer",
    "focal": "車子剖面圖：車底四具風扇、裙邊、低壓區",
    "roles": "grid = background · car cutaway on a road line = foreground subject (≈60% width, asymmetric 60/40 left) · pressure arrows + 「低壓」「大氣壓」 labels = supporting (right rail labels)",
    "sfx": "fan spin-up whir under the fan clause, a soft air-seal 'thunk' on the skirts",
    "scenes": [
      [
        0,
        "Chapter card: 「① 倒掛」 slams in as an inverted cobalt block top-left (display-chapter), the car silhouette from frame 2 is already on the road line."
      ],
      [
        2,
        "The car turns into a cutaway: the underbody line draws, then four small round fan rotors pop in along the floor (stagger ~0.09 s) and start spinning (live SVG, continuous)."
      ],
      [
        3,
        "Airflow: dotted cobalt lines stream from under the car out through the fans and away (dash-flow); the dots under the car thin out."
      ],
      [
        4,
        "Two skirt plates slide down at the front and rear edges and seal the gap to the road; label 「裙邊」 ticks in."
      ],
      [
        5,
        "The underbody region fills with sparse dots and the label 「低壓」 appears beneath the car."
      ],
      [
        6,
        "Dense arrows from above and the sides push toward the car body (draw-on, stagger), label 「大氣壓」 on the right rail; the whole car settles 4px down onto the road on `land` ease. Hold with only fans + airflow alive."
      ]
    ]
  },
  "4": {
    "device": "the worked example",
    "motion": "svg icon enrichment, counting dynamic scale, stat bars and fills, dynamic content sequencing",
    "note": "worked example: the same cutaway flips upside down while a formula assembles term by term",
    "focal": "倒掛的車 + 逐行出現的估算算式",
    "roles": "grid = background · inverted car on a ceiling track = foreground subject (left 55%) · formula column = foreground secondary (right 40%) · 「估算」 tag = supporting",
    "sfx": "slow rotation whoosh as the stage flips, typewriter ticks for each formula line",
    "scenes": [
      [
        0,
        "The whole frame-3 stage (car + road line) rotates 180° on `move` ease so the road becomes a ceiling track and the car hangs upside down; fans keep spinning. A big 「？」 sits beside it on 要多大的吸力."
      ],
      [
        1,
        "Formula column, line 1 assembles: 「1,700 kg → 重力 ≈ 16,700 N」 (numbers count up), DM Mono units."
      ],
      [
        2,
        "Line 2: 「÷ 車底面積 4 m²」 and a dashed rectangle outlines the car floor area in the diagram."
      ],
      [
        3,
        "Line 3 lands: 「= 壓力差 ≈ 4,200 Pa」, then the result line inverts into a cobalt block 「≈ 大氣壓的 4%」 with a pixel-stack bar showing 4 of 100 cells filled; tag 「估算」."
      ],
      [
        4,
        "Hold the finished stage still ≥ 1 s (only fans alive) through 就能倒掛不掉下來."
      ]
    ]
  },
  "5": {
    "device": "one diagram that grows",
    "motion": "svg path draw, svg icon enrichment, dynamic content sequencing",
    "note": "action/reaction paired arrows on the cutaway",
    "focal": "四角向下推進器噴氣 + 一對大小相等、方向相反的箭頭",
    "roles": "grid = background · car cutaway (thrusters visible at the four corners) = foreground subject (centered, ≈55%) · paired arrows + labels = foreground secondary · 「高壓空氣 ≈ 10,000 psi · 不燃燒」 chip = supporting",
    "sfx": "sharp compressed-air hiss on the jet, soft rising tone as the car lifts",
    "scenes": [
      [
        0,
        "Chapter card 「② 滯空」 slams in as an inverted cobalt block top-left; the car is back upright on the road line, thrusters drawn as small nozzles at the corners."
      ],
      [
        2,
        "A chip 「SpaceX 冷氣推進器」 with sub-label 「高壓空氣 ≈ 10,000 psi · 不燃燒 · Tesla 宣稱」 types in at upper right; a thin leader line points to a nozzle."
      ],
      [
        3,
        "The nozzles fire: short-dash cobalt jets burst downward from each corner (dash-flow, fast)."
      ],
      [
        4,
        "A thick down arrow labeled 「氣體 ↓ 作用力」 draws under the car."
      ],
      [
        5,
        "A matching up arrow 「車子 ↑ 反作用力」 draws above the car at the same length, and the car lifts off the road line by ~8% of frame height on `enter` ease."
      ],
      [
        6,
        "A caption block 「大小相等 · 方向相反」 inverts in cobalt between the arrows; hold with jets alive."
      ]
    ]
  },
  "6": {
    "device": "the object is the explanation",
    "motion": "stat bars and fills, svg icon enrichment",
    "note": "a resource bar drains while the hop resolves",
    "focal": "氣瓶存量 pixel-stack 條從滿到空",
    "roles": "grid = background · airborne car = foreground subject (left 55%) · tank pixel-stack bar + 「幾秒」 timeline = foreground secondary (right rail) · 「跳一下 ≠ 飛行」 = payoff text",
    "sfx": "hiss that thins out as the tank drains, a soft landing thump",
    "scenes": [
      [
        0,
        "The car hangs in the air with jets firing; on the right a vertical pixel-stack tank bar 「氣瓶」 appears full (cells on)."
      ],
      [
        1,
        "Cells switch off top-down in quick steps across 全力噴只撐得了幾秒; a mono timeline under it is marked only 「0 s … 幾秒」."
      ],
      [
        2,
        "Jets cut as the bar empties; the car drops back to the road line on `land` ease (one small settle) — 跳一下."
      ],
      [
        3,
        "Small attitude arrows flick at the front and rear nozzles (one quick tilt-and-level) on 控制姿態."
      ],
      [
        4,
        "Payoff text 「跳一下 ≠ 飛行」 (display-chapter, the 「≠」 in an inverted block) lands upper right; hold still."
      ]
    ]
  },
  "7": {
    "device": "a number that lands (data)",
    "motion": "stat bars and fills, counting dynamic scale, dynamic content sequencing",
    "note": "keep numbers-as-hero with a bar that grows to land one hero metric; the surface is a horizontal g-scale of pixel-stack cells instead of a ring",
    "focal": "水平加速度刻度尺（g）上的兩條 pixel-stack 長條",
    "roles": "grid = background · g-scale strip = foreground subject (full-width strip, centered vertically ≈ y 450) · formula 「摩擦力 = μ × 正向力」 = supporting (top-left) · value labels = supporting",
    "sfx": "tick per scale mark, a rising tone as the 3.4 g bar overshoots the first",
    "scenes": [
      [
        0,
        "Chapter card 「③ 加速」 slams in as an inverted cobalt block top-left."
      ],
      [
        2,
        "The formula 「摩擦力 = μ × 正向力」 assembles term by term at top-left; a full-width scale strip draws with ticks 0 / 1 / 2 / 3 / 4 g (DM Mono)."
      ],
      [
        4,
        "Bar ① grows cell by cell to 1.5 g, labelled 「頂級跑車輪胎 ≈ 1.5 g → 0→100 約 1.9 秒」 with tag 「估算」; the 1.5 g value counts up."
      ],
      [
        6,
        "Bar ② (inverted cobalt cells) grows past bar ① all the way to 3.4 g while 「0.81 秒 → 97 km/h · Tesla 宣稱」 types above it; the 3.4 g value counts up and lands as a vbig-numeral."
      ],
      [
        7,
        "A bracket marks the gap between 1.5 g and 3.4 g with 「× 2.3」; hold still ≥ 1 s."
      ]
    ]
  },
  "8": {
    "device": "one diagram that grows",
    "motion": "stat bars and fills, dynamic content sequencing",
    "note": "build-up on the same g-scale: two boosts stack onto the tire bar until they reach 3.4 g",
    "focal": "同一條 g 刻度尺：輪胎長條 + 兩段補強",
    "roles": "grid = background · g-scale strip (same as frame 7) = foreground subject · the formula with 「正向力」 = foreground secondary (upper left) · small car icons for each boost = supporting",
    "sfx": "air-seal thunk on the suction boost, compressed-air burst on the thruster boost, a clean ding when the stack reaches 3.4 g",
    "scenes": [
      [
        0,
        "The frame-7 scale holds; bar ② fades to a dashed outline 「目標 3.4 g」 and a 「？」 sits at its end on 怎麼做到."
      ],
      [
        1,
        "Callback to frame 3: a tiny cutaway car with downward pressure arrows appears above the strip, label 「吸地力」."
      ],
      [
        2,
        "In the formula, 「正向力」 scales up and inverts to a cobalt block (emphasis by inversion)."
      ],
      [
        3,
        "Bar ① extends: a second segment of cells stacks onto the 1.5 g tire bar, labelled 「摩擦力變大」."
      ],
      [
        4,
        "A thick forward arrow from a rear thruster icon pushes a third segment onto the bar, labelled 「推進器直接推 · 不經過輪胎」."
      ],
      [
        5,
        "The stacked bar reaches the dashed 3.4 g target, the outline turns solid; brief hold."
      ]
    ]
  },
  "9": {
    "device": "one diagram that grows",
    "motion": "dynamic content sequencing, svg path draw",
    "note": "one restrained reveal, then a still hold; content is the three principle slots from frame 2 plus one closing line",
    "focal": "三個原理格子排成一列",
    "roles": "grid = background · three principle slots (triptych, upper half) = foreground subject · closing line = foreground secondary · source chrome = supporting",
    "sfx": "three soft ticks, then silence",
    "scenes": [
      [
        0,
        "Triptych: slot 「壓力差」 appears (slide-up crossfade) in the left third."
      ],
      [
        1,
        "Slot 「作用力與反作用力」 appears in the middle third."
      ],
      [
        2,
        "Slot 「摩擦力」 appears in the right third."
      ],
      [
        3,
        "The car silhouette from frame 2 draws on small beneath the slots."
      ],
      [
        4,
        "Closing line 「神奇配備 = 你學過的物理」 lands centered below (display-chapter); chrome 「性能數字皆為 Tesla 2026/10/15 發表會宣稱 · 量產目標 2028 年」 bottom-left above the caption band. Hold still to the end."
      ]
    ]
  }
}
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_SHOTS_EXAMPLE_JSON_03EAAA9C3F

# code-animation-video/assets/explainer/theme.example.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/theme.example.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/theme.example.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_THEME_EXAMPLE_JSON_3F00FB4F31'
{
  "_comment": "A theme is three colours plus a single typeface, applied the way a slide master would be. fg draws text and line art, bg paints the ground, accent is the only highlight. Under 'source' go the colours the frames were drawn with (here the cobalt-grid preset palette); theme.py swaps each of them for a theme colour. 'accents' is keyed by frame file stem and lists CSS selectors per mode: block, fill, text or stroke (details in references/theme-json.md). 'font' names the one typeface every text ends up in (explainer_build.py captions declares it for the captions too); the default is GenSeki Gothic Bold, which scripts/fetch_fonts.py puts in place. 'caption' is the fallback face for captions when 'font' is missing (and what the legacy patch_captions.py reads), so point it at a font file already sitting in assets/fonts/. fg/bg/accent are this skill's defaults (taken from the upstream Tesla Roadster explainer, MIT); the frame ids and selectors under 'accents' are made-up placeholders.",
  "fg": "#F2F0EA",
  "bg": "#121212",
  "accent": "#FF7A1A",
  "source": {
    "paper": [
      "#E6E0CE",
      "#F0EBDE"
    ],
    "ink": [
      "#1F2BE0"
    ],
    "ink_soft": [
      "#4F5ADB",
      "#5560E5"
    ],
    "ink_rgb": "31,43,224"
  },
  "hairlines": {
    "bottom": "880px",
    "top": "3cqw"
  },
  "font": {
    "family": "GenSekiGothic",
    "weight": 700,
    "file": "GenSekiGothic2TW-B.otf"
  },
  "caption": {
    "latin": "Hanken Grotesk",
    "cjk": "GenSekiGothic",
    "weight": 700,
    "cjk_file": "GenSekiGothic2TW-B.otf"
  },
  "font_stacks": {
    "NotoSansTC": "Hanken Grotesk",
    "NotoSerifTC": "Newsreader"
  },
  "accents": {
    "01-question": {
      "text": [
        "[id=\"01-question-why\"]"
      ],
      "block": [
        "[id=\"01-question-title\"]"
      ]
    },
    "02-sunlight": {
      "fill": [
        "[class~=\"02-sunlight-band\"]"
      ]
    },
    "03-scatter": {
      "block": [
        "[id=\"03-scatter-chap\"]"
      ],
      "text": [
        "[id=\"03-scatter-ratio\"]"
      ]
    },
    "04-wavelength": {
      "text": [
        "[id=\"04-wavelength-nm\"]",
        "[id=\"04-wavelength-label\"]"
      ],
      "fill": [
        "[id=\"04-wavelength-blue\"]"
      ]
    },
    "05-sunset": {
      "block": [
        "#\\30 5-sunset-chap"
      ],
      "fill": [
        ".\\30 5-sunset-cell"
      ],
      "text": [
        "#\\30 5-sunset-angle",
        "#\\30 5-sunset-unit"
      ]
    },
    "06-recap": {
      "block": [
        "[class~=\"06-recap-answer\"]"
      ]
    }
  }
}
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_THEME_EXAMPLE_JSON_3F00FB4F31

# code-animation-video/assets/explainer/three_scene.example.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/three_scene.example.html")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/three_scene.example.html" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_THREE_SCENE_EXAMPLE_HTML_D3D8A0DCB0'
<!--
  three.js 3D frame template for mode A (code-animation-video). Copy it to compositions/frames/NN-name.html,
  replace every FRAME_ID with this frame's composition id (the data-composition-id of its host div in
  index.html), then rewrite the "scene" and "cues" sections. Rules: references/threejs-frames.md.
  Example: a tilted planet, a thick axis and one label; the camera pushes in over three cues.
  Must keep: (1) the three.min.js <script> inside this <template>; (2) every visible state computed from
  FRAME time (hf-seek sends ROOT time, so subtract this frame's start); (3) colours as "#rrggbb" strings
  so theme.py can recolour them, never 0x numbers; (4) preserveDrawingBuffer: true; (5) the two GSAP
  tags from _dispatch_context.md inside this <template> (they must match the ones index.html uses).
  Example colours (#3E7CC9, #FF7A1A, #F2F0EA, #121212, the light colours) are placeholders. Materials take
  frame.md's ink / ink-soft (theme.py turns them into the main colour). A colour that is content itself (the
  orange axis here) stays as written: list it under content colours in _dispatch_context.md. The accent
  cannot reach inside the canvas: give it only to HTML labels through an accent-* class.
  The background is the page's (transparent canvas), so this frame needs no full-bleed .clip element. Keep
  labels at least ~60 px inside the frame edges: adjust the label offset in pin() for your shot.
  Adapted from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
-->
<template>
<style>
#root{position:absolute;inset:0;overflow:hidden}
[id="FRAME_ID-canvas"]{position:absolute;left:0;top:0;width:100%;height:100%}
[class~="FRAME_ID-lab"]{position:absolute;opacity:0;transform:translate(-50%,-50%);white-space:nowrap;
  font-size:42px;line-height:1.25;padding:6px 20px;border-radius:14px;background:#F2F0EA;color:#121212}
/* frame ids start with a digit (03-globe), so "#03-…" / ".03-…" are invalid CSS: use attribute selectors.
   labels are sized in px: cqw needs a container-type ancestor, without one the text comes out tiny */
</style>
<div id="root" data-composition-id="FRAME_ID" data-width="1920" data-height="1080">
  <canvas id="FRAME_ID-canvas" width="1920" height="1080"></canvas>
  <!-- a label on a 3D object: plain HTML, re-positioned every frame from the projected 3D point;
       the accent-block class lets theme.py give it the accent colour -->
  <div id="FRAME_ID-lab-axis" class="FRAME_ID-lab accent-block">地軸傾斜 23.5°</div>
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js" integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/CustomEase.min.js" integrity="sha384-Sjkr6w0fFKkxtEQY7MVGUGYK7lNjV5adCOLTzv8eBXdW2xDCLMNz5mo+iXchMXTh" crossorigin="anonymous"></script>
<script src="assets/lib/three.min.js"></script>
<script>
(function () {
  const ID = "FRAME_ID", W = 1920, H = 1080;
  // this frame's start: hf-seek gives root time, so read data-start from the host div in index.html
  const host = document.querySelector('[data-composition-id="' + ID + '"][data-start]');
  const T0 = host ? parseFloat(host.getAttribute("data-start")) || 0 : 0;
  const DUR = host ? parseFloat(host.getAttribute("data-duration")) || 6 : 6;

  // helpers, all pure functions of t
  const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
  const inOut = (u) => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  const span = (t, a, b) => inOut(clamp((t - a) / (b - a), 0, 1));
  const visible = (t, a, b, d = 0.35) => Math.min(clamp((t - a) / d, 0, 1), clamp((b - t) / d, 0, 1));
  const col = (hex) => new THREE.Color(hex);

  // cues in FRAME seconds (from shots.json / the narration clauses), never root seconds
  const CUE = { push: [0.0, 3.0], axis: 1.2, label: 2.0 };

  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById(ID + "-canvas"),
    antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor("#000000", 0);
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(32, W / H, 0.1, 200);
  scene.add(new THREE.HemisphereLight(col("#FFF4E0"), col("#3A3530"), 0.8));
  const keyLight = new THREE.DirectionalLight(col("#FFE6C8"), 0.9); keyLight.position.set(-5, 6, 4); scene.add(keyLight);
  const rimLight = new THREE.DirectionalLight(col("#9CC8FF"), 0.5); rimLight.position.set(5, 2, -6); scene.add(rimLight);

  // scene: planet and axis
  const tilt = new THREE.Group(); tilt.rotation.z = -23.5 * Math.PI / 180; scene.add(tilt);
  const planet = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.MeshLambertMaterial({ color: col("#3E7CC9") }));
  tilt.add(planet);
  // a visible line is a thin cylinder (WebGL lines are 1 px); many segments -> InstancedMesh
  const axisMat = new THREE.MeshBasicMaterial({ color: col("#FF7A1A"), transparent: true });
  const axis = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 3, 12), axisMat); tilt.add(axis);

  // 3D point -> screen position for an HTML label; hide it once it is behind the camera
  const P = new THREE.Vector3();
  function pin(id, point, opacity, dx = 0, dy = 0) {
    const el = document.getElementById(id); P.copy(point).project(cam);
    el.style.left = ((P.x + 1) / 2 * W + dx) + "px"; el.style.top = ((1 - P.y) / 2 * H + dy) + "px";
    el.style.opacity = P.z < 1 ? opacity.toFixed(3) : 0;
  }
  const tip = new THREE.Vector3();

  function renderAt(rootTime) {
    const t = rootTime - T0;
    const u = span(t, CUE.push[0], CUE.push[1]);
    const dist = 11 - 5 * u, pitch = (18 - 8 * u) * Math.PI / 180, yaw = (-35 + 20 * u) * Math.PI / 180;
    cam.position.set(dist * Math.cos(pitch) * Math.sin(yaw), dist * Math.sin(pitch), dist * Math.cos(pitch) * Math.cos(yaw));
    cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
    planet.rotation.y = t * 0.6;
    const grow = span(t, CUE.axis, CUE.axis + 0.8); axis.scale.set(1, Math.max(grow, 0.001), 1); axisMat.opacity = grow;
    tilt.updateMatrixWorld(); tip.set(0, 1.5, 0); tilt.localToWorld(tip);
    pin(ID + "-lab-axis", tip, visible(t, CUE.label, DUR + 9), 150, 60);   // beside the tip, >= 60 px from the top edge
    renderer.render(scene, cam);
  }

  // register: a GSAP timeline as long as this frame, the seek listener, and build-ready
  const tl = gsap.timeline({ paused: true }); tl.set({}, {}, DUR);
  window.__timelines = window.__timelines || {}; window.__timelines[ID] = tl;
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady[ID] = (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => renderAt(T0));
  renderAt(T0);
})();
</script>
</template>
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_THREE_SCENE_EXAMPLE_HTML_D3D8A0DCB0

# code-animation-video/assets/explainer/video_config.example.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video_config.example.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video_config.example.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_CONFIG_EXAMPLE_JSON_8C8E855CC7'
{
  "_comment": "How THIS machine generates MiniMax H3 clips with `ai_video.py run` (the default config runner). Default: the reference runner scripts/h3_runner.py talking to ComfyUI 0.36+ with the official Comfy-Org/MiniMax-H3 model files (about 26 GB VRAM on an NVIDIA GPU). Replace <skill> with this skill's folder; add \"--comfy\", \"http://host:8188\" when ComfyUI runs on another machine (a rented cloud GPU counts as uploading the stills and prompts). Check first with: python3 h3_runner.py --check. Placeholders filled in by ai_video.py run: {spec} = shot spec JSON, {out} = clip folder, {prompt} = <out>/prompt.txt, {first_frame} = absolute path of the first-frame still (empty if none). Any other runner works if it writes <out>/clip.mp4. An Apple Silicon Mac with 64 GB and media-asset-kit's h3local installed: use `ai_video.py run --runner h3local` instead. No GPU: use `ai_video.py run --runner minimax-cloud`. Neither needs video_config.json.",
  "runner": [
    "python3",
    "<skill>/scripts/h3_runner.py",
    "{spec}",
    "--out",
    "{out}",
    "--prompt",
    "{prompt}",
    "--first-frame",
    "{first_frame}"
  ]
}
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_CONFIG_EXAMPLE_JSON_8C8E855CC7

# code-animation-video/assets/explainer/video-specs/v-hook.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-hook.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-hook.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_HOOK_JSON_B56F8B46D6'
{ "duration": 8.5, "size": [1344, 768], "seed": 1015, "draft": true,
  "style": "a cinematic, photoreal night-time automotive commercial shot, high contrast, deep near-black shadows with orange rim light, no text, no logos",
  "setting": "a giant curved concrete loop track at night high above a valley of city lights",
  "first_frame": "../../../images/gen/hook-loop.png",
  "subjects": [ {"key": "car", "desc": "a sleek unbranded low two-seat electric hypercar, dark grey with orange rim light, no badges or text"} ],
  "shots": [ {"camera": "The camera tracks smoothly alongside the car at a medium speed.",
              "action": "The car drives upside down along the inside ceiling of the loop, held firmly against the concrete; thin white air streaks are pulled from under its body; the orange track lights streak past.",
              "dialogue": [], "at": null} ],
  "soundscape": "A deep electric motor whine and a strong rushing wind, echoing off the concrete track.",
  "music": "N/A" }
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_HOOK_JSON_B56F8B46D6

# code-animation-video/assets/explainer/video-specs/v-hover.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-hover.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-hover.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_HOVER_JSON_2BA1D33159'
{ "duration": 6.0, "size": [1344, 768], "seed": 3030, "draft": true,
  "style": "a cinematic, photoreal night-time automotive commercial shot, high contrast, deep near-black shadows with orange rim light, no text, no logos",
  "setting": "a dark wet runway at night with small orange edge lights",
  "first_frame": "../../../images/gen/hover-jets.png",
  "subjects": [ {"key": "car", "desc": "a sleek unbranded electric hypercar, dark grey with orange rim light, no badges or text"} ],
  "shots": [ {"camera": "The camera slowly pushes in toward the car.",
              "action": "The car hovers steadily about one metre above the runway on four bright white jets of compressed air; mist billows and swirls outward across the wet ground; reflections ripple.",
              "dialogue": [], "at": null} ],
  "soundscape": "A steady loud hiss of compressed air jets and swirling wind over a wet runway.",
  "music": "N/A" }
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_HOVER_JSON_2BA1D33159

# code-animation-video/assets/explainer/video-specs/v-landing.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-landing.json")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/video-specs/v-landing.json" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_LANDING_JSON_E3FB660F55'
{ "duration": 5.0, "size": [1344, 768], "seed": 2026, "draft": true,
  "style": "a cinematic, photoreal night-time automotive commercial shot, high contrast, deep near-black shadows with orange rim light, no text, no logos",
  "setting": "a dark wet runway at night with small orange edge lights",
  "first_frame": "../../../images/gen/hover-jets.png",
  "subjects": [ {"key": "car", "desc": "a sleek unbranded electric hypercar, dark grey with orange rim light, no badges or text"} ],
  "shots": [ {"camera": "The camera holds a static shot on a tripod.",
              "action": "The car hovers about one metre above the runway on four bright white jets of compressed air; the jets sputter and stop, the car drops straight down and lands on its wheels with a small bounce, and the white mist slowly drifts away.",
              "dialogue": [], "at": null} ],
  "soundscape": "A loud hiss of compressed air that sputters out, a heavy thump as the car lands, then quiet dripping on the wet runway.",
  "music": "N/A" }
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_EXPLAINER_VIDEO_SPECS_V_LANDING_JSON_E3FB660F55

# code-animation-video/assets/starter/index.html
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/index.html")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/index.html" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_INDEX_HTML_F30B5044D6'
<!doctype html>
<!--
  code-animation-video starter (HyperFrames root composition, 1920x1080).
  Copy this folder into the video project, then replace the demo scenes.

  Contract kept by every edit:
  - One paused GSAP timeline registered as window.__timelines["main"]; every
    motion, camera move, canvas frame and caption is placed on it, so any
    frame can be rendered by seeking. No Math.random(), Date.now(),
    requestAnimationFrame or standalone gsap.to().
  - The root data-duration equals the measured audio length (audio_probe.py).
  - Words on screen come from timeline.js (lyrics_timeline.py js) or are typed
    here verbatim from the brief. Never draw words inside generated images.
  - audio/track.wav is the user's song/narration or the synth_score.py bed.
    For a declared silent cut, delete the <audio> element.
-->
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <!-- Google Fonts (OFL). Rendering needs network access; check the glyph style in a zoomed spot frame. -->
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@400;700&family=Noto+Sans+TC:wght@500;700&display=block"
      rel="stylesheet"
    />
    <script
      src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"
      integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2"
      crossorigin="anonymous"
    ></script>
    <script src="timeline.js"></script>
    <style>
      :root {
        --paper: #f4ecdc;
        --ink: #2f3b35;
        --chalk: #fdfbf5;
        --board: #2e4a3f;
        --accent: #e8a23a;
        --hand: "LXGW WenKai TC", serif;
        --sans: "Noto Sans TC", sans-serif;
      }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1920px; height: 1080px; overflow: hidden; background: var(--board); }
      body { font-family: var(--hand); color: var(--chalk); }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; }

      /* Layers, back to front: board, dust canvas, camera (scenes), captions. */
      .board { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 40%, #3a5a4d 0%, var(--board) 70%); }
      .grain { position: absolute; inset: 0; opacity: 0.18; mix-blend-mode: overlay; }
      #camera { position: absolute; inset: 0; transform-origin: 50% 50%; }
      .scene { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }
      .scene svg { width: 1920px; height: 1080px; overflow: visible; }
      /* CSS beats SVG presentation attributes: a class that sets fill or opacity overrides
         fill="..." / opacity="..." on every element that carries it. Keep such classes
         for strokes only, and give filled shapes their own class or attributes. */
      .chalk-line { fill: none; stroke: var(--chalk); stroke-width: 7; stroke-linecap: round; stroke-linejoin: round; }
      .title {
        position: absolute; left: 0; right: 0; top: 150px; text-align: center;
        font-size: 96px; font-weight: 700; letter-spacing: 0.06em;
      }
      #dust { position: absolute; inset: 0; width: 1920px; height: 1080px; pointer-events: none; }

      /* Caption safe area: inside 5% margins, at most two lines. */
      #captions { position: absolute; left: 96px; right: 96px; bottom: 80px; height: 200px; }
      .cue {
        position: absolute; left: 0; right: 0; bottom: 0; text-align: center;
        opacity: 0; visibility: hidden;
      }
      /* A soft backplate keeps captions readable on dark boards and light paper alike,
         so caption colour never has to follow the scene. */
      .cue span {
        display: inline-block; padding: 8px 28px; border-radius: 14px;
        background: rgba(24, 30, 27, 0.62);
        font-family: var(--sans); font-size: 60px; font-weight: 700; line-height: 1.35;
        color: #fffdf6;
      }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="12" data-width="1920" data-height="1080">
      <div class="board"></div>
      <svg class="grain" width="1920" height="1080" aria-hidden="true">
        <filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" /></filter>
        <rect width="100%" height="100%" filter="url(#noise)" />
      </svg>

      <!-- Decorative dust sits behind the scenes so it never covers text. -->
      <canvas id="dust" width="1920" height="1080" data-layout-ignore></canvas>

      <div id="camera">
        <!-- Scene 1 (0-6 s): one chalk stroke draws an open book while the title writes in. -->
        <div class="scene" id="scene-book">
          <svg viewBox="0 0 1920 1080" aria-hidden="true">
            <path id="book" class="chalk-line"
              d="M960 760 C820 700 650 700 520 740 L520 470 C650 430 820 430 960 500 C1100 430 1270 430 1400 470 L1400 740 C1270 700 1100 700 960 760 L960 500" />
          </svg>
          <div class="title" id="title">示範：一筆畫出的課本</div>
        </div>
        <!-- Scene 2 (5-12 s): the book's spine grows into a tree; the camera follows it up.
             Keep drawings above y=780 at every camera position: the caption band is below. -->
        <div class="scene" id="scene-tree">
          <svg viewBox="0 0 1920 1080" aria-hidden="true">
            <path id="trunk" class="chalk-line" d="M960 700 C950 600 975 530 960 420 C948 330 965 260 960 170" />
            <path id="branches" class="chalk-line"
              d="M960 420 C900 380 840 360 780 300 M962 360 C1030 320 1090 300 1150 240 M960 260 C910 230 880 200 860 150 M961 230 C1010 200 1040 170 1060 120" />
            <!-- Static position on the outer group, animation on the inner one (see popIn). -->
            <g transform="translate(1150 240)">
              <g id="blossom"><circle r="26" fill="none" stroke="#e8a23a" stroke-width="6" /></g>
            </g>
          </svg>
        </div>
      </div>

      <div id="captions"></div>

      <audio id="track" src="audio/track.wav" data-start="0" data-duration="12" data-track-index="9" data-volume="1"></audio>
    </div>

    <script>
      (function () {
        const DURATION = 12; // keep equal to the root data-duration
        window.__timelines = window.__timelines || {};
        const tl = gsap.timeline({ paused: true });

        // Line drawing: hide each path behind its own dash, then tween the offset to 0.
        // The gap is longer than the path and the start offset adds a margin, so a round
        // line cap cannot leave a dot at the start point before drawing begins.
        function drawPath(selector, at, seconds) {
          document.querySelectorAll(selector).forEach((path) => {
            const length = path.getTotalLength();
            tl.fromTo(path, { strokeDasharray: `${length} ${length + 40}`, strokeDashoffset: length + 20 },
              { strokeDashoffset: 0, duration: seconds, ease: "power1.inOut" }, at);
          });
        }

        // Scene 1: frame 0 already shows the title (it is the thumbnail); the
        // book starts drawing at once and the camera never stands still.
        drawPath("#book", 0, 3.2);
        tl.fromTo("#title", { opacity: 0.85, y: 0 }, { opacity: 1, y: -12, duration: 4.6, ease: "sine.inOut" }, 0);
        tl.fromTo("#camera", { scale: 1, y: 0 }, { scale: 1.04, y: 0, duration: 4.6, ease: "none" }, 0);

        // Hand-off: the camera pushes into the spine while scene 1 fades,
        // so the next scene starts from the last thing the viewer looked at.
        tl.fromTo("#camera", { scale: 1.04, y: 0 }, { scale: 1.12, y: 30, duration: 2, ease: "power2.inOut", immediateRender: false }, 4.6);
        tl.fromTo("#scene-book", { opacity: 1 }, { opacity: 0, duration: 1, ease: "power1.in" }, 5.2);
        tl.set("#scene-book", { visibility: "hidden" }, 6.3);

        // Scene 2: trunk then branches grow; the camera drifts up with them.
        tl.fromTo("#scene-tree", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 5.0);
        drawPath("#trunk", 5.2, 2.4);
        drawPath("#branches", 7.0, 2.6);
        tl.fromTo("#camera", { y: 30 }, { y: 60, duration: 5.4, ease: "sine.inOut", immediateRender: false }, 6.6);

        // Scale-in with the origin stated on BOTH ends. Writing transformOrigin only in
        // the "to" vars lets GSAP compute the "from" state around a different origin,
        // and the element lands hundreds of pixels off. Animate an inner group whose
        // parent carries the static translate, never a group that has its own transform.
        function popIn(selector, at, seconds = 0.6) {
          const origin = { transformOrigin: "50% 50%", smoothOrigin: false };
          tl.fromTo(selector, { scale: 0, ...origin }, { scale: 1, ...origin, duration: seconds, ease: "back.out(2)" }, at);
        }
        popIn("#blossom", 9.4);

        // Canvas layer: chalk dust is a pure function of time (seeded PRNG),
        // redrawn whenever the timeline is seeked.
        const canvas = document.getElementById("dust");
        const ctx = canvas.getContext("2d");
        function mulberry32(seed) {
          return function () {
            seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
            let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
            t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
            return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
          };
        }
        const rand = mulberry32(42);
        const motes = Array.from({ length: 60 }, () => ({
          x: rand() * 1920, y: rand() * 1080, r: 1 + rand() * 2.5, speed: 8 + rand() * 18, phase: rand() * 6.28,
        }));
        function drawDust(t) {
          ctx.clearRect(0, 0, 1920, 1080);
          for (const m of motes) {
            const y = (m.y - m.speed * t + 1080) % 1080;
            const x = m.x + Math.sin(t * 0.6 + m.phase) * 14;
            ctx.globalAlpha = 0.25 + 0.2 * Math.sin(t + m.phase);
            ctx.beginPath();
            ctx.arc(x, y, m.r, 0, Math.PI * 2);
            ctx.fillStyle = "#fdfbf5";
            ctx.fill();
          }
        }
        const clock = { t: 0 };
        tl.fromTo(clock, { t: 0 }, { t: DURATION, duration: DURATION, ease: "none", onUpdate: () => drawDust(clock.t) }, 0);

        // Captions: built from timeline.js, never typed by hand, at most two lines.
        const cues = (window.CUE_TIMELINE && window.CUE_TIMELINE.cues) || [];
        const box = document.getElementById("captions");
        cues.forEach((cue) => {
          const el = document.createElement("div");
          el.className = "cue";
          const plate = document.createElement("span");
          cue.lines.forEach((line, i) => {
            if (i) plate.appendChild(document.createElement("br"));
            plate.appendChild(document.createTextNode(line));
          });
          el.appendChild(plate);
          box.appendChild(el);
          const fade = Math.min(0.2, (cue.end - cue.start) / 4);
          tl.set(el, { visibility: "visible" }, cue.start);
          tl.fromTo(el, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: fade, ease: "power1.out" }, cue.start);
          tl.to(el, { opacity: 0, duration: fade, ease: "power1.in" }, cue.end - fade);
          tl.set(el, { visibility: "hidden" }, cue.end);
        });

        tl.set({}, {}, DURATION); // pin the timeline length to the composition length
        window.__timelines["main"] = tl;
      })();
    </script>
  </body>
</html>
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_INDEX_HTML_F30B5044D6

# code-animation-video/assets/starter/timeline.js
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/timeline.js")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/assets/starter/timeline.js" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_TIMELINE_JS_A64C90CFBC'
// Placeholder so the starter renders before any lyrics or narration exist.
// Replace it with: lyrics_timeline.py js timeline.json --out timeline.js
window.CUE_TIMELINE = { kind: "none", audio_duration_s: null, cues: [] };
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_ASSETS_STARTER_TIMELINE_JS_A64C90CFBC

# code-animation-video/references/brief-template.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/brief-template.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/brief-template.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_BRIEF_TEMPLATE_MD_C9851F78FA'
# 需求填空範本與範例

使用者可以直接複製下面的範本，填好再交給任何一個 Agent，觸發 `code-animation-video`。Agent 收到時要做兩件事：把填好的內容存成 `planning/BRIEF.md`，再把沒填的欄位補上自己的決定與理由。

## 填空範本

```text
請為以下主題製作一支真正會動、可播放的動畫影片，並交付可修改的原始專案。
【主題】[填入主題]
【目標觀眾】[選填，例如國中生、家長、一般大眾]
【影片用途】[選填，例如教學、祝福、宣傳、社群貼文]
【片長】[選填；未填時以 30–60 秒為目標]
【畫面比例】[選填；未填時使用 16:9]
【風格】[選填；未填時請依主題提出合適的視覺風格]
【指定文字】[選填；必須逐字正確呈現]
【提供素材】[選填；例如歌曲、歌詞、照片、標誌、參考資料]
【旁白聲音】[選填；要旁白時填男聲或女聲]
【配色】[選填；背景色、主色、強調色；未填時用黑底、米白字、橘色重點]
請按以下流程完成：
1. 先確認能讀取哪些素材。若主題涉及真實人物、事件或數據，查證重要事實並記錄來源；不要編造來源、標誌或人物肖像。
2. 決定影片要傳達的一個核心訊息，寫出精簡腳本與逐鏡時間表。每個鏡頭都要有「正在發生的動作」，並說明它如何帶出下一鏡；不要只做靜態圖片輪播。
3. 用 SVG、Canvas、HTML 或適合此題材的程式方式製作動畫。讓文字、物件、鏡頭與轉場由時間軸控制，保留可修改的程式與素材。
4. 若我提供歌曲或旁白，先量測實際音檔長度，再依聲音安排畫面與字幕；歌詞及指定文字不得擅自修改。若沒有提供音訊，可製作適合的原創音效或配樂；做不到時請交付無聲版並如實說明。
5. 先渲染 10–15 秒試片，檢查風格、字體和動作，再完成整支影片。請實際輸出 MP4，不要只交分鏡、程式碼或無法播放的預覽。
6. 完成後抽查開頭、中段、轉場和結尾，修正黑畫面、文字錯誤、卡頓、聲畫不同步及音訊截斷。
交付：可播放的 MP4、可修改的原始專案、使用素材清單、逐鏡時間表；若影片有語音或歌詞，再附 SRT 字幕。請清楚區分「已渲染並檢查」和「仍需在其他環境完成」的部分。
如果未填的欄位不妨礙製作，請自行做合理決定並繼續；只有缺少不可替代的素材時才向我詢問。
```

## 範本每一條對應到 skill 的哪裡

| 範本要求 | skill 怎麼做 | 證據 |
| :-- | :-- | :-- |
| 選模式 | 有歌曲 → B（單一主檔）；要用旁白講清楚一件事 → A（旁白解說片） | `BRIEF.md` 寫明模式與理由 |
| 確認能讀哪些素材 | 步驟 1 盤點，寫進 `ASSETS.md` | 讀得到／讀不到清單 |
| 查證事實、不編造 | 步驟 1 上網查，寫進 `SOURCES.md` | 來源網址與查閱日期 |
| 一個核心訊息、逐鏡表 | 步驟 2 寫 `SCRIPT.md`、`SHOTS.md` | 每鏡都有動作與銜接 |
| 程式動畫、時間軸控制 | B：starter 的單一 GSAP 時間軸；A：每格一個 composition，子句對畫面 | `hyperframes lint` 0 錯誤 |
| 旁白（A） | 先問男聲或女聲，`narrate_lines.py` 走 voice-reply，`voice_meta.py` 用原稿子句對時間 | `engines.json`、`audio_meta.json` |
| 配色與字型（A） | `theme.json` 三色＋單一字型，`theme.py` 套用，最後字型瘦身 | 套色後的 contact sheet |
| 先量音檔、文字不改 | 步驟 3 `audio_probe.py`、`lyrics_timeline.py` | `check` 0 錯誤 |
| 沒音訊就做配樂 | 步驟 3：MiniMax Music 3 優先（`media_kit.py score`），不能用時 `synth_score.py` | Music 3 記 `<name>_meta.json` 與 AI 生成標示；`synth_score.py` 記 `track.json` |
| 想要有人聲的歌但還沒有 | Agent 寫歌詞與曲風，使用者在 Suno 網頁做好交回（`music-video-mode.md` 第 0 節）；沒有 Suno 時照 `media-asset-kit` 的 `references/song-vocals.md` 改用 YuE2（不營利）或 ACE-Step 1.5 XL（營利） | 交回的 MP3 與歌詞文字檔；開源模型另記實際模型與授權 |
| 先試片再全片 | 步驟 5 `make_pilot.py` | 試片的 `render_check.json` |
| 抽查與修正 | 步驟 6 `check_render.py` 加上親眼看畫面 | `PASS` 與看過的畫面清單 |
| 分清已完成與未完成 | 步驟 7 `DELIVERY.md` 範本 | 兩個分區都要寫 |

## 範例：教師節歌曲動畫 MV

這是使用者提供的完整範例（音檔與歌詞另附），示範怎麼把範本寫得更具體。原文指名了某個模型，這裡改成不指定 Agent 的說法，其餘照原文。

```text
請擔任動畫導演與程式製作助手，為我提供的「教師節歌曲」製作一支完整的繁體中文動畫 MV。請實際建立並執行動畫程式，交付可播放的影片；不要只交企劃或分鏡。
素材：
- 歌曲：我附上的音檔。
- 歌詞：以我附上的歌詞文字為唯一準確版本，不要自行改詞、補詞或猜測聽不清楚的字。
- 照片及校徽：只有在我提供時才使用；沒有提供就不要虛構特定學校或真人肖像。
第一步，確認你能否讀取音檔，量出實際長度，找出前奏、主歌、副歌、間奏及結尾，並建立逐句歌詞時間表。若此環境不能讀音檔，請明確告訴我，先製作可修改的動畫專案與分鏡，不要聲稱已完成音畫同步。
視覺方向：溫暖、有詩意的臺灣校園教師節動畫。以粉筆線條與紙張質感為主：一筆線畫出教室和老師，翻開的課本延伸成樹與道路，學生帶著老師教過的知識走向未來，副歌讓畫面更明亮，結尾回到一張寫給老師的感謝卡。讓每個場景有連續動作及自然轉場，不要只是靜態圖片輪播。
請用 SVG、Canvas 或其他可重現的程式方式控制人物、文字、鏡頭及轉場。所有歌詞以清晰字型排版，逐句對準原唱時間；字幕保持在安全範圍，每次最多兩行。不要用生成圖片直接畫歌詞，以免出現錯字。不要改變原曲速度、音高或演唱；音效只在必要處輕聲加入。
先渲染一段 15 秒試片，檢查畫面是否真的在動、中文字是否正確、歌詞是否對拍。若檢查通過，直接完成全曲，不必等我再次提醒。影片長度應與歌曲一致，以 1920×1080、30 fps、H.264 MP4 輸出；若這個環境的輸出限制無法容納完整檔案，請交付能下載的預覽、完整原始專案，以及在本機渲染完整影片的明確步驟，並如實標示尚未完成的部分。
最後交付：MP4、可修改的動畫原始碼、逐句時間表、SRT 歌詞字幕，以及簡短的檢查紀錄。請抽查開頭、每段副歌、轉場和結尾，確認沒有黑畫面、漏字、字幕不同步或聲音被截斷。
```

這個範例比範本多了三件事，做 MV 時都要照做：

- 先找出前奏、主歌、副歌、間奏、結尾，寫成逐句時間表（`timeline.json` 與 `SHOTS.md` 的段落欄）。
- 每段副歌都要抽查（`check_render.py --times` 加上每段副歌第一句的時間）。
- 輸出限制放不下完整檔案時，改交預覽、原始專案與本機渲染步驟，並標示未完成。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_BRIEF_TEMPLATE_MD_C9851F78FA

# code-animation-video/references/explainer-lessons.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/explainer-lessons.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/explainer-lessons.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_EXPLAINER_LESSONS_MD_68619CAD57'
# A 模式踩過的坑

動工前讀一遍；審查時當檢查表用。第 1–32 條來自上游的第一支片（Tesla Roadster 原理解說，105 秒、9 格），編號照上游影片版的 `lessons.md`，之後比對上游更新時好對照；第 33 條起是本 skill 2026-10-18 實跑時遇到的；第 58–61 條整理自上游 2026-11-17 的兩支高中國文片，第 62–66 條整理自上游 2026-11-16 的等高線 3D 示範片，第 67 條起是 2026-11-29 改走共用 `hyperframes` 現行做法時實跑遇到的。提到官方 `captions.mjs`、`assemble-index.mjs`、`transitions.mjs`、`_role.md` 的舊條目保留當紀錄，現在對應的是 `explainer_build.py` 與 `_dispatch_context.md`（[explainer-workflow.md](explainer-workflow.md) 附錄）。

> 出處：第 1–32 條與第 45–50 條改編自 `mathruffian-dot/claude-motion-explainer-video` 的 `references/lessons.md`（MIT；第 45–50 條是上游 2026-10-18 新增的第 34–39 條；第 58–61 條改寫自上游 2026-11-17 新增的 L1–L4，第 62–66 條改寫自 D1–D5，D6–D8 併入 narration.md 與 review-loop.md），工具名稱改成本 skill 的流程。授權見 [third-party-licenses.md](third-party-licenses.md)。

## 直接毀掉畫面的錯

1. **選擇器寫成 `#root[data-composition-id="…"]`，整格會掉色、網格也不見**：子 composition 在組裝階段根元素會重新掛上去，帶屬性的選擇器因此失配，所有 CSS 變數都成了未定義。選擇器只寫 `#root` 就好。
2. **遮罩裡的字還沒開始揭示，就先露出一道邊**：起始值設 `yPercent: 100` 再加上 `rotation: 3`，傾斜後有一角會超出遮罩，中文尤其看得出來。把起始值換成 `yPercent: 135` 即可。
3. **跳動的數字跟長條對不上**：數字用 `power2.out` 跑，長條的 stagger 也設 `ease: "power2.out"`；可是 stagger 的 ease 控制的是各條「何時起跑」的分配，方向剛好顛倒。改用計數器那條 ease 的反函數，替每一條算出現時間：power2.out 對應 `1 - sqrt(1 - y)`，power3.out 對應 `1 - cbrt(1 - y)`。
4. **工作者在瀏覽器裡測 `tl.seek()` 時，`onUpdate` 不會被觸發**：正式輸出時計數器其實會跑，但這只能等輸出後看 contact sheet 才確認得了，別單靠預覽下結論。

## 讓各格不像同一部片的錯

5. **每格字型自己來**：平行作業的工作者，有人用 Google Fonts 的 `@import`，有人只寫字型名稱卻沒放檔案。所有字型檔都收進 `assets/fonts/`；收尾時先跑 `unify_frames.py`，接著讓 `theme.py` 把全片收斂成單一字型。
6. **髮絲線位置差幾 px**（880／882／884），一轉場線就跳動：位置統一寫進 `theme.json` 裡的 `hairlines`。
7. **同類元素尺寸不一致**（某格章節卡 6.8cqw，另一格卻只有 2.6cqw）：審查時把同類元素並排比較，定成同一個值。
8. **主角在各格長相不同**：先做一個共用的 SVG，所有工作者都照著用。
9. **前後相接的畫面必須逐像素對齊**：先完成的那格把它的幾何數據回報後，馬上轉交給仍在製作的那一格；如果那格也已完成，就請它依新幾何重做。

## 只有中文會遇到的

10. **字幕字型**：舊的官方 `captions.mjs` 只會處理 preset 指定的 Latin 字型，中文因此掉回系統字型，連 Latin 字型也沒有對應的 `@font-face`，所以每重建一次字幕都要再跑 `patch_captions.py`。現在 `explainer_build.py captions` 直接從 `theme.json` 宣告字幕字型，`patch_captions.py` 只留給舊專案。
11. **子句之間留空格**：這是台灣字幕常見的寫法，保留即可，不必換成逗號。
12. **旁白稿裡的數字用國字寫**，TTS 比較不會唸錯；畫面上的數字仍用阿拉伯數字。
13. **對旁白字幕別用 Whisper**：它會吐出簡體字，還會把數字轉成阿拉伯數字。改成拿腳本原文的子句，搭配 ffmpeg 偵測停頓（`voice_meta.py`）。

## 內容正確與誠實

14. **估計值要對照真實世界**：原本寫「一般跑車最多 1.2 g」，但市售車已經做得到 1.8 秒破百，這個數字站不住，改為 1.5 g。
15. 所有數字都要註明是「宣稱」還是「估算」；提到品牌名稱時，不放該品牌的照片與 logo。
16. 官方規格多半是英制單位，畫面上加一行小字說明換算（0→60 mph ≈ 97 km/h）。

## 聲音

17. **全片只用一個聲音**（本 skill 的 `narrate_lines.py` 發現混用不同引擎時會發出警告）。
18. **響度**：成片目標約 −14 LUFS。上游第一次量出來只有 −20 LUFS，做法是每一句都加 +6.2 dB，再經過 limiter（本 skill 對應 `voice_meta.py --gain-db`）。
19. 產出完整版以前，先請使用者試聽開頭兩句。（本 skill 只在協作模式這樣做；自主模式不等試聽、交付說明照實寫，見 [narration.md](narration.md)〈寫稿與試聽〉，Arry 2026-11-28 確認維持。）

## 流程

20. **片長容易超時**：需求是 90 秒，9 句旁白實際卻有 105 秒。寫稿時以每秒 4–4.5 個中文字來估算長度。
21. **id 以數字開頭時，lint 會噴出上百個警告**（例如 `id_requires_css_escape`）：起因是派工規則要 id 以 frame_id 起頭（最早是官方 `_role.md` 的規定）；這些警告只是寫法建議，輸出不受影響。CSS 改用 `[id="…"]`、JS 改用 `getElementById`；交給 GSAP 的也別是 `"#03-…"` 這種字串，直接給元素物件。
22. **預設配色有可能讓全片只剩一種顏色**（像 cobalt-grid 就只有藍色）：開工時先決定三色，再由 `theme.py` 套上。
23. **中文字型檔很大，收尾時要裁字**：`subset_fonts.py` 永遠是最後一步，任何文字有改動就要再跑一次。

## AI 影片

24. **沒給 `id` 的 `<video>`，輸出時會變成一張靜止的圖**（lint 代碼 `media_missing_id`）。
25. **把影片包進有計時的元素裡，播出來的畫面會不對**：影片要和背景圖層同一層、排在它後面，而不是塞進它裡面（lint 代碼 `video_nested_in_timed_element`）。
26. **影片長度不及那一格時，播完會剩一個空框**：在影片結束之前，用 `out` 讓整張卡淡出。
27. **可以利用 H3 動作發生的時間點去對旁白**：5 秒長的影片大約在第 3 秒落地，就把卡片的出現時間提前，讓落地那一刻正好碰上旁白說「跳一下」。
28. **被遮住的零件，H3 會自己「補」出來**：懸浮時被噴氣擋住的輪子，要到落地後才冒出來；轉彎時車身也會輕微變形。拿來當半透明背景或小卡還可以，若是主畫面就改 seed 重新生成。
29. **等待腳本不能靠 `grep error` 判斷有沒有失敗**：連「0 errors」都會被當成錯誤。要比對明確代表失敗的字串（`Traceback`、`[fail`）。

## 唸錯字

30. **唸錯字**：像「Roadster」變成「Rose Stare」、「倒掛」變成「倒架」，這類 ASR 可以抓出來；但「輪胎」的聲調錯了，ASR 仍判定正確，只能靠人耳發現。處理方式：同一句生成好幾個候選版本，整理成試聽檔請使用者挑，選定後用 `fix_voice.py apply` 把整句等比例伸縮成原本的長度。
31. **重錄的句子別依停頓拆成子句再對時間**：候選版本的停頓數量和子句數量不一致，切點會落在字的中間，造成重複或漏字。做法改成整句等比例伸縮（0.95–1.05 倍），字幕時間按新錄音重新計算；套用之後再聽一遍，確認每個字都在。
32. **字幕重建之後，舊的套色原檔會把新字幕蓋回舊版**：上游得手動刪掉 `.hyperframes/pre-theme/compositions/captions.html`；本 skill 的 `theme.py` 則會自動認出重新產生的檔案，並更新原檔（見第 36 條）。

## 本 skill 實測（2026-10-18，當時的官方 skills `deeb8d4`）

33. **`hyperframes skills update` 會寫進每個 Agent 的全域 skills 目錄**，並移除上游不再發布的 skill；上游 README 與官方 faceless-explainer 都要你跑它。三個 Agent 共用同一份 skills 主版本時，這會蓋掉改過的 skill，也會讓 Codex 的 skill 清單多出約 20 筆而開始截斷描述。當時改用自己的快取腳本把官方 skills 放在共用資料區；那支 `hf_official.py` 已在 2026-11-29 隨工作流退役，現在沒有要抓的官方副本，`hf_cli.py` 直接拒絕 `skills` 與 `update`。
34. **`hyperframes init` 會在專案裡寫 `AGENTS.md`／`CLAUDE.md`，內容叫 Agent 跑 `skills update`**：`explainer_build.py new`（當時是 `hf_official.py` 的 `new`）開完專案會換成指向本 skill 的短說明。加了 `HYPERFRAMES_SKIP_SKILLS=1` 的 `init` 本身不碰 skills 目錄（跑前跑後指紋相同）。
35. **字幕要先建好再組裝**：上游寫成同時跑；先跑 `assemble-index.mjs` 時字幕還沒產生，index 的字幕軌是空的（組裝報告顯示 `captions (track 2): no`）。現在 `explainer_build.py build` 固定先建字幕再組裝；單獨跑 `assemble` 而沒有字幕時會提醒。
36. **`theme.py` 的原檔會過期**：它永遠從第一次存下的原檔重套，重新組裝 index 或重建字幕後就會套回舊版本。本 skill 在套過色的檔案留標記，沒有標記的檔案視為重新產生、自動更新原檔；`theme.py` 之後要重跑轉場注入與 `place_media.py`（現在由 `explainer_build.py build` 照順序跑）。
37. **全片第一句字幕沒有高亮**：字幕皮膚用 `tl.set(..., 子句開始)` 切換高亮，第一個子句開始在 0 秒，seek 驅動的渲染從不觸發，整句一直是灰的（第二句起正常）。`voice_meta.py` 原本把全片第一個子句至少設在 0.05 秒，2026-11-29 起照共用 `hyperframes` 的 `captions.md`（字幕正好在 0 秒出現像是本來就在）改成 0.1 秒，字幕分組也守同一個下限。
38. **`patch_captions.py` 在沒有 `theme.json` 時宣告不存在的 `NotoSansTC-VF.ttf`**：先寫 `theme.json`（`caption` 指向已放好的字型）再 patch。新的 `explainer_build.py captions` 同樣讀 `theme.json`，沒有時警告，一樣要先寫好。
39. **voice-reply 的 Edge 路線回 403**：它自己的環境裡 edge-tts 太舊，微軟拒絕，整組旁白落到 `say`；重跑 voice-reply 安裝器升級後恢復。同一次也發現男聲路線落到 `say` 會變女聲 Meijia、`--out` 走 Edge 仍會播出來，兩者都已在 voice-reply 修正（本機聲音改為試聽選定的 Apple 神經語音）。
40. **`voice_meta.py --gain-db` 要在量停頓之後才加增益**：先加增益會讓 −38 dB 的停頓判斷改變，子句時間跟著動。本 skill 的版本量完才加，實測加 5.9 dB 前後 `audio_meta.json` 完全相同。
41. **`check` 的 `clip_media_fit`**（旁白比該格短）是因為格長含句後停頓，可以保留；`text_occluded` 把背景 clip 當成遮住照片來源字樣的 info，放大截圖確認看得到即可。
42. **render log 會從 Google Fonts 抓 `EB Garamond`**：HyperFrames 為通用 `serif` 補的決定性字型，渲染時要連網；套色後的文字都是本機字型，不受影響。
43. **源石黑體的 GitHub release 沒有公布雜湊**：`fetch_fonts.py` 自算 SHA-256 並檢查 zip 與 OFL 授權檔，數值抄進 `ASSETS.md`。
44. **上游 `fetch_fonts.sh` 寫死 `@fontsource@5.2.8`，當天 npm 已經是 5.3.0**：版本一律在安裝當下取最新。

## 上游第二支片與 H3 參考 runner（上游 2026-10-18 新增）

上游的第二支片是畢氏定理（7 格、110 秒）；「字幕要先建好再組裝」那條本 skill 已經是第 35 條，這裡不重複。第 45–48 條是做格的人才會踩到的坑，2026-11-28 起也寫進派工範本 `assets/explainer/dispatch_context.md`〈Timing and motion rules〉：worker 讀不到本檔，只讀得到派工範本。

45. **數字要在旁白唸到之前數完**：上游「等於十六」那句，倒數到 16 的動畫比子句晚結束，子句唸完時畫面還停在 17。數字動畫要在那個子句開始後 0.5 秒內結束；而且每個數值做成一個元素、在時間軸上切換，不要在 `onUpdate` 裡改文字，跳著播放時才不會錯。
46. **描線動畫的路徑一律 `stroke-linecap: butt`**：用 dash 從 0 開始畫時，`square` 的方頭在長度 0 也畫得出來，線還沒開始畫就先露出一個小方塊。
47. **`hyperframes check` 把翻牌卡當成文字重疊**：因為卡片正面和背面本來就疊在同一處。解法是在正反兩面的容器上標 `data-layout-allow-overlap`；標在整格的根元素上無效。
48. **斜著擺的方塊**（像是貼在斜邊上的正方形）：旋轉交給整個 HTML 方塊負責，動畫只套在它裡面的子元素。若直接拿已旋轉的容器做 GSAP 動畫，`rotate` 會被覆寫掉。
49. **`h3_runner.py` 只採用 ComfyUI 官方模板裡的模型檔，所有操作都透過 HTTP API**：上傳圖片走 `/upload/image`，下載影片走 `/view`，因此 ComfyUI 可以裝在另一台電腦。上游最早的版本把本機路徑和非官方模型檔寫死，到公開版才修正。開工前先跑 `--check`，缺少的東西會一次全部列出。
50. **H3 快速模式約快 4 倍，但細節出現得比較晚**：上游同一個 spec（5 秒、1344×768、seed 2026）快速版 76 秒、20 步 297 秒；動作一樣，但快速版的輪子到落地前才「長出來」，20 步版在半空中就有。先用快速版確認動作和時間點，定稿再跑 20 步。

## 全新 Agent 驗收（2026-10-23，「為什麼天空是藍色的」51 秒、6 格）

一個沒看過本 skill 製作過程的 Agent 只拿 skill 從零做一支片，6 個平行 worker 合計回報 60 多條看不懂的地方。下面是實際踩到、0.4.1 才補上的。

51. **平行 worker 看不到自己的畫面**：`preview_frames.py` 原本只能預覽組裝好的整支片，worker 那一格還沒接進 `index.html`，6 個都只做靜態檢查，兩個視覺錯誤（下面第 52、53 條）到第一次 draft 才發現。現在用 `preview_frames.py --frame <id>`：只掛那一格、照 `theme.json` 套色、畫出字幕帶，不碰 `index.html`，平行的 worker 可以同時用。
52. **用紙色填的亮物體套色後變黑**：太陽圓盤填 paper，`theme.py` 把 paper 換成背景色，加上紅色光暈看起來像日蝕。會發光、要看起來亮的東西用 ink 填。單格預覽會套色，這種錯在做那一格時就看得到。
53. **轉場時相鄰兩格疊在一起**：交叉淡化 0.5 秒，兩格同時在畫面上。「接續上一格畫面」的那一格一開始就移動，就會出現兩個位置的殘影（驗收第一輪 draft 23.00 秒）。接續的那一格前 0.5 秒保持靜止，之後才動。
54. **源石黑體沒有下標「₂」（U+2082）**：`theme.py` 把所有字換成源石黑體，缺字會變成別的字型或方框。畫面用到特殊符號（₂、⁴、µ…）先跑 `subset_fonts.py --check`，它列出字型沒有的字；N₂ 改寫成「N」加一個小一號的「2」（那個「2」也要 28 px 以上，否則 `check` 報 `text_below_floor`）。
55. **顏色本身就是內容**（例如「天空為什麼是藍的」）：三色規則與照片一律雙色會抹掉重點。`theme.py` 只換色票裡的色碼，其他色碼原樣保留，所以光的顏色可以直接寫，但要列在 `_dispatch_context.md` 讓每格用同一組值；`#fff` 會被換成背景色，不要用。照片的顏色就是證據時用 `keep`，在 `DELIVERY.md` 寫理由。
56. **派工說明和官方 `_role.md` 互相衝突**：主角 0.5 秒內出現、最後 1 秒靜止、只能讀 `frame.md`、共用 SVG 只能等比縮放、字幕帶 900／880／896 三個數字、規則配方要粒子消失。當時在派工範本最後逐條講定；`_role.md` 隨工作流退役後，派工範本就是 worker 唯一的契約，preset 的衝突仍用 `frame-override.zh-TW.md` 覆寫。
57. **官方退役了 faceless-explainer**：HyperFrames 上游 2026-10-21（`6882293`）移除了 A 模式靠的工作流 skill。一開始的處理是固定用最後一個還有它的 commit（`207c8a4`）；2026-11-29 改寫成照共用 `hyperframes` 的現行做法走，機械步驟改由本 skill 的 `explainer_build.py` 做，舊快取腳本退役。

## 上游的國文片（上游 2026-11-17，2026-11-23 整理）

58. **`unify_frames.py` 重跑弄壞 CSS（已修）**：舊版會把 worker 自己寫的多行 `@font-face {` 第一行當成我們的字型區塊刪掉，留下沒有開頭的 `}`。現在字型區塊有開頭與結尾標記，只換標記之間；舊檔沒有結尾標記時只換和產生格式完全相同的行。修完某一格之後可以放心重跑。
59. **AI 插圖的畫風與臉每張都不一樣**：舊版 `codex_images.py` 每張都硬加「寫實」，也不能附參考圖。現在用 `"_style"` 定畫風、`"refs"` 附定裝圖（[media-layers.md](media-layers.md)〈生成的示意圖〉）。
60. **文學作品的引文**：作者過世超過 50 年的原文可以引用（台灣著作權法的保護期；其他地區規定不同），但要逐字對照可靠的全文；現成中譯本多半仍有著作權，用自己的話轉述或從原文自譯，畫面標「本片自譯」。改編電影的劇照與海報不用。
61. **需求裡的引句可能記錯**：派給 worker 的原句以查到的原文為準，不照需求單照抄（上游例：〈孔乙己〉是「回字有四樣寫法」，不是「茴字」）。

## 上游的 3D 示範片（上游 2026-11-16，2026-11-23 整理）

62. **3D 格從半途開始播**：`hf-seek` 給的是全片時間。上游第一支 3D 片只有一格、從 0 秒開始，所以沒發現；換成從第 2 秒開始的格就露餡。範本已經減掉宿主節點的 `data-start`，自己寫的 3D 格也要減。接法見 [threejs-frames.md](threejs-frames.md)。
63. **three 的 `<script>` 放錯地方**：寫在 `index.html` 的 `<head>` 會被 lint 判成 `missing_three_script`，要放在那一格的 `<template>` 裡。
64. **3D 的線看不見**：WebGL 線寬固定 1 px，改成細圓柱（段數多用 `InstancedMesh`）。
65. **換主題後 3D 還是舊顏色**：顏色寫成 `0x…` 數字，`theme.py` 換不到；一律寫 `"#rrggbb"` 字串。
66. **3D 地圖上的數字標籤擠成一團**：挑線距最寬的一側放、上下錯開；重點標籤出現時先收掉其他標籤，否則 `check` 報文字重疊。

## 改走共用 hyperframes 現行做法（2026-11-29，HyperFrames 0.9.104，兩格 12 秒測試片）

67. **轉場注入要能重跑**：舊的 `transitions.mjs inject` 以 index 當下的長度為基準，沒有重組就連跑兩次會把格延長兩次。`explainer_build.py transitions inject` 每次從 `STORYBOARD.md` 的長度重算、換掉自己上次寫的區塊，實測連跑三次 `index.html` 與格檔都不變。
68. **render log 不再印 GSAP 與字型的內嵌訊息**：0.8 版的 `Inlined CDN script`、`Embedded local font file` 在 0.9.104 都沒有了，照舊 grep 會誤以為沒載到。改看抽查畫面：字幕與畫面都是源石黑體、遮罩揭示與描線都有動。
69. **`snapshot --review` 會把轉場延長的那段結尾當成接縫**：前一格多留 0.5 秒，審查圖在 5.25 秒多出一張「→ end」的五格條；畫面沒有跳，看一眼即可，不用改。
70. **格裡的字型路徑寫 `assets/fonts/…`**：共用 `hyperframes` 的契約要子 composition 也從專案根目錄寫路徑。實測 `assets/fonts/` 與舊範本的 `../../assets/fonts/` 在預覽裡都載得到（網址算到根目錄就停），但 lint 與上游都以根目錄為準，派工範本已改。
71. **一個錯的數字幾乎不影響比對率**：`voice_check.py` 測「零點八一秒」被聽成「0.8 秒」，整句比對率仍有 0.96；所以差異只要碰到數字或英文名字就標 `LOOK`，不只看比對率。實跑的兩句（本機 faster-whisper）都是 1.00。
72. **第 0 格就是縮圖**：測試片第一格的標題 0.05 秒才開始遮罩揭示，`sheet.py` 在 0 秒截的那張只有太陽沒有標題（0.3 秒已完整；畫面不是空的，所以 `hf check` 沒報 `first_frame_empty`）。正式片的第一格要在 0 秒就看得到主題，進場改用從可見狀態開始的動作，或在 0 秒先放靜態標題。

## 獨立審查重現的問題（2026-11-29，依 HyperFrames 0.9.104 原始碼）

73. **`hf_cli.py` 只擋第一個字**：上游把第一個不是 `-` 開頭的字當子指令，`--json cloud render`、`--foo skills update`、資料夾名稱（變成 `open`）、重複或大小寫不同的 `--describe`、短旗標 `-e heygen` 都繞得過去。改成允許清單，照上游的 argv 規則逐字判斷。
74. **刪掉金鑰擋不住專案的 `.env`**：上游每個指令前都讀 `.env`，只補環境裡沒有的金鑰；畫面辨識還優先用 OpenRouter 與 Vertex 的金鑰。現在把所有會被讀的金鑰設成空字串，專案有 `.env` 就停下。
75. **SCRIPT.md 用 Tab 縮排時吞掉下一節**：第 2 句消失、第 1 格念第 2 句，念錯初篩也全過。三支腳本現在共用一個解析器，格式不對就停下說是哪一節。
76. **重產旁白清掉配樂與音效**：`voice_meta.py` 重跑時把 `bgm`、`sfx` 寫回空值；現在保留原本的欄位。
77. **跳過字幕時舊字幕仍被掛上**：沒有旁白時 `captions` 只印「skipped」，舊的 `captions.html` 還在，組裝照樣掛上。現在跳過時改名成 `.stale`，組裝也會比對字幕是用哪一版旁白與格長建的。
78. **旁白比格長時沒有警告**：聲音被 `data-duration` 截斷、字幕閃一下又和下一格重疊，`build` 仍回 0。現在 `captions` 與 `assemble` 都會停下，請你跑 `sync-durations`。
79. **格檔用單引號寫 `data-duration` 時轉場延長失效**，卻印「held 1 tail clip(s)」、驗證也過。現在兩種引號都改得到，驗證會實際讀格檔確認延長了。
80. **`apply_shots.py` 吃到 `## Notes`**：最後一格後面接別的 `##` 節時，`- device` 與 Scene 行寫到 Notes 底下；也只認一種標題寫法、會刪掉手寫的 `reads`／`sound`、用 assert 做檢查（`python -O` 下會消失）。現在用和 `explainer_build.py` 相同的分鏡讀法，錯誤一律明講。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_EXPLAINER_LESSONS_MD_68619CAD57

# code-animation-video/references/explainer-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/explainer-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/explainer-workflow.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_EXPLAINER_WORKFLOW_MD_1CD750E596'
# 模式 A：旁白解說片的完整流程

> 出處：流程骨架改編自上游三個 repo 的主 skill：基本版 `mathruffian-dot/claude-motion-explainer`，以及它的圖片版（`-images`）與影片版（`-video`），皆為 MIT。它們原本建立在 HeyGen 官方 HyperFrames 的 `faceless-explainer` 工作流上（Apache-2.0）；上游 2026-10-21（commit `6882293`）把那個工作流退役、知識收進共用 `hyperframes` skill 的 references，本流程 2026-11-29 改寫成照共用 skill 的現行做法走，原本靠官方腳本的組裝步驟改由本 skill 自己的 `explainer_build.py` 完成（對照見文末附錄）。指令順序 2026-11-29 在本機實跑過，和上游不同的地方都標了理由。授權見 [third-party-licenses.md](third-party-licenses.md)。

共用 `hyperframes` skill 的 references 在下文寫成 `HF/references/…`（實際位置是本 skill 旁邊的 [../../hyperframes/references/](../../hyperframes/references/)）。它們是上游的知識主版本，本檔只寫 A 模式自己的做法與差異，不重抄。

## 目錄

1. 資料夾結構與變數
2. 環境與工具評估
3. 建專案（開專案、Brief、preset、字型、三色）
4. 分鏡與旁白稿
5. 旁白、子句時間與念錯初篩
6. 鏡頭
7. 逐格製作
8. 組裝、字幕、套色、轉場
9. 媒體層
10. 審查與全片
11. 改了東西之後要重跑什麼
12. 交付
附錄：舊工作流對照

## 1. 資料夾結構與變數

```text
$V/                          四格專案放 100_Todo/projects/<影片名>/
├── 00_Source_Media/         使用者給的原檔（照片、參考資料），只讀不改
├── planning/
│   ├── TOOL_EVALUATION.md   共用工具評估（validator 要通過）
│   └── SOURCES.md           查證來源；每個數字標宣稱／實測報導／估算
├── project/                 HyperFrames 專案（explainer_build.py new 建立）
│   ├── BRIEF.md  STORYBOARD.md  SCRIPT.md  frame.md  theme.json  shots.json  media.json
│   ├── .hyperframes/        caption-skin.html（preset 的字幕皮膚）、frame-packets/、pre-theme/
│   ├── assets/fonts/        fetch_fonts.py 放的字型（含 OFL 授權檔）
│   ├── assets/voice/raw/    narrate_lines.py 產生的逐句 WAV 與 engines.json
│   ├── assets/images/       web/（授權照片＋CREDITS.md）、gen/（生成圖）、treated/
│   ├── assets/videos/gen/   AI 影片：specs/<name>.json、<name>/prompt.txt、clip.mp4
│   ├── compositions/        frames/NN-*.html、captions.html
│   └── index.html           explainer_build.py assemble 組出來的主檔
├── renders/                 draft 與 log（交付後可清掉）
├── checks/                  snapshot 審查圖、contact sheet、voice_check、check_render 報告
├── ASSETS.md                素材清單（含字型雜湊、照片授權、AI 生成標示）
└── 01_Final_Output/         <影片名>.mp4、<影片名>.srt、DELIVERY.md
```

```bash
SKILL="{{SYNC_ROOT}}/skills/code-animation-video/scripts"
V="<影片資料夾>"; P="$V/project"
hf() { python3 "$SKILL/hf_cli.py" "$@"; }   # HyperFrames CLI：經共用 launcher，不在專案裡跑 npx
PY=python-tools-python      # 有 Pillow、fontTools；沒有時用任何裝了這兩個套件的 Python
```

`hf_cli.py` 從家目錄啟動共用 launcher（`hyperframes/scripts/plugin-cli.mjs`），帶上 `HYPERFRAMES_SKIP_SKILLS=1`、`HYPERFRAMES_NO_TELEMETRY=1`，而且**只放行允許清單**：本流程用得到的子指令（`init`、`lint`、`check`、`snapshot`、`preview`、`render`、只讀的 `timeline`、`catalog`、`add`、`keyframes`、`info`、`compositions`、`docs`、`doctor`），各自只收列出的旗標，加上 `--version`、`--help`。它照上游讀 argv 的方式判斷（第一個不是 `-` 開頭的字才是子指令、旗標重複時全部檢查、`--no-x`、`--x=值`、短旗標都算），所以 `--json cloud render`、資料夾名稱（上游會變成 `open`）、launcher 的 `--script` 都會被擋。敏感旗標只收安全值：`snapshot` 只接受 `--describe false`（一字不差、只能一次）或 `--no-describe`；`init` 一定補 `--skip-skills`，`--no-skip-skills` 直接拒絕。

金鑰：HyperFrames 每個指令開始前都會讀工作資料夾的 `.env`，只補環境裡還沒有的金鑰，上游沒有關掉它的開關（只有 `capture` 有）。所以 `hf_cli.py` 把 CLI 會讀的每一個服務金鑰（Gemini、Google、OpenRouter、Vertex、HeyGen、ElevenLabs、Figma 等）都設成空字串而不是刪掉，`.env` 就補不進去（2026-11-29 用 0.9.104 的模組實測：刪掉時 `.env` 的金鑰會被載入，設成空字串時不會）；工作資料夾或指令裡的專案資料夾有 `.env` 時，它直接停下請你移走（金鑰放 `~/.codex/secrets`）。`--dry-run` 只印指令並列出被清空的金鑰；排程等無人值守的工作用 `--cli-version <版本>` 釘住一版（見 `hyperframes-cli`〈Commands〉）。

## 2. 環境與工具評估

```bash
node --version                  # 22 以上
ffmpeg -version | head -1
hf --version
python3 "$SKILL/hw_check.py" --project "$V"
```

- `hw_check.py` 給的建議（render worker 數、sub-agent 分批、AI 影片走哪條路）照實告訴使用者，那是推估不是跑分。8 GB 記憶體用 `--workers 1`。
- **不要**跑 `hyperframes skills update`，也不要在沒有 `HYPERFRAMES_SKIP_SKILLS=1` 時跑 `init`：它會寫進每個 Agent 的全域 skills 目錄（見 [pitfalls.md](pitfalls.md)）。`hf_cli.py` 已經擋掉。
- 不再抓任何官方工作流：preset 與字幕皮膚隨本機 `hyperframes` skill 附帶（`hyperframes/assets/frame-presets/`），組裝步驟是本 skill 的 `explainer_build.py`。舊的 `hf_official.py` 已退役，執行只會印出改用哪條路並以非 0 結束。
- `TOOL_EVALUATION.md` 用 `video-tool-evaluation` 的五欄表格：`| route_id | tool_or_route | status | project_reason | boundary_and_fallback |`，共用 catalog 的每一個 route 都要有一列。**route_id 寫純文字，不加反引號**（加了 validator 會把所有 route 全部判成缺漏，而且不會提示原因）；`project_reason` 與 `boundary_and_fallback` 都要 12 個字以上，寫這支片自己的理由，也不要出現「不需要」這類字樣（validator 當成沒寫）。下表是 A 模式常見的判斷，只是起點：

| route | 常見狀態 | 理由要寫到的事（照這支片改寫，不要照抄） |
| :-- | :-- | :-- |
| route-code-animation | selected | 本 skill 的 A 模式：一句旁白一格、程式畫面配子句揭示 |
| compose-hyperframes、motion-gsap | selected | CLI 經 `hf_cli.py`；記錄 `hf --version`，渲染 log 也要有版本 |
| voice-male-route 或 voice-female-route | 依使用者回答 selected | 另一個寫明這支片不用；voice-edge-*、voice-elevenlabs-anna、voice-macos-say 依路線標 selected／fallback |
| voice-offline | 機密文字時 selected | 文字不能上傳時走 `--engine say`，只用本機聲音 |
| stt-groq、stt-faster-whisper | selected（念錯初篩） | `voice_check.py` 經共用 `transcribe_preferred.py` 轉錄旁白，只用來抓漏字與念錯的數字、名字；字幕時間仍用原稿子句。機密旁白加 `--local-only`，Groq 標 excluded |
| caption-hyperframes-dynamic | selected | `explainer_build.py captions` 用 preset 的字幕皮膚做逐子句高亮 |
| caption-srt | selected | `meta_srt.py` 由 `audio_meta.json` 產生，時間與畫面字幕相同 |
| motion-three-webgl | 有 3D 格時 selected，否則 not-needed | 寫出哪幾格是 3D、為什麼 2D 講不清楚；`three.min.js` 放專案 `assets/lib/`，接法照 [threejs-frames.md](threejs-frames.md) |
| asset-image-generator | 有生成圖時 selected | 用 `image-generator` 或 `codex_images.py`，畫面標 AI 生成示意圖 |
| asset-wikimedia-commons | 有照片證據卡時 selected | `find_images.py` 只收公有領域、CC0、CC BY、CC BY-SA；作者、授權、來源寫進 `CREDITS.md` 並上畫面；CC BY-SA 裁切或套色後仍是 CC BY-SA |
| gen-minimax-h3-cloud、gen-colab-ai-film | 有 AI 影片時其一 selected | 先估價（雲端估錢，Mac 本機估時間），取得使用者同意才生成；Apple Silicon 64 GB 已裝 `h3local` 的 Mac 走本機（`ai_video.py run --runner h3local`），選 `gen-minimax-h3-cloud`（這一列涵蓋 `media-asset-kit` 的雲端與本機 H3），理由寫明本機 `h3local`、尺寸與每段實際秒數；Colab 要使用者自己登入 |
| verify-hyperframes、verify-ffprobe | selected | `hf check --json`、`hf snapshot --review`，加 `check_render.py --loudness`，抽查畫面逐張看 |
| exclude-hyperframes-built-in-speech、exclude-kokoro | excluded | 旁白一律走共用 voice-reply 路線，不用內建語音 |
| exclude-vertical-short | excluded | 使用者沒有指定直式，不自動裁成 9:16 |

```bash
python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" "$V/planning/TOOL_EVALUATION.md"
```

## 3. 建專案

```bash
python3 "$SKILL/explainer_build.py" new "$P"           # 經共用 launcher 跑 init（不碰 skills），並換掉 init 產生的 AGENTS.md／CLAUDE.md
python3 "$SKILL/explainer_build.py" preset --project "$P" --list
python3 "$SKILL/explainer_build.py" preset --project "$P" --name cobalt-grid
```

1. **`BRIEF.md`**（`new` 之後才能寫，`init` 拒絕非空資料夾）。最少要有：

   ```markdown
   ---
   workflow: code-animation-video mode A
   flow: automation
   storyboard: no            # 使用者要先看分鏡時寫 yes（協作模式）
   message: "<一句核心訊息>"
   aspect: 1920x1080
   language: zh-TW
   audience: <觀眾>
   length: <秒數>s
   ---

   ## Intent
   ## Source                 # 使用者給的全文或主題，原樣貼上
   ## Storylines             # 三條故事線各一句，標出選了哪條（見 §4）
   ## Notes                  # 「自行決定」的欄位與理由寫這裡
   ```

   舊流程要另寫 `capture/extracted/visible-text.txt` 與 `tokens.json` 給官方 `build-frame.mjs` 做品牌混色；現在配色交給 `theme.py`，原文放進 `BRIEF.md` 的 Source 就好。
2. **選 preset**：`preset` 把 `HF/../assets/frame-presets/<名稱>/FRAME.md` 複製成 `frame.md`，字幕皮膚複製成 `.hyperframes/caption-skin.html`，並印出這個 preset 的來源色（canvas、ink、accent）。優先選線稿清楚的（例如 `cobalt-grid`），它只是來源配色，最後會被三色換掉。要先看長相時，開該 preset 資料夾的 `frame-showcase.html`；選法的通則見 `HF/references/look.md`。已經有 `frame.md` 時要加 `--force` 才會覆蓋。
3. **`frame.md` 加繁體中文覆寫**：把 `assets/explainer/frame-override.zh-TW.md` 接在 `frame.md` 檔尾，填好每個 `<…>`。它逐項覆寫 preset 和 A 模式衝突的規則：簡體或日文 CJK 字型、字級下限（標籤 32 px、閱讀文字 28 px）、「不准圓形」只管卡片與長條、「嚴格兩色」改成三色加內容色、漸層只給內容、常駐元素只留髮絲線（依 [motion-design.md](motion-design.md) 第 5 節）。先讀一遍 preset 的 `frame.md`，還有別的衝突就加一行。
4. **字型**：`python3 "$SKILL/fetch_fonts.py" "$P"`。它印出源石黑體的 release 與自算 SHA-256（官方沒公布雜湊），抄進 `ASSETS.md`。要 Noto Sans／Serif TC 時加 `--noto`。
5. **`theme.json`**：從 `assets/explainer/theme.example.json` 複製，填三色；`source` 填 `preset` 印出的原色（`cobalt-grid` 的值範本裡已經有），`font` 指向已經放好的字型檔，`accents` 等每格做完再填（每個欄位的意思見 [theme-json.md](theme-json.md)）。**要在建字幕之前寫好**：`explainer_build.py captions` 從 `theme.json` 的 `font`（沒有時用 `caption`）宣告字幕字型，沒有 `theme.json` 會警告。

## 4. 分鏡與旁白稿

先讀 `HF/references/types/explainer.md`（解說片的骨架：從觀眾熟悉的場景問起、一個具體例子走到底、用來解釋的裝置）與 `HF/references/story.md`。A 模式的做法：

- **三條故事線**：照 `story.md` 寫三條真的不同的故事線，各一句，放進 `BRIEF.md` 的 Storylines。自主模式選自己推薦的那條、寫一句理由就往下做；協作模式請使用者挑（上游預設請人挑；自主模式不等人是 Arry 2026-11-28 確認的本機做法）。
- **`STORYBOARD.md`**：格式照 `HF/references/storyboard-format.md`。frontmatter 有 `format`（`1920x1080` 這種寬x高，或 `16:9`、`9:16`、`1:1`、`4:5`、`landscape`、`portrait`、`square`、`landscape-4k`、`portrait-4k`、`square-4k`；寫了別的會停下，不會默默變成橫式）、`duration`（預期秒數）、`message`、`arc`、`audience`、`mode: autonomous`（或 collaborative）、沒有配樂時 `music: none`。接著一個 `## Video direction` 區塊：照 `HF/references/spec.md` 把形容詞換成數字（底色與線稿色、強調色給誰、字級、主要緩動、轉場種類），最後一行列出這支片禁止的預設樣子（BANNED）。然後每格一個 `## Frame N — 標題`，下面用 `- key: value` 寫 `type`、`duration`、`transition_in`（第一格 `cut`，其餘多半 `crossfade`；能用的種類見 §8）、`status: outline`、**`src: compositions/frames/NN-<名稱>.html`**（必填，工作包與組裝都靠它）、`scene`、`voiceover`，選填上游的 `reads`（觀眾在這格要依序看懂什麼、各在哪段時間）與 `sound`，再一段敘述。
- **`SCRIPT.md`**：每句一節 `## Line N — <標籤> (Frame N)`，`**Time:**`、`**Delivery:**` 之後，**縮排 4 格或一個 Tab** 寫要唸的句子（腳本只抓縮排那一行）。一格一句，一節只能有一行縮排句；沒縮排、縮排不足、一節兩行或同一個號碼出現兩次，`narrate_lines.py`、`voice_meta.py`、`voice_check.py` 都會停下說是哪一節（舊版會把下一節吞掉，第 1 格念成第 2 句還全部通過）。
- 旁白照「子句」切，每個逗號、句號、問號就是一個畫面揭示點（上游的說法是「旁白就是時鐘」，見 `HF/references/sound.md` §2）；數字寫成國字（「零點八一秒」），畫面上照常寫阿拉伯數字。長度用每秒 4–4.5 個中文字估：上游的英文數字（每格約 19 個字、每秒 2.2 個字）不適用中文。
- 畫面上的字是短的動態文字（關鍵詞、數字、標籤），**不要把旁白整句印在畫面上**：字幕軌已經有了。
- 反過來，旁白也不照念畫面上的字，而是補畫面講不出來的「為什麼」與「怎麼來的」。教學、科普片用第三人稱的口語講解，少用「你」；講到重點時用一句口頭提示帶出來（例如「注意」「這就是」「我們把它叫做」），觀眾知道該記哪一句。這兩條改寫自 `claude-video-specs` 教學影片規範的旁白文案（MIT）。
- 會在多格出現的主角（車、人、儀器）先畫成一個共用 SVG，固定各部件座標（範本 `assets/explainer/shared-asset.example.svg`），每格照抄、只整體縮放。

## 5. 旁白、子句時間與念錯初篩

```bash
python3 "$SKILL/narrate_lines.py" --project "$P" --voice-gender male --only 1 2   # 先產前兩句
python3 "$SKILL/narrate_lines.py" --project "$P" --voice-gender male              # 其餘
python3 "$SKILL/voice_meta.py" --project "$P"
python3 "$SKILL/voice_check.py" --project "$P"            # 機密旁白加 --local-only
python3 "$SKILL/explainer_build.py" sync-durations --project "$P"
```

- 男聲或女聲一定要先問（全域規則）。`--rate=-5%` 放慢一點適合國小國中。旁白路線、試聽與唸錯字見 [narration.md](narration.md)。
- `narrate_lines.py` 印出每句實際引擎並寫進 `assets/voice/raw/engines.json`；混到不同引擎時會警告，那就整組刪掉重產，全片只用一個聲音。
- `voice_meta.py` 去頭尾靜音、用原稿子句加 ffmpeg 停頓偵測對時間，寫 `audio_meta.json`。印出「N spans, N clauses」數字相同最理想；不同時它照字數比例分配再貼齊子句開始之後最近的停頓，時間只往前走，像「對」這種很短的子句也至少有 0.2 秒。重跑時保留檔案裡原本的 `bgm`、`sfx` 與其他欄位，放好配樂或音效之後再重產旁白不會把它們清掉。全片第一個子句至少從 0.1 秒開始：字幕用 `tl.set` 切換高亮，排在 0 秒的切換在渲染裡不會發生（實測第一句整句沒高亮），`HF/references/captions.md` 也說字幕不要正好在 0 秒出現。
- **字幕不用聽寫的時間**：上游現在的字幕做法是先轉錄、拿每個字的時間（`HF/references/captions.md`）；旁白原稿已知時，本 skill 仍用原稿子句加停頓，字幕不會出現簡體、錯字或阿拉伯數字。
- **轉錄只當念錯初篩**：`voice_check.py` 把各句接成一個檔（每句後空 1 秒），經 `video-processing-automation/scripts/transcribe_preferred.py` 轉錄一次（Groq 優先，失敗或沒有上傳同意時用本機 faster-whisper；`--local-only` 一律本機），不帶提示詞，再逐句和原稿比對（標點拿掉、數字照原稿的唸法換成國字）。比對率低於 0.85，或差異碰到數字、否定詞（不、沒、無、非、未、別、勿、否、莫）、英文名字的句子標 `LOOK`，結束碼 1：去聽那幾句，真的念錯就用 `fix_voice.py`（漏一個「不」整句比對率仍有 0.98，所以不能只看比對率）。共用路線一路退到 MacWhisper、只產生 SRT 時，它改拿 SRT 的每一條比對。結束碼 2 是檢查本身跑不了（沒有旁白檔、`SCRIPT.md` 格式不對、ffmpeg／ffprobe 讀不了、沒有任何轉錄結果），和「有句子要聽」分開。它印出實際引擎與 Groq 失敗原因，`DELIVERY.md` 照抄。聲調錯 ASR 聽不出來，仍要人耳。
- `sync-durations` 把 `audio_meta.json` 的 `duration_s`（真實旁白長度加句後停頓 `--pad 0.7`、最後一句 `--last-pad 1.8`）寫成每格的 `- duration:`，沒有那一行就補上；不要手改。
- 沒有旁白的片：`STORYBOARD.md` 寫 `music: none`、不寫 `SCRIPT.md`、沒有音效，就是無聲片；這時考慮改用 B 模式。

## 6. 鏡頭

`shots.json`（範本 `assets/explainer/shots.example.json`）每格寫：

```json
{ "1": { "device": "one diagram that grows", "motion": "path draw-on, then a count-up that lands",
         "note": "一句話說明鏡頭構想", "focal": "這一格的主角", "roles": "每個元素的角色", "sfx": "none",
         "scenes": [[0, "第 0 個子句時畫面出現什麼、怎麼動、放哪裡"], [2, "..."]] } }
```

```bash
python3 "$SKILL/apply_shots.py" --project "$P"
```

- `scenes` 的數字是 `audio_meta.json` 裡該句的子句序號，`apply_shots.py` 換成真實秒數，寫成 `Scene 1 (0.0–1.6s) [VO: 「…」]: …` 放回 `STORYBOARD.md`，`device`、`motion`、`focal`、`roles`、`sfx` 寫成那一格的 `- key: value`，每次重跑都整組換新。`reads`、`sound` 是分鏡自己的欄位：手寫在 `STORYBOARD.md` 的會保留，`shots.json` 有給那一格才換掉。它和 `explainer_build.py` 用同一個分鏡讀法（`## Frame 2 — 標題`、`## Frame 2: 標題`、`## Frame 2 - 標題`、`## Scene 2 …`，H2 或 H3），最後一格後面接 `## Notes` 之類的節不會被動到；找不到格、子句號碼超出範圍時明確停下。旁白改過就重跑。
- `device` 選 `HF/references/types/explainer.md`〈Devices that explain〉裡的一種（物件本身就是解釋、一張逐步長大的圖、連續變形、一個例子走到底），`motion` 用 `HF/references/motion.md` 的詞寫動作。舊版的 `blueprint`、`rules` 指向已退役的 `hyperframes-animation` 檔案，現在只當一般註記保留，沒有東西會去讀。
- 內容非 3D 講不清楚（地形、分子、天體、立體圖形、物理模擬）時直接排成 three.js 格，不用先問：該格 `note` 寫 `3D`，派工時附上 [threejs-frames.md](threejs-frames.md) 與範本 `assets/explainer/three_scene.example.html`。
- 數線、坐標平面與函數圖、分數條、算式一步步變形、幾何、統計圖、機率樹狀圖、表格這類數學畫面，用本 skill 的數學元件庫：該格 `note` 寫 `math`，做法見 [math-visuals.md](math-visuals.md)〈數學元件庫〉。
- 命名過的效果（掃描線、粒子、閃光、轉場、圖表）先查官方元件庫，查不到才自己畫：`hf catalog --query "<英文描述>" --json`（用法見 `hyperframes-registry`）。

## 7. 逐格製作

```bash
python3 "$SKILL/explainer_build.py" packets --project "$P"
```

- `packets` 為每格寫 `.hyperframes/frame-packets/<frame_id>.md`：要寫的檔案、composition id、長度、畫布、字幕帶上限、這一格的子句時間表，以及 `STORYBOARD.md` 裡這一格的整段原文。第一次跑會把 `assets/explainer/dispatch_context.md` 複製成同資料夾的 `_dispatch_context.md`。舊工作流的工作包還會內嵌上游的 blueprint 與動作配方，那些檔案已經刪了；現在動作照每格的 Scene 行與 `HF/references/motion.md`。
- 填好 `_dispatch_context.md` 的每個 `<…>`：專案路徑、畫布、字幕帶上限（1080 高時 y ≤ 896；髮絲線 880 是畫出來的線，不是第二個上限）、`## Video direction` 原文、內容色、共用素材（哪些部件不能變形、哪些線段可以延長）、相鄰格要接的幾何。它是 worker 唯一的工作契約（舊版另有官方 `_role.md`，已隨工作流退役），最後一節講定 A 模式自己的規則（自己預覽、id 寫法、0.5 秒主角、可讀檔案、字幕帶、回報），不要刪。
- `theme.json` 在派工前就要寫好（至少三色、`source` 與 `font`）：worker 的單格預覽靠它套色。
- 有 3D 格時，派工前由主控 Agent 把 `three.min.js` 放進 `$P/assets/lib/`（取得方式見 [threejs-frames.md](threejs-frames.md) 第 1 條）；worker 不能自己下載。少了它 `lint` 不會發現（只檢查 script 標籤有沒有寫），預覽會沒有 3D 畫面、console 報 `THREE` 未定義，所以派工前先確認：`test -f "$P/assets/lib/three.min.js"`。
- 有數學格（`note` 寫 `math`）時，派工前由主控 Agent 把元件庫放進專案：`mkdir -p "$P/assets/lib" && cp "{{SYNC_ROOT}}/skills/code-animation-video/assets/explainer/math-kit.js" "$P/assets/lib/"`。少了它，該格預覽只剩背景與髮絲線，`preview_frames.py` 卻照樣成功結束、log 不報錯（2026-11-28 實測），所以派工前先確認：`test -f "$P/assets/lib/math-kit.js"`。
- 每格的工作者依序讀：`_dispatch_context.md` → 自己的工作包 → `frame.md` → 共用素材，只寫自己的 `src` 檔。HyperFrames 本身的規則以 `HF/../SKILL.md`〈Contract〉與 `HF/references/format.md` 為準，A 模式的重點：
  - 整個檔案只有一個 `<template>…</template>`，GSAP 與 CustomEase 的 `<script>`（照派工範本那兩行，附 SRI）、所有 `<style>`、`<script>` 都在裡面。
  - 最外層用 `div#root`，屬性帶 `data-composition-id`（填 frame_id）與寬高的 `data-width`、`data-height`；根樣式**只透過 `#root` 選擇器**寫。
  - 滿版背景（底色、網格）放在一個全長的 `class="clip"` 元素上，不要畫在 `#root`。
  - 一條 paused 時間軸，註冊在 `window.__timelines["<frame_id>"]`；id 都以 `<frame_id>-` 開頭（CSS 用 `[id="…"]` 或在 JS 用 `getElementById`）。
  - 每個 Scene 是時間軸上的一段，跟著子句時間揭示；只有最後一格可以有退場。
  - 0.5 秒內畫面不能是空的（底、共用主角或上一格的最後畫面在場）；焦點本身照子句揭示。全片第一格的第 0 格就是縮圖，要看得到主題（`hf check` 會報 `first_frame_empty`）。
  - 接續上一格畫面的格，前 0.5 秒（交叉淡化）保持靜止再開始動，否則兩格疊出殘影。
  - **做完先預覽自己的格**：`preview_frames.py <專案> --frame <frame_id> --at <各 Scene 結束時間>`，用 `theme.json` 套色、畫出字幕帶，逐張看過才交。
  - 用到的每個字型在檔內都有 `@font-face`，路徑寫 `assets/fonts/<檔名>`（從專案根目錄算，子 composition 也一樣；`HF/../SKILL.md`〈Contract〉第 10 條），只用 `assets/fonts/` 裡真的有的檔。
  - 套色前用 preset 的原色寫（例如 `cobalt-grid` 的 `#1F2BE0`、`#F0EBDE`），要拿強調色的元素給固定 id，之後寫進 `theme.json` 的 `accents`（`text` 會同時設 `color` 與 SVG `fill`）。
- **誰來做**：4 格以下由主 Agent 依序做。更多格時，先告訴使用者每格約十幾到二十幾萬 token，同意後才平行派（記憶體 16 GB 以下每批 3 格）。上游現在的量測是 6 格以下自己做比分給 sub-agent 快，超過才每個 worker 給兩三格同時開工（`HF/references/film.md`〈Script and pacing〉）；本機門檻維持 4 格是 Arry 2026-11-28 確認的。三個 Agent 的派工方式見 SKILL.md〈三 Agent adapter〉。先做完的格把精確幾何轉給相鄰格。
- **撞到用量上限**（Claude 回 `You've hit your session limit`／HTTP 429）：等額度恢復後**接續原本的 worker**（Claude 用 SendMessage 傳給同一個 agent，它從中斷處繼續），不要重新派工，否則已做的部分會重做。沒有續接功能的 Agent，先讀它已寫出的檔案，只把沒做完的部分重新派出。驗收實測：一批 3 格同時跑，撞上限兩次。
- 每格回來就把它的 `status` 改成 `animated`，全部回來後：

```bash
python3 "$SKILL/unify_frames.py" --project "$P"     # 去掉 Google Fonts @import、統一字型堆疊與髮絲線
```

## 8. 組裝、字幕、套色、轉場

```bash
python3 "$SKILL/explainer_build.py" build --project "$P"
cd "$P" && hf lint . && hf check --json .
```

`build` 依固定順序跑完下面五到六步，任一步失敗就停（順序錯會出事，所以不要手動拆開跑，除非只是在查問題）：

1. **`captions`**：先確認每句旁白都比它的格短（比格長時旁白會被截斷、字幕跑進下一格，直接停下請你跑 `sync-durations`），再把 `audio_meta.json` 的子句依 `HF/references/captions.md` 的原則分組：換格、停頓 0.15 秒以上、句尾的？！。、或超過 `--max-chars`（預設 18 個字）就換一組；全片第一組至少從 0.1 秒開始，每組最晚在下一組開始時收掉。寫 `caption_groups.json` 與 `compositions/captions.html`：有 `.hyperframes/caption-skin.html` 就填 preset 皮膚的保留位置（分組、長度、畫布、色票），沒有就用腳本內建的同介面皮膚。字幕字型直接從 `theme.json` 宣告（舊流程要另跑 `patch_captions.py` 補中文字型，現在不用），並寫一個空的 `caption-overrides.json`（runtime 有字幕時會讀它）。字幕檔記下它是用哪一版旁白與格長建的；這次沒有旁白而跳過時，舊的 `captions.html` 會改名成 `captions.html.stale`，不會被組裝掛上去。
2. **`assemble`**：照 `STORYBOARD.md` 的順序與 `- duration:` 寫 `index.html`：每格一個 host（`data-track-kind="graphics"`、寬高）、每句旁白一個 `<audio>`、字幕 host（`data-track-kind="captions"`）、配樂與音效（有的話；音效共用一條軌，重疊時才開下一條，`HF/references/format.md`〈Lanes〉）。`#root` 的底色用 `frame.md` 的 paper 色，之後 `theme.py` 換成背景色。組裝前逐格檢查：檔案存在且不是空的、`data-composition-id` 和 frame_id 一致、有時間屬性的元素都帶 `class="clip"`、同一條軌的 clip 不重疊；根元素缺寬高會自動補上並列出來。總長和 frontmatter 的 `duration:` 差超過 10% 時提醒：刻意的就改預期值。字幕檔和目前的旁白或格長對不上（例如改了旁白卻沒重建字幕）、或旁白比格長時，組裝直接停下；音效的 `file` 空白或指到資料夾會被略過並列出來。
3. **`theme.py`**（有 `theme.json` 時）：從「配色前原檔」（`.hyperframes/pre-theme/`）重套，可以一直換顏色。套過色的檔案留有標記：字幕或 index 重新產生後沒有標記，它會自動更新原檔。`--restore` 回到原色。**直接手改套過色的檔案沒有用**：下次 `theme.py` 會從 `pre-theme/` 的原檔重新套色，手改的內容被蓋掉；要改就改 `.hyperframes/pre-theme/` 裡的同名檔，再跑 `build`。
4. **`transitions inject`**：上游現在的 `transition_in` 只是註記，要自己做（`HF/references/storyboard-format.md`）；這一步替每個不是 `cut` 的邊界讓前一格多留一段，下一格在上面淡入，兩格分到 0／1 兩條軌，並把補間寫進 `index.html` 主時間軸（含一條全長的錨點，Studio 才讀得到正確長度）。前一格的根元素與「原本撐到格尾」的 clip 一起延長，畫面才不會在轉場中途消失。能用的種類：`crossfade`（0.5 秒）、`blur-crossfade`（0.6 秒，模糊換場）、`push-slide LEFT|RIGHT|UP|DOWN`（0.5 秒），可加秒數（`crossfade 0.4s`，上限 2 秒），括號或 `#` 後面的註記不影響（`cut（硬切）` 仍是硬切）；其他名稱會警告並改用 crossfade。前一格的延長不管格檔用雙引號或單引號寫 `data-duration` 都改得到。更有戲的轉場（物件變成下一個場景、顏色淹沒、從點擊處展開）照 `HF/references/motion.md`〈Transitions with a cause〉在格裡自己做，或用 registry 的轉場元件。它每次都從 `STORYBOARD.md` 的長度重算、換掉自己上次寫的區塊，**重跑幾次結果都一樣**（舊版連跑兩次會把格延長兩次）。
5. **`transitions verify`**：每個轉場兩格確實重疊、在不同軌、補間有寫到兩格、前一格的格檔真的延長到轉場結束；同一條軌沒有重疊；`index.html` 裡沒有任何格時直接失敗，不會回報「0 個轉場沒問題」。
6. **`place_media.py`**（有 `media.json` 時）：照片與 AI 影片放進套過色的格。

單獨的子指令（`captions`、`assemble`、`transitions inject|verify`）可以分開跑來查問題；改完一律回到 `build`。

`hf lint`／`hf check --json` 可以保留的警告：

- `id_requires_css_escape`／`id_override_reduced_specificity`：以數字開頭的 frame id，屬寫法建議，不影響輸出（兩格的測試片就有 40 條）。
- `clip_media_fit`（旁白比格短）：格長含句後停頓。
- `text_occluded`（info）：把背景 clip 當成遮蓋，放大截圖確認看得到就好。

要處理的警告：

- `text_below_floor`（28 px 下限）：照片圖說與來源由 `place_media.py` 預設 32／28 px，不會再報。其他字（例如手做的下標「2」）放大到 28 px 以上；真的只是紋理、不是給人讀的字，加 `data-layout-ignore` 並在 `DELIVERY.md` 寫理由。
- `first_frame_empty`、`dead_stretch`、`line_unread`：照 `HF/references/review.md` §1 判斷，刻意的停留在 `REVIEW.md` 寫理由。
- `caption_track_kind_missing`：新組裝的 index 已經帶 `data-track-kind="captions"`；還看到它，代表 index 是舊流程組的，重跑 `build`。
- 其他錯誤一律修。

## 9. 媒體層

照片證據卡、生成圖背景與 AI 影片的規則、授權與擺放，見 [media-layers.md](media-layers.md)。指令順序：`find_images.py` → 生圖（`image-generator` 或 `codex_images.py`）→ `ai_video.py prompt／run／check` → 寫 `media.json` → `treat_images.py` → `explainer_build.py build`（最後一步就是 `place_media.py`）→ `hf lint`、`hf check --json`。

## 10. 審查與全片

上游現在的終端機工作循環是 check → snapshot → preview → render（`HF/../SKILL.md`〈Work loop〉），審查的問法與筆記格式在 `HF/references/review.md`；本 skill 的完整循環與檢查表在 [review-loop.md](review-loop.md)。A 模式的指令：

```bash
cd "$P"
hf check --json . > "$V/checks/check.json"            # 有錯先修
hf snapshot --review -o "$V/checks/review" .         # 三張審查圖，本機截圖、不上傳
{ hf --version; hf render . -q draft --workers <hw_check 建議> -o "$V/renders/draft.mp4"; } 2>&1 | tee "$V/renders/render_draft.log"
$PY "$SKILL/sheet.py" --video "$V/renders/draft.mp4" --at "0,$(python3 "$SKILL/review_times.py" --project "$P")" --out "$V/checks/sheets" --name clauses --width 480
```

- `snapshot --review` 寫三張圖：每格開始後 0.3 秒與中段（`review-beats.jpg`）、每個轉場前後各 0.2 秒的五格條（`review-seam-NN.jpg`）、手機寬 360 px 的版本（`review-phone.jpg`）。三張都打開看，照 `review.md` §2 的問題逐張問，筆記寫成 `t=秒 · 位置 · 問題 → 怎麼改 · 什麼不動`，分 P0／P1／P2。轉場的前一格多留的那段結束處也會被當成一個接縫（兩格的測試片在 5.25 秒多一張「→ end」），看一眼確認沒跳就好。單格或要放大字型時用 `preview_frames.py`（`--frame`、`--zoom`）。
- `review_times.py` 讀 `index.html` 裡每句旁白的 `data-start` 加上 `audio_meta.json` 的子句結束時間，印出每個子句結束前 0.15 秒；加 `--table` 看逐句對照。另外也要看第 0 格、每個轉場中間與最後一格。
- 有音效時，第一次 draft 之前先跑 `python3 "$SKILL/sfx_timing.py" --project "$P"`（時機與規則見 [review-loop.md](review-loop.md)〈聲音〉）。
- 有數學格時，這一輪的 draft 看完就照 [math-visuals.md](math-visuals.md)〈交片前的數學檢查〉填 `$V/checks/math_check.json`，`stamp` 後 `verify` 要 `RESULT PASS`，才算這一輪沒有問題。
- 修到一輪都沒有問題，寫 `$P/REVIEW.md`（`review.md` §4：做了哪些取捨、量了什麼與只看了什麼、聲音只量沒聽、最弱的一鏡、刻意保留的警告），才做最後幾步：

```bash
$PY "$SKILL/subset_fonts.py" --project "$P"          # 最後才瘦身；改過任何字都要重跑
hf preview --background .                             # 開 Studio 預覽，把專案網址給使用者（自主模式也開，不等回覆）；交片後 hf preview --stop .
{ hf --version; hf render . -q high --fps 30 --workers <建議> -o "$V/01_Final_Output/<影片名>.mp4"; } 2>&1 | tee "$V/renders/render_high.log"
python3 "$SKILL/check_render.py" "$V/01_Final_Output/<影片名>.mp4" --loudness --transitions <各格開始時間> --times <要抽查的時間> --out-dir "$V/checks/final"
```

- `preview --background` 預設會在本機開瀏覽器；只想確認網址回 200（例如排程或測試）時加 `--no-open`，`--status` 看狀態、`--stop` 關掉。
- render log 第一行是這次實際用的 HyperFrames 版本（`@latest` 在製作期間可能換版，驗收時一支片從 0.8.170 變成 0.8.188），`DELIVERY.md` 照 high 那份 log 寫。`-q high` 與上游的 `delivery` 是同一級。
- **字型與 GSAP 要看畫面確認**：0.8 版的 log 會印 `Inlined CDN script`（GSAP）與 `Embedded local font file`，0.9.104 實測已經不印這兩行。現在改看抽查畫面：動畫有沒有動（`check_render.py` 的「畫面靜止」）、字形是不是源石黑體（放大一格看）。log 裡看到 HyperFrames 從 Google Fonts 抓 `EB Garamond`，是它替通用 `serif` 補的決定性字型，渲染時要連網，但不影響套色後的文字。
- 有數學格時，high 渲染後再跑一次 `python3 "$SKILL/math_check.py" verify "$V/checks/math_check.json" --project "$P"`（字型瘦身不影響指紋，改過字或數字才會失敗）。
- 響度不在 −14 ±1 LUFS 時：`python3 "$SKILL/voice_meta.py" --project "$P" --gain-db <目標減實測>`，每句加同樣的增益再過 limiter。它在量停頓之後才加增益，子句時間不變，不必重建字幕；重新渲染 high 再量一次。注意它會從 `assets/voice/raw/` 重做，**用過 `fix_voice.py` 的句子會被蓋回原錄音**：那種情況改成只對修過的檔案手動加增益，或修句之前先調好響度。
- 實測速度：Apple Silicon 8 GB、`--workers 1`：17 秒、3 格的片 draft 約 24 秒、high 約 26 秒；51 秒、6 格的片 draft 1 分 12 秒、high 1 分 20 秒。2026-11-29 新流程的 12.1 秒、2 格測試片在本機 draft 4.9 秒算完（auto 開 8 個瀏覽器）。
- `check_render.py` 的「畫面靜止」：只有小元素在動（例如幾顆 8 px 的點飛出）時，它會改列在 `small_motion_intervals`（INFO，附中間時間點的抽查畫面），不算警告；看一下那張抽查畫面確認真的在動就好。

## 11. 改了東西之後要重跑什麼

| 改了什麼 | 從哪裡開始重跑 |
| :-- | :-- |
| 旁白文字 | 刪掉該句的 `raw/NN.wav` → `narrate_lines.py` → `voice_meta.py` → `voice_check.py` → `explainer_build.py sync-durations` → `apply_shots.py` → `packets` → 檢查該格的程式時間常數 → `build` → `subset_fonts.py` |
| 某個字唸錯 | `fix_voice.py`（見 [narration.md](narration.md)）→ `build` → `subset_fonts.py` |
| 某一格的畫面 | 重寫那格 → `unify_frames.py` → `build` |
| 三色或字型 | 改 `theme.json` → `build` → `hf lint`、`hf check`（換字型後字寬會變，可能溢出或重疊） → `subset_fonts.py` |
| 套色後才發現某格或字幕有小錯 | 改 `.hyperframes/pre-theme/` 裡的同名檔（不要改套色後的檔） → `build` → `hf lint`、`hf check` → `subset_fonts.py` |
| 轉場種類或秒數 | 改 `STORYBOARD.md` 的 `transition_in` → `build` |
| 照片或 AI 影片 | `treat_images.py` → `build` → `hf lint`、`hf check` → `subset_fonts.py` |
| 有數學的格（字、數字、圖形） | 照上面該改的那一列重跑 → 重算 draft、重看那幾鏡 → 更新 `math_check.json` → `math_check.py stamp` → `verify` |

## 12. 交付

```bash
python3 "$SKILL/meta_srt.py" --project "$P" --out "$V/01_Final_Output/<影片名>.srt"
```

- SRT 一句子句一條，時間和畫面字幕相同，文字是原稿。
- `DELIVERY.md` 用 [production-workflow.md](production-workflow.md)〈步驟 7〉的範本，A 模式另外寫：旁白每句的實際引擎與 fallback 原因（`engines.json`）、有沒有經過人耳試聽、`voice_check.py` 的實際引擎與結果（標 `LOOK` 的句子怎麼處理）、資料來源與每個數字是宣稱或估算、照片授權與 AI 生成標示、源石黑體的 release 與 SHA-256、本 skill 的版本（`SKILL.md` 的 `metadata.version`）、HyperFrames 版本（high 的 render log）、響度量測值、數學檢查結果（`math_check.py verify` 的最後一行；沒有數學格就寫「無數學內容」）、`REVIEW.md` 的短版、和需求不同的地方（例如片長）、沒做的部分（例如沒有配樂）。
- 製作跨日或中途停很久時，記下每個階段實際用的本 skill 版本：中途改版時，前後段的規則可能不同。
- `ASSETS.md`：每個素材的檔名、來源（使用者提供／原創程式／生成／Wikimedia）、授權或使用依據、用在哪幾格；preset 的版面與字幕皮膚來自共用 `hyperframes` skill（Apache-2.0）。
- 另附一份可以直接貼到影片說明欄的**素材來源清單**：`assets/images/web/CREDITS.md` 每張照片的作者、授權與授權網址（`find_images.py` 已寫好「已裁切、調色」）；生成圖和 AI 影片也各列一行：用的工具，以及提示詞放在哪裡（影片在 `assets/videos/gen/<名稱>/prompt.txt`，圖片在 `assets/images/gen/codex_prompt.txt`）。

## 附錄：舊工作流對照

上游退役的 `faceless-explainer`（最後一版 `207c8a4`）每一步，現在由誰負責（上游以 `4ea027eb2` 對照，2026-11-29）：

| 舊步驟或腳本 | 上游現在 | 本 skill 現在 |
| :-- | :-- | :-- |
| 官方 skills 快取（`hf_official.py`） | 工作流刪除，知識在 `hyperframes` 的 references | 不需要；`hf_official.py` 退役 |
| `init --skill=faceless-explainer`、`skills update`、`auth status`、偏好與 recipe | `init <dir> --skip-skills`；`media-use` 未安裝 | `explainer_build.py new`；帳號類指令由 `hf_cli.py` 擋下 |
| 手寫 `capture/extracted/` 給品牌混色 | 沒有對應 | 不寫；原文放 `BRIEF.md` |
| `build-frame.mjs --preset` | preset 移到 `hyperframes/assets/frame-presets/`，直接讀 `FRAME.md`，皮膚註明「複製後填洞」 | `explainer_build.py preset`；配色交給 `theme.py` |
| story-spine、story-design、script-format | `story.md`、`types/explainer.md`、`storyboard-format.md`（`reads`、`sound`）、`spec.md` | §4 照這幾份寫；子句切法與國字數字是本機規則 |
| `audio.mjs`（HeyGen／Kokoro 旁白、配樂查詢、音效下載） | `media-use`（未安裝）；本機用 `voice-reply`、`sound.md` | `narrate_lines.py`（voice-reply）；音效手放再跑 `sfx_timing.py` |
| `audio.mjs sync-durations` | 「旁白就是時鐘」，沒有腳本 | `explainer_build.py sync-durations` |
| 轉錄取得字的時間 | `captions.md`：共用路線轉錄後匯入 | 字幕用原稿子句（`voice_meta.py`）；轉錄只做念錯初篩（`voice_check.py` → `transcribe_preferred.py`） |
| `hyperframes-animation` blueprint 與動作配方、`frame-packets.mjs`、`_role.md` | 檔案刪除；`motion.md`、`types/explainer.md` 的 devices；6 格以下自己做 | `shots.json` 改寫 `device`／`motion`；`explainer_build.py packets`；`_dispatch_context.md` 是唯一工作契約 |
| `captions.mjs build`＋本機 `patch_captions.py` | `captions.md` 的分組與收尾規則；皮膚仍在 preset 裡 | `explainer_build.py captions`（一併宣告字型；`patch_captions.py` 只留給舊專案） |
| `assemble-index.mjs` | `format.md`（host 與場景同 id、軌道、`data-track-kind`） | `explainer_build.py assemble` |
| `transitions.mjs inject`／`verify` | `transition_in` 只是註記，自己做；`motion.md` 轉場表 | `explainer_build.py transitions`（重跑結果相同） |
| `lint` → `check` → `snapshot --at` → `preview` → `render -q high` | `check --json` → `snapshot --review`＋`review.md`（`REVIEW.md`）→ `preview` → `render`，再用 ffprobe 與解碼畫面確認 | §8、§10：`hf_cli.py` 跑同一個循環，`sheet.py`、`check_render.py` 量成品，單格用 `preview_frames.py` |
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_EXPLAINER_WORKFLOW_MD_1CD750E596

# code-animation-video/references/hardware.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/hardware.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/hardware.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_HARDWARE_MD_A049D36BD1'
# 硬體：哪些步驟吃什麼資源

動工前跑 `python3 "$SKILL/hw_check.py" --project <影片資料夾>`：它偵測 CPU、記憶體、NVIDIA GPU 和硬碟空間，印出建議。**那些建議是依經驗法則推估的，不是跑分**；下面說明依據與實測資料。

> 出處：改編自 `mathruffian-dot/claude-motion-explainer` 的 `hardware.md`（MIT）。本 skill 改了旁白與 AI 影片的建議，並加上 Apple Silicon 8 GB 的渲染實測與 64 GB 本機 H3 的實測。

## 實測資料

| 機器 | 片子 | draft | high | worker |
| :-- | :-- | :-- | :-- | :-- |
| Intel Ultra 7 270K（24 核）、95 GB、RTX 5090（上游） | 105 秒、9 格解說片 | 約 75–80 秒 | 約 85–90 秒 | `auto` 選了 3 |
| Apple Silicon、8 核、8 GB（本 skill，2026-10-18） | 17 秒、3 格解說片 | 約 24 秒 | 約 26 秒 | 1 |
| Apple Silicon、8 核、8 GB（全新 Agent 驗收，2026-10-23） | 51 秒、6 格解說片 | 1 分 12 秒 | 1 分 20 秒 | 1 |
| Apple M2、8 GB（0.2.0 驗收） | 193 秒 MV（B 模式） | high 的七成左右 | 數分鐘 | 低記憶體模式 |

效能普通的電腦大約照片長等比例變慢。

## 吃重：決定能不能跑

**MiniMax H3 本機生成（AI 影片，選配）**
- 上游實測生成時用了約 26 GB VRAM（RTX 5090 32 GB，快速模式 8.5 秒片段約 91 秒）。
- 有這種顯卡（或租得到雲端 GPU）：ComfyUI＋官方模型檔，用參考 runner `h3_runner.py`，快速模式（`"draft": true`）上游實測約快 4 倍。
- **Apple Silicon、64 GB 統一記憶體、已裝 `media-asset-kit` 的 `h3local`**：本機路線，`ai_video.py run --runner h3local`（GGUF 模型、DMAD 4 步，不上傳、不花錢）。實測（M5 Pro 64 GB）：672×384、3 秒約 3–4 分鐘（`--runner h3local` 驗收一次 178 秒，含啟動 ComfyUI）；1344×768、3 秒約 751 秒，全尺寸約慢 3.5 倍，所以卡片用 672×384、滿版背景小尺寸生成再放大。安裝門檻是 64 GB（模型同時載入約 39 GB）；還沒裝時 `media_kit.py install h3local` 先列下載量（約 50 GB），使用者同意才加 `--yes`。`hw_check.py` 偵測到已安裝時會建議走這條。參數見 [media-layers.md](media-layers.md)〈Mac 本機參數〉。
- 其他電腦（沒有這種 NVIDIA 顯卡的 PC、64 GB 以下或還沒裝 `h3local` 的 Mac）：用 `media-asset-kit` 的雲端 API（按秒計費、先估價），或 `local-ai-short-film` 的 Colab 版。見 [media-layers.md](media-layers.md)。

## 中等：決定要等多久

**HyperFrames 輸出**
- 開好幾個無頭 Chrome 一格一格截圖，再交給 ffmpeg 壓成影片；主要吃 CPU 與記憶體。
- 每個 Chrome worker 都占記憶體：8 GB 以下用 `--workers 1`（一次只跑一個渲染，渲染時不開其他重的程式），8–16 GB 用 2，更多用 `auto`。記憶體不足時 Chrome 會啟動逾時，見 [pitfalls.md](pitfalls.md)。
- 一支片通常輸出 2–3 次：draft、修改後再一次 draft、最後的 high。

**中文字型**
- 源石黑體粗體約 15 MB，Noto Sans／Serif TC 各 12–17 MB，每一格都要載入。
- `subset_fonts.py` 只留下片中用到的字。實測：源石黑體 15.0 MB → 78 KB（197 個字）；上游 Noto 兩套 358 個字共約 570 KB，逐格比對畫面 SSIM 0.999996。
- 上游在快的電腦上沒有量到輸出變快；好處是檔案小、每個 worker 要載入的少（HyperFrames 會把 5 MB 以下的字型轉成 data URI 嵌入，更大的保留成檔案），搬移、上傳專案也快。

**`hyperframes check`**：要開瀏覽器跑整支片，17 秒的片約 10 秒；`--at-transitions` 會更久（193 秒的 MV 要 7 分鐘以上），不要和渲染同時跑。

## 輕量：一般電腦都沒問題

- ffmpeg 小工具：`voice_meta.py`、`sheet.py`、`check_render.py`、`meta_srt.py`，每次幾秒。
- 其餘 Python 腳本都只要幾秒：`apply_shots.py`、`explainer_build.py`、`place_media.py`、`theme.py`、`treat_images.py`、`unify_frames.py`。`voice_check.py` 走本機 faster-whisper 時要載入轉錄模型（兩句、約 12 秒旁白實測 7 秒，模型已在快取）。
- `fetch_fonts.py`：源石黑體 zip 約 48 MB，每個 release 只下載一次，之後從共用資料區複製。

## 不吃本機硬體，但有其他成本

- **平行派出的逐格 sub-agent**：很耗 token（上游 9 格的片每格約 14–22 萬；2026-10-23 驗收 6 格每格 21–26 萬、合計約 139 萬）。工作者會用 `preview_frames.py --frame` 在本機開瀏覽器預覽，同時跑時記憶體會有一陣高峰：16 GB 以下每批 3 格，8 GB 時預覽一次一個；4 格以下乾脆由主 Agent 依序做。同時跑幾個 worker 也容易撞到方案的用量上限，處理方式見 [explainer-workflow.md](explainer-workflow.md) §7。
- **需要網路的部分**：Edge／ElevenLabs 旁白、各格從 CDN 載入 GSAP、`fetch_fonts.py`、Wikimedia 照片、雲端 H3、HyperFrames 為通用 `serif` 從 Google Fonts 補字型；有 3D 格時，開工時從 registry.npmjs.org 取一次 three（之後放專案的 `assets/lib/`）。

## 3D 格（three.js）

- WebGL 有 GPU 就用 GPU；沒有時 Chrome 改用軟體算（SwiftShader），一樣渲染得出來。
- 上游實測（依上游紀錄，本機未實跑）：55 秒、整支 3D 的等高線片，1920×1080、30 fps、high 品質，24 核桌機用顯示卡算約 145 秒（auto 只給 1 個 worker）；關掉瀏覽器 GPU、開 2 個 worker 改用軟體算約 163 秒；兩次輸出逐格比對 SSIM 約 0.998。同一台機器 105 秒的 2D 片約 85–90 秒，換算 3D 每秒片長約是 2D 的 2.5 倍。
- Mac mini（M5 Pro 64GB）2026-11-27 實測：範本的 3D 地球格 6 秒、1920×1080、30 fps、high，`--browser-gpu`（硬體 WebGL、auto 給 6 個 worker）13 秒；`--no-browser-gpu --workers 2`（SwiftShader 軟體算）7 秒；兩次輸出逐格 SSIM 平均 0.9995。同一格拉長到 55 秒（1650 格）：顯示卡 14 秒（8 個 worker）、軟體 44 秒，逐格 SSIM 平均 0.9995。短片時軟體可能比較快（顯示卡有探測與多開 worker 的固定成本），片子一長顯示卡就快約 3 倍；上游那支 55 秒的等高線片場景更重，沒在本機重做，重場景仍以實測為準。
- 筆電沒有實測；重的 3D 場景用軟體算吃 CPU，可能慢上好幾倍。想先估時間：只用 `--quality draft` 渲染最重的那一段，量完再按片長換算。

## 刻意不用的 HyperFrames 選配

`hyperframes doctor` 列出的選配元件（Kokoro、MusicGen、Whisper）這裡都不用：旁白對時間用原稿加停頓偵測（不用 Whisper），旁白走 `voice-reply`（不用 Kokoro 或 HeyGen TTS），沒有音訊的 B 模式短片配樂 MiniMax Music 3 優先、不能用時用 `synth_score.py`（不用 MusicGen）。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_HARDWARE_MD_A049D36BD1

# code-animation-video/references/math-visuals.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/math-visuals.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/math-visuals.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MATH_VISUALS_MD_C01654035F'
# 主題含數學時的畫面（算式、圖形、函數圖）

解說的主題裡有算式、幾何圖形、函數圖、統計圖或機率時，A 模式照平常做，另外照下面挑動作、用數學元件庫畫，交片前一定要過〈交片前的數學檢查〉（必過關卡，B 模式與 `video-creation-automation` 的教學片也用同一關）。不是數學主題就不用讀這份。

## 基本規則

- 每個算式、每個數字都要和 `SOURCES.md` 裡核對過的答案一致；渲染後抽查算式畫面逐格核對，錯一個數字就重做那一鏡，結果記進 `math_check.json`（見〈交片前的數學檢查〉）。
- 數學式用程式排版（元件庫的算式寫法或 SVG 文字），不要用生成圖片寫算式。
- 一鏡只講一步；同一步的「為什麼」放在旁白，不塞進畫面文字。
- 圖形要和題目或說明的條件一致（等長記號、直角、平行）。需要靜態底圖時，有裝 `math-concept-page` 的話可以用它的 `scripts/geometry_renderer.py` 先畫。
- 數線、坐標平面、分數條、等號鏈、幾何、統計圖、樹狀圖、表格一律先用下面的元件庫，不要每支片從零寫。

## 數學內容常用的動作

選鏡頭動作時先從這張表找，每支片至少有 2 個「把數學結構建起來」的關鍵鏡頭：

| 動作 | 適合的內容 | 做法提示（元件庫的方法） |
| :-- | :-- | :-- |
| 逐項出現 | 列因數、列出解的範圍、條件一條一條加上去 | 每項延遲 0.4～0.6 秒，太快看不清（`text().show`、`table().show`） |
| 線條畫出來 | 因數樹、樹狀圖、輔助線、作圖 | SVG 線段長度從 0 長到全長（所有 `show` 都是這樣畫） |
| 形狀重新排列 | 24 個人分組（2×12 → 3×8 → 4×6）、面積拼補 | 同一組物件換排列，數量不變（`fractionBar().split`） |
| 數線逐點亮 | 倍數、不等式的解、絕對值距離 | 刻度依序亮起，最後框出範圍（`numberLine().interval`、`jump`） |
| 算式一步一步變形 | 移項、配方、因式分解 | 移動的項換顏色，等號位置固定不動（`equationChain()`、`\hl{}`） |
| 圖形平移 | 二次函數頂點、一次函數截距 | 原圖留成虛線，箭頭標出移動量（`plane().shift`） |
| 中心向外連 | 用到的觀念總整理 | 中心概念 → 分支線 → 各觀念，三拍出現（`arrow`、`text`） |

節奏：單一動作 0.5～1.5 秒；動作做完停 1.5 秒以上再講下一件事。每個動作都要說得出「它讓觀眾多懂了什麼」，說不出來就刪。

## 數學元件庫 `math-kit.js`

`assets/explainer/math-kit.js` 是一支在畫面裡跑的 JavaScript：在每一格的 GSAP 時間軸上排好數學圖形的揭示，可以跟著旁白子句一步一步出現，配色交給 `theme.py` 換成三色，1920×1080 下標籤不小於 32 px。範本 `assets/explainer/math_frame.example.html` 是一格完整的數學格（解 2x + 3 > 7，再把解畫在數線上），照抄改內容就能用。

### 接上元件庫

1. **主控 Agent**：派工前把元件庫放進專案，和 `three.min.js` 一樣：`mkdir -p "$P/assets/lib" && cp "<skill>/assets/explainer/math-kit.js" "$P/assets/lib/"`。用到元件庫的格在 `shots.json` 的 `note` 寫 `math`，`_dispatch_context.md` 的〈Math frames〉一節會叫那格的 worker 讀本檔與範本。
2. **worker**：把範本複製成自己的 `compositions/frames/NN-名稱.html`，把 `FRAME_ID` 全部換成自己的 composition id，填 `C`（子句開始時間）、`DUR` 與背景 clip 的 `data-duration`，改寫 `scene` 那段。
3. **一定要留著**：範本 `<template>` 裡、在兩個 GSAP 標籤之後的 `<script src="assets/lib/math-kit.js">`；`#root` 裡空的 `<div id="FRAME_ID-math">`；寫在框架檔裡的 `PAL`（`frame.md` 的 ink、ink-soft、paper 色碼字串，`theme.py` 只換框架檔裡的顏色，不會去換元件庫）。

### 共通規則

- **座標**：畫面像素，1920×1080，y 往下；所有東西放在 y ≤ 896（字幕帶以上），下髮絲線在 880。
- **先建再排**：`mk.numberLine({...})` 只建立、全部藏著；呼叫 `.show(t)`、`.point(t, …)` 這類方法才排進時間軸。忘了呼叫 `show` 的元件就不會出現。方法都回傳自己，可以串接。
- **時間**：`t` 是這一格自己的秒數，從 `C`（子句開始時間）取，依時間先後呼叫（`step` 的變暗、`answer` 都靠這個順序）。被交叉淡化接進來的格，第一個揭示從 0.5 秒以後開始。
- **第 0 格就要在的東西**：時間寫 `MathKit.NOW`（或 `MathKit.NOW + 0.3` 這種），元件在建構時就是完成的樣子，不播動畫。用在全片第一格的縮圖，以及接續上一格最後畫面、前 0.5 秒要靜止的格。
- **強調色**：元件參數 `accent: true`、算式裡的 `\hl{…}`、`highlight()`、`answer()` 會掛上 `accent-text`、`accent-stroke`、`accent-block`；`theme.json` 每一格的 `accents` 照 [theme-json.md](theme-json.md) 填四個 class 選擇器。強調色只給答案、結論與正在移動的項。
- **共通方法**：每個元件都有 `.hide(t)`、`.dim(t, 0.35)`；`mk.text()` 另有 `.highlight(t)`（換成強調色）與 `.swap(t, 新字)`（原地換字）。
- **算式寫法**（`MathKit.tex`，所有標籤與算式都用）：`\frac{3}{4}` 直式分數、`\sqrt{x}` 根號、`x^2`／`x^{10}` 上標、`a_1` 下標、`\hl{3}` 強調色、`\cancel{4}` 劃掉；`\pi \times \div \pm \le \ge \ne \approx \angle \triangle \parallel \perp \cong \sim \deg \cdot \infty \Rightarrow \therefore \because \cdots`。一般的 `-` 自動變成減號 −，`*` 變 ×，`<=`、`>=`、`!=` 變 ≤、≥、≠，三個以上的英文句點變成數學刪節號 ⋯（元件庫 0.2.0 起）；Unicode 符號也可以直接打。在 JS 字串裡反斜線要寫兩個（`"\\frac{3}{4}"`）。
- **字級**：標籤預設 32～44 px；上標、下標與分數的數字縮成 0.6 倍、0.8 倍，但不小於 28 px，所以帶上標的字用 48 px 以上才好看。

### 元件一覽

先 `const mk = MathKit.stage({ id: ID, tl, colors: PAL });`，再用下面的元件。點的座標寫 `[x, y]`。

| 元件 | 建立（常用參數，括號內是預設） | 揭示與變化的方法 |
| :-- | :-- | :-- |
| 數線 | `mk.numberLine({ x, y, width, min, max, step(1), labelStep, size(36) })` | `show(t)`；`point(t, v, { open, label: true, accent })`；`interval(t, a, b, { openFrom, openTo, accent, label, lift })`（`a`、`b` 可用 `±Infinity`；`lift: 40` 是課本式抬高射線）；`jump(t, a, b, { label: "+4" })`；`X(v)` 換成像素 |
| 坐標平面 | `mk.plane({ x, y, width, height, xmin, xmax, ymin, ymax, step(1), labelStep })`（每單位 x、y 一樣長，否則主控台警告） | `show(t)`；`point(t, x, y, { guides, name: "A", labelPos })`；`toPx(x, y)` |
| 函數圖形 | `plane.line(t, m, b, { label: true })`、`plane.parabola(t, a, h, k, { label: true, vertex: true, axis: true })`、`plane.plot(t, x => …, { label })` | 由左到右畫出，回傳圖形；`plane.shift(t, 圖形, dx, dy)` 平移（原圖留虛線、箭頭標移動量、方程式與頂點標籤自動改）；`plane.guide(t, { x: 1, label: "x = 1" })` 虛線輔助線 |
| 分數條 | `mk.fractionBar({ x, y, width, height(100), parts })` | `show(t)`；`shade(t, n, { from, accent })`；`split(t, k)` 每份再切 k 份（等值分數）；`label(t, "\\frac{3}{4}", { pos })`；`brace(t, 從第幾格, 到第幾格, { text })` |
| 等號鏈 | `mk.equationChain({ eqX, y, size(72), gap, lines: ["2x + \\hl{3} = 7", { tex: "2x = 7 \\hl{- 3}", note: "兩邊同減 3" }] })` | `step(t, i)` 第 i 行出現、前面的行變暗（超出畫面時整串往上捲）；`answer(t, i)` 那一行變成答案方塊；每行的等號（或 < > ≤ ≥）都對齊在 `eqX` |
| 幾何 | `mk.segment(P, Q)`、`mk.line(P, Q, { ext })`（延長的直線）、`mk.triangle(A, B, C, { labels: ["A","B","C"] })`、`mk.polygon(點列)`、`mk.circle(O, r)`、`mk.angle(頂點, 邊上一點, 邊上一點, { label: "60°", right, arcs, fill })`、`mk.dot(P, { label })` | 都用 `show(t)`；線段另有 `ticks(t, n)` 等長記號、`arrows(t, n)` 平行記號、`label(t, 字)`、`highlight(t)`；多邊形用 `side(k)` 取第 k 邊來加記號；圓有 `radius(t, 角度, { label })`、`chord(t, 角1, 角2)`、`at(角度)`；交點用 `MathKit.geo.intersect(P1, P2, Q1, Q2)` |
| 長條圖 | `mk.barChart({ x, y, width, height, data: [{ label, value }], yLabel, unit })` | `show(t)` 長條依序長高、數值出現；`highlight(t, k)` |
| 直方圖 | `mk.histogram({ x, y, width, height, edges: [50, 60, …], counts: […], xLabel, yLabel })` | 同長條圖；長條相連，刻度在組界 |
| 圓形圖 | `mk.pieChart({ cx, cy, r, data: [{ label, value }], labels: "percent" })` | `show(t)` 依序掃出扇形與百分比；`highlight(t, i)` 那一塊往外推出並換成強調色 |
| 機率樹狀圖 | `mk.tree({ x, y, width, height, root: { children: [{ label: "紅", p: "\\frac{3}{5}", children: [{ label: "紅", p: "\\frac{2}{4}", result: "\\frac{6}{20}" }] }] } })` | `show(t, { per: 0.9 })` 一層一層畫；`path(t, [0, 0])` 點亮一條路徑與它的結果 |
| 表格 | `mk.table({ x, y, cols: [寬…], rowHeight(86), rows: [[…], …], rowHeader, hidden: [[r, c]] })` | `show(t)` 逐列出現；`reveal(t, r, c)` 揭開預先藏起的格；`highlight(t, r, c)`（`c` 給 `null` 是整列，`r` 給 `null` 是整欄） |
| 文字、箭頭、括號 | `mk.text(x, y, 字, { size, anchor, accent })`、`mk.arrow(P, Q, { bend, soft })`、`mk.brace(x1, x2, y, { text, above })` | `show(t)`；文字另有 `highlight`、`swap` |

### 題型要用哪個元件

| 題型（國小高年級到國中） | 元件 |
| :-- | :-- |
| 整數加減、相反數、絕對值（距離） | 數線 `point`、`jump`，距離用 `brace` 標 |
| 一元一次不等式、解集合 | 等號鏈解到答案，再用數線 `interval`（空心不含、實心含） |
| 解方程式、移項、乘法公式、因式分解步驟 | 等號鏈，移動或抵消的項用 `\hl{}`、`\cancel{}` |
| 分數、等值分數、約分、分數加減（含國小） | 分數條 `shade`、`split`、`label` |
| 比與比例、應用題線段圖 | 分數條加 `brace`，或線段 `segment().label` |
| 坐標、點的位置、對稱點 | 坐標平面 `point`（`guides: true`） |
| 一次函數、斜率、截距、兩線交點 | `plane.line`、`point`、`guide`；截距改變用 `shift` |
| 二次函數的頂點、對稱軸、開口、平移 | `plane.parabola`（`vertex`、`axis`）加 `shift` |
| 三角形、等腰、全等、相似、三心 | `triangle`、`side(k).ticks`、`angle`、輔助線 `segment({ dashed: true })` |
| 平行線與截線（同位角、內錯角） | `line` 加 `arrows`、`angle`（交點用 `geo.intersect`） |
| 圓、半徑、弦、圓心角 | `circle`、`radius`、`chord`、`angle` |
| 統計（次數分配、資料比較、百分率） | 長條圖、直方圖、圓形圖，重點用 `highlight` |
| 機率（抽球、擲硬幣、兩階段） | 樹狀圖 `path`；擲兩顆骰子這類用表格枚舉加 `highlight` |
| 數列、規律、列表找關係 | 表格 `hidden` 加 `reveal` 一格一格揭開 |

### 踩過的坑

- **反斜線**：JS 字串裡的 TeX 指令要兩個反斜線。用 Python 產生框架檔時，不要把含反斜線的內容當 `re.sub` 的取代字串，它會吃掉一個反斜線，畫面變成「hl3」「rac42」；改用 `lambda`（2026-11-28 實測踩過）。
- **字型瘦身**：`subset_fonts.py` 只掃框架檔裡的字，而元件庫是在畫面裡才把 `-` 換成 −、`<=` 換成 ≤、`\angle` 換成 ∠，框架檔裡看不到這些符號。2026-11-28 起它固定保留元件庫會產生的符號；用了清單外的特殊符號時，先跑 `subset_fonts.py --check` 確認。
- **源石黑體沒有的字**：∼ 與 ⁰₁₂ 這類上下標數字沒有。相似寫 `\sim`（輸出 ∽），上下標用 `^`、`_`。
- **擠在一起**：坐標平面每單位至少 60 px，否則用 `labelStep: 2`；曲線經過的地方會壓到座標軸的數字，挑範圍時避開。數線上用 `jump` 時，上方留 200 px 以上；`jump` 的終點不要再放向上的點標籤（用 `labelPos: "ne"`）。
- **字停留太短**：等號鏈的附註（`note`）在下一步變暗前至少留 1.7 秒，否則 `hyperframes check` 報 `line_unread`。
- **交叉淡化**：`answer`、`highlight`、`swap` 是讓一份新的字淡入、原來的淡出，元件庫已在新的那份加上 `data-layout-allow-overlap`，不用自己加。
- **強調色模式**：SVG 形狀的填色要用 `accent-text`（`theme.py` 的 `fill` 模式只改 HTML 背景，對 SVG 沒用）；元件的 `accent: true` 已經選對，不要自己替 SVG 掛 `accent-fill`。
- `hyperframes check` 的 `text_box_overflow`（上標超出標籤底色幾 px）是資訊等級，可以保留。

### 驗證紀錄

2026-11-28 本機實測（當時安裝的 HyperFrames，無旁白）：用元件庫做三格 19 秒示範（數線、坐標平面拋物線平移、等號鏈），照 §8 組裝、套色、轉場，`lint` 0 個錯誤（只有數字開頭 id 的警告），`check` 通過，high 渲染 15 秒，`check_render.py --silent` PASS、0 個警告；其他元件（三角形、角、圓、平行線、分數條、長條圖、直方圖、圓形圖、樹狀圖、表格、括號、箭頭）與範本本身都用 `preview_frames.py --frame` 逐一看過。

## 交片前的數學檢查（必過）

畫面上有算式、要算的數字、幾何圖或函數圖時，這一關沒過，片子就不能交成「完成」（上游教學影片規範把它列為強制步驟，這裡照做）。看的是**渲染出來的畫面**：draft 的 contact sheet，需要時再放大單格，不是讀程式碼。

每一鏡查五項，也就是紀錄裡的五個欄位：

| 欄位 | 查什麼 |
| :-- | :-- |
| `syntax` | 算式排得對：分數線、根號、上下標與括號蓋到的範圍都對，沒有漏掉符號，也沒有露出原始碼 |
| `numbers` | 每個數字自己從頭再算一次，不是拿畫面上的答案對答案；和 `SOURCES.md` 核對過的值一致。代入檢驗或驗算寫進 `recomputed` |
| `figure` | 圖形合乎題目條件：說等腰就真的等腰，說平行、垂直就真的平行、垂直，標了等長記號的邊真的等長；比例有誇大時畫面上要註明 |
| `graph` | 函數圖的交點、頂點、對稱軸、截距位置正確；畫了切線或漸近線時合乎定義；坐標軸刻度間距相等，標的數字對得上 |
| `symbols` | 數學刪節號是「⋯」，不是三個英文句點；負號是「−」，不是連字號（元件庫的算式會自動換，`\cdots` 和 `...` 都會變成 ⋯） |

每欄填 `pass` 或 `n/a`（這一鏡沒有這種內容）；`syntax`、`numbers`、`symbols` 填 `n/a` 時要寫 `na_reason`。查到錯就修那一鏡、重算 draft、重看，再改紀錄；不能把錯的鏡寫成 `pass`。

```bash
python3 "$SKILL/math_check.py" init --project "$P" --out "$V/checks/math_check.json"    # 列出要查的鏡
#   逐鏡看 draft 截圖，填 seen（看的是哪張 sheet、第幾秒）、shown（畫面上的算式與數字）、
#   recomputed（自己的計算）、五個 checks 與 result
python3 "$SKILL/math_check.py" stamp "$V/checks/math_check.json" --project "$P"      # 查完簽核
python3 "$SKILL/math_check.py" verify "$V/checks/math_check.json" --project "$P"     # 必須 RESULT PASS
```

- `init` 列出要查的格：`shots.json` 的 `note` 寫了 `math` 的格、用到元件庫的格，以及畫面文字裡有算式、數字運算、斜線分數或數學符號的格（沒用元件庫、手寫的數學格也抓得到）。有兩格以上這種格（或有 `math` 註記）時，整支片算數學片，只有數字的格（例如答案卡「一共 6 個」）也列進來；日期、單位這類一般數字不會讓片子變成數學片。它抓不到的鏡（例如只有圖形、沒有數字）自己補一筆，`verify` 只強制它自動找到的格。已經有紀錄時不覆蓋。B 模式（單一 `index.html`）和 `video-creation-automation` 的教學片找不到格，只給一筆空白範本：照 `SHOTS.md` 或頁面架構表，每個有數學的鏡各列一筆，`file` 填 `index.html`。
- `stamp` 拒絕還沒填完的紀錄，填完才記下每個檔案的內容指紋。之後改了字、數字或腳本，`verify` 會指出哪個檔在檢查後改過，重看那幾鏡、更新紀錄再 `stamp`。套色（`theme.py`）、`unify_frames.py`、字型瘦身與轉場注入只動樣式，不會讓指紋失效。
- `verify` 另外擋三種情況：有數學的格沒有紀錄、紀錄裡有 `fail` 或空白欄位、畫面文字裡出現英文三點。它不會替你算數學：`recomputed` 就是那份人工計算的證據。
- `verify` 通過時最後一行是給 `DELIVERY.md` 的句子，原樣抄進「已渲染並檢查」。高品質渲染後再跑一次 `verify`，確認最後一版沒有改過有數學的格。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MATH_VISUALS_MD_C01654035F

# code-animation-video/references/media-layers.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/media-layers.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/media-layers.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MEDIA_LAYERS_MD_9D7E52256A'
# 媒體層：照片當證據、生成圖帶氣氛、AI 影片帶情緒（A 模式）

動畫是主體，媒體層是輔助。圖片每支片 **3–5 張**，AI 影片 **2–4 段**就夠了；放太多會變成投影片，線稿講的原理反而被搶走。需要精確數字或受力方向的畫面，永遠交給線稿。

> 出處：`images.md` 取自上游圖片版（上游 `mathruffian-dot/claude-motion-explainer-images` 這個 repo）；`ai-video.md` 取自影片版（`-video`），兩者都是 MIT，這裡改寫後整合。本 skill 把生成圖接到 `image-generator`，把 AI 影片的生成器接到 `media-asset-kit` 的雲端 API 與 Apple Silicon 本機 H3（`h3_local.py`，64 GB 統一記憶體）、`local-ai-short-film` 的 Colab 版，或上游 `-video` 的 ComfyUI 參考 runner `h3_runner.py`。授權見 [third-party-licenses.md](third-party-licenses.md)。

## 三種素材，各有分工

| | 網路上的真實照片 | 生成的示意圖 | AI 生成影片（MiniMax H3） |
| :-- | :-- | :-- | :-- |
| 用途 | **證據**：「這真的存在／有人做過」 | **氣氛**：開場、收尾，或還不存在、拍不到的畫面 | **讓人相信、想看**：開場鉤子、一個拍不到但正好對上旁白的動作、收尾情緒 |
| 腳本 | `find_images.py search／get` | `image-generator`（三 Agent 原生）或 `codex_images.py` | `ai_video.py prompt／run／check` |
| 畫面處理 | `duotone`：轉成背景色與主色兩色，強調色留給重點 | `keep`：生成時就照主題配色，最多稍微壓暗 | 一律靜音，聲音只用旁白 |
| 擺法 | `card`：證據卡，旁邊附說明與來源 | `background`：滿版背景，透明度 0.4–0.5 | `card` 或 `background`（0.45–0.55） |
| 畫面標示 | 作者、授權、來源 | 「AI 生成示意圖」 | 「AI 生成影片（H3）」 |

不適合 AI 影片的：需要精確數字或受力方向的畫面、真實人物、真實品牌產品的外型。

**顏色本身就是證據時**（例如夕陽的紅橘色、光譜），照片用 `keep` 保留原色，不做雙色，並在 `DELIVERY.md` 寫理由。

## 授權規則（硬性）

- 照片只用**公有領域、CC0、CC BY、CC BY-SA**。`find_images.py` 只查 Wikimedia Commons，會自動擋掉 NC、ND 與其他授權，下載時把作者、授權、網址寫進 `assets/images/web/CREDITS.md`。
- 用了 CC BY-SA 的照片，就算裁過、套過色，授權仍然是 CC BY-SA：畫面上的出處和 `CREDITS.md` 兩邊都要標明。
- 品牌官方發的新聞照、宣傳圖、宣傳片與 logo 都不用，也不用沒有授權資訊的網路圖片（搜尋引擎找到的圖預設都不能用）。新聞畫面、YouTube 片段、圖庫影片幾乎都有版權，拍不到、找不到的畫面就用 AI 生成。
- 照片裡有路人、其他品牌的 logo 或浮水印：裁掉，或換一張。NASA 照片多半是公有領域，但還是要讓腳本確認那一張的授權。
- 生成的畫面不模仿真實產品的外型；主角是某品牌的產品時，生成「同類型但沒有品牌」的示意。
- MiniMax H3 的模型與輸出受 MiniMax H3 Community License 約束（含使用限制與排除地區），使用前讀過；雲端 API 按秒計費。

## 照片

```bash
python3 "$SKILL/find_images.py" search "<英文關鍵字>" --limit 8      # 每筆第一行是完整的 File: 標題，可直接貼給 get；加 --json 給程式讀
python3 "$SKILL/find_images.py" get "File:<檔名>" --name <短名> --project "$P" --width 1920
```

- 下載後**一定要親眼看一次**（路人、logo、浮水印、被切掉的部分）。
- 實測（2026-10-18）：搜「Moon phases lunar photograph public domain」找到 NASA 的盈凸月照片，公有領域，乾淨可直接用。

## 生成的示意圖

- 預設走 `image-generator`：Codex 用原生 image 工具，Claude 用它可用的圖像工具，AntiGravity 用它的原生圖像工具；把 PNG 存到 `assets/images/gen/<名稱>.png`。這條路線不會替你加限制，每個 prompt 都要自己寫上「不要 logo、不要文字」和 `theme.json` 的背景色、強調色（下面的 `codex_images.py` 才會自動加）。
- 圖片最後落到本機 Qwen（`media-asset-kit` 的 `qwenimage`）生成時，那張圖只能非商用：`ASSETS.md` 與 `DELIVERY.md` 在那張圖旁標「非商用」，片子要商用就換別的引擎重做。
- 要用 CLI 一次產好幾張時，寫 `gen_prompts.json`（範本 `assets/explainer/gen_prompts.example.json`），跑 `python3 "$SKILL/codex_images.py" --project "$P"`：它用本機已登入的 Codex CLI（`codex exec`，內建 image_gen，不需要 API key），每個 prompt 自動加上「不要品牌、logo、文字」與 `theme.json` 的背景色、強調色。先 `--dry-run` 看任務內容。在 Codex 以外的 Agent 這樣做會用到 Codex 額度，先告訴使用者。已經存在的圖會跳過。
- **畫風**：`gen_prompts.json` 的 `"_style"` 決定全片畫風（水墨、木刻、浮世繪……）；沒寫就是預設的寫實照片風，只有真的要照片感時才省略。個別一張要不同畫風，在那張寫 `"style"`。
- **同一個人物要長得一樣**：先產一張定裝圖（全身正面、側面、背面），之後每張改用物件寫法、在 `refs` 列出定裝圖的專案路徑（範例見 `gen_prompts.example.json` 的 `keeper-lamp`）。有參考圖的那幾張，會等其他圖產完再一張一張生成，所以參考圖可以是同一次產出的定裝圖；人物後來要變樣（換衣服、變老），另做一張定裝圖。參考圖必須在專案資料夾內，會連同 prompt 一起送到 Codex，私人照片要先取得同意。
- 構圖要留空白給文字（例如右邊三分之一或上半部留暗），寫在 prompt 裡。
- 拿到圖之後**一定要親眼看**：冒出文字、logo、畸形就刪掉那張重跑。

## AI 影片（MiniMax H3）

1. **第一格用生成的靜態圖**：先照上一節生成符合主題配色的圖，H3 再從這張圖開始動，影片的風格、配色才和片子一致；同一張圖可以生成好幾段不同動作。
2. **寫 spec**：`assets/videos/gen/specs/<名稱>.json`（範例 `assets/explainer/video-specs/`）。每段 4–15 秒（Mac 本機 4–12 秒），`first_frame` 是相對 spec 檔的路徑；主體寫「沒有品牌、沒有文字」；動作寫成一句清楚的事件，加上鏡頭運動與聲音描述。
3. **產生提示詞**（不花錢）：`python3 "$SKILL/ai_video.py" prompt --project "$P"`，在 `assets/videos/gen/<名稱>/prompt.txt` 寫出 H3 官方的六段格式。首幀圖還沒做也可以先跑（只警告），雲端估價也不需要首幀，所以可以先估價、等使用者同意再花生圖額度；真的生成（`--yes` 或自己的 runner）才一定要有首幀。
4. **生成**，依機器擇一：
   - **Apple Silicon Mac 本機**（64 GB 統一記憶體，`media_kit.py status` 顯示 `h3local` 已安裝）：`python3 "$SKILL/ai_video.py" run --project "$P" --runner h3local` 先印每段的預估時間，把要等多久告訴使用者，同意後加 `--yes` 重跑。它逐段呼叫 `media-asset-kit` 的 `h3_local.py`（`duration`→`--secs`、`size`→`--size`、`seed`→`--seed`、首幀→`--first-frame`、`prompt.txt`→`--prompt-file`；spec 寫 `"full14": true` 才跑 14 步），ComfyUI 只啟動一次、段與段之間不關、全部做完自動關；原本就開著的伺服器沿用，不會關掉它。不上傳、不花錢，代價是時間；每段都一定要有首幀，一次只跑一個 GPU 工作。`h3_local.py` 用 ComfyUI 的 SaveVideo 存檔，位元率比上游 `h3_shot.py` 低，當解說片的卡片或半透明背景夠用。參數照下面〈Mac 本機參數〉。
   - **雲端（沒有 GPU 也能用）**：`python3 "$SKILL/ai_video.py" run --project "$P" --runner minimax-cloud` 只估價（實測 5 秒 768P 約 US$0.40），把價格給使用者，同意後加 `--yes` 重跑；單段上限 `--max-usd`（預設 2）。它呼叫 `media-asset-kit` 的 `minimax_h3.py`（首幀模式；畫面有人開口時台詞由 H3 自己念，先告知並詢問，解說片的片段預設不讓人物說話），金鑰由使用者本人存，`key-check` 不扣款。第一次 `--yes` 之前 `TOOL_EVALUATION.md` 要已經通過。
   - **Colab**：照 `local-ai-short-film` 的 Colab 模式，把 `prompt.txt` 與首幀送去生成，結果存成 `assets/videos/gen/<名稱>/clip.mp4`。
   - **ComfyUI（本機或另一台電腦）**：有約 26 GB 以上 VRAM 的 NVIDIA 電腦，或租來的雲端 GPU。裝 ComfyUI 0.36 以上（內建 H3 節點），模型檔從 Hugging Face 的 `Comfy-Org/MiniMax-H3` 取得，放進 ComfyUI 的 `models/`：兩個 VAE、文字編碼器 `qwen3vl_32b_minimax_h3_nvfp4_awq`、主模型 `minimax_h3_ref2va_pruned_int8_convrot`，Lightning LoRA 可以不裝。專案裡的 `video_config.json` 從 `assets/explainer/video_config.example.json` 複製一份（`<skill>` 換成本 skill 的實際路徑），先跑 `python3 "$SKILL/h3_runner.py" --check [--comfy http://主機:8188]`，伺服器、節點、模型檔都在才 `ai_video.py run`。spec 加 `"draft": true` 改用官方 4 步 Lightning LoRA，上游 RTX 5090 實測快約 4 倍（5 秒 1344×768：76 秒對 20 步的 297 秒），先確認動作和時間點，定稿拿掉再跑一次。ComfyUI 在別台電腦時，首幀與提示詞會送過去，等於上傳。
   - **手動**：請使用者在 ComfyUI 用官方「MiniMax H3 Reference to Video」模板生成，把 `clip.mp4` 放回同一個位置。
   - **都沒有時**，選一個退路並寫進需求摘要：只給使用者 `prompt.txt` 和首幀，請他自己找地方生成；用同一張生成圖當 `background` 或 `card`（`media.json` 用 `image`），標「AI 生成示意圖」；或不放影片。

   `ai_video.py run` 的 runner 規格（自己寫 runner 時照這個）：`video_config.json` 的 `runner` 是一串指令，四個代號會被換掉——`{spec}`（spec JSON；`seed`、`size`、`duration`、`draft` 等欄位由 runner 自己讀）、`{out}`（這段影片的資料夾）、`{prompt}`（已組好的官方六段提示詞 `{out}/prompt.txt`）、`{first_frame}`（首幀的絕對路徑，沒有首幀時是空字串）。runner 只要把結果存成 `{out}/clip.mp4`（H.264；放進片子時會靜音），log 會寫到 `{out}/gen.log`。
5. **檢查**：`$PY "$SKILL/ai_video.py" check --project "$P"`，每段抽 8 格拼成 `check-1.png`，**每一張都要親眼看**：
   - 物體有沒有變形或改變形狀（當半透明背景通常可以接受，當主畫面就不行）
   - 有沒有多出零件、手腳，或零件憑空出現（實例：懸浮時被噴氣擋住的輪子，落地後才長出來）
   - 有沒有冒出文字、logo、浮水印（H3 偶爾在角落留下很淡的痕跡）
   - 動作的時間點能不能對上旁白；對不上就把卡片出現時間往前或往後推
   - 不合格就刪掉 `clip.mp4`，換一個 seed 重跑（雲端每次都會再收費，先問；Mac 本機要再等一次，先報時間）。

### Mac 本機參數

實測機器：Apple M5 Pro、64 GB 統一記憶體，DMAD 4 步。

| 用途 | spec 的 `size` | 做法 | 實測時間 |
| :-- | :-- | :-- | :-- |
| 影片卡（`card`；上游卡框 560×315） | `[672, 384]` | 直接用 | 3 秒約 3–4 分鐘（2026-11-27 經 `--runner h3local` 驗收：生成 170 秒，含啟動 ComfyUI 共 178 秒） |
| 滿版背景（`background`） | `[672, 384]` | 小尺寸生成，再 `media_kit.py upscale <clip.mp4> --out <clip_1080.mp4> --shot medium` 放大，`media.json` 的 `video` 指向放大後的檔案 | 3 秒約 4 分鐘，加放大 |
| 真的需要原生全尺寸 | `[1344, 768]` | 直接用 | 3 秒約 751 秒，約慢 3.5 倍 |

- 寬、高都要是 32 的倍數（560×315 不行，腳本會停下來）。
- 草稿用預設的 DMAD 4 步；定稿也維持 4 步，只有 4 步明顯做不好時才在 spec 加 `"full14": true`（2026-11-27 實測 672×384 三秒：4 步約 4 分鐘、14 步約 6 分鐘，約慢 1.4 倍）。同一個 seed 換了步數，出來是另一個畫面，不是同一個畫面變精細；定稿前要換步數，就把它當成新的一段重新檢查。
- 每段 4–12 秒最穩；超過 12 秒腳本會警告，拆成兩段 spec。

## 擺放：`media.json`

範本 `assets/explainer/media.example.json`。上半部是每張圖的處理方式，`placements` 是擺放：

```json
{
  "moon-gibbous": {"src": "assets/images/web/moon-gibbous.jpg", "crop": [340, 170, 940, 650], "size": [520, 416], "mode": "duotone"},
  "placements": [
    {"frame": "03-angle", "image": "moon-gibbous", "mode": "card", "box": [850, 190, 250, 200], "at": 1.9,
     "label": "真實的盈凸月", "credit": "Photo: NASA · Public domain · Wikimedia Commons"},
    {"frame": "06-limits", "video": "assets/videos/gen/v-landing/clip.mp4", "mode": "card",
     "box": [90, 90, 560, 315], "at": 1.7, "duration": 5.0, "out": 6.2, "label": "…", "credit": "AI 生成影片（H3）· 示意"}
  ]
}
```

1. 先看每一格「落定後」的 contact sheet，找**真的空著的區域**，記下 1920×1080 座標的 `box`（x、y、寬、高），不要蓋住線稿、標籤，也不要掉進字幕帶。
2. **證據卡**放在那一格的停留段（旁白講完重點、畫面靜止時），`at` 是格內秒數；下面空間不夠時加 `"label_side": "right"`。
3. **背景**：`after` 填該格背景圖層的 id，背景才會疊在網格上、內容下面；原本有同一個東西的線稿時，用 `"hide": ["<線稿 id>"]` 與 `"hide_at": 0` 藏起來。背景的來源字樣在右上角（`top: 72px`），不要蓋住頁碼。
4. **影片**：加 `duration`（在畫面上幾秒），必要時加 `out`（影片結束前把整張卡淡出：播完的 clip 會被隱藏，留下空框）。
5. 處理與放入：

```bash
python3 "$SKILL/treat_images.py" --project "$P"      # 裁切、套色 -> assets/images/treated/
python3 "$SKILL/theme.py" --project "$P"             # 套色會從原檔重做，所以媒體要在它之後放
python3 "$SKILL/place_media.py" --project "$P"       # 可重複執行，每次先拿掉上一次放的
hf lint . && hf check .   # hf 的定義見 explainer-workflow.md 開頭
```

- `place_media.py` 的圖說與來源用 `theme.json` 的字型（上游寫死 Hanken Grotesk＋Noto Sans TC，沒放 Noto 時中文會退回系統字型）。
- 字級：圖說預設 32 px、來源 28 px（投影標籤下限與 `hyperframes check` 的 28 px 下限；0.4.0 以前寫死 21／14 px，CC BY 署名在手機上讀不到）。單張用 `label_px`／`credit_px` 調，整支片在 `media.json` 寫 `"text": {"label_px": 32, "credit_px": 28}`。字變大後來源常會折成兩行；文字會掉進字幕帶時腳本會警告，把 `box` 往上移或改 `"label_side": "right"`。
- 圖說與來源也有字，`subset_fonts.py` 要在它們之後跑。
- `check` 可能對來源字樣報 `text_occluded`（info），把背景 clip 當成遮蓋；放大截圖確認看得到就好。

## 自己手寫影片元素時的規則（用 `place_media.py` 放的都已符合）

1. 每個 `<video>` 都給一個 **`id`**：少了它，算圖時找不到這支影片，只會留下一張定格畫面（lint 會報 `media_missing_id`）。
2. `<video>` 用 `class="clip"`、`muted`，加自己的 `data-start`／`data-duration`（格內秒數）；**不能放在另一個有計時的元素裡面**（lint：`video_nested_in_timed_element`），背景影片放在背景圖層的後面（同層）。
3. 什麼時候播、播到哪裡由 HyperFrames 控制，自己的 script 不呼叫 play、pause 或 seek；要淡入淡出或移動，就動包在外面、本身不計時的那層容器。
4. 影片比那一格短時，用 `out` 在影片結束前淡出整張卡。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MEDIA_LAYERS_MD_9D7E52256A

# code-animation-video/references/motion-design.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/motion-design.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/motion-design.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MOTION_DESIGN_MD_5CE9EFAB47'
# 品味規則（兩種模式共用）

HyperFrames 文件教你 API，這份管的是品味：緩動、節奏、停留、中文排版、配色、質感、轉場。下面的數字都來自實際上線的作品，請當預設值；要偏離可以，但要是刻意的。

> 出處：改編自 `mathruffian-dot/claude-motion-explainer` 的 `motion-design`（MIT），它又改編自 `whaleyxbt/claude-motion`（MIT，原版針對 Remotion）。標「上游新增」的是 mathruffian-dot 版加的，標「本 skill」的是這裡加的，其餘是原作的規則。授權全文見 [third-party-licenses.md](third-party-licenses.md)。

## 0. HyperFrames 硬規則

違反這些，畫面會在輸出時閃爍、錯位，或每次結果不同（上游新增，本 skill 補了實測過的幾條）：

- **排時間是 HTML 的事**：每個場景都是一個 `class="clip"` 的元素，靠 `data-start`、`data-duration` 與 `data-track-index` 三個屬性排上時間軸。根元素必須帶 `data-composition-id`，也必須寫明 `data-duration`。
- **動作交給 GSAP**：只建一條 `gsap.timeline({ paused: true })`，登記在 `window.__timelines["<composition-id>"]` 底下，這個鍵名要和 `data-composition-id` 一模一樣。所有動畫都接在這條時間軸上；單獨呼叫的 `gsap.to()` 在預覽裡會動，渲染出來卻停著不動。
- 每個重要的 tween 都給明確位置（第三個參數）。進場一律用 `fromTo()`，渲染器會跳著 seek，`from()` 可能讓元素消失。
- 會變動的屬性只限 `transform` 與 `opacity`，別去反覆改 `top/left/width/height`。
- 以下全部不准用：CSS 的 `transition` 和 `@keyframes`、時間函式 `Date.now()`、排程用的 `requestAnimationFrame` 與 `setTimeout`、沒給種子的 `Math.random()`，以及渲染進行中才去 fetch 的資源。需要隨機時，改用 starter 附的 `mulberry32` 這類帶種子的函式。
- 影音的播放、暫停與 seek，還有 clip 依時間出現或消失，都交給 data 屬性處理，不要寫 script 控制。影片需要移動時，移動的是包在外面的那一層。
- 本 skill：clip 的 `data-duration` 要算到退場動畫做完為止；只算到內容講完，退場做到一半就被隱藏。
- 本 skill：`tl.set(..., 0)` 在 seek 驅動的渲染裡不會生效（第 0 格不生效，之後的格也不會補）。初始狀態用建構時的 `gsap.set()` 或位置 0 的 `fromTo`；任何「在第 0 秒切換」的動作都往後挪到 0.05 秒以上。
- 本 skill：SVG 群組已經有 `transform` 時，不要直接對它做 `x`／`y` 補間（外層放靜態位移，內層才動）；縮放、旋轉的 `transformOrigin` 兩端都寫並加 `smoothOrigin: false`；class 裡不寫 `fill`／`opacity`（會蓋掉 SVG 屬性）。細節與實例見 [pitfalls.md](pitfalls.md)。
- 本 skill：要跟著時間連續變化的畫面（Canvas、軌道位置、月相形狀），寫成「時間或角度 → 畫面」的純函式，由時間軸上的代理物件 `onUpdate` 呼叫，建構時先呼叫一次讓第 0 格正確。

## 1. 時間集中在一個地方

- B 模式：每個節拍都是一個有名字的時間點（秒），集中寫在時間軸開頭的一個物件，例如 `const TL = { s1: { start: 0, title: 0.3, items: [1.2, 1.45, 1.7], exit: 3.6 } }`，GSAP 位置一律從 `TL` 取，不在場景裡寫死秒數。字幕的逐句時間由 `lyrics_timeline.py js` 寫進 starter 的 `timeline.js`（`window.CUE_TIMELINE`），兩者分開。
- A 模式：時間來自旁白。`voice_meta.py` 量出每個子句的秒數寫進 `audio_meta.json`，`apply_shots.py` 換算成每格的 Scene 時間；每格的程式把子句開始時間寫成常數陣列（例如 `const C = [0.0, 1.567, 2.948]`），揭示都從這裡取。
- 場景外框的 `data-start`／`data-duration` 必須和時間表一致；重新計時時先改時間表，再改這兩個屬性。
- 審查截圖的時間也從同一份時間表取，畫面、聲音和檢查才會一起動。

## 2. 緩動

原作的四條曲線，用 GSAP `CustomEase` 精確重建（要多載 `CustomEase.min.js` 並 `gsap.registerPlugin(CustomEase)`）：

- `enter`，參數 `0.16, 1, 0.3, 1`：所有「抵達」類的動作，例如進場、揭示；內建的 `expo.out` 跟它幾乎一樣。
- `exit`，參數 `0.6, 0, 0.9, 0.35`：退場，要離開得快、乾脆俐落；內建裡大約是 `power3.in`。
- `move`，參數 `0.65, 0, 0.35, 1`：在兩個狀態間移動，像翻面、停靠、變形；和內建的 `power2.inOut` 一模一樣。
- `land`，參數 `0.55, 0, 0.2, 1.12`：最後要「落定」的數值，像滑桿爬到某一格；內建曲線裡找不到夠像的。

`ease: "none"` 保留給持續不停的運動，例如旋轉、漂移、顆粒與秒針。某個動畫若要隨另一個數值變化（像文字隨滑桿走），就讓同一個 tween 去推一個代理物件，在 `onUpdate` 裡算出它的值，別再給它一個獨立的時鐘。

## 3. 彈性

GSAP 不做彈簧的物理模擬，以下是上游選的近似設定，渲染後要看審查截圖確認手感對不對：

- 一般進場要的預設落定感：`back.out(1.2)`，0.6 s。
- 大面板、倒轉這類厚重沉穩的動作：`power3.out`，0.8–1.0 s。
- 控制項跳到某一格，像旋鈕卡進刻度：`back.out(1.7)`，0.35 s。
- 標註、徽章、問號這種彈出來的東西：`back.out(2.2)`，0.45 s。
- 一支片只用一次的高潮，給它彈性重音：`elastic.out(1, 0.4)`，0.9 s。

實體物件適合用彈性；文字以及模擬鏡頭的移動，則用貝茲曲線。

## 4. 節奏

- **錯開（stagger）**：清單項目之間約 0.2–0.25 s，圓點約 0.06 s；英文以單字為單位約 0.09 s，中文逐字約 0.04–0.05 s、逐詞約 0.09 s（上游新增）。
- **文字揭示**靠遮罩完成，時長約 0.8 s：外層設 `overflow: hidden`，內層由 `yPercent: 135`、`rotation: 3` 回到 0（若從 100 起跳，旋轉會把一角帶出遮罩，中文字更明顯）。
- **退場約是進場的一半**（0.35–0.55 s 對 0.7–1.25 s），用 `exit` 曲線。A 模式只有最後一格可以有退場，其他格的退場就是格與格之間的轉場。
- **場景要重疊**：下一場在上一場完全離開前就開始畫入。硬切出空白，看起來像在「載入中」。
- **打字**每字元約 0.035 s，游標約 2.4 Hz 閃爍，用時間軸上的 `set` 排，不用計時器。
- **閱讀停留**：每個要讓人讀的狀態落定後都要停住。
  - 有旁白同時唸出來的字（A 模式的標籤、關鍵詞）：短句至少 1 s，中文每多 4 個字加約 0.25 s（上游新增），最後的結論句至少 2 s。
  - 只出現在畫面上、沒有人唸的說明字（B 模式常見）：至少「字數 × 0.3 秒 + 1 秒」（本 skill，國小高年級基準測試的經驗值）。
  - 歌詞跟著歌走，不套這兩條。
  - 拿不準的時候，停久一點、動少一點。
- **不要前面塞滿**（上游新增）：A 模式每一格的東西要等旁白唸到才出現，揭示分散在整格，特別是後半；只在第一秒全部擺上、之後不動，就是投影片。

## 5. 字體

- 一支片的字型越少越好。A 模式最後由 `theme.py` 把所有文字換成同一種（預設源石黑體粗體）；B 模式最多三種：展示用、內文、等寬。
- 字型檔收在專案的 `assets/fonts/`，透過 `@font-face` 載入，別指望系統字型；B 模式的 starter 若用 Google Fonts，渲染時要能連網，並確認 log（見 [pitfalls.md](pitfalls.md)）。
- 中文展示字（上游新增）：畫面寬 1920 時字級約 96–120 px；每行最多約 12 個字；字距介於 `0` 與 `0.02em` 之間，中文別用負字距；行高 `line-height: 1.15–1.25`。投影上課用的標籤至少 32 px。
- 每行一個重點：中文沒有真斜體，用強調色加粗來扛重點。
- 等寬標籤（英文）：大寫，`letter-spacing: 0.2–0.24em`，顏色調淡；觀眾一定要讀的東西就做大。
- 手機測試：在 360 px 寬時關鍵訊息仍要讀得清楚，用 contact sheet 檢查。

## 6. 配色

- 整支片用**三個顏色定調**（上游新增），像簡報版型：背景 `bg`、主色 `fg`（文字與線稿）、強調 `accent`，寫在 `theme.json`，A 模式用 `theme.py` 套用。B 模式在 starter 的 `:root` 變數裡定義同樣三色。
- 色票定義成 `:root` 的 CSS 變數，場景裡不要冒出新的色碼。
- 只有一個強調色，而且它有意義：答案、結論、關鍵數字、章節卡、改變的那個東西。什麼都是強調色，就等於沒有強調。
- 光暈跟著狀態變，而不是跟著時間變：光要能幫忙把故事說清楚。

## 7. 質感：畫面上永遠有點動靜

- 底片顆粒：疊一層 SVG `feTurbulence`，opacity 約 0.09，每隔兩格換一次 `seed`（在時間軸上用 `set` 安排，種子由幀號推算）。
- 暗角加點狀網格，每秒漂移幾 px。
- 草稿感的狀態可以加手繪線條的抖動（`feTurbulence` 搭配 `feDisplacementMap`），等品質提升時再淡出。
- 沒在做事的元素也要有呼吸感：走動的時鐘、閃爍的游標、慢慢的旋轉。不過 A 模式結尾「落定後停住」勝過一個做壞的動作，不必硬加漂移。

## 8. 連貫與轉場

- 寧可讓物件延續，也不要硬切。跨場景的物件放在根 composition，不要放在某個場景裡。
- 每個轉場都由畫面上的物件帶出來（例如上一鏡最後看到的東西變成下一鏡的起點）；不用制式擦除。
- 全畫面轉場（白光、翻紙、淡到單色）要在下一段第一句之前做完，轉場中的單色畫面不超過 0.3 秒（本 skill）。
- 用速度：拖影、擠壓從「這一格和上一格的數值差」推出來。
- 每支影片一個高潮時刻，一路鋪陳到它，不要太早用掉。

## 8.5 3D 格

接法見 [threejs-frames.md](threejs-frames.md)，這裡只講好不好看。

- 一個主角物件。往前推近一次，比繞著它轉好幾圈更能把注意力帶到重點；不要為了熱鬧而旋轉。
- 鏡頭在幾個固定鏡位之間移動，用慢進慢出的緩動，轉場約 1.2–2.4 秒、落在旁白子句上；停住時只容許約 4° 以內的輕微漂移。
- 讓觀眾看著「同一個東西」變形（地圖隆起成山、山壓回地圖、展開圖摺起來），比切換兩張圖更容易理解兩者的關係。
- 光源用暖色主光加冷色輪廓光，再補一盞半球光；不要全白平光。
- 有誇大比例就在畫面上註明（「示意・高度放大 N 倍」）。
- 標籤跟著它指的東西移動，轉到背面就收起來；字級規則和 2D 相同。

## 9. 反模式

- 全部元素一起淡入，或者每個動作都是同一個時長。
- 有起點和終點的動作卻用了線性緩動。
- 該讀字的時候，字還在動。
- 同一格裡出現兩個以上的焦點。
- 不是刻意裁切，內容卻離畫面邊緣不足約 60 px，或落進字幕帶（A：底部 17%；B：starter 的字幕安全區）。
- 第 0 格空白或全黑：在社群平台靜音自動播放時，第一格就是縮圖。
- 把整句旁白原封不動印在畫面上（A 模式已經有字幕軌）。
- 用 script 控制影音或 clip 的顯示、用 CSS 動畫、用沒有種子的隨機。

## 10. 聲音

音效是點綴，不是逐字配音（本 skill 2026-11-29 依 `whaleyxbt/claude-motion` 的 `sound-design` 以自己的話整理；A 模式的時機另由 `sfx_timing.py` 檢查）。

**音效從哪裡來**（都在本機、免費、不上傳；依序選）：

1. `scripts/sfx_synth.py`：程式當場合成，同樣的指令永遠產生同一個檔。介面點擊（`click`）、按鍵（`key`，一串打字用 cue sheet 的 `typing`）、彈出（`pop`）、短提示音（`blip`）、和弦鈴聲（`chime`）、轉場呼嘯（`whoosh`）、漸強（`riser`）與高潮撞擊（`impact`）都先用它。`sfx_synth.py list` 看每個音效的參數；`one <名稱> 參數=值 --out x.wav` 做一個；整支片的音效寫成 JSON cue sheet 用 `cues` 一次合成並把響度拉到 −14 LUFS，它印出的 `check_render_beats=` 直接交給 `check_render.py --beats`。有音高的音效（`blip`、`pop`、`chime`）頻率從片子的調裡挑。
2. `media-asset-kit` 的 `media_kit.py sfx`：真實世界錄下來的聲音（關門、腳步、人群、雨聲），合成做不像的才用它。
3. 配樂鋪底照舊：MiniMax Music 3 優先，不能用時 `synth_score.py`（見 production-workflow.md〈沒有任何音訊〉）。合成引擎也有 `pad`，只適合幾秒的和弦墊底，不當整支片的配樂。

用法規則：

- 不是每個動作都要有聲音。持續不停的運動（漂移、顆粒、旋轉）保持無聲；有聲音的是「落定」「彈出」「卡進刻度」「轉場」這類有起點的事件。
- 一支片只用一次撞擊聲，配在唯一的高潮轉場上；漸強（riser）也最多一次，結尾剛好收在撞擊那一格，不要提早或拖過去。
- 有音高的聲音（提示音、和弦、配樂）全片同一個調；一串連續彈出的音可以一個比一個高，在答案出現時回到主音。用 `synth_score.py --key` 定了調，挑音效時就挑同調或無音高的。
- 聲像跟著畫面位置：左邊彈出的東西聲音偏左，一排由左到右出現的項目，聲音也由左掃到右。
- 層級：高潮那一下最響，一般點綴音明顯小一截，鋪底的配樂再小很多，並在高潮轉場時再往下壓。數字不必照抄，關鍵是三層分得出來，`waveform.png` 上高潮那根尖峰要最高。
- 片子大多是短促音效夾著空白時，整體響度很難拉到目標而不破音；這時加一層持續的鋪底（配樂或較長的尾音），不要靠硬推音量。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MOTION_DESIGN_MD_5CE9EFAB47

# code-animation-video/references/music-video-mode.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/music-video-mode.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/music-video-mode.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MUSIC_VIDEO_MODE_MD_2635017274'
# 歌詞 MV 與旁白模式

使用者給了歌曲加歌詞，或旁白錄音加稿子時，照這份做。核心原則只有一條：**文字來自使用者的原稿，時間來自聲音**。聽寫結果只用來對時間，它的字永遠不上畫面。

## 0. 還沒有歌：用 Suno 做

使用者想做有人聲、有歌詞的 MV，手上卻沒有歌時，先問有沒有 Suno。選路的主版本是 `media-asset-kit` 的 `references/song-vocals.md`，這裡只寫歌詞 MV 需要的部分：

- **Agent 先準備**：依主題寫好歌詞，用方括號標段落（`[主歌]`、`[副歌]`、`[橋段]`），每一行是畫面上的一個字幕單位；再附一段英文曲風描述（樂器、速度、情緒、人聲性別與語言，1000 字元以內）。歌詞寫好先給使用者看過。
- **有 Suno、有 Kie.ai key**（`kie_suno.py key-check` 回 `KEY_OK`）：用 Kie.ai 送出，先報點數、拿到同意才加 `--yes`，一次生 2 版。
- **有付費 Suno 方案、沒有 Kie.ai key**（免費方案不能下載，等於沒有 Suno）：Agent 用瀏覽器代操作 Suno 網頁的自訂（Custom）模式，貼上歌詞、曲風與歌名，按生成前確認一次；使用者要先登入，碰到登入頁或驗證碼就停下來請使用者處理。瀏覽器工具用不了時，改成使用者自己貼上生成後交回。使用者只想描述主題、讓 Suno 自己寫詞時，用簡易模式，完成後把 Suno 寫的歌詞整段抄回來。
- **交出兩個檔案**：選定的 MP3，以及和實際唱出來一致的歌詞文字檔（UTF-8，保留段落標記）。一次生成多個版本時，讓使用者聽過挑一個。
- **界線**：Kie.ai 是第三方轉接，不是 Suno 官方 API；不接其他轉接服務。公開或營利使用前，請使用者確認自己的 Suno 方案與 Kie.ai 條款能不能商用。
- **沒有 Suno，或使用者明講不用 Suno**：不要自己換別的服務。先問這首歌會不會用在營利作品，再照 `song-vocals.md` 選路：不營利用 YuE2（CC BY-NC 4.0），要營利或分不清用 ACE-Step 1.5 XL（MIT）。哪台電腦跑得了以 `song-vocals.md`〈在哪裡跑〉為準：NVIDIA 電腦用 `local-ai-short-film` 上游 runtime；Apple Silicon Mac 統一記憶體 32GB 以上可用 `media_kit.py song --engine yue2`（不營利）或 `--engine acestep`（營利）在本機跑。兩個都跑不了就停下來，告訴使用者只剩 Suno。上面寫好的歌詞可以直接沿用，曲風描述照 `song-vocals.md` 步驟 1 重排。
- 2026-11-27 用 ACE-Step（照上游 `ace_song.py`＋`pick_song.py` 的流程）生的 45 秒歌實測第 1 節的對時：Groq 對上 7 句、本機補 1 句，8 句全對上、`check` 0 錯；YuE2 與 ACE-Step 的歌在這一步沒有差別。
- 拿到檔案後，就是一般的「使用者提供的歌曲」：在 `TOOL_EVALUATION.md` 的 `asset-user-provided` 記交回的檔案，`audio-song-generation` 記這首歌怎麼來的（Suno 經 Kie.ai 或網頁，或 YuE2／ACE-Step 與授權），接著照下面第 1 節處理。

## 1. 原稿與音檔

- 原稿直接用使用者給的檔案，不另存、不改段落標記。方括號那一行是段落標記，中文或英文都可以（`[副歌]`、`[Chorus]`、`[Pre-Chorus]`、`[Final Chorus]`）。`lyrics_timeline.py` 會自動判斷段落種類（`section_kind`）。
- 其他每一行就是畫面上的一個字幕單位。一句太長時只能拆成兩行，不改字；標點、空白、英文大小寫都照抄。
- 聽不清楚的字不猜，以原稿為準；原稿本身有疑問就列進交付說明的「待確認」，不自己改。
- 歌裡重複唱、但原稿只寫一次的句子（例如尾奏把最後兩句再唱一遍），不補字幕。把它列進「待確認」，畫面可以用動作呼應。
- 音檔複製成 `project/audio/track.<原副檔名>`，位元組不變（只改檔名，避開中文檔名在各工具間的編碼問題）。不轉檔、不改速、不移調、不剪前奏或結尾。

## 2. 聽寫：主要結果＋第二意見＋補洞

唱歌的聽寫一定會漏，而且漏法很固定：

- Groq 可能對整段前奏與主歌只回一句幻覺（例如「曲名字幕。」「音樂」），但不會報錯，所以共用路線不會自動改用本機。
- 本機 faster-whisper 用預設設定時，同一段聽兩次會得到不同結果，開著 VAD 還會在第一段後把歌聲濾掉。`stt_words.py` 已經固定成 temperature 0、關 VAD、切 12 秒小段，並自動丟掉重複詞與「字幕」「作詞」這類幻覺段（列在 JSON 的 `dropped`）。

固定的做法：

```bash
SKILL="{{SYNC_ROOT}}/skills/code-animation-video/scripts"
A="$V/project/audio/track.mp3"; L="$V/00_Source_Media/<歌詞>.txt"
LT="python-tools-python"   # 有 OpenCC；沒有這個 runtime 時改用裝了 opencc 的 Python

# 1. 主要結果：共用正式路線（Groq 優先，失敗或沒有上傳同意時改本機）
python3 "{{SYNC_ROOT}}/skills/video-processing-automation/scripts/transcribe_preferred.py" \
  "$A" --out "$V/planning/stt.srt" --language zh --traditional

# 2. 第二意見：本機整首（3 分鐘的歌在 M2 約 7 分鐘；不要和渲染同時跑）
audio-to-md-python "$SKILL/stt_words.py" "$A" --out "$V/planning/stt.local-full.json"

# 3. 對時間
$LT "$SKILL/lyrics_timeline.py" init "$L" --audio "$A" --out "$V/planning/timeline.json"
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json" \
  --stt "$V/planning/stt.groq.json" --stt "$V/planning/stt.local-full.json"
```

- Groq 成功時第一個 `--stt` 用 `stt.groq.json`（有逐字時間）；Groq 沒跑成時改用 `stt.srt`。實際用了哪個引擎看 `engine_used=`，寫進 `DELIVERY.md`。
- **`lyrics_timeline.py` 一律用 `python-tools-python` 執行**。本機聽寫是簡體，沒有 OpenCC 就幾乎對不上；`align` 遇到這種情況會印出警告。
- `audio-to-md-python` 是共用的本機聽寫 runtime（LazyPack Item 33）。沒有它時，用任何裝了 faster-whisper 的 Python 執行；兩者都沒有時跳過第 2 步，並在交付說明寫明只有一個引擎。
- `align` 對每個聽寫檔各對一次，再整體挑出「時間一路往前、總信心最高」的組合。所以就算某個檔案整段亂掉，或副歌重複造成配錯，也不會把其他句子擠掉。輸出的 `cues_from` 會說每個檔案貢獻幾句。

還有 `needs_review` 時，用 `gaps` 找出時段，對短時段加上歌詞提示補聽（短時段只要幾十秒）：

```bash
$LT "$SKILL/lyrics_timeline.py" gaps "$V/planning/timeline.json"
audio-to-md-python "$SKILL/stt_words.py" "$A" --start 0 --end 31 --prompt-file "$L" \
  --out "$V/planning/stt.local-0-31.json"           # 照 gaps 印出的時段，一段一個檔
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json" \
  --stt "$V/planning/stt.groq.json" --stt "$V/planning/stt.local-full.json" --stt "$V/planning/stt.local-0-31.json"
```

- 提示詞只用在短時段：整首加提示詞要兩倍時間，效果只多 1 句。補聽的檔案只會提供它時段內的結果。
- 實測（193 秒的歌、43 句）：只用 Groq 對上 34 句，前奏後的 6 句全部對不到；加上本機整首 39 句；再加前奏補聽 40 句，其中 5 句信心偏低，另有 3 句只能估計，全部列在 `needs_review`。補聽有時也只回幻覺，那種檔案貢獻 0 句，其他句子不受影響（用同一組會造成配錯的檔案重跑驗證過）。
- 每一種聽寫都失敗的段落（例如前奏後整段主歌都聽不出來），只能估計時間：找出人聲進來的時間點，再參考同一首歌其他段落的句距推算，每一句都用 `set --estimated` 標記，並在交付說明寫明「這幾句是估計，未經聽寫比對」。

## 3. 修正與檢查

```bash
$LT "$SKILL/lyrics_timeline.py" set "$V/planning/timeline.json" 7 --start 48.2              # 只改開始
$LT "$SKILL/lyrics_timeline.py" set "$V/planning/timeline.json" 9 --start 52.0 --end 55.4 --estimated
$LT "$SKILL/lyrics_timeline.py" align "$V/planning/timeline.json"                          # 重排相鄰句
$LT "$SKILL/lyrics_timeline.py" check "$V/planning/timeline.json" --audio "$A"
```

- 有聽寫逐字時間當依據時才用 `set`，修過的句子標成 `manual`。`set` 改了開始時間時，會自動把前一句的結束時間截短，避免重疊；新的結束時間超過下一句開始時會停下，請先調整下一句。時間是推算出來的（例如依前後句估計），一定加 `--estimated`：時間會保留，但仍算 `needs-review`，不會假裝成已確認。
- `set` 之後跑一次不帶 `--stt` 的 `align`：它沿用上次的聽寫檔，重新排好相鄰的未定時句子，`manual` 與 `estimated` 都不會被蓋掉。
- `check` 會擋下：文字跟原稿不同、句數不同、時間重疊、超出音檔長度、放不進兩行。`sync_status=verified` 才可以說「逐句對拍」；`needs-review` 時要在 `DELIVERY.md` 列出句號與原因。
- 沒有任何聽寫可用時，整份時間表都是估計，交付時要明說「未完成音畫同步驗證」。

## 4. 輸出給畫面與字幕

```bash
$LT "$SKILL/lyrics_timeline.py" js  "$V/planning/timeline.json" --out "$V/project/timeline.js"
$LT "$SKILL/lyrics_timeline.py" srt "$V/planning/timeline.json" --out "$V/01_Final_Output/<影片名>.srt"
```

- 畫面上的字幕與 SRT 都來自同一份 `timeline.json`，所以兩者一定一致。改時間只改 JSON，再重新輸出兩個檔。
- `--max-width` 是每行最多幾個全形字（預設 16，配 60px 字級、1920 寬剛好）。改字級時一起調整，`check` 與輸出要用同一個值。

## 5. 畫面怎麼跟著歌走

- 段落：`lyrics_timeline.py sections timeline.json` 列出每段的種類與起訖時間，逐鏡表的段落欄照填。副歌通常更亮、動作更大；間奏用純畫面推進，不放字。
- **轉場要在段落第一句之前做完**。副歌第一句出現的那一格，畫面必須已經是新場景；白光、翻紙這種全畫面轉場最晚在第一句前 0.5 秒結束。實測：三段副歌的第一句全都落在一張空白紙上，`check_render.py` 會以「近乎空白」警告抓出來。
- 拍點：`audio_probe.json` 的 `tempo.beat_times` 是估計值（常差一倍或一半），只拿來對齊轉場或強調動作。
- 強拍與 drop：`tempo.downbeat_times` 是推測的每小節第一拍（假設四拍一小節，綜合三條線索：每拍平均的低頻大鼓能量、第 2、4 拍的小鼓與鈸能量、換段時整體能量往上跳落在哪一拍），換段、換鏡的候選點；`tempo.drop_s` 是能量比前四小節明顯拉高、而且撐住兩小節的那一小節開頭，是整支片唯一高潮轉場的候選點。兩者都要**先聽過、確認後再放**：在 `drop_s` 與前後各兩拍聽一次，確認那一下就是「一」。整首都一樣響時 `drop_s` 是 `null`，就照副歌開頭排。
- 看 `tempo.downbeat_confidence`（`downbeat_cue` 寫出靠哪條線索判斷）：
  - `high`：大鼓或小鼓的重音分得出第一拍，或兩次以上換段都落在同一拍。仍照上一條試聽確認。
  - `medium`：鼓型每半小節重複（大鼓 1、3 拍＋小鼓 2、4 拍）或每拍都有大鼓，只靠一次能量上升（通常就是 drop 本身）決定第一拍。drop 等於自己證明自己，可能整排偏兩拍；一定要聽，或對照歌詞 STT 時間戳（一句歌詞通常從小節第一拍附近開始）。
  - `low`：線索分不出來（例如每拍同樣的大鼓、整首一樣響）或互相矛盾，`note` 開頭會有 `WARNING`，指令列也會在 stderr 警告。這時不要直接用 `downbeat_times`／`drop_s` 切畫面：用耳朵找出第一拍與 drop 的實際秒數，手寫進 `check_render.py --beats`，或退回只對齊 `beat_times`（每一拍都可以切）。審查時用 `check_render.py --beats "$(audio_probe.py <歌> --print-beats downbeats+drop)"`，在 `waveform.png` 上看大鼓與畫面切點是否對齊。
- 字幕出現在人聲之前約 0.15 秒（`align` 已處理）；下一句很近時會一直留到下一句出現，避免閃爍。
- 音效：使用者說「必要時才加」時，預設不加，並在交付說明寫一句理由。

## 6. MV 的抽查重點

```bash
CH=$($LT "$SKILL/lyrics_timeline.py" sections "$V/planning/timeline.json" --kind chorus --times)
python3 "$SKILL/check_render.py" "$V/01_Final_Output/<影片名>.mp4" --audio "$A" \
  --transitions <SHOTS.md 的轉場時間> --times "$CH" --out-dir "$V/checks/final"
```

另外要看：

- 前奏結束、第一句出現的那一格。
- 每段副歌開頭：畫面是否已經換好場景、亮度與動作是否真的提高、字幕是否正確。
- 間奏：畫面是否還在動（`static_intervals` 不應出現在間奏）。
- 最後一句與片尾：聲音是否完整收尾（`check_render.py --audio` 不能報音訊截斷）。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_MUSIC_VIDEO_MODE_MD_2635017274

# code-animation-video/references/narration.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/narration.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/narration.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_NARRATION_MD_DB05BD5B9C'
# 旁白：路線、試聽、唸錯字（A 模式）

> 出處：取代上游的 `tts-setup.md`。上游預設直接呼叫 edge-tts，進階用本機 NVIDIA 跑 Breeze TTS 2；這裡一律走全域共用的 `voice-reply` 路線（三個 Agent 同一條）。唸錯字的修法改編自上游 `fix_voice.py` 與 lessons 第 30–32 條（MIT）。

## 路線（全域 TTS 規則）

各情況的引擎順序都以 `knowledge/聲音生成路由.md` 為準，這裡只列怎麼叫。

| 情況 | 指令 | 走哪條路線 |
| :-- | :-- | :-- |
| 女聲／男聲旁白 | `narrate_lines.py --voice-gender female`（或 `male`；自動帶 `--use narration`） | 旁白 |
| 機密、不能上傳的文字 | 再加 `--engine say` | 只用本機聲音，不上傳 |
| 使用者自己的克隆聲音（本人同意） | `--breeze-profile <名稱>`（機密文字再加 `--engine say`，跳過 Breeze Blue） | 克隆 |
| 想從 Edge 開始（不用 Breeze、ElevenLabs 額度） | `--engine edge` | 旁白，從 Edge 起跑 |
| 要和上游預設的聲音一樣 | `--voice-gender female --engine edge`（等於 `voice-reply --engine edge --voice-gender female`，Edge `zh-TW-HsiaoChenNeural`） | 旁白，從 Edge 起跑 |

- **性別一定要先問**，未知就不合成。
- **開工時一併問會不會營利**：各引擎的商用條件不同（例如 Edge 要看微軟的服務條款），交付說明照 `engines.json` 寫出實際用的引擎與它的商用條件；查不到條款就寫「查不到」，不寫成可以商用。
- 上游的預設聲音是 edge-tts 的 HsiaoChen 女聲；全域旁白路線的第一順位不是 Edge，不加 `--engine edge` 出來的會是別的聲音。使用者要「和原版一樣的聲音」時才用上表那一列。
- 每一句都寫成 `assets/voice/raw/NN.wav`（24 kHz 單聲道），實際引擎與 fallback 原因記在 `engines.json`，交付說明要照實寫。
- **全片只用一個聲音**：中途 ElevenLabs 額度用完、某一句改成 Edge，旁白就會在格與格之間換人。腳本看到混用會警告，整組刪掉、用固定的 `--engine` 重產。
- 落到本機聲音時腳本會警告（雲端引擎失敗；`say` 的音質又更差）；先查原因（見下）再決定要不要交付。
- 批次產生不出聲（`voice-reply --out` 只存檔）；要邊產邊聽加 `--play`，每句寫好後用 `afplay` 播一次。

## 實測到的問題（2026-10-18 起）

- **Edge 回 403**：`voice-reply` 自己的 Python 環境裡 edge-tts 是 7.2.8，微軟端已不接受，整組落到 `say`。同一台電腦 python-tools 的 7.3.1 正常。重跑 voice-reply 的安裝器（`install_voice_reply.sh`，會升到最新版）後恢復；voice-reply 的失敗原因現在會附 `edge-tts=<版本>` 與升級指令。
- **ElevenLabs 免費方案不能用 Anna Su（2026-10-23 驗收）**：API 回 402 `paid_plan_required`，免費方案不能透過 API 使用 library voice；字元額度完全沒用（0／10000）也一樣被拒，女聲整組落到 Edge HsiaoChen。voice-reply 0.3.1 起，`engines.json` 的 fallback 原因會寫成完整的 `elevenlabs-failed:402:paid_plan_required:<說明>`，`DELIVERY.md` 照實抄這個原因即可。（以上是 2026-10-23 的紀錄。）現在 voice-reply 走到 ElevenLabs 會先以 exit 3 停下讓使用者選；要單獨試 API，跑 `voice-reply --engine elevenlabs --elevenlabs api-default --voice-gender female --no-fallback "測試一句"`，失敗印出原因並以 exit 1 結束（成功會真的合成、扣幾個字的額度）。
- **男聲路線的 `say` 備援曾是女聲**：已在 voice-reply 修正。試聽後選定 Apple 神經語音（男 Chenghan、女 Shufen），Eloquence 的聲音不用；`say` 叫不到神經語音，voice-reply 改用 `osascript` 合成。要強制用某個 `say` 聲音才加 `--say-voice`。

## 寫稿與試聽

- 數字寫成國字（「零點八一秒」「一千七百公斤」），兩種引擎都比較不會唸錯；畫面上的數字照常寫阿拉伯數字。
- 英文專有名詞、破音字一定要聽一次。
- 破音字在開工前就知道會唸錯時（例如某個聲音把「凸」唸成一聲），配音輸入改用同音同調的字，字幕和畫面保留原字；整個詞容易被聽成別的詞時，改寫句子避開它。用音高判斷聲調時，單字的時間窗可能切到前一個字，比較整段音高曲線或幾個候選的唸法比較可靠。
- 先產前一兩句（`--only 1 2`）。協作模式請使用者試聽，口音和情緒由人耳決定，不拿 ASR 或相似度分數代替；不滿意就換聲音或改語速（`--rate=-5%`、`--pitch=-2Hz`；`--rate` 只有 Edge-TTS 會用，旁白維持在 `-15%` 到 `+15%`，也就是 0.85–1.15 倍，超出就改稿重產，規則見 `voice-reply`〈Speaking rate〉），刪掉舊 WAV 重產。自主模式不等試聽，但交付說明寫「旁白未經人耳試聽」（上游開工前一定先請人試聽；Arry 2026-11-28 確認維持）。

## 響度

成片目標約 −14 LUFS、true peak ≤ −1 dBFS，用 `check_render.py --loudness` 量。偏小時 `voice_meta.py --gain-db <差值>` 對每一句加同樣增益再過 limiter，句與句的相對音量不變。實測：第一次 −19.9 LUFS，加 5.9 dB 後 −14.1 LUFS、true peak −1.2 dBFS。

## 整支片做完才發現唸錯字

不要整句重錄：那一格的動畫時間會全部跑掉。

1. 同一個聲音、同一句話產生 4–6 個候選，可以換說法或拼法（例如 `Road-ster`、同音同調的字），字幕仍用原文。放到 `assets/voice/fix/cand/NN_X.wav`（NN 是句號，X 是 A、B、C…）。用 `voice-reply --voice-gender <同一個> --engine <同一個> --out <檔名>.wav "<句子>"` 產生。
2. 試聽檔：

   ```bash
   python3 "$SKILL/fix_voice.py" --project "$P" audition --line N --clauses <那個詞所在的子句序號>
   ```

   它把每個候選的關鍵片段串成 `assets/voice/fix/audition_lineNN.wav`，第 n 個候選前面嗶 n 聲（終端機會印出對照）。請使用者用耳朵選。
3. 套用：`python3 "$SKILL/fix_voice.py" --project "$P" apply --line N --take NN_X`。它把選中的整句**等比伸縮回原本的長度**（通常只差 ±5%，聽不出來），音量對齊原句，重算那一句的字幕時間，原檔備份成 `assets/voice/fix/NN.before-fix.wav`。每一格的長度不變。
4. 接著 `explainer_build.py build`（字幕 → 組裝 → `theme.py` → 轉場 → `place_media.py`）→ `subset_fonts.py` → 重新輸出（[explainer-workflow.md](explainer-workflow.md) §11）。
5. 套用之後跑 `python3 "$SKILL/voice_check.py" --project "$P"`（共用 STT：Groq 優先，失敗改本機 faster-whisper；機密加 `--local-only`），它**不帶提示詞**把每一句聽寫一次、和原稿比對有沒有漏字或重複；伸縮回原長度時字可能被吃掉。自主模式沒有人聽，這一步就是驗收；有人在時再請人聽一次。

- **重錄的句子整句對時間，別再依停頓切成子句**：新錄音的停頓落點和舊的不同，照舊切點切會切在字的中間，聽起來會少字或多唸一次（上游實測過）。
- ASR 只能篩掉明顯錯的；聲調對不對，ASR 聽不出來，要人耳。
- 修過句子之後**不要再跑 `voice_meta.py`**：它會從 `raw/` 重做，把修好的句子蓋回原錄音。需要調響度時，先調好再修句。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_NARRATION_MD_DB05BD5B9C

# code-animation-video/references/pitfalls.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/pitfalls.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/pitfalls.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E'
# 踩坑紀錄

每一條都是實際遇到過，或在 HyperFrames 原始碼與說明裡查證過的，附上處理方式。B 模式最後驗證：HyperFrames 0.8.143，Apple M2、8GB；A 模式與本頁新增條目：HyperFrames 0.8.169，2026-10-18。〈隱私與全域設定〉與「只算一段」兩條依 2026-11-28 讀過的上游原始碼更新（未重新渲染）；2026-11-29 A 模式改走共用 `hyperframes` 現行做法時，用 HyperFrames 0.9.104 重新實跑了 snapshot、check 與 draft 渲染。A 模式特有的坑另見 [explainer-lessons.md](explainer-lessons.md)。

## 隱私與全域設定

- **`hyperframes snapshot` 的 Gemini 畫面分析**：舊版只要設了 `GEMINI_API_KEY` 就預設把畫面送去 Gemini 分析，很多人的電腦都設了這個金鑰。上游 2026-10-26 起改成明確加 `--describe` 才送；0.9.104 的原始碼裡 `--describe false` 也算關閉（2026-11-29 讀過）。新舊版混在不同電腦上，所以 `snapshot` 一律經 `hf_cli.py` 跑：它清空金鑰，`--describe` 只放行一字不差的 `false`（`False`、重複兩次、帶問題文字都拒絕），兩種版本都不會上傳；單格與放大用 `preview_frames.py`（同樣清空金鑰並帶 `--describe false`）。
- **專案的 `.env` 會把刪掉的金鑰補回來**：上游每個指令開始前都會讀工作資料夾的 `.env`（`loadProjectDotEnv`），只要環境裡沒有那個金鑰就填進去；除了 `capture` 沒有關掉的開關。只刪環境變數擋不住，2026-11-29 用 0.9.104 的模組實測：刪掉時 `.env` 的 `GEMINI_API_KEY` 被載入，設成空字串時不會。`hf_cli.py`、`preview_frames.py`、`make_pilot.py` 因此把 CLI 會讀的每個服務金鑰（含 OpenRouter 與 Vertex，畫面辨識優先用它們）都設成空字串；`hf_cli.py` 看到工作資料夾或專案資料夾有 `.env` 就停下。
- **只擋第一個字擋不住**：上游把第一個不是 `-` 開頭的字當子指令、重複的旗標變成清單、`--no-x` 把布林關掉、一個資料夾名稱會變成 `open <資料夾>`，launcher 還接受 `--script` 跑任意 Node 腳本。舊版 `hf_cli.py` 只看 `args[0]`，`--json cloud render`、`-x tts`、`--describe false --describe 問題` 都穿過去了（2026-11-29 審查重現）；現在改成允許清單，照上游的規則逐字判斷。`check`、`lint`、`render` 沒有這個行為。
- **`hyperframes init`、`update` 與 `skills update` 會改到全域 skills**：`init` 沒有跳過時，會把缺的核心 skills 裝進全域 skills 位置（舊版連已裝的也更新，現在只補缺的；`--skip-skills` 現在也有效）；`hyperframes update` 升級 CLI 後順便更新所有已裝的 HyperFrames skills，`skills update` 更新核心組與所有已裝的 HyperFrames skills，兩者都會移除上游不再發布的。原始碼列出 70 多種 Agent 的全域 skills 位置，包括 Claude、Codex、AntiGravity。在三個 Agent 共用同一份 skills 主版本的環境，這會把改過的 `hyperframes` 系列 skill 蓋回上游原版，Codex 清單也會多出約 20 筆而截斷描述。任何 HyperFrames 指令都帶 `HYPERFRAMES_SKIP_SKILLS=1`（共用 loader 已全域設定；實測加了之後 `init` 不碰 skills 目錄；上游原始碼裡 `update` 與 `skills update` 看到它也會跳過 skills），永遠不跑 `update` 與 `skills update`。B 模式開專案複製 `assets/starter/`；A 模式用 `explainer_build.py new`。上游已退役 A 模式原本依靠的工作流 skills，沒有要另外抓的官方副本。
- **`init` 產生的 `AGENTS.md`／`CLAUDE.md` 叫 Agent 跑 `skills update`**：`explainer_build.py new` 會換成指向本 skill 的短說明；自己跑 `init` 時也要換掉。
- **遙測**：HyperFrames 預設送匿名渲染統計；本 skill 的指令一律加 `HYPERFRAMES_NO_TELEMETRY=1`（共用 loader 也已全域設定）。
- **在專案資料夾跑 `npx hyperframes` 會被專案換掉 CLI**：npm 從目前資料夾讀 `package.json`、`node_modules`、`.npmrc`，收到的專案或上層資料夾可以藉此指定別的 CLI 版本或 registry。本 skill 的腳本（`explainer_build.py`、`make_pilot.py`、`preview_frames.py`）與文件裡的 `hf` 一律經 `scripts/hf_cli.py` 走共用 launcher `hyperframes/scripts/plugin-cli.mjs`，它從家目錄啟動 npm、再進專案（`hf` 的定義見 explainer-workflow.md 開頭）。

## 渲染

- **試片檔不能留在專案裡**：`pilot.html` 放在 `index.html` 旁邊時，`lint` 會報 `multiple_root_compositions`，渲染時也可能重複播放音訊。`make_pilot.py` 會產生、渲染，然後一定刪掉它。
- **只算一段**：舊版 `render` 沒有時間範圍參數，所以 `make_pilot.py` 把 root `data-duration` 改短再算試片。上游後來加了 `--start`／`--end`（從片中某秒算到某秒，聲音跟著切）；`make_pilot.py` 還沒改用，改之前要先實際渲染比對（2026-11-28 未驗證）。
- **Chrome 啟動逾時**：`render` 回報「Chrome cannot start ... --version (ETIMEDOUT)」，但單獨執行同一個 Chrome 只要 0.5 秒。原因是 8GB 的電腦同時有另一個渲染在跑，負載超過 20、可用記憶體不到 100MB。一次只跑一個渲染，不需要重裝 Chrome。
- **`Runtime.evaluate timed out` 停在 25%**：曾連續出現兩次，隔幾分鐘後同一個專案又正常算完。先確認沒有別的渲染或重程式在跑，再重試一次；仍失敗時加 `--protocol-timeout 120000`，並跑 `hf doctor`（經共用 launcher）。
- **斷網時渲染會「成功」但字型與 GSAP 是錯的**：Google Fonts 失敗只出 `no_faces` 警告、改用別的字型；GSAP CDN 下載失敗也只是警告。驗收時剛好音訊混音卡住才擋下整個輸出，否則會交出一支字型錯誤的片，而 `check_render.py` 抓不到字型。渲染時把輸出存成 log（`2>&1 | tee renders/render.log`）。0.8 版算完要確認 log 裡有 `Fetched` 字型與 `Inlined CDN script` 兩行；0.9.104 實測（2026-11-29）已經不印 `Inlined CDN script` 與本機字型內嵌訊息（A 模式測試片的 log 只剩替通用 `serif` 抓的 `Fetched … EB Garamond`；B 模式從 Google Fonts 載入的字型是否仍各有一行沒重新實測），所以改看抽查畫面：動畫在動、字形放大看是對的字型，不對就重算。
- **`hyperframes check --at-transitions` 很慢**：193 秒的片要 7 分鐘以上，而且會開 Chrome，不能和渲染同時跑。修改期間用 `lint` 加 `preview_frames.py`；算試片前、算 high 前各跑一次完整的 `check`。
- **速度參考（低記憶體模式，8GB 以下自動啟用）**：12 秒片約 25–55 秒，30 秒片 standard 約 70 秒，片長變長大約等比例增加。

## 時間軸與畫面

- **獨立的 `gsap.to()` 不會被渲染**：沒掛在註冊時間軸上的動畫，預覽時會動，算出來卻是靜止的。
- **進場用 `fromTo()`**：渲染器會跳著 seek，`from()` 的 `immediateRender` 可能讓元素消失或位置錯掉。
- **SVG 的 `transform` 會被 GSAP 蓋掉**：對已經有 `transform="translate(...)"` 的 `<g>` 做 `x`／`y` 補間，GSAP 會把原本的位移改掉，物件跑出畫面。外層 `<g>` 放靜態位移，內層 `<g>` 才做動畫。
- **CSS 置中會被 GSAP 蓋掉（HTML 元素也一樣）**：用 `transform: translate(-50%, -50%)` 置中的元素，GSAP 一動 `x`／`y`／`scale` 就改寫整個 transform，置中失效、元素偏到右下。置中改交給 GSAP 的 `xPercent: -50, yPercent: -50`，或外層包一層專門負責置中。
- **Canvas 要能跳到任意時間**：渲染器 seek 時會觸發時間軸的 `onUpdate`，所以用時間軸上的代理物件呼叫 `draw(t)`，不要自己跑 `requestAnimationFrame`。
- **第 0 格就是縮圖**：標題或主視覺 0.4 秒後才出現，第一格就是一片空白，當縮圖很難看。第 0 格就要看得到主題。
- **CSS 規則會蓋掉 SVG 屬性**：class 裡寫 `fill` 或 `opacity`，會讓所有帶這個 class 的元素的 `fill="..."`、`opacity="..."` 屬性失效：該透明的一開始就看得到，填色全部消失。描線用的 class 只放 stroke 相關屬性，填色形狀另外給 class 或直接寫屬性。
- **`tl.set(..., 0)` 不會生效**：渲染器 seek 時不會觸發位置 0 的 `set`，第 0 格是空的，之後的格也不會補上（A 模式實測：官方字幕把第一個字的高亮排在 0 秒，整句都沒亮）。初始可見狀態用建構時的 `gsap.set()`，或位置 0 的 `fromTo`（它的 from 會立即套用）；要在開頭切換的動作挪到 0.05 秒以上。
- **圓頭線段描線前會留下一個點**：`strokeDasharray = 長度` 時，長度為 0 的線段仍會畫出圓形線帽。starter 的 `drawPath` 讓間隔比路徑長，並多偏移 20，起點就不會有點。
- **字幕在黑板和白紙之間切換時看不清楚**：白字配陰影在淺色紙上會糊掉，`check` 的對比只抽 4 個文字樣本，抓不到。starter 的字幕加了半透明深色底板，任何背景都看得清楚，不用跟著場景換顏色。
- **透明的裝飾 Canvas 會被當成遮住文字**：`hyperframes check` 會報 `text_occluded`。裝飾層放在場景下面，並加 `data-layout-ignore`。
- **鏡頭移動會把圖推進字幕區**：`check` 抓不到。設計時讓圖形在任何鏡頭位置都留在字幕帶上方，抽查畫面要看鏡頭移動最大的那一格。
- **縮放原點只寫一端會偏移**：`tl.fromTo(el, {scale:0}, {scale:1, transformOrigin:"50% 50%"})` 的起始狀態會用另一個原點計算，元素最後偏移。驗收時一張卡片偏了約 500px，`hyperframes check` 只報了指向別的元素的 `rotation_pivot_drift`。原點兩端都寫，並加 `smoothOrigin: false`（starter 的 `popIn`）。
- **`svgOrigin` 是整個 SVG 的座標**：寫 `svgOrigin: "0 0"` 是繞畫布左上角轉，不是繞元素自己。繞元素轉用 `transformOrigin` 百分比。
- **縮放後的位移單位**：外層 `scale(0.5)` 的人物，內層 `x: 100` 在螢幕上只移 50px。
- **全畫面轉場蓋住段落開頭**：驗收的 MV 裡，三段副歌第一句出現時，畫面都是一張空白紙。`check_render.py` 的「近乎空白」檢查（字幕帶以上的亮度範圍小於 40）專門抓這個；轉場要在第一句前做完。
- **試片抓不到後段錯誤**：試片只有開頭。超過 60 秒的片先算 draft 全片抽查，再算 high。
- **「畫面靜止」的門檻**：`check_render.py` 用 `freezedetect n=0.001`。實測 `n=0.003` 會把細線條描繪與緩慢推鏡誤判成靜止。但 `0.001` 看的是整張畫面，只有小元素在動時仍會判成靜止（驗收：14 顆約 8 px 的點逐一飛出，36.1–38.3 秒被報靜止）。現在每段靜止會在字幕帶以上再量一次相鄰幀差的最大值：中位數 40 以上（那段實測 108，真的靜止的畫面只有 0–14）就改列 `small_motion_intervals`，不算警告，並在中間加一張抽查畫面。

## 文字與字型

- **字型要放大看**：Google Fonts 連結可以正常用，包括由 `timeline.js` 在執行時才產生的字幕（實測楷體字幕正確）。但渲染時需要網路。縮圖拼圖上，楷體和黑體很難分辨，要裁切放大一格確認字型。
- **沒有網路的電腦**：先在有網路的電腦算好，或改用專案內 `.woff2` 搭配 `@font-face`，並在試片放大確認。
- **生成圖片裡的字會錯**：歌詞、標題與指定文字一律用 HTML 文字排版，不畫在圖裡。
- **文字停留太短**：基準測試裡，每個名詞只停 1.25 秒，國小學生來不及讀。說明文字的停留時間至少是「字數 × 0.3 秒 + 1 秒」（經驗值），同一時間只讓一個地方有變化。

## 聲音與字幕

- **Groq 對前奏與主歌回幻覺**：193 秒的歌，Groq 對 0–30 秒只回「曲名字幕。」，重聽片段也一樣，但沒有報錯，共用路線不會改用本機。本機 faster-whisper 用預設設定（開 VAD）整首聽，只聽到前 24 秒。`stt_words.py` 整首（關 VAD、12 秒小段、temperature 0）約 7 分鐘，把對上的句數從 34 提高到 39；前奏再加歌詞提示補聽，提高到 40。
- **補聽也可能回幻覺**：例如「中文字幕志願者」。這種檔案在 `align` 裡貢獻 0 句，不會蓋掉別的檔案；`cues_from` 會顯示每個檔案貢獻幾句。
- **重複的副歌會讓補聽檔配錯句**：副歌一和副歌二歌詞相同，副歌二的補聽檔會把副歌一的句子配到副歌二的時間。舊版逐句挑選時，這一句一配錯，後面 15 句全部因為「順序不合理」被丟掉（36 句掉到 23 句）。現在 `align` 改成整體挑出時間一路往前、總信心最高的組合，補聽檔也只能提供它時段內的結果；同一組檔案重跑後維持 36 句。
- **本機聽寫輸出簡體**：`audio-to-md-python` 沒有 OpenCC，`stt_words.py` 的結果是簡體。用沒有 OpenCC 的 `python3` 跑 `lyrics_timeline.py`，本機結果幾乎對不上（只貢獻 1 句；換 `python-tools-python` 後是 10 句）。`align` 現在會在這種情況印出警告；一律用 `python-tools-python` 執行 `lyrics_timeline.py`。
- **同一段聽兩次，結果不一樣**：faster-whisper 解碼品質差時，預設會改用帶隨機性的取樣重試，所以同一個指令兩次跑出不同內容；前奏有時聽得出歌詞，有時只回幻覺。`stt_words.py` 固定 temperature 0、切成 12 秒小段，兩次結果逐字相同。
- **往前推算不能跨過純音樂段**：一句只聽到後半時，舊版照字數往前推，把開頭推進前奏（實際 7.5 秒開唱，推成 4.4 秒）。現在推算碰到超過 1 秒沒有任何聽寫的地方就停下。
- **zsh 不會把變數切成多個參數**：`ARGS="--start 0 --end 31"; cmd $ARGS` 在 zsh 只會傳成一個參數。文件裡的指令都是 bash 寫法；在 zsh 裡請用陣列，或用 `bash -c` 執行。
- **英文段落標記**：`[Chorus]`、`[Pre-Chorus]`、`[Final Chorus]` 都會判斷成對應的段落種類，原稿不用改成中文。
- **聽寫文字不能上畫面**：唱歌的聽寫錯字很多，繁簡也會混在一起。`lyrics_timeline.py` 只拿聽寫的時間；`check` 會擋下任何跟原稿不同的字。
- **只對上一個字不可信**：`align` 只採用連續兩字以上的相符片段，對上太少的句子會標成 `interpolated`，交付時要列出來。
- **速度估計常差一倍**：`audio_probe.py` 的 BPM 常常是實際速度的一半或兩倍，只拿來對轉場。
- **長度要三處一致**：root `data-duration`、`<audio data-duration>` 與時間軸的 `DURATION`。只改一處，片尾不是聲音被切掉，就是多出一段。`check_render.py --audio` 會抓到。
- **AAC 有約 20 毫秒的固定延遲**：MP4 裡的聲音比原檔晚約 21 毫秒，從頭到尾不變，不是越拉越大的不同步，不用修。

## 旁白（voice-reply）

- **Edge 路線回 403**：voice-reply 自己環境裡的 edge-tts 太舊時，微軟端拒絕，整句落到 macOS 本機聲音，交付前要看 `engines.json` 或終端機的 `fallback=` 訊息。失敗原因會附 `edge-tts=<版本>`，403 另附升級指令；重跑 voice-reply 的安裝器就會升到最新版。
- **雲端都失敗時的本機聲音**：voice-reply 改用 Apple 本機聲音（聲音與退路見 `voice-reply` skill 的 Default voice priority 清單）；男聲沒有本機聲音時直接停下報錯，`narrate_lines.py` 會印出 `STOP` 與原因。

## 工具評估

- **理由太短會被 validator 擋下**：`project_reason` 與 `boundary_and_fallback` 都要 12 個字元以上，而且不能只寫「不需要」。中文短句常常不到 12 字，要寫出這支片的具體原因。
- **route_id 加了反引號就全部判成缺漏**：validator 用整格文字比對 route_id，`` `route-code-animation` `` 對不上，結果回報 63 個 route 全部缺漏，不會提示是格式問題。route_id 欄一律寫純文字。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PITFALLS_MD_5871A3759E

# code-animation-video/references/production-workflow.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/production-workflow.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/production-workflow.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PRODUCTION_WORKFLOW_MD_994D056B89'
# 模式 B：單一主檔短片的完整流程、檔案格式與指令

歌詞 MV、祝福片、只有配樂的短片照這份做；旁白解說片（模式 A）見 [explainer-workflow.md](explainer-workflow.md)。〈步驟 7〉的交付說明範本兩種模式共用。

## 目錄

1. 資料夾結構
2. 環境檢查
3. 工具評估怎麼寫
4. 步驟 1：素材與查證
5. 步驟 2：腳本與逐鏡表
6. 步驟 3：聲音
7. 步驟 4：動畫寫法
8. 步驟 5：試片
9. 步驟 6：全片與抽查
10. 步驟 7：交付說明範本

下文的 `$SKILL` 指本 skill 的資料夾，也就是 `{{SYNC_ROOT}}/skills/code-animation-video`。`$V` 指影片資料夾。

## 1. 資料夾結構

```text
$V/                         四格專案放 100_Todo/projects/<影片名>/
├── 00_Source_Media/        使用者給的原檔，只讀不改
├── planning/
│   ├── BRIEF.md            填好的需求加上自行決定的欄位與理由
│   ├── TOOL_EVALUATION.md  共用工具評估（validator 要通過）
│   ├── SOURCES.md          事實查證來源（有真人、事件、數據時）
│   ├── SCRIPT.md           核心訊息與腳本
│   ├── SHOTS.md            逐鏡時間表
│   ├── audio_probe.json    音檔量測結果
│   └── timeline.json       逐句時間表（有歌詞或旁白時）
├── project/                可修改的 HyperFrames 專案（由 assets/starter 複製）
│   ├── index.html
│   ├── timeline.js
│   ├── audio/track.<副檔名> 原音檔的位元組相同副本（改成英文檔名）或原創配樂
│   └── assets/             圖形、照片、字型
├── renders/                試片與中間檔（交付後可清掉）
├── checks/                 check_render.py 的報告與抽查畫面
├── ASSETS.md               素材清單（交付物）
└── 01_Final_Output/
    ├── <影片名>.mp4
    ├── <影片名>.srt        有歌詞或旁白時
    └── DELIVERY.md
```

`ASSETS.md` 放在根目錄，因為它和 MP4 一樣是交付物；`SHOTS.md` 交付時另外複製一份到 `01_Final_Output/`。

## 2. 環境檢查（只讀）

```bash
node --version          # 需要 22 以上
ffmpeg -version | head -1
ffprobe -version | head -1
python3 --version       # 需要 3.9 以上
hf() { python3 "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_cli.py" "$@"; }   # HyperFrames CLI：經共用 launcher，擋掉上傳與改 skills 的指令，不在專案裡跑 npx
hf doctor
```

`doctor` 不過時看 [pitfalls.md](pitfalls.md)。這台機器不能渲染時，照〈停止條件〉交付原始專案與本機渲染步驟。

## 3. 工具評估怎麼寫

依共用 `video-tool-evaluation` 寫 `planning/TOOL_EVALUATION.md`，每個 route 都要有這支片自己的理由。這個 skill 常見的判斷如下，但這只是起點，不能整段照抄：

| route | 常見狀態 | 要寫清楚的事 |
| :-- | :-- | :-- |
| `route-code-animation` | selected | 本 skill，自主做完並自我檢查 |
| `compose-hyperframes` | selected | 渲染器；記錄 `hyperframes --version` |
| `motion-gsap` | selected | 單一時間軸 |
| `motion-waapi-css`、`motion-three-webgl` 等 | not-needed 或 fallback | 這支片是否需要 3D、Lottie |
| `asset-user-provided` | selected 或 not-needed | 實際拿到哪些檔案 |
| `audio-song-generation` | 歌詞 MV 沒有歌時 selected，其餘 not-needed | 走 Suno（Kie.ai 或網頁代操作）或 YuE2／ACE-Step（哪一個、營利與否、授權）；使用者自己給歌時是 not-needed。只有配樂時也是 not-needed，理由寫配樂用 Music 3（含 AI 生成標示）或改用 `synth_score.py` 的原因 |
| `asset-image-generator` | 通常 not-needed | 不用生成圖畫字；只在需要插畫素材時才考慮 |
| `stt-groq`／`stt-faster-whisper` | 有歌詞或旁白時兩者都 selected | Groq 是主要結果，本機整首是第二意見；只拿時間，不拿文字；上傳同意狀態 |
| `voice-*` | 通常 not-needed | 使用者自己的歌或旁白不經 TTS |
| `caption-srt` | 有歌詞或旁白時 selected | 由 `timeline.json` 產生 |
| `verify-ffprobe`、`verify-hyperframes` | selected | `check_render.py` 加上 `hyperframes check` |
| `exclude-vertical-short` | excluded | 除非使用者指定直式 |

```bash
python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" "$V/planning/TOOL_EVALUATION.md"
```

理由與邊界兩欄都要 12 個字元以上；寫「不需要」這種短句會被擋下。

## 4. 步驟 1：素材與查證

- 每個提供的檔案都實際打開或用 `ffprobe` 讀一次，不憑檔名判斷。
- `ASSETS.md` 欄位：檔名、來源（使用者提供／原創程式產生／字型或函式庫）、授權或使用依據、用在哪幾鏡。
- 主題涉及真人、事件、數據時，`SOURCES.md` 每條寫：要查的事實、結論、來源網址、查閱日期。查不到可靠來源的事實，就不放進影片。
- 沒提供的照片、校徽、商標、真人樣貌一律不畫成像某個真實對象；用抽象人形、通用物件代替。
- 使用者沒給片名、卻需要第 0 格有標題時，逐字用主題或歌曲檔名，寫進 `BRIEF.md` 的「自行決定」並列入交付說明的「待確認」。

## 5. 步驟 2：腳本與逐鏡表

`SCRIPT.md` 第一行寫核心訊息（一句話），接著寫精簡腳本。`SHOTS.md` 用這個表：

```markdown
| 鏡 | 時間 | 段落 | 正在發生的動作 | 畫面文字／歌詞 | 怎麼帶到下一鏡 | 聲音 |
|---|---|---|---|---|---|---|
| 1 | 0.0–6.0 | 前奏 | 粉筆一筆畫出課本，標題逐字寫出 | 標題（BRIEF 指定文字） | 鏡頭推進書脊，書脊長成樹幹 | 配樂淡入、鈴聲一下 |
```

規則：

- 每一鏡都要有持續中的動作（畫線、移動、生長、鏡頭推移）。只有結尾停格可以超過 2 秒不動，而且要寫理由。
- 第 0 格就是縮圖：片子一開始就要看得到主題或主視覺，不從空畫面淡入。
- 說明文字的停留時間至少「字數 × 0.3 秒 + 1 秒」；同一時間只讓一個地方有變化，觀眾才知道要看哪裡。歌詞依歌曲時間，不套這條。
- 銜接優先用「上一鏡最後看到的東西變成下一鏡的起點」：物件變形、鏡頭跟著物件移動、遮擋轉場。不要每鏡都硬切或淡入淡出。
- 有聲音時，鏡頭切點對到段落邊界或拍點（`audio_probe.json` 的 `beat_times`、強拍 `downbeat_times`，或 `score.json` 的精確拍點）；最大的轉場放在 `drop_s`。強拍與 drop 是推測值，先看 `downbeat_confidence` 並試聽確認（見 music-video-mode.md 講強拍與 drop 信心的那一條）。
- 轉場時間另外列一行 `轉場時間：6.0, 12.4, …`，給 `check_render.py --transitions` 用。
- 全畫面轉場（白光、翻紙、淡到單色）要在下一段第一句之前做完，不要蓋住段落開頭；轉場中的單色畫面不超過 0.3 秒。

## 6. 步驟 3：聲音

有歌曲或旁白：

```bash
cp "$V/00_Source_Media/<歌>.mp3" "$V/project/audio/track.mp3"   # 位元組相同，只改成英文檔名
python3 "$SKILL/scripts/audio_probe.py" "$V/project/audio/track.mp3" --out "$V/planning/audio_probe.json"
```

- 影片長度 = `duration_s`。`index.html` 的 root `data-duration`、`<audio>` 的 `data-duration` 與時間軸裡的 `DURATION` 三處都要改成這個值。
- `<audio>` 的 `src` 指向這份副本，不重新編碼，避免改到音質或長度。
- 段落估計（`energy_blocks`）與速度只是起點，常常一整段都判成同一級。段落邊界以聽寫時間與 `lyrics_timeline.py sections` 為準。
- 歌詞或旁白稿的時間表與聽寫，見 [music-video-mode.md](music-video-mode.md)；旁白的做法相同，`init` 時加 `--kind narration`。

沒有任何音訊：配樂 **MiniMax Music 3 優先，不能用時才用 `synth_score.py`**（2026-11-26 決定，和 `local-ai-short-film` 的上游一樣用 Music 3 做純器樂）。

**1. MiniMax Music 3（優先）**

Apple Silicon Mac（統一記憶體 32GB 以上）用 `media-asset-kit` 的 `score`：

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" score --style "warm gentle classroom underscore. Arrangement: piano, pizzicato strings, soft marimba" \
  --secs 32 --bpm 84 --out "$V/planning/score"
```

- `--secs` 等於片長；`--style` 寫曲風、情緒走向與配器（英文較穩），不必寫「不要人聲」，`score` 會自己加。它照上游做 3 版、挑人聲殘留最低的那版（印在 `PICK` 那行，`bed_meta.json` 也有），連挑版約 13 分鐘，用背景執行。
- 還沒裝時 `media_kit.py install music3` 先列下載量（約 14GB），使用者同意才加 `--yes`。
- 挑中的那版剪成片長、結尾約 2 秒淡出，存成 `$V/project/audio/track.wav`：`ffmpeg -i <PICK 的檔> -t <片長> -af "afade=t=out:st=<片長−2>:d=2" "$V/project/audio/track.wav"`。比片長短時照 `PICK` 的提示循環接上（交叉淡化約 3 秒），不要放慢。
- 拍點用 `audio_probe.py track.wav` 的 `beat_times`、強拍 `downbeat_times` 與 `drop_s`（Music 3 沒有 `track.json`）。轉場音、強調音先用 `sfx_synth.py` 合成，真實世界的聲音才用 `media_kit.py sfx` 找（順位見 motion-design.md〈10. 聲音〉），不需要就不加。
- 先給使用者聽過再往下做。`ASSETS.md` 記「MiniMax Music 3 生成（`mlx-community/MiniMax-Music3-mxfp8`），seed 與參數見 `bed_meta.json`」。授權：公開發布要在片中或說明欄清楚標示配樂是 AI 生成，不論營利與否；營利作品另在片尾標示「MiniMax-Music3」。這兩點寫進 `DELIVERY.md`。
- Windows＋NVIDIA 已照 `local-ai-short-film` 裝好上游 runtime 時，改在 ComfyUI 開著的情況下用上游 `tools/gen_music3.py`（`--caption-file`、`--lyrics-file`、`--seconds`、`--seed`、`--out`）：歌詞檔只放約 14 個 `[Instrumental]` 標籤、caption 寫明不要人聲，做 seed 61–63 三版，用 `media_kit.py stems` 分出人聲軌比殘留，再給人聽。

**2. `synth_score.py`（Music 3 不能用時）**

不是 Apple Silicon Mac 又沒有上游 runtime、記憶體不夠、Music 3 沒裝而使用者不同意下載，或使用者明講不要 AI 生成的配樂時才用；`DELIVERY.md` 寫明為什麼沒用 Music 3。

```bash
python3 "$SKILL/scripts/synth_score.py" --duration 32 --mood warm --bpm 84 \
  --hits 0.4,30.5 --whoosh 6,12.4,19 --out "$V/project/audio/track.wav"
```

- `--duration` 等於片長；`--whoosh` 放轉場時間；`--hits` 放想強調的瞬間。
- `mood` 選 `warm`（溫暖）、`bright`（明亮）、`calm`（安靜）、`playful`（活潑）。
- 同目錄的 `track.json` 有精確的拍點與小節時間，可以拿來對動作。
- 在 `ASSETS.md` 記為「原創，由 synth_score.py 產生，參數見 track.json」。

## 7. 步驟 4：動畫寫法

從 `project/index.html` 的示範改起。緩動、彈性、錯開、閱讀停留、中文排版與配色的數字見 [motion-design.md](motion-design.md)；審查循環見 [review-loop.md](review-loop.md)。必守的寫法：

- 只有一條 `gsap.timeline({ paused: true })`，註冊在 `window.__timelines["main"]`。所有東西都掛在它上面，包括字幕、Canvas、鏡頭與停格。
- 進場一律用 `fromTo`，不用 `from`；元素退場後用 `tl.set(..., { visibility: "hidden" })` 收掉。
- Canvas 畫面寫成「時間 t → 畫面」的純函式，由時間軸上的代理物件 `onUpdate` 呼叫（見 starter 的 `drawDust`）。亂數一律用固定種子（`mulberry32`）。
- 不用 `Math.random()`、`Date.now()`、`requestAnimationFrame`、`setTimeout`，也不用獨立的 `gsap.to()`。
- 字幕只從 `timeline.js` 產生；BRIEF 指定的文字逐字複製貼上，不重打。
- 中文字型用 starter 的 Google Fonts 連結（`display=block`，渲染器會等字型載入）。渲染時需要網路；字型名稱與授權寫進 `ASSETS.md`。沒有網路時，改用專案內 OFL 授權的 `.woff2` 搭配 `@font-face`，並在試片放大確認字型。
- SVG 群組已經有 `transform` 時，不要直接對它做 `x`／`y` 補間：外層放靜態位移，內層才做動畫。
- 縮放或旋轉時，`transformOrigin` 要同時寫在 from 與 to，並加 `smoothOrigin: false`（見 starter 的 `popIn`）；只寫在 to 會讓元素落點偏掉數百像素，`check` 抓不到。`svgOrigin` 用的是整個 SVG 的座標，不是元素自己的座標。
- 外層有 `scale(s)` 的人物或物件，內層 `x`／`y` 的單位是縮放前的區域單位；要走到螢幕上某一點，距離要除以 `s`。
- 裝飾用的 Canvas 或粒子層放在場景下面，並加 `data-layout-ignore`；圖形在任何鏡頭位置都要留在字幕帶上方。
- 字幕安全區：左右各留 5%、底部 80px 以上，每次最多兩行，字級 52–64px。保留 starter 的半透明底板，背景在黑板與白紙之間切換時也看得清楚。
- class 裡不寫 `fill`／`opacity`（會蓋掉 SVG 屬性）；初始狀態用 `gsap.set()` 或位置 0 的 `fromTo`，不要靠 `tl.set(..., 0)`。
- 修改期間每一輪：先跑 `lint`，再用 `preview_frames.py` 抓這輪改到的時間點（不渲染、只在本機、幾秒就好），逐張看：

```bash
cd "$V/project" && hf lint .
python3 "$SKILL/scripts/preview_frames.py" "$V/project" --at 0,12.5,37.2,96.5 --out "$V/checks/preview"
python3 "$SKILL/scripts/preview_frames.py" "$V/project" --at 40 --zoom ".cue" --out "$V/checks/zoom"   # 放大看字型
```

- 算試片前、算 high 前，各跑一次完整檢查（lint、執行期錯誤、版面溢出與遮擋、對比度；3 分鐘的片要 7 分鐘以上，不能和渲染同時跑）：

```bash
cd "$V/project" && hf check . --at-transitions
```

- `snapshot` 只經 `hf`（`scripts/hf_cli.py`）跑：舊版設了 `GEMINI_API_KEY` 就會把畫面送去 Gemini，新版要加 `--describe` 才送，各電腦的版本不一定一樣；`hf_cli.py` 移除金鑰並拒絕 `--describe`。看未渲染的畫面用 `preview_frames.py`（指定時間點、`--zoom` 放大），看成品一律用 `check_render.py`。
- `check` 的 error 一律修掉。會移出畫面的文字先淡出，或標 `data-layout-allow-overflow`。`rotation_pivot_drift`、`off_pivot_rotation` 在「邊走邊轉」的物件上常誤報：看過畫面確認位置正確就可以保留，並寫進交付說明。

## 8. 步驟 5：試片

```bash
python3 "$SKILL/scripts/make_pilot.py" "$V/project/index.html" --seconds 15 \
  --timeline "$V/planning/timeline.json" \
  --out "$V/renders/pilot.mp4"                  # 沒有歌詞就省略 --timeline
python3 "$SKILL/scripts/check_render.py" "$V/renders/pilot.mp4" --out-dir "$V/checks/pilot" \
  --transitions 6.0,12.4
```

`make_pilot.py` 會產生暫時的 `pilot.html`，用 draft 品質渲染，算完一定刪掉它（留在專案裡會讓 `check` 報兩個主檔）。它只改 root 的 `data-duration`，`<audio>` 與 `DURATION` 維持全片長度，這是試片唯一允許的長度不一致。使用者指定了試片長度時，`--seconds` 就用那個值；`--timeline` 只在第一句來不及出現 3 秒以上時才把試片延長。

試片不比對原音長度（它本來就比較短），所以不加 `--audio`。接著打開 `checks/pilot/` 裡每張 `spot_*.jpg` 看：

- 風格是不是 BRIEF 寫的方向；中文字有沒有變成豆腐方塊或錯字。字型要裁切放大一格看，縮圖上楷體和黑體分不出來：

```bash
ffmpeg -v error -y -ss 3 -i "$V/renders/pilot.mp4" -frames:v 1 -vf "crop=1200:260:360:800" "$V/checks/pilot/caption_zoom.png"
```
- 相鄰兩張抽查畫面是否明顯不同，也就是畫面真的在動。
- 字幕出現的時間是否跟 `timeline.json` 一致。

有問題就修 `index.html` 再算一次試片；看完寫進 `DELIVERY.md` 的「試片」一節。

## 9. 步驟 6：全片與抽查

**片長超過 60 秒時，先用 `preview_frames.py` 抓每個場景、每個轉場前後與每段副歌開頭看過一輪，再用 draft 算一次全片抽查，最後才算 high。** 試片只看得到開頭；驗收時，一支 193 秒的 MV 有 4 個後段錯誤（縮放原點偏移、物件提早出現、圖形互相壓到）都是在 draft 全片才抓到的。draft 全片的耗時約為 high 的七成：

```bash
cd "$V/project" && hf render . -q draft -o "$V/renders/draft_full.mp4" 2>&1 | tee "$V/renders/render_draft.log"
python3 "$SKILL/scripts/check_render.py" "$V/renders/draft_full.mp4" --audio "$V/project/audio/track.mp3" \
  --transitions <轉場時間> --times <每段副歌第一句> --out-dir "$V/checks/draft_full"
```

修完再算 high：

```bash
cd "$V/project" && hf render . \
  -q high --fps 30 -o "$V/01_Final_Output/<影片名>.mp4" 2>&1 | tee "$V/renders/render_high.log"
grep -E "Fetched [0-9]+ font face|Inlined CDN script" "$V/renders/render_high.log"   # 0.8 版兩種都要出現；0.9.104 不再印 Inlined CDN script（A 模式實測），B 模式字型那行未重新實測，GSAP 改看抽查畫面有沒有動
python3 "$SKILL/scripts/check_render.py" "$V/01_Final_Output/<影片名>.mp4" \
  --audio "$V/project/audio/track.mp3" \
  --transitions <SHOTS.md 的轉場時間> \
  --times <每段副歌第一句的時間：lyrics_timeline.py sections ... --kind chorus --times> \
  --out-dir "$V/checks/final"
```

- 沒有音訊的無聲版加 `--silent`；有原創配樂時 `--audio` 指向 `track.wav`。
- 暗色設計若被誤判成黑畫面，先看畫面確認，再用 `--black-pix 0.05` 重跑並寫明原因。
- `FAIL` 一律修掉再交。`WARN` 逐條處理：修掉，或在 `DELIVERY.md` 寫理由。
- 逐張看 `checks/final/` 的抽查畫面；畫面上的文字要逐字對照 `BRIEF.md` 與歌詞原稿。
- render log 裡沒有 `Fetched … font face` 或 `Inlined CDN script` 時，代表渲染時字型或 GSAP 沒有載到（多半是斷網），畫面可能用了錯的字型。確認網路後重算，不要交付。
- 「近乎空白」警告代表某段時間，字幕帶以上幾乎是單色畫面，多半是轉場蓋住了段落開頭。把轉場提前結束後重算。
- 8GB 記憶體的電腦一次只跑一個渲染，渲染時不要同時開其他重的程式。
- high 品質檔案很大（實測 193 秒約 166 MB）。要傳給別人時，另外輸出一份分享版，原檔保留：`ffmpeg -i <影片名>.mp4 -c:v libx264 -crf 23 -preset slow -c:a copy -pix_fmt yuv420p <影片名>_share.mp4`，再用 `check_render.py` 檢查一次。

## 10. 步驟 7：交付說明範本

`01_Final_Output/DELIVERY.md`：

```markdown
# <影片名> 交付說明

## 交付物
- 影片：<影片名>.mp4（長度、解析度、fps、編碼、檔案大小）
- 字幕：<影片名>.srt（有歌詞或旁白時）
- 原始專案：../project/（用 HyperFrames 的 `render` 可重算：`node <skills>/hyperframes/scripts/plugin-cli.mjs render`）
- 素材清單：../ASSETS.md；逐鏡表：SHOTS.md；事實來源：../planning/SOURCES.md

## 已渲染並檢查
- 試片：<秒數>、check_render 結果、看過的畫面與修正
- 全片：check_render 結果（PASS／FAIL、errors、warnings 原文）
- 文字：lyrics_timeline check 結果；指定文字逐字核對過的畫面時間
- 抽查畫面：開頭、中段、每個轉場、每段副歌、結尾，各自的時間點
- 數學檢查（畫面有算式、數字推導、幾何圖或函數圖時必填）：`math_check.py verify` 的最後一行原樣抄這裡，例如「數學檢查：逐鏡核對 N 鏡（…），…全部通過；紀錄 math_check.json」；沒有數學就寫「無數學內容」

## 仍需在其他環境完成或未驗證
- 例如：歌詞第 7、12 句是估計時間（needs-review）；抽查畫面未經目視；整片沒有連續播放審片；未在 Windows 上重算

## 待確認（本來想問使用者的事）
- 例如：片名用了歌曲檔名；尾奏重唱的兩句原稿沒寫，沒有上字幕；沒有加音效

## 資料來源與數字（有查證時）
- 來源清單見 ../planning/SOURCES.md；畫面上每個數字是「宣稱」「實測或報導」還是「估算」
- 照片的作者與授權；AI 生成的畫面與標示

## 和需求不一樣的地方、沒做的部分
- 例如：片長比需求多 15 秒；沒有配樂；直式版本沒做

## 實際使用的工具
- hyperframes <版本>、FFmpeg <版本>、Node <版本>；A 模式另寫本 skill 版本（SKILL.md 的 metadata.version）
- 聽寫引擎：groq／faster-whisper／未聽寫（失敗原因）
- 旁白引擎（A 模式）：每句實際引擎與 fallback 原因（assets/voice/raw/engines.json）；是否經過人耳試聽
- 字型：<字型名、來源、release 與 SHA-256>
- 響度（A 模式）：check_render.py --loudness 的 LUFS 與 true peak

## 已知限制
```

「已渲染並檢查」只寫這一次實際跑出來的結果，不寫推測。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_PRODUCTION_WORKFLOW_MD_994D056B89

# code-animation-video/references/review-loop.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/review-loop.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/review-loop.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_REVIEW_LOOP_MD_5100D4B9C4'
# 審查循環（兩種模式共用）

你沒辦法看影片，但可以看畫面。**只要還沒親眼看過「這一版」輸出的 contact sheet，就絕對不能回報影片已完成。**

> 出處：改編自 `mathruffian-dot/claude-motion-explainer` 的 `review-loop`（MIT），它又改編自 `whaleyxbt/claude-motion`（MIT）。上游用 kinocut MCP 的工具，這裡全部換成 CLI 與本 skill 的腳本，並把 `check_render.py` 的量測併進來。授權見 [third-party-licenses.md](third-party-licenses.md)。

下文 `$SKILL` 是本 skill 的 `scripts/`，`$PY` 是有 Pillow 的 Python（`python-tools-python`）。所有路徑用絕對路徑。

## 循環

0. **機器檢查**：在專案資料夾跑 `hf check --json .`（`hf` 是 `scripts/hf_cli.py` 的簡寫，走共用 launcher，定義見 [explainer-workflow.md](explainer-workflow.md) 開頭）（加 `--at-transitions` 會多看轉場前後，片長的幾分之一到數倍時間，不要和渲染同時跑）。它一次做 lint、執行期、版面溢出、動作、對比度，還會提醒停太短讀不完的字（`line_unread`）、3 秒以上沒變化（`dead_stretch`）、第 0 格是空的（`first_frame_empty`）；有錯先修，警告照共用 `hyperframes` 的 `references/review.md` §1 判斷。
   - 遮罩揭示在進場途中一定會報 `container_overflow`，屬刻意設計，在遮罩容器加 `data-layout-allow-overflow`。落定之後還報 `text_box_overflow`，就是容器太矮會切到字（中文特別容易），把容器加高。
   - 會移出畫面的文字先淡出，或標 `data-layout-allow-overflow`。`rotation_pivot_drift`、`off_pivot_rotation` 在「邊走邊轉」的物件上常誤報，看過畫面確認位置正確就可以保留，寫進交付說明。
1. **修改中的快速預覽**（不渲染、不上傳）：A 模式整支片先看 `hf snapshot --review -o <checks>/review .` 的三張審查圖（每格開始後與中段、每個接縫前後、手機寬），照 `review.md` §2 的問題逐張問、筆記分 P0／P1／P2；`hf_cli.py` 會移除金鑰並拒絕 `--describe`。指定時間點或放大看字型用 `python3 "$SKILL/preview_frames.py" <專案> --at <時間,...> --out <資料夾>`（加 `--zoom "<CSS 選擇器>"`；組裝前單看一格加 `--frame <id>`）。
2. **草稿**：`hf render . -q draft --workers <hw_check 建議> -o <renders>/draft.mp4 2>&1 | tee <renders>/render_draft.log`。審查階段一律 draft，只有最後一次用 high。
3. **Contact sheet**：

   ```bash
   $PY "$SKILL/sheet.py" --video <draft.mp4> --at <時間,...> --out <checks>/sheets --name review --width 480
   ```

   - A 模式：每個旁白子句結束前 0.15 秒（動作已經落定），用 `--at "$(python3 "$SKILL/review_times.py" --project <專案>)"` 直接產生（已含轉場；`--table` 看逐句對照），再加上第 0 格、每個轉場中間與最後一格。
   - B 模式：`SHOTS.md` 每個轉場前後、每段副歌第一句（`lyrics_timeline.py sections --kind chorus --times`）、開頭與結尾。節拍寫成 `window.TL = {…}` 物件的專案，也可以用 `--timeline <timeline.js>` 讓它在每個節拍後 0.3 秒各截一格。
   - 預設每格 360 px 寬，也就是手機動態上的實際大小；要看細節時用 `--width 480` 或更大。
4. **逐張看**：用看圖工具打開每一張 sheet，對照下面的檢查表與踩坑紀錄（A：[explainer-lessons.md](explainer-lessons.md)；兩種模式：[pitfalls.md](pitfalls.md)）。
5. **可疑的地方放大**：
   - 掃一段轉場：`sheet.py --video … --from 3 --to 5 --every 0.2 --name scrub`
   - 鎖定某幾個時間點：`sheet.py --video … --at 3.7,3.75,3.8 --name exact`
   - 單格要看全解析度，或裁一塊放大：`ffmpeg -v error -y -ss <秒> -i <draft.mp4> -frames:v 1 -vf "crop=寬:高:x:y" <檔名>.png`
6. **數學（畫面有算式、數字推導、幾何圖或函數圖時，必過）**：用這一版 draft 的截圖逐鏡填 `math_check.json`，`stamp` 後 `verify` 要 `RESULT PASS`。做法與五個欄位在 [math-visuals.md](math-visuals.md)〈交片前的數學檢查〉。
7. **修正後回到第 0 步**。完整跑一輪都沒有發現問題，才停。
8. **最終版**：high 品質輸出成片，跑 `check_render.py`（A 加 `--loudness`；B 加 `--audio <原音檔>`），看它的 `contact_sheet.jpg` 與每張 `spot_*.jpg`，有數學時再跑一次 `math_check.py verify`，再做聲音檢查。有音軌時 `check_render.py` 會一起畫 `waveform.png`：整條聲音、每秒一條淡格線，`--transitions` 與 `--beats` 的每個時間點各一條橘線。片中有音效或配樂時**必看**（只有旁白時選看）：`--beats` 給「聲音應該落在這裡」的時間（音效的 `data-start`、`synth_score.py` 的 `--hits`／`--whoosh`、`track.json` 或 `audio_probe.json` 的拍點與小節），打開圖確認每個尖峰落在橘線上或線後一點點；尖峰落在兩線之間，多半是手打的秒數或沒重產的舊音檔。順便看配樂在旁白段落有沒有退到旁白下面。

## 量測：`check_render.py`

```bash
python3 "$SKILL/check_render.py" <成片.mp4> [--loudness] [--audio <原音檔>] [--silent] \
  --transitions <轉場時間,...> --times <要抽查的時間,...> [--beats <音效或拍點時間,...>] --out-dir <checks>/final
```

- 硬性錯誤（結果 `FAIL`，不能交付）：沒有影像、尺寸／fps／編碼不對、沒有音軌（除非宣告無聲 `--silent`）、比原音檔短、聲音在原音結束前被截斷、1 秒以上的黑畫面。
- 要處理的警告：較短的黑畫面、2 秒以上完全不動、字幕帶以上「近乎空白」（多半是轉場蓋住段落開頭）、2 秒以上靜音、破音、`--loudness` 時響度不在目標 ±1 LU 或 true peak 高於 −1 dBFS。每條要修掉，或在 `DELIVERY.md` 寫理由（例如結尾停格）。
- 暗色設計被誤判成黑畫面時，先看畫面確認，再用 `--black-pix 0.05` 重跑並寫明原因。
- `PASS` 只代表量測，不代表文字和設計正確；抽查畫面一定要自己看。
- 有音軌時一定會產生 `waveform.png`（畫不出來會列成警告）；`render_check.json` 的 `waveform_marks` 是實際畫上去的橘線數（落在同一像素欄的時間只畫一條），`waveform_grid_s` 是灰格線間距（平常 1 秒，長片每秒不到 6 px 時改 5 或 10 秒）；聲音比畫面短或長時，波形會先補靜音或截到影片長度再畫，尖峰和橘線用同一把尺。0 條橘線代表沒給 `--transitions`／`--beats`，那張圖就只能看配樂有沒有退到旁白下面。

## 檢查表

構圖
- 一格只有一個焦點；兩樣東西搶注意力時，讓其中一樣晚一點出場。
- 沒有預期外的碰撞或重疊；轉場時，退場元素和進場元素擠在同一塊區域的情況尤其要注意。
- 重要內容離邊緣至少約 60 px，也不掉進字幕帶。鏡頭移動最大的那一格要特別看。
- 第 0 格是真正的畫面，不是黑的或空的（它就是縮圖）。

文字
- 沒有被遮罩、容器或畫面邊緣切到（除非刻意）。
- 縮成手機寬度時，關鍵訊息仍讀得清楚。
- 該被閱讀的時候，文字沒有在動。
- 中文：沒有錯字；全部繁體字形，沒有混入簡體；標點用全形；沒有缺字（方框或明顯不同的字體）。字型要裁切放大一格確認，縮圖上楷體、黑體分不出來。
- 指定文字、歌詞、旁白字幕逐字對照原稿。A 模式的字幕第一句要有高亮。

節奏
- 每個要讓人讀的狀態都停得夠久（[motion-design.md](motion-design.md) 第 4 節）；停留中段的格子裡文字還在動，就代表停留太短。
- A：揭示跟著子句，不是第一秒全部擺上。B：每一鏡都有持續中的動作。
- 場景之間是重疊銜接，不是切到空白；全畫面轉場在下一段第一句前做完。
- 退場比進場快。

一致性
- 只用 `:root`／`theme.json` 色票裡的顏色；強調色標的就是這一格的重點。
- 同一個元素（主角、章節卡、髮絲線）在每個出現的場景裡看起來都一樣。
- 照片標了作者與授權，AI 生成的畫面標了「AI 生成」。

數學（有算式、數字推導、幾何圖或函數圖時；必過，沒過不能交付）
- `math_check.py verify` 是 `RESULT PASS`：每個有數學的鏡都有紀錄，五個欄位都是 `pass` 或附理由的 `n/a`，檢查之後沒有改過。
- 數字是自己重算過的，不是拿畫面上的答案對答案；圖形條件、函數圖特徵與刪節號、負號的細節照 [math-visuals.md](math-visuals.md)〈交片前的數學檢查〉的表。

3D 格（有 three.js 格時；接法見 [threejs-frames.md](threejs-frames.md)）
- 每一次鏡頭轉換的中途與結尾都要截圖；只看落定畫面，會漏掉轉場時標籤亂飄、物體互相穿過。
- 標籤看得到（沒有因為 CSS 選擇器寫錯而消失）、沒有躲到物體後面，也沒有飄在空中、對不到它指的東西；反過來，標籤也不能蓋住主角本身。
- 貼在曲面上的線（等高線、軌跡）沒有沉進去或斷成一段一段。
- 主體沒有被畫面邊緣切掉；比例有誇大時畫面上有註明。
- 這一格從它自己的第 0 秒開始動，而不是從半途開始（沒有減掉 `data-start` 的典型症狀）。
- 想確認輸出穩定：用 GPU 和加 `--no-browser-gpu` 各渲染一次比對畫面，上游實測 SSIM 0.998；Mac mini 2026-11-27 實測範本的 3D 地球格（6 秒、1920×1080、30 fps、high）兩次輸出逐格 SSIM 平均 0.9995、最低 0.9994。

聲音（有聲音時）
- 響度：A 模式由 `check_render.py --loudness` 量（目標 −14 LUFS、true peak ≤ −1 dBFS）；B 模式是使用者自己的歌，不改它的響度。
- 聲畫同步：B 模式看每段副歌第一句的字幕是否對拍；A 模式看揭示是否落在唸到那個詞的時候。AAC 會讓聲音固定晚約 20 毫秒，從頭到尾不變，不用修。
- 中文旁白的口音和情緒請使用者用耳朵聽，不拿分數代替。
- 音效與配樂的用法（一支片一個撞擊、同一個調、聲像跟著畫面位置）照 [motion-design.md](motion-design.md)〈10. 聲音〉；`waveform.png` 的尖峰要落在 `--beats` 的橘線上。
- 成片聽寫把某個詞聽錯、但單獨聽旁白時是對的：先做「配樂開／關」各聽寫一次的 A/B，再請人用耳朵聽；常常是聽寫模型在有配樂時誤判，不是真的唸錯，不要直接重錄。
- 音效要在下一個字開口前至少 0.3 秒響起；和旁白重疊的音效再壓低約 6 dB。A 模式用 `python3 "$SKILL/sfx_timing.py" --project <專案>` 檢查：在 `explainer_build.py build`（組裝、轉場注入、`place_media.py`）之後、第一次 draft 之前跑一次，之後每次重新組裝，或加、改、移了音效與旁白，都要再跑。它讀 `index.html` 的音效 `<audio>`（含寫在格檔裡的）與 `audio_meta.json` 的子句時間，列出離下一個子句不到 0.3 秒、在子句中間響起，或和旁白重疊卻沒壓低的音效（一般音量預設 0.35，壓 6 dB 約 0.175，用 `--base-volume` 改）；結束碼 1 就移動或調小那幾個音效。沒有音效時它只印「沒有音效，不用檢查」。上游說它的組裝腳本會自動查這條，但公開版沒有那支腳本，所以本 skill 另寫了這支。

## 回報

收尾時交代三件事：查了哪些項目、改了哪些地方、結果在哪一張 sheet 上看得到；有數學時附上 `math_check.py verify` 的最後一行。修正若沒有重新輸出、也沒有親眼確認，就不能說已經修好。Agent 不能看圖時，`DELIVERY.md` 必須寫「抽查畫面未經目視」，並請使用者開 contact sheet。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_REVIEW_LOOP_MD_5100D4B9C4

# code-animation-video/references/theme-json.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/theme-json.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/theme-json.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THEME_JSON_MD_D07B5BBF42'
# `theme.json` 欄位說明（A 模式）

> 出處：改編自 `mathruffian-dot/claude-motion-explainer` 的 `references/theme-json.md`（MIT），路徑改成本 skill 的位置。授權見 [third-party-licenses.md](third-party-licenses.md)。

`theme.json` 放在專案根目錄，可以從 `assets/explainer/theme.example.json` 複製起手。會讀這個檔的腳本有五支：

- `explainer_build.py captions`（`build` 的第一步）：字幕要宣告哪一種字型（舊專案的 `patch_captions.py` 也讀同一組欄位）。
- `preview_frames.py --frame`：worker 預覽單格時照它套色。
- `subset_fonts.py`：哪些字型要裁字瘦身。
- `theme.py`：三色、強調色與字型。
- `unify_frames.py`：補在中文字型後面的 Latin 字型，以及上下兩條細線的位置。

**這個檔一定要在建字幕（`explainer_build.py build` 或 `captions`）之前寫好。**

## 欄位

必填，四個都由 `theme.py` 讀：

- `bg`：背景色，例如 `"#121212"`。
- `fg`：主色，畫文字、線稿與細線。
- `accent`：強調色，只留給答案、結論、關鍵數字和章節卡。
- `source`：要被替換掉的「來源配色」，寫法見下一節。

建議填：

- `font`（`theme.py` 與 `explainer_build.py captions` 讀）：整支片唯一使用的字型；設了之後，每一格和字幕裡的文字都會改用它，字幕從一開始就宣告它。寫法如 `{"family": "GenSekiGothic", "weight": 700, "file": "GenSekiGothic2TW-B.otf"}`，字型檔放進 `assets/fonts/`。

選填：

- `accents`（`theme.py` 讀）：指定每一格裡哪些元素套強調色，寫法見本頁最後一節。
- `font_stacks`（`unify_frames.py` 讀）：worker 寫的中文字型後面，要接哪一個 Latin 字型，像 `{"NotoSansTC": "Hanken Grotesk"}`。
- `hairlines`（`unify_frames.py` 讀）：每一格上、下兩條細線放在哪裡，像 `{"bottom": "880px", "top": "3cqw"}`。
- `caption`（沒有 `font` 時 `explainer_build.py captions` 用它的 `cjk`／`cjk_file`；舊專案的 `patch_captions.py` 也讀）：套色以前字幕先宣告的字型，像 `{"latin": "Hanken Grotesk", "cjk": "GenSekiGothic", "weight": 700, "cjk_file": "GenSekiGothic2TW-B.otf"}`；指到的字型檔必須已經放在 `assets/fonts/`。只要有設 `font`，字幕最後仍會被換成 `font`。

## `source`：從 frame preset 的色票抄過來

worker 畫每一格時，用的是 `frame.md`（也就是選定的那個 frame preset）裡的色票；`theme.py` 會把這些色碼替換成三色：

- `ink`（陣列）→ 換成 `fg`：`frame.md` 色票中最主要的墨色，用於文字與線稿。
- `ink_rgb`（`"R,G,B"` 格式的字串）→ 換成 `fg` 的 rgba：同一個墨色拆成 RGB 三個數字，專門替換寫成 `rgba(R, G, B, α)` 的半透明格線。
- `paper`（陣列）→ 換成 `bg`：紙色與背景色，可能有兩、三種深淺。
- `ink_soft`（陣列，可省略）→ 換成 `fg` 和 `bg` 以 7:3 混出來的顏色：次要文字或比較淡的墨色。

範本裡是 `cobalt-grid` 的色票。換了 preset 就打開 `frame.md` 找它的色碼填進來。檢查方法：套色之後在每一格的 HTML 搜尋舊色碼，還找得到就是漏填。

另外兩件事 `theme.py` 會做、但容易忽略：

- **不在 `source` 裡的色碼原樣保留**。顏色本身是內容時（光譜、藍光紅光）可以直接寫，列在 `_dispatch_context.md` 讓每格用同一組值。
- **`#fff`（三位數白色）會被換成背景色**，要白色就用主色（ink）畫。同理，用 paper 填的東西最後是背景色：要發亮的太陽、燈用 ink 填，不然會變成黑色圓盤。

## `accents`：各格要強調的元素

以格的檔名當鍵（去掉 `.html`）；值底下分成四種模式，每種模式對應一串 CSS 選擇器：

- `block`：底色換成強調色、字改用背景色；適合章節卡與結論方塊。
- `fill`：只把底色換成強調色；給承載結論的那一條長條，或那一格方格。
- `text`：字變成強調色；用在大數字和答案。
- `stroke`：線條變成強調色；用在 SVG 的線或外框，例如斜邊。

最省事的寫法：`assets/explainer/dispatch_context.md` 已經要求 worker 在需要強調的元素上，依用途掛 `accent-block`、`accent-fill`，或是 `accent-text`、`accent-stroke` 其中一個 class（元素本身照樣用來源配色畫）。因此每一格的 `accents` 都能填同一組：

```json
"accents": {
  "02-squares": {
    "block": ["[class~=\"accent-block\"]"], "fill": ["[class~=\"accent-fill\"]"],
    "text": ["[class~=\"accent-text\"]"], "stroke": ["[class~=\"accent-stroke\"]"]
  }
}
```

若 id 的第一個字元是數字，CSS 選擇器得寫成 `[id="07-chap"]`，或是跳脫成 CSS 的 `#\30 7-chap`；寫進 JSON 字串時反斜線本身要再跳脫一次，檔案裡就是 `"#\\30 7-chap"`（兩個反斜線，不是四個）。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THEME_JSON_MD_D07B5BBF42

# code-animation-video/references/third-party-licenses.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/third-party-licenses.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/third-party-licenses.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THIRD_PARTY_LICENSES_MD_B6BFD13B0C'
# 第三方授權與出處

## 改編的內容（含在本 skill 裡）

A 模式的流程、品味規則、審查循環、媒體層、踩坑第 1–32 條，以及下列腳本，改編自 `mathruffian-dot` 的三個 repo：`claude-motion-explainer`、`claude-motion-explainer-images`、`claude-motion-explainer-video`（MIT）：

- 照原樣或小幅修改：`apply_shots.py`、`theme.py`、`patch_captions.py`、`unify_frames.py`、`subset_fonts.py`、`voice_meta.py`、`fix_voice.py`、`hw_check.py`、`sheet.py`、`find_images.py`、`codex_images.py`、`treat_images.py`、`place_media.py`、`ai_video.py`、`review_times.py`、`h3_runner.py`，以及 `assets/explainer/` 的範本（含 2026-11-23 加入的 3D 格範本 `three_scene.example.html`）與 `references/theme-json.md`。`references/threejs-frames.md` 是依上游 `references/threejs.md` 改寫的。
- 改寫：`fetch_fonts.py`（原為 `fetch_fonts.sh`，改成不寫死版本）、`narrate_lines.py`（取代 `edge_tts_voice.py`、`breeze_voice.py`、`tts_jobs.py`，改走共用 voice-reply）。
- 每支腳本的說明開頭寫了出處與本 skill 改了什麼。

其中 `motion-design` 與 `review-loop` 的內容，上游又改編自 `whaleyxbt/claude-motion`（MIT）。2026-11-29 直接比對 `whaleyxbt/claude-motion`（`6f80380`）後，另以自己的話補上 `motion-design.md`〈10. 聲音〉（取自原作 `sound-design` 的用法）、`threejs-frames.md` 第 13 條（取自原作 `web-sims` 與 `sims/README.md` 的踩坑），`check_render.py` 的 `waveform.png` 橘線參考原作 `scripts/wave.mjs` 的做法自己重寫，`place_media.py` 把圖說當純文字處理則是參考原作把字幕當純文字的修正；以上都沒有複製原作的程式碼。

2026-11-29（0.9.0）另外**照原樣複製**了原作的合成音效引擎：`scripts/sfx_engine/` 的 `__init__.py`、`synth.py`、`mix.py`、`loudness.py` 取自 `whaleyxbt/claude-motion` 的 `sfx/`（commit `6f80380`），程式內容沒有改，每個檔開頭加了註明出處的註解，原作的 `LICENSE` 一起放在同一個資料夾。原作的 cue sheet 執行器（`__main__.py`，會執行 Python 檔）與只給模擬用的 `dsp.py` 沒有收；命令列 `scripts/sfx_synth.py` 是本 skill 自己寫的，cue sheet 改用 JSON。`scripts/audio_probe.py` 的強拍與 drop 偵測參考原作 `sims/beats.py` 的思路（挑低頻起音最重的拍當小節起點、拿每小節能量和前四小節比），程式是配合本腳本既有的 100 格／秒包絡自己寫的，沒有複製。兩份授權原文如下。

### mathruffian-dot/claude-motion-explainer（-images、-video 相同）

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

### whaleyxbt/claude-motion（motion-design、review-loop 的原作；`scripts/sfx_engine/` 的來源）

```text
MIT License

Copyright (c) 2026 whaleyxbt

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

B 模式（單一主檔短片、歌詞 MV）的流程、腳本與起始專案是作者自己寫的。

`references/math-visuals.md` 的〈數學內容常用的動作〉與〈交片前的數學檢查〉，以及 `scripts/math_check.py` 的五個檢查欄位，參考 `mathruffian-dot/claude-video-specs`（MIT，Copyright (c) 2026 mathruffian-dot）的教學影片規範第 5、6 節，以自己的話改寫，沒有複製程式或原文（`math_check.py` 的紀錄、簽核與指紋比對是本 skill 自己寫的）；授權條款與上方 `mathruffian-dot/claude-motion-explainer` 那份 MIT 原文相同（Copyright (c) 2026 mathruffian-dot）。

## 依賴（不含在本 skill 裡，由使用者的電腦安裝或下載）

- [HyperFrames](https://github.com/heygen-com/hyperframes) CLI 與共用 `hyperframes` skill：Apache-2.0，HeyGen。CLI 經共用 skill 的 launcher（`scripts/plugin-cli.mjs`，同為 Apache-2.0）由 npm 下載執行，本 skill 用 `scripts/hf_cli.py` 呼叫它。A 模式的 frame preset（`FRAME.md`）與字幕皮膚（`caption-skin.html`）來自共用 skill 的 `assets/frame-presets/`，`explainer_build.py preset` 開專案時複製進影片專案，不複製進本 skill。
- 上游已退役的 `faceless-explainer` 工作流（Apache-2.0，最後一版 commit `207c8a4`，2026-10-21 由 `6882293` 移除）：本 skill 2026-11-29 起不再執行也不再快取它（`hf_official.py` 已退役）。`scripts/explainer_build.py` 是讀過那些腳本的行為後用自己的程式重寫的（字幕分組、組裝、轉場注入與驗證、長度同步、工作包），輸出的檔案格式與本 skill 其他腳本相容，沒有複製上游的程式碼或文字。它內建的備用字幕皮膚照 preset 皮膚的介面自己寫成（同樣的 class 名稱、保留位置與 CSS 變數，供 `theme.py` 與 runtime 辨認），轉場補間也是自己寫的。
- [GSAP](https://gsap.com)：每個 composition 從 CDN 載入，依 GSAP 的授權。
- 字型（SIL Open Font License 1.1，由 `fetch_fonts.py` 下載，授權檔一起放進 `assets/fonts/`）：[源石黑體 GenSeki Gothic](https://github.com/ButTaiwan/genseki-font)（ButTaiwan）；`@fontsource` 的 Newsreader、DM Mono、Hanken Grotesk；選用的 Noto Sans TC／Noto Serif TC（google/fonts）。B 模式 starter 從 Google Fonts 載入霞鶩文楷 TC 與 Noto Sans TC（OFL）。
- 旁白：共用 `voice-reply`（其中 edge-tts 是 GPL-3.0 的 Python 套件，呼叫 Microsoft 的線上語音服務；ElevenLabs 是付費服務；macOS 本機聲音（Apple 神經語音與 `say`）是系統內建），商用前請確認各服務條款。
- AI 影片：[MiniMax H3](https://github.com/MiniMax-AI/MiniMax-H3)，模型與輸出依 MiniMax H3 Community License（含使用限制與排除地區），使用前請讀；雲端 API 依 MiniMax 計費。[ComfyUI](https://github.com/Comfy-Org/ComfyUI)（GPL-3.0）是本機或 Colab 執行的一種方式。`h3_runner.py` 照 ComfyUI 官方「MiniMax H3 Reference to Video」模板組 workflow，預設使用 [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3) 的官方模型檔（不含在本 skill 裡）。
- 生成圖：各 Agent 原生的圖像工具，或 [Codex CLI](https://github.com/openai/codex) 內建的 image_gen；依各服務的使用政策。
- 照片：`find_images.py` 從 [Wikimedia Commons](https://commons.wikimedia.org) 取得，保留各自的授權（只收公有領域、CC0、CC BY、CC BY-SA）；每張的作者、授權、來源寫在專案的 `assets/images/web/CREDITS.md`，畫面上也要標。CC BY-SA 照片裁切或套色後仍是 CC BY-SA。

本 skill 不含任何產品 logo、照片或商標；範本裡只以文字提到上游範例片用過的檔名、授權與來源。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THIRD_PARTY_LICENSES_MD_B6BFD13B0C

# code-animation-video/references/threejs-frames.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/references/threejs-frames.md")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/references/threejs-frames.md" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THREEJS_FRAMES_MD_C031791AD5'
# 3D 格：在 A 模式裡用 three.js（2026-11-23 起）

通用的 HyperFrames × three.js 契約（照 `hf-seek` 畫、不用 `requestAnimationFrame`、資源先載好）以共用 `hyperframes` skill 的 [three.md](../../hyperframes/references/three.md) 為準（原本的 `three` skill 已併入那裡），本檔只補 A 模式實際會踩的接法。**和 three.md 衝突時（載入方式、色碼寫法、材質、可以跑的指令）一律以本檔與 `_dispatch_context.md` 為準**：A 模式用本機的傳統 script 版 `three.min.js`（不用 CDN ES module）、色碼寫字串（不寫 `0x` 數字）、材質用 Lambert；worker 只用 `preview_frames.py` 看自己的格，`lint`／`check` 由主控 Agent 在組裝後跑。範本：`assets/explainer/three_scene.example.html`（一顆傾斜的星球、一根粗地軸、一個跟著物體走的標籤，鏡頭往前推近）。來源與授權見 [third-party-licenses.md](third-party-licenses.md)。2026-11-23 本機用範本做過一次兩格小專案（3D 格從全片第 2 秒開始）：`hyperframes lint` 0 個錯誤（只有數字開頭 id 的警告，2D 格也一樣），`snapshot` 在全片 2.05 秒時畫面是這一格自己的開頭，標籤正常顯示；沒有做完整渲染。

## 什麼時候排成 3D 格

內容本身是空間關係、2D 線稿只能畫投影時才用；2D 講得清楚就留在 2D。不用另外問使用者，但在 `BRIEF.md`「自行決定」寫一句理由。

| 內容 | 為什麼要 3D |
| :-- | :-- |
| 地形、等高線、剖面 | 要教的就是「平面圖 ↔ 立體」怎麼互換 |
| 分子、晶格、DNA | 結構在空間裡，平面只剩投影 |
| 公轉、自轉、月相、四季 | 角度與相對位置要轉著看才懂 |
| 立體圖形的展開、截面、旋轉體 | 靠連續變形把平面和立體連起來 |
| 拋體、單擺、場線 | 先把整段軌跡算好，再依時間查表 |

在 `shots.json` 該格的 `note` 寫 `3D`，派工時這一格的 worker 才知道要讀本檔與 `hyperframes/references/three.md`。主控 Agent 在 `_dispatch_context.md` 填好 `<skill>`、`<skills root>` 兩個絕對路徑，worker 才找得到本檔與範本（範本不在專案裡）。

## 接法（每條都有人踩過）

1. **腳本放在這一格自己的 `<template>` 裡**：`<script src="assets/lib/three.min.js">` 寫在 `index.html` 的 `<head>` 會讓 lint 報 `missing_three_script`。用傳統 script 版（全域 `THREE`）：r149 是最後一個沒有棄用警告的版本；r150–r160 仍附 `build/three.min.js` 但會在 console 警告；r161 起只剩 ES module 與 CommonJS、沒有瀏覽器全域版（2026-11-23 以 jsDelivr 檔案清單查證）。取得方式（在暫存資料夾做，不要每次渲染去 CDN 抓）：

   ```bash
   npm pack three@0.149.0          # r149，相容上限，理由見下一句
   tar xzf three-0.149.0.tgz
   mkdir -p "$P/assets/lib" && cp package/build/three.min.js "$P/assets/lib/"
   shasum -a 256 "$P/assets/lib/three.min.js"   # 抄進 ASSETS.md，和字型一樣
   ```

   這是刻意保留的相容上限（理由：r161 起拿掉傳統 script 版，r150–r160 會在 console 印棄用警告），不是一般的版本釘選；**由主控 Agent 在派工前放好**（[explainer-workflow.md](explainer-workflow.md) §7），worker 不自己下載；抓「最新版」會拿到只有 ES module 的套件，載不起來。
2. **`hf-seek` 帶的是整支片的時間**：一格如果從第 2 秒開始，全片 2.5 秒時收到的是 2.5，不是 0.5。沒減掉的話，3D 動畫會從半途開始播。起點從 `index.html` 裡同一個 composition id、帶 `data-start` 屬性的宿主節點讀出來（範本裡的 `host` 變數），`renderAt` 第一行就減掉。只有整支片只有一格、從 0 開始時才看不出這個錯。
3. **每個可見狀態都只由這一格的時間算出來**：鏡頭、位置、透明度、顏色全在 `renderAt(t)` 裡重算。渲染時每一幀會亂序分給不同 worker，任何累加狀態都會錯。物理或粒子在載入時先算成陣列，亂數固定 seed。
4. **renderer 開 `preserveDrawingBuffer: true`、`alpha: true`、透明清除色**，底色交給頁面，三色主題才換得到。
5. **註冊兩件事**：`window.__hf.buildReady["<id>"]` 放一個「字型與幾何都準備好」的 promise；照常放一條長度等於這一格的 GSAP 時間軸到 `window.__timelines["<id>"]`。
6. **顏色一律寫 `"#rrggbb"` 字串**（`new THREE.Color("#3E7CC9")`），取自 `frame.md` 的來源色票。`theme.py` 是在檔案裡換色碼字串，`0x3E7CC9` 這種數字它看不到，換主題後 3D 會留在舊色。材質用 ink／ink-soft（會換成主色）；本身就是內容的顏色（例如橘色地軸）照寫，並列進 `_dispatch_context.md` 的內容色；強調色進不了 canvas，只能透過 `accent-*` class 給 HTML 標籤。
7. **要看得見的線用細圓柱**：WebGL 的線寬固定 1 px，1080p 上幾乎消失。段數多（等高線、軌跡）時用 `InstancedMesh`，每段一根圓柱，長度略放大一點蓋住接縫；上游一支片約 2,500 段，每幀重算矩陣仍順。
8. **標籤做成 HTML，不畫進 3D**：每幀把錨點 `project(camera)` 換成螢幕座標再設 `left`／`top`；投影後 `z ≥ 1`（跑到鏡頭後面）就隱藏。字級用 px（cqw 要有 container 祖先才準），不小於 32 px，避開字幕區。標籤用 `accent-*` class，`theme.py` 才會套強調色。格 id 以數字開頭（例如 `03-globe`），`#03-…`、`.03-…` 是無效的 CSS 選擇器，整條規則會被丟掉；一律用 `[id="…"]`、`[class~="…"]`（範本已這樣寫）。
9. **貼著曲面畫的線會陷進表面**：把曲面材質的 `polygonOffset` 打開（兩個參數都設 3 左右），再讓線離表面高出一點點。
10. **立體與平面互換**：幾何的 y 存真實數值（例如公尺），畫的時候改 `mesh.scale.y`（1 → 0）。法線會跟著縮放修正，壓平時光線變均勻，看起來就是一張地圖。高度有誇大，畫面上要寫「示意・高度放大 N 倍」。
11. **燈光與材質**：一盞偏暖的主光（左上）、一盞偏冷的輪廓光（後方）、一盞半球光；材質用 `MeshLambertMaterial`，沒有 GPU 時比 Standard 快很多。
12. **擠在一起的數字標籤**：放在線距最寬的那一側，上下錯開；重點標籤出現時先把其他標籤收掉，否則 `hyperframes check` 報文字重疊。
13. **自己寫 shader 時**：`pow()` 的底數先夾在 0 以上（`max(x, 0.0)`），負底數會算出 NaN，那幾個像素變黑；有加光暈（bloom）這類後製時，一個 NaN 會擴散成整格黑畫面（上游 `whaleyxbt/claude-motion` 的 sims 紀錄）。本檔預設用 Lambert 材質、不加後製，就是為了避開這類問題與金屬反光的白色亮紋；真的要用 Standard 材質，大面積表面把 `roughness` 設 0.45 以上。

## 鏡頭

- 每個鏡位寫成一組參數（俯角、方位角、距離、注視點、畫面偏移），轉場在兩組參數之間做緩動內插，時間點跟旁白的子句對齊（約 1.2–2.4 秒），停留時的漂移不超過約 4°。品味規則見 [motion-design.md](motion-design.md)〈3D 格〉。
- 正上方俯視（地圖）用 89° 多一點的俯角，剛好 90° 時 `lookAt` 會不穩。
- 旁邊要放字卡時，用 `camera.setViewOffset(W, H, 偏移, 0, W, H)` 把畫面推到一側，不要移動物體。

## 審查與渲染

- 3D 格的審查重點在 [review-loop.md](review-loop.md)〈3D 格〉：每一次鏡頭轉換都要截中間和結尾，不只截落定的畫面。
- 沒有獨立顯示卡也渲染得出來：Chrome 會改用軟體算 WebGL。時間估算見 [hardware.md](hardware.md)〈3D 格〉。
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_REFERENCES_THREEJS_FRAMES_MD_C031791AD5

# code-animation-video/scripts/ai_video.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/ai_video.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/ai_video.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AI_VIDEO_PY_F6BC462306'
"""AI video clips for an explainer: MiniMax H3 shot specs -> prompts -> clips -> visual check.

AI video is the default way to bring live footage into a film: it avoids the licensing problems of
stock or news footage. Each clip starts from a still (usually the matching Codex image) pinned as
its first frame, so the clip keeps the film's look.

Shot spec — <project>/assets/videos/gen/specs/<name>.json (keep specs OUTSIDE the clip folder):
{
  "duration": 5.0, "size": [1344, 768], "seed": 2026,
  "style": "a cinematic, photoreal night-time automotive commercial shot, ...",
  "setting": "a dark wet runway at night with small orange edge lights",
  "first_frame": "../../../images/gen/hover-jets.png",      # relative to the spec file
  "subjects": [{"key": "car", "desc": "a sleek unbranded electric hypercar, no badges or text"}],
  "shots": [{"camera": "The camera holds a static shot on a tripod.",
             "action": "The car hovers ... the jets stop, the car drops and lands ...", "at": null}],
  "soundscape": "A loud hiss of compressed air that sputters out, a heavy thump ...",
  "music": "N/A"
  # runner-specific extras pass through untouched (e.g. "draft": true for a fast mode)
}

  python3 ai_video.py prompt --project <dir> [--only v-landing]   # official H3 prompt -> <name>/prompt.txt (no GPU)
  python3 ai_video.py run    --project <dir> [--only v-landing]   # generate with the runner in video_config.json
  python3 ai_video.py check  --project <dir> [--only v-landing]   # probe + contact sheet of each clip

video_config.json (project root) — how THIS machine generates H3 clips. Placeholders: {spec} (spec JSON),
{out} (clip folder), {prompt} (<out>/prompt.txt, the official prompt), {first_frame} (absolute path of the
still, "" if none). The runner must leave <out>/clip.mp4 (H.264 MP4, any audio — it is muted when placed).
The reference runner h3_runner.py (next to this script) drives ComfyUI, local or remote:
  {"runner": ["python3", "<skill>/scripts/h3_runner.py", "{spec}", "--out", "{out}",
              "--prompt", "{prompt}", "--first-frame", "{first_frame}"]}
No runner: `prompt` still writes prompt.txt + the first frame path; generate by hand (e.g. ComfyUI's
official MiniMax H3 R2V template) and save the result as assets/videos/gen/<name>/clip.mp4.
The still does not have to exist yet: `prompt` and the cloud estimate only warn, so a clip can be
priced before any image credit is spent. Generating (`run`) needs it.

Built-in cloud runner (no GPU needed; MiniMax bills per second):
  python3 ai_video.py run --project <dir> --runner minimax-cloud            # estimate only
  python3 ai_video.py run --project <dir> --runner minimax-cloud --yes      # after the user agreed
It calls the media-asset-kit skill's minimax_h3.py in first-frame mode with this clip's prompt.txt;
without --yes that script only prices the job (exit 3) and spends nothing.

Built-in Apple Silicon runner (local, offline; needs media-asset-kit component h3local, 64 GB Mac):
  python3 ai_video.py run --project <dir> --runner h3local                  # time estimate only
  python3 ai_video.py run --project <dir> --runner h3local --yes            # generate, one clip at a time
It calls media-asset-kit's h3_local.py once per spec (duration -> --secs, size -> --size, seed -> --seed,
first_frame -> --first-frame, prompt.txt -> --prompt-file, "full14": true -> --full14; default DMAD 4 steps).
Every spec needs a first frame. The cost is time (measured on an M5 Pro 64 GB: 672x384 x 3 s about 4 min,
1344x768 about 3.5x that), so it prints an estimate and generates only with --yes. ComfyUI is started once,
kept up between clips and stopped at the end; a server that was already running is reused and left running.

Adapted from mathruffian-dot/claude-motion-explainer-video (MIT; cloud and local Mac runners added, check
uses the sibling sheet.py); see references/third-party-licenses.md.
"""
import argparse
import importlib.util
import json
import math
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

SECTIONS = ["subject_definitions", "summary", "retention_analysis", "detailed_description",
            "overall_soundscape", "non_diegetic_music"]


def build_prompt(spec):
    """MiniMax H3 Ref2VA prompt in the official six-section layout (first frame = <Picture 1>)."""
    subs = spec.get("subjects", [])
    has_first = bool(spec.get("first_frame"))
    defs = [f"<Subject {i + 1}> is {s['desc']}{', visible in <Picture 1>' if has_first and s.get('in_first_frame', True) else ''}."
            for i, s in enumerate(subs)]
    if has_first:
        defs.append("<Picture 1> is the first frame of [Shot 1], fixing the camera position, framing, set layout and lighting.")
    shots = spec["shots"]
    one = len(shots) == 1
    summary = (f"[keyframe completion] The target video is {'one continuous shot' if one else f'{len(shots)} shots'} "
               f"set in {spec.get('setting', 'the scene')}" + (", beginning from <Picture 1>." if has_first else "."))
    keep = [f"<Subject {i + 1}> (appears in [Shot 1]): fully_preserved - identity, shape, colour and materials are retained."
            for i in range(len(subs))]
    if has_first:
        keep.append("<Picture 1> ([Shot 1] first frame): fully_preserved - camera position, framing, set layout and lighting are retained.")
    desc = [f"The target video is in the style of {spec.get('style', 'a cinematic, photoreal shot')}."]
    for k, s in enumerate(shots):
        head = f"[Shot {k + 1}]"
        if k == 0 and has_first:
            head += " The shot begins from <Picture 1>."
        elif s.get("at") is not None:
            m, sec = divmod(float(s["at"]), 60)
            head += f" At {int(m):02d}:{sec:06.3f}, the camera cuts to a new view."
        names = " ".join(f"{subs[i]['desc'].split(',')[0][0].upper()}{subs[i]['desc'].split(',')[0][1:]} is <Subject {i + 1}>."
                         for i in range(len(subs))) if k == 0 else ""
        desc.append(" ".join(x for x in [head, names, s.get("camera", ""), s.get("action", "")] if x))
    body = {
        "subject_definitions": "\n".join(defs),
        "summary": summary,
        "retention_analysis": "\n".join(keep),
        "detailed_description": "\n".join(desc),
        "overall_soundscape": spec.get("soundscape", "Quiet ambient room tone."),
        "non_diegetic_music": spec.get("music", "N/A"),
    }
    return "\n\n".join(f"{k}:\n{body[k]}" for k in SECTIONS) + "\n"


def specs(project, only):
    d = project / "assets" / "videos" / "gen" / "specs"
    out = sorted(d.glob("*.json"))
    return [p for p in out if not only or p.stem in only]


def clip_dir(project, name):
    p = project / "assets" / "videos" / "gen" / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def cmd_prompt(project, only):
    for sp in specs(project, only):
        spec = json.loads(sp.read_text(encoding="utf-8"))
        if not 4 <= float(spec["duration"]) <= 15:
            print(f"! {sp.stem}: H3 clips are 4–15 s (got {spec['duration']})")
        ff = spec.get("first_frame")
        if ff and not (sp.parent / ff).exists():
            # the prompt only names <Picture 1>; the still is needed to generate, not to write or price
            print(f"! {sp.stem}: first frame not made yet: {(sp.parent / ff).resolve()} (needed before `run`)")
        out = clip_dir(project, sp.stem) / "prompt.txt"
        out.write_text(build_prompt(spec), encoding="utf-8")
        print(f"{sp.stem}: {out}" + (f"  (first frame {(sp.parent / ff).resolve()})" if ff else ""))


def minimax_cloud(project, only, yes, max_usd):
    tool = Path(__file__).resolve().parents[2] / "media-asset-kit" / "scripts" / "minimax_h3.py"
    if not tool.exists():
        sys.exit(f"media-asset-kit not installed ({tool}); install it or use video_config.json / prompt.txt by hand")
    for sp in specs(project, only):
        spec = json.loads(sp.read_text(encoding="utf-8"))
        out = clip_dir(project, sp.stem)
        if (out / "clip.mp4").exists():
            print(f"[skip] {sp.stem} (delete clip.mp4 to regenerate)")
            continue
        if not (out / "prompt.txt").exists():
            sys.exit(f"{sp.stem}: run `ai_video.py prompt` first")
        seconds = str(int(round(float(spec["duration"]))))
        ff = (sp.parent / spec["first_frame"]).resolve() if spec.get("first_frame") else None
        if ff and not ff.exists():
            if yes:
                sys.exit(f"{sp.stem}: first frame not found: {ff} — make the still before generating")
            # price the clip without the still: one input image, same length (minimax_h3.py estimate)
            print(f"[estimate] {sp.stem} (first frame not made yet: {ff})", flush=True)
            subprocess.run([sys.executable, str(tool), "estimate", "--duration", seconds, "--images", "1"],
                           stdin=subprocess.DEVNULL)
            print("  estimate only; make the first frame, show the price to the user, then rerun with --yes")
            continue
        cmd = [sys.executable, str(tool), "run", "--prompt-file", str(out / "prompt.txt"), "--out", str(out),
               "--duration", seconds, "--max-usd", str(max_usd)]
        if ff:
            cmd += ["--first-frame", str(ff)]
        w, h = (spec.get("size") or [16, 9])[:2]
        cmd += ["--ratio", "16:9" if w > h else ("9:16" if h > w else "1:1")]
        if yes:
            cmd.append("--yes")
        print(f"[{'run' if yes else 'estimate'}] {sp.stem}", flush=True)
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL)
        if not yes:
            print(f"  estimate only (exit {r.returncode}); show the price to the user, rerun with --yes after they agree")
        else:
            print(("[ok]   " if (out / "clip.mp4").exists() else "[fail] ") + str(out / "clip.mp4"))


H3_LOCAL = Path(__file__).resolve().parents[2] / "media-asset-kit" / "scripts" / "h3_local.py"
# measured on an Apple M5 Pro, 64 GB, DMAD 4 steps: 672x384 x 3 s about 4 min; 1344x768 (4x the pixels) about 3.5x
H3_LOCAL_MIN_PER_3S = 4.0
H3_LOCAL_BASE_PX = 672 * 384
H3_LOCAL_FULL_FACTOR = 3.5


def load_h3_local():
    """media-asset-kit's h3_local.py as a module (server_up / start_server / default_home / DMAD_LORA / PORT)."""
    if not H3_LOCAL.exists():
        sys.exit(f"STOP: media-asset-kit not installed ({H3_LOCAL}); install it, or use --runner minimax-cloud / "
                 "video_config.json / prompt.txt by hand")
    spec = importlib.util.spec_from_file_location("h3_local", H3_LOCAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def h3_local_root(h3):
    """The h3local install folder, or None when the component is missing (same check as h3_local.py)."""
    root = h3.default_home() / "h3"
    ok = (root / "venv" / "bin" / "python").exists() and (root / "ComfyUI" / "models" / "loras" / h3.DMAD_LORA).exists()
    return root if ok else None


def h3_local_size(spec):
    return [int(x) for x in (spec.get("size") or [1344, 768])[:2]]


def h3_local_minutes(secs, size, full14=False):
    """Rough wall-clock minutes for one clip on the measured Mac (frames ~ secs; time ~ pixels^0.9)."""
    scale = (size[0] * size[1] / H3_LOCAL_BASE_PX) ** (math.log(H3_LOCAL_FULL_FACTOR) / math.log(4))
    return H3_LOCAL_MIN_PER_3S * float(secs) / 3 * scale * (1.4 if full14 else 1)   # measured: 14 steps 365 s vs DMAD 4 steps 233-269 s at 672x384 x 3 s


def h3_local_cmd(sp, spec, out, keep_server=True):
    """h3_local.py arguments for one spec: the official prompt.txt, the first frame pinned at frame 0."""
    w, h = h3_local_size(spec)
    cmd = [sys.executable, str(H3_LOCAL), "--first-frame", str((sp.parent / spec["first_frame"]).resolve()),
           "--prompt-file", str(out / "prompt.txt"), "--secs", f"{float(spec['duration']):g}",
           "--size", str(w), str(h), "--out", str(out)]
    if spec.get("seed") is not None:
        cmd += ["--seed", str(int(spec["seed"]))]
    if spec.get("full14"):
        cmd.append("--full14")
    if keep_server:
        cmd.append("--keep-server")
    return cmd


def h3_local_run(project, only, yes):
    h3 = load_h3_local()
    root = h3_local_root(h3)
    if root is None:
        sys.exit("STOP: local H3 is not installed on this Mac. media-asset-kit `media_kit.py install h3local` lists the "
                 "download first (about 50 GB; add --yes after the user agrees); or use --runner minimax-cloud.")
    todo, total = [], 0.0
    for sp in specs(project, only):
        spec = json.loads(sp.read_text(encoding="utf-8"))
        out = clip_dir(project, sp.stem)
        if (out / "clip.mp4").exists():
            print(f"[skip] {sp.stem} (delete clip.mp4 to regenerate)")
            continue
        if not spec.get("first_frame"):
            sys.exit(f"STOP: {sp.stem} has no first_frame. Local H3 always starts from a still: make one in the film's "
                     "colours (image-generator) and set first_frame in the spec.")
        ff = (sp.parent / spec["first_frame"]).resolve()
        if not ff.exists():
            if yes:
                sys.exit(f"STOP: {sp.stem}: first frame not found: {ff} — make the still before generating")
            print(f"! {sp.stem}: first frame not made yet: {ff} (needed before --yes)")
        secs, size = float(spec["duration"]), h3_local_size(spec)
        if secs > 12:
            print(f"! {sp.stem}: {secs:g} s — local H3 works best at 4-12 s; longer clips drift and take much longer "
                  "(split it into two specs)")
        if size[0] % 32 or size[1] % 32:
            sys.exit(f"STOP: {sp.stem}: size {size[0]}x{size[1]} must be multiples of 32 (e.g. 672 384 or 1344 768)")
        mins = h3_local_minutes(secs, size, spec.get("full14"))
        total += mins
        print(f"[estimate] {sp.stem}: {secs:g} s {size[0]}x{size[1]} "
              f"{'14 steps' if spec.get('full14') else 'DMAD 4 steps'}, about {mins:.0f} min")
        todo.append((sp, spec, out))
    if not todo:
        return 0
    print(f"total about {total:.0f} min on this Mac, one clip at a time (measured on an M5 Pro 64 GB: 672x384 x 3 s "
          f"about 4 min, 1344x768 about {H3_LOCAL_FULL_FACTOR:g}x); nothing else heavy on the GPU meanwhile")
    if not yes:
        print("estimate only; tell the user how long it takes, then rerun with --yes")
        return 0
    started = None
    if h3.server_up():
        print(f"ComfyUI already running on 127.0.0.1:{h3.PORT}: reusing it and leaving it running")
    else:
        print(f"starting ComfyUI on 127.0.0.1:{h3.PORT} (stopped when this run ends)", flush=True)
        started = h3.start_server(root)
    old_term = signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))   # a killed run still stops ComfyUI
    failed = 0
    try:
        for sp, spec, out in todo:
            prompt = out / "prompt.txt"
            if not prompt.exists():
                prompt.write_text(build_prompt(spec), encoding="utf-8")
            print(f"[run] {sp.stem}", flush=True)
            t0 = time.time()
            r = subprocess.run(h3_local_cmd(sp, spec, out), stdin=subprocess.DEVNULL)
            ok = r.returncode == 0 and (out / "clip.mp4").exists()
            failed += not ok
            print(("[ok]   " if ok else "[fail] ") + f"{out / 'clip.mp4'}  {time.time() - t0:.0f}s", flush=True)
    finally:
        signal.signal(signal.SIGTERM, old_term)
        if started:
            started.terminate()
            try:
                started.wait(timeout=60)
            except subprocess.TimeoutExpired:
                started.kill()
            print("ComfyUI stopped")
    return 1 if failed else 0


def cmd_run(project, only, runner_name="config", yes=False, max_usd=2.0):
    if runner_name == "minimax-cloud":
        return minimax_cloud(project, only, yes, max_usd)
    if runner_name == "h3local":
        return h3_local_run(project, only, yes)
    cfg_path = project / "video_config.json"
    if not cfg_path.exists():
        sys.exit("no video_config.json — set a runner (see this script's help), use --runner minimax-cloud, "
                 "or generate by hand from prompt.txt")
    runner = json.loads(cfg_path.read_text(encoding="utf-8"))["runner"]
    for sp in specs(project, only):
        out = clip_dir(project, sp.stem)
        if (out / "clip.mp4").exists():
            print(f"[skip] {sp.stem} (delete clip.mp4 to regenerate)")
            continue
        spec = json.loads(sp.read_text(encoding="utf-8"))
        prompt = out / "prompt.txt"
        if not prompt.exists():
            prompt.write_text(build_prompt(spec), encoding="utf-8")
        ff = (sp.parent / spec["first_frame"]).resolve() if spec.get("first_frame") else ""
        if ff and not ff.exists():
            print(f"[fail] {sp.stem}: first frame not found: {ff} — make the still first")
            continue
        # runner contract: {spec} spec JSON, {out} clip folder (must end with clip.mp4 in it),
        # {prompt} the official six-section prompt, {first_frame} absolute path of the still ("" if none)
        cmd = [a.replace("{spec}", str(sp)).replace("{out}", str(out)).replace("{prompt}", str(prompt))
               .replace("{first_frame}", str(ff)) for a in runner]
        print(f"[run] {sp.stem}")
        with open(out / "gen.log", "w", encoding="utf-8") as log:
            subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        print(("[ok]   " if (out / "clip.mp4").exists() else "[fail] ") + str(out / "clip.mp4"))


def cmd_check(project, only):
    sheet = Path(__file__).resolve().parent / "sheet.py"
    for sp in specs(project, only):
        clip = project / "assets" / "videos" / "gen" / sp.stem / "clip.mp4"
        if not clip.exists():
            print(f"[missing] {clip}")
            continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                    "default=nw=1:nk=1", str(clip)], capture_output=True, text=True).stdout.strip())
        wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip()
        print(f"{sp.stem}: {dur:.2f}s {wh}")
        if sheet.exists() and shutil.which("ffmpeg"):
            step = max(0.2, (dur - 0.4) / 7)
            subprocess.run([sys.executable, str(sheet), "--video", str(clip), "--from", "0.2", "--to", f"{dur - 0.2:.2f}",
                            "--every", f"{step:.2f}", "--out", str(clip.parent), "--name", "check", "--width", "480"])
    print("Look at every check-1.png: morphing objects, extra wheels/limbs, text or logos, warping. Re-roll a bad clip "
          "with a new seed (delete its clip.mp4) — never ship one you have not looked at.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["prompt", "run", "check"])
    ap.add_argument("--project", default=".")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--runner", choices=["config", "minimax-cloud", "h3local"], default="config",
                    help="run: video_config.json runner (default), the media-asset-kit cloud API, "
                         "or local H3 on an Apple Silicon Mac (media-asset-kit h3local)")
    ap.add_argument("--yes", action="store_true",
                    help="run --runner minimax-cloud / h3local: spend money / machine time after the user agreed")
    ap.add_argument("--max-usd", type=float, default=2.0, help="run --runner minimax-cloud: cap per clip")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    if a.cmd == "run":
        sys.exit(cmd_run(project, a.only, a.runner, a.yes, a.max_usd) or 0)
    else:
        {"prompt": cmd_prompt, "check": cmd_check}[a.cmd](project, a.only)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AI_VIDEO_PY_F6BC462306

# code-animation-video/scripts/apply_shots.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/apply_shots.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/apply_shots.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_APPLY_SHOTS_PY_E4A59D8FC8'
"""Turn shots.json into each frame's timed Scene lines (and metadata lines) inside STORYBOARD.md.

Shots are authored per narration clause (an index into audio_meta.json voices[].words), so every
reveal lands on the clause that names it (the voice is the clock). This turns them into
real-second Scene windows plus the frame's metadata lines, which explainer_build.py packets copies
into each frame's work packet. Re-run after any narration change.

shots.json:
{
  "3": {
    "device": "one diagram that grows",          # how the frame explains (hyperframes
                                                 #   references/types/explainer.md "Devices that explain")
    "motion": "path draw-on, then a count-up",   # the moves, in hyperframes references/motion.md terms
    "note": "cutaway diagram built layer by layer",   # "3D" / "math" route the frame to those kits
    "focal": "...", "roles": "...", "sfx": "...",
    "reads": "...", "sound": "...",              # optional: storyboard-format.md's two film-plan keys
    "scenes": [[0, "what is on screen / what moves"], [2, "..."], ...]   # [clause index, text]
  }, ...
}
"blueprint" and "rules" (ids from the retired hyperframes-animation skill) are still copied as plain
notes when an old shots.json has them; nothing looks them up any more.

Frames are found with the same reader as explainer_build.py (`## Frame N — title`, `## Frame N: title`,
`## Frame N - title`, `## Scene N …`, at H2 or H3; a section ends at the next heading of its level or
higher, so a `## Notes` after the last frame stays untouched). On every run the lines this script owns
are replaced: device, motion, focal, roles, sfx, blueprint, rules, the Shot note and the Scene lines.
`reads` and `sound` are storyboard keys (see the storyboard-format reference of the shared skill):
a hand-written one is kept unless shots.json gives that frame its own value.
  python3 apply_shots.py --project <dir>

Adapted from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

sys.path.insert(0, str(Path(__file__).resolve().parent))
from explainer_build import META, parse_storyboard  # noqa: E402  one storyboard reader for the whole skill

KEYS = ("device", "motion", "focal", "roles", "reads", "sound", "sfx", "blueprint", "rules")
OWNED = {"device", "motion", "focal", "roles", "sfx", "blueprint", "rules"}
SHARED = {"reads", "sound"}
OURS = re.compile(r"^(Shot note:|Scene \d+ \()")


def stop(message):
    sys.exit(f"STOP: {message}")


def scene_lines(n, spec, voice):
    words, dur = voice.get("words") or [], voice.get("duration_s")
    scenes = spec.get("scenes") or []
    if not scenes:
        stop(f"shots.json frame {n} has no scenes")
    if not words or dur is None:
        stop(f"audio_meta.json has no clauses or duration_s for frame {n}; run voice_meta.py")
    cues = [c[0] for c in scenes]
    if any(not isinstance(c, int) or c < 0 or c >= len(words) for c in cues):
        stop(f"frame {n}: scene cues {cues} must be clause numbers 0–{len(words) - 1}")
    if cues != sorted(cues):
        stop(f"frame {n}: scene cues {cues} must go forward")
    out = []
    for k, (i, text) in enumerate(scenes):
        t0 = 0.0 if k == 0 else words[i]["start"]
        t1 = words[scenes[k + 1][0]]["start"] if k + 1 < len(scenes) else dur
        out.append(f"Scene {k + 1} ({t0:.1f}–{t1:.1f}s) [VO: 「{words[i]['text']}」]: {text}")
    return out


def rewrite(section, spec, scenes):
    """The frame's lines below its heading, with this script's lines replaced."""
    keep = []
    for line in section:
        meta = META.match(line)
        key = meta.group(1).lower() if meta else None
        if key in OWNED or (key in SHARED and spec.get(key)) or OURS.match(line):
            continue
        keep.append(line)
    metas = [i for i, line in enumerate(keep) if META.match(line)]
    at = metas[-1] + 1 if metas else 0
    keep[at:at] = [f"- {k}: {spec[k]}" for k in KEYS if spec.get(k)]
    while keep and not keep[-1].strip():
        keep.pop()
    tail = [""] + ([f"Shot note: {spec['note']}"] if spec.get("note") else []) + scenes
    return keep + tail + [""]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    shots = {k: v for k, v in json.loads((project / "shots.json").read_text(encoding="utf-8")).items()
             if not k.startswith("_")}
    meta = json.loads((project / "audio_meta.json").read_text(encoding="utf-8"))
    voices = {int(v["frame"]): v for v in meta.get("voices", [])}
    sb_path = project / "STORYBOARD.md"
    text = sb_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    _, frames = parse_storyboard(text)
    by_number = {f["number"]: f for f in frames if f["number"] is not None}
    jobs = []
    for key, spec in shots.items():
        if not str(key).isdigit():
            stop(f"shots.json key {key!r} is not a frame number")
        n = int(key)
        if n not in by_number:
            stop(f"shots.json frame {n}: STORYBOARD.md has no `## Frame {n}` section")
        if n not in voices:
            stop(f"audio_meta.json has no narration for frame {n}; run voice_meta.py")
        jobs.append((by_number[n], spec, scene_lines(n, spec, voices[n])))
    for frame, spec, scenes in sorted(jobs, key=lambda j: j[0]["first"], reverse=True):  # bottom-up keeps indexes
        lo, hi = frame["first"] + 1, frame["last"] + 1
        lines[lo:hi] = rewrite(lines[lo:hi], spec, scenes)
    sb_path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
    print("shot sequences written for frames", ", ".join(shots))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_APPLY_SHOTS_PY_E4A59D8FC8

# code-animation-video/scripts/audio_probe.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/audio_probe.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/audio_probe.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AUDIO_PROBE_PY_1BF9EC7463'
#!/usr/bin/env python3
"""Measure an audio file before any picture is timed to it.

Reports the real duration, stream format, leading/trailing silence, a coarse
loudness curve, low/high energy blocks, and a tempo estimate with beat times,
downbeats (the first beat of each bar) and the drop (the bar where the energy
jumps up and stays up). Everything except the duration is an estimate: confirm
section boundaries by listening or against STT timestamps before treating them
as facts.

The downbeat and drop step starts from the idea of whaleyxbt/claude-motion
`sims/beats.py` (MIT): pick the beat phase with the most low-band attack, then
compare each bar's energy with the four bars before it. The code here is
written for this script's own 100 frames/s envelope, not copied, and adds two
more cues (backbeat snare/hat energy on beats 2 and 4, and sustained energy
step-ups at section starts) plus a `downbeat_confidence` that says when the
cues cannot tell the bar phase apart (for example a kick on every beat).

Feed the result to the render check (B mode, cut on the music):

    check_render.py final.mp4 --audio song.wav \
        --beats "$(audio_probe.py song.wav --print-beats downbeats+drop)"

Needs only Python 3.9+ and ffmpeg/ffprobe on PATH.
"""

from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

ANALYSIS_RATE = 8000  # Hz, mono; plenty for loudness and onset envelopes
LOW_CUTOFF_HZ = 140.0  # kick drum and bass live below this
BEATS_PER_BAR = 4
DROP_MIN_JUMP = 0.12  # bar energy (0..1 of the loudest bar) must rise at least this much
HIGH_CUTOFF_HZ = 1500.0  # snare and hats: what is left above this after removing the low part
RHYTHM_MIN_MARGIN = 0.15  # relative kick/backbeat difference that counts as a real bar accent
RISE_MIN = math.log(1.5)  # a sustained step-up of at least 1.5x beat energy counts as a section start
ATTACK_FRAMES = 10  # 100 ms after a beat: where its kick or snare energy is measured
PRINT_CHOICES = ("beats", "downbeats", "drop", "downbeats+drop")


def require(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        sys.exit(f"STOP: {tool} not found on PATH")
    return path


def ffprobe(path: Path) -> dict:
    out = subprocess.run(
        [require("ffprobe"), "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode:
        sys.exit(f"STOP: ffprobe failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def decode_mono(path: Path) -> array:
    proc = subprocess.run(
        [require("ffmpeg"), "-v", "error", "-i", str(path), "-vn", "-ac", "1",
         "-ar", str(ANALYSIS_RATE), "-f", "s16le", "-"],
        capture_output=True, check=False,
    )
    if proc.returncode:
        sys.exit(f"STOP: ffmpeg decode failed: {proc.stderr.decode(errors='replace').strip()}")
    samples = array("h")
    samples.frombytes(proc.stdout[: len(proc.stdout) // 2 * 2])
    if sys.byteorder == "big":
        samples.byteswap()
    return samples


def rms_db(samples: array, start: int, end: int) -> float:
    if end <= start:
        return -120.0
    acc = 0
    for i in range(start, end):
        v = samples[i]
        acc += v * v
    rms = math.sqrt(acc / (end - start)) / 32768.0
    return 20 * math.log10(rms) if rms > 0 else -120.0


def loudness_curve(samples: array, window: float) -> list[float]:
    step = max(1, int(window * ANALYSIS_RATE))
    return [rms_db(samples, i, min(i + step, len(samples))) for i in range(0, len(samples), step)]


def silences(curve: list[float], window: float, threshold: float, min_len: float) -> list[dict]:
    found, start = [], None
    for idx, level in enumerate(curve + [0.0]):
        quiet = level < threshold and idx < len(curve)
        if quiet and start is None:
            start = idx
        elif not quiet and start is not None:
            if (idx - start) * window >= min_len:
                found.append({"start": round(start * window, 2), "end": round(idx * window, 2)})
            start = None
    return found


def energy_blocks(curve: list[float], window: float, smooth_s: float, min_block_s: float) -> list[dict]:
    """Split the track into low/high energy blocks around its median loudness."""
    audible = [v for v in curve if v > -60]
    if not audible:
        return []
    median = sorted(audible)[len(audible) // 2]
    half = max(1, int(smooth_s / window / 2))
    smooth = []
    for i in range(len(curve)):
        part = curve[max(0, i - half): i + half + 1]
        smooth.append(sum(part) / len(part))
    labels = ["high" if v >= median else "low" for v in smooth]
    blocks: list[dict] = []
    for i, label in enumerate(labels):
        if blocks and blocks[-1]["level"] == label:
            blocks[-1]["end_idx"] = i + 1
        else:
            blocks.append({"level": label, "start_idx": i, "end_idx": i + 1})
    min_len = max(1, int(min_block_s / window))
    merged: list[dict] = []
    for block in blocks:
        if merged and (block["end_idx"] - block["start_idx"] < min_len or block["level"] == merged[-1]["level"]):
            merged[-1]["end_idx"] = block["end_idx"]
        else:
            merged.append(dict(block))
    result = []
    for block in merged:
        part = curve[block["start_idx"]: block["end_idx"]]
        result.append({
            "start": round(block["start_idx"] * window, 2),
            "end": round(block["end_idx"] * window, 2),
            "level": block["level"],
            "mean_db": round(sum(part) / len(part), 1),
        })
    return result


def lowpass(samples, cutoff: float = LOW_CUTOFF_HZ, passes: int = 2) -> list[float]:
    """One-pole low-pass run `passes` times (about 6 dB/octave each): keeps kick and bass."""
    alpha = 1 - math.exp(-2 * math.pi * cutoff / ANALYSIS_RATE)
    out = [float(v) for v in samples]
    for _ in range(passes):
        state = 0.0
        for i, v in enumerate(out):
            state += alpha * (v - state)
            out[i] = state
    return out


def highpass(samples, cutoff: float = HIGH_CUTOFF_HZ) -> list[float]:
    """Signal minus its low-passed copy: keeps snare and hats, drops kick and bass."""
    low = lowpass(samples, cutoff=cutoff, passes=1)
    return [float(v) - w for v, w in zip(samples, low)]


def onset_envelope(samples) -> tuple[list[float], list[float]]:
    """(onset, energy) at 100 frames/s: rise of log energy between frames, and mean energy per frame."""
    hop = ANALYSIS_RATE // 100
    win = 2 * hop
    onset: list[float] = []
    energy: list[float] = []
    prev = None
    for i in range(0, len(samples) - win, hop):
        acc = 0.0
        for j in range(i, i + win):
            v = samples[j]
            acc += v * v
        energy.append(acc / win)
        level = math.log(acc / win + 1e-3)
        onset.append(max(0.0, level - prev) if prev is not None else 0.0)
        prev = level
    return onset, energy


def _mean(values) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def _relative(per_phase: list[float]) -> list[float]:
    """Each phase's value minus the mean of all phases, as a share of that mean."""
    centre = _mean(per_phase)
    if centre <= 1e-9:
        return [0.0] * len(per_phase)
    return [(v - centre) / centre for v in per_phase]


def downbeat_phase(beats: list[int], low_onset: list[float], energy: list[float],
                   high_onset: list[float] | None = None, low_energy: list[float] | None = None,
                   high_energy: list[float] | None = None) -> dict:
    """Choose which of the four beat phases starts the bar, and say how sure that is.

    Three cues, each averaged per phase so a phase with one beat more is not favoured:
    - kick: mean low-band energy in the first 100 ms of the phase's beats (or, without
      `low_energy`, the low-band onset peak);
    - backbeat: mean high-band (snare/hat) energy on beats 2 and 4 minus beats 1 and 3
      (or, without `high_energy`, the high-band onset peak);
    - rise: the largest sustained energy step-up landing on the phase (section starts
      such as a drop begin on beat 1). Step-up = the lower of the two beats from here
      over the higher of the two beats before, in log energy, after dividing each beat
      by the track's median accent for its grid slot so groove accents cancel.
    Kick and backbeat repeat every half bar in a "kick 1 and 3, snare 2 and 4" groove
    and are flat when every beat has the same kick; only a rise can then pick the bar.
    Confidence: high when the kick/backbeat cues separate the chosen phase from the
    runner-up, or two or more step-ups all agree; medium when one step-up alone decides
    (the drop then places the downbeats, so it cannot also confirm them); low otherwise
    or when the cues disagree.
    """
    n = BEATS_PER_BAR

    def peak(env: list[float], frame: int) -> float:
        return max(env[max(0, frame - 2): frame + 3] or [0.0])

    def hit(env: list[float], frame: int) -> float:
        return _mean(env[frame: frame + ATTACK_FRAMES])

    def per_phase(env: list[float], measure) -> list[float]:
        return [_mean(measure(env, b) for b in beats[p::n]) for p in range(n)]

    low = per_phase(low_energy, hit) if low_energy else per_phase(low_onset, peak)
    kick = _relative(low)
    if high_energy or high_onset:
        high = per_phase(high_energy, hit) if high_energy else per_phase(high_onset, peak)
        level = _mean(high)
        back = [((high[(p + 1) % n] + high[(p + 3) % n]) - (high[p] + high[(p + 2) % n])) / 2 / level
                if level > 1e-9 else 0.0 for p in range(n)]
    else:
        back = [0.0] * n
    rhythm = [k + b for k, b in zip(kick, back)]

    period = (beats[-1] - beats[0]) // max(1, len(beats) - 1)
    spans = list(zip(beats, beats[1:] + [beats[-1] + period]))
    # stop one frame short of the next beat: that frame's window already reaches into its attack
    beat_energy = [_mean(energy[a:max(a + 1, b - 1)]) for a, b in spans]
    # divide out the groove (kick beats are louder than snare beats) so only section changes step up;
    # the profile is per grid slot i % 4, which does not depend on which slot is beat 1
    groove = []
    for slot in range(n):
        shares = []
        for i in range(slot, len(beat_energy), n):
            block = beat_energy[i - slot: i - slot + n]
            if len(block) == n and _mean(block) > 0:
                shares.append(beat_energy[i] / _mean(block))
        groove.append(sorted(shares)[len(shares) // 2] if shares else 1.0)
    beat_energy = [v / (groove[i % n] or 1.0) for i, v in enumerate(beat_energy)]
    rise = [0.0] * n
    events: list[tuple[int, float]] = []  # (beat index, step-up) at or above RISE_MIN
    for i in range(2, len(beats) - 1):
        before = max(beat_energy[i - 2], beat_energy[i - 1])
        after = min(beat_energy[i], beat_energy[i + 1])
        step = math.log((after + 1e-6) / (before + 1e-6))
        rise[i % n] = max(rise[i % n], step)
        if step >= RISE_MIN:
            events.append((i, step))
    rise = [max(0.0, v) for v in rise]

    score = [r + e for r, e in zip(rhythm, rise)]
    order = sorted(range(n), key=lambda p: score[p], reverse=True)
    best, runner = order[0], order[1]
    margin_rhythm = rhythm[best] - rhythm[runner]
    margin_rise = rise[best] - rise[runner]
    on_best = [i for i, _ in events if i % n == best]
    elsewhere = [i for i, _ in events if i % n != best]
    if margin_rhythm <= -RHYTHM_MIN_MARGIN or margin_rise <= -RISE_MIN:
        confidence, cue = "low", "cues disagree"
    elif margin_rhythm >= RHYTHM_MIN_MARGIN:
        confidence, cue = "high", "kick/backbeat accent"
    elif margin_rise >= RISE_MIN and len(on_best) >= 2 and not elsewhere:
        confidence, cue = "high", f"{len(on_best)} energy step-ups"
    elif margin_rise >= RISE_MIN:
        confidence, cue = "medium", "one energy step-up only"
    else:
        confidence, cue = "low", "no cue tells the bar phase apart"
    return {
        "phase": best,
        "confidence": confidence,
        "cue": cue,
        "scores": [round(v, 3) for v in score],
        "margin": round(score[best] - score[runner], 3),
    }


def downbeats_and_drop(beats: list[int], low_onset: list[float], energy: list[float],
                       high_onset: list[float] | None = None, low_energy: list[float] | None = None,
                       high_energy: list[float] | None = None) -> dict:
    """Downbeat frames, per-bar energy (0..1) and the drop frame from a beat grid in frames.

    Downbeat: the bar phase from `downbeat_phase` (kick, backbeat and energy step-ups,
    with a confidence). Drop: the bar whose energy, held for two bars, rises most above
    the mean of the four bars before it; ignored below DROP_MIN_JUMP.
    """
    result = {"downbeats": [], "bar_energy": [], "drop": None, "drop_jump": 0.0,
              "downbeat_confidence": None, "downbeat_cue": None, "downbeat_margin": 0.0}
    if len(beats) < 2 * BEATS_PER_BAR:
        return result

    choice = downbeat_phase(beats, low_onset, energy, high_onset, low_energy, high_energy)
    downs = beats[choice["phase"]::BEATS_PER_BAR]
    result.update(downbeats=downs, downbeat_confidence=choice["confidence"],
                  downbeat_cue=choice["cue"], downbeat_margin=choice["margin"])
    bars = []
    for a, b in zip(downs, downs[1:]):
        part = energy[a:b]
        bars.append(math.sqrt(sum(part) / len(part)) if part else 0.0)
    loudest = max(bars or [0.0]) or 1.0
    bars = [v / loudest for v in bars]
    result["bar_energy"] = bars
    best_bar, best_jump = None, 0.0
    for b in range(4, len(bars) - 1):
        jump = min(bars[b:b + 2]) - sum(bars[b - 4:b]) / 4
        if jump > best_jump:
            best_bar, best_jump = b, jump
    result["drop_jump"] = best_jump
    if best_bar is not None and best_jump >= DROP_MIN_JUMP:
        result["drop"] = downs[best_bar]
    return result


def beats_csv(tempo: dict, which: str) -> str:
    """Comma-separated times for check_render.py --beats."""
    times: list[float] = []
    if which == "beats":
        times = tempo.get("beat_times", [])
    if which in ("downbeats", "downbeats+drop"):
        times = list(tempo.get("downbeat_times", []))
    if which in ("drop", "downbeats+drop") and tempo.get("drop_s") is not None:
        times = sorted(set(times) | {tempo["drop_s"]})
    return ",".join(f"{v:g}" for v in times)


def tempo_and_beats(samples, duration: float, low_band=None, high_band=None) -> dict:
    """Autocorrelate a log-energy onset envelope (100 frames/s), 60-180 BPM.

    Each candidate period also scores its 2x and 3x multiples, and a broad
    prior centred on 110 BPM breaks ties between half and double tempo.
    `low_band` (the samples through `lowpass`) and `high_band` (through
    `highpass`) find downbeats and the drop; they are computed here when not given.
    """
    env, energy = onset_envelope(samples)
    if len(env) < 400:
        return {"tempo_bpm_estimate": None, "beat_times": [], "downbeat_times": [], "drop_s": None,
                "note": "too short for a tempo estimate"}
    raw_onset = env
    mean = sum(env) / len(env)
    env = [v - mean for v in env]
    size = len(env)
    cache: dict[int, float] = {}

    def corr(lag: int) -> float:
        if lag >= size:
            return 0.0
        if lag not in cache:
            cache[lag] = sum(env[i] * env[i - lag] for i in range(lag, size)) / (size - lag)
        return cache[lag]

    best_lag, best_score = None, -1e30
    for lag in range(33, 101):  # 180 BPM .. 60 BPM at 100 frames/s
        prior = math.exp(-0.5 * (math.log2(6000 / lag / 110) / 0.9) ** 2)
        score = (corr(lag) + 0.5 * corr(2 * lag) + 0.25 * corr(3 * lag)) * prior
        if score > best_score:
            best_lag, best_score = lag, score
    if not best_lag:
        return {"tempo_bpm_estimate": None, "beat_times": [], "downbeat_times": [], "drop_s": None,
                "note": "no periodicity found"}
    best_phase, phase_score = 0, -1e30
    for phase in range(best_lag):
        score = sum(env[i] for i in range(phase, len(env), best_lag))
        if score > phase_score:
            best_phase, phase_score = phase, score
    beat_frames = [i for i in range(best_phase, len(env), best_lag) if i / 100 <= duration]
    low_onset, low_energy = onset_envelope(lowpass(samples) if low_band is None else low_band)
    high_onset, high_energy = onset_envelope(highpass(samples) if high_band is None else high_band)
    bars = downbeats_and_drop(beat_frames, low_onset or raw_onset, energy, high_onset or None,
                              low_energy or None, high_energy or None)
    note = ("estimate from an energy-onset envelope; half or double tempo is common; downbeats "
            "assume 4 beats a bar; drop is null when no bar rises clearly above the four before it")
    if bars["downbeat_confidence"] in ("low", "medium"):
        note = (f"WARNING: downbeat_confidence is {bars['downbeat_confidence']} ({bars['downbeat_cue']}); "
                "the downbeats and drop may be off by one to three beats. Listen and confirm beat 1 "
                "before cutting on downbeat_times or drop_s. ") + note
    return {
        "tempo_bpm_estimate": round(6000 / best_lag, 1),
        "beat_period_s": round(best_lag / 100, 2),
        "beat_times": [round(i / 100, 2) for i in beat_frames],
        "downbeat_times": [round(i / 100, 2) for i in bars["downbeats"]],
        "bar_energy": [round(v, 3) for v in bars["bar_energy"]],
        "drop_s": round(bars["drop"] / 100, 2) if bars["drop"] is not None else None,
        "drop_jump": round(bars["drop_jump"], 3),
        "downbeat_confidence": bars["downbeat_confidence"],
        "downbeat_cue": bars["downbeat_cue"],
        "downbeat_margin": bars["downbeat_margin"],
        "note": note,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, help="write the full report as JSON")
    parser.add_argument("--window", type=float, default=0.5, help="loudness window in seconds")
    parser.add_argument("--silence-db", type=float, default=-45.0)
    parser.add_argument("--min-silence", type=float, default=0.4)
    parser.add_argument("--no-tempo", action="store_true", help="skip the tempo estimate")
    parser.add_argument("--print-beats", choices=PRINT_CHOICES,
                        help="print only comma-separated times (for check_render.py --beats) and exit")
    args = parser.parse_args()
    if args.print_beats and args.no_tempo:
        sys.exit("STOP: --print-beats needs the tempo step; drop --no-tempo")
    if not args.audio.is_file():
        sys.exit(f"STOP: audio file not found: {args.audio}")

    meta = ffprobe(args.audio)
    audio_streams = [s for s in meta.get("streams", []) if s.get("codec_type") == "audio"]
    if not audio_streams:
        sys.exit("STOP: no audio stream in this file")
    stream = audio_streams[0]
    duration = float(meta["format"].get("duration") or stream.get("duration") or 0)

    samples = decode_mono(args.audio)
    curve = loudness_curve(samples, args.window)
    quiet = silences(curve, args.window, args.silence_db, args.min_silence)
    for span in quiet:  # the last window can run past the end of the file
        span["end"] = round(min(span["end"], duration), 2)
    audible = [i for i, v in enumerate(curve) if v >= args.silence_db]
    first_sound = round(audible[0] * args.window, 2) if audible else None
    last_sound = round(min(duration, (audible[-1] + 1) * args.window), 2) if audible else None

    report = {
        "file": str(args.audio),
        "duration_s": round(duration, 3),
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream.get("sample_rate", 0)),
        "channels": stream.get("channels"),
        "first_sound_s": first_sound,
        "last_sound_s": last_sound,
        "silences": quiet,
        "energy_blocks": energy_blocks(curve, args.window, smooth_s=4.0, min_block_s=6.0),
        "loudness_window_s": args.window,
        "loudness_db": [round(v, 1) for v in curve],
    }
    if not args.no_tempo:
        report["tempo"] = tempo_and_beats(samples, duration)
        report["check_render_beats"] = beats_csv(report["tempo"], "downbeats+drop")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.print_beats:
        print(beats_csv(report["tempo"], args.print_beats))
        return 0

    print(f"duration_s={report['duration_s']} codec={report['codec']} "
          f"sample_rate={report['sample_rate']} channels={report['channels']}")
    print(f"first_sound_s={first_sound} last_sound_s={last_sound}")
    for s in quiet:
        print(f"silence {s['start']:>7.2f} - {s['end']:>7.2f}")
    for b in report["energy_blocks"]:
        print(f"energy  {b['start']:>7.2f} - {b['end']:>7.2f}  {b['level']:<4} {b['mean_db']} dB")
    tempo = report.get("tempo")
    if tempo:
        print(f"tempo_bpm_estimate={tempo.get('tempo_bpm_estimate')} beats={len(tempo.get('beat_times', []))}")
        print(f"downbeats={len(tempo.get('downbeat_times', []))} drop_s={tempo.get('drop_s')} "
              f"downbeat_confidence={tempo.get('downbeat_confidence')} ({tempo.get('downbeat_cue')})")
        if tempo.get("downbeat_confidence") in ("low", "medium"):
            print(f"WARNING: downbeat_confidence={tempo['downbeat_confidence']}: listen and confirm beat 1 "
                  "before cutting on the downbeats or the drop", file=sys.stderr)
        print(f"check_render_beats={report['check_render_beats']}")
    print("NOTE: only duration is measured exactly; sections and tempo are estimates to confirm.")
    if args.out:
        print(f"report={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_AUDIO_PROBE_PY_1BF9EC7463

# code-animation-video/scripts/check_render.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/check_render.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/check_render.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CHECK_RENDER_PY_50C0E10D81'
#!/usr/bin/env python3
"""Check a rendered MP4 with measurements instead of impressions.

Hard checks (exit 1): playable video stream, expected size/fps/codec, an audio
stream unless --silent, picture length matching the source audio, no audio cut
before the source ends, and no long black stretch.
Reported for review: shorter black frames, static stretches where nothing
moves, near-blank pictures above the caption band (a transition covering a
section start), long silences, clipping, and a spot-check contact sheet of the
opening, quarter points, transitions and ending.

freezedetect looks at the whole picture, so a stretch where only small elements
move (a few 8 px dots flying out) also counts as frozen. Each such stretch is
re-measured above the caption band: when consecutive frames still differ by a
clear pixel step (median >= --motion-step), it is listed as small_motion_intervals
with a spot frame in its middle, not as a warning. Compression noise on a truly
still picture stays well below the step (measured 0-14 against 105-111 for the
moving dots).

--loudness (narrated explainers) also measures integrated loudness and true peak
(EBU R128) against a target, default -14 LUFS +/-1 LU and true peak <= -1 dBFS. Leave it
off for a user's own song: its loudness is not ours to change.

With an audio stream it also draws waveform.png: the whole soundtrack on the picture's time
scale, a faint line every second (every 5/10 s on long films), and a coral line at every
--transitions and --beats time (the moments a hit, a riser's end or a bar change should land
on). A transient between lines means a hand-typed time or a stale sound file; one that sits a
hair after its line is fine.

Needs only Python 3.9+ and ffmpeg/ffprobe on PATH.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console


def tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        sys.exit(f"STOP: {name} not found on PATH")
    return path


def probe(path: Path) -> dict:
    out = subprocess.run(
        [tool("ffprobe"), "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode:
        sys.exit(f"STOP: ffprobe cannot read {path}: {out.stderr.strip()}")
    return json.loads(out.stdout)


def ffmpeg_log(args: list[str]) -> str:
    out = subprocess.run([tool("ffmpeg"), "-hide_banner", "-nostats", *args],
                         capture_output=True, text=True, check=False)
    return out.stderr


def ratio(value: str | None) -> float:
    if not value or value == "0/0":
        return 0.0
    num, _, den = value.partition("/")
    return float(num) / float(den or 1)


def intervals(log: str, start_key: str, end_key: str) -> list[tuple[float, float]]:
    starts = [float(x) for x in re.findall(rf"{start_key}[:=]\s*(-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(rf"{end_key}[:=]\s*(-?[\d.]+)", log)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def motion_step(video: Path, start: float, end: float, keep: float, stats_file: Path) -> float:
    """Median of the largest frame-to-frame luma difference above the caption band, 10 fps."""
    ffmpeg_log(["-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(video), "-an", "-vf",
                f"crop=iw:ih*{keep:.3f}:0:0,fps=10,tblend=all_mode=difference,signalstats,"
                f"metadata=print:file={stats_file}", "-f", "null", "-"])
    if not stats_file.is_file():
        return 0.0
    steps = [float(x) for x in re.findall(r"lavfi\.signalstats\.YMAX=([\d.]+)",
                                          stats_file.read_text(encoding="utf-8", errors="replace"))]
    stats_file.unlink()
    steps = sorted(steps[1:]) or [0.0]  # the first difference can straddle the cut into the stretch
    return steps[len(steps) // 2]


WAVE_W, WAVE_H = 1800, 280
MIN_GRID_PX = 6  # grid lines closer than this blur into a grey wash
GRID_STEPS = (1, 5, 10, 30, 60)


def wave_layout(marks: list[float], duration: float, width: int = WAVE_W) -> tuple[list[int], list[int], int]:
    """Pixel columns for waveform.png: (coral mark xs, grid xs, grid step in s).

    Every x is round(t / duration * width), the same mapping the waveform uses once the
    soundtrack is padded/trimmed to the picture's length, so a line never drifts from the
    sound it marks. Marks outside the picture are dropped, and marks that land on the same
    column draw one line (len(mark xs) is the number of coral lines actually drawn). The grid
    is one line a second, or every 5/10/30/60 s when a second is under MIN_GRID_PX wide.
    """
    dur = max(duration, 0.001)
    xs = sorted({min(round(m / dur * width), width - 2) for m in marks if 0 <= m <= dur})
    step = next((s for s in GRID_STEPS if s * width / dur >= MIN_GRID_PX), GRID_STEPS[-1])
    grid = sorted({min(round(s / dur * width), width - 1) for s in range(step, int(dur) + 1, step) if s < dur})
    return xs, grid, step


def wave_filter(marks: list[float], duration: float, width: int = WAVE_W, height: int = WAVE_H) -> str:
    """filter_complex for waveform.png: dark strip, grey waveform, time grid, coral mark lines.

    The soundtrack is padded with silence and trimmed to the picture's length before
    showwavespic stretches it over the width; otherwise a soundtrack shorter (or longer) than
    the picture is drawn on its own time scale and every line sits off its sound.
    """
    dur = max(duration, 0.001)
    xs, grid, _ = wave_layout(marks, duration, width)
    boxes = [f"drawbox=x={x}:y=0:w=1:h=ih:color=white@0.12:t=fill" for x in grid]
    boxes += [f"drawbox=x={x}:y=0:w=2:h=ih:color=0xD97757@0.9:t=fill" for x in xs]
    chain = "".join("," + b for b in boxes)
    return (f"color=c=0x141413:s={width}x{height}:d=1[bg];"
            f"[0:a]aformat=channel_layouts=mono,apad,atrim=end={dur:.6f},"
            f"showwavespic=s={width}x{height}:scale=sqrt:colors=0x8A877F[w];"
            f"[bg][w]overlay=format=auto{chain}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video", type=Path)
    parser.add_argument("--audio", type=Path, help="source song/narration the picture must cover")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=float, default=30.0)
    parser.add_argument("--codec", default="h264")
    parser.add_argument("--silent", action="store_true", help="a silent cut was declared on purpose")
    parser.add_argument("--transitions", default="", help="comma-separated transition times (s)")
    parser.add_argument("--times", default="", help="extra comma-separated spot-check times (s)")
    parser.add_argument("--beats", default="",
                        help="comma-separated times a sound should land on (cue / beat / bar times); "
                             "drawn on waveform.png with the transitions")
    parser.add_argument("--black-pix", type=float, default=0.10,
                        help="blackdetect pixel threshold; lower it for dark designs")
    parser.add_argument("--max-black", type=float, default=1.0, help="black stretch that fails (s)")
    parser.add_argument("--min-freeze", type=float, default=2.0, help="static stretch to report (s)")
    parser.add_argument("--motion-step", type=float, default=40.0,
                        help="median frame-to-frame luma step that marks small elements moving")
    parser.add_argument("--flat-range", type=float, default=40.0,
                        help="luma max-min below which the picture counts as near-blank")
    parser.add_argument("--caption-band", type=float, default=0.26,
                        help="bottom fraction of the frame ignored by the near-blank check")
    parser.add_argument("--loudness", action="store_true",
                        help="measure integrated loudness / true peak (narrated films)")
    parser.add_argument("--lufs", type=float, default=-14.0, help="integrated loudness target")
    parser.add_argument("--max-true-peak", type=float, default=-1.0, help="true-peak ceiling (dBFS)")
    parser.add_argument("--out-dir", type=Path, help="where frames, sheet and report go")
    args = parser.parse_args()
    if not args.video.is_file():
        sys.exit(f"STOP: video not found: {args.video}")
    out_dir = args.out_dir or args.video.with_name(args.video.stem + "_checks")
    out_dir.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    warnings: list[str] = []
    meta = probe(args.video)
    v = next((s for s in meta["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in meta["streams"] if s.get("codec_type") == "audio"), None)
    duration = float(meta["format"].get("duration", 0))
    report: dict = {"video": str(args.video), "duration_s": round(duration, 3)}

    if not v:
        errors.append("no video stream")
    else:
        fps = ratio(v.get("avg_frame_rate")) or ratio(v.get("r_frame_rate"))
        report.update({
            "codec": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"),
            "fps": round(fps, 3), "pix_fmt": v.get("pix_fmt"),
        })
        if (v.get("width"), v.get("height")) != (args.width, args.height):
            errors.append(f"size {v.get('width')}x{v.get('height')} != {args.width}x{args.height}")
        if abs(fps - args.fps) > 0.05:
            errors.append(f"fps {fps:.3f} != {args.fps}")
        if args.codec and v.get("codec_name") != args.codec:
            errors.append(f"codec {v.get('codec_name')} != {args.codec}")
        if v.get("pix_fmt") != "yuv420p":
            warnings.append(f"pix_fmt {v.get('pix_fmt')}; yuv420p plays everywhere")

    if a:
        a_dur = float(a.get("duration") or duration)
        report.update({"audio_codec": a.get("codec_name"), "audio_duration_s": round(a_dur, 3)})
    elif not args.silent:
        errors.append("no audio stream (pass --silent only for a declared silent cut)")

    if args.audio:
        src = probe(args.audio)
        src_dur = float(src["format"].get("duration", 0))
        report["source_audio_duration_s"] = round(src_dur, 3)
        if duration < src_dur - 0.1:
            errors.append(f"video {duration:.2f}s is shorter than the source audio {src_dur:.2f}s")
        elif duration > src_dur + 1.5:
            warnings.append(f"video runs {duration - src_dur:.2f}s past the source audio")
        if a and float(a.get("duration") or duration) < src_dur - 0.1:
            errors.append(f"audio stream {float(a.get('duration')):.2f}s cuts off before the source "
                          f"ends ({src_dur:.2f}s)")

    if v:
        log = ffmpeg_log(["-i", str(args.video), "-an", "-vf",
                          f"blackdetect=d=0.1:pix_th={args.black_pix},freezedetect=n=0.001:d={args.min_freeze}",
                          "-f", "null", "-"])
        blacks = [(s, e if e is not None else duration) for s, e in intervals(log, "black_start", "black_end")]
        freezes = [(s, e if e is not None else duration)
                   for s, e in intervals(log, "lavfi.freezedetect.freeze_start",
                                         "lavfi.freezedetect.freeze_end")]
        report["black_intervals"] = [[round(s, 2), round(e, 2)] for s, e in blacks]
        keep = 1 - args.caption_band
        small, still = [], []
        for s, e in freezes:
            step = motion_step(args.video, s, e, keep, out_dir / "motion.txt")
            (small if step >= args.motion_step else still).append((s, e, step))
        report["static_intervals"] = [[round(s, 2), round(e, 2)] for s, e, _ in still]
        report["small_motion_intervals"] = [[round(s, 2), round(e, 2), round(m)] for s, e, m in small]
        for s, e in blacks:
            msg = f"black {s:.2f}-{e:.2f}s ({e - s:.2f}s)"
            (errors if e - s >= args.max_black else warnings).append(msg)
        for s, e, _ in still:
            warnings.append(f"nothing moves {s:.2f}-{e:.2f}s ({e - s:.2f}s); justify the hold or add motion")

        # Near-blank picture: luma range above the caption band collapses, e.g. a
        # full-screen paper or flash transition. Sampled at 5 fps.
        stats_file = out_dir / "signalstats.txt"
        keep = 1 - args.caption_band
        ffmpeg_log(["-i", str(args.video), "-an", "-vf",
                    f"crop=iw:ih*{keep:.3f}:0:0,fps=5,signalstats,metadata=print:file={stats_file}",
                    "-f", "null", "-"])
        samples, current = [], None
        if stats_file.is_file():
            for line in stats_file.read_text(encoding="utf-8", errors="replace").splitlines():
                head = re.match(r"frame:\d+\s+pts:\d+\s+pts_time:([\d.]+)", line)
                if head:
                    current = {"t": float(head.group(1))}
                    samples.append(current)
                    continue
                kv = re.match(r"lavfi\.signalstats\.(YMIN|YMAX)=([\d.]+)", line)
                if kv and current is not None:
                    current[kv.group(1)] = float(kv.group(2))
            stats_file.unlink()
        flats, begin = [], None
        for sample in samples + [None]:
            flat = sample is not None and sample.get("YMAX", 255) - sample.get("YMIN", 0) < args.flat_range
            if flat and begin is None:
                begin = sample["t"]
            elif not flat and begin is not None:
                end_t = sample["t"] if sample else duration
                flats.append((begin, end_t))
                begin = None
        report["near_blank_intervals"] = [[round(s, 2), round(e, 2)] for s, e in flats]
        marks = [float(t) for t in (args.transitions + "," + args.times).split(",") if t.strip()]
        for s, e in flats:
            near = [m for m in marks if s - 0.5 <= m <= e + 0.5]
            where = f"; covers the moment at {near[0]:g}s you asked to check" if near else ""
            warnings.append(f"picture nearly blank above the captions {s:.2f}-{e:.2f}s{where}; "
                            "finish the transition before the section's first line")

    if a:
        log = ffmpeg_log(["-i", str(args.video), "-vn", "-af",
                          "silencedetect=n=-50dB:d=2,volumedetect", "-f", "null", "-"])
        quiet = [(s, e if e is not None else duration)
                 for s, e in intervals(log, "silence_start", "silence_end")]
        report["silent_intervals"] = [[round(s, 2), round(e, 2)] for s, e in quiet]
        for s, e in quiet:
            warnings.append(f"audio silent {s:.2f}-{e:.2f}s")
        peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", log)
        mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", log)
        if peak:
            report["max_volume_db"] = float(peak.group(1))
            if float(peak.group(1)) >= -0.1:
                warnings.append(f"audio peaks at {peak.group(1)} dB; check for clipping")
        if mean:
            report["mean_volume_db"] = float(mean.group(1))
        if args.loudness:
            r128 = ffmpeg_log(["-i", str(args.video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
            summary = r128[r128.rfind("Summary:"):] if "Summary:" in r128 else ""
            lufs = re.search(r"I:\s*(-?[\d.]+) LUFS", summary)
            tp = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", summary)
            if lufs:
                report["integrated_lufs"] = float(lufs.group(1))
                if abs(float(lufs.group(1)) - args.lufs) > 1.0:
                    warnings.append(f"loudness {lufs.group(1)} LUFS, target {args.lufs:g} +/-1 "
                                    "(voice_meta.py --gain-db <difference>, then re-render)")
            else:
                warnings.append("loudness not measured (ffmpeg ebur128 summary missing)")
            if tp and tp.group(1) != "-inf":
                report["true_peak_dbfs"] = float(tp.group(1))
                if float(tp.group(1)) > args.max_true_peak:
                    warnings.append(f"true peak {tp.group(1)} dBFS above {args.max_true_peak:g}")

    def parse_times(text: str) -> list[float]:
        return [float(t) for t in text.split(",") if t.strip()]

    if a:
        wave = out_dir / "waveform.png"
        marks = parse_times(args.transitions) + parse_times(args.beats)
        mark_xs, _, grid_step = wave_layout(marks, duration)
        done = subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-i", str(args.video),
                               "-filter_complex", wave_filter(marks, duration),
                               "-frames:v", "1", str(wave)], capture_output=True, text=True, check=False)
        if done.returncode == 0 and wave.is_file():
            report["waveform"] = wave.name
            report["waveform_marks"] = len(mark_xs)  # lines actually drawn (marks on one column merge)
            report["waveform_grid_s"] = grid_step
        else:
            warnings.append("waveform.png not drawn: " + (done.stderr.strip().splitlines() or ["ffmpeg failed"])[-1])

    transitions = parse_times(args.transitions)
    spots = {0.2, duration * 0.25, duration * 0.5, duration * 0.75, max(0.0, duration - 0.2)}
    for t in transitions:
        spots.update({t - 0.25, t + 0.25})
    spots.update(parse_times(args.times))
    spots.update((s + e) / 2 for s, e, *_ in report.get("small_motion_intervals", []))
    spots = sorted(round(t, 2) for t in spots if 0 <= t < duration)
    frames = []
    for n, t in enumerate(spots, 1):
        frame = out_dir / f"spot_{n:02d}.jpg"
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-ss", f"{t}", "-i", str(args.video),
                        "-frames:v", "1", "-q:v", "3", str(frame)], check=False)
        if frame.is_file():
            frames.append({"file": frame.name, "time_s": t})
    report["spot_frames"] = frames
    if frames:
        cols = 4
        rows = (len(frames) + cols - 1) // cols
        sheet = out_dir / "contact_sheet.jpg"
        subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-i", str(out_dir / "spot_%02d.jpg"),
                        "-vf", f"scale=480:-1,tile={cols}x{rows}:padding=6:color=white",
                        "-frames:v", "1", str(sheet)], check=False)
        if sheet.is_file():
            report["contact_sheet"] = sheet.name

    report["errors"], report["warnings"] = errors, warnings
    (out_dir / "render_check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    print(f"video={args.video.name} duration_s={report['duration_s']} "
          f"{report.get('width')}x{report.get('height')}@{report.get('fps')} "
          f"codec={report.get('codec')} audio={'yes' if a else 'no'}"
          + (f" lufs={report.get('integrated_lufs')} true_peak={report.get('true_peak_dbfs')}"
             if args.loudness else ""))
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    for s, e, m in report.get("small_motion_intervals", []):
        print(f"INFO  only small elements move {s:.2f}-{e:.2f}s (step {m}); confirm on the spot frame")
    for f in frames:
        print(f"frame {f['file']} at {f['time_s']}s")
    if report.get("waveform"):
        print(f"waveform {report['waveform']} ({report['waveform_marks']} coral marks, grid = {report['waveform_grid_s']} s)")
    print(f"result={'FAIL' if errors else 'PASS'} errors={len(errors)} warnings={len(warnings)} "
          f"report={out_dir / 'render_check.json'}")
    print("NOTE: look at every spot frame yourself; PASS covers measurements, not wording or design.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CHECK_RENDER_PY_50C0E10D81

# code-animation-video/scripts/codex_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/codex_images.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/codex_images.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CODEX_IMAGES_PY_855B5936F5'
"""Generate illustration images through the local Codex CLI's imagegen skill (built-in image_gen).

gen_prompts.json (project root):
{
  "_style": "Ink-wash illustration on rice paper, soft grey washes, one warm accent.",   (optional)
  "hook-loop":   "Cinematic wide 16:9 view of ...",
  "guide-sheet": "Full-body character sheet of the narrator figure: front, side and back ...",
  "guide-lab":   {"prompt": "The same figure at a lab bench ...",
                  "refs": ["assets/images/gen/guide-sheet.png"]}
}
- A value is either a prompt string or an object with "prompt", optional "refs" (image files inside the
  project, attached to that image's Codex run so a recurring figure keeps its face, clothes and drawing
  style) and optional "style" (replaces "_style" for that one image).
- "_style" is the look of the whole film. When it is missing the old default applies:
  "Photoreal, high contrast, sharp." — omit it only when a photographic look is really wanted.
- Every prompt also gets the guard rails (no logos/badges/text/real brands) and the theme's background
  and accent colours from theme.json. Images land in <project>/assets/images/gen/<name>.png.
  Label them 「AI 生成示意圖」 on screen.
- Images without refs share one Codex run. Each image with refs gets its own run afterwards, in file
  order, so a ref may be a sheet generated earlier in the same call.

  python3 codex_images.py --project <dir> [--only hook-loop] [--dry-run]

Requires the Codex CLI (`codex`) signed in; the built-in image_gen tool needs no OPENAI_API_KEY.
Reference images are sent to Codex together with the prompt: only attach images the user may upload.
Runs `codex exec -` with the task on stdin: an open, empty stdin would make it wait forever, and a long
argument is mangled by codex.cmd on Windows. Refs are passed with `codex exec -i <file>`.

Adapted from mathruffian-dot/claude-motion-explainer-images (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

GUARD = ("Completely unbranded: no logos, no badges, no emblems, no text or lettering anywhere, "
         "not any real brand's design.")
DEFAULT_STYLE = "Photoreal, high contrast, sharp."
REF_NOTE = ("Use the attached reference image(s) for this picture: keep the same character identity "
            "(face, hair, build), the same clothes and props, and the same drawing style and palette. "
            "Do not reuse their composition or pose unless the prompt asks for it.")


def task_text(items):
    lines = [f"{i + 1}) {name}.png — {text}" for i, (name, text) in enumerate(items)]
    return ("Use your imagegen skill (built-in image_gen tool, NOT the CLI fallback). "
            f"Generate exactly {len(items)} image(s), one image_gen call each, then copy each final PNG into the "
            "current working directory with these exact file names. Do not edit any other file.\n\n"
            + "\n\n".join(lines) + "\n\nFinally print the saved file paths and the exact prompts you used.")


def run_codex(task, out_dir, refs, effort, log_name):
    codex = shutil.which("codex")  # on Windows this resolves codex.cmd, which a bare "codex" would not
    if not codex:
        sys.exit("codex CLI not found — install it, or generate the images another way into assets/images/gen/")
    cmd = [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write", "-c", f"model_reasoning_effort={effort}"]
    for r in refs:
        cmd += ["-i", str(r)]
    with open(out_dir / log_name, "w", encoding="utf-8") as log:
        # the task goes in on stdin ("-"): a multi-line argument is mangled by codex.cmd on Windows,
        # and an open stdin with no input would make codex wait forever
        subprocess.run(cmd + ["-"], cwd=out_dir, input=task.encode("utf-8"), stdout=log, stderr=subprocess.STDOUT)


def load_specs(project, only):
    raw = json.loads((project / "gen_prompts.json").read_text(encoding="utf-8"))
    style_all = raw.get("_style") or DEFAULT_STYLE
    specs = {}
    for name, value in raw.items():
        if name.startswith("_") or (only and name not in only):
            continue
        spec = {"prompt": value} if isinstance(value, str) else dict(value)
        if not spec.get("prompt"):
            sys.exit(f"{name}: needs a prompt")
        refs = []
        for r in spec.get("refs", []):
            path = (project / r).resolve()
            if project not in path.parents:
                sys.exit(f"{name}: reference must be a file inside the project: {r}")
            refs.append(path)
        spec["refs"] = refs
        spec["style"] = spec.get("style") or style_all
        specs[name] = spec
    return specs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--effort", default="medium", help="Codex reasoning effort for the run")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    specs = load_specs(project, a.only)
    theme_path = project / "theme.json"
    th = json.loads(theme_path.read_text(encoding="utf-8")) if theme_path.exists() else {}
    palette = (f" Lighting and palette: rim light in {th['accent']} against a deep background close to {th['bg']}."
               if th.get("accent") and th.get("bg") else "")
    out_dir = project / "assets" / "images" / "gen"
    out_dir.mkdir(parents=True, exist_ok=True)
    todo = {k: v for k, v in specs.items() if not (out_dir / f"{k}.png").exists()}
    if not todo:
        print("all images already exist; delete one to regenerate it")
        return

    def full_prompt(spec):
        return (f"{spec['prompt'].strip()} {spec['style']} {GUARD}{palette}"
                + (f" {REF_NOTE}" if spec["refs"] else ""))

    plain = [(k, full_prompt(v)) for k, v in todo.items() if not v["refs"]]
    with_refs = [(k, v) for k, v in todo.items() if v["refs"]]
    log = []
    if plain:
        task = task_text(plain)
        log.append(task)
        if not a.dry_run:
            run_codex(task, out_dir, [], a.effort, "codex_run.log")
    for name, spec in with_refs:
        task = task_text([(name, full_prompt(spec))])
        log.append(f"[refs: {', '.join(r.relative_to(project).as_posix() for r in spec['refs'])}]\n{task}")
        if a.dry_run:
            continue
        missing_refs = [r for r in spec["refs"] if not r.exists()]
        if missing_refs:
            print(f"skip    {name}: reference not found: {', '.join(map(str, missing_refs))}")
            continue
        run_codex(task, out_dir, spec["refs"], a.effort, f"codex_run_{name}.log")
    (out_dir / "codex_prompt.txt").write_text("\n\n---\n\n".join(log), encoding="utf-8")
    if a.dry_run:
        print("\n\n---\n\n".join(log))
        return
    missing = [k for k in todo if not (out_dir / f"{k}.png").exists()]
    for k in todo:
        print(("missing " if k in missing else "saved   ") + str(out_dir / f"{k}.png"))
    if missing:
        sys.exit("some images were not produced — see the codex_run*.log files in assets/images/gen/")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_CODEX_IMAGES_PY_855B5936F5

# code-animation-video/scripts/explainer_build.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/explainer_build.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/explainer_build.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_EXPLAINER_BUILD_PY_07E7247C52'
#!/usr/bin/env python3
"""Mode A (narrated explainer) project steps, in this skill's own code.

HyperFrames upstream retired its `faceless-explainer` workflow skill on 2026-10-21 (commit 6882293)
and moved the knowledge into the shared `hyperframes` skill's references. The mechanical work that
workflow's scripts used to do is done here instead, writing the same files the rest of this skill
reads (index.html, compositions/captions.html, caption_groups.json), so theme.py, place_media.py,
review_times.py, sfx_timing.py and meta_srt.py keep working. Nothing is fetched from the retired
workflow; the frame presets come from the local `hyperframes` skill (assets/frame-presets/).

  new <dir> [--resolution landscape]      `hyperframes init` through the shared launcher (skills
                                          untouched), then swap the generated AGENTS.md / CLAUDE.md
  preset --project P --name cobalt-grid   frame preset: FRAME.md -> frame.md, caption skin ->
                                          .hyperframes/caption-skin.html (--list prints the names)
  sync-durations --project P              each frame's `- duration:` from audio_meta.json duration_s
  packets --project P                     one work packet per frame in .hyperframes/frame-packets/
  captions --project P                    caption_groups.json + compositions/captions.html
  assemble --project P                    index.html: frame hosts, voice, captions, music, effects
  transitions inject|verify --project P   overlap neighbouring frames for each `transition_in`
  build --project P                       captions -> assemble -> theme.py -> transitions inject ->
                                          transitions verify -> place_media.py (each when it applies)

Storyboard: `## Frame N — title` sections with `- key: value` lines (`src`, `duration`,
`transition_in`, `status`, ...), as in hyperframes/references/storyboard-format.md.
transition_in: cut | crossfade | blur-crossfade | push-slide [LEFT|RIGHT|UP|DOWN], optional `0.4s`.
`transitions inject` is idempotent: it always starts from the storyboard durations and replaces
its own earlier block, so running it twice never stretches a frame twice.
"""
from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hf_cli import cli_command, cli_env  # noqa: E402  the sibling launcher helper
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese on a non-UTF-8 console

SKILL_DIR = HERE.parent
PRESETS = SKILL_DIR.parent / "hyperframes" / "assets" / "frame-presets"
DISPATCH_TEMPLATE = SKILL_DIR / "assets" / "explainer" / "dispatch_context.md"
GSAP_TAG = ('<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js" '
            'integrity="sha384-sG0Hv1tP1lZCk9KQmrIbY/XNwi+OY84GQqhMscbnsoBFqAz8KNCil1kvfL3Hbbk2" '
            'crossorigin="anonymous"></script>')
ANCHOR = 'window.__timelines["main"] = gsap.timeline({ paused: true });'
TX_START, TX_END = "// transitions (explainer_build.py) start", "// transitions (explainer_build.py) end"
BAND_FRACTION = 0.1667          # bottom share of the canvas the captions own
PAUSE_BREAK = 0.15              # a pause this long starts a new caption group
GROUP_TAIL = 0.12               # a group stays this long after its last clause
FIRST_GROUP_MIN = 0.1           # the film's first caption never sits at 0 s
SENTENCE_END = "。！？!?…"
TRANSITIONS = {"crossfade": 0.5, "blur-crossfade": 0.6, "push-slide": 0.5}
ALIASES = {"blur-swap": "blur-crossfade", "dissolve": "crossfade", "fade": "crossfade", "push": "push-slide"}
MAX_TRANSITION = 2.0
EPS = 0.011
PROJECT_NOTE = """# HyperFrames project (code-animation-video)

This video project was created by the `code-animation-video` skill (`explainer_build.py new`).
Follow that skill's `references/explainer-workflow.md`.

- Run every HyperFrames command through `python3 <skill>/scripts/hf_cli.py <command>`, never
  `npx hyperframes` in this folder: it uses the shared launcher, keeps skills untouched, turns
  telemetry off and refuses commands that upload or write into the skills folder.
- Do not run `hyperframes skills update` or install HyperFrames skills.
- `snapshot` never gets `--describe` (it would send frames to Gemini).
"""


class StopError(Exception):
    """A contract break the person or worker has to fix; printed as STOP and exit 1."""


# ---------- storyboard ----------

FRAME_HEAD = re.compile(r"^(#{2,3})[ \t]+(?:frame|beat|scene)\b(.*)$", re.I)
ANY_HEAD = re.compile(r"^(#{1,6})\s")
META = re.compile(r"^\s*[-*]\s+([A-Za-z_][\w-]*)\s*:\s*(.+?)\s*$")


def seconds(value) -> float | None:
    m = re.search(r"(\d+(?:\.\d+)?)", str(value or ""))
    return float(m.group(1)) if m else None


def parse_storyboard(text: str) -> tuple[dict, list[dict]]:
    """Frontmatter keys and frames (number, title, meta, src, id, duration, transition, lines)."""
    lines = text.splitlines()
    front, body = {}, 0
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i < len(lines) and lines[i].strip() == "---":
        for j in range(i + 1, len(lines)):
            if lines[j].strip() == "---":
                for raw in lines[i + 1:j]:
                    if ":" in raw and not raw.startswith((" ", "\t")):
                        k, v = raw.split(":", 1)
                        front[k.strip().lower()] = v.split(" #")[0].strip().strip("\"'")
                body = j + 1
                break
    frames, cur = [], None
    for n in range(body, len(lines)):
        line = lines[n]
        head = FRAME_HEAD.match(line)
        if head:
            num = re.match(r"\s*(\d+)?[\s.:—–-]*(.*)$", head.group(2))
            cur = {"level": len(head.group(1)), "number": int(num.group(1)) if num.group(1) else None,
                   "title": num.group(2).strip(), "meta": {}, "first": n, "last": n}
            frames.append(cur)
            continue
        other = ANY_HEAD.match(line)
        if cur and other and len(other.group(1)) <= cur["level"]:
            cur = None
            continue
        if cur:
            cur["last"] = n
            meta = META.match(line)
            if meta:
                cur["meta"].setdefault(meta.group(1).lower(), meta.group(2).strip())
    for f in frames:
        meta = f["meta"]
        f["src"] = meta.get("src")
        f["id"] = Path(f["src"]).stem if f["src"] else None
        f["duration"] = seconds(meta.get("duration"))
        f["transition"] = meta.get("transition_in") or meta.get("transitionin") or meta.get("transition") or ""
        f["status"] = meta.get("status", "outline")
        f["block"] = "\n".join(lines[f["first"]:f["last"] + 1]).rstrip()
    return front, frames


CANVAS_NAMES = {"landscape": (1920, 1080), "portrait": (1080, 1920), "square": (1080, 1080),
                "landscape-4k": (3840, 2160), "portrait-4k": (2160, 3840), "square-4k": (2160, 2160),
                "16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def canvas(front: dict) -> tuple[int, int]:
    """Canvas from the frontmatter `format` (or `aspect`): WxH, an init --resolution name or a ratio.
    Missing means 1920x1080; anything unreadable stops instead of silently becoming landscape."""
    raw = str(front.get("format") or front.get("aspect") or "").strip()
    fmt = raw.lower().replace("：", ":").replace(" ", "")
    if not fmt:
        return 1920, 1080
    if fmt in CANVAS_NAMES:
        return CANVAS_NAMES[fmt]
    m = re.fullmatch(r"(\d+)[x×](\d+)", fmt)
    if m and all(240 <= int(v) <= 8192 for v in m.groups()):
        return int(m.group(1)), int(m.group(2))
    raise StopError(f"STORYBOARD.md format {raw!r} is not a canvas: write 1920x1080, one of "
                    f"{', '.join(CANVAS_NAMES)}, or WxH between 240 and 8192")


def band(height: int) -> tuple[int, int]:
    """(top y, height) of the caption band."""
    h = round(height * BAND_FRACTION)
    return height - h, h


def load_storyboard(project: Path) -> tuple[dict, list[dict]]:
    path = project / "STORYBOARD.md"
    if not path.exists():
        raise StopError(f"{path} not found")
    front, frames = parse_storyboard(path.read_text(encoding="utf-8"))
    if not frames:
        raise StopError("STORYBOARD.md has no `## Frame N — title` sections")
    return front, frames


def load_meta(project: Path) -> dict | None:
    path = project / "audio_meta.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def schedule(frames: list[dict]) -> list[tuple[dict, float, float]]:
    """(frame, start, duration) back to back in storyboard order; every frame needs a duration."""
    out, t = [], 0.0
    for f in frames:
        if not f["duration"] or f["duration"] <= 0:
            raise StopError(f"frame {f['number']} has no positive `- duration:`; run sync-durations")
        out.append((f, round(t, 3), round(f["duration"], 3)))
        t += f["duration"]
    return out


def caption_source(timed: list[tuple[dict, float, float]], meta: dict) -> str:
    """Fingerprint of what the captions are built from: frame order, starts, lengths and clauses."""
    voices = {int(v["frame"]): v.get("words", []) for v in meta.get("voices", [])}
    data = [[f["number"], start, dur, voices.get(f["number"], [])] for f, start, dur in timed]
    return hashlib.sha1(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def check_fit(timed: list[tuple[dict, float, float]], meta: dict) -> list[str]:
    """Stop when a narration line runs past its frame (the voice would be cut and its captions would
    spill into the next frame); return notes for frames whose length differs from audio_meta's."""
    voices = {int(v["frame"]): v for v in meta.get("voices", [])}
    long, notes = [], []
    for f, _, dur in timed:
        v = voices.get(f["number"])
        if not v:
            continue
        ends = [float(w["end"]) for w in v.get("words", [])]
        speech = max([float(v.get("speech_s") or 0)] + ends)
        if speech > dur + 0.01:
            long.append(f"frame {f['number']}: narration {speech:.2f}s, frame {dur:g}s")
        elif v.get("duration_s") and abs(float(v["duration_s"]) - dur) > 0.01:
            notes.append(f"frame {f['number']} is {dur:g}s but audio_meta.json says {float(v['duration_s']):g}s; "
                         "run sync-durations unless the difference is intended")
    if long:
        raise StopError("narration is longer than its frame, so the voice would be cut and the captions would "
                        "run into the next frame:\n" + "\n".join(f"  - {x}" for x in long)
                        + "\nrun `explainer_build.py sync-durations` (it writes the real narration lengths)")
    return notes


# ---------- frame.md colours and fonts ----------

def frame_colors(project: Path) -> dict[str, str]:
    path = project / "frame.md"
    if not path.exists():
        return {}
    m = re.search(r"(?m)^colors:[ \t]*\n((?:[ \t]+\S.*\n?)+)", path.read_text(encoding="utf-8"))
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"\s+([\w-]+):\s*[\"']?([^\"'#\s][^\"']*?|#[0-9A-Fa-f]{3,8})[\"']?\s*(?:#.*)?$", line)
        if kv:
            out[kv.group(1)] = kv.group(2).strip()
    return out


def _rgb(value: str):
    h = value.strip().lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}", h):
        return None
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def color_roles(colors: dict[str, str]) -> dict[str, str]:
    """canvas / ink / accent: by preset key name first, then by lightness and saturation."""
    solid = {k: v for k, v in colors.items() if _rgb(v)}
    names = {"canvas": ("paper", "canvas", "ground", "background", "bg", "bg-primary", "cream"),
             "ink": ("ink", "text", "text-primary", "ink-black", "primary", "dark", "black", "text-dark"),
             "accent": ("accent", "ink-soft", "secondary", "highlight", "fire-orange", "red", "coral")}
    roles: dict[str, str] = {}
    for role, keys in names.items():
        hit = next((solid[k] for k in keys if k in solid and solid[k] not in roles.values()), None)
        if hit:
            roles[role] = hit
    light = lambda v: colorsys.rgb_to_hls(*_rgb(v))[1]  # noqa: E731
    sat = lambda v: colorsys.rgb_to_hls(*_rgb(v))[2]  # noqa: E731
    rest = [v for v in solid.values() if v not in roles.values()]
    if "canvas" not in roles and rest:
        roles["canvas"] = max(rest, key=light)
        rest.remove(roles["canvas"])
    if "ink" not in roles and rest:
        roles["ink"] = min(rest, key=light)
        rest.remove(roles["ink"])
    if "accent" not in roles and rest:
        roles["accent"] = max(rest, key=sat)
    return roles


def caption_font(project: Path) -> tuple[str, str, int] | None:
    """(family, file, weight) for the captions: theme.json "font", else its "caption" CJK face."""
    path = project / "theme.json"
    if not path.exists():
        return None
    th = json.loads(path.read_text(encoding="utf-8"))
    if th.get("font", {}).get("family") and th["font"].get("file"):
        fo = th["font"]
        return fo["family"], fo["file"], int(fo.get("weight", 700))
    cap = th.get("caption", {})
    if cap.get("cjk") and cap.get("cjk_file"):
        return cap["cjk"], cap["cjk_file"], int(cap.get("weight", 700))
    return None


# ---------- new / preset ----------

def cmd_new(a) -> int:
    target = Path(a.dir).expanduser().resolve()
    if target.exists() and any(target.iterdir()):
        raise StopError(f"{target} exists and is not empty (init refuses non-empty folders)")
    cli = cli_command()
    target.parent.mkdir(parents=True, exist_ok=True)
    cmd = cli + ["init", str(target), "--non-interactive", "--example=blank", "--skip-skills"]
    if a.resolution:
        cmd += ["--resolution", a.resolution]
    env = cli_env()
    r = subprocess.run(cmd, cwd=target.parent, env=env, text=True, capture_output=True)
    if r.returncode or not (target / "index.html").is_file():
        raise StopError(f"hyperframes init failed:\n{(r.stdout + r.stderr)[-1500:]}")
    for name in ("AGENTS.md", "CLAUDE.md"):  # init's notes tell agents to run `skills update`
        f = target / name
        if f.exists():
            f.write_text(PROJECT_NOTE if name == "AGENTS.md" else "@AGENTS.md\n", encoding="utf-8")
    version = subprocess.run(cli + ["--version"], env=env, text=True, capture_output=True).stdout.strip().splitlines()
    print(f"project={target}")
    print(f"hyperframes={version[-1] if version else 'unknown'} (skills untouched: HYPERFRAMES_SKIP_SKILLS=1)")
    print("replaced AGENTS.md / CLAUDE.md with a pointer to code-animation-video")
    return 0


def cmd_preset(a) -> int:
    root = Path(a.presets).expanduser() if a.presets else PRESETS
    names = sorted(p.name for p in root.iterdir() if (p / "FRAME.md").is_file()) if root.is_dir() else []
    if a.list or not a.name:
        if not names:
            raise StopError(f"no frame presets under {root}")
        print("\n".join(names))
        return 0
    src = root / a.name
    if not (src / "FRAME.md").is_file():
        raise StopError(f"preset {a.name!r} not found under {root}; choose one of: {', '.join(names)}")
    project = Path(a.project).resolve()
    if (project / "frame.md").exists() and not a.force:
        raise StopError(f"{project / 'frame.md'} already exists (pass --force to replace it)")
    shutil.copyfile(src / "FRAME.md", project / "frame.md")
    print(f"frame.md <- {a.name}/FRAME.md")
    if (src / "caption-skin.html").is_file():
        (project / ".hyperframes").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / "caption-skin.html", project / ".hyperframes" / "caption-skin.html")
        print(f".hyperframes/caption-skin.html <- {a.name}/caption-skin.html")
    roles = color_roles(frame_colors(project))
    print("source palette: " + ", ".join(f"{k} {v}" for k, v in roles.items()))
    print("next: append assets/explainer/frame-override.zh-TW.md to frame.md and fill it; "
          "copy theme.example.json to theme.json with these colours under \"source\"")
    return 0


# ---------- sync-durations ----------

def cmd_sync(a) -> int:
    project = Path(a.project).resolve()
    meta = load_meta(project)
    if not meta:
        raise StopError("audio_meta.json not found; run voice_meta.py first")
    want = {int(v["frame"]): float(v["duration_s"]) for v in meta.get("voices", []) if v.get("duration_s")}
    path = project / "STORYBOARD.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    _, frames = parse_storyboard("\n".join(lines))
    updated, inserted = [], []
    for f in reversed(frames):  # bottom-up so inserted lines never shift the ones still to visit
        if f["number"] not in want:
            continue
        value = f"{want[f['number']]:g}s"
        for n in range(f["first"] + 1, f["last"] + 1):
            m = re.match(r"^(\s*[-*]\s+duration\s*:\s*).*$", lines[n], re.I)
            if m:
                lines[n] = m.group(1) + value
                updated.append(f["number"])
                break
        else:
            lines.insert(f["first"] + 1, f"- duration: {value}")
            inserted.append(f["number"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    missing = sorted(set(want) - {f["number"] for f in frames})
    print(f"durations synced: {len(updated)} updated, {len(inserted)} inserted"
          + (f"; audio_meta frames with no storyboard section: {missing}" if missing else ""))
    return 0


# ---------- packets ----------

def cmd_packets(a) -> int:
    project = Path(a.project).resolve()
    front, frames = load_storyboard(project)
    w, h = canvas(front)
    top, _ = band(h)
    meta = load_meta(project) or {}
    voices = {int(v["frame"]): v for v in meta.get("voices", [])}
    out = project / ".hyperframes" / "frame-packets"
    out.mkdir(parents=True, exist_ok=True)
    for f in frames:
        if not f["src"]:
            raise StopError(f"frame {f['number']} has no `- src:` (compositions/frames/NN-name.html)")
        clauses = voices.get(f["number"], {}).get("words", [])
        rows = "\n".join(f"| {i} | {c['start']:.2f} | {c['end']:.2f} | {c['text']} |" for i, c in enumerate(clauses))
        text = (f"# Work packet: {f['id']} (frame {f['number']} — {f['title']})\n\n"
                f"- project: {project}\n- write only: {f['src']}\n- composition id: {f['id']}\n"
                f"- duration: {f['duration'] or '?'}s\n- canvas: {w}x{h}\n"
                f"- caption keep-out: every element stays at y <= {top - 4} px\n\n"
                "## Narration clauses (frame seconds, from audio_meta.json)\n\n"
                + ("| # | start | end | clause |\n| - | - | - | - |\n" + rows if rows else "(no narration yet)")
                + "\n\n## Storyboard block (verbatim)\n\n" + f["block"] + "\n")
        (out / f"{f['id']}.md").write_text(text, encoding="utf-8")
        print(f"packet {f['id']}.md ({len(clauses)} clauses)")
    ctx = out / "_dispatch_context.md"
    if not ctx.exists():
        shutil.copyfile(DISPATCH_TEMPLATE, ctx)
        print("copied the dispatch template to _dispatch_context.md: fill every <…> before dispatch")
    return 0


# ---------- captions ----------

def caption_groups(timed: list[tuple[dict, float, float]], meta: dict, max_chars: int) -> list[dict]:
    voices = {int(v["frame"]): v for v in meta.get("voices", [])}
    groups, cur = [], None
    for f, start, _ in timed:
        for w in voices.get(f["number"], {}).get("words", []):
            text = str(w.get("text", "")).strip()
            if not text or not re.search(r"\w", text):
                continue
            item = {"text": text, "start": round(start + float(w["start"]), 3),
                    "end": round(start + float(w["end"]), 3), "frame": f["number"]}
            size = len(re.sub(r"\s", "", text))
            if cur and (item["frame"] != cur["frame"] or item["start"] - cur["words"][-1]["end"] >= PAUSE_BREAK
                        or cur["chars"] + size > max_chars):
                groups.append(cur)
                cur = None
            if cur is None:
                cur = {"frame": item["frame"], "chars": 0, "words": []}
            cur["words"].append(item)
            cur["chars"] += size
            if text[-1] in SENTENCE_END:
                groups.append(cur)
                cur = None
    if cur:
        groups.append(cur)
    out = []
    for gi, g in enumerate(groups):
        first, last = g["words"][0], g["words"][-1]
        start = max(first["start"], FIRST_GROUP_MIN) if gi == 0 else first["start"]
        end = round(last["end"] + GROUP_TAIL, 3)
        if gi + 1 < len(groups):
            end = min(end, groups[gi + 1]["words"][0]["start"])
        out.append({"id": f"caption-group-{gi}", "frame": g["frame"], "start": round(start, 3),
                    "end": max(end, round(start + 0.05, 3)), "text": " ".join(w["text"] for w in g["words"]),
                    "words": [{"id": f"caption-word-{gi}-{wi}", "text": w["text"],
                               "start": max(w["start"], round(start, 3)), "end": w["end"]}
                              for wi, w in enumerate(g["words"])]})
    return out


PLAIN_GSAP = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>'
DEFAULT_SKIN = """__GSAP__
<style data-brand-tokens></style>
<style>
  #captions-root { position: absolute; inset: 0; pointer-events: none; }
  .caption-stage { position: absolute; left: 0; right: 0; top: var(--cap-band-top, 900px); height: var(--cap-band-height, 180px); }
  .caption-group { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; opacity: 0; }
  .caption-pill { max-width: 80%; padding: 12px 36px 16px; background: var(--cap-canvas, #121212); }
  .caption-line { display: flex; flex-wrap: wrap; justify-content: center; gap: 0.1em 0.4em;
    font-family: var(--font-body, sans-serif); font-size: 56px; line-height: 1.3; }
  .caption-word { display: inline-block; padding: 0 0.08em; color: var(--cap-accent, #8a8a8a); }
  .caption-word.is-active { color: var(--cap-canvas, #121212); background: var(--cap-ink, #f2f0ea);
    box-shadow: 0 0 0 0.06em var(--cap-ink, #f2f0ea); }
  .caption-word.is-spoken { color: var(--cap-ink, #f2f0ea); background: transparent; box-shadow: none; }
</style>
<div id="captions-root" data-composition-id="captions" data-start="0" data-duration="0" data-width="0" data-height="0">
  <div id="caption-stage" class="caption-stage"></div>
</div>
<script>
  var GROUPS = [];
  var DURATION = 0;
  (function () {
    var stage = document.getElementById("caption-stage");
    var tl = gsap.timeline({ paused: true });
    GROUPS.forEach(function (g, gi) {
      var box = document.createElement("div"); box.className = "caption-group"; box.id = g.id;
      var pill = document.createElement("div"); pill.className = "caption-pill";
      var line = document.createElement("div"); line.className = "caption-line";
      g.words.forEach(function (w) {
        var s = document.createElement("span"); s.className = "caption-word"; s.id = w.id;
        s.textContent = String(w.text); line.appendChild(s);
      });
      pill.appendChild(line); box.appendChild(pill); stage.appendChild(box);
      var next = GROUPS[gi + 1];
      var end = next ? Math.min(Number(next.start), Number(g.end) + 0.3) : DURATION;
      if (end <= g.start) end = g.start + 0.01;
      tl.set(box, { opacity: 1 }, g.start);
      tl.set(box, { opacity: 0 }, end);
      g.words.forEach(function (w, i) {
        var el = document.getElementById(w.id);
        tl.set(el, { className: "caption-word" }, g.start);
        tl.set(el, { className: "caption-word is-active" }, Math.max(g.start, Number(w.start)));
        var off = i + 1 < g.words.length ? Number(g.words[i + 1].start) : Math.min(end, Number(w.end) + 0.1);
        tl.set(el, { className: "caption-word is-spoken" }, Math.max(g.start, off));
      });
    });
    tl.to({}, { duration: DURATION }, 0);
    window.__timelines = window.__timelines || {};
    window.__timelines["captions"] = tl;
  })();
</script>
""".replace("__GSAP__", GSAP_TAG)


def fill_skin(skin: str, groups: list[dict], total: float, w: int, h: int, head_css: str, stack: str | None) -> str:
    out = skin
    prev = None
    while prev != out:  # a skin's own authoring comment can hold tag-like text the linter would read
        prev = out
        out = re.sub(r"<!--.*?-->", "", out, flags=re.S)
    out = out.replace(PLAIN_GSAP, GSAP_TAG)  # preset skins load GSAP without an integrity hash

    def once(pattern: str, repl: str, label: str) -> None:
        nonlocal out
        found = len(re.findall(pattern, out))
        if found != 1:
            raise StopError(f"caption skin: expected exactly one {label}, found {found}")
        out = re.sub(pattern, lambda _m: repl, out, count=1)

    once(r"<style data-brand-tokens>\s*</style>", f"<style data-brand-tokens>\n{head_css}\n</style>",
         "<style data-brand-tokens></style>")
    if stack:
        out = re.sub(r"var\(\s*--font-(?:display|body)\s*(?:,\s*\"[^\"]*\"\s*)?\)", stack, out)
    data = json.dumps(groups, ensure_ascii=False).replace("<", "\\u003c")
    once(r"var GROUPS = \[\];", f"var GROUPS = {data};", "`var GROUPS = [];`")
    once(r"var DURATION = 0;", f"var DURATION = {total};", "`var DURATION = 0;`")
    once(r'data-duration="0"', f'data-duration="{total}"', 'data-duration="0"')
    once(r'data-width="0"', f'data-width="{w}"', 'data-width="0"')
    once(r'data-height="0"', f'data-height="{h}"', 'data-height="0"')
    return (f'<template id="captions-template" data-composition-id="captions" data-width="{w}" '
            f'data-height="{h}">\n{out.strip()}\n</template>\n')


def skip_captions(project: Path, reason: str) -> int:
    """No captions this time: move an old compositions/captions.html aside so assemble cannot mount it."""
    old = project / "compositions" / "captions.html"
    if old.exists():
        old.replace(old.with_name("captions.html.stale"))
        print(f"captions: skipped ({reason}); moved the old compositions/captions.html to captions.html.stale")
    else:
        print(f"captions: skipped ({reason})")
    return 0


def cmd_captions(a) -> int:
    project = Path(a.project).resolve()
    front, frames = load_storyboard(project)
    w, h = canvas(front)
    meta = load_meta(project)
    if not meta or not meta.get("voices"):
        return skip_captions(project, "no narration in audio_meta.json")
    timed = schedule(frames)
    for note in check_fit(timed, meta):
        print("note:", note)
    total = round(sum(d for _, _, d in timed), 3)
    groups = caption_groups(timed, meta, a.max_chars)
    if not groups:
        return skip_captions(project, "no usable clauses")
    (project / "caption_groups.json").write_text(json.dumps(
        {"total_duration_s": total, "width": w, "height": h, "groups": groups}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    roles = color_roles(frame_colors(project))
    top, height = band(h)
    font = caption_font(project)
    css, stack = [], None
    if font:
        family, file, weight = font
        if not (project / "assets" / "fonts" / file).exists():
            print(f"WARN captions: assets/fonts/{file} is missing (run fetch_fonts.py)")
        stack = f'"{family}", sans-serif'
        css.append(f'@font-face {{ font-family: "{family}"; src: url("assets/fonts/{file}"); font-weight: 100 900; }}')
    else:
        print("WARN captions: no theme.json font; write theme.json before building captions")
    tokens = [f"--cap-{k}: {roles[r]};" for k, r in (("ink", "ink"), ("canvas", "canvas"), ("accent", "accent"))
              if r in roles]
    if stack:
        tokens += [f"--font-display: {stack};", f"--font-body: {stack};"]
    tokens += [f"--cap-band-top: {top}px;", f"--cap-band-height: {height}px;"]
    css.append(":root { " + " ".join(tokens) + " }")
    if stack:
        css.append(f".caption-line {{ font-family: {stack} !important; font-weight: {font[2]} !important;"
                   " letter-spacing: 0.02em !important; line-height: 1.3 !important; }")
    skin_path = project / ".hyperframes" / "caption-skin.html"
    skin = skin_path.read_text(encoding="utf-8") if skin_path.exists() else DEFAULT_SKIN
    html = fill_skin(skin, groups, total, w, h, "\n".join(css), stack)
    html = html.replace('<template id="captions-template"',
                        f'<template id="captions-template" data-cav-source="{caption_source(timed, meta)}"', 1)
    (project / "compositions").mkdir(exist_ok=True)
    (project / "compositions" / "captions.html").write_text(html, encoding="utf-8")
    shim = project / "caption-overrides.json"  # the runtime asks for it whenever captions exist
    if not shim.exists():
        shim.write_text("[]\n", encoding="utf-8")
    print(f"captions: {len(groups)} group(s), total {total}s, skin "
          f"{'.hyperframes/caption-skin.html' if skin_path.exists() else 'built-in'}")
    return 0


# ---------- assemble ----------

OPEN_TAG = re.compile(r"<([a-zA-Z][\w-]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>")


def attr(attrs: str, name: str) -> str | None:
    m = re.search(rf"(?:^|\s){name}\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", attrs)
    return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None


def check_frame(html: str, comp_id: str, w: int, h: int) -> tuple[str, list[str], list[str]]:
    """(html with root size repaired, errors, notes) for one frame file."""
    errors, notes = [], []
    if not html.strip() or not re.search(r"<\w", html):
        return html, ["the file is empty; rebuild the frame"], notes
    if f'data-composition-id="{comp_id}"' not in html and f"data-composition-id='{comp_id}'" not in html:
        errors.append(f'no data-composition-id="{comp_id}" (host and frame ids must match)')
    if "<template" not in html:
        notes.append("no <template>: styles and scripts outside it are dropped")
    scan = re.sub(r"<!--.*?-->|<script\b.*?</script[^>]*>|<style\b.*?</style[^>]*>", " ", html, flags=re.S | re.I)
    lanes: dict[str, list[tuple[float, float]]] = {}
    for m in OPEN_TAG.finditer(scan):
        attrs = m.group(2)
        if not all(attr(attrs, k) is not None for k in ("data-start", "data-duration", "data-track-index")):
            continue
        if attr(attrs, "id") == "root" or attr(attrs, "data-composition-id") or attr(attrs, "data-composition-src"):
            continue
        if not re.search(r"\bclip\b", attr(attrs, "class") or ""):
            errors.append(f"a timed <{m.group(1)}> has no class=\"clip\" (it would show for the whole frame)")
        try:
            s, d = float(attr(attrs, "data-start")), float(attr(attrs, "data-duration"))
        except ValueError:
            continue
        lanes.setdefault(attr(attrs, "data-track-index"), []).append((s, s + d))
    for lane, spans in lanes.items():
        spans.sort()
        if any(b[0] < a[1] - 1e-3 for a, b in zip(spans, spans[1:])):
            errors.append(f"clips on track {lane} overlap; give one of them another data-track-index")
    root = next((m for m in OPEN_TAG.finditer(html)
                 if attr(m.group(2), "id") == "root" or attr(m.group(2), "data-composition-id") == comp_id), None)
    if root and (attr(root.group(2), "data-width") is None or attr(root.group(2), "data-height") is None):
        add = ("" if attr(root.group(2), "data-width") is not None else f' data-width="{w}"') + \
              ("" if attr(root.group(2), "data-height") is not None else f' data-height="{h}"')
        tag = re.sub(r"(/?>)$", add + r"\1", root.group(0))
        html = html[:root.start()] + tag + html[root.end():]
        notes.append(f"added{add} to the frame root")
    return html, errors, notes


def cmd_assemble(a) -> int:
    project = Path(a.project).resolve()
    front, frames = load_storyboard(project)
    w, h = canvas(front)
    timed = schedule(frames)
    total = round(sum(d for _, _, d in timed), 3)
    meta = load_meta(project) or {}
    voices = {int(v["frame"]): v for v in meta.get("voices", [])}
    problems, body = [], []
    notes = check_fit(timed, meta)
    for f, start, dur in timed:
        label = f"frame {f['number']}"
        if not f["src"]:
            problems.append(f"{label}: no `- src:`")
            continue
        path = project / f["src"]
        if not path.is_file():
            problems.append(f"{label}: {f['src']} is not on disk (build it first)")
            continue
        html = path.read_text(encoding="utf-8")
        fixed, errors, frame_notes = check_frame(html, f["id"], w, h)
        if fixed != html:
            path.write_text(fixed, encoding="utf-8")
        problems += [f"{label} ({f['src']}): {e}" for e in errors]
        notes += [f"{label}: {n}" for n in frame_notes]
        body.append(f'      <div id="el-{f["id"]}" class="scene" data-composition-id="{f["id"]}" '
                    f'data-composition-src="{f["src"]}" data-start="{start}" data-duration="{dur}" '
                    f'data-track-index="1" data-track-kind="graphics" data-width="{w}" data-height="{h}"></div>')
        v = voices.get(f["number"])
        if v and v.get("path"):
            if (project / v["path"]).exists():
                body.append(f'      <audio id="el-{f["id"]}-voice" src="{v["path"]}" data-start="{start}" '
                            f'data-duration="{dur}" data-track-index="10" data-volume="1"></audio>')
            else:
                notes.append(f"{label}: voice {v['path']} not on disk, left out")
    if problems:
        raise StopError("cannot assemble:\n" + "\n".join(f"  - {p}" for p in problems))
    cap_file = project / "compositions" / "captions.html"
    has_captions = cap_file.exists()
    if has_captions:
        stamp = re.search(r'data-cav-source="([0-9a-f]+)"', cap_file.read_text(encoding="utf-8"))
        if not voices or not stamp or stamp.group(1) != caption_source(timed, meta):
            raise StopError("compositions/captions.html does not match the current narration and frame lengths "
                            "(or was built by an older tool): run `explainer_build.py captions`, or `build`")
        body.append(f'      <div id="el-captions" class="scene" data-composition-id="captions" '
                    f'data-composition-src="compositions/captions.html" data-start="0" data-duration="{total}" '
                    f'data-track-index="2" data-track-kind="captions" data-width="{w}" data-height="{h}"></div>')
    bgm = meta.get("bgm") or None
    if bgm and bgm.get("path"):
        if (project / bgm["path"]).exists():
            vol = bgm.get("volume", 0.14 if voices else 0.5)
            body.append(f'      <audio id="el-bgm" src="{bgm["path"]}" data-start="0" data-duration="{total}" '
                        f'data-track-index="11" data-volume="{vol}"></audio>')
        else:
            notes.append(f"music {bgm['path']} not on disk, left out")
    starts = {f["number"]: s for f, s, _ in timed}
    lanes: list[float] = []  # end time of the last effect on each effects lane
    for i, cue in enumerate(meta.get("sfx") or []):
        if cue.get("frame") not in starts or not cue.get("file") or not (project / str(cue["file"])).is_file():
            notes.append(f"effect {cue.get('file')} (frame {cue.get('frame')}) left out: frame or file missing")
            continue
        t = round(starts[cue["frame"]] + float(cue.get("offset_s", 0)), 3)
        d = round(float(cue.get("duration_s", 1.0)), 3)
        lane = next((k for k, end in enumerate(lanes) if end <= t + 1e-3), len(lanes))
        if lane == len(lanes):
            lanes.append(t + d)
        else:
            lanes[lane] = t + d
        body.append(f'      <audio id="el-sfx-{i}" src="{cue["file"]}" data-start="{t}" data-duration="{d}" '
                    f'data-track-index="{20 + lane}" data-volume="{cue.get("volume", 0.35)}"></audio>')
    ground = color_roles(frame_colors(project)).get("canvas")
    html = f"""<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    {GSAP_TAG}
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden;{f" background: {ground};" if ground else ""} }}
      .scene {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{w}" data-height="{h}">
{chr(10).join(body)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      {ANCHOR}
    </script>
  </body>
</html>
"""
    (project / "index.html").write_text(html, encoding="utf-8")
    expect = seconds(front.get("duration"))
    print(f"index.html: {len(timed)} frame(s), {sum(1 for v in voices.values() if v.get('path'))} voice line(s), "
          f"captions {'yes' if has_captions else 'no'}, total {total}s"
          + (f" (storyboard expects ~{expect:g}s)" if expect else ""))
    if expect and abs(total - expect) / expect > 0.10:
        notes.append(f"length {total}s is {abs(total - expect) / expect:.0%} off the expected {expect:g}s: "
                     "re-pace, or update `duration:` in the frontmatter if the new length is intended")
    if not has_captions and voices:
        notes.append("narration without compositions/captions.html: run `captions` first, then assemble again")
    for n in notes:
        print("note:", n)
    return 0


# ---------- transitions ----------

HOST = re.compile(r"<div\b([^>]*)></div>")


def parse_transition(raw: str) -> dict | None:
    """`crossfade 0.4s`, `push-slide LEFT`, `cut`; a note in brackets (`cut（硬切）`) or after # is ignored."""
    text = re.sub(r"[（(][^）)]*[）)]", " ", raw or "").split("#", 1)[0]
    parts = text.strip().split()
    if not parts or parts[0].lower() in ("cut", "none"):
        return None
    spec = {"type": ALIASES.get(parts[0].lower(), parts[0].lower()), "dur": None, "dir": None}
    for p in parts[1:]:
        m = re.fullmatch(r"(\d+(?:\.\d+)?)s?", p)
        if m:
            spec["dur"] = float(m.group(1))
        else:
            spec["dir"] = p.upper()
    return spec


def tween_lines(kind: str, old: str, new: str, t: float, d: float, direction: str | None, w: int, h: int) -> list[str]:
    o, n = f'"#el-{old}"', f'"#el-{new}"'
    if kind == "blur-crossfade":
        return [f'tl.to({o}, {{ opacity: 0, filter: "blur(8px)", duration: {d}, ease: "power2.inOut" }}, {t});',
                f'tl.fromTo({n}, {{ opacity: 0, filter: "blur(8px)" }}, '
                f'{{ opacity: 1, filter: "blur(0px)", duration: {d}, ease: "power2.inOut" }}, {t});']
    if kind == "push-slide":
        axis = "y" if direction in ("UP", "DOWN") else "x"
        span = h if axis == "y" else w
        sign = -1 if direction in ("LEFT", "UP", None) else 1
        return [f'tl.to({o}, {{ {axis}: {sign * span}, duration: {d}, ease: "power3.inOut" }}, {t});',
                f'tl.fromTo({n}, {{ {axis}: {-sign * span} }}, {{ {axis}: 0, duration: {d}, ease: "power3.inOut" }}, {t});']
    return [f'tl.to({o}, {{ opacity: 0, duration: {d}, ease: "power2.inOut" }}, {t});',
            f'tl.fromTo({n}, {{ opacity: 0 }}, {{ opacity: 1, duration: {d}, ease: "power2.inOut" }}, {t});']


DUR_ATTR = re.compile(r"""(\bdata-duration\s*=\s*)(["'])[^"']*\2""")


def set_duration(tag: str, value: float) -> str:
    """Rewrite one tag's data-duration, whichever quotes the worker used."""
    return DUR_ATTR.sub(lambda m: f"{m.group(1)}{m.group(2)}{value}{m.group(2)}", tag, count=1)


def root_duration(path: Path, comp_id: str) -> float | None:
    for m in OPEN_TAG.finditer(path.read_text(encoding="utf-8")):
        if attr(m.group(2), "data-composition-id") == comp_id:
            return seconds(attr(m.group(2), "data-duration"))
    return None


def extend_frame(path: Path, comp_id: str, base: float, target: float) -> int:
    """Hold the outgoing frame through its transition: its root and every clip that reached the old end."""
    html = path.read_text(encoding="utf-8")
    state = {"root": False, "clips": 0}

    def fix(m: re.Match) -> str:
        tag, name, attrs = m.group(0), m.group(1), m.group(2)
        dur = attr(attrs, "data-duration")
        if not state["root"] and attr(attrs, "data-composition-id") == comp_id:
            state["root"] = True
            if dur is None:
                return re.sub(r"(\s*/?>)$", f' data-duration="{target}"' + r"\1", tag)
            return set_duration(tag, target)
        start = attr(attrs, "data-start")
        if dur is None or start is None or name.lower() == "audio":
            return tag
        try:
            s, d = float(start), float(dur)
        except ValueError:
            return tag
        if base - EPS <= s + d < target - EPS:
            new = set_duration(tag, round(target - s, 3))
            state["clips"] += new != tag
            return new
        return tag

    out = OPEN_TAG.sub(fix, html)
    if not state["root"]:
        raise StopError(f"{path.name} has no data-composition-id=\"{comp_id}\" root")
    if out != html:
        path.write_text(out, encoding="utf-8")
    return state["clips"]


def frame_hosts(html: str, ids: set[str]) -> dict[str, dict]:
    hosts = {}
    for m in HOST.finditer(html):
        attrs = m.group(1)
        hid = attr(attrs, "id") or ""
        if hid.startswith("el-") and hid[3:] in ids:
            hosts[hid[3:]] = {"block": m.group(0), "start": float(attr(attrs, "data-start") or 0),
                              "duration": float(attr(attrs, "data-duration") or 0),
                              "track": int(attr(attrs, "data-track-index") or 0)}
    return hosts


def cmd_inject(a) -> int:
    project = Path(a.project).resolve()
    front, frames = load_storyboard(project)
    w, h = canvas(front)
    index = project / "index.html"
    if not index.exists():
        raise StopError("index.html not found; run assemble first")
    html = index.read_text(encoding="utf-8")
    html = re.sub(r"\n[ \t]*" + re.escape(TX_START) + r".*?" + re.escape(TX_END), "", html, flags=re.S)
    order = [f for f in frames if f["id"]]
    hosts = frame_hosts(html, {f["id"] for f in order})
    order = [f for f in order if f["id"] in hosts]
    if not order:
        raise StopError("no frame hosts found in index.html; run assemble first")
    lines, applied = [], []
    durations = {f["id"]: round(f["duration"] or hosts[f["id"]]["duration"], 3) for f in order}
    for prev, cur in zip(order, order[1:]):
        spec = parse_transition(cur["transition"])
        if not spec:
            continue
        kind = spec["type"]
        if kind not in TRANSITIONS:
            print(f"WARN frame {cur['number']}: transition_in {kind!r} is not built here; using crossfade")
            kind = "crossfade"
        d = min(spec["dur"] or TRANSITIONS[kind], MAX_TRANSITION)
        t = round(hosts[cur["id"]]["start"], 3)
        base = durations[prev["id"]]
        durations[prev["id"]] = round(base + d, 3)
        clips = extend_frame(project / prev["src"], prev["id"], base, durations[prev["id"]])
        lines += tween_lines(kind, prev["id"], cur["id"], t, d, spec["dir"], w, h)
        applied.append(f"{prev['id']} -> {cur['id']}: {kind} {d}s at {t}s (held {clips} tail clip(s))")
    overlap = bool(applied)
    for k, f in enumerate(order):
        host = hosts[f["id"]]
        block = re.sub(r'data-duration="[\d.]+"', f'data-duration="{durations[f["id"]]}"', host["block"], count=1)
        block = re.sub(r'data-track-index="\d+"', f'data-track-index="{k % 2 if overlap else 1}"', block, count=1)
        html = html.replace(host["block"], block, 1)
    if applied:
        root = re.search(r'data-composition-id="main"[^>]*?data-duration="([\d.]+)"', html)
        stamp = ["      " + TX_START, '      (function () { var tl = window.__timelines["main"];']
        stamp += ["        " + line for line in lines]
        if root:  # main.duration() must equal the film, or Studio collapses its timeline
            stamp.append(f"        tl.to({{}}, {{ duration: {root.group(1)} }}, 0);")
        stamp += ["      })();", "      " + TX_END]
        if ANCHOR not in html:
            raise StopError("the main timeline line is missing from index.html; run assemble again")
        html = html.replace(ANCHOR, ANCHOR + "\n" + "\n".join(stamp), 1)
    index.write_text(html, encoding="utf-8")
    print(f"transitions: {len(applied)} injected" + ("" if applied else " (all cuts)"))
    for line in applied:
        print("  " + line)
    return 0


def cmd_verify(a) -> int:
    project = Path(a.project).resolve()
    _, frames = load_storyboard(project)
    html = (project / "index.html").read_text(encoding="utf-8")
    order = [f for f in frames if f["id"]]
    hosts = frame_hosts(html, {f["id"] for f in order})
    order = [f for f in order if f["id"] in hosts]
    if not order:
        raise StopError("index.html has no frame hosts that match STORYBOARD.md; run assemble (or build) first")
    block = re.search(re.escape(TX_START) + r".*?" + re.escape(TX_END), html, flags=re.S)
    block = block.group(0) if block else ""
    fails, expected = [], 0
    items = [(f["id"], hosts[f["id"]]) for f in order]
    for i, (ia, ha) in enumerate(items):
        for ib, hb in items[i + 1:]:
            if ha["track"] == hb["track"] and ha["start"] < hb["start"] + hb["duration"] - EPS \
                    and hb["start"] < ha["start"] + ha["duration"] - EPS:
                fails.append(f"{ia} and {ib} overlap on track {ha['track']}")
    for prev, cur in zip(order, order[1:]):
        if not parse_transition(cur["transition"]):
            continue
        expected += 1
        a_, b_ = hosts[prev["id"]], hosts[cur["id"]]
        if f'"#el-{prev["id"]}"' not in block or f'"#el-{cur["id"]}"' not in block:
            fails.append(f"{prev['id']} -> {cur['id']}: no tween names both frames")
        if a_["start"] + a_["duration"] - b_["start"] <= 0:
            fails.append(f"{prev['id']} -> {cur['id']}: the frames do not overlap")
        if a_["track"] == b_["track"]:
            fails.append(f"{prev['id']} -> {cur['id']}: both frames on track {a_['track']}")
        held = root_duration(project / prev["src"], prev["id"]) if prev["src"] else None
        if held is None or held < a_["duration"] - EPS:
            fails.append(f"{prev['id']}: its file holds {held}s but the transition needs {a_['duration']}s "
                         "(the frame would vanish mid-transition); run transitions inject")
    if fails:
        raise StopError("transitions verify failed:\n" + "\n".join(f"  - {x}" for x in fails))
    print(f"transitions verify: {expected} transition(s) ok (overlap, separate tracks, tweens present)")
    return 0


# ---------- build ----------

def cmd_build(a) -> int:
    project = Path(a.project).resolve()
    steps = [("captions", lambda: cmd_captions(a)), ("assemble", lambda: cmd_assemble(a))]
    sibling = lambda name, *extra: subprocess.run([sys.executable, str(HERE / name), "--project", str(project), *extra]).returncode  # noqa: E731
    if (project / "theme.json").exists():
        steps.append(("theme.py", lambda: sibling("theme.py")))
    else:
        print("note: no theme.json, so the film keeps the preset palette (theme.py skipped)")
    steps += [("transitions inject", lambda: cmd_inject(a)), ("transitions verify", lambda: cmd_verify(a))]
    if (project / "media.json").exists() or (project / "images.json").exists():
        steps.append(("place_media.py", lambda: sibling("place_media.py")))
    for name, step in steps:
        print(f"== {name}", flush=True)  # flush first: theme.py and place_media.py print from a child process
        code = step()
        sys.stdout.flush()
        if code:
            print(f"STOP: {name} exited {code}", file=sys.stderr)
            return code
    print("next: hf_cli.py lint . && hf_cli.py check --json . (then snapshot, preview, render)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("dir")
    n.add_argument("--resolution", help="hyperframes init --resolution preset (default 1920x1080)")
    p = sub.add_parser("preset")
    p.add_argument("--project", default=".")
    p.add_argument("--name")
    p.add_argument("--list", action="store_true")
    p.add_argument("--force", action="store_true")
    p.add_argument("--presets", help="folder of frame presets (default: the hyperframes skill's assets)")
    for name in ("sync-durations", "packets", "assemble"):
        sub.add_parser(name).add_argument("--project", default=".")
    for name in ("captions", "build"):
        c = sub.add_parser(name)
        c.add_argument("--project", default=".")
        c.add_argument("--max-chars", type=int, default=18, help="characters per caption group (default 18)")
    t = sub.add_parser("transitions")
    t.add_argument("action", choices=("inject", "verify"))
    t.add_argument("--project", default=".")
    a = ap.parse_args(argv)
    handlers = {"new": cmd_new, "preset": cmd_preset, "sync-durations": cmd_sync, "packets": cmd_packets,
                "captions": cmd_captions, "assemble": cmd_assemble, "build": cmd_build,
                "transitions": lambda x: cmd_inject(x) if x.action == "inject" else cmd_verify(x)}
    try:
        return handlers[a.cmd](a)
    except StopError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_EXPLAINER_BUILD_PY_07E7247C52

# code-animation-video/scripts/fetch_fonts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/fetch_fonts.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/fetch_fonts.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FETCH_FONTS_PY_FA20C58097'
#!/usr/bin/env python3
"""Stage the open-source (SIL OFL 1.1) fonts an explainer project needs into <project>/assets/fonts/.

Always the newest release — no version is written down anywhere:
  - GenSeki Gothic Bold (源石黑體 粗體, ButTaiwan), the film's default single face, from the
    latest GitHub release (only the TW Bold .otf and the licence are kept). The release page
    publishes no checksum, so the script verifies GitHub's asset digest when one exists and
    otherwise prints the SHA-256 it computed: record it in ASSETS.md.
  - Latin faces the frame presets author with before theming (Newsreader, DM Mono,
    Hanken Grotesk), from the @fontsource npm packages at @latest (npm checks their integrity).
  - Optional --noto: Noto Sans TC / Noto Serif TC variable fonts, copied from the system when
    installed, otherwise downloaded from the google/fonts repository's default branch.

The GenSeki zip (~48 MB) is cached once per release under
$AGENT_DATA_HOME/fonts/genseki/<tag>/ (default ~/.local/share/agent-tools/fonts/...).

  python3 fetch_fonts.py <project-dir> [--noto] [--no-latin]

Adapted from fetch_fonts.sh in mathruffian-dot/claude-motion-explainer (MIT), rewritten so
nothing is pinned; see references/third-party-licenses.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

GENSEKI_API = "https://api.github.com/repos/ButTaiwan/genseki-font/releases/latest"
GENSEKI_ASSET = "GenSekiGothic2TW-otf.zip"
GENSEKI_FILE = "GenSekiGothic2TW-B.otf"
LATIN = {  # fontsource package -> [(file in package, name in assets/fonts)]
    "newsreader": [("newsreader-latin-400-normal.woff2", "Newsreader-Regular.woff2"),
                   ("newsreader-latin-400-italic.woff2", "Newsreader-Italic.woff2")],
    "dm-mono": [("dm-mono-latin-400-normal.woff2", "DMMono-Regular.woff2"),
                ("dm-mono-latin-500-normal.woff2", "DMMono-Medium.woff2")],
    "hanken-grotesk": [(f"hanken-grotesk-latin-{w}-normal.woff2", f"HankenGrotesk-{n}.woff2")
                       for w, n in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold"))],
}
NOTO = {
    "NotoSansTC-VF.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf",
    "NotoSerifTC-VF.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/notoseriftc/NotoSerifTC%5Bwght%5D.ttf",
}
SYSTEM_FONT_DIRS = [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path.home() / ".local/share/fonts",
                    Path("/usr/share/fonts/truetype/noto"), Path("C:/Windows/Fonts")]
UA = {"User-Agent": "code-animation-video-fetch-fonts"}


def get(url: str, dest: Path | None = None, accept: str | None = None):
    headers = dict(UA)
    if accept:
        headers["Accept"] = accept
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
        if dest is None:
            return r.read()
        with open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
    return dest


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def data_home() -> Path:
    return Path(os.environ.get("AGENT_DATA_HOME") or Path.home() / ".local/share/agent-tools").expanduser()


def genseki(dest: Path) -> None:
    if (dest / GENSEKI_FILE).exists():
        print(f"[skip] {GENSEKI_FILE} already in assets/fonts")
        return
    release = json.loads(get(GENSEKI_API, accept="application/vnd.github+json"))
    tag = release["tag_name"]
    asset = next((x for x in release.get("assets", []) if x["name"] == GENSEKI_ASSET), None)
    if not asset:
        sys.exit(f"STOP: latest GenSeki release {tag} has no {GENSEKI_ASSET}")
    cache = data_home() / "fonts" / "genseki" / tag
    cache.mkdir(parents=True, exist_ok=True)
    otf, lic = cache / GENSEKI_FILE, cache / "OFL-GenSekiGothic.txt"
    if not otf.exists():
        with tempfile.TemporaryDirectory(prefix="genseki-") as tmp:
            zpath = Path(tmp) / GENSEKI_ASSET
            print(f"downloading {GENSEKI_ASSET} ({asset['size'] / 1e6:.0f} MB, release {tag}) ...")
            get(asset["browser_download_url"], zpath)
            digest = sha256(zpath)
            published = (asset.get("digest") or "").removeprefix("sha256:")
            if published and published != digest:
                sys.exit(f"STOP: SHA-256 mismatch for {GENSEKI_ASSET}: release says {published}, got {digest}")
            with zipfile.ZipFile(zpath) as z:
                if z.testzip() is not None:
                    sys.exit(f"STOP: {GENSEKI_ASSET} is corrupt")
                names = z.namelist()
                font = next((n for n in names if n.endswith(GENSEKI_FILE)), None)
                licence = next((n for n in names if "License" in n or "OFL" in n.upper()), None)
                if not font or not licence:
                    sys.exit(f"STOP: {GENSEKI_ASSET} lacks {GENSEKI_FILE} or its OFL licence")
                otf.write_bytes(z.read(font))
                lic.write_bytes(z.read(licence))
            (cache / "SOURCE.txt").write_text(
                f"release={tag}\nasset={GENSEKI_ASSET}\nsha256={digest}\n"
                f"published_digest={'sha256:' + published if published else 'none (release publishes no checksum)'}\n"
                f"url={asset['browser_download_url']}\n", encoding="utf-8")
    shutil.copy(otf, dest / GENSEKI_FILE)
    shutil.copy(lic, dest / lic.name)
    print(f"[ok]   {GENSEKI_FILE} (GenSeki {tag}, OFL); provenance: {cache / 'SOURCE.txt'}")
    print("       " + (cache / "SOURCE.txt").read_text(encoding="utf-8").replace("\n", " ").strip())


def latin(dest: Path) -> None:
    if all((dest / name).exists() for files in LATIN.values() for _, name in files):
        print("[skip] Latin faces already in assets/fonts")
        return
    npm = shutil.which("npm")
    if not npm:
        sys.exit("STOP: npm not found (Node.js 22+ is required anyway for HyperFrames)")
    with tempfile.TemporaryDirectory(prefix="fontsource-") as tmp:
        for pkg, files in LATIN.items():
            r = subprocess.run([npm, "pack", f"@fontsource/{pkg}@latest", "--silent"], cwd=tmp,
                               capture_output=True, text=True)
            tgz = Path(tmp) / r.stdout.strip().splitlines()[-1] if r.stdout.strip() else None
            if r.returncode or not tgz or not tgz.exists():
                sys.exit(f"STOP: npm pack @fontsource/{pkg}@latest failed: {r.stderr.strip()[-300:]}")
            with tarfile.open(tgz) as t:
                members = {Path(m.name).name: m for m in t.getmembers() if m.isfile()}
                version = json.load(t.extractfile(members["package.json"])).get("version", "?")
                for src, name in files:
                    if src not in members:
                        sys.exit(f"STOP: @fontsource/{pkg} no longer ships {src}")
                    (dest / name).write_bytes(t.extractfile(members[src]).read())
                licence = members.get("LICENSE")
                if licence:
                    (dest / f"OFL-{pkg}.txt").write_bytes(t.extractfile(licence).read())
            print(f"[ok]   @fontsource/{pkg} {version}: {', '.join(n for _, n in files)}")


def noto(dest: Path) -> None:
    for name, url in NOTO.items():
        if (dest / name).exists():
            print(f"[skip] {name}")
            continue
        found = next((d / name for d in SYSTEM_FONT_DIRS if (d / name).is_file()), None)
        if found:
            shutil.copy(found, dest / name)
            print(f"[ok]   {name} copied from {found.parent}")
            continue
        print(f"downloading {name} from google/fonts ...")
        get(url, dest / name)
        print(f"[ok]   {name} (google/fonts default branch, OFL) sha256={sha256(dest / name)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--noto", action="store_true", help="also stage Noto Sans TC / Noto Serif TC")
    ap.add_argument("--no-latin", action="store_true", help="skip the @fontsource Latin faces")
    a = ap.parse_args()
    dest = a.project.expanduser().resolve() / "assets" / "fonts"
    dest.mkdir(parents=True, exist_ok=True)
    genseki(dest)
    if not a.no_latin:
        latin(dest)
    if a.noto:
        noto(dest)
    print("fonts:", ", ".join(sorted(p.name for p in dest.iterdir() if p.suffix in {".otf", ".ttf", ".woff2"})))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FETCH_FONTS_PY_FA20C58097

# code-animation-video/scripts/find_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/find_images.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/find_images.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FIND_IMAGES_PY_941EB4C49A'
"""Find and fetch freely licensed photos for a film from Wikimedia Commons (incl. NASA/PD images).

Only licences that allow reuse in a video are kept: public domain, CC0, CC BY, CC BY-SA.
(NC / ND / "fair use" files are dropped.) Every fetched file gets a CREDITS.md line with author,
licence and source URL — put that credit on screen next to the image.

  python3 find_images.py search "McMurtry Speirling" [--limit 8] [--json]
  python3 find_images.py get "File:2022 McMurtry Speirling.jpg" --name speirling --project <dir> [--width 1920]

`get` saves <project>/assets/images/web/<name>.<ext> and appends to assets/images/web/CREDITS.md.
Look at the image before using it (people, other brands' logos, watermarks) and crop accordingly.

Adapted from mathruffian-dot/claude-motion-explainer-images (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

API = "https://commons.wikimedia.org/w/api.php"
UA = "code-animation-video-find-images/1.0 (adapted from github.com/mathruffian-dot/claude-motion-explainer-images)"
OK = re.compile(r"^(public domain|pd\b|cc0|cc by(-sa)? \d|cc-by(-sa)?-\d)", re.I)


def api(params):
    params = {"format": "json", **params}
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def info(page):
    ii = page["imageinfo"][0]
    m = ii.get("extmetadata", {})
    strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()
    return {
        "title": page["title"],
        "width": ii.get("width"), "height": ii.get("height"),
        "license": strip(m.get("LicenseShortName", {}).get("value")),
        "license_url": strip(m.get("LicenseUrl", {}).get("value")),
        "artist": strip(m.get("Artist", {}).get("value"))[:80],
        "page": ii.get("descriptionurl"),
        "thumb": ii.get("thumburl"),
    }


def search(q, limit, as_json=False):
    d = api({"action": "query", "generator": "search", "gsrnamespace": 6, "gsrsearch": q,
             "gsrlimit": limit * 3, "prop": "imageinfo", "iiprop": "url|size|extmetadata",
             "iiextmetadatafilter": "LicenseShortName|Artist"})
    rows = [info(p) for p in (d.get("query", {}).get("pages", {}) or {}).values()]
    rows = [r for r in rows if OK.match(r["license"] or "")][:limit]
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for r in rows:
        # the full title on its own line: it is what `get` needs, however long
        print(f'{r["title"]}\n    {r["width"]}x{r["height"]} | {r["license"]} | {r["artist"]}')
    if not rows:
        print("no freely licensed results — try other keywords, or generate an illustration instead")


def get(title, name, project, width):
    d = api({"action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|size|extmetadata",
             "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist", "iiurlwidth": width})
    page = list(d["query"]["pages"].values())[0]
    if "imageinfo" not in page:
        sys.exit(f'no such file on Wikimedia Commons: {title} (copy the exact "File:..." title from search)')
    r = info(page)
    if not OK.match(r["license"] or ""):
        sys.exit(f'refusing {title}: licence "{r["license"]}" is not PD / CC0 / CC BY / CC BY-SA')
    ext = Path(urllib.parse.urlparse(r["thumb"]).path).suffix.lower() or ".jpg"
    dest_dir = Path(project).resolve() / "assets" / "images" / "web"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{name}{ext}"
    req = urllib.request.Request(r["thumb"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())
    credits = dest_dir / "CREDITS.md"
    lic = f'{r["license"]} ({r["license_url"]})' if r.get("license_url") else r["license"]
    line = (f'- {dest.name} — "{r["title"][5:]}" by {r["artist"] or "unknown"}, {lic}, via Wikimedia Commons: '
            f'{r["page"]} — modified for the film (cropped and resized; colour treatment as listed in media.json)\n')
    old = credits.read_text(encoding="utf-8") if credits.exists() else "# Image credits (web)\n\n"
    old = "".join(l for l in old.splitlines(keepends=True) if not l.startswith(f"- {dest.name} — "))  # re-fetch replaces
    credits.write_text(old + line, encoding="utf-8")
    print(f"saved {dest}")
    print(f'on-screen credit: Photo: {r["artist"] or "unknown"} · {r["license"]} · Wikimedia Commons')
    if "SA" in r["license"].upper():
        print("note: CC BY-SA — an edited (cropped/tinted) version stays under CC BY-SA; say so in the credits")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--json", action="store_true", help="print the results as JSON")
    g = sub.add_parser("get")
    g.add_argument("title")
    g.add_argument("--name", required=True)
    g.add_argument("--project", default=".")
    g.add_argument("--width", type=int, default=1920)
    a = ap.parse_args()
    if a.cmd == "search":
        search(a.query, a.limit, a.json)
    else:
        get(a.title, a.name, a.project, a.width)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FIND_IMAGES_PY_941EB4C49A

# code-animation-video/scripts/fix_voice.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/fix_voice.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/fix_voice.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FIX_VOICE_PY_E0D99A84B4'
"""Fix a mispronounced word in one narration line without moving any animation.

  audition: cut the clause(s) holding the word out of every candidate take and string them into
            one listening file, each announced by beeps: one beep before the 1st candidate, two
            before the 2nd, ... (the script prints which tag each count means).
  apply:    take the chosen candidate and stretch the WHOLE line uniformly (atempo, pitch kept)
            to the original speech length, so frame durations stay valid; match the original line's
            loudness; re-time that line's clauses in audio_meta.json for the captions. (Never cut a
            re-take into clauses by its pauses — it pauses in different places, and the cuts land
            mid-word, duplicating or dropping words.)
            Afterwards: `explainer_build.py build` (captions, assemble, theme.py, transitions inject,
            place_media.py), then subset_fonts.py and render.

Adapted from mathruffian-dot/claude-motion-explainer (MIT): spoken edge-tts labels replaced by
beeps so no TTS runs outside the shared voice-reply route; see references/third-party-licenses.md.

  python3 fix_voice.py --project <dir> audition --line 3 --clauses 0 1
  python3 fix_voice.py --project <dir> apply --line 3 --take 03_C

Candidates: <project>/assets/voice/fix/cand/NN_X.wav — re-takes of the WHOLE line from the same voice
(same narrate_lines.py route and voice), each with a different seed or a respelling of the
problem word (e.g. "Road-ster", a same-tone homophone). Captions keep the script text.
The user picks by ear from the audition file; never pick by ASR score.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_meta as vm  # noqa: E402  (trim, speech_spans, clauses, time_clauses, script_lines)

ROOT = Path(".").resolve()   # set from --project in main()
FIX = ROOT / "assets" / "voice" / "fix"


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def timed(wav, line_text):
    spans, total = vm.speech_spans(wav)
    return vm.time_clauses(vm.clauses(line_text), spans), total


def trimmed(src):
    dst = FIX / "work" / f"{src.stem}.trim.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    vm.trim(src, dst)
    return dst


def label(count, work):
    """`count` short beeps: the n-th candidate in the audition is announced by n beeps."""
    labw = work / f"label_{count}.wav"
    beeps = "+".join([f"between(t,{i * 0.3:.2f},{i * 0.3 + 0.15:.2f})" for i in range(count)])
    ff("-f", "lavfi", "-i", f"sine=f=880:d={count * 0.3:.2f}", "-af", f"volume='if({beeps},0.6,0)':eval=frame",
       "-ar", "24000", "-ac", "1", str(labw))
    return labw


def audition(line, clause_ids):
    text = vm.script_lines(ROOT)[line]
    takes = sorted((FIX / "cand").glob(f"{line:02d}_*.wav"))
    work = FIX / "work"
    work.mkdir(parents=True, exist_ok=True)
    parts = []
    for n, t in enumerate(takes, 1):
        tag = t.stem.split("_")[1]
        labw = label(n, work)
        print(f"{n} beep(s) = candidate {tag}")
        tw = trimmed(t)
        cl, _ = timed(tw, text)
        a = max(0.0, cl[min(clause_ids)][1] - 0.05)
        b = cl[max(clause_ids)][2] + 0.1
        seg = work / f"{t.stem}.seg.wav"
        ff("-i", str(tw), "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-ar", "24000", "-ac", "1", str(seg))
        parts += [labw, seg]
        print(f"{t.stem}: clauses {clause_ids} = {a:.2f}-{b:.2f}s  「{''.join(c[0] for c in cl[min(clause_ids):max(clause_ids)+1])}」")
    gap = work / "gap.wav"
    ff("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", "0.6", str(gap))
    listing = work / f"list_{line:02d}.txt"
    seq = []
    for p in parts:
        seq += [p, gap]
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in seq), encoding="utf-8")
    out = FIX / f"audition_line{line:02d}.wav"
    ff("-f", "concat", "-safe", "0", "-i", str(listing), "-ar", "24000", "-ac", "1", str(out))
    print("->", out)


def lufs(wav):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    import re
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def apply(line, take, _gain=None):
    """Whole-line swap: stretch the chosen take UNIFORMLY to the original speech length (no
    per-clause cutting — a re-take pauses in different places, so pause-based clause cuts
    land mid-word and duplicate or drop words), match the original line's loudness, then
    re-time that line's clauses for the captions. Frame durations stay the same."""
    meta_path = ROOT / "audio_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    voice = next(v for v in meta["voices"] if v["frame"] == line)
    total = voice["speech_s"]
    dest = ROOT / "assets" / "voice" / f"{line:02d}.wav"
    backup = FIX / f"{line:02d}.before-fix.wav"
    if not backup.exists():
        ff("-i", str(dest), str(backup))
    tw = trimmed(FIX / "cand" / f"{take}.wav")
    _, cand_total = vm.speech_spans(tw)
    tempo = cand_total / total
    if not 0.85 <= tempo <= 1.15:
        print(f"! take is {cand_total:.2f}s vs {total:.2f}s (atempo {tempo:.3f}) — more than 15% off; consider another take")
    stretched = FIX / "work" / f"{take}.stretched.wav"
    ff("-i", str(tw), "-af", f"atempo={tempo:.5f},apad,atrim=0:{total:.3f}", "-ar", "24000", "-ac", "1", str(stretched))
    gain = lufs(backup) - lufs(stretched)
    ff("-i", str(stretched), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false",
       "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(dest))
    # captions follow the new audio
    text = vm.script_lines(ROOT)[line]
    spans, _ = vm.speech_spans(dest)
    voice["words"] = [{"text": t, "start": round(s, 3), "end": round(e, 3)}
                      for t, s, e in vm.time_clauses(vm.clauses(text), spans)]
    if line == min(v["frame"] for v in meta["voices"]) and voice["words"][0]["start"] < vm.FIRST_CUE_MIN:
        voice["words"][0]["start"] = vm.FIRST_CUE_MIN  # see voice_meta.FIRST_CUE_MIN
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{take}: {cand_total:.2f}s -> {total:.2f}s (atempo {tempo:.3f}), gain {gain:+.1f} dB -> {dest.name}; "
          f"captions re-timed ({len(spans)} pauses / {len(voice['words'])} clauses); backup {backup.name}")


def main():
    global ROOT, FIX
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("audition")
    a1.add_argument("--line", type=int, required=True)
    a1.add_argument("--clauses", type=int, nargs="+", required=True)
    a2 = sub.add_parser("apply")
    a2.add_argument("--line", type=int, required=True)
    a2.add_argument("--take", required=True)
    a = ap.parse_args()
    ROOT = Path(a.project).resolve()
    FIX = ROOT / "assets" / "voice" / "fix"
    if a.cmd == "audition":
        audition(a.line, a.clauses)
    else:
        apply(a.line, a.take)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_FIX_VOICE_PY_E0D99A84B4

# code-animation-video/scripts/h3_runner.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/h3_runner.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/h3_runner.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_H3_RUNNER_PY_A1825E4D53'
"""Reference runner: one MiniMax H3 clip from a shot spec, on a ComfyUI server (local or remote).

ai_video.py calls it through video_config.json (see assets/explainer/video_config.example.json):
  python3 h3_runner.py {spec} --out {out} --prompt {prompt} --first-frame {first_frame} [--comfy URL]
Stand-alone:
  python3 h3_runner.py spec.json --out <dir> [--prompt prompt.txt]        # prompt defaults to <dir>/prompt.txt,
                                                                       # else it is built from the spec
  python3 h3_runner.py spec.json --out <dir> --dry-run    # write workflow_api.json only (no server)
  python3 h3_runner.py --check [--comfy URL]              # is the server up, with the nodes and model files?
  python3 h3_runner.py --lint prompt.txt [--duration 5]   # check a hand-written prompt (official 6-section layout)

What it builds: the graph of ComfyUI's official "MiniMax H3 Reference to Video" template
(MiniMaxH3ReferenceToVideo + res_multistep + simple scheduler), with the first frame passed as
<Picture 1> AND pinned at frame 0 (MiniMaxH3AddGuide), so the clip starts exactly on the still.
Everything goes through ComfyUI's HTTP API (upload the stills, queue, poll, download), so the
server may run on another machine (e.g. a cloud GPU) — no shared folders. Python stdlib only.

Spec keys it reads (the rest belongs to the prompt): duration (s; frames = 17n+5 at 24 fps),
size [w, h], seed, steps (default 20, the official template), first_frame / last_frame (paths
relative to the spec), "draft": true (official Lightning LoRA, 4 steps: about 4x faster, for
previews), "lora": {"name", "strength"} or a list (your own LoRAs), "sampler".

Models (defaults = the official template's files from huggingface.co/Comfy-Org/MiniMax-H3; put them in
ComfyUI's models/ folders): override with --unet / --clip / --video-vae / --audio-vae / --draft-lora,
or env H3_UNET, H3_CLIP, H3_VIDEO_VAE, H3_AUDIO_VAE, H3_DRAFT_LORA. Server: --comfy or env COMFY_URL.
Measured on an RTX 5090 (32 GB): ~26 GB VRAM while generating; a 5 s clip at 1344x768 takes about a
minute in draft mode
(measured: 76 s draft vs 297 s at 20 steps, model already loaded). H3 is under the MiniMax H3 Community License — read it before use.
Writes <out>/clip.mp4 (H.264 + H3's own audio; muted later when placed), workflow_api.json, meta.json.

Taken from mathruffian-dot/claude-motion-explainer-video (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import mimetypes
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

FPS = 24
SECTIONS = ["subject_definitions", "summary", "retention_analysis", "detailed_description",
            "overall_soundscape", "non_diegetic_music"]
DEFAULTS = {
    "unet": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
    "clip": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
    "video_vae": "minimax_h3_video_vae_int8_convrot.safetensors",
    "audio_vae": "minimax_h3_audio_vae_fp32.safetensors",
    "draft_lora": "minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors",
}
NODES = ["UNETLoader", "CLIPLoader", "VAELoader", "MiniMaxH3ReferenceToVideo", "MiniMaxH3AddGuide", "LoadImage",
         "RandomNoise", "KSamplerSelect", "BasicScheduler", "BasicGuider", "SamplerCustomAdvanced", "VAEDecode",
         "VAEDecodeAudio", "CreateVideo", "SaveVideo", "LoraLoaderModelOnly"]


def frames_for(duration):
    """H3 wants 17n + 5 frames: the smallest such count covering the duration at 24 fps."""
    n = 0
    while 17 * n + 5 < duration * FPS:
        n += 1
    return 17 * n + 5


# ------------------------------------------------------------------------------------------ server
class Comfy:
    def __init__(self, url):
        self.url = url.rstrip("/")

    def get(self, path, timeout=60):
        with urllib.request.urlopen(self.url + path, timeout=timeout) as r:
            return r.read()

    def json(self, path, data=None, timeout=60):
        req = urllib.request.Request(self.url + path, headers={"Content-Type": "application/json"},
                                     data=json.dumps(data).encode() if data is not None else None)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())

    def upload(self, path, name):
        """POST /upload/image (multipart). Returns the LoadImage value "subfolder/name"."""
        boundary = uuid.uuid4().hex
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
                 f"Content-Type: {ctype}\r\n\r\n".encode() + Path(path).read_bytes() + b"\r\n"]
        for k, v in (("subfolder", "h3_runner"), ("type", "input"), ("overwrite", "true")):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(self.url + "/upload/image", data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            d = json.loads(r.read().decode())
        return f'{d["subfolder"]}/{d["name"]}' if d.get("subfolder") else d["name"]

    def options(self, node, field):
        info = self.json(f"/object_info/{node}", timeout=20).get(node, {})
        spec = info.get("input", {}).get("required", {}).get(field)
        if not spec:
            return []
        return spec[0] if isinstance(spec[0], list) else spec[1].get("options", [])


# ------------------------------------------------------------------------------------------ graph
def build_graph(spec, prompt, models, images, tag):
    """images: {"first": LoadImage value or None, "last": ... or None}."""
    w, h = spec.get("size", [1344, 768])
    length = frames_for(float(spec["duration"]))
    steps = spec.get("steps", 20)
    loras = spec.get("lora") or []
    loras = loras if isinstance(loras, list) else [loras]
    if spec.get("draft"):
        loras = [{"name": models["draft_lora"], "strength": 1.0}] + loras
        steps = 4
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": models["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": models["clip"], "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": models["video_vae"]}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": models["audio_vae"]}},
        "6": {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {
            "clip": ["2", 0], "vae": ["3", 0], "audio_vae": ["4", 0], "prompt": prompt,
            "width": w, "height": h, "length": length, "ref_image_size": "match"}},
        "7": {"class_type": "RandomNoise", "inputs": {"noise_seed": int(spec.get("seed", 42))}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": spec.get("sampler", "res_multistep")}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["11", 0], "vae": ["4", 0]}},
        "14": {"class_type": "CreateVideo", "inputs": {"images": ["12", 0], "audio": ["13", 0], "fps": FPS}},
        "15": {"class_type": "SaveVideo", "inputs": {"video": ["14", 0], "filename_prefix": f"h3_runner/{tag}",
                                                     "format": "mp4", "codec": "h264"}},
    }
    model = ["1", 0]
    for i, lr in enumerate(loras):
        nid = str(80 + i)
        g[nid] = {"class_type": "LoraLoaderModelOnly",
                  "inputs": {"model": model, "lora_name": lr["name"], "strength_model": lr.get("strength", 1.0)}}
        model = [nid, 0]
    g["9"] = {"class_type": "BasicScheduler", "inputs": {"model": model, "scheduler": "simple", "steps": steps, "denoise": 1.0}}
    cond, latent = ["6", 0], ["6", 1]
    if images.get("first"):   # <Picture 1> for the prompt, and pinned at frame 0
        g["5"] = {"class_type": "LoadImage", "inputs": {"image": images["first"]}}
        g["6"]["inputs"]["ref_images.ref_image_0"] = ["5", 0]
        g["40"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": cond, "latent": latent, "vae": ["3", 0],
                                                                 "image": ["5", 0], "frame_idx": 0}}
        cond = ["40", 0]
    if images.get("last"):    # optional fixed end state
        g["43"] = {"class_type": "LoadImage", "inputs": {"image": images["last"]}}
        g["42"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": cond, "latent": latent, "vae": ["3", 0],
                                                                 "image": ["43", 0], "frame_idx": -1}}
        cond = ["42", 0]
    g["10"] = {"class_type": "BasicGuider", "inputs": {"model": model, "conditioning": cond}}
    g["11"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["7", 0], "guider": ["10", 0], "sampler": ["8", 0],
                                                                 "sigmas": ["9", 0], "latent_image": latent}}
    return g, length, steps


# ------------------------------------------------------------------------------------------ lint
def lint(prompt, duration=None):
    """(errors, warnings) against the official Ref2VA prompt layout (MiniMax-H3 h3-prompt-writing skill)."""
    E, W = [], []
    heads = [(m.group(1), m.group(2), m.start()) for m in re.finditer(r"^([a-z_]+)(:?)[ \t]*$", prompt, re.M)
             if m.group(1) in SECTIONS]
    if [h[0] for h in heads] != SECTIONS:
        E.append(f"sections must be exactly {SECTIONS} in this order; found {[h[0] for h in heads]}")
    E += [f"section '{n}' must end with a colon" for n, colon, _ in heads if not colon]
    body = {}
    for i, (n, _, p) in enumerate(heads):
        end = heads[i + 1][2] if i + 1 < len(heads) else len(prompt)
        body[n] = prompt[p:end].split("\n", 1)[1] if "\n" in prompt[p:end] else ""
    defs = body.get("subject_definitions", "")
    defined = set(re.findall(r"^(<(?:Subject|Picture|Video|Audio) \d+>) is", defs, re.M))
    defined |= set(re.findall(r"<(?:Picture|Video) \d+>", defs))
    E += [f"label {x} is used but never defined in subject_definitions"
          for x in sorted(set(re.findall(r"<(?:Subject|Picture|Video|Audio) \d+>", prompt))) if x not in defined]
    if prompt.count("<d>") != prompt.count("</d>"):
        E.append("unbalanced <d> dialogue tags")
    for n in ("overall_soundscape", "non_diegetic_music"):
        if "<d>" in body.get(n, ""):
            E.append(f"{n} must not contain dialogue")
    dd = body.get("detailed_description", "")
    shots = re.findall(r"\[Shot (\d+)\]( At (\d+):(\d+\.\d+))?", dd)
    if not shots:
        E.append("detailed_description needs [Shot 1]")
    prev = 0.0
    for k, (num, has_t, mm, ss) in enumerate(shots, start=1):
        if int(num) != k:
            E.append(f"shot numbers must be sequential: [Shot {num}] at position {k}")
        if k > 1:
            if not has_t:
                E.append(f"[Shot {num}] needs 'At MM:SS.mmm,'")
                continue
            t = int(mm) * 60 + float(ss)
            if t <= prev or (duration and t >= duration):
                E.append(f"[Shot {num}] cut time {t}s must increase and stay inside the clip")
            prev = t
    if re.search(r"[一-鿿]", re.sub(r"<d>.*?</d>", "", prompt, flags=re.S)):
        W.append("Chinese outside <d>…</d>: write the prompt in English, keep only spoken lines in Chinese")
    if len(dd.split()) < 40:
        W.append(f"detailed_description is short ({len(dd.split())} words); concrete detail helps")
    return E, W


# ------------------------------------------------------------------------------------------ main
def models_from(a):
    return {k: getattr(a, k) or os.environ.get(f"H3_{k.upper()}") or v for k, v in DEFAULTS.items()}


def check(comfy, models):
    try:
        stats = comfy.json("/system_stats", timeout=10)
    except Exception as e:
        sys.exit(f"ComfyUI not reachable at {comfy.url} ({e}) — start it, or pass --comfy http://host:port")
    print(f"ComfyUI {stats.get('system', {}).get('comfyui_version', '?')} at {comfy.url}")
    ok = True
    for n in NODES:
        if not comfy.json(f"/object_info/{n}", timeout=20):
            print(f"  missing node {n} — update ComfyUI (MiniMax H3 nodes are built in since 0.36)")
            ok = False
    have = {"unet": comfy.options("UNETLoader", "unet_name"), "clip": comfy.options("CLIPLoader", "clip_name"),
            "video_vae": comfy.options("VAELoader", "vae_name"), "audio_vae": comfy.options("VAELoader", "vae_name"),
            "draft_lora": comfy.options("LoraLoaderModelOnly", "lora_name")}
    for k, name in models.items():
        found = name in have[k]
        print(f"  {'ok     ' if found else 'MISSING'} {k:10} {name}")
        ok &= found or k == "draft_lora"
    if models["draft_lora"] not in have["draft_lora"]:
        print("  (draft mode needs the LoRA above; full-quality clips do not)")
    print("ready" if ok else "not ready — download the missing files from https://huggingface.co/Comfy-Org/MiniMax-H3")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--prompt", help="prompt file (default <out>/prompt.txt, else built from the spec)")
    ap.add_argument("--first-frame", help="first-frame still (overrides the spec's first_frame; '' = none)")
    ap.add_argument("--comfy", default=os.environ.get("COMFY_URL", "http://127.0.0.1:8188"))
    for k in DEFAULTS:
        ap.add_argument("--" + k.replace("_", "-"), dest=k, help=f"default {DEFAULTS[k]}")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--lint", metavar="PROMPT_FILE")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--timeout", type=float, default=1800, help="seconds to wait for one clip")
    a = ap.parse_args()
    models, comfy = models_from(a), Comfy(a.comfy)

    if a.lint:
        E, W = lint(Path(a.lint).read_text(encoding="utf-8"), a.duration)
        print("\n".join([f"ERROR {x}" for x in E] + [f"WARN  {x}" for x in W] + ["OK" if not E else f"{len(E)} error(s)"]))
        sys.exit(1 if E else 0)
    if a.check:
        sys.exit(0 if check(comfy, models) else 1)
    if not a.spec or not a.out:
        ap.error("give a spec and --out (or --check / --lint)")

    spec_path = Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    prompt_file = Path(a.prompt) if a.prompt else out / "prompt.txt"
    if prompt_file.exists():
        prompt = prompt_file.read_text(encoding="utf-8")
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from ai_video import build_prompt  # same folder; the official six-section layout
        prompt = build_prompt(spec)
        prompt_file.write_text(prompt, encoding="utf-8")
    E, W = lint(prompt, float(spec["duration"]))
    for x in E + W:
        print(("ERROR " if x in E else "WARN  ") + x)
    if E:
        sys.exit("fix the prompt first (see the errors above)")

    first = a.first_frame if a.first_frame is not None else (
        str(spec_path.parent / spec["first_frame"]) if spec.get("first_frame") else "")
    last = str(spec_path.parent / spec["last_frame"]) if spec.get("last_frame") else ""
    for p in (first, last):
        if p and not Path(p).exists():
            sys.exit(f"image not found: {p}")
    tag = f"{out.name}_{int(time.time())}"

    if a.dry_run:
        g, length, steps = build_graph(spec, prompt, models, {"first": first and Path(first).name,
                                                               "last": last and Path(last).name}, tag)
        (out / "workflow_api.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[dry-run] {out / 'workflow_api.json'}  {length} frames, {steps} steps")
        return

    if not check(comfy, models):
        sys.exit(1)
    images = {"first": first and comfy.upload(first, f"{tag}_first{Path(first).suffix}"),
              "last": last and comfy.upload(last, f"{tag}_last{Path(last).suffix}")}
    g, length, steps = build_graph(spec, prompt, models, images, tag)
    (out / "workflow_api.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = time.time()
    pid = comfy.json("/prompt", {"prompt": g, "client_id": uuid.uuid4().hex})["prompt_id"]
    print(f"[queued] {tag}: {length} frames, {steps} steps, seed {spec.get('seed', 42)}", flush=True)
    while True:
        time.sleep(4)
        hist = comfy.json(f"/history/{pid}", timeout=30)
        if pid in hist:
            break
        if time.time() - t0 > a.timeout:
            sys.exit(f"timed out after {a.timeout:.0f} s (prompt {pid} may still be running in ComfyUI)")
    e = hist[pid]
    ok = e.get("status", {}).get("status_str") == "success"
    if ok:
        o = e["outputs"]["15"]
        v = (o.get("videos") or o.get("images") or o.get("gifs"))[0]
        q = urllib.parse.urlencode({"filename": v["filename"], "subfolder": v.get("subfolder", ""), "type": v.get("type", "output")})
        (out / "clip.mp4").write_bytes(comfy.get(f"/view?{q}", timeout=300))
    else:
        print(json.dumps(e.get("status", {}), ensure_ascii=False)[:3000])
    meta = {"ok": ok, "frames": length, "steps": steps, "seed": spec.get("seed", 42), "draft": bool(spec.get("draft")),
            "models": models, "wall_s": round(time.time() - t0, 1), "comfy": comfy.url}
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{'ok' if ok else 'FAIL'}] {out / 'clip.mp4'}  {meta['wall_s']} s", flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_H3_RUNNER_PY_A1825E4D53

# code-animation-video/scripts/hf_cli.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_cli.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_cli.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HF_CLI_PY_AB0B8BDDDF'
#!/usr/bin/env python3
"""Build the command that runs the HyperFrames CLI through the shared launcher.

The shared `hyperframes` skill ships upstream's launcher, `hyperframes/scripts/plugin-cli.mjs`.
It starts npm in the home folder and only then moves the CLI into the project, so a project's
own `package.json`, `node_modules` or `.npmrc` (a received project, or a parent folder with its
own Node setup) cannot choose which CLI or registry runs. Calling `npx hyperframes` inside the
project folder gives up that protection, so this skill's scripts never do it.

    from hf_cli import cli_command, cli_env
    subprocess.run(cli_command() + ["render", str(project), "-o", out], env=cli_env())

It is also the command line every document of this skill calls `hf`:

    python3 hf_cli.py check --json .          # any HyperFrames command, through the launcher
    python3 hf_cli.py snapshot --review .     # local only: --describe is refused
    python3 hf_cli.py --dry-run render . -q draft -o renders/draft.mp4   # print, run nothing

As a command it runs only an allowlist: the subcommands this skill's workflow uses (`init`, `lint`,
`check`, `snapshot`, `preview`, `render`, `timeline` without its editing subcommands, `catalog`, `add`,
`keyframes`, `info`, `compositions`, `docs`, `doctor`), each with only the flags listed below, plus
`--version` and `--help`. The argv is read the way upstream reads it (HyperFrames 0.9.104, read
2026-11-29): the first word that does not start with `-` is the command, so `--json cloud render` is
`cloud`; a directory as that word becomes `open <dir>`; a repeated string flag becomes a list; `--no-x`
turns a boolean off; `--x=v` and short aliases count too. So anything not on the list is refused
before it reaches the launcher (uploads, accounts, billing, `skills`, `update`, telemetry, `tts`,
the desktop app, the launcher's own `--script`). A sensitive flag passes only with its one safe
value: `snapshot --describe false` (exactly that, once) or `--no-describe`; `init` always gets
`--skip-skills` and refuses `--no-skip-skills`. With the person's approval, run the launcher by
hand for that one job.

Secrets: the CLI reads provider keys from the environment and, before every command, from a `.env`
in its working folder (upstream `loadProjectDotEnv`; it only sets a key that is not already present,
and upstream has no switch to turn it off except for `capture`). `cli_env()` therefore sets every key
the CLI reads to an empty value instead of deleting it, so a project `.env` cannot fill it in, and
`hf_cli.py` stops when the working folder or a project folder on the command line has a `.env`.

Timing attributes: a `data-duration` that is not a plain number of seconds, or a `data-track-index`
that is not a whole number, is caught by the CLI's own `lint` (`invalid_data_duration`,
`invalid_data_track_index`, exit code 1; checked 2026-12-06 on 0.10.15), so this script no longer
reads the project for them. A version pinned below that release does not have the rule.

`--cli-version latest` keeps the old `hyperframes@latest` behaviour (the newest release, never a
version read from the project); `--cli-version <x>` or CAV_HF_CLI_VERSION pins one for an
unattended job. CAV_HF_LAUNCHER overrides the launcher path (tests, or a skills folder in an
unusual place).
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys

SAFE_ENV = {"HYPERFRAMES_SKIP_SKILLS": "1", "HYPERFRAMES_NO_TELEMETRY": "1"}
# Every key HyperFrames 0.9.104 reads to reach a paid or vision service (env or project .env).
SECRET_KEYS = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENROUTER_API_KEY", "HYPERFRAMES_VERTEX_PROJECT_ID",
               "HYPERFRAMES_VERTEX_SERVICE_ACCOUNT", "HYPERFRAMES_VERTEX_ACCESS_TOKEN", "HEYGEN_API_KEY",
               "HEYGEN_ACCESS_TOKEN", "HYPERFRAMES_API_KEY", "HYPERFRAMES_AUDIO_API_KEY", "ELEVENLABS_API_KEY",
               "FIGMA_TOKEN", "GOOGLE_APPLICATION_CREDENTIALS", "GCS_CREDS", "PRODUCER_AUTH_TOKEN")
UPLOAD_KEYS = SECRET_KEYS  # older name, kept for callers
B, S = "boolean", "string"
HELP = {"help": B}
# command -> long flags (type), short aliases, upstream subcommand names and the ones allowed here.
COMMANDS: dict[str, dict] = {
    "init": {"flags": {"example": S, "non-interactive": B, "skip-skills": B, "tailwind": B, "resolution": S},
             "short": {"e": "example"}},
    "lint": {"flags": {"json": B, "verbose": B, "include-unmounted": B, "lint-verbose": B}},
    "check": {"flags": {k: B for k in ("json", "lint-verbose", "at-transitions", "collapse-static", "cache",
                                       "contrast", "craft", "strict", "prepare-media", "proxy", "browser-gpu",
                                       "snapshots", "include-unmounted")}
              | {k: S for k in ("samples", "range", "components", "at", "max-transition-samples", "max-issues",
                                "tolerance", "budget", "timeout", "caption-zone", "safe-zone", "frame-check", "layout")}},
    "snapshot": {"flags": {"output": S, "out": S, "output-dir": S, "frames": S, "at": S, "range": S,
                           "composition": S, "timeout": S, "angle": S, "end": B, "keep": B, "zoom": S,
                           "zoom-scale": S, "against": S, "review": B, "json": B, "describe": S, "proxy": B,
                           "browser-gpu": B},
                 "short": {"o": "output"}},
    "preview": {"flags": {"port": S, "force-new": B, "background": B, "foreground": B, "status": B, "stop": B,
                          "list": B, "kill-all": B, "lint-verbose": B, "open": B, "selection": B, "json": B,
                          "context": B, "context-fields": S, "context-detail": S}},
    "render": {"flags": {k: S for k in ("composition", "output", "fps", "quality", "format", "workers", "crf",
                                        "start", "end", "video-bitrate", "max-bitrate", "resolution",
                                        "protocol-timeout", "browser-timeout", "player-ready-timeout")}
               | {k: B for k in ("browser-gpu", "quiet", "lint-verbose", "debug", "best-effort", "wait", "strict",
                                 "strict-all", "json", "low-memory-mode")},
               "short": {"c": "composition", "o": "output", "f": "fps", "q": "quality", "w": "workers"}},
    "timeline": {"flags": {"component": S, "at": S, "range": S, "boundary": S, "generation": S, "offset": S,
                           "json": B},
                 "subs": {"move", "trim", "split", "delete", "set", "duplicate", "ids", "apply", "undo"}},
    "catalog": {"flags": {"type": S, "tag": S, "json": B, "human-friendly": B, "query": S}},
    "add": {"flags": {"dir": S, "json": B, "vars": S, "force": B}},
    "keyframes": {"flags": {"selector": S, "runtime": S, "json": B, "shot": S, "samples": S, "layout": S,
                            "from": S, "to": S, "angle": S, "fit": B, "ghost": B}},
    "info": {"flags": {"json": B, "media": B}},
    "compositions": {"flags": {"json": B}},
    "docs": {"flags": {}},
    "doctor": {"flags": {"json": B}},
}
WHY_NOT = {
    "skills": "writes into the shared skills master that all three Agents read",
    "update": "upgrades the CLI and rewrites every installed HyperFrames skill",
    "upgrade": "changes the installed CLI",
    "events": "usage report (off in this setup)", "feedback": "usage report (off in this setup)",
    "telemetry": "telemetry stays off in this setup", "usage": "reads the Agent's own login to query plan usage",
    "tts": "speech goes through voice-reply (ask female or male first)",
    "transcribe": "transcripts go through the shared Groq / faster-whisper route",
    "cloud": "uploads the project", "lambda": "renders on the person's AWS account",
    "cloudrun": "renders on the person's GCP account", "share": "uploads the project",
    "publish": "uploads the project", "auth": "signs in to an account", "billing": "spends money",
    "reverse": "uploads a video to a paid service", "media-use": "uses a HeyGen account",
    "figma": "uses a Figma token", "capture": "needs its own approval (vision upload, website fetch)",
    "audio": "can send audio to a paid provider", "open": "the desktop app is not part of this setup",
    "catch-up": "the desktop app is not part of this setup", "templates": "not part of this workflow",
}

def launcher() -> Path:
    """The shared launcher: <skills root>/hyperframes/scripts/plugin-cli.mjs, or $CAV_HF_LAUNCHER."""
    override = os.environ.get("CAV_HF_LAUNCHER")
    if override:
        return Path(override).expanduser()
    # scripts/ -> code-animation-video/ -> <skills root>; resolve() follows an agent's skills symlink
    return Path(__file__).resolve().parents[2] / "hyperframes" / "scripts" / "plugin-cli.mjs"


def cli_command(version: str = "latest") -> list[str]:
    """`node <launcher> --cli-version <version>`; append the HyperFrames subcommand and its arguments."""
    node = shutil.which("node")
    if not node:
        sys.exit("STOP: node not found on PATH (the HyperFrames CLI needs Node.js 22+)")
    path = launcher()
    if not path.is_file():
        sys.exit(f"STOP: HyperFrames launcher not found at {path}; the shared `hyperframes` skill "
                 "must sit beside code-animation-video (or set CAV_HF_LAUNCHER)")
    return [node, str(path), "--cli-version", version]


def cli_env(drop_upload_keys: bool = True) -> dict[str, str]:
    """Environment for a CLI call: skills untouched, no telemetry, and every provider key set to "".

    Empty, not deleted: upstream's .env loader only fills a key that is absent (`key in env`), so an
    empty value also stops a project .env from supplying one (measured against 0.9.104's module).
    """
    env = dict(os.environ, **SAFE_ENV)
    if drop_upload_keys:
        env.update({key: "" for key in SECRET_KEYS})
    return env


def dotenv_files(args: list[str], cwd: Path | None = None) -> list[Path]:
    """`.env` files the CLI could load: the working folder's, and any project folder named in args."""
    cwd = cwd or Path.cwd()
    found = [cwd / ".env"] if (cwd / ".env").is_file() else []
    for arg in args:
        if arg.startswith("-"):
            continue
        path = (cwd / arg).resolve()
        if path.is_dir() and (path / ".env").is_file() and path / ".env" not in found:
            found.append(path / ".env")
    return found


def _refuse(reason: str) -> tuple[None, str]:
    return None, reason


def guard(args: list[str]) -> tuple[list[str] | None, str | None]:
    """(arguments to run, None) or (None, reason). Reads argv the way upstream does; see the module doc."""
    args = list(args)
    if args[:1] == ["help"]:  # upstream: `help X` -> `X --help`
        args = args[1:] + ["--help"]
    if "--" in args:
        return _refuse("`--` is not used in this workflow (upstream would still find a command after it)")
    if args and args[0] == "--script":
        return _refuse("`--script` makes the launcher run an arbitrary Node script")
    words = [i for i, a in enumerate(args) if not a.startswith("-")]
    if not words:
        if args and all(a in ("--version", "-V", "--help", "-h") for a in args):
            return args, None
        return _refuse("no command given; flags alone are not run here")
    at = words[0]
    command = args[at]
    if command not in COMMANDS:
        why = WHY_NOT.get(command) or ("a folder name would open the desktop app" if Path(command).is_dir()
                                       else "not on hf_cli.py's allowlist")
        return _refuse(f"`{command}`: {why}")
    for pre in args[:at]:
        if pre not in ("--json", "--help", "-h"):
            return _refuse(f"`{pre}` before the command: put flags after `{command}`")
    spec = COMMANDS[command]
    flags = dict(spec["flags"], **HELP)
    short = dict(spec.get("short", {}), h="help")
    rest = args[at + 1:]
    subs = spec.get("subs", set())
    first_word = next((a for a in rest if not a.startswith("-")), None)
    if first_word in subs:  # citty picks the subcommand from the first word, even a flag's value
        return _refuse(f"`{command} {first_word}` edits the project; only reading `{command}` runs here")
    seen: dict[str, list[str | None]] = {}
    i = 0
    while i < len(rest):
        tok = rest[i]
        i += 1
        if not tok.startswith("-") or tok == "-":
            continue  # positional (project folder, block name, docs topic)
        if tok.startswith("--"):
            name, eq, value = tok[2:].partition("=")
            negated = name.startswith("no-") and name[3:] in flags
            if negated:
                name = name[3:]
                if flags[name] == S and name != "describe":
                    return _refuse(f"`{tok}`: `--no-` only applies to boolean flags")
        else:
            body, eq, value = tok[1:].partition("=")
            if len(body) != 1 or body not in short:
                return _refuse(f"`{tok}`: only these short flags run here: "
                               + ", ".join(f"-{k}" for k in sorted(short)))
            name, negated = short[body], False
        if name not in flags:
            return _refuse(f"`{tok}` is not an allowed flag for `{command}`")
        if flags[name] == B or negated:
            if eq:
                return _refuse(f"`{tok}`: write boolean flags as `--{name}` or `--no-{name}`")
            seen.setdefault(name, []).append("false" if negated else "true")
            continue
        if not eq:
            value = rest[i] if i < len(rest) and not rest[i].startswith("-") else ""
            i += 1 if value else 0
        seen.setdefault(name, []).append(value)
    if command == "snapshot" and "describe" in seen:
        values = seen["describe"]
        if len(values) != 1 or values[0] != "false":
            return _refuse("`snapshot --describe` sends every frame to Gemini; only `--describe false` "
                           "(exactly, once) or `--no-describe` runs here")
    if command == "init":
        if "false" in seen.get("skip-skills", []):
            return _refuse("`init --no-skip-skills` would write into the shared skills master")
        if "skip-skills" not in seen:
            args = args + ["--skip-skills"]
    return args, None


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    dry = version = None
    while args and args[0] in ("--dry-run", "--cli-version"):
        if args.pop(0) == "--dry-run":
            dry = True
        elif args:
            version = args.pop(0)
    if not args or args in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    version = version or os.environ.get("CAV_HF_CLI_VERSION") or "latest"
    if not re.fullmatch(r"latest|\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?", version):
        print(f"STOP: --cli-version takes latest or an exact version, not {version!r}", file=sys.stderr)
        return 2
    allowed, refused = guard(args)
    if refused:
        print(f"STOP: refused: {refused}", file=sys.stderr)
        return 2
    envs = dotenv_files(allowed)
    if envs:
        print("STOP: HyperFrames loads provider keys from a project .env before every command: "
              + ", ".join(str(e) for e in envs) + ". Move it out of the project "
              "(keys belong in ~/.codex/secrets) and run again.", file=sys.stderr)
        return 2
    command = cli_command(version) + allowed
    if dry:
        print("run=" + shlex.join(command) + "  (provider keys set empty: " + ", ".join(SECRET_KEYS)
              + "; no project .env found)")
        return 0
    return subprocess.run(command, env=cli_env()).returncode


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HF_CLI_PY_AB0B8BDDDF

# code-animation-video/scripts/hf_official.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_official.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hf_official.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HF_OFFICIAL_PY_96D0B90233'
#!/usr/bin/env python3
"""RETIRED (2026-11-29). Kept only so an old command or schedule fails loudly instead of silently.

This script used to keep a private sparse clone of the official HyperFrames workflow skills
(`faceless-explainer` and its siblings) and start projects with `hyperframes init`. Upstream
retired those workflow skills on 2026-10-21 (commit 6882293) and moved their knowledge into the
shared `hyperframes` skill's references, so mode A no longer needs the official copy:

  hf_official.py new <dir>   ->  python3 explainer_build.py new <dir>
  hf_official.py fetch|path  ->  nothing to fetch; the frame presets ship with the local
                                 `hyperframes` skill (assets/frame-presets/), and the mechanical
                                 steps are `explainer_build.py` (preset, sync-durations, packets,
                                 captions, assemble, transitions, build)
  the HyperFrames CLI        ->  python3 hf_cli.py <command> (the shared launcher)

The old cache ($CAV_HF_HOME, else $AGENT_DATA_HOME/hyperframes-official, else
~/.local/share/agent-tools/hyperframes-official) is regenerable data nothing reads any more;
it can go to the trash. Every invocation prints this notice and exits 2.
"""
from __future__ import annotations

import sys

sys.stdout.reconfigure(errors="replace")

NOTICE = (
    "hf_official.py is retired (2026-11-29): upstream retired the faceless-explainer workflow on "
    "2026-10-21 (6882293), and mode A now runs on this skill's own scripts.\n"
    "  start a project:      python3 <skill>/scripts/explainer_build.py new <dir>\n"
    "  presets and assembly: python3 <skill>/scripts/explainer_build.py --help\n"
    "  HyperFrames CLI:      python3 <skill>/scripts/hf_cli.py <command>\n"
    "  nothing to fetch any more: remove `hf_official.py fetch` from schedules such as "
    "weekly-update-check.conf; the old cache (~/.local/share/agent-tools/hyperframes-official) "
    "can be moved to the trash."
)


def main(argv: list[str] | None = None) -> int:
    print(NOTICE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HF_OFFICIAL_PY_96D0B90233

# code-animation-video/scripts/hw_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hw_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/hw_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HW_CHECK_PY_482E0856A6'
"""Check this machine and recommend settings for a motion-explainer run.

Detects CPU cores, RAM, NVIDIA GPU + VRAM (via nvidia-smi) and free disk, then prints
recommendations. Every recommendation is an ESTIMATE from rules of thumb, not a benchmark —
see references/hardware.md for the reasoning and the measured data points.

  python3 hw_check.py [--project <dir>]    # --project: check free disk where the film will live

Adapted from mathruffian-dot/claude-motion-explainer (MIT): narration now always goes through
the shared voice-reply route, and AI video recommends local H3 on a 64 GB Apple Silicon Mac with
media-asset-kit's h3local installed, otherwise a cloud or Colab route when the GPU is too small;
see references/third-party-licenses.md. Read-only: it never installs or starts anything.
"""
import argparse
import ctypes
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console


def ram_gb():
    system = platform.system()
    try:
        if system == "Windows":
            class MEMSTAT(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MEMSTAT()
            m.dwLength = ctypes.sizeof(MEMSTAT)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / 2**30, m.ullAvailPhys / 2**30
        if system == "Linux":
            info = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                k, v = line.split(":", 1)
                info[k] = int(v.split()[0]) * 1024
            return info["MemTotal"] / 2**30, info.get("MemAvailable", 0) / 2**30
        if system == "Darwin":
            total = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout)
            return total / 2**30, None
    except Exception:
        pass
    return None, None


def system_is_mac():
    return platform.system() == "Darwin"


def media_kit_home():
    """Same lookup as media-asset-kit's media_kit.py (MEDIA_KIT_HOME, then AGENT_DATA_HOME)."""
    env = os.environ.get("MEDIA_KIT_HOME", "").strip()
    if env:
        return Path(env).expanduser()
    data = os.environ.get("AGENT_DATA_HOME", "").strip()
    if data:
        return Path(data).expanduser() / "media-asset-kit"
    return Path.home() / ".local/share/agent-tools/media-asset-kit"


def h3local_installed():
    """media-asset-kit component h3local: the files media_kit.py status checks plus its recorded smoke test."""
    home = media_kit_home()
    root = home / "h3"
    try:
        state = json.loads((home / "install-state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    loras = root / "ComfyUI" / "models" / "loras"
    return ((root / "venv" / "bin" / "python").exists() and (root / "ComfyUI" / "main.py").exists()
            and loras.is_dir() and any(loras.glob("dmad*")) and bool(state.get("h3local", {}).get("smoke")))


def gpus():
    exe = shutil.which("nvidia-smi")
    if not exe:
        return []
    out = subprocess.run([exe, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True)
    found = []
    for line in out.stdout.strip().splitlines():
        name, _, mem = line.rpartition(",")
        try:
            found.append((name.strip(), int(mem.strip()) / 1024))
        except ValueError:
            pass
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()

    cores = os.cpu_count() or 1
    total, avail = ram_gb()
    gpu = gpus()
    free = shutil.disk_usage(Path(a.project).resolve().anchor or "/").free / 2**30
    vram = max((v for _, v in gpu), default=0)

    print("== This machine")
    print(f"  OS        {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"  CPU       {cores} logical cores")
    print(f"  RAM       {total:.1f} GB total" + (f", {avail:.1f} GB free" if avail else "") if total else "  RAM       unknown")
    print("  GPU       " + ("; ".join(f"{n} ({v:.0f} GB VRAM)" for n, v in gpu) if gpu else "no NVIDIA GPU found (nvidia-smi missing)"))
    print(f"  Disk      {free:.0f} GB free on the project drive")

    print("\n== Recommendations (estimates — see references/hardware.md)")
    # narration: one shared route on every machine; the GPU only matters for local AI video
    print("  Narration          voice-reply via narrate_lines.py (ask male/female first; private text: --engine say)")
    apple_64 = system_is_mac() and platform.machine() == "arm64" and (total or 0) >= 63.5
    if vram >= 30:
        h3 = ("local MiniMax H3 is possible (~26 GB VRAM measured): ComfyUI + scripts/h3_runner.py; "
              "the media-asset-kit cloud API needs no setup")
    elif apple_64 and h3local_installed():
        h3 = ("local MiniMax H3 on this Mac (media-asset-kit h3local): ai_video.py run --runner h3local; "
              "cards at 672x384 take about 4 min per 3 s clip (full 1344x768 about 3.5x); no upload, no cost")
    elif apple_64:
        h3 = ("this Mac can run H3 locally after media-asset-kit `media_kit.py install h3local` (about 50 GB, "
              "ask first); until then the media-asset-kit cloud API (paid, estimate first) or Colab")
    else:
        h3 = ("no local H3 (needs ~26 GB NVIDIA VRAM): media-asset-kit cloud API (paid, estimate first) "
              "or local-ai-short-film on Colab, or ai_video.py prompt + generate elsewhere")
    print(f"  AI video (H3)      {h3}")
    # render workers
    if total is None:
        workers = "2 (RAM unknown — start low)"
    elif total <= 8.5:
        workers = "1 (8 GB or less: one render at a time, nothing heavy alongside)"
    elif total < 16:
        workers = "2"
    else:
        workers = "auto (HyperFrames default)"
    if cores < 4 and "auto" in workers:
        workers = "2 (few CPU cores)"
    print(f"  Render workers     hyperframes render --workers {workers.split()[0]}   [{workers}]")
    print("  Review renders     always --quality draft; --quality high only for the final render")
    # sub-agent dispatch
    if total is not None and total < 16:
        waves = "waves of 3 (workers may open local preview browsers at the same time)"
    else:
        waves = "all frames at once"
    print(f"  Frame sub-agents   {waves}")
    print("  Fonts              run scripts/subset_fonts.py last (CJK fonts 12-17 MB -> a few hundred KB)")
    if system_is_mac():
        print("  Apple Silicon      no NVIDIA path; renders use the CPU and the shared memory above")
    if free < 10:
        print(f"  Disk               only {free:.0f} GB free — renders and frame caches need room "
              "(narration always goes through voice-reply, which keeps its own engines and models)")
    print("\n  Measured reference: 24 cores / 95 GB RAM / RTX 5090 -> 105 s film, draft render ~75-80 s,")
    print("  high-quality ~85-90 s, 3 render workers chosen by 'auto'. Slower machines take proportionally longer.")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_HW_CHECK_PY_482E0856A6

# code-animation-video/scripts/lyrics_timeline.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/lyrics_timeline.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/lyrics_timeline.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_LYRICS_TIMELINE_PY_C35C0A3F95'
#!/usr/bin/env python3
"""Build, align, check and export a per-line lyric or narration timeline.

The user's text file is the only source of truth for wording. STT output is
used for *timing only*: its words are matched character by character against
the authoritative lines, and its spelling never reaches the timeline.

Text file format (UTF-8):
    [主歌一]          a line in square brackets is a section label, not shown
    第一句歌詞         every other non-empty line is one on-screen cue
    第二句歌詞
                      blank lines are ignored

Section labels may be Chinese or English ([副歌], [Chorus], [Pre-Chorus],
[Final Chorus] ...); each cue also gets a normalised `section_kind`.

Subcommands:
    init      create timeline.json with every cue untimed
    align     fill cue times from one or more STT files (.srt, Groq verbose
              .json, or stt_words.py .json); re-run with no --stt to reuse them
    gaps      list the time windows of cues that still need review, with the
              stt_words.py command that re-listens to each window
    set       fix one cue's start and/or end (manual, or --estimated)
    sections  list sections with their first-line times (--times for check_render)
    check     verbatim, order, overlap, duration, two-line and sync-status checks
    srt       export SRT (max two lines per cue)
    js        export timeline.js (window.CUE_TIMELINE) for the composition

Needs only Python 3.9+. ffprobe is used when --audio is given.
"""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

LABEL = re.compile(r"^\s*\[(.+?)\]\s*$")
SRT_TIME = re.compile(
    r"(\d+):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{1,3})"
)
BREAK_AFTER = set("，、。！？；：,.!?;: 　")
LEAD_IN = 0.15        # show a cue slightly before the voice starts
TAIL = 0.4            # hold after the voice ends when the next cue is far away
MIN_CONFIDENCE = 0.6  # below this a cue needs a human/listening check
KEPT = ("manual", "estimated")  # sources that align never overwrites
SECTION_KINDS = (  # order matters: pre-chorus before chorus
    ("pre-chorus", ("pre-chorus", "prechorus", "pre chorus", "導歌", "預副歌", "副歌前")),
    ("chorus", ("chorus", "hook", "副歌")),
    ("verse", ("verse", "主歌")),
    ("bridge", ("bridge", "橋段", "橋")),
    ("intro", ("intro", "前奏")),
    ("outro", ("outro", "ending", "尾奏", "尾聲", "結尾")),
    ("interlude", ("interlude", "instrumental", "間奏")),
)


# ---------- shared helpers ----------

def read_text_file(path: Path) -> list[dict]:
    cues, section = [], None
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        match = LABEL.match(line)
        if match:
            section = match.group(1).strip()
            continue
        cues.append({"text": line.strip(), "section": section})
    if not cues:
        sys.exit(f"STOP: no cue lines found in {path}")
    return cues


def section_kind(label) -> str:
    text = (label or "").lower()
    for kind, words in SECTION_KINDS:
        if any(w in text for w in words):
            return kind
    return "other" if text else "none"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audio_duration(path: Path) -> float:
    probe = shutil.which("ffprobe")
    if not probe:
        sys.exit("STOP: ffprobe not found on PATH")
    out = subprocess.run(
        [probe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=False,
    )
    if out.returncode or not out.stdout.strip():
        sys.exit(f"STOP: cannot read duration of {path}")
    return round(float(out.stdout.strip()), 3)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def width(text: str) -> float:
    return sum(1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.5 for ch in text)


def wrap(text: str, max_width: float) -> list[str]:
    """Split into at most two balanced lines, preferring punctuation or spaces."""
    if width(text) <= max_width:
        return [text]
    best, best_cost = None, None
    total = width(text)
    for i in range(1, len(text)):
        left, right = text[:i].rstrip(), text[i:].lstrip()
        if not left or not right:
            continue
        cost = abs(width(left) - width(right))
        if text[i - 1] in BREAK_AFTER or text[i] == " ":
            cost -= total * 0.25
        if best_cost is None or cost < best_cost:
            best, best_cost = [left, right], cost
    return best or [text]


def normalise(text: str, to_simplified=None) -> str:
    if to_simplified:
        text = to_simplified(text)
    return "".join(
        ch.lower() for ch in text
        if not unicodedata.category(ch).startswith(("P", "S", "Z", "C"))
    )


def simplifier():
    """Use OpenCC when installed so traditional/simplified variants still match."""
    try:
        import opencc  # type: ignore
    except ImportError:
        return None
    for config in ("t2s", "t2s.json"):
        try:
            return opencc.OpenCC(config).convert
        except Exception:  # noqa: BLE001 - try the next config name
            continue
    return None


def fmt_srt(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ---------- STT parsing ----------

def stt_units(path: Path) -> list[tuple[str, float, float]]:
    """Return (text, start, end) units, word-level when the JSON has words."""
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        words = data.get("words") or [
            w for seg in data.get("segments", []) for w in (seg.get("words") or [])
        ]
        if words:
            return [(w.get("word", w.get("text", "")), float(w["start"]), float(w["end"])) for w in words]
        return [(s.get("text", ""), float(s["start"]), float(s["end"])) for s in data.get("segments", [])]
    units, block = [], []
    for line in path.read_text(encoding="utf-8-sig").splitlines() + [""]:
        if line.strip():
            block.append(line)
            continue
        for i, row in enumerate(block):
            match = SRT_TIME.search(row)
            if match:
                g = [int(x) for x in match.groups()]
                start = g[0] * 3600 + g[1] * 60 + g[2] + int(str(g[3]).ljust(3, "0")) / 1000
                end = g[4] * 3600 + g[5] * 60 + g[6] + int(str(g[7]).ljust(3, "0")) / 1000
                units.append((" ".join(block[i + 1:]), start, end))
                break
        block = []
    return units


def char_times(units, to_simplified):
    """Spread each unit's time over its characters. Also return, per character,
    (unit start, unit end, previous unit end, next unit start) so extrapolation
    can stop at a stretch where nothing was heard."""
    kept = [(normalise(text, to_simplified), start, end) for text, start, end in units]
    kept = [k for k in kept if k[0]]
    chars, times, bounds = [], [], []
    for n, (norm, start, end) in enumerate(kept):
        prev_end = kept[n - 1][2] if n else 0.0
        next_start = kept[n + 1][1] if n + 1 < len(kept) else float("inf")
        step = (end - start) / len(norm)
        for i, ch in enumerate(norm):
            chars.append(ch)
            times.append((start + i * step, start + (i + 1) * step))
            bounds.append((start, end, prev_end, next_start))
    return "".join(chars), times, bounds


# ---------- subcommands ----------

def cmd_init(args) -> int:
    cues = read_text_file(args.text)
    data = {
        "version": 1,
        "kind": args.kind,
        "source_text": str(args.text),
        "source_text_sha256": sha256(args.text),
        "audio": str(args.audio) if args.audio else None,
        "audio_duration_s": audio_duration(args.audio) if args.audio else None,
        "cues": [
            {"id": i + 1, "section": c["section"], "section_kind": section_kind(c["section"]),
             "text": c["text"], "start": None, "end": None, "confidence": None, "source": "unset"}
            for i, c in enumerate(cues)
        ],
    }
    save(args.out, data)
    print(f"cues={len(cues)} timeline={args.out}")
    return 0


def file_window(path: Path):
    """The (start, end) window a stt_words.py file covers, or None for a whole-song file."""
    if path.suffix.lower() != ".json":
        return None
    window = json.loads(path.read_text(encoding="utf-8")).get("window")
    if not window:
        return None
    lo = float(window[0] or 0.0)
    hi = float(window[1]) if window[1] is not None else float("inf")
    return lo, hi


def cue_candidates(cues: list[dict], units, to_simplified, window=None) -> list[tuple[float, float | None, float | None]]:
    """Align one STT file; return (confidence, start, end) for every cue.
    A windowed file only offers candidates that start inside its window."""
    stt_text, stt_time, stt_bounds = char_times(units, to_simplified)
    lyric_chars, owner = [], []
    for idx, cue in enumerate(cues):
        norm = normalise(cue["text"], to_simplified)
        lyric_chars.extend(norm)
        owner.extend((idx, pos) for pos in range(len(norm)))
    hits: dict[int, list[tuple[float, float, int]]] = {}
    if stt_text:
        matcher = SequenceMatcher(None, "".join(lyric_chars), stt_text, autojunk=False)
        for block in matcher.get_matching_blocks():
            if block.size < 2:  # lone shared characters are noise, not alignment
                continue
            for k in range(block.size):
                idx, pos = owner[block.a + k]
                start, end = stt_time[block.b + k]
                hits.setdefault(idx, []).append((start, end, pos, block.b + k))
    result = []
    for idx, cue in enumerate(cues):
        length = len(normalise(cue["text"], to_simplified)) or 1
        matched = densest_cluster(hits.get(idx, []), window=max(4.0, 1.2 * length))
        confidence = round(min(1.0, len(matched) / length), 2)
        start, end = extrapolate(matched, length) if matched else (None, None)
        if matched:  # never stretch across more than a second of silence or music
            first = min(matched, key=lambda t: t[2])
            last = max(matched, key=lambda t: t[2])
            u_start, _, prev_end, _ = stt_bounds[first[3]]
            _, u_end, _, next_start = stt_bounds[last[3]]
            start = max(start, u_start if u_start - prev_end > 1.0 else prev_end)
            end = min(end, u_end + 0.3 if next_start - u_end > 1.0 else next_start)
        if window and start is not None and not (window[0] - 1.0 <= start <= window[1] + 1.0):
            confidence, start, end = 0.0, None, None
        result.append((confidence, start, end))
    return result


def best_chain(cues: list[dict], per_file, keep_fixed: bool) -> dict[int, tuple]:
    """Pick at most one candidate per cue so that starts increase with cue order
    and total confidence is highest (a weighted longest increasing chain).
    Greedy picking fails on repeated choruses: one confident match in the
    wrong chorus pushes every later line out of order."""
    nodes = []  # (cue index, start, end, weight, confidence, file index)
    for idx, cue in enumerate(cues):
        if keep_fixed and cue.get("source") in KEPT and cue.get("start") is not None:
            nodes.append((idx, cue["start"], cue["end"], 1000.0, None, -1))
            continue
        for n, cands in enumerate(per_file):
            conf, start, end = cands[idx]
            if conf >= 0.3 and start is not None:
                nodes.append((idx, start, end, conf + (0.001 if n == 0 else 0.0), conf, n))
    nodes.sort(key=lambda node: (node[0], node[1]))
    score = [0.0] * len(nodes)
    back = [-1] * len(nodes)
    for i, node in enumerate(nodes):
        score[i] = node[3]
        for j in range(i):
            prev = nodes[j]
            if prev[0] < node[0] and prev[1] < node[1] and score[j] + node[3] > score[i]:
                score[i], back[i] = score[j] + node[3], j
    chosen: dict[int, tuple] = {}
    i = max(range(len(nodes)), key=lambda k: score[k]) if nodes else -1
    while i >= 0:
        chosen[nodes[i][0]] = nodes[i]
        i = back[i]
    return chosen


def cmd_align(args) -> int:
    """Align every STT file separately, then choose per cue among all files the
    in-order combination with the highest total confidence."""
    data = load(args.timeline)
    to_simplified = simplifier()
    if not to_simplified:
        print("WARN  OpenCC is not available to this Python: simplified STT text (local "
              "faster-whisper) will mostly fail to match Traditional lyrics. Run this script "
              "with python-tools-python, or install opencc for this interpreter.", file=sys.stderr)
    paths = args.stt or [Path(p) for p in data.get("stt_files", [])]
    if not paths:
        sys.exit("STOP: give --stt (no STT files are recorded in this timeline yet)")
    cues = data["cues"]
    per_file = []
    for path in paths:
        if not path.is_file():
            sys.exit(f"STOP: STT file not found: {path}")
        per_file.append(cue_candidates(cues, stt_units(path), to_simplified, file_window(path)))

    chosen = best_chain(cues, per_file, keep_fixed=not args.overwrite_manual)
    used = [0] * len(paths)
    for idx, cue in enumerate(cues):
        if cue.get("source") in KEPT and not args.overwrite_manual:
            continue
        pick = chosen.get(idx)
        if pick:
            _, start, end, _, confidence, n = pick
            cue["start"], cue["end"] = round(max(0.0, start), 3), round(end, 3)
            cue["confidence"], cue["source"], cue["stt"] = confidence, "stt-aligned", paths[n].name
            used[n] += 1
        else:  # unmatched, or only matches that break the order: place it between neighbours
            cue["confidence"] = max((cands[idx][0] for cands in per_file), default=0.0)
            cue["start"] = cue["end"] = None
            cue["source"] = "interpolated"
            cue.pop("stt", None)
    fill_gaps(cues, data.get("audio_duration_s"))
    polish(cues, data.get("audio_duration_s"))
    for cue in cues:
        cue.setdefault("section_kind", section_kind(cue.get("section")))
    data["stt_files"] = [str(p) for p in paths]
    data.pop("stt_file", None)
    data["opencc_used"] = bool(to_simplified)
    save(args.timeline, data)
    review = [c["id"] for c in cues if needs_review(c)]
    print(f"aligned={sum(c['source'] == 'stt-aligned' for c in cues)}/{len(cues)} "
          f"needs_review={len(review)} opencc={'yes' if to_simplified else 'no'}")
    for path, count in zip(paths, used):
        print(f"  cues_from {path.name}={count}")
    if review:
        print("needs_review_ids=" + ",".join(map(str, review)))
        print("next: lyrics_timeline.py gaps " + str(args.timeline))
    return 0


def extrapolate(matched: list[tuple[float, float, int]], length: int) -> tuple[float, float]:
    """Stretch matched characters out to the cue's first and last character."""
    first = min(matched, key=lambda t: t[2])
    last = max(matched, key=lambda t: t[2])
    span = last[2] - first[2] + 1
    per_char = (last[1] - first[0]) / span if span > 1 else first[1] - first[0]
    per_char = min(0.8, max(0.08, per_char))
    return first[0] - first[2] * per_char, last[1] + (length - 1 - last[2]) * per_char


def densest_cluster(times: list[tuple], window: float) -> list[tuple]:
    """Keep the largest group of matched characters that fits in one window."""
    if not times:
        return []
    times = sorted(times)
    best, lo = (0, 0), 0
    for hi in range(len(times)):
        while times[hi][0] - times[lo][0] > window:
            lo += 1
        if hi - lo > best[1] - best[0]:
            best = (lo, hi)
    return times[best[0]: best[1] + 1]


def fill_gaps(cues: list[dict], duration) -> None:
    """Spread untimed cues between their timed neighbours by text length."""
    i = 0
    while i < len(cues):
        if cues[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < len(cues) and cues[j]["start"] is None:
            j += 1
        left = cues[i - 1]["end"] if i > 0 else 0.0
        right = cues[j]["start"] if j < len(cues) else (duration or left + 3.0 * (j - i))
        weights = [max(1.0, width(c["text"])) for c in cues[i:j]]
        span = max(0.0, right - left)
        t = left
        for c, w in zip(cues[i:j], weights):
            step = span * w / sum(weights)
            c["start"], c["end"] = round(t, 3), round(t + step, 3)
            c["source"] = "interpolated"
            c["confidence"] = c.get("confidence") or 0.0
            t += step
        i = j


def polish(cues: list[dict], duration) -> None:
    """Lead in, hold through short gaps, and remove overlaps."""
    for i, cue in enumerate(cues):
        if cue["source"] in KEPT:
            continue
        prev_end = cues[i - 1]["end"] if i else 0.0
        cue["start"] = round(max(prev_end, cue["start"] - LEAD_IN, 0.0), 3)
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else None
        if nxt is not None:
            gap = nxt - cue["end"]
            cue["end"] = round(nxt - 0.05 if gap < 1.0 else cue["end"] + TAIL, 3)
        else:
            cue["end"] = round(cue["end"] + TAIL, 3)
        if duration:
            cue["end"] = round(min(cue["end"], duration), 3)


def needs_review(cue: dict) -> bool:
    return cue["source"] in ("interpolated", "unset", "estimated") or (
        cue["source"] == "stt-aligned" and (cue.get("confidence") or 0) < MIN_CONFIDENCE
    )


def cmd_set(args) -> int:
    data = load(args.timeline)
    cue = next((c for c in data["cues"] if c["id"] == args.id), None)
    if not cue:
        sys.exit(f"STOP: no cue with id {args.id}")
    if args.start is None and args.end is None:
        sys.exit("STOP: give --start and/or --end")
    start = round(args.start, 3) if args.start is not None else cue["start"]
    end = round(args.end, 3) if args.end is not None else cue["end"]
    if start is None or end is None or end <= start:
        sys.exit(f"STOP: cue {cue['id']} would run {start} -> {end}; give both --start and --end")
    position = data["cues"].index(cue)
    prev = data["cues"][position - 1] if position > 0 else None
    nxt = data["cues"][position + 1] if position + 1 < len(data["cues"]) else None
    if nxt and nxt.get("start") is not None and end > nxt["start"]:
        sys.exit(f"STOP: cue {cue['id']} would end at {end} after cue {nxt['id']} starts "
                 f"({nxt['start']}); give a smaller --end or move cue {nxt['id']} first")
    if prev and prev.get("end") is not None and prev["end"] > start - 0.05:
        trimmed = round(start - 0.05, 3)
        if prev.get("start") is not None and trimmed <= prev["start"]:
            sys.exit(f"STOP: cue {cue['id']} would start before cue {prev['id']} does; "
                     f"move cue {prev['id']} first")
        print(f"cue {prev['id']} end trimmed {prev['end']} -> {trimmed} to avoid overlap")
        prev["end"] = trimmed
    cue["start"], cue["end"] = start, end
    if args.estimated:
        cue["source"], cue["confidence"] = "estimated", 0.0
    else:
        cue["source"], cue["confidence"] = "manual", 1.0
    save(args.timeline, data)
    print(f"cue {cue['id']} {start} -> {end} {cue['source']}")
    print("next: lyrics_timeline.py align " + str(args.timeline)
          + "   (re-flows the untimed neighbours; manual and estimated cues are kept)")
    return 0


def cmd_gaps(args) -> int:
    data = load(args.timeline)
    cues = data["cues"]
    duration = data.get("audio_duration_s")
    audio = data.get("audio") or "<song>"
    text = data.get("source_text") or "<lyrics.txt>"
    i, found = 0, 0
    while i < len(cues):
        if not needs_review(cues[i]):
            i += 1
            continue
        j = i
        while j < len(cues) and needs_review(cues[j]):
            j += 1
        lo = cues[i - 1]["end"] - args.pad if i > 0 and cues[i - 1]["end"] is not None else 0.0
        hi = cues[j]["start"] + args.pad if j < len(cues) and cues[j]["start"] is not None else duration
        lo = round(max(0.0, lo), 2)
        hi = round(hi, 2) if hi is not None else None
        ids = ",".join(str(c["id"]) for c in cues[i:j])
        found += 1
        print(f"gap {found}: cues {ids}  window {lo} - {hi}")
        out = Path(args.timeline).with_name(f"stt.local-{int(lo)}-{int(hi) if hi else 'end'}.json")
        end_arg = f" --end {hi}" if hi is not None else ""
        print(f"  audio-to-md-python \"{Path(__file__).resolve().with_name('stt_words.py')}\" \"{audio}\" --start {lo}{end_arg} "
              f"--prompt-file \"{text}\" --out \"{out}\"")
        i = j
    if not found:
        print("gaps=0 every cue is confirmed by an STT match or set by hand")
    else:
        print(f"gaps={found}; then: lyrics_timeline.py align {args.timeline} --stt <first STT> --stt <each new file>")
    return 0


def cmd_sections(args) -> int:
    data = load(args.timeline)
    runs: list[dict] = []
    for cue in data["cues"]:
        kind = cue.get("section_kind") or section_kind(cue.get("section"))
        if runs and runs[-1]["label"] == cue.get("section") and runs[-1]["last_id"] == cue["id"] - 1:
            runs[-1]["end"], runs[-1]["last_id"] = cue["end"], cue["id"]
            continue
        runs.append({"label": cue.get("section"), "kind": kind, "start": cue["start"],
                     "end": cue["end"], "first_id": cue["id"], "last_id": cue["id"]})
    picked = [r for r in runs if not args.kind or r["kind"] == args.kind]
    if args.times:
        print(",".join(str(r["start"]) for r in picked if r["start"] is not None))
        return 0
    for r in picked:
        print(f"{r['kind']:<11} {str(r['label']):<16} cues {r['first_id']}-{r['last_id']}  "
              f"{r['start']} - {r['end']}")
    return 0


def cmd_check(args) -> int:
    data = load(args.timeline)
    errors, warnings = [], []
    cues = data["cues"]
    text_path = args.text or Path(data["source_text"])
    if not text_path.is_file():
        errors.append(f"source text not found: {text_path}")
    else:
        expected = [c["text"] for c in read_text_file(text_path)]
        actual = [c["text"] for c in cues]
        if expected != actual:
            for n, (e, a) in enumerate(zip(expected, actual), 1):
                if e != a:
                    errors.append(f"cue {n} text differs from the source: {a!r} != {e!r}")
                    break
            if len(expected) != len(actual):
                errors.append(f"cue count {len(actual)} != source line count {len(expected)}")
        if data.get("source_text_sha256") and data["source_text_sha256"] != sha256(text_path):
            warnings.append("source text changed after init; re-run init/align")
    duration = audio_duration(args.audio) if args.audio else data.get("audio_duration_s")
    prev_end = 0.0
    for cue in cues:
        cid, start, end = cue["id"], cue["start"], cue["end"]
        if start is None or end is None:
            errors.append(f"cue {cid} has no time")
            continue
        if end <= start:
            errors.append(f"cue {cid} ends before it starts ({start} -> {end})")
        if start < prev_end - 0.01:
            errors.append(f"cue {cid} overlaps the previous cue ({start} < {prev_end})")
        if duration and end > duration + 0.05:
            errors.append(f"cue {cid} ends after the audio ({end} > {duration})")
        if end - start < 0.6:
            warnings.append(f"cue {cid} is on screen only {end - start:.2f}s")
        lines = wrap(cue["text"], args.max_width)
        if len(lines) > 2 or any(width(line) > args.max_width for line in lines):
            errors.append(f"cue {cid} does not fit two lines of {args.max_width} wide chars")
        prev_end = max(prev_end, end or 0)
    review = [c["id"] for c in cues if needs_review(c)]
    status = "verified" if not review and not errors else "needs-review"
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    if review:
        print("REVIEW cues not confirmed by STT match: " + ",".join(map(str, review)))
    print(f"cues={len(cues)} errors={len(errors)} warnings={len(warnings)} sync_status={status}")
    return 1 if errors else 0


def cmd_srt(args) -> int:
    data = load(args.timeline)
    blocks = []
    for n, cue in enumerate(data["cues"], 1):
        if cue["start"] is None or cue["end"] is None:
            sys.exit(f"STOP: cue {cue['id']} has no time; run align or set first")
        text = "\n".join(wrap(cue["text"], args.max_width))
        blocks.append(f"{n}\n{fmt_srt(cue['start'])} --> {fmt_srt(cue['end'])}\n{text}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(blocks), encoding="utf-8")
    print(f"srt={args.out} cues={len(blocks)}")
    return 0


def cmd_js(args) -> int:
    data = load(args.timeline)
    payload = {
        "kind": data.get("kind"),
        "audio_duration_s": data.get("audio_duration_s"),
        "cues": [
            {"id": c["id"], "section": c["section"],
             "section_kind": c.get("section_kind") or section_kind(c["section"]), "text": c["text"],
             "lines": wrap(c["text"], args.max_width), "start": c["start"], "end": c["end"]}
            for c in data["cues"]
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        "// Generated by lyrics_timeline.py from timeline.json; edit the JSON, not this file.\n"
        "window.CUE_TIMELINE = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"js={args.out} cues={len(payload['cues'])}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init")
    p.add_argument("text", type=Path, help="authoritative lyrics or narration text")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--audio", type=Path)
    p.add_argument("--kind", choices=("lyrics", "narration"), default="lyrics")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("align")
    p.add_argument("timeline", type=Path)
    p.add_argument("--stt", type=Path, action="append",
                   help="STT file, repeatable: primary first, then stt_words.py gap files")
    p.add_argument("--overwrite-manual", action="store_true", help="also re-time manual/estimated cues")
    p.set_defaults(func=cmd_align)

    p = sub.add_parser("gaps")
    p.add_argument("timeline", type=Path)
    p.add_argument("--pad", type=float, default=1.0, help="seconds added around each window")
    p.set_defaults(func=cmd_gaps)

    p = sub.add_parser("set")
    p.add_argument("timeline", type=Path)
    p.add_argument("id", type=int)
    p.add_argument("--start", type=float)
    p.add_argument("--end", type=float)
    p.add_argument("--estimated", action="store_true",
                   help="the time is inferred, not confirmed: keep it but list it as needs-review")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("sections")
    p.add_argument("timeline", type=Path)
    p.add_argument("--kind", choices=[k for k, _ in SECTION_KINDS] + ["other", "none"])
    p.add_argument("--times", action="store_true", help="print first-line times only, comma-separated")
    p.set_defaults(func=cmd_sections)

    for name, func in (("check", cmd_check), ("srt", cmd_srt), ("js", cmd_js)):
        p = sub.add_parser(name)
        p.add_argument("timeline", type=Path)
        p.add_argument("--max-width", type=float, default=16.0,
                       help="max full-width characters per subtitle line")
        if name == "check":
            p.add_argument("--text", type=Path, help="override the recorded source text path")
            p.add_argument("--audio", type=Path)
        else:
            p.add_argument("--out", type=Path, required=True)
        p.set_defaults(func=func)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_LYRICS_TIMELINE_PY_C35C0A3F95

# code-animation-video/scripts/make_pilot.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/make_pilot.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/make_pilot.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MAKE_PILOT_PY_E7E9F72E07'
#!/usr/bin/env python3
"""Render a pilot of the first N seconds, then remove the temporary pilot file.

The pilot is a copy of index.html whose root `data-duration` is shortened.
(`render` has had `--start`/`--end` since late 2026; this script keeps the
shortened copy until a render comparison shows the two give the same pilot.) That copy has
to sit beside index.html so relative paths resolve, but a second root file
makes `hyperframes lint` fail (`multiple_root_compositions`) and can play the
audio twice. So this script writes `pilot.html`, renders it, and always deletes
it again.

    make_pilot.py project/index.html --seconds 15 --out renders/pilot.mp4
    make_pilot.py project/index.html --timeline planning/timeline.json --out renders/pilot.mp4

With --timeline the pilot is lengthened only when the first cue would not be on
screen for at least 3 s inside it (a long intro); it then runs 8 s past the
first cue, capped at 30 s. Otherwise the requested length is kept.
The CLI runs through the shared launcher (hyperframes/scripts/plugin-cli.mjs,
see hf_cli.py), never `npx hyperframes` inside the project folder.
Needs Python 3.9+ and Node.js 22+.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hf_cli import cli_command, cli_env  # noqa: E402  the sibling launcher helper
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

MARK = "<!-- generated by make_pilot.py; deleted after the pilot render -->\n"
ROOT_TAG = re.compile(r"<[a-zA-Z]+\b[^>]*\bdata-composition-id=[\"'][^\"']+[\"'][^>]*>", re.S)
DURATION = re.compile(r"(\bdata-duration=)([\"'])([^\"']*)\2")


def pilot_seconds(timeline: Path | None, fallback: float) -> float:
    if not timeline:
        return fallback
    cues = json.loads(timeline.read_text(encoding="utf-8")).get("cues", [])
    starts = [c["start"] for c in cues if c.get("start") is not None]
    if not starts:
        return fallback
    first = min(starts)
    if first + 3.0 <= fallback:  # the first line is already visible long enough
        return fallback
    return round(min(30.0, first + 8.0), 2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("index", type=Path, help="root composition, usually project/index.html")
    parser.add_argument("--out", type=Path, required=True, help="pilot MP4 path")
    parser.add_argument("--seconds", type=float, default=15.0, help="pilot length (default 15)")
    parser.add_argument("--timeline", type=Path, help="timeline.json; extends the pilot past the first cue")
    parser.add_argument("--quality", default="draft", choices=("draft", "looks", "delivery", "standard", "high"))
    parser.add_argument("--hyperframes", default=None,
                        help="command that runs the HyperFrames CLI (default: the shared launcher)")
    parser.add_argument("--dry-run", action="store_true", help="print the plan; write and render nothing")
    args = parser.parse_args()

    index = args.index.resolve()
    html = index.read_text(encoding="utf-8")
    root = ROOT_TAG.search(html)
    if not root:
        sys.exit("STOP: no element with data-composition-id found")
    tag = root.group(0)
    current = DURATION.search(tag)
    if not current:
        sys.exit("STOP: the root composition has no data-duration")
    full = float(current.group(3))
    seconds = min(full, pilot_seconds(args.timeline, args.seconds))
    pilot = index.with_name("pilot.html")
    if pilot.exists() and MARK not in pilot.read_text(encoding="utf-8", errors="replace"):
        sys.exit(f"STOP: {pilot} exists and was not written by this script; rename it first")

    out = args.out.resolve()
    cli = shlex.split(args.hyperframes) if args.hyperframes else cli_command()
    command = cli + [
        "render", str(index.parent), "-c", pilot.name, "-q", args.quality, "-o", str(out)]
    print(f"pilot_seconds={seconds:g} full_seconds={full:g}")
    print("render=" + shlex.join(command))
    if args.dry_run:
        return 0

    new_tag = DURATION.sub(lambda m: f"{m.group(1)}{m.group(2)}{seconds:g}{m.group(2)}", tag, count=1)
    body = html[: root.start()] + new_tag + html[root.end():]
    if body.lstrip().lower().startswith("<!doctype"):
        first_line_end = body.index(">") + 1
        body = body[:first_line_end] + "\n" + MARK + body[first_line_end:]
    else:
        body = MARK + body
    env = cli_env()  # skills untouched, no telemetry, no keys that could send frames anywhere
    out.parent.mkdir(parents=True, exist_ok=True)
    pilot.write_text(body, encoding="utf-8")
    try:
        result = subprocess.run(command, env=env, check=False).returncode
    finally:
        pilot.unlink(missing_ok=True)
    if result or not out.is_file():
        print(f"pilot_render=failed exit={result}", file=sys.stderr)
        return result or 1
    print(f"pilot={out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MAKE_PILOT_PY_E7E9F72E07

# code-animation-video/scripts/math_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/math_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/math_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MATH_CHECK_PY_A1DB97B706'
#!/usr/bin/env python3
"""Mandatory math-correctness record for a film that shows formulas, numbers, figures or graphs.

A film with mathematics on screen is not finished until every shot that shows it has been checked
on the rendered frames and written down here. The record is JSON (the bars of |x| would break a
Markdown table), one entry per shot:

  {"video": "<name>",
   "shots": [
     {"id": "3", "file": "compositions/frames/03-solve.html",
      "seen": "checks/sheets/review.jpg @ 12.4 s",
      "shown": ["2x + 3 > 7", "x > 2", "number line: open dot at 2, ray to the right"],
      "recomputed": "2x+3>7 -> 2x>4 -> x>2; x=3 gives 9>7, x=2 gives 7>7 false, so the dot is open",
      "checks": {"syntax": "pass", "numbers": "pass", "figure": "n/a", "graph": "pass", "symbols": "pass"},
      "result": "pass"}]}

The five checks (references/math-visuals.md, section 交片前的數學檢查, says what each covers):
syntax = formulas typeset correctly; numbers = every number recomputed by hand; figure = shapes meet
the stated conditions; graph = intersections, vertex, axis, tangents, asymptotes and tick labels;
symbols = the math ellipsis is ⋯ (never "...") and the minus sign is − (never a hyphen). A value is
"pass" or "n/a"; "n/a" for syntax, numbers or symbols needs "na_reason". Anything else blocks.

  python3 math_check.py init    --project <P> --out <V>/checks/math_check.json [--shots <P>/shots.json]
  python3 math_check.py stamp   <V>/checks/math_check.json --project <P>
  python3 math_check.py verify  <V>/checks/math_check.json --project <P> [--shots <P>/shots.json]
  python3 math_check.py summary <V>/checks/math_check.json

init   lists every shot that needs a check (mode A): frames whose shots.json note says "math", and
       frame files that use the math kit or show formulas, arithmetic, slash fractions or math
       symbols in their text; in a math film (two such frames, or a math note) also every frame that
       shows numbers. With none it writes one blank entry for index.html (mode B, one-file teaching
       videos): list the shots yourself. It never overwrites an existing record.
stamp  signs the record off after the checks: it refuses incomplete entries, then stores a fingerprint
       of each entry's file (text and scripts; styles, colours and font URLs are ignored, because
       theme.py, unify_frames.py and subset_fonts.py rewrite those after the check).
verify exits 0 only when every entry is complete and "pass", every math frame has an entry, no
       checked file changed since stamp, and no checked file shows "..." in its visible text.
       Exit 1 lists what to fix; on success the last line is the sentence for DELIVERY.md.

Original code for this skill. The five checks restate the mandatory math check in the teaching-video
spec of mathruffian-dot/claude-video-specs (MIT); see references/third-party-licenses.md.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese on a non-UTF-8 console

CHECKS = ("syntax", "numbers", "figure", "graph", "symbols")
NEED_REASON = ("syntax", "numbers", "symbols")
VALUES = ("pass", "n/a")
MATH_NOTE = re.compile(r"\bmath\b", re.I)
MATH_FRAME = re.compile(r"math-kit|MathKit|\\frac|\bmk-frac\b|class=[\"'][^\"']*\bfrac\b")
# Math in on-screen text: an equation or inequality, arithmetic between numbers, a slash fraction
# (not a date such as 2026/10/15), or a math-only symbol. A bare × is left out: frames use it as a cross.
VISIBLE_MATH = re.compile(
    r"[\dA-Za-z)\]]\s*[=＝≠≈≤≥<>]\s*[\dA-Za-z(−-]"
    r"|\d\s*[×÷−+]\s*\d"
    r"|(?<![\d/])\d{1,4}\s*/\s*\d{1,4}(?![\d/])"
    r"|[÷√π∠△⊥∥≅∽∞∴∵⋯±]")
# Text set from script strings: stricter, so GSAP positions ("<0.5", "+=100") and URLs (w=1920) stay out.
STRING_MATH = re.compile(r"\d\s*[=＝≠≈≤≥]\s*\d|[\dA-Za-z)]\s+[=＝≠≈≤≥]\s+[\dA-Za-z(−]|\d\s*[×÷−]\s*\d|[÷√π∠△⊥∥≅∽∞∴∵⋯]")
JS_STRING = re.compile(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'')
STYLE_BLOCK = re.compile(r"<style\b[^>]*>.*?</style>", re.S | re.I)
SCRIPT_BLOCK = re.compile(r"<script\b[^>]*>.*?</script>", re.S | re.I)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
STYLE_ATTR = re.compile(r"""\sstyle\s*=\s*("[^"]*"|'[^']*')""", re.I)
FONT_FAMILY = re.compile(r"font-family\s*:[^;\"'}]*;?", re.I)
URL = re.compile(r"url\([^)]*\)", re.I)
COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", re.I)
TAG = re.compile(r"<[^>]+>")
ASCII_ELLIPSIS = re.compile(r"\.{3,}")


def fingerprint(text: str) -> str:
    """Hash of what a math check looks at, blind to the restyling done after it."""
    for pattern in (STYLE_BLOCK, HTML_COMMENT, BLOCK_COMMENT, STYLE_ATTR, FONT_FAMILY, URL, COLOR):
        text = pattern.sub(" ", text)
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def visible_text(text: str) -> str:
    for pattern in (STYLE_BLOCK, SCRIPT_BLOCK, HTML_COMMENT):
        text = pattern.sub(" ", text)
    return html.unescape(TAG.sub(" ", text))


def shows_math(text: str) -> bool:
    """Does this frame put mathematics on screen (math kit, fraction markup, formulas in text or strings)?"""
    if MATH_FRAME.search(text) or VISIBLE_MATH.search(visible_text(text)):
        return True
    scripts = " ".join(SCRIPT_BLOCK.findall(text))
    return any(STRING_MATH.search(a or b) for a, b in JS_STRING.findall(scripts))


def frame_files(project: Path) -> list[Path]:
    return sorted((project / "compositions" / "frames").glob("*.html"))


def frame_for_key(project: Path, key: str) -> Path | None:
    stems = [f"{int(key):02d}-", f"{key}-"] if key.isdigit() else [f"{key}-", key]
    for f in frame_files(project):
        if any(f.stem.startswith(s) or f.stem == s.rstrip("-") for s in stems):
            return f
    return None


def math_frames(project: Path, shots_path: Path | None) -> list[tuple[str, Path | None]]:
    """(label, frame file) for every shot that must be checked."""
    found: dict[str, tuple[str, Path | None]] = {}
    if shots_path and shots_path.is_file():
        shots = json.loads(shots_path.read_text(encoding="utf-8"))
        for key, spec in shots.items():
            if key.startswith("_") or not isinstance(spec, dict) or not MATH_NOTE.search(str(spec.get("note", ""))):
                continue
            f = frame_for_key(project, key)
            found[str(f) if f else f"key:{key}"] = (key, f)
    noted = bool(found)
    texts = {f: f.read_text(encoding="utf-8") for f in frame_files(project)}
    shown = [f for f, text in texts.items() if str(f) not in found and shows_math(text)]
    for f in shown:
        found[str(f)] = (frame_label(f), f)
    # In a math film (two or more frames with formulas, or a shots.json math note), a frame that only
    # shows numbers ("一共 6 個", the answer card) still needs its numbers checked.
    if noted or len(shown) >= 2:
        for f, text in texts.items():
            if str(f) not in found and re.search(r"\d", visible_text(text)):
                found[str(f)] = (frame_label(f), f)
    return sorted(found.values(), key=lambda item: str(item[1] or item[0]))


def frame_label(f: Path) -> str:
    return f.stem.split("-", 1)[0].lstrip("0") or f.stem


def norm_id(value) -> str:
    s = str(value).strip()
    return s.lstrip("0") or s if s.isdigit() else s


def entry_problems(entry: dict, where: str) -> list[str]:
    problems = []
    if not str(entry.get("id", "")).strip():
        problems.append(f"{where}: id is empty")
    if not str(entry.get("seen", "")).strip():
        problems.append(f"{where}: seen is empty (which sheet or frame of the current render you looked at)")
    shown = entry.get("shown")
    shown = [shown] if isinstance(shown, str) else shown
    if not shown or not all(str(s).strip() for s in shown):
        problems.append(f"{where}: shown is empty (list every formula, number and label on screen)")
    checks = entry.get("checks") or {}
    for name in CHECKS:
        value = str(checks.get(name, "")).strip().lower()
        if value not in VALUES:
            problems.append(f"{where}: checks.{name} is {value or 'empty'!r}; it must be pass or n/a "
                            "(fix the shot, re-render, look again)")
        elif value == "n/a" and name in NEED_REASON and not str(entry.get("na_reason", "")).strip():
            problems.append(f"{where}: checks.{name} is n/a without na_reason")
    if str(checks.get("numbers", "")).strip().lower() == "pass" and not str(entry.get("recomputed", "")).strip():
        problems.append(f"{where}: recomputed is empty (write your own recalculation, not the on-screen answer)")
    if str(entry.get("result", "")).strip().lower() != "pass":
        problems.append(f"{where}: result is {str(entry.get('result', '')).strip() or 'empty'!r}, not pass")
    return problems


def load(record: Path) -> dict:
    data = json.loads(record.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("shots"), list):
        raise SystemExit(f"STOP: {record} is not a math check record (needs a 'shots' list)")
    return data


def label(entry: dict, i: int) -> str:
    return f"shot {entry.get('id', '?')} (entry {i + 1})"


def cmd_init(a) -> int:
    out = Path(a.out)
    if out.exists():
        sys.exit(f"STOP: {out} already exists; edit it instead of starting over")
    project = Path(a.project).resolve()
    shots = Path(a.shots) if a.shots else project / "shots.json"
    blank = {"seen": "", "shown": [], "recomputed": "", "checks": {k: "" for k in CHECKS}, "result": ""}
    entries = []
    for key, f in math_frames(project, shots):
        entries.append({"id": key, "file": f.relative_to(project).as_posix() if f else "", **blank})
    if not entries:
        entries.append({"id": "", "file": "index.html" if (project / "index.html").exists() else "", **blank})
        print("no math frame found automatically: list every shot with math yourself (copy the blank entry)")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"video": project.parent.name, "shots": entries}, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"wrote {out} with {len(entries)} entr{'y' if len(entries) == 1 else 'ies'}")
    return 0


def file_problems(project: Path, entry: dict, where: str, need_print: bool) -> list[str]:
    rel = str(entry.get("file", "")).strip()
    if not rel:
        return [f"{where}: file is empty (the frame or index.html that shows this shot)"]
    path = project / rel
    if not path.is_file():
        return [f"{where}: file {rel} not found in {project}"]
    text = path.read_text(encoding="utf-8")
    problems = []
    dots = ASCII_ELLIPSIS.findall(visible_text(text))
    if dots:
        problems.append(f"{where}: {rel} shows {len(dots)} ASCII '...' on screen; use ⋯ (math kit: \\cdots or '...')")
    if need_print:
        if not entry.get("fingerprint"):
            problems.append(f"{where}: not stamped; run `math_check.py stamp` after the check")
        elif entry["fingerprint"] != fingerprint(text):
            problems.append(f"{where}: {rel} changed after the check; look at this shot on a new render, "
                            "update the entry, then stamp again")
    return problems


def cmd_stamp(a) -> int:
    record, project = Path(a.record), Path(a.project).resolve()
    data = load(record)
    problems = []
    for i, entry in enumerate(data["shots"]):
        problems += entry_problems(entry, label(entry, i))
        problems += file_problems(project, entry, label(entry, i), need_print=False)
    if not data["shots"]:
        problems.append("the record has no shots")
    if problems:
        print("\n".join(f"FAIL  {p}" for p in problems))
        print("not stamped: finish the checks first")
        return 1
    for entry in data["shots"]:
        entry["fingerprint"] = fingerprint((project / entry["file"]).read_text(encoding="utf-8"))
    record.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"stamped {len(data['shots'])} shot(s) in {record}")
    return 0


def delivery_line(data: dict, record: Path) -> str:
    ids = ", ".join(str(e.get("id")) for e in data["shots"])
    return (f"數學檢查：逐鏡核對 {len(data['shots'])} 鏡（{ids}），算式、數字、圖形、函數圖、符號全部通過；"
            f"紀錄 {record.name}（math_check.py verify 通過）")


def cmd_verify(a) -> int:
    record, project = Path(a.record), Path(a.project).resolve()
    data = load(record)
    problems = [] if data["shots"] else ["the record has no shots"]
    seen_ids, files = set(), set()
    for i, entry in enumerate(data["shots"]):
        where = label(entry, i)
        if norm_id(entry.get("id", "")) in seen_ids:
            problems.append(f"{where}: duplicate id")
        seen_ids.add(norm_id(entry.get("id", "")))
        problems += entry_problems(entry, where)
        problems += file_problems(project, entry, where, need_print=True)
        if entry.get("file"):
            files.add((project / str(entry["file"])).resolve())
    shots = Path(a.shots) if a.shots else project / "shots.json"
    for key, f in math_frames(project, shots):
        if (f and f.resolve() in files) or norm_id(key) in seen_ids:
            continue
        problems.append(f"frame {key} ({f.name if f else 'no file yet'}) shows math but has no entry")
    if problems:
        print("\n".join(f"FAIL  {p}" for p in problems))
        print(f"RESULT FAIL ({len(problems)} problem(s)): the film is not finished")
        return 1
    print("RESULT PASS")
    print(delivery_line(data, record))
    return 0


def cmd_summary(a) -> int:
    record = Path(a.record)
    data = load(record)
    print(delivery_line(data, record))
    for entry in data["shots"]:
        shown = entry.get("shown")
        shown = shown if isinstance(shown, list) else [shown]
        print(f"- {entry.get('id')}: {'；'.join(str(s) for s in shown)} → {entry.get('result')}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--project", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--shots")
    for name in ("stamp", "verify"):
        p = sub.add_parser(name)
        p.add_argument("record")
        p.add_argument("--project", required=True)
        if name == "verify":
            p.add_argument("--shots")
    p = sub.add_parser("summary")
    p.add_argument("record")
    a = ap.parse_args()
    return {"init": cmd_init, "stamp": cmd_stamp, "verify": cmd_verify, "summary": cmd_summary}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_MATH_CHECK_PY_A1DB97B706

# code-animation-video/scripts/meta_srt.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/meta_srt.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/meta_srt.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_META_SRT_PY_E38289746D'
#!/usr/bin/env python3
"""Write an SRT subtitle file for a narrated explainer from audio_meta.json.

The film's on-screen captions come from the same clause timings (explainer_build.py captions), so the SRT
matches them: one cue per narration clause, placed at frame offset + clause start, where frames
play back to back in audio_meta order (the same sum of duration_s that explainer_build.py assemble uses).
Each cue lingers 0.12 s after the clause ends, never past the next cue. Text is the script's
own wording, never a transcription.

It only reads audio_meta.json, so it is safe after fix_voice.py (re-running voice_meta.py would
re-trim the raw takes and undo a fixed line).

  python3 meta_srt.py --project <dir> --out <film>.srt
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

HOLD = 0.12


def stamp(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    meta = json.loads((Path(a.project) / "audio_meta.json").read_text(encoding="utf-8"))
    cues, offset = [], 0.0
    for voice in sorted(meta["voices"], key=lambda v: v["frame"]):
        for w in voice["words"]:
            cues.append([offset + float(w["start"]), offset + float(w["end"]) + HOLD, w["text"].strip()])
        offset += float(voice["duration_s"])
    for i in range(len(cues) - 1):
        cues[i][1] = min(cues[i][1], cues[i + 1][0])
    lines = []
    for n, (s, e, text) in enumerate(cues, 1):
        lines += [str(n), f"{stamp(s)} --> {stamp(e)}", text, ""]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines), encoding="utf-8")
    print(f"srt={a.out} cues={len(cues)} total={offset:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_META_SRT_PY_E38289746D

# code-animation-video/scripts/narrate_lines.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/narrate_lines.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/narrate_lines.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_NARRATE_LINES_PY_69A92015E1'
#!/usr/bin/env python3
"""Narrate SCRIPT.md line by line through the shared `voice-reply` narration route.

Writes <project>/assets/voice/raw/NN.wav (24 kHz mono PCM) for every "## Line N" section, the
files voice_meta.py expects, and records which engine actually spoke each line in
assets/voice/raw/engines.json. The voice gender is required: the shared TTS rule never
guesses it. Every call passes `--use narration`; the engine order is in
knowledge/聲音生成路由.md.

  python3 narrate_lines.py --project <dir> --voice-gender male [--only 1 2] [--rate -5%]
  python3 narrate_lines.py --project <dir> --voice-gender female --engine edge   # start at Edge
  python3 narrate_lines.py --project <dir> --voice-gender female --engine say    # private text
  python3 narrate_lines.py --project <dir> --breeze-profile <name>               # consented clone

Existing WAVs are skipped; delete one to regenerate it. A film should keep ONE narrator: when
the lines came from different engines (for example ElevenLabs ran out midway), the script warns
and the whole set should be regenerated from one starting engine.

`voice-reply --out` only saves the file, so a batch stays silent; pass --play to hear each line
with afplay once it is written. voice-reply's last fallback is an on-device macOS voice of the same
gender (Apple neural Chenghan or Shufen); --say-voice forces a macOS say voice instead.
Adapted from the per-line narration step of mathruffian-dot/claude-motion-explainer (MIT);
see references/third-party-licenses.md.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_meta  # noqa: E402  parse_script(), shared with voice_meta.py and voice_check.py

AGENT_TOOLS = Path.home() / ".local/share/agent-tools/python-tools/bin/voice-reply"


def script_lines(project: Path) -> dict[int, str]:
    """The same parser voice_meta.py and voice_check.py use: one indented sentence per `## Line N`."""
    try:
        return voice_meta.parse_script((project / "SCRIPT.md").read_text(encoding="utf-8"))
    except voice_meta.ScriptError as exc:
        sys.exit(f"STOP: {exc}")


def ask_hint(stderr: str) -> str:
    """What the user has to decide when voice-reply stops with exit 3 (it prints stop=<kind>)."""
    if "stop=taigi-ask" in stderr:
        return ("looks Taiwanese, and every voice-reply engine reads Mandarin; ask the user whether to use the "
                "Taiwanese tool (LazyPack Item 35) for it, or, if it is Mandarin, rerun with VOICE_REPLY_LANG=zh")
    if "stop=ref-ask" in stderr:
        return ("needs a Taiwanese-accent reference for this job; ask the user to pick one "
                "(voice-reply --list-ref-sets), then rerun with VOICE_REPLY_REF_SET=<name>")
    return ("reached ElevenLabs, which needs the user's choice; ask, then rerun with "
            "VOICE_REPLY_ELEVENLABS=api-default or skip (browser stops again on every line, so it only "
            "suits a single line)")


def voice_reply_bin(explicit: str | None) -> str:
    for cand in (explicit, shutil.which("voice-reply"), str(AGENT_TOOLS)):
        if cand and Path(cand).exists():
            return cand
    sys.exit("STOP: voice-reply not found. Install the shared python-tools (LazyPack Item 34) "
             "or pass --voice-reply <path>.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--voice-gender", choices=["female", "male"])
    ap.add_argument("--breeze-profile", help="consented cloned voice profile (clone order in knowledge/聲音生成路由.md)")
    ap.add_argument("--engine", choices=["auto", "ming", "breezyvoice", "breeze", "elevenlabs", "edge", "say"],
                    default="auto")
    ap.add_argument("--rate", help='Edge-TTS rate, e.g. "-5%%"')
    ap.add_argument("--pitch", help='Edge-TTS pitch, e.g. "-2Hz"')
    ap.add_argument("--only", type=int, nargs="+", help="line numbers to generate")
    ap.add_argument("--play", action="store_true", help="play each line with afplay once it is written")
    ap.add_argument("--voice-reply", help="path to the voice-reply command")
    ap.add_argument("--say-voice", help="override voice-reply's macOS say fallback voice")
    a = ap.parse_args()
    if not a.voice_gender and not a.breeze_profile:
        sys.exit("STOP: ask the user for a male or female narrator first (--voice-gender male|female)")
    if not shutil.which("ffmpeg"):
        sys.exit("STOP: ffmpeg not found on PATH")

    project = Path(a.project).resolve()
    lines = script_lines(project)
    if not lines:
        sys.exit("STOP: no '## Line N' sections with an indented spoken line in SCRIPT.md")
    raw = project / "assets" / "voice" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    log_path = raw / "engines.json"
    engines = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
    vr = voice_reply_bin(a.voice_reply)
    afplay = shutil.which("afplay") if a.play else None
    if a.play and not afplay:
        print("WARN  --play needs afplay (macOS); the lines are written but not played")

    with tempfile.TemporaryDirectory(prefix="narrate-") as tmpdir:
        tmp = Path(tmpdir)
        for n in sorted(lines):
            if a.only and n not in a.only:
                continue
            wav = raw / f"{n:02d}.wav"
            if wav.exists():
                print(f"[skip] {wav.name}")
                continue
            take = tmp / f"{n:02d}.take.wav"
            cmd = [vr, "--out", str(take), "--engine", a.engine, "--use", "narration"]
            if a.voice_gender:
                cmd += ["--voice-gender", a.voice_gender]
            if a.breeze_profile:
                cmd += ["--breeze-profile", a.breeze_profile]
            if a.rate:
                cmd += [f"--rate={a.rate}"]
            if a.pitch:
                cmd += [f"--pitch={a.pitch}"]
            if a.say_voice:
                cmd += ["--say-voice", a.say_voice]
            cmd += ["--", lines[n]]
            r = subprocess.run(cmd, text=True, capture_output=True)
            mode = next((ln for ln in r.stdout.splitlines() if "mode=" in ln), "").strip()
            fallbacks = [ln.strip() for ln in r.stderr.splitlines() if ln.startswith(("fallback=", "skip=", "warn="))]
            if r.returncode == 3:
                # Exit 3 like voice-reply, so a caller can tell "ask the user" from a real failure.
                print(f"STOP: line {n} {ask_hint(r.stderr)}: {r.stderr.strip()[-400:]}", file=sys.stderr)
                return 3
            if r.returncode or not take.exists():
                sys.exit(f"STOP: voice-reply failed on line {n}: {(r.stderr or r.stdout).strip()[-400:]}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(take), "-ar", "24000", "-ac", "1",
                            "-c:a", "pcm_s16le", str(wav)], check=True)
            engines[f"{n:02d}"] = {"mode": mode, "fallbacks": fallbacks}
            print(f"[ok]   {wav.name}  {mode}" + (f"  ({'; '.join(fallbacks)})" if fallbacks else ""))
            log_path.write_text(json.dumps(engines, ensure_ascii=False, indent=2), encoding="utf-8")
            if afplay:
                subprocess.run([afplay, str(wav)], check=False)

    used = {re.sub(r"\s*output=.*$", "", v["mode"]) for v in engines.values() if v.get("mode")}
    local_asked = a.engine == "say"  # an on-device voice asked for on purpose is not a fallback
    if not local_asked and any(m in v.get("mode", "") for v in engines.values() for m in ("mode=say", "mode=macos-neural")):
        print("WARN  some lines fell back to the macOS on-device voice (the cloud engines failed; say also "
              "sounds robotic); see the fallback reasons above. Retry later or report the engine in DELIVERY.md.")
    print(f"engines: {', '.join(sorted(used)) or 'none'} -> {log_path.relative_to(project)}")
    if len(used) > 1:
        print("WARN  lines were spoken by different engines; the narrator changes between frames. "
              "Delete assets/voice/raw/*.wav and regenerate with one --engine.")
    print("NEXT  let the user listen to the first lines before the rest of the film (accent and mood are judged by ear).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_NARRATE_LINES_PY_69A92015E1

# code-animation-video/scripts/patch_captions.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/patch_captions.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/patch_captions.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PATCH_CAPTIONS_PY_45FC52862A'
"""LEGACY: give a captions.html built by the retired captions.mjs a CJK face and weight.

`explainer_build.py captions` (2026-11-29) already declares the caption face from theme.json and
puts data-track-kind="captions" on the caption host, so new projects do not need this script.
It stays for projects started before that, whose compositions/captions.html came from the official
faceless-explainer `captions.mjs` (it only knew the preset's Latin faces, so CJK glyphs fell back
to whatever the render machine had). Running it on a new captions.html is harmless (it adds the
same faces again). It also marks the caption host in index.html with data-track-kind="captions"
when that is missing (lint: caption_track_kind_missing):

  python3 patch_captions.py --project <dir>

theme.json (optional): "caption": {"cjk": "NotoSansTC", "cjk_file": "NotoSansTC-VF.ttf",
                                   "latin": "Hanken Grotesk", "weight": 700}

Adapted from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

MARK = "/* caption face (patch_captions.py) */"


def mark_caption_track(project):
    """Add data-track-kind="captions" to the caption host in index.html (idempotent)."""
    index = project / "index.html"
    if not index.exists():
        return
    t = index.read_text(encoding="utf-8")
    m = re.search(r'<div\b(?=[^>]*\bid="el-captions")[^>]*>', t)
    if m and "data-track-kind" not in m.group(0):
        tag = m.group(0)[:-1].rstrip() + '\n        data-track-kind="captions"\n      >'
        index.write_text(t[:m.start()] + tag + t[m.end():], encoding="utf-8")
        print('marked #el-captions data-track-kind="captions" in index.html')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    mark_caption_track(project)
    cfg_path = project / "theme.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")).get("caption", {}) if cfg_path.exists() else {}
    cjk = cfg.get("cjk", "NotoSansTC")
    cjk_file = cfg.get("cjk_file", "NotoSansTC-VF.ttf")
    latin = cfg.get("latin", "Hanken Grotesk")
    weight = cfg.get("weight", 700)
    html_path = project / "compositions" / "captions.html"
    html = html_path.read_text(encoding="utf-8")
    if MARK in html:
        print("already patched")
        return
    fonts = project / "assets" / "fonts"
    faces = [f'@font-face {{ font-family: "{cjk}"; src: url("assets/fonts/{cjk_file}"); font-weight: 200 900; }}']
    # declare every local woff2 so all families captions.html names resolve (lint: font_family_without_font_face)
    for f in sorted(fonts.glob("*.woff2")):
        fam, _, style = f.stem.partition("-")
        fam = {"HankenGrotesk": "Hanken Grotesk", "DMMono": "DM Mono"}.get(fam, re.sub(r"(?<=[a-z])(?=[A-Z])", " ", fam))
        w = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}.get(style, 400)
        st = "italic" if "Italic" in style else "normal"
        faces.append(f'@font-face {{ font-family: "{fam}"; src: url("assets/fonts/{f.name}") format("woff2"); font-weight: {w}; font-style: {st}; }}')
    css = (f"\n  {MARK}\n  " + "\n  ".join(faces) +
           f'\n  .caption-line {{ font-family: "{latin}", "{cjk}", sans-serif !important; font-weight: {weight} !important;'
           f" letter-spacing: 0.02em !important; line-height: 1.3 !important; }}\n")
    i = html.index("</style>")
    html_path.write_text(html[:i] + css + html[i:], encoding="utf-8")
    print("patched captions.html")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PATCH_CAPTIONS_PY_45FC52862A

# code-animation-video/scripts/place_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/place_media.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/place_media.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PLACE_MEDIA_PY_5CA12DABA1'
"""Place media into built frames: evidence cards and full-bleed backgrounds, as stills or AI video clips.

Reads "placements" from media.json (or the older images.json) and injects, into each target frame:
  - an absolutely positioned element (card or background) inside the composition root
  - a <script> that appends its entrance tween to the frame's registered GSAP timeline
Idempotent: a previous injection (between the PLACE markers) is replaced on every run, so run it
after theme.py (theme.py restores pre-theme copies and would drop the injection) and before
subset_fonts.py (captions/credits add characters).

media.json "placements": [
  {"frame": "03-suction", "image": "speirling", "mode": "card",
   "box": [640, 96, 540, 351], "at": 12.0,
   "label": "前例：McMurtry Spéirling 風扇吸地車（2022）",
   "credit": "Photo: Calreyn88 · CC BY-SA 4.0 · Wikimedia Commons"},
  {"frame": "01-hook", "image": "hook-loop", "mode": "background", "after": "01-hook-bg",
   "opacity": 0.42, "at": 0.0, "credit": "AI 生成示意圖"},
  {"frame": "06-limits", "video": "assets/videos/gen/v-landing/clip.mp4", "mode": "card",
   "box": [90, 90, 560, 315], "at": 1.7, "duration": 5.0, "out": 6.2, "label": "…", "credit": "AI 生成影片"}
]
video placements: "duration" (s on screen), optional "rate", "media_start", "brightness"; "out" fades the
whole placement before the clip ends (a finished clip is hidden and would leave an empty frame).
"hide": ids of drawn elements the media replaces; "hide_at": when to hide them.
box = [x, y, w, h] of the image in canvas px (the card's label sits under it).
Text sizes (px): "label_px" (default 32) and "credit_px" (default 28) on a placement, or once for the
film as media.json "text": {"label_px": 32, "credit_px": 28}. The defaults are the projection floor
for labels and `hyperframes check`'s 28 px floor, so a CC BY credit stays readable on a phone; a
card whose label and credit would reach into the caption band (bottom 17%) is reported.
  python3 place_media.py --project <dir>

Adapted from mathruffian-dot/claude-motion-explainer-video (MIT; labels follow theme.json's
font); see references/third-party-licenses.md.
"""
import argparse
import html as _html
import json
import re
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

START, END = "<!-- PLACE:start -->", "<!-- PLACE:end -->"
JS_START, JS_END = "<!-- PLACE-JS:start -->", "<!-- PLACE-JS:end -->"


def safe_text(s):
    """Label / credit text as safe HTML: shown exactly as written, never parsed as markup.

    Credits copied from Wikimedia can still hold entities (find_images.py strips tags, not
    entities), so they are decoded first and escaped once: "A &amp; B" and "A & B" both show
    "A & B", and a label like "x<y" or "<b>" stays visible text instead of opening a tag.
    """
    return _html.escape(_html.unescape(str(s)), quote=False)


def safe_attr(s):
    """A value placed inside a double-quoted HTML attribute."""
    return _html.escape(str(s), quote=True)


def css_url(path):
    """A path as the body of a CSS url('...') that itself sits in a double-quoted style attribute.

    CSS escapes come first (backslash, quote, line breaks end a CSS string), then the HTML
    attribute escape, which the browser undoes before CSS reads the value; so an image name
    with ' " < & or a backslash still loads that file and cannot close the url() or the attribute.
    """
    css = (str(path).replace("\\", "\\\\").replace("'", "\\'")
           .replace("\n", "\\a ").replace("\r", "\\d "))
    return safe_attr(css)


def shown_len(s):
    """Characters a label / credit shows on screen: entities count as the one glyph they draw."""
    return len(_html.unescape(str(s)))


def strip_previous(t):
    t = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", t, flags=re.S)
    return re.sub(re.escape(JS_START) + r".*?" + re.escape(JS_END) + r"\n?", "", t, flags=re.S)


def media(p, k, extra_style=""):
    """The picture inside a card/background: a treated still, or a muted video clip.

    Videos follow the HyperFrames media contract: <video class="clip" muted> with its own
    data-start / data-duration (frame-local seconds); the framework owns playback, so the
    entrance/fade tweens only ever touch the untimed wrapper, never the <video>.
    """
    if p.get("video"):
        at = float(p.get("at", 0))
        dur = float(p["duration"])
        rate = f' data-playback-rate="{p["rate"]}"' if p.get("rate") else ""
        mstart = f' data-media-start="{p["media_start"]}"' if p.get("media_start") else ""
        # id is required: the renderer discovers media by id (without one the clip renders frozen)
        return (f'<video id="{p["frame"]}-place-{k}-video" class="clip" src="{safe_attr(p["video"])}" muted playsinline data-start="{at}" '
                f'data-duration="{dur}" data-track-index="{30 + k}"{rate}{mstart} '
                f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;{extra_style}"></video>')
    src = css_url(f"assets/images/treated/{p['image']}.jpg")
    return f'<div style="position:absolute;inset:0;background:url(\'{src}\') center/cover no-repeat;{extra_style}"></div>'


def sizes(p, text):
    """Label / credit px for one placement: its own value, else media.json "text", else the floors."""
    return (int(p.get("label_px", text.get("label_px", 32))),
            int(p.get("credit_px", text.get("credit_px", 28))))


def element(p, k, theme, text):
    pid = f"{p['frame']}-place-{k}"
    lpx, cpx = sizes(p, text)
    fg, bg = theme["fg"], theme["bg"]
    # labels and credits use the film's single theme font when one is set (theme.py has
    # already run, so nothing else would re-font them); otherwise the preset's faces
    fam = (theme.get("font") or {}).get("family")
    sans = f"'{fam}',sans-serif" if fam else "'Hanken Grotesk','NotoSansTC',sans-serif"
    mono = f"'{fam}',monospace" if fam else "'DM Mono','NotoSansTC',monospace"
    if p["mode"] == "background":
        credit = ""
        if p.get("credit"):
            credit = (f'<div style="position:absolute;right:80px;top:72px;font:500 {cpx}px {mono};'
                      f'letter-spacing:0.06em;color:{fg};opacity:0.7;">{safe_text(p["credit"])}</div>')
        bright = f"filter:brightness({p['brightness']});" if p.get("brightness") else ""
        return pid, (f'<div id="{pid}" style="position:absolute;inset:0;z-index:0;opacity:0;">'
                     f'{media(p, k, bright)}{credit}</div>')
    x, y, w, h = p["box"]
    label = safe_text(p.get("label", ""))
    credit = safe_text(p.get("credit", ""))
    frame_box = (f'<div style="position:relative;flex:none;width:{w}px;height:{h}px;border:2px solid {fg};'
                 f'background:{bg};overflow:hidden;">{media(p, k)}</div>')
    if p.get("label_side") == "right":
        tw = p.get("text_width", 420)
        return pid, (
            f'<div id="{pid}" style="position:absolute;left:{x}px;top:{y}px;display:flex;gap:22px;align-items:flex-end;z-index:40;opacity:0;">'
            f'{frame_box}'
            f'<div style="width:{tw}px;padding-bottom:4px;">'
            f'<div style="font:600 {lpx}px {sans};color:{fg};line-height:1.35;">{label}</div>'
            f'<div style="margin-top:8px;font:400 {cpx}px {mono};letter-spacing:0.04em;color:{fg};opacity:0.72;line-height:1.4;">{credit}</div>'
            f"</div></div>")
    html = (
        f'<div id="{pid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;z-index:40;opacity:0;">'
        f'{frame_box}'
        f'<div style="margin-top:10px;font:600 {lpx}px {sans};color:{fg};line-height:1.3;">{label}</div>'
        f'<div style="margin-top:4px;font:400 {cpx}px {mono};letter-spacing:0.04em;color:{fg};opacity:0.72;line-height:1.4;">{credit}</div>'
        f"</div>"
    )
    return pid, html


def text_bottom(p, text):
    """Rough bottom edge (px) of a card's label + credit, wrapping at the card width."""
    x, y, w, h = p["box"]
    lpx, cpx = sizes(p, text)
    if p.get("label_side") == "right":
        w, top = p.get("text_width", 420), y + h - 1.35 * lpx - 8 - 1.4 * cpx
    else:
        top = y + h + 10
    lines = lambda s, px, em: max(1, -(-int(shown_len(s) * px * em) // max(1, int(w)))) if s else 0
    label = lines(p.get("label", ""), lpx, 1.0) * 1.3 * lpx      # CJK glyphs are about 1 em wide
    credit = lines(p.get("credit", ""), cpx, 0.62) * 1.4 * cpx   # Latin / mono about 0.6 em
    return top + label + 4 + credit


def fade_overrun(p):
    """The clip's end (s) when "out" + the 0.45 s fade would finish after a video clip ends, else None."""
    if p.get("video") and p.get("out") is not None and p.get("duration"):
        end = float(p.get("at", 0)) + float(p["duration"])
        if float(p["out"]) + 0.45 > end + 1e-6:
            return end
    return None


def tween(p, pid):
    at = float(p.get("at", 0))
    # "hide": ids of drawn elements the image replaces (e.g. a line-art car under a photo of a car)
    hide_at = float(p.get("hide_at", at))
    hide = "".join(
        f'(function(e){{if(e)tl.fromTo(e,{{opacity:1}},{{opacity:0,duration:0.6,ease:"power2.in"}},{hide_at});}})'
        f'(document.getElementById("{h}"));' for h in p.get("hide", []))
    # "out": fade the whole placement away (e.g. before a video clip ends — HyperFrames hides a
    # finished clip, which would leave an empty frame behind)
    out = (f'tl.to(document.getElementById("{pid}"), {{opacity:0, duration:0.45, ease:"power3.in"}}, {float(p["out"])});'
           if p.get("out") is not None else "")
    if p["mode"] == "background":
        op = p.get("opacity", 0.4)
        return hide + (f'tl.fromTo(document.getElementById("{pid}"), {{opacity:0}}, '
                       f'{{opacity:{op}, duration:0.9, ease:"power2.out"}}, {at});') + out
    return hide + (f'tl.fromTo(document.getElementById("{pid}"), {{opacity:0, y:24, clipPath:"inset(0 100% 0 0)"}}, '
                   f'{{opacity:1, y:0, clipPath:"inset(0 0% 0 0)", duration:0.8, ease:"expo.out"}}, {at});') + out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    theme = json.loads((project / "theme.json").read_text(encoding="utf-8"))
    spec_path = project / "media.json"
    if not spec_path.exists():
        spec_path = project / "images.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    text = spec.get("text", {})
    by_frame = {}
    for k, p in enumerate(spec.get("placements", [])):
        if p["mode"] != "background":
            frame_file = project / "compositions" / "frames" / f'{p["frame"]}.html'
            m = re.search(r'data-height="(\d+)"', frame_file.read_text(encoding="utf-8")) if frame_file.exists() else None
            band = 0.83 * int(m.group(1) if m else 1080)
            bottom = text_bottom(p, text)
            if bottom > band:
                print(f'warning: {p["frame"]} placement {k}: label + credit end near y={bottom:.0f} px, inside the '
                      f'caption band (y > {band:.0f}); move the box up, use "label_side": "right", or shorten the credit')
        end = fade_overrun(p)
        if end is not None:
            print(f'warning: {p["frame"]} {p["video"]}: "out" {p["out"]} + 0.45 s fade ends after the clip '
                  f'({end:.2f} s) — the card shows an empty box; use "out" <= {end - 0.5:.2f}')
        by_frame.setdefault(p["frame"], []).append((k, p))
    for f in sorted((project / "compositions" / "frames").glob("*.html")):
        t = strip_previous(f.read_text(encoding="utf-8"))
        items = by_frame.get(f.stem, [])
        if items:
            els, tws = [], []
            for k, p in items:
                pid, html = element(p, k, theme, text)
                els.append((p, html))
                tws.append(tween(p, pid))
            for p, html in els:
                block = f"{START}\n{html}\n{END}\n"
                if p["mode"] == "background" and p.get("after"):
                    # insert as the anchor's next SIBLING (after its matching </div>), never inside it:
                    # the anchor is usually a timed clip, and a <video> nested in a timed element
                    # plays the wrong frames (lint: video_nested_in_timed_element)
                    m = re.search(rf'<div[^>]*id="{re.escape(p["after"])}"[^>]*>', t)
                    assert m, f"{f.name}: anchor #{p['after']} not found"
                    depth, i = 1, m.end()
                    for tag in re.finditer(r"<(/?)div\b[^>]*>", t[m.end():]):
                        depth += -1 if tag.group(1) else 1
                        if depth == 0:
                            i = m.end() + tag.end()
                            break
                    t = t[:i] + "\n" + block + t[i:]
                else:
                    m = re.search(r'<div[^>]*id="root"[^>]*>', t)
                    assert m, f"{f.name}: composition root not found"
                    t = t[:m.end()] + "\n" + block + t[m.end():]
            js = (f'{JS_START}\n<script>(function(){{var tl=window.__timelines["{f.stem}"];'
                  f'if(!tl)return;{"".join(tws)}}})();</script>\n{JS_END}\n')
            i = t.rindex("</template>")
            t = t[:i] + js + t[i:]
        f.write_text(t, encoding="utf-8")
        if items:
            print("placed", len(items), "item(s) in", f.name)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PLACE_MEDIA_PY_5CA12DABA1

# code-animation-video/scripts/preview_frames.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/preview_frames.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/preview_frames.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PREVIEW_FRAMES_PY_91968F3DEC'
#!/usr/bin/env python3
"""Screenshot any moment of the composition without rendering, never uploading.

`hyperframes snapshot` seeks the composition in local Chrome and saves PNGs, so
later scenes can be checked in seconds instead of after a full draft render.
Older releases also sent the frames to Gemini whenever GEMINI_API_KEY was set
(newer ones only with `--describe`). This wrapper sets every provider key the CLI
reads to an empty value (a deleted key would be refilled from a project .env)
and passes `--describe false`, so nothing leaves the machine on any release. The CLI runs through the shared
launcher (hyperframes/scripts/plugin-cli.mjs, see hf_cli.py), never `npx
hyperframes` inside the project folder. For the whole assembled film, the
upstream review set (`hf_cli.py snapshot --review .`) is just as local now;
this wrapper's own job is --frame, plus fixed times with --zoom.

    preview_frames.py project --at 0,12.5,37.2,96.5 --out checks/preview
    preview_frames.py project --at 96.5 --zoom ".cue" --out checks/zoom   # read the font

One frame before assembly (mode A frame workers): --frame mounts only that
compositions/frames/<id>.html in a temporary project outside the real one
(index.html is never touched, so parallel workers can preview at the same
time), re-colored with theme.json when it exists, so a paper-filled shape
that will turn into the background shows up now and not in the first draft.
--at is frame-local seconds. A dashed line marks the caption band.

    preview_frames.py project --frame 05-sunset --at 0.3,2.1,6.4,9.8 --out checks/preview/05

Needs Node.js 22+. Use it while editing; it does not replace
`check_render.py` on the rendered MP4.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hf_cli import cli_command, cli_env  # noqa: E402  the sibling launcher helper
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

from explainer_build import GSAP_TAG as GSAP  # noqa: E402  the same tag index.html loads
ACCENT_CLASSES = {mode: [f'[class~="accent-{mode}"]'] for mode in ("block", "fill", "text", "stroke")}


def themed(text: str, project: Path, stem: str) -> tuple[str, str]:
    """Apply theme.json to one frame the way theme.py will (recolor, accents, one font)."""
    path = project / "theme.json"
    if not path.exists():
        return text, ""
    th = json.loads(path.read_text(encoding="utf-8"))
    if not {"bg", "fg", "accent", "source"} <= th.keys():
        return text, ""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import theme  # the sibling theme.py: same mapping as the real run
    text = theme.recolor(text, th)
    accents = th.get("accents", {}).get(stem) or ACCENT_CLASSES
    i = text.index("</style>") if "</style>" in text else 0
    text = text[:i] + theme.accent_css(accents, th) + theme.font_css(th, "#root") + text[i:]
    return text, th["bg"]


def frame_duration(project: Path, stem: str, text: str) -> str:
    """Root data-duration, else the packet's / storyboard's `- duration:` (workers rarely set it)."""
    m = re.search(r'id="root"[^>]*\bdata-duration="([\d.]+)"', text)
    if m:
        return m.group(1)
    packet = project / ".hyperframes" / "frame-packets" / f"{stem}.md"
    for source in (packet, project / "STORYBOARD.md"):
        if not source.exists():
            continue
        body = source.read_text(encoding="utf-8")
        if source.name == "STORYBOARD.md":  # the block whose src is this frame
            block = next((b for b in re.split(r"(?m)^## Frame ", body) if f"/{stem}.html" in b), "")
            body = block
        m = re.search(r"(?m)^- duration:\s*([\d.]+)", body)
        if m:
            return m.group(1)
    return "10"


def frame_project(project: Path, frame: str, guides: bool, use_theme: bool) -> tuple[Path, str]:
    frames = project / "compositions" / "frames"
    hits = [f for f in sorted(frames.glob("*.html")) if f.stem == frame or f.stem.startswith(frame + "-")]
    if len(hits) != 1:
        sys.exit(f"STOP: --frame {frame} matches {len(hits)} files in {frames}")
    src = hits[0]
    text = src.read_text(encoding="utf-8")
    attr = lambda name, default: (re.search(rf'id="root"[^>]*\b{name}="([\d.]+)"', text) or [None, default])[1]
    w, h, dur = attr("data-width", "1920"), attr("data-height", "1080"), frame_duration(project, src.stem, text)
    bg = ""
    if use_theme:
        text, bg = themed(text, project, src.stem)
    tmp = Path(tempfile.mkdtemp(prefix=f"cav-preview-{src.stem}-"))
    (tmp / "assets").symlink_to(project / "assets", target_is_directory=True)
    (tmp / "compositions" / "frames").mkdir(parents=True)
    (tmp / "compositions" / "frames" / src.name).write_text(text, encoding="utf-8")
    band = round(0.83 * float(h))
    guide = (f'<div style="position:absolute;left:0;right:0;top:{band}px;border-top:3px dashed #FF2BD6;'
             f'z-index:999;pointer-events:none;"><span style="position:absolute;right:12px;top:4px;'
             f'font:600 22px sans-serif;color:#FF2BD6;">caption band (y &gt; {band})</span></div>') if guides else ""
    (tmp / "index.html").write_text(f"""<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    {GSAP}
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: {w}px; height: {h}px; overflow: hidden; background: {bg or "#000"}; }}
      .scene {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{w}" data-height="{h}">
      <div id="el-{src.stem}" class="scene" data-composition-id="{src.stem}"
           data-composition-src="compositions/frames/{src.name}" data-start="0" data-duration="{dur}" data-track-index="0"></div>
      {guide}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
      window.__timelines["main"].to({{}}, {{ duration: {dur} }}, 0);
    </script>
  </body>
</html>
""", encoding="utf-8")
    note = f"frame={src.name} duration={dur}s " + ("themed with theme.json" if bg else "source palette (no theme.json)")
    return tmp, note


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", type=Path, help="HyperFrames project folder (has index.html)")
    parser.add_argument("--at", required=True, help="comma-separated times in seconds (frame-local with --frame)")
    parser.add_argument("--out", type=Path, required=True, help="folder for the PNGs")
    parser.add_argument("--zoom", help="CSS selector or 'x,y,w,h' region to crop at high density")
    parser.add_argument("--frame", help="preview one compositions/frames/<id>.html on its own, before assembly")
    parser.add_argument("--no-theme", action="store_true", help="--frame: keep the source palette")
    parser.add_argument("--no-guides", action="store_true", help="--frame: no caption-band line")
    parser.add_argument("--hyperframes", default=None,
                        help="command that runs the HyperFrames CLI (default: the shared launcher)")
    parser.add_argument("--dry-run", action="store_true", help="print the snapshot command; run nothing")
    args = parser.parse_args()
    project = args.project.resolve()
    tmp = None
    if args.frame:
        tmp, note = frame_project(project, args.frame, not args.no_guides, not args.no_theme)
        target = tmp
        print(note)
    else:
        if not (project / "index.html").is_file():
            sys.exit(f"STOP: {project}/index.html not found (before assembly, preview one frame with --frame <id>)")
        target = project

    out = args.out.resolve()
    cli = shlex.split(args.hyperframes) if args.hyperframes else cli_command()
    command = cli + [
        "snapshot", str(target), "--at", args.at, "--no-end",
        "--describe", "false", "-o", str(out)]
    if args.zoom:
        command += ["--zoom", args.zoom]
    env = cli_env()
    print("run=" + shlex.join(command) + "  (provider keys set empty, see hf_cli.SECRET_KEYS)")
    if args.dry_run:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
        return 0
    out.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(command, env=env, check=False).returncode
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)  # removes the assets symlink, never the project's files
    shots = sorted(p.name for p in out.glob("*.png"))
    for name in shots:
        print(f"frame {out / name}")
    if result or not shots:
        print(f"preview=failed exit={result}", file=sys.stderr)
        return result or 1
    print(f"preview=ok frames={len(shots)}  look at each PNG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_PREVIEW_FRAMES_PY_91968F3DEC

# code-animation-video/scripts/review_times.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/review_times.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/review_times.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_REVIEW_TIMES_PY_8C07A6CED4'
"""Print review timestamps: one per narration clause, just before the clause ends (the settled state).

Reads where each voice line actually starts in the assembled film (the <audio src="assets/voice/NN.wav"
data-start=...> tags in index.html, so transitions are already accounted for) and the clause end
times in audio_meta.json. Use it after explainer_build.py build (assemble, transitions inject), before reviewing:

  python3 review_times.py --project <dir>                 # comma list for sheet.py --at
  python3 review_times.py --project <dir> --table         # clause-by-clause table
  python3 sheet.py --video renders/draft.mp4 --at "$(python3 review_times.py --project .)" --out review --name draft

Taken from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
import sys
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--before", type=float, default=0.15, help="seconds before each clause end (default 0.15)")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    html = (project / "index.html").read_text(encoding="utf-8")
    starts = {}
    for m in re.finditer(r"<audio\b[^>]*>", html):
        tag = m.group(0)
        src = re.search(r'\bsrc="([^"]+)"', tag)
        st = re.search(r'\bdata-start="([\d.]+)"', tag)
        if src and st:
            starts[src.group(1)] = float(st.group(1))
    meta = json.loads((project / "audio_meta.json").read_text(encoding="utf-8"))
    rows = []
    for v in meta["voices"]:
        if v["path"] not in starts:
            sys.exit(f"{v['path']} is not placed in index.html — run explainer_build.py assemble first")
        t0 = starts[v["path"]]
        for w in v["words"]:
            rows.append((v["frame"], w["text"], round(max(t0, t0 + w["end"] - a.before), 2)))
    if a.table:
        for frame, text, t in rows:
            print(f"{t:8.2f}  frame {frame}  {text}")
    else:
        print(",".join(f"{t}" for _, _, t in rows))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_REVIEW_TIMES_PY_8C07A6CED4

# code-animation-video/scripts/sfx_synth.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_synth.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_synth.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_SYNTH_PY_709AAC0832'
#!/usr/bin/env python3
"""Synthesize UI sounds, whooshes and hits offline, from code (no download, no upload, no key).

The generators live in `scripts/sfx_engine/`, copied from whaleyxbt/claude-motion `sfx/` (MIT,
licence in that folder). They are pure Python standard library, 48 kHz, and seeded, so the same
command always writes the same file. This script is the skill's command line for them:

    sfx_synth.py list                                   # every generator and what it is for
    sfx_synth.py one click --out click.wav              # one sound, peak-normalized
    sfx_synth.py one whoosh dur=0.6 f0=300 f1=3200 --out whoosh.wav
    sfx_synth.py one chime "freqs=[523.25,659.25,783.99]" --out chime.wav
    sfx_synth.py cues cues.json --out sfx.wav           # a whole cue sheet, mastered to -14 LUFS

`one` arguments are NAME=VALUE; a value is read as JSON (numbers, lists), otherwise as text.
A cue sheet is JSON:

    {"duration": 12, "seed": 11, "target_lufs": -14,
     "cues": [{"t": 1.2, "sound": "whoosh", "args": {"dur": 0.5, "f0": 400, "f1": 2400},
               "gain": 0.2, "pan": -0.3},
              {"t": 3.0, "sound": "pop", "args": {"f0": 900, "f1": 380}, "gain": 0.3},
              {"sound": "typing", "start": 4, "end": 5.5, "chars": 12},
              {"t": 0, "sound": "pad", "args": {"duration": 12, "chords": [[0, [220, 277.18, 329.63]]]},
               "volume": [[0, 0], [1, 1], [11, 1], [12, 0]], "gain": 0.03}]}

`gain` defaults to 0.25 and `pan` to 0 (-1 left, +1 right; a pan beyond that is held at the edge
with a WARN). `pad` is placed as stereo and takes an optional `volume` curve of [time, level]
points. A cue whose `t` is outside 0..duration is skipped with a WARN; a sheet with nothing left to
mix, or a `one` sound of 0 samples, stops with exit code 2. `cues` prints `check_render_beats=` with
every placed one-shot cue time, ready for `check_render.py --beats`. The engine has no cue-sheet runner for
Python files here: cue sheets are data, never code.

Order of sound sources in this skill: this engine first for UI clicks, pops, blips, chimes,
whooshes, risers and the one impact; `media-asset-kit` `media_kit.py sfx` for recorded real-world
sounds (doors, footsteps, crowds); `synth_score.py` or MiniMax Music 3 for a music bed.
"""

from __future__ import annotations

import argparse
import inspect
import json
import math
from pathlib import Path
import random
import struct
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfx_engine import synth  # noqa: E402
from sfx_engine.mix import Mix  # noqa: E402

SR = synth.SR
HELPERS = {"bandnoise", "envelope"}  # building blocks, not sounds you place on their own
SPECIAL = {"typing"}  # cue-sheet only: Mix.typing


def generators() -> dict:
    """name -> function for every sound generator in the engine."""
    return {name: fn for name, fn in inspect.getmembers(synth, inspect.isfunction)
            if fn.__module__ == synth.__name__ and not name.startswith("_") and name not in HELPERS}


def describe() -> list[dict]:
    rows = []
    for name, fn in sorted(generators().items()):
        doc = (fn.__doc__ or "").strip().splitlines()
        rows.append({"name": name, "signature": f"{name}{inspect.signature(fn)}", "use": doc[0] if doc else ""})
    return rows


def parse_value(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def parse_pairs(pairs: list[str]) -> dict:
    out = {}
    for pair in pairs:
        name, eq, value = pair.partition("=")
        if not eq or not name:
            raise ValueError(f"argument {pair!r} is not NAME=VALUE")
        out[name] = parse_value(value)
    return out


def call(name: str, args: dict):
    """Run one generator with checked arguments; raises ValueError with a readable reason."""
    table = generators()
    if name not in table:
        raise ValueError(f"unknown sound {name!r}; choose one of: {', '.join(sorted(table))}")
    fn = table[name]
    try:
        inspect.signature(fn).bind(**args)
    except TypeError as exc:
        raise ValueError(f"{name}{inspect.signature(fn)}: {exc}") from None
    return fn(**args)


def write_stereo(path: Path, left: list[float], right: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    for a, b in zip(left, right):
        frames += struct.pack("<hh", round(max(-1.0, min(1.0, a)) * 32767),
                              round(max(-1.0, min(1.0, b)) * 32767))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(frames))


def clamp_pan(pan: float, label: str) -> tuple[float, str | None]:
    """Pan held to -1..+1 (beyond that the equal-power law flips one channel's sign), with a warning."""
    if -1.0 <= pan <= 1.0:
        return pan, None
    held = max(-1.0, min(1.0, pan))
    return held, f"{label}: pan {pan:g} is outside -1..+1 and is held at {held:g}"


def render_one(name: str, args: dict, peak_db: float = -3.0, pan: float = 0.0, seed: int = 11):
    """(left, right) for one sound, panned with equal power and scaled so its peak sits at peak_db."""
    random.seed(seed)
    result = call(name, args)
    left, right = result if name == "pad" else (None, None)
    if not len(left if left is not None else result):
        raise ValueError(f"{name} with {args} produced 0 samples; give it a length above 0")
    if left is None:
        ang = (clamp_pan(pan, name)[0] + 1) * math.pi / 4
        left = [s * math.cos(ang) for s in result]
        right = [s * math.sin(ang) for s in result]
    peak = max([abs(v) for v in left + right] or [0.0])
    if peak > 0:
        scale = 10 ** (peak_db / 20) / peak
        left = [v * scale for v in left]
        right = [v * scale for v in right]
    return left, right


def load_cues(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("cues"), list):
        raise ValueError("a cue sheet is a JSON object with a \"cues\" list")
    if not isinstance(data.get("duration"), (int, float)) or data["duration"] <= 0:
        raise ValueError("the cue sheet needs \"duration\" in seconds (> 0)")
    return data


def render_cues(data: dict) -> tuple[Mix, list[float], list[str]]:
    """Place every cue on a Mix (not yet mastered). Returns the mix, one-shot times and warnings."""
    duration = float(data["duration"])
    mix = Mix(duration, seed=int(data.get("seed", 11)))
    times, warnings = [], []
    for i, cue in enumerate(data["cues"]):
        if not isinstance(cue, dict) or "sound" not in cue:
            raise ValueError(f"cue {i}: needs a \"sound\"")
        sound = cue["sound"]
        gain = float(cue.get("gain", 0.25))
        if sound == "typing":
            start, end, chars = float(cue["start"]), float(cue["end"]), int(cue["chars"])
            if end <= start or chars < 1:
                raise ValueError(f"cue {i}: typing needs end > start and chars >= 1")
            if start >= duration:
                warnings.append(f"cue {i} (typing) starts at {start}s, past the {duration}s sheet, and is skipped")
                continue
            mix.typing(start, end, chars)
            continue
        t = float(cue.get("t", 0))
        if not 0 <= t < duration:  # not placed, not counted, not handed to check_render as a beat
            warnings.append(f"cue {i} ({sound}) at {t}s is outside 0-{duration}s and is skipped")
            continue
        args = dict(cue.get("args", {}))
        if sound == "pad":
            if "volume" in cue:
                args["volume"] = synth.envelope([tuple(p) for p in cue["volume"]])
            left, right = call("pad", args)
            mix.put_stereo(t, left, right, gain)
            continue
        pan, warning = clamp_pan(float(cue.get("pan", 0.0)), f"cue {i} ({sound})")
        if warning:
            warnings.append(warning)
        mix.put(t, call(sound, args), gain, pan)
        times.append(round(t, 3))
    return mix, sorted(set(times)), warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog="See the module doc "
                                     "(head of this file) for the cue-sheet format.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_list = sub.add_parser("list", help="list the generators")
    p_list.add_argument("--json", action="store_true")
    p_one = sub.add_parser("one", help="render one sound to a WAV")
    p_one.add_argument("sound")
    p_one.add_argument("args", nargs="*", help="NAME=VALUE generator arguments (VALUE read as JSON)")
    p_one.add_argument("--out", type=Path, required=True)
    p_one.add_argument("--peak-db", type=float, default=-3.0, help="peak level of the file (dBFS)")
    p_one.add_argument("--pan", type=float, default=0.0)
    p_one.add_argument("--seed", type=int, default=11)
    p_cues = sub.add_parser("cues", help="render a JSON cue sheet, mastered")
    p_cues.add_argument("sheet", type=Path)
    p_cues.add_argument("--out", type=Path, required=True)
    p_cues.add_argument("--lufs", type=float, help="loudness target (default: the sheet's target_lufs, else -14)")
    args = parser.parse_args(argv)

    if args.cmd == "list":
        rows = describe()
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for row in rows:
                print(f"{row['signature']}\n    {row['use']}")
        return 0
    try:
        if args.cmd == "one":
            warning = clamp_pan(args.pan, "--pan")[1]
            if warning:
                print(f"WARN: {warning}")
            left, right = render_one(args.sound, parse_pairs(args.args), args.peak_db, args.pan, args.seed)
            write_stereo(args.out, left, right)
            print(f"wrote {args.out}: {args.sound}, {len(left) / SR:.3f}s, {SR} Hz stereo, peak {args.peak_db} dBFS")
            return 0
        data = load_cues(args.sheet)
        mix, times, warnings = render_cues(data)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2
    for line in warnings:
        print(f"WARN: {line}")
    if not any(mix.left) and not any(mix.right):
        print("STOP: nothing to mix: the cue sheet has no sound inside 0-"
              f"{data['duration']}s (empty, or every cue is outside it)", file=sys.stderr)
        return 2
    target = args.lufs if args.lufs is not None else float(data.get("target_lufs", -14.0))
    stats = mix.master(target_lufs=target)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    mix.write(str(args.out))
    print(f"wrote {args.out}: {data['duration']}s, {mix.count} sounds, {stats['lufs']:.1f} LUFS, "
          f"true peak {stats['peak_db']:.1f} dBFS")
    print("check_render_beats=" + ",".join(f"{t:g}" for t in times))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_SYNTH_PY_709AAC0832

# code-animation-video/scripts/sfx_timing.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_timing.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_timing.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_TIMING_PY_029F0D1903'
#!/usr/bin/env python3
"""Check sound-effect timing against the narration (A mode).

Two rules from the upstream lessons (D8):
  1. an effect starts at least --lead seconds (default 0.3) before the next narration clause
     begins, so it never lands on the start of a word;
  2. an effect that plays while a clause is being spoken is about --duck-db (default 6 dB) quieter
     than the film's normal effect level --base-volume (default 0.35, what explainer_build.py assemble uses when
     audio_meta.json gives no volume).

Reads the assembled index.html and audio_meta.json. A voice line is the <audio> whose src is one of
audio_meta.json's voices[].path, the music bed is #el-bgm or audio_meta.json's bgm path, and every
other <audio> is a sound effect, including one written inside a mounted compositions/frames/ file
(its data-start is frame-local, so the frame's start is added). Clause times come from
voices[].words (relative to the voice file) plus that voice tag's data-start, so transitions are
already accounted for. Commented-out tags and strings inside <script> are not counted.

Run it after explainer_build.py build (assemble, transitions inject, place_media), before the first draft; run it again
after any re-assembly or any change to the sounds or the narration.

  python3 sfx_timing.py --project <dir> [--lead 0.3] [--duck-db 6] [--base-volume 0.35]

Exit 0: no sound effects (prints 沒有音效，不用檢查) or every effect passes. Exit 1: at least one
effect is too close to a clause or too loud over narration. Exit 2: inputs are not ready.

The rule comes from the lessons of mathruffian-dot's claude-motion-explainer-video (MIT). Upstream
says its assembly script checks it, but that script is not in the public repo, so this checker was
written for this skill.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese on a non-UTF-8 console

FRAMES_PREFIX = "compositions/frames/"
DEFAULT_DURATION = 1.0  # explainer_build.py assemble's default when an sfx cue has no duration_s
EPS = 1e-6


class NotReady(Exception):
    """The project is missing something this check needs (exit 2)."""


class Tags(HTMLParser):
    """Collect real <audio> tags and frame host divs; comments and script text are skipped by HTMLParser."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.audio = []
        self.hosts = []

    def handle_starttag(self, tag, attrs):
        attributes = {name: value or "" for name, value in attrs}
        if tag == "audio":
            self.audio.append(attributes)
        elif attributes.get("data-composition-src", "").replace("\\", "/").startswith(FRAMES_PREFIX):
            self.hosts.append(attributes)

    handle_startendtag = handle_starttag


def tags_of(text: str) -> Tags:
    parsed = Tags()
    parsed.feed(text)
    parsed.close()
    return parsed


def number(value, default=None):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return default
    return result if math.isfinite(result) else default


def load(project: Path):
    """Return (clauses, effects, listed_in_meta).

    clauses: [(start, end, text, frame)] in film seconds, sorted.
    effects: [{"id", "src", "start", "end", "volume", "where", "guessed_length"}], sorted by start.
    """
    index = project / "index.html"
    if not index.is_file():
        raise NotReady(f"找不到 {index}：先跑 explainer_build.py assemble")
    page = tags_of(index.read_text(encoding="utf-8"))
    meta_path = project / "audio_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else None

    voice_paths = {v.get("path") for v in (meta or {}).get("voices", []) if v.get("path")}
    bgm = ((meta or {}).get("bgm") or {}).get("path")
    starts = {}
    candidates = []
    for attributes in page.audio:
        src = attributes.get("src", "")
        start = number(attributes.get("data-start"))
        if src in voice_paths:
            if start is not None:
                starts[src] = start
            continue
        if attributes.get("id") == "el-bgm" or (bgm and src == bgm):
            continue
        candidates.append((attributes, 0.0, "index.html"))
    for host in page.hosts:
        offset = number(host.get("data-start"), 0.0)
        frame_file = project / host["data-composition-src"].replace("\\", "/")
        if frame_file.is_file():
            for attributes in tags_of(frame_file.read_text(encoding="utf-8")).audio:
                candidates.append((attributes, offset, frame_file.name))

    effects = []
    for attributes, offset, where in candidates:
        local = number(attributes.get("data-start"))
        if local is None:
            continue  # untimed audio never plays in a seek-driven render
        length = number(attributes.get("data-duration"))
        effects.append({
            "id": attributes.get("id") or attributes.get("src", "?"),
            "src": attributes.get("src", ""),
            "start": round(offset + local, 3),
            "end": round(offset + local + (length if length is not None else DEFAULT_DURATION), 3),
            "volume": number(attributes.get("data-volume"), 1.0),
            "where": where,
            "guessed_length": length is None,
        })
    effects.sort(key=lambda effect: effect["start"])
    listed = len((meta or {}).get("sfx") or [])

    if effects and meta is None:
        raise NotReady("index.html 有音訊元素，但找不到 audio_meta.json：這支檢查只用在 A 模式，旁白子句時間要從 audio_meta.json 讀")
    clauses = []
    for voice in (meta or {}).get("voices", []):
        path = voice.get("path")
        if not path:
            continue
        if path not in starts:
            raise NotReady(f"{path} 還沒放進 index.html：先跑 explainer_build.py assemble")
        for word in voice.get("words", []):
            clauses.append((round(starts[path] + float(word["start"]), 3), round(starts[path] + float(word["end"]), 3),
                            word.get("text", ""), voice.get("frame")))
    clauses.sort()
    return clauses, effects, listed


def evaluate(clauses, effects, lead=0.3, duck_db=6.0, base_volume=0.35):
    """One finding per effect: {"effect", "problems": [str], "notes": [str]}."""
    limit = base_volume * 10 ** (-duck_db / 20)
    findings = []
    for effect in effects:
        t, end = effect["start"], effect["end"]
        problems, notes = [], []
        speaking = next((c for c in clauses if c[0] + EPS < t < c[1] - EPS), None)
        if speaking:
            problems.append(f"在子句「{speaking[2]}」（{speaking[0]:.2f}–{speaking[1]:.2f} 秒）唸到一半時響起；"
                            f"移到子句之間的停頓，至少比下一個子句早 {lead:.1f} 秒")
        else:
            following = next((c for c in clauses if c[0] >= t - EPS), None)
            if following:
                gap = following[0] - t
                if gap < lead - EPS:
                    problems.append(f"離下一個子句「{following[2]}」（{following[0]:.2f} 秒開口）只有 {gap:.2f} 秒，"
                                    f"至少要 {lead:.1f} 秒：提前到 {following[0] - lead:.2f} 秒以前")
        overlapped = [c for c in clauses if c[0] < end - EPS and c[1] > t + EPS]
        if overlapped:
            if effect["volume"] > limit + EPS:
                problems.append(f"和旁白「{overlapped[0][2]}」重疊，data-volume {effect['volume']:g} 太大："
                                f"要比一般音效 {base_volume:g} 低 {duck_db:g} dB，即 {limit:.3f} 以下")
            else:
                notes.append(f"和旁白重疊，音量 {effect['volume']:g} 已壓到 {limit:.3f} 以下")
        if effect["guessed_length"]:
            notes.append(f"沒有 data-duration，長度以 {DEFAULT_DURATION:g} 秒估")
        findings.append({"effect": effect, "problems": problems, "notes": notes})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--lead", type=float, default=0.3, help="seconds an effect must lead the next clause (default 0.3)")
    ap.add_argument("--duck-db", type=float, default=6.0, help="how much quieter an effect over narration is (default 6)")
    ap.add_argument("--base-volume", type=float, default=0.35, help="the film's normal effect data-volume (default 0.35)")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    try:
        clauses, effects, listed = load(project)
    except (NotReady, OSError, ValueError, KeyError) as error:
        print(f"無法檢查：{error}", file=sys.stderr)
        return 2
    if not effects:
        if listed:
            print(f"無法檢查：audio_meta.json 列了 {listed} 個音效，index.html 一個都沒有；重跑 explainer_build.py assemble，"
                  "並看它的報告有沒有寫音效檔不在磁碟上而被略過", file=sys.stderr)
            return 2
        print("沒有音效，不用檢查")
        print("RESULT sfx=0")
        return 0
    if not clauses:
        print("沒有旁白子句，音效不會蓋到字；只列出音效位置：")
    findings = evaluate(clauses, effects, a.lead, a.duck_db, a.base_volume)
    bad = 0
    for finding in findings:
        effect = finding["effect"]
        label = f"{effect['start']:7.2f}s  {effect['id']}（{effect['where']}，音量 {effect['volume']:g}）"
        if finding["problems"]:
            bad += 1
            print(f"太近或太大聲  {label}")
            for problem in finding["problems"]:
                print(f"    - {problem}")
        else:
            print(f"OK            {label}")
        for note in finding["notes"]:
            print(f"    · {note}")
    print(f"RESULT sfx={len(findings)} ok={len(findings) - bad} problems={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_TIMING_PY_029F0D1903

# code-animation-video/scripts/sheet.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sheet.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sheet.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SHEET_PY_50F59DA6A1'
"""Contact sheets for motion review: one labelled tile per moment, 4x2 per sheet.

Frames come from a rendered video (via ffmpeg) or from existing images
(e.g. hyperframes snapshot output). Tiles default to 360 px wide, the
phone-feed width, so a readable tile means a readable phone.

  python3 sheet.py --video out/draft.mp4 --timeline timeline.js
  python3 sheet.py --video out/draft.mp4 --from 3 --to 5 --every 0.2
  python3 sheet.py --video out/draft.mp4 --at 3.7,3.75,3.8
  python3 sheet.py --images snaps/a.png snaps/b.png --labels 0.3,1.5

From the review-loop skill of mathruffian-dot/claude-motion-explainer (MIT), itself adapted from
whaleyxbt/claude-motion (MIT); macOS label fonts added. See references/third-party-licenses.md.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

COLS, ROWS = 4, 2
GAP = 8
LABEL_H = 26


def timeline_beats(path, settle):
    """Read window.TL = {...} from timeline.js; return [(label, seconds)]."""
    src = Path(path).read_text(encoding="utf-8")
    body = src[src.index("{"): src.rindex("}") + 1]
    body = re.sub(r"//[^\n]*", "", body)
    body = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', body)
    body = re.sub(r",(\s*[}\]])", r"\1", body)
    tl = json.loads(body)

    beats = []

    def walk(node, key):
        if isinstance(node, (int, float)) and not isinstance(node, bool):
            beats.append((key, float(node)))
        elif isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{key}.{k}" if key else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{key}[{i}]")

    walk(tl, "")
    beats.sort(key=lambda b: b[1])
    return [(f"{k} {t + settle:.2f}s", t + settle) for k, t in beats]


def duration(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(video)],
        check=True, capture_output=True, text=True,
    )
    return float(out.stdout.strip())


def grab(video, t, dest, end):
    # A beat + settle can land past the last frame; show the last frame instead.
    t = max(0.0, min(t, end - 0.05))
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
         "-frames:v", "1", str(dest)],
        check=True,
    )
    if not Path(dest).exists():
        sys.exit(f"ffmpeg wrote no frame at {t:.3f}s")
    return dest


def label_font():
    for name in ("msjh.ttc", "arial.ttf", "DejaVuSans.ttf",
                 "/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(name, 16)
        except OSError:
            continue
    return ImageFont.load_default()


def build_sheets(tiles, out_dir, width, stem):
    if not tiles:
        # Stop before drop_stale: an empty run would delete every earlier page and still exit 0.
        sys.exit(f"STOP: no frames to put on a sheet; {stem}-*.png in {out_dir} left as they were")
    out_dir.mkdir(parents=True, exist_ok=True)
    font = label_font()
    per = COLS * ROWS
    written = []
    for n in range(0, len(tiles), per):
        batch = tiles[n:n + per]
        first = Image.open(batch[0][1])
        h = round(first.height * width / first.width)
        cell_h = h + LABEL_H
        sheet = Image.new("RGB", (COLS * width + (COLS + 1) * GAP,
                                  ROWS * cell_h + (ROWS + 1) * GAP), (24, 24, 24))
        draw = ImageDraw.Draw(sheet)
        for i, (label, img_path) in enumerate(batch):
            x = GAP + (i % COLS) * (width + GAP)
            y = GAP + (i // COLS) * (cell_h + GAP)
            img = Image.open(img_path).convert("RGB").resize((width, h), Image.LANCZOS)
            draw.text((x + 4, y + 4), label, fill=(240, 240, 240), font=font)
            sheet.paste(img, (x, y + LABEL_H))
        dest = out_dir / f"{stem}-{n // per + 1}.png"
        sheet.save(dest)
        written.append(dest)
    drop_stale(out_dir, stem, len(written))
    return written


def drop_stale(out_dir, stem, kept):
    """Remove <stem>-N.png sheets this script wrote on an earlier, longer run (N > kept).

    Otherwise a folder reviewed with "open every sheet" still holds pages of the previous
    render, and an old frame passes for the current one. Only exact <stem>-<number>.png
    names are touched, so other files in the folder stay.
    """
    pattern = re.compile(rf"^{re.escape(stem)}-(\d+)\.png$")
    removed = []
    for f in sorted(Path(out_dir).glob(f"{stem}-*.png")):
        m = pattern.match(f.name)
        if m and int(m.group(1)) > kept:
            f.unlink()
            removed.append(f.name)
    if removed:
        print(f"removed {len(removed)} sheet(s) left from an earlier run: {', '.join(removed)}")
    return removed


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--video", help="rendered video to sample with ffmpeg")
    src.add_argument("--images", nargs="+", help="existing frame images, in order")
    p.add_argument("--timeline", help="timeline.js; one tile per beat")
    p.add_argument("--settle", type=float, default=0.3, help="seconds after each beat (default 0.3)")
    p.add_argument("--at", help="comma-separated times in seconds")
    p.add_argument("--from", dest="t0", type=float)
    p.add_argument("--to", dest="t1", type=float)
    p.add_argument("--every", type=float, default=0.2)
    p.add_argument("--labels", help="comma-separated labels for --images")
    p.add_argument("--width", type=int, default=360, help="tile width in px (default 360 = phone)")
    p.add_argument("--out", default="out/sheets", help="output folder (default out/sheets)")
    p.add_argument("--name", default="beats", help="sheet file stem (default beats)")
    a = p.parse_args()

    if a.images:
        labels = a.labels.split(",") if a.labels else [Path(i).stem for i in a.images]
        if len(labels) != len(a.images):
            sys.exit("--labels must have one entry per image")
        tiles = list(zip(labels, a.images))
    else:
        if a.timeline:
            moments = timeline_beats(a.timeline, a.settle)
            why = f"{a.timeline} holds no numeric beat times"
        elif a.at:
            moments = [(f"{float(t):.2f}s", float(t)) for t in a.at.split(",") if t.strip()]
            why = "--at gives no times"
        elif a.t0 is not None and a.t1 is not None:
            if a.every <= 0:
                sys.exit("STOP: --every must be above 0")
            steps = int(round((a.t1 - a.t0) / a.every)) + 1
            moments = [(f"{a.t0 + i * a.every:.2f}s", a.t0 + i * a.every) for i in range(steps)]
            why = f"--from {a.t0:g} --to {a.t1:g} gives no times (--to is below --from)"
        else:
            sys.exit("with --video, give --timeline, --at, or --from/--to")
        if not moments:
            sys.exit(f"STOP: {why}; no sheet written and earlier {a.name}-*.png pages left as they were")
        tmp = Path(tempfile.mkdtemp(prefix="sheet-"))
        end = duration(a.video)
        tiles = [(lbl, grab(a.video, t, tmp / f"f{i:03d}.png", end)) for i, (lbl, t) in enumerate(moments)]

    for path in build_sheets(tiles, Path(a.out), a.width, a.name):
        print(path)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SHEET_PY_50F59DA6A1

# code-animation-video/scripts/stt_words.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/stt_words.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/stt_words.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_STT_WORDS_PY_4C31BE458F'
#!/usr/bin/env python3
"""Word-timed local transcription of a song (or one stretch of it), for alignment only.

Use it when the shared formal STT route left gaps: Groq can return one
hallucinated line ("曲名字幕" / "音樂") for a whole intro or verse, and its
fallback only triggers on errors, not on missing words. This runs local
faster-whisper with word timestamps and writes Groq-style JSON whose times are
absolute. Feed it to `lyrics_timeline.py align` together with the first STT
file; its words are used for timing, never for wording.

Settings chosen from real failures on sung Mandarin:
- decoded in short overlapping chunks (default 12 s), so one hallucinated
  sentence cannot swallow a whole 30 s window;
- temperature 0 only, so the same input gives the same output every run
  (the library's default sampling fallback made two identical runs differ);
- VAD off, because it filters sung vocals out after the first verse;
- segments that repeat a phrase, or are typical credit/subtitle hallucinations,
  are dropped and listed in the JSON under "dropped".

    audio-to-md-python stt_words.py song.mp3 --out planning/stt.local-full.json
    audio-to-md-python stt_words.py song.mp3 --start 0 --end 31 --out planning/stt.local-0-31.json

Needs faster-whisper (the shared `audio-to-md-python` runtime has it) and ffmpeg.
The first run downloads the model (about 1.6 GB) unless it is already cached.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

LABEL = re.compile(r"^\s*\[(.+?)\]\s*$")
# Phrases Whisper invents over music in Chinese audio (credits, subtitle teams).
JUNK = ("字幕", "曲名", "作詞", "作曲", "词曲", "詞曲", "編曲", "编曲", "李宗盛", "訂閱", "订阅",
        "點贊", "点赞", "Amara", "志願者", "志愿者", "謝謝觀看", "谢谢观看")
SAMPLE_RATE = 16000


def prompt_from(path: Path | None, limit: int = 120) -> str | None:
    if not path:
        return None
    lines = [l.strip() for l in path.read_text(encoding="utf-8-sig").splitlines()
             if l.strip() and not LABEL.match(l)]
    return "，".join(lines)[:limit]


def repeated(text: str) -> bool:
    """True when a 3-6 character phrase occurs three times, or a 2-character one four times."""
    compact = re.sub(r"\s+", "", text)
    for size in range(2, 7):
        limit = 4 if size == 2 else 3
        for i in range(0, max(0, len(compact) - size + 1)):
            if compact.count(compact[i:i + size]) >= limit:
                return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="output JSON (words + segments)")
    parser.add_argument("--start", type=float, default=0.0, help="window start (s)")
    parser.add_argument("--end", type=float, help="window end (s); default: end of file")
    parser.add_argument("--chunk", type=float, default=12.0, help="chunk length (s); 0 = one pass")
    parser.add_argument("--overlap", type=float, default=2.0, help="overlap between chunks (s)")
    parser.add_argument("--prompt-file", type=Path,
                        help="lyrics text used as a short initial prompt (off by default; it can "
                             "make the model echo the prompt over instrumental parts)")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--model", default="large-v3-turbo")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--vad", action="store_true", help="turn VAD on (off by default for singing)")
    parser.add_argument("--keep-junk", action="store_true", help="do not drop repeated/credit segments")
    args = parser.parse_args()

    try:
        from faster_whisper import WhisperModel, decode_audio
    except ImportError:
        sys.exit("STOP: faster-whisper is not importable here; run this with the shared "
                 "audio-to-md-python runtime (LazyPack Item 33) or a Python that has it")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("STOP: ffmpeg not found on PATH")
    if not args.audio.is_file():
        sys.exit(f"STOP: audio not found: {args.audio}")

    with tempfile.TemporaryDirectory() as tmp:
        clip = Path(tmp) / "window.wav"
        cut = [ffmpeg, "-v", "error", "-y", "-ss", f"{args.start}"]
        if args.end is not None:
            cut += ["-to", f"{args.end}"]
        cut += ["-i", str(args.audio), "-ac", "1", "-ar", str(SAMPLE_RATE), str(clip)]
        if subprocess.run(cut, check=False).returncode or not clip.is_file():
            sys.exit("STOP: ffmpeg could not cut the window")
        audio = decode_audio(str(clip), sampling_rate=SAMPLE_RATE)

    total = len(audio) / SAMPLE_RATE
    if args.chunk and args.chunk > args.overlap:
        starts, t = [], 0.0
        while t < total:
            starts.append(t)
            if t + args.chunk >= total:
                break
            t += args.chunk - args.overlap
    else:
        starts = [0.0]
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    prompt = prompt_from(args.prompt_file)

    seg_out, words, dropped = [], [], []
    last_word_end = -1.0
    for offset in starts:
        length = args.chunk if args.chunk else total
        piece = audio[int(offset * SAMPLE_RATE): int(min(total, offset + length) * SAMPLE_RATE)]
        if len(piece) < SAMPLE_RATE // 2:
            continue
        segments, _info = model.transcribe(
            piece, language=args.language, word_timestamps=True, vad_filter=args.vad,
            beam_size=args.beam_size, temperature=0.0, condition_on_previous_text=False,
            initial_prompt=prompt,
        )
        base = args.start + offset
        for seg in segments:
            start, end = round(seg.start + base, 3), round(seg.end + base, 3)
            text = seg.text.strip()
            junk = repeated(text) or any(j in text for j in JUNK)
            if junk and not args.keep_junk:
                dropped.append({"start": start, "end": end, "text": text})
                continue
            seg_out.append({"start": start, "end": end, "text": text})
            for w in seg.words or []:
                w_start, w_end = round(w.start + base, 3), round(w.end + base, 3)
                if w_start < last_word_end - 0.05:  # already heard in the previous chunk's overlap
                    continue
                words.append({"word": w.word, "start": w_start, "end": w_end})
                last_word_end = max(last_word_end, w_end)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({
        "engine": "faster-whisper", "model": args.model, "window": [args.start, args.end],
        "chunk_s": args.chunk, "vad": args.vad, "prompt": bool(prompt), "temperature": 0.0,
        "segments": seg_out, "words": words, "dropped": dropped,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    for seg in seg_out:
        print(f"{seg['start']:>8.2f} {seg['end']:>8.2f} {seg['text']}")
    for seg in dropped:
        print(f"{seg['start']:>8.2f} {seg['end']:>8.2f} DROPPED {seg['text'][:40]}")
    print(f"engine_used=faster-whisper words={len(words)} dropped_segments={len(dropped)} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_STT_WORDS_PY_4C31BE458F

# code-animation-video/scripts/subset_fonts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/subset_fonts.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/subset_fonts.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SUBSET_FONTS_PY_17109E946A'
"""Shrink the CJK fonts to the characters the film actually uses.

Noto Sans/Serif TC are 12–17 MB each and every frame loads them, which slows the render's
setup and inflates each headless-Chrome worker's memory. A finished film uses a few hundred
distinct characters, so a subset is a few hundred KB.

Scans every composition (frames, captions, index — markup AND script strings, so text set from
JS is included), keeps those characters plus ASCII and common CJK punctuation, writes
<font>.subset.woff2 (or .ttf when the `brotli` package is missing) next to each source font,
and repoints every @font-face url() at the subset. Variable-font axes (weight) are kept.

Run LAST, after captions, theme and every text edit — new characters added later would fall back
to a system font. Re-run after any text change (it always subsets from the full source font).

  python3 subset_fonts.py --project <dir> [--fonts NotoSansTC-VF.ttf NotoSerifTC-VF.ttf]
  python3 subset_fonts.py --project <dir> --restore     # point url()s back at the full fonts
  python3 subset_fonts.py --project <dir> --check       # only list characters the font lacks

Every run lists the non-ASCII characters the compositions use that a font has no glyph for (for
example the subscript ₂ in GenSeki Gothic). theme.py puts every piece of text in one face, so such
a character renders in a fallback font or as a box: replace it on screen (N₂ -> N + a smaller 2).
The scan includes code and comments, so a listed character may never reach the screen.
Requires: pip install fonttools  (optional: pip install brotli for woff2)

Adapted from mathruffian-dot/claude-motion-explainer (MIT; also scans root *.js);
see references/third-party-licenses.md.
"""
import argparse
import re
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

EXTRA = "".join(chr(c) for c in range(0x20, 0x7F)) + "，。、？！：；「」『』（）《》〈〉—…·・～％＋－×÷＝≈≠→←↑↓①②③④⑤⑥⑦⑧⑨⑩²³°μ"
# symbols assets/explainer/math-kit.js writes at runtime (its tex() turns "-" into U+2212, "<=" into ≤, \angle into ∠ ...),
# so they never appear literally in the frame files this script scans
EXTRA += "−±≤≥∠△∥⊥≅∽√π∞⇒∴∵⋯"


def compositions(project):
    comp = project / "compositions"
    # root *.js too: a single-file film (mode B) keeps its captions in timeline.js
    files = sorted(comp.glob("**/*.html")) + [project / "index.html"] + sorted(project.glob("*.js"))
    return [f for f in files if f.exists()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--fonts", nargs="+",
                    default=["GenSekiGothic2TW-B.otf", "NotoSansTC-VF.ttf", "NotoSerifTC-VF.ttf"])
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--check", action="store_true", help="only report missing glyphs; write nothing")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    fonts_dir = project / "assets" / "fonts"
    files = compositions(project)

    def full_name(stem):
        for ext in (".otf", ".ttf"):
            if (fonts_dir / f"{stem}{ext}").exists():
                return f"{stem}{ext}"
        return f"{stem}.ttf"

    if a.restore:
        for f in files:
            t = f.read_text(encoding="utf-8")
            t2 = re.sub(r"assets/fonts/([\w.-]+?)\.subset\.(?:woff2|ttf|otf)",
                        lambda m: f"assets/fonts/{full_name(m.group(1))}", t)
            if t2 != t:
                f.write_text(t2, encoding="utf-8")
        print("url()s point at the full fonts again")
        return

    from fontTools import subset
    from fontTools.ttLib import TTFont
    try:
        import brotli  # noqa: F401
        flavor = "woff2"
    except ImportError:
        flavor = None  # keep the source container: .ttf stays .ttf, CFF .otf stays .otf

    used = set()
    for f in files:
        used.update(f.read_text(encoding="utf-8"))
    used = {c for c in used if c.isprintable()}
    chars = used | set(EXTRA)
    print(f"{len(chars)} distinct characters across {len(files)} compositions")

    renames = {}
    for name in a.fonts:
        src = fonts_dir / name
        if not src.exists():
            print("skip (not found):", name)
            continue
        cmap = TTFont(str(src), lazy=True).getBestCmap()
        missing = sorted(c for c in used if ord(c) > 0x7E and not c.isspace() and ord(c) not in cmap)
        if missing:
            print(f"WARN  {name} has no glyph for {len(missing)} character(s) the compositions use: "
                  + " ".join(f"{c}(U+{ord(c):04X})" for c in missing[:40]) + (" ..." if len(missing) > 40 else ""))
        else:
            print(f"{name}: every character used has a glyph")
        if a.check:
            continue
        out = fonts_dir / f"{src.stem}.subset.{'woff2' if flavor else src.suffix.lstrip('.')}"
        opts = subset.Options()
        opts.flavor = flavor
        opts.layout_features = ["*"]
        opts.name_IDs = ["*"]
        opts.notdef_outline = True
        font = subset.load_font(str(src), opts)
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)))
        sub.subset(font)
        subset.save_font(font, str(out), opts)
        print(f"{name}: {src.stat().st_size / 1e6:.1f} MB -> {out.name} {out.stat().st_size / 1e3:.0f} KB")
        renames[name] = out.name

    for f in files:
        t = f.read_text(encoding="utf-8")
        t2 = t
        for full, small in renames.items():
            stem = Path(full).stem
            t2 = re.sub(rf"assets/fonts/{re.escape(stem)}(?:\.subset\.(?:woff2|ttf|otf)|\.(?:ttf|otf))", f"assets/fonts/{small}", t2)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
            print("repointed", f.relative_to(project))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SUBSET_FONTS_PY_17109E946A

# code-animation-video/scripts/synth_score.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/synth_score.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/synth_score.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SYNTH_SCORE_PY_02261E4A13'
#!/usr/bin/env python3
"""Write an original, licence-free music bed with optional accents.

Use it only when the user supplied no song or narration, the video still
needs sound, and MiniMax Music 3 cannot be used (it is tried first; see
references/production-workflow.md). The score is generated from a chord loop,
so it carries no third-party rights. A JSON sidecar lists the exact beat and
bar times, which lets the composition land motion on the beat.

    synth_score.py --duration 32 --mood warm --hits 0.5,30 --whoosh 8,16,24 --out score.wav

Moods: warm (pad + soft plucks), bright (busier plucks), calm (pad, sparse
notes), playful (staccato plucks + light ticks).
Needs only Python 3.9+ (standard library).
"""

from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
import random
import wave
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

RATE = 44100
KEYS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6,
        "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
PROGRESSIONS = {
    "major": [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]],   # I  V  vi IV
    "minor": [[0, 3, 7], [8, 12, 15], [3, 7, 10], [10, 14, 17]],  # i  VI III VII
}
MOODS = {
    #           pad   bass  pluck  pluck_step  staccato  ticks
    "warm":    (0.20, 0.16, 0.11, 1.0,        False,    False),
    "bright":  (0.14, 0.18, 0.15, 0.5,        False,    False),
    "calm":    (0.24, 0.10, 0.09, 2.0,        False,    False),
    "playful": (0.11, 0.18, 0.16, 0.5,        True,     True),
}


def freq(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


class Mix:
    def __init__(self, seconds: float) -> None:
        self.n = int(seconds * RATE) + 1
        self.left = array("d", bytes(8 * self.n))
        self.right = array("d", bytes(8 * self.n))

    def add(self, wave_data: list[float], at: float, pan: float = 0.0) -> None:
        """Mix a mono note in at time `at` with pan -1 (left) .. 1 (right)."""
        start = int(at * RATE)
        gl = math.cos((pan + 1) * math.pi / 4) * math.sqrt(2)
        gr = math.sin((pan + 1) * math.pi / 4) * math.sqrt(2)
        left, right = self.left, self.right
        stop = min(self.n, start + len(wave_data))
        for i in range(max(0, start), stop):
            s = wave_data[i - start]
            left[i] += s * gl
            right[i] += s * gr


_cache: dict = {}


def tone(midi: float, seconds: float, partials, attack: float, release: float, tau: float | None) -> list[float]:
    key = (round(midi, 3), round(seconds, 3), tuple(partials), attack, release, tau)
    if key in _cache:
        return _cache[key]
    n = int(seconds * RATE)
    f = freq(midi)
    steps = [2 * math.pi * f * mult / RATE for mult, _ in partials]
    amps = [amp for _, amp in partials]
    a_n, r_n = max(1, int(attack * RATE)), max(1, int(release * RATE))
    decay = math.exp(-1.0 / (tau * RATE)) if tau else 1.0
    out, env_decay = [], 1.0
    for i in range(n):
        s = 0.0
        for step, amp in zip(steps, amps):
            s += amp * math.sin(step * i)
        env = min(1.0, i / a_n) * min(1.0, (n - i) / r_n) * env_decay
        env_decay *= decay
        out.append(s * env)
    _cache[key] = out
    return out


def noise_sweep(seconds: float, rng: random.Random) -> list[float]:
    n = int(seconds * RATE)
    out, y = [], 0.0
    for i in range(n):
        x = rng.uniform(-1, 1)
        pos = i / n
        coeff = 0.02 + 0.35 * math.sin(math.pi * pos) ** 2
        y += coeff * (x - y)
        out.append(y * math.sin(math.pi * pos) ** 1.5)
    return out


def tick(rng: random.Random) -> list[float]:
    n = int(0.03 * RATE)
    prev, out = 0.0, []
    for i in range(n):
        x = rng.uniform(-1, 1)
        out.append((x - prev) * (1 - i / n) ** 3)
        prev = x
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--duration", type=float, required=True, help="seconds; match the picture")
    parser.add_argument("--out", type=Path, required=True, help="output .wav")
    parser.add_argument("--bpm", type=float, default=84.0)
    parser.add_argument("--key", default="C", choices=sorted(KEYS))
    parser.add_argument("--mode", default="major", choices=sorted(PROGRESSIONS))
    parser.add_argument("--mood", default="warm", choices=sorted(MOODS))
    parser.add_argument("--hits", default="", help="comma-separated bell accent times (s)")
    parser.add_argument("--whoosh", default="", help="comma-separated transition times (s)")
    parser.add_argument("--fade-in", type=float, default=1.0)
    parser.add_argument("--fade-out", type=float, default=2.5)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if args.duration <= 0:
        raise SystemExit("STOP: --duration must be positive")

    rng = random.Random(args.seed)
    pad_amp, bass_amp, pluck_amp, pluck_step, staccato, ticks = MOODS[args.mood]
    beat = 60.0 / args.bpm
    bar = 4 * beat
    root = 48 + KEYS[args.key]
    chords = PROGRESSIONS[args.mode]
    mix = Mix(args.duration + 3.0)
    bars = math.ceil(args.duration / bar)

    pad_partials = ((1, 1.0), (2, 0.35), (3, 0.12))
    pluck_partials = ((1, 1.0), (2, 0.5), (3, 0.22), (4, 0.1))
    bell_partials = ((1, 1.0), (2.0, 0.45), (3.01, 0.22), (4.2, 0.1))

    bar_times = []
    for b in range(bars):
        t0 = b * bar
        bar_times.append(round(t0, 4))
        chord = chords[0] if b == bars - 1 else chords[b % len(chords)]
        for k, interval in enumerate(chord):
            note = tone(root + 12 + interval, bar + 0.9, pad_partials, 0.5, 0.9, None)
            mix.add([s * pad_amp / 1.5 for s in note] if k else [s * pad_amp / 1.3 for s in note],
                    t0, pan=(-0.35, 0.0, 0.35)[k])
        bass_len = beat * (1.0 if staccato else 2.0)
        for half in (0, 2):
            note = tone(root - 12 + chord[0], bass_len, ((1, 1.0), (2, 0.25)), 0.02, 0.15, None)
            mix.add([s * bass_amp for s in note], t0 + half * beat)
        steps = int(4 / pluck_step)
        pattern = [0, 1, 2, 1, 2, 0, 1, 2]
        for j in range(steps):
            at = t0 + j * pluck_step * beat + rng.uniform(-0.004, 0.004)
            interval = chord[pattern[j % len(pattern)]] + (12 if rng.random() < 0.2 else 0)
            length = 0.25 if staccato else 0.9
            note = tone(root + 24 + interval, length, pluck_partials, 0.004, 0.05, 0.28)
            mix.add([s * pluck_amp for s in note], at, pan=rng.uniform(-0.3, 0.3))
        if ticks:
            for j in (1, 3):
                mix.add([s * 0.05 for s in tick(rng)], t0 + j * beat, pan=0.2)

    def parse(text: str) -> list[float]:
        return [float(t) for t in text.split(",") if t.strip()]

    hits, whooshes = parse(args.hits), parse(args.whoosh)
    for t in hits:
        note = tone(root + 36, 2.6, bell_partials, 0.003, 0.3, 1.1)
        mix.add([s * 0.10 for s in note], max(0.0, t), pan=0.15)
    for t in whooshes:
        sweep = noise_sweep(0.9, rng)
        mix.add([s * 0.18 for s in sweep], max(0.0, t - 0.6))

    n = int(args.duration * RATE)
    fade_in, fade_out = int(args.fade_in * RATE), int(args.fade_out * RATE)
    left, right = mix.left, mix.right
    peak, acc = 1e-9, 0.0
    for i in range(n):
        g = min(1.0, i / fade_in if fade_in else 1.0, (n - i) / fade_out if fade_out else 1.0)
        left[i] *= g
        right[i] *= g
        peak = max(peak, abs(left[i]), abs(right[i]))
        acc += left[i] * left[i] + right[i] * right[i]
    rms = math.sqrt(acc / (2 * n)) or 1e-9
    gain = min(10 ** (-18 / 20) / rms, 0.89 / peak)
    pcm = array("h", bytes(4 * n))
    for i in range(n):
        pcm[2 * i] = int(max(-1.0, min(1.0, left[i] * gain)) * 32767)
        pcm[2 * i + 1] = int(max(-1.0, min(1.0, right[i] * gain)) * 32767)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(args.out), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())

    sidecar = args.out.with_suffix(".json")
    sidecar.write_text(json.dumps({
        "file": args.out.name, "duration_s": round(n / RATE, 3), "bpm": args.bpm,
        "key": args.key, "mode": args.mode, "mood": args.mood, "seed": args.seed,
        "beat_s": round(beat, 4), "bar_s": round(bar, 4), "bar_times": bar_times,
        "beat_times": [round(i * beat, 4) for i in range(int(args.duration / beat) + 1)],
        "hits": hits, "whoosh": whooshes,
        "licence": "original output of synth_score.py; no third-party material",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"score={args.out} duration_s={n / RATE:.3f} bpm={args.bpm} bars={bars} sidecar={sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SYNTH_SCORE_PY_02261E4A13

# code-animation-video/scripts/theme.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/theme.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/theme.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_THEME_PY_0E15CC0338'
"""Re-color a built film with a three-color theme: background / main / accent.

Frames are authored in a source palette (e.g. the cobalt-grid preset: cobalt ink on cream paper).
theme.json maps every source color onto the three theme colors, like a slide template:

  paper    -> bg
  ink      -> fg   (text, line art, rules; grids keep their original alpha)
  ink-soft -> fg mixed 70% over bg
  per-frame accents ("accents" in theme.json, keyed by frame file stem):
     block -> accent background + bg text   (chapter cards, result blocks)
     fill  -> accent background             (the one bar that carries the claim)
     text  -> accent text                   (hero numbers)
     stroke -> accent line colour            (an SVG line / outline that carries the point)
  captions: the active word becomes an accent block
  font (optional, theme.json "font"): ONE face for every piece of text in every frame and the
     captions, e.g. {"family": "GenSekiGothic", "weight": 700, "file": "GenSekiGothic2TW-B.otf"}
     (the file lives in assets/fonts/). Overrides whatever stacks the frame workers wrote.

The first run keeps pristine copies in .hyperframes/pre-theme/; every later run starts from those,
so the theme can be changed and re-applied any number of times. Also recolors index.html's ground.
Every themed file carries a THEMED marker. A file WITHOUT the marker was regenerated since the last
run (explainer_build.py captions / assemble, a frame worker rewrite), so its pristine copy is
refreshed from it first; upstream had to delete stale pre-theme copies by hand. Re-run
`explainer_build.py transitions inject` and place_media.py after every theme.py run (both edit
themed output); `explainer_build.py build` runs them in that order.

  python3 theme.py --project <dir>            # apply theme.json
  python3 theme.py --project <dir> --restore  # back to the source palette

Adapted from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
import shutil
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

MARK = "/* theme accents (theme.py) */"
THEMED = "/* themed by theme.py */"


def stamp(text):
    """Insert the THEMED marker into the last <style>, or append it as an HTML comment."""
    if "</style>" in text:
        i = text.rindex("</style>")
        return text[:i] + "  " + THEMED + "\n" + text[i:]
    return text + "\n<!-- " + THEMED + " -->\n"


def rgb(hex_):
    h = hex_.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ca, cb = rgb(a), rgb(b)
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(ca, cb))


def recolor(text, th):
    src, fg, bg = th["source"], th["fg"], th["bg"]
    soft = mix(fg, bg, 0.7)
    fr, fgc, fb = rgb(fg)
    for h in src["ink"]:
        text = re.sub(re.escape(h), fg, text, flags=re.I)
    for h in src["paper"]:
        text = re.sub(re.escape(h), bg, text, flags=re.I)
    for h in src.get("ink_soft", []):
        text = re.sub(re.escape(h), soft, text, flags=re.I)
    r, g, b = src["ink_rgb"].split(",")
    text = re.sub(rf"rgba\(\s*{r}\s*,\s*{g}\s*,\s*{b}\s*,", f"rgba({fr}, {fgc}, {fb},", text)
    return re.sub(r"(?<![\w-])#fff(?![\w])", bg, text, flags=re.I)


def accent_css(spec, th):
    a, bg = th["accent"], th["bg"]
    rules = [MARK]
    rules += [f"{s} {{ background: {a} !important; background-color: {a} !important; color: {bg} !important; }}" for s in spec.get("block", [])]
    rules += [f"{s} {{ background: {a} !important; background-color: {a} !important; border-color: {a} !important; }}" for s in spec.get("fill", [])]
    rules += [f"{s} {{ color: {a} !important; fill: {a} !important; }}" for s in spec.get("text", [])]
    rules += [f"{s} {{ stroke: {a} !important; }}" for s in spec.get("stroke", [])]
    return "\n    " + "\n    ".join(rules) + "\n"


def caption_css(th):
    a, bg, fg = th["accent"], th["bg"], th["fg"]
    return (f"\n  {MARK}\n"
            f"  .caption-word.is-active {{ background: {a} !important; color: {bg} !important; box-shadow: 0 0 0 0.06em {a} !important; }}\n"
            f"  .caption-word.is-spoken {{ color: {fg} !important; }}\n")


def font_css(th, scope):
    """One face for all text. scope: '#root' for frames, '.caption-line' for captions."""
    fo = th.get("font")
    if not fo:
        return ""
    fam, w = fo["family"], fo.get("weight", 700)
    return (f'\n  /* theme font (theme.py) */\n'
            f'  @font-face {{ font-family: "{fam}"; src: url("assets/fonts/{fo["file"]}"); font-weight: 100 900; }}\n'
            f'  {scope}, {scope} * {{ font-family: "{fam}", sans-serif !important; font-weight: {w} !important; }}\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--restore", action="store_true")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    comp, keep = project / "compositions", project / ".hyperframes" / "pre-theme"
    files = sorted((comp / "frames").glob("*.html")) + [comp / "captions.html", project / "index.html"]
    files = [f for f in files if f.exists()]
    if a.restore:
        for f in files:
            k = keep / f.relative_to(project)
            if k.exists():
                shutil.copy2(k, f)
        print("restored the source palette")
        return
    th = json.loads((project / "theme.json").read_text(encoding="utf-8"))
    for f in files:
        k = keep / f.relative_to(project)
        regenerated = k.exists() and THEMED not in f.read_text(encoding="utf-8")
        if not k.exists() or regenerated:
            k.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, k)
            if regenerated:
                print("refreshed pristine copy of", f.relative_to(project))
        text = recolor(k.read_text(encoding="utf-8"), th)
        if f.name == "captions.html":
            i = text.rindex("</style>")
            text = text[:i] + caption_css(th) + font_css(th, ".caption-line") + text[i:]
        elif f.parent.name == "frames":
            i = text.index("</style>")
            accents = th.get("accents", {}).get(f.stem)
            text = text[:i] + (accent_css(accents, th) if accents else "") + font_css(th, "#root") + text[i:]
        f.write_text(stamp(text), encoding="utf-8")
        print("themed", f.relative_to(project))
    print(f"theme: bg {th['bg']} / fg {th['fg']} / accent {th['accent']}")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_THEME_PY_0E15CC0338

# code-animation-video/scripts/treat_images.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/treat_images.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/treat_images.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_TREAT_IMAGES_PY_4BC4C524E2'
"""Fit photos and generated images to the film's three-color theme.

media.json (or images.json) at the project root:
{
  "speirling": {"src": "assets/images/web/speirling.jpg", "crop": [x0, y0, x1, y1],
                "mode": "duotone", "size": [1600, 1000]},
  "hook-loop": {"src": "assets/images/gen/hook-loop.png", "mode": "keep", "darken": 0.85}
}
modes:
  duotone — grayscale, then shadows -> theme bg, highlights -> theme fg (photos from the web:
            they join the palette and leave the accent color to the film's key points)
  keep    — keep the colors (images generated on-theme), optional darken factor
Writes assets/images/treated/<name>.jpg.   python3 treat_images.py --project <dir>

Adapted from mathruffian-dot/claude-motion-explainer-video (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    theme = json.loads((project / "theme.json").read_text(encoding="utf-8"))
    spec_path = project / "media.json"
    if not spec_path.exists():
        spec_path = project / "images.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out_dir = project / "assets" / "images" / "treated"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, s in spec.items():
        if name.startswith("_") or not isinstance(s, dict) or "src" not in s:
            continue
        im = Image.open(project / s["src"]).convert("RGB")
        if s.get("crop"):
            im = im.crop(tuple(s["crop"]))
        if s.get("size"):
            im = ImageOps.fit(im, tuple(s["size"]), Image.LANCZOS)
        if s.get("mode", "duotone") == "duotone":
            g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
            g = ImageEnhance.Contrast(g).enhance(s.get("contrast", 1.15))
            im = ImageOps.colorize(g, black=hex_rgb(theme["bg"]), white=hex_rgb(theme["fg"]))
        if s.get("darken"):
            im = ImageEnhance.Brightness(im).enhance(s["darken"])
        dest = out_dir / f"{name}.jpg"
        im.save(dest, quality=88)
        print(f"{name}: {im.size[0]}x{im.size[1]} -> {dest.relative_to(project)}")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_TREAT_IMAGES_PY_4BC4C524E2

# code-animation-video/scripts/unify_frames.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/unify_frames.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/unify_frames.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_UNIFY_FRAMES_PY_76654C2E7B'
"""Unify cross-frame details that parallel frame workers choose differently.

- Fonts: drop Google Fonts @imports (offline / cloud renders fail on them); declare every local
  face found in <project>/assets/fonts/ (files named Family-Style.woff2, e.g. Newsreader-Regular,
  HankenGrotesk-SemiBold) in every frame; put the Latin face in front of CJK-only stacks so
  numbers, units and formulas look the same in every frame.
- Hairlines (optional): force the top/bottom frame rules to one position in every frame.

theme.json (optional keys):
  "font_stacks": {"NotoSerifTC": "Newsreader", "NotoSansTC": "Hanken Grotesk"}
  "hairlines":   {"top": "3cqw", "bottom": "880px"}

Idempotent — run after any frame is (re)built:  python3 unify_frames.py --project <dir>

Adapted from mathruffian-dot/claude-motion-explainer (MIT); see references/third-party-licenses.md.
"""
import argparse
import json
import re
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

MARK = "/* local Latin faces (unify_frames.py) */"
END = "/* end local Latin faces */"
# Matches one line exactly as faces() writes it. Only used for frames written before END existed, so a
# re-run swaps out our own lines and never touches a worker's own multi-line @font-face rule.
GEN_LINE = (r'[ \t]*@font-face \{ font-family: "[^"\n]+"; src: url\("assets/fonts/[^"\n]+\.woff2"\) '
            r'format\("woff2"\); font-weight: \d+; font-style: (?:normal|italic); \}[ \t]*')
WEIGHTS = {"Thin": 100, "ExtraLight": 200, "Light": 300, "Regular": 400, "Italic": 400, "Medium": 500,
           "SemiBold": 600, "Bold": 700, "ExtraBold": 800, "Black": 900}
FAMILY_NAMES = {"HankenGrotesk": "Hanken Grotesk", "DMMono": "DM Mono", "JetBrainsMono": "JetBrains Mono",
                "InstrumentSerif": "Instrument Serif", "SpaceGrotesk": "Space Grotesk"}


def faces(fonts_dir):
    out = []
    for f in sorted(fonts_dir.glob("*.woff2")):
        fam, _, style = f.stem.partition("-")
        fam = FAMILY_NAMES.get(fam, re.sub(r"(?<=[a-z])(?=[A-Z])", " ", fam))
        w = WEIGHTS.get(style.replace("Italic", "") or "Regular", 400) if style != "Italic" else 400
        st = "italic" if "Italic" in style else "normal"
        out.append(f'@font-face {{ font-family: "{fam}"; src: url("assets/fonts/{f.name}") format("woff2"); '
                   f"font-weight: {w}; font-style: {st}; }}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    cfg_path = project / "theme.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    stacks = cfg.get("font_stacks", {"NotoSerifTC": "Newsreader", "NotoSansTC": "Hanken Grotesk"})
    hair = cfg.get("hairlines")
    block = MARK + "".join("\n    " + x for x in faces(project / "assets" / "fonts")) + "\n    " + END + "\n"
    latin = "|".join(re.escape(v) for v in stacks.values())

    def fix_stack(m):
        stack = m.group(1)
        if re.search(latin, stack):
            return m.group(0)
        for cjk, lat in stacks.items():
            if stack.lstrip().startswith(f'"{cjk}"'):
                return m.group(0).replace(stack, f'"{lat}", ' + stack.lstrip(), 1)
        return m.group(0)

    for f in sorted((project / "compositions" / "frames").glob("*.html")):
        t0 = f.read_text(encoding="utf-8")
        t = re.sub(r"[ \t]*@import url\(\"https://fonts\.googleapis\.com[^\n]*\n", "", t0)
        if MARK in t and END in t:
            t = re.sub(re.escape(MARK) + r".*?" + re.escape(END) + r"[ \t]*\n", lambda m: block, t, count=1, flags=re.S)
        elif MARK in t:
            t = re.sub(re.escape(MARK) + r"(?:\n" + GEN_LINE + r")*\n", lambda m: block, t, count=1)
        else:
            i = re.search(r"<style[^>]*>", t).end()
            t = t[:i] + "\n    " + block + t[i:]
        t = re.sub(r"font-family:\s*([^;{}]*,[^;{}]*);", fix_stack, t)
        if hair:
            t = re.sub(r'(hair(?:line)?-top"\]\s*\{\s*top:\s*)[\d.]+(px|cqw)', rf"\g<1>{hair['top']}", t)
            t = re.sub(r'(hair(?:line)?-bottom"\]\s*\{\s*top:\s*)[\d.]+(px|cqw)', rf"\g<1>{hair['bottom']}", t)
        if t != t0:
            f.write_text(t, encoding="utf-8")
        print("patched" if t != t0 else "ok     ", f.name)


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_UNIFY_FRAMES_PY_76654C2E7B

# code-animation-video/scripts/voice_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/voice_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/voice_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_VOICE_CHECK_PY_1E9A36135A'
#!/usr/bin/env python3
"""Second opinion on the narration: transcribe it and flag lines that do not say the script.

Mode A times captions from the script's own clauses (voice_meta.py), never from speech
recognition, so captions cannot pick up simplified characters or wrong digits. Recognition is
still useful as a check: a dropped word, a skipped clause or a misread name (lesson 30's
"Roadster" -> "Rose Stare") shows up as text that does not match the line. A wrong tone does not;
that still needs a human ear.

  python3 voice_check.py --project <dir>                 # shared route: Groq first, faster-whisper fallback
  python3 voice_check.py --project <dir> --local-only    # never upload: faster-whisper on this machine
  python3 voice_check.py --project <dir> --dry-run       # print the transcription command only

It joins assets/voice/NN.wav (the trimmed lines in audio_meta.json) into one file with a
1-second gap between lines, runs video-processing-automation's transcribe_preferred.py once
(`--language zh --traditional`, no prompt, so the script cannot bias the result), and compares
each line's heard text with its SCRIPT.md line after removing punctuation and spelling numbers
the way the script does (97 -> 九十七, 0.81 -> 零點八一). Writes <out>/voice_check.json and prints
the engine actually used (and the Groq fallback reason when there is one).

A line is flagged (LOOK) when its match ratio is below --threshold (default 0.85), or when any
difference touches a number, a negation (不、沒、無、非、未、別、勿、否、莫) or a Latin word: the
differences that change the meaning while barely moving the ratio (one dropped 「不」 in a 47-character
line still scores 0.98). When the shared route falls back to MacWhisper, which writes only the SRT,
the cues of that SRT are compared instead of words.
Exit 0: nothing flagged. Exit 1: some lines are flagged; listen to them, and fix a real misreading
with fix_voice.py. Exit 2: the check could not run (no voice files, an unreadable SCRIPT.md, ffmpeg
or ffprobe failing, or no transcript at all).
Groq uploads the audio; it runs only when cloud upload was approved for the shared route, and
private narration takes --local-only.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shlex
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import voice_meta  # noqa: E402  script_lines(), the same parser narrate_lines.py follows
sys.stdout.reconfigure(errors="replace")

TRANSCRIBER = HERE.parents[1] / "video-processing-automation" / "scripts" / "transcribe_preferred.py"
GAP = 1.0
DIGITS = "零一二三四五六七八九"
NUMERALS = set(DIGITS + "十百千萬億點")
NEGATIONS = set("不沒無非未別勿否莫")


class CheckError(Exception):
    """The check could not run; main() prints it as STOP and exits 2."""


def _below_10000(n: int) -> str:
    out, zero = "", False
    for value, unit in ((1000, "千"), (100, "百"), (10, "十"), (1, "")):
        d = n // value % 10
        if d:
            out += ("零" if zero and out else "") + DIGITS[d] + unit
            zero = False
        elif out:
            zero = True
    return out


def spoken_int(n: int) -> str:
    """97 -> 九十七, 10 -> 十, 2026 -> 二千零二十六, 30000 -> 三萬."""
    if n == 0:
        return "零"
    parts, rest = [], n
    for value, unit in ((10 ** 8, "億"), (10 ** 4, "萬"), (1, "")):
        chunk, rest = divmod(rest, value)
        if chunk:
            text = _below_10000(chunk)
            if parts and chunk < 1000:
                text = "零" + text
            parts.append(text + unit)
    text = "".join(parts)
    return text[1:] if text.startswith("一十") else text


def spoken_number(token: str) -> str:
    whole, _, frac = token.replace(",", "").partition(".")
    text = spoken_int(int(whole)) if whole else "零"
    return text + ("點" + "".join(DIGITS[int(c)] for c in frac) if frac else "")


def normalise(text: str) -> str:
    """Letters and digits only, numbers spelled out, Latin lower-cased."""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"(?<!\d)(\d{4})(?=\s*年)", lambda m: "".join(DIGITS[int(c)] for c in m.group(1)), text)
    text = re.sub(r"(\d[\d,]*(?:\.\d+)?)\s*%", lambda m: "百分之" + spoken_number(m.group(1)), text)
    text = re.sub(r"\d[\d,]*(?:\.\d+)?", lambda m: spoken_number(m.group(0)), text)
    text = text.replace("兩", "二").replace("〇", "零")  # 兩千 / 二千 and 〇 / 零 are the same spoken number
    return "".join(c for c in text.lower() if unicodedata.category(c)[0] in "LN")


def compare(script: str, heard: str) -> dict:
    a, b = normalise(script), normalise(heard)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    missing = [a[i1:i2] for op, i1, i2, _, _ in sm.get_opcodes() if op in ("delete", "replace")]
    extra = [b[j1:j2] for op, _, _, j1, j2 in sm.get_opcodes() if op in ("insert", "replace")]
    changed = "".join(missing + extra)
    kinds = [kind for kind, hit in (("number", any(c in NUMERALS or c.isdigit() for c in changed)),
                                    ("negation", any(c in NEGATIONS for c in changed)),
                                    ("name", any(c.isascii() and c.isalpha() for c in changed))) if hit]
    return {"ratio": round(sm.ratio(), 3) if a or b else 1.0, "missing": missing, "extra": extra,
            "key_differences": kinds}


def heard_per_line(words: list[dict], windows: list[tuple[int, float, float]]) -> dict[int, str]:
    """Words whose midpoint falls inside each line's window (start - 0.3 s, end + 0.5 s)."""
    out = {n: [] for n, _, _ in windows}
    for w in words:
        mid = (float(w["start"]) + float(w["end"])) / 2
        for n, s, e in windows:
            if s - 0.3 <= mid < e + 0.5:
                out[n].append(str(w.get("word", w.get("text", ""))))
                break
    return {n: "".join(parts).strip() for n, parts in out.items()}


def probe(path: Path) -> float:
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
        return float(r.stdout.strip())
    except (OSError, ValueError) as exc:
        raise CheckError(f"ffprobe could not read {path} ({exc}); is ffprobe installed and the file a WAV?")


def srt_words(path: Path) -> list[dict]:
    """SRT cues as words (MacWhisper, the shared route's last option, writes only an SRT)."""
    def secs(stamp: str) -> float:
        h, m, s = stamp.replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    words = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8").strip()):
        rows = block.strip().splitlines()
        hit = next((i for i, row in enumerate(rows) if "-->" in row), None)
        if hit is None:
            continue
        a, b = (x.strip() for x in rows[hit].split("-->", 1))
        words.append({"start": secs(a), "end": secs(b.split()[0]), "word": "".join(rows[hit + 1:])})
    return words


def join_lines(files: list[Path], out: Path) -> list[tuple[float, float]]:
    """One WAV with GAP seconds of silence after each line; returns each line's (start, end)."""
    spans, t = [], 0.0
    inputs, chain = [], []
    for k, f in enumerate(files):
        d = probe(f)
        spans.append((round(t, 3), round(t + d, 3)))
        t += d + GAP
        inputs += ["-i", str(f)]
        chain.append(f"[{k}:a]aresample=16000,aformat=channel_layouts=mono,apad=pad_dur={GAP}[a{k}]")
    graph = ";".join(chain) + ";" + "".join(f"[a{k}]" for k in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[out]"
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[out]",
                            "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True)
    except OSError as exc:
        raise CheckError(f"ffmpeg could not start ({exc})")
    if r.returncode:
        raise CheckError(f"ffmpeg could not join the narration: {r.stderr.strip()[-400:]}")
    return spans


def main(argv: list[str] | None = None) -> int:
    try:
        return run(argv)
    except (CheckError, voice_meta.ScriptError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 2


def run(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--out", type=Path, help="report folder (default: <project>/../checks/voice_check)")
    ap.add_argument("--local-only", action="store_true", help="never upload: transcribe with faster-whisper here")
    ap.add_argument("--engine", default="auto", choices=("auto", "groq", "faster-whisper"))
    ap.add_argument("--threshold", type=float, default=0.85)
    ap.add_argument("--transcriber", type=Path, default=Path(os.environ.get("CAV_TRANSCRIBER", TRANSCRIBER)))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    project = Path(a.project).resolve()
    out = (a.out or project.parent / "checks" / "voice_check").resolve()
    lines = voice_meta.script_lines(project)
    if not (project / "audio_meta.json").exists():
        raise CheckError("audio_meta.json not found; run voice_meta.py first")
    meta = json.loads((project / "audio_meta.json").read_text(encoding="utf-8"))
    voices = sorted(meta["voices"], key=lambda v: v["frame"])
    files = [project / v["path"] for v in voices]
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        print("STOP: run voice_meta.py first; missing " + ", ".join(missing), file=sys.stderr)
        return 2
    engine = "faster-whisper" if a.local_only else a.engine
    joined, srt = out / "narration.wav", out / "narration.srt"
    words_json = out / "narration.words.json"
    cmd = [sys.executable, str(a.transcriber), str(joined), "--out", str(srt), "--raw-json", str(words_json),
           "--engine", engine, "--language", "zh", "--traditional"]
    print("run=" + shlex.join(cmd))
    if a.dry_run:
        return 0
    out.mkdir(parents=True, exist_ok=True)
    for stale in (srt, words_json):  # never read a transcript left by an earlier run
        if stale.exists():
            stale.unlink()
    spans = join_lines(files, joined)
    r = subprocess.run(cmd, capture_output=True, text=True)
    route = [ln for ln in r.stdout.splitlines() if re.match(r"(route|skip|fallback|engine_used)=", ln)]
    for ln in route:
        print(ln)
    if r.returncode or not (words_json.exists() or srt.exists()):
        raise CheckError(f"transcription failed (exit {r.returncode}):\n{(r.stdout + r.stderr)[-1200:]}")
    if words_json.exists():
        data = json.loads(words_json.read_text(encoding="utf-8"))
        words = data.get("words") or [{"start": s["start"], "end": s["end"], "word": s["text"]}
                                      for s in data.get("segments", [])]
    else:
        words = srt_words(srt)
        print("note: no word JSON (the route ended at MacWhisper); compared the SRT cues")
    heard = heard_per_line(words, [(v["frame"], s, e) for v, (s, e) in zip(voices, spans)])
    rows, flagged = [], []
    for v in voices:
        n = int(v["frame"])
        result = compare(lines.get(n, ""), heard.get(n, ""))
        rows.append({"line": n, "script": lines.get(n, ""), "heard": heard.get(n, ""), **result})
        mark = "ok  " if result["ratio"] >= a.threshold and not result["key_differences"] else "LOOK"
        if mark == "LOOK":
            flagged.append(n)
        print(f"{mark} line {n:>2} ratio {result['ratio']:.2f}  heard: {heard.get(n, '')}"
              + (f"  missing: {'/'.join(result['missing'])}" if result["missing"] else "")
              + (f"  extra: {'/'.join(result['extra'])}" if result["extra"] else "")
              + (f"  [{', '.join(result['key_differences'])}]" if result["key_differences"] else ""))
    used = next((ln.split("=", 1)[1].split()[0] for ln in route if ln.startswith("engine_used=")), engine)
    fallback = next((ln.split("reason=", 1)[1] for ln in route if ln.startswith("fallback=")), None)
    report = {"engine_used": used, "groq_fallback_reason": fallback, "threshold": a.threshold,
              "flagged": flagged, "lines": rows}
    (out / "voice_check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"voice_check: {len(rows) - len(flagged)}/{len(rows)} lines match (engine {used})"
          + (f"; listen to line(s) {flagged}" if flagged else "") + f" -> {out / 'voice_check.json'}")
    return 1 if flagged else 0


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_VOICE_CHECK_PY_1E9A36135A

# code-animation-video/scripts/voice_meta.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/voice_meta.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/voice_meta.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_VOICE_META_PY_D6BA68A50B'
"""Narration WAVs -> trimmed WAVs + audio_meta.json for the mode A (narrated explainer) pipeline.

For each <project>/assets/voice/raw/NN.wav (NN = storyboard frame number, from any TTS engine):
  1. trim leading/trailing silence (keep 80 ms head, 150 ms tail) -> assets/voice/NN.wav
  2. find pauses with ffmpeg silencedetect and time each clause of that frame's SCRIPT.md line
     (clauses split at Chinese/Latin punctuation) onto the speech spans between pauses
  3. write audio_meta.json: voices[{frame, path, source:"host", speech_s, duration_s,
     words:[{text,start,end}]}]; an existing file's "bgm", "sfx" and any other keys are kept, so
     re-running after placing music or effects does not drop them

Clause-level "words" keep captions in the script's own text — no ASR, so no simplified-character
or digit/number mismatches. `explainer_build.py captions` then groups clauses into caption lines;
voice_check.py transcribes the lines only to flag a dropped or misread word.

  python3 voice_meta.py --project <dir> [--pad 0.7] [--last-pad 1.8] [--gain-db 6]
--gain-db applies the SAME gain to every line (then a limiter at -1.5 dBFS), keeping the lines'
relative loudness: use it when check_render.py --loudness reports the film below -14 LUFS.
Requires ffmpeg + ffprobe on PATH.

Adapted from mathruffian-dot/claude-motion-explainer (MIT; --gain-db added);
see references/third-party-licenses.md.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
sys.stdout.reconfigure(errors="replace")  # never crash printing Chinese or accented names on a non-UTF-8 console

HEAD_KEEP, TAIL_KEEP = 0.08, 0.15
# The film's very first caption cue must not sit at 0.000: the caption skin switches the active word
# with tl.set(..., start), and a set at position 0 never fires in a seek-driven render, so the
# first line would stay un-highlighted for its whole duration (measured with 0.05 s). 0.1 s also
# follows hyperframes references/captions.md (a caption at exactly 0 s looks pre-existing).
FIRST_CUE_MIN = 0.1
NOISE, MIN_GAP = "-38dB", 0.10
SPLIT = r"[，。？！；、：,.?!;:]"
MIN_CLAUSE = 0.2   # a clause shorter than this (say 「對」) still gets this much time, never a negative span
LINE_HEAD = re.compile(r"^##[ \t]+Line[ \t]+(\d+)\b.*$", re.M)


class ScriptError(Exception):
    """SCRIPT.md is not in the one-indented-line-per-section shape; the message says what to fix."""


def run(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.stdout.strip())


def speech_spans(path):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
               "-af", f"silencedetect=noise={NOISE}:d={MIN_GAP}", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    total = duration(path)
    if len(ends) < len(starts):
        ends.append(total)
    spans, cur = [], 0.0
    for s, e in zip(starts, ends):
        if s > cur + 0.02:
            spans.append((cur, s))
        cur = e
    if cur < total - 0.02:
        spans.append((cur, total))
    return spans, total


def trim(src, dst):
    spans, total = speech_spans(src)
    if not spans:
        sys.exit(f"no speech found in {src}")
    a = max(0.0, spans[0][0] - HEAD_KEEP)
    b = min(total, spans[-1][1] + TAIL_KEEP)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
         "-c:a", "pcm_s16le", str(dst)])


def clauses(text):
    parts, buf = [], ""
    for ch in text:
        if re.match(SPLIT, ch):
            if buf.strip():
                parts.append(buf.strip() + (ch if ch in "？?" else ""))
            buf = ""
        else:
            buf += ch
    if buf.strip():
        parts.append(buf.strip())
    return parts


def time_clauses(parts, spans):
    """Equal counts -> one span per clause. Otherwise lay clauses over speech time by
    character share, then snap each boundary into the nearest pause after the clause's start.
    Times only move forward: every clause gets at least MIN_CLAUSE and starts where the last ended."""
    if len(parts) == len(spans):
        return [(p, s, e) for p, (s, e) in zip(parts, spans)]
    total_speech = sum(e - s for s, e in spans)
    weights = [max(1, len(re.sub(r"\s", "", p))) for p in parts]
    wsum = sum(weights)
    final = spans[-1][1]

    def at(frac):
        target = frac * total_speech
        for s, e in spans:
            if target <= e - s:
                return s + target
            target -= e - s
        return final

    gaps = [(spans[i][1], spans[i + 1][0]) for i in range(len(spans) - 1)]
    mid = lambda g: (g[0] + g[1]) / 2  # noqa: E731
    out, acc, start = [], 0, spans[0][0]
    for k, (p, w) in enumerate(zip(parts, weights)):
        acc += w
        if k == len(parts) - 1:
            out.append((p, start, max(final, start)))
            break
        end = nxt = at(acc / wsum)
        usable = [g for g in gaps if g[0] >= start + MIN_CLAUSE]
        near = min(usable, key=lambda g: abs(mid(g) - end), default=None)
        if near and abs(mid(near) - end) < 0.35:
            end, nxt = near
        end = min(max(end, start + MIN_CLAUSE), max(final, start))
        nxt = min(max(nxt, end), final)
        out.append((p, start, end))
        start = nxt
    return out


def parse_script(text):
    """{line number: spoken sentence} from SCRIPT.md: each `## Line N` section holds exactly one line
    indented by 4 spaces or a tab. Anything else is a ScriptError naming the section, never a guess
    (a lazy match used to swallow the next section, so frame 1 spoke line 2 and line 2 vanished)."""
    heads = list(LINE_HEAD.finditer(text))
    if not heads:
        raise ScriptError("SCRIPT.md has no `## Line N` sections")
    out = {}
    for k, m in enumerate(heads):
        n = int(m.group(1))
        body = text[m.end():heads[k + 1].start() if k + 1 < len(heads) else len(text)]
        body = re.split(r"(?m)^#{1,6}[ \t]", body)[0]   # another heading ends the section
        spoken = [ln.expandtabs(4).strip() for ln in body.splitlines()
                  if ln.strip() and ln.expandtabs(4).startswith("    ")]
        if n in out:
            raise ScriptError(f"SCRIPT.md has two `## Line {n}` sections")
        if not spoken:
            raise ScriptError(f"`## Line {n}` has no spoken sentence: indent it by 4 spaces (or one tab)")
        if len(spoken) > 1:
            raise ScriptError(f"`## Line {n}` has {len(spoken)} indented lines; keep the spoken sentence on one")
        out[n] = spoken[0]
    return out


def script_lines(project):
    return parse_script((Path(project) / "SCRIPT.md").read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--pad", type=float, default=0.7, help="seconds of hold after each line")
    ap.add_argument("--last-pad", type=float, default=1.8, help="hold after the closing line")
    ap.add_argument("--gain-db", type=float, default=0.0, help="uniform gain for every line, then a limiter")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    raw, out = project / "assets/voice/raw", project / "assets/voice"
    try:
        lines = script_lines(project)
    except ScriptError as exc:
        sys.exit(f"STOP: {exc}")
    frames = sorted(lines)
    voices = []
    for n in frames:
        src = raw / f"{n:02d}.wav"
        if not src.exists():
            sys.exit(f"missing {src}")
        dst = out / f"{n:02d}.wav"
        trim(src, dst)
        spans, total = speech_spans(dst)  # pauses measured at the original level, so timing stays put
        timed = time_clauses(clauses(lines[n]), spans)
        if n == frames[0] and timed and timed[0][1] < FIRST_CUE_MIN:
            timed[0] = (timed[0][0], FIRST_CUE_MIN, max(timed[0][2], FIRST_CUE_MIN + 0.1))
        if a.gain_db:
            louder = dst.with_suffix(".gain.wav")
            run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-af",
                 f"volume={a.gain_db:.2f}dB,alimiter=limit=0.84:level=false",
                 "-c:a", "pcm_s16le", str(louder)])
            louder.replace(dst)
        pad = a.last_pad if n == frames[-1] else a.pad
        voices.append({
            "frame": n, "path": f"assets/voice/{n:02d}.wav", "source": "host",
            "speech_s": round(total, 3), "duration_s": round(total + pad, 2),
            "words": [{"text": t, "start": round(s, 3), "end": round(e, 3)} for t, s, e in timed],
        })
        print(f"frame {n}: {total:.2f}s speech, {len(spans)} spans, {len(timed)} clauses")
    meta_path = project / "audio_meta.json"
    old = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    meta = {"bgm": old.get("bgm"), "voices": voices, "sfx": old.get("sfx") or []}
    meta.update({k: v for k, v in old.items() if k not in meta})
    if old.get("bgm") or old.get("sfx"):
        print(f"kept from the existing audio_meta.json: bgm {'yes' if old.get('bgm') else 'no'}, "
              f"{len(old.get('sfx') or [])} sound effect(s)")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print("total", round(sum(v["duration_s"] for v in voices), 2), "s -> audio_meta.json")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_VOICE_META_PY_D6BA68A50B

# code-animation-video/scripts/sfx_engine/LICENSE
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/LICENSE")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/LICENSE" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_LICENSE_8A3B10EE61'
MIT License

Copyright (c) 2026 whaleyxbt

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
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_LICENSE_8A3B10EE61

# code-animation-video/scripts/sfx_engine/__init__.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/__init__.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/__init__.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_INIT_PY_519712E6B7'
# Copied unchanged from whaleyxbt/claude-motion `sfx/__init__.py` at commit 6f80380
# (MIT License, Copyright (c) 2026 whaleyxbt; full text in LICENSE beside this file).
# code-animation-video drives it through scripts/sfx_synth.py; the `python3 -m sfx` usage in the
# docstring below is upstream's layout (its cue-sheet runner is not included here).
"""Procedural sound design for motion graphics. Pure Python stdlib, 48 kHz stereo.

    python3 -m sfx sfx/cues/effort.py      render a cue sheet to WAV
    python3 -m sfx --list                  list the sound generators
"""

import sys

# Windows consoles and pipes default to cp1252, which cannot print the arrows and
# minus signs these scripts use. Any script that imports sfx gets UTF-8 output.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure") and (_stream.encoding or "").lower() != "utf-8":
        _stream.reconfigure(encoding="utf-8")

from .mix import Mix
from .synth import SR

__all__ = ["Mix", "SR"]
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_INIT_PY_519712E6B7

# code-animation-video/scripts/sfx_engine/loudness.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/loudness.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/loudness.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_LOUDNESS_PY_A4A66EBD28'
# Copied unchanged from whaleyxbt/claude-motion `sfx/loudness.py` at commit 6f80380
# (MIT License, Copyright (c) 2026 whaleyxbt; full text in LICENSE beside this file).
# code-animation-video drives it through scripts/sfx_synth.py.
"""Integrated loudness (ITU-R BS.1770-4, EBU R128 gating) for 48 kHz stereo."""

import math

# K-weighting at 48 kHz: high shelf, then high-pass (coefficients from BS.1770).
_SHELF = ((1.53512485958697, -2.69169618940638, 1.19839281085285), (-1.69065929318241, 0.73248077421585))
_HIGHPASS = ((1.0, -2.0, 1.0), (-1.99004745483398, 0.99007225036621))


def _biquad(x, coeffs):
    (b0, b1, b2), (a1, a2) = coeffs
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return y


def _kernels(taps=8):
    out = []
    for frac in (0.25, 0.5, 0.75):
        k = []
        for j in range(-taps + 1, taps + 1):
            d = j - frac
            k.append((j, math.sin(math.pi * d) / (math.pi * d) * 0.5 * (1 + math.cos(math.pi * d / taps))))
        out.append(k)
    return out


_TP_KERNELS = _kernels()


def true_peak(x, near=0.7):
    """Linear true peak: 4x windowed-sinc interpolation around samples above near × sample peak."""
    peak = max(map(abs, x)) or 0.0
    lim = near * peak
    tp = peak
    for i in range(8, len(x) - 8):
        if abs(x[i]) < lim and abs(x[i + 1]) < lim:
            continue
        for kernel in _TP_KERNELS:
            v = abs(sum(c * x[i + j] for j, c in kernel))
            if v > tp:
                tp = v
    return tp


def integrated_lufs(left, right, sr=48000):
    """Integrated loudness in LUFS; -inf for silence."""
    if sr != 48000:
        raise ValueError("K-weighting coefficients here are for 48 kHz")
    kl = _biquad(_biquad(left, _SHELF), _HIGHPASS)
    kr = _biquad(_biquad(right, _SHELF), _HIGHPASS)

    cs = [0.0]
    acc = 0.0
    for a, b in zip(kl, kr):
        acc += a * a + b * b
        cs.append(acc)

    block, hop = int(0.4 * sr), int(0.1 * sr)
    z = [(cs[i + block] - cs[i]) / block for i in range(0, len(kl) - block + 1, hop)]
    lufs = lambda power: -0.691 + 10 * math.log10(power)

    above_abs = [p for p in z if p > 0 and lufs(p) > -70]
    if not above_abs:
        return float("-inf")
    relative = lufs(sum(above_abs) / len(above_abs)) - 10
    gated = [p for p in above_abs if lufs(p) > relative]
    return lufs(sum(gated) / len(gated))
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_LOUDNESS_PY_A4A66EBD28

# code-animation-video/scripts/sfx_engine/mix.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/mix.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/mix.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_MIX_PY_D400D93EAF'
# Copied unchanged from whaleyxbt/claude-motion `sfx/mix.py` at commit 6f80380
# (MIT License, Copyright (c) 2026 whaleyxbt; full text in LICENSE beside this file).
# code-animation-video drives it through scripts/sfx_synth.py.
"""Mixer: place sounds in time, master to a loudness target, write a WAV."""

import math
import os
import random
import struct
import wave

from .loudness import integrated_lufs, true_peak
from .synth import SR, key

DRIVES = (1.2, 1.5, 1.8, 2.0, 2.2, 2.5, 3.0, 4.0)


class Mix:
    def __init__(self, duration, seed=11):
        random.seed(seed)
        self.duration = duration
        self.n = int(SR * duration)
        self.left = [0.0] * self.n
        self.right = [0.0] * self.n
        self.count = 0
        self._out = None

    def put(self, t, samples, gain=1.0, pan=0.0):
        """Place mono samples at t seconds. pan: -1 left, 0 centre, +1 right (equal power)."""
        ang = (pan + 1) * math.pi / 4
        gl, gr = gain * math.cos(ang), gain * math.sin(ang)
        i0 = int(t * SR)
        for k, s in enumerate(samples):
            i = i0 + k
            if 0 <= i < self.n:
                self.left[i] += s * gl
                self.right[i] += s * gr
        self.count += 1

    def put_stereo(self, t, left, right, gain=1.0):
        """Place a stereo pair (e.g. from synth.pad) at t seconds."""
        i0 = int(t * SR)
        for k, (a, b) in enumerate(zip(left, right)):
            i = i0 + k
            if 0 <= i < self.n:
                self.left[i] += a * gain
                self.right[i] += b * gain
        self.count += 1

    def typing(self, start, end, chars, gain=(0.16, 0.26), jitter=0.006, spread=0.3):
        """One keystroke per character, evenly spaced from start to end, humanized."""
        for k in range(chars):
            tk = start + (end - start) * k / chars
            self.put(tk + random.uniform(-jitter, jitter), key(), random.uniform(*gain), random.uniform(-spread, spread))

    def master(self, target_lufs=-14.0, ceiling_db=-2.0, fade_out=0.25):
        """Soft-clip and set gain so the mix hits target_lufs with true peak <= ceiling_db.

        Drive only rises when the ceiling would otherwise be crossed. The ceiling
        leaves room for AAC overshoot, so the muxed MP4 stays under -1 dBTP. If no
        drive reaches the target within the ceiling, the mix comes out quieter
        rather than crushed.
        """
        peak = max(max(map(abs, self.left)), max(map(abs, self.right))) or 1.0
        fade_n = int(fade_out * SR)
        fade = [1.0 if i < self.n - fade_n else (self.n - i) / fade_n for i in range(self.n)]
        ceiling = 10 ** (ceiling_db / 20)

        best = None
        for drive in DRIVES:
            norm = math.tanh(drive)
            left = [math.tanh(drive * x / peak) / norm * f for x, f in zip(self.left, fade)]
            right = [math.tanh(drive * x / peak) / norm * f for x, f in zip(self.right, fade)]
            gain = 10 ** ((target_lufs - integrated_lufs(left, right)) / 20)
            if gain > ceiling:
                continue
            tp = max(true_peak(left), true_peak(right))
            fit = min(gain, ceiling / tp)
            if best is None or fit / gain > best[0]:
                best = (fit / gain, drive, left, right, fit, tp)
            if gain * tp <= ceiling:
                break
        if best is None:
            drive = DRIVES[0]
            norm = math.tanh(drive)
            left = [math.tanh(drive * x / peak) / norm * f for x, f in zip(self.left, fade)]
            right = [math.tanh(drive * x / peak) / norm * f for x, f in zip(self.right, fade)]
            tp = max(true_peak(left), true_peak(right))
            best = (0, drive, left, right, ceiling / tp, tp)
        _, drive, left, right, gain, tp = best

        self._out = ([x * gain for x in left], [x * gain for x in right])
        lufs = integrated_lufs(*self._out)
        if lufs < target_lufs - 0.5:
            print(
                f"warning: {lufs:.1f} LUFS, short of {target_lufs}: the mix is too sparse to get louder "
                "without clipping. Add sustained sound (a pad, longer tails) or accept it quieter."
            )
        return {"lufs": lufs, "peak_db": 20 * math.log10(gain * tp), "drive": drive}

    def write(self, path):
        """Write 16-bit stereo WAV; masters with defaults first if master() wasn't called."""
        if self._out is None:
            self.master()
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        left, right = self._out
        with wave.open(path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            frames = bytearray()
            for a, b in zip(left, right):
                frames += struct.pack("<hh", int(a * 32767), int(b * 32767))
            wf.writeframes(bytes(frames))
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_MIX_PY_D400D93EAF

# code-animation-video/scripts/sfx_engine/synth.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/synth.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/scripts/sfx_engine/synth.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_SYNTH_PY_931E0F7846'
# Copied unchanged from whaleyxbt/claude-motion `sfx/synth.py` at commit 6f80380
# (MIT License, Copyright (c) 2026 whaleyxbt; full text in LICENSE beside this file).
# code-animation-video drives it through scripts/sfx_synth.py.
"""Sound generators.

Every generator returns mono samples (a list of floats, roughly -1..1) at SR.
The first line of each docstring says what it's for; `python3 -m sfx --list`
prints them. To add a sound, write a function here in the same shape.
Use the module-level `random` for noise so renders stay reproducible.
"""

import bisect
import math
import random

SR = 48000


def bandnoise(n, fc_at, q=0.8):
    """Building block: white noise through a band-pass, fc_at(k) is the cutoff in Hz at sample k."""
    low = band = 0.0
    out = []
    for k in range(n):
        f = 2 * math.sin(math.pi * min(fc_at(k), SR / 6) / SR)
        x = random.uniform(-1, 1)
        low += f * band
        high = x - low - q * band
        band += f * high
        out.append(band)
    return out


def click(freq=1800, dur=0.05):
    """UI click: a control snapping to a step, a toggle, a tick. Higher freq sounds smaller."""
    n = int(dur * SR)
    out = []
    for k in range(n):
        tt = k / SR
        s = math.sin(2 * math.pi * freq * tt) * math.exp(-tt / 0.012)
        s += random.uniform(-1, 1) * math.exp(-tt / 0.0015) * 0.6
        out.append(s)
    return out


def key():
    """One keystroke; every call is slightly different. For typing use Mix.typing()."""
    n = int(0.018 * SR)
    fc = random.uniform(2400, 4200)
    noise = bandnoise(n, lambda k: fc, q=0.5)
    thock = random.uniform(160, 220)
    return [
        noise[k] * math.exp(-k / (0.0025 * SR)) * 2.2
        + math.sin(2 * math.pi * thock * k / SR) * math.exp(-k / (0.006 * SR)) * 0.5
        for k in range(n)
    ]


def blip(freq, dur=0.35, tau=0.12):
    """Soft tonal blip: a word or element landing, one note of a sequence. Keep freq in key."""
    n = int(dur * SR)
    out = []
    ph = 0.0
    for k in range(n):
        tt = k / SR
        ph += 2 * math.pi * freq / SR
        a = min(1, tt / 0.003) * math.exp(-tt / tau)
        out.append(a * (math.sin(ph) + 0.25 * math.sin(2 * ph) + 0.08 * math.sin(3 * ph)))
    return out


def pop(f0, f1, dur=0.16):
    """Pitched pop: a badge, chip or callout popping in. Sweeps f0 to f1; raise f0 across a sequence."""
    n = int(dur * SR)
    out = []
    ph = 0.0
    for k in range(n):
        tt = k / SR
        f = f0 * (f1 / f0) ** min(1, tt / 0.06)
        ph += 2 * math.pi * f / SR
        a = min(1, tt / 0.002) * math.exp(-tt / 0.045)
        out.append(a * math.sin(ph))
    return out


def chime(freqs, dur=1.8, tau=0.7):
    """Bell chord: success, arrival, a payoff. Pass freqs from the video's key."""
    n = int(dur * SR)
    out = [0.0] * n
    for j, f in enumerate(freqs):
        ph1 = ph2 = 0.0
        g = 1.0 / (1 + j * 0.35)
        for k in range(n):
            tt = k / SR
            ph1 += 2 * math.pi * f / SR
            ph2 += 2 * math.pi * f * 2.76 / SR
            a = min(1, tt / 0.004) * math.exp(-tt / tau)
            out[k] += g * a * (math.sin(ph1) + 0.18 * math.sin(ph2) * math.exp(-tt / 0.15))
    return out


def whoosh(dur, f0, f1, peak=0.6, q=0.9):
    """Air whoosh: movement, reveals, transitions. f0 to f1 sets direction, peak (0..1) where it's loudest."""
    n = int(dur * SR)
    p = math.log(0.5) / math.log(peak)
    noise = bandnoise(n, lambda k: f0 * (f1 / f0) ** (k / n), q=q)
    return [noise[k] * math.sin(math.pi * (k / n) ** p) ** 2 * 1.6 for k in range(n)]


def riser(dur, f0=260, f1=5200):
    """Build-up into a payoff. End it exactly on the hit; one big riser per video."""
    n = int(dur * SR)
    noise = bandnoise(n, lambda k: f0 * (f1 / f0) ** (k / n), q=0.6)
    out = []
    ph = 0.0
    for k in range(n):
        x = k / n
        ph += 2 * math.pi * (180 * (4.0 ** x)) / SR
        tail = min(1, (n - k) / (0.02 * SR))
        out.append((noise[k] * 1.3 + 0.35 * math.sin(ph)) * x ** 2.2 * tail)
    return out


def impact(dur=1.2):
    """Low impact for the hero moment. One per video."""
    n = int(dur * SR)
    out = []
    ph = 0.0
    lp = 0.0
    for k in range(n):
        tt = k / SR
        f = 38 + 60 * math.exp(-tt / 0.07)
        ph += 2 * math.pi * f / SR
        lp += 0.08 * (random.uniform(-1, 1) - lp)
        s = math.sin(ph) * math.exp(-tt / 0.38)
        s += lp * math.exp(-tt / 0.05) * 3.0
        out.append(math.tanh(1.6 * s))
    return out


def scratch(dur):
    """Pencil on paper: a sketch or line drawing itself on."""
    n = int(dur * SR)
    noise = bandnoise(n, lambda k: 3800 + 1400 * math.sin(k / SR * 23), q=0.35)
    out = []
    for k in range(n):
        tt = k / SR
        stroke = max(0.0, math.sin(tt * 2 * math.pi * 7.5)) ** 3
        env = math.sin(math.pi * k / n)
        out.append(noise[k] * stroke * env * 1.4)
    return out


def envelope(points):
    """Helper: piecewise-linear gain curve from [(t, value), ...], for pad volume and ducking."""
    pts = sorted(points)
    ts = [p[0] for p in pts]

    def at(t):
        i = bisect.bisect_right(ts, t)
        if i == 0:
            return pts[0][1]
        if i == len(pts):
            return pts[-1][1]
        (t0, v0), (t1, v1) = pts[i - 1], pts[i]
        return v0 + (v1 - v0) * (t - t0) / (t1 - t0)

    return at


def pad(duration, chords, volume=None, detune=0.6, tremolo=0.23, xfade=0.35):
    """Music bed under everything; returns (left, right) for Mix.put_stereo. chords = [(start_s, [freqs]), ...]."""
    n = int(duration * SR)
    left = [0.0] * n
    right = [0.0] * n
    for ci, (t0, freqs) in enumerate(chords):
        t_next = chords[ci + 1][0] if ci + 1 < len(chords) else None
        i0 = int(t0 * SR)
        i1 = n if t_next is None else min(n, int((t_next + xfade) * SR))
        phl = [0.0] * len(freqs)
        phr = [0.0] * len(freqs)
        for i in range(i0, i1):
            t = i / SR
            w = 1.0 if ci == 0 else min(1.0, (t - t0) / xfade)
            if t_next is not None and t > t_next:
                w *= max(0.0, 1 - (t - t_next) / xfade)
            v = w * (volume(t) if volume else 1.0) * (0.85 + 0.15 * math.sin(2 * math.pi * tremolo * t))
            sl = sr = 0.0
            for j, f in enumerate(freqs):
                phl[j] += 2 * math.pi * (f - detune) / SR
                phr[j] += 2 * math.pi * (f + detune) / SR
                g = 1 / (1 + j * 0.5)
                sl += g * math.sin(phl[j])
                sr += g * math.sin(phr[j])
            left[i] += sl * v
            right[i] += sr * v
    return left, right
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_SCRIPTS_SFX_ENGINE_SYNTH_PY_931E0F7846

# code-animation-video/tests/test_ai_video.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_ai_video.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_ai_video.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_AI_VIDEO_PY_6731910931'
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ai_video.py"
_spec = importlib.util.spec_from_file_location("ai_video", SCRIPT)
ai_video = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ai_video)


class FakeServer:
    def __init__(self):
        self.terminated = False

    def terminate(self):
        self.terminated = True

    def wait(self, timeout=None):
        return 0

    def kill(self):
        self.terminated = True


class H3LocalRunnerTests(unittest.TestCase):
    """--runner h3local maps each spec onto media-asset-kit's h3_local.py; no real render here."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = self.tmp / "film"
        self.specs_dir = self.project / "assets" / "videos" / "gen" / "specs"
        self.specs_dir.mkdir(parents=True)
        (self.project / "assets" / "images" / "gen").mkdir(parents=True)
        (self.project / "assets" / "images" / "gen" / "first.png").write_bytes(b"png")
        self.home = self.tmp / "kit"
        self.server = FakeServer()
        self.up = False
        self.fake = types.SimpleNamespace(
            default_home=lambda: self.home, DMAD_LORA="dmad.safetensors", PORT=8189,
            server_up=lambda: self.up, start_server=mock.Mock(return_value=self.server))
        patcher = mock.patch.object(ai_video, "load_h3_local", return_value=self.fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def install(self):
        (self.home / "h3" / "venv" / "bin").mkdir(parents=True)
        (self.home / "h3" / "venv" / "bin" / "python").write_text("")
        loras = self.home / "h3" / "ComfyUI" / "models" / "loras"
        loras.mkdir(parents=True)
        (loras / "dmad.safetensors").write_text("")

    def write_spec(self, name, **extra):
        spec = {"duration": 3, "size": [672, 384], "seed": 7, "first_frame": "../../../images/gen/first.png",
                "subjects": [{"key": "ball", "desc": "a plain red ball, no text"}],
                "shots": [{"camera": "Static shot.", "action": "The ball rolls to the right.", "at": None}]}
        spec.update(extra)
        for k in [k for k, v in extra.items() if v is None]:
            del spec[k]
        (self.specs_dir / f"{name}.json").write_text(json.dumps(spec), encoding="utf-8")
        return spec

    def run_runner(self, yes):
        calls = []

        def fake_run(cmd, **kw):
            calls.append(cmd)
            out = Path(cmd[cmd.index("--out") + 1])
            (out / "clip.mp4").write_bytes(b"mp4")
            return types.SimpleNamespace(returncode=0)

        buf = io.StringIO()
        with mock.patch.object(ai_video.subprocess, "run", side_effect=fake_run), contextlib.redirect_stdout(buf):
            code = ai_video.cmd_run(self.project, None, "h3local", yes)
        return code, calls, buf.getvalue()

    def test_argument_mapping(self):
        self.write_spec("v-a", duration=3.5, size=[672, 384], seed=2026, full14=True)
        sp = self.specs_dir / "v-a.json"
        spec = json.loads(sp.read_text(encoding="utf-8"))
        out = self.project / "assets" / "videos" / "gen" / "v-a"
        cmd = ai_video.h3_local_cmd(sp, spec, out)
        self.assertEqual(cmd[:2], [sys.executable, str(ai_video.H3_LOCAL)])
        args = cmd[2:]

        def val(flag, n=1):
            i = args.index(flag)
            return args[i + 1:i + 1 + n]

        self.assertEqual(val("--secs"), ["3.5"])
        self.assertEqual(val("--size", 2), ["672", "384"])
        self.assertEqual(val("--seed"), ["2026"])
        self.assertEqual(val("--first-frame"), [str((self.project / "assets/images/gen/first.png").resolve())])
        self.assertEqual(val("--prompt-file"), [str(out / "prompt.txt")])
        self.assertEqual(val("--out"), [str(out)])
        self.assertIn("--full14", args)
        self.assertIn("--keep-server", args)

    def test_default_size_and_no_seed(self):
        self.write_spec("v-b", size=None, seed=None)
        sp = self.specs_dir / "v-b.json"
        cmd = ai_video.h3_local_cmd(sp, json.loads(sp.read_text(encoding="utf-8")), self.tmp)
        self.assertEqual(cmd[cmd.index("--size") + 1:cmd.index("--size") + 3], ["1344", "768"])
        self.assertNotIn("--seed", cmd)
        self.assertNotIn("--full14", cmd)

    def test_run_with_yes_generates_each_clip_and_stops_server(self):
        self.install()
        self.write_spec("v-a")
        self.write_spec("v-b", duration=4)
        code, calls, out = self.run_runner(yes=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(calls), 2)
        self.fake.start_server.assert_called_once_with(self.home / "h3")
        self.assertTrue(self.server.terminated, "ComfyUI started by the run must be stopped")
        self.assertIn("ComfyUI stopped", out)
        for name in ("v-a", "v-b"):
            self.assertTrue((self.project / "assets/videos/gen" / name / "prompt.txt").exists())

    def test_server_already_running_is_reused_and_left_up(self):
        self.install()
        self.up = True
        self.write_spec("v-a")
        code, calls, out = self.run_runner(yes=True)
        self.assertEqual(code, 0, out)
        self.fake.start_server.assert_not_called()
        self.assertFalse(self.server.terminated)
        self.assertIn("leaving it running", out)

    def test_without_yes_only_estimates(self):
        self.install()
        self.write_spec("v-a", duration=3, size=[672, 384])
        self.write_spec("v-full", duration=3, size=[1344, 768])
        code, calls, out = self.run_runner(yes=False)
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])
        self.fake.start_server.assert_not_called()
        self.assertIn("v-a: 3 s 672x384 DMAD 4 steps, about 4 min", out)
        self.assertIn("v-full: 3 s 1344x768 DMAD 4 steps, about 14 min", out)
        self.assertIn("rerun with --yes", out)

    def test_long_clip_warns(self):
        self.install()
        self.write_spec("v-long", duration=14)
        _, _, out = self.run_runner(yes=False)
        self.assertIn("works best at 4-12 s", out)

    def test_missing_first_frame_stops(self):
        self.install()
        self.write_spec("v-a", first_frame=None)
        with self.assertRaises(SystemExit) as cm:
            self.run_runner(yes=True)
        self.assertIn("has no first_frame", str(cm.exception.code))
        self.fake.start_server.assert_not_called()

    def test_first_frame_not_made_stops_only_with_yes(self):
        self.install()
        self.write_spec("v-a", first_frame="../../../images/gen/later.png")
        _, calls, out = self.run_runner(yes=False)
        self.assertIn("first frame not made yet", out)
        self.assertEqual(calls, [])
        with self.assertRaises(SystemExit) as cm:
            self.run_runner(yes=True)
        self.assertIn("first frame not found", str(cm.exception.code))

    def test_not_installed_stops(self):
        self.write_spec("v-a")
        with self.assertRaises(SystemExit) as cm:
            self.run_runner(yes=True)
        self.assertIn("media_kit.py install h3local", str(cm.exception.code))

    def test_size_not_multiple_of_32_stops(self):
        self.install()
        self.write_spec("v-a", size=[560, 315])
        with self.assertRaises(SystemExit) as cm:
            self.run_runner(yes=True)
        self.assertIn("multiples of 32", str(cm.exception.code))

    def test_failed_clip_returns_1_and_still_stops_server(self):
        self.install()
        self.write_spec("v-a")
        buf = io.StringIO()
        with mock.patch.object(ai_video.subprocess, "run", return_value=types.SimpleNamespace(returncode=1)), \
                contextlib.redirect_stdout(buf):
            code = ai_video.cmd_run(self.project, None, "h3local", True)
        self.assertEqual(code, 1)
        self.assertIn("[fail]", buf.getvalue())
        self.assertTrue(self.server.terminated)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_AI_VIDEO_PY_6731910931

# code-animation-video/tests/test_apply_shots.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_apply_shots.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_apply_shots.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_APPLY_SHOTS_PY_1DF6BF4C17'
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]

BOARD = """---
format: 1920x1080
---

## Frame 1 — Hook

- duration: 4.75s
- transition_in: cut
- src: compositions/frames/01-hook.html
- blueprint: kinetic-type-beats (Adapt)

Narrative.
"""

META = {"voices": [{"frame": 1, "duration_s": 4.75, "words": [
    {"text": "天空為什麼是藍色的？", "start": 0.1, "end": 1.6},
    {"text": "陽光混著顏色", "start": 1.9, "end": 4.0}]}]}


class ApplyShotsTests(unittest.TestCase):
    def run_shots(self, shots):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "STORYBOARD.md").write_text(BOARD, encoding="utf-8")
            (p / "audio_meta.json").write_text(json.dumps(META, ensure_ascii=False), encoding="utf-8")
            (p / "shots.json").write_text(json.dumps(shots, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SKILL / "scripts" / "apply_shots.py"), "--project", str(p)],
                               capture_output=True, text=True)
            return r, (p / "STORYBOARD.md").read_text(encoding="utf-8")

    def test_writes_device_motion_and_scene_windows(self):
        r, board = self.run_shots({"1": {"device": "one diagram that grows", "motion": "path draw-on",
                                         "reads": "the question lands (0.1-1.9s)", "note": "math",
                                         "scenes": [[0, "title reveals"], [1, "rays draw on"]]}})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- device: one diagram that grows", board)
        self.assertIn("- motion: path draw-on", board)
        self.assertIn("- reads: the question lands (0.1-1.9s)", board)
        self.assertNotIn("- blueprint:", board)  # replaced: the new spec has none
        self.assertIn("Shot note: math", board)
        self.assertIn("Scene 1 (0.0–1.9s) [VO: 「天空為什麼是藍色的？」]: title reveals", board)
        self.assertIn("Scene 2 (1.9–4.8s) [VO: 「陽光混著顏色」]: rays draw on", board)

    def test_old_blueprint_and_rules_are_kept_as_plain_notes(self):
        r, board = self.run_shots({"1": {"blueprint": "compose", "rules": "svg-path-draw",
                                         "scenes": [[0, "title reveals"]]}})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- blueprint: compose", board)
        self.assertIn("- rules: svg-path-draw", board)
        self.assertEqual(board.count("- blueprint:"), 1)

    def test_rerun_replaces_the_previous_sequence(self):
        shots = {"1": {"device": "the worked example", "scenes": [[0, "a"], [1, "b"]]}}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "STORYBOARD.md").write_text(BOARD, encoding="utf-8")
            (p / "audio_meta.json").write_text(json.dumps(META, ensure_ascii=False), encoding="utf-8")
            (p / "shots.json").write_text(json.dumps(shots, ensure_ascii=False), encoding="utf-8")
            for _ in range(2):
                subprocess.run([sys.executable, str(SKILL / "scripts" / "apply_shots.py"), "--project", str(p)], check=True,
                               capture_output=True)
            board = (p / "STORYBOARD.md").read_text(encoding="utf-8")
        self.assertEqual(board.count("Scene 1 ("), 1)
        self.assertEqual(board.count("- device:"), 1)


class ReviewFixTests(unittest.TestCase):
    """Bugs from the 2026-11-29 review; each test failed on the code before the fix."""

    SPEC = {"1": {"device": "the worked example", "motion": "count-up", "scenes": [[0, "title"], [1, "rays"]]}}

    def run_board(self, board, shots=None, optimize=False):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "STORYBOARD.md").write_text(board, encoding="utf-8")
            (p / "audio_meta.json").write_text(json.dumps(META, ensure_ascii=False), encoding="utf-8")
            (p / "shots.json").write_text(json.dumps(shots or self.SPEC, ensure_ascii=False), encoding="utf-8")
            cmd = [sys.executable] + (["-O"] if optimize else []) + [str(SKILL / "scripts" / "apply_shots.py"), "--project", str(p)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            return r, (p / "STORYBOARD.md").read_text(encoding="utf-8")

    def test_section_ends_before_a_notes_heading(self):  # A9
        board = BOARD + "\n## Notes\n\nfree notes stay here.\n"
        r, out = self.run_board(board)
        self.assertEqual(r.returncode, 0, r.stderr)
        notes = out.split("## Notes", 1)[1]
        self.assertEqual(notes.strip(), "free notes stay here.")
        self.assertLess(out.index("- device:"), out.index("## Notes"))
        self.assertLess(out.index("Scene 2 ("), out.index("## Notes"))

    def test_handwritten_reads_and_sound_are_kept(self):  # B10
        board = BOARD.replace("- blueprint: kinetic-type-beats (Adapt)",
                              "- reads: the question lands (0.1-1.9s)\n- sound: soft tick on the title")
        r, out = self.run_board(board)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- reads: the question lands (0.1-1.9s)", out)
        self.assertIn("- sound: soft tick on the title", out)
        r2, out2 = self.run_board(board, {"1": dict(self.SPEC["1"], reads="from shots.json")})
        self.assertIn("- reads: from shots.json", out2)
        self.assertEqual(out2.count("- reads:"), 1)

    def test_other_heading_spellings(self):  # B11
        for heading in ("## Frame 1: Hook", "## Frame 1 - Hook", "## Scene 1 — Hook", "### Frame 1 — Hook"):
            r, out = self.run_board(BOARD.replace("## Frame 1 — Hook", heading))
            self.assertEqual(r.returncode, 0, (heading, r.stderr))
            self.assertIn("- device: the worked example", out)

    def test_frame_without_metadata_lines(self):  # B11
        board = "## Frame 1 — Hook\n\nOnly a narrative.\n"
        r, out = self.run_board(board)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- device: the worked example", out)
        self.assertIn("Only a narrative.", out)

    def test_errors_are_explicit_even_with_python_O(self):  # B11
        r, _ = self.run_board(BOARD, {"2": self.SPEC["1"]}, optimize=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("STOP: shots.json frame 2: STORYBOARD.md has no `## Frame 2` section", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        r2, _ = self.run_board(BOARD, {"1": {"scenes": [[0, "a"], [5, "b"]]}}, optimize=True)
        self.assertEqual(r2.returncode, 1)
        self.assertIn("clause numbers 0–1", r2.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_APPLY_SHOTS_PY_1DF6BF4C17

# code-animation-video/tests/test_audio_probe.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_audio_probe.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_audio_probe.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_AUDIO_PROBE_PY_3496D4977D'
import math
import random
import subprocess
import sys
import tempfile
import unittest
import wave
from array import array
from pathlib import Path
import shutil
import struct

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import audio_probe  # noqa: E402

RATE = audio_probe.ANALYSIS_RATE


def drum_loop(rate=RATE, bpm=120, first=0.25, bars=16, quiet_bars=8):
    """Kick on beat 1 of every bar, a hat on every beat; the second half is louder (the drop)."""
    period = 60 / bpm
    out = [0.0] * int((first + bars * 4 * period + 1.0) * rate)
    rng = random.Random(3)
    for b in range(bars * 4):
        i0 = int((first + b * period) * rate)
        amp = 0.15 if b < quiet_bars * 4 else 0.8
        for k in range(int(0.35 * rate)):
            x = k / rate
            if b % 4 == 0 and i0 + k < len(out):
                out[i0 + k] += amp * math.sin(2 * math.pi * (50 + 80 * math.exp(-x / 0.03)) * x) * math.exp(-x / 0.12)
            if k < 0.08 * rate and i0 + k < len(out):
                out[i0 + k] += amp * 0.35 * rng.uniform(-1, 1) * math.exp(-x / 0.02)
    peak = max(map(abs, out))
    return array("h", (int(v / peak * 0.9 * 32767) for v in out)), first + quiet_bars * 4 * period


def pattern_loop(hits, levels=None, bpm=120, first=0.25, bars=16, quiet_bars=8):
    """`hits(beat_in_bar) -> (kick, snare)`, a hat on every beat; true downbeats 0.25, 2.25, ...

    `levels(bar) -> amplitude` overrides the default quiet first half / loud second half (drop at
    bar `quiet_bars`, 16.25 s by default). The shape of the reviewer's repro (2026-11-29).
    """
    period = 60 / bpm
    out = [0.0] * int((first + bars * 4 * period + 1.0) * RATE)
    rng = random.Random(3)
    level = levels or (lambda bar: 0.15 if bar < quiet_bars else 0.8)
    for b in range(bars * 4):
        i0 = int((first + b * period) * RATE)
        amp = level(b // 4)
        kick, snare = hits(b % 4)
        for k in range(int(0.35 * RATE)):
            if i0 + k >= len(out):
                break
            x = k / RATE
            if kick:
                out[i0 + k] += amp * kick * math.sin(2 * math.pi * (50 + 80 * math.exp(-x / 0.03)) * x) * math.exp(-x / 0.12)
            if snare and k < 0.15 * RATE:
                out[i0 + k] += amp * 0.6 * rng.uniform(-1, 1) * math.exp(-x / 0.04)
            if k < 0.08 * RATE:
                out[i0 + k] += amp * 0.35 * rng.uniform(-1, 1) * math.exp(-x / 0.02)
    peak = max(map(abs, out))
    return array("h", (int(v / peak * 0.9 * 32767) for v in out)), first + quiet_bars * 4 * period


POP = lambda p: (1.0 if p in (0, 2) else 0.0, p in (1, 3))  # kick on 1 and 3, snare on 2 and 4
FOUR_ON_FLOOR = lambda p: (1.0, False)  # the same kick on every beat (EDM)


class DownbeatPhaseTests(unittest.TestCase):
    """Bar phase from kick, backbeat and energy step-ups, with an honest confidence (review 2026-11-29)."""

    def probe(self, hits, **kw):
        samples, drop = pattern_loop(hits, **kw)
        return audio_probe.tempo_and_beats(samples, len(samples) / RATE), drop

    def assert_bars_from(self, tempo, first=0.25):
        downs = tempo["downbeat_times"]
        self.assertGreaterEqual(len(downs), 15)
        for i, t in enumerate(downs[:16]):
            self.assertAlmostEqual(t, first + 2 * i, delta=0.05, msg=downs[:6])

    def test_pop_kick_1_3_snare_2_4_is_not_half_a_bar_late(self):
        tempo, drop = self.probe(POP)
        self.assert_bars_from(tempo)
        self.assertAlmostEqual(tempo["drop_s"], 16.25, delta=0.05)
        self.assertAlmostEqual(drop, 16.25)
        # kick and snare repeat every half bar; only the one step-up (the drop) picks beat 1
        self.assertEqual(tempo["downbeat_confidence"], "medium")
        self.assertIn("WARNING", tempo["note"])

    def test_four_on_the_floor_with_a_drop_is_not_half_a_bar_late(self):
        tempo, _ = self.probe(FOUR_ON_FLOOR)
        self.assert_bars_from(tempo)
        self.assertAlmostEqual(tempo["drop_s"], 16.25, delta=0.05)
        self.assertEqual(tempo["downbeat_confidence"], "medium")

    def test_same_kick_every_beat_and_no_other_cue_reports_low_confidence(self):
        for hits in (FOUR_ON_FLOOR, POP):  # flat level: nothing tells beat 1 from beat 3 (or any beat)
            tempo, _ = self.probe(hits, quiet_bars=0)
            self.assertEqual(tempo["downbeat_confidence"], "low", tempo["downbeat_cue"])
            self.assertIsNone(tempo["drop_s"])
            self.assertTrue(tempo["note"].startswith("WARNING: downbeat_confidence is low"), tempo["note"])

    def test_kick_on_beat_one_is_high_confidence(self):
        for hits in ((lambda p: (1.0 if p == 0 else 0.0, False)), (lambda p: (1.0 if p == 0 else 0.0, p in (1, 3)))):
            tempo, _ = self.probe(hits, quiet_bars=0)
            self.assert_bars_from(tempo)
            self.assertEqual(tempo["downbeat_confidence"], "high")
            self.assertFalse(tempo["note"].startswith("WARNING"))

    def test_two_section_step_ups_on_the_same_beat_are_high_confidence(self):
        tempo, _ = self.probe(POP, levels=lambda bar: 0.1 if bar < 4 else 0.3 if bar < 8 else 0.9)
        self.assert_bars_from(tempo)
        self.assertEqual(tempo["downbeat_confidence"], "high", tempo["downbeat_cue"])

    def test_phase_score_is_a_mean_so_an_extra_beat_does_not_win(self):
        beats = list(range(0, 900, 100))  # 9 beats; the real downbeats are beats 3 and 7
        low = [0.0] * 1000
        for i, b in enumerate(beats):
            low[b] = 1.0 if i % 4 == 3 else 0.7
        result = audio_probe.downbeats_and_drop(beats, low, [1.0] * 1000)
        self.assertEqual(result["downbeats"], [300, 700])
        self.assertEqual(result["downbeat_confidence"], "high")

    def test_flat_grid_with_no_cue_is_low(self):
        beats = list(range(0, 1600, 100))
        result = audio_probe.downbeats_and_drop(beats, [1.0] * 1700, [1.0] * 1700, [1.0] * 1700)
        self.assertEqual(result["downbeat_confidence"], "low")


class DownbeatDropTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples, cls.drop = drum_loop()
        cls.tempo = audio_probe.tempo_and_beats(cls.samples, len(cls.samples) / RATE)

    def test_tempo_and_downbeats_land_on_the_kicks(self):
        self.assertAlmostEqual(self.tempo["tempo_bpm_estimate"], 120, delta=2)
        downs = self.tempo["downbeat_times"]
        self.assertGreaterEqual(len(downs), 15)
        for i, t in enumerate(downs[:16]):
            self.assertAlmostEqual(t, 0.25 + 2 * i, delta=0.05)

    def test_drop_is_the_bar_where_energy_jumps(self):
        self.assertEqual(self.tempo["downbeat_confidence"], "high")
        self.assertIsNotNone(self.tempo["drop_s"])
        self.assertAlmostEqual(self.tempo["drop_s"], self.drop, delta=0.05)
        self.assertGreater(self.tempo["drop_jump"], audio_probe.DROP_MIN_JUMP)

    def test_flat_track_has_no_drop(self):
        samples, _ = drum_loop(quiet_bars=0)
        tempo = audio_probe.tempo_and_beats(samples, len(samples) / RATE)
        self.assertIsNone(tempo["drop_s"])
        self.assertTrue(tempo["downbeat_times"])

    def test_short_grid_gives_no_bars(self):
        result = audio_probe.downbeats_and_drop([0, 50, 100], [0.0] * 200, [1.0] * 200)
        self.assertEqual((result["downbeats"], result["drop"]), ([], None))

    def test_beats_csv_feeds_check_render(self):
        tempo = {"beat_times": [0.5, 1.0], "downbeat_times": [0.25, 2.25], "drop_s": 16.25}
        self.assertEqual(audio_probe.beats_csv(tempo, "downbeats+drop"), "0.25,2.25,16.25")
        self.assertEqual(audio_probe.beats_csv(tempo, "drop"), "16.25")
        self.assertEqual(audio_probe.beats_csv(dict(tempo, drop_s=None), "drop"), "")
        self.assertEqual(audio_probe.beats_csv(tempo, "beats"), "0.5,1")
        times = [float(t) for t in audio_probe.beats_csv(tempo, "downbeats+drop").split(",") if t.strip()]
        self.assertEqual(times, [0.25, 2.25, 16.25])  # the way check_render.py parses --beats

    def test_lowpass_keeps_bass_and_cuts_treble(self):
        def tone(freq):
            return [math.sin(2 * math.pi * freq * k / RATE) * 10000 for k in range(RATE)]
        def level(x):
            return max(map(abs, x[RATE // 2:]))
        self.assertGreater(level(audio_probe.lowpass(tone(60))), 7000)
        self.assertLess(level(audio_probe.lowpass(tone(3000))), 300)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class CommandLineTests(unittest.TestCase):
    def test_print_beats_outputs_only_times(self):
        samples, drop = drum_loop(rate=16000)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "loop.wav"
            with wave.open(str(path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(16000)
                wf.writeframes(b"".join(struct.pack("<h", v) for v in samples))
            done = subprocess.run([sys.executable, str(SCRIPTS / "audio_probe.py"), str(path), "--print-beats", "drop"],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertAlmostEqual(float(done.stdout.strip()), drop, delta=0.05)
            refused = subprocess.run([sys.executable, str(SCRIPTS / "audio_probe.py"), str(path), "--print-beats",
                                      "drop", "--no-tempo"], capture_output=True, text=True)
            self.assertNotEqual(refused.returncode, 0)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_AUDIO_PROBE_PY_3496D4977D

# code-animation-video/tests/test_check_render.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_check_render.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_check_render.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_CHECK_RENDER_PY_20E2C0886E'
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import check_render  # noqa: E402


class WaveFilterTests(unittest.TestCase):
    def test_marks_become_coral_lines_inside_the_strip(self):
        f = check_render.wave_filter([0.0, 1.0, 1.0, 2.0, 5.0, -1.0], 2.0, width=200, height=40)
        self.assertEqual(f.count("0xD97757"), 3)  # duplicate merged, 5 s and -1 s dropped
        self.assertIn("drawbox=x=0:", f)
        self.assertIn("drawbox=x=100:", f)
        self.assertIn("drawbox=x=198:", f)  # the end mark stays visible inside the strip
        self.assertIn("drawbox=x=100:y=0:w=1:", f)  # 1 s grid line at the middle of a 2 s strip

    def test_no_marks_still_draws_waveform_and_grid(self):
        f = check_render.wave_filter([], 3.0)
        self.assertNotIn("0xD97757", f)
        self.assertEqual(f.count("color=white@0.12"), 2)  # grid at 1 s and 2 s
        self.assertIn("showwavespic", f)

    def test_short_soundtrack_is_padded_and_trimmed_to_the_picture(self):
        # 2026-11-29 review: showwavespic stretched a 2 s track over a 4 s picture's width.
        f = check_render.wave_filter([1.0], 4.0)
        self.assertIn("apad,atrim=end=4.000000,showwavespic", f)

    def test_grid_lines_do_not_drift_on_long_films(self):
        # drawgrid truncated 1800/47 = 38.297 to 38 px: line 46 sat 14 px left of 46 s.
        xs, grid, step = check_render.wave_layout([46.0], 47.0)
        self.assertEqual(step, 1)
        self.assertEqual(len(grid), 46)
        self.assertEqual(grid[-1], round(46 / 47 * 1800))  # 1762
        self.assertEqual(xs, [grid[-1]])                   # a mark at 46 s sits on the 46 s line
        f = check_render.wave_filter([], 47.0)
        self.assertNotIn("drawgrid", f)
        self.assertIn("drawbox=x=1762:y=0:w=1:", f)

    def test_grid_thins_out_when_a_second_is_narrow(self):
        self.assertEqual(check_render.wave_layout([], 300.0)[2], 1)    # 6 px a second
        _, grid, step = check_render.wave_layout([], 600.0)            # 3 px a second
        self.assertEqual(step, 5)
        self.assertEqual(grid[:2], [15, 30])
        self.assertEqual(check_render.wave_layout([], 2000.0)[2], 10)  # 0.9 px a second

    def test_mark_count_is_lines_drawn(self):
        # 1.0 and 1.005 s round to one column of a 47 s strip; 1.0 and 1.0004 used to count apart.
        xs, _, _ = check_render.wave_layout([1.0, 1.0004, 1.005, 2.0, 60.0], 47.0)
        self.assertEqual(len(xs), 2)
        f = check_render.wave_filter([1.0, 1.0004, 1.005, 2.0, 60.0], 47.0)
        self.assertEqual(f.count("0xD97757"), 2)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class WaveformRunTests(unittest.TestCase):
    def test_waveform_written_with_marks(self):
        with tempfile.TemporaryDirectory() as d:
            video = Path(d) / "t.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=2",
                            "-f", "lavfi", "-i", "sine=f=440:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-shortest", str(video)], check=True)
            out = Path(d) / "checks"
            r = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_render.py"), str(video),
                                "--width", "320", "--height", "180", "--transitions", "1.0",
                                "--beats", "0.5,1.5", "--out-dir", str(out)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            report = json.loads((out / "render_check.json").read_text(encoding="utf-8"))
            self.assertEqual(report["waveform"], "waveform.png")
            self.assertEqual(report["waveform_marks"], 3)
            self.assertTrue((out / "waveform.png").stat().st_size > 0)
            self.assertIn("waveform waveform.png (3 coral marks", r.stdout)

    def test_short_soundtrack_peak_meets_its_line(self):
        """4 s picture, 2 s soundtrack with a click at 1.0 s, --transitions 1.0: same column."""
        with tempfile.TemporaryDirectory() as d:
            video = Path(d) / "short_audio.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=4",
                            "-f", "lavfi", "-i",
                            "aevalsrc='if(between(t,1.0,1.02),0.9*sin(2*PI*1000*t),0)':s=48000:d=2",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(video)], check=True)
            out = Path(d) / "checks"
            r = subprocess.run([sys.executable, str(SKILL / "scripts" / "check_render.py"), str(video),
                                "--width", "320", "--height", "180", "--transitions", "1.0",
                                "--beats", "1.0004", "--out-dir", str(out)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            report = json.loads((out / "render_check.json").read_text(encoding="utf-8"))
            self.assertEqual(report["waveform_marks"], 1)  # 1.0 and 1.0004 s share a column
            w, h = check_render.WAVE_W, check_render.WAVE_H
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out / "waveform.png"), "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            self.assertEqual(len(raw), w * h * 3)

            def px(x, y):
                i = (y * w + x) * 3
                return raw[i], raw[i + 1], raw[i + 2]

            coral = [x for x in range(w) if all(abs(a - b) < 40 for a, b in zip(px(x, 5), (0xD9, 0x77, 0x57)))]
            self.assertTrue(coral, "no coral line found")
            grey = [sum(1 for y in range(h) if px(x, y)[0] > 0x60 and abs(px(x, y)[0] - px(x, y)[2]) < 30)
                    for x in range(w)]
            peak = max(range(w), key=grey.__getitem__)
            expected = round(1.0 / 4.0 * w)  # 450; before the fix the click was drawn near 900
            self.assertLessEqual(abs(coral[0] - expected), 1, coral)
            self.assertLessEqual(abs(peak - coral[0]), 12, (peak, coral))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_CHECK_RENDER_PY_20E2C0886E

# code-animation-video/tests/test_explainer_build.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_explainer_build.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_explainer_build.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_EXPLAINER_BUILD_PY_8FD559417A'
import argparse
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import explainer_build as eb  # noqa: E402
import preview_frames  # noqa: E402

STORYBOARD = """---
format: 1920x1080
duration: 12s
message: "test"
---

## Video direction

Dark ground, one accent.

## Frame 1 — Hook

- duration: 5s
- transition_in: cut
- status: animated
- src: compositions/frames/01-hook.html

Narrative one.

Scene 1 (0.0–2.0s) [VO: 「天空」]: something

## Frame 2 — Why

- duration: 7s
- transition_in: crossfade
- status: animated
- src: compositions/frames/02-why.html

Narrative two.
"""

META = {"bgm": None, "sfx": [], "voices": [
    {"frame": 1, "path": "assets/voice/01.wav", "duration_s": 5.0,
     "words": [{"text": "天空為什麼是藍色的？", "start": 0.05, "end": 1.6},
               {"text": "陽光混著顏色", "start": 1.9, "end": 3.0}]},
    {"frame": 2, "path": "assets/voice/02.wav", "duration_s": 7.0,
     "words": [{"text": "藍光波長短", "start": 0.0, "end": 1.1},
               {"text": "最容易散射", "start": 1.2, "end": 2.4},
               {"text": "所以天空是藍色", "start": 3.0, "end": 4.6}]}]}

FRAME = """<template>
  <style>#root {{ position: absolute; inset: 0; }}</style>
  <div id="root" data-composition-id="{id}">
    <div id="{id}-bg" class="clip" data-start="0" data-duration="{dur}" data-track-index="0"></div>
    <div id="{id}-mid" class="clip" data-start="1" data-duration="2" data-track-index="1"></div>
  </div>
  <script>window.__timelines["{id}"] = gsap.timeline({{ paused: true }});</script>
</template>
"""

FRAME_MD = """---
name: test preset
colors:
  paper: "#F0EBDE"
  paper-2: "#E6E0CE"
  ink: "#1F2BE0"
  ink-soft: "#5560E5"
  grid: "rgba(31,43,224,0.10)"
typography:
  body: { fontFamily: "Hanken Grotesk" }
---
"""

THEME = {"fg": "#F2F0EA", "bg": "#121212", "accent": "#FF7A1A",
         "source": {"paper": ["#F0EBDE", "#E6E0CE"], "ink": ["#1F2BE0"], "ink_soft": ["#5560E5"], "ink_rgb": "31,43,224"},
         "font": {"family": "GenSekiGothic", "weight": 700, "file": "GenSekiGothic2TW-B.otf"}}


def project(tmp, storyboard=STORYBOARD, meta=META, frames=True, theme=True):
    p = Path(tmp) / "project"
    (p / "compositions" / "frames").mkdir(parents=True)
    (p / "assets" / "voice").mkdir(parents=True)
    (p / "assets" / "fonts").mkdir(parents=True)
    (p / "assets" / "fonts" / "GenSekiGothic2TW-B.otf").write_bytes(b"x")
    (p / "STORYBOARD.md").write_text(storyboard, encoding="utf-8")
    (p / "frame.md").write_text(FRAME_MD, encoding="utf-8")
    if meta is not None:
        (p / "audio_meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        for v in meta["voices"]:
            (p / v["path"]).write_bytes(b"RIFF")
    if frames:
        for fid, dur in (("01-hook", 5), ("02-why", 7)):
            (p / "compositions" / "frames" / f"{fid}.html").write_text(FRAME.format(id=fid, dur=dur), encoding="utf-8")
    if theme:
        (p / "theme.json").write_text(json.dumps(THEME), encoding="utf-8")
    return p


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = eb.main(list(argv))
    return code, out.getvalue()


class StoryboardTests(unittest.TestCase):
    def test_parse_frames_and_frontmatter(self):
        front, frames = eb.parse_storyboard(STORYBOARD)
        self.assertEqual(front["format"], "1920x1080")
        self.assertEqual(front["message"], "test")
        self.assertEqual([f["number"] for f in frames], [1, 2])
        self.assertEqual(frames[0]["title"], "Hook")
        self.assertEqual(frames[1]["id"], "02-why")
        self.assertEqual(frames[1]["duration"], 7.0)
        self.assertEqual(frames[1]["transition"], "crossfade")
        self.assertIn("Scene 1 (0.0–2.0s)", frames[0]["block"])
        self.assertNotIn("Frame 2", frames[0]["block"])

    def test_video_direction_heading_ends_nothing_and_is_not_a_frame(self):
        _, frames = eb.parse_storyboard(STORYBOARD)
        self.assertFalse(any("Dark ground" in f["block"] for f in frames))

    def test_canvas(self):
        self.assertEqual(eb.canvas({"format": "1080x1920"}), (1080, 1920))
        self.assertEqual(eb.canvas({"format": "portrait"}), (1080, 1920))
        self.assertEqual(eb.canvas({}), (1920, 1080))
        self.assertEqual(eb.band(1080), (900, 180))

    def test_sync_durations_updates_and_inserts(self):
        board = STORYBOARD.replace("- duration: 7s\n", "")
        meta = json.loads(json.dumps(META))
        meta["voices"][0]["duration_s"] = 4.75
        meta["voices"][1]["duration_s"] = 7.32
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, storyboard=board, meta=meta)
            code, out = run("sync-durations", "--project", str(p))
            _, frames = eb.parse_storyboard((p / "STORYBOARD.md").read_text(encoding="utf-8"))
        self.assertEqual(code, 0)
        self.assertIn("1 updated, 1 inserted", out)
        self.assertEqual([f["duration"] for f in frames], [4.75, 7.32])


class ColorTests(unittest.TestCase):
    def test_roles_by_name(self):
        roles = eb.color_roles({"paper": "#F0EBDE", "ink": "#1F2BE0", "ink-soft": "#5560E5", "grid": "rgba(1,2,3,.1)"})
        self.assertEqual(roles, {"canvas": "#F0EBDE", "ink": "#1F2BE0", "accent": "#5560E5"})

    def test_roles_by_lightness_when_names_are_unknown(self):
        roles = eb.color_roles({"turquoise": "#40C0B0", "butter": "#FFF6D5", "night": "#202030"})
        self.assertEqual(roles["canvas"], "#FFF6D5")
        self.assertEqual(roles["ink"], "#202030")
        self.assertEqual(roles["accent"], "#40C0B0")


class CaptionTests(unittest.TestCase):
    def timed(self):
        _, frames = eb.parse_storyboard(STORYBOARD)
        return eb.schedule(frames)

    def test_groups_break_on_frame_pause_and_sentence_end(self):
        groups = eb.caption_groups(self.timed(), META, max_chars=18)
        self.assertEqual([g["text"] for g in groups],
                         ["天空為什麼是藍色的？", "陽光混著顏色", "藍光波長短 最容易散射", "所以天空是藍色"])
        self.assertEqual([g["frame"] for g in groups], [1, 1, 2, 2])
        self.assertEqual(groups[2]["start"], 5.0)  # frame 2 starts after frame 1's 5 s

    def test_first_group_never_at_zero_and_ends_before_next(self):
        groups = eb.caption_groups(self.timed(), META, max_chars=18)
        self.assertEqual(groups[0]["start"], eb.FIRST_GROUP_MIN)
        self.assertGreaterEqual(groups[0]["words"][0]["start"], eb.FIRST_GROUP_MIN)
        for a, b in zip(groups, groups[1:]):
            self.assertLessEqual(a["end"], b["start"])

    def test_character_cap(self):
        groups = eb.caption_groups(self.timed(), META, max_chars=6)
        self.assertIn("藍光波長短", [g["text"] for g in groups])
        self.assertIn("最容易散射", [g["text"] for g in groups])

    def test_fill_skin_fills_each_hole_once(self):
        skin = ("<!-- a <template> mention -->\n" + eb.PLAIN_GSAP +
                '\n<style data-brand-tokens></style><style>.caption-line { font-family: var(--font-display, "Barlow"); }</style>'
                '<div id="captions-root" data-composition-id="captions" data-duration="0" data-width="0" data-height="0"></div>'
                "<script>var GROUPS = []; var DURATION = 0;</script>")
        html = eb.fill_skin(skin, [{"id": "g", "words": []}], 12.5, 1920, 1080, ":root { --x: 1; }", '"GenSekiGothic", sans-serif')
        self.assertTrue(html.startswith('<template id="captions-template" data-composition-id="captions"'))
        self.assertNotIn("<!--", html)
        self.assertIn('integrity="sha384-', html)
        self.assertIn('font-family: "GenSekiGothic", sans-serif;', html)
        self.assertIn('data-duration="12.5"', html)
        self.assertIn("var DURATION = 12.5;", html)
        self.assertIn(":root { --x: 1; }", html)

    def test_fill_skin_rejects_a_skin_without_its_holes(self):
        with self.assertRaises(eb.StopError):
            eb.fill_skin("<div></div>", [], 1, 1920, 1080, "", None)

    def test_captions_command_writes_composition_groups_and_shim(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            code, out = run("captions", "--project", str(p))
            html = (p / "compositions" / "captions.html").read_text(encoding="utf-8")
            data = json.loads((p / "caption_groups.json").read_text(encoding="utf-8"))
            shim = (p / "caption-overrides.json").read_text(encoding="utf-8")
        self.assertEqual(code, 0, out)
        self.assertIn("skin built-in", out)
        self.assertEqual(data["total_duration_s"], 12.0)
        self.assertEqual(len(data["groups"]), 4)
        self.assertIn('url("assets/fonts/GenSekiGothic2TW-B.otf")', html)
        self.assertIn("--cap-canvas: #F0EBDE;", html)
        self.assertIn("--cap-band-top: 900px;", html)
        self.assertIn('window.__timelines["captions"]', html)
        self.assertEqual(shim.strip(), "[]")


class AssembleTests(unittest.TestCase):
    def test_index_has_hosts_voice_captions_and_ground(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            run("captions", "--project", str(p))
            code, out = run("assemble", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
            frame = (p / "compositions" / "frames" / "01-hook.html").read_text(encoding="utf-8")
        self.assertEqual(code, 0, out)
        self.assertIn('id="el-01-hook" class="scene" data-composition-id="01-hook"', html)
        self.assertIn('data-start="5.0" data-duration="7.0" data-track-index="1" data-track-kind="graphics"', html)
        self.assertIn('id="el-02-why-voice" src="assets/voice/02.wav" data-start="5.0"', html)
        self.assertIn('id="el-captions" class="scene"', html)
        self.assertIn('data-track-kind="captions"', html)
        self.assertIn("background: #F0EBDE;", html)
        self.assertIn('data-composition-id="main" data-start="0" data-duration="12.0"', html)
        self.assertIn(eb.ANCHOR, html)
        self.assertIn('data-width="1920" data-height="1080"', frame)  # repaired root size
        self.assertIn("added", out)

    def test_timed_element_without_clip_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            f = p / "compositions" / "frames" / "02-why.html"
            f.write_text(f.read_text(encoding="utf-8").replace('class="clip" data-start="1"', 'data-start="1"'), encoding="utf-8")
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                code, _ = run("assemble", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn('no class="clip"', err.getvalue())

    def test_missing_frame_file_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, frames=False)
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                code, _ = run("assemble", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn("is not on disk", err.getvalue())

    def test_effects_share_a_lane_unless_they_overlap(self):
        meta = dict(META, sfx=[{"frame": 1, "file": "assets/sfx/a.wav", "offset_s": 0.5, "duration_s": 1},
                               {"frame": 1, "file": "assets/sfx/a.wav", "offset_s": 1.0, "duration_s": 1},
                               {"frame": 2, "file": "assets/sfx/a.wav", "offset_s": 0.5, "duration_s": 1}])
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, meta=meta)
            (p / "assets" / "sfx").mkdir()
            (p / "assets" / "sfx" / "a.wav").write_bytes(b"RIFF")
            run("assemble", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
        lanes = re.findall(r'id="el-sfx-\d" [^>]*data-track-index="(\d+)"', html)
        self.assertEqual(lanes, ["20", "21", "20"])


class TransitionTests(unittest.TestCase):
    def built(self, tmp, storyboard=STORYBOARD):
        p = project(tmp, storyboard=storyboard, theme=False)
        run("captions", "--project", str(p))
        run("assemble", "--project", str(p))
        return p

    def test_inject_overlaps_alternates_tracks_and_holds_the_outgoing_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.built(tmp)
            code, out = run("transitions", "inject", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
            frame = (p / "compositions" / "frames" / "01-hook.html").read_text(encoding="utf-8")
            vcode, vout = run("transitions", "verify", "--project", str(p))
        self.assertEqual(code, 0, out)
        self.assertIn('id="el-01-hook" class="scene" data-composition-id="01-hook" data-composition-src="compositions/frames/01-hook.html" data-start="0.0" data-duration="5.5" data-track-index="0"', html)
        self.assertIn('data-start="5.0" data-duration="7.0" data-track-index="1"', html)
        self.assertIn('tl.fromTo("#el-02-why", { opacity: 0 }', html)
        self.assertIn("tl.to({}, { duration: 12.0 }, 0);", html)
        self.assertRegex(frame, r'data-composition-id="01-hook"[^>]*data-duration="5.5"')
        self.assertIn('id="01-hook-bg" class="clip" data-start="0" data-duration="5.5"', frame)
        self.assertIn('id="01-hook-mid" class="clip" data-start="1" data-duration="2"', frame)  # ended earlier: untouched
        self.assertEqual(vcode, 0, vout)

    def test_inject_twice_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.built(tmp)
            run("transitions", "inject", "--project", str(p))
            first = ((p / "index.html").read_text(encoding="utf-8"),
                     (p / "compositions" / "frames" / "01-hook.html").read_text(encoding="utf-8"))
            run("transitions", "inject", "--project", str(p))
            second = ((p / "index.html").read_text(encoding="utf-8"),
                      (p / "compositions" / "frames" / "01-hook.html").read_text(encoding="utf-8"))
        self.assertEqual(first, second)
        self.assertEqual(first[0].count(eb.TX_START), 1)

    def test_all_cuts_keep_one_lane_and_no_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.built(tmp, STORYBOARD.replace("transition_in: crossfade", "transition_in: cut"))
            code, out = run("transitions", "inject", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
        self.assertIn("(all cuts)", out)
        self.assertNotIn(eb.TX_START, html)
        self.assertEqual(re.findall(r'id="el-0\d-\w+" class="scene"[^>]*data-track-index="(\d)"', html), ["1", "1"])

    def test_push_slide_direction_and_unknown_type_fallback(self):
        self.assertEqual(eb.parse_transition("push-slide UP 0.4s"), {"type": "push-slide", "dur": 0.4, "dir": "UP"})
        self.assertIsNone(eb.parse_transition("cut"))
        lines = eb.tween_lines("push-slide", "a", "b", 3.0, 0.4, "UP", 1920, 1080)
        self.assertIn("y: -1080", lines[0])
        with tempfile.TemporaryDirectory() as tmp:
            p = self.built(tmp, STORYBOARD.replace("transition_in: crossfade", "transition_in: zoom-through"))
            code, out = run("transitions", "inject", "--project", str(p))
        self.assertIn("using crossfade", out)

    def test_verify_catches_same_track_overlap(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.built(tmp)
            run("transitions", "inject", "--project", str(p))
            index = p / "index.html"
            index.write_text(index.read_text(encoding="utf-8").replace('data-track-index="0"', 'data-track-index="1"'), encoding="utf-8")
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                code, _ = run("transitions", "verify", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn("overlap on track 1", err.getvalue())


class PacketAndPresetTests(unittest.TestCase):
    def test_packets_carry_block_clauses_and_a_duration_preview_can_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            code, out = run("packets", "--project", str(p))
            packet = (p / ".hyperframes" / "frame-packets" / "02-why.md").read_text(encoding="utf-8")
            ctx = (p / ".hyperframes" / "frame-packets" / "_dispatch_context.md").exists()
            text = (p / "compositions" / "frames" / "02-why.html").read_text(encoding="utf-8")
            dur = preview_frames.frame_duration(p, "02-why", text)
        self.assertEqual(code, 0, out)
        self.assertIn("| 1 | 1.20 | 2.40 | 最容易散射 |", packet)
        self.assertIn("## Frame 2 — Why", packet)
        self.assertIn("y <= 896 px", packet)
        self.assertTrue(ctx)
        self.assertEqual(dur, "7.0")

    def test_preset_copies_frame_and_skin_and_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            presets = Path(tmp) / "presets" / "demo"
            presets.mkdir(parents=True)
            (presets / "FRAME.md").write_text(FRAME_MD, encoding="utf-8")
            (presets / "caption-skin.html").write_text("<style data-brand-tokens></style>", encoding="utf-8")
            p = Path(tmp) / "project"
            p.mkdir()
            code, out = run("preset", "--project", str(p), "--name", "demo", "--presets", str(presets.parent))
            with mock.patch("sys.stderr", io.StringIO()):
                again, _ = run("preset", "--project", str(p), "--name", "demo", "--presets", str(presets.parent))
            skin = (p / ".hyperframes" / "caption-skin.html").exists()
        self.assertEqual(code, 0, out)
        self.assertIn("canvas #F0EBDE", out)
        self.assertTrue(skin)
        self.assertEqual(again, 1)

    def test_shared_hyperframes_skill_ships_the_default_preset(self):
        self.assertTrue((eb.PRESETS / "cobalt-grid" / "FRAME.md").is_file())
        self.assertTrue((eb.PRESETS / "cobalt-grid" / "caption-skin.html").is_file())


class BuildTests(unittest.TestCase):
    def test_build_runs_the_chain_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            out = subprocess.run([sys.executable, str(SKILL / "scripts" / "explainer_build.py"), "build", "--project", str(p)],
                                 capture_output=True, text=True)
            html = (p / "index.html").read_text(encoding="utf-8")
            pristine = (p / ".hyperframes" / "pre-theme" / "compositions" / "frames" / "01-hook.html").read_text(encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr)
        steps = re.findall(r"^== (.+)$", out.stdout, re.M)
        self.assertEqual(steps, ["captions", "assemble", "theme.py", "transitions inject", "transitions verify"])
        self.assertIn("/* themed by theme.py */", html)
        self.assertIn("background: #121212;", html)  # the preset paper recoloured to the theme ground
        self.assertIn(eb.TX_START, html)
        self.assertNotIn('data-duration="5.5"', pristine)  # the pristine copy is taken before transitions


class ReviewFixTests(unittest.TestCase):
    """Bugs from the 2026-11-29 review; each test failed on the code before the fix."""

    def stderr_of(self, *argv):
        err = io.StringIO()
        with mock.patch("sys.stderr", err):
            code, out = run(*argv)
        return code, out, err.getvalue()

    def test_skipped_captions_are_not_mounted(self):  # A6
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            run("captions", "--project", str(p))
            silent = dict(META, voices=[])
            (p / "audio_meta.json").write_text(json.dumps(silent), encoding="utf-8")
            code, out = run("captions", "--project", str(p))
            acode, _ = run("assemble", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
            stale = (p / "compositions" / "captions.html.stale").exists()
        self.assertEqual(code, 0)
        self.assertIn("skipped", out)
        self.assertTrue(stale)
        self.assertEqual(acode, 0)
        self.assertNotIn("el-captions", html)

    def test_assemble_refuses_captions_built_from_other_narration(self):  # A6
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            run("captions", "--project", str(p))
            changed = json.loads(json.dumps(META))
            changed["voices"][1]["words"][0]["text"] = "改過的子句"
            (p / "audio_meta.json").write_text(json.dumps(changed, ensure_ascii=False), encoding="utf-8")
            code, _, err = self.stderr_of("assemble", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn("run `explainer_build.py captions`", err)

    def test_narration_longer_than_its_frame_stops(self):  # A7
        long = json.loads(json.dumps(META))
        long["voices"][0]["speech_s"] = 6.2
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, meta=long)
            ccode, _, cerr = self.stderr_of("captions", "--project", str(p))
            acode, _, aerr = self.stderr_of("assemble", "--project", str(p))
            bcode = subprocess.run([sys.executable, str(SKILL / "scripts" / "explainer_build.py"), "build",
                                    "--project", str(p)], capture_output=True, text=True).returncode
        self.assertEqual((ccode, acode, bcode), (1, 1, 1))
        for err in (cerr, aerr):
            self.assertIn("frame 1: narration 6.20s, frame 5s", err)
            self.assertIn("sync-durations", err)

    def test_single_quoted_durations_are_held_too(self):  # A8
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, theme=False)
            f = p / "compositions" / "frames" / "01-hook.html"
            f.write_text(f.read_text(encoding="utf-8").replace('data-duration="5"', "data-duration='5'"), encoding="utf-8")
            run("captions", "--project", str(p))
            run("assemble", "--project", str(p))
            code, out = run("transitions", "inject", "--project", str(p))
            frame = f.read_text(encoding="utf-8")
            vcode, _ = run("transitions", "verify", "--project", str(p))
        self.assertIn("held 1 tail clip(s)", out)
        self.assertIn("data-duration='5.5'", frame)
        self.assertEqual(vcode, 0)

    def test_verify_fails_when_the_frame_file_is_not_held(self):  # A8
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, theme=False)
            f = p / "compositions" / "frames" / "01-hook.html"
            run("captions", "--project", str(p))
            run("assemble", "--project", str(p))
            before = f.read_text(encoding="utf-8")
            run("transitions", "inject", "--project", str(p))
            f.write_text(before, encoding="utf-8")  # what a theme.py run without inject leaves behind
            code, _, err = self.stderr_of("transitions", "verify", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn("would vanish mid-transition", err)

    def test_verify_without_frame_hosts_fails(self):  # B13
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp)
            (p / "index.html").write_text('<div id="root" data-composition-id="main"></div>', encoding="utf-8")
            code, _, err = self.stderr_of("transitions", "verify", "--project", str(p))
        self.assertEqual(code, 1)
        self.assertIn("no frame hosts", err)

    def test_canvas_names_ratios_and_unknown_values(self):  # B15
        self.assertEqual(eb.canvas({"format": "9:16"}), (1080, 1920))
        self.assertEqual(eb.canvas({"format": "portrait-4k"}), (2160, 3840))
        self.assertEqual(eb.canvas({"format": "16:9"}), (1920, 1080))
        with self.assertRaises(eb.StopError):
            eb.canvas({"format": "vertical"})

    def test_effect_file_must_be_a_real_file(self):  # B15
        meta = dict(META, sfx=[{"frame": 1, "file": "", "offset_s": 0.5},
                               {"frame": 1, "file": "assets/sfx", "offset_s": 1.0}])
        with tempfile.TemporaryDirectory() as tmp:
            p = project(tmp, meta=meta)
            (p / "assets" / "sfx").mkdir()
            run("captions", "--project", str(p))
            code, out = run("assemble", "--project", str(p))
            html = (p / "index.html").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertNotIn("el-sfx-", html)
        self.assertEqual(out.count("left out"), 2)

    def test_bracketed_note_after_a_transition_name(self):  # open question in the review
        self.assertIsNone(eb.parse_transition("cut（硬切）"))
        self.assertEqual(eb.parse_transition("crossfade（淡入）0.4s"), {"type": "crossfade", "dur": 0.4, "dir": None})
        self.assertEqual(eb.parse_transition("push-slide LEFT # 往左推"), {"type": "push-slide", "dur": None, "dir": "LEFT"})


class NewProjectTests(unittest.TestCase):
    def test_new_inits_through_launcher_and_replaces_agent_files(self):
        calls = []

        def fake_run(cmd, **kw):
            calls.append((cmd, kw))
            if "init" in cmd:
                target = Path(cmd[cmd.index("init") + 1])
                target.mkdir(parents=True, exist_ok=True)
                (target / "index.html").write_text("<html></html>", encoding="utf-8")
                (target / "AGENTS.md").write_text("run npx hyperframes skills update", encoding="utf-8")
                (target / "CLAUDE.md").write_text("see AGENTS.md", encoding="utf-8")
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return subprocess.CompletedProcess(cmd, 0, "9.9.9\n", "")

        launcher = ["node", "plugin-cli.mjs", "--cli-version", "latest"]
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(eb, "cli_command", return_value=launcher), \
                mock.patch.object(eb.subprocess, "run", side_effect=fake_run):
            target = Path(tmp) / "video"
            code, out = run("new", str(target))
            agents = (target / "AGENTS.md").read_text(encoding="utf-8")
            claude = (target / "CLAUDE.md").read_text(encoding="utf-8")
        cmd, kw = calls[0]
        self.assertEqual(code, 0)
        self.assertEqual(cmd[:4], launcher)
        self.assertIn("--skip-skills", cmd)
        self.assertEqual(kw["env"]["HYPERFRAMES_SKIP_SKILLS"], "1")
        self.assertEqual(agents, eb.PROJECT_NOTE)
        self.assertIn("hf_cli.py", agents)
        self.assertEqual(claude, "@AGENTS.md\n")
        self.assertIn("hyperframes=9.9.9", out)

    def test_new_refuses_a_non_empty_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "keep.txt").write_text("x", encoding="utf-8")
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                code, _ = run("new", tmp)
        self.assertEqual(code, 1)
        self.assertIn("not empty", err.getvalue())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_EXPLAINER_BUILD_PY_8FD559417A

# code-animation-video/tests/test_hf_cli.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_hf_cli.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_hf_cli.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_HF_CLI_PY_92D2D8B5BB'
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import hf_cli  # noqa: E402
import hf_official  # noqa: E402  retired stub

LAUNCHER = SKILL.parent / "hyperframes" / "scripts" / "plugin-cli.mjs"
CLI_SCRIPTS = ("explainer_build.py", "hf_cli.py", "make_pilot.py", "preview_frames.py")


class LauncherTests(unittest.TestCase):
    """Every CLI call goes through the shared launcher, never `npx hyperframes` in the project."""

    def test_default_launcher_is_the_shared_hyperframes_skill(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CAV_HF_LAUNCHER", None)
            self.assertEqual(hf_cli.launcher(), LAUNCHER.resolve())
        self.assertTrue(LAUNCHER.is_file(), "hyperframes/scripts/plugin-cli.mjs is missing")

    def test_command_is_node_launcher_latest(self):
        with mock.patch.object(hf_cli.shutil, "which", return_value="/usr/bin/node"), \
             mock.patch.dict(os.environ, {"CAV_HF_LAUNCHER": str(LAUNCHER)}):
            self.assertEqual(hf_cli.cli_command(),
                             ["/usr/bin/node", str(LAUNCHER), "--cli-version", "latest"])

    def test_missing_launcher_stops(self):
        with mock.patch.object(hf_cli.shutil, "which", return_value="/usr/bin/node"), \
             mock.patch.dict(os.environ, {"CAV_HF_LAUNCHER": "/nonexistent/plugin-cli.mjs"}):
            with self.assertRaises(SystemExit):
                hf_cli.cli_command()

    def test_env_keeps_skills_untouched_and_drops_upload_keys(self):
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "x", "GOOGLE_API_KEY": "y"}):
            env = hf_cli.cli_env()
        self.assertEqual(env["HYPERFRAMES_SKIP_SKILLS"], "1")
        self.assertEqual(env["HYPERFRAMES_NO_TELEMETRY"], "1")
        # empty rather than deleted: a deleted key is refilled from a project .env (see SecretTests)
        self.assertEqual(env["GEMINI_API_KEY"], "")
        self.assertEqual(env["GOOGLE_API_KEY"], "")

    def test_no_script_calls_npx_directly(self):
        call = re.compile(r"""["']npx["']|npx\s+--yes\s+hyperframes""")
        for name in CLI_SCRIPTS:
            text = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIsNone(call.search(text), f"{name} still runs npx directly")


class DryRunTests(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, *args], capture_output=True, text=True, check=True).stdout

    def project(self, tmp):
        proj = Path(tmp) / "proj"
        proj.mkdir()
        (proj / "index.html").write_text(
            '<div id="root" data-composition-id="main" data-start="0" data-duration="40"></div>',
            encoding="utf-8")
        return proj

    def test_make_pilot_renders_through_launcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = self.project(tmp)
            out = self.run_script(str(SCRIPTS / "make_pilot.py"), str(proj / "index.html"),
                                  "--out", str(Path(tmp) / "pilot.mp4"), "--dry-run")
        line = next(l for l in out.splitlines() if l.startswith("render="))
        self.assertIn("plugin-cli.mjs", line)
        self.assertIn("--cli-version latest render", line)
        self.assertNotIn("npx", line)

    def test_preview_frames_snapshots_through_launcher_without_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = self.project(tmp)
            out = self.run_script(str(SCRIPTS / "preview_frames.py"), str(proj), "--at", "1,2",
                                  "--out", str(Path(tmp) / "prev"), "--dry-run")
            self.assertFalse((Path(tmp) / "prev").exists(), "--dry-run must not create the output folder")
        line = next(l for l in out.splitlines() if l.startswith("run="))
        self.assertIn("plugin-cli.mjs", line)
        self.assertIn("--describe false", line)
        self.assertNotIn("npx", line)


class CommandLineTests(unittest.TestCase):
    """`hf_cli.py <command>` is the `hf` every document uses: launcher, safe env, and the refusals."""

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "hf_cli.py"), *args],
                              capture_output=True, text=True, env=dict(os.environ, CAV_HF_LAUNCHER=str(LAUNCHER)))

    def test_dry_run_prints_the_launcher_command(self):
        out = self.run_cli("--dry-run", "render", ".", "-q", "draft")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("plugin-cli.mjs", out.stdout)
        self.assertIn("--cli-version latest render . -q draft", out.stdout)
        self.assertNotIn("npx", out.stdout)

    def test_cli_version_can_be_pinned(self):
        out = self.run_cli("--dry-run", "--cli-version", "1.2.3", "check", ".")
        self.assertIn("--cli-version 1.2.3 check .", out.stdout)

    def test_refuses_skills_updates_reports_uploads_and_speech(self):
        for args in (["skills", "update"], ["update"], ["events"], ["feedback", "--rating", "5"], ["usage"],
                     ["telemetry", "enable"], ["tts", "hello"], ["cloud", "render"], ["share"], ["publish"],
                     ["auth", "login"], ["lambda", "render"], ["open"], ["upgrade"],
                     ["snapshot", "--describe", "."], ["snapshot", "--describe=what is this", "."],
                     ["transcribe", "a.wav", "--engine", "heygen"], ["audio", "v.mp4", "--quality", "best"]):
            out = self.run_cli("--dry-run", *args)
            self.assertEqual(out.returncode, 2, args)
            self.assertIn("STOP", out.stderr)

    def test_allows_local_snapshot_and_upgrade_check(self):
        for args in (["snapshot", "--review", "."], ["snapshot", "--describe", "false", "."]):
            out = self.run_cli("--dry-run", *args)
            self.assertEqual(out.returncode, 0, (args, out.stderr))
        # `upgrade` is outside the workflow's allowlist now, `--check` included (bug review 2026-11-29)
        self.assertEqual(self.run_cli("--dry-run", "upgrade", "--check").returncode, 2)

    def test_init_and_capture_get_their_local_flags(self):
        self.assertEqual(hf_cli.guard(["init", "x"])[0], ["init", "x", "--skip-skills"])
        self.assertEqual(hf_cli.guard(["init", "x", "--skip-skills"])[0], ["init", "x", "--skip-skills"])
        # `capture` is not part of this workflow and is refused outright (its vision upload needs approval)
        self.assertIsNotNone(hf_cli.guard(["capture", "https://e.com"])[1])


class RetiredOfficialCacheTests(unittest.TestCase):
    def test_hf_official_says_where_things_went_and_fails(self):
        for args in ([], ["fetch"], ["path"], ["new", "/tmp/x"]):
            out = subprocess.run([sys.executable, str(SCRIPTS / "hf_official.py"), *args], capture_output=True, text=True)
            self.assertEqual(out.returncode, 2)
            self.assertIn("retired", out.stderr)
            self.assertIn("explainer_build.py new", out.stderr)
            self.assertIn("weekly-update-check.conf", out.stderr)

    def test_no_script_or_document_still_runs_the_official_cache(self):
        hits = []
        for path in list((SKILL / "scripts").glob("*.py")) + list((SKILL / "references").glob("*.md")) + [SKILL / "SKILL.md"]:
            if path.name == "hf_official.py":
                continue
            text = path.read_text(encoding="utf-8")
            if re.search(r"hf_official\.py\s+(fetch|path|new)\b|\$FE/|faceless-explainer/scripts", text):
                hits.append(path.name)
        self.assertEqual(hits, [])


class AllowlistTests(unittest.TestCase):
    """Review 2026-11-29 (A1, B3): argv is read the way upstream reads it, and only an allowlist runs."""

    BYPASSES = (
        ["--json", "cloud", "render"], ["--foo", "skills", "update"], ["-x", "tts", "hi"],
        ["--cli-version=latest", "cloud", "render"], ["."], ["transcribe", "a.wav", "-e", "heygen"],
        ["transcribe", "a.wav", "-eheygen"], ["transcribe", "a.wav", "--engine", "whisper", "--engine", "heygen"],
        ["audio", "v.mp4", "--quality", "local", "--quality", "best"],
        ["snapshot", "--describe", "false", "--describe", "問題", "."], ["snapshot", "--describe", "False", "."],
        ["capture", "https://e.com", "--no-skip-vision"], ["upgrade", "--check", "--no-check", "--yes"],
        ["--script", "x.mjs"], ["billing", "subscribe"], ["billing", "add-credits"], ["reverse", "start"],
        ["templates"], ["timeline", "--json", "move", "#a", "3"], ["render", "--", "cloud"],
        ["init", "x", "--no-skip-skills"], ["render", ".", "--docker"], ["snapshot", "-x", "."],
        ["render", ".", "--json=yes"], ["preview", "--user-data-dir", "/x"], ["catalog", "--query", "x", "-y"],
    )

    def test_review_bypasses_are_refused(self):
        for args in self.BYPASSES:
            allowed, reason = hf_cli.guard(args)
            self.assertIsNotNone(reason, args)
            self.assertIsNone(allowed, args)

    def test_command_line_refuses_with_exit_2(self):
        env = dict(os.environ, CAV_HF_LAUNCHER=str(LAUNCHER))
        for args in (["--json", "cloud", "render"], ["--cli-version=latest", "cloud"], ["--script", "x.mjs"]):
            out = subprocess.run([sys.executable, str(SCRIPTS / "hf_cli.py"), "--dry-run", *args],
                                 capture_output=True, text=True, env=env)
            self.assertEqual(out.returncode, 2, args)
            self.assertIn("STOP: refused", out.stderr)
            self.assertNotIn("run=", out.stdout)

    def test_workflow_commands_still_run(self):
        for args in (["render", ".", "-q", "draft", "-o", "renders/d.mp4"], ["--json", "check", "."],
                     ["snapshot", "--review", "-o", "checks/review", "."], ["snapshot", "--describe=false", "."],
                     ["snapshot", "--no-describe", "--at", "1,2", "."], ["preview", "--background", "--no-open", "."],
                     ["lint", "."], ["catalog", "--query", "scanlines", "--json"], ["timeline", "--json", "."],
                     ["--version"], ["help", "render"], ["doctor"]):
            allowed, reason = hf_cli.guard(args)
            self.assertIsNone(reason, (args, reason))

    def test_cli_version_must_be_latest_or_exact(self):
        env = dict(os.environ, CAV_HF_LAUNCHER=str(LAUNCHER))
        bad = subprocess.run([sys.executable, str(SCRIPTS / "hf_cli.py"), "--dry-run", "--cli-version", "../x", "lint", "."],
                             capture_output=True, text=True, env=env)
        self.assertEqual(bad.returncode, 2)


class SecretTests(unittest.TestCase):
    """Review 2026-11-29 (B2): every provider key is blanked, and a project .env stops the run."""

    def test_every_provider_key_is_present_and_empty(self):
        loaded = {k: "secret" for k in hf_cli.SECRET_KEYS}
        with mock.patch.dict(os.environ, loaded):
            env = hf_cli.cli_env()
        for key in ("OPENROUTER_API_KEY", "HYPERFRAMES_VERTEX_PROJECT_ID", "HYPERFRAMES_VERTEX_SERVICE_ACCOUNT",
                    "HYPERFRAMES_VERTEX_ACCESS_TOKEN", "GEMINI_API_KEY", "GOOGLE_API_KEY", "HEYGEN_API_KEY"):
            self.assertIn(key, env)
            self.assertEqual(env[key], "", key)

    def test_project_dotenv_stops_the_run(self):
        env = dict(os.environ, CAV_HF_LAUNCHER=str(LAUNCHER))
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".env").write_text("GEMINI_API_KEY=x\n", encoding="utf-8")
            here = subprocess.run([sys.executable, str(SCRIPTS / "hf_cli.py"), "--dry-run", "snapshot", "."],
                                  capture_output=True, text=True, env=env, cwd=tmp)
            named = subprocess.run([sys.executable, str(SCRIPTS / "hf_cli.py"), "--dry-run", "render", tmp],
                                   capture_output=True, text=True, env=env)
        for out in (here, named):
            self.assertEqual(out.returncode, 2, out.stdout)
            self.assertIn(".env", out.stderr)

    @unittest.skipUnless(glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes/dist/dotEnv-*.js"))
                         and shutil.which("node"), "needs the cached HyperFrames CLI")
    def test_blank_keys_beat_upstreams_dotenv_loader(self):
        module = sorted(glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes/dist/dotEnv-*.js")))[-1]
        script = ("const m = await import(process.argv[1]); m.loadProjectDotEnv(process.argv[2], process.env, () => {});"
                  "console.log(JSON.stringify([process.env.GEMINI_API_KEY ?? null, m.visionCredential() ?? null]));")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".env").write_text("GEMINI_API_KEY=from-dotenv\nOPENROUTER_API_KEY=x\n", encoding="utf-8")
            env = {k: v for k, v in hf_cli.cli_env().items()}
            out = subprocess.run(["node", "--input-type=module", "-e", script, module, tmp],
                                 capture_output=True, text=True, env=env)
        self.assertEqual(json.loads(out.stdout.strip().splitlines()[-1]), ["", None], out.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_HF_CLI_PY_92D2D8B5BB

# code-animation-video/tests/test_hw_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_hw_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_hw_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_HW_CHECK_PY_637811D7E6'
import contextlib
import io
import sys
import unittest
from collections import namedtuple
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import hw_check  # noqa: E402

Usage = namedtuple("Usage", "total used free")


class LowDiskHintTests(unittest.TestCase):
    def test_low_disk_hint_follows_the_voice_reply_route(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["hw_check.py", "--project", "."]), \
                patch("hw_check.shutil.disk_usage", return_value=Usage(100 * 2**30, 95 * 2**30, 5 * 2**30)), \
                patch("hw_check.ram_gb", return_value=(16.0, 8.0)), patch("hw_check.gpus", return_value=[]), \
                contextlib.redirect_stdout(output):
            hw_check.main()
        disk = [line for line in output.getvalue().splitlines() if line.strip().startswith("Disk") and "only" in line]
        self.assertEqual(len(disk), 1, output.getvalue())
        self.assertIn("voice-reply", disk[0])
        self.assertNotIn("Breeze", output.getvalue())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_HW_CHECK_PY_637811D7E6

# code-animation-video/tests/test_math_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_math_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_math_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_MATH_CHECK_PY_195744F80D'
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "math_check.py"
MATH_KIT = SKILL / "assets" / "explainer" / "math-kit.js"

FRAME = """<template id="03-solve-template"><div id="root">
<style>.t { font-family: "GenSekiGothic", sans-serif; color: #1F2BE0; }
@font-face { font-family: "GenSekiGothic"; src: url("assets/fonts/GenSekiGothic2TW-B.otf"); }</style>
<p class="t" style="color:#1F2BE0">解不等式</p>
<script src="assets/lib/math-kit.js"></script>
<script>
const PAL = { ink: "#1F2BE0", soft: "#5560E5", paper: "#F0EBDE" };
const mk = MathKit.stage({ id: "03-solve", tl, colors: PAL, ...rest });
mk.equationChain({ eqX: 960, y: 300, lines: ["2x + 3 > 7", "x > 2"] }).step(0.5, 0);
</script></div></template>
"""
PLAIN = "<template><div id='root'><p>開場：什麼是不等式</p></div></template>\n"
SHOTS = {"_comment": "x", "1": {"note": "hook"}, "3": {"note": "math: solve then number line"},
         "5": {"note": "math"}}


def complete(entry: dict) -> dict:
    entry.update(seen="checks/sheets/review.jpg @ 12.4 s", shown=["2x + 3 > 7", "x > 2"],
                 recomputed="2x+3>7 -> 2x>4 -> x>2", result="pass",
                 checks={"syntax": "pass", "numbers": "pass", "figure": "n/a", "graph": "n/a", "symbols": "pass"})
    return entry


class MathCheckTests(unittest.TestCase):
    def setUp(self):
        self.v = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.v)
        self.p = self.v / "project"
        frames = self.p / "compositions" / "frames"
        frames.mkdir(parents=True)
        (frames / "01-hook.html").write_text(PLAIN, encoding="utf-8")
        (frames / "03-solve.html").write_text(FRAME, encoding="utf-8")
        # frame 05 is marked math in shots.json; frame 07 uses MathKit without the note
        (frames / "05-graph.html").write_text(FRAME.replace("03-solve", "05-graph"), encoding="utf-8")
        (frames / "07-recap.html").write_text(FRAME.replace("03-solve", "07-recap"), encoding="utf-8")
        (self.p / "shots.json").write_text(json.dumps(SHOTS), encoding="utf-8")
        self.record = self.v / "checks" / "math_check.json"

    def run_cmd(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def init(self):
        r = self.run_cmd("init", "--project", str(self.p), "--out", str(self.record))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(self.record.read_text(encoding="utf-8"))

    def write(self, data):
        self.record.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def fill_all(self):
        data = self.init()
        for entry in data["shots"]:
            complete(entry)
        self.write(data)
        return data

    def verify(self):
        return self.run_cmd("verify", str(self.record), "--project", str(self.p))

    def test_init_finds_noted_and_mathkit_frames_and_never_overwrites(self):
        data = self.init()
        self.assertEqual([(e["id"], e["file"]) for e in data["shots"]],
                         [("3", "compositions/frames/03-solve.html"), ("5", "compositions/frames/05-graph.html"),
                          ("7", "compositions/frames/07-recap.html")])
        again = self.run_cmd("init", "--project", str(self.p), "--out", str(self.record))
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("already exists", again.stderr)

    def test_blank_record_fails_and_stamp_refuses_it(self):
        self.init()
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("checks.numbers is 'empty'", r.stdout)
        self.assertIn("RESULT FAIL", r.stdout)
        s = self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        self.assertEqual(s.returncode, 1)
        self.assertIn("not stamped", s.stdout)

    def test_complete_and_stamped_record_passes_with_delivery_line(self):
        self.fill_all()
        unstamped = self.verify()
        self.assertEqual(unstamped.returncode, 1)
        self.assertIn("not stamped", unstamped.stdout)
        self.assertEqual(self.run_cmd("stamp", str(self.record), "--project", str(self.p)).returncode, 0)
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("RESULT PASS", r.stdout)
        self.assertIn("數學檢查：逐鏡核對 3 鏡（3, 5, 7）", r.stdout)

    def test_restyling_after_the_check_keeps_the_stamp(self):
        self.fill_all()
        self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        f = self.p / "compositions" / "frames" / "03-solve.html"
        themed = (f.read_text(encoding="utf-8").replace("#1F2BE0", "#F2F0EA").replace("#F0EBDE", "#121212")
                  .replace("GenSekiGothic2TW-B.otf", "GenSekiGothic2TW-B.subset.woff2")
                  .replace('style="color:#F2F0EA"', 'style="color:#F2F0EA;font-family:GenSekiGothic"')
                  .replace("</style>", "  /* themed by theme.py */\n</style>"))
        f.write_text(themed, encoding="utf-8")
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_changed_math_after_the_check_fails(self):
        self.fill_all()
        self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        f = self.p / "compositions" / "frames" / "05-graph.html"
        f.write_text(f.read_text(encoding="utf-8").replace('"x > 2"', '"x > 3"'), encoding="utf-8")
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("05-graph.html changed after the check", r.stdout)

    def test_math_frame_without_entry_fails(self):
        data = self.fill_all()
        data["shots"] = data["shots"][:2]
        self.write(data)
        self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("frame 7 (07-recap.html) shows math but has no entry", r.stdout)

    def test_ascii_dots_on_screen_fail_but_not_inside_scripts(self):
        self.fill_all()
        f = self.p / "compositions" / "frames" / "03-solve.html"
        f.write_text(f.read_text(encoding="utf-8").replace("解不等式", "1, 2, 3, ..."), encoding="utf-8")
        self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("03-solve.html shows 1 ASCII '...'", r.stdout)
        self.assertNotIn("05-graph.html shows", r.stdout)  # its "...rest" sits inside <script>

    def test_na_needs_a_reason_and_fail_blocks(self):
        data = self.fill_all()
        data["shots"][0]["checks"]["numbers"] = "n/a"
        data["shots"][1]["result"] = "fail"
        data["shots"][2]["checks"]["graph"] = "fail"
        self.write(data)
        r = self.verify()
        self.assertEqual(r.returncode, 1)
        self.assertIn("checks.numbers is n/a without na_reason", r.stdout)
        self.assertIn("result is 'fail', not pass", r.stdout)
        self.assertIn("checks.graph is 'fail'", r.stdout)
        data["shots"][0]["na_reason"] = "畫面只有圖形，沒有數字"
        data["shots"][1]["result"] = "pass"
        data["shots"][2]["checks"]["graph"] = "pass"
        self.write(data)
        self.run_cmd("stamp", str(self.record), "--project", str(self.p))
        self.assertEqual(self.verify().returncode, 0)

    def test_hand_written_math_film_flags_number_only_frames_too(self):
        # A film made without the math kit: formulas in plain text, plus an answer card with numbers only.
        hand = self.v / "hand"
        frames = hand / "compositions" / "frames"
        frames.mkdir(parents=True)
        (frames / "01-problem.html").write_text("<p>將 56/16 的分母減 4</p>", encoding="utf-8")
        (frames / "02-solve.html").write_text("<p>56 &minus; 42 = 14</p>", encoding="utf-8")
        (frames / "03-answer.html").write_text("<p>答案是 (A) 14</p>", encoding="utf-8")
        (frames / "04-steps.html").write_text("<p>第一步 第二步 第三步</p>", encoding="utf-8")
        record = self.v / "hand_check.json"
        self.assertEqual(self.run_cmd("init", "--project", str(hand), "--out", str(record)).returncode, 0)
        ids = [e["id"] for e in json.loads(record.read_text(encoding="utf-8"))["shots"]]
        self.assertEqual(ids, ["1", "2", "3"])

    def test_ordinary_explainer_numbers_are_not_math(self):
        plain = self.v / "plain"
        frames = plain / "compositions" / "frames"
        frames.mkdir(parents=True)
        (frames / "01-hook.html").write_text(
            "<p>2026/10/15 發表 · 0.81 秒 · 1700 公斤</p><img src='https://x.org/a.jpg?w=1920'>"
            "<script>tl.to('#a', {x: '+=100'}, '<0.5'); tl.to('#b', {ease: 'power2.out'}, '>');"
            "const viewBox = '0 0 1920 1080';</script>", encoding="utf-8")
        (frames / "02-speed.html").write_text("<p>0→60 mph ≈ 97 km/h · Tesla 宣稱</p>", encoding="utf-8")
        (frames / "03-end.html").write_text("<p>第 3 代車款，2 人座</p>", encoding="utf-8")
        record = self.v / "plain_check.json"
        self.assertEqual(self.run_cmd("init", "--project", str(plain), "--out", str(record)).returncode, 0)
        ids = [e["id"] for e in json.loads(record.read_text(encoding="utf-8"))["shots"]]
        self.assertEqual(ids, ["2"])  # only the unit conversion; one such frame is not a math film

    def test_single_file_film_needs_a_listed_entry(self):
        single = self.v / "single"
        single.mkdir()
        (single / "index.html").write_text("<p>因數有 1、2、3、6</p>\n", encoding="utf-8")
        record = self.v / "single_check.json"
        r = self.run_cmd("init", "--project", str(single), "--out", str(record))
        self.assertEqual(r.returncode, 0)
        self.assertIn("list every shot with math yourself", r.stdout)
        data = json.loads(record.read_text(encoding="utf-8"))
        self.assertEqual(data["shots"][0]["file"], "index.html")
        complete(data["shots"][0])["id"] = "p03"
        record.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.run_cmd("stamp", str(record), "--project", str(single)).returncode, 0)
        self.assertEqual(self.run_cmd("verify", str(record), "--project", str(single)).returncode, 0)


@unittest.skipUnless(shutil.which("node"), "node not installed")
class MathKitEllipsisTests(unittest.TestCase):
    def test_tex_writes_the_math_ellipsis(self):
        js = ("global.window = {}; require(process.argv[1]); const t = window.MathKit.tex;"
              "console.log(JSON.stringify([t('1, 2, 3, ...'), t('a_1 + \\\\cdots + a_n'), t('2x - 1')]));")
        r = subprocess.run(["node", "-e", js, str(MATH_KIT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        dots, cdots, minus = json.loads(r.stdout)
        self.assertEqual(dots, "1, 2, 3, ⋯")
        self.assertIn("⋯", cdots)
        self.assertNotIn("...", dots + cdots)
        self.assertEqual(minus, "2x − 1")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_MATH_CHECK_PY_195744F80D

# code-animation-video/tests/test_narrate_lines.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_narrate_lines.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_narrate_lines.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_NARRATE_LINES_PY_A5C08CBF32'
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "narrate_lines.py"


class NarrateLinesExitTests(unittest.TestCase):
    """voice-reply exit 3 (ElevenLabs needs the user's choice) must stop the batch with exit 3."""

    def run_batch(self, fake_exit: int, stop: str = "stop=elevenlabs-ask") -> subprocess.CompletedProcess:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "SCRIPT.md").write_text("## Line 1\n\n    第一句。\n\n## Line 2\n\n    第二句。\n", encoding="utf-8")
        fake = tmp / "fake-voice-reply"
        fake.write_text(f"#!{sys.executable}\nimport sys\nprint({stop!r}, file=sys.stderr)\n"
                        f"sys.exit({fake_exit})\n", encoding="utf-8")
        fake.chmod(0o755)
        bindir = tmp / "bin"
        bindir.mkdir()
        (bindir / "ffmpeg").symlink_to("/usr/bin/true")
        env = dict(os.environ, PATH=f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}")
        return subprocess.run([sys.executable, str(SCRIPT), "--project", str(tmp), "--voice-gender", "female",
                               "--voice-reply", str(fake)], capture_output=True, text=True, env=env)

    def test_elevenlabs_ask_stops_with_exit_3(self):
        result = self.run_batch(3)
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("STOP: line 1 reached ElevenLabs", result.stderr)
        self.assertNotIn("line 2", result.stderr)

    def test_taiwanese_and_reference_stops_name_their_own_question(self):
        result = self.run_batch(3, "stop=taigi-ask signals=hanzi:啥物,按怎 engines=mandarin-only")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("STOP: line 1 looks Taiwanese", result.stderr)
        self.assertIn("VOICE_REPLY_LANG=zh", result.stderr)
        self.assertNotIn("ElevenLabs", result.stderr)
        result = self.run_batch(3, "stop=ref-ask engine=ming gender=female sets=tw-a")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("VOICE_REPLY_REF_SET=<name>", result.stderr)
        self.assertNotIn("reached ElevenLabs", result.stderr)

    def test_other_failure_is_exit_1(self):
        result = self.run_batch(1)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("voice-reply failed on line 1", result.stderr)


class NarrateLinesLocalVoiceTests(unittest.TestCase):
    """A macOS voice is only a fallback warning when it was not asked for (--engine say)."""

    def run_ok(self, *extra: str) -> subprocess.CompletedProcess:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "SCRIPT.md").write_text("## Line 1\n\n    第一句。\n", encoding="utf-8")
        fake = tmp / "fake-voice-reply"
        fake.write_text(f"#!{sys.executable}\nimport sys\nout = sys.argv[sys.argv.index('--out') + 1]\n"
                        "open(out, 'wb').write(b'RIFF')\nprint('mode=macos-neural voice=Shufen output=' + out)\n",
                        encoding="utf-8")
        fake.chmod(0o755)
        bindir = tmp / "bin"
        bindir.mkdir()
        (bindir / "ffmpeg").symlink_to("/usr/bin/true")
        env = dict(os.environ, PATH=f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}")
        return subprocess.run([sys.executable, str(SCRIPT), "--project", str(tmp), "--voice-gender", "female",
                               "--voice-reply", str(fake), *extra], capture_output=True, text=True, env=env)

    def test_engine_say_is_not_reported_as_a_fallback(self):
        result = self.run_ok("--engine", "say")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("fell back", result.stdout)

    def test_auto_route_landing_on_macos_still_warns(self):
        result = self.run_ok()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fell back to the macOS on-device voice", result.stdout)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_NARRATE_LINES_PY_A5C08CBF32

# code-animation-video/tests/test_place_media.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_place_media.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_place_media.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_PLACE_MEDIA_PY_50BA6A1294'
import html as _html
import json
import re
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import place_media  # noqa: E402

TRIPLE = re.compile(r'"at":\s*([\d.]+),\s*"duration":\s*([\d.]+),\s*"out":\s*([\d.]+)')


class FadeOverrunTests(unittest.TestCase):
    """The documented examples must not trigger place_media.py's own "out" warning."""

    def examples(self, text):
        found = [{"video": "clip.mp4", "at": float(a), "duration": float(d), "out": float(o)}
                 for a, d, o in TRIPLE.findall(text)]
        self.assertTrue(found, "no at/duration/out example found")
        return found

    def test_docstring_example_passes_its_own_check(self):
        for placement in self.examples(place_media.__doc__):
            self.assertIsNone(place_media.fade_overrun(placement), placement)

    def test_reference_example_passes(self):
        text = (SKILL / "references" / "media-layers.md").read_text(encoding="utf-8")
        for placement in self.examples(text):
            self.assertIsNone(place_media.fade_overrun(placement), placement)

    def test_media_example_json_passes(self):
        spec = json.loads((SKILL / "assets" / "explainer" / "media.example.json").read_text(encoding="utf-8"))
        videos = [p for p in spec["placements"] if p.get("video")]
        self.assertTrue(videos)
        for placement in videos:
            self.assertIsNone(place_media.fade_overrun(placement), placement)

    def test_late_fade_is_reported(self):
        # The value the docstring used to show: 6.5 + 0.45 s fade ends after the 1.7 + 5.0 s clip.
        self.assertAlmostEqual(place_media.fade_overrun({"video": "clip.mp4", "at": 1.7, "duration": 5.0, "out": 6.5}), 6.7)
        self.assertIsNone(place_media.fade_overrun({"image": "still", "at": 1.7, "duration": 5.0, "out": 6.5}))


class TextEscapingTests(unittest.TestCase):
    """Labels and credits are shown as written, never parsed as HTML (2026-11-29)."""

    THEME = {"fg": "#F2F0EA", "bg": "#121212"}

    def card(self, **extra):
        p = {"frame": "03-x", "image": "a", "mode": "card", "box": [100, 100, 400, 300], "at": 1.0}
        p.update(extra)
        return place_media.element(p, 0, self.THEME, {})[1]

    def test_markup_in_label_stays_text(self):
        html = self.card(label="x<y 與 <b>粗</b>", credit="<script>alert(1)</script>")
        self.assertNotIn("<script>", html)
        self.assertNotIn("<b>", html)
        self.assertIn("x&lt;y", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_entities_from_wikimedia_are_not_double_escaped(self):
        a = self.card(credit="Photo: A &amp; B · CC BY 4.0")
        b = self.card(credit="Photo: A & B · CC BY 4.0")
        self.assertIn("A &amp; B", a)
        self.assertNotIn("&amp;amp;", a)
        self.assertEqual(a, b)

    def test_background_credit_and_video_src_are_escaped(self):
        p = {"frame": "01-hook", "video": 'clip".mp4', "mode": "background", "at": 0, "duration": 3,
             "credit": "AI 生成 <示意>"}
        html = place_media.element(p, 0, self.THEME, {})[1]
        self.assertIn('src="clip&quot;.mp4"', html)
        self.assertIn("AI 生成 &lt;示意&gt;", html)

    def test_plain_chinese_label_unchanged(self):
        self.assertIn(">真實的盈凸月<", self.card(label="真實的盈凸月"))

    def test_image_name_cannot_break_out_of_url(self):
        # 2026-11-29 review: p["image"] went into url('...') unescaped.
        name = "o'neil \"x\" <b> & c\\d"
        html = self.card(image=name)
        style = re.search(r'<div style="(position:absolute;inset:0;background:url[^"]*)"', html)
        self.assertIsNotNone(style, html)        # the attribute was not closed early
        self.assertNotIn("<b>", html)
        css = _html.unescape(style.group(1))     # what CSS reads after the browser undoes the attribute
        body = re.search(r"url\('((?:\\.|[^'\\])*)'\)", css)
        self.assertIsNotNone(body, css)          # the url() string was not closed early
        self.assertEqual(re.sub(r"\\(.)", r"\1", body.group(1)), f"assets/images/treated/{name}.jpg")

    def test_plain_image_path_unchanged(self):
        self.assertIn("url('assets/images/treated/speirling.jpg')", self.card(image="speirling"))
        self.assertIn("url('assets/images/treated/月相-1.jpg')", self.card(image="月相-1"))


class TextBottomTests(unittest.TestCase):
    """The caption-band estimate counts what is shown, not the entities in the source text."""

    def test_entities_count_as_one_glyph(self):
        base = {"frame": "03-x", "image": "a", "mode": "card", "box": [100, 500, 400, 225]}
        raw = dict(base, credit="Photo: A &amp; B &amp; C &amp; D &amp; E &amp; F · CC BY-SA 4.0")
        shown = dict(base, credit="Photo: A & B & C & D & E & F · CC BY-SA 4.0")
        self.assertEqual(place_media.text_bottom(raw, {}), place_media.text_bottom(shown, {}))
        self.assertEqual(place_media.shown_len("A &amp; B"), 5)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_PLACE_MEDIA_PY_50BA6A1294

# code-animation-video/tests/test_sfx_synth.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sfx_synth.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sfx_synth.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SFX_SYNTH_PY_35B2522503'
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import sfx_synth  # noqa: E402


def read_wav(path: Path):
    with wave.open(str(path), "rb") as wf:
        return wf.getnchannels(), wf.getframerate(), wf.getnframes(), wf.readframes(wf.getnframes())


class EngineTests(unittest.TestCase):
    """The copied claude-motion engine: stdlib only, MIT text kept, generators reachable."""

    def test_licence_and_attribution_travel_with_the_code(self):
        engine = SCRIPTS / "sfx_engine"
        self.assertIn("Copyright (c) 2026 whaleyxbt", (engine / "LICENSE").read_text(encoding="utf-8"))
        for name in ("__init__.py", "synth.py", "mix.py", "loudness.py"):
            self.assertIn("whaleyxbt/claude-motion", (engine / name).read_text(encoding="utf-8").splitlines()[0])

    def test_engine_imports_only_the_standard_library(self):
        allowed = {"bisect", "math", "random", "os", "struct", "wave", "sys"}
        for path in (SCRIPTS / "sfx_engine").glob("*.py"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("import "):
                    self.assertIn(line.split()[1], allowed, path.name)
                if line.startswith("from ") and not line.startswith("from ."):
                    self.fail(f"{path.name}: {line}")

    def test_list_names_the_sounds_but_not_the_helpers(self):
        names = {row["name"] for row in sfx_synth.describe()}
        self.assertTrue({"click", "whoosh", "pop", "chime", "riser", "impact", "blip"} <= names)
        self.assertFalse({"bandnoise", "envelope"} & names)


class OneShotTests(unittest.TestCase):
    def test_one_sound_has_the_generator_length_and_peak(self):
        left, right = sfx_synth.render_one("whoosh", {"dur": 0.5, "f0": 300, "f1": 3000}, peak_db=-6)
        self.assertEqual(len(left), int(0.5 * sfx_synth.SR))
        peak = max(max(map(abs, left)), max(map(abs, right)))
        self.assertAlmostEqual(peak, 10 ** (-6 / 20), places=4)

    def test_same_seed_same_sound_and_pan_moves_it(self):
        a = sfx_synth.render_one("click", {}, seed=4)
        b = sfx_synth.render_one("click", {}, seed=4)
        self.assertEqual(a, b)
        left, right = sfx_synth.render_one("click", {}, pan=-1.0)
        self.assertLess(max(map(abs, right)), 1e-9)

    def test_bad_name_or_arguments_explain_themselves(self):
        with self.assertRaisesRegex(ValueError, "unknown sound"):
            sfx_synth.call("door", {})
        with self.assertRaisesRegex(ValueError, "missing a required argument: 'dur'"):
            sfx_synth.call("whoosh", {})
        with self.assertRaisesRegex(ValueError, "NAME=VALUE"):
            sfx_synth.parse_pairs(["dur"])
        self.assertEqual(sfx_synth.parse_pairs(["freqs=[1,2]", "x=a"]), {"freqs": [1, 2], "x": "a"})

    def test_zero_or_negative_length_stops_instead_of_writing_an_empty_wav(self):
        for dur in (0, -0.5):
            with self.assertRaisesRegex(ValueError, "0 samples"):
                sfx_synth.render_one("whoosh", {"dur": dur, "f0": 300, "f1": 2000})
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "neg.wav"
            done = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "one", "whoosh", "dur=-0.5",
                                   "f0=300", "f1=2000", "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(done.returncode, 2, done.stdout)
            self.assertIn("STOP", done.stderr)
            self.assertFalse(out.exists())

    def test_one_pan_beyond_edges_is_held_and_warned(self):
        self.assertEqual(sfx_synth.render_one("click", {}, pan=3.0), sfx_synth.render_one("click", {}, pan=1.0))
        with tempfile.TemporaryDirectory() as tmp:
            done = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "one", "click", "--pan", "3",
                                   "--out", str(Path(tmp) / "c.wav")], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("WARN: --pan: pan 3 is outside -1..+1", done.stdout)

    def test_command_line_writes_a_48k_stereo_wav(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pop.wav"
            done = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "one", "pop", "f0=900", "f1=380",
                                   "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            channels, rate, frames, _ = read_wav(out)
            self.assertEqual((channels, rate, frames), (2, 48000, int(0.16 * 48000)))
            bad = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "one", "nope", "--out", str(out)],
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertIn("unknown sound", bad.stderr)


class CueSheetTests(unittest.TestCase):
    SHEET = {"duration": 3, "seed": 5, "target_lufs": -18, "cues": [
        {"t": 0.5, "sound": "whoosh", "args": {"dur": 0.4, "f0": 400, "f1": 2400}, "gain": 0.2, "pan": -0.3},
        {"t": 1.5, "sound": "pop", "args": {"f0": 900, "f1": 380}, "gain": 0.3},
        {"sound": "typing", "start": 2.0, "end": 2.4, "chars": 4},
        {"t": 0, "sound": "pad", "args": {"duration": 3, "chords": [[0, [220, 277.18, 329.63]]]},
         "volume": [[0, 0], [1, 1], [3, 0]], "gain": 0.03},
        {"t": 9, "sound": "click"}]}

    def test_cues_place_sounds_and_report_their_times(self):
        mix, times, warnings = sfx_synth.render_cues(self.SHEET)
        # the click at 9 s is past the 3 s sheet: not placed, not counted, not a beat (review 2026-11-29)
        self.assertEqual(times, [0.5, 1.5])
        self.assertEqual(mix.count, 1 + 1 + 4 + 1)
        self.assertEqual(len(warnings), 1)
        self.assertIn("outside", warnings[0])
        self.assertIn("skipped", warnings[0])

    def test_out_of_range_cues_are_left_out_of_beats_and_count(self):
        sheet = {"duration": 2, "cues": [{"t": 5, "sound": "click"}, {"t": -1, "sound": "click"},
                                         {"t": 0.5, "sound": "click"}, {"t": 2, "sound": "pop", "args": {}}]}
        mix, times, warnings = sfx_synth.render_cues(sheet)
        self.assertEqual((times, mix.count, len(warnings)), ([0.5], 1, 3))

    def test_cue_pan_beyond_edges_is_held_and_warned(self):
        def placed(pan):
            sheet = {"duration": 2, "cues": [{"t": 0.5, "sound": "whoosh", "pan": pan,
                                              "args": {"dur": 0.4, "f0": 300, "f1": 2000}}]}
            return sfx_synth.render_cues(sheet)
        for pan, edge in ((3, 1.0), (1.5, 1.0), (-2, -1.0)):
            mix, _, warnings = placed(pan)
            ref, _, none = placed(edge)
            self.assertEqual(none, [])
            self.assertEqual(len(warnings), 1, warnings)
            self.assertIn("outside -1..+1", warnings[0])
            self.assertEqual((mix.left, mix.right), (ref.left, ref.right))
            quiet = mix.left if edge > 0 else mix.right  # the far channel stays silent, never sign-flipped
            self.assertLess(max(map(abs, quiet)), 1e-9)

    def test_empty_or_all_outside_sheet_stops_with_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, sheet in (("empty", {"duration": 1, "cues": []}),
                                ("outside", {"duration": 1, "cues": [{"t": 4, "sound": "click"},
                                                                     {"sound": "typing", "start": 2, "end": 3,
                                                                      "chars": 3}]})):
                path = Path(tmp) / f"{name}.json"
                path.write_text(json.dumps(sheet), encoding="utf-8")
                out = Path(tmp) / f"{name}.wav"
                done = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "cues", str(path),
                                       "--out", str(out)], capture_output=True, text=True)
                self.assertEqual(done.returncode, 2, (name, done.stdout, done.stderr))
                self.assertIn("STOP: nothing to mix", done.stderr)
                self.assertNotIn("Traceback", done.stderr)
                self.assertFalse(out.exists())

    def test_sheet_must_have_duration_and_cues(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "c.json"
            path.write_text(json.dumps({"cues": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duration"):
                sfx_synth.load_cues(path)

    def test_command_line_masters_and_prints_beats_for_check_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "cues.json"
            sheet.write_text(json.dumps(self.SHEET), encoding="utf-8")
            out = Path(tmp) / "sfx.wav"
            done = subprocess.run([sys.executable, str(SCRIPTS / "sfx_synth.py"), "cues", str(sheet), "--out", str(out)],
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("check_render_beats=0.5,1.5\n", done.stdout)
            channels, rate, frames, _ = read_wav(out)
            self.assertEqual((channels, rate, frames), (2, 48000, 3 * 48000))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SFX_SYNTH_PY_35B2522503

# code-animation-video/tests/test_sfx_timing.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sfx_timing.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sfx_timing.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SFX_TIMING_PY_404139CEFA'
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from sfx_timing import evaluate, load  # noqa: E402

# Two frames; frame 02 starts at 7.5 s (0.5 s crossfade). Clauses in film seconds:
#   第一句 0.05-1.50, 第二段 2.00-3.20, 然後 8.10-9.50, 結論 10.00-11.50
INDEX = '''<!doctype html><html><body><div id="root" data-composition-id="main" data-start="0" data-duration="20">
<div id="el-01-hook" class="scene" data-composition-id="01-hook" data-composition-src="compositions/frames/01-hook.html" data-start="0" data-duration="8" data-track-index="1"></div>
<audio id="el-01-hook-voice" src="assets/voice/01.wav" data-start="0" data-duration="8" data-track-index="10" data-volume="1"></audio>
<div id="el-02-proof" class="scene" data-composition-id="02-proof" data-composition-src="compositions/frames/02-proof.html" data-start="7.5" data-duration="8" data-track-index="1"></div>
<audio id="el-02-proof-voice" src="assets/voice/02.wav" data-start="7.5" data-duration="8" data-track-index="10" data-volume="1"></audio>
<audio id="el-bgm" src="assets/bgm/bed.wav" data-start="0" data-duration="20" data-track-index="11" data-volume="0.12"></audio>
<!-- <audio id="el-sfx-9" src="assets/sfx/old.wav" data-start="2.5" data-duration="1"></audio> -->
{sfx}
</div><script>const note = "<audio src='assets/sfx/x.wav' data-start='2.5'></audio>";</script></body></html>'''

META = {
    "bgm": {"path": "assets/bgm/bed.wav"},
    "voices": [
        {"frame": 1, "path": "assets/voice/01.wav", "words": [
            {"text": "第一句", "start": 0.05, "end": 1.5}, {"text": "第二段", "start": 2.0, "end": 3.2}]},
        {"frame": 2, "path": "assets/voice/02.wav", "words": [
            {"text": "然後", "start": 0.6, "end": 2.0}, {"text": "結論", "start": 2.5, "end": 4.0}]},
    ],
    "sfx": [],
}


def sfx(i, start, duration, volume):
    return (f'<audio id="el-sfx-{i}" src="assets/sfx/{i}.wav" data-start="{start}" data-duration="{duration}" '
            f'data-track-index="{20 + i}" data-volume="{volume}"></audio>')


class SfxTimingTests(unittest.TestCase):
    def project(self, effects="", meta=META, frame_02="<template><div id=\"root\"></div></template>"):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        (root / "compositions" / "frames").mkdir(parents=True)
        (root / "index.html").write_text(INDEX.format(sfx=effects), encoding="utf-8")
        (root / "compositions" / "frames" / "01-hook.html").write_text("<template><div id=\"root\"></div></template>", encoding="utf-8")
        (root / "compositions" / "frames" / "02-proof.html").write_text(frame_02, encoding="utf-8")
        if meta is not None:
            (root / "audio_meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        return root

    def run_cli(self, root):
        return subprocess.run([sys.executable, str(SCRIPTS / "sfx_timing.py"), "--project", str(root)],
                              capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def findings(self, root):
        clauses, effects, _ = load(root)
        return {f["effect"]["id"]: f for f in evaluate(clauses, effects)}

    def test_no_effects_needs_no_check(self):
        for meta in (META, None):
            with self.subTest(meta=bool(meta)):
                root = self.project(meta=meta)
                if meta is None:  # a silent film: no audio_meta.json and no <audio> at all
                    (root / "index.html").write_text('<html><body><div id="root"></div></body></html>', encoding="utf-8")
                result = self.run_cli(root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("沒有音效，不用檢查", result.stdout)

    def test_clause_times_include_the_frame_offset(self):
        clauses, effects, _ = load(self.project())
        self.assertEqual([c[:3] for c in clauses], [
            (0.05, 1.5, "第一句"), (2.0, 3.2, "第二段"), (8.1, 9.5, "然後"), (10.0, 11.5, "結論")])
        self.assertEqual(effects, [])  # voice, bgm, comment and script string are not effects

    def test_effect_too_close_to_next_clause(self):
        found = self.findings(self.project(sfx(0, 1.8, 0.15, 0.35)))
        problem = " ".join(found["el-sfx-0"]["problems"])
        self.assertIn("只有 0.20 秒", problem)
        self.assertIn("1.70", problem)

    def test_effect_with_enough_lead_in_a_pause_passes(self):
        found = self.findings(self.project(sfx(0, 3.4, 0.5, 0.35) + sfx(1, 1.7, 0.2, 0.35)))
        self.assertEqual(found["el-sfx-0"]["problems"], [])
        self.assertEqual(found["el-sfx-1"]["problems"], [])  # exactly 0.3 s ahead is allowed

    def test_effect_inside_a_clause_is_flagged(self):
        found = self.findings(self.project(sfx(0, 2.5, 0.2, 0.1)))
        self.assertIn("唸到一半", " ".join(found["el-sfx-0"]["problems"]))

    def test_overlap_needs_six_db_less(self):
        loud = self.findings(self.project(sfx(0, 7.6, 1.0, 0.35)))["el-sfx-0"]
        self.assertEqual(len(loud["problems"]), 1)
        self.assertIn("0.175", loud["problems"][0])
        ducked = self.findings(self.project(sfx(0, 7.6, 1.0, 0.17)))["el-sfx-0"]
        self.assertEqual(ducked["problems"], [])
        self.assertTrue(any("重疊" in note for note in ducked["notes"]))

    def test_effect_inside_a_frame_file_counts_with_the_frame_start(self):
        frame = ('<template><div id="root"><audio id="02-proof-tick" src="assets/sfx/tick.wav" '
                 'data-start="2.3" data-duration="0.1" data-volume="0.3"></audio></div></template>')
        found = self.findings(self.project(frame_02=frame))
        tick = found["02-proof-tick"]
        self.assertEqual(tick["effect"]["start"], 9.8)
        self.assertEqual(tick["effect"]["where"], "02-proof.html")
        self.assertIn("只有 0.20 秒", " ".join(tick["problems"]))

    def test_cli_exit_codes(self):
        bad = self.run_cli(self.project(sfx(0, 1.8, 0.15, 0.35) + sfx(1, 3.4, 0.5, 0.35)))
        self.assertEqual(bad.returncode, 1, bad.stderr)
        self.assertIn("RESULT sfx=2 ok=1 problems=1", bad.stdout)
        good = self.run_cli(self.project(sfx(0, 3.4, 0.5, 0.35)))
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertIn("RESULT sfx=1 ok=1 problems=0", good.stdout)

    def test_inputs_not_ready(self):
        listed = dict(META, sfx=[{"frame": 1, "file": "assets/sfx/a.wav", "offset_s": 1.0}])
        unmounted = self.run_cli(self.project(meta=listed))
        self.assertEqual(unmounted.returncode, 2)
        self.assertIn("explainer_build.py assemble", unmounted.stderr)
        unplaced = dict(META, voices=META["voices"] + [{"frame": 3, "path": "assets/voice/03.wav", "words": []}])
        missing_voice = self.run_cli(self.project(sfx(0, 3.4, 0.5, 0.35), meta=unplaced))
        self.assertEqual(missing_voice.returncode, 2)
        self.assertIn("03.wav", missing_voice.stderr)
        no_meta = self.run_cli(self.project(sfx(0, 3.4, 0.5, 0.35), meta=None))
        self.assertEqual(no_meta.returncode, 2)
        self.assertIn("A 模式", no_meta.stderr)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SFX_TIMING_PY_404139CEFA

# code-animation-video/tests/test_sheet.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sheet.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_sheet.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SHEET_PY_D586A17DDD'
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
try:
    import sheet  # noqa: E402
    from PIL import Image
except ImportError:  # Pillow missing: run with python-tools-python
    sheet = None


@unittest.skipIf(sheet is None, "needs Pillow")
class StaleSheetTests(unittest.TestCase):
    def frames(self, d, n):
        out = []
        for i in range(n):
            f = Path(d) / f"f{i}.png"
            Image.new("RGB", (64, 36), (i * 20, 0, 0)).save(f)
            out.append((f"{i}s", f))
        return out

    def test_shorter_rerun_removes_old_pages_only(self):
        with tempfile.TemporaryDirectory() as d:
            sheets = Path(d) / "sheets"
            self.assertEqual(len(sheet.build_sheets(self.frames(d, 20), sheets, 64, "review")), 3)
            (sheets / "review-notes.png").write_bytes(b"x")   # not a sheet page: kept
            (sheets / "scrub-4.png").write_bytes(b"x")        # another stem: kept
            written = sheet.build_sheets(self.frames(d, 9), sheets, 64, "review")
            self.assertEqual([p.name for p in written], ["review-1.png", "review-2.png"])
            names = sorted(p.name for p in sheets.iterdir())
            self.assertEqual(names, ["review-1.png", "review-2.png", "review-notes.png", "scrub-4.png"])

    def test_empty_tiles_stop_before_deleting(self):
        with tempfile.TemporaryDirectory() as d:
            sheets = Path(d) / "sheets"
            sheet.build_sheets(self.frames(d, 9), sheets, 64, "review")
            with self.assertRaises(SystemExit) as stop:
                sheet.build_sheets([], sheets, 64, "review")
            self.assertIn("no frames", str(stop.exception.code))
            self.assertEqual(sorted(p.name for p in sheets.iterdir()), ["review-1.png", "review-2.png"])


@unittest.skipIf(sheet is None, "needs Pillow")
class EmptyMomentsCliTests(unittest.TestCase):
    """--from 2 --to 1 or a timeline without numbers used to delete every page and exit 0."""

    def run_cli(self, d, *args):
        sheets = Path(d) / "sheets"
        sheets.mkdir()
        (sheets / "beats-1.png").write_bytes(b"old")
        (sheets / "beats-2.png").write_bytes(b"old")
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "sheet.py"), "--video",
                            str(Path(d) / "missing.mp4"), "--out", str(sheets), *args],
                           capture_output=True, text=True)
        return r, sorted(p.name for p in sheets.iterdir())

    def test_reversed_range_exits_nonzero_and_keeps_pages(self):
        with tempfile.TemporaryDirectory() as d:
            r, names = self.run_cli(d, "--from", "2", "--to", "1")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("--to is below --from", r.stderr)
            self.assertEqual(names, ["beats-1.png", "beats-2.png"])

    def test_timeline_without_numbers_exits_nonzero_and_keeps_pages(self):
        with tempfile.TemporaryDirectory() as d:
            tl = Path(d) / "timeline.js"
            tl.write_text('window.TL = { intro: "later", notes: [] };\n', encoding="utf-8")
            r, names = self.run_cli(d, "--timeline", str(tl))
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("no numeric beat times", r.stderr)
            self.assertEqual(names, ["beats-1.png", "beats-2.png"])

    def test_zero_step_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            r, names = self.run_cli(d, "--from", "1", "--to", "2", "--every", "0")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("--every must be above 0", r.stderr)
            self.assertEqual(names, ["beats-1.png", "beats-2.png"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_SHEET_PY_D586A17DDD

# code-animation-video/tests/test_voice_check.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_voice_check.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_voice_check.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_VOICE_CHECK_PY_B38A147AEF'
import io
import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import voice_check as vc  # noqa: E402

SCRIPT = """# SCRIPT

## Line 1 — 問題 (Frame 1)

**Time:** 0–5s

    天空為什麼是藍色的？陽光混著顏色。

## Line 2 — 原理 (Frame 2)

**Time:** 5–12s

    時速九十七公里，只要零點八一秒。
"""

FAKE_TRANSCRIBER = textwrap.dedent("""
    import json, sys
    args = sys.argv[1:]
    raw = args[args.index("--raw-json") + 1]
    out = args[args.index("--out") + 1]
    assert args[args.index("--engine") + 1] == "faster-whisper", args
    assert "--traditional" in args and args[args.index("--language") + 1] == "zh"
    words = [{"start": 0.1, "end": 0.9, "word": "天空為什麼是藍色的"},
             {"start": 1.0, "end": 1.4, "word": "陽光混著顏色"},
             {"start": 2.6, "end": 3.0, "word": "時速97公里"},
             {"start": 3.0, "end": 3.3, "word": "只要0.8秒"}]
    json.dump({"words": words, "segments": []}, open(raw, "w"), ensure_ascii=False)
    open(out, "w").write("")
    print("route=faster-whisper model=large-v3-turbo")
    print("engine_used=faster-whisper")
""")


class NumberTests(unittest.TestCase):
    def test_spoken_integers(self):
        cases = {0: "零", 7: "七", 10: "十", 12: "十二", 97: "九十七", 110: "一百一十", 2026: "二千零二十六",
                 1005: "一千零五", 30000: "三萬", 10050: "一萬零五十", 100000: "十萬"}
        for n, text in cases.items():
            self.assertEqual(vc.spoken_int(n), text, n)

    def test_decimals_percent_and_years(self):
        self.assertEqual(vc.spoken_number("0.81"), "零點八一")
        self.assertEqual(vc.normalise("4%"), "百分之四")
        self.assertEqual(vc.normalise("2026年"), "二零二六年")
        self.assertEqual(vc.normalise("兩千，Roadster！"), "二千roadster")

    def test_compare_reports_missing_and_extra(self):
        same = vc.compare("時速九十七公里", "時速97公里")
        self.assertEqual(same["ratio"], 1.0)
        diff = vc.compare("只要零點八一秒", "只要0.8秒")
        self.assertLess(diff["ratio"], 1.0)
        self.assertEqual(diff["missing"], ["一"])
        self.assertIn("number", diff["key_differences"])
        self.assertEqual(vc.compare("他跑得很快", "他跑的很快")["key_differences"], [])

    def test_words_are_bucketed_by_line_window(self):
        words = [{"start": 0.0, "end": 0.5, "word": "甲"}, {"start": 2.1, "end": 2.4, "word": "乙"},
                 {"start": 4.9, "end": 5.2, "word": "丙"}]
        heard = vc.heard_per_line(words, [(1, 0.0, 1.0), (2, 2.0, 4.0)])
        self.assertEqual(heard, {1: "甲", 2: "乙"})


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class CommandTests(unittest.TestCase):
    def project(self, tmp):
        p = Path(tmp) / "project"
        (p / "assets" / "voice").mkdir(parents=True)
        (p / "SCRIPT.md").write_text(SCRIPT, encoding="utf-8")
        voices = []
        for n in (1, 2):
            wav = p / "assets" / "voice" / f"0{n}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5",
                            "-ar", "24000", "-ac", "1", str(wav)], check=True)
            voices.append({"frame": n, "path": f"assets/voice/0{n}.wav", "words": []})
        (p / "audio_meta.json").write_text(json.dumps({"voices": voices}), encoding="utf-8")
        fake = Path(tmp) / "fake_transcriber.py"
        fake.write_text(FAKE_TRANSCRIBER, encoding="utf-8")
        return p, fake

    def run_main(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = vc.main(list(argv))
        return code, out.getvalue()

    def test_flags_the_line_that_does_not_say_the_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, fake = self.project(tmp)
            code, out = self.run_main("--project", str(p), "--local-only", "--transcriber", str(fake))
            report = json.loads((Path(tmp) / "checks" / "voice_check" / "voice_check.json").read_text(encoding="utf-8"))
            joined = vc.probe(Path(tmp) / "checks" / "voice_check" / "narration.wav")
        self.assertEqual(code, 1, out)
        self.assertEqual(report["engine_used"], "faster-whisper")
        self.assertEqual(report["flagged"], [2])
        self.assertEqual(report["lines"][0]["ratio"], 1.0)
        self.assertIn("engine_used=faster-whisper", out)
        self.assertAlmostEqual(joined, 5.0, delta=0.1)  # two 1.5 s lines, each followed by a 1 s gap

    def test_dry_run_runs_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, fake = self.project(tmp)
            code, out = self.run_main("--project", str(p), "--local-only", "--transcriber", str(fake), "--dry-run")
            made = (Path(tmp) / "checks").exists()
        self.assertEqual(code, 0)
        self.assertIn("--engine faster-whisper", out)
        self.assertFalse(made)

    def test_default_route_is_the_shared_one(self):
        self.assertEqual(vc.TRANSCRIBER.name, "transcribe_preferred.py")
        self.assertEqual(vc.TRANSCRIBER.parent.parent.name, "video-processing-automation")
        self.assertTrue(vc.TRANSCRIBER.is_file())


SRT_ONLY_TRANSCRIBER = textwrap.dedent("""
    import sys
    args = sys.argv[1:]
    out = args[args.index("--out") + 1]
    open(out, "w", encoding="utf-8").write(
        "1\\n00:00:00,100 --> 00:00:01,400\\n天空為什麼是藍色的陽光混著顏色\\n\\n"
        "2\\n00:00:02,600 --> 00:00:03,300\\n時速九十七公里只要零點八一秒\\n")
    print("fallback=macwhisper reason=faster-whisper-exit-1")
    print("engine_used=macwhisper import_path=" + out)
""")


class ReviewFixTests(unittest.TestCase):
    """Bugs from the 2026-11-29 review (B14); each test failed on the code before the fix."""

    def test_a_dropped_negation_is_flagged(self):
        script = "這個實驗告訴我們，光在空氣裡其實不會走直線，而是一路被分子推來推去，最後才到達眼睛"
        heard = script.replace("不會", "會")
        result = vc.compare(script, heard)
        self.assertGreater(result["ratio"], 0.95)
        self.assertIn("negation", result["key_differences"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_an_unreadable_voice_file_is_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "project"
            (p / "assets" / "voice").mkdir(parents=True)
            (p / "SCRIPT.md").write_text(SCRIPT, encoding="utf-8")
            for n in (1, 2):
                (p / "assets" / "voice" / f"0{n}.wav").write_text("not audio", encoding="utf-8")
            meta = {"voices": [{"frame": n, "path": f"assets/voice/0{n}.wav", "words": []} for n in (1, 2)]}
            (p / "audio_meta.json").write_text(json.dumps(meta), encoding="utf-8")
            err = io.StringIO()
            with mock.patch("sys.stderr", err), redirect_stdout(io.StringIO()):
                code = vc.main(["--project", str(p), "--local-only", "--transcriber", sys.executable])
        self.assertEqual(code, 2)
        self.assertIn("STOP:", err.getvalue())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_srt_only_fallback_is_compared(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, _ = CommandTests.project(CommandTests(), tmp)
            fake = Path(tmp) / "srt_only.py"
            fake.write_text(SRT_ONLY_TRANSCRIBER, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = vc.main(["--project", str(p), "--transcriber", str(fake)])
            report = json.loads((Path(tmp) / "checks" / "voice_check" / "voice_check.json").read_text(encoding="utf-8"))
        self.assertEqual(code, 0, out.getvalue())
        self.assertEqual(report["engine_used"], "macwhisper")
        self.assertEqual(report["flagged"], [])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_VOICE_CHECK_PY_B38A147AEF

# code-animation-video/tests/test_voice_meta.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_voice_meta.py")"
cat > "{{SYNC_ROOT}}/skills/code-animation-video/tests/test_voice_meta.py" <<'AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_VOICE_META_PY_762F3F4686'
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import narrate_lines  # noqa: E402
import voice_meta  # noqa: E402

TAB_SCRIPT = "## Line 1 — 問題 (Frame 1)\n\n**Time:** 0–5s\n\n\t天空為什麼是藍色的？\n\n## Line 2 — 原理 (Frame 2)\n\n    藍光波長短。\n"


class ScriptParsingTests(unittest.TestCase):
    """Review 2026-11-29 (A5): a line not indented by exactly 4 spaces used to swallow the next section."""

    def test_tab_indented_line_does_not_swallow_the_next_section(self):
        self.assertEqual(voice_meta.parse_script(TAB_SCRIPT), {1: "天空為什麼是藍色的？", 2: "藍光波長短。"})

    def test_narrate_lines_reads_the_same_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "SCRIPT.md").write_text(TAB_SCRIPT, encoding="utf-8")
            self.assertEqual(narrate_lines.script_lines(Path(tmp)), {1: "天空為什麼是藍色的？", 2: "藍光波長短。"})

    def test_unindented_or_doubled_sections_are_errors(self):
        for text, hint in (("## Line 1\n\n  只縮兩格。\n\n## Line 2\n\n    第二句。\n", "Line 1"),
                           ("## Line 1\n\n    一。\n\n## Line 1\n\n    二。\n", "two"),
                           ("## Line 1\n\n    一。\n    二。\n", "2 indented")):
            with self.assertRaises(voice_meta.ScriptError) as ctx:
                voice_meta.parse_script(text)
            self.assertIn(hint, str(ctx.exception))

    def test_voice_meta_stops_with_a_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "SCRIPT.md").write_text("## Line 1\n\n  只縮兩格。\n", encoding="utf-8")
            out = subprocess.run([sys.executable, str(SKILL / "scripts" / "voice_meta.py"), "--project", tmp],
                                 capture_output=True, text=True)
        self.assertEqual(out.returncode, 1)
        self.assertIn("STOP:", out.stderr)
        self.assertNotIn("Traceback", out.stderr)


class ClauseTimingTests(unittest.TestCase):
    """Review 2026-11-29 (B12): a short clause after a pause could end before it started."""

    def test_short_clause_keeps_forward_time(self):
        timed = voice_meta.time_clauses(["前面一句話", "對", "後面還有一句話"], [(0.0, 1.0), (1.3, 3.0)])
        for (_, s, e), (_, s2, _) in zip(timed, timed[1:]):
            self.assertGreaterEqual(s2, e - 1e-9)
        for text, s, e in timed:
            self.assertGreater(e, s, text)
        self.assertGreaterEqual(timed[1][2] - timed[1][1], voice_meta.MIN_CLAUSE - 1e-9)
        self.assertEqual(timed[-1][2], 3.0)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class RerunTests(unittest.TestCase):
    """Review 2026-11-29 (A4): re-running voice_meta.py used to reset bgm and sfx."""

    def test_rerun_keeps_music_and_effects(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "assets" / "voice" / "raw").mkdir(parents=True)
            (p / "SCRIPT.md").write_text("## Line 1\n\n    一句話。\n", encoding="utf-8")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-f", "lavfi",
                            "-i", "sine=frequency=300:duration=1.2:sample_rate=24000", "-filter_complex",
                            "[0]atrim=0:0.3[a];[1]volume=0.5[b];[a][b]concat=n=2:v=0:a=1", "-ac", "1",
                            str(p / "assets" / "voice" / "raw" / "01.wav")], check=True)
            old = {"bgm": {"path": "assets/bgm/bed.wav", "volume": 0.12}, "voices": [],
                   "sfx": [{"frame": 1, "file": "assets/sfx/pop.wav", "offset_s": 0.5}], "note": "keep me"}
            (p / "audio_meta.json").write_text(json.dumps(old), encoding="utf-8")
            out = subprocess.run([sys.executable, str(SKILL / "scripts" / "voice_meta.py"), "--project", tmp],
                                 capture_output=True, text=True)
            meta = json.loads((p / "audio_meta.json").read_text(encoding="utf-8"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(meta["bgm"], old["bgm"])
        self.assertEqual(meta["sfx"], old["sfx"])
        self.assertEqual(meta["note"], "keep me")
        self.assertEqual(len(meta["voices"]), 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_CODE_ANIMATION_VIDEO_TESTS_TEST_VOICE_META_PY_762F3F4686

test -f "{{SYNC_ROOT}}/skills/code-animation-video/SKILL.md" && echo "code-animation-video installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
