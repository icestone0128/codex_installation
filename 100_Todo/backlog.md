# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## Engineering Methods 上游提案（12-11）

本輪基線 `26fa27ad`；核對報告在 `100_Todo/archive/上游深度核對/20261211-engineering/`。1–6 項 12-11 23:28 Arry 指示「執行所有提案」，當晚 5 項完成、1 項驗收未過退回：

1. ✅ GitLab：裝了 glab 1.138（Homebrew）。讀原始碼與實跑確認 `glab issue view --comments` 在非終端機下也會印本文（和 gh 不同），範本不用改；另依 `--help` 校正 `mr list -F json`（原本寫 `-O`，錯）、`issue create --description-file --yes`、implement-spec 的 `glab mr update --description-file`。讀留言要登入，本機未登入。
2. ✅ research：`research-worker` 代理類型（12-12 定案）不能開代理也不能執行程式。Claude 版只有讀取與網頁工具（沒有 Agent、Bash、Write、Edit），筆記全文寫在回報裡由派它的 session 存檔；Codex 版角色關掉 spawn、shell、plugins、apps 與使用者層 config 列出的所有 MCP（安裝器產生，`--project` 可加專案層），只剩 apply_patch 與 followup_task／send_message 靠指示禁止。途中做過 shell 守門程式（黑名單、白名單兩版），四輪程式審查都還能繞過，已放棄改成上面的結構做法。clone、轉檔與 `check_citations.py` 由派它的 session 做。
3. ✅ shellcheck 0.12（Homebrew）：wizard 交付前跑 `shellcheck -S warning`；範本修掉 SC1087。
4. ✅ `package_claude_skill.py`：沒有 PyYAML（如 `python3 -I`）時用保守的備援解析器，不確定和 PyYAML 一致的寫法一律報錯；128 份實檔與 270 多種刁鑽輸入（含全形空白、控制字元、特殊換行）對照 0 讀錯；PyYAML 路徑的無效日期不再噴 traceback。第二輪驗收抓到的 Unicode 空白問題已修並以 PyYAML 對照實證。
5. ✅ teach 測驗元件在內建瀏覽器實測：洗牌、鍵盤 Enter、焦點移到回饋、正解報讀標記、`data-correct="false"`、包在 `<li>` 的選項、對錯顏色都正常。
6. ✅（12-12 重做）implement-spec 主 checkout 路徑與續跑：完成證據統一為 `Implement-Spec-Done:` trailer 的空 commit；合併一律 `--no-ff --no-commit -m`、先掃描（含分支歷史）再 commit；run notes 記票的狀態、worktree、實作者報告與 review 階段；需要 Git 未追蹤檔的票延後到最後在主 checkout 一張一張跑；續跑只有兩種情況自動判定，其他把證據給使用者選。全新 Agent 紙上推演驗收十多輪，每輪都修完，最後一輪結果見 HANDOFF。
7. ✅（12-12）implement-spec `scripts/check_skips.py`：讀 JUnit XML 列出跳過的測試，`--allow` 必須完整比對整句原因，缺本機資源的跳過要 `--allow-missing` 才能放行，被放行的一律標「explained (check the reason)」。

## mathruffian 每週上游整合提案（12-07）

12-07 11:59 Arry 指示「請全數修改」：23 條已逐條處理，每組都經過獨立程式審查、修正再複驗，最後由全新 Agent 驗收。逐條證據在 `100_Todo/archive/上游深度核對/20261207-mathruffian/`（本機草稿，不進 Git）。

**已完成**：
- 第 1、4、14、16、19、20 條（聲音）：`voice-reply` 0.7.0、`voxcpm2-voice-cloner` 0.2.0、`project-init-sync` 0.2.0。
- 第 2、3、5、6 條（短片素材）：`media-asset-kit` 0.25.0、`local-ai-short-film` 0.27.0、`video-tool-evaluation` 0.2.0。
- 第 7、8、9、12 條（數學出卷與觀念頁）：`math-practice-kit` 0.6.0、`math-concept-page` 0.5.0。
- 第 11、17、18、21、23 條（作業批改）：`homework-grader` 0.6.0。
- 第 22 條、第 10 條的學測指紋：`mock-exam-builder` 0.8.0。
- 第 13 條：straight-a_student 整合清單已改，但那個 repo 還沒 commit。
- 第 15 條：LazyPack Item 32 的路線說明已對齊。

**還要 Arry 決定或動手的**：
- 跨卷素材清單（第 10 條的前半）：三輪審查都還有漏洞（複製的卷資料夾被當成同一份、出卷先後的判定可以被繞過、建立時間可以被改），已經整段拿掉。12-07 15:08 Arry 同意照新設計重做（0.9.0），兩輪審查仍有高 1、中 3 的漏洞（複製封存卷會接收原卷的身分、forget 後有空窗、`meta.materials_ledger` 指到不存在的檔案就靜默跳過、子資料夾的卷漏比），所以還原成 0.8.0。12-07 15:47 Arry 決定改成「只提醒、不擋」：mock-exam-builder 0.9.0 每次檢查直接讀同一個出卷工作資料夾裡其他卷的 paper.json 來比對（`--against` 可加入封存資料夾），不建清單、不寫 uid、不寫任何檔案，結果一律 WARN；已通過獨立審查。
- 讀音規則：左傳、祕魯、秘魯三條的比對範圍收窄了三輪，仍然會跨詞誤換，所以改成只提示、不自動換。其餘 22 條會自動換；這 22 條由 Agent 判斷，Arry 可以再看一遍。
- 12-07 15:08 Arry 決定：
  - VoxCPM2 本機不用：不下載 Apple 加速檔與權重，`engines.json` 維持關閉。
  - 付費項目不用：Seedance／MAGI-2 不註冊、不儲值。
  - 這兩類不再列成待決事項，記憶在 `memories/extensions/ad_hoc/notes/20261207-151000-VoxCPM2本機不用與付費影片路線不用.md`。
- SFace 模型已下載（12-07）：`face_recognition_sface_2021dec.onnx`，38,696,353 bytes，SHA-256 和 opencv_zoo 公布的值相同，放在 `$AGENT_DATA_HOME/media-asset-kit/film-mac/airoot/tools/models/`，castcheck 實跑是 `mode=auto`。
  - 學測公開檔：12-07 16:15 Arry 同意下載、不建指紋。`ceec_import.py` 從大考中心官方清單頁下載 111～115 年，共 100 個檔（試題、答案、非選評分原則；7 科，約 58 MB），全部確認是 PDF，存在本機的 `$AGENT_DATA_HOME/exam-data/學測/`，有 `MANIFEST.json`；不進 Drive、Git、技能，著作權屬大考中心。指紋還沒建，所以 mock-exam-builder 的學測原題關卡照樣提示「沒有比，不算通過」。要建時跑 `fingerprint.py build`。上游只附雜湊的學測國綜選文指紋要不要收進來，仍等 Arry 決定。
- 12-07 16:19 Arry 指示「建指紋，完成所有待辦」，以下都已完成：
  - 學測 7 科、會考 5 科題庫指紋已建（`<題庫>/指紋/fingerprints.json`），學測 7 份另外複製到 `$AGENT_DATA_HOME/exam-data/學測/指紋/`。gates 實測：抄學測原文會擋，原創文章不擋。
  - 學測英文 70 題只有題目圖的，用本機 OCR 轉成文字（70 題全部和 PDF 對照過，3 題改用 PDF 文字層），英文指紋從 103 筆增加到 298 筆。會考英文 102 年聽力 40 題本來就沒有書面文字，沒有指紋。
  - 上游學測國綜選文指紋（MIT，只有雜湊）已收進 mock-exam-builder 0.9.1 的內附檔。
  - 易中難切點統一成 0.45：question-bank-builder 0.13.1、mock-exam-builder 的 `pass_rate_bands`。題庫舊標記用 `bank.py relabel` 重算 296 題（備份在 `backups/question-banks-difficulty.bak.20261207-163422/`）；24 題學測多選得分率照規定沒動。
  - 指紋科目別名（英文＝英語等）；小題引用自己題組文章的片段，算同一個來源。
  - homework-grader 0.6.1 讀 `rubric_examples`。
  - code-animation-video 兩份範例補上 22 列，通過驗證。
  - `knowledge/讀音換字表.md` 收進 41 列新規則（放〈其他團隊的紀錄〉，〈本機紀錄〉沒動）。
  - straight-a_student 整合清單已 commit（`c467d7e`）；`個人資產索引.md` 的 Obsidian 鏡像已同步。
