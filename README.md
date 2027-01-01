# codex_installation

本專案為 Codex、Claude 與 AntiGravity 共用工作底座的安裝、設定與可攜化資料夾，包含全域規則、Lazy Pack、全域 Skill 同步、Obsidian 鏡像與新專案初始化工作模式。

## 目錄

- `AGENTS.md`：本專案固定規則、同步邊界與安全規範。
- `000_Agent/`：只保留 Arry 助手全域資料層指向說明；不存放真實個人記憶、skills 或私有知識。
- `100_Todo/`：進行中草稿、工作計畫與封存。
- `200_Reference/`：參考資料、模板、腳本、Lazy Pack 與過去成果。
- `200_Reference/lazy-pack/`：Codex 懶人包存放目錄，包含全域 skill 的可攜式安裝內容。
- `200_Reference/scripts/`：專案腳本與同步健康檢查。
- `200_Reference/templates/`：安全設定範本、SOP 與可重用模板。
- `200_Reference/past-work/`：過往本地入口與歷史參考成果；目前不部署。

標準本地資料層：

- `100_Todo/drafts/`、`100_Todo/projects/`、`100_Todo/archive/`：進行中的草稿、長期規劃與做完的封存；命名與歸檔規則見 `100_Todo/README.md`。外部工具整合計畫放在 `100_Todo/projects/tool-integration/`。
- `200_Reference/writing-samples/`：寫作與語氣參考。
- `200_Reference/templates/`：模板與安全範本；環境變數範本為 `200_Reference/templates/env.example`。
- `200_Reference/past-work/`：歷史參考成果。
- `200_Reference/scripts/`：只放可版本化腳本與 `requirements.txt`；腳本執行期快取放 `200_Reference/scripts/runtime/` 並排除 Git。
- Python 虛擬環境**不在專案資料結構內**；一律建在本機 `~/.local/share/agent-tools/project-runtimes/<專案名>/.venv`，用共用腳本 `cross-device-sync/scripts/project-venv.sh ensure --project-root .` 建立。repo 內只留 `200_Reference/scripts/requirements.txt`。

本 repo 不使用專案根目錄 `src/`、`tests/`、`assets/`、`working/`、`output/` 作為固定結構；需要程式碼、素材、工作檔或成品時，依用途放入 `100_Todo/` 或 `200_Reference/` 下的標準資料夾。

## 專案設定

- GitHub repo：`https://github.com/icestone0128/codex_installation`
- Repo 類型：Public（2026-12-13 起；2026-10-03～12-13 為 Private）
- 授權：保留所有權利，可瀏覽與下載供個人安裝使用；第三方開源元件依各自的授權。全文見 [`LICENSE.md`](LICENSE.md)。
- GitHub Pages：未啟用
- Firebase：使用既有 project `codex-4e80b`
  - 本 repo 目前只有 Firestore rules，沒有 Firebase Hosting 設定。
- 部署狀態：目前不部署；`200_Reference/past-work/docs/index.html` 只保留為本地過往入口檔。

## Obsidian 駕駛艙

專案進度與工作流程放在：

`{{OBSIDIAN_PROJECTS}}/{{SETUP_PROJECT_NAME}}/專案工作流程.md`

Obsidian 同步與鏡像對應：請參照 `AGENTS.md` 中的專屬同步規則。

## Arry 助手記憶

唯一主版本是 `{{SYNC_ROOT}}/memories`，Codex、Claude 與 AntiGravity 透過共用規則及 skills
執行四層記憶。Codex 的 `~/.codex/memories` 保持為共享 symlink；原生 memories 功能維持
停用，避免 Codex 因拒絕 symlink root 而另建或要求第二份本機記憶。
