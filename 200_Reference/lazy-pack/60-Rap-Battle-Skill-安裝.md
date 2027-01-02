# 60-Rap Battle Skill 安裝

> 2026-11-10 建立。把一套公開的饒舌對決影片流程接進 Codex、Claude、AntiGravity：兩位人物各唱一首互嗆，DJ 主持，做成 3–4 分鐘的橫式影片。
>
> 2026-11-13：加入 `scripts/dj_redo.py`（只用標準函式庫，要在有本機 runtime 的電腦上跑）。重念 DJ 口白時，它照順序把舊檔移到旁邊、重念並檢查聽寫、重新對齊、更新 `dj_align_orig.json`、照記下的設定重插停頓（口白換過時會列出記下的設定、要你重新給），中途停下時再跑同一個指令會接著做（已經過聽寫的句子留著，只重念沒過的；`--allow-review` 只用在人聽過沒過的那一版之後；`--abandon` 把沒做完的一輪改過的檔放回開始前的樣子，換過 DJ 聲音之後才放棄時只移開靠指紋認得出來的舊聲音檔，認不出來的列出來讓你決定）；`--rebuild` 修照舊版說明清掉過 `dj_align_orig.json` 的片，也用在換 DJ 聲音之後。
>
> 2026-11-26：統一記憶體 64GB 的 Apple Silicon Mac 可以不開 Colab，用 Item 53 的 `film_mac.py` 在本機原封不動跑上游 `make_battle.py` 的全部階段（`rap-battle` 0.3.0〈跑在哪裡〉）；迷你場（兩人各 4 句、21 鏡）實測 13 個階段都跑完。Ming 不合格時可照上游加 `DJ_TTS=breezyvoice` 改用 BreezyVoice（`rap-battle` 0.3.1；DJ 文字會送到微軟 Edge-TTS 做答案卷）。

## 這個 Item 解決什麼

上游的編劇技能與製作範本只寫給單一 Agent，而且不給階段時會整條跑完；在 Colab 上跑時，授權地區與花費要有人先確認。本 Item 安裝一個薄的 `rap-battle` skill，負責三 Agent 接線、歌曲與 DJ 聲音路線、人工關卡，以及 Colab 的授權與花費關卡。創作規則與範本都留在上游副本，不另存一份。

## 必要相依

- [[50-Local-AI-Short-Film-Skill-安裝]]：上游副本、`local_film_setup.py` 與 Colab 關卡。
- [[53-Media-Asset-Kit-Skill-安裝]]：唱詞歌選路與 Suno／Kie.ai；Mac 本機做對決的 `film_mac.py` 與 Mac 本機元件。
- [[09-個人助手設定]]：`knowledge/聲音生成路由.md`（DJ 口白的路由例外）。
- `video-tool-evaluation`：規劃前的工具評估（隨 Item 50 安裝）。

## 這個 Item 不解決什麼

| 項目 | 說明 |
| :-- | :-- |
| 顯卡或 Colab 運算單元 | 要 Windows＋NVIDIA 本機 runtime、使用者自己的 Colab 單元，或統一記憶體 64GB 的 Apple Silicon Mac 裝好 Item 53 的 Mac 本機元件 |
| Suno 帳號與點數 | 使用者自己準備；沒有時依營利與否選路 |
| 商業使用 | 預設元件含非商用授權，營利前要先替換 |

## 安裝方式

1. 依 README 的設定表填好共享主版本路徑 {{SYNC_ROOT}}。
2. 先安裝 Items 09、50、53。
3. 複製文末「內建 Skill 完整安裝內容」中的整段腳本執行。它只寫入 {{SYNC_ROOT}}/skills/rap-battle，不安裝 runtime、不下載模型。
4. 開啟新工作階段，確認三個 Agent 都能辨識 rap-battle。

## 驗證

- `{{SYNC_ROOT}}/skills/rap-battle/SKILL.md` 存在，三個 Agent 的新工作階段都列得出 `rap-battle`。
- `local_film_setup.py status` 顯示副本版本，副本裡有 `pipeline/template_battle/`。
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "{{SYNC_ROOT}}/skills/rap-battle/tests"` 全部 OK（用模擬上游腳本的假檔跑完整流程，不碰真的片）。

## 使用方式

對 Agent 說「做一場饒舌對決」或「rap battle」，或用 `$rap-battle`。

## 授權與來源

說明文字改寫自「山獅霸的多重宇宙」（`https://github.com/mathruffian-dot`）的 `shanshiba-workflow` 文件（CC BY-NC 4.0，條款 `creativecommons.org/licenses/by-nc/4.0`），本 skill 文字同樣只限非商業使用。上游程式碼為 MIT，不內嵌於本 Item，由 Item 50 的安裝流程取得。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`rap-battle`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- rap-battle ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "rap-battle：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "rap-battle：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/rap-battle"
lazypack_backup=""
lazypack_shipped='SKILL.md
agents/openai.yaml
scripts/dj_redo.py
tests/test_dj_redo.py'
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
    printf '%s\n' "rap-battle：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/rap-battle.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "rap-battle：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/rap-battle.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "rap-battle：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "rap-battle：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "rap-battle：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/rap-battle"
# rap-battle/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rap-battle/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/rap-battle/SKILL.md" <<'AGENT_LAZYPACK_RAP_BATTLE_SKILL_MD_0E95F5A366'
---
name: rap-battle
description: "觸發：饒舌對決、rap battle、兩個人物用 rap 互嗆、寫對決歌詞、做下一場對決。"
metadata:
  short-description: "兩位人物各唱一首互嗆的 3–4 分鐘橫式影片，接上游範本並加上授權與花費關卡"
  version: "0.6.7"
  last-updated: "2026-12-30"
---

# 饒舌對決影片

兩位真實人物各唱一整首歌互嗆，DJ 主持開場、換場與收尾，片尾留言投票，做成 3–4 分鐘的 16:9 影片。創作規則與製作範本都在 `local-ai-short-film` 裝好的上游副本裡；本 skill 只負責接線與關卡，不另存一份。

## 什麼時候用

- 使用者要做饒舌對決，或把一個爭議做成兩人 rap 互嗆的影片。
- 接手既有的對決資料夾：改歌詞、換歌、重拍、自審。

## 什麼時候不要用

- 一般 AI 短劇：用 `local-ai-short-film`。
- 只要一首唱詞歌、不做對決影片：用 `media-asset-kit`。
- 主題是真實在世人物且沒有取得同意，或會貶損特定個人：不做，換題材。

## 需要的輸入

題目與兩位人物、是否營利、發布地區、有沒有付費 Suno、這台電腦能不能跑本機 runtime。沒有的先問，一次問一項。

## 開工前

1. 唯讀確認現況：`python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" status`，看副本路徑、版本與 Colab 狀態。這一步不安裝。副本路徑下面寫成 `<副本>`。Apple Silicon Mac 走 `film_mac.py`（見〈跑在哪裡〉）時，實際執行的是另一份副本 `$MEDIA_KIT_HOME/h3/upstream`，裡面一樣有 `agent/skills/rap-battle/`、`pipeline/template_battle/` 與 `docs/`：在 Mac 上，下面讀子技能、範本說明與自審清單的 `<副本>` 都指這份，版本和執行的程式一致；`local_film_setup.py` 裝的那份給 Colab 與 Windows。Windows 把下面指令的 `python3` 換成 `py -3`。
2. 跑 `video-tool-evaluation`，在使用者的專案（例如 `100_Todo/projects/<片名>/`）建 `TOOL_EVALUATION.md`；影片這段用 `gen-local-ai-film` 或 `gen-colab-ai-film` 那一列，理由寫明走饒舌對決範本。用 `python3 "{{SYNC_ROOT}}/skills/video-tool-evaluation/scripts/validate_tool_evaluation.py" <TOOL_EVALUATION.md>` 驗過才往下。
3. 副本還沒裝，或裡面沒有 `agent/skills/rap-battle/` 與 `pipeline/template_battle/` 時，先把要做的事告訴使用者（抓或更新副本、Colab 版要裝的 CLI），同意後才照 `local-ai-short-film` 跑 `install`。
4. 複製 `<副本>/pipeline/template_battle/` 成 `<副本>/pipeline/<片名>/`（Mac 改用 `film_mac.py new <對決資料夾> --battle`，資料夾放哪裡都可以）。片名只用文字、數字、`_`、`-`，不要空白、括號或 `&`：上游的雲端指令沒有加引號，腳本會擋下。每個人工關卡與交付時，把 `battle.json`、歌曲、成片與審查結果複製到同一個專案資料夾，不只留在副本。
5. 跨場紀錄：上游的自審清單會對照前幾場的讀音修正表、用過的配色與聲音，上游自己的那份表不在副本裡。固定記在使用者對決專案資料夾的一個檔（例如 `<專案>/battles_shared.md`），每場開工前讀，交付時把這場修過的字、配色與 DJ、兩位 rapper 的聲音設定補進去；不要每場各記一份。

## 流程

先讀 `<副本>/agent/skills/rap-battle/SKILL.md` 與它的 `references/`（設計、歌詞、生歌、鏡表、自審）、`<副本>/pipeline/template_battle/README.md`。階段照上游，每段列自檢，等使用者通過才往下：

| 階段 | 交付 | 這裡加的關卡 |
| :-- | :-- | :-- |
| 研究與對決設計 | 史實與爭議點（附出處）、片名、DJ、結局、配色 | 傳說要標明；史實查得到才用 |
| 歌詞 | 兩首完整歌詞與對照表 | 寫完歌詞與 DJ 口白就跑上游 `poly_check.py`（Mac 的 `film_mac.py run <對決資料夾> songtext` 會自動跑；它逐字查教育部辭典，字會送到辭典網站，先跟使用者說），`sing`、`dj.tts` 寫同音字、`show` 寫原字，改好才送去生歌 |
| 生歌 | 每人 2–4 版，給使用者試聽 | 見下方〈歌〉 |
| DJ 口白與混音 | `out/audio/mix.wav` | 見下方〈聲音〉 |
| 鏡表 | `battle.json` 的 `shots`（50–60 鏡）與字卡文字 | 每句歌詞都有對應畫面，畫首幀前排好；演唱鏡照上游 `video-spec.md` 寫慢而清楚的手勢；錨在 DJ 口白的鏡，用 `out/voice/ming/dj_align.json` 的字時間定切點，不用字數估 |
| 角色定妝與擂台 | `out/chars/`、`out/scenes/arena.png` | ✅ 定妝關卡（上游第 5 階段）：使用者選定三人定妝照（臉型、鬍型、頭飾都不同）與擂台，才畫首幀 |
| 首幀 | `out/first/_sheet.jpg` | ✅ 人工關卡 1：首幀總覽逐張看、手指數到 5 根 |
| H3 鏡頭 | `out/review/clips_*.jpg` | ✅ 人工關卡；見下方〈跑在哪裡〉 |
| 剪接與自審 | 成片、手機版、字幕、問題清單 | ✅ 人工關卡 3：Agent 先照自審清單看完、修完，送 codex-review，問題寫進 `out/review/qa/issues.md`，人一定要看完整成片，結果寫進 `out/review/acceptance.md`；Mac 改版用 `run … --ver N`；Colab 帶不了 `--ver`，重剪會蓋掉 `_v1`，重剪前先把上一版複製到專案資料夾 |
| 封面與上架包 | 封面三張、標題、說明、SEO、字幕 | 上游 `design.md`：封面每場都換、不沿用上一場的公式。照 `local-ai-short-film` 的 production-flow〈上架包〉做，字幕用 `srt` 階段的 `out/cut/<片名>_v<N>.srt` |

### 歌

照 `media-asset-kit` 的 `references/song-vocals.md` 選路，不另設一套。兩人各生一首。歌詞與曲風不要自己組，一律用上游 `songtext` 階段從 `battle.json` 寫出的檔：`out/songtext/suno_<A|B>_lyrics.txt`（結尾有 `[End]`）與 `suno_<A|B>_style.txt`（曲風超過 1000 字元會警告）給 Suno：有 Kie.ai key 就把這一對交給 `media-asset-kit` 的 `kie_suno.py submit --lyrics … --style … --tool-evaluation <專案>/TOOL_EVALUATION.md`（加 `--yes` 時程式會驗證第 2 步那份評估、`audio-song-generation` 列要是 `selected` 或 `fallback`，評估不在歌的資料夾上層所以要指定；公開與營利的授權未確認、風險由使用者承擔），沒有 key 但有付費 Suno 方案時網頁照貼；`yue_<A|B>_lyrics.txt`（YuE 段落標籤、每段四行、空段已拿掉）與 `yue_<A|B>_style.txt`（來自另一個欄位 `rappers.<A|B>.yue_style`）給 YuE2。`songtext` 只讀 `battle.json`、寫文字檔，不必開機也不必 runtime：Mac 用 `film_mac.py run <對決資料夾> songtext`，其他電腦在片資料夾跑 `python3 make_battle.py songtext`（2026-11-27 用系統 python3 實跑過）；改過歌詞或曲風就重跑。每次送出前先報點數，使用者同意才送。挑好的歌放成 `song/A.mp3`、`song/B.mp3`。沒有 Suno 且不營利時才用 YuE2，換之前先問使用者，營利作品不能用。在 Colab 是 `film … yue`：`film` 只把 `out/` 同步回來，雲端挑的第一名留在機器的 `song/`，關機就沒了。所以 `yue` 跑完，給使用者聽 `out/yue/<A|B>/` 的候選（排序在 `pick.json`），定案的那首（就算是第一名）用 ffmpeg 轉成本機片資料夾的 `song/A.mp3`、`song/B.mp3`，下一次 `film` 會一起上傳。Apple Silicon Mac（統一記憶體 32GB 以上）也可以不開機，在本機用 `media_kit.py song --engine yue2 --lyrics out/songtext/yue_<A|B>_lyrics.txt --style out/songtext/yue_<A|B>_style.txt` 每人生一首（照 `song-vocals.md`〈Apple Silicon Mac：YuE2〉），聽過定案後一樣轉成 `song/A.mp3`、`song/B.mp3`，就不必跑 `film … yue`。統一記憶體 64GB 的 Mac 改用 `film_mac.py run <對決資料夾> songtext yue` 更省事：上游 `pick_song.py` 照樣分離人聲、量 BPM、對齊、排序，第一名照上游放進 `song/`；目標 BPM 與一首都沒對到時怎麼做見〈跑在哪裡〉，聽過不滿意就照下面換歌的規則換。YuE2 怎麼抽都不滿意，或作品要營利不能用 YuE2 時，照上游的 Plan C 改用 ACE-Step（MIT）：上游是 `tools/ace_song.py` 每人抽 4 個 seed、`pick_song.py` 篩選，第一名轉成 `song/<A|B>.mp3` 再跑 `songs`。Mac 用 `film_mac.py tool <對決資料夾> ace_song.py battle <A|B> --style out/songtext/yue_<A|B>_style.txt --lyrics <歌詞> --out out/ace/<A|B> --model xl_turbo --seeds 1,2,3,4 --secs <秒> --key "D minor"`（`media-asset-kit` 的替身，參數與輸出照上游；這台只有 XL turbo，風格裡的「144 BPM」會拿掉改成 `--bpm`），再 `film_mac.py tool <對決資料夾> pick_song.py out/ace/<A|B> <歌詞> --bpm 144`，人聽過第一名再轉檔放進 `song/`。2026-11-27 在 Mac 跑通迷你場，踩到三件事：① **歌詞用 Suno 格式那份**（`suno_<A|B>_lyrics.txt`，有 `[Intro … 4 bars]`、`[Crowd]`、`[Outro]` 結構標籤）：只給 YuE 那份主歌，ACE-Step 會自己決定前奏長短，前奏還跟著 `--secs` 一起變長（B 的開口時間 30 秒版 7 秒、40 秒版 14 秒、52 秒版 27.5 秒）；給結構標籤後 4 版字對率 0.64–0.77，只給主歌最好 0.62。② **B 的歌要在最後一句之後還有 8 小節以上的伴奏**：上游 `audio` 從 B 的伴奏分軌接到「最後一句的小節線＋8 小節」，ACE-Step 的歌結尾會淡到無聲，伴奏不夠長就當掉（`operands could not be broadcast`）。B 的 `[Outro]` 寫成 10 小節、`--secs` 照小節數算（144 BPM 一小節 1.67 秒：前奏 4＋主歌每句 2＋觀眾 2＋尾奏 10 小節）。③ 歌的結構和範本預期不同時（例如 A 一開口就唱、B 前奏很長），`specs` 會報「鏡頭太短或順序錯」，照它列的鏡號改 `at`；B 前奏長時，換場那幾鏡改錨在 `b_first`。16 版的拍速全部落在 143.6 BPM（YuE2 那次 4 首有 3 首跑掉），生 4 版約 3–4.5 分鐘、`pick_song` 4 版約 5 分鐘。挑好的兩首接著從 `songs` 跑到 `srt` 全部通過：3 鏡 H3（試拍尺寸）802 秒、`cut` 109 秒、`review` 16 秒（DJ 句尾檢查「無」）、字幕 19 條，成片 66.4 秒。

- **想重抽（Colab）**：別靠刪檔。刪本機的檔碰不到雲端，`yue` 看到雲端有同名檔就整位跳過。把要重抽那位的 `rappers.<A|B>.song` 改成新檔名（例如 `song/A_v2.mp3`），再換一組沒用過的 seed：`colab film pipeline/<片名> songtext yue --env YUE_SEEDS=11,12,13,14,15,16,17,18,19,20 --yes`。`songtext` 不能省，不然改過的歌詞或曲風不會進去；舊的文字檔還在時 `yue` 不會自己重寫。另一位沒改檔名就不會重生；新舊候選會一起排進 `pick.json`（改過歌詞時舊 seed 的候選是舊詞，不要選），定案的那首轉成新檔名放進本機 `song/`。
- **不是 Suno 的歌（YuE2、ACE-Step）接範本的三個坑**（2026-11-27 Mac 跑完整 49 鏡時遇到，ACE-Step 迷你場也遇到）：
  - **歌被截斷**：YuE2 有時在最後幾句還沒唱完就結束（那一版 71.6 秒，最後一個字剛好在檔案結尾，最後三句聽寫 0 分），`audio` 會在找 A 唱完後的下一拍時當掉（`IndexError … size 0`）。`pick_song.py` 的排序看不出這點：第一名的 `songs` 報告裡最後一個字的時間等於歌長、或最後幾句全是 0 分，就換下一名（照下一條用新檔名）。
  - **B 唱完後伴奏不夠 8 小節**：上游 `audio` 從 B 的伴奏分軌接到「最後一句的小節線＋8 小節」，歌不夠長就當掉（`operands could not be broadcast`）。先重抽，或在歌詞寫足尾奏（ACE-Step 寫足 `[Outro]`，見〈歌〉）。`rappers.B.end_on_hold: true` 是上游給 Suno 自己收長音的歌用的：唱到最後一個字就收、不接伴奏尾巴，而且上游 `audio` 看到它就**不做殺句後的殘響（`tail_ring`）與補洞**，音樂在最後一字後零點幾秒就停。所以只給真的會自己收長音的歌；不得已用在 YuE2 時，cut 關卡的自審會量成片與手機版「A 最後一句、殺句之後 3 秒」有沒有掉到無聲，掉了就要修（2026-11-28 微積分之戰 v1：混音在殺句後無聲 1.75 秒，成片被觀眾歡呼補滿，沒有斷）。
  - **範本鏡表照 Suno 的長前奏排**：範本的開場 4 鏡排在 A 開口前 5–17 秒、換場 4 鏡排在 B 音樂開始後 2–15 秒，Suno 前奏約 16–17 秒才放得下；YuE2 的前奏約 12.5 秒，`specs` 會報「鏡頭太短或順序錯」。照它列的鏡號把那幾鏡往後收、間隔 0.8 秒以上（那場改成 A 開口前 11.6／8.5／6／3 秒、B 音樂開始後 2／5／8／10.8 秒）。**畫首幀之前先單獨跑一次 `specs`**：時間檢查在檢查首幀之前，錯在「沒有首幀」就代表時間過了，不必等一小時的圖畫完才發現。
