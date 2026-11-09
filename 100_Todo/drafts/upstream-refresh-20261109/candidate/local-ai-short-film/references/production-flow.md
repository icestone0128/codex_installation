# 做片流程與全域規則的接法

逐步驟的指令、輸入輸出與耗時在上游副本：`docs/02_端到端流程.md`（流程）、`docs/03_規則與踩坑.md`（規則）、`docs/04_自審清單.md`（自審）、`docs/07_本地角色與首幀.md`（角色與首幀）、`pipeline/template_local/README.md`（範本與 `film.json` 欄位）。本文件只放順序、關卡，以及這套流程怎麼接上三 Agent 與全域規則。

## 開一支新片

1. **規劃關卡**：跑 `video-tool-evaluation`，在片的資料夾建 `TOOL_EVALUATION.md`，評估 `gen-local-ai-film`、`gen-colab-ai-film` 與 catalog 其他每一列，通過驗證腳本才往下。用 Colab 時，片子資料夾建在上游副本的 `pipeline/<片名>/`（`film` 只接受副本內的路徑），`TOOL_EVALUATION.md` 與交付物放在使用者的專案。
2. **專案入口檔**：把上游 `agent/CLAUDE.md範本.md` 改寫成片專案根目錄的 `AGENTS.md`（三 Agent 共用規則主版本），另放只含一行 `@AGENTS.md` 的 `CLAUDE.md`。範本裡寫死的 `C:\AI\tools` 路徑保留，這是 runtime 的實際位置。
3. **劇本**：讀實際安裝副本的 `agent/skills/shanshiba-drama/SKILL.md`、references 與 `docs/`，寫劇本與鏡表。這一步不需要顯卡。先用 `status` 記下實際 commit；子技能的版本說明、模板與程式若矛盾，核對該副本再規劃，不拿已審查的新 head 當成本機已更新。劇本交給人看之前，先確認三件事（2026-10-31 起上游子技能另有 `references/audience-entry.md` 詳述，舊副本沒有這份就照這裡自檢）：人物、場景、故事各自寫得出「觀眾熟悉的地方」和「哪裡怪怪的」，再補一句目標觀眾在現實中真的碰過的情境；開頭 3 秒讓人看懂衝突、心裡冒出一個問題，但翻盤的答案和關鍵詞留到後面；只看分鏡草圖的前兩格、不看字幕不聽聲音，也說得出是誰、在哪裡、哪裡不對勁，說不出來就改第一鏡（劇本關卡時還沒有草圖的話，到首幀總覽那一關再用前兩張首幀做這個測試）。
4. **✅ 人工關卡 1：劇本**。
5. **填 `film.json`**：複製 `pipeline/template_local/` 成新資料夾，填角色、場景母版、每一鏡。
6. **角色、場景、首幀** → **✅ 人工關卡 2：首幀總覽**（臉與服裝一致、沒有多手多腳、背景沒有字）。
7. **配音**（路線由有沒有工具決定，見下方〈語音〉）→ **H3** → 抽格檢查換臉、多出人、鏡頭漂移，不合格就換 seed 重拍。
8. **環境音、剪接、配樂、片尾、組裝、自審五遍** → **✅ 人工關卡 3：成片**，一定給人看完整影片。

`make_film.py` 可以分段跑，已存在的產物會跳過，中斷後從斷點接著做。難的片可以在劇本與首幀之間加 Blender 預演，讀上游 `agent/skills/blender-previs/`；它只解決空間與運鏡，不解決對嘴。

## 這套流程的核心經驗（改寫自上游）

- H3 的提示詞由分鏡 JSON 經 `h3_shot.py` 組出官方格式，不手寫。
- 預設只給首幀；多人鏡再加身份參考圖，反而容易多長出一個人。
- DMAD 4 步就是定稿品質；抽到好的就用，改步數重跑畫面會變。
- 每鏡 4–12 秒；超過 12 秒，鏡頭會漂移、模型會自己切鏡。
- 沒台詞的鏡頭要給靜音音軌，否則角色會自己嘴巴動。
- 畫面上的中文一律後製疊上去，H3 寫出來的字是亂碼。
- 低頭、轉身之後臉容易換人：再做一張動作結束時的畫面當尾幀（一般 `film.json` 範本沒有尾幀欄位，要在那一鏡手寫 `h3_shot.py` spec 的 `last_frame`）。
- 先做最難的那一鏡，確認沒問題再批次。
- 不合格就重拍到合格，不靠剪掉來躲；給人看的是並排影片，數字只是備註。
- 動作描述寫清楚哪個部位、方向、幅度與次數，依開始、發展、結果安排，避免一句塞進多個互斥動作。首幀放在動作尚未發生的位置，尾幀表現完成狀態；兩者相同可能壓住位移，不以相同畫面強迫完成大動作。這是規劃檢查，不保證模型輸出，也不把固定字數或倍率當官方限制。

### 首幀與鏡頭寫法的實測補充（上游 2026-10-31～11-01）

以下是原專案的實測結論，改寫成規劃檢查；不是模型保證。

