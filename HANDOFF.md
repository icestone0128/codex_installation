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
- 短劇（`local-ai-short-film` 0.14.6）：11-12 第十一批：Arry 選「再改一版」，DJ 重念改成由 rap-battle 的一支工具照順序帶完重念、聽寫檢查、對齊與重插停頓；驗收的 6 個中級修一次後，複驗剩 3 個這輪的中級，照規則整批還原（版本不變），草稿在 `100_Todo/drafts/dj-align-refresh/v3/`，接下來怎麼走要 Arry 決定。第十批：重裝提示寫出重裝會更新或重新下載副本、重寫安裝狀態；`batch`／`hybrid` 鏡頭路徑不展開 `~`；測試檔補回第九批誤刪的類別宣告。DJ 重念小工具第二次複驗未過、再還原，草稿在 `100_Todo/drafts/dj-align-refresh/v2/`，接下來怎麼走要 Arry 決定。第九批：本機版缺 Colab CLI 或找不到副本時照原本的版本加 `--colab-cli` 重裝；不會開雲端的 `hybrid` 花費關卡與同意行說法一致；`HYBRID_CHUNK`／`HYBRID_CLOUD_SHARE` 讀不懂先停下。DJ 重念小工具（Arry 選做法 B）複驗未過、已還原成提案，草稿在 `100_Todo/drafts/dj-align-refresh/`。第八批：`install`／`status`／`record-runtime` 的重跑指令帶 `--home`（`install` 照原本的版本與 `--colab-cli`）；Windows 上的名稱與路徑照 C runtime 規則加雙引號；`hybrid` 說明照 `COLAB_REUSE`／`HYBRID_KEEP` 的實際行為寫，排除接力鏡後鏡頭太少就不查雲端，`HYBRID_MIN` 不是整數先停下。第七批：`hybrid` 開跑前先查同名機器，開著的那台不列進關機指令，中斷時也印出要關的機器；用 `--home` 執行 `colab` 時下一步指令帶 `--home`；`--name -x` 改成 `--name=-x` 交給上游。DJ 口白重念的提示試修未過、已還原成提案。第六批：用 `--name` 開的機器，`pull`／`batch-pull`／`start` 的提示也帶上 `--name`；會開機的指令只接受簡單的 session 名稱、`--name` 只能寫一次；`forget` 提示寫出實際的片資料夾與檔案；`hybrid` 列出每台的關機指令。第五批：雲端狀態檢查每份紀錄只讀一次，film 中途停下與 `batch-pull` 遇 `--stop-after` 的提示補完整，`--name` 開的機器印出的 `stop`／`forget`／`status` 帶上同一個 `--name`。第四批：film 與完整安裝在背景監看雲端，沒開跑、跑到一半死掉或機器不在時不再空等 2 小時；`batch --stop-after` 先查同一台還沒拿回的片，`batch-pull` 拿回正常跑完的整批後照 `--stop-after` 關機。11-11 第三批：上游 `start` 結束後再查一次雲端（完整安裝與只裝 H3 分開說明）、`batch` 監看雲端並由 `batch-pull` 先拿回拍好的鏡、film 中途死掉時 `pull` 拿回做好的部分。第二批：`colab start`／`full-setup`／`smoke`／`batch`／`film` 開跑前先查雲端，被中斷的安裝或 smoke 還在跑就等它跑完；完整安裝有 `FAILED` 時停下讓使用者決定（`--accept-setup-failures`）；`batch` 加中斷紀錄與 `colab batch-pull`。同日低風險後續：`colab pull` 扣掉已跑時間、要繼續等加 `--wait`，機器不在改認 Colab CLI 實際字樣，提示指令寫全名 `local_film_setup.py colab …`。11-11 `colab film` 改照雲端 `FILM_EXIT` 回報，上游中途放棄或下載失敗時腳本自己拿回 `out/`（`colab pull`），`film` 中斷會留紀錄並擋下次 `film` 與 `stop`，`colab forget` 清雲端舊檔，macOS 自動防睡眠；片資料夾有 `battle.json` 時走 `rap-battle`（Item 60）。11-06 加入換角色／換頭選用流程，只限 Windows＋NVIDIA 本機 runtime，約 390MB LoRA 下載前先問；11-09 補 Colab 開機前估算（只限已有 spec 時）、上游 11-02～11-08 的自審與拍攝條目、手寫 spec、`vc_swap.py` 換字（只限本機 runtime）、Gemini Omni 修壞鏡（只支援使用者自己操作 Flow，每次先問費用與上傳）、同帳號第二台 Colab（`hybrid --machines 2`，只限已有 spec）；`batch`、`hybrid` 開機前先擋路徑、素材、同 seed 與多人 `voice_refs`，H3 地區確認關卡不跟上游放寬。
- Firestore：`codex-4e80b` deny-all；本 repo `firebase use codex-4e80b`。`live-wordcloud-89273` 的網頁 apiKey 建議到 Google Cloud Console 確認已限制網域。
- 排程：上游追蹤週一／三／五 06:00、每週日工具更新（11-08 跑完 0 失敗；Supabase CLI 升到 3.0.0，Item 48 已改成 `--remote` 寫法）。chezmoi 與 Python bridge 正常；MCP 連線 11 個（門檻 12 個以內）。