- **整場一次排到底，人工關卡和自審都被跳過**（2026-11-27～28 Mac 原尺寸 49 鏡）：上游 `frames` 結束時印「人工關卡 1」、`h3` 結束時印「人工關卡 2」，階段寫在同一行時兩關都不停；上游另外規定交片前要跑的 `blurcheck`、`stutter`、`flashcheck` 等也沒人跑，成片才被看出很多快手勢糊掉（補跑：糊邊 12 鏡、每 4 格停一格 9 鏡、來回抖 22 鏡、L04 整個畫面閃）。現在 `film_mac.py run` 自己停在關卡並跑這些檢查（見〈跑在哪裡〉）。原尺寸下重拍一鏡要 20 分鐘以上，剪完才重拍還要再跑 48 分鐘的 `cut`，所以人工關卡 2 一定要在剪接前過。
  - **快手勢會糊，不是只有步數的問題**：上游預設每鏡 DMAD 4 步，範本 49 鏡只有 D01、N07 寫 `"draft": false`（14 步）。上游的說法是糊來自動作又快又大：寫 `battle.json` 時照上游 `references/video-spec.md`，演唱鏡寫慢而清楚的手勢（手放胸口、指向對手、數手指）、加 `calm: true`，不寫甩手、劈砍、丟東西，道具全程拿穩；一定要快的手勢才用 14 步，並抽 2 個 seed 挑清楚的。範本自己的 L04（把報告往後丟）、L05（手猛然往下劈）、L08（羽毛筆像劍一樣劈兩下）、T04（學生跳起來拋紙）就是被 `blurcheck` 標出來的鏡，照範本開新的一場時先改這類 `action`。
  - **已經排下去才發現壞圖**：`h3` 照鏡號的字母順序一鏡一鏡做。還沒做到的那鏡，把新圖同時換進 `out/first/<鏡號>.png` 和 `out/h3/<鏡號>/first.png`（`specs` 已經複製過一份，只換前者沒用），整場不必停。新圖照上游重畫的方式產生：同一份 `out/first/<鏡號>.prompt.txt`、同樣的參考圖（擂台、畫面裡的人，有饒舌手時加麥克風）。已經拍完的那鏡，換圖後要讓 `spec.json` 比 `clip.mp4` 新（例如 `touch`），`h3` 才會重拍。
  - **雲端額度用完時退到本機 Qwen 的首幀多半不能用**：那晚 11 張裡 9 張要重畫，有整張變成錯亂拼貼的、中近景畫成全身遠景的、純色棚拍背景沒有擂台和麥克風的、半透明殘影、背景亂碼字、旗子和地板徽章。雲端兩條都不通時腳本會停下來問；建議等額度恢復再畫，或分兩天跑。
  - **上游的多臉檢查在麥克風特寫上會誤報**：那晚標了 4 張「2 張臉／1 位角色」，放大看都只有一個人。被標的先放大看，不要直接重畫。
  - **插入鏡出現舞台金圈或多出人**：`battle.json` 沒填 `film_look_insert` 和 `arena_only` 時，空景的提示詞裡仍留著「舞台地板只有金圈」和「饒舌 MV」的電影感句，畫面就多一圈地漆或多出人（範本 README 列了這兩個選填欄位，範本本身沒填）。寫 `battle.json` 時就填上：`film_look_insert` 是拿掉饒舌、舞台字眼的電影感句，`arena_only` 填 `no_text` 裡只屬於擂台的那一句原文。
- **跑過 `songs` 之後要換歌（本機、Mac、Colab 都一樣）**：一律換成主檔名不同的新檔（例如 `song/A_v2.mp3`）並改 `rappers.<A|B>.song`，不要覆蓋原檔。這點刻意和上游不同：上游寫的是轉檔覆蓋 `song/` 裡的檔，但 `songs` 只看主檔名判斷分軌做過沒有（見下面）。`rappers.<A|B>` 裡為舊歌調過的 `last_word_end`、`align_from`、`yue_bpm` 要拿掉或重調，否則會照舊套到新歌。`songs` 判斷人聲分軌做過沒有只看主檔名，覆蓋同名檔或只改副檔名（`A.mp3` 改成 `A.wav`）都會讓新歌配上舊分軌，而且不會報錯。換好重跑 `songs` 和 `audio`，再跑 `frames`，照它列出的鏡號調整 `at`。已經拍過 H3 的話，`spec.json` 不含音訊內容，鏡長沒變的演唱鏡不會自動重拍，會留下舊嘴型：要重拍的只有 `kind: sing` 的鏡裡跟換歌那一位有關的，看 `battle.json` 的 shots（`out/h3/timeline.json` 只有 `kind`，沒有 `voice` 和 `at`）：不是 `voice: dj` 的，換 A 就看 `at` 為 `["A", …]` 或錨在 `a_` 開頭標記上的，換 B 就看 `["B", …]` 或 `b_` 開頭標記，其他錨法（秒數、`music_end`、`["dj", …]` 等）的一律算進去；`voice: dj` 的，只算錨在那一位標記上的（範本的 K01 錨在 `a_first`），錨在 `["dj", …]` 或 `["djs", …]` 的跟著口白走，不用重拍，看不出跟哪一位有關的也算進去。無聲鏡（`kind` 不是 `sing`）不用重拍。這是依上游程式推論，報價時寧可多算。這些都要重拍：先用 `colab forget` 移開它們的 `out/h3/<鏡號>/clip.mp4`（本機 runtime 把那些檔移到垃圾桶）。時間軸移動後，鏡長或對到的歌詞有變的鏡，`spec.json` 也會改寫而自動重拍，所以先單獨跑 `audio specs` 找出 spec 有變的鏡（做法見〈跑在哪裡〉第 4 點），spec 有變的鏡也一樣先移開舊 `clip.mp4`，報單元數，使用者同意才跑 `h3`，`ONLY` 列出這些鏡。

### 聲音

DJ 口白：上游範本的 `dj` 階段預設 Ming，參考音由 Breeze TTS 2 依 `voice_design` 設計。這條路（Breeze TTS 2 設計參考音、上游直接呼叫 Ming；BreezyVoice 備案還會用 Edge-TTS 做答案卷）不經全域聲音路由的 `voice-reply`，是 2026-11-10 核准的例外，條件是**每一片跑 `dj` 前都要先問使用者同意**，不同意就停在這段，不自動換引擎（見 `knowledge/聲音生成路由.md`〈五、各 skill 走哪條路線〉）。

- 跑 `dj` 前問使用者這一片同不同意時，一併確認 `voice_design` 的性別與年齡；範本已經寫了一組，也要問要不要沿用，不猜。
- Breeze TTS 2 不能商用。營利作品要用真人錄音當參考音 `out/voice/ref_K.wav`（內容要和 `voice_sample` 一字不差），這等於用 Ming 克隆那個人的聲音，照全域聲音路由的克隆規則：只在使用者點名時做，而且那個人要已經有取得本人同意的克隆 profile（`voxcpm2-voice-cloner` 建立、帶本機同意紀錄），錄音也要是同一個人、自己有權利；沒有這種 profile 就停下，不用來路不明的錄音。在 Colab 跑時，這段錄音和歌會跟著片資料夾上傳到 Google 在美國或歐盟的機器：錄音要另外取得那個人同意上傳，歌要先告訴使用者。
- Ming 失敗才用 BreezyVoice，而且 `dj` 與 `audio` 兩個階段都要指定，因為 `audio` 也靠這個設定找口白檔，沒指定會去讀 `out/voice/ming/`：沒檔就失敗，有失敗候選時會把沒通過的聲音混進去。本機 runtime 兩個階段都設 `DJ_TTS=breezyvoice`；Colab 上本機環境變數傳不上去，每次含這兩個階段的 `film` 都寫 `--env DJ_TTS=breezyvoice`，例如 `colab film pipeline/<片名> dj audio --env DJ_TTS=breezyvoice --allow-edge-tts --yes`（含 `dj` 時才要 `--allow-edge-tts`，使用者這一片當次同意才加，沒加腳本會停），後面的 `audio specs h3`、`audio cut review srt` 也一樣帶 `DJ_TTS`。用過 BreezyVoice 的片（有 `out/bv.json` 或 `out/voice/bv/`），含 `dj` 或 `audio` 的 `film` 沒帶 `DJ_TTS` 時腳本會停下；本機 runtime（Windows＋NVIDIA）是直接在片資料夾跑上游 `make_battle.py`，沒有這道 `DJ_TTS` 檢查，每次都自己設；每次要跑含 `dj` 的階段之前，一定先在同一個終端機跑 `local-ai-short-film` 的 `py -3 <skill>/scripts/local_film_setup.py runtime-preflight <對決資料夾> dj audio --env DJ_TTS=<ming 或 breezyvoice>`（或先設好環境變數 `DJ_TTS`；沒寫出 DJ 用哪個引擎就回 2），上游也用同一個 `DJ_TTS`，結束代碼 0 才跑上游：同意紀錄會記下這次的 `DJ_TTS`，挑音時值不同也會停；它會停在沒同意（使用者這一片當次同意才加 `--allow-edge-tts`，會寫當天有效的 `edge_tts_consent.json`）、營利作品或 `battle.json` 讀不出來的情況；啟用 Groq 挑音的電腦，挑音那一步沒有這份同意紀錄也會停（那時候候選已經念完，只是第二道防線，見 `local-ai-short-film` 的 `references/production-flow.md`）。這條路線會把 DJ 文字送到微軟 Edge-TTS 產生比對腔調用的答案卷，換之前要告訴使用者，營利作品不走這條（見 `local-ai-short-film` 的 `references/licenses-and-limits.md`）；Mac 的 `film_mac.py run` 含 `dj` 時要加 `--allow-edge-tts` 才會跑（使用者這一片當次同意才加），`battle.json` 標 `"commercial": true` 時加了也擋。都不行就停下回報，不換引擎。「Ming 失敗」指跑過但句子不合格；環境沒裝不算，見〈跑在哪裡〉。
- 句子沒過時，第一次 `dj` 會中止，但最接近的那一版 `dj_<key>.wav` 已經寫出來，再跑 `dj` 會略過那句、什麼都不報。改 `battle.json` 的 `dj.tts`，把沒過的句子一次全部清掉重念（分批做，上游會忘記前一批的結果）。Colab：`colab forget pipeline/<片名> out/voice/ming/dj_<key>.wav 'out/voice/ming/cand/dj_<key>_*' 'out/voice/ming/cand_trunc/dj_<key>_*'`（BreezyVoice 是 `out/voice/bv/dj_<key>.wav` 和 `'out/voice/bv/cand/dj_<key>_*'`，改的是 `lines` 的文字時再加 `out/voice/tw_<key>.wav`），再跑 `dj audio`；還有沒過的句子（含候選全被判句尾截斷、沒寫出口白檔的句子）時，腳本會擋下 `audio`。本機 runtime：把這些檔移到垃圾桶，再跑 `dj audio`，跑 `audio` 前自己看 `out/voice/ming/asr_picks.json`（BreezyVoice 是 `out/voice/bv/picks.json`）有沒有 `needs_review: true`。`ALLOW_REVIEW=1` 只在人實際聽過確認沒問題時才用；放行後，之後每次含 `audio` 的 `film` 都要再帶 `--env ALLOW_REVIEW=1`，這時 `dj` 一律單獨先跑、不帶它（帶著跑時，新念壞的句子也會被放行，腳本會擋），通過了再跑 `audio`。本機 runtime 一樣，跑 `dj` 時不設 `ALLOW_REVIEW`。
- **跑過 `dj_align.py` 或 `dj_pause.py` 的片，重念 DJ 不要照上一條清**：`dj_align.json`、`dj_align_orig.json` 是每一句共用的，上游 `dj_pause.py` 只在 `dj_align_orig.json` 不存在時複製一次，之後每次都用它改寫整份 `dj_align.json`，手動清檔或順序不對都會讓停頓切在字中間。改 `battle.json` 的 `dj.tts` 後，在有本機 runtime（Voice 環境）的電腦跑本 skill 的 `scripts/dj_redo.py`：`python3 <本 skill 資料夾>/scripts/dj_redo.py pipeline/<片名> <key…>`（在副本根目錄執行；片資料夾也可以給絕對路徑）。Apple Silicon Mac 改經 `film_mac.py tool` 跑：`python3 "$F" tool <對決資料夾> "{{SYNC_ROOT}}/skills/rap-battle/scripts/dj_redo.py" <對決資料夾的絕對路徑> <key…> [選項…]`（`$F` 見〈跑在哪裡〉；工具在片資料夾裡執行，所以第二個資料夾給絕對路徑），這樣它用 Mac 的 Voice 環境，呼叫 `make_battle.py` 時帶 `film_mac.py` 的 `battle_mac.json`；下面寫的 `dj_redo.py pipeline/<片名> …` 在 Mac 都照這個寫法換。Mac 上目前只實跑過 `--rebuild --dry-run`。它一次照順序做完：把那幾句的口白、候選與插停頓的原檔移到片資料夾旁的 `.dj_redo_backup/<片名>/<時間>/`（在片資料夾外，`colab film` 不會一直上傳），跑 `dj` 重念並檢查聽寫，重跑 `dj_align.py`，把沒插停頓的句子的時間寫進 `dj_align_orig.json`，照設定重插停頓（每插一句都再對齊一次）。插過停頓的句子第一次用要給 `--pause "<key> 字=秒 …"`（寫要停頓的字和秒數；這次不要停頓就只寫 `<key>`），設定記在 `out/voice/ming/pause_settings.json`；重念時，那句的口白若已經換過（手動用 `dj_pause.py` 改停頓、照上游方式重念、換聲音），工具會停下、列出記下的設定，要你用 `--pause` 重新給（`--rebuild` 例外：它照記下的設定全部重插，換聲音就是靠這個，見下面換聲音那條）。這支片在雲端還有 `film` 在跑、或上一段的 `out/` 還沒拿回本機時不要跑 `dj_redo`：之後拿回來時，雲端整個 `out/` 會蓋掉它做好的口白與設定。`battle.json` 裡還沒有口白檔的句子要一起列進來：`dj` 會順便念它們，列進來工具才會檢查它們的聽寫。中途停下時（不管是報錯、當掉或被中斷）改好再跑同一個指令，會從停下的地方接著做：已經過聽寫、檔案也沒被換過的句子留著，只重念沒過的；要放棄這一輪，跑同一支工具加 `--abandon`（`dj_redo.py pipeline/<片名> --abandon`），它會把這一輪在 `out/voice/ming/` 改過的檔和停頓設定放回開始前的樣子（換過 DJ 聲音之後才放棄時，舊聲音的檔不放回；這一輪用舊聲音念出來的口白與候選，靠工具記下的指紋認得出來的會移開，不看檔案時間；認不出來的留在原處並列出來，換聲音之後已經用新聲音念過那幾句就留著，不確定就照換聲音的順序清掉 `dj_*`），不要手動刪進度。工具會記下每一句是用哪個參考音 `out/voice/ref_K.wav` 念的（存它的指紋）：這一輪做到一半換了參考音，或其他句子是用別的參考音念的，工具會停下，不讓一句換一個聲音。從沒用這個工具念過的句子沒有紀錄，工具念過之後又手動重念的句子也一樣，只能看檔案時間，參考音比口白新兩分鐘以上才擋（這類句子手動插過停頓時，口白的時間會變新，也看不出來）；工具念過、之後只手動用 `dj_pause.py` 插過停頓的句子，工具比對的是插停頓前的原檔，認得出來。在 Colab 上只用 `forget` 移開參考音再跑 `dj`，上游會重新設計參考音、卻略過已經有口白的句子，解壓回本機後時間也看不出來，所以本機沒有 `ref_K.wav`、`battle.json` 裡卻有句子已經有口白時，含 `dj` 的 `colab film` 會擋下；換聲音一律照下面那條整片重念。確定參考音沒換、只是檔案時間變新（例如用複製的方式放回原本的 `ref_K.wav`），就在同一個指令加 `--same-voice`。聽寫沒過或候選全被判句尾截斷時要先改 `dj.tts` 再跑；上游在補抽做完前就停了，或寫聽寫結果寫到一半被中斷（工具會把只寫一半的 `asr_picks.json` 移開、放回其他句的結果），處理好上游的錯誤照原樣再跑即可。人實際聽過沒過的那幾句、確定只是聽寫聽錯，就在同一個指令加 `--allow-review`，會留下人聽過的那一版、不再重念（第一次跑不能加；之後用 `colab film` 跑含 `audio` 的階段要帶 `--env ALLOW_REVIEW=1`，本機跑 `audio` 不用）。做完再跑 `audio`；Colab 上這支片的 `colab film` 開跑前會比對本機與雲端整個 `out/voice/ming/`（含 `cand/`、`cand_trunc/`），本機改過或移走的檔先刪掉雲端那份（上游只比檔案大小，跑完又會把雲端整個 `out/` 蓋回本機；本機整個 `out/voice/ming/` 不在時不比對，雲端那份會留著、跑完又帶回來）；本機 runtime 在別台電腦時，帶過去時用這台的片資料夾整個取代那台的舊資料夾（合併會留下那台的舊口白與插停頓的原檔），做完再用那台的 `out/voice/ming/` 整個取代這台的，兩邊都不要合併；在那台改過 `battle.json`（例如聽寫沒過時改 `dj.tts`）的話，也把它帶回來蓋掉這台的。`dj_redo` 還沒做完時，含 `dj`、`audio`、`specs`、`h3`、`cut`、`review` 或 `srt` 的 `colab film` 會擋下：先用同一個指令把它做完，或用 `--abandon` 放棄。`pause_settings.json` 或 `asr_picks.json` 壞掉（讀不出 JSON 物件）時，這些 `colab film` 也會擋下並說明怎麼處理（工具本身也會停下）。照 0.1.x 舊說明清掉過 `dj_align_orig.json` 的片，工具在清掉後還沒重建、或停頓夠長時會擋下；做過舊流程的片，先跑 `dj_redo.py pipeline/<片名> --rebuild` 並給每一句插過停頓的 `--pause`，它會把這些句子換回原檔、重新對齊、全部重插。
- 插停頓用上游 `dj_pause.py`（本機 Voice 環境）。片裡插兩句以上停頓時，每次跑完都再跑一次 `dj_align.py`：上游每次都用 `dj_align_orig.json` 改寫整份 `dj_align.json`，只更新當次那一句，前一句的位移會不見。
- **H3 拍過之後才重念 DJ、換 DJ 聲音或改用 BreezyVoice**：`spec.json` 不含音訊，DJ 鏡不會自己重拍，新聲音會配舊嘴型，也不會報錯。`battle.json` 標 `voice: dj` 的鏡都要重拍：先用 `colab forget` 移開它們的 `out/h3/<鏡號>/clip.mp4`，報重拍的單元數（時間軸有移動的鏡 spec 也會變，一起算），使用者同意才跑，`ONLY` 列出這些鏡（見〈跑在哪裡〉第 4 點）。換 DJ 聲音（改 `voice_design` 或 `voice_seed`）時，設計好的參考音 `out/voice/ref_K.wav` 和每句口白只要已存在，`dj` 都會略過，要一起清掉再跑 `dj audio`（放行過 `ALLOW_REVIEW` 的話照前面那條分開跑；跑過 `dj_align.py` 的片照這一條最後的順序）；Colab 是 `colab forget pipeline/<片名> out/voice/ref_K.wav 'out/voice/ming/dj_*' 'out/voice/ming/cand/dj_*' 'out/voice/ming/cand_trunc/dj_*'`（BreezyVoice 後兩個樣式換成 `'out/voice/bv/dj_*' 'out/voice/bv/cand/dj_*'`），本機 runtime 把這些檔移到垃圾桶。這會連 `dj_align.json`、`dj_align_orig.json` 與插停頓的原檔一起清掉（停頓設定在 `out/voice/ming/pause_settings.json`，`dj_*` 清不到）。跑過 `dj_align.py` 的片：還有沒做完的 `dj_redo` 時先用 `--abandon` 放棄；清之前先在本機 runtime 跑 `scripts/dj_redo.py pipeline/<片名> --rebuild --dry-run`，它會列出設定裡沒有紀錄的停頓（手動插的；只列出句子，字和秒數工具不知道，要自己記下來）；清完只跑 `dj`（先不要跑 `audio`；有句子沒過聽寫時，先用 `dj_redo.py` 重念那幾句，工具會列出記下的停頓，照舊就照它列的寫法給 `--pause`），再跑 `dj_redo.py pipeline/<片名> --rebuild`（沒有紀錄的那幾句用 `--pause` 給），它會重新對齊並把列出的停頓插回去，沒有紀錄、也沒給的停頓不會自己回來；最後才跑 `audio`。Colab 上，`pause_settings.json` 記了停頓、片裡卻沒有對應的原檔時，含 `audio` 或之後階段的 `colab film` 會擋下並照這個順序提示；確定新聲音不要這些停頓，就照提示用 `--rebuild --pause "<key>"` 把它們改成不插。
- 成片一定要人聽過，交付寫實際引擎。

### 跑在哪裡

一律先由 `local_film_setup.py detect` 判斷。