- **影片看起來像不像真人，幾乎由首幀決定**：上游固定提示詞與 seed、只換首幀時，光線、膚質、背景會一路帶到整支影片；只在影片提示詞加晃動、眨眼之類的描述則看不出差別。所以力氣花在首幀，影片提示詞照官方格式即可。
- 首幀提示詞不要堆 `photorealistic`、`8K`、`flawless` 這類字，上游測到會變成廣告臉，還會自己在黑板或杯子上加標語。改寫 3–5 個這個人才有的外觀特徵、一個實際存在的光源、看得到的皮膚紋理、手確實握住東西；不要刻意加痘疤把人變醜，要寫舊疤就註明是淡色舊疤。上游的固定段落與調整方法在副本 `docs/07_本地角色與首幀.md` 第 3b 節（新副本才有），直接讀副本，不另抄一份。
- 上游只在雲端 Image 2.5 上測過這套寫法；本流程的首幀預設是本機 Qwen，套用前先生幾張對照，確認有效再批次。
- 只拍手的插入鏡，要寫明畫面裡只有手和前臂，不要臉、頭或其他人；插入鏡的道具也不要長得像片中角色，免得觀眾誤讀。
- 不要讓人拿著東西走出畫面，H3 會把人變成殘影或憑空消失；改成人留在畫面裡把動作做完，限制句寫明人物一直在畫面內、不淡出不模糊。
- 下面兩條提到的「尾幀設成和首幀同一張」，在 `h3_shot.py` 分鏡 JSON 裡是 `last_frame` 指向首幀；一般 `film.json` 範本不會產生這個欄位，饒舌對決範本才有對應的 `last_first` 開關。照一般範本做片時，只有自己手寫 spec 才會碰到。
- **嘴巴不動**：首幀閉嘴又把尾幀設成首幀，嘴型會被鎖住；寫安靜、小聲、不動也會讓嘴張不開。先換同場已經驗證過的首幀，動作寫成每個字嘴巴都明顯張開，再換 seed；交片前把所有說話鏡的嘴部動作抽格看一遍（目前沒有現成的量測指令），動得最少的幾支重看。
- 尾幀等於首幀也會讓插入鏡幾乎不動：不需要鎖住畫面的鏡頭就不要把尾幀設成首幀；拿掉後要重新檢查切鏡與冒出旗子。上游饒舌範本另外改用非 draft 模式（14 步）重拍，但上面「DMAD 4 步就是定稿品質」仍是預設：一般範本固定走 draft（DMAD 4 步），要換模式得手寫 spec 設 `"draft": false`；步數從 4 變 14，每鏡耗時會明顯拉長（上游註記 DMAD 省下約 49–58% 時間，換算約 2–2.4 倍），Colab 上單元也跟著多，先報給使用者再做。
- 揮扇子、甩道具容易糊：道具全程拿穩，動作放在頭部與眼神。
- 環境音描述裡寫人群、歡呼，H3 會在背景畫出人。一般範本的 `soundscape` 是整支片共用一段，所以不要寫人群聲；需要觀眾聲時在剪接時另外加音效。近景背後也不要留一大片空地。
- 慢推鏡頭只推一點點（上游抓約 5%），推多了會變大特寫、臉跑掉；也不要用遮罩把背景換回首幀，人物邊緣會被切掉。
- 審片時每秒抽一格，背景突然冒人、糊掉、道具不連戲的鏡頭修好才能用。
- 首幀走雲端 Image 2.5 時，小孩靠近井邊、月台這類危險場景可能被安全機制擋下，改畫已經脫險的畫面。

### 自審與拍攝的實測補充（上游 2026-11-02～11-08）

原專案把每次被抓到的問題累積成長清單，放在副本的 `agent/skills/shanshiba-drama/references/checklists.md`、`docs/03_規則與踩坑.md`、`docs/04_自審清單.md`（新副本才有這些條目）。做片時讀副本那份全文；下面只留跨片都用得到、又容易漏的部分。這些都是單一專案的經驗，當檢查項用，不是模型保證。

**先確認實際執行的工具夠新**

