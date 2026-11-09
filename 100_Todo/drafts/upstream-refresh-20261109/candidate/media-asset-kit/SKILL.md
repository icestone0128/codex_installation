---
name: media-asset-kit
description: "觸發：找音效、分離人聲伴奏、AI 唱詞歌、MiniMax H3 雲端影片、BreezyVoice 台灣腔配音、Blender 預演。"
metadata:
  short-description: "CC0 音效、人聲分離、唱詞歌選路、H3 雲端影片、台灣腔配音、Blender"
  version: "0.4.2"
  last-updated: "2026-11-09"
---

# 影音素材工具箱

五個做影片、做聲音時用得到的元件，裝一次之後任何專案都能叫用。沒有 NVIDIA 顯卡的電腦（例如 Mac）也能用；需要大顯卡的部分改走 MiniMax 雲端。

| 元件 | 做什麼 | 本機／雲端 |
| :-- | :-- | :-- |
| CC0 音效庫 | 58 個真實錄音（腳步、門、紙、球、歡呼、環境音…），可商用、不必標示 | 本機，約 20MB |
| 人聲／伴奏分離 | 把歌或錄音拆成人聲與伴奏兩軌（BS-RoFormer） | 本機，約 1.5GB |
| MiniMax H3 | 文字、首幀、首尾幀或參考圖＋參考聲音生成 4–15 秒影片；768P 可再重製成 2K | 雲端，按秒計費 |
| BreezyVoice | 用一段參考聲音念新的台詞，台灣國語腔，可用注音修正讀音 | 本機，約 4GB，CPU 也能跑但很慢 |
| Blender | 3D 預演、場景與 3D 素材 | 本機，約 1GB |

另附 **AI 唱詞歌**的選路說明（有 Suno：Kie.ai API → 沒有 key 且是付費方案時 Agent 代操作 Suno 網頁；沒有 Suno 或只有免費方案：不營利用 YuE2、要營利用 ACE-Step 1.5 XL）。Kie.ai 用 `scripts/kie_suno.py`；開源模型不是要安裝的元件，跑在 `local-ai-short-film` 的上游副本裡，見 [references/song-vocals.md](references/song-vocals.md)。

## 什麼時候用

- 片子需要真實音效、要找某種聲音素材。
- 要做卡拉 OK 版、從歌裡拿掉人聲、或從錄音裡拆出乾淨人聲。
- 要一首有人唱出歌詞的歌，手上卻沒有（歌詞 MV、饒舌對決、片尾曲）：照 [references/song-vocals.md](references/song-vocals.md) 選路。
- 要生成一段 AI 影片，或把 `local-ai-short-film` 的鏡頭改在雲端生成（這台沒有符合需求的顯卡時）。
- 要在有 GPU 的電腦裝 BreezyVoice：它是 `voice-reply` 旁白與克隆路線的第二個引擎（本工具箱的 `tts` 是預設 runner），也是 `local-ai-short-film` 上游念錯單句的備案。
- 難拍的鏡頭先用 Blender 排位置與運鏡。

## 什麼時候不要用

- 一般旁白、語音回覆、角色台詞：經 `voice-reply`（旁白與台詞加 `--use narration`），不直接呼叫本工具箱的 `tts`；BreezyVoice 會不會上場由那台電腦的 `engines.json` 決定，順序見 `knowledge/聲音生成路由.md`。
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

## 安裝（共用步驟）

前置工具：`git`、`uv`、`ffmpeg`（LazyPack Item 34 會裝）；macOS 裝 Blender 需要 Homebrew，Windows 需要 winget。

```bash
K="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/media_kit.py"
python3 "$K" detect                          # 只看，不寫任何東西
python3 "$K" install all --dry-run           # 看會裝什麼、裝到哪
python3 "$K" install sfx separator blender   # 小的先裝
python3 "$K" install breezyvoice             # 最大，裝完會自己試念一句
python3 "$K" status
```