- **Apple Silicon Mac（統一記憶體 64GB 以上，`detect` 會建議這條）**：不開 Colab，用 `media-asset-kit` 的 `film_mac.py` 在本機跑上游 `make_battle.py`。上游程式不改，只把只能在 NVIDIA 上跑的工具換成這台的元件；每個階段換成什麼、實測時間與踩坑見 `media-asset-kit` 的 `references/film-mac.md`。對決資料夾放哪裡都可以，不必放在副本的 `pipeline/` 下。不花 Colab 單元，但 Codex CLI 或 Gemini 生圖會用到使用者自己的方案額度。
  ```bash
  F="{{SYNC_ROOT}}/skills/media-asset-kit/scripts/film_mac.py"
  python3 "$F" check --battle              # 每個階段缺哪些元件；缺的先報下載量，同意才 media_kit.py install
  python3 "$F" new <對決資料夾> --battle    # 從上游範本開一場，再改 battle.json
  python3 "$F" run <對決資料夾> songtext yue        # 有 Suno 只跑 songtext 再照〈歌〉送 → 人聽、挑定 song/
  python3 "$F" run <對決資料夾> songs dj audio      # → 人聽 DJ 口白
  python3 "$F" run <對決資料夾> chars scenes       # → 使用者選定定妝照與擂台
  python3 "$F" run <對決資料夾> frames             # → 人看 out/first/_sheet.jpg 與手指放大表
  python3 "$F" run <對決資料夾> specs              # 時間檢查；specs 和 h3 一起跑時，拍之前先檢查每一鏡的提示詞
  ONLY="<鏡號> <鏡號>" python3 "$F" run <對決資料夾> h3 --h3-size 672x384   # 可先小尺寸試拍；正式拍前把試拍的 clip.mp4 移到垃圾桶，不然會停下
  ONLY="<鏡號> …" python3 "$F" run <對決資料夾> h3   # 已有拍好的鏡之後一律帶 ONLY → 人看 out/review/clips_*.jpg
  python3 "$F" run <對決資料夾> cut review srt      # → 人看完整成片
  python3 "$F" qa <對決資料夾> h3                   # 修完、重拍完，重跑那一關的自審（frames、h3、cut、audio）
  ```
  每個 `→` 是人工關卡，使用者確認才跑下一行。`run` 照上游的關卡分段（2026-11-28 起）：一次只跑到下一個關卡，自動跑那一關上游規定的自審（首幀拼圖、手指、自己切鏡、閃爍、頓挫與來回抖、動作糊邊、顏色漂移、動作量、成片規格與響度、破音字、逐句聽寫、人聲破洞、音量），結果寫在 `out/review/qa/<關卡>.md`，印出 `GATE：`（要人看什麼、下一段的指令，帶著這次的選項）就停；不列階段也一樣，最後一段也會印。只審成片用到的鏡（`out/h3/timeline.json`；`ONLY=` 只審那幾鏡）。上游規定要修到 0 的（閃爍、修不掉的頓挫、來回抖、動作糊邊、人聲破洞、手機版超過 30MB、工具沒跑成或沒檢查完）會讓 `run` 以 5 結束，照報告修好、`qa` 重跑過才往下。使用者說「這次直接做到好」才加 `--through-gates`，那次同意只算那一次；自審照跑，有要修的照樣停。每一關做了什麼與 Mac 上的差異見 `media-asset-kit` 的 `references/film-mac.md`〈人工關卡與自審〉。子技能、範本說明與自審清單在 Mac 上讀 `$MEDIA_KIT_HOME/h3/upstream/agent/skills/rap-battle/` 與同一份副本（見〈開工前〉第 1 點）。要注意：
  - `rappers.<A|B>.yue_bpm` 是 `yue` 階段留版的目標 BPM（沒填就用 `yue_style` 裡的「NNN BPM」），上游 `pick_song.py` 只留差 1 BPM 以內的版本；一首都沒對到時 `yue` 會停下、不放歌，每首量到的 BPM 印在輸出（`BPM 89.1 → 不要`）。順序：先多抽 seed 重跑，`YUE_SEEDS=11,12,13,14,15,16,17,18,19,20 python3 "$F" run <對決資料夾> yue`（已經放好歌的那位會跳過）；還是沒有，才把那位的 `yue_bpm` 改成實際量到的值再跑 `yue`。兩人要落在同一個 BPM 才跑 `songs`，不同時上游會警告 A→B 接不準；另一位要跟著換時，照〈歌〉換歌的規則改新檔名再抽。這台的實測見 `film-mac.md`。
  - 生圖路線是 Codex CLI → Gemini → 本機 Qwen，但 `run` 預設只用 Codex（`--engines codex`）：某張畫不出來時整場停下，執行記錄最後有一行 `ASK：…`（哪一張、原因、幾點恢復、要加的 `--engines`）。照那行問使用者要等額度恢復，還是改用 Gemini 或本機 Qwen，同意後加上那個引擎接著跑，已畫好的不重畫（2026-11-27 決定）。整夜無人看管的長片可以開跑前先問一次，同意的引擎一開始就寫進 `--engines`，那次同意只算那一次。用了哪個引擎寫在 `out/codex/gen_image.jsonl`，交付照實寫。營利作品不加 `qwen`（不能商用），交付前仍看 `gen_image.jsonl` 確認。
  - DJ 參考音用 Breeze TTS 2（mlx-audio）；口白照上游 `make_ming.py` 挑選與聽寫修正，只把「念一句」換成 mlx 版 Ming。Ming 不合格、要照〈聲音〉的條件改 BreezyVoice 時，Mac 也照上游：每次含 `dj` 或 `audio` 的 `run` 都在指令前加 `DJ_TTS=breezyvoice`（例如 `DJ_TTS=breezyvoice python3 "$F" run <對決資料夾> dj audio --allow-edge-tts`；`--allow-edge-tts` 只在使用者這一片、這一次同意 DJ 文字送到微軟 Edge-TTS 後才加，沒加 `run` 會停在 `STOP：`，只有 `audio` 的那幾次不用加）。BreezyVoice 在 Mac 的 CPU 上每句 8 個候選、每個約 13–64 秒（句子越長越久）；迷你場實測四句裡有兩句 8 個候選都沒過聽寫，所以 Mac 上 DJ 仍先用 Ming（見 `media-asset-kit` 的 `references/film-mac.md`）。
  - H3 很慢：開拍前用 `film-mac.md` 的每鏡實測時間乘上鏡數，先報預估時間；`push_end` 的鏡算兩次，14 步的鏡（白模、群舞、帶 LoRA 的打鬥、流淚）每鏡約是 4 步鏡的 1.4 倍（2026-11-27 實測 672×384 三秒：4 步 233–269 秒、14 步 365 秒，載入與解碼是固定開銷）。`h3` 有鏡失敗時 `make_battle.py` 照樣回 0，對照 `out/h3/<鏡號>/clip.mp4` 補拍再進 `cut`。已經有拍好的鏡之後，每一次 `h3` 都用 `ONLY` 只列這次要拍、而且沒有 `clip.mp4` 的鏡；要重拍的鏡先把舊 `clip.mp4` 移到垃圾桶（不用 `colab forget`），要換結果再加 `seed_bump` 並跑 `audio specs h3`。
- **Colab（小顯卡、統一記憶體不到 64GB 的 Mac，或要快一點時）**：一律經 `python3 "{{SYNC_ROOT}}/skills/local-ai-short-film/scripts/local_film_setup.py" colab <子指令>`，下面簡寫 `colab …`。片子資料夾放在副本的 `pipeline/` 下，每個會開機或花單元的動作都先報價，使用者同意才加 `--yes`：
  1. 第一次要先過 `local-ai-short-film` 的授權地區確認（`colab-ack`）。
  2. 有 Suno 時，等歌定案、鏡表寫好再開機，寫歌期間機器閒著會被收回，開機費白付。`colab start --yes` 完整安裝（約 10 分鐘，Agent 用背景執行；被中斷就重跑同一個指令，雲端那份還在跑時腳本會等它跑完，不會再裝一份；安裝有步驟失敗時腳本會停下，照它的說明讓使用者決定），不能加 `--h3-only`，Voice 環境、Ming、YuE2 都在完整安裝裡。第一次開機接著跑 `colab smoke --yes`。
  3. 分段 `colab film pipeline/<片名> <階段…> --yes`：`yue`（沒有 Suno 時）、`songs dj audio`、`chars scenes`、`frames`、`audio specs h3`、`audio cut review srt`（定妝和首幀分開，照上游第 5 階段）。一次一段，跨人工關卡或不列 stage 腳本會擋。整場 49 鏡上游估約 1.5–2 小時、15–18 單元。跑 `film`、`colab pull`、`start`、`smoke`、`keepalive` 時本機不能睡：腳本靠持續查詢雲端，讓機器不被當成閒置收回。macOS 上腳本會自動用 `caffeinate` 擋閒置睡眠，但闔上筆電仍會睡，跑的時候不要闔上；Windows 請使用者自己在系統設定把睡眠關掉（這是改系統設定，Agent 不代改）。
     `specs`、`cut` 前面固定帶 `audio`，上游 README 少了這個。每次 `film` 都會重傳 `song/`，解壓後檔案時間變成當下，上游的換歌防呆就會判定歌比混音新而中止。`audio` 只重混音，不重生歌或口白；`spec.json` 內容沒變，已拍好的鏡不會重拍。本機有歌卻沒帶時腳本會先停下。
     畫面只有進度，完整輸出存在片資料夾的 `out/film.log`，每段跑完都要讀：BPM 不同、低分句、首幀多畫人這些警告只寫在那裡。雲端階段失敗、有鏡頭沒拍出來或抓不到 `film.log` 時，腳本回非 0 並印出原因，這時不能往下一段走，就算畫面寫著 `out/ 已同步回`。上游看到錯誤訊息就不等了、或下載失敗時，腳本會接著等雲端跑完（最多 2 小時，機器開著照常扣單元），再自己把 `out/` 拿回來；上游等滿 2 小時才放棄時，腳本只再看一次雲端：一段跑滿 2 小時多半是卡住了，把已花的時間告訴使用者，由使用者決定繼續等（`colab pull pipeline/<片名> --wait <分鐘>`）或放棄。畫面寫 `out/ 沒有同步回本機` 時**不要重跑 `film`**：上傳會用本機的舊檔蓋掉雲端剛做好的新檔（例如補拍的 `clip.mp4`），付過費的重拍就沒了，`h3` 還會當成已經拍好。照畫面馬上執行 `colab pull pipeline/<片名>`，它只等和下載、不上傳也不開機；機器閒置約 20 分鐘會被收回，收回後沒拿回來的就沒了。`film` 中途被打斷（關掉視窗、Ctrl+C、Agent 的背景工作停了）也一樣：腳本記得這段還沒拿回來，下一次 `film` 和同一台的 `colab stop` 都會擋下，先跑 `colab pull`。雲端還有另一段在跑時，`film` 也不會開始。
  4. 等使用者看關卡時機器照樣扣單元，閒置約 20 分鐘會被收回。短時間就留著，要久一點先問使用者：`colab keepalive --minutes N --yes`，或確認這段的 `out/` 已同步回本機、定案的歌已放進本機 `song/` 後 `colab stop`，回來再 `start`（會再付一次開機費）。重開後 `out/` 會整包上傳。上游 10-29 實測含 `out/yue/` 的 380 MB 上傳失敗（當時還沒有重試；11-01 起失敗會重試 4 次，上限沒有重測），`batch` 也記錄過約 96 MB 一次上傳失敗；歌定案後後面的階段用不到它，`stop` 之後、下次 `start` 之前先把 `out/yue/` 移到副本以外的地方（機器還開著時移走，下一次 `film` 又會從雲端同步回來）（留在副本裡的其他資料夾，`start` 仍會打包上傳）。已經有拍好的鏡之後，**每一次** `h3`（含審完重拍）都要用 `--env "ONLY=<鏡號> <鏡號>"` 列出這次要拍的鏡，而且只列沒有 `clip.mp4` 的鏡：要重拍的鏡先用 `colab forget pipeline/<片名> out/h3/<鏡號>/clip.mp4` 移開舊片段，要換一個結果再加 `seed_bump`（加了就一定要跑 `audio specs h3`，只跑 `h3` 會照舊的 seed 拍出同一支）。腳本會擋沒列 `ONLY`、或列了還留著 `clip.mp4` 的鏡。機器重開後整包重傳會打亂檔案時間，一直到關機都是亂的：舊片段還在的鏡，上游可能當成已拍好跳過，也可能整批重拍，只有移開舊片段是確定的。不確定哪些鏡的 spec 會變時，先把本機 `out/h3/` 底下的 `spec.json` 複製一份到副本以外，單獨跑 `audio specs`，比對同步回來的新檔，內容有變的鏡先 forget 它們的 `clip.mp4`，再一起列進 `ONLY`、單獨跑 `h3`。`frames`、`specs` 之後 `out/` 就可能接近這個大小（上游沒實測，是依檔案格式估），H3 拍完後多半超過：要 `stop` 前先看本機 `out/` 多大並告訴使用者，超過約 100 MB 就先問使用者改用 `keepalive` 留住機器；從 `specs h3` 到最後審完成片（含審完重拍）一律用 `keepalive`；真的被收回：重開前先把可重生的東西移到副本以外（`out/post/`、`out/cut/`、`out/review/`、`out/yue/`，以及每鏡的 `out/h3/<鏡號>/first.png`、`guide.wav`（下次 `specs` 會重新產生）和 `clip_savevideo.mp4`（H3 的原始輸出，成品是旁邊的 `clip.mp4`）），再 `start` 接著跑沒做完的那段；上傳還是斷線就停下回報，不要一直重試：這時這支片在 Colab 上做不完，把已花的單元和本機已有的成果告訴使用者。每段 `film` 結束都會把整個 `out/` 打包下載，H3 之後每次數百 MB 起跳。上游在 Colab 只實測過 4 鏡，整場 49 鏡的時間、單元與 `out/` 大小都沒實測，報價時講明。
  5. 要重做已經做好的東西：上傳只會蓋檔，不會刪雲端的檔，所以只改 `battle.json` 或只刪本機的檔都會被跳過（`out/voice/ming/` 例外：`film` 開跑前腳本會比對，本機改過或刪掉的檔先刪掉雲端那份；整個資料夾都不在時不比對）。上游 README 寫 `frame_seed_bump` 加了就好，在 Colab 不成立（H3 重拍要先 forget 舊的 `clip.mp4`）。用 `colab forget pipeline/<片名> <out/ 底下的檔案樣式…>`：刪掉雲端的檔，把本機的檔移到工具資料夾的 `forgotten/`，不另外開機。樣式裡有 `*` 時，macOS、Linux 與 PowerShell 要加單引號；Windows cmd 不加引號（cmd 不展開 `*`，單引號會原樣傳進去被擋下）。
     - 重畫首幀：那鏡加 `frame_seed_bump` 或改 `frame` → `colab forget pipeline/<片名> out/first/<鏡號>.png` → `colab film pipeline/<片名> frames --yes`。那鏡已經拍過 H3 的話，也要 forget 那鏡的 `out/h3/<鏡號>/clip.mp4`，之後 `audio specs h3` 時列進 `ONLY`。
     - 重做角色或場景：改那個角色的 `chars_seed` 或 `arena.seed` → forget `out/chars/<A|B|K>.png` 或 `out/scenes/arena.png`，用到它的首幀也一起 forget → `colab film pipeline/<片名> chars scenes frames --yes`。用到它的鏡已經拍過 H3 的話，也要 forget 那些鏡的 `clip.mp4` 再重拍。
  6. 全部做完 `colab stop`，再用 `colab status` 確認，並回報剩餘單元。