- 上游 11-02 起把 Veda 稀疏注意力改成預設不開。舊版 `h3_shot.py` 只要裝了 Veda 節點，7 秒以上的鏡頭就自動開；上游量到 17 支開了 Veda 的鏡頭有 10 支在第 51／119／187 格全畫面閃一下，同鏡同 seed 關掉就沒事，代價是慢約兩成。本機 runtime 跑的是 `C:\AI\tools` 那份，不會隨 `git pull` 更新：在裡面的 `h3_shot.py` 搜尋 `VEDA_MIN_SEC = float(`（新版只在註解留下這個字，要連 `= float(` 一起搜），找得到就是舊版，設環境變數 `H3_VEDA=0` 關掉，或把副本 `tools\` 的 `h3_shot.py` 複製過去（舊檔先改名留底），複製後重跑上游 `smoke_test.py`，全部 OK 再拍。
- 新副本 `tools/` 多了四支審片工具，只看畫面、不呼叫模型。本機 runtime 用 Voice 或 H3 的 Python 從副本執行（要 ffmpeg 與 ffprobe；`framecheck`、`clipcheck` 另要 Pillow 與副本 `tools/` 的 `fonts`；`clipcheck`、`flashcheck`、`colordrift` 要 numpy）。資料夾參數一律傳 `<片資料夾>/out`，鏡頭在 `out/h3/<鏡>/clip.mp4`；傳片資料夾本身時 `flashcheck`、`clipcheck` 會查到 0 鏡卻像是通過，`colordrift` 直接報錯。Mac 這類沒有 runtime 的電腦沒有現成環境，字型路徑也只寫了 Windows 與 Linux（要設 `FONT_JH`、`FONT_JHBD`）；沒環境就照上一小節每秒抽格人工看。以下依上游程式與文件，未實跑：

| 工具 | 看什麼 | 怎麼判讀 |
| :-- | :-- | :-- |
| `framecheck.py <成片>` | 每秒一格拼成總表（單鏡可加 `--fps 2`） | 一張張看背景冒人、糊掉、道具不連戲、牆上冒旗子 |
| `clipcheck.py <片資料夾>/out` | 逐鏡和首幀的相似度 | 低於 0.7 標 CHECK，通常是 H3 自己切鏡；走位多的鏡會誤報，要看總表 |
| `flashcheck.py --clips <片資料夾>/out` | 全畫面閃爍 | 有閃的鏡不能用，程式回傳 1；背景突然變色也可能抓到 |
| `colordrift.py <片資料夾>/out` | 鏡內整體顏色漂移 | 超過門檻的鏡頭要人看，切鏡或打燈也會觸發 |

- 舊版 Ming 工具把「活著」的「著」念成 zhù：繁轉簡時這個字被原樣留下。上游 11-08 已在 `make_ming.py` 修正，同樣只在新版工具裡，舊 runtime 用 Ming 時這類句子要聽過。

**寫提示詞與首幀**

一般 `film.json` 範本的台詞與字幕共用 `text`，`setting` 整支片共用，逐鏡只能用 `extra_constraints` 加限制句。要做到範本沒有的寫法，不能改完 spec 再跑 `h3`：它只跳過已有 `clip.mp4` 的鏡頭，其他都會重寫 `spec.json`。做法是把那一鏡手寫成 `out/h3/<鏡>/spec.json` 後直接拍（以下依上游程式，未實跑）：

1. **寫 spec**：先複製同片已拍過的鏡的 `spec.json` 來改，欄位最齊。沒有可複製的，就照副本 `tools/h3_shot.py` 檔頭的欄位，再補兩個檔頭沒寫的：`"draft": true`（範本用的 DMAD 4 步；沒寫會照檔頭範例的 `"steps": 14` 走，耗時與單元約 2–2.4 倍）、`"constraints"`（`film.json` 的 `h3.constraints` 加這鏡的 `extra_constraints`）。`style`、`setting`、`soundscape` 也照 `film.json` 的 `h3` 抄。素材的相對路徑以 spec 所在資料夾為準。
2. **拍**：本機 runtime 先開 ComfyUI，再用 H3 的 Python 跑 `C:\AI\tools\h3_shot.py out\h3\<鏡>\spec.json --out out\h3\<鏡>`。Colab 用 `colab batch pipeline/<片名>/out/h3/<鏡>/spec.json --yes`，路徑以副本根為準，成品回到 spec 旁邊。全雲端同步回來的 spec 裡，`first_frame` 與音檔是 `/content/…`，要先改成本機路徑；腳本開機前會檢查 spec 與裡面的素材，找不到就停下。同一鏡用多人 `voice_refs` 時上游 `batch` 不打包，開機後才會失敗，這種鏡只能本機拍，腳本也會擋下。
3. **接回**：有了 `clip.mp4` 再跑 `h3`，它會跳過這鏡並照常收台詞。

- H3 自念的台詞：稱呼後面的逗號常讓它停約 1 秒，要連著念時，`film.json` 保留逗號讓字幕正確，手寫 spec 的 `dialogue` 拿掉逗號；句首的刪節號會變成含糊亂語，要停頓就寫「嗯，」並把閉嘴的停頓寫進動作；同一句連用兩個否定詞或出現相鄰重字，聽起來像口吃。用程式批次改台詞後，確認文字裡沒混進控制字元（上游一次壞掉 23 句，新版 `h3_shot.py` 會直接擋）。
- 沒台詞但會出聲的鏡（笑、嘆氣）也掛角色參考音，把擬聲直接寫進 `line.text`，否則 H3 會配陌生人的聲音。一般範本上字幕會顯示這個擬聲，沒有欄位能留空，`cut` 也會重寫字幕，不想顯示就先跟使用者講這個限制。擬聲和聽寫結果相似度低於 0.7 時 `h3` 會停下，人聽過確認沒問題才加 `ALLOW_REVIEW=1` 繼續。只聽不說的特寫則維持靜音音軌（範本對沒台詞的鏡會自動給），嘴才會閉著。
- `setting` 和環境音都不要寫 crowd、chatter、murmuring、students 這類字；鎖尾幀也擋不住背景被畫上人。特寫的 `setting` 只寫眼前失焦的背景，寫大場面會被拉成遠景（要逐鏡不同就用上面的手寫 spec）。沒台詞的短反應鏡最常自己切到別的構圖，限制句加上不要旗幟、標語與國徽。
- 背後有門口、走廊、窗內房間就容易有人走過，改貼牆或拉上窗簾；同一場連三個 seed 都冒人，就改首幀，不再抽。
- 走路鏡的首幀畫站定、雙腳併攏，動作逐步寫步數，首幀畫在跨步中間只會定住晃動；不是重點就不要寫快走，快走時腿和衣物會糊（要用 14 步見上方尾幀那條的做法與耗時）。
- 手與身體逐張查首幀：背對鏡頭時常左右手相反，不演戲的手藏起來；手要從肩膀一路連得起來；回頭時頭和肩的夾角不超過約 90 度，寫成腳腰肩頭一起轉；拍照的人鏡頭朝被拍者、螢幕朝自己；作揖握拳這類手部特寫盡量收進袖子。
- 連戲：通話中每一鏡的首幀都要有電話，直到掛掉；同場首幀並排比髮型與帽子，提示詞不要寫會改髮型的字。

**劇本與內容**

- 畫面上要讀的字超過約 8 個字就要有人念出來，鏡長配合念的長度。
- 真實案例不能只丟結論，第一次聽的人要知道前因，需要時拆成前因、回應、結論三鏡。片中給的具體做法、職稱、職務歸屬要查得到依據；題材有相關新聞或政策時，寫劇本前先查，官方用語照引，上片前再查一次。
- 雙語片先列每個角色講哪種語言給使用者確認，不要把「所有對話」套到每個人。
- 一個人連講超過約 30 秒，插 1–2 個聽者反應鏡，優先選後面有戲的人。
- 新配角的參考音，先給使用者聽過才拍。

**聽寫、混音與時間**

- 聽寫只驗字、驗不出聲調，也可能把前後鏡的聲音併進來或漏掉短句。整片聽寫標記的句子要逐句回單鏡重聽，只差一個字也要看；畫外念白也要逐字比對，同一個字別鏡念對不代表這鏡也對。破音字先查教育部辭典，整句查不到再看單字條目的書證，都沒標音就列給使用者定。同一鏡有沒有疊音或第二個人跟著念，聽寫看不出來，要實際聽或看頻譜。
- 關掉原聲的鏡是完全無聲，要墊同場底噪；沒台詞的笑聲、掌聲不可比台詞大聲；蒙太奇或主題曲段落把 H3 原聲關掉，否則會有含糊人聲。
- 兩句空檔不到 1 秒時，配樂不要放開又壓回去，會變成一聲悶響。換畫面時音樂不要跟著斷，片尾用同一條混音慢慢淡出，不要突然換成純伴奏。
- 換了某一鏡的版本，字幕時間要重算，字幕和實際開口差超過約 0.6 秒就修。修剪鏡尾可能少 1 格，往後會累積錯開，要比對總格數；字幕掛到下一鏡就是徵兆。

### 選用：替換已拍好鏡頭裡的角色（換角色／換頭）

用在鏡頭本身已經合格（場景、動作、對嘴都好），只是人要換掉的時候，例如同一支片換主角，或某一鏡的臉跑掉了。上游 2026-11-01 起的 `tools/h3_edit.py` 多了兩種做法，用社群作者 Alissonerdx 訓練的 LoRA，把原片整段當成引導畫面：

| `recipe` | 換掉什麼 | 留下什麼 | LoRA 授權 |
| :-- | :-- | :-- | :-- |
| `body_swap` | 整個人：臉、頭髮、身形、服裝 | 場景、鏡頭、動作、表情、原音 | BFS Character Swap Community License 1.1：個人、教學與商用都可以，做出來的影片可以公開或販售；年營收超過 100 萬美元的組織拿來商用時，要在片尾或說明標示作者與 LoRA 並附模型頁連結；不能單獨販售權重，也不能做成 API 或 SaaS 服務 |
| `head_swap` | 只換頭 | 身體、服裝、表演、原音 | **沒有標示授權**（上游 2026-11-01 查證時，模型頁的授權清單沒有列它；等同保留所有權利）：只當自己測試，公開或營利前請使用者自己確認 |

兩個都是 H3 的衍生作品，H3 的授權、地區與 AI 標示規定照樣適用（見 [licenses-and-limits.md](licenses-and-limits.md)）。

**先過四關**：

1. **人物與原片都要有權利**：新角色只能是專案自己的角色，或本人同意、使用者有權使用肖像的真人；不換成公眾人物或其他人的臉（上游 `h3_edit.py` 開頭寫的規則，與 [licenses-and-limits.md](licenses-and-limits.md)〈先確認的四件事〉第 4 點一致）。被換的原片也要是使用者有權使用的素材，例如自己用 H3 拍的鏡頭。
2. **只有本機 runtime 能跑**：要 Windows＋NVIDIA、已照上游裝好 H3。Colab 雖然會把整個 `tools/` 一起上傳，但雲端沒有呼叫它的入口，雲端安裝也不下載這兩個 LoRA；Mac 也不行。
3. **實際執行的那份要夠新**：真正執行的是 runtime 裡的 `C:\AI\tools\h3_edit.py`，它是安裝時從副本複製過去的，`local_film_setup.py install` 的 `git pull --ff-only` 只更新副本、不會更新它。先 `install` 更新副本，再在 `C:\AI\tools\h3_edit.py` 搜尋 `RECIPES`；找不到就把副本 `tools\` 裡的 `h3_edit.py` 與 `h3_shot.py` 兩個檔複製到 `C:\AI\tools`（recipe 會呼叫 `h3_shot.py`），舊檔先改名留底。只複製這兩個就好；要整個 `tools\` 重新複製也可以，但之後要再跑一次 `groq-pick --enable`，否則 Groq 版挑音會被蓋回原版。新版 `h3_shot.py` 也會改到一般鏡頭的生成方式（例如上游 11-02 改了預設值），複製後先重跑上游 `smoke_test.py`，全部 OK 再拍。
4. **下載要先問**：兩個 LoRA 合計約 390MB，清單是副本的 `setup/downloads_swap.json`。先把大小和上表的授權講給使用者聽，同意後才在副本的 `setup` 資料夾用 H3 的 Python 跑 `download.py downloads_swap.json`；上游下載程式會比對清單裡的 SHA-256。

**怎麼做**：在那一鏡旁邊寫一份 `edit.json`，至少有 `source_video`（原片）、`identity_image`（新角色的定妝照）、`recipe` 與 `details`。`details` 用英文寫：`body_swap` 從頭寫到腳、第一個字是性別、不加冠詞與句點；`head_swap` 只寫臉和頭（臉型、膚色、眼睛、髮型、眼鏡）；沒寫 `details` 時程式會改用 `new_desc`。`describe`、`old_desc`、`style`、`setting`、`soundscape` 在這兩種做法下不會用到。先加 `--dry-run` 只產生 `prompt.txt` 給人看，再正式跑：

```bat
C:\AI\H3\venv\Scripts\python.exe C:\AI\tools\h3_edit.py edit.json --out <輸出資料夾> --dry-run
```

**上游實測與注意**：

- 新舊角色長得差很多時換得動，台詞近景也能留住場景、其他人和原音；兩個外型很像的人（同年齡、同制服）換不太動。
- `head_swap` 會讓畫面色調偏暖，和前後鏡頭並排檢查，必要時在剪接時調色。
- 原片會被裁成 17 的倍數再加 5 格，至少 22 格；尾巴最多少 16 格（約 0.7 秒），聲音也跟著變短，剪接時對一下長度。上游一律當 24fps 處理（H3 拍的鏡頭就是 24fps），其他來源的影片先轉成 24fps 再換，否則長度和原音會對不上。
- 換完的鏡頭照常跑抽格、聽寫與自審；`TOOL_EVALUATION.md` 的 `gen-local-ai-film` 列寫明用了哪個 `recipe`、LoRA 名稱與授權。

### 選用：只換念錯的字（`vc_swap.py`，上游 2026-11-07）

只錯一兩個字、其他都好時，不用整句重配，也不用重拍。上游工具先用強制對齊找到那個字，讓 Ming 用角色參考音念含這個字的短句，切下來移調、拉成原長度接回，再整句換聲抹平接縫。整句長度不變、嘴型照舊，最適合聲調錯和破音字；嘴型差很多的字要另外看畫面。

只用在照上游 H3 自念或固定音軌的片。全片走 `voice-reply` 時，念錯字用下方〈工具無法使用時：voice-reply 固定音軌〉的 `vr_text` 重念。

**先過四關**：

1. **只有本機 runtime**：要 Windows＋NVIDIA 的 Voice 環境，分軌、對齊、Ming、換聲都在本機跑。Colab 沒有呼叫它的入口，Mac 也不行。
2. **Ming 與換聲要先裝好**：Ming 照上游 `AGENT_SETUP.md` 2f 選裝，要先經使用者同意；`vc_swap.py` 會呼叫 BreezyVoice 環境跑 `cosy_vc.py`，先確認上游安裝步驟都完成。
3. **工具要夠新**：`C:\AI\tools` 不隨 `git pull` 更新。找不到 `vc_swap.py` 時，把副本 `tools\` 的 `vc_swap.py`、`pron_check.py`、`make_ming.py`、`cosy_vc.py`、`breeze_tailfilter.py`、`asr_pick.py` 複製過去，舊檔先改名留底。這台用過 `groq-pick --enable` 的話先跑 `groq-pick --status`，顯示要更新就重跑 `groq-pick --enable`：舊版 Groq 挑音沒有把上游的工具函式接出來，Ming 碰到要重審的句子會中斷。
4. **下載與授權**：第一次執行可能自動下載兩個模型：對齊用的 MMS_FA，以及聽寫用的 faster-whisper `large-v3`（約 3GB）。`vc_swap.py` 與 `asr_pick.py` 載入 `large-v3` 時沒指定上游安裝步驟用的 `C:/AI/Voice/models/whisper`，所以預設快取沒有時會再抓一份（依上游程式，未實跑）。先告訴使用者這兩項，同意後才跑。MMS_FA 是 CC-BY-NC 4.0，營利作品不能用（見 [licenses-and-limits.md](licenses-and-limits.md)）。參考音要是自己有權利的聲音。

**怎麼做**：在 `out/h3/<鏡>/` 寫一份 `job.json`，路徑都相對於它：`src`（`clip.mp4`）、`line`（來源實際念的整句，念錯的字照正確字寫）、`ref`（`../../voice/ref_<角色>.wav`）、`ref_text`（該角色 `film.json` 的 `voice_sample`；範本的參考音旁邊沒有 `voice_profile.json`，省略會報錯）、`swaps`（`[{"at": "定位片段", "char": "要換的字"}]`）、`out`（`clip_fixed.mp4`），其他欄位看檔頭說明。再切到 `out\h3\<鏡>\` 裡，用 Voice 環境執行，以下依上游程式，未實跑：

```bat
C:\AI\Voice\venv\Scripts\python.exe C:\AI\tools\vc_swap.py job.json
```

**判讀**：看 `clip_fixed_vcswap/report.json`，拉長倍率超出 0.7–1.4 就改 `tts` 寫法重跑；接縫一定要人聽。要移調 5 半音以上，或換完的字和下一個字中間斷掉時，上游改成 Ming 用同一個參考音把短句整句重念、多抽幾支再挑。

**接回成片**：人聽過接縫後，把 `clip.mp4` 改名留底，`clip_fixed.mp4` 改名成 `clip.mp4`，先開 ComfyUI，再跑 `h3`（不會重拍，會重新收這句台詞）、`edl`、`cut`、`review`。固定音軌的句子則是 `src` 放那句的 wav、`out` 放新的 wav，人聽過後換掉 `voice_picks.json` 指的音檔，再跑 `edl`、`cut`、`review`。

### 選用：最後手段修壞鏡（Gemini Omni 1.2 Flash，上游 2026-11-07～08）

重抽、鎖尾幀、換首幀都修不好的鏡頭（背景冒人、冒旗子、多出道具），才考慮把那一鏡送去改片。只當修片工具，不拿來生成正片，也不自動使用。這裡只支援**使用者自己在 Google Flow 操作**。上游也用過 Gemini API，但本 skill 沒有呼叫腳本，Agent 不自己打 API；要走 API 得先另外整合並驗收。

**每次都先問使用者同意這兩件事**：

- **費用**：Flow 依方案點數扣，送出前看畫面顯示的點數，報給使用者，每試一次都算。比較基準：API 模型 `gemini-omni-1.2-flash` 沒有免費層，輸出 720p 每秒約 0.07 美元，上傳的影片另計輸入費（2026-11-09 讀 Google 官方價目頁，價格會變）；上游估算約是 Colab 跑 H3 的 16–35 倍。
- **上傳**：鏡頭會送到 Google 處理。H3 的授權排除美國、歐盟、英國、南韓，也涵蓋產出的散布與展示，送出前把這點講清楚，由使用者決定。未公開或機密素材不上傳。

**怎麼做**（以下依上游程式判斷，未實跑）：

1. 把 `out/h3/<鏡>/clip.mp4` 的路徑給使用者，請使用者在 Flow 選 Gemini Omni 1.2 Flash、上傳這一鏡，提示詞寫短句，上游用的是「Remove X. Keep everything else exactly the same.」。
2. 成品下載成同資料夾的 `clip_omni.mp4`，用 `ffprobe` 比對新舊長度。比原鏡短就不接回：`edl` 用實際長度裁切，後面的動作或句尾會不見。
3. 解析度不用轉：`cut` 會把每一鏡統一縮放成 1920×1080、24fps。Omni 輸出 720p、H3 原鏡是 1344×768，比例略有差，接回後要和前後鏡抽格比對有沒有黑邊或構圖跑掉。
4. 接到片子裡，一律保留原鏡的音軌（`h3` 會從 `clip.mp4` 重新收台詞）並裁成原鏡長度：先把 `clip.mp4` 改名 `clip_orig.mp4`，再跑 `ffmpeg -i clip_omni.mp4 -i clip_orig.mp4 -map 0:v:0 -map 1:a:0 -t <原鏡秒數> -c:v libx264 -crf 12 -c:a copy clip.mp4`。
5. 重組成片：本機 runtime 先開 ComfyUI，再跑 `h3`（不會重拍）、`edl`、`cut`、`review`；全雲端用 `colab film pipeline/<片名> h3 edl cut review --yes`，大小不同的 `clip.mp4` 會重新上傳、蓋掉雲端那份。機器已被收回時要先 `colab start --yes`，會再付開機費，`out/` 也會整包重傳（見 [colab-cloud.md](colab-cloud.md)），先告訴使用者。

**限制（上游 2026-11-07～08 實測）**：橫式片能修乾淨，直式上傳 5 次全被擋（沒給原因、沒扣點）；整個畫面會重畫，臉相似度約 0.85–0.93，有台詞的鏡要再查嘴型；不能給角色參考音。修完照常跑抽格與自審，`TOOL_EVALUATION.md` 實際用到的那一列寫明哪幾鏡用了它與實際花費，片尾工具名單也要列上。

## 與全域規則的接法

### 語音

| 用途 | 走哪條路 | 備註 |
| :-- | :-- | :-- |
| 角色台詞：有工具時（預設） | 有 Colab，或裝好上游 runtime 的 NVIDIA 電腦：整支片照上游的軟體預設。`h3_ref` 讓 H3 拿角色參考音自念；抽 2–3 次仍念錯的句子照上游改單句 `fixed` 固定音軌：原專案 10-29 起的新預設是 Ming-3.0-TTS，用不了 Ming 時退到 BreezyVoice（上游 `voices`），也可以請人錄那一句（錄好的音檔和 Ming 一樣，手動整筆寫進 `voice_picks.json` 再重拍那一鏡）。參考音照上游：全部台詞都是 `h3_ref` 時跑 `voices`，用 Breeze TTS 2 設計（非商用授權），或改用本人同意、自己有權利的錄音（放成 `out/voice/ref_<角色>.wav`，錄音內容要和 `film.json` 該角色的 `voice_sample` 一字不差，上游會跳過已存在的檔）；先確認實際 runtime 支援 | H3 跑完上游會分離人聲、聽寫比對原文。這條路的聲音不經本 skill 的 `check`／讀本，成片仍要人實際聽過。上游的 `make_film.py` 沒有 Ming 這一步：本機要用 Ming 得先經使用者同意、照上游 `AGENT_SETUP.md` 2f 選裝，再對念錯的那一句：在 `line` 加 `"voice_mode": "fixed"`，手動跑 `make_ming.cmd jobs.json`，把結果整筆寫進 `voice_picks.json` 的 `"<台詞序號>"`（`file` 指向新音檔，拿掉舊的 `source: "h3"` 與 `at`，上游 `edl` 靠它們決定開口時間），不要跑 `voices`；刪掉 `out/h3/<鏡>/clip.mp4`，再跑 `ONLY=<鏡> h3` 讓 H3 照音軌對嘴。注意：上游 `voices` 會把所有 `fixed` 句子都用 BreezyVoice 重念並寫進 `voice_picks.json`，已經用 Ming 修好的句子也會被蓋掉，而那一鏡的 `clip.mp4` 還在、`h3` 不會重拍，聲音和嘴型就對不上；所以同一支片已有 Ming 句子、又要讓別的句子走 BreezyVoice 時，先備份 Ming 那幾筆 `voice_picks.json`，跑完 `voices` 再寫回。Colab 上一般短片沒有呼叫 Ming 的指令，所以 Colab 上念錯的句子直接走 BreezyVoice：加 `fixed` 後跑 `voices`（它只念 `fixed` 的句子，參考音已存在會跳過），再重拍那一鏡（Colab 上重拍要先清掉雲端那份，見 colab-cloud）。上游不給 stage 會整條跑完，之後一律明列 stage |
| 角色台詞：工具無法使用時 | 才改走 `voice-reply` 與真人克隆路線。完全沒有工具、走雲端 H3 參考模式時，需要的角色聲音改用 `voice-reply` 產生（每個角色先問男聲或女聲），要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`）；整支片改 `fixed` 時不需要參考音。完全沒有 Colab 或 NVIDIA：走下方〈不用 Colab〉，台詞用 `voice-reply`，要克隆的聲音直接 `voice-reply --breeze-profile`，每一鏡用雲端 H3 的參考模式照配音對嘴。有工具跑 H3、但念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，且使用者同意整支片改走：整支片的 `voice_mode` 設成 `fixed`，刪掉所有已用 `h3_ref` 拍好的有台詞鏡頭（`out/h3/<鏡>/clip.mp4`；Colab 上要清掉雲端那份），用 `film_voice_reply.py`，由真人擔任的角色走克隆路線（見下方第 4 點） | 聲音引擎與台詞模式分開確認；這條路不跑 `voices`（有 `fixed` 句子時它會用 BreezyVoice）。角色性別與年齡不猜測 |
| 由真人擔任的角色（工具無法使用時） | 只用本人同意、已經建好的克隆 profile：`film_voice_reply.py make` 加 `--profile 角色=<name>`，那個角色的台詞經 `voice-reply --breeze-profile <name>` 念（引擎選法見下方第 4 點；停下後經使用者同意改本機 VoxCPM2），見下方〈工具無法使用時：voice-reply 固定音軌〉第 4 點 | 使用者指名要那個人的聲音才用，台詞先給本人看過。不用先跑 `voices`。不把真人錄音當 BreezyVoice 的零樣本參考音，也不換成別人的聲音 |
| 旁白、片頭片尾口播 | `voice-reply --use narration` 旁白路線，先問男聲或女聲 | 機密文字用 `--engine say` |
| 挑音用的發音對照 | 上游用 edge-tts 的 zh-TW 聲音當對照 | 與全域 Edge-TTS 路線一致；只用來比對，不進成片 |