`{{SYNC_ROOT}}/skills` 就是各 Agent 的 skills 入口（例如 `~/.claude/skills`、`~/.codex/skills`），兩種寫法指向同一份。Windows 把 `python3` 換成 `py -3`。安裝位置是 `MEDIA_KIT_HOME`（預設 `$AGENT_DATA_HOME/media-asset-kit`），屬於每台機器可重生的資料，不放 Google Drive、Git 或 Obsidian。每個元件裝之前會先看硬碟夠不夠，不夠就停。各元件的細節、踩過的坑與版本策略在 [references/components.md](references/components.md)。

MiniMax 不用安裝，只要金鑰：使用者在 MiniMax 開放平台選「隨用隨付」、儲值、建立 API key 並複製後，執行 `python3 scripts/minimax_h3.py save-key --from-clipboard`，再 `key-check`（不扣款）。

## 日常用法

```bash
python3 "$K" sfx 關門                   # 找音效；含分類名的說法也找得到；--list-categories、--json
python3 "$K" stems song.mp3 --out stems --fast   # 輸出 *(Vocals)*.wav 與 *(Instrumental)*.wav（44.1kHz）
python3 "$K" tts --text "連假要去哪裡？" --ref-audio ref.wav --ref-text "參考音逐字稿" --out line.wav   # 預設 2 個版本；給 voice-reply runner 與上游備案用，一般台詞走 voice-reply

H="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/minimax_h3.py"
python3 "$H" estimate --duration 6 --count 40            # 估整支片
python3 "$H" run --prompt "..." --first-frame kf.png --duration 6 --out shot01   # 先印估價，不送出
python3 "$H" run ... --yes                               # 使用者確認金額後才加
python3 "$H" run --shot spec.json --out S01 --yes        # local-ai-short-film 的鏡頭規格
python3 "{{SYNC_ROOT}}/skills/media-asset-kit/scripts/kie_suno.py" key-check   # 唱詞歌：有沒有 Kie.ai key（不扣點）；submit 生歌、replace 局部重唱都先估價
python3 "$H" regen --base-video shot01/clip.mp4 --prompt-file shot01/prompt.txt --first-frame kf.png --out shot01 --yes
```

MiniMax 的兩種模式、`--shot` 怎麼轉換、費用怎麼算、2K 重製，都在 [references/minimax-h3.md](references/minimax-h3.md)。

## 判斷與規則

- **花錢一定先問**：先跑 `minimax_h3.py key-check`，沒有金鑰就先請使用者建立，不要先談付費。`run／regen` 沒有 `--yes` 只會估價（exit 3）；把估價告訴使用者，拿到同意才加 `--yes`；單次超過 `--max-usd`（預設 US$2）會停。整支片先用 `estimate --count` 給總數。
- **工具評估**：MiniMax 會上傳素材又會花錢，依全域規則，第一次 `--yes` 之前要有通過 `validate_tool_evaluation.py` 的 `TOOL_EVALUATION.md`（同一個專案已有核准過的就沿用，不重做）；只估價不需要。
- 雲端 H3 不能同時「固定首幀」又「照指定聲音對嘴」：要構圖準就用首幀模式（H3 自己念台詞），要聲音準就用參考模式（首幀改當參考圖）。首幀模式的鏡頭有台詞時先告知並詢問：那段聲音由 H3 生成，不受男聲／女聲路線控制。拿不定時先各做一鏡給使用者看。
- BreezyVoice 用在兩種情況：`voice-reply` 旁白與克隆路線在 `engines.json` 打開它的電腦上自動呼叫（使用者點名 BreezyVoice 時，在那台電腦用 `voice-reply --use narration --engine breezyvoice` 從它起跑）；`local-ai-short-film` 照上游時，H3 念錯、Ming 用不了或仍念錯的那幾句（通常由上游 runtime 或 Colab 自己跑）。參考聲音必須是有權使用的聲音；真人聲音要有本人同意。預設做 2 個版本讓人挑（Mac 上每個約 5 分鐘，先試一句再批次）。
- 音效庫只放 CC0；要新增檔案，先確認 Freesound 頁面標示 CC0，再把編號、網址、授權寫進 `manifest.json`。
- 人聲分離的模型授權未標示：自己用沒問題，公開營利作品裡用它分出來的軌道要先自行評估。
- 唱詞歌：先問有沒有 Suno。有 Suno 時 `kie_suno.py key-check` 是 `KEY_OK` 就走 Kie.ai（送出前報點數、拿到同意才 `--yes`），沒有 key 時，付費方案才由 Agent 代操作 Suno 網頁（使用者先登入；免費方案下載數是 0，做出來拿不到檔案，當作沒有 Suno）。沒有 Suno、只有免費方案或使用者明講不用 Suno，再問會不會營利，不營利用 YuE2（CC BY-NC），要營利或分不清用 ACE-Step 1.5 XL（MIT）。不自己從 Suno 換掉，Kie.ai 以外的 Suno 轉接服務不接。細節見 [references/song-vocals.md](references/song-vocals.md)。
- 做影片前照全域規則跑 `video-tool-evaluation`；本 skill 的元件在 catalog 裡各有一列。

