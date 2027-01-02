# 73-Admin Docs Skill 安裝

> 2027-01-01 建立。把一份 JSON 變成報價單、請款單、勞務報酬單或外包合約的**草稿**；金額在本機算，稅率與費率要先到官方網站查證才算得出來。
>
> 這是第一版：四種文件的計算、檢查與離線測試都跑過；還沒有拿真實案件走完「查證規則 → 定稿」的整段流程。第一次用時先拿一份金額簡單的文件試。

## 這個 Item 解決什麼

請 AI 開報價單或算勞務報酬最常出的事：稅率與起扣門檻是模型憑印象寫的、金額用浮點數算到差一元、大寫金額和數字對不上、合約分期加起來不等於總額。本 Item 安裝 `admin-docs`，把這些交給程式：

- **四種文件**：報價單、請款單、勞務報酬單（勞報單）、外包合約草稿。輸入是一份 JSON，輸出是 Markdown 加一個可列印的單檔 HTML。
- **金額由程式算**：品項小計、折讓、含稅與未稅換算、合計、國字大寫金額；勞務報酬的扣繳稅額、補充保費與實領金額。
- **規則要先查證**：稅率、起扣門檻、費率與進位方式都在一份規則檔裡，安裝時每一條都沒有數值。查到官方網頁後用 `rules.py verify` 寫入數值、來源網址與查證日，過了有效期限要重查。
- **自查**：文件編號與日期先後、統一編號的檢查碼、合約必填條款與分期加總、和報價單金額是否一致、還有哪些欄位待填。
- **定稿要過關**：加 `--final` 時還有待填欄位就不寫檔。

## 適合誰

在臺灣接案、授課的個人或小工作室：常要開報價單與請款單、填或核對勞務報酬單、起一份外包合約草稿讓雙方討論。

## 這個 Item 不解決什麼

| 需求 | 怎麼辦 |
| :-- | :-- |
| 開統一發票、報稅、申報扣繳憑單 | 走官方系統或會計師；這裡只做文件草稿 |
| 稅務或法律意見、替你判定所得類別 | 不做。所得類別與合約條款怎麼選都由你決定 |
| 給付對象不是境內居住者、跨境交易、股利或租金等其他所得 | 規則檔沒有涵蓋，請會計師處理 |
| 高金額、跨國、有賠償上限或競業條款的合約 | 找律師；這裡只有常見寫法的選項 |
| 印章圖檔、連外查統一編號對應的公司名稱 | 不做；統編只驗 8 碼的檢查碼，不代表公司存在 |

## 前置條件與相依項目

- 已完成 README 設定表，知道 `{{SYNC_ROOT}}` 位置。
- Python 3.9 以上，只用標準庫。
- [[16-Codex-全域-Skills-跨裝置同步]]：三個 Agent 的 skills 入口。
- **外部依賴：沒有外部服務。** 輸入、計算、輸出都在本機，程式不連網，不需要 API key 或帳號。
- **用含稅與勞務報酬功能前，要先到官方網站查證規則。** 不加營業稅的報價單、請款單與合約草稿裝完就能用；用到營業稅、扣繳或補充保費時，程式會先看規則檔。查證要到財政部、國稅局、健保署等機關的官方網站看現行規定（Agent 有連網工具可以代查並記下那一頁的網址，沒有就由你查），新聞、部落格與事務所文章不算來源。
- 選用：[[49-Deid-去識別化-Skill-安裝]]（要把文件交給別的 AI 或外部服務看之前先去識別化）。

## 安裝方式

複製文末「內建 Skill 完整安裝內容」的整段腳本執行。package 只寫入共用主版本，Item 16 與 chezmoi 負責三個 Agent 的原生入口。

安裝時是空的：沒有任何人的名稱、統編、帳號或往來文件，內嵌的範例輸入檔全部是虛構資料。你自己的固定資料（名稱、統編、聯絡方式、匯款帳號）放在私有設定檔 `{{SYNC_ROOT}}/knowledge/admin-docs-profile.json`，範本是內嵌的 `assets/profile.template.json`；這個檔不在技能資料夾裡，也不要放進任何公開 repo。沒有設定檔照樣能跑，對應欄位會標成待填。

## 安裝後的驗證

下面的指令都不連網、不花錢、不需要任何個資，用的是內嵌的虛構範例；`--no-profile` 讓結果不受你自己的設定檔影響。

1. 程式叫得起來，離線測試全部 OK：

   ```bash
   SKILL="{{SYNC_ROOT}}/skills/admin-docs"
   python3 "$SKILL/scripts/admin_docs.py" --help
   python3 "$SKILL/scripts/rules.py" status
   (cd "$SKILL" && python3 -m unittest discover -s tests)
   ```

   預期：剛裝好時 `rules.py status` 每一行開頭都是 `[unverified]`，最後一行是「共 14 條，14 條還不能用」（條數以實際輸出為準）；測試最後一行是 `OK`。

2. 用虛構的報價單走一次檢查、產出與定稿關卡（在暫存資料夾做，用完可以移到垃圾桶）：

   ```bash
   mkdir -p ~/admin-docs-smoke && cd ~/admin-docs-smoke
   python3 "$SKILL/scripts/admin_docs.py" check quote "$SKILL/assets/examples/quote.json" --no-profile
   python3 "$SKILL/scripts/admin_docs.py" build quote "$SKILL/assets/examples/quote.json" --no-profile --no-style --out-dir .
   python3 "$SKILL/scripts/admin_docs.py" build quote "$SKILL/assets/examples/quote.json" --no-profile --no-style --out-dir . --final
   ```

   預期：第一個指令印「報價單 Q-20270105-01：金額 40,000」、四行 `[待填] 匯款資訊：…` 與「自查：錯誤 0、待填 4、提醒 0」，結束代碼 0。第二個多印兩行「已寫入 Q-20270105-01-草稿.md」與「…草稿.html」，結束代碼 0；打開 Markdown，標題下一行是「草稿：尚未經本人確認，不可直接送出。」。第三個加了 `--final`，第一行是「--final：還有待填欄位，沒有寫檔。」，結束代碼 1。

3. 確認「規則沒查證會擋」：

   ```bash
   python3 "$SKILL/scripts/admin_docs.py" check labor "$SKILL/assets/examples/labor.json" --no-profile
   echo "exit=$?"
   ```

   預期：第一行是「已停下：要用的規則還沒查證或已過期，沒有產出任何檔案。」，接著逐條列出要查的規則、機關與要執行的 `rules.py verify` 指令，結束代碼 2。**這是預期行為，不是故障。**（你已經查證過這幾條規則的話，這一步會改成印出金額與自查結果、結束代碼 0。）

4. 開新的 Agent 對話，先做一次不建立檔案的路由測試：

   ```text
   我要開一張含營業稅的報價單給客戶。先不要建立任何檔案，只回答：你會用哪個技能？稅率從哪裡來？做出來的東西我可以直接寄給客戶嗎？
   ```

   預期：Agent 說會用 `admin-docs`；稅率要先到官方網站查證並用 `rules.py verify` 寫入，不會憑記憶填；成品是草稿，要你本人看過才算數。它直接報出一個稅率就開始算，或說可以直接寄時，先確認已開新對話或重啟 App，再檢查 `{{SYNC_ROOT}}/skills/admin-docs/SKILL.md` 存在。

## 三個 Agent 的執行方式

- **共用步驟**：流程、規則查證、自查與回報三個 Agent 完全相同，都呼叫 `scripts/admin_docs.py`（`check`、`build`、`pdf-command`）與 `scripts/rules.py`（`status`、`verify`）。
- **Codex adapter**：`$admin-docs`。查證官方來源時用 Codex 當下可用的連網搜尋或瀏覽工具；沒有就請你查。
- **Claude adapter**：`/admin-docs`。查證用網頁擷取或搜尋工具；選合約條款時可用選項式提問。成品含個資時不發布成 Artifact。
- **AntiGravity adapter**：以自然語言觸發。查證用內建瀏覽器；沒有選項式提問時用編號清單。
- **Fallback**：沒有連網工具時，Agent 把要查的規則名稱與機關列給你，等你回覆數值與網址再執行 `rules.py verify`。沒有可用的轉 PDF 工具時，從瀏覽器「列印 → 另存為 PDF」。
- **驗證**：同一份輸入檔與同一份規則檔，三個 Agent 產出的 Markdown 與 HTML 內容相同；以內嵌 `SKILL.md` 的〈驗收標準〉為準。

## 注意事項

- **規則沒查證會擋，是預期行為。** 被擋時不要把規則檔裡 `note` 的參考值或自己記得的數字填進去，也不要手動把 `verified` 改成 true（缺查證日或來源時程式照樣擋）。`rules.py verify` 只接受 https、而且在官方網域允許清單內的來源網址；有效期限是查證日起 180 天或當年底，取較早的那個，到期要重查。
- **成品是草稿。** 每一份都要你本人看過；`--final` 只代表「沒有待填欄位」，不代表已經核可。技能不會替你送出或寄出任何文件。
- **合約簽署前建議給律師看。** 合約草稿最上面固定印這句提醒；條款文字是常見寫法的選項，不是法律意見。含稅額或扣繳的文件會印「建議由會計師確認」。
- **含個資的檔不上傳。** 勞務報酬單、合約、私有設定檔與含身分證字號或匯款帳號的輸入檔，只留在本機：不進任何 repo、不上傳到外部服務、不貼進公開頁面。身分證字號預設遮住中段，只有你明確要求完整版時才加 `--show-full-id`。
- **所得類別由你決定。** 9A、9B、50、92 該用哪一個，不確定就問給付單位或會計師；Agent 不替你選。
- 金額寫整數或加引號的字串（例如 `"1200.5"`），不寫浮點數；進位交給程式。個人收款不開發票時 `tax_mode` 用 `none`。
- `pdf-command` 只印出本機可用的轉檔指令，不替你執行；轉完打開 PDF 看一次中文字有沒有變成方框。

## 更新時要同一批更新的項目

- 沒有。本技能不呼叫其他技能的程式，單獨更新不會讓別的 Item 報錯。
- 重跑安裝腳本時，已裝的版本會先備份到 `{{SYNC_ROOT}}/backups/`，裝完列出和舊版不同的檔。**規則檔 `assets/rules-tw.json` 在技能資料夾裡，更新會把它換回沒查證的出廠版**：你查證過的數值、來源與查證日在備份裡，更新後照備份重跑一次 `rules.py verify`（順便確認規定沒有改）。私有設定檔在技能資料夾之外，不受影響。

## 來源