#### 工具無法使用時：voice-reply 固定音軌

這一節用在有工具跑 H3、但念錯的句子 Ming、BreezyVoice 都救不回來、也沒人能錄，使用者同意整支片改走固定音軌的時候。改走前先刪掉所有已用 `h3_ref` 拍好的有台詞鏡頭，否則 `h3` 會跳過它們，`check` 也看不出來。`fixed` 路線的 `voices` 會產生 BreezyVoice 完整台詞；`scripts/film_voice_reply.py` 取代它，用共用入口產生完整固定台詞與 `voice_picks.json`，不改上游程式。

上游新版將 `film.json` 的 `voice_mode` 預設為 `h3_ref`（由 H3 自行念詞），工具可用時本 skill 就照上游走這條路，不經本腳本。改走 `voice-reply` 時，先把全域 `voice_mode` 設為 `fixed`，並確認每個有台詞鏡頭解析出的模式也都是 `fixed`；同一支片不混用，逐句覆寫成其他模式會被 `film_voice_reply.py make` 與 `check` 擋下。

照上游走 `h3_ref` 時，規劃上要注意（2026-10-24 上游版本，以實際副本為準）：

- 讀本改成只有草圖與字幕的靜音版，不先合成聲音；上游 `assemble_read.py` 會依台詞字數估每鏡 H3 長度，取「中文字與英數字數 ÷ 3，再加 2 秒」、鏡表秒數與 3 秒三者中最大的，再往上進位到 0.5 秒。算出來超過 12 秒的鏡要拆。
- 估得偏長沒關係：上游實測有一部分句子晚 1.5–2 秒才開口，剪接時照實際開口點裁掉空白。
- 新版 `h3_shot.py` 允許同一鏡給兩到三位說話者各自的參考音（`audio.voice_refs`，最多 3 個）；舊副本只接受單一 `voice_ref`。用之前先在副本的 `tools/h3_shot.py` 搜尋 `voice_refs`，找不到就是舊版。
- 這條路的聲音不經本 skill 的 `check`，本機 `table_read.py` 也只處理固定音軌；成片仍要分離人聲、聽寫比對原文並讓人實際聽過。

