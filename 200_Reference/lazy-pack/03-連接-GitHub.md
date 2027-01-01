# 03-連接-GitHub

## 目標

確認 Codex、Claude、AntiGravity 都可透過共用 Git／GitHub CLI 處理 repo，並分別驗證各 Agent 原生 GitHub connector／plugin／MCP 與 GitHub Pages 能力。

## 前置條件

- 已有 GitHub 帳號：`{{GITHUB_USER}}`。
- 已安裝 Git。
- 已安裝 GitHub CLI `gh`。
- 三 Agent 中已安裝者要分別檢查 GitHub connector／plugin／MCP；沒有原生通道時改用共用 `git`／`gh` CLI，該 Agent 仍保留完整工作能力。

## Agent Execution Notes

- 通用路線：`git`、`gh`、repo 內腳本與同一套 branch／commit／push 授權邊界。
- Codex：可使用 GitHub plugin／connector，但仍要用 `git status`、`git remote -v` 與 `gh` 驗證 live state。
- Claude：可使用當前版本的 GitHub connector／MCP；缺少或權限不足時回退到 `git`／`gh`。
- AntiGravity：可使用當前版本的 GitHub connector／MCP；缺少或權限不足時回退到 `git`／`gh`。
- 任一 Agent 執行 commit、push、repo create、Pages 設定前，都遵守同一使用者授權與 secret 掃描契約。

## 安裝檢查

```bash
git --version
gh --version
gh auth status
git config --show-origin --get user.name
git config --show-origin --get user.email
```

若尚未登入：

```bash
gh auth login
```

剛裝好卻顯示找不到指令時，先做兩件事再判斷有沒有裝成功：

- **開一個新的終端機視窗**再跑上面的檢查。已經開著的終端機不會讀到新裝工具的路徑。
- **把 Agent 的 App 整個退出再開**（不是只開新對話）。App 啟動時就讀好路徑，只開新對話不一定會更新；命令列版的 Agent 則是關掉重開。

還是不行時，把下面這段連同完整錯誤訊息貼給你的 Agent，請它處理：

```text
我在安裝或檢查 <工具名> 時卡住了。
完整錯誤訊息：<原樣貼上，不要只貼最後一行>
我已經試過：<做過的步驟，例如開新終端機、重開 App>

請照這個順序做：
1. 先查實際環境（作業系統、殼、這個工具裝在哪、PATH 裡有沒有它），找到原因再動手，不要猜。
2. 只做最小的修復；和這件事無關的設定（包含 PATH 裡原有的項目）都保留。
3. 不要改用管理員權限執行，不要為了裝得過去而關掉任何安全設定。
4. 修完實際跑一次檢查指令給我看輸出，不要只說「應該可以了」。
```

## Git 身分

先看上一節最後兩行的結果：有印出值就代表已經設定好，不要覆寫；沒有輸出的那一項才需要補。在專案資料夾裡執行，只影響這個專案（資料夾還不是 repo 時，先做〈建立或連接 Repo〉的 `git init`）：

```bash
git config user.name "{{GITHUB_USER}}"
git config user.email "{{GITHUB_EMAIL}}"
```

想讓這台電腦所有專案共用同一個身分，才在 `git config` 後面加 `--global`。它會改到每一個沒有另外設定身分的 repo，公司與個人帳號混用時要特別小心。名稱與信箱由使用者自己決定，Agent 不代填。

建議使用 GitHub noreply email，避免暴露個人信箱。

中文檔名若顯示成 `\346\210\221` 這類跳脫碼，在當次指令加參數就能正常顯示，不必改全域設定：

```bash
git -c core.quotepath=false status --short
```

另外，commit 或 push 前固定做三項檢查（全域規則〈commit 與 push 的現行處理〉有完整版）：