- 12-07 17:08 Arry 要求「確認所有 A、B 級問題都已修復」：逐條對照 ledger，補修 taiwan-cap-exam 7 條（mock-exam-builder 0.10.0）、classroom-kit 4 條（math-practice-kit 0.6.1、math-concept-page 0.5.1、homework-grader 0.6.2），新檢查一律只給 WARN，舊卷結果不變。每一組都經獨立審查與複驗。三個群組的 ledger 現在 open_a=0、open_b=0（niansia/taiwan-exam 從沒做過深度核對）。
  - 12-07 18:39 Arry 指示「剩下的部分全做完」，以下都已完成：
    - 上面 4 條低嚴重度，加上後續審查又找到的 3 條，都已修好（math-practice-kit 0.6.2、math-concept-page 0.5.2，checkpoint commit `b6da987`）。
    - 22 條自動換字規則用 110 句實測複查：保留 19 條，道之以、朝聞道、用不著 3 條降成只提示（media-asset-kit 0.25.1）。
    - niansia/taiwan-exam 第一次深度核對：A 22 件、B 185 條全部修好（mock-exam-builder 0.11.0、question-bank-builder 0.14.0；新檢查只給 WARN，舊卷逐行比對結果相同；全新驗收的 1 中、6 低已修）。報告在 `archive/上游深度核對/20261207-mathruffian/niansia__taiwan-exam.md`；straight-a 整合清單 4 列更正為「簡化」（`f1fa20b`）。
    - ledger 三個群組全部 open_a=0、open_b=0，已經沒有沒做過深度核對的單位。
    - 國綜題本字數區間改用和自然、社會同一份上游資料與同一套算法（11,926～12,871 字）；含封面那份量測（上限 13,319）沒有採用。
- 還要 Arry 自己看的：media-asset-kit 22 條自動換字規則是 Agent 判斷的，可以再看一遍。

## Mac 本機路線全面接進 skill（11-26）

Arry 11-26 15:58 指示：把所有已驗證的 Mac mini（M5 Pro 64GB）本機路線接進 skill，再逐一把沒測過的項目做完（**VoxCPM2 不再本機安裝與使用**；2026-12-07 Arry 再次確認：本機不用，`engines.json` 維持關閉，不下載加速檔），全部完成後改寫 LazyPack、記錄踩坑，讓其他 Mac 從 repo 安裝後就能用。GPU 一次只跑一件；每次下載前仍報檔名、來源、大小。實測細節在 `media-asset-kit/references/components.md` 與能幹清單（原始實測報告、測試腳本與對照圖 2026-12-09 已刪）。

已完成並推送（11-26）：
- YuE2 Mac 本機（`media-asset-kit` 0.13.0 `yue2`、`song --engine`）、動畫配樂 Music 3 優先（`code-animation-video` 0.4.9）：b8ebc57。
- 短劇首幀 `codex_frames.py`：69ea6be；Qwen-Image 2.1（`qwenimage`／`media_kit.py image`）與 `image-generator` 的 `codex_image.py`：07db40d；生圖順序 Codex → Gemini（`agy -p`）→ 本機 Qwen：29b8bd4（`local-ai-short-film` 0.20.0）。
- 影片放大 `upscale`（`media-asset-kit` 0.15.0）：76b1d22。Breeze TTS 2 `breezetts`／`voice-design --film`、本機 H3 `h3local`（`h3_gguf_patch.py`、`h3_local.py`、`references/h3-local.md`，預設 DMAD 4 步、`--full14`）：`media-asset-kit` 0.16.0、`local-ai-short-film` 0.21.0〈Apple Silicon Mac 本機做片〉。

B. 沒測過、要逐一完成：
4. ~~H3 原尺寸~~ 已測（16:27）：1344×768、3 秒 73 格、DMAD 4 步 751 秒，ComfyUI 程序記憶體峰值約 27GB，台詞聽寫正確；5 秒的鏡估計 20–25 分鐘（沒量）。已寫進 `h3-local.md`。
   - 進度備忘（16:40）：新寫 `media-asset-kit/scripts/h3_upstream.py`（在 H3 venv 跑上游 `tools/*.py`，送出前把 NVIDIA 模型與注意力節點換成 GGUF），`install h3local` 已加上游 tools 的 sparse clone（`h3/upstream`）；尚未提交。測試素材在 scratchpad：`h3_cat/`（含淚、群舞、對打首幀與提示詞）、`h3_edit/`（`edit.json`、`lin.png`）。已下載：動作 LoRA 5 個、換角色 LoRA 2 個（SHA 相符）、白模模型 3 個（RT-DETR、SAM 3D Body、MoGe，約 5.5GB）。
5. ~~上游要 14 步的四類鏡頭~~ 已測三類（17:05，672×384、3 秒、seed 42；骨架舞蹈併入第 6 項）：群舞 4 步 221 秒／14 步 400 秒，4 步快速揮動的手拖出紅黑殘影，14 步乾淨；含淚特寫 188／410 秒，兩邊幾乎一樣，14 步淚痕稍明顯；對打＋Combat_V2 1.0 是 221／481 秒，4 步出腿與閃躲時身體糊成條紋、臉不見，14 步完整。結論：照上游分類，這三類用 14 步。
6. ~~骨架控制舞蹈：ControlNet Fun Union 2.0＋白模~~ 已測（18:40）。
   - 進度（17:40）：白模路線在 Mac 跑通。`make_whitemodel` 要三個 ComfyUI 核心節點的 Mac 修補（新檔 `media-asset-kit/scripts/comfy_mac_compat.py`，`install h3local` 會放進 `custom_nodes/media_kit_mac_compat`）：MoGe 抗鋸齒縮放改 float32、MoGe 從 CPU 搬到 GPU（12 分鐘以上→14 秒）、SAM 3D Body 骨架累乘在 CPU 用 float64、SAM 3D Body 改 float32（bf16 會撞 Metal 斷言讓 ComfyUI 中止）。73 格白模 115 秒；套到 Codex 首幀的新角色，DMAD 4 步 361 秒，動作逐格跟上。14 步版 895 秒，動作與畫面和 4 步幾乎一樣。Fun ControlNet Union 2.0（int8，4.53GB，SHA 相符）經 comfy kitchen 的 eager 後端在 Mac 能跑，同一支白模當控制影片 DMAD 4 步 482 秒，但動作跟得比白模鬆、又較慢，照上游結論舞蹈用白模，不放進元件。H3 文字編碼器改放 GPU 沒變快（190 對 188 秒），不採用。新元件 `install h3motion`／`h3facerefine` 讀上游 `setup/downloads_*.json` 安裝。
7. ~~動作 LoRA~~ 已測（17:05）：Combat_V2（上面的對打鏡）、GunFu 0.3＋Motion_Repair 0.3＋Motion_Repair_V2 0.3＋速度滑桿 0.5 疊在 GGUF 模型上一起跑，伺服器記錄沒有任何「lora key not loaded」，出片正常。檔案已是 ComfyUI 鍵名，不用轉。
8. ~~角色 LoRA 訓練~~ 已測（19:35）：AI Toolkit（MIT，manager 安裝 MPS 版 PyTorch）練 Qwen-Image 2.1；它只在讀單檔時轉 diffusers 鍵名，所以把 mflux 的 transformer 合成單檔（14.2GB）。Codex 畫的 12 張、512px、rank 16：每步約 3.8 秒，800 步 51 分鐘；400 步就照定妝照的臉與衣服，新場景也是同一人。mflux 讀得進去（要 `--no-bake-lora`）。已做成元件 `install loratrain` 與指令 `lora-dataset`、`lora-train`、`image --lora`，三個都實跑過；搬過位置的 AI Toolkit `.venv` 會壞（python 連到 repo 內的 `.uv`），安裝器會自動重建。
9. ~~遠景小臉修補 `face_refine.py`~~ 已測（18:11）：下載 FL2VA Q8_0 GGUF 21.44GB、fl2v turbo LoRA 1.96GB、face_yolov8m 52MB（後兩個 SHA 相符），裝 ComfyUI-H3-FaceRefine（MIT、上游指定 commit，讀過原始碼；它的檔案路由預設可讀任意路徑，`h3_local.py` 啟動時設 `H3_FACEREFINE_STRICT_PATHS=1`）與 NativeAudioLock（71 行、無授權檔，讀過、無連網與外部指令，安裝時比對 SHA-256）、ultralytics＋scipy。insightface、scenedetect 用不到（上游沒開身份比對與鏡頭切分）。672×384 單人舞，臉平均 30px，追臉 100% 格，修補 304 秒：五官從一團糊變清楚、像定妝照。`h3_upstream.py` 會把寫死 8188 埠的工具導到 8189。
10. ~~換角色／換頭 `h3_edit.py`~~ 已測（18:06）：`h3_upstream.py h3_edit`、`recipe: body_swap`，672×384、73 格、14 步 795 秒；女老師換成參考圖的男老師（眼鏡、藍襯衫），教室、鏡位、張嘴時間不變。`edit.json` 的路徑要寫絕對路徑（相對路徑以目前資料夾為準，不是 json 所在資料夾）。head_swap 沒另外跑（同一支工具、只換 LoRA）。
11. ~~`vc_swap.py` 換字~~ 已測（18:25）：新元件 `install vcswap`＋`scripts/vc_swap_mac.py`（上游工具不改；分離用 separator、念字用 `media_kit.py ming` 最多 8 次挑聽寫最準、換聲用上游 `cosy_vc.py`＋breezyvoice 權重、聽寫改用本機 large-v3-turbo）。MMS_FA 第一次下載 1.26GB（CC-BY-NC）。1344×768 片段換一字 29 秒、長度不變、聲調檢查通過，但換後聽寫成「叫上來」，要人聽。踩坑：參考音逐字稿與要念的句子相同時 Ming 只吐 0.3 秒；2 秒參考音不穩；torchaudio 新版缺 `set_audio_backend` 與 torchcodec（用 `sitecustomize.py` 只補 cosy 子程序）；PyAV 新版和 faster-whisper 讀檔不合（先用 librosa 讀）。

