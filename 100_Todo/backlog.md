# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## 上游比對提案（10-31）

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [x] 饒舌對決技能＋`template_battle`：11-11 納入為 `rap-battle`（Item 60）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## 上游比對提案（11-09）

來源：shanshiba-workflow 四版 11-02～11-08 的更新。11-09 Arry 核准執行，五項都已納入：`local-ai-short-film` 0.11.0（自審與拍攝補充、手寫 spec、`vc_swap.py` 換字、Gemini Omni 修壞鏡、同帳號第二台 Colab）；11-11 再納入 `rap-battle` 0.1.0（Item 60）、`local-ai-short-film` 0.12.0、`media-asset-kit` 0.4.2。`rap-battle` 經全新 Agent 驗收十三輪，第十三輪複驗剩 1 個中級，是正式版本來就有的 `colab start`／`smoke` 中斷問題，Arry 決定納入、另修。

1. **中斷後的等待與 `batch` 接回**：11-11 第二批（0.13.0）、第三批（0.13.1）、11-12 第四批（0.14.0）到第十批（0.14.6）都已納入。第十批：重裝提示寫出重裝會更新或重新下載副本、重寫安裝狀態（`groq-pick --enable` 的寫法也改對）；`batch`、`hybrid` 的鏡頭路徑和上游一樣不展開 `~`；`HYBRID_KEEP` 那條補上同名舊機器的提醒；測試檔補回第九批還原時誤刪的 `ColabPullTests` 類別宣告。DJ 重念小工具第二次：驗收 0 高 3 中 6 低、修一次，複驗 0 高 4 中 6 低，照規則再還原。第十一批（Arry 選再改一版）：改成由一支工具照順序帶完整個流程，驗收 0 高 6 中 9 低、修一次，複驗 0 高 3 中 12 低，照規則整批還原。第十二批（Arry 選照方向再改一版）：第四版驗收 0 高 3 中 8 低、修一次，複驗 0 高 3 中 7 低，照規則再整批還原。第十三批（Arry 選再改一版）：第五版驗收 0 高 4 中 5 低、修一次，複驗 0 高 1 中 7 低，照規則再整批還原。第十四批（Arry 選只修這個中級）：第六版驗收 0 高 2 中 6 低、修一次，複驗 0 高 4 中 5 低，照規則再整批還原。第十五批（Arry 選再改一版）：第七版驗收 0 高 4 中 7 低、修一次，複驗 0 高 3 中 8 低，照規則再整批還原。第十六批（Arry 選再改一版）：第八版驗收 0 高 3 中 2 低、修一次，複驗 0 高 4 中 4 低，照規則再整批還原（rap-battle 維持 0.1.2、local-ai-short-film 維持 0.14.6）。第十七批（11-13，Arry 指示繼續處理完中、低級）：第九版驗收 0 高 0 中 4 低、修一次，複驗 0 高 0 中 1 低，納入（rap-battle 0.2.0、local-ai-short-film 0.14.7），同日第三輪再修成 rap-battle 0.2.1、local-ai-short-film 0.14.8，第四輪再修成 rap-battle 0.2.2、local-ai-short-film 0.14.9。接下來：
   - [x] DJ 重念與插停頓：11-13 第十七批（Arry 指示繼續處理完中、低級）納入第九版，`rap-battle` 0.2.0 加入 `scripts/dj_redo.py`、`local-ai-short-film` 0.14.7 的 DJ 提示改指向它。第八版複驗的 4 中 4 低都修好；驗收 0 高 0 中 4 低、修一次，複驗 0 高 0 中 1 低。草稿、各輪 diff 與驗收結果在 `100_Todo/drafts/dj-align-refresh/v9/`（`驗收結果.md`），舊版草稿 `v2/`～`v8/` 留著備查。
   - [x] 低（11-13 複驗）：別台電腦說明，同日第三輪補上（Arry 指示再跑一輪）。四條提示共用一段說明，帶過去、拿回來都整個取代、不合併；`local-ai-short-film` 0.14.8、`rap-battle` 0.2.1。複驗 0 高 0 中 1 低。
   - [x] 低（11-13 第三輪複驗）：在別台改的 `battle.json` 帶不回來，同日第四輪補上（回程也帶回 `battle.json`），`local-ai-short-film` 0.14.9、`rap-battle` 0.2.2；複驗 0 高 0 中 2 低。
   - 低（11-13 第四輪複驗，選做；09:44 Arry 決定 DJ 重念修到 `rap-battle` 0.2.2、`local-ai-short-film` 0.14.9 為止）：片帶走期間兩邊都改過 `battle.json` 時，提示叫人整份蓋回，會蓋掉這台的修改（工具與上游都不寫 `battle.json`，只有人手動改才會碰到，例如趁空在這台跑 `chars scenes frames` 時改 `chars_seed`）。建議改成「把那台的修改改到這台，兩邊都改過就手動合併」。
   - 低（11-13 第四輪複驗，選做）：「在那台改過 battle.json 的話，也把它帶回來蓋掉這台的，再跑 audio／再下 colab film」條件句範圍模糊，可能被讀成只有改過才跑；`local_film_setup.py` 的 `DJ_REDO_BRING_BACK` 接續處。
   - 已知、刻意維持：`--rebuild` 那一輪換聲音後再 `--abandon` 不移開任何檔（rebuild 的進度沒有 keys，改動前後一樣，符合「只移開這一輪念出來的檔」）；`--rebuild` 做到一半時 `asr_picks.json` 壞掉，工具做完重建才停下說壞了。
   - 低：`film`、`pull`、`forget` 的片資料夾仍會展開 `~`（上游 `film` 不展開，只影響加引號的寫法，多半會被「要放在副本底下」擋下）；不會開雲端的 `hybrid` 仍要過 CLI、登入與授權地區關卡（刻意保留）。
   - 已知、刻意不做：沒印 `FAILED` 的安裝失敗擋不下；`--h3-only` 與 `batch` 在新機器上的整套安裝沒有背景監看；smoke 跑完只是沒下載時重跑會整個重跑；上游 `cx()` 靜靜重試的上傳看不到，結束上游時它底下的 `colab exec` 不會跟著停；安裝死掉但 ComfyUI 子程序還在時看不出。