```bash
V="{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/film_voice_reply.py"
python3 "$V" make <片資料夾> --gender zhe=male --gender chen=female
python3 "$V" make <片資料夾> --gender chen=female --profile host=<name>   # host 由真人擔任
python3 "$V" check <片資料夾>
```

1. **先問每個說話角色要男聲還是女聲**，加 `--gender 角色=female|male`。少一個就停下並列出角色的 `voice_design`，不從描述猜。
2. **全片一個引擎**（由真人擔任的角色除外，見第 4 點）：角色台詞和旁白走同一條 `voice-reply --use narration` 路線（2026-11-01，引擎順序見 `knowledge/聲音生成路由.md`），全片從第一個能用的引擎起跑。Breeze Blue 每個性別只有一個聲音，同性別的角色會撞聲，腳本會停下來讓使用者決定接受（`--allow-same-voice`）或改從 Edge 起跑再用 `--voice`／`--pitch` 拉開。某一句失敗先用同一個引擎重試兩次（Edge 偶爾會回「沒收到音訊」），還是掉到下一個引擎（額度、網路）才全片改用那個引擎重念；同一個角色中途換了聲音也一樣重試，重試後還是不同就停下。機密台詞加 `--engine say`，走 voice-reply 的本機語音（Apple 神經語音；女聲沒裝時退成 macOS `say`，男聲沒裝就停），不上傳。
3. **同性別的角色會撞聲**：腳本會停下。先各產一句試聽給使用者挑，再加 `--voice 角色=zh-TW-HsiaoYuNeural`（Edge 的另一個女聲）、`--pitch 角色=+20Hz`，或使用者接受同一個聲音時加 `--allow-same-voice`。指定聲音或音高時全片用 Edge-TTS。
4. **由真人擔任的角色**：使用者指名要某個人的聲音，而且那個人已經同意並建好克隆 profile（`voice-reply` skill 的 `breeze-voice clone`）時，加 `--profile 角色=<name>`。這個角色不用 `--gender`（讀 profile 的性別），也不能加 `--voice`／`--pitch`／`--rate`。先跑 `--dry-run`，它會列出這個角色要念的每一句，先給本人看過，不讓真人的聲音說本人不會說的話。克隆角色不算進「全片一個引擎」，每個克隆角色自己用一個克隆引擎：
   - `engines.json` 打開 Ming 或 BreezyVoice、而且 profile 有 `local_clone_consent` 時，先用那個引擎克隆（失敗就停，不自動換）；否則先走 Breeze Blue 雲端克隆。走 Breeze 時腳本會關掉 voice-reply 的本機備援，所以 Breeze 失敗（額度、網路）幾秒內就停下，不會自己跑起一句約 18 分鐘的本機 VoxCPM2。網路錯誤先重試兩次，額度用完不重試。
   - 停下後由使用者選：自己領 Breeze 額度後重跑 `make`，念好的句子會保留，從停下的那句接著念；或同意等本機克隆，加 `--local-clone 角色`，這個角色的**全部**台詞改用本機 VoxCPM2 重念，同一個角色不混用兩種克隆。profile 沒有 `local_clone_consent` 就沒有本機這條路。
   - 機密台詞（`--engine say`）的克隆角色照路由檔克隆那列的機密文字走法，跳過 Breeze Blue 雲端克隆，取 `engines.json` 打開、而且標記 `"local": true` 的第一個本機引擎（profile 要有 `local_clone_consent`；Colab 或遠端 runner 不算），都沒打開就停下回報，不上傳。Arry 的 MacBook Air 三個都關閉，所以會直接停。
   - 兩條都不通就停下回報，不換成別人的聲音。兩個角色用同一個人的克隆也會停下，使用者接受才加 `--allow-same-voice`。
   - 私人 voice ID 不寫進片資料夾：manifest 與 `voice_picks.json` 只記 profile 名稱。