```bash
gh repo view "{{GITHUB_USER}}/{{REPO_NAME}}" --json nameWithOwner,visibility -q '.nameWithOwner+" "+.visibility'   # 指名 repo，確認擁有者與公開／私人
git diff --cached --name-status                                                     # 只 add 指定檔案，不用 git add -A／git add .
git diff --cached --name-only -z | xargs -0 -I{} find {} -maxdepth 0 -type f -size +50M   # 有輸出就停，大檔不進 GitHub
```

## 清除 Git 歷史中不想公開的字樣（選用）

適用情境：repo 的舊 commit 或 commit 訊息裡留有不該公開的字樣，例如外部教材出處、內部專案代號。只改目前檔案不夠，任何人都能翻歷史看到。

先問使用者一個決定：

1. **要清除 Git 歷史嗎？**
   - 只改目前檔案，保留歷史（預設、最安全）：一般瀏覽 repo 看不到，但翻歷史仍查得到。
   - 改寫歷史並強制推送：所有 commit 的 SHA 都會改變；別人的 clone、fork 或已用完整 SHA 存下的連結可能仍留有舊內容，要徹底清除需另外聯絡 GitHub Support。

選擇改寫時，用 Item 16 內嵌的 `cross-device-sync/scripts/prepare-history-scrub.sh`。它只在暫存副本改寫並驗證，**不會推送**：

```bash
printf 'OldSourceName Kit\t外部教材\nOldSourceName\t外部教材\n' > "$HOME/scrub-rules.tsv"

bash "{{SYNC_ROOT}}/skills/cross-device-sync/scripts/prepare-history-scrub.sh" \
  --repo-url "https://github.com/{{GITHUB_USER}}/{{REPO_NAME}}.git" \
  --rules "$HOME/scrub-rules.tsv" \
  --workdir "$HOME/history-scrub-work"
```

第一行建立替換清單：清單放在 repo 以外，一行一條，依序是 perl regex、一個 Tab 字元、替換文字，較具體的規則放前面。

腳本會自動驗證：commit 數不變、commit 訊息與每個版本內容的殘留都是 0；若最新版本本來就沒有這些字樣，最新檔案樹必須和改寫前完全相同。只檢查目標分支，`refs/original` 裡的改寫前備份不算。二進位檔不會修改。

驗證通過後才做以下兩步。這兩步不可逆，由 repo 擁有者本人執行，Agent 不代為執行：

1. 用腳本印出的指令，從改寫後的副本強制推送。
2. 每個既有 clone 在沒有未提交修改的前提下，先 `git fetch origin`，再 `git reset --hard origin/main` 對齊。

推送前先確認沒有分支保護、fork 或 PR 會留住舊歷史：

```bash
gh api "repos/{{GITHUB_USER}}/{{REPO_NAME}}" --jq '{forks_count,visibility,default_branch}'
gh pr list -R "{{GITHUB_USER}}/{{REPO_NAME}}" --state all --limit 5
```

若本機 `git fetch` 出現 `cannot lock ref ... expected <舊 SHA>`，通常是遠端參考已經被另一個 fetch 更新；確認 `git rev-parse origin/main` 與 `git ls-remote origin refs/heads/main` 一致即可，不必重跑。

## 建立或連接 Repo

在專案資料夾內，先確認這個位置有沒有被別的 repo 包住：

```bash
pwd -P
git rev-parse --show-toplevel
```

- 兩行是同一個資料夾：這裡已經是 repo，不要再 `git init`，接著看 `git status` 與 `git remote -v`。
- 第二行是上層的資料夾：這裡在別的 repo 裡面，之後的 commit 會進到那個 repo。先停下來，把專案移到外面再繼續。
- 顯示 `not a git repository (or any of the parent directories)`：這裡和上層都沒有 repo，可以建立。
- 其他訊息（例如 `dubious ownership`，或 `.git` 資料夾明明存在卻讀不到）：先查清楚原因，不要重新 `git init`，也不要為了通過而把 `safe.directory` 設成 `*`。

確定可以建立時：

