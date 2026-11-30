# 專案交接

## Current state

- 開工部署檢查（11-30）：`startup-sync` 第 10–12 步改成讀專案 `AGENTS.md` 的部署宣告加標記檔，逐項唯讀檢查（對照表 `startup-sync/references/deployment-checks.md`：Pages、Firebase、Netlify、Cloudflare Pages／Workers／D1、Apps Script、Supabase、Railway）；`project-init-sync` 與 LazyPack 10 號同步改成每項服務都問、都記。19 個專案的 AGENTS.md 已補齊部署宣告並 commit（codex_installation `c08ef35`），實測線上狀態與宣告一致。
- doc-to-md 1.9.0（11-30，1.9.0 新增選檔視窗 `scripts/doc_md_gui.command`／`.bat`，可拖拉檔案（安裝程式選配裝 `tkinterdnd2`）；上游安裝包 1.6.1／ocr-to-md 1.0.3／內附 OCR 核心 1.1.0 改寫整合；1.8.2 補自動分流與合併模式的向量圖表開關、英文圖表標題變小標；1.8.3 把舊整合留下的逐字段落全部改寫）：`.docx` 走 router（python-docx，依標題樣式切章節、表格與清單保留），資料夾批次輸出到 `<資料夾>_md/<相對路徑>/<檔名>_<副檔名>/`；繁體原文不再被 s2twp 改詞；OCR 補上混合頁只辨識影像區、原生字保留、亂碼文字層改送 OCR、零正文判失敗、模型雜湊檢查與 `--max-side`。53 項測試通過，本機已重跑安裝器；LazyPack 18 號已重建。`codex-skill-creator` 的 `check_source_overlap.py` 11-30 修正（原本漏讀 .py 來源，1.8.0 的「重疊 0」不成立），doc-to-md 整包 22 檔重量後已全部改到 0；`install.bat` 的改寫沒在 Windows 實跑。
- audio-to-md 選檔視窗（11-30）：`scripts/audio_md_gui.command`／`.bat`，可拖拉檔案、可勾只用本機轉錄、顯示雲端同意狀態；Mac 引擎 venv（Homebrew 3.14）沒有 Tk，安裝程式另建 `~/.codex/audio-to-md/gui-venv` 給視窗用。真滑鼠從 Finder 拖拉尚未實測。兩個技能的 Windows 啟動檔都未實跑。
- 同一創作者另三包（11-30）：rightproblem-coach、agent-dev-coach 沒有功能缺口；deid 補上出生日期隔一行漏遮（deid_program `171946f`，Item 49 已重建、`~/.deid` 已重裝）。11-30 上午三個技能與上游逐字相同的段落已全部改寫到 0（deid 在 deid_program，833 PASS；Windows 腳本未實跑）。11-30 中午再依 A／B 級標準清點，修好批次檔換行與括號路徑、deid Windows 自動找模型、測試拆段假資料、agent-dev-coach `<head` 計數；剩下只有 Windows 實機等沒辦法在這台驗證的項目。11-30 下午用本機 Qwen3.5-35B（MLX）實測 deid 語言模型檔位，修掉數值洩漏、重複代號、自動選檔位、可逆模式假名被擋、還原標題帶真名五項（deid 859 PASS，Item 49 已重建）。11-30 下午 doc-to-md 1.10.0：多頁 TIFF 不再只剩第一頁（A 級），補上圖片本機 OCR、摘要不改正文檢查、`--ocr always` 重辨文字層、兩欄重排（82 項測試，Item 18 已重建）；audio-to-md 對上游沒有功能缺口。
- 轉 Markdown 家族五包總核對（11-30）：vlm-to-md、doc-vlm-to-md、audio-to-md 1.2.0 早已整合，功能逐項補齊（audio-to-md 兩條路線改共用校稿規則、舊旗標相容、解除安裝說明）。11-30 07:40 兩個技能已全部改寫到來源重疊 0（行為前後比對相同；Windows `.bat`／`.ps1` 未實跑）。出處與比對結果在 `knowledge/upstream-sources.md` 檔尾。
- deid 讀檔防護（11-29 完成）：hook `deid/scripts/deid_guard_hook.py` 在三個 Agent 都已註冊並用假檔實測（Codex 已在 `/hooks` 信任）；Claude 另有 `agent-guardrails.json` 的 `forbidden_claude_paths` 原生拒讀。限制：萬用字元拼出檔名的指令擋不到、hook 不是完整 shell 解析器、Windows 要替換上游 `gen_voice.py` 才能完全擋（未做）；細節在駕駛艙 11-29 各段。
- 台灣腔聲音收藏（11-29）：`codex_symlink/knowledge/arry-voice-profiles/tw-refs/`，總目錄 `README.md`。ElevenLabs 80、Breeze Blue 25、Fish 官方 4、Google 6 收原始試聽檔；Apple 14、Edge 3 用統一字稿生成（字稿在 `盤查紀錄/統一字稿.txt`）。每站一張表，D 欄音檔類型、E 欄 Arry 的取用註記；用途是自己聽、留檔、非營利，不拿去餵 AI。Narakeet 不追蹤、Fish 社群聲音與本機模型音檔不收。

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉），`check_context_budget.py` 只把關 HANDOFF 形狀與跨檔重複（11-01 拿掉所有檔案大小預算）；16 個專案三層去重已完成。Claude 自動記憶已關閉（`autoMemoryEnabled: false`），5 則已分流回共享層與 readmoo 專案。11-15 `core-rules.md` 新增〈zsh 指令寫法〉（Arry 同意升級，LazyPack Item 09 內嵌已重建）。
- 三 Agent 契約：`core-rules.md` 定案三 Agent 終端機互調規格（`codex exec`、`claude -p`、`agy -p`）。本機已安裝 `antigravity-cli`（11-08 每週更新後為 1.5.3），實測指令通訊正常，納入每週更新排程。
- 外部教材整合（11-17，commit bba92da）：`parallelization-strategy.md` 補三層隔離（子代理／組隊／worktree）與 worktree 陷阱，`subagent-strategy.md` 補委派交代清單，`coding-standards.md` 補〈先講假設，再動手〉，`agent-guardrails.md` 補〈Hook design principles〉，`codex-skill-creator` 補三條寫作規則，`startup-sync`／`shutdown-sync` 加第 0 步先列清單；LazyPack 09／10／11／16 已重建。實測：`.worktreeinclude` 會把未追蹤檔帶進 `claude --worktree`（2.1.311）、Codex `spawn_agent` 預設帶整段主線（0.169.0）。教材建議子代理改用較便宜的模型，Arry 決定維持 Opus（11-17）。
- 資安（10-31）：全部 commit 與資料層複核完成，報告在 `100_Todo/archive/security-audit/`（不進 Git）；機密掃描器第十三輪（11-01）補三段點號密碼、10–19 字元亂碼 key、純字母 key，1 MB 分隔符長行 15 秒→0.7 秒；回歸 411／411，16 個 repo 實檔新舊比對 0 增 0 減，共用 hook。11-25 `status` 加 hook 執行權限檢查（`not-executable` 會 exit 1），回歸 415／415。
- Drive 上的 git（11-24～25）：`startup-sync/scripts/git_index_guard.py` 會把 Drive 停在 `.lock` 檔名的 git 檔改名回去（`GIT_LOCK`），startup／shutdown-sync 也會跑 `commit_secret_scan.py status`。18 個 repo 的 22 個 lock 已修好，89 個 skill 腳本、54 個 hook 的執行權限已補回。比較報告 `codex_symlink/memories/archive/2026-11-24-drive-git-lock-殘留比較報告.md`。
- 全域 skills 96 個、Codex 可見 91 項（11-29，description 都沒被截斷）；LazyPack 64 份序號文件，0 version pin。
- LazyPack 去識別化（11-12，commit 3ff409c）：`Arry` 從 167 處降到 33 處，只剩 Item 09 的範例名稱「Arry 助手」；skill 主版本改成中性說法，視覺筆記的個人風格（簽名、作品集）移到私有的 `knowledge/visual-note-style-profile.yaml`，skill 會優先讀它。
- 聲音路由（11-01 定案）：三條路線與引擎順序只寫在 `knowledge/聲音生成路由.md`。`voice-reply` 0.4.8：性別必填、克隆輸出不印私人 voice ID、機密克隆只跑標記本機的 runner、走到 ElevenLabs 先 exit 3 問 Arry；11-13 加 `--breeze-speaker-boost`；11-14 加〈Misread Words〉念錯字的讀音換字（只改送給引擎的文字、字幕留原字、依引擎記進 `knowledge/讀音換字表.md`），短劇與影片處理都指向它；11-15 補不帶提示詞聽寫與交付前專門聽換字表記過的字；11-17 定案交付前專門聽與先查表都只算〈本機紀錄〉，其他團隊的紀錄只當候選。11-17 也依 11-16 提案補 `media-asset-kit` 0.6.2（歌詞讀音看整個詞條、辭典台灣音和大陸預設不同就先換同音字）、讀音換字表收上游四筆、路由檔第 3 行改指向 skill。
- AI 影片新手課第 1–5 集都已改寫整合（11-14 第 1–3 集 commit 3f94c68、a371799；11-15 第 4–5 集 commit 9fbdf02、fd28b2e、adc810a）：`local-ai-short-film` 0.16.1（〈審片與發布前的補充〉、`licenses-and-limits.md`〈公開前逐項查核〉）、`media-asset-kit` 0.6.1（〈教材歌與修字的補充〉）；和現行規則衝突的四項 11-15 都由 Arry 決定並寫入（剪鏡尾條件、念錯修法真人錄排在 Ming 前、道具字首幀畫、局部重唱先整段換再只換人聲）。全新 Agent 驗收六輪加總複查，1 高 5 中 10 低全部修正。
- 影片（11-13，commit dfb9861）：`video-creation-automation` gotchas 補旁白混音規則；`hyperframes snapshot` 有 `GEMINI_API_KEY` 時預設把畫面上傳給 Gemini，私密素材加 `--describe false`。
- 本機引擎開關（每台各自的 `~/.codex/voice-reply/engines.json`）：Mac mini 開 Ming（`ask_ref`，每次先問台灣腔參考音）、BreezyVoice 關，VoxCPM2 不再本機安裝與使用（11-26 Arry 決定）；MacBook Air（11-01 狀態）關閉 Ming、BreezyVoice、VoxCPM2，旁白從 Breeze Blue 起跑；ElevenLabs 女 Anna Su、男 Juin 都是聲音庫聲音，免費方案 API 叫不到（402），網頁可用（11-01 Claude in Chrome 實測，扣免費額度）。
- 去人聲對白底軌（`media-asset-kit` 0.5.0 起，11-13）：`scripts/vocal_bed.py` 預設高品質分離、整段共用一條伴奏、要留的人聲依時間窗疊回並補償廣播式壓低；說明在 `references/dialogue-bed.md`。
- 唱詞歌（`media-asset-kit`）：先要有付費 Suno（免費方案等於沒有，11-01 定案）；有 Kie.ai key 走 `kie_suno.py`（11-06 起可 `replace` 局部重唱；11-17 修好 4 個低級，下載檔名改成 `<歌名>+<tag>_vN`），沒有 key 才代操作網頁；沒有付費 Suno 依營利選 YuE2／ACE-Step。尚無 Kie key。YuE2 在 Windows 標準 runtime 要另外下載約 3.96 GB，先問（11-11）。
- 短劇（`local-ai-short-film` 0.16.2，11-16 上游比對補混音 loudnorm、讀音檢查盲點與句首 AI；`rap-battle` 0.2.2）：Mac 上的上游副本 11-15 fetch 到 `82022cf`，工作目錄仍停在舊版 `0bd9a71`（runtime 不自動追 head，讀新文件用 `git show origin/HEAD:<路徑>`）。DJ 重念工具第九版（`rap-battle` 的 `scripts/dj_redo.py`）11-13 納入正式版，Arry 決定修到這版為止，剩 2 個低級為選做；草稿與驗收在 `100_Todo/drafts/dj-align-refresh/v9/`。換角色／換頭除了 Windows＋NVIDIA 本機 runtime，Mac mini 也能經 `media-asset-kit` 的 `h3_upstream.py h3_edit` 跑（11-26）；Colab 開機前估算、手寫 spec、`vc_swap.py` 換字、Gemini Omni 修壞鏡、同帳號第二台 Colab 都已納入；片資料夾有 `battle.json` 時走 `rap-battle`（Item 60）。
- 清理：11-12～14 的清單在 `100_Todo/archive/cleanup/`（不進 Git，要從垃圾桶還原時查這裡）。11-29 Arry 指示刪掉全部備份：`codex_symlink/backups` 760 項移到雲端硬碟垃圾桶（30 天內可救回；週六排程正在用的 1 份保留），對話暫存與 `__pycache__` 一併清掉。`codex_symlink` 不在 Git，這之前的技能改動已沒有備份可退，只能從 LazyPack 的 Git 紀錄找公開技能的舊版。
- Colab：11-14 `colab check` 仍是 0.00 單元（10-24 也是 0），免費單元可能沒推送到帳號；本機 Colab CLI 0.7.5，有 0.8.0 可更新（每週更新會處理）。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程（11-29 改）：週一 mathruffian、週三外部教材、週五 Engineering Methods，每次都做深度核對（`upstream-refresh` 0.3.0，輪替紀錄在 `knowledge/upstream-audit-ledger.json`）；週六 06:00 `skill-selfcheck` 檢查沒有上游的技能＋`media-asset-kit`；週日 06:00 每週更新（含本機工具 HyperFrames CLI）接著跑 `vendor`、`extra` 上游核對。所有排程有變更就 commit 並推送（Arry 11-29）。chezmoi 與 Python bridge 正常；MCP 13 個（含需要登入、沒在用的 claude.ai Microsoft 365，Arry 11-27 決定不移除；門檻 12 個是建議值）。
- 11-28～29 技能補齊：film_mac 自審 22 個 bug、簡報／聲音／影像第二輪 18 項、`code-animation-video` 0.8.0 改照 HyperFrames 現行解說片流程、`voice-coach` 2.5.2 同學姓名不另外排除（不公開，Arry 決定）。逐項紀錄在 Obsidian〈全域 Skills 同步〉與駕駛艙。
- 11-29 週日排程與後續：每週更新 0 失敗；上游 vendor／extra 9 個單位深度核對，A 12 條、B 全部修完，核對紀錄 43 個單位 A／B 都是 0 待修；提案 ①～⑧ 都已處理（doc-to-md 重裝、工具清單、nlm 鑰匙圈提醒、NotebookLM 維持 protected、`brainstorm` 0.2.0 本機視覺輔助、`code-animation-video` 0.9.0 本機音效與強拍、HyperFrames 舊參考檔改短頁、`speak-human-tw` 評測 SF 26／27、SNF 0 並規定改規則必跑評測）。報告在 `100_Todo/drafts/上游深度核對/20261129-*`，出處在 `knowledge/upstream-sources.md` 檔尾兩段。