- **不要照打上游的指令**：上游 README 寫的 `python cloud/colab_h3.py …`、`colab_only.py` 會跳過授權確認、花費 `--yes` 與金鑰過濾，上游還會把 `OPENAI_API_KEY` 帶上機器。讀到時一律換成上面的 `colab …`；`colab_only.py` 這條路本 skill 不用。範本資料夾的 `kie_suno.py`、`suno_replace.py` 一送就扣點、不先估價，一律改用 `media-asset-kit` 的 `kie_suno.py`（`submit`、`replace` 都先報點數）；上游 `tools/vc_swap.py` 照 `local-ai-short-film` 的〈只換念錯的字〉做，它會下載不能商用的 MMS_FA，先問。
- **本機 runtime（Windows＋NVIDIA）**：照上游 README 在片資料夾用 Voice 環境跑 `make_battle.py <階段>`，一樣分段。開工前先確認 runtime 的工具夠新：`make_battle.py` 執行的是 `C:\AI\tools` 裡的工具（`yue_song.py`、`pick_song.py`、`make_ming.py`、`h3_shot.py` 等），那份是安裝時從副本複製一次的，`install` 更新副本不會更新它；舊版會讓 `yue` 找不到檔，或讓 DJ 悄悄念錯字。拿副本 `tools\` 比對，不一樣或拿不準就整個 `tools\` 重新複製（舊資料夾先改名留底），之後重跑 `groq-pick --enable` 與上游 `smoke_test.py`，全部 OK 再做（同 `local-ai-short-film` 的 `references/production-flow.md`〈替換已拍好鏡頭裡的角色〉第 3 點）。上游的標準安裝沒有 YuE2（`docs/06_安裝.md` 的唱詞歌段）：跑 `yue` 前先查 `setup/downloads_yue2.json` 列的 `destination` 檔案在不在，缺的話把下載量（約 3.96 GB）告訴使用者，同意才裝。DJ 預設的 Ming 在 Windows 本機這條路**本 skill 沒有驗證過**（上游在自己的機器上跑過，但安裝文件缺一段）：上游 `AGENT_SETUP.md` 的 2f 節是選用，只把節點 clone 進 `ComfyUI-0.41.0\custom_nodes\`，整份文件沒有安裝 ComfyUI 0.41 本體的步驟（Ming 模型約 3.0 GB，見 `setup/downloads_ming.json`）。所以本機跑 `dj` 前，Ming 還沒實際跑通就停下，把這個情況告訴使用者，由使用者決定：自己把 Ming 裝好跑通、整片改走 Colab，或同意改用 BreezyVoice（照〈聲音〉的條件）。不要自己猜著裝 ComfyUI 0.41，也不要自動換引擎。跑 `h3` 時明設 `H3_BACKEND=local`：沒設時上游用 `nvidia-smi` 判斷，判斷失敗或顯卡不夠就會自己把 H3 送到 Colab，繞過花費關卡；設成 `colab` 或 `both` 也一樣。`h3` 有鏡失敗時 `make_battle.py` 照樣回 0，要看畫面的 `失敗：`，或對照 `out/h3/<鏡號>/` 有沒有 `clip.mp4`；有缺就補拍，直接進 `cut` 會用首幀靜圖代替。
- 不要在 Mac 或小顯卡上直接執行 `make_battle.py h3`：它會自己把 H3 送到 Colab，繞過花費關卡。Mac 一律經 `film_mac.py`（它設 `H3_BACKEND=local`）。

### 圖片

預設 `image_backend: qwen`，不會產生額外費用。`img25` 要付費與 OpenAI 金鑰，只在使用者明確要求、而且在本機 runtime 畫圖時才用；每張都是一次付費生圖（角色、擂台加每鏡首幀），先報張數與費用，同意才跑；金鑰放 `~/.codex/secrets/openai_api_key`，執行時設 `OPENAI_KEY_FILE` 指向這個檔（上游 `img25.py` 會自己讀，不印出來），不寫進專案。Colab 上會被擋下，金鑰不帶到雲端機器。所以營利作品只有 Colab 時，本 skill 目前沒有出圖路線（Qwen-Image 2.1 不能商用；`img25` 只打 OpenAI API，但本 skill 只寫了本機 runtime 的步驟，Mac 直接跑沒驗證過），開工就要講明，不要等花完歌與 DJ 的費用才在 `chars` 卡住。Mac 的 `film_mac.py` 遇到 `image_backend: qwen` 時改用 Codex CLI 畫（路線是 Codex → Gemini → 本機 Qwen，往下一個換之前先問使用者）；營利作品不換到 Qwen（見〈跑在哪裡〉）。`image_backend: img25` 在 Mac 沒實測過，`film_mac.py` 會在畫圖的階段先擋下，報完張數與費用、使用者同意才加 `--allow-img25`。

### 自審

照 `<副本>/agent/skills/rap-battle/references/review-checklist.md` 逐條過，問題寫成表（時間、鏡號、問題、處理）；清單要對照前幾場的地方讀〈開工前〉第 5 點的跨場紀錄。範本資料夾的工具相依不同：`lyric_audit.py`、`poly_check.py --audio` 要 Voice 環境的模型套件，Windows 本機 runtime 能直接跑，Mac 經 `film_mac.py tool`（下面）；`level_scan.py`、`motion_check.py` 只要 numpy、scipy、soundfile 或 ffmpeg，這台有裝就能跑。全雲端時至少跑 `review` 階段，其餘改用切窗聽寫（照全域 STT 路線，Groq 優先）與人工檢查，並照實寫沒跑哪些。

交給人看完整成片之前，照 `local-ai-short-film` 的 `references/production-flow.md`〈外部審核（codex-review）〉送一輪外部審核（模型用全域預設，附字卡、每秒一格總表與自審結果）。

- 人看完成片（人工關卡 3）之後的修改，照 `video-creation-automation/references/gotchas.md`〈修改回合〉：一輪只動一層，第二版起逐句對帳上一輪的意見。
- 要另外做或改字卡、片名卡、投票卡的進出場時，有裝 `motion-craft` 就先查動態做法目錄：`python3 "{{SYNC_ROOT}}/skills/motion-craft/scripts/motion_pick.py" --need <情境詞> --media live-footage`（疊在成片上的卡；做成網頁互動時用 `--media web`），代號記進 `out/review/qa/issues.md` 那一條的處理欄；上游範本原有的字卡樣式不因為目錄有就換。沒裝就略過。
- 字卡、片名卡、投票卡、封面字與上架包的標題說明是自己寫給人看的字：中文和英文、數字之間留一個半形空白（「第 3 回合」「DJ 開場」），全形標點旁不留。歌詞與 DJ 口白是這條全域規則（`core-rules.md` 的中英文間距）以外的例外：它們雖然是自己寫的，卻要原樣餵給生歌、強制對齊與字幕程式，多一個空白會讓對齊的字數對不上、唱法也可能變，所以照上游格式寫，不為了這條在裡面加空白（影片類的間距檢查要擋時，用那支檢查的放行寫明這個理由）；人物的正式名稱照原樣。
- 字卡上的字慢慢漂、或跟著畫面慢推時，算出來會一格一格跳：原因與修法見 `code-animation-video/references/pitfalls.md`〈文字與字型〉「文字進場之後還在一格一格跳」。

- **Apple Silicon Mac**：上游工具與範本的檢查程式用 `python3 "$F" tool <對決資料夾> <腳本> [參數…]` 跑（`$F` 見〈跑在哪裡〉；預設 Voice 環境，`lyric_audit.py`、`resing_lines.py` 這類只讀文字的聽寫走 WhisperX，對齊與 `pron_guard.py` 用 CPU 上的 faster-whisper `large-v3-turbo`，`device="cuda"` 改 CPU，Windows 的 `\` 檔名樣式也修好）。可用在 `lyric_audit.py`、`poly_check.py`（文字模式與 `--audio`；會連教育部辭典網站查讀音；`--audio` 先跑 `dj_align.py`，2026-11-27 Mac 實跑出 DJ 錄音比對）、`gap_check.py`、`dj_align.py`、`dj_pause.py`、`splice_resing.py`（2026-11-28 Mac 實跑：接點報告、拍子差、「接點還在字上」警告都正常）、`resing_lines.py`（`media-asset-kit` 的替身：上游那支寫死〈Bravo 之戰〉的檔名，替身改成照 `battle.json` 找原曲、候選可以給檔案路徑或標籤）、`voice_diff.py`、`flashcheck.py --clips`、`motion_check.py`、`level_scan.py`、`finger_sheet.py`。這些大多不用手動跑：`film_mac.py run` 在每個關卡自動跑（見 `media-asset-kit` 的 `references/film-mac.md`〈人工關卡與自審〉），修完用 `film_mac.py qa <對決資料夾> <關卡>` 重跑。
  - `gap_check.py` 只用在局部重唱接回的歌：拿接好那首的人聲和原唱比，要設 `GAP_VOCALS=<接好那首的人聲分軌>`。整首換成另一個版本（例如 YuE 的第二名）不是接歌，不比。
  - `voice_diff.py` 透過 BreezyVoice 的連結找到 `campplus.onnx`；前場要放在 `BATTLE_FILMS` 指的資料夾下的 `<場>/battle/`（上游的寫法）。`film_mac` 的自審會把同層有 `battle.json` 的資料夾（加上 `BATTLE_PREV_DIRS`）連結成這個結構再跑，所以每場對決放在同一個上層資料夾就好。2026-11-27 用測試對決當前場實跑：同一首歌的人聲相似 0.92、不同人約 0.5。
  - `finger_sheet.py`（2026-11-28 起 Mac 可跑）：`film_mac` 的啟動修補處理 Windows 寫法的 YOLO 路徑，`install h3local` 裝 `ultralytics`（AGPL-3.0，只在本機審片用），姿勢模型第一次執行時下載（118 MB）；首幀關卡與 H3 關卡自動跑。放大表抓不到靠畫面邊緣的手，每鏡完整首幀仍要看。
  - 聽寫門檻（`songs` 的低分句 0.5／0.3、`lyric_audit.py`）是在 `large-v3` 上調的，Mac 用 turbo。2026-11-27 用 `FILM_MAC_WHISPER=large-v3` 重跑測試場的 `songs` 對照：A 歌字對率 turbo 0.62、large-v3 0.59；143.6 BPM 的 B 歌兩個都聽不出來（turbo 0.13 是重複亂字，large-v3 0.07 把伴奏段幻聽成影片片尾的「請訂閱」字樣），標出來的低分句幾乎是同一批。turbo 不比 large-v3 差，但唱詞聽寫兩個都不可靠：低分句一律由人聽過，快歌更要整首聽。2026-12-15 起 `lyric_audit.py` 在 Mac 改用 WhisperX，24 句慢歌比對漏聽的字數相近、要人聽的多 2 句；快歌沒比過。

## 停止條件

- 使用者還沒聽過歌，就要往下做鏡頭。
- DJ 的 `voice_design` 沒有性別與年齡，或使用者還沒同意這一片的 DJ 用上游範本的引擎。
- Colab：沒有 `colab-ack` 紀錄、這次花費還沒同意，或想不列 stage 整條跑。
- Colab：`film` 回非 0 或列出沒拍出來的鏡，原因還沒處理就想跑下一段；或畫面寫 `out/ 沒有同步回本機`，卻想重跑 `film` 而不是 `colab pull`。
- Mac：`film_mac.py check --battle` 還列著缺的元件，使用者也還沒同意下載；或還沒報整場 H3 的預估時間就要開拍。
- 本機 runtime：YuE2 還沒裝，使用者也還沒同意下載；Ming 還沒跑通，使用者也還沒決定怎麼做；或 `h3` 有鏡沒拍出來就想進 `cut`。
- 營利用途仍用 YuE2、Qwen-Image 2.1、Breeze TTS 2、BreezyVoice 備用路線的 Edge-TTS 答案卷，或用到 `poly_check.py --audio` 的 MMS_FA。
- 營利用途還沒告訴使用者：`songs` 一定會用授權不明的 BS-RoFormer 分出人聲與伴奏，伴奏會混進成片（見 `local-ai-short-film` 的 `references/licenses-and-limits.md`）。
- 參考音或角色肖像沒有權利。

## 驗收

- 歌、定妝、首幀、H3、成片各有使用者的確認紀錄（`out/review/acceptance.md`，技術自審與使用者驗收分開），`TOOL_EVALUATION.md` 通過驗證。
- 自審清單逐條有結論，問題清單 `out/review/qa/issues.md` 的每一條都有處理，沒跑的工具照實列出；codex-review 最後一輪沒有擋點。
- 封面與上架包做完（照 `local-ai-short-film` 的 production-flow〈上架包〉）。
- 片尾與說明有 AI 生成標示；交付寫明歌曲來源、DJ 實際引擎、聽寫實際引擎（上游用 faster-whisper `large-v3`；Mac 的 `film_mac.py` 是 `songs` 用 faster-whisper `large-v3-turbo`，其他看 stderr 的 `[asr]` 行，多半是 WhisperX）、圖片後端與花費。

## 三 Agent adapter

- 共用步驟：三個 Agent 都呼叫 `local_film_setup.py` 與同一份上游副本，輸出相同的片資料夾與成片。
- Codex adapter：sandbox 權限同 `local-ai-short-film`；長時間 Colab 工作用背景執行並自己確認進度。
- Claude adapter：用 Bash 執行；`colab start`、`colab smoke`、`colab film`、`colab pull` 與 Mac 的 `film_mac.py run` 都會跑十分鐘以上，用背景執行並等完成通知。子技能用 Read 從副本讀，不放進 `.claude/skills/`。
- AntiGravity adapter：用終端機工具執行，同樣讀副本裡的子技能。
- Fallback：Agent 不能跑 shell 時，使用者在終端機自己跑上面的指令，把輸出貼回來。
- 驗證：見〈驗收〉。

## 授權

說明文字改寫自 YouTube 頻道「山獅霸的多重宇宙」（`https://github.com/mathruffian-dot`）的 `shanshiba-workflow` 文件，原文件採 CC BY-NC 4.0 授權（條款 `creativecommons.org/licenses/by-nc/4.0`），因此本 skill 的文字同樣只限非商業使用。上游程式碼為 MIT；模型授權見 `local-ai-short-film` 的 `references/licenses-and-limits.md`。
AGENT_LAZYPACK_RAP_BATTLE_SKILL_MD_0E95F5A366

# rap-battle/agents/openai.yaml
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rap-battle/agents/openai.yaml")"
cat > "{{SYNC_ROOT}}/skills/rap-battle/agents/openai.yaml" <<'AGENT_LAZYPACK_RAP_BATTLE_AGENTS_OPENAI_YAML_DEB9755D27'
interface:
  display_name: "饒舌對決影片"
  short_description: "兩位人物各唱一首互嗆的橫式影片：歌詞、生歌、鏡表、成片與自審"
  default_prompt: "用 $rap-battle 幫我規劃一場饒舌對決影片，先確認題材、Suno 與顯卡環境。"
AGENT_LAZYPACK_RAP_BATTLE_AGENTS_OPENAI_YAML_DEB9755D27

# rap-battle/scripts/dj_redo.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rap-battle/scripts/dj_redo.py")"
cat > "{{SYNC_ROOT}}/skills/rap-battle/scripts/dj_redo.py" <<'AGENT_LAZYPACK_RAP_BATTLE_SCRIPTS_DJ_REDO_PY_C478706934'
#!/usr/bin/env python3
"""Re-record DJ lines of a rap battle film and redo their alignment and pauses, in order, in one run.

The upstream battle template keeps DJ timing in two files under out/voice/ming. dj_align.py writes dj_align.json from the
recordings. dj_pause.py copies dj_align.json to dj_align_orig.json once (the first pause in the film), keeps each paused
line's untouched take as dj_<key>_orig.wav, cuts every pause from those two, and rewrites the whole dj_align.json from
dj_align_orig.json with only the line it was run on moved. Re-recording a line by hand therefore leaves old times in
dj_align_orig.json, and pausing lines in the wrong order cuts in the middle of words. This tool runs the steps itself:

  1. move the lines' recordings, candidates and pause originals aside (to .dj_redo_backup/<film>/<time>/ next to the film);
  2. run make_battle.py dj, which records the missing lines and checks them by ear (ASR);
  3. run dj_align.py, then put every unpaused line's times into dj_align_orig.json (the new lines included);
  4. run dj_pause.py for each line that should have a pause, and dj_align.py again after each one (dj_pause.py rewrites
     dj_align.json from dj_align_orig.json, which would put the other paused lines' unpaused times back). The tool
     writes dj_align_orig.json and dj_<key>_orig.wav itself, whole, before dj_pause.py runs, so an interrupted copy
     never leaves half a file for dj_pause.py to cut from.

The settings and the progress live in out/voice/ming/pause_settings.json, written before each step that changes files.
When a line is re-recorded, its remembered pause is used only while its recording is still the one this tool left;
when the recording changed since (a pause moved by hand, a new voice), the pause has to be given again, and the old
setting is shown. --rebuild is the exception: it cuts every recorded setting again, on whatever recording is there. A run that
stops halfway is finished by running the same command again (after changing dj.tts when the ASR check failed or every
candidate was cut short; the reference voice must be the same): lines that passed the check are kept (while their files
are unchanged) and only the others are recorded again; a failed pause step records nothing again. The ASR notes of the other lines are kept in the progress before upstream rewrites asr_picks.json; an asr_picks.json that upstream left half written is set aside, the other lines' notes go back, and this run's lines count as not recorded. --allow-review
is only for a run that stopped at the ASR check, after a person listened to the takes that failed it: it keeps exactly
those takes and records nothing. --abandon gives an unfinished run up: every file it changed in out/voice/ming goes back to
how it was before the run (the backups it made are checked first; after a new DJ voice nothing of the old voice comes
back, the takes and candidates it can tell by their digests this run recorded with the old voice are set aside, and the
ones of these lines it cannot tell stay where they are and are listed), and its settings are put back.
A run records which reference voice (out/voice/ref_K.wav, by its digest) each line was recorded with; a partial re-record
stops while a line left as it is was recorded with another voice. Lines it never recorded are judged by file times only, which a whole out/
unpacked by colab film at once hides; --same-voice skips that time check when the reference is known to be the same
(put back by copying, which makes it look new). --rebuild puts pauses back from
the settings: it repairs a film whose dj_align_orig.json was cleared or rebuilt by hand (every paused line goes back to
its untouched take, dj_align_orig.json is set aside, dj_align.py runs, every pause is cut again), and pauses a new DJ
voice again.

Usage:
  python3 dj_redo.py <film folder> <key> [<key> ...] [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--allow-review] [--same-voice] [--dry-run]
  python3 dj_redo.py <film folder> --rebuild [--pause "KEY 字=秒 ..."]... [--python VOICE_PYTHON] [--dry-run]
  python3 dj_redo.py <film folder> --abandon [--dry-run]
--pause "verdict 下毒=0.3 是誰=0.55" sets a line's pauses (the same words dj_pause.py takes); --pause "verdict" means none.
It runs on the computer that has the Voice environment (the local runtime): the upstream scripts need it. Standard
library only, so the tool itself runs from any Python 3.9 or later.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

LEDGER = "pause_settings.json"  # not dj_*: the note for a new DJ voice clears out/voice/ming/dj_*
PICKS = "asr_picks.json"
UNSETTLED = "pending"  # the "wav" of a pause setting given to a run that has not finished: never matches a recording
# How far a paused line's last word may end past the end of its untouched take before its times count as paused ones.
END_SLACK = 0.15
GIVE_UP = "要放棄這一輪、把檔案放回開始前的樣子，就用 --abandon"


class Stop(Exception):
    pass


def say(text: str) -> None:
    print(f"[dj_redo] {text}", flush=True)


def digest(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    except OSError as exc:
        raise Stop(f"讀不了 {path.name}（{exc}）：關掉開著它的程式再跑同一個指令") from exc


def wav_seconds(path: Path) -> float | None:
    """Length of a RIFF/WAVE file from its fmt and data chunks (PCM or float), or None when it cannot be read."""
    try:
        with path.open("rb") as handle:
            if handle.read(4) != b"RIFF":
                return None
            handle.read(4)
            if handle.read(4) != b"WAVE":
                return None
            rate = block = None
            while True:
                head = handle.read(8)
                if len(head) < 8:
                    return None
                chunk, size = head[:4], struct.unpack("<I", head[4:])[0]
                if chunk == b"fmt ":
                    fmt = handle.read(size)
                    rate, block = struct.unpack("<I", fmt[4:8])[0], struct.unpack("<H", fmt[12:14])[0]
                    if size & 1:
                        handle.read(1)
                elif chunk == b"data":
                    return size / (rate * block) if rate and block else None
                else:
                    handle.seek(size + (size & 1), 1)
    except (OSError, struct.error):
        return None


def read_object(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Stop(f"讀不了 {path.name}：{exc}") from exc
    if not isinstance(data, dict):
        raise Stop(f"{path.name} 的格式不對（要是物件）")
    return data


def write_object(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
        os.replace(temp, path)
    except OSError as exc:
        raise Stop(f"{path.name} 寫不進去（{exc}）：多半是磁碟滿了或檔案被其他程式開著。處理好再跑同一個指令") from exc


def copy_whole(source: Path, target: Path) -> None:
    """Copy through a temporary file, so an interrupted copy never leaves half a file under the real name."""
    temp = target.with_name(target.name + ".tmp")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, temp)
        os.replace(temp, target)
    except OSError as exc:
        raise Stop(f"{source.name} 複製成 {target.name} 失敗（{exc}）：多半是磁碟滿了或檔案被其他程式開著。處理好再跑同一個指令") from exc


def parse_pause(spec: str) -> tuple[str, list[str]]:
    """"verdict 下毒=0.3 是誰=0.55" -> ("verdict", ["下毒=0.3", "是誰=0.55"]); "verdict" -> ("verdict", [])."""
    parts = spec.split()
    if not parts:
        raise Stop("--pause 要寫成 \"KEY 字=秒 …\"；不要停頓就只寫 KEY")
    key = parts[0][3:] if parts[0].startswith("dj_") else parts[0]
    for item in parts[1:]:
        word, _, sec = item.partition("=")
        try:
            ok = bool(word) and float(sec) > 0
        except ValueError:
            ok = False
        if not ok:
            raise Stop(f"--pause 的 {item} 看不懂：要寫成 字=秒（那句裡要停頓的字，和停幾秒）")
    return key, parts[1:]


def default_python() -> Path:
    if os.environ.get("MEDIA_KIT_FILM_MAC") == "1" and os.environ.get("PY_VOICE"):
        return Path(os.environ["PY_VOICE"])   # Apple Silicon Mac: started through media-asset-kit's `film_mac.py tool`
    root = Path(os.environ.get("AI_ROOT", r"C:\AI"))
    venv = root / "Voice" / "venv"
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


class Film:
    def __init__(self, folder: Path, python: Path, allow_review: bool, dry: bool):
        # abspath, not resolve: a venv's bin/python is a link, and following it would leave the venv
        self.dir, self.python = folder.resolve(), Path(os.path.abspath(str(python)))
        self.allow_review, self.dry = allow_review, dry
        self.voice = self.dir / "out" / "voice" / "ming"
        self.align, self.orig, self.picks = self.voice / "dj_align.json", self.voice / "dj_align_orig.json", self.voice / PICKS
        # outside the film folder, so `colab film` does not upload the backups again and again
        self.backup = self.dir.parent / ".dj_redo_backup" / self.dir.name / dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        try:
            self.ledger = read_object(self.voice / LEDGER) if (self.voice / LEDGER).is_file() else {}
        except Stop as why:
            raise Stop(f"{why}。pause_settings.json 壞了（工具都是寫好暫存檔才換上，多半是手動改過或磁碟出錯）：改回正確的 JSON 再跑；"
                       "救不回來就把它移到別處再跑，工具會忘記記下的停頓與還沒做完的一輪（那一輪開始前的舊檔在片資料夾旁的 "
                       ".dj_redo_backup/，插過停頓的句子要重新給 --pause）") from why
        for part in ("pauses", "approved", "voices"):
            if not isinstance(self.ledger.get(part), dict):
                self.ledger[part] = {}

    def pending(self) -> dict | None:
        pending = self.ledger.get("pending")
        return pending if isinstance(pending, dict) else None

    def lines(self) -> dict:
        lines = read_object(self.dir / "battle.json").get("dj", {}).get("lines", {})
        return lines if isinstance(lines, dict) else {}

    def wav(self, key: str) -> Path:
        return self.voice / f"dj_{key}.wav"

    def kept(self, key: str) -> Path:
        return self.voice / f"dj_{key}_orig.wav"

    def rel(self, path: Path) -> str:
        return path.relative_to(self.dir).as_posix()

    def paused(self) -> list[str]:
        return sorted(p.name[3:-len("_orig.wav")] for p in self.voice.glob("dj_*_orig.wav"))

    def paused_lines(self) -> list[str]:
        """Paused lines still in battle.json: a renamed or removed line's original is left alone, dj_align.py skips it."""
        lines = self.lines()
        return [key for key in self.paused() if key in lines]

    def saved(self, key: str) -> list[str] | None:
        """The pause setting recorded for the line, whatever its recording is now."""
        entry = self.ledger["pauses"].get(key)
        return list(entry["args"]) if isinstance(entry, dict) and isinstance(entry.get("args"), list) else None

    def remembered(self, key: str) -> list[str] | None:
        """The pause this tool last left on the line, while the line is still the recording it left; else None."""
        entry = self.ledger["pauses"].get(key)
        if isinstance(entry, dict) and isinstance(entry.get("args"), list) and entry.get("wav") == digest(self.wav(key)):
            return list(entry["args"])
        return None

    def untouched(self, key: str) -> Path:
        """The line's take as it was recorded: its pause original when it has one."""
        return self.kept(key) if self.kept(key).is_file() else self.wav(key)

    def voice_of(self, key: str) -> str | None:
        """The reference voice (its digest) this tool recorded the line with, while the line is still that take."""
        entry = self.ledger["voices"].get(key)
        if isinstance(entry, dict) and entry.get("take") and entry.get("take") == digest(self.untouched(key)):
            return entry.get("ref")
        return None

    def note_voices(self) -> None:
        """Every line's take goes with the reference voice now: the run recorded its lines with it, and the others passed
        the voice check when it began."""
        ref = digest(self.dir / "out" / "voice" / "ref_K.wav")
        self.ledger["voices"] = {k: {"ref": ref, "take": digest(self.untouched(k))} for k in self.lines() if self.wav(k).is_file()}

    def notes_now(self) -> dict:
        """asr_picks.json, or {} when there is none."""
        if not self.picks.is_file():
            return {}
        try:
            return read_object(self.picks)
        except Stop as why:
            raise Stop(f"{why}。asr_picks.json 壞了（多半是上游寫聽寫結果時被中斷）：把它移到別處再跑同一個指令。"
                       "移走後已經念好的句子沒有聽寫紀錄，不確定有沒有過聽寫的句子就一起列進來重念") from why

    def candidates(self, key: str) -> list[Path]:
        pick = re.compile(rf"dj_{re.escape(key)}_s\d+")  # cand/<name>_s<seed>.wav; open must not take open_beats
        return [p for folder in ("cand", "cand_trunc") for p in sorted((self.voice / folder).glob(f"dj_{key}_*"))
                if pick.match(p.stem)]

    def store(self, path: Path, move: bool) -> None:
        if not path.exists():
            return
        target = self.backup / path.relative_to(self.dir)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if move:
                shutil.move(str(path), str(target))
            else:
                shutil.copyfile(path, target)
        except OSError as exc:
            raise Stop(f"{path.name} {'移' if move else '複製'}不了（{exc}）：多半是播放器或其他程式正開著它。關掉後再跑同一個指令，"
                       "會從這一步接著做") from exc

    def set_aside(self, path: Path) -> None:
        self.store(path, move=True)

    def keep_copy(self, path: Path) -> None:
        self.store(path, move=False)

    def begin(self, mode: str, keys: list[str], plan: dict[str, list[str]], files: list[Path],
              approved: list[str] | None = None) -> dict:
        """The progress of a new run, saved once before anything changes: what every file it may touch was, the settings,
        and the takes a person approved (saved with the rest, so a stop right after this keeps them)."""
        pending = {"mode": mode, "plan": plan, "backups": [], "kept": {}, "passed": {}, "failed": {},
                   "approved": list(approved or []), "before": {self.rel(p): digest(p) for p in files},
                   "ref": digest(self.dir / "out" / "voice" / "ref_K.wav"), "had_settings": (self.voice / LEDGER).is_file(),
                   "settings": {part: {k: self.ledger[part].get(k) for k in keys} for part in ("pauses", "approved")}}
        if mode == "redo":
            pending.update(keys=sorted(keys), stage="start")
            for key in keys:  # given up by hand halfway, the line then asks for its pause again instead of losing it
                self.ledger["pauses"][key] = {"args": plan[key], "wav": UNSETTLED}
        self.ledger["pending"] = pending
        self.save()
        return pending

    def note_backup(self) -> None:
        pending = self.pending()
        if pending is not None and str(self.backup) not in pending["backups"]:
            pending["backups"].append(str(self.backup))
            self.save()

    def run(self, *args: str, what: str) -> int:
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        env.pop("ALLOW_REVIEW", None)  # set in the shell, it would let a take nobody heard through
        if args and args[0] == "make_battle.py" and env.get("MEDIA_KIT_FILM_MAC") == "1" and env.get("FILM_MAC_FILM"):
            args = (*args, "--battle", Path(env["FILM_MAC_FILM"]).name)   # film_mac's copy points at the upstream folder
        say(f"{what}：{self.python} {' '.join(args)}")
        try:
            return subprocess.run([str(self.python), *args], cwd=str(self.dir), env=env).returncode
        except OSError as exc:
            raise Stop(f"沒辦法執行 Voice 環境的 Python（{exc}）：確認 {self.python} 能跑（或用 --python 指定），再跑同一個指令，會從這一步接著做") from exc

    def step(self, *args: str, what: str) -> None:
        code = self.run(*args, what=what)
        if code != 0:
            raise Stop(f"{what}沒有跑完（結束代碼 {code}），原因在上面。改好再跑同一個 dj_redo 指令，會從這一步接著做；{GIVE_UP}")

    def realign(self) -> None:
        self.step("dj_align.py", what="重新對齊")

    def sync_untouched(self) -> None:
        """Every line without a pause gets its current times in dj_align_orig.json, where dj_pause.py cuts from."""
        if self.orig.is_file():
            old, new = read_object(self.orig), read_object(self.align)
            for key, times in new.items():
                if not self.kept(key).is_file():
                    old[key] = times
            write_object(self.orig, old)

    def ensure_kept(self, key: str) -> None:
        """The line's untouched take as dj_<key>_orig.wav, written whole by this run before dj_pause.py cuts from it."""
        made = self.pending().setdefault("kept", {})
        if self.kept(key).is_file():
            if made.get(key) and made.get(key) == digest(self.kept(key)):
                return
            raise Stop(f"dj_{key}_orig.wav 已經在，但不是這一輪留下的原檔，不知道它是不是完整的原始錄音。{GIVE_UP}")
        made[key] = digest(self.wav(key))
        self.save()  # before the copy: a run stopped right after it still knows the original is its own
        copy_whole(self.wav(key), self.kept(key))

    def pause_all(self, plan: dict[str, list[str]]) -> None:
        todo = [(key, args) for key, args in sorted(plan.items()) if args]
        if todo and not self.orig.is_file():
            others = [key for key in self.paused_lines() if key not in plan]
            if others:
                raise Stop(f"dj_align_orig.json 不見了，{'、'.join(others)} 的停頓沒辦法照原本的時間重切。{GIVE_UP}，再跑 --rebuild")
            write_object(self.orig, read_object(self.align))  # what dj_pause.py would copy, but never half written
        for key, args in todo:
            self.ensure_kept(key)
            code = self.run("dj_pause.py", key, *args, what=f"幫 {key} 插停頓")
            if code != 0:
                raise Stop(f"幫 {key} 插停頓沒有跑完（結束代碼 {code}），原因在上面。最常見的是 --pause 寫的字不在這句裡（上游只說 substring not found）："
                           f"照 battle.json 裡這句的字，用 --pause \"{key} 字=秒\" 給正確的設定，再跑同一個指令；其他原因改好後照原樣再跑；{GIVE_UP}")
            # the take this run cut: --abandon after a new voice tells it apart from a take of the new voice by this
            self.pending().setdefault("paused", {})[key] = digest(self.wav(key))
            self.save()
            self.realign()  # dj_pause.py put the other paused lines' unpaused times back into dj_align.json

    def restore_notes(self) -> None:
        """Put back the ASR notes of lines this run did not record: upstream rewrites asr_picks.json with its own lines."""
        notes = (self.pending() or {}).get("notes") or {}
        current = self.notes_now()
        back = {name: kept["note"] for name, kept in notes.items()
                if name not in current and isinstance(kept, dict) and kept.get("wav")
                and kept.get("wav") == digest(self.voice / f"{name}.wav")}
        if back:
            write_object(self.picks, {**current, **back})

    def remember(self, plan: dict[str, list[str]], approved: list[str]) -> None:
        for key, args in plan.items():
            now = digest(self.wav(key))
            self.ledger["pauses"][key] = {"args": args, "wav": now}
            if key in approved:
                self.ledger["approved"][key] = now  # a person heard this take; `colab film … audio` needs ALLOW_REVIEW=1
            else:
                self.ledger["approved"].pop(key, None)
        self.ledger.pop("pending", None)
        self.save()

    def save(self) -> None:
        write_object(self.voice / LEDGER, self.ledger)