C. 收尾：
12. 改寫 LazyPack（其他 Mac 從 repo 安裝即可用：安裝順序、前置工具、下載量、macOS 26 與記憶體門檻）、把踩坑整理進各 skill 的 `references/` 與 ad_hoc note、commit／push、Obsidian 鏡像與駕駛艙；`HANDOFF.md` 其他過時的行（例如本機引擎開關、唱詞歌、短劇版本）在收工時一起更新。

已知踩坑（收尾時寫進文件）：H3 寬高要 32 的倍數（768×432 會失敗）；H3 片段給 vpipe 要先轉標準 H.264（不然格數變兩倍）；vpipe 模型登記在執行資料夾的 `data.mdb`、`model-fetch` 要 `model_path`＋stdin 接 `/dev/null`；`agy -p` 無人值守要 `--sandbox --dangerously-skip-permissions`，且提示詞要緊接在 `-p` 後；mlx-Yue 權重資料夾只能有清單上的檔（用硬連結建 `converted/`）；本機 Qwen-Edit 在 Mac 首幀會有殘影、速度約 20–30 分鐘一張。

## Mac 一個指令做片、饒舌對決、多人白模（11-26 晚）

Arry 11-26 19:41 指示：把還沒在 Mac 本機實測的上游剪接到自審、饒舌對決整場、兩人以上白模做完；19:42 問能不能讓這台一個指令跑完 `make_film.py`，決定不改上游程式、另寫 `media-asset-kit/scripts/film_mac.py`。whisper：21:11「跟上游一致」→ vcswap 環境照上游裝 stable-ts＋openai-whisper；21:14 要先比較 → 實測兩者結果一樣、faster-whisper 照上游當引擎；21:28「whisper 不改用」。

- [x] `film_mac.py`（new／run／check）＋`film_mac_tools/`（七支 Mac 版工具）＋`film_mac_site/sitecustomize.py`；`ming_tts.py`／`media_kit.py ming` 加 `--seed`；`install h3local` 的 sparse clone 加 `pipeline configs templates sfx`；`media_kit.py` YuE2 啟動前拿掉 MPS fallback、超長提示詞不當檔名（`codex_image.py` 同修）。
- [x] 片：上游範本前三鏡、`--h3-size 672x384`，一個指令 39 分鐘跑完 11 個階段，台詞聽寫 1.00、自審五遍過、片尾名單照實寫 Mac 用的工具。
- [x] 兩人白模：SAM 3.1（1.75GB，SHA 相符）＋上游 `whitemodel_color` 節點，對打片 310 秒追對兩人；套到新角色 DMAD 386 秒，兩人各照紅藍人偶打。`install h3motion` 已加 SAM 3.1 與節點。
- [x] 饒舌對決迷你場（兩人各 4 句、21 鏡）：13 個階段都在這台跑完。yue 344 秒（A 的 4 首都不在 144 BPM，照上游填 `yue_bpm: 89.1`）、songs、dj（mlx Ming）、audio、chars、scenes、frames（26 張全 Codex，1811 秒）、specs；第二段 `ONLY="N01 L01 K04"` h3 三鏡 737 秒（每鏡約 4 分鐘，672×384）、cut 107 秒、review 16 秒、srt。成片 61.8 秒。自審報 DJ 句尾在 7.25 秒被砍：聽寫認得出「分」，Arry 22:24 聽出明顯較短。原因是 mlx 版 Ming 每 24 字切段，段尾的「分」被收短（上游節點用參考音時 50 字）；`ming_tts.py` 改照上游（`media-asset-kit` 0.18.1）後重念 DJ（133 秒）、重拍 K04（270 秒）、重剪：四句都沒有硬切點，句尾檢查「無」，Arry 23:00 聽過新版可以；片頭標題太長會被切。
- [x] 收尾：`rap-battle` 0.3.0〈跑在哪裡〉加 Mac 本機；`film-mac.md` 補對決實測與縮短鏡表的坑；`production-flow.md` 第 8 步改成已實測；能幹清單、上游來源、踩坑筆記第 6 點；LazyPack 22／50／53／60 與 README；HANDOFF、commit／push、鏡像與駕駛艙。
- [x] 接上 BreezyVoice（Arry 23:07「先執行 接上 breezyvoice」）：`film_mac.py` 連 `AI_ROOT/BreezyVoice`、把 edge-tts 放上 PATH、依台詞 `fixed`／`DJ_TTS=breezyvoice` 檢查元件（`media-asset-kit` 0.19.0、`rap-battle` 0.3.1、`local-ai-short-film` 0.22.1）。短片 S3 改 `fixed` 跑通（`voices` 182 秒、S3 重拍 299 秒、自審全過、聽寫 1.00）；對決 DJ 四句 32 候選 1159 秒，開場與收尾 8 個候選都沒過聽寫，上游在 `dj` 停下（管線接通，品質關卡照常），Mac 的 DJ 仍先用 Ming。
- [ ] 選做：對決 DJ 的 BreezyVoice 改 `dj.tts` 寫法重念開場與收尾，接著跑 `audio` 到 `srt`，驗完整條（測試資料夾在 scratchpad，重開機會清掉）。
- [ ] 選做：faster-whisper 的 CTranslate2 執行時提示有實驗性 MPS 後端，可能比 CPU 快 2 倍以上；沒測，要用前先比對聽寫結果與時間。

## 影像類上游全面核對（11-27 凌晨）

Arry 11-26 23:51 指示：核對上游所有影像技能，Mac 都要有解法、步驟與踩坑都納入，整合進 skill 與 LazyPack；範圍是上游掃描清單裡的影像 repo（含 soil-motion-deck）。對決 DJ 的 BreezyVoice 開場句兩輪都沒過聽寫，Arry 決定停在那裡。

- [x] 核對 12 個 repo（短片四版的五個子技能與 docs、soil-motion-deck、解說動畫三版、YouTube 三個與 audio-to-srt、ntcu）；比對版本記在 `knowledge/upstream-sources.md`〈2026-11-27 影像類上游全面核對〉。
- [x] 整合：`media-asset-kit` 0.20.0、`local-ai-short-film` 0.23.0、`rap-battle` 0.4.0、`code-animation-video` 0.5.0、`soil-motion-deck` 0.2.0、`video-processing-automation`、`video-creation-automation`、`video-tool-evaluation` catalog；測試 208／87／17／13／45 通過，工具評估自我測試 65/65。
- [x] 實測：`film_mac.py tool` 跑過 clipcheck、stutter、blurcheck、preflight、flashcheck、dj_redo 預演；試拍片段防呆擋下；`ai_video.py --runner h3local` 真機一段 170 秒；SOIL 內嵌檢查用最新版 PptxGenJS 實做。
- [x] 補實跑（11-27 早上，Arry：需要的工具自己裝、接著跑沒實跑的）：裝 `opencv-python-headless`、`playwright`＋無頭 Chromium 進共用 python-tools（Item 34 安裝腳本同步，瀏覽器用 `INSTALL_PLAYWRIGHT_BROWSER=1`）；Blender 鏡位影片當 H3 `camera_video` 實測照著推鏡（269 秒）；14 步 365 秒（4 步 233–269 秒，約 1.4 倍，不是推估的 3.5 倍）；`poly_check --audio` 先擋在寫死的 `.cuda()`，啟動修補補上後跑出 DJ 錄音比對；`voice_diff` 跑通；OpenCV 燒字幕跑通並改成輸出 H.264；`record_html.py` 逐格錄網頁、重錄位元組相同。
- [x] Blender MCP（Arry 06:22「我想要即時互動，請裝」）：`ahujasid/blender-mcp`（`mcp-for-blender`，MIT），外掛裝進 Blender 5.3 並啟用、三個 Agent 註冊 `blender`（`DISABLE_TELEMETRY=true`）；LazyPack Item 02〈Blender MCP〉與 `02-assets/blender-mcp/install.py`。實測：外掛自動開 127.0.0.1:9876、Codex `codex exec` 讀到場景；AntiGravity 無介面模式會擋 MCP 權限（互動模式會問）；終端機的 Claude CLI 06:38 Arry 重新登入後，`claude -p` 也經 MCP 讀到場景。MCP 數量變成 13 個，超過 12 個的門檻。
- [ ] 還沒驗：Keynote／PowerPoint 實際點播簡報（要人點）。Keynote 開檔與匯出 11-27 已用 `soil-motion-deck/scripts/keynote_check.py` 驗過：要用新版 Keynote（Keynote Creator Studio，`com.apple.Keynote` 15.3）開，舊版 14.5 會說要用新版；主題字型照上游維持 Calibri＋新細明體（Arry 11-27 決定）。Arry 11-27 把 Office 字型放進 `~/Library/Fonts/Microsoft Office/` 後，Keynote 直接用得到，不用另外放；開檔的「警告」視窗剩下源石黑體 M／H「已遺失」（簡報寫的是 PowerPoint 認的舊式家族名，Keynote 讀回的實際字型是 GenSekiGothic2TW-M／-H，匯出圖和源石 H 對照一致，是誤報）與第 2 頁影片封面提示（匯出圖封面正常）。腳本 0.2.2 改成關掉警告後讀出文字實際字型並確認已安裝。測試簡報 `soil_test.pptx`（2026-12-09 已刪）匯出 3 頁、第 2 頁 1 個影片、4 秒、rc 0。剩下：Arry 在 Keynote 裡點播第 2 頁一次（要做時用新產生的 SOIL 簡報）。這台沒有 PowerPoint（Office 沒裝，Arry 沒偏好）。順便修好的 SOIL 範例片段命名錯（`p03`→`p02`）在 `soil-motion-deck` 0.2.1，Keynote 檢查腳本在 0.2.2。
- [x] 上游 `codex-review`：Arry 11-27 06:07 決定採用，模型用全域預設 `gpt-6.1-sol`（`codex_review.py --model gpt-6.1-sol`）；交片前（人工關卡 3 之前）送一輪，接進 `local-ai-short-film` 0.23.1〈外部審核〉與 `rap-battle` 0.4.1〈自審〉。

