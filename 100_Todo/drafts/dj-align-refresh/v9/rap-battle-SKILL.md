---
name: rap-battle
description: "觸發：饒舌對決、rap battle、兩個人物用 rap 互嗆、寫對決歌詞、做下一場對決。"
metadata:
  short-description: "兩位人物各唱一首互嗆的 3–4 分鐘橫式影片，接上游範本並加上授權與花費關卡"
  version: "0.2.0"
  last-updated: "2026-11-13"
---

# 饒舌對決影片

兩位真實人物各唱一整首歌互嗆，DJ 主持開場、換場與收尾，片尾留言投票，做成 3–4 分鐘的 16:9 影片。創作規則與製作範本都在 `local-ai-short-film` 裝好的上游副本裡；本 skill 只負責接線與關卡，不另存一份。

## 什麼時候用

- 使用者要做饒舌對決，或把一個爭議做成兩人 rap 互嗆的影片。
- 接手既有的對決資料夾：改歌詞、換歌、重拍、自審。

## 什麼時候不要用

- 一般 AI 短劇：用 `local-ai-short-film`。
- 只要一首唱詞歌、不做對決影片：用 `media-asset-kit`。
- 主題是真實在世人物且沒有取得同意，或會貶損特定個人：不做，換題材。

## 需要的輸入

題目與兩位人物、是否營利、發布地區、有沒有付費 Suno、這台電腦能不能跑本機 runtime。沒有的先問，一次問一項。

## 開工前

1. 唯讀確認現況：`python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" status`，看副本路徑、版本與 Colab 狀態。這一步不安裝。副本路徑下面寫成 `<副本>`。Windows 把下面指令的 `python3` 換成 `py -3`。
2. 跑 `video-tool-evaluation`，在使用者的專案（例如 `100_Todo/projects/<片名>/`）建 `TOOL_EVALUATION.md`；影片這段用 `gen-local-ai-film` 或 `gen-colab-ai-film` 那一列，理由寫明走饒舌對決範本。用 `python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" <TOOL_EVALUATION.md>` 驗過才往下。
3. 副本還沒裝，或裡面沒有 `agent/skills/rap-battle/` 與 `pipeline/template_battle/` 時，先把要做的事告訴使用者（抓或更新副本、Colab 版要裝的 CLI），同意後才照 `local-ai-short-film` 跑 `install`。
4. 複製 `<副本>/pipeline/template_battle/` 成 `<副本>/pipeline/<片名>/`。片名只用文字、數字、`_`、`-`，不要空白、括號或 `&`：上游的雲端指令沒有加引號，腳本會擋下。每個人工關卡與交付時，把 `battle.json`、歌曲、成片與審查結果複製到同一個專案資料夾，不只留在副本。

## 流程

先讀 `<副本>/agent/skills/rap-battle/SKILL.md` 與它的 `references/`（設計、歌詞、生歌、鏡表、自審）、`<副本>/pipeline/template_battle/README.md`。階段照上游，每段列自檢，等使用者通過才往下：

| 階段 | 交付 | 這裡加的關卡 |
| :-- | :-- | :-- |
| 研究與對決設計 | 史實與爭議點（附出處）、片名、DJ、結局、配色 | 傳說要標明；史實查得到才用 |
| 歌詞 | 兩首完整歌詞與對照表 | 破音字與冷僻字先掃過 |
| 生歌 | 每人 2–4 版，給使用者試聽 | 見下方〈歌〉 |
| DJ 口白與混音 | `out/audio/mix.wav` | 見下方〈聲音〉 |
| 鏡表 | `battle.json` 的 `shots`（50–60 鏡）與字卡文字 | 每句歌詞都有對應畫面，畫首幀前排好 |
| 角色、場景、首幀 | `out/first/_sheet.jpg` | ✅ 人工關卡 |
| H3 鏡頭 | `out/review/clips_*.jpg` | ✅ 人工關卡；見下方〈跑在哪裡〉 |
| 剪接與自審 | 成片、手機版、字幕 | ✅ 人一定要看完整成片；Colab 帶不了 `--ver`，重剪會蓋掉 `_v1`，重剪前先把上一版複製到專案資料夾 |

### 歌

照 `media-asset-kit` 的 `references/song-vocals.md` 選路，不另設一套。兩人各生一首；歌詞依 `battle.json` 的 `rappers.<A|B>.lyrics` 組，每段 `[段落名]` 開頭、逐行放 `sing` 欄位；曲風文字用 `rappers.<A|B>.suno_style`。每次送出前先報點數，使用者同意才送。挑好的歌放成 `song/A.mp3`、`song/B.mp3`。沒有 Suno 且不營利時才用 YuE2，換之前先問使用者，營利作品不能用。在 Colab 是 `film … yue`：`film` 只把 `out/` 同步回來，雲端挑的第一名留在機器的 `song/`，關機就沒了。所以 `yue` 跑完，給使用者聽 `out/yue/<A|B>/` 的候選（排序在 `pick.json`），定案的那首（就算是第一名）用 ffmpeg 轉成本機片資料夾的 `song/A.mp3`、`song/B.mp3`，下一次 `film` 會一起上傳。