def check_ready(film: Film, keys: list[str], rebuild: bool, detect_old: bool = True) -> None:
    if not (film.dir / "battle.json").is_file():
        raise Stop(f"{film.dir} 裡沒有 battle.json，這個工具只處理饒舌對決的片")
    if os.environ.get("DJ_TTS", "ming") != "ming":
        raise Stop("這支工具只處理 Ming 念的 DJ 口白（dj_align.py、dj_pause.py 只看 out/voice/ming）；BreezyVoice 的片照 rap-battle 說明重念")
    for script in ("make_battle.py", "dj_align.py", "dj_pause.py"):
        if not (film.dir / script).is_file():
            raise Stop(f"片資料夾裡沒有 {script}：這支片不是從饒舌對決範本建的，或範本太舊")
    if not film.python.is_file():
        raise Stop(f"找不到 Voice 環境的 Python：{film.python}。在有本機 runtime 的電腦上跑，或用 --python 指定"
                   "（AI_ROOT 下的 Voice/venv 裡的 python）")
    unknown = [key for key in keys if key not in film.lines()]
    if unknown:
        raise Stop(f"battle.json 的 dj.lines 裡沒有 {'、'.join(unknown)}：key 要寫那裡的名字（例如 open、verdict）")
    if not rebuild and not (film.dir / "out" / "voice" / "ref_K.wav").is_file():
        raise Stop("out/voice/ref_K.wav 不在：上游 dj 會用 Breeze TTS 2 重新設計參考音，只有這次重念的句子會換成新聲音。"
                   "先放回原本的 ref_K.wav；要換 DJ 聲音就照 rap-battle 說明整片重念")
    if not rebuild and detect_old:
        try:
            old = read_object(film.orig) if film.orig.is_file() else None
        except Stop as why:
            raise Stop(f"{why}。dj_align_orig.json 壞了（多半是手動插停頓時被中斷）：先跑一次 --rebuild，"
                       "每一句插過停頓的句子都要給 --pause（工具會把它們換回原檔、重新對齊、全部重插）") from why
        for key in film.paused_lines():
            seconds = wav_seconds(film.kept(key))
            times = (old or {}).get(key)
            last = times[-1][2] if isinstance(times, list) and times and isinstance(times[-1], list) and len(times[-1]) == 3 else None
            if old is None or (seconds is not None and isinstance(last, (int, float)) and last > seconds + END_SLACK):
                raise Stop(f"dj_{key}_orig.wav 還在，但 dj_align_orig.json " + ("不在" if old is None else f"裡 {key} 的時間比原檔還長")
                           + "：這支片照舊版說明清掉或重建過 dj_align_orig.json，插過停頓的句子時間已經亂了。先跑一次 --rebuild，"
                             "每一句插過停頓的句子都要給 --pause（工具會把它們換回原檔、重新對齊、全部重插）")


def resolve_pauses(film: Film, keys: list[str], given: dict[str, list[str]]) -> dict[str, list[str]]:
    """The pause for each line: given now, else what this tool left on it (if its recording is unchanged), else none
    when the line has neither a pause original nor a recorded pause. Anything else has to be given."""
    plan, missing = {}, []
    for key in keys:
        known = film.remembered(key)
        if key in given:
            plan[key] = given[key]
        elif known is not None:
            plan[key] = known
        elif film.kept(key).is_file() or film.saved(key):
            missing.append(key)
        else:
            plan[key] = []
    if missing:
        old = [f"{key} 上次記下的是「{' '.join(film.saved(key))}」，照舊就寫 --pause \"{key} {' '.join(film.saved(key))}\""
               for key in missing if film.saved(key)]
        raise Stop(f"{'、'.join(missing)} 的停頓不是這個工具上次留下的樣子（第一次用、之後手動改過，或口白已經換過）："
                   f"用 --pause 給現在要的設定，例如 --pause \"{missing[0]} 字=秒\"（寫那句要停頓的字和秒數）；"
                   f"這次不要停頓就寫 --pause \"{missing[0]}\"" + ("。" + "；".join(old) if old else ""))
    return plan


def describe(pending: dict) -> str:
    return f"重念 {' '.join(pending.get('keys') or [])}" if pending.get("mode") == "redo" else "--rebuild"


def unfinished(pending: dict) -> str:
    return f"上一次 dj_redo（{describe(pending)}）還沒做完：先用一樣的參數再跑一次把它做完；{GIVE_UP}"


def failure(result: dict, good: list[str], code: int | None) -> Stop:
    failed, missing, early, cut = result["failed"], result["missing"], result["early"], result["cut"]
    if not (failed or missing or early or cut):
        return Stop(f"上游沒有正常結束（結束代碼 {code}），原因在上面；這幾句都念好、也過了聽寫，不用改 dj.tts："
                    f"處理好再跑同一個指令，會接著對齊、插停頓；{GIVE_UP}")
    why = "；".join(part for part in (f"沒過聽寫：{'、'.join(failed)}" if failed else "",
                                      f"候選全被判句尾截斷：{'、'.join(cut)}" if cut else "",
                                      f"上游在補抽做完之前就停了：{'、'.join(early)}" if early else "",
                                      f"沒有念完或沒有聽寫結果：{'、'.join(missing)}" if missing else "") if part)
    advice = []
    if failed or cut:
        advice.append("沒過聽寫或全被截斷的句子，改 battle.json 的 dj.tts（截斷的可以把句尾改成「……」或換個說法；同一句同一個 seed 會念出同一版，"
                      "照原樣重跑不會變）後再跑同一個 dj_redo 指令，只會重念沒過的句子"
                      + ("；人實際聽過那幾句、確定只是聽寫聽錯，就在同一個指令加 --allow-review，會留下剛念好的這一版"
                         if failed and not (cut or early or missing) else ""))
    if early or missing:
        advice.append("補抽沒做完或沒念完的句子，多半是上游中途出錯（例如 ComfyUI 沒起來、顯存不夠，原因在上面）："
                      "處理好再照原樣跑同一個指令，會重念這幾句，不用改 dj.tts")
    return Stop("重念沒有過（" + why + "）。上面是上游的訊息，不要照它手動刪 cand 或加 ALLOW_REVIEW。" + "。".join(advice)
                + (f"（{'、'.join(good)} 已經通過，留著）" if good else "") + f"；{GIVE_UP}")


def next_steps(film: Film) -> str:
    """What comes after a finished run: pauses still to put back, lines nobody passed, takes a person kept."""
    lines = film.lines()
    picks = film.notes_now()
    heard = film.ledger["approved"]

    def kept_by_person(key: str) -> bool:
        return bool(heard.get(key)) and heard.get(key) == digest(film.wav(key))

    waiting = sorted(k for k in lines if film.saved(k) and not film.kept(k).is_file())
    unpassed = sorted(k for k in lines if isinstance(picks.get(f"dj_{k}"), dict) and picks[f"dj_{k}"].get("needs_review")
                      and not kept_by_person(k))
    person = sorted(k for k in lines if kept_by_person(k))
    steps = []
    if waiting:
        steps.append(f"{'、'.join(waiting)} 記著停頓，卻沒有插停頓的原檔（多半是換過 DJ 聲音）：先用同一支工具對這個片資料夾跑 --rebuild 把停頓插回去")
    if unpassed:
        steps.append(f"{'、'.join(unpassed)} 還沒過聽寫、也沒有人放行：照 rap-battle 說明處理（改 dj.tts 重念，或人聽過後放行）")
    steps.append("再跑 audio" if steps else "接著跑 audio")
    if person:
        steps.append(f"{'、'.join(person)} 是人聽過留下的那一版：用 colab film 跑 audio 時要帶 --env ALLOW_REVIEW=1"
                     "（含 dj 時先單獨跑 dj、不帶它；本機跑 audio 不用）")
    return "。".join(steps) + "；H3 拍過的 DJ 鏡要重拍，見 rap-battle 說明。"


def settle(film: Film) -> dict:
    """After make_battle.py dj (or after a run that stopped during it): sort this run's lines, then put back the other
    lines' ASR notes. Their old notes were taken out before recording, so a note is new. A line whose check failed counts
    as failed only when upstream finished its second round for it (it re-draws seeds 101-104 before giving up)."""
    pending = film.pending()
    try:
        picks = film.notes_now()
    except Stop:
        # upstream stopped while writing the notes: this run's lines count as not recorded, the others' notes come back
        film.note_backup()
        film.set_aside(film.picks)
        say(f"asr_picks.json 只寫了一半（上游寫聽寫結果時被中斷），移到 {film.backup}；這一輪的句子當作沒念完，其他句的聽寫結果放回去")
        picks = {}
    noted = film.picks.stat().st_mtime if film.picks.is_file() else None

    def fresh(path: Path) -> bool:
        # upstream writes every take before asr_picks.json, also in its second round, which rewrites the takes that
        # passed: a file written after the notes was not checked
        return noted is not None and path.stat().st_mtime <= noted

    def second_round_done(key: str) -> bool:
        for seed in range(101, 105):
            takes = [p for p in (film.voice / "cand" / f"dj_{key}_s{seed}.wav", film.voice / "cand_trunc" / f"dj_{key}_s{seed}.wav")
                     if p.is_file()]
            if not takes or not fresh(takes[0]):
                return False
        return True

    made = pending.setdefault("made", {})
    for key in list(pending.get("todo") or []):
        for path in (film.wav(key), *film.candidates(key)):
            if path.is_file():
                made[film.rel(path)] = digest(path)
    result = {"failed": {}, "missing": [], "early": [], "cut": []}
    for key in list(pending.get("todo") or []):
        note, wav = picks.get(f"dj_{key}"), film.wav(key)
        if not isinstance(note, dict) or (wav.is_file() and not fresh(wav)):
            result["missing"].append(key)
        elif not note.get("needs_review"):
            if wav.is_file():
                pending["passed"][key] = digest(wav)
            else:
                result["missing"].append(key)
        elif not second_round_done(key):
            result["early"].append(key)
        elif wav.is_file():
            result["failed"][key] = digest(wav)
        else:
            result["cut"].append(key)  # upstream's "no candidate" note: every take was cut short
    pending.update(result, stage="dj")
    pending.pop("todo", None)
    film.save()
    film.restore_notes()  # after the results are saved: rewriting asr_picks.json changes its time
    return result


def require_recordings(film: Film, rebuild: bool) -> None:
    """dj_align.py aligns every line in battle.json, so every one needs a recording (or, for --rebuild, its original)."""
    absent = [k for k in film.lines() if not film.wav(k).is_file() and not (rebuild and film.kept(k).is_file())]
    if absent:
        raise Stop(f"{'、'.join(absent)} 還沒有口白檔，dj_align.py 要每一句都有："
                   + ("先跑 dj 把每一句念好（候選全被判句尾截斷的句子要先改 dj.tts），再跑 --rebuild" if rebuild else
                      f"先把它們從 battle.json 的 dj.lines 暫時拿掉，用同一個指令做完這一輪，再加回來重念；{GIVE_UP}"))


def redo(film: Film, keys: list[str], given: dict[str, list[str]], same_voice: bool = False) -> None:
    extra = [key for key in given if key not in keys]
    if extra:
        raise Stop(f"--pause 只能給這次重念的句子（{'、'.join(extra)} 不在裡面）；只想改別句的停頓，就在 Voice 環境直接跑 dj_pause.py，"
                   "再跑一次 dj_align.py")
    pending = film.pending()
    if pending and (pending.get("mode") != "redo" or pending.get("keys") != sorted(keys)):
        raise Stop(unfinished(pending))
    # an unfinished run is checked by its own progress, not by how a film left by the old note looks
    check_ready(film, keys, rebuild=False, detect_old=pending is None)
    ref = film.dir / "out" / "voice" / "ref_K.wav"
    if pending and "ref" in pending and digest(ref) != pending.get("ref"):
        raise Stop("參考音 out/voice/ref_K.wav 在這一輪開始之後換過了（換了 DJ 聲音）：這一輪念好的舊聲音不能和新聲音混用。"
                   "用 --abandon 放棄這一輪（舊聲音的檔不會放回），再照 rap-battle 說明的換聲音順序整片重念")
    if not pending:
        now = digest(ref)
        known = {k: film.voice_of(k) for k in film.lines() if k not in keys and film.wav(k).is_file()}
        other = [k for k, voice in known.items() if voice is not None and voice != now]
        if other:
            raise Stop(f"{'、'.join(other)} 是用另一個參考音念的（這個工具念的時候記下的參考音，和現在的 out/voice/ref_K.wav 不同）："
                       "參考音換過，只重念部分句子會一句換一個聲音。要換聲音就照 rap-battle 說明整片重念（清掉 dj_*），不換就把原本的 ref_K.wav 放回去")
        # lines this tool never recorded: upstream designs the reference first and records the lines after it, so a
        # reference newer than lines that stay as they are was redesigned without them (the slack covers a whole out/
        # unpacked by colab film at once, which also hides a reference redesigned on the cloud machine)
        stale = [k for k, voice in known.items() if voice is None and not same_voice
                 and film.wav(k).stat().st_mtime < ref.stat().st_mtime - 120]
        if stale:
            raise Stop(f"out/voice/ref_K.wav 比 {'、'.join(stale)} 的口白新（兩分鐘以上）：參考音多半重新設計過，這幾句還是舊聲音，只重念部分句子會一句換一個聲音。"
                       "要換聲音就照 rap-battle 說明整片重念（清掉 dj_*）；不換就把原本的 ref_K.wav 放回去。"
                       "已經放回原本那一個（例如用複製的方式放回，檔案時間才變新），確定是同一個聲音，就在同一個指令加 --same-voice")
    if pending:
        plan = {k: list(v) for k, v in pending["plan"].items()}
        plan.update(given)
        stage = pending.get("stage", "start")
        say(f"接著做上一次沒做完的：{'、'.join(keys)}")
        if stage == "recording" and film.dry:
            say("上一次停在重念：真的跑時會先讀聽寫結果，再決定哪些要重念")
        elif stage == "recording":  # stopped while recording or right after: finish the bookkeeping first
            result = settle(film)
            stage = "dj"
            if result["failed"] or result["cut"]:
                stop = failure(result, [k for k in keys if k in pending["passed"]], None)
                if film.allow_review:  # these results were never reported, so nobody heard these takes yet
                    stop = Stop("這次的 --allow-review 不算：上一次在報告聽寫結果之前就停了，下面這幾句剛念好的那一版還沒有人聽過。"
                                "先聽過，確定只是聽寫聽錯，再加 --allow-review 跑同一個指令。" + str(stop))
                raise stop
        passed = {k for k, h in pending.get("passed", {}).items() if h and h == digest(film.wav(k))}
        failed = pending.get("failed") if isinstance(pending.get("failed"), dict) else {}
        approved = list(pending.get("approved") or [])
    else:
        if film.allow_review:
            raise Stop("--allow-review 只用在 dj_redo 上一次停在「重念沒有過」、人已經聽過剛念好的那幾句之後（同一個指令再跑一次時加上）。"
                       "第一次跑不要加：新念的句子還沒有人聽過")
        plan, stage, passed, failed, approved = resolve_pauses(film, keys, given), "start", set(), {}, []
    todo = [k for k in keys if k not in passed]
    if stage in ("start", "dj"):
        others = [k for k in film.lines() if k not in keys and not film.wav(k).is_file()]
        if others:
            raise Stop(f"battle.json 裡 {'、'.join(others)} 還沒有口白檔：make_battle.py dj 會順便念它們，這個工具卻不會檢查它們有沒有過聽寫。"
                       + ("把它們也加進這次要重念的句子" if not pending else
                          f"先把它們從 battle.json 的 dj.lines 暫時拿掉，用同一個指令做完這一輪，再加回來和要重念的句子一起跑；{GIVE_UP}"))
    say("重念：" + ("、".join(todo) if stage in ("start", "dj") and not film.allow_review and todo else "（沒有）")
        + ("；已經通過、留著：" + "、".join(sorted(passed)) if passed else "")
        + "；停頓：" + "；".join(f"{k} {' '.join(plan[k]) or '不插'}" for k in keys))
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    if pending:
        film.restore_notes()  # a run stopped after upstream rewrote asr_picks.json gets the other lines' notes back
    if pending and given:
        pending["plan"] = plan
        film.save()
    if stage in ("start", "dj"):
        if film.allow_review:
            unheard = [k for k in todo if not failed.get(k) or failed.get(k) != digest(film.wav(k))]
            if unheard:
                raise Stop(f"{'、'.join(unheard)} 不是上一次停在聽寫沒過的那一版（沒有念出來、念到一半停了，或之後換過檔）："
                           "--allow-review 只能留下人聽過的那一版。先不加 --allow-review 再跑同一個指令")
            approved = sorted(todo)
            say("照 --allow-review 留下人聽過的這幾句，不重念：" + ("、".join(approved) or "（沒有）"))
        else:
            current = film.notes_now()  # before a new run begins: a broken file stops it with nothing changed
            if not pending:
                files = [p for key in keys for p in (film.wav(key), film.kept(key), *film.candidates(key))]
                pending = film.begin("redo", keys, plan, files + [film.align, film.orig, film.picks])
            film.note_backup()
            skip = {f"dj_{k}" for k in todo}
            notes = {name: {"note": note, "wav": digest(film.voice / f"{name}.wav")}
                     for name, note in current.items() if name not in skip and (film.voice / f"{name}.wav").is_file()}
            for path in (film.picks, film.align, film.orig):
                film.keep_copy(path)
            if skip & current.keys():
                # only results written after this point count: upstream writes each take first and asr_picks.json last,
                # and a run that stops while moving files must not find these lines' old results either
                write_object(film.picks, {name: note for name, note in current.items() if name not in skip})
            pending.update(stage="recording", todo=todo, plan=plan, notes=notes)
            film.save()  # before anything moves or upstream rewrites asr_picks.json
            for key in todo:
                for path in [film.wav(key), film.kept(key), *film.candidates(key)]:
                    film.set_aside(path)
            say(f"舊檔移到 {film.backup}")
            code = film.run("make_battle.py", "dj", what="重念 DJ 口白")
            result = settle(film)
            if code != 0 or any(result.values()):
                raise failure(result, [k for k in keys if k in film.pending()["passed"]], code)
            approved = []
        film.pending().update(stage="aligned", approved=approved)
        film.save()
    made = film.pending().get("kept") or {}
    for key in keys:
        if made.get(key) and made.get(key) == digest(film.kept(key)):
            # an earlier attempt of this run already wrote the untouched take: cut from it again, whatever an
            # interrupted cut left in dj_<key>.wav, or drop it when the line no longer gets a pause
            film.note_backup()
            copy_whole(film.kept(key), film.wav(key))
            if not plan[key]:
                film.set_aside(film.kept(key))
    require_recordings(film, rebuild=False)
    film.realign()
    film.sync_untouched()
    film.pause_all({k: plan[k] for k in keys})
    backups = list(film.pending().get("backups") or [])
    film.note_voices()
    film.remember({k: plan[k] for k in keys}, approved)
    say("做完了：" + "、".join(keys) + " 的口白、對齊" + ("與停頓" if any(plan[k] for k in keys) else "") + "都好了"
        + (f"。這一輪開始前的舊檔在 {backups[0]}" if backups else "") + "。" + next_steps(film))