- [x] `code-animation-video` 早先整合留下的上游長重複（explainer-lessons、motion-design、review-loop、theme-json、theme 範本、theme.py docstring）11-27 改寫完，`check_source_overlap.py` 只剩授權署名的 repo 名稱。

### 上游踩坑紀錄逐條對照與剩餘實測（11-27 早上，Arry：Keynote 影片之後再看，先完成其他實測並納入上游踩坑）

- [x] 踩坑對照：12 個上游 repo 的踩坑紀錄共 516 條，原本已納入 403、Mac／Windows 不適用 35；部分 66、缺 12 全部補進 skill（`media-asset-kit` 0.20.2、`local-ai-short-film` 0.23.2、`code-animation-video` 0.5.2、`video-processing-automation`、`video-creation-automation`）。VoxCPM2 繁轉簡那條依 Arry 決定不在本機用，標不適用。明細與改到的程式記在 `knowledge/upstream-sources.md`〈2026-11-27 上游踩坑紀錄逐條對照〉。
- [x] 實測（Mac）：`framecheck`（23 格兩張總表，1 秒）、`colordrift`（4 鏡 0 超標）、`split_frame_check`（合成拼圖 22.3 抓到；正常首幀的講桌橫線也到 9.1，會誤報）、`pron_guard`（18 秒，沒換字的句子抓到）、Colab `colab_plan.py` 離線估算（19 鏡：1 台 15.7 分／2.3 單元、2 台 10.2 分／3.1 單元）、3D 格顯示卡對軟體算圖（13 秒對 7 秒，SSIM 平均 0.9995）、`clip_cut --keep-order`、`smart_cut --keep`、字卡改依字型名找字、`codex_frames` 附布置圖（試跑）。順便把技能用的 Colab 副本從舊版快轉到 145404c。
- [x] 手寫 spec 原尺寸：1344×768、124 格、DMAD 4 步 1903 秒（同格數小尺寸 293 秒，約 6.5 倍；73 格是 751 秒）；放回片資料夾跑 `film_mac.py run <片> h3` 沒重拍、照新台詞收音（「作業」兩個模型都聽成「座右」，像 H3 念歪，要人聽）。改台詞要同步改 `film.json` 的 `line.text`；混著試拍尺寸時防呆會擋，加 `--allow-preview-clips`。
- [x] 聽寫 A/B：說話與配音 31 段，上游判定 turbo／large-v3／turbo＋Metal 三組全部一致（各 13 段過），速度 167／258／25 秒；唱詞（對決測試場 `songs`）兩個模型分數相近、快歌兩個都失敗，large-v3 會幻聽出「請訂閱」字樣。`film_mac` 加選用的 `FILM_MAC_WHISPER_DEVICE=mps`（預設仍 CPU）。
- [x] 同首歌借字：可行；上游逐字對齊在唱的人聲上每字只給 40–60 毫秒，要放寬到前後字邊界並修尾，混音聽寫不準，要人聽；Arry 11-27 試聽改後版，接縫很自然。試聽檔 `100_Todo/drafts/mac-mini-local-models/film-mac/借字測試_改前.wav`、`借字測試_改後.wav`（2026-12-09 Arry 同意後移到雲端硬碟垃圾桶）。
- [x] 獨立審查（全新子代理）抓到 3 個 bug 已修：`codex_frames` 加布置圖後補不出裁圖、`clip_cut --keep-order` 吃記憶體（3.4 GB → 0.53 GB）、字卡腳本會選到 `.ttc` 的錯字面；次要的 Groq 後段失敗被當 Groq 失敗、結束碼 6 原因名稱也修了。
- [x] 補跑（Arry 08:49 問還有沒有沒跑的）：FlashVSR+ 2 倍放大原尺寸 1344×768、124 格 322 秒（Apple 放大 30 秒），畫面乾淨；3D 格拉長到 55 秒 1080p30，顯示卡 14 秒、軟體 44 秒，SSIM 0.9995。production-flow 兩處還寫「未實跑」的審片工具與 `pron_guard` 說明已改成實跑結果。
- [x] 有用到 YuE 的流程都改用 ACE-Step 跑通（Arry 09:14「仿造上游方式」）：
  - 饒舌對決照上游 Plan C：新增 `film_mac_tools/ace_song.py`（上游 `tools/ace_song.py` 的 Mac 替身）→ `pick_song.py` → 第一名轉成 `song/` → `songs` 起的階段。16 版拍速全在 143.6 BPM（YuE2 4 首掉 3 首）。三個坑寫進 `rap-battle`〈歌〉：要用 Suno 格式的結構歌詞（只給主歌時前奏會跟著歌長變長，B 開口 7→14→27.5 秒）、B 最後一句後要有 8 小節以上伴奏（不然上游 `audio` 當掉）、歌的結構不同時照 `specs` 提示改鏡表 `at`。換歌時沿用 skill 既有規則改新檔名（覆蓋同名檔會配上舊分軌）。
  - 對決結果：挑好的兩首從 `songs` 跑到 `srt` 全部通過（3 鏡 H3 802 秒、剪接 109 秒、自審 16 秒、字幕 19 條、成片 66.4 秒），手機版 `100_Todo/drafts/mac-mini-local-models/film-mac/對決迷你場_ACE-Step_phone.mp4`，要人聽（2026-12-09 Arry 指示連同其他測試片一起刪，已移到雲端硬碟垃圾桶）。
  - 單首歌：`film_mac.py tool` 讓 `ace_song.py`、`yue_song.py`、`pick_song.py` 在普通資料夾也能跑，單首歌照上游流程挑（`song-vocals.md`）。實測：45 秒 100 BPM 兩版，拍速 99.4、字對率 0.73／0.81；第一名接解說動畫 MV 的歌詞對時，8 句全對上、檢查 0 錯。
  - 版本：`media-asset-kit` 0.20.3、`rap-battle` 0.4.4、`code-animation-video` 0.5.3。
- [ ] 這台跑不了、要花錢或要 Arry 決定的（11-27 盤點）：
  - 要 Arry 操作或決定：Keynote／PowerPoint 實際點播。（11-27 已決定：AntiGravity 無人值守模式用 Blender MCP「允許」，已加 9 個本機工具的允許規則、`agy -p` 實測讀到場景，安裝器加 `--allow-antigravity-headless`；claude.ai 的 Microsoft 365 connector「不移除，需要時 Arry 自己操作」，MCP 維持 13 個。）
  - 要花錢或帳號：Colab 實際開機（免費單元一直是 0）、RunPod 實際租機、MiniMax H3 雲端（沒有金鑰）、Gemini Omni 修壞鏡（Flow 點數，要使用者自己操作）。
  - 這台沒有的硬體或已決定不做：Linux、16GB NVIDIA 卡的速度、32–47GB 記憶體的 Mac、上游 int8 與本機 GGUF 的畫質差（11-26 決定只留 GGUF）、上游那支 55 秒等高線 3D 片（沒有素材，改量同長度的範本 3D 格）。