2. **實跑驗證**（等每月免費單元）：用 Colab 跑一小段對決，確認解壓後的檔案時間、上傳上限、閒置收回、`caffeinate` 防睡眠、`colab pull` 與中斷紀錄、開跑前的雲端檢查（`pgrep` 加完成標記）、`batch-pull`；Windows 本機的 Ming 與 ComfyUI 0.41。
3. **驗收留下的低級**：11-11 低風險那批已納入（換歌重拍範圍、`clip_savevideo.mp4`、`colab-cloud.md` 指向 `rap-battle` 第 4 點、`colab pull` 扣時間與 `--wait`、指令全名、README、Item 60 相依、署名、聲音路由克隆條件、審片約 15 分鐘）。還剩：
   - `local-ai-short-film` 主版本裡的 `.pytest_cache` 資料夾：11-11 Arry 確認後已移到垃圾桶。
   - LazyPack 去識別化：11-12 完成（commit 3ff409c），`Arry` 從 167 處降到 33 處，只剩 Item 09 範例名稱；做法見 T2 筆記 `20261112-003000-公開內容去識別化用私有覆寫加中性預設.md`。

## 上游比對提案（11-16）

來源：shanshiba-workflow 四版 11-11～11-14 的更新（週一排程）。已整合的部分是 `local-ai-short-film` 0.16.2；下面四項等 Arry 決定。

