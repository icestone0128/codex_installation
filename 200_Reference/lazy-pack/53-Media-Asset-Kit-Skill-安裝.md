# 53-Media Asset Kit Skill 安裝

> 2026-10-10 建立。把做影片、做聲音時常用的五個元件包成 Codex／Claude／AntiGravity 三 Agent 共用的 `media-asset-kit`（影音素材工具箱）：CC0 音效庫、人聲／伴奏分離、MiniMax H3 雲端影片、BreezyVoice 台灣腔配音、Blender。
> 沒有 NVIDIA 顯卡的電腦（例如 Mac）也能用；Item 50 那套需要大顯卡的 AI 短片流程，在這種電腦上可以改用這裡的雲端 H3 一鏡一鏡生成。
> 2026-11-25～26 擴充：Apple Silicon Mac 另有十四個本機元件（配音、唱詞歌、配樂、生圖改圖、MiniMax H3 影片與上游的附加工具、放大、台詞換字、角色 LoRA），統一記憶體 64GB 的 Mac 可以整支短片在本機做。安裝順序、門檻與下載量見〈Apple Silicon Mac 本機元件〉。

## 這個 Item 解決什麼

- Item 50 的全本地 AI 短片流程要 Windows＋NVIDIA，一般筆電只能寫劇本。但那套流程裡有幾樣東西其實在任何電腦都用得到：真實錄音的音效、人聲分離、台灣腔配音、3D 預演，而影片生成本身 MiniMax 也有雲端 API。
- 這些東西各自安裝都有坑：人聲分離套件少列一個相依套件、自帶的模型下載中斷後會留下壞檔；BreezyVoice 官方只支援 Linux、指定 Python 3.10，在新版 macOS 上載不起來；MiniMax H3 的雲端 API 有「首幀」與「參考聲音」不能同時用的限制，又是按秒計費。
- 本 Item 把五樣東西收成一個 skill、一支安裝腳本，裝到每台機器自己的資料區，之後任何專案、任何 Agent 都用同一組指令叫用。

安裝的東西：

- **`media-asset-kit` skill**（寫入 `{{SYNC_ROOT}}/skills/media-asset-kit`）：`media_kit.py`（`detect`／`install`／`status`／`sfx`／`stems`／`tts`）、`minimax_h3.py`（`save-key`／`key-check`／`estimate`／`run`／`regen`／`status`／`cancel`）、`breezyvoice_tts.py`，兩份參考文件。
- **`video-tool-evaluation` 更新**：catalog 新增五列（`gen-minimax-h3-cloud`、`asset-sfx-cc0`、`voice-breezyvoice`、`previs-blender`、`audio-stem-separation`），route 從 55 個變成 60 個。
- **各元件的 runtime**（由 `install` 放到每台機器的 `MEDIA_KIT_HOME`）：音效檔、兩個 Python 環境、模型、Blender。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 雲端配樂生成 | MiniMax Music 3 的付費 API 自 2026-08-20 起不開放新用戶；Apple Silicon Mac 改用本機 `music3`（純器樂），其他電腦用 `code-animation-video` 的原創配樂或其他來源 |
| 首幀、角色定妝照 | 照 `image-generator` 的順序用 Codex CLI、Gemini 生圖；Apple Silicon Mac 另有本機 `qwenimage`／`qwenedit`（最後的備案） |
| 一般旁白、語音回覆 | 仍走 `voice-reply` 的男聲／女聲路線；BreezyVoice 只用在角色台詞或明確指定時 |
| 使用者本人的聲音 | 走 `voice-reply --breeze-profile <name>`，不拿本人錄音當 BreezyVoice 參考音 |
| 自動花錢 | `minimax_h3.py` 沒有 `--yes` 只估價；Agent 必須先把金額給使用者確認 |
| 9:16 直式 | 不自動裁切或改構圖 |

## 前置條件

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}`。
- Python 3.9 以上、Git、`uv`、`ffmpeg`／`ffprobe`、`curl`（Item 34 會裝 `uv` 與 FFmpeg）。
- 能連 github.com、huggingface.co、pypi.org；用 MiniMax 時另需 api.minimax.io。
- 裝 Blender：macOS 要 Homebrew，Windows 要 winget；Linux 自行安裝。
- 硬碟：四個基本元件約 6.5GB（作者電腦實測：BreezyVoice 4.0GB、人聲分離 1.5GB、Blender 0.9GB、音效 20MB），安裝過程的下載快取另計；Apple Silicon Mac 的本機元件另計，見〈Apple Silicon Mac 本機元件〉。安裝腳本每個元件開始前都會檢查剩餘空間。

## 安裝方式（共用步驟）

1. 複製文末「內建 Skill 完整安裝內容」整段腳本執行，把 `video-tool-evaluation` 與 `media-asset-kit` 寫入 `{{SYNC_ROOT}}/skills/`。
2. 先看環境與元件狀態，不寫任何東西：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" detect
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" install all --dry-run
   ```

3. 小的先裝，再裝 BreezyVoice（它會自己試念一句當驗收）：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" install sfx separator blender
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" install breezyvoice
   ```

   Windows 把 `python3` 換成 `py -3`。每個元件結束印 `RESULT component=<名稱> status=installed`；中途印 `STOP：` 就照訊息處理後重跑，下載會從斷點續傳。

4. MiniMax（選用，需要付費帳號）：使用者本人到 MiniMax 開放平台選隨用隨付、儲值、建立 API key 並複製，然後：

   ```bash
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py" save-key --from-clipboard
   python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py" key-check
   ```

   金鑰存在 `~/.codex/secrets/minimax_api_key`（權限 600），存好會清空剪貼簿；`key-check` 不扣款。

5. 開新的 Agent 對話或重啟 App，讓 skill 生效。

runtime 預設位置：`$AGENT_DATA_HOME/media-asset-kit`（沒設時 macOS／Linux 為 `~/.local/share/agent-tools/media-asset-kit`，Windows 為 `%LOCALAPPDATA%\agent-tools\media-asset-kit`）；要放別處就設 `MEDIA_KIT_HOME` 或加 `--home`。這是每台機器可重生的資料，不放雲端硬碟、Git 或 Obsidian。

## Apple Silicon Mac 本機元件

作者測試機：Mac mini（M5 Pro、統一記憶體 64GB、macOS 27）。每個元件都是「先列下載量、使用者同意後加 `--yes`」，裝完自己試做一次；下表的門檻寫在安裝器裡，不夠會停下來。

| 元件 | 做什麼 | 記憶體門檻 | 下載量（約） | 要先有 | 能不能營利 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `ming` | Ming 3.0 配音（`voice-reply` 第一個引擎） | — | 2GB | — | 可以（MIT） |
| `drama3` | Fish Audio Drama 3 本機版（點名才用） | 48GB | 22GB | — | 看 Fish Audio 授權 |
| `breezetts` | Breeze TTS 2：用文字描述設計角色參考音 | 16GB | 7GB | — | 不可以 |
| `music3` | MiniMax Music 3 純器樂配樂 | 32GB | 13GB | — | 可以，要標示 AI 生成 |
| `yue2` | YuE2 唱詞歌 | 32GB | 10GB | — | 不可以 |
| `acestep` | ACE-Step 1.5 唱詞歌 | 32GB | 30–38GB | — | 可以（MIT） |
| `qwenedit` | Qwen-Image-Edit 本機改圖 | 48GB | 30GB | — | 可以（Apache-2.0） |
| `qwenimage` | Qwen-Image 2.1 本機生圖 | 48GB | 33GB | — | 不可以 |
| `upscale` | 影片放大到 1080p | 32GB、macOS 26 | 13GB | Xcode 命令列工具、brew 的 cmake 與 ffmpeg | 可以 |
| `h3local` | MiniMax H3 本機影片 | 64GB | 47GB | — | 授權排除美、歐盟、英、南韓；要標示 AI 生成 |
| `h3motion` | 上游的舞蹈與打鬥白模（單人或多人）、動作 LoRA、換角色 LoRA | 64GB | 8.3GB | `h3local` | 依各模型卡 |
| `h3facerefine` | 上游的遠景小臉修補 | 64GB | 23.5GB | `h3local` | 同 H3；ultralytics 是 AGPL-3.0 |
| `vcswap` | 上游的台詞換字；也是一個指令做片時的聽寫與對齊環境 | — | 約 1.2GB，第一次跑另下載 1.26GB | `breezyvoice`、`separator`、`ming` | 換字不可以（對齊模型 CC-BY-NC） |
| `loratrain` | 角色 LoRA 訓練（AI Toolkit） | 跟 `qwenimage` 一樣 | 3GB，另佔 14GB 硬碟 | `qwenimage` | 不可以 |

建議安裝順序（先小後大，前面的元件後面會用到）：

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" detect
python3 "$K" install sfx separator blender breezyvoice ming     # 小的先裝，ming 只限 Apple Silicon
python3 "$K" install qwenimage                                   # 每個大元件先不加 --yes：只列下載量與授權
python3 "$K" install qwenimage --yes                             # 使用者同意後才加
# 其餘照需要：breezetts、music3、yue2、acestep、qwenedit、upscale、h3local → h3motion、h3facerefine、vcswap、loratrain
python3 "$K" status
```

- 前置：Item 34 的 `uv` 與 FFmpeg、Git、Homebrew；`upscale` 另要 Xcode 命令列工具（`xcode-select --install`）與 `brew install cmake`。
- 硬碟：十四個全部裝完約 280GB（作者電腦實測：H3 含附加元件約 75GB、本機改圖與生圖合計約 60GB、ACE-Step 約 37GB、Drama 3 約 22GB）。每個元件開始前會檢查剩餘空間。
- 上游工具：`h3local` 會用 sparse clone 抓上游 `tools/` 與 `setup/`，之後 `h3_upstream.py`（H3 工具）與 `vc_swap_mac.py`（換字）原封不動地執行上游程式，送出前才換成 Mac 能跑的模型與節點。
- **一個指令做整支片或整場饒舌對決**：`film_mac.py run <資料夾>` 原封不動地跑上游的 `make_film.py`／`make_battle.py`，只把只能在 NVIDIA 上跑的工具換成這台的元件（`film_mac.py check` 列出還缺哪個元件，`new` 從上游範本開新資料夾）；實測三鏡短片 39 分鐘跑完 11 個階段，饒舌對決迷你場（兩人各 4 句、21 鏡、拍 3 鏡）13 個階段實際運算約 1 小時。
- 怎麼用、實測數字、踩坑：skill 的 `references/film-mac.md`（一個指令做片）、`references/components.md`（各元件）與 `references/h3-local.md`（本機 H3 與上游 H3 工具）；整支短片的順序在 Item 50 的〈Apple Silicon Mac 本機做片〉。

### Mac 本機元件的踩坑

- **H3 的 GGUF**：unsloth 的 GGUF 是 stable-diffusion.cpp 格式，ComfyUI-GGUF 讀不了，`h3_gguf_patch.py` 在 `loader.py` 加四處修補；寬高要是 32 的倍數（768×432 會失敗）。
- **ComfyUI 核心節點在 MPS**：MoGe 的抗鋸齒縮放沒有半精度版本、MoGe 被放在 CPU（一格 12 分鐘以上）、SAM 3D Body 要 float64 又會在 bf16 撞 Metal 斷言讓 ComfyUI 中止；`comfy_mac_compat.py` 在啟動時修補，裝在 `custom_nodes/media_kit_mac_compat`。
- **上游工具寫死 8188 埠與 NVIDIA 權重**：`h3_upstream.py` 攔下送給 ComfyUI 的節點圖，換成 GGUF、拿掉 NVIDIA 注意力節點，把 8188 導到本機的 8189。
- **FaceRefine 的檔案路由**：預設能讀任何路徑，`h3_local.py` 啟動 ComfyUI 時一律限制在 ComfyUI 資料夾內。
- **台詞換字**：參考音逐字稿和要念的句子一樣時 Ming 會立刻收尾；新版 torchaudio 少了 `set_audio_backend` 與內建讀寫、新版 PyAV 和 faster-whisper 讀檔不合，`vc_swap_mac.py` 只在子程序裡補上，不改上游也不動其他元件的環境。
- **角色 LoRA**：AI Toolkit 的 Qwen-Image 2.1 只有讀單一檔案時才轉換鍵名，所以安裝時把 transformer 分片合成一個檔；用 LoRA 生圖時不要烘進模型（`--no-bake-lora`），不然只留約 29% 的更新。
- **放大**：H3 的 mp4 給 vpipe 前要先轉成標準 H.264（不然格數變兩倍）；vpipe 的模型登記在執行資料夾的 `data.mdb`，一律從 `flashvsr/` 執行。
- **YuE2**：權重資料夾只能有清單上的檔，用硬連結另建 `converted/`；遇到 `PYTORCH_ENABLE_MPS_FALLBACK=1` 會拒絕執行（H3 要這個變數），`media_kit.py` 啟動 YuE2 前會拿掉。
- **BreezyVoice 路線**：上游 `breezyvoice_batch.py` 在 `AI_ROOT/BreezyVoice/code` 執行，`film_mac.py` 用連結把這台的 `breezyvoice` 元件接成那個樣子；上游 `gen_voice.py` 從 PATH 找 `edge-tts`，所以另開一個只放它的資料夾加到 PATH 最前面（放 `python` 的 `voice-bin` 不能進 PATH）。
- **Ming 分段**：mlx-audio 的 Ming 每 24 字切一段生成，段尾的字會被收短（對決 DJ「…微積分？」的「分」，聽寫認得出、人耳聽得出較短）；上游節點用參考音或內建聲音時 50 字才切，`ming_tts.py` 已照上游。
- **一個指令做片**：上游程式在 `AI_TOOLS` 找工具、用 `PY_VOICE` 跑聽寫、在 Python 旁邊找 `audio-separator`，`film_mac.py` 用一個工具覆蓋資料夾（上游工具連結＋七支 Mac 版）、一份只在子程序生效的 `sitecustomize.py`（H3 節點圖改寫、faster-whisper 改 turbo＋CPU、torchaudio 相容）處理；聽寫照上游走 faster-whisper（和 openai-whisper 實測結果一樣）。

## 安裝後的驗證

```bash
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" status
```

預期四個元件都顯示「已安裝」，BreezyVoice 有試念檔路徑。再到 Agent 對話試：「用 `$media-asset-kit` 幫我找一個關門的音效」，Agent 應該執行 `media_kit.py sfx 門` 並列出檔案路徑。

## 三 Agent adapter

- 共用步驟：三個 Agent 都只呼叫 skill 的三支腳本；runtime 共用 `MEDIA_KIT_HOME`，不各自安裝。
- Codex adapter：sandbox 要能寫 `MEDIA_KIT_HOME`、`~/.cache/uv`、`~/.cache/huggingface`，並連 github.com、huggingface.co、pypi.org、api.minimax.io；安裝、分離、配音都是長時間工作，用背景執行並檢查輸出檔。
- Claude adapter：用 Bash 執行，長時間工作放背景，完成通知回來再讀結果。
- AntiGravity adapter：用終端機工具執行同樣的指令。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回對話；MiniMax 金鑰一律由使用者本人儲存。
- 驗證：`media_kit.py status` 與 `minimax_h3.py key-check`。

## 整合報告

### 已讀來源

| 來源 | 用在哪 | 讀取版本 |
| :-- | :-- | :-- |
| shanshiba-workflow（Item 50 的上游）`sfx/` 與 BreezyVoice 批次腳本 | 音效庫、台灣讀音表 | `c7c706e`（2026-10-07） |
| `mtkresearch/BreezyVoice`、Hugging Face `MediaTek-Research/BreezyVoice-300M` | BreezyVoice 程式與權重 | `d592c9d`／`e33b502` |
| `python-audio-separator`、UVR 模型庫 | 人聲分離 | 0.47.0；模型 SHA-256 `5b84f37e…` |
| MiniMax 開放平台文件 | 影片生成 V2、檔案上傳、價格 | 2026-10-10 |

### 採用與改寫

| 上游內容 | 本 Item 怎麼處理 |
| :-- | :-- |
| `sfx/` 58 個 Freesound CC0 音檔 | 原檔照搬（CC0），安裝時逐檔比對 `manifest.json` 的大小；說明重寫 |
| BreezyVoice 官方安裝（Linux、Python 3.10、WeTextProcessing） | 改成跨平台：Python 3.12、文字正規化用直通替身、只下載推論用的 8 個權重檔 |
| 上游的 BreezyVoice 批次腳本（Windows 寫死路徑、需要 CUDA） | 重寫成 `breezyvoice_tts.py`：CPU／CUDA 都能跑、單句或批次、可指定幾個 seed；台灣讀音表依 MIT 署名沿用 |
| audio-separator 自帶的模型下載 | 改由安裝器續傳下載並驗證 SHA-256，GitHub 太慢時改 Hugging Face 鏡像 |
| MiniMax 官方範例 | 寫成 `minimax_h3.py`：送出前檢查所有限制、先估價、`--yes` 才送、預算上限、斷線可接回、本機檔自動內嵌或上傳 |
| Item 50 的鏡頭規格與官方提示詞格式 | `minimax_h3.py run --shot` 直接載入上游 `h3_shot.py` 的 `build_prompt`／`lint`，不重抄提示詞規則 |

改寫過的說明文字用改寫比對腳本對上游文件與 MiniMax 文件檢查過，沒有任何一段 40 字以上相同。

### 與本套設定既有規則的接法

- **影片工具評估**：catalog 新增五列（見上方），以後規劃影片都要逐列評估；範例評估與驗證腳本同步更新。
- **花費**：MiniMax 屬於付費外部服務，Agent 一定先給估價、拿到使用者同意才加 `--yes`；單次預設上限 US$2。
- **語音**：一般 TTS 規則不變。BreezyVoice 只用在角色台詞或使用者明確指定；參考聲音要有使用權，真人要本人同意；本人聲音走全域克隆路線。
- **上傳**：MiniMax 會上傳提示詞與輸入素材，機密內容不用。
- **Item 50**：`local-ai-short-film` 升到 0.4.0，參考副本的電腦改指向本 Item 的雲端路線。

### 作者電腦的安裝結果（2026-10-10）

作者測試機是 Apple M2、8GB 記憶體、沒有 NVIDIA 顯卡，安裝前家目錄剩約 19GB。

| 元件 | 結果 | 占用 |
| :-- | :-- | :-- |
| 音效庫 | 從 Item 50 的參考副本複製 58 檔，大小與 manifest 全部一致 | 20MB |
| 人聲分離 | audio-separator 0.47.0；模型從 GitHub 抓到約 20MB 後改由 Hugging Face 鏡像續傳，SHA-256 與鏡像公布值一致；Torch 使用 Apple 晶片 MPS | 1.5GB |
| BreezyVoice | Python 3.12；試念「今天天氣真好，我們去公園散步。」4.23 秒，合成 319 秒（第一次載入含下載注音模型 196 秒）；Groq 聽寫內容一字不差 | 4.0GB |
| Blender | Homebrew cask，5.2 LTS | 0.9GB |
| MiniMax H3 | 離線測試：估價、沒有 `--yes` 不送出、參數與檔案限制、預算上限、鏡頭規格兩種模式都正確；沒有金鑰，未實際呼叫付費 API | — |

人聲分離速度（15 秒片段）：預設約 300 秒，`--fast` 約 75–90 秒；兩者輸出相差約 35dB，人聲加伴奏與原曲的誤差約 -72dB（先把原曲轉成 44.1kHz 再比）。

另外用一個沒看過開發過程的新 Agent 只讀 skill 做三個請求：找關門音效、生成一支 5 秒 H3 影片、把 15 秒的歌做成伴奏。音效那題找到兩個關門聲；H3 那題先查到沒有金鑰、停在估價（US$0.40）、沒有送出；伴奏那題自己選了 `--fast`，86 秒完成。它回報的十個疑點中，真正的問題已修正：用「關門」搜不到（現在含分類名的說法也找得到）、沒有金鑰時估價畫面沒提醒、配音預設只做 1 個版本（改 2）、單鏡生成要不要先做工具評估沒寫清楚（依全域規則，第一次 `--yes` 前要有通過驗證的評估）、直接寫提示詞沒有指引、`--single` 是否較快（實測不會）。

## 授權

- 三支腳本與 skill 結構：本 LazyPack 作者撰寫；`breezyvoice_tts.py` 的台灣讀音表參考 shanshiba-workflow（MIT，© 2026 山獅霸的多重宇宙 mathruffian-dot），授權全文在 skill 的 `references/components.md`。
- 音效：Freesound CC0 1.0，可商用、不必標示。
- audio-separator：MIT；BS-RoFormer 權重沒有標示授權，只從原始來源下載、不轉散布，公開營利使用前自行評估。
- BreezyVoice 程式與權重：Apache-2.0。
- MiniMax H3：依 MiniMax 平台服務條款；公開內容要標示 AI 生成。
- Blender：GPL，只約束程式本身。

## 移除

- skill：把 `{{SYNC_ROOT}}/skills/media-asset-kit` 移到垃圾桶。
- runtime：把 `MEDIA_KIT_HOME` 移到垃圾桶。
- Blender：macOS `brew uninstall --cask blender`；Windows 從「應用程式」移除。
- MiniMax 金鑰：刪除 `~/.codex/secrets/minimax_api_key`，並到 MiniMax 後台停用該金鑰。

## 踩坑修正

- **audio-separator 少列相依套件**：0.47.0 會 import `audioread` 卻沒宣告，安裝時一併裝上。
- **人聲分離模型下載中斷留下壞檔**：audio-separator 看到檔案存在就直接載入。安裝器改自己續傳並驗證大小與 SHA-256，`status` 只認安裝紀錄裡的大小。
- **GitHub release 下載極慢**：作者網路實測約 40KB/s（Hugging Face 同時段約 2–8MB/s）。同一個模型檔在三個 Hugging Face 倉庫的大小與 SHA-256 都一致；安裝器在 GitHub 一分鐘低於 100KB/s 時自動換鏡像續傳，並在安裝當下讀取鏡像公布的大小與 SHA-256 驗證（不寫死雜湊，符合 LazyPack 不鎖版本的規則）。
- **BreezyVoice 在 macOS 27 載不起來**：Python 3.10 最高只能裝 scipy 1.15.3，它的編譯檔被新版系統載入器拒絕；改用 Python 3.12（scipy 1.18）正常。
- **BreezyVoice 少列相依套件**：除了官方清單，執行時還需要 `gdown`、`pyarrow`、`wget`（設定檔會載入訓練用的模組），安裝器已補上。
- **torchaudio 2.9 以後拿掉 `set_audio_backend`**：BreezyVoice 的資料處理模組一載入就呼叫它；執行程式補一個空函式，不改上游程式碼。
- **g2pw 宣告的 transformers 舊版裝不起來**：`g2pw` 用 `--no-deps` 安裝，執行時用目前版本。
- **人聲分離在 8GB 的 Mac 很慢**：預設 8 次重疊，15 秒片段約 300 秒；`stems --fast` 改 2 次重疊約 75–90 秒，結果和預設相差約 35dB；`--single` 不會變快。輸出固定 44.1kHz，混進 48kHz 影片時再轉。
- **雲端 H3 首幀與參考聲音二選一**：`minimax_h3.py` 依鏡頭內容自動選模式，並只把真的送出的素材寫進提示詞。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`video-tool-evaluation`、`media-asset-kit`。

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

- STT formal order: Groq `whisper-large-v3-turbo` → WhisperX `large-v3-turbo`
  → faster-whisper `large-v3-turbo` → MacWhisper; two or more speakers skip Groq
  and use WhisperX with speaker labels (`stt-whisperx`). whisper.cpp is explicit
  quick preview only.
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
| stt-whisperx | WhisperX large-v3-turbo | fallback | It is the first local formal transcript when Groq cannot be used, with word alignment on this Mac. | Run `install_whisperx.sh --check` first; the single-speaker talk needs no `--speakers on`, and the fallback reason is reported. |
| stt-faster-whisper | faster-whisper large-v3-turbo | fallback | It provides the local formal transcript when Groq and WhisperX cannot be used. | Confirm the local model footprint before first download and report the fallback reason and elapsed time. |
| stt-whisper-cpp | whisper.cpp preview | not-needed | This job requires a final-quality transcript rather than an explicitly requested rapid preview. | Use only if the user asks for quick preview; never let it replace the formal local fallback silently. |
| stt-macwhisper | MacWhisper | fallback | It remains the final Whisper comparison route if Groq, WhisperX and faster-whisper cannot deliver usable timestamps. | Verify installed CLI entitlement and validate SRT timecodes before accepting its output. |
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
| exclude-openai-whisper | openai-whisper and OpenAI API exclusion | excluded | These routes duplicate the approved Groq, WhisperX and faster-whisper stack without a project benefit. | Use them only for an explicit, separately approved comparison and record the resulting cost or model download. |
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
| `stt-whisperx` | Formal STT second choice (first local fallback) and the route for two or more speakers: WhisperX `large-v3-turbo` through `whisperx-python` (`transcribe_preferred.py --engine whisperx`, `--speakers on`); assess the shared runtime (`install_whisperx.sh --check`), the 1.2 GB alignment model download, and the Hugging Face token for speaker labels. Optional row: missing counts as `excluded`, so evaluations written before 2026-12-15 stay valid; new evaluations list it. |
| `stt-faster-whisper` | Formal local fallback after WhisperX: faster-whisper `large-v3-turbo`; assess local model size, speed, and compute. |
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
| `paid-hyperframes-auto` | HyperFrames `auto` (`read`, `parts`, `place`, `run`, …): turns a talking-head clip into a plan of on-screen effects written into `index.html`. `auto read` sends the clip's audio to HeyGen for a transcript when no transcript sits beside it, and `auto run` calls the HeyGen Auto service and the cut-outs on the person's plan, so it uploads and is billed. Default `excluded`; captions and emphasis come from the local routes (`stt-groq`/`stt-whisperx`/`stt-faster-whisper`, `caption-hyperframes-dynamic`, hand-placed effects). `selected` only after the person explicitly approves the upload and the cost, recorded in this row. |

### Upstream HyperFrames skills not installed (account, paid or overlapping)

| route_id | Tool or decision to assess |
|---|---|
| `account-hyperframes-media-use` | Upstream HyperFrames `media-use` skill (not installed): `media-use resolve`/`generate` for the HeyGen music catalog, asset search, generated images, HeyGen voices, avatar video, HeyGen transcription and video cutouts. Needs a HeyGen sign-in (`hyperframes auth login`), spends HyperFrames credits and uploads prompts and media. Default `excluded`, since the local routes cover the job (`voice-female-route`/`voice-male-route`, `stt-groq`/`stt-whisperx`/`stt-faster-whisper`, `asset-background-removal`, `asset-sfx-cc0`, `hyperframes` `references/media-local.md`); `selected` only after the person explicitly approves the account, the credit cost and the upload, recorded in this row. Installing the skill is a maintainer decision, never a `skills update`. |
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
    "stt-whisperx",   # 2026-12-15: second formal STT route; optional so earlier evaluations stay valid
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

# ---- media-asset-kit ----
mkdir -p "{{SYNC_ROOT}}/skills/media-asset-kit"
# media-asset-kit/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/SKILL.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SKILL_MD_0E95F5A366'
---
name: media-asset-kit
description: "觸發：找音效、影片去人聲、分離人聲伴奏、AI 唱詞歌、MiniMax H3 雲端影片、BreezyVoice／Ming／Drama 3 本機配音、Mac 本機生圖改圖、Blender 預演。"
metadata:
  short-description: "CC0 音效、去人聲底軌、人聲分離、唱詞歌選路、H3 雲端影片、本機配音、本機生圖改圖、Blender"
  version: "0.27.0"
  last-updated: "2026-12-15"
---

# 影音素材工具箱

十九個做影片、做聲音、生圖改圖時用得到的元件，裝一次之後任何專案都能叫用。沒有 NVIDIA 顯卡的電腦（例如 Mac）也能用；需要大顯卡的部分改走 MiniMax 雲端。

| 元件 | 做什麼 | 本機／雲端 |
| :-- | :-- | :-- |
| CC0 音效庫 | 58 個真實錄音（腳步、門、紙、球、歡呼、環境音…），可商用、不必標示 | 本機，約 20MB |
| 人聲／伴奏分離 | 把歌或錄音拆成人聲與伴奏兩軌（BS-RoFormer）；影片去人聲時做出不忽大忽小的背景底軌 | 本機，約 1.5GB |
| MiniMax H3 | 文字、首幀、首尾幀或參考圖＋參考聲音生成 4–15 秒影片；768P 可再重製成 2K | 雲端，按秒計費 |
| MiniMax H3 本機版 | 首幀＋參考圖＋參考聲音生成有聲影片，預設上游的 DMAD 4 步；給短劇在 Mac 上一鏡一鏡拍 | 本機，約 47GB，**只限 Apple Silicon Mac、統一記憶體 64GB** |
| BreezyVoice | 用一段參考聲音念新的台詞，台灣國語腔，可用注音修正讀音 | 本機，約 4GB，CPU 也能跑但很慢 |
| Ming 3.0 | 用內建聲音或一段參考聲音念台詞（中國口音），很快 | 本機，約 2GB，**只限 Apple Silicon Mac** |
| Fish Audio Drama 3 | 用一段參考聲音念台詞，可以加 `[語氣溫柔]` 這類表演指示；繁體直接念 | 本機，約 24GB，**只限 Apple Silicon Mac、統一記憶體 48GB 以上** |
| Breeze TTS 2 | 用文字描述設計角色參考音（台灣國語），給短劇的 H3 當角色聲音；**權重與產出都不能商用** | 本機，約 7GB，**只限 Apple Silicon Mac** |
| MiniMax Music 3 | 純器樂配樂（照上游，不用來唱詞歌）；公開要標示是 AI 生成，營利作品另要標示「MiniMax-Music3」 | 本機，約 14GB，**只限 Apple Silicon Mac、統一記憶體 32GB 以上** |
| YuE2 | 照歌詞唱出整首歌（社群 MLX 移植版 mlx-Yue，參數照上游 14 版），權重 CC BY-NC **不能商用** | 本機，約 10GB，**只限 Apple Silicon Mac、統一記憶體 32GB 以上** |
| ACE-Step 1.5 | 照歌詞唱出整首歌（XL turbo），MIT 可商用 | 本機，約 30–38GB，**只限 Apple Silicon Mac、統一記憶體 32GB 以上** |
| 本機改圖 | 照中文指令修改一張圖（Qwen-Image-Edit-2511），圖不離開這台電腦；給 `image-generator` 用 | 本機，約 30GB，**只限 Apple Silicon Mac、統一記憶體 48GB 以上** |
| 本機生圖 | 從文字畫新圖（Qwen-Image 2.1），提示詞不離開這台電腦；**不能商用**；給 `image-generator` 與短劇補圖用 | 本機，約 33GB，**只限 Apple Silicon Mac、統一記憶體 48GB 以上** |
| 影片放大 | 放到 1080p：近景、中景用 Apple 內建放大（不改表演），全景、舞蹈用 FlashVSR+ 2 倍（較銳利） | 本機，約 13GB＋從原始碼編譯，**只限 Apple Silicon Mac、macOS 26 以上** |
| Blender | 3D 預演、場景與 3D 素材 | 本機，約 1GB |

另附 **AI 唱詞歌**的選路說明（有 Suno：Kie.ai API → 沒有 key 且是付費方案時 Agent 代操作 Suno 網頁；沒有 Suno 或只有免費方案：不營利用 YuE2、要營利用 ACE-Step 1.5 XL）。Kie.ai 用 `scripts/kie_suno.py`；有 NVIDIA 的電腦，開源模型跑在 `local-ai-short-film` 的上游副本裡；Apple Silicon Mac 的 YuE2 與 ACE-Step 是本工具箱的 `yue2`、`acestep` 元件（`media_kit.py song --engine yue2|acestep`）。MiniMax Music 3 照上游只做純器樂配樂（`media_kit.py score`），不用來唱詞歌。見 [references/song-vocals.md](references/song-vocals.md)。

## 什麼時候用

- 片子需要真實音效、要找某種聲音素材。
- 要做卡拉 OK 版、從歌裡拿掉人聲、或從錄音裡拆出乾淨人聲。
- 影片或節目片段要去人聲、留下配樂與音效（接演、換聲配音、對嘴排練、重配旁白），或只保留其中一個角色的聲音：照 [references/dialogue-bed.md](references/dialogue-bed.md)。
- 要一首有人唱出歌詞的歌，手上卻沒有（歌詞 MV、饒舌對決、片尾曲）：照 [references/song-vocals.md](references/song-vocals.md) 選路。
- 要生成一段 AI 影片，或把 `local-ai-short-film` 的鏡頭改在雲端生成（這台沒有符合需求的顯卡時）。統一記憶體 64GB 的 Apple Silicon Mac 可以改用本機 H3（`h3local`，不花錢、素材不上傳）；上游的舞蹈白模、換角色、遠景小臉修補也能在這台跑（`h3motion`、`h3facerefine`）。
- 台詞送進 Ming、BreezyVoice、Drama 3 之前要避開常念錯的字：三支程式會自動套用 `scripts/pron_rules.json` 裡標 `auto` 的換字（依引擎分類）；`media_kit.py pron --engine <引擎> --text "…"` 只印出換字結果、不合成。規則與分類見 [references/pronunciation-rules.md](references/pronunciation-rules.md)。
- 本機 H3 拍不好的複雜動作鏡，使用者願意付費改送雲端 Seedance 2.5（Kie.ai）：`scripts/kie_video.py`，需付費、需帳號，見 [references/paid-cloud-video.md](references/paid-cloud-video.md)；MAGI-2 目前沒有轉接程式。
- 成片裡念錯一兩個字、不想重拍（Apple Silicon Mac）：上游 `vc_swap.py` 經本工具箱的 `vcswap` 換字，見 [references/components.md](references/components.md)〈台詞換字〉。
- 要在 Apple Silicon Mac 用一個指令做完整支短片或一場饒舌對決（上游的 `make_film.py`／`make_battle.py` 原封不動地跑，照上游的人工關卡分段、每一關跑上游規定的自審）：`scripts/film_mac.py`，見 [references/film-mac.md](references/film-mac.md)。
- 要在有 GPU 的電腦裝 BreezyVoice：它是 `voice-reply` 旁白與克隆路線的第二個引擎（本工具箱的 `tts` 是預設 runner），也是 `local-ai-short-film` 上游念錯單句的備案。
- 要在 Apple Silicon Mac 裝 Ming 3.0：它是 `voice-reply` 旁白與克隆路線的第一個引擎，本工具箱的 `ming` 是 Mac 上的預設 runner。
- 要在 Apple Silicon Mac 裝 Fish Audio Drama 3：`voice-reply --engine drama3 --drama3-backend local` 在這台設成 `mlx` 時呼叫本工具箱的 `drama3`（使用者點名 Drama 3 才用）。
- 要在 Apple Silicon Mac 替短劇角色設計參考音（上游 `voices` 階段的做法，給 H3 自己念台詞用）：本工具箱的 `voice-design`。
- 要在 Apple Silicon Mac 用 MiniMax Music 3 做純器樂配樂：`code-animation-video` 沒有音訊時優先用它（2026-11-26 決定），其他場合是使用者從 `knowledge/music-generation-options.md` 的方案表選了它；都用本工具箱的 `score`。
- 要在 Apple Silicon Mac 本機改一張圖（Agent 沒有內建改圖工具，或照片不能上傳）：由 `image-generator` 的本機改圖路線呼叫本工具箱的 `edit`。
- 要在 Apple Silicon Mac 本機從文字畫新圖（內容不能上傳、Codex 與 Gemini 都畫不出來，或短劇補兩者沒畫出來的定妝照與場景母版；生圖路線是 Codex → Gemini → 本機 Qwen，往下一個換之前先問使用者）：本工具箱的 `image`。
- 要把 AI 短片（H3）的鏡頭放大到 1080p，這台是 Apple Silicon Mac：本工具箱的 `upscale`（NVIDIA 電腦照上游的 RTX VSR／FlashVSR）。
- 難拍的鏡頭先用 Blender 排位置與運鏡（使用者說「布置圖」「鎖座位」「排鏡位」「blockout」「提示詞包」「預演」也是這一項，照上游 blender-previs 子技能做；逐鏡布置圖拼總覽用 `scripts/layout_sheet.py`）。

## 什麼時候不要用

- 一般旁白、語音回覆、角色台詞：經 `voice-reply`（旁白與台詞加 `--use narration`），不直接呼叫本工具箱的 `tts`（`drama3` 也一樣：點名 Drama 3 時走 `voice-reply --engine drama3 --drama3-backend local`）；BreezyVoice 會不會上場由那台電腦的 `engines.json` 決定，順序見 `knowledge/聲音生成路由.md`。
- 使用者本人的聲音：走 `voice-reply --breeze-profile <name>`（全域克隆路線，BreezyVoice 克隆由 voice-reply 檢查 `local_clone_consent` 後呼叫本工具箱），不直接拿本人錄音跑本工具箱的 `tts`（例外：`local-ai-short-film` 有工具照上游時，BreezyVoice 備案在上游 runtime 或 Colab 裡跑，本人同意的錄音可以當角色參考音；那不經本工具箱）。
- 機密或不能上傳的內容：不用 MiniMax（會上傳提示詞與素材）。
- 有 Google AI 方案或 Colab 單元、要照原流程把整支短劇做完：用 `local-ai-short-film` 的 Colab 模式（同一套參考圖鎖住角色長相，配音、配樂也在雲端），不是一鏡一鏡用 MiniMax API。
- 剪接、字幕、去靜音、包裝：用 `video-processing-automation`；HTML 動畫或歌詞 MV：用 `code-animation-video`。
- 要 9:16 直式：不自動裁切或改構圖，使用者明確要求才規劃。

## 需要的輸入

- 音效：一個描述（中英文都可以）或分類。
- 人聲分離：一個音檔或影片的聲音軌。
- MiniMax：提示詞；選用首幀／尾幀圖、參考圖、參考影片、參考聲音；長度與解析度；**使用者確認過的預算**。
- BreezyVoice：要念的台詞、一段 3–10 秒的參考聲音，以及那段聲音**一字不差**的逐字稿；參考聲音的使用權。
- 唱詞歌（Mac 的 YuE2 或 ACE-Step）：歌詞檔（方括號段落標籤）、英文風格標籤、營利與否；ACE-Step 另要歌長秒數，選用 BPM 與調性；YuE2 的秒數是上限（預設 150），BPM 放在標籤最後。
- 配樂（Mac 的 Music 3）：曲風、情緒走向與配器（英文較穩）、這段需要的秒數；選用 BPM 與調性；會不會公開（公開要標示 AI 生成）。使用者說不出想要的感覺、改給一段喜歡的參考音樂時，先用 `ref_music_profile.py` 聽那段，把它印出的 `STYLE` 當曲風初稿；`KEY` 只有在沒標 `unclear` 時才填 `--key`（不到四個不同的音〔單獨一個和弦不算調性〕、聽不出三度音或信心低時都會標 unclear；同一組音的關係大小調常常分數很近，輸出會一起列出，分數接近時 `STYLE` 不寫大調／小調的情緒字）。`STYLE` 刻意不寫快慢：速度常被估成感覺的一半或兩倍，它會列出候選，請使用者聽過再用它給的整數填 `--bpm`。

## 安裝（共用步驟）

前置工具：`git`、`uv`、`ffmpeg`（LazyPack Item 34 會裝）；macOS 裝 Blender 需要 Homebrew，Windows 需要 winget。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" detect                          # 只看，不寫任何東西
python3 "$K" install all --dry-run           # 看會裝什麼、裝到哪
python3 "$K" install sfx separator blender   # 小的先裝
python3 "$K" install breezyvoice             # 最大，裝完會自己試念一句
python3 "$K" install ming                    # 只限 Apple Silicon Mac，約 2GB，裝完試念一句
python3 "$K" install drama3                  # 只限 Apple Silicon Mac、48GB 以上；先只列下載量（約 24GB），同意後加 --yes，裝完試念一句
python3 "$K" install breezetts               # 角色參考音設計（Breeze TTS 2，不能商用），只限 Apple Silicon Mac；先只列下載量（約 7GB），同意後加 --yes
python3 "$K" install music3                  # 只限 Apple Silicon Mac；先只列下載量（約 14GB），同意後加 --yes，裝完試做 10 秒純器樂；只做配樂
python3 "$K" install yue2                    # 只限 Apple Silicon Mac、32GB 以上；只列下載量（約 10GB），同意後加 --yes，裝完試唱 15 秒；不營利的歌才用
python3 "$K" install acestep                 # 只限 Apple Silicon Mac；只列下載量（約 30–38GB），使用者同意後加 --yes，裝完試唱
python3 "$K" install qwenedit                # 本機改圖，只限 Apple Silicon Mac；同樣先只列下載量（約 30GB），同意後加 --yes
python3 "$K" install qwenimage               # 本機生圖（Qwen-Image 2.1，不能商用），只限 Apple Silicon Mac；先只列下載量（約 33GB），同意後加 --yes
python3 "$K" install h3local                 # 本機 H3，只限 Apple Silicon Mac、64GB；先只列下載量（約 47GB），同意後加 --yes，裝完試做 1 秒
python3 "$K" install h3motion                # H3 附加：舞蹈與打鬥白模（單人或多人）、動作 LoRA、換角色 LoRA（約 8.3GB，照上游下載清單）；要先有 h3local；同意後加 --yes
python3 "$K" install h3facerefine            # H3 附加：遠景小臉修補（約 23.5GB）；要先有 h3local；同意後加 --yes
python3 "$K" install vcswap                  # 台詞換字（約 1.2GB 套件，第一次跑另下載 MMS_FA 1.26GB、不能營利）；要先有 breezyvoice、separator、ming；缺套件或檔案不完整時同意後加 --yes，只更新不用
python3 "$K" install loratrain               # 角色 LoRA 訓練（AI Toolkit 約 3GB，另把 Qwen-Image 2.1 合成單檔多佔 14GB）；要先有 qwenimage；缺下載超過 0.5GB 或檔案不完整時同意後加 --yes，只更新不用
python3 "$K" install upscale                 # 影片放大，只限 Apple Silicon Mac、macOS 26 以上；先只列下載量（約 13GB），同意後加 --yes；要 Xcode 命令列工具與 brew 的 cmake、ffmpeg
python3 "$K" status
```

`{{SYNC_ROOT}}/skills` 就是各 Agent 的 skills 入口（例如 `~/.claude/skills`、`~/.codex/skills`），兩種寫法指向同一份。Windows 把 `python3` 換成 `py -3`。安裝位置是 `MEDIA_KIT_HOME`（預設 `$AGENT_DATA_HOME/media-asset-kit`），屬於每台機器可重生的資料，不放 Google Drive、Git 或 Obsidian。每個元件裝之前會先看硬碟夠不夠，不夠就停。各元件的細節、踩過的坑與版本策略在 [references/components.md](references/components.md)。

MiniMax 不用安裝，只要金鑰：使用者在 MiniMax 開放平台選「隨用隨付」、儲值、建立 API key 並複製後，執行 `python3 scripts/minimax_h3.py save-key --from-clipboard`，再 `key-check`（不扣款）。

## 日常用法

```bash
python3 "$K" sfx 關門                   # 找音效；含分類名的說法也找得到；--list-categories、--json
python3 "$K" stems song.mp3 --out stems   # 完整品質（預設）；輸出 *(Vocals)*.wav 與 *(Instrumental)*.wav（44.1kHz）；--fast 只用於快速試聽
python-tools-python "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/ref_music_profile.py" ref.mp3 --start 30 --duration 90   # 參考配樂特徵：速度（附候選與整數建議）、調性（附關係大小調）、明暗、低頻、音符密度、動態，最後一行 STYLE 是英文曲風關鍵字；只在本機分析，不上傳；--duration 最多 300 秒；--json
python-tools-python "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vocal_bed.py" --stems stems --out bed.wav --source song.mp3 --keep 43.45-58.55   # 影片去人聲底軌，見 references/dialogue-bed.md
python3 "$K" tts --text "連假要去哪裡？" --ref-audio ref.wav --ref-text "參考音逐字稿" --out line.wav   # 預設 2 個版本；給 voice-reply runner 與上游備案用，一般台詞走 voice-reply
python3 "$K" ming --text "今天的課程有3個重點。" --voice 灵楷 --out line.wav   # 或 --ref-audio 加 --ref-text，或 --instruct 用文字描述聲音；給 voice-reply runner 與試聽用，一般台詞走 voice-reply
python3 "$K" pron --engine ming --text "傍晚去採購松柏"   # 讀音換字試跑：印出送進引擎的文字，不合成；--list 列出這個引擎的規則
python3 "$K" drama3 --text "[語氣溫柔] 各位同學早安。" --ref-audio ref.wav --ref-text "參考音逐字稿" --out line.wav   # 給 voice-reply runner 與試聽用；點名 Drama 3 時走 voice-reply
python3 "$K" voice-design --film <短劇片資料夾>   # 照 film.json 每個角色的 voice_design／voice_sample 做 out/voice/ref_<角色>.wav；單段用 --description --text --out
python3 "$K" edit --image in.png --prompt "把背景換成教室，人物不變" --out out.png   # 本機改圖；照 image-generator〈本機改圖〉用
python3 "$K" image --prompt "Studio photo of ..., plain light grey background. No text." --width 1024 --height 1024 --out new.png   # 本機生圖（不能商用）；照 image-generator〈本機生圖〉用
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_local.py" --first-frame first.png --prompt-file shot.txt --secs 5 --out out/h3/S1   # 本機 H3，見 references/h3-local.md
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_upstream.py" make_whitemodel ref.mp4 --out wm.mp4 --size 672x384   # 上游工具原封不動在 Mac 跑（h3_shot、h3_edit、face_refine 同理）
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vc_swap_mac.py" job.json   # 台詞換字，job.json 照上游 vc_swap.py
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac.py" run <片或對決資料夾> [階段…] [--h3-size 672x384] [--ver N]   # 一個指令跑上游整支片／整場對決，每次跑到上游的下一個人工關卡、跑完那一關的自審就停（new 開新資料夾，check 看缺哪個元件，qa 重跑某一關的自審）
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_video.py" estimate out/h3/S07/spec.json   # Seedance 2.5 付費鏡估價（不連網）；submit --dry-run 只印出送出內容，--yes 要使用者同意、key 與工具評估
python-tools-python "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/cut_sheet.py" film.mp4 --edl out/post/edl.json   # 剪接點前後各 3 格並排圖，前後很像的切點（可能跳接）排前面；film_mac 剪接關卡會自動跑
python-tools-python "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/castcheck.py" out/chars --against <舊片>/out/chars   # 角色臉孔盤點：兩兩並排＋人工勾選；有 SFace 模型才量相似度；film_mac 定妝關卡會自動跑
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_subs.py" <片資料夾>   # 短片的上架字幕 youtube/<片名>.srt 與給 codex-review 的台詞字卡（從 out/post/edl.json）；人改過的 .srt 不覆蓋，要換加 --force
python3 "$K" lora-dataset --ref bust.png --trigger ya_local --desc "a Taiwanese young woman of about 20 ..." --out lora/ya_ds   # Codex 畫 12 張訓練圖（改用 Gemini 先問使用者），訓練前逐張看
python3 "$K" lora-train --dataset lora/ya_ds --name ya_local --out lora/ya --steps 800   # 512px 每步約 4 秒；之後 image --lora lora/ya/ya_local.safetensors
python3 "$K" upscale clip.mp4 --shot near --out clip_1080.mp4    # 近景、中景：Apple 內建放大；全景、舞蹈改 --shot wide（FlashVSR+ 2 倍）；聲音原樣保留
python3 "$K" song --engine yue2 --lyrics 歌詞.txt --style 風格.txt --out song   # Mac 的 YuE2（不營利），照上游 14 版：melody 規劃、預設 12 版、最長 150 秒；先照 song-vocals.md 選路
python3 "$K" song --engine acestep --lyrics 歌詞.txt --style 標籤.txt --secs 90 --bpm 100 --key "C Major" --out song   # Mac 的 ACE-Step（可營利），預設 4 版
python3 "$K" score --style "light playful school underscore. Arrangement: pizzicato strings, marimba" --secs 60 --bpm 108 --key "F major" --out bed   # Music 3 純器樂配樂：照上游做 3 版，挑人聲殘留最低的

H="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py"
python3 "$H" estimate --duration 6 --count 40            # 估整支片
python3 "$H" run --prompt "..." --first-frame kf.png --duration 6 --out shot01   # 先印估價，不送出
python3 "$H" run ... --yes                               # 使用者確認金額後才加；專案的 TOOL_EVALUATION.md 在別的資料夾時加 --tool-evaluation <路徑>
python3 "$H" run --shot spec.json --out S01 --yes        # local-ai-short-film 的鏡頭規格
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py" key-check   # 唱詞歌：有沒有 Kie.ai key（不扣點）；submit 生歌、replace 局部重唱都先估價
python3 "$H" regen --base-video shot01/clip.mp4 --prompt-file shot01/prompt.txt --first-frame kf.png --out shot01 --yes
```

MiniMax 的兩種模式、`--shot` 怎麼轉換、費用怎麼算、2K 重製，都在 [references/minimax-h3.md](references/minimax-h3.md)。

## 判斷與規則

- **花錢一定先問**：先跑 `minimax_h3.py key-check`，沒有金鑰就先請使用者建立，不要先談付費。`run／regen` 沒有 `--yes` 只會估價（exit 3）；把估價告訴使用者，拿到同意才加 `--yes`；單次超過 `--max-usd`（預設 US$2）會停。整支片先用 `estimate --count` 給總數，重抽要算進去（見 [references/minimax-h3.md](references/minimax-h3.md)〈費用〉）。
- **付費雲端影片（Seedance 2.5）**：`--yes` 只管會花錢的送出：`kie_video.py submit` 沒有 `--yes` 只估價（exit 3），`--dry-run` 只印出請求、不讀 key 也不連網；`poll` 不用 `--yes`，但會用 key 連網查已送出的任務、下載做好的片（不扣點）；加 `--yes` 前把每鏡秒數、點數與美元總額給使用者看並取得同意，程式還會依序擋沒有 key（exit 2）、工具評估沒有寫成 `selected` 的 `paid-seedance-kie` 列（選填列，缺列當 excluded；exit 6，會印出要加的那一列）、點數不夠（exit 1）。價格以 kie.ai 官方頁為準，細節見 [references/paid-cloud-video.md](references/paid-cloud-video.md)。
- **讀音換字**：`ming_tts.py`、`breezyvoice_tts.py`、`drama3_tts.py` 合成前套用 `pron_rules.json` 裡這個引擎的 `auto` 規則（只改送進模型的文字，參考音逐字稿不換，`MEDIA_KIT_PRON_RULES=0`／`false`／`off`／`no` 關掉）；`auto: false` 的只列成建議，由人看語境。**行為改變（0.25.0）**：使用者自己的 `$MEDIA_KIT_HOME/film-mac/pron_guard_rules.local.json` 以前只用在 `film_mac` 的讀音自審，現在標 `auto: true` 的條目也會在這三個引擎合成前自動換字。內建規則表壞掉時合成停下（不會沒換字就念）。`film_mac` 把同一份規則（只取短片會用到的引擎、一律不自動換）併進上游 `pron_guard` 的自審。
- **工具評估**：MiniMax 與 Kie.ai 會上傳素材又會花錢，依全域規則，第一次 `--yes` 之前要有通過 `validate_tool_evaluation.py` 的 `TOOL_EVALUATION.md`（同一個專案已有核准過的就沿用，不重做）；只估價不需要。程式會擋（`tool_eval_gate.py`）：`minimax_h3.py run／regen` 與 `kie_suno.py submit／replace` 加 `--yes` 時，從 `--out`（與 `--shot`、歌詞檔、任務檔）往上找這份檔案（找到專案根，也就是有 `AGENTS.md`、`.git` 或 `HANDOFF.md` 的那層就停，不撿上層別專案的），或用 `--tool-evaluation <檔案或資料夾>` 指定，跑共用驗證腳本，並要求 `gen-minimax-h3-cloud`（MiniMax）或 `audio-song-generation`（Kie.ai）那一列是 `selected` 或 `fallback`；不通過就 `STOP：` 並以 6 結束，不送出。用過的評估記在 `meta.json`／任務檔，`regen`、`replace` 自動沿用。不是影片工作的單首歌，`kie_suno.py` 加 `--not-for-video`。
- 雲端 H3 不能同時「固定首幀」又「照指定聲音對嘴」：要構圖準就用首幀模式（H3 自己念台詞），要聲音準就用參考模式（首幀改當參考圖）。首幀模式的鏡頭有台詞時先告知並詢問：那段聲音由 H3 生成，不受男聲／女聲路線控制。拿不定時先各做一鏡給使用者看。
- BreezyVoice 用在兩種情況：`voice-reply` 旁白與克隆路線在 `engines.json` 打開它的電腦上自動呼叫（使用者點名 BreezyVoice 時，在那台電腦用 `voice-reply --use narration --engine breezyvoice` 從它起跑）；`local-ai-short-film` 照上游時，H3 念錯、Ming 用不了或仍念錯的那幾句（通常由上游 runtime 或 Colab 自己跑；這條會把台詞送到微軟 Edge-TTS 做答案卷，Mac 的 `film_mac.py run` 要使用者這一片當次同意後加 `--allow-edge-tts`，營利作品一律擋，見 [references/film-mac.md](references/film-mac.md)）。參考聲音必須是有權使用的聲音；真人聲音要有本人同意。預設做 2 個版本讓人挑（Mac 上每個約 5 分鐘，先試一句再批次）。
- Ming 3.0 只在 Apple Silicon Mac 由本工具箱執行；`voice-reply` 在 `engines.json` 打開 `ming` 又沒填 `command` 時自動呼叫 `media_kit.py ming`。繁體字會念錯，`ming_tts.py` 送進模型前自動逐字轉簡體並把數字轉國字，字幕與原稿不動（細節見 [references/components.md](references/components.md)〈Ming 3.0〉）。內建聲音是中國口音，旁白要用哪一個由使用者試聽後挑選，寫進 `engines.json` 的 `ming.voices`；不替使用者決定。Ming 沒有台灣腔的內建聲音，所以 `voice-reply` 在 `engines.json` 設 `ask_ref: true` 的電腦上，每次用 Ming 生成前都會停下來（`stop=ref-ask`），先問使用者這次用哪一段台灣腔參考音（2026-11-26 決定）。`--instruct` 描述出來的聲音（聲音設計）只給 Ming 自己用：不當作其他模型（Drama 3、BreezyVoice）的參考音，也不存下來當預設，有需要時再重新生成，並且要使用者當次選它才用。
- Fish Audio Drama 3 只在 Apple Silicon Mac（統一記憶體 48GB 以上）由本工具箱執行；`voice-reply` 的本機 Drama 3 在 `drama3_voices.json` 設成 `mlx` 時呼叫 `media_kit.py drama3`，點名才用，不進預設路線。Drama 3 沒有台灣腔的內建聲音：`ask_ref: true` 的電腦每次生成前先問使用者用哪一段台灣腔參考音（`voice-reply --ref-set` 或 `--ref-audio`），不用固定的預設；參考聲音只用本人或已同意者的錄音，Ming 設計出來的聲音不能拿來當 Drama 3 的參考音（2026-11-26 決定）。繁體直接念、不轉簡體；裝好後離線執行；ACE-Step 伺服器開著時會停下來。授權是 Fish Audio Community License（年營收 50 萬美元以下可商用、要保留浮水印）。細節見 [references/components.md](references/components.md)〈Fish Audio Drama 3〉。
- 音效當提示音、和台詞放在一起時（原專案團隊公開教學影片的做法，當起點用）：短促的提示音比台詞早約 0.35 秒響起；尾音拖長的（例如「叮」）響起後至少等約 0.8 秒再開口。兩者疊在一起會蓋掉台詞的第一個音，片中 Boarding 就被聽成 Warding。調完要聽混好的版本。
- 音效庫只放 CC0；要新增檔案，先確認 Freesound 頁面標示 CC0，再把編號、網址、授權寫進 `manifest.json`。
- 人聲分離的模型授權未標示：自己用沒問題，公開營利作品裡用它分出來的軌道要先自行評估。
- 去人聲一律這樣做（2026-11-13 作者指定）：完整品質分離（不加 `--fast`）、全片只用同一條伴奏、要留的人聲從人聲軌依時間窗疊回、補回節目在說話時壓低的配樂（`vocal_bed.py --unduck`）。不在伴奏和原混音之間切換，也不用局部降音壓殘留。程序、參數、驗證與實測紀錄見 [references/dialogue-bed.md](references/dialogue-bed.md)。
- 唱詞歌：先問有沒有 Suno。有 Suno 時 `kie_suno.py key-check` 是 `KEY_OK` 就走 Kie.ai（送出前報點數、拿到同意才 `--yes`），沒有 key 時，付費方案才由 Agent 代操作 Suno 網頁（使用者先登入；免費方案下載數是 0，做出來拿不到檔案，當作沒有 Suno）。沒有 Suno、只有免費方案或使用者明講不用 Suno，再問會不會營利，不營利用 YuE2（CC BY-NC），要營利或分不清用 ACE-Step 1.5 XL（MIT）；不營利但這台跑不了 YuE2（例如使用者不同意下載）而 ACE-Step 能跑時，改用 ACE-Step 並在回報寫明原因。不自己從 Suno 換掉，Kie.ai 以外的 Suno 轉接服務不接。Apple Silicon Mac 用 `media_kit.py song --engine` 指定模型，不指定就停：`yue2` 是社群 MLX 移植版 mlx-Yue（2026-11-26 接上，Mac 不再算跑不了 YuE2），參數照上游 14 版；`acestep` 的伺服器自己開、做完自己關，固定用本機已有的 LM，不會再偷偷下載模型。MiniMax Music 3 不用在唱詞歌（2026-11-26 決定照上游）。細節見 [references/song-vocals.md](references/song-vocals.md)。
- Breeze TTS 2 只用在短劇的角色參考音（照上游 `voices` 階段：句子是角色的 `voice_sample`、描述是 `voice_design`、seed 用 `voice_<角色>`、預設 7，cfg 4）。`voice_design` 要寫明性別與年齡，沒寫就停下來問（`voice-design` 與 `film_mac.py` 的參考音階段都會以 `STOP：` 擋下）。設計出來的聲音由使用者試聽決定，不替使用者挑；不拿它當 Ming、Drama 3 或 `voice-reply` 旁白的參考音（2026-11-26 決定）。這段錄音之後若要當 BreezyVoice 的參考，內容要和 `voice_sample` 一字不差，聽寫念歪就換 seed（film.json `seeds` 加 `voice_<角色>`）刪檔重做。授權：權重與產出都只限研究與非商業使用，也不能拿產出訓練其他模型；營利作品改用本人同意、自己有權利的錄音。
- MiniMax Music 3 只做純器樂配樂（照上游 `music_scenes.py`）：`media_kit.py score` 的歌詞欄放約 14 個 `[Instrumental]` 標籤、caption 寫明不要人聲，做 3 版後用人聲分離挑人聲殘留最低的那版（夾著像人聲的長音會蓋過台詞）；比需要的短時由後製循環接上。`code-animation-video` 沒有音訊時優先用它，不能用（不是 Apple Silicon Mac 又沒有上游 runtime、沒裝且使用者不同意下載、記憶體不夠）才用自己的 `synth_score.py`（2026-11-26 決定）；其他場合照 `knowledge/music-generation-options.md` 的方案表讓使用者選。授權：公開發布要清楚標示是 AI 生成，不論營利與否；營利作品另要在畫面或片尾標示「MiniMax-Music3」。
- 本機生圖用 Qwen-Image 2.1（官方權重，載入時量化成 8-bit），預設 50 步照上游；只能非商業使用，營利用途不用，交付寫明。要角色長相穩定時照上游練角色 LoRA（`lora-dataset`＋`lora-train`，生圖加 `--lora`，不烘進模型），見 [references/components.md](references/components.md)〈角色 LoRA 訓練〉。`image` 只畫新圖，要沿用某張圖裡的人或物改用 `edit`。ACE-Step 伺服器開著時會停下來。
- 本機 H3（Apple Silicon、64GB）：節點圖照上游 `h3_shot.py`，預設 DMAD 4 步，只有骨架舞蹈、群舞、含淚的細膩表情、Combat LoRA 拉滿才加 `--full14`（2026-11-26 決定照上游，這台實測 4 步和 14 步畫面幾乎一樣、快約 45%）。短劇的模糊檢查必過：`film_mac.py run` 的 h3 自審發現 4 步鏡 p10 < 1.00，會自動改 14 步重拍（2026-12-02 Arry 規定，見 [references/film-mac.md](references/film-mac.md)〈模糊檢查必過〉）。寬高要是 32 的倍數。提示詞用上游官方六段格式，範本、編號規則、實測與踩坑都在 [references/h3-local.md](references/h3-local.md)。上游其他 H3 工具一律經 `h3_upstream.py` 跑（送出前把 NVIDIA 權重與注意力節點換成 Mac 可用的），不自己重寫節點圖；舞蹈與打鬥用白模動作參考，換角色用 `h3_edit`，遠景小臉在放大前用 `face_refine`。授權排除美國、歐盟、英國、南韓，公開要標示 AI 生成。
- 影片放大照上游的分法（2026-11-26 決定）：近景、中景 `--shot near`／`medium` 用 Apple 內建放大（上游用 RTX VSR，秒級、不改表演；這台只有 4 倍，放大後再縮到 1080p）；全景、舞蹈 `--shot wide`／`dance` 用 FlashVSR+ turbo 2 倍（上游用 FlashVSR v1.1；這台實測 FlashVSR+ 較快、較不改臉），一樣要逐鏡看有沒有多畫細節。字幕不要先燒進低解析度的鏡頭再放大（字會糊）；遠景小臉放大救不回來，要在拍攝階段處理。細節見 [references/components.md](references/components.md)〈影片放大〉。
- 輸出檔已經存在時不拿舊檔交差：`edit`、`image`、`voice-design --out` 做成功才把舊檔移到旁邊的 `_prev/` 換上新的，失敗就不動舊檔並以非 0 結束（mflux 本身不覆蓋，會另存 `_1`）。`tts --out` 只收 `.wav`；`tts --text` 遇到同名舊檔，只有紀錄證明就是這個檔、台詞與參考聲音內容都相同才沿用，否則做成功後舊檔移到 `_prev/`。`--jobs` 批次續跑：只有檔案仍是紀錄的那一份、而台詞或參考聲音內容改了才重做；沒有紀錄、舊格式紀錄、事後被換過的檔一律保留（內容不符時印「注意」，要重做先把檔移走）。`voice-design --film` 照上游沿用既有的角色參考音，要重做先刪檔。
- 本機改圖只改現有的圖，不從文字生成新圖；什麼時候走這條、怎麼驗收照 `image-generator`〈本機改圖〉。`edit` 裝好後完全離線、不在 PNG 寫入提示詞；ACE-Step 伺服器開著時會停下來（記憶體不夠兩個一起跑）。細節見 [references/components.md](references/components.md)〈本機改圖〉。
- 做影片前照全域規則跑 `video-tool-evaluation`；本 skill 的元件在 catalog 裡各有一列。

## 三 Agent adapter

- 共用步驟：三個 Agent 都只呼叫 `scripts/` 裡的程式；runtime 全部在 `MEDIA_KIT_HOME`，不各自安裝。`vocal_bed.py`、`ref_music_profile.py` 需要 numpy，一律用共用 runtime 的 `python-tools-python` 執行（shell 沒載入時先 source `~/.config/agent-tools/python-tools.env`）。
- Codex adapter：sandbox 要能寫 `MEDIA_KIT_HOME`、`~/.cache/uv`、`~/.cache/huggingface`，並連到 github.com、huggingface.co、pypi.org、api.minimax.io、api.kie.ai；`song` 還要能啟動並連到本機 `127.0.0.1:8001`。BreezyVoice、分離與唱詞歌是長時間工作，用背景執行並看輸出檔。
- Claude adapter：用 Bash 執行；長時間的安裝與合成用背景執行，完成通知回來再讀結果。
- AntiGravity adapter：用終端機工具執行同樣的指令。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來；MiniMax 與 Kie.ai 金鑰一律由使用者本人存，Agent 不經手金鑰內容。
- 驗證：`media_kit.py status` 顯示要用的元件已安裝（`ming`、`drama3`、`breezetts`、`music3`、`yue2`、`acestep`、`qwenedit`、`qwenimage`、`upscale`、`h3local`、`h3motion`、`h3facerefine`、`vcswap`、`loratrain` 只在 Apple Silicon Mac）；`minimax_h3.py key-check` 成功。

## 停止條件

- `install` 印出 `STOP：`（硬碟不夠、下載不完整、指令失敗）：照訊息處理後重跑，會從斷點續傳。
- MiniMax 估價還沒給使用者確認、超過預算、`key-check` 失敗，或內容是機密。
- 本工具箱的 BreezyVoice 參考聲音沒有使用權，或要直接拿使用者本人的聲音跑 `tts`（經 `voice-reply --breeze-profile` 克隆路線呼叫時由 voice-reply 檢查同意；另一個例外：`local-ai-short-film` 有工具照上游時，BreezyVoice 備案在上游 runtime 或 Colab 裡跑，本人同意的錄音可以當角色參考音；那不經本工具箱）。
- 要把非 CC0 的檔案放進音效庫。
- 唱詞歌：還沒問有沒有 Suno 與營利與否、Kie.ai 點數還沒給使用者確認、代操作 Suno 碰到登入或驗證碼、要營利卻只有 YuE2、這台跑不了選定的模型、`install yue2` 或 `install acestep` 列出的下載量還沒給使用者確認，或沒人聽過候選。
- 配樂（Music 3）：`install music3` 列出的下載量還沒給使用者確認，或要公開卻不打算標示是 AI 生成。
- 本機 Drama 3：`install drama3` 列出的下載量還沒給使用者確認、這台記憶體不到 48GB，或參考聲音沒有使用權。
- 角色參考音（Breeze TTS 2）：`install breezetts` 列出的下載量還沒給使用者確認、角色沒寫性別與年齡，或作品要營利。
- 本機改圖：`install qwenedit` 列出的下載量還沒給使用者確認，或這台記憶體不到 48GB。
- 本機生圖：`install qwenimage` 列出的下載量還沒給使用者確認、這台記憶體不到 48GB，或要用在營利作品。
- 本機 H3：`install h3local` 列出的下載量還沒給使用者確認、這台記憶體不到 64GB、`h3_gguf_patch.py` 回報修補對不上（上游改版），或使用者人在授權排除的地區。
- H3 附加元件：`install h3motion`／`h3facerefine` 列出的下載量還沒給使用者確認；白模的參考影片或換角色的參考圖沒有使用權；`face_refine` 選到的臉不是要修的人（先 `--track` 看）。
- 台詞換字：作品要營利（MMS_FA 是 CC-BY-NC）、角色參考音沒有使用權，或換完沒人聽過接縫。
- 付費雲端影片：使用者還沒看過估價、沒有同意、還沒有 Kie.ai 帳號與 key，或用的是 MAGI-2（沒有轉接程式）。
- 一個指令做片（`film_mac.py`）：`check` 列出缺的元件還沒裝、上游的人工關卡（首幀總覽、`out/review/clips_*.jpg`、完整成片、對決的挑歌）還沒人看，或用了不能營利的元件（YuE2、Qwen-Image 2.1、Breeze TTS 2）卻要營利。
- 角色 LoRA：作品要營利（Qwen-Image 2.1 不能商用）、定妝照的人沒有使用權或是真人未經同意，或訓練圖還沒逐張看過。
- 影片放大：`install upscale` 列出的下載量還沒給使用者確認，或這台 macOS 不到 26、記憶體不到 32GB、沒有 Xcode 命令列工具與 cmake。

## 驗收

- 安裝：`status` 顯示要用的元件已安裝；BreezyVoice 的試念檔 `breezyvoice/smoke/smoke.wav`、Ming 的 `ming/smoke/smoke.wav`、Drama 3 的 `drama3/smoke/smoke.wav`、Breeze TTS 2 的 `breeze-tts2/smoke/smoke.wav`、Music 3 的 `music3/smoke/smoke_s1.wav`、YuE2 的 `yue2/smoke/smoke_s42.flac`、ACE-Step 的 `ace-step/smoke/smoke_s42.wav` 有聲音；本機改圖的 `mflux/smoke/smoke_edit.png` 畫面正中有紅色圓形；本機生圖的 `mflux/smoke/smoke_image.png` 是一顆紅蘋果；影片放大的 `upscale/smoke/smoke_near.mp4`、`smoke_wide.mp4` 都是 960×544、24 格；本機 H3 的 `h3/smoke/clip.mp4` 是 256×160、39 格、有聲音。
- 放大：輸出的格數與原片相同、有原片的聲音（ffprobe 確認），全景鏡逐鏡看過臉與手沒有被改。
- 音效：`sfx` 找得到檔案，路徑存在。
- 分離：輸出要求的軌道（預設人聲與伴奏兩個 wav；`--single` 只出一軌），長度與原檔相同。
- 去人聲底軌：`vocal_bed.py` 報告的伴奏加人聲對原聲相關係數 ≥ 0.99、補回後說話時段比停頓的差距接近 0 dB、保留窗以外 VAD 偵測不到語音，並且有人試聽過。
- MiniMax：`meta.json` 有 `task_id`、預估與實際用量；`clip.mp4` 用 ffprobe 確認長度與解析度。
- 配音：有人聽過候選並選定；回報用的是哪個參考聲音（Ming、Drama 3 要是使用者這次選的台灣腔參考音）。
- 唱詞歌：回報寫明走哪條路與授權；YuE2 的歌標明不能商用；有人聽過並選定。
- 配樂（Music 3）：`<name>_meta.json` 有每版的人聲殘留與挑中的檔；回報寫明公開要標示 AI 生成（營利另標「MiniMax-Music3」）；有人聽過。

## 授權

腳本由本 skill 作者撰寫；`breezyvoice_tts.py` 的台灣讀音對照表參考 shanshiba-workflow（MIT，© 2026 山獅霸的多重宇宙 mathruffian-dot）；`pron_rules.json` 的規則資料取自同一來源的 `pron_guard_rules.json`，`kie_video.py` 的送件模式參考它的 `sd25_shot.py`（都是 MIT，出處見 [references/pronunciation-rules.md](references/pronunciation-rules.md) 與 [references/paid-cloud-video.md](references/paid-cloud-video.md)）。各元件與模型的授權整理在 [references/components.md](references/components.md)。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SKILL_MD_0E95F5A366

# media-asset-kit/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/agents/openai.yaml" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "影音素材工具箱"
  short_description: "CC0 音效、去人聲底軌、人聲分離、唱詞歌選路、H3 雲端影片、台灣腔配音、Blender"
  default_prompt: "用 $media-asset-kit 幫我找一個關門的音效，並列出檔案路徑。"
AGENT_LAZYPACK_MEDIA_ASSET_KIT_AGENTS_OPENAI_YAML_DEB9755D27

# media-asset-kit/references/components.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/components.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/components.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_COMPONENTS_MD_F0CC1A94C4'
# 元件細節、踩坑與授權

所有 runtime 都在 `MEDIA_KIT_HOME`（預設 `$AGENT_DATA_HOME/media-asset-kit`；Windows 沒設 `AGENT_DATA_HOME` 時是 `%LOCALAPPDATA%\agent-tools\media-asset-kit`）：

```
media-asset-kit/
  install-state.json        每個元件的安裝紀錄（版本、commit、時間）
  sfx/                      音效庫＋manifest.json
  separator/venv, models/   audio-separator 與 BS-RoFormer 模型
  breezyvoice/code, venv, model, textstub/, smoke/
  ming/venv, model, smoke/  Ming 3.0（只限 Apple Silicon Mac）
  mlx-audio/venv            mlx-audio 共用環境（Drama 3、Music 3 用；不動 Ming 的 venv）
  drama3/model, smoke/      Fish Audio Drama 3 4-bit（只限 Apple Silicon Mac、48GB 以上）
  breeze-tts2/model, smoke/ Breeze TTS 2（角色參考音設計，只限 Apple Silicon Mac）
  music3/model, smoke/      MiniMax Music 3 mxfp8（只限 Apple Silicon Mac、32GB 以上）
  yue2/code（.venv）, model, converted/（硬連結）, smoke/   YuE2 mlx-Yue（只限 Apple Silicon Mac、32GB 以上）
  ace-step/code（.venv、checkpoints/）, smoke/, server.log, server.pid   ACE-Step 1.5（只限 Apple Silicon Mac）
  mflux/venv, models/（q4 模型、lightning/、qwen-image-2.1/）, smoke/   本機改圖 Qwen-Image-Edit-2511 與本機生圖 Qwen-Image 2.1（只限 Apple Silicon Mac）
  h3/ComfyUI（custom_nodes/ComfyUI-GGUF、media_kit_mac_compat 等）, venv, models/, upstream/（上游 tools 與 setup 的 sparse clone）, smoke/   本機 H3（只限 Apple Silicon Mac、64GB）
  vcswap/venv, airoot/      台詞換字（上游 vc_swap.py 的 Mac 轉接，只限 Apple Silicon Mac）
  ai-toolkit/（.venv、models/ 合併後的 Qwen-Image 2.1 transformer）   角色 LoRA 訓練（只限 Apple Silicon Mac）
  upscale/vt_upscale, smoke/          Apple 內建放大（從 scripts/vt_upscale.swift 編譯）
  flashvsr/vpipe（含 build/）, models-root/, data.mdb   FlashVSR+（vpipe 與它的模型登記，只限 Apple Silicon Mac）
```

版本策略：一律裝當下最新版，不鎖版本；`install-state.json` 記下實際裝到的版本與 commit。唯一指定的是 Python 3.12：BreezyVoice 的理由見下；人聲分離本身只要求 3.10 以上，但 uv 0.13 起遇到開放範圍又沒有合適直譯器時會下載預設的 3.15，torch／onnxruntime 不一定已有 3.15 版本，所以也固定用實測過的 3.12（2026-10-11）。

## CC0 音效庫

- 來源：shanshiba-workflow 三個 repo 都附的 `sfx/`（58 檔、約 20MB，Freesound 的 hq 預覽 mp3）。有 `local-ai-short-film` 參考副本就從本機複製，否則用 git 稀疏下載只抓 `sfx/`。
- 安裝後逐檔比對 `manifest.json` 記錄的大小。
- 分類：腳步、肚子叫、翻頁、門、窗鎖、哨子、球、歡呼、環境、紙、膠帶、黏土、鉛筆、鬧鐘、砝碼。環境類是國外錄音，偶有外語說話聲，混小聲當底噪。
- 用法：`media_kit.py sfx <關鍵字>`，關鍵字會比對分類、檔名、英文標題與中文備註；含分類名的說法（關門、腳步聲、鬧鐘響）也算符合。裁切：`ffmpeg -ss 3 -t 2 -i <檔> out.wav`。
- 看得到臉的 AI 影片鏡頭不要用模型自帶的人聲類音效（角色會自己嘟囔），改疊這裡的真實錄音。
- 授權：CC0 1.0，可商用、可修改、不必標示；每檔的 Freesound 編號與網址在 `manifest.json`。

## 人聲／伴奏分離

- 套件：`audio-separator`（MIT）；有 NVIDIA 時裝 `[gpu]` extra，其餘 `[cpu]`。Mac 上 torch 會用 Apple 晶片的 MPS 加速。
- 模型：BS-RoFormer（約 610MB）加上同名的 yaml 設定檔，和 local-ai-short-film 用的是同一顆，檔名：

  ```text
  model_bs_roformer_ep_317_sdr_12.9755.ckpt
  ```
- 踩坑一：audio-separator 0.47.0 用到 `audioread` 卻沒列為相依套件，所以安裝時一併裝上。
- 踩坑二：audio-separator 自己下載模型時沒有續傳；連線中斷會留下不完整的檔案，下次看到檔案存在就直接載入。安裝器改成自己用 curl 續傳下載，先從官方 GitHub release 抓，一分鐘低於 100KB/s 就換 Hugging Face 鏡像 `Politrees/UVR_resources` 接著抓；大小與 SHA-256 在安裝當下讀取該鏡像公布的 LFS 資料來驗證（不寫死在腳本），不符就刪掉重抓。`status` 也只認安裝紀錄裡的大小。
- 輸出：`<原檔名>_(Vocals)_<模型>.wav` 與 `_(Instrumental)_…wav`，固定 44.1kHz（48kHz 的影片混音時再轉）；`--single Vocals` 只出一軌。
- 速度（Apple M2、8GB、MPS 實測 15 秒片段）：預設 8 次重疊約 300 秒；`--fast`（2 次重疊）約 75–90 秒，和預設結果相差約 35dB，聽不出差別。兩軌相加與原曲的誤差約 -72dB。影片去人聲一律用預設的完整品質，`--fast` 只在快速試聽時使用（2026-11-13 作者指定；原本寫的是「長歌或記憶體小的電腦用 `--fast`」）。另一筆實測：149 秒影片片段用完整品質，在 Apple M 系列筆電上約 27 分鐘（當時同時有其他工作在跑）。`--single` 只是少寫一個檔，不會變快。
- 授權：audio-separator 為 MIT（作者請使用者標註 UVR 專案）；BS-RoFormer 權重沒有標示授權，只從原始來源下載、不轉散布，公開營利作品使用前自行評估。

## MiniMax H3

見 [minimax-h3.md](minimax-h3.md)。

## BreezyVoice

- 來源：聯發科研究院與台大的 `mtkresearch/BreezyVoice`（程式與權重皆 Apache-2.0），追蹤預設分支；權重 `MediaTek-Research/BreezyVoice-300M` 只下載推論會用到的 8 個檔（約 2.1GB），略過 TensorRT 用的 estimator、JIT 壓縮檔與 Linux 專用的 ttsfrd 資源。
- Python 3.12：官方 Dockerfile 用 3.10，是為了 Linux 專用的 ttsfrd 套件；這裡改用文字正規化替身，不需要它。3.10 最高只能裝 scipy 1.15，它的 macOS 編譯檔在 macOS 27 會被系統載入器拒絕；3.12 裝得到新版 scipy，同一份程式實測可用。
- 官方清單以外還要 `gdown`、`pyarrow`、`wget`：模型設定檔會載入訓練用的模組，少了會在載入時失敗。安裝器已一併安裝。
- torchaudio 2.9 起拿掉了 `set_audio_backend`，而訓練用的資料處理模組一載入就呼叫它；`breezyvoice_tts.py` 在載入前補一個空函式，不改上游程式碼。推論用到的 `compliance.kaldi`、`transforms.Resample` 都還在。
- `g2pw` 用 `--no-deps` 安裝：它宣告的舊版 transformers 已經裝不起來，執行時用目前版本即可。第一次合成會自動下載 g2pW 注音模型（約 600MB）到 `code/G2PWModel`。
- 文字正規化：官方的 WeTextProcessing 需要 pynini，Mac 與 Windows 都不好裝；改用 `textstub/` 裡的直通替身（安裝器自己產生）。阿拉伯整數由 `breezyvoice_tts.py` 轉成國字；小數、英文縮寫要先在台詞裡寫成要念的樣子。
- 讀音：念錯的字在該字後面標注音，例如 `連假[:ㄐㄧㄚ4]`；常見的「假」字讀音已內建。
- 裝置：有 CUDA 用 CUDA，否則 CPU（官方說明可在 CPU 執行）；`breezyvoice_tts.py` 會把上游寫死的單執行緒改成用滿 CPU 核心。
- 參考聲音：3–10 秒、乾淨、單人；逐字稿要和聲音一字不差，否則會念錯或混入參考音的字。官方 repo 的 `data/example.wav` 與 README 的逐字稿用來做安裝試念。
- 輸出 22.05kHz 單聲道 wav；`--seeds N` 一次做 N 個版本供挑選，紀錄寫在 `breezyvoice_log.jsonl`。
- 授權與倫理：程式與權重 Apache-2.0、可商用；參考聲音必須是有權使用的聲音，真人要本人同意，不冒充他人。

## Ming 3.0（Apple Silicon）

- 來源：`inclusionAI/Ming-3.0-tts` 的 0.5B 模型，用社群轉成 MLX 的 `mlx-community/Ming-3.0-tts-0.5B-8bit`（MIT，約 1.5GB），由 `mlx-audio` 執行（一律裝最新版；模型卡寫 0.6.1 以前的版本載得進來但會念錯字）。只給 Apple Silicon Mac 用；NVIDIA 電腦照 `local-ai-short-film` 上游的 `make_ming.py`，再把 `voice-reply` 的 `engines.json` `ming.command` 指過去。
- 實測（2026-11-25，Mac mini M5 Pro 64GB）：念 6–8 秒的中文約 2 秒（含載入），峰值記憶體約 1.9GB；本機 Whisper 聽寫一字不差。
- **繁體字會念錯**：「軟體」「測試」念成別的字，同一句改成簡體就全對。`ming_tts.py` 在送進模型前把台詞和參考音逐字稿逐字轉成簡體（OpenCC `tw2s`，只換字形、不換用語），阿拉伯整數照 BreezyVoice 的表轉成國字；字幕與原稿不動。BreezyVoice 用的注音標記（`[:ㄐㄧㄚ4]`）在這裡會被拿掉。
- 三種念法：內建聲音（`--voice 灵楷`，官方清單裡的中文聲音名稱是簡體字，要照抄）、參考聲音（`--ref-audio` 加一字不差的 `--ref-text`），或聲音設計（`--instruct` 用文字描述聲音）。內建聲音約 70 個都是中國口音（方言只有粵語、川渝話），給旁白用之前要讓使用者試聽挑選；參考聲音與 BreezyVoice 相同，要有使用權，真人要本人同意。
- 聲音設計可以描述出台灣腔（2026-11-25 作者試聽確認），但**每次跑出來的聲音都不同**（同一段描述重跑，音檔就不一樣）；照設計聲音克隆出來的新句子，台灣腔也保留下來（同日試聽確認）。2026-11-26 作者決定：設計聲音只給 Ming 自己用，不當作其他模型（Drama 3、BreezyVoice）的參考音，也不存下來當預設，要用時重新生成。
- Ming 沒有台灣腔的內建聲音，所以作者的電腦在 `voice-reply` 的 `engines.json` 設 `ask_ref: true`：每次用 Ming 生成前先問這次用哪一段台灣腔參考音（`--ref-set` 或 `--ref-audio`），參考音由作者自己提供（2026-11-26 決定）。
- 輸出 44.1kHz 單聲道 wav。長句會分段生成再接成一個檔，每段結尾那個字可能被收得太短：mlx-audio 預設每 24 字切一段，上游的 ComfyUI 節點只有聲音設計用 24 字、其他用 50 字，所以 `ming_tts.py` 照上游，參考聲音與內建聲音 50 字、聲音設計 24 字（2026-11-26 對決 DJ 一句 36 字，切成 24 字時「…微積分？」的「分」被切短，人聽得出來）。偶爾停不下來或念錯時，重跑一次。
- 寫台詞（上游 Ming 實測）：逗號後面不要接太短的句子，短句常被吞掉；用參考音克隆時不能再加語氣指令，要嘆氣、笑就在台詞裡寫行內標籤 `[Sigh]`、`[Laughter]`。
- 授權：程式與權重 MIT，可商用；內建聲音的使用規範照上游 README 的使用聲明。

## Fish Audio Drama 3（Apple Silicon）

- 來源：社群轉成 MLX 的 `mlx-community/fish-audio-drama-3-4bit`（約 24GB，不是 Fish 官方發布），由 `mlx-audio` 執行（0.6.8 起內建 `fish_drama3`；一律裝最新版）。裝在 `mlx-audio/venv` 這個共用環境，和 Ming 的 venv 分開，升級一邊不會弄壞另一邊。只給統一記憶體 48GB 以上的 Apple Silicon Mac：SGLang-Omni 的 Apple Silicon 頁面寫 4-bit 要 48GB，32GB 只放得下 3-bit（本流程不裝）。NVIDIA 電腦改用 `voice-reply` 的 `drama3-local check`／`plan` 架 fish-speech 或 SGLang-Omni 伺服器。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：一句 4–8 秒的話含載入約 5–7 秒，MLX 記憶體峰值 25.8GB；繁體字直接送進去，本機 Whisper 聽寫一字不差（和 Ming 不同，不必轉簡體）；`[語氣溫柔]` 這類方括號指示有照著演、不會被念出來；「2題」念成「兩題」。這次試做用的是 Ming 設計出來的台灣腔聲音，作者聽過兩種台灣腔都有保留；但之後決定 Ming 設計聲音不能當其他模型的參考音（2026-11-26），所以 Drama 3 的參考音改成每次生成前問作者，用作者提供的台灣腔錄音。
- 每句都重新載入模型（沒有常駐伺服器、不佔 port），長稿由 mlx-audio 依句子切段，不會切斷方括號指示或 `<whisper>` 這類成對標籤。
- 沒給參考音時，每次都是不同的隨機聲音，只拿來做安裝試念；正式使用一律給參考音與一字不差的逐字稿（`voice-reply` 從 `drama3_voices.json` 讀，用 `drama3-local voice --server mlx` 登記）。
- 執行時設 `HF_HUB_OFFLINE=1`，完全離線；ACE-Step 伺服器開著時 `drama3` 會停下來（兩個大模型一起跑記憶體不夠），也不要和本機改圖同時跑。
- 授權：mlx-audio MIT；Drama 3 權重是 Fish Audio Community License v1.0：研究與非商用免費，年營收低於 50 萬美元可商用；對外提供 TTS 服務要另外簽約；不得移除浮水印；不得未經同意模仿可辨識的真人；轉散布要附授權聲明與「Built with Fish Audio」。

## Breeze TTS 2（Apple Silicon）

- 來源：社群轉成 MLX 的 `mlx-community/Breeze-TTS-2-mlx`（約 7GB，不是 BreezeBlue 官方發布），由 `mlx-audio` 執行，和 Drama 3、Music 3 共用 `mlx-audio/venv`；`scripts/breeze_tts.py` 照上游 `tools/breeze_batch.py` 的設定（有描述時 cfg 4、重複懲罰 1.1、最多 1500 token、每段一個 seed），模型只載入一次。
- 用途只有一個：短劇的角色參考音（上游 `voices` 階段，`voice_mode` 為 `h3_ref` 時 H3 拿它當角色聲音）。`media_kit.py voice-design --film <片資料夾>` 讀 `film.json`，每個角色做 `out/voice/ref_<角色>.wav`，已存在就略過。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：一句 7.4 秒含載入 14 秒；上游範本兩個角色共 23 秒（各約 10 秒），使用者試聽女聲說可以。聽寫有幾個字對不上（童聲的「老師」「水壺」「鉛筆」、女聲的「各位同學」「作業」），可能是念歪也可能是聽寫不準，要人聽確認。
- 授權：BreezeBlue 研究與非商業授權，權重與產出都算；條款也禁止拿產出訓練其他模型。

## MiniMax Music 3（Apple Silicon）

- 來源：社群轉成 MLX 的 `mlx-community/MiniMax-Music3-mxfp8`（約 14GB，不是 MiniMax 官方發布），由 `mlx-audio` 執行，和 Drama 3 共用 `mlx-audio/venv`。官方模型卡寫要 CUDA；ComfyUI＋MPS 有文字編碼器卡在 CPU 的問題，所以 Mac 走 mlx-audio。
- **只做純器樂配樂，不用來唱詞歌**（2026-11-26 作者決定照上游）：上游 `docs/01_總覽與架構.md` 寫配樂用 Music 3，因為 YuE2 會夾人聲又不能商用；有人聲的歌照 `song-vocals.md`。同日試過拿它唱詞歌（8 句都唱到，但兩版結尾都多唱一小段歌詞以外的聲音），之後不採用。
- `media_kit.py score` 照上游 `pipeline/example_D-7/music_scenes.py`：歌詞欄只放約 14 個 `[Instrumental]` 標籤（太少會太短：只放 1 個時，10 秒上限只做出 5.6 秒），caption 寫明不要人聲、不要哼唱、不要像人聲的長音；上限設成需要秒數＋8（至少 40、最多 300）；做 3 版（seed 61–63），每版用 BS-RoFormer 分離（`--mdxc_overlap 2`，只用來排名），人聲殘留（人聲軌對伴奏軌的音量比）最低的勝出，太短的扣分。比需要的短時，由後製循環接上（上游用 3 秒交叉淡化）。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：需要 60 秒、3 版，68 秒的一版約 4.5 分鐘，有一版只做出 35 秒；連分離挑版共約 13 分鐘，峰值 16.3GB。人聲殘留 1.10／0.50／1.11（大於 1 表示分離器把旋律樂器分到人聲軌，只拿來排名），挑第 2 版；最後要人聽過。
- 每版一個 seed、模型只載入一次（`music3_song.py`）；執行時離線；ACE-Step 伺服器開著時會停下來。
- 授權：mlx-audio MIT；Music 3 權重是 MiniMax-Music3 Community License。第 11 條：公開發布的內容要清楚、明顯地標示是機器生成，不論營利與否。商用：商業產品或服務的介面要明顯標示「MiniMax-Music3」（影片就是畫面或片尾）；年營收 2,000 萬美元以上要先取得 MiniMax 書面授權；提供給第三方生成時要有防濫用措施。

## YuE2（Apple Silicon）

- 來源：社群的 MLX 移植版 mlx-Yue（`vanch007/mlx-Yue`，程式 Apache-2.0，裝在 `yue2/code`，用它自己的鎖檔 `uv sync --frozen --no-dev`，不裝開發套件）和預先轉好的權重 `vanch007/mlx-Yue2-3B`（約 10GB，含 bf16 與 8-bit 兩份 AR、NAR 與 48kHz VAE）。模型和 NVIDIA 上游是同一個 YuE2-3B，但不是上游 ComfyUI 用的 int8 檔，也不是 YuE2 官方發布。
- 參數照上游 `templates/song_yue2_v14`（14 版）：melody 規劃、8-bit AR（上游說 bf16 沒有明顯較好）、每首 12 個 seed、最長 150 秒（換算成 25 個語意 token／秒的上限）。`--yue-mode full`、`off` 是上游試過拍速較亂的模式。
- **權重資料夾只能有清單上的檔**：mlx-Yue 會比對 `conversion.json`，Hugging Face 下載留下的 `.cache/`、repo 附的 `vae/` 與 `.gitattributes` 都會讓它拒絕載入。`install yue2` 建 `converted/`，用硬連結只放清單上的檔（不多佔硬碟），`--vae` 指向 `model/vae`；清單改了會自動重建。失敗一次留下的 `<名稱>.resources.jsonl` 會擋住同名重跑，所以 `song` 每版都用新的工作資料夾（`.yue2-runs/`）。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：15 秒試唱 17 秒；8 句歌詞、上限 60 秒、2 版各 55 秒與 43 秒（歌長 60 與 49 秒），一版 8 句都唱到、一版漏一句又多唱結尾；峰值 MLX 記憶體約 11.3GB（36 秒的歌，`off` 模式）。
- 執行時離線（`HF_HUB_OFFLINE=1`）；ACE-Step 伺服器開著時會停下來。mlx-Yue 自己會把一個行程的記憶體限在約 16GB。
- 授權：mlx-Yue 程式 Apache-2.0；YuE2 權重 CC BY-NC 4.0，不能商用，交付要署名 YuE2（`m-a-p/YuE2-3B`）；VAE 程式碼另含 MIT 的 stable-audio-tools 與 SnakeBeta 聲明（`model/THIRD_PARTY_NOTICES.md`）。

## ACE-Step 1.5（Apple Silicon）

- 來源：官方 repo `ACE-Step/ACE-Step-1.5`（MIT），追蹤預設分支；`uv sync` 照上游自己的鎖檔建 `.venv`（本工具箱不另外指定版本）。模型從 Hugging Face 下載：`ACE-Step/Ace-Step1.5` 主套件（VAE、Qwen3 文字編碼器、2B turbo DiT、1.7B LM）、`ACE-Step/acestep-v15-xl-turbo`（4B DiT），統一記憶體 48GB 以上再加 `ACE-Step/acestep-5Hz-lm-4B`；三者都是 MIT。大小在安裝當下向 Hugging Face 查，不寫死。
- 執行方式：`song` 啟動官方的 `acestep-api`（只聽 `127.0.0.1:8001`），DiT 與 VAE 由官方程式自動切到原生 MLX、LM 指定 MLX（`ACESTEP_LM_BACKEND=mlx`），文字編碼器在 MPS，再用 `/release_task`、`/query_result` 一個 seed 送一次。伺服器第一個請求才載入模型；`/v1/models` 在載入前是空的，所以用 `/health`（回應帶 `ACE-Step API`）判斷伺服器在不在。
- **伺服器會自己下載 LM**：沒設 `ACESTEP_LM_MODEL_PATH` 時，依記憶體等級挑一個 LM，本機沒有就從 Hugging Face（連不上改 ModelScope）下載，不會先問（2026-11-25 實測抓了 4B，7.8GB）。`song` 一律設成本機已有的 LM，跑完比對 `checkpoints/` 有沒有多出資料夾。
- 記憶體：上游的分級是 GPU 記憶體 20GB 以上 XL 不必 offload、24GB 以上建議 4B LM；Mac 給 GPU 的約是統一記憶體的 2/3 到 3/4，Mac 上也不做 offload 或量化，所以 32GB 以下不裝，48GB 以上才配 4B LM。只在 64GB 實測過，32–47GB 沒實測。
- 實測（2026-11-25，Mac mini M5 Pro 64GB，XL turbo＋4B LM，8 步）：30 秒的中文歌熱機約 31 秒；60 秒的歌每版約 72 秒（2 版連做含開關伺服器約 2.5 分鐘）；`install` 的 15 秒試唱含第一次載入約 81 秒。給了 `--bpm`、`--key` 時，模型照用（`_meta.json` 記錄 100 BPM、C Major）；沒給時由 LM 自己決定。繁體歌詞直接送、`vocal_language` 設 `zh` 就能唱。
- **同一份歌詞，不同 seed 可能整段不唱**：60 秒的兩版裡，一版主歌、副歌都唱了，另一版副歌大半沒有人聲，只在最後補唱一句。整首聽寫看不出來（Whisper 在純音樂段會冒出「字幕志願者」這類幻覺），要先用 `stems --single Vocals` 分出人聲，再每 5–8 秒切一窗聽寫並量人聲音量；人聲軌長時間無聲的版本直接淘汰。
- 輸出 48kHz 立體聲 wav；每版的 BPM、調性等實際採用值記在 `<name>_meta.json`。
- 授權：程式與權重 MIT，可商用。

## 本機改圖 Qwen-Image-Edit-2511（Apple Silicon）

- 來源：`mflux`（MIT，MLX 原生的圖像模型執行器，一律裝最新版）跑社群轉好的 `mflux-community/qwen-image-edit-2511-mflux-q4`（Apache-2.0，約 29GB，量化等級寫在權重裡）；加速用 `lightx2v/Qwen-Image-Edit-2511-Lightning` 的 4 步 LoRA（Apache-2.0，0.85GB；同一個 repo 另有好幾個 20GB 的 fp8 檔，不下載）。大小在安裝當下向 Hugging Face 查。
- **`--base-model` 要寫 `qwen-image-edit-2511`**：模型卡的範例寫 `qwen-image-edit`，那會套 2509 的設定（沒有 `zero_cond_t`），mflux 原始碼註明這樣跑改動會糊掉或沒改到（2026-11-25 第一次試作就是這樣跑的）。
- 隱私：`edit` 執行時設 `HF_HUB_OFFLINE=1`，裝好之後完全不連網；加 `--no-exif`，因為 mflux 預設會把提示詞寫進 PNG。
- 尺寸：預設照第一張輸入圖，長邊縮到 1024 以內並取 16 的倍數；時間大約跟像素數成正比。
- 品質與速度（2026-11-26，Mac mini M5 Pro 64GB，1024×1024，同一張圖、同一句指令、seed 42）：預設 20 步約 11 分鐘（每步約 33 秒），熱氣球自然、其他地方幾乎不變，只有海面稍亮。Lightning 4 步約 2 分 50 秒，但整張顏色被拉得過飽和、熱氣球旁有殘影；mflux 預設把 LoRA 烘進 q4 權重時只保留了 57%（它會印出警告），結果更差（熱氣球很小，周圍一圈紅色光暈），所以快速模式一律加 `--no-bake-lora`，烘焙也不會比較快。預設用 20 步，`--quality fast` 只用來試方向（使用者看過對照圖後決定）。
- **有的圖會整張重畫**：1600×1000 的山路照片（系統桌布縮圖放大而來，原本就模糊）加紅車，20 步 1024×640 約 6 分鐘，車加上了，但山形和彎道都換了。懷疑是畫布尺寸不一致，先把輸入縮成輸出尺寸重跑，結果幾乎一樣；mflux 原始碼也確認它本來就把畫布縮到輸出尺寸。所以這不是程式問題，驗收一定要和原圖並排比。
- 記憶體：1024×1024 實測峰值 MLX 31GB、整台 53.7GB、用到約 4GB swap（64GB 的 Mac）。所以 48GB 以下不裝；跑的時候不要同時開 ACE-Step 伺服器（`edit` 會檢查並停下來）。
- 授權：mflux MIT；模型與 LoRA Apache-2.0，可商用。

## 本機生圖 Qwen-Image 2.1（Apple Silicon）

- 來源：官方權重 `Qwen/Qwen-Image-2.1`（約 33GB），放在 `mflux/models/qwen-image-2.1`，由 mflux 的 `mflux-generate-qwen-2.1` 載入時量化成 8-bit；和本機改圖共用 `mflux/venv`。
- 參數：預設 50 步（上游 `tools/gen_image.py` 的做法：50 步加上像攝影師描述的長提示詞，最接近雲端 Image 2.5）；寬高自動取 16 的倍數；不把提示詞寫進 PNG；離線執行。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：1024×1024、40 步約 2 分鐘、峰值 MLX 記憶體 24GB；512×512、20 步 18 秒。
- 用途：`image-generator` 的本機生圖路線，以及短劇 `codex_frames.py --engines …,qwen`（使用者同意換到本機 Qwen 才加；`--engine`／`--fallback` 是舊參數）補畫定妝照與場景母版（首幀用本機改圖）。上游提醒：不要直接拿 Qwen-Image 2.1 附參考圖做首幀，人物會都變成正面置中；附參考圖的首幀用 Qwen-Image-Edit。
- 授權：mflux MIT；Qwen-Image 2.1 是 Qwen RESEARCH LICENSE，只限研究與非商業使用。

## 角色 LoRA 訓練（Apple Silicon）

上游的首幀做法之一：用一張半身定妝照產生訓練圖（`tools/make_lora_dataset.py`，Qwen-Image-Edit），再用 AI Toolkit 練角色 LoRA，之後本機生圖都帶這個 LoRA，角色長相就穩。Mac 上：

練 LoRA 的時候整台的記憶體幾乎被吃光，不要同時跑 H3 或其他模型。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" install loratrain --yes                 # 要先有 qwenimage；AI Toolkit 約 3GB（缺超過 0.5GB 才需要 --yes），另把 transformer 合成單檔多佔 14GB
python3 "$K" lora-dataset --ref chars/ya_bust.png --trigger ya_local --desc "a Taiwanese young woman of about 20 with ..." --out lora/ya_ds
python3 "$K" lora-train --dataset lora/ya_ds --name ya_local --out lora/ya --steps 1000
python3 "$K" image --prompt "ya_local, ..." --lora lora/ya/ya_local.safetensors --out shot.png
```

- 訓練圖照 `image-generator` 的路線由 Codex CLI 畫（`lora-dataset` 預設 `--engines codex`；Codex 不行時停下來問，同意才加 `--engines codex,gemini`），不用本機改圖：這台實測 Codex 畫的 12 張同一張臉、同一套衣服，本機 Qwen-Edit 會有殘影。訓練前逐張看，刪掉臉不像、多手多腳、有字的圖。
- AI Toolkit（`ostris/ai-toolkit`，MIT）的 Apple Silicon 支援是實驗性的，用它自己的 manager 安裝（MPS 版 PyTorch）。它讀 Qwen-Image 2.1 時，只有單一 `.safetensors` 檔才會把 diffusers 的 `gate_layer`／`proj` 合成它要的 `gate_up`；指向資料夾會留下 32 個空殼參數、一開始就報 meta tensor 錯誤，所以安裝時把 `qwenimage` 的兩個 transformer 分片合成一個檔（文字編碼器、VAE 仍讀 `qwenimage` 的資料夾，不另外下載）。
- 和上游的差別：上游用 768px、rank 32、1600 步；這台為了時間與記憶體改用 512px、rank 16、800 步。這是 Mac 上的偏離，品質要求以上游的數字為準。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：12 張 Codex 訓練圖、512px、rank 16、bf16、adamw，每步約 3.8 秒；800 步 51 分鐘（含快取文字嵌入），訓練時整台約多用 20GB。同一個 seed 不帶 LoRA 畫出另一個人；400 步就已經照定妝照的臉、瀏海、側馬尾與衣服，800 步差不多；換到沒訓練過的場景（雨天公車站）也是同一個人。768×768、30 步一張約 55 秒。
- 用的時候不要把 LoRA 烘進模型：mflux 預設會烘，角色 LoRA 的小幅更新只留下約 29%，`image --lora` 一律加 `--no-bake-lora`。
- 授權：練出的 LoRA 跟著 Qwen-Image 2.1 的 Qwen RESEARCH LICENSE，只限研究與非商業使用。

## 本機 H3（Apple Silicon）

安裝、跑法、提示詞範本、4 步／14 步分類、實測與踩坑都在 [h3-local.md](h3-local.md)。要點：ComfyUI＋ComfyUI-GGUF（`h3_gguf_patch.py` 四處修補）、unsloth GGUF（Q8_0 DiT＋Q4_K_M 文字編碼器）、DMAD LoRA 用上游 `dmad_lora_convert.py` 轉；寬高 32 的倍數；只在 64GB 實測過。上游的其他 H3 工具（白模動作參考、換角色、遠景小臉修補）用 `scripts/h3_upstream.py` 原封不動地跑，附加模型分成 `h3motion`、`h3facerefine` 兩個元件；ComfyUI 核心節點在 Mac 的半精度與裝置問題由 `scripts/comfy_mac_compat.py` 修補。

## 影片放大（Apple Silicon）

- 近景、中景：Apple 的 `VTSuperResolutionScaler`（macOS 26 起的系統 API），`install upscale` 用 `xcrun swiftc` 把 `scripts/vt_upscale.swift` 編成 `upscale/vt_upscale`。用的是一般版不是低延遲版：一般版會參考前一格與自己前一格的輸出，畫面穩；這台（M5 Pro）只支援 4 倍。低延遲版有 1.5／2 倍，但輸入只到約 960×544，H3 的 1344×768 用不了。第一次執行系統會自己下載 Apple 的模型。
- 全景、舞蹈：FlashVSR+ turbo（`ruchangyao/FlashVSR_plus`，Apache-2.0），由 vpipe（`tgo-app-dev/vpipe`，Apache-2.0）從原始碼編譯執行。pipeline 用 vpipe 附的 `flashvsr-plus-upscale-1920x1088.vpipeline`，把生成尺寸改成 2 倍並向上取到 128 的倍數，再壓回剛好 2 倍。
- 踩坑：只編 `vpipe-cli` 這個目標（網頁介面的目標和新版 OpenSSL 編不過）；`model-fetch` 要給 `model_path` 與 `model_variant`（給 `model_key` 會卡在 CPU 100%），而且 stdin 要接 `/dev/null`（不然會等輸入）；vpipe 把模型登記存在執行時所在資料夾的 `data.mdb`，所以一律從 `flashvsr/` 執行。H3 輸出的 mp4 給 vpipe 時硬體解碼會失敗、軟體退回時每格吐兩次（73 格變 142 格），所以全景一律先轉成標準 H.264；Apple 放大直接讀 H3 的檔沒問題。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：Apple 放大 1344×768、124 格 30 秒（含載入 40 秒）；H3 真人片段 672×384、73 格到 1080p，近景 6 秒、全景 36 秒。全景對照（同一片段）：上游的 FlashVSR v1.1 放 2 倍 85 秒、和原畫結構相似度 0.968，會把頭髮畫尖、眼睛加深、臉位置偏一點；FlashVSR+ 2 倍 39 秒、0.979；4 倍 197 秒、0.984。
- 原尺寸（2026-11-27）：H3 的 1344×768、124 格用 FlashVSR+ 2 倍到 1080p 要 322 秒（Apple 放大同一段 30 秒），臉與背景沒有多畫細節或破圖。
- 授權：vpipe 與 FlashVSR+ 權重 Apache-2.0；Apple 放大是系統內建。

## 台詞換字 vc_swap（Apple Silicon）

上游 `tools/vc_swap.py`：成片裡念錯一兩個字時不重拍，把那個字換成角色聲音念對的版本、接回原位，再整句換聲抹平接縫；每個字的時間不變，嘴型照樣對。`scripts/vc_swap_mac.py` 讓它原封不動在 Mac 上跑：

```bash
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" install vcswap --yes   # 要先有 breezyvoice、separator、ming；約 1.2GB 套件（缺套件或檔案不完整才需要 --yes）
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vc_swap_mac.py" job.json   # job.json 照上游 vc_swap.py 開頭說明
```

- 分工：人聲分離用 `separator`；念對的字用 `media_kit.py ming`（角色參考音克隆，最多 8 次，用 Whisper 聽寫挑最準的）；整句換聲用上游 `cosy_vc.py` 配 `breezyvoice` 的權重（CPU）；報告的聽寫用本機快取的 faster-whisper large-v3-turbo（上游要 large-v3＋CUDA）。逐字對齊用上游 `pron_check.py` 的 torchaudio MMS_FA：第一次跑會下載約 1.26GB，授權 CC-BY-NC，只能用在非營利作品。
- 實測（2026-11-26）：1344×768、3 秒的 H3 片段換掉一個字，全程 29 秒，長度不變、換的字聲調檢查通過；換完 Whisper 把「交上來」聽成「叫上來」、像角色從 0.87 降到 0.81，所以一定要人聽接縫。
- 踩坑：
  - 參考音的逐字稿和要念的句子一樣時，Ming 會以為已經念完、只吐 0.3 秒；`vc_swap_mac.py` 遇到會提醒。角色參考音用別句話（上游的角色 `voice_ref.wav` 本來就是別句），或在 `swaps` 裡用 `tts` 寫另一句含這個字的話（例如換「交」就念「請把作業交給老師。」，加 `tts_at`、`tts_char`）。
  - 參考音太短（2 秒）時 Ming 克隆不穩；角色參考音照上游準備 8–12 秒。
  - 新版 torchaudio 拿掉了 `set_audio_backend`，讀寫檔案也改成要 torchcodec，`breezyvoice` 的環境兩樣都沒有；`vc_swap_mac.py` 只在 `cosy_vc.py` 那個子程序的 `PYTHONPATH` 放一個 `sitecustomize.py` 補上（讀寫改用 soundfile），不改上游程式也不動 `breezyvoice` 的環境。
  - 新版 PyAV 拿掉了 faster-whisper 讀檔時傳的一個參數，所以 `vc_swap_mac.py` 先用 librosa 讀成陣列再交給 Whisper。

## Blender

- macOS：`brew install --cask blender`；Windows：`winget install --id BlenderFoundation.Blender -e`；Linux：用發行版套件或官方安裝檔，自行安裝後 `status` 會偵測到。
- 已安裝就不重裝；之後的更新交給每週更新腳本或系統的套件管理員。
- 用途：local-ai-short-film 的 `blender-previs` 子技能（在上游副本 `agent/skills/blender-previs/`）做空間與運鏡預演，輸出的 mp4 可當 MiniMax 參考影片（參考模式）；也可做 3D 場景素材。子技能讀 `$MEDIA_KIT_HOME/h3/upstream/agent/skills/blender-previs/`（和實際執行的程式同一版）。
- 算布置圖、鏡位影片不需要 MCP，直接無介面執行：`/Applications/Blender.app/Contents/MacOS/Blender -b [<檔.blend>] --python <腳本.py>`（2026-11-27 實測：白模教室加 3 秒推鏡，Workbench 512×288、73 格只要 3 秒；Blender 5.x 的算圖輸出先存 PNG 序列再用 ffmpeg 轉 mp4 最穩）。
- 要和 Agent 在 Blender 畫面上即時互動（排座位、調走位、截圖確認），裝 Blender MCP（LazyPack Item 02〈Blender MCP〉的安裝器；作者電腦 2026-11-27 已裝）：外掛開本機 `127.0.0.1:9876`，Agent 用 `get_scene_info`、`look`、`execute_blender_code` 操作。AntiGravity 的無人值守模式（`agy -p`）要先在它的共用允許清單放行本機工具（LazyPack Item 02 安裝器的 `--allow-antigravity-headless`；作者電腦 2026-11-27 已加，實測讀得到場景）。這台實測外掛啟動時自己開埠；上游的版本要手動按，Agent 連不上時在 3D 視窗按 N → MCP for Blender → Start MCP Server。外掛能在 Blender 裡跑任意 Python，動手前先看場景、存好檔。
- 上游的 5.x API 踩坑表是在 5.2.1 LTS 量的，這台是 5.3.0；遇到 API 錯誤先查上游那張表。
- 攝影機導引片接進本機 H3 的寫法見 [h3-local.md](h3-local.md)〈舞蹈與打鬥：白模動作參考〉的 `camera_video`（2026-11-27 實測可用）。版面圖當首幀參考：在 `film.json` 那一鏡加 `"layout": "<圖檔，相對片資料夾>"`，`codex_frames.py` 會把它附在最後，提示詞寫明只取機位和站位、不照抄方塊外觀（2026-11-27 試跑確認附上）。子技能還寫著舊預設（Qwen-Image 2.1、RTX VSR），以上游 `docs/` 與 `local-ai-short-film` 的對應章節為準。
- 逐鏡布置圖算完後拼成一張總覽，檢查相鄰鏡沒有重複機位、順序讀得通（上游 blender-previs 要求這一步，它提到的 `make_sheet.py` 上游 repo 沒附）：`python-tools-python "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/layout_sheet.py" <布置圖資料夾> [--cols 4]`，輸出 `<資料夾>/_sheet.jpg`，每格標檔名。導引片怎麼接進 H3 與一個指令做片，見 [h3-local.md](h3-local.md)〈舞蹈與打鬥：白模動作參考〉最後兩點。
- 授權：Blender 為 GPL，只約束程式本身；做出來的圖、影片與 `.blend` 屬於使用者。

## 本 skill 程式的授權

三支腳本由本 skill 作者撰寫。`breezyvoice_tts.py` 的台灣讀音對照表與注音標記的處理方式參考 shanshiba-workflow 的 BreezyVoice 批次腳本：

```text
MIT License

Copyright (c) 2026 山獅霸的多重宇宙 (mathruffian-dot)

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

音效庫的音檔本身是各 Freesound 作者以 CC0 釋出，不受上游文件的 CC BY-NC 授權約束；`manifest.json` 隨上游程式碼為 MIT。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_COMPONENTS_MD_F0CC1A94C4

# media-asset-kit/references/dialogue-bed.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/dialogue-bed.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/dialogue-bed.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_DIALOGUE_BED_MD_8487F16BAF'
# 影片去人聲：做出平穩的背景底軌

適用情境：從影片或節目片段拿掉人聲，只留下配樂與音效，用在接演、換聲配音、對嘴排練或重新配旁白。有時還要保留其中一個角色的原聲。

## 固定做法

1. **完整品質分離**：執行 `media_kit.py stems <原音軌> --out <stems>`，不加 `--fast`。整段一次分離，不要分段分離後再拼接。
2. **做底軌**：執行 `vocal_bed.py`（見下方指令），規則如下：
   - 全片只用同一條伴奏。不要在「有台詞的地方用伴奏、其他時段用原混音」之間切換。
   - 要保留的人聲從人聲軌依時間窗疊回（預設淡入淡出 0.11 秒），不要整段切回原混音。
   - **補回配樂閃避**：電視和電影的混音在有人說話時會壓低配樂，人聲移除後，背景就會跟著原本的台詞忽大忽小。腳本依人聲軌找出說話區間，把每段的伴奏補回到前後停頓的音量。補回比例用 `--unduck` 設定（0 到 1，預設 1），單段上限 12 dB，邊界做平滑漸變（提前 0.1 秒起、延後 0.4 秒收）。
   - 殘留人聲先量再處理。不要直接把某段底軌降 N dB，這樣會在背景挖出洞。
3. **疊新聲音**：配音或旁白疊在底軌上，影像用 `-c:v copy` 原樣複製。
4. **驗證**後才交付（見下方）。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts"
python3 "$K/media_kit.py" stems clip.wav --out stems
python-tools-python "$K/vocal_bed.py" --stems stems --out bed.wav --source clip.wav \
    --keep 43.45-58.55 --unduck 1.0
```

`vocal_bed.py` 需要 numpy，所以用共用 runtime 的 `python-tools-python` 執行。輸出是 32-bit float WAV（預設 48 kHz，跟原片時間軸對齊），另外產生一份 `bed.wav.json` 報告。

## 參數

| 參數 | 預設 | 用途 |
| :-- | :-- | :-- |
| `--keep START-END` | 無 | 要保留的人聲時間窗（秒），可以重複指定 |
| `--unduck` | 1.0 | 配樂閃避的補回比例。配音聽起來被配樂蓋過時，調低到 0.5–0.7 |
| `--source` | 無 | 原音軌，用來確認伴奏加人聲是否還原得回原聲（對齊檢查） |
| `--length` | 伴奏長度 | 輸出秒數，填原片長度可以避免多出尾巴 |
| `--speech-db` | −42 | 人聲軌超過這個音量才算說話 |
| `--max-db` | 12 | 單段補回的上限 |

## 驗證

- 報告的 `stem_sum_vs_source_corr` 要 ≥ 0.99。不到就代表取樣偏移或長度不對，腳本會停下來。
- `ducking_after_db` 要接近 0，代表說話區間的背景跟停頓差不多大聲。補回前通常是 −5 到 −10 dB。
- 保留窗以外不能偵測到語音（用 faster-whisper 的 VAD 檢查）：

  ```bash
  ffmpeg -v error -i bed.wav -ac 1 -ar 16000 -f f32le - | audio-to-md-python -c "import sys,numpy as n; from faster_whisper.vad import *; x=n.frombuffer(sys.stdin.buffer.read(),dtype='<f4'); print([(round(s['start']/16000,2),round(s['end']/16000,2)) for s in get_speech_timestamps(x,VadOptions(threshold=.37,min_silence_duration_ms=95,speech_pad_ms=0))])"
  ```

- 峰值低於 −0.1 dBFS。成品長度和影像封包要跟原片相同。
- 交付前請使用者試聽，並回報 `--unduck` 用了多少。

## 停止條件

- 伴奏加人聲還原不回原聲，或峰值過高。
- 保留窗以外偵測到聽得出來的語音：先回報時間點，再針對那幾秒處理，或交給使用者決定。
- 要用在公開營利作品：BS-RoFormer 權重沒有標示授權，先照 `components.md` 自行評估。

## 實測紀錄（2026-11-13）

一段 149 秒的電視節目片段：主角台詞要換成接演和換聲配音，另一個角色保留原聲。

- 舊做法是：用快速模式分離、有台詞的地方用伴奏而其他時段用原混音，再用局部降音壓殘留。結果背景忽大忽小。
- 改成全片同一條伴奏以後，台詞邊界的音量跳動完全沒變（平均 3.7 dB）。這證明主因不是切換，而是原混音的閃避：說話時伴奏比前後停頓低 6.4 dB，個別段落低 10.6 dB。
- 補回 38 段之後（中位數 +7 dB，上限 12 dB），差距縮小到 −1.3 dB。VAD 在保留窗以外沒有偵測到語音。換聲配音照原位置疊回，跟舊版的差異只剩 AAC 編碼雜訊（約 −70 dB）。
- 完整品質分離 149 秒，在 Apple M 系列筆電上約 27 分鐘（當時同時有其他工作在跑）。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_DIALOGUE_BED_MD_8487F16BAF

# media-asset-kit/references/film-mac.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/film-mac.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/film-mac.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_FILM_MAC_MD_4632CAF0F8'
# 一個指令做整支片或一場饒舌對決（Apple Silicon Mac，film_mac.py）

上游（`local-ai-short-film` 的 shanshiba-workflow）用一份 `film.json` 跑 `pipeline/template_local/make_film.py` 做整支短片，用一份 `battle.json` 跑 `pipeline/template_battle/make_battle.py` 做整場饒舌對決，都在 Windows＋NVIDIA 上跑。`scripts/film_mac.py` 讓這兩支程式**原封不動**在 Mac 上跑：只把它們呼叫的、只能在 NVIDIA 上跑的工具換成這台的元件。上游更新時直接跟著用，不用合併。

```bash
F="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac.py"
python3 "$F" check                       # 每個階段要哪些元件、這台缺哪些（對決加 --battle）
python3 "$F" new ~/films/作業            # 從上游範本開一支片（對決：new <資料夾> --battle）
# 改 film.json（角色、場景、每一鏡、配樂、片尾；全景、舞蹈鏡加 "upscale": "wide"，上游沒有這個欄位）
python3 "$F" run ~/films/作業 chars masters frames               # 人工關卡 1 → 人看首幀總覽
python3 "$F" run ~/films/作業 voices                             # 參考音關卡 → 人聽每個角色的參考音
python3 "$F" run ~/films/作業 h3                                 # 人工關卡 2 → 人看 out/review/clips_*.jpg 與台詞聽寫
python3 "$F" run ~/films/作業 amb edl music ending cut review    # 人工關卡 3 → codex-review、問題清單，人看完整成片
python3 "$F" run ~/films/作業 --h3-size 672x384 --through-gates   # 試拍：使用者說這次直接做到好才加 --through-gates；H3 小尺寸快約 3.5 倍
python3 "$F" qa ~/films/作業 h3                 # 修完、重拍完，重跑那一關的自審（見下方〈人工關卡與自審〉）
python3 "$F" tool ~/films/作業 clipcheck.py out   # 用同一套環境跑一支上游工具（見下方〈跑單支上游工具〉）
```

- 要先裝的元件：`h3local`、`breezetts`、`music3`、`separator`、`vcswap`、`upscale`（對決另要 `yue2`、`ming`）；`check` 會列出缺哪個。圖要 Codex CLI、AntiGravity CLI 或本機 `qwenimage`／`qwenedit` 至少一個。
- 片資料夾放哪裡都可以：`film_mac.py` 每次執行都把上游範本的程式（`make_film.py`、`review.py`，對決是 `template_battle/*.py`）換成上游目前的版本，另寫一份 `film_mac.json`／`battle_mac.json`（`repo_dir` 指向上游資料夾）給上游程式讀。`film.json`／`battle.json` 本身不改。放在雲端同步的位置時 `run` 會警告：上游的 `push_end` 會在拍攝中改檔名。同一個片資料夾不要同時跑兩個工作。
- 已經做好的 `out/` 檔案一律跳過，中斷後重跑同一個指令就會接著做；重做某一鏡照上游的做法（刪那個檔、換 seed）。
- `run` 照上游的人工關卡分段，一次只跑到下一個關卡，跑完那一關的自審就停（2026-11-28 起；之前不給階段會一路跑完，上游的關卡與自審都被跳過）。做法見下方〈人工關卡與自審〉。
- 沒給 `--h3-size` 時，只要有 `out/h3/<鏡>/clip.mp4` 小於 1344×768，`run` 就停下（不然試拍片段會被沿用、放大進成片）；確定要沿用才加 `--allow-preview-clips`。
- 遠景小臉：`h3` 之後、放大之前，臉小於約 50px 的鏡跑 `h3_upstream.py face_refine …`（[h3-local.md](h3-local.md)〈遠景小臉修補〉），原片留底、修好的放回 `clip.mp4` 的位置，再接 `amb edl …`；`cut` 看到片段比放大檔新會重新放大。
- `check` 另外印出實際用到的字型與上游副本的 commit。上游的子技能（`agent/`）與 `docs/` 也在同一份副本裡（`$MEDIA_KIT_HOME/h3/upstream`），在 Mac 上一律讀這份。

## 每個階段在這台怎麼跑

| 上游階段 | 上游在 NVIDIA 上用 | 這台改用 |
| :-- | :-- | :-- |
| 片 `chars masters frames` | ComfyUI Qwen-Image 2.1／Edit | 先跑 `local-ai-short-film` 的 `codex_frames.py`（Codex CLI → Gemini → 本機 Qwen，往下換之前先問使用者；上游的提示詞與 seed），`make_film.py` 再跳過已有的圖、做總覽 |
| 對決 `chars scenes frames` | ComfyUI Qwen | `film_mac_tools/gen_image.py`：路線 Codex CLI → Gemini → 本機 Qwen，預設只用 Codex，往下換之前先問使用者；用了哪個寫在 `out/codex/gen_image.jsonl` |
| 片 `voices`、對決 `dj` 的參考音 | Breeze TTS 2（CUDA） | Breeze TTS 2（mlx-audio，`breeze_tts.py`，同樣的設定） |
| 片 `voices` 的 `fixed` 台詞、對決 `DJ_TTS=breezyvoice` 的口白 | BreezyVoice（CUDA）＋Edge-TTS 答案卷＋`breezyvoice_pick.py` | 上游 `breezyvoice_batch.py` 原樣跑在這台的 BreezyVoice（CPU，經 `AI_ROOT/BreezyVoice` 連結到 `breezyvoice` 元件）；答案卷照上游送微軟 Edge-TTS，挑選照上游（聽寫全對＋和答案卷比腔調，腔調比對用 MMS_FA，不能營利） |
| 對決 `dj` 的口白 | Ming-3.0-TTS ComfyUI 節點 | 上游 `make_ming.py` 原樣跑，只換掉「生一句」：`media_kit.py ming --seed`（mlx）；挑選、截尾過濾、聽寫修正都是上游的 |
| 對決 `yue` | YuE2 ComfyUI（int8） | YuE2 mlx-Yue（`media_kit.py song --engine yue2`），上游的 `pick_song.py` 照樣量 BPM、對齊、排序 |
| `h3`、`amb`、`specs` 之後的 `h3` | ComfyUI＋int8／NVFP4 | 上游 `h3_shot.py` 原樣跑，送出的節點圖換成 GGUF（`h3_upstream.py` 的改寫） |
| 片 `music` | Music 3 ComfyUI | Music 3（mlx-audio，`music3_song.py`），上游照樣分離、挑人聲殘留最低的 |
| 片 `ending` | 標楷體、微軟正黑體 | 系統的標楷體與 Noto Sans TC；名單照實寫這台用的工具（不會寫成 RTX VSR、Qwen 或「在 Google Colab 執行」） |
| `cut` | RTX VSR 放大 | `media_kit.py upscale`：近景 Apple 內建；json 裡標 `"upscale": "wide"`（或 `dance`）的鏡、對決 `"dist": "WIDE"` 的鏡用 FlashVSR+ 2 倍 |
| 聽寫、對齊（`h3` 抓台詞、`review`、`songs`） | faster-whisper large-v3（CUDA） | 聽寫：WhisperX large-v3-turbo（共用 `whisperx-python`，Metal），不能用時改 faster-whisper（CPU）並印原因；`pron_guard.py`、`make_narration.py` 與 stable-ts 的對齊維持 faster-whisper（見下方〈聽寫：WhisperX 與 faster-whisper〉） |
| 其他（`edl`、混音、字幕、自審五遍、對決字卡與 `srt`） | — | 上游程式原樣 |

上游預設是 `voice_mode: h3_ref`（H3 自己念台詞）與 `DJ_TTS=ming`。要改走 BreezyVoice（上游的舊做法，也是念錯時「單句固定音軌」的一條路）：

- 片：在那句的 `line` 加 `"voice_mode": "fixed"`（整支片就在 `film.json` 最外層設），那一鏡已經拍過就先把舊的 `out/h3/<鏡>/clip.mp4` 移到垃圾桶，再 `run <片資料夾> voices h3 edl cut review`。上游剪接時看到片段比放大檔新，會自己重新放大。
- 對決：每次含 `dj` 或 `audio` 的 `run` 都在指令前加 `DJ_TTS=breezyvoice`（`audio` 也靠它找口白檔，沒加會去讀 Ming 的資料夾）。已經拍過 DJ 鏡就照 `rap-battle`〈聲音〉的規則重拍。
- 這兩條路都會把那幾句文字送到微軟 Edge-TTS 做台灣國語答案卷（`knowledge/聲音生成路由.md` 2026-11-10 的核准條件）：改用前先告訴使用者，這一片、這一次同意後，含片 `voices` 或對決 `dj` 的 `run` 才加 `--allow-edge-tts`，沒加就 `STOP：`；`film.json`／`battle.json` 標 `"commercial": true` 的營利作品加了也擋。加了會印出「已取得當次同意，台詞會送到微軟 Edge-TTS；營利作品不可用」。`commercial` 寫成 `true`、`1`、`"Commercial"`、「是」「營利」都算營利；json 讀不出來就停（不當成非營利）。沒加旗標時，film_mac 啟動的程式拿不到 Edge-TTS：PATH 最前面放一個只會 `STOP` 的 `edge-tts`（蓋過 python-tools 裡原本那個），`film_mac_site` 也擋掉 Python 的 `edge_tts` 模組（`python -m edge_tts`、`import edge_tts`）。BreezyVoice 本身在這台 CPU 上跑，每個候選約 13–64 秒（句子越長越久）、一句 8 個。`check` 最後一行列出這條路還缺什麼（`breezyvoice`、`vcswap`、`edge-tts`）。

## 人工關卡與自審（照上游，2026-11-28）

上游把一支片分成幾段，每段做完停下來給人看：範本 README 的人工關卡 1–3、docs/02 第 4 步「參考音聽一次，定案後不換」、rap-battle 子技能的七個階段（第 5 階段是使用者選定定妝照）；使用者說直接做到好才跳過，自檢照做。給人看之前，上游要 agent 先跑完自審（`docs/04_自審清單.md`、rap-battle 的 `references/review-checklist.md` 與 `video-spec.md`、對決範本 README 的工具表）。`make_film.py`／`make_battle.py` 自己只做其中一部分（接觸表、自己切鏡偵測、`review.py` 五遍、聲音檢查、DJ 句尾），而且失敗時多半只印出來、照樣往下；其餘是上游手動跑的工具。`film_mac.py run` 把這些都做到，並判讀上游只印不擋的結果：

| 關卡（分段） | 片 | 對決 | 自動跑的檢查 |
| :-- | :-- | :-- | :-- |
| 選歌 | — | `songtext yue` | `poly_check.py` 文字模式（破音字：寫完歌詞與 DJ 口白就查，送去生歌前改；逐字查教育部辭典，字會送到辭典網站）；`voice_diff.py` 拿候選跟前幾場比聲紋 |
| 聽歌與 DJ | — | `songs dj audio` | `poly_check.py`；新片先跑 `dj_align.py` 再跑 `poly_check.py --audio`（營利作品跳過，MMS_FA 不能商用）；`lyric_audit.py A B` 加上多唱字數比對與幻聽句；對齊被壓成 0.3 秒以下的句子；`gap_check.py`（只比用 `splice_resing.py` 接回的歌）；`level_scan.py out/audio/mix.wav`；`voice_diff.py` |
| 參考音 | `voices` | — | 每個有台詞的角色都有 `out/voice/ref_<角色>.wav`，列出來給人聽 |
| 定妝 | — | `chars scenes` | `castcheck.py` 角色臉孔盤點（見下方）；使用者選定三人定妝照與擂台才畫首幀 |
| 人工關卡 1 | `chars masters frames` | `frames` | `split_frame_check.py out/first`；片另跑 `castcheck.py`；對決另跑 `finger_sheet.py` |
| 人工關卡 2 | `h3` | `specs h3` | 缺片檢查（有 `spec.json` 沒 `clip.mp4`，或 spec 比片新）；`h3_shot.py` 的提示詞警告；`clipcheck.py`、`flashcheck.py --clips`、`stutter.py check`（STUTTER 自動 `fix`）、`blurcheck.py`、`colordrift.py`；片另查 `voice_picks.json`（聽寫沒有一字不差的句子）；對決另跑 `motion_check.py`、嘴部量測、`finger_sheet.py --clips`。對決在 `specs` 跑完、拍之前，先用 `h3_shot.py --dry-run` 檢查每一鏡的提示詞，有上游會拒拍的錯誤就停 |
| 人工關卡 3 | `amb edl music ending cut review` | `cut review srt` | `preflight.py check`、成片 `flashcheck.py`、`cut_sheet.py` 剪接點並排圖、手機版 ≤ 30 MB；片另判讀 `review.py` 五遍的結果、跑 `pron_guard.py --all-asr`、`framecheck.py`（每 0.5 秒一格、640 寬）；對決另把成片與手機版抽出音軌跑 `level_scan.py`，並量 A 最後一句與殺句之後 3 秒有沒有掉到無聲；最後建 `out/review/qa/issues.md`（問題清單）與 `out/review/acceptance.md`（驗收紀錄） |

- 每段跑完印出 `GATE：`（要人看什麼、下一段的指令；指令帶著這次用的 `--engines`、`--h3-size`、`--ver`、`--allow-…`）就停，不給階段也一樣；最後一段、加了 `--through-gates` 也會印最後那一關（人看完整成片、寫驗收紀錄才算交片）。只跑 `specs` 這種還沒做出要看的東西的，不印。開頭單獨的 `audio` 只重新混音，可以和 `specs h3` 或 `cut review srt` 一起跑（跟 `colab film` 的規則相同）。報告寫在 `out/review/qa/<關卡>.md`，每支工具的完整輸出在同一個資料夾。
- 結果分三種。**要修**：上游規定要修到 0 的，有缺片、閃爍、修完還在的 STUTTER、SHAKE、BLUR、接歌的人聲破洞、黑畫面、定格、響度不合、台詞重疊、台詞被鏡尾切掉、A 最後一句或殺句之後掉到無聲、手機版超過 30 MB、`preflight` 不通過，以及沒跑成或沒檢查完的工具（印出 Traceback、沒印出它自己的總結行，或上游自己寫「不算通過」；這些工具出錯時常常也以 1 結束，跟「有找到問題」同一個代碼，不能只看結束代碼）；`run` 以 5 結束，加了 `--through-gates` 也停。**要人看**：疑似拼圖、提示詞警告、自己切鏡、顏色漂移、動作量過低、嘴部排名、手指放大表、聽寫與讀音稽核、音量破洞、`preflight` 的待簽核、問題清單與 codex-review，報告列出要開哪個檔。**通過**。
- 人工關卡 3 交給人之前，Agent 先照上游的常退件清單（docs/04）與短劇子技能的 `checklists.md`（片；`GATE：` 會印出路徑），或對決的 review-checklist 一張張看完、修完，至少看一張 100% 原尺寸全幀；送 codex-review（`local-ai-short-film` 的 production-flow〈外部審核〉，每支片第一次送審前先問使用者），問題寫進 `issues.md`；最後請人看完整成片，結果寫進 `acceptance.md`（沒量的寫「沒量」）。`preflight` 待簽核的項目，報告裡印出含 `--out` 的完整簽核指令；不帶 `--out` 簽，簽核會寫到別的資料夾、自審永遠讀不到。
- 只審成片用到的鏡：對決照 `out/h3/timeline.json`，片照 `film.json` 的 `shots`；`amb` 階段的 `<鏡>_amb`（只用它的聲音）與舊的鏡資料夾不審；設了 `ONLY=`（上游重拍幾鏡的做法）就只審那幾鏡。鏡號直接交給 `clipcheck`、`flashcheck --clips`、`blurcheck`、`colordrift`、`stutter`。提示詞警告每鏡只看比它的 `spec.json` 新的那一份（拍的時候存的，沒有就看拍之前檢查的）；兩份都沒有（舊片、Colab 拍的片）就當場用 `--dry-run` 補查，查不了算要修。對決拍之前的提示詞檢查也只查這次要拍的鏡（沒有片，或 spec 比片新），`h3_shot.py --dry-run` 自己當掉也算錯誤、停下來。
- 判讀上要注意的：成片的 `flashcheck.py` 加 `--thr 3`（上游逐鏡模式判定全圖閃的跳幅）和時間軸（剪接點前後 2 格不算），標頭的影格數大於 0 就要人看；短片的時間軸從 `out/post/edl.json` 轉，`framecheck.py` 也帶。`review.py` 的報告比成片舊就當沒跑（上游失敗只印 ⚠）；色度雜訊只算標 `WARN` 的鏡。片的 `review` 沒跑時，剪接關的自審等它跑完才做。BreezyVoice 念的台詞沒有比對分數，聽寫和原文不一樣就列出來。片有台詞卻找不到聲音檔，列要修。嘴部量測沒跑成、`voice_diff.py` 少了 `campplus.onnx` 聲紋模型，都列要人看（驗收紀錄寫「沒量」），不擋片。
- STUTTER（每 4 格停一格）照上游用 `stutter.py fix` 修（光流補格，聲音不動）：原檔留在同一鏡的 `clip_before_stutter_fix.mp4`，修好的檔記在 `clip_stutter_fixed.json`（雜湊），之後重跑自審不會把原檔蓋掉；重拍出新的一條時，新的那條就是原檔。修完再查一次，還在的列為要修。
- `--through-gates` 只在使用者這次明說「直接做到好」時加，同意只算那一次；每一關的自審照跑，要修的照樣停，要人看的寫在報告，交片前一定要看完。

### 模糊檢查必過（片，2026-12-02 Arry 規定）

- 每支片的 h3 自審一定跑 `blurcheck.py`，判斷用本機門檻 **p10 ≥ 1.00**（`film_mac_qa.BLUR_P10`；單次要調門檻用環境變數 `FILM_MAC_BLUR_P10`）。上游門檻 0.90 在〈這張，最完美〉只抓到 S07（0.89），Arry 看得出糊的 S10（0.93）、S16（0.96）、S04（0.98）都被放過。
- **4 步鏡沒過**：判為要修。`film_mac.py run` 跑完 h3 的自審後，不問人，自動把這些鏡改 14 步重拍：
  1. 現在這條改名成 `clip_take<N>*`、`meta_take<N>.json`、`spec_take<N>.json`，不刪檔。停格修過的標記也一起改名，新的那條會重新檢查。
  2. `spec.json` 改成 `draft: false`、`steps: 14`，用上游 `h3_shot.py` 單拍那一鏡。上游短劇範本固定寫 `draft: true`，範本不改。
  3. 再跑一次上游 `make_film.py h3`：每一鏡都有片，所以不會再拍，只重抓台詞與抽格。
  4. 自審重跑一次。
- **14 步也沒過**：判為要人看，不再自動重拍（避免無限重拍）。大面積動作本來就有動態模糊，放大逐格和 4 步舊版比對；那支片的 S10 分數只從 0.93 到 0.94，但放大看清楚很多。看不出改善時，改動作描述或首幀。
- 時間：這台 14 步約每秒片長 18–19 分鐘，5 秒的鏡約 95 分鐘；4 步約 30 分鐘。有台詞的鏡重拍後，H3 會重念，台詞要再過一次聲音驗證（`voice-reply`〈Verify Before Delivery〉）。
- 判斷用的是整段片段：最糊的那格就算落在之後會剪掉的尾巴，也算沒過。
- 對決（battle）照舊只看上游的 BLUR 標記，不自動重拍。
- 離線測試：`python3 -m unittest discover -s <media-asset-kit>/tests -p 'test_blur*'`。
- 修完、重拍完用 `qa <片資料夾> <關卡>` 重跑那一關的自審（片：`voices`、`frames`、`h3`、`cut`；對決：`songs`、`audio`、`frames`、`h3`、`cut`）。已經交出去、不要再動的片加 `--check-only`，不修 STUTTER、不改任何片段；但報告照樣重寫（`out/review/qa/` 與各工具自己的輸出，例如 `out/review/clipcheck.json`，數字可能在小數點後差一點），所以要證明片沒被動過時，在 APFS 複本（`cp -cR <片> <暫存>/`，幾乎不佔空間）上跑，原資料夾前後算雜湊比對（2026-11-29 實測：h3 關卡重寫 5 個報告檔，片段一個都沒變）。Colab 做好、同步回這台的片也能直接跑 `qa`（不需要顯卡的工具）；片資料夾裡要有範本程式（`finger_sheet.py`、`poly_check.py` 等），缺的那支算沒跑成，`qa` 不拿上游範本裡那份來跑（那份會審、也會寫進上游資料夾的 `out/`，2026-11-29 修正）。
- 版本：`run … --ver N`。對決把 `--ver` 交給上游（成片檔名帶 `_vN`、接觸表 `fc_vN`）；短片的範本沒有版號，`film_mac` 在 `cut` 之後把成片與手機版、自審之後把 `out/review/qa/` 複製到 `out/versions/v<N>/`（沒給 `--ver` 是 v1，`--ver 0` 也算），下一版不會蓋掉上一版。`v<N>` 裡已經有另一版成片時（同一個版號重剪），這一版放 `v<N>-2`、`v<N>-3`…，舊的不覆蓋；上游剪到一半的 `*_f.mp4`、`.lock` 不算版本。
- 其他防護：短片的台詞是 voice-reply 產生的（有 `out/voice/vr/manifest.json`）時，含 `voices` 的 `run` 會擋下，`h3` 之後的階段要先過 `film_voice_reply.py check`（跟 `colab film` 一樣）。對決的 `image_backend` 是 `img25`（OpenAI 付費生圖）時，畫圖的階段先擋下，使用者同意張數與費用才加 `--allow-img25`。短片的片尾名單會依實際紀錄補上 Ming、真人錄音、`vc_swap` 換字、H3 FaceRefine。
- Mac 上的差異：
  - `finger_sheet.py` 要 `ultralytics`（AGPL-3.0）。上游只在遠景小臉修補的安裝裡把它裝進 H3 venv，所以 `media_kit.py install h3local` 現在也會裝（只在本機審片用），自審用 H3 的 Python 跑它；舊的安裝沒有它時，自審會說要重跑 `install h3local` 補裝。它用 Windows 反斜線組模型路徑，`film_mac_site` 的啟動修補把它換成 `$MEDIA_KIT_HOME/film-mac/airoot/tools/models/yolo/yolo11x-pose.pt`，第一次執行時 ultralytics 從官方 GitHub 下載（118 MB）。
  - 上游範本把 `h3_shot.py` 的輸出收起來不印，提示詞警告（動作不到 50 字、說話鏡沒分拍、超過 12 秒、尾幀＝首幀）原本看不到；`film_mac_tools/h3_shot.py` 把 `WARN`／`ERROR` 存到每一鏡的 `h3_lint.txt`，自審收進報告。
  - `pron_guard.py` 讀它旁邊的規則檔。`film_mac` 把上游的規則、本 skill 的讀音換字表 `scripts/pron_rules.json`（只放短片台詞用得到的引擎，副本一律 `auto: false`；`match`＋`char` 已在上游或本機規則裡、或從上游收窄來的那條不重複放；見 [pronunciation-rules.md](pronunciation-rules.md)），再加上這台自己的 `$MEDIA_KIT_HOME/film-mac/pron_guard_rules.local.json`（同樣的 `{"rules": [...]}` 格式；使用者每指出一個念錯的字就加一條）寫進 tools 資料夾，上游副本不動、`git pull` 不會卡住。上游 2026-12-02 起，配音輸入的自動換字只套用標了 `"auto": true`（布林值）的規則；沒標的只在自審列「輸入沒換」讓人看語境決定。本機那份每次合併前先逐條檢查（正規式能編譯、有 `src` 與 `char`、`tone` 是 1–4、`tts` 是字對字），有問題的那條不放進去並印出原因，免得一條寫錯讓整個讀音自審當掉；`auto` 不是布林值也會印出來。
  - `flashcheck.py` 的成片模式要 `{"shots": {鏡號: {start, dur}}}`，對決的 `out/h3/timeline.json` 是清單，自審先轉成 `out/review/qa/flash_timeline.json`（直接給清單會報錯）。
  - `gap_check.py` 拿接回後的人聲和原唱比，只在用 `splice_resing.py` 接回時才有意義：自審找片資料夾裡 `{"base","out","windows"}` 的接歌設定，`out` 是這首歌時才比，`GAP_VOCALS` 指向接好那首分出來的人聲軌。整首換成另一個版本（例如 YuE 的第二名）不是接歌，不比。
  - `voice_diff.py` 只認 `<BATTLE_FILMS>/*/battle/` 這種結構；自審把同層有 `battle.json` 的資料夾（加上 `BATTLE_PREV_DIRS` 列的）連結成這個結構再跑。
  - 角色臉孔盤點（`scripts/castcheck.py`）：上游 checklist 要新角色跟既有角色並排比、提到一支沒收錄的 `castcheck.py`（YuNet＋SFace）。這裡分三級：有 SFace 模型（OpenCV Zoo 的 `face_recognition_sface_2021dec.onnx`，約 37 MB，Apache-2.0，不自動下載）才量兩兩相似度，上游作者用自己 66 張定妝照校準的參考值是 ≥ 0.45 太像、0.40–0.45 要並排看，換畫風要重新校準，這裡只拿來排順序；只有 YuNet（對決的 frames 階段會下載，約 230 KB）就裁臉、量歪頭（兩眼連線 > 10°）與脖子被裁，兩兩並排給人勾；連 YuNet 或 OpenCV 都沒有就整張定妝照並排。片在人工關卡 1、對決在定妝關卡自動跑，看 `out/review/qa/castcheck/` 的 `faces.jpg`、`pairs_*.jpg`，在 `castcheck.md` 逐組勾「不像／太像」（表上記兩張圖的指紋；圖沒變，重跑保留已勾的，任一張重畫就清掉重勾）。模型檔壞掉或 OpenCV 太舊時退到下一級並寫在表頭，不會中斷。同系列舊片的角色用 `FILM_MAC_CAST_AGAINST=<舊片>/out/chars`（多個用 `:` 隔開）加進來比。
  - 剪接點並排圖（`scripts/cut_sheet.py`）：上游 checklist 要把同人同構圖的接點列出來、剪接點前後格並排看，但叫你「用自己的腳本」。剪接關卡從 `out/post/edl.json`（片）或 `out/h3/timeline.json`（對決）取切點，每個切點前後各 3 格（間隔 2 格，前面最後一格就是切點前一格）拼成 `out/review/qa/cutsheet/cut_*.jpg`；切點前後兩格很像（32×18 灰階縮圖平均差 < 6）的標「可能跳接」排在最前面，同構圖的跳接與刻意的對位剪接看起來一樣，由人判斷。只用 ffmpeg 與 Pillow。切點不在片長內、抓不到格、沒有畫面，或剪接表有切點卻一張圖都沒做出來，都判要修（工具結束碼 1），不會當成「只有一鏡」。
  - 嘴部量測（`scripts/film_mac_qa_tools.py mouth`）上游沒有工具：用對決範本已在用的 YuNet 臉部偵測找嘴角，依鏡表的人數只取最大的那幾張臉，在實際用到的那段算嘴部逐格變化，排出唱的鏡最少動、不唱的鏡最常動的幾支給人看；它是排名，不是門檻。殺句後的音量（`… tail`）同一支。
- 已知誤報：對決成片的 `flashcheck.py` 會列出範本 `battle_gfx.py` 自己畫的特效（韻腳字閃白、攻擊爆開、「雙押！」這類 COMBO、切進閃回的閃白），微積分之戰亮度跳 3 以上 211 格、跳 10 以上 13 格，多半在鏡尾前 0.1–0.2 秒；抽看其中 4 處（F01、R01、N04、N06）都是「押韻！」「雙押！」特效；H3 自己的閃爍要看人工關卡 2 的逐鏡 `flashcheck --clips`。`split_frame_check.py` 會把畫面中央的麥克風直桿、左右兩色的舞台燈當成拼圖接縫（微積分之戰 L03、N03、N06 都是單一畫面）；`clipcheck.py` 對走位多的對決鏡常標 CHECK（`review` 的切鏡偵測有扣掉走位，比較準）；`colordrift.py` 會把打光變化算進去。這些都列為要人看，逐張確認。
- 實測（2026-11-28，微積分之戰 v1 做完後用 `qa … --check-only` 逐關補跑，片子沒動，片段與成片雜湊前後一樣；獨立審查的 22 個錯修好後五關重跑一次，片段、首幀、歌、混音與成片的雜湊仍然一樣，各關結果與下列相同，只有成片閃爍改判）：
  - 選歌：`poly_check.py` 標出 16 處；第一次逐字上網查約 13 分鐘（約 1300 個詞，存在 `out/review/moe_cache.json`，之後重跑幾秒）。DJ 口白的「誰、微、擊」這類字，生成器多半照大陸讀音念，上游要求改同音字。同層沒有前幾場對決，`voice_diff.py` 沒得比。
  - 聽歌與 DJ：新片的 `dj_align.py` 與 `poly_check.py --audio` 跑通；`lyric_audit.py` 兩首約 5 分鐘。這台用 large-v3-turbo 聽寫，伴奏重的句子會冒出「請不吝點贊訂閱」「優優獨播劇場」這類幻聽字串（7 句），代表那句沒聽出來，要人聽，不是唱錯；混音比歌詞多 2 字以上的有 15 句，rap 的聽寫本來就不準，逐句切窗聽。`A_v2` 是 YuE 的第二名整首，不是接歌，`gap_check.py` 不比。混音的音量破洞在 0:08–0:11、1:00 換場前後、1:06、1:27 與 2:18 之後的片尾。
  - 人工關卡 1：疑似拼圖 3 張都是誤報，手指表 5 張。
  - 人工關卡 2：要修的有 L04 整個畫面閃三次、每 4 格停一格 9 鏡、來回抖 22 鏡（14 步的 D01 也有）、動作糊邊 12 鏡；要人看的有自己切鏡 23 鏡、顏色漂移 12 鏡、動作量過低 1 鏡（R04，尾幀鎖首幀的反應鏡），嘴部最少動的是 L01（片段總覽四格幾乎一樣）。這場拍的時候還沒有存提示詞警告，被範本吞掉；事後自審對 47 鏡補跑 `h3_shot.py --dry-run`（約 3 秒）共 100 條：每鏡都有的「描述裡否定字太多」47 條（範本固定加的約束句）、動作不到 50 字 28 條、說話鏡沒分拍 16 條、尾幀＝首幀把人鎖住 9 條。這場的鏡表就是上游範例場（49 鏡，動作 16–45 字、沒有分拍），上游範例本身就是這些警告，所以列為要人看、不擋；新寫或改寫的鏡照上游寫法（動作 50–150 字、說話鏡拆成 Beat 1／Beat 2）。照上游，人工關卡 2 的項目要在剪接前修完，這場是剪完才補跑。來回抖標得這麼多，可能和這台用 GGUF 權重有關，沒有和上游的 int8 比過（11-26 決定只留 GGUF）。人工關卡 2 的自審 47 鏡約 4 分鐘（第一次另外下載 118 MB 的姿勢模型）。
  - 人工關卡 3：規格與響度通過、手機版 27.1 MB；頓挫篩檢 10 段與整片實播待人簽核。成片閃爍第一次判讀錯了（看結束代碼，成片模式永遠以 0 結束），改讀標頭影格數後列出 211 格，抽看的都是範本的押韻特效（見上方〈已知誤報〉）。混音在殺句後無聲 1.75 秒（B 設了 `end_on_hold`，上游不做殘響），成片與手機版被觀眾歡呼補滿，3 秒內都有聲音。

## 跑單支上游工具（`tool`）

```bash
python3 "$F" tool [--py voice|h3] [--comfy] [--allow-edge-tts] <片資料夾> <腳本> [參數…]
```

- 腳本依序在這幾處找：給的路徑、片資料夾、上游 `tools/`、上游範本資料夾。環境和 `run` 一樣（字型 `FONT_*`、`AI_ROOT`、`PY_VOICE`、聽寫改走 WhisperX、torchaudio／torch／glob 修補），工作資料夾是片資料夾。`--py` 預設 Voice 環境（有 Pillow），`h3` 換 H3 的 venv；`--comfy` 先開 ComfyUI（會送節點圖的工具用）。
- **`--py`、`--comfy`、`--allow-edge-tts` 要寫在片資料夾前面**：寫在腳本後面會被當成上游工具自己的參數（`argparse.REMAINDER`），film_mac 不會看到（寫錯位置會 `STOP：`）。
- 腳本只在上游範本資料夾找到時（片資料夾缺那支範本程式），先把範本程式複製進片資料夾再跑那份（片資料夾已有的不換），不在上游副本跑：範本程式會讀寫自己旁邊的 `out/`，在上游跑會改到上游副本、審錯資料夾（和 `qa` 同一個風險；`qa` 不能改片資料夾，所以改成不跑）。`run` 每次都會把範本程式換成上游目前的版本。
- 會把台詞送到 Edge-TTS 的工具（`breezyvoice_pick.py`、`make_narration.py`、`gen_voice.py --engine edge`；檔名不分大小寫、連結到這些檔也算，`--eng edge` 這類縮寫也算）要加 `--allow-edge-tts`，條件同上方 BreezyVoice 路線。`make_film.py`／`make_battle.py` 一律用 `run`；上游範本的付費工具 `kie_suno.py`、`suno_replace.py`、`img25.py` 不給跑，改用本技能的 `kie_suno.py`（先估價、查工具評估）或 `run --allow-img25`。
- 2026-11-27 在測試片實跑過：`clipcheck.py <資料夾>`、`stutter.py check <mp4…>`、`blurcheck.py <mp4…>`、`preflight.py check <成片.mp4>`（報告在 `out/cut/preflight/`）、`flashcheck.py --clips <片資料夾>/out/post/vsr`（給放著 `<鏡號>.mp4` 的資料夾；給 `out/h3` 會數到 0 鏡）、`framecheck.py <成片>`（23 格兩張總表，1 秒）、`colordrift.py <片資料夾>/out`（4 鏡 0 鏡超標）、`split_frame_check.py <片資料夾>/out/first`（見 production-flow 的工具表）、`pron_guard.py <lines.json> <wav 資料夾> --all-asr`（18 秒）。`tool` 的資料夾參數一定要是有 `film.json` 或 `battle.json` 的片資料夾，檢查別處的檔案也一樣（給檔案的完整路徑）。
- 試拍片段別信門檻：672×384 的片段 `stutter` 報 SHAKE、`blurcheck` 報 BLUR（p10 0.84 < 0.9）。上游的門檻是在 1344×768 上定的，試拍片段用眼睛判斷。
- 其他用法（指令寫在 `local-ai-short-film` 的 `references/production-flow.md`）：`pron_guard.py`、`assemble_read.py`（加 `--py h3`）、Ming 單句固定音軌的 `make_ming.py <jobs.json>`（film_mac 版，`jobs.json` 照上游格式）、上架包的 `check_pack.py`。
- `gap_check.py` 要設 `GAP_VOCALS=<人聲檔>`，不設會去找 `song/<A|B>_vocals.wav`。
- 生歌與挑歌的三支（`ace_song.py`、`yue_song.py`、`pick_song.py`）在沒有 `film.json`／`battle.json` 的普通資料夾也能跑，單首歌照上游流程用（見 song-vocals.md〈Apple Silicon Mac：ACE-Step〉）；其他工具仍要片或對決資料夾。

## 新 Mac 驗收

元件裝好後，用上游範本前三鏡加 `--h3-size 672x384` 跑全部階段，要看到：自審五遍全過、台詞聽寫 1.00、約 −15.5 LUFS、`check` 顯示 Noto Sans TC。之後把試拍片段（`out/h3/<鏡>/clip.mp4`）移到垃圾桶；忘了移，正式 `run` 的防呆也會擋下。

## 怎麼換掉工具（給要維護的人）

- `film-mac/tools/`（在 `MEDIA_KIT_HOME`）：每次執行重建，上游 `tools/` 每支都用符號連結接過來，只有 `film_mac_tools/` 裡同名的幾支換掉（`breeze_batch`、`gen_image`、`gen_music3`、`h3_shot`（只在 `--h3-size` 時改 spec 尺寸，其餘照上游）、`make_ming`、`upscale_vsr`、`yue_song`、`ace_song`（上游 ACE-Step Plan C 的替身，2026-11-27 加；這台只有 XL turbo，風格裡的 BPM 改成參數）。上游程式讀 `AI_TOOLS` 找工具。
- `film_mac_site/sitecustomize.py`：放在上游程式啟動的每個 Python 的 `PYTHONPATH`（有 `MEDIA_KIT_FILM_MAC=1` 才作用）。它裝上 H3 節點圖改寫，並在第一次 import 時修補 faster-whisper（只讀文字的檢查交給 WhisperX，其他改 turbo＋CPU、用 ffmpeg 解碼）與 torchaudio（`set_audio_backend`、沒有 torchcodec 時的讀寫）。ComfyUI 本身不帶這些修補。
- BreezyVoice：上游 `breezyvoice_batch.py` 在 `AI_ROOT/BreezyVoice/code` 執行、讀旁邊的 `model/` 與 `winstub/`；`film_mac.py` 在 `film-mac/airoot/BreezyVoice/` 連到 `breezyvoice` 元件的 `code`、`model`、`venv`，`winstub/tn` 連到它的文字正規化替身，torchaudio 的相容修補由 `film_mac_site` 負責。`edge-tts` 放進只含它的 `film-mac/path/` 加到 PATH 最前面（上游 `gen_voice.py` 從 PATH 找；`voice-bin` 裡有個 `python`，不能放進 PATH）。
- `PY_H3`＝H3 venv、`PY_VOICE`＝`film-mac/voice-bin/python`（轉到 vcswap 的 venv，旁邊放 `audio-separator` 連結；vcswap venv 的 bin 也放一個，因為 `pick_song.py` 在「執行它的 Python 旁邊」找）、`PY_BREEZE`＝系統 Python（跑替身再轉 mlx-audio）、`AI_ROOT`＝`film-mac/airoot`（分離模型連結；對決字卡避臉的 YuNet 模型第一次會從 OpenCV 官方下載約 230KB 到這裡）。

## 實測（2026-11-26，Mac mini M5 Pro 64GB）

- 片：上游範本前三鏡（2 句台詞、1 鏡環境音），`--h3-size 672x384`，一個指令 39 分鐘跑完 11 個階段：圖 13 分鐘（Codex 6 張、Gemini 1 張；Codex 有一張圖片資料回傳被截斷，自動改 Gemini）、配音 32 秒、H3 三鏡加抓台詞 885 秒（兩句聽寫相似 1.00）、環境音鏡 244 秒（原生音效裡有人聲，上游照規則不用）、配樂三版 424 秒、片尾 25 秒、剪接 96 秒、自審 16 秒（五遍全過、成片聽寫 1.00、−15.7 LUFS）。成片 22 秒，字幕與片尾名單正確。
- 片的 BreezyVoice 固定音軌：同一支片把 S3「老師，我的作業被狗吃掉了。」改成 `fixed`，移開舊片段後跑 `voices h3 edl cut review` 共 533 秒：`voices` 182 秒（Edge-TTS 答案卷、BreezyVoice 8 個候選各 13–18 秒、7 個聽寫全對，挑 s6，腔調分數 0.833）、S3 用固定音軌拍 H3 299 秒、剪接 25 秒（只重新放大 S3）、自審五遍全過，成片聽寫兩句都 1.00。
- 對決：上游〈微積分之戰〉縮成兩人各 4 句、21 鏡（7 鏡演唱），沒有 Suno，13 個階段全部在這台跑完（分兩段，第二段 `ONLY` 只拍 3 鏡）：
  - `yue` 兩人各抽 4 首 344 秒；`songs` 131 秒（A 的 4 首都不是目標 144 BPM，照上游填 `yue_bpm: 89.1`，B 有一首 143.6；上游警告兩人 BPM 不同）；`dj` 151 秒（Breeze TTS 2 參考音＋mlx 版 Ming）；`audio` 0.6 秒，整場 61.8 秒。
  - `chars` 345 秒、`scenes` 97 秒、`frames` 1811 秒，26 張圖全部是 Codex CLI；`specs` 寫出 19 鏡。
  - `h3` 三鏡（DJ 4.5 秒、兩位各 3 秒，672×384）737.5 秒，每鏡 233–266 秒，剪接檢查三鏡都沒有自己切鏡；`cut`（含放大）106.6 秒、`review` 16 秒、`srt` 19 條。成片 1080p 80MB、手機版 26MB，`out/` 共 658MB。沒拍的鏡照上游用首幀靜圖。
  - 自審報 DJ 句尾在 7.25 秒被砍。聽寫認得出「…發明微積分？」的「分」，但作者聽得出明顯較短：mlx 版 Ming 把 36 字的開場口白每 24 字切一段生成，第二段剛好結束在「分？」，Ming 收尾時把它切短（上游的 ComfyUI 節點用參考音時 50 字才切，整句一次念完）。`ming_tts.py` 改照上游後重念、重拍 DJ 鏡，結果見下一點。聽寫認得出字不代表沒被切短，自審報這一項一定要人聽。片頭標題比範本長時兩邊會被切掉，標題要短。
  - 改照上游後，四句 DJ 口白移到旁邊重念（`dj` 133 秒）、DJ 鏡 K04 重拍（270 秒）、重剪：四句都沒有硬切點，自審的 DJ 句尾檢查是「無」。開場那句整句一次念完，聽寫的問號、驚嘆號變成逗號、句號；作者聽過新版，「分」與語氣都可以。
  - 同一場改 `DJ_TTS=breezyvoice` 重做 DJ：Edge-TTS 答案卷、BreezyVoice、挑選都照上游跑完，四句共 32 個候選 1159 秒（每個 21–64 秒，長句較久）。聽寫全對的候選：換場 1/8、裁決 2/8，開場與收尾 0/8（收尾聽成「誰贏了大蛋烈烈啊…」），上游照規則在 `dj` 停下，要改 `dj.tts` 的寫法（標注音、加停頓）或換說法再跑。這台用同一個參考音時 Ming 四句都過，所以對決 DJ 在 Mac 仍以 Ming 為先，BreezyVoice 只在 Ming 不合格時用。
  - 整場 49 鏡用原尺寸拍：2026-11-27 實測原尺寸 1344×768、DMAD 4 步，73 格 751 秒、124 格 1903 秒（同樣 124 格的 672×384 是 293 秒，約 6.5 倍；格數越多越不成比例地慢）。對決每鏡多在 90–124 格，49 鏡約要 14–26 小時，整台不能做別的事，開拍前一定先報、由使用者決定是否整晚跑。
  - 2026-11-28 整場跑完（49 鏡，其中 47 鏡拍 H3、2 鏡是靜圖）：`chars` 4 分鐘、`scenes` 1 分鐘、`frames` 4.4 小時（雲端額度用完、退本機又重畫，見下面〈首幀突然變得很慢〉）、`h3` 18.9 小時（68,205 秒）、`cut` 48 分鐘（6 個遠景鏡用 FlashVSR+、其餘 Apple 內建放大）、`review` 43 秒、`srt` 47 條，從開跑到成片約 24 小時。成片 155.8 秒，1080p 216MB、手機版 27MB，`out/` 共 2.6GB。H3 每鏡的時間照格數與步數分，見 `h3-local.md` 實測表：4 步 90 格平均 19 分鐘、141 格 38 分鐘；14 步 90 格 52 分鐘、107 格 76 分鐘。
  - 那場把 `chars scenes frames specs h3 cut review srt` 寫在同一行跑，兩個人工關卡和上游規定的自審都被跳過，成片才被看出很多快手勢糊掉；`run` 現在會自己停在關卡（見〈人工關卡與自審〉）。原尺寸下重拍一鏡要 20 分鐘以上，剪完才重拍還要再跑 48 分鐘的 `cut`，所以人工關卡 2 的自審和人看一定要在剪接前過。

## faster-whisper 與 openai-whisper（2026-11-26 實測後決定照上游）

上游 Voice 環境兩個都裝，程式裡每一處聽寫與對齊都呼叫 faster-whisper（`WhisperModel`、`stable_whisper.load_faster_whisper`），openai-whisper 只是 stable-ts 的相依套件。這台用同一批素材比 large-v3-turbo：

| | faster-whisper（CPU int8） | openai-whisper（CPU） | openai-whisper（MPS） |
| :-- | :-- | :-- | :-- |
| H3 兩句台詞聽寫 | 兩句 1.00，8.0 秒 | 兩句 1.00，4.5 秒 | 失敗（MPS 沒有 float64） |
| YuE2 一首 4 句的 stable-ts 對齊 | 8.4 秒 | 6.6 秒，每句起訖差不到 0.02 秒 | — |
| 模型 | Hugging Face 快取（全域聽寫路線那份） | 另外下載 1.5GB | — |

結果一樣，所以不用 openai-whisper，只照上游裝著。2026-12-15 起聽寫改走 WhisperX，見下一節。

模型不同的 A/B（2026-11-27）：上游的門檻（`h3` 收台詞 0.7、BreezyVoice 挑音、自審第 2 遍、`pron_guard` 0.85）是在 large-v3 上調的。拿 31 段實際音檔（BreezyVoice DJ 候選 16 段、Ming DJ 4 段、BreezyVoice 台詞候選 7 段、H3 台詞 4 段）用上游自己的評分（`breezyvoice_pick.py` 的 `norm`、拼音＋聲調比對）比：large-v3（CPU int8）、large-v3-turbo（CPU int8）、turbo（ctranslate2 的 Metal 後端）三組的過與不過 31 段全部一致（各 13 段過），平均相似度 0.773、0.776、0.766，只在本來就沒過的難句上互有高低。所以門檻照用；分數偏低、或聽寫和原文不同的句子仍一律用耳朵聽。唱詞另外對照過（`rap-battle` 的〈Apple Silicon Mac〉）：兩個模型分數相近，但快歌兩個都聽不出來，large-v3 還會把伴奏段幻聽成影片片尾的訂閱字樣。速度：turbo CPU 167 秒、large-v3 CPU 258 秒、turbo Metal 25 秒。

## 聽寫：WhisperX 與 faster-whisper（2026-12-15 使用者指定，先比對再換）

上游程式不改，`film_mac_site/sitecustomize.py` 看是誰要用 faster-whisper 來決定：

| 呼叫端 | 引擎 | 為什麼 |
| :-- | :-- | :-- |
| `breezyvoice_pick.py`、`asr_pick.py`、`stt.py`（`h3` 收台詞、`amb`）、`review.py`、`lyric_audit.py`、`resing_lines.py`、`vc_swap_mac.py` | WhisperX | 只讀文字與整段起訖 |
| `pron_guard.py` | faster-whisper | 0.85 門檻看 Whisper 的逐字機率，WhisperX 只有對齊分數 |
| `make_narration.py` | faster-whisper | 照最後一個字的結束時間裁尾；WhisperX 給的偏早，14 段正常旁白會誤裁 9 段（faster-whisper 3 段） |
| `pick_song.py`、`dj_align.py`、`make_battle.py`、`run_shared.py` | faster-whisper | stable-ts 用模型物件做對齊 |

比對（55 組：正常旁白 14、念錯 14、句尾被切或中間漏字 14、一支短劇成片的台詞 13，各過四道門檻共 220 個判定）：WhisperX（Metal）和 faster-whisper 有 7 個不同，多半是「減四」寫成「-4」這類數學寫法；念錯的 14 組在「必須全對」的兩道門檻都沒放行。門檻照用。那支短劇用 `review.py --asr` 實跑，13 句分數完全相同，61 秒變 18 秒。WhisperX 用 CPU 時不同的有 13 個，所以預設用 Metal。唱詞 24 句漏聽的字數相近（19 對 20），但列出來要人聽的多 2 句。

- 程式在 `video-processing-automation/scripts/whisperx_client.py`（替身）與 `whisperx_worker.py`（常駐，模型只載一次）。開 VAD 時用 faster-whisper 的 Silero VAD：WhisperX 內建的會把純配樂聽成「作詞作曲」。
- 看 stderr 的 `[asr] engine=whisperx …`；WhisperX 沒裝、載入失敗或單段失敗時印 `[asr] fallback=faster-whisper reason=…`，之後都用 faster-whisper。交付時照實回報。
- 開關：`FILM_MAC_ASR=faster-whisper` 全部改回；`FILM_MAC_WHISPER_DEVICE=cpu|mps` 指定裝置（faster-whisper 預設 CPU，設 `mps` 先試 Metal）；`FILM_MAC_WHISPER=<模型>` 換 faster-whisper 的模型，設了也會全部改回 faster-whisper（例如 `large-v3`，要多下載約 3GB，先問使用者）。
- 重驗門檻：上游或 WhisperX 大改版後，拿有原稿的旁白與成片台詞重跑一次比對再信任結果。

## 踩坑

- **`push_end`（尾幀推）中途被打斷**：上游換檔的那一兩秒被強制結束、又剛好碰上雲端同步搬檔，下次開跑可能判斷不出狀態而停下。這時先別刪 `.old_*`、`push_pass2_*`、`push_fixed_new_*`，逐檔確認哪一份是新片；macOS 上換名做到一半，同一份檔會留下兩個名字，下次開跑會停下等人確認。不要手改 `push_dryrun/` 裡的檔（試跑會重寫）；同一個輸出資料夾一次只跑一個工作；`push_end` 只用在只有首幀的單鏡。
- **首幀突然變得很慢**：看 `<片>/out/codex/gen_image.jsonl`，`engine` 變成 `qwen-edit`／`qwen-image` 就是雲端兩條都失敗、退到本機（2026-11-27 起 `cloud_fail` 欄寫原因，執行記錄也會印）。同一天晚上改成：`--engines` 預設只有 `codex`，雲端失敗時整場停下、最後一行 `ASK：…`，問過使用者才往 Gemini、本機 Qwen 換，不會再自己退到本機。那晚遇到的三種：Codex 的登入被撤銷（`token_revoked`，要在 Mac 重新 `codex login`，Agent 不代登）、Codex 方案的用量上限（重新登入後又畫了 11 張就到頂，log 寫幾點恢復）、Gemini 當天的生圖額度用完（429，幾小時後自動恢復）。原因現在由 `codex_image.py` 從 log 讀出來，連恢復時間一起寫進 `cloud_fail`。49 鏡的長片光首幀就可能用完一天的雲端額度：分兩天跑，或等額度恢復。本機畫的首幀那晚 11 張裡有 9 張要重畫（錯亂拼貼、鏡距不對、沒有擂台），所以不要直接接著做 H3：先停在 `frames` 看總覽圖，換圖做法見 rap-battle〈歌〉的「整場一次排到底，人工關卡和自審都被跳過」。本機 Qwen 的首幀有 3 張參考圖時每張約 29 分鐘、沒參考圖約 4 分鐘；流程每張都會先試雲端，恢復後自動改回，不必重跑。開長片之前先各試畫一張確認兩條雲端都通。
- **ffmpeg 9 拿掉了 `-filter_complex_script`**（這台是 ffmpeg 9.0.2）：自己寫指令時改用 `-/filter_complex <檔>`。
- **H3 一次只跑一件**：同時跑本機 Qwen、Drama 3、Music 3、YuE2、LoRA 訓練或另一支 H3 會搶記憶體，見 [h3-local.md](h3-local.md)〈實測〉。
- **mlx-Yue 遇到 `PYTORCH_ENABLE_MPS_FALLBACK=1` 或 `PYTORCH_MPS_FAST_MATH=1` 會拒絕執行**（不是它驗證過的執行方式）；H3 需要前者，所以 `media_kit.py song --engine yue2` 啟動 YuE2 前一律拿掉這兩個與做片的修補設定。
- **超長提示詞被當成檔名**：`codex_image.py`、`media_kit.py` 的 `--prompt` 可以給文字或檔案路徑，超過 255 位元組的文字拿去判斷「是不是檔案」會丟出 File name too long；已改成判斷失敗就當文字。
- **stable-ts 用模組名稱認 faster-whisper 模型**：替換的 `WhisperModel` 類別要沿用原本的模組名稱，不然對齊時會走 openai-whisper 的路、找不到 `dims`。
- **YuE2 的拍速**：這台抽 4 首，3 首落在 89 BPM、1 首 185 BPM，沒有一首是目標 144；照上游的做法在 `rappers.<A|B>.yue_bpm` 填實際量到的值，或多抽幾首。兩首 BPM 不同時上游會警告 A→B 接不準。
- **Ming 的分段長度要照上游**：mlx-audio 的 Ming 每 24 字切一段，段尾的字會被收短；上游節點用參考音或內建聲音時 50 字才切。`ming_tts.py` 已照上游（聲音設計仍是 24 字）。DJ 口白超過 50 字時一樣會切，自審的 DJ 句尾檢查報出來就要人聽。
- **縮短歌詞或鏡表做試拍**：上游會報「鏡頭太短（< 0.8 秒）或順序錯」並列出鏡號，照它改 `battle.json` 那幾鏡的 `at` 再跑；這是上游的檢查，不是 Mac 的問題。
- **Codex 生圖偶爾回傳截斷的圖片資料**：存不成 PNG；`codex_frames.py`、`gen_image.py` 都會自動改 Gemini。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_FILM_MAC_MD_4632CAF0F8

# media-asset-kit/references/h3-local.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/h3-local.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/h3-local.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_H3_LOCAL_MD_01E5D814C8'
# MiniMax H3 在 Apple Silicon Mac 本機跑（h3local）

`local-ai-short-film` 的上游用 NVIDIA 跑 H3（官方 int8 DiT＋int8／NVFP4 文字編碼器，ComfyUI）。Mac 改用 unsloth 的 GGUF（剪枝 Ref2VA Q8_0 DiT＋Qwen3-VL Q4_K_M 文字編碼器），節點圖照上游 `tools/h3_shot.py`。上游實測未剪枝和剪枝版看不出差別。int8 檔在 Mac 上其實讀得進去：comfy kitchen 有純 PyTorch 的 eager 後端，上游 int8 的 Fun ControlNet 實測能跑；官方 int8 DiT 和 NVFP4 文字編碼器沒在 Mac 試，維持 GGUF。文字編碼器另有一處和上游不同：上游 `h3_shot.py` 預設用它自己的 Qwen3-VL 32B Heretic int8（去審查版；16GB 顯卡組合才用官方 NVFP4），這台用 unsloth 的 Q4_K_M GGUF，兩者的差別沒量過。

## 安裝

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" install h3local          # 列出下載量（約 47GB）與授權，exit 3
python3 "$K" install h3local --yes    # 使用者同意後才加；裝完試做 256×160、1 秒；8189 的 ComfyUI 還開著時會停下來（試做會送給舊程式）
```

- 要 Apple Silicon、統一記憶體 64GB（只在 64GB 實測過）、`uv`、`git`，硬碟約 50GB。
- 安裝內容：ComfyUI（`Comfy-Org/ComfyUI` 預設分支，有原生 H3 節點與 `minimax` 文字編碼器類型）＋ComfyUI-GGUF（`city96/ComfyUI-GGUF`），Python 3.12 venv 裝 PyTorch（MPS）與兩者的套件，另裝上游審片工具 `finger_sheet.py` 要的 `ultralytics`（AGPL-3.0，只在本機審片用，2026-11-28 起）；模型放 `h3/models`，用符號連結接進 `ComfyUI/models/unet`、`text_encoders`、`vae`；DMAD 4 步 LoRA（`ZhengmingYu/DMAD`）下載後，用上游自己的 `tools/dmad_lora_convert.py`（安裝時從上游 repo 抓）轉成 ComfyUI 格式。
- ComfyUI-GGUF 讀不了 unsloth 的 GGUF（stable-diffusion.cpp 格式，沒有架構資訊），`scripts/h3_gguf_patch.py` 在 `loader.py` 加四處修補；可重複執行。上游改版讓修補對不上時，它會停下來、不改任何東西，這時先看上游是否已經支援。更新時安裝器會先還原 `loader.py`、更新、再修補。
- 授權：MiniMax H3 Community License 排除美國、歐盟、英國、南韓（在那些地區散布或展示生成內容也一樣），公開內容要標示是 AI 生成。ComfyUI 是 GPL-3.0、ComfyUI-GGUF 是 Apache-2.0、上游程式是 MIT。

## 跑一鏡

`h3_local.py` 只用來快速試提示詞：它自己組節點圖，用 ComfyUI 的 SaveVideo 存檔，只有約 3 Mbps（上游踩坑 #18）。正式鏡頭用下方〈直接跑上游工具〉的 `h3_upstream.py h3_shot <spec.json>`：上游的六段提示詞檢查、`push_end`、高位元率存檔都在裡面。

```bash
R="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_local.py"
python3 "$R" --first-frame out/first/S1.png --prompt-file S1_prompt.txt --secs 5 --out out/h3/S1
python3 "$R" --first-frame out/first/S2.png --ref-image out/chars/zhe.png --ref-audio out/voice/ref_zhe.wav \
  --prompt-file S2_prompt.txt --secs 5 --out out/h3/S2 --keep-server     # 連拍好幾鏡時留著伺服器
```

- 輸出 `clip.mp4`（24fps、有聲音）與 `h3_meta.json`。ComfyUI 只聽 `127.0.0.1:8189`，沒在跑就自己開，做完自己關（加 `--keep-server` 就留著）。
- 首幀是 `<Picture 1>`，會釘在第 0 格；`--ref-image` 依序是 `<Picture 2>`、`<Picture 3>`…；`--ref-audio` 依序是 `<Audio 1>`～`<Audio 3>`（角色聲音，最多 3 段）。多人鏡只給首幀、不加身份參考圖（加了會多出一個人）；單人鏡可以加，提示詞要寫明它只是外觀參考（上游 `docs/03` 第 3 節，寫法見 `local-ai-short-film` 的 `references/production-flow.md`〈這套流程的核心經驗〉）。
- 寬高一定要是 32 的倍數（潛空間分塊）：1344×768（上游尺寸）、672×384 都可以，768×432 會失敗。長度照上游 4–12 秒，格數自動取 17n＋5。
- 預設是上游的日常定稿 DMAD 4 步（LoRA 1.0、4 步、euler、sigma shift 影片 12／聲音 2）；`--full14` 是不加 LoRA 的 14 步，只用在上游的四種例外：骨架控制的舞蹈、群舞、含淚的細膩表情、Combat LoRA 拉滿。抽到好的就用，不要同一個 seed 改 14 步重拍（畫面會變）。
- 動作 LoRA 放進 `h3/ComfyUI/models/loras/` 後用 `--lora 名稱.safetensors:強度`（可重複）。強度照上游實測：Combat_V2 0.7、GunFu 0.9；要保住首幀時，Motion_Repair 不要開高強度。

## 直接跑上游工具（h3_upstream.py）

上游的 `tools/*.py`（`h3_shot`、`make_whitemodel`、`h3_edit`、`face_refine`…）送給 ComfyUI 的節點圖是照 NVIDIA 寫的。`scripts/h3_upstream.py` 讓這些工具原封不動在 Mac 上跑：送出前把 `UNETLoader`／`CLIPLoader` 的 NVIDIA 權重換成 GGUF（`UnetLoaderGGUF`／`CLIPLoaderGGUF`）、拿掉要 NVIDIA 的注意力節點（`ModelAttentionBackend`、`VedaSparseAttention`、`BlockSparseAttention`），把寫死 `127.0.0.1:8188` 的工具導到本機 8189。上游工具在 `h3/upstream`（`install h3local` 用 sparse clone 抓 `tools/`、`setup/` 等，也含 `agent/` 五份子技能、`docs/` 與根目錄的 `README.md`、`AGENT_SETUP.md`）；Mac 上讀子技能與文件都用這份，和實際執行的程式同一版。

```bash
U="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_upstream.py"
python3 "$U" --list                                         # 上游有哪些工具
python3 "$U" h3_shot out/h3/S1/spec.json --out out/h3/S1    # 上游 spec 格式（"draft": true＝DMAD 4 步）
H3_KEEP_SERVER=1 python3 "$U" make_whitemodel src.mp4 --out wm.mp4 --size 672x384
```

- 會自己換用 H3 venv 的 Python；ComfyUI 沒開就自己開，做完關掉（`H3_KEEP_SERVER=1` 留著）。
- ComfyUI 核心節點有幾處只在 NVIDIA 上順，`scripts/comfy_mac_compat.py`（安裝時放進 `custom_nodes/media_kit_mac_compat`，不加節點，只在啟動時修補）處理三件事，都是白模（`make_whitemodel`）踩到的：
  - MoGe 的抗鋸齒縮放沒有半精度版本，改用 float32 算。
  - MoGe 在共用記憶體的 Mac 上被 ComfyUI 放在 CPU，一格跑超過 12 分鐘；改放 GPU 後 14 秒。
  - SAM 3D Body 的骨架累乘要 float64（MPS 沒有），那一小段改在 CPU 算；它用 bfloat16 會撞 Metal 的矩陣乘法斷言、整個 ComfyUI 直接中止，載入時改用 float32。
- 工具的參數、spec 格式、輸出都照上游；說明看各工具開頭的 docstring。

## 舞蹈與打鬥：白模動作參考（h3motion）

上游 2026-10-14 起的做法：把一段參考影片（自己有權用的舞蹈或動作）轉成灰色 3D 人偶影片，當 H3 的動作參考（`<Video 1>`），角色照首幀的人、動作照人偶。

```bash
python3 "$K" install h3motion          # 列下載量（白模模型約 7.2GB、動作與換角色 LoRA 約 1GB），同意後加 --yes
U="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_upstream.py"
H3_KEEP_SERVER=1 python3 "$U" make_whitemodel ref_dance.mp4 --out wm.mp4 --size 672x384 --overlay   # 尺寸照鏡頭
python3 "$U" h3_shot shot.json --out out/h3/S5      # spec 裡 "camera_video": {"file": "wm.mp4", "kind": "motion", "people": 1}
```

- `--overlay` 另存 `wm_overlay.mp4`（人偶疊在原片上），先看動作有沒有對上再拿去生成。
- 單人用 RT-DETR 框人（`--people 1`，預設）。兩人以上加 `--people 2 --colors red,blue`：SAM 3.1 追蹤、上游的 `whitemodel_color` 節點每人一個顏色，工具會印出每個顏色在第 0 格的哪一邊，spec 的 `camera_video.colors` 照 `subjects` 的順序填（左邊那位是紅色就把紅色寫在他那一格）。實測（2026-11-26）：672×384 兩人對打 73 格 310 秒，紅藍兩個人偶都追對（出拳、閃躲、迴旋踢）。
- 上游另一條骨架控制是 Fun ControlNet Union 2.0（spec 的 `"control"`，int8 檔 4.53GB）。Mac 上能跑（拿同一支白模影片當控制影片，DMAD 4 步 482 秒），但跟得比白模動作參考鬆：雙手頭頂合掌變張開、叉腰的手垂下來，又比較慢；和上游 10-14 的結論一樣，舞蹈用白模，`h3motion` 不下載 Fun ControlNet。
- 參考影片的長度要跟鏡頭一樣（`--start`、`--frames`，格數 17n＋5），人站的位置盡量跟首幀一樣（`--crop`）。舞蹈、打鬥照上游一鏡到底：白模動作參考加首尾幀，一鏡最長 158 格；切成短鏡或用特寫躲開動作，上游都被退件。
- Blender 預演輸出的攝影機導引片也能當鏡頭參考：spec 寫 `"camera_video": {"file": "…"}`，不加 `kind`，`h3_shot` 會在提示詞裡寫明 `<Video 1>` 只是鏡位與空間參考。2026-11-27 Mac 實測：Blender 無介面算 3 秒推鏡（512×288、73 格），首幀照第一格布局用 Codex 畫，`h3_upstream.py h3_shot` 在 672×384 拍 269 秒，成片照著推近（黑板越來越大、課桌靠近）。`camera_video` 不能和 `push_end` 一起用。
- 導引片接進一個指令做片（`film_mac.py run`）：上游短片範本的 `make_film.py` 不認 `camera_video`（上游自己也是手寫 spec），所以那一鏡先在 `h3` 關卡之前手拍，再讓範本跳過它：① 照範本會寫的 spec 手寫 `out/h3/<鏡>/spec.json`（`first_frame` 指 `out/first/<鏡>.png`；`shots[0]` 的 `subjects`、`action` 照 film.json；有台詞的鏡在 `audio` 掛 `out/voice/ref_<角色>.wav`），加 `"camera_video": {"file": "<導引片>"}`；② 導引片的格數要等於這一鏡的 17n＋5 格；③ `h3_upstream.py h3_shot out/h3/<鏡>/spec.json --out out/h3/<鏡>` 拍到 `clip.mp4`；④ 再跑 `film_mac.py run <片> h3`，已有 `clip.mp4` 的鏡不重拍，照常收台詞。之後如果 film.json 改了那一鏡，範本會照新的 spec 重拍、蓋掉導引片版本，改完要再手拍一次。

## 換角色（h3_edit，h3motion）

```bash
python3 "$U" h3_edit /abs/path/edit.json --out out/h3/S3_swap     # "recipe": "body_swap" 換整個人，"head_swap" 只換頭
```

- `edit.json` 的格式照上游 `tools/h3_edit.py` 開頭說明；`source_video`、`identity_image` 寫絕對路徑（相對路徑會從目前資料夾找，不是 json 所在資料夾）。
- 實測 body_swap：672×384、3 秒、14 步 795 秒，女老師換成參考圖的男老師，教室、鏡位、張嘴時間點都不變。新角色要跟原本的人明顯不同才換得動（上游實測）。

## 遠景小臉修補（face_refine，h3facerefine）

```bash
python3 "$K" install h3facerefine      # 列下載量（FL2VA GGUF 21.4GB、turbo LoRA 2GB、臉部偵測 52MB）與授權，同意後加 --yes
python3 "$U" face_refine out/h3/S4/clip.mp4 --ref chars/zhe_bust.png --who "外觀描述（英文）" --out out/h3/S4/facerefine
```

- 交片前、放大之前做。臉平均 50px 以上會自己跳過（修了看不出差）；先加 `--track` 只追臉，確認選到對的人（`--select top_most` 等）。
- 實測：672×384 單人舞、臉 30px，修補 304 秒，五官從一團糊變清楚、像定妝照；原音軌鎖住。上游在 RTX 5090 約 30 秒一鏡。
- 用到上游清單的 turbo LoRA 與臉部偵測模型，FL2VA DiT 改用 unsloth 的 GGUF（上游的 int8 檔沒在 Mac 試）。ComfyUI-H3-FaceRefine 的檔案選取路由預設能讀任何路徑，`h3_local.py` 啟動 ComfyUI 時一律設 `H3_FACEREFINE_STRICT_PATHS=1`，只讀 ComfyUI 資料夾。NativeAudioLock 沒有授權檔：只在本機用、不轉散布，安裝時比對讀過的那一版的 SHA-256。

## 提示詞（上游官方六段格式）

```text
subject_definitions:
<Subject 1> is <角色：年齡、臉、髮型、眼鏡、上衣與下半身>, whose appearance comes from <Picture 1>.
<Picture 1> is the first frame of [Shot 1], fixing the camera position, framing, set layout and lighting.
<Audio 1> is the voice-timbre reference for <Subject 1> (S1).        ← 有 --ref-audio 時才寫

summary:
[keyframe completion] The target video is one continuous shot in <場景>, beginning from <Picture 1>. <Subject 1> (S1) speaks 1 short line.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - identity, face, age, hairstyle, body build and clothing are retained.
<Picture 1> ([Shot 1] first frame): fully_preserved - camera position, framing, set layout and lighting are retained.

detailed_description:
[Shot 1] Starting from <Picture 1>, <動作：哪個部位、方向、幅度、次數，依開始→發展→結果>. <Subject 1> (S1) says <d>[Chinese] 台詞。</d> Her mouth opens clearly on every syllable. LOCKED-OFF STATIC CAMERA on a tripod. NO black letterbox bars.

overall_soundscape:
<環境聲>

non_diegetic_music:
None.
```

- 沒台詞的鏡寫明 `He does not speak and his mouth stays closed.`；動作照上游寫 50–150 字。這段範本給 `h3_local.py` 試提示詞用；正式鏡頭的提示詞由 `h3_shot` 從 spec 組出來。上游的其他寫法（多人鏡寫 `Exactly N people`、推近用 spec 的 `push_end`、背後有門窗容易冒人）見 `local-ai-short-film` 的 `references/production-flow.md`。

## 實測（2026-11-26，Mac mini M5 Pro 64GB）

計時看 ComfyUI `/history` 的執行時間，不看牆鐘（佇列裡有別的工作時牆鐘會多算）：`h3_local.py` 的 `h3_meta.json` 兩個都記（`exec_seconds`、`seconds`）。H3 跑的時候不要同時跑本機 Qwen、Drama 3、Music 3、YuE2、LoRA 訓練或另一支 H3，也不要讓別的 session 共用 8189：搶記憶體會慢很多（上游在 NVIDIA 上量到約 10 倍）。

| 鏡頭 | 尺寸／長度 | 14 步 | DMAD 4 步 |
| :-- | :-- | :-- | :-- |
| 水彩空景推鏡 | 512×288、124 格 | 330 秒 | 170 秒 |
| 真人老師講台詞（Codex 首幀） | 672×384、73 格 | 380 秒 | 211 秒 |
| 真人男童細膩表情（Codex 首幀） | 672×384、73 格 | 420 秒 | 231 秒 |
| 首幀＋參考圖＋參考聲音 | 512×288、124 格 | 400 秒 | — |
| 真人老師講台詞（上游尺寸） | 1344×768、73 格 | — | 751 秒 |
| 手寫 spec 老師講台詞（上游尺寸，2026-11-27） | 1344×768、124 格 | — | 1903 秒（每步約 393 秒） |
| 對決整場 47 鏡（上游尺寸，2026-11-28，牆鐘） | 1344×768、90 格 | 3135 秒（1 鏡） | 平均 1135 秒（33 鏡，1028–1481） |
| 同上 | 1344×768、107 格 | 4583 秒（1 鏡） | 平均 1462 秒（6 鏡，1353–1891） |
| 同上 | 1344×768、141 格 | — | 平均 2267 秒（5 鏡，2206–2398） |
| 同上 | 1344×768、158 格 | — | 2896 秒（1 鏡） |
| 真人含淚特寫 | 672×384、73 格 | 410 秒 | 188 秒 |
| 四人群舞 | 672×384、73 格 | 400 秒 | 221 秒 |
| 兩人對打＋Combat_V2 1.0 | 672×384、73 格 | 481 秒 | 221 秒 |
| 白模動作參考（單人舞） | 672×384、73 格 | 895 秒 | 361 秒 |
| 白模本身（`make_whitemodel`） | 672×384、73 格 | 115 秒 | — |

- 一般對話與表情鏡：4 步和 14 步的動作、表情、臉部細節幾乎一樣，台詞兩邊都聽寫一字不差；4 步皮膚稍平滑、推鏡較少、環境音較小。
- 上游的 14 步例外在 Mac 上也成立：群舞的 4 步，快速揮動的手拖出紅黑殘影；對打加 Combat LoRA 拉滿，4 步在出腿、閃躲時身體糊成條紋、臉不見，14 步都乾淨。含淚特寫差最少，14 步淚痕稍明顯。
- 上游預設每鏡 4 步（spec 沒寫 `draft` 就是 `true`），對決範本 49 鏡只有 2 鏡寫 14 步。上游 `blurcheck.py` 的判斷是：手和身體邊緣糊掉，來自動作又快又大，不是步數；修法是把 `action` 改成慢而清楚的動作、道具拿穩、換 seed，非快不可的手勢才用 14 步。2026-11-28 微積分之戰原尺寸補跑，47 鏡有 12 鏡標 BLUR（丟報告、劈手、羽毛筆劈兩下、群眾拋紙這類），14 步的 2 鏡都沒有。拍完一定跑 `blurcheck`、`stutter`（`film_mac.py` 在人工關卡 2 自動跑，見 [film-mac.md](film-mac.md)〈人工關卡與自審〉）。
- 上游尺寸 1344×768 跑得動：3 秒 DMAD 4 步 751 秒，ComfyUI 程序記憶體峰值約 27GB；2026-11-28 對決整場量到 90 格（3.6 秒）平均 19 分鐘、141 格（5.6 秒）38 分鐘、158 格 48 分鐘（`make_battle` 執行記錄的每鏡時間，含每鏡載入模型；那段時間 GPU 沒有別的工作）。672×384 約快 3.5 倍，適合試提示詞；換尺寸畫面會變，同一個 seed 不會得到同一個鏡頭。
- 14 步（不掛 DMAD）的時間：2026-11-27 同一張首幀、672×384、3 秒，`h3_shot` 拍 365 秒；同尺寸 DMAD 4 步是 233–269 秒，約慢 1.4 倍（載入模型、文字編碼與解碼是固定開銷，不隨步數增加）。上游尺寸固定開銷占比小得多：2026-11-28 對決的 14 步鏡 90 格 3135 秒、107 格 4583 秒，比同長度的 4 步平均慢 2.8–3.1 倍；整場排程照這個倍數估。
- 白模動作參考：新角色（Codex 首幀）逐格照人偶跳，4 步和 14 步的動作與畫面幾乎一樣。測的是中等速度的舞，比群舞的快速甩手慢；動作很快時照上游用 14 步。多了 `<Video 1>`，同長度比一般鏡慢約 1.6 倍。
- 動作 LoRA（Combat_V2、GunFu、Motion_Repair、Motion_Repair_V2、速度滑桿）在 GGUF 模型上全部載得進去（伺服器記錄沒有 `lora key not loaded`），檔案本身就是 ComfyUI 鍵名，不用轉。
- 首幀＋參考圖＋參考聲音：首幀釘住、長相照參考圖、台詞一字不差，使用者試聽確認聲音像參考音。
- ComfyUI 的 comfy kitchen INT8 注意力、Veda 稀疏注意力、triton 都要 NVIDIA，Mac 不開，只是比較慢。
- ComfyUI 在共用記憶體的 Mac 上把文字編碼器放在 CPU（日誌寫 `load device: cpu`）。試過改放 GPU：含淚特寫 4 步 190 秒、放 CPU 188 秒，沒差，維持預設。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_H3_LOCAL_MD_01E5D814C8

# media-asset-kit/references/minimax-h3.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/minimax-h3.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/minimax-h3.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_MINIMAX_H3_MD_1C16007C15'
# MiniMax H3 雲端影片

`scripts/minimax_h3.py` 只用 Python 標準函式庫，呼叫 MiniMax 開放平台的影片生成 V2 API（`https://api.minimax.io`，可用環境變數 `MINIMAX_API_BASE` 改）。官方文件：<https://platform.minimax.io/docs/guides/video-generation>。

## 金鑰

- 存放：`~/.codex/secrets/minimax_api_key`（Windows 為 `%USERPROFILE%\.codex\secrets\minimax_api_key`），或環境變數 `MINIMAX_API_KEY`。程式不印出金鑰。
- 取得：使用者本人在 MiniMax 開放平台登入、選隨用隨付（H3 只能用這種方案）、儲值、在 API Keys 頁建立金鑰並複製；再執行 `save-key --from-clipboard`，存好會清空剪貼簿。
- `key-check` 呼叫「列出任務」，不會產生費用。

## 兩種模式（API 規定只能二選一）

| 模式 | 送什麼 | 適合 |
| :-- | :-- | :-- |
| 首幀模式 | 提示詞＋首幀（可加尾幀） | 構圖要和首幀完全一樣；台詞由 H3 依提示詞自己念（有台詞時先告知並詢問，聲音不受男聲／女聲路線控制） |
| 參考模式 | 提示詞＋最多 9 張參考圖、3 段參考影片、3 段參考聲音 | 要照指定的配音對嘴、或要維持多個角色長相；首幀只能當參考圖，構圖會有出入 |
| 純文字 | 只有提示詞 | 空景、示意；比例不能用 `adaptive`（`--ratio` 預設 16:9） |

限制：圖片 256–5760px、寬高比 0.4–2.5、單張 ≤30MB；參考影片 mp4／mov、每段 2–15 秒、合計 ≤15 秒、單檔 ≤50MB；參考聲音 wav／mp3、每段 2–15 秒、合計 ≤15 秒、單檔 ≤15MB；整個請求 ≤64MB。程式在送出前全部檢查一次。

本機小檔（8MB 以下）直接以 base64 內嵌；大檔與 `.mov` 先上傳到平台（`/v1/files/upload`，用途 `video_generation_input`，平台保留 7 天），改用 `mm_file://` 引用。也可以直接給公開網址。

模型：`MiniMax-H3`（768P／2K，4–15 秒）、`MiniMax-H3-Max`（較快，480P／768P，5–15 秒）。沒有 seed 參數，重拍結果是隨機的；任務結果網址有時效，程式會立刻下載。

## 首幀、角色圖與動作的寫法（兩種送法都看）

首幀（Mac 上多半用 `image-generator` 畫）、給生圖用的角色參考圖與動作描述，照 `local-ai-short-film` 的 `references/production-flow.md`〈首幀與鏡頭寫法的實測補充〉〈自審與拍攝的實測補充〉〈角色、空間與聲音的補充〉檢查，每鏡抽幾次也照那裡。那些是原專案在本機與 Colab 的 H3 上踩到的坑，雲端 API 沒有人實測過，多半也適用，當檢查項用。不適用的部分：`seed`、`draft`、`last_first` 這類本機參數、`h3_shot.py` 手寫 spec 的做法、角色參考音的長度與範本的 `mix` 設定。雲端沒有 seed，那裡寫的「換 seed 重拍」在這裡就是再送一次，每次都會扣費。

## 直接寫提示詞（不用 `--shot` 時）

- 一段話寫清楚：主體、動作、場景、光線、鏡頭（固定、推近、跟拍…）、風格；有台詞時寫出誰說什麼。
- 畫面上要出現的中文字不要交給 H3 生成（容易變成亂碼），剪接時再疊字。
- 每鏡 4–12 秒最穩；超過 12 秒鏡頭容易漂移或自己切鏡。
- 中文提示詞可以直接送；要更細的寫法，參考官方範例 <https://platform.minimax.io/docs/guides/video-prompt>，或用 `--shot` 走官方六段格式。

## 費用（2026-10-10 查核，以帳單為準）

| 項目 | 價格（美元） |
| :-- | :-- |
| H3 768P／2K | 每秒 0.08／0.13 |
| H3-Max 480P／768P | 每秒 0.05／0.08 |
| 輸入圖片 | H3 每個任務前 5 張免費，之後每張 0.04；H3-Max 前 2 張免費，之後每張 0.074 |
| 參考影片 | 依輸入秒數，按輸出解析度的價格算 |
| 參考聲音 | 免費 |
| 768P→2K 重製 | 每秒 0.05 |

價格來源：<https://platform.minimax.io/docs/guides/pricing-paygo>。估一支 40 鏡、每鏡 6 秒的片：`estimate --duration 6 --count 40` → 約 US$19.20（還沒算重拍）。原專案團隊一支 40 鏡的片有 13 鏡要重來、最難的兩鏡各抽了 6 次，所以給使用者看總價時，把鏡數乘 2 當保守估算（同上例 `--count 80`，約 US$38.40），並說明難鏡可能更多；實際抽法是一鏡不合格才再送，見上方〈首幀、角色圖與動作的寫法〉指的那份。

## 送出的關卡

1. `run` 或 `regen` 先印計畫：模型、解析度、長度、每個輸入檔、估計費用、注意事項。
2. 沒有 `--yes`：寫好 `prompt.txt`，exit 3，不送出。把估價告訴使用者。
3. 使用者同意後加 `--yes`。估價超過 `--max-usd`（預設 2）會 exit 4。專案還沒有通過驗證的 `TOOL_EVALUATION.md`（從 `--out`、`--shot` 往上找，或 `--tool-evaluation <路徑>`），或 `gen-minimax-h3-cloud` 列不是 `selected`／`fallback`，會 exit 6、不送出；同一個專案已核准的評估直接沿用，`regen` 沿用該資料夾 `meta.json` 記的那份。
4. 送出後每 10 秒查一次狀態；完成就下載成 `clip.mp4`（重製為 `clip_2k.mp4`），`meta.json` 記錄 task_id、估價、實際用量。
5. 等太久（預設 30 分鐘）會留下 task_id 並 exit 5，之後用 `status <task_id> --download --out <資料夾>` 接回來。排隊中的任務可以 `cancel`（不扣款）。

錯誤對照：401 金鑰錯、402 餘額不足、422 內容被判定敏感（改寫提示詞或換圖）、429 限速（送出時自動退避重試 3 次）。

## 接 local-ai-short-film 的鏡頭規格

`run --shot spec.json` 讀那套流程的鏡頭 JSON（格式見其 `tools/h3_shot.py` 開頭說明），並直接載入它的 `build_prompt` 與 `lint`，產生官方六段格式的提示詞。找 `h3_shot.py` 的順序：環境變數 `LOCAL_AI_FILM_TOOLS` → `LOCAL_AI_FILM_HOME` → `$AGENT_DATA_HOME/local-ai-short-film/` 的參考副本 → `C:\AI\tools`。

轉換規則：

- `--mode auto`：鏡頭有參考聲音、身份圖或預演影片就用參考模式，否則用首幀模式。選到首幀模式、而且鏡頭有台詞時，送出前先告知使用者台詞會由 H3 自己念並詢問；要指定聲音就加參考聲音改走參考模式。
- 只把真的會送出的素材寫進提示詞：首幀模式拿掉參考聲音、身份圖與預演影片；參考模式拿掉尾幀。
- 長度無條件進位成整數秒（3.75 → 4），多出來的在剪接時裁掉。
- `seed`、`steps`、`size` 等本機參數雲端不支援，會被忽略並提示。
- 提示詞 lint 有錯就不送，確定要送才加 `--force`。

這樣做出來的是一鏡一鏡的 `clip.mp4`。原流程的 `make_film.py` 其他步驟（Qwen 首幀、Music 3 配樂、NVIDIA 放大）仍需要 Windows＋NVIDIA；在 Mac 上，首幀改用 Agent 內建生圖（`image-generator`），配音用 `voice-reply`（Ming、BreezyVoice 沒在 `engines.json` 打開的 Mac 上，旁白從 Breeze Blue 起跑、要克隆的聲音走 Breeze Blue 雲端；BreezyVoice 只在打開它的 GPU 電腦上場），配樂與剪接用現有工具。

## 授權與標示

- 使用 API 時依 MiniMax 平台的服務條款；開源權重的社群授權另外排除美國、歐盟、英國、南韓，在那些地區發布前自行確認。
- 公開內容要標示為 AI 生成；商業產品要明顯標出「MiniMax H3」。
- 會上傳提示詞與所有輸入素材到 MiniMax；機密內容不要用。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_MINIMAX_H3_MD_1C16007C15

# media-asset-kit/references/paid-cloud-video.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/paid-cloud-video.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/paid-cloud-video.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_PAID_CLOUD_VIDEO_MD_568547A799'
# 付費雲端影片路線：Seedance 2.5／MAGI-2（Kie.ai）

本機 H3 拍不好的複雜動作鏡（丟接東西、撬開、抱重物走路、打鬥），上游的短劇做法允許在使用者同意後改送雲端模型。這兩條路線都要付費、都要帳號，素材會上傳到 Kie.ai。先照 `local-ai-short-film` 的 `references/production-flow.md`〈H3 拍不好的複雜動作鏡〉用免費的本機做法，修不好才考慮這裡。

| 路線 | `TOOL_EVALUATION.md` 的列 | 程式 | 狀態 |
| :-- | :-- | :-- | :-- |
| Seedance 2.5（`bytedance/seedance-2-5`） | `paid-seedance-kie` | `scripts/kie_video.py` | 需付費、需帳號；有轉接程式 |
| MAGI-2 | `paid-magi2-kie` | 沒有 | 需付費、需帳號；上游沒有收錄程式，Kie.ai 文件頁 2026-12-07 打不開，價格頁也查不到，先不做轉接 |

## 需要 Arry 做的事

1. 到 https://kie.ai 註冊帳號（Kie.ai 是第三方轉接服務，不是字節跳動官方）。
2. 儲值點數。點數與美元的換算、各模型單價以 https://kie.ai/pricing 為準。
3. 在 Kie.ai 後台建立 API key，用 `python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py" save-key` 存進 `{{CODEX_HOME}}/secrets/kie_api_key`（和 Suno 路線共用同一把 key，權限 600，內容不會印出），再跑 `kie_suno.py key-check` 確認。
4. 決定這支片要不要用，並在專案的 `TOOL_EVALUATION.md` 加上 `paid-seedance-kie` 這一列、寫成 `selected` 並寫明理由。這是選填列：沒寫就當 `excluded`，舊的評估不用補也能通過驗證，但 `kie_video.py --yes` 會擋下。

Agent 不註冊、不儲值、不建立 key，也不把 key 寫進環境變數設定檔或專案。

## 計價與每支片的成本

- 官方價格：https://kie.ai/seedance-2-5（模型頁）與 https://kie.ai/pricing（總表）。2026-12-07 模型頁寫的每秒點數（不帶參考影片；本轉接程式不送參考影片）：480p 28 點、720p 63 點、1080p 158 點、4K 251 點；1 點 US$0.005，也就是 200 點約 1 美元。總表的「每秒 17 點起」是帶參考影片時的最低價，不適用這裡。上游實測 720p 含聲音也是每秒 63 點。
- `kie_video.py` 依 `--resolution` 照上面的表估價。送出前先開模型頁核對當天價格，不同就加 `--credits-per-second <點數>`（要大於 0）；表裡沒有的解析度會停下，要求加這個參數。
- 每鏡秒數取整數、至少 4 秒、最多 30 秒。每支片的成本＝各鏡秒數相加 × 每秒點數。例：6 秒對話鏡＋4 秒無台詞鏡，720p 約 (6＋4)×63＝630 點，約 US$3.15；同樣兩鏡 1080p 約 (6＋4)×158＝1580 點，約 US$7.90。
- 上游規則是每鏡只送一版，不行就拆成更短的鏡再送，不要同一鏡反覆重送；估價時照「一鏡一版」算，並告訴使用者重送會再收一次。

## 用法

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_video.py"
python3 "$K" routes                                        # 兩條路線、狀態、key 在不在（只看檔案在不在，不讀內容、不連網）
python3 "$K" estimate out/h3/S07/spec.json out/h3/S12/spec.json
python3 "$K" submit out/h3/S07/spec.json --out out/sd25 --dry-run   # 印出會送出的內容：不讀 key、不連網、不上傳
python3 "$K" submit out/h3/S07/spec.json --out out/sd25           # 沒加 --yes：印估價後 exit 3
python3 "$K" submit out/h3/S07/spec.json --out out/sd25 --yes     # 使用者同意後才加
python3 "$K" poll --out out/sd25                                  # 不用 --yes，但會讀 key、連網查已送出的任務（不扣點）；每 20 秒查一次，最多 --timeout 秒（預設 1 小時），做好下載成 out/sd25/<鏡>.mp4；還沒做完 exit 1，稍後再跑
```

- 吃的是 `h3_shot.py` 同一份分鏡 spec（每鏡一個 `spec.json`）。
- `--yes` 只管會花錢的送出（`submit`）。`poll` 不用 `--yes`：它要用 key 連網，查已經送出的任務並下載做好的片，不會扣點；`routes`、`estimate`、`submit --dry-run` 才是完全不讀 key、不連網。
- **送出前一定先問使用者**：把 `estimate` 的每鏡秒數、點數、美元總額，與「首幀和角色參考音會上傳到 Kie.ai」一起給使用者看，取得同意才加 `--yes`。
- 擋下時印出的範本列裡有 `<…>` 佔位文字，原樣貼上一定驗證不過，要改成這支片的理由與使用者同意的價格。
- 加 `--yes` 時依序擋下：沒有 key（`NO_KEY`，exit 2）、`TOOL_EVALUATION.md` 沒過，或 `paid-seedance-kie` 這一列沒寫、寫成 `excluded`／`fallback`，只有 `selected` 放行（exit 6，訊息會印出要加的那一列）、Kie.ai 點數不夠整批（exit 1）。三關都在第一次上傳之前，擋下就是沒送出、沒扣款。
- 送件模式：有台詞而且 spec 有 `audio.voice_ref`（或 `audio.fixed`）→ 參考模式（首幀當參考圖、角色參考音只當音色）；有台詞但沒有參考音 → 擋下，角色真的沒有參考音才在 spec 寫 `"self_voice": true`；沒有台詞 → 首幀模式。Kie.ai 規定首幀與參考素材不能混用，所以參考模式的首幀不會被釘成第 0 格，提示詞改成要求照首幀構圖開場。
- 送過的鏡記在 `<out>/tasks.json`，重跑會跳過；失敗的鏡也不會自動重送，要重送先刪掉那一鏡的紀錄。

## 拍好之後

- Seedance 會重念台詞（參考音只學音色），接回後要重新逐句聽寫；只吃一個角色參考音，多人對話鏡先拆成單人；不能鎖尾幀。
- 接回片子、片尾工具名單與 `TOOL_EVALUATION.md` 的理由欄寫明哪幾鏡用了它與實際花費（`tasks.json` 有送出前後的點數）。

## 出處

送件模式、提示詞的段落順序與「一鏡一版」的規則參考 shanshiba-workflow 的 `tools/sd25_shot.py` 與 `docs/03_規則與踩坑.md`（MIT，© 2026 山獅霸的多重宇宙 mathruffian-dot），程式由本 skill 改寫；請求欄位照 Kie.ai 官方文件 https://docs.kie.ai/market/bytedance/seedance-2-5 。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_PAID_CLOUD_VIDEO_MD_568547A799

# media-asset-kit/references/pronunciation-rules.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/pronunciation-rules.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/pronunciation-rules.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_PRONUNCIATION_RULES_MD_9AA60FBCEB'
# 讀音換字表（TTS 前換字＋交片前讀音自審）

規則檔：`scripts/pron_rules.json`（上游 61 條改寫，其中左傳、祕魯、秘魯 3 條是 `hint_only` 提示）。程式：`scripts/pron_rules.py`（只用標準函式庫，各引擎的 venv 都能載入）。

## 兩個用途，同一份規則

1. **合成前換字**：`ming_tts.py`、`breezyvoice_tts.py`、`drama3_tts.py` 把台詞送進模型前，套用這個引擎的規則（本表加上使用者自己的 `pron_guard_rules.local.json`，兩者標 `auto: true` 的都會自動換），把容易念錯的詞換成同音同調字。只改送進引擎的文字，字幕與劇本照原字；換了哪些字會印在畫面上（`[pron] 傍晚 → 棒晚`）。參考音的逐字稿不換（要和錄音一字不差）。單次關掉：`MEDIA_KIT_PRON_RULES=0`（也接受 `false`、`off`、`no`）。本表壞掉時合成直接停下（結束碼 1，說明原因），不會沒換字就念出來；本機規則壞掉的那條只略過並印出原因，`auto` 寫成字串（`"true"`）會警告、那條不自動換。BreezyVoice 的舊檔以換字後的文字判斷要不要重做：加了新規則，同一句會重念。
2. **交片前自審**：`film_mac.py` 把同一份規則併進上游 `pron_guard.py` 讀的規則檔（上游規則在前，本表接著，使用者自己的 `pron_guard_rules.local.json` 最後）。只放短片台詞會用到的引擎（`all`、`h3`、`ming`、`breezyvoice`；只記在 `suno` 的不放）；同一個 `match`＋`char` 已在上游或本機規則裡的、或是從上游規則收窄來的（`upstream_match`），本表那條不再放，免得同一句被查兩次。併進去的副本一律標 `auto: false`：上游的 `apply_tts()` 會把所有 `auto` 規則套到配音輸入、不分引擎，目前短片流程沒有呼叫它，但之後的範本若呼叫，只記在 Ming 的換字（M.V.、蘇諾）不會混進 H3 的輸入。

## 欄位

和上游 `pron_guard` 相同，再加 `engines`：

| 欄位 | 意思 |
| :-- | :-- |
| `match` | 字幕原文的正規式，含前後文，用來分辨破音字 |
| `char` | 要量音高的字；`*` 是命中那段的最後一個字 |
| `tone` | 正確聲調 1–4 |
| `tts` | `{原詞: 換成的同音字}` |
| `asr` | 另外看不帶提示的聽寫 |
| `auto` | `true` 才在合成前自動換；`false` 只列成建議，由人看語境決定（中文沒有分詞，換字的鍵可能跨詞命中，例如「協調包車」裡有「調包」） |
| `engines` | 在哪些引擎出過問題；`all`＝不分引擎 |
| `src` | 為什麼有這條 |
| `hint_only` | `true`＝只給提示（不自動換、不併進 `pron_guard`） |
| `upstream_match` | 收窄過比對範圍的條目記下上游原本的 `match`，併進 `pron_guard` 時用來去重 |

`auto` 的判斷（2026-12-07 逐條審過）：只留換的字不管有沒有跨詞都是同一個讀音的（例如凸、併、幀、資優換成同音字，跨到別的詞也不會念錯），或 `match` 已經把情境收窄到不會跨詞的（`A I` 前後緊接英文字時不換）。12-07 再逐條用 5 句複查，現在 19 條（見文末〈12-07 自動換字複查〉）。其餘破音字一律只列建議。

**左傳、祕魯、秘魯只提示、不換**：這兩組的比對範圍收窄了三輪（排除前字、正面表列書名與國名情境），審查仍找到跨詞誤換，例如「往左傳中」（往左邊傳球再傳中）、「神秘魯國」（神秘的魯國）。所以三條都改成 `hint_only: true`、沒有 `tts`：合成時一律不換，試跑與合成前只列「念完要聽」，是書名或國名就由人手動改寫（左撰、必魯）。它們也不併進 `pron_guard`，交片前的自審照用上游原本那幾條。

換字只在規則的 `match` 命中處發生：換字的鍵要落在命中範圍裡，或整個包住命中範圍（「凸出」包住規則的「凸」）。所以「背書包」不會被換成「備書包」。

## 依引擎分類

`engines` 可用的名稱：`all`、`ming`、`breezyvoice`、`breeze2`、`drama3`、`h3`、`suno`、`voxcpm2`、`edge`。某個引擎用到的規則＝`engines` 含 `all` 或含該引擎的那些。

| 引擎 | 專屬的條數 | 典型問題 |
| :-- | :-- | :-- |
| 不分引擎（`all`） | 40（其中左傳、祕魯、秘魯 3 條只提示） | 破音字念成另一個音（背、教、行、卡、量）、少見詞與古文（暴虎馮河、朝聞道；《左傳》只提示）、臺灣口語或寫法不同（聖筊、阿嬤、亞馬遜）、字母詞的寫法（`A I`） |
| `h3`（MiniMax H3 自己念台詞） | 14 | 把詞念成另一個常用詞（資優→自由、正取→爭取、作業→座右）、平捲舌與聲母掉音、同一場前面的字把後面帶歪 |
| `ming` | 4（另有 1 條與 `suno` 共用） | 英文 AI 後面接的第一個中文字、英文詞（MV、Suno）、繁體輸入被轉成簡體後讀音改變、柏念成ㄅㄞˇ |
| `suno`（唱歌模型） | 2（另有 1 條與 `ming` 共用） | 地名與古詩的破音字、台語口語詞 |
| `breezyvoice` | 0 條專屬 | 另有 `breezyvoice_tts.py` 內建的注音對照（假期、連假一類），用 `[:ㄐㄧㄚ4]` 標注音，比換同音字準 |

`breeze2`、`drama3`、`voxcpm2`、`edge` 目前沒有專屬條目，只吃 `all` 那幾條；用它們時聽到念錯的字，照下一節加規則並標上引擎。

H3 的台詞不經這幾支 TTS 程式，所以 `h3` 的換字目前用在兩處：`film_mac` 的讀音自審，以及寫 H3 spec 台詞時先跑一次試跑，照印出來的結果手動改台詞。

## 試跑（不合成）

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" pron --engine ming --text "傍晚去採購松柏，期末要背誦課文"
python3 "$K" pron --engine h3 --text "資優班的作業"
python3 "$K" pron --list --engine suno        # 這個引擎會用到的規則
```

輸出分三種：`換字`（`auto: true`，合成時會自動換）、`建議手動換`（有同音字可換但可能跨詞，看語境再改台詞或 `vr_text`）、`念完要聽`（規則命中、但這一句沒有可換的字，合成後專門聽那個字）。

## 加規則

- 自己這台的規則加在 `$MEDIA_KIT_HOME/film-mac/pron_guard_rules.local.json`（格式同上，`{"rules": [...]}`；沒寫 `engines` 視為 `all`）。它優先於本表：`match` 與 `char` 相同時用本機那條。寫錯的那條會被跳過並印出原因，不會讓整個自審或合成停掉。
- 要讓所有機器都用到，改 `scripts/pron_rules.json` 並跑 `tests/test_pron_rules.py`。本表任何一條壞掉，測試與 `film_mac` 都會直接報錯。
- `voice-reply` 路線的讀音另外記在 `knowledge/讀音換字表.md`，本表不取代它。

## 12-07 自動換字複查

原本標 `auto: true` 的 22 條，每條寫 5 句試跑：2 句是真的那個詞，3 句是旁例（跨詞、相鄰字、同字不同詞、人名地名）。用 `pron_rules.py --engine <引擎> --text … --json` 實跑，不合成。判斷規則：只要有一句跨詞換了、而且換完讀音會錯，就降級成 `hint_only`（不換字、只提示「念完要聽」，比照左傳、祕魯）；換成的是同音字、讀音不變的，保留 `auto`，理由寫在表裡。結果：保留 19 條，降級 3 條（道之以、朝聞道、用不著）。全部 110 句鎖在 `tests/test_auto_review_20261207.py`。

| 規則 | 保留或降級 | 理由 | 代表測試句（原句 → 送進引擎；降級的列複查時的換法） |
| :-- | :-- | :-- | :-- |
| 首幀、的幀→爭 | 保留 | 「目的幀數」會跨詞換成「目的爭數」，但幀只有ㄓㄥ一個讀音、爭同音，讀音不變 | 應換：先看首幀的構圖 → 先看首爭的構圖；旁例：目的幀數很高 → 目的爭數很高；旁例：首頁很亮（不換） |
| MV→M.V.（ming） | 保留 | 前後緊接英文字母時不換（MVP、MVC、AMV），沒有跨詞 | 應換：這支MV很紅 → 這支M.V.很紅；旁例：他是MVP（不換） |
| Suno→蘇諾（ming） | 保留 | 前後緊接英文字母時不換，大寫 SUNO 不比對，沒有跨詞 | 應換：用Suno寫歌 → 用蘇諾寫歌；旁例：Sunoco加油站（不換） |
| 裁併→裁並（h3） | 保留 | 「總裁併購」會跨詞，但併、並都念ㄅㄧㄥˋ，讀音不變 | 應換：學校裁併案 → 學校裁並案；旁例：總裁併購公司 → 總裁並購公司；旁例：裁縫店（不換） |
| 凸出／凸起／凸向→圖 | 保留 | 「凹凸出現」「凹凸向來」會跨詞，但凸只念ㄊㄨˊ、圖同音，讀音不變 | 應換：表面凸出來 → 表面圖出來；旁例：凹凸出現在地圖 → 凹圖出現在地圖；旁例：凸透鏡（不換） |
| 傍晚→棒晚 | 保留 | 「依傍晚霞」會跨詞，但依傍的傍也念ㄅㄤˋ、棒同音，讀音不變 | 應換：傍晚回家 → 棒晚回家；旁例：依傍晚霞 → 依棒晚霞；旁例：傍山而居（不換） |
| A I→AI | 保留 | 英文句子裡的 A、I（前後緊接英文字）不換，沒有跨詞 | 應換：A I 很強 → AI 很強；旁例：Plan A I think（不換） |
| 道之以→導之以 | 降級 | 「他說道之以德服人」會把說道的道（ㄉㄠˋ）換成導（ㄉㄠˇ），讀音變錯 | 應換：道之以政 → 導之以政；旁例：他說道之以德服人 → 他說導之以德服人；旁例：知道之以後（不換） |
| 穿幫→穿邦 | 保留 | 「穿幫手套」這類跨詞，幫、邦都念ㄅㄤ，讀音不變 | 應換：鏡頭穿幫了 → 鏡頭穿邦了；旁例：穿幫手套 → 穿邦手套；旁例：穿過幫派（不換） |
| 甘蔗→甘這 | 保留 | 蔗只出現在甘蔗、蔗糖，換字鍵是整個詞，三句旁例都沒換 | 應換：阿公種甘蔗 → 阿公種甘這；旁例：甘之如飴（不換） |
| 阿嬤→阿罵 | 保留 | 嬤只出現在阿嬤、嬤嬤，換字鍵是整個詞，三句旁例都沒換 | 應換：阿嬤煮飯 → 阿罵煮飯；旁例：嬤嬤來了（不換） |
| 亞馬孫→亞馬遜 | 保留 | 三字地名，旁例（亞馬遜、孫悟空、亞洲馬術）都沒換 | 應換：亞馬孫河 → 亞馬遜河；旁例：亞馬遜購物（不換） |
| 聖筊→聖杯 | 保留 | 整個詞才換，旁例都沒換 | 應換：擲出聖筊 → 擲出聖杯；旁例：聖誕節（不換） |
| 暴虎馮河→暴虎平河 | 保留 | 四字成語，旁例都沒換 | 應換：暴虎馮河 → 暴虎平河；旁例：馮先生（不換） |
| 朝聞道→招聞道 | 降級 | 「王朝聞道士說法」會把王朝的朝（ㄔㄠˊ）換成招（ㄓㄠ），讀音變錯 | 應換：朝聞道夕死可矣 → 招聞道夕死可矣；旁例：王朝聞道士說法 → 王招聞道士說法；旁例：朝代（不換） |
| 門閂→門栓 | 保留 | 整個詞才換，旁例都沒換 | 應換：門閂壞了 → 門栓壞了；旁例：門口（不換） |
| 槓桿→槓敢 | 保留 | 整個詞才換，旗桿、桿子都沒換 | 應換：槓桿原理 → 槓敢原理；旁例：旗桿（不換） |
| 用不著→用不着 | 降級 | 「這張圖用不著色」會把著色的著（ㄓㄨㄛˊ）換成着，繁體引擎容易念錯 | 應換：這下用不著了 → 這下用不着了；旁例：這張圖用不著色 → 這張圖用不着色；旁例：著作權（不換） |
| 採購→採夠 | 保留 | 「開採購買」會跨詞，但購、夠都念ㄍㄡˋ，讀音不變 | 應換：負責採購 → 負責採夠；旁例：開採購買的礦 → 開採夠買的礦；旁例：購物（不換） |
| 松柏／柏樹／柏油→博（ming、suno） | 保留 | 「高松柏樹林」會換成「高松博樹林」，但臺灣的柏本來就念ㄅㄛˊ、博同音，讀音不變；柏林、柏拉圖沒換 | 應換：松柏常青 → 松博常青；旁例：高松柏樹林 → 高松博樹林；旁例：柏林圍牆（不換） |
| 資優→姿悠（h3） | 保留 | 「物資優先」會跨詞，但資＝姿（ㄗ）、優＝悠（ㄧㄡ）同音，讀音不變 | 應換：資優班 → 姿悠班；旁例：物資優先 → 物姿悠先；旁例：資訊（不換） |
| 一月那場→一月，那場 | 保留 | 「十一月那場」也會加逗號，只多一個停頓、不改讀音 | 應換：一月那場雪 → 一月，那場雪；旁例：十一月那場 → 十一月，那場；旁例：星期一月光很亮（不換） |

降級的三條現在合成時不換，上表「代表測試句」的換法是複查時（降級前）的結果；它們的 5 句現在都原樣送出，命中時列「念完要聽」。

## 出處

規則條目的資料（`match`、`char`、`tone`、`tts`、`asr`）取自 shanshiba-workflow（`mathruffian-dot/shanshiba-workflow-*`，commit `1e4b098` 的 `tools/pron_guard_rules.json`，MIT，© 2026 山獅霸的多重宇宙 mathruffian-dot）。說明文字、`engines` 分類與 `auto` 判斷由本 skill 改寫；換字的演算法自己寫，只沿用「換字鍵要落在命中範圍內」的做法。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_PRONUNCIATION_RULES_MD_9AA60FBCEB

# media-asset-kit/references/song-vocals.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/references/song-vocals.md")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/references/song-vocals.md" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_SONG_VOCALS_MD_10A66B5B7A'
# AI 唱詞歌：有人聲、有歌詞的歌

歌詞 MV、饒舌對決、片尾曲這類**要有人唱出歌詞**的歌照這份選路。純配樂（沒有人聲）不在這裡：照上游用 MiniMax Music 3（`local-ai-short-film` 在 NVIDIA 上跑上游流程，Apple Silicon Mac 用本工具箱的 `media_kit.py score`）；`code-animation-video` 也是 Music 3 優先，不能用時才用自己的 `synth_score.py`（2026-11-26 決定）。

## 選哪一條（2026-10-31 定案；同日改成照上游先走 Kie.ai；2026-11-01 確定走 Kie.ai 也要先有 Suno）

| 順序 | 情況 | 用什麼 | 授權 |
| :-- | :-- | :-- | :-- |
| 1a | 使用者有 Suno，而且有 Kie.ai API key | Kie.ai 的 Suno API（`scripts/kie_suno.py`） | 依 Kie.ai 條款與 Suno 的商用規則；公開或營利前請使用者自己確認 |
| 1b | 使用者有**付費** Suno 方案（有下載數），沒有 Kie.ai API key | Agent 用瀏覽器代操作 Suno 網頁（使用者先登入） | 依使用者的 Suno 方案；免費方案通常不能商用，公開或營利前請使用者自己確認 |
| 2 | 沒有 Suno，作品**不營利** | YuE2 | CC BY-NC 4.0：不能商用，要署名 |
| 3 | 沒有 Suno，作品**要營利** | ACE-Step 1.5 XL | MIT：可以商用 |

規則：

- **先問有沒有付費 Suno 方案**：走 Kie.ai 也要使用者先有 Suno（2026-11-01 決定），而免費方案等於沒有 Suno；沒有付費方案就不跑 `key-check`，直接走 2 或 3。
- **有沒有 Kie.ai key** 以 `kie_suno.py key-check` 為準（讀 `KIE_API_KEY` 或 `~/.codex/secrets/kie_api_key`）：`KEY_OK` 走 1a。`NO_KEY` 時問使用者是不是付費 Suno 方案：付費走 1b，免費方案或沒有 Suno 走 2 或 3。`KEY_FAIL`（key 失效或點數不足）先告訴使用者，問要補點數還是改走 1b（同樣只限付費方案）。`NET_FAIL`（連不到 Kie.ai）網路恢復後重跑，不改路線；`submit` 逾時可能已經送出並扣點，重送前先到 Kie.ai 確認沒有新任務。
- 使用者明講「不用 Suno」，等同沒有 Suno，直接走 2 或 3。
- **Suno 免費方案不能下載**（2026-11-01 實測：能生成，但 Download 跳「Out of Downloads」，下載數 0，要訂 Pro 或買下載包）。所以免費方案等同沒有 Suno（2026-11-01 決定）；不替使用者訂閱或買下載包。
- **不要自己從 Suno 換掉**。沒有 Suno 時先問使用者「這首歌會不會用在營利作品」，再照上表選 2 或 3；使用者已經講明用途就不必再問。
- **不營利但這台跑不了 YuE2**（例如使用者不同意下載 YuE2，見〈在哪裡跑〉），而 ACE-Step 能跑時，改用 ACE-Step（MIT，不營利也能用），回報寫明是因為跑不了 YuE2 才換（2026-11-25 決定）。Apple Silicon Mac 統一記憶體 32GB 以上可以在本機跑 YuE2（2026-11-26 接上），不算跑不了；饒舌對決在 Mac 上也可以本機生，或照 `rap-battle` 的 Colab 流程。
- **MiniMax Music 3 不用在唱詞歌**（2026-11-26 決定照上游）：上游只拿它做純器樂配樂（理由是 YuE2 會夾人聲又不能商用），有人聲的歌照上表。Apple Silicon Mac 裝了 Music 3 也一樣，配樂用 `media_kit.py score`，見 [components.md](components.md)〈MiniMax Music 3〉。
- 使用者有 Suno 卻主動點名 YuE2 或 ACE-Step：照使用者指定，但授權照樣適用，營利作品不能用 YuE2，要先說明，請使用者改選 Suno 或 ACE-Step。
- 1a 與 1b 是同一首歌的兩種送法，不算換路；同一首在 1a 抽過幾版、改用 1b 再抽也可以，但最後交出的整首只能來自其中一版。
- 營利的意思：收費課程或產品、業配或廣告、有營利化的頻道、商業客戶或公司對外宣傳，都算營利。校內或家庭內播放、不收費也不公開上架的才算不營利。使用者回答不確定，或用途日後可能改成營利，一律當營利，選 ACE-Step。
- 一首歌只用一條路；換路就整首重做，不把兩個模型的段落拼在一起。
- 使用者已經有現成的歌（自己唱的、買的、別人授權的）就直接用，這份不適用。
- Kie.ai 是第三方轉接 Suno 的服務，不是 Suno 官方 API（2026-10-31 決定照上游採用）。只用 Kie.ai，不另接其他宣稱的 Suno API。

## 兩個開源模型的差別

上游作者在 RTX 5090 上實測的結論（2026-10-27）：

| | YuE2 | ACE-Step 1.5 XL |
| :-- | :-- | :-- |
| 聽起來 | 比 Suno 平，但可用 | 拍子最穩，人聲帶一點金屬味 |
| 拍速 | 約一半跑掉（例如目標 144 BPM 掉到 89 或跳到 152），要多抽再挑 | 每首都照設定的 BPM |
| 能直接設定 | 風格標籤、歌詞、最長秒數（`--secs`，模型可能提早結束） | 風格標籤、歌詞、秒數（`--secs`）、BPM、調性、語言 |
| 模型大小 | int8 版約 4GB（Mac 的 MLX 版約 10GB，含 bf16 與 8-bit 兩份） | XL 權重約 19GB，加上兩個文字編碼器與 VAE，合計約 30GB |
| 顯卡 | NVIDIA；上游 Colab 完整安裝雖然會下載模型，在 Colab 只有饒舌對決資料夾叫得到（見〈在哪裡跑〉）。Apple Silicon Mac 統一記憶體 32GB 以上可用社群的 MLX 移植版在本機跑（下方〈Apple Silicon Mac：YuE2〉） | NVIDIA，官方要求 VRAM 12GB 以上（開 offload 與量化），建議 20GB 以上；上游 Colab **沒有**內建。Apple Silicon Mac 統一記憶體 32GB 以上可用官方程式在本機跑（下方〈Apple Silicon Mac：ACE-Step〉） |

## 在哪裡跑

有 NVIDIA 的電腦：兩個模型都跑在 ComfyUI 的原生節點上，用的是 `local-ai-short-film` 的上游副本（`LOCAL_AI_FILM_HOME`），本工具箱不另外安裝 ComfyUI 或模型。Apple Silicon Mac：YuE2 用社群的 MLX 移植版 mlx-Yue，是本工具箱的 `yue2` 元件；ACE-Step 用官方程式，是 `acestep` 元件。兩個都用 `media_kit.py song`，以 `--engine` 指定。

| 這台電腦 | YuE2 | ACE-Step 1.5 XL |
| :-- | :-- | :-- |
| Windows＋NVIDIA，已照 `local-ai-short-film` 裝好上游 runtime | 可以，但上游標準安裝沒有這個模型，要另外下載 `setup/downloads_yue2.json` 列的檔（約 3.96 GB，先問硬碟與下載量） | 可以，但要另外下載上游 `setup/downloads_acestep.json` 列的模型（約 30GB，先問硬碟與下載量） |
| 有 NVIDIA 但還沒裝上游 runtime，或不是 Windows | 先照 `local-ai-short-film` 判斷這台能不能裝 runtime（它的安裝關卡與約 150GB 下載量另外要同意）；裝不了就是不行 | 同左 |
| Apple Silicon Mac，統一記憶體 32GB 以上 | 可以：`media_kit.py install yue2`（下載量先問），再用 `media_kit.py song --engine yue2`，見下方〈Apple Silicon Mac：YuE2〉 | 可以：`media_kit.py install acestep`（下載量先問），再用 `media_kit.py song --engine acestep`，見下方〈Apple Silicon Mac：ACE-Step〉 |
| 只有 Colab（例如記憶體不到 32GB 的 Mac） | 只有做饒舌對決時可以：先 `colab start --yes` 完整安裝，再在對決資料夾跑 `local_film_setup.py colab film pipeline/<片名> yue --yes`，流程與花費關卡見 `rap-battle`。一般單首歌上游沒有接上，**目前不行** | 不行 |
| 都沒有 | 不行 | 不行 |

ACE-Step 用 12–19GB 的顯卡時，上游腳本沒有提供 offload 或量化的參數，能不能跑沒有實測：先告訴使用者這點，加 `--seeds 1` 只試一首，失敗（顯示記憶體不足）就停，不要改上游程式。

選定的模型跑不了的時候（不營利時先照上方規則改試 ACE-Step）就停下來，告訴使用者只剩 Suno（Kie.ai 或網頁），或等有適用的設備。不要改用沒列在上表的其他歌曲模型或線上服務。

先更新上游副本：`python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" install`（只做 `git pull --ff-only`，不下載模型）。舊副本裡沒有下面的腳本。

### Apple Silicon Mac：YuE2

用社群的 MLX 移植版 mlx-Yue（`vanch007/mlx-Yue`，程式 Apache-2.0）和它預先轉好的權重（`vanch007/mlx-Yue2-3B`，CC BY-NC 4.0，約 10GB）。和 NVIDIA 上游是同一個 YuE2-3B，但不是上游 ComfyUI 用的 int8 檔。參數照上游的「14 版」配方（`templates/song_yue2_v14`）：melody 規劃（只規劃人聲旋律、伴奏自由發揮）、8-bit、每首 12 版、最長 150 秒。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" install yue2              # 只列要下載的大小（安裝當下向 Hugging Face 查），exit 3
python3 "$K" install yue2 --yes        # 使用者同意下載量後才加；裝完試唱 15 秒
python3 "$K" song --engine yue2 --lyrics 歌詞.txt --style 風格.txt --out song   # 預設 12 版、最長 150 秒
```

- 輸出 `<name>_s<seed>.flac`（48kHz 立體聲）、YuE2 寫的旋律譜 `<name>_s<seed>.abc`，和 `<name>_meta.json`（每版的 seed、耗時、音長與授權）。每版的中間檔留在 `.yue2-runs/`，交付不必帶。
- 風格標籤照〈共用步驟〉1，BPM 放最後；用 `--bpm` 也可以，會自動接在標籤最後。調性這類要求寫進標籤。`--secs` 是上限，模型可能提早結束。`--yue-mode full` 或 `off` 是上游試過、拍速較亂的規劃模式，只在使用者要變體時用。
- 實測（2026-11-26，Mac mini M5 Pro 64GB）：8 句校園歌詞、上限 60 秒、2 版，一版做滿 60 秒花 55 秒，一版 49 秒花 43 秒，都比即時快；YuE2 寫的譜拍速 100 與 102（要求 100）。分人聲切窗聽寫：第 2 版 8 句都唱到、結尾乾淨；第 1 版有一句沒聽到，結尾又多唱一段歌詞以外的字。開頭的哼唱與間奏會讓聽寫冒出「字幕志愿者」這類幻覺字，換個切窗位置再聽一次才準。
- mlx-Yue 讀權重時，資料夾裡只能有它清單上的檔。`install yue2` 會另建 `converted/`，用硬連結只放清單上的檔；不要自己往 `converted/` 放檔案。
- `song` 遇到 ACE-Step 伺服器開著會停下（兩個大模型一起跑記憶體不夠），也不要同時跑其他大模型。
- 單首歌（不在饒舌對決裡）照上游用 `pick_song.py` 排序，Mac 的做法見下方〈Apple Silicon Mac：ACE-Step〉最後一點（YuE2 的版本也一樣）；上游實測 YuE2 約一半的版本拍速會跑掉，所以拍速一定要人耳數拍確認。饒舌對決在統一記憶體 64GB 以上的 Mac 可以改用 `film_mac.py run <對決資料夾> songtext yue`：上游 `pick_song.py` 照樣在這台跑，量 BPM、只留目標拍速、逐句聽寫排序，見 `rap-battle`〈歌〉與〈跑在哪裡〉。

### Apple Silicon Mac：ACE-Step

用 ACE-Step 官方程式（`ACE-Step/ACE-Step-1.5`，MIT）在本機跑 XL turbo 模型：DiT、VAE 與 LM 都用 Apple 的 MLX 執行（官方在 Mac 上的預設）。和 NVIDIA 上游用的是同一代 ACE-Step 1.5 XL，只是 turbo 版（8 步）。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" install acestep            # 只列要下載的大小（安裝當下向 Hugging Face 查），exit 3
python3 "$K" install acestep --yes      # 使用者同意下載量後才加；裝完試唱 15 秒
python3 "$K" song --engine acestep --lyrics 歌詞.txt --style 標籤.txt --secs 90 --bpm 100 --key "C Major" --out song   # 預設 4 版
```

- 下載內容：主套件（VAE、文字編碼器、2B turbo、1.7B LM）、XL turbo，統一記憶體 48GB 以上再加 4B LM；合計約 30–38GB。記憶體不到 32GB 會停：Mac 上 XL 不做 offload 或量化。
- `song` 每版用一個 seed（`--seed` 起算，依序加 1），輸出 `<name>_s<seed>.wav`（48kHz 立體聲）和 `<name>_meta.json`（每版的 seed、耗時、模型實際採用的 BPM／調性）。伺服器沒在跑就自己啟動（只聽 `127.0.0.1:8001`），做完就關，因為 XL 加 LM 會佔掉很大一塊記憶體；連做好幾首時加 `--keep-server`，做完用 `media_kit.py song-server stop` 關。
- 官方伺服器沒指定 LM 時，會依記憶體自己挑一個再下載（2026-11-25 實測：不問就抓了 4B LM，7.8GB）。`song` 一律指定已經在本機的 LM；跑完若資料夾多出新模型，會印出來，照實告訴使用者。
- 歌詞可以直接用繁體字（`--language zh`），本機 Whisper 聽得出每一句。風格標籤寫法同下方〈共用步驟〉1；BPM 與調性用參數給。
- 同一台跑 ACE-Step 時不要同時跑其他大模型（例如 mflux 改圖），記憶體會不夠。
- 照上游的做法生歌與初篩（2026-11-27 起 Mac 也能）：`film_mac.py tool <歌資料夾> ace_song.py <名稱> <角色> --style 標籤.txt --lyrics 歌詞.txt --out <歌資料夾>/takes --secs <秒> --bpm <拍速> --key "<調性>"`（`media-asset-kit` 的上游替身，輸出 `<角色>_s<seed>.flac`），再 `film_mac.py tool <歌資料夾> pick_song.py <歌資料夾>/takes 歌詞.txt --bpm <拍速>`，結果在 `takes/pick.json`。這三支工具（`ace_song.py`、`yue_song.py`、`pick_song.py`）在沒有 `film.json` 的普通資料夾也能跑；`pick_song.py` 只看 `.flac`，用 `media_kit.py song` 直接生的 `.wav` 要先轉檔。歌詞給段落結構（前奏、副歌、尾奏），ACE-Step 才不會自己拉長前奏（`rap-battle`〈歌〉有實測）。2026-11-27 在普通資料夾實測：45 秒、100 BPM 兩版生成 140 秒、`pick_song` 199 秒，拍速 99.4、字對率 0.73／0.81；第一名接 `code-animation-video` 的歌詞 MV 對時（Groq＋本機逐字聽寫、`lyrics_timeline.py`）8 句全對上、`check` 0 錯。
- 沒有 film_mac 環境時的退路：每版先用 `media_kit.py stems <檔> --single Vocals` 分出人聲，再切窗聽寫（每 5–8 秒一窗，聽寫照全域 STT 路線）和歌詞逐句比，同時量每窗人聲音量。不要整首直接聽寫：純音樂段會冒出歌詞裡沒有的字。人聲軌長時間無聲、整段沒唱的版本直接淘汰（2026-11-25 實測 60 秒兩版就有一版副歌大半沒唱）。拍速先看 `_meta.json` 的 `metas.bpm`，再用人耳數拍確認。

## 有 Suno：Kie.ai 或網頁

先照下方〈共用步驟〉的 0、1 寫好歌詞與曲風（曲風英文、1000 字元以內，Suno 不吃藝人名字，改寫成特徵），給使用者看過。兩人對唱同樣每人各生一首。

**1a. Kie.ai**

```bash
S="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py"
python3 "$S" key-check                                   # KEY_OK 才走這條；不扣點
python3 "$S" submit --lyrics 歌詞.txt --style 曲風.txt --title 歌名 --gender f --out song   # 先印估價，exit 3
python3 "$S" submit ... --yes                             # 使用者同意點數後才加；要有通過的 TOOL_EVALUATION.md（見〈共用步驟〉0）
python3 "$S" poll song/kie_task_a1.json                   # 下載 2 版 MP3
```

- 每次送出生 2 版。不滿意先改曲風再抽，換 `--tag a2`，每次送出前都再報一次點數。
- 金鑰由使用者本人存：在 kie.ai 建立 API key 並複製後，執行 `kie_suno.py save-key --from-clipboard`，再 `key-check`。Agent 不經手金鑰內容。

**局部重唱（只限 1a 生出來的歌）**

```bash
python3 "$S" replace song/kie_task_a1.json --version 2 --start 41.5 --end 53 \
  --part-lyrics window.txt --swap "堯舜=姚 順" --tag r1     # 先印估價，exit 3
python3 "$S" replace ... --yes                              # 報過價、使用者同意後才加
python3 "$S" poll song/kie_task_r1.json                     # 下載 2 版
```

- 來源一定是已經 `poll` 成功的那份任務檔，`--version` 必填，是定稿那一版（`_v1` 是 1、`_v2` 是 2）。網頁（1b）做的歌沒有任務檔，不能用這個指令。預設的演唱描述是照國語歌寫的，其他語言的歌用 `--prompt` 換掉。
- **時間是歌曲時間**：`--start`／`--end` 從 `--version` 那一版下載下來的原檔（`_vN.mp3`）的 0 秒算起；不是影片時間，也不是剪接過、改過前奏的定稿檔。影片和歌差一段前奏，弄錯會換到別句。範圍至少 10 秒（Kie.ai 規定），知道整首長度時超過一半也擋。範圍對齊小節線、把要改的字包在中間。
- `window.txt` 放**範圍內的每一句**（只給要改的那句，人聲會跑到別處），整段只用 Verse 類標籤（上游實測窗內放 `[Breakdown]` 這類標籤會唱慢、句子往後掉，腳本會提醒）。範圍從副歌接主歌的地方開始時，Suno 常整段不開口，標籤改寫成要它第一拍就開口的 Verse，例如 `[Rap Verse: vocals enter on beat one, no pause]`。要改的字直接寫同音常用字。`--swap 原句=新句` 同步改送去的全曲歌詞，同一句出現多次時會全部換，腳本會提醒。字幕檔照樣寫正確的字。同一個字抽了好幾版都唱錯時，換同音字沒用，改一個押同韻的詞。
- **點數先報**：腳本不知道價格。送出前先看 kie.ai 的 Suno API 頁（`kie.ai/suno-api`）上 Replace Section 標的點數，沒有再查價目頁（`/pricing` 目前沒有這一項），把看到的數字報給使用者；兩頁都查不到就照實說價格未知。使用者同意才加 `--yes`。送出前後各跑一次 `key-check`，事後再報實際用量。
- **挑版**：候選要在**最終混音**上逐句切窗聽寫（分軌上對了，混音裡可能還是錯；聽寫照全域 STT 路線走 Groq 優先，每句前後各多留約 0.3 秒），句與句之間的空檔也要單獨聽，Suno 可能在那裡多唱聲音。Suno 常從範圍前 6–10 秒就開始和原版不同，所以範圍前面那幾句也要一起比。
- **接回定稿**：饒舌對決的歌照上游一律用對決範本的 `splice_resing.py` 接回（接點自動搬到兩版都沒在唱的空隙、窗頭窗尾各自對拍子、伴奏音量補平，報告「接完拍子差」要 ≤ 3 ms、「接點還在字上」的逐一聽；Mac 用 `film_mac.py tool <對決資料夾> splice_resing.py <plan.json>`，plan.json 裡的路徑相對它自己的資料夾，2026-11-28 實跑過），接完跑 `gap_check.py` 比人聲有沒有接出空洞；候選先用 `resing_lines.py` 逐句比（Mac 是 `media-asset-kit` 的替身）。下面的 ffmpeg 手工接法給沒有對決範本的一般歌。新版只有重唱範圍內能用，範圍外 Suno 會重生、和定稿不同，所以不能整首替換。接法是**人聲連同音樂整段換**：在範圍內挑出真正需要的那一段（不必是整個範圍），用候選的完整混音蓋回定稿，兩端各做約 25–30 毫秒的交叉淡化；接之前先比兩版的低頻包絡，把時間差對到 10 毫秒以內。第一次一律用這種接法，不要先只換人聲分軌：人聲軌裡常混著音樂底，只換人聲會在停頓處留下無聲的破洞。照下方〈交出試聽前〉檢查或人耳聽接點沒過時，才改用原專案教學的做法（2026-11-15 定案的順序）：`media_kit.py stems` 分出定稿與候選的人聲、伴奏，同一段改用「定稿原本的伴奏分軌＋候選的人聲」取代原混音，兩端一樣交叉淡化、時間差對到 10 毫秒以內，接完重跑〈交出試聽前〉，特別看停頓處有沒有破洞。這種接法沿用定稿的伴奏，只能用在長度沒變、或已照下方用 `atempo` 放回原拍子的候選；整首要少幾小節的情況只能用第一種接法。兩種接法都沒過，照下方〈接點怎麼選〉最後一句停手。本 skill 沒有接回工具，照這幾點用 ffmpeg 做。
- **長度變了怎麼處理**：候選唱得比原版快、提早進下一句時，就在原版同一句的位置接回去，整首會少那幾小節，接點之後的字幕與鏡頭要整段往前移、重新對齊。只差一點點時，也可以把那段稍微變速（±6% 以內，用 ffmpeg `atempo` 這類不改音高的變速）放回原本的拍子，時間軸就不用動。明顯唱得比原版慢的候選不要硬接，換另一版或再抽。長度沒變時，範圍外的字幕與鏡頭都不動，影片只要重拍唱到改動句的對嘴鏡。
- **接點怎麼選**：接點要對到同一個小節，不能只看拍點一致（拍子對了、樂句錯兩拍的情況上游遇過）；比兩版同一段的和聲與人聲音高確認，再選兩版都在換氣、同時沒有人聲的位置。不要用聽寫的字時間決定切點。接點一定要人耳聽過；同一處接了兩次還是不順就停手，改用 Suno 一路唱過去的連續段，或只用原唱刪掉整小節。
- **交出試聽前**：分句聽寫換掉的句子和前後各一句（不只看新句有沒有唱出來），掃一次全曲音量找破洞（先濾掉 300 Hz 以下、轉單聲道，每 50 毫秒量一次，找低於 −42 dB 超過 0.1 秒，或比前半秒突然掉 8 dB 以上的位置，逐一確認是不是刻意的），再給人聽完整首。
- 只換副歌時，Suno 可能把原本唱兩遍的副歌改成慢慢唱一遍，或把下一段也唱進範圍裡，這種版本直接淘汰；試聽要放到副歌，讓人和原版比。

**1b. Agent 代操作 Suno 網頁**

- 只有付費方案才走這條（免費方案不能下載，見上方規則）。
- 使用者先在瀏覽器登入 Suno；Agent 不輸入密碼、不建帳號、不處理驗證碼，碰到登入頁或驗證碼就停下來請使用者自己完成。
- 在 Create 切到 Advanced（自訂）模式，Lyrics 貼歌詞、Styles 貼曲風、填歌名（頁面有一個看不到的同名欄位，要點畫面上那格），按 Create 前先跟使用者確認一次（會用掉使用者的 Suno 額度）。每次生 2 版。
- 下載：歌曲列右邊的「⋯」→ Download。跳出「Out of Downloads」或付款頁就停，關掉視窗告訴使用者，不點付費選項。
- 生成完成後從歌曲庫下載兩版 MP3 到專案資料夾，歌詞用送出的那份；Suno 自己改過歌詞時，以實際唱出來的為準重寫歌詞檔。
- 不改使用者的 Suno 帳號設定、方案或付款，不刪使用者的歌。

1b 的 adapter：

- 共用步驟：同上；三個 Agent 交出相同的兩版 MP3＋歌詞檔。
- Codex adapter：用 Codex 的瀏覽器工具（Chrome DevTools MCP 或 Playwright），沿用使用者已登入的瀏覽器設定檔。
- Claude adapter：用 Claude in Chrome（使用者真正的 Chrome，已登入 Suno）；內建瀏覽器窗格沒有使用者的登入狀態，不用它。
- AntiGravity adapter：用 AntiGravity 內建的瀏覽器代理，使用者先在該瀏覽器登入。
- Fallback：瀏覽器工具不能用、Suno 介面改版找不到欄位或卡在驗證時，改成使用者自己在網頁貼上：Agent 交出歌詞與曲風文字檔，使用者生成後交回 MP3。
- 驗證：下載的 MP3 用 ffprobe 確認長度；歌詞檔和實際唱出來的一致。

### Suno 歌詞與曲風的實測補充（上游 2026-11-01）

- **結尾高潮要一步步堆**（上游用在饒舌對決的殺招段；其他歌有明確高潮段時也可參考，片尾曲、抒情歌不必套）：最後約 8 句分成四步寫，先抽掉鼓、人聲壓低，再讓鼓回來、咬字加重，接著每兩句加一層、越唱越高越大聲，最後一句前空一拍、全曲最大聲；全程同一個 BPM，不加速。歌詞裡用短的段落標籤（例如 `[Breakdown: no drums, whispered rap]`、`[Build-up: ...]`、`[Drop: shouted]`），長篇描述 Suno 幾乎不理。
- 上游抽了 16 版，大約四分之一真的在殺句前空一拍，人聲響度仍然偏平。做法是多抽幾版，聽伴奏有沒有收、殺句前有沒有空拍，挑出有做到的給人選；每多抽一次都照上面的規則先報點數或額度。
- **冷僻的專有名詞先查**：堯、舜這類少見的字 Suno 很容易每版都唱錯。歌詞裡有這類字時，先抽一兩版、逐句聽寫看那幾個字唱得對不對（有上游 runtime 用 `pick_song.py`；沒有的話走全域 STT 路線 `video-processing-automation/scripts/transcribe_preferred.py`，Groq 優先），唱歪就改用讀音相同的常用字送去生成，字幕再換回正確寫法。
- 歌已經定稿才發現某幾個字唱錯，或只想換掉副歌時，用上方 1a 的「局部重唱」只重生一小段，再接回定稿；不要為了一句整首重抽。

### Suno 成品檢查與修改的實測補充（上游 2026-11-02～11-08）

上游的 `lyric_audit.py`、`poly_check.py`、`splice_resing.py` 都綁在饒舌對決範本，本 skill 沒有收錄（做對決時就用範本的，Mac 經 `film_mac.py tool`，關卡自審也會自動跑前兩支）；一般歌的做法如下，聽寫照全域 STT 路線，剪接用 ffmpeg。本 skill 沒有對齊、量音高或量拍差的工具：手上沒有時，那幾步改成切窗聽寫、看頻譜加人耳確認，交付時照實寫「沒量」。要用強制對齊時注意授權，常見的 MMS_FA 是 CC-BY-NC 4.0，營利作品不能用。

- **寫完歌詞先掃讀音**：破音字和冷僻字不要等唱完才修。逐字查教育部辭典並看前後文定音；拿去唱的同音字，它自己的讀音也要對。書名或傳記裡的「傳」（ㄓㄨㄢˋ）上游就唱錯過。另外兩種字也要挑出來：辭典裡讀音、語音兩種念法並列的字，以及教育部辭典定的台灣音（例如簡編本只收一個音）和大陸預設不同的字，生成器多半照大陸念法唱。判斷時看整個詞條，不看單字：上游的「松柏」被唱成 bǎi；修訂本單字「柏」並列讀音 ㄅㄛˊ 與語音 ㄅㄞˇ，詞條「松柏」在簡編本和修訂本都標 ㄅㄛˊ（2026-11-17 查）。pypinyin 這類工具給的是大陸預設，不能當成台灣音的答案。定出來的音和大陸預設不同時，送去生成前就換成讀音明確的同音字，字幕維持原字；換字方式同上方「冷僻的專有名詞先查」，但不必先抽版試唱。
- **字對不對，要不給提示地聽**：有跑對齊工具時，分數也只看聲音和歌詞貼不貼，上游有一句 0.85 分卻唱成別的詞。定稿前對每句的人聲分軌和混音各做一次不帶歌詞提示的聽寫，用拼音比對，兩邊都對不上的字單獨切窗再聽。對齊分數特別低（上游抓 0.3 以下）的句子一定要查，不要當成氣音聽不準。副歌第二遍也要和第一遍逐字比。
- **Suno 會多唱**：句中多字、開口前自加喊聲、把副歌多唱一遍、最後一句之後繼續唱。對齊只會對你給的字，所以沒看過人聲分軌前，不要把一段判成器樂段。多唱的段落決定留下時，字幕要補上；字幕從真正開口的字開始。
- **收尾**：最後一句之後的聲音不要硬切，也不要整段留；看人聲頻譜，穩定的長音留、破碎的音節切，收在音樂自己停的地方。要淡出就讓同一條混音一路淡，不要中途換成純伴奏（上游量到約 5 dB 的台階）；音樂要再升回全開時，至少用 8 秒。
- **接完要逐字對**：兩版同一個字的時間可能差約 0.3 秒，就算接在兩版都安靜的地方，還是可能切掉字。接完確認接點前後每個字都完整出現一次（有工具用音高曲線或強制對齊，沒有就切窗聽寫加人耳）。重唱範圍的頭尾分別對拍子，範圍內線性對齊；有量拍差工具時，上游以接完後不超過 3 毫秒為準，和前面接之前把時間差對到 10 毫秒以內是不同階段。
- **要拿掉一句時**：切點定在母音唱完之後，用音高確認；像 s 這種子音能量高，只看音量會切到字中間。連伴奏整小節刪掉，前後和聲常常接不上，先比被刪小節前後的和聲。上游試過幾種做法後，定案是伴奏和副歌全用原唱，只把那一小節連同前後句用 1a 局部重唱成新詞。
- **改用連續重唱時，時間軸要重量**：不能套舊版，上游有一次副歌前多了 6 秒、全片多 17 秒。切點與字幕重新量，舊的對嘴鏡逐鏡比長度，不夠的重拍。

### 教材歌與修字的補充（原專案團隊的公開教學影片第 5 集，2026-11）

原專案把課本內容做成歌（元素週期表）：一次送件幾十秒就生好，交片卻花了五天，時間都花在查唱詞、改教材與歌詞、接字幕與畫面。下面只補上方沒寫過的部分；同樣是單一團隊的經驗。

- **教材歌先定範圍與順序再寫詞**：找兩三首學生正在聽的同主題歌，比它們涵蓋的範圍和排列順序（例如元素按原子序還是按族排）；和課本或任課老師的教法不同時，先問老師再寫。原專案先生了六首才改成另一種順序，六首全部作廢。
- **比喻從這一課的內容找**：例如鑽石和鉛筆芯都是碳；不要拿成績單、考卷、第一名來製造共鳴（原專案這樣寫的版本被退回）。寫完念給沒看過歌詞的人聽，請他說出每一句在講什麼，說不清的句子就改。
- **拍速回來要量**：曲風寫的 BPM 只是要求，不是保證（教學例：寫 124，量到約 128–132）。之後對拍、切鏡、兩首接合都用量到的值；估拍工具常差一倍或一半，要用人耳數拍確認。
- **在曲風寫「不要重複」擋不住多唱**（原專案試了幾次都沒用），只能生完逐段數。多唱了一整輪時，先想它有沒有用處：原專案把多出來的第二輪背誦留下，改成「不看答案，自己背」的段落；沒用處就剪掉，切點照上方〈要拿掉一句時〉。
- **唱錯一兩個字，先在同一首裡借**：同一首歌別的地方把這個字唱對了，就借那一個字；原專案就是這樣修好一個重唱後沒被採用的字。這是上方〈接回定稿〉「第一次不要先只換人聲分軌」的例外：別處的伴奏和弦不同，拿不到可以整段蓋回的混音，只能借人聲。破洞的風險一樣在，所以做法是（依教學與上方接回規則推導，2026-11-27 實測結果寫在這條最後）：`media_kit.py stems` 分出人聲與伴奏，先單聽唱對那個字的位置，人聲分軌裡混到明顯的音樂底就不要借，改走下面的退路；可以借時，從人聲分軌剪出那個字、放到錯字的位置，只在包住錯字的最短一小段用「原伴奏分軌＋改過的人聲」取代原混音，兩端照上方做約 25–30 毫秒的交叉淡化，其餘維持原混音。接完照〈交出試聽前〉逐句聽寫、掃破洞，並重拍唱到這句的對嘴鏡。退路：來源有音樂底、音高或語氣接不上、或整首找不到唱對的地方時，1a 生的歌走局部重唱；本 skill 的局部重唱只限 1a，其他路線生的歌先問使用者：整首重抽（會牽動全部對嘴鏡與時間軸，見上方「不要為了一句整首重抽」），還是照實記下修不好的字。教學裡也有字最後沒修好，照實寫在交付說明。
  - Mac 實測（2026-11-27，饒舌測試歌把「我想通了」的「我」換成別句唱的「你」）：包住那個字的窗以外逐樣本和原混音相同；人聲加伴奏兩條分軌和原混音只差 −25.6 dB，30 毫秒交叉淡化的接縫在聽寫裡看不出來。上游的逐字對齊（`pron_check.py` 的 MMS_FA）在唱的人聲上每個字只給 40–60 毫秒，照它剪只換到半個音節，混音聽寫認不出新字；放寬到前後字的邊界才換得完整，但借來的片段尾巴會帶到下一個字的開頭（「想」被聽成「講」），所以借的字要放寬、尾端再修掉一點。整首混音的聽寫連改之前都不準（「我想」聽成「妄想」），先在人聲分軌上聽寫確認新字，最後一定要人聽；這次放寬後的版本作者試聽確認接縫很自然。
- **要讓學生自測的段落**：答案唱到才出現在畫面上，揭曉前留時間讓人暫停作答；字幕與畫面做好後實際看一次，確認答案沒有提前跳出來。

## 共用步驟

0. **工具評估**：生歌是影片工作的一步時，第一次下載模型或生成之前，`TOOL_EVALUATION.md` 要先通過 `validate_tool_evaluation.py`，並在 `audio-song-generation` 列寫明選哪個模型、營利與否與授權；同一個專案已有核准過的就沿用。`kie_suno.py submit／replace --yes` 會用程式檢查：從 `--out`、歌詞檔或任務檔往上找，評估放在別的資料夾（例如對決的專案規劃檔）時加 `--tool-evaluation <路徑>`；`replace` 沿用來源任務檔記的那份。不是影片工作的單首歌加 `--not-for-video`（會記在任務檔），是影片的一步就不能加。
1. **寫歌詞與風格**。歌詞照 `code-animation-video/references/music-video-mode.md`〈0〉的寫法：方括號段落標籤，一行就是一個字幕單位。風格寫成英文逗號關鍵字，語言放第一個（越前面影響越大），接著寫曲風、配器、人聲描述、氣氛。YuE2 把 BPM 寫在標籤最後；ACE-Step 的 BPM 和調性改用參數給，標籤裡不寫。從 Suno 用的曲風描述沿用過來時，照這條重排。先給使用者看過歌詞。
2. **生成**（在上游副本裡、ComfyUI 開著時執行，路徑照上游）：
   - YuE2：`python tools/yue_song.py <名稱> <角色> --style 風格.txt --lyrics 歌詞.txt --out <資料夾>`。上游配方在 `templates/song_yue2_v14/README.md`，每首抽 10–12 個 seed。
   - ACE-Step：`python tools/ace_song.py <名稱> <角色> --style 標籤.txt --lyrics 歌詞.txt --out <資料夾> --secs <秒數> --bpm <拍速> --key "<調性>"`。預設每首抽 4 個 seed。
   - YuE2（Apple Silicon Mac）：`media_kit.py song --engine yue2`，見上方〈Apple Silicon Mac：YuE2〉。
   - ACE-Step（Apple Silicon Mac）：`media_kit.py song --engine acestep`，參數同上，見上方〈Apple Silicon Mac：ACE-Step〉。
3. **初篩**：用上游 `tools/pick_song.py <資料夾> 歌詞.txt [--bpm <實測值>]`，它會丟掉拍速不對的，其餘依逐句聽寫排序。不要整首直接聽寫：饒舌會讓聽寫冒出歌詞裡沒有的字。Mac 上用 `film_mac.py tool <資料夾> pick_song.py …`（單首歌資料夾也可以），饒舌對決的 YuE2 也可以直接跑 `film_mac.py run <對決資料夾> songtext yue`（見 `rap-battle`）。
4. **人聽過再定**：聽寫分數只是初篩，連人工確認全對的歌也只量到約 0.6–0.8 分。把前幾名給使用者聽，選定一首。
5. **交回**：選定的音檔轉成 MP3，連同和實際唱出來一致的歌詞文字檔（UTF-8，保留段落標籤），交給後續 skill。`code-animation-video` 把它當成使用者提供的歌接手；`TOOL_EVALUATION.md` 的 `audio-song-generation` 列寫明實際用的模型與授權。

兩人對唱時，每人用不同的聲音描述**各生一首**再接起來；同一首裡要求兩種聲音，通常會唱成同一個人。兩首設定同一個 BPM，回來先量實測值（見上方〈教材歌與修字的補充〉）再按拍子接；選版時把系列前幾段的歌並排聽，確認聽得出換了人（教學提醒：就算改了聲音描述，兩個角色的音色仍可能很像）。

## 三 Agent adapter

- 共用步驟：三個 Agent 都只透過上游副本的腳本生成，挑歌用 `pick_song.py`；Apple Silicon Mac 用 `film_mac.py tool <資料夾> ace_song.py|yue_song.py …` 生（底下是 `media_kit.py song --engine acestep|yue2`）、`film_mac.py tool <資料夾> pick_song.py …` 挑，饒舌對決的 YuE2 也可以改經 `film_mac.py run … songtext yue`。交回格式相同。
- Codex adapter：在 sandbox 裡呼叫本機 ComfyUI（`127.0.0.1:8188`）；Mac 的 `song` 要能寫入 `MEDIA_KIT_HOME`，ACE-Step 另要能啟動並連到 `127.0.0.1:8001`。下載 YuE2 或 ACE-Step 模型要連 github.com、huggingface.co、pypi.org，下載前先問。
- Claude adapter：用 Bash 執行；12 首約 5 分鐘以上，用背景執行，完成通知回來再讀 `pick.json`（Mac 讀 `<name>_meta.json`）。
- AntiGravity adapter：用終端機工具執行同樣的指令。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把 `pick.json` 和候選音檔交回。
- 驗證：見下方〈驗收〉。

## 停止條件

- 還沒問使用者有沒有 Suno，或還沒問營利與否就要選模型。
- Kie.ai 估價還沒給使用者確認就要加 `--yes`（`submit` 與 `replace` 都一樣）；或代操作 Suno 網頁時碰到登入、驗證碼、付款頁。
- 要營利卻只有 YuE2 可用。
- 這台電腦跑不了選定的模型（見〈在哪裡跑〉）。
- YuE2 或 ACE-Step 模型還沒下載，而使用者還沒同意下載量（Mac 的 `install yue2` 約 10GB、`install acestep` 約 30GB，沒加 `--yes` 只列大小，exit 3）。
- 沒有人聽過候選就要交出去。

## 驗收

- 回報寫明：用哪一條路、為什麼（有沒有 Suno、有沒有 Kie.ai key、營利與否）、模型與授權；1a 另寫實際用掉的點數（送出前後 `key-check` 的差）。
- 交出的 MP3 用 ffprobe 確認長度，歌詞文字檔和實際唱出來的一致（`code-animation-video` 的歌詞對時 `check` 0 錯誤）。
- YuE2 的歌：交付文件寫明 CC BY-NC 4.0、不能商用，並署名模型出處。
- 有人聽過並選定。
AGENT_LAZYPACK_MEDIA_ASSET_KIT_REFERENCES_SONG_VOCALS_MD_10A66B5B7A

# media-asset-kit/scripts/breeze_tts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/breeze_tts.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/breeze_tts.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_BREEZE_TTS_PY_39C9305780'
#!/usr/bin/env python3
"""Breeze TTS 2 runner for Apple Silicon (media-asset-kit skill). Runs inside the shared mlx-audio venv.

Designs a voice from a text description (or follows a reference clip) and speaks one line per job, loading the
model once. It mirrors upstream's tools/breeze_batch.py (shanshiba-workflow): cfg 4 when there is a description,
1 otherwise; repetition penalty 1.1; up to 1500 tokens; one seed per job. media_kit.py voice-design builds the jobs.

  breeze_tts.py --home <BREEZE_HOME> --jobs jobs.json
  jobs.json: {"out_dir": "...", "jobs": [{"name", "text", "instruction"?, "ref_audio"?, "ref_text"?, "seed"?, "cfg"?}]}

Existing outputs are skipped. Each finished job prints one line starting with TAKE and a JSON object.
Licence: Breeze TTS 2 weights and everything they produce are for research and non-commercial use only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

# A designed voice must say who is speaking (the skill's rule: gender and age written out, never guessed).
_PERSON = r"(?:man|woman|men|women|lady|ladies|gentleman|gentlemen|guy|person|people|voice|narrator|speaker|grandpa|grandma)"
GENDER = re.compile(
    r"\b(?:male|female|man|woman|men|women|boys?|girls?|guys?|lady|ladies|gentleman|gentlemen|masculine|feminine|"
    r"he|she|his|her|him|mother|father|mom|dad|grandma|grandpa|grandmother|grandfather|aunt|uncle)\b|"
    r"[男女他她]|阿姨|叔叔|伯伯|阿伯|爸爸|媽媽|爺爺|奶奶|阿公|阿嬤|外婆|外公|哥哥|姐姐|姊姊|弟弟|妹妹|先生|小姐|太太",
    re.IGNORECASE)
AGE = re.compile(
    r"\d+\s*-?\s*(?:year|yr)s?[- ]old|\baged \d+|"
    r"\b(?:early |mid |late |mid-)?(?:teens|twenties|thirties|forties|fifties|sixties|seventies|eighties|\d0s)\b|"
    r"\b(?:teen(?:age|ager)?s?|young|younger|elderly|middle-aged|child|children|kids?|adults?|toddler|infant)\b|"
    rf"\b(?:old|older|senior) {_PERSON}\b|"
    r"(?:\d+|[一二三四五六七八九十]+)\s*(?:多|來)?歲|年輕|中年|老年|年長|少年|少女|小孩|孩子|兒童|孩童|童聲|"
    r"青年|小朋友|成年|成人|老人|老先生|老太太|老婦|老伯",
    re.IGNORECASE)


def design_gaps(jobs: list[dict], only_refs: bool = False) -> list[str]:
    """Names of designed-voice jobs whose description leaves out the gender or the age. only_refs: check just the
    character reference voices (ref_*), as upstream's offline answer key (tw_*) is a neutral reading voice."""
    gaps = []
    for job in jobs:
        text = job.get("instruction") or ""
        if not text or job.get("ref_audio") or (only_refs and not str(job.get("name", "")).startswith("ref_")):
            continue
        lack = [w for w, rx in (("性別", GENDER), ("年齡", AGE)) if not rx.search(text)]
        if lack:
            gaps.append(f"{job.get('name')}（缺{'、'.join(lack)}）")
    return gaps

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", type=Path, required=True, help="Breeze TTS 2 install folder (has model/)")
    p.add_argument("--jobs", type=Path, required=True)
    args = p.parse_args(argv)
    spec = json.loads(args.jobs.read_text(encoding="utf-8-sig"))
    gaps = design_gaps(spec["jobs"], only_refs=True)
    if gaps:
        print(f"STOP：角色聲音描述沒寫明性別或年齡：{'、'.join(gaps)}。照 film.json／battle.json 的 voice_design 補上再跑，不猜。",
              flush=True)
        return 2
    out = (args.jobs.parent / spec["out_dir"]).resolve()
    out.mkdir(parents=True, exist_ok=True)

    import mlx.core as mx
    import numpy as np
    import soundfile as sf
    from mlx_audio.tts.utils import load_model

    t0 = time.time()
    model = load_model(str(args.home / "model"))
    print(f"[load] {time.time() - t0:.1f}s", flush=True)
    failed = 0
    for job in spec["jobs"]:
        dest = out / f"{job['name']}.wav"
        if dest.exists():
            print("TAKE " + json.dumps({"name": job["name"], "ok": True, "skipped": True, "file": str(dest)},
                                       ensure_ascii=False), flush=True)
            continue
        seed = int(job.get("seed", 42))
        cfg = float(job.get("cfg", 4.0 if job.get("instruction") else 1.0))
        kw = {"instruct": job.get("instruction")} if job.get("instruction") else {}
        if job.get("ref_audio"):
            ref = Path(job["ref_audio"])
            kw.update(ref_audio=str(ref if ref.is_absolute() else (args.jobs.parent / ref).resolve()),
                      ref_text=job.get("ref_text"))
        t1 = time.time()
        try:
            results = list(model.generate(text=job["text"], cfg_scale=cfg, max_tokens=1500,
                                          repetition_penalty=1.1, seed=seed, **kw))
            sr = results[0].sample_rate if results else 24000
            parts = [np.asarray(r.audio, dtype=np.float32) for r in results]
            audio = np.concatenate(parts) if parts else np.zeros(0, dtype=np.float32)
            if audio.size == 0:
                raise RuntimeError("no audio")
            sf.write(str(dest), audio, sr, subtype="PCM_16")
            print("TAKE " + json.dumps({"name": job["name"], "ok": True, "file": str(dest), "seed": seed, "cfg": cfg,
                                        "seconds": round(time.time() - t1, 1), "audio_seconds": round(audio.size / sr, 2),
                                        "peak_gb": round(mx.get_peak_memory() / 2 ** 30, 1)}, ensure_ascii=False), flush=True)
        except Exception as exc:   # one bad job must not lose the others
            failed += 1
            print("TAKE " + json.dumps({"name": job["name"], "ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]},
                                       ensure_ascii=False), flush=True)
        mx.clear_cache()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_BREEZE_TTS_PY_39C9305780

# media-asset-kit/scripts/breezyvoice_tts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/breezyvoice_tts.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/breezyvoice_tts.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_BREEZYVOICE_TTS_PY_567CC9C4E6'
#!/usr/bin/env python3
"""BreezyVoice zero-shot TTS runner (media-asset-kit skill). Runs inside the BreezyVoice venv.

Reads a reference voice (wav + its exact transcript) and speaks new Taiwanese-Mandarin
lines in that voice. One job per call, or a JSON list of jobs so the model loads once.
Called by `media_kit.py tts`; it sets PYTHONPATH and the interpreter.

  breezyvoice_tts.py --home <BREEZYVOICE_HOME> --text "..." --ref-audio ref.wav --ref-text "..." --out out.wav [--seeds 3]
  breezyvoice_tts.py --home <BREEZYVOICE_HOME> --jobs jobs.json

jobs.json: {"out_dir": "bv", "seeds": 1,
            "jobs": [{"name": "L01", "text": "...", "ref_audio": "ref.wav", "ref_text": "..."}]}
Relative paths resolve against the jobs file. Existing outputs are skipped.

Pronunciation fixes go right after the character as bopomofo, e.g. 連假[:ㄐㄧㄚ4].
Words in scripts/pron_rules.json marked auto for "breezyvoice" or "all" are swapped for same-sound characters
before tagging. Arabic integers are spelled out as Chinese numerals; write decimals and abbreviations
out in Chinese yourself (the text normaliser is a pass-through stub on every OS).
The reading table and the bopomofo-tag handling follow the MIT-licensed batch script of
the shanshiba-workflow repos (mathruffian-dot); the runner itself is rewritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pron_rules  # noqa: E402  (stdlib only)

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Words g2pW has been seen to read the mainland way; tag them with the Taiwanese reading.
TW_READINGS = {
    "連假": "連假[:ㄐㄧㄚ4]", "放假": "放假[:ㄐㄧㄚ4]", "請假": "請假[:ㄐㄧㄚ4]", "暑假": "暑假[:ㄐㄧㄚ4]",
    "寒假": "寒假[:ㄐㄧㄚ4]", "假期": "假[:ㄐㄧㄚ4]期", "假日": "假[:ㄐㄧㄚ4]日",
}
DIGITS = "零一二三四五六七八九"
SAMPLE_RATE = 22050


def spell_int(n: int) -> str:
    if n < 10:
        return DIGITS[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        return ("" if tens == 1 else DIGITS[tens]) + "十" + (DIGITS[ones] if ones else "")
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        if rest == 0:
            return DIGITS[hundreds] + "百"
        if rest < 10:
            return DIGITS[hundreds] + "百零" + DIGITS[rest]
        return DIGITS[hundreds] + "百" + ("一" + spell_int(rest) if rest < 20 else spell_int(rest))
    return "".join(DIGITS[int(c)] for c in str(n))      # years and long numbers: digit by digit


def prepare(text: str) -> str:
    # words BreezyVoice misreads become same-sound characters first (pron_rules.py; MEDIA_KIT_PRON_RULES=0 skips it)
    text = pron_rules.engine_input(text, "breezyvoice")
    # keep tone digits inside [:...] tags, spell out every other integer
    text = re.sub(r"\[:[^\]]*\]|\d+", lambda m: m.group() if m.group().startswith("[") else spell_int(int(m.group())), text)
    for word, tagged in TW_READINGS.items():
        if tagged not in text:
            text = text.replace(word, tagged)
    return text.replace("……", "，").replace("——", "，").replace("～", "！").strip()


def load_wav_16k(path: str):
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio.functional as AF

    data, sr = sf.read(path, dtype="float32", always_2d=True)
    wav = torch.from_numpy(np.ascontiguousarray(data.mean(axis=1)))[None, :]
    if sr != 16000:
        wav = AF.resample(wav, sr, 16000)
    return wav


def save_wav(path: Path, tensor) -> None:
    import soundfile as sf

    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), tensor.squeeze(0).cpu().numpy(), SAMPLE_RATE, subtype="PCM_16")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def last_record(log: Path, name: str) -> dict | None:
    """The newest log record for this take. A run killed mid-write can leave half a character or half a line at the
    end; that line is ignored instead of stopping the whole batch."""
    last = None
    if log.exists():
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict) and rec.get("name") == name:
                last = rec
    return last


def append_record(log: Path, record: dict) -> None:
    broken = log.exists() and log.stat().st_size > 0 and not log.read_bytes().endswith(b"\n")
    with open(log, "a", encoding="utf-8") as f:
        f.write(("\n" if broken else "") + json.dumps(record, ensure_ascii=False) + "\n")


def existing_take(dest: Path, job: dict, log: Path, single: bool) -> tuple[str, str]:
    """What to do with a file already at dest: ("keep", note) or ("redo", why). job carries text, ref_text,
    tts_input (the text after the pronunciation swaps, so a new swap rule redoes the line) and ref_sha256 (the
    reference clip's content, so a renamed film folder changes nothing and a re-recorded clip does).

    A single --text call keeps the file only when the log proves it is this very output made from the same words and
    reference; otherwise old audio would be handed back as the new line. A batch (--jobs) resumes and must never
    destroy a take somebody chose: it redoes a line only when the file is still the one the log recorded and the
    words or the reference changed. Files without a record, records from before the hashes, and files replaced after
    they were recorded are all kept."""
    rec = last_record(log, dest.stem)
    complete = bool(rec) and all(rec.get(k) for k in ("out_sha256", "ref_sha256"))
    # tts_input is what the model was given after the pronunciation swaps: a new rule changes it with the same text
    changed = bool(rec) and (rec.get("text") != job["text"]
                             or any(rec.get(k) not in (None, job.get(k)) for k in ("ref_text", "ref_sha256", "tts_input")))
    ours = complete and rec["out_sha256"] == sha256_of(dest)
    if single:
        if ours and not changed and rec.get("ref_text") == job["ref_text"]:
            return "keep", ""
        return "redo", "是別的台詞、別的參考聲音，或來源不明的舊檔"
    if ours:
        return ("redo", "的台詞或參考聲音改了") if changed else ("keep", "")
    if not changed:
        return "keep", ""
    why = "紀錄之後被換過" if complete else "的紀錄是舊格式"
    return "keep", f"注意：{dest.name} {why}，而台詞或參考聲音和紀錄不同；保留現有的檔。要重做就先把它移走再跑。"


def keep_previous(dest: Path) -> Path:
    """Move an existing take into _prev/ beside it (never deleted)."""
    folder = dest.parent / "_prev"
    folder.mkdir(exist_ok=True)
    stamp, n = time.strftime("%Y%m%d-%H%M%S"), 0
    while True:
        old = folder / f"{dest.stem}.{stamp}{f'-{n}' if n else ''}{dest.suffix}"
        if not old.exists():
            break
        n += 1
    dest.rename(old)
    return old


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--home", required=True, help="BreezyVoice home: code/, model/ live here")
    ap.add_argument("--text")
    ap.add_argument("--ref-audio")
    ap.add_argument("--ref-text")
    ap.add_argument("--out", help="output .wav (single job); with --seeds >1 the seed is added to the name")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--jobs", help="JSON job list")
    ap.add_argument("--threads", type=int, default=os.cpu_count() or 4)
    args = ap.parse_args()

    home = Path(args.home).expanduser().resolve()
    code, model = home / "code", home / "model"
    if args.jobs:
        spec_path = Path(args.jobs).expanduser().resolve()
        spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
        base = spec_path.parent
        out_dir = (base / spec.get("out_dir", "bv")).resolve()
        default_seeds = int(spec.get("seeds", 1))
        jobs = spec["jobs"]
    else:
        if not (args.text and args.ref_audio and args.ref_text and args.out):
            ap.error("single job needs --text, --ref-audio, --ref-text and --out (or use --jobs)")
        base = Path.cwd()
        out_path = Path(args.out).expanduser().resolve()
        if out_path.suffix.lower() != ".wav":
            ap.error(f"--out 要是 .wav（這個程式只寫 WAV）：{out_path.name}；要別的格式先做成 .wav 再用 ffmpeg 轉")
        out_dir = out_path.parent
        default_seeds = args.seeds
        jobs = [{"name": out_path.stem, "text": args.text, "ref_audio": args.ref_audio, "ref_text": args.ref_text}]

    def resolve(p: str) -> str:
        return str(Path(p).expanduser() if Path(p).expanduser().is_absolute() else (base / p).resolve())

    os.chdir(code)                     # the upstream code loads its g2pW model relative to the repo
    import torch
    import torchaudio
    if not hasattr(torchaudio, "set_audio_backend"):
        # removed in torchaudio 2.9; only the training data pipeline (imported via cosyvoice.yaml) calls it
        torchaudio.set_audio_backend = lambda *_args, **_kwargs: None
    from g2pw import G2PWConverter
    from single_inference import CustomCosyVoice, get_bopomofo_rare

    torch.set_num_threads(max(1, args.threads))   # single_inference pins it to 1 at import time
    t0 = time.time()
    voice = CustomCosyVoice(str(model))
    g2p = G2PWConverter()
    g2p.num_workers = 0                # multiprocess DataLoader hangs on Windows and macOS spawn
    print(f"[load] {time.time() - t0:.1f}s device={'cuda' if torch.cuda.is_available() else 'cpu'} threads={torch.get_num_threads()}", flush=True)

    prompts: dict = {}
    hashes: dict = {}
    log = out_dir / "breezyvoice_log.jsonl"
    written = []
    for job in jobs:
        ref_audio, ref_text = resolve(job["ref_audio"]), job["ref_text"]
        if (ref_audio, ref_text) not in prompts:
            norm = voice.frontend.text_normalize_new(ref_text, split=False)
            prompts[(ref_audio, ref_text)] = (load_wav_16k(ref_audio), get_bopomofo_rare(norm, g2p))
        speech, prompt_text = prompts[(ref_audio, ref_text)]
        text = prepare(job["text"])
        tagged = get_bopomofo_rare(text if "[" in text else voice.frontend.text_normalize_new(text, split=False), g2p)
        seeds = int(job.get("seeds", default_seeds))
        for seed in range(1, seeds + 1):
            name = job["name"] if seeds == 1 else f"{job['name']}_s{seed}"
            suffix = out_path.suffix if not args.jobs else ".wav"
            dest = out_dir / f"{name}{suffix}"
            if ref_audio not in hashes:
                hashes[ref_audio] = sha256_of(Path(ref_audio))
            why = None
            if dest.exists():
                same = {"text": job["text"], "ref_text": ref_text, "ref_sha256": hashes[ref_audio], "tts_input": tagged}
                action, why = existing_take(dest, same, log, single=not args.jobs)
                if action == "keep":
                    if why:
                        print(why, flush=True)
                    print(f"[skip] {dest.name}", flush=True)
                    written.append(str(dest))
                    continue
            torch.manual_seed(seed)
            t = time.time()
            result = voice.inference_zero_shot_no_normalize(tagged, prompt_text, speech)
            # written aside first: a take that fails leaves whatever is at dest where it is
            out_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".bv-new-", dir=out_dir) as aside:
                new = Path(aside) / dest.name
                save_wav(new, result["tts_speech"])
                digest = sha256_of(new)
                if dest.exists():
                    print(f"[old] {dest.name} {why or '已經有檔'}，移到 {keep_previous(dest)}", flush=True)
                new.replace(dest)
            seconds = result["tts_speech"].shape[1] / SAMPLE_RATE
            record = {"name": name, "seed": seed, "file": str(dest), "text": job["text"], "tts_input": tagged,
                      "ref_audio": str(ref_audio), "ref_text": ref_text,
                      "ref_sha256": hashes[ref_audio], "out_sha256": digest,
                      "gen_s": round(time.time() - t, 2), "audio_s": round(seconds, 2)}
            append_record(log, record)
            print(f"[ok] {dest.name} {record['audio_s']}s audio in {record['gen_s']}s", flush=True)
            written.append(str(dest))
    print(f"[done] {len(written)} file(s), total {time.time() - t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_BREEZYVOICE_TTS_PY_567CC9C4E6

# media-asset-kit/scripts/castcheck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/castcheck.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/castcheck.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_CASTCHECK_PY_133C309B02'
#!/usr/bin/env python3
"""Cast face check (media-asset-kit): are two characters' faces too alike? Upstream's drama checklist asks that a
new character's look be compared side by side with the existing cast before it is accepted, and names a castcheck.py
(OpenCV Zoo's YuNet face detector + SFace identity vectors) that it does not ship. This is that check, built to run on
a Mac with what is already there, in three levels:

  auto    YuNet and SFace models both present: cosine similarity for every pair. Upstream's author calibrated on 66
          of their own character portraits: 0.45 or more = too alike (not used), 0.40-0.45 = look side by side
          (their pairs: median 0.16, p95 0.38). Another art style or model needs its own calibration, so here these
          only order what a person looks at.
  faces   only YuNet (film_mac's battle frames stage already downloads it, about 230 KB): faces are found and
          cropped, head tilt (eye line over 10 degrees) and a cropped-off neck are measured, and every pair is put
          side by side for a person to tick in castcheck.md.
  manual  no OpenCV or no YuNet: the whole portraits go side by side, every pair to tick.
Nothing is downloaded. For `auto`, put OpenCV Zoo's face_recognition_sface_2021dec.onnx (about 37 MB, Apache-2.0) in
$AI_ROOT/tools/models/ or $MEDIA_KIT_HOME/film-mac/airoot/tools/models/ (where film_mac keeps YuNet), set
FILM_MAC_SFACE, or pass --sface; downloading it is the user's call. A model file that does not load, or an OpenCV too
old for FaceDetectorYN / FaceRecognizerSF, drops to the next level with a note instead of failing.

  python3 castcheck.py <portrait or folder> [...] [--against <folder of earlier characters> ...] [--out <folder>]
      [--yunet <onnx>] [--sface <onnx>] [--manual]

Writes <out>/faces.jpg (one tile per portrait), <out>/pairs_NN.jpg (pairs side by side, most alike first),
<out>/castcheck.md (the tick sheet; a tick is kept on a re-run only while both portraits are unchanged, by a short
SHA-256 of each file, so a redrawn portrait is looked at again) and <out>/castcheck.json, and prints one
line starting with CASTCHECK. Default <out>: a castcheck/ folder inside the first folder given (or inside the
first portrait's folder when only files are given); film_mac's gates pass out/review/qa/castcheck/.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import re
import sys
from pathlib import Path

TOO_ALIKE, LOOK = 0.45, 0.40          # upstream's reference values (see the docstring)
TILT_DEG = 10.0
YUNET = "face_detection_yunet_2023mar.onnx"
SFACE = "face_recognition_sface_2021dec.onnx"
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
SKIP = re.compile(r"^(_|MIC$)", re.I)   # contact sheets, and the battle template's microphone prop


def images(paths: list[Path]) -> list[Path]:
    out = []
    for p in paths:
        p = Path(p).expanduser()
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.suffix.lower() in IMAGE_EXT and not SKIP.search(f.stem))
        elif p.suffix.lower() in IMAGE_EXT and p.is_file():
            out.append(p)
    return list(dict.fromkeys(out))


def owner(f: Path) -> str:
    """The film an earlier portrait belongs to: <film>/out/chars/A.png -> <film>."""
    d = f.parent
    while d.name in ("chars", "out") and d.parent != d:
        d = d.parent
    return d.name


def model_dirs() -> list[Path]:
    dirs = []
    if os.environ.get("AI_ROOT"):
        dirs.append(Path(os.environ["AI_ROOT"]) / "tools" / "models")
    home = Path(os.environ.get("MEDIA_KIT_HOME") or Path(os.environ.get(
        "AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools")) / "media-asset-kit")
    dirs.append(home / "film-mac" / "airoot" / "tools" / "models")
    return dirs


def find_model(given: str | None, env: str, name: str) -> Path | None:
    for cand in [given, os.environ.get(env)] + [str(d / name) for d in model_dirs()]:
        if cand and Path(cand).expanduser().is_file():
            return Path(cand).expanduser()
    return None


def classify(score: float | None) -> str:
    if score is None:
        return "沒量"
    return "太像" if score >= TOO_ALIKE else ("並排看" if score >= LOOK else "不像")


def tilt_deg(right_eye: tuple[float, float], left_eye: tuple[float, float]) -> float:
    """Angle of the eye line from horizontal, in degrees (YuNet gives the right eye first)."""
    (rx, ry), (lx, ly) = right_eye, left_eye
    ang = math.degrees(math.atan2(ly - ry, lx - rx))
    return round(abs((ang + 90) % 180 - 90), 1)


def neck_cut(face_box: tuple[float, float, float, float], image_h: int) -> bool:
    """A waist-up portrait should show the neck: less than half a face height below the chin means it is cut off."""
    _, y, _, h = face_box
    return image_h - (y + h) < 0.5 * h


def detect(img, yunet: Path):
    """The biggest face: (box x,y,w,h, right eye, left eye, raw row) or None."""
    import cv2
    h, w = img.shape[:2]
    det = cv2.FaceDetectorYN.create(str(yunet), "", (w, h), 0.6)
    _, faces = det.detect(img)
    if faces is None or len(faces) == 0:
        return None
    f = max(faces, key=lambda r: r[2] * r[3])
    return (tuple(float(v) for v in f[:4]), (float(f[4]), float(f[5])), (float(f[6]), float(f[7])), f)


def analyse(files: list[Path], labels: list[str], yunet: Path | None, sface: Path | None, manual: bool) -> tuple[str, list[dict]]:
    from PIL import Image
    mode, cv2, rec, notes = "manual", None, None, []
    if not manual and yunet:
        try:
            import cv2  # noqa: F811
            cv2.FaceDetectorYN.create(str(yunet), "", (320, 320), 0.6)   # loads the model once: a bad file fails here
            mode = "faces"
        except ImportError:
            cv2 = None
            notes.append("這個 Python 沒有 OpenCV")
        except Exception as err:   # cv2.error (bad model) or an OpenCV without FaceDetectorYN
            cv2 = None
            notes.append(f"YuNet 載不進來（{type(err).__name__}: {str(err)[:120]}），改整張並排")
    if mode == "faces" and sface:
        try:
            rec = cv2.FaceRecognizerSF.create(str(sface), "")
            mode = "auto"
        except Exception as err:
            rec = None
            notes.append(f"SFace 載不進來（{type(err).__name__}: {str(err)[:120]}），相似度沒量")
    rows = []
    for f, label in zip(files, labels):
        row = {"file": str(f), "label": label, "face": None, "notes": [], "feature": None}
        pil = Image.open(f).convert("RGB")
        row["size"] = list(pil.size)
        crop = None
        if cv2 is not None:
            img = cv2.imread(str(f))
            try:
                found = detect(img, yunet) if img is not None else None
            except Exception as err:   # an odd image size or channel count: this portrait goes whole, by eye
                found = None
                row["notes"].append(f"偵測失敗（{type(err).__name__}）")
            if found:
                box, reye, leye, raw = found
                row["face"] = [round(v, 1) for v in box]
                t = tilt_deg(reye, leye)
                row["tilt"] = t
                if t > TILT_DEG:
                    row["notes"].append(f"歪頭 {t}°")
                if neck_cut(box, img.shape[0]):
                    row["notes"].append("脖子可能被裁掉")
                x, y, w, h = box
                cx, cy, side = x + w / 2, y + h / 2, max(w, h) * 1.6
                crop = pil.crop((int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2)))
                if rec is not None:
                    try:
                        aligned = rec.alignCrop(img, raw)
                        row["feature"] = rec.feature(aligned).flatten().tolist()
                    except Exception as err:
                        row["notes"].append(f"相似度沒量（{type(err).__name__}）")
            else:
                row["notes"].append("沒找到臉")
        if crop is None:
            side = min(pil.size)
            crop = pil.crop(((pil.width - side) // 2, 0, (pil.width + side) // 2, side))
        row["crop"] = crop
        row["sha"] = fingerprint(f)
        rows.append(row)
    return mode, rows, notes


def fingerprint(f: Path) -> str:
    import hashlib
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()[:10]


def cosine(a: list[float] | None, b: list[float] | None) -> float | None:
    if not a or not b:
        return None
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return round(dot / (na * nb), 3) if na and nb else None


def pairs_of(rows: list[dict], n_new: int) -> list[dict]:
    """Every pair among the new portraits, and each new one against every earlier character; most alike first."""
    idx = list(itertools.combinations(range(n_new), 2)) + [(i, j) for i in range(n_new) for j in range(n_new, len(rows))]
    out = []
    for i, j in idx:
        s = cosine(rows[i]["feature"], rows[j]["feature"])
        out.append({"a": rows[i]["label"], "b": rows[j]["label"], "i": i, "j": j, "score": s, "verdict": classify(s),
                    "sha": f"{rows[i].get('sha', '')}/{rows[j].get('sha', '')}"})
    order = {"太像": 0, "並排看": 1, "沒量": 2, "不像": 3}
    return sorted(out, key=lambda p: (order[p["verdict"]], -(p["score"] or 0)))


def keep_ticks(md: Path) -> dict[tuple[str, str], str]:
    """Ticks a person already made in castcheck.md, keyed by (pair, portrait fingerprints): a redrawn portrait has a
    new fingerprint, so its old tick is dropped and the pair is looked at again."""
    if not md.exists():
        return {}
    ticks = {}
    for line in md.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and "↔" in cells[0] and "[x]" in cells[-1].lower():
            ticks[(cells[0], cells[-2])] = cells[-1]
    return ticks


def write_outputs(out: Path, mode: str, rows: list[dict], pairs: list[dict], tile: int = 256, per_sheet: int = 8,
                  notes: list[str] | None = None) -> dict:
    from PIL import Image, ImageDraw
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("pairs_*.jpg"):
        old.unlink()
    thumbs = [r["crop"].resize((tile, tile)) for r in rows]
    cols = min(6, max(1, len(rows)))
    sheet = Image.new("RGB", (cols * tile, ((len(rows) + cols - 1) // cols) * (tile + 20)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for k, (r, th) in enumerate(zip(rows, thumbs)):
        x, y = (k % cols) * tile, (k // cols) * (tile + 20)
        sheet.paste(th, (x, y + 20))
        d.text((x + 4, y + 4), r["label"][:36], fill=(255, 230, 0))
    sheet.save(out / "faces.jpg", quality=85)
    sheets = []
    for s in range(0, len(pairs), per_sheet):
        chunk = pairs[s:s + per_sheet]
        img = Image.new("RGB", (2 * tile + 8, len(chunk) * (tile + 20)), (24, 24, 24))
        d = ImageDraw.Draw(img)
        for k, p in enumerate(chunk):
            y = k * (tile + 20)
            score = "-" if p["score"] is None else f"{p['score']:.2f}"
            color = (255, 80, 80) if p["verdict"] == "太像" else (255, 230, 0)
            d.text((4, y + 4), f"#{s + k + 1} cos {score}", fill=color)
            img.paste(thumbs[p["i"]], (0, y + 20))
            img.paste(thumbs[p["j"]], (tile + 8, y + 20))
        dst = out / f"pairs_{s // per_sheet + 1:02d}.jpg"
        img.save(dst, quality=85)
        sheets.append(dst.name)
    md = out / "castcheck.md"
    ticks = keep_ticks(md)
    how = {"auto": f"SFace 相似度（上游參考：≥{TOO_ALIKE} 太像不採用、{LOOK}–{TOO_ALIKE} 要並排看；換畫風要重新校準）",
           "faces": f"只有 YuNet：臉已裁好、量了歪頭與脖子，相似度沒量（要自動量需要 {SFACE}，約 37 MB）",
           "manual": "沒有 OpenCV 或 YuNet：整張定妝照並排，全部人工看"}[mode]
    lines = [f"# 角色臉孔盤點（{mode}）", "", how, "",
             f"總覽：faces.jpg；兩兩並排：{'、'.join(sheets) or '（只有一張，沒有可比的）'}。逐列勾一個；太像的角色改臉型、五官、髮型髮色或年齡感再重畫。",
             *([""] + [f"注意：{n}" for n in notes] if notes else []),
             "", "| 兩位角色 | 相似度 | 程式判斷 | 圖的指紋 | 人工判斷 |", "|:--|:--|:--|:--|:--|"]
    for k, p in enumerate(pairs, 1):
        key = f"{p['a']} ↔ {p['b']}"
        score = "沒量" if p["score"] is None else f"{p['score']:.2f}"
        tick = ticks.get((key, p["sha"]), "[ ] 不像 [ ] 太像")
        lines.append(f"| {key} | {score} | {p['verdict']}（並排圖第 {k} 組） | {p['sha']} | {tick} |")
    notes = [f"- {r['label']}：{'、'.join(r['notes'])}" for r in rows if r["notes"]]
    if notes:
        lines += ["", "## 每張定妝照", ""] + notes
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    report = {"mode": mode, "notes": notes or [], "too_alike": TOO_ALIKE, "look": LOOK, "faces_sheet": "faces.jpg", "pair_sheets": sheets,
              "portraits": [{k: v for k, v in r.items() if k not in ("crop", "feature")} for r in rows],
              "pairs": [{k: v for k, v in p.items() if k not in ("i", "j")} for p in pairs]}
    (out / "castcheck.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--against", action="append", type=Path, default=[], help="earlier characters to compare with")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--yunet")
    ap.add_argument("--sface")
    ap.add_argument("--manual", action="store_true", help="skip face detection: whole portraits, all by eye")
    a = ap.parse_args(argv)
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("STOP：要 Pillow（python-tools-python castcheck.py …，或 H3 的 Python）。")
        return 2
    new = images(a.paths)
    old = [f for f in images(a.against) if f not in new]
    if not new:
        print("CASTCHECK mode=none portraits=0 pairs=0 too_alike=0 look=0 portrait_notes=0 out=-（沒有定妝照可比）")
        return 0
    labels = [f.stem for f in new] + [f"{owner(f)}/{f.stem}" for f in old]
    yunet = find_model(a.yunet, "FILM_MAC_YUNET", YUNET)
    sface = find_model(a.sface, "FILM_MAC_SFACE", SFACE)
    mode, rows, notes = analyse(new + old, labels, yunet, sface, a.manual)
    pairs = pairs_of(rows, len(new))
    first = next((p for p in a.paths if p.is_dir()), new[0].parent)
    out = a.out or Path(first) / "castcheck"
    write_outputs(out, mode, rows, pairs, notes=notes)
    too = sum(p["verdict"] == "太像" for p in pairs)
    look = sum(p["verdict"] == "並排看" for p in pairs)
    flagged = sum(bool(r["notes"]) for r in rows)
    print(f"CASTCHECK mode={mode} portraits={len(rows)} pairs={len(pairs)} too_alike={too} look={look} "
          f"portrait_notes={flagged} out={out}")
    if mode != "auto":
        why = ("用了 --manual" if a.manual else f"沒有 {YUNET}（約 230 KB）" if not yunet
               else "；".join(notes) if notes else f"沒有 {SFACE}（約 37 MB，OpenCV Zoo，Apache-2.0）")
        print(f"  相似度沒量：{why}；兩兩並排圖逐組人工勾 castcheck.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_CASTCHECK_PY_133C309B02

# media-asset-kit/scripts/comfy_mac_compat.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/comfy_mac_compat.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/comfy_mac_compat.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_COMFY_MAC_COMPAT_PY_6AD0DE897C'
"""ComfyUI start-up patch for Apple Silicon (media-asset-kit, h3local). Installed as custom_nodes/media_kit_mac_compat/__init__.py.

It adds no nodes. It only works around PyTorch ops that have no half-precision kernel on this Mac, so core nodes written
for NVIDIA still run:
  - F.interpolate(..., antialias=True) on float16/bfloat16 (MoGe's resize in make_whitemodel.py): the antialiased
    bilinear/bicubic kernel exists only for float32 here ("compute_index_ranges_weights" not implemented for 'Half'),
    so the resize runs in float32 and the result goes back to the input's dtype.
  - MoGe (make_whitemodel.py's field-of-view step) loads on comfy.model_management.text_encoder_device(), which is
    the CPU on a unified-memory Mac; its float16 matmuls then crawl on the CPU (one 672x384 frame ran >12 minutes,
    2026-11-26). MoGe is moved to the GPU (MPS) instead; text encoders and everything else keep ComfyUI's choice.
  - SAM 3D Body's forward-kinematics walk in float64 (MPS has no float64): that step runs on the CPU.
  - SAM 3D Body in bfloat16 aborts on a Metal matmul assertion: its loader gets float32 on MPS.
"""
import torch
import torch.nn.functional as F

_interpolate = F.interpolate


def _interpolate_aa_safe(input, *args, **kwargs):
    if kwargs.get("antialias") and isinstance(input, torch.Tensor) and input.dtype in (torch.float16, torch.bfloat16):
        return _interpolate(input.float(), *args, **kwargs).to(input.dtype)
    return _interpolate(input, *args, **kwargs)


if getattr(F.interpolate, "__name__", "") != "_interpolate_aa_safe":
    F.interpolate = _interpolate_aa_safe


def _moge_on_gpu():
    try:
        import comfy.model_management as mm
        import comfy.ldm.moge.model as moge
    except Exception:   # older ComfyUI without MoGe: nothing to do
        return
    if not torch.backends.mps.is_available() or getattr(moge.MoGeModel.__init__, "_media_kit", False):
        return
    init = moge.MoGeModel.__init__

    def __init__(self, *args, **kwargs):
        init(self, *args, **kwargs)
        gpu = mm.get_torch_device()
        if self.load_device.type == "cpu" and gpu.type == "mps":
            self.load_device = self.patcher.load_device = gpu
    __init__._media_kit = True
    moge.MoGeModel.__init__ = __init__


_moge_on_gpu()


def _sam3d_fk_on_cpu():
    """SAM 3D Body's skeleton walk upcasts to float64, which MPS has no dtype for; run that small step
    (127 joints per frame) on the CPU in float64, as upstream does, and hand the result back to the GPU."""
    try:
        import comfy.ldm.sam3d_body.mhr.mhr_rig as rig
    except Exception:
        return
    fk = rig._global_skel_state_from_local
    if getattr(fk, "_media_kit", False):
        return

    def _global_skel_state_from_local(local, pmi_levels):
        if local.device.type == "mps":
            levels = [(s.cpu(), t.cpu()) for s, t in pmi_levels]
            return fk(local.cpu(), levels).to(local.device)
        return fk(local, pmi_levels)
    _global_skel_state_from_local._media_kit = True
    rig._global_skel_state_from_local = _global_skel_state_from_local


_sam3d_fk_on_cpu()


def _sam3d_float32():
    """SAM 3D Body in bfloat16 aborts the whole ComfyUI process on MPS (Metal assertion "Destination NDArray and
    Accumulator NDArray cannot have different datatype in MPSNDArrayMatrixMultiplication", 2026-11-26). Its loader
    asks unet_dtype() for the dtype; only that caller gets float32 on MPS (about 5 GB instead of 2.5 GB)."""
    import sys
    try:
        import comfy.model_management as mm
    except Exception:
        return
    pick = mm.unet_dtype
    if getattr(pick, "_media_kit", False):
        return

    def unet_dtype(*args, **kwargs):
        caller = sys._getframe(1).f_globals.get("__name__", "")
        dev = kwargs.get("device") if "device" in kwargs else (args[0] if args else None)
        if caller.endswith("nodes_sam3d_body") and getattr(dev, "type", "") == "mps":
            return torch.float32
        return pick(*args, **kwargs)
    unet_dtype._media_kit = True
    mm.unet_dtype = unet_dtype


_sam3d_float32()


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_COMFY_MAC_COMPAT_PY_6AD0DE897C

# media-asset-kit/scripts/cut_sheet.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/cut_sheet.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/cut_sheet.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_CUT_SHEET_PY_CA9252530E'
#!/usr/bin/env python3
"""Cut-point contact sheets (media-asset-kit): a few frames before and after every cut, side by side, so a person can
spot jump cuts (the same person in the same framing on both sides), continuity breaks and props that change.

Upstream's drama checklist asks for exactly this sheet and for the same-framing cuts to be listed, but says "use your
own script" (it ships none). This is that script, for film_mac's cut gate and for any edited video.

  python3 cut_sheet.py <video> --edl out/post/edl.json          a short film's cuts (shot starts in the film)
  python3 cut_sheet.py <video> --timeline out/h3/timeline.json  a battle's cuts
  python3 cut_sheet.py <video> --cuts 3.2,7.85,12               cut times in seconds
      [--out <folder>] [--frames 3] [--gap 2] [--width 320] [--per-sheet 6] [--similar 6.0]

Each row is one cut: `frames` frames before it (`gap` frames apart, the last one just before the cut), a red bar, and
`frames` frames from the cut on. Rows whose last-before and first-after frames look alike (mean grey difference of
small thumbnails below --similar, 0-255) are marked "可能跳接" and listed first in cuts.json: same framing on both
sides of a cut is what a jump cut looks like, but a wanted match cut looks the same, so a person decides.
Writes <out>/cut_01.jpg ... and <out>/cuts.json; prints one summary line starting with CUT_SHEET. Exit 1 when a cut
lies outside the video, a frame cannot be read, or there are cuts but no sheet; 1 (STOP) when the file has no video.
Needs ffmpeg (frames) and Pillow (the sheets); nothing is downloaded.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def cuts_from_edl(path: Path) -> list[dict]:
    """make_film.py's out/post/edl.json: {"shots": [{"id", "start", "dur"}, ...]}; a cut sits at each shot's start
    after the first."""
    shots = sorted(json.loads(Path(path).read_text(encoding="utf-8")).get("shots", []), key=lambda s: float(s["start"]))
    out = []
    for prev, cur in zip(shots, shots[1:]):
        out.append({"t": float(cur["start"]), "from": str(prev.get("id", "")), "to": str(cur.get("id", ""))})
    return out


def cuts_from_timeline(path: Path) -> list[dict]:
    """make_battle.py's out/h3/timeline.json: a list of {"id", "start", "end"} (or {"shots": {id: {start, dur}}})."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        rows = sorted(({"id": k, "start": float(v["start"])} for k, v in data.get("shots", {}).items()),
                      key=lambda r: r["start"])
    else:
        rows = sorted(data, key=lambda r: float(r["start"]))
    return [{"t": float(cur["start"]), "from": str(prev.get("id", "")), "to": str(cur.get("id", ""))}
            for prev, cur in zip(rows, rows[1:])]


def cuts_from_list(text: str) -> list[dict]:
    times = sorted(float(x) for x in text.replace("，", ",").split(",") if x.strip())
    return [{"t": t, "from": "", "to": ""} for t in times]


def probe(video: Path) -> tuple[float, float]:
    """(frames per second, duration in seconds) from ffprobe."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=avg_frame_rate,r_frame_rate:format=duration", "-of", "json", str(video)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"ffprobe 讀不了 {video}：{r.stderr.strip()[-200:]}")
    d = json.loads(r.stdout)
    if not d.get("streams"):
        raise SystemExit(f"STOP：{video} 沒有畫面（找不到影像軌），剪接點並排圖做不出來")
    st = d["streams"][0]
    fps = 24.0
    for key in ("avg_frame_rate", "r_frame_rate"):
        num, _, den = (st.get(key) or "0/0").partition("/")
        try:
            if float(den or 1) and float(num) / float(den or 1) > 0:
                fps = float(num) / float(den or 1)
                break
        except ValueError:
            continue
    return fps, float((d.get("format") or {}).get("duration") or 0)


def frame_times(t: float, fps: float, frames: int, gap: int, duration: float) -> tuple[list[float], list[float]]:
    """Seek times for `frames` frames before the cut (the last one is the frame just before it) and `frames` from the
    cut on. ffmpeg's accurate seek drops every frame whose timestamp is before the seek time, so frame k is reached by
    seeking a quarter frame before k/fps."""
    cut = round(t * fps)
    last = max(0, int(duration * fps) - 1)
    pick = lambda k: max(0.0, (min(last, max(0, k)) - 0.25) / fps)   # noqa: E731
    before = [pick(cut - 1 - k * gap) for k in range(frames - 1, -1, -1)]
    after = [pick(cut + k * gap) for k in range(frames)]
    return before, after


def grab(video: Path, t: float, width: int, dst: Path) -> bool:
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.4f}", "-i", str(video), "-frames:v", "1",
                        "-vf", f"scale={width}:-2", str(dst)], capture_output=True, text=True)
    return r.returncode == 0 and dst.exists() and dst.stat().st_size > 0


def likeness(a, b) -> float:
    """Mean absolute grey difference of 32x18 thumbnails (0 = identical)."""
    from PIL import Image, ImageChops, ImageStat
    x = a.convert("L").resize((32, 18))
    y = b.convert("L").resize((32, 18))
    return round(ImageStat.Stat(ImageChops.difference(x, y)).mean[0], 2)


def build(video: Path, cuts: list[dict], out: Path, frames: int = 3, gap: int = 2, width: int = 320,
          per_sheet: int = 6, similar: float = 6.0) -> dict:
    from PIL import Image, ImageDraw
    fps, duration = probe(video)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("cut_*.jpg"):   # this tool's own sheets: a shorter cut list must not leave old ones behind
        old.unlink()
    rows, problems = [], []
    with tempfile.TemporaryDirectory(prefix="cutsheet-") as tmp:
        for i, cut in enumerate(cuts, 1):
            if not 0 < cut["t"] < duration:
                problems.append(f"#{i} {cut['t']:.2f}s 不在影片裡（片長 {duration:.2f}s）")
                continue
            before, after = frame_times(cut["t"], fps, frames, gap, duration)
            ims = []
            for j, t in enumerate(before + after):
                f = Path(tmp) / f"{i}_{j}.png"
                ims.append(Image.open(f).convert("RGB") if grab(video, t, width, f) else None)
            if not any(ims):
                problems.append(f"#{i} {cut['t']:.2f}s 一格都沒抓到")
                continue
            if not all(ims):
                problems.append(f"#{i} {cut['t']:.2f}s 有 {sum(1 for im in ims if im is None)} 格沒抓到")
            score = likeness(ims[frames - 1], ims[frames]) if ims[frames - 1] and ims[frames] else None
            rows.append({**cut, "n": i, "before": [round(t, 3) for t in before], "after": [round(t, 3) for t in after],
                         "diff": score, "jump_suspect": score is not None and score < similar, "images": ims})
    h = max((im.height for r in rows for im in r["images"] if im), default=int(width * 9 / 16))
    bar, label_h = 6, 22
    sheets = []
    for s in range(0, len(rows), per_sheet):
        chunk = rows[s:s + per_sheet]
        sheet = Image.new("RGB", (frames * 2 * width + bar, len(chunk) * (h + label_h)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for k, r in enumerate(chunk):
            y = k * (h + label_h)
            tag = f"#{r['n']} {r['t']:.2f}s {r['from']} -> {r['to']}  diff {r['diff']}"   # the default font has no CJK
            d.text((6, y + 4), tag + ("  JUMP?" if r["jump_suspect"] else ""),
                   fill=(255, 80, 80) if r["jump_suspect"] else (255, 230, 0))
            for j, im in enumerate(r["images"]):
                x = j * width + (bar if j >= frames else 0)
                if im:
                    sheet.paste(im, (x, y + label_h))
            d.rectangle([frames * width, y + label_h, frames * width + bar - 1, y + label_h + h], fill=(230, 30, 30))
        dst = out / f"cut_{s // per_sheet + 1:02d}.jpg"
        sheet.save(dst, quality=85)
        sheets.append(str(dst))
    if cuts and not sheets:
        problems.append("有剪接點卻一張圖都沒做出來")
    report = {"video": str(video), "fps": round(fps, 3), "duration": round(duration, 3), "frames": frames, "gap": gap,
              "similar_below": similar, "sheets": sheets, "cuts_in": len(cuts), "problems": problems,
              "cuts": sorted(({k: v for k, v in r.items() if k != "images"} for r in rows),
                             key=lambda r: (not r["jump_suspect"], r["t"]))}
    (out / "cuts.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video", type=Path)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--edl", type=Path)
    src.add_argument("--timeline", type=Path)
    src.add_argument("--cuts")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--frames", type=int, default=3)
    ap.add_argument("--gap", type=int, default=2, help="frames between grabbed frames")
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--per-sheet", type=int, default=6)
    ap.add_argument("--similar", type=float, default=6.0)
    a = ap.parse_args(argv)
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("STOP：要 ffmpeg 與 ffprobe（媒體工具箱的共用 python-tools 有附）。")
        return 2
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("STOP：要 Pillow（python-tools-python cut_sheet.py …，或 H3 的 Python）。")
        return 2
    if not a.video.is_file():
        print(f"STOP：找不到影片 {a.video}")
        return 2
    try:
        cuts = cuts_from_edl(a.edl) if a.edl else cuts_from_timeline(a.timeline) if a.timeline else cuts_from_list(a.cuts)
    except (OSError, ValueError, KeyError, TypeError) as err:
        print(f"STOP：讀不出剪接點（{err}）")
        return 2
    out = a.out or a.video.parent / f"{a.video.stem}_cuts"
    rep = build(a.video, cuts, out, a.frames, a.gap, a.width, a.per_sheet, a.similar)
    sus = [c for c in rep["cuts"] if c["jump_suspect"]]
    print(f"CUT_SHEET cuts_in={rep['cuts_in']} cuts={len(rep['cuts'])} jump_suspects={len(sus)} "
          f"sheets={len(rep['sheets'])} problems={len(rep['problems'])} out={out}")
    for c in sus:
        print(f"  可能跳接 #{c['n']} {c['t']:.2f}s {c['from']}→{c['to']}（前後格差 {c['diff']}）")
    for msg in rep["problems"]:
        print(f"  沒做成 {msg}")
    # a cut that is not in the film, or frames that could not be read, is a broken EDL or a broken film: never a pass
    return 1 if rep["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_CUT_SHEET_PY_CA9252530E

# media-asset-kit/scripts/drama3_tts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/drama3_tts.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/drama3_tts.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_DRAMA3_TTS_PY_05C52992ED'
#!/usr/bin/env python3
"""Fish Audio Drama 3 runner for Apple Silicon (media-asset-kit skill). Runs inside the mlx-audio venv.

Speaks a line with the community 4-bit MLX conversion of Drama 3 through mlx-audio, in the
voice of a reference clip (wav + its exact transcript). Called by `media_kit.py drama3`,
which picks the interpreter; voice-reply reaches it the same way for
`--engine drama3 --drama3-backend local` when drama3_voices.json says server "mlx".

  drama3_tts.py --home <DRAMA3_HOME> --text "..." --out out.wav --ref-audio ref.wav --ref-text "..."

Text goes in as written. Traditional characters are read correctly (measured 2026-11-26 on
a Mac mini M5 Pro: local Whisper heard every word), so unlike Ming there is no conversion
to Simplified; only the words in scripts/pron_rules.json marked auto for "drama3" or "all" are swapped for
same-sound characters (MEDIA_KIT_PRON_RULES=0 turns it off). Drama 3 cues such as [語氣溫柔] and paired tags such as <whisper>...</whisper>
pass through; mlx-audio splits long text by sentence and never cuts inside a cue.
Without a reference the voice changes on every run, so that is only for the install
smoke test. Peak MLX memory is printed so callers can see what one line costs.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pron_rules  # noqa: E402  (stdlib only)

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def prepare(text: str) -> str:
    """The model input: the line with the skill's pronunciation swaps for Drama 3 (pron_rules.py); the reference
    transcript is never swapped, it has to match its audio."""
    return pron_rules.engine_input(text, "drama3")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", type=Path, required=True, help="Drama 3 install folder (has model/)")
    p.add_argument("--text", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--ref-audio")
    p.add_argument("--ref-text")
    args = p.parse_args(argv)
    if bool(args.ref_audio) != bool(args.ref_text):
        p.error("--ref-audio and --ref-text go together (the transcript must match the audio exactly)")

    import mlx.core as mx
    import numpy as np
    import soundfile as sf
    from mlx_audio.tts.utils import load_model

    started = time.time()
    model = load_model(args.home / "model")
    loaded = time.time() - started
    kwargs = {"text": prepare(args.text), "verbose": False}
    if args.ref_audio:
        kwargs["ref_audio"] = str(Path(args.ref_audio).expanduser())
        kwargs["ref_text"] = args.ref_text
    pieces, rate = [], None
    for result in model.generate(**kwargs):
        pieces.append(np.asarray(result.audio, dtype=np.float32).reshape(-1))
        rate = result.sample_rate
    peak = mx.get_peak_memory() / 2 ** 30
    mx.clear_cache()
    if not pieces or rate is None:
        print("STOP：Drama 3 沒有產生聲音", file=sys.stderr)
        return 1
    audio = np.concatenate(pieces)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(args.out), audio, rate)
    print(f"[ok] {args.out.name} {len(audio) / rate:.2f}s audio, load {loaded:.1f}s, "
          f"total {time.time() - started:.1f}s, peak {peak:.1f}GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_DRAMA3_TTS_PY_05C52992ED

# media-asset-kit/scripts/film_mac.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_PY_CF453F82F8'
#!/usr/bin/env python3
"""Make a whole short film, or a rap battle, with upstream's one-command templates on an Apple Silicon Mac.

Upstream (local-ai-short-film's shanshiba-workflow) makes a film from one film.json with
pipeline/template_local/make_film.py, and a rap battle from one battle.json with pipeline/template_battle/make_battle.py,
on Windows with an NVIDIA card. This runs those same scripts, unchanged, on this Mac (media-asset-kit): only the
tools they call are swapped for what this toolkit has here.

  python3 film_mac.py new <folder> [--battle]               start from upstream's template (film.json / battle.json)
  python3 film_mac.py run <folder> [stage ...] [options]    make it; no stage = all of upstream's stages in order, but
                                                            it stops at upstream's next human gate (see below)
      --engines codex               images: only the engines the user agreed to, in route order codex,gemini,qwen
                                    (default codex alone; when they fail the run stops with an ASK line, decided
                                    2026-11-27; "qwen" alone keeps every image on this Mac)
      --h3-size 672x384             quick preview size for H3 (default: upstream's 1344x768)
      --keep-server                 leave ComfyUI running afterwards
      --allow-preview-clips         keep clips shot at --h3-size in a full-size run (otherwise it stops)
      --through-gates               run past the human gates; only when the user said so for this run (upstream:
                                    "直接做到好"). The self-checks still run at every gate and stop the run on a
                                    must-fix finding
      --ver N                       film version (upstream's --ver for battles; films keep a copy per version in
                                    out/versions/v<N>/ so a new cut never overwrites the last one)
      --allow-img25                 a battle with image_backend img25 (paid OpenAI images): only after the user agreed
                                    to the count and the cost
      --allow-edge-tts              a run that takes a BreezyVoice route (see below) sends those lines to Microsoft
                                    Edge-TTS for the answer key: only after the user agreed for this film, this time
                                    (knowledge/聲音生成路由.md, 2026-11-10). Without it the run stops; a json with
                                    "commercial": true always stops (a for-profit work never takes this route)
  python3 film_mac.py qa <folder> <gate> [--check-only]     run upstream's self-checks for one gate again
                                                            (film: frames voices h3 cut; battle: songs audio frames h3
                                                            cut); --check-only does not
                                                            mend STUTTER clips, so a finished film stays as it is
  python3 film_mac.py tool [--py voice|h3] [--comfy] [--allow-edge-tts] <folder> <script> [args ...]
                                                            (film_mac's own options go BEFORE the folder; everything
                                                            after the script name is passed to the tool unchanged)
                                                            run one upstream tool (tools/, the template, or a path) with
                                                            this environment: framecheck, clipcheck, flashcheck, stutter,
                                                            blurcheck, preflight, pron_guard, assemble_read, lyric_audit,
                                                            poly_check, dj_align, make_ming.py, rap-battle's dj_redo.py ...
                                                            A template script the folder lacks is copied in from
                                                            upstream's template first (never run from there: it would
                                                            work on upstream's out/). Tools that send lines to Edge-TTS
                                                            (breezyvoice_pick, make_narration, gen_voice --engine edge)
                                                            need --allow-edge-tts; make_film/make_battle go through
                                                            `run`, upstream's paid kie_suno/suno_replace/img25 are refused
  python3 film_mac.py check [--battle]                      which components each stage needs, and which are missing;
                                                            fonts in use and the upstream copy's commit

The folder's film.json or battle.json decides the template. Stages are upstream's:
  film    chars masters frames voices h3 amb edl music ending cut review
  battle  songtext yue songs dj audio chars scenes frames specs h3 cut review srt
          (with no stage and no song files yet, songtext and yue run first: YuE2 on this Mac)
Human gates (upstream's 人工關卡 plus docs/02's reference-voice check and rap-battle's character stage; the same
groups `colab film` enforces):
  film    chars masters frames | voices | h3 | amb edl music ending cut review
  battle  songtext yue | songs dj audio | chars scenes | frames | specs h3 | cut review srt   (a leading audio may join
          specs h3 or cut review srt: it only re-mixes)
`run` does one group, runs upstream's self-checks for that gate (film_mac_qa.py: missing takes, h3_shot's prompt
warnings, split_frame_check, finger_sheet, clipcheck, flashcheck, stutter (STUTTER is mended with stutter.py fix),
blurcheck, colordrift, motion_check, a mouth measure, review.py's five passes judged, pron_guard, preflight, the film's
and phone version's levels, poly_check, dj_align, lyric_audit, gap_check, level_scan, voice_diff ...), writes
out/review/qa/<gate>.md, prints `GATE：` with what a person has to look at and the command for the next group, and
stops. A battle's `specs h3` group lints every spec with h3_shot.py --dry-run before shooting. Exit codes: 0 done or
stopped at a gate, 1 STOP, 3 ASK (image engines), 5 a self-check found something upstream says must be fixed.
What changes on this Mac:
  film chars/masters/frames  local-ai-short-film's codex_frames.py first (Codex CLI, Gemini, then local Qwen;
                             upstream's prompts and seeds); make_film.py then skips what exists
  battle images              its gen_image.py draws each image Codex CLI → Gemini → local Qwen (film_mac_tools/gen_image.py)
  voices (film), dj (battle) Breeze TTS 2 on mlx-audio for the designed reference voices; Ming on mlx for the DJ lines,
                             picked by upstream's own make_ming.py logic
  yue (battle)               YuE2 on mlx-Yue (media_kit.py song --engine yue2); upstream's pick_song.py ranks the takes
  h3, amb                    upstream's h3_shot.py on this Mac's ComfyUI, the graph rewritten to GGUF on the way out
  music (film)               Music 3 on mlx-audio
  cut                        `media_kit.py upscale` in place of RTX VSR: Apple's scaler, or FlashVSR+ 2x for shots marked
                             "upscale": "wide" (or "dance") in the json, and for battle shots whose "dist" is "WIDE"
  transcription              WhisperX (shared whisperx-python), faster-whisper on the CPU when it cannot run; pron_guard.py
                             and make_narration.py stay on faster-whisper (film_mac_site/sitecustomize.py says why)
  song alignment             stable-ts with faster-whisper large-v3-turbo on the CPU, as upstream
  BreezyVoice routes         a film line with voice_mode "fixed", or a battle run with DJ_TTS=breezyvoice: upstream's
                             breezyvoice_batch.py on this toolkit's BreezyVoice (CPU), reached through AI_ROOT/BreezyVoice
                             links; the Edge-TTS answer key and breezyvoice_pick.py as upstream has them
Everything else is upstream's code as it is.

Besides out/, it writes the template's scripts (copied from upstream on every run) and film_mac.json / battle_mac.json
(a copy of the json pointing at the upstream folder; for films the ending credits say what this Mac really used).
Re-running skips everything already in out/, exactly like upstream.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import film_mac_qa as qa  # noqa: E402
import h3_local  # noqa: E402
import h3_upstream  # noqa: E402
import pron_rules  # noqa: E402

KINDS = {
    "film": dict(json="film.json", mac_json="film_mac.json", flag="--film", template="template_local", script="make_film.py",
                 copy=["make_film.py", "review.py"], python="h3",
                 stages=["chars", "masters", "frames", "voices", "h3", "amb", "edl", "music", "ending", "cut", "review"],
                 default=None, comfy={"chars", "masters", "frames", "music", "h3", "amb"},
                 needs={"voices": ["breezetts"], "h3": ["h3local", "separator", "vcswap"], "amb": ["h3local", "vcswap"],
                        "music": ["music3", "separator", "vcswap"], "cut": ["upscale"], "review": ["vcswap"]}),
    "battle": dict(json="battle.json", mac_json="battle_mac.json", flag="--battle", template="template_battle", script="make_battle.py",
                   copy=None, python="voice",
                   stages=["songtext", "yue", "songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"],
                   default=["songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"], comfy={"h3"},
                   needs={"songtext": ["vcswap"], "yue": ["yue2", "separator", "vcswap"], "songs": ["separator", "vcswap"],
                          "dj": ["breezetts", "ming", "vcswap"], "audio": ["vcswap"], "chars": ["vcswap"], "scenes": ["vcswap"],
                          "frames": ["vcswap"], "specs": ["vcswap"], "h3": ["h3local", "vcswap"], "cut": ["upscale", "vcswap"],
                          "review": ["vcswap"], "srt": ["vcswap"]}),
}
FRAMES = HERE.parents[1] / "local-ai-short-film" / "scripts" / "codex_frames.py"


def default_home() -> Path:
    if os.environ.get("MEDIA_KIT_HOME"):
        return Path(os.environ["MEDIA_KIT_HOME"]).expanduser()
    base = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools"))
    return base / "media-asset-kit"


def kind_of(folder: Path) -> str | None:
    return next((k for k, v in KINDS.items() if (folder / v["json"]).exists()), None)


def missing_for(stages: list[str], kind: str, home: Path, bv: list[str] | None = None) -> dict[str, list[str]]:
    """Components each stage still lacks; `bv` = stages that take the BreezyVoice route (see breezyvoice_stages)."""
    import media_kit
    st = media_kit.component_status(home)
    miss = {}
    for s in stages:
        need = list(KINDS[kind]["needs"].get(s, []))
        if s in (bv or []):
            need = [c for c in need if c != "ming"] + ["breezyvoice", "vcswap"]
        lack = [c for c in dict.fromkeys(need) if not (st.get(c) or {}).get("installed")]
        if lack:
            miss[s] = lack
    return miss


def fonts() -> dict:
    """PIL font files and the libass family name for this Mac (upstream's fonts.py knows Windows and Linux)."""
    user, lib, sysf = Path.home() / "Library" / "Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts")
    noto = next((d for d in (user, lib) if (d / "NotoSansTC-Bold.otf").exists()), None)
    jh = str(noto / "NotoSansTC-Regular.otf") if noto else str(sysf / "STHeiti Light.ttc")
    jhbd = str(noto / "NotoSansTC-Bold.otf") if noto else str(sysf / "STHeiti Medium.ttc")
    kai = next(iter(sorted(glob.glob("/System/Library/AssetsV2/*/*/AssetData/BiauKai.ttc")) +
                    sorted(glob.glob("/System/Library/AssetsV2/*/*/AssetData/Kaiti.ttc"))), jhbd)
    return {"FONT_JH": jh, "FONT_JHBD": jhbd, "FONT_KAI": kai, "SUB_FONT_NAME": "Noto Sans TC" if noto else "Heiti TC"}


def overlay_tools(home: Path, upstream_tools: Path) -> Path:
    """A tools folder for the template: every upstream tool linked as it is, the NVIDIA-only ones replaced."""
    mine = HERE / "film_mac_tools"
    dst = home / "film-mac" / "tools"
    dst.mkdir(parents=True, exist_ok=True)
    want = {src.name: src for src in upstream_tools.iterdir()
            if src.name != "__pycache__" and src.name != PRON_RULES and not (mine / src.name).exists()}
    want.update({src.name: src for src in mine.glob("*.py")})
    for old in dst.iterdir():   # every link here is this script's; one upstream no longer has goes away
        if old.is_symlink() and old.name not in want:
            old.unlink()
    for name, src in want.items():   # a new link is renamed over the old one, so a tool is never missing mid-run
        link = dst / name
        if link.is_symlink() and os.readlink(link) == str(src):
            continue
        tmp = dst / f".{name}.{os.getpid()}.tmp"
        tmp.unlink(missing_ok=True)
        tmp.symlink_to(src)
        os.replace(tmp, link)
    merge_pron_rules(home, upstream_tools, dst)
    return dst


PRON_RULES = "pron_guard_rules.json"


FILM_ENGINES = {"all", "h3", "ming", "breezyvoice"}   # the engines whose lines a short film's pron_guard check hears
pron_rule_problems = pron_rules.rule_problems   # one checker for the kit table, local rules and the TTS swap


def merge_pron_rules(home: Path, upstream_tools: Path, dst: Path, kit: Path | None = None) -> None:
    """pron_guard.py reads the rules file next to it. Upstream's rules, then this skill's table (scripts/pron_rules.json,
    the same entries the TTS runners swap with; only rules for the engines a film's lines come from, FILM_ENGINES; an
    entry with the same match and char as an upstream or local rule, or narrowed from an upstream rule, is left out so
    nothing is checked twice), then this Mac's own ($MEDIA_KIT_HOME/film-mac/pron_guard_rules.local.json,
    same {"rules": [...]} shape; add one rule every time the user points out a misread word) are written into the
    tools folder, so upstream's copy and its git pull stay untouched."""
    up = upstream_tools / PRON_RULES
    if not up.exists():
        return
    data = json.loads(up.read_text(encoding="utf-8"))
    upstream = list(data.get("rules", []))
    local = home / "film-mac" / "pron_guard_rules.local.json"
    kept = []
    if local.exists():
        try:
            mine = list(json.loads(local.read_text(encoding="utf-8")).get("rules", []))
        except (OSError, ValueError, AttributeError, TypeError) as err:
            print(f"[film_mac] {local} 讀不出來或格式不是 {{\"rules\": [...]}}（{err}），本機讀音規則沒放進去", flush=True)
        else:
            for i, rule in enumerate(mine):
                problems = pron_rule_problems(rule)
                if problems:
                    print(f"[film_mac] {local.name} 第 {i + 1} 條沒有放進去（{'；'.join(problems)}）：{rule}", flush=True)
                    continue
                if "auto" in rule and not isinstance(rule["auto"], bool):
                    print(f"[film_mac] {local.name} 第 {i + 1} 條的 auto 要寫 true 或 false（現在是 {rule['auto']!r}），"
                          "pron_guard 只認布林 true，這條配音輸入不會自動換字", flush=True)
                kept.append(rule)
    ours = []
    kit = pron_rules.RULES_FILE if kit is None else kit
    if kit.exists():
        try:
            table = pron_rules.kit_rules(kit)
        except (OSError, ValueError) as err:
            print(f"[film_mac] skill 的讀音規則表 {kit.name} 有問題（{err}），這次沒放進去", flush=True)
        else:
            taken = {(r.get("match"), r.get("char")) for r in upstream + kept if isinstance(r, dict)}
            # pron_guard checks a short film's lines, spoken by H3 itself, Ming or BreezyVoice (Breeze TTS 2 only makes
            # the reference voices): a rule seen only in another engine (Suno songs) is left out. The copies carry
            # "auto": false: upstream's apply_tts() swaps every auto rule with no engine filter, and although no film
            # stage calls it today, a later template that did would put Ming-only swaps (M.V., 蘇諾) into H3's input.
            ours = [dict(r, auto=False) for r in table
                    if (r["match"], r["char"]) not in taken and (r.get("upstream_match"), r["char"]) not in taken
                    and set(r.get("engines") or ["all"]) & FILM_ENGINES and not r.get("hint_only")]
    data["rules"] = upstream + ours + kept
    target = dst / PRON_RULES
    tmp = dst / f".{PRON_RULES}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, target)   # a pron_guard run reading it meanwhile sees the old file or the new one, never half


def voice_bin(home: Path) -> Path:
    """The templates run transcription and the battle script with PY_VOICE and find audio-separator next to it."""
    d = home / "film-mac" / "voice-bin"
    d.mkdir(parents=True, exist_ok=True)
    py = d / "python"
    py.write_text(f'#!/bin/sh\nexec "{home / "vcswap" / "venv" / "bin" / "python"}" "$@"\n', encoding="utf-8")
    py.chmod(0o755)
    target = home / "separator" / "venv" / "bin" / "audio-separator"
    # make_*.py look next to PY_VOICE; tools such as pick_song.py look next to the Python actually running them
    for sep in (d / "audio-separator", home / "vcswap" / "venv" / "bin" / "audio-separator"):
        if not sep.parent.is_dir():   # vcswap not installed yet: missing_for reports it before anything runs
            continue
        if sep.is_symlink():
            sep.unlink()
        if not sep.exists():
            sep.symlink_to(target)
    return d


def _link(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink():
        link.unlink()
    if not link.exists():
        link.symlink_to(target)


def ai_root(home: Path) -> Path:
    """Paths upstream builds from AI_ROOT: the separator models, tools/models for the battle's face detector, and
    BreezyVoice (breezyvoice_batch.py runs from AI_ROOT/BreezyVoice/code with model/ beside it and winstub/ on its path;
    the text-normalisation stub `tn` is this toolkit's, torchaudio is patched by film_mac_site)."""
    root = home / "film-mac" / "airoot"
    _link(root / "Voice" / "models" / "separator", home / "separator" / "models")
    (root / "tools" / "models").mkdir(parents=True, exist_ok=True)
    bv = home / "breezyvoice"
    if (bv / "code").exists():
        for name in ("code", "model", "venv"):
            _link(root / "BreezyVoice" / name, bv / name)
        _link(root / "BreezyVoice" / "winstub" / "tn", bv / "textstub" / "tn")
    return root


def edge_tts() -> str | None:
    """upstream's gen_voice.py --engine edge runs `edge-tts` from PATH (the BreezyVoice routes' Taiwanese answer key)."""
    extra = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools")) / "python-tools" / "bin"
    return shutil.which("edge-tts") or shutil.which("edge-tts", path=str(extra))


def breezyvoice_stages(kind: str, folder: Path) -> list[str]:
    """Stages that use upstream's BreezyVoice route here: a film whose lines (or film.json) say voice_mode "fixed",
    a battle run with DJ_TTS=breezyvoice. Both also send each of those lines to Microsoft Edge-TTS for the answer key."""
    cfg = json.loads((folder / KINDS[kind]["json"]).read_text(encoding="utf-8"))
    if kind == "film":
        mode = cfg.get("voice_mode", "h3_ref")
        fixed = any((s.get("line") or {}).get("voice_mode", mode) == "fixed" for s in cfg.get("shots", []) if s.get("line"))
        return ["voices"] if fixed else []
    return ["dj"] if os.environ.get("DJ_TTS") == "breezyvoice" else []


EDGE_NOTE = "已取得當次同意，台詞會送到微軟 Edge-TTS；營利作品不可用"


COMMERCIAL_WORDS = {"true", "yes", "y", "1", "commercial", "營利", "是", "商用"}


def commercial_value(value) -> bool:
    """A "commercial" value that marks a for-profit work: true, 1, or a word such as "Commercial", 「是」, 「營利」."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value == 1
    return isinstance(value, str) and value.strip().lower() in COMMERCIAL_WORDS


def is_commercial(folder: Path, kind: str | None) -> bool | None:
    """film.json / battle.json "commercial" marks a for-profit work (no BreezyVoice route: knowledge/聲音生成路由.md).
    None when the json cannot be read: the caller stops (fail-closed), it never guesses "not for profit"."""
    if not kind:
        return False
    try:
        cfg = json.loads((folder / KINDS[kind]["json"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(cfg, dict):
        return None
    return commercial_value(cfg.get("commercial"))


def edge_tts_consent_error(folder: Path, kind: str | None, what: str, allowed: bool) -> str | None:
    """The 2026-11-10 approval for the BreezyVoice routes (knowledge/聲音生成路由.md line 4): their lines go to Microsoft
    Edge-TTS for the answer key, so each film needs the user's consent this time (--allow-edge-tts), the user is told
    before BreezyVoice is used, and a for-profit work never takes it."""
    commercial = is_commercial(folder, kind)
    if commercial is None:
        return (f"{what}會把台詞送到微軟 Edge-TTS，但 {KINDS[kind]['json']} 讀不出來（不是合法的 JSON 物件），"
                "無法確認是不是營利作品；修好再跑")
    if commercial:
        return (f"{what}會把台詞送到微軟 Edge-TTS 做答案卷，但 {KINDS[kind]['json']} 標了 \"commercial\": true："
                "營利作品不走 BreezyVoice（有沒有 --allow-edge-tts 都一樣）。改用 Ming、本人同意的錄音，或回到上游預設路線")
    if not allowed:
        return (f"{what}會把台詞文字送到微軟 Edge-TTS 做台灣國語答案卷（文字會離開這台）。先告訴使用者要改用 BreezyVoice、"
                "台詞會送到 Edge-TTS，而且營利作品不能用；使用者這一片、這一次同意後才加 --allow-edge-tts 重跑")
    return None


EDGE_TOOLS = {"breezyvoice_pick.py", "make_narration.py", "make_breezyvoice.cmd"}   # call edge-tts for the answer key
PAID_TEMPLATE_TOOLS = {"kie_suno.py": "media-asset-kit 的 scripts/kie_suno.py（先估價、--yes 前查工具評估）",
                       "suno_replace.py": "media-asset-kit 的 scripts/kie_suno.py replace",
                       "img25.py": "film_mac.py run 的 --allow-img25（先報張數與費用）"}


def tool_sends_to_edge(script: str, rest: list[str]) -> bool:
    """Case-insensitive (macOS finds BreezyVoice_Pick.py too); gen_voice.py counts any --e… option argparse would take
    as --engine (--eng edge, --e=edge) whose value is edge."""
    name = Path(script).name.lower()
    if name in EDGE_TOOLS:
        return True
    if name == "gen_voice.py":
        for i, tok in enumerate(rest):
            if not tok.startswith("--e"):
                continue
            value = tok.split("=", 1)[1] if "=" in tok else (rest[i + 1] if i + 1 < len(rest) else "")
            if value.strip().lower() == "edge":
                return True
    return False


def tool_refusal(kind: str | None, names: set[str]) -> str | None:
    """STOP reason for a tool `tool` never runs (names compared lower-case: the file system ignores case)."""
    low = {n.lower() for n in names}
    if kind and KINDS[kind]["script"] in low:
        return f"{KINDS[kind]['script']} 用 film_mac.py run <資料夾> <階段…> 跑（人工關卡、BreezyVoice 同意與付費檢查都在 run 裡）"
    paid = next((n for n in PAID_TEMPLATE_TOOLS if n in low), None)
    if paid:
        return f"{paid} 會付費送出、又不先估價；改用 {PAID_TEMPLATE_TOOLS[paid]}"
    return None


def adopt_template_script(folder: Path, kind: str, name: str, up: Path) -> Path:
    """`tool` found a script only in upstream's template folder. A template script works on the out/ next to itself, so
    run from there it would read and write upstream's copy (the same risk `qa_script` refuses). `run` copies the
    template's scripts into the folder on every run; do the same here, but only for files the folder lacks (a copy
    already in the folder is never replaced), then run the folder's copy."""
    k = KINDS[kind]
    template = up / "pipeline" / k["template"]
    want = list(k["copy"] or [p.name for p in sorted(template.glob("*.py"))])
    if Path(name).name not in want:
        want.append(Path(name).name)
    copied = []
    for n in want:
        src, dst = template / n, folder / n
        if src.is_file() and not dst.exists():
            shutil.copyfile(src, dst)
            copied.append(n)
    print(f"[film_mac] {Path(name).name} 只在上游範本裡：範本程式會讀寫自己旁邊的 out/，不在上游副本跑；"
          f"先複製進片資料夾（{'、'.join(copied) or '沒有缺的'}，已有的不換；film_mac.py run 會換成上游目前的版本）", flush=True)
    return folder / Path(name).name


def image_credit(folder: Path) -> str | None:
    rec = folder / "out" / "codex" / "codex_frames.json"
    try:
        engines = {v.get("engine", "") for v in json.loads(rec.read_text(encoding="utf-8"))["images"].values()}
    except (OSError, ValueError, KeyError):
        return None
    names = [name for key, name in (("Codex", "OpenAI 圖像（Codex CLI）"), ("Gemini", "Google Gemini 圖像"),
                                    ("Qwen-Image-Edit", "Qwen-Image-Edit 2511"), ("Qwen-Image 2.1", "Qwen-Image 2.1"))
             if any(key in e for e in engines)]
    return "＋".join(names) or None


def credit_extras(folder: Path) -> tuple[list[str], bool]:
    """What else made the voices and pictures than the template's ending card says (upstream make_film.py: the credits
    follow what was really used): Ming lines, a real person's recording, vc_swap fixes; face_refine on some shots."""
    voice = []
    try:
        picks = json.loads((folder / "out" / "voice_picks.json").read_text(encoding="utf-8")).values()
    except (OSError, ValueError, AttributeError):
        picks = []
    sources = {str(p.get("source", "")).lower() for p in picks} | {"ming" for p in picks if "/ming/" in str(p.get("file", ""))}
    if "ming" in sources:
        voice.append("Ming-3.0-TTS")
    if sources & {"recorded", "record", "rec", "human", "person"}:
        voice.append("真人錄音")
    if any("vc_swap" in str(p.get("file", "")) or "vcswap" in str(p.get("file", "")) for p in picks) or \
            any((folder / "out").glob("**/*vc_swap*.json")):
        voice.append("vc_swap 換字")
    refined = any((folder / "out" / "h3").glob("*/facerefine"))
    return voice, refined


def mac_json(folder: Path, kind: str, upstream: Path) -> Path:
    """The json for this Mac: points at the upstream folder; a film's ending credits name what ran here."""
    k = KINDS[kind]
    cfg = json.loads((folder / k["json"]).read_text(encoding="utf-8"))
    cfg["repo_dir"] = str(upstream)
    e = cfg.get("ending") if kind == "film" else None
    if e:
        images = image_credit(folder)
        cloud = images and ("OpenAI" in images or "Gemini" in images)
        wide = any(str(s.get("upscale", "")) in ("wide", "dance") for s in cfg.get("shots", []))
        header = e.get("header", "本片使用的 AI 工具")
        if "本機" in header:   # upstream rewrites any 本機 header to "Google Colab" off Windows
            header = "本片使用的 AI 工具（" + ("影片與聲音在 Apple Silicon Mac 上生成" if cloud else "全部在 Apple Silicon Mac 上執行") + "）"
        e["header"] = header
        fixed = cfg.get("voice_mode") == "fixed" or any((s.get("line") or {}).get("voice_mode") == "fixed" for s in cfg.get("shots", []))
        voice_extra, refined = credit_extras(folder)
        for card in e.get("cards", []):
            for row in card:
                if images and row[0].startswith("Qwen-Image"):
                    row[0] = images
                row[0] = row[0].replace("RTX VSR", "Apple 超解析" + ("／FlashVSR+" if wide else ""))
                if not fixed:
                    row[0] = row[0].replace("BreezyVoice＋Breeze TTS 2", "Breeze TTS 2")
                more = [x for x in voice_extra if x not in row[0]]
                if more and "Breeze TTS 2" in row[0]:
                    row[0] += "＋" + "＋".join(more)
                if refined and row[0].startswith("MiniMax H3") and "FaceRefine" not in row[0]:
                    row[0] += "＋H3 FaceRefine"
    dst = folder / k["mac_json"]
    dst.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    return dst


def refresh_scripts(folder: Path, template: Path, names: list[str] | None) -> None:
    for src in ([template / n for n in names] if names else sorted(template.glob("*.py"))):
        dst = folder / src.name
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)
            print(f"[film_mac] {src.name} 換成上游目前的版本", flush=True)


def cmd_new(args, home: Path) -> int:
    k = KINDS["battle" if args.battle else "film"]
    template = home / "h3" / "upstream" / "pipeline" / k["template"]
    if not (template / k["script"]).exists():
        print("STOP：還沒有上游的 pipeline：media_kit.py install h3local（或重跑一次，它會補抓 pipeline）。")
        return 1
    folder = Path(args.folder).expanduser().resolve()
    if folder.exists() and any(folder.iterdir()):
        print(f"STOP：{folder} 已經有東西；換一個新資料夾。")
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    for src in template.iterdir():
        if src.is_file() and src.suffix in (".py", ".json", ".md"):
            shutil.copyfile(src, folder / src.name)
    print(f"[ok] {folder}\n改 {k['json']}，然後：python3 film_mac.py run \"{folder}\"")
    return 0


def cmd_check(args, home: Path) -> int:
    kind = "battle" if args.battle else "film"
    stages = KINDS[kind]["stages"]
    miss = missing_for(stages, kind, home)
    for s in stages:
        print(f"{s:9} " + ("缺 " + "、".join(miss[s]) if s in miss else "可以"))
    print("圖：Codex CLI、AntiGravity CLI 或本機 qwenimage／qwenedit 至少要有一個。")
    bv_stage = "dj" if kind == "battle" else "voices"
    bv_miss = missing_for([bv_stage], kind, home, [bv_stage]).get(bv_stage, []) + ([] if edge_tts() else ["edge-tts"])
    route = "DJ_TTS=breezyvoice" if kind == "battle" else "台詞 voice_mode \"fixed\""
    print(f"BreezyVoice 路線（{route}）：" + ("缺 " + "、".join(bv_miss) if bv_miss else "可以") +
          "；台詞會送到微軟 Edge-TTS 做答案卷，run 要加 --allow-edge-tts（每一片都要使用者當次同意，營利作品不可用）")
    f = fonts()
    noto = "Noto" in f["SUB_FONT_NAME"]
    print(f"字型：字幕 {f['SUB_FONT_NAME']}、片尾 {Path(f['FONT_KAI']).name}" +
          ("" if noto else "（沒有 Noto Sans TC，改用系統黑體；和作者的成片會不一樣，要一樣就先裝 Noto Sans TC）"))
    up = home / "h3" / "upstream"
    r = subprocess.run(["git", "-C", str(up), "log", "-1", "--format=%h %cd", "--date=short"], capture_output=True, text=True)
    print(f"上游副本（程式、子技能、docs）：{up}  {r.stdout.strip() or '還沒有：media_kit.py install h3local'}")
    if r.stdout and not (up / "agent" / "skills").is_dir():
        print("  這份副本沒有 agent/、docs/：重跑 media_kit.py install h3local 補抓（子技能與規則文件從這裡讀）")
    return 1 if miss else 0


def cmd_run(args, home: Path) -> int:
    folder = Path(args.folder).expanduser().resolve()
    kind = kind_of(folder)
    if not kind:
        print(f"STOP：{folder} 沒有 film.json 也沒有 battle.json；先 film_mac.py new <資料夾>（對決加 --battle）。")
        return 1
    k = KINDS[kind]
    up = home / "h3" / "upstream"
    template = up / "pipeline" / k["template"]
    if not (template / k["script"]).exists():
        print("STOP：還沒有上游的 pipeline：重跑 media_kit.py install h3local。")
        return 1
    bad = [s for s in (args.stages or []) if s not in k["stages"]]
    if bad:
        print(f"STOP：沒有這些階段：{' '.join(bad)}（可用：{' '.join(k['stages'])}）")
        return 2
    stages = [s for s in k["stages"] if s in args.stages] if args.stages else list(k["default"] or k["stages"])
    if kind == "battle" and not args.stages:
        cfg = json.loads((folder / k["json"]).read_text(encoding="utf-8"))
        if any(not (folder / r.get("song", f"song/{w}.mp3")).exists() for w, r in cfg["rappers"].items()):
            stages = ["songtext", "yue"] + stages
            print("[film_mac] 還沒有歌：先 songtext、yue（本機 YuE2，不能營利；挑出來的歌一定要人聽）", flush=True)
    if kind == "battle" and {"chars", "scenes", "frames"} & set(stages) and not args.allow_img25:
        cfg = json.loads((folder / k["json"]).read_text(encoding="utf-8"))
        if cfg.get("image_backend", "qwen") == "img25":
            print("STOP：battle.json 的 image_backend 是 img25（OpenAI 付費生圖，金鑰設在 OPENAI_KEY_FILE）。每張都是一次付費生圖，"
                  "Mac 上也沒實測過；先報張數與費用、使用者同意後加 --allow-img25，或改回 qwen（Mac 會改走 Codex，換引擎先問）。")
            return 1
    segs = qa.segments(kind, stages)
    todo = segs if args.through_gates else segs[:1]
    rest = [s for _, group in segs[len(todo):] for s in group]
    stages = [s for _, group in todo for s in group]
    if rest:
        print(f"[film_mac] 這次跑到人工關卡為止：{' '.join(stages)}（之後的 {' '.join(rest)} 等人看過再跑；"
              "使用者說這次直接做到好才加 --through-gates）", flush=True)
    elif args.through_gates and len(segs) > 1:
        print("[film_mac] --through-gates：使用者同意這次不停在人工關卡；每個關卡的自審照跑，有要修的就停", flush=True)
    bv = [s for s in breezyvoice_stages(kind, folder) if s in stages]
    if bv:
        why = edge_tts_consent_error(folder, kind, f"{'、'.join(bv)} 走上游的 BreezyVoice 路線，", args.allow_edge_tts)
        if why:
            print(f"STOP：{why}。")
            return 1
        print(f"[film_mac] {EDGE_NOTE}（--allow-edge-tts）", flush=True)
    miss = missing_for(stages, kind, home, bv)
    if miss:
        for s, lack in miss.items():
            print(f"STOP：{s} 要先裝 {'、'.join(lack)}（media_kit.py install {' '.join(lack)}；大元件先不加 --yes 看下載量）")
        return 1
    if bv:
        if not edge_tts():
            print("STOP：BreezyVoice 路線要 edge-tts 做台灣國語答案卷（裝 Item 34 的 python-tools，或 uv tool install edge-tts）。")
            return 1
        print(f"[film_mac] {'、'.join(bv)} 走上游的 BreezyVoice 路線：每句先送到微軟 Edge-TTS 做答案卷（文字會離開這台），"
              "BreezyVoice 在這台 CPU 上每句念 8 個候選；挑選的腔調比對用 MMS_FA（不能營利）", flush=True)
    refresh_scripts(folder, template, k["copy"])
    why = voice_reply_error(folder, kind, stages)   # after refresh: the check hashes the make_film.py refresh may replace
    if why:
        print(f"STOP：{why}")
        return 1
    cloud_warning(folder)
    if not args.h3_size and {"h3", "cut"} & set(stages) and not args.allow_preview_clips:
        small = preview_clips(folder)
        if small:
            print("STOP：這些鏡的 clip.mp4 是試拍尺寸（--h3-size 拍的），上游會沿用它們、剪接時再放大：" + "、".join(small) +
                  "\n正式成片前先把它們移到垃圾桶重拍；確定要沿用就加 --allow-preview-clips。")
            return 1
    cfg_path = mac_json(folder, kind, up)
    root = home / "h3"
    server = None
    if k["comfy"] & set(stages) and not h3_local.server_up():
        server = h3_local.start_server(root)   # started before PYTHONPATH changes: ComfyUI gets none of the patches
    env = build_env(home, up, cfg_path, args.engines, args.h3_size, edge=bool(bv))
    py = env["PY_H3"] if k["python"] == "h3" else env["PY_VOICE"]
    try:
        for gate, group in todo:
            if kind == "film":
                imgs = [s for s in group if s in ("chars", "masters", "frames")]
                if imgs:
                    print(f"[film_mac] 定妝照、場景、首幀：{FRAMES.name}（{args.engines}）", flush=True)
                    code = subprocess.call([sys.executable, str(FRAMES), str(folder), "--stages", *imgs, "--engines", args.engines])
                    if code == 3:
                        print("ASK：codex_frames 停在要換生圖引擎的地方；照上面那行問使用者，同意後加 --engines 接著跑。")
                        return code
                    if code:
                        print("STOP：codex_frames 沒把圖畫齊；看上面的訊息。")
                        return code
            ver = ["--ver", str(args.ver)] if kind == "battle" and args.ver is not None else []
            parts = [group]
            if kind == "battle" and "specs" in group and "h3" in group:   # lint the new specs before hours of H3
                at = group.index("h3")
                parts = [group[:at], group[at:]]
            for i, part in enumerate(parts):
                print(f"[film_mac] {k['script']} {' '.join(part)}（上游程式原封不動；{cfg_path.name}）", flush=True)
                code = subprocess.call([py, str(folder / k["script"]), *part, k["flag"], cfg_path.name, *ver], cwd=folder, env=env)
                if code:
                    return code
                if len(parts) > 1 and i == 0:
                    errors = prelint_specs(folder, {k_: v for k_, v in env.items() if k_ != "FILM_MAC_H3_SIZE"})
                    if errors:
                        print("STOP：H3 提示詞有上游 h3_shot.py 會拒拍的錯誤（照 out/review/qa/h3_prelint.txt 改 battle.json，再跑 specs h3）：\n  "
                              + "\n  ".join(errors[:20]), flush=True)
                        return 5
            kept = None
            if gate == "cut" and "cut" in group:
                kept = keep_version(folder, kind, 1 if args.ver is None else args.ver)
            if qa_due(gate, group, kind):
                found = qa.run_gate(folder, kind, gate, env, lambda name: find_script(folder, kind, name, env, up))
                blur = next((x for x in found if x.name == "blurcheck" and x.verdict == "fix" and x.items), None)
                if gate == "h3" and kind == "film" and blur:
                    # the user's rule (2026-12-02): the blur check is part of every film, and a 4-step shot that fails
                    # it is re-shot at 14 steps without asking; then upstream's h3 stage re-harvests lines and sheets
                    code = blur_retake(folder, kind, blur.items, env, up, root)
                    if code:
                        return code
                    print(f"[film_mac] {k['script']} h3（14 步重拍後重抓台詞與抽格；每一鏡都有片，不會再拍）", flush=True)
                    code = subprocess.call([py, str(folder / k["script"]), "h3", k["flag"], cfg_path.name], cwd=folder, env=env)
                    if code:
                        return code
                    found = qa.run_gate(folder, kind, gate, env, lambda name: find_script(folder, kind, name, env, up))
                qa.print_summary(folder, gate, found)
                fix = [x.name for x in found if x.verdict == "fix"]
                if fix:
                    print(f"STOP：自審有上游規定要修到 0 的項目（{'、'.join(fix)}）；照 out/review/qa/{gate}.md 修好，"
                          f"重跑 film_mac.py qa <片資料夾> {gate} 確認，再往下。", flush=True)
                    return 5
                if args.through_gates and any(x.verdict == "look" for x in found):
                    print(f"[film_mac] {gate} 有要人看的項目（out/review/qa/{gate}.md）：--through-gates 先往下做，交片前一定要看完", flush=True)
            if kept:
                keep_version(folder, kind, 1 if args.ver is None else args.ver, qa_only=True, dst=kept)
            if args.through_gates and gate != todo[-1][0]:
                print(f"[film_mac] 略過人工關卡（使用者同意）：{qa.human_note(kind, gate)}", flush=True)
    finally:
        if server and not args.keep_server:
            server.terminate()
    last_gate, last_group = todo[-1]
    if rest or gate_reached(kind, last_gate, last_group):
        nxt = (f"看完、修完再接著跑：python3 film_mac.py run {shlex.quote(str(folder))} {' '.join(rest)}{run_options(args)}"
               if rest else "這是最後一關：人看完整成片、寫進 out/review/acceptance.md 才算交片")
        print(f"GATE：{qa.human_note(kind, last_gate)}。{nxt}", flush=True)
    if not rest and "cut" in stages:
        done = sorted((folder / "out" / "cut").glob("*.mp4"))
        if done:
            print(f"[film_mac] 成片在 {folder / 'out' / 'cut'}；自審結果在 out/review/ 與 out/review/qa/，最後一定要人看完整成片。")
    return 0


TAKE_FILES = ("clip.mp4", "clip_before_stutter_fix.mp4", "clip_stutter_fixed.json", "clip_savevideo.mp4",
              "meta.json", "workflow_api.json", "prompt.txt", "h3_lint.txt")


def set_take_aside(shot: Path) -> int:
    """Rename a shot's current take to *_take<N> (clip.mp4 -> clip_take<N>.mp4, meta.json -> meta_take<N>.json, spec
    copied to spec_take<N>.json) so a new take can be shot in its place; nothing is deleted. Returns N."""
    used = [int(m.group(1)) for f in shot.glob("clip_take*") for m in [re.match(r"clip_take(\d+)", f.name)] if m]
    n = 1 + max(used or [0])
    for name in TAKE_FILES:
        src = shot / name
        if src.exists():
            stem, _, ext = name.partition(".")
            src.rename(shot / (f"clip_take{n}{stem[4:]}.{ext}" if stem.startswith("clip") else f"{stem}_take{n}.{ext}"))
    if (shot / "spec.json").exists():
        shutil.copyfile(shot / "spec.json", shot / f"spec_take{n}.json")
    return n


def blur_retake(folder: Path, kind: str, ids: list[str], env: dict, up: Path, root: Path) -> int:
    """Re-shoot film shots that failed the blur check at 14 steps (draft off), through upstream's h3_shot.py.

    Upstream's film template always writes "draft": true (the DMAD 4-step LoRA) and has no per-shot override, so the
    spec is edited and h3_shot.py runs the shot directly; the template stays untouched. The old take is kept as
    clip_take<N>. Measured on this Mac (2026-12-02): about 18-19 minutes per second of clip at 14 steps."""
    script = find_script(folder, kind, "h3_shot.py", env, up)
    if script is None:
        print("STOP：找不到 h3_shot.py，沒辦法自動改 14 步重拍；重跑 media_kit.py install h3local。", flush=True)
        return 1
    server = None
    if not h3_local.server_up():
        server = h3_local.start_server(root)
    try:
        for sid in ids:
            shot = folder / "out" / "h3" / sid
            spec_path = shot / "spec.json"
            try:
                spec = json.loads(spec_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                print(f"STOP：{sid} 沒有可讀的 spec.json，沒辦法自動改 14 步重拍。", flush=True)
                return 5
            n = set_take_aside(shot)
            spec.update(draft=False, steps=14)
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
            minutes = round(float(spec.get("duration", 5)) * 18.5)
            print(f"[film_mac] {sid} 模糊檢查沒過：自動改 14 步重拍（舊版留成 clip_take{n}；這台約 {minutes} 分鐘）", flush=True)
            code = subprocess.call([env["PY_H3"], str(script), str(spec_path), "--out", str(shot)], cwd=folder, env=env)
            if code or not (shot / "clip.mp4").exists():
                print(f"STOP：{sid} 的 14 步重拍沒成功（回傳 {code}）；舊版在 clip_take{n}.mp4，看 {shot}。", flush=True)
                return 5
    finally:
        if server:
            server.terminate()
    return 0


def qa_due(gate: str, group: list[str], kind: str = "battle") -> bool:
    """Run a gate's self-checks only when this group made what they look at (the character gate is a person's choice).
    A film's cut gate judges review.py's reports, so it waits for `review`; a battle's judges the cut itself."""
    needs = {"songs": ("songtext", "yue"), "audio": ("audio",), "voices": ("voices",), "frames": ("frames",),
             "h3": ("h3",), "cut": ("review",) if kind == "film" else ("cut",)}.get(gate, ())
    return any(s in group for s in needs)


def gate_reached(kind: str, gate: str, group: list[str]) -> bool:
    """Whether this run made what a person looks at in that gate (specs alone has not reached the H3 gate)."""
    made = {"songs": ("songtext", "yue"), "audio": ("songs", "dj", "audio"), "voices": ("voices",), "chars": ("chars", "scenes"),
            "frames": ("chars", "masters", "frames") if kind == "film" else ("frames",), "h3": ("h3",),
            "cut": ("cut", "review")}.get(gate, ())
    return any(s in group for s in made)


def run_options(args) -> str:
    """The options of this run that the next segment needs too."""
    out = []
    if getattr(args, "engines", "codex") != "codex":
        out += ["--engines", args.engines]
    if getattr(args, "h3_size", None):
        out += ["--h3-size", args.h3_size]
    if getattr(args, "ver", None) is not None:
        out += ["--ver", str(args.ver)]
    for flag in ("allow_img25", "allow_preview_clips", "keep_server"):
        if getattr(args, flag, False):
            out.append("--" + flag.replace("_", "-"))
    return "".join(" " + shlex.quote(x) for x in out)


def voice_reply_error(folder: Path, kind: str, stages: list[str]) -> str | None:
    """A film whose lines came from voice-reply (local-ai-short-film's film_voice_reply.py, out/voice/vr/manifest.json):
    upstream's `voices` would speak them again with BreezyVoice and overwrite out/voice_picks.json, and the later
    stages need a passing `film_voice_reply.py check` (the same two guards `colab film` has)."""
    if kind != "film" or not (folder / "out" / "voice" / "vr" / "manifest.json").is_file():
        return None
    if "voices" in stages:
        return ("這支片的台詞是 voice-reply 產生的；voices 會改用 BreezyVoice 重念並蓋掉 out/voice_picks.json。"
                "stage 要明列且不含 voices，例如 h3，或 amb edl music ending cut review")
    if not {"h3", "amb", "edl", "music", "cut", "review"} & set(stages):
        return None
    sys.path.insert(0, str(FRAMES.parent))
    try:
        from film_voice_reply import checked_report_error
    finally:
        sys.path.remove(str(FRAMES.parent))
    return checked_report_error(folder)


def prelint_specs(folder: Path, env: dict) -> list[str]:
    """Run upstream's h3_shot.py --dry-run on every battle spec (lint only; nothing is posted to ComfyUI) and keep its
    WARN / ERROR lines in out/review/qa/h3_prelint.txt; ERROR lines are what h3_shot would refuse to shoot."""
    qa_dir = folder / "out" / "review" / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    lines, errors = [], []
    tool = Path(env["AI_TOOLS"]) / "h3_shot.py"
    only = (env.get("ONLY") or "").replace(",", " ").split()
    for spec in sorted((folder / "out" / "h3").glob("*/spec.json")):
        sid, clip = spec.parent.name, spec.with_name("clip.mp4")
        if (only and sid not in only) or (clip.exists() and spec.stat().st_mtime <= clip.stat().st_mtime + 1):
            continue   # upstream skips a shot whose clip is current; only what h3 is about to shoot is linted
        scratch = qa_dir / "prelint" / sid
        scratch.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([env["PY_H3"], str(tool), str(spec), "--out", str(scratch), "--dry-run"], cwd=folder, env=env,
                           capture_output=True, text=True)
        text = r.stdout + r.stderr
        found = [l for l in text.splitlines() if l.startswith(("WARN", "ERROR"))]
        lines += [f"{sid} {l}" for l in found]
        errors += [f"{sid}：{l[6:].strip()[:160]}" for l in found if l.startswith("ERROR")]
        if r.returncode and not any(l.startswith("ERROR") for l in found):   # crashed before it could lint
            tail = " ".join(text.strip().splitlines()[-2:])[-160:]
            lines.append(f"{sid} ERROR h3_shot.py --dry-run 沒跑完（回傳 {r.returncode}）：{tail}")
            errors.append(f"{sid}：h3_shot.py --dry-run 沒跑完（回傳 {r.returncode}）：{tail}")
    (qa_dir / "h3_prelint.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if lines:
        print(f"[film_mac] H3 提示詞檢查：{len(lines)} 條警告／錯誤寫在 out/review/qa/h3_prelint.txt", flush=True)
    return errors


def _same(a: Path, b: Path) -> bool:
    """copy2 keeps size and mtime, so an unchanged cut matches the copy taken of it."""
    sa, sb = a.stat(), b.stat()
    return sa.st_size == sb.st_size and int(sa.st_mtime) == int(sb.st_mtime)


def keep_version(folder: Path, kind: str, ver: int, qa_only: bool = False, dst: Path | None = None) -> Path | None:
    """Upstream keeps every version (battles: --ver in the file names; the short-film example kept v0, v1, v2 by hand).
    Copy this cut into out/versions/v<N>/ and, after the self-review, its reports. A folder that already holds a
    different cut is never overwritten: a re-cut under the same number goes to v<N>-2, v<N>-3, …"""
    if qa_only:
        src = folder / "out" / "review" / "qa"
        if dst and src.is_dir():
            shutil.copytree(src, dst / "qa", dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.wav", "prelint", "pron", "voice_diff_films", "*.lock"))
        return dst
    cut = folder / "out" / "cut"
    if kind == "film":
        names = ["film_1080p.mp4", "film_720p_phone.mp4"]
    else:   # upstream's half-made files (*_f.mp4, *.lock) are not a version
        names = [p.name for p in cut.glob(f"*_v{ver}_*.mp4") if not p.stem.endswith("_f") and ".lock" not in p.name]
    names = [n for n in names if (cut / n).exists()]
    if not names:
        return None
    root = folder / "out" / "versions"
    for k in range(1, 1000):
        dst = root / (f"v{ver}" if k == 1 else f"v{ver}-{k}")
        held = [n for n in names if (dst / n).exists()]
        if not held or all(_same(cut / n, dst / n) for n in held):
            break
    dst.mkdir(parents=True, exist_ok=True)
    if dst.name != f"v{ver}":
        print(f"[film_mac] out/versions/v{ver} 已經有另一版成片，這一版留在 out/versions/{dst.name}（不覆蓋舊的）", flush=True)
    for n in names:
        if not (dst / n).exists() or not _same(cut / n, dst / n):
            shutil.copy2(cut / n, dst / n)
    return dst


def qa_script(folder: Path, kind: str, name: str, env: dict, up: Path) -> Path | None:
    """find_script for `qa`, minus upstream's template folder: a template tool (finger_sheet.py, poly_check.py ...)
    works on the out/ next to itself, so run from there it would review, and write into, upstream's copy instead of
    this film. `run` copies the template's scripts into the folder first; `qa` must not change the folder, so a
    missing one is reported as not run (the gate then says it must be fixed)."""
    path = find_script(folder, kind, name, env, up)
    template = (up / "pipeline" / KINDS[kind]["template"]).resolve()
    if path and path.resolve().parent == template:
        print(f"[film_mac] 片資料夾沒有範本程式 {name}：上游範本裡那份會審上游資料夾的 out/，不拿來跑"
              f"（先 film_mac.py run <片> 的任一階段，會把範本程式複製進來）", flush=True)
        return None
    return path


def find_script(folder: Path, kind: str | None, name: str, env: dict, up: Path) -> Path | None:
    """A script by name: a path, this toolkit's stand-in (film_mac_tools/, e.g. the battle's resing_lines.py), the film
    folder (the battle's own tools), this Mac's tools folder, upstream's template."""
    given = Path(name).expanduser()
    mine = HERE / "film_mac_tools" / given.name
    cands = [given if given.parent != Path(".") else Path("/nonexistent"), mine, folder / name, Path(env["AI_TOOLS"]) / name] + \
        ([up / "pipeline" / KINDS[kind]["template"] / name] if kind else []) + [HERE / given.name]
    # not resolved: a tool reached through the overlay folder reads files next to its link (pron_guard's merged rules)
    return next((Path(os.path.abspath(c)) for c in cands if c.is_file()), None)


def cmd_qa(args, home: Path) -> int:
    """Run upstream's self-checks for one gate again (after a fix, or on a film made before film_mac ran them)."""
    folder = Path(args.folder).expanduser().resolve()
    kind = kind_of(folder)
    if not kind:
        print(f"STOP：{folder} 沒有 film.json 也沒有 battle.json。")
        return 1
    gates = [g for g, _, _ in qa.GATES[kind] if g != "chars"]   # the character gate is a person's choice, no tools
    if args.gate not in gates:
        print(f"STOP：{kind} 的關卡只有 {'、'.join(gates)}。")
        return 2
    up = home / "h3" / "upstream"
    env = build_env(home, up, mac_json(folder, kind, up), "codex", None, edge=False)
    found = qa.run_gate(folder, kind, args.gate, env, lambda name: qa_script(folder, kind, name, env, up),
                        fix_stutter=not args.check_only)
    qa.print_summary(folder, args.gate, found)
    return 5 if any(x.verdict == "fix" for x in found) else 0


EDGE_SHIM = """#!/bin/sh
echo "STOP：film_mac 這次沒有 --allow-edge-tts（使用者當次同意），不把文字送到微軟 Edge-TTS。" >&2
exit 3
"""


def edge_path_dir(home: Path, edge: bool) -> Path:
    """The folder put first on PATH. With consent: a link to the real edge-tts. Without: an edge-tts that only stops,
    so a copy already on the user's PATH (python-tools/bin) is never reached; the Python side (`python -m edge_tts`,
    `import edge_tts`, which breezyvoice_pick.py uses) is refused by film_mac_site while FILM_MAC_ALLOW_EDGE_TTS is
    not 1. Two folders, so a run with consent and one without never change each other's."""
    if edge:
        d = home / "film-mac" / "path"
        if edge_tts():
            link = d / "edge-tts"
            if link.exists() and not link.is_symlink():
                link.unlink()
            _link(link, Path(edge_tts()))
        return d
    d = home / "film-mac" / "path-noedge"
    d.mkdir(parents=True, exist_ok=True)
    shim = d / "edge-tts"
    if not shim.is_file() or shim.is_symlink() or shim.read_text(encoding="utf-8") != EDGE_SHIM:
        shim.unlink(missing_ok=True)
        shim.write_text(EDGE_SHIM, encoding="utf-8")
    shim.chmod(0o755)
    return d


def build_env(home: Path, up: Path, cfg_path: Path, engines: str, h3_size: str | None, edge: bool) -> dict:
    """The environment upstream's scripts and tools get here (same for `run` and `tool`)."""
    root = home / "h3"
    vb = voice_bin(home)
    path_dir = edge_path_dir(home, edge)   # only edge-tts: voice-bin holds a "python" that must not shadow others
    env = {**os.environ, **fonts(), "PATH": os.pathsep.join([str(path_dir), os.environ.get("PATH", "")]),
           "AI_TOOLS": str(overlay_tools(home, up / "tools")), "FILM_MAC_UPSTREAM_TOOLS": str(up / "tools"),
           "PY_H3": str(root / "venv" / "bin" / "python"), "PY_VOICE": str(vb / "python"),
           "PY_BREEZE": sys.executable, "PY_BREEZYVOICE": str(home / "breezyvoice" / "venv" / "bin" / "python"),
           "AI_ROOT": str(ai_root(home)), "COMFY_HOST": f"http://127.0.0.1:{h3_local.PORT}", "COMFY_DIR": str(root / "ComfyUI"),
           "H3_BACKEND": "local", "UPSCALE": "rtxvsr", "H3_UNET": h3_upstream.GGUF_UNET["ref2va"], "H3_CLIP": h3_upstream.GGUF_CLIP,
           "H3_ATTENTION": "pytorch", "PYTORCH_ENABLE_MPS_FALLBACK": "1", "PYTHONUTF8": "1", "FILM_MAC_ENGINES": engines,
           "PYTHONPATH": os.pathsep.join([str(HERE / "film_mac_site")] + ([os.environ["PYTHONPATH"]] if os.environ.get("PYTHONPATH") else [])),
           "MEDIA_KIT_FILM_MAC": "1", "MEDIA_KIT_SCRIPTS": str(HERE), "MEDIA_KIT_HOME": str(home), "FILM_MAC_FILM": str(cfg_path),
           "FILM_MAC_ALLOW_EDGE_TTS": "1" if edge else "0"}
    if h3_size:
        env["FILM_MAC_H3_SIZE"] = h3_size
    return env


FULL_SIZE = (1344, 768)   # upstream's H3 size for films and battles (docs/02, rap-battle video-spec)


def preview_clips(folder: Path) -> list[str]:
    """Shots whose clip.mp4 is smaller than upstream's size: preview takes made with --h3-size. Upstream skips shots
    that already have a clip and upscales whatever is there at `cut`, so a preview take would end up in the film."""
    small = []
    for clip in sorted((folder / "out" / "h3").glob("*/clip.mp4")):
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(clip)], capture_output=True, text=True)
        try:
            w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
        except ValueError:
            continue
        if w < FULL_SIZE[0] or h < FULL_SIZE[1]:
            small.append(clip.parent.name)
    return small


def cloud_warning(folder: Path) -> None:
    """Upstream: push_end renames files mid-shot, and a sync client moving them can leave a shot in an unknown state;
    never run two jobs on one folder. Folders under a sync root get a warning, not a stop."""
    s = str(folder)
    if any(k in s for k in ("/Library/CloudStorage/", "/Mobile Documents/", "/Dropbox/", "/OneDrive")):
        print("[film_mac] 注意：片資料夾在雲端同步的位置。上游的 push_end 會在拍攝中改檔名，同步軟體剛好搬檔時可能判斷不出狀態；"
              "建議放在沒有同步的資料夾（例如 ~/films），同一個資料夾也不要同時跑兩件工作。", flush=True)


SONG_TOOLS = {"ace_song.py", "yue_song.py", "pick_song.py"}   # need no film.json / battle.json: a single song's folder


def cmd_tool(args, home: Path) -> int:
    """Run one upstream tool (or the template's own helper script, or any script path) with the environment `run` uses,
    e.g. framecheck.py, clipcheck.py, flashcheck.py, stutter.py, blurcheck.py, split_frame_check.py, pron_guard.py,
    assemble_read.py; a battle's lyric_audit.py, poly_check.py, gap_check.py, dj_align.py, dj_pause.py, voice_diff.py;
    or rap-battle's dj_redo.py."""
    folder = Path(args.folder).expanduser().resolve()
    kind = kind_of(folder)
    song_only = not kind and Path(args.script).name in SONG_TOOLS
    if not kind and not song_only:
        print(f"STOP：{folder} 沒有 film.json 也沒有 battle.json（單首歌資料夾只能跑 {'、'.join(sorted(SONG_TOOLS))}）。")
        return 1
    if song_only:
        folder.mkdir(parents=True, exist_ok=True)
    misplaced = [a for a in args.rest if a in ("--py", "--comfy", "--allow-edge-tts")]
    if misplaced:
        print(f"STOP：{'、'.join(misplaced)} 是 film_mac 的選項，要寫在資料夾前面："
              f"film_mac.py tool {' '.join(misplaced)} … <資料夾> <腳本> …（寫在腳本後面會原樣傳給工具）。")
        return 2
    name = args.script
    why = tool_refusal(kind, {Path(name).name})
    if why:
        print(f"STOP：{why}。")
        return 2
    up = home / "h3" / "upstream"
    cfg_path = mac_json(folder, kind, up) if kind else Path("")
    env = build_env(home, up, cfg_path, args.engines, None, edge=False)
    script = find_script(folder, kind, name, env, up)
    if not script:
        print(f"STOP：找不到 {name}（找過：片資料夾、上游 tools{('、上游範本 ' + KINDS[kind]['template']) if kind else ''}）。")
        return 1
    names = {Path(name).name, script.name, script.resolve().name}   # a link or another spelling of the same file
    why = tool_refusal(kind, names)
    if why:
        print(f"STOP：{why}。")
        return 2
    if any(tool_sends_to_edge(n, args.rest) for n in names):
        why = edge_tts_consent_error(folder, kind, f"{script.name} ", args.allow_edge_tts)
        if why:
            print(f"STOP：{why}。")
            return 1
        print(f"[film_mac] {EDGE_NOTE}（--allow-edge-tts）", flush=True)
        env = build_env(home, up, cfg_path, args.engines, None, edge=True)
    if kind and script.resolve().parent == (up / "pipeline" / KINDS[kind]["template"]).resolve():
        script = adopt_template_script(folder, kind, name, up)
    py = env["PY_H3"] if args.py == "h3" else env["PY_VOICE"]
    server = None
    if args.comfy and not h3_local.server_up():
        server = h3_local.start_server(home / "h3")
    whose = ("film_mac 的替身，命令列照上游" if script.parent == HERE / "film_mac_tools" else
             "media-asset-kit 自己的工具" if script.parent == HERE else "上游工具原封不動")
    print(f"[film_mac] {script.name} {' '.join(args.rest)}（{args.py} 環境；{whose}）", flush=True)
    try:
        return subprocess.call([py, str(script), *args.rest], cwd=folder, env=env)
    finally:
        if server:
            server.terminate()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", type=Path, default=default_home())
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new"); p.add_argument("folder"); p.add_argument("--battle", action="store_true")
    p = sub.add_parser("check"); p.add_argument("--battle", action="store_true")
    p = sub.add_parser("run"); p.add_argument("folder"); p.add_argument("stages", nargs="*")
    p.add_argument("--engines", default="codex"); p.add_argument("--h3-size")
    p.add_argument("--keep-server", action="store_true")
    p.add_argument("--allow-preview-clips", action="store_true", help="keep clips shot at --h3-size in a full-size run")
    p.add_argument("--through-gates", action="store_true",
                   help="run past upstream's human gates (only when the user said so for this run); self-checks still stop it")
    p.add_argument("--ver", type=int, help="version number (battles: upstream's --ver; films: a copy in out/versions/v<N>/)")
    p.add_argument("--allow-img25", action="store_true", help="a battle with image_backend img25, after the user agreed to the cost")
    p.add_argument("--allow-edge-tts", action="store_true",
                   help="a BreezyVoice route sends its lines to Microsoft Edge-TTS: only after the user agreed for this film, this time")
    p = sub.add_parser("qa", help="run upstream's self-checks for one gate again")
    p.add_argument("folder"); p.add_argument("gate", help="film: voices, frames, h3, cut; battle: songs, audio, frames, h3, cut")
    p.add_argument("--check-only", action="store_true", help="do not mend STUTTER clips (leave a finished film as it is)")
    p = sub.add_parser("tool", help="run one upstream tool with this Mac's environment")
    p.add_argument("folder"); p.add_argument("script")
    p.add_argument("--py", choices=["voice", "h3"], default="voice", help="interpreter: voice (default) or the H3 venv")
    p.add_argument("--comfy", action="store_true", help="start ComfyUI first (tools that post graphs)")
    p.add_argument("--engines", default="codex")
    p.add_argument("--allow-edge-tts", action="store_true",
                   help="tools that send lines to Microsoft Edge-TTS (breezyvoice_pick, make_narration, gen_voice --engine edge)")
    p.add_argument("rest", nargs=argparse.REMAINDER, help="arguments for the tool (put them after the script name)")
    args = ap.parse_args()
    if args.cmd != "check" and sys.platform != "darwin":
        print("film_mac.py 只給 Apple Silicon Mac；其他電腦照 local-ai-short-film 跑上游 make_film.py／make_battle.py 或 colab film。")
        return 1
    return {"new": cmd_new, "check": cmd_check, "run": cmd_run, "tool": cmd_tool, "qa": cmd_qa}[args.cmd](args, args.home)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_PY_CF453F82F8

# media-asset-kit/scripts/film_mac_qa.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_qa.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_qa.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_QA_PY_9B0C3C3F20'
"""Upstream's human gates and self-review for film_mac.py (media-asset-kit).

Upstream makes a film in groups of stages and stops after each group for a person to look (template READMEs:
人工關卡 1–3; docs/02's "listen to the reference voices once" step; rap-battle SKILL's seven stages, each waiting for
"通過", skipped only when the user says to do it all, the self-checks still run). Before a person looks, the agent runs
upstream's checks (docs/04_自審清單.md, rap-battle references/review-checklist.md and video-spec.md, the battle
template's tool table). make_film.py / make_battle.py run only part of them themselves (contact sheets, self-cut
detection, review.py, the audio checks, the DJ tail check) and print warnings without stopping; the rest are tools
upstream runs by hand. This module runs them at the right gate, with upstream's tools as they are, judges what
upstream's own scripts only print, and writes one report per gate: out/review/qa/<gate>.md, plus each tool's output.

Verdicts:
  fix    upstream says this must be zero before delivery (a missing take, a flash, STUTTER after the fix, SHAKE,
         BLUR, a broken vocal splice, black or frozen frames, loudness off, lines cut or overlapping, silence after
         the last line, a phone version over 30 MB) or a tool did not run; film_mac.py stops even with --through-gates
  look   a person (or the agent, by eye) has to look; listed with the file to open
  ok     nothing found
STUTTER (one frame in four held) is mended the way upstream says, with stutter.py fix; the original is kept as
clip_before_stutter_fix.mp4 next to the clip, and the clip is checked again.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Upstream's groups of stages, each ending at a human review (same groups as local_film_setup.py's Colab check).
GATES = {
    "film": [
        ("frames", ["chars", "masters", "frames"],
         "人工關卡 1：看 out/first/_sheet.jpg（臉與服裝一致、沒有多手多腳、背景沒有字、窗戶方向對），"
         "並逐條對上游副本 agent/skills/shanshiba-drama/references/checklists.md 的〈角色〉〈構圖〉"),
        ("voices", ["voices"],
         "參考音關卡：聽每個角色的 out/voice/ref_<角色>.wav（性別、年齡、台灣腔、兩岸念法不同的詞），定案後不換"),
        ("h3", ["h3"],
         "人工關卡 2：看 out/review/clips_<鏡>.jpg（換臉、多出人、鏡頭漂移、手糊）與台詞聽寫"),
        ("cut", ["amb", "edl", "music", "ending", "cut", "review"],
         "人工關卡 3：Agent 先照上游副本 docs/04 的常退件清單與 shanshiba-drama 的 checklists.md"
         "（含〈交片前畫面與聲音細節〉）逐條審完、修完，送 codex-review，寫 out/review/qa/issues.md，"
         "再請人看完整的 out/cut/film_1080p.mp4；之後做上架包"),
    ],
    "battle": [
        ("songs", ["songtext", "yue"],
         "選歌：out/yue/ 的候選要人聽，定案的歌放成 song/A.mp3、song/B.mp3（上游階段 4：使用者聽過說可以）"),
        ("audio", ["songs", "dj", "audio"],
         "聽 DJ 口白（out/voice/）與混音（out/audio/mix.wav），下面的聽寫、讀音與音量稽核逐條交代"),
        ("chars", ["chars", "scenes"],
         "定妝關卡：看 out/chars/ 三人定妝照與 out/scenes/arena.png，使用者選定才畫首幀（上游階段 5）"),
        ("frames", ["frames"],
         "人工關卡 1：看 out/first/_sheet.jpg（沒有字和旗子、首幀逐張看、手指數到 5 根）"),
        ("h3", ["specs", "h3"],
         "人工關卡 2：看 out/review/clips_*.jpg（換臉、多出人、旗子、自己切鏡、手糊、嘴型）"),
        ("cut", ["cut", "review", "srt"],
         "人工關卡 3：Agent 先照 rap-battle 的 review-checklist.md 一張張看 out/review/fc_v<N>/sheet_*.jpg、"
         "送 codex-review、寫 out/review/qa/issues.md，再請人看完整成片"),
    ],
}
# A leading `audio` only re-mixes, so it may run with the next group (as the Colab check allows).
AUDIO_JOINS = {"h3", "cut"}
PHONE_LIMIT_MB = 30          # rap-battle review-checklist G and docs/03: 手機版 ≤ 30 MB
SHORT_LINE_S = 0.3           # rap-battle songs.md: an alignment that squeezes a line to ~0.1 s
FLASH_JUMP = 3.0             # flashcheck's own size for a whole-frame flash (its clip mode: a jump of 3 or more)
HALLUCINATIONS = ("訂閱", "點贊", "劇場", "明鏡", "字幕")   # Whisper's music-only phantom strings


def gate_of(kind: str, stage: str) -> str:
    return next(name for name, stages, _ in GATES[kind] if stage in stages)


def segments(kind: str, stages: list[str]) -> list[tuple[str, list[str]]]:
    """Split the stages (already in upstream order) at upstream's human gates: [(gate, stages), ...]."""
    out: list[tuple[str, list[str]]] = []
    for s in stages:
        g = gate_of(kind, s)
        if out and out[-1][0] == g:
            out[-1][1].append(s)
        else:
            out.append((g, [s]))
    if kind == "battle" and len(out) > 1 and out[0] == ("audio", ["audio"]) and out[1][0] in AUDIO_JOINS:
        out = [(out[1][0], ["audio"] + out[1][1])] + out[2:]
    return out


def human_note(kind: str, gate: str) -> str:
    return next(note for name, _, note in GATES[kind] if name == gate)


@dataclass
class Result:
    name: str
    verdict: str                 # ok / look / fix
    summary: str
    items: list[str] = field(default_factory=list)
    log: str = ""
    cmd: str = ""


def _shots(pattern: str, text: str) -> list[str]:
    return re.findall(pattern, text, re.M)


# Film blur threshold on blurcheck's p10 (sharpness of the softest 10 % of frames against the clip's own median).
# Upstream flags p10 < 0.90; on 2026-12-02 the user saw blur in shots at 0.93, 0.96 and 0.98, so a film shot must
# reach 1.00 here. Override for one run with FILM_MAC_BLUR_P10.
BLUR_P10 = float(os.environ.get("FILM_MAC_BLUR_P10", "1.0"))


def full_steps(spec: Path) -> bool:
    """True when the shot's spec.json asks for the full sampler (draft off, 14 steps or more), not the DMAD 4-step draft."""
    try:
        d = json.loads(spec.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return not d.get("draft", True) and int(d.get("steps", 0) or 0) >= 14


def _listed(tag: str, text: str) -> list[str]:
    """Shot ids from a summary line such as `STUTTER: 3 ['…/h3/L05/clip.mp4', …]`."""
    m = re.search(rf"^{tag}[^\n]*?\[(.*?)\]", text, re.M)
    return re.findall(r"/h3/([^/'\"]+)/clip\.mp4", m.group(1)) if m else []


def _cjk(s: str) -> str:
    return re.sub(r"[^一-鿿]", "", s or "")


def _norm(s: str) -> str:
    return re.sub(r"[^一-鿿0-9A-Za-z]", "", s or "")


def _crashed(code: int, text: str, marker: str) -> bool:
    """An uncaught exception also exits 1, the code these tools use for "found something": a run only counts when
    the tool printed its own summary line and no traceback."""
    return (code not in (0, 1) or "Traceback (most recent call last)" in text or marker not in text
            or "不算通過" in text or "一支影片都沒掃到" in text)   # upstream's own "some clips were not checked"


def _empty_list(label: str, text: str) -> bool:
    m = re.search(rf"{label}\s*(\[.*?\])\s*$", text, re.M)
    return bool(m) and m.group(1).strip() == "[]"


def film_timeline(folder: Path) -> Path | None:
    """flashcheck/framecheck --tl for a short film, from out/post/edl.json (shot start and length in the film)."""
    try:
        e = json.loads((folder / "out" / "post" / "edl.json").read_text(encoding="utf-8"))
        shots = {r["id"]: {"start": r["start"], "dur": r["dur"]} for r in e.get("shots", [])}
    except (OSError, ValueError, KeyError, TypeError):
        return None
    dst = folder / "out" / "review" / "qa" / "film_timeline.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps({"shots": shots}, ensure_ascii=False), encoding="utf-8")
    return dst


def film_file(folder: Path, kind: str) -> Path | None:
    cut = folder / "out" / "cut"
    if kind == "film":
        f = cut / "film_1080p.mp4"
        return f if f.exists() else None
    files = sorted(cut.glob("*_1920x1080.mp4"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def phone_file(folder: Path) -> Path | None:
    files = sorted((folder / "out" / "cut").glob("*phone*.mp4"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def battle_timeline(folder: Path) -> Path | None:
    """flashcheck.py --tl wants {"shots": {id: {start, dur}}}; make_battle writes a list of {id, start, end}."""
    src = folder / "out" / "h3" / "timeline.json"
    try:
        rows = json.loads(src.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(rows, dict):
        return src
    dst = folder / "out" / "review" / "qa" / "flash_timeline.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps({"shots": {r["id"]: {"start": r["start"], "dur": round(r["end"] - r["start"], 3)}
                                         for r in rows}}, ensure_ascii=False), encoding="utf-8")
    return dst


def splice_plans(folder: Path) -> dict[str, dict]:
    """splice_resing.py plans ({"base", "out", "windows"}) in the folder, keyed by the song file they write."""
    plans = {}
    for p in list(folder.glob("*.json")) + list((folder / "song").glob("*.json")) + list((folder / "out" / "song").glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and {"base", "out", "windows"} <= set(d):
            plans[str(Path(d["out"]))] = d
    return plans


def template(path: Path, text: str) -> bool:
    """Write a fill-in sheet once; never overwrite what a person has written."""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


class Runner:
    def __init__(self, folder: Path, kind: str, env: dict, tool_path):
        self.folder, self.kind, self.env, self.tool_path = folder, kind, env, tool_path
        self.qa = folder / "out" / "review" / "qa"
        self.qa.mkdir(parents=True, exist_ok=True)
        cfg = folder / ("battle.json" if kind == "battle" else "film.json")
        try:
            self.cfg = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.cfg = {}
        self.ids = self.h3_shots()
        self.clip_ids = [i for i in self.ids if (folder / "out" / "h3" / i / "clip.mp4").exists()]

    def h3_shots(self) -> list[str]:
        """The shots whose H3 take is used: a battle's out/h3/timeline.json, a film's film.json shots. Leftover
        folders and the amb stage's <shot>_amb takes (only their sound is used) are not reviewed. With ONLY= set
        (upstream's way to reshoot a few shots), only those."""
        h3 = self.folder / "out" / "h3"
        ids: list[str] = []
        if self.kind == "battle":
            try:
                ids = [r["id"] for r in json.loads((h3 / "timeline.json").read_text(encoding="utf-8"))]
            except (OSError, ValueError, KeyError, TypeError):
                ids = []
        else:
            ids = [s["id"] for s in self.cfg.get("shots", []) if isinstance(s, dict) and "id" in s]
        if ids:   # every film.json shot goes through H3 (make_film's h3 loops over all of them); a battle's timeline also
            # lists shots made another way, so there only the ones with an H3 folder count
            ids = list(dict.fromkeys(ids)) if self.kind == "film" else [i for i in dict.fromkeys(ids) if (h3 / i).is_dir()]
        else:
            ids = sorted(d.name for d in h3.glob("*") if ((d / "spec.json").exists() or (d / "clip.mp4").exists())
                         and not d.name.endswith("_amb"))
        only = (self.env.get("ONLY") or os.environ.get("ONLY") or "").replace(",", " ").split()
        return [i for i in ids if i in only] if only else ids

    def run(self, name: str, script: str, args: list[str], py: str = "h3", extra: dict | None = None,
            path: Path | None = None) -> tuple[int, str, str]:
        exe = self.env["PY_H3"] if py == "h3" else self.env["PY_VOICE"]
        path = path or self.tool_path(script)
        cmd = f"film_mac.py tool --py {py} <片資料夾> {script} {' '.join(args)}".strip()
        if path is None:
            return 127, f"找不到 {script}", cmd
        r = subprocess.run([exe, str(path), *args], cwd=self.folder, env={**self.env, **(extra or {})},
                           capture_output=True, text=True)
        text = (r.stdout or "") + (r.stderr or "")
        (self.qa / f"{name}.txt").write_text(text, encoding="utf-8")
        return r.returncode, text, cmd

    def error(self, name: str, code: int, text: str, cmd: str) -> Result:
        tail = " ".join(text.strip().splitlines()[-2:])[-240:]
        return Result(name, "fix", f"沒跑成或沒檢查完（回傳 {code}）：{tail}", log=str(self.qa / f"{name}.txt"), cmd=cmd)

    def ours(self, name: str, sub: list[str], py: str) -> tuple[int, str, str]:
        code, text, _ = self.run(name, "film_mac_qa_tools.py", sub, py=py, path=HERE / "film_mac_qa_tools.py")
        return code, text, f"film_mac.py tool --py {py} <片資料夾> film_mac_qa_tools.py {' '.join(sub)}"

    # ---- songs (battle)
    def poly_text(self) -> Result:
        code, text, cmd = self.run("poly_check", "poly_check.py", [], py="voice")
        if code or "Traceback (most recent call last)" in text:
            return self.error("poly_check", code, text, cmd)
        flagged = len(re.findall(r"⚠", text))
        return Result("poly_check", "look" if flagged else "ok",
                      f"破音字：歌詞與 DJ 口白逐字查教育部辭典（字會送到辭典網站），標出 {flagged} 處；送去生歌、念 DJ 之前改好"
                      "（sing／dj.tts 寫同音字，show 寫原字），看 out/review/poly_check.md", cmd=cmd)

    def voice_diff(self, files: list[Path]) -> Result:
        """Compare candidate vocals with earlier battles. upstream's voice_diff.py looks for <BATTLE_FILMS>/*/battle/,
        so the earlier battle folders (siblings with a battle.json, plus BATTLE_PREV_DIRS) are linked into that shape."""
        if not files:
            return Result("voice_diff", "ok", "沒有候選人聲可比")
        prev = [p for p in self.folder.parent.iterdir() if p.is_dir() and p != self.folder and (p / "battle.json").exists()]
        prev += [Path(p).expanduser() for p in os.environ.get("BATTLE_PREV_DIRS", "").split(os.pathsep) if p]
        prev = [p for p in dict.fromkeys(prev) if (p / "out" / "song").is_dir()]
        if not prev:
            return Result("voice_diff", "ok", "沒有前幾場對決可比（同層資料夾或 BATTLE_PREV_DIRS）；這場的聲音設定記進跨場紀錄")
        root = self.qa / "voice_diff_films"
        shutil.rmtree(root, ignore_errors=True)
        for i, p in enumerate(prev):
            (root / f"{i:02d}_{p.name}").mkdir(parents=True, exist_ok=True)
            (root / f"{i:02d}_{p.name}" / "battle").symlink_to(p.resolve())
        code, text, cmd = self.run("voice_diff", "voice_diff.py", [str(f) for f in files], py="voice",
                                   extra={"BATTLE_FILMS": str(root)})
        if code and "campplus" in text:
            return Result("voice_diff", "look", "沒有 campplus.onnx 聲紋模型（media_kit.py install breezyvoice 會帶），人聲沒跟前幾場比；"
                                                "這次靠人聽，驗收紀錄寫「沒量」", log=str(self.qa / "voice_diff.txt"), cmd=cmd)
        if code or "Traceback (most recent call last)" in text:
            return self.error("voice_diff", code, text, cmd)
        return Result("voice_diff", "look", f"人聲跟前 {len(prev)} 場比聲紋與音高：報告寫最像誰、幾分，太像就換描述重生",
                      [str(f.relative_to(self.folder)) for f in files][:10], cmd=cmd)

    # ---- audio (battle)
    def audio(self) -> list[Result]:
        res = []
        res.append(self.poly_text())
        ming = self.folder / "out" / "voice" / "ming"
        commercial = bool(self.cfg.get("commercial")) or os.environ.get("FILM_MAC_COMMERCIAL") == "1"
        if (ming / "dj_open.wav").exists() or any(ming.glob("dj_*.wav")):
            if not (ming / "dj_align.json").exists() and not (ming / "dj_align_orig.json").exists():
                code, text, cmd = self.run("dj_align", "dj_align.py", [], py="voice")   # a fresh film: no pauses yet
                if code:
                    res.append(self.error("dj_align", code, text, cmd))
            if commercial:
                res.append(Result("poly_check_audio", "look", "營利作品：DJ 錄音的讀音比對用 MMS_FA（不能商用），沒跑；DJ 每句要人聽"))
            elif (ming / "dj_align.json").exists():
                code, text, cmd = self.run("poly_check_audio", "poly_check.py", ["--audio"], py="voice")
                res.append(self.error("poly_check_audio", code, text, cmd) if code else
                           Result("poly_check_audio", "look", "DJ 錄音比各種念法（看 out/review/poly_check.md）；"
                                  "DJ 插入鏡的切點用 out/voice/ming/dj_align.json 的字時間", cmd=cmd))
        code, text, cmd = self.run("lyric_audit", "lyric_audit.py", ["A", "B"], py="voice")
        code = code or int("Traceback (most recent call last)" in text)
        res.append(self.error("lyric_audit", code, text, cmd) if code else
                   Result("lyric_audit", "look", "全曲逐句聽寫（拼音比），兩邊都對不上的字逐一聽：out/song/lyric_audit_A.md、_B.md", cmd=cmd))
        if not code:
            res.append(self.extra_words())
        res.append(self.short_lines())
        res += self.gap_checks()
        if (self.folder / "out" / "audio" / "mix.wav").exists():
            res.append(self.level("level_scan", "out/audio/mix.wav", "混音"))
        seps = sorted((self.folder / "out" / "song" / "sep").glob("*_(Vocals)*"))
        songs = {Path(r.get("song", f"song/{w}.mp3")).stem for w, r in self.cfg.get("rappers", {}).items()}
        res.append(self.voice_diff([p for p in seps if p.name.split("_(Vocals)")[0] in songs]))
        return res

    def level(self, name: str, wav: str, label: str) -> Result:
        """level_scan.py always prints its two lists (holes, drops of 8 dB); only a non-empty list is a finding."""
        code, text, cmd = self.run(name, "level_scan.py", [wav], py="voice")
        if code or "Traceback (most recent call last)" in text or "破洞" not in text:
            return self.error(name, code, text, cmd)
        hits = [l.strip() for l in text.splitlines()
                if l.startswith(("長", "掉")) and l.rstrip().endswith("]") and not l.rstrip().endswith("[]")]
        return Result(name, "look" if hits else "ok",
                      f"{label}音量破洞與突然掉音（濾掉 300 Hz 以下、單聲道），每一處交代是不是刻意的" if hits else
                      f"{label}沒有音量破洞與突然掉音", hits[:12], cmd=cmd)

    def extra_words(self) -> Result:
        """review-checklist G: a line heard with more characters than the lyric was sung extra (Suno, and YuE2, do)."""
        items, phantom = [], []
        for who in ("A", "B"):
            p = self.folder / "out" / "song" / f"lyric_audit_{who}.md"
            if not p.exists():
                continue
            for line in p.read_text(encoding="utf-8").splitlines():
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 5 or not cells[0].isdigit():
                    continue
                lyric, vocal, mix = cells[2], cells[3], cells[4]
                if any(h in vocal or h in mix for h in HALLUCINATIONS):
                    phantom.append(f"{who} 句{cells[0]}")
                    continue
                extra = len(_cjk(mix)) - len(_cjk(lyric))
                if extra >= 2:
                    items.append(f"{who} 句{cells[0]} 多 {extra} 字")
        summary = (f"混音聽寫比歌詞多 2 字以上 {len(items)} 句（多唱的嫌疑，切窗再聽）" if items else "沒有明顯多唱的句子")
        if phantom:
            summary += f"；聽寫冒出「請訂閱」這類幻聽字串 {len(phantom)} 句，那句沒聽出來，一定要人聽"
        return Result("extra_words", "look" if items or phantom else "ok", summary, items + phantom)

    def short_lines(self) -> Result:
        items = []
        for who in ("A", "B"):
            p = self.folder / "out" / "song" / f"align_{who}.json"
            try:
                rows = json.loads(p.read_text(encoding="utf-8"))["rows"]
            except (OSError, ValueError, KeyError):
                continue
            items += [f"{who} 句{i} {r['end'] - r['start']:.2f} 秒" for i, r in enumerate(rows)
                      if r["end"] - r["start"] < SHORT_LINE_S]
        return Result("align_short", "look" if items else "ok",
                      f"對齊後短於 {SHORT_LINE_S} 秒的句子 {len(items)} 句（整首對齊把它們壓扁了，字幕與韻腳會錯位；重對齊那幾句並更新 words）"
                      if items else "沒有被對齊壓扁的句子", items)

    def gap_checks(self) -> list[Result]:
        """gap_check.py compares the final vocals with the original take. It only applies to a song spliced with
        splice_resing.py (a plan whose "out" is the song in use); a whole song swapped for another take is not a splice."""
        res = []
        plans = splice_plans(self.folder)
        for who in ("A", "B"):
            song = str(Path(self.cfg.get("rappers", {}).get(who, {}).get("song", f"song/{who}.mp3")))
            if song not in plans:
                res.append(Result(f"gap_check_{who}", "ok", f"{who} 的歌沒有局部重唱接回（沒有 splice 設定），不用比人聲破洞"))
                continue
            stem = Path(song).stem
            final = sorted((self.folder / "out" / "song" / "sep").glob(f"{stem}_(Vocals)*")) or \
                sorted((self.folder / "out" / "song" / "sep_takes").glob(f"{Path(plans[song]['out']).stem}*Vocals*"))
            if not final:
                res.append(Result(f"gap_check_{who}", "fix", f"{who} 接過歌，但找不到接好那首的人聲分軌（先跑 songs）"))
                continue
            code, text, cmd = self.run(f"gap_check_{who}", "gap_check.py", [who], py="voice", extra={"GAP_VOCALS": str(final[0])})
            if code or "Traceback (most recent call last)" in text:
                res.append(self.error(f"gap_check_{who}", code, text, cmd))
                continue
            bad = [l.strip() for l in text.splitlines() if l.startswith("⚠ 歌曲")]   # the gaps; the last line is a count
            res.append(Result(f"gap_check_{who}", "fix" if bad else "ok",
                              f"{who} 人聲破洞：原唱有聲、成品沒聲 {len(bad)} 處（一定要修）" if bad else f"{who} 接回的人聲沒有接壞的空洞",
                              bad[:20], cmd=cmd))
        return res

    # ---- voices (film)
    def ref_voices(self) -> Result:
        chars = self.cfg.get("chars", {})
        speaking = sorted({(s.get("line") or {}).get("who") for s in self.cfg.get("shots", []) if s.get("line")} - {None})
        missing = [c for c in speaking if not (self.folder / "out" / "voice" / f"ref_{c}.wav").exists()]
        if missing:
            return Result("ref_voices", "fix", "有台詞的角色沒有參考音：" + "、".join(missing))
        files = [f"out/voice/ref_{c}.wav（{chars.get(c, {}).get('name', c)}）" for c in speaking]
        return Result("ref_voices", "look", "每個角色的參考音聽一次（性別、年齡、台灣腔、兩岸念法不同的詞），使用者說可以才拍；定案後不換", files)

    # ---- frames
    def split(self) -> Result:
        code, text, cmd = self.run("split_frame_check", "split_frame_check.py", ["out/first"])
        if _crashed(code, text, "疑似拼圖"):
            return self.error("split_frame_check", code, text, cmd)
        bad = _shots(r"^疑似拼圖\s+(\S+)", text)
        return Result("split_frame_check", "look" if bad else "ok",
                      f"疑似拼成兩格的首幀 {len(bad)} 張（要 0 張；畫面中央的直桿、左右兩色的打光會誤報，逐張看，真的是拼圖就刪那張首幀、"
                      "首幀只寫動作開始前的一個姿勢再重畫）" if bad else "沒有拼成兩格的首幀", bad, cmd=cmd)

    def fingers(self, clips: bool) -> Result:
        name = "finger_sheet_clips" if clips else "finger_sheet"
        started = time.time() - 2
        code, text, cmd = self.run(name, "finger_sheet.py", ["--clips"] if clips else [])
        if code and "No module named 'ultralytics'" in text:
            return Result(name, "fix", "沒跑成：H3 的 Python 沒有 ultralytics；重跑 media_kit.py install h3local 補裝（AGPL-3.0），"
                                       "再 film_mac.py qa 重跑這一關", log=str(self.qa / f"{name}.txt"), cmd=cmd)
        if code or "Traceback (most recent call last)" in text:
            return self.error(name, code, text, cmd)
        sheets = sorted(p for p in (self.folder / "out" / "review").glob(("c" if clips else "") + "fingers_*.jpg")
                        if p.stat().st_mtime >= started)
        if not sheets:
            return Result(name, "fix", "手部放大表一張都沒產生（看 log）", log=str(self.qa / f"{name}.txt"), cmd=cmd)
        what = "H3 成片每鏡 25／50／75% 三格" if clips else "每鏡首幀（也要看每鏡完整首幀，每格 720 px 以上）"
        return Result(name, "look", f"手部放大表 {len(sheets)} 張（{what}）：張開的手逐隻數到 5 根",
                      [str(p.relative_to(self.folder)) for p in sheets], cmd=cmd)

    def castcheck(self) -> Result:
        """shanshiba-drama checklist〈角色〉: a new character's face must not look like another's; upstream names a
        castcheck.py it does not ship. castcheck.py here: SFace similarity when its model is present, otherwise the
        faces (or whole portraits) side by side for a person to tick. Earlier films' characters: FILM_MAC_CAST_AGAINST
        (folders, separated like PATH)."""
        chars = self.folder / "out" / "chars"
        if not any(p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") for p in chars.glob("*")):
            return Result("castcheck", "ok", "out/chars 還沒有定妝照，臉孔盤點沒跑")
        against = [a for a in (self.env.get("FILM_MAC_CAST_AGAINST") or os.environ.get("FILM_MAC_CAST_AGAINST", "")).split(os.pathsep) if a]
        out = self.qa / "castcheck"
        args = [str(chars), "--out", str(out)] + [x for a in against for x in ("--against", a)]
        code, text, cmd = self.run("castcheck", "castcheck.py", args, py="h3", path=HERE / "castcheck.py")
        m = re.search(r"^CASTCHECK mode=(\S+) portraits=(\d+) pairs=(\d+) too_alike=(\d+) look=(\d+) portrait_notes=(\d+)",
                      text, re.M)
        if code or not m:
            return self.error("castcheck", code, text, cmd)
        mode, n, pairs, too, look, notes = m.group(1), *map(int, m.groups()[1:])
        if not pairs and not notes:
            return Result("castcheck", "ok", f"只有 {n} 張定妝照、沒有可比的角色（同系列的舊角色用 FILM_MAC_CAST_AGAINST 加進來）", cmd=cmd)
        how = {"auto": f"相似度太像 {too} 組、要並排看 {look} 組", "faces": "相似度沒量（沒有 SFace 模型），臉已裁好並排",
               "manual": "相似度沒量（沒有 OpenCV／YuNet），整張並排"}.get(mode, mode)
        sheets = sorted(str(p.relative_to(self.folder)) for p in out.glob("*.jpg"))
        return Result("castcheck", "look",
                      f"角色臉孔盤點 {n} 張、{pairs} 組（{how}；歪頭或脖子被裁 {notes} 張）：逐組看並排圖，"
                      "在 out/review/qa/castcheck/castcheck.md 勾「不像／太像」，太像的改臉再畫",
                      sheets, log=str(self.qa / "castcheck.txt"), cmd=cmd)

    # ---- h3
    def missing_takes(self) -> Result:
        """make_film.py / make_battle.py print 失敗 for a shot H3 could not make and carry on; cut then puts the first
        frame in its place. A shot with a spec and no clip (or a spec newer than its clip) is a missing take."""
        bad = []
        for sid in self.ids:
            spec = self.folder / "out" / "h3" / sid / "spec.json"
            clip = spec.with_name("clip.mp4")
            if not spec.parent.is_dir():
                bad.append(f"{sid}（沒有拍：沒有 out/h3/{sid}）")
                continue
            if not spec.exists():
                if not clip.exists():
                    bad.append(f"{sid}（沒有 clip.mp4）")
                continue
            if not clip.exists():
                bad.append(f"{spec.parent.name}（沒有 clip.mp4）")
            elif spec.stat().st_mtime > clip.stat().st_mtime + 1:
                bad.append(f"{spec.parent.name}（spec 比 clip 新）")
        return Result("missing_takes", "fix" if bad else "ok",
                      f"H3 沒拍出來或沒照新的 spec 重拍 {len(bad)} 鏡（看 out/h3/<鏡>/run_err.txt，補拍到有片）" if bad else "每一鏡都有 H3 片段",
                      bad)

    def h3_lint(self) -> Result:
        """h3_shot.py prints WARN lines (action under 50 words, a talking shot without beats, over 12 s, last frame =
        first frame); the templates swallow its output, film_mac's h3_shot wrapper saves them to out/h3/<shot>/h3_lint.txt.
        A shot with no lint newer than its spec (shot before the wrapper saved them) is linted now with --dry-run, which
        only reads the spec and posts nothing to ComfyUI; the lint goes to out/review/qa/prelint/<shot>/."""
        items, fresh, failed = [], [], []
        tool = self.tool_path("h3_shot.py")
        for sid in self.ids:
            spec = self.folder / "out" / "h3" / sid / "spec.json"
            if not spec.exists():
                continue
            current = lambda: [f for f in (self.folder / "out" / "h3" / sid / "h3_lint.txt", self.qa / "prelint" / sid / "h3_lint.txt")
                               if f.exists() and f.stat().st_mtime >= spec.stat().st_mtime - 1]
            lints = current()
            if not lints and tool:
                out = self.qa / "prelint" / sid
                out.mkdir(parents=True, exist_ok=True)
                r = subprocess.run([self.env["PY_H3"], str(tool), str(spec), "--out", str(out), "--dry-run"], cwd=self.folder,
                                   env={k: v for k, v in self.env.items() if k != "FILM_MAC_H3_SIZE"}, capture_output=True, text=True)
                lints = current()
                if r.returncode and not any(l.startswith("ERROR") for l in (r.stdout + r.stderr).splitlines()):
                    failed.append(sid)
                    continue
                fresh.append(sid)
            if not lints:
                failed.append(sid)
                continue
            newest = max(lints, key=lambda f: f.stat().st_mtime)   # the take's own lint, else the one run on the spec
            items += [f"{sid}：{l[:160]}" for l in newest.read_text(encoding="utf-8").splitlines() if l.startswith(("WARN", "ERROR"))]
        note = f"（{len(fresh)} 鏡拍的時候沒存警告，剛用 --dry-run 補查）" if fresh else ""
        if failed:
            return Result("h3_lint", "fix", f"H3 提示詞檢查沒跑成 {len(failed)} 鏡（h3_shot.py --dry-run）{note}；已查到的警告 {len(items)} 條",
                          failed + items[:30])
        return Result("h3_lint", "look" if items else "ok",
                      f"H3 提示詞警告 {len(items)} 條{note}（動作太短、說話鏡沒分拍、超過 12 秒、尾幀＝首幀；照上游寫法改了要重拍）"
                      if items else f"H3 提示詞沒有警告{note}", items[:40])

    def voice_picks(self) -> Result:
        """make_film.py stops only under 0.7; upstream's checklist wants every line that is not heard exactly looked at
        (載 heard as 宰 still scored 0.84)."""
        p = self.folder / "out" / "voice_picks.json"
        try:
            picks = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return Result("voice_picks", "fix" if any(s.get("line") for s in self.cfg.get("shots", [])) else "ok",
                          "沒有 out/voice_picks.json（台詞沒收）" if any(s.get("line") for s in self.cfg.get("shots", [])) else "沒有台詞")
        items, gone = [], []
        for k, v in sorted(picks.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
            if v.get("file") and not Path(v["file"]).exists():
                gone.append(f"line{k}")
            heard_differs = bool(v.get("heard")) and v.get("match") is None and _norm(v["heard"]) != _norm(v.get("text"))
            if v.get("needs_review") or heard_differs or (v.get("match") is not None and float(v["match"]) < 1.0):
                items.append(f"line{k}（{v.get('shot', '')}）{v.get('text', '')} → {v.get('heard', '')}（{v.get('match')}）")
        if gone:
            return Result("voice_picks", "fix", "台詞檔不見了：" + "、".join(gone), gone)
        return Result("voice_picks", "look" if items else "ok",
                      f"聽寫沒有一字不差的台詞 {len(items)} 句：逐句聽，同音同調的不算錯，真的念錯照修法順序處理" if items else
                      "每句台詞聽寫都一字不差", items)

    def clipcheck(self) -> Result:
        code, text, cmd = self.run("clipcheck", "clipcheck.py", ["out", *self.clip_ids])
        if code or "Traceback (most recent call last)" in text or "min corr" not in text:
            return self.error("clipcheck", code, text, cmd)
        bad = _shots(r"^(\S+) min corr -?[\d.]+ @ [\d.]+s CHECK", text)
        return Result("clipcheck", "look" if bad else "ok",
                      f"跟首幀相關係數 < 0.7 的鏡 {len(bad)} 鏡（H3 自己切鏡或構圖漂走；走位多的鏡會誤報，看 out/review/clipcheck.jpg）"
                      if bad else "沒有自己切鏡", bad, cmd=cmd)

    def flash(self) -> Result:
        code, text, cmd = self.run("flashcheck_clips", "flashcheck.py", ["--clips", "out", *self.clip_ids])
        if _crashed(code, text, "全圖閃"):
            return self.error("flashcheck_clips", code, text, cmd)
        bad = _shots(r"⚠\s+(\S+)\s+\[", text)
        return Result("flashcheck_clips", "fix" if bad else "ok",
                      f"整個畫面閃的鏡 {len(bad)} 鏡（有閃的鏡不能用：換 seed 重拍；持續變色的改尾幀＝首幀）" if bad else "沒有整個畫面閃",
                      bad, cmd=cmd)

    def stutter(self, fix: bool = True) -> list[Result]:
        clips = [f"out/h3/{i}/clip.mp4" for i in self.clip_ids]
        if not clips:
            return [Result("stutter", "fix", "out/h3 沒有 clip.mp4")]
        code, text, cmd = self.run("stutter", "stutter.py", ["check", *clips])
        if _crashed(code, text, "STUTTER:"):
            return [self.error("stutter", code, text, cmd)]
        stut, shake = _listed("STUTTER:", text), _listed("SHAKE:", text)
        fixed, failed = [], []
        if fix and stut:
            for sid in stut:
                clip = self.folder / "out" / "h3" / sid / "clip.mp4"
                orig = clip.with_name("clip_before_stutter_fix.mp4")
                mark = clip.with_name("clip_stutter_fixed.json")   # the hash of the clip this module wrote
                stamp = lambda: hashlib.sha1(clip.read_bytes()).hexdigest()
                try:
                    ours = json.loads(mark.read_text(encoding="utf-8")) == stamp()
                except (OSError, ValueError):
                    ours = False
                if not ours or not orig.exists():   # a take straight from H3: the first fix, or a new take
                    shutil.copy2(clip, orig)
                tmp = clip.with_name("clip_stutter_fixed.mp4")
                c, _t, _ = self.run(f"stutter_fix_{sid}", "stutter.py", ["fix", str(orig.relative_to(self.folder)),
                                                                      str(tmp.relative_to(self.folder))])
                if c == 0 and tmp.exists():
                    tmp.replace(clip)
                    mark.write_text(json.dumps(stamp()), encoding="utf-8")
                    fixed.append(sid)
                else:
                    failed.append(sid)
            code, text, cmd = self.run("stutter_recheck", "stutter.py", ["check", *clips])
            if _crashed(code, text, "STUTTER:"):   # a mended clip that no longer decodes must not drop off both lists
                return [self.error("stutter_recheck", code, text, cmd)]
            stut, shake = _listed("STUTTER:", text), _listed("SHAKE:", text)
        parts = []
        if fixed:
            parts.append(f"每 4 格停一格：用 stutter.py fix 修好 {len(fixed)} 鏡（原檔留在 clip_before_stutter_fix.mp4）")
        if stut and fix:
            parts.append(f"修完還是每 4 格停一格 {len(stut)} 鏡（換 seed 重拍）")
        elif stut:
            parts.append(f"每 4 格停一格 {len(stut)} 鏡（沒有修：--check-only；要修就去掉它重跑，用 stutter.py fix 光流補格）")
        if failed:
            parts.append(f"修補失敗 {'、'.join(failed)}")
        res = [Result("stutter", "fix" if stut or failed else "ok", "；".join(parts) or "沒有每 4 格停一格",
                      stut + failed, cmd=cmd)]
        res.append(Result("shake", "fix" if shake else "ok",
                          f"人一格前一格後來回抖 {len(shake)} 鏡（fix 修不掉：換 seed 重拍，14 步較少）" if shake else "沒有來回抖",
                          shake, cmd=cmd))
        return res

    def blur(self) -> Result:
        """Motion blur, judged against this setup's own threshold (film: BLUR_P10, battle: upstream's 0.90).

        A film shot still on the 4-step draft that fails is a must-fix: `film_mac.py run` re-shoots it at 14 steps on
        its own (blur_retake). A shot already at 14 steps that still fails is not re-shot again; a person looks."""
        # blurcheck reads --sheet only as its first argument, then --clips
        code, text, cmd = self.run("blurcheck", "blurcheck.py",
                                   ["--sheet", "out/review/qa/blurcheck.jpg", "--clips", "out", *self.clip_ids])
        if _crashed(code, text, "BLUR（p10"):
            return self.error("blurcheck", code, text, cmd)
        if self.kind != "film":
            bad = _shots(r"/h3/([^/\s]+)/clip\.mp4[^\n]*BLUR\s*$", text)
            return Result("blurcheck", "fix" if bad else "ok",
                          f"動作糊邊 {len(bad)} 鏡（p10 < 0.90；動作又快又大造成：action 改慢、道具拿穩、換 seed 重拍，快手勢用 14 步；"
                          "群眾伸手、揮手的半透明殘影它抓不到，要放大逐格看；最糊的那格在 out/review/qa/blurcheck.jpg）"
                          if bad else "沒有動作糊邊（群眾伸手、揮手的鏡仍要放大逐格看）", bad, cmd=cmd)
        p10 = {sid: float(v) for sid, v in re.findall(r"/h3/([^/\s]+)/clip\.mp4\s+p10\s+([\d.]+)", text)}
        bad = [sid for sid, v in p10.items() if v < BLUR_P10]
        redo = [sid for sid in bad if not full_steps(self.folder / "out" / "h3" / sid / "spec.json")]
        held = [sid for sid in bad if sid not in redo]
        show = lambda ids: "、".join(f"{s}（{p10[s]:.2f}）" for s in ids)
        if redo:
            return Result("blurcheck", "fix",
                          f"動作糊邊 {len(bad)} 鏡（p10 < {BLUR_P10:.2f}，本機門檻比上游 0.90 嚴）：4 步拍的 {show(redo)} "
                          "必須改 14 步重拍，`film_mac.py run` 的 h3 會自動重拍（舊版留成 clip_take<N>）"
                          + (f"；已是 14 步仍未過的 {show(held)} 要人放大逐格看" if held else "")
                          + "；最糊的那格在 out/review/qa/blurcheck.jpg", redo, cmd=cmd)
        if held:
            return Result("blurcheck", "look",
                          f"14 步重拍後仍低於門檻 {BLUR_P10:.2f}：{show(held)}（不再自動重拍；大面積動作本來就有動態模糊，"
                          "放大逐格比對 4 步舊版，看不出改善再改動作描述或首幀）；最糊的那格在 out/review/qa/blurcheck.jpg", held, cmd=cmd)
        return Result("blurcheck", "ok", f"沒有動作糊邊（每鏡 p10 ≥ {BLUR_P10:.2f}；群眾伸手、揮手的鏡仍要放大逐格看）", cmd=cmd)

    def colordrift(self) -> Result:
        code, text, cmd = self.run("colordrift", "colordrift.py", ["out", *self.clip_ids])
        if code or "Traceback (most recent call last)" in text or not re.search(r"^共 \d+ 鏡", text, re.M):
            return self.error("colordrift", code, text, cmd)
        bad = _shots(r"^(\S+) 漂移 [\d.]+", text)
        return Result("colordrift", "look" if bad else "ok",
                      f"整體顏色漂移超過 10 的鏡 {len(bad)} 鏡（切鏡、打光變化、人物偏色都會；要人看，背景變色換 seed 或改尾幀＝首幀）"
                      if bad else "沒有整體顏色漂移", bad, cmd=cmd)

    def motion(self) -> Result:
        code, text, cmd = self.run("motion_check", "motion_check.py", [], py="voice")
        if code or "Traceback (most recent call last)" in text or "動作量最低" not in text:
            return self.error("motion_check", code, text, cmd)
        low = _shots(r"\('([^']+)'[^\n]*← 太低", text)   # rows (shot, kind, motion, end-frame lock, seconds)
        return Result("motion_check", "look" if low else "ok",
                      f"動作量低於 1.2 的鏡 {len(low)} 鏡（人物定住；尾幀＝首幀最常把人鎖死）" if low else
                      "沒有動作量過低的鏡（out/review/motion.json）", low, cmd=cmd)

    def mouth(self) -> Result:
        """rap-battle video-spec: measure the mouth in every singing shot (the battle is about lip sync); upstream has
        no tool for it, film_mac_qa_tools.py mouth boxes the mouth from YuNet's mouth corners."""
        code, text, cmd = self.ours("mouth_check", ["mouth", str(self.folder)], py="h3")
        if code:
            tail = " ".join(text.strip().splitlines()[-2:])[-200:]
            return Result("mouth_check", "look", f"嘴部量測沒跑成（這是排名不是上游門檻，不擋片）：{tail}；唱的鏡嘴型要人逐鏡看",
                          log=str(self.qa / "mouth_check.txt"), cmd=cmd)
        rows = [json.loads(l) for l in text.splitlines() if l.startswith("{")]
        # two-person shots: the singer is the face that moves most (the other one listens with the mouth closed)
        sing = sorted((max(s for s in r["faces"] if s is not None), r["id"]) for r in rows
                      if r["kind"] == "sing" and any(s is not None for s in r["faces"]))
        quiet = sorted(((max(s for s in r["faces"] if s is not None), r["id"]) for r in rows
                        if r["kind"] != "sing" and any(s is not None for s in r["faces"])), reverse=True)
        items = [f"唱：{i} {s}" for s, i in sing[:5]] + [f"不唱：{i} {s}" for s, i in quiet[:5]]
        return Result("mouth_check", "look" if items else "ok",
                      "嘴部逐格變化（排名，不是門檻）：唱的鏡最少動的 5 鏡要看嘴有沒有跟著唱，不唱的鏡最常動的 5 鏡要看有沒有張嘴；"
                      "明細在 out/review/qa/mouth.json", items, cmd=cmd)

    # ---- cut
    def preflight(self, film: Path) -> Result:
        out = self.qa / "preflight"
        code, text, cmd = self.run("preflight", "preflight.py", ["check", str(film), "--out", str(out)])
        if _crashed(code, text, "## 全部項目"):
            return self.error("preflight", code, text, cmd)
        rows = re.findall(r"^\| (\S[^|]*?) \| 必跑 \| (\S+) \| ([^|]*)\|", text, re.M)
        bad = [f"{n}：{s}（{d.strip()[:120]}）" for n, s, d in rows if s not in ("通過", "已簽核通過")]
        hard = [b for b in bad if "待簽核" not in b]
        sign = (f"人看過後簽核（--out 要跟這裡一樣，不然讀不到）：film_mac.py tool --py h3 <片資料夾> preflight.py sign "
                f"\"{film}\" <項目> --by <誰> --result pass|reject --note \"<看了什麼>\" --out \"{out}\"")
        return Result("preflight", "fix" if hard else ("look" if bad else "ok"),
                      "成片層檢查（規格、響度、頓挫篩檢、整片實播）" + ("：" + "；".join(bad) if bad else "全部通過") +
                      (f"。{sign}" if bad else ""), bad, cmd=cmd)

    def flash_film(self, film: Path) -> Result:
        tl = battle_timeline(self.folder) if self.kind == "battle" else film_timeline(self.folder)
        # film mode always exits 0 and prints at most 60 frames; --thr FLASH_JUMP (the jump the clip mode calls a flash)
        # keeps the count in its header to the frames worth a look, and --tl leaves 2 frames around every cut out
        args = [str(film), "--thr", f"{FLASH_JUMP:g}", *(["--tl", str(tl)] if tl else [])]
        code, text, cmd = self.run("flashcheck_film", "flashcheck.py", args)
        m = re.search(r" 格 [\d.]+ fps；\|亮度差\| ≥ [\d.]+ 的影格 (\d+) 個", text)
        if code or "Traceback (most recent call last)" in text or not m:
            return self.error("flashcheck_film", code, text, cmd)
        n = int(m.group(1))
        rows = [l.strip() for l in text.splitlines() if re.match(r"\s*[\d.]+s 第\d+格 差", l)]
        period = [l.strip() for l in text.splitlines() if "相鄰間隔" in l or "餘數分布" in l]
        # battle_gfx draws flashes on purpose (rhyme words, attack bursts, COMBO badges, cuts into flash_scenes)
        ours = ("；對決範本自己的特效也會列進來（韻腳字閃白、攻擊爆開、雙押等 COMBO、切進閃回的閃白），對照時間逐一認；"
                "H3 自己的閃爍由人工關卡 2 的逐鏡檢查負責") if self.kind == "battle" else ""
        return Result("flashcheck_film", "look" if n else "ok",
                      f"成片亮度跳 {FLASH_JUMP:g} 以上的影格 {n} 個（剪接點前後 2 格不算）：看是不是閃一下、是不是固定週期"
                      f"（間隔統計在 log）、在哪一鏡{ours}" if n else f"成片沒有亮度跳 {FLASH_JUMP:g} 以上的影格（剪接點前後 2 格不算）",
                      (rows[:20] + period) if n else [], log=str(self.qa / "flashcheck_film.txt"), cmd=cmd)

    def framecheck(self, film: Path) -> Result:
        """docs/04: one frame a second, looked at sheet by sheet; shanshiba-drama's checklist: wide shots every 0.5 s
        at 640 px or more, so the sheets are two frames a second at 640 px."""
        out = self.qa / "framecheck"
        shutil.rmtree(out, ignore_errors=True)   # this module's own sheets: a shorter cut must not leave old ones behind
        tl = film_timeline(self.folder)
        code, text, cmd = self.run("framecheck", "framecheck.py", [str(film), "--out", str(out), "--fps", "2", "--w", "640",
                                                                    *(["--tl", str(tl)] if tl else [])])
        if code or "Traceback (most recent call last)" in text:
            return self.error("framecheck", code, text, cmd)
        sheets = sorted(out.glob("fc_*.jpg"))
        return Result("framecheck", "look", f"每 0.5 秒一格總表 {len(sheets)} 張（640 寬）：背景冒人、糊掉、道具不連戲、牆上旗子、"
                                            "手該動卻沒動，一張一張看；另外至少看一張 100% 原尺寸全幀",
                      [str(p.relative_to(self.folder)) for p in sheets], cmd=cmd)

    def cut_sheet(self, film: Path) -> Result:
        """shanshiba-drama checklist: list the cuts between same-framing shots and look at the frames on both sides of
        every cut side by side (upstream: "use your own script"). cut_sheet.py: 3 frames each side of every cut from
        out/post/edl.json (film) or out/h3/timeline.json (battle); look-alike cuts are flagged first."""
        src = (["--edl", str(self.folder / "out" / "post" / "edl.json")] if self.kind == "film"
               else ["--timeline", str(self.folder / "out" / "h3" / "timeline.json")])
        if not Path(src[1]).exists():
            return Result("cut_sheet", "fix", f"沒有 {Path(src[1]).relative_to(self.folder)}，剪接點並排圖沒做")
        out = self.qa / "cutsheet"
        code, text, cmd = self.run("cut_sheet", "cut_sheet.py", [str(film), *src, "--out", str(out)], py="h3",
                                   path=HERE / "cut_sheet.py")
        m = re.search(r"^CUT_SHEET cuts_in=(\d+) cuts=(\d+) jump_suspects=(\d+) sheets=(\d+) problems=(\d+)", text, re.M)
        if code or not m:
            return self.error("cut_sheet", code, text, cmd)
        wanted, cuts, sus, n, bad = map(int, m.groups())
        if wanted and (not n or bad or cuts < wanted):    # cuts in the EDL but no sheet: never "only one shot"
            return self.error("cut_sheet", 1, text, cmd)
        if not wanted:
            return Result("cut_sheet", "ok", "只有一鏡，沒有剪接點", cmd=cmd)
        flagged = [l.strip() for l in text.splitlines() if l.strip().startswith("可能跳接")]
        return Result("cut_sheet", "look",
                      f"剪接點前後各 3 格並排 {cuts} 個切點、{n} 張；前後格很像（可能是同人同構圖的跳接）{sus} 個先看："
                      "跳接就換景別、插反應鏡或放大其中一鏡，刻意的對位剪接在 issues.md 交代",
                      flagged[:20] + sorted(str(p.relative_to(self.folder)) for p in out.glob("cut_*.jpg")),
                      log=str(self.qa / "cut_sheet.txt"), cmd=cmd)

    def review_json(self) -> list[Result]:
        """make_film.py's review stage runs review.py's five passes and only prints; this judges them (docs/04)."""
        rv = self.folder / "out" / "review"
        film = self.folder / "out" / "cut" / "film_1080p.mp4"

        def fresh(f: Path) -> dict | list:
            if not f.exists() or (film.exists() and f.stat().st_mtime < film.stat().st_mtime - 1):
                raise ValueError("missing or older than the film")
            return json.loads(f.read_text(encoding="utf-8"))
        try:
            rep = fresh(rv / "film_1080p_review.json")
        except (OSError, ValueError):
            return [Result("review_py", "fix", "out/review/film_1080p_review.json 不在或比成片舊：這一版的 review.py 沒跑成"
                                               "（上游失敗只印 ⚠ 不停），看 review 那段的輸出再跑 review")]
        hard = []
        if rep.get("pass4_black"):
            hard.append(f"黑畫面 {rep['pass4_black']}")
        if rep.get("pass4_freeze"):
            hard.append(f"定格 {rep['pass4_freeze']}")
        if not rep.get("pass4_loudness_ok"):
            hard.append(f"響度 {rep.get('pass4_loudness_LUFS')} LUFS、峰值 {rep.get('pass4_true_peak_dBFS')}")
        if rep.get("pass5_voice_overlaps"):
            hard.append(f"台詞重疊 {rep['pass5_voice_overlaps']}")
        if rep.get("pass5_lines_cut_by_shot_end"):
            hard.append(f"台詞被鏡尾切掉 {rep['pass5_lines_cut_by_shot_end']}")
        soft = []
        noisy = [r[0] for r in rep.get("pass3_noise") or [] if isinstance(r, (list, tuple)) and r and r[-1] == "WARN"]
        if noisy:
            soft.append(f"色度雜訊 {noisy}")
        if rep.get("pass5_brightness_jumps"):
            soft.append(f"接點明暗跳 {rep['pass5_brightness_jumps']}")
        out = [Result("review_py", "fix" if hard else ("look" if soft else "ok"),
                      "review.py 五遍：" + ("；".join(hard + soft) if hard or soft else "黑畫面、定格、響度、雜訊、接點、台詞都沒問題") +
                      "；第 1 遍總表 out/review/film_1080p_pass1.jpg、第 5 遍切點圖要逐張看", hard + soft)]
        try:
            asr = fresh(rv / "film_1080p_asr.json")
        except (OSError, ValueError):
            out.append(Result("review_asr", "fix", "out/review/film_1080p_asr.json 不在或比成片舊：這一版的 review.py --asr 沒跑成"))
            return out
        low = [f"{x.get('shot')}：{x.get('line')} → {x.get('heard')}（{x.get('score')}）" for x in asr if float(x.get("score", 0)) < 1.0]
        out.append(Result("review_asr", "look" if low else "ok",
                          f"成片逐句聽寫低於 1 的 {len(low)} 句：逐句聽，同音同調的辨識字錯不算，真的錯就回那一鏡修" if low else
                          "成片每句台詞聽寫一字不差", low))
        return out

    def pron_guard(self) -> Result:
        """docs/03: run pron_guard.py before delivery (tones are not checked by transcription). Lines come from film.json
        and the voices actually used (voice_picks.json); the rules are upstream's plus this Mac's own (the overlay tools
        folder holds the merged file, so upstream's copy stays untouched)."""
        has_lines = any(s.get("line") for s in self.cfg.get("shots", []))
        try:
            picks = json.loads((self.folder / "out" / "voice_picks.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return Result("pron_guard", "fix" if has_lines else "ok",
                          "film.json 有台詞，卻沒有 out/voice_picks.json（台詞沒收）" if has_lines else "沒有台詞")
        lines, wav = [], self.qa / "pron" / "wav"
        shutil.rmtree(wav, ignore_errors=True)
        wav.mkdir(parents=True, exist_ok=True)
        shots = [s for s in self.cfg.get("shots", []) if s.get("line")]
        for i, s in enumerate(shots):
            p = picks.get(str(i))
            if not p or not Path(p.get("file", "")).exists():
                continue
            ln = s["line"]
            lines.append({"id": f"line{i}", "sub": ln["text"], "tts": ln.get("tts", ln["text"])})
            (wav / f"line{i}.wav").symlink_to(Path(p["file"]).resolve())
        if not lines:
            return Result("pron_guard", "fix" if has_lines else "ok",
                          "film.json 有台詞，卻找不到任何一句的聲音檔" if has_lines else "沒有台詞")
        lj = self.qa / "pron" / "lines.json"
        lj.write_text(json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8")
        tool = Path(self.env.get("AI_TOOLS", "")) / "pron_guard.py"   # not resolved: the rules file sits next to it
        code, text, cmd = self.run("pron_guard", "pron_guard.py", [str(lj), str(wav), "--all-asr"], py="voice",
                                   path=tool if tool.exists() else None)
        if code not in (0, 1) or "Traceback (most recent call last)" in text:
            return self.error("pron_guard", code, text, cmd)
        return Result("pron_guard", "look" if code else "ok",
                      "讀音自審（輸入換字、聲調、不帶提示聽寫）標出的句子逐句聽，念錯就加規則、換字或重念："
                      "out/review/qa/pron/pron_guard_report.txt" if code else "讀音自審沒有標出的句子", cmd=cmd)

    def final_audio(self, film: Path) -> list[Result]:
        """rap-battle review-checklist: measure the level on the film and the phone version (not only the mix), and
        3 s after A's last line and after the kill line the music must not drop to silence (crowd roars and tail_ring
        fill it; end_on_hold turns tail_ring off)."""
        res = []
        marks = {}
        try:
            marks = json.loads((self.folder / "out" / "audio" / "timeline.json").read_text(encoding="utf-8")).get("marks", {})
        except (OSError, ValueError):
            pass
        times = [str(marks[k]) for k in ("a_stop", "b_last") if k in marks]
        if len(times) < 2:
            res.append(Result("tail", "fix", "out/audio/timeline.json 沒有 a_stop／b_last：A 最後一句與殺句之後有沒有掉到無聲，"
                                             "沒量（先跑 audio 再跑這一關）"))
        for label, src in (("成片", film), ("手機版", phone_file(self.folder))):
            if not src:
                continue
            wav = self.qa / f"audio_{'film' if label == '成片' else 'phone'}.wav"
            wav.unlink(missing_ok=True)   # never measure the sound left from an earlier cut
            r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "2", "-ar", "48000",
                                str(wav)], check=False, capture_output=True, text=True)
            if r.returncode or not wav.exists():
                res.append(Result(f"level_{label}", "fix", f"{label}抽不出音軌：{(r.stderr or '').strip()[-160:]}"))
                continue
            res.append(self.level(f"level_scan_{label}", str(wav), label))
            if times:
                code, text, cmd = self.ours(f"tail_{label}", ["tail", str(wav), *times], py="voice")
                if code or '"silent_s"' not in text:
                    res.append(self.error(f"tail_{label}", code, text, cmd))
                    continue
                rows = [json.loads(l) for l in text.splitlines() if l.startswith("{")]
                quiet = [f"{r['t']} 秒後 3 秒內無聲 {r['silent_s']} 秒" for r in rows if (r.get("silent_s") or 0) > 0]
                res.append(Result(f"tail_{label}", "fix" if quiet else "ok",
                                  f"{label}在 A 最後一句、殺句之後掉到無聲（觀眾聲與殘響沒接住；end_on_hold 會關掉殘響）" if quiet else
                                  f"{label} A 最後一句、殺句之後 3 秒都有聲音", quiet))
        return res

    def phone(self) -> Result:
        f = phone_file(self.folder)
        if not f:
            return Result("phone", "fix", "沒有手機版")
        mb = f.stat().st_size / 1e6
        return Result("phone", "fix" if mb > PHONE_LIMIT_MB else "ok", f"手機版 {mb:.1f} MB（上限 {PHONE_LIMIT_MB} MB）")

    def deliver_sheets(self) -> Result:
        """docs/04 and rap-battle SKILL: an issue list, the codex-review round, and the person's acceptance written
        apart from the technical QA (what was not measured says so)."""
        qa = self.qa
        template(qa / "issues.md", "# 問題清單\n\nAgent 自己先審完、修完再交給人。每一條寫成一列；修完出下一版（--ver）再看一次。\n\n"
                                   "| # | 時間（成片） | 鏡 | 問題 | 類別 | 處理 |\n|:--|:--|:--|:--|:--|:--|\n")
        template(self.folder / "out" / "review" / "acceptance.md",
                 "# 驗收紀錄\n\n技術自審（out/review/qa/）與使用者驗收分開記錄；沒量的項目照實寫「沒量」。\n\n"
                 "| 關卡 | 日期 | 誰看 | 結果 | 沒量的項目 |\n|:--|:--|:--|:--|:--|\n")
        todo = []
        rows = [l for l in (qa / "issues.md").read_text(encoding="utf-8").splitlines() if l.startswith("| ") and not l.startswith("| #")]
        if not rows:
            todo.append("問題清單 out/review/qa/issues.md 還是空的")
        codex = list((self.folder / "review" / "codex").glob("*")) + list((self.folder / "out" / "review" / "codex").glob("*"))
        if not codex:
            todo.append("還沒送 codex-review（local-ai-short-film 的 production-flow〈外部審核〉；每支片第一次送審前先問使用者）")
        todo.append("人看完整成片後寫進 out/review/acceptance.md")
        return Result("deliver", "look", "交片前：" + "；".join(todo), todo)


def run_gate(folder: Path, kind: str, gate: str, env: dict, tool_path, fix_stutter: bool = True) -> list[Result]:
    r = Runner(folder, kind, env, tool_path)
    out: list[Result] = []
    if gate == "songs" and kind == "battle":
        out.append(r.poly_text())
        out.append(r.voice_diff(sorted((folder / "out" / "yue").glob("*/*.flac"))))
    elif gate == "audio" and kind == "battle":
        out += r.audio()
    elif gate == "voices" and kind == "film":
        out.append(r.ref_voices())
    elif gate == "chars" and kind == "battle":
        out.append(r.castcheck())
    elif gate == "frames":
        out.append(r.split())
        if kind == "film":
            out.append(r.castcheck())   # the film's chars stage is part of this gate
        if kind == "battle":
            out.append(r.fingers(clips=False))
    elif gate == "h3":
        out += [r.missing_takes(), r.h3_lint()]
        if not r.clip_ids:
            out.append(Result("h3_clips", "fix", "out/h3 沒有任何一鏡的 clip.mp4（H3 那段沒跑成）"))
            write_report(folder, kind, gate, out)
            return out
        if kind == "film":
            out.append(r.voice_picks())
        out += [r.clipcheck(), r.flash(), *r.stutter(fix_stutter), r.blur(), r.colordrift()]
        if kind == "battle":
            out += [r.motion(), r.mouth(), r.fingers(clips=True)]
    elif gate == "cut":
        film = film_file(folder, kind)
        if not film:
            out = [Result("film", "fix", "out/cut 沒有成片")]
            write_report(folder, kind, gate, out)   # replace an older cut.md that may still say it passed
            return out
        if kind == "film":
            out += r.review_json()
            out.append(r.pron_guard())
        out += [r.preflight(film), r.flash_film(film), r.framecheck(film) if kind == "film" else None, r.cut_sheet(film),
                r.phone()]
        if kind == "battle":
            out += r.final_audio(film)
        out.append(r.deliver_sheets())
        out = [x for x in out if x]
    write_report(folder, kind, gate, out)
    return out


def write_report(folder: Path, kind: str, gate: str, results: list[Result]) -> Path:
    label = {"fix": "要修", "look": "要人看", "ok": "通過"}
    lines = [f"# 自審：{gate}（{kind}）", "", human_note(kind, gate), "",
             "上游的檢查工具原封不動執行；每支的完整輸出在同資料夾的 <名稱>.txt。", "",
             "| 檢查 | 結果 | 摘要 | 鏡頭／檔案 |", "|:--|:--|:--|:--|"]
    for x in results:
        lines.append(f"| {x.name} | {label[x.verdict]} | {x.summary} | {'、'.join(x.items[:30])} |")
    lines += ["", "重跑一支：" + "；".join(sorted({x.cmd for x in results if x.cmd}))]
    dst = folder / "out" / "review" / "qa" / f"{gate}.md"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dst


def print_summary(folder: Path, gate: str, results: list[Result]) -> None:
    mark = {"fix": "✗ 要修", "look": "△ 要人看", "ok": "✓"}
    print(f"[film_mac] 自審（{gate}）：", flush=True)
    for x in results:
        shots = ("：" + "、".join(x.items[:15]) + ("…" if len(x.items) > 15 else "")) if x.items and x.verdict != "ok" else ""
        print(f"  {mark[x.verdict]} {x.name} {x.summary}{shots}", flush=True)
    print(f"  報告：{folder / 'out' / 'review' / 'qa' / (gate + '.md')}", flush=True)
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_QA_PY_9B0C3C3F20

# media-asset-kit/scripts/film_mac_qa_tools.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_qa_tools.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_qa_tools.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_QA_TOOLS_PY_9865145952'
"""Measurements film_mac_qa.py needs that upstream asks for but ships no tool for (media-asset-kit).

  <voice venv python> film_mac_qa_tools.py tail <wav> <seconds> [<seconds> ...] [--span 3] [--floor -42]
      rap-battle review-checklist: after the kill line and after A's last line the music must not drop to silence;
      measure the 300 Hz high-passed level for `span` seconds after each time. Prints one JSON line per time:
      {"t", "min_db", "silent_s"}; silent_s counts 50 ms windows below the floor that run 0.1 s or longer.
  <H3 venv python> film_mac_qa_tools.py mouth <battle folder> [--model <yunet.onnx>]
      rap-battle video-spec: measure how much the mouth moves in every shot actually used (out/h3/timeline.json),
      so singing shots whose mouth barely moves, and reaction shots whose mouth opens, can be looked at. The mouth is
      boxed from the two mouth-corner points of the YuNet face detector the battle template already uses. Writes
      out/review/qa/mouth.json and prints one JSON line per shot: {"id", "kind", "faces": [score, ...]} (left to right).
      The score is the mean frame-to-frame change inside the mouth box (0-255 grey levels); it ranks shots, it is not
      a pass mark.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def tail(argv: list[str]) -> int:
    import numpy as np
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    span = float(argv[argv.index("--span") + 1]) if "--span" in argv else 3.0
    floor = float(argv[argv.index("--floor") + 1]) if "--floor" in argv else -42.0
    args = [a for i, a in enumerate(argv) if a not in ("--span", "--floor") and (i == 0 or argv[i - 1] not in ("--span", "--floor"))]
    x, sr = sf.read(args[0], dtype="float32", always_2d=True)
    y = sosfilt(butter(4, 300, "hp", fs=sr, output="sos"), x.mean(1))
    win = int(0.05 * sr)
    for t in (float(v) for v in args[1:]):
        seg = y[int(t * sr):int((t + span) * sr)]
        n = len(seg) // win
        if n == 0:
            print(json.dumps({"t": t, "min_db": None, "silent_s": None, "note": "beyond the end"}))
            continue
        db = 20 * np.log10(np.sqrt((seg[:n * win].reshape(n, win) ** 2).mean(1)) + 1e-9)
        quiet, run, total = db < floor, 0, 0
        for q in quiet:
            run = run + 1 if q else 0
            if run == 2:          # a run reaches 0.1 s: count both windows
                total += 2
            elif run > 2:
                total += 1
        print(json.dumps({"t": t, "min_db": round(float(db.min()), 1), "silent_s": round(total * 0.05, 2)}))
    return 0


def mouth(argv: list[str]) -> int:
    import cv2
    import numpy as np
    folder = Path(argv[0]).resolve()
    model = Path(argv[argv.index("--model") + 1]) if "--model" in argv else \
        Path(os.environ.get("AI_ROOT", "")) / "tools" / "models" / "face_detection_yunet_2023mar.onnx"
    if not model.is_file():
        print(f"ERROR no YuNet model at {model} (the battle's frames stage downloads it)", file=sys.stderr)
        return 2
    rows = json.loads((folder / "out" / "h3" / "timeline.json").read_text(encoding="utf-8"))
    cfg = json.loads((folder / "battle.json").read_text(encoding="utf-8")) if (folder / "battle.json").exists() else {}
    people = {s["id"]: max(1, len(s.get("subj") or [])) for s in cfg.get("shots", [])}
    result = []
    for r in rows:
        clip = folder / "out" / "h3" / r["id"] / "clip.mp4"
        if not clip.exists():
            continue
        cap = cv2.VideoCapture(str(clip))
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        det = cv2.FaceDetectorYN.create(str(model), "", (w, h), 0.6)
        # timeline times are film time; the clip was generated from clip_start (film time), so the used part
        # starts (start - clip_start) seconds into the clip
        first = int(round(max(0.0, float(r["start"]) - float(r.get("clip_start", r["start"]))) * fps))
        count = max(1, int(round((float(r["end"]) - float(r["start"])) * fps)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, first)
        crops: list[list] = []
        for _ in range(count):
            ok, frame = cap.read()
            if not ok:
                break
            _, faces = det.detect(frame)
            if faces is None:
                continue
            grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # the people the shot is about are the biggest faces (crowds, portraits and posters are smaller)
            keep = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[:people.get(r["id"], 1)]
            keep = [f for f in keep if f[2] >= 0.05 * w]
            boxes = []
            for f in sorted(keep, key=lambda f: f[0]):
                (rx, ry), (lx, ly) = f[10:12], f[12:14]
                mw = max(8.0, float(np.hypot(lx - rx, ly - ry)))
                cx, cy = (rx + lx) / 2, (ry + ly) / 2 + 0.1 * mw
                x0, x1 = int(max(0, cx - 0.75 * mw)), int(min(w, cx + 0.75 * mw))
                y0, y1 = int(max(0, cy - 0.6 * mw)), int(min(h, cy + 0.6 * mw))
                if x1 - x0 < 6 or y1 - y0 < 6:
                    continue
                boxes.append(cv2.resize(grey[y0:y1, x0:x1], (48, 32)).astype(np.float32))
            crops.append(boxes)
        cap.release()
        nfaces = max((len(c) for c in crops), default=0)
        scores = []
        for k in range(nfaces):   # pair faces left to right in frames where the count is the same
            seq = [c[k] for c in crops if len(c) == nfaces]
            diffs = [float(np.abs(b - a).mean()) for a, b in zip(seq, seq[1:])]
            scores.append(round(sum(diffs) / len(diffs), 2) if diffs else None)
        item = {"id": r["id"], "kind": r.get("kind", ""), "faces": scores}
        result.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
    dst = folder / "out" / "review" / "qa" / "mouth.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("tail", "mouth"):
        print(__doc__)
        sys.exit(2)
    sys.exit({"tail": tail, "mouth": mouth}[sys.argv[1]](sys.argv[2:]))
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_QA_TOOLS_PY_9865145952

# media-asset-kit/scripts/film_subs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_subs.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_subs.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_SUBS_PY_32597534AE'
#!/usr/bin/env python3
"""Subtitles and a line card for a short film made with upstream's make_film.py (media-asset-kit).

Upstream's short-film template burns its subtitles into the video (out/post/subs.ass) and writes no .srt, yet its
upload-pack skill needs youtube/<film>.srt (with the display text, not the homophones used to make the voice say a
word right), and its codex-review skill asks for a line card made from the film's own script. Both come from
out/post/edl.json, which the template's edl stage writes and its cut stage reads:

  python3 film_subs.py <film folder> [--srt <path>] [--cards <path>] [--no-names] [--force]

  --srt    default youtube/<title>.srt (title: film.json "title", else the folder name); timing follows the template's
           burned-in subtitles: from 0.05 s before the line to 0.45 s after it, never into the next line or past the
           shot's end; each line starts with the speaker's name as the burned-in subtitles do (--no-names drops it);
           an existing .srt that differs (hand-corrected for upload) is kept unless --force
  --cards  default out/review/qa/line_cards.md: shot, film time, speaker, display text and, where it differs, what
           the voice was given (the `tts` homophones), for codex-review and for checking readings
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def stamp(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def lines_of(folder: Path) -> tuple[list[dict], dict, dict]:
    edl = json.loads((folder / "out" / "post" / "edl.json").read_text(encoding="utf-8"))
    cfg = json.loads((folder / "film.json").read_text(encoding="utf-8"))
    tts = {}
    i = 0
    for s in cfg.get("shots", []):
        if s.get("line"):
            tts[f"line{i}"] = s["line"].get("tts")
            i += 1
    caps = sorted([(l, r) for r in edl["shots"] for l in r["lines"]], key=lambda x: x[0]["film_start"])
    out = []
    for k, (l, r) in enumerate(caps):
        a = l["film_start"] - 0.05
        b = l["film_end"] + 0.45
        if k + 1 < len(caps):
            b = min(b, caps[k + 1][0]["film_start"] - 0.1)
        b = min(b, r["start"] + r["dur"] - 0.04)
        out.append(dict(shot=r["id"], id=l["id"], who=l["who"], text=l["text"], tts=tts.get(l["id"]), a=a, b=max(b, a + 0.3)))
    return out, cfg, edl


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--srt", type=Path)
    ap.add_argument("--cards", type=Path)
    ap.add_argument("--no-names", action="store_true")
    ap.add_argument("--force", action="store_true", help="replace an existing .srt that differs")
    a = ap.parse_args(argv)
    folder = a.folder.expanduser().resolve()
    if not (folder / "out" / "post" / "edl.json").exists():
        print("STOP：沒有 out/post/edl.json：先跑到 edl（film_mac.py run <片> amb edl music ending cut review）。")
        return 1
    lines, cfg, _ = lines_of(folder)
    names = {k: c.get("name", k) for k, c in cfg.get("chars", {}).items()}
    srt = (a.srt or folder / "youtube" / f"{cfg.get('title') or folder.name}.srt").expanduser()
    blocks = []
    for n, x in enumerate(lines, 1):
        who = "" if a.no_names else f"{names.get(x['who'], x['who'])}："
        blocks.append(f"{n}\n{stamp(x['a'])} --> {stamp(x['b'])}\n{who}{x['text']}\n")
    text = "\n".join(blocks)
    if srt.exists() and srt.read_text(encoding="utf-8") != text and not a.force:
        print(f"STOP：{srt} 已經有不一樣的字幕（可能人改過），沒有覆蓋；要換成這次產生的加 --force，或用 --srt 寫到別的檔名。")
        return 1
    srt.parent.mkdir(parents=True, exist_ok=True)
    srt.write_text(text, encoding="utf-8")
    cards = (a.cards or folder / "out" / "review" / "qa" / "line_cards.md").expanduser()
    cards.parent.mkdir(parents=True, exist_ok=True)
    rows = ["# 台詞字卡", "", f"{folder.name}，共 {len(lines)} 句。時間是成片時間；「念法」只在配音用了同音字時才寫。", "",
            "| # | 鏡 | 時間 | 角色 | 台詞 | 念法 |", "|:--|:--|:--|:--|:--|:--|"]
    for n, x in enumerate(lines, 1):
        said = x["tts"] if x["tts"] and x["tts"] != x["text"] else ""
        rows.append(f"| {n} | {x['shot']} | {stamp(x['a'])[3:8]} | {names.get(x['who'], x['who'])} | {x['text']} | {said} |")
    cards.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"字幕 {srt}（{len(lines)} 句）\n字卡 {cards}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_SUBS_PY_32597534AE

# media-asset-kit/scripts/h3_gguf_patch.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_gguf_patch.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_gguf_patch.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_GGUF_PATCH_PY_6684438C5A'
#!/usr/bin/env python3
"""Patch ComfyUI-GGUF's loader.py so it reads unsloth's MiniMax H3 GGUF files (media-asset-kit, h3local).

unsloth/MiniMax-H3-GGUF is written in stable-diffusion.cpp style: no architecture metadata, Hugging Face tensor
names in the Qwen3-VL text encoder, and the encoder's 5D Conv3d patch embedding flattened to 4D. Stock ComfyUI-GGUF
rejects all three (found 2026-11-26), so four small changes are applied:
  1. a text encoder with no architecture but Hugging Face names loads as-is (compat "hf-names");
  2. the flattened patch embedding gets its 5D shape back;
  3. that 5D weight is handed over as a plain bfloat16 tensor (no GGML op exists for it);
  4. a stable-diffusion.cpp DiT the detection table does not list (MiniMax H3) is left to ComfyUI to detect.
Idempotent: an already patched file is left alone. When upstream changed loader.py so an anchor no longer
matches, it stops and changes nothing. Keeps the file's own line endings (it is CRLF upstream).

  python3 h3_gguf_patch.py <ComfyUI-GGUF folder>
"""
from __future__ import annotations

import sys
from pathlib import Path

MARK = "Local patch (media-asset-kit h3local)"
PATCHES = [
    ('    if arch_str in [None, "pig", "cow"]:\n',
     '    if arch_str is None and is_text_model and any(k.startswith("model.layers.") for k, _ in tensors):\n'
     f'        # {MARK}: stable-diffusion.cpp-style text encoders (unsloth/MiniMax-H3-GGUF) carry no metadata\n'
     '        # but already use Hugging Face tensor names, which ComfyUI detects on its own. Load them as-is.\n'
     '        compat = "hf-names"\n'
     '    elif arch_str in [None, "pig", "cow"]:\n'),
    ('            raise ValueError(f"This model is not currently supported - ({e})")\n',
     '            if compat != "sd.cpp":\n'
     '                raise ValueError(f"This model is not currently supported - ({e})")\n'
     f'            # {MARK}: stable-diffusion.cpp files for models this table does not list (MiniMax H3)\n'
     '            # keep ComfyUI\'s own tensor names, so let ComfyUI detect the model type.\n'
     '            arch_str = "unknown"\n'),
    ('                    while len(shape) > 2 and shape[-1] == 1:\n'
     '                        shape = shape[:-1]\n',
     '                    while len(shape) > 2 and shape[-1] == 1:\n'
     '                        shape = shape[:-1]\n'
     f'            # {MARK}: the GGUF writer flattened Qwen3-VL\'s Conv3d patch embedding\n'
     '            # (out, 3, t, h, w) to 4D (out*3, t, h, w) and kept no original shape; restore it.\n'
     '            if compat == "hf-names" and len(shape) == 4 and tensor_name.endswith("patch_embed.proj.weight") and shape[0] % 3 == 0:\n'
     '                shape = torch.Size((shape[0] // 3, 3, *shape[1:]))\n'),
    ('            state_dict[sd_key] = dequantize_tensor(state_dict[sd_key], dtype=torch.float32)\n',
     '            state_dict[sd_key] = dequantize_tensor(state_dict[sd_key], dtype=torch.float32)\n'
     f'        # {MARK}: the restored 5D Conv3d weight has no GGML op, so hand it over as a plain tensor.\n'
     '        if compat == "hf-names" and len(shape) == 5:\n'
     '            state_dict[sd_key] = dequantize_tensor(state_dict[sd_key], dtype=torch.bfloat16)\n'),
]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    path = Path(argv[0]).expanduser() / "loader.py"
    if not path.is_file():
        print(f"STOP：找不到 {path}")
        return 1
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    if MARK in text:
        print(f"RESULT patched=already file={path}")
        return 0
    missing = [i + 1 for i, (old, _new) in enumerate(PATCHES) if text.count(old) != 1]
    if missing:
        print(f"STOP：ComfyUI-GGUF 的 loader.py 已改版，第 {missing} 處修補對不上，沒有改任何東西。"
              "先看上游是否已支援 unsloth 的 H3 GGUF，再更新本修補。")
        return 1
    for old, new in PATCHES:
        text = text.replace(old, new)
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    print(f"RESULT patched=yes file={path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_GGUF_PATCH_PY_6684438C5A

# media-asset-kit/scripts/h3_local.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_local.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_local.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_LOCAL_PY_8BE0557B0B'
#!/usr/bin/env python3
"""MiniMax H3 on an Apple Silicon Mac through local ComfyUI (media-asset-kit component h3local).

Same node graph as upstream's tools/h3_shot.py (shanshiba-workflow): MiniMaxH3ReferenceToVideo with the first frame
pinned at frame 0 (MiniMaxH3AddGuide), SamplerCustomAdvanced, 24 fps, 17k+5 frames. The loaders are ComfyUI-GGUF's
(unsloth's pruned Ref2VA Q8_0 DiT and Qwen3-VL Q4_K_M text encoder), because the official int8/NVFP4 files need
NVIDIA. Default is upstream's everyday final, the DMAD 4-step LoRA (LoRA 1.0, 4 steps, euler, sigma shift video 12 /
audio 2); --full14 runs 14 res_multistep steps without it, for upstream's four exceptions: skeleton-controlled dance,
group dance, delicate tearful close-ups, Combat LoRA at full strength.

  python3 h3_local.py --first-frame first.png --prompt-file shot.txt --secs 5 --out out/h3/S1
      [--ref-image face.png ...] [--ref-audio voice.wav ...] [--size 1344 768] [--seed 42] [--full14]
      [--lora name.safetensors:1.0 ...] [--keep-server]

The prompt is upstream's official six-section Ref2VA format (subject_definitions, summary, retention_analysis,
detailed_description, overall_soundscape, non_diegetic_music): the first frame is <Picture 1>, --ref-image files are
<Picture 2>, <Picture 3>..., --ref-audio files are <Audio 1..3> (voice timbre), lines are <d>[Chinese] ...</d>.
Width and height must be multiples of 32. The ComfyUI server (127.0.0.1:8189 only) is started when it is not already
running and stopped afterwards unless --keep-server. Output: <out>/clip.mp4 and <out>/h3_meta.json.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

FPS = 24
PORT = 8189
UNET = "minimax_h3_ref2va_pruned-Q8_0.gguf"
CLIP = "qwen3vl_32b_minimax_h3-Q4_K_M.gguf"
VIDEO_VAE = "minimax_h3_video_vae_fp16.safetensors"
AUDIO_VAE = "minimax_h3_audio_vae_fp32.safetensors"
DMAD_LORA = "dmad_h3_4step_lora_critic_comfy.safetensors"
DRAFT = {"steps": 4, "sampler": "euler", "shift_video": 12.0, "shift_audio": 2.0}   # upstream h3_shot.py DRAFT


def default_home() -> Path:
    if os.environ.get("MEDIA_KIT_HOME"):
        return Path(os.environ["MEDIA_KIT_HOME"]).expanduser()
    base = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools")).expanduser()
    return base / "media-asset-kit"


def frames_for(secs: float) -> int:
    n = 0
    while 17 * n + 5 < secs * FPS:
        n += 1
    return 17 * n + 5


def api(path: str, data: dict | None = None, timeout: int = 60) -> dict:
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}",
                                 data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "{}")


def server_up() -> bool:
    try:
        api("/system_stats", timeout=5)
        return True
    except Exception:
        return False


def start_server(root: Path) -> subprocess.Popen:
    log = open(root / "comfy_server.log", "w", encoding="utf-8")
    # H3_FACEREFINE_STRICT_PATHS: ComfyUI-H3-FaceRefine's picker routes read any path a request names unless this is set;
    # with it they stay inside the ComfyUI folder (face_refine never needs more).
    env = {**os.environ, "PYTORCH_ENABLE_MPS_FALLBACK": "1", "HF_HUB_OFFLINE": "1", "H3_FACEREFINE_STRICT_PATHS": "1"}
    proc = subprocess.Popen([str(root / "venv" / "bin" / "python"), str(root / "ComfyUI" / "main.py"), "--listen",
                             "127.0.0.1", "--port", str(PORT), "--disable-auto-launch"], cwd=root, env=env,
                            stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    for _ in range(180):
        if server_up():
            return proc
        if proc.poll() is not None:
            break
        time.sleep(2)
    proc.terminate()
    sys.exit(f"STOP：ComfyUI 沒有啟動，看 {root / 'comfy_server.log'}")


def build(args, names: dict) -> tuple[dict, int]:
    length = frames_for(args.secs)
    g = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": UNET}},
        "2": {"class_type": "CLIPLoaderGGUF", "inputs": {"clip_name": CLIP, "type": "minimax"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VIDEO_VAE}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": AUDIO_VAE}},
        "5": {"class_type": "LoadImage", "inputs": {"image": names["first"]}},
        "6": {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {
            "clip": ["2", 0], "vae": ["3", 0], "audio_vae": ["4", 0], "prompt": args.prompt,
            "width": args.size[0], "height": args.size[1], "length": length, "ref_image_size": "match",
            "ref_images.ref_image_0": ["5", 0]}},
        "7": {"class_type": "RandomNoise", "inputs": {"noise_seed": args.seed}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["1", 0], "scheduler": "simple", "steps": 14,
                                                         "denoise": 1.0}},
        "40": {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["6", 0], "latent": ["6", 1], "vae": ["3", 0],
                                                              "image": ["5", 0], "frame_idx": 0}},
        "10": {"class_type": "BasicGuider", "inputs": {"model": ["1", 0], "conditioning": ["40", 0]}},
        "11": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["7", 0], "guider": ["10", 0],
                                                                  "sampler": ["8", 0], "sigmas": ["9", 0],
                                                                  "latent_image": ["6", 1]}},
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["11", 0], "vae": ["4", 0]}},
        "14": {"class_type": "CreateVideo", "inputs": {"images": ["12", 0], "audio": ["13", 0], "fps": FPS}},
        "15": {"class_type": "SaveVideo", "inputs": {"video": ["14", 0], "filename_prefix": f"h3_local/{names['tag']}",
                                                     "format": "mp4", "codec": "h264"}},
    }
    for i, name in enumerate(names["pics"], start=1):          # <Picture 2..>
        g[str(20 + i)] = {"class_type": "LoadImage", "inputs": {"image": name}}
        g["6"]["inputs"][f"ref_images.ref_image_{i}"] = [str(20 + i), 0]
    for k, name in enumerate(names["audios"]):                 # <Audio 1..3>
        g[str(32 + k)] = {"class_type": "LoadAudio", "inputs": {"audio": name}}
        g["6"]["inputs"][f"ref_audios.ref_audio_{k}"] = [str(32 + k), 0]
    model = ["1", 0]
    loras = list(args.lora) + ([] if args.full14 else [f"{DMAD_LORA}:1.0"])   # upstream order: LoRAs, then shift
    for li, spec in enumerate(loras):
        name, _, strength = spec.partition(":")
        nid = str(82 + 100 * li)
        g[nid] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": model, "lora_name": name,
                                                                  "strength_model": float(strength or 1.0)}}
        model = [nid, 0]
    if not args.full14:
        g["83"] = {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": model, "shift_video": DRAFT["shift_video"],
                                                                   "shift_audio": DRAFT["shift_audio"]}}
        model = ["83", 0]
        g["9"]["inputs"]["steps"] = DRAFT["steps"]
        g["8"]["inputs"]["sampler_name"] = DRAFT["sampler"]
    g["9"]["inputs"]["model"] = model
    g["10"]["inputs"]["model"] = model
    return g, length



SAVE_NODE = "15"   # the SaveVideo node of build()'s graph


def run_seconds(entry):
    """Execution time from ComfyUI's /history (execution_start → execution_success), not the wall clock: the wall
    clock also counts waiting behind other jobs in a shared queue (upstream docs/03: time with /history)."""
    stamps = {m[0]: m[1].get("timestamp") for m in entry.get("status", {}).get("messages", [])
              if isinstance(m, list) and len(m) == 2 and isinstance(m[1], dict)}
    a, b = stamps.get("execution_start"), stamps.get("execution_success")
    return round((b - a) / 1000) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None

def stage_tag() -> str:
    """Name for this run's files in ComfyUI/input and its SaveVideo prefix. A timestamp alone is not unique: two runs
    started in the same second would overwrite each other's first frame and audio (one shot rendered with another
    shot's inputs), and the first run's cleanup would delete the second's. Upstream h3_shot.py hit this on 2026-12-02
    and added a random suffix; same fix here."""
    return f"t{int(time.time())}_{uuid.uuid4().hex[:8]}"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", type=Path, default=default_home(), help="MEDIA_KIT_HOME")
    p.add_argument("--first-frame", type=Path, required=True, help="<Picture 1>, pinned at frame 0")
    p.add_argument("--prompt", help="prompt text (or --prompt-file)")
    p.add_argument("--prompt-file", type=Path, help="official six-section Ref2VA prompt, UTF-8")
    p.add_argument("--ref-image", type=Path, action="append", default=[], help="<Picture 2>, <Picture 3>, ...")
    p.add_argument("--ref-audio", type=Path, action="append", default=[], help="<Audio 1..3> voice timbre")
    p.add_argument("--secs", type=float, default=5.0, help="4-12 s works best (upstream)")
    p.add_argument("--size", type=int, nargs=2, default=[1344, 768], help="multiples of 32; upstream 1344 768")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--full14", action="store_true", help="14 steps without DMAD (dance, group dance, tearful close-ups, "
                                                         "Combat LoRA at full strength)")
    p.add_argument("--lora", action="append", default=[], help="extra LoRA in ComfyUI/models/loras, name:strength")
    p.add_argument("--keep-server", action="store_true", help="leave ComfyUI running for the next shot")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    root = args.home.expanduser() / "h3"
    if not (root / "venv" / "bin" / "python").exists() or not (root / "ComfyUI" / "models" / "loras" / DMAD_LORA).exists():
        print("H3 本機路線還沒裝好：media_kit.py install h3local 先列下載量，使用者同意後加 --yes。")
        return 1
    if args.size[0] % 32 or args.size[1] % 32:
        p.error("--size must be multiples of 32 (H3 latent patches), e.g. 1344 768 or 672 384")
    if args.prompt_file:
        args.prompt = args.prompt_file.read_text(encoding="utf-8").strip()
    if not args.prompt:
        p.error("give --prompt or --prompt-file")
    if len(args.ref_audio) > 3:
        p.error("the Ref2VA node takes at most 3 reference audios")
    for f in [args.first_frame, *args.ref_image, *args.ref_audio]:
        if not f.is_file():
            p.error(f"file not found: {f}")
    tag = stage_tag()
    inp = root / "ComfyUI" / "input"
    inp.mkdir(parents=True, exist_ok=True)
    names = {"tag": tag, "first": f"{tag}_first{args.first_frame.suffix}", "pics": [], "audios": []}
    shutil.copyfile(args.first_frame, inp / names["first"])
    for i, src in enumerate(args.ref_image, start=2):
        names["pics"].append(f"{tag}_pic{i}{src.suffix}")
        shutil.copyfile(src, inp / names["pics"][-1])
    for k, src in enumerate(args.ref_audio, start=1):
        names["audios"].append(f"{tag}_audio{k}{src.suffix}")
        shutil.copyfile(src, inp / names["audios"][-1])
    graph, length = build(args, names)
    proc = None if server_up() else start_server(root)
    t0 = time.time()
    try:
        pid = api("/prompt", {"prompt": graph, "client_id": str(uuid.uuid4())})["prompt_id"]
        mode = "14 steps" if args.full14 else "DMAD 4 steps"
        print(f"[queued] {length} frames {args.size[0]}x{args.size[1]} {mode}", flush=True)
        while True:
            time.sleep(10)
            hist = api(f"/history/{pid}")
            if pid in hist and (hist[pid].get("status", {}).get("completed")
                                or hist[pid].get("status", {}).get("status_str") in ("success", "error")):
                break
        entry = hist[pid]
        if entry.get("status", {}).get("status_str") != "success":
            msgs = [m for m in entry.get("status", {}).get("messages", []) if m and m[0] == "execution_error"]
            err = msgs[-1][1] if msgs else entry.get("status")
            print("STOP：H3 生成失敗：" + json.dumps(err, ensure_ascii=False)[:1500])
            return 1
        clip = None
        # only the graph's own SaveVideo node ("15"): other nodes may leave previews or mp4s of their own (upstream
        # blender-previs rule: take the result from the named Save node, never the last mp4 found)
        node = entry.get("outputs", {}).get(SAVE_NODE, {})
        for key in ("images", "gifs", "videos", "animated"):
            for item in node.get(key, []) if isinstance(node.get(key), list) else []:
                if isinstance(item, dict) and str(item.get("filename", "")).endswith(".mp4"):
                    clip = root / "ComfyUI" / "output" / item.get("subfolder", "") / item["filename"]
        if not clip or not clip.exists():
            print("STOP：找不到輸出的 mp4。")
            return 1
        args.out.mkdir(parents=True, exist_ok=True)
        shutil.move(str(clip), args.out / "clip.mp4")
        took = round(time.time() - t0)
        exec_s = run_seconds(entry)
        (args.out / "h3_meta.json").write_text(json.dumps({
            "engine": "MiniMax H3 Ref2VA pruned Q8_0 GGUF (ComfyUI, Apple Silicon)", "mode": mode,
            "loras": list(args.lora), "size": args.size, "frames": length, "secs": args.secs, "seed": args.seed,
            "first_frame": str(args.first_frame), "ref_images": [str(x) for x in args.ref_image],
            "ref_audios": [str(x) for x in args.ref_audio], "prompt": args.prompt, "seconds": took,
            "exec_seconds": exec_s,
            "made_at": dt.datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[ok] {args.out / 'clip.mp4'}  ComfyUI 執行 {exec_s}s（含排隊與載入的牆鐘 {took}s）")
        return 0
    finally:
        for f in [names["first"], *names["pics"], *names["audios"]]:
            (inp / f).unlink(missing_ok=True)
        if proc and not args.keep_server:
            proc.terminate()
            try:
                proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_LOCAL_PY_8BE0557B0B

# media-asset-kit/scripts/h3_upstream.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_upstream.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/h3_upstream.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_UPSTREAM_PY_96A129E5AD'
#!/usr/bin/env python3
"""Run upstream's own H3 tools (shanshiba-workflow tools/*.py) on an Apple Silicon Mac (media-asset-kit, h3local).

Upstream's tools (h3_shot.py, make_whitemodel.py, h3_edit.py, face_refine.py, ...) send ComfyUI API graphs built
for NVIDIA: int8/NVFP4 checkpoints in UNETLoader/CLIPLoader and the comfy-kitchen / Veda / block-sparse attention
nodes. This wrapper runs a tool unchanged and rewrites every graph it posts to /prompt on the way out:
  - a known NVIDIA checkpoint name (or any .gguf name) in UNETLoader / CLIPLoader -> the GGUF file through
    ComfyUI-GGUF's UnetLoaderGGUF / CLIPLoaderGGUF;
  - ModelAttentionBackend, VedaSparseAttention and BlockSparseAttention are dropped (their consumers get the model
    they were given), since they need NVIDIA;
  - COMFY_HOST / COMFY_DIR point at this Mac's ComfyUI (127.0.0.1:8189), which is started when it is not running;
    tools that hard-code 127.0.0.1:8188 are redirected there too.
The upstream tools live in h3/upstream (a sparse clone of the upstream repo, made by `media_kit.py install h3local`).

  python3 h3_upstream.py <tool> [tool arguments]        e.g.  h3_shot out/h3/S1/spec.json --out out/h3/S1
  python3 h3_upstream.py --list                         tools found in the upstream copy

It re-runs itself with the H3 venv's Python, because the tools need numpy, Pillow and the like.
"""
from __future__ import annotations

import io
import json
import os
import runpy
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import h3_local  # noqa: E402  (server start/stop and the default MEDIA_KIT_HOME)

GGUF_UNET = {"ref2va": "minimax_h3_ref2va_pruned-Q8_0.gguf", "fl2va": "minimax_h3_fl2va_pruned-Q8_0.gguf"}
GGUF_CLIP = "qwen3vl_32b_minimax_h3-Q4_K_M.gguf"
DROP = {"ModelAttentionBackend", "VedaSparseAttention", "BlockSparseAttention"}


def map_unet(name: str) -> str:
    if name.endswith(".gguf"):
        return name
    if "fl2va" in name or "fl2v" in name and "lora" not in name:
        return GGUF_UNET["fl2va"]
    if "ref2va" in name or name.startswith("minimax_h3_") and name.endswith((".safetensors",)):
        return GGUF_UNET["ref2va"]
    return name


def rewrite(graph: dict) -> dict:
    for node in graph.values():
        if not isinstance(node, dict):
            continue
        ct, inp = node.get("class_type"), node.get("inputs", {})
        if ct == "UNETLoader" and str(inp.get("unet_name", "")).startswith("minimax_h3"):
            node["class_type"], node["inputs"] = "UnetLoaderGGUF", {"unet_name": map_unet(inp["unet_name"])}
        elif ct == "CLIPLoader" and inp.get("type") == "minimax":
            node["class_type"], node["inputs"] = "CLIPLoaderGGUF", {"clip_name": GGUF_CLIP, "type": "minimax"}
        elif ct == "MoGeInference" and os.environ.get("H3_MOGE_REFINE"):
            inp["refine_steps"] = int(os.environ["H3_MOGE_REFINE"])   # optional override; upstream's 3 runs in ~14 s on MPS
    for nid in [k for k, v in graph.items() if isinstance(v, dict) and v.get("class_type") in DROP]:
        src = graph[nid].get("inputs", {}).get("model")
        del graph[nid]
        for node in graph.values():
            for key, val in list(node.get("inputs", {}).items()):
                if isinstance(val, list) and len(val) == 2 and str(val[0]) == nid:
                    node["inputs"][key] = src
    return graph


UPSTREAM_HOSTS = ("http://127.0.0.1:8188", "http://localhost:8188")   # face_refine, make_ming, gen_music hard-code it


def install_hook() -> None:
    real = urllib.request.urlopen
    here = f"http://127.0.0.1:{h3_local.PORT}"

    def urlopen(req, *a, **kw):
        if isinstance(req, str):
            req = urllib.request.Request(req)
        for h in UPSTREAM_HOSTS:
            if isinstance(req, urllib.request.Request) and req.full_url.startswith(h):
                req.full_url = here + req.full_url[len(h):]
        if isinstance(req, urllib.request.Request) and req.full_url.endswith("/prompt") and req.data:
            body = json.loads(req.data.decode("utf-8"))
            if isinstance(body.get("prompt"), dict):
                body["prompt"] = rewrite(body["prompt"])
                req.data = json.dumps(body).encode("utf-8")
                req.headers["Content-length"] = str(len(req.data))
        return real(req, *a, **kw)
    urllib.request.urlopen = urlopen


def main() -> int:
    home = h3_local.default_home()
    root = home / "h3"
    venv_py = root / "venv" / "bin" / "python"
    tools = root / "upstream" / "tools"
    if not venv_py.exists() or not tools.is_dir():
        print("H3 本機路線或上游工具還沒裝：media_kit.py install h3local 先列下載量，使用者同意後加 --yes。")
        return 1
    if Path(sys.executable).resolve() != venv_py.resolve():
        return subprocess.call([str(venv_py), "-I", str(Path(__file__).resolve()), *sys.argv[1:]])
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if sys.argv[1] == "--list":
        print("\n".join(sorted(p.stem for p in tools.glob("*.py"))))
        return 0
    tool = tools / (sys.argv[1] if sys.argv[1].endswith(".py") else sys.argv[1] + ".py")
    if not tool.is_file():
        print(f"上游沒有這支工具：{tool.name}（--list 看清單）")
        return 2
    os.environ.update({"COMFY_HOST": f"http://127.0.0.1:{h3_local.PORT}", "COMFY_DIR": str(root / "ComfyUI"),
                       "H3_UNET": GGUF_UNET["ref2va"], "H3_CLIP": GGUF_CLIP, "H3_ATTENTION": "pytorch",
                       "PYTORCH_ENABLE_MPS_FALLBACK": "1", "PYTHONUTF8": "1"})
    install_hook()
    proc = None if h3_local.server_up() else h3_local.start_server(root)
    sys.path.insert(0, str(tools))
    sys.argv = [str(tool), *sys.argv[2:]]
    code = 0
    try:
        runpy.run_path(str(tool), run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        if not isinstance(e.code, int) and e.code is not None:
            print(e.code)
    finally:
        if proc and os.environ.get("H3_KEEP_SERVER") != "1":
            proc.terminate()
    return code


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_H3_UPSTREAM_PY_96A129E5AD

# media-asset-kit/scripts/kie_suno.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_KIE_SUNO_PY_F12DD61D71'
#!/usr/bin/env python3
"""Kie.ai Suno song CLI (media-asset-kit skill).

Subcommands:
  save-key   store the Kie.ai API key in the local secrets folder (never printed)
  key-check  verify the key and show remaining credits (free, read-only)
  submit     lyrics + style -> one Suno task (2 versions); asks for --yes first
  replace    re-sing one window (>= 10 s) of a finished version (Kie.ai replace-section); asks for --yes first
  poll       wait for a task (submit or replace) and download its MP3 files

Standard library only, Python 3.9+, macOS / Linux / Windows.
Nothing is sent and nothing is charged unless --yes is given: submit and replace first print the
estimate and exit 3, and the agent must show it to the user before re-running.
With --yes they also need the project's TOOL_EVALUATION.md (--tool-evaluation <path>, else found above --out / the
lyrics / the task file; replace reuses the one its source task recorded) to pass video-tool-evaluation's validator
with `audio-song-generation` selected or fallback (tool_eval_gate.py), or they exit 6 before anything is sent.
A song that is no step of any video says so with --not-for-video (references/song-vocals.md: the evaluation is for
video work).

Request shape follows shanshiba-workflow's pipeline/template_battle/kie_suno.py and
suno_replace.py (MIT, (c) 2026 mathruffian-dot); rewritten for any single song instead of battle.json.
replace-section fields and the 10-second minimum follow docs.kie.ai/suno-api/replace-section.
Kie.ai is a third-party service in front of Suno, not an official Suno API. Use it only when the
user has Suno (decided 2026-11-01); see references/song-vocals.md.
"""
from __future__ import annotations

import argparse
import getpass
import http.client
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tool_eval_gate  # noqa: E402

API = "https://api.kie.ai/api/v1"
UA = "Mozilla/5.0"
# upstream note, 2026-10: one submit = 2 versions, about 12 credits; re-check on kie.ai pricing
CREDITS_PER_SUBMIT = 12
STYLE_LIMIT = 1000
EXIT_NEEDS_YES = 3
ROUTE = "audio-song-generation"
NOT_FOR_VIDEO = "not-for-video"
TAG_CHARS = re.compile(r"[A-Za-z0-9_-]+")
# File names are "<title>+<tag>_v<n>.mp3": a tag never holds "+", so the last "+" always splits title from tag.
# Not ".": Windows reserves a name like CON.<anything>, and a song may be titled that.
NAME_SEP = "+"
# Most file systems cap a name at 255 bytes; leave room for the tag, the version and the extension.
TITLE_BYTES = 150
TAG_MAX = 40
REPLACE_MIN_S = 10.0
# the replace-section docs also cap the window at half the song; enforced when the version's length is known
REPLACE_MAX_SHARE = 0.5
# The docs describe "prompt" loosely; upstream uses it as a singing direction and the lyrics field for the words.
REPLACE_PROMPT = ("Same singer, same beat, same arrangement and flow. Each line keeps its original length, "
                  "do not slow down. Every Mandarin syllable sung clearly.")
# replace-section has no line on /pricing; the Suno API page shows per-feature credits next to its playground
PRICING_URLS = ("https://kie.ai/suno-api", "https://kie.ai/pricing")


def secrets_dir() -> Path:
    home = os.environ.get("CODEX_HOME", "").strip() or str(Path.home() / ".codex")
    return Path(home).expanduser() / "secrets"


def key_path() -> Path:
    configured = os.environ.get("KIE_KEY_FILE", "").strip()
    return Path(configured).expanduser() if configured else secrets_dir() / "kie_api_key"


def load_key() -> str | None:
    value = os.environ.get("KIE_API_KEY", "").strip()
    if value:
        return value
    path = key_path()
    if path.is_file():
        return path.read_text(encoding="utf-8").strip() or None
    return None


def require_key() -> str:
    key = load_key()
    if not key:
        raise SystemExit(f"NO_KEY：找不到 Kie.ai API key（{key_path()}）。沒有 key 時：付費 Suno 方案才改走 Suno 網頁，免費方案或沒有 Suno 改走 YuE2／ACE-Step（見 references/song-vocals.md）。")
    return key


def read_clipboard() -> str:
    system = platform.system()
    if system == "Darwin":
        cmd = ["pbpaste"]
    elif system == "Windows":
        cmd = ["powershell", "-NoProfile", "-Command", "Get-Clipboard"]
    else:
        cmd = ["xclip", "-selection", "clipboard", "-o"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def clear_clipboard() -> None:
    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(["pbcopy"], input="", text=True, check=False)
        elif system == "Windows":
            subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value $null"], check=False)
        else:
            subprocess.run(["xclip", "-selection", "clipboard"], input="", text=True, check=False)
    except OSError:
        pass


def call(key: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8", "replace")
        try:
            return json.loads(raw)
        except ValueError:
            raise SystemExit(f"Kie.ai 回應不是 JSON：{raw[:200]}")
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:300]
        # 401 / 403: the key is wrong or revoked; 402: out of credits. Both are what key-check calls KEY_FAIL.
        tag = "KEY_FAIL" if err.code in (401, 402, 403) else "Kie.ai"
        raise SystemExit(f"{tag} HTTP {err.code}：{detail}")
    except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as err:
        reason = getattr(err, "reason", err)
        raise SystemExit(f"NET_FAIL 連不到 Kie.ai（{reason}）；網路恢復後再跑；submit 逾時可能已經送出，重送前先到 Kie.ai 確認沒有新任務")


def cmd_save_key(args: argparse.Namespace) -> int:
    if args.from_clipboard:
        value = "".join(read_clipboard().split())
    else:
        if not sys.stdin.isatty():
            print("save-key 需要互動式終端機；或先複製金鑰再加 --from-clipboard。", file=sys.stderr)
            return 2
        value = "".join(getpass.getpass("貼上 Kie.ai API key（不會顯示），按 Enter：").split())
    if len(value) < 20:
        print("內容不像 Kie.ai API key（太短），沒有儲存。", file=sys.stderr)
        return 1
    path = key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if platform.system() != "Windows":
        os.chmod(path.parent, 0o700)
    path.write_text(value, encoding="utf-8")
    if platform.system() != "Windows":
        os.chmod(path, 0o600)
    if args.from_clipboard:
        clear_clipboard()
    print(f"已儲存 {path}（長度 {len(value)}，權限 600）。下一步：kie_suno.py key-check")
    return 0


def cmd_key_check(args: argparse.Namespace) -> int:
    if not load_key():
        print(f"NO_KEY {key_path()}")
        return 1
    res = call(require_key(), "/chat/credit")
    if res.get("code") != 200:
        print(f"KEY_FAIL {res.get('code')} {res.get('msg')}")
        return 1
    print(f"KEY_OK credits={res.get('data')}")
    return 0


def checked_tag(tag: str) -> str:
    """The tag becomes part of a file name: refuse anything that could break the write after paying."""
    if not TAG_CHARS.fullmatch(tag):
        raise SystemExit(f"--tag 只能用英文字母、數字、底線或連字號：{tag}")
    if len(tag) > TAG_MAX:
        raise SystemExit(f"--tag 最多 {TAG_MAX} 個字元，檔名才不會超過上限：{tag}")
    return tag


def save_task(task_file: Path, task_id: str, record: dict) -> None:
    """Print the paid task id before writing, so a failed write never loses it."""
    print(f"SUBMITTED {task_id}", flush=True)
    payload = json.dumps({"taskId": task_id, **record}, ensure_ascii=False, indent=1)
    try:
        task_file.write_text(payload, encoding="utf-8")
    except OSError as err:
        # ASCII-only escapes keep this valid JSON on any stdout; safe_console() would turn an emoji into \U0001f338,
        # which json.loads rejects.
        print(json.dumps({"taskId": task_id, **record}, ensure_ascii=True, indent=1))
        raise SystemExit(f"任務已送出（taskId {task_id}），但寫不進 {task_file}：{err}。不要重送：把上面整段 JSON "
                         f"存成可寫資料夾裡的 {task_file.name}，再對它跑 poll")
    print(f"TASK_FILE {task_file}")


def safe_console(streams=None) -> None:
    """A stdout redirected to a pipe or file (how agents read it) uses the locale code page; on Windows that is
    cp950 (Big5), which cannot encode an emoji in a song title, and the crash would land between two downloads."""
    for stream in streams or (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass


def file_tag(task_file: Path) -> str:
    """The tag part of a file name, from the task file name. submit and replace always name it kie_task_<tag>.json,
    but a rescued task may have been saved by hand under another name."""
    tag = task_file.stem.removeprefix("kie_task_")
    if TAG_CHARS.fullmatch(tag) and len(tag) <= TAG_MAX:
        return tag
    return re.sub(r"[^A-Za-z0-9_-]", "_", tag)[:TAG_MAX] or "task"


def file_safe(text: str) -> str:
    """Song titles may hold characters no file name allows (/ anywhere, :*?"<>| on Windows), and long ones
    would pass the 255-byte name limit, so cut at a character boundary within TITLE_BYTES."""
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "_", text).strip(" .")
    name = name.encode("utf-8")[:TITLE_BYTES].decode("utf-8", "ignore").rstrip(" .")
    return name or "song"


def evaluation_gate(args: argparse.Namespace, starts: list[Path], what: str,
                    recorded: str = "") -> tuple[int | None, str]:
    """Before a --yes send: the project's TOOL_EVALUATION.md must pass, unless the song is no step of a video.
    `recorded` is what the source task saved (replace reuses it)."""
    explicit = args.tool_evaluation
    not_for_video = args.not_for_video or (not explicit and recorded == NOT_FOR_VIDEO)
    if not_for_video:
        if explicit:
            print("STOP：--not-for-video 和 --tool-evaluation 不能一起給；這首歌是影片的一步就拿掉 --not-for-video。")
            return 2, ""
        print("[kie_suno] 不是影片工作的一步（--not-for-video）：不查 TOOL_EVALUATION.md；是影片的一步就不能這樣送", flush=True)
        return None, NOT_FOR_VIDEO
    stop, path = tool_eval_gate.gate(explicit or recorded or None, starts, ROUTE, what)
    return stop, str(path) if path else ""


def cmd_submit(args: argparse.Namespace) -> int:
    tag = checked_tag(args.tag)
    task_file = Path(args.out) / f"kie_task_{tag}.json"
    if task_file.exists():
        raise SystemExit(f"{task_file} 已存在；換一個 --tag，避免蓋掉之前的任務紀錄")
    lyrics = Path(args.lyrics).read_text(encoding="utf-8").strip()
    style = " ".join(Path(args.style).read_text(encoding="utf-8").split())
    if len(style) > STYLE_LIMIT:
        raise SystemExit(f"風格描述 {len(style)} 字元，超過 Suno 上限 {STYLE_LIMIT}")
    if not lyrics:
        raise SystemExit("歌詞檔是空的")
    negative = " ".join(Path(args.negative).read_text(encoding="utf-8").split()) if args.negative else ""
    task_input = {
        "custom_mode": True, "instrumental": False, "model": args.model, "title": args.title,
        "lyrics": lyrics, "style": style, "negative_tags": negative,
        "vocal_gender": args.gender, "duration": args.duration,
    }
    if not args.yes:
        print(f"ESTIMATE 一次送出生 2 版，約 {CREDITS_PER_SUBMIT} 點（上游 2026-10 數字，實際以 kie.ai 為準）。"
              f"歌名「{args.title}」、{args.gender}、{args.duration} 秒、模型 {args.model}。使用者同意後加 --yes。")
        return EXIT_NEEDS_YES
    stop, evaluation = evaluation_gate(args, [Path(args.out), Path(args.lyrics)], "Kie.ai Suno 生歌")
    if stop:
        return stop
    task_file.parent.mkdir(parents=True, exist_ok=True)
    res = call(require_key(), "/jobs/createTask", {"model": "ai-music-api/generate", "input": task_input})
    if res.get("code") != 200:
        raise SystemExit(f"送出失敗：{res.get('code')} {res.get('msg')}")
    save_task(task_file, res["data"]["taskId"],
              {"input": task_input, "submitted": time.time(), "tool_evaluation": evaluation})
    return 0


def build_replace_input(source: dict, version: int, start: float, end: float,
                        swaps: list[str], part_lyrics: str, prompt: str) -> dict:
    """Turn a finished submit task file into a replace-section input; raises SystemExit on bad input.

    part_lyrics is every line sung inside the window (upstream: giving only the changed line makes the
    vocal drift to another spot); swaps change the same words in the full lyrics sent along with it.
    """
    if not (math.isfinite(start) and math.isfinite(end)):
        raise SystemExit("--start／--end 要是有限的秒數")
    if source.get("state") != "success" or not source.get("raw"):
        raise SystemExit("來源任務還沒成功下載：先對它跑 poll，看到 SAVED 再重唱")
    items = json.loads(source["raw"]["resultJson"])["data"]
    if not 1 <= version <= len(items):
        raise SystemExit(f"--version 要在 1–{len(items)} 之間（對應下載的 _v1、_v2）")
    item = items[version - 1]
    # Kie.ai takes two decimals: check the values actually sent (+ 0.0 turns a rounded -0.0 into 0.0)
    start, end = round(start, 2) + 0.0, round(end, 2) + 0.0
    if start < 0:
        raise SystemExit(f"開始秒數 {start} 不能小於 0")
    span = round(end - start, 2)
    if span < REPLACE_MIN_S:
        raise SystemExit(f"重唱範圍 {span} 秒；Kie.ai 要求至少 {REPLACE_MIN_S:g} 秒")
    length = item.get("duration")
    if isinstance(length, (int, float)) and length > 0:
        if end > length:
            raise SystemExit(f"結束 {end} 秒超過這一版的長度 {length} 秒")
        if span > length * REPLACE_MAX_SHARE:
            raise SystemExit(f"重唱範圍 {span} 秒超過整首 {length} 秒的一半，請縮小範圍")
    if not part_lyrics.strip():
        raise SystemExit("--part-lyrics 是空的：要放重唱範圍內的每一句")
    src_in = source["input"]
    full = src_in.get("full_lyrics") or src_in["lyrics"]
    for pair in swaps:
        old, sep, new = pair.partition("=")
        if not sep or not old or not new:
            raise SystemExit(f"--swap 要寫成 原句=新句：{pair}")
        count = full.count(old)
        if not count:
            raise SystemExit(f"歌詞裡找不到：{old}")
        if count > 1:
            print(f"注意：「{old}」在全曲出現 {count} 次，送出的全曲歌詞會全部換掉", file=sys.stderr)
        full = full.replace(old, new)
    other_tags = sorted({line.strip() for line in part_lyrics.splitlines()
                         if line.strip().startswith("[") and "verse" not in line.lower()})
    if other_tags:
        print(f"注意：重唱段有 {', '.join(other_tags)}；上游實測這類標籤會讓 Suno 唱慢、句子往後掉，建議整段只用 Verse 類標籤",
              file=sys.stderr)
    return {
        "task_id": source["taskId"], "audio_id": item["id"], "title": src_in["title"],
        "prompt": prompt, "tags": src_in.get("style") or src_in.get("tags", ""),
        "negative_tags": src_in.get("negative_tags", ""), "vocal_gender": src_in.get("vocal_gender", ""),
        "infill_start_s": start, "infill_end_s": end,
        "full_lyrics": full, "lyrics": part_lyrics,
    }


def cmd_replace(args: argparse.Namespace) -> int:
    tag = checked_tag(args.tag)
    source_file = Path(args.task)
    part_file = Path(args.part_lyrics)
    for path in (source_file, part_file):
        if not path.is_file():
            raise SystemExit(f"找不到檔案：{path}")
    source = json.loads(source_file.read_text(encoding="utf-8"))
    part = part_file.read_text(encoding="utf-8").strip()
    task_input = build_replace_input(source, args.version, args.start, args.end, args.swap or [], part, args.prompt)
    task_file = source_file.parent / f"kie_task_{tag}.json"
    if task_file.exists():
        raise SystemExit(f"{task_file} 已存在；換一個 --tag，避免蓋掉之前的任務紀錄")
    if not args.yes:
        print(f"ESTIMATE 局部重唱的點數本腳本不知道：先看 {PRICING_URLS[0]} 上 Replace Section 標的點數"
              f"（沒有再查 {PRICING_URLS[1]}），把數字報給使用者；兩頁都查不到就照實說價格未知（上游經驗是每次回 2 版）。"
              f"來源 {source_file.name} 第 {args.version} 版、歌曲時間 {task_input['infill_start_s']}–{task_input['infill_end_s']} 秒"
              f"（不是影片時間）。只有重唱範圍內那段能接回定稿。使用者同意後加 --yes。")
        return EXIT_NEEDS_YES
    stop, evaluation = evaluation_gate(args, [source_file], "Kie.ai Suno 局部重唱", str(source.get("tool_evaluation") or ""))
    if stop:
        return stop
    res = call(require_key(), "/jobs/createTask", {"model": "ai-music-api/replace-section", "input": task_input})
    if res.get("code") != 200:
        raise SystemExit(f"送出失敗：{res.get('code')} {res.get('msg')}")
    save_task(task_file, res["data"]["taskId"],
              {"input": task_input, "source": source_file.name, "submitted": time.time(), "tool_evaluation": evaluation})
    return 0


def cmd_poll(args: argparse.Namespace) -> int:
    task_file = Path(args.task)
    task = json.loads(task_file.read_text(encoding="utf-8"))
    key = require_key()
    deadline = time.time() + args.timeout
    while True:
        info = call(key, f"/jobs/recordInfo?taskId={task['taskId']}").get("data") or {}
        state = info.get("state")
        print(f"{task['taskId']} {state} {info.get('failMsg') or ''}", flush=True)
        if state in ("success", "fail") or time.time() > deadline:
            break
        time.sleep(args.interval)
    task.update(state=state, raw=info, files=[])
    if state == "success":
        for n, item in enumerate(json.loads(info["resultJson"])["data"], 1):
            suffix = Path(item["audio_url"].split("?")[0]).suffix or ".mp3"
            stem = f"{file_safe(task['input']['title'])}{NAME_SEP}{file_tag(task_file)}"
            dest = task_file.parent / f"{stem}_v{n}{suffix}"
            req = urllib.request.Request(item["audio_url"], headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=300) as resp:
                    audio = resp.read()
            except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as err:
                raise SystemExit(f"NET_FAIL 下載中斷（{getattr(err, 'reason', err)}）；歌已經生成，網路恢復後重跑 poll 即可，不用重送")
            try:
                dest.write_bytes(audio)
            except OSError as err:
                raise SystemExit(f"WRITE_FAIL 歌已經生成也下載了，但寫不進 {dest}（{err}）；確認資料夾可寫、空間夠，檔名太長時改短任務檔裡的 title，再重跑 poll，不用重送")
            task["files"].append(dest.name)
            print(f"SAVED {dest}", flush=True)
    task_file.write_text(json.dumps(task, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if state == "success" else 1


def add_evaluation_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--tool-evaluation", help="專案的 TOOL_EVALUATION.md（或它所在的資料夾）；沒給就往上找。只在 --yes 時檢查")
    p.add_argument("--not-for-video", action="store_true", help="這首歌不是任何影片的一步：不查 TOOL_EVALUATION.md")


def main(argv: list[str] | None = None) -> int:
    safe_console()
    parser = argparse.ArgumentParser(description="Kie.ai Suno 生歌（media-asset-kit）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("save-key", help="存 Kie.ai API key（不顯示）")
    p.add_argument("--from-clipboard", action="store_true", help="從剪貼簿讀取，存好後清空剪貼簿")
    p.set_defaults(func=cmd_save_key)

    p = sub.add_parser("key-check", help="驗證 key 並顯示剩餘點數（不扣點）")
    p.set_defaults(func=cmd_key_check)

    p = sub.add_parser("submit", help="送出一首歌（沒有 --yes 只估價）")
    p.add_argument("--lyrics", required=True, help="歌詞文字檔（UTF-8，方括號段落標籤）")
    p.add_argument("--style", required=True, help="英文曲風描述檔，1000 字元以內")
    p.add_argument("--title", required=True)
    p.add_argument("--negative", help="不要的元素描述檔（選用）")
    p.add_argument("--gender", choices=["m", "f"], required=True, help="人聲性別")
    p.add_argument("--duration", type=int, default=120, help="秒數，預設 120")
    p.add_argument("--model", default="V6")
    p.add_argument("--out", required=True, help="輸出資料夾")
    p.add_argument("--tag", default="a1", help="同一首重抽時換標籤，例如 a2")
    p.add_argument("--yes", action="store_true", help="使用者確認點數後才加")
    add_evaluation_args(p)
    p.set_defaults(func=cmd_submit)

    p = sub.add_parser("replace", help="只重唱定稿的一段（至少 10 秒；沒有 --yes 只估價）")
    p.add_argument("task", help="已經 poll 成功的 kie_task_<標籤>.json")
    p.add_argument("--version", type=int, required=True, help="定稿是第幾版（_v1＝1、_v2＝2）")
    p.add_argument("--start", type=float, required=True, help="重唱開始秒數（歌曲時間，不是影片時間）")
    p.add_argument("--end", type=float, required=True, help="重唱結束秒數，至少比開始多 10 秒")
    p.add_argument("--part-lyrics", required=True,
                   help="重唱範圍內每一句的歌詞檔（UTF-8，建議整段只用 Verse 類標籤；要改的字直接寫同音字）")
    p.add_argument("--swap", action="append", help="原句=新句：同步改送去的全曲歌詞，可重複")
    p.add_argument("--prompt", default=REPLACE_PROMPT, help="重唱段的演唱描述（英文；預設寫的是國語歌，其他語言要改）")
    p.add_argument("--tag", required=True, help="這次重唱的標籤，例如 r1")
    p.add_argument("--yes", action="store_true", help="使用者確認點數後才加")
    add_evaluation_args(p)
    p.set_defaults(func=cmd_replace)

    p = sub.add_parser("poll", help="等待任務完成並下載 MP3")
    p.add_argument("task", help="submit 或 replace 產生的 kie_task_<標籤>.json")
    p.add_argument("--interval", type=int, default=20)
    p.add_argument("--timeout", type=int, default=900)
    p.set_defaults(func=cmd_poll)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_KIE_SUNO_PY_F12DD61D71

# media-asset-kit/scripts/kie_video.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_video.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_video.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_KIE_VIDEO_PY_AFE60C7001'
#!/usr/bin/env python3
"""Paid cloud video shots through Kie.ai (media-asset-kit skill): Seedance 2.5 for the complex-action shots local H3
cannot do. Takes the same shot spec as upstream's h3_shot.py (one spec.json per shot).

  kie_video.py routes                                     the paid routes, what each needs, and whether a key is
                                                          there (the file is not opened; no network)
  kie_video.py estimate <spec.json ...> [--resolution 720p]
                                                          mode, seconds, credits and US dollars per shot (offline;
                                                          per-resolution prices from kie.ai/seedance-2-5)
  kie_video.py submit <spec.json ...> --out <dir> --dry-run
                                                          print every request that would be sent; no key, no network
  kie_video.py submit <spec.json ...> --out <dir> --yes [--tool-evaluation <TOOL_EVALUATION.md>]
                                                          upload, then create one task per shot (charged)
  kie_video.py poll --out <dir> [--timeout 3600]          needs the key; checks every 20 s until each task ends or
                                                          the timeout, downloads <dir>/<shot>.mp4, exit 1 when
                                                          some are still running (run poll again later)

--yes guards only the step that spends money: submit. Nothing is uploaded and nothing is charged unless submit gets
--yes: without it submit prints the estimate and exits 3, and the agent must show the shots, seconds and price to the
user and get a yes first. poll takes no --yes: it reads the key and goes online to ask about tasks already submitted
and to download finished clips, which charges nothing (routes, estimate and submit --dry-run never read the key or go
online). With --yes, submit also needs:
  - the Kie.ai key: KIE_API_KEY, or the file KIE_KEY_FILE, or {{CODEX_HOME}}/secrets/kie_api_key (save it with
    `kie_suno.py save-key`, check it with `kie_suno.py key-check`); missing -> NO_KEY, exit 2, nothing sent;
  - the project's TOOL_EVALUATION.md passing video-tool-evaluation's validator with the optional row
    `paid-seedance-kie` written as `selected` (a missing row counts as excluded; missing, excluded or fallback all
    stop with exit 6 and print the row to add);
  - enough Kie.ai credits for the whole batch (checked before the first upload).
A shot with dialogue needs the speaker's reference voice (audio.voice_ref or audio.fixed in the spec); only
"self_voice": true lets Seedance make up a voice. Each shot goes once: a shot already submitted is skipped, and a
failed one is not resent unless its line in tasks.json is removed.

MAGI-2 (the other paid Kie.ai route upstream mentions) has no adapter: upstream ships no code for it and its Kie.ai
documentation pages did not open on 2026-12-07, so `submit --route magi2` stops with an explanation.

Request fields follow docs.kie.ai/market/bytedance/seedance-2-5; the mode rules (reference voice vs first frame) and
the prompt layout follow shanshiba-workflow's tools/sd25_shot.py (MIT, (c) 2026 mathruffian-dot), rewritten here.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import math
import mimetypes
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kie_suno  # noqa: E402  (key location and the JSON caller, shared with the Suno route)
import tool_eval_gate  # noqa: E402

API = kie_suno.API
UPLOAD_URL = "https://kieai.redpandaai.co/api/file-stream-upload"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/128 Safari/537.36"  # Kie blocks bare clients
EXIT_NEEDS_YES = 3
EXIT_NO_ROUTE = 4
EXIT_NO_KEY = 2
CREDITS_PER_USD = 200          # kie.ai/seedance-2-5: US$0.005 a credit
ROUTES = {
    "seedance25": {
        "route_id": "paid-seedance-kie", "model": "bytedance/seedance-2-5", "adapter": True,
        # kie.ai/seedance-2-5, read 2026-12-07: per second without a reference video (this adapter never sends one)
        # 480p 28, 720p 63 (upstream measured the same), 1080p 158, 4K 251 credits. Prices change: check the page
        # before quoting and pass --credits-per-second when it differs. A resolution missing here needs that flag.
        "credits_per_second": {"480p": 28, "720p": 63, "1080p": 158, "4k": 251}, "min_s": 4, "max_s": 30,
        "pricing": ("https://kie.ai/seedance-2-5", "https://kie.ai/pricing"),
        "docs": "https://docs.kie.ai/market/bytedance/seedance-2-5",
    },
    "magi2": {
        "route_id": "paid-magi2-kie", "model": None, "adapter": False,
        "credits_per_second": None, "min_s": 4, "max_s": 30,
        "pricing": ("https://kie.ai/pricing",),
        "docs": "https://docs.kie.ai/market/magi-2/image-to-video",
        "why": ("上游只寫了做法、沒有收錄程式；Kie.ai 的 MAGI-2 文件頁 2026-12-07 打不開（404），"
                "kie.ai/pricing 也查不到它的價格，所以還沒有轉接程式。要用時先確認官方文件與價格，再補一支像 seedance25 的轉接"),
    },
}
SHE = ("girl", "woman", "she ", "her ", "mother", "female", "lady", "女")
AUDIO_MAX_MB, IMAGE_MAX_MB = 15, 30


def load(p: Path) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def shot_name(p: Path) -> str:
    p = Path(p)
    return p.parent.name if p.name == "spec.json" else p.stem


def lines(spec: dict) -> list[dict]:
    return [d for sh in spec.get("shots", []) for d in sh.get("dialogue", [])]


def voice_file(spec: dict, base: Path) -> Path | None:
    audio = spec.get("audio") or {}
    for key in ("voice_ref", "fixed"):
        ref = audio.get(key)
        if isinstance(ref, dict) and ref.get("file"):
            f = Path(ref["file"]).expanduser()
            return (f if f.is_absolute() else base / f).resolve()
    return None


def mode(spec: dict, base: Path) -> str:
    """reference (first frame as reference image + the speaker's voice), first_frame (no dialogue), self_voice
    (dialogue, the character has no reference voice and the spec says so), or BLOCKED."""
    if not lines(spec):
        return "first_frame"
    if voice_file(spec, base):
        return "reference"
    return "self_voice" if spec.get("self_voice") else "BLOCKED"


def seconds(spec: dict, route: dict) -> int:
    return max(route["min_s"], math.ceil(float(spec.get("duration", route["min_s"]))))


def _cap(s: str) -> str:
    s = (s or "").strip()
    return s[:1].upper() + s[1:]


def prompt(spec: dict, md: str) -> str:
    subjects = {x.get("key"): x for x in spec.get("subjects", [])}
    parts = []
    if md == "reference":
        ref = (spec.get("audio") or {}).get("voice_ref") or (spec.get("audio") or {}).get("fixed") or {}
        who = subjects.get(ref.get("subject")) or (subjects.get(lines(spec)[0].get("subject")) if lines(spec) else None)
        name = (who or {}).get("desc", "the speaker").split(",")[0]
        parts.append("Open on exactly the framing of image 1: the same people, room and light. Audio 1 only sets the "
                     f"voice of {name} (timbre, pitch range, Taiwanese accent); do not repeat any words from audio 1, "
                     "speak only the line written below.")
    if spec.get("style"):
        parts.append(_cap(spec["style"]) + ".")
    if spec.get("setting"):
        parts.append("Setting: " + spec["setting"] + ".")
    parts += [_cap(x.get("desc", "")) + "." for x in spec.get("subjects", []) if x.get("desc")]
    for sh in spec.get("shots", []):
        parts += [sh.get("action", ""), sh.get("camera", "")]
        for d in sh.get("dialogue", []):
            v = subjects.get(d.get("subject"), {})
            text = (v.get("desc", "") + " " + v.get("voice", "")).lower()
            pron = "She" if any(w in text for w in SHE) else "He"
            parts.append(f"{pron} says in Mandarin with a Taiwanese accent, {v.get('voice') or 'in a natural voice'}: "
                         f"「{d.get('line', '')}」 {d.get('after', '')}")
    parts += spec.get("constraints", [])
    parts.append(("Sound: " + spec["soundscape"] + " " if spec.get("soundscape") else "") + "No music.")
    return " ".join(p.strip() for p in parts if p and p.strip())


def plan_shot(path: Path, route: dict, resolution: str, rate: float) -> dict:
    """Everything about one shot that can be known offline: the request with <upload:...> where a file goes."""
    spec, base = load(path), Path(path).parent
    md = mode(spec, base)
    sec = seconds(spec, route)
    problems = []
    if md == "BLOCKED":
        problems.append("有台詞但沒有角色參考音：spec 加 audio.voice_ref；角色真的沒有參考音才寫 \"self_voice\": true")
    if sec > route["max_s"]:
        problems.append(f"{sec} 秒超過上限 {route['max_s']} 秒，拆成兩鏡")
    first = spec.get("first_frame")
    first_path = (Path(first).expanduser() if Path(first).expanduser().is_absolute() else base / first).resolve() if first else None
    if not first_path or not first_path.is_file():
        problems.append(f"找不到首幀 {first or '（spec 沒寫 first_frame）'}")
    elif first_path.stat().st_size > IMAGE_MAX_MB * 1e6:
        problems.append(f"首幀超過 {IMAGE_MAX_MB} MB")
    body = {"prompt": prompt(spec, md), "resolution": resolution, "duration": sec, "generate_audio": True}
    files = {}
    if md == "reference":
        voice = voice_file(spec, base)
        if not voice.is_file():
            problems.append(f"找不到參考音 {voice}")
        elif voice.stat().st_size > AUDIO_MAX_MB * 1e6:
            problems.append(f"參考音超過 {AUDIO_MAX_MB} MB（Kie.ai 上限，長度也要 2–30 秒）")
        w, h = (spec.get("size") or [1344, 768])[:2]
        body.update(aspect_ratio="9:16" if w < h else "16:9", omni_reference_task_type="reference",
                    reference_image_urls=[f"<upload:{first_path}>"], reference_audio_urls=[f"<upload:{voice}>"])
        files = {"reference_image_urls": first_path, "reference_audio_urls": voice}
    else:
        body.update(aspect_ratio="adaptive", first_frame_url=f"<upload:{first_path}>")
        files = {"first_frame_url": first_path}
    credits = round(sec * rate, 1)
    return {"shot": shot_name(path), "spec": str(path), "mode": md, "seconds": sec, "credits": credits,
            "usd": round(credits / CREDITS_PER_USD, 2), "problems": problems,
            "request": {"model": route["model"], "input": body}, "files": {k: str(v) for k, v in files.items()}}


def print_plan(plans: list[dict], route_name: str, rate: float) -> tuple[float, float]:
    route = ROUTES[route_name]
    credits = sum(p["credits"] for p in plans if not p["problems"])
    for p in plans:
        flag = "；".join(p["problems"]) if p["problems"] else ""
        print(f"{p['shot']:10s} {p['mode']:12s} {p['seconds']:>3d} 秒  約 {p['credits']:g} 點（US${p['usd']:.2f}）"
              + (f"  ✗ {flag}" if flag else ""))
    usd = credits / CREDITS_PER_USD
    print(f"合計約 {credits:g} 點 ≈ US${usd:.2f}（{route['model']}，每秒 {rate:g} 點、{CREDITS_PER_USD} 點≈1 美元；"
          f"送出前到 {' 或 '.join(route['pricing'])} 核對目前價格，價格不同就加 --credits-per-second）")
    return credits, usd


def upload(key: str, path: Path, tag: str) -> str:
    """Kie.ai's temporary file space (kept about a day); returns the download URL. The name is replaced with an
    ASCII tag because Kie drops non-ASCII names and same names may overwrite each other."""
    boundary = uuid.uuid4().hex
    name = f"{tag}{path.suffix.lower()}"
    ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
    head = "".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'
                   for k, v in (("uploadPath", "media-asset-kit"), ("fileName", name)))
    body = (head + f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n").encode("utf-8") + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(UPLOAD_URL, data=body, headers={
        "Authorization": f"Bearer {key}", "User-Agent": UA, "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        res = json.loads(resp.read().decode("utf-8", "replace"))
    if not res.get("success", res.get("code") == 200):
        raise SystemExit(f"上傳 {path.name} 失敗：{res}")
    return res["data"]["downloadUrl"]


def call(key: str, path: str, body: dict | None = None, query: str = "") -> dict:
    return kie_suno.call(key, path + query, body)


def load_tasks(out: Path) -> dict:
    tf = out / "tasks.json"
    return json.loads(tf.read_text(encoding="utf-8")) if tf.exists() else {}


def save_tasks(out: Path, tasks: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    tmp = out / ".tasks.json.tmp"
    tmp.write_text(json.dumps(tasks, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(out / "tasks.json")


def cmd_routes(_args) -> int:
    for name, r in ROUTES.items():
        state = "有轉接程式" if r["adapter"] else "沒有轉接程式"
        print(f"{name}：`{r['route_id']}`，需付費、需帳號（Kie.ai），{state}；文件 {r['docs']}；價格 {'、'.join(r['pricing'])}")
        if not r["adapter"]:
            print(f"  {r['why']}")
    # only whether a key is there: the file is not opened and nothing goes over the network
    have = bool(os.environ.get("KIE_API_KEY", "").strip()) or kie_suno.key_path().is_file()
    print(f"金鑰：{kie_suno.key_path()}（{'已有' if have else '還沒有'}；只看檔案在不在，不讀內容、不連網）")
    return 0


def _route(args) -> tuple[str, dict] | int:
    route = ROUTES[args.route]
    if not route["adapter"]:
        print(f"STOP：{args.route} {route['why']}。沒有送出、沒有扣款。")
        return EXIT_NO_ROUTE
    return args.route, route


def rate_for(args, route: dict) -> float | None:
    """Credits a second for the chosen resolution: --credits-per-second when given, else the route's price table.
    None (after printing why) when the table has no price for that resolution."""
    if args.credits_per_second is not None:
        return args.credits_per_second
    rate = (route["credits_per_second"] or {}).get(args.resolution)
    if rate is None:
        print(f"STOP：{args.resolution} 在價格表裡沒有每秒點數；到 {' 或 '.join(route['pricing'])} 查到後加 "
              "--credits-per-second <點數> 再跑。沒有送出、沒有扣款。")
    return rate


def positive(value: str) -> float:
    v = float(value)
    if not v > 0:
        raise argparse.ArgumentTypeError("要大於 0（官方價格頁的每秒點數）")
    return v


def cmd_estimate(args) -> int:
    got = _route(args)
    if isinstance(got, int):
        return got
    name, route = got
    rate = rate_for(args, route)
    if rate is None:
        return 2
    plans = [plan_shot(Path(p), route, args.resolution, rate) for p in args.specs]
    print_plan(plans, name, rate)
    return 1 if any(p["problems"] for p in plans) else 0


def cmd_submit(args) -> int:
    got = _route(args)
    if isinstance(got, int):
        return got
    name, route = got
    out = Path(args.out).expanduser().resolve()
    rate = rate_for(args, route)
    if rate is None:
        return 2
    tasks = load_tasks(out)
    todo = [Path(p) for p in args.specs if not tasks.get(shot_name(Path(p)), {}).get("taskId")
            and tasks.get(shot_name(Path(p)), {}).get("state") != "fail"]
    skipped = [shot_name(Path(p)) for p in args.specs if Path(p) not in todo]
    if skipped:
        print(f"已送過、不再送：{'、'.join(skipped)}（失敗的鏡要重送，先刪掉 tasks.json 裡那一鏡）")
    plans = [plan_shot(p, route, args.resolution, rate) for p in todo]
    if not plans:
        print("沒有要送的鏡。")
        return 0
    credits, usd = print_plan(plans, name, rate)
    if any(p["problems"] for p in plans):
        print("STOP：有鏡過不了送件前檢查（見上面 ✗），先修好。沒有送出、沒有扣款。")
        return 1
    if args.dry_run:
        for p in plans:
            print(f"--- {p['shot']}：POST {API}/jobs/createTask")
            print(json.dumps(p["request"], ensure_ascii=False, indent=1))
        print("DRY_RUN：只印出會送出的內容，沒有讀金鑰、沒有連網、沒有上傳、沒有扣款。")
        return 0
    if not args.yes:
        print(f"ASK：這 {len(plans)} 鏡要送 Kie.ai 的 {route['model']}，約 {credits:g} 點 ≈ US${usd:.2f}，"
              "首幀與參考音會上傳到 Kie.ai。先把這段給使用者看、取得同意，再加 --yes 重跑。沒有送出、沒有扣款。")
        return EXIT_NEEDS_YES
    key = kie_suno.load_key()
    if not key:
        print(f"NO_KEY：找不到 Kie.ai API key（{kie_suno.key_path()}，或環境變數 KIE_API_KEY）。"
              "請 Arry 到 kie.ai 註冊、儲值、建立 API key，用 kie_suno.py save-key 存好再跑。沒有送出、沒有扣款。")
        return EXIT_NO_KEY
    row = (f"| {route['route_id']} | Seedance 2.5 on Kie.ai via kie_video.py | selected | <為什麼這支片要用：哪幾鏡、H3 修不好的原因> | "
           f"<使用者同意的價格（約 {credits:g} 點≈US${usd:.2f}）、上傳首幀與參考音、不行就拆鏡不重送> |")
    stop, evaluation = tool_eval_gate.gate(args.tool_evaluation, [out] + [Path(p.get("spec")) for p in plans],
                                           route["route_id"], f"Kie.ai {route['model']}", usable=("selected",),
                                           hint=f"這是選填列，使用者同意後在 TOOL_EVALUATION.md 的表格加上（或改成）這一列：{row}")
    if stop is not None:
        return stop
    have = call(key, "/chat/credit").get("data")
    if not isinstance(have, (int, float)) or have < credits:
        print(f"STOP：Kie.ai 剩 {have} 點，這批約要 {credits:g} 點，先儲值。沒有送出、沒有扣款。")
        return 1
    tasks.setdefault("_credit_before", have)
    tasks["_tool_evaluation"] = str(evaluation)
    for p in plans:
        body = json.loads(json.dumps(p["request"]))
        safe = "".join(c if c.isascii() and (c.isalnum() or c in "_-") else "_" for c in p["shot"])
        for n, (field, local) in enumerate(p["files"].items()):
            url = upload(key, Path(local), f"{safe}_{n}_{uuid.uuid4().hex[:6]}")
            if field.endswith("urls"):
                body["input"][field] = [url]
            else:
                body["input"][field] = url
        res = call(key, "/jobs/createTask", body)
        ok = res.get("code") == 200 and (res.get("data") or {}).get("taskId")
        tasks[p["shot"]] = ({"taskId": res["data"]["taskId"], "mode": p["mode"], "seconds": p["seconds"],
                             "estimate_credits": p["credits"], "submitted": time.time()} if ok else
                            {"mode": p["mode"], "state": "fail", "failMsg": res})
        save_tasks(out, tasks)
        print(f"{p['shot']} {'SUBMITTED ' + res['data']['taskId'] if ok else '送件失敗 ' + str(res)}", flush=True)
    return 0


def cmd_poll(args) -> int:
    out = Path(args.out).expanduser().resolve()
    tasks = load_tasks(out)
    pending = {k for k, v in tasks.items() if not k.startswith("_") and v.get("taskId")
               and v.get("state") not in ("success", "fail")}
    if not pending:
        print("沒有等待中的鏡。")
        return 0
    key = kie_suno.load_key()
    if not key:
        print(f"NO_KEY：找不到 Kie.ai API key（{kie_suno.key_path()}）。")
        return EXIT_NO_KEY
    deadline = time.time() + args.timeout
    while pending and time.time() < deadline:
        for shot in sorted(pending):
            d = call(key, "/jobs/recordInfo", query=f"?taskId={tasks[shot]['taskId']}").get("data") or {}
            state = d.get("state")
            if state not in ("success", "fail"):
                continue
            tasks[shot].update(state=state, credits=d.get("creditsConsumed"), failMsg=d.get("failMsg"))
            if state == "success":
                url = json.loads(d["resultJson"])["resultUrls"][0]
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=300) as resp:
                    (out / f"{shot}.mp4").write_bytes(resp.read())
                tasks[shot]["file"] = f"{shot}.mp4"
            print(shot, state, d.get("creditsConsumed"), d.get("failMsg") or "", flush=True)
            pending.discard(shot)
        save_tasks(out, tasks)
        if pending:
            time.sleep(20)
    if pending:
        print(f"還在做：{'、'.join(sorted(pending))}；稍後再跑 poll")
        return 1
    tasks["_credit_after"] = call(key, "/chat/credit").get("data")
    save_tasks(out, tasks)
    print(f"完成；點數 {tasks.get('_credit_before')} → {tasks.get('_credit_after')}。拍好的鏡要重新聽寫台詞（Seedance 會重念）")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("routes").set_defaults(func=cmd_routes)
    for name in ("estimate", "submit"):
        p = sub.add_parser(name)
        p.add_argument("specs", nargs="+")
        p.add_argument("--route", choices=list(ROUTES), default="seedance25")
        p.add_argument("--resolution", default="720p", choices=["480p", "720p", "1080p", "4k"])
        p.add_argument("--credits-per-second", type=positive, help="the price on the model page today, if it changed")
        if name == "submit":
            p.add_argument("--out", required=True)
            p.add_argument("--dry-run", action="store_true", help="print the requests only; no key, no network")
            p.add_argument("--yes", action="store_true", help="send and pay: only after the user agreed to the shots and the "
                                                              "price (poll needs no --yes: it only checks sent tasks)")
            p.add_argument("--tool-evaluation")
        p.set_defaults(func=cmd_estimate if name == "estimate" else cmd_submit)
    p = sub.add_parser("poll", help="check tasks already submitted and download finished clips: reads the key and goes "
                                    "online, charges nothing (no --yes needed)")
    p.add_argument("--out", required=True)
    p.add_argument("--timeout", type=float, default=3600)
    p.set_defaults(func=cmd_poll)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_KIE_VIDEO_PY_AFE60C7001

# media-asset-kit/scripts/layout_sheet.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/layout_sheet.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/layout_sheet.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_LAYOUT_SHEET_PY_9FE11C9BF2'
#!/usr/bin/env python3
"""One contact sheet of Blender previs layout renders (media-asset-kit).

Upstream's blender-previs skill renders one layout image per shot and then wants them side by side in one grid, to
check that no two shots repeat the same camera and that the order reads; the make_sheet.py it mentions is not in the
upstream repository. This tiles every PNG/JPG in a folder (sorted by name) with the file name on each tile:

  python3 layout_sheet.py <layouts folder> [--out <sheet.jpg>] [--cols 4] [--width 480]

Default output: <folder>/_sheet.jpg. Needs Pillow (the shared python-tools have it: python-tools-python layout_sheet.py …).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--width", type=int, default=480)
    a = ap.parse_args(argv)
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("STOP：要 Pillow（python-tools-python layout_sheet.py …）。")
        return 2
    out = (a.out or a.folder / "_sheet.jpg").expanduser()
    files = sorted(p for p in a.folder.expanduser().iterdir()
                   if p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.resolve() != out.resolve() and not p.name.startswith("_"))
    if not files:
        print(f"STOP：{a.folder} 裡沒有布置圖（png／jpg）。")
        return 1
    tiles = []
    for f in files:
        im = Image.open(f).convert("RGB")
        im = im.resize((a.width, max(1, round(im.height * a.width / im.width))))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, a.width, 26], fill=(0, 0, 0))
        d.text((8, 6), f.stem, fill=(255, 230, 0))
        tiles.append(im)
    h = max(t.height for t in tiles)
    cols = max(1, min(a.cols, len(tiles)))
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * a.width, rows * h), (30, 30, 30))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * a.width, (i // cols) * h))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    print(f"總覽 {out}（{len(tiles)} 張）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_LAYOUT_SHEET_PY_9FE11C9BF2

# media-asset-kit/scripts/media_kit.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MEDIA_KIT_PY_144A7BD3F4'
#!/usr/bin/env python3
"""Installer and front door for the media-asset-kit skill.

Subcommands:
  detect    OS, disk, tools, and which components are installed (writes nothing)
  install   sfx | separator | blender | breezyvoice | ming | drama3 | breezetts | music3 | yue2 | acestep | qwenedit |
            qwenimage | upscale | h3local | all
            (--dry-run shows the plan; drama3, music3, yue2, acestep, qwenedit, qwenimage and upscale download about
            10-38GB each,
            so they need --yes and are never in "all")
  status    installed versions, sizes and paths, from install-state.json and live checks
  sfx       search the CC0 sound-effect library by keyword / category / length
  stems     split a song or recording into vocals and accompaniment (BS-RoFormer)
  tts       speak a line in a reference voice with BreezyVoice (Taiwanese Mandarin)
  ming      speak a line with Ming 3.0 (Apple Silicon, MLX): built-in voice, reference voice or voice design
  drama3    speak a line with Fish Audio Drama 3 (Apple Silicon, MLX, 48GB+) in a reference voice
  pron      dry run of the pronunciation swaps a TTS engine gets (pron_rules.py): prints the text the engine
            would be given, never synthesizes; --list shows the rules for one engine
  voice-design  design a character reference voice from a description with Breeze TTS 2 (Apple Silicon;
            non-commercial), one clip or every character of a local-ai-short-film film.json
  song      sing given lyrics on Apple Silicon, one take per seed: --engine yue2 (YuE2 through mlx-Yue,
            non-commercial only) or --engine acestep (ACE-Step 1.5 XL-turbo, MIT)
  score     purely instrumental film score with MiniMax Music 3 (Apple Silicon), upstream's recipe: 3 takes,
            the one with the least vocal residue wins
  song-server  status | stop the local ACE-Step API server (127.0.0.1 only)
  edit      edit an image locally with Qwen-Image-Edit-2511 (Apple Silicon, offline once installed)
  image     draw a new image from text locally with Qwen-Image 2.1 (Apple Silicon; non-commercial licence)
  upscale   upscale a video to 1080p (Apple Silicon): --shot near|medium -> Apple's built-in scaler,
            --shot wide|dance -> FlashVSR+ 2x (vpipe)

Standard library only, Python 3.9+, macOS / Linux / Windows. Runtimes live in
MEDIA_KIT_HOME (default $AGENT_DATA_HOME/media-asset-kit), which is per-machine,
re-creatable data: never put it in Google Drive, Git or Obsidian.
MiniMax H3 cloud video is a separate script: minimax_h3.py; local H3 on Apple Silicon runs through h3_local.py.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
STATE_FILE = "install-state.json"
SFX_REPO = "https://github.com/mathruffian-dot/shanshiba-workflow-32gvram-64gram.git"
BREEZY_REPO = "https://github.com/mtkresearch/BreezyVoice"
BREEZY_MODEL = "MediaTek-Research/BreezyVoice-300M"
# Only what CPU / CUDA inference loads; the TensorRT estimator, JIT zip and ttsfrd resources are skipped.
BREEZY_FILES = ["cosyvoice.yaml", "configuration.json", "llm.pt", "flow.pt", "hift.pt",
                "campplus.onnx", "speech_tokenizer_v1.onnx", "spk2info.pt"]
# BreezyVoice's Dockerfile uses Python 3.10 only for the Linux ttsfrd wheel, which this kit replaces with a
# text stub. 3.10 tops out at scipy 1.15, whose macOS wheel no longer loads on macOS 27 (dyld rejects its
# __thread_bss section); 3.12 gets current scipy and runs the same code (tested 2026-10-10).
BREEZY_PYTHON = "3.12"
# The separator pins the same interpreter: an open range (>=3.10) lets uv 0.13+ download its default 3.15
# on a machine without a matching install, before torch / onnxruntime publish 3.15 wheels; 3.12 is the tested one.
SEP_PYTHON = "3.12"
BREEZY_PACKAGES = ["torch", "torchaudio", "conformer", "diffusers", "hydra-core", "hyperpyyaml", "inflect",
                   "librosa", "lightning", "matplotlib", "omegaconf", "openai-whisper", "protobuf", "pydantic",
                   "rich", "soundfile", "opencc-python-reimplemented", "transformers", "einops", "scipy",
                   "tqdm", "requests", "huggingface_hub", "gdown", "pyarrow", "wget"]
SEP_MODEL = "model_bs_roformer_ep_317_sdr_12.9755.ckpt"
# Official UVR release first; GitHub release downloads can crawl (~40 KB/s seen 2026-10-10), so the same
# file is resumed from a Hugging Face mirror. The expected size and SHA-256 are read at install time from
# the mirror's published LFS metadata (several independent HF repos carry the identical file).
SEP_MIRROR_REPO = "Politrees/UVR_resources"
SEP_MIRROR_PATH = "models/Roformer/BandSplit/" + SEP_MODEL
SEP_MODEL_URLS = [
    "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/" + SEP_MODEL,
    f"https://huggingface.co/{SEP_MIRROR_REPO}/resolve/main/{SEP_MIRROR_PATH}",
]
SEP_YAML = "model_bs_roformer_ep_317_sdr_12.9755.yaml"
SEP_YAML_URLS = [
    "https://raw.githubusercontent.com/TRvlvr/application_data/main/mdx_model_data/mdx_c_configs/" + SEP_YAML,
    "https://github.com/nomadkaraoke/python-audio-separator/releases/download/model-configs/" + SEP_YAML,
]
# Ming 3.0 TTS on Apple Silicon: mlx-audio runs the community MLX conversion of the 0.5B model (MIT).
# The model card asks for mlx-audio 0.6.1 or later (earlier ones load it but say the wrong words);
# --upgrade always installs the newest. NVIDIA machines use the upstream make_ming.py instead.
MING_MODEL = "mlx-community/Ming-3.0-tts-0.5B-8bit"
MING_PYTHON = "3.12"
MING_PACKAGES = ["mlx-audio", "opencc-python-reimplemented", "soundfile"]
# ACE-Step 1.5 on Apple Silicon: the official repo (MIT) switches its DiT and VAE to native MLX on a Mac,
# and its 5Hz LM runs on MLX too (ACESTEP_LM_BACKEND=mlx); only the text encoder stays on MPS.
# The main package holds the VAE, text encoder, 2B turbo DiT and 1.7B LM; the XL (4B) turbo DiT is its own repo.
# The server picks and downloads an LM by memory tier on its own (it fetched the 4B LM, 7.8GB, unasked on
# 2026-11-25), so ace_song() always pins ACESTEP_LM_MODEL_PATH to an LM that is already on disk.
ACE_REPO = "https://github.com/ACE-Step/ACE-Step-1.5.git"
ACE_MAIN = "ACE-Step/Ace-Step1.5"
ACE_DIT = "acestep-v15-xl-turbo"
ACE_LM_SMALL, ACE_LM_BIG = "acestep-5Hz-lm-1.7B", "acestep-5Hz-lm-4B"
ACE_MIN_RAM_GB = 32       # XL fits without offload from ~20GB of GPU memory (upstream tier table)
ACE_BIG_LM_RAM_GB = 48    # upstream recommends the 4B LM from 24GB of GPU memory; Macs give the GPU ~2/3-3/4
ACE_HOST, ACE_PORT = "127.0.0.1", 8001
# Qwen-Image-Edit-2511 on Apple Silicon through mflux (MLX). The community q4 conversion (Apache-2.0) is ~29GB.
# mflux must be told --base-model qwen-image-edit-2511: the model card's example says qwen-image-edit, which
# runs it with the 2509 config (no zero_cond_t) and, per mflux's own source, blurs the edit or leaves it undone.
# The Lightning LoRA (Apache-2.0, 0.85GB) distils it to 4 steps: about 4x faster, but colours drift (opt-in).
QWEN_EDIT_MODEL = "mflux-community/qwen-image-edit-2511-mflux-q4"
QWEN_EDIT_BASE = "qwen-image-edit-2511"
QWEN_LIGHTNING_REPO = "lightx2v/Qwen-Image-Edit-2511-Lightning"
QWEN_LIGHTNING_FILE = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"
QWEN_PYTHON = "3.12"
QWEN_MIN_RAM_GB = 48      # peak MLX memory was 31GB at 1024x1024 (whole machine 53.7GB, 4GB swap) on 64GB
QWEN_MAX_SIDE = 1024      # larger sources are scaled down first: time grows with pixel count
# Qwen-Image 2.1 text-to-image on Apple Silicon through mflux (shares the mflux venv with qwenedit). The official
# weights (~33GB) are quantised to 8-bit at load. Qwen RESEARCH LICENSE: research and non-commercial use only.
# Upstream (shanshiba-workflow tools/gen_image.py) runs it at 50 steps with long photographer-style prompts; it
# draws character sheets and scene masters. Measured 2026-11-26: 1024x1024 at 40 steps in about 2 minutes, peak
# MLX memory 24GB on a 64GB Mac mini.
QWEN_IMAGE_MODEL = "Qwen/Qwen-Image-2.1"
QWEN_IMAGE_BASE = "qwen-image-2.1"
QWEN_IMAGE_STEPS = 50
QWEN_IMAGE_LICENSE = "Qwen RESEARCH LICENSE：只限研究與非商業使用"
# Video upscaling on Apple Silicon (decided 2026-11-26: upstream's split, with Mac tools). Near and medium shots go
# through Apple's built-in VideoToolbox super-resolution (scripts/vt_upscale.swift, compiled at install, macOS 26+;
# only 4x on an M5 Pro), the Mac stand-in for upstream's RTX VSR: quick, and it does not invent detail. Wide shots
# and dance go through FlashVSR+ turbo at 2x in vpipe (tgo-app-dev/vpipe, Apache-2.0, built from source; weights
# ruchangyao/FlashVSR_plus, Apache-2.0). In a 2026-11-26 test it was faster than upstream's FlashVSR v1.1 and kept
# closer to the picture (v1.1 sharpened the hair and moved the face). vpipe keeps its model registry (LMDB
# data.mdb) in the folder it runs from, so it always runs from flashvsr/. H3 clips are re-encoded to plain H.264
# first: VideoToolbox could not decode them and vpipe's software fallback then emitted every frame twice.
VPIPE_REPO = "https://github.com/tgo-app-dev/vpipe.git"
FLASHVSR_MODEL = "ruchangyao/FlashVSR_plus"
FLASHVSR_PIPELINE = "docs/pipelines/flashvsr-plus-upscale-1920x1088.vpipeline"
UPSCALE_MIN_RAM_GB = 32
UPSCALE_NEAR = ("near", "medium")
UPSCALE_WIDE = ("wide", "dance")
# MiniMax H3 on Apple Silicon (route B, measured 2026-11-26): ComfyUI with its native H3 nodes, ComfyUI-GGUF patched
# for unsloth's stable-diffusion.cpp-style GGUF files (scripts/h3_gguf_patch.py), the pruned Ref2VA DiT at Q8_0 and the
# Qwen3-VL text encoder at Q4_K_M (the official int8/NVFP4 files need NVIDIA), Comfy-Org's VAEs, and upstream's DMAD
# 4-step LoRA converted with upstream's own tools/dmad_lora_convert.py. scripts/h3_local.py runs one shot.
H3_COMFY_REPO = "https://github.com/Comfy-Org/ComfyUI.git"
H3_GGUF_REPO = "https://github.com/city96/ComfyUI-GGUF.git"
H3_FILES = [("unsloth/MiniMax-H3-GGUF", "minimax_h3_ref2va_pruned-Q8_0.gguf", "unet"),
            ("unsloth/MiniMax-H3-GGUF", "qwen3vl_32b_minimax_h3-Q4_K_M.gguf", "text_encoders"),
            ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_video_vae_fp16.safetensors", "vae"),
            ("Comfy-Org/MiniMax-H3", "vae/minimax_h3_audio_vae_fp32.safetensors", "vae"),
            ("ZhengmingYu/DMAD", "minimax_h3/dmad_minimax_h3_4step_lora_critic.safetensors", None)]
H3_UPSTREAM_REPO = "https://github.com/mathruffian-dot/shanshiba-workflow-32gvram-64gram.git"   # tools/ only (sparse)
H3_DMAD_COMFY = "dmad_h3_4step_lora_critic_comfy.safetensors"
H3_PYTHON = "3.12"
H3_MIN_RAM_GB = 64        # the only size it was run on; the DiT (21GB) and text encoder (18GB) load together
H3_LICENSE = ("MiniMax H3 Community License：授權排除美國、歐盟、英國、南韓（在那些地區散布或展示生成內容也一樣），"
              "公開內容要標示是 AI 生成；ComfyUI GPL-3.0、ComfyUI-GGUF Apache-2.0、DMAD LoRA 依其模型卡、上游轉檔程式 MIT")
# Fish Audio Drama 3 on Apple Silicon: mlx-audio (fish_drama3 is built in from 0.6.8) runs the community 4-bit
# MLX conversion (about 24GB). Fish Audio Community License: free under US$500k revenue a year, keep the notice
# and the watermark, never imitate a real person without consent. SGLang-Omni's Apple Silicon page asks for
# 48GB for 4-bit (32GB only fits 3-bit); one line peaked at 25.8GB of MLX memory on 2026-11-26. The venv
# (mlx-audio/venv) is shared with other mlx-audio models and never touches Ming's venv.
DRAMA3_MODEL = "mlx-community/fish-audio-drama-3-4bit"
DRAMA3_PYTHON = "3.12"
DRAMA3_PACKAGES = ["mlx-audio", "soundfile"]
DRAMA3_MIN_RAM_GB = 48
# Breeze TTS 2 on Apple Silicon: mlx-audio runs the community MLX conversion (about 7GB) in the shared venv. Upstream
# (local-ai-short-film) designs every character's reference voice with it once ("voices" stage, h3_ref mode): the
# text is the character's voice_sample, the description its voice_design, seed voice_<id> (default 7), cfg 4.
# Licence: BreezeBlue research and non-commercial licence -- the weights and everything they produce; its output
# may not be used to train other models. Measured 2026-11-26: one 7.4 s line in 14 s including the model load.
BREEZE_TTS_MODEL = "mlx-community/Breeze-TTS-2-mlx"
BREEZE_TTS_MIN_RAM_GB = 16
BREEZE_TTS_LICENSE = "Breeze TTS 2：權重與產生的聲音都只限研究與非商業使用，也不能拿產出訓練其他模型"
# MiniMax Music 3 on Apple Silicon: mlx-audio runs the community mxfp8 MLX conversion (about 14GB). Used the way
# upstream uses it (decided 2026-11-26): purely instrumental film score only (`score`), never sung songs, which
# stay on Suno -> YuE2 -> ACE-Step. Peak MLX memory 16.9GB on a 64GB Mac mini.
MUSIC3_MODEL = "mlx-community/MiniMax-Music3-mxfp8"
MUSIC3_MIN_RAM_GB = 32
# MiniMax-Music3 Community License: section 3 (commercial products show "MiniMax-Music3" in their interface;
# above US$20M yearly revenue ask MiniMax first) and use restriction 11 (anything published must be clearly
# and prominently disclosed as machine-generated, commercial or not).
MUSIC3_OBLIGATIONS = ("公開發布要清楚標示是 AI（機器）生成的音樂，不論營利與否；營利作品另要在畫面或片尾標示「MiniMax-Music3」；"
                      "年營收 2,000 萬美元以上要先取得 MiniMax 書面授權")
# YuE2 on Apple Silicon: mlx-Yue (Apache-2.0), a community MLX port of YuE2-3B, with its pre-converted weights
# (CC BY-NC 4.0: never commercial, credit YuE2). Upstream's NVIDIA recipe is ComfyUI's native YuE2 node
# (templates/song_yue2_v14: melody planning, int8 checkpoint, 10-12 seeds, 150 s ceiling); yue2_song() mirrors it
# with mode melody and the 8-bit AR. mlx-Yue refuses a model folder holding anything outside conversion.json
# (.cache/, vae/, .gitattributes), so converted/ holds hard links to exactly those files and --vae points at
# model/vae. Measured 2026-11-26 on a 64GB Mac mini: a 36 s song in 32 s, peak MLX memory 11.3GB; mlx-Yue was
# tested on 32GB Macs and up.
YUE2_REPO = "https://github.com/vanch007/mlx-Yue.git"
YUE2_MODEL = "vanch007/mlx-Yue2-3B"
YUE2_MIN_RAM_GB = 32
YUE2_TOKENS_PER_SEC = 25   # semantic tokens per second of audio (903 tokens made 36.1 s)
YUE2_LICENSE = "CC BY-NC 4.0：不能商用；署名 YuE2（m-a-p/YuE2-3B），Mac 版經 mlx-Yue（vanch007/mlx-Yue2-3B）"
# GB each component needs free before it starts (download + install + headroom)
NEEDS_GB = {"sfx": 0.1, "separator": 3, "blender": 2, "breezyvoice": 8, "ming": 3, "drama3": 28, "music3": 18,
            "yue2": 14, "acestep": 45, "qwenedit": 35, "qwenimage": 38, "upscale": 18, "breezetts": 10, "h3local": 50,
            "h3motion": 10, "h3facerefine": 26, "vcswap": 4, "loratrain": 20}
COMPONENTS = ["sfx", "separator", "blender", "breezyvoice", "ming", "drama3", "breezetts", "music3", "yue2", "acestep",
              "qwenedit", "qwenimage", "upscale", "h3local", "h3motion", "h3facerefine", "vcswap", "loratrain"]
BIG_COMPONENTS = {"drama3", "breezetts", "music3", "yue2", "acestep", "qwenedit", "qwenimage", "upscale", "h3local",
                  "h3motion", "h3facerefine", "vcswap", "loratrain"}   # need --yes and are never part of "all"


# ---------------------------------------------------------------- basics

def run(cmd: list[str], timeout: int = 60, **kw) -> str | None:
    try:
        done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, timeout=timeout, **kw)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def step(cmd: list, cwd: Path | None = None, env: dict | None = None, timeout: int = 7200) -> None:
    print("  $ " + " ".join(str(c) for c in cmd), flush=True)
    done = subprocess.run([str(c) for c in cmd], cwd=str(cwd) if cwd else None, timeout=timeout,
                          env={**os.environ, **(env or {})})
    if done.returncode != 0:
        raise SystemExit(f"STOP：指令失敗（exit {done.returncode}）：{cmd[0]} …")


def default_home() -> Path:
    env = os.environ.get("MEDIA_KIT_HOME", "").strip()
    if env:
        return Path(env).expanduser()
    data = os.environ.get("AGENT_DATA_HOME", "").strip()
    if data:
        return Path(data).expanduser() / "media-asset-kit"
    if platform.system() == "Windows" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "agent-tools" / "media-asset-kit"
    return Path.home() / ".local/share/agent-tools/media-asset-kit"


def venv_python(venv: Path) -> Path:
    return venv / ("Scripts/python.exe" if platform.system() == "Windows" else "bin/python")


def venv_bin(venv: Path, name: str) -> Path:
    return venv / ("Scripts" if platform.system() == "Windows" else "bin") / (name + (".exe" if platform.system() == "Windows" else ""))


def free_gb(path: Path) -> float:
    probe = path
    while not probe.exists():
        probe = probe.parent
    return shutil.disk_usage(str(probe)).free / 2 ** 30


def dir_size_gb(path: Path) -> float:
    total, seen = 0, set()
    for p in path.rglob("*"):
        try:
            if p.is_file() and not p.is_symlink():
                st = p.stat()
                if (st.st_dev, st.st_ino) not in seen:   # hard links (yue2/converted) count once
                    seen.add((st.st_dev, st.st_ino))
                    total += st.st_size
        except OSError:
            pass
    return round(total / 2 ** 30, 2)


def load_state(home: Path) -> dict:
    f = home / STATE_FILE
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def save_state(home: Path, component: str, info: dict) -> None:
    state = load_state(home)
    state.setdefault("skill_version", SKILL_VERSION)
    state[component] = {**info, "installed_at": dt.datetime.now().isoformat(timespec="seconds")}
    home.mkdir(parents=True, exist_ok=True)
    (home / STATE_FILE).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(urls: list[str], dest: Path, size: int | None = None, sha256: str | None = None,
          rounds: int = 4) -> None:
    """Resumable download that moves on to the next mirror when one stalls or crawls.
    Mirrors must serve the identical file, so a partial download is resumed across them;
    the file is moved into place only when size and hash match."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (size is None or dest.stat().st_size == size) and \
            (sha256 is None or sha256_of(dest) == sha256):
        return
    part = dest.with_name(dest.name + ".part")
    if dest.exists():                       # wrong size or hash: keep the bytes, resume and re-check
        dest.replace(part)
    curl = shutil.which("curl")
    for attempt in range(1, rounds + 1):
        for url in urls:
            if curl:
                # give up on a source that stays under 100 KB/s for a minute and try the next one
                subprocess.run([curl, "-fsSL", "-C", "-", "--retry", "2", "--retry-delay", "5",
                                "--speed-limit", "100000", "--speed-time", "60", "-o", str(part), url])
            else:
                have = part.stat().st_size if part.exists() else 0
                req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
                try:
                    with urllib.request.urlopen(req, timeout=120) as resp, open(part, "ab" if have else "wb") as f:
                        shutil.copyfileobj(resp, f, 1 << 20)
                except OSError as e:
                    print(f"  下載中斷（{e}）", flush=True)
            got = part.stat().st_size if part.exists() else 0
            if got and (size is None or got == size):
                if sha256 and sha256_of(part) != sha256:
                    part.unlink()
                    raise SystemExit(f"STOP：{dest.name} 的 SHA-256 不符，已刪除；重跑 install 會重新下載。")
                part.replace(dest)
                return
            print(f"  {dest.name} 已下載 {got / 2 ** 20:.0f}MB，換下一個來源續傳", flush=True)
        time.sleep(3)
    raise SystemExit(f"STOP：{dest.name} 下載不完整；重跑 install 會從斷點續傳。")


def published_lfs(repo: str, path: str) -> tuple[int | None, str | None]:
    """Size and SHA-256 that Hugging Face publishes for an LFS file (None, None if unavailable)."""
    folder, _, name = path.rpartition("/")
    url = f"https://huggingface.co/api/models/{repo}/tree/main/{folder}"
    try:
        with urllib.request.urlopen(url, timeout=60) as resp:
            for item in json.load(resp):
                if item.get("path") == path:
                    return item.get("size"), (item.get("lfs") or {}).get("oid")
    except (OSError, ValueError):
        pass
    return None, None


def remote_size(url: str) -> int | None:
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            n = resp.headers.get("Content-Length")
            return int(n) if n and n.isdigit() else None
    except OSError:
        return None


def git_head(path: Path) -> str | None:
    return run(["git", "-C", path, "rev-parse", "--short", "HEAD"])


def apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def nvidia() -> bool:
    return run(["nvidia-smi", "-L"]) is not None


def unified_memory_gb() -> float:
    out = run(["sysctl", "-n", "hw.memsize"]) if platform.system() == "Darwin" else None
    return int(out) / 2 ** 30 if out and out.isdigit() else 0.0


def hf_repo_gb(repo: str) -> float | None:
    """Published size of a Hugging Face model repo, read at install time (nothing is hard-coded)."""
    try:
        with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true", timeout=30) as r:
            data = json.load(r)
        return round(sum((s.get("size") or 0) for s in data.get("siblings", [])) / 1e9, 1)
    except Exception:
        return None


# ---------------------------------------------------------------- detection

def blender_version() -> str | None:
    candidates = [shutil.which("blender")]
    if platform.system() == "Darwin":
        candidates.append("/Applications/Blender.app/Contents/MacOS/Blender")
    if platform.system() == "Windows":
        root = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
        candidates += [str(p) for p in sorted(root.glob("Blender*/blender.exe"))]
    for c in candidates:
        if c and Path(c).exists():
            out = run([c, "--version"], timeout=60)
            if out:
                return out.splitlines()[0].strip()
    return None


def component_status(home: Path) -> dict:
    """Live checks; separator and BreezyVoice also need a finished install record, so a
    half-downloaded model or an interrupted package install never counts as installed."""
    state = load_state(home)
    sep_venv, bv, ming, ace = home / "separator" / "venv", home / "breezyvoice", home / "ming", home / "ace-step"
    sep_model = home / "separator" / "models" / SEP_MODEL
    sep_bytes = sep_model.stat().st_size if sep_model.exists() else 0
    manifest = home / "sfx" / "manifest.json"
    out = {
        "sfx": {"installed": manifest.exists(),
                "count": len(json.loads(manifest.read_text(encoding="utf-8"))) if manifest.exists() else 0,
                "path": str(home / "sfx")},
        "separator": {"installed": venv_bin(sep_venv, "audio-separator").exists()
                      and sep_bytes > 0 and sep_bytes == state.get("separator", {}).get("model_bytes"),
                      "venv": venv_bin(sep_venv, "audio-separator").exists(),
                      "model_mb": round(sep_bytes / 2 ** 20), "path": str(home / "separator")},
        "blender": {"installed": False, "version": None},
        "breezyvoice": {"installed": all((bv / "model" / f).exists() for f in BREEZY_FILES)
                        and venv_python(bv / "venv").exists() and (bv / "code" / "single_inference.py").exists()
                        and bool(state.get("breezyvoice", {}).get("smoke")),
                        "path": str(bv), "commit": git_head(bv / "code") if (bv / "code").exists() else None},
        "ming": {"installed": venv_python(ming / "venv").exists() and (ming / "model" / "model.safetensors").exists()
                 and bool(state.get("ming", {}).get("smoke")),
                 "path": str(ming), "apple_silicon": apple_silicon()},
        "acestep": {"installed": venv_bin(ace / "code" / ".venv", "acestep-api").exists()
                    and (ace / "code" / "checkpoints" / ACE_DIT).exists() and bool(ace_lm(home))
                    and bool(state.get("acestep", {}).get("smoke")),
                    "path": str(ace), "lm": ace_lm(home), "apple_silicon": apple_silicon()},
        "drama3": {"installed": venv_python(home / "mlx-audio" / "venv").exists()
                   and (home / "drama3" / "model" / "config.json").exists()
                   and bool(state.get("drama3", {}).get("smoke")),
                   "path": str(home / "drama3"), "apple_silicon": apple_silicon()},
        "breezetts": {"installed": venv_python(home / "mlx-audio" / "venv").exists()
                      and (home / "breeze-tts2" / "model" / "config.json").exists()
                      and bool(state.get("breezetts", {}).get("smoke")),
                      "path": str(home / "breeze-tts2"), "apple_silicon": apple_silicon()},
        "music3": {"installed": music3_ready(home) and bool(state.get("music3", {}).get("smoke")),
                   "path": str(home / "music3"), "apple_silicon": apple_silicon()},
        "yue2": {"installed": yue2_ready(home) and bool(state.get("yue2", {}).get("smoke")),
                 "path": str(home / "yue2"), "apple_silicon": apple_silicon(),
                 "commit": git_head(home / "yue2" / "code") if (home / "yue2" / "code").exists() else None},
        "qwenedit": {"installed": venv_bin(home / "mflux" / "venv", "mflux-generate-qwen-edit").exists()
                     and qwen_model_dir(home).joinpath("transformer").exists()
                     and bool(state.get("qwenedit", {}).get("smoke")),
                     "path": str(home / "mflux"), "lightning": qwen_lightning(home).exists(),
                     "apple_silicon": apple_silicon()},
        "h3local": {"installed": h3_ready(home) and bool(state.get("h3local", {}).get("smoke")),
                    "path": str(home / "h3"), "apple_silicon": apple_silicon(),
                    "commit": git_head(home / "h3" / "ComfyUI") if (home / "h3" / "ComfyUI").exists() else None},
        "h3motion": {"installed": h3x_ready(home, "h3motion"), "path": str(home / "h3" / "models"),
                     "apple_silicon": apple_silicon()},
        "h3facerefine": {"installed": h3x_ready(home, "h3facerefine"), "path": str(home / "h3" / "models"),
                         "apple_silicon": apple_silicon()},
        "vcswap": {"installed": vcswap_ready(home), "path": str(home / "vcswap"), "apple_silicon": apple_silicon()},
        "loratrain": {"installed": loratrain_ready(home), "path": str(aitk_dir(home)), "apple_silicon": apple_silicon()},
        "upscale": {"installed": upscale_ready(home) and bool(state.get("upscale", {}).get("smoke")),
                    "path": str(home / "flashvsr"), "apple_silicon": apple_silicon(),
                    "commit": git_head(home / "flashvsr" / "vpipe") if (home / "flashvsr" / "vpipe").exists() else None},
        "qwenimage": {"installed": venv_bin(home / "mflux" / "venv", "mflux-generate-qwen-2.1").exists()
                      and (qwen_image_dir(home) / "transformer").exists()
                      and bool(state.get("qwenimage", {}).get("smoke")),
                      "path": str(qwen_image_dir(home)), "apple_silicon": apple_silicon()},
    }
    # the upstream copy is shared: installing vcswap or h3facerefine pulls it too, so show what is on disk now,
    # not what the install record said when that component was installed
    up = home / "h3" / "upstream"
    if up.exists():
        for name in ("h3local", "vcswap"):
            out[name]["upstream"] = git_head(up)
    version = blender_version()
    out["blender"] = {"installed": bool(version), "version": version}
    return out


def cmd_detect(args: argparse.Namespace) -> int:
    home = args.home
    print("=== 環境 ===")
    print(f"作業系統：{platform.system()}（{platform.platform()}）")
    print(f"MEDIA_KIT_HOME：{home}（剩 {free_gb(home):.0f}GB）")
    tools = {t: bool(shutil.which(t)) for t in ("git", "uv", "ffmpeg", "ffprobe", "curl", "brew", "winget")}
    tools["nvidia-smi"] = nvidia()
    print("工具：" + "、".join(f"{k} {'✓' if v else '✗'}" for k, v in tools.items()))
    print("=== 元件 ===")
    for name, info in component_status(home).items():
        print(f"{name}：{'已安裝' if info['installed'] else '未安裝'}  " +
              json.dumps({k: v for k, v in info.items() if k != 'installed'}, ensure_ascii=False))
    missing = [t for t in ("git", "uv", "ffmpeg") if not tools[t]]
    if missing:
        print("缺少必要工具：" + "、".join(missing) + "（uv 與 ffmpeg 由 LazyPack Item 34 安裝）")
    return 0


# ---------------------------------------------------------------- outputs

def keep_previous(dst: Path) -> Path | None:
    """Move an existing output into _prev/ beside it (never deleted); a subfolder, so *.png / *.wav globs skip it."""
    if not dst.exists():
        return None
    folder = dst.parent / "_prev"
    folder.mkdir(exist_ok=True)
    stamp, n = time.strftime("%Y%m%d-%H%M%S"), 0
    while True:
        old = folder / f"{dst.stem}.{stamp}{f'-{n}' if n else ''}{dst.suffix}"
        if not old.exists():
            break
        n += 1
    os.replace(dst, old)
    print(f"原本的 {dst.name} 移到 {old}", flush=True)
    return old


@contextlib.contextmanager
def pending_path(dst: Path):
    """Where a new render goes before it replaces dst: the same name inside a throwaway folder beside it. The file
    must not exist (mflux never overwrites, it writes <name>_1 beside an existing file, and the old file would then
    pass for the new one), and whatever a failed run leaves goes with the folder, out of reach of *.png globs."""
    folder = Path(tempfile.mkdtemp(prefix=".new-", dir=dst.parent))
    try:
        yield folder / dst.name
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def begin_smoke(home: Path, component: str, sample: Path) -> None:
    """Remove the previous smoke output (the runners skip an existing take; a smoke test must come from this install)
    and the record that it passed, so a failed smoke test leaves the component not installed."""
    sample.unlink(missing_ok=True)
    state = load_state(home)
    if "smoke" in state.get(component, {}):
        del state[component]["smoke"]
        (home / STATE_FILE).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------- installers

def install_sfx(home: Path, dry: bool) -> dict:
    dest = home / "sfx"
    local = sorted((Path(os.environ.get("AGENT_DATA_HOME") or Path.home() / ".local/share/agent-tools")
                    / "local-ai-short-film").glob("shanshiba-workflow-*/sfx/manifest.json"))
    source = local[0].parent if local else None
    print(f"音效庫：{'從本機參考副本 ' + str(source) if source else '從 GitHub 稀疏下載 ' + SFX_REPO} → {dest}")
    if dry:
        return {}
    commit = None
    with tempfile.TemporaryDirectory() as tmp:
        if not source:
            clone = Path(tmp) / "repo"
            step(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", SFX_REPO, clone])
            step(["git", "-C", clone, "sparse-checkout", "set", "sfx"])
            source, commit = clone / "sfx", git_head(clone)
        else:
            commit = git_head(source.parent)
        manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
        for item in manifest:
            target = dest / item["file"]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / item["file"], target)
        shutil.copy2(source / "manifest.json", dest / "manifest.json")
    bad = [i["file"] for i in manifest if (dest / i["file"]).stat().st_size != i["bytes"]]
    if bad:
        raise SystemExit(f"STOP：音效檔大小和 manifest 不符：{bad[:3]}")
    print(f"音效庫完成：{len(manifest)} 個檔案，大小與 manifest 一致。")
    return {"count": len(manifest), "source_commit": commit, "license": "CC0 1.0（各檔 Freesound 出處見 manifest.json）"}


def install_separator(home: Path, dry: bool) -> dict:
    root = home / "separator"
    venv, models = root / "venv", root / "models"
    extra = "gpu" if nvidia() else "cpu"
    print(f"人聲分離：Python {SEP_PYTHON} venv {venv} → audio-separator[{extra}]＋audioread；模型 {SEP_MODEL} → {models}")
    if dry:
        return {}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    if not venv_python(venv).exists():
        step(["uv", "python", "install", SEP_PYTHON])
        step(["uv", "venv", "--python", SEP_PYTHON, venv])
    # audioread is imported by audio-separator but not declared as a dependency (seen with 0.47.0)
    step(["uv", "pip", "install", "--python", venv_python(venv), "--upgrade", f"audio-separator[{extra}]", "audioread"])
    size, digest = published_lfs(SEP_MIRROR_REPO, SEP_MIRROR_PATH)
    if digest:
        print(f"  模型的公布大小與 SHA-256 取自 Hugging Face {SEP_MIRROR_REPO}：{size} bytes，{digest[:12]}…")
    else:
        size = remote_size(SEP_MODEL_URLS[0])
        print(f"  查不到 Hugging Face 公布的雜湊，只用 GitHub 回報的大小（{size} bytes）驗證。")
    fetch(SEP_MODEL_URLS, models / SEP_MODEL, size, digest)
    fetch(SEP_YAML_URLS, models / SEP_YAML, rounds=2)
    version = run([venv_python(venv), "-c", "from importlib.metadata import version as v; print(v('audio-separator'))"])
    return {"version": version, "model": SEP_MODEL, "model_bytes": (models / SEP_MODEL).stat().st_size, "extra": extra}


def install_blender(home: Path, dry: bool) -> dict:
    existing = blender_version()
    system = platform.system()
    if existing:
        print(f"Blender 已安裝：{existing}（之後由每週更新或系統套件管理員更新）")
        return {"version": existing, "method": "existing"}
    if system == "Darwin" and shutil.which("brew"):
        cmd = ["brew", "install", "--cask", "blender"]
    elif system == "Windows" and shutil.which("winget"):
        cmd = ["winget", "install", "--id", "BlenderFoundation.Blender", "-e", "--accept-source-agreements"]
    else:
        raise SystemExit("STOP：這台沒有 brew／winget；Linux 請用發行版的套件管理員或 blender.org 官方安裝檔，裝好再跑 status。")
    print("Blender：" + " ".join(cmd))
    if dry:
        return {}
    step(cmd)
    return {"version": blender_version(), "method": cmd[0]}


def write_text_stub(code: Path) -> Path:
    """Pass-through stand-in for WeTextProcessing (pynini is hard to install off Linux)."""
    stub = code.parent / "textstub"
    body = ('"""Pass-through text normaliser used instead of WeTextProcessing; numbers are spelled out by\n'
            'breezyvoice_tts.py, everything else must already be written the way it should be read."""\n\n\n'
            "class Normalizer:\n    def __init__(self, *args, **kwargs):\n        pass\n\n"
            "    def normalize(self, text):\n        return text\n")
    for lang in ("chinese", "english"):
        d = stub / "tn" / lang
        d.mkdir(parents=True, exist_ok=True)
        (d / "__init__.py").write_text("", encoding="utf-8")
        (d / "normalizer.py").write_text(body, encoding="utf-8")
    (stub / "tn" / "__init__.py").write_text("", encoding="utf-8")
    return stub


def install_breezyvoice(home: Path, dry: bool) -> dict:
    root = home / "breezyvoice"
    code, venv, model = root / "code", root / "venv", root / "model"
    ort = "onnxruntime-gpu" if nvidia() else "onnxruntime"
    print(f"BreezyVoice：{BREEZY_REPO}（預設分支）→ {code}；Python {BREEZY_PYTHON} venv；{ort}；"
          f"模型 {BREEZY_MODEL}（{len(BREEZY_FILES)} 檔約 2.3GB）→ {model}")
    if dry:
        return {}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    if (code / ".git").exists():
        step(["git", "-C", code, "pull", "--ff-only"])
        step(["git", "-C", code, "submodule", "update", "--init", "--recursive", "--depth", "1"])
    else:
        step(["git", "clone", "--depth", "1", "--recurse-submodules", "--shallow-submodules", BREEZY_REPO, code])
    step(["uv", "python", "install", BREEZY_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", BREEZY_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade", ort] + BREEZY_PACKAGES)
    # g2pw pins a transformers release that no longer builds; its runtime works with the current one
    step(["uv", "pip", "install", "--python", py, "--upgrade", "--no-deps", "g2pw"])
    step([py, "-c", ("from huggingface_hub import snapshot_download as s; "
                     f"s({BREEZY_MODEL!r}, local_dir={str(model)!r}, allow_patterns={BREEZY_FILES!r})")])
    write_text_stub(code)
    info = {"commit": git_head(code), "python": BREEZY_PYTHON, "onnxruntime": ort,
            "torch": run([py, "-c", "import torch; print(torch.__version__)"])}
    print("BreezyVoice 試念一句（第一次會下載 g2pW 注音模型約 600MB，CPU 可能要幾分鐘）…", flush=True)
    sample = home / "breezyvoice" / "smoke" / "smoke.wav"
    begin_smoke(home, "breezyvoice", sample)
    rc = tts(home, text="今天天氣真好，我們去公園散步。", ref_audio=str(code / "data" / "example.wav"),
             ref_text=EXAMPLE_REF_TEXT, out=str(sample), seeds=1)
    if rc != 0 or not sample.exists():
        raise SystemExit("STOP：BreezyVoice 試念失敗；看上面的錯誤訊息。")
    info["smoke"] = str(sample)
    return info


EXAMPLE_REF_TEXT = ("在密碼學中，加密是將明文資訊改變為難以讀取的密文內容，使之不可讀的方法。"
                    "只有擁有解密方法的對象,經由解密過程才能將密文還原為正常可讀的內容。")
def install_ming(home: Path, dry: bool) -> dict:
    root = home / "ming"
    venv, model = root / "venv", root / "model"
    print(f"Ming 3.0：Python {MING_PYTHON} venv（{'、'.join(MING_PACKAGES)}，裝最新版）；"
          f"模型 {MING_MODEL}（約 1.5GB）→ {model}")
    if dry:
        return {}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", MING_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", MING_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade"] + MING_PACKAGES)
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({MING_MODEL!r}, local_dir={str(model)!r})"])
    info = {"model": MING_MODEL, "python": MING_PYTHON,
            "mlx_audio": run([py, "-c", "import importlib.metadata as m; print(m.version('mlx-audio'))"])}
    print("Ming 試念一句（內建聲音 灵小柔）…", flush=True)
    sample = root / "smoke" / "smoke.wav"
    if ming(home, text="今天天氣真好，我們去公園散步。", out=str(sample), voice="灵小柔") != 0 or not sample.exists():
        raise SystemExit("STOP：Ming 試念失敗；看上面的錯誤訊息。")
    info["smoke"] = str(sample)
    return info


def install_drama3(home: Path, dry: bool) -> dict:
    root, venv = home / "drama3", home / "mlx-audio" / "venv"
    model = root / "model"
    ram = unified_memory_gb()
    gb = hf_repo_gb(DRAMA3_MODEL)
    here = (model / "config.json").exists()
    print(f"Fish Audio Drama 3：Python {DRAMA3_PYTHON} venv {venv}（{'、'.join(DRAMA3_PACKAGES)}，裝最新版；"
          f"和其他 mlx-audio 模型共用，不動 Ming 的 venv）；模型 {DRAMA3_MODEL}"
          f"（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對' if here else ''}）→ {model}；"
          f"統一記憶體 {ram:.0f}GB")
    total = 0 if here or gb is None else gb
    print(f"  這次要下載約 {total:.1f}GB；授權：mlx-audio MIT，Drama 3 是 Fish Audio Community License"
          "（年營收 50 萬美元以下可商用，要保留授權聲明與浮水印，不得未經同意模仿真人）。")
    if ram < DRAMA3_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {DRAMA3_MIN_RAM_GB}GB；4-bit 版一句話峰值約 26GB"
                         "（32GB 的 Mac 只放得下 3-bit，不在本流程內）。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", DRAMA3_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", DRAMA3_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade"] + DRAMA3_PACKAGES)
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({DRAMA3_MODEL!r}, local_dir={str(model)!r})"])
    info = {"model": DRAMA3_MODEL, "python": DRAMA3_PYTHON, "venv": str(venv), "memory_gb": round(ram),
            "mlx_audio": run([py, "-c", "import importlib.metadata as m; print(m.version('mlx-audio'))"])}
    print("Drama 3 試念一句（沒有參考音，聲音每次都不同）…", flush=True)
    sample = root / "smoke" / "smoke.wav"
    if drama3(home, text="今天天氣真好，我們去公園散步。", out=str(sample)) != 0 or not sample.exists():
        raise SystemExit("STOP：Drama 3 試念失敗；看上面的錯誤訊息。")
    info["smoke"] = str(sample)
    return info


def install_breezetts(home: Path, dry: bool) -> dict:
    root, venv = home / "breeze-tts2", home / "mlx-audio" / "venv"
    model = root / "model"
    ram = unified_memory_gb()
    gb = hf_repo_gb(BREEZE_TTS_MODEL)
    here = (model / "config.json").exists()
    print(f"Breeze TTS 2：Python {DRAMA3_PYTHON} venv {venv}（{'、'.join(DRAMA3_PACKAGES)}，裝最新版；和其他 mlx-audio 模型共用）；"
          f"模型 {BREEZE_TTS_MODEL}（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對' if here else ''}）→ {model}；"
          f"統一記憶體 {ram:.0f}GB")
    total = 0 if here or gb is None else gb
    print(f"  這次要下載約 {total:.1f}GB；授權：mlx-audio MIT，{BREEZE_TTS_LICENSE}。")
    if ram < BREEZE_TTS_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {BREEZE_TTS_MIN_RAM_GB}GB。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", DRAMA3_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", DRAMA3_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade"] + DRAMA3_PACKAGES)
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({BREEZE_TTS_MODEL!r}, local_dir={str(model)!r})"])
    info = {"model": BREEZE_TTS_MODEL, "venv": str(venv), "memory_gb": round(ram),
            "mlx_audio": run([py, "-c", "import importlib.metadata as m; print(m.version('mlx-audio'))"])}
    print("Breeze TTS 2 試做一句（用文字描述設計聲音）…", flush=True)
    sample = root / "smoke" / "smoke.wav"
    begin_smoke(home, "breezetts", sample)
    if voice_design(home, description="A friendly young Taiwanese woman speaking Taiwanese Mandarin, warm and clear.",
                    text="大家好，今天天氣真好。", out=str(sample)) != 0 or not sample.exists():
        raise SystemExit("STOP：Breeze TTS 2 試做失敗；看上面的錯誤訊息。")
    info["smoke"] = str(sample)
    return info


def install_music3(home: Path, dry: bool) -> dict:
    root, venv = home / "music3", home / "mlx-audio" / "venv"
    model = root / "model"
    ram = unified_memory_gb()
    gb = hf_repo_gb(MUSIC3_MODEL)
    here = (model / "config.json").exists()
    print(f"MiniMax Music 3：Python {DRAMA3_PYTHON} venv {venv}（{'、'.join(DRAMA3_PACKAGES)}，裝最新版；"
          f"和其他 mlx-audio 模型共用）；模型 {MUSIC3_MODEL}"
          f"（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對' if here else ''}）→ {model}；"
          f"統一記憶體 {ram:.0f}GB")
    total = 0 if here or gb is None else gb
    print(f"  這次要下載約 {total:.1f}GB；授權：mlx-audio MIT，Music 3 是 MiniMax-Music3 Community License"
          f"（{MUSIC3_OBLIGATIONS}）。只用來做純器樂配樂。")
    if ram < MUSIC3_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {MUSIC3_MIN_RAM_GB}GB；上游實測峰值約 18–19GB。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", DRAMA3_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", DRAMA3_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade"] + DRAMA3_PACKAGES)
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({MUSIC3_MODEL!r}, local_dir={str(model)!r})"])
    info = {"model": MUSIC3_MODEL, "venv": str(venv), "memory_gb": round(ram),
            "mlx_audio": run([py, "-c", "import importlib.metadata as m; print(m.version('mlx-audio'))"])}
    print("Music 3 試做 10 秒純器樂（第一次要載入模型）…", flush=True)
    smoke = root / "smoke"
    takes = music3_run(home, caption="Genre: short cheerful piano jingle, purely instrumental film score.\n" + SCORE_NO_VOCALS,
                       lyrics=SCORE_LYRICS, secs=10, seeds=[1], out=smoke, name="smoke")
    if not any(t.get("ok") for t in takes) or not (smoke / "smoke_s1.wav").exists():
        raise SystemExit("STOP：Music 3 試做失敗；看上面的錯誤訊息。")
    info["smoke"] = str(smoke / "smoke_s1.wav")
    return info


def yue2_link(model: Path, conv: Path) -> int:
    """Make converted/ hold hard links to exactly the files conversion.json lists (and conversion.json itself);
    anything else there, such as a file a newer release dropped, is removed because mlx-Yue rejects it."""
    want = set(json.loads((model / "conversion.json").read_text(encoding="utf-8"))["files"]) | {"conversion.json"}
    conv.mkdir(parents=True, exist_ok=True)
    for f in sorted(want):
        src, dst = model / f, conv / f
        if not src.exists():
            raise SystemExit(f"STOP：YuE2 權重少了 {f}；重跑 media_kit.py install yue2 --yes 補下載。")
        if dst.exists() and os.stat(dst).st_ino == os.stat(src).st_ino:
            continue
        if dst.exists():
            dst.unlink()
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.link(src, dst)
    for p in sorted(conv.rglob("*"), reverse=True):   # this folder is ours: links only
        rel = p.relative_to(conv).as_posix()
        if p.is_file() and rel not in want:
            p.unlink()
        elif p.is_dir() and not any(p.iterdir()):
            p.rmdir()
    return len(want)


def install_yue2(home: Path, dry: bool) -> dict:
    root = home / "yue2"
    code, model, conv = root / "code", root / "model", root / "converted"
    ram = unified_memory_gb()
    gb = hf_repo_gb(YUE2_MODEL)
    here = (model / "conversion.json").exists()
    print(f"YuE2（mlx-Yue）：{YUE2_REPO}（預設分支）→ {code}；uv sync --frozen --no-dev 建 .venv（照上游鎖檔，不含開發套件）；"
          f"權重 {YUE2_MODEL}（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對、補缺檔' if here else ''}）"
          f"→ {model}；統一記憶體 {ram:.0f}GB")
    total = 0 if here or gb is None else gb
    print(f"  這次要下載約 {total:.1f}GB（另加 .venv 約 1GB）；授權：mlx-Yue 程式 Apache-2.0，YuE2 權重 {YUE2_LICENSE}。")
    if ram < YUE2_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {YUE2_MIN_RAM_GB}GB；mlx-Yue 只在 32GB 以上的 Mac 實測過。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    if (code / ".git").exists():
        step(["git", "-C", code, "pull", "--ff-only"])
    else:
        step(["git", "clone", YUE2_REPO, code])
    step(["uv", "sync", "--frozen", "--no-dev"], cwd=code)
    py = venv_python(code / ".venv")
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({YUE2_MODEL!r}, local_dir={str(model)!r})"])
    linked = yue2_link(model, conv)
    info = {"commit": git_head(code), "model": YUE2_MODEL, "linked_files": linked, "memory_gb": round(ram)}
    print("YuE2 試唱 15 秒（melody 規劃，約 1 分鐘）…", flush=True)
    smoke = root / "smoke"
    rc = yue2_song(home, lyrics="[Verse]\n今天天氣真好\n我們一起去散步", style="Mandarin, pop, acoustic guitar, warm female vocal, 100 BPM",
                   secs=15, out=str(smoke), name="smoke", seeds=1, seed=42)
    sample = smoke / "smoke_s42.flac"
    if rc != 0 or not sample.exists():
        raise SystemExit("STOP：YuE2 試唱失敗；看上面的錯誤與 yue2/smoke/.yue2-runs 裡的 log。")
    info["smoke"] = str(sample)
    return info


def install_acestep(home: Path, dry: bool) -> dict:
    root = home / "ace-step"
    code, ck = root / "code", root / "code" / "checkpoints"
    ram = unified_memory_gb()
    big = ram >= ACE_BIG_LM_RAM_GB
    lm = ACE_LM_BIG if big else ACE_LM_SMALL
    # (repo, local_dir, marker that shows it is already on disk)
    repos = [(ACE_MAIN, ck, ck / "vae"), (f"ACE-Step/{ACE_DIT}", ck / ACE_DIT, ck / ACE_DIT)]
    if big:
        repos.append((f"ACE-Step/{ACE_LM_BIG}", ck / ACE_LM_BIG, ck / ACE_LM_BIG))
    print(f"ACE-Step 1.5：{ACE_REPO}（預設分支）→ {code}；uv sync 建 .venv（照上游鎖檔）；"
          f"統一記憶體 {ram:.0f}GB → DiT {ACE_DIT}、LM {lm}")
    total = 0.0
    for repo, _dest, marker in repos:
        gb = hf_repo_gb(repo)
        here = marker.exists()
        total += 0 if here or gb is None else gb
        print(f"  {repo}：{'查不到大小' if gb is None else f'{gb}GB'}" + ("（已在本機，只核對、補缺檔）" if here else ""))
    print(f"  這次要下載約 {total:.1f}GB（另加 .venv 約 1–2GB）；授權：程式與以上模型都是 MIT。")
    if ram < ACE_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {ACE_MIN_RAM_GB}GB；XL 模型在 Mac 上不做 offload 或量化，裝了也跑不動。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    if (code / ".git").exists():
        step(["git", "-C", code, "pull", "--ff-only"])
    else:
        step(["git", "clone", ACE_REPO, code])
    step(["uv", "sync"], cwd=code)
    py = venv_python(code / ".venv")
    for repo, dest, _marker in repos:
        step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({repo!r}, local_dir={str(dest)!r})"])
    info = {"commit": git_head(code), "dit": ACE_DIT, "lm": lm, "memory_gb": round(ram)}
    print("ACE-Step 試唱 15 秒（第一次要載入模型，約 1–2 分鐘）…", flush=True)
    smoke = root / "smoke"
    rc = ace_song(home, lyrics="[verse]\n今天天氣真好\n我們一起去散步", style="Mandarin pop, female vocal, acoustic guitar",
                  secs=15, out=str(smoke), name="smoke", seeds=1, seed=42)
    sample = smoke / "smoke_s42.wav"
    if rc != 0 or not sample.exists():
        raise SystemExit("STOP：ACE-Step 試唱失敗；看上面的錯誤與 ace-step/server.log。")
    info["smoke"] = str(sample)
    return info


def qwen_model_dir(home: Path) -> Path:
    return home / "mflux" / "models" / QWEN_EDIT_MODEL.split("/")[-1]


def qwen_lightning(home: Path) -> Path:
    return home / "mflux" / "models" / "lightning" / QWEN_LIGHTNING_FILE


def install_qwenedit(home: Path, dry: bool) -> dict:
    root = home / "mflux"
    venv, model = root / "venv", qwen_model_dir(home)
    ram = unified_memory_gb()
    gb = hf_repo_gb(QWEN_EDIT_MODEL)
    here = (model / "transformer").exists()
    lgb = 0.85   # the 4-step bf16 LoRA; the repo also holds 20GB fp8 checkpoints that are not downloaded
    print(f"本機改圖：Python {QWEN_PYTHON} venv（mflux，裝最新版）；模型 {QWEN_EDIT_MODEL}"
          f"（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對' if here else ''}）→ {model}；"
          f"加速 LoRA {QWEN_LIGHTNING_REPO}/{QWEN_LIGHTNING_FILE}（約 {lgb}GB"
          f"{'，已在本機' if qwen_lightning(home).exists() else ''}）；統一記憶體 {ram:.0f}GB")
    total = (0 if here or gb is None else gb) + (0 if qwen_lightning(home).exists() else lgb)
    print(f"  這次要下載約 {total:.1f}GB；授權：mflux MIT，模型與 LoRA 都是 Apache-2.0。")
    if ram < QWEN_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {QWEN_MIN_RAM_GB}GB；1024×1024 實測峰值約 31GB，會嚴重用到 swap。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", QWEN_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", QWEN_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade", "mflux"])
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({QWEN_EDIT_MODEL!r}, local_dir={str(model)!r})"])
    step([py, "-c", ("from huggingface_hub import hf_hub_download as d; "
                     f"d({QWEN_LIGHTNING_REPO!r}, {QWEN_LIGHTNING_FILE!r}, local_dir={str(qwen_lightning(home).parent)!r})")])
    info = {"model": QWEN_EDIT_MODEL, "base_model": QWEN_EDIT_BASE, "lightning": QWEN_LIGHTNING_FILE,
            "mflux": run([py, "-c", "import importlib.metadata as m; print(m.version('mflux'))"]), "memory_gb": round(ram)}
    print("本機改圖試做一張 512×512（4 步）…", flush=True)
    smoke = root / "smoke"
    smoke.mkdir(parents=True, exist_ok=True)
    src = smoke / "smoke_input.png"
    # a plain test card made with sips from a system wallpaper is not guaranteed to exist; draw one with stdlib
    write_test_png(src, 512, 512)
    rc = edit(home, images=[str(src)], prompt="在畫面正中央畫一個紅色的圓形", out=str(smoke / "smoke_edit.png"),
              fast=True, seed=42)
    if rc != 0 or not (smoke / "smoke_edit.png").exists():
        raise SystemExit("STOP：本機改圖試做失敗；看上面的錯誤訊息。")
    info["smoke"] = str(smoke / "smoke_edit.png")
    return info


def qwen_image_dir(home: Path) -> Path:
    return home / "mflux" / "models" / "qwen-image-2.1"


def install_qwenimage(home: Path, dry: bool) -> dict:
    root = home / "mflux"
    venv, model = root / "venv", qwen_image_dir(home)
    ram = unified_memory_gb()
    gb = hf_repo_gb(QWEN_IMAGE_MODEL)
    here = (model / "transformer").exists()
    print(f"本機生圖：Python {QWEN_PYTHON} venv（mflux，裝最新版；和本機改圖共用）；模型 {QWEN_IMAGE_MODEL}"
          f"（{'查不到大小' if gb is None else f'{gb}GB'}{'，已在本機，只核對' if here else ''}）→ {model}；統一記憶體 {ram:.0f}GB")
    total = 0 if here or gb is None else gb
    print(f"  這次要下載約 {total:.1f}GB；授權：mflux MIT，Qwen-Image 2.1 是 {QWEN_IMAGE_LICENSE}。")
    if ram < QWEN_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {QWEN_MIN_RAM_GB}GB；1024×1024 實測峰值約 24GB，再大的圖會用到 swap。")
    if dry:
        return {"planned_gb": total}
    if not shutil.which("uv"):
        raise SystemExit("STOP：找不到 uv（LazyPack Item 34 會安裝）。")
    step(["uv", "python", "install", QWEN_PYTHON])
    if not venv_python(venv).exists():
        step(["uv", "venv", "--python", QWEN_PYTHON, venv])
    py = venv_python(venv)
    step(["uv", "pip", "install", "--python", py, "--upgrade", "mflux"])
    step([py, "-c", f"from huggingface_hub import snapshot_download as s; s({QWEN_IMAGE_MODEL!r}, local_dir={str(model)!r})"])
    info = {"model": QWEN_IMAGE_MODEL, "base_model": QWEN_IMAGE_BASE, "memory_gb": round(ram),
            "mflux": run([py, "-c", "import importlib.metadata as m; print(m.version('mflux'))"])}
    print("本機生圖試做一張 512×512（20 步）…", flush=True)
    smoke = root / "smoke" / "smoke_image.png"
    rc = image(home, prompt="A single red apple on a plain light grey table, soft studio light, realistic photo. No text.",
               out=str(smoke), width=512, height=512, steps=20, seed=42)
    if rc != 0 or not smoke.exists():
        raise SystemExit("STOP：本機生圖試做失敗；看上面的錯誤訊息。")
    info["smoke"] = str(smoke)
    return info


def h3_ready(home: Path) -> bool:
    root = home / "h3"
    return (venv_python(root / "venv").exists() and (root / "ComfyUI" / "main.py").exists()
            and (root / "upstream" / "tools" / "h3_shot.py").exists()
            and (root / "ComfyUI" / "models" / "loras" / H3_DMAD_COMFY).exists()
            and all((root / "ComfyUI" / "models" / d / Path(f).name).exists() for _r, f, d in H3_FILES if d))


def hf_files_gb(repo: str, files: list[str]) -> float | None:
    try:
        with urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true", timeout=30) as r:
            sib = {s["rfilename"]: s.get("size") or 0 for s in json.load(r).get("siblings", [])}
        return round(sum(sib.get(f, 0) for f in files) / 1e9, 1)
    except Exception:
        return None


def install_h3local(home: Path, dry: bool) -> dict:
    root = home / "h3"
    comfy, gguf, models = root / "ComfyUI", root / "ComfyUI" / "custom_nodes" / "ComfyUI-GGUF", root / "models"
    ram = unified_memory_gb()
    total, lines = 0.0, []
    for repo in sorted({r for r, _f, _d in H3_FILES}):
        files = [f for r, f, _d in H3_FILES if r == repo]
        gb = hf_files_gb(repo, files)
        here = all((models / f).exists() for f in files)
        total += 0 if here or gb is None else gb
        lines.append(f"  {repo}：{'、'.join(Path(f).name for f in files)}（{'查不到大小' if gb is None else f'{gb}GB'}"
                     f"{'，已在本機' if here else ''}）")
    print(f"H3 本機路線：ComfyUI（{H3_COMFY_REPO}，預設分支）＋ComfyUI-GGUF（{H3_GGUF_REPO}，套本機修補）→ {comfy}；"
          f"Python {H3_PYTHON} venv（PyTorch MPS 與 ComfyUI 的套件，裝最新版，約 2GB）；統一記憶體 {ram:.0f}GB")
    print("\n".join(lines))
    print(f"  這次要下載約 {total:.1f}GB；DMAD LoRA 用上游的 dmad_lora_convert.py 轉成 ComfyUI 格式。授權：{H3_LICENSE}。")
    print("  另裝上游審片工具 finger_sheet.py 要的 ultralytics（AGPL-3.0，只在本機審片用）；姿勢模型第一次審片時下載（約 118MB）。")
    if ram < H3_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {H3_MIN_RAM_GB}GB（這套只在 64GB 實測過，"
                         "DiT 與文字編碼器合計約 39GB）；改用 local-ai-short-film 的 Colab 或 media-asset-kit 的雲端 H3。")
    if dry:
        return {"planned_gb": total}
    for tool in ("uv", "git"):
        if not shutil.which(tool):
            raise SystemExit(f"STOP：找不到 {tool}（LazyPack Item 34 會安裝）。")
    sys.path.insert(0, str(HERE))
    import h3_local
    if h3_local.server_up():
        raise SystemExit(f"STOP：127.0.0.1:{h3_local.PORT} 的 ComfyUI 還開著。它跑的是更新前的程式，裝完的試做會送給它，"
                         "等於沒測到新版。確認沒有鏡頭在跑，關掉它再重跑 install h3local。")
    root.mkdir(parents=True, exist_ok=True)
    if (comfy / ".git").exists():
        step(["git", "-C", comfy, "pull", "--ff-only"])
    else:
        step(["git", "clone", "--depth", "1", H3_COMFY_REPO, comfy])
    if (gguf / ".git").exists():
        step(["git", "-C", gguf, "checkout", "--", "loader.py"])   # drop our own patch, update, patch again
        step(["git", "-C", gguf, "pull", "--ff-only"])
    else:
        step(["git", "clone", "--depth", "1", H3_GGUF_REPO, gguf])
    step([sys.executable, HERE / "h3_gguf_patch.py", gguf])
    compat = comfy / "custom_nodes" / "media_kit_mac_compat"   # half-precision workarounds for core nodes (comfy_mac_compat.py)
    compat.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "comfy_mac_compat.py", compat / "__init__.py")
    up = upstream_tools(home)   # upstream's own tools (h3_shot.py, make_whitemodel.py, h3_edit.py ...), run by h3_upstream.py
    step(["uv", "python", "install", H3_PYTHON])
    if not venv_python(root / "venv").exists():
        step(["uv", "venv", "--python", H3_PYTHON, root / "venv"])
    py = venv_python(root / "venv")
    step(["uv", "pip", "install", "--python", py, "--upgrade", "torch", "torchvision", "torchaudio", "huggingface_hub"])
    step(["uv", "pip", "install", "--python", py, "--upgrade", "-r", comfy / "requirements.txt"])
    step(["uv", "pip", "install", "--python", py, "--upgrade", "-r", gguf / "requirements.txt"])
    # upstream's self-review: finger_sheet.py (every battle, at both image gates) needs ultralytics; upstream installs it
    # only with face refine, so film_mac's checks would stop on a Mac without that add-on
    step(["uv", "pip", "install", "--python", py, "--upgrade", "ultralytics"])
    for repo, f, d in H3_FILES:
        step([py, "-c", f"from huggingface_hub import hf_hub_download as h; h({repo!r}, {f!r}, local_dir={str(models)!r})"])
        if d:
            link = comfy / "models" / d / Path(f).name
            link.parent.mkdir(parents=True, exist_ok=True)
            if link.is_symlink() or link.exists():
                link.unlink()
            link.symlink_to(models / f)
    dst = comfy / "models" / "loras" / H3_DMAD_COMFY
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        step([py, "-I", up / "tools" / "dmad_lora_convert.py", models / H3_FILES[-1][1], dst])
    info = {"comfyui": git_head(comfy), "comfyui_gguf": git_head(gguf), "upstream": git_head(up), "memory_gb": round(ram),
            "torch": run([py, "-c", "import torch; print(torch.__version__)"])}
    print("H3 試做：256×160、1 秒、DMAD 4 步（第一次要載入約 40GB 模型，約 3–5 分鐘）…", flush=True)
    smoke = root / "smoke"
    smoke.mkdir(parents=True, exist_ok=True)
    write_test_png(smoke / "first.png", 256, 160)
    step([sys.executable, HERE / "h3_local.py", "--home", home, "--first-frame", smoke / "first.png", "--prompt",
          "A calm pale blue wall. The camera stays still. Quiet room tone.", "--secs", "1", "--size", "256", "160",
          "--out", smoke], timeout=3600)
    if not (smoke / "clip.mp4").exists():
        raise SystemExit("STOP：H3 試做失敗；看上面的訊息與 h3/comfy_server.log。")
    info["smoke"] = str(smoke / "clip.mp4")
    return info


# Upstream's optional H3 add-ons on the Mac (measured 2026-11-26), downloaded from upstream's own pinned lists in
# h3/upstream/setup (url + SHA-256 + size), so they follow upstream when it changes a file:
#   h3motion     white-model motion reference (make_whitemodel.py; one person, or 2+ with SAM 3.1 tracking and upstream's
#                whitemodel_color node for one colour per person), action LoRAs, swap LoRAs (h3_edit.py recipes)
#   h3facerefine small-face refine (face_refine.py): its LoRA and face detector, the FL2VA DiT as unsloth's GGUF (the
#                upstream int8 file needs NVIDIA), the ComfyUI-H3-FaceRefine and NativeAudioLock nodes, ultralytics
H3X_PARTS = {"h3motion": ["downloads_whitemodel.json", "downloads_action_loras.json", "downloads_swap.json"],
             "h3facerefine": ["downloads_facerefine.json"]}
H3X_SKIP = {"minimax_h3_fl2va_pruned_int8_convrot.safetensors"}  # not tried on the Mac: H3X_FL2VA (GGUF) instead
H3X_FL2VA = ("unsloth/MiniMax-H3-GGUF", "minimax_h3_fl2va_pruned-Q8_0.gguf", "unet")
# NativeAudioLock lives inside another repo and has no licence file, so upstream does not copy it either: fetch the one
# file at the commit upstream names and accept it only if it is byte for byte the 71 lines read on 2026-11-26.
H3X_AUDIOLOCK = ("Shrek3OnVH5/MiniMax-H3-NativeAudio-MusicVideo-Workflow", "11a95f6",
                 "custom_nodes/ComfyUI-H3-NativeAudioLock/__init__.py",
                 "ef93492fe79825632619fdfe226c37c744db5bf7e8fd34f219a222a4f1187846")
H3X_PIP = ["ultralytics", "scipy"]   # ComfyUI-H3-FaceRefine's face detector; ultralytics is AGPL-3.0
H3X_LICENSE = {"h3motion": "動作 LoRA、換角色 LoRA、白模模型依各自的模型卡；用在 H3 的產出仍受 MiniMax H3 Community License 約束",
               "h3facerefine": "ComfyUI-H3-FaceRefine MIT；NativeAudioLock 沒有授權檔（只在本機用，不轉散布）；ultralytics "
                               "AGPL-3.0；fl2v turbo LoRA 與 face_yolov8m 依模型卡；FL2VA 權重同 MiniMax H3 Community License"}


def h3x_items(home: Path, comp: str) -> list[dict]:
    up = home / "h3" / "upstream" / "setup"
    items = []
    for lst in H3X_PARTS[comp]:
        for it in json.loads((up / lst).read_text(encoding="utf-8")):
            if it["name"] in H3X_SKIP:
                continue
            sub = it["destination"].replace("\\", "/").split("/models/", 1)[-1].rsplit("/", 1)[0]
            items.append({"name": it["name"], "urls": [it["url"]], "sha256": it.get("sha256"), "size": it.get("size"), "sub": sub})
    if comp == "h3facerefine":
        size, sha = published_lfs(H3X_FL2VA[0], H3X_FL2VA[1])
        items.append({"name": H3X_FL2VA[1], "urls": [f"https://huggingface.co/{H3X_FL2VA[0]}/resolve/main/{H3X_FL2VA[1]}"],
                      "sha256": sha, "size": size, "sub": H3X_FL2VA[2]})
    return items


def h3x_node(home: Path, name: str) -> tuple[str, str] | None:
    """(repo, commit) of a custom node in upstream's setup/custom_nodes.txt."""
    for line in (home / "h3" / "upstream" / "setup" / "custom_nodes.txt").read_text(encoding="utf-8").splitlines():
        cols = [c.strip() for c in line.split("|")]
        if not line.startswith("#") and len(cols) >= 3 and cols[0] == name:
            return cols[1], cols[2]
    return None


def h3x_ready(home: Path, comp: str) -> bool:
    models, nodes = home / "h3" / "ComfyUI" / "models", home / "h3" / "ComfyUI" / "custom_nodes"
    try:
        files = all((models / it["sub"] / it["name"]).exists() for it in h3x_items(home, comp)) if h3_ready(home) else False
    except (OSError, ValueError, KeyError):
        return False
    if comp == "h3facerefine":
        return files and (nodes / "ComfyUI-H3-FaceRefine" / "nodes.py").exists() and \
            (nodes / "ComfyUI-H3-NativeAudioLock" / "__init__.py").exists()
    return files and (nodes / "whitemodel_color" / "__init__.py").exists()


def install_h3extras(home: Path, dry: bool, comp: str) -> dict:
    root = home / "h3"
    if not h3_ready(home):
        raise SystemExit("STOP：先裝 h3local（media_kit.py install h3local），這些是它的附加元件。")
    comfy, models = root / "ComfyUI", root / "models"
    items = h3x_items(home, comp)
    todo = [it for it in items if not (comfy / "models" / it["sub"] / it["name"]).exists()]
    total = sum((it["size"] or 0) for it in todo) / 1e9
    print({"h3motion": "H3 動作附加元件：白模（make_whitemodel.py，單人；兩人以上用 SAM 3.1 追蹤、上游的上色節點分顏色）、動作 LoRA、"
                       "換角色／換頭 LoRA（h3_edit.py）",
           "h3facerefine": "H3 遠景小臉修補（face_refine.py）：FL2VA DiT（unsloth GGUF）、fl2v turbo LoRA、臉部偵測、"
                           "ComfyUI-H3-FaceRefine 與 NativeAudioLock 節點、ultralytics"}[comp])
    for it in items:
        here = it not in todo
        print(f"  {it['sub']}/{it['name']}（{(it['size'] or 0) / 1e9:.2f}GB{'，已在本機' if here else ''}）")
    print(f"  這次要下載約 {total:.1f}GB。授權：{H3X_LICENSE[comp]}。")
    if dry:
        return {"planned_gb": total}
    for it in todo:
        dst = models / it["sub"] / it["name"]
        fetch(it["urls"], dst, it["size"], it["sha256"])
        link = comfy / "models" / it["sub"] / it["name"]
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink():
            link.unlink()
        link.symlink_to(dst)
    info = {"files": len(items)}
    if comp == "h3motion":   # upstream's own 62-line node (MIT): one fixed colour per tracked person (--colors)
        node = comfy / "custom_nodes" / "whitemodel_color"
        if node.is_symlink():
            node.unlink()
        if not node.exists():
            node.symlink_to(root / "upstream" / "setup" / "comfy_nodes" / "whitemodel_color")
    if comp == "h3facerefine":
        nodes, py = comfy / "custom_nodes", venv_python(root / "venv")
        repo, commit = h3x_node(home, "ComfyUI-H3-FaceRefine") or (None, None)
        if not repo:
            raise SystemExit("STOP：上游 setup/custom_nodes.txt 沒有 ComfyUI-H3-FaceRefine；先看上游是否改了做法。")
        fr = nodes / "ComfyUI-H3-FaceRefine"
        if not (fr / ".git").exists():
            step(["git", "clone", "--filter=blob:none", repo, fr])
        step(["git", "-C", fr, "fetch", "--quiet", "origin"])
        step(["git", "-C", fr, "checkout", "--quiet", commit])
        lock = nodes / "ComfyUI-H3-NativeAudioLock" / "__init__.py"
        fetch([f"https://raw.githubusercontent.com/{H3X_AUDIOLOCK[0]}/{H3X_AUDIOLOCK[1]}/{H3X_AUDIOLOCK[2]}"], lock,
              None, H3X_AUDIOLOCK[3])
        step(["uv", "pip", "install", "--python", py, "--upgrade"] + H3X_PIP)
        info.update({"facerefine": commit, "audiolock": H3X_AUDIOLOCK[1]})
    return info


# Upstream's line fix vc_swap.py (swap one misread character in a finished clip, timing kept) on the Mac:
# scripts/vc_swap_mac.py runs it unchanged with this toolkit's separator, Ming, BreezyVoice weights and local Whisper.
VCSWAP_PYTHON = "3.12"
# also the "Voice venv" film_mac.py hands upstream's make_film.py / make_battle.py: the same packages as upstream's
# setup/env/requirements_voice_venv.txt where they matter (stable-ts with openai-whisper, as upstream; the templates
# import faster-whisper; film_mac hands the text-only checks to the shared WhisperX runtime). Latest versions, no pins.
VCSWAP_PACKAGES = ["numpy", "soundfile", "librosa", "praat-parselmouth", "pypinyin", "torch", "torchaudio",
                   "faster-whisper", "opencc", "onnxruntime", "pillow", "stable-ts", "openai-whisper", "opencv-python-headless"]
VCSWAP_NEEDS = ("breezyvoice", "separator", "ming")


def upstream_tools(home: Path) -> Path:
    """Sparse clone of upstream's tools/ and setup/ (shared by h3local, h3motion, h3facerefine and vcswap)."""
    up = home / "h3" / "upstream"
    if (up / ".git").exists():
        step(["git", "-C", up, "pull", "--ff-only"])
    else:
        up.parent.mkdir(parents=True, exist_ok=True)
        step(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", H3_UPSTREAM_REPO, up])
    # tools and setup for every H3 tool; pipeline, configs, templates and sfx for the one-command film (film_mac.py);
    # agent/ (upstream's sub-skills) and docs/ (rules, pitfalls, self-review) so a Mac reads the rules of the very
    # version whose code it runs (the root README.md and AGENT_SETUP.md come with any sparse checkout)
    step(["git", "-C", up, "sparse-checkout", "set", "tools", "setup/comfy_nodes", "pipeline", "configs", "templates", "sfx",
          "agent", "docs"])
    return up


def venv_dists(venv: Path) -> tuple[set[str], list[str]]:
    """(intact, damaged) distributions of a venv, by normalized name. Intact means every file its RECORD lists
    is there with a recorded size, so a missing file or a half-written one counts as damaged. Reads only."""
    found, claims, sizes = {}, {}, {}
    for info in [*venv.glob("lib/python*/site-packages/*.dist-info"), *venv.glob("Lib/site-packages/*.dist-info")]:
        name = re.sub(r"[-_.]+", "-", info.name[:-len(".dist-info")].rsplit("-", 1)[0]).lower()
        files = found.setdefault(name, [])
        try:
            rows = list(csv.reader((info / "RECORD").read_text(encoding="utf-8").splitlines()))
            if not rows:
                raise ValueError("empty RECORD")
            for row in rows:
                if len(row) < 3 or not row[2] or row[0].endswith(".pyc"):
                    continue
                path = os.path.normpath(info.parent / row[0])
                files.append(path)
                claims.setdefault(path, set()).add(int(row[2]))   # two packages may ship the same file (cv2)
        except (OSError, ValueError, csv.Error):
            files.append(None)
    for path in claims:
        try:
            sizes[path] = os.stat(path).st_size
        except OSError:
            pass
    damaged = sorted(n for n, files in found.items()
                     if any(f is None or sizes.get(f) not in claims[f] for f in files))
    return set(found) - set(damaged), damaged


def venv_deps_ok(venv: Path) -> bool:
    """False when uv finds a dependency that never got installed (an interrupted install). True without uv."""
    if not shutil.which("uv"):
        return True
    try:
        return subprocess.run(["uv", "pip", "check", "--python", str(venv_python(venv))],
                              capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def dist_name(text: str) -> str | None:
    m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", text)
    return re.sub(r"[-_.]+", "-", m.group(1)).lower() if m else None


def needed_damage(venv: Path, damaged: list[str], roots: list[str]) -> list[str]:
    """The damaged distributions the component itself needs: its own list and whatever those require (extras
    included, to err on the side of repairing). Anything else was added by hand and is only reported."""
    requires = {}
    for info in [*venv.glob("lib/python*/site-packages/*.dist-info"), *venv.glob("Lib/site-packages/*.dist-info")]:
        try:
            head = (info / "METADATA").read_text(encoding="utf-8", errors="replace").split("\n\n", 1)[0]
        except OSError:
            continue
        requires.setdefault(dist_name(info.name[:-len(".dist-info")].rsplit("-", 1)[0]), set()).update(
            dist_name(line.split(":", 1)[1]) for line in head.splitlines() if line.startswith("Requires-Dist:"))
    seen, queue = set(), [dist_name(r) for r in roots]
    while queue:
        name = queue.pop()
        if name and name not in seen:
            seen.add(name)
            queue.extend(requires.get(name, ()))
    others = [d for d in damaged if d not in seen]
    if others:
        print(f"  注意：清單外的套件檔案不完整：{'、'.join(others)}（這個元件用不到，不因此重建；要用就自己重裝）。")
    return [d for d in damaged if d in seen]


def vcswap_venv_state(home: Path) -> tuple[list[str], list[str]]:
    """(what is still to download, damaged packages) of the vcswap venv."""
    venv = home / "vcswap" / "venv"
    if not venv_python(venv).exists():
        return ["venv"], []
    intact, damaged = venv_dists(venv)
    damaged = needed_damage(venv, damaged, VCSWAP_PACKAGES)
    missing = [p for p in VCSWAP_PACKAGES if p not in intact] + [d for d in damaged if d not in VCSWAP_PACKAGES]
    if not missing and not venv_deps_ok(venv):
        missing = ["相依套件"]
    return missing, damaged


def move_aside(venv: Path) -> None:
    """A venv that cannot be repaired in place is renamed (never deleted) so a fresh one can be built."""
    kept = venv.with_name(f"{venv.name}-broken-{int(time.time())}")
    shutil.move(str(venv), str(kept))
    print(f"  舊的 venv 不完整，已改名保留：{kept}；接著重建。")


def vcswap_ready(home: Path) -> bool:
    return venv_python(home / "vcswap" / "venv").exists() and (home / "h3" / "upstream" / "tools" / "vc_swap.py").exists()


def install_vcswap(home: Path, dry: bool) -> dict:
    status = component_status(home)
    missing = [c for c in VCSWAP_NEEDS if not status.get(c, {}).get("installed")]
    print(f"台詞換字（上游 vc_swap.py）與一個指令做片的聽寫環境：Python {VCSWAP_PYTHON} venv（{'、'.join(VCSWAP_PACKAGES)}，裝最新版，"
          "約 1.2GB）；"
          "上游 tools 的 sparse clone；第一次跑時 torchaudio 會下載 MMS_FA 對齊模型約 1.2GB（CC-BY-NC，只限非營利）。"
          f"要先裝：{'、'.join(VCSWAP_NEEDS)}。")
    if missing:
        raise SystemExit(f"STOP：還沒裝 {'、'.join(missing)}；先 media_kit.py install {' '.join(missing)}。")
    todo, damaged = vcswap_venv_state(home)
    total = 1.2 if todo else 0.0   # packages come as one set; no per-package sizes to add up
    state = f"缺或不完整：{'、'.join(todo)}" if todo else "venv 套件已在本機，只更新"
    print(f"  {state}；這次要下載約 {total:.1f}GB（另有套件更新）。")
    venv = home / "vcswap" / "venv"
    rebuild = venv.exists() and bool(damaged or not venv_python(venv).exists())
    if rebuild:
        print(f"  現有的 {venv} 不完整：安裝時會改名保留（venv-broken-<時間>）再重建。")
    if dry:
        return {"planned_gb": total}
    root = home / "vcswap"
    root.mkdir(parents=True, exist_ok=True)
    up = upstream_tools(home)
    if rebuild:
        move_aside(venv)
    step(["uv", "python", "install", VCSWAP_PYTHON])
    if not venv_python(root / "venv").exists():
        step(["uv", "venv", "--python", VCSWAP_PYTHON, root / "venv"])
    py = venv_python(root / "venv")
    step(["uv", "pip", "install", "--python", py, "--upgrade"] + VCSWAP_PACKAGES)
    return {"upstream": git_head(up), "torch": run([py, "-c", "import torch; print(torch.__version__)"])}


# Character LoRA on the Mac. Upstream makes a dataset from one bust portrait (tools/make_lora_dataset.py, Qwen-Image-Edit)
# and trains with AI Toolkit on NVIDIA. Here the dataset is drawn by the image-generator route (Codex CLI, then Gemini)
# and AI Toolkit (ostris, MIT; experimental Apple Silicon support through its own manager) trains Qwen-Image 2.1 from
# the qwenimage weights already on this Mac. Its Qwen-Image 2.1 loader converts the diffusers key layout only when it
# reads one .safetensors file (a folder leaves the fused img_mlp.gate_up weights empty), so the two transformer shards
# are merged into one file once (about 14 GB). Measured 2026-11-26: 512 px, rank 16, bf16 about 4 s a step.
AITK_REPO = "https://github.com/ostris/ai-toolkit.git"
AITK_MERGED = "qwen_image_2.1_transformer_diffusers_bf16.safetensors"
AITK_LICENSE = "AI Toolkit MIT；練出的 LoRA 跟著 Qwen-Image 2.1 的 Qwen RESEARCH LICENSE，只限研究與非商業使用"
LORA_SHOTS = [   # (framing and action, light and place) for the dataset, in the spirit of upstream's VARIANTS list
    ("close-up facing the camera with a soft smile", "blurred indoor background, window light"),
    ("close-up, three-quarter view turned to the right, thoughtful look", "golden late-afternoon light"),
    ("close-up, three-quarter view turned to the left, laughing", "sunny street behind"),
    ("close-up exact side profile looking into the distance", "plain wall behind, soft backlight"),
    ("medium shot sitting at a table holding a cup", "warm indoor light"),
    ("medium shot leaning on a railing", "city skyline at sunset"),
    ("full-body shot walking along a sidewalk", "bright daylight"),
    ("full-body shot standing straight, front view", "plain light grey studio background"),
    ("medium close-up looking surprised, eyes wide", "indoor neutral light"),
    ("medium shot reading a book on a park bench", "green trees behind"),
    ("close-up with the eyes closed, calm and peaceful", "soft warm light"),
    ("medium shot waving hello", "train station platform, morning light"),
]
MERGE_SHARDS = """import json, sys
from pathlib import Path
from safetensors import safe_open
from safetensors.torch import save_file
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
sd = {}
for shard in sorted(set(json.loads((src / "diffusion_pytorch_model.safetensors.index.json").read_text())["weight_map"].values())):
    with safe_open(str(src / shard), "pt") as f:
        for k in f.keys():
            sd[k] = f.get_tensor(k)
part = dst.with_name(dst.name + ".part")
save_file(sd, str(part), metadata={"format": "pt"})
part.replace(dst)
print(len(sd), "tensors")
"""


def aitk_dir(home: Path) -> Path:
    return home / "ai-toolkit"


def loratrain_ready(home: Path) -> bool:
    root = aitk_dir(home)
    return (root / ".venv" / "bin" / "python").exists() and (root / "models" / AITK_MERGED).exists()


def requirement_names(path: Path) -> list[str]:
    """Distribution names in a requirements file and the files it includes (a git+ line: the repository name)."""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("-r "):
            names += requirement_names(path.parent / line[3:].strip())
        elif "git+" in line and not line.startswith("#"):
            names.append(line.split("/")[-1].split(".git")[0].split("@")[0])
        elif line and not line.startswith(("#", "-")):
            names.append(line)
    return names


def aitk_missing(home: Path) -> tuple[dict[str, float], bool]:
    """({part still to download: about GB}, whether the venv has to be rebuilt). The merged transformer file is
    made from local weights, so it is no download."""
    root = aitk_dir(home)
    venv = root / ".venv"
    py = venv / "bin" / "python"
    missing, damaged, imports = {}, [], False
    try:
        state = json.loads((venv / "aitk_manager_state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    state = state if isinstance(state, dict) else {}
    whole = False
    if py.exists():
        intact, damaged = venv_dists(venv)
        try:
            damaged = needed_damage(venv, damaged, ["torch", "torchvision", "torchaudio",
                                                    *requirement_names(root / "requirements.txt")])
        except OSError:
            pass   # no requirements list to compare with: every damaged package counts
        imports = subprocess.run([str(py), "-I", "-B", "-c", "import torch"], capture_output=True).returncode == 0
        # req_hash is written by the manager only after every requirement installed
        whole = (not damaged and imports and bool(state.get("req_hash"))
                 and {"torch", "torchvision", "torchaudio"} <= intact and venv_deps_ok(venv))
    if not whole:
        missing["PyTorch 與套件"] = 2.2
    if not all((root / ".ffmpeg" / "bin" / t).is_file() and (root / ".ffmpeg" / "bin" / t).stat().st_size
               for t in ("ffmpeg", "ffprobe")):
        missing["可攜 FFmpeg"] = 0.1
    modules = root / "ui" / "node_modules"
    try:   # npm writes this list when an install finishes
        listed = json.loads((modules / ".package-lock.json").read_text(encoding="utf-8"))["packages"]
        ui = bool(state.get("ui_deps_hash")) and all(
            (root / "ui" / k / "package.json").is_file() for k, v in listed.items()
            if k.startswith("node_modules/") and not v.get("optional") and not v.get("link"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        ui = False
    if not ui:
        missing["網頁介面套件"] = 0.7
    return missing, venv.exists() and (bool(damaged) or not imports)


def install_loratrain(home: Path, dry: bool) -> dict:
    src = qwen_image_dir(home) / "transformer"
    print(f"角色 LoRA 訓練：AI Toolkit（{AITK_REPO}，預設分支）→ {aitk_dir(home)}，用它自己的 manager 安裝"
          "（PyTorch MPS 版、套件、可攜 FFmpeg、網頁介面套件，約 3GB）；把本機 Qwen-Image 2.1 的 transformer 合成單檔"
          f"（多佔約 14GB 硬碟，不用下載）。授權：{AITK_LICENSE}。要先裝 qwenimage。")
    if not src.exists():
        raise SystemExit("STOP：還沒裝 qwenimage（media_kit.py install qwenimage），訓練要用它的權重。")
    todo, rebuild = aitk_missing(home)
    total = round(sum(todo.values()), 1)
    state = f"缺或不完整：{'、'.join(todo)}" if todo else "AI Toolkit 的環境已在本機，只更新"
    print(f"  {state}；這次要下載約 {total:.1f}GB（另有程式與套件更新）。")
    if rebuild:
        print(f"  現有的 {aitk_dir(home) / '.venv'} 不完整：安裝時會改名保留（.venv-broken-<時間>）再重建。")
    if dry:
        return {"planned_gb": total}
    root = aitk_dir(home)
    if (root / ".git").exists():
        step(["git", "-C", root, "pull", "--ff-only"])
    else:
        step(["git", "clone", "--depth", "1", AITK_REPO, root])
    py = root / ".venv" / "bin" / "python"
    # first time: the manager's install; afterwards its update --auto (what upstream's run_mac.zsh runs), since
    # install refuses an existing .venv. A .venv moved from another folder no longer runs: rebuild it.
    # (its python links into the repo's own .uv folder, so moving the repo breaks it)
    if rebuild:
        move_aside(root / ".venv")
    step([sys.executable, "-m", "manager", "update" if py.exists() else "install", *(["--auto"] if py.exists() else [])],
         cwd=root)
    merged = root / "models" / AITK_MERGED
    if not merged.exists():
        merged.parent.mkdir(parents=True, exist_ok=True)
        step([py, "-I", "-c", MERGE_SHARDS, src, merged])
    return {"commit": git_head(root), "torch": run([py, "-c", "import torch; print(torch.__version__, torch.backends.mps.is_available())"])}


def lora_dataset(home: Path, *, ref: str, trigger: str, desc: str, out: str, n: int = len(LORA_SHOTS),
                 engines: str = "codex") -> int:
    """Draw a character LoRA dataset from one bust portrait: <out>/NN.png + NN.txt (caption = trigger, look, this shot)."""
    tool = HERE.parents[1] / "image-generator" / "scripts" / "codex_image.py"
    if not tool.exists():
        print("STOP：找不到 image-generator 的 codex_image.py；這一步用 Codex CLI 畫圖（改用 Gemini 前先問使用者）。")
        return 1
    dst = Path(out).expanduser().resolve()
    dst.mkdir(parents=True, exist_ok=True)
    bad = 0
    for i, (shot, light) in enumerate(LORA_SHOTS[:n], start=1):
        png, txt = dst / f"{i:02d}.png", dst / f"{i:02d}.txt"
        if not png.exists():
            prompt = (f"Photorealistic photo of the same person as in the reference image: {desc}. {shot}, {light}. "
                      "Keep the face, age, hairstyle and clothing exactly as in the reference. Natural skin texture, "
                      "real camera photo. Exactly one person. No text, no logos, no watermark.")
            done = subprocess.run([sys.executable, str(tool), "--prompt", prompt, "--ref", str(Path(ref).expanduser().resolve()),
                                   "--out", str(png), "--shape", "square", "--size", "1024x1024", "--engines", engines])
            if done.returncode == 3:   # codex_image printed the ASK line: switching engines is the user's call
                print(f"[dataset] 停在 {png.name}：換生圖引擎前先問使用者，同意後加 --engines 接著跑（已畫好的不會重畫）。")
                return 3
            if done.returncode != 0 or not png.exists():
                bad += 1
                print(f"[dataset] {png.name} 沒畫出來", flush=True)
                continue
        txt.write_text(f"{trigger}, {desc}, {shot}, {light}", encoding="utf-8")
        print(f"[dataset] {png}", flush=True)
    print(f"[dataset] {n - bad}/{n} 張；訓練前逐張看，刪掉臉不像、多手多腳、有字的圖（png 和同名 txt 一起刪）。")
    return 0 if bad < n else 1


def lora_train(home: Path, *, dataset: str, name: str, out: str, steps: int = 1000, res: int = 512, rank: int = 16,
               lr: float = 1e-4) -> int:
    root = aitk_dir(home)
    if not apple_silicon() or not loratrain_ready(home):
        print("角色 LoRA 訓練還沒裝：media_kit.py install loratrain（要先有 qwenimage）。")
        return 1
    data = Path(dataset).expanduser().resolve()
    pairs = [p for p in sorted(data.glob("*.png")) if p.with_suffix(".txt").exists()]
    if len(pairs) < 8:
        print(f"STOP：{data} 只有 {len(pairs)} 組圖＋說明，至少要 8 組（上游 24 張）。")
        return 1
    work = Path(out).expanduser().resolve()
    work.mkdir(parents=True, exist_ok=True)
    cfg = {"job": "extension", "config": {"name": name, "process": [{
        "type": "sd_trainer", "training_folder": str(work / "runs"), "device": "mps",
        "network": {"type": "lora", "linear": rank, "linear_alpha": rank},
        "save": {"dtype": "bf16", "save_every": max(100, steps // 2), "max_step_saves_to_keep": 2},
        "datasets": [{"folder_path": str(data), "caption_ext": "txt", "caption_dropout_rate": 0.05,
                      "cache_latents_to_disk": True, "resolution": [res]}],
        "train": {"batch_size": 1, "cache_text_embeddings": True, "steps": steps, "gradient_accumulation": 1,
                  "train_unet": True, "train_text_encoder": False, "gradient_checkpointing": True,
                  "noise_scheduler": "flowmatch", "optimizer": "adamw", "lr": lr, "dtype": "bf16",
                  "disable_sampling": True},
        "model": {"name_or_path": str(root / "models" / AITK_MERGED), "extras_name_or_path": str(qwen_image_dir(home)),
                  "arch": "qwen_image_2", "quantize": False, "quantize_te": False, "low_vram": False},
        "sample": {"sampler": "flowmatch", "sample_every": 10 ** 9, "width": res, "height": res,
                   "prompts": ["a portrait photo"], "seed": 42, "guidance_scale": 4, "sample_steps": 20}}]},
        "meta": {"name": "[name]", "version": "1.0"}}
    cfg_path = work / f"{name}.json"
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"角色 LoRA 訓練：{len(pairs)} 張、{res}px、rank {rank}、{steps} 步（這台約每步 4 秒）；設定 {cfg_path}", flush=True)
    t0 = time.time()
    code = subprocess.call([str(root / ".venv" / "bin" / "python"), "run.py", str(cfg_path)], cwd=root,
                           env={**os.environ, "PYTORCH_ENABLE_MPS_FALLBACK": "1"})
    final = work / "runs" / name / f"{name}.safetensors"
    if code != 0 or not final.exists():
        print(f"STOP：訓練失敗（exit {code}）；看上面的訊息。")
        return code or 1
    shutil.copyfile(final, work / f"{name}.safetensors")
    print(f"[ok] {work / f'{name}.safetensors'}  {time.time() - t0:.0f}s  （{AITK_LICENSE}）")
    return 0


def vt_bin(home: Path) -> Path:
    return home / "upscale" / "vt_upscale"


def vpipe_bin(home: Path) -> Path:
    return home / "flashvsr" / "vpipe" / "build" / "apps" / "vpipe" / "vpipe"


def flashvsr_dir(home: Path) -> Path:
    return home / "flashvsr" / "models-root" / FLASHVSR_MODEL


def upscale_ready(home: Path) -> bool:
    return vt_bin(home).exists() and vpipe_bin(home).exists() and (flashvsr_dir(home) / "turbo").is_dir()


def macos_major() -> int:
    try:
        return int(platform.mac_ver()[0].split(".")[0])
    except Exception:
        return 0


def install_upscale(home: Path, dry: bool) -> dict:
    root = home / "flashvsr"
    vp, models = root / "vpipe", root / "models-root"
    ram = unified_memory_gb()
    gb = hf_repo_gb(FLASHVSR_MODEL)
    here = (flashvsr_dir(home) / "turbo").is_dir()
    print(f"影片放大：近景、中景用 Apple 內建放大（{HERE / 'vt_upscale.swift'} 編譯成 {vt_bin(home)}）；"
          f"全景、舞蹈用 FlashVSR+ turbo 2 倍：{VPIPE_REPO}（預設分支）從原始碼編譯 → {vp}，權重 {FLASHVSR_MODEL}"
          f"（整個 repo {'查不到大小' if gb is None else f'{gb}GB'}，只下載 turbo 版與共用 VAE"
          f"{'，已在本機，只核對' if here else ''}）→ {models}；統一記憶體 {ram:.0f}GB，macOS {macos_major()}")
    print(f"  這次要下載最多約 {0 if here or gb is None else gb:.1f}GB；授權：vpipe 與 FlashVSR+ 權重都是 Apache-2.0，"
          "Apple 放大是系統內建。編譯要 Xcode 命令列工具、Homebrew 的 cmake 與 ffmpeg。")
    if macos_major() < 26:
        raise SystemExit("STOP：Apple 內建放大（VTSuperResolutionScaler）要 macOS 26 以上。")
    if ram < UPSCALE_MIN_RAM_GB:
        raise SystemExit(f"STOP：統一記憶體 {ram:.0f}GB，低於 {UPSCALE_MIN_RAM_GB}GB。")
    missing = [t for t in ("git", "cmake", "ffmpeg", "ffprobe", "xcrun") if not shutil.which(t)]
    if missing:
        raise SystemExit(f"STOP：找不到 {'、'.join(missing)}；cmake 與 ffmpeg 用 `brew install cmake ffmpeg`，"
                         "xcrun 是 Xcode 命令列工具（`xcode-select --install`）。")
    if dry:
        return {"planned_gb": 0 if here or gb is None else gb}
    vt_bin(home).parent.mkdir(parents=True, exist_ok=True)
    step(["xcrun", "swiftc", "-O", "-parse-as-library", HERE / "vt_upscale.swift", "-o", vt_bin(home)])
    root.mkdir(parents=True, exist_ok=True)
    if (vp / ".git").exists():
        step(["git", "-C", vp, "pull", "--ff-only"])
        step(["git", "-C", vp, "submodule", "update", "--init", "--recursive"])
    else:
        step(["git", "clone", "--recurse-submodules", VPIPE_REPO, vp])
    step(["cmake", "-S", vp, "-B", vp / "build", "-DCMAKE_BUILD_TYPE=Release", "-DVPIPE_BUILD_PYTHON=OFF"])
    # only the command-line target: the web-ui target does not compile against current OpenSSL (2026-11-26)
    step(["cmake", "--build", vp / "build", "--target", "vpipe-cli", "-j", str(os.cpu_count() or 8)])
    # model-fetch must be given model_path (model_key spun at 100% CPU) and a closed stdin (it waited for input)
    done = subprocess.run([str(c) for c in [vpipe_bin(home), "--launch-stage", "model-fetch", "--stage-cfg",
                           f"base_path={models}", "--stage-cfg", f"model_path={FLASHVSR_MODEL}", "--stage-cfg",
                           "model_variant=turbo", "--stage-cfg", "skip_existing_files=true"]],
                          cwd=root, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=7200)
    if done.returncode != 0 or not (flashvsr_dir(home) / "turbo").is_dir():
        print((done.stdout + done.stderr)[-1500:])
        raise SystemExit("STOP：FlashVSR+ 權重下載或登記失敗；看上面的訊息。")
    info = {"vpipe_commit": git_head(vp), "model": FLASHVSR_MODEL, "variant": "turbo", "macos": macos_major(),
            "memory_gb": round(ram)}
    print("放大試做：480×272、1 秒的測試片，近景與全景各一次（全景第一次要編譯 Metal，約 1–2 分鐘）…", flush=True)
    smoke = home / "upscale" / "smoke"
    smoke.mkdir(parents=True, exist_ok=True)
    src = smoke / "smoke_src.mp4"
    step(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=480x272:rate=24:duration=1", "-f", "lavfi",
          "-i", "sine=frequency=440:duration=1", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", src])
    for shot in ("near", "wide"):
        dst = smoke / f"smoke_{shot}.mp4"
        if upscale(home, src=str(src), out=str(dst), shot=shot, width=960, height=544) != 0 or not dst.exists():
            raise SystemExit(f"STOP：{shot} 放大試做失敗；看上面的訊息。")
    info["smoke"] = str(smoke)
    return info


def write_test_png(path: Path, w: int, h: int) -> None:
    """A light grey-blue gradient PNG, written with the standard library only."""
    import struct
    import zlib
    rows = b"".join(b"\x00" + bytes(v for x in range(w) for v in (200 - y // 8, 210 - y // 10, 230)) for y in range(h))
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b""))


INSTALLERS = {"sfx": install_sfx, "separator": install_separator, "blender": install_blender,
              "breezyvoice": install_breezyvoice, "ming": install_ming, "drama3": install_drama3,
              "breezetts": install_breezetts,
              "music3": install_music3, "yue2": install_yue2, "acestep": install_acestep, "qwenedit": install_qwenedit,
              "qwenimage": install_qwenimage, "upscale": install_upscale, "h3local": install_h3local,
              "h3motion": lambda h, d: install_h3extras(h, d, "h3motion"),
              "h3facerefine": lambda h, d: install_h3extras(h, d, "h3facerefine"), "vcswap": install_vcswap,
              "loratrain": install_loratrain}


def cmd_install(args: argparse.Namespace) -> int:
    home = args.home
    names = [c for c in COMPONENTS if c not in BIG_COMPONENTS] if "all" in args.components else args.components
    if "all" in args.components:
        print("（drama3、breezetts、music3、yue2、acestep、qwenedit、qwenimage、upscale、h3local、h3motion、h3facerefine、vcswap、loratrain 要下載約 1–47GB，不含在 all 裡；要裝就另外指名。）")
    folders = {"drama3": home / "drama3", "breezetts": home / "breeze-tts2", "music3": home / "music3", "yue2": home / "yue2", "acestep": home / "ace-step",
               "qwenedit": qwen_model_dir(home), "qwenimage": qwen_image_dir(home), "upscale": home / "flashvsr",
               "h3local": home / "h3", "h3motion": home / "h3" / "models", "h3facerefine": home / "h3" / "models",
               "vcswap": home / "vcswap", "loratrain": home / "ai-toolkit"}
    for name in names:
        if name in ("ming", "drama3", "breezetts", "music3", "yue2", "acestep", "qwenedit", "qwenimage", "upscale",
                    "h3local", "h3motion", "h3facerefine", "vcswap", "loratrain") and not apple_silicon():
            where = {"ming": "NVIDIA 電腦照 local-ai-short-film 上游的 make_ming.py。",
                     "music3": "NVIDIA 電腦照 local-ai-short-film 上游的 ComfyUI 流程（references/song-vocals.md〈在哪裡跑〉）。",
                     "yue2": "NVIDIA 電腦照 local-ai-short-film 上游的 ComfyUI 流程（references/song-vocals.md〈在哪裡跑〉）。",
                     "drama3": "NVIDIA 電腦用 voice-reply 的 drama3-local check／plan 架 fish-speech 或 SGLang-Omni 伺服器。",
                     "breezetts": "NVIDIA 電腦照 local-ai-short-film 上游的 voices 階段（tools/breeze_batch.py）。",
                     "acestep": "NVIDIA 電腦照 local-ai-short-film 上游的 ComfyUI 流程（references/song-vocals.md〈在哪裡跑〉）。",
                     "qwenedit": "其他電腦用 Agent 內建的生圖／改圖工具（image-generator）。",
                     "qwenimage": "其他電腦用 Agent 內建的生圖或 Codex CLI 生圖（image-generator）。",
                     "upscale": "NVIDIA 電腦照 local-ai-short-film 上游的 RTX VSR／FlashVSR（assemble.py --vsr）。",
                     "h3local": "NVIDIA 電腦照 local-ai-short-film 上游 runtime 跑 H3；沒有就用 Colab 或雲端 H3。",
                     "h3motion": "NVIDIA 電腦照上游 setup/downloads_whitemodel.json 等清單安裝。",
                     "h3facerefine": "NVIDIA 電腦照上游 docs〈遠景小臉精修〉安裝。",
                     "vcswap": "Windows＋NVIDIA 電腦直接跑上游 tools/vc_swap.py。",
                     "loratrain": "NVIDIA 電腦照上游用 AI Toolkit 訓練。"}.get(name, "")
            print(f"\n=== {name} ===\n{name} 只給 Apple Silicon Mac 用；{where}")
            if "all" in args.components:
                continue
            return 1
        if name in BIG_COMPONENTS and not args.dry_run and not args.yes:
            print(f"\n=== {name}（先列計畫）===")
            planned = INSTALLERS[name](home, True).get("planned_gb", 1)
            if planned > 0.5:
                print("STOP：下載量大，先把上面的大小告訴使用者，同意後加 --yes 再跑。")
                return 3
            print(f"下載量小（約 {planned:.1f}GB），不需要 --yes；直接繼續。" if planned > 0
                  else "模型都已在本機，不必再下載；繼續更新程式並試做。")
        need, have = NEEDS_GB[name], free_gb(home)
        if name in folders and folders[name].exists():
            need = max(2.0, need - dir_size_gb(folders[name]))
        print(f"\n=== {name}（需要約 {need:.1f}GB，剩 {have:.0f}GB）===", flush=True)
        if have < need and not args.dry_run:
            print(f"STOP：硬碟剩 {have:.1f}GB，不夠裝 {name}；先清出空間再重跑。")
            return 1
        info = INSTALLERS[name](home, args.dry_run)
        if not args.dry_run:
            save_state(home, name, info)
            print(f"RESULT component={name} status=installed")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    home = args.home
    state = load_state(home)
    for name, info in component_status(home).items():
        rec = state.get(name, {})
        size = dir_size_gb(Path(info["path"])) if info.get("path") and Path(info["path"]).exists() else 0
        print(f"{name}：{'已安裝' if info['installed'] else '未安裝'}" + (f"，{size}GB" if size else "") +
              (f"，安裝於 {rec['installed_at']}" if rec.get("installed_at") else ""))
        detail = {k: v for k, v in {**rec, **info}.items() if k not in ("installed", "installed_at")}
        print("   " + json.dumps(detail, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- everyday commands

def cmd_sfx(args: argparse.Namespace) -> int:
    root = args.home / "sfx"
    manifest = root / "manifest.json"
    if not manifest.exists():
        print("音效庫還沒裝：media_kit.py install sfx")
        return 1
    items = json.loads(manifest.read_text(encoding="utf-8"))
    if args.list_categories:
        counts: dict[str, int] = {}
        for i in items:
            counts[i["category"]] = counts.get(i["category"], 0) + 1
        print("、".join(f"{k}（{v}）" for k, v in counts.items()))
        return 0
    words = [w.lower() for w in args.keywords]
    hits = []
    for i in items:
        hay = " ".join(str(i.get(k, "")) for k in ("category", "file", "title", "note")).lower()
        if args.category and i["category"] != args.category:
            continue
        # a natural phrase such as 關門 or 腳步聲 still matches when it contains the category name
        if words and not all(w in hay or i["category"] in w for w in words):
            continue
        hits.append(i)
    if args.json:
        print(json.dumps([{**i, "path": str(root / i["file"])} for i in hits], ensure_ascii=False, indent=2))
        return 0 if hits else 1
    for i in hits:
        print(f"{root / i['file']}\n   {i['category']}｜{i.get('note', '')}｜{i.get('title', '')}｜{i['page']}")
    if not hits:
        print("找不到。用 --list-categories 看分類，或換個關鍵字（中英文都可以，例如 門、door、腳步）。")
    return 0 if hits else 1


def cmd_stems(args: argparse.Namespace) -> int:
    root = args.home / "separator"
    exe = venv_bin(root / "venv", "audio-separator")
    model_dir = root / "models"
    if not component_status(args.home)["separator"]["installed"]:
        print("人聲分離還沒裝好（或模型沒下載完整）：media_kit.py install separator")
        return 1
    src = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve() if args.out else src.parent / f"{src.stem}_stems"
    cmd = [exe, src, "--model_filename", SEP_MODEL, "--model_file_dir", model_dir,
           "--output_dir", out, "--output_format", args.format.upper()]
    if args.single:
        cmd += ["--single_stem", args.single]
    if args.fast:
        # 2 overlapping passes instead of 8: ~4x faster; on a 15 s test the stems stayed ~35 dB SDR from the default
        cmd += ["--mdxc_overlap", "2"]
    t = time.time()
    done = subprocess.run([str(c) for c in cmd])
    if done.returncode != 0:
        return done.returncode
    files = sorted(p for p in out.iterdir() if p.is_file())
    print(f"完成（{time.time() - t:.0f} 秒；輸出固定 44.1kHz，混進 48kHz 影片時再轉）：")
    for f in files:
        print(f"  {f}")
    return 0


def tts(home: Path, *, text: str | None = None, ref_audio: str | None = None, ref_text: str | None = None,
        out: str | None = None, seeds: int = 1, jobs: str | None = None) -> int:
    if out and not jobs and Path(out).suffix.lower() != ".wav":
        print(f"STOP：--out 要是 .wav（BreezyVoice 只寫 WAV）：{Path(out).name}")
        return 2
    root = home / "breezyvoice"
    py, code = venv_python(root / "venv"), root / "code"
    if not (py.exists() and (code / "single_inference.py").exists()):
        print("BreezyVoice 還沒裝：media_kit.py install breezyvoice")
        return 1
    stub = write_text_stub(code) if not (code.parent / "textstub").exists() else code.parent / "textstub"
    sep = ";" if platform.system() == "Windows" else ":"
    env = {**os.environ, "PYTHONUTF8": "1",
           "PYTHONPATH": sep.join(str(p) for p in (stub, code, code / "third_party" / "Matcha-TTS"))}
    cmd = [py, HERE / "breezyvoice_tts.py", "--home", root]
    if jobs:
        cmd += ["--jobs", Path(jobs).expanduser().resolve()]
    else:
        cmd += ["--text", text, "--ref-audio", Path(ref_audio).expanduser().resolve(), "--ref-text", ref_text,
                "--out", Path(out).expanduser().resolve(), "--seeds", str(seeds)]
    return subprocess.run([str(c) for c in cmd], env=env).returncode


def ming(home: Path, *, text: str, out: str, voice: str | None = None, ref_audio: str | None = None,
         ref_text: str | None = None, instruct: str | None = None, seed: int | None = None) -> int:
    root = home / "ming"
    py = venv_python(root / "venv")
    if not (py.exists() and (root / "model" / "model.safetensors").exists()):
        print("Ming 還沒裝：media_kit.py install ming（只限 Apple Silicon Mac）")
        return 1
    cmd = [py, HERE / "ming_tts.py", "--home", root, "--text", text, "--out", Path(out).expanduser().resolve()]
    if voice:
        cmd += ["--voice", voice]
    if instruct:
        cmd += ["--instruct", instruct]
    if ref_audio:
        cmd += ["--ref-audio", Path(ref_audio).expanduser().resolve(), "--ref-text", ref_text or ""]
    if seed is not None:
        cmd += ["--seed", str(seed)]
    return subprocess.run([str(c) for c in cmd], env={**os.environ, "PYTHONUTF8": "1"}).returncode


def cmd_ming(args: argparse.Namespace) -> int:
    picked = sum(bool(x) for x in (args.voice, args.ref_audio, args.instruct))
    if not (args.text and args.out) or picked != 1 or (bool(args.ref_audio) != bool(args.ref_text)):
        print("需要 --text、--out，再加下面其中一種：--voice <內建聲音>、--instruct <用文字描述聲音>、"
              "--ref-audio 與 --ref-text（逐字稿要一字不差）。")
        return 2
    return ming(args.home, text=args.text, out=args.out, voice=args.voice, ref_audio=args.ref_audio,
                ref_text=args.ref_text, instruct=args.instruct, seed=args.seed)


def drama3(home: Path, *, text: str, out: str, ref_audio: str | None = None, ref_text: str | None = None) -> int:
    root = home / "drama3"
    py = venv_python(home / "mlx-audio" / "venv")
    if not apple_silicon():
        print("drama3 只給 Apple Silicon Mac 用；NVIDIA 電腦用 voice-reply 的 drama3-local plan 架伺服器。")
        return 1
    if not (py.exists() and (root / "model" / "config.json").exists()):
        print("Drama 3 還沒裝：media_kit.py install drama3 先列下載量，使用者同意後加 --yes。")
        return 1
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    cmd = [py, HERE / "drama3_tts.py", "--home", root, "--text", text, "--out", Path(out).expanduser().resolve()]
    if ref_audio:
        cmd += ["--ref-audio", Path(ref_audio).expanduser().resolve(), "--ref-text", ref_text or ""]
    # Everything is on disk: stay offline so a confidential line never needs the network.
    env = {**os.environ, "PYTHONUTF8": "1", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    return subprocess.run([str(c) for c in cmd], env=env).returncode


def voice_design(home: Path, *, description: str | None = None, text: str | None = None, out: str | None = None,
                 film: str | None = None, seed: int = 7, cfg: float = 4.0) -> int:
    """One clip (description + text -> out) or every character of a film.json (out/voice/ref_<id>.wav, skipped
    when it exists), the way upstream's voices stage does it."""
    root, py = home / "breeze-tts2", venv_python(home / "mlx-audio" / "venv")
    if not apple_silicon():
        print("voice-design 只給 Apple Silicon Mac 用；NVIDIA 電腦照 local-ai-short-film 上游的 voices 階段。")
        return 1
    if not (py.exists() and (root / "model" / "config.json").exists()):
        print("Breeze TTS 2 還沒裝：media_kit.py install breezetts 先列下載量，使用者同意後加 --yes。")
        return 1
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    work = Path(tempfile.mkdtemp(prefix="breeze_"))
    single = None   # --out of a single clip: rendered in the work folder, then moved over whatever was there
    if film:
        fdir = Path(film).expanduser().resolve()
        cfgj = json.loads((fdir / "film.json").read_text(encoding="utf-8"))
        seeds = cfgj.get("seeds", {})
        jobs, missing = [], []
        for k, c in cfgj.get("chars", {}).items():
            if not (c.get("voice_design") and c.get("voice_sample")):
                missing.append(k)
                continue
            jobs.append({"name": f"ref_{k}", "text": c["voice_sample"], "instruction": c["voice_design"],
                         "seed": int(seeds.get(f"voice_{k}", 7))})
        if missing:
            print(f"STOP：這些角色沒寫 voice_design 或 voice_sample：{'、'.join(missing)}（性別與年齡要寫明，不猜）。")
            return 2
        out_dir = fdir / "out" / "voice"
    else:
        if not (description and text and out):
            print("要給 --description、--text、--out，或 --film <片資料夾>。")
            return 2
        dst = Path(out).expanduser().resolve()
        if dst.suffix.lower() != ".wav":   # the runner writes WAV only; never touch a same-named .wav behind the caller's back
            shutil.rmtree(work, ignore_errors=True)
            print(f"STOP：--out 要是 .wav（Breeze TTS 2 只寫 WAV）：{dst.name}")
            return 2
        jobs = [{"name": dst.stem, "text": text, "instruction": description, "seed": seed, "cfg": cfg}]
        single, out_dir = dst, work / "single"
    sys.path.insert(0, str(HERE))
    from breeze_tts import design_gaps
    gaps = design_gaps(jobs)
    if gaps:
        shutil.rmtree(work, ignore_errors=True)
        print(f"STOP：聲音描述沒寫明性別或年齡：{'、'.join(gaps)}（先問使用者，不猜）。")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = work / "jobs.json"
    spec.write_text(json.dumps({"out_dir": str(out_dir), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONUTF8": "1"}
    t0 = time.time()
    done = subprocess.run([str(py), str(HERE / "breeze_tts.py"), "--home", str(root), "--jobs", str(spec)], env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    made = False
    if single:
        fresh = out_dir / f"{single.stem}.wav"   # breeze_tts.py names the file <job name>.wav
        if done.returncode == 0 and fresh.exists():
            single.parent.mkdir(parents=True, exist_ok=True)
            keep_previous(single)
            shutil.move(str(fresh), str(single))
            made = True
    shutil.rmtree(work, ignore_errors=True)
    ok = 0
    for line in done.stdout.splitlines():
        if line.startswith("TAKE "):
            t = json.loads(line[5:])
            ok += bool(t.get("ok"))
            if single and made:
                t["file"] = str(single)
            print((f"[ok] {t['file']}" + (" （已存在，略過）" if t.get("skipped") else f"  {t['seconds']}s  音長 {t['audio_seconds']}s"))
                  if t.get("ok") else f"[fail] {t['name']}：{t['error']}", flush=True)
    if done.returncode != 0 or ok < len(jobs) or (single and not made):
        print((done.stdout + done.stderr)[-1200:])
        print("STOP：Breeze TTS 2 有工作沒做完。")
        return 1
    print(f"Breeze TTS 2 完成 {ok} 段，{time.time() - t0:.0f}s。提醒：{BREEZE_TTS_LICENSE}。")
    return 0


def cmd_voice_design(args: argparse.Namespace) -> int:
    return voice_design(args.home, description=read_text_arg(args.description) if args.description else None,
                        text=read_text_arg(args.text) if args.text else None, out=args.out, film=args.film,
                        seed=args.seed, cfg=args.cfg)


def cmd_drama3(args: argparse.Namespace) -> int:
    if not (args.text and args.out) or bool(args.ref_audio) != bool(args.ref_text):
        print("需要 --text、--out；參考聲音要 --ref-audio 與 --ref-text 一起給（逐字稿要一字不差）。"
              "沒給參考音時聲音每次都不同，只拿來試裝。")
        return 2
    return drama3(args.home, text=args.text, out=args.out, ref_audio=args.ref_audio, ref_text=args.ref_text)


def ace_lm(home: Path) -> str | None:
    """The LM to pin: already on disk, and the 4B one only where memory allows it."""
    ck = home / "ace-step" / "code" / "checkpoints"
    order = [ACE_LM_BIG, ACE_LM_SMALL] if unified_memory_gb() >= ACE_BIG_LM_RAM_GB else [ACE_LM_SMALL]
    return next((n for n in order if (ck / n / "config.json").exists()), None)


def ace_url(path: str) -> str:
    return f"http://{ACE_HOST}:{ACE_PORT}{path}"


def ace_health() -> dict | None:
    """/health answers before the models are loaded (they load lazily on the first request);
    /v1/models stays empty until then, so it cannot tell an idle ACE-Step server from something else."""
    try:
        with urllib.request.urlopen(ace_url("/health"), timeout=3) as r:
            data = json.load(r)
    except Exception:
        return None
    return data if "ACE-Step" in json.dumps(data) else None


def ace_post(path: str, body: dict, timeout: int = 120) -> dict:
    req = urllib.request.Request(ace_url(path), data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def port_busy() -> bool:
    import socket
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((ACE_HOST, ACE_PORT)) == 0


def pid_alive(pid: int) -> bool:
    try:
        done, _ = os.waitpid(pid, os.WNOHANG)   # reap it if it is our own exited child
        if done == pid:
            return False
    except ChildProcessError:
        pass
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def ace_server_pid(home: Path) -> int | None:
    f = home / "ace-step" / "server.pid"
    try:
        pid = int(f.read_text().strip())
    except (OSError, ValueError):
        return None
    cmdline = run(["ps", "-o", "command=", "-p", str(pid)]) or ""
    return pid if pid_alive(pid) and "acestep-api" in cmdline else None


def ace_start(home: Path, lm: str) -> int:
    root = home / "ace-step"
    code, log = root / "code", root / "server.log"
    env = {**os.environ, "PYTHONUTF8": "1", "TOKENIZERS_PARALLELISM": "false", "ACESTEP_LM_BACKEND": "mlx",
           "ACESTEP_INIT_LLM": "auto", "ACESTEP_CONFIG_PATH": ACE_DIT, "ACESTEP_LM_MODEL_PATH": lm}
    with open(log, "w", encoding="utf-8") as lf:
        proc = subprocess.Popen([str(venv_bin(code / ".venv", "acestep-api")), "--host", ACE_HOST, "--port", str(ACE_PORT)],
                                cwd=str(code), env=env, stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)
    (root / "server.pid").write_text(str(proc.pid))
    for _ in range(150):
        if proc.poll() is not None:
            raise SystemExit(f"STOP：ACE-Step 伺服器沒有起來（exit {proc.returncode}）；看 {log}")
        if ace_health():
            return proc.pid
        time.sleep(2)
    ace_stop(home)
    raise SystemExit(f"STOP：ACE-Step 伺服器 5 分鐘內沒有回應；看 {log}")


def ace_stop(home: Path) -> bool:
    import signal
    pid = ace_server_pid(home)
    if not pid:
        return False
    try:
        os.killpg(pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    for _ in range(30):
        if not pid_alive(pid):
            break
        time.sleep(1)
    else:
        os.killpg(pid, signal.SIGKILL)
    (home / "ace-step" / "server.pid").unlink(missing_ok=True)
    return True


def music3_ready(home: Path) -> bool:
    return venv_python(home / "mlx-audio" / "venv").exists() and (home / "music3" / "model" / "config.json").exists()


# Upstream's score recipe (shanshiba-workflow pipeline/example_D-7/music_scenes.py, read 2026-11-26): Music 3 makes
# purely instrumental film score only, never sung songs; the lyrics field holds ~14 [Instrumental] tags (fewer
# gives a take that is too short); the caption says no vocals in so many words; 3 seeds per cue; each take is
# split with BS-RoFormer and the one with the least vocal-like residue wins, so no long note masks the dialogue.
SCORE_LYRICS = "[Intro]\n" + "[Instrumental]\n" * 14 + "[Outro]\n[Instrumental]\n"
SCORE_NO_VOCALS = "Vocal: NONE. No singing, no humming, no choir, no vocal samples, no spoken words."
SCORE_DRY = ("Every note is short and detached. Absolutely NO choir, NO humming, NO vocal-like or breathy sounds, "
             "NO sustained synth pads that sound like voices.")


def music3_run(home: Path, *, caption: str, lyrics: str, secs: float, seeds: list[int], out: Path, name: str,
               steps: int = 30) -> list[dict]:
    """Render one Music 3 take per seed (model loaded once); returns the TAKE records."""
    out.mkdir(parents=True, exist_ok=True)
    lyrics_file = out / f"{name}_lyrics.txt"
    lyrics_file.write_text(lyrics, encoding="utf-8")
    cmd = [venv_python(home / "mlx-audio" / "venv"), HERE / "music3_song.py", "--home", home / "music3",
           "--caption", caption, "--lyrics-file", lyrics_file, "--secs", str(secs),
           "--seeds", *[str(s) for s in seeds], "--steps", str(steps), "--out-dir", out, "--name", name]
    env = {**os.environ, "PYTHONUTF8": "1", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    takes, tail = [], []
    proc = subprocess.Popen([str(c) for c in cmd], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    for line in proc.stdout:
        if line.startswith("TAKE "):
            take = json.loads(line[5:])
            takes.append(take)
            print((f"[ok] {take['file']}  {take['seconds']}s  音長 {take['audio_seconds']}s  峰值 {take['peak_gb']}GB"
                   if take["ok"] else f"[fail] seed {take['seed']}：{take['error']}"), flush=True)
        elif line.startswith("[load]"):
            print(f"Music 3 載入 {line.split()[1]}", flush=True)
        else:
            tail = (tail + [line.rstrip()])[-15:]
    if proc.wait() != 0 and not any(t.get("ok") for t in takes):
        print("\n".join(tail))
    return takes


def mean_db(path: Path) -> float | None:
    """Mean loudness (RMS-based) from ffmpeg volumedetect; None when ffmpeg cannot read it."""
    done = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                          capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", done.stderr)
    if not m:
        return None
    return -120.0 if m.group(1) == "-inf" else float(m.group(1))


def score(home: Path, *, style: str, secs: float, out: str, name: str = "bed", seeds: int = 3, seed: int = 61,
          bpm: int | None = None, key: str | None = None, check: bool = True) -> int:
    """Purely instrumental score with Music 3, picked the way upstream does: least vocal residue wins."""
    if not apple_silicon():
        print("score 只給 Apple Silicon Mac 用。")
        return 1
    if not music3_ready(home):
        print("Music 3 還沒裝：media_kit.py install music3 先列下載量，使用者同意後加 --yes。")
        return 1
    if not 5 <= secs <= 300:
        print("--secs 是這段配樂需要的長度，5–300 秒（上游一段最多 300 秒）。")
        return 2
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    if check and not component_status(home)["separator"]["installed"]:
        print("挑版要用人聲分離：先 media_kit.py install separator，或加 --no-check 跳過（就不會挑掉夾人聲的版本）。")
        return 1
    outdir = Path(out).expanduser().resolve()
    tempo = " ".join(x for x in (f"BPM {bpm}," if bpm else "", f"key {key}." if key else "") if x)
    caption = (f"Genre: {style.strip().rstrip('.')}, purely instrumental film score. {tempo}".strip() + "\n"
               + SCORE_NO_VOCALS + "\n" + SCORE_DRY)
    ceiling = min(300.0, max(secs + 8, 40.0))
    print(f"Music 3 配樂：{seeds} 版、需要 {secs:.0f} 秒（上限 {ceiling:.0f} 秒）…", flush=True)
    takes = music3_run(home, caption=caption, lyrics=SCORE_LYRICS, secs=ceiling,
                       seeds=list(range(seed, seed + seeds)), out=outdir, name=name)
    ranked = []
    for t in (t for t in takes if t.get("ok")):
        dur = t["audio_seconds"]
        resid = None
        if check:
            sep = outdir / f"{name}_s{t['seed']}_stems"
            exe = venv_bin(home / "separator" / "venv", "audio-separator")
            # --mdxc_overlap 2: about 4x faster; enough to rank takes (it is not the delivered audio)
            subprocess.run([str(c) for c in [exe, t["file"], "--model_filename", SEP_MODEL, "--model_file_dir",
                            home / "separator" / "models", "--output_dir", sep, "--output_format", "WAV",
                            "--mdxc_overlap", "2"]], capture_output=True)
            voc = next(iter(sep.glob("*Vocals*.wav")), None)
            inst = next(iter(sep.glob("*Instrumental*.wav")), None)
            v, i = (mean_db(voc), mean_db(inst)) if voc and inst else (None, None)
            resid = round(10 ** ((v - i) / 20), 3) if v is not None and i is not None else None
        rank = (resid if resid is not None else 0.5) + (1.0 if dur < secs * 0.6 else 0.0) + (0.03 if dur < secs else 0.0)
        ranked.append({**t, "vocal_residue": resid, "rank": round(rank, 3)})
        print(f"  seed {t['seed']}：音長 {dur}s（需要 {secs:.0f}s）"
              + (f"、人聲殘留 {resid}" if resid is not None else ""), flush=True)
    ranked.sort(key=lambda r: r["rank"])
    meta = {"engine": "MiniMax Music 3（純器樂配樂，照上游 music_scenes.py）", "model": MUSIC3_MODEL,
            "license": "MiniMax-Music3 Community License",
            "obligations": MUSIC3_OBLIGATIONS, "style": style, "caption": caption, "lyrics": SCORE_LYRICS,
            "need_seconds": secs, "ceiling_seconds": ceiling, "takes": ranked, "pick": ranked[0]["file"] if ranked else None,
            "made_at": dt.datetime.now().isoformat(timespec="seconds")}
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"{name}_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if not ranked:
        return 1
    best = ranked[0]
    print(f"PICK {best['file']}（seed {best['seed']}）" + ("；比需要的短，後製時循環接上（交叉淡化）" if best["audio_seconds"] < secs else ""))
    print("提醒：" + MUSIC3_OBLIGATIONS)
    return 0


def ace_song(home: Path, *, lyrics: str, style: str, secs: float, out: str, name: str = "song", seeds: int = 4,
             seed: int = 1, bpm: int | None = None, key: str | None = None, time_signature: str | None = None,
             language: str = "zh", steps: int = 8, keep_server: bool = False) -> int:
    ck = home / "ace-step" / "code" / "checkpoints"
    lm = ace_lm(home)
    if not apple_silicon():
        print("song 只給 Apple Silicon Mac 用；NVIDIA 電腦照 references/song-vocals.md〈在哪裡跑〉走上游 ComfyUI。")
        return 1
    if not (venv_bin(home / "ace-step" / "code" / ".venv", "acestep-api").exists() and (ck / ACE_DIT).exists() and lm):
        print("ACE-Step 還沒裝好：media_kit.py install acestep --dry-run 看下載量，使用者同意後加 --yes。")
        return 1
    if not 10 <= secs <= 600:
        print("--secs 要在 10–600 秒之間（ACE-Step 的限制）。")
        return 2
    before = {p.name for p in ck.iterdir() if p.is_dir()}
    started = False
    if ace_health() is None:
        if port_busy():
            print(f"STOP：{ACE_HOST}:{ACE_PORT} 被別的程式佔用，不是 ACE-Step；關掉它或改天再跑。")
            return 1
        print(f"啟動本機 ACE-Step 伺服器（只聽 {ACE_HOST}:{ACE_PORT}，LM {lm}）…", flush=True)
        ace_start(home, lm)
        started = True
    else:
        print("沿用已經在跑的 ACE-Step 伺服器。", flush=True)
    outdir = Path(out).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    base = {"prompt": style, "lyrics": lyrics, "vocal_language": language, "thinking": True,
            "audio_duration": secs, "batch_size": 1, "inference_steps": steps, "use_random_seed": False,
            "audio_format": "wav", "model": ACE_DIT}
    for k, v in (("bpm", bpm), ("key_scale", key), ("time_signature", time_signature)):
        if v:
            base[k] = v
    takes, rc = [], 0
    try:
        for s in range(seed, seed + seeds):
            t0 = time.time()
            tid = ace_post("/release_task", {**base, "seed": s})["data"]["task_id"]
            item: dict = {}
            while time.time() - t0 < max(900, secs * 15):
                time.sleep(3)
                item = ace_post("/query_result", {"task_id_list": [tid]})["data"][0]
                if item.get("status") in (1, 2):
                    break
            results = json.loads(item.get("result") or "[]") if item.get("status") == 1 else []
            if not results:
                rc = 1
                print(f"[fail] seed {s}：{json.dumps(item, ensure_ascii=False)[:400]}")
                takes.append({"seed": s, "ok": False})
                continue
            a = results[0]
            dst = outdir / f"{name}_s{s}.wav"
            with urllib.request.urlopen(ace_url(a["file"]), timeout=600) as r, open(dst, "wb") as f:
                shutil.copyfileobj(r, f)
            took = round(time.time() - t0, 1)
            takes.append({"seed": s, "ok": True, "file": str(dst), "seconds": took, "metas": a.get("metas"),
                          "dit_model": a.get("dit_model"), "lm_model": a.get("lm_model")})
            print(f"[ok] {dst}  {took}s  metas={json.dumps(a.get('metas'), ensure_ascii=False)}", flush=True)
    finally:
        if started and not keep_server:
            ace_stop(home)
    new = sorted({p.name for p in ck.iterdir() if p.is_dir()} - before)
    if new:
        print(f"注意：伺服器這次自己下載了 {new}（在 {ck}）；告訴使用者，不要的話移到垃圾桶。")
    meta = {"engine": "ACE-Step 1.5", "dit": ACE_DIT, "lm": lm, "license": "MIT", "style": style, "lyrics": lyrics,
            "secs": secs, "bpm": bpm, "key": key, "time_signature": time_signature, "language": language,
            "steps": steps, "takes": takes, "new_downloads": new,
            "made_at": dt.datetime.now().isoformat(timespec="seconds")}
    (outdir / f"{name}_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return rc


def yue2_ready(home: Path) -> bool:
    root = home / "yue2"
    return (venv_bin(root / "code" / ".venv", "mlx-yue").exists() and (root / "converted" / "conversion.json").exists()
            and (root / "model" / "vae").is_dir())


def yue2_song(home: Path, *, lyrics: str, style: str, secs: float = 150, out: str, name: str = "song", seeds: int = 12,
              seed: int = 1, mode: str = "melody", bpm: int | None = None) -> int:
    """Upstream's YuE2 "v14" recipe on Apple Silicon: melody planning, 8-bit AR, one take per seed, secs as a ceiling."""
    root = home / "yue2"
    if not apple_silicon():
        print("song --engine yue2 只給 Apple Silicon Mac 用；NVIDIA 電腦照 references/song-vocals.md〈在哪裡跑〉走上游 ComfyUI。")
        return 1
    if not yue2_ready(home):
        print("YuE2 還沒裝好：media_kit.py install yue2 先列下載量，使用者同意後加 --yes。")
        return 1
    if not 10 <= secs <= 360:
        print("--secs 是最長秒數，10–360 秒（模型最多約 6 分鐘；上游預設 150，模型可能提早結束）。")
        return 2
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    if bpm and "bpm" not in style.lower():
        style = f"{style.strip().rstrip(',')}, {bpm} BPM"     # YuE2 takes the tempo as the last style tag
    exe = venv_bin(root / "code" / ".venv", "mlx-yue")
    outdir = Path(out).expanduser().resolve()
    runs = outdir / ".yue2-runs"
    runs.mkdir(parents=True, exist_ok=True)
    # mlx-Yue refuses to start with PyTorch's MPS fallback or fast-math switched on (they are not its validated path);
    # film_mac.py sets the fallback for H3, so drop both here, together with film_mac's start-up patches.
    drop = {"PYTORCH_ENABLE_MPS_FALLBACK", "PYTORCH_MPS_FAST_MATH", "MEDIA_KIT_FILM_MAC", "PYTHONPATH"}
    env = {**{k: v for k, v in os.environ.items() if k not in drop},
           "MLX_ENABLE_TF32": "0", "HF_HUB_OFFLINE": "1", "PYTHONUTF8": "1"}
    takes, rc = [], 0
    for s in range(seed, seed + seeds):
        t0 = time.time()
        run_dir = runs / f"{name}_s{s}_{int(t0)}"     # a fresh name every time: a failed run's leftovers block reuse
        req = runs / f"{run_dir.name}.request.json"
        log = runs / f"{run_dir.name}.log"
        req.write_text(json.dumps({"id": name, "style": style, "lyrics": lyrics, "cot": mode, "seed": s,
                                   "semantic_sampling": {"max_tokens": int(secs * YUE2_TOKENS_PER_SEC)}},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        with open(log, "w", encoding="utf-8") as lf:
            try:
                done = subprocess.run([str(c) for c in [exe, "generate", req, "--output", run_dir, "--model",
                                       root / "converted", "--vae", root / "model" / "vae", "--precision", "8bit",
                                       "--offline"]], cwd=root / "code", env=env, stdout=lf, stderr=subprocess.STDOUT,
                                      timeout=max(1800, secs * 30))
                code = done.returncode
            except subprocess.TimeoutExpired:
                code = -1
        audio = run_dir / "audio.flac"
        if code != 0 or not audio.exists():
            rc = 1
            tail = [l for l in log.read_text(encoding="utf-8", errors="replace").replace("\r", "\n").splitlines() if l.strip()][-6:]
            print(f"[fail] seed {s}（log：{log}）\n  " + "\n  ".join(tail))
            takes.append({"seed": s, "ok": False, "log": str(log)})
            continue
        dst = outdir / f"{name}_s{s}.flac"
        shutil.move(str(audio), dst)
        result = json.loads((run_dir / "result.json").read_text(encoding="utf-8")) if (run_dir / "result.json").exists() else {}
        plan = json.loads((run_dir / "plan.json").read_text(encoding="utf-8")) if (run_dir / "plan.json").exists() else {}
        abc = plan.get("abc") or (plan.get("request") or {}).get("abc")
        if isinstance(abc, str) and abc.strip():
            dst.with_suffix(".abc").write_text(abc, encoding="utf-8")
        took = round(time.time() - t0, 1)
        secs_out = round(result.get("audio_seconds") or 0, 2) or None
        takes.append({"seed": s, "ok": True, "file": str(dst), "seconds": took, "audio_seconds": secs_out,
                      "abc": str(dst.with_suffix(".abc")) if dst.with_suffix(".abc").exists() else None,
                      "run": str(run_dir)})
        print(f"[ok] {dst}  {took}s  音長 {secs_out}s", flush=True)
    meta = {"engine": f"YuE2（mlx-Yue，8-bit，{mode} 規劃）", "model": YUE2_MODEL,
            "code_commit": git_head(root / "code"), "license": YUE2_LICENSE, "style": style, "lyrics": lyrics,
            "ceiling_seconds": secs, "mode": mode, "takes": takes,
            "made_at": dt.datetime.now().isoformat(timespec="seconds")}
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"{name}_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if any(t["ok"] for t in takes):
        print("提醒：YuE2 " + YUE2_LICENSE)
    return rc


def read_text_arg(value: str) -> str:
    p = Path(value).expanduser()
    try:   # a long text is not a path: the OS refuses names over 255 bytes ("File name too long")
        is_file = p.is_file()
    except OSError:
        is_file = False
    return p.read_text(encoding="utf-8").strip() if is_file else value


def cmd_song(args: argparse.Namespace) -> int:
    lyrics = read_text_arg(args.lyrics)
    if not lyrics.strip():
        print("--lyrics 是空的；這個指令只做有人唱歌詞的歌，純配樂用 score（見 references/song-vocals.md 開頭）。")
        return 2
    if not args.engine:
        print("要指定 --engine：不營利用 yue2（CC BY-NC 4.0），要營利或不確定用 acestep（MIT）；"
              "選路見 references/song-vocals.md。")
        return 2
    if args.engine == "yue2":
        ignored = [f for f, v in (("--key", args.key), ("--time-signature", args.time_signature),
                                  ("--keep-server", args.keep_server)) if v]
        if ignored:
            print(f"注意：YuE2 不用 {'、'.join(ignored)}；調性等要求寫進風格標籤。")
        return yue2_song(args.home, lyrics=lyrics, style=read_text_arg(args.style), secs=args.secs or 150,
                         out=args.out, name=args.name, seeds=args.seeds or 12, seed=args.seed, mode=args.yue_mode,
                         bpm=args.bpm)
    if not args.secs:
        print("ACE-Step 要給 --secs（歌長，10–600 秒）。")
        return 2
    return ace_song(args.home, lyrics=lyrics, style=read_text_arg(args.style), secs=args.secs, out=args.out,
                    name=args.name, seeds=args.seeds or 4, seed=args.seed, bpm=args.bpm, key=args.key,
                    time_signature=args.time_signature, language=args.language, steps=args.steps,
                    keep_server=args.keep_server)


def cmd_score(args: argparse.Namespace) -> int:
    return score(args.home, style=read_text_arg(args.style), secs=args.secs, out=args.out, name=args.name,
                 seeds=args.seeds, seed=args.seed, bpm=args.bpm, key=args.key, check=not args.no_check)


def cmd_song_server(args: argparse.Namespace) -> int:
    pid = ace_server_pid(args.home)
    if args.action == "stop":
        print("已停止 ACE-Step 伺服器。" if ace_stop(args.home) else "沒有由本工具箱啟動、還在跑的 ACE-Step 伺服器。")
        return 0
    alive = ace_health() is not None
    print(f"ACE-Step 伺服器：{'在跑' if alive else '沒在跑'}（{ACE_HOST}:{ACE_PORT}）"
          + (f"，pid {pid}（本工具箱啟動）" if pid else "") + f"；固定用的 LM：{ace_lm(args.home)}")
    return 0


def image_size(path: Path) -> tuple[int, int] | None:
    out = run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)])
    vals = [int(l.split(":")[1]) for l in (out or "").splitlines() if l.strip().startswith("pixel")]
    return (vals[0], vals[1]) if len(vals) == 2 else None


def fit_size(w: int, h: int, max_side: int = QWEN_MAX_SIDE) -> tuple[int, int]:
    scale = min(1.0, max_side / max(w, h))
    return max(16, int(w * scale) // 16 * 16), max(16, int(h * scale) // 16 * 16)


def edit(home: Path, *, images: list[str], prompt: str, out: str, fast: bool = False, steps: int | None = None,
         seed: int | None = None, width: int | None = None, height: int | None = None) -> int:
    root = home / "mflux"
    exe, model = venv_bin(root / "venv", "mflux-generate-qwen-edit"), qwen_model_dir(home)
    if not apple_silicon():
        print("edit 只給 Apple Silicon Mac 用；其他電腦用 Agent 內建的生圖／改圖工具（image-generator）。")
        return 1
    if not (exe.exists() and (model / "transformer").exists()):
        print("本機改圖還沒裝：media_kit.py install qwenedit 先列下載量，使用者同意後加 --yes。")
        return 1
    if fast and not qwen_lightning(home).exists():
        print("沒有 Lightning LoRA，不能用快速模式：重跑 install qwenedit --yes 補上，或加 --quality standard。")
        return 1
    srcs = [Path(i).expanduser().resolve() for i in images]
    missing = [str(s) for s in srcs if not s.is_file()]
    if missing:
        print("找不到輸入圖：" + "、".join(missing))
        return 2
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    if not (width and height):
        size = image_size(srcs[0])
        if not size:
            print("讀不到輸入圖的尺寸；請加 --width 與 --height。")
            return 2
        width, height = fit_size(*size)
    dst = Path(out).expanduser().resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with pending_path(dst) as new:
        cmd = [exe, "--model", model, "--base-model", QWEN_EDIT_BASE, "--image-paths", *srcs, "--prompt", prompt,
               "--width", str(width), "--height", str(height), "--output", new,
               "--no-exif"]   # mflux writes the prompt into the PNG by default; prompts can carry private details
        if fast:
            # Baking the LoRA into the q4 weights kept only 57% of it (mflux warns); applied at run time it is
            # whole and no slower. Even so, 4 steps over-saturate colours and can ghost the edit (2026-11-26 test),
            # so it is opt-in for quick drafts and 20 steps stays the default.
            cmd += ["--steps", str(steps or 4), "--guidance", "1.0", "--lora", qwen_lightning(home), "1.0", "--no-bake-lora"]
        else:
            cmd += ["--steps", str(steps or 20)]
        if seed is not None:
            cmd += ["--seed", str(seed)]
        # Everything is on disk, so stay offline: a private photo edit never needs the network.
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
        print(f"本機改圖：{width}×{height}，{'快速 4 步（Lightning）' if fast else f'標準 {steps or 20} 步'}…", flush=True)
        t0 = time.time()
        done = subprocess.run([str(c) for c in cmd], env=env, capture_output=True, text=True)
        if done.returncode != 0 or not new.exists():
            print((done.stdout + done.stderr)[-1500:])
            print(f"STOP：改圖失敗（exit {done.returncode}）。")
            return done.returncode or 1
        keep_previous(dst)
        os.replace(new, dst)
        print(f"[ok] {dst}  {time.time() - t0:.0f}s")
        return 0


def image(home: Path, *, prompt: str, out: str, width: int = 1024, height: int = 1024, steps: int | None = None,
          seed: int | None = None, loras: list[str] | None = None) -> int:
    """Text-to-image with Qwen-Image 2.1 (8-bit at load), offline. Width and height are rounded to multiples of 16."""
    root = home / "mflux"
    exe, model = venv_bin(root / "venv", "mflux-generate-qwen-2.1"), qwen_image_dir(home)
    if not apple_silicon():
        print("image 只給 Apple Silicon Mac 用；其他電腦用 Agent 內建的生圖或 Codex CLI 生圖（image-generator）。")
        return 1
    if not (exe.exists() and (model / "transformer").exists()):
        print("本機生圖還沒裝：media_kit.py install qwenimage 先列下載量，使用者同意後加 --yes。")
        return 1
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    width, height = max(256, width // 16 * 16), max(256, height // 16 * 16)
    dst = Path(out).expanduser().resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with pending_path(dst) as new:
        cmd = [exe, "--model", model, "--base-model", QWEN_IMAGE_BASE, "-q", "8", "--prompt", prompt,
               "--width", str(width), "--height", str(height), "--steps", str(steps or QWEN_IMAGE_STEPS),
               "--output", new, "--no-exif"]   # no prompt in the PNG
        if seed is not None:
            cmd += ["--seed", str(seed)]
        for spec in loras or []:   # PATH or PATH:SCALE; not baked in, so a small character LoRA keeps all of its update
            path, _, scale = spec.rpartition(":") if spec.rpartition(":")[2].replace(".", "", 1).isdigit() else (spec, "", "1.0")
            cmd += ["--lora", str(Path(path).expanduser().resolve()), scale]
        if loras:
            cmd += ["--no-bake-lora"]
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
        print(f"本機生圖（Qwen-Image 2.1）：{width}×{height}，{steps or QWEN_IMAGE_STEPS} 步…", flush=True)
        t0 = time.time()
        done = subprocess.run([str(c) for c in cmd], env=env, capture_output=True, text=True)
        if done.returncode != 0 or not new.exists():
            print((done.stdout + done.stderr)[-1500:])
            print(f"STOP：生圖失敗（exit {done.returncode}）。")
            return done.returncode or 1
        keep_previous(dst)
        os.replace(new, dst)
        print(f"[ok] {dst}  {time.time() - t0:.0f}s  （{QWEN_IMAGE_LICENSE}）")
        return 0


def upscale(home: Path, *, src: str, out: str, shot: str, width: int = 1920, height: int = 1080) -> int:
    """Near/medium: Apple's built-in scaler at 4x, then scaled to width x height. Wide/dance: FlashVSR+ turbo at 2x,
    then scaled. The source's audio is copied over unchanged."""
    if not apple_silicon():
        print("upscale 只給 Apple Silicon Mac 用；NVIDIA 電腦照 local-ai-short-film 上游的 RTX VSR／FlashVSR。")
        return 1
    if not upscale_ready(home):
        print("放大還沒裝好：media_kit.py install upscale 先列下載量，使用者同意後加 --yes。")
        return 1
    if ace_health():
        print("STOP：ACE-Step 伺服器還開著，兩個大模型一起跑記憶體不夠；先 media_kit.py song-server stop。")
        return 1
    srcp, dst = Path(src).expanduser().resolve(), Path(out).expanduser().resolve()
    if not srcp.is_file():
        print(f"找不到輸入影片：{srcp}")
        return 2
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(srcp)], capture_output=True, text=True).stdout.strip()
    try:
        w, h = (int(x) for x in probe.split(",")[:2])
    except ValueError:
        print(f"讀不到影片尺寸：{srcp}")
        return 2
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                     "-of", "csv=p=0", str(srcp)], capture_output=True, text=True).stdout.strip())
    dst.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="upscale_", dir=str(dst.parent)))
    t0 = time.time()
    try:
        if shot in UPSCALE_NEAR:
            big = work / "vt.mov"
            done = subprocess.run([str(vt_bin(home)), str(srcp), str(big), "4"], capture_output=True, text=True)
            if done.returncode != 0 or not big.exists():
                print((done.stdout + done.stderr)[-1200:])
                print("STOP：Apple 內建放大失敗（這台的 macOS 或尺寸不支援時會這樣）。")
                return 1
            engine = f"Apple VTSuperResolutionScaler 4x（{w}x{h}→{w * 4}x{h * 4}）"
        else:
            plain = work / "src_x264.mp4"   # VideoToolbox could not decode H3 clips; vpipe then doubled the frames
            audio_in = ["-i", str(srcp)] if has_audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            step(["ffmpeg", "-v", "error", "-y", "-i", srcp, *audio_in, "-map", "0:v:0", "-map", "1:a:0", "-shortest",
                  "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "10", "-c:a", "aac", plain])
            tw, th = 2 * w, 2 * h
            gw, gh = -(-tw // 128) * 128, -(-th // 128) * 128   # the generator works on multiples of 128
            big = work / "flashvsr.mp4"
            root = home / "flashvsr"
            cfg = [f"load-video::input_url={plain}", f"load-audio::input_url={plain}",
                   f"upscale-in::width={gw}", f"upscale-in::height={gh}", f"generate-video::width={gw}",
                   f"generate-video::height={gh}", f"squeeze-out::width={tw}", f"squeeze-out::height={th}",
                   f"save-video::output_url={big}"]
            cmd = [str(vpipe_bin(home)), "--launch", str(root / "vpipe" / FLASHVSR_PIPELINE)]
            for c in cfg:
                cmd += ["--stage-cfg", c]
            done = subprocess.run(cmd, cwd=root, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            if done.returncode != 0 or not big.exists():
                print((done.stdout + done.stderr)[-1500:])
                print("STOP：FlashVSR+ 放大失敗。")
                return 1
            engine = f"FlashVSR+ turbo 2x（vpipe，{w}x{h}→{tw}x{th}）"
        maps = ["-map", "0:v:0"] + (["-map", "1:a:0", "-c:a", "copy"] if has_audio else [])
        step(["ffmpeg", "-v", "error", "-y", "-i", big, "-i", srcp, *maps, "-vf", f"scale={width}:{height}:flags=lanczos",
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"[ok] {dst}  {engine} → {width}x{height}  {time.time() - t0:.0f}s")
    return 0


def cmd_upscale(args: argparse.Namespace) -> int:
    try:
        w, h = (int(x) for x in args.size.lower().split("x"))
    except ValueError:
        print("--size 要寫成 寬x高，例如 1920x1080。")
        return 2
    return upscale(args.home, src=args.input, out=args.out, shot=args.shot, width=w, height=h)


def cmd_image(args: argparse.Namespace) -> int:
    return image(args.home, prompt=read_text_arg(args.prompt), out=args.out, width=args.width, height=args.height,
                 steps=args.steps, seed=args.seed, loras=args.lora)


def cmd_lora_dataset(args: argparse.Namespace) -> int:
    return lora_dataset(args.home, ref=args.ref, trigger=args.trigger, desc=args.desc, out=args.out, n=args.n,
                        engines=args.engines)


def cmd_lora_train(args: argparse.Namespace) -> int:
    return lora_train(args.home, dataset=args.dataset, name=args.name, out=args.out, steps=args.steps, res=args.res,
                      rank=args.rank, lr=args.lr)


def cmd_edit(args: argparse.Namespace) -> int:
    return edit(args.home, images=args.image, prompt=read_text_arg(args.prompt), out=args.out,
                fast=args.quality == "fast", steps=args.steps, seed=args.seed, width=args.width, height=args.height)


def cmd_pron(args: argparse.Namespace) -> int:
    sys.path.insert(0, str(HERE))
    import pron_rules
    argv = ["--engine", args.engine, "--home", str(args.home)]
    argv += ["--list"] if args.list else ["--text", args.text or ""]
    if args.json:
        argv.append("--json")
    if not args.list and not args.text:
        print("要 --text（測試句子，只印出換字結果，不會合成）或 --list")
        return 2
    return pron_rules.main(argv)


def cmd_tts(args: argparse.Namespace) -> int:
    if args.jobs:
        return tts(args.home, jobs=args.jobs)
    if not (args.text and args.ref_audio and args.ref_text and args.out):
        print("需要 --text、--ref-audio、--ref-text、--out（或用 --jobs）。參考音的逐字稿要一字不差。")
        return 2
    return tts(args.home, text=args.text, ref_audio=args.ref_audio, ref_text=args.ref_text,
               out=args.out, seeds=args.seeds)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", type=Path, default=default_home(), help="MEDIA_KIT_HOME")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect").set_defaults(func=cmd_detect)
    p = sub.add_parser("install")
    p.add_argument("components", nargs="+", choices=COMPONENTS + ["all"])
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--yes", action="store_true",
                   help="drama3、breezetts、music3、yue2、acestep、qwenedit、qwenimage、upscale、h3local、h3motion、h3facerefine、vcswap、loratrain 下載量大，使用者同意後才加")
    p.set_defaults(func=cmd_install)
    sub.add_parser("status").set_defaults(func=cmd_status)
    p = sub.add_parser("sfx", help="找音效")
    p.add_argument("keywords", nargs="*")
    p.add_argument("--category")
    p.add_argument("--list-categories", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_sfx)
    p = sub.add_parser("stems", help="分離人聲／伴奏")
    p.add_argument("input")
    p.add_argument("--out")
    p.add_argument("--single", choices=["Vocals", "Instrumental"], help="只輸出其中一軌")
    p.add_argument("--format", default="wav", choices=["wav", "flac", "mp3"])
    p.add_argument("--fast", action="store_true", help="快約 4 倍，品質差異很小；長歌或記憶體小的電腦建議用")
    p.set_defaults(func=cmd_stems)
    p = sub.add_parser("tts", help="BreezyVoice 台灣腔配音")
    p.add_argument("--text")
    p.add_argument("--ref-audio")
    p.add_argument("--ref-text")
    p.add_argument("--out")
    p.add_argument("--seeds", type=int, default=2, help="做幾個版本讓人挑（預設 2；Mac 上每個約 5 分鐘）")
    p.add_argument("--jobs")
    p.set_defaults(func=cmd_tts)
    p = sub.add_parser("ming", help="Ming 3.0 配音（Apple Silicon）")
    p.add_argument("--text")
    p.add_argument("--out")
    p.add_argument("--voice", help="內建聲音，例如 灵楷、灵小柔")
    p.add_argument("--instruct", help="用文字描述聲音（聲音設計）；每次都會是新的聲音，只拿來試聽")
    p.add_argument("--ref-audio")
    p.add_argument("--ref-text")
    p.add_argument("--seed", type=int, help="固定抽樣 seed（同一句換 seed 重抽）")
    p.set_defaults(func=cmd_ming)
    p = sub.add_parser("drama3", help="Fish Audio Drama 3 配音（Apple Silicon，48GB 以上）")
    p.add_argument("--text", help="要念的文字；[語氣溫柔] 這類指示不會被念出來")
    p.add_argument("--out")
    p.add_argument("--ref-audio", help="參考聲音（只用本人、已同意者或設計出來的聲音）")
    p.add_argument("--ref-text", help="參考音的逐字稿，要一字不差")
    p.set_defaults(func=cmd_drama3)
    p = sub.add_parser("pron", help="讀音換字試跑：印出送進 TTS 引擎的文字，不合成")
    p.add_argument("--engine", default="all",
                   choices=["all", "ming", "breezyvoice", "breeze2", "drama3", "h3", "suno", "voxcpm2", "edge"])
    p.add_argument("--text", help="測試句子")
    p.add_argument("--list", action="store_true", help="列出這個引擎會用到的規則")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_pron)
    p = sub.add_parser("voice-design", help="用文字描述設計角色參考音（Breeze TTS 2，Apple Silicon，不能商用）")
    p.add_argument("--description", help="聲音描述（性別、年齡、口音、語氣；英文較穩，也可給文字檔路徑）")
    p.add_argument("--text", help="要念的句子（短劇用角色的 voice_sample）")
    p.add_argument("--out", help="輸出 .wav")
    p.add_argument("--film", help="短劇片資料夾：照 film.json 每個角色做 out/voice/ref_<角色>.wav（已存在就略過）")
    p.add_argument("--seed", type=int, default=7, help="單段時的 seed（短劇用 film.json 的 voice_<角色>，預設 7）")
    p.add_argument("--cfg", type=float, default=4.0)
    p.set_defaults(func=cmd_voice_design)
    p = sub.add_parser("song", help="唱詞歌（Apple Silicon）：--engine yue2（不營利）或 acestep（可營利）")
    p.add_argument("--engine", choices=["yue2", "acestep"], help="必填：不營利 yue2（CC BY-NC 4.0），營利或不確定 acestep（MIT）")
    p.add_argument("--lyrics", required=True, help="歌詞檔（或直接給文字），方括號段落標籤")
    p.add_argument("--style", required=True, help="風格標籤檔（或直接給文字），英文逗號關鍵字，語言放第一個")
    p.add_argument("--secs", type=float, help="acestep：歌長 10–600 秒（必填）；yue2：最長秒數 10–360（預設 150，可能提早結束）")
    p.add_argument("--out", required=True)
    p.add_argument("--name", default="song")
    p.add_argument("--seeds", type=int, help="做幾版讓人挑（每版一個 seed；預設 yue2 12 版、acestep 4 版）")
    p.add_argument("--seed", type=int, default=1, help="第一個 seed；之後依序加 1")
    p.add_argument("--yue-mode", choices=["melody", "full", "off"], default="melody",
                   help="yue2 的規劃模式：melody（上游 14 版預設，只規劃人聲旋律）、full、off")
    p.add_argument("--bpm", type=int, help="acestep 直接設定；yue2 會接在風格標籤最後")
    p.add_argument("--key", help='調性，例如 "C Major"、"A minor"')
    p.add_argument("--time-signature", help="2、3、4 或 6（6/8）")
    p.add_argument("--language", default="zh")
    p.add_argument("--steps", type=int, default=8, help="turbo 模型建議 8")
    p.add_argument("--keep-server", action="store_true", help="做完不關伺服器（之後用 song-server stop 關）")
    p.set_defaults(func=cmd_song)
    p = sub.add_parser("score", help="Music 3 純器樂配樂（Apple Silicon）：照上游做 3 版、挑人聲殘留最低的")
    p.add_argument("--style", required=True, help="曲風、情緒走向、配器（英文較穩；也可以給文字檔路徑），不必寫「不要人聲」")
    p.add_argument("--secs", type=float, required=True, help="這段需要的秒數，5–300；上限自動設成需要＋8 秒（至少 40）")
    p.add_argument("--out", required=True)
    p.add_argument("--name", default="bed")
    p.add_argument("--seeds", type=int, default=3, help="做幾版（上游 3 版）")
    p.add_argument("--seed", type=int, default=61, help="第一個 seed（上游用 61–63）")
    p.add_argument("--bpm", type=int)
    p.add_argument("--key", help='調性，例如 "F major"')
    p.add_argument("--no-check", action="store_true", help="不做人聲分離挑版（沒裝 separator 時）")
    p.set_defaults(func=cmd_score)
    p = sub.add_parser("song-server", help="ACE-Step 本機伺服器狀態／停止")
    p.add_argument("action", choices=["status", "stop"])
    p.set_defaults(func=cmd_song_server)
    p = sub.add_parser("edit", help="本機改圖（Qwen-Image-Edit-2511，Apple Silicon）")
    p.add_argument("--image", action="append", required=True, help="輸入圖；多張參考圖就重複這個參數")
    p.add_argument("--prompt", required=True, help="要怎麼改（中文可以；也可以給文字檔路徑）")
    p.add_argument("--out", required=True)
    p.add_argument("--quality", choices=["fast", "standard"], default="standard",
                   help="standard：20 步，忠於原圖（1024² 約 11 分鐘）；fast：Lightning 4 步，約 3 分鐘但顏色會偏，只用來試方向")
    p.add_argument("--steps", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("--width", type=int, help="預設照第一張輸入圖，長邊縮到 1024 以內")
    p.add_argument("--height", type=int)
    p.set_defaults(func=cmd_edit)
    p = sub.add_parser("image", help="本機文字生圖（Qwen-Image 2.1，Apple Silicon，不能商用）")
    p.add_argument("--prompt", required=True, help="提示詞（英文較穩，也可以給文字檔路徑）")
    p.add_argument("--out", required=True)
    p.add_argument("--width", type=int, default=1024)
    p.add_argument("--height", type=int, default=1024)
    p.add_argument("--steps", type=int, help=f"預設 {QWEN_IMAGE_STEPS}（上游做法）")
    p.add_argument("--seed", type=int)
    p.add_argument("--lora", action="append", help="角色 LoRA（lora-train 練的），PATH 或 PATH:強度，可重複；不烘進模型")
    p.set_defaults(func=cmd_image)
    p = sub.add_parser("lora-dataset", help="角色 LoRA 訓練圖：用一張半身定妝照，經 Codex CLI 畫多景別、多角度（改用 Gemini 前先問使用者）")
    p.add_argument("--ref", required=True, help="半身定妝照")
    p.add_argument("--trigger", required=True, help="觸發詞，例如 xyun_local")
    p.add_argument("--desc", required=True, help="英文外觀描述（年齡、臉、髮型、衣服）")
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=len(LORA_SHOTS))
    p.add_argument("--engines", default="codex", help="使用者同意的生圖引擎：codex，或 codex,gemini")
    p.set_defaults(func=cmd_lora_dataset)
    p = sub.add_parser("lora-train", help="訓練角色 LoRA（AI Toolkit，Qwen-Image 2.1，Apple Silicon，不能商用）")
    p.add_argument("--dataset", required=True, help="png＋同名 txt 的資料夾（lora-dataset 的輸出，先逐張看過）")
    p.add_argument("--name", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--steps", type=int, default=1000)
    p.add_argument("--res", type=int, default=512)
    p.add_argument("--rank", type=int, default=16)
    p.add_argument("--lr", type=float, default=1e-4)
    p.set_defaults(func=cmd_lora_train)
    p = sub.add_parser("upscale", help="影片放大到 1080p（Apple Silicon）：近景、中景 Apple 內建，全景、舞蹈 FlashVSR+ 2 倍")
    p.add_argument("input")
    p.add_argument("--out", required=True)
    p.add_argument("--shot", required=True, choices=list(UPSCALE_NEAR + UPSCALE_WIDE),
                   help="near／medium：Apple 內建（不改表演）；wide／dance：FlashVSR+ 2 倍（較銳利，要逐鏡看）")
    p.add_argument("--size", default="1920x1080", help="輸出尺寸，預設 1920x1080（上游成片尺寸）")
    p.set_defaults(func=cmd_upscale)
    args = parser.parse_args(argv)
    args.home = args.home.expanduser()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MEDIA_KIT_PY_144A7BD3F4

# media-asset-kit/scripts/ming_tts.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/ming_tts.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/ming_tts.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MING_TTS_PY_2A1B5FB058'
#!/usr/bin/env python3
"""Ming 3.0 TTS runner for Apple Silicon (media-asset-kit skill). Runs inside the Ming venv.

Speaks Mandarin with Ming-3.0-tts 0.5B through mlx-audio in one of three ways: a reference
voice (wav + its exact transcript), one of Ming's built-in voices, or a voice described in
words (voice design). Called by `media_kit.py ming`, which picks the interpreter.

  ming_tts.py --home <MING_HOME> --text "..." --out out.wav --voice 灵楷
  ming_tts.py --home <MING_HOME> --text "..." --out out.wav --ref-audio ref.wav --ref-text "..."
  ming_tts.py --home <MING_HOME> --text "..." --out out.wav --instruct "台灣年輕女性，明顯台灣腔…"

Voice design draws a new voice on every run (same description, different audio), so it is
for auditions only: to keep one voice across a whole piece, save the take the user picked
and use it as the reference voice for every line.

Text handling (measured 2026-11-25 on Mac mini M5 Pro): Ming misreads Traditional
characters (軟體 and 測試 came out wrong) but reads the same line written in Simplified
characters word for word, so the text and the reference transcript are converted
character by character (OpenCC tw2s, no vocabulary swaps) before they reach the model.
Only the model input changes; captions and scripts keep the original text. Arabic
integers are spelled out as Chinese numerals with the same table BreezyVoice uses;
write decimals and abbreviations out in Chinese yourself. Bopomofo tags such as
連假[:ㄐㄧㄚ4] are for BreezyVoice and are dropped here. Words Ming is known to misread are swapped for
same-sound characters first (scripts/pron_rules.json, rules marked auto for "ming" or "all"; MEDIA_KIT_PRON_RULES=0
turns it off; `media_kit.py pron --engine ming --text …` shows the result without synthesizing).

Fragment length: Ming generates long text in fragments, and each fragment ends where the
model stops, so the last syllable before a cut can come out clipped. mlx-audio cuts every
task at 24 Chinese characters; the ComfyUI node upstream's make_ming.py uses
(Saganaki22/ComfyUI-Ming-3-tts) keeps 24 only for voice design and allows 50 otherwise.
Measured 2026-11-26: a 36-character DJ line cut at 24 clipped the 分 of 「…發明微積分？」
right at the fragment end (a person heard it as short). Reference-voice and built-in voice
runs therefore use 50, as upstream does; voice design keeps mlx-audio's 24.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
from breezyvoice_tts import spell_int  # noqa: E402  (stdlib-only at import time)
import pron_rules  # noqa: E402  (stdlib only)

_converter = None
FRAGMENT_CHARS = 50   # upstream ComfyUI node: 50 for clone and built-in voices (24 only for voice design)


def to_simplified(text: str) -> str:
    global _converter
    if _converter is None:
        from opencc import OpenCC
        _converter = OpenCC("tw2s")
    return _converter.convert(text)


def prepare(text: str, swap: bool = True) -> str:
    """The model input. swap: the lines to speak get the skill's pronunciation swaps for Ming (pron_rules.py, before
    the Simplified conversion, since the rules are written in Traditional characters); a reference transcript never
    does, it has to match its audio."""
    if swap:
        text = pron_rules.engine_input(text, "ming")
    text = re.sub(r"\[:[^\]]*\]", "", text)
    text = re.sub(r"\d+", lambda m: spell_int(int(m.group())), text)
    text = text.replace("……", "，").replace("——", "，").replace("～", "！").strip()
    return to_simplified(text)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", type=Path, required=True, help="Ming install folder (has model/)")
    p.add_argument("--text", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--voice", help="built-in voice name, e.g. 灵楷")
    p.add_argument("--instruct", help="describe the voice in words (voice design); a new voice each run")
    p.add_argument("--ref-audio")
    p.add_argument("--ref-text")
    p.add_argument("--lang", default="zh")
    p.add_argument("--seed", type=int, help="fix the sampling seed (upstream make_ming.py draws seeds 1..N per line)")
    args = p.parse_args(argv)
    if bool(args.ref_audio) != bool(args.ref_text):
        p.error("--ref-audio and --ref-text go together (the transcript must match the audio exactly)")
    if sum(bool(x) for x in (args.voice, args.ref_audio, args.instruct)) != 1:
        p.error("give exactly one of --voice, --instruct, or --ref-audio/--ref-text")

    import mlx.core as mx
    import numpy as np
    import soundfile as sf
    from mlx_audio.tts.utils import load_model

    started = time.time()
    model = load_model(args.home / "model")
    loaded = time.time() - started
    kwargs = {"text": prepare(args.text), "lang_code": args.lang, "verbose": False}
    if args.voice:
        kwargs["voice"] = args.voice
    elif args.instruct:
        kwargs["instruct"] = to_simplified(args.instruct)
        kwargs["use_zero_spk_emb"] = True
    else:
        kwargs["ref_audio"] = str(Path(args.ref_audio).expanduser())
        kwargs["ref_text"] = prepare(args.ref_text, swap=False)
    if not args.instruct:
        kwargs["max_length"] = FRAGMENT_CHARS
    pieces, rate = [], None
    if args.seed is not None:
        mx.random.seed(args.seed)
    for result in model.generate(**kwargs):
        pieces.append(np.asarray(result.audio, dtype=np.float32).reshape(-1))
        rate = result.sample_rate
    mx.clear_cache()
    if not pieces or rate is None:
        print("STOP：Ming 沒有產生聲音", file=sys.stderr)
        return 1
    audio = np.concatenate(pieces)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(args.out), audio, rate)
    print(f"[ok] {args.out.name} {len(audio) / rate:.2f}s audio, load {loaded:.1f}s, "
          f"total {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MING_TTS_PY_2A1B5FB058

# media-asset-kit/scripts/minimax_h3.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MINIMAX_H3_PY_4E419111E0'
#!/usr/bin/env python3
"""MiniMax H3 cloud video CLI (media-asset-kit skill).

Subcommands:
  save-key   store the MiniMax API key in the local secrets folder (never printed)
  key-check  verify the key with a free read-only call (list tasks)
  estimate   price a job without sending anything
  run        text / first-frame / first+last / reference -> video (asks for --yes first)
  regen      regenerate an H3 768P result as 2K (asks for --yes first)
  status     query a task; --download saves the clip
  cancel     cancel a queued task (no charge) or delete a finished task record

Standard library only, Python 3.9+, macOS / Linux / Windows.
`run --shot spec.json` accepts the local-ai-short-film shot spec and builds the prompt
with that workflow's own h3_shot.py (official six-section format), so a Mac can render
the shots in the cloud.

Nothing is sent and nothing is charged unless --yes is given; the estimate is printed
first and the agent must show it to the user before re-running with --yes.
With --yes, run / regen also need the project's TOOL_EVALUATION.md (found above --out / --shot, or
--tool-evaluation <path>) to pass video-tool-evaluation's validator with `gen-minimax-h3-cloud` selected or
fallback (tool_eval_gate.py); otherwise they stop with exit 6 before anything is sent.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import getpass
import importlib.util
import json
import math
import mimetypes
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tool_eval_gate  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

API_BASE = os.environ.get("MINIMAX_API_BASE", "https://api.minimax.io").rstrip("/")
PRICE_SOURCE = "https://platform.minimax.io/docs/guides/pricing-paygo"
PRICE_CHECKED = "2026-10-10"
# USD list prices. Output is billed per generated second; reference videos per input
# second at the output-resolution rate; reference audio is free; each task includes a
# few free input images. Re-check PRICE_SOURCE when the bill disagrees.
MODELS = {
    "MiniMax-H3": {"res": {"768P": 0.08, "2K": 0.13}, "durations": range(4, 16),
                   "free_images": 5, "image": 0.04, "video_in": {"768P": 0.08, "2K": 0.13}},
    "MiniMax-H3-Max": {"res": {"480P": 0.05, "768P": 0.08}, "durations": range(5, 16),
                       "free_images": 2, "image": 0.074, "video_in": {"480P": 0.0553, "768P": 0.143}},
}
REGEN = {"per_second": 0.05, "free_images": 5, "image": 0.025}
RATIOS = ["adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
VIDEO_EXT = {".mp4", ".mov"}
AUDIO_EXT = {".wav", ".mp3"}
LIMITS = {"image_mb": 30, "video_mb": 50, "audio_mb": 15, "body_mb": 64,
          "ref_images": 9, "ref_videos": 3, "ref_audios": 3}
INLINE_MAX_MB = 8          # larger local files go through /v1/files/upload instead of base64
DEFAULT_MAX_USD = 2.0
EXIT_NEEDS_CONFIRM = 3
EXIT_OVER_BUDGET = 4
EXIT_PENDING = 5
EXIT_NO_EVALUATION = tool_eval_gate.EXIT_NO_EVALUATION
ROUTE = "gen-minimax-h3-cloud"


# ---------------------------------------------------------------- key handling

def secrets_dir() -> Path:
    home = os.environ.get("CODEX_HOME", "").strip() or str(Path.home() / ".codex")
    return Path(home).expanduser() / "secrets"


def key_path() -> Path:
    configured = os.environ.get("MINIMAX_API_KEY_FILE", "").strip()
    return Path(configured).expanduser() if configured else secrets_dir() / "minimax_api_key"


def load_key() -> str | None:
    value = os.environ.get("MINIMAX_API_KEY", "").strip()
    if value:
        return value
    path = key_path()
    if path.is_file():
        return path.read_text(encoding="utf-8").strip() or None
    return None


def read_clipboard() -> str:
    system = platform.system()
    if system == "Darwin":
        cmd = ["pbpaste"]
    elif system == "Windows":
        cmd = ["powershell", "-NoProfile", "-Command", "Get-Clipboard"]
    else:
        cmd = ["xclip", "-selection", "clipboard", "-o"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def clear_clipboard() -> None:
    system = platform.system()
    try:
        if system == "Darwin":
            subprocess.run(["pbcopy"], input="", text=True, check=False)
        elif system == "Windows":
            subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value $null"], check=False)
        else:
            subprocess.run(["xclip", "-selection", "clipboard"], input="", text=True, check=False)
    except OSError:
        pass


def cmd_save_key(args: argparse.Namespace) -> int:
    if args.from_clipboard:
        value = "".join(read_clipboard().split())
    else:
        if not sys.stdin.isatty():
            print("save-key 需要互動式終端機；或先複製金鑰再加 --from-clipboard。", file=sys.stderr)
            return 2
        value = "".join(getpass.getpass("貼上 MiniMax API key（不會顯示），按 Enter：").split())
    if len(value) < 20:
        print("剪貼簿或輸入的內容不像 MiniMax API key（太短），沒有儲存。", file=sys.stderr)
        return 1
    path = key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if platform.system() != "Windows":
        os.chmod(path.parent, 0o700)
    path.write_text(value, encoding="utf-8")
    if platform.system() != "Windows":
        os.chmod(path, 0o600)
    if args.from_clipboard:
        clear_clipboard()
    print(f"已儲存 {path}（長度 {len(value)}，權限 600）；剪貼簿已清空。下一步：minimax_h3.py key-check")
    return 0


# ---------------------------------------------------------------- HTTP

class ApiError(Exception):
    def __init__(self, status: int, kind: str, message: str, request_id: str = ""):
        super().__init__(f"HTTP {status} {kind}: {message}")
        self.status, self.kind, self.message, self.request_id = status, kind, message, request_id


HINTS = {
    401: "金鑰錯誤或已失效：重新在 MiniMax 後台建立 key，跑 save-key。",
    402: "餘額不足：到 MiniMax 後台儲值（隨用隨付方案）後重跑。",
    422: "內容被判定為敏感：改寫提示詞或換圖片。",
    429: "被限速：稍後再試。",
}


def api(method: str, path: str, payload: dict | None = None, *, key: str, timeout: int = 120,
        body: bytes | None = None, content_type: str = "application/json") -> dict:
    data = body if body is not None else (json.dumps(payload).encode("utf-8") if payload is not None else None)
    req = urllib.request.Request(API_BASE + path, data=data, method=method)
    req.add_header("Authorization", f"Bearer {key}")
    if data is not None:
        req.add_header("Content-Type", content_type)
    req.add_header("User-Agent", "media-asset-kit/minimax_h3")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            err = json.loads(raw)
            detail = err.get("error") or {}
            raise ApiError(e.code, detail.get("type", "error"), detail.get("message", raw[:300]),
                           err.get("request_id", "")) from None
        except (ValueError, AttributeError):
            raise ApiError(e.code, "error", raw[:300]) from None
    result = json.loads(text) if text.strip() else {}
    base = result.get("base_resp") if isinstance(result, dict) else None
    if isinstance(base, dict) and base.get("status_code") not in (None, 0):
        raise ApiError(200, "base_resp", f"{base.get('status_msg')} ({base.get('status_code')})")
    return result


def need_key() -> str:
    key = load_key()
    if not key:
        raise SystemExit(f"找不到 MiniMax API key。先跑：minimax_h3.py save-key --from-clipboard（存到 {key_path()}）")
    return key


# ---------------------------------------------------------------- media

def probe_seconds(path: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", str(path)], capture_output=True, text=True, timeout=60).stdout
        return float(out.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def image_size(path: Path) -> tuple[int, int] | None:
    """Width/height for PNG and JPEG without third-party packages; None for other formats."""
    with open(path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
        if head[:2] != b"\xff\xd8":
            return None
        f.seek(2)
        while True:
            marker = f.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            if marker[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                f.read(3)
                h, w = int.from_bytes(f.read(2), "big"), int.from_bytes(f.read(2), "big")
                return w, h
            seg = int.from_bytes(f.read(2), "big")
            f.seek(seg - 2, 1)


class Media:
    """One content item: a local file or an existing URL / mm_file:// reference."""

    def __init__(self, kind: str, role: str | None, src: str, base: Path | None = None):
        self.kind, self.role, self.src = kind, role, src
        self.remote = src.startswith(("http://", "https://", "mm_file://", "data:"))
        self.path = None if self.remote else ((base / src) if base and not Path(src).is_absolute() else Path(src)).expanduser()
        self.seconds: float | None = None
        self.url: str | None = src if self.remote else None

    def check(self, problems: list[str], notes: list[str]) -> None:
        if self.remote:
            notes.append(f"{self.kind} {self.role or ''} 使用遠端位址，未在本機檢查大小與長度。")
            return
        p = self.path
        if not p.is_file():
            problems.append(f"找不到檔案：{p}")
            return
        ext, mb = p.suffix.lower(), p.stat().st_size / 2 ** 20
        if self.kind == "image":
            if ext not in IMAGE_EXT:
                problems.append(f"{p.name}：圖片只接受 {sorted(IMAGE_EXT)}")
            if mb > LIMITS["image_mb"]:
                problems.append(f"{p.name}：圖片 {mb:.1f}MB 超過 {LIMITS['image_mb']}MB")
            wh = image_size(p)
            if wh:
                w, h = wh
                if not (256 <= w <= 5760 and 256 <= h <= 5760):
                    problems.append(f"{p.name}：{w}x{h}，寬高要在 256–5760px")
                if not 0.4 <= w / h <= 2.5:
                    problems.append(f"{p.name}：寬高比 {w / h:.2f} 不在 0.4–2.5")
        elif self.kind == "video":
            if ext not in VIDEO_EXT:
                problems.append(f"{p.name}：影片只接受 mp4／mov")
            if mb > LIMITS["video_mb"]:
                problems.append(f"{p.name}：影片 {mb:.1f}MB 超過 {LIMITS['video_mb']}MB")
            self.seconds = probe_seconds(p)
        elif self.kind == "audio":
            if ext not in AUDIO_EXT:
                problems.append(f"{p.name}：聲音只接受 wav／mp3")
            if mb > LIMITS["audio_mb"]:
                problems.append(f"{p.name}：聲音 {mb:.1f}MB 超過 {LIMITS['audio_mb']}MB")
            self.seconds = probe_seconds(p)
        if self.kind in ("video", "audio") and self.role != "base_video":
            if self.seconds is None:
                notes.append(f"{p.name}：沒有 ffprobe，無法確認長度（每段 2–15 秒、合計 ≤15 秒）。")
            elif not 2 <= self.seconds <= 15:
                problems.append(f"{p.name}：長度 {self.seconds:.1f} 秒，參考影片／聲音每段要 2–15 秒")

    def inlinable(self) -> bool:
        # The API documents data URIs for image/<format>, audio/<format> and video/mp4 only.
        if self.remote or self.path.suffix.lower() == ".mov":
            return False
        return self.path.stat().st_size / 2 ** 20 <= INLINE_MAX_MB

    def inline_bytes(self) -> int:
        return math.ceil(self.path.stat().st_size / 3) * 4 if self.inlinable() else 0

    def resolve(self, key: str) -> None:
        if self.url:
            return
        if not self.inlinable():
            self.url = f"mm_file://{upload(self.path, key)}"
            return
        ext = self.path.suffix.lower()[1:]
        fmt = {"image": "jpeg" if ext in ("jpg", "jpeg") else ext, "audio": ext, "video": "mp4"}[self.kind]
        data = base64.b64encode(self.path.read_bytes()).decode("ascii")
        self.url = f"data:{self.kind}/{fmt};base64,{data}"

    def item(self) -> dict:
        field = {"image": "image_url", "video": "video_url", "audio": "audio_url"}[self.kind]
        out = {"type": field, field: {"url": self.url}}
        if self.role:
            out["role"] = self.role
        return out

    def describe(self) -> dict:
        return {"kind": self.kind, "role": self.role, "source": self.src if self.remote else str(self.path),
                "seconds": self.seconds}


def upload(path: Path, key: str) -> str:
    boundary = uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    parts = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"purpose\"\r\n\r\nvideo_generation_input\r\n".encode(),
        (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
         f"Content-Type: {mime}\r\n\r\n").encode(),
        path.read_bytes(), f"\r\n--{boundary}--\r\n".encode(),
    ]
    result = api("POST", "/v1/files/upload", key=key, body=b"".join(parts),
                 content_type=f"multipart/form-data; boundary={boundary}", timeout=600)
    file_id = (result.get("file") or {}).get("file_id") or result.get("file_id")
    if not file_id:
        raise SystemExit(f"上傳 {path.name} 沒有取得 file_id：{json.dumps(result)[:300]}")
    print(f"[upload] {path.name} -> mm_file://{file_id}（平台保留 7 天）", flush=True)
    return str(file_id)


# ---------------------------------------------------------------- shot spec (local-ai-short-film)

def find_h3_shot() -> Path | None:
    configured = os.environ.get("LOCAL_AI_FILM_TOOLS", "").strip()
    candidates = [Path(configured) / "h3_shot.py"] if configured else []
    film_home = os.environ.get("LOCAL_AI_FILM_HOME", "").strip()
    if film_home:
        candidates += sorted(Path(film_home).expanduser().glob("shanshiba-workflow-*/tools/h3_shot.py"))
    data = os.environ.get("AGENT_DATA_HOME") or str(Path.home() / ".local/share/agent-tools")
    candidates += sorted((Path(data).expanduser() / "local-ai-short-film").glob("shanshiba-workflow-*/tools/h3_shot.py"))
    candidates.append(Path("C:/AI/tools/h3_shot.py"))
    return next((c for c in candidates if c.is_file()), None)


def load_h3_shot():
    path = find_h3_shot()
    if not path:
        raise SystemExit("找不到 local-ai-short-film 的 h3_shot.py。先跑 local_film_setup.py install（Mac 會裝參考副本）。")
    spec = importlib.util.spec_from_file_location("upstream_h3_shot", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, path


def from_shot(spec_path: Path, mode: str, force: bool) -> tuple[str, list[Media], int, list[str]]:
    module, source = load_h3_shot()
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    base = spec_path.parent
    audio = spec.get("audio") or {}
    audio_file = (audio.get("fixed") or audio.get("voice_ref") or {}).get("file")
    identity = [s["identity_image"] for s in spec.get("subjects", []) if s.get("identity_image")]
    camera = (spec.get("camera_video") or {}).get("file")
    wants_reference = bool(audio_file or identity or camera)
    if mode == "auto":
        mode = "reference" if wants_reference else "first-frame"
    # The prompt may only label inputs that are actually sent in this mode.
    sent = json.loads(json.dumps(spec))
    if mode == "reference":
        sent.pop("last_frame", None)
    else:
        sent.pop("audio", None)
        sent.pop("camera_video", None)
        for s in sent.get("subjects", []):
            s.pop("identity_image", None)
    prompt = module.build_prompt(sent)
    errors, warnings = module.lint(prompt, spec["duration"])
    notes = [f"提示詞由 {source} 的 build_prompt 產生（官方六段格式）；lint：{len(errors)} 錯、{len(warnings)} 警告。"]
    notes += [f"lint 警告：{w}" for w in warnings]
    if errors and not force:
        raise SystemExit("提示詞 lint 有錯誤，沒有送出：\n  " + "\n  ".join(errors) + "\n（確定要送就加 --force）")
    media: list[Media] = []
    if mode == "reference":
        if spec.get("first_frame"):
            media.append(Media("image", "reference_image", spec["first_frame"], base))
            notes.append("參考模式：首幀當作參考圖（雲端不能同時固定首幀又帶參考聲音），構圖可能和首幀略有不同。")
        media += [Media("image", "reference_image", p, base) for p in identity]
        if camera:
            media.append(Media("video", "reference_video", camera, base))
        if audio_file:
            media.append(Media("audio", "reference_audio", audio_file, base))
        if spec.get("last_frame"):
            notes.append("參考模式不能用尾幀；last_frame 已略過。")
    else:
        if spec.get("first_frame"):
            media.append(Media("image", "first_frame", spec["first_frame"], base))
        if spec.get("last_frame"):
            media.append(Media("image", "last_frame", spec["last_frame"], base))
        if wants_reference:
            notes.append("首幀模式：參考聲音、身份圖、預演影片都沒有送出，台詞由 H3 依描述自己念。")
    raw = float(spec["duration"])
    duration = max(4, min(15, math.ceil(raw)))
    if duration != raw:
        notes.append(f"雲端長度只收整數秒：{raw} 秒 → {duration} 秒，多出來的在剪接時裁掉。")
    if any(k in spec for k in ("seed", "steps", "size", "easycache", "shift")):
        notes.append("seed／steps／size 等本機參數雲端不支援，已忽略；重拍結果是隨機的。")
    return prompt, media, duration, notes


# ---------------------------------------------------------------- planning

def estimate_cost(model: str, resolution: str, duration: int, media: list[Media], regen: bool = False) -> dict:
    images = sum(1 for m in media if m.kind == "image")
    video_seconds = sum((m.seconds or 0) for m in media if m.kind == "video" and m.role != "base_video")
    unknown_video = any(m.kind == "video" and m.role != "base_video" and m.seconds is None for m in media)
    if regen:
        output = REGEN["per_second"] * duration
        image_fee = max(0, images - REGEN["free_images"]) * REGEN["image"]
        video_fee = 0.0
    else:
        info = MODELS[model]
        output = info["res"].get(resolution, 0) * duration   # unsupported resolution is reported by validate()
        image_fee = max(0, images - info["free_images"]) * info["image"]
        video_fee = info["video_in"].get(resolution, 0) * video_seconds
    total = round(output + image_fee + video_fee, 4)
    return {"usd": total, "output": round(output, 4), "images": round(image_fee, 4),
            "reference_video": round(video_fee, 4), "reference_video_seconds_unknown": unknown_video,
            "price_source": PRICE_SOURCE, "price_checked": PRICE_CHECKED}


def validate(model: str, resolution: str, duration: int, ratio: str, media: list[Media]) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    info = MODELS[model]
    if resolution not in info["res"]:
        problems.append(f"{model} 只支援 {list(info['res'])}")
    if duration not in info["durations"]:
        problems.append(f"{model} 長度要在 {info['durations'].start}–{info['durations'].stop - 1} 秒")
    roles = [m.role for m in media]
    frame_roles = {"first_frame", "last_frame"}
    ref_roles = {"reference_image", "reference_video", "reference_audio"}
    if frame_roles & set(roles) and ref_roles & set(roles):
        problems.append("首幀／尾幀和參考圖／影片／聲音不能同時用（API 規定二選一）")
    for role, cap in (("first_frame", 1), ("last_frame", 1), ("reference_image", LIMITS["ref_images"]),
                      ("reference_video", LIMITS["ref_videos"]), ("reference_audio", LIMITS["ref_audios"])):
        if roles.count(role) > cap:
            problems.append(f"{role} 最多 {cap} 個")
    for m in media:
        m.check(problems, notes)
    for kind in ("video", "audio"):
        total = sum((m.seconds or 0) for m in media if m.kind == kind and m.role != "base_video")
        if total > 15:
            problems.append(f"參考{('影片' if kind == 'video' else '聲音')}合計 {total:.1f} 秒，超過 15 秒")
    text_only = not media
    if text_only and ratio == "adaptive":
        problems.append("純文字生成要指定 --ratio（不能用 adaptive）")
    if frame_roles & set(roles) and ratio not in ("adaptive", "16:9"):
        notes.append("首幀模式的比例由圖片決定，--ratio 會被忽略。")
    inline = sum(m.inline_bytes() for m in media)
    if inline > (LIMITS["body_mb"] - 4) * 2 ** 20:
        problems.append("內嵌檔案合計太大（請求上限 64MB）；把大檔改成公開網址")
    return problems, notes


def print_plan(kind: str, model: str, resolution: str, duration: int, ratio: str, media: list[Media],
               cost: dict, notes: list[str], max_usd: float) -> None:
    print(f"=== MiniMax {kind} 計畫 ===")
    print(f"模型 {model}  解析度 {resolution}  長度 {duration} 秒  比例 {ratio}")
    for m in media:
        extra = f"，{m.seconds:.1f} 秒" if m.seconds else ""
        print(f"  - {m.kind}／{m.role or '（無 role）'}：{m.src}{extra}")
    print(f"估計費用：US${cost['usd']:.2f}（影片 {cost['output']:.2f}＋圖片 {cost['images']:.2f}"
          f"＋參考影片 {cost['reference_video']:.2f}）；上限 --max-usd {max_usd:.2f}")
    if cost["reference_video_seconds_unknown"]:
        print("  （參考影片長度未知，費用可能偏低）")
    print(f"  價格來源 {cost['price_source']}（{cost['price_checked']} 查核，以實際帳單為準）")
    for n in notes:
        print(f"注意：{n}")


# ---------------------------------------------------------------- polling and output

def poll(task_id: str, key: str, interval: int, timeout: int) -> dict:
    start = time.time()
    last = None
    while True:
        try:
            task = api("GET", f"/v2/query/video_generation/{task_id}", key=key, timeout=60).get("task") or {}
        except ApiError as e:
            if e.status in (429, 500, 529):
                time.sleep(interval)
                continue
            raise
        status = task.get("status")
        if status != last:
            print(f"[{dt.datetime.now():%H:%M:%S}] {task_id} {status}", flush=True)
            last = status
        if status in ("succeeded", "failed", "cancelled"):
            return task
        if time.time() - start > timeout:
            print(f"等候超過 {timeout} 秒，任務仍在跑。之後用：minimax_h3.py status {task_id} --download --out <資料夾>")
            return task
        time.sleep(interval)


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "media-asset-kit/minimax_h3"})
    with urllib.request.urlopen(req, timeout=600) as resp, open(tmp, "wb") as f:
        shutil.copyfileobj(resp, f)
    tmp.replace(dest)


def write_meta(out: Path, meta: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def finish(task: dict, out: Path, meta: dict, name: str) -> int:
    meta["task"] = task
    if task.get("status") == "succeeded" and (task.get("content") or {}).get("url"):
        dest = out / name
        download(task["content"]["url"], dest)
        meta["output"] = str(dest)
        secs = probe_seconds(dest)
        print(f"完成：{dest}" + (f"（{secs:.2f} 秒）" if secs else ""))
        print(f"用量：{json.dumps(task.get('usage') or {}, ensure_ascii=False)}")
        write_meta(out, meta)
        return 0
    write_meta(out, meta)
    if task.get("status") in ("failed", "cancelled"):
        print(f"任務 {task.get('status')}：{json.dumps(task.get('error') or task, ensure_ascii=False)[:500]}")
        return 1
    return EXIT_PENDING


def submit(kind: str, endpoint: str, payload: dict, media: list[Media], out: Path, meta: dict,
           args: argparse.Namespace, name: str) -> int:
    key = need_key()
    for m in media:
        m.resolve(key)
    if "content" in payload:
        payload["content"] = payload["content"] + [m.item() for m in media]
    for attempt in range(4):
        try:
            result = api("POST", endpoint, payload, key=key)
            break
        except ApiError as e:
            if e.status == 429 and attempt < 3:
                time.sleep(15 * (attempt + 1))
                continue
            print(f"送出失敗：{e}" + (f"\n提示：{HINTS[e.status]}" if e.status in HINTS else ""), file=sys.stderr)
            meta["error"] = {"status": e.status, "type": e.kind, "message": e.message, "request_id": e.request_id}
            write_meta(out, meta)
            return 1
    task_id = str(result.get("task_id") or "")
    if not task_id:
        print(f"沒有拿到 task_id：{json.dumps(result)[:300]}", file=sys.stderr)
        return 1
    meta["task_id"] = task_id
    meta["submitted_at"] = dt.datetime.now().isoformat(timespec="seconds")
    write_meta(out, meta)
    print(f"已送出 {kind}：task_id={task_id}（中斷的話用 status {task_id} --download --out {out}）", flush=True)
    task = poll(task_id, key, args.poll, args.timeout)
    return finish(task, out, meta, name)


# ---------------------------------------------------------------- commands

def collect_media(args: argparse.Namespace) -> list[Media]:
    media: list[Media] = []
    if args.first_frame:
        media.append(Media("image", "first_frame", args.first_frame))
    if args.last_frame:
        media.append(Media("image", "last_frame", args.last_frame))
    media += [Media("image", "reference_image", p) for p in args.ref_image or []]
    media += [Media("video", "reference_video", p) for p in args.ref_video or []]
    media += [Media("audio", "reference_audio", p) for p in args.ref_audio or []]
    return media


def prompt_text(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8").strip()
    return (args.prompt or "").strip()


def cmd_estimate(args: argparse.Namespace) -> int:
    fake = [Media("image", "reference_image", "x")] * args.images
    vid = Media("video", "reference_video", "x")
    vid.seconds = args.video_seconds
    media = fake + ([vid] if args.video_seconds else [])
    cost = estimate_cost(args.model, args.resolution, args.duration, media, regen=args.regen)
    total = cost["usd"] * args.count
    print(f"{args.model} {args.resolution} {args.duration} 秒 × {args.count} 支：約 US${total:.2f}"
          f"（每支 {cost['usd']:.2f}；{PRICE_CHECKED} 查核，以帳單為準）")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    notes: list[str] = []
    if args.shot:
        spec_path = Path(args.shot).expanduser().resolve()
        text, media, duration, notes = from_shot(spec_path, args.mode, args.force)
        if args.duration:
            duration = args.duration
    else:
        text = prompt_text(args)
        media = collect_media(args)
        duration = args.duration or 5
    if not text:
        raise SystemExit("缺少提示詞：用 --prompt、--prompt-file 或 --shot。")
    out = Path(args.out).expanduser().resolve()
    problems, more = validate(args.model, args.resolution, duration, args.ratio, media)
    notes += more
    cost = estimate_cost(args.model, args.resolution, duration, media)
    if not load_key():
        notes.append(f"這台還沒有 MiniMax 金鑰（{key_path()}）：先請使用者建立並執行 save-key，再談是否付費。")
    print_plan("影片生成", args.model, args.resolution, duration, args.ratio, media, cost, notes, args.max_usd)
    if problems:
        print("不能送出：\n  " + "\n  ".join(problems))
        return 2
    out.mkdir(parents=True, exist_ok=True)
    (out / "prompt.txt").write_text(text, encoding="utf-8")
    if args.dry_run or not args.yes:
        print(f"提示詞已寫到 {out / 'prompt.txt'}。" + ("" if args.dry_run else
              "\n尚未送出、未扣款：把上面的估計費用給使用者確認後，加 --yes 重跑。"))
        return 0 if args.dry_run else EXIT_NEEDS_CONFIRM
    if cost["usd"] > args.max_usd:
        print(f"估計 US${cost['usd']:.2f} 超過上限 {args.max_usd:.2f}，沒有送出。確認後用 --max-usd 調高。")
        return EXIT_OVER_BUDGET
    stop, evaluation = tool_eval_gate.gate(args.tool_evaluation, [out] + ([Path(args.shot)] if args.shot else []),
                                           ROUTE, "MiniMax H3 雲端生成")
    if stop:
        return stop
    payload = {"model": args.model, "content": [{"type": "text", "text": text}],
               "resolution": args.resolution, "duration": duration}
    if not any(m.role in ("first_frame", "last_frame") for m in media):
        payload["ratio"] = args.ratio
    meta = {"kind": "generation", "model": args.model, "resolution": args.resolution, "duration": duration,
            "ratio": payload.get("ratio", "adaptive"), "media": [m.describe() for m in media],
            "estimate": cost, "notes": notes, "shot": args.shot, "tool_evaluation": str(evaluation)}
    return submit("影片生成", "/v2/video_generation", payload, media, out, meta, args, "clip.mp4")


def recorded_evaluation(out: Path) -> str | None:
    """The TOOL_EVALUATION.md the generation in this folder was sent with (meta.json), so regen reuses it."""
    try:
        value = json.loads((out / "meta.json").read_text(encoding="utf-8")).get("tool_evaluation")
    except (OSError, ValueError, AttributeError):
        return None
    return value if value and value != "None" and Path(value).is_file() else None


def cmd_regen(args: argparse.Namespace) -> int:
    out = Path(args.out).expanduser().resolve()
    media: list[Media] = []
    payload: dict = {"model": "MiniMax-H3", "resolution": "2K"}
    if args.source_task:
        payload["source_task_id"] = args.source_task
        duration = args.duration or 0
        notes = ["用 source_task_id 重製需要 MiniMax 白名單；沒有開通會回錯誤，改用 --base-video。"]
    else:
        if not args.base_video:
            raise SystemExit("regen 要給 --source-task 或 --base-video（加上當初生成用的提示詞與圖片）。")
        text = prompt_text(args)
        if not text:
            raise SystemExit("--base-video 模式要給原本的提示詞（--prompt 或 --prompt-file）。")
        media = collect_media(args)
        base_video = Media("video", "base_video", args.base_video)
        media.append(base_video)
        payload["content"] = [{"type": "text", "text": text}]
        problems: list[str] = []
        notes: list[str] = []
        for m in media:
            m.check(problems, notes)
        if problems:
            print("不能送出：\n  " + "\n  ".join(problems))
            return 2
        duration = math.ceil(base_video.seconds or args.duration or 0)
    if not duration:
        raise SystemExit("無法判斷長度：加 --duration（原影片秒數）。")
    cost = estimate_cost("MiniMax-H3", "2K", duration, media, regen=True)
    if not load_key():
        notes.append(f"這台還沒有 MiniMax 金鑰（{key_path()}）：先請使用者建立並執行 save-key，再談是否付費。")
    print_plan("768P→2K 重製", "MiniMax-H3", "2K", duration, "adaptive", media, cost, notes, args.max_usd)
    if args.dry_run or not args.yes:
        if not args.dry_run:
            print("尚未送出、未扣款：把估計費用給使用者確認後，加 --yes 重跑。")
        return 0 if args.dry_run else EXIT_NEEDS_CONFIRM
    if cost["usd"] > args.max_usd:
        print(f"估計 US${cost['usd']:.2f} 超過上限 {args.max_usd:.2f}，沒有送出。")
        return EXIT_OVER_BUDGET
    stop, evaluation = tool_eval_gate.gate(args.tool_evaluation or recorded_evaluation(out), [out], ROUTE, "MiniMax H3 2K 重製")
    if stop:
        return stop
    meta = {"kind": "regeneration", "media": [m.describe() for m in media], "estimate": cost,
            "source_task": args.source_task, "notes": notes, "tool_evaluation": str(evaluation)}
    return submit("768P→2K 重製", "/v2/video_regeneration", payload, media, out, meta, args, "clip_2k.mp4")


def cmd_status(args: argparse.Namespace) -> int:
    key = need_key()
    task = api("GET", f"/v2/query/video_generation/{args.task_id}", key=key).get("task") or {}
    print(json.dumps({k: task.get(k) for k in ("id", "model", "status", "resolution", "duration", "ratio",
                                                "usage", "task_type", "error")}, ensure_ascii=False, indent=2))
    if args.download:
        out = Path(args.out).expanduser().resolve()
        meta_file = out / "meta.json"
        meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {"task_id": args.task_id}
        name = "clip_2k.mp4" if task.get("task_type") == "regeneration" else "clip.mp4"
        return finish(task, out, meta, name)
    return 0


def cmd_cancel(args: argparse.Namespace) -> int:
    key = need_key()
    result = api("DELETE", f"/v2/video_generation/{args.task_id}", key=key)
    print(json.dumps(result, ensure_ascii=False))
    return 0


def cmd_key_check(_: argparse.Namespace) -> int:
    key = load_key()
    if not key:
        print(f"沒有金鑰：{key_path()} 不存在，環境變數 MINIMAX_API_KEY 也沒設。")
        return 1
    try:
        api("GET", "/v2/query/video_generation?page_num=1&page_size=1", key=key, timeout=30)
    except ApiError as e:
        print(f"金鑰檢查失敗：{e}" + (f"\n提示：{HINTS[e.status]}" if e.status in HINTS else ""))
        return 1
    except urllib.error.URLError as e:
        print(f"連不到 {API_BASE}：{e.reason}")
        return 1
    print(f"金鑰可用（{API_BASE}，查詢任務清單成功；這個檢查不扣款）。")
    return 0


def add_generation_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--prompt", help="提示詞文字")
    p.add_argument("--prompt-file", help="從檔案讀提示詞（UTF-8）")
    p.add_argument("--first-frame", help="首幀圖片（本機檔或網址）")
    p.add_argument("--last-frame", help="尾幀圖片")
    p.add_argument("--ref-image", action="append", help="參考圖（可重複，最多 9）")
    p.add_argument("--ref-video", action="append", help="參考影片（可重複，最多 3，每段 2–15 秒）")
    p.add_argument("--ref-audio", action="append", help="參考聲音（可重複，最多 3，每段 2–15 秒）")
    p.add_argument("--out", required=True, help="輸出資料夾（clip.mp4、prompt.txt、meta.json）")
    p.add_argument("--duration", type=int, help="秒數，整數（H3 4–15，H3-Max 5–15；預設 5）")
    p.add_argument("--yes", action="store_true", help="確認費用後才加：真的送出並扣款")
    p.add_argument("--dry-run", action="store_true", help="只檢查與估價，不送出")
    p.add_argument("--tool-evaluation", help="專案的 TOOL_EVALUATION.md（或它所在的資料夾）；沒給就從 --out、--shot 往上找。"
                                             "只在 --yes 時檢查")
    p.add_argument("--max-usd", type=float, default=DEFAULT_MAX_USD, help=f"單次花費上限（預設 {DEFAULT_MAX_USD}）")
    p.add_argument("--poll", type=int, default=10, help="查詢間隔秒數（官方建議 10）")
    p.add_argument("--timeout", type=int, default=1800, help="最多等幾秒，超過就留 task_id 之後再查")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("save-key", help="儲存 MiniMax API key")
    p.add_argument("--from-clipboard", action="store_true", help="從剪貼簿讀取，存好後清空剪貼簿")
    p.set_defaults(func=cmd_save_key)

    p = sub.add_parser("key-check", help="不扣款地驗證金鑰")
    p.set_defaults(func=cmd_key_check)

    p = sub.add_parser("estimate", help="只估價")
    p.add_argument("--model", choices=list(MODELS), default="MiniMax-H3")
    p.add_argument("--resolution", default="768P")
    p.add_argument("--duration", type=int, default=5)
    p.add_argument("--images", type=int, default=0, help="輸入圖片張數")
    p.add_argument("--video-seconds", type=float, default=0, help="參考影片總秒數")
    p.add_argument("--count", type=int, default=1, help="幾支（整支片的鏡數）")
    p.add_argument("--regen", action="store_true", help="估 768P→2K 重製")
    p.set_defaults(func=cmd_estimate)

    p = sub.add_parser("run", help="生成影片")
    add_generation_args(p)
    p.add_argument("--shot", help="local-ai-short-film 的 shot spec JSON（提示詞由該流程的 h3_shot.py 產生）")
    p.add_argument("--mode", choices=["auto", "first-frame", "reference"], default="auto",
                   help="--shot 時：auto＝有參考聲音／身份圖就用參考模式，否則固定首幀")
    p.add_argument("--force", action="store_true", help="--shot 的提示詞 lint 有錯也送出")
    p.add_argument("--model", choices=list(MODELS), default="MiniMax-H3")
    p.add_argument("--resolution", default="768P")
    p.add_argument("--ratio", choices=RATIOS, default="16:9")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("regen", help="把 H3 768P 結果重製成 2K")
    add_generation_args(p)
    p.add_argument("--source-task", help="原本生成任務的 task_id（需白名單）")
    p.add_argument("--base-video", help="原本的 768P 影片（搭配當初的提示詞與圖片）")
    p.set_defaults(func=cmd_regen)

    p = sub.add_parser("status", help="查詢任務")
    p.add_argument("task_id")
    p.add_argument("--download", action="store_true")
    p.add_argument("--out", default=".")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("cancel", help="取消排隊中的任務（不扣款）或刪除已結束任務紀錄")
    p.add_argument("task_id")
    p.set_defaults(func=cmd_cancel)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ApiError as e:
        print(f"MiniMax API 錯誤：{e}" + (f"\n提示：{HINTS[e.status]}" if e.status in HINTS else ""), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MINIMAX_H3_PY_4E419111E0

# media-asset-kit/scripts/music3_song.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/music3_song.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/music3_song.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MUSIC3_SONG_PY_6443566F2F'
#!/usr/bin/env python3
"""MiniMax Music 3 runner for Apple Silicon (media-asset-kit skill). Runs inside the mlx-audio venv.

Renders one take per seed with the community mxfp8 MLX conversion of MiniMax Music 3
through mlx-audio, loading the model once. media-asset-kit uses Music 3 the way upstream
does: purely instrumental film score only (`media_kit.py score`, which builds the
caption, puts about 14 [Instrumental] tags in the lyrics file, and ranks the takes);
sung songs stay on Suno, YuE2 and ACE-Step.

  music3_song.py --home <MUSIC3_HOME> --caption "..." --lyrics-file tags.txt --secs 68 \
      --seeds 61 62 63 --out-dir out --name bed

--secs is a ceiling: generation stops at the model's own end or at the ceiling. Each
finished take prints one line starting with TAKE and a JSON object, which media_kit.py reads.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--home", type=Path, required=True, help="Music 3 install folder (has model/)")
    p.add_argument("--caption", required=True, help="style, vocals, instruments, arrangement")
    p.add_argument("--lyrics-file", type=Path, required=True)
    p.add_argument("--secs", type=float, required=True, help="ceiling in seconds (model limit 360)")
    p.add_argument("--seeds", type=int, nargs="+", required=True)
    p.add_argument("--steps", type=int, default=30, help="flow steps, 1-30 (model default 30)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--name", default="song")
    args = p.parse_args(argv)
    lyrics = args.lyrics_file.read_text(encoding="utf-8").strip()

    import mlx.core as mx
    import numpy as np
    import soundfile as sf
    from mlx_audio.music.utils import load_model

    started = time.time()
    model = load_model(str(args.home / "model"))
    print(f"[load] {time.time() - started:.1f}s", flush=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for seed in args.seeds:
        t0 = time.time()
        try:
            result = next(iter(model.generate(args.caption, lyrics=lyrics, duration=args.secs,
                                              steps=args.steps, seed=seed)))
            audio = np.asarray(result.audio, dtype=np.float32)
            dst = args.out_dir / f"{args.name}_s{seed}.wav"
            sf.write(str(dst), audio, result.sample_rate)
            print("TAKE " + json.dumps({
                "seed": seed, "ok": True, "file": str(dst), "seconds": round(time.time() - t0, 1),
                "audio_seconds": round(result.samples / result.sample_rate, 2),
                "peak_gb": round(mx.get_peak_memory() / 2 ** 30, 1)}, ensure_ascii=False), flush=True)
        except Exception as exc:  # one bad seed must not lose the others
            failed += 1
            print("TAKE " + json.dumps({"seed": seed, "ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]},
                                       ensure_ascii=False), flush=True)
        mx.clear_cache()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_MUSIC3_SONG_PY_6443566F2F

# media-asset-kit/scripts/pron_rules.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/pron_rules.json")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/pron_rules.json" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_PRON_RULES_JSON_28F787ED08'
{
 "說明": "media-asset-kit 的讀音換字表（TTS 前的換字與交片前的讀音自審共用）。欄位沿用上游 pron_guard 的格式：match＝字幕原文的正規式（含前後文，分辨破音字）；char＝要量的字（* 是命中那段的最後一個字）；tone＝正確聲調 1–4；tts＝送進配音引擎前要換成的同音字（只改配音輸入，字幕照原字）；asr＝另外看不帶提示的聽寫；auto＝true 才在 TTS 前自動換，false 只列成建議（中文沒有分詞，換字的鍵可能跨詞命中）；engines＝這條在哪些引擎出過問題（all＝不分引擎）；hint_only＝true 的條目只在 TTS 前給提示，不併進 pron_guard 的自審；upstream_match＝上游原本的 match（本表收窄過比對範圍的才有，合併進 pron_guard 時用來去重）；src＝說明。規則條目的資料取自 shanshiba-workflow 的 tools/pron_guard_rules.json（MIT），說明文字與 engines、auto 由本 skill 改寫，出處見 references/pronunciation-rules.md。",
 "rules": [
  {
   "match": "重(拍|來|寫|做|配|錄|跑|新|說|唱|生|抽)",
   "char": "重",
   "tone": 2,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "重拍、重寫這類「再一次」的重念二聲；曾被念成四聲（重量的重）。重寫、重拍會跨詞命中（注重寫作），不自動換"
  },
  {
   "match": "背(了|書(?!包)|誦|熟|起來|下來|完|得|的|幾|過)|(自己|要|好|都|先|會)背",
   "char": "背",
   "tone": 4,
   "tts": {
    "背書": "備書",
    "背誦": "備誦",
    "背下來": "備下來",
    "背熟": "備熟"
   },
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "背書、背誦的背念四聲；曾被念成一聲（背包的背）。背書包已排除"
  },
  {
   "match": "標(出來|起來|了)",
   "char": "標",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "標出來的標要一聲；句首接在 AI 後面時特別容易念歪，聽寫把握度偏低"
  },
  {
   "match": "抓",
   "char": "抓",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "抓曾被念成別的音節（聽寫成「多」），音高看不出來，只能靠不帶提示的聽寫抓"
  },
  {
   "match": "教(你|書|學生|這一科|的|人|過)|試教|我會教|誰在教",
   "char": "教",
   "tone": 1,
   "tts": {
    "試教": "試交",
    "教這一科": "交這一科"
   },
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "教書、試教的教念一聲；試教會跨詞命中（考試教室），不自動換"
  },
  {
   "match": "(分開|量一)量|量口音",
   "char": "量",
   "tone": 2,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "動詞「量一量」的量念二聲；曾被念成四聲（數量的量）"
  },
  {
   "match": "逾期不候",
   "char": "候",
   "tone": 4,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "逾期不候的候念四聲"
  },
  {
   "match": "(一|這一|每一|四|多一|多了一)行",
   "char": "行",
   "tone": 2,
   "tts": {
    "每一行": "每一杭",
    "多一行": "多一杭",
    "多了一行": "多了一杭",
    "寫四行": "寫四杭"
   },
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "一行字、每一行的行念ㄏㄤˊ，不要念成行走的ㄒㄧㄥˊ；「一行人」會誤中，不自動換"
  },
  {
   "match": "長出",
   "char": "長",
   "tone": 3,
   "auto": false,
   "engines": [
    "ming"
   ],
   "src": "長出的長念三聲（生長）；Ming 曾念成二聲（長短）"
  },
  {
   "match": "首幀|的幀",
   "char": "幀",
   "tone": 1,
   "tts": {
    "首幀": "首爭",
    "的幀": "的爭"
   },
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "幀念ㄓㄥ一聲；配音輸入用同音的「爭」"
  },
  {
   "match": "AI ?[一-鿿]",
   "char": "*",
   "asr": true,
   "auto": false,
   "engines": [
    "ming"
   ],
   "src": "Ming 在英文 AI 後面接的第一個中文字常念歪，句首最嚴重；改寫台詞讓 AI 不在句首，或在 AI 後面先接一個穩定的字"
  },
  {
   "match": "(?<![A-Za-z])MV(?![A-Za-z])",
   "char": "V",
   "tts": {
    "MV": "M.V."
   },
   "auto": true,
   "engines": [
    "ming"
   ],
   "src": "MV 直接念會走音；配音輸入寫成 M.V.（試過幾種寫法，這個最清楚），字幕照寫 MV"
  },
  {
   "match": "(下|上|這|每|一)週",
   "char": "週",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "週要捲舌一聲；H3 曾念成平舌，聽寫抓不到，要人聽，必要時用換字工具換掉那個字"
  },
  {
   "match": "(?<![A-Za-z])Suno(?![A-Za-z])",
   "char": "o",
   "tts": {
    "Suno": "蘇諾"
   },
   "auto": true,
   "engines": [
    "ming"
   ],
   "src": "Suno 用英文拼法會越念越歪；配音輸入改寫中文音譯「蘇諾」，字幕照寫 Suno"
  },
  {
   "match": "裁併",
   "char": "併",
   "tone": 4,
   "tts": {
    "裁併": "裁並"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "h3"
   ],
   "src": "裁併的併念ㄅㄧㄥˋ；配音輸入寫「裁並」"
  },
  {
   "match": "乾衣服",
   "char": "乾",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "乾衣服的乾念一聲；H3 曾念成ㄑㄧㄢˊ一類的音，只換那一個字，不要整句重配"
  },
  {
   "match": "凸",
   "char": "凸",
   "tone": 2,
   "tts": {
    "凸向": "圖向",
    "凸出": "圖出",
    "凸起": "圖起"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "凸念二聲ㄊㄨˊ（教育部辭典）；配音輸入用同音的「圖」"
  },
  {
   "match": "傍晚",
   "char": "傍",
   "tone": 4,
   "tts": {
    "傍晚": "棒晚"
   },
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "傍晚的傍念ㄅㄤˋ，不要念成旁；配音輸入寫「棒晚」"
  },
  {
   "match": "落跑",
   "char": "落",
   "asr": true,
   "auto": false,
   "engines": [
    "suno"
   ],
   "src": "落跑要的是台語口語念法，唱歌模型常唱成ㄌㄨㄛˋ；只能憑聽感挑同音字，不量聲調、不自動換"
  },
  {
   "match": "(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])",
   "char": "I",
   "tts": {
    "A I": "AI"
   },
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "AI 中間不要空格，寫成 A I 會被念成兩個分開的字母；前後緊接英文字（英文句子裡的 A、I）時不換",
   "upstream_match": "(?<![A-Za-z])A I(?![A-Za-z])"
  },
  {
   "match": "道之以(政|德)",
   "char": "道",
   "tone": 3,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "《論語》道之以政的道通「導」，念三聲（可手動改寫成「導之以」）；12-07 複查：「他說道之以德服人」會跨詞把說道的道換成導、讀音變錯，所以只提示，念完要聽",
   "hint_only": true
  },
  {
   "match": "客運",
   "char": "運",
   "tone": 4,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "客運曾被念成別的詞；H3 的輸入改寫同音字，會跨詞命中，不自動換"
  },
  {
   "match": "長安",
   "char": "長",
   "tone": 2,
   "auto": false,
   "engines": [
    "suno"
   ],
   "src": "地名長安的長念二聲；唱歌模型曾唱成ㄓㄤˇ。古詩與地名的破音字生歌前換同音字，會跨詞命中（延長安全），不自動換"
  },
  {
   "match": "穿幫",
   "char": "幫",
   "tone": 1,
   "tts": {
    "穿幫": "穿邦"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "穿幫的幫要有後鼻音ㄅㄤ；配音輸入寫「穿邦」"
  },
  {
   "match": "祕魯",
   "char": "祕",
   "tone": 4,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "國名祕魯的祕念ㄅㄧˋ（可手動改寫成「必魯」），神祕、隱祕接魯莽、魯國時是別的詞；比對範圍收窄了三輪仍有跨詞誤換（往左傳中、神秘魯國這類），所以只提示、合成時不換，念完要聽",
   "hint_only": true
  },
  {
   "match": "秘魯",
   "char": "秘",
   "tone": 4,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "國名秘魯的秘念ㄅㄧˋ（可手動改寫成「必魯」），神秘、隱秘接魯莽、魯國時是別的詞；比對範圍收窄了三輪仍有跨詞誤換（往左傳中、神秘魯國這類），所以只提示、合成時不換，念完要聽",
   "hint_only": true
  },
  {
   "match": "甘蔗",
   "char": "蔗",
   "tone": 4,
   "tts": {
    "甘蔗": "甘這"
   },
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "甘蔗的蔗念四聲；配音輸入寫「甘這」"
  },
  {
   "match": "阿嬤",
   "char": "嬤",
   "tone": 4,
   "tts": {
    "阿嬤": "阿罵"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "阿嬤的嬤念ㄇㄚˋ；聽寫成「阿媽」就是念錯；配音輸入寫「阿罵」"
  },
  {
   "match": "調包",
   "char": "調",
   "tone": 4,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "調包的調念ㄉㄧㄠˋ，可以直接改寫成「掉包」；會跨詞命中（協調包車），不自動換"
  },
  {
   "match": "亞馬孫",
   "char": "孫",
   "tone": 4,
   "tts": {
    "亞馬孫": "亞馬遜"
   },
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "臺灣的寫法是亞馬遜；配音輸入改成亞馬遜"
  },
  {
   "match": "一條街|街道|街上|這條街",
   "char": "街",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "街念一聲ㄐㄧㄝ；曾被念成像「該」的音"
  },
  {
   "match": "聯絡|絡",
   "char": "絡",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "聯絡的絡念四聲；H3 曾念歪"
  },
  {
   "match": "不識字|識字|認識|識",
   "char": "識",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "認識、識字的識臺灣念ㄕˋ；H3 曾念歪"
  },
  {
   "match": "看不懂|聽不懂|懂",
   "char": "懂",
   "tone": 3,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "看不懂的懂念三聲；H3 曾念歪"
  },
  {
   "match": "學校|上學",
   "char": "學",
   "tone": 2,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "學校的學念二聲；H3 曾念歪"
  },
  {
   "match": "正取",
   "char": "正",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "正取曾被念成「爭取」，台詞靠這兩個詞的差別時意思就不見了；H3 輸入改寫同音字，會跨詞命中，不自動換"
  },
  {
   "match": "聖筊",
   "char": "筊",
   "tone": 1,
   "tts": {
    "聖筊": "聖杯"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "聖筊在臺灣口語念「聖杯」；配音輸入寫「聖杯」，字幕照原字"
  },
  {
   "match": "卡(死|住|在|著)",
   "char": "卡",
   "tone": 3,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "卡住、卡死的卡念ㄎㄚˇ，不要念成ㄑㄧㄚˇ"
  },
  {
   "match": "暴虎馮河",
   "char": "馮",
   "tone": 2,
   "tts": {
    "暴虎馮河": "暴虎平河"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "暴虎馮河的馮念ㄆㄧㄥˊ；配音輸入寫「暴虎平河」"
  },
  {
   "match": "朝聞道",
   "char": "朝",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "「朝聞道」的朝念ㄓㄠ一聲（可手動改寫成「招聞道」）；12-07 複查：「王朝聞道士說法」會跨詞把王朝的朝（ㄔㄠˊ）換成招、讀音變錯，所以只提示，念完要聽",
   "hint_only": true
  },
  {
   "match": "門閂",
   "char": "閂",
   "tone": 1,
   "tts": {
    "門閂": "門栓"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "門閂的閂念ㄕㄨㄢ；配音輸入寫「門栓」"
  },
  {
   "match": "槓桿",
   "char": "桿",
   "tone": 3,
   "tts": {
    "槓桿": "槓敢"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "槓桿的桿念三聲ㄍㄢˇ；配音輸入寫「槓敢」"
  },
  {
   "match": "左傳",
   "char": "傳",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "書名《左傳》的傳念ㄓㄨㄢˋ（可手動改寫成「左撰」），往左傳球的傳念ㄔㄨㄢˊ；比對範圍收窄了三輪仍有跨詞誤換（往左傳中、神秘魯國這類），所以只提示、合成時不換，念完要聽",
   "hint_only": true
  },
  {
   "match": "用不著",
   "char": "著",
   "tone": 2,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "用不著的著念ㄓㄠˊ（可手動改寫成「用不着」）；12-07 複查：「這張圖用不著色」會跨詞把著色的著（ㄓㄨㄛˊ）換成着，繁體引擎容易念錯，所以只提示，念完要聽",
   "hint_only": true
  },
  {
   "match": "出糗",
   "char": "糗",
   "tone": 3,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "出糗的糗念三聲"
  },
  {
   "match": "碗",
   "char": "碗",
   "tone": 3,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "碗念三聲；只量音高與聽寫，不換字"
  },
  {
   "match": "採購",
   "char": "購",
   "tone": 4,
   "tts": {
    "採購": "採夠"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "採購的購念四聲；配音輸入寫「採夠」"
  },
  {
   "match": "那卷(?!宗)",
   "char": "卷",
   "tone": 3,
   "tts": {
    "那卷": "那捲"
   },
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "那卷（捲起來的東西）的卷念三聲，輸入可寫「那捲」；Ming 會把捲轉成簡體卷又念回四聲，前文要先出現「捲起來」，不自動換"
  },
  {
   "match": "挑食",
   "char": "挑",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "挑食的挑念一聲；H3 曾念成三聲，用換字工具時挑音高最平的候選"
  },
  {
   "match": "松柏|柏樹|柏油",
   "char": "柏",
   "tone": 2,
   "tts": {
    "松柏": "松博",
    "柏樹": "博樹",
    "柏油": "博油"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "ming",
    "suno"
   ],
   "src": "柏樹、松柏的柏臺灣念ㄅㄛˊ；Ming 念成ㄅㄞˇ，唱歌模型也唱錯過；配音輸入用「博」"
  },
  {
   "match": "選中間|中間",
   "char": "中",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "中間的中念一聲；同一場前面有四聲的中（中獎）時 H3 會被帶歪，換那一個字"
  },
  {
   "match": "資優",
   "char": "優",
   "tone": 1,
   "tts": {
    "資優": "姿悠"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "h3"
   ],
   "src": "資優曾被念成常用詞「自由」，聽寫也全聽成自由；H3 輸入改寫「姿悠」"
  },
  {
   "match": "最多",
   "char": "多",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "最多的多聲調對，但聲母沒爆破，聽寫成別的字；用換字工具換"
  },
  {
   "match": "(請|收|放|連|暑|寒)假|假(單|期|日)",
   "char": "假",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "請假、假期的假念四聲；假單念高了會被聽成加單。會跨詞命中，不自動換（BreezyVoice 另有注音對照）"
  },
  {
   "match": "學務處|教務處|總務處|事務|任務|服務",
   "char": "務",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "學務處、任務的務要降調；念平了會被聽成「無」"
  },
  {
   "match": "一月",
   "char": "月",
   "tone": 4,
   "tts": {
    "一月那場": "一月，那場"
   },
   "asr": true,
   "auto": true,
   "engines": [
    "all"
   ],
   "src": "一月接那場時月沒降、黏在一起被聽成「醫院」；配音輸入在中間加逗號"
  },
  {
   "match": "還沒",
   "char": "還",
   "tone": 2,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "還沒的還聲母不見會被聽成別的字；用換字工具換"
  },
  {
   "match": "書跟數|書和數",
   "char": "書",
   "tone": 1,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "書跟數兩個單音字連念很難清楚，換字、重配都救不回，改台詞（例如讀書跟算數）"
  },
  {
   "match": "研議|研習|研究",
   "char": "研",
   "tone": 2,
   "asr": true,
   "auto": false,
   "engines": [
    "all"
   ],
   "src": "研議的研要上揚；念平了會聽成演繹；口語少見的詞直接改台詞"
  },
  {
   "match": "作業",
   "char": "業",
   "tone": 4,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "作業曾被念成像「座右」；H3 輸入改寫同音字，會跨詞命中（合作業務），不自動換"
  },
  {
   "match": "心評",
   "char": "評",
   "tone": 2,
   "asr": true,
   "auto": false,
   "engines": [
    "h3"
   ],
   "src": "心評曾被念成「新品」，改寫同音字也沒救；用換字工具拿 Ming 念的兩個字換掉"
  }
 ]
}
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_PRON_RULES_JSON_28F787ED08

# media-asset-kit/scripts/pron_rules.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/pron_rules.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/pron_rules.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_PRON_RULES_PY_A31531B6BC'
#!/usr/bin/env python3
"""Pronunciation rules for the TTS engines (media-asset-kit). Standard library only, so every engine's venv can use it.

One rules list serves two jobs:
  - before synthesis, ming_tts.py, breezyvoice_tts.py and drama3_tts.py swap the words the engine misreads for
    same-sound characters (only rules with "auto": true; subtitles and scripts keep the original words);
  - before delivery, film_mac.py merges the same list into upstream's pron_guard check (see merge_pron_rules).

Rules come from scripts/pron_rules.json (this skill's table, grouped by engine with "engines") plus the user's own
$MEDIA_KIT_HOME/film-mac/pron_guard_rules.local.json (same {"rules": [...]} shape; no "engines" means every engine).

  python3 pron_rules.py --engine ming --text "背誦槓桿原理"       dry run: print what the engine would be given
  python3 pron_rules.py --engine ming --text "..." --json         the same as JSON
  python3 pron_rules.py --list [--engine h3]                      the rules that apply to an engine
Nothing here synthesizes, downloads or sends anything. MEDIA_KIT_PRON_RULES=0 (or false / off / no) turns the swap
off for one run. A broken skill table stops the runners (nothing is synthesized); a broken local rule is skipped.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES_FILE = HERE / "pron_rules.json"
LOCAL_NAME = "pron_guard_rules.local.json"
# "all" = seen with no particular engine. h3 = MiniMax H3 speaking its own lines; suno = sung lyrics (Suno, YuE2,
# ACE-Step); edge = Edge-TTS; the rest are this toolkit's local voices.
ENGINES = ("all", "ming", "breezyvoice", "breeze2", "drama3", "h3", "suno", "voxcpm2", "edge")


def default_home() -> Path:
    if os.environ.get("MEDIA_KIT_HOME"):
        return Path(os.environ["MEDIA_KIT_HOME"]).expanduser()
    base = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools"))
    return base / "media-asset-kit"


def rule_problems(rule) -> list[str]:
    """Why a rule would break upstream's pron_guard.py, which reads every rule at once (one bad pattern or a missing
    key crashes the whole check), or the swap here. Same checks as upstream's selftest ① (pattern compiles, has src
    and char), plus the field types pron_guard reads and this skill's "engines"."""
    if not isinstance(rule, dict):
        return ["不是 {…} 物件"]
    out = []
    pattern = rule.get("match")
    if not isinstance(pattern, str) or not pattern:
        out.append("沒有 match")
    else:
        try:
            re.compile(pattern)
        except re.error as err:
            out.append(f"match 不是正確的正規式：{err}")
    for key in ("src", "char"):
        if not isinstance(rule.get(key), str) or not rule.get(key):
            out.append(f"沒有 {key}")
    tone = rule.get("tone")
    if tone is not None and (isinstance(tone, bool) or tone not in (1, 2, 3, 4)):
        out.append("tone 要是 1–4")
    # pron_guard.py reads r.get("tts", {}).items(): a key that is there but null (or a list) crashes it, so only a
    # missing key is fine. tone may be null (it skips falsy tones); asr and auto are only tested for truth.
    if "tts" in rule:
        tts = rule["tts"]
        if not (isinstance(tts, dict) and all(isinstance(k, str) and k and isinstance(v, str) for k, v in tts.items())):
            out.append("tts 要是 {原字: 換成的字}（不用換字就整個拿掉，不要寫 null）")
    if "hint_only" in rule and not isinstance(rule["hint_only"], bool):
        out.append("hint_only 要寫 true 或 false")
    if rule.get("hint_only") is True and rule.get("auto") is True:
        out.append("hint_only 的條目只給提示，不能同時 auto")
    if "engines" in rule:
        eng = rule["engines"]
        if not (isinstance(eng, list) and eng and all(isinstance(e, str) for e in eng)):
            out.append("engines 要是引擎名稱的清單，例如 [\"ming\"]")
        else:
            bad = [e for e in eng if e not in ENGINES]
            if bad:
                out.append(f"engines 有不認得的名稱 {bad}（可用：{'、'.join(ENGINES)}）")
    return out


def _read(path: Path) -> list:
    data = json.loads(path.read_text(encoding="utf-8"))
    rules = data.get("rules") if isinstance(data, dict) else None
    if not isinstance(rules, list):
        raise ValueError('格式不是 {"rules": [...]}')
    return rules


def kit_rules(path: Path | None = None) -> list[dict]:
    """This skill's table (RULES_FILE unless a path is given). A broken file or entry is a bug in the skill, so it
    raises ValueError (or OSError) instead of skipping anything: engine_input() turns that into a stop before
    synthesis, film_mac leaves the table out of the merge and says so."""
    path = RULES_FILE if path is None else path
    rules = _read(path)
    for i, rule in enumerate(rules, 1):
        problems = rule_problems(rule)
        if problems:
            raise ValueError(f"{path.name} 第 {i} 條：{'；'.join(problems)}")
    return rules


def local_rules(home: Path | None = None, warn=print) -> list[dict]:
    """The user's own rules; a broken one is left out and named, a broken file means none."""
    path = (home or default_home()) / "film-mac" / LOCAL_NAME
    if not path.exists():
        return []
    try:
        rules = _read(path)
    except (OSError, ValueError) as err:
        warn(f"[pron] {path} 讀不出來（{err}），只用 skill 內建的讀音規則")
        return []
    kept = []
    for i, rule in enumerate(rules, 1):
        problems = rule_problems(rule)
        if problems:
            warn(f"[pron] {LOCAL_NAME} 第 {i} 條沒有用上（{'；'.join(problems)}）")
            continue
        if "auto" in rule and not isinstance(rule["auto"], bool):
            warn(f"[pron] {LOCAL_NAME} 第 {i} 條的 auto 要寫 true 或 false（現在是 {rule['auto']!r}），"
                 "只有布林值 true 會自動換字，這條只列成建議")
        kept.append(rule)
    return kept


def load(home: Path | None = None, warn=print) -> list[dict]:
    """Kit rules, then local rules; a kit rule with the same match and char as a local one gives way to it. Local
    rules swap before TTS too (when "auto" is true), not only in film_mac's pron_guard check."""
    mine = local_rules(home, warn)
    taken = {(r["match"], r["char"]) for r in mine}
    return [r for r in kit_rules() if (r["match"], r["char"]) not in taken] + mine


def for_engine(rules: list[dict], engine: str) -> list[dict]:
    if engine not in ENGINES:
        raise ValueError(f"不認得的引擎 {engine!r}（可用：{'、'.join(ENGINES)}）")
    return [r for r in rules if engine == "all" or set(r.get("engines") or ["all"]) & {"all", engine}]


def _spans(pattern: str, text: str) -> list[tuple[int, int]]:
    """Where the rule's context pattern matches, tried at every position (finditer alone would let 「要背」 use up the
    背 of 「要背誦」 and hide 「背誦」). Lookbehinds still see the text before each position."""
    rx = re.compile(pattern)
    return [(i, m.end()) for i in range(len(text)) for m in [rx.match(text, i)] if m and m.end() > i]


def _hits(rule: dict, text: str) -> list[tuple[int, int, str, str]]:
    """(start, end, original, replacement) for each tts key that lies inside a match of the rule, or holds a whole
    match (a key such as 凸出 or 一月那場 is longer than its rule's pattern 凸 / 一月)."""
    spans = _spans(rule["match"], text)
    found = []
    for src, dst in (rule.get("tts") or {}).items():
        for m in re.finditer(re.escape(src), text):
            a, b = m.span()
            if any((s <= a and b <= e) or (a <= s and e <= b) for s, e in spans):
                found.append((a, b, src, dst))
    return found


def _listen(rule: dict, text: str, hits: list, advice: list) -> None:
    """A rule whose pattern matches but whose swap list has nothing for this sentence: the word is still one this
    engine has misread, so a person listens to it after synthesis."""
    if hits:
        return
    m = re.search(rule["match"], text)
    if m and m.group(0):
        advice.append({"word": m.group(0), "suggest": None, "char": rule["char"], "tone": rule.get("tone"),
                       "why": rule["src"], "kind": "念完要聽"})


def apply(text: str, engine: str, rules: list[dict] | None = None) -> tuple[str, list[dict], list[dict]]:
    """Swap misread words for one engine. Returns (text for the engine, swaps made, advice).

    Only "auto": true rules swap. A tts key counts only where that rule's pattern matches (so 背書包 is not 備書包);
    where two swaps overlap the earlier, longer one wins. Advice lists the rest a person should look at: swaps from rules
    without auto (a key that may cross a word boundary), and words with a known misreading but no swap."""
    rules = for_engine(load() if rules is None else rules, engine)
    swaps, advice = [], []
    for rule in rules:
        hits = _hits(rule, text)
        if rule.get("auto") is not True:
            for a, b, src, dst in hits:
                advice.append({"word": src, "suggest": dst, "char": rule["char"], "tone": rule.get("tone"),
                               "why": rule["src"], "kind": "建議手動換"})
            _listen(rule, text, hits, advice)
            continue
        _listen(rule, text, hits, advice)
        hits.sort(key=lambda h: (h[0], -(h[1] - h[0])))
        parts, pos = [], 0
        for a, b, src, dst in hits:
            if a < pos:
                continue
            parts += [text[pos:a], dst]
            pos = b
            swaps.append({"word": src, "to": dst, "why": rule["src"]})
        parts.append(text[pos:])
        text = "".join(parts)
    return text, swaps, advice


OFF = ("0", "false", "off", "no")


def engine_input(text: str, engine: str, log=None) -> str:
    """What a TTS runner sends: the swapped text, each swap printed once. MEDIA_KIT_PRON_RULES=0 / false / off / no
    skips it. A broken skill table stops synthesis (SystemExit with the reason, exit code 1) so a line is never
    spoken without the swaps the user expects; a broken local rule is only left out (local_rules)."""
    if os.environ.get("MEDIA_KIT_PRON_RULES", "1").strip().lower() in OFF:
        return text
    say = log or (lambda m: print(m, file=sys.stderr, flush=True))
    try:
        out, swaps, _ = apply(text, engine, load(warn=say))
    except (OSError, ValueError, re.error) as err:
        raise SystemExit(f"STOP：讀音換字表 {RULES_FILE.name} 壞了（{err}），沒有合成。修好規則表（跑 tests/test_pron_rules.py），"
                         "或這次確定不換字就設 MEDIA_KIT_PRON_RULES=0 再跑")
    for s in swaps:
        say(f"[pron] {s['word']} → {s['to']}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--engine", default="all", choices=ENGINES)
    ap.add_argument("--text", help="test sentence; only printed, never synthesized")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true", help="list the rules for --engine")
    ap.add_argument("--home", type=Path, help="MEDIA_KIT_HOME (for the local rules file)")
    a = ap.parse_args(argv)
    rules = load(a.home)
    if a.list:
        picked = for_engine(rules, a.engine)
        for r in picked:
            mark = "自動換" if r.get("auto") is True else ("建議換" if r.get("tts") else "只檢查")
            print(f"[{','.join(r.get('engines') or ['all'])}] {r['match']}  {mark}  {r.get('tts') or ''}  {r['src']}")
        print(f"共 {len(picked)} 條（{a.engine}）")
        return 0
    if not a.text:
        ap.error("要 --text（或 --list）")
    out, swaps, advice = apply(a.text, a.engine, rules)
    if a.json:
        print(json.dumps({"engine": a.engine, "text": a.text, "engine_input": out, "swaps": swaps, "advice": advice},
                         ensure_ascii=False, indent=1))
        return 0
    print(f"引擎：{a.engine}（只示範，不合成）")
    print(f"原文：{a.text}")
    print(f"送進引擎：{out}")
    for s in swaps:
        print(f"  換字 {s['word']} → {s['to']}：{s['why']}")
    for v in advice:
        tail = f"，可換成「{v['suggest']}」" if v["suggest"] else ""
        print(f"  {v['kind']} {v['word']}（{v['char']} {v['tone'] or '-'} 聲）{tail}：{v['why']}")
    if not swaps and not advice:
        print("  這句沒有命中任何讀音規則")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_PRON_RULES_PY_A31531B6BC

# media-asset-kit/scripts/ref_music_profile.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/ref_music_profile.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/ref_music_profile.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_REF_MUSIC_PROFILE_PY_318ACF4FD0'
#!/usr/bin/env python3
"""Describe a reference music clip so a background-music prompt can say what "this feel" means.

The user hands over a track they like ("make it sound like this") instead of an adjective.
This script listens to a slice of it locally and reports numbers plus plain keywords:
tempo, key and mode, brightness, low-end weight, note density and loudness movement.
The keywords line can go into `media_kit.py score --style`; it leaves tempo out on purpose,
because a steady pulse is often reported at half or double the felt beat. The key goes into
`--key` only when it is not printed as unclear, and the whole-number tempo (`bpm_for_score`)
goes into `--bpm` once a listener has picked it among the printed candidates.

Only ffmpeg (to decode) and numpy are needed; nothing is uploaded and no model is downloaded.
The estimates are rough: tempo can land on a neighbouring, half or double value (the next two
candidates are printed so the listener can pick the one that matches the feel), and key can
be the relative major/minor. A lone chord is not a key (a bare major triad matches the minor key
a third above about as well), so fewer than four different notes give "unclear"; give it a
passage with a melody. Confidence values say how
sure each one is, and low-confidence or ambiguous items are left out of the keyword line.
"""

from __future__ import annotations

import argparse
import math
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 22050
FRAME = 2048
KEY_FRAME, KEY_HOP = 8192, 4096  # key detection needs finer frequency steps
HOP = 512

# Krumhansl-Kessler key profiles, index 0 = tonic.
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

MIN_SECONDS = 4.0
MIN_ONSET_RATE = 0.5  # attacks per second below which no tempo is reported
KEYWORD_CONFIDENCE = 0.3
ONSET_FLOOR = 0.1  # stationary signals measure about 0.01, real note attacks 0.8 and up
MIN_BPM, MAX_BPM = 40, 200
MIN_PULSE = 0.12  # autocorrelation a beat needs to count
KEY_LOW_HZ, KEY_HIGH_HZ = 55, 2000
MAX_FLATNESS = 0.35  # spectral flatness above this is noise-like: no key
MAX_DURATION = 300.0
RELATIVE_GAP = 0.1  # below this the relative major/minor is as likely: no mood word
THIRD_RATIO = 1.5  # the mode's own third must beat the other third by this much
PRESENT_SHARE = 0.25  # a pitch class counts as sounding at this share of the strongest one
PRESENT_FRAMES = 0.05  # ... in at least this share of frames
RIVAL_GAP = 0.1  # needed lead over the mediant rival (wrong reads scored under 0.09, right ones over 0.12)
MIN_DISTINCT_NOTES = 3  # a single note, octave or open fifth does not define a mode
MIN_KEY_NOTES = 4  # a lone triad is a chord, not a key (bare major triads read as the minor a third up)
MIN_BAND_SHARE = 0.2  # share of energy that must sit in the key band; sub-bass hum alone gives no key
LOW_SUSTAIN = 0.6  # share of frames the low band must keep sounding to count as a drone or pad


class ProfileError(RuntimeError):
    pass


def has_audio_stream(path: Path, ffmpeg: str) -> bool:
    """False only when ffprobe (next to ffmpeg, or on PATH) positively finds no audio stream."""
    probe = shutil.which("ffprobe", path=str(Path(ffmpeg).parent)) or shutil.which("ffprobe")
    if not probe:
        return True
    run = subprocess.run([probe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return run.returncode != 0 or bool(run.stdout.strip())


def decode(path: Path, start: float, duration: float, ffmpeg: str | None = None) -> np.ndarray:
    """Mono float32 samples at SR for [start, start+duration) of any file ffmpeg can read."""
    exe = ffmpeg or shutil.which("ffmpeg")
    if not exe:
        raise ProfileError("ffmpeg not found (LazyPack Item 34 installs it)")
    if not path.is_file():
        raise ProfileError(f"file not found: {path}")
    cmd = [exe, "-v", "error", "-nostdin", "-ss", f"{max(0.0, start):.3f}", "-t", f"{duration:.3f}",
           "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    run = subprocess.run(cmd, capture_output=True)
    if run.returncode != 0:
        if not has_audio_stream(path, exe):
            raise ProfileError(f"no audio track in {path.name}")
        msg = run.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ProfileError("ffmpeg could not decode the file: " + (msg[-1] if msg else f"exit {run.returncode}"))
    samples = np.frombuffer(run.stdout, dtype="<f4").astype(np.float64)
    if samples.size == 0 and start > 0:
        raise ProfileError(f"no audio after --start {start:g}s (the file is shorter than that)")
    return samples


def frames(y: np.ndarray, size: int = FRAME, hop: int = HOP) -> np.ndarray:
    """Overlapping frames as a read-only view (no copy), shape (frames, size)."""
    if len(y) < size:
        y = np.pad(y, (0, size - len(y)))
    return np.lib.stride_tricks.sliding_window_view(y, size)[::hop]


def frames_spectrum(y: np.ndarray) -> np.ndarray:
    """Magnitude spectrogram, shape (frames, bins)."""
    return np.abs(np.fft.rfft(frames(y) * np.hanning(FRAME), axis=1))


def onset_autocorrelation(onset: np.ndarray) -> np.ndarray | None:
    """Normalised autocorrelation of the onset envelope, or None when it is flat."""
    env = onset - onset.mean()
    if not np.any(env) or len(env) < 8:
        return None
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    return ac / ac[0] if ac[0] > 0 else None


def lag_range(ac: np.ndarray) -> tuple[int, int]:
    fps = SR / HOP
    return max(1, int(fps * 60 / MAX_BPM)), min(len(ac) - 2, int(np.ceil(fps * 60 / MIN_BPM)))


def refine(ac: np.ndarray, lag: int) -> float:
    """Sub-frame lag by parabolic interpolation, so fast tempi are not off by a whole frame."""
    a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
    denom = a - 2 * b + c
    return lag + (0.5 * (a - c) / denom if denom != 0 else 0.0)


def to_bpm(lag: float) -> float:
    return round(float(60 * SR / HOP / lag), 1)


def estimate_tempo(onset: np.ndarray) -> tuple[float | None, float]:
    """(bpm, confidence 0-1) from the onset autocorrelation; None when the pulse is too weak."""
    ac = onset_autocorrelation(onset)
    if ac is None:
        return None, 0.0
    lo, hi = lag_range(ac)
    if hi <= lo + 1:
        return None, 0.0
    lags = np.arange(lo, hi + 1)
    # Mild preference for 80-160 BPM so a beat is not reported at its half or double.
    weight = np.exp(-0.5 * (np.log2((60 * SR / HOP / lags) / 115.0) / 0.9) ** 2)
    best = int(lags[np.argmax(ac[lags] * weight)])
    peak = float(ac[best])
    if peak < MIN_PULSE:
        return None, round(max(0.0, peak), 2)
    return to_bpm(refine(ac, best)), round(min(1.0, peak), 2)


def tempo_candidates(onset: np.ndarray, main: float | None, count: int = 2) -> list[float]:
    """Other tempi the listener may feel (neighbouring, half or double), strongest first.

    Only real local peaks that reach MIN_PULSE and a third of the main peak are listed, each
    refined like the main estimate and at least 8% away from it and from each other.
    """
    ac = onset_autocorrelation(onset)
    if ac is None or main is None:
        return []
    lo, hi = lag_range(ac)
    if hi <= lo + 1:
        return []
    main_strength = float(ac[lo:hi + 1].max())
    floor = max(MIN_PULSE, main_strength / 3)
    peaks = [lag for lag in range(lo, hi + 1)
             if ac[lag] >= ac[lag - 1] and ac[lag] >= ac[lag + 1] and ac[lag] >= floor]
    peaks.sort(key=lambda lag: -ac[lag])
    chosen: list[float] = []
    for lag in peaks:
        bpm = to_bpm(refine(ac, lag))
        if all(abs(bpm - c) / c > 0.08 for c in [main, *chosen]):
            chosen.append(bpm)
        if len(chosen) == count:
            break
    return chosen


def estimate_key(y: np.ndarray) -> tuple[str | None, str | None, float, str | None, float, bool]:
    """(tonic, 'major'|'minor', confidence, relative key, score gap to it) from chroma vs key profiles.

    A key and its relative major/minor share the same notes, so they often score almost the
    same; the relative key and the gap are returned so callers can show both and skip the
    major/minor mood word when the gap is small. The last value says whether the third that
    defines the mode is clearly there (an open fifth has none, so its mode is a guess).

    Each pitch class is averaged over its FFT bins (low notes get fewer bins than high ones,
    which would otherwise bias a flat spectrum toward A-C), and each frame is normalised
    before averaging so loud passages do not decide alone. Noise-like spectra (high spectral
    flatness) and weak or ambiguous matches return low confidence or no key.
    """
    # A longer window than the rest of the analysis: at 2048 samples one FFT bin (10.8 Hz) is
    # wider than a semitone below about 180 Hz, so bass notes would smear across pitch classes.
    spec = np.abs(np.fft.rfft(frames(y, KEY_FRAME, KEY_HOP) * np.hanning(KEY_FRAME), axis=1))
    freqs = np.fft.rfftfreq(KEY_FRAME, 1 / SR)
    usable = (freqs >= KEY_LOW_HZ) & (freqs <= KEY_HIGH_HZ)
    band = spec[:, usable] ** 2
    if band.sum() < MIN_BAND_SHARE * (spec ** 2).sum():
        return None, None, 0.0, None, 0.0, False
    loud = band.sum(axis=1) > band.sum(axis=1).max() * 1e-3
    if not np.any(loud):
        return None, None, 0.0, None, 0.0, False
    band = band[loud]
    flatness = float(np.mean(np.exp(np.mean(np.log(band + 1e-12), axis=1)) / (np.mean(band, axis=1) + 1e-12)))
    if flatness > MAX_FLATNESS:
        return None, None, 0.0, None, 0.0, False
    midi = 69 + 12 * np.log2(freqs[usable] / 440.0)
    pitch_class = np.mod(np.round(midi), 12).astype(int)
    bins = np.bincount(pitch_class, minlength=12).astype(float)
    per_frame = np.stack([np.bincount(pitch_class, weights=row, minlength=12) for row in band]) / bins
    raw_frames = per_frame.copy()
    per_frame /= per_frame.sum(axis=1, keepdims=True)
    chroma = per_frame.mean(axis=0)
    if np.allclose(chroma, chroma.mean()):
        return None, None, 0.0, None, 0.0, False
    scores = []
    for mode, profile in (("major", MAJOR), ("minor", MINOR)):
        for tonic in range(12):
            r = np.corrcoef(chroma, np.roll(profile, tonic))[0, 1]
            scores.append((float(r), NOTES[tonic], mode))
    by_key = {(name, mode): r for r, name, mode in scores}
    scores.sort(reverse=True)
    best, second = scores[0], scores[1]
    margin = min(1.0, (best[0] - second[0]) * 4)
    fit = min(1.0, max(0.0, (best[0] - 0.5) / 0.3))
    tonic = NOTES.index(best[1])
    relative = (NOTES[(tonic + 9) % 12], "minor") if best[2] == "major" else (NOTES[(tonic + 3) % 12], "major")
    gap = best[0] - by_key[relative]
    major_third, minor_third = chroma[(tonic + 4) % 12], chroma[(tonic + 3) % 12]
    own, other = (major_third, minor_third) if best[2] == "major" else (minor_third, major_third)
    # Pitch classes that really sound: in a frame a class counts at a quarter of that frame's
    # strongest one (leakage stays below that), and overall it must sound in some frames, so a
    # quiet melody over a loud pad still counts while momentary leakage does not.
    loud_in_frame = raw_frames >= PRESENT_SHARE * raw_frames.max(axis=1, keepdims=True)
    present = loud_in_frame.mean(axis=0) >= PRESENT_FRAMES
    distinct = int(present.sum())
    own_index = (tonic + 4) % 12 if best[2] == "major" else (tonic + 3) % 12
    mode_clear = bool(distinct >= MIN_DISTINCT_NOTES and present[own_index] and own >= THIRD_RATIO * other)
    enough_notes = distinct >= MIN_KEY_NOTES
    # Mediant rival: a major key and the minor key a major third above share two triad notes
    # (A major / C# minor) and key profiles confuse them; a close score means "unclear".
    rival = (NOTES[(tonic + 4) % 12], "minor") if best[2] == "major" else (NOTES[(tonic - 4) % 12], "major")
    rival_clear = best[0] - by_key[rival] >= RIVAL_GAP
    return (best[1], best[2], round(margin * fit, 2) if enough_notes and rival_clear else 0.0,
            f"{relative[0]} {relative[1]}", round(float(gap), 2), mode_clear)


def analyse(y: np.ndarray) -> dict:
    """Numbers and keywords for mono samples at SR."""
    seconds = len(y) / SR
    if seconds < MIN_SECONDS:
        raise ProfileError(f"clip too short: {seconds:.1f}s (need at least {MIN_SECONDS:.0f}s)")
    peak = float(np.max(np.abs(y))) if len(y) else 0.0
    if peak < 1e-4:
        raise ProfileError("clip is silent")
    spec = frames_spectrum(y)
    power = spec ** 2
    freqs = np.fft.rfftfreq(FRAME, 1 / SR)

    frame_rms = np.sqrt(np.mean(frames(y) ** 2, axis=1))
    rms_db = 20 * np.log10(np.maximum(frame_rms, 1e-9))
    loud = rms_db[rms_db > rms_db.max() - 60]
    dyn_range = float(np.percentile(loud, 95) - np.percentile(loud, 10))
    total = power.sum(axis=1)
    voiced = total > total.max() * 1e-4
    centroid = float(np.sum((power[voiced] * freqs).sum(axis=1)) / np.sum(total[voiced]))
    low_ratio = float(power[:, freqs < 200].sum() / power.sum())
    low_frames = power[:, freqs < 200].sum(axis=1)
    # Share of frames where the low band keeps sounding: a pad stays up, a kick drum only spikes.
    low_sustain = float(np.mean(low_frames > 0.1 * np.percentile(low_frames, 95))) if low_frames.any() else 0.0

    log_spec = np.log1p(spec)
    flux = np.maximum(0.0, np.diff(log_spec, axis=0)).sum(axis=1)
    flux = np.concatenate([[0.0], flux])
    smooth = np.convolve(flux, np.ones(3) / 3, mode="same")
    # Relative threshold finds the peaks; the absolute floor (a share of the average frame's
    # log-spectrum) keeps sustained tones and steady noise from counting ripple as attacks.
    base = float(log_spec.sum(axis=1).mean()) or 1.0
    threshold = max(np.median(smooth) + 1.5 * np.std(smooth), np.median(smooth) + ONSET_FLOOR * base)
    peaks = (smooth[1:-1] > smooth[:-2]) & (smooth[1:-1] >= smooth[2:]) & (smooth[1:-1] > threshold)
    onset_rate = float(peaks.sum() / seconds)

    # A pulse needs real note attacks; without them the envelope only holds framing ripple.
    bpm, bpm_conf = estimate_tempo(smooth) if onset_rate >= MIN_ONSET_RATE else (None, 0.0)
    tonic, mode, key_conf, relative, relative_gap, mode_clear = estimate_key(y)
    others = tempo_candidates(smooth, bpm)

    result = {
        "seconds": round(seconds, 1),
        "tempo_bpm": bpm,
        "tempo_confidence": bpm_conf,
        "tempo_alternatives": others,
        "bpm_for_score": int(round(bpm)) if bpm else None,
        "key": f"{tonic} {mode}" if tonic else None,
        "key_confidence": key_conf,
        "key_relative": relative if tonic else None,
        "key_relative_gap": relative_gap,
        "mode_clear": mode_clear if tonic else False,
        "brightness_hz": round(centroid),
        "low_end_ratio": round(low_ratio, 3),
        "low_end_sustain": round(low_sustain, 2),
        "onsets_per_second": round(onset_rate, 2),
        "dynamic_range_db": round(dyn_range, 1),
        "peak_dbfs": round(float(20 * np.log10(peak)), 1),
    }
    result["keywords"] = keywords(result)
    return result


def key_is_usable(r: dict) -> bool:
    """Key fit for --key: confident, and the third that decides major or minor is really there."""
    return bool(r["key"]) and r["key_confidence"] >= KEYWORD_CONFIDENCE and r["mode_clear"]


def keywords(r: dict) -> list[str]:
    """English style words (Music 3 prompts are steadier in English); low-confidence items are skipped."""
    words: list[str] = []
    # No slow/mid/upbeat word: the estimate can be half or double the felt beat, so tempo
    # reaches the prompt only through --bpm after a listener picks it.
    if r["tempo_bpm"] is None and r["onsets_per_second"] < MIN_ONSET_RATE:
        words.append("free-time, no steady pulse")
    if key_is_usable(r) and r["key_relative_gap"] >= RELATIVE_GAP:
        words.append("warm major tonality" if r["key"].endswith("major") else "introspective minor tonality")
    c = r["brightness_hz"]
    words.append("dark, mellow timbre" if c < 1200 else "balanced timbre" if c < 2800 else "bright, airy timbre")
    if r["low_end_ratio"] >= 0.45 and r["low_end_sustain"] >= LOW_SUSTAIN:
        words.append("sustained low drone or pad underneath")
    rate = r["onsets_per_second"]
    words.append("sparse, spacious notes" if rate < 1.0 else "moderate activity" if rate < 3.0 else "busy, rhythmic")
    words.append("gentle, even dynamics" if r["dynamic_range_db"] < 10 else "noticeable swells and drops")
    return words


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="audio or video file with the reference music")
    ap.add_argument("--start", type=float, default=0.0, help="seconds to skip first (default 0)")
    ap.add_argument("--duration", type=float, default=90.0, help="seconds to analyse (default 90; long tracks need only a slice)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    a = ap.parse_args(argv)
    if not (math.isfinite(a.start) and a.start >= 0):
        ap.error("--start must be a finite number of seconds, 0 or more")
    if not 0 < a.duration <= MAX_DURATION:
        ap.error(f"--duration must be between 0 and {MAX_DURATION:.0f} seconds (a slice is enough)")
    try:
        result = analyse(decode(Path(a.file).expanduser(), a.start, a.duration))
    except ProfileError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    tempo = (f"{result['tempo_bpm']} BPM (confidence {result['tempo_confidence']})"
             if result["tempo_bpm"] else "no steady beat")
    if result["tempo_alternatives"]:
        tempo += "  also possible: " + ", ".join(f"{c} BPM" for c in result["tempo_alternatives"])
    if result["bpm_for_score"]:
        tempo += f"  (after listening, e.g. --bpm {result['bpm_for_score']})"
    if key_is_usable(result):
        key = (f"{result['key']} (confidence {result['key_confidence']}; relative {result['key_relative']}, "
               f"score gap {result['key_relative_gap']})")
    elif result["key"]:
        why = ("" if result["mode_clear"] and result["key_confidence"] > 0
               else "too few different notes, no third, or a close rival key; ")
        key = (f"unclear (best guess {result['key']}, confidence {result['key_confidence']}; {why}"
               "do not pass as --key)")
    else:
        key = "unclear"
    print(f"ANALYSED {result['seconds']}s")
    print(f"TEMPO {tempo}")
    print(f"KEY {key}")
    print(f"BRIGHTNESS {result['brightness_hz']} Hz  LOW_END {result['low_end_ratio']}  "
          f"ONSETS/s {result['onsets_per_second']}  DYNAMICS {result['dynamic_range_db']} dB  PEAK {result['peak_dbfs']} dBFS")
    print("STYLE " + ", ".join(result["keywords"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_REF_MUSIC_PROFILE_PY_318ACF4FD0

# media-asset-kit/scripts/tool_eval_gate.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/tool_eval_gate.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/tool_eval_gate.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_TOOL_EVAL_GATE_PY_F0466A79A1'
#!/usr/bin/env python3
"""TOOL_EVALUATION.md gate for paid / upload commands (media-asset-kit).

Global rule (core-rules "影片工具規劃共用評估"): before the first step that spends money or uploads material, the
project needs a TOOL_EVALUATION.md that passes video-tool-evaluation's validate_tool_evaluation.py. A single step with
an already named tool may reuse the project's approved evaluation, so this does not ask for a new one each time: it
looks for the project's file (or takes --tool-evaluation), validates it with the shared validator, and checks that the
row for the route about to be used is `selected` or `fallback`.

Used by minimax_h3.py (run / regen with --yes) and kie_suno.py (submit / replace with --yes). Estimates and dry runs
are not gated. Standard library only.
"""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "TOOL_EVALUATION.md"
USABLE = ("selected", "fallback")
MAX_UP = 8            # folders walked up from each starting point
PROJECT_MARKERS = ("AGENTS.md", ".git", "HANDOFF.md")   # a project root: never look above it
EXIT_NO_EVALUATION = 6


def validator_path() -> Path:
    given = os.environ.get("VIDEO_TOOL_EVALUATION_VALIDATOR")
    if given:
        return Path(given).expanduser()
    return HERE.parents[1] / "video-tool-evaluation" / "scripts" / "validate_tool_evaluation.py"


def _load_validator():
    path = validator_path()
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("validate_tool_evaluation", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find(starts: list[Path]) -> tuple[Path | None, list[Path]]:
    """The nearest TOOL_EVALUATION.md above any starting point (a file counts from its folder). Stops at the project
    root (a folder with AGENTS.md, .git or HANDOFF.md), so a shared parent folder's evaluation of another project is
    never picked up; never looks in the home folder itself or above it. Returns the file (or None) and the folders
    looked in."""
    home = Path.home().resolve()
    seen: list[Path] = []
    for start in starts:
        if not start:
            continue
        p = Path(start).expanduser().resolve()
        d = p if p.is_dir() or not p.suffix else p.parent
        for folder in [d, *d.parents][:MAX_UP]:
            if folder == home or folder in home.parents:
                break
            if folder in seen:
                continue
            seen.append(folder)
            if (folder / NAME).is_file():
                return folder / NAME, seen
            if any((folder / m).exists() for m in PROJECT_MARKERS):
                break
    return None, seen


def check(explicit: str | None, starts: list[Path], route: str, usable: tuple[str, ...] = USABLE,
          hint: str = "") -> tuple[Path | None, str | None]:
    """(file, None) when the evaluation passes and `route` is usable, else (file or None, why not). An optional
    catalog row (the validator's OPTIONAL_ROUTE_IDS) that is missing counts as `excluded`; `usable` narrows what
    passes (kie_video.py wants `selected` only) and `hint` says how to write the row."""
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if path.is_dir():
            path = path / NAME
        if not path.is_file():
            return None, f"--tool-evaluation 指的檔案不存在：{path}"
    else:
        path, seen = find(starts)
        if not path:
            where = "、".join(str(s) for s in seen[:6]) or "（沒有可找的資料夾）"
            return None, (f"找不到 {NAME}（往上找過：{where}）。專案規劃檔在別的資料夾時，用 --tool-evaluation <路徑> 指定")
    mod = _load_validator()
    if mod is None:
        return path, f"找不到共用驗證腳本 {validator_path()}，無法確認工具評估"
    try:
        rows = mod.parse_rows(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as err:
        return path, f"{path} 驗證沒過：{err}"
    errors = mod.validate_rows(rows)
    if errors:
        return path, f"{path} 驗證沒過：" + "；".join(errors[:5]) + ("…" if len(errors) > 5 else "")
    missing = route not in rows
    status = "excluded" if missing and route in getattr(mod, "OPTIONAL_ROUTE_IDS", ()) else rows.get(route, ("", ""))[1]
    if status not in usable:
        want = " 或 ".join(usable)
        where = "沒有這一列（選填列沒寫就當 excluded）" if missing else f"的 `{route}` 列是 `{status}`"
        return path, (f"{path} {where}，要是 {want} 才能用；要用這條路線就先在表格{'加上' if missing else '改好'}那一列"
                      f"並寫明理由，重新驗證{('。' + hint) if hint else ''}")
    return path, None


def gate(explicit: str | None, starts: list[Path], route: str, what: str, usable: tuple[str, ...] = USABLE,
         hint: str = "") -> tuple[int | None, Path | None]:
    """Print the outcome. Returns (exit code to stop with, None) or (None, the evaluation file)."""
    path, why = check(explicit, starts, route, usable, hint)
    if why:
        print(f"STOP：{what}會付費或上傳，第一次加 --yes 之前要有通過 validate_tool_evaluation.py 的 {NAME}"
              f"（同一個專案已核准過的可以沿用）。{why}。沒有送出、沒有扣款。")
        return EXIT_NO_EVALUATION, None
    print(f"[ok] 工具評估 {path} 通過驗證（`{route}` 可用），沿用這份。", flush=True)
    return None, path
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_TOOL_EVAL_GATE_PY_F0466A79A1

# media-asset-kit/scripts/vc_swap_mac.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vc_swap_mac.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vc_swap_mac.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VC_SWAP_MAC_PY_77FA0585C2'
#!/usr/bin/env python3
"""Run upstream's line-fix tool vc_swap.py (replace a misread character in a finished clip, keep the timing) on an
Apple Silicon Mac (media-asset-kit, component vcswap).

Upstream runs it on Windows with CUDA and a ComfyUI Ming node. Here the same tool runs unchanged, with four parts
handed to what this toolkit already has on the Mac:
  - voice/background split: the separator component's audio-separator and BS-RoFormer model;
  - the character's voice speaking the right character: `media_kit.py ming` (Ming 3.0 on mlx), four takes, the one
    whose transcript matches best is kept (upstream's make_ming.py needs its ComfyUI node);
  - whole-line voice conversion: upstream's cosy_vc.py with the breezyvoice component's weights, on the CPU;
  - the transcripts (the report, and picking Ming's takes): WhisperX through video-processing-automation's
    whisperx_client.py, or faster-whisper large-v3-turbo with the reason printed when WhisperX cannot run (upstream asks
    for faster-whisper large-v3 on CUDA).
Character timing uses upstream's pron_check.py (torchaudio MMS_FA forced alignment: the model, about 1.2 GB, downloads on
first use and is CC-BY-NC, so it is for non-commercial work).

  python3 vc_swap_mac.py job.json          # job.json exactly as in upstream's vc_swap.py docstring

It re-runs itself with the vcswap venv's Python.
"""
from __future__ import annotations

import difflib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TURBO = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"


def default_home() -> Path:
    if os.environ.get("MEDIA_KIT_HOME"):
        return Path(os.environ["MEDIA_KIT_HOME"]).expanduser()
    base = Path(os.environ.get("AGENT_DATA_HOME", Path.home() / ".local" / "share" / "agent-tools"))
    return base / "media-asset-kit"


# cosy_vc.py runs in the breezyvoice venv with BreezyVoice/winstub first on PYTHONPATH, so a sitecustomize.py there
# patches that one process: torchaudio 2.9+ dropped set_audio_backend (cosyvoice's data pipeline still calls it) and
# reads/writes files only through torchcodec, which the breezyvoice venv does not have.
SITECUSTOMIZE = '''# written by media-asset-kit vc_swap_mac.py (only on cosy_vc.py's PYTHONPATH)
try:
    import torchaudio
except Exception:
    torchaudio = None
if torchaudio is not None:
    import importlib.util
    if not hasattr(torchaudio, "set_audio_backend"):
        torchaudio.set_audio_backend = lambda *a, **k: None
    if importlib.util.find_spec("torchcodec") is None:
        import numpy as np
        import soundfile as sf
        import torch

        def _load(path, *a, **k):
            data, sr = sf.read(str(path), dtype="float32", always_2d=True)
            return torch.from_numpy(np.ascontiguousarray(data.T)), sr

        def _save(path, src, sample_rate, *a, **k):
            x = src.detach().cpu().float().numpy()
            sf.write(str(path), x.T if x.ndim == 2 else x, int(sample_rate))
        torchaudio.load, torchaudio.save = _load, _save
'''


def ai_root(home: Path) -> Path:
    """A small folder shaped like upstream's C:\\AI, made of links to this toolkit's components."""
    root = home / "vcswap" / "airoot"
    bv, sep = home / "breezyvoice", home / "separator"
    stub = root / "BreezyVoice" / "winstub"
    if stub.is_symlink():
        stub.unlink()
    stub.mkdir(parents=True, exist_ok=True)
    (stub / "sitecustomize.py").write_text(SITECUSTOMIZE, encoding="utf-8")
    links = {root / "BreezyVoice" / "code": bv / "code", root / "BreezyVoice" / "model": bv / "model",
             root / "BreezyVoice" / "venv": bv / "venv", stub / "tn": bv / "textstub" / "tn",
             root / "Voice" / "models" / "separator": sep / "models"}
    for link, target in links.items():
        if not target.exists():
            raise SystemExit(f"STOP：缺 {target}；先裝 breezyvoice 與 separator（media_kit.py install breezyvoice separator）。")
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink() and Path(os.readlink(link)) != target:
            link.unlink()
        if not link.exists():
            link.symlink_to(target)
    return root


def whisperx_client():
    """video-processing-automation's WhisperX stand-in, or None when that skill is not installed next to this one."""
    folder = HERE.parents[1] / "video-processing-automation" / "scripts"
    if not (folder / "whisperx_client.py").is_file():
        return None
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
    import whisperx_client as client
    return client


def hanzi(s: str) -> str:
    return "".join(c for c in s if "\u4e00" <= c <= "\u9fff" or c.isdigit())


def main() -> int:
    home = default_home()
    venv_py = home / "vcswap" / "venv" / "bin" / "python"
    tools = home / "h3" / "upstream" / "tools"
    if not venv_py.exists() or not (tools / "vc_swap.py").exists():
        print("vcswap 還沒裝：media_kit.py install vcswap（要先有 h3local 的上游工具、breezyvoice、separator、ming）。")
        return 1
    if Path(sys.executable).resolve() != venv_py.resolve():
        return subprocess.call([str(venv_py), "-I", str(Path(__file__).resolve()), *sys.argv[1:]])
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0

    root = ai_root(home)
    os.environ.update({"AI_ROOT": str(root), "PY_BREEZYVOICE": str(home / "breezyvoice" / "venv" / "bin" / "python"),
                       "AUDIO_SEPARATOR": str(home / "separator" / "venv" / "bin" / "audio-separator"),
                       "PYTHONUTF8": "1"})
    sys.path.insert(0, str(tools))
    import faster_whisper
    import opencc
    import soundfile as sf
    import vc_swap as vc

    real_whisper = faster_whisper.WhisperModel

    class LocalWhisper(real_whisper):   # upstream asks for large-v3 on CUDA
        def __init__(self, *_a, **_k):
            super().__init__(TURBO, device="cpu", compute_type="int8")

        def transcribe(self, audio, *a, **k):
            # current PyAV dropped an argument faster-whisper's own file decoder passes, so read the wav here
            if isinstance(audio, (str, Path)):
                import librosa
                audio, _sr = librosa.load(str(audio), sr=16000, mono=True)
            return super().transcribe(audio, *a, **k)

    def Whisper(*_a, **_k):
        client = whisperx_client()
        if client is None:
            print("[asr] fallback=faster-whisper reason=whisperx_client.py-missing", file=sys.stderr, flush=True)
            return LocalWhisper()
        return client.WhisperXFirst(LocalWhisper)
    faster_whisper.WhisperModel = Whisper
    to_simplified = opencc.OpenCC("t2s")
    asr = None

    def ming(work, items, ref, ref_text):
        nonlocal asr
        asr = asr or Whisper()
        out = work / "ming"
        (out / "cand").mkdir(parents=True, exist_ok=True)
        got = {}
        for name, text in items:
            want = to_simplified.convert(hanzi(text))
            if want and want == to_simplified.convert(hanzi(ref_text))[-len(want):]:
                print(f"[ming] 注意：要念的「{text}」跟參考音逐字稿的結尾一樣，Ming 會以為念完了、立刻收尾"
                      "（2026-11-26 實測）；換一段別句話的參考音，或在 swaps 裡用 tts 寫另一句含這個字的話。", flush=True)
            best = (-1.0, None)
            for k in range(1, 9):   # four takes, then four more if none is right (upstream: seeds 4 + extra_seeds 4)
                if k == 5 and best[0] >= 0.9:
                    break
                cand = out / "cand" / f"{name}_s{k}.wav"
                if not cand.exists():
                    subprocess.run([sys.executable, str(HERE / "media_kit.py"), "ming", "--text", text, "--ref-audio",
                                    str(ref), "--ref-text", ref_text, "--out", str(cand)], check=True)
                sec = sf.info(str(cand)).duration
                if sec < 0.12 * max(1, len(want)):   # an empty or cut-off take: skip it without asking Whisper
                    print(f"[ming] {name} take {k}: 只有 {sec:.1f} 秒，跳過", flush=True)
                    continue
                segs, _ = asr.transcribe(str(cand), language="zh", initial_prompt="以下是台灣國語的對話。")
                heard = to_simplified.convert(hanzi("".join(s.text for s in segs)))
                score = difflib.SequenceMatcher(None, want, heard).ratio()
                print(f"[ming] {name} take {k}: 「{heard}」 {score:.2f}", flush=True)
                if score > best[0]:
                    best = (score, cand)
                if score == 1.0:
                    break
            if best[1] is None:
                raise SystemExit(f"[ming] {name}：8 次都沒念出來；換參考音或改 tts 的寫法再跑。")
            shutil.copyfile(best[1], out / f"{name}.wav")
            got[name] = out / f"{name}.wav"
        return got

    vc.ming = ming
    sys.argv = [str(tools / "vc_swap.py"), sys.argv[1]]
    vc.main()
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VC_SWAP_MAC_PY_77FA0585C2

# media-asset-kit/scripts/vocal_bed.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vocal_bed.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vocal_bed.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VOCAL_BED_PY_4B1369193D'
#!/usr/bin/env python3
"""Build a dialogue-free background bed from BS-RoFormer stems (media_kit.py stems).

The whole clip uses one instrumental stem. Voices to keep are layered back from the
vocal stem inside --keep windows. Broadcast mixes lower the music while someone speaks;
once the voice is removed that shows up as a background that rises and falls, so each
speech span is lifted back to the level of the pauses around it (--unduck 0..1).

Usage (needs numpy; use the shared python-tools runtime):
  python-tools-python vocal_bed.py --stems STEMS_DIR --out bed.wav \
      [--keep 43.45-58.55 ...] [--unduck 1.0] [--source original.m4a] [--length 149]
Prints and writes a JSON report (<out>.json): speech spans lifted, ducking before/after,
stem alignment against --source, and peak level.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


def run(cmd, data=None):
    r = subprocess.run([str(c) for c in cmd], input=data, capture_output=True)
    if r.returncode != 0:
        sys.exit(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr.decode(errors='replace')[-1500:]}")
    return r.stdout


def decode(path, rate, channels=2, soxr=False):
    af = ["-af", "aresample=resampler=soxr:precision=28"] if soxr else []
    raw = run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0", *af,
               "-ar", rate, "-ac", channels, "-f", "f32le", "-"])
    x = np.frombuffer(raw, dtype="<f4")
    return x.reshape(-1, channels) if channels > 1 else x


def fit(x, n):
    if len(x) >= n:
        return x[:n].copy()
    return np.pad(x, [(0, n - len(x))] + [(0, 0)] * (x.ndim - 1))


def window_gate(n, rate, start, stop, fade):
    t = np.arange(n, dtype=np.float64) / rate
    edge = np.minimum((t - start) / fade, (stop - t) / fade)
    return ((1 - np.cos(np.pi * np.clip(edge, 0, 1))) * 0.5).astype(np.float32)[:, None]


def frame_db(x, hop):
    mono = x.mean(axis=1) if x.ndim > 1 else x
    k = len(mono) // hop
    seg = mono[:k * hop].reshape(k, hop).astype(np.float64)
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2, axis=1)) + 1e-9)


def speech_mask(ev, thresh_db, hop_s, bridge_s=0.3, min_s=0.2):
    """Speech frames from the vocal stem: bridge short pauses, drop blips."""
    speech = ev > thresh_db
    n, runs, i = len(speech), [], 0
    while i < n:
        j = i
        while j < n and speech[j] == speech[i]:
            j += 1
        runs.append((bool(speech[i]), i, j))
        i = j
    for k, (on, a, b) in enumerate(runs):
        if not on and 0 < k < len(runs) - 1 and (b - a) * hop_s <= bridge_s:
            speech[a:b] = True
    segs, i = [], 0
    while i < n:
        if speech[i]:
            j = i
            while j < n and speech[j]:
                j += 1
            if (j - i) * hop_s >= min_s:
                segs.append((i, j))
            i = j
        else:
            i += 1
    return speech, segs


def ducking(level, speech, excluded, ref_frames):
    """Median level of speech frames relative to nearby pause frames (dB); negative = ducked."""
    diffs = []
    for i in np.where(speech & ~excluded)[0]:
        lo, hi = max(0, i - ref_frames), min(len(level), i + ref_frames + 1)
        nb = np.arange(lo, hi)
        nb = nb[~speech[nb] & ~excluded[nb]]
        if len(nb) >= 8:
            diffs.append(level[i] - np.median(level[nb]))
    return round(float(np.median(diffs)), 2) if diffs else None


def unduck_gain(inst, ev, speech, segs, n, rate, amount, hop_s, ref_s, max_db, attack_s, release_s):
    ei = frame_db(inst, round(hop_s * rate))
    quiet = ~speech
    r = round(ref_s / hop_s)
    gain_db = np.zeros(n, dtype=np.float64)
    t = np.arange(n) / rate
    plan = []
    for a, b in segs:
        nb = np.r_[np.arange(max(0, a - r), a), np.arange(b, min(len(speech), b + r))]
        nb = nb[quiet[nb]]
        if len(nb) < 5:
            plan.append({"start": round(a * hop_s, 2), "end": round(b * hop_s, 2), "gain_db": 0.0,
                         "note": "no pause nearby to measure against; left as is"})
            continue
        g = float(np.clip(np.median(ei[nb]) - np.median(ei[a:b]), 0, max_db)) * amount
        if g < 0.5:
            continue
        s0, s1 = a * hop_s, b * hop_s
        ramp = np.minimum((t - (s0 - attack_s)) / attack_s, (s1 + release_s - t) / release_s).clip(0, 1)
        gain_db = np.maximum(gain_db, g * (0.5 - 0.5 * np.cos(np.pi * ramp)))
        plan.append({"start": round(s0, 2), "end": round(s1, 2), "gain_db": round(g, 2)})
    return (10 ** (gain_db / 20)).astype(np.float32)[:, None], plan


def parse_window(text):
    a, b = (float(v) for v in text.split("-", 1))
    if b <= a:
        raise argparse.ArgumentTypeError(f"window end must be after start: {text}")
    return a, b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stems", type=Path, help="folder with *(Instrumental)*.wav and *(Vocals)*.wav")
    ap.add_argument("--instrumental", type=Path)
    ap.add_argument("--vocals", type=Path)
    ap.add_argument("--out", required=True, type=Path, help="bed WAV (32-bit float)")
    ap.add_argument("--keep", action="append", type=parse_window, default=[],
                    help="seconds START-END of voices to keep from the vocal stem; repeatable")
    ap.add_argument("--fade", type=float, default=0.11, help="keep-window fade in seconds")
    ap.add_argument("--unduck", type=float, default=1.0, help="0 = leave ducking, 1 = lift to pause level")
    ap.add_argument("--source", type=Path, help="original audio, to confirm the stems add back up to it")
    ap.add_argument("--rate", type=int, default=48000)
    ap.add_argument("--length", type=float, help="output seconds (default: instrumental length)")
    ap.add_argument("--speech-db", type=float, default=-42.0, help="vocal-stem level counted as speech")
    ap.add_argument("--max-db", type=float, default=12.0, help="largest lift for one speech span")
    args = ap.parse_args()

    if args.stems:
        inst_path = args.instrumental or next(args.stems.glob("*(Instrumental)*.wav"), None)
        voc_path = args.vocals or next(args.stems.glob("*(Vocals)*.wav"), None)
    else:
        inst_path, voc_path = args.instrumental, args.vocals
    if not (inst_path and voc_path and Path(inst_path).is_file() and Path(voc_path).is_file()):
        sys.exit("need both stems: --stems DIR, or --instrumental and --vocals")
    if not 0 <= args.unduck <= 1:
        sys.exit("--unduck must be between 0 and 1")

    rate, hop_s = args.rate, 0.1
    inst = decode(inst_path, rate, soxr=True)
    vocals = decode(voc_path, rate, soxr=True)
    n = round(args.length * rate) if args.length else len(inst)
    inst, vocals = fit(inst, n), fit(vocals, n)
    report = {"instrumental": str(inst_path), "vocals": str(voc_path), "keep": args.keep, "unduck": args.unduck}

    if args.source:
        src = fit(decode(args.source, rate), n)
        corr = float(np.corrcoef((inst + vocals).mean(axis=1), src.mean(axis=1))[0, 1])
        report["stem_sum_vs_source_corr"] = round(corr, 6)
        if corr < 0.99:
            sys.exit(f"stems do not add back up to the source (corr {corr:.4f}); check sample offset or length")

    ev = frame_db(vocals, round(hop_s * rate))
    speech, segs = speech_mask(ev, args.speech_db, hop_s)
    gain, plan = unduck_gain(inst, ev, speech, segs, n, rate, args.unduck, hop_s, ref_s=2.5,
                             max_db=args.max_db, attack_s=0.10, release_s=0.40)
    keep = np.zeros((n, 1), dtype=np.float32)
    for a, b in args.keep:
        keep = np.maximum(keep, window_gate(n, rate, a, b, args.fade))
    bed = inst * gain + vocals * keep

    frames = len(speech)
    tt = np.arange(frames) * hop_s
    excluded = np.zeros(frames, dtype=bool)
    for a, b in args.keep:
        excluded |= (tt >= a - 0.2) & (tt < b + 0.2)
    report["ducking_before_db"] = ducking(frame_db(inst, round(hop_s * rate)), speech, excluded, 30)
    report["ducking_after_db"] = ducking(frame_db(bed, round(hop_s * rate)), speech, excluded, 30)
    peak = float(np.abs(bed).max())
    report["peak_dbfs"] = round(20 * np.log10(max(peak, 1e-9)), 2)
    report["lifted_spans"] = plan
    if not np.isfinite(bed).all() or peak >= 0.99:
        sys.exit(f"bed peak too high or invalid ({peak}); lower --unduck or --max-db")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", rate, "-ac", 2, "-i", "-",
         "-c:a", "pcm_f32le", args.out], data=bed.astype("<f4", copy=False).tobytes())
    rep = args.out.with_suffix(args.out.suffix + ".json")
    rep.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lifted = [p for p in plan if p["gain_db"] > 0]
    print(f"bed: {args.out}  ({n / rate:.2f}s, peak {report['peak_dbfs']} dBFS)")
    print(f"speech vs pauses: {report['ducking_before_db']} dB -> {report['ducking_after_db']} dB; "
          f"{len(lifted)} spans lifted, max +{max([p['gain_db'] for p in lifted], default=0):.1f} dB")
    print(f"report: {rep}")


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VOCAL_BED_PY_4B1369193D

# media-asset-kit/scripts/vt_upscale.swift
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vt_upscale.swift")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/vt_upscale.swift" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VT_UPSCALE_SWIFT_6FDD48F1C9'
// vt_upscale: upscale a video with Apple's built-in VideoToolbox super-resolution scaler
// (VTSuperResolutionScalerConfiguration, macOS 26+), part of the media-asset-kit skill (`media_kit.py upscale
// --shot near`). It is the standard scaler, not the low-latency one: it looks at the previous frame and its own
// previous output, so the picture stays steady; on an M5 Pro it offers only 4x (the low-latency scaler offers
// 1.5x/2x but only for inputs up to about 960x544, too small for H3's 1344x768).
//
//   xcrun swiftc -O -parse-as-library vt_upscale.swift -o vt_upscale     (media_kit.py install upscale does this)
//   ./vt_upscale in.mp4 out.mov [scale]      # video track only, HEVC; media_kit.py scales it and adds the audio
//
// The first run may ask the system to download Apple's scaler model; progress is printed.
import AVFoundation
import CoreMedia
import CoreVideo
import Foundation
import VideoToolbox

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data("STOP: \(message)\n".utf8))
    exit(1)
}

@main
struct VTUpscale {
    static func main() async {
        let args = CommandLine.arguments
        guard args.count >= 3 else { fail("usage: vt_upscale in.mp4 out.mov [scale]") }
        let input = URL(fileURLWithPath: args[1]), output = URL(fileURLWithPath: args[2])
        let scale = args.count > 3 ? Int(args[3]) ?? 4 : 4

        guard VTSuperResolutionScalerConfiguration.isSupported else { fail("super resolution is not supported on this Mac") }
        let asset = AVURLAsset(url: input)
        guard let track = try? await asset.loadTracks(withMediaType: .video).first else { fail("no video track") }
        let size = (try? await track.load(.naturalSize)) ?? .zero
        let fps = (try? await track.load(.nominalFrameRate)) ?? 30
        let width = Int(size.width), height = Int(size.height)
        print("input \(width)x\(height) @ \(fps) fps; supported scale factors: \(VTSuperResolutionScalerConfiguration.supportedScaleFactors)")

        guard let config = VTSuperResolutionScalerConfiguration(
            frameWidth: width, frameHeight: height, scaleFactor: scale, inputType: .video,
            usePrecomputedFlow: false, qualityPrioritization: .normal,
            revision: VTSuperResolutionScalerConfiguration.defaultRevision)
        else { fail("this size or scale factor is not supported") }

        if config.configurationModelStatus != .ready {
            print("downloading Apple's scaler model…")
            let done: Error? = await withCheckedContinuation { cont in
                config.downloadConfigurationModel { error in cont.resume(returning: error) }
            }
            if let done { fail("model download failed: \(done)") }
        }
        print("model ready (\(config.configurationModelPercentageAvailable)%)")

        let processor = VTFrameProcessor()
        do { try processor.startSession(configuration: config) } catch { fail("start session: \(error)") }
        defer { processor.endSession() }

        // Reader: decode into the pixel format the scaler asks for.
        guard let reader = try? AVAssetReader(asset: asset) else { fail("cannot read input") }
        let readerOut = AVAssetReaderTrackOutput(track: track, outputSettings: config.sourcePixelBufferAttributes)
        readerOut.alwaysCopiesSampleData = false
        reader.add(readerOut)

        // Writer: HEVC at the upscaled size.
        let outW = width * scale, outH = height * scale
        try? FileManager.default.removeItem(at: output)
        guard let writer = try? AVAssetWriter(outputURL: output, fileType: .mov) else { fail("cannot write output") }
        let writerIn = AVAssetWriterInput(mediaType: .video, outputSettings: [
            AVVideoCodecKey: AVVideoCodecType.hevc, AVVideoWidthKey: outW, AVVideoHeightKey: outH,
            AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: outW * outH * 8]])
        writerIn.expectsMediaDataInRealTime = false
        let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: writerIn,
                                                           sourcePixelBufferAttributes: config.destinationPixelBufferAttributes)
        writer.add(writerIn)
        guard reader.startReading(), writer.startWriting() else { fail("start: \(String(describing: reader.error ?? writer.error))") }
        writer.startSession(atSourceTime: .zero)

        var previousSource: VTFrameProcessorFrame? = nil
        var previousOutput: VTFrameProcessorFrame? = nil
        var count = 0
        let started = Date()
        while let sample = readerOut.copyNextSampleBuffer() {
            guard let srcBuf = CMSampleBufferGetImageBuffer(sample) else { continue }
            let pts = CMSampleBufferGetPresentationTimeStamp(sample)
            guard let pool = adaptor.pixelBufferPool else { fail("no output buffer pool") }
            var dstBuf: CVPixelBuffer?
            CVPixelBufferPoolCreatePixelBuffer(nil, pool, &dstBuf)
            guard let dstBuf,
                  let src = VTFrameProcessorFrame(buffer: srcBuf, presentationTimeStamp: pts),
                  let dst = VTFrameProcessorFrame(buffer: dstBuf, presentationTimeStamp: pts),
                  let params = VTSuperResolutionScalerParameters(
                      sourceFrame: src, previousFrame: previousSource, previousOutputFrame: previousOutput,
                      opticalFlow: nil, submissionMode: .sequential, destinationFrame: dst)
            else { fail("cannot build frame \(count)") }
            do { _ = try await processor.process(parameters: params) } catch { fail("frame \(count): \(error)") }
            while !writerIn.isReadyForMoreMediaData { try? await Task.sleep(nanoseconds: 2_000_000) }
            adaptor.append(dstBuf, withPresentationTime: pts)
            previousSource = src
            previousOutput = dst
            count += 1
        }
        writerIn.markAsFinished()
        await writer.finishWriting()
        let took = Date().timeIntervalSince(started)
        print("[ok] \(count) frames -> \(outW)x\(outH) \(output.path) in \(String(format: "%.1f", took))s")
    }
}
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_VT_UPSCALE_SWIFT_6FDD48F1C9

# media-asset-kit/scripts/film_mac_site/sitecustomize.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_site/sitecustomize.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_site/sitecustomize.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_SITE_SITECUSTOMIZE_PY_BC5C46E91A'
"""Start-up patches for the Python processes that media-asset-kit's film_mac.py starts for upstream's make_film.py.

film_mac.py puts this folder on PYTHONPATH and sets MEDIA_KIT_FILM_MAC=1; Python then imports this file at start-up
in every interpreter make_film.py launches (the H3 venv, the faster-whisper venv, the BreezyVoice venv). Without the
flag it does nothing. Upstream's code stays unchanged; only what it calls is redirected on this Mac:
  - ComfyUI graphs: h3_upstream.install_hook() rewrites every graph posted to /prompt to the GGUF loaders and drops the
    NVIDIA-only attention nodes; 127.0.0.1:8188 goes to this Mac's 8189.
  - faster-whisper: upstream asks for large-v3 on CUDA from its own model folder. Here the checks that only read the
    text are heard by WhisperX (video-processing-automation's whisperx_client.py; user decision 2026-12-15), and by
    faster-whisper with the reason printed when WhisperX cannot run. stable-ts and the scripts in NEEDS_FASTER_WHISPER
    always get faster-whisper. Both are large-v3-turbo: WhisperX on Metal (2026-12-15: closer to faster-whisper's verdicts
    than its CPU mode and 7 times faster), faster-whisper on the CPU; FILM_MAC_WHISPER_DEVICE=cpu or mps sets both.
    FILM_MAC_ASR=faster-whisper turns WhisperX off. faster-whisper's audio files are decoded with ffmpeg (current PyAV
    no longer accepts an argument its own decoder passes).
  - torchaudio 2.9+: set_audio_backend comes back as a no-op, and load/save fall back to soundfile when torchcodec is
    missing (BreezyVoice's code still calls all three).
  - torch without CUDA: a tensor asked for on "cuda" by name goes to the CPU (poly_check.py --audio).
  - glob: Windows "\\" separators in a pattern become "/" (voice_diff.py's campplus.onnx search).
  - edge_tts: refused unless FILM_MAC_ALLOW_EDGE_TTS=1 (film_mac --allow-edge-tts, the user's consent this time).
  - ultralytics: a YOLO weights path written with "\\" becomes a real path (finger_sheet.py's pose model, which
    ultralytics then downloads by name on first use).
The module patches run right after the module is first imported, so interpreters that never import it pay nothing.
"""
import os
import sys

TURBO = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
# Upstream scripts that use something WhisperX does not give, or cut audio where it ends a word:
#   pron_guard.py      gates on Whisper's probability of a word (0.85); WhisperX only has alignment scores
#   make_narration.py  trims a take after the last word's end time, which WhisperX puts too early (it would have cut 9 of
#                      14 good takes, faster-whisper 3)
NEEDS_FASTER_WHISPER = {"pron_guard.py", "make_narration.py"}


def _decode16k(path):
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _whisperx_client():
    """video-processing-automation's stand-in, loaded by path so its folder never joins the tools' import path."""
    import importlib.util
    from pathlib import Path
    scripts = Path(os.environ.get("MEDIA_KIT_SCRIPTS") or Path(__file__).resolve().parents[1]).resolve()
    path = scripts.parents[1] / "video-processing-automation" / "scripts" / "whisperx_client.py"
    if not path.is_file():
        return None
    if "whisperx_client" not in sys.modules:
        spec = importlib.util.spec_from_file_location("whisperx_client", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules["whisperx_client"] = module
    return sys.modules["whisperx_client"]


def _wants_faster_whisper(frame) -> bool:
    """True when the code creating the model is stable-ts (it aligns with the model object) or a script listed above."""
    if os.environ.get("FILM_MAC_ASR") == "faster-whisper" or os.environ.get("FILM_MAC_WHISPER"):
        return True
    return (str(frame.f_globals.get("__name__", "")).startswith("stable_whisper")
            or os.path.basename(frame.f_code.co_filename) in NEEDS_FASTER_WHISPER)


def _patch_faster_whisper(module):
    real = module.WhisperModel
    if getattr(real, "_film_mac", False):
        return

    class WhisperModel(real):
        _film_mac = True

        def __new__(cls, *_a, **_k):
            if cls is not WhisperModel or _wants_faster_whisper(sys._getframe(1)):
                return super().__new__(cls)
            client = _whisperx_client()
            if client is None:
                print("[asr] fallback=faster-whisper reason=whisperx_client.py-missing", file=sys.stderr, flush=True)
                return super().__new__(cls)

            def local():
                model = real.__new__(WhisperModel)
                model.__init__()
                return model
            return client.WhisperXFirst(local, device=os.environ.get("FILM_MAC_WHISPER_DEVICE") or "auto")

        def __init__(self, *_a, **_k):
            name = os.environ.get("FILM_MAC_WHISPER", TURBO)
            if os.environ.get("FILM_MAC_WHISPER_DEVICE") == "mps":   # opt-in: ctranslate2's experimental Metal backend
                try:
                    super().__init__(name, device="mps", compute_type="float16")
                    return
                except Exception as err:   # an older ctranslate2 in this venv: stay on the CPU
                    print(f"[film_mac] faster-whisper MPS unavailable ({err}); using the CPU", file=sys.stderr)
            super().__init__(name, device="cpu", compute_type="int8")

        def transcribe(self, audio, *a, **k):
            if isinstance(audio, (str, os.PathLike)):
                audio = _decode16k(audio)
            return super().transcribe(audio, *a, **k)
    WhisperModel.__module__ = real.__module__   # stable-ts spots a faster-whisper model by its module name
    module.WhisperModel = WhisperModel


def _patch_torchaudio(module):
    import importlib.util
    if not hasattr(module, "set_audio_backend"):
        module.set_audio_backend = lambda *a, **k: None
    if importlib.util.find_spec("torchcodec") is None:
        import numpy as np
        import soundfile as sf
        import torch

        def load(path, *a, **k):
            data, sr = sf.read(str(path), dtype="float32", always_2d=True)
            return torch.from_numpy(np.ascontiguousarray(data.T)), sr

        def save(path, src, sample_rate, *a, **k):
            x = src.detach().cpu().float().numpy()
            sf.write(str(path), x.T if x.ndim == 2 else x, int(sample_rate))
        module.load, module.save = load, save


def _patch_torch(module):
    """A few upstream review tools build a tensor on "cuda" by name (poly_check.py --audio's forced alignment); with no
    CUDA here that tensor goes to the CPU, where the rest of the computation already is."""
    if module.cuda.is_available():
        return
    real = module.tensor

    def tensor(*a, **k):
        if str(k.get("device", "")).startswith("cuda"):
            k["device"] = "cpu"
        return real(*a, **k)
    module.tensor = tensor
    # .cuda() on a model or a tensor (poly_check.py --audio's MMS_FA) keeps it on the CPU instead of raising
    module.nn.Module.cuda = lambda self, *a, **k: self
    module.Tensor.cuda = lambda self, *a, **k: self


def _patch_glob():
    """Upstream's voice_diff.py globs with Windows separators (AI_ROOT + r"\\**\\campplus.onnx"); here "/" is the separator."""
    import glob
    if getattr(glob, "_film_mac", False):
        return
    real_glob, real_iglob = glob.glob, glob.iglob
    fix = lambda p: p.replace("\\", "/") if isinstance(p, str) and "\\" in p else p
    glob.glob = lambda pathname, *a, **k: real_glob(fix(pathname), *a, **k)
    glob.iglob = lambda pathname, *a, **k: real_iglob(fix(pathname), *a, **k)
    glob._film_mac = True


def _patch_ultralytics(module):
    """The battle's finger_sheet.py loads YOLO from AI_ROOT + r"\\tools\\models\\yolo\\yolo11x-pose.pt"; with "/" as the
    separator here that is one odd file name. The path is turned into a real one under AI_ROOT, where ultralytics
    downloads the official weights by name on first use (as upstream's battle_gfx.py does for YuNet)."""
    real = module.YOLO
    if getattr(real, "_film_mac", False):
        return

    class YOLO(real):
        _film_mac = True

        def __init__(self, model="yolo11n.pt", *a, **k):
            if isinstance(model, str) and "\\" in model:
                model = model.replace("\\", "/")
                os.makedirs(os.path.dirname(model) or ".", exist_ok=True)
            super().__init__(model, *a, **k)
    YOLO.__module__ = real.__module__
    module.YOLO = YOLO


def _block_edge_tts():
    """Without the user's consent this time (film_mac --allow-edge-tts sets FILM_MAC_ALLOW_EDGE_TTS=1), the edge_tts
    module cannot be imported: `python -m edge_tts` (breezyvoice_pick.py), `import edge_tts`, and an edge-tts console
    script running under this PYTHONPATH all stop before any text leaves the machine."""
    import importlib.abc

    class NoEdgeTts(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name == "edge_tts" or name.startswith("edge_tts."):
                raise ImportError("STOP：film_mac 這次沒有 --allow-edge-tts（使用者當次同意），不把文字送到微軟 Edge-TTS。")
            return None
    sys.meta_path.insert(0, NoEdgeTts())


def _after_import(hooks):
    import importlib.abc
    import importlib.util

    class AfterImport(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            fn = hooks.pop(name, None)
            if fn is None:
                return None
            spec = importlib.util.find_spec(name)
            if spec is None or spec.loader is None or not hasattr(spec.loader, "exec_module"):
                return spec
            exec_module = spec.loader.exec_module

            def run(module, _exec=exec_module, _fn=fn, _name=name):
                _exec(module)
                try:
                    _fn(module)
                except Exception as err:   # never break the tool over a patch
                    print(f"[film_mac] {_name} patch failed: {err}", file=sys.stderr)
            spec.loader.exec_module = run
            return spec
    sys.meta_path.insert(0, AfterImport())


if os.environ.get("MEDIA_KIT_FILM_MAC") == "1":
    _scripts = os.environ.get("MEDIA_KIT_SCRIPTS")
    if _scripts:
        try:
            sys.path.insert(0, _scripts)
            import h3_upstream
            h3_upstream.install_hook()
        except Exception as _err:
            print(f"[film_mac] ComfyUI hook not installed: {_err}", file=sys.stderr)
        finally:   # keep the toolkit's scripts off the tools' import path (h3_upstream adds its own folder too)
            _drop = {_scripts, os.path.realpath(_scripts)}
            sys.path[:] = [p for p in sys.path if p not in _drop and os.path.realpath(p or ".") not in _drop]
    _patch_glob()
    if os.environ.get("FILM_MAC_ALLOW_EDGE_TTS") != "1":
        _block_edge_tts()
    _after_import({"faster_whisper": _patch_faster_whisper, "torchaudio": _patch_torchaudio, "torch": _patch_torch,
                   "ultralytics": _patch_ultralytics})
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_SITE_SITECUSTOMIZE_PY_BC5C46E91A

# media-asset-kit/scripts/film_mac_tools/_film_mac_common.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/_film_mac_common.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/_film_mac_common.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_FILM_MAC_COMMON_PY_74445911ED'
"""Shared bits for the film_mac stand-ins of upstream tools (media-asset-kit). Standard library only."""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path


def home() -> Path:
    return Path(os.environ["MEDIA_KIT_HOME"])


def scripts() -> Path:
    return Path(os.environ["MEDIA_KIT_SCRIPTS"])


def venv_python(venv: Path) -> Path:
    return venv / "bin" / "python"


def free_comfy() -> None:
    """Ask this Mac's ComfyUI to drop its models before an MLX or vpipe job: unified memory is shared."""
    host = os.environ.get("COMFY_HOST", "http://127.0.0.1:8189")
    try:
        req = urllib.request.Request(host + "/free", data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=30)
        time.sleep(3)
    except Exception:
        pass


def film_json() -> dict:
    p = os.environ.get("FILM_MAC_FILM")
    try:
        return json.loads(Path(p).read_text(encoding="utf-8")) if p else {}
    except Exception:
        return {}


def say(msg: str) -> None:
    print(f"[film_mac] {msg}", flush=True)


for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_FILM_MAC_COMMON_PY_74445911ED

# media-asset-kit/scripts/film_mac_tools/ace_song.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/ace_song.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/ace_song.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_ACE_SONG_PY_5A7CC25D8A'
"""film_mac stand-in for upstream tools/ace_song.py: ACE-Step 1.5 XL songs from this Mac (media_kit.py song --engine acestep).

Same command line as upstream (<name> <who> --style --lyrics --out [--model xl_sft|xl_turbo] [--seeds 1,2,3,4] [--secs 90]
[--bpm 144] [--key "D minor"] [--lang zh]) and the same output, <out>/<who>_s<seed>.flac plus <out>/config.json, which
upstream's pick_song.py then ranks (a rap battle's Plan C: generate, pick_song.py, copy the pick to song/<A|B>.mp3,
run `songs`). This Mac has only the XL turbo checkpoint (8 steps): asking for xl_sft says so and uses turbo. Upstream
gives BPM and key as parameters, never in the tags, so a "144 BPM" left in a YuE style file is taken out of the tags
and used as --bpm when none was given. --cfg and --shift belong to upstream's ComfyUI graph and are ignored.
ACE-Step is MIT: commercial use is fine.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import free_comfy, say, scripts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("name"); ap.add_argument("who")
ap.add_argument("--style", required=True); ap.add_argument("--lyrics", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--model", default="xl_sft"); ap.add_argument("--seeds", default="1,2,3,4")
ap.add_argument("--secs", type=float, default=90); ap.add_argument("--bpm", type=int)
ap.add_argument("--key", default="D minor"); ap.add_argument("--lang", default="zh"); ap.add_argument("--cfg", type=float)
ap.add_argument("--shift", type=float, default=3.0)
a = ap.parse_args()

seeds = [int(s) for s in a.seeds.replace(" ", "").split(",") if s]
out = Path(a.out).resolve()
out.mkdir(parents=True, exist_ok=True)
tags = Path(a.style).read_text(encoding="utf-8").strip() if Path(a.style).is_file() else a.style.strip()
m = re.search(r",?\s*(\d{2,3})\s*BPM\b", tags, re.I)
bpm = a.bpm or (int(m.group(1)) if m else 144)
if m:
    tags = (tags[:m.start()] + tags[m.end():]).strip(" ,")
    say(f"風格標籤裡的「{m.group(1)} BPM」拿掉，改用 --bpm {bpm}（上游 ACE-Step 的寫法）")
style = out / "ace_style.txt"
style.write_text(tags + "\n", encoding="utf-8")
if a.model != "xl_turbo":
    say(f"這台只有 ACE-Step XL turbo（8 步）；上游要的 {a.model} 改用 turbo")
(out / "config.json").write_text(json.dumps({**vars(a), "bpm": bpm, "model_used": "acestep-v15-xl-turbo (Apple Silicon, MLX)",
                                              "style_used": str(style)}, ensure_ascii=False, indent=1), encoding="utf-8")
todo = [s for s in seeds if not (out / f"{a.who}_s{s}.flac").exists()]
free_comfy()
say(f"ACE-Step：{a.who} 共 {len(seeds)} 版，要做 {len(todo)} 版（{a.secs:g} 秒、{bpm} BPM、{a.key}）")
kit = str(scripts() / "media_kit.py")
try:
    for s in todo:   # one call per seed (any seed list upstream gives works); the server stays up between them
        code = subprocess.call([sys.executable, kit, "song", "--engine", "acestep", "--lyrics", a.lyrics, "--style", str(style),
                                "--secs", str(min(600, max(10, a.secs))), "--bpm", str(bpm), "--key", a.key,
                                "--language", a.lang, "--out", str(out), "--name", a.who, "--seed", str(s), "--seeds", "1",
                                "--keep-server"])
        wav = out / f"{a.who}_s{s}.wav"
        if code or not wav.exists():
            sys.exit(f"STOP：ACE-Step seed {s} 失敗（media_kit.py song exit {code}）")
        flac = out / f"{a.who}_s{s}.flac"   # pick_song.py only looks at *.flac
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(wav), "-c:a", "flac", str(flac)], check=True)
        wav.unlink()
finally:
    subprocess.call([sys.executable, kit, "song-server", "stop"])
say(f"ACE-Step：{a.who} 完成，接著照上游跑 pick_song.py {out} <歌詞> --bpm {bpm}")
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_ACE_SONG_PY_5A7CC25D8A

# media-asset-kit/scripts/film_mac_tools/breeze_batch.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/breeze_batch.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/breeze_batch.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_BREEZE_BATCH_PY_F0E5559F1D'
"""film_mac stand-in for upstream tools/breeze_batch.py: the same jobs.json, spoken by this Mac's Breeze TTS 2.

Upstream loads Breeze TTS 2 with CUDA; media-asset-kit's breeze_tts.py runs the same model with mlx-audio and the
same settings (cfg 4 with a description, repetition penalty 1.1, one seed per job, existing outputs skipped).
  python breeze_batch.py jobs.json
"""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import free_comfy, home, say, scripts, venv_python  # noqa: E402

spec = Path(sys.argv[1]).resolve()
py = venv_python(home() / "mlx-audio" / "venv")
if not py.exists() or not (home() / "breeze-tts2" / "model").exists():
    sys.exit("STOP：這台還沒裝 Breeze TTS 2：media_kit.py install breezetts（先列下載量，同意後加 --yes）。")
free_comfy()
say(f"Breeze TTS 2（mlx-audio）：{spec.name}")
env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONUTF8": "1"}
sys.exit(subprocess.call([str(py), str(scripts() / "breeze_tts.py"), "--home", str(home() / "breeze-tts2"), "--jobs", str(spec)],
                         env=env))
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_BREEZE_BATCH_PY_F0E5559F1D

# media-asset-kit/scripts/film_mac_tools/gen_image.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/gen_image.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/gen_image.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_GEN_IMAGE_PY_7B2F050076'
"""film_mac stand-in for upstream tools/gen_image.py (ComfyUI Qwen-Image 2.1 / Qwen-Image-Edit, NVIDIA weights).

The route decided for this toolkit (2026-11-26) is Codex CLI, then Gemini (image-generator's codex_image.py), then
this Mac's Qwen (`media_kit.py image`, or `edit` when reference images are given). Only the engines the user agreed
to are used (decided 2026-11-27): FILM_MAC_ENGINES (set by film_mac.py --engines) lists them and defaults to codex
alone. When they all fail this prints why and an `ASK` line naming the next engine, and exits 3, which stops
upstream's run; nothing already drawn is lost, and the run continues after the user answers. "qwen" alone keeps
every image on this Mac. The prompt, size and references are upstream's; the result goes into --out as a PNG, which
is where upstream's templates pick it up. Codex and Gemini ignore the seed. Each image's engine is logged to
<film>/out/codex/gen_image.jsonl.

(make_film.py's characters, masters and first frames are drawn before it starts, by local-ai-short-film's
codex_frames.py; make_battle.py calls this for every image.)
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import free_comfy, say, scripts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--prompt"); ap.add_argument("--prompt-file")
ap.add_argument("--negative", default=""); ap.add_argument("--ref", action="append", default=[])
ap.add_argument("--model", default="qwen21"); ap.add_argument("--uncensored", action="store_true"); ap.add_argument("--turbo", action="store_true")
ap.add_argument("--width", type=int); ap.add_argument("--height", type=int); ap.add_argument("--resolution", type=int, default=1024)
ap.add_argument("--steps", type=int); ap.add_argument("--cfg", type=float); ap.add_argument("--sampler"); ap.add_argument("--scheduler")
ap.add_argument("--seed", type=int, default=0); ap.add_argument("--prefix", default="images/gen")
ap.add_argument("--unet"); ap.add_argument("--clip"); ap.add_argument("--vae"); ap.add_argument("--host")
ap.add_argument("--out"); ap.add_argument("--lora", action="append")
a = ap.parse_args()

prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else (a.prompt or "")
w, h = a.width or 1024, a.height or 1024
refs = [str(Path(r).resolve()) for r in a.ref]
out = Path(a.out or ".").resolve()
out.mkdir(parents=True, exist_ok=True)
dst = out / (re.sub(r"[^\w.-]+", "_", a.prefix.split("/")[-1]) + f"_{int(time.time())}.png")
engines = [e for e in os.environ.get("FILM_MAC_ENGINES", "codex").split(",") if e]
ROUTE = ("codex", "gemini", "qwen")
used = None
cloud_fail = ""
cloud = [e for e in engines if e in ("codex", "gemini")]
if cloud:
    tool = scripts().parents[1] / "image-generator" / "scripts" / "codex_image.py"
    shape = "landscape" if w > h * 1.1 else "portrait" if h > w * 1.1 else "square"
    # upstream writes <image1>, <image2>… for Qwen-Image-Edit: tell Codex/Gemini which attachment is which
    told = " ".join(f"<image{i}> is attached image {i}." for i in range(1, len(refs) + 1))
    cmd = [sys.executable, str(tool), "--prompt", (told + " " + prompt).strip(), "--out", str(dst), "--shape", shape, "--size", f"{w}x{h}",
           "--engines", ",".join(cloud)]
    for r in refs:
        cmd += ["--ref", r]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    line = next((l for l in done.stdout.splitlines() if l.startswith("RESULT ")), "")
    if "ok=yes" in line and dst.exists():
        used = re.search(r"engine=(\w+)", line).group(1)
    else:   # say why, or a slow local fallback looks like a hang: an expired Codex login, a used-up Gemini quota...
        cloud_fail = " ／ ".join(l.strip() for l in (done.stdout + done.stderr).splitlines()
                                if "沒有生出圖" in l or "STOP" in l)[:600] or f"exit {done.returncode}"
        if "qwen" in engines:
            say(f"{a.prefix}：雲端生圖沒成功，改本機（使用者已同意；{cloud_fail}）")
        else:   # moving down the route is the user's call: stop here and say what to ask
            last = max(ROUTE.index(e) for e in cloud)
            nxt = ROUTE[last + 1]
            allow = ",".join(engines + [nxt])
            print(f"ASK：{a.prefix} 的 {'、'.join(cloud)} 沒畫出來（{cloud_fail}）。換到 {nxt} 之前要先問使用者："
                  f"等額度恢復再跑，或同意後 film_mac.py run 加 --engines {allow} 接著跑（已畫好的圖不會重畫"
                  f"{'；本機 Qwen 不能商用' if nxt == 'qwen' else '；提示詞與參考圖會送到 Google'}）。", flush=True)
            sys.exit(3)
if used is None and "qwen" in engines:
    free_comfy()
    if refs:
        cmd = [sys.executable, str(scripts() / "media_kit.py"), "edit", "--prompt", prompt, "--out", str(dst),
               "--width", str(w), "--height", str(h), "--seed", str(a.seed)] + sum((["--image", r] for r in refs), [])
    else:
        cmd = [sys.executable, str(scripts() / "media_kit.py"), "image", "--prompt", prompt, "--out", str(dst),
               "--width", str(w), "--height", str(h), "--seed", str(a.seed)]
    if subprocess.call(cmd) == 0 and dst.exists():
        used = "qwen-edit" if refs else "qwen-image"
if used is None:
    sys.exit(f"STOP：{dst.name} 三條路都沒畫出來（{','.join(engines)}）")
log = Path(os.environ.get("FILM_MAC_FILM", str(out))).parent / "out" / "codex" / "gen_image.jsonl"
log.parent.mkdir(parents=True, exist_ok=True)
with open(log, "a", encoding="utf-8") as f:
    f.write(json.dumps({"file": a.prefix, "engine": used, "refs": len(refs), "size": [w, h], **({"cloud_fail": cloud_fail} if cloud_fail else {})},
                       ensure_ascii=False) + "\n")
say(f"{a.prefix} → {used}")
print(dst, flush=True)
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_GEN_IMAGE_PY_7B2F050076

# media-asset-kit/scripts/film_mac_tools/gen_music3.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/gen_music3.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/gen_music3.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_GEN_MUSIC3_PY_E3C96D8229'
"""film_mac stand-in for upstream tools/gen_music3.py: one MiniMax Music 3 take, made by this Mac's mlx-audio build.

Same command line as upstream (caption and lyrics as text or files, --seconds, --seed, --steps, --out); the take is
written to --out as FLAC, which is what upstream's make_film.py music stage looks for. --prefix, --cfg and --tiled
belong to upstream's ComfyUI graph and are ignored here.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import free_comfy, home, say, scripts, venv_python  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--caption"); ap.add_argument("--caption-file")
ap.add_argument("--lyrics"); ap.add_argument("--lyrics-file")
ap.add_argument("--seconds", type=float, default=60.0); ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--steps", type=int, default=30); ap.add_argument("--cfg", type=float, default=1.7)
ap.add_argument("--tiled", action="store_true"); ap.add_argument("--prefix", default="audio/MM3/gen"); ap.add_argument("--out")
a = ap.parse_args()

caption = Path(a.caption_file).read_text(encoding="utf-8") if a.caption_file else (a.caption or "")
lyrics = Path(a.lyrics_file).read_text(encoding="utf-8") if a.lyrics_file else (a.lyrics or "[Instrumental]\n")
out = Path(a.out or ".").resolve()
out.mkdir(parents=True, exist_ok=True)
py = venv_python(home() / "mlx-audio" / "venv")
if not py.exists() or not (home() / "music3" / "model").exists():
    sys.exit("STOP：這台還沒裝 Music 3：media_kit.py install music3（先列下載量，同意後加 --yes）。")
lyr = out / "_lyrics.txt"
lyr.write_text(lyrics, encoding="utf-8")
name = f"film_{a.seed}"
free_comfy()
say(f"Music 3（mlx-audio）：seed {a.seed}，最長 {a.seconds:.0f} 秒")
cmd = [str(py), str(scripts() / "music3_song.py"), "--home", str(home() / "music3"), "--caption", caption, "--lyrics-file", str(lyr),
       "--secs", str(a.seconds), "--seeds", str(a.seed), "--steps", str(a.steps), "--out-dir", str(out), "--name", name]
done = subprocess.run(cmd, env={**os.environ, "PYTHONUTF8": "1", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"},
                      capture_output=True, text=True, encoding="utf-8", errors="replace")
takes = [json.loads(line[5:]) for line in done.stdout.splitlines() if line.startswith("TAKE ")]
ok = [t for t in takes if t.get("ok")]
if not ok:
    sys.exit("STOP：Music 3 沒做出來：\n" + (done.stdout + done.stderr)[-2000:])
wav = Path(ok[0]["file"])
flac = out / f"{name}.flac"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(wav), str(flac)], check=True)
wav.unlink()
lyr.unlink()
print(flac, flush=True)
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_GEN_MUSIC3_PY_E3C96D8229

# media-asset-kit/scripts/film_mac_tools/h3_shot.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/h3_shot.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/h3_shot.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_H3_SHOT_PY_5781749D13'
"""film_mac wrapper of upstream tools/h3_shot.py.

Run as a script with FILM_MAC_H3_SIZE=WxH set (film_mac.py run --h3-size 672x384), it sets the spec's size before
upstream's own h3_shot.py renders it, for quick previews; without it upstream's 1344x768 stays. Either way it keeps
h3_shot's WARN / ERROR lines in <--out>/h3_lint.txt, because the templates do not show h3_shot's output. Imported as a module
(make_whitemodel.py, h3_edit.py and others `import h3_shot`), it is simply upstream's module.
"""
import importlib.util
import json
import os
import runpy
import sys
from pathlib import Path

REAL = Path(os.environ.get("FILM_MAC_UPSTREAM_TOOLS", "")) / "h3_shot.py"

if __name__ == "__main__":
    size = os.environ.get("FILM_MAC_H3_SIZE")
    if size and len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
        w, h = (int(v) for v in size.lower().split("x"))
        spec_path = Path(sys.argv[1])
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if spec.get("size") != [w, h]:
            spec["size"] = [w, h]
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"[film_mac] H3 試拍尺寸 {w}×{h}（{spec_path.parent.name}）", flush=True)
    sys.path.insert(0, str(REAL.parent))
    sys.argv[0] = str(REAL)
    # make_film.py / make_battle.py keep h3_shot's output to themselves; its WARN / ERROR lines (action under 50 words,
    # a talking shot without beats, over 12 s, last frame = first frame) are saved to <out>/h3_lint.txt for the self-review
    out_dir = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv[:-1] else None
    kept: list[str] = []

    class _Tee:
        def __init__(self, stream):
            self.stream, self.buf = stream, ""

        def write(self, s):
            self.buf += s
            while "\n" in self.buf:
                line, self.buf = self.buf.split("\n", 1)
                if line.startswith(("WARN", "ERROR")):
                    kept.append(line)
            return self.stream.write(s)

        def __getattr__(self, name):
            return getattr(self.stream, name)

    sys.stdout = _Tee(sys.stdout)
    try:
        runpy.run_path(str(REAL), run_name="__main__")
    finally:
        sys.stdout = sys.stdout.stream
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "h3_lint.txt").write_text("".join(f"{l}\n" for l in kept), encoding="utf-8")
else:
    _spec = importlib.util.spec_from_file_location(__name__, REAL)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[__name__] = _mod
    _spec.loader.exec_module(_mod)
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_H3_SHOT_PY_5781749D13

# media-asset-kit/scripts/film_mac_tools/make_ming.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/make_ming.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/make_ming.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_MAKE_MING_PY_AAC6CF8950'
"""film_mac stand-in for upstream tools/make_ming.py: upstream's own script, with only the ComfyUI part swapped.

Upstream draws each line with a Ming-3.0-TTS ComfyUI node (seeds 1..N, then N more ending in "……" for lines with no
good take) and picks with its own breeze_tailfilter.py, asr_pick.py and recheck(). Here the same module runs as it is;
gen_one() (one take) is `media_kit.py ming --seed` on this Mac's mlx build, and ensure_comfy() is not needed. The text
it is given is already converted by upstream (Simplified characters, bopomofo tags removed).
  python make_ming.py jobs.json        (jobs.json exactly as upstream)
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import home, say, scripts  # noqa: E402

UP = Path(os.environ["FILM_MAC_UPSTREAM_TOOLS"])
INPUT = Path(tempfile.mkdtemp(prefix="film_mac_ming_"))
os.environ["MING_COMFY_INPUT"] = str(INPUT)          # where upstream copies the reference voice before gen_one()
sys.path.insert(0, str(UP))
spec = importlib.util.spec_from_file_location("make_ming", UP / "make_ming.py")
m = importlib.util.module_from_spec(spec)
sys.modules["make_ming"] = m
spec.loader.exec_module(m)

if not (home() / "ming" / "model" / "model.safetensors").exists():
    sys.exit("STOP：這台還沒裝 Ming：media_kit.py install ming。")


def gen_one(text, ref_name, ref_text, seed, dst):
    code = subprocess.call([sys.executable, str(scripts() / "media_kit.py"), "ming", "--text", text, "--ref-audio", str(INPUT / ref_name),
                            "--ref-text", ref_text, "--seed", str(seed), "--out", str(dst)], stdout=subprocess.DEVNULL)
    if code or not Path(dst).exists():
        raise SystemExit(f"[ming] {Path(dst).stem} 失敗（media_kit.py ming exit {code}）")


m.ensure_comfy = lambda: None
m.gen_one = gen_one
say("DJ 口白：上游 make_ming.py，生成改用這台的 Ming（mlx）")
m.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_MAKE_MING_PY_AAC6CF8950

# media-asset-kit/scripts/film_mac_tools/resing_lines.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/resing_lines.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/resing_lines.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_RESING_LINES_PY_3C7F489E68'
"""film_mac stand-in for the battle template's resing_lines.py: check partial re-sing takes line by line.

Upstream's script compares Suno replace-section takes with the final song: inside the window every line is transcribed
twice without a prompt (the take's separated vocal and its mix), the characters heard in neither are listed, and the
timing difference before and after the window is measured. It is written for one battle: the song titles are fixed
(Bravo_Mozart / Bravo_Salieri), the original is always song/<A|B>.mp3 and a take is always out/suno/<title>_<tag>.mp3.
This keeps upstream's method and command line and only finds the files the way this toolkit names them:

  film_mac.py tool <battle folder> resing_lines.py <A|B> <window start> <window end> <take> [<take> ...]

  original  the song battle.json uses for that rapper (rappers.<A|B>.song)
  take      a file path, or a tag: the newest out/suno/*<tag>*.mp3 or out/kie/**/*+<tag>_v*.mp3 (kie_suno.py names its
            downloads <title>+<tag>_v<n>.mp3)
Output: out/song/resing/lines_<first take>.md, as upstream. Window times are song time (the final's seconds).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import opencc
from faster_whisper import WhisperModel
from pypinyin import lazy_pinyin

HERE = Path.cwd()
sys.path.insert(0, str(HERE))
import make_battle as mb  # noqa: E402  the template's own stem splitter

SR = 16000
CC = opencc.OpenCC("s2twp")
KEEP = re.compile(r"[^一-鿿0-9]")


def take_file(tag: str) -> Path:
    p = Path(tag).expanduser()
    if p.is_file():
        return p.resolve()
    found = sorted([*(HERE / "out" / "suno").glob(f"*{tag}*.mp3"), *(HERE / "out" / "kie").glob(f"**/*+{tag}_v*.mp3")],
                   key=lambda f: f.stat().st_mtime)
    if not found:
        sys.exit(f"STOP：找不到候選 {tag}（給檔案路徑，或 out/suno／out/kie 裡檔名含這個標籤的 mp3）")
    return found[-1]


def lag_ms(y, ref, a, b) -> float | None:
    """Timing difference of the take against the final over [a, b) seconds (positive: the take is later); None when
    less than a second of both files lies there (a window near the song's start or end)."""
    a, b = max(0.0, a), min(b, len(y) / SR, len(ref) / SR)
    if b - a < 1.0:
        return None
    i, j = int(a * SR), int(b * SR)
    c = np.correlate(y[i:j][::8], ref[i:j][::8], "full")
    return (int(np.argmax(c)) - (j - i) // 8 + 1) * 8 / SR * 1000


def cut(x, a: float, b: float):
    return x[max(0, int(a * SR)):max(0, int(b * SR))]


def missing(want: str, got: str) -> str:
    """Characters of `want` whose pinyin never lines up with `got` (longest common subsequence on pinyin)."""
    a, b = lazy_pinyin(want), lazy_pinyin(got)
    d = np.zeros((len(a) + 1, len(b) + 1), int)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            d[i + 1, j + 1] = d[i, j] + 1 if x == y else max(d[i, j + 1], d[i + 1, j])
    i, j, out = len(a), len(b), []
    while i and j:
        if a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif d[i - 1, j] >= d[i, j - 1]:
            i -= 1
            out.append(want[i])
        else:
            j -= 1
    out += list(want[:i])
    return "".join(reversed(out))


def main() -> int:
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    who, w0, w1, tags = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
    cfg = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))
    song = HERE / cfg["rappers"][who].get("song", f"song/{who}.mp3")
    rows = [r for r in json.loads((HERE / "out" / "song" / f"align_{who}.json").read_text(encoding="utf-8"))["rows"]
            if r["start"] >= w0 - 0.3 and r["end"] <= w1 + 0.3]
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")   # film_mac's start-up patch hands this to WhisperX

    def hear(x) -> str:
        seg, _ = model.transcribe(x, language="zh", vad_filter=False, condition_on_previous_text=False, temperature=0.0)
        return KEEP.sub("", CC.convert("".join(s.text for s in seg)))

    ref, _ = librosa.load(str(song), sr=SR, mono=True)
    work = HERE / "out" / "song" / "resing"
    work.mkdir(parents=True, exist_ok=True)
    out = [f"# {who} 窗 {w0}–{w1}（定稿 {song.name}）"]
    for tag in tags:
        take = take_file(tag)
        y, _ = librosa.load(str(take), sr=SR, mono=True)
        before, after = lag_ms(y, ref, w0 - 12, w0 - 2), lag_ms(y, ref, w1 + 2, w1 + 12)
        c0 = max(0.0, w0 - 2)   # where the separated clip starts in song time
        clip = work / f"{take.stem}_{w0:g}-{w1:g}_clip.wav"   # one cache per window: another window is another clip
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", f"{c0}", "-to", f"{w1 + 2}", "-i", str(take),
                        "-ar", "44100", str(clip)], check=True)
        voc, _inst = mb.sep_stems(clip, work / "sep")
        v, _ = librosa.load(str(voc), sr=SR, mono=True)
        ms = lambda d: "沒量（窗外不到 1 秒）" if d is None else f"{d:.0f} ms"
        out.append(f"\n## {take.name}  長度 {len(y) / SR:.1f} 秒  窗前差 {ms(before)}  窗後差 {ms(after)}")
        out.append("整窗人聲：" + hear(v))
        out.append("整窗混音：" + hear(cut(y, w0 - 0.2, w1 + 0.2)))
        for r in rows:
            want = KEEP.sub("", CC.convert(r["text"]))
            s0, s1 = r["start"] - 0.3, r["end"] + 0.35
            hv = hear(cut(v, s0 - c0, s1 - c0))
            hm = hear(cut(y, s0, s1))
            both = "".join(c for c in missing(want, hv) if c in missing(want, hm))
            out.append(f"- {r['start']:.1f} {want} ｜人聲 {hv} ｜混音 {hm} ｜都缺 {both}")
        print("\n".join(out[-len(rows) - 3:]), flush=True)
    dst = work / f"lines_{take_file(tags[0]).stem}.md"
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"→ {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_RESING_LINES_PY_3C7F489E68

# media-asset-kit/scripts/film_mac_tools/upscale_vsr.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/upscale_vsr.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/upscale_vsr.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_UPSCALE_VSR_PY_04C4B13A94'
"""film_mac stand-in for upstream tools/upscale_vsr.py (RTX VSR, NVIDIA only): media_kit.py upscale on this Mac.

Upstream's make_film.py calls it once per shot with --source <clip> --output post/vsr/<shot>.mp4. The split is the
one this toolkit uses (decided 2026-11-26): near and medium shots get Apple's built-in scaler, which keeps the
performance; shots marked "upscale": "wide" (or "dance") in the json, and battle shots whose "dist" is "WIDE", get FlashVSR+ at
2x. Output is 1920x1080.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import film_json, free_comfy, say, scripts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--source", type=Path, required=True)
ap.add_argument("--output", type=Path, required=True)
ap.add_argument("--quality", default="ULTRA")   # RTX VSR setting; not used here
a = ap.parse_args()

shot = a.output.stem
row = next((s for s in film_json().get("shots", []) if s.get("id") == shot), {})
kind = str(row.get("upscale") or ("wide" if str(row.get("dist", "")).upper() == "WIDE" else "near"))   # battle shots say "dist"
kind = kind if kind in ("near", "medium", "wide", "dance") else "near"
free_comfy()
say(f"{shot} 放大：{'FlashVSR+ 2 倍' if kind in ('wide', 'dance') else 'Apple 內建'}（{kind}）")
a.output.parent.mkdir(parents=True, exist_ok=True)
sys.exit(subprocess.call([sys.executable, str(scripts() / "media_kit.py"), "upscale", str(a.source), "--shot", kind,
                          "--out", str(a.output)]))
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_UPSCALE_VSR_PY_04C4B13A94

# media-asset-kit/scripts/film_mac_tools/yue_song.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/yue_song.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac_tools/yue_song.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_YUE_SONG_PY_15BDC27D82'
"""film_mac stand-in for upstream tools/yue_song.py: YuE2 takes from this Mac's mlx-Yue (media_kit.py song --engine yue2).

Same command line as upstream (<name> <who> --style --lyrics --out --seeds 1,2,... --cot melody|full|off --secs) and
the same output, <out>/<who>_s<seed>.flac plus the .abc plan, which upstream's pick_song.py then ranks. --ckpt and
--abc belong to upstream's ComfyUI graph and are ignored. YuE2 weights are CC BY-NC 4.0: non-commercial only.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _film_mac_common import free_comfy, say, scripts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("name"); ap.add_argument("who")
ap.add_argument("--ckpt", default="int8"); ap.add_argument("--cot", default="melody")
ap.add_argument("--seeds", default="1,2,3,4,5,6,7,8,9,10,11,12"); ap.add_argument("--abc")
ap.add_argument("--style", required=True); ap.add_argument("--lyrics", required=True); ap.add_argument("--secs", type=float, default=150)
ap.add_argument("--out", required=True)
a = ap.parse_args()

seeds = [int(s) for s in a.seeds.replace(" ", "").split(",") if s]
out = Path(a.out).resolve()
out.mkdir(parents=True, exist_ok=True)
todo = [s for s in seeds if not (out / f"{a.who}_s{s}.flac").exists()]
free_comfy()
say(f"YuE2（mlx-Yue）：{a.who} 共 {len(seeds)} 版，要做 {len(todo)} 版")
for s in todo:   # one call per seed, so any seed list upstream gives (not only consecutive ones) works
    code = subprocess.call([sys.executable, str(scripts() / "media_kit.py"), "song", "--engine", "yue2", "--lyrics", a.lyrics,
                            "--style", a.style, "--secs", str(min(360, max(10, a.secs))), "--out", str(out), "--name", a.who,
                            "--seed", str(s), "--seeds", "1", "--yue-mode", a.cot])
    if code:
        sys.exit(f"STOP：YuE2 seed {s} 失敗（media_kit.py song exit {code}）")
AGENT_LAZYPACK_MEDIA_ASSET_KIT_SCRIPTS_FILM_MAC_TOOLS_YUE_SONG_PY_15BDC27D82

# media-asset-kit/tests/test_auto_review_20261207.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_auto_review_20261207.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_auto_review_20261207.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_AUTO_REVIEW_20261207_PY_24407CA93F'
"""12-07 自動換字複查 (references/pronunciation-rules.md): five sentences per rule that was auto, run through the
same swap the TTS runners use. Two are the real word, three are neighbours (cross-word, near characters, the same
character in another word, names). The expected text is locked here: a rule that swapped across a word and changed
the reading was turned into hint_only, so its sentences stay as written and get a listen-after hint."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pron_rules  # noqa: E402

DOWNGRADED = ['朝聞道', '用不著', '道之以(政|德)']
# (rule match, engine, sentence, text the engine is given)
CASES = [
    ('首幀|的幀', 'all', '先看首幀的構圖', '先看首爭的構圖'),
    ('首幀|的幀', 'all', '把最後的幀存下來', '把最後的爭存下來'),
    ('首幀|的幀', 'all', '目的幀數很高', '目的爭數很高'),
    ('首幀|的幀', 'all', '首頁很亮', '首頁很亮'),
    ('首幀|的幀', 'all', '每秒影格數', '每秒影格數'),
    ('(?<![A-Za-z])MV(?![A-Za-z])', 'ming', '這支MV很紅', '這支M.V.很紅'),
    ('(?<![A-Za-z])MV(?![A-Za-z])', 'ming', '拍 MV 要錢', '拍 M.V. 要錢'),
    ('(?<![A-Za-z])MV(?![A-Za-z])', 'ming', '他是MVP', '他是MVP'),
    ('(?<![A-Za-z])MV(?![A-Za-z])', 'ming', 'MVC架構', 'MVC架構'),
    ('(?<![A-Za-z])MV(?![A-Za-z])', 'ming', 'AMV剪輯', 'AMV剪輯'),
    ('(?<![A-Za-z])Suno(?![A-Za-z])', 'ming', '用Suno寫歌', '用蘇諾寫歌'),
    ('(?<![A-Za-z])Suno(?![A-Za-z])', 'ming', 'Suno 的版本', '蘇諾 的版本'),
    ('(?<![A-Za-z])Suno(?![A-Za-z])', 'ming', 'Sunoco加油站', 'Sunoco加油站'),
    ('(?<![A-Za-z])Suno(?![A-Za-z])', 'ming', 'SUNO大寫', 'SUNO大寫'),
    ('(?<![A-Za-z])Suno(?![A-Za-z])', 'ming', 'Sunos不算', 'Sunos不算'),
    ('裁併', 'h3', '學校裁併案', '學校裁並案'),
    ('裁併', 'h3', '兩班裁併', '兩班裁並'),
    ('裁併', 'h3', '總裁併購公司', '總裁並購公司'),
    ('裁併', 'h3', '裁縫店', '裁縫店'),
    ('裁併', 'h3', '合併兩班', '合併兩班'),
    ('凸', 'all', '表面凸出來', '表面圖出來'),
    ('凸', 'all', '皮膚凸起一塊', '皮膚圖起一塊'),
    ('凸', 'all', '凹凸出現在地圖', '凹圖出現在地圖'),
    ('凸', 'all', '凸透鏡', '凸透鏡'),
    ('凸', 'all', '凹凸向來不平', '凹圖向來不平'),
    ('傍晚', 'all', '傍晚回家', '棒晚回家'),
    ('傍晚', 'all', '今天傍晚下雨', '今天棒晚下雨'),
    ('傍晚', 'all', '依傍晚霞', '依棒晚霞'),
    ('傍晚', 'all', '傍山而居', '傍山而居'),
    ('傍晚', 'all', '晚上回家', '晚上回家'),
    ('(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])', 'all', 'A I 很強', 'AI 很強'),
    ('(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])', 'all', '我用 A I 寫', '我用 AI 寫'),
    ('(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])', 'all', 'Plan A I think', 'Plan A I think'),
    ('(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])', 'all', 'DATA I/O', 'DATA I/O'),
    ('(?<![A-Za-z])(?<![A-Za-z] )A I(?! ?[A-Za-z])', 'all', 'BA I 不是', 'BA I 不是'),
    ('道之以(政|德)', 'all', '道之以政', '道之以政'),
    ('道之以(政|德)', 'all', '子曰道之以德', '子曰道之以德'),
    ('道之以(政|德)', 'all', '他說道之以德服人', '他說道之以德服人'),
    ('道之以(政|德)', 'all', '知道之以後', '知道之以後'),
    ('道之以(政|德)', 'all', '道之以為', '道之以為'),
    ('穿幫', 'all', '鏡頭穿幫了', '鏡頭穿邦了'),
    ('穿幫', 'all', '差點穿幫', '差點穿邦'),
    ('穿幫', 'all', '穿過幫派', '穿過幫派'),
    ('穿幫', 'all', '穿幫手套', '穿邦手套'),
    ('穿幫', 'all', '幫忙穿鞋', '幫忙穿鞋'),
    ('甘蔗', 'all', '阿公種甘蔗', '阿公種甘這'),
    ('甘蔗', 'all', '甘蔗汁', '甘這汁'),
    ('甘蔗', 'all', '甘之如飴', '甘之如飴'),
    ('甘蔗', 'all', '蔗糖', '蔗糖'),
    ('甘蔗', 'all', '甘草', '甘草'),
    ('阿嬤', 'all', '阿嬤煮飯', '阿罵煮飯'),
    ('阿嬤', 'all', '我阿嬤', '我阿罵'),
    ('阿嬤', 'all', '嬤嬤來了', '嬤嬤來了'),
    ('阿嬤', 'all', '阿媽回家', '阿媽回家'),
    ('阿嬤', 'all', '阿姨', '阿姨'),
    ('亞馬孫', 'all', '亞馬孫河', '亞馬遜河'),
    ('亞馬孫', 'all', '去亞馬孫', '去亞馬遜'),
    ('亞馬孫', 'all', '亞馬遜購物', '亞馬遜購物'),
    ('亞馬孫', 'all', '孫悟空', '孫悟空'),
    ('亞馬孫', 'all', '亞洲馬術', '亞洲馬術'),
    ('聖筊', 'all', '擲出聖筊', '擲出聖杯'),
    ('聖筊', 'all', '連三個聖筊', '連三個聖杯'),
    ('聖筊', 'all', '聖誕節', '聖誕節'),
    ('聖筊', 'all', '筊杯', '筊杯'),
    ('聖筊', 'all', '神聖的筊', '神聖的筊'),
    ('暴虎馮河', 'all', '暴虎馮河', '暴虎平河'),
    ('暴虎馮河', 'all', '不要暴虎馮河', '不要暴虎平河'),
    ('暴虎馮河', 'all', '馮先生', '馮先生'),
    ('暴虎馮河', 'all', '暴虎', '暴虎'),
    ('暴虎馮河', 'all', '河邊', '河邊'),
    ('朝聞道', 'all', '朝聞道夕死可矣', '朝聞道夕死可矣'),
    ('朝聞道', 'all', '子曰朝聞道', '子曰朝聞道'),
    ('朝聞道', 'all', '王朝聞道士說法', '王朝聞道士說法'),
    ('朝聞道', 'all', '朝代', '朝代'),
    ('朝聞道', 'all', '聞道有先後', '聞道有先後'),
    ('門閂', 'all', '門閂壞了', '門栓壞了'),
    ('門閂', 'all', '拉開門閂', '拉開門栓'),
    ('門閂', 'all', '門口', '門口'),
    ('門閂', 'all', '閂上', '閂上'),
    ('門閂', 'all', '開門', '開門'),
    ('槓桿', 'all', '槓桿原理', '槓敢原理'),
    ('槓桿', 'all', '用槓桿', '用槓敢'),
    ('槓桿', 'all', '旗桿', '旗桿'),
    ('槓桿', 'all', '槓上了', '槓上了'),
    ('槓桿', 'all', '桿子', '桿子'),
    ('用不著', 'all', '這下用不著了', '這下用不著了'),
    ('用不著', 'all', '你用不著擔心', '你用不著擔心'),
    ('用不著', 'all', '這張圖用不著色', '這張圖用不著色'),
    ('用不著', 'all', '著作權', '著作權'),
    ('用不著', 'all', '用不到', '用不到'),
    ('採購', 'all', '負責採購', '負責採夠'),
    ('採購', 'all', '採購清單', '採夠清單'),
    ('採購', 'all', '開採購買的礦', '開採夠買的礦'),
    ('採購', 'all', '購物', '購物'),
    ('採購', 'all', '採訪', '採訪'),
    ('松柏|柏樹|柏油', 'ming', '松柏常青', '松博常青'),
    ('松柏|柏樹|柏油', 'ming', '柏油路', '博油路'),
    ('松柏|柏樹|柏油', 'ming', '柏林圍牆', '柏林圍牆'),
    ('松柏|柏樹|柏油', 'ming', '柏拉圖', '柏拉圖'),
    ('松柏|柏樹|柏油', 'ming', '高松柏樹林', '高松博樹林'),
    ('資優', 'h3', '資優班', '姿悠班'),
    ('資優', 'h3', '資優生', '姿悠生'),
    ('資優', 'h3', '物資優先', '物姿悠先'),
    ('資優', 'h3', '資訊', '資訊'),
    ('資優', 'h3', '優秀', '優秀'),
    ('一月', 'all', '一月那場雪', '一月，那場雪'),
    ('一月', 'all', '去年一月那場比賽', '去年一月，那場比賽'),
    ('一月', 'all', '十一月那場', '十一月，那場'),
    ('一月', 'all', '星期一月光很亮', '星期一月光很亮'),
    ('一月', 'all', '一月份', '一月份'),
]


class AutoRuleReview(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"MEDIA_KIT_HOME": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_every_sentence_gives_the_locked_text(self):
        for match, engine, sentence, want in CASES:
            with self.subTest(rule=match, sentence=sentence):
                self.assertEqual(pron_rules.apply(sentence, engine)[0], want)

    def test_five_sentences_for_each_rule_that_was_auto(self):
        per = {}
        for match, *_ in CASES:
            per[match] = per.get(match, 0) + 1
        self.assertEqual(len(per), 22)
        self.assertTrue(all(n >= 5 for n in per.values()), per)

    def test_downgraded_rules_only_hint(self):
        rules = {r["match"]: r for r in pron_rules.kit_rules()}
        for match in DOWNGRADED:
            r = rules[match]
            self.assertEqual((r["auto"], r.get("hint_only"), r.get("tts")), (False, True, None))
        kept = [m for m in {c[0] for c in CASES} if m not in DOWNGRADED]
        self.assertEqual(len(kept), 19)
        self.assertTrue(all(rules[m]["auto"] is True for m in kept))
        self.assertEqual(sum(1 for r in pron_rules.kit_rules() if r["auto"]), 19)

    def test_downgraded_words_get_a_listen_hint(self):
        for sentence in ("子曰道之以德", "朝聞道夕死可矣", "你用不著擔心", "王朝聞道士說法"):
            with self.subTest(sentence=sentence):
                self.assertIn("念完要聽", [a["kind"] for a in pron_rules.apply(sentence, "all")[2]])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_AUTO_REVIEW_20261207_PY_24407CA93F

# media-asset-kit/tests/test_blur_retake.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_blur_retake.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_blur_retake.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_BLUR_RETAKE_PY_8EF84A12A2'
"""Blur check as a required step of a film, with an automatic 14-step re-shoot (user's rule, 2026-12-02).

Offline: blurcheck.py and the H3 renderer are stand-ins; nothing is rendered.
Run: python3 -m unittest discover -s <media-asset-kit>/tests -p 'test_blur*'
"""
import contextlib
import io
import json
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import film_mac  # noqa: E402
import film_mac_qa as qa  # noqa: E402

PY = {"PY_H3": sys.executable, "PY_VOICE": sys.executable, "AI_TOOLS": "/nowhere"}
# the numbers the user judged on 2026-12-02: S07 0.89 (upstream also flags it), S10 0.93, S16 0.96, S04 0.98 (all blurry
# to the eye), S11 1.05 (fine)
BLUR_OUT = """\
out/h3/S04/clip.mp4  p10 0.98  mean 1.02  moving 18%  frames 116  worst@0.5s
out/h3/S07/clip.mp4  p10 0.89  mean 1.09  moving 45%  frames 122  worst@5.0s  BLUR
out/h3/S10/clip.mp4  p10 0.93  mean 1.00  moving 32%  frames 122  worst@0.5s
out/h3/S11/clip.mp4  p10 1.05  mean 1.11  moving 5%  frames 128  worst@4.5s
BLUR（p10 < 0.9）：1 ['out/h3/S07/clip.mp4']
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "film"
        self.tools = Path(self.tmp.name) / "tools"
        self.tools.mkdir(parents=True)
        (self.folder / "out" / "h3").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def shot(self, sid, full=False):
        d = self.folder / "out" / "h3" / sid
        d.mkdir(parents=True, exist_ok=True)
        spec = {"duration": 5.147, "seed": 7, "draft": not full, "steps": 14}
        (d / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        (d / "clip.mp4").write_bytes(b"x")
        return d

    def film(self, *ids):
        (self.folder / "film.json").write_text(json.dumps({"shots": [{"id": i} for i in ids]}), encoding="utf-8")

    def blurcheck(self, out=BLUR_OUT):
        (self.tools / "blurcheck.py").write_text(f"print({out!r}, end='')\n", encoding="utf-8")

    def runner(self, kind="film"):
        return qa.Runner(self.folder, kind, dict(PY), lambda n: self.tools / n if (self.tools / n).exists() else None)


class FilmThreshold(Base):
    def test_shots_upstream_lets_through_are_caught_for_a_film(self):
        # regression: upstream's 0.90 passed S04/S10 here; the old film_mac read only its BLUR flag (S07)
        self.film("S04", "S07", "S10", "S11")
        for s in ("S04", "S07", "S10", "S11"):
            self.shot(s)
        self.blurcheck()
        r = self.runner().blur()
        self.assertEqual(r.verdict, "fix")
        self.assertEqual(sorted(r.items), ["S04", "S07", "S10"])
        self.assertIn("14 步", r.summary)

    def test_a_shot_already_at_14_steps_is_not_reshot_again(self):
        self.film("S04", "S07", "S10", "S11")
        self.shot("S04", full=True); self.shot("S07", full=True); self.shot("S10", full=True); self.shot("S11")
        self.blurcheck()
        r = self.runner().blur()
        self.assertEqual(r.verdict, "look")           # a person looks; no endless re-shooting
        self.assertEqual(sorted(r.items), ["S04", "S07", "S10"])

    def test_mixed_reshoots_only_the_draft_shots(self):
        self.film("S04", "S07", "S10", "S11")
        self.shot("S04"); self.shot("S07", full=True); self.shot("S10"); self.shot("S11")
        self.blurcheck()
        r = self.runner().blur()
        self.assertEqual((r.verdict, sorted(r.items)), ("fix", ["S04", "S10"]))
        self.assertIn("S07", r.summary)                # the 14-step one is named for a person to look at

    def test_all_sharp_passes(self):
        self.film("S11")
        self.shot("S11")
        self.blurcheck("out/h3/S11/clip.mp4  p10 1.05  mean 1.11  moving 5%  frames 128  worst@4.5s\nBLUR（p10 < 0.9）：0 []\n")
        self.assertEqual(self.runner().blur().verdict, "ok")

    def test_threshold_can_be_overridden(self):
        self.film("S04", "S07", "S10", "S11")
        for s in ("S04", "S07", "S10", "S11"):
            self.shot(s)
        self.blurcheck()
        with mock.patch.object(qa, "BLUR_P10", 0.90):
            self.assertEqual(self.runner().blur().items, ["S07"])

    def test_a_battle_keeps_upstreams_flag(self):
        for s in ("S04", "S07"):
            self.shot(s)
        self.blurcheck()
        self.assertEqual(self.runner("battle").blur().items, ["S07"])


class SetTakeAside(Base):
    def test_files_move_to_the_next_free_take_number(self):
        d = self.shot("S10")
        for name in ("meta.json", "workflow_api.json", "prompt.txt", "clip_stutter_fixed.json", "clip_before_stutter_fix.mp4"):
            (d / name).write_text("x", encoding="utf-8")
        (d / "clip_take1.mp4").write_bytes(b"old")
        n = film_mac.set_take_aside(d)
        self.assertEqual(n, 2)
        names = sorted(p.name for p in d.iterdir())
        for want in ("clip_take2.mp4", "clip_take2_before_stutter_fix.mp4", "clip_take2_stutter_fixed.json",
                     "meta_take2.json", "workflow_api_take2.json", "prompt_take2.txt", "spec_take2.json", "spec.json", "clip_take1.mp4"):
            self.assertIn(want, names)
        self.assertNotIn("clip.mp4", names)        # the stutter markers moved too, so the new take is checked afresh


class RunHook(Base):
    def setUp(self):
        super().setUp()
        self.home = Path(self.tmp.name) / "home"
        tpl = self.home / "h3" / "upstream" / "pipeline" / "template_local"
        tpl.mkdir(parents=True)
        (tpl / "make_film.py").write_text("", encoding="utf-8")
        self.film("S04", "S11")
        self.calls, self.gates, self.retakes = [], [], []

    def run_cmd(self, verdicts, retake_code=0):
        seq = iter(verdicts)

        def fake_gate(folder, kind, gate, env, tool_path, fix_stutter=True):
            self.gates.append(gate)
            v, items = next(seq)
            return [qa.Result("blurcheck", v, "test", items)]

        def fake_call(cmd, **_k):
            self.calls.append([c for c in cmd if c in film_mac.KINDS["film"]["stages"]])
            return 0

        def fake_retake(folder, kind, ids, env, up, root):
            self.retakes.append(list(ids))
            return retake_code
        args = SimpleNamespace(folder=str(self.folder), stages=["h3"], engines="codex", h3_size=None, keep_server=False,
                               allow_preview_clips=True, through_gates=False, ver=None, allow_img25=False, allow_edge_tts=False)
        out = io.StringIO()
        with mock.patch.object(film_mac, "missing_for", return_value={}), \
                mock.patch.object(film_mac, "refresh_scripts"), \
                mock.patch.object(film_mac, "breezyvoice_stages", return_value=[]), \
                mock.patch.object(film_mac, "voice_reply_error", return_value=None), \
                mock.patch.object(film_mac, "cloud_warning"), \
                mock.patch.object(film_mac, "mac_json", return_value=self.folder / "film_mac.json"), \
                mock.patch.object(film_mac, "build_env", return_value=dict(PY)), \
                mock.patch.object(film_mac.h3_local, "server_up", return_value=True), \
                mock.patch.object(film_mac.subprocess, "call", side_effect=fake_call), \
                mock.patch.object(film_mac.qa, "run_gate", side_effect=fake_gate), \
                mock.patch.object(film_mac.qa, "print_summary"), \
                mock.patch.object(film_mac, "blur_retake", side_effect=fake_retake), \
                contextlib.redirect_stdout(out):
            code = film_mac.cmd_run(args, self.home)
        return code, out.getvalue()

    def test_blur_fix_reshoots_then_rechecks_and_goes_on(self):
        code, text = self.run_cmd([("fix", ["S04"]), ("ok", [])])
        self.assertEqual(self.retakes, [["S04"]])
        self.assertEqual(self.calls, [["h3"], ["h3"]])     # the h3 stage, then again to re-harvest lines and sheets
        self.assertEqual(self.gates, ["h3", "h3"])         # self-check before and after the re-shoot
        self.assertEqual(code, 0, text)

    def test_still_blurry_after_14_steps_waits_for_a_person_not_a_loop(self):
        code, text = self.run_cmd([("fix", ["S04"]), ("look", ["S04"])])
        self.assertEqual(len(self.retakes), 1)
        self.assertEqual(code, 0, text)

    def test_a_failed_reshoot_stops(self):
        code, _ = self.run_cmd([("fix", ["S04"])], retake_code=5)
        self.assertEqual(code, 5)
        self.assertEqual(self.calls, [["h3"]])

    def test_no_blur_no_reshoot(self):
        code, _ = self.run_cmd([("ok", [])])
        self.assertEqual((code, self.retakes, self.calls), (0, [], [["h3"]]))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_BLUR_RETAKE_PY_8EF84A12A2

# media-asset-kit/tests/test_cut_sheet_castcheck.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_cut_sheet_castcheck.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_cut_sheet_castcheck.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_CUT_SHEET_CASTCHECK_PY_3E89DD1E1D'
"""cut_sheet.py (frames on both sides of every cut, look-alike cuts first) and castcheck.py (cast faces side by side,
SFace similarity only when its model is there), and both wired into film_mac's gates."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import castcheck  # noqa: E402
import cut_sheet  # noqa: E402
import film_mac_qa as qa  # noqa: E402

HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
try:
    import PIL  # noqa: F401
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False


def make_video(path: Path) -> None:
    """4 s of testsrc (a cut placed at 2 s is a cut inside one shot: a jump cut), 2 s of testsrc2, 2 s of red."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=24:duration=4",
                    "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=2",
                    "-f", "lavfi", "-i", "color=c=red:size=320x180:rate=24:duration=2",
                    "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-pix_fmt", "yuv420p",
                    str(path)], check=True)


class CutTimes(unittest.TestCase):
    def test_edl_and_timeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            edl = Path(tmp) / "edl.json"
            edl.write_text(json.dumps({"shots": [{"id": "S1", "start": 0, "dur": 2}, {"id": "S2", "start": 2.0, "dur": 3}]}))
            self.assertEqual(cut_sheet.cuts_from_edl(edl), [{"t": 2.0, "from": "S1", "to": "S2"}])
            tl = Path(tmp) / "timeline.json"
            tl.write_text(json.dumps([{"id": "B", "start": 3, "end": 5}, {"id": "A", "start": 0, "end": 3}]))
            self.assertEqual(cut_sheet.cuts_from_timeline(tl), [{"t": 3.0, "from": "A", "to": "B"}])
        self.assertEqual([c["t"] for c in cut_sheet.cuts_from_list("7.5, 3")], [3.0, 7.5])

    def test_frame_times_land_on_the_frames_around_the_cut(self):
        before, after = cut_sheet.frame_times(4.0, 24.0, 3, 2, 8.0)
        self.assertEqual([round(t * 24 + 0.25) for t in before], [91, 93, 95])   # 95 = the last frame before the cut
        self.assertEqual([round(t * 24 + 0.25) for t in after], [96, 98, 100])
        before, _ = cut_sheet.frame_times(0.05, 24.0, 3, 2, 8.0)
        self.assertTrue(all(t >= 0 for t in before))


@unittest.skipUnless(HAVE_FFMPEG and HAVE_PIL, "needs ffmpeg and Pillow")
class CutSheetOnARealVideo(unittest.TestCase):
    def test_sheet_and_jump_cut_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "demo.mp4"
            make_video(video)
            cuts = [{"t": 2.0, "from": "S1", "to": "S2"}, {"t": 4.0, "from": "S2", "to": "S3"},
                    {"t": 6.0, "from": "S3", "to": "S4"}]
            rep = cut_sheet.build(video, cuts, Path(tmp) / "out")
            self.assertEqual(len(rep["sheets"]), 1)
            self.assertTrue(Path(rep["sheets"][0]).stat().st_size > 1000)
            by_t = {c["t"]: c for c in rep["cuts"]}
            self.assertTrue(by_t[2.0]["jump_suspect"])            # same picture on both sides
            self.assertFalse(by_t[4.0]["jump_suspect"])           # a real change of picture
            self.assertFalse(by_t[6.0]["jump_suspect"])
            self.assertEqual(rep["cuts"][0]["t"], 2.0)            # suspects first


@unittest.skipUnless(HAVE_FFMPEG and HAVE_PIL, "needs ffmpeg and Pillow")
class CutSheetFailures(unittest.TestCase):
    def run_main(self, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                code = cut_sheet.main(argv)
            except SystemExit as stop:
                code = stop.code
        return code, buf.getvalue()

    def test_cut_beyond_the_end_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            make_video(video)
            code, out = self.run_main([str(video), "--cuts", "4,99", "--out", str(Path(tmp) / "o")])
            self.assertEqual(code, 1)
            self.assertIn("不在影片裡", out)
            code, out = self.run_main([str(video), "--cuts", "99", "--out", str(Path(tmp) / "o2")])
            self.assertEqual(code, 1)
            self.assertIn("sheets=0", out)

    def test_audio_only_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            audio = Path(tmp) / "a.m4a"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=duration=3", str(audio)], check=True)
            code, _ = self.run_main([str(audio), "--cuts", "1", "--out", str(Path(tmp) / "o")])
            self.assertNotEqual(code, 0)

    def test_timeline_times_sort_as_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            tl = Path(tmp) / "tl.json"
            tl.write_text(json.dumps({"shots": {"a": {"start": "10", "dur": 1}, "b": {"start": "9", "dur": 1},
                                                "c": {"start": "2", "dur": 1}}}))
            self.assertEqual([c["t"] for c in cut_sheet.cuts_from_timeline(tl)], [9.0, 10.0])


class CastcheckPieces(unittest.TestCase):
    def test_thresholds_tilt_and_neck(self):
        self.assertEqual(castcheck.classify(0.47), "太像")
        self.assertEqual(castcheck.classify(0.42), "並排看")
        self.assertEqual(castcheck.classify(0.2), "不像")
        self.assertEqual(castcheck.classify(None), "沒量")
        self.assertEqual(castcheck.tilt_deg((100, 100), (160, 100)), 0.0)
        self.assertGreater(castcheck.tilt_deg((100, 100), (160, 115)), 10)
        self.assertTrue(castcheck.neck_cut((100, 650, 200, 200), 900))     # 50 px below the chin, face 200 tall
        self.assertFalse(castcheck.neck_cut((100, 200, 200, 200), 900))

    def test_pairs_include_earlier_characters_but_not_old_against_old(self):
        rows = [{"label": n, "feature": None} for n in ("A", "B", "old/X", "old/Y")]
        pairs = castcheck.pairs_of(rows, 2)
        names = {(p["a"], p["b"]) for p in pairs}
        self.assertEqual(names, {("A", "B"), ("A", "old/X"), ("A", "old/Y"), ("B", "old/X"), ("B", "old/Y")})

    def test_similarity_orders_pairs(self):
        rows = [{"label": "A", "feature": [1, 0]}, {"label": "B", "feature": [1, 0.1]}, {"label": "C", "feature": [0, 1]}]
        pairs = castcheck.pairs_of(rows, 3)
        self.assertEqual((pairs[0]["a"], pairs[0]["b"], pairs[0]["verdict"]), ("A", "B", "太像"))
        self.assertEqual(pairs[-1]["verdict"], "不像")


@unittest.skipUnless(HAVE_PIL, "needs Pillow")
class CastcheckManual(unittest.TestCase):
    def portraits(self, folder: Path, names) -> None:
        from PIL import Image
        folder.mkdir(parents=True, exist_ok=True)
        for k, n in enumerate(names):
            Image.new("RGB", (300, 400), (40 * k, 100, 200 - 40 * k)).save(folder / f"{n}.png")

    def test_manual_sheet_keeps_ticks_and_skips_props(self):
        with tempfile.TemporaryDirectory() as tmp:
            chars = Path(tmp) / "out" / "chars"
            self.portraits(chars, ["A", "B", "K", "MIC", "_sheet"])
            old = Path(tmp) / "prev" / "out" / "chars"
            self.portraits(old, ["Z"])
            out = Path(tmp) / "cc"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = castcheck.main([str(chars), "--against", str(old), "--out", str(out), "--manual"])
            self.assertEqual(code, 0)
            self.assertIn("CASTCHECK mode=manual portraits=4 pairs=6", buf.getvalue())   # A B K + prev/Z
            md = (out / "castcheck.md").read_text(encoding="utf-8")
            self.assertIn("A ↔ prev/Z", md)
            self.assertNotIn("MIC", md)
            self.assertTrue((out / "faces.jpg").exists() and (out / "pairs_01.jpg").exists())
            line = next(l for l in md.splitlines() if l.startswith("| A ↔ B |"))
            (out / "castcheck.md").write_text(md.replace(line, line.replace("[ ] 不像", "[x] 不像")), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                castcheck.main([str(chars), "--against", str(old), "--out", str(out), "--manual"])
            self.assertIn(line.replace("[ ] 不像", "[x] 不像"), (out / "castcheck.md").read_text(encoding="utf-8"))
            # B is redrawn: its tick no longer applies, the pair is looked at again
            from PIL import Image
            Image.new("RGB", (300, 400), (9, 9, 9)).save(chars / "B.png")
            with contextlib.redirect_stdout(io.StringIO()):
                castcheck.main([str(chars), "--against", str(old), "--out", str(out), "--manual"])
            again = next(l for l in (out / "castcheck.md").read_text(encoding="utf-8").splitlines() if l.startswith("| A ↔ B |"))
            self.assertIn("[ ] 不像 [ ] 太像", again)

    def test_no_portraits_prints_the_line_the_gate_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(castcheck.main([tmp, "--manual"]), 0)
            self.assertRegex(buf.getvalue(), r"^CASTCHECK mode=(\S+) portraits=(\d+) pairs=(\d+) too_alike=(\d+) "
                                             r"look=(\d+) portrait_notes=(\d+)")

    def test_broken_model_files_drop_to_the_next_level(self):
        try:
            import cv2  # noqa: F401
        except ImportError:
            self.skipTest("needs OpenCV")
        with tempfile.TemporaryDirectory() as tmp:
            chars = Path(tmp) / "chars"
            self.portraits(chars, ["A", "B"])
            bad = Path(tmp) / "bad.onnx"
            bad.write_bytes(b"not a model")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                code = castcheck.main([str(chars), "--out", str(Path(tmp) / "o"), "--yunet", str(bad)])
            self.assertEqual(code, 0)
            self.assertIn("mode=manual", buf.getvalue())
            self.assertIn("YuNet 載不進來", buf.getvalue())
            yunet = castcheck.find_model(None, "FILM_MAC_YUNET", castcheck.YUNET)
            if yunet:   # a good YuNet with a broken SFace: faces level, similarity not measured
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                    castcheck.main([str(chars), "--out", str(Path(tmp) / "o2"), "--yunet", str(yunet), "--sface", str(bad)])
                self.assertIn("mode=faces", buf.getvalue())
                self.assertIn("SFace 載不進來", buf.getvalue())


@unittest.skipUnless(HAVE_PIL, "needs Pillow")
class WiredIntoGates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "film"
        self.folder.mkdir()
        (self.folder / "film.json").write_text(json.dumps({"chars": {}, "shots": []}), encoding="utf-8")
        self.env = {"PY_H3": sys.executable, "PY_VOICE": sys.executable, "FILM_MAC_YUNET": "/nonexistent.onnx",
                    "AI_ROOT": str(Path(self.tmp.name) / "noai"), "PATH": os.environ.get("PATH", ""),
                    "MEDIA_KIT_HOME": str(Path(self.tmp.name) / "kit"), "PYTHONDONTWRITEBYTECODE": "1"}

    def tearDown(self):
        self.tmp.cleanup()

    def runner(self, kind="film"):
        return qa.Runner(self.folder, kind, self.env, lambda n: None)

    def test_castcheck_without_portraits_is_ok_and_with_them_asks_a_person(self):
        self.assertEqual(self.runner().castcheck().verdict, "ok")
        CastcheckManual.portraits(None, self.folder / "out" / "chars", ["A", "B"])
        r = self.runner().castcheck()
        self.assertEqual(r.verdict, "look", r.summary)
        self.assertIn("castcheck.md", r.summary)
        self.assertTrue(any(i.endswith("faces.jpg") for i in r.items))

    def test_frames_gate_runs_castcheck_for_films(self):
        names = [x.name for x in qa.run_gate(self.folder, "film", "frames", self.env, lambda n: None)]
        self.assertIn("castcheck", names)

    @unittest.skipUnless(HAVE_FFMPEG, "needs ffmpeg")
    def test_cuts_outside_the_film_fail_in_the_gate(self):
        film = self.folder / "out" / "cut" / "film_1080p.mp4"
        film.parent.mkdir(parents=True)
        make_video(film)
        post = self.folder / "out" / "post"
        post.mkdir(parents=True)
        (post / "edl.json").write_text(json.dumps({"shots": [{"id": "S1", "start": 0, "dur": 30},
                                                            {"id": "S2", "start": 30.0, "dur": 2}]}), encoding="utf-8")
        r = self.runner().cut_sheet(film)
        self.assertEqual(r.verdict, "fix", r.summary)

    def test_cut_sheet_needs_the_edl(self):
        film = self.folder / "out" / "cut" / "film_1080p.mp4"
        film.parent.mkdir(parents=True)
        film.write_bytes(b"x")
        self.assertEqual(self.runner().cut_sheet(film).verdict, "fix")

    @unittest.skipUnless(HAVE_FFMPEG, "needs ffmpeg")
    def test_cut_sheet_in_the_cut_gate(self):
        film = self.folder / "out" / "cut" / "film_1080p.mp4"
        film.parent.mkdir(parents=True)
        make_video(film)
        post = self.folder / "out" / "post"
        post.mkdir(parents=True)
        (post / "edl.json").write_text(json.dumps({"shots": [{"id": "S1", "start": 0, "dur": 4},
                                                            {"id": "S2", "start": 4.0, "dur": 2},
                                                            {"id": "S3", "start": 6.0, "dur": 2}]}), encoding="utf-8")
        r = self.runner().cut_sheet(film)
        self.assertEqual(r.verdict, "look", r.summary)
        self.assertIn("2 個切點", r.summary)
        self.assertTrue((self.folder / "out" / "review" / "qa" / "cutsheet" / "cut_01.jpg").exists())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_CUT_SHEET_CASTCHECK_PY_3E89DD1E1D

# media-asset-kit/tests/test_film_mac_asr.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_asr.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_asr.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_ASR_PY_980F0CD010'
"""film_mac's start-up patch: which engine each upstream script gets (user decision 2026-12-15: WhisperX where only the
text is read, faster-whisper where the model itself, its word probability or its word ends are used)."""
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
FAKE_FASTER_WHISPER = """
    from types import SimpleNamespace as NS
    class WhisperModel:
        def __init__(self, *a, **k): self.made = (a, k)
        def transcribe(self, audio, *a, **k): return [NS(text="fw")], None
"""
FAKE_STABLE = """
    from faster_whisper import WhisperModel
    def load_faster_whisper(name, **k): return WhisperModel(name, **k)
"""
FAKE_WORKER = """
    import json, sys
    print(json.dumps({"ready": True, "device": sys.argv[-1], "version": "t"}), flush=True)
    for line in sys.stdin:
        print(json.dumps({"id": json.loads(line)["id"], "language": "zh", "duration": 1.0,
                          "segments": [{"start": 0, "end": 1, "text": "wx", "avg_logprob": None}]}), flush=True)
"""
USE = "print(m.transcribe(sys.argv[1], language='zh')[0][0].text, m.__class__.__module__)"


class EngineChoice(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.dir = Path(temporary.name)
        self.write("faster_whisper.py", FAKE_FASTER_WHISPER)
        self.write("stable_whisper.py", FAKE_STABLE)
        self.write("worker.py", FAKE_WORKER)
        python = self.write("whisperx-python", f'#!/bin/sh\nshift\nexec "{sys.executable}" "{self.dir}/worker.py" "$@"\n')
        python.chmod(0o755)
        (self.dir / "a.wav").write_bytes(b"x")

    def write(self, name, text):
        path = self.dir / name
        path.write_text(textwrap.dedent(text), encoding="utf-8")
        return path

    def run_tool(self, name, make="from faster_whisper import WhisperModel\nm = WhisperModel('large-v3', device='cuda')", **env):
        self.write(name, f"import sys\n{make}\n{USE}\n")
        # the fake decoder stands in for ffmpeg + numpy, which the real patch needs only for faster-whisper
        self.write("numpy.py", "float32 = 0\ndef frombuffer(*a):\n    class A:\n        def copy(self): return self\n    return A()\n")
        self.write("ffmpeg", "#!/bin/sh\n").chmod(0o755)
        full = {**os.environ, "PYTHONPATH": os.pathsep.join([str(SCRIPTS / "film_mac_site"), str(self.dir)]),
                "PATH": f"{self.dir}{os.pathsep}{os.environ['PATH']}", "MEDIA_KIT_FILM_MAC": "1", "MEDIA_KIT_SCRIPTS": str(SCRIPTS),
                "WHISPERX_PYTHON": str(self.dir / "whisperx-python"), **env}
        for key in ("FILM_MAC_ASR", "FILM_MAC_WHISPER", "FILM_MAC_WHISPER_DEVICE"):
            if key not in env:
                full.pop(key, None)
        result = subprocess.run([sys.executable, str(self.dir / name), str(self.dir / "a.wav")], env=full, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.split(), result.stderr

    def test_text_only_checks_get_whisperx(self):
        for name in ("breezyvoice_pick.py", "asr_pick.py", "stt.py", "review.py", "lyric_audit.py", "resing_lines.py"):
            (text, _), err = self.run_tool(name)
            self.assertEqual(text, "wx", name)
            self.assertIn("[asr] engine=whisperx version=t device=auto", err)
        self.assertIn("device=cpu", self.run_tool("stt.py", FILM_MAC_WHISPER_DEVICE="cpu")[1])

    def test_scripts_that_need_faster_whisper_keep_it(self):
        for name in ("pron_guard.py", "make_narration.py"):
            self.assertEqual(self.run_tool(name)[0], ["fw", "faster_whisper"], name)

    def test_stable_ts_gets_a_real_model_with_its_module_name(self):
        make = "import stable_whisper\nm = stable_whisper.load_faster_whisper('large-v3', device='cuda')"
        self.assertEqual(self.run_tool("pick_song.py", make)[0], ["fw", "faster_whisper"])   # stable-ts looks at the module name

    def test_whisperx_failure_is_heard_by_faster_whisper_and_reported(self):
        (text, _), err = self.run_tool("stt.py", WHISPERX_PYTHON="/usr/bin/false")
        self.assertEqual(text, "fw")
        self.assertIn("[asr] fallback=faster-whisper reason=whisperx-worker-exit-1", err)

    def test_switches_back_to_faster_whisper(self):
        for env in ({"FILM_MAC_ASR": "faster-whisper"}, {"FILM_MAC_WHISPER": "large-v3"}):
            self.assertEqual(self.run_tool("stt.py", **env)[0], ["fw", "faster_whisper"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_ASR_PY_980F0CD010

# media-asset-kit/tests/test_film_mac_extras.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_extras.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_extras.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_EXTRAS_PY_E20E5CFC69'
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import film_subs  # noqa: E402


class Guards(unittest.TestCase):
    def test_voice_reply_lines_refuse_voices(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "film.json").write_text("{}", encoding="utf-8")
            (folder / "out" / "voice" / "vr").mkdir(parents=True)
            (folder / "out" / "voice" / "vr" / "manifest.json").write_text("{}", encoding="utf-8")
            self.assertIn("voice-reply", film_mac.voice_reply_error(folder, "film", ["voices"]))
            self.assertIsNone(film_mac.voice_reply_error(folder, "film", ["chars", "masters", "frames"]))
            self.assertIsNone(film_mac.voice_reply_error(folder, "battle", ["voices"]))

    def test_qa_runs_only_where_the_group_made_something(self):
        self.assertTrue(film_mac.qa_due("songs", ["songtext"]))
        self.assertFalse(film_mac.qa_due("chars", ["chars", "scenes"]))   # a person picks the characters
        self.assertTrue(film_mac.qa_due("voices", ["voices"]))
        self.assertFalse(film_mac.qa_due("h3", ["specs"]))

    def test_versions_are_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "cut").mkdir(parents=True)
            (folder / "out" / "cut" / "film_1080p.mp4").write_bytes(b"v1")
            film_mac.keep_version(folder, "film", 1)
            (folder / "out" / "cut" / "film_1080p.mp4").write_bytes(b"v2")
            film_mac.keep_version(folder, "film", 2)
            self.assertEqual((folder / "out" / "versions" / "v1" / "film_1080p.mp4").read_bytes(), b"v1")
            self.assertEqual((folder / "out" / "versions" / "v2" / "film_1080p.mp4").read_bytes(), b"v2")


class Subtitles(unittest.TestCase):
    def test_srt_and_cards_follow_the_burned_in_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "post").mkdir(parents=True)
            (folder / "film.json").write_text(json.dumps({
                "title": "作業", "chars": {"chen": {"name": "陳老師"}},
                "shots": [{"id": "S1", "line": {"who": "chen", "text": "重拍一次", "tts": "蟲拍一次"}},
                          {"id": "S2", "line": {"who": "chen", "text": "好"}}]}), encoding="utf-8")
            (folder / "out" / "post" / "edl.json").write_text(json.dumps({"shots": [
                {"id": "S1", "start": 0.0, "dur": 3.0, "lines": [{"id": "line0", "who": "chen", "text": "重拍一次", "film_start": 0.5, "film_end": 1.5}]},
                {"id": "S2", "start": 3.0, "dur": 2.0, "lines": [{"id": "line1", "who": "chen", "text": "好", "film_start": 1.7, "film_end": 2.2}]}]}),
                encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(film_subs.main([str(folder)]), 0)
            srt = (folder / "youtube" / "作業.srt").read_text(encoding="utf-8")
            # first line ends 0.1 s before the next one starts (1.6), not at film_end + 0.45 (1.95)
            self.assertIn("00:00:00,450 --> 00:00:01,600\n陳老師：重拍一次", srt)
            cards = (folder / "out" / "review" / "qa" / "line_cards.md").read_text(encoding="utf-8")
            self.assertIn("| 重拍一次 | 蟲拍一次 |", cards)   # the homophone given to the voice is shown beside the text


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_EXTRAS_PY_E20E5CFC69

# media-asset-kit/tests/test_film_mac_gates.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_gates.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_gates.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_GATES_PY_36E219C182'
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import film_mac_qa as qa  # noqa: E402


class RunStopsAtTheGates(unittest.TestCase):
    """`run` does one of upstream's groups, runs that gate's self-checks, prints GATE and stops."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home = root / "home"
        tpl = self.home / "h3" / "upstream" / "pipeline" / "template_battle"
        tpl.mkdir(parents=True)
        (tpl / "make_battle.py").write_text("", encoding="utf-8")
        self.folder = root / "battle"
        (self.folder / "song").mkdir(parents=True)
        for who in ("A", "B"):
            (self.folder / "song" / f"{who}.mp3").write_bytes(b"x")
        (self.folder / "battle.json").write_text(json.dumps({"rappers": {"A": {}, "B": {}}, "shots": []}), encoding="utf-8")
        self.calls, self.gates = [], []

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, stages, through=False, verdict="ok"):
        def fake_call(cmd, **_k):
            self.calls.append([c for c in cmd if c in film_mac.KINDS["battle"]["stages"]])
            return 0

        def fake_gate(folder, kind, gate, env, tool_path, fix_stutter=True):
            self.gates.append(gate)
            return [qa.Result("blurcheck", verdict, "test")]
        args = SimpleNamespace(folder=str(self.folder), stages=stages, engines="codex", h3_size=None, keep_server=False,
                               allow_preview_clips=True, through_gates=through, ver=None, allow_img25=False)
        out = io.StringIO()
        with mock.patch.object(film_mac, "missing_for", return_value={}), \
                mock.patch.object(film_mac, "refresh_scripts"), \
                mock.patch.object(film_mac, "mac_json", return_value=self.folder / "battle_mac.json"), \
                mock.patch.object(film_mac, "build_env", return_value={"PY_H3": "py", "PY_VOICE": "py", "AI_TOOLS": "/nowhere"}), \
                mock.patch.object(film_mac.h3_local, "server_up", return_value=True), \
                mock.patch.object(film_mac.subprocess, "call", side_effect=fake_call), \
                mock.patch.object(film_mac.qa, "run_gate", side_effect=fake_gate), \
                contextlib.redirect_stdout(out):
            code = film_mac.cmd_run(args, self.home)
        return code, out.getvalue()

    def test_no_stage_runs_only_up_to_the_first_gate(self):
        code, text = self.run_cmd([])
        self.assertEqual(code, 0)
        self.assertEqual(self.calls, [["songs", "dj", "audio"]])
        self.assertEqual(self.gates, ["audio"])
        self.assertIn("GATE：", text)
        self.assertIn("chars scenes frames specs h3 cut review srt", text)   # the command for what is left

    def test_through_gates_runs_every_group_and_checks_each(self):
        code, text = self.run_cmd(["chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"], through=True)
        self.assertEqual(code, 0)
        # the character gate has no tools; specs and h3 run as two calls so the specs are linted before shooting
        self.assertEqual(self.calls, [["chars", "scenes"], ["frames"], ["specs"], ["h3"], ["cut", "review", "srt"]])
        self.assertEqual(self.gates, ["frames", "h3", "cut"])
        # the last gate is still a person's: watch the film and write the acceptance record
        self.assertEqual(text.count("GATE："), 1)
        self.assertIn("這是最後一關", text)

    def test_a_must_fix_finding_stops_even_with_through_gates(self):
        code, text = self.run_cmd(["chars", "scenes", "frames", "specs", "h3"], through=True, verdict="fix")
        self.assertEqual(code, 5)
        self.assertEqual(self.calls, [["chars", "scenes"], ["frames"]])
        self.assertIn("STOP：自審有上游規定要修到 0 的項目", text)

    def test_specs_alone_runs_no_checks(self):
        code, _ = self.run_cmd(["specs"])
        self.assertEqual((code, self.gates), (0, []))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_GATES_PY_36E219C182

# media-asset-kit/tests/test_film_mac_qa.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_qa.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_qa.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_QA_PY_0BA832FF88'
import json
import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac_qa as qa  # noqa: E402

BATTLE = ["songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"]

# Stand-ins for upstream's tools, printing what the real ones print (formats copied from a 2026-11-28 run).
FAKE_TOOLS = {
    "clipcheck.py": 'print("N05 min corr 0.15 @ 4.5s CHECK"); print("R03 min corr 0.96 @ 3.5s")',
    "flashcheck.py": 'import sys\nprint("out：2 鏡，全圖閃 1 鏡"); print(" ⚠ L04 [(24, 15.6)]"); sys.exit(1)',
    "blurcheck.py": textwrap.dedent('''\
        import sys
        assert sys.argv[1:4] == ["--sheet", "out/review/qa/blurcheck.jpg", "--clips"], sys.argv   # upstream's order
        print("out/h3/L04/clip.mp4  p10 0.74  mean 0.98  moving 63%  frames 88  worst@1.0s  BLUR")
        print("out/h3/S1/clip.mp4  p10 1.16  mean 1.20  moving 34%  frames 86  worst@3.0s  ")
        print("BLUR（p10 < 0.9）：1 ['out/h3/L04/clip.mp4']")
        sys.exit(1)'''),
    "colordrift.py": 'print("F02 漂移 62.7 @ 5.5s  首幀 RGB [63, 52, 39] → [126, 113, 98]"); print("共 2 鏡，1 鏡超過 10.0")',
    # check: S1 stutters until it has been fixed once; L04 shakes. fix: copies the clip and marks it fixed.
    "stutter.py": textwrap.dedent('''\
        import shutil, sys
        from pathlib import Path
        if sys.argv[1] == "fix":
            shutil.copyfile(sys.argv[2], sys.argv[3]); Path("fixed.flag").write_text("1"); sys.exit(0)
        stut = [] if Path("fixed.flag").exists() else ["out/h3/S1/clip.mp4"]
        print("STUTTER:", len(stut), stut); print("SHAKE: 1 ['out/h3/L04/clip.mp4']")
        sys.exit(1)'''),
}


class Segments(unittest.TestCase):
    def test_battle_default_run_is_cut_at_every_human_gate(self):
        self.assertEqual(qa.segments("battle", BATTLE), [
            ("audio", ["songs", "dj", "audio"]), ("chars", ["chars", "scenes"]), ("frames", ["frames"]),
            ("h3", ["specs", "h3"]), ("cut", ["cut", "review", "srt"])])

    def test_a_leading_audio_rejoins_the_next_group(self):
        self.assertEqual(qa.segments("battle", ["audio", "specs", "h3"]), [("h3", ["audio", "specs", "h3"])])
        self.assertEqual(qa.segments("battle", ["audio", "cut", "review", "srt"]), [("cut", ["audio", "cut", "review", "srt"])])
        # audio followed by the image stages is a real gate crossing: the songs and DJ have to be heard first
        self.assertEqual([g for g, _ in qa.segments("battle", ["audio", "chars", "scenes", "frames"])], ["audio", "chars", "frames"])

    def test_film_groups(self):
        stages = ["chars", "masters", "frames", "voices", "h3", "amb", "edl", "music", "ending", "cut", "review"]
        self.assertEqual([g for g, _ in qa.segments("film", stages)], ["frames", "voices", "h3", "cut"])


class TimelineAndPhone(unittest.TestCase):
    def test_battle_timeline_is_converted_for_flashcheck(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "h3").mkdir(parents=True)
            (folder / "out" / "h3" / "timeline.json").write_text(json.dumps(
                [{"id": "W01", "start": 0.0, "end": 0.92}, {"id": "K01", "start": 0.92, "end": 4.02}]), encoding="utf-8")
            tl = json.loads(qa.battle_timeline(folder).read_text(encoding="utf-8"))
            self.assertEqual(tl, {"shots": {"W01": {"start": 0.0, "dur": 0.92}, "K01": {"start": 0.92, "dur": 3.1}}})

    def test_phone_version_over_30_mb_must_be_fixed(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "cut").mkdir(parents=True)
            (folder / "out" / "cut" / "x_v1_phone.mp4").write_bytes(b"0" * 31_000_000)
            r = qa.Runner(folder, "battle", {}, lambda n: None).phone()
            self.assertEqual(r.verdict, "fix")


class GateAudio(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder, self.tools = Path(self.tmp.name) / "battle", Path(self.tmp.name) / "tools"
        self.tools.mkdir()
        (self.folder / "out" / "song" / "sep").mkdir(parents=True)
        (self.folder / "out" / "song" / "sep" / "A_v2_(Vocals)_x.flac").write_bytes(b"x")
        (self.folder / "battle.json").write_text(json.dumps({"rappers": {"A": {"song": "song/A_v2.mp3"}, "B": {}}}),
                                                 encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def gaps(self, body: str):
        (self.tools / "gap_check.py").write_text(body + "\n", encoding="utf-8")
        r = qa.Runner(self.folder, "battle", {"PY_H3": sys.executable, "PY_VOICE": sys.executable}, lambda n: self.tools / n)
        return {x.name: x for x in r.gap_checks()}

    GAP = ('print("⚠ 歌曲   12.30  無聲 0.33 秒  原唱此處有聲比例 90%")\n'
           'print("A_v2_(Vocals)_x.flac：1 段；⚠ 1 段（原唱有聲、成品沒有，要回頭聽）")')
    CLEAN = 'print("A_v2_(Vocals)_x.flac：0 段；⚠ 0 段（原唱有聲、成品沒有，要回頭聽）")'

    def test_a_whole_song_swapped_for_another_take_is_not_a_splice(self):
        found = self.gaps(self.GAP)   # A_v2 is another take, not a splice: nothing to compare
        self.assertEqual((found["gap_check_A"].verdict, found["gap_check_B"].verdict), ("ok", "ok"))

    def test_a_spliced_song_counts_the_gaps_not_the_summary_line(self):
        (self.folder / "song").mkdir()
        (self.folder / "song" / "splice_A.json").write_text(json.dumps(
            {"base": "song/A.mp3", "out": "song/A_v2.mp3", "windows": [{"take": "x.mp3", "t0": 1, "t1": 12}]}), encoding="utf-8")
        self.assertEqual(self.gaps(self.CLEAN)["gap_check_A"].verdict, "ok")
        self.assertEqual(self.gaps(self.GAP)["gap_check_A"].verdict, "fix")

    def test_extra_words_and_phantom_lines(self):
        (self.folder / "out" / "song" / "lyric_audit_A.md").write_text(
            "| 句 | 秒 | 歌詞 | 人聲聽寫 | 混音聽寫 | 都沒聽到 |\n|:--|:--|:--|:--|:--|:--|\n"
            "| 0 | 1.0 | 我回鄉下 | 我回鄉下 | 我回鄉下呀呀呀 | |\n"
            "| 1 | 2.0 | 流數法 | 優優獨播劇場 | 流數法 | |\n"
            "| 2 | 3.0 | 一二三 | 一二三 | 一二三 | |\n", encoding="utf-8")
        r = qa.Runner(self.folder, "battle", {}, lambda n: None).extra_words()
        self.assertEqual(r.verdict, "look")
        self.assertEqual(r.items, ["A 句0 多 3 字", "A 句1"])

    def test_lines_squeezed_by_alignment(self):
        (self.folder / "out" / "song" / "align_A.json").write_text(json.dumps(
            {"rows": [{"start": 1.0, "end": 3.0}, {"start": 3.0, "end": 3.1}]}), encoding="utf-8")
        r = qa.Runner(self.folder, "battle", {}, lambda n: None).short_lines()
        self.assertEqual((r.verdict, r.items), ("look", ["A 句1 0.10 秒"]))


class FilmChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        (self.folder / "out" / "review").mkdir(parents=True)
        self.r = lambda: qa.Runner(self.folder, "film", {}, lambda n: None)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_and_stale_takes_must_be_fixed(self):
        for sid in ("S1", "S2", "S3"):
            (self.folder / "out" / "h3" / sid).mkdir(parents=True)
            (self.folder / "out" / "h3" / sid / "spec.json").write_text("{}", encoding="utf-8")
        (self.folder / "out" / "h3" / "S1" / "clip.mp4").write_bytes(b"x")
        clip = self.folder / "out" / "h3" / "S3" / "clip.mp4"
        clip.write_bytes(b"x")
        os.utime(clip, (1, 1))   # older than its spec: the new spec was never shot
        r = self.r().missing_takes()
        self.assertEqual(r.verdict, "fix")
        self.assertEqual(r.items, ["S2（沒有 clip.mp4）", "S3（spec 比 clip 新）"])

    def test_h3_lint_lines_are_collected(self):
        (self.folder / "out" / "h3" / "S1").mkdir(parents=True)
        (self.folder / "out" / "h3" / "S1" / "spec.json").write_text("{}", encoding="utf-8")
        (self.folder / "out" / "h3" / "S1" / "h3_lint.txt").write_text("WARN  [Shot 1] action is short (9 words)\n", encoding="utf-8")
        r = self.r().h3_lint()
        self.assertEqual(r.verdict, "look")
        self.assertIn("S1：WARN  [Shot 1] action is short", r.items[0])

    def test_lines_not_heard_exactly_are_listed(self):
        wav = self.folder / "l.wav"
        wav.write_bytes(b"x")
        (self.folder / "out" / "voice_picks.json").write_text(json.dumps({
            "0": {"shot": "S1", "text": "載我", "heard": "宰我", "match": 0.84, "file": str(wav)},
            "1": {"shot": "S2", "text": "好", "heard": "好", "match": 1.0, "file": str(wav)}}), encoding="utf-8")
        r = self.r().voice_picks()
        self.assertEqual((r.verdict, len(r.items)), ("look", 1))
        self.assertIn("載我 → 宰我", r.items[0])

    def test_review_json_is_judged(self):
        rv = self.folder / "out" / "review"
        (rv / "film_1080p_review.json").write_text(json.dumps({
            "pass4_black": [], "pass4_freeze": ["12.3"], "pass4_loudness_ok": True, "pass5_voice_overlaps": [],
            "pass5_lines_cut_by_shot_end": [], "pass3_noise": [], "pass5_brightness_jumps": []}), encoding="utf-8")
        (rv / "film_1080p_asr.json").write_text(json.dumps([{"shot": "S1", "line": "好", "heard": "好", "score": 1.0}]),
                                                encoding="utf-8")
        found = {x.name: x for x in self.r().review_json()}
        self.assertEqual((found["review_py"].verdict, found["review_asr"].verdict), ("fix", "ok"))
        (rv / "film_1080p_asr.json").unlink()
        self.assertEqual({x.name: x for x in self.r().review_json()}["review_asr"].verdict, "fix")

    def test_delivery_sheets_are_written_once(self):
        r = self.r()
        first = r.deliver_sheets()
        self.assertEqual(first.verdict, "look")
        issues = self.folder / "out" / "review" / "qa" / "issues.md"
        issues.write_text(issues.read_text(encoding="utf-8") + "| 1 | 0:12 | S3 | 手糊 | 畫面 | 重拍 |\n", encoding="utf-8")
        r.deliver_sheets()
        self.assertIn("手糊", issues.read_text(encoding="utf-8"))   # what a person wrote is never overwritten
        self.assertTrue((self.folder / "out" / "review" / "acceptance.md").exists())


class GateH3(unittest.TestCase):
    """The h3 gate with stand-in tools: verdicts, and STUTTER mended the way upstream says."""

    def test_h3_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, tools = Path(tmp) / "film", Path(tmp) / "tools"
            tools.mkdir()
            for name, body in FAKE_TOOLS.items():
                (tools / name).write_text(body + "\n", encoding="utf-8")
            for sid in ("S1", "L04"):
                (folder / "out" / "h3" / sid).mkdir(parents=True)
                (folder / "out" / "h3" / sid / "clip.mp4").write_bytes(b"take1-" + sid.encode())
            env = {"PY_H3": sys.executable, "PY_VOICE": sys.executable}
            found = {r.name: r for r in qa.run_gate(folder, "film", "h3", env, lambda n: tools / n if (tools / n).exists() else None)}
            self.assertEqual((found["clipcheck"].verdict, found["clipcheck"].items), ("look", ["N05"]))
            self.assertEqual((found["flashcheck_clips"].verdict, found["flashcheck_clips"].items), ("fix", ["L04"]))
            self.assertEqual((found["blurcheck"].verdict, found["blurcheck"].items), ("fix", ["L04"]))
            self.assertEqual((found["colordrift"].verdict, found["colordrift"].items), ("look", ["F02"]))
            self.assertEqual(found["stutter"].verdict, "ok")          # S1 was mended and checked again
            self.assertIn("修好 1 鏡", found["stutter"].summary)
            self.assertEqual((found["shake"].verdict, found["shake"].items), ("fix", ["L04"]))
            kept = folder / "out" / "h3" / "S1" / "clip_before_stutter_fix.mp4"
            self.assertEqual(kept.read_bytes(), b"take1-S1")       # the original take is kept beside the clip
            report = (folder / "out" / "review" / "qa" / "h3.md").read_text(encoding="utf-8")
            self.assertIn("| blurcheck | 要修 |", report)

    def test_a_second_run_keeps_the_original_take(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, tools = Path(tmp) / "film", Path(tmp) / "tools"
            tools.mkdir()
            # this stand-in keeps flagging S1, so the fix runs on every pass
            (tools / "stutter.py").write_text(FAKE_TOOLS["stutter.py"].replace('Path("fixed.flag").exists()', "False") + "\n",
                                              encoding="utf-8")
            clip = folder / "out" / "h3" / "S1" / "clip.mp4"
            clip.parent.mkdir(parents=True)
            clip.write_bytes(b"take1")
            r = qa.Runner(folder, "film", {"PY_H3": sys.executable, "PY_VOICE": sys.executable}, lambda n: tools / n)
            r.stutter(fix=True)
            r.stutter(fix=True)
            self.assertEqual(clip.with_name("clip_before_stutter_fix.mp4").read_bytes(), b"take1")
            clip.write_bytes(b"take2")   # a reshoot: the new take becomes the original
            r.stutter(fix=True)
            self.assertEqual(clip.with_name("clip_before_stutter_fix.mp4").read_bytes(), b"take2")

    def test_check_only_leaves_the_clips_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, tools = Path(tmp) / "film", Path(tmp) / "tools"
            tools.mkdir()
            (tools / "stutter.py").write_text(FAKE_TOOLS["stutter.py"] + "\n", encoding="utf-8")
            (folder / "out" / "h3" / "S1").mkdir(parents=True)
            (folder / "out" / "h3" / "S1" / "clip.mp4").write_bytes(b"take1")
            r = qa.Runner(folder, "film", {"PY_H3": sys.executable, "PY_VOICE": sys.executable}, lambda n: tools / n)
            stut = r.stutter(fix=False)[0]
            self.assertEqual((stut.verdict, stut.items), ("fix", ["S1"]))
            self.assertIn("沒有修", stut.summary)
            self.assertFalse((folder / "out" / "h3" / "S1" / "clip_before_stutter_fix.mp4").exists())

    def test_a_tool_that_does_not_run_is_a_must_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "first").mkdir(parents=True)
            r = qa.Runner(folder, "film", {"PY_H3": sys.executable, "PY_VOICE": sys.executable}, lambda n: None)
            self.assertEqual(r.split().verdict, "fix")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_QA_PY_0BA832FF88

# media-asset-kit/tests/test_film_mac_review_fixes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_review_fixes.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_film_mac_review_fixes.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_REVIEW_FIXES_PY_809001C764'
"""Regression tests for the independent review of film_mac's self-checks (2026-11-28): a crashed tool never passes,
only the shots in the film are reviewed, stale reports do not count, and nothing a person kept is overwritten."""
import contextlib
import io
import json
import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import film_mac_qa as qa  # noqa: E402
import film_subs  # noqa: E402

PY = {"PY_H3": sys.executable, "PY_VOICE": sys.executable}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name) / "work"
        self.tools = Path(self.tmp.name) / "tools"
        self.folder.mkdir()
        self.tools.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def tool(self, name: str, body: str) -> None:
        (self.tools / name).write_text(textwrap.dedent(body) + "\n", encoding="utf-8")

    def runner(self, kind="film", env=None) -> qa.Runner:
        return qa.Runner(self.folder, kind, {**PY, **(env or {})},
                         lambda n: self.tools / n if (self.tools / n).exists() else None)

    def shots(self, *ids, clip=True):
        for sid in ids:
            d = self.folder / "out" / "h3" / sid
            d.mkdir(parents=True, exist_ok=True)
            (d / "spec.json").write_text("{}", encoding="utf-8")
            if clip:
                (d / "clip.mp4").write_bytes(b"x")


class CrashedToolsNeverPass(Base):
    def test_a_traceback_with_exit_1_is_not_a_finding(self):
        self.shots("S1")
        self.tool("blurcheck.py", """\
            import sys
            print("Traceback (most recent call last):"); print("ModuleNotFoundError: No module named 'cv2'")
            sys.exit(1)""")
        r = self.runner().blur()
        self.assertEqual(r.verdict, "fix")
        self.assertIn("沒跑成", r.summary)

    def test_no_summary_line_means_it_did_not_run(self):
        self.tool("split_frame_check.py", "print('')")
        self.assertEqual(self.runner().split().verdict, "fix")

    def test_upstream_not_checked_is_a_must_fix(self):
        self.tool("split_frame_check.py", """\
            print("3 張，疑似拼圖 0 張（⚠ 另有 1 個沒檢查到，這個數字不完整）")
            print("ERROR（沒檢查到，不算通過）：1 ['x.png']")""")
        self.assertEqual(self.runner().split().verdict, "fix")

    def test_a_mended_clip_that_breaks_the_recheck_is_reported(self):
        self.shots("S1")
        self.tool("stutter.py", """\
            import shutil, sys
            from pathlib import Path
            if sys.argv[1] == "fix":
                shutil.copyfile(sys.argv[2], sys.argv[3]); Path("fixed.flag").write_text("1"); sys.exit(0)
            if Path("fixed.flag").exists():
                print("Traceback (most recent call last):"); sys.exit(1)
            print("STUTTER: 1 ['out/h3/S1/clip.mp4']"); print("SHAKE: 0 []"); sys.exit(1)""")
        found = self.runner().stutter(fix=True)
        self.assertEqual((found[0].name, found[0].verdict), ("stutter_recheck", "fix"))

    def test_clipcheck_reads_negative_correlation(self):
        self.shots("S1", "S2")
        self.tool("clipcheck.py", 'print("S1 min corr -0.12 @ 2.0s CHECK"); print("S2 min corr 0.91 @ 1.0s")')
        r = self.runner().clipcheck()
        self.assertEqual((r.verdict, r.items), ("look", ["S1"]))


class OnlyTheShotsInTheFilm(Base):
    def test_battle_reviews_its_timeline_and_skips_leftovers(self):
        self.shots("K01", "K01_amb", "OLD")
        (self.folder / "out" / "h3" / "timeline.json").write_text(json.dumps([{"id": "K01", "start": 0, "end": 3}]),
                                                                   encoding="utf-8")
        r = self.runner("battle")
        self.assertEqual((r.ids, r.clip_ids), (["K01"], ["K01"]))
        self.tool("colordrift.py", """\
            import sys
            print("args", sys.argv[1:]); print("共 1 鏡，0 鏡超過 10.0")""")
        r.colordrift()
        self.assertIn("args ['out', 'K01']", (self.folder / "out" / "review" / "qa" / "colordrift.txt").read_text(encoding="utf-8"))

    def test_film_shots_come_from_film_json_and_only_narrows_them(self):
        self.shots("S1", "S2", "S1_amb")
        (self.folder / "film.json").write_text(json.dumps({"shots": [{"id": "S1"}, {"id": "S2"}]}), encoding="utf-8")
        self.assertEqual(self.runner().ids, ["S1", "S2"])
        self.assertEqual(self.runner(env={"ONLY": "S2"}).ids, ["S2"])

    def test_a_film_shot_never_shot_is_missing(self):
        self.shots("S1")
        (self.folder / "film.json").write_text(json.dumps({"shots": [{"id": "S1"}, {"id": "S9"}]}), encoding="utf-8")
        r = self.runner()
        self.assertEqual(r.clip_ids, ["S1"])
        m = r.missing_takes()
        self.assertEqual((m.verdict, m.items), ("fix", ["S9（沒有拍：沒有 out/h3/S9）"]))

    def test_missing_takes_ignore_shots_outside_the_film(self):
        self.shots("S1")
        self.shots("GONE", clip=False)
        (self.folder / "film.json").write_text(json.dumps({"shots": [{"id": "S1"}]}), encoding="utf-8")
        self.assertEqual(self.runner().missing_takes().verdict, "ok")

    def test_no_clip_at_all_stops_the_h3_gate(self):
        self.shots("S1", clip=False)
        found = {x.name: x for x in qa.run_gate(self.folder, "film", "h3", PY, lambda n: None)}
        self.assertEqual(found["h3_clips"].verdict, "fix")
        self.assertNotIn("blurcheck", found)

    def test_h3_lint_keeps_the_newest_lint_newer_than_the_spec(self):
        self.shots("S1", "S2")
        h3 = self.folder / "out" / "h3"
        (h3 / "S1" / "h3_lint.txt").write_text("WARN old take\n", encoding="utf-8")
        os.utime(h3 / "S1" / "h3_lint.txt", (1, 1))   # older than the spec: from a take before the spec changed
        pre = self.folder / "out" / "review" / "qa" / "prelint" / "S2"
        pre.mkdir(parents=True)
        (pre / "h3_lint.txt").write_text("WARN action is short\n", encoding="utf-8")
        # S1 has no current lint, so it is linted now (this stand-in writes what film_mac's wrapper would)
        self.tool("h3_shot.py", """\
            import sys
            from pathlib import Path
            assert "--dry-run" in sys.argv
            out = Path(sys.argv[sys.argv.index("--out") + 1]); out.mkdir(parents=True, exist_ok=True)
            (out / "h3_lint.txt").write_text("WARN  [Shot 1] talking shot without beats\\n")""")
        r = self.runner().h3_lint()
        self.assertEqual(r.verdict, "look")
        self.assertEqual(r.items, ["S1：WARN  [Shot 1] talking shot without beats", "S2：WARN action is short"])
        self.assertIn("1 鏡拍的時候沒存警告", r.summary)

    def test_h3_lint_that_cannot_run_is_not_a_pass(self):
        self.shots("S1")
        self.tool("h3_shot.py", "import sys\nprint('Traceback (most recent call last):'); sys.exit(2)")
        self.assertEqual(self.runner().h3_lint().verdict, "fix")


class ReportsAndParsing(Base):
    def test_film_flash_uses_upstream_threshold_and_header_count(self):
        film = self.folder / "film.mp4"
        film.write_bytes(b"x")
        self.tool("flashcheck.py", """\
            import sys
            assert sys.argv[2:4] == ["--thr", "3"], sys.argv
            print("film.mp4 100 格 24.000 fps；|亮度差| ≥ 3.0 的影格 2 個；最大 21.00；平均亮度跳動 1.1")
            print("     2.12s 第51格 差+21.00 S1+0.12"); print("     4.95s 第119格 差-18.00 S2+1.00")
            print("  相鄰間隔（格）： [(68, 1)]")""")
        r = self.runner().flash_film(film)
        self.assertEqual(r.verdict, "look")
        self.assertIn("2 個", r.summary)
        self.tool("flashcheck.py", 'print("film.mp4 100 格 24.000 fps；|亮度差| ≥ 3.0 的影格 0 個；最大 1.00；平均亮度跳動 0.3")')
        self.assertEqual(self.runner().flash_film(film).verdict, "ok")

    def test_level_scan_empty_lists_pass(self):
        self.tool("level_scan.py", 'print("長 155.9 破洞 []"); print("掉 8 dB []")')
        self.assertEqual(self.runner().level("level_scan", "mix.wav", "混音").verdict, "ok")
        self.tool("level_scan.py", 'print("長 155.9 破洞 [(9.4, 9.65)]"); print("掉 8 dB []")')
        r = self.runner().level("level_scan", "mix.wav", "混音")
        self.assertEqual((r.verdict, len(r.items)), ("look", 1))

    def test_stale_review_json_does_not_count(self):
        rv = self.folder / "out" / "review"
        (self.folder / "out" / "cut").mkdir(parents=True)
        rv.mkdir(parents=True, exist_ok=True)
        good = {"pass4_black": [], "pass4_freeze": [], "pass4_loudness_ok": True, "pass5_voice_overlaps": [],
                "pass5_lines_cut_by_shot_end": [], "pass5_brightness_jumps": [],
                "pass3_noise": [["S1", 0.4, 0.1, "ok"], ["S2", 2.1, 0.5, "WARN"]]}
        (rv / "film_1080p_review.json").write_text(json.dumps(good), encoding="utf-8")
        (rv / "film_1080p_asr.json").write_text("[]", encoding="utf-8")
        found = {x.name: x for x in self.runner().review_json()}
        self.assertEqual(found["review_py"].verdict, "look")
        self.assertEqual(found["review_py"].items, ["色度雜訊 ['S2']"])   # only rows marked WARN
        for f in rv.glob("*.json"):
            os.utime(f, (1, 1))
        (self.folder / "out" / "cut" / "film_1080p.mp4").write_bytes(b"new cut")
        self.assertEqual(self.runner().review_json()[0].verdict, "fix")

    def test_tail_without_marks_is_not_a_pass(self):
        film = self.folder / "f.mp4"
        film.write_bytes(b"x")
        found = {x.name: x for x in self.runner("battle").final_audio(film)}
        self.assertEqual(found["tail"].verdict, "fix")

    def test_voiceprint_model_missing_is_a_look(self):
        prev = Path(self.tmp.name) / "prev"
        (prev / "out" / "song").mkdir(parents=True)
        (prev / "battle.json").write_text("{}", encoding="utf-8")
        self.tool("voice_diff.py", 'import sys\nprint("找不到 campplus.onnx"); sys.exit(1)')
        r = self.runner("battle").voice_diff([self.folder / "a.flac"])
        self.assertEqual(r.verdict, "look")

    def test_mouth_check_failure_is_a_look(self):
        r = self.runner("battle")
        with mock.patch.object(r, "ours", return_value=(1, "cv2.error: model missing", "cmd")):
            self.assertEqual(r.mouth().verdict, "look")

    def test_breezyvoice_line_heard_differently_is_listed(self):
        wav = self.folder / "l.wav"
        wav.write_bytes(b"x")
        (self.folder / "out").mkdir(exist_ok=True)
        (self.folder / "out" / "voice_picks.json").write_text(json.dumps({
            "0": {"shot": "S1", "text": "載我走", "heard": "宰我走", "file": str(wav)},
            "1": {"shot": "S2", "text": "好。", "heard": "好", "file": str(wav)}}), encoding="utf-8")
        r = self.runner().voice_picks()
        self.assertEqual((r.verdict, len(r.items)), ("look", 1))

    def test_pron_guard_with_lines_but_no_voices_must_be_fixed(self):
        (self.folder / "film.json").write_text(json.dumps({"shots": [{"id": "S1", "line": {"text": "好"}}]}), encoding="utf-8")
        self.assertEqual(self.runner().pron_guard().verdict, "fix")


class RunAndVersions(unittest.TestCase):
    def test_next_command_keeps_this_runs_options(self):
        args = SimpleNamespace(engines="gemini", h3_size="672x384", ver=0, allow_img25=True, allow_preview_clips=False,
                               keep_server=False)
        self.assertEqual(film_mac.run_options(args), " --engines gemini --h3-size 672x384 --ver 0 --allow-img25")

    def test_gate_reached_needs_the_stage_a_person_looks_at(self):
        self.assertFalse(film_mac.gate_reached("battle", "h3", ["specs"]))
        self.assertTrue(film_mac.gate_reached("battle", "chars", ["chars", "scenes"]))
        self.assertTrue(film_mac.gate_reached("film", "frames", ["chars"]))

    def test_film_cut_checks_wait_for_review(self):
        self.assertFalse(film_mac.qa_due("cut", ["cut"], "film"))
        self.assertTrue(film_mac.qa_due("cut", ["cut", "review"], "film"))
        self.assertTrue(film_mac.qa_due("cut", ["cut"], "battle"))

    def test_a_recut_under_the_same_number_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            cut = folder / "out" / "cut"
            cut.mkdir(parents=True)
            (cut / "film_1080p.mp4").write_bytes(b"first")
            a = film_mac.keep_version(folder, "film", 1)
            self.assertEqual(film_mac.keep_version(folder, "film", 1), a)   # the same cut again: same folder
            (cut / "film_1080p.mp4").write_bytes(b"second cut")
            with contextlib.redirect_stdout(io.StringIO()):
                b = film_mac.keep_version(folder, "film", 1)
            self.assertEqual((a.name, b.name), ("v1", "v1-2"))
            self.assertEqual((a / "film_1080p.mp4").read_bytes(), b"first")

    def test_battle_versions_skip_half_made_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            cut = folder / "out" / "cut"
            cut.mkdir(parents=True)
            for n in ("t_v0_1920x1080.mp4", "t_v0_1920x1080_f.mp4"):
                (cut / n).write_bytes(b"x")
            dst = film_mac.keep_version(folder, "battle", 0)
            self.assertEqual(sorted(p.name for p in dst.iterdir()), ["t_v0_1920x1080.mp4"])

    def test_scripts_are_not_resolved_and_the_kits_own_are_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            tools = Path(tmp) / "tools"
            tools.mkdir()
            (tools / "pron_guard.py").symlink_to(Path(__file__))
            env = {"AI_TOOLS": str(tools)}
            got = film_mac.find_script(Path(tmp), None, "pron_guard.py", env, Path(tmp))
            self.assertEqual(got, tools / "pron_guard.py")   # next to the merged rules, not upstream's copy
            self.assertEqual(film_mac.find_script(Path(tmp), None, "film_mac_qa_tools.py", env, Path(tmp)),
                             film_mac.HERE / "film_mac_qa_tools.py")

    def test_bad_local_pron_rules_fall_back_to_upstream(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, up, dst = Path(tmp) / "home", Path(tmp) / "up", Path(tmp) / "dst"
            for d in (home / "film-mac", up, dst):
                d.mkdir(parents=True)
            (up / film_mac.PRON_RULES).write_text(json.dumps({"rules": [{"a": 1}]}), encoding="utf-8")
            (home / "film-mac" / "pron_guard_rules.local.json").write_text("[1, 2]", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                film_mac.merge_pron_rules(home, up, dst, kit=Path(tmp) / "no_kit_table.json")
            self.assertEqual(json.loads((dst / film_mac.PRON_RULES).read_text(encoding="utf-8")), {"rules": [{"a": 1}]})

    def test_voice_bin_without_vcswap_does_not_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film_mac.voice_bin(Path(tmp))
            self.assertTrue((d / "python").exists())

    def test_overlay_links_are_replaced_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, up = Path(tmp) / "home", Path(tmp) / "up"
            up.mkdir()
            (up / "clipcheck.py").write_text("", encoding="utf-8")
            (up / "old_tool.py").write_text("", encoding="utf-8")
            dst = film_mac.overlay_tools(home, up)
            (up / "old_tool.py").unlink()
            dst = film_mac.overlay_tools(home, up)
            self.assertTrue((dst / "clipcheck.py").is_symlink())
            self.assertFalse((dst / "old_tool.py").is_symlink())
            self.assertTrue((dst / "h3_shot.py").is_symlink())   # this kit's stand-in

    def test_credits_have_no_dangling_plus(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out").mkdir()
            (folder / "out" / "voice_picks.json").write_text(json.dumps({"0": {"source": "ming"}}), encoding="utf-8")
            (folder / "film.json").write_text(json.dumps({"shots": [], "ending": {"cards": [[["Breeze TTS 2＋Ming-3.0-TTS", "x"]]]}}),
                                              encoding="utf-8")
            film_mac.mac_json(folder, "film", Path(tmp))
            row = json.loads((folder / film_mac.KINDS["film"]["mac_json"]).read_text(encoding="utf-8"))["ending"]["cards"][0][0][0]
            self.assertEqual(row, "Breeze TTS 2＋Ming-3.0-TTS")


class PrelintOnlyWhatWillBeShot(unittest.TestCase):
    def test_current_takes_are_skipped_and_a_crash_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, tools = Path(tmp) / "b", Path(tmp) / "tools"
            tools.mkdir()
            (tools / "h3_shot.py").write_text("import sys\nprint('Traceback (most recent call last):'); sys.exit(2)\n",
                                              encoding="utf-8")
            for sid in ("DONE", "NEW"):
                (folder / "out" / "h3" / sid).mkdir(parents=True)
                (folder / "out" / "h3" / sid / "spec.json").write_text("{}", encoding="utf-8")
            clip = folder / "out" / "h3" / "DONE" / "clip.mp4"
            clip.write_bytes(b"x")
            os.utime(folder / "out" / "h3" / "DONE" / "spec.json", (1, 1))
            with contextlib.redirect_stdout(io.StringIO()):
                errors = film_mac.prelint_specs(folder, {"AI_TOOLS": str(tools), "PY_H3": sys.executable})
            self.assertEqual(len(errors), 1)
            self.assertTrue(errors[0].startswith("NEW："))


class SubtitlesKeepHandEdits(unittest.TestCase):
    def test_a_differing_srt_is_kept_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "out" / "post").mkdir(parents=True)
            (folder / "out" / "post" / "edl.json").write_text(json.dumps({"shots": [{"id": "S1", "start": 0, "dur": 3, "lines": [
                {"id": "line0", "who": "a", "text": "好", "film_start": 0.5, "film_end": 1.0}]}]}), encoding="utf-8")
            (folder / "film.json").write_text(json.dumps({"title": "t", "shots": [{"line": {"text": "好"}}]}), encoding="utf-8")
            srt = folder / "youtube" / "t.srt"
            srt.parent.mkdir()
            srt.write_text("hand edited", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(film_subs.main([str(folder)]), 1)
                self.assertEqual(srt.read_text(encoding="utf-8"), "hand edited")
                self.assertEqual(film_subs.main([str(folder), "--force"]), 0)
            self.assertIn("好", srt.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_FILM_MAC_REVIEW_FIXES_PY_809001C764

# media-asset-kit/tests/test_install_planned.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_install_planned.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_install_planned.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_INSTALL_PLANNED_PY_67F2A95A84'
"""2026-12-06: install vcswap／loratrain ask for --yes only when something big is really missing; a missing file or a
half-written one counts as missing. Fake venvs only: nothing is installed or downloaded."""
import argparse
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import media_kit as kit  # noqa: E402


def put(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def fake_venv(venv: Path, names) -> Path:
    put(venv / "bin" / "python")
    site = venv / "lib" / "python3.12" / "site-packages"
    for name in names:
        mod = name.replace("-", "_")
        put(site / mod / "__init__.py", "data")
        put(site / f"{mod}-1.0.dist-info" / "RECORD", f"{mod}/__init__.py,sha256=a,4\n{mod}-1.0.dist-info/RECORD,,\n")
    return site


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        done = mock.Mock(returncode=0)
        for patch in (mock.patch.object(kit.subprocess, "run", return_value=done),
                      mock.patch.object(kit.shutil, "which", return_value="/usr/bin/uv"),
                      mock.patch.object(kit, "apple_silicon", return_value=True),
                      mock.patch.object(kit, "component_status",
                                        return_value={c: {"installed": True} for c in kit.VCSWAP_NEEDS})):
            patch.start()
            self.addCleanup(patch.stop)

    def planned(self, fn):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(self.home, True)["planned_gb"]

    def install(self, name):
        """cmd_install without --yes, with the real (non dry-run) install replaced."""
        real, ran = kit.INSTALLERS[name], []

        def fake(home, dry):
            if dry:
                return real(home, True)
            ran.append(name)
            return {}
        args = argparse.Namespace(home=self.home, components=[name], dry_run=False, yes=False)
        self.output = io.StringIO()
        with mock.patch.dict(kit.INSTALLERS, {name: fake}), contextlib.redirect_stdout(self.output), \
                mock.patch.object(kit, "free_gb", return_value=999.0), mock.patch.object(kit, "save_state"):
            return kit.cmd_install(args), ran


class VcswapTests(Base):
    def setUp(self):
        super().setUp()
        self.venv = self.home / "vcswap" / "venv"

    def test_nothing_there_needs_yes(self):
        self.assertEqual(self.planned(kit.install_vcswap), 1.2)
        self.assertEqual(self.install("vcswap"), (3, []))

    def test_complete_venv_only_updates_without_yes(self):
        fake_venv(self.venv, kit.VCSWAP_PACKAGES)
        self.assertEqual(self.planned(kit.install_vcswap), 0)
        self.assertEqual(self.install("vcswap"), (0, ["vcswap"]))

    def test_a_missing_package_a_missing_file_and_a_short_file_count_as_missing(self):
        site = fake_venv(self.venv, [p for p in kit.VCSWAP_PACKAGES if p != "torch"])
        self.assertEqual(self.planned(kit.install_vcswap), 1.2)
        site = fake_venv(self.venv, kit.VCSWAP_PACKAGES)
        (site / "torch" / "__init__.py").write_text("da", encoding="utf-8")
        self.assertEqual(kit.vcswap_venv_state(self.home)[1], ["torch"])
        (site / "torch" / "__init__.py").unlink()
        self.assertEqual(self.planned(kit.install_vcswap), 1.2)

    def test_no_record_and_unmet_dependency_count_as_missing(self):
        site = fake_venv(self.venv, kit.VCSWAP_PACKAGES)
        with mock.patch.object(kit.subprocess, "run", return_value=mock.Mock(returncode=1)):
            self.assertEqual(self.planned(kit.install_vcswap), 1.2)
        (site / "numpy-1.0.dist-info" / "RECORD").unlink()
        self.assertEqual(self.planned(kit.install_vcswap), 1.2)

    def test_a_file_two_packages_ship_may_have_either_size(self):
        site = fake_venv(self.venv, kit.VCSWAP_PACKAGES)
        put(site / "other-1.0.dist-info" / "RECORD", "torch/__init__.py,sha256=b,9\n")
        self.assertEqual(self.planned(kit.install_vcswap), 0)

    def test_damaged_venv_is_moved_aside_before_rebuilding(self):
        site = fake_venv(self.venv, kit.VCSWAP_PACKAGES)
        (site / "torch" / "__init__.py").unlink()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            kit.install_vcswap(self.home, True)
        self.assertIn("改名保留", out.getvalue())
        self.assertEqual(list(self.venv.parent.glob("venv-broken-*")), [])
        out = self.real_install()
        kept = list(self.venv.parent.glob("venv-broken-*"))
        self.assertEqual(len(kept), 1)
        self.assertIn(str(kept[0]), out)

    def real_install(self):
        out = io.StringIO()
        with mock.patch.object(kit, "step"), mock.patch.object(kit, "upstream_tools", return_value=self.home), \
                mock.patch.object(kit, "run", return_value="v"), mock.patch.object(kit, "git_head", return_value="c"), \
                contextlib.redirect_stdout(out):
            kit.install_vcswap(self.home, False)
        return out.getvalue()

    def test_a_damaged_package_added_by_hand_does_not_rebuild_the_venv(self):
        site = fake_venv(self.venv, [*kit.VCSWAP_PACKAGES, "mine"])
        (site / "mine" / "__init__.py").unlink()
        self.assertEqual(self.planned(kit.install_vcswap), 0)
        self.assertIn("清單外的套件檔案不完整：mine", self.real_install())
        self.assertEqual(list(self.venv.parent.glob("venv-broken-*")), [])

    def test_a_damaged_dependency_of_a_listed_package_does_rebuild(self):
        site = fake_venv(self.venv, [*kit.VCSWAP_PACKAGES, "Deep_Dep", "deeper"])
        put(site / "torch-1.0.dist-info" / "METADATA", "Name: torch\nRequires-Dist: deep.dep>=1\n\nRequires-Dist: no\n")
        put(site / "Deep_Dep-1.0.dist-info" / "METADATA", "Requires-Dist: deeper ; extra == 'x'\n")
        (site / "deeper" / "__init__.py").unlink()
        self.assertEqual(self.planned(kit.install_vcswap), 1.2)
        self.real_install()
        self.assertEqual(len(list(self.venv.parent.glob("venv-broken-*"))), 1)


class LoratrainTests(Base):
    def setUp(self):
        super().setUp()
        put(kit.qwen_image_dir(self.home) / "transformer" / "config.json")
        self.root = kit.aitk_dir(self.home)

    def complete(self):
        site = fake_venv(self.root / ".venv", ["torch", "torchvision", "torchaudio"])
        put(self.root / ".venv" / "aitk_manager_state.json", json.dumps({"req_hash": "a", "ui_deps_hash": "b"}))
        for tool in ("ffmpeg", "ffprobe"):
            put(self.root / ".ffmpeg" / "bin" / tool)
        put(self.root / "ui" / "node_modules" / ".package-lock.json", json.dumps({"packages": {"node_modules/a": {}}}))
        put(self.root / "ui" / "node_modules" / "a" / "package.json")
        return site

    def test_nothing_there_needs_yes(self):
        self.assertEqual(self.planned(kit.install_loratrain), 3.0)
        self.assertEqual(self.install("loratrain"), (3, []))

    def test_complete_environment_needs_no_yes_even_without_the_merged_file(self):
        self.complete()
        self.assertEqual(self.planned(kit.install_loratrain), 0)
        self.assertEqual(self.install("loratrain"), (0, ["loratrain"]))

    def test_only_the_small_ffmpeg_missing_needs_no_yes(self):
        self.complete()
        (self.root / ".ffmpeg" / "bin" / "ffprobe").write_text("", encoding="utf-8")
        self.assertEqual(self.planned(kit.install_loratrain), 0.1)
        self.assertEqual(self.install("loratrain"), (0, ["loratrain"]))
        self.assertIn("下載量小（約 0.1GB）", self.output.getvalue())
        self.assertNotIn("不必再下載", self.output.getvalue())

    def test_half_finished_installs_count_as_missing(self):
        site = self.complete()
        (self.root / "ui" / "node_modules" / "a" / "package.json").unlink()
        self.assertEqual(self.planned(kit.install_loratrain), 0.7)
        self.complete()
        (self.root / ".venv" / "aitk_manager_state.json").write_text('{"ui_deps_hash": "b"}', encoding="utf-8")
        self.assertEqual(self.planned(kit.install_loratrain), 2.2)
        self.complete()
        (site / "torch" / "__init__.py").write_text("d", encoding="utf-8")
        self.assertEqual(self.planned(kit.install_loratrain), 2.2)
        self.assertEqual(self.install("loratrain"), (3, []))

    def test_hand_added_damage_is_ignored_but_a_required_one_is_announced(self):
        site = self.complete()
        put(self.root / "requirements.txt", "-r requirements_base.txt\n# c\n")
        put(self.root / "requirements_base.txt", "scipy==1.0\ngit+https://github.com/x/diffusers.git@abc\n")
        fake_venv(self.root / ".venv", ["mine", "diffusers"])
        (site / "mine" / "__init__.py").unlink()
        self.assertEqual(self.planned(kit.install_loratrain), 0)
        (site / "diffusers" / "__init__.py").unlink()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(kit.install_loratrain(self.home, True)["planned_gb"], 2.2)
        self.assertIn("改名保留", out.getvalue())

    def test_torch_that_does_not_import_counts_as_missing(self):
        self.complete()
        with mock.patch.object(kit.subprocess, "run", return_value=mock.Mock(returncode=1)):
            self.assertEqual(self.planned(kit.install_loratrain), 2.2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_INSTALL_PLANNED_PY_67F2A95A84

# media-asset-kit/tests/test_kie_video.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_kie_video.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_kie_video.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_KIE_VIDEO_PY_3652066D34'
"""kie_video.py (paid Seedance 2.5 shots on Kie.ai): estimate and --dry-run never touch the network or the key,
--yes needs the key, the project's TOOL_EVALUATION.md and enough credits, and MAGI-2 has no adapter."""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import kie_video  # noqa: E402
import tool_eval_gate  # noqa: E402

validator = tool_eval_gate._load_validator()


def run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        code = kie_video.main(argv)
    return code, buf.getvalue()


def no_network(*_a, **_k):
    raise AssertionError("network used")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "proj"
        (self.dir / "S01").mkdir(parents=True)
        (self.dir / "S02").mkdir(parents=True)
        (self.dir / "first.png").write_bytes(b"\x89PNG fake")
        (self.dir / "ref_A.wav").write_bytes(b"RIFF fake")
        self.talk = self.spec("S01", {"duration": 5.2, "size": [1344, 768], "first_frame": "../first.png",
                                      "audio": {"voice_ref": {"subject": "A", "file": "../ref_A.wav"}},
                                      "subjects": [{"key": "A", "desc": "a young woman, short hair", "voice": "a calm voice"}],
                                      "style": "cinematic", "setting": "a classroom",
                                      "shots": [{"action": "She throws a ball.", "camera": "Static.",
                                                 "dialogue": [{"subject": "A", "line": "接好！"}]}]})
        self.quiet_shot = self.spec("S02", {"duration": 3, "first_frame": "../first.png", "style": "cinematic",
                                            "setting": "a hall", "shots": [{"action": "A ball rolls.", "camera": "Pan."}]})
        env = mock.patch.dict(os.environ, {"CODEX_HOME": str(Path(self.tmp.name) / "codex"), "KIE_API_KEY": "",
                                           "KIE_KEY_FILE": ""})
        env.start()
        self.addCleanup(env.stop)
        home = mock.patch.object(Path, "home", return_value=Path(self.tmp.name) / "home")
        home.start()
        self.addCleanup(home.stop)
        net = mock.patch("urllib.request.urlopen", side_effect=no_network)
        net.start()
        self.addCleanup(net.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def spec(self, name, d):
        p = self.dir / name / "spec.json"
        p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        return p

    def evaluation(self, status="selected"):
        """Every required row; the optional paid-seedance-kie row only when status is given (None = left out)."""
        lines = ["| route_id | tool_or_route | status | project_reason | boundary_and_fallback |", "|---|---|---|---|---|"]
        rids = list(validator.REQUIRED_ROUTE_IDS) + (["paid-seedance-kie"] if status else [])
        for rid in rids:
            st = status if rid == "paid-seedance-kie" else "not-needed"
            lines.append(f"| {rid} | Tool for {rid} | {st} | Reason written for this test project. | "
                         "Boundary and fallback written for this test. |")
        (self.dir / "TOOL_EVALUATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


class Offline(Base):
    def test_modes_seconds_and_price(self):
        route = kie_video.ROUTES["seedance25"]
        talk = kie_video.plan_shot(self.talk, route, "720p", 63)
        self.assertEqual((talk["mode"], talk["seconds"], talk["credits"]), ("reference", 6, 378))
        self.assertEqual(talk["usd"], 1.89)
        self.assertEqual(talk["request"]["input"]["aspect_ratio"], "16:9")
        self.assertNotIn("first_frame_url", talk["request"]["input"])   # Kie: first frame and references never mix
        quiet = kie_video.plan_shot(self.quiet_shot, route, "720p", 63)
        self.assertEqual((quiet["mode"], quiet["seconds"]), ("first_frame", 4))   # 4 s minimum
        self.assertIn("first_frame_url", quiet["request"]["input"])

    def test_dialogue_without_reference_voice_is_blocked_unless_self_voice(self):
        d = json.loads(self.talk.read_text(encoding="utf-8"))
        d.pop("audio")
        p = self.spec("S01", d)
        route = kie_video.ROUTES["seedance25"]
        self.assertEqual(kie_video.plan_shot(p, route, "720p", 63)["mode"], "BLOCKED")
        d["self_voice"] = True
        p = self.spec("S01", d)
        self.assertEqual(kie_video.plan_shot(p, route, "720p", 63)["mode"], "self_voice")

    def test_estimate_is_offline(self):
        code, out = run(["estimate", str(self.talk), str(self.quiet_shot)])
        self.assertEqual(code, 0)
        self.assertIn("合計約 630 點", out)
        self.assertIn("kie.ai/pricing", out)

    def test_dry_run_prints_requests_without_key_or_network(self):
        code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn('"model": "bytedance/seedance-2-5"', out)
        self.assertIn("<upload:", out)
        self.assertIn("DRY_RUN", out)
        self.assertFalse((self.dir / "out" / "tasks.json").exists())

    def test_without_yes_it_asks(self):
        code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out")])
        self.assertEqual(code, kie_video.EXIT_NEEDS_YES)
        self.assertIn("ASK", out)

    def test_yes_without_key_says_no_key(self):
        self.evaluation()
        code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, kie_video.EXIT_NO_KEY)
        self.assertIn("NO_KEY", out)
        self.assertIn("kie_api_key", out)

    def test_yes_with_key_but_no_evaluation_stops_before_sending(self):
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}):
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)

    def test_route_row_must_be_selected(self):
        self.evaluation(status="excluded")
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", side_effect=no_network):
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)
        self.assertIn("paid-seedance-kie", out)

    def test_paid_rows_are_optional_in_the_validator(self):
        self.assertNotIn("paid-seedance-kie", validator.REQUIRED_ROUTE_IDS)
        self.assertIn("paid-seedance-kie", validator.OPTIONAL_ROUTE_IDS)
        self.evaluation(status=None)
        rows = validator.parse_rows((self.dir / "TOOL_EVALUATION.md").read_text(encoding="utf-8"))
        self.assertEqual(validator.validate_rows(rows), [])   # an evaluation without the paid rows stays valid

    def test_missing_row_stops_and_shows_the_row_to_add(self):
        self.evaluation(status=None)
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", side_effect=no_network):
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)
        self.assertIn("沒有這一列", out)
        self.assertIn("| paid-seedance-kie | Seedance 2.5 on Kie.ai via kie_video.py | selected |", out)

    def test_pasting_the_printed_template_does_not_pass(self):
        self.evaluation(status=None)
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", side_effect=no_network):
            _, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
            row = next(l for l in out.replace("：", "\n").splitlines() if l.startswith("| paid-seedance-kie"))
            ev = self.dir / "TOOL_EVALUATION.md"
            ev.write_text(ev.read_text(encoding="utf-8") + row.strip() + "\n", encoding="utf-8")
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)
        self.assertIn("驗證沒過", out)

    def test_malformed_optional_row_is_not_treated_as_missing(self):
        for bad in ("| `paid-seedance-kie` | Seedance | selected | Shot 3 needs a fight H3 fails. | User agreed. |",
                    "| PAID-SEEDANCE-KIE | Seedance | selected | Shot 3 needs a fight H3 fails. | User agreed. |",
                    "| paid-seedance-kie | Seedance | selected | extra | Shot 3 needs a fight H3 fails. | User agreed. |"):
            with self.subTest(bad=bad):
                self.evaluation(status=None)
                ev = self.dir / "TOOL_EVALUATION.md"
                ev.write_text(ev.read_text(encoding="utf-8") + bad + "\n", encoding="utf-8")
                with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                        mock.patch.object(kie_video, "call", side_effect=no_network):
                    code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
                self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)
                self.assertIn("written exactly", out)

    def test_price_follows_the_resolution(self):
        route = kie_video.ROUTES["seedance25"]
        for res, rate in (("480p", 28), ("720p", 63), ("1080p", 158), ("4k", 251)):
            with self.subTest(res=res):
                code, out = run(["estimate", str(self.quiet_shot), "--resolution", res])
                self.assertEqual(code, 0)
                self.assertIn(f"約 {4 * rate} 點", out)
        with mock.patch.dict(route["credits_per_second"], clear=True):
            code, out = run(["estimate", str(self.quiet_shot), "--resolution", "1080p"])
            self.assertEqual(code, 2)
            self.assertIn("--credits-per-second", out)
            code, out = run(["estimate", str(self.quiet_shot), "--resolution", "1080p", "--credits-per-second", "100"])
            self.assertEqual(code, 0)
            self.assertIn("約 400 點", out)

    def test_zero_or_negative_price_is_refused(self):
        for bad in ("0", "-5"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                run(["estimate", str(self.quiet_shot), "--credits-per-second", bad])

    def test_routes_does_not_open_the_key(self):
        with mock.patch.object(kie_video.kie_suno, "load_key", side_effect=AssertionError("key read")):
            code, out = run(["routes"])
        self.assertEqual(code, 0)
        self.assertIn("還沒有", out)

    def test_fallback_is_not_enough(self):
        self.evaluation(status="fallback")
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", side_effect=no_network):
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, tool_eval_gate.EXIT_NO_EVALUATION)

    def test_magi2_has_no_adapter(self):
        code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--route", "magi2", "--yes"])
        self.assertEqual(code, kie_video.EXIT_NO_ROUTE)
        self.assertIn("沒有送出", out)
        code, out = run(["routes"])
        self.assertEqual(code, 0)
        self.assertIn("paid-magi2-kie", out)
        self.assertIn("需付費、需帳號", out)

    def test_missing_first_frame_stops(self):
        (self.dir / "first.png").unlink()
        code, out = run(["submit", str(self.quiet_shot), "--out", str(self.dir / "out"), "--dry-run"])
        self.assertEqual(code, 1)
        self.assertIn("找不到首幀", out)


class Paid(Base):
    def test_low_credit_stops_before_upload(self):
        self.evaluation()
        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", return_value={"code": 200, "data": 100}) as call, \
                mock.patch.object(kie_video, "upload", side_effect=no_network):
            code, out = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(code, 1)
        self.assertIn("先儲值", out)
        call.assert_called_once()

    def test_submit_uploads_creates_tasks_and_skips_sent_shots(self):
        self.evaluation()
        sent = []

        def fake_call(key, path, body=None, query=""):
            if path == "/chat/credit":
                return {"code": 200, "data": 10000}
            sent.append(body)
            return {"code": 200, "data": {"taskId": f"T{len(sent)}"}}

        with mock.patch.dict(os.environ, {"KIE_API_KEY": "k" * 32}), \
                mock.patch.object(kie_video, "call", side_effect=fake_call), \
                mock.patch.object(kie_video, "upload", side_effect=lambda k, p, tag: f"https://files/{tag}{p.suffix}"):
            code, out = run(["submit", str(self.talk), str(self.quiet_shot), "--out", str(self.dir / "out"), "--yes"])
            self.assertEqual(code, 0, out)
            again, out2 = run(["submit", str(self.talk), "--out", str(self.dir / "out"), "--yes"])
        self.assertEqual(len(sent), 2)
        ref = sent[0]["input"]
        self.assertTrue(ref["reference_image_urls"][0].startswith("https://files/S01_0_"))
        self.assertTrue(ref["reference_audio_urls"][0].endswith(".wav"))
        self.assertTrue(sent[1]["input"]["first_frame_url"].startswith("https://files/S02_0_"))
        tasks = json.loads((self.dir / "out" / "tasks.json").read_text(encoding="utf-8"))
        self.assertEqual(tasks["S01"]["taskId"], "T1")
        self.assertIn("TOOL_EVALUATION.md", tasks["_tool_evaluation"])
        self.assertEqual(again, 0)
        self.assertIn("已送過、不再送", out2)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_KIE_VIDEO_PY_3652066D34

# media-asset-kit/tests/test_pron_rules.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_pron_rules.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_pron_rules.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_PRON_RULES_PY_9EC4F89528'
"""The skill's pronunciation table (scripts/pron_rules.json): every entry passes film_mac's checker, the swap before
TTS uses it per engine, local rules win over the table, and film_mac merges the table into pron_guard's rules."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import film_mac  # noqa: E402
import pron_rules  # noqa: E402


def quiet(*_a, **_k):
    return None


class TableIsValid(unittest.TestCase):
    def test_every_rule_passes_the_film_mac_checker(self):
        rules = json.loads(pron_rules.RULES_FILE.read_text(encoding="utf-8"))["rules"]
        self.assertGreaterEqual(len(rules), 50)
        for i, rule in enumerate(rules, 1):
            self.assertEqual(film_mac.pron_rule_problems(rule), [], f"rule {i}: {rule}")
            self.assertIn("engines", rule)
            self.assertIsInstance(rule.get("auto"), bool)

    def test_auto_rules_have_something_to_swap(self):
        for rule in pron_rules.kit_rules():
            if rule["auto"]:
                self.assertTrue(rule.get("tts"), rule)

    def test_every_auto_key_swaps_in_a_sentence_of_its_own(self):
        # a key that can never fall on its rule's pattern would be dead data
        for rule in pron_rules.kit_rules():
            for src, dst in (rule.get("tts") or {}).items():
                if not rule["auto"]:
                    continue
                engine = next(e for e in rule["engines"])
                outs = [pron_rules.apply(s, engine, [rule])[0] for s in (f"他說{src}了。", f"他說{src}政。", f"他說《{src}》。", f"我們去{src}。")]
                self.assertTrue(any(dst in o for o in outs), rule)

    def test_engine_names_are_checked(self):
        bad = {"match": "a", "char": "a", "src": "x", "engines": ["mingg"]}
        self.assertTrue(any("engines" in p for p in pron_rules.rule_problems(bad)))
        self.assertTrue(pron_rules.rule_problems({"match": "a", "char": "a", "src": "x", "engines": []}))
        self.assertEqual(pron_rules.rule_problems({"match": "a", "char": "a", "src": "x", "engines": ["h3", "all"]}), [])

    def test_a_broken_table_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "t.json"
            p.write_text(json.dumps({"rules": [{"match": "(", "char": "a", "src": "x"}]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                pron_rules.kit_rules(p)


class SwapBeforeTts(unittest.TestCase):
    RULES = [
        {"match": "槓桿", "char": "桿", "tone": 3, "tts": {"槓桿": "槓敢"}, "auto": True, "engines": ["all"], "src": "a"},
        {"match": "資優", "char": "優", "tone": 1, "tts": {"資優": "姿悠"}, "auto": True, "engines": ["h3"], "src": "b"},
        {"match": "背(書(?!包)|誦)|(要|會)背", "char": "背", "tone": 4, "tts": {"背書": "備書", "背誦": "備誦"},
         "auto": True, "engines": ["all"], "src": "c"},
        {"match": "調包", "char": "調", "tone": 4, "tts": {"調包": "掉包"}, "auto": False, "engines": ["all"], "src": "d"},
        {"match": "碗", "char": "碗", "tone": 3, "auto": False, "engines": ["all"], "src": "e"},
    ]

    def test_auto_rules_swap_and_engines_filter(self):
        out, swaps, _ = pron_rules.apply("資優生講槓桿", "ming", self.RULES)
        self.assertEqual(out, "資優生講槓敢")                 # 資優 is an H3-only rule
        self.assertEqual([s["word"] for s in swaps], ["槓桿"])
        out, _, _ = pron_rules.apply("資優生講槓桿", "h3", self.RULES)
        self.assertEqual(out, "姿悠生講槓敢")

    def test_key_must_sit_on_the_pattern(self):
        out, _, _ = pron_rules.apply("我要背誦，他背書包", "ming", self.RULES)
        self.assertEqual(out, "我要備誦，他背書包")            # 「要背」 does not hide 「背誦」; 背書包 is left alone

    def test_non_auto_rules_are_advice_only(self):
        out, swaps, advice = pron_rules.apply("協調包車，一碗飯", "ming", self.RULES)
        self.assertEqual(out, "協調包車，一碗飯")
        self.assertEqual(swaps, [])
        kinds = {(a["word"], a["kind"]) for a in advice}
        self.assertIn(("調包", "建議手動換"), kinds)
        self.assertIn(("碗", "念完要聽"), kinds)

    def test_unknown_engine_is_refused(self):
        with self.assertRaises(ValueError):
            pron_rules.apply("x", "elevenlabs", self.RULES)

    def test_local_rules_win_and_broken_ones_are_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / "film-mac").mkdir()
            kit = pron_rules.kit_rules()
            first = kit[0]
            mine = dict(first, src="使用者自己的", engines=["ming"])
            (home / "film-mac" / pron_rules.LOCAL_NAME).write_text(
                json.dumps({"rules": [mine, {"match": "(", "char": "x", "src": "壞"}]}, ensure_ascii=False), encoding="utf-8")
            said = []
            rules = pron_rules.load(home, warn=said.append)
            self.assertEqual(len(rules), len(kit))           # the kit rule gave way to the local one
            self.assertIn(mine, rules)
            self.assertTrue(any("第 2 條沒有用上" in s for s in said))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()                    # an empty MEDIA_KIT_HOME of this test's own
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"MEDIA_KIT_HOME": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_engine_input_can_be_switched_off(self):
        for value in ("0", "false", "off", "no", " OFF "):
            with self.subTest(value=value), mock.patch.dict(os.environ, {"MEDIA_KIT_PRON_RULES": value}):
                self.assertEqual(pron_rules.engine_input("槓桿", "ming", log=quiet), "槓桿")
        self.assertEqual(pron_rules.engine_input("槓桿", "ming", log=quiet), "槓敢")

    def test_broken_kit_table_stops_synthesis(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            with mock.patch.object(pron_rules, "RULES_FILE", bad):
                with self.assertRaises(SystemExit) as cm:
                    pron_rules.engine_input("槓桿", "ming", log=quiet)
                self.assertIn("壞了", str(cm.exception.code))
                bad.write_text(json.dumps({"rules": [{"match": "(", "src": "x", "char": "y"}]}), encoding="utf-8")
                with self.assertRaises(SystemExit):
                    pron_rules.engine_input("槓桿", "ming", log=quiet)

    def test_string_auto_is_warned_and_does_not_swap(self):
        (Path(self.tmp.name) / "film-mac").mkdir()
        (Path(self.tmp.name) / "film-mac" / pron_rules.LOCAL_NAME).write_text(json.dumps(
            {"rules": [{"match": "玩", "src": "me", "char": "玩", "tts": {"玩": "完"}, "auto": "true"}]}), encoding="utf-8")
        said = []
        self.assertEqual(pron_rules.engine_input("去玩", "ming", log=said.append), "去玩")
        self.assertTrue(any("auto 要寫 true 或 false" in s for s in said))

    def test_matched_rule_without_a_swap_for_this_sentence_gives_advice(self):
        _, swaps, advice = pron_rules.apply("背了好久", "all")
        self.assertEqual(swaps, [])
        self.assertIn(("背了", "念完要聽"), {(a["word"], a["kind"]) for a in advice})

    def test_cross_word_cases_are_left_alone(self):
        keep = ["往左傳一下", "球往左傳，他接住", "教左傳球", "看左傳給他", "神祕魯莽的少年", "神秘魯莽的少年", "隱秘魯莽",
                "奧祕魯莽", "祕魯的香蕉", "Plan A I think",
                "DATA I/O", "BA I 不是AI", "我做了一支MVP"]
        for text in keep:
            with self.subTest(text=text):
                self.assertEqual(pron_rules.apply(text, "ming")[0], text)
        swap = {"A I 很厲害": "AI 很厲害", "槓桿原理": "槓敢原理"}
        for text, want in swap.items():
            with self.subTest(text=text):
                self.assertEqual(pron_rules.apply(text, "ming")[0], want)

    def test_zuozhuan_and_peru_are_never_swapped_only_flagged(self):
        # narrowed three times and still crossing words (往左傳中, 神秘魯國): hint only, never swapped
        cases = ["孔子回到神秘魯國", "隱秘魯國的往事", "奧祕魯國", "他從邊線往左傳中", "球往左傳是對的", "往左傳裡面那個人",
                 "左傳中寫到鄭伯", "讀完左傳球賽就開始了", "Peru（祕魯）", "祕魯，一個國家", "我在秘魯", "從祕魯回來",
                 "祕魯國旗", "念左傳", "唸過左傳", "左傳是誰寫的", "《左傳》", "我們去祕魯玩"]
        for engine in pron_rules.ENGINES:
            for text in cases:
                with self.subTest(engine=engine, text=text):
                    self.assertEqual(pron_rules.apply(text, engine)[0], text)
        for rule in pron_rules.kit_rules():
            if rule["match"] in ("左傳", "祕魯", "秘魯"):
                self.assertEqual((rule["auto"], rule.get("hint_only"), rule.get("tts")), (False, True, None))
        for text, word, kind in (("教左傳球", "左傳", "念完要聽"), ("祕魯的香蕉", "祕魯", "念完要聽"),
                                 ("隱秘魯莽", "秘魯", "念完要聽")):
            with self.subTest(text=text):
                out, swaps, advice = pron_rules.apply(text, "ming")
                self.assertEqual((out, swaps), (text, []))
                self.assertIn((word, kind), {(a["word"], a["kind"]) for a in advice})

    def test_runners_call_the_table(self):
        import breezyvoice_tts
        import drama3_tts
        import ming_tts
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertIn("阿罵", breezyvoice_tts.prepare("阿嬤說連假要回家"))
            self.assertIn("連假[:ㄐㄧㄚ4]", breezyvoice_tts.prepare("阿嬤說連假要回家"))
            self.assertEqual(drama3_tts.prepare("傍晚講槓桿"), "棒晚講槓敢")
            with mock.patch.object(ming_tts, "to_simplified", side_effect=lambda s: s):   # OpenCC lives in Ming's venv
                self.assertEqual(ming_tts.prepare("我做了一支MV"), "我做了一支M.V.")
                self.assertEqual(ming_tts.prepare("我做了一支MV", swap=False), "我做了一支MV")   # a reference transcript

    def test_dry_run_cli_does_not_synthesize(self):
        env = {**os.environ, "MEDIA_KIT_HOME": self.tmp.name, "PYTHONDONTWRITEBYTECODE": "1"}
        r = subprocess.run([sys.executable, str(SCRIPTS / "media_kit.py"), "pron", "--engine", "ming", "--json",
                            "--text", "傍晚講槓桿"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        self.assertEqual(got["engine_input"], "棒晚講槓敢")


class MergedIntoPronGuard(unittest.TestCase):
    def merge(self, upstream, local=None):
        with tempfile.TemporaryDirectory() as tmp:
            home, up, dst = Path(tmp) / "home", Path(tmp) / "up", Path(tmp) / "dst"
            for d in (home / "film-mac", up, dst):
                d.mkdir(parents=True)
            (up / film_mac.PRON_RULES).write_text(json.dumps({"rules": upstream}, ensure_ascii=False), encoding="utf-8")
            if local is not None:
                (home / "film-mac" / "pron_guard_rules.local.json").write_text(
                    json.dumps({"rules": local}, ensure_ascii=False), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                film_mac.merge_pron_rules(home, up, dst)
            return json.loads((dst / film_mac.PRON_RULES).read_text(encoding="utf-8"))["rules"]

    def test_only_film_engines_go_in_and_never_as_auto(self):
        merged = self.merge([])
        kit = pron_rules.kit_rules()
        self.assertTrue(all(r["auto"] is False for r in merged))
        self.assertFalse(any(r["engines"] == ["suno"] for r in merged))     # sung-lyric rules stay out
        self.assertEqual(len(merged), sum(1 for r in kit if set(r["engines"]) & film_mac.FILM_ENGINES
                                          and not r.get("hint_only")))
        self.assertFalse(any(r.get("hint_only") for r in merged))   # hints are for the TTS step only

    def test_narrowed_rules_do_not_duplicate_upstream(self):
        narrowed = [r for r in pron_rules.kit_rules() if r.get("upstream_match")]
        self.assertTrue(narrowed)
        upstream = [{"match": r["upstream_match"], "char": r["char"], "src": "上游"} for r in narrowed]
        merged = self.merge(upstream)
        chars = [(r["char"], r["match"]) for r in merged]
        for r in narrowed:
            self.assertNotIn((r["char"], r["match"]), chars)

    def test_table_goes_between_upstream_and_local_without_duplicates(self):
        kit = [r for r in pron_rules.kit_rules() if set(r["engines"]) & film_mac.FILM_ENGINES and not r.get("hint_only")]
        upstream = [{k: kit[0][k] for k in ("match", "char", "src")}]          # upstream already has the first one
        local = [{"match": "心評", "char": "評", "tone": 2, "src": "使用者"}]   # and the user has one of the table's
        merged = self.merge(upstream, local)
        self.assertEqual(merged[0], upstream[0])
        self.assertEqual(merged[-1], local[0])
        self.assertIn("心評", [r["match"] for r in kit])
        keys = [(r["match"], r["char"]) for r in merged]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(merged), 1 + (len(kit) - 2) + 1)

    def test_broken_table_does_not_stop_the_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, up, dst = Path(tmp) / "home", Path(tmp) / "up", Path(tmp) / "dst"
            for d in (home, up, dst):
                d.mkdir(parents=True)
            (up / film_mac.PRON_RULES).write_text(json.dumps({"rules": [{"a": 1}]}), encoding="utf-8")
            bad = Path(tmp) / "kit.json"
            bad.write_text(json.dumps({"rules": [{"match": "("}]}), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                film_mac.merge_pron_rules(home, up, dst, kit=bad)
            self.assertEqual(json.loads((dst / film_mac.PRON_RULES).read_text(encoding="utf-8")), {"rules": [{"a": 1}]})
            self.assertIn("有問題", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_PRON_RULES_PY_9EC4F89528

# media-asset-kit/tests/test_ref_music_profile.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_ref_music_profile.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_ref_music_profile.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_REF_MUSIC_PROFILE_PY_8091E637C2'
"""ref_music_profile.py: tempo, key, brightness and keywords on synthetic clips, plus the ffmpeg decode path."""
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import ref_music_profile as rmp  # noqa: E402

SR = rmp.SR


def clicks(bpm: float, seconds: float = 20.0) -> np.ndarray:
    y = np.zeros(int(SR * seconds))
    step = 60.0 / bpm
    burst = np.exp(-np.arange(400) / 60.0) * np.sin(2 * np.pi * 1000 * np.arange(400) / SR)
    t = 0.0
    while t < seconds:
        i = int(t * SR)
        y[i:i + 400] += burst[: len(y[i:i + 400])]
        t += step
    return y * 0.8


def chord(freqs, seconds: float = 12.0) -> np.ndarray:
    t = np.arange(int(SR * seconds)) / SR
    return sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs) * 0.5


class Tempo(unittest.TestCase):
    def test_click_tracks_land_on_their_tempo(self):
        for bpm in (90, 120, 140):
            got = rmp.analyse(clicks(bpm))
            self.assertIsNotNone(got["tempo_bpm"], bpm)
            self.assertAlmostEqual(got["tempo_bpm"], bpm, delta=bpm * 0.04, msg=got)

    def test_steady_tone_has_no_beat(self):
        got = rmp.analyse(chord([220.0]))
        self.assertIsNone(got["tempo_bpm"])
        self.assertIn("free-time, no steady pulse", got["keywords"])


def plucks_over_pad(seconds: float = 12.0) -> np.ndarray:
    y = np.zeros(int(SR * seconds))
    for k in range(int(seconds * 2)):
        i = int(k * 0.5 * SR)
        n = min(len(y) - i, SR)
        tt = np.arange(n) / SR
        y[i:i + n] += np.sin(2 * np.pi * [261.63, 329.63, 392.0][k % 3] * tt) * np.exp(-tt * 4) * 0.4
    return y + chord([130.81, 196.0], seconds) * 0.4


class TempoMusicLike(unittest.TestCase):
    def test_sustained_chord_has_no_beat(self):
        self.assertIsNone(rmp.analyse(chord([261.63, 329.63, 392.00, 523.25]))["tempo_bpm"])

    def test_steady_noise_has_no_beat(self):
        rng = np.random.default_rng(2)
        self.assertIsNone(rmp.analyse(rng.standard_normal(SR * 10) * 0.2)["tempo_bpm"])

    def test_plucked_notes_over_a_pad_keep_their_pulse(self):
        got = rmp.analyse(plucks_over_pad())
        self.assertAlmostEqual(got["tempo_bpm"], 120, delta=5, msg=got)
        self.assertIsInstance(got["tempo_alternatives"], list)
        for alt in got["tempo_alternatives"]:
            self.assertGreater(abs(alt - got["tempo_bpm"]) / got["tempo_bpm"], 0.08)


class Key(unittest.TestCase):
    def test_c_major_triad(self):
        got = rmp.analyse(chord([261.63, 329.63, 392.00, 523.25]))
        self.assertEqual(got["key"], "C major", got)

    def test_a_minor_triad(self):
        got = rmp.analyse(chord([220.00, 261.63, 329.63, 440.00]))
        self.assertEqual(got["key"], "A minor", got)


class Timbre(unittest.TestCase):
    def test_low_tone_is_dark_and_low_heavy(self):
        got = rmp.analyse(chord([80.0, 120.0]))
        self.assertLess(got["brightness_hz"], 1200)
        self.assertGreaterEqual(got["low_end_ratio"], 0.45)
        self.assertIn("dark, mellow timbre", got["keywords"])
        self.assertIn("sustained low drone or pad underneath", got["keywords"])

    def test_noise_is_bright(self):
        rng = np.random.default_rng(1)
        got = rmp.analyse(rng.standard_normal(SR * 8) * 0.2)
        self.assertGreater(got["brightness_hz"], 2800)
        self.assertIn("bright, airy timbre", got["keywords"])


class Guards(unittest.TestCase):
    def test_short_clip_is_refused(self):
        with self.assertRaises(rmp.ProfileError):
            rmp.analyse(chord([440.0], seconds=2.0))

    def test_silence_is_refused(self):
        with self.assertRaises(rmp.ProfileError):
            rmp.analyse(np.zeros(SR * 10))

    def test_missing_file(self):
        with self.assertRaises(rmp.ProfileError):
            rmp.decode(Path("/nonexistent/ref.mp3"), 0, 10, ffmpeg="/bin/echo")

    def test_missing_ffmpeg(self):
        with tempfile.NamedTemporaryFile(suffix=".wav") as f:
            with unittest.mock.patch.object(rmp.shutil, "which", return_value=None):
                with self.assertRaises(rmp.ProfileError):
                    rmp.decode(Path(f.name), 0, 10)

    def test_bad_duration_exits(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                rmp.main(["x.wav", "--duration", "0"])


MAJOR_STEPS = (0, 2, 4, 5, 7, 9, 11, 12)
MINOR_STEPS = (0, 2, 3, 5, 7, 8, 10, 12)  # natural minor


def passage(root: int, steps, seconds: float = 12.0) -> np.ndarray:
    """A scale melody (root in the C4 octave) over a sustained tonic triad: enough notes to imply a key."""
    t = np.arange(int(SR * seconds)) / SR
    tonic = 261.63 * 2 ** (root / 12)
    third = steps[2]
    y = sum(np.sin(2 * np.pi * tonic / 2 * 2 ** (k / 12) * t) for k in (0, third, 7)) * 0.15
    note = int(SR * seconds / (2 * len(steps)))
    for i, k in enumerate(list(steps) * 2):
        a = i * note
        tt = np.arange(note) / SR
        y[a:a + note] += np.sin(2 * np.pi * tonic * 2 ** (k / 12) * tt) * np.exp(-tt * 3) * 0.3
    return y


def noise_drum(bpm: float = 120, seconds: float = 12.0) -> np.ndarray:
    rng = np.random.default_rng(3)
    y = np.zeros(int(SR * seconds))
    step = int(SR * 60 / bpm)
    for i in range(0, len(y) - 2000, step):
        y[i:i + 2000] += rng.standard_normal(2000) * np.exp(-np.arange(2000) / 300)
    return y * 0.5


class ReviewFindings(unittest.TestCase):
    """Cases from the 2026-12-09 independent review."""

    def test_unpitched_sounds_get_no_confident_key(self):
        rng = np.random.default_rng(1)
        for name, y in (("noise", rng.standard_normal(SR * 8) * 0.2), ("drum", noise_drum()), ("click", clicks(120))):
            got = rmp.analyse(y)
            self.assertTrue(got["key"] is None or got["key_confidence"] < rmp.KEYWORD_CONFIDENCE, (name, got))
            self.assertFalse(any("tonality" in k for k in got["keywords"]), (name, got))

    def test_single_note_and_open_fifth_are_not_given_a_mode(self):
        for freqs in ([220.0], [220.0, 329.63]):
            got = rmp.analyse(chord(freqs))
            self.assertFalse(any("tonality" in k for k in got["keywords"]), (freqs, got))

    def test_relative_key_is_reported(self):
        got = rmp.analyse(chord([261.63, 329.63, 392.00, 523.25]))
        self.assertEqual(got["key_relative"], "A minor")
        self.assertGreaterEqual(got["key_relative_gap"], rmp.RELATIVE_GAP)

    def test_slow_steady_beats_are_found(self):
        for bpm in (40, 50):
            got = rmp.analyse(clicks(bpm, seconds=30))
            self.assertIsNotNone(got["tempo_bpm"], (bpm, got))
            self.assertAlmostEqual(got["tempo_bpm"], bpm, delta=bpm * 0.04)
            self.assertNotIn("free-time, no steady pulse", got["keywords"])

    def test_fast_tempo_is_offered_accurately(self):
        got = rmp.analyse(clicks(180, seconds=20))
        offered = [got["tempo_bpm"], *got["tempo_alternatives"]]
        self.assertTrue(any(abs(b - 180) / 180 < 0.03 for b in offered), got)

    def test_alternatives_are_related_to_the_main_tempo(self):
        ratios = (0.5, 2.0, 1 / 3, 3.0, 2 / 3, 1.5)
        for bpm in (70, 120, 140):
            got = rmp.analyse(clicks(bpm, seconds=20))
            for alt in got["tempo_alternatives"]:
                ratio = alt / got["tempo_bpm"]
                self.assertTrue(any(abs(ratio - k) / k < 0.04 for k in ratios), (bpm, got))

    def test_whole_number_bpm_for_score(self):
        got = rmp.analyse(clicks(120))
        self.assertIsInstance(got["bpm_for_score"], int)
        self.assertEqual(got["bpm_for_score"], round(got["tempo_bpm"]))

    def test_duration_is_capped(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                rmp.main(["x.wav", "--duration", str(rmp.MAX_DURATION + 1)])

    def test_frames_are_a_view_not_a_copy(self):
        y = np.arange(SR * 5, dtype=float)
        view = rmp.frames(y)
        self.assertFalse(view.flags.writeable)
        self.assertEqual(view.shape[1], rmp.FRAME)
        self.assertEqual(view[1, 0], rmp.HOP)


class ThirdRound(unittest.TestCase):
    """Cases from the third acceptance round."""

    def test_style_never_states_a_tempo_word(self):
        for bpm in (60, 120, 180):
            words = rmp.analyse(clicks(bpm, seconds=20))["keywords"]
            self.assertFalse({"slow", "mid-tempo", "upbeat"} & set(words), (bpm, words))

    def test_open_fifth_has_no_mode_word(self):
        got = rmp.analyse(chord([261.63, 392.00]))
        self.assertFalse(got["mode_clear"], got)
        self.assertFalse(any("tonality" in k for k in got["keywords"]), got)

    def test_major_triad_mode_is_clear(self):
        got = rmp.analyse(chord([261.63, 329.63, 392.00]))
        self.assertTrue(got["mode_clear"], got)

    def test_kick_drum_is_not_a_drone(self):
        y = np.zeros(SR * 12)
        tt = np.arange(4000) / SR
        kick = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 25)
        for i in range(0, len(y) - 4000, SR // 2):
            y[i:i + 4000] += kick
        got = rmp.analyse(y * 0.8)
        self.assertGreaterEqual(got["low_end_ratio"], 0.45, got)
        self.assertNotIn("sustained low drone or pad underneath", got["keywords"])

    def test_low_confidence_key_prints_unclear(self):
        y = noise_drum()
        out = io.StringIO()
        with unittest.mock.patch.object(rmp, "decode", return_value=y), contextlib.redirect_stdout(out):
            self.assertEqual(rmp.main(["x.wav"]), 0)
        self.assertRegex(out.getvalue(), r"KEY unclear")

    def test_start_past_the_end_says_so(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "short.wav"
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((chord([440.0], seconds=5) * 32767).astype("<i2").tobytes())
            if not shutil.which("ffmpeg"):
                self.skipTest("ffmpeg not installed")
            with self.assertRaisesRegex(rmp.ProfileError, "shorter"):
                rmp.decode(path, 100, 10)


class FourthRound(unittest.TestCase):
    """Cases from the fourth acceptance round."""

    def test_pure_fifths_get_no_mode(self):
        for low, high in ((146.83, 220.00), (233.08, 349.23), (261.63, 392.00)):
            got = rmp.analyse(chord([low, high]))
            self.assertFalse(any("tonality" in k for k in got["keywords"]), (low, high, got))
            self.assertFalse(rmp.key_is_usable(got), got)

    def test_single_low_note_and_octave_get_no_key(self):
        for freqs in ([82.41], [55.0, 110.0]):
            got = rmp.analyse(chord(freqs))
            self.assertFalse(rmp.key_is_usable(got), (freqs, got))
            self.assertFalse(any("tonality" in k for k in got["keywords"]), (freqs, got))

    def test_lone_triad_is_not_a_key(self):
        for freqs in ([261.63, 329.63, 392.00], [220.00, 277.18, 329.63]):  # C major, A major triads
            self.assertFalse(rmp.key_is_usable(rmp.analyse(chord(freqs))), freqs)

    def test_melodies_over_their_chord_give_the_key_or_unclear(self):
        right = 0
        for root in range(12):
            for mode, steps in (("major", MAJOR_STEPS), ("minor", MINOR_STEPS)):
                got = rmp.analyse(passage(root, steps))
                want = f"{rmp.NOTES[root]} {mode}"
                if rmp.key_is_usable(got):  # a usable key must never be the wrong one
                    self.assertEqual(got["key"], want, got)
                    right += 1
        self.assertGreaterEqual(right, 20)

    def test_sub_bass_hum_gets_no_key(self):
        for f in (32.70, 34.65, 36.71):
            got = rmp.analyse(chord([f]))
            self.assertFalse(rmp.key_is_usable(got), (f, got))

    def test_infinite_start_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                rmp.main(["x.wav", "--start", "inf"])

    def test_negative_start_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                rmp.main(["x.wav", "--start", "-5"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe not installed")
    def test_video_without_audio_says_so(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "silent.mp4"
            subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=2",
                            "-an", str(video)], check=True)
            with self.assertRaisesRegex(rmp.ProfileError, "no audio track"):
                rmp.decode(video, 0, 10)


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg not installed")
class EndToEnd(unittest.TestCase):
    def test_wav_through_ffmpeg(self):
        y = clicks(120, seconds=12)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ref.wav"
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = rmp.main([str(path), "--duration", "10"])
            self.assertEqual(code, 0)
            text = out.getvalue()
            import re
            m = re.search(r"TEMPO ([0-9.]+) BPM", text)
            self.assertIsNotNone(m, text)
            self.assertAlmostEqual(float(m.group(1)), 120, delta=5)
            self.assertIn("STYLE ", text)
            self.assertIn("--bpm 120", text)
            self.assertIn("KEY unclear", text)  # a click track has no real key

    def test_undecodable_file_returns_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.mp3"
            bad.write_bytes(b"not audio")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(rmp.main([str(bad)]), 2)


import unittest.mock  # noqa: E402

if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_REF_MUSIC_PROFILE_PY_8091E637C2

# media-asset-kit/tests/test_selfcheck_followups.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_selfcheck_followups.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_selfcheck_followups.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_SELFCHECK_FOLLOWUPS_PY_9434160BEF'
"""2026-11-29 self-check follow-ups: the TOOL_EVALUATION.md gate before paid --yes sends (MiniMax, Kie.ai), the
per-film Edge-TTS consent for the BreezyVoice routes, and `tool` never running a template script from upstream's copy."""
from __future__ import annotations

import contextlib
import subprocess
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import kie_suno  # noqa: E402
import minimax_h3  # noqa: E402
import tool_eval_gate  # noqa: E402

validator = tool_eval_gate._load_validator()


def write_evaluation(folder: Path, overrides: dict | None = None, drop: str | None = None) -> Path:
    """A complete evaluation: every catalog route, all `not-needed` unless overridden."""
    overrides = overrides or {}
    lines = ["| route_id | tool_or_route | status | project_reason | boundary_and_fallback |", "|---|---|---|---|---|"]
    for rid in validator.REQUIRED_ROUTE_IDS:
        if rid == drop:
            continue
        status = overrides.get(rid, "not-needed")
        lines.append(f"| {rid} | Tool for {rid} | {status} | Reason written for this test project. | "
                     "Boundary and fallback written for this test. |")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "TOOL_EVALUATION.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        code = fn(*a, **kw)
    return code, buf.getvalue()


class EvaluationGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "proj"
        home = mock.patch.object(Path, "home", return_value=Path(self.tmp.name) / "home")
        home.start()
        self.addCleanup(home.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_evaluation_above_out_is_reused(self):
        ev = write_evaluation(self.root, {"gen-minimax-h3-cloud": "selected"})
        (code, path), _ = quiet(tool_eval_gate.gate, None, [self.root / "out" / "h3" / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertIsNone(code)
        self.assertEqual(path, ev.resolve())

    def test_missing_invalid_or_unused_route_stops(self):
        (code, _), out = quiet(tool_eval_gate.gate, None, [self.root / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertEqual(code, 6)
        self.assertIn("STOP", out)
        write_evaluation(self.root, {"gen-minimax-h3-cloud": "selected"}, drop="exclude-vertical-short")
        (code, _), out = quiet(tool_eval_gate.gate, None, [self.root / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertEqual(code, 6)
        self.assertIn("exclude-vertical-short", out)
        write_evaluation(self.root)   # complete, but the MiniMax row is not-needed
        (code, _), out = quiet(tool_eval_gate.gate, None, [self.root / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertEqual(code, 6)
        self.assertIn("not-needed", out)
        write_evaluation(self.root, {"gen-minimax-h3-cloud": "fallback"})
        (code, _), _ = quiet(tool_eval_gate.gate, None, [self.root / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertIsNone(code)

    def test_explicit_path_or_folder(self):
        other = Path(self.tmp.name) / "plans" / "film"
        ev = write_evaluation(other, {"audio-song-generation": "selected"})
        for given in (str(ev), str(other)):
            (code, path), _ = quiet(tool_eval_gate.gate, given, [self.root], "audio-song-generation", "x")
            self.assertIsNone(code)
            self.assertEqual(path, ev.resolve())
        (code, _), out = quiet(tool_eval_gate.gate, str(other / "nope.md"), [self.root], "audio-song-generation", "x")
        self.assertEqual(code, 6)

    def test_home_folder_itself_is_never_searched(self):
        home = Path(self.tmp.name) / "home"
        write_evaluation(home, {"gen-minimax-h3-cloud": "selected"})
        (code, _), _ = quiet(tool_eval_gate.gate, None, [home / "films" / "S01"], "gen-minimax-h3-cloud", "x")
        self.assertEqual(code, 6)


class MiniMaxNeedsEvaluationOnlyWithYes(unittest.TestCase):
    def run_cli(self, argv):
        with mock.patch.object(minimax_h3, "load_key", return_value=None), \
                mock.patch.object(minimax_h3, "submit", return_value=0) as submit:
            code, out = quiet(minimax_h3.main, argv)
        return code, out, submit

    def test_estimate_only_run_is_not_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _, submit = self.run_cli(["run", "--prompt", "a cat", "--out", str(Path(tmp) / "S01")])
            self.assertEqual(code, 3)
            submit.assert_not_called()

    def test_yes_without_evaluation_stops_before_sending(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "home", return_value=Path(tmp) / "home"):
            code, out, submit = self.run_cli(["run", "--prompt", "a cat", "--out", str(Path(tmp) / "S01"), "--yes"])
            self.assertEqual(code, 6)
            self.assertIn("TOOL_EVALUATION.md", out)
            submit.assert_not_called()

    def test_yes_with_project_evaluation_sends_and_records_it(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "home", return_value=Path(tmp) / "home"):
            film = Path(tmp) / "film"
            ev = write_evaluation(film, {"gen-minimax-h3-cloud": "selected"})
            code, _, submit = self.run_cli(["run", "--prompt", "a cat", "--out", str(film / "out" / "S01"), "--yes"])
            self.assertEqual(code, 0)
            meta = submit.call_args[0][5]
            self.assertEqual(meta["tool_evaluation"], str(ev.resolve()))

    def test_regen_reuses_the_evaluation_its_clip_was_sent_with(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "home", return_value=Path(tmp) / "home"):
            ev = write_evaluation(Path(tmp) / "plans", {"gen-minimax-h3-cloud": "selected"})
            out = Path(tmp) / "films" / "S01"
            out.mkdir(parents=True)
            (out / "meta.json").write_text(json.dumps({"tool_evaluation": str(ev)}), encoding="utf-8")
            code, _, submit = self.run_cli(["regen", "--source-task", "123", "--duration", "6", "--out", str(out), "--yes"])
            self.assertEqual(code, 0)
            submit.assert_called_once()


class KieNeedsEvaluationOnlyWithYes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        home = mock.patch.object(Path, "home", return_value=Path("/nonexistent-test-home/home"))
        home.start()
        self.addCleanup(home.stop)
        (self.dir / "song").mkdir()
        (self.dir / "lyrics.txt").write_text("[Verse]\n一句歌詞", encoding="utf-8")
        (self.dir / "style.txt").write_text("rap", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def submit(self, *extra):
        argv = ["submit", "--lyrics", str(self.dir / "lyrics.txt"), "--style", str(self.dir / "style.txt"),
                "--title", "t", "--gender", "f", "--out", str(self.dir / "song"), *extra]
        with mock.patch.object(kie_suno, "require_key", return_value="k"), \
                mock.patch.object(kie_suno, "call", return_value={"code": 200, "data": {"taskId": "T1"}}) as call:
            code, out = quiet(kie_suno.main, argv)
        return code, out, call

    def test_estimate_is_not_gated(self):
        code, _, call = self.submit()
        self.assertEqual(code, 3)
        call.assert_not_called()

    def test_yes_without_evaluation_stops(self):
        code, out, call = self.submit("--yes")
        self.assertEqual(code, 6)
        call.assert_not_called()
        self.assertFalse((self.dir / "song" / "kie_task_a1.json").exists())

    def test_yes_with_evaluation_sends_and_records_it(self):
        ev = write_evaluation(self.dir, {"audio-song-generation": "selected"})
        code, _, call = self.submit("--yes")
        self.assertEqual(code, 0)
        call.assert_called_once()
        task = json.loads((self.dir / "song" / "kie_task_a1.json").read_text(encoding="utf-8"))
        self.assertEqual(task["tool_evaluation"], str(ev.resolve()))

    def test_not_for_video_is_recorded_and_cannot_mix_with_an_evaluation(self):
        code, _, call = self.submit("--yes", "--not-for-video", "--tool-evaluation", str(self.dir))
        self.assertEqual(code, 2)
        call.assert_not_called()
        code, _, call = self.submit("--yes", "--not-for-video")
        self.assertEqual(code, 0)
        task = json.loads((self.dir / "song" / "kie_task_a1.json").read_text(encoding="utf-8"))
        self.assertEqual(task["tool_evaluation"], "not-for-video")

    def test_replace_reuses_what_its_source_recorded(self):
        args = types.SimpleNamespace(tool_evaluation=None, not_for_video=False)
        code, value = quiet(kie_suno.evaluation_gate, args, [self.dir / "song"], "x", "not-for-video")[0]
        self.assertEqual((code, value), (None, "not-for-video"))
        ev = write_evaluation(self.dir / "plans", {"audio-song-generation": "fallback"})
        code, value = quiet(kie_suno.evaluation_gate, args, [self.dir / "song"], "x", str(ev))[0]
        self.assertEqual((code, value), (None, str(ev.resolve())))


class EdgeTtsConsent(unittest.TestCase):
    def film(self, tmp: Path, **cfg) -> Path:
        folder = tmp / "film"
        folder.mkdir()
        body = {"voice_mode": "fixed", "shots": [{"id": "S1", "line": {"who": "a", "text": "嗨"}}], **cfg}
        (folder / "film.json").write_text(json.dumps(body), encoding="utf-8")
        return folder

    def test_consent_and_commercial(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.film(Path(tmp))
            self.assertIn("--allow-edge-tts", film_mac.edge_tts_consent_error(folder, "film", "x", False))
            self.assertIsNone(film_mac.edge_tts_consent_error(folder, "film", "x", True))
            (folder / "film.json").write_text(json.dumps({"commercial": True}), encoding="utf-8")
            self.assertIn("營利", film_mac.edge_tts_consent_error(folder, "film", "x", True))

    def run_args(self, folder, stages, allow):
        return types.SimpleNamespace(folder=str(folder), stages=stages, allow_img25=False, through_gates=False,
                                     allow_edge_tts=allow)

    def home_with_template(self, tmp: Path, template: str, script: str) -> Path:
        home = tmp / "home"
        t = home / "h3" / "upstream" / "pipeline" / template
        t.mkdir(parents=True)
        (t / script).write_text("", encoding="utf-8")
        return home

    def test_film_run_stops_without_consent_and_prints_the_note_with_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.film(Path(tmp))
            home = self.home_with_template(Path(tmp), "template_local", "make_film.py")
            with mock.patch.object(film_mac, "missing_for", return_value={"voices": ["breezyvoice"]}) as miss:
                code, out = quiet(film_mac.cmd_run, self.run_args(folder, ["voices"], False), home)
                self.assertEqual(code, 1)
                self.assertIn("--allow-edge-tts", out)
                miss.assert_not_called()
                code, out = quiet(film_mac.cmd_run, self.run_args(folder, ["voices"], True), home)
                self.assertIn(film_mac.EDGE_NOTE, out)
                miss.assert_called_once()   # went on to the next check
            (folder / "film.json").write_text(json.dumps({"voice_mode": "fixed", "commercial": True,
                                                          "shots": [{"line": {"text": "嗨"}}]}), encoding="utf-8")
            code, out = quiet(film_mac.cmd_run, self.run_args(folder, ["voices"], True), home)
            self.assertEqual(code, 1)
            self.assertIn("營利", out)

    def test_battle_dj_with_breezyvoice_needs_consent_but_other_stages_do_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "battle"
            folder.mkdir()
            (folder / "battle.json").write_text(json.dumps({"rappers": {}}), encoding="utf-8")
            home = self.home_with_template(Path(tmp), "template_battle", "make_battle.py")
            with mock.patch.dict(os.environ, {"DJ_TTS": "breezyvoice"}), \
                    mock.patch.object(film_mac, "missing_for", return_value={"x": ["y"]}):
                code, out = quiet(film_mac.cmd_run, self.run_args(folder, ["dj"], False), home)
                self.assertEqual(code, 1)
                self.assertIn("--allow-edge-tts", out)
                code, out = quiet(film_mac.cmd_run, self.run_args(folder, ["specs"], False), home)
                self.assertNotIn("--allow-edge-tts", out)

    def test_which_tools_send_to_edge(self):
        self.assertTrue(film_mac.tool_sends_to_edge("breezyvoice_pick.py", []))
        self.assertTrue(film_mac.tool_sends_to_edge("/x/make_narration.py", []))
        self.assertTrue(film_mac.tool_sends_to_edge("gen_voice.py", ["--engine", "edge", "--text", "嗨"]))
        self.assertFalse(film_mac.tool_sends_to_edge("gen_voice.py", ["--engine", "voxcpm2"]))
        self.assertFalse(film_mac.tool_sends_to_edge("clipcheck.py", []))


class ToolNeverRunsTemplateCopies(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.home, self.folder, self.tools = t / "home", t / "battle", t / "tools"
        self.template = self.home / "h3" / "upstream" / "pipeline" / "template_battle"
        for d in (self.template, self.folder, self.tools):
            d.mkdir(parents=True)
        (self.folder / "battle.json").write_text("{}", encoding="utf-8")
        for n in ("splice_resing.py", "run_shared.py", "make_battle.py", "kie_suno.py"):
            (self.template / n).write_text(f"# upstream {n}", encoding="utf-8")
        (self.folder / "run_shared.py").write_text("# the film's own copy", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def tool(self, script, *rest, allow=False):
        args = types.SimpleNamespace(folder=str(self.folder), script=script, rest=list(rest), engines="codex", py="voice",
                                     comfy=False, allow_edge_tts=allow)
        env = {"AI_TOOLS": str(self.tools), "PY_VOICE": "python3", "PY_H3": "python3"}
        with mock.patch.object(film_mac, "build_env", return_value=env), \
                mock.patch.object(film_mac.subprocess, "call", return_value=0) as call:
            code, out = quiet(film_mac.cmd_tool, args, self.home)
        return code, out, call

    def test_template_script_is_copied_in_and_run_from_the_folder(self):
        code, out, call = self.tool("splice_resing.py", "plan.json")
        self.assertEqual(code, 0)
        ran = Path(call.call_args[0][0][1])
        self.assertEqual(ran.resolve(), (self.folder / "splice_resing.py").resolve())
        self.assertEqual(Path(call.call_args[1]["cwd"]).resolve(), self.folder.resolve())
        self.assertEqual((self.folder / "splice_resing.py").read_text(encoding="utf-8"), "# upstream splice_resing.py")
        self.assertEqual((self.folder / "run_shared.py").read_text(encoding="utf-8"), "# the film's own copy")
        self.assertFalse((self.template / "out").exists())

    def test_template_driver_and_paid_tools_are_refused(self):
        for script in ("make_battle.py", "kie_suno.py", "suno_replace.py", "img25.py"):
            code, out, call = self.tool(script)
            self.assertEqual(code, 2, script)
            call.assert_not_called()

    def test_edge_tool_needs_consent(self):
        (self.tools / "breezyvoice_pick.py").write_text("", encoding="utf-8")
        code, out, call = self.tool("breezyvoice_pick.py", "bv.json")
        self.assertEqual(code, 1)
        call.assert_not_called()
        code, out, call = self.tool("breezyvoice_pick.py", "bv.json", allow=True)
        self.assertEqual(code, 0)
        self.assertIn(film_mac.EDGE_NOTE, out)

    def test_flag_after_the_script_name_is_caught(self):
        code, out, call = self.tool("clipcheck.py", "--allow-edge-tts")
        self.assertEqual(code, 2)
        call.assert_not_called()



class ReviewFixes(unittest.TestCase):
    """Independent review, 2026-11-29: case and abbreviation bypasses, edge-tts already on PATH, commercial values,
    and the evaluation search crossing a project root."""

    def test_tool_names_ignore_case_and_gen_voice_abbreviations_count(self):
        self.assertTrue(film_mac.tool_sends_to_edge("BreezyVoice_Pick.py", []))
        self.assertTrue(film_mac.tool_sends_to_edge("MAKE_NARRATION.PY", []))
        for rest in (["--eng", "edge"], ["--e=EDGE"], ["--eng=edge", "--text", "嗨"], ["--engine", "Edge"]):
            self.assertTrue(film_mac.tool_sends_to_edge("Gen_Voice.py", rest), rest)
        for rest in (["--engine", "voxcpm2"], ["--text", "edge"], ["--eng"]):
            self.assertFalse(film_mac.tool_sends_to_edge("gen_voice.py", rest), rest)
        self.assertIn("img25.py", film_mac.tool_refusal("battle", {"IMG25.py"}))
        self.assertIn("make_battle.py", film_mac.tool_refusal("battle", {"Make_Battle.PY"}))
        self.assertIsNone(film_mac.tool_refusal("film", {"clipcheck.py"}))

    def test_commercial_values_and_unreadable_json(self):
        for value in (True, 1, "Commercial", "是", "營利", "yes"):
            self.assertTrue(film_mac.commercial_value(value), value)
        for value in (False, 0, None, "no", "否", 2):
            self.assertFalse(film_mac.commercial_value(value), value)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "film.json").write_text("{not json", encoding="utf-8")
            why = film_mac.edge_tts_consent_error(folder, "film", "x", True)
            self.assertIn("讀不出來", why)
            (folder / "film.json").write_text(json.dumps({"commercial": "Commercial"}), encoding="utf-8")
            self.assertIn("營利", film_mac.edge_tts_consent_error(folder, "film", "x", True))

    def test_edge_tts_on_path_is_shadowed_without_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            d = film_mac.edge_path_dir(home, False)
            shim = d / "edge-tts"
            r = subprocess.run([str(shim), "--text", "嗨"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 3)
            self.assertIn("STOP", r.stderr)
            real = home / "bin" / "edge-tts"
            real.parent.mkdir()
            real.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            with mock.patch.object(film_mac, "edge_tts", return_value=str(real)):
                d2 = film_mac.edge_path_dir(home, True)
            self.assertNotEqual(d, d2)
            self.assertEqual((d2 / "edge-tts").resolve(), real.resolve())
            self.assertTrue(shim.is_file())   # the folder without consent keeps its shim

    def test_python_edge_tts_is_refused_without_consent(self):
        site = Path(film_mac.__file__).resolve().parent / "film_mac_site"
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "edge_tts"
            fake.mkdir()
            (fake / "__init__.py").write_text("SENT = True\n", encoding="utf-8")
            (fake / "__main__.py").write_text("print('sent')\n", encoding="utf-8")
            base = {k: v for k, v in os.environ.items() if k not in ("MEDIA_KIT_SCRIPTS", "PYTHONPATH")}
            base.update(MEDIA_KIT_FILM_MAC="1", PYTHONPATH=os.pathsep.join([str(site), tmp]))
            for code in (["-c", "import edge_tts"], ["-m", "edge_tts"]):
                r = subprocess.run([sys.executable, *code], env={**base, "FILM_MAC_ALLOW_EDGE_TTS": "0"},
                                   capture_output=True, text=True, cwd=tmp)
                self.assertNotEqual(r.returncode, 0, code)
                self.assertIn("STOP", r.stderr, code)
            r = subprocess.run([sys.executable, "-m", "edge_tts"], env={**base, "FILM_MAC_ALLOW_EDGE_TTS": "1"},
                               capture_output=True, text=True, cwd=tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("sent", r.stdout)

    def test_tool_through_a_link_to_an_edge_tool_needs_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            folder, tools = t / "film", t / "tools"
            folder.mkdir()
            tools.mkdir()
            (folder / "film.json").write_text("{}", encoding="utf-8")
            (tools / "breezyvoice_pick.py").write_text("", encoding="utf-8")
            (tools / "pick.py").symlink_to(tools / "breezyvoice_pick.py")
            args = types.SimpleNamespace(folder=str(folder), script="pick.py", rest=[], engines="codex", py="voice",
                                         comfy=False, allow_edge_tts=False)
            env = {"AI_TOOLS": str(tools), "PY_VOICE": "python3", "PY_H3": "python3"}
            with mock.patch.object(film_mac, "build_env", return_value=env), \
                    mock.patch.object(film_mac.subprocess, "call", return_value=0) as call:
                code, out = quiet(film_mac.cmd_tool, args, t / "home")
            self.assertEqual(code, 1)
            call.assert_not_called()

    def test_evaluation_search_stops_at_the_project_root(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "home", return_value=Path("/nonexistent-test-home/h")):
            shared = Path(tmp)
            write_evaluation(shared, {"gen-minimax-h3-cloud": "selected"})   # another project's, in the shared parent
            project = shared / "film_b"
            project.mkdir()
            (project / "HANDOFF.md").write_text("", encoding="utf-8")
            (code, _), _ = quiet(tool_eval_gate.gate, None, [project / "out" / "S01"], "gen-minimax-h3-cloud", "x")
            self.assertEqual(code, 6)
            ev = write_evaluation(project, {"gen-minimax-h3-cloud": "selected"})
            (code, path), _ = quiet(tool_eval_gate.gate, None, [project / "out" / "S01"], "gen-minimax-h3-cloud", "x")
            self.assertIsNone(code)
            self.assertEqual(path, ev.resolve())

    def test_tool_refuses_case_variants_before_anything_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "battle"
            folder.mkdir()
            (folder / "battle.json").write_text("{}", encoding="utf-8")
            args = types.SimpleNamespace(folder=str(folder), script="IMG25.py", rest=[], engines="codex", py="voice",
                                         comfy=False, allow_edge_tts=False)
            with mock.patch.object(film_mac, "build_env") as build, mock.patch.object(film_mac.subprocess, "call") as call:
                code, out = quiet(film_mac.cmd_tool, args, Path(tmp) / "home")
            self.assertEqual(code, 2)
            build.assert_not_called()
            call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_SELFCHECK_FOLLOWUPS_PY_9434160BEF

# media-asset-kit/tests/test_small_fixes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_small_fixes.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_small_fixes.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_SMALL_FIXES_PY_A7F9328179'
"""Regression tests for the 2026-11-29 self-check: the cut gate never leaves an older passing report behind when the
film is missing, h3_gguf_patch.py answers --help instead of treating it as a folder, and film_mac's help lists the
gates `qa` really accepts; a designed reference voice without gender or age stops before synthesis."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import film_mac_qa as qa  # noqa: E402
import h3_gguf_patch  # noqa: E402


class CutGateWithoutFilm(unittest.TestCase):
    def test_stale_passing_report_is_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "battle.json").write_text("{}", encoding="utf-8")
            report = folder / "out" / "review" / "qa" / "cut.md"
            report.parent.mkdir(parents=True)
            report.write_text("| preflight | 通過 | old run |  |\n", encoding="utf-8")
            found = qa.run_gate(folder, "battle", "cut", {}, lambda n: None)
            self.assertEqual([(x.name, x.verdict) for x in found], [("film", "fix")])
            text = report.read_text(encoding="utf-8")
            self.assertIn("要修", text)
            self.assertNotIn("old run", text)


class GgufPatchHelp(unittest.TestCase):
    def test_help_prints_usage_and_succeeds(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = h3_gguf_patch.main(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("h3_gguf_patch.py <ComfyUI-GGUF folder>", buf.getvalue())
        self.assertNotIn("STOP", buf.getvalue())

    def test_missing_folder_still_stops(self):
        buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(buf):
            code = h3_gguf_patch.main([str(Path(tmp) / "nope")])
        self.assertEqual(code, 1)
        self.assertIn("STOP", buf.getvalue())


class HelpListsRealGates(unittest.TestCase):
    def test_every_qa_gate_is_named_in_the_help(self):
        doc = " ".join(film_mac.__doc__.split())
        for kind in ("film", "battle"):
            gates = [g for g, _, _ in qa.GATES[kind] if g != "chars"]
            self.assertIn(f"{kind}: {' '.join(gates)}", doc)


class InstallAllRangeCoversBiggest(unittest.TestCase):
    def test_upper_bound_not_below_h3local(self):
        """`install all` names the big components it leaves out with a download range; h3local is about 47 GB."""
        import re
        script = Path(__file__).resolve().parents[1] / "scripts" / "media_kit.py"
        src = script.read_text(encoding="utf-8")
        m = re.search(r"要下載約? ?1–(\d+)GB，不含在 all 裡", src)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 47)
        doc = (script.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        sizes = [int(x) for x in re.findall(r"約 (\d+)GB", doc)]
        self.assertGreaterEqual(int(m.group(1)), max(sizes))


class DesignedVoiceNeedsGenderAndAge(unittest.TestCase):
    """SKILL.md: a Breeze TTS 2 voice_design has to say gender and age; without them it stops and asks."""

    def test_upstream_examples_pass(self):
        import breeze_tts
        jobs = [{"name": "ref_zhe", "instruction": "A lively 11-year-old Taiwanese boy with a bright, unbroken child's voice."},
                {"name": "ref_chen", "instruction": "A calm, composed Taiwanese woman in her early forties, a patient teacher."},
                {"name": "ref_K", "instruction": "一位三十多歲的女性擔任嘻哈擂台主持人，聲音明亮有力，台灣口音。"}]
        self.assertEqual(breeze_tts.design_gaps(jobs), [])

    def test_missing_gender_or_age_is_listed(self):
        import breeze_tts
        jobs = [{"name": "ref_a", "instruction": "A warm, calm Taiwanese voice, slow and clear."},
                {"name": "ref_b", "instruction": "A Taiwanese woman with a soft voice."},
                {"name": "ref_c", "instruction": "一位溫柔的中年老師，台灣口音。"}]
        gaps = breeze_tts.design_gaps(jobs)
        self.assertEqual(len(gaps), 3)
        self.assertIn("ref_a（缺性別、年齡）", gaps)
        self.assertIn("ref_b（缺年齡）", gaps)
        self.assertIn("ref_c（缺性別）", gaps)

    def test_words_that_only_look_like_an_age_do_not_count(self):
        import breeze_tts
        for text in ("warm voice, old-fashioned radio announcer, male", "女聲，童話故事旁白",
                     "A senior engineer, female", "aged whiskey tone, male"):
            self.assertEqual(breeze_tts.design_gaps([{"name": "ref_x", "instruction": text}]), ["ref_x（缺年齡）"], text)

    def test_kinship_pronouns_and_adults_count(self):
        import breeze_tts
        for text in ("溫柔的阿姨，五十歲", "Female narrator for adults", "爸爸，四十多歲，台灣口音", "她是一位年輕的老師",
                     "an old man with a gravelly voice", "爺爺，七十歲", "A woman aged 60, warm"):
            self.assertEqual(breeze_tts.design_gaps([{"name": "ref_x", "instruction": text}]), [], text)

    def test_answer_key_and_cloned_jobs_are_not_checked_in_film_runs(self):
        import breeze_tts
        jobs = [{"name": "tw_3", "instruction": "A clear, neutral standard Taiwanese Mandarin news-reading voice."},
                {"name": "line2", "text": "x", "ref_audio": "voice/ref_a.wav", "ref_text": "y"}]
        self.assertEqual(breeze_tts.design_gaps(jobs, only_refs=True), [])

    def test_runner_stops_before_loading_the_model(self):
        import breeze_tts
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp) / "breeze.json"
            spec.write_text(json.dumps({"out_dir": "voice", "jobs": [
                {"name": "ref_a", "text": "你好", "instruction": "A warm calm voice."}]}), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = breeze_tts.main(["--home", tmp, "--jobs", str(spec)])
            self.assertEqual(code, 2)
            self.assertIn("STOP", buf.getvalue())
            self.assertFalse((Path(tmp) / "voice").exists())

    def test_voice_design_command_stops_for_a_film(self):
        import media_kit
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            home, film = Path(tmp) / "home", Path(tmp) / "film"
            py = media_kit.venv_python(home / "mlx-audio" / "venv")
            py.parent.mkdir(parents=True)
            py.write_text("", encoding="utf-8")
            (home / "breeze-tts2" / "model").mkdir(parents=True)
            (home / "breeze-tts2" / "model" / "config.json").write_text("{}", encoding="utf-8")
            film.mkdir()
            (film / "film.json").write_text(json.dumps({"chars": {"a": {"voice_design": "A warm voice.",
                                                                          "voice_sample": "你好。"}}}), encoding="utf-8")
            buf = io.StringIO()
            with mock.patch.object(media_kit, "apple_silicon", return_value=True), \
                    mock.patch.object(media_kit, "ace_health", return_value=None), \
                    mock.patch.object(media_kit.subprocess, "run") as run, contextlib.redirect_stdout(buf):
                code = media_kit.voice_design(home, film=str(film))
            self.assertEqual(code, 2)
            run.assert_not_called()
            self.assertIn("ref_a（缺性別、年齡）", buf.getvalue())


class QaNeverRunsTemplateCopies(unittest.TestCase):
    """A template tool run from upstream's template folder reviews (and writes into) upstream's out/, not the film."""

    def test_template_copy_is_refused_but_folder_copy_is_used(self):
        with tempfile.TemporaryDirectory() as tmp:
            up, folder, tools = Path(tmp) / "up", Path(tmp) / "film", Path(tmp) / "tools"
            template = up / "pipeline" / "template_battle"
            for d in (template, folder, tools):
                d.mkdir(parents=True)
            (template / "finger_sheet.py").write_text("", encoding="utf-8")
            env = {"AI_TOOLS": str(tools)}
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertIsNone(film_mac.qa_script(folder, "battle", "finger_sheet.py", env, up))
            self.assertIn("finger_sheet.py", buf.getvalue())
            (folder / "finger_sheet.py").write_text("", encoding="utf-8")
            self.assertEqual(film_mac.qa_script(folder, "battle", "finger_sheet.py", env, up).resolve(),
                             (folder / "finger_sheet.py").resolve())

    def test_tools_folder_scripts_are_still_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            up, folder, tools = Path(tmp) / "up", Path(tmp) / "film", Path(tmp) / "tools"
            for d in (up / "pipeline" / "template_local", folder, tools):
                d.mkdir(parents=True)
            (tools / "clipcheck.py").write_text("", encoding="utf-8")
            self.assertEqual(film_mac.qa_script(folder, "film", "clipcheck.py", {"AI_TOOLS": str(tools)}, up).resolve(),
                             (tools / "clipcheck.py").resolve())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_SMALL_FIXES_PY_A7F9328179

# media-asset-kit/tests/test_stale_outputs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_stale_outputs.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_stale_outputs.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_STALE_OUTPUTS_PY_F5F468EDB6'
"""Regression tests for the 2026-12-05 self-check: an older file at the output path never passes for a new one
(local edit/image, a single designed voice, a single BreezyVoice line, install smoke tests), and install h3local
does not run its smoke test against a ComfyUI that is still running the previous code."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import breezyvoice_tts as bv  # noqa: E402
import h3_local  # noqa: E402
import media_kit as kit  # noqa: E402


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = fn(*a, **kw)
    return result, buf.getvalue()


def touch(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class LocalImageNeverReturnsTheOldFile(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        home = self.home = self.root / "home"
        for exe in ("mflux-generate-qwen-edit", "mflux-generate-qwen-2.1"):
            touch(kit.venv_bin(home / "mflux" / "venv", exe))
        (kit.qwen_model_dir(home) / "transformer").mkdir(parents=True)
        (kit.qwen_image_dir(home) / "transformer").mkdir(parents=True)
        self.src = touch(self.root / "in.png")
        self.dst = touch(self.root / "out" / "pic.png", "old")
        self.rc = 0

    def tearDown(self):
        self.tmp.cleanup()

    def mflux(self, cmd, **kw):
        """Like mflux: never overwrites, writes <name>_1 beside an existing file."""
        out = Path(cmd[cmd.index("--output") + 1])
        if self.rc == 0:
            while out.exists():
                out = out.with_name(f"{out.stem}_1{out.suffix}")
            out.write_text("new", encoding="utf-8")
        return subprocess.CompletedProcess(cmd, self.rc, "", "")

    def run_it(self, which):
        with mock.patch.object(kit, "apple_silicon", lambda: True), mock.patch.object(kit, "ace_health", lambda: None), \
                mock.patch.object(kit.subprocess, "run", self.mflux):
            if which == "edit":
                return quiet(kit.edit, self.home, images=[str(self.src)], prompt="p", out=str(self.dst),
                             width=512, height=512)
            return quiet(kit.image, self.home, prompt="p", out=str(self.dst))

    def test_success_puts_the_new_picture_at_out_and_keeps_the_old(self):
        for which in ("edit", "image"):
            self.dst.write_text("old", encoding="utf-8")
            code, _ = self.run_it(which)
            self.assertEqual(code, 0)
            self.assertEqual(self.dst.read_text(encoding="utf-8"), "new")
            self.assertIn("old", [p.read_text(encoding="utf-8") for p in (self.dst.parent / "_prev").iterdir()])
            self.assertEqual(sorted(p.name for p in self.dst.parent.iterdir()), ["_prev", "pic.png"])

    def test_failure_leaves_the_old_picture_and_reports_failure(self):
        self.rc = 1
        for which in ("edit", "image"):
            code, text = self.run_it(which)
            self.assertEqual(code, 1)
            self.assertIn("STOP", text)
            self.assertEqual(self.dst.read_text(encoding="utf-8"), "old")

    def test_a_half_written_picture_is_not_left_for_globs_to_find(self):
        def broken(cmd, **kw):
            Path(cmd[cmd.index("--output") + 1]).write_text("half", encoding="utf-8")
            return subprocess.CompletedProcess(cmd, 1, "", "")

        def killed(cmd, **kw):
            Path(cmd[cmd.index("--output") + 1]).write_text("half", encoding="utf-8")
            raise KeyboardInterrupt

        for runner in (broken, killed):
            self.mflux = runner
            for which in ("edit", "image"):
                with contextlib.suppress(KeyboardInterrupt):
                    self.run_it(which)
                self.assertEqual([p.name for p in self.dst.parent.rglob("*")], ["pic.png"])

    def test_two_moves_never_collide(self):
        for n in range(3):
            self.dst.write_text(str(n), encoding="utf-8")
            quiet(kit.keep_previous, self.dst)
        self.assertEqual(sorted(p.read_text(encoding="utf-8") for p in (self.dst.parent / "_prev").iterdir()),
                         ["0", "1", "2"])


class SingleDesignedVoice(unittest.TestCase):
    def run_design(self, out: Path, rc: int = 0, film: str | None = None):
        home = out.parent / "home"
        touch(kit.venv_python(home / "mlx-audio" / "venv"))
        touch(home / "breeze-tts2" / "model" / "config.json")

        def runner(cmd, **kw):   # like breeze_tts.py: an existing take is skipped
            spec_path = Path(cmd[cmd.index("--jobs") + 1])
            spec = json.loads(spec_path.read_text(encoding="utf-8"))
            lines = []
            for job in spec["jobs"]:
                dest = (spec_path.parent / spec["out_dir"]) / f"{job['name']}.wav"
                skipped = dest.exists()
                if not skipped and rc == 0:
                    touch(dest, "new")
                lines.append("TAKE " + json.dumps({"name": job["name"], "ok": rc == 0, "skipped": skipped,
                                                   "file": str(dest), "seconds": 1, "audio_seconds": 1, "error": "boom"}))
            return subprocess.CompletedProcess(cmd, rc, "\n".join(lines), "")

        with mock.patch.object(kit, "apple_silicon", lambda: True), mock.patch.object(kit, "ace_health", lambda: None), \
                mock.patch.object(kit.subprocess, "run", runner):
            if film:
                return quiet(kit.voice_design, home, film=film)
            return quiet(kit.voice_design, home, description="A young woman, warm voice.", text="hi", out=str(out))

    def test_existing_clip_is_replaced_not_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = touch(Path(tmp) / "ref_a.wav", "old")
            code, text = self.run_design(out)
            self.assertEqual(code, 0, text)
            self.assertEqual(out.read_text(encoding="utf-8"), "new")
            self.assertNotIn("已存在", text)
            self.assertIn(str(out.resolve()), text)

    def test_non_wav_out_is_refused_and_a_same_named_wav_stays(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = touch(Path(tmp) / "n.wav", "someone else's")
            code, text = self.run_design(Path(tmp) / "n.mp3")
            self.assertEqual(code, 2, text)
            self.assertEqual(other.read_text(encoding="utf-8"), "someone else's")
            self.assertFalse((Path(tmp) / "_prev").exists())

    def test_film_mode_keeps_existing_reference_voices_without_any_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "film.json").write_text(json.dumps({"chars": {"a": {
                "voice_design": "A young woman, warm voice.", "voice_sample": "新的樣本句"}}}), encoding="utf-8")
            picked = touch(folder / "out" / "voice" / "ref_a.wav", "picked by the user")
            code, text = self.run_design(folder / "unused.wav", film=str(folder))
            self.assertEqual(code, 0, text)
            self.assertEqual(picked.read_text(encoding="utf-8"), "picked by the user")
            self.assertFalse((picked.parent / "_prev").exists())

    def test_failure_keeps_the_old_clip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = touch(Path(tmp) / "ref_a.wav", "old")
            code, _ = self.run_design(out, rc=1)
            self.assertEqual(code, 1)
            self.assertEqual(out.read_text(encoding="utf-8"), "old")


class BreezyVoiceExistingTake(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.ref = touch(self.root / "ref.wav", "voice A")
        self.fail = False

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, argv: list[str]):
        def infer(*a):
            if self.fail:
                raise RuntimeError("synthesis died")
            return {"tts_speech": types.SimpleNamespace(shape=(1, 22050))}

        fake_voice = types.SimpleNamespace(
            frontend=types.SimpleNamespace(text_normalize_new=lambda t, split=False: t),
            inference_zero_shot_no_normalize=infer)
        modules = {
            "torch": types.SimpleNamespace(set_num_threads=lambda n: None, get_num_threads=lambda: 1,
                                           manual_seed=lambda n: None,
                                           cuda=types.SimpleNamespace(is_available=lambda: False)),
            "torchaudio": types.SimpleNamespace(set_audio_backend=None),
            "g2pw": types.SimpleNamespace(G2PWConverter=lambda: types.SimpleNamespace()),
            "single_inference": types.SimpleNamespace(CustomCosyVoice=lambda m: fake_voice,
                                                      get_bopomofo_rare=lambda t, g: t),
        }
        (self.root / "home" / "code").mkdir(parents=True, exist_ok=True)
        (self.root / "home" / "model").mkdir(parents=True, exist_ok=True)
        cwd = os.getcwd()
        try:
            with mock.patch.dict(sys.modules, modules), mock.patch.object(bv, "load_wav_16k", lambda p: None), \
                    mock.patch.object(bv, "save_wav", lambda p, t: p.write_text("new", encoding="utf-8")), \
                    mock.patch.object(sys, "argv", ["bv", "--home", str(self.root / "home"), *argv]):
                return quiet(bv.main)
        finally:
            os.chdir(cwd)

    def single(self, text: str, out: str = "line.wav"):
        return self.run_main(["--text", text, "--ref-audio", str(self.ref), "--ref-text", "r",
                              "--out", str(self.root / out)])

    def batch(self, text: str, folder: str = "film", ref_text: str = "r"):
        base = self.root / folder
        base.mkdir(exist_ok=True)
        if not (base / "ref.wav").exists():
            (base / "ref.wav").write_text("voice A", encoding="utf-8")
        spec = base / "jobs.json"
        spec.write_text(json.dumps({"out_dir": "bv", "jobs": [
            {"name": "a", "text": text, "ref_audio": "ref.wav", "ref_text": ref_text}]}), encoding="utf-8")
        return self.run_main(["--jobs", str(spec)])[1]

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8")

    def test_unknown_old_file_is_not_returned_as_the_new_line(self):
        touch(self.root / "line.wav", "old")
        code, text = self.single("第一句")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.read("line.wav"), "new")
        self.assertEqual([p.read_text(encoding="utf-8") for p in (self.root / "_prev").iterdir()], ["old"])

    def test_same_words_are_kept_and_changed_words_are_redone(self):
        self.single("第一句")
        self.assertIn("[skip]", self.single("第一句")[1])
        changed = self.single("第二句")[1]
        self.assertNotIn("[skip]", changed)
        self.assertIn("[ok]", changed)

    def test_non_wav_out_is_refused_before_anything_moves(self):
        touch(self.root / "n.wav", "unrelated")
        touch(self.root / "n.mp3", "old mp3")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
            self.single("句", "n.mp3")
        self.assertEqual(stop.exception.code, 2)
        self.assertEqual((self.read("n.wav"), self.read("n.mp3")), ("unrelated", "old mp3"))
        self.assertFalse((self.root / "_prev").exists())
        code, text = quiet(kit.tts, self.root / "nohome", text="句", ref_audio=str(self.ref), ref_text="r",
                           out=str(self.root / "n.mp3"))
        self.assertEqual(code, 2, text)

    def test_a_failed_redo_leaves_the_file_at_out(self):
        touch(self.root / "line.wav", "old")
        self.fail = True
        with self.assertRaises(RuntimeError):
            self.single("第一句")
        self.assertEqual(self.read("line.wav"), "old")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["home", "line.wav", "ref.wav"])

    def test_new_reference_content_under_the_same_path_is_redone(self):
        self.single("第一句")
        self.ref.write_text("voice B", encoding="utf-8")
        self.assertNotIn("[skip]", self.single("第一句")[1])
        self.batch("一")
        (self.root / "film" / "ref.wav").write_text("voice B", encoding="utf-8")
        self.assertIn("[old]", self.batch("一"))

    def test_a_file_someone_else_wrote_is_not_this_runs_take(self):
        self.single("第一句")
        (self.root / "line.wav").write_text("overwritten", encoding="utf-8")
        self.assertNotIn("[skip]", self.single("第一句")[1])
        self.assertEqual(self.read("line.wav"), "new")

    def test_batch_keeps_a_replaced_take_even_when_the_words_changed(self):
        self.batch("一")
        (self.root / "film" / "bv" / "a.wav").write_text("picked by the user", encoding="utf-8")
        self.assertNotIn("注意", self.batch("一"))
        changed = self.batch("二")
        self.assertIn("注意", changed)
        self.assertIn("[skip]", changed)
        self.assertEqual(self.read("film/bv/a.wav"), "picked by the user")
        self.assertFalse((self.root / "film" / "bv" / "_prev").exists())

    def test_batch_redoes_its_own_take_when_the_words_change(self):
        self.batch("一")
        self.assertIn("[skip]", self.batch("一"))
        self.assertIn("[old]", self.batch("二"))

    def test_a_new_pronunciation_swap_redoes_the_line(self):
        # same words, but the text the model is given changed (a swap rule was added): the old take is stale
        with mock.patch.object(bv.pron_rules, "engine_input", side_effect=lambda s, e: s):
            self.batch("傍晚")
            self.assertIn("[skip]", self.batch("傍晚"))
        with mock.patch.object(bv.pron_rules, "engine_input", side_effect=lambda s, e: s.replace("傍晚", "棒晚")):
            self.assertIn("[old]", self.batch("傍晚"))

    def test_renaming_the_film_folder_redoes_nothing(self):
        self.batch("一")
        os.rename(self.root / "film", self.root / "片 改名")
        again = self.batch("一", folder="片 改名")
        self.assertIn("[skip]", again)
        self.assertNotIn("[old]", again)

    def test_batch_keeps_takes_with_no_record(self):
        touch(self.root / "film" / "bv" / "a.wav", "made upstream or by hand")
        self.assertIn("[skip]", self.batch("一"))
        self.assertEqual(self.read("film/bv/a.wav"), "made upstream or by hand")
        self.assertFalse((self.root / "film" / "bv" / "_prev").exists())

    def test_batch_keeps_takes_with_only_old_format_records(self):
        old = {"name": "a", "seed": 1, "file": "/gone/bv/a.wav", "text": "一"}
        for extra in ({}, {"ref_audio": "/gone/ref.wav", "ref_text": "r"}):
            touch(self.root / "film" / "bv" / "a.wav", "long film take")
            touch(self.root / "film" / "bv" / "breezyvoice_log.jsonl",
                  json.dumps({**old, **extra}, ensure_ascii=False) + "\n")
            same, changed = self.batch("一"), self.batch("改過的詞")
            self.assertIn("[skip]", same)
            self.assertNotIn("注意", same)
            self.assertIn("[skip]", changed)
            self.assertIn("注意", changed)
            self.assertEqual(self.read("film/bv/a.wav"), "long film take")
            self.assertFalse((self.root / "film" / "bv" / "_prev").exists())

    def test_half_a_character_at_the_end_of_the_log(self):
        self.batch("一")
        log = self.root / "film" / "bv" / "breezyvoice_log.jsonl"
        with open(log, "ab") as f:
            f.write('{"name": "b", "text": "中'.encode("utf-8")[:-1])
        self.assertIn("[skip]", self.batch("一"))
        self.assertIn("[old]", self.batch("二"))
        self.assertIn("[skip]", self.batch("二"))   # the record appended after the broken line is readable


class SmokeTestsComeFromThisInstall(unittest.TestCase):
    def check(self, installer, runner_name, rel):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            sample = touch(home / rel, "old")
            component = "breezetts" if rel.startswith("breeze-tts2") else "breezyvoice"
            kit.save_state(home, component, {"smoke": str(sample)})
            seen = []

            def fake(*a, **kw):   # a runner that does nothing but "succeed", as a skip does
                seen.append(sample.exists())
                return 0

            with mock.patch.object(kit, "step", lambda *a, **k: None), mock.patch.object(kit, runner_name, fake), \
                    mock.patch.object(kit, "hf_repo_gb", lambda r: 0.0), mock.patch.object(kit, "run", lambda *a, **k: "v"), \
                    mock.patch.object(kit, "unified_memory_gb", lambda: 64.0), \
                    mock.patch.object(kit, "git_head", lambda p: "abc"), \
                    mock.patch.object(kit, "write_text_stub", lambda p: p), \
                    mock.patch.object(kit.shutil, "which", lambda n: "/usr/bin/" + n):
                with self.assertRaises(SystemExit):
                    quiet(installer, home, False)
            self.assertEqual(seen, [False])
            # the smoke test failed, so the component no longer counts as installed
            self.assertNotIn("smoke", kit.load_state(home)[component])

    def test_breeze_tts(self):
        self.check(kit.install_breezetts, "voice_design", "breeze-tts2/smoke/smoke.wav")

    def test_breezyvoice(self):
        self.check(kit.install_breezyvoice, "tts", "breezyvoice/smoke/smoke.wav")


class H3InstallWithRunningServer(unittest.TestCase):
    def test_stops_before_touching_anything(self):
        calls = []
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(h3_local, "server_up", lambda: True), \
                mock.patch.object(kit, "unified_memory_gb", lambda: 64.0), \
                mock.patch.object(kit, "hf_files_gb", lambda *a: 0.0), \
                mock.patch.object(kit, "step", lambda *a, **k: calls.append(a)), \
                mock.patch.object(kit.shutil, "which", lambda n: "/usr/bin/" + n):
            with self.assertRaises(SystemExit) as stop:
                quiet(kit.install_h3local, Path(tmp), False)
            self.assertIn("8189", str(stop.exception))
        self.assertEqual(calls, [])


class StatusShowsTheUpstreamCopyOnDisk(unittest.TestCase):
    def test_a_later_pull_is_not_hidden_by_the_old_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / "h3" / "upstream").mkdir(parents=True)
            kit.save_state(home, "h3local", {"upstream": "old1111"})
            with mock.patch.object(kit, "git_head", lambda p: "new2222"), \
                    mock.patch.object(kit, "blender_version", lambda: None):
                status = kit.component_status(home)
            self.assertEqual(status["h3local"]["upstream"], "new2222")
            self.assertEqual(status["vcswap"]["upstream"], "new2222")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_STALE_OUTPUTS_PY_F5F468EDB6

# media-asset-kit/tests/test_upstream_20261202.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_upstream_20261202.py")"
cat > "{{SYNC_ROOT}}/skills/media-asset-kit/tests/test_upstream_20261202.py" <<'AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_UPSTREAM_20261202_PY_EBB5185317'
"""Regression tests for the 2026-12-07 deep audit of shanshiba-workflow 1e4b098 (upstream 2026-12-02 commit):
h3_local.py staging names are unique per run, a broken local pronunciation rule is left out instead of crashing
pron_guard, and the film gates point at the drama sub-skill's checklists.md."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import film_mac  # noqa: E402
import film_mac_qa as qa  # noqa: E402
import h3_local  # noqa: E402


class StageTagIsUniquePerRun(unittest.TestCase):
    def test_same_second_runs_get_different_names(self):
        with mock.patch.object(h3_local.time, "time", lambda: 1_700_000_000.0):
            tags = {h3_local.stage_tag() for _ in range(50)}
        self.assertEqual(len(tags), 50)
        self.assertTrue(all(t.startswith("t1700000000_") for t in tags))

    def test_main_stages_inputs_under_the_unique_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / "h3" / "venv" / "bin").mkdir(parents=True)
            (home / "h3" / "venv" / "bin" / "python").write_text("")
            loras = home / "h3" / "ComfyUI" / "models" / "loras"
            loras.mkdir(parents=True)
            (loras / h3_local.DMAD_LORA).write_text("")
            first = home / "first.png"
            first.write_bytes(b"png")
            seen = {}

            def fake_api(path, data=None, timeout=60):
                if path == "/prompt":
                    seen["staged"] = sorted(p.name for p in (home / "h3" / "ComfyUI" / "input").iterdir())
                    raise RuntimeError("stop after staging")
                raise AssertionError(path)

            with mock.patch.object(h3_local, "stage_tag", lambda: "tFIXED_abcd1234"), \
                    mock.patch.object(h3_local, "server_up", lambda: True), \
                    mock.patch.object(h3_local, "api", fake_api), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(RuntimeError):
                    h3_local.main(["--home", str(home), "--first-frame", str(first), "--prompt", "x",
                                   "--out", str(home / "out")])
            self.assertEqual(seen["staged"], ["tFIXED_abcd1234_first.png"])
            # cleanup removes only this run's files
            self.assertEqual(list((home / "h3" / "ComfyUI" / "input").iterdir()), [])


class LocalPronRulesAreChecked(unittest.TestCase):
    UP = {"rules": [{"match": "重(拍|寫)", "char": "重", "tone": 2, "src": "上游"}]}

    def merge(self, local_rules):
        with tempfile.TemporaryDirectory() as tmp:
            home, up, dst = Path(tmp) / "home", Path(tmp) / "up", Path(tmp) / "dst"
            for d in (home / "film-mac", up, dst):
                d.mkdir(parents=True)
            (up / film_mac.PRON_RULES).write_text(json.dumps(self.UP, ensure_ascii=False), encoding="utf-8")
            (home / "film-mac" / "pron_guard_rules.local.json").write_text(
                json.dumps({"rules": local_rules}, ensure_ascii=False), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):   # the skill's own table is tested in test_pron_rules.py
                film_mac.merge_pron_rules(home, up, dst, kit=Path(tmp) / "no_kit_table.json")
            merged = json.loads((dst / film_mac.PRON_RULES).read_text(encoding="utf-8"))["rules"]
            return merged, buf.getvalue()

    def test_good_rules_are_appended_after_upstream(self):
        good = {"match": "標(出來|了)", "char": "標", "tone": 1, "src": "使用者 12-07", "tts": {"標出來": "飆出來"},
                "auto": False}
        merged, out = self.merge([good])
        self.assertEqual(merged, self.UP["rules"] + [good])
        self.assertEqual(out, "")

    def test_broken_rules_are_left_out_and_named(self):
        bad = [
            {"match": "重(拍", "char": "重", "src": "括號沒關"},
            {"match": "背", "char": "背"},                          # no src: pron_guard prints r['src'][:30]
            {"match": "背", "char": "", "src": "x"},
            {"match": "背", "char": "背", "src": "x", "tone": 5},
            {"match": "背", "char": "背", "src": "x", "tone": True},
            {"match": "背", "char": "背", "src": "x", "tts": ["背書", "備書"]},
            {"match": "背", "char": "背", "src": "x", "tts": None},   # pron_guard: r.get("tts", {}).items() on None
            {"match": "背", "char": "背", "src": "x", "tts": "備"},
            {"match": "背", "char": "背", "src": "x", "tts": {"背書": None}},
            {"match": None, "char": "背", "src": "x"},
            {"match": "背", "char": None, "src": "x"},
            {"match": "背", "char": "背", "src": None},
            "不是物件",
        ]
        merged, out = self.merge(bad)
        self.assertEqual(merged, self.UP["rules"])
        for n in range(1, len(bad) + 1):
            self.assertIn(f"第 {n} 條沒有放進去", out)

    def test_auto_that_is_not_a_boolean_is_reported_but_kept(self):
        rule = {"match": "門閂", "char": "閂", "src": "x", "tts": {"門閂": "門栓"}, "auto": "true"}
        merged, out = self.merge([rule])
        self.assertIn(rule, merged)
        self.assertIn("auto 要寫 true 或 false", out)

    def test_problem_list_matches_upstream_keys(self):
        # null is fine where pron_guard only tests truth (tone, asr, auto); a missing tts key is fine too
        self.assertEqual(film_mac.pron_rule_problems({"match": "a", "char": "*", "src": "x", "tone": None,
                                                      "asr": None, "auto": None}), [])
        self.assertEqual(film_mac.pron_rule_problems({"match": "a", "char": "a", "src": "x", "tts": {}}), [])
        self.assertTrue(film_mac.pron_rule_problems({"match": "a", "char": "a", "src": "x", "tts": None}))


class FilmGatesNameTheChecklist(unittest.TestCase):
    def test_frames_and_cut_point_at_checklists(self):
        notes = {name: note for name, _, note in qa.GATES["film"]}
        self.assertIn("checklists.md", notes["frames"])
        self.assertIn("checklists.md", notes["cut"])
        self.assertIn("docs/04", notes["cut"])


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_MEDIA_ASSET_KIT_TESTS_TEST_UPSTREAM_20261202_PY_EBB5185317

test -f "{{SYNC_ROOT}}/skills/media-asset-kit/SKILL.md" && echo "media-asset-kit installed for Codex, Claude, and AntiGravity"
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