- **想重抽（Colab）**：別靠刪檔。刪本機的檔碰不到雲端，`yue` 看到雲端有同名檔就整位跳過。把要重抽那位的 `rappers.<A|B>.song` 改成新檔名（例如 `song/A_v2.mp3`），再換一組沒用過的 seed：`colab film pipeline/<片名> songtext yue --env YUE_SEEDS=11,12,13,14,15,16,17,18,19,20 --yes`。`songtext` 不能省，不然改過的歌詞或曲風不會進去；舊的文字檔還在時 `yue` 不會自己重寫。另一位沒改檔名就不會重生；新舊候選會一起排進 `pick.json`（改過歌詞時舊 seed 的候選是舊詞，不要選），定案的那首轉成新檔名放進本機 `song/`。
- **跑過 `songs` 之後要換歌（本機、Colab 都一樣）**：一律換成主檔名不同的新檔（例如 `song/A_v2.mp3`）並改 `rappers.<A|B>.song`，不要覆蓋原檔；`rappers.<A|B>` 裡為舊歌調過的 `last_word_end`、`align_from`、`yue_bpm` 要拿掉或重調，否則會照舊套到新歌。`songs` 判斷人聲分軌做過沒有只看主檔名，覆蓋同名檔或只改副檔名（`A.mp3` 改成 `A.wav`）都會讓新歌配上舊分軌，而且不會報錯。換好重跑 `songs` 和 `audio`，再跑 `frames`，照它列出的鏡號調整 `at`。已經拍過 H3 的話，`spec.json` 不含音訊內容，鏡長沒變的演唱鏡不會自動重拍，會留下舊嘴型：要重拍的只有 `kind: sing` 的鏡裡跟換歌那一位有關的，看 `battle.json` 的 shots（`out/h3/timeline.json` 只有 `kind`，沒有 `voice` 和 `at`）：不是 `voice: dj` 的，換 A 就看 `at` 為 `["A", …]` 或錨在 `a_` 開頭標記上的，換 B 就看 `["B", …]` 或 `b_` 開頭標記，其他錨法（秒數、`music_end`、`["dj", …]` 等）的一律算進去；`voice: dj` 的，只算錨在那一位標記上的（範本的 K01 錨在 `a_first`），錨在 `["dj", …]` 或 `["djs", …]` 的跟著口白走，不用重拍，看不出跟哪一位有關的也算進去。無聲鏡（`kind` 不是 `sing`）不用重拍。這是依上游程式推論，報價時寧可多算。這些都要重拍：先用 `colab forget` 移開它們的 `out/h3/<鏡號>/clip.mp4`（本機 runtime 把那些檔移到垃圾桶）。時間軸移動後，鏡長或對到的歌詞有變的鏡，`spec.json` 也會改寫而自動重拍，所以先單獨跑 `audio specs` 找出 spec 有變的鏡（做法見〈跑在哪裡〉第 4 點），spec 有變的鏡也一樣先移開舊 `clip.mp4`，報單元數，使用者同意才跑 `h3`，`ONLY` 列出這些鏡。

### 聲音

DJ 口白：上游範本的 `dj` 階段預設 Ming，參考音由 Breeze TTS 2 依 `voice_design` 設計。這條路（Breeze TTS 2 設計參考音、上游直接呼叫 Ming；BreezyVoice 備案還會用 Edge-TTS 做答案卷）不經全域聲音路由的 `voice-reply`，是 2026-11-10 核准的例外，條件是**每一片跑 `dj` 前都要先問使用者同意**，不同意就停在這段，不自動換引擎（見 `knowledge/聲音生成路由.md`〈五、各 skill 走哪條路線〉）。