1. **RunPod 當 Colab 開不到 G4 時的備案**：上游新增 `cloud/runpod_h3.py`（查庫存、用 API 租 RTX 5090／PRO 6000、安裝、批次跑 H3、下載、刪機）與 `cloud/vm/runpod_prep.sh`。要註冊 RunPod、儲值、建 API 金鑰（金鑰要放 `~/.codex/secrets/`），上游實測亞洲機房常無空機、分到冰島／羅馬尼亞（H3 授權地區問題同 Colab）。若採用，寫進 `colab-cloud.md` 新節，花費關卡比照 Colab。
2. **`media-asset-kit`〈寫完歌詞先掃讀音〉補「台灣慣用音和大陸預設不同的字」**：上游 `poly_check.py` 新增這類檢查（例：「松柏」被唱成 bǎi）。兩輪驗收都卡在例子寫法：教育部辭典「柏」是讀音 ㄅㄛˊ、語音 ㄅㄞˇ 並列，不能說成只有一個音。建議寫法：「辭典讀音、語音並列，或台灣慣用音和大陸預設不同的字，生成器多半照大陸念法唱；pypinyin 給的是大陸預設」。
3. **`knowledge/讀音換字表.md` 收上游 `pron_guard_rules.json` 的幾筆**（長出→掌出、MV→M.V.、Suno→蘇諾、句首 AI、「週」用 vc_swap 換字）：放在〈其他團隊的紀錄（只供參考）〉會和「同引擎可試用」矛盾。要選：改段落標題成「只供參考；同引擎可試用，聽過才算」，或只當候選、本機重聽後才記進〈本機紀錄〉。「週」那筆要附 `vc_swap.py` 的前提（Windows＋NVIDIA、MMS_FA 非商用）。
4. **`knowledge/聲音生成路由.md` 第 3 行過時**：仍寫 `local-ai-short-film` 用「H3 自念與 BreezyVoice 念錯備案」，skill 0.16.1 起已是 Ming 固定音軌優先、BreezyVoice 再備案。改路由檔屬 C 級，等 Arry 同意。

## kie_suno.py 低度後續（11-06）

**11-06 第五輪全新 Agent 驗收留下的低級項目（`media-asset-kit` 0.4.0；都不會丟錢或遺失任務，選做）**：

- [ ] 任務檔寫不進去時印出的救回 JSON，在 Windows cp950 輸出加上 emoji 或 Big5 外的字會 `UnicodeEncodeError`：`save_task` 改用 `ensure_ascii=True` 印。
- [ ] `file_safe` 沒限制長度：255 位元組檔名上限的檔案系統上，約 82 個中文字以上的歌名會 `WRITE_FAIL`，而提示只叫人查權限與空間；截到約 60 字或在提示補「改短任務檔的 title」。
- [ ] 歌名與 tag 都用 `_` 相接，`x_a1`＋`b` 與 `x`＋`a1_b` 會撞成同一個 mp3 檔名；改用 tag 不允許的分隔字元。
- [ ] 下載途中斷線的 `http.client.IncompleteRead` 沒被攔下，會印錯誤堆疊而不是 `NET_FAIL`（重跑 poll 可恢復）；except 加 `http.client.HTTPException`。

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

## 自動記憶外漏（2026-10-31 完成）

- [x] Arry 決定照建議分流並關閉自動記憶。5 則處理結果：`user-action-at-bottom` 已在 `memories/MEMORY.md`〈協作偏好〉不重寫；`let-arry-pick-voices` 併入 `knowledge/聲音生成路由.md` 共同規則；`follow-upstream-defaults` 寫成 ad_hoc note `20261031-234800-整合上游影片聲音skill照上游預設.md` 並加進 `INDEX.md`；Readmoo 兩則補進 readmoo_exporter `000_Agent/skills/readmoo-md-pipeline/references/failure-shields.md`（commit `7f2174a`，已 push）。7 個原檔（含兩份 MEMORY.md）已移到垃圾桶；`~/.claude/settings.json` 設 `autoMemoryEnabled: false`（不受 chezmoi 管理，備份 `codex_symlink/backups/settings.json.bak.20261031-234707`）。

## 聲音路由後續（2026-11-01）
- [ ] Kie.ai（只在有付費 Suno 時用，Arry 2026-11-01 決定）：Arry 建立 key 後跑 `kie_suno.py save-key --from-clipboard` → `key-check` → 一首 `submit`（先報點數）→ `poll`，確認下載與歌詞一致；目前送件與下載未實測。
- [ ] ElevenLabs `api-default` 備用：要用時先讓 Arry 試聽選 Default 女聲／男聲，寫進 `engines.json` 的 `elevenlabs_default_voice_ids`（Default 聲音 2026-12-31 停用）。瀏覽器路線已實測可用（男 Juin `7Sk22fdUzAroSHJkVoXB`）。
- [ ] Ming／BreezyVoice runner 只用假指令測過；有 GPU 電腦或 Colab 時實測 `engines.json` 的 `command` 與 `narration_refs`。實測時一併確認 runner 有先把台詞轉成簡體再送 Ming（上游 `make_ming.py` 有做，`voice-reply` 的 runner 要自己做；原專案團隊 11 月的教學影片裡，簡體訓練的配音模型 27 句繁體輸入只有 3 句至少念對一次，轉簡體後 22 句），畫面字幕仍用繁體（11-14）。

