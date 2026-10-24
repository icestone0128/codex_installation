# 專案交接

## Current state

- Repo：`main`，GitHub Private（2026-10-03 起）；GitHub Pages、Firebase Hosting、Netlify 都未啟用。2026-10-23 開工時 `.git/index` 第二次不見（推測是 Google Drive 同步），已用 `git reset`（不加 --hard）從 HEAD 重建，檔案與歷史無損。
- 全域 skills：96 個在 `codex_symlink/skills`，description 皆 ≤ 90 字元；Codex 實際清單 95 項、0 截斷（27 項隱藏區塊無需更動）。2026-10-24 完成既有 15 個技能的缺口補強；三 Agent 原生入口跟進 symlink 各 96 項，沒有新增技能名稱或另一套架構。
- LazyPack 維持 59 項：補強簡報／互動 HTML、動畫簡報、影片字幕與時間軸安全、研究證據、資訊圖、Gem 轉接、交接判讀與工具預檢；Item 07／34／48 另補登入、smoke 與政策驗收契約。完整範圍與驗證限制見 `100_Todo/archive/verification/20261024-技能整合驗收.md`。來源 commit、取捨與未知歷史基線只放私有登錄；七個原缺登錄來源均已建立本輪 HEAD 與判讀，後續從該基準追查。
- 聲音路線以 `codex_symlink/knowledge/聲音生成路由.md` 為準（2026-10-19 定案）：女聲 Anna Su → Edge 曉臻 → Apple Shufen → `say`；男聲 Edge 雲哲 → Apple Chenghan → 停。只在點名時用：Breeze Blue 公開聲音、BreezyVoice、Breeze TTS 2、VoxCPM2 聲音設計、Fish Audio Drama 3（`voice-reply --engine drama3`，0.2.0）。克隆聲音：Breeze Blue 雲端 → 本機 VoxCPM2。
- 這台 Mac 已移除 BreezyVoice 與 VoxCPM2 本機安裝（2026-10-19；垃圾桶 10-23 已由 Arry 清空，約 10 GB 已釋放）：克隆只剩 Breeze Blue 雲端，失敗就停，機密文字不能用克隆聲音。Breeze TTS 2 本來就沒裝。聲音 profile 不再鏡像進 Obsidian（`arry-assistant` 0.2.1）。
- Drama 3（`voice-reply` 0.3.1，點名才用）：雲端版暫停（2026-10-23 Arry 決定先不儲值）：金鑰與工具已備妥、額度 0、還沒選聲音，日後照 `100_Todo/drafts/drama3-voice-reply/README.md` 接著做。本機伺服器後端 `--drama3-backend local` 與 `drama3-local` 工具已寫進 skill 與 Item 37（不另開 Item）；只用假伺服器測過，這台 Mac 跑不動也不安裝。
- `code-animation-video` 0.4.2：0.4.0 整合三個上游 repo（最新 commit 都已比對，沒有新更新）；全新 Agent 驗收做出 51 秒片（PASS，−14.0 LUFS）後修成 0.4.1、0.4.2。HyperFrames 上游 10-21 停用 faceless-explainer，`hf_official.py` 改用最後一版 `207c8a4`，本機快取已對齊新安裝（官方測試 59/59）。`h3_runner.py` 還沒在真的 ComfyUI＋NVIDIA 上生成過。
- 克隆聲音短片台詞實測（2026-10-19，Breeze 7.9 點）：S1 口音怪、S3 自然，Arry 決定先不重念。
- 其他工具：Notion `ntn` 讀取可用（Agent 要加 `< /dev/null`）、Codex `cloudflare-api` MCP 已重新登入、審核橋接 hook 已信任；每週日 06:00 自動更新；`python3` 是 Homebrew 3.15。

## Next action

**待辦**

- YouTube 預檢發現共用 runtime 缺 `yt-dlp-ejs`，已有 Node 可選；未下載、登入或索取 Cookie。已修改未來安裝依賴與前檢，需實際下載時再按既有更新流程修復，不能把前檢成功當下載可用。
- 成果報告草稿 `100_Todo/drafts/reports/2026-10-17_外部教材整合成果.html` 依 repo 慣例留在草稿區、不 commit；要保存再移到 `100_Todo/archive/`。

**Colab 運算單元規則（Arry 2026-10-11 決定。2026-10-24 01:2x（推算的 24 日當天）查餘額仍是 0 單元；「每月 24 日發放」只是從方案加入日 2025-09-24 推算，實際扣款日沒確認，而且 Colab 權益可能還沒推送到帳號）**：只用 Google AI Pro 方案每月附的免費單元（官方說明每月 200 個，依方案扣款日發放；Arry 的方案 2025-09-24 加入）。**不買隨用隨付、不訂 Colab Pro／Pro+，也不提議購買。** 每次開機前，Agent 先讓 Arry 確認下面三項，任何一項不成立就停，等下個月發放：

- 免費單元已推送：Google One〈福利〉頁（one.google.com → 福利）列出 Colab。
- 餘額夠：`local_film_setup.py colab check` 的 `Current balance` 大於這一步的預估用量（見下方各步）。
- 餘額來源是方案：Colab 沒有任何購買紀錄（Arry 沒買過隨用隨付或 Colab Pro）；有購買紀錄就先停下問。

