# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## Mac 本機路線全面接進 skill（11-26）

Arry 11-26 15:58 指示：把所有已驗證的 Mac mini（M5 Pro 64GB）本機路線接進 skill，再逐一把沒測過的項目做完（**VoxCPM2 不再本機安裝與使用**），全部完成後改寫 LazyPack、記錄踩坑，讓其他 Mac 從 repo 安裝後就能用。GPU 一次只跑一件；每次下載前仍報檔名、來源、大小。實測細節與草稿在 `100_Todo/drafts/mac-mini-local-models/`（`可行性報告.md`、`h3_mac_test.py`、`compare/`）。

已完成並推送（11-26）：
- YuE2 Mac 本機（`media-asset-kit` 0.13.0 `yue2`、`song --engine`）、動畫配樂 Music 3 優先（`code-animation-video` 0.4.9）：b8ebc57。
- 短劇首幀 `codex_frames.py`：69ea6be；Qwen-Image 2.1（`qwenimage`／`media_kit.py image`）與 `image-generator` 的 `codex_image.py`：07db40d；生圖順序 Codex → Gemini（`agy -p`）→ 本機 Qwen：29b8bd4（`local-ai-short-film` 0.20.0）。

A. 已驗證、接進 skill：
1. 影片放大：`media-asset-kit` 0.15.0 `upscale` 元件與 `media_kit.py upscale --shot near|medium|wide|dance`（近中景 Apple 內建 4 倍再縮 1080p、全景舞蹈 FlashVSR+ turbo 2 倍；vpipe 從原始碼編 `vpipe-cli`）。程式、說明、短劇流程、tool-catalog 已改，實測通過（真人片段近景 6 秒、全景 36 秒、73 格、聲音保留）；**待：LazyPack 同步、鏡像、commit**。
2. Breeze TTS 2（角色參考音設計，權重與產出不能商用）：模型已在 `media-asset-kit/breeze-tts2/model`，走 `mlx-audio` 共用 venv；要做成元件與指令，並寫進短劇 `voices` 的 Mac 做法。
3. H3 本機路線（路線 B）＋DMAD：ComfyUI `f40a4fb`＋ComfyUI-GGUF（`loader.py` 本機 4 處修補）、unsloth GGUF（Ref2VA 剪枝 Q8_0＋Qwen3-VL Q4_K_M）、Comfy-Org VAE、DMAD LoRA（上游鎖定版本、用上游 `dmad_lora_convert.py` 轉檔）；執行器以 `h3_mac_test.py` 為底（預設 DMAD 4 步、`--full14`、寬高 32 的倍數、首幀＋參考圖＋參考聲音）。要做成可安裝元件（安裝、修補、下載、轉檔、試做）並寫進短劇流程的 Mac 路線。

B. 沒測過、要逐一完成：
4. H3 原尺寸 1344×768 一鏡要多久（4 步）。
5. 上游要 14 步的四類鏡頭：骨架舞蹈、群舞、含淚細膩表情、Combat LoRA 拉滿（各比 4 步與 14 步）。
6. 骨架控制舞蹈：ControlNet Fun Union 2.0（上游 `downloads`）＋白模（`make_whitemodel.py`）。
7. 動作 LoRA：Combat_V2、GunFu、Motion_Repair、速度滑桿（上游 `setup/downloads_action_loras.json`）在 GGUF 模型上能不能用。
8. 角色 LoRA 訓練（首幀的 LoRA 做法：`make_lora_dataset.py`＋訓練，上游用 AI Toolkit）在 Mac 上能不能做。
9. 遠景小臉修補 `face_refine.py`（H3 低強度重畫臉；10-25 曾決定先不下載，這次 Arry 指示要做）。
10. 換角色／換頭 `h3_edit.py`（Alissonerdx LoRA，約 390MB）。
11. `vc_swap.py` 換字（第一次會自動下載 MMS_FA 與 `large-v3`；MMS_FA 是 CC-BY-NC，營利不能用）。

C. 收尾：
12. 改寫 LazyPack（其他 Mac 從 repo 安裝即可用：安裝順序、前置工具、下載量、macOS 26 與記憶體門檻）、把踩坑整理進各 skill 的 `references/` 與 ad_hoc note、commit／push、Obsidian 鏡像與駕駛艙；`HANDOFF.md` 其他過時的行（例如本機引擎開關、唱詞歌、短劇版本）在收工時一起更新。

已知踩坑（收尾時寫進文件）：H3 寬高要 32 的倍數（768×432 會失敗）；H3 片段給 vpipe 要先轉標準 H.264（不然格數變兩倍）；vpipe 模型登記在執行資料夾的 `data.mdb`、`model-fetch` 要 `model_path`＋stdin 接 `/dev/null`；`agy -p` 無人值守要 `--sandbox --dangerously-skip-permissions`，且提示詞要緊接在 `-p` 後；mlx-Yue 權重資料夾只能有清單上的檔（用硬連結建 `converted/`）；本機 Qwen-Edit 在 Mac 首幀會有殘影、速度約 20–30 分鐘一張。

## 上游比對提案（10-31）

上游 10-31 比對後留下的三項提案，都還沒動手。

2026-11-17 重查上游 colab 版 `82022cf`：一般短片範本 `template_local/make_film.py` 的步驟仍是 chars、masters、frames、voices、h3、amb、edl、music、ending、cut、review，沒有 Ming 也沒有 YuE；Ming 與 YuE 只在饒舌對決資料夾跑。下面三項仍要等上游支援，或自己加子指令並花 Colab 單元驗收（目前餘額 0），所以維持提案。

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## 上游比對提案（11-09）

來源：shanshiba-workflow 四版 11-02～11-08 的更新。五項提案 11-09～11-13 都已納入（`local-ai-short-film` 0.11.0～0.14.9、`rap-battle` 0.1.0～0.2.2、`media-asset-kit` 0.4.2；DJ 重念工具第九版的草稿與驗收在 `100_Todo/drafts/dj-align-refresh/v9/`）。剩下：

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
- [ ] ElevenLabs `api-default` 備用：要用時先讓 Arry 試聽選 Default 女聲／男聲，寫進 `engines.json` 的 `elevenlabs_default_voice_ids`（Default 聲音 2026-12-31 停用）。瀏覽器路線已實測可用（男 Juin `7Sk22fdUzAroSHJkVoXB`）。
- [ ] Ming／BreezyVoice runner 只用假指令測過；有 GPU 電腦或 Colab 時實測 `engines.json` 的 `command` 與 `narration_refs`。實測時一併確認 runner 有先把台詞轉成簡體再送 Ming（上游 `make_ming.py` 有做，`voice-reply` 的 runner 要自己做；原專案團隊 11 月的教學影片裡，簡體訓練的配音模型 27 句繁體輸入只有 3 句至少念對一次，轉簡體後 22 句），畫面字幕仍用繁體（11-14）。

## 外部教材整合後續（11-17）

- **其他長流程 skill 的第 0 步**：`weekly-update-check`、`agent-weekly-review`、`upstream-refresh` 還沒加「先列步驟清單」。規則在 `codex-skill-creator`〈Design Quality Rules〉，下次修改那個 skill 時順便補，不必專程改。
- **沒實測的項目**：Agent Teams 實際組隊、Claude Workflow、Codex `--worktree` 與 AntiGravity `Workspace: "branch"` 會不會帶未追蹤檔、AntiGravity hook 能不能擋下操作、AntiGravity 子代理之間能不能互傳訊息。文件裡都已標「未實測／未查證」，真的要用時再實測，結果回寫 `parallelization-strategy.md` 或 `agent-guardrails.md`。

## 其他選做

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。
