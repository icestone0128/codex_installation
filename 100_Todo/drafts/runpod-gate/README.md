# RunPod 備案草稿（2026-11-22，已上線，本資料夾可刪）

> 同日 Arry 指示接著修，下面的待修項目都已處理，第六輪全新 Agent 驗收通過，已整合成 `local-ai-short-film` 0.17.0。本資料夾只剩歷史參考，確認後可移到垃圾桶。

Arry 11-22 核准 11-16 提案第 1 項（RunPod 當 Colab 開不到 G4 時的備案）。本資料夾是 `local-ai-short-film` 做到一半的版本；全新 Agent 驗收兩輪，第二輪仍有 1 個高級問題，依規則已把 skill 還原成 0.16.2，這裡保留草稿，下一輪從這裡接著修。

## 檔案

| 檔案 | 要放回的位置（`{{SYNC_ROOT}}/skills/local-ai-short-film/` 底下） |
| :-- | :-- |
| `local_film_setup.py` | `scripts/`：新增 `runpod`、`runpod-ack` 子指令（授權地區確認、`--yes`、batch 要寫明 `--stop-after`／`--keep-running`、只用 `~/.codex/secrets/runpod_api_key`、`--disk` 下限、10 鏡上限、上次沒正常結束就擋） |
| `test_timing_and_guard.py` | `tests/`：12 個 RunPod 測試，196 個全過 |
| `colab-cloud.md` | `references/`：新節〈Colab 開不到 G4 時：RunPod〉 |
| `SKILL.md` | 版本 0.17.0、一句指標、一條停止條件、Codex／Claude adapter |

注意：這些是 11-22 當下的整份檔案。放回前先和主版本 diff，主版本之後若有別的改動要合併，不能整份蓋掉。

## 第二輪驗收還沒解決的

- **高**：「上次沒跑完就擋」只在上游狀態檔 `~/.shanshiba_runpod.json` 存在時才生效。上游先送出租機請求（開始計費），最多等 10 分鐘拿到 SSH 位址後才寫狀態檔；這段時間失敗、被中斷或逾時，機器開著但沒有紀錄，`runpod status`／`stop` 都看不到。修法：`runpod_last.code` 不是 0（含 None）就一律擋，要使用者到 RunPod 網頁 Pods 頁確認後，用明確的清除指令（例如 `runpod-ack --clear-unfinished`）才放行；`runpod stop` 成功時也清掉；補「code=1 且沒有狀態檔應該擋」的測試。
- **中**：上游查舊機器時遇到暫時的 API 錯誤（429、5xx）會直接刪狀態檔、另租新機。修法：執行前後各讀一次狀態檔裡的 pod id，不同就印出舊 id，請使用者到網頁手動 Terminate。
- **中**：`colab-cloud.md` 說「沒正常結束就擋」沒附條件，和程式不符；失敗後的提醒要一律加「到 RunPod 網頁 Pods 頁確認」。
- 低：`--disk` 加上限（例如 500）；`runpod-ack` 設 `allow_abbrev=False`；沿用已開機器時估價可能用錯顯卡；共用步驟與 AntiGravity adapter 補背景執行與網路／`~/.ssh` 權限；wrapper 被 SIGKILL 時上游子程序還在跑；三個本機版副本有沒有 `cloud/runpod_h3.py` 還沒查證；上游 SSH 用 `StrictHostKeyChecking=no`、金鑰沒有密碼，文件沒提。