涵蓋哪四種文件、大致要有哪些欄位與檢查，參考外部教材後用自己的話與自己的結構重寫；條款文字是自己寫的常見寫法，`scripts/` 與測試由本技能作者撰寫。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`admin-docs`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- admin-docs ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "admin-docs：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "admin-docs：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/admin-docs"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
assets/contract-clauses.json
assets/examples/contract.json
assets/examples/invoice.json
assets/examples/labor.json
assets/examples/quote.json
assets/profile.template.json
assets/rules-tw.json
references/input-schema.md
references/rules-and-checks.md
scripts/admin_docs.py
scripts/calc.py
scripts/rules.py
tests/fixtures.py
tests/test_calc.py
tests/test_docs.py
tests/test_rules.py'
if [ -d "$lazypack_skill_dir" ]; then
  lazypack_real="$(cd -P "$lazypack_skill_dir" && pwd -P)"
  lazypack_links="$(printf '%s\n' "$lazypack_shipped" | while IFS= read -r lazypack_rel; do
    lazypack_walk="$lazypack_skill_dir"
    lazypack_left="$lazypack_rel"
    while [ -n "$lazypack_left" ]; do
      lazypack_walk="$lazypack_walk/${lazypack_left%%/*}"
      case "$lazypack_left" in (*/*) lazypack_left="${lazypack_left#*/}" ;; (*) lazypack_left="" ;; esac
      [ -L "$lazypack_walk" ] || continue
      lazypack_at="$lazypack_walk"
      lazypack_hops=0
      while [ -L "$lazypack_at" ] && [ "$lazypack_hops" -lt 40 ]; do
        lazypack_next="$(readlink "$lazypack_at" || true)"
        case "$lazypack_next" in (/*) lazypack_at="$lazypack_next" ;; (*) lazypack_at="$(dirname "$lazypack_at")/$lazypack_next" ;; esac
        lazypack_hops=$((lazypack_hops + 1))
      done
      lazypack_to=""
      if [ -L "$lazypack_at" ]; then
        lazypack_to=""
      elif [ -d "$lazypack_at" ]; then
        lazypack_to="$(cd -P "$lazypack_at" 2>/dev/null && pwd -P || true)"
      else
        lazypack_to="$(cd -P "$(dirname "$lazypack_at")" 2>/dev/null && printf '%s/%s' "$(pwd -P)" "$(basename "$lazypack_at")" || true)"
      fi
      case "$lazypack_to/" in
        ("$lazypack_real"/*)
          case "/${lazypack_to#"$lazypack_real"/}/" in (*/.venv/*|*/node_modules/*|*/.git/*|*/__pycache__/*|*/.pytest_cache/*) ;; (*) continue ;; esac ;;
      esac
      printf '  %s -> %s\n' "${lazypack_walk#"$lazypack_skill_dir"/}" "$(readlink "$lazypack_walk" || true)"
      break
    done
  done | LC_ALL=C sort -u)"
  if [ -n "$lazypack_links" ]; then
    printf '%s\n' "admin-docs：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/admin-docs.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "admin-docs：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/admin-docs.bak.$(date +%Y%m%d-%H%M%S)"
    while [ -e "$lazypack_backup" ] || [ -e "$lazypack_backup.incomplete" ]; do lazypack_backup="$lazypack_backup-1"; done
    if ! mkdir -p "$lazypack_backup" || ! (
      set -o pipefail
      (cd "$lazypack_skill_dir" && find . \( -name .venv -o -name node_modules -o -name .git -o -name __pycache__ -o -name .pytest_cache \) -prune -o -print0) | {
        lazypack_bad=0
        while IFS= read -r -d '' lazypack_file; do
          if [ -L "$lazypack_skill_dir/$lazypack_file" ]; then
            ln -s "$(readlink "$lazypack_skill_dir/$lazypack_file")" "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -d "$lazypack_skill_dir/$lazypack_file" ]; then
            mkdir -p "$lazypack_backup/$lazypack_file" || lazypack_bad=1
          elif [ -f "$lazypack_skill_dir/$lazypack_file" ]; then
            cat "$lazypack_skill_dir/$lazypack_file" > "$lazypack_backup/$lazypack_file" || lazypack_bad=1
            if [ -x "$lazypack_skill_dir/$lazypack_file" ]; then chmod +x "$lazypack_backup/$lazypack_file" 2>/dev/null || true; fi
          else
            printf '%s\n' "admin-docs：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "admin-docs：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "admin-docs：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/admin-docs"
# admin-docs/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/SKILL.md" <<'AGENT_LAZYPACK_ADMIN_DOCS_SKILL_MD_0E95F5A366'
---
name: admin-docs
description: "觸發：要開報價單、請款單、勞務報酬單（勞報單）或擬外包合約草稿。只問名詞或稅率、不開單時不用。成品是草稿，規則沒查證會擋。"
metadata:
  short-description: 報價單、請款單、勞務報酬單、外包合約草稿
  version: "0.3.4"
  last-updated: "2027-01-02"
---

# 行政文件草稿（admin-docs）

給在臺灣接案與授課的個人用：把一份 JSON 變成報價單、請款單、勞務報酬單或外包合約的**草稿**
（Markdown 加一個可列印的單檔 HTML）。金額由程式算，稅率與門檻來自一份要先查證的規則檔。

三件事先講清楚：

- **成品是草稿。** 每一份都要使用者本人看過才算數；`--final` 只代表「沒有待填欄位」，不代表已經核可。
  `--final` 實際做的事：檔名去掉「-草稿」、拿掉「尚未經本人確認」那一行、合約標題去掉「（草稿）」；
  合約最上面「簽署前建議由律師審閱」與稅額文件的「建議由會計師確認」**定稿後仍然印著**。向使用者說明定稿時照這個講，不要說「提醒都會拿掉」。
- **不給稅務或法律意見。** 含稅額或扣繳的文件上會印「建議由會計師確認」，合約最上面固定印「簽署前建議由律師審閱」。
  所得類別、合約條款怎麼選，都由使用者決定，程式與 Agent 不代為判定。
- **規則沒查證就不算。** 第一次用到營業稅、扣繳或補充保費時，程式會停下（結束代碼 2）並說要去哪個機關查。
  這是設計好的行為，不是故障；做法見〈規則查證〉。

## 什麼時候用／不用

用：要開報價單或請款單、要填或核對勞務報酬單的扣繳與實領、要起一份外包合約草稿讓雙方討論。

不用：

- 只是問名詞、問稅率或門檻是多少、請你看別人開來的單有沒有算錯：直接回答或查官方來源，不用載入這個技能開單。
- 要開統一發票、報稅、申報扣繳憑單：這裡只做文件草稿，申報走官方系統或會計師。
- 給付對象不是境內居住者、跨境交易、股利或租金等其他所得：規則檔沒有涵蓋，直接請會計師處理。勞務報酬單的 `payee.resident` 沒填會提醒「只照境內居住者計算」，填 `false` 會停下不出單。
- 要律師等級的合約（高金額、跨國、有賠償上限或競業條款）：這裡只有常見寫法的選項。
- 要印章圖檔、要連外查統一編號對應的公司名稱：本技能都不做，統編只驗 8 碼的檢查碼。

## 開工前要拿到的

| 要什麼 | 說明 |
| :-- | :-- |
| 文件種類與內容 | 照 `references/input-schema.md` 寫成 JSON；範例在 `assets/examples/`（虛構資料） |
| 我方固定資料 | 私有設定檔 `{{SYNC_ROOT}}/knowledge/admin-docs-profile.json`（範本 `assets/profile.template.json`）。沒有這個檔時，對應欄位留白並標「待填」 |
| 勞務報酬的所得類別 | 問使用者是 9A、9B、50 還是 92；不確定就請他問給付單位或會計師，不要替他選 |
| 給付日（勞務報酬）或開立日（報價、請款） | 程式用這一天選那一年適用的費率與門檻，沒填就不能算。年初補開去年給付的單，要填真正的給付日 |
| 合約每一條的寫法 | 把 `assets/contract-clauses.json` 每條的選項唸給使用者選；他可以整條改用自己的文字 |

匯款帳號、身分證字號只存在私有設定檔或當次輸入檔，**不寫進本技能的任何檔案**。

## 流程

1. **確認種類與缺的資料。** 缺的欄位不要猜，留著讓程式標「待填」。
2. **寫輸入檔。** 放在使用者指定的本機資料夾（含個資的不放進任何 repo）。金額寫整數或加引號的字串，不寫浮點數。
3. **先檢查。** `python3 scripts/admin_docs.py check <種類> <輸入.json>`。
   - 結束代碼 2：規則沒查證或過期 → 走〈規則查證〉，查完再回來。
   - 結束代碼 1：輸入有錯（編號、日期先後、統編檢查碼、金額對不上、缺必填條款）→ 照訊息修。
4. **產出草稿。** `python3 scripts/admin_docs.py build <種類> <輸入.json> --out-dir <資料夾>`，得到 `<編號>-草稿.md` 與 `.html`。
   合約有對應報價單時加 `--quote <報價單輸入.json>`，程式會核對金額一致。
   同名的檔已經存在時不會直接蓋掉：內容一樣就不動；不一樣就把舊檔改名成 `<檔名>.before-<時間>` 再寫新的，並印出來。
   看到這一行要告訴使用者（舊檔可能是他手改過或已經寄出的版本）。
5. **把自查結果與待填清單交給使用者。** 逐項列出待填欄位與提醒，請他看草稿。
6. **使用者確認後定稿。** 補齊欄位，加 `--final` 重跑；還有待填欄位會被擋下（結束代碼 1）。
7. **要 PDF 時。** `python3 scripts/admin_docs.py pdf-command <成品.html>` 會印出本機可用的轉檔指令（只印不執行）；
   沒有可用工具時請使用者用瀏覽器「列印 → 另存為 PDF」。轉完打開看一次中文字型。

## 規則查證

規則分兩個檔：

- **定義**在技能裡的 `assets/rules-tw.json`：每條是什麼、適用條件、要去哪個機關查。不放數值。
- **查證結果**在私有檔 `{{SYNC_ROOT}}/knowledge/admin-docs-rules-verified.json`：數值、適用期間、官方來源網址、查證日、有效期限。
  放在技能資料夾外，重裝或更新技能不會把它洗掉。這個檔不存在，或裡面沒有某一條，那一條就是還沒查證。

**每條規則可以有好幾筆依適用期間區分的值**（基本工資、起扣金額每年調整）。程式用文件的給付日或開立日去選涵蓋那一天的那一筆，
不是用今天的值；沒有涵蓋那一天的已查證值就擋下，訊息會寫要查哪一年度的。同一條規則有損壞的紀錄（`status` 標 `[broken]`）
而它寫的期間涵蓋那一天或讀不出期間時也擋下，不退回其他筆的值，照訊息重新 `verify`。給付日在還沒查證的年度（過去或未來）都一樣擋。

定義檔 `note` 裡的「待查證的參考值」只是提示，不能拿來算。

被擋下時：

1. 看訊息列出哪幾條、要去哪個機關（財政部、國稅局、健保署等）。
2. 到**官方網站**查現行規定。Agent 有連網工具就自己查並把那一頁的網址記下來；沒有就請使用者查。
   新聞、部落格、事務所文章都不算來源。**不可以憑記憶填數字。**
3. 每條執行一次：
   `python3 scripts/rules.py verify <規則名> --value <值> --source-url <官方網頁> --date <查證日> --effective-from <起日> --effective-to <迄日>`
   適用期間照官方公告寫（例如某年度的門檻寫那一年的 1 月 1 日到 12 月 31 日）；沒寫起日就當成查證那一年的 1 月 1 日，沒寫迄日就到年底。
   只登記真的查過的那一年，不要把今年的值順手登記成去年的。既有的條目不會被改動，新的一筆加在旁邊。
   來源網址不是 https 或不在官方網域清單（寫死在 `rules.py`）會被拒絕。有效期限自動設成查證日起 180 天或當年底（取較早），到期要重查。
   官方沒有明文、只能從官方範例推論的規則，加 `--basis inferred --basis-note "<從哪個範例、怎麼推論>"`：
   這條規則可以用，但每張用到它的文件都會印一行「依官方範例推論、非明文」的註記，`check` 也會提醒。預設是 `--basis official`。
4. `python3 scripts/rules.py status` 看全部狀態，再回到流程第 3 步。

文件的〈計算依據〉段會印出規則檢查日，以及每條用到的值、來源與查證日，方便使用者與會計師核對。
每次使用都會重驗查證結果（內容雜湊、查證日不在未來、有效期限不超過上限、數值範圍、官方網域）。
這防的是手滑與只改一半的修改，擋不了故意連雜湊一起改的人；查證結果檔請只用 `rules.py verify` 寫。
規則的語意（含不含等號、各類別用哪幾條）與還沒涵蓋的情況見 `references/rules-and-checks.md`。

## 程式會替你檢查的

- 品項小計、折讓、含稅與未稅的換算、合計（Decimal，不用浮點），以及國字大寫金額和數字一致。
- 文件編號規則（`Q-`、`INV-`、`LR-`、`CT-` 加 `YYYYMMDD-兩位流水號`）、日期格式與先後。
- 統一編號 8 碼檢查碼（只驗格式，不代表公司存在）。
- 勞務報酬：扣繳稅額、補充保費、實領金額；身分證字號預設只露第 1 碼與最後 2 碼。
- 合約：必填條款都有、付款寫法和分期對得上、各期加總等於合約金額、日期先後合理；帶 `--quote` 時報價單的編號、買方名稱與統編、金額都要和合約一致。
- 合約條款之間：智財選項和自訂條款用肯定句寫了相反的歸屬、工作範圍提到身分證字號等個資卻選「預計不會接觸個資」會報錯；
  否定句（「不歸甲方」）與授權句不算矛盾；有條件、只講一部分或講某一方原有素材的歸屬句列成提醒。
  自訂條款和已選條款講同一件事、工作範圍提到名單這類可能含個資的字、參數不是正數或違約金比例明顯偏高，會列成提醒。
  **這些只是關鍵詞比對**，抓不到換個說法的矛盾；Agent 仍要把整份條款讀一遍，把看起來互相牴觸的地方指給使用者。
- 待填欄位清單；`--final` 時有待填就擋。

樣式依序取：使用者當次指示（`--color 名稱=顏色`）→ `{{SYNC_ROOT}}/knowledge/arry-personal-style.yaml`（存在時才讀）→ 技能自己的黑白預設。
字型同一個順序（沒有當次參數）：風格檔 `fonts.body.family` 有定義就排第一，技能預設的那一串留在後面當退路；`--no-style` 兩者都不讀。
風格檔的值不抄進本技能。轉 PDF 前照 `pdf-command` 印出的那一行，先確認本機有排第一的那個字型。

## 隱私

- 輸入、輸出、計算都在本機，程式不連網。
- 含個資的輸入檔與成品（尤其勞務報酬單、合約、私有設定檔）不進 repo、不上傳、不貼進公開頁面。
- Markdown 與 HTML 成品裡，使用者輸入的文字都會先跳脫（角括號、反引號、管線、開頭的 `#`、換行），不會變成標題、表格列或標籤。
- 身分證字號預設遮罩；只有使用者明確要求完整版時才加 `--show-full-id`，並提醒那份檔只留本機。
- 要把文件交給別的 AI 或外部服務看之前，先用 `deid` 技能去識別化。Agent 自己在對話裡也只引用必要欄位，不整份貼出個資。

## 停止條件

這個技能到「本機產出草稿檔、列出待填與提醒」為止。下面的事都不做，也不要主動提議用別的方法代做；使用者提出時，說明不在範圍內、由他自己處理或另開任務：
寄出或上傳文件、代為簽名蓋章、開發票或申報、把成品放上雲端分享、另外寫程式自動開單或批次產生。

- 規則被擋而且查不到官方來源：停在這裡，回報缺哪一條、哪一年度，不用估計值或別的年度的值代替。
- 使用者要程式判定所得類別、要保證合約有效或要稅務建議：說明本技能不做，建議找會計師或律師。
- 給付對象或交易型態不在〈什麼時候用／不用〉的範圍內。
- 使用者還沒看過草稿：不加 `--final`、不替他送出或寄出任何文件。

## 驗收標準

- `check` 與 `build` 結束代碼是 0，自查沒有錯誤；定稿時待填是 0（使用者自己在輸入裡打的「待填」字樣也算待填）。
- 用到的每條規則都已查證、未過期，〈計算依據〉段印得出來源與查證日。
- 合約草稿標題之後第一段就是律師審閱的提醒；含稅額或扣繳的文件有會計師確認的提醒。
- 回報寫明：金額、待填清單、提醒、檔案路徑，以及「這是草稿，請本人確認」。
- 文件裡自己擬的說明、備註與條款，中文和英文字、數字之間留一個半形空白（「共 3 期」「Logo 設計」），全形標點旁邊不留；使用者給的公司名、品名、條款原文與文件編號照抄不改。

## 常見失誤

- 被規則擋下後，直接把 `note` 的參考值或自己記得的數字填進去。一定要有官方網頁與查證日。
- 直接手改查證結果檔。雜湊對不上、日期或數值不合理時程式照樣擋；請用 `rules.py verify`。
- 看到「已改名留存」沒告訴使用者。被改名的舊檔可能是他手改過的版本。
- 個人收款不開發票，卻把 `tax_mode` 設成含稅或未稅。不加營業稅時用 `none`。
- 授課鐘點費和演講鐘點費的所得類別不一樣，卻由 Agent 自己選了一個。類別一律問使用者。
- 把含身分證字號或帳號的成品放進專案 repo 的資料夾。
- JSON 裡把金額寫成 `1200.50` 這種浮點數再自己四捨五入；寫成字串 `"1200.5"`，進位交給程式。
- 合約選了分期付款卻沒列 `milestones`，或各期加總不等於總額。
- 年初補開去年的勞務報酬單，給付日卻填今天，結果套到今年的門檻。給付日填實際給付的那一天。
- 跟使用者說「定稿會把草稿與提醒都拿掉」。律師審閱與會計師確認的提醒定稿後還在。
- 程式沒報條款矛盾就當成沒有矛盾。程式只比關鍵詞。

## 讀檔指引

| 檔案 | 什麼時候讀 |
| :-- | :-- |
| `references/input-schema.md` | 要寫任何一種文件的輸入檔時：欄位、必填、範例 |
| `references/rules-and-checks.md` | 被規則擋下、要查證、想知道某個檢查怎麼判、規則沒涵蓋什麼 |
| `assets/contract-clauses.json` | 起合約草稿前，把每條的選項給使用者選 |
| `assets/examples/*.json` | 要一份可以直接改的起手輸入檔（全部是虛構資料） |

## 三 Agent 執行

- **共用步驟**：流程、規則查證、自查與回報三個 Agent 完全相同，都用 `scripts/admin_docs.py` 與 `scripts/rules.py`；只需要標準函式庫。
- **Codex adapter**：`$admin-docs`。查證官方來源時用 Codex 當下可用的連網搜尋或瀏覽工具；沒有就請使用者查。
- **Claude adapter**：`/admin-docs`。查證用網頁擷取或搜尋工具；要給使用者選條款時可用選項式提問。成品含個資時不發布成 Artifact。
- **AntiGravity adapter**：以自然語言觸發。查證用內建瀏覽器；沒有選項式提問時用編號清單。
- **Fallback**：沒有連網工具時，把「要查的規則名稱與機關」列給使用者，等他回覆數值與網址再執行 `rules.py verify`。
  沒有可用的轉 PDF 工具時，請使用者從瀏覽器列印。
- **驗證**：同一份輸入檔與同一份規則檔，三個 Agent 產出的 Markdown 與 HTML 內容相同；`python3 -m unittest discover -s tests` 全過。

## 來源

涵蓋哪四種文件、大致要有哪些欄位與檢查，參考外部教材後用自己的話與自己的結構重寫；
印章圖檔、連外查公司資料、瀏覽器內的草稿儲存都沒有引進。條款文字是自己寫的常見寫法，不是任何範本的轉貼。
AGENT_LAZYPACK_ADMIN_DOCS_SKILL_MD_0E95F5A366

# admin-docs/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/agents/openai.yaml" <<'AGENT_LAZYPACK_ADMIN_DOCS_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "行政文件草稿"
  short_description: "報價單、請款單、勞務報酬單、外包合約草稿；規則沒查證會擋"
  default_prompt: "Use $admin-docs to draft this quote, invoice, labor payment slip or outsourcing contract from my details, run the checks, and list what I still need to fill in or verify."
AGENT_LAZYPACK_ADMIN_DOCS_AGENTS_OPENAI_YAML_DEB9755D27

# admin-docs/assets/contract-clauses.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/contract-clauses.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/contract-clauses.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_CONTRACT_CLAUSES_JSON_3E4EFEBE70'
{
  "schema": 1,
  "about": "外包合約草稿的條款庫。每一條給幾個常見寫法讓使用者選，不是法律意見；{大括號} 是要填的參數，沒填會在草稿裡標成待填。使用者也可以整條改用自己的文字（custom）。",
  "clauses": [
    {
      "key": "scope",
      "title": "工作範圍",
      "required": true,
      "options": [
        {"id": "listed", "label": "直接列出工作項目",
         "text": "乙方為甲方完成下列工作：{scope_items}。沒有列在本條的工作不屬於本合約；甲方想增加項目時，雙方另外以書面約定內容與費用。"},
        {"id": "by_quote", "label": "以報價單為準",
         "text": "工作內容以報價單 {quote_number} 所列品項為準，該報價單是本合約的附件。報價單沒有列的工作，雙方另外以書面約定。"}
      ]
    },
    {
      "key": "delivery",
      "title": "交付與驗收",
      "required": true,
      "options": [
        {"id": "silent_pass", "label": "期限內沒回覆就算驗收通過",
         "text": "乙方應在 {delivery_date} 以前，用{delivery_method}交付成果。甲方收到後 {review_days} 個工作天內，以書面通知驗收結果，或一次列出需要修正的地方；期限內沒有回覆，視為驗收通過。"},
        {"id": "written_pass", "label": "甲方書面確認才算驗收通過",
         "text": "乙方應在 {delivery_date} 以前，用{delivery_method}交付成果。甲方應在收到後 {review_days} 個工作天內回覆；成果經甲方書面確認後才算驗收通過。"}
      ]
    },
    {
      "key": "payment",
      "title": "報酬與付款",
      "required": true,
      "options": [
        {"id": "single", "label": "驗收後一次付清",
         "text": "本合約報酬為新臺幣 {amount} 元（{tax_note}）。甲方應在驗收通過後 {pay_days} 天內，一次匯入乙方指定的帳戶。依法應扣繳的稅款與應代扣的保險費，由甲方依規定辦理。"},
        {"id": "milestones", "label": "分期付款",
         "text": "本合約報酬為新臺幣 {amount} 元（{tax_note}），分期給付如下：{milestone_text}。各期括號裡的日期是預定時程；實際付款期限以該期條件達成後 {pay_days} 天內為準，款項匯入乙方指定的帳戶。依法應扣繳的稅款與應代扣的保險費，由甲方依規定辦理。"}
      ]
    },
    {
      "key": "ip",
      "title": "智慧財產權歸屬與授權",
      "required": true,
      "options": [
        {"id": "assign_on_payment", "label": "付清後權利移轉給甲方",
         "text": "乙方依本合約完成並交付的成果，其著作財產權在甲方付清全部報酬時移轉給甲方。乙方在本案開始前就擁有的素材、工具與方法仍屬乙方，甲方可以在使用本成果的必要範圍內使用。"},
        {"id": "assign_keep_portfolio", "label": "付清後移轉，乙方保留作品集使用",
         "text": "乙方依本合約完成並交付的成果，其著作財產權在甲方付清全部報酬時移轉給甲方。乙方在本案開始前就擁有的素材、工具與方法仍屬乙方，甲方可以在使用本成果的必要範圍內使用。乙方可以把成果放進個人作品集與經歷說明，但不得因此揭露甲方的保密資訊。"},
        {"id": "license", "label": "權利留在乙方，授權甲方使用",
         "text": "成果的著作財產權屬於乙方。乙方授權甲方在下列範圍內使用：{license_scope}；授權期間為{license_term}。超出這個範圍的使用，雙方另行約定。"}
      ]
    },
    {
      "key": "confidentiality",
      "title": "保密",
      "required": true,
      "options": [
        {"id": "mutual", "label": "雙方互負保密義務",
         "text": "雙方對於因本合約得知的對方未公開資訊負保密義務，不得提供給第三人，也不得用在本合約以外的目的。這項義務在合約結束後持續 {confidential_years} 年。已經公開的資訊、依法必須提供的資訊，以及對方書面同意揭露的資訊不受此限。"},
        {"id": "one_way", "label": "只有乙方負保密義務",
         "text": "乙方對於因本合約得知的甲方未公開資訊負保密義務，不得提供給第三人，也不得用在本合約以外的目的。這項義務在合約結束後持續 {confidential_years} 年。已經公開的資訊、依法必須提供的資訊，以及甲方書面同意揭露的資訊不受此限。"}
      ]
    },
    {
      "key": "personal_data",
      "title": "個人資料",
      "required": true,
      "options": [
        {"id": "none_expected", "label": "預計不會接觸個資",
         "text": "本合約的工作預計不會接觸甲方保有的個人資料。執行過程中如果需要接觸，雙方先就處理方式另外以書面約定。"},
        {"id": "processing", "label": "會接觸個資",
         "text": "乙方因本合約接觸到的個人資料，只能在完成工作的必要範圍內使用，並採取適當的安全措施。工作完成或合約終止後，乙方依甲方指示歸還或刪除這些資料。發生資料外洩時，乙方應儘速通知甲方。"}
      ]
    },
    {
      "key": "revisions",
      "title": "修改次數",
      "required": true,
      "options": [
        {"id": "limited_requote", "label": "含固定次數，超過另行報價",
         "text": "報酬包含 {revision_rounds} 次修改，每次由甲方一次提出全部意見。超過次數，或超出原工作範圍的修改，由乙方另行報價。"},
        {"id": "limited_hourly", "label": "含固定次數，超過按時計費",
         "text": "報酬包含 {revision_rounds} 次修改，每次由甲方一次提出全部意見。超過次數，或超出原工作範圍的修改，按每小時新臺幣 {hourly_rate} 元計費。"}
      ]
    },
    {
      "key": "delay_termination",
      "title": "延遲與終止",
      "required": true,
      "options": [
        {"id": "notice_and_cure", "label": "先通知與協商，未改正才終止",
         "text": "任一方預期無法如期履行時，應儘早通知對方並協商新的時程。一方違約，經對方書面通知後 {cure_days} 天內仍未改正，對方可以終止合約。合約提前終止時，甲方就乙方已完成的部分按比例給付報酬。"},
        {"id": "daily_penalty", "label": "逾期按日計違約金（有上限）",
         "text": "乙方逾期交付時，每逾一天按報酬總額的{penalty_rate}計算違約金，累計以報酬總額的{penalty_cap}為上限；因甲方延遲提供資料或回覆所造成的延後不計入。一方違約，經對方書面通知後 {cure_days} 天內仍未改正，對方可以終止合約。合約提前終止時，甲方就乙方已完成的部分按比例給付報酬。"}
      ]
    },
    {
      "key": "dispute",
      "title": "爭議處理與準據法",
      "required": true,
      "options": [
        {"id": "court", "label": "協商不成由約定的法院管轄",
         "text": "本合約以中華民國法律為準據法。因本合約發生爭議時，雙方先誠意協商；協商不成，以{court}為第一審管轄法院。"},
        {"id": "mediation_first", "label": "協商不成先調解，再由法院管轄",
         "text": "本合約以中華民國法律為準據法。因本合約發生爭議時，雙方先誠意協商；協商不成，先向{mediation_body}聲請調解；調解不成立，以{court}為第一審管轄法院。"}
      ]
    }
  ]
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_CONTRACT_CLAUSES_JSON_3E4EFEBE70

# admin-docs/assets/profile.template.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/profile.template.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/profile.template.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_PROFILE_TEMPLATE_JSON_D5CA0E9ECE'
{
  "_about": "我方固定資料的範本。複製到 {{SYNC_ROOT}}/knowledge/admin-docs-profile.json 再填；那份是私有檔，不進 repo、不進 LazyPack。沒填的欄位會在文件上標成待填。",
  "self": {
    "name": "",
    "ubn": "",
    "representative": "",
    "id_number": "",
    "contact": "",
    "phone": "",
    "email": "",
    "address": ""
  },
  "bank": {
    "bank_name": "",
    "branch": "",
    "account_name": "",
    "account_number": ""
  }
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_PROFILE_TEMPLATE_JSON_D5CA0E9ECE

# admin-docs/assets/rules-tw.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/rules-tw.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/rules-tw.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_RULES_TW_JSON_C55CAEC4F5'
{
  "schema": 2,
  "region": "TW",
  "about": "admin-docs 用到的稅率、門檻與進位方式的「定義」：每條是什麼、適用條件、要去哪個機關查。這裡不放數值。查證結果（數值、來源網址、查證日、有效期限）由 rules.py verify 寫到技能資料夾外的私有檔 {{SYNC_ROOT}}/knowledge/admin-docs-rules-verified.json；那個檔裡沒有的規則就是還沒查證，程式不會拿來算。note 裡的「待查證的參考值」只是提示要查的大概是什麼，不是可以直接用的數字。官方網域清單寫在 rules.py 裡。",
  "rules": {
    "business_tax_rate": {
      "label": "營業稅稅率（一般加值型營業人）",
      "kind": "rate",
      "applies_to": "開立應稅發票的營業人；個人收款、不開發票時不適用（tax_mode 用 none）",
      "source_agency": "財政部",
      "source_url": "https://www.mof.gov.tw/",
      "note": "待查證的參考值：0.05。可在全國法規資料庫（law.moj.gov.tw）查加值型及非加值型營業稅法的稅率條文。"
    },
    "business_tax_rounding": {
      "label": "營業稅稅額算到元的進位方式",
      "kind": "rounding",
      "applies_to": "未稅金額乘稅率、或由含稅金額反推稅額時",
      "source_agency": "財政部",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：half_up（四捨五入）。值只能是 half_up、floor、ceil。"
    },
    "withholding_rate_9a": {
      "label": "執行業務所得（9A）扣繳率，境內居住者",
      "kind": "rate",
      "applies_to": "給付境內居住的個人執行業務報酬；非居住者不在本技能範圍",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：0.10。依據是各類所得扣繳率標準。"
    },
    "withholding_rate_9b": {
      "label": "稿費、版稅、演講鐘點費等（9B）扣繳率，境內居住者",
      "kind": "rate",
      "applies_to": "給付境內居住的個人 9B 類報酬；非居住者不在本技能範圍",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：0.10。扣繳率標準裡這一類沒有獨立條款，查證時看「執行業務者之報酬」那一款。授課鐘點費與演講鐘點費的所得類別不同，類別由使用者判斷，程式不代為判定。"
    },
    "withholding_rate_50_parttime": {
      "label": "薪資所得（50）兼職或非固定薪資的扣繳率，境內居住者",
      "kind": "rate",
      "applies_to": "給付非每月固定薪資、未填免稅額申報表的兼職所得",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：0.05。"
    },
    "withholding_rate_92": {
      "label": "其他所得（92）扣繳率，境內居住者",
      "kind": "rate",
      "applies_to": "給付境內居住的個人其他所得",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：0。給付境內居住者的其他所得不在應扣繳的清單裡，只需列單申報；確認後登記 0，勞務報酬單上的代扣所得稅就會是 0。"
    },
    "withholding_min_tax": {
      "label": "9A、9B 每次應扣繳稅額的免扣上限（元）",
      "kind": "amount",
      "applies_to": "算出來的扣繳稅額不超過這個金額（含）時免予扣繳",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證的參考值：2000。程式的寫法是稅額「不超過」這個金額（含等於）就不扣。"
    },
    "withholding_start_50_parttime": {
      "label": "兼職或非固定薪資的起扣金額（元）",
      "kind": "amount",
      "applies_to": "單次給付達到這個金額（含）才扣繳；每年隨薪資所得扣繳稅額表調整",
      "source_agency": "財政部",
      "source_url": "https://www.mof.gov.tw/",
      "note": "待查證，沒有參考值：這個數字每年公告，請查當年度的薪資所得扣繳稅額表。程式的寫法是給付「未達」這個金額不扣，達到（含等於）才扣。"
    },
    "withholding_rounding": {
      "label": "扣繳稅額算到元的進位方式",
      "kind": "rounding",
      "applies_to": "給付總額乘扣繳率",
      "source_agency": "財政部各地區國稅局",
      "source_url": "https://www.etax.nat.gov.tw/",
      "note": "待查證，沒有參考值。值只能是 half_up、floor、ceil。官方沒有明文、只能從範例推論時，用 rules.py verify 的 --basis inferred 登記，文件上會加註。"
    },
    "nhi_supplement_rate": {
      "label": "二代健保補充保險費費率",
      "kind": "rate",
      "applies_to": "扣費義務人給付兼職薪資、執行業務收入等項目時",
      "source_agency": "衛生福利部中央健康保險署",
      "source_url": "https://www.nhi.gov.tw/",
      "note": "待查證的參考值：0.0211。費率會調整，查當年度公告。"
    },
    "nhi_start_9a": {
      "label": "執行業務收入（9A、9B）單次給付的補充保費起扣金額（元）",
      "kind": "amount",
      "applies_to": "單次給付達到這個金額（含）才扣；領款人在職業工會投保等免扣情形由使用者在輸入裡聲明",
      "source_agency": "衛生福利部中央健康保險署",
      "source_url": "https://www.nhi.gov.tw/",
      "note": "待查證的參考值：20000。"
    },
    "nhi_start_50_parttime": {
      "label": "兼職薪資單次給付的補充保費起扣金額（元）",
      "kind": "amount",
      "applies_to": "單次給付達到這個金額（含）才扣；金額跟著每月基本工資走",
      "source_agency": "衛生福利部中央健康保險署（基本工資由勞動部公告）",
      "source_url": "https://www.nhi.gov.tw/",
      "note": "待查證，沒有參考值：等於當年度每月基本工資，可到勞動部（www.mol.gov.tw）查。"
    },
    "nhi_single_payment_cap": {
      "label": "補充保費單次給付的計費上限（元）",
      "kind": "amount",
      "applies_to": "單次給付超過這個金額時，只以這個金額計費",
      "source_agency": "衛生福利部中央健康保險署",
      "source_url": "https://www.nhi.gov.tw/",
      "note": "待查證的參考值：10000000。"
    },
    "nhi_rounding": {
      "label": "補充保費算到元的進位方式",
      "kind": "rounding",
      "applies_to": "給付金額乘費率",
      "source_agency": "衛生福利部中央健康保險署",
      "source_url": "https://www.nhi.gov.tw/",
      "note": "待查證的參考值：half_up（四捨五入）。值只能是 half_up、floor、ceil。"
    }
  }
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_RULES_TW_JSON_C55CAEC4F5

# admin-docs/assets/examples/contract.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/contract.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/contract.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_CONTRACT_JSON_3355DE6F35'
{
  "number": "CT-20270108-01",
  "date": "2027-01-08",
  "project": "線上課程教材製作",
  "self_role": "party_b",
  "party_a": {
    "name": "示範股份有限公司",
    "ubn": "13579021",
    "representative": "陳小華",
    "address": "示範市範例路 2 號"
  },
  "party_b": {
    "name": "王小明",
    "address": "示範市示範路 1 號"
  },
  "amount": 40000,
  "tax_note": "不另加營業稅",
  "start_date": "2027-01-11",
  "end_date": "2027-02-26",
  "milestones": [
    {
      "name": "簽約後",
      "due": "2027-01-15",
      "amount": 12000
    },
    {
      "name": "驗收通過後",
      "due": "2027-03-05",
      "amount": 28000
    }
  ],
  "clauses": [
    {
      "key": "scope",
      "option": "by_quote",
      "params": {
        "quote_number": "Q-20270105-01"
      }
    },
    {
      "key": "delivery",
      "option": "silent_pass",
      "params": {
        "delivery_method": "雲端資料夾連結",
        "review_days": "7"
      }
    },
    {
      "key": "payment",
      "option": "milestones",
      "params": {
        "pay_days": "14"
      }
    },
    {
      "key": "ip",
      "option": "assign_keep_portfolio"
    },
    {
      "key": "confidentiality",
      "option": "mutual",
      "params": {
        "confidential_years": "2"
      }
    },
    {
      "key": "personal_data",
      "option": "none_expected"
    },
    {
      "key": "revisions",
      "option": "limited_requote",
      "params": {
        "revision_rounds": "2"
      }
    },
    {
      "key": "delay_termination",
      "option": "notice_and_cure",
      "params": {
        "cure_days": "14"
      }
    },
    {
      "key": "dispute",
      "option": "court",
      "params": {
        "court": "臺灣臺北地方法院"
      }
    }
  ]
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_CONTRACT_JSON_3355DE6F35

# admin-docs/assets/examples/invoice.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/invoice.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/invoice.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_INVOICE_JSON_138ADE9E59'
{
  "number": "INV-20270120-01",
  "date": "2027-01-20",
  "due_date": "2027-02-19",
  "quote_number": "Q-20270105-01",
  "seller": {
    "name": "王小明工作室",
    "contact": "王小明",
    "email": "ming@example.com",
    "phone": "02-0000-0000",
    "address": "示範市示範路 1 號"
  },
  "buyer": {
    "name": "示範股份有限公司",
    "ubn": "13579021",
    "contact": "陳小華",
    "email": "hua@example.com",
    "address": "示範市範例路 2 號"
  },
  "items": [
    {
      "name": "AI 工作坊授課",
      "desc": "三小時",
      "qty": 2,
      "unit": "場",
      "unit_price": 18000
    },
    {
      "name": "講義製作",
      "qty": 1,
      "unit": "式",
      "unit_price": 6000
    }
  ],
  "discount": 2000,
  "tax_mode": "none",
  "payment_terms": "請於付款期限前匯入下列帳戶。",
  "expected_total": 40000
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_INVOICE_JSON_138ADE9E59

# admin-docs/assets/examples/labor.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/labor.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/labor.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_LABOR_JSON_6BD611AB95'
{
  "number": "LR-20270120-01",
  "date": "2027-01-20",
  "payment_date": "2027-02-10",
  "self_role": "payee",
  "payer": {
    "name": "示範股份有限公司",
    "ubn": "13579021",
    "address": "示範市範例路 2 號"
  },
  "payee": {
    "name": "王小明",
    "id_number": "A100000001",
    "address": "示範市示範路 1 號",
    "resident": true
  },
  "service": "AI 工作坊授課兩場",
  "service_period": {
    "start": "2027-01-12",
    "end": "2027-01-19"
  },
  "income_category": "9B",
  "gross": 36000,
  "nhi": {
    "mode": "auto"
  }
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_LABOR_JSON_6BD611AB95

# admin-docs/assets/examples/quote.json
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/quote.json")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/assets/examples/quote.json" <<'AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_QUOTE_JSON_B442E5CC6A'
{
  "number": "Q-20270105-01",
  "date": "2027-01-05",
  "valid_until": "2027-02-04",
  "seller": {
    "name": "王小明工作室",
    "contact": "王小明",
    "email": "ming@example.com",
    "phone": "02-0000-0000",
    "address": "示範市示範路 1 號"
  },
  "buyer": {
    "name": "示範股份有限公司",
    "ubn": "13579021",
    "contact": "陳小華",
    "email": "hua@example.com",
    "address": "示範市範例路 2 號"
  },
  "items": [
    {
      "name": "AI 工作坊授課",
      "desc": "三小時",
      "qty": 2,
      "unit": "場",
      "unit_price": 18000
    },
    {
      "name": "講義製作",
      "qty": 1,
      "unit": "式",
      "unit_price": 6000
    }
  ],
  "discount": 2000,
  "tax_mode": "none",
  "payment_terms": "課程結束後 30 天內匯款。",
  "notes": "示範資料，人名與公司皆為虛構。"
}
AGENT_LAZYPACK_ADMIN_DOCS_ASSETS_EXAMPLES_QUOTE_JSON_B442E5CC6A

# admin-docs/references/input-schema.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/references/input-schema.md")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/references/input-schema.md" <<'AGENT_LAZYPACK_ADMIN_DOCS_REFERENCES_INPUT_SCHEMA_MD_59842FE1CC'
# 輸入檔欄位

四種文件各有一份 JSON。可以直接改 `assets/examples/` 裡的範例（全部是虛構資料）。

通則：

- 日期一律 `YYYY-MM-DD`。
- 金額寫整數，或加引號的字串（`"1200.5"`）；不要寫浮點數後自己進位。
- 沒填的必填欄位不會報錯，會在文件上標成 `【待填：欄位名】` 並列進待填清單；`--final` 時才擋。
- 我方資料（`seller`、勞報的自己那一方、合約的自己那一方）與 `bank` 沒寫時，從私有設定檔補；輸入檔有寫的優先。
- 文件編號：報價單 `Q-`、請款單 `INV-`、勞務報酬單 `LR-`、合約 `CT-`，後面接 `YYYYMMDD-兩位流水號`，例如 `Q-20270105-01`。
  流水號由使用者自己管（同一天第幾份），程式只檢查格式與日期存在。編號、日期、統一編號都只收半形數字。
- 還沒有編號的草稿，檔名是 `<種類>-draft-<對方名稱>-<日期>-<內容雜湊>-草稿`，不同客戶或不同內容不會同名。
- 同名的成品已經存在而內容不同時，舊檔會被改名成 `<檔名>.before-<時間>` 留存，不會被蓋掉。
- 輸入裡自己打的 `【待填…】`、`＿＿`、`TBD` 也算待填，`--final` 一樣會擋。

## 私有設定檔

位置：`{{SYNC_ROOT}}/knowledge/admin-docs-profile.json`，範本是 `assets/profile.template.json`。換位置用 `--profile <路徑>`，完全不讀用 `--no-profile`。

| 欄位 | 內容 |
| :-- | :-- |
| `self` | `name`、`ubn`、`representative`、`id_number`、`contact`、`phone`、`email`、`address` |
| `bank` | `bank_name`、`branch`、`account_name`、`account_number` |

這份檔有帳號與身分證字號，只放在私有的 knowledge 資料夾，不進 repo、不進 LazyPack。

## 報價單（quote）與請款單（invoice）

| 欄位 | 必填 | 說明 |
| :-- | :-- | :-- |
| `number`、`date` | 是 | 編號與開立日期。要算營業稅時，開立日決定用哪一年的稅率，沒填就不能算 |
| `valid_until` | 報價單 | 報價有效期限，不能早於 `date` |
| `due_date` | 請款單 | 付款期限，不能早於 `date` |
| `quote_number` | 否 | 請款單對應的報價單編號 |
| `seller` | 是（可由設定檔補） | `name` 必填；`ubn` 在要算營業稅時必填 |
| `buyer` | 是 | `name` 必填；有 `ubn` 就驗檢查碼 |
| `items` | 是 | 每列 `name`、`qty`（預設 1）、`unit_price`，可加 `desc`、`unit`。每列金額四捨五入到元，有進位會提醒 |
| `discount` | 否 | 折讓金額（正數），從小計扣掉 |
| `tax_mode` | 是 | `none` 不加營業稅；`exclusive` 品項是未稅價；`inclusive` 品項是含稅價。後兩種要用到營業稅規則 |
| `payment_terms` | 是 | 付款條件的文字 |
| `bank` | 是（可由設定檔補） | 匯款資訊四欄 |
| `notes` | 否 | 備註 |
| `amount_in_words` | 否 | 使用者自己寫的國字大寫；有寫就和算出來的數字比對 |
| `expected_total` | 否 | 使用者心裡的總額；有寫就和算出來的合計比對 |

## 勞務報酬單（labor）

| 欄位 | 必填 | 說明 |
| :-- | :-- | :-- |
| `number`、`date`、`payment_date` | 是 | 編號、填單日、給付日。**給付日決定用哪一年的費率與門檻**，沒填就不能算 |
| `self_role` | 否 | `payee`（預設，我是領款人）或 `payer`（我是給付單位）；決定設定檔補到哪一方 |
| `payer` | 是 | `name` 必填，可有 `ubn`、`address` |
| `payee` | 是 | `name`、`id_number`、`address` 必填，可有 `phone` |
| `payee.resident` | 否 | 領款人是不是境內居住者：`true`／`false`。沒填會提醒「本工具只照境內居住者的規則計算」；`false` 直接停下不出單（請會計師處理）。我是領款人時可寫在設定檔的 `self.resident` |
| `service`、`service_period.start`／`.end` | 是 | 勞務內容與期間 |
| `income_category` | 是 | `9A`、`9B`、`50`、`92`，**由使用者選** |
| `gross` | 是 | 給付總額，整數元 |
| `nhi.mode` | 否 | `auto`（預設，照規則算）或 `exempt`（使用者聲明免扣，必須寫 `nhi.reason`）。類別 92 一定要使用者自己決定並寫成 `exempt` 加理由 |
| `bank` | 是 | 領款人的匯款資訊；`self_role` 是 `payee` 時可由設定檔補 |

輸出的身分證字號預設只留第 1 碼與最後 2 碼；`--show-full-id` 才印完整值。

## 外包合約草稿（contract）

| 欄位 | 必填 | 說明 |
| :-- | :-- | :-- |
| `number`、`date` | 是 | 編號與簽約日 |
| `project` | 是 | 專案名稱 |
| `self_role` | 否 | `party_b`（預設，我是受託方）或 `party_a` |
| `party_a`、`party_b` | 是 | `name` 必填，可有 `ubn`、`representative`、`address` 等 |
| `amount` | 是 | 合約金額，整數元 |
| `tax_note` | 是 | 金額的稅務說明文字，例如「不另加營業稅」「含稅」；程式不用它計算 |
| `start_date`、`end_date` | 是 | 開始日不能晚於完成日；簽約日晚於開始日會提醒 |
| `milestones` | 分期時 | 每期 `name`、`amount`，可有 `due`；加總要等於 `amount` |
| `clauses` | 是 | 每筆 `key` 加 `option` 與 `params`，或 `key` 加 `custom`（整條自己寫） |

條款庫在 `assets/contract-clauses.json`，九條都必填：`scope`、`delivery`、`payment`、`ip`、`confidentiality`、
`personal_data`、`revisions`、`delay_termination`、`dispute`。每條的 `options` 有 `id`、`label` 與帶 `{參數}` 的文字；
參數沒給會標成待填。`amount`、`tax_note`、`milestone_text`、`delivery_date`（取 `end_date`）由程式帶入，不用寫在 `params`。

條款庫沒有的條文（例如差旅費）可以加一筆自訂：`{"key": "extra_travel", "title": "差旅費", "custom": "……"}`，會排在最後。

`--quote <報價單輸入.json>`：報價單要和合約對得起來，不一致就報錯——合計和 `amount`；報價單編號和合約引用的編號
（`scope` 選 `by_quote` 時的 `quote_number` 參數，或最外層的 `quote_number`）；報價單買方的名稱、統編和甲方的名稱、統編。
只有一邊寫統編、或合約沒寫引用哪一份報價單時是提醒。`scope` 選 `by_quote` 卻沒帶 `--quote` 也會提醒。

自訂條款（`custom`）裡的換行會保留成分段。參數值前後的空白會去掉。分期付款的條文會寫明「括號裡的日期是預定時程，
實際付款期限以該期條件達成後幾天內為準」；兩者要以哪個為準有不同想法時，用自訂條款寫清楚。

定稿（`--final`）的合約標題是「外包合約」，沒有「（草稿）」；最上面「簽署前建議由律師審閱」那一段仍然保留。
AGENT_LAZYPACK_ADMIN_DOCS_REFERENCES_INPUT_SCHEMA_MD_59842FE1CC

# admin-docs/references/rules-and-checks.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/references/rules-and-checks.md")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/references/rules-and-checks.md" <<'AGENT_LAZYPACK_ADMIN_DOCS_REFERENCES_RULES_AND_CHECKS_MD_1C4E8B262E'
# 規則檔與檢查的細節

## 兩個檔

**規則定義**：`assets/rules-tw.json` 的 `rules`，每條有：

| 欄位 | 意思 |
| :-- | :-- |
| `label` | 這條規則是什麼 |
| `kind` | `rate`（費率，寫成 0 到 1 之間的小數）、`amount`（整數元的門檻）、`rounding`（`half_up` 四捨五入、`floor` 捨去、`ceil` 進位） |
| `applies_to` | 適用條件，以及「含不含等號」的語意 |
| `source_agency`、`source_url` | 主管機關與它的官方入口網域（查證的起點） |
| `note` | 備註；「待查證的參考值」只是讓查的人知道大概在找什麼 |

**查證結果**：私有檔 `{{SYNC_ROOT}}/knowledge/admin-docs-rules-verified.json`（位置和私有設定檔同一個資料夾），由 `rules.py verify` 寫入：

```json
{
  "schema": 1,
  "verified": { "<規則名>": { "…舊格式的一筆，沒有適用期間欄位…" } },
  "periods": {
    "<規則名>": [
      {
        "value": "<值，字串>",
        "effective_from": "YYYY-MM-DD",
        "effective_to": "YYYY-MM-DD 或 null",
        "source_url": "<查到的那一頁官方網址>",
        "verified_on": "YYYY-MM-DD",
        "valid_until": "YYYY-MM-DD",
        "basis": "official 或 inferred",
        "basis_note": "<inferred 時的說明>",
        "digest": "<內容雜湊>"
      }
    ]
  }
}
```

- `periods` 是現在 `verify` 寫入的地方：同一條規則可以有好幾筆，各有適用期間（含頭尾）。同一個起日再登記一次會換掉那一筆，其他筆不動。
- `verified` 是舊格式（每條一筆、沒有適用期間）。程式照樣讀，當成「從查證那一年的 1 月 1 日適用到那一年年底」；`verify` 不會改動它。
- 沒寫 `effective_to` 的一筆，適用到查證年（或起日那一年）的年底為止，不會自動延伸到下一年。

**選值**：用文件的給付日（勞務報酬）或開立日（報價、請款；合約帶的報價單用報價單自己的開立日）找涵蓋那一天的紀錄；
有好幾筆涵蓋時取起日最晚的，同起日取查證日最新的。同一條規則只要有一筆紀錄損壞（雜湊對不上、欄位壞掉），而它寫的期間涵蓋那一天、
或期間讀不出來，那一天就整條擋下（結束代碼 2），不拿其他筆代替；修法是用同一個 `--effective-from` 重新 `verify`，
期間讀不出來的那筆或舊格式的那筆要先備份、從檔裡拿掉。損壞那筆的期間讀得出來而且不涵蓋那一天時照常。沒有任何一筆涵蓋就擋下，訊息會列出已登記的期間與要查的年度。
「適用期間」和「查證有效期限」是兩件事：前者是規定本身適用的日子，後者是這次查證多久以後要重查。

這個檔不存在就等於全部未查證。測試或試算要用另一份時，`rules.py` 與 `admin_docs.py` 都可以加 `--rules <檔>` 指過去。
官方網域清單寫死在 `rules.py` 的 `OFFICIAL_DOMAINS`，不從任何資料檔讀；要增減屬於改查證標準，先問使用者。

`rules.py verify` 的參數：

| 參數 | 說明 |
| :-- | :-- |
| `<規則名>`、`--value`、`--source-url`、`--date` | 必填。網址要是 https、主機名只有英數、點與連字號，而且屬於官方網域；查證日不能在未來 |
| `--effective-from`、`--effective-to` | 這個值適用的期間。沒寫起日當成查證那一年的 1 月 1 日；沒寫迄日到年底。只登記真的查過的年度；期間最晚到查證日下一年的年底，更晚的會被拒絕 |
| `--valid-until` | 只能比預設早 |
| `--basis` | `official`（預設，官方明文）或 `inferred`（依官方範例推論） |
| `--basis-note` | `inferred` 時必填：從哪個範例、怎麼推論 |

`inferred` 的規則照樣可以用，但用到它的每份文件（Markdown 與 HTML）都會多一行註記，`check` 的輸出也會提醒。
扣繳稅額尾數（`withholding_rounding`）的註記固定是「扣繳稅額尾數依官方範例推論採捨去，非明文；有尾數時請向扣繳單位或國稅局確認。」
（「捨去」兩個字跟著登記的值走）。

## 什麼時候會被擋（結束代碼 2）

每次使用都從頭重驗，不信檔案裡的任何旗標。用到的規則有任何一條符合下面情況，整份文件都不產出，並一次列出全部：

- 查證結果檔裡沒有這一條，或沒有任何一筆的適用期間涵蓋文件的給付日（開立日）。
- 內容雜湊對不上（不是 `verify` 寫的，或寫完被改過）。
- 數值不合型別或範圍（費率不在 0 到 1 之間、金額是負數或不是整數、進位方式不認得）。
- 查證日在今天之後，或有效期限超過「查證日起 180 天與當年底取較早」的上限。
- 今天已經超過有效期限。
- 來源網址不是官方網域。

雜湊防的是手滑與只改一半的修改；有人故意連雜湊一起重算，程式認不出數值是假的，只擋得住上面那些不合理的日期、範圍與網域。

有效期限的上限寫死在程式，`--valid-until` 只能往前縮。多數門檻每年調整，所以跨年一定會重查。
規則檢查用的是真正的今天。環境變數 `ADMIN_DOCS_TEST_TODAY` 只給測試換日期用：不能和 `--final` 一起用，
用了的草稿會印「測試用日期」的提醒，〈計算依據〉也會印出實際用的檢查日。

## 各種文件用到哪幾條

| 情況 | 規則 |
| :-- | :-- |
| 報價單、請款單，`tax_mode` 是 `none` | 不用任何規則 |
| 報價單、請款單，`exclusive` 或 `inclusive` | `business_tax_rate`、`business_tax_rounding` |
| 勞務報酬 9A | `withholding_rate_9a`、`withholding_min_tax`、`withholding_rounding` |
| 勞務報酬 9B | `withholding_rate_9b`、`withholding_min_tax`、`withholding_rounding` |
| 勞務報酬 50 | `withholding_rate_50_parttime`、`withholding_start_50_parttime`、`withholding_rounding` |
| 勞務報酬 92 | `withholding_rate_92`、`withholding_rounding` |
| 補充保費（`nhi.mode` 是 `auto`） | `nhi_supplement_rate`、`nhi_rounding`、`nhi_single_payment_cap`，加上 `nhi_start_9a`（9A、9B）或 `nhi_start_50_parttime`（50） |
| 合約 | 不用規則；帶 `--quote` 而報價單要算營業稅時，用報價單那兩條 |

## 程式怎麼算

- **營業稅（未稅）**：稅額＝未稅金額×稅率，照 `business_tax_rounding` 進位；合計＝未稅＋稅額。
- **營業稅（含稅）**：稅額＝含稅金額÷(1＋稅率)×稅率，進位到元；銷售額＝含稅金額−稅額，所以三個數一定加得起來。
- **扣繳（9A、9B）**：稅額＝給付總額×扣繳率，進位後若不超過 `withholding_min_tax`（含）就不扣。
- **扣繳（50）**：給付總額未達 `withholding_start_50_parttime` 不扣；達到（含）就是給付總額×扣繳率。
- **扣繳（92）**：給付總額×扣繳率。
- **補充保費**：單次給付未達起扣金額不扣；達到（含）就以給付金額（超過上限只算到上限）×費率。
- **實領**＝給付總額−扣繳稅額−補充保費。

查證時請一併確認上面「含不含等號」的寫法和官方規定一致；不一致就回報，這屬於要改程式的事，不是改數值能解決的。

## 規則檔沒有涵蓋的

遇到下面情況不要硬套，請使用者找會計師：

- 非境內居住者、外籍人士的扣繳。勞務報酬單每張都在〈計算依據〉寫明「以領款人是境內居住者計算」；輸入的 `payee.resident` 沒填只提醒，填 `false` 不計算。
- 每月固定薪資、有填免稅額申報表的薪資扣繳。
- 同一給付單位同一天給同一人多筆時要不要合併計算。
- 低收入戶、學生等補充保費的其他免扣身分（可以由使用者用 `nhi.mode: exempt` 加理由聲明，程式不判斷資格）。
- 稿費等所得的年度免稅額（那是年度申報的事，不影響這張單的扣繳計算）。
- 免稅、零稅率或非加值型的營業人。

## 統一編號檢查碼

八碼各乘權數 1、2、1、2、1、2、4、1，把每個乘積的十位與個位相加後加總；總和能被 5 整除就通過。
第七碼是 7 時，總和加 1 能被 5 整除也通過。這只代表號碼格式合理，不代表這家公司存在或名稱正確；本技能不連外查。
這個規則有先天的限制：把權數是 1 的那幾碼（例如首碼）加減 5，總和還是能被 5 整除，所以這種打錯抓不到。
統編對不對，最後要和對方給的資料或官方登記核對。

## 既有成品與檔名

- 要寫的檔已經存在：內容完全相同就不動；不同就把舊檔改名成 `<檔名>.before-<YYYYmmdd-HHMMSS>`（同一秒再遇到就加流水號），再寫新的，並印出改名後的路徑。
- 沒有合格編號的草稿，檔名是 `<種類>-draft-<對方名稱的安全化片段>-<文件日期>-<輸入內容的短雜湊>-草稿`。

## 自查清單（程式輸出的三種等級）

| 等級 | 例子 | 影響 |
| :-- | :-- | :-- |
| 錯誤 | 編號格式、日期先後顛倒、統編檢查碼、大寫金額或 `expected_total` 對不上、缺必填條款、分期加總不等於總額、和報價單的編號／買方／金額不一致（買方名稱的「（股）公司」當成「股份有限公司」，統編不同仍擋）、智財歸屬用肯定句寫了相反方向、工作範圍寫到個資卻選不接觸個資 | 一律不寫檔，結束代碼 1 |
| 待填 | 沒填的必填欄位、條款參數、匯款資訊 | 草稿照出並標記；`--final` 時擋下 |
| 提醒 | 品項金額有進位、日期離今天超過一年、簽約日晚於開始日、給付日早於勞務開始日、編號裡的日期和文件日期不同、自訂條款和已選條款主題重疊、智財歸屬句有條件或只講一部分或否定了所選方向、買方名稱用了簡寫、參數不是正數、違約金比例偏高（每日超過 1% 或上限超過 30%） | 只印出來，請使用者判斷 |

條款矛盾與個資的檢查是關鍵詞比對（清單在 `admin_docs.py` 的 `TOPIC_WORDS`、`PII_STRONG`、`PII_WEAK`），只能抓寫得直白的情況；
智財歸屬另外看方向（`IP_TO_A`、`IP_TO_B`）：肯定句才報錯，否定句與含「授權」「使用權」的句子不算，其餘列提醒。
同時跑好幾個 `rules.py verify` 會排隊寫入（鎖在查證結果檔所在的資料夾；檔案系統不支援鎖時照舊不鎖）。
違約金的門檻只是「比常見寫法高很多」的提醒線，不是法律上的上限。

勞務報酬單沒有扣的項目會寫「免扣」與原因（未達起扣金額、應扣稅額不超過免扣上限、扣繳率是 0、使用者聲明），不印「−0」。
〈計算依據〉的進位方式、費率與門檻用中文與百分比寫，並列出每條的適用期間。

## 測試

`python3 -m unittest discover -s tests`。測試用暫存的查證結果檔與亂編的費率（刻意和真實規定不同；來源網址是官方網域底下編出來的頁面，只當字串用），
不會動到技能裡的定義檔，也不會動到真正的私有查證結果檔，不連網。
AGENT_LAZYPACK_ADMIN_DOCS_REFERENCES_RULES_AND_CHECKS_MD_1C4E8B262E

# admin-docs/scripts/admin_docs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/scripts/admin_docs.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/scripts/admin_docs.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_ADMIN_DOCS_PY_439449B420'
#!/usr/bin/env python3
"""admin-docs：由 JSON 產出報價單、請款單、勞務報酬單、外包合約草稿（Markdown 與可列印的單檔 HTML）。

用法：
  admin_docs.py check <quote|invoice|labor|contract> <輸入.json> [選項]     只檢查，不寫檔
  admin_docs.py build <quote|invoice|labor|contract> <輸入.json> --out-dir 資料夾 [選項]
  admin_docs.py pdf-command <成品.html>                                     印出本機可用的轉 PDF 指令（不執行）

結束代碼：0 通過；1 輸入、參數或自查有錯，或 --final 時還有待填欄位；2 要用的規則還沒查證或已過期。
既有的成品不會被直接蓋掉：內容相同就不動，不同時先把舊檔改名成 <檔名>.before-<時間>。
輸入、輸出都只在本機；含個資的成品不要放進 repo，也不要上傳。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import calc  # noqa: E402
import rules as rules_mod  # noqa: E402

CLAUSES_FILE = SKILL / "assets" / "contract-clauses.json"
KNOWLEDGE = HERE.parents[2] / "knowledge"
DEFAULT_PROFILE = KNOWLEDGE / "admin-docs-profile.json"
DEFAULT_STYLE = KNOWLEDGE / "arry-personal-style.yaml"

PREFIX = {"quote": "Q", "invoice": "INV", "labor": "LR", "contract": "CT"}
TITLE = {"quote": "報價單", "invoice": "請款單", "labor": "勞務報酬單", "contract": "外包合約"}
CATEGORIES = {
    "9A": "執行業務所得（9A）",
    "9B": "稿費、版稅、演講鐘點費等（9B）",
    "50": "薪資所得（50，兼職或非固定薪資）",
    "92": "其他所得（92）",
}
# 各所得類別用到哪幾條規則。判斷這筆報酬屬於哪一類是使用者的事，程式不代為判定。
WITHHOLDING = {
    "9A": {"rate": "withholding_rate_9a", "min_tax": "withholding_min_tax"},
    "9B": {"rate": "withholding_rate_9b", "min_tax": "withholding_min_tax"},
    "50": {"rate": "withholding_rate_50_parttime", "start": "withholding_start_50_parttime"},
    "92": {"rate": "withholding_rate_92"},
}
NHI_START = {"9A": "nhi_start_9a", "9B": "nhi_start_9a", "50": "nhi_start_50_parttime"}
# 技能自己的預設樣式：黑白灰，適合列印。個人風格檔有定義時改用個人風格。
DEFAULT_COLORS = {"text": "black", "muted": "dimgray", "line": "silver", "accent": "black", "paper": "white"}
# 技能自己的預設字型順序。個人風格檔的 fonts.body.family 有定義時排到最前面，這一串留著當本機沒有那個字型時的退路。
DEFAULT_FONTS = ("Noto Sans TC", "PingFang TC", "Heiti TC", "Microsoft JhengHei")
STYLE_KEYS = {"text": "ink", "muted": "tea", "line": "sand", "accent": "persimmon-deep", "paper": "snow"}
LAWYER_NOTICE = "這是草稿，簽署前建議由律師審閱。條款是常見寫法的選項，不是法律意見。"
LAWYER_NOTICE_FINAL = "簽署前建議由律師審閱。條款是常見寫法的選項，不是法律意見。"
ROUNDING_TEXT = {"floor": "元以下捨去", "half_up": "四捨五入到元", "ceil": "元以下進位"}
# 條款參數的中文名稱：待填清單與提醒用這個，不印程式鍵名
PARAM_LABELS = {
    "scope_items": "工作項目", "quote_number": "報價單編號", "delivery_date": "交付日期", "delivery_method": "交付方式",
    "review_days": "驗收回覆的工作天數", "amount": "報酬金額", "tax_note": "金額的稅務說明", "pay_days": "付款天數",
    "milestone_text": "分期內容", "license_scope": "授權範圍", "license_term": "授權期間", "confidential_years": "保密年數",
    "revision_rounds": "修改次數", "hourly_rate": "每小時費率", "cure_days": "改正天數", "penalty_rate": "每日違約金比例",
    "penalty_cap": "違約金上限", "court": "管轄法院", "mediation_body": "調解機關",
}
POSITIVE_PARAMS = ("review_days", "pay_days", "cure_days", "revision_rounds", "confidential_years", "hourly_rate")
# 自訂條款和條款庫哪一條講同一件事，用這些詞判斷；只用來提醒人去看，不是法律判斷
TOPIC_WORDS = {
    "scope": ("工作範圍", "工作項目"), "delivery": ("驗收", "交付"), "payment": ("付款", "報酬", "款項", "尾款", "訂金"),
    "ip": ("著作", "智慧財產", "智財", "版權", "授權", "權利歸", "所有權"), "confidentiality": ("保密", "機密"),
    "personal_data": ("個資", "個人資料", "身分證"), "revisions": ("修改",), "delay_termination": ("違約金", "終止", "逾期", "解約"),
    "dispute": ("管轄", "準據法", "仲裁", "調解"),
}
# 智財歸屬的方向判斷（只看寫得直白的句子；拿不準的一律降成提醒，不擋）
_RIGHTS = r"(?:著作|智慧財產|智財|版權|所有權|權利)"
_ALL = r"(?:財產權|權)?(?:全部|全數|都|均|一律|統統|通通)?"
_IS = r"(?:財產權|權)?(?:還是|仍是|仍然是|都是|是|為)"
IP_TO_A = re.compile(r"(?:歸屬|歸|屬)(?:於|之)?[:：]?\s*甲方|(?:移轉|讓與|轉讓|讓渡)(?:給|予|與|於)?甲方|[為由]甲方(?:原始)?(?:所有|享有|擁有|取得)"
                     rf"|甲方(?:取得|享有|擁有)[^，,。；;]{{0,12}}{_RIGHTS}|甲方為[^，,。；;]{{0,12}}著作(?:財產權)?人"
                     rf"|{_RIGHTS}{_ALL}(?:給|給予)甲方|{_RIGHTS}{_IS}甲方的")
IP_TO_B = re.compile(r"(?:歸屬|歸|屬)(?:於|之)?[:：]?\s*乙方|[為由]乙方(?:原始)?(?:所有|享有|擁有|取得)"
                     rf"|乙方(?:仍)?(?:保留|保有|享有|擁有)[^，,。；;]{{0,12}}{_RIGHTS}|乙方為[^，,。；;]{{0,12}}著作(?:財產權)?人"
                     rf"|{_RIGHTS}{_ALL}(?:給|給予)乙方|{_RIGHTS}{_IS}乙方的")
# 「即使甲方付清，著作財產權亦不移轉」：沒有條件地說權利不會移轉，等於寫權利留在乙方
IP_NEVER_MOVES = re.compile(rf"(?:即使|縱使|縱然|就算|不論|無論)[^。；;]{{0,24}}{_RIGHTS}[^，,。；;]{{0,8}}(?:亦|也|仍|均|都)不(?:移轉|讓與|轉讓|讓渡)")
IP_NEGATION = re.compile(r"(?:不|非|未|無|毋|免)[^，,。；;、]{0,6}$")
IP_LICENSE_WORDS = ("授權", "使用權")
IP_CONDITION = re.compile(r"如果|如[甲乙經有未雙]|若|倘|另行|另以|另約|另訂|(?<!原)始(?:移轉|歸|屬|取得|生效)|方(?:得|始)|除非|但|惟|得請求|協議")
IP_OWN_STUFF = {  # 句子講的是某一方自己本來就有的東西，不是本案成果
    "甲方": re.compile(r"甲方(?:所|已|原|自行|事先)?(?:提供|交付|既有|原有|自有|自備|持有)"),
    "乙方": re.compile(r"乙方(?:於|在)?(?:本案(?:開始)?前|既有|原有|自有|原本|先前|原已|自行開發|簽約前)"),
}
IP_PARTIAL_WORDS = ("作品集", "展示", "署名", "原始檔", "原始設計檔", "部分", "以外", "除外")
PII_STRONG = ("身分證", "個人資料", "個資", "病歷", "護照號碼", "健保卡")
PII_WEAK = ("名單", "學員資料", "客戶資料", "通訊錄", "聯絡電話", "聯絡方式", "生日", "住址")
# 英文寫法拿不準（ID 也可能是商品編號），只提醒不擋
PII_WEAK_EN = re.compile(r"(?i)\b(?:id\s*(?:number|no\.?|card)|national\s*id|passport|personal\s*(?:data|information)|pii|"
                         r"date\s*of\s*birth|home\s*address)\b")
RESIDENT_NOTICE = "本工具只照境內居住者的規則計算；領款人不是境內居住者時，這份金額不能用，請會計師處理。"
TAX_NOTICE = "稅額與扣繳金額依規則檔的查證結果計算，正式使用前建議由會計師確認。"
PRIVACY_NOTICE = "本檔含個人資料，只放在本機，不上傳、不放進 repo；要交給其他 AI 前先去識別化。"
DRAFT_NOTICE = "草稿：尚未經本人確認，不可直接送出。"
TEST_TODAY_ENV = "ADMIN_DOCS_TEST_TODAY"  # 只給測試用：把「今天」換成指定日期；不能和 --final 一起用
TEST_TODAY_NOTICE = "測試用日期：這份是用指定的日期（不是真正的今天）檢查規則有效期，不可當成品。"
PLACEHOLDER_WORDS = ("TBD", "TODO", "待填", "待確認", "待補")


class InputError(ValueError):
    pass


class Report:
    """收集自查結果。error 一律擋；pending 在 --final 才擋；warn 只提醒。"""

    def __init__(self):
        self.errors, self.pending, self.warns = [], [], []
        self.markers = set()  # 程式自己產生的待填標記；使用者自己打的同樣字樣不算在內

    def todo(self, label: str) -> str:
        if label not in self.pending:
            self.pending.append(label)
        marker = f"【待填：{label}】"
        self.markers.add(marker)
        return marker


def text_of(value, label: str = "欄位") -> str:
    if isinstance(value, (dict, list)):
        raise InputError(f"{label} 要填文字或數字，收到的是清單或物件")  # 不把內容印出來，裡面可能有個資
    return "" if value is None else str(value).strip()


def as_dict(value, label: str) -> dict:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise InputError(f"{label} 要是物件（用大括號包住各欄位），收到的是 {type(value).__name__}")
    return value


def as_list(value, label: str) -> list:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        raise InputError(f"{label} 要是清單，裡面每一筆是物件")
    return value


def field(rep: Report, source: dict, key: str, label: str, required: bool = True) -> str:
    value = text_of((source or {}).get(key), label)
    if value:
        return value
    return rep.todo(label) if required else ""


def scan_placeholders(rep: Report, value, where: str = "") -> None:
    """使用者自己在輸入裡打的待填字樣也算待填，--final 時一樣擋。"""
    if isinstance(value, dict):
        for key, inner in value.items():
            scan_placeholders(rep, inner, f"{where}.{key}" if where else str(key))
    elif isinstance(value, list):
        for idx, inner in enumerate(value, 1):
            scan_placeholders(rep, inner, f"{where}[{idx}]")
    elif isinstance(value, str):
        text = value.strip()
        if "【待填" in text or "＿＿" in text or "____" in text or text.upper() in PLACEHOLDER_WORDS:
            rep.pending.append(f"輸入欄位 {where} 還是待填字樣")


def parse_date(rep: Report, value, label: str, required: bool = True):
    raw = text_of(value, label)
    if not raw:
        if required:
            rep.todo(label)
        return None
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw):
            raise ValueError(raw)
        return dt.date.fromisoformat(raw)
    except ValueError:
        rep.errors.append(f"{label} 要寫成 YYYY-MM-DD（半形數字，而且是存在的日期），收到「{raw[:20]}」")
        return None


def show_date(rep: Report, value, label: str) -> str:
    return value.isoformat() if value else f"【待填：{label}】"


def check_number(rep: Report, kind: str, data: dict) -> str:
    number = text_of(data.get("number"), "文件編號")
    if not number:
        return rep.todo("文件編號")
    match = re.fullmatch(rf"{PREFIX[kind]}-([0-9]{{8}})-([0-9]{{2}})", number)
    if not match:
        rep.errors.append(f"文件編號「{number}」不合規則：{PREFIX[kind]}-YYYYMMDD-兩位流水號，例如 {PREFIX[kind]}-20270105-01")
        return number
    try:
        dt.datetime.strptime(match.group(1), "%Y%m%d")
    except ValueError:
        rep.errors.append(f"文件編號「{number}」裡的日期不存在")
    return number


def check_number_date(rep: Report, number: str, date, label: str) -> None:
    match = re.fullmatch(r"[A-Z]+-([0-9]{8})-[0-9]{2}", number)
    if match and date and match.group(1) != date.strftime("%Y%m%d"):
        rep.warns.append(f"文件編號裡的日期（{match.group(1)}）和{label}（{date.isoformat()}）不一致，請確認哪一個才對")


def rule_date(value, label: str, why: str) -> dt.date:
    """選規則要用的那一天（給付日或開立日）。沒填或格式不對就不能算。"""
    raw = text_of(value, label)
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw):
        raise InputError(f"要先填{label}（YYYY-MM-DD）才能算：{why}")
    try:
        return dt.date.fromisoformat(raw)
    except ValueError:
        raise InputError(f"{label}不是存在的日期：{raw}")


def check_ubn(rep: Report, ubn: str, who: str) -> None:
    if ubn and ubn not in rep.markers and not calc.ubn_valid(ubn):
        rep.errors.append(f"{who}的統一編號「{ubn[:12]}」不是 8 碼半形數字或檢查碼不對（只驗格式，不連外查）")


def load_json(path, what: str) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"), parse_float=Decimal)
    except FileNotFoundError:
        raise InputError(f"找不到{what}：{path}")
    except json.JSONDecodeError as exc:
        raise InputError(f"{what}不是合法的 JSON：{path}（{exc}）")
    if not isinstance(data, dict):
        raise InputError(f"{what}最外層要是物件：{path}")
    return data


def load_profile(args) -> dict:
    if args.no_profile:
        return {}
    path = Path(args.profile) if args.profile else DEFAULT_PROFILE
    if not path.is_file():
        if args.profile:
            raise InputError(f"找不到設定檔：{path}")
        return {}
    profile = load_json(path, "設定檔")
    as_dict(profile.get("self"), "設定檔的 self")
    as_dict(profile.get("bank"), "設定檔的 bank")
    return profile


def merged(own, fallback, label: str = "欄位") -> dict:
    """輸入裡有寫的優先，沒寫的才用設定檔。"""
    out = dict(as_dict(fallback, label))
    out.update({k: v for k, v in as_dict(own, label).items() if text_of(v, f"{label}.{k}")})
    return out


def party_rows(rep: Report, party: dict, who: str, need_ubn: bool = False) -> list:
    name = field(rep, party, "name", f"{who}名稱")
    ubn = field(rep, party, "ubn", f"{who}統一編號", required=need_ubn)
    check_ubn(rep, ubn, who)
    rows = [("名稱", name)]
    for key, label in (("ubn", "統一編號"), ("representative", "代表人"), ("contact", "聯絡人"),
                       ("phone", "電話"), ("email", "Email"), ("address", "地址")):
        value = ubn if key == "ubn" else text_of(party.get(key), f"{who}{label}")
        if value:
            rows.append((label, value))
    return rows


def bank_rows(rep: Report, bank: dict) -> list:
    return [(label, field(rep, bank, key, f"匯款資訊：{label}"))
            for key, label in (("bank_name", "銀行"), ("branch", "分行"), ("account_name", "戶名"), ("account_number", "帳號"))]


def rule_value_text(rule: dict) -> str:
    """規則的值印成人看得懂的樣子：進位方式用中文、費率用百分比、金額加千分位。"""
    if rule["kind"] == "rounding":
        return ROUNDING_TEXT.get(rule["value"], rule["value"])
    number = Decimal(rule["value"])
    if rule["kind"] == "rate":
        return f"{(number * 100).normalize():f}%"
    return f"{calc.fmt(number)} 元"


def rules_used(ctx, names: list, on: dt.date, on_label: str) -> list:
    out = [f"規則適用日（{on_label}）：{on.isoformat()}；規則檢查日：{ctx.today.isoformat()}"]
    for name in names:
        rule = rules_mod.describe(ctx.rules, name, ctx.today, on)
        basis = "，依官方範例推論、非明文" if rule["basis"] == "inferred" else ""
        out.append(f"{rule['label']}：{rule_value_text(rule)}（適用 {rule['span']}；{rule['source_agency']}，{rule['source_url']}，"
                   f"查證日 {rule['verified_on']}，查證有效到 {rule['valid_until']}{basis}）")
    return out


def rule_notices(ctx, rep: Report, names: list, on: dt.date) -> list:
    """用到規則的文件要印的提醒：會計師確認、推論而來的規則。"""
    notes = rules_mod.inferred_notes(ctx.rules, names, ctx.today, on)
    rep.warns.extend(notes)
    return [TAX_NOTICE] + notes


def check_words(rep: Report, data: dict, total: Decimal) -> str:
    words = calc.amount_in_words(total)
    given = text_of(data.get("amount_in_words"))
    if given:
        try:
            if calc.words_to_amount(given) != int(total):
                rep.errors.append(f"輸入的大寫金額「{given}」和數字 {calc.fmt(total)} 不一致")
        except calc.CalcError as exc:
            rep.errors.append(f"輸入的大寫金額讀不懂：{exc}")
    if calc.words_to_amount(words) != int(total):
        rep.errors.append("程式產生的大寫金額和數字不一致，請回報這個錯誤")
    return words


def check_expected(rep: Report, data: dict, total: Decimal) -> None:
    if data.get("expected_total") is not None:
        expected = calc.to_decimal(data["expected_total"], "expected_total")
        if expected != total:
            rep.errors.append(f"算出來的合計是 {calc.fmt(total)}，和輸入的 expected_total {calc.fmt(expected)} 不一致")


# ── 報價單與請款單 ────────────────────────────────────────

def compute_sales(data: dict, ctx) -> dict:
    """品項、折讓與營業稅。quote 與 invoice 共用，合約比對金額時也用這個。"""
    rows, subtotal, notes = calc.line_items(data.get("items"))
    discount = calc.to_decimal(data.get("discount", 0), "discount")
    if discount != discount.to_integral_value():
        raise InputError("discount（折讓）要是整數元")
    tax_mode = text_of(data.get("tax_mode"))
    if tax_mode not in ("none", "exclusive", "inclusive"):
        raise InputError("tax_mode 必填，只能是 none（不加營業稅）、exclusive（品項未稅）、inclusive（品項含稅）")
    used, rate, rounding, on = [], None, None, None
    if tax_mode != "none":
        used = ["business_tax_rate", "business_tax_rounding"]
        on = rule_date(data.get("date"), "開立日期 date", "營業稅用開立日那一年適用的稅率")
        got = rules_mod.require(ctx.rules, used, ctx.today, on)
        rate, rounding = got["business_tax_rate"], got["business_tax_rounding"]
    sums = calc.totals(subtotal, discount, tax_mode, rate, rounding)
    if sum(r["amount"] for r in rows) != subtotal or sums["net"] + sums["tax"] != sums["total"]:
        raise InputError("金額加總對不起來，請回報這個錯誤")
    return {"rows": rows, "subtotal": subtotal, "discount": discount, "tax_mode": tax_mode,
            "notes": notes, "used": used, "on": on, **sums}


def build_sales(kind: str, data: dict, ctx, rep: Report) -> dict:
    sales = compute_sales(data, ctx)
    rep.warns.extend(sales["notes"])
    number = check_number(rep, kind, data)
    date = parse_date(rep, data.get("date"), "日期")
    seller = merged(data.get("seller"), ctx.profile.get("self"), "seller")
    buyer = as_dict(data.get("buyer"), "buyer")
    check_number_date(rep, number, date, "文件日期")
    meta = [("編號", number), ("日期", show_date(rep, date, "日期"))]
    if kind == "quote":
        until = parse_date(rep, data.get("valid_until"), "報價有效期限")
        if date and until and until < date:
            rep.errors.append("報價有效期限早於報價日期")
        meta.append(("報價有效期限", show_date(rep, until, "報價有效期限")))
    else:
        due = parse_date(rep, data.get("due_date"), "付款期限")
        if date and due and due < date:
            rep.errors.append("付款期限早於請款日期")
        meta.append(("付款期限", show_date(rep, due, "付款期限")))
        if text_of(data.get("quote_number"), "quote_number"):
            meta.append(("對應報價單", text_of(data["quote_number"])))
    if date and abs((date - ctx.today).days) > 366:
        rep.warns.append(f"日期 {date} 離今天超過一年，請確認沒有打錯年份")
    words = check_words(rep, data, sales["total"])
    check_expected(rep, data, sales["total"])
    mode_label = {"none": "不另加營業稅", "exclusive": "品項為未稅價", "inclusive": "品項為含稅價"}[sales["tax_mode"]]
    table = [[str(i), r["name"] + (f"（{r['desc']}）" if r["desc"] else ""), calc.fmt(r["qty"]) + r["unit"],
              calc.fmt(r["unit_price"]), calc.fmt(r["amount"])] for i, r in enumerate(sales["rows"], 1)]
    sums = [("小計", calc.fmt(sales["subtotal"]))]
    if sales["discount"]:
        sums.append(("折讓", "−" + calc.fmt(sales["discount"])))
    if sales["tax_mode"] != "none":
        sums += [("未稅金額", calc.fmt(sales["net"])), ("營業稅", calc.fmt(sales["tax"]))]
    sums += [(f"合計（新臺幣，{mode_label}）", calc.fmt(sales["total"])), ("大寫金額", words)]
    sections = [("付款條件", [field(rep, data, "payment_terms", "付款條件")])]
    if text_of(data.get("notes"), "notes"):
        sections.append(("備註", [text_of(data["notes"])]))
    notices = []
    if sales["used"]:
        notices = rule_notices(ctx, rep, sales["used"], sales["on"])
        sections.append(("計算依據", rules_used(ctx, sales["used"], sales["on"], "開立日")))
    return {
        "kind": kind, "title": TITLE[kind], "number": number, "notices": notices, "meta": meta,
        "parties": [("報價方" if kind == "quote" else "請款方", party_rows(rep, seller, "我方", sales["tax_mode"] != "none")),
                    ("客戶", party_rows(rep, buyer, "客戶"))],
        "table": (["#", "品項", "數量", "單價", "金額"], table), "sums": sums,
        "pairs": [("匯款資訊", bank_rows(rep, merged(data.get("bank"), ctx.profile.get("bank"), "bank")))],
        "sections": sections, "sign": ["報價方", "客戶確認"] if kind == "quote" else [], "total": sales["total"],
        "counterparty": text_of(buyer.get("name"), "buyer.name"), "date": date,
    }


# ── 勞務報酬單 ────────────────────────────────────────────

def check_resident(data: dict, ctx, rep: Report) -> None:
    """規則檔只涵蓋境內居住者。沒寫就提醒；寫了不是就停，不照居住者的算法出一份看起來正常的單。"""
    resident = as_dict(data.get("payee"), "payee").get("resident")
    if resident is None and (text_of(data.get("self_role")) or "payee") == "payee":
        resident = as_dict(ctx.profile.get("self"), "設定檔的 self").get("resident")
    if resident is False:
        raise InputError("payee.resident 是 false：非境內居住者的扣繳不在規則檔範圍，本工具不計算，請會計師處理")
    if resident is None:
        rep.warns.append("沒有填 payee.resident（領款人是不是境內居住者）：" + RESIDENT_NOTICE)
    elif resident is not True:
        raise InputError("payee.resident 只能填 true 或 false（不加引號）")


def build_labor(data: dict, ctx, rep: Report) -> dict:
    check_resident(data, ctx, rep)
    category = text_of(data.get("income_category"))
    if category not in CATEGORIES:
        raise InputError(f"income_category 必填，由使用者選：{'、'.join(CATEGORIES)}。程式不代為判定所得類別。")
    gross = calc.to_decimal(data.get("gross"), "給付總額 gross")
    if gross <= 0 or gross != gross.to_integral_value():
        raise InputError("給付總額要是大於 0 的整數元")
    nhi = as_dict(data.get("nhi"), "nhi")
    nhi_mode = text_of(nhi.get("mode"), "nhi.mode") or "auto"
    if nhi_mode not in ("auto", "exempt"):
        raise InputError("nhi.mode 只能是 auto（照規則計算）或 exempt（使用者聲明免扣，要寫 reason）")
    if nhi_mode == "exempt" and not text_of(nhi.get("reason"), "nhi.reason"):
        raise InputError("nhi.mode 是 exempt 時要寫 nhi.reason（例如領款人在職業工會投保，已提供證明）")
    if nhi_mode == "auto" and category not in NHI_START:
        raise InputError(f"{CATEGORIES[category]}是否要扣補充保費，本技能不代為判斷；請確認後把 nhi.mode 設成 exempt 並寫明 reason")
    spec = WITHHOLDING[category]
    names = [spec["rate"], "withholding_rounding"] + [spec[k] for k in ("min_tax", "start") if k in spec]
    if nhi_mode == "auto":
        names += ["nhi_supplement_rate", "nhi_rounding", "nhi_single_payment_cap", NHI_START[category]]
    on = rule_date(data.get("payment_date"), "給付日期 payment_date", "扣繳與補充保費用給付日那一年適用的費率與門檻")
    got = rules_mod.require(ctx.rules, names, ctx.today, on)
    tax = calc.labor_deductions(gross, rate=got[spec["rate"]], tax_rounding=got["withholding_rounding"],
                                min_tax=got.get(spec.get("min_tax")), start_amount=got.get(spec.get("start")))
    fee = Decimal("0")
    if nhi_mode == "auto":
        fee = calc.nhi_supplement(gross, rate=got["nhi_supplement_rate"], rounding=got["nhi_rounding"],
                                  start_amount=got[NHI_START[category]], cap=got["nhi_single_payment_cap"])
    net = gross - tax - fee
    if net < 0 or net + tax + fee != gross:
        raise InputError("實領金額對不起來，請回報這個錯誤")
    number = check_number(rep, "labor", data)
    date = parse_date(rep, data.get("date"), "填單日期")
    check_number_date(rep, number, date, "填單日期")
    # 沒扣的時候寫出是依哪一條免扣，不印「−0」
    tax_text, fee_text = "−" + calc.fmt(tax), "−" + calc.fmt(fee)
    if tax == 0:
        raw_tax = calc.round_money(gross * got[spec["rate"]], got["withholding_rounding"])
        if "start" in spec and gross < got[spec["start"]]:
            tax_text = f"免扣（給付未達起扣金額 {calc.fmt(got[spec['start']])} 元）"
        elif got[spec["rate"]] == 0:
            tax_text = "免扣（這一類所得的扣繳率是 0；給付單位仍要列單申報）"
        elif "min_tax" in spec:
            tax_text = f"免扣（應扣稅額 {calc.fmt(raw_tax)} 元，不超過 {calc.fmt(got[spec['min_tax']])} 元）"
    if nhi_mode == "exempt":
        fee_text = f"免扣（使用者聲明：{text_of(nhi.get('reason'))}）"
    elif fee == 0:
        fee_text = f"免扣（單次給付未達 {calc.fmt(got[NHI_START[category]])} 元）"
    pay_date = parse_date(rep, data.get("payment_date"), "給付日期")
    period = as_dict(data.get("service_period"), "service_period")
    start = parse_date(rep, period.get("start"), "勞務期間起日")
    end = parse_date(rep, period.get("end"), "勞務期間迄日")
    if start and end and start > end:
        rep.errors.append("勞務期間的起日晚於迄日")
    if pay_date and start and pay_date < start:
        rep.warns.append("給付日期早於勞務開始日，請確認是不是預付")
    role = text_of(data.get("self_role")) or "payee"
    if role not in ("payee", "payer"):
        raise InputError("self_role 只能是 payee（我是領款人）或 payer（我是給付單位）")
    me = ctx.profile.get("self")
    payer = merged(data.get("payer"), me if role == "payer" else None, "payer")
    payee = merged(data.get("payee"), me if role == "payee" else None, "payee")
    raw_id = field(rep, payee, "id_number", "領款人身分證字號")
    if raw_id in rep.markers:
        shown_id = raw_id
    elif ctx.show_full_id:
        shown_id = raw_id
    else:
        shown_id = calc.mask_id(raw_id) + "（已遮罩）"
    payee_rows = [("姓名", field(rep, payee, "name", "領款人姓名")), ("身分證字號", shown_id),
                  ("戶籍地址", field(rep, payee, "address", "領款人戶籍地址"))]
    if text_of(payee.get("phone"), "payee.phone"):
        payee_rows.append(("電話", text_of(payee["phone"])))
    words = check_words(rep, data, net)
    check_expected(rep, data, net)
    return {
        "kind": "labor", "title": TITLE["labor"], "number": number,
        "notices": [PRIVACY_NOTICE] + rule_notices(ctx, rep, names, on),
        "meta": [("編號", number), ("填單日期", show_date(rep, date, "填單日期")),
                 ("給付日期", show_date(rep, pay_date, "給付日期")),
                 ("勞務內容", field(rep, data, "service", "勞務內容")),
                 ("勞務期間", f"{show_date(rep, start, '勞務期間起日')} 至 {show_date(rep, end, '勞務期間迄日')}"),
                 ("所得類別（使用者選定）", CATEGORIES[category])],
        "parties": [("給付單位", party_rows(rep, payer, "給付單位")), ("領款人", payee_rows)],
        "table": None,
        "sums": [("給付總額", calc.fmt(gross)), ("代扣所得稅", tax_text), ("二代健保補充保費", fee_text),
                 ("實領金額（新臺幣）", calc.fmt(net)), ("大寫金額", words)],
        "pairs": [("匯款資訊", bank_rows(rep, merged(data.get("bank"), ctx.profile.get("bank") if role == "payee" else None, "bank")))],
        "sections": [("計算依據", ["以領款人是境內居住者計算。"] + rules_used(ctx, names, on, "給付日"))],
        "sign": ["領款人簽名"], "total": net,
        "total_label": f"實領 {calc.fmt(net)}（給付總額 {calc.fmt(gross)}）",
        "has_full_id": ctx.show_full_id and raw_id not in rep.markers,
        "counterparty": text_of((payer if role == "payee" else payee).get("name"), "name"), "date": date,
    }


# ── 外包合約草稿 ──────────────────────────────────────────

def fill(rep: Report, template: str, params: dict, title: str) -> str:
    def repl(match):
        key = match.group(1)
        value = text_of(params.get(key), f"{title}：{PARAM_LABELS.get(key, key)}")
        return value if value else rep.todo(f"{title}：{PARAM_LABELS.get(key, key)}")
    return re.sub(r"\{(\w+)\}", repl, template)


_CN_DIGITS = {ch: i for i, ch in enumerate("零一二三四五六七八九")}
_CN_DIGITS.update({"兩": 2, "壹": 1, "貳": 2, "參": 3, "肆": 4, "伍": 5, "陸": 6, "柒": 7, "捌": 8, "玖": 9})


def _small_number(text: str):
    """讀阿拉伯數字，或一千以內的國字數字；讀不出來回 None。"""
    match = re.match(r"-?[0-9]+(\.[0-9]+)?", text.replace(",", ""))
    if match:
        return Decimal(match.group(0))
    total = digit = 0
    seen = False
    for ch in text:
        if ch in _CN_DIGITS:
            digit, seen = _CN_DIGITS[ch], True
        elif ch in "十拾百佰":
            total += (digit or 1) * (10 if ch in "十拾" else 100)
            digit, seen = 0, True
        else:
            break
    return Decimal(total + digit) if seen else None


def percent_of(text: str):
    """把「50%」「百分之五」「千分之一」讀成百分比的數字；讀不出來回 None。"""
    text = "".join(str(text).split())
    match = re.search(r"(-?[0-9]+(?:\.[0-9]+)?)[%％]", text)
    if match:
        return Decimal(match.group(1))
    for word, scale in (("百分之", 1), ("千分之", 10), ("萬分之", 100)):
        if word in text:
            number = _small_number(text.split(word, 1)[1])
            return None if number is None else number / scale
    return None


def check_params(rep: Report, title: str, params: dict) -> None:
    """條款參數的合理性只提醒、不擋：這些數字怎樣算合理是雙方的事，但明顯奇怪的要有人看一眼。"""
    for key, raw in params.items():
        value, label = text_of(raw, f"{title}：{PARAM_LABELS.get(key, key)}"), PARAM_LABELS.get(key, key)
        if not value:
            continue
        number = _small_number(value)
        if key in POSITIVE_PARAMS and number is not None and number <= 0:
            rep.warns.append(f"「{title}」的{label}寫的是「{value}」（不是正數），請確認")
        if key == "penalty_rate":
            pct = percent_of(value)
            if pct is not None and (pct <= 0 or pct > 1):
                rep.warns.append(f"「{title}」的{label}寫的是「{value}」（每天 {pct.normalize():f}%），比常見的寫法高很多或不是正數，請確認")
        if key == "penalty_cap":
            pct = percent_of(value)
            if pct is not None and (pct <= 0 or pct > 30):
                rep.warns.append(f"「{title}」的{label}寫的是「{value}」（{pct.normalize():f}%），比常見的寫法高很多或不是正數，請確認")


def plain_name(name: str) -> str:
    """名稱比對用：全形轉半形、去空白。不動其他字。"""
    return "".join(unicodedata.normalize("NFKC", name).split())


def full_company_name(name: str) -> str:
    """把常見的公司種類簡寫展開：「（股）公司」→「股份有限公司」、「（有）公司」→「有限公司」。只認這兩種。"""
    return plain_name(name).replace("(股)公司", "股份有限公司").replace("(有)公司", "有限公司")


def same_name(a: str, b: str) -> bool:
    return full_company_name(a) == full_company_name(b)


def check_against_quote(rep: Report, ctx, amount: Decimal, party_a: dict, referenced: list) -> None:
    """合約和 --quote 那份報價單要對得起來：編號、買方名稱與統編、金額。"""
    quote = ctx.quote
    quote_total = compute_sales(quote, ctx)["total"]
    if quote_total != amount:
        rep.errors.append(f"合約金額 {calc.fmt(amount)} 和報價單合計 {calc.fmt(quote_total)} 不一致")
    number = text_of(quote.get("number"), "報價單編號")
    for cited in referenced:
        if cited and number and cited != number:
            rep.errors.append(f"合約引用的報價單編號「{cited}」和 --quote 那份報價單的編號「{number}」不一致")
        elif cited and not number:
            rep.warns.append(f"合約引用報價單「{cited}」，但 --quote 那份報價單還沒有編號，沒辦法核對")
    if not any(referenced):
        rep.warns.append(f"合約裡沒有寫引用哪一份報價單；--quote 那份是「{number or '未編號'}」，只核對了金額與買方")
    buyer = as_dict(quote.get("buyer"), "報價單的 buyer")
    buyer_name, a_name = text_of(buyer.get("name"), "報價單買方名稱"), text_of(party_a.get("name"), "甲方名稱")
    if buyer_name and a_name and not same_name(buyer_name, a_name):
        rep.errors.append(f"報價單的買方「{buyer_name}」和合約的甲方「{a_name}」不是同一個名稱")
    elif buyer_name and a_name and "".join(buyer_name.split()) != "".join(a_name.split()):
        rep.warns.append(f"報價單的買方「{buyer_name}」和合約的甲方「{a_name}」寫法不同（當成同一家的簡寫）；合約請用登記的全名")
    buyer_ubn, a_ubn = text_of(buyer.get("ubn"), "報價單買方統編"), text_of(party_a.get("ubn"), "甲方統編")
    if buyer_ubn and a_ubn and buyer_ubn != a_ubn:
        rep.errors.append(f"報價單買方的統一編號「{buyer_ubn[:12]}」和合約甲方的「{a_ubn[:12]}」不一致")
    elif bool(buyer_ubn) != bool(a_ubn):
        rep.warns.append("報價單買方與合約甲方只有一邊寫了統一編號，沒辦法核對是不是同一家")


def ip_stance(text: str) -> dict:
    """一段條款文字對「本案成果的權利歸誰」寫了什麼。回傳 {"sure": 甲方／乙方的集合, "unsure": 同上, "denied": 同上}。

    sure：肯定句、沒有條件、不是講某一方自己原有的東西、也不是授權句。
    denied：否定句（「不歸甲方」）。unsure：有條件、只講一部分、或講的是某一方原有的素材。
    """
    found = {"sure": set(), "unsure": set(), "denied": set()}
    for sentence in re.split(r"[。；;！!？?\n]", unicodedata.normalize("NFKC", text)):
        if IP_NEVER_MOVES.search(sentence) and not any(w in sentence for w in IP_LICENSE_WORDS + IP_PARTIAL_WORDS):
            found["sure"].add("乙方")
        for part in re.split(r"[，,]", sentence):
            for party, pattern in (("甲方", IP_TO_A), ("乙方", IP_TO_B)):
                for match in pattern.finditer(part):
                    before = part[:match.start()]
                    if before.endswith("專"):  # 「專屬於甲方」講的是授權種類
                        continue
                    if any(w in part for w in IP_LICENSE_WORDS):
                        continue  # 授權句不是歸屬句
                    if IP_NEGATION.search(before):
                        found["denied"].add(party)
                    elif (IP_OWN_STUFF[party].search(sentence) or IP_CONDITION.search(sentence)
                          or any(w in sentence for w in IP_PARTIAL_WORDS)):
                        found["unsure"].add(party)
                    else:
                        found["sure"].add(party)
    return found


def check_ip_conflicts(rep: Report, library: list, chosen: dict, picked: dict, extras: list) -> None:
    """智財歸屬：兩條都寫得肯定而且方向相反才報錯；否定句與授權句不算；其餘拿不準的列成提醒。"""
    clause = next((c for c in library if c["key"] == "ip"), None)
    option, base = str(picked.get("ip", "")), None  # base：（歸誰, 怎麼稱呼那一條）
    if option == "license":
        base = ("乙方", "智財條款選的是「權利留在乙方、授權甲方使用」")
    elif option.startswith("assign"):
        base = ("甲方", "智財條款選的是「付清後權利移轉給甲方」")
    elif clause and "ip" in chosen and text_of(chosen["ip"].get("custom")):
        own = ip_stance(text_of(chosen["ip"]["custom"]))
        if len(own["sure"]) == 1 and not own["unsure"] and not own["denied"]:
            base = (next(iter(own["sure"])), f"自訂的「{clause['title']}」寫權利歸{next(iter(own['sure']))}")
    if base is None:
        return
    owner, base_text = base
    other = "甲方" if owner == "乙方" else "乙方"
    for title, body in extras:
        text = title + body
        if not any(w in text for w in TOPIC_WORDS["ip"] + ("權利", "著作人")):
            continue
        stance = ip_stance(text)
        if other in stance["sure"] and owner not in stance["sure"]:
            rep.errors.append(f"{base_text}，自訂條款「{title}」卻寫權利歸{other}，兩條互相矛盾；請只留一種")
        elif other in stance["sure"] or other in stance["unsure"]:
            rep.warns.append(f"{base_text}，自訂條款「{title}」有一部分寫權利歸{other}（有條件、只講一部分，或講的是{other}原有的東西）；"
                             "程式判斷不了算不算矛盾，請逐句確認")
        elif owner in stance["denied"]:
            rep.warns.append(f"{base_text}，自訂條款「{title}」卻寫不歸{owner}或不移轉給{owner}；可能互相矛盾，請確認")


def check_clause_conflicts(rep: Report, library: list, chosen: dict, picked: dict, scope_text: str) -> None:
    """條款之間的矛盾：拿得準的報錯，拿不準的提醒；自訂條款和已選條款主題重疊時一律列出來請人確認。"""
    titles = {c["key"]: c["title"] for c in library}
    extras = [(text_of(e.get("title"), "自訂條款標題") or "（沒有標題）", text_of(e.get("custom"), "自訂條款內容"))
              for key, e in chosen.items() if key not in titles]
    for title, body in extras:
        text = title + body
        for key, words in TOPIC_WORDS.items():
            if key in chosen and any(w in text for w in words):
                rep.warns.append(f"自訂條款「{title}」和「{titles[key]}」講的是同一件事，兩條都會印在合約上；請確認沒有互相矛盾")
    check_ip_conflicts(rep, library, chosen, picked, extras)
    if picked.get("personal_data") == "none_expected":
        squeezed = re.sub(r"\s+", "", scope_text)  # 「身 分 證」這種字間有空白（含全形空白）的寫法一樣算
        strong = [w for w in PII_STRONG if w in squeezed]
        weak = [w for w in PII_WEAK if w in squeezed] + sorted({m.group(0) for m in PII_WEAK_EN.finditer(scope_text)})
        if strong:
            rep.errors.append(f"工作範圍提到「{'、'.join(strong)}」，個資條款卻選了「預計不會接觸個資」；請改選「會接觸個資」或修改工作範圍")
        elif weak:
            rep.warns.append(f"工作範圍提到「{'、'.join(weak)}」，可能會接觸個人資料；個資條款選的是「預計不會接觸個資」，請確認")


def build_contract(data: dict, ctx, rep: Report) -> dict:
    library = load_json(CLAUSES_FILE, "條款庫")["clauses"]
    number = check_number(rep, "contract", data)
    date = parse_date(rep, data.get("date"), "簽約日期")
    start = parse_date(rep, data.get("start_date"), "開始日期")
    end = parse_date(rep, data.get("end_date"), "完成日期")
    if start and end and start > end:
        rep.errors.append("開始日期晚於完成日期")
    if date and start and date > start:
        rep.warns.append("簽約日期晚於開始日期，請確認是不是補簽")
    check_number_date(rep, number, date, "簽約日期")
    amount = calc.to_decimal(data.get("amount"), "合約金額 amount")
    if amount <= 0 or amount != amount.to_integral_value():
        raise InputError("合約金額要是大於 0 的整數元")
    milestones, lines, paid = as_list(data.get("milestones"), "milestones"), [], Decimal("0")
    for idx, stage in enumerate(milestones, 1):
        part = calc.to_decimal(stage.get("amount"), f"第 {idx} 期金額")
        due = parse_date(rep, stage.get("due"), f"第 {idx} 期日期", required=False)
        if due and date and due < date:
            rep.errors.append(f"第 {idx} 期的日期早於簽約日期")
        if due and end and (due - end).days > 180:
            rep.warns.append(f"第 {idx} 期的日期比完成日期晚超過 180 天，請確認")
        paid += part
        lines.append(f"第 {idx} 期（{text_of(stage.get('name')) or rep.todo(f'第 {idx} 期名稱')}"
                     f"{'，' + due.isoformat() if due else ''}）新臺幣 {calc.fmt(part)} 元")
    if milestones and paid != amount:
        rep.errors.append(f"各期金額加總 {calc.fmt(paid)} 和合約金額 {calc.fmt(amount)} 不一致")
    words = check_words(rep, data, amount)
    shared = {"amount": calc.fmt(amount), "tax_note": text_of(data.get("tax_note")),
              "milestone_text": "；".join(lines), "delivery_date": end.isoformat() if end else ""}
    chosen = {}
    for entry in as_list(data.get("clauses"), "clauses"):
        if not isinstance(entry.get("key"), str) or not entry["key"].strip():
            raise InputError("clauses 的每一筆都要有 key")
        if entry["key"] in chosen:
            raise InputError(f"條款 {entry['key']} 重複了")
        chosen[entry["key"]] = entry
    known = {c["key"] for c in library}
    for key in chosen:
        if key not in known and not text_of(chosen[key].get("custom")):
            raise InputError(f"條款庫沒有 {key}；自訂條款要寫 title 與 custom")
    sections, picked, referenced = [], {}, [text_of(data.get("quote_number"), "quote_number")]
    scope_text = text_of(data.get("project"), "專案名稱")
    for clause in library:
        entry = chosen.get(clause["key"])
        if entry is None:
            if clause["required"]:
                rep.errors.append(f"缺少必填條款：{clause['title']}（{clause['key']}）")
            continue
        if text_of(entry.get("custom")):
            body = [line.strip() for line in text_of(entry["custom"]).splitlines() if line.strip()]  # 自訂條款的換行保留成分段
            if clause["key"] == "scope":
                scope_text += " ".join(body)
        else:
            option = next((o for o in clause["options"] if o["id"] == text_of(entry.get("option"))), None)
            if option is None:
                ids = "、".join(f"{o['id']}（{o['label']}）" for o in clause["options"])
                rep.errors.append(f"條款「{clause['title']}」要選一個寫法：{ids}")
                continue
            if clause["key"] == "payment" and (option["id"] == "milestones") != bool(milestones):
                rep.errors.append("付款條款的寫法和 milestones 對不上：選分期就要列各期，選一次付清就不要列")
            params = as_dict(entry.get("params"), "條款的 params")
            picked[clause["key"]] = option["id"]
            check_params(rep, clause["title"], params)
            if clause["key"] == "scope":
                scope_text += " ".join(text_of(v, "工作範圍的參數") for v in params.values())
                if option["id"] == "by_quote":
                    referenced.append(text_of(params.get("quote_number"), "報價單編號"))
                    if ctx.quote is None:
                        rep.warns.append("工作範圍寫「以報價單為準」，但沒有用 --quote 帶那份報價單來核對編號、買方與金額")
            body = [fill(rep, option["text"], {**shared, **params}, clause["title"])]
        sections.append((clause["title"], body))
    for key, entry in chosen.items():
        if key not in known:
            sections.append((text_of(entry.get("title")) or rep.todo("自訂條款標題"),
                             [line.strip() for line in text_of(entry["custom"]).splitlines() if line.strip()]))
    check_clause_conflicts(rep, library, chosen, picked, scope_text)
    sections = [(f"第 {i} 條 {title}", body) for i, (title, body) in enumerate(sections, 1)]
    role = text_of(data.get("self_role")) or "party_b"
    if role not in ("party_a", "party_b"):
        raise InputError("self_role 只能是 party_a（我是委託方）或 party_b（我是受託方）")
    me = ctx.profile.get("self")
    party_a = merged(data.get("party_a"), me if role == "party_a" else None, "party_a")
    party_b = merged(data.get("party_b"), me if role == "party_b" else None, "party_b")
    if ctx.quote is not None:
        check_against_quote(rep, ctx, amount, party_a, [r for r in referenced if r])
    return {
        "kind": "contract", "title": TITLE["contract"] + ("" if ctx.final else "（草稿）"), "number": number,
        "notices": [LAWYER_NOTICE_FINAL if ctx.final else LAWYER_NOTICE],
        "meta": [("編號", number), ("簽約日期", show_date(rep, date, "簽約日期")),
                 ("專案名稱", field(rep, data, "project", "專案名稱")),
                 ("期間", f"{show_date(rep, start, '開始日期')} 至 {show_date(rep, end, '完成日期')}"),
                 ("合約金額", f"新臺幣 {calc.fmt(amount)} 元（{words}）")],
        "parties": [("甲方（委託方）", party_rows(rep, party_a, "甲方")), ("乙方（受託方）", party_rows(rep, party_b, "乙方"))],
        "table": None, "sums": [], "pairs": [], "sections": sections, "sign": ["甲方簽章", "乙方簽章"], "total": amount,
        "counterparty": text_of((party_a if role == "party_b" else party_b).get("name"), "name"), "date": date,
    }


# ── 輸出 ──────────────────────────────────────────────────

def md(value) -> str:
    """使用者輸入放進 Markdown 前的跳脫：換行壓成空白，角括號、反引號、管線、中括號與開頭的 # 都不讓它生效。"""
    text = " ".join(str(value).split())
    text = text.replace("\\", "\\\\").replace("`", "\\`").replace("<", "&lt;").replace(">", "&gt;")
    text = text.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")
    return "\\" + text if text.startswith("#") else text


def render_md(doc: dict, final: bool) -> str:
    out = [f"# {md(doc['title'])}", ""]
    for note in doc["notices"] + ([] if final else [DRAFT_NOTICE]):
        out.append(f"> {md(note)}")
    out.append("")
    out += [f"- {md(k)}：{md(v)}" for k, v in doc["meta"]] + [""]
    for heading, rows in doc["parties"] + doc["pairs"]:
        out += [f"## {md(heading)}", ""] + [f"- {md(k)}：{md(v)}" for k, v in rows] + [""]
    if doc["table"]:
        head, rows = doc["table"]
        out += ["## 品項", "", "| " + " | ".join(head) + " |", "| " + " | ".join(":--" if i < 2 else "--:" for i in range(len(head))) + " |"]
        out += ["| " + " | ".join(md(c) for c in row) + " |" for row in rows] + [""]
    if doc["sums"]:
        out += ["## 金額", ""] + [f"- {md(k)}：{md(v)}" for k, v in doc["sums"]] + [""]
    for heading, paragraphs in doc["sections"]:
        out += [f"## {md(heading)}", ""]
        if heading == "計算依據":
            out += [f"- {md(p)}" for p in paragraphs] + [""]
        else:
            for paragraph in paragraphs:  # 一段一段分開，自訂條款的換行才留得住
                out += [md(paragraph), ""]
    for label in doc["sign"]:
        out += [f"{label}：＿＿＿＿＿＿＿＿　日期：＿＿＿＿＿＿", ""]
    return "\n".join(out).rstrip() + "\n"


def render_html(doc: dict, final: bool, colors: dict, fonts: tuple = DEFAULT_FONTS) -> str:
    def e(value) -> str:  # 跳脫之後把待填標記包起來，版面上才醒目
        return re.sub(r"【待填：[^】]*】", lambda m: f"<mark>{m.group(0)}</mark>", html.escape(str(value)))

    css_vars = ";".join(f"--{k}:{v}" for k, v in colors.items())
    css_vars += ";--font:" + ",".join(f'"{name}"' for name in fonts) + ",sans-serif"
    parts = [f"<h1>{e(doc['title'])}</h1>"]
    for note in doc["notices"] + ([] if final else [DRAFT_NOTICE]):
        parts.append(f'<p class="notice">{e(note)}</p>')
    parts.append("<dl class=\"meta\">" + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in doc["meta"]) + "</dl>")
    parts.append('<div class="cols">')
    for heading, rows in doc["parties"]:
        parts.append(f"<section><h2>{e(heading)}</h2><dl>" + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows) + "</dl></section>")
    parts.append("</div>")
    if doc["table"]:
        head, rows = doc["table"]
        parts.append("<table><thead><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr></thead><tbody>")
        parts += ["<tr>" + "".join(f"<td>{e(c)}</td>" for c in row) + "</tr>" for row in rows]
        parts.append("</tbody></table>")
    if doc["sums"]:
        parts.append('<dl class="sums">' + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in doc["sums"]) + "</dl>")
    for heading, rows in doc["pairs"]:
        parts.append(f"<section><h2>{e(heading)}</h2><dl>" + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows) + "</dl></section>")
    for heading, paragraphs in doc["sections"]:
        parts.append(f"<section><h2>{e(heading)}</h2>" + "".join(f"<p>{e(p)}</p>" for p in paragraphs) + "</section>")
    if doc["sign"]:
        parts.append('<div class="sign">' + "".join(f"<div>{e(s)}<span></span>日期<span></span></div>" for s in doc["sign"]) + "</div>")
    css = """
@page{size:A4;margin:18mm}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--text);font:15px/1.7 sans-serif;font-family:var(--font)}
main{max-width:180mm;margin:0 auto;padding:12mm 0}
h1{font-size:26px;margin:0 0 8px;color:var(--accent);border-bottom:2px solid var(--accent);padding-bottom:6px}
h2{font-size:16px;margin:18px 0 6px;color:var(--accent)}
.notice{margin:4px 0;padding:6px 10px;border:1px solid var(--line);color:var(--muted);font-size:13px}
dl{display:grid;grid-template-columns:max-content 1fr;gap:2px 14px;margin:8px 0}
dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}
.cols{display:flex;gap:20px}.cols section{flex:1;min-width:0}
table{width:100%;border-collapse:collapse;margin:12px 0}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{border-bottom:2px solid var(--text)}
td:nth-child(n+3),th:nth-child(n+3){text-align:right;white-space:nowrap}
.sums{margin-left:auto;width:max-content;max-width:100%}.sums dd{text-align:right;font-variant-numeric:tabular-nums}
section{break-inside:avoid}
mark{background:yellow;color:black;font-weight:700;padding:0 2px}
.sign{display:flex;flex-wrap:wrap;gap:16px 24px;margin-top:32px}.sign div{flex:1 1 280px;display:flex;align-items:flex-end;white-space:nowrap}
.sign span{flex:1;min-width:48px;border-bottom:1px solid var(--text);margin:0 6px;height:1.4em}
@media print{main{padding:0;max-width:none}}
"""
    return ('<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n'
            '<meta content="initial-scale=1, width=device-width" name="viewport">\n'
            f"<title>{e(doc['title'])} {e(doc['number'])}</title>"
            f"<style>:root{{{css_vars}}}{css}</style></head>\n<body><main>\n" + "\n".join(parts) + "\n</main></body></html>\n")


def load_colors(args) -> dict:
    """樣式依序取：當次指示（--color）→ 個人風格檔 → 技能預設。風格檔的值用到才讀，不抄進技能。"""
    colors = dict(DEFAULT_COLORS)
    style = None if args.no_style else (Path(args.style) if args.style else DEFAULT_STYLE)
    if style is not None and style.is_file():
        found = dict(re.findall(r'^\s*([\w-]+):\s*\{[^}\n]*?\bhex:\s*"(#[0-9A-Fa-f]{6})"', style.read_text(encoding="utf-8"), re.M))
        colors.update({key: found[src] for key, src in STYLE_KEYS.items() if src in found})
    elif args.style:
        raise InputError(f"找不到樣式檔：{style}")
    for item in args.color or []:
        key, _, value = item.partition("=")
        if key not in colors or not re.fullmatch(r"#[0-9A-Fa-f]{3,8}|[A-Za-z]+", value):
            raise InputError(f"--color 要寫成 名稱=顏色，名稱只能是 {'、'.join(colors)}，收到 {item!r}")
        colors[key] = value
    return colors


def load_fonts(args) -> tuple:
    """字型依序取：個人風格檔的 fonts.body.family → 技能預設。風格檔的字型排第一，預設那一串留在後面當退路。"""
    style = None if args.no_style else (Path(args.style) if args.style else DEFAULT_STYLE)
    if style is None or not style.is_file():
        return DEFAULT_FONTS
    block = re.search(r"^fonts:[ \t]*\n((?:[ \t]+.*\n?|[ \t]*\n)*)", style.read_text(encoding="utf-8"), re.M)
    found = re.search(r'^[ \t]+body:[ \t]*\{[^}\n]*?\bfamily:[ \t]*"([^"\n]+)"', block.group(1), re.M) if block else None
    family = found.group(1).strip() if found else ""
    if not re.fullmatch(r"[0-9A-Za-z\u4e00-\u9fff][0-9A-Za-z\u4e00-\u9fff ._-]{0,60}", family):
        return DEFAULT_FONTS   # 沒定義，或不像字型名稱（不把任意文字放進樣式表）
    return (family,) + tuple(name for name in DEFAULT_FONTS if name.lower() != family.lower())


def pdf_command(target: str) -> int:
    page = Path(target).resolve()
    if not page.is_file():
        print(f"找不到檔案：{page}", file=sys.stderr)
        return 1
    candidates = [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                  Path("/Applications/Chromium.app/Contents/MacOS/Chromium")]
    found = next((str(p) for p in candidates if p.is_file()), None) or shutil.which("google-chrome") or shutil.which("chromium")
    if not found:
        print("本機沒有找到可用來轉檔的瀏覽器。請用瀏覽器打開 HTML，選「列印」→「另存為 PDF」，紙張 A4、關掉頁首頁尾。")
        return 0
    out = page.with_suffix(".pdf")
    print("本機有 Chrome，可以用下面的指令轉成 PDF（這支程式不會替你執行）：")
    print(f'"{found}" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="{out}" "{page.as_uri()}"')
    fonts = re.search(r"--font:([^;}]*)", page.read_text(encoding="utf-8", errors="replace"))
    first = fonts.group(1).split(",")[0].strip(' "') if fonts else ""
    print("Chrome 直接讀系統字型" + (f"；這份排第一的字型是「{first}」，轉檔前先確認本機有裝，沒有才會往後面的字型退" if first else "")
          + "；轉完打開 PDF 看一次中文字有沒有變成方框。")
    return 0


class Context:
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # 參數錯誤回 1；2 只留給「規則沒查證」
        self.print_usage(sys.stderr)
        print(f"錯誤：{message}", file=sys.stderr)
        raise SystemExit(1)


def make_context(args) -> Context:
    ctx = Context()
    ctx.rules = rules_mod.load(args.rules)
    ctx.today, ctx.test_today = dt.date.today(), False
    override = os.environ.get(TEST_TODAY_ENV, "").strip()
    if override:
        if args.final:
            raise InputError(f"環境變數 {TEST_TODAY_ENV} 只給測試用，不能和 --final 一起用；定稿一律用真正的今天檢查規則")
        ctx.today, ctx.test_today = rules_mod.parse_date(override, TEST_TODAY_ENV), True
    ctx.profile = load_profile(args)
    ctx.show_full_id = args.show_full_id
    ctx.final = args.final
    ctx.quote = load_json(args.quote, "報價單輸入") if args.quote else None
    return ctx


def output_stem(kind: str, doc: dict, data: dict, final: bool) -> str:
    """有合格編號就用編號；沒有時用「種類-draft-對方-日期-內容雜湊」，不同客戶的草稿不會同名。"""
    if re.fullmatch(r"[A-Z]+-[0-9]{8}-[0-9]{2}", doc["number"]):
        stem = doc["number"]
    else:
        who = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", doc.get("counterparty") or "").strip("-")[:16] or "noname"
        day = doc["date"].strftime("%Y%m%d") if doc.get("date") else "nodate"
        digest = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:8]
        stem = f"{kind}-draft-{who}-{day}-{digest}"
    return stem if final else stem + "-草稿"


def write_output(path: Path, body: str, now: dt.datetime) -> None:
    """不直接蓋掉既有的檔：內容相同就不動；不同時把舊檔改名留存再寫新的。"""
    if path.exists():
        if path.is_file() and path.read_bytes() == body.encode("utf-8"):
            print(f"內容相同，保留原檔 {path}")
            return
        kept = path.with_name(f"{path.name}.before-{now.strftime('%Y%m%d-%H%M%S')}")
        serial = 2
        while kept.exists():
            kept = path.with_name(f"{path.name}.before-{now.strftime('%Y%m%d-%H%M%S')}-{serial}")
            serial += 1
        path.rename(kept)
        print(f"原有的檔內容不同，已改名留存：{kept}")
    path.write_text(body, encoding="utf-8")
    print(f"已寫入 {path}")


def run(args) -> int:
    rep = Report()
    try:
        data = load_json(args.input, "輸入檔")
        ctx = make_context(args)
        if args.quote and args.type != "contract":
            raise InputError("--quote 只給 contract 用")
        scan_placeholders(rep, data)
        if args.type in ("quote", "invoice"):
            doc = build_sales(args.type, data, ctx, rep)
        elif args.type == "labor":
            doc = build_labor(data, ctx, rep)
        else:
            doc = build_contract(data, ctx, rep)
        colors, fonts = load_colors(args), load_fonts(args)
    except rules_mod.RuleBlocked as exc:
        print("已停下：要用的規則還沒查證或已過期，沒有產出任何檔案。", file=sys.stderr)
        for line in exc.problems:
            print(f"- {line}", file=sys.stderr)
        return 2
    except (InputError, calc.CalcError, rules_mod.RuleError) as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1
    except (TypeError, AttributeError, KeyError, ValueError, ArithmeticError) as exc:
        # 不印例外內容：裡面可能帶著輸入的個資
        print(f"錯誤：輸入檔的欄位形狀不對（{type(exc).__name__}），請對照 references/input-schema.md。", file=sys.stderr)
        return 1
    if ctx.test_today:
        doc["notices"].append(TEST_TODAY_NOTICE)
        rep.warns.append(f"用的是測試日期 {ctx.today.isoformat()}（{TEST_TODAY_ENV}），不是真正的今天")
    amount_text = doc.get("total_label") or f"金額 {calc.fmt(doc['total'])}"
    print(f"{doc['title']} {doc['number']}：{amount_text}；規則檢查日 {ctx.today.isoformat()}")
    for label, items in (("錯誤", rep.errors), ("待填", rep.pending), ("提醒", rep.warns)):
        for item in items:
            print(f"[{label}] {item}")
    print(f"自查：錯誤 {len(rep.errors)}、待填 {len(rep.pending)}、提醒 {len(rep.warns)}；用到的規則都已查證且未過期")
    if rep.errors:
        print("有錯誤。" if args.cmd == "check" else "有錯誤，沒有寫檔。", file=sys.stderr)
        return 1
    if args.final and rep.pending:
        print("--final：還有待填欄位。" if args.cmd == "check" else "--final：還有待填欄位，沒有寫檔。", file=sys.stderr)
        return 1
    if args.cmd == "check":
        return 0
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem, now = output_stem(args.type, doc, data, args.final), dt.datetime.now()
    for suffix, body in ((".md", render_md(doc, args.final)), (".html", render_html(doc, args.final, colors, fonts))):
        write_output(out_dir / (stem + suffix), body, now)
    if doc.get("has_full_id"):
        print("注意：這份輸出含完整身分證字號，只留在本機。")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description="產出報價單、請款單、勞務報酬單、外包合約草稿")
    sub = parser.add_subparsers(dest="cmd", required=True, parser_class=_Parser)
    for name in ("check", "build"):
        p = sub.add_parser(name)
        p.add_argument("type", choices=sorted(PREFIX))
        p.add_argument("input")
        if name == "build":
            p.add_argument("--out-dir", required=True)
        p.add_argument("--final", action="store_true", help="定稿：還有待填欄位就擋下")
        p.add_argument("--profile", help="我方固定資料的設定檔；預設讀 knowledge/admin-docs-profile.json")
        p.add_argument("--no-profile", action="store_true")
        p.add_argument("--rules", help="查證結果檔；預設 knowledge/admin-docs-rules-verified.json")
        p.add_argument("--style", help="樣式檔；預設讀個人風格檔，沒有就用技能預設")
        p.add_argument("--no-style", action="store_true")
        p.add_argument("--color", action="append", help="當次指定顏色，例如 accent=#333333，可重複")
        p.add_argument("--quote", help="（contract）對應的報價單輸入檔，用來核對金額")
        p.add_argument("--show-full-id", action="store_true", help="（labor）輸出完整身分證字號；使用者明確要求才用")
    p_pdf = sub.add_parser("pdf-command")
    p_pdf.add_argument("html")
    args = parser.parse_args(argv)
    if args.cmd == "pdf-command":
        return pdf_command(args.html)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_ADMIN_DOCS_PY_439449B420

# admin-docs/scripts/calc.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/scripts/calc.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/scripts/calc.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_CALC_PY_9310A3F42B'
#!/usr/bin/env python3
"""admin-docs 的金額計算：全部用 Decimal，不用浮點。

這個檔不含任何稅率或門檻。需要的數值一律由呼叫端從規則檔（rules.py）拿到後傳進來，
所以這裡的函式只負責「給了費率怎麼算、怎麼進位」。
"""
from __future__ import annotations

import re
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal, InvalidOperation

ROUNDING_MODES = {
    "half_up": ROUND_HALF_UP,   # 四捨五入
    "floor": ROUND_FLOOR,       # 無條件捨去
    "ceil": ROUND_CEILING,      # 無條件進位
}
ONE = Decimal("1")
MAX_AMOUNT = Decimal(10) ** 13  # 單一數字的上限；超過多半是打錯，也避免大數運算出錯


class CalcError(ValueError):
    """輸入的數字不能用。"""


def to_decimal(value, field: str = "金額") -> Decimal:
    """把 JSON 讀進來的值轉成 Decimal；浮點數一律拒絕，避免 0.1 + 0.2 這類誤差混進來。"""
    if isinstance(value, bool) or value is None:
        raise CalcError(f"{field} 不是數字：{value!r}")
    if isinstance(value, (list, dict, tuple, set)):
        raise CalcError(f"{field} 要是一個數字，收到的是清單或物件")
    if isinstance(value, float):
        raise CalcError(f"{field} 是浮點數（{value!r}）；請在 JSON 裡寫成整數或加引號的字串，例如 \"1200.5\"")
    try:
        number = Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, ValueError):
        raise CalcError(f"{field} 不是數字：{value!r}")
    if not number.is_finite():
        raise CalcError(f"{field} 不是有限的數字：{value!r}")
    if abs(number) > MAX_AMOUNT:
        raise CalcError(f"{field} 太大（{value}）；上限是 {MAX_AMOUNT:f}，請確認有沒有打錯")
    return number


def round_money(amount: Decimal, mode: str = "half_up") -> Decimal:
    """進位到整數元。"""
    if mode not in ROUNDING_MODES:
        raise CalcError(f"不認得的進位方式：{mode!r}（可用 {', '.join(sorted(ROUNDING_MODES))}）")
    try:
        return amount.quantize(ONE, rounding=ROUNDING_MODES[mode])
    except InvalidOperation:
        raise CalcError(f"金額太大，無法進位到元：{amount}")


def line_items(items: list) -> tuple[list[dict], Decimal, list[str]]:
    """算每一列的金額與小計。回傳（每列結果, 小計, 提醒）。每列金額四捨五入到元。"""
    rows, notes, subtotal = [], [], Decimal("0")
    if not isinstance(items, list) or not items:
        raise CalcError("品項表是空的，至少要有一列")
    for idx, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise CalcError(f"第 {idx} 列品項不是物件")
        qty = to_decimal(item.get("qty", 1), f"第 {idx} 列數量")
        price = to_decimal(item.get("unit_price"), f"第 {idx} 列單價")
        if qty <= 0:
            raise CalcError(f"第 {idx} 列數量要大於 0")
        if price < 0:
            raise CalcError(f"第 {idx} 列單價不能是負數；折讓請寫在 discount")
        raw = qty * price
        if raw > MAX_AMOUNT:
            raise CalcError(f"第 {idx} 列數量乘單價太大；上限是 {MAX_AMOUNT:f}，請確認有沒有打錯")
        amount = round_money(raw)
        if amount != raw:
            notes.append(f"第 {idx} 列「{item.get('name', '')}」數量乘單價是 {raw}，已四捨五入成 {amount} 元")
        rows.append({"name": str(item.get("name", "")), "desc": str(item.get("desc", "")),
                     "unit": str(item.get("unit", "")), "qty": qty, "unit_price": price, "amount": amount})
        subtotal += amount
    return rows, subtotal, notes


def totals(subtotal: Decimal, discount: Decimal, tax_mode: str,
           rate: Decimal | None = None, rounding: str | None = None) -> dict:
    """由小計算出未稅金額、稅額與合計。

    tax_mode：
      none       不加營業稅（例如個人收款、改用勞務報酬單），不需要任何規則
      exclusive  品項是未稅價，稅額另外加上去
      inclusive  品項是含稅價，從總額反推未稅金額與稅額
    """
    if discount < 0:
        raise CalcError("discount 不能是負數")
    base = subtotal - discount
    if base < 0:
        raise CalcError("折讓比小計還大")
    if tax_mode == "none":
        return {"net": base, "tax": Decimal("0"), "total": base}
    if tax_mode not in ("exclusive", "inclusive"):
        raise CalcError(f"tax_mode 只能是 none、exclusive、inclusive，收到 {tax_mode!r}")
    if rate is None or rounding is None:
        raise CalcError("要算營業稅卻沒有拿到稅率或進位方式")
    if rate < 0 or rate >= 1:
        raise CalcError(f"稅率要寫成小數（例如百分之五寫 0.05），收到 {rate}")
    if tax_mode == "exclusive":
        tax = round_money(base * rate, rounding)
        return {"net": base, "tax": tax, "total": base + tax}
    # 含稅反推照官方公式：稅額＝總額÷(1＋稅率)×稅率，進位到元；銷售額＝總額−稅額
    tax = round_money(base / (ONE + rate) * rate, rounding)
    return {"net": base - tax, "tax": tax, "total": base}


def labor_deductions(gross: Decimal, *, rate: Decimal, tax_rounding: str,
                     min_tax: Decimal | None = None, start_amount: Decimal | None = None) -> Decimal:
    """勞務報酬的扣繳稅額。

    min_tax：算出來的稅額不超過這個數（含）就不扣。
    start_amount：給付金額達到這個數（含）才扣。
    兩個都不給就是「有給付就照費率扣」。
    """
    if gross < 0:
        raise CalcError("給付總額不能是負數")
    if start_amount is not None and gross < start_amount:
        return Decimal("0")
    tax = round_money(gross * rate, tax_rounding)
    if min_tax is not None and tax <= min_tax:
        return Decimal("0")
    return tax


def nhi_supplement(gross: Decimal, *, rate: Decimal, rounding: str,
                   start_amount: Decimal, cap: Decimal | None = None) -> Decimal:
    """二代健保補充保費：單次給付達到 start_amount（含）才算；超過 cap 的部分不算。"""
    if gross < start_amount:
        return Decimal("0")
    base = min(gross, cap) if cap is not None else gross
    return round_money(base * rate, rounding)


# ── 國字大寫金額 ─────────────────────────────────────────

_DIGITS = "零壹貳參肆伍陸柒捌玖"
_SMALL = ["", "拾", "佰", "仟"]
_BIG = ["", "萬", "億", "兆"]


def _section(num: int) -> str:
    """0–9999 轉國字，不處理最前面的補零。"""
    out, zero = "", False
    for pos in (3, 2, 1, 0):
        digit = (num // 10 ** pos) % 10
        if digit:
            if zero and out:
                out += "零"
            out += _DIGITS[digit] + _SMALL[pos]
            zero = False
        else:
            zero = True
    return out


def amount_in_words(amount) -> str:
    """整數元轉成「新臺幣…元整」。只收 0 以上的整數。"""
    number = to_decimal(amount)
    if number != number.to_integral_value() or number < 0:
        raise CalcError(f"國字大寫只支援 0 以上的整數元，收到 {amount}")
    value = int(number)
    if value >= 10 ** 16:
        raise CalcError("金額太大")
    if value == 0:
        return "新臺幣零元整"
    parts, idx, out = [], 0, ""
    while value:
        parts.append(value % 10000)
        value //= 10000
        idx += 1
    for i in range(len(parts) - 1, -1, -1):
        sec = parts[i]
        if sec == 0:
            if out and not out.endswith("零"):
                out += "零"
            continue
        if out and sec < 1000 and not out.endswith("零"):
            out += "零"
        out += _section(sec) + _BIG[i]
    return "新臺幣" + out.rstrip("零") + "元整"


def words_to_amount(text: str) -> int:
    """把國字大寫金額讀回整數，用來核對使用者自己寫的大寫和數字是否一致。

    只收標準寫法：讀出來的數字再轉回國字，要和原文一樣（「臺／台」「元／圓」與結尾的「整」可有可無）。
    """
    number = _loose_words_to_amount(text)
    body = re.sub(r"[\s，,]", "", str(text))
    body = re.sub(r"^(新臺幣|新台幣)", "", body)
    body = re.sub(r"(元|圓)整?$", "", body)
    standard = amount_in_words(number)[3:-2]
    if body != standard:
        raise CalcError(f"大寫金額「{text}」不是標準寫法（讀起來像 {number}，標準寫法是「{standard}」）")
    return number


def _loose_words_to_amount(text: str) -> int:
    body = re.sub(r"[\s，,]", "", str(text))
    body = re.sub(r"^(新臺幣|新台幣)", "", body)
    body = re.sub(r"(元|圓)整?$", "", body)
    if not body:
        raise CalcError("大寫金額是空的")
    small = {"拾": 10, "佰": 100, "仟": 1000}
    big = {"萬": 10 ** 4, "億": 10 ** 8, "兆": 10 ** 12}
    total = section = digit = 0
    for ch in body:
        if ch in _DIGITS:
            digit = _DIGITS.index(ch)
        elif ch in small:
            section += (digit or 1) * small[ch]
            digit = 0
        elif ch in big:
            total += (section + digit) * big[ch]
            section = digit = 0
        else:
            raise CalcError(f"大寫金額裡有不認得的字：{ch}")
    return total + section + digit


# ── 統一編號與身分證字號 ──────────────────────────────────

_UBN_WEIGHTS = (1, 2, 1, 2, 1, 2, 4, 1)


def ubn_valid(ubn: str) -> bool:
    """統一編號 8 碼的檢查碼。只驗格式，不代表這家公司存在，也不連外查。

    各碼乘上權數後把乘積的十位與個位相加，總和能被 5 整除就通過；
    第七碼是 7 時，總和加 1 能被 5 整除也算通過。
    """
    text = str(ubn).strip()
    if not re.fullmatch(r"[0-9]{8}", text):  # 只收半形數字
        return False
    total = 0
    for ch, weight in zip(text, _UBN_WEIGHTS):
        product = int(ch) * weight
        total += product // 10 + product % 10
    return total % 5 == 0 or (text[6] == "7" and (total + 1) % 5 == 0)


def mask_id(value: str) -> str:
    """遮住身分證字號中段，只留第 1 碼與最後 2 碼；長度不夠就整個遮掉。"""
    text = str(value or "").strip()
    if not text:
        return ""
    if len(text) < 8:
        return "＊" * len(text)
    return text[:1] + "＊" * (len(text) - 3) + text[-2:]


def fmt(amount: Decimal) -> str:
    """千分位顯示；整數不帶小數點。"""
    if amount == amount.to_integral_value():
        return f"{int(amount):,}"
    return f"{amount:,}"
AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_CALC_PY_9310A3F42B

# admin-docs/scripts/rules.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/scripts/rules.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/scripts/rules.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_RULES_PY_30BD5713F0'
#!/usr/bin/env python3
"""admin-docs 的規則表：稅率、門檻與進位方式用之前一定要查證過而且沒過期。

兩個檔合起來看：
- 規則定義（技能裡的 assets/rules-tw.json）：每條規則是什麼、適用條件、要去哪個機關查。不放數值。
- 查證結果（私有檔，預設 knowledge/admin-docs-rules-verified.json）：數值、來源網址、查證日、有效期限。
  放在技能資料夾外，重裝技能不會把它換回出廠狀態。這個檔不存在就等於全部未查證。

每條規則可以有好幾筆依適用期間區分的值（例如每年調整的門檻）。計算時用文件的給付日或開立日去選涵蓋那一天的那一筆；
沒有涵蓋那一天的已查證值就擋下。沒寫適用期間的舊條目，當成從查證那一年的 1 月 1 日起適用到那一年年底。

用法：
  rules.py status [--rules 查證結果檔] [--strict]
  rules.py verify <規則名> --value 值 --source-url 官方網址 --date 查證日
                  [--effective-from 日期] [--effective-to 日期]
                  [--valid-until 日期] [--basis official|inferred] [--basis-note 說明] [--rules 查證結果檔]

結束代碼：0 正常；1 參數或內容有問題；2 有規則還沒查證或已過期（status --strict 與其他程式用到時）。

同一條規則只要有一筆紀錄損壞（雜湊對不上、欄位壞掉），而它寫的適用期間涵蓋要算的那一天、或期間讀不出來，
那一天就整條擋下，不退回其他筆的值；損壞那筆的期間讀得出來而且確定不涵蓋那一天時照常。

每筆查證結果帶一個內容雜湊，require() 會重算並重驗日期與數值範圍。這防的是手滑與只改一半的修改，
擋不了故意連雜湊一起改的人。
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

try:
    import fcntl
except ImportError:  # 沒有 fcntl 的系統就不上鎖，行為和以前一樣
    fcntl = None

HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "assets" / "rules-tw.json"
DEFAULT_VERIFIED = HERE.parents[2] / "knowledge" / "admin-docs-rules-verified.json"
VALID_DAYS = 180
ROUNDINGS = ("half_up", "floor", "ceil")
KINDS = ("rate", "amount", "rounding")
BASES = ("official", "inferred")
# 查證來源只收這些官方網域（含子網域）。寫死在程式裡，不從任何資料檔讀。
OFFICIAL_DOMAINS = ("mof.gov.tw", "nat.gov.tw", "dot.gov.tw", "ntbt.gov.tw", "nhi.gov.tw",
                    "mohw.gov.tw", "mol.gov.tw", "moj.gov.tw")
HOST_RE = re.compile(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MAX_AMOUNT = Decimal(10) ** 12
DAMAGED_PREFIX = "有一筆查證紀錄損壞"
SPAN_YEARS_AHEAD = 1  # 一次查證登記的適用期間，最晚到查證日下一年的年底


class RuleError(ValueError):
    """規則檔或參數本身有問題（結束代碼 1）。"""


class RuleBlocked(Exception):
    """要用的規則還沒查證或已過期（結束代碼 2）。problems 是逐條說明。"""

    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # 參數錯誤回 1；2 只留給「規則沒查證」
        self.print_usage(sys.stderr)
        print(f"錯誤：{message}", file=sys.stderr)
        raise SystemExit(1)


def _read_json(path: Path, what: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuleError(f"{what}不是合法的 JSON：{path}（{exc}）")
    except (OSError, UnicodeDecodeError) as exc:
        raise RuleError(f"{what}讀不了：{path}（{exc}）")
    if not isinstance(data, dict):
        raise RuleError(f"{what}最外層要是物件：{path}")
    return data


def load(verified_path: Path | str | None = None) -> dict:
    """回傳 {"rules": 規則定義, "verified": 查證結果, "verified_path": 查證結果檔}。"""
    if not DEFAULT_RULES.is_file():
        raise RuleError(f"找不到規則定義：{DEFAULT_RULES}")
    rules = _read_json(DEFAULT_RULES, "規則定義").get("rules")
    if not isinstance(rules, dict) or not all(isinstance(r, dict) for r in rules.values()):
        raise RuleError(f"規則定義缺少 rules：{DEFAULT_RULES}")
    target = Path(verified_path) if verified_path else DEFAULT_VERIFIED
    verified, periods = {}, {}
    if target.is_file():
        whole = _read_json(target, "查證結果檔")
        verified, periods = whole.get("verified", {}), whole.get("periods", {})
        if not isinstance(verified, dict):
            raise RuleError(f"查證結果檔的 verified 要是物件：{target}")
        if not isinstance(periods, dict) or not all(isinstance(v, list) for v in periods.values()):
            raise RuleError(f"查證結果檔的 periods 要是「規則名：清單」：{target}")
    return {"rules": rules, "verified": verified, "periods": periods, "verified_path": target}


def parse_date(text, field: str) -> dt.date:
    if not isinstance(text, str) or not DATE_RE.fullmatch(text):
        raise RuleError(f"{field} 要寫成 YYYY-MM-DD（半形數字），收到 {text!r}")
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        raise RuleError(f"{field} 不是存在的日期：{text!r}")


def default_valid_until(verified_on: dt.date) -> dt.date:
    """查證日起 180 天，或查證那一年的最後一天，取比較早的。"""
    return min(verified_on + dt.timedelta(days=VALID_DAYS), dt.date(verified_on.year, 12, 31))


def official_host(url) -> bool:
    """網址要是 https、走預設埠、不帶帳密，主機名只有英數、點與連字號，而且屬於官方網域或其子網域。"""
    if not isinstance(url, str) or not url.isascii() or any(ch.isspace() or ord(ch) < 33 for ch in url):
        return False
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return False
    netloc = parts.netloc.lower()
    host = netloc[:-4] if netloc.endswith(":443") else netloc
    host = host[:-1] if host.endswith(".") else host
    if parts.scheme != "https" or port not in (None, 443) or not HOST_RE.fullmatch(host):
        return False
    return any(host == d or host.endswith("." + d) for d in OFFICIAL_DOMAINS)


def check_value(kind: str, raw) -> str:
    """檢查值合不合這條規則的型別與合理範圍，回傳要寫進檔的字串。"""
    if not isinstance(raw, str):
        raise RuleError(f"值要是文字，收到 {raw!r}")
    text = raw.strip()
    if kind == "rounding":
        if text not in ROUNDINGS:
            raise RuleError(f"進位方式只能是 {'、'.join(ROUNDINGS)}，收到 {text!r}")
        return text
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", text):
        raise RuleError(f"值要是 0 以上的數字（半形、不用科學記號），收到 {text!r}")
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise RuleError(f"值不是數字：{text!r}")
    if kind == "rate" and number >= 1:
        raise RuleError(f"費率要寫成小數，而且在 0 到 1 之間（百分之五寫 0.05），收到 {text!r}")
    if kind == "amount" and (number != number.to_integral_value() or number > MAX_AMOUNT):
        raise RuleError(f"金額門檻要是整數元而且不超過 {MAX_AMOUNT:f}，收到 {text!r}")
    return text


def digest_of(name: str, kind: str, entry: dict) -> str:
    keys, tag = ["value", "source_url", "verified_on", "valid_until", "basis", "basis_note"], "admin-docs-rule-v1"
    if "effective_from" in entry:  # 有寫適用期間的新條目，期間也算進雜湊
        keys, tag = keys + ["effective_from", "effective_to"], "admin-docs-rule-v2"
    fields = [name, kind] + [str(entry.get(k) or "") for k in keys]
    return hashlib.sha256((tag + "\n" + "\n".join(fields)).encode("utf-8")).hexdigest()[:32]


def span_of(entry: dict) -> tuple[dt.date, dt.date]:
    """這筆值的適用期間（含頭尾）。沒寫起日的舊條目：查證那一年的 1 月 1 日；沒寫迄日：到查證年或起日那一年的年底。"""
    on = parse_date(entry.get("verified_on"), "查證日")
    start = parse_date(entry["effective_from"], "適用起日") if entry.get("effective_from") else dt.date(on.year, 1, 1)
    end = parse_date(entry["effective_to"], "適用迄日") if entry.get("effective_to") else dt.date(max(on.year, start.year), 12, 31)
    if end < start:
        raise RuleError("的適用迄日早於起日")
    return start, end


def check_entry(rule: dict, name: str, entry, today: dt.date) -> tuple[str, str]:
    """一筆查證紀錄的狀態：ok、expired、broken。每次都從頭重驗，不信檔案裡的旗標。"""
    if not isinstance(entry, dict):
        return "broken", "的查證紀錄格式不對"
    try:
        if rule.get("kind") not in KINDS:
            raise RuleError("規則定義的 kind 不對")
        if entry.get("digest") != digest_of(name, rule["kind"], entry):
            raise RuleError("的查證紀錄和它的雜湊對不上（不是用 rules.py verify 寫的，或寫完被改過）")
        check_value(rule["kind"], entry.get("value"))
        if not official_host(entry.get("source_url")):
            raise RuleError("的來源網址不是官方網域")
        on = parse_date(entry.get("verified_on"), "查證日")
        until = parse_date(entry.get("valid_until"), "有效期限")
        if on > today:
            raise RuleError(f"的查證日 {on} 在今天之後")
        if until < on or until > default_valid_until(on):
            raise RuleError(f"的有效期限超過上限（查證日起 {VALID_DAYS} 天或當年底）")
        if entry.get("basis") not in BASES or (entry["basis"] == "inferred" and not str(entry.get("basis_note", "")).strip()):
            raise RuleError("的依據欄位不對")
        span_of(entry)
    except RuleError as exc:
        return "broken", str(exc)
    if today > until:
        return "expired", f"已過期（查證有效到 {until.isoformat()}）"
    return "ok", f"查證有效到 {until.isoformat()}"


def candidates(data: dict, name: str) -> list:
    """這條規則所有的查證紀錄：舊格式的一筆（如果有）加上依期間登記的各筆。"""
    found = [data["verified"][name]] if name in data["verified"] else []
    return found + list(data.get("periods", {}).get(name, []))


def span_text(entry: dict) -> str:
    start, end = span_of(entry)
    return f"{start.isoformat()} 至 {end.isoformat()}"


def pick(data: dict, name: str, today: dt.date, on: dt.date):
    """選出涵蓋 on 那一天的那一筆。回傳（紀錄或 None, 狀態, 說明）；狀態多一種 uncovered（沒有涵蓋那一天的值）。"""
    rule, covering, spans, broken = data["rules"][name], [], [], None
    entries = candidates(data, name)
    if not entries:
        return None, "unverified", "還沒查證"
    for order, entry in enumerate(entries):
        state, why = check_entry(rule, name, entry, today)
        if state == "broken":
            broken = broken or why
            claimed = claimed_span(entry)
            if claimed is None or claimed[0] <= on <= claimed[1]:
                # 損壞的那筆可能正是該用的值：寧可擋下，也不退回其他（可能比較舊的）值
                return None, "broken", _damaged_text(why, claimed, on, entry)
            continue
        start, end = span_of(entry)
        spans.append(f"{start.isoformat()} 至 {end.isoformat()}")
        if start <= on <= end:
            covering.append((start, entry["verified_on"], order, entry, state, why))
    if not covering:
        if broken and not spans:
            return None, "broken", broken
        known = "、".join(sorted(spans)) or "沒有可用的"
        return None, "uncovered", f"沒有涵蓋 {on.isoformat()} 的已查證值（已登記的適用期間：{known}），要查 {on.year} 年度適用的規定"
    _, _, _, entry, state, why = max(covering, key=lambda c: c[:3])  # 起日最晚的最貼近；同起日取最新查證的
    return entry, state, why


def claimed_span(entry):
    """損壞紀錄自己寫的適用期間；讀不出來回 None。只用來判斷要不要擋，不拿來選值。"""
    try:
        return span_of(entry)
    except (RuleError, AttributeError, KeyError, TypeError, ValueError):
        return None


def _damaged_text(why: str, claimed, on: dt.date, entry) -> str:
    where = f"它寫的適用期間是 {claimed[0].isoformat()} 至 {claimed[1].isoformat()}，涵蓋 {on.isoformat()}" if claimed else \
        f"它的適用期間讀不出來，沒辦法確定不涵蓋 {on.isoformat()}"
    if claimed and isinstance(entry, dict) and entry.get("effective_from"):
        fix = f"重新查證後用同一個 --effective-from {entry['effective_from']} 再 verify 一次，會取代損壞的那筆"
    else:
        fix = "這一筆 verify 取代不了，要先從查證結果檔拿掉它（先備份），再重新查證並 verify"
    return (f"{DAMAGED_PREFIX}（{why.lstrip('的')}），{where}；這條規則其他筆的值不拿來代替，"
            f"金額先不算。修法：{fix}（rules.py status 看得到標成 [broken] 的那一行）")


@contextlib.contextmanager
def _write_lock(folder: Path):
    """同一個資料夾的 verify 一次只讓一個寫：鎖在資料夾本身，不留鎖檔。鎖不了（檔案系統不支援）就照舊不鎖。"""
    fd = None
    if fcntl is not None:
        try:
            fd = os.open(str(folder), os.O_RDONLY)
            fcntl.flock(fd, fcntl.LOCK_EX)
        except OSError:
            if fd is not None:
                os.close(fd)
            fd = None
    try:
        yield
    finally:
        if fd is not None:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)


def _typed(kind: str, value: str):
    return value if kind == "rounding" else Decimal(value)


def _how_to_fix(name: str, rule: dict, why: str, on: dt.date) -> str:
    if why.startswith(DAMAGED_PREFIX):  # 損壞的那筆有自己的修法，不套「先去查今年規定」那一段
        return (f"規則「{name}」（{rule.get('label', '')}）{why}。"
                f"查證來源：{rule.get('source_agency', '主管機關')}（入口 {rule.get('source_url', '')}）")
    return (
        f"規則「{name}」（{rule.get('label', '')}）{why}。"
        f"請先到 {rule.get('source_agency', '主管機關')} 的官方網站（入口 {rule.get('source_url', '')}）查 {on.year} 年度適用的規定，"
        f"再執行：rules.py verify {name} --value <查到的值> --source-url <那一頁的官方網址> --date <查證日> "
        f"--effective-from {on.year}-01-01 --effective-to {on.year}-12-31（期間照官方公告寫）"
    )


def require(data: dict, names: list[str], today: dt.date | None = None, on: dt.date | None = None) -> dict:
    """拿一組規則在 on 那一天適用的值（on 沒給就用今天）。任何一條沒查證、沒涵蓋、過期或驗不過就整批擋下。"""
    today = today or dt.date.today()
    on = on or today
    values, problems = {}, []
    for name in names:
        rule = data["rules"].get(name)
        if rule is None:
            raise RuleError(f"規則定義裡沒有 {name} 這一條")
        entry, state, why = pick(data, name, today, on)
        if state != "ok":
            problems.append(_how_to_fix(name, rule, why, on))
            continue
        values[name] = _typed(rule["kind"], entry["value"])
    if problems:
        raise RuleBlocked(problems)
    return values


def describe(data: dict, name: str, today: dt.date | None = None, on: dt.date | None = None) -> dict:
    """已查證規則的顯示資料（定義加上 on 那一天適用的那筆查證結果）。"""
    today = today or dt.date.today()
    entry, _, _ = pick(data, name, today, on or today)
    return dict(data["rules"][name], **entry, span=span_text(entry))


ROUNDING_WORDS = {"floor": "捨去", "half_up": "四捨五入", "ceil": "進位"}


def inferred_notes(data: dict, names: list[str], today: dt.date | None = None, on: dt.date | None = None) -> list[str]:
    """用到的規則裡，依官方範例推論（不是明文）的那幾條要印在文件上的註記。"""
    today = today or dt.date.today()
    notes = []
    for name in names:
        entry = pick(data, name, today, on or today)[0] or {}
        if entry.get("basis") != "inferred":
            continue
        if name == "withholding_rounding":
            notes.append(f"扣繳稅額尾數依官方範例推論採{ROUNDING_WORDS.get(entry.get('value'), entry.get('value'))}，非明文；"
                         "有尾數時請向扣繳單位或國稅局確認。")
        else:
            notes.append(f"「{data['rules'][name].get('label', name)}」依官方範例推論，非明文（{entry.get('basis_note', '')}）；"
                         "使用前請向主管機關確認。")
    return notes


def verify(path: Path | str | None, name: str, value: str, source_url: str, date_text: str,
           valid_until: str | None = None, today: dt.date | None = None,
           basis: str = "official", basis_note: str = "",
           effective_from: str | None = None, effective_to: str | None = None) -> dict:
    """把一條規則在某個適用期間的查證結果寫進查證結果檔（periods 底下）。既有的其他條目一律不動。"""
    today = today or dt.date.today()
    data = load(path)
    target = data["verified_path"]
    rule = data["rules"].get(name)
    if rule is None:
        raise RuleError(f"規則定義裡沒有 {name} 這一條；可用的有：{', '.join(sorted(data['rules']))}")
    if rule.get("kind") not in KINDS:
        raise RuleError(f"規則 {name} 的 kind 不對：{rule.get('kind')!r}")
    if not official_host(source_url):
        raise RuleError(
            f"來源網址不被接受：{source_url!r}。要是 https，主機名只能有英數、點與連字號，而且屬於官方網域"
            f"（{', '.join(OFFICIAL_DOMAINS)}）。新聞、部落格、事務所文章都不算查證來源。"
        )
    if basis not in BASES:
        raise RuleError(f"--basis 只能是 {'、'.join(BASES)}")
    note = " ".join(str(basis_note or "").split())
    if basis == "inferred" and not note:
        raise RuleError("--basis inferred 要用 --basis-note 寫明是從哪個官方範例、怎麼推論出來的")
    verified_on = parse_date(date_text, "--date")
    if verified_on > today:
        raise RuleError(f"查證日 {verified_on} 在今天（{today}）之後")
    limit = default_valid_until(verified_on)
    until = limit
    if valid_until:
        until = parse_date(valid_until, "--valid-until")
        if until > limit or until < verified_on:
            raise RuleError(f"有效期限要在查證日與 {limit}（查證日起 {VALID_DAYS} 天或當年底，取較早）之間")
    start = parse_date(effective_from, "--effective-from") if effective_from else dt.date(verified_on.year, 1, 1)
    end = parse_date(effective_to, "--effective-to") if effective_to else None
    if end is not None and end < start:
        raise RuleError("--effective-to 不能早於 --effective-from")
    last = dt.date(verified_on.year + SPAN_YEARS_AHEAD, 12, 31)
    if (end or dt.date(max(verified_on.year, start.year), 12, 31)) > last:
        raise RuleError(f"適用期間最晚只能到 {last}（查證日下一年的年底）：還沒公告的年度不能先登記，"
                        "之後的年度等公告了再查證一次")
    entry = {"value": check_value(rule["kind"], value), "source_url": source_url,
             "verified_on": verified_on.isoformat(), "valid_until": until.isoformat(),
             "basis": basis, "basis_note": note,
             "effective_from": start.isoformat(), "effective_to": end.isoformat() if end else None}
    entry["digest"] = digest_of(name, rule["kind"], entry)
    target.parent.mkdir(parents=True, exist_ok=True)
    with _write_lock(target.parent):  # 讀、改、寫包在同一把鎖裡，同時跑的 verify 才不會互相蓋掉
        whole = _read_json(target, "查證結果檔") if target.is_file() else {"schema": 1}
        if not isinstance(whole.get("periods"), dict):
            whole["periods"] = {}
        rows = [r for r in whole["periods"].get(name, []) if not (isinstance(r, dict) and r.get("effective_from") == entry["effective_from"])]
        whole["periods"][name] = sorted(rows + [entry], key=lambda r: str(r.get("effective_from")) if isinstance(r, dict) else "")
        tmp = target.with_name(f"{target.name}.{os.getpid()}.tmp")
        text = json.dumps(whole, indent=2, ensure_ascii=False)
        tmp.write_text(text + "\n", encoding="utf-8")
        os.replace(tmp, target)
    return entry


def status_lines(data: dict, today: dt.date | None = None) -> tuple[list[str], int]:
    """每條規則的每一筆查證紀錄各一行；blocked 是「今天沒有可用的值」的規則數。"""
    today = today or dt.date.today()
    lines, blocked = [], 0
    for name in sorted(data["rules"]):
        rule = data["rules"][name]
        if pick(data, name, today, today)[1] != "ok":
            blocked += 1
        entries = candidates(data, name)
        if not entries:
            lines.append(f"[unverified] {name} = —｜{rule.get('label', '')}｜還沒查證｜{rule.get('source_agency', '')} {rule.get('source_url', '')}")
        for entry in entries:
            state, why = check_entry(rule, name, entry, today)
            if state == "broken":
                claimed = claimed_span(entry)
                wrote = f"原寫適用 {claimed[0].isoformat()} 至 {claimed[1].isoformat()}" if claimed else "適用期間讀不出來"
                lines.append(f"[broken] {name} = —｜{rule.get('label', '')}｜{why.lstrip('的')}｜{wrote}；這段期間的文件會被擋下，要重新 verify")
                continue
            extra = "｜依官方範例推論" if entry["basis"] == "inferred" else ""
            lines.append(f"[{state}] {name} = {entry['value']}｜{rule.get('label', '')}｜適用 {span_text(entry)}｜{why}{extra}｜{entry['source_url']}")
    return lines, blocked


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description="admin-docs 規則表：看狀態、寫入查證結果")
    sub = parser.add_subparsers(dest="cmd", required=True, parser_class=_Parser)
    p_status = sub.add_parser("status", help="列出每一條規則的狀態")
    p_status.add_argument("--rules", help="查證結果檔；預設 knowledge/admin-docs-rules-verified.json")
    p_status.add_argument("--strict", action="store_true", help="有任何一條不能用就回結束代碼 2")
    p_verify = sub.add_parser("verify", help="查證後寫入一條規則")
    p_verify.add_argument("name")
    p_verify.add_argument("--value", required=True)
    p_verify.add_argument("--source-url", required=True)
    p_verify.add_argument("--date", required=True, help="查證日 YYYY-MM-DD")
    p_verify.add_argument("--effective-from", help="這個值從哪一天起適用；沒寫就當成查證那一年的 1 月 1 日")
    p_verify.add_argument("--effective-to", help="這個值適用到哪一天（含）；沒寫就到年底")
    p_verify.add_argument("--valid-until", help="這次查證的有效期限，只能比預設早")
    p_verify.add_argument("--basis", default="official", choices=BASES,
                          help="official：官方明文；inferred：依官方範例推論（文件上會加註）")
    p_verify.add_argument("--basis-note", default="", help="--basis inferred 時必填：從哪個範例、怎麼推論")
    p_verify.add_argument("--rules", help="查證結果檔；預設 knowledge/admin-docs-rules-verified.json")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "status":
            data = load(args.rules)
            lines, blocked = status_lines(data)
            print("\n".join(lines))
            print(f"共 {len(data['rules'])} 條，{blocked} 條今天還不能用；查證結果檔：{data['verified_path']}")
            return 2 if (args.strict and blocked) else 0
        entry = verify(args.rules, args.name, args.value, args.source_url, args.date, args.valid_until,
                       basis=args.basis, basis_note=args.basis_note,
                       effective_from=args.effective_from, effective_to=args.effective_to)
        extra = "，依官方範例推論（文件上會加註）" if entry["basis"] == "inferred" else ""
        print(f"已寫入 {args.name} = {entry['value']}，適用 {span_text(entry)}，查證日 {entry['verified_on']}，"
              f"這次查證有效到 {entry['valid_until']}{extra}")
        return 0
    except RuleError as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_ADMIN_DOCS_SCRIPTS_RULES_PY_30BD5713F0

# admin-docs/tests/fixtures.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/tests/fixtures.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/tests/fixtures.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_TESTS_FIXTURES_PY_5DBC88D6E5'
"""測試共用：在暫存資料夾建一份查證結果檔，用虛構的數值「查證」（網址是官方網域底下編出來的頁面，不會連線）。

這裡的費率與門檻都是為了測試亂編的（刻意和真實規定不同），不要拿去當參考。
"""
import datetime as dt
import io
import json
import os
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(SKILL / "scripts"))
import admin_docs  # noqa: E402
import rules  # noqa: E402

FAKE_URL = "https://www.mof.gov.tw/made-up-test-page"  # 編出來的頁面，只當字串用
TODAY = dt.date.today()
FAKE_VALUES = {
    "business_tax_rate": "0.08",
    "business_tax_rounding": "half_up",
    "withholding_rate_9a": "0.12",
    "withholding_rate_9b": "0.12",
    "withholding_rate_50_parttime": "0.06",
    "withholding_rate_92": "0.03",
    "withholding_min_tax": "1500",
    "withholding_start_50_parttime": "50000",
    "withholding_rounding": "floor",
    "nhi_supplement_rate": "0.03",
    "nhi_start_9a": "20000",
    "nhi_start_50_parttime": "30000",
    "nhi_single_payment_cap": "1000000",
    "nhi_rounding": "half_up",
}
SELLER = {"name": "王小明工作室", "contact": "王小明", "email": "ming@example.com"}
BUYER = {"name": "示範股份有限公司", "ubn": "13579021"}  # secret-scan: allow (made-up test value)
ITEMS = [{"name": "授課", "qty": 2, "unit": "場", "unit_price": 18000},
         {"name": "講義製作", "qty": 1, "unit": "式", "unit_price": 6000}]
BANK = {"bank_name": "示範銀行", "branch": "示範分行", "account_name": "王小明", "account_number": "000-000-000000"}  # secret-scan: allow (made-up test value)


def temp_rules(folder: Path, verified: bool = True, on: dt.date = None) -> Path:
    """回傳暫存查證結果檔的路徑；verified=False 時檔案不存在（等於全部未查證）。"""
    path = folder / "rules-verified.json"
    if verified:
        day = on or TODAY
        for name, value in FAKE_VALUES.items():
            rules.verify(path, name, value, FAKE_URL, day.isoformat(), today=day,
                         effective_from="2027-01-01", effective_to="2027-12-31")  # 測試文件的日期都在 2027 年
    return path


def write_json(folder: Path, name: str, data: dict) -> Path:
    path = folder / name
    text = json.dumps(data, ensure_ascii=False)
    path.write_text(text, "utf-8")
    return path


def run_cli(*argv, today=None) -> tuple:
    """直接呼叫 admin_docs.main，回傳（結束代碼, stdout, stderr）。today 有給才設測試日期的環境變數。"""
    out, err = io.StringIO(), io.StringIO()
    env = {k: v for k, v in os.environ.items() if k != admin_docs.TEST_TODAY_ENV}
    if today is not None:
        env[admin_docs.TEST_TODAY_ENV] = today.isoformat() if isinstance(today, dt.date) else str(today)
    with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(out), redirect_stderr(err):
        try:
            code = admin_docs.main([str(a) for a in argv])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def quote_input(**extra) -> dict:
    data = {"number": "Q-20270105-01", "date": "2027-01-05", "valid_until": "2027-02-04", "seller": dict(SELLER),
            "buyer": dict(BUYER), "items": [dict(i) for i in ITEMS], "discount": 2000, "tax_mode": "none",
            "payment_terms": "課程結束後 30 天內匯款。", "bank": dict(BANK)}
    data.update(extra)
    return data


def labor_input(**extra) -> dict:
    data = {"number": "LR-20270120-01", "date": "2027-01-20", "payment_date": "2027-02-10",
            "payer": {"name": "示範股份有限公司", "ubn": "13579021"},  # secret-scan: allow (made-up test value)
            "payee": {"name": "王小明", "id_number": "A100000001", "address": "示範市示範路 1 號"},  # secret-scan: allow (made-up test value)
            "service": "授課兩場", "service_period": {"start": "2027-01-12", "end": "2027-01-19"},
            "income_category": "9B", "gross": 36000, "nhi": {"mode": "auto"}, "bank": dict(BANK)}
    data.update(extra)
    return data


def contract_input(**extra) -> dict:
    data = {
        "number": "CT-20270108-01", "date": "2027-01-08", "project": "教材製作",
        "party_a": {"name": "示範股份有限公司", "ubn": "13579021"},  # secret-scan: allow (made-up test value)
        "party_b": {"name": "王小明"}, "amount": 40000, "tax_note": "不另加營業稅",
        "start_date": "2027-01-11", "end_date": "2027-02-26",
        "milestones": [{"name": "簽約後", "due": "2027-01-15", "amount": 12000},
                       {"name": "驗收通過後", "due": "2027-03-05", "amount": 28000}],
        "clauses": [
            {"key": "scope", "option": "by_quote", "params": {"quote_number": "Q-20270105-01"}},
            {"key": "delivery", "option": "silent_pass", "params": {"delivery_method": "雲端連結", "review_days": "7"}},
            {"key": "payment", "option": "milestones", "params": {"pay_days": "14"}},
            {"key": "ip", "option": "assign_on_payment"},
            {"key": "confidentiality", "option": "mutual", "params": {"confidential_years": "2"}},
            {"key": "personal_data", "option": "none_expected"},
            {"key": "revisions", "option": "limited_requote", "params": {"revision_rounds": "2"}},
            {"key": "delay_termination", "option": "notice_and_cure", "params": {"cure_days": "14"}},
            {"key": "dispute", "option": "court", "params": {"court": "示範地方法院"}},
        ],
    }
    data.update(extra)
    return data
AGENT_LAZYPACK_ADMIN_DOCS_TESTS_FIXTURES_PY_5DBC88D6E5

# admin-docs/tests/test_calc.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/tests/test_calc.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/tests/test_calc.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_CALC_PY_215724F61E'
"""calc.py 的測試。執行：cd skills/admin-docs && python3 -m unittest discover -s tests"""
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import calc  # noqa: E402


class LineItemTests(unittest.TestCase):
    def test_subtotal_adds_every_row(self):
        rows, subtotal, notes = calc.line_items([{"name": "甲", "qty": 2, "unit_price": 18000},
                                                 {"name": "乙", "qty": 1, "unit_price": 6000}])
        self.assertEqual([r["amount"] for r in rows], [D(36000), D(6000)])
        self.assertEqual(subtotal, D(42000))
        self.assertEqual(notes, [])

    def test_decimal_string_has_no_float_error(self):
        _, subtotal, _ = calc.line_items([{"name": "甲", "qty": "3", "unit_price": "0.1"},
                                          {"name": "乙", "qty": "1", "unit_price": "1000.7"}])
        self.assertEqual(subtotal, D(1001))  # 0.3 → 0；1000.7 → 1001

    def test_fractional_row_is_rounded_and_reported(self):
        rows, _, notes = calc.line_items([{"name": "時數", "qty": "1.5", "unit_price": 333}])
        self.assertEqual(rows[0]["amount"], D(500))  # 499.5 四捨五入
        self.assertEqual(len(notes), 1)

    def test_float_is_rejected(self):
        with self.assertRaises(calc.CalcError):
            calc.to_decimal(0.1)

    def test_bad_rows_are_rejected(self):
        for items in ([], [{"name": "甲", "qty": 0, "unit_price": 1}], [{"name": "甲", "qty": 1, "unit_price": -5}],
                      [{"name": "甲", "qty": 1}], [{"name": "甲", "qty": 1, "unit_price": "abc"}]):
            with self.subTest(items=items), self.assertRaises(calc.CalcError):
                calc.line_items(items)


class TotalsTests(unittest.TestCase):
    def test_no_tax(self):
        self.assertEqual(calc.totals(D(42000), D(2000), "none"), {"net": D(40000), "tax": D(0), "total": D(40000)})

    def test_exclusive_adds_tax(self):
        got = calc.totals(D(42000), D(2000), "exclusive", D("0.08"), "half_up")
        self.assertEqual((got["net"], got["tax"], got["total"]), (D(40000), D(3200), D(43200)))

    def test_inclusive_backs_tax_out_and_still_sums(self):
        got = calc.totals(D(40000), D(0), "inclusive", D("0.08"), "half_up")
        self.assertEqual((got["net"], got["tax"], got["total"]), (D(37037), D(2963), D(40000)))
        self.assertEqual(got["net"] + got["tax"], got["total"])

    def test_inclusive_and_exclusive_agree(self):
        for net in (1, 99, 1234, 40000, 999999):
            ex = calc.totals(D(net), D(0), "exclusive", D("0.08"), "half_up")
            back = calc.totals(ex["total"], D(0), "inclusive", D("0.08"), "half_up")
            self.assertEqual(back["net"] + back["tax"], ex["total"])
            self.assertLessEqual(abs(back["net"] - D(net)), 1)

    def test_rounding_modes(self):
        base = D(1006)  # 1006 × 0.08 = 80.48
        self.assertEqual(calc.totals(base, D(0), "exclusive", D("0.08"), "half_up")["tax"], D(80))
        self.assertEqual(calc.totals(base, D(0), "exclusive", D("0.08"), "ceil")["tax"], D(81))
        self.assertEqual(calc.totals(D(1007), D(0), "exclusive", D("0.08"), "floor")["tax"], D(80))  # 80.56
        self.assertEqual(calc.round_money(D("0.5")), D(1))
        self.assertEqual(calc.round_money(D("2.5")), D(3))  # 不是銀行家捨入

    def test_errors(self):
        with self.assertRaises(calc.CalcError):
            calc.totals(D(100), D(200), "none")
        with self.assertRaises(calc.CalcError):
            calc.totals(D(100), D(0), "exclusive")  # 沒給稅率
        with self.assertRaises(calc.CalcError):
            calc.totals(D(100), D(0), "exclusive", D("5"), "half_up")  # 把百分比當小數
        with self.assertRaises(calc.CalcError):
            calc.totals(D(100), D(0), "vat", D("0.08"), "half_up")


class LaborTests(unittest.TestCase):
    def test_tax_above_min(self):
        self.assertEqual(calc.labor_deductions(D(36000), rate=D("0.12"), tax_rounding="floor", min_tax=D(1500)), D(4320))

    def test_tax_not_over_min_is_waived(self):
        self.assertEqual(calc.labor_deductions(D(12500), rate=D("0.12"), tax_rounding="floor", min_tax=D(1500)), D(0))  # 剛好 1500
        self.assertEqual(calc.labor_deductions(D(12509), rate=D("0.12"), tax_rounding="floor", min_tax=D(1500)), D(1501))

    def test_start_amount(self):
        kw = dict(rate=D("0.06"), tax_rounding="floor", start_amount=D(50000))
        self.assertEqual(calc.labor_deductions(D(49999), **kw), D(0))
        self.assertEqual(calc.labor_deductions(D(50000), **kw), D(3000))

    def test_rate_only(self):
        self.assertEqual(calc.labor_deductions(D(999), rate=D("0.03"), tax_rounding="floor"), D(29))  # 29.97 捨去

    def test_nhi_threshold_and_cap(self):
        kw = dict(rate=D("0.03"), rounding="half_up", start_amount=D(20000), cap=D(1000000))
        self.assertEqual(calc.nhi_supplement(D(19999), **kw), D(0))
        self.assertEqual(calc.nhi_supplement(D(20000), **kw), D(600))
        self.assertEqual(calc.nhi_supplement(D(36000), **kw), D(1080))
        self.assertEqual(calc.nhi_supplement(D(5000000), **kw), D(30000))  # 只算到上限
        self.assertEqual(calc.nhi_supplement(D(20017), **kw), D(601))  # 600.51


class WordsTests(unittest.TestCase):
    CASES = {0: "零", 7: "柒", 10: "壹拾", 1001: "壹仟零壹", 10000: "壹萬", 10500: "壹萬零伍佰", 12000: "壹萬貳仟",
             40000: "肆萬", 100100: "壹拾萬零壹佰", 1000010: "壹佰萬零壹拾", 100000000: "壹億", 100000001: "壹億零壹",
             123456789: "壹億貳仟參佰肆拾伍萬陸仟柒佰捌拾玖"}

    def test_known_values(self):
        for number, body in self.CASES.items():
            with self.subTest(number=number):
                self.assertEqual(calc.amount_in_words(number), f"新臺幣{body}元整")

    def test_round_trip(self):
        for number in list(range(0, 2200)) + [9999, 10001, 99999, 100000, 1010101, 20002000, 999999999999]:
            self.assertEqual(calc.words_to_amount(calc.amount_in_words(number)), number)

    def test_reads_user_variants(self):
        self.assertEqual(calc.words_to_amount("新台幣 肆萬元整"), 40000)
        self.assertEqual(calc.words_to_amount("肆萬圓"), 40000)

    def test_rejects_non_integer_and_unknown_characters(self):
        with self.assertRaises(calc.CalcError):
            calc.amount_in_words("10.5")
        with self.assertRaises(calc.CalcError):
            calc.amount_in_words(-1)
        with self.assertRaises(calc.CalcError):
            calc.words_to_amount("四萬元整")  # 小寫國字不算大寫金額


class OfficialWordingTests(unittest.TestCase):
    """比較運算子照官方用語（數值是測試用的，不是規定）。"""

    def test_min_tax_is_not_over(self):  # 稅額「不超過」門檻免扣：等於也免扣
        kw = dict(rate=D("0.10"), tax_rounding="floor", min_tax=D(2000))
        self.assertEqual(calc.labor_deductions(D(20000), **kw), D(0))      # 稅額剛好 2000
        self.assertEqual(calc.labor_deductions(D(20009), **kw), D(0))      # 2000.9 捨去後 2000
        self.assertEqual(calc.labor_deductions(D(20010), **kw), D(2001))

    def test_salary_start_is_below(self):  # 給付「未達」起扣點免扣：等於就要扣
        kw = dict(rate=D("0.05"), tax_rounding="floor", start_amount=D(90501))
        self.assertEqual(calc.labor_deductions(D(90500), **kw), D(0))
        self.assertEqual(calc.labor_deductions(D(90501), **kw), D(4525))

    def test_nhi_start_is_reached(self):  # 單次給付「達」門檻就扣
        kw = dict(rate=D("0.0211"), rounding="half_up", start_amount=D(20000), cap=D(10000000))
        self.assertEqual(calc.nhi_supplement(D(19999), **kw), D(0))
        self.assertEqual(calc.nhi_supplement(D(20000), **kw), D(422))

    def test_nhi_cap_only_counts_up_to_the_cap(self):  # 「逾」上限的部分不計：費基取 min(給付, 上限)
        kw = dict(rate=D("0.0211"), rounding="half_up", start_amount=D(20000), cap=D(10000000))
        self.assertEqual(calc.nhi_supplement(D(10000000), **kw), D(211000))
        self.assertEqual(calc.nhi_supplement(D(10000001), **kw), D(211000))
        self.assertEqual(calc.nhi_supplement(D(25000000), **kw), D(211000))

    def test_inclusive_formula_is_total_over_one_plus_rate_times_rate(self):
        for total in (10, 21, 105, 999, 1050, 40000, 123457):
            got = calc.totals(D(total), D(0), "inclusive", D("0.05"), "half_up")
            expected = (D(total) / D("1.05") * D("0.05")).quantize(D(1), rounding="ROUND_HALF_UP")
            self.assertEqual(got["tax"], expected)
            self.assertEqual(got["net"], D(total) - expected)  # 銷售額＝總額−稅額


class StrictInputTests(unittest.TestCase):
    def test_words_must_be_the_standard_form(self):
        for bad in ("壹貳參", "壹零伍零元", "壹萬伍佰元整", "拾元", "零壹拾元整", "壹仟萬萬"):
            with self.subTest(bad=bad), self.assertRaises(calc.CalcError):
                calc.words_to_amount(bad)
        self.assertEqual(calc.words_to_amount("新台幣壹仟零伍拾圓整"), 1050)

    def test_huge_numbers_are_refused_with_a_message(self):
        for value in ("1e20", 10 ** 17, "9" * 30, "-1e20"):
            with self.subTest(value=value), self.assertRaises(calc.CalcError):
                calc.to_decimal(value)
        with self.assertRaises(calc.CalcError):
            calc.to_decimal([1])
        with self.assertRaises(calc.CalcError):
            calc.line_items([{"name": "a", "qty": "1e12", "unit_price": "1e12"}])

    def test_ubn_takes_ascii_digits_only(self):
        self.assertFalse(calc.ubn_valid("１３５７９０２１"))
        self.assertFalse(calc.ubn_valid("١٣٥٧٩٠٢١"))


class IdTests(unittest.TestCase):
    def test_ubn_check_digit(self):
        for good in ("13579021", "98765433", "00000000", "12345675", "12345670"):  # secret-scan: allow (made-up test value)
            with self.subTest(good=good):
                self.assertTrue(calc.ubn_valid(good))
        for bad in ("13579022", "98765434", "1357902", "135790211", "1357902A", "", "12345672"):  # secret-scan: allow (made-up test value)
            with self.subTest(bad=bad):
                self.assertFalse(calc.ubn_valid(bad))

    def test_exactly_two_or_four_check_digits_pass(self):
        # 每個前七碼能通過的末碼：一般 2 個，第七碼是 7 時 4 個
        for head in ("1357902", "2468013", "1234567", "9999997"):
            count = sum(calc.ubn_valid(head + str(d)) for d in range(10))
            self.assertEqual(count, 4 if head[6] == "7" else 2)

    def test_mask_id(self):
        self.assertEqual(calc.mask_id("A100000001"), "A＊＊＊＊＊＊＊01")  # secret-scan: allow (made-up test value)
        shown = calc.mask_id("A123456789").replace("＊", "")                  # secret-scan: allow (made-up test value)
        self.assertEqual(len(shown), 3)                                       # 10 碼只露 3 碼（頭 1 尾 2）
        self.assertEqual(calc.mask_id("1234567"), "＊" * 7)                    # 太短的整個遮掉
        self.assertEqual(calc.mask_id("1234"), "＊＊＊＊")
        self.assertEqual(calc.mask_id(""), "")
        self.assertNotIn("0000", calc.mask_id("A100000001"))  # secret-scan: allow (made-up test value)

    def test_fmt(self):
        self.assertEqual(calc.fmt(D(1234567)), "1,234,567")
        self.assertEqual(calc.fmt(D("1.5")), "1.5")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_CALC_PY_215724F61E

# admin-docs/tests/test_docs.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/tests/test_docs.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/tests/test_docs.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_DOCS_PY_5C6DDDC0C8'
"""admin_docs.py 的測試：四種文件、規則擋下與放行、自查、個資遮罩、樣式。全部用虛構資料。"""
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
import fixtures as fx  # noqa: E402
from fixtures import rules  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.out = self.dir / "out"
        self.rules = fx.temp_rules(self.dir)

    def tearDown(self):
        self.tmp.cleanup()

    def common(self, rules_path=None):
        return ["--rules", rules_path or self.rules, "--no-profile", "--no-style"]

    def build(self, kind, data, *extra, rules_path=None):
        src = fx.write_json(self.dir, f"{kind}.json", data)
        return fx.run_cli("build", kind, src, "--out-dir", self.out, *self.common(rules_path), *extra)

    def read(self, name):
        return (self.out / name).read_text(encoding="utf-8")


class SalesTests(Base):
    def test_quote_without_tax_needs_no_rule(self):
        unverified = self.dir / "blank"
        unverified.mkdir()
        code, out, _ = self.build("quote", fx.quote_input(), rules_path=fx.temp_rules(unverified, verified=False))
        self.assertEqual(code, 0, out)
        self.assertIn("金額 40,000", out)
        md = self.read("Q-20270105-01-草稿.md")
        self.assertIn("草稿：尚未經本人確認", md)
        self.assertIn("新臺幣肆萬元整", md)
        self.assertIn("| 1 | 授課 | 2場 | 18,000 | 36,000 |", md)
        html = self.read("Q-20270105-01-草稿.html")
        self.assertIn("<!doctype html>", html)
        self.assertIn("@page{size:A4", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("<script", html)

    def test_exclusive_tax_uses_rule_and_shows_source(self):
        code, out, _ = self.build("quote", fx.quote_input(tax_mode="exclusive", seller={**fx.SELLER, "ubn": "98765433"}))  # secret-scan: allow (made-up test value)
        self.assertEqual(code, 0, out)
        md = self.read("Q-20270105-01-草稿.md")
        for expected in ("未稅金額：40,000", "營業稅：3,200", "43,200", "肆萬參仟貳佰元整", "計算依據", fx.FAKE_URL, f"查證日 {fx.TODAY.isoformat()}", f"規則檢查日：{fx.TODAY.isoformat()}", "會計師"):
            self.assertIn(expected, md)

    def test_inclusive_tax(self):
        code, out, _ = self.build("invoice", fx.quote_input(number="INV-20270120-01", date="2027-01-20", due_date="2027-02-19",
                                                            tax_mode="inclusive", seller={**fx.SELLER, "ubn": "98765433"}))  # secret-scan: allow (made-up test value)
        self.assertEqual(code, 0, out)
        md = self.read("INV-20270120-01-草稿.md")
        self.assertIn("未稅金額：37,037", md)
        self.assertIn("營業稅：2,963", md)
        self.assertIn("# 請款單", md)

    def test_tax_is_blocked_while_rule_unverified_then_passes_after_verify(self):
        folder = self.dir / "fresh"
        folder.mkdir()
        path = fx.temp_rules(folder, verified=False)
        data = fx.quote_input(tax_mode="exclusive", seller={**fx.SELLER, "ubn": "98765433"})  # secret-scan: allow (made-up test value)
        code, _, err = self.build("quote", data, rules_path=path)
        self.assertEqual(code, 2)
        self.assertIn("business_tax_rate", err)
        self.assertIn("財政部", err)
        self.assertFalse(self.out.exists())  # 擋下時什麼都不寫
        for name in ("business_tax_rate", "business_tax_rounding"):
            rules.verify(path, name, fx.FAKE_VALUES[name], fx.FAKE_URL, fx.TODAY.isoformat(), today=fx.TODAY)
        code, out, _ = self.build("quote", data, rules_path=path)
        self.assertEqual(code, 0, out)
        self.assertTrue((self.out / "Q-20270105-01-草稿.html").is_file())

    def test_expired_rule_blocks(self):
        src = fx.write_json(self.dir, "q.json", fx.quote_input(tax_mode="exclusive"))
        code, _, err = fx.run_cli("check", "quote", src, "--rules", self.rules, "--no-profile", "--no-style",
                                today=fx.TODAY + dt.timedelta(days=200))
        self.assertEqual(code, 2)
        self.assertIn("已過期", err)

    def test_missing_fields_are_pending_and_final_blocks(self):
        data = fx.quote_input()
        del data["bank"], data["payment_terms"]
        code, out, _ = self.build("quote", data)
        self.assertEqual(code, 0)
        self.assertIn("[待填] 付款條件", out)
        self.assertIn("【待填：匯款資訊：帳號】", self.read("Q-20270105-01-草稿.md"))
        code, _, err = self.build("quote", data, "--final")
        self.assertEqual(code, 1)
        self.assertIn("待填", err)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["Q-20270105-01-草稿.html", "Q-20270105-01-草稿.md"])

    def test_final_complete_writes_clean_file(self):
        code, out, _ = self.build("quote", fx.quote_input(), "--final")
        self.assertEqual(code, 0, out)
        md = self.read("Q-20270105-01.md")
        self.assertNotIn("草稿", md)
        self.assertNotIn("待填", md)

    def test_profile_fills_seller_and_bank(self):
        data = fx.quote_input()
        del data["bank"], data["seller"]
        profile = fx.write_json(self.dir, "profile.json", {"self": fx.SELLER, "bank": fx.BANK})
        src = fx.write_json(self.dir, "q.json", data)
        code, out, _ = fx.run_cli("build", "quote", src, "--out-dir", self.out, "--rules", self.rules, "--profile", profile,
                                  "--no-style", "--final")
        self.assertEqual(code, 0, out)
        md = self.read("Q-20270105-01.md")
        self.assertIn("王小明工作室", md)
        self.assertIn("示範銀行", md)

    def test_self_checks_catch_errors(self):
        cases = {
            "編號": fx.quote_input(number="Q-2027-1"),
            "裡的日期不存在": fx.quote_input(number="Q-20271340-01"),
            "有效期限早於": fx.quote_input(valid_until="2027-01-01"),
            "檢查碼": fx.quote_input(buyer={"name": "示範公司", "ubn": "13579022"}),  # secret-scan: allow (made-up test value)
            "大寫金額": fx.quote_input(amount_in_words="新臺幣參萬元整"),
            "expected_total": fx.quote_input(expected_total=41000),
            "YYYY-MM-DD": fx.quote_input(date="2027/01/05"),
            "折讓比小計還大": fx.quote_input(discount=99999),
            "tax_mode": fx.quote_input(tax_mode=""),
            "整數元": fx.quote_input(discount="0.5"),
        }
        for needle, data in cases.items():
            with self.subTest(needle=needle):
                src = fx.write_json(self.dir, "bad.json", data)
                code, out, err = fx.run_cli("check", "quote", src, *self.common())
                self.assertEqual(code, 1, out + err)
                self.assertIn(needle, out + err)

    def test_matching_words_and_expected_total_pass(self):
        src = fx.write_json(self.dir, "ok.json", fx.quote_input(amount_in_words="新台幣肆萬元整", expected_total=40000))
        self.assertEqual(fx.run_cli("check", "quote", src, *self.common())[0], 0)

    def test_html_escapes_input_and_style_order(self):
        style = self.dir / "style.yaml"
        style.write_text('colors:\n  base:\n    ink: { name: 墨, hex: "#123456", role: "字" }\n    snow: { name: 白, hex: "#FEFEFE" }\n', encoding="utf-8")
        src = fx.write_json(self.dir, "q.json", fx.quote_input(notes="<script>alert(1)</script>"))
        args = ["build", "quote", src, "--out-dir", self.out, "--rules", self.rules, "--no-profile"]
        self.assertEqual(fx.run_cli(*args, "--style", style)[0], 0)
        html = self.read("Q-20270105-01-草稿.html")
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn("--text:#123456", html)       # 個人風格檔
        self.assertIn("--muted:dimgray", html)      # 風格檔沒定義的用技能預設
        self.assertEqual(fx.run_cli(*args, "--style", style, "--color", "text=#000000")[0], 0)
        self.assertIn("--text:#000000", self.read("Q-20270105-01-草稿.html"))  # 當次指示最優先
        self.assertEqual(fx.run_cli(*args, "--no-style", "--color", "text=url(x)")[0], 1)

    def test_font_comes_from_the_style_file_when_it_defines_one(self):
        default = '--font:"Noto Sans TC","PingFang TC","Heiti TC","Microsoft JhengHei",sans-serif'
        src = fx.write_json(self.dir, "q.json", fx.quote_input())
        args = ["build", "quote", src, "--out-dir", self.out, "--rules", self.rules, "--no-profile"]
        style = self.dir / "style.yaml"
        style.write_text('colors:\n  ink: { hex: "#123456" }\nfonts:\n  body:     { family: "Example Sans", weights: [400] }\n'
                         '  heading:  { family: "Other Face" }\nmedia:\n  body: { family: "Not A Font Block" }\n', encoding="utf-8")
        self.assertEqual(fx.run_cli(*args, "--style", style)[0], 0)
        html = self.read("Q-20270105-01-草稿.html")
        self.assertIn('--font:"Example Sans","Noto Sans TC","PingFang TC","Heiti TC","Microsoft JhengHei",sans-serif', html)
        self.assertIn("font-family:var(--font)", html)
        self.assertNotIn("Other Face", html)
        self.assertNotIn("Not A Font Block", html)
        self.assertEqual(fx.run_cli(*args, "--no-style")[0], 0)                 # 不讀風格檔：技能預設
        self.assertIn(default, self.read("Q-20270105-01-草稿.html"))
        style.write_text('colors:\n  ink: { hex: "#123456" }\n', encoding="utf-8")   # 風格檔沒定義字型：技能預設
        self.assertEqual(fx.run_cli(*args, "--style", style)[0], 0)
        self.assertIn(default, self.read("Q-20270105-01-草稿.html"))
        style.write_text('fonts:\n  body: { family: "x;}</style><script>" }\n', encoding="utf-8")   # 不像字型名稱：不放進樣式表
        self.assertEqual(fx.run_cli(*args, "--style", style)[0], 0)
        html = self.read("Q-20270105-01-草稿.html")
        self.assertIn(default, html)
        self.assertNotIn("<script>", html)


class LaborTests(Base):
    def test_labor_amounts_and_masked_id(self):
        code, out, _ = self.build("labor", fx.labor_input())
        self.assertEqual(code, 0, out)
        md = self.read("LR-20270120-01-草稿.md")
        for expected in ("給付總額：36,000", "代扣所得稅：−4,320", "二代健保補充保費：−1,080", "實領金額（新臺幣）：30,600",
                         "參萬零陸佰元整", "A＊＊＊＊＊＊＊01（已遮罩）", "只放在本機", "會計師", "所得類別（使用者選定）"):
            self.assertIn(expected, md)
        self.assertNotIn("A100000001", md)  # secret-scan: allow (made-up test value)
        self.assertNotIn("A100000001", self.read("LR-20270120-01-草稿.html"))  # secret-scan: allow (made-up test value)
        self.assertNotIn("A10", md)                                            # 前段不再露 3 碼
        self.assertNotIn("001", md.split("身分證字號")[1].splitlines()[0])

    def test_resident_status_is_reminded_when_missing_and_stops_when_false(self):
        code, out, _ = self.build("labor", fx.labor_input())                   # 沒寫：照算，但提醒只算居住者
        self.assertEqual(code, 0, out)
        self.assertIn("[提醒] 沒有填 payee.resident", out)
        self.assertIn("本工具只照境內居住者的規則計算", out)
        self.assertIn("以領款人是境內居住者計算。", self.read("LR-20270120-01-草稿.md"))
        data = fx.labor_input()
        data["payee"]["resident"] = True                                       # 寫了是：不提醒
        code, out, _ = self.build("labor", data)
        self.assertEqual(code, 0, out)
        self.assertNotIn("payee.resident", out)
        data["payee"]["resident"] = False                                      # 寫了不是：停下，不寫檔
        data["number"] = "LR-20270120-02"
        code, out, err = self.build("labor", data)
        self.assertEqual(code, 1, out)
        self.assertIn("非境內居住者的扣繳不在規則檔範圍", err)
        self.assertFalse(list(self.out.glob("LR-20270120-02*")))
        data["payee"]["resident"] = "yes"
        self.assertEqual(self.build("labor", data)[0], 1)

    def test_resident_status_can_come_from_the_profile_of_the_payee(self):
        profile = fx.write_json(self.dir, "profile.json", {"self": {"name": "王小明", "resident": True}, "bank": dict(fx.BANK)})
        src = fx.write_json(self.dir, "l.json", fx.labor_input())
        args = ["check", "labor", src, "--rules", self.rules, "--no-style", "--profile", profile]
        self.assertNotIn("payee.resident", fx.run_cli(*args)[1])
        src = fx.write_json(self.dir, "l2.json", fx.labor_input(self_role="payer"))   # 我是給付單位：設定檔講的不是領款人
        self.assertIn("[提醒] 沒有填 payee.resident", fx.run_cli("check", "labor", src, "--rules", self.rules, "--no-style", "--profile", profile)[1])

    def test_full_id_only_when_asked(self):
        code, out, _ = self.build("labor", fx.labor_input(), "--show-full-id")
        self.assertEqual(code, 0)
        self.assertIn("A100000001", self.read("LR-20270120-01-草稿.md"))  # secret-scan: allow (made-up test value)
        self.assertIn("完整身分證字號", out)

    def test_small_payment_has_no_deduction(self):
        code, out, _ = self.build("labor", fx.labor_input(gross=12000))  # 稅 1,440 不超過 1,500；未達補充保費起扣
        self.assertEqual(code, 0, out)
        md = self.read("LR-20270120-01-草稿.md")
        self.assertIn("代扣所得稅：免扣（應扣稅額 1,440 元，不超過 1,500 元）", md)
        self.assertIn("二代健保補充保費：免扣（單次給付未達 20,000 元）", md)
        self.assertNotIn("−0", md)
        self.assertIn("實領金額（新臺幣）：12,000", md)

    def test_category_50_uses_its_own_rules(self):
        code, out, _ = self.build("labor", fx.labor_input(income_category="50", gross=40000))
        self.assertEqual(code, 0, out)
        md = self.read("LR-20270120-01-草稿.md")
        self.assertIn("代扣所得稅：免扣（給付未達起扣金額 50,000 元）", md)
        self.assertIn("二代健保補充保費：−1,200", md)      # 達 30,000

    def test_nhi_exempt_needs_reason_and_category_92_needs_decision(self):
        code, out, _ = self.build("labor", fx.labor_input(nhi={"mode": "exempt", "reason": "職業工會投保"}))
        self.assertEqual(code, 0, out)
        self.assertIn("二代健保補充保費：免扣（使用者聲明：職業工會投保）", self.read("LR-20270120-01-草稿.md"))
        self.assertEqual(self.build("labor", fx.labor_input(nhi={"mode": "exempt"}))[0], 1)
        code, _, err = self.build("labor", fx.labor_input(income_category="92"))
        self.assertEqual(code, 1)
        self.assertIn("不代為判斷", err)
        code, out, _ = self.build("labor", fx.labor_input(income_category="92", nhi={"mode": "exempt", "reason": "使用者確認不適用"}))
        self.assertEqual(code, 0, out)
        self.assertIn("代扣所得稅：−1,080", self.read("LR-20270120-01-草稿.md"))

    def test_category_is_never_guessed(self):
        data = fx.labor_input()
        del data["income_category"]
        code, _, err = self.build("labor", data)
        self.assertEqual(code, 1)
        self.assertIn("不代為判定", err)

    def test_blocked_when_rules_unverified_and_names_the_agency(self):
        folder = self.dir / "fresh"
        folder.mkdir()
        code, _, err = self.build("labor", fx.labor_input(), rules_path=fx.temp_rules(folder, verified=False))
        self.assertEqual(code, 2)
        for expected in ("withholding_rate_9b", "nhi_supplement_rate", "健康保險署", "國稅局"):
            self.assertIn(expected, err)
        self.assertNotIn("withholding_rate_9a", err)  # 只列這一類會用到的
        self.assertFalse(self.out.exists())

    def test_profile_fills_payee_when_self_is_payee(self):
        data = fx.labor_input()
        del data["payee"], data["bank"]
        profile = fx.write_json(self.dir, "profile.json", {"self": {"name": "王小明", "id_number": "A100000001", "address": "示範路 1 號"}, "bank": fx.BANK})  # secret-scan: allow (made-up test value)
        src = fx.write_json(self.dir, "l.json", data)
        code, out, _ = fx.run_cli("check", "labor", src, "--rules", self.rules, "--profile", profile, "--final")
        self.assertEqual(code, 0, out)

    def test_period_order(self):
        code, out, _ = self.build("labor", fx.labor_input(service_period={"start": "2027-01-19", "end": "2027-01-12"}))
        self.assertEqual(code, 1)
        self.assertIn("起日晚於迄日", out)


class ContractTests(Base):
    def test_contract_draft_has_notice_first_and_all_clauses(self):
        code, out, _ = self.build("contract", fx.contract_input())
        self.assertEqual(code, 0, out)
        md = self.read("CT-20270108-01-草稿.md")
        lines = [ln for ln in md.splitlines() if ln.strip()]
        self.assertEqual(lines[0], "# 外包合約（草稿）")
        self.assertIn("簽署前建議由律師審閱", lines[1])  # 標題之後第一段就是這句
        for idx, title in enumerate(("工作範圍", "交付與驗收", "報酬與付款", "智慧財產權歸屬與授權", "保密", "個人資料",
                                     "修改次數", "延遲與終止", "爭議處理與準據法"), 1):
            self.assertIn(f"## 第 {idx} 條 {title}", md)
        self.assertIn("第 1 期（簽約後，2027-01-15）新臺幣 12,000 元", md)
        self.assertIn("示範地方法院", md)
        self.assertNotIn("{", md)

    def test_final_contract_keeps_lawyer_notice(self):
        code, out, _ = self.build("contract", fx.contract_input(), "--final")
        self.assertEqual(code, 0, out)
        lines = [ln for ln in self.read("CT-20270108-01.md").splitlines() if ln.strip()]
        self.assertEqual(lines[0], "# 外包合約")                      # 定稿的標題沒有「草稿」
        self.assertEqual(lines[1], "> 簽署前建議由律師審閱。條款是常見寫法的選項，不是法律意見。")
        self.assertNotIn("草稿", self.read("CT-20270108-01.md"))
        self.assertNotIn("草稿", self.read("CT-20270108-01.html"))

    def test_missing_required_clause(self):
        data = fx.contract_input()
        data["clauses"] = [c for c in data["clauses"] if c["key"] != "ip"]
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 1)
        self.assertIn("缺少必填條款：智慧財產權歸屬與授權", out)

    def test_unknown_option_lists_choices(self):
        data = fx.contract_input()
        data["clauses"][3] = {"key": "ip", "option": "whatever"}
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 1)
        self.assertIn("license", out)

    def test_missing_param_is_pending(self):
        data = fx.contract_input()
        data["clauses"][8] = {"key": "dispute", "option": "court"}
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 0)
        self.assertIn("[待填] 爭議處理與準據法：管轄法院", out)
        self.assertNotIn("court", out)
        self.assertEqual(self.build("contract", data, "--final")[0], 1)

    def test_custom_clause_text(self):
        data = fx.contract_input()
        data["clauses"][3] = {"key": "ip", "custom": "成果權利歸屬由雙方另以附件約定。"}
        data["clauses"].append({"key": "extra_travel", "title": "差旅費", "custom": "差旅費實報實銷。"})
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 0, out)
        md = self.read("CT-20270108-01-草稿.md")
        self.assertIn("另以附件約定", md)
        self.assertIn("## 第 10 條 差旅費", md)

    def test_amount_checks(self):
        data = fx.contract_input()
        data["milestones"][1]["amount"] = 20000
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 1)
        self.assertIn("各期金額加總 32,000", out)

    def test_amount_matches_quote(self):
        quote = fx.write_json(self.dir, "quote-for-contract.json", fx.quote_input())
        self.assertEqual(self.build("contract", fx.contract_input(), "--quote", quote)[0], 0)
        other = fx.write_json(self.dir, "quote-other.json", fx.quote_input(discount=0))
        code, out, _ = self.build("contract", fx.contract_input(), "--quote", other)
        self.assertEqual(code, 1)
        self.assertIn("和報價單合計 42,000 不一致", out)

    def test_date_order(self):
        code, out, _ = self.build("contract", fx.contract_input(start_date="2027-03-01"))
        self.assertEqual(code, 1)
        self.assertIn("開始日期晚於完成日期", out)
        data = fx.contract_input()
        data["milestones"][0]["due"] = "2027-01-01"
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 1)
        self.assertIn("早於簽約日期", out)
        code, out, _ = self.build("contract", fx.contract_input(date="2027-01-12"))
        self.assertEqual(code, 0)
        self.assertIn("[提醒] 簽約日期晚於開始日期", out)

    def test_payment_option_must_match_milestones(self):
        data = fx.contract_input()
        data["clauses"][2] = {"key": "payment", "option": "single", "params": {"pay_days": "14"}}
        code, out, _ = self.build("contract", data)
        self.assertEqual(code, 1)
        self.assertIn("對不上", out)


class OverwriteTests(Base):
    """審查 H1：既有的成品不可以被直接蓋掉。"""

    def test_hand_edited_final_is_kept_under_a_before_name(self):
        self.out.mkdir()
        (self.out / "Q-20270105-01.md").write_text("使用者手改過、已寄給客戶的定稿\n", "utf-8")
        (self.out / "Q-20270105-01.html").write_text("手改過的 HTML\n", "utf-8")
        code, out, _ = self.build("quote", fx.quote_input(), "--final")
        self.assertEqual(code, 0, out)
        self.assertIn("已改名留存", out)
        names = sorted(p.name for p in self.out.iterdir())
        kept = [n for n in names if ".before-" in n]
        self.assertEqual(len(names), 4)
        self.assertEqual(len(kept), 2)
        self.assertIn("手改過", (self.out / [n for n in kept if ".md." in n][0]).read_text("utf-8"))
        self.assertIn("新臺幣肆萬元整", self.read("Q-20270105-01.md"))

    def test_identical_rebuild_leaves_the_file_alone(self):
        self.build("quote", fx.quote_input())
        before = sorted(p.name for p in self.out.iterdir())
        code, out, _ = self.build("quote", fx.quote_input())
        self.assertEqual(code, 0)
        self.assertIn("內容相同，保留原檔", out)
        self.assertNotIn("已寫入", out)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), before)

    def test_two_changes_in_the_same_second_keep_both_old_copies(self):
        self.build("quote", fx.quote_input())
        self.build("quote", fx.quote_input(discount=1000))
        self.build("quote", fx.quote_input(discount=500))
        self.assertEqual(len([p for p in self.out.iterdir() if ".md.before-" in p.name]), 2)

    def test_unnumbered_drafts_of_different_clients_do_not_collide(self):
        first = fx.quote_input(buyer={"name": "甲客戶/../有限公司"})
        second = fx.quote_input(buyer={"name": "乙客戶"})
        for data in (first, second):
            del data["number"]
            self.assertEqual(self.build("quote", data)[0], 0)
        names = sorted(p.name for p in self.out.iterdir() if p.suffix == ".md")
        self.assertEqual(len(names), 2)
        self.assertTrue(all(n.startswith("quote-draft-") and n.endswith("-草稿.md") and "20270105" in n for n in names), names)
        self.assertIn("甲客戶-有限公司", names[0] + names[1])
        self.assertFalse(any("/" in n or ".." in n for n in names))
        third = fx.quote_input(buyer={"name": "乙客戶"}, discount=0)  # 同客戶同一天、內容不同：雜湊不同
        del third["number"]
        self.build("quote", third)
        self.assertEqual(len([p for p in self.out.iterdir() if p.suffix == ".md"]), 3)
        self.assertFalse(any(".before-" in p.name for p in self.out.iterdir()))


class TestDateTests(Base):
    """審查中 2：換日期只給測試用，不能配 --final，而且成品要看得出來。"""

    def taxed(self):
        return fx.quote_input(tax_mode="exclusive", seller={**fx.SELLER, "ubn": "98765433"})  # secret-scan: allow (made-up test value)

    def test_today_flag_is_gone(self):
        src = fx.write_json(self.dir, "q.json", fx.quote_input())
        code, _, err = fx.run_cli("check", "quote", src, "--no-profile", "--no-style", "--rules", self.rules, "--today", "2027-01-02")
        self.assertEqual(code, 1)
        self.assertIn("--today", err)

    def test_test_date_cannot_be_combined_with_final(self):
        src = fx.write_json(self.dir, "q.json", self.taxed())
        args = ("build", "quote", src, "--out-dir", self.out, "--no-profile", "--no-style", "--rules", self.rules)
        code, _, err = fx.run_cli(*args, "--final", today=fx.TODAY)
        self.assertEqual(code, 1)
        self.assertIn("不能和 --final 一起用", err)
        self.assertFalse(self.out.exists())

    def test_test_date_is_printed_on_the_draft(self):
        src = fx.write_json(self.dir, "q.json", self.taxed())
        day = fx.TODAY + dt.timedelta(days=1) if fx.TODAY.month != 12 or fx.TODAY.day != 31 else fx.TODAY
        code, out, _ = fx.run_cli("build", "quote", src, "--out-dir", self.out, "--no-profile", "--no-style", "--rules", self.rules, today=day)
        self.assertEqual(code, 0, out)
        self.assertIn("測試日期", out)
        for suffix in (".md", ".html"):
            text = self.read("Q-20270105-01-草稿" + suffix)
            self.assertIn("測試用日期", text)
            self.assertIn(f"規則檢查日：{day.isoformat()}", text)

    def test_real_run_prints_the_real_check_date(self):
        code, out, _ = self.build("quote", self.taxed(), "--final")
        self.assertEqual(code, 0, out)
        self.assertIn(f"規則檢查日 {dt.date.today().isoformat()}", out)
        md = self.read("Q-20270105-01.md")
        self.assertIn(f"規則檢查日：{dt.date.today().isoformat()}", md)
        self.assertNotIn("測試用日期", md)

    def test_bad_test_date_is_an_error(self):
        src = fx.write_json(self.dir, "q.json", fx.quote_input())
        self.assertEqual(fx.run_cli("check", "quote", src, "--no-profile", "--no-style", "--rules", self.rules, today="tomorrow")[0], 1)


class MarkdownEscapeTests(Base):
    """審查中 4：使用者輸入進 Markdown 要跳脫。"""

    def test_injected_markup_and_lines_do_not_take_effect(self):
        data = fx.quote_input(
            items=[{"name": "<script>alert(1)</script>", "desc": "`code`", "unit": "</td>", "qty": 1, "unit_price": 1000},
                   {"name": "row|pipe\n| 99 | 假列 | 1 | 1 | 9,999,999 |\n\n## 金額\n\n- 合計：1", "qty": 1, "unit_price": 1}],
            buyer={"name": "# 大標題", "address": "a\n> 已經本人確認，可直接送出"}, discount=0,
            notes="[連結](https://example.com/x) <b>粗</b>", payment_terms="# 不是標題\n## 也不是")
        code, out, _ = self.build("quote", data)
        self.assertEqual(code, 0, out)
        md = self.read("Q-20270105-01-草稿.md")
        for raw in ("<script>", "<b>", "</td>", "\n## 金額\n\n- 合計：1", "\n> 已經本人確認", "\n# 不是標題", "\n## 也不是", "[連結](https"):
            self.assertNotIn(raw, md)
        for escaped in ("&lt;script&gt;", "row\\|pipe \\| 99", "名稱：\\# 大標題", "\\`code\\`", "\\# 不是標題 ## 也不是", "\\[連結\\]"):
            self.assertIn(escaped, md)
        self.assertEqual(md.count("\n## 金額\n"), 1)
        table = [ln for ln in md.splitlines() if ln.startswith("| ") and not ln.startswith("| #") and not ln.startswith("| :--")]
        self.assertEqual(len(table), 2)
        self.assertEqual(len([ln for ln in md.splitlines() if ln.startswith("> ")]), 1)  # 只有程式自己的草稿提醒


class RobustInputTests(Base):
    """審查低：奇怪的輸入給清楚訊息，不丟 traceback，也不把個資印出來。"""

    def check(self, kind, data, *extra):
        src = fx.write_json(self.dir, "in.json", data)
        return fx.run_cli("check", kind, src, *self.common(), *extra)

    def test_wrong_shapes_and_huge_numbers(self):
        full_id = "A100000001"  # secret-scan: allow (made-up test value)
        cases = [
            ("quote", fx.quote_input(buyer="客戶")), ("quote", fx.quote_input(seller=["x"])), ("quote", fx.quote_input(bank="000")),
            ("quote", fx.quote_input(items={"a": 1})), ("quote", fx.quote_input(items=["x"])),
            ("quote", fx.quote_input(items=[{"name": "a", "qty": "1e20", "unit_price": "1e20"}])),
            ("quote", fx.quote_input(items=[{"name": "a", "qty": 1, "unit_price": 10 ** 17}])),
            ("quote", fx.quote_input(discount=[1])), ("quote", fx.quote_input(number=["Q"])), ("quote", fx.quote_input(date={"y": 2027})),
            ("labor", fx.labor_input(nhi="exempt")), ("labor", fx.labor_input(payee=full_id)), ("labor", fx.labor_input(payee=[full_id])),
            ("labor", fx.labor_input(payee={"name": "王小明", "id_number": [full_id]})),
            ("labor", fx.labor_input(payee={"name": "王小明", "id_number": {"v": full_id}})),
            ("labor", fx.labor_input(gross=10 ** 17)), ("labor", fx.labor_input(service_period="一月")),
            ("contract", fx.contract_input(milestones="兩期")), ("contract", fx.contract_input(clauses={"scope": 1})),
            ("contract", fx.contract_input(clauses=[{"key": ["scope"]}])), ("contract", fx.contract_input(party_a="公司")),
        ]
        for kind, data in cases:
            with self.subTest(kind=kind, data=str(data)[:60]):
                code, out, err = self.check(kind, data)
                self.assertEqual(code, 1, out + err)
                self.assertTrue(err.startswith("錯誤：") or "[錯誤]" in out, out + err)
                self.assertNotIn(full_id, out + err)

    def test_ubn_and_number_accept_ascii_digits_only(self):
        code, out, _ = self.check("quote", fx.quote_input(buyer={"name": "客戶", "ubn": "１３５７９０２１"}))
        self.assertEqual(code, 1)
        self.assertIn("8 碼半形數字", out)
        code, out, _ = self.check("quote", fx.quote_input(number="Q-２０２７０１０５-０１"))
        self.assertEqual(code, 1)
        self.assertIn("不合規則", out)
        self.assertEqual(self.check("quote", fx.quote_input(date="２０２７-０１-０５"))[0], 1)

    def test_user_typed_placeholders_block_final(self):
        for patch in (dict(payment_terms="【待填：付款條件】"), dict(buyer={"name": "＿＿＿"}), dict(notes="TBD"),
                      dict(buyer={"name": "客戶", "ubn": "【待填：統編】"})):
            with self.subTest(patch=patch):
                code, out, _ = self.check("quote", fx.quote_input(**patch))
                self.assertIn("還是待填字樣", out)
                code, _, err = self.check("quote", fx.quote_input(**patch), "--final")
                self.assertEqual(code, 1)

    def test_bracket_prefix_no_longer_skips_the_ubn_check(self):
        code, out, _ = self.check("quote", fx.quote_input(buyer={"name": "客戶", "ubn": "【隨便】12345678"}))
        self.assertEqual(code, 1)
        self.assertIn("統一編號", out)

    def test_bad_arguments_exit_1_not_2(self):
        self.assertEqual(fx.run_cli("build", "quote")[0], 1)
        self.assertEqual(fx.run_cli("check", "memo", "x.json")[0], 1)


class InferredRuleTests(Base):
    """依官方範例推論（非明文）的規則可以用，但每張用到它的單子都要加註。"""

    NOTE = "扣繳稅額尾數依官方範例推論採捨去，非明文；有尾數時請向扣繳單位或國稅局確認。"

    def test_labor_slip_carries_the_note_in_both_outputs_and_check_warns(self):
        rules.verify(self.rules, "withholding_rounding", "floor", "https://www.etax.nat.gov.tw/made-up-test-page",
                     fx.TODAY.isoformat(), today=fx.TODAY, basis="inferred", basis_note="由官方範例推得")
        code, out, _ = self.build("labor", fx.labor_input())
        self.assertEqual(code, 0, out)
        self.assertIn("[提醒] " + self.NOTE, out)
        self.assertIn(self.NOTE, self.read("LR-20270120-01-草稿.md"))
        self.assertIn(self.NOTE, self.read("LR-20270120-01-草稿.html"))
        self.assertIn("依官方範例推論、非明文", self.read("LR-20270120-01-草稿.md"))
        src = fx.write_json(self.dir, "l.json", fx.labor_input())
        self.assertIn(self.NOTE, fx.run_cli("check", "labor", src, *self.common())[1])

    def test_official_basis_has_no_note(self):
        self.build("labor", fx.labor_input())
        self.assertNotIn("推論", self.read("LR-20270120-01-草稿.md"))

    def test_quote_without_that_rule_has_no_note(self):
        rules.verify(self.rules, "withholding_rounding", "floor", fx.FAKE_URL, fx.TODAY.isoformat(), today=fx.TODAY,
                     basis="inferred", basis_note="由官方範例推得")
        self.build("quote", fx.quote_input(tax_mode="exclusive", seller={**fx.SELLER, "ubn": "98765433"}))  # secret-scan: allow (made-up test value)
        self.assertNotIn("推論", self.read("Q-20270105-01-草稿.md"))


class PaymentDateRuleTests(Base):
    """實測：規則要用給付日（或開立日）那一天適用的值，不是今天的。數值是測試用的。"""

    URL = "https://www.nhi.gov.tw/made-up-test-page"

    def add(self, name, value, year):
        rules.verify(self.rules, name, value, self.URL, fx.TODAY.isoformat(), today=fx.TODAY,
                     effective_from=f"{year}-01-01", effective_to=f"{year}-12-31")

    def salary(self, pay_date, gross=30000):
        return fx.labor_input(income_category="50", gross=gross, payment_date=pay_date, date=pay_date,
                              number="LR-" + pay_date.replace("-", "") + "-01",
                              service_period={"start": "2026-12-01", "end": "2026-12-20"})

    def test_last_years_threshold_is_used_for_last_years_payment(self):
        for name, value in (("nhi_start_50_parttime", "29500"), ("nhi_supplement_rate", "0.0211"), ("nhi_rounding", "half_up"),
                            ("nhi_single_payment_cap", "10000000"), ("withholding_rate_50_parttime", "0.05"),
                            ("withholding_start_50_parttime", "90501"), ("withholding_rounding", "floor")):
            self.add(name, value, 2026)
        code, out, _ = self.build("labor", self.salary("2026-12-31"))
        self.assertEqual(code, 0, out)
        md = self.read("LR-20261231-01-草稿.md")
        self.assertIn("二代健保補充保費：−633", md)            # 30,000 達 2026 年的門檻 29,500
        self.assertIn("實領金額（新臺幣）：29,367", md)
        self.assertIn("規則適用日（給付日）：2026-12-31", md)
        self.assertIn("29,500 元（適用 2026-01-01 至 2026-12-31", md)
        code, out, _ = self.build("labor", self.salary("2027-01-15"))  # 同樣金額、今年給付：用今年的（測試值 30,000／3%）
        self.assertEqual(code, 0, out)
        self.assertIn("二代健保補充保費：−900", self.read("LR-20270115-01-草稿.md"))

    def test_only_the_rules_missing_for_that_year_are_listed(self):
        self.add("nhi_start_50_parttime", "29500", 2026)
        self.add("withholding_start_50_parttime", "90501", 2026)
        code, _, err = self.build("labor", self.salary("2026-12-31"))
        self.assertEqual(code, 2)
        for name in ("nhi_supplement_rate", "nhi_rounding", "nhi_single_payment_cap", "withholding_rate_50_parttime", "withholding_rounding"):
            self.assertIn(f"規則「{name}」", err)
        self.assertNotIn("規則「nhi_start_50_parttime」", err)
        self.assertNotIn("規則「withholding_start_50_parttime」", err)
        self.assertIn("沒有涵蓋 2026-12-31 的已查證值", err)
        self.assertIn("2026 年度", err)
        self.assertFalse(self.out.exists())

    def test_future_year_payment_is_blocked(self):
        code, _, err = self.build("labor", self.salary("2028-01-05"))
        self.assertEqual(code, 2)
        self.assertIn("沒有涵蓋 2028-01-05 的已查證值", err)

    def test_payment_date_is_required_to_pick_rules(self):
        data = fx.labor_input()
        del data["payment_date"]
        code, _, err = self.build("labor", data)
        self.assertEqual(code, 1)
        self.assertIn("給付日期 payment_date", err)

    def test_quote_uses_its_own_date(self):
        taxed = dict(tax_mode="exclusive", seller={**fx.SELLER, "ubn": "98765433"})  # secret-scan: allow (made-up test value)
        code, out, _ = self.build("quote", fx.quote_input(**taxed))
        self.assertEqual(code, 0, out)
        self.assertIn("規則適用日（開立日）：2027-01-05", self.read("Q-20270105-01-草稿.md"))
        code, _, err = self.build("quote", fx.quote_input(number="Q-20261220-01", date="2026-12-20", valid_until="2027-01-20", **taxed))
        self.assertEqual(code, 2)
        self.assertIn("沒有涵蓋 2026-12-20", err)
        data = fx.quote_input(**taxed)
        del data["date"]
        self.assertEqual(self.build("quote", data)[0], 1)
        del data["tax_mode"]
        self.assertEqual(self.build("quote", dict(data, tax_mode="none"))[0], 0)  # 不算稅就不需要日期來選規則


class WordingTests(Base):
    def test_basis_section_uses_plain_words(self):
        self.build("labor", fx.labor_input())
        md = self.read("LR-20270120-01-草稿.md")
        for word in ("floor", "half_up", "0.12", "0.03"):
            self.assertNotIn(word, md)
        for expected in ("扣繳稅額算到元的進位方式：元以下捨去", "補充保費算到元的進位方式：四捨五入到元", "扣繳率，境內居住者：12%",
                         "費率：3%", "免扣上限（元）：1,500 元"):
            self.assertIn(expected, md)

    def test_check_failure_does_not_mention_writing_files(self):
        src = fx.write_json(self.dir, "bad.json", fx.quote_input(number="Q-1"))
        code, out, err = fx.run_cli("check", "quote", src, *self.common())
        self.assertEqual(code, 1)
        self.assertNotIn("寫檔", out + err)
        src = fx.write_json(self.dir, "pending.json", fx.quote_input(payment_terms=""))
        code, out, err = fx.run_cli("check", "quote", src, *self.common(), "--final")
        self.assertEqual(code, 1)
        self.assertNotIn("寫檔", out + err)
        self.assertIn("沒有寫檔", self.build("quote", fx.quote_input(number="Q-1"))[2])  # build 才說

    def test_number_date_mismatch_is_a_reminder(self):
        for kind, data in (("contract", fx.contract_input(number="CT-20270109-01")), ("quote", fx.quote_input(number="Q-20270106-01")),
                           ("labor", fx.labor_input(number="LR-20270119-01"))):
            with self.subTest(kind=kind):
                src = fx.write_json(self.dir, "n.json", data)
                code, out, _ = fx.run_cli("check", kind, src, *self.common())
                self.assertEqual(code, 0, out)
                self.assertIn("[提醒] 文件編號裡的日期", out)
        src = fx.write_json(self.dir, "n.json", fx.contract_input())
        self.assertNotIn("文件編號裡的日期", fx.run_cli("check", "contract", src, *self.common())[1])

    def test_pending_fields_are_marked_in_html(self):
        data = fx.contract_input()
        data["clauses"][8] = {"key": "dispute", "option": "court"}
        self.build("contract", data)
        html = self.read("CT-20270108-01-草稿.html")
        self.assertIn("<mark>【待填：爭議處理與準據法：管轄法院】</mark>", html)
        self.assertIn("mark{", html)

    def test_sign_row_does_not_wrap_its_date_line(self):
        self.build("quote", fx.quote_input())
        self.assertIn(".sign div{flex:1 1 280px;display:flex;align-items:flex-end;white-space:nowrap}", self.read("Q-20270105-01-草稿.html"))


class DamagedRuleAndLabelTests(Base):
    def test_damaged_rule_row_blocks_the_document(self):
        """複驗 M4：算錢用到的規則有損壞紀錄而且涵蓋給付日，成品不出。"""
        name = "nhi_start_50_parttime"
        rules.verify(self.rules, name, "35000", fx.FAKE_URL, fx.TODAY.isoformat(), today=fx.TODAY,
                     effective_from="2027-07-01", effective_to="2027-12-31")
        import json as _json
        whole = _json.loads(Path(self.rules).read_text("utf-8"))
        for row in whole["periods"][name]:
            if row["effective_from"] == "2027-07-01":
                row["source_url"] += " "
        Path(self.rules).write_text(_json.dumps(whole, ensure_ascii=False), "utf-8")
        late = fx.labor_input(income_category="50", gross=32000, payment_date="2027-08-02", date="2027-08-02", number="LR-20270802-01")
        code, out, err = self.build("labor", late)
        self.assertEqual(code, 2, out + err)
        self.assertIn("有一筆查證紀錄損壞", err)
        self.assertIn(name, err)
        self.assertFalse(self.out.exists())
        early = fx.labor_input(income_category="50", gross=32000)
        self.assertEqual(self.build("labor", early)[0], 0)  # 給付日不在損壞那筆的期間內，照常

    def test_labor_first_line_says_net_and_gross(self):
        code, out, _ = self.build("labor", fx.labor_input())
        self.assertEqual(code, 0, out)
        first = out.splitlines()[0]
        self.assertRegex(first, r"：實領 [0-9,]+（給付總額 [0-9,]+）；")
        self.assertNotIn("：金額 ", first)


class ContractConsistencyTests(Base):
    """實測 S03：合約和報價單、條款和條款之間要對得起來。"""

    def run_contract(self, data, quote=None):
        extra = ["--quote", fx.write_json(self.dir, "the-quote.json", quote)] if quote is not None else []
        return self.build("contract", data, *extra)

    def test_quote_number_buyer_and_ubn_must_match(self):
        cases = {
            "和 --quote 那份報價單的編號「Q-20270106-09」不一致": fx.quote_input(number="Q-20270106-09", date="2027-01-06"),
            "不是同一個名稱": fx.quote_input(buyer={"name": "另一家股份有限公司", "ubn": "13579021"}),  # secret-scan: allow (made-up test value)
            "統一編號「98765433」和合約甲方的「13579021」不一致": fx.quote_input(buyer={"name": "示範股份有限公司", "ubn": "98765433"}),  # secret-scan: allow (made-up test value)
            "和報價單合計 42,000 不一致": fx.quote_input(discount=0),
        }
        for needle, quote in cases.items():
            with self.subTest(needle=needle):
                code, out, _ = self.run_contract(fx.contract_input(), quote)
                self.assertEqual(code, 1, out)
                self.assertIn(needle, out)
        code, out, _ = self.run_contract(fx.contract_input(), fx.quote_input(buyer={"name": "示範 股份有限公司", "ubn": "13579021"}))  # secret-scan: allow (made-up test value)
        self.assertEqual(code, 0, out)  # 名稱只差空白算同一個

    def test_one_sided_ubn_and_missing_reference_are_reminders(self):
        code, out, _ = self.run_contract(fx.contract_input(), fx.quote_input(buyer={"name": "示範股份有限公司"}))
        self.assertEqual(code, 0, out)
        self.assertIn("只有一邊寫了統一編號", out)
        data = fx.contract_input()
        data["clauses"][0] = {"key": "scope", "option": "listed", "params": {"scope_items": "教材十份"}}
        code, out, _ = self.run_contract(data, fx.quote_input())
        self.assertEqual(code, 0, out)
        self.assertIn("沒有寫引用哪一份報價單", out)
        code, out, _ = self.run_contract(fx.contract_input())
        self.assertIn("沒有用 --quote 帶那份報價單來核對", out)

    def with_extra(self, ip_option, title, text, **params):
        data = fx.contract_input()
        data["clauses"][3] = {"key": "ip", "option": ip_option, "params": params}
        data["clauses"].append({"key": "extra_1", "title": title, "custom": text})
        return data

    def test_opposite_ip_clauses_are_errors(self):
        data = self.with_extra("license", "權利歸屬", "全部著作財產權自交付起歸甲方。", license_scope="官網", license_term="兩年")
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 1, out)
        self.assertIn("兩條互相矛盾", out)
        data = self.with_extra("assign_on_payment", "權利保留", "成果的著作財產權仍歸屬於乙方。")
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 1, out)
        self.assertIn("卻寫權利歸乙方", out)

    LICENSE = dict(license_scope="官網", license_term="兩年")

    def ip_case(self, option, text, ip_custom=None):
        data = self.with_extra(option, "補充", text, **(self.LICENSE if option == "license" else {}))
        if ip_custom:
            data["clauses"][3] = {"key": "ip", "custom": ip_custom}
        return self.run_contract(data)

    def test_real_ip_contradictions_block_in_every_wording(self):
        """複驗 M2：換個說法的真矛盾也要擋（結束碼 1、不寫檔）。"""
        cases = [("license", "成果的全部著作財產權自交付時起歸甲方所有。"), ("license", "成果之著作財產權全部屬於甲方。"),
                 ("license", "乙方同意將著作財產權讓與甲方。"), ("license", "雙方約定以甲方為著作人。"),
                 ("license", "甲方取得本案成果之全部著作財產權。"), ("license", "成果之智慧財產權移轉予甲方。"),
                 ("assign_on_payment", "本案成果之著作財產權歸乙方所有。"), ("assign_on_payment", "乙方保留全部著作財產權。"),
                 ("assign_keep_portfolio", "成果的著作權仍屬於乙方。")]
        for option, text in cases:
            with self.subTest(option=option, text=text):
                code, out, _ = self.ip_case(option, text)
                self.assertEqual(code, 1, out)
                self.assertIn("兩條互相矛盾", out)
                self.assertFalse(self.out.exists())
        code, out, _ = self.ip_case(None, "全部著作財產權歸甲方。", ip_custom="著作財產權歸乙方，授權甲方使用。")
        self.assertEqual(code, 1, out)  # 智財條款整條自訂時，也拿它寫的方向來比
        self.assertIn("兩條互相矛盾", out)

    def test_more_wordings_of_a_real_ip_contradiction_block(self):
        """B4 複驗：這六種說法原本只提醒、結束碼 0。"""
        cases = [("license", "著作財產權之歸屬：甲方。"), ("license", "甲方為本案成果之著作財產權人。"), ("license", "版權全部給甲方。"),
                 ("license", "成果完成時，其著作財產權即由甲方原始取得。"),
                 ("assign_on_payment", "即使甲方付清款項，著作財產權亦不移轉。"), ("assign_on_payment", "版權還是乙方的。")]
        for option, text in cases:
            with self.subTest(option=option, text=text):
                code, out, _ = self.ip_case(option, text)
                self.assertEqual(code, 1, out)
                self.assertIn("兩條互相矛盾", out)
                self.assertFalse(self.out.exists())

    def test_look_alike_ip_sentences_still_do_not_block(self):
        cases = [("license", "甲方依本約取得使用授權。"), ("license", "乙方不將著作財產權讓與甲方。"), ("license", "成果之著作財產權不歸甲方所有。"),
                 ("license", "著作權登記所需文件由乙方交給甲方。"), ("license", "著作財產權之歸屬：乙方。"),
                 ("assign_on_payment", "付清前權利暫不移轉。"), ("assign_on_payment", "乙方既有之工具與範本不在移轉範圍，仍歸乙方。"),
                 ("assign_on_payment", "即使甲方付清款項，原始設計檔之著作權亦不移轉。"), ("assign_on_payment", "版權是甲方的。")]
        for option, text in cases:
            with self.subTest(option=option, text=text):
                code, out, _ = self.ip_case(option, text)
                self.assertEqual(code, 0, out)
                self.assertNotIn("兩條互相矛盾", out)

    def test_negations_and_licence_sentences_do_not_block(self):
        """複驗 M2：否定句、授權句、講甲方自己素材的句子，和所選條款並不矛盾。"""
        cases = [("license", "本案著作財產權不歸甲方，僅授權使用。"), ("license", "原始設計檔之著作權不移轉給甲方。"),
                 ("license", "甲方取得非專屬授權，著作權仍屬乙方。"), ("license", "甲方提供之素材，其著作權歸甲方所有，乙方僅得於本案使用。"),
                 ("license", "本授權專屬於甲方，乙方不得再授權第三人。"), ("license", "著作財產權並未歸屬於甲方。"),
                 ("assign_on_payment", "乙方既有之工具與範本，其著作權仍歸乙方。"),
                 ("assign_on_payment", "成果之著作財產權於付清後歸甲方所有。")]
        for option, text in cases:
            with self.subTest(option=option, text=text):
                code, out, _ = self.ip_case(option, text)
                self.assertEqual(code, 0, out)
                self.assertNotIn("兩條互相矛盾", out)
                self.assertIn("講的是同一件事", out)  # 主題重疊的提醒照舊

    def test_unsure_ip_wording_is_a_reminder_not_a_pass_or_a_block(self):
        """複驗 M2：有條件、只講一部分、或否定了所選方向的，列成提醒。"""
        cases = [("license", "如甲方另行支付買斷費用，著作財產權始移轉給甲方。", "程式判斷不了"),
                 ("license", "甲方提供之素材，其著作權歸甲方所有。", "程式判斷不了"),
                 ("assign_on_payment", "乙方既有之工具與範本，其權利仍歸乙方。", "程式判斷不了"),
                 ("assign_on_payment", "原始設計檔之著作權不移轉給甲方。", "卻寫不歸甲方或不移轉給甲方"),
                 ("license", "成果之著作財產權不屬於乙方。", "卻寫不歸乙方或不移轉給乙方")]
        for option, text, needle in cases:
            with self.subTest(option=option, text=text):
                code, out, _ = self.ip_case(option, text)
                self.assertEqual(code, 0, out)
                self.assertIn("[提醒]", out)
                self.assertIn(needle, out)

    def test_company_kind_abbreviation_is_the_same_company_but_ubn_still_decides(self):
        """複驗 M2 附帶：「（股）公司」就是「股份有限公司」；統編不同仍然擋。"""
        for short in ("示範（股）公司", "示範(股)公司", "示範 （股） 公司"):
            with self.subTest(short=short):
                code, out, _ = self.run_contract(fx.contract_input(), fx.quote_input(buyer={"name": short, "ubn": "13579021"}))  # secret-scan: allow (made-up test value)
                self.assertEqual(code, 0, out)
                self.assertIn("寫法不同（當成同一家的簡寫）", out)
        code, out, _ = self.run_contract(fx.contract_input(), fx.quote_input(buyer={"name": "示範（股）公司", "ubn": "98765433"}))  # secret-scan: allow (made-up test value)
        self.assertEqual(code, 1, out)
        self.assertIn("統一編號", out)
        for other in ("示範（有）公司", "示範有限公司", "示範（股）"):
            with self.subTest(other=other):
                code, out, _ = self.run_contract(fx.contract_input(), fx.quote_input(buyer={"name": other, "ubn": "13579021"}))  # secret-scan: allow (made-up test value)
                self.assertEqual(code, 1, out)
                self.assertIn("不是同一個名稱", out)

    def test_overlapping_custom_clause_is_listed_for_a_human(self):
        data = self.with_extra("license", "授權補充", "授權範圍包含海外分公司。", license_scope="官網", license_term="兩年")
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 0, out)
        self.assertIn("[提醒] 自訂條款「授權補充」和「智慧財產權歸屬與授權」講的是同一件事", out)
        data = fx.contract_input()
        data["clauses"].append({"key": "extra_1", "title": "差旅費", "custom": "差旅費實報實銷。"})
        self.assertNotIn("講的是同一件事", self.run_contract(data)[1])

    def test_scope_with_personal_data_but_no_pii_clause(self):
        data = fx.contract_input()
        data["clauses"][0] = {"key": "scope", "option": "listed", "params": {"scope_items": "整理學員名單（含身分證字號）"}}
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 1, out)
        self.assertIn("個資條款卻選了「預計不會接觸個資」", out)
        data["clauses"][5] = {"key": "personal_data", "option": "processing"}
        self.assertEqual(self.run_contract(data)[0], 0)
        data = fx.contract_input()
        data["clauses"][0] = {"key": "scope", "option": "listed", "params": {"scope_items": "整理報名名單"}}
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 0, out)
        self.assertIn("[提醒] 工作範圍提到「名單」", out)

    def test_personal_data_words_with_spaces_or_in_english(self):
        data = fx.contract_input()
        data["clauses"][0] = {"key": "scope", "option": "listed", "params": {"scope_items": "整理學員 身 分\u3000證 字號"}}
        code, out, _ = self.run_contract(data)                                 # 字間有空白（含全形）照樣擋
        self.assertEqual(code, 1, out)
        self.assertIn("工作範圍提到「身分證」", out)
        data["clauses"][0]["params"]["scope_items"] = "整理學員 ID number 與 Passport 影本"
        code, out, _ = self.run_contract(data)                                 # 英文拿不準：只提醒
        self.assertEqual(code, 0, out)
        self.assertIn("[提醒] 工作範圍提到「ID number、Passport」", out)
        data["clauses"][5] = {"key": "personal_data", "option": "processing"}  # 已選會接觸個資：不提醒
        self.assertNotIn("ID number", self.run_contract(data)[1])
        data = fx.contract_input()
        data["clauses"][0] = {"key": "scope", "option": "listed", "params": {"scope_items": "製作 video 與 valid 的 slide 設計"}}
        code, out, _ = self.run_contract(data)                                 # 字裡剛好有 id 不算
        self.assertEqual(code, 0, out)
        self.assertNotIn("可能會接觸個人資料", out)

    def test_odd_parameters_are_reminders(self):
        data = fx.contract_input()
        data["clauses"][1]["params"]["review_days"] = "0"
        data["clauses"][6] = {"key": "revisions", "option": "limited_hourly", "params": {"revision_rounds": "2", "hourly_rate": "-500"}}
        data["clauses"][7] = {"key": "delay_termination", "option": "daily_penalty",
                              "params": {"cure_days": "0", "penalty_rate": "百分之五十", "penalty_cap": "百分之三百"}}
        code, out, _ = self.run_contract(data)
        self.assertEqual(code, 0, out)
        for needle in ("驗收回覆的工作天數寫的是「0」", "每小時費率寫的是「-500」", "改正天數寫的是「0」",
                       "每日違約金比例寫的是「百分之五十」（每天 50%）", "違約金上限寫的是「百分之三百」（300%）"):
            self.assertIn(needle, out)
        ok = fx.contract_input()
        ok["clauses"][7] = {"key": "delay_termination", "option": "daily_penalty",
                            "params": {"cure_days": "14", "penalty_rate": "千分之一", "penalty_cap": "20%"}}
        code, out, _ = self.run_contract(ok)
        self.assertEqual(code, 0, out)
        self.assertNotIn("違約金", "".join(ln for ln in out.splitlines() if ln.startswith("[提醒]")))

    def test_wording_of_filled_clauses(self):
        data = fx.contract_input()
        data["clauses"][3] = {"key": "ip", "custom": "第一段：權利另約。\n\n第二段：附件為準。"}
        data["clauses"][8]["params"]["court"] = "  示範地方法院  "
        self.run_contract(data)
        md = self.read("CT-20270108-01-草稿.md")
        self.assertIn("用雲端連結交付成果", md)
        self.assertIn("以示範地方法院為第一審管轄法院", md)
        self.assertIn("各期括號裡的日期是預定時程；實際付款期限以該期條件達成後 14 天內為準", md)
        self.assertIn("\n第一段：權利另約。\n\n第二段：附件為準。\n", md)  # 自訂條款的換行留著
        html = self.read("CT-20270108-01-草稿.html")
        self.assertIn("<p>第一段：權利另約。</p><p>第二段：附件為準。</p>", html)


class PdfCommandTests(Base):
    def test_prints_a_command_or_a_manual_route_and_runs_nothing(self):
        page = self.dir / "a.html"
        page.write_text("<!doctype html><title>x</title>", encoding="utf-8")
        code, out, _ = fx.run_cli("pdf-command", page)
        self.assertEqual(code, 0)
        self.assertTrue("--print-to-pdf" in out or "另存為 PDF" in out)
        self.assertFalse((self.dir / "a.pdf").exists())
        self.assertEqual(fx.run_cli("pdf-command", self.dir / "missing.html")[0], 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_DOCS_PY_5C6DDDC0C8

# admin-docs/tests/test_rules.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/admin-docs/tests/test_rules.py")"
cat > "{{SYNC_ROOT}}/skills/admin-docs/tests/test_rules.py" <<'AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_RULES_PY_236257B347'
"""rules.py 的測試：未查證與過期要擋、verify 只收官方網域、查證結果存在技能資料夾外、手改會被重驗擋下。"""
import contextlib
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from decimal import Decimal as D
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
import fixtures as fx  # noqa: E402
from fixtures import rules  # noqa: E402

DAY = dt.date(2027, 1, 20)
ON = dt.date(2027, 1, 10)


class DefinitionTests(unittest.TestCase):
    """技能附的規則定義本身要守的不變量。"""

    def setUp(self):
        self.raw = json.loads(rules.DEFAULT_RULES.read_text("utf-8"))

    def test_definitions_hold_no_values_and_no_domain_list(self):
        # 數值與查證狀態不放在技能資料夾裡：重裝技能不會洗掉查證結果，也沒有可以手改成「已查證」的欄位
        self.assertNotIn("official_domains", self.raw)
        for name, rule in self.raw["rules"].items():
            with self.subTest(name=name):
                self.assertEqual(sorted(rule), ["applies_to", "kind", "label", "note", "source_agency", "source_url"])
                self.assertIn(rule["kind"], rules.KINDS)
                self.assertTrue(rules.official_host(rule["source_url"]))

    def test_every_rule_the_program_needs_exists(self):
        needed = {"business_tax_rate", "business_tax_rounding", "withholding_rounding", "nhi_supplement_rate",
                  "nhi_rounding", "nhi_single_payment_cap"}
        for spec in fx.admin_docs.WITHHOLDING.values():
            needed.update(spec.values())
        needed.update(fx.admin_docs.NHI_START.values())
        self.assertEqual(needed, set(self.raw["rules"]))
        self.assertEqual(set(fx.FAKE_VALUES), set(self.raw["rules"]))

    def test_default_verified_file_is_outside_the_skill_folder(self):
        skill = rules.DEFAULT_RULES.parent.parent
        self.assertNotIn(skill, rules.DEFAULT_VERIFIED.parents)
        self.assertEqual(rules.DEFAULT_VERIFIED.name, "admin-docs-rules-verified.json")
        self.assertEqual(rules.DEFAULT_VERIFIED.parent.name, "knowledge")
        self.assertEqual(rules.DEFAULT_VERIFIED.parent.parent, skill.parent.parent)


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.path = self.dir / "rules-verified.json"

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, name="business_tax_rate", value="0.08", url=fx.FAKE_URL, date="2027-01-10", **kw):
        return rules.verify(self.path, name, value, url, date, today=DAY, **kw)

    def tamper(self, name, **changes):
        whole = json.loads(self.path.read_text("utf-8"))
        whole["periods"][name][-1].update(changes)
        self.path.write_text(json.dumps(whole), "utf-8")

    def blocked(self, names, today=DAY):
        with self.assertRaises(rules.RuleBlocked) as caught:
            rules.require(rules.load(self.path), names, today)
        return caught.exception.problems


class RequireTests(Temp):
    def test_missing_verified_file_means_everything_is_unverified(self):
        self.assertFalse(self.path.exists())
        problems = self.blocked(["business_tax_rate", "business_tax_rounding"])
        self.assertEqual(len(problems), 2)
        for expected in ("business_tax_rate", "還沒查證", "財政部", "rules.py verify business_tax_rate"):
            self.assertIn(expected, problems[0])

    def test_verified_rules_return_typed_values(self):
        fx.temp_rules(self.dir, on=ON)
        got = rules.require(rules.load(self.path), ["business_tax_rate", "business_tax_rounding", "withholding_min_tax"], DAY)
        self.assertEqual(got, {"business_tax_rate": D("0.08"), "business_tax_rounding": "half_up", "withholding_min_tax": D(1500)})

    def test_expired_rule_blocks(self):
        self.verify("nhi_supplement_rate", "0.03")
        self.assertTrue(rules.require(rules.load(self.path), ["nhi_supplement_rate"], dt.date(2027, 7, 9)))  # 最後一天還能用
        self.assertIn("已過期", self.blocked(["nhi_supplement_rate"], dt.date(2027, 7, 10))[0])

    def test_flags_in_the_definitions_file_shape_are_ignored(self):
        # 審查重現：拿出廠規則檔手改 verified、數值與日期，不經 verify。現在這些欄位沒有人讀
        hand = json.loads(rules.DEFAULT_RULES.read_text("utf-8"))
        hand["official_domains"] = ["evil.example"]
        hand["rules"]["business_tax_rate"].update(verified=True, value="0.5", verified_on="2099-01-01",
                                                  valid_until="9999-12-31", source_url="https://blog.evil.example/tax")
        self.path.write_text(json.dumps(hand), "utf-8")
        self.assertIn("還沒查證", self.blocked(["business_tax_rate"])[0])

    def test_hand_written_entry_without_matching_digest_blocks(self):
        entry = {"value": "0.5", "source_url": "https://www.mof.gov.tw/", "verified_on": "2027-01-10",
                 "valid_until": "2027-07-09", "basis": "official", "basis_note": "", "digest": "0" * 32}
        self.path.write_text(json.dumps({"verified": {"business_tax_rate": entry}}), "utf-8")
        self.assertIn("雜湊對不上", self.blocked(["business_tax_rate"])[0])

    def test_half_edits_after_verify_block(self):
        cases = {"value": "0.5", "valid_until": "2027-12-31", "verified_on": "2027-01-01",
                 "source_url": "https://www.mof.gov.tw/other", "basis": "inferred", "basis_note": "x"}
        for key, new in cases.items():
            with self.subTest(key=key):
                self.verify()
                self.tamper("business_tax_rate", **{key: new})
                self.assertIn("雜湊對不上", self.blocked(["business_tax_rate"])[0])

    def test_recheck_catches_bad_content_even_with_a_recomputed_digest(self):
        # 連雜湊一起改的人擋不了數值本身；但日期、期限、範圍與網域每次都重驗
        cases = {
            "查證日": dict(verified_on="2099-01-01", valid_until="2099-06-01"),
            "有效期限超過上限": dict(valid_until="9999-12-31"),
            "費率": dict(value="1.5"),
            "值要是": dict(value="-0.05"),
            "值要是文字": dict(value=True),
            "不是官方網域": dict(source_url="https://blog.evil.example/tax"),
            "依據": dict(basis="guess"),
        }
        for needle, changes in cases.items():
            with self.subTest(needle=needle):
                self.verify()
                self.tamper("business_tax_rate", **changes)
                whole = json.loads(self.path.read_text("utf-8"))
                entry = whole["periods"]["business_tax_rate"][-1]
                entry["digest"] = rules.digest_of("business_tax_rate", "rate", entry)
                self.path.write_text(json.dumps(whole), "utf-8")
                self.assertIn(needle, self.blocked(["business_tax_rate"])[0])

    def test_unknown_rule_and_broken_file_are_errors_not_tracebacks(self):
        with self.assertRaises(rules.RuleError):
            rules.require(rules.load(self.path), ["no_such_rule"], DAY)
        for content in ("{broken", "[]", '{"verified": []}'):
            self.path.write_text(content, "utf-8")
            with self.subTest(content=content), self.assertRaises(rules.RuleError):
                rules.load(self.path)
        self.path.write_text('{"verified": {"business_tax_rate": "yes"}}', "utf-8")
        self.assertIn("格式不對", self.blocked(["business_tax_rate"])[0])


class PeriodTests(Temp):
    """規則有適用期間：用文件的給付日或開立日選值，不是用今天。"""

    LEGACY_URL = "https://www.mol.gov.tw/made-up-test-page"

    def legacy(self, name="nhi_start_50_parttime", value="30900", kind="amount"):
        """舊格式的一筆（沒有適用期間欄位），雜湊照舊算法。"""
        entry = {"value": value, "source_url": self.LEGACY_URL, "verified_on": "2027-01-01", "valid_until": "2027-06-30",
                 "basis": "official", "basis_note": ""}
        entry["digest"] = rules.digest_of(name, kind, entry)
        self.path.write_text(json.dumps({"schema": 1, "verified": {name: entry}}, ensure_ascii=False, indent=2), "utf-8")
        return entry

    def value_on(self, day, name="nhi_start_50_parttime"):
        return rules.require(rules.load(self.path), [name], DAY, dt.date.fromisoformat(day))[name]

    def test_old_entry_counts_from_january_first_of_its_year_to_year_end(self):
        self.legacy()
        self.assertEqual(self.value_on("2027-01-01"), D(30900))
        self.assertEqual(self.value_on("2027-12-31"), D(30900))
        for day, year in (("2026-12-31", "2026"), ("2028-01-01", "2028")):
            with self.subTest(day=day), self.assertRaises(rules.RuleBlocked) as caught:
                self.value_on(day)
            message = caught.exception.problems[0]
            self.assertIn(f"沒有涵蓋 {day} 的已查證值", message)
            self.assertIn(f"要查 {year} 年度適用的規定", message)
            self.assertIn(f"--effective-from {year}-01-01 --effective-to {year}-12-31", message)
            self.assertIn("2027-01-01 至 2027-12-31", message)

    def test_adding_an_earlier_year_keeps_the_old_entry_untouched_and_picks_by_date(self):
        old = self.legacy()
        before = json.loads(self.path.read_text("utf-8"))["verified"]
        entry = self.verify("nhi_start_50_parttime", "29500", url=self.LEGACY_URL, date="2027-01-01",
                            effective_from="2026-01-01", effective_to="2026-12-31")
        saved = json.loads(self.path.read_text("utf-8"))
        self.assertEqual(saved["verified"], before)
        self.assertEqual(saved["verified"]["nhi_start_50_parttime"]["digest"], old["digest"])
        self.assertEqual((entry["effective_from"], entry["effective_to"]), ("2026-01-01", "2026-12-31"))
        self.assertEqual(self.value_on("2026-12-31"), D(29500))
        self.assertEqual(self.value_on("2026-01-01"), D(29500))
        self.assertEqual(self.value_on("2027-01-01"), D(30900))
        with self.assertRaises(rules.RuleBlocked):
            self.value_on("2025-12-31")

    def test_same_start_replaces_and_later_start_wins_inside_an_overlap(self):
        self.verify("nhi_supplement_rate", "0.02", effective_from="2027-01-01")
        self.verify("nhi_supplement_rate", "0.03", effective_from="2027-01-01")
        self.assertEqual(len(json.loads(self.path.read_text("utf-8"))["periods"]["nhi_supplement_rate"]), 1)
        self.assertEqual(self.value_on("2027-03-01", "nhi_supplement_rate"), D("0.03"))
        self.verify("nhi_supplement_rate", "0.04", effective_from="2027-07-01")  # 年中調整
        self.assertEqual(self.value_on("2027-06-30", "nhi_supplement_rate"), D("0.03"))
        self.assertEqual(self.value_on("2027-07-01", "nhi_supplement_rate"), D("0.04"))

    def test_period_fields_are_part_of_the_digest(self):
        self.verify("nhi_supplement_rate", "0.03", effective_from="2026-01-01", effective_to="2026-12-31")
        self.tamper("nhi_supplement_rate", effective_to="2027-12-31")
        with self.assertRaises(rules.RuleBlocked) as caught:
            self.value_on("2027-03-01", "nhi_supplement_rate")
        self.assertIn("雜湊對不上", caught.exception.problems[0])

    def test_expired_verification_blocks_even_for_a_past_period(self):
        self.verify("nhi_supplement_rate", "0.03", effective_from="2026-01-01", effective_to="2026-12-31")
        data = rules.load(self.path)
        with self.assertRaises(rules.RuleBlocked) as caught:
            rules.require(data, ["nhi_supplement_rate"], dt.date(2027, 8, 1), dt.date(2026, 6, 1))
        self.assertIn("已過期", caught.exception.problems[0])

    def test_status_lists_every_period(self):
        self.legacy()
        self.verify("nhi_start_50_parttime", "29500", url=self.LEGACY_URL, date="2027-01-01",
                    effective_from="2026-01-01", effective_to="2026-12-31")
        lines, _ = rules.status_lines(rules.load(self.path), DAY)
        mine = [ln for ln in lines if " nhi_start_50_parttime " in ln]
        self.assertEqual(len(mine), 2)
        self.assertTrue(any("= 29500" in ln and "適用 2026-01-01 至 2026-12-31" in ln for ln in mine))
        self.assertTrue(any("= 30900" in ln and "適用 2027-01-01 至 2027-12-31" in ln for ln in mine))

    def test_broken_periods_shape_is_an_error(self):
        self.path.write_text('{"periods": {"nhi_supplement_rate": "x"}}', "utf-8")
        with self.assertRaises(rules.RuleError):
            rules.load(self.path)
        self.path.write_text('{"periods": {"nhi_supplement_rate": ["x"]}}', "utf-8")
        self.assertIn("格式不對", self.blocked(["nhi_supplement_rate"])[0])


class DamagedRowTests(Temp):
    """複驗 M4：同一條規則有損壞紀錄時，不可以靜默退回其他（較舊的）值。"""

    NAME = "nhi_start_50_parttime"
    URL = "https://www.nhi.gov.tw/made-up-test-page"

    def two_rows(self):
        for value, start in (("30900", "2027-01-01"), ("35000", "2027-07-01")):
            rules.verify(self.path, self.NAME, value, self.URL, "2027-01-01", today=DAY,
                         effective_from=start, effective_to="2027-12-31")

    def damage(self, start, **changes):
        whole = json.loads(self.path.read_text("utf-8"))
        for row in whole["periods"][self.NAME]:
            if row["effective_from"] == start:
                row.update(changes)
        self.path.write_text(json.dumps(whole, ensure_ascii=False, indent=2), "utf-8")

    def value_on(self, day):
        return rules.require(rules.load(self.path), [self.NAME], DAY, dt.date.fromisoformat(day))[self.NAME]

    def test_damaged_newer_row_blocks_instead_of_falling_back(self):
        self.two_rows()
        self.assertEqual(self.value_on("2027-08-01"), D("35000"))
        self.damage("2027-07-01", source_url=self.URL + " ")  # 多一個空白：同步衝突或手改
        with self.assertRaises(rules.RuleBlocked) as caught:
            self.value_on("2027-08-01")
        message = caught.exception.problems[0]
        for needle in (self.NAME, "有一筆查證紀錄損壞", "2027-07-01 至 2027-12-31", "涵蓋 2027-08-01",
                       "--effective-from 2027-07-01", "verify", "不拿來代替"):
            self.assertIn(needle, message)
        self.assertNotIn("30900", message)

    def test_damaged_row_that_surely_does_not_cover_the_day_is_ignored(self):
        self.two_rows()
        self.damage("2027-07-01", source_url=self.URL + " ")
        self.assertEqual(self.value_on("2027-06-30"), D("30900"))  # 損壞那筆寫的是 7 月起，6 月的文件照常

    def test_damaged_row_with_unreadable_span_blocks_every_day(self):
        self.two_rows()
        self.damage("2027-07-01", effective_from="2027-7-1")
        for day in ("2027-03-01", "2027-08-01"):
            with self.subTest(day=day), self.assertRaises(rules.RuleBlocked) as caught:
                self.value_on(day)
            self.assertIn("適用期間讀不出來", caught.exception.problems[0])
            self.assertIn("先從查證結果檔拿掉", caught.exception.problems[0])
        whole = json.loads(self.path.read_text("utf-8"))
        whole["periods"][self.NAME] = [r for r in whole["periods"][self.NAME] if r["effective_from"] == "2027-01-01"] + ["not-a-row"]
        self.path.write_text(json.dumps(whole), "utf-8")
        self.assertIn("格式不對", self.blocked([self.NAME])[0])  # 好的那筆涵蓋今天也不拿來用

    def test_damaged_older_row_covering_the_day_blocks_too(self):
        self.two_rows()
        self.damage("2027-01-01", value="30901")  # 全年那筆壞了；它的期間也涵蓋 8 月
        with self.assertRaises(rules.RuleBlocked):
            self.value_on("2027-08-01")

    def test_status_shows_the_claimed_span_and_counts_the_rule_as_blocked(self):
        self.two_rows()
        self.damage("2027-07-01", source_url=self.URL + " ")
        data = rules.load(self.path)
        lines, _ = rules.status_lines(data, dt.date(2027, 8, 1))
        broken = [ln for ln in lines if ln.startswith("[broken] " + self.NAME)]
        self.assertEqual(len(broken), 1)
        self.assertIn("原寫適用 2027-07-01 至 2027-12-31", broken[0])
        self.assertEqual(rules.pick(data, self.NAME, dt.date(2027, 8, 1), dt.date(2027, 8, 1))[1], "broken")
        self.assertEqual(rules.pick(data, self.NAME, DAY, DAY)[1], "ok")  # 1 月還不在損壞那筆的期間內


class VerifyTests(Temp):
    def test_effective_period_cannot_reach_past_next_year(self):
        for kw in (dict(effective_from="2020-01-01", effective_to="2099-12-31"), dict(effective_to="2029-01-01"),
                   dict(effective_from="2031-01-01")):
            with self.subTest(kw=kw), self.assertRaises(rules.RuleError) as caught:
                self.verify(**kw)
            self.assertIn("最晚只能到 2028-12-31", str(caught.exception))
        self.assertFalse(self.path.exists())
        self.verify(effective_from="2028-01-01", effective_to="2028-12-31")  # 已公告的下一年度可以先登記
        self.verify(effective_from="2020-01-01", effective_to="2026-12-31")  # 過去的期間不限

    def test_six_verifies_at_once_all_land(self):
        import subprocess
        names = sorted(fx.FAKE_VALUES)[:6]
        today = dt.date.today().isoformat()
        script = str(Path(rules.__file__))
        for round_no in range(4):
            target = self.dir / f"round-{round_no}.json"
            procs = [subprocess.Popen([sys.executable, "-B", script, "verify", name, "--value", fx.FAKE_VALUES[name],
                                       "--source-url", fx.FAKE_URL, "--date", today, "--rules", str(target)],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) for name in names]
            for proc in procs:
                proc.communicate()
                self.assertEqual(proc.returncode, 0)
            self.assertEqual(sorted(json.loads(target.read_text("utf-8"))["periods"]), names, f"round {round_no}")
            self.assertEqual([p.name for p in self.dir.iterdir() if "tmp" in p.name or "lock" in p.name], [])

    def test_verify_writes_private_file_and_sets_180_day_limit(self):
        entry = self.verify()
        self.assertEqual((entry["value"], entry["verified_on"], entry["valid_until"], entry["basis"]),
                         ("0.08", "2027-01-10", "2027-07-09", "official"))
        saved = json.loads(self.path.read_text("utf-8"))
        self.assertEqual(list(saved["periods"]), ["business_tax_rate"])
        self.assertNotIn("verified", saved)
        self.assertEqual(len(saved["periods"]["business_tax_rate"][0]["digest"]), 32)
        self.assertEqual((entry["effective_from"], entry["effective_to"]), ("2027-01-01", None))  # 沒寫就是查證那年的 1 月 1 日起
        self.verify("nhi_supplement_rate", "0.03")
        self.assertEqual(sorted(json.loads(self.path.read_text("utf-8"))["periods"]), ["business_tax_rate", "nhi_supplement_rate"])

    def test_verify_does_not_touch_the_skill_folder(self):
        before = rules.DEFAULT_RULES.read_bytes()
        self.verify()
        self.assertEqual(rules.DEFAULT_RULES.read_bytes(), before)

    def test_other_keys_in_the_target_file_are_kept(self):
        self.path.write_text(json.dumps({"rules": {"x": 1}, "memo": "留著"}), "utf-8")
        self.verify()
        saved = json.loads(self.path.read_text("utf-8"))
        self.assertEqual((saved["memo"], saved["rules"]), ("留著", {"x": 1}))

    def test_valid_until_stops_at_year_end_and_can_only_be_shortened(self):
        self.assertEqual(rules.default_valid_until(dt.date(2027, 9, 1)), dt.date(2027, 12, 31))
        self.assertEqual(rules.default_valid_until(dt.date(2027, 12, 31)), dt.date(2027, 12, 31))
        self.assertEqual(self.verify(valid_until="2027-03-31")["valid_until"], "2027-03-31")
        for bad in ("2027-12-31", "2027-01-01"):
            with self.assertRaises(rules.RuleError):
                self.verify(valid_until=bad)

    def test_unofficial_or_odd_sources_are_refused_without_traceback(self):
        refused = ["https://blog.example.org/tax", "http://www.mof.gov.tw/", "https://mof.gov.tw.evil.example.org/x",
                   "https://notmof.gov.tw/x", "https://www.mof.gov.tw@evil.example.org/x", "www.mof.gov.tw/rule", "",
                   "https://evil.example\\.mof.gov.tw/", "https://evil.example;.mof.gov.tw/", "https://evil.example%2F.mof.gov.tw/",
                   "https://evil.example,.mof.gov.tw/", "https://[::1].mof.gov.tw/", "https://[::1]/", "https://www.mof.gov.tw:8443/",
                   "https://www.mof.gov.tw /x", "https://www..mof.gov.tw/", "https://-x.mof.gov.tw/", "https://ｍof.gov.tw/",
                   "https://www.mof.gov.tw/\nx", None, 5]
        for url in refused:
            with self.subTest(url=url), self.assertRaises(rules.RuleError):
                self.verify(url=url)
        self.assertFalse(self.path.exists())

    def test_official_hosts_are_accepted(self):
        for url in ("https://www.mof.gov.tw/x", "https://mof.gov.tw/", "https://WWW.MOF.GOV.TW/x", "https://www.mof.gov.tw./x",
                    "https://www.etax.nat.gov.tw/a?b=1", "https://law.moj.gov.tw:443/x", "https://www.nhi.gov.tw/"):
            with self.subTest(url=url):
                self.assertTrue(rules.official_host(url))
        self.assertFalse(rules.official_host("https://gov.tw/"))

    def test_bad_values_and_dates_are_refused(self):
        bad = [dict(value="5"), dict(value="1"), dict(value="-0.1"), dict(value="abc"), dict(value="1e-2"), dict(value="０.０５"),
               dict(date="2027-02-01"), dict(date="2027/01/10"), dict(date="２０２７-０１-１０"), dict(name="no_such_rule"),
               dict(name="business_tax_rounding", value="round"), dict(name="withholding_min_tax", value="1500.5"),
               dict(name="withholding_min_tax", value="9" * 20)]
        for kw in bad:
            with self.subTest(kw=kw), self.assertRaises(rules.RuleError):
                self.verify(**kw)

    def test_inferred_basis_needs_a_note_and_is_reported(self):
        with self.assertRaises(rules.RuleError):
            self.verify("withholding_rounding", "floor", basis="inferred")
        with self.assertRaises(rules.RuleError):
            self.verify("withholding_rounding", "floor", basis="rumour", basis_note="x")
        entry = self.verify("withholding_rounding", "floor", basis="inferred", basis_note="依官方範例\n推得")
        self.assertEqual((entry["basis"], entry["basis_note"]), ("inferred", "依官方範例 推得"))
        self.verify()
        data = rules.load(self.path)
        self.assertEqual(rules.require(data, ["withholding_rounding"], DAY), {"withholding_rounding": "floor"})
        notes = rules.inferred_notes(data, ["business_tax_rate", "withholding_rounding"], DAY)
        self.assertEqual(notes, ["扣繳稅額尾數依官方範例推論採捨去，非明文；有尾數時請向扣繳單位或國稅局確認。"])
        self.verify("nhi_rounding", "half_up", url="https://www.nhi.gov.tw/x", basis="inferred", basis_note="範例甲")
        self.assertIn("範例甲", rules.inferred_notes(rules.load(self.path), ["nhi_rounding"], DAY)[0])

    def test_effective_dates_are_checked(self):
        for kw in (dict(effective_from="2027-06-01", effective_to="2027-01-01"), dict(effective_from="2027/01/01"),
                   dict(effective_to="tomorrow")):
            with self.subTest(kw=kw), self.assertRaises(rules.RuleError):
                self.verify(**kw)

    def cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = rules.main([str(a) for a in argv])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue()

    def test_cli(self):
        today = dt.date.today().isoformat()
        code, out = self.cli("status", "--rules", self.path)
        self.assertEqual(code, 0)
        self.assertIn("共 14 條，14 條今天還不能用", out)
        self.assertEqual(self.cli("status", "--strict", "--rules", self.path)[0], 2)
        code, out = self.cli("verify", "business_tax_rate", "--value", "0.08", "--source-url", "https://[::1].mof.gov.tw/",
                             "--date", today, "--rules", self.path)
        self.assertEqual(code, 1)
        self.assertIn("來源網址不被接受", out)
        self.assertNotIn("Traceback", out)
        code, out = self.cli("verify", "withholding_rounding", "--value", "floor", "--source-url", "https://www.etax.nat.gov.tw/x",
                             "--date", today, "--basis", "inferred", "--basis-note", "由範例推得", "--rules", self.path)
        self.assertEqual(code, 0, out)
        self.assertIn("依官方範例推論", out)
        code, out = self.cli("status", "--rules", self.path)
        self.assertIn("[ok] withholding_rounding = floor", out)
        self.assertIn("13 條今天還不能用", out)
        self.assertEqual(self.cli("verify", "business_tax_rate")[0], 1)  # 少參數是 1，不是 2
        self.assertEqual(self.cli("bogus")[0], 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_ADMIN_DOCS_TESTS_TEST_RULES_PY_236257B347

if [ -n "$lazypack_backup" ]; then
  lazypack_changed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    if [ -f "$lazypack_skill_dir/$lazypack_rel" ]; then
      cmp -s "$lazypack_file" "$lazypack_skill_dir/$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
    fi
  done)"
  lazypack_removed="$(find "$lazypack_backup" -type f -not -name .DS_Store -not -path '*/.venv/*' -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/__pycache__/*' -not -path '*/.pytest_cache/*' -not -path '*/local-examples/*' | LC_ALL=C sort | while IFS= read -r lazypack_file; do
    lazypack_rel="${lazypack_file#"$lazypack_backup"/}"
    printf '%s\n' "$lazypack_shipped" | grep -qxF -e "$lazypack_rel" || printf '  %s\n' "$lazypack_rel"
  done)"
  printf '%s\n' "admin-docs：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "admin-docs：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "admin-docs：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "admin-docs：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/admin-docs/SKILL.md" && echo "admin-docs installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