## 三 Agent adapter

- 共用步驟：三個 Agent 都只呼叫 `scripts/` 裡的程式；runtime 全部在 `MEDIA_KIT_HOME`，不各自安裝。
- Codex adapter：sandbox 要能寫 `MEDIA_KIT_HOME`、`~/.cache/uv`、`~/.cache/huggingface`，並連到 github.com、huggingface.co、pypi.org、api.minimax.io、api.kie.ai；BreezyVoice 與分離是長時間工作，用背景執行並看輸出檔。
- Claude adapter：用 Bash 執行；長時間的安裝與合成用背景執行，完成通知回來再讀結果。
- AntiGravity adapter：用終端機工具執行同樣的指令。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來；MiniMax 與 Kie.ai 金鑰一律由使用者本人存，Agent 不經手金鑰內容。
- 驗證：`media_kit.py status` 四個元件顯示已安裝；`minimax_h3.py key-check` 成功。

## 停止條件

- `install` 印出 `STOP：`（硬碟不夠、下載不完整、指令失敗）：照訊息處理後重跑，會從斷點續傳。
- MiniMax 估價還沒給使用者確認、超過預算、`key-check` 失敗，或內容是機密。
- 本工具箱的 BreezyVoice 參考聲音沒有使用權，或要直接拿使用者本人的聲音跑 `tts`（經 `voice-reply --breeze-profile` 克隆路線呼叫時由 voice-reply 檢查同意；另一個例外：`local-ai-short-film` 有工具照上游時，BreezyVoice 備案在上游 runtime 或 Colab 裡跑，本人同意的錄音可以當角色參考音；那不經本工具箱）。
- 要把非 CC0 的檔案放進音效庫。
- 唱詞歌：還沒問有沒有 Suno 與營利與否、Kie.ai 點數還沒給使用者確認、代操作 Suno 碰到登入或驗證碼、要營利卻只有 YuE2、這台跑不了選定的模型，或沒人聽過候選。

## 驗收

- 安裝：`status` 顯示四個元件已安裝；BreezyVoice 的試念檔 `breezyvoice/smoke/smoke.wav` 有聲音。
- 音效：`sfx` 找得到檔案，路徑存在。
- 分離：輸出要求的軌道（預設人聲與伴奏兩個 wav；`--single` 只出一軌），長度與原檔相同。
- MiniMax：`meta.json` 有 `task_id`、預估與實際用量；`clip.mp4` 用 ffprobe 確認長度與解析度。
- 配音：有人聽過候選並選定；回報用的是哪個參考聲音。
- 唱詞歌：回報寫明走哪條路與授權；YuE2 的歌標明不能商用；有人聽過並選定。

## 授權

腳本由本 skill 作者撰寫；`breezyvoice_tts.py` 的台灣讀音對照表參考 shanshiba-workflow（MIT，© 2026 山獅霸的多重宇宙 mathruffian-dot）。各元件與模型的授權整理在 [references/components.md](references/components.md)。
