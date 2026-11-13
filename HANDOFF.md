# 專案交接

## Current state

- Repo：main，GitHub Private，遠端只剩 main。10-31 改寫過歷史，87d4d6b 之後的 SHA 全部換新，舊 clone 要重新 clone 或 reset 對齊。Pages 未啟用，無 Firebase Hosting 或 Netlify。
- 資料層：每個主題一個主版本（`knowledge/agent-execution-strategy.md`〈主題主版本表〉），`check_context_budget.py` 只把關 HANDOFF 形狀與跨檔重複（11-01 拿掉所有檔案大小預算）；16 個專案三層去重已完成。Claude 自動記憶已關閉（`autoMemoryEnabled: false`），5 則已分流回共享層與 readmoo 專案。
- 三 Agent 契約：`core-rules.md` 定案三 Agent 終端機互調規格（`codex exec`、`claude -p`、`agy -p`）。本機已安裝 `antigravity-cli`（11-08 每週更新後為 1.5.3），實測指令通訊正常，納入每週更新排程。
- 資安（10-31）：全部 commit 與資料層複核完成，報告在 `100_Todo/archive/security-audit/`（不進 Git）；機密掃描器第十三輪（11-01）補三段點號密碼、10–19 字元亂碼 key、純字母 key，1 MB 分隔符長行 15 秒→0.7 秒；回歸 411／411，16 個 repo 實檔新舊比對 0 增 0 減，共用 hook。
- 全域 skills 103 個、Codex 可見 98 項；LazyPack 60 項，0 version pin。
- LazyPack 去識別化（11-12，commit 3ff409c）：`Arry` 從 167 處降到 33 處，只剩 Item 09 的範例名稱「Arry 助手」；skill 主版本改成中性說法，視覺筆記的個人風格（簽名、作品集）移到私有的 `knowledge/visual-note-style-profile.yaml`，skill 會優先讀它。
- 聲音路由（11-01 定案）：三條路線與引擎順序只寫在 `knowledge/聲音生成路由.md`。`voice-reply` 0.4.4：性別必填、克隆輸出不印私人 voice ID、機密克隆只跑標記本機的 runner、走到 ElevenLabs 先 exit 3 問 Arry；短劇與 `narrate_lines.py` 同樣在 exit 3 停下。三輪獨立驗收的高、中、低項目都已修完。
- 本機引擎開關：`~/.codex/voice-reply/engines.json` 關閉 Ming、BreezyVoice、VoxCPM2，這台旁白從 Breeze Blue 起跑；ElevenLabs 女 Anna Su、男 Juin 都是聲音庫聲音，免費方案 API 叫不到（402），網頁可用（11-01 Claude in Chrome 實測，扣免費額度）。
- 唱詞歌（`media-asset-kit` 0.4.2）：先要有付費 Suno（免費方案等於沒有，11-01 定案）；有 Kie.ai key 走 `kie_suno.py`（11-06 起可 `replace` 局部重唱，點數照 `kie.ai/suno-api` 報），沒有 key 才代操作網頁；沒有付費 Suno 依營利選 YuE2／ACE-Step。尚無 Kie key。YuE2 在 Windows 標準 runtime 要另外下載約 3.96 GB，先問（11-11）。
- 短劇（`local-ai-short-film` 0.14.9、`rap-battle` 0.2.2）：11-13 第十七批納入 DJ 重念工具第九版：`rap-battle` 的 `scripts/dj_redo.py` 照順序帶完重念、聽寫檢查、重新對齊與重插停頓，中途停下可接著做、`--abandon` 放棄、`--rebuild` 修舊流程的片與換聲音後重插；Colab 守門的 DJ 提示改指向它，並擋下 `dj_redo` 沒做完、缺參考音卻已有口白、DJ 設定檔壞掉時的 film。驗收 0 高 0 中 4 低、修一次，複驗 0 高 0 中 1 低；同日第三、四輪補上別台電腦的說明（兩趟都整個取代、不合併，回程也帶回在那台改過的 `battle.json`），第四輪複驗 0 高 0 中 2 低（剩的低級在 backlog）；草稿與驗收結果在 `100_Todo/drafts/dj-align-refresh/v9/`。11-11～12 第二到第十批補齊 Colab 中斷後的等待、`batch` 接回、`hybrid` 關機提示、`--name` 與重裝提示（各批見 `100_Todo/backlog.md`〈上游比對提案（11-09）〉與駕駛艙）。11-06 換角色／換頭只限 Windows＋NVIDIA 本機 runtime（約 390MB LoRA 下載前先問）；11-09 Colab 開機前估算、手寫 spec、`vc_swap.py` 換字、Gemini Omni 修壞鏡（使用者自己操作 Flow，每次先問費用與上傳）、同帳號第二台 Colab（`hybrid --machines 2`）；`batch`、`hybrid` 開機前先擋路徑、素材、同 seed 與多人 `voice_refs`，H3 地區確認關卡不跟上游放寬。片資料夾有 `battle.json` 時走 `rap-battle`（Item 60）。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新（11-08 跑完 0 失敗；Supabase CLI 升到 3.0.0，Item 48 已改成 `--remote` 寫法）。chezmoi 與 Python bridge 正常；MCP 設定 12 個（含需要登入、沒在用的 claude.ai Microsoft 365；門檻 12 個以內）。

## Next action

- 聲音路由後續（Kie key 實測、要用 API Default 聲音時先試聽選定、GPU runner 實測）：`100_Todo/backlog.md`〈聲音路由後續〉。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與低度項目（11-02 的兩項提案 11-06 已整合）：`100_Todo/backlog.md`〈上游比對提案（10-31）〉〈kie_suno.py 低度後續（11-06）〉〈其他選做〉。
- 11-09 上游提案：五項與 Colab 後續都已納入，DJ 重念 11-13 第十七批完成（`rap-battle` 0.2.2、`local-ai-short-film` 0.14.9）；11-13 09:44 Arry 決定修到這版為止，剩下 2 個低級列為選做；實跑驗證與剩下的低級：`100_Todo/backlog.md`〈上游比對提案（11-09）〉。
- 每週復盤（vault 重整 → 協作週報）11-01、11-08 兩個週日都還沒跑；11-13 開工時建議 11-15 週日一次跑完、涵蓋 11-01 起，Arry 還沒回覆。

## Blockers

Colab 測試等每月免費單元；Firebase 操作前仍先核對目標專案。

## Last verified

- 2026-11-13 09:4x，Claude Code（claude-opus-5-5），device=Arrys-MacBook-Air；第十七批第四輪：`rap-battle` 0.2.2 測試 87 個、`local-ai-short-film` 0.14.9 測試 184 個（Python 3.15 與 3.9）OK，兩個 skill validate、相容性稽核 0；LazyPack 53 identical／0 to change、0 version pin，Item 50 IDENTICAL=12、Item 60 IDENTICAL=4；第四輪複驗 0 高 0 中 2 低。備份 `codex_symlink/backups/colab-followups-b17.bak.20261113-065635/`（各輪 `round*-before/`）。全程沒有實跑 Colab 或上游腳本。