5. **輸出**：`out/voice/vr/line<i>.wav`（48 kHz、單聲道、16 bit，頭尾靜音照上游挑音的做法只留 80／150 毫秒，峰值 −3 dBFS）、`out/voice_picks.json`、`out/voice/vr/manifest.json`（引擎、聲音、每句的雜湊）。`voice_picks.json` 寫的是片資料夾內的相對路徑，所以 `make_film.py` 一定要在片資料夾裡執行（上游 README 與 `colab film` 本來就這樣做）。已經念好、內容沒變的句子會跳過，`--force` 全部重念。
6. **念錯字**：在那一鏡的 `line` 加 `"vr_text"`（只給 voice-reply 念的寫法，例如換成同音字），重跑 `make`。上游的 `"tts"` 欄位是 BreezyVoice 的注音寫法，這裡不用。
7. **`check`**：不連網、不用顯卡。確認每句音檔的格式與頭尾靜音、`voice_picks.json` 沒被換掉；照 `make_film.py` 的算法排出每鏡 H3 秒數、成片時間軸與字幕起訖，抓超過 12 秒的鏡頭、台詞重疊、台詞被鏡尾切掉；片尾名單還寫 BreezyVoice／Breeze TTS 2 時，會給出要改成的文字（例如 `["Edge-TTS（曉臻、雲哲）", "配音"]`）。有克隆角色時另外核對：一般角色只用一個引擎、每個克隆角色只用一個克隆引擎；片尾名單要有那個角色的克隆聲音卡（例如 `["主持人：<name> 本人聲音 AI 克隆（Breeze Blue）", "配音"]`），沒寫就擋下，因為真人聲音的 AI 克隆一定要標示。`make` 停在中途時 `check` 直接停下。印出 `RESULT … ok=yes` 才往下。改了 `film.json` 或重念後要重跑。
8. **之後的 stage 一律明列、不含 `voices`**。本機 runtime：在片資料夾裡 `make_film.py h3`，再 `amb edl music ending cut review`；不給 stage 會連 `voices` 一起跑，把台詞換回 BreezyVoice（`check` 會抓到）。Colab：`voice-reply` 在本機合成，再 `colab film pipeline/<片名> h3 --yes`；`colab film` 會擋沒給 stage 或含 `voices` 的呼叫，`h3`、`amb`、`edl`、`music`、`cut`、`review` 也要有通過且之後沒改過的 `check` 才放行。
9. **交付**：寫 `check` 回報的實際引擎與聲音；`TOOL_EVALUATION.md` 的語音列選 `voice-female-route`／`voice-male-route` 與實際引擎那一列，有克隆角色時 `voice-voxcpm2` 也標 `selected`（寫實際走 Breeze Blue 還是 VoxCPM2），`voice-breezyvoice` 標 `not-needed`。照上游走 `h3_ref` 時，台詞記在 `gen-local-ai-film`／`gen-colab-ai-film` 那一列的理由裡：H3 依參考音自念、參考音的來源（Breeze TTS 2 或錄音）、念錯改用的固定音軌與實際引擎（Ming 或 BreezyVoice）；有用到 BreezyVoice 時 `voice-breezyvoice` 標 `selected`，否則 `not-needed`。