- [x] 整場 49 鏡原尺寸（Arry 11-27「今晚整場跑」）：11-27 18:43 開跑、11-28 18:56 成片，約 24 小時；`frames` 4.4 小時（雲端額度用完，9 張本機首幀用 Codex 重畫後熱換）、`h3` 47 鏡 18.9 小時、`cut` 48 分鐘、`review` 43 秒、字幕 47 條。成片 155.8 秒（`~/films/微積分之戰_原尺寸/out/cut/`），手機版已傳給 Arry。每鏡時間寫進 `h3-local.md`、整場時間與分三段跑寫進 `film-mac.md`、`rap-battle` 0.4.7（`67a4f44`）。
  - Arry 11-28 決定：這場當作已經跑通，不重拍、不重做（F10 偏色、快手勢糊掉都留著）；只要把上游的動作、審核機制與踩坑補齊，下次直接執行。
- [x] 上游的人工關卡與自審接進 `film_mac.py`（Arry 11-28「上游有的動作、審核機制以及踩坑設定內容，你這邊就應該要做到」）：`run` 照上游關卡分段、每關自動跑上游的審片工具（`film_mac_qa.py`，報告在 `out/review/qa/<關卡>.md`），要修的停下（回傳 5），`--through-gates` 只在使用者明說時用；新增 `qa <資料夾> <關卡> [--check-only]`。Mac 補：`finger_sheet` 的 YOLO 路徑修補與 `ultralytics` 併入 `install h3local`、成片 `flashcheck` 的時間軸轉換、`gap_check` 只比重唱過的歌。微積分之戰用 `--check-only` 補跑四關（片子沒動）：閃爍 L04、頓挫 9、來回抖 22、糊邊 12、疑似拼圖 3 張皆誤報。`media-asset-kit` 0.22.0、`rap-battle` 0.5.0、`local-ai-short-film` 0.25.0，測試 14 個。
- [x] 上游流程與審核機制再清點並全部補齊（Arry 11-28「全部一起補」）：13 個影像 repo 1150 條，缺 54、只寫在文件 40、自己文件錯 11，總表 `100_Todo/archive/上游深度核對/20261128-上游對照清點/總表.md`。補法：片多一個參考音關（`voices`）、對決多一個定妝關（`chars scenes` 與 `frames` 分開，Colab 同步分開）；對決拍前跑 `h3_shot.py --dry-run`；`--ver` 版本留存；`resing_lines.py` 替身、`film_subs.py`、`layout_sheet.py`；`transcribe_preferred` 預設帶 `--audio`、Groq 429／5xx 結束碼 7／8 等 17 項影片處理；SOIL／解說動畫的組裝檢查與音效對時。Arry 拍板：SOIL 與解說動畫原本不跟的項目、Colab 資料中心與多帳號維持不跟；燒字幕短版與結尾字卡不做。全新子代理獨立審查自審程式抓到 22 個錯與 8 個疑點，全部修好、補 32 個測試；修完重跑時又自己抓到兩處假通過（成片閃爍看結束代碼、拍的時候沒存提示詞警告就當成沒有警告），也修好：成片亮度跳 3 以上 211 格，抽看的都是範本的押韻特效；提示詞補查 47 鏡 100 條警告，和上游範例場相同。`media-asset-kit` 0.23.0、`rap-battle` 0.6.0、`local-ai-short-film` 0.26.0、`soil-motion-deck` 0.2.3、`code-animation-video` 0.6.1。
- [x] 第二輪：簡報、聲音、影像其他技能的上游清點與補齊（Arry 11-28「全部清點」「照建議全部補」）：367 條，缺 69、只寫在文件 16、A 級 18，自我檢查 A 級 9，另修 LazyPack 三份安裝器的預設路徑自指與一次舊批次取代吃掉的斜線。HyperFrames 照上游 `4ea027eb2` 重建成 4 個技能，舊 11 個經 Arry 確認移到垃圾桶，加進 `vendor` 週一追蹤；共用 loader 加兩個 HyperFrames 環境變數。總表 `100_Todo/archive/上游深度核對/20261128-上游對照清點/第二輪/總表.md`。
- [ ] 臺語完整路線：`voice-reply` 0.5.0 目前只會停下來問；Arry 決定會做臺語教材時，再補 `聲音生成路由.md` 的臺語路線、工具清單與能幹清單登錄、Item 35 的單詞／整句供應者與授權說明。
- [x] chezmoi source 的 loader 改動（`HYPERFRAMES_SKIP_SKILLS`、`HYPERFRAMES_NO_TELEMETRY`）：Arry 11-29 同意，`e8e3d06` 已推送。
- [x] 上游排程改成每次都做深度核對（Arry 11-29「那些跟上游 repo 比對的排程，可以跟你這一次執行的狀況一樣」）：`upstream-refresh` 0.3.0 新增 `references/deep-audit.md`（八類逐條清點、分類與證據、抽驗、修正、實際跑功能、獨立審查）、`references/functional-smoke.md`、`scripts/audit_ledger.py`（輪替與紀錄，`knowledge/upstream-audit-ledger.json`）、`scripts/skill_hygiene.py`（全技能衛生掃描）；三個排程的提示改成沒有新 commit 也要核對。HyperFrames 改列本機工具：週日 `weekly-update-check` 更新 CLI 與官方工作流副本，同一輪接著用 `upstream-refresh` 的 `vendor` 群組深度核對與整合技能。Arry 11-29 決定所有排程都要 commit（取代 09-23 週日不 commit 的規則）。排程沒涵蓋的項目列在 `100_Todo/archive/上游深度核對/20261128-上游對照清點/排程沒涵蓋的項目.md`。
- [x] `code-animation-video` 的旁白解說片模式改寫到上游現行流程（Arry 11-29 決定）：0.8.0 照 hyperframes `types/explainer.md`、`film.md`、`overlays.md`、`captions.md`，新增 `explainer_build.py`、`hf_cli.py`（白名單包裝）、`voice_check.py`，`hf_official.py` 退役；本機實際渲染、獨立審查 15 個 bug 全修、123 個測試通過。週日每週更新不再抓官方工作流副本。
- [x] 排程涵蓋補齊（Arry 11-29）：原本沒追蹤的上游併進週日（`extra` 群組 11 個 repo）；沒有上游的 23 個技能與 `media-asset-kit` 新增週六 6:00 排程 `skill-selfcheck`（`upstream-refresh/references/self-audit.md`）；`agent-dev-coach` 加進 engineering。Keynote、Colab、Kie.ai、ElevenLabs、Windows 實測、未決定的後台材料先忽略。
- [ ] Keynote 實際點播：Arry 說之後再看。

## 上游比對提案（10-31）

上游 10-31 比對後留下的三項提案，都還沒動手。

2026-11-17 重查上游 colab 版 `82022cf`：一般短片範本 `template_local/make_film.py` 的步驟仍是 chars、masters、frames、voices、h3、amb、edl、music、ending、cut、review，沒有 Ming 也沒有 YuE；Ming 與 YuE 只在饒舌對決資料夾跑。下面三項仍要等上游支援，或自己加子指令並花 Colab 單元驗收（目前餘額 0），所以維持提案。

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## 上游比對提案（11-09）

來源：shanshiba-workflow 四版 11-02～11-08 的更新。五項提案 11-09～11-13 都已納入（`local-ai-short-film` 0.11.0～0.14.9、`rap-battle` 0.1.0～0.2.2、`media-asset-kit` 0.4.2；DJ 重念工具第九版的草稿與驗收只留在 Git `3f04745` 的 `100_Todo/archive/技能草稿/20261113-dj-align-refresh-v9/`）。剩下：

1. **實跑驗證**（等每月免費單元）：用 Colab 跑一小段對決，確認解壓後的檔案時間、上傳上限、閒置收回、`caffeinate` 防睡眠、`colab pull` 與中斷紀錄、開跑前的雲端檢查（`pgrep` 加完成標記）、`batch-pull`；Windows 本機的 Ming 與 ComfyUI 0.41。
2. **已知限制，不再修**（2026-11-13 09:44 Arry 決定 DJ 重念修到 `rap-battle` 0.2.2、`local-ai-short-film` 0.14.9 為止；實際碰到問題再處理）：
   - 片帶走期間兩邊都改過 `battle.json` 時，提示叫人整份蓋回，會蓋掉這台的修改（工具與上游都不寫 `battle.json`，只有人手動改才會碰到，例如趁空在這台跑 `chars scenes frames` 時改 `chars_seed`）。要修時改成「把那台的修改改到這台，兩邊都改過就手動合併」。
   - 「在那台改過 battle.json 的話，也把它帶回來蓋掉這台的，再跑 audio／再下 colab film」條件句範圍模糊，可能被讀成只有改過才跑；在 `local_film_setup.py` 的 `DJ_REDO_BRING_BACK` 接續處。
   - `film`、`pull`、`forget` 的片資料夾仍會展開 `~`（上游 `film` 不展開，只影響加引號的寫法，多半會被「要放在副本底下」擋下）；不會開雲端的 `hybrid` 仍要過 CLI、登入與授權地區關卡（刻意保留）。
   - 刻意維持：`--rebuild` 那一輪換聲音後再 `--abandon` 不移開任何檔（rebuild 的進度沒有 keys，改動前後一樣，符合「只移開這一輪念出來的檔」）；`--rebuild` 做到一半時 `asr_picks.json` 壞掉，工具做完重建才停下說壞了。
   - 刻意不做：沒印 `FAILED` 的安裝失敗擋不下；`--h3-only` 與 `batch` 在新機器上的整套安裝沒有背景監看；smoke 跑完只是沒下載時重跑會整個重跑；上游 `cx()` 靜靜重試的上傳看不到，結束上游時它底下的 `colab exec` 不會跟著停；安裝死掉但 ComfyUI 子程序還在時看不出。