- 11-29 模型規則與專案對齊：core-rules 第 4 點定案（互動預設 Codex terra xhigh、AntiGravity gemini-4-hydrogen-xhigh、Claude opus 5.5；命令列 Codex sol high、agy gemini-4-neon-high、Claude opus 5.5 xhigh；生圖用預設）。五個專案（sensebar、tech_job、readmoo、learn_from_meetings、straight-a）的 CLI 呼叫已對齊並真實跑過 agy；AntiGravity 路線從 Google `gemini` CLI 改成 `agy`。straight-a 的 Claude 依 Arry 維持 Sonnet／Haiku＋中。agy 實測：`--mode plan` 加 `--disable-slash-commands` 會取消唯讀；accept-edits 下終端機指令會被自動拒絕且結束碼仍是 0，各專案已偵測並用 `--settings` 白名單放行需要的指令。
- 11-29 12:25 Arry 指示清除全部備份：`codex_symlink/backups/` 的 101 份移到 `~/.Trash/codex-backups-cleanup-20261129-122526/`（45 份走 `trash`、56 份 513 後改 `mv`），本檔與 backlog 提到的 `backups/*.bak.*` 路徑已不在原處。
- Mac mini 本機模型（11-25～26）：十四個 Mac 本機元件全部接進 `media-asset-kit` 0.20.0 與 `local-ai-short-film` 0.23.0（Ming、Drama 3、Breeze TTS 2、Music 3、YuE2、ACE-Step、Qwen 生圖改圖、放大、H3 GGUF＋DMAD、`h3motion` 白模與動作／換角色 LoRA、`h3facerefine`、`vcswap`、`loratrain`）；上游 H3 工具經 `h3_upstream.py`、換字經 `vc_swap_mac.py` 原封不動地跑，ComfyUI 的 MPS 問題由 `comfy_mac_compat.py` 修補。11-26 晚加 `film_mac.py`：一個指令原封不動跑上游 `make_film.py`／`make_battle.py`（三鏡短片、對決迷你場、兩人白模都實測過；`rap-battle` 0.3.0 加 Mac 本機路線）。LazyPack 53 號新增〈Apple Silicon Mac 本機元件〉、50 號補 Mac 本機做片、60 號補 Mac 本機對決。踩坑：ad_hoc note `20261126-184200-Mac跑NVIDIA寫的AI工具的五個坑.md`；實測紀錄 `100_Todo/drafts/mac-mini-local-models/`（不進 Git）。
- 本機整合：Excalidraw 官方遠端 MCP 已接三 Agent；Heptabase Explainer Studio CLI 已安裝，LazyPack Item 02 含兩者安裝步驟與安裝器。使用限制、實測與跨機待驗事項見專案駕駛艙。