```bash
git init
git branch -M main
git rev-parse --show-toplevel   # 再核對一次，要和 pwd -P 相同
```

接著要安裝 Item 10 的 commit 前機密掃描時，專案必須是自己那個 repo 的最上層資料夾；放在別的 repo 裡面時，安裝指令會拒絕並說明原因。Item 10 的 `repo_preflight.py scope` 可以先做同一個檢查。

若要建立 GitHub repo：

```bash
gh repo create "{{GITHUB_USER}}/{{REPO_NAME}}" --private --source=. --remote=origin
```

若要公開並使用 GitHub Pages：

```bash
gh repo create "{{GITHUB_USER}}/{{REPO_NAME}}" --public --source=. --remote=origin
```

以上指令只建立 repo，不會上傳。還沒有任何提交時，先提交一次，只加入確認過的檔案：

```bash
git add -- README.md .gitignore   # 換成這次真的要提交的檔案
git diff --cached --name-status
git commit -m "Initial commit"
```

推送前先看實際會推到哪裡：

```bash
git remote get-url --push --all origin
gh repo view "{{GITHUB_USER}}/{{REPO_NAME}}" --json nameWithOwner,visibility -q '.nameWithOwner+" "+.visibility'
```

第一個指令只能有一行，而且就是這個 repo；多一行或對不上就先停。`git remote -v` 的 fetch 網址正確不代表推送網址也正確。網址裡若帶有密碼或 token，先換成不含憑證的網址，並把那組憑證作廢。

推送，然後確認真的到了：

```bash
git push -u origin main
git rev-parse HEAD
git ls-remote "$(git remote get-url --push origin)" refs/heads/main
```

後兩行開頭的提交 ID 要完全相同才算推送成功；不同就回頭查推送網址與分支，不要強制推送。裝了 Item 10 的話，推送前後改跑 `repo_preflight.py before-push` 與 `after-push`，一次做完以上檢查，並掃描還沒推送的 commit 與歷史裡的敏感檔名。全部通過時它會印出 `NEXT` 開頭的推送指令，照著執行即可；那行指令寫明專案資料夾，而且只推目前分支，不帶標籤與 submodule。

## GitHub Pages 注意

- 如果要用 GitHub Pages，repo 通常要 public，或帳號方案需支援 private Pages。
- Pages source 要明確決定。若遵守標準專案結構，靜態網站工作來源放 `200_Reference/docs/`，再同步發布到獨立 `gh-pages` 分支根目錄；不要在 main 根目錄保留 `docs/`。
- 建立 Pages 後要實際打開網址確認內容，不只看設定。
- 若網站入口在 `200_Reference/docs/index.html`，可將該資料夾內容同步到 `gh-pages` 分支，Pages source 設為 `gh-pages` / `/`。

## 驗證

```bash
git status --short --branch
git remote -v
gh repo view "{{GITHUB_USER}}/{{REPO_NAME}}"
```

若使用 Pages，再確認：

```bash
gh api "repos/{{GITHUB_USER}}/{{REPO_NAME}}/pages"
curl -I "https://{{GITHUB_USER}}.github.io/{{REPO_NAME}}/"
```

## 設定範例

曾在本機使用：

- GitHub user：`{{GITHUB_USER}}`
- GitHub Pages source：`gh-pages` branch `/`
- 本地網站工作來源：`200_Reference/docs/`

這只是實測值，下載者必須改成自己的 GitHub 帳號與 repo。

## 踩坑修正

- 本地專案若沒有 `git remote -v`，代表還沒有綁 GitHub repo；資料夾改名不會自動改 GitHub repo。
- 先確認 local repo、remote、branch，再決定要不要 rename GitHub repo。
- Google Drive 內的 repo 偶爾可能遇到檔案同步與 Git 操作衝突；重要專案可考慮放在一般本機工作資料夾，再用 Obsidian 記錄進度。
- 不要把 `.env`、金鑰或 token commit 進 repo。