## 上游比對提案（11-16）

來源：shanshiba-workflow 四版 11-11～11-14 的更新（週一排程）。已整合的部分是 `local-ai-short-film` 0.16.2；第 2–4 項 11-17 由 Arry 決定後整合（`media-asset-kit` 0.6.2、讀音換字表收上游四筆、路由檔第 3 行改指向 skill，另 `voice-reply` 0.4.8）。第 1 項 11-22 Arry 核准，同日完成：`local-ai-short-film` 0.17.0（`runpod`、`runpod-ack` 子指令），全新 Agent 驗收六輪後通過；本機沒有實際租過 RunPod 機器。

1. **RunPod 當 Colab 開不到 G4 時的備案**：上游新增 `cloud/runpod_h3.py`（查庫存、用 API 租 RTX 5090／PRO 6000、安裝、批次跑 H3、下載、刪機）與 `cloud/vm/runpod_prep.sh`。要註冊 RunPod、儲值、建 API 金鑰（金鑰要放 `~/.codex/secrets/`），上游實測亞洲機房常無空機、分到冰島／羅馬尼亞（H3 授權地區問題同 Colab）。若採用，寫進 `colab-cloud.md` 新節，花費關卡比照 Colab。

## Colab 運算單元規則

**Colab 運算單元規則（Arry 2026-10-11 決定。2026-10-24 01:2x（推算的 24 日當天）查餘額仍是 0 單元，2026-11-14 16:5x 用 `colab check` 再查仍是 0.00；「每月 24 日發放」只是從方案加入日 2025-09-24 推算，實際扣款日沒確認，而且 Colab 權益可能還沒推送到帳號）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

- 免費單元已推送：Google One〈福利〉頁（one.google.com → 福利）列出 Colab。
- 餘額夠：`local_film_setup.py colab check` 的 `Current balance` 大於這一步的預估用量（見下方各步）。
- 餘額來源是方案：Colab 沒有任何購買紀錄（Arry 沒買過隨用隨付或 Colab Pro）；有購買紀錄就先停下問。

每一步開機前、`colab stop` 後各記一次餘額，算出實際用量寫進回報。

## Colab 測試短片

**Colab 測試短片（待 Arry 看到時執行，不設提醒）**——每一步會花單元的都先報花費、Arry 同意才加 `--yes`；全部指令都經 `local_film_setup.py`（以下簡寫 `S`）：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。全部測試預估約 8–10 個單元（每月 200 個的 5% 以內）。
- [ ] 2. 在本專案建 `100_Todo/projects/colab-test-film/`，寫 `TOOL_EVALUATION.md`（`gen-colab-ai-film` 選用、`gen-local-ai-film` unavailable），通過 `validate_tool_evaluation.py`；成片等大檔先加進 `.gitignore`。
- [ ] 3. `colab start --yes`：完整安裝，約 10.5 分鐘、約 1.5 單元。
- [ ] 4. `colab smoke --yes`：約 13 分鐘、約 2 單元；結果在副本 `setup/smoke_out_colab/`，除 RTX VSR（Linux 預期跳過）外全部 OK 才往下。
- [ ] 5. 範本短片〈被狗吃掉的作業〉：`colab film pipeline/template_local chars masters frames --yes` → 人工關卡：給 Arry 看首幀總覽 → `colab film pipeline/template_local voices h3 amb edl music ending cut review --yes` → 人工關卡：給 Arry 看成片（上游實測全程約 54 分鐘、約 8 單元，含安裝）。
- [ ] 6. `colab stop`，再跑一次 `colab check`，回報剩餘單元與本次實際用量；成片、`review/` 與挑音實際引擎複製到 `100_Todo/projects/colab-test-film/`；實測時間與單元數寫回 Item 50〈作者電腦的安裝結果〉並重新同步 LazyPack。

## 審核橋接假資料測試

**審核橋接假資料測試（同樣只用每月免費單元，待 Arry 看到時執行，不設提醒）**——`D` 代表 `{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py`：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。預估約 1.5 單元（開機約 6 分鐘＋審核約 3 分鐘）。
- [ ] 2. `python3 "$D" local make_fake_data`（不含真人資料）。
- [ ] 3. `python3 "$D" bridge submit --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json --yes`（Arry 同意花費後才加 `--yes`）。
- [ ] 4. `python3 "$D" local score_fake <run_id>`：判定全部符合預期答案才算過。
- [ ] 5. `python3 "$D" bridge stop`，再 `bridge check` 回報剩餘單元與實際用量；結果寫回 Item 54〈作者電腦的安裝結果〉並重新同步 LazyPack。

## 聲音路由後續（2026-11-01）

- [ ] Kie.ai（只在有付費 Suno 時用，Arry 2026-11-01 決定）：Arry 建立 key 後跑 `kie_suno.py save-key --from-clipboard` → `key-check` → 一首 `submit`（先報點數）→ `poll`，確認下載與歌詞一致；目前送件與下載未實測。
- [ ] ElevenLabs `api-default` 備用：要用時先讓 Arry 試聽選 Default 女聲／男聲，寫進 `engines.json` 的 `elevenlabs_default_voice_ids`（Default 聲音 2026-12-31 停用；11-29 Arry 決定等停用後再決定怎麼處理，2027-01 開工時提醒）。瀏覽器路線已實測可用（男 Juin `7Sk22fdUzAroSHJkVoXB`）。
- [ ] Ming／BreezyVoice runner 只用假指令測過；有 GPU 電腦或 Colab 時實測 `engines.json` 的 `command` 與 `narration_refs`。實測時一併確認 runner 有先把台詞轉成簡體再送 Ming（上游 `make_ming.py` 有做，`voice-reply` 的 runner 要自己做；原專案團隊 11 月的教學影片裡，簡體訓練的配音模型 27 句繁體輸入只有 3 句至少念對一次，轉簡體後 22 句），畫面字幕仍用繁體（11-14）。

## 台灣腔參考音收集（11-29 Arry 要求）

範圍：全部非營利、不給 Ming 用、ElevenLabs 優先（Arry 11-29）。各網站的盤查結果、條款與來源在 `codex_symlink/knowledge/arry-voice-profiles/tw-refs/盤查紀錄/盤查結果.md`。