## Next action

- **YuE 流程改用 ACE-Step 跑通（11-27 上午）**：照上游 Plan C（`ace_song.py`→`pick_song.py`→`song/`），對決迷你場與單首歌都在 Mac 跑通；新增 `film_mac_tools/ace_song.py`、`film_mac.py tool` 可在單首歌資料夾跑生歌挑歌工具。坑與實測在 `rap-battle`〈歌〉與 `100_Todo/backlog.md`。
- **上游踩坑逐條對照與剩餘實測（11-27 早上完成）**：12 個上游影像 repo 的踩坑紀錄 516 條逐條對照，部分 66、缺 12 全部補進 skill（`media-asset-kit` 0.20.2、`local-ai-short-film` 0.23.2、`code-animation-video` 0.5.2、`rap-battle` 0.4.3、影片處理與製作）；可在 Mac 跑的實測全部跑完（原尺寸 H3 一鏡 1903 秒、聽寫 A/B 判定一致、借字可行要人聽等），明細在 `100_Todo/backlog.md`〈上游踩坑紀錄逐條對照與剩餘實測〉。49 鏡原尺寸已在 11-27～28 整場跑過一次（約 24 小時，見 backlog），11-29 Arry 決定不再重跑；Keynote 點播之後再看。
- **影像類上游全面核對（11-27 完成）**：12 個上游影像 repo 逐項核對並整合，Mac 都有解法；逐項結果、沒實跑的項目與待決定事項在 `100_Todo/backlog.md`〈影像類上游全面核對（11-27 凌晨）〉。上游 `codex-review` 11-27 決定採用（預設模型 `gpt-6.1-sol`，交片前送一輪）；Blender MCP 11-27 已裝（三個 Agent，Item 02 安裝器）；cv2、Playwright 已進共用 python-tools；先前沒實跑的項目除了 Keynote／PowerPoint 點播都跑過了（Keynote 開檔與匯出已用 `soil-motion-deck` 0.2.2 的 `keynote_check.py` 驗過，要新版 Keynote；點播仍要人）。終端機 Claude CLI 11-27 已重新登入，`claude -p` 經 Blender MCP 驗過；MCP 變 13 個，超過門檻 12。
- **Mac 本機路線（11-26 完成）**：這台不必開 Colab，短片與饒舌對決都能用 `film_mac.py run` 一個指令跑完；逐項結果在 `100_Todo/backlog.md`〈Mac 本機路線全面接進 skill（11-26）〉〈Mac 一個指令做片、饒舌對決、多人白模（11-26 晚）〉。要人聽看的：換字成品（對決迷你場第一版「分」被切短，Ming 分段照上游改成 50 字後重念，Arry 11-26 23:00 聽過新版可以）。整場 49 鏡原尺寸 11-27～28 已跑過，11-29 Arry 決定不再重跑。BreezyVoice（片 `fixed`、對決 `DJ_TTS=breezyvoice`）11-26 深夜已接上：短片跑通；對決 DJ 有兩句沒過上游的聽寫關卡，Mac 的 DJ 仍先用 Ming。
- 其他 Mac 開工時（11-24 Drive 重建資料庫的後續）：hook 由 startup-sync 第 8 步自動抓；skill 腳本的執行權限要先跑 `sync-lazypack-embeds.py --dry-run`，若出現只差 `chmod +x` 的 Item，照 `codex_symlink/memories/archive/2026-11-24-skills執行權限恢復清單.tsv` 第一欄逐檔 `chmod u+x`，不要直接同步（會把 LazyPack 的 `chmod` 行刪掉）。
- 11-23 mathruffian 上游：Arry 決定在 AGENTS.md 加第五類版本例外（舊載入格式的相容上限），3D 格（three.js）同日修好驗收問題後整合進 `code-animation-video` 0.4.7；版本檢查腳本日後可補 `npm pack` 規則與「相容上限」允許寫法（選做）；舊草稿 `100_Todo/drafts/threejs-frames/` Arry 11-29 同意後已移到垃圾桶（Git 歷史仍有）。
- 聲音路由後續：ElevenLabs `api-default`：11-29 Arry 決定等 Default 聲音 2026-12-31 停用後再決定怎麼處理，到時再提、Kie key 實測、GPU runner 實測（含繁轉簡確認）：`100_Todo/backlog.md`〈聲音路由後續〉。
- Colab：請 Arry 到 one.google.com〈福利〉確認有沒有 Colab；之後才做 Colab 測試短片與審核橋接假資料測試：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 10-31 上游提案三項（Colab 單首唱詞歌、Colab 一般短片叫 Ming、多帳號同跑）仍要等上游支援或花 Colab 單元（11-17 重查），以及其他選做：`100_Todo/backlog.md`〈上游比對提案（10-31）〉〈其他選做〉。
- RunPod 備案 11-22 上線（`local-ai-short-film` 0.17.0，驗收六輪後通過）；沒有實際租過機器，第一次真的用時要使用者自己註冊、儲值、建金鑰。舊草稿資料夾 11-22 已移到垃圾桶。
- 11-09 上游提案的 Colab 實跑驗證（等免費單元；剩下的已知限制 Arry 決定不再修）：`100_Todo/backlog.md`〈上游比對提案（11-09）〉。
- 11-12 清理保留的三類中繼資料，11-22 已逐項查過：Readmoo `runs` 與工作筆記 runtime 仍在使用，留著；Readmoo `archive_validation`（約 627 MB，4 本書 11-02～03 的舊驗證輸出）程式沒用到，11-22 Arry 同意後已移到垃圾桶。細節：`100_Todo/archive/cleanup/20261112-全專案清理/清理清單.md`〈暫時保留〉。
- 外部教材整合後續（選做）：其他長流程 skill 的第 0 步、沒實測的項目：`100_Todo/backlog.md`〈外部教材整合後續（11-17）〉。
- 每週復盤（vault 重整 → 協作週報）11-01 起都還沒跑；11-29 週日開工提醒，Arry 決定當天不跑，下次週日再提醒，建議一次跑完、涵蓋 11-01 起。

## Blockers

Colab 免費單元一直是 0（等 Arry 確認 Google One 福利）；Firebase 操作前仍先核對目標專案。

## Last verified

- 2026-11-30 13:58，Claude（Opus 5.5），device=Mac-mini；doc-to-md 1.10.0：82 項測試、真引擎實跑、正式指令四種情境、視窗截圖；整包對上游重疊 0；LazyPack 57 份 0 to change、Item 18 IDENTICAL=26、0 version pin；懶人包鏡像一致。
