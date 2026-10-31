# codex_installation 待辦清單

多主題待辦、提案與長程序步驟的主版本。`HANDOFF.md` 的 Next action 只留一行指向這裡的對應段落；完成的項目直接刪除（git 保留歷史），不要打勾留著。

## 上游比對提案（10-31）

**上游 10-31 比對後的提案（`local-ai-short-film` 已升到 0.9.0；唱詞歌已整合到 `media-asset-kit` 0.2.0；以下只提案、未動手）**：

- [ ] Colab 上單首唱詞歌：上游只在饒舌對決資料夾提供 Colab 生歌（`colab_h3.py film <資料夾> yue`），`local_film_setup.py` 擋下那種資料夾；要讓 Mac 用 YuE2，得等上游支援或在 `local_film_setup.py colab` 加子指令（要再過花費與驗收）。
- [ ] Colab 上一般短片呼叫 Ming：上游 `colab_h3.py` 只有饒舌對決會叫 Ming，所以目前 Colab 上念錯的句子直接走 BreezyVoice。可以等上游支援，或在 `local_film_setup.py colab` 加一個呼叫 `make_ming` 的子指令（要再過花費與驗收）。
- [ ] 饒舌對決技能＋`template_battle`（新 skill，要 Suno 或 YuE2＋Ming，上游預設會用付費的 Image 2.5 畫圖）。
- [ ] 多個 Colab 帳號同時跑 H3（`HYBRID_COLAB_HOMES`）：要登入第二個帳號、花費成倍；目前由 `local_film_setup.py` 擋下。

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

## Engineering Methods 上游追蹤

**Engineering Methods 上游追蹤（2026-10-31 排程，基線已升到 `a496f551`）；沒有新 skill、刪除或改名需要 Arry 決定，剩下全新 Agent 提的低度建議，遇到再修**：

- [ ] `setup-engineering-methods/references/issue-tracker-github.md`：舊版 `gh` 的 fallback 只寫 endpoint 名稱，可補完整 `repos/<owner>/<repo>/issues/<n>/…` 路徑與 `blockedBy` 的 jq 篩選寫法。
- [ ] `setup-engineering-methods/SKILL.md`：步驟 4 的清單補上 remote 設定與 `git mv` 改名兩項，並寫明「repo 連不到就停」在步驟 5 寫入之前。
- [ ] 同檔「suite 只找 `GLOSSARY.md`」與其他 skill 仍接受舊 `CONTEXT.md` 的說法不一致，擇一統一。
- [ ] GitLab tracker 的 `--linked-issues`／`--link-type` 與 `glab mr list -O json` 依上游、未實跑（本機沒有 glab）。

## 外部教材上游追蹤

**外部教材週三上游追蹤（2026-10-31，基線已推進）；已整合資安清單 key 撤銷與到期日、部署選型小節、skill 相對路徑。以下兩項驗收兩次仍有中等問題，已還原、改成提案**：

- [ ] `agent-weekly-review` 加「Claude Code 原生自動記憶漏在共享層外」檢查：開場只讀 `MEMORY.md` 前 200 行或 25KB；要同時改驗收條件（四件→五件）、輸出格式加欄位、合併目的地指到 `memories/extensions/ad_hoc/notes/`＋`INDEX.md`。本機目前有 2 個專案的 `~/.claude/projects/*/memory/` 有檔案，`autoMemoryDirectory`／`autoMemoryEnabled` 都沒設；要不要設定或併回共享記憶由 Arry 決定（記憶路由變更）。
- [ ] `prompt-defense-baseline.md` §4.2 補「不要把殼程式整類寫進 Codex `forbidden`」：檢查方式要改成直接掃規則檔第一個詞是殼（含 `zsh`、`sh`、`.exe` 與絕對路徑、帶 `-lc`／`-Command`／`/c` 旗標）的規則，`codex execpolicy check` 單測會漏判；並說明 `arry-dangerous-rules` 區塊要改 `agent-guardrails.json` 再重套。本機 `default.rules` 目前沒有這類規則。

## 機密掃描器低度項目

**機密掃描器停在第十一輪（2026-10-30，Arry 同意收手）；剩下的低度項目，遇到再修**：

- [ ] 漏擋：三段點號組成的值（`"Abc.Def.Ghi9"`）、只有字母的長 key（約 0.15%）、名稱是 `password`（非 passphrase）且值是不含數字的多字句、`ADMIN_PASSWORD_TYPE` 這類名稱配全字母值、含冒號或點號的 key（`tenant:prod:…`）、`locales/` 裡含點號的兩段式 key。
- [ ] 誤擋：gitea 測試資料的公開 WebAuthn credential ID、django `INTERNAL_RESET_SESSION_TOKEN = "_password_reset_token"`、分頁游標 base64、`"test@example.com"` 名稱與值成對、Django `IDENTIFIED BY "%(password)s"` 佔位字與 MySQL 說明註解。<!-- secret-scan: allow（這行是誤擋範例清單） -->
- [ ] 16 位 hex 的放行不分名稱（`set -x API_TOKEN 4aee18f83afdeb23` 會過）；1 MB 的超長單行約 15 秒（線性，不會卡死）。

## 其他選做