每一步開機前、`colab stop` 後各記一次餘額，算出實際用量寫進回報。

**Colab 測試短片（待 Arry 看到時執行，不設提醒）**——每一步會花單元的都先報花費、Arry 同意才加 `--yes`；全部指令都經 `local_film_setup.py`（以下簡寫 `S`）：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。全部測試預估約 8–10 個單元（每月 200 個的 5% 以內）。
- [ ] 2. 在本專案建 `100_Todo/projects/colab-test-film/`，寫 `TOOL_EVALUATION.md`（`gen-colab-ai-film` 選用、`gen-local-ai-film` unavailable），通過 `validate_tool_evaluation.py`；成片等大檔先加進 `.gitignore`。
- [ ] 3. `colab start --yes`：完整安裝，約 10.5 分鐘、約 1.5 單元。
- [ ] 4. `colab smoke --yes`：約 13 分鐘、約 2 單元；結果在副本 `setup/smoke_out_colab/`，除 RTX VSR（Linux 預期跳過）外全部 OK 才往下。
- [ ] 5. 範本短片〈被狗吃掉的作業〉：`colab film pipeline/template_local chars masters frames --yes` → 人工關卡：給 Arry 看首幀總覽 → `colab film pipeline/template_local voices h3 amb edl music ending cut review --yes` → 人工關卡：給 Arry 看成片（上游實測全程約 54 分鐘、約 8 單元，含安裝）。
- [ ] 6. `colab stop`，再跑一次 `colab check`，回報剩餘單元與本次實際用量；成片、`review/` 與挑音實際引擎複製到 `100_Todo/projects/colab-test-film/`；實測時間與單元數寫回 Item 50〈作者電腦的安裝結果〉並重新同步 LazyPack。

**審核橋接假資料測試（同樣只用每月免費單元，待 Arry 看到時執行，不設提醒）**——`D` 代表 `{{SYNC_ROOT}}/skills/data-review-bridge/scripts/review_bridge_setup.py`：

- [ ] 1. 照上面的運算單元規則確認三項，記下開機前餘額。預估約 1.5 單元（開機約 6 分鐘＋審核約 3 分鐘）。
- [ ] 2. `python3 "$D" local make_fake_data`（不含真人資料）。
- [ ] 3. `python3 "$D" bridge submit --criteria criteria/examples/text_personal_data.json --criteria criteria/examples/image_publish_check.json --criteria criteria/examples/video_publish_check.json --criteria criteria/examples/audio_personal_data.json --yes`（Arry 同意花費後才加 `--yes`）。
- [ ] 4. `python3 "$D" local score_fake <run_id>`：判定全部符合預期答案才算過。
- [ ] 5. `python3 "$D" bridge stop`，再 `bridge check` 回報剩餘單元與實際用量；結果寫回 Item 54〈作者電腦的安裝結果〉並重新同步 LazyPack。

其餘沒有立即待辦。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## Blockers

沒有技術阻塞。Colab 測試等每月免費單元。

## Last verified

2026-10-24 08:08 CST，Codex，device=Arrys-MacBook-Air.local；15 個技能的 quick_validate／Claude envelope／三 Agent 相容性稽核通過；72 個定向 Python 測試、Node helper、Chrome 起手式測試通過。獨立複驗 44＋9 項全過，兩個額外發現的參數繞過／人工校詞覆蓋問題已修正並重跑。LazyPack 52 identical、knowledge 12 identical、0 version pin；兩個 Obsidian 鏡像 diff 通過；chezmoi clean、add not needed、UNARCHIVED=0。實際合成剪片、讀本、PPTX 內嵌與中文字型預覽、四類文件生成回讀通過。雲端生成、真實 STT／TTS／H3、Windows、PPT 點播與真手機未測；本輪沒有花額度、安裝模型、擴權或發布網站。

2026-10-24 01:30 CST，Claude（Opus 5.5）收工：三個上游 repo HEAD 與登錄 commit 相同；Item 51 內嵌 55＋5 identical，空資料夾實裝無缺檔；HyperFrames 官方腳本快取由 `834e90a` 對齊到 `207c8a4`，與空快取新安裝 `diff -rq` 相同、`node --test` 59/59；LazyPack 52 identical、knowledge 12 identical、0 version pin；懶人包與 Arry 助手鏡像一致；Codex 清單 nothing to change（95 項、0 截斷）；chezmoi checkpoint clean；`MEMORY.md` ≈ 1,785 tokens、clean；T2 索引 97 則；Colab 餘額 0。

2026-10-23 22:49 CST，Codex：Item 29／50 已依兩個上游差異更新；skill quick_validate、Claude package validate、Python compile、定向行為測試與來源比對通過，三 Agent compatibility findings=0。LazyPack 52 identical／0 drift、knowledge 12 identical、version pin 0；Obsidian 兩個鏡像 `diff -qr` 通過。Codex skills 95 項／0 截斷；chezmoi clean、add not needed、`PRUNED=0`、`UNARCHIVED=0`。未更新本機 Colab clone；七個缺少上游基線的 repo 留待下一輪盤點。Git：4 個本次修改檔未 staged；12 個既有 drafts 目錄未動；未 commit／push。
