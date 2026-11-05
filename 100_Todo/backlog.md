# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## 上游比對提案（11-06）

- Engineering Methods 上游 11-06 週五排程比對到 `4ae2317d`（只動 `skills/in-progress/`，判定略過）。全新 Agent 複驗抓到 LazyPack Item 40〈未直接安裝的上游項目〉手寫段落是舊數字：應改成 manifest 追蹤 39 個、不進套件 12 個、`in-progress/` 8 個並補上 `software-factory`；同段「`deprecated/` 目錄已移除」與上游現況（`skills/deprecated/README.md` 仍在）及內嵌 integration-map 不符。這段不在內嵌區塊內，sync 腳本不會重建，本輪未改；照 upstream-refresh 規則改成提案。

## 上游比對提案（10-31）

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 饒舌對決技能＋`template_battle`（新 skill，要 Suno 或 YuE2＋Ming，上游預設會用付費的 Image 2.5 畫圖）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

## 上游比對提案（11-02）

**上游 11-02 週一比對後的提案（`local-ai-short-film` 0.9.4、`media-asset-kit` 0.3.5 已整合其餘部分；以下只提案、未動手）**：

- [ ] H3 換角色／換頭（上游 `tools/h3_edit.py` 的 `recipe: body_swap|head_swap`）：要下載約 390MB 的 Alissonerdx LoRA（`setup/downloads_swap.json`）；換角色是 BFS Character Swap License（不可做成 API／SaaS，大型組織要署名），換頭 LoRA 沒有標授權。要用再決定是否寫進 `local-ai-short-film`。
- [ ] Suno 局部重唱：上游用 Kie.ai `replace-section` 只重唱幾個字或副歌再剪回定稿；本機 `kie_suno.py` 沒有這個指令，要擴充腳本、估點數並驗收。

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