def rebuild(film: Film, given: dict[str, list[str]]) -> None:
    pending = film.pending()
    if pending and pending.get("mode") != "rebuild":
        raise Stop(unfinished(pending) + "，之後再跑 --rebuild")
    check_ready(film, [], rebuild=True)
    lines = film.lines()
    unknown = [key for key in given if key not in lines]
    if unknown:
        raise Stop(f"battle.json 的 dj.lines 裡沒有 {'、'.join(unknown)}")
    if pending:
        plan = {**{k: list(v) for k, v in pending["plan"].items()}, **given}
        approved = list(pending.get("approved") or [])
    else:
        paused = film.paused_lines()
        missing = [key for key in paused if key not in given and film.remembered(key) is None]
        if missing:
            raise Stop(f"{'、'.join(missing)} 有停頓，但不是這個工具上次留下的樣子：--rebuild 要知道每一句現在的設定，用 --pause 給"
                       f"（例如 --pause \"{missing[0]} 字=秒\"）")
        # lines with no pause original now (a new voice cleared them) are paused again from the settings
        saved = {k: film.saved(k) for k in lines if k not in paused and film.saved(k) is not None}
        plan = {**saved, **{k: film.remembered(k) or [] for k in paused}, **given}
        # a take a person approved stays approved once its pauses are cut again
        approved = sorted(k for k, h in film.ledger["approved"].items() if h and h == digest(film.wav(k)))
    require_recordings(film, rebuild=True)
    say("重建：" + ("；".join(f"{k} {' '.join(v) or '不插'}" for k, v in sorted(plan.items())) or "沒有要插的停頓")
        + "。只有這裡列出的停頓會插回去，沒有紀錄、這次也沒給的不會自己回來")
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    if not pending:
        keys = sorted(set(plan) | set(film.paused_lines()))
        # a rebuild that stops halfway keeps every setting, the approvals included
        pending = film.begin("rebuild", keys, plan, [p for k in keys for p in (film.wav(k), film.kept(k))] + [film.align, film.orig],
                             approved)
    elif given:
        pending["plan"] = plan
        film.save()
    film.note_backup()
    for key in sorted(plan):
        if not film.kept(key).is_file():
            film.keep_copy(film.wav(key))  # paused for the first time here: dj_pause.py will overwrite it
    for key in film.paused_lines():  # back to the untouched take; copied first, so a failure leaves the line as it was
        film.keep_copy(film.kept(key))
        film.set_aside(film.wav(key))
        try:
            shutil.move(str(film.kept(key)), str(film.wav(key)))
        except OSError as exc:
            raise Stop(f"dj_{key}_orig.wav 換不回 dj_{key}.wav（{exc}）：關掉開著它的程式，再跑同一個指令") from exc
    film.keep_copy(film.align)
    film.set_aside(film.orig)
    if film.backup.exists():
        say(f"舊檔移到 {film.backup}")
    film.realign()
    film.pause_all(plan)
    backups = list(film.pending().get("backups") or [])
    film.remember(plan, [k for k in approved if k in plan])
    say("做完了：照上面列的設定重插停頓" + (f"。這一輪開始前的舊檔在 {backups[0]}" if backups else "") + "。" + next_steps(film))


def put_settings_back(film: Film, pending: dict) -> None:
    """The run's settings as they were before it, and no settings file left behind when there was none."""
    settings = pending.get("settings") if isinstance(pending.get("settings"), dict) else {}
    for part in ("pauses", "approved"):
        for key, value in (settings.get(part) or {}).items():
            if value is None:
                film.ledger[part].pop(key, None)
            else:
                film.ledger[part][key] = value
    film.ledger.pop("pending", None)
    if pending.get("had_settings") is False and not any(film.ledger[part] for part in ("pauses", "approved", "voices")) \
            and set(film.ledger) <= {"pauses", "approved", "voices"}:
        film.set_aside(film.voice / LEDGER)
    else:
        film.save()


def old_voice_files(film: Film, pending: dict, before: dict) -> tuple[list[Path], list[Path]]:
    """This run's takes, untouched takes and candidates, split in two: the ones recorded with the reference voice it
    began with, told by their digests (the ones it noted: passed, failed, untouched and cut takes, candidates; and the
    ones it found before it began), and the ones it cannot tell. File times are not used: copying a folder that keeps
    them (Finder, Explorer, cp -p, rsync -a), changing permissions or unpacking rewrites them, and a take of the new voice
    would pass for an old one. What it cannot tell is a take recorded with the new voice, or a file written while this
    tool was stopped before it could note it (upstream recording, or dj_pause.py cutting)."""
    made = pending.get("made") if isinstance(pending.get("made"), dict) else {}
    found, unknown = [], []
    for key in pending.get("keys") or []:
        own = {(pending.get(part) or {}).get(key) for part in ("passed", "failed", "kept", "paused")} - {None}
        for path in (film.wav(key), film.kept(key), *film.candidates(key)):
            if not path.is_file():
                continue
            now, rel = digest(path), film.rel(path)
            (found if now in own or now in (before.get(rel), made.get(rel)) else unknown).append(path)
    return found, unknown