Windows runtime 沒裝 `voice-reply` 時，腳本會改用 skill 裡的 `voice_reply.py` 搭配上游的 `C:\AI\Voice` 環境（有 edge-tts，沒有 ElevenLabs 與 Breeze Blue 套件：沒有 Breeze key 時旁白路線會停在 ElevenLabs（exit 3），先問使用者，或設 `VOICE_REPLY_ELEVENLABS=skip` 讓整支片從 Edge-TTS 念）；這條路還沒在 Windows 實測。

`check` 會唯讀解析這支片實際的 `make_film.py`，以已知 EDL 函式簽章辨識舊版連續修剪或新版 24fps 對齊；不是憑目前 upstream head 猜版本。未知算法或不同 FPS 直接停止，先核對再擴充。`check.json` 記錄算法、runtime 與設定／音檔雜湊；敏感 stage 重新檢查 `fixed`、必要雜湊與報告格式，舊報告需重跑。秒數是依 H3 規格估算的 `planned-h3-spec`，實際生成後仍須重建 EDL、自審與聽看同步。

#### 選用：生成前讀本試映

先通過既有工具評估、核准鏡表與首幀，再取得已選語音路線的台詞音檔及新的 `check ok=yes`。讀本只組合現有圖與聲音，不建立新 provider、不呼叫 H3、不自動重念或上傳。固定 16:9，跨鏡提前開口的複雜剪接會拒絕，需先調整讀本鏡表。

```bash
python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/table_read.py" <片資料夾> --frame s01=<首幀1.png> --frame s02=<首幀2.png> --out <專案>/100_Todo/projects/<片名>/table-read.mp4 --dry-run
```

核對列出的每鏡與預計總長後，移除 `--dry-run` 本機輸出。每個鏡頭都需提供 `--frame`；目的地已存在會停止。看讀本時檢查台詞是否太長、停頓是否合理、鏡頭有沒有值得生成的動作；它沒有 H3 動作或對嘴，不能替代最終成片驗收。