## AI 影片新手課：後續集數與待決定規則（2026-11-14）

第 1–3 集已整合進 `local-ai-short-film` 0.15.x、`media-asset-kit` 0.5.1、`voice-reply` 0.4.6（commit 3f94c68、a371799；出處與比對紀錄在 `codex_symlink/knowledge/upstream-sources.md`〈2026-11-14 原專案團隊公開教學影片〉）。

- [x] 第 4 集（審片）、第 5 集（加映：課本做成歌）2026-11-15 整合進 `local-ai-short-film` 0.16.0、`media-asset-kit` 0.6.0、`voice-reply` 0.4.7（出處與比對紀錄在 `upstream-sources.md`〈2026-11-15 原專案團隊公開教學影片〉）。
- [x] 和現行規則衝突的四項，2026-11-15 Arry 都已決定，寫進 `local-ai-short-film` 0.16.1 的 `production-flow.md` 與 `media-asset-kit` 0.6.1：
  - ~~第 1–3 集：台詞已講完後 H3 自己換鏡，能不能直接剪掉鏡尾~~ → 照建議：台詞念完、剪掉的部分不影響動作時才可以剪，其餘照舊重拍（〈鏡頭與空間〉）；
  - ~~第 1–3 集：念錯時的修法順序，真人錄那一句要不要排在 Ming 前面~~ → 照建議排在前面：重抽 → 換字 → 真人錄 → Ming → BreezyVoice，真人錄限角色參考音本來就是那個人的錄音（〈語音〉表）；
  - ~~第 1–3 集：「畫面上的中文一律後製」要不要補道具字例外~~ → 照建議補：道具上的少量字可在首幀畫，首幀與成片都逐字核對，走樣改回後製；
  - ~~第 5 集：Suno 局部重唱回來的版本，人聲連同音樂整段換，還是只換人聲、伴奏不動~~ → 2026-11-15 Arry 決定：先照現行規則整段換，試聽檢查沒過再改用教學的只換人聲；已寫進 `song-vocals.md`〈接回定稿〉（`media-asset-kit` 0.6.1）。

## 外部教材整合後續（11-17）

- **待 Arry 決定**：外部教材建議只讀探索的子代理改用較小、較便宜的模型。這和 `core-rules.md`〈跨環境與腳本執行一致性規範〉第 4 點（Claude 用 `claude-opus-5-5`）衝突，改的話是改共用規則既有條目（C 級），所以 11-17 沒有動。
- **其他長流程 skill 的第 0 步**：`weekly-update-check`、`agent-weekly-review`、`upstream-refresh` 還沒加「先列步驟清單」。規則在 `codex-skill-creator`〈Design Quality Rules〉，下次修改那個 skill 時順便補，不必專程改。
- **沒實測的項目**：Agent Teams 實際組隊、Claude Workflow、Codex `--worktree` 與 AntiGravity `Workspace: "branch"` 會不會帶未追蹤檔、AntiGravity hook 能不能擋下操作、AntiGravity 子代理之間能不能互傳訊息。文件裡都已標「未實測／未查證」，真的要用時再實測，結果回寫 `parallelization-strategy.md` 或 `agent-guardrails.md`。

## 其他選做

- `sync-lazypack-embeds.py` 在 git worktree 裡會把 `codex_symlink` 與 `antigravity_installation` 的預設路徑算錯（`REPO.parents[1]`、`REPO.parent`），要手動帶 `--sync-root` 與 `ANTIGRAVITY_REPO`；選做修正：改用 `git rev-parse --git-common-dir` 找主 repo（11-12）。

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。