## Next action

- 聲音路由後續（Kie key 實測、要用 API Default 聲音時先試聽選定、GPU runner 實測）：`100_Todo/backlog.md`〈聲音路由後續〉。
- Colab 測試短片與審核橋接假資料測試（只用每月免費單元）：`100_Todo/backlog.md`〈Colab 運算單元規則〉〈Colab 測試短片〉〈審核橋接假資料測試〉。
- 上游比對提案與低度項目（11-02 的兩項提案 11-06 已整合）：`100_Todo/backlog.md`〈上游比對提案（10-31）〉〈kie_suno.py 低度後續（11-06）〉〈其他選做〉。
- 11-09 上游提案：五項都已納入（`rap-battle` 11-11 第十三輪複驗剩 1 個正式版本來就有的中級，Arry 決定納入）。`colab start`／`smoke` 中斷問題、實跑驗證與低級後續：`100_Todo/backlog.md`〈上游比對提案（11-09）〉；11-11 後續修正試修一輪未過，Arry 選先做低風險那批，驗收 0 高 0 中後納入（`rap-battle` 0.1.1、`local-ai-short-film` 0.12.1）；第二批（中斷後的等待、`batch` 接回）驗收後納入（`local-ai-short-film` 0.13.0、`rap-battle` 0.1.2），複驗剩的中級（安裝失敗後的提示）改成提案後，第三批重做並通過複驗（0 高 0 中）；11-12 第四批把剩下的低級與 film／安裝空等也做完（複驗 0 高 0 中）；第五批做完第四批的低級，複驗剩 2 個 0.14.0 本來就有的中級（`pull`／`batch-pull`／`start` 提示沒帶 `--name`），Arry 決定納入、另修（第六批）；第六批做完，複驗剩 1 個舊版就有的中級（`hybrid` 的關機提示會讓人關掉上游略過的同名機器），Arry 決定納入、另修（第七批）；第七批做完，複驗剩 2 個中級都在 DJ 口白重念的提示（上游 `dj_pause.py` 每次都用 `dj_align_orig.json` 蓋回 `dj_align.json`，和 rap-battle 的清法互相牴觸），照規則把那段還原、改成提案（第八批）；第八批做完 7 個低級（DJ 口白重念要 Arry 選做法），複驗剩 1 個這輪的中級（已還原）與 1 個舊版就有的中級（本機版缺 Colab CLI 時提示用 `--tier colab` 重裝），Arry 決定納入、另修（第九批）；第九批做完，DJ 重念小工具複驗剩 3 個中級（2 個這輪造成），照規則把 DJ 部分還原、草稿留在 `100_Todo/drafts/dj-align-refresh/`，其餘納入（第十批接著修）；上游 `dj_pause.py` 的瑕疵 Arry 決定不回報；第十批做完：DJ 小工具第二次複驗剩 4 個中級（都是這輪新寫的，多半出在沒照順序做或同一句重念第二次），照規則再還原，其餘納入；Arry 選再改一版（第十一批）；第十一批的流程工具驗收 0 高 6 中 9 低、修一次，複驗 0 高 3 中 12 低（都是這輪新寫的：一次重念多句、只有部分沒過時重跑會重念通過的句子；第一次就加 `--allow-review` 會放行沒人聽過的口白；換聲音後修單句會把記下的停頓清成空的），照規則整批還原，草稿與複驗結果在 `100_Todo/drafts/dj-align-refresh/v3/`；DJ 重念接下來怎麼走要 Arry 決定（見 backlog）；提案與低級後續在 `100_Todo/backlog.md`〈上游比對提案（11-09）〉；舊草稿資料夾 16:1x Arry 確認後已移到垃圾桶（內容在 commit cfa6a84）。
- 每週復盤（vault 重整 → 協作週報）11-01、11-08 兩個週日都還沒跑；下次開工先問 Arry 要不要補。

## Blockers

Colab 測試等每月免費單元；Firebase 操作前仍先核對目標專案。

## Last verified

- 2026-11-12 13:1x，Claude Code（claude-opus-5-5），device=Arrys-MacBook-Air；第十一批整批還原（DJ 流程工具第三次複驗未過）：`local-ai-short-film` 0.14.6、`rap-battle` 0.1.2 回到第十批的內容，175 測試 OK、兩個 skill validate；skill 內嵌 53 identical／0 to change、knowledge 0 to change、0 version pin、稽核 findings=0、skill 預算沒有截斷；懶人包與 Arry 助手鏡像 `diff -qr` 一致。