- 跑 `dj` 前問使用者這一片同不同意時，一併確認 `voice_design` 的性別與年齡；範本已經寫了一組，也要問要不要沿用，不猜。
- Breeze TTS 2 不能商用。營利作品要用真人錄音當參考音 `out/voice/ref_K.wav`（內容要和 `voice_sample` 一字不差），這等於用 Ming 克隆那個人的聲音，照全域聲音路由的克隆規則：只在使用者點名時做，而且那個人要已經有取得本人同意的克隆 profile（`voxcpm2-voice-cloner` 建立、帶本機同意紀錄），錄音也要是同一個人、自己有權利；沒有這種 profile 就停下，不用來路不明的錄音。在 Colab 跑時，這段錄音和歌會跟著片資料夾上傳到 Google 在美國或歐盟的機器：錄音要另外取得那個人同意上傳，歌要先告訴使用者。
- Ming 失敗才用 BreezyVoice，而且 `dj` 與 `audio` 兩個階段都要指定，因為 `audio` 也靠這個設定找口白檔，沒指定會去讀 `out/voice/ming/`：沒檔就失敗，有失敗候選時會把沒通過的聲音混進去。本機 runtime 兩個階段都設 `DJ_TTS=breezyvoice`；Colab 上本機環境變數傳不上去，每次含這兩個階段的 `film` 都寫 `--env DJ_TTS=breezyvoice`，例如 `colab film pipeline/<片名> dj audio --env DJ_TTS=breezyvoice --yes`，後面的 `audio specs h3`、`audio cut review srt` 也一樣。用過 BreezyVoice 的片（有 `out/bv.json` 或 `out/voice/bv/`），含 `dj` 或 `audio` 的 `film` 沒帶 `DJ_TTS` 時腳本會停下；本機 runtime 沒有這道檢查，每次都自己設。這條路線會把 DJ 文字送到微軟 Edge-TTS 產生比對腔調用的答案卷，換之前要告訴使用者，營利作品不走這條（見 `local-ai-short-film` 的 `references/licenses-and-limits.md`）。都不行就停下回報，不換引擎。「Ming 失敗」指跑過但句子不合格；環境沒裝不算，見〈跑在哪裡〉。
- 句子沒過時，第一次 `dj` 會中止，但最接近的那一版 `dj_<key>.wav` 已經寫出來，再跑 `dj` 會略過那句、什麼都不報。改 `battle.json` 的 `dj.tts`，把沒過的句子一次全部清掉重念（分批做，上游會忘記前一批的結果）。Colab：`colab forget pipeline/<片名> out/voice/ming/dj_<key>.wav 'out/voice/ming/cand/dj_<key>_*' 'out/voice/ming/cand_trunc/dj_<key>_*'`（BreezyVoice 是 `out/voice/bv/dj_<key>.wav` 和 `'out/voice/bv/cand/dj_<key>_*'`，改的是 `lines` 的文字時再加 `out/voice/tw_<key>.wav`），再跑 `dj audio`；還有沒過的句子（含候選全被判句尾截斷、沒寫出口白檔的句子）時，腳本會擋下 `audio`。本機 runtime：把這些檔移到垃圾桶，再跑 `dj audio`，跑 `audio` 前自己看 `out/voice/ming/asr_picks.json`（BreezyVoice 是 `out/voice/bv/picks.json`）有沒有 `needs_review: true`。`ALLOW_REVIEW=1` 只在人實際聽過確認沒問題時才用；放行後，之後每次含 `audio` 的 `film` 都要再帶 `--env ALLOW_REVIEW=1`，這時 `dj` 一律單獨先跑、不帶它（帶著跑時，新念壞的句子也會被放行，腳本會擋），通過了再跑 `audio`。本機 runtime 一樣，跑 `dj` 時不設 `ALLOW_REVIEW`。
- **跑過 `dj_align.py` 或 `dj_pause.py` 的片，重念 DJ 不要照上一條清**：`dj_align.json`、`dj_align_orig.json` 是每一句共用的，上游 `dj_pause.py` 只在 `dj_align_orig.json` 不存在時複製一次，之後每次都用它改寫整份 `dj_align.json`，手動清檔或順序不對都會讓停頓切在字中間。改 `battle.json` 的 `dj.tts` 後，在有本機 runtime（Voice 環境）的電腦跑本 skill 的 `scripts/dj_redo.py`：`python3 <本 skill 資料夾>/scripts/dj_redo.py pipeline/<片名> <key…>`（在副本根目錄執行；片資料夾也可以給絕對路徑）。它一次照順序做完：把那幾句的口白、候選與插停頓的原檔移到片資料夾旁的 `.dj_redo_backup/<片名>/<時間>/`（在片資料夾外，`colab film` 不會一直上傳），跑 `dj` 重念並檢查聽寫，重跑 `dj_align.py`，把沒插停頓的句子的時間寫進 `dj_align_orig.json`，照設定重插停頓（每插一句都再對齊一次）。插過停頓的句子第一次用要給 `--pause "<key> 字=秒 …"`（寫要停頓的字和秒數；這次不要停頓就只寫 `<key>`），設定記在 `out/voice/ming/pause_settings.json`；重念時，那句的口白若已經換過（手動用 `dj_pause.py` 改停頓、照上游方式重念、換聲音），工具會停下、列出記下的設定，要你用 `--pause` 重新給（`--rebuild` 例外：它照記下的設定全部重插，換聲音就是靠這個，見下面換聲音那條）。這支片在雲端還有 `film` 在跑、或上一段的 `out/` 還沒拿回本機時不要跑 `dj_redo`：之後拿回來時，雲端整個 `out/` 會蓋掉它做好的口白與設定。`battle.json` 裡還沒有口白檔的句子要一起列進來：`dj` 會順便念它們，列進來工具才會檢查它們的聽寫。中途停下時（不管是報錯、當掉或被中斷）改好再跑同一個指令，會從停下的地方接著做：已經過聽寫、檔案也沒被換過的句子留著，只重念沒過的；要放棄這一輪，跑同一支工具加 `--abandon`（`dj_redo.py pipeline/<片名> --abandon`），它會把這一輪在 `out/voice/ming/` 改過的檔和停頓設定放回開始前的樣子（換過 DJ 聲音之後才放棄時，舊聲音的檔不放回；這一輪用舊聲音念出來的口白與候選，靠工具記下的指紋認得出來的會移開，不看檔案時間；認不出來的留在原處並列出來，換聲音之後已經用新聲音念過那幾句就留著，不確定就照換聲音的順序清掉 `dj_*`），不要手動刪進度。工具會記下每一句是用哪個參考音 `out/voice/ref_K.wav` 念的（存它的指紋）：這一輪做到一半換了參考音，或其他句子是用別的參考音念的，工具會停下，不讓一句換一個聲音。從沒用這個工具念過的句子沒有紀錄，工具念過之後又手動重念的句子也一樣，只能看檔案時間，參考音比口白新兩分鐘以上才擋（這類句子手動插過停頓時，口白的時間會變新，也看不出來）；工具念過、之後只手動用 `dj_pause.py` 插過停頓的句子，工具比對的是插停頓前的原檔，認得出來。在 Colab 上只用 `forget` 移開參考音再跑 `dj`，上游會重新設計參考音、卻略過已經有口白的句子，解壓回本機後時間也看不出來，所以本機沒有 `ref_K.wav`、`battle.json` 裡卻有句子已經有口白時，含 `dj` 的 `colab film` 會擋下；換聲音一律照下面那條整片重念。確定參考音沒換、只是檔案時間變新（例如用複製的方式放回原本的 `ref_K.wav`），就在同一個指令加 `--same-voice`。聽寫沒過或候選全被判句尾截斷時要先改 `dj.tts` 再跑；上游在補抽做完前就停了，或寫聽寫結果寫到一半被中斷（工具會把只寫一半的 `asr_picks.json` 移開、放回其他句的結果），處理好上游的錯誤照原樣再跑即可。人實際聽過沒過的那幾句、確定只是聽寫聽錯，就在同一個指令加 `--allow-review`，會留下人聽過的那一版、不再重念（第一次跑不能加；之後用 `colab film` 跑含 `audio` 的階段要帶 `--env ALLOW_REVIEW=1`，本機跑 `audio` 不用）。做完再跑 `audio`；Colab 上這支片的 `colab film` 開跑前會比對本機與雲端整個 `out/voice/ming/`（含 `cand/`、`cand_trunc/`），本機改過或移走的檔先刪掉雲端那份（上游只比檔案大小，跑完又會把雲端整個 `out/` 蓋回本機；本機整個 `out/voice/ming/` 不在時不比對，雲端那份會留著、跑完又帶回來）；本機 runtime 在別台電腦時，做完要用那台的 `out/voice/ming/` 整個取代這台的，不要合併。`dj_redo` 還沒做完時，含 `dj`、`audio`、`specs`、`h3`、`cut`、`review` 或 `srt` 的 `colab film` 會擋下：先用同一個指令把它做完，或用 `--abandon` 放棄。`pause_settings.json` 或 `asr_picks.json` 壞掉（讀不出 JSON 物件）時，這些 `colab film` 也會擋下並說明怎麼處理（工具本身也會停下）。照 0.1.x 舊說明清掉過 `dj_align_orig.json` 的片，工具在清掉後還沒重建、或停頓夠長時會擋下；做過舊流程的片，先跑 `dj_redo.py pipeline/<片名> --rebuild` 並給每一句插過停頓的 `--pause`，它會把這些句子換回原檔、重新對齊、全部重插。
- 插停頓用上游 `dj_pause.py`（本機 Voice 環境）。片裡插兩句以上停頓時，每次跑完都再跑一次 `dj_align.py`：上游每次都用 `dj_align_orig.json` 改寫整份 `dj_align.json`，只更新當次那一句，前一句的位移會不見。
- **H3 拍過之後才重念 DJ、換 DJ 聲音或改用 BreezyVoice**：`spec.json` 不含音訊，DJ 鏡不會自己重拍，新聲音會配舊嘴型，也不會報錯。`battle.json` 標 `voice: dj` 的鏡都要重拍：先用 `colab forget` 移開它們的 `out/h3/<鏡號>/clip.mp4`，報重拍的單元數（時間軸有移動的鏡 spec 也會變，一起算），使用者同意才跑，`ONLY` 列出這些鏡（見〈跑在哪裡〉第 4 點）。換 DJ 聲音（改 `voice_design` 或 `voice_seed`）時，設計好的參考音 `out/voice/ref_K.wav` 和每句口白只要已存在，`dj` 都會略過，要一起清掉再跑 `dj audio`（放行過 `ALLOW_REVIEW` 的話照前面那條分開跑；跑過 `dj_align.py` 的片照這一條最後的順序）；Colab 是 `colab forget pipeline/<片名> out/voice/ref_K.wav 'out/voice/ming/dj_*' 'out/voice/ming/cand/dj_*' 'out/voice/ming/cand_trunc/dj_*'`（BreezyVoice 後兩個樣式換成 `'out/voice/bv/dj_*' 'out/voice/bv/cand/dj_*'`），本機 runtime 把這些檔移到垃圾桶。這會連 `dj_align.json`、`dj_align_orig.json` 與插停頓的原檔一起清掉（停頓設定在 `out/voice/ming/pause_settings.json`，`dj_*` 清不到）。跑過 `dj_align.py` 的片：還有沒做完的 `dj_redo` 時先用 `--abandon` 放棄；清之前先在本機 runtime 跑 `scripts/dj_redo.py pipeline/<片名> --rebuild --dry-run`，它會列出設定裡沒有紀錄的停頓（手動插的；只列出句子，字和秒數工具不知道，要自己記下來）；清完只跑 `dj`（先不要跑 `audio`；有句子沒過聽寫時，先用 `dj_redo.py` 重念那幾句，工具會列出記下的停頓，照舊就照它列的寫法給 `--pause`），再跑 `dj_redo.py pipeline/<片名> --rebuild`（沒有紀錄的那幾句用 `--pause` 給），它會重新對齊並把列出的停頓插回去，沒有紀錄、也沒給的停頓不會自己回來；最後才跑 `audio`。Colab 上，`pause_settings.json` 記了停頓、片裡卻沒有對應的原檔時，含 `audio` 或之後階段的 `colab film` 會擋下並照這個順序提示；確定新聲音不要這些停頓，就照提示用 `--rebuild --pause "<key>"` 把它們改成不插。
- 成片一定要人聽過，交付寫實際引擎。

