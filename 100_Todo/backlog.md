# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## 上游比對提案（10-31）

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 饒舌對決技能＋`template_battle`（新 skill，要 Suno 或 YuE2＋Ming，上游預設會用付費的 Image 2.5 畫圖）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## 上游比對提案（11-09）

來源：shanshiba-workflow 四版 11-02～11-08 的更新。11-09 Arry 核准執行，全新 Agent 驗收共九輪（第三輪起是 Arry 指示再修）。已納入 `local-ai-short-film` 0.11.0：自審與拍攝補充、手寫 spec、`vc_swap.py` 換字、Gemini Omni 修壞鏡、同帳號第二台 Colab。饒舌對決第九輪複驗沒有高級、仍有 7 個中級，依規則還原回提案。

1. **饒舌對決範本**（`rap-battle`、Item 60）：第七、八輪的問題已修進候選版（雲端跑完自己拿回 `out/`、新增 `colab pull`、中斷紀錄、macOS 防睡眠）；第九輪剩換歌只換副檔名會沿用舊分軌、BreezyVoice 防呆漏洞、中斷後 `pull` 可能拿舊 log、`colab stop` 不看中斷紀錄、H3 後被收回無法續做、`dj_pause.py` 原檔、重開後每次 `h3` 都要 `ONLY`。DJ 口白走 Ming 不在聲音路由內，候選版設計成每片先問，要不要固定下來由 Arry 決定。候選版與待修在 `100_Todo/drafts/upstream-refresh-20261109/candidate/驗收結果與待修清單.md`，要再做時從那裡接，改完重跑全新 Agent 驗收。
2. **`colab film` 的兩個舊問題**（一般短片也有，候選版已有修法）：雲端失敗仍回 exit 0，本機只看到 `FILM_EXIT 1`；片資料夾名含空白或 shell 特殊字元時指令會壞，上游最多空等 2 小時。
3. **既有版本的小問題**（11-10 驗收時順帶發現）：正式版 LazyPack Item 50 內嵌了 `.pytest_cache`（兩支內嵌腳本排除它即可，候選版已改）；`colab-cloud.md` 三個數字要對上游（饒舌範本時間上游已實測 564 秒、審片約 15 分鐘、方案價格）；一般短片的 `colab film` 在上游中途放棄或下載失敗時 `out/` 沒拿回來，重跑會蓋掉雲端新檔，本機睡眠時機器也可能被收回（候選版的 `pull` 與防睡眠可一起用）。
4. **`song-vocals.md` 的 YuE2「可以」要補條件**：Windows 標準 runtime 沒有這個模型，要另外下載 `downloads_yue2.json`（3.96 GB），下載前先問。

## kie_suno.py 低度後續（11-06）

**11-06 第五輪全新 Agent 驗收留下的低級項目（`media-asset-kit` 0.4.0；都不會丟錢或遺失任務，選做）**：

- [ ] 任務檔寫不進去時印出的救回 JSON，在 Windows cp950 輸出加上 emoji 或 Big5 外的字會 `UnicodeEncodeError`：`save_task` 改用 `ensure_ascii=True` 印。
- [ ] `file_safe` 沒限制長度：255 位元組檔名上限的檔案系統上，約 82 個中文字以上的歌名會 `WRITE_FAIL`，而提示只叫人查權限與空間；截到約 60 字或在提示補「改短任務檔的 title」。
- [ ] 歌名與 tag 都用 `_` 相接，`x_a1`＋`b` 與 `x`＋`a1_b` 會撞成同一個 mp3 檔名；改用 tag 不允許的分隔字元。
- [ ] 下載途中斷線的 `http.client.IncompleteRead` 沒被攔下，會印錯誤堆疊而不是 `NET_FAIL`（重跑 poll 可恢復）；except 加 `http.client.HTTPException`。

## Colab 運算單元規則

**Colab 運算單元規則（Arry 2026-10-11 決定。2026-10-24 01:2x（推算的 24 日當天）查餘額仍是 0 單元；「每月 24 日發放」只是從方案加入日 2025-09-24 推算，實際扣款日沒確認，而且 Colab 權益可能還沒推送到帳號）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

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
- [ ] Ming／BreezyVoice runner 只用假指令測過；有 GPU 電腦或 Colab 時實測 `engines.json` 的 `command` 與 `narration_refs`。

## 其他選做

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。