def abandon(film: Film) -> None:
    pending = film.pending()
    if not pending:
        raise Stop("沒有還沒做完的 dj_redo，不用放棄")
    before = pending.get("before") if isinstance(pending.get("before"), dict) else {}
    backups = [Path(b) for b in pending.get("backups") or []]
    leftovers = [p for p in sorted(film.voice.glob("*.tmp")) if film.rel(p) not in before]  # left by an interrupted write
    if "ref" in pending and digest(film.dir / "out" / "voice" / "ref_K.wav") != pending.get("ref"):
        # the DJ voice changed after this run began: its old-voice files must not come back over the new voice, and
        # what it recorded with the old voice goes too (it would pass for a line already recorded)
        old, unknown = old_voice_files(film, pending, before)
        say(f"放棄上一次 dj_redo（{describe(pending)}）：參考音 out/voice/ref_K.wav 在這一輪之後換過了（換了 DJ 聲音），舊聲音的檔不放回；"
            f"這一輪用舊聲音念出來的口白與候選，認得出來的（{len(old)} 個）移開，停頓設定放回開始前的樣子")
        if unknown:
            say(f"這幾句有 {len(unknown)} 個檔認不出是哪個聲音念的，留在原處沒動：{'、'.join(film.rel(p) for p in unknown)}。"
                "換聲音之後已經用新聲音念過這幾句，它們就是新聲音，留著；沒有念過、或不確定（例如上一輪重念或插停頓到一半時這個工具被關掉），"
                "就照 rap-battle 說明換聲音的順序，清掉 out/voice/ming 的 dj_*（連同 cand/、cand_trunc/ 裡的 dj_*，上游會沿用留著的候選）再整片重念")
        if film.dry:
            say("試跑，沒有動任何檔。")
            return
        for path in old + leftovers:
            film.set_aside(path)
        put_settings_back(film, pending)
        say("放棄完成" + (f"；這一輪開始前的舊檔留在 {backups[0]}" if backups else "")
            + (f"；這一輪用舊聲音念出來的檔移到 {film.backup}" if old else ""))
        return
    back, lost = [], []
    for rel, was in sorted(before.items()):
        path = film.dir / rel
        if digest(path) == was:
            continue
        source = next((b / rel for b in backups if was and digest(b / rel) == was), None)
        if was and source is None:
            lost.append(rel)
        back.append((path, source))
    if lost:
        raise Stop(f"找不到這幾個檔在這一輪開始前的版本：{'、'.join(lost)}（備份資料夾被移走或改過）。沒有動任何檔；"
                   f"還是可以用原本的指令（{describe(pending)}）把這一輪做完")
    made = [c for key in (pending.get("keys") or []) for c in film.candidates(key) if film.rel(c) not in before] + leftovers
    restored = sum(1 for _, source in back if source is not None)
    say(f"放棄上一次 dj_redo（{describe(pending)}）：放回 {restored} 個檔、移開 {len(back) - restored + len(made)} 個這一輪做出來的檔，"
        "停頓設定也放回開始前的樣子")
    if film.dry:
        say("試跑，沒有動任何檔。")
        return
    for path, source in back:
        film.set_aside(path)  # what the run left goes to this backup
        if source is not None:
            copy_whole(source, path)
    for path in made:
        film.set_aside(path)
    put_settings_back(film, pending)
    say("放棄完成，檔案回到這一輪開始前的樣子" + (f"；這一輪做出來的檔移到 {film.backup}" if film.backup.exists() else ""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dj_redo.py", description="重念饒舌對決的 DJ 口白，並依序重新對齊、重插停頓。")
    parser.add_argument("film")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--pause", action="append", default=[])
    parser.add_argument("--python", type=Path, default=None)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--abandon", action="store_true")
    parser.add_argument("--allow-review", action="store_true")
    parser.add_argument("--same-voice", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        folder = Path(args.film).expanduser()
        if not folder.is_dir():
            raise Stop(f"找不到片資料夾 {folder}：相對路徑以目前目錄為準（在副本根目錄就是 pipeline/<片名>），也可以給絕對路徑")
        keys = list(dict.fromkeys(k[3:] if k.startswith("dj_") else k for k in args.keys))
        given = dict(parse_pause(spec) for spec in args.pause)
        if sum((args.rebuild, args.abandon, bool(keys))) != 1:
            raise Stop("要嘛列出要重念的句子，要嘛只跑 --rebuild 或 --abandon（不能一起）")
        if (args.rebuild or args.abandon) and (args.allow_review or args.same_voice):
            raise Stop(f"{'--allow-review' if args.allow_review else '--same-voice'} 只用在重念句子時，--rebuild 不念任何句子，--abandon 也不念")
        if args.abandon and given:
            raise Stop("--abandon 不接 --pause：它只把上一輪改過的檔和設定放回去")
        film = Film(folder, (args.python or default_python()).expanduser(), args.allow_review, args.dry_run)
        if args.abandon:
            abandon(film)
        elif args.rebuild:
            rebuild(film, given)
        else:
            redo(film, keys, given, args.same_voice)
    except Stop as why:
        print(f"STOP：{why}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_RAP_BATTLE_SCRIPTS_DJ_REDO_PY_C478706934
chmod +x "{{SYNC_ROOT}}/skills/rap-battle/scripts/dj_redo.py"

# rap-battle/tests/test_dj_redo.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/rap-battle/tests/test_dj_redo.py")"
cat > "{{SYNC_ROOT}}/skills/rap-battle/tests/test_dj_redo.py" <<'AGENT_LAZYPACK_RAP_BATTLE_TESTS_TEST_DJ_REDO_PY_1A44A4B1CD'
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import dj_redo as tool

# Stand-ins for the upstream battle template's scripts. A "recording" is a JSON file holding the true time of every word,
# so a test can tell whether an alignment matches the sound and whether a pause was cut at the end of a word.
# Like upstream: make_battle.py dj records only lines without a dj_<key>.wav, reuses candidates already on disk, does nothing
# when every line has one, and rewrites asr_picks.json with only the lines it recorded (asr_pick.py writes a new file);
# dj_pause.py copies the original and dj_align_orig.json once, cuts from them, and fails when a word is not in the line.
# make_battle.py also notes the ALLOW_REVIEW it was given, so a test can see that none leaks in.
FAKE_MAKE_BATTLE = r'''
import json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = HERE / "out" / "voice" / "ming"
M.mkdir(parents=True, exist_ok=True)
assert sys.argv[1:] == ["dj"], sys.argv
with open(HERE / "allow_review_seen.txt", "a") as seen:
    seen.write(repr(os.environ.get("ALLOW_REVIEW")) + "\n")
if os.environ.get("FAKE_CRASH"):
    sys.exit("crashed before recording")
lines = json.loads((HERE / "battle.json").read_text(encoding="utf-8"))["dj"]["lines"]
todo = [key for key in lines if not (M / f"dj_{key}.wav").exists()]
if not todo:
    sys.exit(0)
counter = HERE / "takes.json"
takes = json.loads(counter.read_text()) if counter.exists() else {}
picks, fail, bad = {}, set(os.environ.get("FAKE_FAIL", "").split()), []
words = lambda key, take: [[f"{key}{i}", round(0.6 * i + 0.01 * take, 2), round(0.6 * i + 0.3 + 0.03 * take, 2)] for i in range(3)]
cut = set(os.environ.get("FAKE_ALL_CUT", "").split())
for key in todo:
    w = M / f"dj_{key}.wav"
    if key in cut:  # every candidate cut short, in both rounds: no take, and asr_pick's "no candidate" note
        (M / "cand_trunc").mkdir(exist_ok=True)
        for seed in (1, 101, 102, 103, 104):
            (M / "cand_trunc" / f"dj_{key}_s{seed}.wav").write_text("cut short", encoding="utf-8")
        picks[f"dj_{key}"] = {"pick": None, "n": 0, "needs_review": True}
        bad.append(key)
        continue
    old = [int(m.group(1)) for p in (M / "cand").glob(f"dj_{key}_s*.wav") for m in [re.fullmatch(rf"dj_{key}_s(\d+)", p.stem)] if m]
    if old:
        take = max(old)  # an existing candidate is picked again instead of recording a new take
    else:
        takes[key] = take = takes.get(key, 0) + 1
        (M / "cand").mkdir(exist_ok=True)
        (M / "cand" / f"dj_{key}_s{take}.wav").write_text("candidate", encoding="utf-8")
    w.write_text(json.dumps({"take": take, "words": words(key, take)}), encoding="utf-8")
    picks[f"dj_{key}"] = {"needs_review": key in fail}
    if key in fail:
        bad.append(key)
        if not os.environ.get("FAKE_NO_ROUND2"):  # upstream re-draws a failed line with seeds 101-104 before giving up
            (M / "cand_trunc").mkdir(exist_ok=True)
            for seed in ((101,) if os.environ.get("FAKE_ROUND2_PARTIAL") else (101, 102, 103, 104)):
                (M / "cand_trunc" / f"dj_{key}_s{seed}.wav").write_text("extra take", encoding="utf-8")
counter.write_text(json.dumps(takes))
if os.environ.get("FAKE_ASR_CRASH"):
    sys.exit("CUDA out of memory")  # like asr_pick.py: every take is written before asr_picks.json
if os.environ.get("FAKE_HALF_PICKS"):
    (M / "asr_picks.json").write_text(json.dumps(picks)[:7])
    sys.exit("killed while writing asr_picks.json")
(M / "asr_picks.json").write_text(json.dumps(picks))
half = os.environ.get("FAKE_HALF_AFTER_PICKS")
if half:  # the second pick round rewrites a take that passed, and stops before writing asr_picks.json again
    take = M / f"dj_{half}.wav"
    take.write_text("half a file", encoding="utf-8")
    later = (M / "asr_picks.json").stat().st_mtime + 1
    os.utime(take, (later, later))
    sys.exit("CUDA out of memory")
if bad and os.environ.get("ALLOW_REVIEW") != "1":
    sys.exit("ASR did not pass: " + " ".join(bad))
if os.environ.get("FAKE_EXIT_LATE"):
    sys.exit("could not free the GPU")  # after every line passed
'''
FAKE_DJ_ALIGN = r'''
import json
from pathlib import Path
film = Path(__file__).resolve().parent
voice = film / "out" / "voice" / "ming"
config = json.loads(Path(film, "battle.json").read_text("utf-8"))
words = {name: json.loads(Path(voice, f"dj_{name}.wav").read_text("utf-8"))["words"] for name in config["dj"]["lines"]}
Path(voice, "dj_align.json").write_text(json.dumps(words, ensure_ascii=False), "utf-8")
'''
FAKE_DJ_PAUSE = r'''
import json, os, shutil, sys
from pathlib import Path
film = Path(__file__).resolve().parent
voice = film / "out" / "voice" / "ming"
line, gaps = sys.argv[1], {}
for spec in sys.argv[2:]:
    word, _, seconds = spec.partition("=")
    gaps[word] = float(seconds)
take, untouched = voice / ("dj_" + line + ".wav"), voice / ("dj_" + line + "_orig.wav")
cut_from, written = voice / "dj_align_orig.json", voice / "dj_align.json"
for wanted, source in ((untouched, take), (cut_from, written)):  # copied once, the first time, like upstream
    if not wanted.exists():
        shutil.copy(source, wanted)
        with open(film / "dj_pause_copied.txt", "a") as note:
            note.write(wanted.name + "\n")
if os.environ.get("FAKE_PAUSE_CRASH"):
    take.write_text("half a file", encoding="utf-8")  # interrupted while writing the cut take
    sys.exit("interrupted")
table = json.loads(cut_from.read_text("utf-8"))
unknown = [word for word in gaps if word not in [entry[0] for entry in table[line]]]
if unknown:
    sys.exit(f"ValueError: substring not found: {unknown}")
cuts = sorted((entry[2], gaps[entry[0]]) for entry in table[line] if entry[0] in gaps)  # times from dj_align_orig.json
heard = json.loads(untouched.read_text("utf-8"))["words"]                                 # sound from the untouched take
clean = all(any(abs(at - real[2]) <= 0.02 for real in heard) for at, _ in cuts)
moved = lambda start: sum(seconds for at, seconds in cuts if start >= at - .02)
shifted = lambda rows: [[word, round(start + moved(start), 2), round(end + moved(start), 2)] for word, start, end in rows]
take.write_text(json.dumps({"words": shifted(heard), "cuts_ok": clean}), "utf-8")
table[line] = shifted(table[line])
written.write_text(json.dumps(table, ensure_ascii=False), "utf-8")
'''

class DjRedoTests(unittest.TestCase):
    LINES = {"open": "開場", "verdict": "定論", "end": "收尾"}

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.film = Path(temporary.name) / "pipeline" / "b"
        self.film.mkdir(parents=True)
        self.voice = self.film / "out" / "voice" / "ming"
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        for name, body in (("make_battle.py", FAKE_MAKE_BATTLE), ("dj_align.py", FAKE_DJ_ALIGN), ("dj_pause.py", FAKE_DJ_PAUSE)):
            (self.film / name).write_text(body, encoding="utf-8")
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for key in ("DJ_TTS", "ALLOW_REVIEW", "FAKE_FAIL"):
            os.environ.pop(key, None)
        self.script("make_battle.py", "dj")  # the film as upstream leaves it: every line recorded and aligned
        self.script("dj_align.py")
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"designed reference voice")

    def script(self, *args):
        subprocess.run([sys.executable, *args], cwd=str(self.film), check=True, capture_output=True)

    def tool(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), *args, "--python", sys.executable])
        return code, out.getvalue()

    def read(self, name):
        return json.loads((self.voice / name).read_text(encoding="utf-8"))

    def take(self, key):
        return self.read(f"dj_{key}.wav").get("take")

    def seen(self):
        return (self.film / "allow_review_seen.txt").read_text(encoding="utf-8").splitlines()

    def snapshot(self):
        return {p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("*") if p.is_file()}

    def voice_files(self):
        return {name: body for name, body in self.snapshot().items() if name != tool.LEDGER}

    def backups(self):
        folder = self.film.parent / ".dj_redo_backup" / self.film.name
        return sorted(folder.iterdir()) if folder.is_dir() else []

    def assert_consistent(self):
        """dj_align.json matches every recording, dj_align_orig.json holds every line's untouched times, every pause was cut at a word's end."""
        align = self.read("dj_align.json")
        orig = self.read("dj_align_orig.json") if (self.voice / "dj_align_orig.json").exists() else None
        for key in self.LINES:
            sound = self.read(f"dj_{key}.wav")
            self.assertEqual(align[key], sound["words"], key)
            self.assertTrue(sound.get("cuts_ok", True), f"{key}: pause cut inside a word")
            if orig is not None:
                kept = self.voice / f"dj_{key}_orig.wav"
                untouched = self.read(kept.name)["words"] if kept.exists() else sound["words"]
                self.assertEqual(orig[key], untouched, key)

    def test_re_record_a_line_in_a_film_without_pauses(self):
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 1))
        self.assert_consistent()
        self.assertEqual(self.read(tool.LEDGER)["pauses"]["open"]["args"], [])
        self.assertNotIn("pending", self.read(tool.LEDGER))
        self.assertTrue(list(self.backups()[0].rglob("dj_open.wav")))
        self.assertFalse((self.film / ".dj_redo_backup").exists())  # not inside the film folder, which colab film uploads

    def test_re_record_another_line_keeps_a_paused_line_right(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.script("dj_pause.py", "verdict", "verdict1=0.5")  # later, the paused line gets another pause by hand
        self.assert_consistent()

    def test_re_record_a_paused_line_with_its_pause(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_verdict_orig.wav")["take"], 2)
        self.assert_consistent()
        code, out = self.tool("verdict")  # the next re-record remembers the setting
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_verdict_orig.wav")["take"], 3)
        self.assert_consistent()

    def test_two_paused_lines(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        self.script("dj_align.py")
        code, out = self.tool("verdict", "--pause", "verdict verdict1=0.5")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        code, out = self.tool("open", "end", "--pause", "end end1=0.3", "--pause", "open open0=0.2")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_line_re_recorded_the_upstream_way_is_kept_right(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        (self.voice / "dj_open.wav").unlink()  # open re-recorded by hand: its times in dj_align_orig.json are now old
        for path in self.voice.glob("cand/dj_open_*"):
            path.unlink()
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_pause_changed_by_hand_is_not_overwritten(self):
        self.assertEqual(self.tool("open")[0], 0)  # remembered: no pause
        self.script("dj_pause.py", "open", "open1=0.3")  # then paused by hand
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不是這個工具上次留下的樣子", out)
        self.assertTrue((self.voice / "dj_open_orig.wav").exists())
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.script("dj_pause.py", "open", "open2=0.6")  # the pause moved by hand
        self.assertEqual(self.tool("open")[0], 2)

    def test_unknown_pause_setting_stops_before_touching_anything(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        before = sorted(p.name for p in self.voice.iterdir())
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("用 --pause 給", out)
        self.assertEqual(sorted(p.name for p in self.voice.iterdir()), before)
        self.assertEqual(self.backups(), [])

    def test_a_failed_take_is_recorded_again_or_kept_when_a_person_approves(self):
        os.environ["FAKE_FAIL"] = "open"
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("不要照它手動刪 cand", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "dj")
        runs = len(self.seen())
        code, out = self.tool("open", "--allow-review")  # a person listened to take 2: keep it, record nothing
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.seen()), runs)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assertIn("--env ALLOW_REVIEW=1", out)
        self.assertEqual(self.read(tool.LEDGER)["approved"]["open"], tool.digest(self.voice / "dj_open.wav"))
        self.assert_consistent()
        self.assertEqual(self.tool("--rebuild")[0], 0)  # cutting its pause again keeps the approval
        self.assertEqual(self.read(tool.LEDGER)["approved"]["open"], tool.digest(self.voice / "dj_open.wav"))
        code, out = self.tool("open")  # fails again (take 3) ...
        self.assertEqual(code, 2)
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open")  # ... dj.tts fixed: take 3 is cleared and recorded again
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 4)
        self.assertNotIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()
        self.assertEqual(len(self.backups()), 4)

    def test_allow_review_from_the_shell_does_not_slip_through(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["ALLOW_REVIEW"] = "1"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.seen()[-1], "None")  # make_battle.py never saw it

    def test_only_the_lines_that_failed_are_recorded_again(self):
        os.environ["FAKE_FAIL"] = "verdict"
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("open 已經通過，留著", out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 2))
        self.assertEqual(sorted(self.read(tool.LEDGER)["pending"]["passed"]), ["open"])
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 3))  # open's take that passed was kept
        self.assert_consistent()

    def test_allow_review_keeps_only_a_take_a_person_heard(self):
        before = self.snapshot()
        code, out = self.tool("open", "--allow-review")  # first run: nobody heard the new take yet
        self.assertEqual(code, 2)
        self.assertIn("第一次跑不要加", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.backups(), [])
        os.environ["FAKE_CRASH"] = "1"
        self.assertEqual(self.tool("open")[0], 2)  # moved aside, then stopped before recording
        del os.environ["FAKE_CRASH"]
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)
        self.assertFalse((self.voice / "dj_open.wav").exists())
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)  # recorded now, and it failed
        wav = self.voice / "dj_open.wav"
        data = json.loads(wav.read_text(encoding="utf-8"))
        wav.write_text(json.dumps({**data, "take": 99}), encoding="utf-8")  # swapped by hand after the stop
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)

    def test_a_recorded_pause_is_asked_again_once_the_line_changed(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice; the settings stay
            path.unlink()
        self.script("make_battle.py", "dj")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)
        self.assertEqual(self.read(tool.LEDGER)["pauses"]["verdict"]["args"], ["verdict0=0.4"])
        code, out = self.tool("verdict", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assert_consistent()
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]  # given up the way the STOP message says
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)

    def test_a_pause_given_to_a_run_that_was_given_up_is_asked_again(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")  # paused by hand: the tool has no setting yet
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]  # given up the way the STOP message says; the untouched take is in the backup now
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("上次記下的是「verdict0=0.4」", out)

    def test_a_check_that_stops_halfway_does_not_count_as_passed(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒有聽寫結果", out)
        self.assertNotIn("dj_open", self.read("asr_picks.json"))
        self.assertEqual(self.read(tool.LEDGER)["pending"]["passed"], {})
        del os.environ["FAKE_ASR_CRASH"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)  # the unchecked take 2 was recorded again
        self.assertFalse(self.read("asr_picks.json")["dj_open"]["needs_review"])
        self.assert_consistent()

    def test_a_rebuild_that_cannot_copy_or_restore_an_original_picks_up_again(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        with patch.object(tool.shutil, "copyfile", side_effect=PermissionError("locked")):
            code, out = self.tool("--rebuild")
        self.assertEqual(code, 2)
        self.assertIn("複製不了", out)
        self.assertTrue((self.voice / "dj_verdict.wav").exists())  # nothing moved before the copy failed
        real = shutil.move

        def flaky(src, dst):
            if str(src).endswith("_orig.wav") and ".dj_redo_backup" not in str(dst):
                raise PermissionError("locked")
            return real(src, dst)

        with patch.object(tool.shutil, "move", side_effect=flaky):
            code, out = self.tool("--rebuild")  # the paused take is moved aside, then the original cannot come back
        self.assertEqual(code, 2)
        self.assertIn("換不回", out)
        self.assertFalse((self.voice / "dj_verdict.wav").exists())
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_missing_reference_voice_stops_before_anything_moves(self):
        (self.film / "out" / "voice" / "ref_K.wav").unlink()
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("ref_K.wav 不在", out)
        self.assertEqual(self.snapshot(), before)

    def test_an_approved_take_is_not_recorded_again_after_a_failed_pause(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)  # the check failed
        code, out = self.tool("open", "--allow-review")  # kept, then the pause step fails
        self.assertEqual(code, 2)
        self.assertIn("幫 open 插停頓沒有跑完", out)
        runs = len(self.seen())
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.seen()), runs)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()

    def test_rebuild_replaces_a_stale_untouched_alignment(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        shutil.copyfile(self.voice / "dj_align.json", self.voice / "dj_align_orig.json")  # rebuilt from paused times
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_an_approval_does_not_carry_over_to_a_new_voice(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice
            path.unlink()
        self.script("make_battle.py", "dj")
        self.assertEqual(self.tool("--rebuild")[0], 0)
        self.assertNotIn("open", self.read(tool.LEDGER)["approved"])

    def test_abandon_puts_back_what_a_failed_run_changed(self):
        self.assertIn("不用放棄", self.tool("--abandon")[1])
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open", "verdict", "--pause", "verdict verdict1=0.3")[0], 2)
        self.assertNotEqual(self.voice_files(), before)
        self.assertEqual(self.tool("--abandon", "--dry-run")[0], 0)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)  # recordings, candidates, alignments and ASR notes as they were
        self.assertFalse((self.voice / tool.LEDGER).exists())  # there were no settings before the run
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("open")[0], 0)  # a new run starts clean

    def test_abandon_after_a_rebuild_that_failed_halfway(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        before, settings = self.voice_files(), self.read(tool.LEDGER)
        self.assertEqual(self.tool("--rebuild", "--pause", "verdict nope=0.3")[0], 2)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)
        self.assertEqual(self.read(tool.LEDGER), settings)
        self.assert_consistent()

    def test_abandon_without_its_backups_changes_nothing(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        shutil.rmtree(self.film.parent / ".dj_redo_backup")
        before = self.snapshot()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 2)
        self.assertIn("找不到", out)
        self.assertIn("原本的指令", out)
        self.assertEqual(self.snapshot(), before)
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("open")[0], 0)  # finishing the run still works

    def test_an_interrupted_pause_cuts_from_a_whole_original_again(self):
        os.environ["FAKE_PAUSE_CRASH"] = "1"  # the first pause in this film, interrupted
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertFalse((self.film / "dj_pause_copied.txt").exists())  # the tool wrote both originals itself
        del os.environ["FAKE_PAUSE_CRASH"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertNotIn("--rebuild", out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)
        self.assert_consistent()

    def test_asr_notes_of_other_lines_survive_a_stop_right_after_recording(self):
        with patch.object(tool.Film, "restore_notes", side_effect=tool.Stop("disk full")):
            self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_open"])  # upstream kept only the line it recorded
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])
        self.assertEqual(self.take("open"), 2)

    def test_a_stop_before_the_bookkeeping_still_offers_allow_review(self):
        os.environ["FAKE_FAIL"] = "verdict"
        with patch.object(tool, "settle", side_effect=tool.Stop("killed")):
            self.assertEqual(self.tool("open", "verdict")[0], 2)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        runs = len(self.seen())
        code, out = self.tool("open", "verdict")  # the check's result is read first, nothing recorded again
        self.assertEqual(code, 2)
        self.assertIn("沒過聽寫：verdict", out)
        self.assertIn("--allow-review", out)
        self.assertEqual(len(self.seen()), runs)
        code, out = self.tool("open", "verdict", "--allow-review")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.take("open"), self.take("verdict")), (2, 2))
        self.assert_consistent()

    def test_a_passed_take_swapped_between_runs_is_recorded_again(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("open", "verdict")[0], 2)
        wav = self.voice / "dj_open.wav"
        wav.write_text(json.dumps({**json.loads(wav.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        del os.environ["FAKE_FAIL"]
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)
        self.assert_consistent()

    def test_allow_review_with_a_line_missing_its_recording_stops_cleanly(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.LINES = {**self.LINES, "outro": "退場"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        code, out = self.tool("open", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("outro 還沒有口白檔", out)
        self.assertIn("--abandon", out)

    def test_a_stop_before_the_old_results_are_taken_out_records_again(self):
        with patch.object(tool.Film, "keep_copy", side_effect=tool.Stop("killed")):
            self.assertEqual(self.tool("open")[0], 2)
        self.assertNotEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)  # recorded, not the old take counted as passed

    def test_a_stop_right_after_writing_an_original_picks_up_again(self):
        real = tool.copy_whole

        def stopped(source, target):
            real(source, target)
            if target.name.endswith("_orig.wav"):
                raise tool.Stop("killed")

        with patch.object(tool, "copy_whole", side_effect=stopped):
            self.assertEqual(self.tool("open", "--pause", "open open1=0.3")[0], 2)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_take_rewritten_after_the_asr_notes_is_not_counted_as_passed(self):
        os.environ["FAKE_HALF_AFTER_PICKS"] = "open"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒有念完或沒有聽寫結果：open", out)
        del os.environ["FAKE_HALF_AFTER_PICKS"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 3)
        self.assert_consistent()

    def test_abandon_after_a_rebuild_that_paused_a_new_line_first(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        before, settings = self.voice_files(), self.read(tool.LEDGER)
        self.assertEqual(self.tool("--rebuild", "--pause", "end end1=0.3", "--pause", "verdict nope=0.2")[0], 2)
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())  # end was cut before verdict failed
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)
        self.assertEqual(self.read(tool.LEDGER), settings)

    def test_upstream_stopping_after_every_line_passed_is_not_called_a_failed_take(self):
        os.environ["FAKE_EXIT_LATE"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不用改 dj.tts", out)
        del os.environ["FAKE_EXIT_LATE"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)

    def test_an_original_changed_between_runs_is_not_cut_from(self):
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)  # stops at the pause step
        kept = self.voice / "dj_open_orig.wav"
        kept.write_text(json.dumps({**json.loads(kept.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("不是這一輪留下的原檔", out)

    def test_an_interrupted_copy_leaves_no_half_file(self):
        target = self.film / "copy.wav"

        def half(source, temp):
            Path(temp).write_text("half", encoding="utf-8")
            raise OSError("disk full")

        with patch.object(tool.shutil, "copyfile", side_effect=half):
            with self.assertRaises(tool.Stop):
                tool.copy_whole(self.voice / "dj_open.wav", target)
        self.assertFalse(target.exists())

    def test_a_line_that_lost_its_recording_midway_stops_cleanly(self):
        self.assertEqual(self.tool("open", "--pause", "open nope=0.3")[0], 2)
        (self.voice / "dj_end.wav").unlink()
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 2)
        self.assertIn("end 還沒有口白檔", out)

    def test_a_broken_untouched_alignment_points_to_rebuild(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        (self.voice / "dj_align_orig.json").write_text('{"open": [["open0", 0.0', encoding="utf-8")  # half written by hand
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("--rebuild", out)
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_an_interrupted_settings_write_keeps_the_old_file(self):
        target = self.film / "settings.json"
        tool.write_object(target, {"a": 1})
        with patch.object(tool.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(tool.Stop):
                tool.write_object(target, {"a": 2})
        self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"a": 1})

    def test_abandon_also_clears_files_left_by_an_interrupted_write(self):
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        (self.voice / "dj_align_orig.json.tmp").write_text("{", encoding="utf-8")  # a write stopped before its rename
        self.assertEqual(self.tool("--abandon")[0], 0)
        self.assertEqual(self.voice_files(), before)

    def test_a_voice_python_that_cannot_start_stops_cleanly(self):
        with patch.object(tool.subprocess, "run", side_effect=PermissionError("not executable")):
            code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("沒辦法執行 Voice 環境的 Python", out)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_notes_of_a_line_changed_meanwhile_are_not_put_back(self):
        with patch.object(tool.Film, "restore_notes", side_effect=tool.Stop("disk full")):
            self.assertEqual(self.tool("open")[0], 2)
        wav = self.voice / "dj_verdict.wav"
        wav.write_text(json.dumps({**json.loads(wav.read_text(encoding="utf-8")), "take": 99}), encoding="utf-8")
        self.tool("open")
        notes = self.read("asr_picks.json")
        self.assertIn("dj_end", notes)
        self.assertNotIn("dj_verdict", notes)  # its note was for the take that is gone

    def test_allow_review_is_not_offered_while_a_line_is_missing(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_HALF_AFTER_PICKS"] = "verdict"
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("沒過聽寫：open", out)
        self.assertIn("沒有念完或沒有聽寫結果：verdict", out)
        self.assertNotIn("--allow-review", out)
        self.assertIn("中途出錯", out)  # a line without a result: fix the error above and run again, dj.tts can stay

    def test_after_a_new_voice_the_finish_message_asks_for_rebuild_first(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # a new DJ voice; the settings stay
            path.unlink()
        self.script("make_battle.py", "dj")
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertIn("verdict 記著停頓", out)
        self.assertIn("--rebuild", out)
        self.assertNotIn("接著跑 audio", out)
        self.assertEqual(self.tool("--rebuild")[0], 0)
        self.assert_consistent()
        self.assertIn("接著跑 audio", self.tool("open")[1])  # nothing waiting any more

    def test_abandon_after_the_voice_changed_keeps_the_new_voice(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")  # the DJ voice changed
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:
            path.unlink()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertIn("換過了", out)
        self.assertEqual(sorted(p.name for p in self.voice.glob("dj_*")), [])  # nothing of the old voice came back
        self.assertFalse((self.voice / tool.LEDGER).exists())  # no settings before the run, none after giving it up

    def test_a_renamed_paused_line_does_not_block_rebuild(self):
        self.assertEqual(self.tool("end", "--pause", "end end1=0.3")[0], 0)
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        self.LINES = {k: v for k, v in self.LINES.items() if k != "end"}
        self.LINES["outro"] = "收尾"
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        (self.voice / "dj_end.wav").rename(self.voice / "dj_outro.wav")
        self.script("dj_align.py")
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())  # left alone: dj_align.py skips it
        self.assertIsNone(self.read("dj_align.json").get("end"))
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)

    def test_a_check_that_never_reached_the_second_round_is_not_called_a_failed_take(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_NO_ROUND2"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("上游在補抽做完之前就停了：open", out)
        self.assertIn("不用改 dj.tts", out)
        self.assertNotIn("--allow-review", out)

    def test_a_second_round_stopped_halfway_is_not_called_a_failed_take(self):
        os.environ["FAKE_FAIL"] = "open"
        os.environ["FAKE_ROUND2_PARTIAL"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("上游在補抽做完之前就停了：open", out)
        self.assertNotIn("--allow-review", out)
        code, out = self.tool("open", "--allow-review")  # the second round never finished: not a take to keep
        self.assertEqual(code, 2)
        self.assertIn("不是上一次停在聽寫沒過的那一版", out)

    def test_every_candidate_cut_short_asks_for_new_text(self):
        os.environ["FAKE_ALL_CUT"] = "open"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("候選全被判句尾截斷：open", out)
        self.assertIn("改 battle.json 的 dj.tts", out)
        self.assertNotIn("照原樣跑", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["cut"], ["open"])
        del os.environ["FAKE_ALL_CUT"]
        code, out = self.tool("open")  # dj.tts changed: recorded again
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_a_reference_voice_changed_during_a_run_stops_it(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("換過了", out)
        self.assertIn("--abandon", out)

    def test_a_reference_newer_than_the_other_lines_stops_a_partial_redo(self):
        ref = self.film / "out" / "voice" / "ref_K.wav"
        now = ref.stat().st_mtime
        for key in self.LINES:
            os.utime(self.voice / f"dj_{key}.wav", (now - 3600, now - 3600))  # recorded an hour before the reference
        before = self.snapshot()
        code, out = self.tool("end")
        self.assertEqual(code, 2)
        self.assertIn("比 open、verdict 的口白新", out)
        self.assertIn("--same-voice", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.tool("--rebuild", "--same-voice")[0], 2)
        code, out = self.tool("end", "--same-voice")  # the same reference, put back by copying
        self.assertEqual(code, 0, out)
        code, out = self.tool("open", "verdict", "end")  # every line again: one voice
        self.assertEqual(code, 0, out)

    def test_the_finish_message_names_lines_nobody_passed(self):
        (self.voice / "dj_verdict.wav").unlink()
        for path in self.voice.glob("cand/dj_verdict_*"):
            path.unlink()
        env = dict(os.environ, FAKE_FAIL="verdict")
        subprocess.run([sys.executable, "make_battle.py", "dj"], cwd=str(self.film), env=env, capture_output=True)
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertIn("verdict 還沒過聽寫", out)
        self.assertNotIn("接著跑 audio", out)

    def test_a_missing_take_alone_does_not_ask_to_change_the_text(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("不用改 dj.tts", out)
        self.assertNotIn("改 battle.json 的 dj.tts 後", out)

    def test_abandon_puts_back_settings_that_existed(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        settings = self.read(tool.LEDGER)
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict1=0.2")[0], 2)
        self.assertEqual(self.tool("--abandon")[0], 0)
        self.assertEqual(self.read(tool.LEDGER), settings)

    def test_rebuild_refuses_a_pause_for_a_line_not_in_battle_json(self):
        code, out = self.tool("--rebuild", "--pause", "nobody x=0.2")
        self.assertEqual(code, 2)
        self.assertIn("dj.lines 裡沒有 nobody", out)

    def test_lines_without_a_recording_have_to_be_listed(self):
        self.LINES = {**self.LINES, "outro": "退場"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("outro 還沒有口白檔", out)
        self.assertEqual(self.snapshot(), before)
        code, out = self.tool("open", "outro")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_asr_notes_of_lines_it_did_not_record_are_kept(self):
        (self.voice / "dj_verdict.wav").unlink()
        for path in self.voice.glob("cand/dj_verdict_*"):
            path.unlink()
        env = dict(os.environ, FAKE_FAIL="verdict")
        subprocess.run([sys.executable, "make_battle.py", "dj"], cwd=str(self.film), env=env, capture_output=True)
        self.script("dj_align.py")  # verdict failed the check upstream and waits for a person
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        picks = self.read("asr_picks.json")
        self.assertTrue(picks["dj_verdict"]["needs_review"])
        self.assertFalse(picks["dj_open"]["needs_review"])

    def test_a_file_that_cannot_be_moved_stops_cleanly(self):
        with patch.object(tool.shutil, "move", side_effect=PermissionError("in use")):
            code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("移不了", out)
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        self.assertNotIn("dj_open", self.read("asr_picks.json"))  # the old take's result no longer counts
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.take("open"), 2)
        self.assert_consistent()

    def test_old_note_times_are_caught_by_the_length_of_the_untouched_take(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        with wave.open(str(self.voice / "dj_verdict_orig.wav"), "wb") as out:  # a real one-second untouched take
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(8000)
            out.writeframes(b"\0\0" * 8000)
        orig = self.read("dj_align_orig.json")
        orig["verdict"] = [["verdict0", 0.0, 0.5], ["verdict1", 0.9, 1.4]]  # rebuilt from paused times, as the old note did
        (self.voice / "dj_align_orig.json").write_text(json.dumps(orig), encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("時間比原檔還長", out)
        self.assertEqual(self.snapshot(), before)
        orig["verdict"][-1][2] = 1.1  # within the slack: the untouched times
        (self.voice / "dj_align_orig.json").write_text(json.dumps(orig), encoding="utf-8")
        tool.check_ready(tool.Film(self.film, Path(sys.executable), False, False), ["open"], rebuild=False)

    def test_a_failed_pause_step_continues_without_recording_again(self):
        code, out = self.tool("open", "--pause", "open nope=0.3")
        self.assertEqual(code, 2)
        self.assertIn("幫 open 插停頓沒有跑完", out)
        self.assertIn("字不在這句裡", out)  # what to change, since upstream only says "substring not found"
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "aligned")
        code, out = self.tool("open", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.read("dj_open_orig.wav")["take"], 2)  # the take that passed, not recorded again
        self.assert_consistent()

    def test_another_run_waits_for_the_unfinished_one(self):
        self.tool("open", "--pause", "open nope=0.3")
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("還沒做完", out)
        self.assertIn("還沒做完", self.tool("--rebuild")[1])

    def test_candidates_of_a_longer_key_are_left_alone(self):
        self.LINES = {**self.LINES, "end_beats": "收拍"}
        (self.film / "battle.json").write_text(json.dumps({"dj": {"lines": self.LINES}}), encoding="utf-8")
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("end")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "cand" / "dj_end_beats_s1.wav").exists())
        self.assertEqual(self.take("end"), 2)

    def test_film_cleared_by_the_old_note_needs_rebuild(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        (self.voice / "dj_align_orig.json").unlink()  # what the old note said to do
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("--rebuild", out)
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4")
        self.assertEqual(code, 2)
        self.assertIn("要知道每一句現在的設定", out)
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4", "--pause", "end end1=0.3", "--pause", "open open1=0.2")
        self.assertEqual(code, 0, out)
        self.assert_consistent()
        self.assertEqual(sorted(self.read(tool.LEDGER)["pauses"]), ["end", "open", "verdict"])

    def test_a_rebuild_that_fails_halfway_keeps_every_setting(self):
        self.script("dj_pause.py", "verdict", "verdict0=0.4")
        self.script("dj_align.py")
        self.script("dj_pause.py", "end", "end1=0.3")
        code, out = self.tool("--rebuild", "--pause", "verdict verdict0=0.4", "--pause", "end nope=0.3")
        self.assertEqual(code, 2)
        code, out = self.tool("--rebuild", "--pause", "end end1=0.3")  # only the broken one given again
        self.assertEqual(code, 0, out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assert_consistent()

    def test_new_voice_gets_the_recorded_pauses_back(self):
        self.script("dj_pause.py", "end", "end1=0.3")  # paused by hand, never recorded by the tool
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        code, out = self.tool("--rebuild", "--dry-run")  # before clearing: which pauses the settings do not know
        self.assertEqual(code, 2)
        self.assertIn("end", out)
        self.assertEqual(self.tool("--rebuild", "--dry-run", "--pause", "end end1=0.3")[0], 0)
        for path in list(self.voice.glob("dj_*")):  # what the note for a new DJ voice clears; the settings stay
            path.unlink()
        self.assertIn("還沒有口白檔", self.tool("--rebuild")[1])
        self.script("make_battle.py", "dj")
        code, out = self.tool("--rebuild", "--pause", "end end1=0.3")
        self.assertEqual(code, 0, out)
        self.assertIn("沒有紀錄、這次也沒給的不會自己回來", out)
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        self.assertTrue((self.voice / "dj_end_orig.wav").exists())
        self.assert_consistent()

    def test_dry_run_and_bad_input_change_nothing(self):
        before = {p.name: p.read_bytes() for p in self.voice.iterdir() if p.is_file()}
        self.assertEqual(self.tool("open", "--dry-run")[0], 0)
        for args, words in ((("nope",), "dj.lines 裡沒有"), (("open", "--pause", "verdict x=0.2"), "只能給這次重念的句子"),
                            (("open", "--pause", "open x=a"), "看不懂"), (("open", "--rebuild"), "不能一起"), ((), "不能一起"),
                            (("--rebuild", "--allow-review"), "--rebuild 不念任何句子"),
                            (("--abandon", "--allow-review"), "--abandon 也不念"), (("open", "--abandon"), "不能一起"),
                            (("--abandon", "--pause", "open x=0.2"), "--abandon 不接 --pause")):
            with self.subTest(args=args):
                code, out = self.tool(*args)
                self.assertEqual(code, 2)
                self.assertIn(words, out)
        os.environ["DJ_TTS"] = "breezyvoice"
        self.assertIn("只處理 Ming", self.tool("open")[1])
        del os.environ["DJ_TTS"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tool.main([str(self.film), "open", "--python", "no-such-python"]), 2)
        self.assertIn("找不到 Voice 環境的 Python", out.getvalue())
        self.assertEqual({p.name: p.read_bytes() for p in self.voice.iterdir() if p.is_file()}, before)
        (self.film / "battle.json").unlink()
        self.assertIn("沒有 battle.json", self.tool("open")[1])

    def test_relative_python_path_is_taken_from_where_it_was_typed(self):
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(Path(sys.executable).parent)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = tool.main([str(self.film), "open", "--python", Path(sys.executable).name])
        self.assertEqual(code, 0, out.getvalue())

    def test_wav_length_reader(self):
        path = self.film / "a.wav"
        with wave.open(str(path), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(8000)
            out.writeframes(b"\0\0" * 12000)
        self.assertAlmostEqual(tool.wav_seconds(path), 1.5, places=3)
        (self.film / "x.wav").write_bytes(b"not a wav")
        self.assertIsNone(tool.wav_seconds(self.film / "x.wav"))

    def test_asr_notes_left_half_written_by_upstream_do_not_block_the_next_run(self):
        os.environ["FAKE_HALF_PICKS"] = "1"
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("只寫了一半", out)
        self.assertIn("沒有念完或沒有聽寫結果：open", out)
        self.assertIn("不用改 dj.tts", out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_verdict"])  # the other lines' notes are back
        del os.environ["FAKE_HALF_PICKS"]
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])
        self.assertFalse(self.read("asr_picks.json")["dj_open"]["needs_review"])
        self.assert_consistent()

    def test_a_broken_asr_notes_file_before_a_run_changes_nothing(self):
        (self.voice / "asr_picks.json").write_text('{"dj_open": {', encoding="utf-8")
        before = self.snapshot()
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("asr_picks.json 壞了", out)
        self.assertIn("移到別處", out)
        self.assertEqual(self.snapshot(), before)
        (self.voice / "asr_picks.json").unlink()
        self.assertEqual(self.tool("open")[0], 0)

    def test_a_line_recorded_with_another_voice_is_caught_by_its_digest(self):
        self.assertEqual(self.tool("open")[0], 0)
        self.assertEqual(sorted(self.read(tool.LEDGER)["voices"]), ["end", "open", "verdict"])
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a voice redesigned on the cloud machine")
        same = ref.stat().st_mtime
        for path in self.voice.rglob("*"):  # a whole out/ unpacked by colab film: every file at the same time
            os.utime(path, (same, same))
        before = self.snapshot()
        code, out = self.tool("verdict")
        self.assertEqual(code, 2)
        self.assertIn("open、end 是用另一個參考音念的", out)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.tool("verdict", "--same-voice")[0], 2)  # only the time check can be skipped

    def test_a_reference_put_back_by_copying_does_not_stop_lines_the_tool_recorded(self):
        self.assertEqual(self.tool("open")[0], 0)
        ref = self.film / "out" / "voice" / "ref_K.wav"
        later = ref.stat().st_mtime + 3600
        os.utime(ref, (later, later))  # the same voice copied back: newer than every take
        code, out = self.tool("verdict")
        self.assertEqual(code, 0, out)

    def test_a_whole_new_voice_recorded_upstream_is_not_called_another_voice(self):
        self.assertEqual(self.tool("open")[0], 0)
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        for path in [*self.voice.glob("dj_*"), *self.voice.glob("cand/dj_*")]:  # the new-voice order: every line again
            path.unlink()
        self.script("make_battle.py", "dj")
        self.script("dj_align.py")
        code, out = self.tool("verdict")
        self.assertEqual(code, 0, out)
        self.assert_consistent()

    def test_abandon_after_the_voice_changed_sets_aside_what_the_old_voice_recorded(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        others = {k: (self.voice / f"dj_{k}.wav").read_bytes() for k in ("open", "end")}
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):  # unpacked at once: the times tell nothing
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertIn("移開", out)
        self.assertEqual(sorted(p.name for p in self.voice.rglob("dj_verdict*")), [])
        self.assertEqual({k: (self.voice / f"dj_{k}.wav").read_bytes() for k in ("open", "end")}, others)
        self.assertIsNone(json.loads((self.voice / tool.LEDGER).read_text(encoding="utf-8")).get("pending")
                          if (self.voice / tool.LEDGER).exists() else None)

    def test_abandon_after_the_voice_changed_keeps_a_take_of_the_new_voice(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        for path in self.voice.rglob("dj_verdict*"):  # the old voice cleared, verdict recorded again with the new one
            path.unlink()
        self.script("make_battle.py", "dj")
        take = (self.voice / "dj_verdict.wav").read_bytes()
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.voice / "dj_verdict.wav").read_bytes(), take)
        self.assertTrue(any(self.voice.glob("cand/dj_verdict_*")))

    def test_abandon_finds_what_was_there_in_the_first_backup(self):
        before = self.voice_files()
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open")[0], 2)  # a second attempt, a second backup folder
        self.assertEqual(len(self.backups()), 2)
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.voice_files(), before)

    def test_a_second_failed_attempt_still_names_the_lines_that_passed(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("open", "verdict")[0], 2)
        code, out = self.tool("open", "verdict")
        self.assertEqual(code, 2)
        self.assertIn("open 已經通過，留著", out)

    def test_a_broken_settings_file_says_what_to_do(self):
        (self.voice / tool.LEDGER).write_text('{"pending": ', encoding="utf-8")
        for args in (("open",), ("--abandon",)):
            code, out = self.tool(*args)
            self.assertEqual(code, 2)
            self.assertIn("移到別處", out)

    def test_abandon_after_the_voice_changed_sets_aside_the_untouched_take_it_wrote(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict nope=0.3")[0], 2)  # recorded, then the pause failed
        self.assertTrue((self.voice / "dj_verdict_orig.wav").exists())
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(p.name for p in self.voice.rglob("dj_verdict*")), [])

    def test_abandon_after_the_voice_changed_lists_takes_it_cannot_tell(self):
        os.environ["FAKE_ASR_CRASH"] = "1"
        self.assertEqual(self.tool("verdict")[0], 2)
        ledger = self.read(tool.LEDGER)
        del ledger["pending"]["made"]  # stopped while upstream was still recording: nothing noted yet
        ledger["pending"]["stage"] = "recording"
        (self.voice / tool.LEDGER).write_text(json.dumps(ledger), encoding="utf-8")
        left = {p.relative_to(self.voice).as_posix() for p in self.voice.rglob("dj_verdict*")}
        self.assertTrue(left)
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a real voice recording, copied in")
        month_ago = ref.stat().st_mtime - 30 * 86400
        os.utime(ref, (month_ago, month_ago))  # the copy kept the recording's own time: times cannot tell old from new
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual({p.relative_to(self.voice).as_posix() for p in self.voice.rglob("dj_verdict*")}, left)  # left as they are
        self.assertIn("認不出", out)
        for name in left:
            self.assertIn(name, out)
        self.assertIn("清掉 out/voice/ming 的 dj_*", out)
        self.assertFalse((self.voice / tool.LEDGER).exists())  # no settings before the run, none after giving it up

    def test_abandon_after_the_voice_changed_sets_aside_a_take_this_run_paused(self):
        code, _ = self.tool("open", "verdict", "--pause", "open open1=0.3", "--pause", "verdict nope=0.3")
        self.assertEqual(code, 2)  # open recorded and paused, verdict's pause failed
        self.assertTrue((self.voice / "dj_open_orig.wav").exists())
        (self.film / "out" / "voice" / "ref_K.wav").write_bytes(b"a new designed voice")
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(p.name for p in self.voice.rglob("dj_open*")) + sorted(p.name for p in self.voice.rglob("dj_verdict*")), [])
        self.assertNotIn("認不出", out)

    def test_abandon_after_the_voice_changed_keeps_new_takes_copied_with_their_times(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        del os.environ["FAKE_FAIL"]
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        for path in self.voice.rglob("dj_verdict*"):  # the old voice cleared, verdict recorded again with the new one
            path.unlink()
        self.script("make_battle.py", "dj")
        new = {p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("dj_verdict*")}
        hour_ago = ref.stat().st_mtime - 3600
        for path in [ref, *self.voice.rglob("*")]:  # the folder copied keeping its times: st_ctime is now, the order is kept
            os.utime(path, (hour_ago + (0 if path == ref else 10), hour_ago + (0 if path == ref else 10)))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertEqual({p.relative_to(self.voice).as_posix(): p.read_bytes() for p in self.voice.rglob("dj_verdict*")}, new)

    def test_a_rebuild_stopped_right_after_it_began_keeps_a_take_a_person_approved(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        begin = tool.Film.begin

        def stopped(film, *args, **kwargs):  # interrupted right after the progress was first saved
            begin(film, *args, **kwargs)
            raise KeyboardInterrupt

        with patch.object(tool.Film, "begin", stopped), self.assertRaises(KeyboardInterrupt):
            self.tool("--rebuild", "--pause", "open open1=0.3")
        code, out = self.tool("--rebuild")
        self.assertEqual(code, 0, out)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])
        self.assert_consistent()

    def test_a_missing_untouched_alignment_midway_stops_before_cutting(self):
        self.assertEqual(self.tool("open", "--pause", "open open1=0.3")[0], 0)
        self.assertEqual(self.tool("verdict", "--pause", "verdict nope=0.3")[0], 2)  # recorded, then the pause failed
        (self.voice / "dj_align_orig.json").unlink()  # cleared by hand while the run was unfinished
        code, out = self.tool("verdict", "--pause", "verdict verdict1=0.3")
        self.assertEqual(code, 2, out)
        self.assertIn("dj_align_orig.json 不見了", out)
        self.assertIn("open", out.split("dj_align_orig.json 不見了", 1)[1])
        self.assertFalse((self.voice / "dj_align_orig.json").exists())  # not rebuilt from paused times

    def test_notes_of_other_lines_survive_a_broken_notes_file_set_aside_between_attempts(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        del os.environ["FAKE_FAIL"]
        (self.voice / "asr_picks.json").write_text('{"dj_', encoding="utf-8")
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("移到別處", out)
        (self.voice / "asr_picks.json").unlink()  # set aside as the message says
        code, out = self.tool("open")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.read("asr_picks.json")), ["dj_end", "dj_open", "dj_verdict"])

    def test_allow_review_cannot_keep_takes_whose_results_were_never_reported(self):
        os.environ["FAKE_FAIL"] = "verdict"
        with patch.object(tool, "settle", side_effect=KeyboardInterrupt):  # stopped right after upstream, before the results
            with self.assertRaises(KeyboardInterrupt):
                self.tool("verdict")
        self.assertEqual(self.read(tool.LEDGER)["pending"]["stage"], "recording")
        code, out = self.tool("verdict", "--allow-review")
        self.assertEqual(code, 2)
        self.assertIn("這次的 --allow-review 不算", out)
        self.assertIn("沒過聽寫：verdict", out)
        self.assertNotIn("verdict", self.read(tool.LEDGER)["approved"])
        code, out = self.tool("verdict", "--allow-review")  # reported now, and a person heard it
        self.assertEqual(code, 0, out)
        self.assertIn("verdict", self.read(tool.LEDGER)["approved"])

    def test_a_paused_line_keeps_its_voice_record_through_a_rebuild(self):
        self.assertEqual(self.tool("verdict", "--pause", "verdict verdict0=0.4")[0], 0)
        self.assertEqual(self.tool("--rebuild", "--pause", "verdict verdict1=0.3")[0], 0)  # cut again: the take is the same
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a voice redesigned on the cloud machine")
        same = ref.stat().st_mtime
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("open")
        self.assertEqual(code, 2)
        self.assertIn("verdict、end 是用另一個參考音念的", out)

    def test_abandon_after_the_voice_changed_sets_aside_an_old_take_put_back_and_leftovers(self):
        os.environ["FAKE_FAIL"] = "verdict"
        self.assertEqual(self.tool("verdict")[0], 2)
        first = self.backups()[0] / "out" / "voice" / "ming" / "dj_verdict.wav"
        shutil.copyfile(first, self.voice / "dj_verdict.wav")  # the take from before the run, put back by hand
        (self.voice / "dj_align.json.tmp").write_text("half", encoding="utf-8")  # left by an interrupted write
        ref = self.film / "out" / "voice" / "ref_K.wav"
        ref.write_bytes(b"a new designed voice")
        same = ref.stat().st_ctime + 60  # every file looks newer than the reference
        for path in self.voice.rglob("*"):
            os.utime(path, (same, same))
        code, out = self.tool("--abandon")
        self.assertEqual(code, 0, out)
        self.assertFalse((self.voice / "dj_verdict.wav").exists())
        self.assertEqual(list(self.voice.glob("*.tmp")), [])

    def test_a_rebuild_stopped_halfway_keeps_a_take_a_person_approved(self):
        os.environ["FAKE_FAIL"] = "open"
        self.assertEqual(self.tool("open")[0], 2)
        self.assertEqual(self.tool("open", "--allow-review")[0], 0)
        del os.environ["FAKE_FAIL"]
        self.assertEqual(self.tool("--rebuild", "--pause", "open nope=0.3")[0], 2)
        code, out = self.tool("--rebuild", "--pause", "open open1=0.3")
        self.assertEqual(code, 0, out)
        self.assertIn("open", self.read(tool.LEDGER)["approved"])



if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_RAP_BATTLE_TESTS_TEST_DJ_REDO_PY_1A44A4B1CD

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
  printf '%s\n' "rap-battle：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "rap-battle：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "rap-battle：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "rap-battle：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/rap-battle/SKILL.md" && echo "rap-battle installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->