- 用途：自己聽、留檔（Arry 11-29 12:24 決定），不拿去餵其他 AI 模型。
- [x] (a) ElevenLabs 排查紀錄（11-29 12:40 完成）：聲音庫篩「中文＋Mandarin (Taiwan)」共 79 個，全部是真人聲音的克隆；免費方案能生成的有 51 個。逐筆紀錄在 `codex_symlink/knowledge/arry-voice-profiles/tw-refs/盤查紀錄/elevenlabs-台灣腔聲音-原始.tsv`。19:3x 聲音庫多了當天新上架的 Joy，現為 80 個（免費可用 52 個）。
- [x] (a) ElevenLabs 下載：80 個試聽檔全部到齊（11-29 下午 61 個；19:35 Arry 在 Chrome 允許多檔下載後補齊 18 個，並補進當天新上架的 Joy），長度都和網頁播放器一致；表格 `tw-refs/elevenlabs/ElevenLabs台灣腔聲音清單.xlsx`。
- [x] (a) 其他網站排查紀錄（11-29 14:50）：Breeze Blue 25、Fish Audio 官方 4、Apple 本機 12、Edge 3、Google Cloud 6；結果在 `盤查結果.md`〈其他網站排查〉。
- [x] (a) Breeze Blue 25 個、Fish Audio 官方 4 個試聽檔已下載（Arry 11-29 14:38 同意），長度核對一致；表格 `tw-refs/breezeblue/BreezeBlue台灣腔聲音清單.xlsx`、`tw-refs/fish/FishAudio台灣腔聲音清單.xlsx`，用 `build_other_tables.py` 產生。Fish 社群上傳的台灣腔聲音約 600 個，多半克隆別人的聲音、無法確認同意，沒收錄。
- [x] (a) 統一字稿定案（Arry 11-29 15:22）：Breeze Blue「Arry－自信之聲」試聽的 17 秒字稿，存在 `codex_symlink/knowledge/arry-voice-profiles/tw-refs/盤查紀錄/統一字稿.txt`。Apple 14 個、Edge 3 個已生成並聽寫核對，表格在 `tw-refs/apple/`、`tw-refs/edge/`。
- [x] (a) Apple 美佳高音質（premium）與增強音質（enhanced）：Arry 11-29 19:26 回到電腦前核准後，從系統設定〉閱讀與朗讀〉系統聲音〉聲音 下載（背景點擊無效，改用全螢幕控制點雲朵圖示；系統聲音維持婷婷沒動），用統一字稿生成，聽寫一字不差，Apple 表共 14 個。
- [x] (a) Edge 雲哲：微軟服務對部分聲音不穩（edge-tts issue #512），11-29 16:13 起背景每 3 分鐘重試，16:43 第 11 次成功，聽寫和統一字稿一字不差，Edge 表已更新。
- [x] (a) 有試聽檔的網站（ElevenLabs 免費可用 52 個、Breeze Blue 25 個、Fish／Drama 3 官方 4 個）要不要也用統一字稿再生成一版：Arry 11-29 23:53 決定先不用，維持原始試聽檔；ElevenLabs 約 3,200 字額度（Chrome 已允許多檔下載），Fish API 額度 0 只能在網頁生成。
- [x] (a) Google Cloud 6 個 cmn-TW 範例 WAV 已下載（Arry 11-29 14:59 同意；文件頁 CC BY 4.0），表格 `tw-refs/google/GoogleCloud台灣腔聲音清單.xlsx`。Narakeet 依 Arry 11-29 決定不再追蹤，相關紀錄已移除。
- 本機模型（Ming、Drama 3、Breeze TTS 2、BreezyVoice）都沒有內建台灣腔聲音；硬碟上已有的台灣腔音檔清單在 `盤查結果.md`〈本機模型〉，Arry 11-29 決定先不複製進收藏。
- 存放：`codex_symlink/knowledge/arry-voice-profiles/tw-refs/<來源網站>/`（已排除在 Obsidian 鏡像外），每個來源一張表（ElevenLabs 已建），`個人資產索引.md` 已加一列（11-29）。
- [x] 順手修（Arry 11-29 19:43 指示直接改）：`個人資產索引.md` 的 `arry-voice-profiles/` 一列改成現況（`Arry/`、`haidao-chenyu-tw/`，註明 `ming-narration-tw/` 已停用且不存在）；`~/.codex/voice-reply/engines.json` 的 `_note` 改寫成現況，其他設定欄位比對一致。備份在 `codex_symlink/backups/*.bak.20261129-194320`。

## 外部教材整合後續（11-17）

- **其他長流程 skill 的第 0 步**：`weekly-update-check`、`agent-weekly-review`、`upstream-refresh` 還沒加「先列步驟清單」。規則在 `codex-skill-creator`〈Design Quality Rules〉，下次修改那個 skill 時順便補，不必專程改。
- **沒實測的項目**：Agent Teams 實際組隊、Claude Workflow、Codex `--worktree` 與 AntiGravity `Workspace: "branch"` 會不會帶未追蹤檔、AntiGravity hook 能不能擋下操作、AntiGravity 子代理之間能不能互傳訊息。文件裡都已標「未實測／未查證」，真的要用時再實測，結果回寫 `parallelization-strategy.md` 或 `agent-guardrails.md`。（12-02 更新：AntiGravity 的 deid hook 11-29 已實測能擋，見 `deid/references/install.md`；它不擋危險指令，見下節第 3 項。）

## 外部教材週三深度核對提案（12-02；Arry 07:07 指示「A B 級全修」，同日處理）

已完成（細節在私有的 `codex_symlink/knowledge/upstream-sources.md` 2026-12-02 段）：

1. 封鎖規則變體：`agent-guardrails.json` 補 `git clean` 各種強制組合、`diskutil` 抹除與 `newfs_*`、`reboot`／`halt`、`git push origin main --force` 這類位置；Claude 補 `git -C *` 寫法。`codex execpolicy check` 實測必擋都擋、`git status`／`git clean -n`／`diskutil list` 放行。
2. Codex 整類放行：`default.rules` 移除 `perl -0pi -e` 整類放行與 5 月留下的一次性放行（共 10 條），另移除會連 `--delete` 一起放行的 `rsync -a`；`RISKY-ALLOW` 0。
3. AntiGravity 危險指令 hook：`cross-device-sync/scripts/agent-guardrails-hook.py`（讀同一份 json、拆 `;`／`&&`／`$(…)`／`bash -c`、讀不到就擋），經 `apply-agent-guardrails.py` 註冊為 `arry-guardrails`；`agy -p` 真機實測擋下 `git reset --hard` 與 `cat .env`、放行 `git status`。AntiGravity 桌面版要重開才載入。第二輪獨立審查 31 項（含管線送進殼、heredoc、流程控制字、長選項縮寫、大小寫、`find -delete` 等繞過）全修，審查素材 80 筆全部符合預期。未實測：hook 腳本不存在或逾時時 AntiGravity 是擋還是放行（文件當作可能放行）；`manage_task` 沒有放進 matcher（工具行為未查證）。
4. secret 第二道鎖：Claude 擋讀 `~/.codex/secrets/**`、`.env`、`.env.local`、`.env.*.local`（含 `cat`／`head`／`less` 等，規則在檔名前留邊界，不會誤擋 `python-tools.env` 這類檔），AntiGravity 由 hook 擋；Codex 沒有讀檔 deny，寫進已知缺口。需要金鑰的 MCP 由 Agent 程式啟動，不受影響。
5. Codex 沙盒：維持 `danger-full-access`，理由與補強寫進 `agent-guardrails.md`。
6. Codex skills 入口：實查 Codex 執行檔兩種來源都支援、沒有淘汰字樣，維持 `~/.codex/skills`；`check_skill_budget.py` 的 `missing_shared` 會發現失效。
7. 週日排程撞期：每週更新改到 04:30（AGENTS.md 同步）。
8. 共用資料層快照：`cross-device-sync/scripts/snapshot-data-layer.sh` 硬連結增量快照到本機（保留 8 份），每週更新 `--apply` 時執行；第一份 3268 檔已建立。
9. 兩技能 Codex 規劃模式統一成同一句（提醒一次，不切也可訪談，確認前不寫檔）。
10. AntiGravity 舊 MCP 設定：netlify 補進 `~/.gemini/config/mcp_config.json`，舊檔移到垃圾桶（有備份）。
11. 其他 B 級：`CLAUDE.md` 首行讀回檢查（找到 2 個缺檔的專案已補）、新專案 `.gitattributes`、Codex 規則截斷檢查、排程失敗人工接手步驟、Claude 自動記憶 160 行／20KB 預警、互動終端機 `rm` 改移到垃圾桶（新建 `~/.zshrc`，Agent 不受影響）。

12-03 Arry 指示「全部執行」後處理完畢：`.system (1)` 衝突副本移到垃圾桶；`default.rules` 兩條 readmoo 一行指令放行移除（下次 Codex 跑 readmoo 這兩條指令會交給自動審核，不再直接放行）；core-rules 新增〈語音輸入的理解〉、〈不可逆操作邊界〉加「被擋下不換寫法重試」、命令列 Codex 改 `gpt-6.2-sol`（6.2 沒有 terra，互動預設維持 `gpt-6.1-terra`；要改成 `gpt-6.2-astra` 另外決定）。

## 外部教材週三深度核對提案（12-12）

細節與逐條證據在私有的 `codex_symlink/knowledge/upstream-sources.md` 2026-12-12 段，以及不進 git 的 `100_Todo/archive/上游深度核對/20261212-course/` 四份報告。

要 Arry 決定：