### 跑在哪裡

一律先由 `local_film_setup.py detect` 判斷。

- **Colab（Mac、小顯卡）**：一律經 `python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab <子指令>`，下面簡寫 `colab …`。片子資料夾放在副本的 `pipeline/` 下，每個會開機或花單元的動作都先報價，使用者同意才加 `--yes`：
  1. 第一次要先過 `local-ai-short-film` 的授權地區確認（`colab-ack`）。
  2. 有 Suno 時，等歌定案、鏡表寫好再開機，寫歌期間機器閒著會被收回，開機費白付。`colab start --yes` 完整安裝（約 10 分鐘，Agent 用背景執行；被中斷就重跑同一個指令，雲端那份還在跑時腳本會等它跑完，不會再裝一份；安裝有步驟失敗時腳本會停下，照它的說明讓使用者決定），不能加 `--h3-only`，Voice 環境、Ming、YuE2 都在完整安裝裡。第一次開機接著跑 `colab smoke --yes`。
  3. 分段 `colab film pipeline/<片名> <階段…> --yes`：`yue`（沒有 Suno 時）、`songs dj audio`、`chars scenes frames`、`audio specs h3`、`audio cut review srt`。一次一段，跨人工關卡或不列 stage 腳本會擋。整場 49 鏡上游估約 1.5–2 小時、15–18 單元。跑 `film`、`colab pull`、`start`、`smoke`、`keepalive` 時本機不能睡：腳本靠持續查詢雲端，讓機器不被當成閒置收回。macOS 上腳本會自動用 `caffeinate` 擋閒置睡眠，但闔上筆電仍會睡，跑的時候不要闔上；Windows 請使用者自己在系統設定把睡眠關掉（這是改系統設定，Agent 不代改）。
     `specs`、`cut` 前面固定帶 `audio`，上游 README 少了這個。每次 `film` 都會重傳 `song/`，解壓後檔案時間變成當下，上游的換歌防呆就會判定歌比混音新而中止。`audio` 只重混音，不重生歌或口白；`spec.json` 內容沒變，已拍好的鏡不會重拍。本機有歌卻沒帶時腳本會先停下。
     畫面只有進度，完整輸出存在片資料夾的 `out/film.log`，每段跑完都要讀：BPM 不同、低分句、首幀多畫人這些警告只寫在那裡。雲端階段失敗、有鏡頭沒拍出來或抓不到 `film.log` 時，腳本回非 0 並印出原因，這時不能往下一段走，就算畫面寫著 `out/ 已同步回`。上游看到錯誤訊息就不等了、或下載失敗時，腳本會接著等雲端跑完（最多 2 小時，機器開著照常扣單元），再自己把 `out/` 拿回來；上游等滿 2 小時才放棄時，腳本只再看一次雲端：一段跑滿 2 小時多半是卡住了，把已花的時間告訴使用者，由使用者決定繼續等（`colab pull pipeline/<片名> --wait <分鐘>`）或放棄。畫面寫 `out/ 沒有同步回本機` 時**不要重跑 `film`**：上傳會用本機的舊檔蓋掉雲端剛做好的新檔（例如補拍的 `clip.mp4`），付過費的重拍就沒了，`h3` 還會當成已經拍好。照畫面馬上執行 `colab pull pipeline/<片名>`，它只等和下載、不上傳也不開機；機器閒置約 20 分鐘會被收回，收回後沒拿回來的就沒了。`film` 中途被打斷（關掉視窗、Ctrl+C、Agent 的背景工作停了）也一樣：腳本記得這段還沒拿回來，下一次 `film` 和同一台的 `colab stop` 都會擋下，先跑 `colab pull`。雲端還有另一段在跑時，`film` 也不會開始。
  4. 等使用者看關卡時機器照樣扣單元，閒置約 20 分鐘會被收回。短時間就留著，要久一點先問使用者：`colab keepalive --minutes N --yes`，或確認這段的 `out/` 已同步回本機、定案的歌已放進本機 `song/` 後 `colab stop`，回來再 `start`（會再付一次開機費）。重開後 `out/` 會整包上傳。上游 10-29 實測含 `out/yue/` 的 380 MB 上傳失敗（當時還沒有重試；11-01 起失敗會重試 4 次，上限沒有重測），`batch` 也記錄過約 96 MB 一次上傳失敗；歌定案後後面的階段用不到它，`stop` 之後、下次 `start` 之前先把 `out/yue/` 移到副本以外的地方（機器還開著時移走，下一次 `film` 又會從雲端同步回來）（留在副本裡的其他資料夾，`start` 仍會打包上傳）。已經有拍好的鏡之後，**每一次** `h3`（含審完重拍）都要用 `--env "ONLY=<鏡號> <鏡號>"` 列出這次要拍的鏡，而且只列沒有 `clip.mp4` 的鏡：要重拍的鏡先用 `colab forget pipeline/<片名> out/h3/<鏡號>/clip.mp4` 移開舊片段，要換一個結果再加 `seed_bump`（加了就一定要跑 `audio specs h3`，只跑 `h3` 會照舊的 seed 拍出同一支）。腳本會擋沒列 `ONLY`、或列了還留著 `clip.mp4` 的鏡。機器重開後整包重傳會打亂檔案時間，一直到關機都是亂的：舊片段還在的鏡，上游可能當成已拍好跳過，也可能整批重拍，只有移開舊片段是確定的。不確定哪些鏡的 spec 會變時，先把本機 `out/h3/` 底下的 `spec.json` 複製一份到副本以外，單獨跑 `audio specs`，比對同步回來的新檔，內容有變的鏡先 forget 它們的 `clip.mp4`，再一起列進 `ONLY`、單獨跑 `h3`。`frames`、`specs` 之後 `out/` 就可能接近這個大小（上游沒實測，是依檔案格式估），H3 拍完後多半超過：要 `stop` 前先看本機 `out/` 多大並告訴使用者，超過約 100 MB 就先問使用者改用 `keepalive` 留住機器；從 `specs h3` 到最後審完成片（含審完重拍）一律用 `keepalive`；真的被收回：重開前先把可重生的東西移到副本以外（`out/post/`、`out/cut/`、`out/review/`、`out/yue/`，以及每鏡的 `out/h3/<鏡號>/first.png`、`guide.wav`（下次 `specs` 會重新產生）和 `clip_savevideo.mp4`（H3 的原始輸出，成品是旁邊的 `clip.mp4`）），再 `start` 接著跑沒做完的那段；上傳還是斷線就停下回報，不要一直重試：這時這支片在 Colab 上做不完，把已花的單元和本機已有的成果告訴使用者。每段 `film` 結束都會把整個 `out/` 打包下載，H3 之後每次數百 MB 起跳。上游在 Colab 只實測過 4 鏡，整場 49 鏡的時間、單元與 `out/` 大小都沒實測，報價時講明。
  5. 要重做已經做好的東西：上傳只會蓋檔，不會刪雲端的檔，所以只改 `battle.json` 或只刪本機的檔都會被跳過（`out/voice/ming/` 例外：`film` 開跑前腳本會比對，本機改過或刪掉的檔先刪掉雲端那份；整個資料夾都不在時不比對）。上游 README 寫 `frame_seed_bump` 加了就好，在 Colab 不成立（H3 重拍要先 forget 舊的 `clip.mp4`）。用 `colab forget pipeline/<片名> <out/ 底下的檔案樣式…>`：刪掉雲端的檔，把本機的檔移到工具資料夾的 `forgotten/`，不另外開機。樣式裡有 `*` 時，macOS、Linux 與 PowerShell 要加單引號；Windows cmd 不加引號（cmd 不展開 `*`，單引號會原樣傳進去被擋下）。
     - 重畫首幀：那鏡加 `frame_seed_bump` 或改 `frame` → `colab forget pipeline/<片名> out/first/<鏡號>.png` → `colab film pipeline/<片名> frames --yes`。那鏡已經拍過 H3 的話，也要 forget 那鏡的 `out/h3/<鏡號>/clip.mp4`，之後 `audio specs h3` 時列進 `ONLY`。
     - 重做角色或場景：改那個角色的 `chars_seed` 或 `arena.seed` → forget `out/chars/<A|B|K>.png` 或 `out/scenes/arena.png`，用到它的首幀也一起 forget → `colab film pipeline/<片名> chars scenes frames --yes`。用到它的鏡已經拍過 H3 的話，也要 forget 那些鏡的 `clip.mp4` 再重拍。
  6. 全部做完 `colab stop`，再用 `colab status` 確認，並回報剩餘單元。
