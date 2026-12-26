# 100_Todo

Arry 助手的工作暫存區。本檔是這個資料夾命名與歸檔規則的唯一主版本（2026-12-09 Arry 指示：命名和歸檔位置要一致，不要到處分散）。

| 資料夾 | 放什麼 | 命名 |
| :-- | :-- | :-- |
| `drafts/` | 還在進行中的草稿與工作素材 | `drafts/<YYYYMMDD>-<任務名>/` |
| `projects/` | 長期進行中的規劃 | `projects/<任務名>/`，不在最上層散放單檔 |
| `archive/` | 做完的成果、報告與紀錄 | `archive/<類別>/<YYYYMMDD>-<名稱>/`；固定週期的報告用 `archive/<類別>/<YYYYMMDD>[-<群組>]/` |
| `backlog.md` | 多主題待辦 | — |

- 日期一律寫 `YYYYMMDD`，放在名稱前面。
- 做完就從 `drafts/` 搬進 `archive/`，同時更新 HANDOFF、backlog、技能或紀錄裡指向舊路徑的地方。
- 排程或技能固定產生的報告直接寫進 `archive/`，不經過 `drafts/`。
- 不需要留的測試輸出（影片、音檔、截圖）在結果寫回技能後刪掉，只留報告。

目前的 `archive/` 類別：

| 類別 | 內容 | 進 Git |
| :-- | :-- | :-- |
| `上游深度核對/` | `upstream-refresh` 各群組深度核對與上游對照清點報告 | 否 |
| `技能自我檢查/` | 週六 `skill-selfcheck` 排程報告 | 否 |
| `音樂試做/` | 用 Suno 等工具試做的歌、歌詞與定稿說明 | 否 |

資安稽核原始報告、清理清單、評測原始輸出若再產生，分別放 `archive/security-audit/`、`archive/cleanup/`、`archive/技能評測/`（`.gitignore` 已排除）；用完、結論寫回主版本後就刪。