1. ~~`report-page` 範本與伺服器程式和外部教材的既有共同片段~~、2. ~~改字退回修正~~：**12-12 已做**（Arry 指示「整份重寫」）。`report-page` 0.2.0 改成「修字模式」，伺服器重寫，130 項測試（含 Chromium、WebKit 真瀏覽器），對上游 40 字元以上重疊 0。同日 Arry 再指示「重新設計骨架」：0.3.0 的 `SKILL.md` 與 `references/visual-patterns.md` 已整份重寫（三個問題、球在誰手上、挑選／交接／釐清三種頁型），兩輪全新 Agent 對照後結論是已認不出外部教材的骨架。12-12 晚間 0.3.1 補完：分段讀取、`--port 80` 名稱判斷、修字輸入框不小於 16px、Firefox 與手機尺寸測試（215 項，0 略過）、`check_report.py` 擋切壞的檔。仍未做：真 iOS 實機的對焦放大與螢幕鍵盤；`check_report.py` 抓不到「`<main>` 中間被挖掉一段」這類不影響標籤平衡的切壞。
3. ~~Claude 桌面版攔截清單的實際執行測試（A 級）~~ **12-12 已做**：桌面版 Code 分頁在拋棄式 repo 實跑，`git reset --hard`、`git clean -fd`、`cat .env`、讀檔工具讀 `.env` 都回 permission denied，`git clean -n` 照常；紀錄在 `agent-guardrails.md`。沒有把實跑做成排程（要花用量）。原提案：`apply-agent-guardrails.py` 只比對設定檔，桌面版有沒有真的載入 deny 清單，上次實測是 09-17；要花用量、改檢查流程。
4. **12-12 已做（自己重寫）**：`video-processing-automation` 新增剪輯清單 `edit_plan.py`（驗證、依目標長度排段）、離線回饋頁 `plan_review.py`、字幕版面檢查 `subtitle_layout.py`（直式安全區、超出畫面不再默默截掉）、旋轉偵測 `probe_media.py`；`video-creation-automation` 補「一定要講到／不能出現」。本機聽寫「不帶前一段文字」只加開關 `--fresh-context`，預設沒改（要真人語音對照）；`audio-to-md` 沒動。原提案：外部教材新增的剪輯技能不採用（授權禁止散布；和 `video-processing-automation` 精華短片、`video-creation-automation` Type 04 重疊；影片技能另有工作在改）。可取的做法要不要自己重寫：互動分鏡回饋頁（逐格保留／刪掉／加回／留言、結構化回饋檔）、機器可讀的剪輯清單與依長度自動排段、訪談補「一定要講到／不能出現」、本機備援聽寫不帶前一段文字（先實測）、「燒字幕後轉直式」補字幕安全區檢查、回報解析度時讀旋轉資訊、燒字幕超過行數是否默默截掉。
5. **Arry 本人確認（仍待辦）**：Agent 讀得到的主信箱與 GitHub 的兩步驟驗證是驗證器 App 或實體金鑰（要登入，Agent 不代做）。每月資安體檢的第一項就是它。
6. **12-12 夜間已做**（Arry 指示「完成所有提案和修復所有問題」）：清空檔案類指令的封鎖（`truncate`、`cp /dev/null`、`dd if=/dev/null` 三邊都擋；重導向清空在 Claude 的 deny 規則實測 9 條都比對不到，改由 PreToolUse hook 擋，Claude 實測 `: > 檔` 被擋、`echo x > 檔` 放行；Codex 的 hook 已註冊，要 Arry 在 `/hooks` 重新信任後才生效）；core-rules 加「大量修改前留存檔點」與「兩個 Agent 同時寫記憶」兩條。
7. **12-12 夜間已做**：每月資安體檢（`agent-weekly-review` 每月第一次週報提醒，含近 30 天對話紀錄的金鑰樣式掃描）；`audit-agent-parity.py` 的端點覆寫警告；開新對話自動附上 `HANDOFF.md` 的 Next action（三個 Agent 都已註冊 SessionStart；Codex 要重新信任、AntiGravity 要重啟）；週日復盤提醒改由同一支 hook 每週帶出一次（早上 7 點後，避開清晨的排程）。
8. **12-12 夜間已做／已複核**：「Codex App」改稱「ChatGPT 桌面 App 裡的 Codex」（官方說明已查證：獨立桌面程式 2026-07 併入）；NotebookLM 改名 Gemini Notebook（官方公告已查證）只加新名當觸發詞與說明，技能代號、指令、檔名與教材內文不改；資安審查工具的命令列版查證是公開套件，但哪些方案能掃文件沒寫，檢查表改成「先確認帳號可用」並補備援。**模型檔位（維持原本）**：複核結果是公開資料顯示互動用的那一款在 Codex 與 AntiGravity 都比非互動用的低一階、較便宜。12-13 Arry 先說調高一階，了解互動模型的用途與用量差別後改為維持原本；core-rules 與本機 Codex 設定檔已改回，和調高前逐字相同。同日 Arry 補充並已寫進 core-rules：Claude 互動用是 `claude-opus-5-5` 推理強度 `medium`（非互動才是 `xhigh`）；Codex 互動用是 `xhigh`，本機設定檔原本是 `high`，已對齊成 `xhigh`。
9. **12-12 夜間已查，不用改**：用私有的課程字樣清單掃整個 LazyPack、README、HANDOFF、backlog，0 命中；12 號的來源說明段寫的是另一個公開上游（和各技能 NOTICE 的署名同一類），11 號只對到 `openai.yaml` 這類通用檔名。

13 號文件（Type 04 當初的建構提示，後來有擴充）缺的兩條 **12-12 夜間已補**：交片時給完整路徑並打開成片（非互動執行不打開）、`video-creation-automation/references/motion-resources.md` 質感參考資源清單（六個公開來源，授權已唯讀查過；只列參考，沒有加進每週追蹤清單）。

B 級與低級項目 **12-12 兩輪都已處理**，三位全新 Agent 驗收與複驗（第一輪 0 高、14 中、32 低；修正後複驗指定案例全過，另找到 1 中 5 低，已修 5 項）。還留著的：

- **要 Arry 動手**：第一次每月體檢時處理金鑰掃描命中的 19 個檔（腳本只印檔名、種類、前 4 碼，沒有打開；其中有這一輪測試用的假金鑰）；確認環境裡的 `ANTHROPIC_BASE_URL` 是不是桌面 App 自己設的。
- **12-13 補驗證**：Arry 信任 Codex 的 hook 後，三個 Agent 的對話開始 hook 都實跑有帶出暫存專案的交接標記（`claude -p`、`agy -p`、`codex exec`）；Codex 的清空檔案防護實跑有擋；Codex 開場顯示 `gpt-6.1-terra`、`xhigh`；`ai-level-check/scripts/collect.py` 只在註解提到 `codex exec`，不是呼叫端。第四位全新 Agent 複驗最後幾項修正，找到 1 中 8 低，已修（金鑰遮罩對相連的金鑰、端點檢查的家目錄、core-rules 兩句、影片技能的打開指令）。
- **沒實測**：hook 逾時時 Claude 的行為；真 iOS 實機；真人語音的聽寫對照（這次用本機合成語音比較，「不帶前文」標點與斷句變差，所以不改預設）。
- **已知擋不到**（寫在 `agent-guardrails.md` 與主檔 `known_gaps`）：Claude 的 hook 只掛 `Bash`，MCP 的終端機類工具不經過；`sleep 0 > 檔`、`$CMD > 檔`、腳本檔自己清空；Codex 的前綴規則擋不到任何重導向寫法；`--fail-open` 下整行解析不了或超過 20 萬字元時放行。
- **端點覆寫檢查**：系統內建的舊版 Python 沒有 `tomllib`，行內表會漏；`alias` 裡的賦值不報。
- **重疊檢查器**：標準函式庫 import 行不再算重疊（全庫 1004 → 759 段）；剩下的是 CSS／HTML／ffprobe 參數這類慣用寫法，抽樣沒有整段照抄，不逐段改寫。
- `check_report.py`：沒有目錄、或頁內程式會動態產生 id 的頁，中段被挖掉只會 WARN 或抓不到。
- 忽略清單範本：`secrets-prod.env.bak` 這類沒列到的資料副檔名不擋；Helm `templates/secrets.yaml`、sops 加密檔、`docs/secrets.md` 預設忽略，要自己加例外。

## 其他選做

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## 個人風格後續（12-07）

主版本 `codex_symlink/knowledge/arry-personal-style.yaml`；套用腳本 `codex_symlink/workflows/personal-style-apply/`；寫回前的備份戳記 `20261207-193133`。

- 技能優先序實測：挑一個真實任務（例如用 `report-page` 或 `soil-html-deck` 做一頁），比較加指標前後是否先讀個人風格、沒定義的才用技能預設；codex-skill-creator 的校準與保留測試都還沒跑。
- 錯題網站：手機與平板各看一次（觀念頁、遊戲、日期頁）。
- 錯題網站的解說動畫（`01-影片`）是算好的影片，要重新算圖才會換色；要不要重算由 Arry 決定。
- 錯題網站排程下一次自動產生觀念頁與遊戲時，確認是否照個人風格（提示詞走技能，技能已有優先序指標）。
- 旁白人選、短片品牌標（沒有就略過）、Q 版能不能上短片：做影片時再確認，不先決定（Arry 12-07）。


## WhisperX 路線待實測（2026-12-16）

全域 STT 改成 Groq → WhisperX → faster-whisper → MacWhisper 後，這台 Mac 測不到或還沒測的部分：

- [ ] Windows：還沒有 WhisperX 安裝腳本（`install_whisperx.sh` 只有 bash 版），目前退回 faster-whisper；要補 Windows 版並實跑。
- [ ] Colab：照上游跑的工具仍用 faster-whisper，WhisperX 沒實測。
- [ ] `media-asset-kit` `vc_swap_mac.py` 換成 WhisperX 後的完整換聲流程。
- [ ] 快歌的唱詞核對。