### 語音轉文字

- **挑配音候選：Groq 優先**（2026-10-09 使用者決定；只在走到 BreezyVoice 備案時用到，H3 自念、Ming 與 `voice-reply` 都不經這一步）。`local_film_setup.py groq-pick --enable` 把 `C:\AI\tools\breezyvoice_pick.py` 換成本 skill 的 `groq_pick.py`，原版另存為 `breezyvoice_pick_local.py`。上游的判斷規則、腔調比對、挑選與去靜音都照原版，只有聽寫改送 Groq `whisper-large-v3-turbo`。沒有金鑰、金鑰被拒、一直被限速或網路失敗時，剩下的候選自動改用上游的本機 faster-whisper。實際引擎、各用了幾次與 Groq 失敗原因寫在 `out/voice/bv/asr_engine.json`，交付時要回報。
- 代價：每句 8 個候選都會上傳 Groq，一支 50 句的片約 400 次請求，會用掉額度，免費方案可能要等限速；Groq 的模型和上游調校門檻時用的 `large-v3` 不同，`needs_review` 的句數可能變多或變少。要回到上游原樣就 `groq-pick --disable`。
- 金鑰：環境變數 `GROQ_API_KEY`，或 `~/.codex/secrets/groq_api_key`（Windows 是 `%USERPROFILE%\.codex\secrets\groq_api_key`），不印出、不寫進專案。
- 上游更新後重新複製 `tools\` 時，Groq 版會被原版蓋回去；照做一次 `groq-pick --enable` 即可，`--status` 可以確認目前是哪一版。
- 自審（`review.py`）與環境音確認仍照上游用本機 faster-whisper；這兩步不在這次的決定範圍內。
- 全雲端（Colab）時，挑音、自審都在雲端機器上用上游的 faster-whisper；Groq 金鑰不傳到雲端機器，所以這段不是 Groq 優先，交付時照實回報。
- 字幕文字來自劇本台詞本身，不需要轉錄。
- 若要從最終音訊產出正式逐字稿或 SRT（例如給別的工作流使用），改走全域 STT 路線：`video-processing-automation/scripts/transcribe_preferred.py`（Groq 優先、faster-whisper 備援），並回報實際引擎。

### 生圖

- 角色定妝照、場景母版、首幀照上游用本機 Qwen 模型生成；這些圖要跟 H3 用的參考圖一致，不換成其他生圖路線。
- 封面、縮圖等不進 H3 的圖，可走全域 `image-generator`。
- 上游的 `img25.py`（雲端 OpenAI Image 2.5）只在使用者明確要求時使用；金鑰放 `~/.codex/secrets/openai_api_key`，執行當下載入成環境變數，不印出、不寫進專案。

### 格式與標示

- 16:9 是這套流程的固定規格。要 9:16 版本時，上游的做法是重新生成，不裁切；而且只在使用者明確要求時規劃。
- 片尾的工具名單要列出用到的模型，並標示 AI 生成（MiniMax H3、MiniMax Music 3 的使用規範要求）。

## 沒有 NVIDIA 的電腦

Mac、一般筆電不跑本機 runtime，有兩條路。

### A. Colab 全雲端（有 Google AI 方案或 Colab 單元時優先）

整條原流程（Qwen 首幀、角色參考音、H3 自念台詞、Music 3、放大、剪接、自審）在租來的 G4 上跑，成品與本機版一致，同一角色的長相也由同一套參考圖鎖住。順序：`colab start --yes`（完整安裝）→ `colab smoke --yes` → 分段 `colab film pipeline/<片名> <階段…> --yes`，每段之間停在人工關卡給使用者看，最後 `colab stop`。每一段先報花費再加 `--yes`；第一次開機前要有使用者的授權地區確認。細節與花費見 [colab-cloud.md](colab-cloud.md)。`TOOL_EVALUATION.md` 選 `gen-colab-ai-film`，`gen-local-ai-film` 標 `unavailable`。

### B. 不用 Colab：`media-asset-kit`

使用者沒有 Colab 單元、或不接受 H3 在 Colab 的授權地區風險時：

| 環節 | 改用 | 注意 |
| :-- | :-- | :-- |
| 劇本、鏡表 | 上游 `shanshiba-drama` 子技能 | 和原流程相同 |
| 角色定妝照、首幀 | Agent 內建生圖（`image-generator`） | 原流程的 Qwen 首幀要 NVIDIA；換生圖路線後同一角色的長相要人工把關 |
| 台詞配音 | `voice-reply`（每個角色先問男聲或女聲）；要克隆的聲音走 `voice-reply --breeze-profile`（克隆順序見 `knowledge/聲音生成路由.md`） | 參考聲音規則同上方〈語音〉 |
| 每一鏡影片 | `minimax_h3.py run --shot <鏡頭 JSON>` | 按秒計費；整支片先 `estimate --count` 給使用者看總價。有台詞的鏡頭用參考模式照 `voice-reply` 配音對嘴；首幀模式會讓 H3 自己念台詞，聲音不受男聲／女聲路線控制，只在使用者被告知後同意時才用 |
| 2K | `minimax_h3.py regen`（768P→2K） | 取代原流程的 NVIDIA 放大 |
| 音效、拆配樂人聲 | `media_kit.py sfx`、`media_kit.py stems` | 音效庫與原流程同一份 |
| 配樂、剪接、字幕 | `code-animation-video` 的原創配樂、`video-processing-automation` | Music 3 雲端 API 已不開放新用戶 |

B 路線不能用 `make_film.py` 整支自動跑；一鏡一鏡做好後交給剪接流程。**也不要在這種電腦上直接執行上游 `make_film.py`**：它偵測到顯卡跑不動時會自己把 H3 送到 Colab，繞過花費關卡。`TOOL_EVALUATION.md` 的 `gen-local-ai-film` 標 `unavailable`，選 `gen-minimax-h3-cloud`，`gen-colab-ai-film` 寫明不用的理由。

## 交付前檢查

- `TOOL_EVALUATION.md` 通過驗證，且實際用到的那一列（本機 runtime 是 `gen-local-ai-film`，Colab 是 `gen-colab-ai-film`）寫明實際用了哪幾段。
- 三個人工關卡都有使用者的確認紀錄。
- 上游自審五遍（抽格、聽寫、雜訊、黑畫面與響度、切點）都跑過，結果放在 `review/`。
- 片尾有 AI 生成標示；營利用途已換掉非商用元件。
- 台詞走 `voice-reply` 時，`film_voice_reply.py check` 最後一次是 `ok=yes`，交付說明寫實際引擎。