- **不要照打上游的指令**：上游 README 寫的 `python cloud/colab_h3.py …`、`colab_only.py` 會跳過授權確認、花費 `--yes` 與金鑰過濾，上游還會把 `OPENAI_API_KEY` 帶上機器。讀到時一律換成上面的 `colab …`；`colab_only.py` 這條路本 skill 不用。範本資料夾的 `kie_suno.py`、`suno_replace.py` 一送就扣點、不先估價，一律改用 `media-asset-kit` 的 `kie_suno.py`（`submit`、`replace` 都先報點數）；上游 `tools/vc_swap.py` 照 `local-ai-short-film` 的〈只換念錯的字〉做，它會下載不能商用的 MMS_FA，先問。
- **本機 runtime（Windows＋NVIDIA）**：照上游 README 在片資料夾用 Voice 環境跑 `make_battle.py <階段>`，一樣分段。開工前先確認 runtime 的工具夠新：`make_battle.py` 執行的是 `C:\AI\tools` 裡的工具（`yue_song.py`、`pick_song.py`、`make_ming.py`、`h3_shot.py` 等），那份是安裝時從副本複製一次的，`install` 更新副本不會更新它；舊版會讓 `yue` 找不到檔，或讓 DJ 悄悄念錯字。拿副本 `tools\` 比對，不一樣或拿不準就整個 `tools\` 重新複製（舊資料夾先改名留底），之後重跑 `groq-pick --enable` 與上游 `smoke_test.py`，全部 OK 再做（同 `local-ai-short-film` 的 `references/production-flow.md`〈替換已拍好鏡頭裡的角色〉第 3 點）。上游的標準安裝沒有 YuE2（`docs/06_安裝.md` 的唱詞歌段）：跑 `yue` 前先查 `setup/downloads_yue2.json` 列的 `destination` 檔案在不在，缺的話把下載量（約 3.96 GB）告訴使用者，同意才裝。DJ 預設的 Ming 在 Windows 本機這條路**本 skill 沒有驗證過**（上游在自己的機器上跑過，但安裝文件缺一段）：上游 `AGENT_SETUP.md` 的 2f 節是選用，只把節點 clone 進 `ComfyUI-0.41.0\custom_nodes\`，整份文件沒有安裝 ComfyUI 0.41 本體的步驟（Ming 模型約 3.0 GB，見 `setup/downloads_ming.json`）。所以本機跑 `dj` 前，Ming 還沒實際跑通就停下，把這個情況告訴使用者，由使用者決定：自己把 Ming 裝好跑通、整片改走 Colab，或同意改用 BreezyVoice（照〈聲音〉的條件）。不要自己猜著裝 ComfyUI 0.41，也不要自動換引擎。跑 `h3` 時明設 `H3_BACKEND=local`：沒設時上游用 `nvidia-smi` 判斷，判斷失敗或顯卡不夠就會自己把 H3 送到 Colab，繞過花費關卡；設成 `colab` 或 `both` 也一樣。`h3` 有鏡失敗時 `make_battle.py` 照樣回 0，要看畫面的 `失敗：`，或對照 `out/h3/<鏡號>/` 有沒有 `clip.mp4`；有缺就補拍，直接進 `cut` 會用首幀靜圖代替。
- 不要在 Mac 或小顯卡上直接執行 `make_battle.py h3`：它會自己把 H3 送到 Colab，繞過花費關卡。

### 圖片

預設 `image_backend: qwen`，不會產生額外費用。`img25` 要付費與 OpenAI 金鑰，只在使用者明確要求、而且在本機 runtime 畫圖時才用；每張都是一次付費生圖（角色、擂台加每鏡首幀），先報張數與費用，同意才跑；金鑰放 `~/.codex/secrets/openai_api_key`，執行時設 `OPENAI_KEY_FILE` 指向這個檔（上游 `img25.py` 會自己讀，不印出來），不寫進專案。Colab 上會被擋下，金鑰不帶到雲端機器。所以營利作品只有 Colab 時，本 skill 目前沒有出圖路線（Qwen-Image 2.1 不能商用；`img25` 只打 OpenAI API，但本 skill 只寫了本機 runtime 的步驟，Mac 直接跑沒驗證過），開工就要講明，不要等花完歌與 DJ 的費用才在 `chars` 卡住。

### 自審

照 `<副本>/agent/skills/rap-battle/references/review-checklist.md` 逐條過，問題寫成表（時間、鏡號、問題、處理）。範本資料夾的工具相依不同：`lyric_audit.py`、`poly_check.py --audio` 要 Voice 環境的模型套件，只有本機 runtime 能直接跑；`level_scan.py`、`motion_check.py` 只要 numpy、scipy、soundfile 或 ffmpeg，這台有裝就能跑。全雲端時至少跑 `review` 階段，其餘改用切窗聽寫（照全域 STT 路線，Groq 優先）與人工檢查，並照實寫沒跑哪些。

## 停止條件

- 使用者還沒聽過歌，就要往下做鏡頭。
- DJ 的 `voice_design` 沒有性別與年齡，或使用者還沒同意這一片的 DJ 用上游範本的引擎。
- Colab：沒有 `colab-ack` 紀錄、這次花費還沒同意，或想不列 stage 整條跑。
- Colab：`film` 回非 0 或列出沒拍出來的鏡，原因還沒處理就想跑下一段；或畫面寫 `out/ 沒有同步回本機`，卻想重跑 `film` 而不是 `colab pull`。
- 本機 runtime：YuE2 還沒裝，使用者也還沒同意下載；Ming 還沒跑通，使用者也還沒決定怎麼做；或 `h3` 有鏡沒拍出來就想進 `cut`。
- 營利用途仍用 YuE2、Qwen-Image 2.1、Breeze TTS 2、BreezyVoice 備用路線的 Edge-TTS 答案卷，或用到 `poly_check.py --audio` 的 MMS_FA。
- 營利用途還沒告訴使用者：`songs` 一定會用授權不明的 BS-RoFormer 分出人聲與伴奏，伴奏會混進成片（見 `local-ai-short-film` 的 `references/licenses-and-limits.md`）。
- 參考音或角色肖像沒有權利。

## 驗收

- 歌、首幀、H3、成片各有使用者的確認紀錄，`TOOL_EVALUATION.md` 通過驗證。
- 自審清單逐條有結論，沒跑的工具照實列出。
- 片尾與說明有 AI 生成標示；交付寫明歌曲來源、DJ 實際引擎、聽寫實際引擎（上游 `songs` 用 faster-whisper `large-v3`）、圖片後端與花費。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫 `local_film_setup.py` 與同一份上游副本，輸出相同的片資料夾與成片。
- Codex adapter：sandbox 權限同 `local-ai-short-film`；長時間 Colab 工作用背景執行並自己確認進度。
- Claude adapter：用 Bash 執行；`colab start`、`colab smoke`、`colab film`、`colab pull` 都會跑十分鐘以上，用背景執行並等完成通知。子技能用 Read 從副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行，同樣讀副本裡的子技能。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來。
- 驗證：見〈驗收〉。

## 授權

說明文字改寫自 YouTube 頻道「山獅霸的多重宇宙」（`https://github.com/mathruffian-dot`）的 `shanshiba-workflow` 文件，原文件採 CC BY-NC 4.0 授權（條款 `creativecommons.org/licenses/by-nc/4.0`），因此本 skill 的文字同樣只限非商業使用。上游程式碼為 MIT；模型授權見 `local-ai-short-film` 的 `references/licenses-and-limits.md`。