其餘沒有立即待辦。`local-ai-short-film` 的遠景小臉精修（上游 `tools/face_refine.py`）Arry 決定這台不下載模型，等真的要用時再評估（2026-10-25）。Eleven Music 要付費方案才能用 API；Arry 若升級，再試做 10 秒純音樂。MiniMax 金鑰 Arry 決定等真的要用雲端 H3 時再註冊（2026-10-10）；屆時照 `media-asset-kit` 的步驟：開放平台選隨用隨付、儲值、建立金鑰 → `minimax_h3.py save-key --from-clipboard` → `key-check`，再用一個 4 秒 768P 鏡頭（約 US$0.32）實測首幀與參考兩種模式。其餘選做：用全新 Agent 第三次照教師節範例重做整支 MV，驗證 2026-10-10 修正後的完整流程（素材與兩次成品在全域 skill 的 `code-animation-video/references/local-examples/teachers-day-mv/`，不進 git、不進 LazyPack）。拿到 Windows 11＋NVIDIA（16GB VRAM、32GB RAM、C 槽 250GB 以上）的電腦時，照 Item 50 在那台跑 `install` → 上游 `AGENT_SETUP.md` → `record-runtime` → `groq-pick --enable` → 示範片，並確認 `asr_engine.json` 是 `groq`、本人聲音換進台詞的做法可行（兩者都只在仿真環境驗證過）。

## 資料層重整後續（2026-10-31 雲端 session 改完 master，要回 Mac 做）

雲端 session 已改好 Drive 上的 master 與 repo；下列步驟需要 Mac 上的腳本或本機設定，收工前完成。做法與判準見 `shutdown-sync` 第 4、5 步。

- [ ] **最先做**：Drive 上 `cross-device-sync/references/agent-execution-compatibility.md` 缺檔（舊檔在 Drive 垃圾桶，備份在 `codex_symlink/backups/cross-device-sync-agent-execution-compatibility.md.bak.20261031-131012`）；`cross-device-sync/SKILL.md`、`project-init-sync/SKILL.md` 仍是舊版。新版在 LazyPack 16、10 的內嵌，先還原到 master，再跑 `sync-lazypack-embeds.py --dry-run` 確認 0 to change。
- [ ] 其他專案的 `AGENTS.md`、`HANDOFF.md` 依新架構去重（Arry 10-31 要求，在 Mac 上做）：全域規則改一行指標、目前狀態只留 HANDOFF、多主題待辦移 `100_Todo/backlog.md`；每份先 B 級備份，改完用 `check_context_budget.py --project-root <專案>` 驗證。Arry 的優先順序：**去重複是目的，精簡到多少不是目標**，字數沒降到預期也沒關係，不為了數字刪內容。

- [ ] 跑 `python3 "$SYNC_ROOT/workflows/lazypack-knowledge-embeds.py" --setup-repo .`：`core-rules.md`、`agent-execution-strategy.md`、`context-management-strategy.md`、`prompt-defense-baseline.md` 都改過結構，去識別化規則可能對不上而拒絕寫入；照腳本提示更新它的規則，不手改內嵌。新檔 `context-management-evidence.md`、`個人資產索引.md` 是否要進公開版由 Arry 決定（後者含個人資訊，不可公開）。
- [ ] 跑 `arry-assistant/scripts/sync_obsidian_mirror.py --obsidian-mirror "<vault>/專案庫/codex_installation/Arry 助手"`，同步改過的 knowledge、新檔與 `memories/MEMORY.md`。
- [ ] 把 repo LazyPack（09、10、16）鏡像到 Obsidian `懶人包/` 並 `diff -qr`；更新 Obsidian `全域 Skills 同步.md`（`arry-assistant` 0.3.0 拆出 `references/`、`startup-sync` 必讀清單、`shutdown-sync` 新增 `check_context_budget.py`、`cross-device-sync` 新增 `references/agent-guardrails.md`、`project-init-sync` 不再複製策略檔）。
- [ ] 駕駛艙 `專案工作流程.md` 去重（約 90KB，雲端不整份重寫）：〈目前狀態〉〈下一步〉改成一行指向 `HANDOFF.md` 與本檔；〈初始化狀態〉的完成清單收成一行；〈Arry 助手整合〉改成一行指向 `core-rules.md`〈Arry 助手 AI 分身〉。先 B 級備份。
- [ ] 在 Mac 跑 `check_context_budget.py --project-root . --vault "$OBSIDIAN_VAULT"`，用 `audit.py` 照 10-31 的範圍重測開工 context，再開全新對話驗收開工能接續工作。
- [ ] 其他專案的 `AGENTS.md` 也有全域規則副本（舊版 `project-init-sync` 寫入的），逐一改成指標；vault 舊版開工規範提到的 `customer_only_transcripts/`、`english_learning_materials/` 鏡像規則，要確認是否已寫在該專案自己的 `AGENTS.md`。
- [ ] Arry 決定：`prompt-defense` 的「不要把殼程式整類寫進 Codex `forbidden`」段落。舊 HANDOFF 記為「已還原、改成提案」，但 master 在 10-31 11:28 仍含這段；已原樣搬到 `cross-device-sync/references/agent-guardrails.md`，要保留或移除請決定。
- [ ] `README.md` 仍寫「Repo 類型：公開」，實際自 2026-10-03 起為 Private。
