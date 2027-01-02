# 33-Audio-to-Markdown-Skill-安裝

> 來源：`{{DOWNLOADS_DIR}}/audio-to-md-安裝包_v1.2.0.zip`。原始本機引擎是 faster-whisper `large-v3-turbo`；現行安裝版自動照 Groq → 本機 WhisperX → faster-whisper → MacWhisper 的順序（兩人以上說話者不經 Groq；WhisperX、MacWhisper 是選配的本機備援）。

## 用途

這個 Skill 讓 Codex 協助處理影音轉逐字稿工作流：

- Phase 1 正式轉錄先用 Groq Whisper；Groq 無法使用或素材要求 local-only 時，自動改用本機 WhisperX，再不行 faster-whisper，把音訊或影片轉成 Markdown 逐字稿知識庫；兩人以上的錄音可用 `--speakers on` 標出說話者。
- 明確區分 Phase 1 轉錄與 Phase 2 AI 校稿、摘要、重點整理。
- 對長稿採用分檔與逐段校稿，避免 AI 把逐字稿縮成摘要。
- 支援會議、訪談、podcast、課程、Zoom 錄影與其他影音來源。
- 支援同一音檔的本機 Whisper / Groq 品質比較。
- 內嵌完整 Python 腳本、執行紀錄與踩坑，方便其他人用 LazyPack repo 重建同樣效果。

## 引擎優先序

1. Phase 1 正式轉錄一律先用 Groq `whisper-large-v3-turbo`。
2. 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材明確要求 local-only 時，立即改用本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，由 Item 29 的 `install_whisperx.sh` 安裝；沒裝就跳過），再不行 faster-whisper `large-v3-turbo`，不要反覆重試 Groq（2026-12-15 起）。
3. 兩人以上的訪談、對談、會議加 `--speakers on`：不經過 Groq，WhisperX 一次完成轉錄與說話者分辨，逐字行前加「**說話者 A**：」；需要 `{{SECRETS_DIR}}/huggingface_api_key`（見 Item 29）。
4. 若使用者或專案已同意 Groq 雲端上傳，可沿用該決定；尚無決定時只確認一次。
5. 三種引擎只影響 Phase 1；產出 Markdown 後，Phase 2 校稿、摘要、自檢與另存 `_校稿.md` 的流程完全相同。

Groq 需要 `GROQ_API_KEY` 或 `{{SECRETS_DIR}}/groq_api_key`。每次交付要記錄實際引擎；若 fallback，另記每一段的失敗原因（`fallback=` 那幾行）。

## 本機引擎安裝狀態

共用自動路由與本機備援由安裝包內的 `install.sh` 安裝，固定路徑如下：

```text
{{CODEX_HOME}}/audio-to-md/
{{CODEX_HOME}}/audio-to-md/audio-to-md
~/Desktop/轉逐字稿.command
```

安裝器會建立 Python venv、安裝 `faster-whisper`，並下載
`large-v3-turbo` 模型；同時把 `audio-to-md` launcher 指向
`audio_to_md_auto.py`。本機 Whisper 轉錄不需要 API key，也不消耗 LLM
token；它現為 Groq 與 WhisperX 都無法使用時的正式備援。

Groq 路線使用 Skill package 內的 `scripts/audio_to_md_groq.py`；WhisperX 路線用 `scripts/audio_to_md_whisperx.py`（呼叫 video-processing-automation 的共用 `transcribe_whisperx.py`），是第一備援；faster-whisper 是第二備援。

## 使用方式

正式轉錄只需呼叫同一個 `audio-to-md` 入口；它先執行 Groq，符合 fallback
條件時自動改用本機 WhisperX，再不行 faster-whisper，並輸出實際使用的引擎與 fallback
原因。

桌面操作：雙擊 `轉逐字稿.command`，把影音檔拖進視窗後按 Enter。它也會
呼叫相同 Groq-first 自動路由；輸出會在原始檔旁邊，檔名通常是
`*_逐字稿知識庫.md` 或長稿分段檔。

正式手動方式：

```bash
audio-to-md "/path/to/audio-or-video.mp4"
```

不能上傳的素材（機密、個資、課程原音、他人聲音）一律加 `--local-only`：它會無視 `--allow-cloud`、環境變數和常駐的雲端同意檔，只走本機（WhisperX，再不行 faster-whisper），第一行會印 `local-only=yes upload=no`：

```bash
audio-to-md "/path/to/audio-or-video.mp4" --local-only
```

長稿（預設超過 35 分鐘）兩條路線都會自動分檔；校稿完成後跑 `scripts/check_proofread.py <原稿> <校稿>` 自檢（時間戳行數、字數、每段掉超過 10% 就重做），通過才交付。模型參數是 `--local-model`、`--groq-model`。

只有在診斷或品質比較時才直接呼叫 `audio_to_md_groq.py` 或
`audio_to_md.py`；一般工作流不要繞過自動路由。拿到 Markdown 後，再交給
當前 Agent 使用 `audio-to-md` skill 做 Phase 2：校稿、段落摘要、全篇重點
與自檢。這部分不分本機 Whisper 或 Groq。

## 執行紀錄與踩坑

安裝完成後請閱讀：

```text
{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md
```

其中保存：

- `install.sh` 實際安裝過程。
- 本機 Whisper 與 Groq 的實測指令與比較。
- `audio_to_md.py`、`audio_to_md_groq.py` 的 Python 內嵌方式。
- Groq API key、雲端上傳、segments 差異、LazyPack 內嵌與 Groq-first fallback 等踩坑紀錄。

### 2026-11-30 更新：兩條路線的校稿規則統一

- Groq 路線產生的逐字稿骨架，以前附的校稿規則比本機路線少（缺「一次回覆只交一段」、依句中角色挑專有名詞、沒有上網查的工具時全部標記、修改紀錄格式）。現在兩條路線共用 `audio_to_md_split.py` 的同一段規則，只有「文字從哪來」那幾句不同。
- Groq 路線跑完也會印下一步提示和 `[DONE]` 行。
- 舊版啟動器的 `--model`（等於 `--local-model`，只影響本機路線）和 `--auto` 照樣接受。
- Windows 安裝完成的說明改成「把影音檔拖到 `transcribe.bat` 上放開」，SKILL.md 補〈解除安裝〉。

### 2026-11-30 改寫：與上游逐字相同的段落清零

- 06 月建立時沿用的腳本、啟動器與說明全部用自己的寫法重寫，旗標、輸出格式、骨架內容與 `check_proofread.py` 判斷都不變；本機路線實跑的骨架和改寫前一字不差。兩條路線共用的工具集中到 `audio_to_md_split.py`。
- `place_desktop_launcher.ps1` 補上 BOM，Windows PowerShell 5.1 才會用 UTF-8 讀出「🎤 拖檔轉逐字稿」這個檔名。

### 2026-11-30 新增：選檔視窗

- 雙擊 `scripts/audio_md_gui.command`（Mac）或 `scripts/audio_md_gui.bat`（Windows）：選錄音或影片，勾「這些錄音不能上傳雲端，只用本機轉錄」或「這次同意上傳到 Groq」，選語言與輸出位置，按「開始轉錄」。視窗會顯示目前的雲端同意狀態，轉錄交給 `audio_to_md_auto.py`。
- 可以直接把錄音、影片或資料夾拖進視窗：安裝程式會用選配步驟一起裝好 `tkinterdnd2`（裝不起來也不影響安裝）。視窗只需要帶 Tk 的 Python，轉錄仍用引擎 venv；Mac 的引擎 venv 沒有 Tk 時，安裝程式會另建只給視窗用的 `~/.codex/audio-to-md/gui-venv`。既有安裝要重跑一次 `install.sh`（Windows：`install.bat`）。

## 注意事項

- Phase 1 正式轉錄預設 Groq；沒有既有雲端上傳決定時先確認一次，Groq 無法使用或素材要求 local-only 時改用 WhisperX，再不行 faster-whisper。
- 本機 Whisper 不上傳檔案；Groq 會上傳音訊/影片並需要 API key。
- 中文本機 Whisper 建議使用 `large-v3-turbo`，不要降級成 small/base。
- Phase 2 校稿不得刪除、合併或改寫逐字主體；只能做簡繁、確證錯字、標點、斷句與專名查證留痕。
- 長稿一次只處理一個 part 或一個時間段，避免輸出上限造成摘要化。

## 安裝三 Agent 共用 Skill

先把 `{{CODEX_HOME}}` 替換成自己的 Codex 設定資料夾；預設通常是 `{{HOME}}/.codex`。

<!-- BEGIN EMBEDDED_SKILLS -->

## 內建 Skill 完整安裝內容

本節是自含式安裝區塊。這個序號項目會安裝：`audio-to-md`。

使用方式：把下方整段安裝腳本複製到自己的環境執行。執行前請依 README 設定 `{{SYNC_ROOT}}`；package 只寫入共用主版本，Item 16 與 chezmoi 會建立 Codex、Claude、AntiGravity 的原生入口。

整段從第一行 `bash <<'LAZYPACK_INSTALL_EOF'` 到最後一行 `LAZYPACK_INSTALL_EOF` 要一起複製：腳本交給 bash 執行（macOS 與一般 Linux 內建），所以直接貼進 zsh 或 bash 的終端機都可以；中途失敗只會結束這段腳本，不會關掉終端機。

重跑（更新）時會覆寫技能檔：已經裝過的技能會先複製到 `{{SYNC_ROOT}}/backups/<技能名>.bak.<時間>`（`.venv`、`node_modules`、`.git` 與 Python 快取可以重建，不複製；只複製內容，不保留修改時間與擁有者；目前內容和上一份備份相同時沿用那一份），裝完印出備份位置、和舊版內容不同的檔，以及舊版有而新版沒有的檔（只列出，不刪除）。自己改過技能檔的人照這兩張清單把修改搬回去。備份做不完（例如有讀不了的檔）時不會安裝，原本的技能不動，做到一半的備份留在 `<備份路徑>.incomplete`。

兩種情況會直接停下、不安裝也不改任何檔：① 要安裝的檔或它上層的資料夾在你的技能資料夾裡是符號連結，而且指到技能資料夾以外（照裝會改到連結指向的內容，備份卻存不到）；先把那份內容自己留好，把連結換成一般的檔或資料夾再重跑。② 填進 `{{SYNC_ROOT}}` 的路徑含有 `$`、反引號、雙引號或反斜線，或以 `~` 開頭（開頭的 `$HOME/` 可以）；改填完整路徑。`{{SYNC_ROOT}}` 沒填、填成相對路徑或開頭多了空白時也一樣停下（不然會裝到終端機目前所在的資料夾底下）。

````bash
bash <<'LAZYPACK_INSTALL_EOF'
set -e

# ---- audio-to-md ----
IFS= read -r lazypack_root <<'LAZYPACK_ROOT_EOF' || true
{{SYNC_ROOT}}
LAZYPACK_ROOT_EOF
case "$lazypack_root" in
  '$HOME'/*|'${HOME}'/*) lazypack_root_rest="${lazypack_root#*/}" ;;
  *) lazypack_root_rest="$lazypack_root" ;;
esac
case "$lazypack_root_rest" in
  *'$'*|*'`'*|*'"'*|*'\'*|'~'*)
    printf '%s\n' "audio-to-md：安裝根目錄含有錢字號、反引號、雙引號或反斜線，或以波浪號開頭，shell 會把它讀成別的路徑，所以沒有安裝，也沒有寫入任何檔。請把安裝根目錄換成不含這些字元的完整路徑後重跑。目前填的是：$lazypack_root" >&2
    exit 1 ;;
esac
case "$lazypack_root" in
  *'{''{'*|*'}''}'*) lazypack_root_full=0 ;;
  /*|'$HOME'/*|'${HOME}'/*) lazypack_root_full=1 ;;
  *) lazypack_root_full=0 ;;
esac
if [ "$lazypack_root_full" != 1 ]; then
  printf '%s
' "audio-to-md：安裝根目錄還沒填，或不是從 / 開頭的完整路徑（開頭多一個空白、相對路徑、留著大括號的佔位字都算），照裝會裝到終端機目前所在的資料夾底下，所以沒有安裝，也沒有寫入任何檔。請填完整路徑（開頭可以是 \$HOME/）後重跑。目前填的是：$lazypack_root" >&2
  exit 1
fi
lazypack_skill_dir="{{SYNC_ROOT}}/skills/audio-to-md"
lazypack_backup=""
lazypack_shipped='SKILL.md
references/execution-notes.md
references/note-modes.md
references/usage-guide.md
scripts/audio_md_gui.bat
scripts/audio_md_gui.command
scripts/audio_md_gui.py
scripts/audio_notes.py
scripts/audio_to_md.py
scripts/audio_to_md_auto.py
scripts/audio_to_md_groq.py
scripts/audio_to_md_macwhisper.py
scripts/audio_to_md_split.py
scripts/audio_to_md_whisperx.py
scripts/check_proofread.py
scripts/install.bat
scripts/install.sh
scripts/place_desktop_launcher.ps1
scripts/requirements-dnd.txt
scripts/requirements.txt
scripts/transcribe.bat
scripts/transcribe.command
tests/test_audio_notes.py
tests/test_audio_to_md.py
tests/test_context_default.py
tests/test_fix7.py
tests/test_notes_spacing.py
tests/test_spacing_core.py'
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
    printf '%s\n' "audio-to-md：下列要安裝的位置是符號連結，而且指到技能資料夾以外（或指到不備份的資料夾、指不到東西）。照裝會直接改到連結指向的內容，備份卻只存得到連結本身，所以沒有安裝，原本的檔都沒動：" "$lazypack_links" "先把連結指向的內容自己留一份，再把這些連結換成一般的檔或資料夾後重跑。" >&2
    exit 1
  fi
  lazypack_last="$(ls -d "{{SYNC_ROOT}}/backups/audio-to-md.bak."* 2>/dev/null | grep -v '\.incomplete$' | LC_ALL=C sort | tail -n 1 || true)"
  if [ -n "$lazypack_last" ] && [ -d "$lazypack_last" ] && diff -rq -x .venv -x node_modules -x .git -x __pycache__ -x .pytest_cache -x .DS_Store "$lazypack_skill_dir" "$lazypack_last" >/dev/null 2>&1; then
    lazypack_backup="$lazypack_last"
    touch "$lazypack_backup"
    printf '%s\n' "audio-to-md：目前安裝的內容和上一份備份相同，沿用 ${lazypack_backup}，不再複製一份"
  else
    lazypack_backup="{{SYNC_ROOT}}/backups/audio-to-md.bak.$(date +%Y%m%d-%H%M%S)"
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
            printf '%s\n' "audio-to-md：略過不是一般檔案的項目（沒有備份，安裝也不會改到它）：${lazypack_file#./}" >&2
          fi
        done
        [ "$lazypack_bad" = 0 ]
      }
    ); then
      if [ -d "$lazypack_backup" ]; then
        if mv "$lazypack_backup" "$lazypack_backup.incomplete" 2>/dev/null; then lazypack_backup="$lazypack_backup.incomplete"; fi
        printf '%s\n' "audio-to-md：備份失敗，沒有安裝，原本的技能沒動。不完整的備份留在 ${lazypack_backup}（沒有刪除）；排除上面列出的錯誤後再重跑。" >&2
      else
        printf '%s\n' "audio-to-md：備份失敗，沒有安裝，原本的技能沒動。備份資料夾 $lazypack_backup 建不起來（上一層可能是一個檔案，或不能寫入），所以沒有留下任何備份；排除後再重跑。" >&2
      fi
      exit 1
    fi
    touch "$lazypack_backup"
  fi
fi
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md"
# audio-to-md/SKILL.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366'
---
name: audio-to-md
description: "要把錄音、podcast、會議、訪談、演講或課程錄影轉成帶時間戳的逐字稿 Markdown 時使用；也把短口述整理成待辦、把錄影或直播整理成精華筆記。"
metadata:
  version: "1.2.6"
  last-updated: "2027-01-02"
---

# audio-to-md

這個技能處理影音裡的「聲音」：把錄音或影片變成有時間戳、能搜尋、整理過的文字知識庫。

分工原則很簡單——逐字聽寫不需要判斷，交給語音模型；校對、理解內容、挑重點需要判斷，交給當前 Agent。

- **聽寫（Phase 1）**：正式轉錄先用 **Groq Whisper**。Groq 不能用，或素材規定只能留在本機時，才改用 **本機 WhisperX**，再不行 **faster-whisper**，最後 **MacWhisper**；兩人以上的錄音加 `--speakers on`，直接用 WhisperX 標出說話者。
- **整理（Phase 2）**：由 **當前 Agent** 校稿、寫每段摘要與全篇重點，只花少量 token。

同系列三支工具各管一種來源：`doc-to-md` 處理文件裡的文字，`vlm-to-md` 處理圖片畫面，**`audio-to-md` 處理影音裡的聲音**。

## 架構總覽

| 階段 | 由誰執行 | 做什麼 |
|------|----------|--------|
| Phase 1 入口 | `audio_to_md_auto.py`（auto router） | 正式入口只有這一支。先呼叫 Groq 路線，失敗就自動依序改跑本機 WhisperX、faster-whisper、MacWhisper，不必由人挑腳本。 |
| Phase 1A：Groq（優先） | `audio_to_md_groq.py` | 用 Groq `whisper-large-v3-turbo` 產出 Markdown 骨架、原始 JSON 與 manifest；長稿分檔與 🔸 低信心標記跟本機路線一模一樣。使用者或專案已經同意雲端上傳，而且 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key` 可用時，直接使用，不必每次再問。 |
| Phase 1B：本機 WhisperX（第一備援；多人講者直接用） | `audio_to_md_whisperx.py` | 用共用 runtime `whisperx-python` 跑 video-processing-automation 的 `transcribe_whisperx.py`（`large-v3-turbo`，Apple 晶片 MPS），產出同樣格式的骨架；`--speakers on` 時每行前加「**說話者 A**：」。Groq 用不了或加了 `--local-only` 時先走這條。不上傳；只有分辨說話者要 Hugging Face token。 |
| Phase 1C：本機 faster-whisper（第二備援） | `audio_to_md.py` | 用 faster-whisper `large-v3-turbo` 產出同樣格式的骨架。WhisperX 沒裝或失敗時走這條。完全免費、不花 token、不需要任何 API key、不上傳。 |
| Phase 1D：本機 MacWhisper（最後備援） | `audio_to_md_macwhisper.py` | 前三個都不能用時，經 video-processing-automation 的 `transcribe_macwhisper.py` 呼叫 MacWhisper 的 `mw` 指令轉成字幕檔，再整理成同格式骨架（檔名帶 `_macwhisper`）。只在裝了 MacWhisper 的 Mac 上有效；沒有信心分數，🔸 只有看文字標的那種；時間碼偶爾偏移幾秒，校稿時對照原檔。 |
| Phase 2 | 當前 Agent | 校稿（簡體轉繁體、錯字、標點、斷句），填每段摘要，再寫全篇重點／待辦／金句。Codex、Claude、AntiGravity 照同一套驗收規則做；**不需要付費語音辨識，也不需要 API key。** |

**素材不能上傳時，一律加 `--local-only`**（說明見〈不能上傳的素材〉）。

> **⚠️ 跟 doc-to-md 相比多了一步：本機路線要先下載 Whisper turbo 模型（約 1.5GB）**，安裝器會先替你下載。
> **中文固定用 `large-v3-turbo`，絕不換成 small 或 base。** 小模型的中文錯字多到校稿也救不回來，turbo 就是品質底線；電腦慢只是跑得久一點，一樣用 turbo。
> **安裝時建議用 Python 3.12。** 舊版 macOS 搭配 Python 3.13 以上，onnxruntime／faster-whisper 的 wheel 可能裝不起來，安裝器會自動避開這些版本。

## 引擎順序：Groq → WhisperX → faster-whisper → MacWhisper

Phase 1 正式轉錄固定照這個順序（2026-12-15 使用者指定，和 `{{SYNC_ROOT}}/knowledge/聲音生成路由.md`〈六、聽寫（STT）路由〉一致）：

1. **Groq Whisper**：已經取得雲端上傳同意、金鑰也可用時，直接用 `whisper-large-v3-turbo`。
2. **WhisperX**：Groq 用不了時，router 自動改跑本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，沒裝時印原因後跳過），不用為了這次備援再問使用者。
3. **faster-whisper**：WhisperX 也不能用時，改跑本機 `large-v3-turbo`。預設每個音訊視窗重新開始、不帶前一段文字（2027-01-01 起；兩支真人朗讀實測，帶前文漏掉一整段 30 秒、同一個專有名詞 22 次全錯，不帶前文沒有漏段、錯 7 次）；要舊行為加 `--carry-context`。
4. **MacWhisper**：faster-whisper 也失敗時的最後一個本機選項（沒裝就印原因結束）。

**兩人以上的訪談、對談、會議**：加 `--speakers on`，不經過 Groq，WhisperX 同一次做轉錄與說話者分辨，逐字行前加「**說話者 A**：」，說話者時間段存成 `*_whisperx_speakers.json`；WhisperX 失敗就停下回報，不改走沒有說話者的引擎。不確定有幾位時用 `--speakers auto`：先只分辨說話者，兩位以上主要說話者就照 `on` 走（之後失敗一樣停下），只有一位才照一般順序。`auto` 是**預設擋下**：只有「單人」會照一般順序（有雲端上傳同意時會上傳 Groq）。其他結果——探測根本沒跑起來（沒裝 WhisperX 或找不到共用腳本、沒有 Hugging Face token；2026-12-19 起也停下，提示裝 WhisperX 或補 token）、說話者分辨跑了但失敗、一位說話者都沒聽到（人數不明）、已聽到多人後失敗、WhisperX 被系統結束或當掉、不認得的結束代碼——一律印 `engine_failed=whisperx reason=…` 停下，不上傳 Groq；`--local-only` 時也一樣停下。`--speakers` 預設維持 `off`（2026-12-19 決定）：多人的訪談、會議由 Agent 依素材加 `on` 或 `auto`。主要說話者的規則：每位說話者的說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒)) 就算一位，算出兩位以上就是多人（和 video-processing-automation 的 `transcribe_preferred.py` 同一條規則；12＋8 秒、30＋5 秒的兩人對話都算多人，一小時訪談裡訪問者只講 100 秒也算多人，一小時講課加幾秒雜訊仍是單人）。`--min-speakers` 大於 `--max-speakers`，或 `--speakers auto` 搭配 `--max-speakers 1`（永遠只會聽到一位）時，一開始就以結束碼 2 拒絕。`--dry-run` 會印一行 `speakers_auto_plan=`，把每一種探測結果怎麼走（只有單人照一般順序，其他都停下）寫清楚，最後一行是 `engine_planned=decided-by-probe`。分辨說話者需要 `~/.codex/secrets/huggingface_api_key`。

**有別人聲音的錄音，轉之前先確認在場的人知情同意**：規則在 `{{SYNC_ROOT}}/knowledge/prompt-defense-baseline.md`〈6. 多人空間的同意（群組、頻道、共用信箱、會議錄音）〉，這裡不重寫。使用者沒提過就問一句，答案寫進回報；同一段錄音只問一次。

注意「不能上傳」不算備援情境：router 不會替你判斷素材能不能上傳，這種素材要從一開始就加 `--local-only`。

「Groq 用不了」指的是下列任一種：

- 環境變數 `GROQ_API_KEY` 和檔案 `~/.codex/secrets/groq_api_key` 都沒有，或金鑰驗證失敗。
- Groq API、網路、額度、模型或服務本身暫時出問題。
- 音訊壓縮過後還是超過上傳上限，或上傳、轉錄途中失敗。
- 使用者明講要本機、離線、不用 API key，或素材被標成不能上傳（這種要加 `--local-only`，見下節）。

使用者或專案從沒同意過雲端上傳時，第一次要用 Groq 之前問一次就好；對方拒絕或沒辦法確認，就加 `--local-only` 只走本機（WhisperX → faster-whisper → MacWhisper）。同一次 Groq 失敗不要一再重試，也不要卡住整個任務。改用本機之後，要回報實際用了哪個引擎、前面每個引擎為什麼失敗：router 每換一個引擎印一行 `fallback=<下一個> reason=<原因>`（例如 `fallback=whisperx reason=groq-exit-N: <Groq 的錯誤訊息>`、`fallback=faster-whisper reason=whisperx-…`、`fallback=macwhisper reason=faster-whisper-exit-N`），成功印 `engine_used=`，最後一個也失敗時印 `engine_failed=<引擎> reason=<原因>`；這幾行直接照抄進回報。引擎被系統用訊號結束（例如被砍掉、當掉）時，原因寫 `<引擎>-killed-by-signal-<N>`，router 以 128＋N 結束（例如 137）；但 WhisperX 與 MacWhisper 經過包裝層（`audio_to_md_whisperx.py`、`audio_to_md_macwhisper.py`），共用腳本被訊號結束時包裝層會收成自己的代碼，分別是 8（`whisperx-interrupted-killed-or-crashed`）與 4（`macwhisper-transcribe-failed`），只有包裝層本身被結束時才是 128＋N。WhisperX 包裝層一載入就當掉時原因寫 `whisperx-wrapper-crashed`（照順序改走下一個），轉不出任何文字是 `whisperx-no-text`。router 自己收到 SIGTERM、SIGHUP 或 Ctrl-C 時，會把訊號轉給正在跑的引擎（Groq 上傳就在引擎程序內），等它停下再以 128＋N 結束，不會留下背景上傳；引擎留在 router 的程序群組裡，所以整組被停（包括 SIGKILL）時也會一起結束。

### 不能上傳的素材：一律加 `--local-only`

- 安裝時答應過雲端上傳的電腦，會留下常駐同意檔 `~/.codex/audio-to-md/cloud-upload-approved`（Windows 是 `%USERPROFILE%\.audio-to-md\cloud-upload-approved`）。只要這個檔在，**什麼旗標都不加，auto 也會直接上傳到 Groq**；拖檔啟動器一樣照這個檔決定。
- 學生、家人或客戶的錄音、還沒公開的會議、使用者說「別上傳」「只用本機」，或專案規則標明不能上傳的素材：改用指令並加上 `--local-only`，不要用拖檔。`--local-only` 只跑本機（WhisperX → faster-whisper → MacWhisper），`--allow-cloud`、`AUDIO_TO_MD_ALLOW_CLOUD` 和常駐同意檔通通不理；執行後第一行一定印 `local-only=yes upload=no`。
- `--engine whisperx`、`--engine faster-whisper`、`--engine macwhisper` 也只走本機（只用那一個引擎）；`--local-only` 再多一道保險：跟 `--engine groq` 一起用會直接報錯，不會誤傳出去。
- 常駐同意檔要留著，不要替使用者刪。想停用預設上傳，由使用者自己把那個檔移走。

### 引擎只決定文字從哪裡來

四個引擎的差別只在 Phase 1。骨架一產生，後面的 Phase 2 全部一樣：逐字內容完整保留、簡繁／錯字／標點／斷句、每段摘要、全篇重點、自檢、另存 `_校稿.md`。不能因為文字來自 Groq，就改走字幕或影片上架的工作流程。

實測紀錄（本人 14 秒參考錄音 `ref_voice.wav`）：本機 Whisper 切出 4 個 segments，內容沒漏但輸出簡體，還把「清楚發音」聽成「清除發音」；Groq 回傳 1 個 segment／55 個 words，直接是繁體，而且「清楚發音」正確。這段乾淨的中文短錄音和之後的固定語料測試，都支持讓 Groq 當速度優先的正式路線，WhisperX、faster-whisper、MacWhisper 依序留作本機備援。

## 維護資料：可攜化與踩坑紀錄

要維護、安裝、同步 LazyPack，或想重做本機 Whisper 與 Groq 的比較時，先讀 `references/execution-notes.md`。裡面有：

- 目前 `install.sh`（v1.5.3）的安裝結果，以及舊版 v1.2.0 安裝包的歷史。
- `audio_to_md_auto.py` 與各路線腳本（`audio_to_md_groq.py`、`audio_to_md_whisperx.py`、`audio_to_md.py`、`audio_to_md_macwhisper.py`）、`audio_to_md_split.py`、`check_proofread.py`、`audio_notes.py` 怎麼內嵌進 LazyPack。
- 參考錄音 `ref_voice.wav` 在本機 Whisper 與 Groq 的實際輸出與對照。
- Groq → WhisperX → faster-whisper → MacWhisper 的順序與各種失敗條件。
- Groq API key、雲端上傳、segments 切分粗細、用 Python heredoc 內嵌等踩過的坑。

---

## Phase 1 要在跑得動本機程式的地方執行

> **基本原則**：Phase 1 必須讀得到使用者電腦上的素材，也要能執行啟動器；需要本機 Whisper turbo 模型（約 1.5GB）的只有 Groq 失敗後的備援。任何 Agent 只要讀不到本機路徑、或不能開終端機，就請使用者用他電腦上已經裝好的啟動器。檔案上傳到對話裡，不代表沙箱就能跑 Phase 1。

**這幾件事絕對不要做**（做了只會讓工具看起來壞掉、白繞一大圈；v1.0.3、v1.0.5 的學員就是這樣一直鬼打牆）：

- ❌ 在沙箱裡 `pip install faster-whisper`、下載模型、硬跑轉錄——HuggingFace 多半被擋，模型根本載不下來。
- ❌ 看到使用者上傳了影音檔，就以為沙箱可以轉。**檔案進了對話，沙箱還是做不了 Phase 1**，模型照樣下載不了。
- ❌ 主動說要「幫你產生 audio_to_md.py」或「重寫一支腳本」——使用者電腦上的安裝包早就把引擎裝好了，不要重造。

**什麼時候可以直接跑**：當前的 Codex、Claude Code 或 AntiGravity 能用本機終端機、讀得到素材路徑，網路與磁碟空間也夠，才直接執行下方的 bundled 腳本。不符合就改用專案或全域技能 `scripts/` 裡的啟動器；不論用哪個 Agent，產出格式都一樣。

### 怎麼回覆使用者：Windows（最常見）

學員大多不是技術背景，**優先教他拖檔，不要叫他打指令**。

- 正在標準四盒專案裡工作，而且專案已經放了 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`：先請使用者用專案裡的啟動器。
- 否則用全域技能 `audio-to-md/scripts/` 裡的拖檔啟動器：Windows 是 `transcribe.bat`，Mac 是 `transcribe.command`。
- 安裝器不會自己在桌面放圖示；Windows 想放到桌面，可以另外執行 `scripts/place_desktop_launcher.ps1`。
- **素材不能上傳時不要用拖檔**，改用〈不能上傳的素材〉那節的 `--local-only` 指令。

假設使用者這樣說：

> 請把這支影片整理成逐字稿：C:\Users\USER\OneDrive\Desktop\meeting.mp4
> （也可能是直接把影片檔上傳上來）

回覆要用繁體中文、分步驟、拖檔優先，例如：

```text
這段轉錄要在你自己的電腦上跑（免費，也不花 token）；我這邊的沙箱下載不了語音模型。最簡單的做法如下：

【做法一：拖檔（推薦，完全不用打字）】
1. 如果是專案素材，先看專案的 `200_Reference/scripts/` 裡有沒有啟動器；沒有的話，打開全域技能 audio-to-md 的 scripts 資料夾，找到 transcribe.bat（如果你放過桌面圖示，也可以用桌面上的「🎤 拖檔轉逐字稿」）。
2. 把影片（meeting.mp4）直接拖到這個圖示上放開。
3. 等它跑完（第一次會比較久），它會自動打開輸出資料夾。
4. 把資料夾裡的「*_逐字稿知識庫.md」傳回來給我，我接著校稿、寫段落摘要和全篇重點。

【做法二：貼一行指令（找不到圖示時）】
打開「命令提示字元」，把下面這行貼進去，引號裡面換成你的檔案位置：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "C:\Users\你的名字\Desktop\週會錄音.mp4"

如果這段錄音不能上傳到雲端（例如學生或客戶的錄音），不要拖檔，改貼：
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "C:\Users\你的名字\Desktop\週會錄音.mp4"

找不到 audio-to-md.bat，表示本機引擎還沒裝：到你下載的安裝包資料夾，雙擊 install.bat 裝一次（只要一次），再回到做法一。
```

### 怎麼回覆使用者：Mac

```text
這段轉錄要在你自己的 Mac 上跑（免費，也不花 token）。
最簡單：專案裡如果有 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`，先雙擊專案裡的啟動器，把影片拖進視窗按 Enter；沒有的話，雙擊全域技能 audio-to-md/scripts/ 裡的 transcribe.command。
也可以打開 Terminal 貼：audio-to-md "/Users/你的名字/Desktop/週會錄音.m4a"
（系統說找不到 audio-to-md 時改貼：~/.codex/audio-to-md/audio-to-md "/Users/你的名字/Desktop/週會錄音.m4a"）
錄音不能上傳到雲端時，不要拖檔，改貼：audio-to-md --local-only "/Users/你的名字/Desktop/週會錄音.m4a"
跑完後把產生的「*_逐字稿知識庫.md」傳回來，我接著做 Phase 2。
兩個指令都找不到的話，先到全域技能 audio-to-md/scripts/ 執行一次 install.sh。
```

> 使用者把 `*_逐字稿知識庫.md` 傳回來之後，直接開始 Phase 2（校稿、段落摘要、全篇重點），**用不到原本的錄音或影片**。

---

## Step 1：找到本機啟動器（Agent 沒有終端機時的共同做法）

安裝包的 `install.bat`／`install.sh` 會準備好下列啟動器：

- **Mac 拖檔（專案內）**：標準四盒專案可以優先用 `200_Reference/scripts/轉逐字稿.command` 或 `200_Reference/scripts/transcribe.command`；專案裡的複本會改呼叫下面的指令啟動器。
- **Mac 拖檔**：全域技能的 `scripts/transcribe.command`（雙擊使用；它和 router 在同一個資料夾，用的就是主版本）。
- **Mac 指令**：三個 Agent 共用的 `audio-to-md` 指令，放在 `~/.local/share/agent-tools/python-tools/bin/`（shell 還沒載入時先 `source ~/.config/agent-tools/python-tools.env`），背後呼叫 `~/.codex/audio-to-md/audio-to-md`。從技能資料夾安裝時，這個啟動器直接指向主版本的 `scripts/audio_to_md_auto.py`，主版本更新後不必重裝。
- **Windows 拖檔**：全域技能的 `scripts\transcribe.bat`。安裝器還會在 `%USERPROFILE%\.audio-to-md\transcribe.bat` 留一份；執行 `place_desktop_launcher.ps1` 可以把它放到桌面，名稱是「🎤 拖檔轉逐字稿.bat」。
- **Windows 用指令**：`%USERPROFILE%\.audio-to-md\audio-to-md.bat`。

上面一個都沒有，就請使用者先跑一次安裝包的 `install.bat`／`install.sh`（只需要一次）。**不要在沙箱裡重新產生腳本。**

### 進階：直接跑 bundled 腳本（Codex、Claude、AntiGravity 任何能用本機終端機的環境）

```bash
# 先確認本機已有 faster-whisper 執行環境：~/.codex/audio-to-md/venv（沒有就跑一次 scripts/install.sh，
# 不要直接 pip install 到系統 Python）。router 走本機路線時會用共用指令 audio-to-md-python 的 venv。
# 已有雲端上傳同意（常駐同意檔或使用者這次說可以）：Groq 優先，失敗依序改本機 WhisperX、faster-whisper、MacWhisper
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>"
# 素材不能上傳：只用本機（WhisperX → faster-whisper → MacWhisper）
python3 scripts/audio_to_md_auto.py "<音訊或影片>" -o "<輸出資料夾>" --local-only
```

`--allow-cloud` 只在「沒有常駐同意檔，但使用者這次明確說這段可以上傳」時才加，平常不要預設帶上。

> ⚠️ 第一次執行會下載 turbo 模型（約 1.5GB）。**在 Desktop 或網頁版的沙箱裡，這條一定失敗，別試——回頭用上面的本機啟動器。**

---

### 不想打指令：選檔視窗

`scripts/audio_md_gui.command`（Mac）和 `scripts/audio_md_gui.bat`（Windows）會打開一個小視窗：選錄音或影片（可多選，也可選整個資料夾），勾「這些錄音不能上傳雲端，只用本機轉錄」、「這是兩人以上的對話」（等於 `--speakers on`，不上傳 Groq）或（還沒同意雲端時）「這次同意上傳到 Groq」，選語言與輸出位置，再按「開始轉錄」。視窗會顯示目前的雲端同意狀態，轉錄一律交給 `audio_to_md_auto.py`，旗標和命令列相同；跑完可以按「打開輸出資料夾」，第二階段仍交給 Agent。

- 視窗只需要帶 Tk 的 Python，轉錄用的是引擎 venv，所以引擎 venv 沒有 Tk 也能開。Mac 啟動檔依序試引擎 venv、uv 管理的 3.12、`python-tools-python`、`/usr/bin/python3`；Windows 用引擎 venv 的 `pythonw.exe`。
- 找不到引擎時「開始轉錄」會停用，並提示先跑 `install.sh`／`install.bat`。這台電腦沒有 WhisperX（Windows 一律沒有），或找不到 Hugging Face token（只看環境變數 `HF_TOKEN` 有沒有設、token 檔在不在，不讀內容）時，「這是兩人以上的對話」那格會停用並說明原因，提醒多人錄音不想上傳就勾「只用本機」。
- 按「停止」會結束 router 和它叫起來的所有子程序（正在上傳 Groq 或跑 WhisperX 的那個也一起停），不會視窗說停了、背景還在上傳或寫檔。轉錄中直接關掉視窗（紅色按鈕或 Cmd-Q）也一樣，先停掉整個 router 再關。
- 拖拉：安裝程式會一起裝 `tkinterdnd2`（`scripts/requirements-dnd.txt`，選配步驟，裝不起來也不會讓安裝失敗），錄音、影片或資料夾可以直接拖到視窗的拖放區、清單或紀錄區；拖進來的檔案不是錄音或影片會略過並說明。Mac 的引擎 venv 沒有 Tk（例如 Homebrew 的 Python）時，`install.sh` 會另建只給視窗用的 `~/.codex/audio-to-md/gui-venv`，啟動檔優先用它。沒裝成也能用按鈕選檔。
- Agent（Codex、Claude、AntiGravity 相同）：使用者要視窗時，Mac 用 `open "<skill>/scripts/audio_md_gui.command"` 幫他打開，Windows 請他雙擊 `audio_md_gui.bat`。自己轉錄時照樣用 router。`audio_md_gui.py --plan [--local-only|--speakers] <檔案>` 只印出視窗會執行的指令、不轉錄也不上傳，`--check` 印出 Tk、引擎、WhisperX 與 MacWhisper 能不能用（`whisperx=yes|no`、`macwhisper=yes|no` 加原因；MacWhisper 和 `install.sh`、實際轉錄用同一個 `audio_to_md_macwhisper.availability()` 判斷，`mw` 存在但不能執行算不能用）、`hf_token=yes|no`（只看有沒有設）、`speakers=yes|no` 與雲端同意狀態。

## Step 2：執行 Phase 1（先 Groq，失敗自動改本機 WhisperX、faster-whisper、MacWhisper）

對學員來說最簡單的仍是**拖檔啟動器**：標準四盒專案先用 `200_Reference/scripts/` 裡的專案啟動器，沒有的話用全域技能 `scripts/` 的 `transcribe.bat`（Windows）或 `transcribe.command`（Mac）。拖檔會照常駐同意檔決定要不要上傳，**不能上傳的素材請改用下面加了 `--local-only` 的指令**。

需要自己下指令時（在使用者電腦的本機啟動器上執行，**不是在沙箱**）：

```bat
:: Windows：<音訊或影片> 換成檔案位置；沒給 -o 時，輸出放在原檔同一個資料夾
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" "<音訊或影片>"
"%USERPROFILE%\.audio-to-md\audio-to-md.bat" --local-only "<音訊或影片>"
```

```bash
# Mac（三 Agent 共用指令；找不到時用 ~/.codex/audio-to-md/audio-to-md）
audio-to-md "<音訊或影片>"
audio-to-md --local-only "<音訊或影片>"     # 素材不能上傳
audio-to-md --speakers on "<訪談錄音>"     # 兩人以上，標出說話者（不經 Groq）
```

直接呼叫共用的 auto router（第一次使用、而且還沒有任何雲端上傳同意時，先問一次；對方同意了才加 `--allow-cloud`）：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" \
  "<音訊或影片>" \
  -o "<輸出資料夾>" \
  --language auto
```

**Groq 收哪些檔**：只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm。其他格式（mov、mkv、mts、aiff、wma、aac、opus 等）或超過 24 MB 的檔案，會先用 ffmpeg 轉成 16kHz 單聲道 mp3 再上傳，暫存檔用完就刪。電腦上沒有 ffmpeg 時不會上傳，直接改走本機。

**跑完會看到什麼**：成功時印出 `engine_used=groq`、`whisperx`、`faster-whisper` 或 `macwhisper`；全部失敗時最後一行是 `engine_failed=<引擎> reason=<原因>`。WhisperX 成功時檔名帶 `_whisperx`（`*_whisperx_逐字稿知識庫.md`、`*_whisperx.json`、`*_whisperx_manifest.json`，分辨說話者時另有 `*_whisperx_speakers.json`）；MacWhisper 是 `*_macwhisper_逐字稿知識庫.md`、`*_macwhisper.srt`、`*_macwhisper_manifest.json`。Groq 成功時另外會有：

- `*_groq_逐字稿知識庫.md`（長稿則是 `*_groq_逐字稿知識庫_part1ofN.md` 等多個檔，再加一份 `*_groq_長稿校稿說明.txt`）
- `*_groq.json`
- `*_groq_manifest.json`

想先確認會走哪條路線、帶了哪些參數，又不要真的上傳或轉錄，就加 `--dry-run`。`--speakers auto --dry-run` 另外印一行 `speakers_auto_plan=`，說明探到兩位以上只走 WhisperX、只有一位時會走哪條（有沒有上傳 Groq）。

使用者想比較兩個引擎時，同一個音檔各用本機 Whisper 和 Groq 跑一次，再逐項對照：

- 有沒有漏字或多字。
- 簡繁、標點與錯字各有多少。
- 時間戳切得夠不夠細，適不適合之後逐段校稿。
- 能不能接受上傳到雲端，以及 API 的費用。

**可以餵什麼檔**：音訊（mp3、m4a、wav、flac、aac 等）或影片（mp4、mov、mts、mkv、webm 等，音軌會自動取出）。

| 旗標 | 作用 |
|------|------|
| `--local-only` | **素材不能上傳時一定要加**：只跑本機（WhisperX → faster-whisper → MacWhisper），`--allow-cloud`、環境變數和常駐同意檔都不理 |
| `--engine faster-whisper` | 只走本機 faster-whisper（預設 `auto` 是 Groq → WhisperX → faster-whisper → MacWhisper；`whisperx`、`macwhisper` 只走那一個；`groq` 是只走 Groq） |
| `--speakers on` | 兩人以上：不經過 Groq，WhisperX 同時分辨說話者（`auto` 先探測；預設 `off`）；需要 Hugging Face token |
| `--min-speakers 2` | 說話者分辨的人數下限（`--max-speakers` 是上限；`--speakers on` 沒給下限時用 2，只給 `--max-speakers 1` 時用 1；下限大於上限、或 `--speakers auto` 配 `--max-speakers 1` 時結束碼 2） |
| `--allow-cloud` | 確認這次可以上傳到 Groq（沒有常駐同意檔時才需要） |
| `--local-model large-v3-turbo` | 本機模型（WhisperX 與 faster-whisper 共用，MacWhisper 用自己的）；**這是預設值，也建議一直用它**（約 1.5GB，中文品質底線），不要換成 small 或 base |
| `--groq-model whisper-large-v3-turbo` | Groq 模型（預設值） |
| `--language zh` | 指定語言（預設 `auto`，由模型自己判斷） |
| `--prompt "<一句話>"` | 給聽寫的名詞提示：這份錄音會出現的人名、品牌、產品名，用一句話列出來；不給時用內建的一串通用工具名稱。只有 Groq 與 WhisperX 會用到 |
| `--beam-size 1` | 讓 faster-whisper 跑快一點（預設 5，品質較好；WhisperX 不受影響） |
| `--carry-context` | 只影響 faster-whisper：把前一段辨識出的文字帶進下一段（舊的預設）。**現在預設不帶**（2027-01-01 起：真人錄音實測，帶前文會漏掉整段、同一個錯字一路複製）。WhisperX 本來就每段獨立，Groq 在雲端，都不受影響；舊的 `--fresh-context` 照收、就是預設 |
| `--chunk-min 6` | 逐字稿每隔幾分鐘開一個時間段（每段配一格摘要） |
| `--split-min 35` | 錄音長於幾分鐘就自動拆檔（每條路線都適用；設 `0` 關閉） |
| `--part-min 18` | 拆檔時每個小檔約幾分鐘 |
| `--device cpu` | 只影響 faster-whisper：預設 cpu，各平台都能用；有 NVIDIA 顯示卡可以設 `cuda`（WhisperX 在 Apple 晶片自己用 MPS） |
| `--dry-run` | 只印出路線和指令，不上傳也不轉錄 |
| `--model`、`--auto` | 舊版啟動器的寫法照樣接受：`--model` 就是 `--local-model`（只影響本機路線），`--auto` 不會改變任何行為 |

錄音裡有少見的人名、機構或產品名時，轉之前先問使用者怎麼寫，用 `--prompt` 帶進去；聽寫最常錯在這裡。整支錄音的主題詞也算（主題是「蚊子」的錄音被聽成「文字」，聽錯詞表查不到這種）：轉完看到同一個怪詞反覆出現，就帶 `--prompt` 重轉，不要逐行手改。

產出是一份 `*_逐字稿知識庫.md`，外加 `*_manifest.json`。

---

## 長稿自動拆檔（v1.2 起，從結構上解決「太長就被 AI 摘要」）

**為什麼要拆**：整份長稿塞進一次回覆，會碰到輸出長度上限，AI 就可能偷偷改交摘要——時間戳不見、內容被壓短。這是架構上的問題，靠提示詞擋不住；解法是在 Phase 1 輸出時就把稿子隔開。

**怎麼拆**：錄音**長於 35 分鐘**（`--split-min`）時，Phase 1 會把骨架拆成好幾個 **約 18 分鐘**（`--part-min`）的小檔：`*_逐字稿知識庫_part1ofN.md`、`part2ofN.md`……，另附一份 `*_長稿校稿說明.txt`（Groq 路線的檔名中間多一段 `_groq`）。每條路線都用同一支 `scripts/audio_to_md_split.py`，router 會把 `--split-min`／`--part-min` 傳給每一條（加 `--dry-run` 就看得到）。35 分鐘以內的短稿照舊只有一個檔，流程不變。不想拆就設 `--split-min 0`。

**Phase 2 怎麼校這些小檔（一次一個）**：

- 一個 part 檔交給當前 Agent 校一次（下方的校稿規則照樣適用）。校完執行 `check_proofread.py <part 原稿> <part 校稿> --final`，結果 PASS 才**換下一個 part**；**不要把幾個 part 一起貼上去**。
- 每個 part 都短到能在一次回覆裡完整輸出，結構上就不會被摘要。
- 全部校完後，照 part 編號順序頭尾相連，就是整份逐字稿（時間戳本來就連續，直接接上即可）。

> 對沒有 subagent、也不能分段寫檔的 Agent 介面來說，這點特別重要：隔離靠的是 Phase 1 先把長稿拆成小檔，不必依賴哪個 Agent 的 context 上限。

## Step 3：當前 Agent 做 Phase 2（校稿、摘要、重點）

> [!danger] 校稿規則（最重要；違反了就會發生學員回報的「太長被 AI 摘要、時間戳不見、原話被改寫」）
> 1. **逐字內容一字不少**：每一行 `**[時間戳]**` 都要留著，行內的話不刪、不併到別行、不改寫、不修飾成書面語。可以動的只有：簡體轉繁體、確定的錯字、補標點、合理斷句，以及多人對話時在句首標出講者。
> 2. **斷句有明確界線，可以用機器檢查**：「合理斷句」只能在原句裡插入標點或換行，**一個字都不能增加、刪除或替換**。語助詞和口頭禪（嗯、然後、就是、那個、對對對）、重複、口吃、說錯的地方都原樣保留。檢查方法：把校稿後那一行的標點和換行全部拿掉，必須跟原稿那一行拿掉標點後**逐字相同**（只有簡繁、確定的錯字、查證過的專有名詞例外）。不一樣，就表示你增刪了字，違規。
> 3. **錯字的定義很窄**：只算 Whisper 把同音或字形相近的字聽錯（例如 在／再、的／得、企業重心→勤業眾信）。講者自己的重複、口吃、贅詞**不是錯字**，不能拿「修錯字」當理由刪掉或改掉。
> 4. **不准跨行搬字**：斷句和加標點都只能在同一行 `**[時間戳]**` 裡進行，不能把一行的字搬到另一個時間戳下面。
> 5. **🔸 不是可以刪改的許可**：🔸 只表示這一行可能有聽錯的字，要先檢查用字，處理權限跟一般行完全一樣——不能因為「把握低」就刪掉、縮短或改寫整行。真的聽不清楚才標「（聽不清）」，不能自己補寫。
> 6. **一段一段處理，一次只輸出一段**：用 Edit 逐段填，**一次 Edit、一次回覆只能涵蓋一個 `## ⏱ 時間段`**。就算覺得一次做完比較快，也絕不在同一次輸出裡放兩個以上時間段的逐字內容——放多段就會撞到長度上限、被截成摘要，這正是這個問題的根源。做完一段就停，等下一輪再繼續。某一段一次放不下時，直接說「本段過長，拆 a/b 續做」，絕不默默縮短帶過。
> 7. **用腳本自檢，不要自己數**：執行 `scripts/check_proofread.py <原稿> <_校稿.md>`。它會檢查：(a) 校稿裡 `**[` 開頭的行數**不少於原稿**，也**不少於原稿開頭 YAML 的 `segments`**（拆檔時就是那個 part 的段數，不要拿 manifest.json 裡整支錄音的總數去比 part 檔），而且每個時間戳都還在；(b) 逐字內容的字數**至少是原稿的 0.95 倍**，任何一個 `## ⏱ 時間段` 少了一成以上（超過 10%）就判 FAIL，那一段要重做。字數＝漢字、日文假名、韓文字各算一個，英文等其他文字一個單字算一個，所以英文、日文逐字稿被刪短一樣抓得到；原稿逐字一個字都沒有時判 FAIL（無法驗證），不會當成 100%。講者標示、查證紀錄、HTML 註解和 `⚠️ 專名待查證` 不算進字數；校稿裡原稿沒有的時間戳行也不算（照樣列成 DIFF），而且每個時間戳最多只算到原稿那一行的字數——新增的行、同一行複製兩份，都補不回別行被刪的字。原稿一定要是 Phase 1 骨架（`*_逐字稿知識庫.md` 或它的 part 檔）：拿 manifest、`_長稿校稿說明.txt` 當原稿時腳本會以結束碼 2 拒絕比對。看到 `RESULT=PASS` 才算過關。有共用的 `python-tools-python` 就用它跑（內含 OpenCC，會先統一簡繁再列逐字差異），沒有就用 `python3`。
> 8. **每段回報四個數字**：每做完一段就跑一次腳本，把那一段的「原稿行數／校稿行數／原稿字數／校稿字數」回報給使用者，那段 OK 才進下一段。腳本列出的每一個 `DIFF`（多出來的字、少掉的字、長度不同的替換）都要確認是確定的錯字或查證過的專名，而且留有紀錄；不是的話就改回原字。
> 9. **交付順序鎖死**：驗收只看「逐字內容」，不看摘要欄。一定要先把所有時間段的逐字校稿做完並通過上面的自檢，**最後**才填段落摘要和全篇重點，再加 `--final` 跑一次（佔位文字全部換掉才會 PASS）。逐字內容還沒全部通過就先填摘要欄，一律視為拿摘要頂替逐字，等於沒完成。

先把 `*_逐字稿知識庫.md` 複製成 `*_逐字稿知識庫_校稿.md`（原檔不動），之後都在校稿檔上照檔內提示完成：

校稿前先查一次聽錯詞表（常被聽錯的工具名、人名、專案名；`{{SYNC_ROOT}}/knowledge/聽錯詞表.md`）：

```bash
python3 "{{SYNC_ROOT}}/skills/voice-input-normalization/scripts/mishear_terms.py" check "<原稿>_校稿.md"
```

命中的逐一看前後文再改，算「確定的錯字」，照樣會出現在 `check_proofread.py` 的 DIFF 裡；標「只提示」或「多種可能」的不要整批換。那支程式或那張表不在時印一行說明，照原本的流程校稿。

1. **校稿分兩層**
   - **第一層：語句**（上面的規則不變）。簡體轉繁體（台灣用語）、改錯字、補標點、合理斷句，多人對話時標講者。**不准**憑空改寫，也不准加上講者沒說的話；聽不清楚就標「（聽不清）」，**絕不自己編**。
   - **第二層：專有名詞查證**。語句層抓不到一種錯：模型很有把握地把少見的專有名詞寫成發音相近的常見詞，讀起來通順、事實卻錯了（例如 企業重心→勤業眾信、串上閒絲→川上賢司、Tina Selig→Seelig）。挑候選時看這個詞在句子裡扮演什麼角色，而不是看信心分數：
     - 當主詞，後面接的是要有人去做的動作（「XX 觀察到…」）
     - 後面跟著身分或類別詞（XX 教授・公司・遊戲・書）
     - 前面有「叫做」「就是」這類帶出名稱的詞
     - 你自己也沒把握真的存在的人名、地名、品牌、書名、機構
     - 標了 🔸（Phase 1 把握低）的片段，優先檢查

     候選通常有 5 到 20 個，逐一用 **WebSearch 查證**：
     - 查到更可信的寫法：改正，並**留下紀錄**，例如 `（查證：原聽寫「企業重心」→「勤業眾信」）`
     - 查不到：保留原字，加註 `⚠️ 專名待查證`，交給使用者判斷
     - **沒有 WebSearch 可以用：全部加註 `⚠️ 專名待查證`，不要憑感覺猜改**

     > 重點：每一處修改都**要有外部查證依據，而且全程留下紀錄**。這沒有違反「不准憑空編造」，只是補上「查證過才能改」這一塊；用句中角色篩選候選，則是為了不必每個詞都去搜尋、浪費 token。
2. **段落摘要**：每個 `## ⏱ 時間段` 底下的「段落摘要」欄，寫 2 到 3 句重點，加上 4 到 8 個關鍵字。
3. **全篇重點**：文末的「重點 / 待辦 / 金句」欄要填好；沒有待辦就寫「無」，不要留著「（若有）」。`--final` 會擋下沒填或被整欄刪掉的摘要、關鍵字、重點、待辦、金句欄。

只替換佔位文字；時間戳和時間段標題都不動。**長逐字稿一定分段處理（見上面的規則），不准一次把全文重寫。**

### 多人錄音：把「說話者 A」換成姓名

代號要換成姓名時，靠線索交叉確認，不靠猜（`core-rules.md`〈STT／TTS 全域選用偏好〉：確認得了才換，不確定就保留代號）。可以用的線索有三種，開始前先問使用者手上有哪些：

- **名單**：與會者或來賓名單（貼上或給檔案）。名單只告訴你有誰，不告訴你誰是哪個代號；也拿它來統一姓名的寫法。
- **逐字稿裡的點名**：自我介紹、主持人叫名字請人發言、別人回話時的稱呼。記下是哪個時間戳。
- **畫面**：來源是影片時，在某個代號講話的時間點抽一格看名牌、視訊會議的名字標籤或字卡，例如 `ffmpeg -ss <時間> -i <影片> -frames:v 1 <輸出>.jpg`。加了 `--local-only` 的素材不把畫面交給雲端模型看，改請使用者自己認。

判定方式：

- 一個代號至少要有兩種線索指向同一個人，或一次明確的自我介紹，才換成姓名；換的時候在回報列出每個代號的依據（時間戳、哪一格畫面、名單上的寫法）。
- 線索互相對不上、只有一種線索，或某個代號全程沒被叫過名字：保留代號，回報標「待確認」。名單上有幾個人沒對到，也列出來。
- 分辨說話者的程式會把同一個人切成兩個代號，或把兩個人併成一個。換姓名前每個代號抽開頭、中段、結尾各幾句，看內容與稱呼像不像同一個人（拿不準就請使用者聽那幾秒）；對不上的單句保留原代號並標註，不整批套用。標註寫在那一行**上一行**的 HTML 註解（`<!-- 講者待確認：像是王小明，稱呼對不上 -->`），不寫進 `**代號**：` 裡面，也不寫在行內：註解不算字數，寫進講者標示或行內會被 `check_proofread.py` 當成多出來的字。
- 換姓名算「在句首標出講者」，不動行內的字，格式維持 `**姓名**：`；`check_proofread.py` 不把講者標示算進字數。原始轉錄留著當對照。

🔸 表示 Phase 1 的模型對這一句比較沒把握，請先檢查（可能有聽錯的字）。但把握低**不是**刪減的理由：🔸 行一樣要逐字保留，只能改同音錯字或查證過的專名（並留紀錄），內容一個字都不能少。

🔸 的上一行有 `<!-- 🔸 理由 -->` 時，這一句可能沒人講、是聽寫編的（罐頭句、一直重複、提示詞外漏、夾雜其他文字、壓縮比高）；重複的也可能真的有人連講。剪出那幾秒換一個引擎重聽寫（加 `--local-only`），或列給使用者聽；確定沒人講也不刪字，句尾加 `（查證：原音沒有這一句）`，沒確認的留著 🔸 並在回報列出。判斷借用 `video-processing-automation/scripts/review_subtitle_terms.py`，沒裝那個技能時會印一行說明、只剩把握低的 🔸。

---

## Step 4：另存新檔（原檔不覆寫，留作對照基準）

校好的內容存成**新檔** `{主題}_逐字稿知識庫_校稿.md`，**不要覆寫 Phase 1 的原檔**。原檔保留了所有原始時間戳和字數，是自檢唯一可信的對照；一旦覆寫，「逐字有沒有變少」就再也驗不出來（`check_proofread.py` 發現原稿和校稿是同一個檔，會直接拒絕執行）。交付前執行：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" "<原稿.md>" "<原稿>_校稿.md" --final
```

看到 `RESULT=PASS` 才算完成；回報時附上腳本輸出的每段四個數字和 RESULT 那一行。全部通過之後，原檔要不要刪由使用者決定。

**放在專案裡時的存放位置**：在標準四盒專案（有 `100_Todo/`）裡執行時——

- 過程中的素材與暫存檔放 `100_Todo/drafts/<任務名>/`。
- 逐字稿與校稿成品直接放 `100_Todo/projects/<任務名>/`，**不要再多開一層 `output/`**。
- 執行 Phase 1 時，用 `-o 100_Todo/projects/<任務名>/` 指定輸出位置。

---

## 另外兩種成品：語音備忘、精華筆記

不需要整份逐字稿知識庫、只要整理結果時用。轉錄照樣走上面的引擎順序、`--local-only` 與 `--speakers` 規則；程式負責入口、骨架與檢查，整理由當前 Agent 照骨架裡的規則寫。做法、長錄影怎麼分段、檢查查什麼都在 `references/note-modes.md`，動手前先讀。

- **語音備忘**（幾十秒到幾分鐘的口述）：`audio_notes.py memo <逐字稿或音檔>` → `<名稱>_語音備忘.md`。整理成待辦條列，每項一行（動作、對象、期限有講才寫）；聽不準的詞標 `〔？…〕` 不猜；原始逐字稿附在最後一節。
- **精華筆記**（錄影、直播、課程）：`audio_notes.py highlights <逐字稿…或音檔>` → `<名稱>_精華筆記.md`。依主題重排，每條重點附 `[時間點]`；講者口誤或事後更正另列在「更正」；原始逐字稿留著。長錄影把所有 part 一起給，一次讀一個 part。
- 整理完跑 `audio_notes.py check <筆記.md>`，看到 `RESULT=PASS` 才交付；回報附這一行與所有 WARN。
- 校稿成品與這兩種筆記裡，中文和英文字、數字之間留一個半形空白（「打開 Notion 的資料庫」「買 3 瓶」），全形標點旁邊不留：摘要、重點、待辦是自己寫的照留，逐字行只補空白、不動字（`check_proofread.py` 不把空白算成字）；Phase 1 原稿、「原始逐字稿」一節與引號裡講者的原話不改。`audio_notes.py check` 遇到筆記裡沒留的會擋（`FAIL`、結束代碼 1）：加 `--fix-spacing` 直接補進筆記（YAML、取自來源檔名的大標題、「原始逐字稿」與「聽錯詞表命中」兩節連同底下的小標題、〔？…〕、引號裡的原話，以及網址、連結目標、`[[雙鏈]]`、`#標籤` 與路徑連同裡面的中文都不動）；正式名稱這類確定要照原樣留的，用 `--allow-spacing 片段 理由` 放行（片段照 `FAIL` 那一行列出的寫，只寫「AI」這種太短的不放行；理由至少 4 個字、不收 `TODO`、`同上` 這類佔位詞；放行幾處會印出來）。

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py" memo "<口述.m4a>" --local-only
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py" highlights "<錄影>_逐字稿知識庫_校稿.md"
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py" check "<筆記.md>"
```

---

## 跟同系列工具一起用（完整的 RAG 素材）

一堂有投影片也有講解的課程錄影，可以這樣拆：

1. `audio-to-md` → 講解內容的逐字稿知識庫
2. `vlm-to-md` 處理投影片截圖的畫面，`doc-to-md` 處理 PDF、簡報檔與文件裡的文字
3. 三份合在一起，聲音、圖片、文字就都能進 RAG

---

## 疑難排解

| 狀況 | 怎麼處理 |
|------|----------|
| 在沙箱裡 `pip install` 或下載模型失敗（HuggingFace 被擋） | **這是預期中的，不要重試**。Desktop 和網頁版本來就轉不了；請使用者在自己的電腦上，用專案 `200_Reference/scripts/` 的啟動器、全域技能 `scripts/` 的拖檔啟動器或指令啟動器跑 Phase 1 |
| 使用者貼了 `C:\...` 或 `/Users/...` 這類本機路徑，或直接上傳了影音檔 | 兩種情況處理方式相同：先請他用專案 `200_Reference/scripts/` 的啟動器；專案沒有啟動器時，再用全域技能 `scripts/` 的 `transcribe.bat`／`transcribe.command` 或指令啟動器產生 `*_逐字稿知識庫.md`，傳回來做 Phase 2。**不要在沙箱裡嘗試轉錄** |
| 素材不能上傳到雲端 | 不要用拖檔；改用指令並加 `--local-only`（Mac：`audio-to-md --local-only "<檔>"`，Windows：`audio-to-md.bat --local-only "<檔>"`）。第一行必須印出 `local-only=yes upload=no` |
| 拖檔啟動器顯示「找不到本機引擎」 | 本機 venv 或 router 不在。到全域技能 `audio-to-md/scripts/` 執行一次 `install.sh`（Windows 是 `install.bat`）；新版啟動器會先找同一資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md` |
| 安裝時說 Python 版本不相容 | 安裝 Python 3.12，關掉 Terminal 或視窗後重新執行 `install.sh`／`install.bat` |
| 第一次跑很久 | 正在下載 turbo 模型（約 1.5GB），之後就會變快。請耐心等，不要因此改用小模型 |
| 轉出來的字有點粗糙 | 正常；turbo 已經是品質底線，其餘交給當前 Agent 照 Phase 2 的規則校正 |
| 本機 Whisper 和 Groq 哪個好 | 正式轉錄預設用 Groq，通常比較快，繁體與標點也比較接近能直接讀的樣子。Groq 不能用或素材規定只能本機時，改用 WhisperX（2026-12-15 真人影片實測字錯率 5.1%），再不行 faster-whisper、MacWhisper |
| Groq 找不到 API key | 檢查 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`；金鑰不要寫進 repo、Obsidian 或對話裡 |
| Groq 不能處理這段音訊 | router 立刻改用本機 WhisperX（再不行 faster-whisper、MacWhisper），回報它印出的 `reason=groq-exit-N: …`（金鑰／API／網路／額度／模型／上傳的實際原因）；如果素材本來就只能本機，一開始就該加 `--local-only` |
| 電腦很慢或記憶體不大 | faster-whisper 加 `--beam-size 1` 加速，`--compute-type int8` 本來就是預設（WhisperX 在 Apple 晶片用 MPS，本來就快很多）。**模型仍然用 turbo** |
| 四個引擎都沒成功 | 照抄每一行 `fallback=… reason=…` 和最後的 `engine_failed=… reason=…` 回報，照原因補裝（WhisperX：`install_whisperx.sh`；faster-whisper：`install.sh`）；不要自己換小模型或換沒列在順序裡的引擎 |
| 影片轉不出聲音 | 先確認影片有音軌；faster-whisper 內建 PyAV，可以直接取出音軌，不需要系統的 ffmpeg |
| 多人對話分不出誰是誰（有代號、沒姓名） | 照 Step 3〈多人錄音：把「說話者 A」換成姓名〉用名單、點名、畫面交叉確認；確認不了就保留代號 |
| 多人對話分不出誰在說話 | 轉錄時加 `--speakers on`（不確定人數用 `--speakers auto`；選檔視窗勾「這是兩人以上的對話」），WhisperX 會在每行前標「**說話者 A**：」；Phase 2 依內容把代號換成真名。沒加這個旗標、或走的是 Groq／faster-whisper／MacWhisper 時，逐字稿沒有講者，才由當前 Agent 依語氣和內容標 |
| 產生的 MD 太短，只有十幾分鐘（比實際長度短） | **先檢查音訊檔有沒有下載完整**。這通常不是 Groq 或 Whisper 的限制，而是下載腳本（例如用 `curl`）抓大檔時網路中斷；轉碼工具（例如 `ffmpeg`）照樣能把截斷的檔轉成 MP3 而且不報錯。解法：下載腳本比對 `Content-Length` 標頭，確認檔案大小完全一致，或加上自動重試 |

## 解除安裝

本機引擎可以整個移除，技能本身（共用主版本）不受影響，之後再跑一次安裝器就能裝回來。

- **Mac**：把 `~/.codex/audio-to-md/` 整個資料夾移到垃圾桶（裡面有 venv、指令啟動器和雲端上傳同意檔）。如果安裝時在 `~/.zshrc`（或 `~/.bash_profile`、`~/.bashrc`）加過 `# audio-to-md` 那兩行 PATH 設定，也一併刪掉；有共用 loader 的電腦不會加這兩行。
- **Windows**：刪除 `%USERPROFILE%\.audio-to-md\` 資料夾；桌面上如果放過 `transcribe.bat`，也一起刪。
- **本機模型**（約 1.5GB）在 HuggingFace 的快取裡：`~/.cache/huggingface/hub/` 底下名稱含 `faster-whisper-large-v3-turbo` 的資料夾（Windows 在 `%USERPROFILE%\.cache\huggingface\hub\`）。其他工具可能也共用這個快取，確定沒在用再刪。
- **Groq 的 API key** 存在 `~/.codex/secrets/`，其他技能也會用到，解除安裝時不要刪。
AGENT_LAZYPACK_AUDIO_TO_MD_SKILL_MD_0E95F5A366

# audio-to-md/references/execution-notes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2'
# audio-to-md 執行紀錄、Python 內嵌與踩坑

本文件記錄 `audio-to-md` 在 Codex、Claude、AntiGravity／LazyPack 中的實際整合方式（目前安裝器 v1.5.3；v1.2.0 安裝包的經過留在〈歷史〉）。目標是讓其他人使用 `codex_installation` LazyPack repo 時，能重建相同效果：Phase 1 正式轉錄 Groq-first，Groq 無法使用或素材要求 local-only 時 fallback 到本機 WhisperX、再來 faster-whisper、最後 MacWhisper（2026-12-15 起）；產出 Markdown 後由當前 Agent 依同一套 Phase 2 校稿契約處理。

## 目前 Skill Package

全域 skill 實體：

```text
{{SYNC_ROOT}}/skills/audio-to-md/
```

必要檔案：

```text
SKILL.md
references/usage-guide.md
references/execution-notes.md
scripts/audio_to_md_auto.py      # 正式入口：Groq → WhisperX → faster-whisper → MacWhisper，--local-only 只走本機
scripts/audio_to_md_groq.py      # Groq 路線
scripts/audio_to_md_whisperx.py  # 本機 WhisperX 路線（呼叫 video-processing-automation 的 transcribe_whisperx.py，可分辨說話者）
scripts/audio_to_md.py           # 本機 faster-whisper 路線
scripts/audio_to_md_macwhisper.py # 本機 MacWhisper 路線（呼叫 video-processing-automation 的 transcribe_macwhisper.py）
scripts/audio_to_md_split.py     # 各路線共用的長稿分檔與骨架（被上面四支 import）
scripts/check_proofread.py       # Phase 2 完工自檢
scripts/audio_notes.py           # 語音備忘與精華筆記：入口、骨架、檢查（references/note-modes.md）
scripts/requirements.txt
scripts/requirements-dnd.txt     # 選配：選檔視窗的拖拉功能
scripts/install.sh               # Mac / Linux
scripts/install.bat              # Windows
scripts/transcribe.command       # Mac 拖檔啟動器（要有執行權限）
scripts/transcribe.bat           # Windows 拖檔啟動器
scripts/audio_md_gui.py          # 選檔視窗（.command／.bat 是它的啟動檔）
scripts/audio_md_gui.command
scripts/audio_md_gui.bat
scripts/place_desktop_launcher.ps1
tests/test_audio_to_md.py
```

LazyPack 可攜化文件：

```text
{{SETUP_REPO}}/200_Reference/lazy-pack/33-Audio-to-Markdown-Skill-安裝.md
```

## Phase 1 優先序

規則：

- 正式轉錄預設 Groq `whisper-large-v3-turbo`。
- 使用者／專案已有雲端上傳同意時，不必每次重問；尚未同意時只在第一次使用前確認。
- Groq 缺少或無效 key、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即 fallback 到本機 WhisperX `large-v3-turbo`（共用 runtime `whisperx-python`，由 video-processing-automation 的 `install_whisperx.sh` 安裝；沒裝就跳過），再不行 faster-whisper `large-v3-turbo`，最後 MacWhisper（有裝 MacWhisper 與 `mw` 指令時）。
- 兩人以上的錄音加 `--speakers on`：不經過 Groq，WhisperX 同時分辨說話者，逐字行前加「**說話者 A**：」，失敗就停下；`--speakers auto` 先探測，探到兩位以上就照 `on` 走（之後失敗也停下，`audio_to_md_whisperx.py` 用「20＋原因代碼」告訴 router）。router 對 `auto` 預設擋下：只有單人（10）照一般順序，有上傳同意時會上傳 Groq；探測根本沒跑起來（3 沒裝 WhisperX 或找不到共用腳本、6 沒有 Hugging Face token）2026-12-19 起也停下（使用者決定），`--local-only` 時一樣；2（輸入或參數）、7（說話者分辨跑了但失敗）、9（探測一位說話者都沒聽到，人數不明）都停下；共用腳本被訊號結束、Python 例外或不認得的代碼，wrapper 一律收斂成 8（轉錄中斷），已聽到多人時是 28，router 都停下不上傳（2026-12-19 兩輪審查後修正：以前被系統砍掉、當掉或分辨失敗時會改走 Groq）。
- 主要說話者規則（和 `transcribe_preferred.py` 完全一致，兩邊測試用同一組案例）：說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒)) 就算一位，兩位以上是多人（30 秒上限是第三輪審查加的：一小時訪談裡只講 100 秒的訪問者也要算一位）。2026-12-19 以前先用 10 秒絕對門檻，12＋8 秒、110＋9 秒的對話被判成單人送去 Groq，而且 9.9＋9 算兩人、10＋9 反而算一人。
- 引擎被訊號結束時 router 以 128＋訊號編號結束（以前 -9 變成 247），原因寫 `<引擎>-killed-by-signal-<N>`；經過包裝層的 WhisperX、MacWhisper 是包裝層自己的 8、4。WhisperX 包裝層「沒轉出文字」改用 11，1 留給 Python 當掉（`whisperx-wrapper-crashed`，照順序改走 faster-whisper）。
- router 收到 SIGTERM／SIGHUP／SIGINT 時把訊號轉給正在跑的引擎本身（引擎留在 router 的程序群組裡，整組被 SIGKILL 時也一起結束；2026-12-19 驗收發現開新群組會讓引擎在整組 SIGKILL 後脫離），引擎不理就 3 秒後強制結束，router 以 128＋N 結束；選檔視窗按停止時最多等 5 秒，比 router 的 3 秒長。
- 同一個資料夾裡主檔名相同的錄音（`meeting.mp3`、`meeting.wav`）輸出檔名會帶上副檔名（`meeting-mp3_…`、`meeting-wav_…`），不互相覆寫。
- 測試一律設 `MACWHISPER_DISABLE=1`（或把 `MACWHISPER_APP_BINARY` 指到假的 CLI），碰不到真的 MacWhisper；`MACWHISPER_APP_BINARY` 有設時只用那個路徑。
- 同一次 Groq 失敗不要無限重試；fallback 後回報實際引擎與每一段的原因（`fallback=`、`engine_used=`、`engine_failed=` 那幾行）。
- 四種引擎只影響「文字從哪裡來」；Markdown 產出後，Phase 2 完全相同。
- 「可能是聽寫編的」記號（2026-12-23 加）：`audio_to_md_split.py` 的 `mark_doubtful` 把整支逐字行交給 `video-processing-automation/scripts/review_subtitle_terms.py` 的 `review_rows` 判斷，句型與門檻的主版本只有那一支，要改就改那裡。四條路線都在拆檔與加說話者代號之前呼叫它；Groq 與 faster-whisper 另帶壓縮比，WhisperX 與 MacWhisper 只看文字；WhisperX 有分辨說話者時，不同人講的相同短句（8 個字以內，兩人都說「對啊」）算附和、不標重複；同一人重複，或輪流講到第四次以上，照標。只收雜訊、重複句、壓縮比高三類；個資不標，把握低沿用 `--lowconf-threshold`。借不到或出錯時逐字稿照常產出，四條路線的 manifest 都有 `lowconf_segments` 與 `doubtful_segments`，後者是 `null` 時代表沒檢查，不是零處。
- 理由寫成逐字行上一行的 HTML 註解：`check_proofread.py` 不算字數（改寫、折成幾行、搬到行內都一樣；整行時間戳包進註解算少一行），讀 `**[時間戳]**` 行的程式與閱讀畫面都不受影響。用 658 份既有聽寫（134 小時）量過：每小時多標 2.3 處，整份聽寫壞掉的那一集 19.8 處；罐頭句幾乎都標對，重複類有一部分是真人連講，所以只提醒回聽。

## 目前的安裝方式（install.sh v1.5.3）

在全域技能資料夾執行：

```bash
bash "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh"
```

安裝結果：

```text
~/.codex/audio-to-md/venv/            # faster-whisper 執行環境
~/.codex/audio-to-md/audio-to-md      # 指令啟動器，直接指向主版本 scripts/audio_to_md_auto.py
~/.codex/audio-to-md/cloud-upload-approved   # 只有安裝時回答 y 才會建立（常駐雲端同意）
```

- 從技能資料夾安裝時**不再複製腳本**：啟動器指向主版本，主版本更新後不必重裝，也不會出現「安裝資料夾裡是舊版」的分岔。只有從 `skill.zip` 暫時解壓安裝時，才把 router、各路線腳本、`audio_to_md_split.py`、`check_proofread.py` 複製到安裝資料夾。安裝最後會回報 WhisperX 與 MacWhisper 有沒有；這兩個不由本安裝器安裝。WhisperX 要同時有 `whisperx-python` 和 video-processing-automation 的 `transcribe_whisperx.py`，安裝器直接問 `audio_to_md_whisperx.py` 找到的位置，只有 runtime、沒有共用腳本時會另外警告。MacWhisper 改問 `audio_to_md_macwhisper.availability()`（共用腳本 `transcribe_macwhisper.py` 要在、`mw` 要找得到也能執行），和選檔視窗 `--check`、實際轉錄前的檢查同一套（v1.5.2；以前安裝器自己猜路徑，zip 安裝沒有 video 技能時說能用、轉錄卻回 3）。
- 已解壓的舊腳本資料夾（腳本直接放在同一層，沒有 `scripts/`）也能安裝：`install.sh` 用 `SCRIPTS_SRC`、`install.bat` 用 `ATM_SRC` 指向放腳本的資料夾，之後所有腳本與 requirements 都從那裡讀（v1.5.1 修正；以前多找一層 `scripts/`，這個分支永遠報「安裝包缺檔」）。
- **不建立桌面檔**：Mac 的拖檔啟動器就是技能 `scripts/transcribe.command`（雙擊；它先找同資料夾的 router，再找 `~/.codex/audio-to-md/audio-to-md`，最後才找舊版留下的複本）。專案要放啟動器時，複製 `transcribe.command` 到 `200_Reference/scripts/`，它會改用指令啟動器。
- 有三 Agent 共用 loader（`~/.config/agent-tools/python-tools.env`）時不改 shell profile；共用指令 `audio-to-md`、`audio-to-md-python` 在 `~/.local/share/agent-tools/python-tools/bin/`，由 LazyPack Item 34／16 建立。
- Windows 的 `install.bat` 仍複製腳本到 `%USERPROFILE%\.audio-to-md\`（含 `audio_to_md_split.py`，每條路線都要 import 它）；主版本更新後要重跑一次 `install.bat`。Windows 沒有 WhisperX 與 MacWhisper，router 會印出原因、直接用 faster-whisper。`.bat` 檔要保持 CRLF 換行（測試會擋）。

本機驗證指令：

```bash
~/.codex/audio-to-md/audio-to-md --help
audio-to-md "<任一音檔>" --dry-run              # 看會走哪條路線與傳了哪些參數
audio-to-md "<任一音檔>" --dry-run --local-only  # 必須沒有 route=groq
```

### 歷史：v1.2.0 安裝包（2026-06）

當時的安裝包是 `install.sh`＋`skill.zip`＋`assets/transcribe.command`，安裝器會複製 `audio_to_md.py`、建立桌面「轉逐字稿.command」並預先下載模型。之後改成 Groq-first 時，舊安裝資料夾裡只留著那份舊 `audio_to_md.py`，啟動器卻要找 `audio_to_md_auto.py`，拖檔啟動器因此報「找不到本機引擎」。後來的安裝器改成上面那種直接指向主版本的做法。

## 本機 Whisper 實測

測試音檔：

```text
~/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav
```

執行指令：

```bash
~/.codex/audio-to-md/audio-to-md \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh \
  --beam-size 1
```

輸出：

```text
ref_voice_逐字稿知識庫.md
ref_voice_manifest.json
```

實測結果：

```text
時長：00:14
語言：zh
segments：4
低信心：0
```

本機 Whisper 原始逐字：

```text
今天我正在录制一段授权的参考声音
这段录音会用于本机语音合成测试
我会保持自然语速、清除发音
并完整朗读与逐字稿相同的内容
```

觀察：

- 字數完整。
- 輸出是簡體，需要 Phase 2 轉繁中。
- 「清楚發音」被聽成「清除發音」，需要 Phase 2 依原始逐字稿或語意修正。
- 本機輸出 4 個 segments，較適合逐行校稿。

## Groq 雲端 STT 整合

Groq 路線原本存在於 `video-processing-automation` 的 `transcribe_groq.py`，用途是影片字幕 JSON/SRT。這次整合時不要直接把 video-processing 的字幕流程搬進來，而是新增 `audio-to-md` 專用腳本：

```text
scripts/audio_to_md_groq.py
```

這支腳本做三件事：

- 讀取 `GROQ_API_KEY` 或 `~/.codex/secrets/groq_api_key`。
- 上傳音訊/影片到 Groq OpenAI-compatible transcription endpoint。
- 直接輸出 audio-to-md 相同語意的 Markdown 骨架、Groq JSON 與 manifest。

Groq key 規則：

```text
~/.codex/secrets/groq_api_key
```

權限應為：

```text
600
```

不要把 key 寫進 repo、LazyPack、Obsidian、聊天、shell snapshot 或截圖。

Groq 執行指令：

```bash
python3 "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" \
  "$HOME/.codex/voxcpm2-voice-cloner/voices/<名字>/ref_voice.wav" \
  -o "<專案根目錄>/100_Todo/projects/<任務名>" \
  --language zh
```

輸出：

```text
ref_voice_groq_逐字稿知識庫.md
ref_voice_groq.json
ref_voice_groq_manifest.json
```

實測中先用 `video-processing-automation/scripts/transcribe_groq.py` 驗證 Groq STT 可用，得到：

```text
55 words / 1 segment / 14.0s
```

Groq 原始逐字：

```text
今天,我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試。我會保持自然語速、清楚發音,並完整朗讀與逐字稿相同的內容。
```

觀察：

- 直接輸出繁中。
- 正確辨識「清楚發音」。
- 標點接近可讀狀態。
- 短音檔只輸出 1 個 segment，逐段校稿顆粒較粗；長音檔可依 chunk 分段或後續再調整。

## 比較結果

測試逐字稿 ground truth：

```text
今天我正在錄製一段授權的參考聲音。這段錄音會用於本機語音合成測試，我會保持自然語速、清楚發音，並完整朗讀與逐字稿相同的內容。
```

比較：

| 項目 | 本機 Whisper | Groq |
| --- | --- | --- |
| 是否完整 | 完整 | 完整 |
| 簡繁 | 簡體 | 繁中 |
| 錯字 | 「清楚」誤成「清除」 | 正確 |
| 標點 | 幾乎無標點 | 有基本標點 |
| segments | 4 | 1 |
| 隱私 | 不上傳 | 會上傳到 Groq |
| API key | 不需要 | 需要 |

結論：

- 在這段 14 秒短中文乾淨錄音上，Groq 產出品質較優。
- 目前正式路由以 Groq 優先。
- Groq 無法使用或 local-only 時依序 fallback 到 WhisperX、faster-whisper、MacWhisper（2026-12-15 起；這段 14 秒錄音的比較是更早做的，當時只有 faster-whisper）。

## Phase 2 共用流程

不論 Phase 1 來自本機 Whisper 或 Groq，Markdown 產出後一律走同一套流程：

1. 不覆寫原始骨架，另存 `_校稿.md`。
2. 保留每個 `**[時間戳]**` 行。
3. 只做簡繁、確證錯字、標點、斷句、講者標示與專名查證留痕。
4. 補每段摘要與關鍵字。
5. 補全篇重點、待辦、金句。
6. 跑 `scripts/check_proofread.py <原稿> <校稿> --final`，它會檢查：
   - 校稿後時間戳行數 >= 原稿行數，也 >= 原稿 YAML `segments`（分檔時是該 part 的段數，不是 manifest 的全片總數）
   - 每個時間戳都還在、每個時間段都還在
   - 逐字主體字數 >= 原稿 x 0.95，任一時間段掉超過 10% 就 FAIL；字數＝漢字、假名、韓文字各一，其他文字一個單字一（2026-12-19 起；以前只算漢字，英文、日文稿被刪光也 PASS）；原稿 0 字時判 FAIL（無法驗證）
   - 校稿裡原稿沒有的時間戳行不算字數（仍列 DIFF）；每個時間戳最多算到原稿那一行的字數，同一行複製兩份補不回別行被刪的字
   - 原稿必須是 Phase 1 骨架（有 `**[時間戳]**` 行與 `## ⏱` 時間段），拿 manifest 或 `_長稿校稿說明.txt` 當原稿時結束碼 2
   - `--final` 時摘要與重點的佔位都已換掉，原稿每個要填的欄位（摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）都還在且有內容；沒有待辦寫「無」
7. `RESULT=PASS` 才算完成；`DIFF` 列出的增刪字要逐一確認是確證錯字或查證專名。

本次 Phase 2 測試另存：

```text
100_Todo/projects/<任務名>/ref_voice_逐字稿知識庫_校稿.md
```

自檢結果：

```text
raw timestamp lines: 4
edited timestamp lines: 4
manifest segments: 4
```

## 本機 faster-whisper 預設不帶前一段文字（2027-01-01）

`audio_to_md.py` 呼叫 faster-whisper 時預設傳 `condition_on_previous_text=False`（每個音訊視窗重新開始）；router 的
`--carry-context` 會帶到這一支，回到引擎原本的行為。原因與數字在 `video-processing-automation/references/audio-subtitle.md`
〈實測二：真人朗讀錄音〉：兩支真人朗讀各跑一次，帶前文漏掉一整段 30 秒（91 字）、同一個專有名詞 22 次全錯；不帶前文沒有漏段、
錯 7 次。WhisperX 路線每段本來就各自解碼、Groq 路線在雲端，兩條都沒有這個設定，沒有被改到。舊的 `--fresh-context` 照收。

另外：在 WhisperX 的執行環境（`whisperx-python`）裡直接把檔案路徑交給 faster-whisper 會失敗（那個環境的 PyAV 不收
`metadata_errors` 參數）。正式的備援路線用的是 `audio-to-md-python`，不受影響（2027-01-01 兩個環境各試過一次）；
`audio_to_md.py` 與 `transcribe_local.py` 遇到這個錯時會改用 ffmpeg 先解成聲音陣列再聽寫，所以被別的環境呼叫也跑得動。

## LazyPack Python 內嵌方式

`lazy-pack/33-Audio-to-Markdown-Skill-安裝.md` 必須內嵌完整 skill package，讓其他人只靠 LazyPack repo 就能安裝：

內容就是上方〈必要檔案〉整個資料夾（由 `sync-lazypack-embeds.py` 依技能資料夾自動產生，不手動挑檔）。

內嵌使用 Bash heredoc：

```bash
mkdir -p "{{SYNC_ROOT}}/skills/audio-to-md/scripts"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY'
# Python source here
AGENT_LAZYPACK_AUDIO_TO_MD_GROQ_PY
```

踩坑：

- 新增腳本（例如 `audio_to_md_groq.py`、`audio_to_md_macwhisper.py`、`audio_to_md_split.py`、`check_proofread.py`）後，若只更新全域 skill、不重建 LazyPack Item 33，第二台電腦安裝時會缺檔；`audio_to_md_split.py` 缺了每條路線都會 import 失敗。
- Groq 是 cloud route，不能把 API key 寫進 LazyPack；LazyPack 只能寫 key 檔路徑與權限規則。
- 若 top-level 文件中的 shell example 用反斜線續行，產生器字串要避免 Python 把反斜線吃掉；可用獨立 fenced code block 直接寫多行。
- `audio_to_md.py` 內部的模型、beam size、chunk size 是本機 fallback 的技術預設；不要與 Groq-first 的引擎優先序混淆。

## 主要踩坑與固定規則

### 1. Groq 是正式轉錄預設

使用者／專案已有雲端上傳同意且 key 可用時，直接使用 Groq，不需每次重問。

### 2. WhisperX 是第一 fallback，faster-whisper 第二，MacWhisper 最後

Groq 缺 key、驗證失敗、API／網路／額度／模型／上傳失敗，或素材要求 local-only 時，立即改用 WhisperX；WhisperX 沒裝、對齊模型沒有這個語言或轉錄失敗時再改 faster-whisper（router 印 `fallback=faster-whisper reason=whisperx-…`）；faster-whisper 也失敗時改 MacWhisper（`fallback=macwhisper reason=faster-whisper-exit-N`），MacWhisper 也不行就印 `engine_failed=macwhisper reason=…` 結束。若從未取得雲端上傳同意，第一次使用 Groq 前先確認；拒絕時也直接走本機。2026-12-15 的實測與順序調整見 video-processing-automation 的 `references/stt-route-guide.md`。

### 3. 產出文字後流程完全相同

不要因為 Groq 來源來自 `video-processing-automation`，就把後續改成 SRT 清理、影片字幕燒錄或影片上架流程。`audio-to-md` 的後處理永遠是 Markdown 逐字稿知識庫流程。

### 4. Desktop / Web 沙箱不是本機轉錄位置

若使用者在任一 Agent Desktop／網頁／沙箱上傳影音檔，不代表當前環境可以下載 Whisper 模型或執行本機 runtime。除非當前 Codex、Claude 或 AntiGravity 環境可使用本機終端且有外網，否則本機 Whisper 應由使用者電腦上的 launcher 執行。

### 5. Groq 大檔案需要壓縮或切段

Groq 上傳有大小限制，也只收 flac、mp3、mp4、mpeg、mpga、m4a、ogg、wav、webm。`audio_to_md_groq.py` 在超過安全大小（24 MB）或格式不在清單時，先用 ffmpeg 轉成 16kHz mono 32kbps mp3 再上傳（2026-11-29 起；之前 mov、aiff 這類會原樣上傳、被拒絕後才改走本機，等於白傳一次）；暫存 mp3 不論成功失敗都會刪。壓縮後仍太大時，要手動切段。key 檔是空的時不上傳，直接改走本機。

### 6. Groq segments 可能比本機少

短檔 Groq 可能回傳 1 個 segment，但 word-level JSON 仍可完整。比較品質時不要只看 segment 數；要同時看完整性、錯字、標點、簡繁和可校稿性。

### 7. 本機 Whisper 可能輸出簡體或常見同音錯字

這是 Phase 2 需要處理的正常情況。素材是 local-only 而走本機時，不要為了追求完美而改用 Groq；交給 Phase 2 校稿修正。

### 8. 常駐同意檔會讓所有素材預設上傳

安裝時回答 y 會建立 `cloud-upload-approved`，之後 auto 與拖檔啟動器都會先上傳 Groq。不能上傳的素材一律加 `--local-only`（只跑本機，無視同意檔與 `--allow-cloud`）。

### 9. bash 3.2 會把緊接在變數後的中文吃進變數名

macOS 內建 `/bin/bash` 是 3.2，`"$PY，"` 這種寫法會把全形標點的位元組當成變數名的一部分，印出亂碼或空字串。腳本裡變數後面緊接中文時一律寫 `${PY}`。

## 安裝後驗證清單

```bash
S="{{SYNC_ROOT}}/skills/audio-to-md"
for f in SKILL.md references/usage-guide.md references/execution-notes.md references/note-modes.md \
         scripts/audio_to_md_auto.py scripts/audio_to_md_groq.py scripts/audio_to_md_whisperx.py scripts/audio_to_md.py \
         scripts/audio_to_md_macwhisper.py scripts/audio_to_md_split.py scripts/check_proofread.py scripts/audio_notes.py; do
  test -f "$S/$f" || echo "缺 $f"
done
test -x "$S/scripts/transcribe.command" || echo "transcribe.command 沒有執行權限（chmod +x）"
(cd "$S" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests)
~/.codex/audio-to-md/audio-to-md --help
```

Groq route 驗證前先確認：

```bash
test -f ~/.codex/secrets/groq_api_key
stat -f '%Sp %N' ~/.codex/secrets/groq_api_key
```

權限應為 `-rw-------`。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_EXECUTION_NOTES_MD_F65D5054D2

# audio-to-md/references/note-modes.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/note-modes.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/note-modes.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_NOTE_MODES_MD_A773CB16C0'
# 兩個整理模式：語音備忘、精華筆記

逐字稿知識庫（Phase 1 骨架＋Phase 2 校稿）是完整保存用的。這兩個模式是另外兩種成品，轉錄照樣走原本的引擎順序與 `--speakers` 規則，不多一個引擎。程式只管三件事：入口、骨架、檢查；「整理」由當前 Agent 照骨架裡的規則寫。

| | 語音備忘 | 精華筆記 |
| :-- | :-- | :-- |
| 適合 | 幾十秒到幾分鐘的口述：交辦、提醒、想到的事 | 錄影、直播、課程、長會議 |
| 成品 | `<名稱>_語音備忘.md`：待辦條列＋不確定的詞＋原始逐字稿 | `<名稱>_精華筆記.md`：依主題的重點（附時間點）＋更正 |
| 逐字稿 | 原樣附在筆記最後一節 | 不併入（太長），原檔留著，筆記列出檔名 |

## 指令

```bash
N="{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py"
python3 "$N" memo <逐字稿或音檔> [-o <資料夾>]
python3 "$N" highlights <逐字稿…或音檔> [-o <資料夾>]
python3 "$N" check <筆記.md>
```

- 輸入是音檔或影片：程式先呼叫 `audio_to_md_auto.py` 轉錄，再用它產生的骨架。能不能上傳照 router 原本的規則；素材不能上傳就加 `--local-only`。其他要給 router 的參數放在 `--` 後面，例如 `memo 口述.m4a --local-only -- --language zh`。
- 輸入已經是逐字稿：Phase 1 骨架、`_校稿.md`、SRT，或一行一句的純文字都可以。精華筆記建議用校過的那一份（錯字少）；它一定要有時間戳。
- 筆記檔已經存在時不覆寫；確定要重建加 `--force`，舊的會改名留著。
- `check` 的結果最後一行是 `RESULT=PASS` 或 `RESULT=FAIL`（結束代碼 0／1）；看到 PASS 才交付。

骨架的整理規則寫在引言裡，引言不會出現和節標題一樣的字樣（用腳本找「## 更正」「## 主題：」只會找到真正的那一節）。
逐字稿含簡體字時（聽寫引擎輸出的）建骨架會印有幾行，筆記一律寫成繁體；語音備忘的「原始逐字稿」那一節照原樣留著。要一份繁體的底稿時用 `audio_notes.py traditional <逐字稿>`：只轉看得出是簡體的行、另存 `<原檔名>_繁體`、原檔不動（要 OpenCC，用 `python-tools-python` 跑；只換字不換用語，轉完照常校稿）。預設不自動轉，因為本來就是繁體的字也可能被換掉。
輸入是音檔而沒有給 `--prompt` 時，建完骨架會提醒一句：主題詞、人名被聽成同音字時，用 `-- --prompt "<主題詞與人名>"` 重轉。

建骨架時會拿逐字稿查聽錯詞表（`{{SYNC_ROOT}}/knowledge/聽錯詞表.md`，程式是 `voice-input-normalization/scripts/mishear_terms.py`），命中的列在筆記的「聽錯詞表命中」一節。那支程式或那張表不在時印一行說明、照常建骨架。

## 語音備忘怎麼整理

1. 只整理口述裡真的講到的事，不補沒講的動作、對象或期限。
2. 待辦每項一行：`- [ ] 動作（對象：誰；期限：什麼時候）`。沒講對象或期限就省略那一項；完全沒有待辦寫「無」。
3. 聽不準的詞不猜：在待辦裡寫成 `〔？聽到的字〕`，並在「不確定的詞」列出它與時間點，交付時請使用者確認。
4. 聽錯詞表有的照表改；表裡標「只提示」或有多種可能的，看前後文，拿不準照第 3 點標。
5. 「原始逐字稿」那一節不動，留作對照。

`check` 會查：佔位文字都換掉；待辦每項一行或寫「無」；待辦有 `〔？…〕` 時「不確定的詞」不能是「無」；原始逐字稿那一節和來源逐行相同；來源逐字稿還在。

## 精華筆記怎麼整理

1. 依主題重排，不是照時間抄：同一件事在錄影裡分散在幾處講的，收在同一個 `## 主題：<名稱>` 底下。
2. 每一條重點附原始時間點，寫成 `[MM:SS]`（一小時以上是 `[HH:MM:SS]`），要和逐字稿某一行的時間戳一模一樣；一條重點來自幾處就列幾個。
3. 講者口誤、講錯後自己更正的，不直接改成對的混進重點：在 `## 更正` 另列，格式 `- [時間點] 原本說「…」→ 更正為「…」（[更正的時間點]）`。沒有更正寫「無」。重點裡用更正後的說法，並指到更正那一筆的時間點。
4. 只寫講者真的講到的；聽不準的詞標 `〔？聽到的字〕`。
5. 原始逐字稿留著不動；這份筆記不取代逐字稿知識庫。

`check` 會查：至少一個 `## 主題：`；每個主題至少一個時間點；筆記裡每一個時間點都真的是來源逐字稿某一行的時間戳；寫法看不懂的時間點（`[0:5]`、`[1:2:3]`、秒數 60 以上）另外報出來、不會略過（`[122:03]` 這種超過 59 分鐘的寫法看得懂）；長錄影的 part 檔要給齊，少一個就不建骨架、檢查也不過；`## 更正` 有填，每一筆都帶時間點；來源逐字稿還在。只提醒不擋的：某一條重點沒帶時間點；各主題的時間點完全照先後排列（可能只是照時間抄了一遍）；來源逐字稿在骨架建立之後改過。

### 長錄影：一次讀一個 part

超過 35 分鐘的錄影，Phase 1 會拆成約 18 分鐘一個的 part 檔（`SKILL.md`〈長稿自動拆檔〉）。精華筆記沿用同一套隔離：

1. 把所有 part 一起交給 `highlights`（順序不拘，程式照 part 編號排）。骨架多一節「分段索引」，每個 part 一小段。
2. 一次只讀一個 part，在它的索引小段記下這個 part 講到的主題與時間點，寫完才讀下一個。不要一次把幾個 part 讀進同一輪。
3. 全部 part 的索引都寫完，才依索引合併成 `## 主題：`：同一個主題跨 part 出現的併在一起，時間點照抄。
4. 合併時要回頭確認某一句，就只開那一個 part 找那個時間點。
5. 「分段索引」可以留著當目錄，也可以整節刪掉；留著的話裡面的時間點一樣會被核對。

## 三個 Agent

共用步驟就是上面的指令，Codex、Claude、AntiGravity 都用終端機跑同一支程式、看同一行 `RESULT=`。沒有終端機的介面：請使用者在自己的電腦跑 `memo` 或 `highlights` 建骨架，把筆記檔與逐字稿傳回來，Agent 照檔內規則整理，再請使用者跑 `check`。

## 已知限制

- 「依主題重排」程式判斷不了，只能在時間點完全照先後時提醒；主題切得好不好要人看。
- 時間點只核對「逐字稿裡有這個時間戳」，不核對那一行的內容是不是這條重點講的事。
- 語音備忘的對象、期限是 Agent 讀出來的，程式不驗證內容對不對；所以原始逐字稿要附著。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_NOTE_MODES_MD_A773CB16C0

# audio-to-md/references/usage-guide.md
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md" <<'AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC'
# audio-to-md 參考：Phase 2 做法（Codex、Claude、AntiGravity 共用）

## 骨架從哪裡來

帶時間戳的骨架 `*_逐字稿知識庫.md` 可能出自 Groq Whisper，也可能出自本機 WhisperX、faster-whisper 或 MacWhisper。

- 正式的 Phase 1 固定先試 Groq。Groq 沒有金鑰、金鑰驗證不過，或是 API、網路、額度、模型、上傳任何一環出錯，就馬上改用本機 WhisperX，再不行 faster-whisper，最後 MacWhisper。
- 用 Groq 代表音檔會上傳。使用者或專案還沒同意過的話，第一次用之前問一次。
- 素材不能上傳時，Phase 1 一定要加 `--local-only`：只跑本機，常駐同意檔也不看。

不管骨架是哪個引擎產生的，拿到 Markdown 之後的 Phase 2 都一樣。當前的 Codex、Claude 或 AntiGravity 要做下面三件事。

## 一、校稿（分兩層，最重要）

### 第一層：把語句校順

每一行時間戳都逐字處理：

- 簡體換成繁體（台灣用語）。
- 改掉 Whisper 聽錯的字、補標點、合理斷句。斷句只能在同一行 `**[時間戳]**` 裡加標點或換行：每一行時間戳都要留著，不合併，也不把字搬到別行（完整規則在 `SKILL.md`〈Step 3〉）。
- 多人對話時：Phase 1 加了 `--speakers on`（或 `auto` 探測到多人）的骨架，每行已經有「**說話者 A**：」這類代號，校稿時依內容換成真名或保留代號，不刪、不搬到別行；骨架沒有講者時（Groq、faster-whisper、MacWhisper，或沒加旗標），才依語氣和內容自己標（例如 **講者A：**、**講者B：**）。講者標示不算進 `check_proofread.py` 的字數，代號換成真名不會被當成刪字。
- 能做的就只有上面這些。**不准**改動原意，也不准替講者加話；聽不清楚就標「（聽不清）」，**絕對不要自己編**。

### 第二層：查證專有名詞

第一層抓不到一種錯：讀起來很通順，事實卻不對的專有名詞，例如 企業重心→勤業眾信、串上閒絲→川上賢司、鬼舞者→鬼武者、Tina Selig→Seelig。

會這樣是語音辨識的機率特性造成的：少見的人名、機構或譯名，根本不在模型的候選字裡，機率就集中到發音相近的常見詞上，而且模型對它很有把握（avg_logprob 看起來很正常）。換句話說，**模型不是猶豫，而是很有自信地選錯**，所以光靠語感或信心分數都抓不出來。

挑候選時看這個詞在句子裡扮演的角色，跟信心分數無關：

- 當主詞，而且後面接的是要有人去做的動作；
- 後面跟著身分或類別詞（XX 教授・公司・遊戲・書）；
- 前面有「叫做」「就是」把它帶出來；
- 你自己也不確定真的存在的人名、地名、品牌、書名、機構；
- 標了 🔸 的片段，優先看。

候選通常有 5 到 20 個，逐一用 **WebSearch 查**：

- 查到更可信的寫法就改，並留下紀錄，例如 `（查證：原「企業重心」→「勤業眾信」）`；
- 查不到就保留原字，加註 `⚠️ 專名待查證`；
- 沒有 WebSearch 可用，就全部加註 `⚠️ 專名待查證`，不要憑感覺改。

**每一處修改都要有外部依據，而且留下紀錄。** 這是把規則講得更精確，不是放寬：使用者隨時看得到改了什麼、為什麼改。

🔸 代表 Phase 1 對這一段比較沒把握（avg_logprob 偏低），請先檢查。上一行有 `<!-- 🔸 理由 -->` 的是另一種：可能沒人講、是聽寫編的，照 `SKILL.md`〈Step 3〉的做法回聽，不刪字。

## 二、段落摘要

每個 `## ⏱ 時間段` 底下的「段落摘要」欄：寫 2 到 3 句這一段的重點，再列 4 到 8 個方便搜尋的關鍵字。

## 三、全篇重點

文末的「重點 / 待辦 / 金句」欄：3 到 5 個重點、待辦或行動項目（沒有就寫「無」），以及 1 到 3 句值得摘錄的話。`check_proofread.py --final` 會擋下還留著佔位文字、或被整欄刪掉的欄位。

## 共同規則

- 引擎怎麼選只影響 Phase 1；文字產出之後，不要轉去用 video-processing 的字幕流程。
- 正式轉錄先用 Groq；Groq 不能用，或素材規定只能留在本機，就自動改用本機 WhisperX，再不行 faster-whisper，最後 MacWhisper。只有在還沒取得雲端上傳同意時，才需要在第一次使用前確認。
- 只替換佔位文字；時間戳、時間段標題和 frontmatter 都不動。
- 長逐字稿分段處理，可以分好幾輪；每做完一段就跑 `scripts/check_proofread.py <原稿> <校稿>`，回報那一段的四個數字。交付前加 `--final` 再跑一次，看到 `RESULT=PASS` 才算完成。字數算的是漢字、假名、韓文字（各算一個）加上英文等外文單字（一個單字算一個），英文或日文稿一樣會擋；每個時間戳最多只算到原稿那一行的字數，複製一行、新增時間戳都補不回別處被刪的字。
- 一律用繁體中文（台灣用語）。
- 校稿是需要判斷、但只花少量 token 的工作；最耗時的轉錄已經由先試 Groq 的 auto router 做完，Groq 不能用時才由本機 WhisperX（再來 faster-whisper、MacWhisper）接手。

## 比較兩個引擎時看什麼

同一個音檔要比較本機 Whisper 和 Groq 時，依序看：

- **完整**：有沒有漏字、多字，或吃掉語助詞、時間戳行。
- **正確**：有沒有同音錯字、簡繁錯誤、專有名詞寫錯。
- **好讀**：標點、斷句、繁體輸出是不是已經接近可以直接校稿。
- **時間戳**：segments 切得夠不夠細，適不適合之後逐段校稿。
- **隱私與費用**：能不能接受上傳到雲端、API key 的管理與服務費用。

本人 14 秒的參考錄音 `ref_voice.wav` 實測：本機 Whisper 沒有漏字，但輸出簡體，還把「清楚發音」聽成「清除發音」；Groq 直接輸出繁體，「清楚發音」也辨識正確。所以正式路線是先 Groq，本機備援依序是 WhisperX、faster-whisper、MacWhisper（2026-12-15 起；WhisperX 在 33 分鐘真人影片的字錯率 5.1%，faster-whisper 7.9%）。
AGENT_LAZYPACK_AUDIO_TO_MD_REFERENCES_USAGE_GUIDE_MD_08E0917ECC

# audio-to-md/scripts/audio_md_gui.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_BAT_F53D68997F'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpyZW0gYXVkaW8tdG8tbWQgZmlsZS1waWNrZXIgd2luZG93IChXaW5kb3dzKS4g
RG91YmxlLWNsaWNrIHRvIG9wZW4gaXQuDQpyZW0gUHVyZSBBU0NJSSBvbiBwdXJwb3NlOiBhIHpo
LVRXIGNvbnNvbGUgcmVhZHMgLmJhdCBmaWxlcyBhcyBCaWc1LCBhbmQNCnJlbSBtdWx0aWJ5dGUg
dGV4dCB3b3VsZCBkZXN5bmMgdGhlIGxpbmUgcGFyc2luZy4gVGhlIHdpbmRvdyBzaG93cyB0aGUg
Q2hpbmVzZS4NCnNldGxvY2FsIEVuYWJsZUV4dGVuc2lvbnMNCnNldCAiR1VJPSV+ZHAwYXVkaW9f
bWRfZ3VpLnB5Ig0Kc2V0ICJQWVc9JVVTRVJQUk9GSUxFJVwuYXVkaW8tdG8tbWRcdmVudlxTY3Jp
cHRzXHB5dGhvbncuZXhlIg0KDQppZiBub3QgZXhpc3QgIiVHVUklIiBnb3RvIG5vX2d1aQ0KaWYg
bm90IGV4aXN0ICIlUFlXJSIgZ290byB0cnlfbGF1bmNoZXINCnN0YXJ0ICIiICIlUFlXJSIgIiVH
VUklIg0KZXhpdCAvYiAwDQoNCjp0cnlfbGF1bmNoZXINCnJlbSBObyBlbmdpbmUgdmVudiB5ZXQ6
IGFueSBQeXRob24gZnJvbSBweXRob24ub3JnIGhhcyBUaywgc28gdGhlIHdpbmRvdyBjYW4NCnJl
bSBzdGlsbCBvcGVuIGFuZCB0ZWxsIHRoZSB1c2VyIHRvIHJ1biBpbnN0YWxsLmJhdC4NCndoZXJl
IHB5dyA+bnVsIDI+bnVsDQppZiBlcnJvcmxldmVsIDEgZ290byBub19weXRob24NCnN0YXJ0ICIi
IHB5dyAtMyAiJUdVSSUiDQpleGl0IC9iIDANCg0KOm5vX3B5dGhvbg0KZWNobyBUaGUgYXVkaW8t
dG8tbWQgZW5naW5lIGlzIG5vdCBpbnN0YWxsZWQgeWV0Lg0KZWNobyBSdW4gaW5zdGFsbC5iYXQg
aW4gdGhpcyBmb2xkZXIgb25jZSwgdGhlbiBvcGVuIHRoaXMgZmlsZSBhZ2Fpbi4NCnBhdXNlDQpl
eGl0IC9iIDENCg0KOm5vX2d1aQ0KZWNobyBhdWRpb19tZF9ndWkucHkgaXMgbWlzc2luZyBuZXh0
IHRvIHRoaXMgZmlsZTogJX5kcDANCnBhdXNlDQpleGl0IC9iIDENCg=="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_BAT_F53D68997F

# audio-to-md/scripts/audio_md_gui.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_COMMAND_50DE6E36A0'
#!/bin/bash
# audio-to-md file-picker window (macOS). Double-click to open it.
#
# ASCII-only on purpose; the window itself shows the Chinese text. The window
# only needs a Python with Tk (transcription itself runs in the engine venv).
# One that also has tkinterdnd2 (install.sh puts it in the engine venv, or in a
# small gui-venv when the engine's Python has no Tk) lets files be dragged in.
HERE="$(cd "$(dirname "$0")" && pwd)"
GUI="$HERE/audio_md_gui.py"

pick_python() {
    # First pass wants Tk plus tkinterdnd2 (drag and drop); second pass settles for Tk alone.
    local candidates=("$HOME/.codex/audio-to-md/gui-venv/bin/python3" "$HOME/.codex/audio-to-md/venv/bin/python3")
    if command -v uv >/dev/null 2>&1; then
        candidates+=("$(uv python find 3.12 2>/dev/null)")
    fi
    candidates+=("$HOME/.local/share/agent-tools/python-tools/bin/python-tools-python" "/usr/bin/python3")
    local probe py
    for probe in 'import tkinter, tkinterdnd2' 'import tkinter'; do
        for py in "${candidates[@]}"; do
            if [ -n "$py" ] && [ -x "$py" ] && "$py" -c "$probe" >/dev/null 2>&1; then
                echo "$py"
                return 0
            fi
        done
    done
    return 1
}

if [ ! -f "$GUI" ]; then
    echo "audio_md_gui.py is missing next to this launcher: $HERE"
    read -r -p "Press Enter to close..." _
    exit 1
fi
if ! PY="$(pick_python)"; then
    echo "No Python with Tk was found. Install uv (brew install uv) or Python from python.org, then try again."
    read -r -p "Press Enter to close..." _
    exit 1
fi

# The window runs on its own; this Terminal window can be closed.
"$PY" "$GUI" >/dev/null 2>&1 &
disown
exit 0
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_COMMAND_50DE6E36A0
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.command"

# audio-to-md/scripts/audio_md_gui.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_md_gui.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_PY_7811D7A100'
#!/usr/bin/env python3
"""audio-to-md 選檔視窗：選好錄音或影片，按一下就跑第一階段轉錄。

視窗只決定「轉哪些檔、能不能上傳雲端、輸出放哪」，轉錄一律交給同資料夾的
audio_to_md_auto.py（和命令列 `audio-to-md` 同一條路，Groq 優先、失敗依序改本機 WhisperX、faster-whisper、
MacWhisper；勾「兩人以上的對話」時不經 Groq，直接用 WhisperX 標出說話者）。
校稿、段落摘要與全篇重點仍然交給 Codex、Claude 或 AntiGravity。

視窗本身只用標準函式庫（tkinter），可以用任何帶 Tk 的 Python 開；
真正轉錄時用本機引擎 venv 裡的 Python，所以引擎的 venv 不必帶 Tk。

按「停止」會結束 router 和它叫起來的所有子程序（上傳 Groq、WhisperX 轉錄），不會停了視窗、背景還在上傳或寫檔。
轉錄中直接關掉視窗（或按 Cmd-Q）也一樣：先停掉 router 整個程序群組，再關視窗。
這台電腦沒有 WhisperX，或找不到 Hugging Face token（只看環境變數有沒有設、token 檔在不在，不讀內容）時，
「兩人以上的對話」那格會停用並說明原因。

不開視窗的用法（給 Agent 與測試）：
  audio_md_gui.py --check                印出直譯器、Tk、本機引擎（含 WhisperX、MacWhisper）與雲端同意狀態
  audio_md_gui.py --plan [選項] 檔案…     只印出會執行的指令，不轉錄、不上傳
"""
from __future__ import annotations  # lets 3.9 (the macOS system Python) read the hints

import os
import sys
import queue
import shlex
import signal
import argparse
import threading
import subprocess
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUTER = HERE / "audio_to_md_auto.py"
sys.path.insert(0, str(HERE))

try:  # standard-library module shared by both transcription routes
    from audio_to_md_split import MEDIA_AUDIO, MEDIA_VIDEO
except Exception:  # pragma: no cover - an older Python may not parse it; keep the same lists
    MEDIA_AUDIO = frozenset({".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"})
    MEDIA_VIDEO = frozenset({".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"})
MEDIA = set(MEDIA_AUDIO) | set(MEDIA_VIDEO)

LANGUAGES = (("auto", "自動偵測"), ("zh", "中文"), ("en", "英文"), ("ja", "日文"))
NEXT_STEP = ("第一階段完成。下一步：把 *_逐字稿知識庫.md 交給 Codex、Claude 或 AntiGravity，"
             "請它校稿（逐字保留、不要摘要）並補段落摘要與全篇重點。")


def runtime_python() -> str | None:
    """The engine venv's Python (it has faster-whisper); None when the engine is not installed."""
    for candidate in (Path.home() / ".codex" / "audio-to-md" / "venv" / "bin" / "python3",
                      Path.home() / ".audio-to-md" / "venv" / "Scripts" / "python.exe"):
        if candidate.is_file():
            return str(candidate)
    return None


def whisperx_status() -> tuple:
    """(能不能用, 說明)：WhisperX 要有共用 runtime whisperx-python，也要有 video-processing-automation 的
    transcribe_whisperx.py；判斷方式和 audio_to_md_whisperx.py 實際找的位置相同。"""
    try:
        import audio_to_md_whisperx as wx
    except Exception as exc:  # noqa: BLE001 - an old copy without the WhisperX route
        return False, f"讀不到 audio_to_md_whisperx.py（{type(exc).__name__}）"
    runtime = wx.find_whisperx_python()
    if runtime is None:
        return False, "找不到 whisperx-python（用 video-processing-automation/scripts/install_whisperx.sh 安裝）"
    if not wx.SHARED_SCRIPT.is_file():
        return False, f"找不到共用腳本 {wx.SHARED_SCRIPT.name}（要有 video-processing-automation 技能）"
    return True, runtime


def macwhisper_status() -> tuple:
    """(能不能用, 說明)：和 audio_to_md_macwhisper.py 轉錄前、install.sh 最後檢查用的是同一個 availability()。"""
    try:
        import audio_to_md_macwhisper as mw
        ok, note = mw.availability()[:2]
    except Exception as exc:  # noqa: BLE001
        return False, f"檢查失敗（{type(exc).__name__}）"
    return ok, note


HF_TOKEN_FILE = Path.home() / ".codex" / "secrets" / "huggingface_api_key"


def hf_token_present() -> bool:
    """有沒有 Hugging Face token：只看環境變數 HF_TOKEN 有沒有設、token 檔在不在而且不是空檔，不讀檔案內容。
    和共用 transcribe_whisperx.py 找 token 的兩個地方相同。"""
    if os.environ.get("HF_TOKEN", "").strip():
        return True
    try:
        return HF_TOKEN_FILE.is_file() and HF_TOKEN_FILE.stat().st_size > 0
    except OSError:
        return False


def speakers_status() -> tuple:
    """(能不能分辨說話者, 說明)：要有 WhisperX，也要有 Hugging Face token。"""
    ok, note = whisperx_status()
    if not ok:
        return False, note
    if not hf_token_present():
        return False, f"找不到 Hugging Face token（設環境變數 HF_TOKEN 或建立 {HF_TOKEN_FILE}）"
    return True, note


def speakers_option(available: bool, note: str) -> tuple:
    """「兩人以上的對話」那格的狀態與說明：WhisperX 或 token 不能用時停用，並告訴使用者多人錄音不想上傳時怎麼勾。"""
    if available:
        return "normal", ""
    return "disabled", (f"「兩人以上的對話」不能勾：本機 WhisperX 分辨說話者現在不能用（{note}）。"
                        "多人錄音不想上傳的話，請勾上面的「只用本機」。")


def cloud_consent() -> bool:
    """Same standing-consent sources the router reads (env var or consent file)."""
    if os.environ.get("AUDIO_TO_MD_ALLOW_CLOUD", "").lower() in {"1", "true", "yes"}:
        return True
    return any(p.is_file() for p in (Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
                                     Path.home() / ".audio-to-md" / "cloud-upload-approved"))


@dataclass
class Options:
    local_only: bool = False
    allow_cloud_once: bool = False
    language: str = "auto"
    out_dir: str = ""        # empty: write beside each recording
    speakers: bool = False   # two or more speakers: WhisperX labels them, Groq is skipped


@dataclass
class Job:
    source: Path
    argv: list
    result_dir: Path


def media_in(folder: Path) -> list:
    """Recordings directly inside a folder (not its subfolders), sorted by name."""
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in MEDIA
                  and not p.name.startswith("."))


def plan_jobs(sources: list, opts: Options, python: str | None = None) -> tuple[list, list]:
    """Turn chosen files into router commands; returns (jobs, skipped messages)."""
    python = python or runtime_python() or sys.executable
    jobs: list[Job] = []
    skipped: list[str] = []
    for raw in sources:
        src = Path(raw).expanduser()
        if not src.is_file():
            skipped.append(f"找不到：{src}")
            continue
        if src.suffix.lower() not in MEDIA:
            skipped.append(f"略過 {src.name}：不是支援的音訊或影片格式")
            continue
        result = Path(opts.out_dir) if opts.out_dir else src.parent
        argv = [python, str(ROUTER), str(src), "-o", str(result)]
        if opts.local_only:
            argv.append("--local-only")
        elif opts.allow_cloud_once and not opts.speakers:
            argv.append("--allow-cloud")
        if opts.speakers:
            argv += ["--speakers", "on"]   # the router never sends these to Groq
        if opts.language != "auto":
            argv += ["--language", opts.language]
        jobs.append(Job(src, argv, result))
    return jobs, skipped


def group_options() -> dict:
    """Start the router in its own process group, so 停止 can end it together with everything it started."""
    if os.name == "nt":
        return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    return {"start_new_session": True}


def stop_process(proc, grace: float = 5.0) -> None:
    """Stop the router and every process it started (a Groq upload, a WhisperX run).

    Stopping only the router used to leave its child running: the upload or transcription went on and still
    wrote its files while the window said the job had failed."""
    if proc is None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return
    try:
        proc.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        pass
    try:  # whatever ignored SIGTERM, including children left behind after the router itself ended
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def run_jobs(jobs: list, emit, stop: threading.Event | None = None) -> list:
    """Run each job in turn, sending output lines to emit(text). Returns (job, exit code, engine) triples."""
    stop = stop or threading.Event()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    outcome = []
    for number, job in enumerate(jobs, 1):
        if stop.is_set():
            break
        emit(f"\n▶ ({number}/{len(jobs)}) {job.source.name}\n")
        proc = subprocess.Popen(job.argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace", env=env, **group_options())
        run_jobs.current = proc
        if stop.is_set():   # 停止或關視窗剛好發生在開始這個檔的時候：還沒輸出任何一行就先停掉
            stop_process(proc)
        engine = ""
        for line in proc.stdout:
            if line.startswith("engine_used="):
                engine = line.strip().split("=", 1)[1]
            emit(line)
            if stop.is_set():
                stop_process(proc)
                break
        code = proc.wait()
        proc.stdout.close()
        outcome.append((job, code, engine))
        label = {"groq": "Groq 雲端", "whisperx": "本機 WhisperX", "faster-whisper": "本機 faster-whisper",
                 "macwhisper": "本機 MacWhisper"}.get(engine, engine or "未知引擎")
        emit(f"   ✅ 完成（{label}）\n" if code == 0 else f"   ❌ 沒有成功（結束代碼 {code}）\n")
    run_jobs.current = None
    return outcome


run_jobs.current = None


def shutdown_running(stop: threading.Event, worker: threading.Thread | None = None, wait: float = 10.0) -> None:
    """關視窗、Cmd-Q 或 mainloop 因任何原因結束時呼叫：停掉正在跑的 router 和它叫起來的所有子程序。

    router 跑在自己的工作階段（start_new_session）裡，視窗程序結束時不會跟著結束；以前直接關視窗，
    背景照樣把錄音上傳到 Groq、寫出檔案（第二輪審查第 4 條）。這裡先設 stop、停掉目前的程序群組，
    再等背景執行緒收尾，最後再停一次，免得剛好在關視窗那一刻開始的下一個檔漏掉。"""
    stop.set()
    stop_process(run_jobs.current)
    if worker is not None and worker.is_alive():
        worker.join(wait)
        stop_process(run_jobs.current)


def open_folder(folder: Path) -> None:
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(folder)])
    elif os.name == "nt":
        os.startfile(str(folder))  # type: ignore[attr-defined]
    else:
        subprocess.Popen(["xdg-open", str(folder)])


# ── window ──────────────────────────────────────────────────────────────────

def launch_window(preset: list | None = None, preset_local_only: bool = False,
                  auto_close_after_run: bool = False, preset_speakers: bool = False) -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD  # optional extra
        root = TkinterDnD.Tk()
    except Exception:
        DND_FILES = None
        root = tk.Tk()
    root.title("audio-to-md｜錄音與影片轉逐字稿")
    root.minsize(640, 560)

    chosen: list[Path] = []
    lines: queue.Queue = queue.Queue()
    stop = threading.Event()
    state = {"results": [], "exit": 0, "worker": None}
    engine_py = runtime_python()
    consent = cloud_consent()
    speakers_state, speakers_note = speakers_option(*speakers_status())

    local_only = tk.BooleanVar(value=preset_local_only)
    allow_once = tk.BooleanVar(value=False)
    speakers = tk.BooleanVar(value=preset_speakers)
    language = tk.StringVar(value="auto")
    where = tk.StringVar(value="beside")
    target = tk.StringVar(value="")
    status = tk.StringVar(value="選好要轉的錄音或影片，再按「開始轉錄」。")

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill="both", expand=True)

    box = ttk.LabelFrame(frame, text="1. 要轉的錄音或影片", padding=8)
    box.pack(fill="x")
    zone = None
    if DND_FILES:
        zone = tk.Label(box, text="把錄音、影片或資料夾拖到這裡放開", relief="groove", bd=2, pady=10, fg="#444")
        zone.pack(fill="x", pady=(0, 6))
    listing = tk.Listbox(box, height=5, selectmode="extended")
    listing.pack(fill="x")
    hint = "可以一次選好幾個檔；選資料夾會加入裡面所有的錄音與影片（不含子資料夾）。"
    if not DND_FILES:
        hint += "想用拖的：重新執行技能資料夾裡的安裝程式，會一起裝好拖拉功能。"
    ttk.Label(box, text=hint, foreground="#555", wraplength=600).pack(anchor="w", pady=(4, 0))
    row = ttk.Frame(box)
    row.pack(fill="x", pady=(6, 0))

    def refresh():
        listing.delete(0, "end")
        for item in chosen:
            listing.insert("end", f"{item.name}　—　{item.parent}")

    def add(paths) -> int:
        """Add recordings (a folder adds its top-level recordings); returns how many items were not recordings."""
        ignored = 0
        for p in paths:
            p = Path(p)
            for item in (media_in(p) if p.is_dir() else [p]):
                if item.suffix.lower() not in MEDIA:
                    ignored += 1
                elif item not in chosen:
                    chosen.append(item)
        refresh()
        return ignored

    patterns = " ".join(f"*{ext}" for ext in sorted(MEDIA))

    def pick_files():
        add(filedialog.askopenfilenames(title="選要轉錄的錄音或影片",
                                        filetypes=[("錄音與影片", patterns), ("所有檔案", "*")]))

    def pick_folder():
        name = filedialog.askdirectory(title="選一個放錄音或影片的資料夾")
        if name:
            add([name])

    def remove_selected():
        for index in reversed(listing.curselection()):
            del chosen[index]
        refresh()

    ttk.Button(row, text="選檔案…", command=pick_files).pack(side="left")
    ttk.Button(row, text="選資料夾…", command=pick_folder).pack(side="left", padx=6)
    ttk.Button(row, text="移除選取的", command=remove_selected).pack(side="left")
    def on_drop(event):
        """Dropped paths arrive as one Tcl list; braces protect names with spaces."""
        if str(start_btn["state"]) == "disabled" and engine_py is not None:
            status.set("正在轉錄，等這一批跑完再拖新的檔案進來。")
        else:
            before = len(chosen)
            ignored = add([p for p in root.tk.splitlist(event.data) if Path(p).exists()])
            gained = len(chosen) - before
            note = f"（略過 {ignored} 個不是錄音或影片的檔案）" if ignored else ""
            status.set(f"加入 {gained} 個錄音或影片{note}；選好選項後按「開始轉錄」。" if gained
                       else f"拖進來的不是支援的錄音或影片{note}。")
        return getattr(event, "action", None)

    root.picker_drop = on_drop  # lets tests feed a drop without a real drag

    cloud_box = ttk.LabelFrame(frame, text="2. 能不能上傳雲端", padding=8)
    cloud_box.pack(fill="x", pady=(10, 0))
    once = ttk.Checkbutton(cloud_box, text="這次同意上傳到 Groq 轉錄（比較快）", variable=allow_once)

    def sync_cloud(*_):
        once.configure(state="disabled" if (local_only.get() or speakers.get()) else "normal")

    ttk.Checkbutton(cloud_box, text="這些錄音不能上傳雲端，只用本機轉錄（學生、客戶、個資內容請勾）",
                    variable=local_only, command=sync_cloud).pack(anchor="w")
    speakers_box = ttk.Checkbutton(cloud_box, text="這是兩人以上的對話（訪談、會議）：用本機 WhisperX 標出說話者，不上傳 Groq",
                                   variable=speakers, command=sync_cloud)
    speakers_box.pack(anchor="w")
    if speakers_state == "disabled":
        # 用 --speakers 開視窗時保留勾選：router 會因為沒有 WhisperX 或 token 停下，不會改成上傳
        speakers_box.configure(state="disabled")
        ttk.Label(cloud_box, foreground="#a33", wraplength=600, text=speakers_note).pack(anchor="w")
    if consent:
        ttk.Label(cloud_box, foreground="#555", wraplength=600,
                  text="目前設定：已同意一般錄音先上傳 Groq，失敗才改本機。上面兩格都沒勾就會上傳。").pack(anchor="w")
    else:
        once.pack(anchor="w")
        ttk.Label(cloud_box, foreground="#555", wraplength=600,
                  text="目前設定：還沒有同意雲端上傳；兩格都不勾的話，一律用本機轉錄。").pack(anchor="w")
    sync_cloud()

    more = ttk.LabelFrame(frame, text="3. 語言與輸出位置", padding=8)
    more.pack(fill="x", pady=(10, 0))
    lang_row = ttk.Frame(more)
    lang_row.pack(fill="x")
    ttk.Label(lang_row, text="語言：").pack(side="left")
    for value, label in LANGUAGES:
        ttk.Radiobutton(lang_row, text=label, value=value, variable=language).pack(side="left", padx=(0, 8))
    ttk.Radiobutton(more, text="逐字稿放在原檔旁邊", value="beside", variable=where).pack(anchor="w")
    pick_row = ttk.Frame(more)
    pick_row.pack(fill="x")
    ttk.Radiobutton(pick_row, text="放到指定資料夾：", value="chosen", variable=where).pack(side="left")
    ttk.Label(pick_row, textvariable=target, foreground="#555").pack(side="left", fill="x", expand=True)

    def pick_target():
        name = filedialog.askdirectory(title="逐字稿要放在哪個資料夾")
        if name:
            target.set(name)
            where.set("chosen")

    ttk.Button(pick_row, text="選擇…", command=pick_target).pack(side="right")

    actions = ttk.Frame(frame)
    actions.pack(fill="x", pady=(10, 0))
    start_btn = ttk.Button(actions, text="開始轉錄")
    stop_btn = ttk.Button(actions, text="停止", state="disabled")
    open_btn = ttk.Button(actions, text="打開輸出資料夾", state="disabled")
    start_btn.pack(side="left")
    stop_btn.pack(side="left", padx=6)
    open_btn.pack(side="right")
    ttk.Label(frame, textvariable=status, wraplength=600).pack(anchor="w", pady=(8, 4))
    log = ScrolledText(frame, height=12, wrap="word", state="disabled")
    log.pack(fill="both", expand=True)
    if DND_FILES:
        try:  # drop anywhere useful: the zone, the list or the log
            for widget in (zone, listing, log):
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", on_drop)
        except Exception:  # tkdnd failed to load into this Tk: buttons still work
            pass

    def write(text):
        log.configure(state="normal")
        log.insert("end", text)
        log.see("end")
        log.configure(state="disabled")

    if engine_py is None:
        start_btn.configure(state="disabled")
        status.set("找不到本機轉錄引擎。請先執行技能資料夾裡的 install.sh（Windows 是 install.bat），再重新開這個視窗。")

    def pump():
        try:
            while True:
                item = lines.get_nowait()
                if isinstance(item, tuple):
                    finish(item[1])
                else:
                    write(item)
        except queue.Empty:
            pass
        root.after(100, pump)

    def start():
        if not chosen:
            messagebox.showinfo("audio-to-md", "還沒有選錄音或影片。")
            return
        if where.get() == "chosen" and not target.get():
            messagebox.showinfo("audio-to-md", "選了「放到指定資料夾」，請先按「選擇…」挑資料夾。")
            return
        opts = Options(local_only=local_only.get(), allow_cloud_once=allow_once.get(), language=language.get(),
                       out_dir=target.get() if where.get() == "chosen" else "", speakers=speakers.get())
        jobs, skipped = plan_jobs(list(chosen), opts, engine_py)
        for message in skipped:
            write(f"⚠️ {message}\n")
        if not jobs:
            status.set("沒有可以轉的檔案。")
            return
        stop.clear()
        start_btn.configure(state="disabled")
        stop_btn.configure(state="normal")
        open_btn.configure(state="disabled")
        if opts.speakers:
            route = "多人對話，本機 WhisperX 標出說話者"
        else:
            route = "只用本機" if opts.local_only else ("可上傳 Groq" if (consent or opts.allow_cloud_once) else "本機")
        status.set(f"轉錄中…（共 {len(jobs)} 個檔，{route}；第一次用本機會先下載約 1.5 GB 模型）")
        worker = threading.Thread(target=lambda: lines.put(("done", run_jobs(jobs, lines.put, stop))), daemon=True)
        state["worker"] = worker
        worker.start()

    def halt():
        stop.set()
        # 連 router 叫起來的上傳與轉錄一起停；在背景停，視窗不會卡住
        threading.Thread(target=stop_process, args=(run_jobs.current,), daemon=True).start()
        status.set("已要求停止：正在結束這個檔的轉錄或上傳…")

    def finish(results):
        state["results"] = results
        ok = sum(1 for _, code, _ in results if code == 0)
        bad = len(results) - ok
        state["exit"] = 1 if bad else 0
        start_btn.configure(state="normal")
        stop_btn.configure(state="disabled")
        if results:
            open_btn.configure(state="normal")
        if stop.is_set():
            status.set(f"已停止：完成 {ok} 個、沒成功 {bad} 個。")
        elif bad:
            status.set(f"完成 {ok} 個、沒成功 {bad} 個；原因在下方紀錄裡。")
        else:
            status.set(NEXT_STEP)
        write(f"\n— 結束：完成 {ok} 個、沒成功 {bad} 個 —\n")
        if auto_close_after_run:
            root.after(300, root.destroy)

    def open_results():
        seen = []
        for job, _, _ in state["results"]:
            if job.result_dir not in seen and job.result_dir.is_dir():
                seen.append(job.result_dir)
        for folder in seen[:3]:
            open_folder(folder)

    def on_close():
        """關視窗（紅色按鈕、Cmd-Q）：先停掉 router 整個程序群組，再關；轉錄中關窗不能讓背景繼續上傳或寫檔。"""
        try:
            root.withdraw()   # 先把視窗收起來，停止 router 最多要等幾秒
        except Exception:  # noqa: BLE001
            pass
        shutdown_running(stop, state["worker"])
        root.destroy()

    start_btn.configure(command=start)
    stop_btn.configure(command=halt)
    open_btn.configure(command=open_results)
    root.protocol("WM_DELETE_WINDOW", on_close)
    if sys.platform == "darwin":
        try:  # Cmd-Q 和選單的「結束」走這個指令，不經過 WM_DELETE_WINDOW
            root.createcommand("tk::mac::Quit", on_close)
        except Exception:  # noqa: BLE001
            pass
    root.after(100, pump)
    if preset:  # --demo: fill the list and press start without clicks
        add(preset)
        root.after(300, start)
    try:
        root.mainloop()
    finally:
        # 不論視窗怎麼結束（含 mainloop 出例外），都不留還在跑的 router
        shutdown_running(stop, state["worker"])
    return state["exit"]


# ── command line ────────────────────────────────────────────────────────────

def check() -> int:
    print(f"gui_python={sys.executable}")
    try:
        import tkinter
        print(f"tk={tkinter.TkVersion}")
    except Exception as exc:  # noqa: BLE001
        print(f"tk=missing ({exc})")
    try:
        import tkinterdnd2  # noqa: F401
        print("drag_and_drop=yes")
    except Exception:
        print("drag_and_drop=no (rerun install.sh / install.bat to add it)")
    print(f"engine_python={runtime_python() or 'missing (run install.sh / install.bat)'}")
    print(f"router={ROUTER} exists={ROUTER.is_file()}")
    for name, (ok, note) in (("whisperx", whisperx_status()), ("macwhisper", macwhisper_status())):
        print(f"{name}={'yes' if ok else 'no'} ({note})")
    print(f"hf_token={'yes' if hf_token_present() else 'no'} (only checks that it is set; the value is never read)")
    ok, note = speakers_status()
    print(f"speakers={'yes' if ok else 'no'}" + ("" if ok else f" ({note})"))
    print(f"cloud_consent={'yes' if cloud_consent() else 'no'}")
    return 0


def main(argv: list | None = None) -> int:
    cli = argparse.ArgumentParser(description="不帶參數就直接開 audio-to-md 的選檔視窗。")
    cli.add_argument("paths", nargs="*", help="和 --plan 或 --demo 一起用的檔案或資料夾")
    cli.add_argument("--check", action="store_true", help="印出 Tk、本機引擎（含 WhisperX、MacWhisper）與雲端同意狀態後結束")
    cli.add_argument("--plan", action="store_true", help="只印出會執行的指令，不轉錄、不開視窗")
    cli.add_argument("--demo", action="store_true", help="開視窗、填好清單後自動開始，跑完自動關閉")
    cli.add_argument("--local-only", action="store_true", help="只用本機轉錄，不上傳")
    cli.add_argument("--allow-cloud", action="store_true", help="這次同意上傳到 Groq")
    cli.add_argument("--speakers", action="store_true",
                     help="兩人以上的對話：本機 WhisperX 標出說話者，不上傳 Groq（需要 Hugging Face token）")
    cli.add_argument("--language", choices=[c for c, _ in LANGUAGES], default="auto")
    cli.add_argument("-o", "--out-dir", default="", help="輸出資料夾（預設放在原檔旁）")
    args = cli.parse_args(argv)
    if args.check:
        return check()
    expanded = []
    for raw in args.paths:
        p = Path(raw).expanduser()
        expanded.extend(media_in(p) if p.is_dir() else [p])
    if args.plan:
        opts = Options(local_only=args.local_only, allow_cloud_once=args.allow_cloud, language=args.language,
                       out_dir=args.out_dir, speakers=args.speakers)
        jobs, skipped = plan_jobs(expanded, opts)
        for message in skipped:
            print(f"skip: {message}")
        for job in jobs:
            print(f"run: {shlex.join(job.argv)}")
            print(f"result_dir: {job.result_dir}")
        return 0 if jobs else 2
    return launch_window(expanded if args.demo else None, preset_local_only=args.local_only,
                         auto_close_after_run=args.demo, preset_speakers=args.speakers)


if __name__ == "__main__":
    sys.exit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_MD_GUI_PY_7811D7A100

# audio-to-md/scripts/audio_notes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_notes.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_NOTES_PY_A290F213C5'
#!/usr/bin/env python3
"""audio-to-md 的兩個整理模式：語音備忘（短口述 → 待辦條列）與精華筆記（錄影、直播 → 依主題重排）。

  audio_notes.py memo <逐字稿或音檔> [-o <資料夾>] [--local-only] [--force] [-- <給 router 的其他參數>]
  audio_notes.py highlights <逐字稿…或音檔> [-o <資料夾>] [--local-only] [--force] [-- <給 router 的其他參數>]
  audio_notes.py check <筆記.md> [--transcript <逐字稿> …] [--fix-spacing] [--allow-spacing <片段> <理由> …]
  audio_notes.py traditional <逐字稿> [--out <新檔>]      把含簡體字的行轉成繁體、另存新檔（要 OpenCC；原檔不動）

程式做三件事，「整理」本身由當前 Agent 照骨架裡的規則寫：

1. 入口：輸入是音檔或影片時，先呼叫同資料夾的 audio_to_md_auto.py 轉錄（引擎順序、雲端同意、--speakers 都是它原本的
   規則，這裡不另選引擎；--local-only 與 -- 後面的參數原樣轉給它），再用它產生的逐字稿骨架。輸入已經是逐字稿
   （Phase 1 骨架、_校稿.md、SRT、帶 [時間] 的純文字）就直接用。
2. 骨架：寫出 <名稱>_語音備忘.md 或 <名稱>_精華筆記.md，裡面有要填的欄位、整理規則與來源逐字稿的雜湊。語音備忘把
   原始逐字稿原樣附在最後一節當對照；精華筆記不併入逐字稿（長錄影會很長），只列出來源檔，原檔要留著。
   同時拿逐字稿去查聽錯詞表（voice-input-normalization 的 mishear_terms.py），命中的列在骨架裡供整理時參考；
   那支程式或那張表不在就印一行說明、略過。
3. 檢查（check）：
   - 兩種都查：佔位文字都換掉了；來源逐字稿還在。
     自己寫的摘要、重點、待辦裡，中文字緊貼英文字母或數字算 FAIL：--fix-spacing 直接補上半形空白（只插入空白，其他位元組不動），
     --allow-spacing <片段> <理由> 放行確定要照原樣留的：片段照 FAIL 那一行列出的寫（整段，或至少含交界兩側各一個字），
     只放行片段裡面的交界，WARN 會寫放行了幾處、在第幾行；片段太短（只寫「AI」「3」）或理由說不通（空的、不到 4 個字、TODO 這類佔位詞）不放行、算 FAIL，這時 --fix-spacing 也不改檔。
     不看也不補的：開頭的 YAML、筆記的大標題（第一個 # 標題，骨架用來源檔名當標題，那是使用者取的名字）、
     「原始逐字稿」「聽錯詞表命中」兩節（含底下的小標題）、〔？…〕、「」裡講者的原話，以及檔名、路徑、網址、連結目標、
     [[雙鏈]]、#標籤（連同裡面的中文）。落單的一行 ``` 不當程式碼，後面照常檢查，另印一行 WARN。
     摘要裡的說話者代碼（講者A）不特別處理，照樣要補成「講者 A」。
   - 語音備忘：待辦每項一行（- [ ] 開頭），或寫「無」；待辦裡有〔？…〕標記時「不確定的詞」不能是「無」；
     「原始逐字稿」那一節每一行都還和來源一樣（沒被改寫或刪掉）。
   - 精華筆記：至少一個「## 主題：」；每個主題至少一個時間點；筆記裡每一個時間點（[MM:SS] 或 [H:MM:SS]；分鐘可以超過 59）
     都真的是來源逐字稿某一行的時間戳，寫法看不懂的（[0:5]、[1:2:3]、秒數 60 以上）另外報出來、不會略過；
     長錄影的 part 檔要給齊（編號從 1 連到總數），少一個就不做、也不過；「## 更正」有填（沒有就寫「無」），每一筆更正都帶時間點。
     重點沒帶時間點的只提醒；各主題的時間點完全照先後排列時提醒一句（可能只是照時間抄）。
   - 來源逐字稿在骨架建立之後改過（雜湊不同）只提醒：時間點仍然拿現在的逐字稿來對。

結束代碼：0 做完／RESULT=PASS；1 check 是 RESULT=FAIL，或轉錄失敗；2 參數或檔案有問題。
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

SCRIPT = Path(__file__).resolve()
ROUTER = SCRIPT.with_name("audio_to_md_auto.py")
_MISHEAR = Path("voice-input-normalization") / "scripts" / "mishear_terms.py"
MISHEAR_CANDIDATES = (
    SCRIPT.parents[2] / _MISHEAR,
    Path.home() / ".codex" / "skills" / _MISHEAR,
    Path.home() / ".claude" / "skills" / _MISHEAR,
    Path.home() / ".gemini" / "config" / "skills" / _MISHEAR,
)
PLACEHOLDER = "（當前 Agent 將填入"
MEMO_SUFFIX, HIGHLIGHTS_SUFFIX = "_語音備忘.md", "_精華筆記.md"
TRANSCRIPT_MARK = "逐字稿知識庫"
TEXT_SUFFIXES = {".md", ".markdown", ".txt", ".srt", ".vtt"}
STAMP = r"\d{1,3}:\d{2}(?::\d{2})?"
MD_LINE = re.compile(rf"^\*\*\[({STAMP})\]\*\*\s*(.*)$")
PLAIN_LINE = re.compile(rf"^\[({STAMP})\]\s*(.*)$")
SRT_TIME = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.]\d{1,3}\s*-->")
POINT = re.compile(r"\[(\d+(?::\d+){1,2})\]")          # 筆記裡像時間點的寫法都先抓，再由 point_seconds() 判斷看不看得懂
PART = re.compile(r"_part(\d+)of(\d+)")
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TOPIC = re.compile(r"^主題[：:]\s*(.*)$")
TODO = re.compile(r"^\s*[-*+]\s+\[[ xX]\]\s+\S")
NONE_WORDS = ("無", "沒有", "无")
UNSURE = "〔？"


class Problem(Exception):
    """給使用者看的錯誤；結束代碼 2。"""


def seconds_of(stamp: str) -> int:
    total = 0
    for piece in stamp.split(":"):
        total = total * 60 + int(piece)
    return total


def point_seconds(stamp: str) -> int | None:
    """筆記裡的時間點換成秒；看不懂回 None。收 MM:SS（分鐘可以超過 59，例如 122:03）與 H:MM:SS；
    秒與「時:分:秒」的分都要兩位數、小於 60。[0:5]、[1:2:3]、[00:75] 都算看不懂。"""
    pieces = stamp.split(":")
    if not all(len(piece) == 2 and int(piece) < 60 for piece in pieces[1:]) or len(pieces) not in (2, 3):
        return None
    return seconds_of(stamp)


def parts_problem(paths: list[Path]) -> str | None:
    """長錄影的 part 檔有沒有給齊：編號要從 1 連到宣告的總數，不能少、不能重複、總數要一致。沒問題回 None。"""
    numbered = [(int(found[1]), int(found[2]), path.name) for path in paths for found in [PART.search(path.name)] if found]
    if not numbered:
        return None
    totals = sorted({total for _, total, _ in numbered})
    if len(totals) > 1:
        return f"part 檔宣告的總數不一致（{'、'.join(f'of{n}' for n in totals)}）：混到別支錄影的檔了"
    if len(numbered) != len(paths):
        return "有的檔是 part 檔、有的不是：長錄影只給它的 part 檔"
    have = sorted(number for number, _, _ in numbered)
    missing = [n for n in range(1, totals[0] + 1) if n not in have]
    if missing:
        return f"長錄影一共 {totals[0]} 個 part，少了第 {'、'.join(map(str, missing))} 個：全部給齊再做，少一段的筆記會漏內容"
    if len(have) != len(set(have)):
        return "同一個 part 給了兩次"
    return None


def clock(seconds: int) -> str:
    hours, rest = divmod(int(seconds), 3600)
    return f"{hours:02d}:{rest // 60:02d}:{rest % 60:02d}" if hours else f"{rest // 60:02d}:{rest % 60:02d}"


def read_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Problem(f"{path.name} 不是 UTF-8 文字檔") from None
    except OSError as exc:
        raise Problem(f"讀不到 {path}：{exc}") from None


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entries_of(path: Path) -> list[tuple[str | None, str]]:
    """逐字稿的每一行：[(時間戳或 None, 文字)]。Markdown 骨架、SRT／VTT、帶 [時間] 的純文字都認。"""
    text = read_text(path)
    found: list[tuple[str | None, str]] = []
    if path.suffix.lower() in (".srt", ".vtt"):
        stamp, opened = None, False
        for line in text.splitlines():
            timed = SRT_TIME.search(line)
            if timed:
                stamp, opened = clock(int(timed[1]) * 3600 + int(timed[2]) * 60 + int(timed[3])), False
            elif not line.strip():
                stamp = None
            elif stamp is not None and opened:          # 同一段字幕的第二行
                found[-1] = (stamp, found[-1][1] + " " + line.strip())
            elif stamp is not None:
                found.append((stamp, line.strip()))
                opened = True
        return found
    fenced = False
    for line in text.splitlines():
        body = line.strip()
        if body.startswith("```"):
            fenced = not fenced
            continue
        if fenced or not body:
            continue
        hit = MD_LINE.match(body) or PLAIN_LINE.match(body)
        if hit:
            found.append((hit[1], hit[2].replace("🔸", "").strip()))
    if not found and path.suffix.lower() == ".txt":          # 沒有時間的純文字口述稿：一行一筆
        found = [(None, line.strip()) for line in text.splitlines() if line.strip()]
    return found


def stamps_of(paths: list[Path]) -> set[int]:
    return {seconds_of(stamp) for path in paths for stamp, _ in entries_of(path) if stamp}


def find_mishear() -> Path | None:
    return next((place for place in MISHEAR_CANDIDATES if place.is_file()), None)


def mishear_hits(transcripts: list[Path], table: Path | None = None, script: Path | None = None) -> tuple[list[str], str]:
    """回傳（命中的說明行, 一句狀態）。查不了（沒裝那個技能、表不在）不算錯。"""
    script = script or find_mishear()
    if script is None:
        return [], "沒有安裝 voice-input-normalization（找不到 mishear_terms.py），聽錯詞表這次沒有查"
    lines, said = [], ""
    for transcript in transcripts:
        command = [sys.executable, str(script), "check", str(transcript), "--json"]
        if table is not None:
            command += ["--table", str(table)]
        try:
            done = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
            told = json.loads(done.stdout) if done.returncode == 0 else None
        except (OSError, subprocess.SubprocessError, ValueError):
            told = None
        if not isinstance(told, dict):
            return [], "聽錯詞表查不了（mishear_terms.py 沒有回結果），這次沒有查"
        if not told.get("found"):
            return [], str(told.get("said") or "找不到聽錯詞表，略過")
        words = {"auto": "建議改成", "ambiguous": "多種可能", "hint": "只提示"}
        for hit in told.get("hits") or []:
            lines.append(f"- {transcript.name} 第 {hit['line']} 行：「{hit['text']}」→ {'／'.join(hit['suggest'])}"
                         f"（{words.get(hit['mode'], hit['mode'])}）")
        said = f"聽錯詞表命中 {len(lines)} 處"
    return lines, said


# 只有簡體才這樣寫的常用字（「后、里、余、面」這種繁體也有的字不列）：沒有 OpenCC 時用它數行數，轉換時用它挑要轉的行。
SIMPLIFIED_ONLY = re.compile("[们这个说对时会过还为与从东发现经开关问间见长门马语话请谢让认识课题业务计设备录制频视听写读书电脑网络软硬"
                             "检查询单张导师学习实际应该当场义乐买卖价钱银币车辆运动团队员总结论证据数类种样边远进选择释压万亿两帮护]")


def converter_or_none():
    """OpenCC 的簡轉繁（只換字，不換用語）；這個 Python 沒有就回 None。"""
    try:
        from opencc import OpenCC
        return OpenCC("s2t")
    except Exception:                                  # 沒裝，或設定檔載不進來
        return None


def simplified_lines(lines: list[str]) -> int:
    """有幾行含簡體字。有 OpenCC 時數「轉成繁體會變的行」；沒有時數含「只有簡體才這樣寫的常用字」的行（會少算，不會多算）。"""
    converter = converter_or_none()
    if converter is None:
        return sum(1 for line in lines if SIMPLIFIED_ONLY.search(line))
    return sum(1 for line in lines if converter.convert(line) != line)


def command_traditional(args) -> int:
    """把逐字稿裡含簡體字的行轉成繁體，另存新檔。只動看得出是簡體的行：整行本來就是繁體的不送去轉
    （「余致力」不會變成「餘致力」）。只換字、不換用語；轉完仍要照常校稿。"""
    source = args.transcript
    if not source.is_file():
        raise Problem(f"找不到 {source}")
    target = args.out or source.with_name(f"{source.stem}_繁體{source.suffix}")
    if target.exists():
        raise Problem(f"{target.name} 已經在了：換 --out，或先把舊的移走（這個指令不覆寫任何檔）")
    converter = converter_or_none()
    if converter is None:
        raise Problem("這個 Python 沒有 OpenCC，轉不了：改用共用的 Python 工具環境跑同一行"
                      f"（python-tools-python \"{SCRIPT}\" traditional \"{source}\"）")
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    changed = 0
    for at, line in enumerate(lines):
        if SIMPLIFIED_ONLY.search(line):
            new = converter.convert(line)
            changed += new != line
            lines[at] = new
    if not changed:
        print(f"[INFO] {source.name} 沒有看得出是簡體的行，沒有另存")
        return 0
    with target.open("x", encoding="utf-8", newline="") as handle:
        handle.write("".join(lines))
    print(f"[OK] 轉了 {changed} 行，另存 {target}（原檔沒有動）")
    print("     只換字、不換用語；同一個字繁體也在用的（后、里、余、面）可能轉錯，校稿時對一下原檔")
    return 0


def transcripts_in(folder: Path) -> dict[Path, float]:
    return {place: place.stat().st_mtime for place in folder.glob(f"*{TRANSCRIPT_MARK}*.md")
            if "_校稿" not in place.name}


def transcribe(media: Path, out: Path, extra: list[str], router: Path | None = None) -> list[Path]:
    """請 router 轉錄，回傳它這次寫出的逐字稿骨架（照檔名排）。router 自己決定引擎與能不能上傳。"""
    router = router or ROUTER
    if not router.is_file():
        raise Problem(f"找不到 {router.name}：先把音檔轉成逐字稿再給這支程式")
    out.mkdir(parents=True, exist_ok=True)
    before = transcripts_in(out)
    done = subprocess.run([sys.executable, str(router), str(media), "-o", str(out), *extra], stdin=subprocess.DEVNULL)
    if done.returncode:
        print(f"[ERR] 轉錄沒有成功（{router.name} 結束代碼 {done.returncode}），沒有建立筆記骨架", file=sys.stderr)
        raise SystemExit(1)
    fresh = sorted(place for place, changed in transcripts_in(out).items() if before.get(place) != changed)
    if not fresh:
        if "--dry-run" in extra:
            raise SystemExit(0)
        raise Problem(f"轉錄結束了，但 {out} 裡沒有新的 *{TRANSCRIPT_MARK}*.md")
    return fresh


def part_order(path: Path):
    found = re.search(r"_part(\d+)of(\d+)", path.name)
    return (int(found[1]) if found else 0, path.name)


def resolve_inputs(inputs: list[Path], out: Path | None, extra: list[str]) -> tuple[list[Path], Path]:
    for place in inputs:
        if not place.is_file():
            raise Problem(f"找不到 {place}")
    media = [place for place in inputs if place.suffix.lower() not in TEXT_SUFFIXES]
    if media and len(inputs) > 1:
        raise Problem("音檔或影片一次給一個；逐字稿可以給好幾個（長錄影的各個 part）")
    folder = out or inputs[0].resolve().parent
    if media:
        return transcribe(media[0], folder, extra), folder
    if extra:
        raise Problem("輸入已經是逐字稿，-- 後面給 router 的參數用不到")
    wrong = parts_problem(inputs)
    if wrong:
        raise Problem(wrong)
    return sorted(inputs, key=part_order), folder


def base_name(transcripts: list[Path]) -> str:
    stem = transcripts[0].stem
    stem = re.sub(r"_part\d+of\d+$", "", stem)
    stem = re.sub(r"_校稿$", "", stem)
    stem = re.sub(rf"(_(groq|whisperx|macwhisper))?_{TRANSCRIPT_MARK}$", "", stem)
    return stem or transcripts[0].stem


def front_matter(kind: str, transcripts: list[Path], counted: int) -> list[str]:
    return ["---", f"type: {kind}",
            "sources: " + json.dumps([t.name for t in transcripts], ensure_ascii=False),
            "source_sha256: " + json.dumps([digest(t) for t in transcripts]),
            f"entries: {counted}",
            f'generated_at: "{datetime.now().strftime("%Y-%m-%d %H:%M")}"', "---", ""]


def mishear_section(lines: list[str], said: str) -> list[str]:
    body = lines or [f"（{said}）" if said else "（沒有命中）"]
    return ["## 聽錯詞表命中（程式列出，整理時參考；命中不代表一定錯）", "", *body, ""]


def memo_text(name: str, transcripts: list[Path], rows: list, hits: list[str], said: str) -> str:
    out = front_matter("voice-memo", transcripts, len(rows))
    out += [f"# {name}｜語音備忘", "",
            "> 整理規則（當前 Agent 照做；做完跑 `audio_notes.py check <這個檔>`，看到 RESULT=PASS 才交付）：",
            "> 1. 只整理口述裡真的講到的事，不補沒講的動作、對象或期限。",
            "> 2. 待辦每項一行：`- [ ] 動作（對象：誰；期限：什麼時候）`；沒講對象或期限就不寫那一項，不猜。沒有待辦就寫「無」。",
            "> 3. 聽不準的詞不猜：在待辦裡寫成 `〔？聽到的字〕`，並在「不確定的詞」列出來（附時間點），請使用者確認。",
            "> 4. 先查下面「聽錯詞表命中」：表裡有的照表改，其餘拿不準的照第 3 點標。逐字稿裡的簡體字，待辦一律寫成繁體。",
            "> 5. 「原始逐字稿」那一節不要改，留作對照。", "",
            "## 待辦", "", f"- [ ] {PLACEHOLDER}：動作（對象：誰；期限：什麼時候）；沒有待辦就把這一行改成「無」）", "",
            "## 不確定的詞", "", f"{PLACEHOLDER}：〔？詞〕與它的時間點；沒有就寫「無」）", "",
            *mishear_section(hits, said),
            "## 原始逐字稿（不要改這一節）", ""]
    out += [(f"**[{stamp}]** {text}" if stamp else text) for stamp, text in rows]
    return "\n".join(out) + "\n"


def span_of(transcript: Path) -> str:
    stamps = sorted(seconds_of(stamp) for stamp, _ in entries_of(transcript) if stamp)
    return f"{clock(stamps[0])}–{clock(stamps[-1])}" if stamps else "沒有時間戳"


def highlights_text(name: str, transcripts: list[Path], counted: int, hits: list[str], said: str) -> str:
    out = front_matter("highlights", transcripts, counted)
    out += [f"# {name}｜精華筆記", "",
            "> 整理規則（當前 Agent 照做；做完跑 `audio_notes.py check <這個檔>`，看到 RESULT=PASS 才交付）：",
            "> 1. 依主題重排，不是照時間抄一遍：同一個主題在錄影裡分散講的，收在同一個主題標題（二級標題，以「主題：」開頭）底下。",
            "> 2. 每一條重點後面附原始時間點，寫成 `[MM:SS]`（一小時以上的錄影是 `[HH:MM:SS]`），要和逐字稿那一行的時間戳一模一樣，"
            "方便回去對；一條重點來自好幾處就列好幾個。",
            "> 3. 講者口誤、講錯後來自己更正的，不要直接改成對的混在重點裡：在後面「更正」那一節另外列，寫原本說什麼、更正成什麼、兩個時間點。",
            "> 4. 只寫講者真的講到的內容；聽不準的詞標 `〔？聽到的字〕`，不猜。先查下面「聽錯詞表命中」。逐字稿裡的簡體字，筆記一律寫成繁體。",
            "> 5. 原始逐字稿留著不動（列在最後一節），這份筆記不取代它。", ""]
    if len(transcripts) > 1:
        out += ["## 分段索引（長錄影：一次讀一個 part，先在這裡記下候選主題與時間點，全部讀完才合併成下面的主題）", ""]
        for number, transcript in enumerate(transcripts, 1):
            out += [f"### part {number}（{transcript.name}，{span_of(transcript)}）", "",
                    f"- {PLACEHOLDER}：這個 part 講到的主題與時間點）", ""]
    out += [f"## 主題：{PLACEHOLDER}主題名稱）", "", f"- {PLACEHOLDER}重點，後面附時間點，例如 [00:00]）", "",
            "## 更正", "", f"{PLACEHOLDER}：- [時間點] 原本說「…」→ 更正為「…」（[更正的時間點]）；沒有就寫「無」）", "",
            *mishear_section(hits, said),
            "## 原始逐字稿（原檔留著，不併進這份筆記）", ""]
    out += [f"- {transcript.name}（{span_of(transcript)}）" for transcript in transcripts]
    return "\n".join(out) + "\n"


def write_note(place: Path, text: str, force: bool) -> None:
    if place.exists() and not force:
        raise Problem(f"{place.name} 已經在了（可能已經整理過）：換 -o 放別的資料夾，或確定要重建再加 --force")
    if place.exists():
        kept = place.with_name(f"{place.name}.before-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        place.replace(kept)
        print(f"[note] 原本的 {place.name} 改名留成 {kept.name}")
    place.write_text(text, encoding="utf-8")


def command_make(args, kind: str) -> int:
    extra = list(args.router_args) + (["--local-only"] if args.local_only else [])
    transcripts, folder = resolve_inputs(args.inputs, args.output, extra)
    rows = [row for transcript in transcripts for row in entries_of(transcript)]
    if not rows:
        raise Problem(f"{transcripts[0].name} 裡讀不到任何一行逐字稿（要有 **[時間]** 行、SRT，或一行一句的純文字）")
    if kind == "highlights" and not any(stamp for stamp, _ in rows):
        raise Problem("精華筆記要能回去對時間：這份逐字稿沒有時間戳")
    hits, said = mishear_hits(transcripts, args.table)
    name = base_name(transcripts)
    if kind == "memo":
        place, text = folder / (name + MEMO_SUFFIX), memo_text(name, transcripts, rows, hits, said)
    else:
        place, text = folder / (name + HIGHLIGHTS_SUFFIX), highlights_text(name, transcripts, len(rows), hits, said)
    folder.mkdir(parents=True, exist_ok=True)
    write_note(place, text, args.force)
    if said:
        print(f"[INFO] {said}")
    plain = simplified_lines([words for _, words in rows])
    if plain:
        print(f"[INFO] 逐字稿有 {plain} 行含簡體字（聽寫引擎輸出的）：整理時一律寫成繁體；"
              + ("「原始逐字稿」那一節照原樣留著當對照" if kind == "memo" else "原始逐字稿不動"))
        print(f"       要一份繁體的逐字稿當底稿：python-tools-python \"{SCRIPT}\" traditional \"{transcripts[0]}\""
              "（另存新檔、原檔不動；要 OpenCC）")
    if any(place.suffix.lower() not in TEXT_SUFFIXES for place in args.inputs) and "--prompt" not in extra:
        print("[INFO] 這次聽寫沒有給名詞提示：主題詞、人名、產品名被聽成同音字時聽錯詞表查不到（整支都錯成同一個字）。"
              "看到同一個怪詞反覆出現，就用 -- --prompt \"<這支錄音的主題詞與人名，一句話>\" 重轉一次（Groq 與 WhisperX 會用）")
    print(f"[OK] {'語音備忘' if kind == 'memo' else '精華筆記'}骨架：{place}（來源 {len(transcripts)} 份逐字稿、{len(rows)} 行）")
    print(f"     照檔內規則整理完之後：python3 \"{SCRIPT}\" check \"{place}\"")
    return 0


def sections_of(text: str) -> list[tuple[int, str, list[str]]]:
    """[(標題層級, 標題文字, 內文每一行)]；標題前的內容放在層級 0。程式碼區塊裡的 # 不算標題。"""
    found: list[tuple[int, str, list[str]]] = [(0, "", [])]
    fenced = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fenced = not fenced
        heading = None if fenced else HEADING.match(line)
        if heading:
            found.append((len(heading[1]), heading[2], []))
        else:
            found[-1][2].append(line)
    return found


def front_value(text: str, name: str):
    if not text.startswith("---"):
        return None
    head = text.split("\n---", 1)[0]
    found = re.search(rf"^{name}:\s*(.+)$", head, re.MULTILINE)
    if not found:
        return None
    try:
        return json.loads(found[1])
    except ValueError:
        return found[1].strip().strip('"')


def is_none(lines: list[str]) -> bool:
    body = [line.strip().lstrip("-*+ ").strip() for line in lines if line.strip()]
    return len(body) == 1 and body[0].rstrip("。.") in NONE_WORDS


def check_memo(text: str, sources: list[Path]) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    sections = sections_of(text)

    def find(prefix: str):
        return next((body for level, title, body in sections if level == 2 and title.startswith(prefix)), None)

    todo, unsure, original = find("待辦"), find("不確定的詞"), find("原始逐字稿")
    if todo is None:
        fails.append("沒有「## 待辦」這一節")
    else:
        items = [line for line in todo if line.strip()]
        if not items:
            fails.append("「待辦」是空的：沒有待辦就寫「無」")
        elif not is_none(todo):
            wrong = [line.strip()[:30] for line in items if not TODO.match(line)]
            if wrong:
                fails.append(f"待辦要每項一行、以「- [ ] 」開頭；這 {len(wrong)} 行不是：" + "、".join(f"「{w}」" for w in wrong[:5]))
    if unsure is None:
        fails.append("沒有「## 不確定的詞」這一節")
    elif not [line for line in unsure if line.strip()]:
        fails.append("「不確定的詞」是空的：沒有就寫「無」")
    elif todo is not None and UNSURE in "\n".join(todo) and is_none(unsure):
        fails.append("待辦裡有〔？…〕標記，「不確定的詞」卻寫「無」：把那些詞列出來")
    if original is None:
        fails.append("沒有「## 原始逐字稿」這一節：原稿要留作對照")
    else:
        kept = [line.strip() for line in original if line.strip()]
        wanted = [(f"**[{stamp}]** {words}" if stamp else words) for source in sources for stamp, words in entries_of(source)]
        missing = [line for line in wanted if line not in kept]
        if missing:
            fails.append(f"「原始逐字稿」少了或改了 {len(missing)} 行（例：「{missing[0][:40]}」）：那一節要和來源一字不差")
    return fails, warns


def check_highlights(text: str, sources: list[Path]) -> tuple[list[str], list[str]]:
    fails, warns = [], []
    known = stamps_of(sources)
    sections = sections_of(text)
    wrong = parts_problem(sources)
    if wrong:
        fails.append(wrong)
    topics = [(TOPIC.match(title)[1].strip(), body) for level, title, body in sections if level == 2 and TOPIC.match(title)]
    if not topics:
        fails.append("沒有任何「## 主題：」：精華筆記要依主題整理")
    order: list[list[int]] = []
    for name, body in topics:
        points = [point_seconds(stamp) for stamp in POINT.findall("\n".join(body))]
        points = [point for point in points if point is not None]
        order.append(points)
        if not points:
            fails.append(f"主題「{name[:30]}」沒有任何時間點：每個主題都要能回去對")
        bare = [line for line in body if re.match(r"\s*[-*+]\s+\S", line) and not POINT.search(line)]
        if bare:
            warns.append(f"主題「{name[:30]}」有 {len(bare)} 條重點沒帶時間點（例：「{bare[0].strip()[:30]}」）")
    fixes = next((body for level, title, body in sections if level == 2 and title.startswith("更正")), None)
    if fixes is None:
        fails.append("沒有「## 更正」這一節：講者的口誤與事後更正另外列，沒有就寫「無」")
    elif not [line for line in fixes if line.strip()]:
        fails.append("「更正」是空的：沒有就寫「無」")
    elif not is_none(fixes):
        bare = [line for line in fixes if re.match(r"\s*[-*+]\s+\S", line) and not POINT.search(line)]
        if bare:
            fails.append(f"「更正」有 {len(bare)} 筆沒帶時間點（例：「{bare[0].strip()[:30]}」）")
    checked = "\n".join(line for level, title, body in sections
                        if not title.startswith(("原始逐字稿", "聽錯詞表命中")) for line in body)
    odd = sorted({stamp for stamp in POINT.findall(checked) if point_seconds(stamp) is None})
    if odd:
        fails.append(f"{len(odd)} 個看不懂的時間點：" + "、".join(f"[{s}]" for s in odd[:10]) + ("…" if len(odd) > 10 else "")
                     + "。寫成 [MM:SS] 或 [H:MM:SS]（秒與分都要兩位數、小於 60），和逐字稿那一行的時間戳一樣")
    stray = sorted({stamp for stamp in POINT.findall(checked) if point_seconds(stamp) is not None and point_seconds(stamp) not in known},
                   key=seconds_of)
    if stray:
        fails.append(f"{len(stray)} 個時間點在逐字稿裡找不到（要和某一行的時間戳一模一樣）：" + "、".join(f"[{s}]" for s in stray[:10])
                     + ("…" if len(stray) > 10 else ""))
    flat = [point for points in order for point in points]
    if len(topics) >= 2 and len(flat) >= 4 and flat == sorted(flat):
        warns.append("各主題的時間點完全照先後排列：確認是依主題整理，不是照時間抄了一遍")
    return fails, warns


# 整理出來的筆記裡，中文字緊貼英文字母或數字（兩個方向都算）算 FAIL，補上半形空白才過（check --fix-spacing 會補）。
# 判斷用下面這段各技能共用的核心；這支另外不看、也不補的：開頭的 YAML，以及「原始逐字稿」「聽錯詞表命中」兩節
# （照抄來源；連同底下各層小標題的內容，到下一個同層或更高層的標題為止）。
# ==== spacing-core:text begin ====
# 中文和英文字母、數字之間的半形空白：每支檢查逐字相同的一段（各技能自己帶一份，不跨技能匯入）。
# 改這一段要每一份一起改；各技能的測試用這一段的雜湊與同一張案例表把關。
# 規則：中文字緊貼英文字母或數字（兩個方向、隔著 ** 粗體記號也算）就是一處；全形英數先當成半形再判，訊息用原文。
# 不算的：成對的 ``` 程式碼區塊（落單的一行 ``` 不當程式碼，用 spacing_lone_fence 找出來提醒）、> 引用行、反引號、
# $…$ 與 \(…\) 算式、{{樣板}}、{欄位}、「」『』裡照抄的原話、〔？聽不準的詞〕、<!-- 註解 -->、Markdown 裡的 HTML 標籤、信箱，
# 以及下面這些「整個本體連同裡面的中文」：網址（主機那一段只有英數，第一個 / ? # 之後到空白或全形標點為止；
# example.com/… 這種沒寫協定的也算）、Markdown 連結與圖片的目標 (…)、[[雙鏈]]、#標籤（不是數字開頭）、
# @帳號（英數開頭的只算英數那一段；中文開頭的要整串到空白為止都沒有英文字母才算，例如 @王小明3號）、
# ~/ ./ ../ 或 / 開頭的路徑（到空白或全形標點為止）、其他路徑（中文那一段後面還有 / 或有副檔名才算路徑的一部分；
# 檔名或結尾的 / 前面緊貼的中文路徑段也算，例如 素材/第3週/圖1.png、第3章/）、檔名與網域。
# 中文名稱接數字的檔名（圖3.png、附件2.pdf、錄音001.wav）要是常見的副檔名才算檔名。
# 要報的：日期與比例（3/31、24/7）、量詞（共3堂）、一般引號 "…" 裡的字、AI/ML、pull/push 這類斜線並列的詞、
# 1.AI、Mr.Wang 這種不是檔名的寫法、連結文字兩側（[ 與 ](…) 當成透明的）、排名#1 這種數字開頭的、
# 帳號或主機名稱後面直接接的中文句子（@arry看更多AI工具、https://example.com我們來看第3章）。
# 分不出來而照舊不動的：網址第一個 / 之後直接接的中文（https://example.com/我們來看第3章 當成網址的一部分）、
# ](…) 裡的字（當成連結目標）、沒有副檔名也沒有結尾 / 的中文路徑（素材/第3週 照報）。
# 每一步都只往前掃一次，長而沒有空白的輸入不會變慢。
import bisect as _sp_bisect
import re as _sp_re

SP_CJK = "\u3400-\u4dbf\u4e00-\u9fff"
SP_WIDE = "\u3000-\u303f\uff00-\uffef"
SP_SHOWN = 30      # 每次最多列幾處，其餘只報「還有 N 處」
SP_HALF = {code: code - 0xFEE0 for lo, hi in ((0xFF10, 0xFF1A), (0xFF21, 0xFF3B), (0xFF41, 0xFF5B)) for code in range(lo, hi)}
SP_FENCE = _sp_re.compile(r"^[ \t]*(```|~~~)[^\n]*", _sp_re.M)
SP_QUOTE_LINE = _sp_re.compile(r"^[ \t]*>[^\n]*", _sp_re.M)
# 成對記號：每一條的內文都不含自己的開頭記號，配不到時只掃到下一個開頭就放棄。
SP_SPANS = _sp_re.compile(
    r"`[^`\n]*`"
    r"|\$\$[^$]*\$\$"
    r"|\$[^$\n" + SP_WIDE + SP_CJK + r"]+\$"
    r"|\\\([^\\\n]*(?:\\(?![()])[^\\\n]*)*\\\)"
    r"|\\\[[^\\\n]*(?:\\(?![\[\]])[^\\\n]*)*\\\]"
    r"|\$?\{\{[^{}\n]*\}\}|\$\{[^{}\n]*\}|\{[^{}\s]+\}"
    r"|「[^「」\n]*」|『[^『』\n]*』|〔？[^〔〕\n]*〕"
    r"|<!--[^<\-]*(?:(?:-(?!->)|<(?!!--))[^<\-]*)*-->"
    r"|\[\[[^\[\]\n]*\]\]"
    r"|\[(?=[^\[\]\n]*\]\()"
    r"|\]\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\)"
    r"|</?[A-Za-z][A-Za-z0-9:\-]*(?:[ \t][^<>\n]*)?/?>"
    r"|(?:https?://|www\.)[^\s<>\"()/?#\x00\x01" + SP_WIDE + SP_CJK + r"]*"
    r"(?:[/?#](?:[^\s<>\"()\x00\x01" + SP_WIDE + r"]+|\([^\s<>\"()\x00\x01" + SP_WIDE + r"]*\))*)?"
    r"|#(?<![A-Za-z0-9_/&#@].)[A-Za-z_" + SP_CJK + r"][A-Za-z0-9_" + SP_CJK + r"]*(?:[.\-/][A-Za-z0-9_" + SP_CJK + r"]+)*"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[" + SP_CJK + r"][0-9_" + SP_CJK + r"]*(?:[.\-/][0-9_" + SP_CJK + r"]+)*"
    r"(?![A-Za-z0-9_.\-/" + SP_CJK + r"])"
    r"|@(?<![A-Za-z0-9_/&#@" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-/][A-Za-z0-9_]+)*"
    r"|@(?<=[" + SP_CJK + r"].)[A-Za-z0-9_]+(?:[.\-][A-Za-z0-9_]+)*", _sp_re.I)
SP_CHUNK = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%]+")
SP_MAIL = _sp_re.compile(r"[A-Za-z0-9_.%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+\Z")
SP_HASH = _sp_re.compile(r"#[A-Za-z0-9_.\-]+\Z")
SP_SEGMENT = _sp_re.compile(r"[a-z][a-z0-9\-]{2,}\Z")
SP_EXT = _sp_re.compile(r"(?:[a-z][a-z0-9]{1,4}|[A-Z][A-Z0-9]{1,4})\Z")
SP_STEM = _sp_re.compile(r"[A-Za-z0-9_\-" + SP_CJK + r"]")
SP_HAN = _sp_re.compile("[" + SP_CJK + "]")
# 中文名稱接數字的檔名（圖3.png）只認這些副檔名：步驟1.open、第1.AI 這種編號後面接英文字的寫法照報。
SP_FILE_EXT = frozenset("png jpg jpeg gif webp svg heic bmp tif tiff pdf doc docx xls xlsx ppt pptx csv tsv txt md json yaml yml xml html htm "
                        "zip rar mp3 mp4 m4a m4v mov wav aac flac ogg webm mkv avi srt vtt py js ts sh key epub psd".split())
SP_BACK = 200      # 檔名前面緊貼的路徑段最多往回看幾個字
SP_ROOT = _sp_re.compile(r"~/|\.\.?/")
SP_DOMAIN = _sp_re.compile(r"(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}/")
SP_TAIL = _sp_re.compile(r"[A-Za-z0-9_.~+\-/@#%?=&:" + SP_CJK + r"]*")
SP_TAIL_FILE = _sp_re.compile(r"[^/]*?\.[A-Za-z][A-Za-z0-9]{1,4}(?![A-Za-z0-9_\-])")
SP_BEFORE_ROOT = _sp_re.compile(r"[A-Za-z0-9_" + SP_CJK + r"]")
# [ 與 ](…) 蓋成 \x01：交界照樣隔著它們判（連結文字兩側要留空白），其餘蓋成 \x00。
SP_GAP = _sp_re.compile(r"(?=([" + SP_CJK + r"](?:[A-Za-z0-9]|[*\x01]\*{0,2}\x01*\*{0,3}[A-Za-z0-9])"
                        r"|[A-Za-z0-9](?:[" + SP_CJK + r"]|[*\x01]\*{0,2}\x01*\*{0,3}[" + SP_CJK + r"])))")
SP_STOP = "\x00，。；：！？、,;:!?（）()「」『』｜|"


def _sp_exempt(chunk, before=""):
    """一串英數與 . / @ # 這類符號裡，開頭幾個字不用補空白（信箱、路徑、檔名、網域）；0 是照常判斷。before 是這一串前面那個字。"""
    core = chunk.rstrip(".")
    if not core or core[0] == "@":
        return 0
    if core[0] == "#":  # 數字開頭的色碼與標籤（#4AB897）；只有數字的 #1 是排名，照常判斷
        return len(core) if SP_HASH.match(core) and core.upper() != core.lower() else 0
    if "@" in core:
        return len(core) if SP_MAIL.match(core) else 0
    if "/" in core:
        # 路徑至少要有英文字母（3/31、2027/1/2、24/7 是日期與比例），而且看得出是路徑：
        # / ~ . 開頭、/ 結尾、含 . 或 _，或有兩個以上的 / 而且有一段是三個字以上的小寫字
        # （AI/ML、A/B、iOS/Android、pull/push 是並列的詞）。
        if core.upper() == core.lower():
            return 0
        if core[0] in "/~." or core[-1] == "/" or "." in core or "_" in core:
            return len(core)
        parts = core.split("/", 8)[:8]
        return len(core) if len(parts) > 2 and any(SP_SEGMENT.match(part) for part in parts) else 0
    if "~" in core or "+" in core or "#" in core or "%" in core or ".." in core:
        return 0
    # 檔名與網域：名稱.副檔名（副檔名是字母開頭的 2 到 5 個英數字，全小寫或全大寫；名稱要有字母）。
    # 1.AI、2.GPT 是編號，Mr.Wang 是稱呼，vs.AI 是兩個詞；.env 這類點開頭的檔名要全小寫（.NET 不算）。
    cut = core.rfind(".")
    if cut < 0 or not SP_EXT.match(core, cut + 1):
        return 0
    if cut == 0:
        return len(core) if core[1:].islower() else 0
    stem = core[:cut]
    if stem.upper() == stem.lower():
        # 名稱沒有字母：前面緊貼中文字而且是常見副檔名才是檔名（圖3.png、附件2.pdf）；1.AI、第1.AI 是編號
        return len(core) if before and SP_HAN.match(before) and core[cut + 1:].lower() in SP_FILE_EXT else 0
    if core[cut + 1].isupper() and stem != stem.upper():
        return 0  # 小寫名稱配大寫副檔名（vs.AI）
    return len(core)


def _sp_path_end(masked, end, rooted):
    """路徑的英數那一串到 end：連同後面的中文一起算到哪裡。rooted 是 ~/ ./ ../ / 開頭或網域開頭（整串到空白為止）。"""
    tail = SP_TAIL.match(masked, end).group(0)
    if rooted:
        return end + len(tail.rstrip("."))
    keep = tail.rfind("/") + 1  # 中文那一段後面還有 / 才算路徑的一部分
    named = SP_TAIL_FILE.match(tail, keep)  # 或最後一段有副檔名
    return end + (named.end() if named else keep)


def _sp_path_start(masked, at, floor):
    """at 前面緊貼的路徑段（素材/第3週/）從哪裡開始；沒有跨過任何 / 就回 at。
    只跨過有一側是中文字的 /（3/4、2027/1/2 是日期與比例，AI/ML 是並列的詞）。"""
    floor, lo, start = max(floor, at - SP_BACK), at, at
    while lo > floor:
        ch = masked[lo - 1]
        if ch == "/":
            if not ((lo > 1 and SP_HAN.match(masked[lo - 2])) or (lo < len(masked) and SP_HAN.match(masked[lo]))):
                break
            start = lo - 1
        elif not SP_STEM.match(ch):
            break
        lo -= 1
    return lo if start < at else at


def _sp_masked(text, spans, fill="\x00"):
    """把 spans（(起, 迄)，照起點排好）蓋成等長的 fill。"""
    out, at = [], 0
    for lo, hi in spans:
        if hi <= at:
            continue
        lo = max(lo, at)
        out.append(text[at:lo])
        out.append(fill * (hi - lo))
        at = hi
    out.append(text[at:])
    return "".join(out)


def _sp_word(ch):
    return ch.isascii() and ch.isalnum()


def spacing_points(text, hide=(), allow=(), quote_lines=True, used=None):
    """(蓋掉不算的片段之後的文字, 每一處交界 [(起點, 長度, 該插入空白的位置)])。

    hide：另外不看的 (起, 迄)。allow：放行的片段，整個落在某一次出現裡面的交界不算（片段邊上的交界照算）。
    quote_lines=False：行首的 > 不是引用行（HTML 的文字節點）。
    used 給一個 list 就記下放行掉的 (第幾個片段, 那一次出現的位置)；同一次出現放掉幾個交界都只記一筆。"""
    masked = text.translate(SP_HALF)
    spans, allowed = list(hide), []
    for index, piece in enumerate(allow):
        piece = piece.translate(SP_HALF)
        at = masked.find(piece) if piece else -1
        while at >= 0:
            stop = at + len(piece)
            # 片段開頭或結尾是英數時，不算更長的英數詞裡面的那一次（放行「3堂」不連「13堂」一起放）
            if not ((at and _sp_word(piece[0]) and _sp_word(masked[at - 1]))
                    or (stop < len(masked) and _sp_word(piece[-1]) and _sp_word(masked[stop]))):
                allowed.append((at, stop, index))
            at = masked.find(piece, stop)
    fence = None
    for match in SP_FENCE.finditer(masked):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            spans.append((fence[1], match.end()))
            fence = None
    if quote_lines:
        spans.extend(match.span() for match in SP_QUOTE_LINE.finditer(masked))
    if spans:
        masked = _sp_masked(masked, sorted(spans))
    spans, clear = [], []
    for match in SP_SPANS.finditer(masked):
        first = masked[match.start()]
        link = first == "]" or (first == "[" and match.end() - match.start() == 1)
        (clear if link else spans).append(match.span())
    if spans:
        masked = _sp_masked(masked, spans)
    if clear:
        masked = _sp_masked(masked, clear, "\x01")
    spans, done = [], 0
    for match in SP_CHUNK.finditer(masked):
        lo, end, chunk = match.start(), match.end(), match.group(0)
        if lo < done or ("/" not in chunk and "." not in chunk and "@" not in chunk and chunk[0] != "#"):
            continue
        size = _sp_exempt(chunk, masked[lo - 1] if lo else "")
        rooted = SP_ROOT.match(chunk) or (chunk[0] == "/" and not (lo and SP_BEFORE_ROOT.match(masked[lo - 1])))
        if "/" in chunk and (size == len(chunk) or (rooted and not size)):
            hi = _sp_path_end(masked, end, rooted or SP_DOMAIN.match(chunk))
            if not size and hi == end:
                continue  # 只有 ./ ../ / 而後面沒有東西：不是路徑
            if chunk[0] == "/" and not rooted:
                lo = min(lo, _sp_path_start(masked, lo + 1, done))  # 「素材/第3週/img/a.png」：/ 前面的中文路徑段
        elif size:
            hi = lo + size
            if masked[lo] == "." and lo:
                # 「第3章.md」「報告v2.md」：副檔名前面緊貼的中英數字是檔名的一部分
                floor = max(done, lo - 40)
                while lo > floor and SP_STEM.match(masked[lo - 1]):
                    lo -= 1
            if "@" not in chunk and chunk[0] != "#":
                lo = _sp_path_start(masked, lo, done)  # 「素材/第3週/圖1.png」：檔名前面的中文路徑段
        elif (chunk == "/" and lo and SP_HAN.match(masked[lo - 1])
              and (end == len(masked) or masked[end].isspace() or masked[end] in SP_STOP)):
            hi, lo = end, _sp_path_start(masked, end, done)  # 「第3章/」「素材/第3週/」：結尾的 / 是資料夾
        else:
            continue
        spans.append((lo, hi))
        done = hi
    if spans:
        masked = _sp_masked(masked, spans)
    points = []
    for match in SP_GAP.finditer(masked):
        at, stop = match.span(1)
        points.append((at, stop - at, at + 1 if masked[at] > "\u2fff" else stop - 1))
    if allowed and points:
        allowed.sort()
        starts, widest = [], []
        for span in allowed:
            starts.append(span[0])
            widest.append(span if not widest or span[1] > widest[-1][1] else widest[-1])
        kept = []
        for point in points:
            k = _sp_bisect.bisect_right(starts, point[0]) - 1
            if k >= 0 and widest[k][1] >= point[0] + point[1]:
                if used is not None and (not used or used[-1] != (widest[k][2], widest[k][0])):
                    used.append((widest[k][2], widest[k][0]))
            else:
                kept.append(point)
        points = kept
    return masked, points


def spacing_lone_fence(text):
    """落單的 ``` 或 ~~~（沒有成對的那一行）在第幾行；都成對回 0。落單的不當程式碼，後面的字照常檢查。"""
    fence = None
    for match in SP_FENCE.finditer(text):
        if fence is None:
            fence = (match.group(1), match.start())
        elif match.group(1) == fence[0]:
            fence = None
    return text.count("\n", 0, fence[1]) + 1 if fence else 0


def _sp_snippets(text, masked, points):
    found, seen_to, end = [], 0, len(masked)
    for at, size, _ in points:
        if at < seen_to:
            continue
        lo, hi = at, at + size
        while lo > seen_to and at - lo < 5 and not masked[lo - 1].isspace() and masked[lo - 1] not in SP_STOP:
            lo -= 1
        while hi < end and hi - at < 7 and not masked[hi].isspace() and masked[hi] not in SP_STOP:
            hi += 1
        while hi < end and hi - at < 24 and masked[hi].isascii() and masked[hi].isalnum():
            hi += 1  # 把這個英文詞或數字列完，緊接的中文字一起列
        stars = hi
        while stars < end and stars - hi < 3 and masked[stars] == "*":
            stars += 1  # 粗體記號後面緊接的中文字也一起列
        if stars < end and "\u3400" <= masked[stars] <= "\u9fff":
            hi = stars + 1
        found.append((at, text[lo:hi]))
        seen_to = hi
    return found


def spacing_gaps(text, hide=(), allow=(), used=None):
    """[(位置, 前後一小段原文)]：擠在一起的幾個交界（「用AI做圖」）合成一處。used 給一個 list 就記下放行掉的 (第幾個片段, 行號)。"""
    dropped = None if used is None else []
    masked, points = spacing_points(text, hide, allow, True, dropped)
    if dropped:
        used.extend(zip((which for which, _ in dropped), spacing_lines(text, [at for _, at in dropped])))
    return _sp_snippets(text, masked, points)


def spacing_fix(text, hide=(), allow=()):
    """(補好空白的文字, 補了幾處)：只在該報的交界插入一個半形空白，其他字元不動。"""
    points = spacing_points(text, hide, allow)[1]
    out, last = [], 0
    for _, _, cut in points:
        out.append(text[last:cut])
        last = cut
    out.append(text[last:])
    return " ".join(out), len(points)


def spacing_lines(text, offsets):
    """各個位置在第幾行（一次算好，不逐處重數）。"""
    breaks = [match.start() for match in _sp_re.finditer("\n", text)]
    return [_sp_bisect.bisect_left(breaks, offset) + 1 for offset in offsets]


def spacing_listed(spots, joiner="、"):
    """最多列 SP_SHOWN 處，其餘寫「還有 N 處」。"""
    spots = list(spots)
    more = len(spots) - SP_SHOWN
    return joiner.join(spots[:SP_SHOWN]) + (f"…還有 {more} 處" if more > 0 else "")


SP_REASON_MIN = 4  # 放行理由至少幾個字（不算空白與標點）
SP_REASON_EMPTY = frozenset("x xx xxx xxxx ok okay yes no na none null nil todo tbd fixme wip tmp temp test testing asdf asdfg qwer qwert "
                            "abc abcd aaaa same ditto reason why because skip ignore allow pass 同上 待補 待定 待填 待確認 理由 原因 沒有 "
                            "沒有理由 不知道 略 無 測試 隨便 就是這樣 不用 不需要 放行 略過 忽略".split())
SP_REASON_LEAD = ("todo", "tbd", "fixme", "待補", "待定", "待填", "同上")


def spacing_reason_gap(reason):
    """放行理由說不通的原因（空字串是可以）：不算空白與標點至少 SP_REASON_MIN 個字，而且不是 x、ok、TODO、n/a、同上、待補這類佔位詞。"""
    bare = "".join(ch for ch in (reason or "").translate(SP_HALF).lower() if ch.isalnum())
    if not bare:
        return "是空的"
    if bare in SP_REASON_EMPTY or bare.startswith(SP_REASON_LEAD) or len(set(bare)) == 1:
        return f"「{reason.strip()}」只是佔位詞：請寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    if len(bare) < SP_REASON_MIN:
        return f"「{reason.strip()}」太短：至少 {SP_REASON_MIN} 個字，寫出這裡為什麼不留空白（例如「產品正式名稱」）"
    return ""


def spacing_allowances(pairs):
    """放行參數 [(片段, 理由)] → (放行的片段, 說不通的參數)。片段是空的、理由說不通（spacing_reason_gap）、
    片段本身沒有緊貼處（只寫 AI、3）不放行。"""
    fine, wrong = [], []
    for piece, reason in pairs:
        if not (piece and piece.strip()):
            wrong.append("放行參數沒有寫片段")
        elif not (reason and reason.strip()):
            wrong.append(f"「{piece}」的放行理由是空的")
        elif not spacing_points(piece)[1]:
            wrong.append(f"「{piece}」太短：片段要照檢查訊息列出的那一處寫，至少含交界兩側各一個字（例如「用AI」），只寫「AI」「3」不放行")
        elif spacing_reason_gap(reason):
            wrong.append(f"「{piece}」的放行理由{spacing_reason_gap(reason)}")
        else:
            fine.append(piece)
    return fine, wrong


def spacing_allowed(pieces, used):
    """每個放行片段放掉幾處（片段出現而且真的放掉交界的地方，一次出現算一處）、在哪：[(片段, 幾處, 「第 3、7 行」或空字串)]。
    used 是 spacing_gaps／spacing_html_scan 記下的 (第幾個片段, 行號)。"""
    out = []
    for index, piece in enumerate(pieces):
        lines = [line for which, line in used if which == index]
        shown = sorted(set(lines))
        out.append((piece, len(lines), "第 " + "、".join(str(line) for line in shown[:SP_SHOWN]) + " 行" if shown else ""))
    return out
# ==== spacing-core:text end ====

COPIED_SECTIONS = ("原始逐字稿", "聽錯詞表命中")


def _spacing_hidden(note: str) -> list[tuple[int, int]]:
    """筆記裡不檢查也不補空白的 (起, 迄)：開頭的 YAML、大標題（第一個 # 標題，取自來源檔名）、照抄來源的兩節。"""
    hidden: list[tuple[int, int]] = []
    start = 1 if note.startswith("\ufeff") else 0
    if note.startswith("---", start):
        close = note.find("\n---", start)
        if close >= 0:
            hidden.append((0, close + 4))
    base, lone = list(hidden), set()    # lone：照抄來源那一節裡落單的 ```（到檔尾都沒有成對），不當圍欄
    while True:
        hidden = list(base)
        opened = _spacing_sections(note, hidden, lone)
        if opened is None or opened in lone:
            return hidden
        lone.add(opened)  # 逐字稿裡落單的一行 ``` 不可以把後面自己寫的小節一起藏起來：當成普通的一行重看一次


def _spacing_sections(note: str, hidden: list, lone: set):
    """把大標題與照抄來源的兩節加進 hidden；回傳「在照抄的那一節裡打開、到檔尾都沒關」的 ``` 位置（沒有就是 None）。"""
    at, fenced, copied, titled, opened = 0, False, None, False, None      # copied：(那一節的標題層級, 從哪裡開始)
    for line in note.splitlines(keepends=True):
        if line.strip().startswith("```") and at not in lone:
            fenced = not fenced
            opened = at if fenced and copied else None
        heading = None if fenced else HEADING.match(line.rstrip("\r\n"))
        if heading:
            level = len(heading[1])
            if level == 1 and not titled:
                titled = True
                hidden.append((at, at + len(line)))
            if copied and level <= copied[0]:
                hidden.append((copied[1], at))
                copied = None
            if not copied and heading[2].startswith(COPIED_SECTIONS):
                copied = (level, at)
        at += len(line)
    if copied:
        hidden.append((copied[1], len(note)))
    return opened if fenced else None


def _spacing_view(note: str) -> str:
    """拿去判斷的文字（和筆記等長、換行都在）：不看的那幾段換成 \\x00，裡面的 ``` 也就不會和外面的配成一對。"""
    out, at = [], 0
    for lo, hi in sorted(_spacing_hidden(note)):
        if hi <= at:
            continue
        lo = max(lo, at)
        out.append(note[at:lo])
        out.append(re.sub(r"[^\n]", "\x00", note[lo:hi]))
        at = hi
    out.append(note[at:])
    return "".join(out)


def missing_spaces(note: str, allow=(), used=None) -> list[str]:
    """筆記裡（不含照抄來源的兩節）中文和英文字母、數字之間沒有半形空白的每一小段。used：記下放行掉的 (第幾個片段, 行號)。"""
    return [piece for _, piece in spacing_gaps(_spacing_view(note), (), allow, used)]


def fix_spaces(note: str, allow=()) -> tuple[str, int]:
    """(補好半形空白的筆記, 補了幾處)：只動摘要、重點、待辦這些自己寫的部分。"""
    points = spacing_points(_spacing_view(note), (), allow)[1]
    out, last = [], 0
    for _, _, cut in points:
        out.append(note[last:cut])
        last = cut
    out.append(note[last:])
    return " ".join(out), len(points)


def command_check(args) -> int:
    if not args.note.is_file():
        raise Problem(f"找不到 {args.note}")
    allowed, wrong = spacing_allowances(args.allow_spacing)
    fixed = None
    if args.fix_spacing and not wrong:   # 放行參數不算時不補：想留的那一段也會被補上空白
        try:  # 照位元組讀寫：BOM 與換行寫法原樣留著，只多出補上的空白
            raw = args.note.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise Problem(f"{args.note.name} 不是 UTF-8 文字檔") from None
        raw, fixed = fix_spaces(raw, allowed)
        if fixed:
            args.note.write_bytes(raw.encode("utf-8"))
    text = read_text(args.note)
    kind = front_value(text, "type")
    if kind not in ("voice-memo", "highlights"):
        raise Problem(f"{args.note.name} 不是這支程式建的筆記（開頭的 type 要是 voice-memo 或 highlights）")
    names = front_value(text, "sources") or []
    sources = list(args.transcript) or [args.note.resolve().parent / str(name) for name in names]
    gone = [source for source in sources if not source.is_file()]
    print(f"audio_notes check：{args.note.name}（{'語音備忘' if kind == 'voice-memo' else '精華筆記'}）")
    fails, warns = [], []
    if gone or not sources:
        fails.append("來源逐字稿不在（" + "、".join(source.name for source in gone) + "）：原始逐字稿要留著；"
                     "搬到別處了就用 --transcript 指給它")
    else:
        recorded = front_value(text, "source_sha256") or []
        if not args.transcript and isinstance(recorded, list) and [digest(source) for source in sources] != recorded:
            warns.append("來源逐字稿在骨架建立之後改過（雜湊不同）；時間點照現在的逐字稿核對")
        found = check_memo(text, sources) if kind == "voice-memo" else check_highlights(text, sources)
        fails += found[0]
        warns += found[1]
    if fixed is not None:
        print(f"  --fix-spacing：補了 {fixed} 處半形空白" + ("，已寫回筆記" if fixed else "，筆記沒有改"))
    fails += [f"--allow-spacing：{why}，不放行" for why in wrong]
    if args.fix_spacing and wrong:
        warns.append("--fix-spacing 沒有執行：有放行參數不算，先改好再補（不然想留的那一段也會被補上空白）")
    used: list = []
    gaps = missing_spaces(text, allowed, used)
    lone = spacing_lone_fence(_spacing_view(text))
    if lone:
        warns.append(f"第 {lone} 行的 ``` 沒有成對，不當成程式碼，後面的字照常檢查了中英空白")
    if gaps:
        fails.append(f"中文和英文、數字之間沒有半形空白 {len(gaps)} 處：" + spacing_listed(f"「{g}」" for g in gaps)
                     + "（加 --fix-spacing 會直接補進筆記；大標題、原始逐字稿、「」裡講者的原話、檔名、網址不算也不動；"
                       "確定要照原樣留的加 --allow-spacing 片段 理由）")
    reasons = [reason.strip() for piece, reason in args.allow_spacing if not spacing_allowances([(piece, reason)])[1]]
    warns += [f"中英緊貼照原樣放行：「{piece}」（理由：{reason}）："
              + (f"放行 {count} 處（{where}）" if count else "沒有對到任何一處，片段要和 FAIL 那一行列出的那一處相同")
              for (piece, count, where), reason in zip(spacing_allowed(allowed, used), reasons)]
    left = text.count(PLACEHOLDER)
    if left:
        fails.append(f"還有 {left} 處「{PLACEHOLDER}…）」沒換掉")
    for line in fails:
        print(f"FAIL  {line}")
    for line in warns:
        print(f"WARN  {line}")
    print("RESULT=" + ("FAIL" if fails else "PASS"))
    return 1 if fails else 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    router_args: list[str] = []
    if "--" in argv:
        at = argv.index("--")
        argv, router_args = argv[:at], argv[at + 1:]
    parser = argparse.ArgumentParser(prog=SCRIPT.name, description="語音備忘與精華筆記：建骨架、檢查整理結果")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, said in (("memo", "語音備忘：短口述整理成待辦條列"), ("highlights", "精華筆記：錄影、直播依主題重排")):
        sub = commands.add_parser(name, help=said)
        sub.add_argument("inputs", type=Path, nargs="+", help="逐字稿（可以好幾個 part），或一個音檔／影片")
        sub.add_argument("-o", "--output", type=Path, help="筆記放哪個資料夾（預設和輸入同一個）")
        sub.add_argument("--local-only", action="store_true", help="輸入是音檔時轉給 router：只用本機引擎、不上傳")
        sub.add_argument("--table", type=Path, help="聽錯詞表的位置（預設由 mishear_terms.py 決定）")
        sub.add_argument("--force", action="store_true", help="筆記已經在了也重建（舊的改名留著）")
    check = commands.add_parser("check", help="檢查整理好的筆記")
    check.add_argument("note", type=Path)
    check.add_argument("--transcript", type=Path, action="append", default=[], help="來源逐字稿（預設找筆記旁邊、骨架記下的那幾份）")
    check.add_argument("--fix-spacing", action="store_true",
                       help="先把筆記裡中文緊貼英文、數字的地方補上半形空白（只插入空白；YAML、原始逐字稿與聽錯詞表兩節、〔？…〕、「」裡的原話不動），再檢查")
    check.add_argument("--allow-spacing", nargs=2, action="append", default=[], metavar=("片段", "理由"),
                       help="這一段中英緊貼的字確定要照原樣留；理由至少 4 個字、不收 TODO 這類佔位詞，可重複")
    trad = commands.add_parser("traditional", help="把逐字稿裡含簡體字的行轉成繁體，另存新檔（要 OpenCC；原檔不動）")
    trad.add_argument("transcript", type=Path)
    trad.add_argument("--out", type=Path, help="存到哪裡（預設 <原檔名>_繁體，放在原檔旁邊）")
    args = parser.parse_args(argv)
    args.router_args = router_args
    try:
        if args.command == "check":
            if router_args:
                raise Problem("check 不收 -- 後面的參數")
            return command_check(args)
        if args.command == "traditional":
            if router_args:
                raise Problem("traditional 不收 -- 後面的參數")
            return command_traditional(args)
        return command_make(args, args.command)
    except Problem as exc:
        print(f"[ERR] {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"[ERR] 檔案讀不到或寫不進去：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_NOTES_PY_A290F213C5

# audio-to-md/scripts/audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130'
#!/usr/bin/env python3
"""audio_to_md.py（v1.3.0）：audio-to-md 的本機 Phase 1。

用這台電腦上的 faster-whisper，把錄音或影片裡的聲音（影片會自動取出音軌）轉成帶時間戳的 Markdown 骨架。
骨架預留了校稿、每段摘要與全篇重點的位置，之後交給當前 Codex、Claude 或 AntiGravity 做 Phase 2。

為什麼這樣分工：逐字聽寫耗時但不需要判斷，交給本機模型做（離線、不花 token、不用任何金鑰）；
校對、理解內容、整理重點才需要判斷，留給 Agent，只花少量 token。

faster-whisper 跨平台、只用 CPU 也能跑，內建 PyAV 解碼，不必另外安裝系統的 ffmpeg。
同系列的三支工具：doc-to-md 處理文件文字、vlm-to-md 處理圖片畫面、audio-to-md 處理影音裡的聲音。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Sequence

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, mark_doubtful,
                               render_scaffold, safe_stem, utf8_console, write_transcripts)

utf8_console()

try:
    from faster_whisper import WhisperModel
except ImportError:
    WhisperModel = None
HAS_FW = WhisperModel is not None

AUDIO_EXTS = MEDIA_AUDIO
VIDEO_EXTS = MEDIA_VIDEO
# 中文的品質底線就是 turbo。電腦慢就用 --beam-size 1 加速，模型本身不換成 small 或 base。
DEFAULT_MODEL = "large-v3-turbo"
DEFAULT_CHUNK_MIN = SEGMENT_MINUTES
LOWCONF_THRESHOLD = LOW_LOGPROB
# 拆檔門檻（DEFAULT_SPLIT_MIN、DEFAULT_PART_MIN）放在 audio_to_md_split.py，和 Groq 路線共用。
_TOO_SMALL = ("tiny", "base", "small")


def build_scaffold(stem, source, model, language, duration, segments: Sequence[dict], chunk_min,
                   lowconf_threshold=LOW_LOGPROB, part_info=None) -> str:
    """本機路線的骨架：frontmatter 的 model 寫 faster-whisper，逐字行會去掉頭尾空白。"""
    return render_scaffold("local", stem, source, model, language, duration, segments,
                           chunk_min, shaky_below=lowconf_threshold, part=part_info)


def decoded_with_ffmpeg(media):
    """用 ffmpeg 把聲音解成 16 kHz 單聲道的浮點陣列。有些執行環境的 PyAV 版本和 faster-whisper 對不上
    （直接給檔案路徑會丟 TypeError: … 'metadata_errors'），那時改交陣列。"""
    import subprocess
    import numpy
    done = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(media), "-vn", "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                           "-f", "f32le", "-"], capture_output=True, check=True)
    return numpy.frombuffer(done.stdout, numpy.float32)


def transcribe_any(model, media, **options):
    """model.transcribe(檔案路徑)；這個環境開不了檔（PyAV 版本不合）時改用 ffmpeg 解出來的陣列再試一次。"""
    try:
        return model.transcribe(str(media), **options)
    except TypeError as exc:
        if "metadata_errors" not in str(exc):
            raise
        print("[INFO] 這個執行環境的 PyAV 和 faster-whisper 對不上，改用 ffmpeg 解出聲音再聽寫", file=sys.stderr)
        return model.transcribe(decoded_with_ffmpeg(media), **options)


def context_options(carry_context: bool = False) -> dict:
    """預設每個音訊視窗重新開始（2027-01-01 起）：真人錄音實測，帶前一段文字會漏段、同一個錯字一路複製。
    carry_context 才回到 faster-whisper 原本的行為。和 video-processing-automation 的 transcribe_local.py 同一條規則。"""
    return {} if carry_context else {"condition_on_previous_text": False}


def transcribe(media, *, model_name, lang, device, compute, beam, carry_context=False):
    """執行 faster-whisper，回傳 (片段清單, info)；真正的轉錄發生在逐一讀取片段的時候。"""
    log(f"🎧 載入 faster-whisper 的 {model_name}（{device}／{compute}）")
    log("   （第一次用會先下載模型，turbo 大約 1.5GB，要等幾分鐘）")
    if any(tag in model_name.lower() for tag in _TOO_SMALL):
        log("⚠ 這是比較小的模型：中文錯字會多到校稿也補不回來。"
            "請改回 large-v3-turbo，這是本工具的品質底線。")
    whisper = WhisperModel(model_name, compute_type=compute, device=device)
    log(f"🗣️  轉錄開始：{os.path.basename(media)}")
    pick = None if lang in ("auto", "", None) else lang
    stream, info = transcribe_any(whisper, media, beam_size=beam, vad_filter=True, language=pick, **context_options(carry_context))
    found = []
    for seg in stream:
        score = getattr(seg, "avg_logprob", None)
        found.append({"text": seg.text, "start": seg.start, "end": seg.end, "avg_logprob": score,
                      "compression_ratio": getattr(seg, "compression_ratio", None)})
        if len(found) % 25 == 0:
            log(f"   …目前轉到 {fmt_ts(seg.end, info.duration >= 3600)}")
    return found, info


def process(input_path, out_dir, model, language, device, compute_type, beam_size, chunk_min,
            lowconf_threshold=LOWCONF_THRESHOLD, split_min=DEFAULT_SPLIT_MIN, part_min=DEFAULT_PART_MIN,
            carry_context=False) -> int:
    """跑完本機 Phase 1，回傳結束碼：0 成功，1 失敗。"""
    suffix = os.path.splitext(input_path)[1].lower()
    gates = (
        (not os.path.exists(input_path), f"❌ 輸入檔不存在：{input_path}"),
        (suffix not in AUDIO_EXTS | VIDEO_EXTS,
         f"❌ 不支援 {suffix} 這種格式。可用的音訊有 {sorted(AUDIO_EXTS)}，影片有 {sorted(VIDEO_EXTS)}"),
        (not HAS_FW, "❌ 這個 Python 沒有 faster-whisper：先跑一次技能 scripts/ 裡的 install.sh（Windows 是 install.bat），"
                     "再用它建好的引擎 venv 執行；不要直接 pip install 到系統 Python"),
    )
    for blocked, reason in gates:
        if blocked:
            log(reason)
            return 1

    os.makedirs(out_dir, exist_ok=True)
    media_kind = "影片" if suffix in VIDEO_EXTS else "音訊"
    log(f"🎬 處理 {os.path.basename(input_path)}（{media_kind}；影片會自動取出音軌）")

    pieces, info = transcribe(input_path, device=device, compute=compute_type, beam=beam_size,
                              model_name=model, lang=language, carry_context=carry_context)
    if not pieces:
        log("❌ 一句也沒有轉出來（檔案裡可能沒有人聲，或整段都是靜音）。")
        return 1

    slug = safe_stem(input_path)
    lang_code = getattr(info, "language", language) or "auto"
    total = float(getattr(info, "duration", pieces[-1]["end"]))
    shaky = sum(1 for seg in pieces if is_shaky(seg, lowconf_threshold))
    hourly = total >= 3600
    shown_source = os.path.basename(input_path)
    doubtful = mark_doubtful(pieces, total)

    # 長稿在 Phase 1 就拆成小檔：每個小檔都能在一次校稿裡完整輸出，不會碰到輸出上限而被縮成摘要。
    # 拆檔規則在 audio_to_md_split.py，Groq 路線用的是同一份。
    def render(part_segments: list, part_meta: dict | None = None) -> str:
        return build_scaffold(slug, shown_source, model, lang_code, total, part_segments,
                              chunk_min, lowconf_threshold, part_meta)

    outcome = write_transcripts(
        out_dir, f"{slug}_逐字稿知識庫", f"{slug}_長稿校稿說明.txt", pieces, total,
        chunk_min, split_min, part_min, render, lambda sec: fmt_ts(sec, hourly))

    manifest = {
        "source": input_path,
        "kind": media_kind,
        "engine": "faster-whisper",
        "model": model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": shaky,
        "doubtful_segments": doubtful,
        "split": outcome["split"],
        "parts": [row[0] for row in outcome["written"]],
        "generated_at": datetime.now().isoformat(),
    }
    manifest_path = os.path.join(out_dir, f"{slug}_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    announce_done("✅ 本機 Phase 1 做完了（沒有上傳、沒花 token）", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, out_dir, doubtful=doubtful)
    return 0


_CLI_SUMMARY = ("本機 Phase 1（audio-to-md）：用 faster-whisper 把錄音或影片轉成帶時間戳的逐字稿 Markdown 骨架，"
                "不上傳、不花 token、不需要金鑰。")


def main():
    cli = argparse.ArgumentParser(description=_CLI_SUMMARY)
    cli.add_argument("input", help="錄音或影片檔（mp3、m4a、wav、mp4、mov、mts 等；影片會自動取出音軌）")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--auto", help="舊啟動器會帶的旗標，接受但不改變行為", action="store_true")
    cli.add_argument("--model", help=f"faster-whisper 模型；請維持預設 {DEFAULT_MODEL}（中文品質底線），"
                                     "不要換成 small 或 base", default=DEFAULT_MODEL)
    cli.add_argument("--language", help="語言代碼；預設 auto 由模型判斷，中文可以指定 zh", default="auto")
    cli.add_argument("--device", help="cpu（預設，各平台都能用）或 cuda", default="cpu")
    cli.add_argument("--compute-type", help="int8（預設，最省記憶體）、int8_float16 或 float16", default="int8")
    cli.add_argument("--beam-size", help="搜尋寬度，預設 5；想快一點可以設 1", type=int, default=5)
    cli.add_argument("--chunk-min", help=f"每隔幾分鐘開一個時間段（預設 {DEFAULT_CHUNK_MIN}）",
                     default=DEFAULT_CHUNK_MIN, type=int)
    cli.add_argument("--lowconf-threshold",
                     help=f"avg_logprob 比這個值低的片段加 🔸，提醒 Phase 2 先看（預設 {LOWCONF_THRESHOLD}）",
                     default=LOWCONF_THRESHOLD, type=float)
    cli.add_argument("--split-min",
                     help=f"錄音長於幾分鐘就拆成多個小檔，避免長稿被縮成摘要（預設 {DEFAULT_SPLIT_MIN}；0 代表不拆）",
                     default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min",
                     help=f"拆檔時每個小檔約幾分鐘，會湊成 chunk-min 的倍數（預設 {DEFAULT_PART_MIN}）",
                     default=DEFAULT_PART_MIN, type=int)
    cli.add_argument("--carry-context", action="store_true",
                     help="把前一段辨識出的文字帶進下一段（faster-whisper 原本的行為）；預設不帶")
    cli.add_argument("--fresh-context", action="store_true", help="舊旗標，現在就是預設；給了不會出錯")
    opts = cli.parse_args()

    target = opts.output or os.path.dirname(os.path.abspath(opts.input))
    if opts.carry_context and opts.fresh_context:
        cli.error("--carry-context 和 --fresh-context 相反，只能給一個")
    sys.exit(process(opts.input, target, opts.model, opts.language, opts.device, opts.compute_type,
                     opts.beam_size, opts.chunk_min, opts.lowconf_threshold, opts.split_min, opts.part_min,
                     carry_context=opts.carry_context))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_PY_2FE9C8C130

# audio-to-md/scripts/audio_to_md_auto.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B'
#!/usr/bin/env python3
"""Route audio-to-md: Groq first, then local WhisperX, faster-whisper and MacWhisper (2026-12-15 order).

--local-only never uploads anything, even when a standing cloud-upload approval file
exists or --allow-cloud is given: it runs WhisperX, then faster-whisper, then MacWhisper.
--speakers on (two or more speakers) skips Groq and lets WhisperX transcribe and label
speakers in one run, with no fallback; --speakers auto probes first and behaves like "on"
once two or more main speakers are heard. --speakers auto is deny-by-default: only a
single-speaker result (10) continues in the usual order, which may upload to Groq; any
other result (a probe that could not run: 3 no WhisperX or no shared script, 6 no Hugging
Face token, which the user decided on 2026-12-19 must stop too; diarization failed 7, no
speaker heard 9, a crash, a signal, an unknown code, 21-28) stops with nothing uploaded.
Every fallback prints `fallback=<next> reason=...`;
when the last engine also fails the router prints `engine_failed=<engine> reason=...`.
A child killed by a signal makes the router exit with 128 + the signal number and the
reason reads `<engine>-killed-by-signal-<n>`. WhisperX and MacWhisper run through
wrapper scripts that fold a killed shared script into their own codes (8 and 4), so
those two only show killed-by-signal when the wrapper itself is killed.
When the router itself gets SIGTERM, SIGHUP or SIGINT it passes the signal on to the
running engine itself (the engine stays in the router's process group, so stopping the whole
group, SIGKILL included, ends it too), waits for it, and exits with 128 + the signal number.
Every route receives the same long-transcript split settings (--split-min / --part-min).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time


SCRIPT_DIR = Path(__file__).resolve().parent
GROQ_SCRIPT = SCRIPT_DIR / "audio_to_md_groq.py"
WHISPERX_SCRIPT = SCRIPT_DIR / "audio_to_md_whisperx.py"
LOCAL_SCRIPT = SCRIPT_DIR / "audio_to_md.py"
MACWHISPER_SCRIPT = SCRIPT_DIR / "audio_to_md_macwhisper.py"
# audio_to_md_whisperx.py 的結束代碼 → 改走 faster-whisper 時回報的原因
WHISPERX_EXIT_REASONS = {
    # 1 is Python's own exit code for a crash (for example the wrapper failing to import); "no text" is 11
    1: "whisperx-wrapper-crashed",
    2: "whisperx-bad-input",
    3: "whisperx-runtime-missing-run-install_whisperx.sh",
    4: "whisperx-transcribe-failed",
    5: "whisperx-align-failed-no-align-model-for-language",
    6: "whisperx-hf-token-missing",
    7: "whisperx-diarize-failed-check-model-terms-or-network",
    8: "whisperx-interrupted-killed-or-crashed",
    9: "whisperx-probe-heard-no-speaker-count-unknown",
    11: "whisperx-no-text",
}
WHISPERX_INTERRUPTED = 8
WHISPERX_SINGLE_SPEAKER = 10
# --speakers auto heard two or more main speakers, then WhisperX failed: exit code = 20 + reason code (21-28)
WHISPERX_AFTER_MULTI = 20
# --speakers auto: the probe could not run (no WhisperX or no shared script: 3; no Hugging Face token: 6), so
# nothing was heard. Until 2026-12-19 these went on in the usual order and could upload to Groq; the user decided they
# stop like every other unsettled count. They only get their own hint (install WhisperX or add the token).
WHISPERX_PROBE_NOT_RUN = frozenset({3, 6})
# audio_to_md_macwhisper.py 的結束代碼 → 回報原因
MACWHISPER_EXIT_REASONS = {
    1: "macwhisper-no-text",
    2: "macwhisper-bad-input",
    3: "macwhisper-unavailable",
    4: "macwhisper-transcribe-failed",
}

for _console in (sys.stdout, sys.stderr):
    try:
        # 逐行送出：router 自己的 local-only／route／fallback 行必須早於子程序的輸出，
        # 就算 Agent 用管線擷取也一樣；否則應該在第一行的 local-only=yes upload=no 會被擠到最後。
        _console.reconfigure(line_buffering=True, errors="replace", encoding="utf-8")
    except Exception:
        pass


def exit_status(code: int) -> int:
    """A child killed by a signal comes back as -N; passing that to SystemExit makes the shell see 256 - N
    (-9 became 247). Report it the shell way instead: 128 + the signal number."""
    return 128 - code if code < 0 else code


def signal_reason(engine: str, code: int) -> str | None:
    return f"{engine}-killed-by-signal-{-code}" if code < 0 else None


def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def cloud_is_approved(args: argparse.Namespace) -> bool:
    if args.local_only:
        return False
    if args.allow_cloud:
        return True
    if os.environ.get("AUDIO_TO_MD_ALLOW_CLOUD", "").lower() in {
        "1",
        "true",
        "yes",
    }:
        return True
    approval_files = (
        Path.home() / ".codex" / "audio-to-md" / "cloud-upload-approved",
        Path.home() / ".audio-to-md" / "cloud-upload-approved",
    )
    return any(path.is_file() for path in approval_files)


def run_command(command: list[str], dry_run: bool, capture_stderr: bool = False) -> tuple[int, str]:
    """Run a Phase 1 script. stdout always streams; stderr is echoed after the run when captured.
    A stop signal sent to the router is passed on to the script (see start_child)."""
    if dry_run:
        print("dry-run command=" + shlex.join(command))
        return 0, ""
    return start_child(command, capture_stderr)


# ── 停止訊號轉送（2026-12-19 第三輪審查第 2 條）────────────────────────────────
# router 被 SIGTERM／SIGHUP／SIGINT 結束時，正在跑的引擎（Groq 上傳、WhisperX……）要一起停：訊號轉給引擎
# 本身（Groq 上傳在引擎程序內，引擎一停上傳就斷）；等它結束後 router 以 128＋訊號編號結束。引擎留在 router
# 的程序群組裡（不開新群組），所以整組被 SIGKILL 時也會一起結束（第三輪驗收：開新群組會讓引擎在整組 SIGKILL
# 後脫離、把上傳做完）。限制：只對 router 送訊號時，引擎自己再開的子程序（ffmpeg 轉檔、whisperx-python）
# 要靠引擎轉送，本機處理，不涉及上傳。
# 引擎不理 SIGTERM 時，KILL_GRACE_SECONDS 秒後強制結束引擎本身（引擎再開的 ffmpeg、whisperx-python 是本機處理，靠引擎自己收尾；選檔視窗按停止時最多等 5 秒，所以要比它短）。
FORWARDED_SIGNALS = tuple(getattr(signal, name) for name in ("SIGTERM", "SIGHUP", "SIGINT") if hasattr(signal, name))
KILL_GRACE_SECONDS = 3.0
_CHILD = {"proc": None, "signalled": None}
_STOP = {"signum": None}


def _signal_child(proc, signum) -> None:
    try:
        if os.name == "nt":
            proc.terminate()
        else:
            os.kill(proc.pid, signum)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def _on_stop_signal(signum, frame) -> None:
    _STOP["signum"] = signum
    proc = _CHILD["proc"]
    if proc is not None and proc.poll() is None:
        _signal_child(proc, signum)
        _CHILD["signalled"] = proc


def install_signal_forwarding() -> None:
    for signum in FORWARDED_SIGNALS:
        signal.signal(signum, _on_stop_signal)


def exit_if_stopped() -> None:
    signum = _STOP["signum"]
    if signum is not None:
        print(f"stopped_by_signal={signum} (the running engine got the same signal; nothing else runs)", flush=True)
        raise SystemExit(128 + signum)


def _wait_child(proc) -> str:
    """等引擎結束（有攔 stderr 就一起讀）；收到停止訊號後最多再等 KILL_GRACE_SECONDS 秒，之後強制結束。"""
    deadline = None
    while True:
        try:
            return proc.communicate(timeout=0.2)[1] or ""
        except subprocess.TimeoutExpired:
            signum = _STOP["signum"]
            if signum is None:
                continue
            if _CHILD["signalled"] is not proc:   # 訊號剛好在引擎開起來、還沒登記時到
                _signal_child(proc, signum)
                _CHILD["signalled"] = proc
            deadline = deadline or time.monotonic() + KILL_GRACE_SECONDS
            if time.monotonic() > deadline:
                if os.name == "nt":
                    proc.kill()
                else:
                    _signal_child(proc, signal.SIGKILL)


def start_child(command: list, capture_stderr: bool = False) -> tuple:
    """開一個引擎（留在 router 的程序群組、stdin 關閉），等它結束，回傳 (結束代碼, stderr)；被要求停止時直接結束 router。"""
    exit_if_stopped()
    proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE if capture_stderr else None,
                            text=True, encoding="utf-8", errors="replace")
    _CHILD["proc"] = proc
    try:
        stderr = _wait_child(proc)
    finally:
        _CHILD["proc"] = None
    if stderr:
        sys.stderr.write(stderr)
        sys.stderr.flush()
    exit_if_stopped()
    return proc.returncode, stderr


def groq_failure_reason(stderr: str, code: int) -> str:
    """Turn the Groq script's last [ERR] line (or last stderr line) into a one-line reason."""
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    errors = [line for line in lines if line.startswith("[ERR]")]
    picked = errors[-1] if errors else (lines[-1] if lines else "")
    head = signal_reason("groq", code) or f"groq-exit-{code}"
    if not picked:
        return head
    if picked.startswith("[ERR]"):
        picked = picked[len("[ERR]"):]
    picked = re.sub(r"\s+", " ", picked).strip()
    if len(picked) > 200:
        picked = picked[:197] + "..."
    return f"{head}: {picked}"


def split_args(args: argparse.Namespace) -> list[str]:
    return [
        "--chunk-min",
        str(args.chunk_min),
        "--split-min",
        str(args.split_min),
        "--part-min",
        str(args.part_min),
        "--lowconf-threshold",
        str(args.lowconf_threshold),
    ]


def groq_command(args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        str(GROQ_SCRIPT),
        str(args.input),
        "--model",
        args.groq_model,
        "--language",
        args.language,
        *split_args(args),
        "--prompt",
        args.prompt,
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def whisperx_command(args: argparse.Namespace, speakers: str = "off") -> list[str]:
    command = [
        sys.executable,
        str(WHISPERX_SCRIPT),
        str(args.input),
        "--model",
        args.local_model,
        "--language",
        args.language,
        "--prompt",
        args.prompt,
        "--speakers",
        speakers,
        *split_args(args),
    ]
    if args.min_speakers:
        command.extend(["--min-speakers", str(args.min_speakers)])
    if args.max_speakers:
        command.extend(["--max-speakers", str(args.max_speakers)])
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def whisperx_reason(code: int) -> str:
    return signal_reason("whisperx", code) or WHISPERX_EXIT_REASONS.get(code, f"whisperx-exit-{code}")


def faster_whisper_reason(code: int) -> str:
    return signal_reason("faster-whisper", code) or f"faster-whisper-exit-{code}"


def speakers_auto_stopped(result: int) -> int:
    """--speakers auto ended with anything but "one speaker": stop, upload nothing.

    21-28 means two or more speakers were heard and WhisperX failed afterwards (same rule as --speakers on).
    Anything else (the probe could not run, a signal, a crash, an unknown code) means the speaker count was never
    settled, so it may be a multi-person recording: it must not go to Groq either."""
    if result > WHISPERX_AFTER_MULTI and result - WHISPERX_AFTER_MULTI in WHISPERX_EXIT_REASONS:
        code = result - WHISPERX_AFTER_MULTI
        reason = whisperx_reason(code)
        print(f"[ERR] --speakers auto heard two or more speakers, then WhisperX failed: reason={reason}; "
              "for text without speakers use --speakers off", file=sys.stderr)
        return failed("whisperx", reason, code)
    reason = whisperx_reason(result)
    code = exit_status(result) if result < 256 else WHISPERX_INTERRUPTED
    if result in WHISPERX_PROBE_NOT_RUN:
        print(f"[ERR] --speakers auto could not count the speakers (no WhisperX or no Hugging Face token): "
              f"reason={reason}; nothing was uploaded. Install WhisperX (install_whisperx.sh) or add the Hugging "
              "Face token, or decide yourself: --speakers off for one speaker (add --local-only when the recording "
              "must not be uploaded)", file=sys.stderr)
        return failed("whisperx", reason, code)
    print(f"[ERR] --speakers auto stopped before the speaker count was settled: reason={reason}; "
          "nothing was uploaded; for text without speakers use --speakers off "
          "(add --local-only when the recording must not be uploaded)", file=sys.stderr)
    return failed("whisperx", reason, code)


def single_speaker_route(args: argparse.Namespace) -> str:
    """What --speakers auto does when the probe hears only one main speaker (for the dry-run plan line)."""
    if args.engine == "whisperx":
        return "whisperx only"
    if args.local_only or not cloud_is_approved(args):
        return "whisperx, faster-whisper, macwhisper (no upload)"
    return "groq first (upload approved), then whisperx, faster-whisper, macwhisper"


def speakers_auto_plan(args: argparse.Namespace) -> str:
    """The dry-run line for --speakers auto: every outcome of the probe and where it leads.

    Only "one speaker" follows the usual order (which uploads to Groq when the upload is approved); a probe that
    could not run (no WhisperX, no token) stops like any other unsettled count (the user's decision, 2026-12-19)."""
    usual = single_speaker_route(args)
    return ("probe first; two or more speakers -> whisperx only, never groq; "
            f"one speaker -> {usual}; "
            "probe could not run (no WhisperX, no Hugging Face token), diarization failed, no speaker heard, "
            "crash or signal -> stop, nothing uploaded")


def macwhisper_reason(code: int) -> str:
    return signal_reason("macwhisper", code) or MACWHISPER_EXIT_REASONS.get(code, f"macwhisper-exit-{code}")


def macwhisper_command(args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        str(MACWHISPER_SCRIPT),
        str(args.input),
        "--language",
        args.language,
        "--chunk-min",
        str(args.chunk_min),
        "--split-min",
        str(args.split_min),
        "--part-min",
        str(args.part_min),
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def local_command(args: argparse.Namespace) -> list[str]:
    local_python = shutil.which("audio-to-md-python") or sys.executable
    command = [
        local_python,
        str(LOCAL_SCRIPT),
        str(args.input),
        "--model",
        args.local_model,
        "--language",
        args.language,
        "--device",
        args.device,
        "--compute-type",
        args.compute_type,
        "--beam-size",
        str(args.beam_size),
        *split_args(args),
        *(["--carry-context"] if getattr(args, "carry_context", False) else []),
    ]
    if args.output:
        command.extend(["--output", str(args.output)])
    return command


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Phase 1 router for audio-to-md: try Groq whisper-large-v3-turbo, then local WhisperX, "
            "local faster-whisper large-v3-turbo and MacWhisper. With --local-only nothing is ever uploaded."
        )
    )
    parser.add_argument("input", type=Path, help="Audio or video input")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument(
        "--engine",
        choices=("auto", "groq", "whisperx", "faster-whisper", "macwhisper"),
        default="auto",
        help=("auto = Groq, then WhisperX, faster-whisper and MacWhisper; whisperx / faster-whisper / macwhisper "
              "= that local engine only."),
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help=(
            "Material must not be uploaded: run local WhisperX, then faster-whisper, then MacWhisper, ignoring "
            "--allow-cloud, AUDIO_TO_MD_ALLOW_CLOUD and the standing approval file."
        ),
    )
    parser.add_argument(
        "--speakers",
        choices=("off", "on", "auto"),
        default="off",
        help=(
            "on = two or more speakers: skip Groq, WhisperX transcribes and labels speakers (needs the "
            "Hugging Face token); auto = probe first and do that only when two or more main speakers are heard."
        ),
    )
    parser.add_argument("--min-speakers", type=positive_int, help="Speaker diarization: at least this many.")
    parser.add_argument("--max-speakers", type=positive_int, help="Speaker diarization: at most this many.")
    parser.add_argument(
        "--allow-cloud",
        action="store_true",
        help="Confirm that this input may be uploaded to Groq.",
    )
    parser.add_argument("--language", default="auto")
    parser.add_argument("--groq-model", default="whisper-large-v3-turbo")
    parser.add_argument("--local-model", "--model", dest="local_model", default="large-v3-turbo",
                        help=("Local Whisper model for WhisperX and faster-whisper (MacWhisper keeps its own); "
                              "--model is the older name and never changes the Groq model."))
    parser.add_argument("--chunk-min", type=positive_int, default=6)
    parser.add_argument(
        "--prompt",
        default=(
            "以下可能包含繁體中文、英文或混合語言。繁體中文請保留繁體。"
            "專有名詞：Codex、ChatGPT、OpenAI、NotebookLM、Gemini、"
            "Groq、Whisper、GitHub、Obsidian、Firebase、Netlify、"
            "Python、JavaScript。"
        ),
    )
    parser.add_argument("--device", default="cpu", help="faster-whisper only (WhisperX picks Apple MPS itself).")
    parser.add_argument("--compute-type", default="int8", help="faster-whisper only.")
    parser.add_argument("--beam-size", type=positive_int, default=5, help="faster-whisper only; 1 is faster.")
    parser.add_argument("--lowconf-threshold", default=-0.8, type=float)
    parser.add_argument("--split-min", type=non_negative_int, default=35)
    parser.add_argument("--part-min", type=positive_int, default=18)
    parser.add_argument("--carry-context", action="store_true",
                        help="faster-whisper only: carry the previous window's text into the next one (the old default). "
                             "Default is a fresh start per window. WhisperX always decodes each chunk on its own; Groq is not affected.")
    parser.add_argument("--fresh-context", action="store_true",
                        help="Older flag; it is the default now. Accepted and does nothing more.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--auto", action="store_true",
                        help="Accepted for older launchers; routing is automatic either way.")
    return parser


def run_whisperx(args: argparse.Namespace, speakers: str = "off") -> int:
    label = f" speakers={speakers}" if speakers != "off" else ""
    print(f"route=whisperx model={args.local_model}{label}")
    if not WHISPERX_SCRIPT.is_file() and not args.dry_run:
        # 舊的 zip／Windows 安裝只複製了其他腳本：當成 WhisperX 沒裝，不要誤報成輸入檔有問題
        print(f"[WARN] 找不到 {WHISPERX_SCRIPT.name}（重跑 install.sh／install.bat 會補上）", file=sys.stderr)
        return 3
    result, _ = run_command(whisperx_command(args, speakers), args.dry_run)
    return result


def run_macwhisper(args: argparse.Namespace) -> int:
    print("route=macwhisper")
    if not MACWHISPER_SCRIPT.is_file() and not args.dry_run:
        print(f"[WARN] 找不到 {MACWHISPER_SCRIPT.name}（重跑 install.sh／install.bat 會補上）", file=sys.stderr)
        return 3
    result, _ = run_command(macwhisper_command(args), args.dry_run)
    return result


def done(args: argparse.Namespace, engine: str) -> int:
    print(f"engine_planned={engine}" if args.dry_run else f"engine_used={engine}")
    return 0


def failed(engine: str, reason: str, code: int) -> int:
    """The last engine that was tried failed too: say which one and why, then pass its exit code on
    (a signal as 128 + its number, not the -N that would turn into 256 - N)."""
    print(f"engine_failed={engine} reason={reason}")
    return exit_status(code)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.local_only:
        if args.engine == "groq":
            print("--local-only cannot be combined with --engine groq.", file=sys.stderr)
            return 2
        ignored = " (ignored --allow-cloud)" if args.allow_cloud else ""
        print(f"local-only=yes upload=no{ignored}")
    if args.speakers != "off" and args.engine not in {"auto", "whisperx"}:
        print(f"--speakers {args.speakers} needs WhisperX: use --engine auto or whisperx.", file=sys.stderr)
        return 2
    if args.min_speakers and args.max_speakers and args.min_speakers > args.max_speakers:
        print(f"--min-speakers {args.min_speakers} is more than --max-speakers {args.max_speakers}.", file=sys.stderr)
        return 2
    if args.speakers == "auto" and args.max_speakers == 1:
        print("--speakers auto with --max-speakers 1 can only ever hear one speaker, so a multi-person recording "
              "would go to Groq: use --speakers off for one speaker, --speakers on for two or more.", file=sys.stderr)
        return 2

    if not args.input.is_file():
        if not args.dry_run:
            print(f"Input file does not exist: {args.input}", file=sys.stderr)
            return 2
        print(f"warning=input-missing path={args.input}")

    speakers = args.speakers
    if speakers == "auto" and not args.dry_run:
        result = run_whisperx(args, "auto")
        if result == 0:
            return done(args, "whisperx")
        if result != WHISPERX_SINGLE_SPEAKER:
            # 預設擋下：只有單人照一般順序。探測沒跑起來（3、6，2026-12-19 使用者決定）、說話者分辨失敗（7）、
            # 沒聽到任何人（9）、已聽到多人後失敗、被訊號結束、當掉或不認得的代碼，人數都沒定下來或已經是兩位以上，
            # 一律不上傳
            return speakers_auto_stopped(result)
        speakers = "off"
    if speakers in {"on", "auto"}:
        # --speakers on, or a dry run of auto: WhisperX does transcription and speakers together, no fallback
        if speakers == "on" and args.engine == "auto":
            print("skip=groq reason=speakers-on")
        if speakers == "auto":
            print(f"speakers_auto_plan={speakers_auto_plan(args)}")
        result = run_whisperx(args, speakers)
        if result == 0 and speakers == "auto":
            # dry run of auto: the probe decides at run time (the same line as transcribe_preferred.py)
            print("engine_planned=decided-by-probe")
            return 0
        if result == 0:
            return done(args, "whisperx")
        print(f"[ERR] --speakers {speakers} needs WhisperX and it failed: reason={whisperx_reason(result)}; "
              "for text without speakers use --speakers off", file=sys.stderr)
        return failed("whisperx", whisperx_reason(result), result)

    if args.engine == "faster-whisper":
        print(f"route=faster-whisper model={args.local_model}")
        result, _ = run_command(local_command(args), args.dry_run)
        return done(args, "faster-whisper") if result == 0 else failed(
            "faster-whisper", faster_whisper_reason(result), result)

    if args.engine == "whisperx":
        result = run_whisperx(args)
        return done(args, "whisperx") if result == 0 else failed("whisperx", whisperx_reason(result), result)

    if args.engine == "macwhisper":
        result = run_macwhisper(args)
        return done(args, "macwhisper") if result == 0 else failed("macwhisper", macwhisper_reason(result), result)

    if args.engine in {"auto", "groq"} and (args.local_only or not cloud_is_approved(args)):
        if args.engine == "groq":
            print(
                "Cloud upload approval is required. Use --allow-cloud or "
                "AUDIO_TO_MD_ALLOW_CLOUD=1.",
                file=sys.stderr,
            )
            return 2
        reason = "local-only" if args.local_only else "cloud-upload-not-approved"
        print(f"skip=groq reason={reason}")
    else:
        print(f"route=groq model={args.groq_model}")
        groq_result, groq_stderr = run_command(groq_command(args), args.dry_run, capture_stderr=True)
        if groq_result == 0:
            return done(args, "groq")
        if args.engine == "groq":
            return failed("groq", groq_failure_reason(groq_stderr, groq_result), groq_result)
        print(f"fallback=whisperx reason={groq_failure_reason(groq_stderr, groq_result)}")

    result = run_whisperx(args)
    if result == 0:
        return done(args, "whisperx")
    print(f"fallback=faster-whisper reason={whisperx_reason(result)}")
    print(f"route=faster-whisper model={args.local_model}")
    local_result, _ = run_command(local_command(args), args.dry_run)
    if local_result == 0:
        return done(args, "faster-whisper")
    print(f"fallback=macwhisper reason={faster_whisper_reason(local_result)}")
    mac_result = run_macwhisper(args)
    if mac_result == 0:
        return done(args, "macwhisper")
    return failed("macwhisper", macwhisper_reason(mac_result), mac_result)


if __name__ == "__main__":
    install_signal_forwarding()
    code = main()
    exit_if_stopped()
    raise SystemExit(code)
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_AUTO_PY_776D58184B
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_auto.py"

# audio-to-md/scripts/audio_to_md_groq.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099'
#!/usr/bin/env python3
"""
audio_to_md_groq.py -- the Groq cloud route of audio-to-md Phase 1.

Sends one audio or video file to Groq's OpenAI-compatible transcription endpoint and turns the reply
into the very same Markdown scaffold the local faster-whisper route writes: identical long-recording
split (audio_to_md_split.py), identical 🔸 marks for low-confidence segments. Run it only when the user
has agreed to cloud transcription, and never for material that must stay on this machine.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, mark_doubtful,
                               render_scaffold, safe_stem, utf8_console, write_transcripts)

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
DEFAULT_MODEL = "whisper-large-v3-turbo"
DEFAULT_CHUNK_MIN = SEGMENT_MINUTES
SIZE_LIMIT_MB = 24.0
LOWCONF_THRESHOLD = LOW_LOGPROB   # 與本機路線共用門檻：avg_logprob 低於它就標 🔸

AUDIO_EXTS = MEDIA_AUDIO
VIDEO_EXTS = MEDIA_VIDEO
# Groq 轉錄端點只收這幾種（官方文件：flac mp3 mp4 mpeg mpga m4a ogg wav webm）。其餘格式
# （mov、mkv、mts、aiff、wma、aac、opus…）直接送只會被退回、白白上傳一次，所以先用 ffmpeg 轉成 mp3。
GROQ_NATIVE_EXTS = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}

utf8_console()


def load_api_key() -> str:
    env_key = os.environ.get("GROQ_API_KEY")
    if env_key is not None and env_key != "":
        if env_key.strip():
            return env_key.strip()
        sys.exit("[ERR] GROQ_API_KEY 只有空白：不上傳，改走本機。")
    key_file = Path.home() / ".codex" / "secrets" / "groq_api_key"
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        if key:
            return key
        sys.exit("[ERR] ~/.codex/secrets/groq_api_key 是空的：不上傳，改走本機。")
    sys.exit(
        "[ERR] 找不到 Groq 憑證：請設定 Groq 轉錄憑證，或存到 "
        "~/.codex/secrets/groq_api_key 並設為 600 權限。"
    )


def needs_transcode(path: Path, size_mb: float) -> bool:
    return size_mb > SIZE_LIMIT_MB or path.suffix.lower() not in GROQ_NATIVE_EXTS


def compress_audio(src: Path, tmp: Path) -> Path:
    """壓成 16kHz mono 32kbps mp3 寫到 tmp（呼叫端負責刪）。"""
    if not shutil.which("ffmpeg"):
        sys.exit("[ERR] 檔案超過 Groq 上傳大小或格式 Groq 不收，需要 ffmpeg 轉檔，但找不到 ffmpeg。")
    cmd = [
        "ffmpeg", "-i", str(src),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k",
        "-y", str(tmp),
    ]
    log("[INFO] 先轉成 16kHz mono 32kbps mp3（檔案較大或格式 Groq 不收）...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"[ERR] ffmpeg 壓縮失敗：\n{result.stderr[-800:]}")
    size_mb = tmp.stat().st_size / 1024 / 1024
    log(f"[INFO] 壓縮完成：{size_mb:.1f} MB")
    return tmp


def build_multipart(audio_path: Path, model: str, language: str, prompt: str) -> tuple[bytes, str]:
    boundary = "----AudioToMdGroqBoundary7MA4YWxkTrZu0gW"
    crlf = b"\r\n"
    parts: list[bytes] = []

    def add_field(name: str, value: str) -> None:
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{name}"'.encode())
        parts.append(b"")
        parts.append(value.encode("utf-8"))

    add_field("model", model)
    add_field("response_format", "verbose_json")
    add_field("timestamp_granularities[]", "segment")
    add_field("timestamp_granularities[]", "word")
    if language and language != "auto":
        add_field("language", language)
    if prompt:
        add_field("prompt", prompt)

    safe_name = "audio" + audio_path.suffix.lower()
    parts.append(f"--{boundary}".encode())
    parts.append(
        (
            f'Content-Disposition: form-data; name="file"; '
            f'filename="{safe_name}"'
        ).encode("utf-8")
    )
    parts.append(b"Content-Type: application/octet-stream")
    parts.append(b"")
    parts.append(audio_path.read_bytes())
    parts.append(f"--{boundary}--".encode())
    parts.append(b"")

    return crlf.join(parts), f"multipart/form-data; boundary={boundary}"


def transcribe_groq(input_path: Path, model: str, language: str, prompt: str) -> dict:
    """上傳並回傳 Groq JSON。轉檔產生的暫存 mp3 不論成功、失敗或中途結束都會刪掉。"""
    api_key = load_api_key()
    size_mb = input_path.stat().st_size / 1024 / 1024
    log(f"[INFO] Groq STT：{input_path.name}，{size_mb:.1f} MB，模型 {model}")
    if not needs_transcode(input_path, size_mb):
        return _post(input_path, api_key, model, language, prompt)
    fd, name = tempfile.mkstemp(prefix="audio-to-md-groq-", suffix=".mp3")
    os.close(fd)
    tmp_path = Path(name)
    try:
        compress_audio(input_path, tmp_path)
        if tmp_path.stat().st_size / 1024 / 1024 > SIZE_LIMIT_MB:
            sys.exit("[ERR] 壓縮後仍超過上傳上限，請先手動切段。")
        return _post(tmp_path, api_key, model, language, prompt)
    finally:
        try:
            tmp_path.unlink()
        except OSError:
            pass


def _post(upload_path: Path, api_key: str, model: str, language: str, prompt: str) -> dict:
    body, content_type = build_multipart(upload_path, model, language, prompt)
    req = urllib.request.Request(
        GROQ_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": content_type,
            "User-Agent": "audio-to-md-groq/1.0",
            "Accept": "application/json",
        },
        method="POST",
    )
    log("[INFO] 上傳到 Groq 轉錄中...")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        sys.exit(f"[ERR] Groq API 錯誤 {e.code}：{err_body}")
    except urllib.error.URLError as e:
        sys.exit(f"[ERR] 網路錯誤：{e}")


def normalize_segments(data: dict) -> list[dict]:
    segments = data.get("segments") or []
    if segments:
        normalized = []
        for s in segments:
            text = str(s.get("text", "")).strip()
            if not text:
                continue
            logprob = s.get("avg_logprob")
            normalized.append({
                "start": float(s.get("start", 0)),
                "end": float(s.get("end", 0)),
                "text": text,
                "avg_logprob": float(logprob) if isinstance(logprob, (int, float)) else None,
                "compression_ratio": s.get("compression_ratio"),
            })
        return normalized
    text = str(data.get("text", "")).strip()
    duration = float(data.get("duration") or 0)
    return [{"start": 0.0, "end": duration, "text": text, "avg_logprob": None}] if text else []


is_low_confidence = is_shaky   # 舊名稱，保留給外部呼叫


def build_scaffold(stem, source, model, language, duration, segments: list[dict], chunk_min,
                   lowconf_threshold=LOW_LOGPROB, part_info=None) -> str:
    """Groq 路線的骨架：frontmatter 的 model 寫 groq，逐字行照 Groq 回傳的文字原樣放。"""
    return render_scaffold("groq", stem, source, model, language, duration, segments,
                           chunk_min, shaky_below=lowconf_threshold, part=part_info)


def process(args: argparse.Namespace) -> int:
    media = Path(args.input).expanduser()
    if not media.exists():
        sys.exit(f"[ERR] 找不到輸入檔：{media}")
    suffix = media.suffix.lower()
    if suffix not in AUDIO_EXTS | VIDEO_EXTS:
        sys.exit(f"[ERR] 不支援的格式：{suffix}")
    target = Path(args.output).expanduser() if args.output else media.parent
    target.mkdir(parents=True, exist_ok=True)

    reply = transcribe_groq(media, args.model, args.language, args.prompt)
    slug = safe_stem(str(media))
    pieces = normalize_segments(reply)
    if not pieces:
        sys.exit("[ERR] Groq 沒有回傳可用轉錄內容。")
    total = float(reply.get("duration") or max(seg["end"] for seg in pieces))
    lang_code = reply.get("language", "auto") if args.language == "auto" else args.language
    hourly = total >= 3600
    shaky = sum(1 for seg in pieces if is_shaky(seg, args.lowconf_threshold))
    doubtful = mark_doubtful(pieces, total, args.prompt)

    def render(part_segments: list, part_meta: dict | None) -> str:
        return build_scaffold(slug, media.name, args.model, lang_code, total, part_segments,
                              args.chunk_min, args.lowconf_threshold, part_meta)

    outcome = write_transcripts(
        str(target), f"{slug}_groq_逐字稿知識庫", f"{slug}_groq_長稿校稿說明.txt",
        pieces, total, args.chunk_min, args.split_min, args.part_min,
        render, lambda sec: fmt_ts(sec, hourly))
    part_names = [row[0] for row in outcome["written"]]

    raw_json = target / f"{slug}_groq.json"
    raw_json.write_text(json.dumps(reply, ensure_ascii=False, indent=2), encoding="utf-8")
    produced = part_names + ([outcome["guide"]] if outcome["guide"] else []) + [raw_json.name]
    manifest = {
        "source": str(media),
        "kind": "影片" if suffix in VIDEO_EXTS else "音訊",
        "engine": "groq",
        "model": args.model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": shaky,
        "doubtful_segments": doubtful,
        "words": len(reply.get("words") or []),
        "split": outcome["split"],
        "parts": part_names,
        "generated_at": datetime.now().isoformat(),
        "outputs": produced,
    }
    (target / f"{slug}_groq_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    announce_done("✅ Groq 雲端轉錄的 Phase 1 做完了", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, target, extras=(f"   • Groq 原始 JSON：{raw_json}",),
                  doubtful=doubtful)
    return 0


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(
        description="Groq 雲端路線（audio-to-md Phase 1）：把錄音或影片上傳到 Groq 轉成 Markdown 逐字稿骨架。")
    cli.add_argument("input", help="要轉的錄音或影片檔")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--model", help=f"Groq 的語音轉文字模型（預設 {DEFAULT_MODEL}）", default=DEFAULT_MODEL)
    cli.add_argument("--language", help="語言代碼；中文建議 zh，也可以填 auto", default="zh")
    cli.add_argument("--chunk-min", help="每隔幾分鐘開一個時間段", default=DEFAULT_CHUNK_MIN, type=int)
    cli.add_argument("--split-min",
                     help=f"錄音長於幾分鐘就拆成多個小檔（預設 {DEFAULT_SPLIT_MIN}；0 代表不拆）",
                     default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min",
                     help=f"拆檔時每個小檔約幾分鐘，會湊成 chunk-min 的倍數（預設 {DEFAULT_PART_MIN}）",
                     default=DEFAULT_PART_MIN, type=int)
    cli.add_argument("--lowconf-threshold",
                     help=f"avg_logprob 比這個值低的片段加 🔸（預設 {LOWCONF_THRESHOLD}）",
                     default=LOWCONF_THRESHOLD, type=float)
    cli.add_argument(
        "--prompt",
        help="給 Groq Whisper 參考的詞彙提示。",
        default=(
            "以下為繁體中文口語內容。專有名詞：Codex、ChatGPT、OpenAI、"
            "NotebookLM、Gemini、Groq、Whisper、GitHub、Obsidian、"
            "Firebase、Netlify、Python、JavaScript。"
        ),
    )
    return cli


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_GROQ_PY_F42408E099

# audio-to-md/scripts/audio_to_md_macwhisper.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_macwhisper.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_macwhisper.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_MACWHISPER_PY_36A90F6724'
#!/usr/bin/env python3
"""audio-to-md 的 MacWhisper 路線（Phase 1 最後一個備援）：本機 MacWhisper 轉出字幕檔，再整理成同格式的 Markdown 骨架。

全域聽寫順序是 Groq → WhisperX → faster-whisper → MacWhisper；前面三個都不能用時 router 才會走到這裡。
轉錄交給 video-processing-automation 的共用腳本 transcribe_macwhisper.py（MacWhisper 的 `mw` 指令、
WhisperKit 本機模型），只在裝了 MacWhisper、而且指令列能用的 Mac 上有效。不上傳任何東西。
MacWhisper 的時間碼曾經偏移幾秒，共用腳本會把超過 2 秒的空隙印成警告，校稿時對照原檔。
字幕檔沒有信心分數，所以這條路線的 🔸 只有 mark_doubtful 看文字標出來的那種。

  python3 audio_to_md_macwhisper.py talk.m4a [-o 輸出資料夾] [--language zh]

結束代碼：0 成功；1 沒轉出文字；2 輸入檔有誤；3 MacWhisper 不能用（沒裝、沒有 mw 指令、mw 不能執行或找不到共用腳本）；
4 MacWhisper 轉錄失敗。能不能用由 availability() 判斷：選檔視窗的 --check 與 install.sh 的最後檢查都呼叫它，
三處說法一致。共用腳本回 2（輸入檔前面已經檢查過，所以是 mw 不能執行或啟動不了）也算 3。
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, MEDIA_AUDIO, MEDIA_VIDEO, SEGMENT_MINUTES,
                               announce_done, fmt_ts, log, mark_doubtful, render_scaffold, safe_stem,
                               utf8_console, write_transcripts)

utf8_console()

SCRIPT_DIR = Path(__file__).resolve().parent
_SHARED = Path("video-processing-automation") / "scripts" / "transcribe_macwhisper.py"
# 和 WhisperX 路線一樣：從技能資料夾執行時用旁邊的 video-processing-automation，複製到安裝資料夾時改找三個 Agent 的入口
SHARED_CANDIDATES = (
    SCRIPT_DIR.parents[1] / _SHARED,
    Path.home() / ".codex" / "skills" / _SHARED,
    Path.home() / ".claude" / "skills" / _SHARED,
    Path.home() / ".gemini" / "config" / "skills" / _SHARED,
)
SHARED_SCRIPT = next((p for p in SHARED_CANDIDATES if p.is_file()), SHARED_CANDIDATES[0])
EXIT_NO_TEXT, EXIT_BAD_INPUT, EXIT_UNAVAILABLE, EXIT_TRANSCRIBE = 1, 2, 3, 4
SRT_TIME = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")
# 不用空格分詞的文字：中文、日文假名（平假名、片假名）、全形標點與擴充漢字。字幕折行時這些字前後不補空格；
# 英文、數字、其他拉丁字母與韓文（韓文用空格分詞）照樣補一個空格
WIDE = re.compile(r"[\u3000-\u30ff\u31f0-\u31ff\u3400-\u9fff\uf900-\ufaff\uff00-\uffef\U00020000-\U0003ffff]")


def load_shared():
    """載入共用的 transcribe_macwhisper.py，借用它找 mw 的方法與預設模型，不另寫一份；載入失敗回傳 None。"""
    if not SHARED_SCRIPT.is_file():
        return None
    spec = importlib.util.spec_from_file_location("shared_transcribe_macwhisper", SHARED_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:  # noqa: BLE001
        return None
    return module


def availability() -> tuple:
    """(能不能用, 說明, 共用模組, mw 路徑)。和實際轉錄用同一套找法：共用腳本要在，mw 要找得到、也要能執行。

    共用腳本的 find_binary() 在 mw 存在但不能執行時也會回傳路徑（好讓它自己報錯），所以這裡另外檢查執行權限：
    以前 --check 說能用、實際轉錄卻回 4（第二輪審查第 10 條）。"""
    shared = load_shared()
    if shared is None:
        return False, f"找不到共用腳本 {SHARED_SCRIPT.name}（要有 video-processing-automation 技能）", None, None
    binary = shared.find_binary() if hasattr(shared, "find_binary") else None
    if not binary:
        return False, "找不到 MacWhisper 的 mw 指令（選配；裝 MacWhisper 並確認 `mw --help` 能跑）", shared, None
    if not os.access(binary, os.X_OK):
        return False, f"MacWhisper 的 mw 指令不能執行：{binary}", shared, binary
    return True, str(binary), shared, binary


def _seconds(hours: str, minutes: str, seconds: str, millis: str) -> float:
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis.ljust(3, "0")) / 1000


def join_wrapped(lines: list[str]) -> str:
    """字幕檔會把長句折成幾行；接縫任一邊是中文、日文假名或全形標點就直接接起來，其他（英文、標點後接英文、
    韓文）補一個空格。"""
    text = ""
    for line in (raw.strip() for raw in lines):
        if not line:
            continue
        if text and not (WIDE.match(text[-1]) or WIDE.match(line[0])):
            text += " "
        text += line
    return text


def segments_from_srt(srt_text: str) -> list[dict]:
    """SRT 每一段變成骨架的一行：start、end、text；字幕沒有信心分數，avg_logprob 一律是 None。"""
    pieces = []
    for block in re.split(r"\r?\n\s*\r?\n", srt_text.strip()):
        lines = block.splitlines()
        for index, line in enumerate(lines):
            stamp = SRT_TIME.search(line)
            if not stamp:
                continue
            text = join_wrapped(lines[index + 1:])
            if text:
                parts = stamp.groups()
                pieces.append({"start": _seconds(*parts[:4]), "end": _seconds(*parts[4:]), "text": text,
                               "avg_logprob": None})
            break
    return pieces


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="audio-to-md 的 MacWhisper 本機路線（Phase 1 最後一個備援）。")
    cli.add_argument("input", help="錄音或影片檔")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--language", default="auto", help="語言代碼；auto 由 MacWhisper 判斷，中文可以指定 zh")
    cli.add_argument("--chunk-min", default=SEGMENT_MINUTES, type=int)
    cli.add_argument("--split-min", default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min", default=DEFAULT_PART_MIN, type=int)
    return cli


def process(args: argparse.Namespace) -> int:
    media = Path(args.input).expanduser()
    suffix = media.suffix.lower()
    if not media.is_file():
        log(f"❌ 輸入檔不存在：{media}")
        return EXIT_BAD_INPUT
    if suffix not in MEDIA_AUDIO | MEDIA_VIDEO:
        log(f"❌ 不支援 {suffix} 這種格式")
        return EXIT_BAD_INPUT
    ok, note, shared, _ = availability()
    if not ok:
        log(f"❌ MacWhisper 不能用：{note}")
        return EXIT_UNAVAILABLE

    target = Path(args.output).expanduser() if args.output else media.parent
    target.mkdir(parents=True, exist_ok=True)
    slug = safe_stem(str(media))
    srt_path = target / f"{slug}_macwhisper.srt"
    log("🎧 MacWhisper 轉錄中（本機 WhisperKit 模型，不上傳）")
    code = subprocess.run([sys.executable, str(SHARED_SCRIPT), str(media), "--out", str(srt_path),
                           "--language", args.language], check=False, stdin=subprocess.DEVNULL).returncode
    if code == 2:
        # 輸入檔前面已經檢查過：共用腳本回 2 是 mw 不能執行、找不到或啟動不了，屬於「不能用」，不是轉錄失敗
        log("❌ MacWhisper 不能用：共用腳本說 mw 指令不能執行或啟動不了（結束代碼 2）")
        return EXIT_UNAVAILABLE
    if code:
        log(f"❌ MacWhisper 轉錄失敗（共用腳本結束代碼 {code}）")
        return EXIT_TRANSCRIBE
    pieces = segments_from_srt(srt_path.read_text(encoding="utf-8"))
    if not pieces:
        log("❌ 一句也沒有轉出來（檔案裡可能沒有人聲，或整段都是靜音）。")
        return EXIT_NO_TEXT

    model = getattr(shared, "DEFAULT_MODEL", "macwhisper")
    total = max(p["end"] for p in pieces)
    hourly = total >= 3600
    doubtful = mark_doubtful(pieces, total)

    def render(part_segments: list, part_meta: dict | None = None) -> str:
        return render_scaffold("macwhisper", slug, media.name, model, args.language, total, part_segments,
                               args.chunk_min, part=part_meta)

    outcome = write_transcripts(
        str(target), f"{slug}_macwhisper_逐字稿知識庫", f"{slug}_macwhisper_長稿校稿說明.txt",
        pieces, total, args.chunk_min, args.split_min, args.part_min, render, lambda sec: fmt_ts(sec, hourly))
    part_names = [row[0] for row in outcome["written"]]
    manifest = {
        "source": str(media),
        "kind": "影片" if suffix in MEDIA_VIDEO else "音訊",
        "engine": "macwhisper",
        "model": model,
        "language": args.language,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": 0,
        "doubtful_segments": doubtful,
        "split": outcome["split"],
        "parts": part_names,
        "generated_at": datetime.now().isoformat(),
        "outputs": part_names + ([outcome["guide"]] if outcome["guide"] else []) + [srt_path.name],
    }
    (target / f"{slug}_macwhisper_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    announce_done("✅ MacWhisper 本機 Phase 1 做完了（沒有上傳、沒花 token）", fmt_ts(total, hourly), args.language,
                  len(pieces), 0, outcome, target,
                  extras=(f"   • MacWhisper 字幕檔：{srt_path}", "   • MacWhisper 的時間碼偶爾偏移幾秒，校稿時對照原檔。"),
                  doubtful=doubtful)
    return 0


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_MACWHISPER_PY_36A90F6724

# audio-to-md/scripts/audio_to_md_split.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_split.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA'
#!/usr/bin/env python3
"""audio-to-md 的共用模組：四條 Phase 1 路線（Groq 雲端、本機 WhisperX、faster-whisper、MacWhisper）都從這裡取同一套規則。

內容分五塊：
  1. 小工具：主控台改用 UTF-8、印訊息、檔名清理、時間戳格式、支援的副檔名。
  2. 長稿分檔：錄音超過 split_min 分鐘就照 part_min 拆成幾個小檔（part_min 會湊成 chunk_min 的整數倍），
     另外寫一份給人看的「長稿校稿說明」；split_min 設 0 代表永遠不拆。
  3. 骨架開頭的校稿規則（proofread_header）：各路線共用，只有「Phase 1 的文字從哪裡來」那幾句看引擎而定。
  4. 骨架本體（render_scaffold）：frontmatter、時間段標題、逐字行與文末重點欄的格式。
  5. 聽寫可能編出來的句子（mark_doubtful）：借用字幕路線的判斷，這裡只負責把結果標回逐字行。

只依賴標準函式庫。audio_to_md.py、audio_to_md_groq.py、audio_to_md_whisperx.py 與 audio_to_md_macwhisper.py 都會 import
這個檔，安裝時要放在同一個資料夾。
規則集中在這裡，就不會發生一條路線改了、另一條忘了跟上。
"""
from __future__ import annotations

import importlib.util
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from itertools import groupby
from pathlib import Path
from typing import Callable

# ── 1. 小工具 ──────────────────────────────────────────────────────────────

MEDIA_AUDIO = frozenset({".mp3", ".m4a", ".wav", ".flac", ".aac", ".ogg", ".opus", ".wma", ".aiff"})
MEDIA_VIDEO = frozenset({".mp4", ".mov", ".mts", ".m2ts", ".mkv", ".webm", ".avi", ".flv", ".wmv", ".m4v"})
SEGMENT_MINUTES = 6        # 逐字稿每隔幾分鐘開一個時間段（每段配一格段落摘要）
LOW_LOGPROB = -0.8         # 片段的 avg_logprob 比這個低就加 🔸，請 Phase 2 先看

_NOT_FILENAME_SAFE = re.compile(r"[^\w一-鿿\-]+")


def utf8_console() -> None:
    """Windows 主控台預設 cp1252，印中文會丟 UnicodeEncodeError；輸出被導到檔案時也一樣，所以一律改成 UTF-8。"""
    for handle in (sys.stdout, sys.stderr):
        try:
            handle.reconfigure(errors="replace", encoding="utf-8")
        except Exception:
            pass


def log(message: str) -> None:
    print(message, flush=True)


def safe_stem(path: str) -> str:
    """取輸入檔的主檔名當輸出檔名的開頭；中英數字、底線與連字號以外的字元都換成底線。

    同一個資料夾裡還有主檔名相同的另一個錄音或影片（meeting.mp3 和 meeting.wav）時，加上副檔名
    （meeting-mp3、meeting-wav），兩支的輸出才不會互相覆寫（第三輪審查第 10 條）。"""
    name, suffix = os.path.splitext(os.path.basename(path))
    slug = _NOT_FILENAME_SAFE.sub("_", name).strip("_")
    slug = slug if slug else "audio"
    if suffix and _has_media_twin(path, name):
        slug += "-" + (_NOT_FILENAME_SAFE.sub("_", suffix[1:].lower()) or "media")
    return slug


def _has_media_twin(path: str, name: str) -> bool:
    """同資料夾裡有沒有另一個主檔名相同的錄音或影片。"""
    folder = os.path.dirname(os.path.abspath(path))
    own = os.path.basename(path)
    try:
        entries = os.listdir(folder)
    except OSError:
        return False
    media = MEDIA_AUDIO | MEDIA_VIDEO
    for entry in entries:
        stem, ext = os.path.splitext(entry)
        if entry != own and stem == name and ext.lower() in media and os.path.isfile(os.path.join(folder, entry)):
            return True
    return False


def fmt_ts(sec: float, with_hour: bool) -> str:
    """秒數轉成 mm:ss；with_hour 為真時是 hh:mm:ss。"""
    hours, rest = divmod(int(sec), 3600)
    minutes, seconds = divmod(rest, 60)
    if with_hour:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


# ── 2. 長稿分檔 ────────────────────────────────────────────────────────────

DEFAULT_SPLIT_MIN = 35   # 錄音長於這麼多分鐘才拆檔；0 表示不拆
DEFAULT_PART_MIN = 18    # 拆檔時每個小檔的目標長度（分鐘），實際會湊成時間段長度的倍數


def plan_parts(segments: list, duration: float, chunk_min: int,
               split_min: int, part_min: int) -> tuple[bool, int, list[list]]:
    """決定要不要拆，回傳 (拆不拆, 每檔幾分鐘, 每個小檔各自的 segments)；不拆時清單裡只有一份完整的 segments。"""
    step = max(1, int(chunk_min))
    blocks = 1 if part_min <= 0 else max(1, round(part_min / step))
    minutes_per_part = blocks * step
    if split_min <= 0 or duration <= split_min * 60:
        return False, minutes_per_part, [list(segments)]
    width = minutes_per_part * 60
    groups: dict[int, list] = defaultdict(list)
    for seg in segments:
        groups[int(seg["start"] // width)].append(seg)
    return True, minutes_per_part, [groups[slot] for slot in sorted(groups)]


def build_guide(duration: float, written: list) -> str:
    """拆檔後附上的純文字說明：一次只校一個檔、每檔校完先自檢、最後照順序接起來。"""
    lines = [
        "【長稿分檔：怎麼校這幾個檔】",
        "",
        f"這段錄音約 {int(round(duration / 60))} 分鐘，篇幅較長，Phase 1 已經把它拆成 {len(written)} 個小檔。",
        "拆開是為了不讓 AI 因為稿子太長，就自己縮寫成摘要、弄丟時間戳或改掉原話。",
        "",
        "照順序排好的檔案：",
    ]
    lines.extend(f"  {fname}　（{first}–{last}）" for fname, _count, first, last in written)
    lines.extend([
        "",
        "步驟（一次只交一個檔，不要把幾個 part 一起貼）：",
        "  1. 先把 part1 交給當前 Agent，對它說：",
        "     「請校對這份逐字稿：一字不漏、不要改寫成摘要、每個時間戳都留著。<part1 路徑>」",
        "  2. 校好的版本存成 part1 的 _校稿.md，接著跑完工自檢：",
        "     python3 <audio-to-md>/scripts/check_proofread.py <part1 原稿> <part1 _校稿.md> --final",
        "     看到 RESULT=PASS，這個 part 才算完成。",
        "  3. 換 part2，照第 1、2 步再做一次，直到每個 part 都校完。",
        "  4. 把各 part 的校稿版照 part 編號順序頭尾相連，就是整份逐字稿。",
        "     （各 part 的時間戳本來就是連續的，直接接上即可。）",
        "",
        "為什麼要拆：",
        "  整份長稿塞進一次回覆會超過輸出長度上限，AI 可能悄悄改交摘要，",
        "  時間戳跟著不見、內容也被壓短。拆成小檔後，每一檔都能在一次回覆裡完整校完，",
        "  逐字稿就不會縮水；這是靠檔案結構解決，不是靠提示詞拜託 AI。",
    ])
    return "\n".join(lines) + "\n"


def write_transcripts(
    out_dir: str,
    md_base: str,
    guide_name: str,
    segments: list,
    duration: float,
    chunk_min: int,
    split_min: int,
    part_min: int,
    render: Callable[[list, dict | None], str],
    fmt: Callable[[float], str],
) -> dict:
    """把骨架寫進 out_dir：短稿一個檔；長稿拆成多個 part 檔，再加一份說明。回傳寫了哪些檔。

    md_base：不含副檔名的檔名主體，例如 `<stem>_逐字稿知識庫` 或 `<stem>_groq_逐字稿知識庫`。
    render(這個檔的 segments, part_info 或 None)：產生這個檔的 Markdown。
    fmt(秒數)：產生時間戳字串。
    """
    os.makedirs(out_dir, exist_ok=True)
    do_split, part_minutes, parts = plan_parts(segments, duration, chunk_min, split_min, part_min)
    written: list[tuple] = []

    def save(text: str, filename: str) -> None:
        with open(os.path.join(out_dir, filename), "w", encoding="utf-8") as fh:
            fh.write(text)

    if not do_split:
        filename = f"{md_base}.md"
        save(render(list(segments), None), filename)
        written.append((filename, len(segments), fmt(0), fmt(duration)))
    else:
        count = len(parts)
        for number, chunk in enumerate(parts, 1):
            first, last = fmt(chunk[0]["start"]), fmt(chunk[-1]["end"])
            filename = f"{md_base}_part{number}of{count}.md"
            meta = {"idx": number, "total": count, "start": first, "end": last, "guide": guide_name}
            save(render(chunk, meta), filename)
            written.append((filename, len(chunk), first, last))
        save(build_guide(duration, written), guide_name)

    return {
        "split": do_split,
        "part_minutes": part_minutes,
        "written": written,
        "guide": guide_name if do_split else None,
    }


def announce_done(headline: str, length_text: str, lang: str, count: int, shaky: int,
                  outcome: dict, out_dir, extras: tuple = (), doubtful: int | None = None) -> None:
    """Phase 1 結束時的報告：寫了哪些檔、下一步怎麼做；最後一行固定是 [DONE] 行，給啟動器與 Agent 辨識。"""
    files = outcome["written"]
    log("")
    log(headline)
    made_up = "" if doubtful is None else f"｜🔸 可能是聽寫編的 {doubtful} 個"
    log(f"   • 長度 {length_text}｜語言 {lang}｜片段 {count} 個｜🔸 低信心 {shaky} 個{made_up}")
    if outcome["split"]:
        log(f"   • 稿子較長，已拆成 {len(files)} 個小檔（每檔約 {outcome['part_minutes']} 分鐘），免得被 AI 縮成摘要：")
        for fname, n_seg, first, last in files:
            log(f"     - {fname}（{first}–{last}，{n_seg} 段）")
        log(f"   • 怎麼校這些檔：{outcome['guide']}")
    else:
        log(f"   • 逐字稿骨架：{os.path.join(str(out_dir), files[0][0])}")
    for line in extras:
        log(line)
    log("")
    if outcome["split"]:
        log("👉 下一步是 Phase 2：part 檔一次交一個給當前 Agent 校稿，校完再換下一個，最後照順序接回整份。")
        log("   每個檔都這樣說：「請校對這份逐字稿：一字不漏、不要改寫成摘要、每個時間戳都留著。<part 路徑>」")
    else:
        log("👉 下一步是 Phase 2（只花少量 token）：在當前 Codex、Claude 或 AntiGravity 裡說")
        log(f"   「請校對並完成這份逐字稿知識庫：一字不漏、不要改寫成摘要、時間戳都留著。"
            f"{os.path.join(str(out_dir), files[0][0])}」")
    log(f"[DONE] Phase 1 done. output dir: {out_dir}")


# ── 3. 各路線共用的骨架開頭 ───────────────────────────────────────────────
# 骨架裡的佔位字「（當前 Agent 將填入」與留痕格式「（查證：原「…」→「…」）」是
# check_proofread.py 判斷的依據，改字前先改那支檢查器。

_RULES = (
    "> [!danger] 先讀這一段：逐字稿只校不縮\n"
    "> 稿子可能很長，Phase 2 的工作是**校對**，不是寫摘要。\n"
    "> 1. **每一行時間戳都留著**：`**[時間戳]**` 開頭的行一行都不能少，行內的話不刪、不併到別行、"
    "不改寫成書面語。能改的只有五件事：簡體轉繁體、確定是錯的字、標點、斷句、多人對話時在句首標講者。\n"
    "> 2. **摘要是加上去的，不是換上去的**：重點只寫在每段的「段落摘要」欄，原本的逐字一句都不拿掉。\n"
    "> 3. **一段一段改**：每次只動一個 `## ⏱ 時間段`，用 Edit 逐段處理；不要整份重寫——"
    "長稿一次輸出會碰到長度上限，模型就會悄悄改成摘要、時間戳也跟著掉。\n"
    "> 4. **一次回覆只交一段**：同一次回覆不塞兩段以上。斷句只加標點和換行，不增、不減、不換任何字，"
    "語助詞、重複、口頭禪都照留。\n"
    "> 5. **收尾自檢兩個數字**：校稿後 `**[` 開頭的行數不能少於原稿，也不能少於開頭 YAML 的 `segments`；"
    "字數（漢字、假名、外文單字）至少是原稿的 0.95 倍，任何一段少了一成以上就是被縮寫了，那段重做。"
    "跑 `scripts/check_proofread.py <原稿> <校稿> --final`，看到 RESULT=PASS 才算完成。\n"
    "> 6. **另存新檔**：校好的版本存成 `_校稿.md`，原始骨架留著給自檢比對。\n\n"
)

_SOURCE = {
    "local": (
        "> [!info] Phase 1 已在本機做完，接下來交給當前 Agent\n"
        "> 本機 faster-whisper 已把聲音轉成文字（沒有上傳、不花 token）。"
        "接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "whisperx": (
        "> [!info] Phase 1 已在本機用 WhisperX 做完，接下來交給當前 Agent\n"
        "> 本機 WhisperX 已把聲音轉成文字（沒有上傳、不花 token）；有分辨說話者時，逐字行開頭的"
        "「**說話者 A**：」是模型依聲音分的代號，校稿時依內容換成真名或保留代號，不要刪掉。"
        "接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "macwhisper": (
        "> [!info] Phase 1 已在本機用 MacWhisper 做完，接下來交給當前 Agent\n"
        "> 本機 MacWhisper 已把聲音轉成文字（沒有上傳、不花 token）；它是最後一個備援，通常是前面的引擎都不能用。"
        "MacWhisper 的時間碼偶爾偏移幾秒，校稿時對照原檔。接著在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
    "groq": (
        "> [!warning] 這份是雲端轉錄的\n"
        "> 音訊或影片已上傳到 Groq 轉成文字。只在使用者同意雲端轉錄時走這條路；"
        "不能上傳的素材請改用本機轉錄（`--local-only`）。\n\n"
        "> [!info] Phase 1 已由 Groq 做完，接下來交給當前 Agent\n"
        "> 之後的步驟和本機轉錄出來的骨架完全一樣，在 Codex、Claude 或 AntiGravity 裡做 Phase 2：\n"
    ),
}

_TODO = (
    "> 1) 校對：簡轉繁（台灣用語）、改錯字、補標點、斷句，意思不能變。\n"
    "> 2) 填好每段的「段落摘要」。3) 最後寫「全篇重點／待辦／金句」。\n\n"
)

_TWO_LAYERS = (
    "> [!tip] 兩層校對：先順語句，再查專有名詞\n"
    "> **第一層（語句）**：簡繁、錯字、標點、斷句、講者。不替講者補話、不改寫他沒說的內容；"
    "聽不清楚就標「（聽不清）」。\n"
    "> **第二層（專有名詞）**：轉錄最常出錯的是把少見的名字自信地寫成發音相近的常見詞。"
    "挑候選時看這個詞在句子裡扮演什麼角色，不是看信心分數："
    "當主詞而且後面接的是要人去做的動作、後面跟著「教授／公司／遊戲／書」這類身分或類別、"
    "前面有「叫做」「就是」帶出來、你自己也不確定真的存在的人名地名品牌書名機構，以及標了 🔸 的片段。\n"
    "> 候選通常有 5 到 20 個，逐一上網查：查到更可信的寫法才改，並留下紀錄，"
    "例如 `（查證：原「蒙特梭力」→「蒙特梭利」）`；查不到就保留原字，標 `⚠️ 專名待查證`；"
    "沒有上網查的工具就全部標 `⚠️ 專名待查證`，不要憑感覺改。每一處修改都要有外部依據和紀錄。\n"
)

_LOWCONF = {
    "local": "> 🔸 表示 Whisper 對這一句把握較低（avg_logprob 偏低），先看這些句子。\n",
    "groq": "> 🔸 表示 Groq 回傳的 avg_logprob 偏低，先看這些句子；把握低不代表可以刪改。\n",
    "whisperx": "> 🔸 表示 WhisperX 對這一句所在的片段把握較低（avg_logprob 偏低），先看這些句子。\n",
    "macwhisper": "> MacWhisper 的字幕檔沒有信心分數，這份的 🔸 都是下面這一種；專有名詞一樣照第二層逐一查。\n",
}

_DOUBTFUL = (
    "> 🔸 的上一行有 `<!-- 🔸 理由 -->` 時，這一句可能沒人講、是聽寫編的（重複的也可能真的有人連講）："
    "回聽那幾秒再決定。有人講就照一般規則校；確定沒人講也不刪字，句尾加 `（查證：原音沒有這一句）`；"
    "沒辦法回聽就留著 🔸，列給使用者。\n\n"
)


def proofread_header(engine: str) -> str:
    """骨架開頭的校稿規則；engine 是 "local"（faster-whisper）、"whisperx"、"macwhisper" 或 "groq"。"""
    if engine not in _SOURCE:
        raise ValueError(f"unknown engine: {engine}")
    return _RULES + _SOURCE[engine] + _TODO + _TWO_LAYERS + _LOWCONF[engine] + _DOUBTFUL


# ── 4. 骨架本體 ────────────────────────────────────────────────────────────
# 下面幾段字串是 Phase 2 與 check_proofread.py 共同依賴的格式：時間戳行 `**[mm:ss]**`、
# 時間段標題 `## ⏱ 起–迄`、佔位字「（當前 Agent 將填入」、欄位（若有）（1-3 句）。改動前先看檢查器。

FILL_IN = "當前 Agent 將填入"

_SECTION_BOX = (
    "> [!note] 段落摘要\n"
    f"> **摘要**：（{FILL_IN}這段的 2-3 句重點）\n"
    f"> **關鍵字**：（{FILL_IN} 4-8 個檢索關鍵字）"
)

_PART_BANNER = (
    "> [!important] 📄 長稿分檔：第 {idx} / {total} 部分（{start}–{end}）\n"
    "> **只校「這一個檔」**，校完換下一個 part；最後依 part 順序首尾相接＝完整稿。做法見 `{guide}`。\n\n"
)

_CLOSING_BOX = (
    "\n---\n\n"
    "## 📌 全篇重點（當前 Agent 填）\n\n"
    "> [!note] 重點 / 待辦 / 金句\n"
    f"> **3-5 個重點**：（{FILL_IN}）\n"
    "> **待辦或行動項**：（若有）\n"
    "> **可摘金句**：（1-3 句）\n"
)

# 每條路線在骨架裡的差異：frontmatter 的 model 前綴、時間段下方的 HTML 註解、逐字行要不要去頭尾空白。
_ROUTE_STYLE = {
    "local": ("faster-whisper",
              "原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；每個 **[時間戳]** 行獨立保留",
              True),
    "groq": ("groq", "原始逐字：逐行校稿，禁止刪句或跨時間戳搬移文字", False),
    "whisperx": ("whisperx",
                 "原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；說話者代號跟著原來那一行",
                 True),
    "macwhisper": ("macwhisper",
                   "原始逐字：逐行校稿，禁止跨行合併、禁止刪句、禁止跨時間戳搬移文字；每個 **[時間戳]** 行獨立保留",
                   True),
}


def is_shaky(seg: dict, cutoff: float) -> bool:
    """Phase 1 對這個片段沒把握（avg_logprob 有值且低於 cutoff）時為真。"""
    score = seg.get("avg_logprob")
    return score is not None and score < cutoff


def render_scaffold(route: str, slug: str, origin: str, asr_model: str, lang: str,
                    total_sec: float, pieces: list, section_min: int,
                    shaky_below: float = LOW_LOGPROB, part: dict | None = None) -> str:
    """組出一份逐字稿骨架。route 是 "local"、"whisperx"、"macwhisper" 或 "groq"；part 有值時代表這是長稿的其中一個小檔。"""
    prefix, html_note, trim = _ROUTE_STYLE[route]
    hourly = total_sec >= 3600
    window = max(1, int(section_min)) * 60
    shown_name = slug.replace("_", " ")
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    meta = (
        ("title", f'"{shown_name}"'),
        ("source", f'"{origin}"'),
        ("type", "AV-transcript-pending"),
        ("model", f"{prefix} / {asr_model}"),
        ("language", lang),
        ("duration", f'"{fmt_ts(total_sec, hourly)}"'),
        ("segments", len(pieces)),
        ("generated_at", f'"{stamp}"'),
        ("lang_out", "zh-TW"),
    )
    out = ["---\n", *(f"{key}: {value}\n" for key, value in meta), "---\n\n",
           f"# {shown_name}｜影音逐字稿知識庫\n\n"]
    if part:
        out.append(_PART_BANNER.format(**part))
    out.append(proofread_header(route))

    for slot, members in groupby(pieces, key=lambda seg: int(seg["start"] // window)):
        opens = fmt_ts(slot * window, hourly)
        closes = fmt_ts(min((slot + 1) * window, total_sec), hourly)
        out.append(f"\n## ⏱ {opens}–{closes}\n\n{_SECTION_BOX}\n\n<!-- {html_note} -->\n\n")
        for seg in members:
            said = seg["text"].strip() if trim else seg["text"]
            doubts = seg.get("doubts")
            if doubts:
                out.append(f"<!-- 🔸 {'；'.join(doubts)} -->\n")
            badge = "🔸" if doubts or is_shaky(seg, shaky_below) else ""
            out.append(f"**[{fmt_ts(seg['start'], hourly)}]** {badge}{said}\n\n")

    out.append(_CLOSING_BOX)
    return "".join(out)


# ── 5. 聽寫可能編出來的句子 ─────────────────────────────────────────────────
# 判斷的唯一主版本是 video-processing-automation 的 review_subtitle_terms.py（字幕確認表也用它）：句型與門檻
# 要改就改那一支，這裡不另寫。找法和 WhisperX、MacWhisper 路線一樣：先看旁邊的技能，腳本被複製到安裝資料夾時
# 改找三個 Agent 的 skills 入口。

_JUDGE = Path("video-processing-automation") / "scripts" / "review_subtitle_terms.py"
JUDGE_CANDIDATES = (
    *(folder / _JUDGE for folder in list(Path(__file__).resolve().parents)[2:3]),
    Path.home() / ".codex" / "skills" / _JUDGE,
    Path.home() / ".claude" / "skills" / _JUDGE,
    Path.home() / ".gemini" / "config" / "skills" / _JUDGE,
)
# 只收這三類。英文、數字、稀疏段是字幕確認表才要的；個資不標（逐字稿不是要公開的成品）；把握低由 is_shaky 管
DOUBT_LABELS = ("雜訊:", "重複:", "內容一直重複:")
# 字幕沒有說話者，對方分不出附和，所以這一條由這裡看：兩個人講同一句，這麼多字以內（英文一個單字算一個）算附和；
# 更長還一字不差的，多半是同一句被聽寫抄了好幾次、又被分給不同人，照標
ECHO_MAX_WORDS = 8
ECHO_MAX_TIMES = 3   # 同一句在附近已經出現這麼多次，就算輪流講也不像附和，照標
ECHO_NEARBY = 6      # 「附近」是往前幾行，和對方比對重複的範圍相同


def load_judge() -> Callable:
    """載入字幕路線的 review_rows；沒裝那個技能就丟 FileNotFoundError。"""
    script = next((path for path in JUDGE_CANDIDATES if path.is_file()), None)
    if script is None:
        raise FileNotFoundError("找不到 video-processing-automation 技能")
    spec = importlib.util.spec_from_file_location("audio_to_md_judge", script)
    module = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True   # 不在對方的技能資料夾留 __pycache__
    sys.path.insert(0, str(script.parent))                           # 它會 import 同資料夾的模組
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(script.parent))
        sys.dont_write_bytecode = keep
    return module.review_rows


def _srt_clock(sec: float) -> str:
    millis = max(0, round(sec * 1000))
    return f"{fmt_ts(millis // 1000, True)},{millis % 1000:03d}"


def find_doubts(pieces: list, hourly: bool, prompt: str) -> dict[int, list[str]]:
    """把逐字行排成字幕交給 review_rows，回傳 {第幾行（從 0）: [理由]}；理由裡的段號換成時間戳。"""
    spoken = [index for index, seg in enumerate(pieces) if seg["text"].strip()]
    lines = [pieces[index] for index in spoken]
    cues = "\n\n".join(
        f"{number}\n{_srt_clock(seg['start'])} --> {_srt_clock(seg['end'])}\n{' '.join(seg['text'].split())}"
        for number, seg in enumerate(lines, 1))
    # 對方看「字幕的中點落在哪個聽寫段落」；這裡一行就是一段，只給中點前後 1 毫秒，零長度或重疊的片段才不會標到隔壁行
    scores = {"segments": [{"start": middle - 0.001, "end": middle + 0.001,
                            "compression_ratio": seg.get("compression_ratio")}
                           for seg in lines for middle in [(seg["start"] + seg["end"]) / 2]]}

    def is_echo(seg: dict, label: str) -> bool:
        """這個「重複」其實是另一個人的附和（兩人都說「對啊」）；有一邊不知道是誰講的就不算。"""
        found = re.match(r"重複:和第 (\d+) 段", label)
        if not found or len(re.findall(r"[A-Za-z'’]+|\w", seg["text"])) > ECHO_MAX_WORDS:
            return False
        here = next(index for index, line in enumerate(lines) if line is seg)
        words = [re.sub(r"[\W_]+", "", line["text"]).casefold() for line in lines[max(0, here - ECHO_NEARBY):here + 1]]
        same = words[:-1].count(words[-1])   # 和對方一樣不看標點、大小寫
        if same >= ECHO_MAX_TIMES:
            return False
        speakers = {seg.get("speaker"), lines[int(found[1]) - 1].get("speaker")}
        return len(speakers) == 2 and None not in speakers

    def timestamp(found: re.Match) -> str:
        return f" [{fmt_ts(lines[int(found[1]) - 1]['start'], hourly)}] 那一句"

    doubts = {}
    for number, _timecode, _body, labels in load_judge()(cues, [], True, [prompt], scores):
        reasons = [re.sub(r"第 (\d+) 段", timestamp, label.replace("雜訊:", "", 1))
                   for label in labels
                   if label.startswith(DOUBT_LABELS) and not is_echo(lines[int(number) - 1], label)]
        if reasons:
            doubts[spoken[int(number) - 1]] = reasons
    return doubts


def mark_doubtful(pieces: list, total_sec: float, prompt: str = "") -> int | None:
    """在可能是聽寫編出來的片段加上 doubts（理由清單），回傳標了幾個；文字與時間都不動。

    要在加說話者代號、拆檔之前呼叫：判斷會看整支錄音是不是一直在講那件事。prompt 是這次聽寫用的提示詞。
    借不到判斷或它出錯時印一行說明、回傳 None，逐字稿照常產出。"""
    try:
        doubts = find_doubts(pieces, total_sec >= 3600, prompt)
    except (Exception, SystemExit) as exc:  # noqa: BLE001 - 轉錄已經做完，借來的判斷出錯或自己結束，都不能讓逐字稿消失
        log(f"[INFO] 略過「可能是聽寫編的」標記（罐頭句、一直重複、提示詞外漏、夾雜其他文字）：{exc}；逐字稿照常產出")
        return None
    for index, reasons in doubts.items():
        pieces[index]["doubts"] = reasons
    return len(doubts)
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_SPLIT_PY_8E40B69ABA

# audio-to-md/scripts/audio_to_md_whisperx.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_whisperx.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_whisperx.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_WHISPERX_PY_3BB10B1D84'
#!/usr/bin/env python3
"""audio-to-md 的 WhisperX 路線（Phase 1）：本機轉錄，可同時分辨說話者，產出和其他路線同格式的 Markdown 骨架。

轉錄本身交給 video-processing-automation 的共用腳本 transcribe_whisperx.py，用共用 runtime `whisperx-python`
執行（安裝：video-processing-automation/scripts/install_whisperx.sh）。不上傳任何東西；分辨說話者時
需要 Hugging Face token（只讀 HF_TOKEN 或 ~/.codex/secrets/huggingface_api_key，不印出）。

  python3 audio_to_md_whisperx.py talk.m4a [-o 輸出資料夾] [--language zh]
  python3 audio_to_md_whisperx.py interview.m4a --speakers on      # 逐字行前加「**說話者 A**：」
  python3 audio_to_md_whisperx.py interview.m4a --speakers auto    # 先探測，兩位以上主要說話者才分辨

結束代碼：0 成功；11 沒轉出文字（1 留給 Python 自己當掉，例如這支腳本一載入就失敗，router 報 whisperx-wrapper-crashed）；
10 只在 --speakers auto 時：探測只聽到一位主要說話者，沒有轉錄，交回 router
走一般路線；9 只在 --speakers auto 時：探測沒聽到任何說話者，人數不明；2–7 沿用 transcribe_whisperx.py
（2 輸入或參數、3 runtime 不能用、4 轉錄、5 對齊、6 沒有 token、7 說話者分辨）；
8 轉錄中斷：共用腳本被訊號結束（例如被系統砍掉、當掉）、回了不認得的代碼，或這支腳本自己出了例外。
--speakers auto 探測到兩位以上之後才失敗時，結束代碼是 20 加上原因代碼（例如 24、28、31）：router 看到就照
--speakers on 的規則停下，不改走 Groq 或沒有說話者的引擎。router 對 --speakers auto 是預設擋下：只有 10（單人）
會照一般順序；其他代碼（包括探測根本沒跑起來的 3 沒裝 WhisperX 或找不到共用腳本、6 沒有 Hugging Face token，
這兩種 2026-12-19 使用者決定也要停；7 說話者分辨失敗、9 人數不明）一律停下、不上傳。
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from audio_to_md_split import (DEFAULT_PART_MIN, DEFAULT_SPLIT_MIN, LOW_LOGPROB, MEDIA_AUDIO, MEDIA_VIDEO,
                               SEGMENT_MINUTES, announce_done, fmt_ts, is_shaky, log, mark_doubtful,
                               render_scaffold, safe_stem, utf8_console, write_transcripts)

utf8_console()

SCRIPT_DIR = Path(__file__).resolve().parent
_SHARED = Path("video-processing-automation") / "scripts" / "transcribe_whisperx.py"
# 從技能資料夾執行時用旁邊的 video-processing-automation；zip 或 Windows 安裝把腳本複製到
# ~/.codex/audio-to-md 時，改找三個 Agent 的 skills 入口
SHARED_CANDIDATES = (
    SCRIPT_DIR.parents[1] / _SHARED,
    Path.home() / ".codex" / "skills" / _SHARED,
    Path.home() / ".claude" / "skills" / _SHARED,
    Path.home() / ".gemini" / "config" / "skills" / _SHARED,
)
SHARED_SCRIPT = next((p for p in SHARED_CANDIDATES if p.is_file()), SHARED_CANDIDATES[0])
WHISPERX_PYTHON_FALLBACKS = (
    Path.home() / ".local" / "share" / "agent-tools" / "python-tools" / "bin" / "whisperx-python",
    Path.home() / ".codex" / "python-tools" / "bin" / "whisperx-python",
)
DEFAULT_MODEL = "large-v3-turbo"
EXIT_NO_TEXT = 11   # 1 是 Python 當掉（載入失敗）的結束代碼，不拿來表示「沒轉出文字」
EXIT_RUNTIME = 3
EXIT_INTERRUPTED = 8    # 共用腳本被訊號結束、回了不認得的代碼，或這支腳本自己出例外
EXIT_NO_SPEAKERS = 9    # --speakers auto：探測沒聽到任何說話者，人數不明（不能當成單人送 Groq）
EXIT_SINGLE_SPEAKER = 10
EXIT_AFTER_MULTI = 20   # --speakers auto 已確定兩位以上、之後才失敗：20 + 原因代碼（2–8、11）
SHARED_EXIT_CODES = frozenset({2, 3, 4, 5, 6, 7})   # transcribe_whisperx.py 自己定義的失敗代碼
STRONG_PUNCT = set("。！？!?…")
# 英文句號也算句末，但這些縮寫與單一字母縮寫（J.）後面通常還有話，不斷行；句尾常見的 etc.、a.m. 不列
ABBREVIATIONS = frozenset({"mr.", "mrs.", "ms.", "dr.", "prof.", "sr.", "jr.", "st.", "vs.", "e.g.", "i.e.",
                           "no.", "fig.", "approx."})
LINE_MAX_SECONDS = 30.0
LINE_PAUSE_SECONDS = 1.5
# 和 video-processing-automation 的 transcribe_preferred.py 一模一樣的規則（2026-12-19 第二輪審查後改）：
# 每位說話者的說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒)) 就算一位，兩位以上就是多人。沒有 10 秒的絕對門檻；
# 3% 最多算到 30 秒（第三輪審查建議：一小時訪談裡訪問者只講 100 秒也要算一位）
MAIN_SPEAKER_SHARE = 0.03
MAIN_SPEAKER_MIN_SECONDS = 1.0
MAIN_SPEAKER_SHARE_CAP_SECONDS = 30.0


def find_whisperx_python() -> str | None:
    found = shutil.which("whisperx-python")
    if found:
        return found
    return next((str(p) for p in WHISPERX_PYTHON_FALLBACKS if p.is_file() and os.access(p, os.X_OK)), None)


def main_speaker_count(turns: list[dict]) -> int:
    """主要說話者有幾位：說話時間 ≥ max(1 秒, min(總說話時間 × 3%, 30 秒)) 的說話者才算一位（只講一兩句的笑聲、
    片頭配音、分辨誤差不算）。沒有絕對秒數的斷崖：不會因為某人跨過 10 秒，另一位就突然不算。

    以前先用 10 秒絕對門檻，12＋8 秒、110＋9 秒的兩人對話都被當成單人送去 Groq（第二輪審查第 1 條）。
    和 transcribe_preferred.py 的 main_speaker_count 必須完全一致，兩邊的測試用同一組案例。"""
    totals: dict[str, float] = {}
    for turn in turns:
        totals[turn["speaker"]] = totals.get(turn["speaker"], 0.0) + max(0.0, float(turn["end"]) - float(turn["start"]))
    share = min(sum(totals.values()) * MAIN_SPEAKER_SHARE, MAIN_SPEAKER_SHARE_CAP_SECONDS)
    threshold = max(MAIN_SPEAKER_MIN_SECONDS, share)
    return sum(1 for seconds in totals.values() if seconds >= threshold)


def speaker_range_problem(speakers: str, min_speakers: int | None, max_speakers: int | None) -> str | None:
    """人數範圍有問題時回傳原因（router 與這支腳本都用它，結束代碼 2）。

    下限大於上限沒辦法分辨；--speakers auto 搭配 --max-speakers 1 時探測最多只會聽到一位，永遠判成單人，
    多人錄音就會被送去 Groq，所以直接拒絕。"""
    if min_speakers and max_speakers and min_speakers > max_speakers:
        return f"--min-speakers {min_speakers} 大於 --max-speakers {max_speakers}"
    if speakers == "auto" and max_speakers == 1:
        return ("--speakers auto 搭配 --max-speakers 1 只會探測到一位、永遠判成單人："
                "單人錄音用 --speakers off，多人錄音用 --speakers on")
    return None


def normalize_shared_code(code: int) -> int:
    """共用腳本的結束代碼收斂成 0、2–7 或 8（轉錄中斷）。

    被訊號結束是負數（-9 加上 20 會變成 11，被誤當成別的代碼）、Python 例外是 1（和「沒轉出文字」撞號），
    Windows 當掉是很大的數字：這些都對到同一個「轉錄中斷」，router 才不會誤判成單人或探測沒跑起來。"""
    if code == 0 or code in SHARED_EXIT_CODES:
        return code
    return EXIT_INTERRUPTED


def ends_sentence(token: str) -> bool:
    """這個字之後換行嗎：中文。！？…與英文 ! ? 一定換；英文句號也換，但 Mr.、e.g.、J. 這類縮寫不換。"""
    word = token.strip()
    if not word:
        return False
    if word[-1] in STRONG_PUNCT:
        return True
    if word[-1] != ".":
        return False
    core = word.lower().lstrip("\"'(（「『")
    if core in ABBREVIATIONS:
        return False
    # 單一字母加句號（J.）多半是人名縮寫；英文的 I. 是「我」，照樣當句末
    return not (len(core) == 2 and core[0].isascii() and core[0].isalpha() and core != "i.")


def lines_from_words(data: dict) -> list[dict]:
    """把 WhisperX 的逐字結果切成逐字稿的一行一行：句末標點（中文。！？…、英文 . ! ?，縮寫除外，見
    ends_sentence）、換人、停頓超過 1.5 秒或滿 30 秒就換行。

    每行帶 start／end／text／avg_logprob（取所在 segment 的值，給 🔸 用）與 speaker（有分辨時）。"""
    segments = data.get("segments") or []
    words = data.get("words") or []

    def segment_logprob(time: float):
        for seg in segments:
            if seg["start"] - 0.05 <= time <= seg["end"] + 0.05:
                return seg.get("avg_logprob")
        return None

    lines: list[dict] = []
    current: list[dict] = []

    def flush():
        if current:
            text = "".join(w["word"] for w in current).strip()
            if text:
                lines.append({"start": current[0]["start"], "end": current[-1]["end"], "text": text,
                              "avg_logprob": segment_logprob(current[0]["start"]),
                              "speaker": current[0].get("speaker")})
            current.clear()

    for word in words:
        if current and (word.get("speaker") != current[-1].get("speaker")
                        or word["start"] - current[-1]["end"] > LINE_PAUSE_SECONDS
                        or word["end"] - current[0]["start"] > LINE_MAX_SECONDS):
            flush()
        current.append(word)
        if ends_sentence(word["word"]):
            flush()
    flush()
    return lines


def label_lines(lines: list[dict], labels: dict[str, str]) -> list[dict]:
    """有說話者時，每行前面加「**說話者 A**：」；同一人連續說的行也都加，校稿時不會搞混。"""
    for line in lines:
        name = labels.get(line.get("speaker") or "")
        if name:
            line["text"] = f"**{name}**：{line['text']}"
    return lines


def run_shared(command: list[str]) -> int:
    log("🎧 WhisperX 轉錄中（第一次會下載對齊模型，中文約 1.2GB）")
    code = subprocess.run(command, check=False).returncode
    if normalize_shared_code(code) == EXIT_INTERRUPTED:
        log(f"❌ WhisperX 共用腳本中斷（結束代碼 {code}：被訊號結束、當掉或沒預期的錯誤）")
    return normalize_shared_code(code)


def build_parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="audio-to-md 的 WhisperX 本機路線（Phase 1），可分辨說話者。")
    cli.add_argument("input", help="錄音或影片檔")
    cli.add_argument("-o", "--output", help="輸出到哪個資料夾（不填就放在輸入檔旁邊）", default=None)
    cli.add_argument("--model", default=DEFAULT_MODEL)
    cli.add_argument("--language", default="auto", help="語言代碼；auto 由模型判斷，中文可以指定 zh")
    cli.add_argument("--prompt", default="", help="專有名詞提示（initial_prompt）")
    cli.add_argument("--speakers", choices=("off", "on", "auto"), default="off")
    cli.add_argument("--min-speakers", type=int)
    cli.add_argument("--max-speakers", type=int)
    cli.add_argument("--chunk-min", default=SEGMENT_MINUTES, type=int)
    cli.add_argument("--split-min", default=DEFAULT_SPLIT_MIN, type=int)
    cli.add_argument("--part-min", default=DEFAULT_PART_MIN, type=int)
    cli.add_argument("--lowconf-threshold", default=LOW_LOGPROB, type=float)
    return cli


def process(args: argparse.Namespace) -> int:
    """跑 WhisperX 路線並回傳結束代碼。--speakers auto 已經聽到兩位以上之後的任何失敗（包括例外）都回 20＋原因，
    router 才會照 --speakers on 停下，不改走 Groq。"""
    state = {"multi": False}
    try:
        code = transcribe(args, state)
    except Exception as exc:  # noqa: BLE001 - 任何例外都要保留「已聽到多人」的標記
        log(f"❌ WhisperX 路線中斷：{type(exc).__name__}: {exc}")
        code = EXIT_INTERRUPTED
    except KeyboardInterrupt:
        log("❌ WhisperX 路線被中斷（Ctrl-C）")
        code = EXIT_INTERRUPTED
    if code and state["multi"]:
        log("❌ 已經聽到兩位以上說話者，WhisperX 卻沒做完：照 --speakers on 的規則停下，不改走 Groq 或沒有說話者的引擎。")
        return EXIT_AFTER_MULTI + code
    return code


def transcribe(args: argparse.Namespace, state: dict) -> int:
    """process() 的本體；探測確定兩位以上時把 state["multi"] 設成 True。"""
    media = Path(args.input).expanduser()
    suffix = media.suffix.lower()
    problem = speaker_range_problem(args.speakers, args.min_speakers, args.max_speakers)
    if problem:
        log(f"❌ {problem}")
        return 2
    if not media.is_file():
        log(f"❌ 輸入檔不存在：{media}")
        return 2
    if suffix not in MEDIA_AUDIO | MEDIA_VIDEO:
        log(f"❌ 不支援 {suffix} 這種格式")
        return 2
    whisperx_python = find_whisperx_python()
    if whisperx_python is None or not SHARED_SCRIPT.is_file():
        missing = "whisperx-python" if whisperx_python is None else str(SHARED_SCRIPT)
        log(f"❌ WhisperX 不能用：找不到 {missing}（用 video-processing-automation/scripts/install_whisperx.sh 安裝）")
        return EXIT_RUNTIME
    target = Path(args.output).expanduser() if args.output else media.parent
    target.mkdir(parents=True, exist_ok=True)
    slug = safe_stem(str(media))
    raw_json = target / f"{slug}_whisperx.json"
    speakers_json = target / f"{slug}_whisperx_speakers.json"
    # 探測照使用者給的人數範圍（沒給就不限，才分得出單人）；正式分辨沒給下限時用 2，只給上限 1 時用 1
    counts = [*(["--min-speakers", str(args.min_speakers)] if args.min_speakers else []),
              *(["--max-speakers", str(args.max_speakers)] if args.max_speakers else [])]
    floor = args.min_speakers or min(2, args.max_speakers or 2)
    diarize_counts = ["--min-speakers", str(floor),
                      *(["--max-speakers", str(args.max_speakers)] if args.max_speakers else [])]

    with tempfile.TemporaryDirectory(prefix="audio-to-md-whisperx-") as scratch:
        turns_json = None
        if args.speakers == "auto":
            probe = Path(scratch) / "probe.json"
            code = run_shared([whisperx_python, str(SHARED_SCRIPT), str(media), "--diarize-only",
                               "--speakers-json", str(probe), *counts])
            if code:
                return code
            # 探測回 0 卻沒寫 JSON、JSON 壞掉：例外由 process() 收成 8（轉錄中斷），router 停下不上傳
            main_count = main_speaker_count(json.loads(probe.read_text(encoding="utf-8")).get("turns") or [])
            if main_count == 0:
                print("speakers_probe=unknown main_speakers=0", flush=True)
                log("❌ 探測沒聽到任何說話者，人數不明：不當成單人、不上傳。只要文字時改用 --speakers off，"
                    "素材不能上傳時再加 --local-only")
                return EXIT_NO_SPEAKERS
            print(f"speakers_probe={'multi' if main_count >= 2 else 'single'} main_speakers={main_count}", flush=True)
            if main_count < 2:
                return EXIT_SINGLE_SPEAKER
            turns_json = probe
            state["multi"] = True
        diarize = args.speakers in ("on", "auto")
        command = [whisperx_python, str(SHARED_SCRIPT), str(media), "--out", str(raw_json),
                   "--model", args.model, "--language", args.language]
        if args.prompt.strip():
            prompt_file = Path(scratch) / "prompt.txt"
            prompt_file.write_text(args.prompt.strip(), encoding="utf-8")
            command += ["--prompt-file", str(prompt_file)]
        if diarize:
            command += ["--diarize", "--speakers-json", str(speakers_json)]
            if turns_json:
                command += ["--turns-json", str(turns_json)]
            else:
                command += diarize_counts
        code = run_shared(command)

    if not code:
        code = write_scaffold(args, media, target, slug, raw_json, speakers_json)
    return code


def write_scaffold(args: argparse.Namespace, media: Path, target: Path, slug: str,
                   raw_json: Path, speakers_json: Path) -> int:
    """把 WhisperX 的逐字 JSON 寫成 Markdown 骨架與 manifest；回傳結束代碼。"""
    suffix = media.suffix.lower()
    data = json.loads(raw_json.read_text(encoding="utf-8"))
    pieces = lines_from_words(data)
    if not pieces:
        log("❌ 一句也沒有轉出來（檔案裡可能沒有人聲，或整段都是靜音）。")
        return EXIT_NO_TEXT
    lang_code = data.get("language") or args.language
    total = max(p["end"] for p in pieces)
    hourly = total >= 3600
    shaky = sum(1 for seg in pieces if is_shaky(seg, args.lowconf_threshold))
    doubtful = mark_doubtful(pieces, total, args.prompt)
    label_lines(pieces, data.get("speaker_labels") or {})

    def render(part_segments: list, part_meta: dict | None = None) -> str:
        return render_scaffold("whisperx", slug, media.name, args.model, lang_code, total, part_segments,
                               args.chunk_min, shaky_below=args.lowconf_threshold, part=part_meta)

    outcome = write_transcripts(
        str(target), f"{slug}_whisperx_逐字稿知識庫", f"{slug}_whisperx_長稿校稿說明.txt",
        pieces, total, args.chunk_min, args.split_min, args.part_min, render, lambda sec: fmt_ts(sec, hourly))
    part_names = [row[0] for row in outcome["written"]]
    labels = data.get("speaker_labels") or {}
    manifest = {
        "source": str(media),
        "kind": "影片" if suffix in MEDIA_VIDEO else "音訊",
        "engine": "whisperx",
        "engine_detail": data.get("engine_detail"),
        "model": args.model,
        "language": lang_code,
        "duration_sec": round(total, 1),
        "segments": len(pieces),
        "lowconf_segments": shaky,
        "doubtful_segments": doubtful,
        "speakers": list(labels.values()),
        "split": outcome["split"],
        "parts": part_names,
        "generated_at": datetime.now().isoformat(),
        "outputs": part_names + ([outcome["guide"]] if outcome["guide"] else []) + [raw_json.name]
                   + ([speakers_json.name] if labels else []),
    }
    (target / f"{slug}_whisperx_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    extras = (f"   • WhisperX 逐字 JSON：{raw_json}",) + (
        (f"   • 說話者：{'、'.join(labels.values())}（時間段在 {speakers_json.name}）",) if labels else ())
    announce_done("✅ WhisperX 本機 Phase 1 做完了（沒有上傳、沒花 token）", fmt_ts(total, hourly), lang_code,
                  len(pieces), shaky, outcome, target, extras=extras, doubtful=doubtful)
    return 0


def main() -> None:
    sys.exit(process(build_parser().parse_args()))


if __name__ == "__main__":
    main()
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_AUDIO_TO_MD_WHISPERX_PY_3BB10B1D84

# audio-to-md/scripts/check_proofread.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/check_proofread.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4'
#!/usr/bin/env python3
"""audio-to-md Phase 2 完工自檢：比對 Phase 1 原稿與 `_校稿.md`，判斷有沒有被摘要或吃掉時間戳。

用法：
  python3 check_proofread.py <Phase 1 原稿.md> <_校稿.md> [--final] [--strict]

判斷（任一不符就 RESULT=FAIL，結束碼 1）：
  - 校稿的 `**[` 時間戳行數 ≥ 原稿，也 ≥ 原稿開頭 YAML 的 `segments`（分檔時就是該 part 的段數）。
  - 原稿的每個時間戳在校稿裡都還在（同一時間戳出現幾次就要留幾次）。
  - 原稿的每個 `## ⏱ 時間段` 在校稿裡都還在，而且該段時間戳行數 ≥ 原稿。
  - 逐字主體的字數：全文 ≥ 原稿 ×0.95；任一時間段 ≥ 原稿 ×0.90（掉超過 10% 要重做該段）。
    字數＝漢字＋日文假名＋韓文字（各算一個）＋其他文字的單字（英文等拉丁字母、西里爾字母一個單字算一個），
    所以英文、日文逐字稿被刪成「Hi.」「OK.」一樣抓得到。
    原稿逐字主體一個字都沒有時無法驗證，判 FAIL（不再當成 100% 而 PASS）。
    校稿裡原稿沒有的時間戳行不算進字數（照樣列 DIFF），不能用新增的行補回被刪掉的字；
    原稿有的時間戳也逐個比，每個時間戳最多只算到原稿那一行的字數，同一行複製兩份補不回別行被刪的字。
  - `--final`：摘要欄與重點欄的「（當前 Agent 將填入…）」都要換掉；原稿每個要填的欄位
    （摘要、關鍵字、3-5 個重點、待辦或行動項、可摘金句）在校稿裡都要還在、而且有內容，
    留著（若有）（1-3 句）或整欄刪掉都算沒填完。沒有待辦就寫「無」。
  - `--strict`：逐字差異（增字、刪字、長度不同的換字）也算失敗。

原稿必須是 Phase 1 骨架（至少一行 `**[時間戳]**`、至少一個 `## ⏱ 時間段`）；拿 manifest、`_長稿校稿說明.txt`
或其他檔當原稿時，結束碼 2，不比對（否則比例會算成 100% 而 PASS）。
字數只算時間戳行（含同一行內斷句換行）的文字，不算摘要欄；講者標示（校稿加的 `**講者A：**`、
WhisperX 骨架原有的 `**說話者 A**：` 與換成真名後的 `**阿明**：`）、`（查證：…）`、`⚠️ 專名待查證`、
`（聽不清）`、HTML 註解（Phase 1 的 `<!-- 🔸 理由 -->`，改寫、折成幾行或搬到行內都一樣）不計入，避免用加註
掩蓋刪字，也讓換講者名字不被當成刪字；整行時間戳被包進註解裡，等於那一行不見了。
逐字差異：去掉標點、空白與上述標註後逐段比對；有 OpenCC 時先把簡繁統一再比。
同長度的換字（確證錯字、查證專名）不列，加 `--show-replacements` 才列。
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

for _console in (sys.stdout, sys.stderr):
    try:
        _console.reconfigure(errors="replace", encoding="utf-8")  # Windows 主控台預設不是 UTF-8
    except Exception:
        pass

TS_LINE = re.compile(r"^\*\*\[(\d{1,2}:\d{2}(?::\d{2})?)\]\*\*")
SECTION = re.compile(r"^##\s*⏱\s*(.+?)\s*$")
OTHER_HEADING = re.compile(r"^#{1,6}\s")
# 一個字算一個單位的文字：漢字、日文平假名與片假名（含半形片假名）、韓文音節
CHAR_UNIT = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002ebef"
                       r"\u3040-\u309f\u30a0-\u30ff\u31f0-\u31ff\uff66-\uff9f\uac00-\ud7af]")
# 其他文字一個單字算一個單位（英文、法文、西里爾字母……；don't 算一個字）；數字與標點不算
WORD_UNIT = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
SEGMENTS_YAML = re.compile(r"^segments:\s*(\d+)\s*$", re.M)
PLACEHOLDER = "（當前 Agent 將填入"
# 骨架裡要 Phase 2 填的欄位：`> **欄名**：（佔位）`。全篇重點的「待辦」「金句」佔位是（若有）（1-3 句），
# 不含 PLACEHOLDER 字串，所以另外列；沒有待辦就寫「無」。
FIELD_LINE = re.compile(r"^>\s*\*\*([^*\n]{1,20})\*\*[:：]\s*(.*?)\s*$")
FIELD_PLACEHOLDERS = ("（若有）", "（1-3 句）")
ANNOTATIONS = (
    re.compile(r"<!--.*?-->"),   # 行內的 HTML 註解看不到，不能拿來補被刪掉的字；行首的註解在 Doc 就略過了
    # WhisperX 分辨說話者時每行開頭的「**說話者 A**：」（換成真名也一樣）：是標示，不是講者說的話，
    # 算進字數會讓改名變成「刪字」，也會稀釋真正被刪掉的內容。放第一個，先拿掉才不會和下一條混在一起。
    re.compile(r"\*\*[^*\n]{1,12}\*\*\s*[：:]"),
    re.compile(r"[（(]\s*查證[:：][^）)]*[）)]"),
    re.compile(r"⚠️?\s*專名待查證"),
    re.compile(r"[（(]\s*聽不清\s*[）)]"),
    re.compile(r"\*\*[^*\n]{1,12}[：:]\*\*"),   # **講者A：**
    re.compile(r"🔸"),
)
NON_WORD = re.compile(r"[\W_]+", re.UNICODE)
OUTSIDE = "（時間段之外）"
SECTION_RATIO = 0.90
TOTAL_RATIO = 0.95


def _load_converter():
    try:
        import opencc  # type: ignore
    except ImportError:
        return None
    for config in ("s2t", "s2t.json"):
        try:
            converter = opencc.OpenCC(config)
            converter.convert("测试")
            return converter
        except Exception:
            continue
    return None


def split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            close = text.find("\n", end + 1)
            return text[4:end], text[close + 1:] if close != -1 else ""
    return "", text


def _squash(text: str) -> str:
    """NFKC＋去空白：半形 (若有)、少空格的（1-3句）都和骨架的佔位比得起來。"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


_PLACEHOLDER_KEY = _squash(PLACEHOLDER)
_FIELD_PLACEHOLDER_KEYS = {_squash(p) for p in FIELD_PLACEHOLDERS}


def is_placeholder_value(value: str) -> bool:
    key = _squash(re.sub(r"<!--.*?(?:-->|$)", "", value))   # 只寫在註解裡的等於沒填，畫面上看不到
    return not key or key.startswith(_PLACEHOLDER_KEY) or key in _FIELD_PLACEHOLDER_KEYS


def field_values(body: str) -> list[tuple[str, str]]:
    """回傳 (欄名, 內容)。欄名後同一行是空的時，把接下來連續、非空、不是新欄位或新區塊的 `>` 行
    （例如 `> - 重點一` 條列）算進內容。"""
    lines = [line.strip() for line in body.splitlines()]
    out = []
    for i, line in enumerate(lines):
        field = FIELD_LINE.match(line)
        if not field:
            continue
        value = field.group(2)
        if not value.strip():
            extra = []
            for nxt in lines[i + 1:]:
                if not nxt.startswith(">") or FIELD_LINE.match(nxt):
                    break
                inner = nxt[1:].strip()
                if not inner or inner.startswith("[!"):
                    break
                extra.append(inner)
            value = " ".join(extra)
        out.append((field.group(1).strip(), value))
    return out


def unfilled_fields(raw: "Doc", proof: "Doc") -> list[str]:
    """原稿每個要填的欄位，校稿都要有同樣多個、而且填了內容（刪掉欄位不算填完）。"""
    problems = []
    for name, (raw_placeholders, raw_filled) in raw.fields.items():
        need = raw_placeholders + raw_filled
        if not raw_placeholders:
            continue
        filled = proof.fields.get(name, [0, 0])[1]
        if filled < need:
            problems.append(f"「{name}」要填 {need} 個，只填了 {filled} 個")
    return problems


class Doc:
    """時間段 → 時間戳條目 (ts, 文字) 的有序結構，加上全文時間戳行數與佔位數。"""

    def __init__(self, text: str):
        front, body = split_frontmatter(text)
        match = SEGMENTS_YAML.search(front)
        self.yaml_segments = int(match.group(1)) if match else None
        self.placeholders = body.count(PLACEHOLDER)
        # 欄名 → [佔位欄數, 已填欄數]
        self.fields: "dict[str, list[int]]" = {}
        for name, value in field_values(body):
            counts = self.fields.setdefault(name, [0, 0])
            if is_placeholder_value(value):
                counts[0] += 1
            else:
                counts[1] += 1
        self.sections: "OrderedDict[str, list[list[str]]]" = OrderedDict()
        self.ts_lines = 0
        current = None
        hidden = False   # `<!--` 到 `-->` 之間（可以跨行、從行中間開始）畫面上看不到：不算逐字，也不算時間戳行
        for raw_line in body.splitlines():
            line = raw_line
            if hidden:
                if "-->" not in line:
                    continue
                line = line.split("-->", 1)[1]
            line, opened, _ = re.sub(r"<!--.*?-->", "", line).partition("<!--")
            hidden = bool(opened)
            line = line.strip()
            if not line:
                continue
            section = SECTION.match(line)
            if section:
                current = self.sections.setdefault(section.group(1), [])
                continue
            if OTHER_HEADING.match(line):
                current = None
                continue
            ts = TS_LINE.match(line)
            if ts:
                self.ts_lines += 1
                if current is None:
                    current = self.sections.setdefault(OUTSIDE, [])
                current.append([ts.group(1), line[ts.end():].strip()])
                continue
            if (not line or line.startswith((">", "---")) or current is None or not current):
                continue
            current[-1][1] += line   # 同一時間戳內的斷句換行

    def section_text(self, label: str, only: "set[str] | None" = None) -> str:
        """這個時間段的逐字；給 only 時只算這些時間戳的行（校稿用：原稿沒有的時間戳不算字數）。"""
        # 每一行先各自拿掉標註再接起來：接起來才拿，前一行結尾的冒號會和下一行的講者標示湊成一個「標註」
        return "".join(strip_annotations(entry[1]) for entry in self.sections.get(label, [])
                       if only is None or entry[0] in only)


def scaffold_problem(raw: Doc) -> "str | None":
    """原稿不是 Phase 1 骨架時回傳原因：沒有時間戳行，或沒有任何 `## ⏱ 時間段`。"""
    if raw.ts_lines == 0:
        return "原稿沒有任何 `**[時間戳]**` 行"
    if not any(label != OUTSIDE for label in raw.sections):
        return "原稿沒有任何 `## ⏱ 時間段`"
    return None


NOT_A_SCAFFOLD = ("原稿不是 Phase 1 骨架（`*_逐字稿知識庫.md` 或它的 part 檔）："
                  "不要拿 manifest、`_長稿校稿說明.txt` 或校稿檔當原稿")


def strip_annotations(text: str) -> str:
    for pattern in ANNOTATIONS:
        text = pattern.sub("", text)
    return text


def unit_count(text: str) -> int:
    """逐字主體的字數：漢字、假名、韓文字各算一個，其他文字一個單字算一個（標註先拿掉）。

    以前只算漢字，英文、日文逐字稿整段被刪成「Hi.」「OK.」也是 0 對 0、照樣 PASS（第二輪審查第 5 條）。"""
    text = strip_annotations(text)
    return len(CHAR_UNIT.findall(text)) + len(WORD_UNIT.findall(CHAR_UNIT.sub(" ", text)))


cjk_count = unit_count   # 舊名稱：外部腳本若有呼叫照樣能用


def capped_units(raw: "Doc", proof: "Doc", label: str) -> int:
    """這個時間段在校稿裡算得到的字數：逐個時間戳比，每個時間戳最多算到原稿那個時間戳的字數。

    原稿沒有的時間戳不算；同一個時間戳整行複製兩份，也補不回別行被刪掉的字（第二輪審查第 6 條）。"""
    raw_groups, proof_groups = grouped(raw.sections.get(label, [])), grouped(proof.sections.get(label, []))
    return sum(min(unit_count(proof_groups.get(ts, "")), unit_count(text)) for ts, text in raw_groups.items())


def normalize(text: str, converter) -> str:
    text = NON_WORD.sub("", strip_annotations(text)).lower()
    return converter.convert(text) if converter else text


def grouped(entries: list[list[str]]) -> "OrderedDict[str, str]":
    groups: "OrderedDict[str, str]" = OrderedDict()
    for ts, text in entries:
        groups[ts] = groups.get(ts, "") + strip_annotations(text)
    return groups


def diff_entries(label, raw_entries, proof_entries, converter, show_replacements):
    notes = []
    raw_groups, proof_groups = grouped(raw_entries), grouped(proof_entries)
    for ts, raw_text in raw_groups.items():
        if ts not in proof_groups:
            continue
        a, b = normalize(raw_text, converter), normalize(proof_groups[ts], converter)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            if tag == "delete":
                notes.append(f"DIFF {label} [{ts}] 刪「{a[i1:i2]}」")
            elif tag == "insert":
                notes.append(f"DIFF {label} [{ts}] 增「{b[j1:j2]}」")
            elif (i2 - i1) != (j2 - j1) or show_replacements:
                notes.append(f"DIFF {label} [{ts}] 換「{a[i1:i2]}」→「{b[j1:j2]}」")
    for ts in proof_groups:
        if ts not in raw_groups:
            notes.append(f"DIFF {label} [{ts}] 原稿沒有這個時間戳（不要自己新增時間戳）")
    return notes


def check(raw_text: str, proof_text: str, final: bool = False, strict: bool = False,
          show_replacements: bool = False, converter=None) -> tuple[bool, list[str]]:
    raw, proof = Doc(raw_text), Doc(proof_text)
    out: list[str] = []
    failures: list[str] = []

    out.append(f"opencc={'on' if converter else 'unavailable（簡繁沒有統一，同長度換字一律不列）'}")
    yaml_segments = raw.yaml_segments
    out.append(f"原稿 YAML segments={yaml_segments if yaml_segments is not None else '（沒有）'}　"
               f"時間戳行數：原稿 {raw.ts_lines}／校稿 {proof.ts_lines}")
    if proof.ts_lines < raw.ts_lines:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於原稿 {raw.ts_lines}")
    if yaml_segments is not None and proof.ts_lines < yaml_segments:
        failures.append(f"校稿時間戳行數 {proof.ts_lines} 少於 YAML segments {yaml_segments}")

    problem = scaffold_problem(raw)
    if problem:
        failures.append(f"{problem}；{NOT_A_SCAFFOLD}")

    # 校稿字數逐個時間戳比、最多算到原稿那個時間戳的字數：自己新增的時間戳行、同一行複製兩份，
    # 都不能把別處被刪掉的字補回來（DIFF 照樣列出）
    keep = {label: {ts for ts, _ in entries} for label, entries in raw.sections.items()}
    raw_total = sum(unit_count(raw.section_text(label)) for label in raw.sections)
    proof_total = sum(capped_units(raw, proof, label) for label in raw.sections)
    extra_lines = sum(1 for label, entries in proof.sections.items() for ts, _ in entries
                      if ts not in keep.get(label, set()))
    extra_chars = sum(unit_count(proof.section_text(label)) for label in proof.sections) - sum(
        unit_count(proof.section_text(label, keep[label])) for label in raw.sections)
    if raw_total:
        total_ratio = proof_total / raw_total
        out.append(f"逐字主體字數（漢字、假名、外文單字）：原稿 {raw_total}／校稿 {proof_total}"
                   f"（{total_ratio:.0%}，需 ≥ {TOTAL_RATIO:.0%}）")
        if proof_total < raw_total * TOTAL_RATIO:
            failures.append(f"全文字數只剩原稿的 {total_ratio:.0%}（需 ≥ {TOTAL_RATIO:.0%}）")
    else:
        out.append("逐字主體字數：原稿 0，無法驗證")
        failures.append("無法驗證：原稿逐字主體一個字都沒有（漢字、假名、外文單字都是 0），"
                        "字數比對沒有意義；確認拿的是正確的 Phase 1 原稿，或改用人工逐行對照")
    if extra_lines:
        out.append(f"校稿裡原稿沒有的時間戳行有 {extra_lines} 行、{extra_chars} 字，不算進字數（下方 DIFF 有列）")

    diffs: list[str] = []
    for label, raw_entries in raw.sections.items():
        proof_entries = proof.sections.get(label)
        if proof_entries is None:
            failures.append(f"校稿少了時間段「{label}」")
            out.append(f"段 {label}：校稿沒有這一段 FAIL")
            continue
        raw_chars = unit_count(raw.section_text(label))
        proof_chars = capped_units(raw, proof, label)
        ratio = proof_chars / raw_chars if raw_chars else 0.0
        shown_ratio = f"{ratio:.0%}" if raw_chars else "原稿 0 字，這段只能比行數，無法用字數驗證"
        ok = len(proof_entries) >= len(raw_entries) and (not raw_chars or proof_chars >= raw_chars * SECTION_RATIO)
        out.append(f"段 {label}：原稿行數 {len(raw_entries)}／校稿行數 {len(proof_entries)}／"
                   f"原稿字數 {raw_chars}／校稿字數 {proof_chars}（{shown_ratio}）{'OK' if ok else 'FAIL'}")
        if len(proof_entries) < len(raw_entries):
            failures.append(f"時間段「{label}」時間戳行數 {len(proof_entries)} 少於原稿 {len(raw_entries)}")
        if raw_chars and proof_chars < raw_chars * SECTION_RATIO:
            failures.append(f"時間段「{label}」字數掉到原稿的 {ratio:.0%}（掉超過 10%，重做這一段）")
        missing = Counter(ts for ts, _ in raw_entries) - Counter(ts for ts, _ in proof_entries)
        if missing:
            failures.append(f"時間段「{label}」少了時間戳：{', '.join(sorted(missing.elements()))}")
        diffs.extend(diff_entries(label, raw_entries, proof_entries, converter, show_replacements))

    missing_fields = unfilled_fields(raw, proof)
    if final and proof.placeholders:
        failures.append(f"還有 {proof.placeholders} 個「（當前 Agent 將填入…）」沒換掉（段落摘要或全篇重點）")
    if final and missing_fields:
        failures.append("摘要／重點欄沒填完或被刪掉：" + "；".join(missing_fields)
                        + "（待辦沒有就寫「無」，不要留（若有））")
    out.append(f"摘要／重點佔位剩 {proof.placeholders} 個，未填欄位 {len(missing_fields)} 種"
               + ("" if final else "（加 --final 時都必須是 0）"))

    shown = diffs[:60]
    if diffs:
        out.append(f"逐字差異 {len(diffs)} 處（每一處都要能說明是確證錯字或查證專名，否則改回原字）：")
        out.extend(shown)
        if len(diffs) > len(shown):
            out.append(f"…另有 {len(diffs) - len(shown)} 處未列出")
    if strict and diffs:
        failures.append(f"--strict：有 {len(diffs)} 處逐字差異")

    for failure in failures:
        out.append(f"FAIL：{failure}")
    out.append("RESULT=" + ("FAIL" if failures else "PASS"))
    return not failures, out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 2 交付前自檢（audio-to-md）：拿 Phase 1 原稿比對校稿")
    parser.add_argument("raw", type=Path, help="Phase 1 產生的原始逐字稿骨架（或某個 part 檔）")
    parser.add_argument("proofread", type=Path, help="校稿後另存的 _校稿.md")
    parser.add_argument("--final", action="store_true", help="交付前：摘要欄與重點欄的佔位都要填完")
    parser.add_argument("--strict", action="store_true", help="逐字差異也算失敗")
    parser.add_argument("--show-replacements", action="store_true", help="也列出同長度的換字")
    args = parser.parse_args(argv)
    for path in (args.raw, args.proofread):
        if not path.is_file():
            print(f"找不到檔案：{path}", file=sys.stderr)
            return 2
    if args.raw.resolve() == args.proofread.resolve():
        print("原稿和校稿是同一個檔案：校稿要另存新檔，不覆寫原稿。", file=sys.stderr)
        return 2
    raw_text = args.raw.read_text(encoding="utf-8")
    problem = scaffold_problem(Doc(raw_text))
    if problem:
        print(f"{problem}：{NOT_A_SCAFFOLD}（{args.raw.name}）。", file=sys.stderr)
        return 2
    ok, lines = check(raw_text, args.proofread.read_text(encoding="utf-8"),
                      final=args.final, strict=args.strict, show_replacements=args.show_replacements,
                      converter=_load_converter())
    print(f"check_proofread：原稿 {args.raw.name}　校稿 {args.proofread.name}")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_CHECK_PROOFREAD_PY_48CF31CCB4

# audio-to-md/scripts/install.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpjaGNwIDY1MDAxID5udWwgMj4mMQ0Kc2V0bG9jYWwgRW5hYmxlRGVsYXllZEV4
cGFuc2lvbiBFbmFibGVFeHRlbnNpb25zDQpyZW0gUHVyZSBBU0NJSSBvbiBwdXJwb3NlOiBhIHpo
LVRXIChCaWc1LCBEQkNTKSBjb25zb2xlIG1pc3JlYWRzIENoaW5lc2UgYnl0ZXMgaW5zaWRlIGEg
LmJhdCBmaWxlLg0KcmVtIFBZVEhPTlVURjggYW5kIFBZVEhPTklPRU5DT0RJTkcga2VlcCB0aGUg
cHl0aG9uIC1jIGNhbGxzIGJlbG93IGZyb20gY3Jhc2hpbmcgb24gY3AxMjUyIHdoZW4gdGhleSBw
cmludCBDaGluZXNlLg0Kc2V0ICJQWVRIT05JT0VOQ09ESU5HPXV0Zi04Ig0Kc2V0ICJQWVRIT05V
VEY4PTEiDQp0aXRsZSBhdWRpby10by1tZCBpbnN0YWxsZXIgdjEuNS4zDQoNCmVjaG8uDQplY2hv
ID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PQ0KZWNobyAgIGF1ZGlvLXRvLW1kIGluc3RhbGxlciB2MS41LjMNCmVjaG8gICByZWNvcmRp
bmdzIGFuZCB2aWRlb3MgLV4+IHRyYW5zY3JpcHQga25vd2xlZGdlIGJhc2UNCmVjaG8gICAodHJp
ZXMgR3JvcSBmaXJzdCwgdGhlbiB0aGUgbG9jYWwgZW5naW5lcykNCmVjaG8gPT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09DQplY2hvLg0K
DQpzZXQgIkFUTV9IT01FPSVVU0VSUFJPRklMRSVcLmF1ZGlvLXRvLW1kIg0Kc2V0ICJBVE1fUFk9
JUFUTV9IT01FJVx2ZW52XFNjcmlwdHNccHl0aG9uLmV4ZSINCnNldCAiQVRNX01PREVMPWxhcmdl
LXYzLXR1cmJvIg0Kc2V0ICJBVE1fSEVSRT0lfmRwMCINCnNldCAiQVRNX1RNUD0iDQoNCnJlbSBM
b2NhdGUgdGhlIHNjcmlwdHMgZm9sZGVyIEFUTV9TUkMuIE5vcm1hbGx5IHRoaXMgZmlsZSBzaXRz
IGluIHRoZSBza2lsbCdzIHNjcmlwdHMgZm9sZGVyOyBhbiBvbGRlciBwYWNrYWdlDQpyZW0gaXMg
ZWl0aGVyIGFuIHVucGFja2VkIHNjcmlwdHMgZm9sZGVyICh0aGUgc2NyaXB0cyBzaXQgcmlnaHQg
aGVyZSwgd2l0aCBubyBzY3JpcHRzXCBsZXZlbCkgb3IgYSBmb2xkZXINCnJlbSBob2xkaW5nIHNr
aWxsLnppcC4gRXZlcnkgc2NyaXB0IGFuZCByZXF1aXJlbWVudHMgZmlsZSBiZWxvdyBpcyByZWFk
IGZyb20gQVRNX1NSQy4NCnNldCAiQVRNX1NLSUxMPSVBVE1fSEVSRSUuLiINCnNldCAiQVRNX1NS
Qz0iDQppZiBub3QgZXhpc3QgIiVBVE1fU0tJTEwlXFNLSUxMLm1kIiAoDQogICAgaWYgZXhpc3Qg
IiVBVE1fSEVSRSVhdWRpb190b19tZC5weSIgKA0KICAgICAgICBzZXQgIkFUTV9TS0lMTD0lQVRN
X0hFUkUlLiINCiAgICAgICAgc2V0ICJBVE1fU1JDPSVBVE1fSEVSRSUuIg0KICAgICkgZWxzZSAo
DQogICAgICAgIGlmIG5vdCBleGlzdCAiJUFUTV9IRVJFJXNraWxsLnppcCIgKA0KICAgICAgICAg
ICAgZWNobyBUaGVyZSBpcyBubyBza2lsbC56aXAgbmV4dCB0byB0aGlzIGluc3RhbGxlci4gVW5w
YWNrIHRoZSBjb21wbGV0ZSBwYWNrYWdlIGFuZCB0cnkgYWdhaW4uDQogICAgICAgICAgICBwYXVz
ZSAmIGV4aXQgL2IgMQ0KICAgICAgICApDQogICAgICAgIHNldCAiQVRNX1RNUD0lVEVNUCVcYXVk
aW8tdG8tbWQtdW5wYWNrLSVSQU5ET00lJVJBTkRPTSUiDQogICAgICAgIHNldCAiQVRNX1pJUEZJ
TEU9JUFUTV9IRVJFJXNraWxsLnppcCINCiAgICAgICAgc2V0ICJBVE1fVU5QQUNLPSFBVE1fVE1Q
ISINCiAgICAgICAgZWNobyBbcHJlcF0gdW5wYWNraW5nIHNraWxsLnppcC4uLg0KICAgICAgICBw
b3dlcnNoZWxsIC1FeGVjdXRpb25Qb2xpY3kgQnlwYXNzIC1Ob1Byb2ZpbGUgLUNvbW1hbmQgIkV4
cGFuZC1BcmNoaXZlIC1Gb3JjZSAtRGVzdGluYXRpb25QYXRoICRlbnY6QVRNX1VOUEFDSyAtTGl0
ZXJhbFBhdGggJGVudjpBVE1fWklQRklMRSIgPm51bA0KICAgICAgICBpZiBlcnJvcmxldmVsIDEg
KCBlY2hvIENvdWxkIG5vdCB1bnBhY2sgc2tpbGwuemlwLiBVbnBhY2sgdGhlIGNvbXBsZXRlIHBh
Y2thZ2UgYnkgaGFuZCBmaXJzdC4gJiBwYXVzZSAmIGV4aXQgL2IgMSApDQogICAgICAgIHNldCAi
QVRNX1NLSUxMPSFBVE1fVE1QIVxza2lsbCINCiAgICApDQopDQppZiBub3QgZGVmaW5lZCBBVE1f
U1JDIHNldCAiQVRNX1NSQz0lQVRNX1NLSUxMJVxzY3JpcHRzIg0KaWYgbm90IGV4aXN0ICIlQVRN
X1NSQyVccmVxdWlyZW1lbnRzLnR4dCIgKA0KICAgIGVjaG8gVGhlIHBhY2thZ2UgaXMgaW5jb21w
bGV0ZTogIiVBVE1fU1JDJVxyZXF1aXJlbWVudHMudHh0IiBpcyBtaXNzaW5nLg0KICAgIHBhdXNl
ICYgZXhpdCAvYiAxDQopDQoNCmVjaG8gWzEvNF0gTG9va2luZyBmb3IgYSB1c2FibGUgUHl0aG9u
Li4uDQpzZXQgIkFUTV9CQVNFUFk9Ig0Kc2V0ICJBVE1fQkFTRVZFUj0iDQpzZXQgIkFUTV9QWVVS
TD1odHRwczovL3d3dy5weXRob24ub3JnL2Rvd25sb2Fkcy8iDQpyZW0gVHJ5IHRoZSBzdGVhZGll
c3QgMy4xMiBmaXJzdCwgdGhlbiBkb3duIHRvIDMuOSwgdGhlbiB0aGUgbmV3ZXIgMy4xNCBhbmQg
My4xMywgYW5kIHBsYWluIG5hbWVzIGxhc3QuDQpmb3IgJSVDIGluICgicHkgLTMuMTIiICJweSAt
My4xMSIgInB5IC0zLjEwIiAicHkgLTMuOSIgInB5IC0zLjE0IiAicHkgLTMuMTMiICJweSAtMyIg
InB5dGhvbiIgInB5dGhvbjMiKSBkbyBjYWxsIDpwcm9iZV9weXRob24gJSV+Qw0KaWYgIiVBVE1f
QkFTRVBZJSI9PSIiICgNCiAgICBlY2hvIE5vIHVzYWJsZSBQeXRob24gd2FzIGZvdW5kLiBJbnN0
YWxsIFB5dGhvbiAzLjEyIGZyb20gJUFUTV9QWVVSTCUNCiAgICBlY2hvIER1cmluZyBzZXR1cCwg
dGljayAiQWRkIFB5dGhvbiB0byBQQVRIIjsgdGhlbiBvcGVuIGEgbmV3IHdpbmRvdyBhbmQgcnVu
IHRoaXMgaW5zdGFsbGVyIGFnYWluLg0KICAgIHN0YXJ0ICVBVE1fUFlVUkwlDQogICAgcGF1c2Ug
JiBleGl0IC9iIDENCikNCmVjaG8gICAgVXNpbmcgUHl0aG9uICVBVE1fQkFTRVZFUiU6ICVBVE1f
QkFTRVBZJQ0KDQplY2hvLg0KZWNobyBbMi80XSBQcmVwYXJpbmcgdGhlIHZpcnR1YWwgZW52aXJv
bm1lbnQuLi4NCmlmIG5vdCBleGlzdCAiJUFUTV9IT01FJSIgbWtkaXIgIiVBVE1fSE9NRSUiDQpp
ZiBleGlzdCAiJUFUTV9QWSUiICgNCiAgICAiJUFUTV9QWSUiIC1jICJpbXBvcnQgc3lzOyBzeXMu
ZXhpdChub3QgKDMsOSkgPD0gc3lzLnZlcnNpb25faW5mb1s6Ml0gPD0gKDMsMTQpKSIgPm51bCAy
Pm51bA0KICAgIGlmIGVycm9ybGV2ZWwgMSAoIGVjaG8gICAgZXhpc3RpbmcgZW52aXJvbm1lbnQg
aXMgdW51c2FibGUsIHJlYnVpbGRpbmcuLi4gJiBybWRpciAvUyAvUSAiJUFUTV9IT01FJVx2ZW52
IiA+bnVsIDI+bnVsICkgZWxzZSAoIGVjaG8gICAgZXhpc3RpbmcgZW52aXJvbm1lbnQga2VwdCAp
DQopDQppZiBub3QgZXhpc3QgIiVBVE1fUFklIiAoDQogICAgJUFUTV9CQVNFUFklIC1tIHZlbnYg
IiVBVE1fSE9NRSVcdmVudiINCiAgICBpZiBlcnJvcmxldmVsIDEgKCBlY2hvICAgIGNvdWxkIG5v
dCBjcmVhdGUgdGhlIHZpcnR1YWwgZW52aXJvbm1lbnQgLSB0YWtlIGEgc2NyZWVuc2hvdCBmb3Ig
eW91ciB0ZWFjaGVyLiAmIHBhdXNlICYgZXhpdCAvYiAxICkNCikNCg0KZWNoby4NCmVjaG8gWzMv
NF0gSW5zdGFsbGluZyBmYXN0ZXItd2hpc3BlciBhbmQgaXRzIGRlY29kZXJzIChhYm91dCAxLTMg
bWludXRlcykuLi4NCiIlQVRNX1BZJSIgLW0gcGlwIGluc3RhbGwgLS11cGdyYWRlIHBpcCAtcQ0K
IiVBVE1fUFklIiAtbSBwaXAgaW5zdGFsbCAtLXVwZ3JhZGUgLXIgIiVBVE1fU1JDJVxyZXF1aXJl
bWVudHMudHh0IiAtcQ0KaWYgZXJyb3JsZXZlbCAxICggZWNobyAgICBwYWNrYWdlIGluc3RhbGwg
ZmFpbGVkIC0gdGFrZSBhIHNjcmVlbnNob3QgZm9yIHlvdXIgdGVhY2hlci4gJiBwYXVzZSAmIGV4
aXQgL2IgMSApDQplY2hvICAgIHBhY2thZ2VzIGFyZSBpbiBwbGFjZQ0KcmVtIE9wdGlvbmFsOiBk
cmFnLWFuZC1kcm9wIGZvciB0aGUgcGlja2VyIHdpbmRvdy4gQSBmYWlsdXJlIG9ubHkgbG9zZXMg
ZHJhZ2dpbmc7IHRoZSBidXR0b25zIHN0aWxsIHdvcmsuDQppZiBleGlzdCAiJUFUTV9TUkMlXHJl
cXVpcmVtZW50cy1kbmQudHh0IiAiJUFUTV9QWSUiIC1tIHBpcCBpbnN0YWxsIC0tdXBncmFkZSAt
cSAtciAiJUFUTV9TUkMlXHJlcXVpcmVtZW50cy1kbmQudHh0Ig0KaWYgZXJyb3JsZXZlbCAxIGVj
aG8gICAgdGhlIG9wdGlvbmFsIGRyYWctYW5kLWRyb3AgcGFja2FnZSBkaWQgbm90IGluc3RhbGw7
IHRoZSBwaWNrZXIgYnV0dG9ucyBzdGlsbCB3b3JrLg0KdmVyID5udWwNCg0KcmVtIFdpbmRvd3Mg
a2VlcHMgY29waWVzIG9mIHRoZSBzY3JpcHRzIG5leHQgdG8gdGhlIGVuZ2luZS4gRXZlcnkgcm91
dGUgc2NyaXB0IGltcG9ydHMgYXVkaW9fdG9fbWRfc3BsaXQucHksDQpyZW0gc28gaXQgaGFzIHRv
IGJlIGNvcGllZCBhcyB3ZWxsLiBXaGlzcGVyWCBhbmQgTWFjV2hpc3BlciBhcmUgTWFjIHJvdXRl
czsgb24gV2luZG93cyB0aGUgcm91dGVyIHJlcG9ydHMgdGhlbQ0KcmVtIGFzIG1pc3NpbmcgYW5k
IG1vdmVzIG9uIHRvIGZhc3Rlci13aGlzcGVyLg0KZm9yICUlRiBpbiAoYXVkaW9fdG9fbWQucHkg
YXVkaW9fdG9fbWRfZ3JvcS5weSBhdWRpb190b19tZF93aGlzcGVyeC5weSBhdWRpb190b19tZF9t
YWN3aGlzcGVyLnB5IGF1ZGlvX3RvX21kX2F1dG8ucHkgYXVkaW9fdG9fbWRfc3BsaXQucHkgY2hl
Y2tfcHJvb2ZyZWFkLnB5IHJlcXVpcmVtZW50cy50eHQpIGRvICgNCiAgICBjb3B5IC9ZICIlQVRN
X1NSQyVcJSVGIiAiJUFUTV9IT01FJVwiID5udWwNCiAgICBpZiBlcnJvcmxldmVsIDEgKCBlY2hv
ICAgIGNvdWxkIG5vdCBjb3B5ICUlRiAtIHRha2UgYSBzY3JlZW5zaG90IGZvciB5b3VyIHRlYWNo
ZXIuICYgcGF1c2UgJiBleGl0IC9iIDEgKQ0KKQ0KaWYgbm90IGV4aXN0ICIlQVRNX0hPTUUlXGF1
ZGlvX3RvX21kX2F1dG8ucHkiICggZWNobyAgICB0aGUgaW5zdGFsbGVkIGF1ZGlvX3RvX21kX2F1
dG8ucHkgaXMgbWlzc2luZyAtIHRha2UgYSBzY3JlZW5zaG90IGZvciB5b3VyIHRlYWNoZXIuICYg
cGF1c2UgJiBleGl0IC9iIDEgKQ0KKA0KZWNobyBAZWNobyBvZmYNCmVjaG8gIiVBVE1fUFklIiAi
JUFUTV9IT01FJVxhdWRpb190b19tZF9hdXRvLnB5IiAlJSoNCikgPiAiJUFUTV9IT01FJVxhdWRp
by10by1tZC5iYXQiDQoNCnJlbSBTdGFuZGluZyBjbG91ZCBjb25zZW50OiBhc2tlZCBvbmNlLCBv
bmx5IHdoaWxlIG5vIGNvbnNlbnQgZmlsZSBleGlzdHMgeWV0Lg0KaWYgbm90IGV4aXN0ICIlQVRN
X0hPTUUlXGNsb3VkLXVwbG9hZC1hcHByb3ZlZCIgKA0KICAgIHNldCAiQVRNX1JFUExZPSINCiAg
ICBzZXQgL1AgIkFUTV9SRVBMWT1NYXkgbm9ybWFsIHRyYW5zY3JpcHRpb25zIHVwbG9hZCB0byBH
cm9xIGZpcnN0IGFuZCBmYWxsIGJhY2sgdG8gbG9jYWwgdHJhbnNjcmlwdGlvbj8gW3kvTl0gIg0K
ICAgIGlmIC9JICIhQVRNX1JFUExZISI9PSJZIiA+IiVBVE1fSE9NRSVcY2xvdWQtdXBsb2FkLWFw
cHJvdmVkIiBlY2hvIGFwcHJvdmVkDQogICAgaWYgL0kgIiFBVE1fUkVQTFkhIj09IllFUyIgPiIl
QVRNX0hPTUUlXGNsb3VkLXVwbG9hZC1hcHByb3ZlZCIgZWNobyBhcHByb3ZlZA0KKQ0KDQpyZW0g
S2VlcCBhIGNvcHkgb2YgdGhlIGRyb3AgbGF1bmNoZXIgYmVzaWRlIHRoZSBlbmdpbmU7IG5vdGhp
bmcgaXMgcGxhY2VkIG9uIHRoZSBkZXNrdG9wIG9yIGluIGEgcHJvamVjdC4NCmlmIGV4aXN0ICIl
QVRNX1NSQyVcdHJhbnNjcmliZS5iYXQiICgNCiAgICBjb3B5IC9ZICIlQVRNX1NSQyVcdHJhbnNj
cmliZS5iYXQiICIlQVRNX0hPTUUlXCIgPm51bA0KKQ0KDQplY2hvLg0KZWNobyBbNC80XSBGZXRj
aGluZyB0aGUgV2hpc3BlciB0dXJibyBzcGVlY2ggbW9kZWwgbm93IChsYXJnZS12My10dXJibywg
cm91Z2hseSAxLjVHQikuLi4NCmVjaG8gICAgVGhpcyBvbmx5IGhhcHBlbnMgb25jZSBhbmQgdGFr
ZXMgYSBmZXcgbWludXRlcy4NCiIlQVRNX1BZJSIgLWMgImltcG9ydCBmYXN0ZXJfd2hpc3BlciBh
cyBmdzsgZncuV2hpc3Blck1vZGVsKCclQVRNX01PREVMJScsIGNvbXB1dGVfdHlwZT0naW50OCcs
IGRldmljZT0nY3B1Jyk7IHByaW50KCcgICBzcGVlY2ggbW9kZWwgaXMgcmVhZHk6ICVBVE1fTU9E
RUwlJykiDQppZiBlcnJvcmxldmVsIDEgKCBlY2hvICAgIHRoZSBtb2RlbCBkaWQgbm90IGZpbmlz
aCBkb3dubG9hZGluZyAtIHByb2JhYmx5IHRoZSBuZXR3b3JrOyBpdCB3aWxsIGJlIGZldGNoZWQg
b24gZmlyc3QgdXNlLiApDQoNCmVjaG8uDQplY2hvIENoZWNraW5nIHRoZSBpbnN0YWxsYXRpb24u
Li4NCiIlQVRNX1BZJSIgLWMgImltcG9ydCBhdiwgY3RyYW5zbGF0ZTIsIGZhc3Rlcl93aGlzcGVy
OyBwcmludCgnICAgYXYsIGN0cmFuc2xhdGUyIGFuZCBmYXN0ZXJfd2hpc3BlciBhbGwgaW1wb3J0
JykiDQppZiBlcnJvcmxldmVsIDEgKCBlY2hvICAgIGEgY29yZSBwYWNrYWdlIGRvZXMgbm90IGlt
cG9ydCAtIHRha2UgYSBzY3JlZW5zaG90IGZvciB5b3VyIHRlYWNoZXIuICYgcGF1c2UgJiBleGl0
IC9iIDEgKQ0KIiVBVE1fUFklIiAiJUFUTV9IT01FJVxhdWRpb190b19tZF9hdXRvLnB5IiAtLWhl
bHAgPm51bA0KaWYgZXJyb3JsZXZlbCAxICggZWNobyAgICBhdWRpb190b19tZF9hdXRvLnB5IC0t
aGVscCBmYWlsZWQgLSB0YWtlIGEgc2NyZWVuc2hvdCBmb3IgeW91ciB0ZWFjaGVyLiAmIHBhdXNl
ICYgZXhpdCAvYiAxICkNCmlmIGRlZmluZWQgQVRNX1RNUCBybWRpciAvUyAvUSAiJUFUTV9UTVAl
IiA+bnVsIDI+bnVsDQoNCmVjaG8gICAgQWxsIGNoZWNrcyBwYXNzZWQuDQplY2hvLg0KZWNobyA9
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT0NCmVjaG8gICBEb25lLg0KZWNobyA9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT0NCmVjaG8uDQplY2hvIFR3byBwaWVjZXMgbWFrZSB1
cCB0aGUgZnVsbCBzZXR1cCwgYW5kIHlvdSBuZWVkIGJvdGg6DQplY2hvLg0KZWNobyBbMSAtIGxv
Y2FsIGVuZ2luZV0gRmluaXNoZWQganVzdCBub3cgYnkgaW5zdGFsbC5iYXQuDQplY2hvICAgIEVh
c2llc3Qgd2F5IHRvIHVzZSBpdDogZHJhZyBhbiBhdWRpbyBvciB2aWRlbyBmaWxlIE9OVE8gdGhp
cyBsYXVuY2hlciBhbmQgbGV0IGdvOg0KZWNobyAgICAtLV4+IHNjcmlwdHNcdHJhbnNjcmliZS5i
YXQNCmVjaG8gICAgRG91YmxlLWNsaWNraW5nIHRoZSBsYXVuY2hlciBieSBpdHNlbGYgZG9lcyBu
b3QgY2hvb3NlIGFueSBmaWxlLg0KZWNobyAgICBGb3IgbWF0ZXJpYWwgdGhhdCBtdXN0IG5vdCBi
ZSB1cGxvYWRlZCwgcnVuIGF1ZGlvLXRvLW1kLmJhdCAtLWxvY2FsLW9ubHkgImZpbGUiIGluc3Rl
YWQuDQplY2hvLg0KZWNobyBbMiAtIHNraWxsIHNoYXJlZCBieSB0aGUgdGhyZWUgYWdlbnRzXQ0K
ZWNobyAgICAxLiBGb2xsb3cgTGF6eVBhY2sgSXRlbSAxNiB0byBzZXQgdXAgdGhlIENvZGV4LCBD
bGF1ZGUgYW5kIEFudGlHcmF2aXR5IGVudHJ5IHBvaW50cy4NCmVjaG8gICAgMi4gUmVsb2FkIGV2
ZXJ5IGFnZW50IHlvdSBoYXZlIGluc3RhbGxlZC4NCmVjaG8gICAgMy4gQ2hlY2sgdGhhdCAiYXVk
aW8tdG8tbWQiIHNob3dzIHVwIGluIGVhY2ggYWdlbnQncyBza2lsbCBsaXN0Lg0KZWNoby4NCnBh
dXNlDQpleGl0IC9iIDANCg0KcmVtIFNldHMgQVRNX0JBU0VQWSBhbmQgQVRNX0JBU0VWRVIgdGhl
IGZpcnN0IHRpbWUgYSBjYW5kaWRhdGUgcnVucyBQeXRob24gMy45LTMuMTQgdGhhdCBpcyBub3Qg
dGhlDQpyZW0gTWljcm9zb2Z0IFN0b3JlIHN0dWIgdW5kZXIgV2luZG93c0FwcHMuIEVtcHR5IG91
dHB1dCBsaW5lcyBhcmUgc2tpcHBlZCBieSBmb3IgL2YuDQo6cHJvYmVfcHl0aG9uDQppZiBkZWZp
bmVkIEFUTV9CQVNFUFkgZXhpdCAvYiAwDQpmb3IgL2YgInVzZWJhY2txIHRva2Vucz0xIGRlbGlt
cz18IiAlJXYgaW4gKGAlKiAtYyAiaW1wb3J0IHN5czsgdj1zeXMudmVyc2lvbl9pbmZvWzoyXTsg
cD1zeXMuZXhlY3V0YWJsZTsgZ29vZD0oMyw5KSA8PSB2IDw9ICgzLDE0KSBhbmQgJ1dpbmRvd3NB
cHBzJyBub3QgaW4gcDsgcHJpbnQoJy4nLmpvaW4obWFwKHN0ciwgdikpICsgJ3wnICsgcCBpZiBn
b29kIGVsc2UgJycpIiAyXj5udWxgKSBkbyAoDQogICAgc2V0ICJBVE1fQkFTRVBZPSUqIg0KICAg
IHNldCAiQVRNX0JBU0VWRVI9JSV2Ig0KKQ0KZXhpdCAvYiAwDQo="""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_BAT_63EC789819

# audio-to-md/scripts/install.sh
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/install.sh" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8'
#!/bin/bash
# audio-to-md 安裝器（macOS／Linux）
# 把錄音或影片轉成 Markdown 逐字稿：先試 Groq，不能用時改走本機 WhisperX（有裝 whisperx-python 時），再來 faster-whisper，
# 最後是 MacWhisper（有裝時）。本安裝器只裝 faster-whisper；WhisperX 與 MacWhisper 另外裝，最後會回報有沒有。
#
# 用法：打開 Terminal，打「bash」再空一格，把這個檔案拖進視窗，按 Enter。

set -e

UNPACKED=""
cleanup_unpacked() {
    if [ -n "${UNPACKED:-}" ]; then
        rm -rf "$UNPACKED"
    fi
}
trap cleanup_unpacked EXIT

INSTALL_DIR="$HOME/.codex/audio-to-md"
VENV_PY="$INSTALL_DIR/venv/bin/python3"
HERE_DIR="$(cd "$(dirname "$0")" && pwd)"
MODEL_NAME="large-v3-turbo"

# 找腳本來源 SCRIPTS_SRC：通常本檔就在技能的 scripts/ 裡；舊安裝包則是已解壓的腳本資料夾（腳本直接放在
# 這一層，沒有 scripts/），或旁邊放著 skill.zip。之後所有腳本與 requirements 都從 SCRIPTS_SRC 讀。
if [ -f "$(dirname "$HERE_DIR")/SKILL.md" ]; then
    SKILL_SRC="$(cd "$HERE_DIR/.." && pwd)"
    SCRIPTS_SRC="$SKILL_SRC/scripts"
elif [ ! -f "$HERE_DIR/skill.zip" ] && [ -f "$HERE_DIR/audio_to_md.py" ]; then
    SKILL_SRC="$HERE_DIR"
    SCRIPTS_SRC="$HERE_DIR"
elif [ -f "$HERE_DIR/skill.zip" ]; then
    echo "📦 正在解開 skill.zip..."
    UNPACKED="$(mktemp -d "${TMPDIR:-/tmp}/audio-to-md-unpack.XXXXXX")"
    unzip -q "$HERE_DIR/skill.zip" -d "$UNPACKED"
    SKILL_SRC="$UNPACKED/skill"
    SCRIPTS_SRC="$SKILL_SRC/scripts"
else
    echo "這裡沒有 skill.zip：請先把整個安裝包完整解壓縮，再執行一次。"
    exit 1
fi

test -f "$SCRIPTS_SRC/requirements.txt" || {
    echo "安裝包缺檔：沒有 $SCRIPTS_SRC/requirements.txt，請重新下載完整的安裝包。"
    exit 1
}

echo ""
echo "  ──────────────────────────────────────────────"
echo "    audio-to-md 安裝程式 v1.5.3"
echo "    錄音／影片 → 逐字稿知識庫（先試 Groq，本機備援）"
echo "  ──────────────────────────────────────────────"
echo ""

# ── 第 1/4 步：Python ────────────────────────────────────────────────────
echo "🔍 第 1/4 步：尋找可用的 Python..."
KERNEL="$(uname -s 2>/dev/null || echo unknown)"
mac_release=0
if [ "$KERNEL" = "Darwin" ] && command -v sw_vers >/dev/null 2>&1; then
    mac_release="$(sw_vers -productVersion 2>/dev/null | cut -d. -f1)"
fi

older_mac() {
    [ "$KERNEL" = "Darwin" ] && [ "${mac_release:-0}" -lt 14 ] 2>/dev/null
}

PY_MINOR_CAP=14
if older_mac; then
    # macOS 14 以前的系統，onnxruntime 與 faster-whisper 的 wheel 只有 Python 3.9–3.12 比較可靠。
    PY_MINOR_CAP=12
fi

# 參數是「主版號.次版號」字串；只接受 3.9 到 PY_MINOR_CAP。
python_ok() {
    local v_major v_minor
    v_major="$(echo "$1" | cut -d. -f1)"
    v_minor="$(echo "$1" | cut -d. -f2)"
    [ "$v_major" -eq 3 ] 2>/dev/null || return 1
    [ "$v_minor" -ge 9 ] 2>/dev/null || return 1
    [ "$v_minor" -le "$PY_MINOR_CAP" ] 2>/dev/null
}

VERSION_PROBE='import sys; v = sys.version_info; print(f"{v.major}.{v.minor}")'
PY_DOWNLOAD_URL="https://www.python.org/downloads/"
# 先找最穩的 3.12，往下試到 3.9，再試較新的 3.14、3.13，最後才用沒有標版本的 python3。
PY_CANDIDATES="python3.12 python3.11 python3.10 python3.9"
PY_CANDIDATES="$PY_CANDIDATES python3.14 python3.13 python3"
PY=""
for candidate in $PY_CANDIDATES; do
    command -v "$candidate" >/dev/null 2>&1 || continue
    found_ver="$("$candidate" -c "$VERSION_PROBE" 2>/dev/null)"
    if python_ok "$found_ver"; then
        PY="$candidate"
        echo "   ✅ 使用 $candidate（Python $found_ver）"
        break
    fi
    echo "   ⏭️  $candidate 是 Python $found_ver，不在本工具支援的範圍，略過"
done

if [ -z "$PY" ]; then
    echo "   ❌ 這台電腦沒有可用的 Python"
    echo "   👉 請到 $PY_DOWNLOAD_URL 安裝 Python 3.12，裝好後重開 Terminal 再執行一次"
    if older_mac; then
        echo "   ℹ️  這台 Mac 的系統比較舊，請裝 Python 3.12；3.13 以上的 onnxruntime 在舊系統上容易裝不起來。"
    fi
    open "$PY_DOWNLOAD_URL" 2>/dev/null || true
    exit 1
fi

# ── 第 2/4 步：虛擬環境 ──────────────────────────────────────────────────
echo ""
echo "📦 第 2/4 步：準備虛擬環境..."
mkdir -p "$INSTALL_DIR"
stale_reason=""
if [ -x "$VENV_PY" ]; then
    have_ver="$("$VENV_PY" -c "$VERSION_PROBE" 2>/dev/null || echo "0.0")"
    if python_ok "$have_ver"; then
        echo "   ⏭️  虛擬環境已經存在，沿用"
    else
        stale_reason="現有虛擬環境是 Python $have_ver，版本不合"
    fi
elif [ -d "$INSTALL_DIR/venv" ]; then
    stale_reason="現有虛擬環境缺檔"
fi
if [ -n "$stale_reason" ]; then
    echo "   ⚠ ${stale_reason}，重新建立..."
    rm -rf "$INSTALL_DIR/venv"
fi
if [ ! -x "$VENV_PY" ]; then
    "$PY" -m venv "$INSTALL_DIR/venv"
    echo "   ✅ 已建立 $INSTALL_DIR/venv"
fi

# ── 第 3/4 步：套件（faster-whisper 內建 PyAV，可以直接讀影音）────────────
echo ""
echo "📥 第 3/4 步：安裝 faster-whisper 與影音解碼套件（大約 1–3 分鐘）..."
# pip 一律經由 python3 -m pip 執行：venv 搬過位置後，bin/pip 的 shebang 仍指向舊路徑，直接呼叫會失敗（2026-11-29 實測）。
"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip -q 2>/dev/null || true
if ! "$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade -r "$SCRIPTS_SRC/requirements.txt" -q; then
    echo "   ❌ 套件沒有裝起來。請確認用的是 Python 3.12；還是失敗就截圖給老師。"
    exit 1
fi
echo "   ✅ 套件安裝完成"

# 指令啟動器：從技能資料夾安裝時直接指向主版本的 scripts/，主版本更新後不必重裝，也不會出現兩個版本。
# 只有從 skill.zip 臨時解開安裝時（暫存資料夾最後會刪掉），才把需要的腳本複製進安裝資料夾。
ROUTER_FILES="audio_to_md_auto.py audio_to_md_groq.py audio_to_md_whisperx.py audio_to_md.py audio_to_md_macwhisper.py audio_to_md_split.py check_proofread.py requirements.txt"
if [ -n "$UNPACKED" ]; then
    for name in $ROUTER_FILES; do
        cp "$SCRIPTS_SRC/$name" "$INSTALL_DIR/"
    done
    ROUTER_PATH="$INSTALL_DIR/audio_to_md_auto.py"
else
    ROUTER_PATH="$SCRIPTS_SRC/audio_to_md_auto.py"
fi
{
    echo '#!/bin/bash'
    echo 'DIR="$HOME/.codex/audio-to-md"'
    printf 'ROUTER=%q\n' "$ROUTER_PATH"
    echo 'if [ ! -f "$ROUTER" ]; then'
    echo '    echo "找不到 audio-to-md router：${ROUTER}。請重跑全域技能 audio-to-md/scripts/install.sh。" >&2'
    echo '    exit 1'
    echo 'fi'
    echo 'exec "$DIR/venv/bin/python3" "$ROUTER" "$@"'
} > "$INSTALL_DIR/audio-to-md"
chmod +x "$INSTALL_DIR/audio-to-md"
echo "   ✅ 指令啟動器 $INSTALL_DIR/audio-to-md → $ROUTER_PATH"

# 常駐雲端同意：只在互動終端、而且還沒有同意檔時問一次。
APPROVAL_FILE="$INSTALL_DIR/cloud-upload-approved"
if [ ! -f "$APPROVAL_FILE" ] && [ -t 0 ]; then
    printf "之後的正式轉錄，可以先上傳到 Groq、失敗才改用本機轉錄嗎？[y/N] "
    read -r AUDIO_TO_MD_CLOUD_REPLY
    case "$AUDIO_TO_MD_CLOUD_REPLY" in
        y|Y|yes|YES)
            printf "approved\n" > "$APPROVAL_FILE"
            chmod 600 "$APPROVAL_FILE"
            ;;
    esac
fi

# 技能 scripts/ 裡的 Mac 拖檔啟動器要有執行權限，雙擊才打得開。
if [ -f "$SCRIPTS_SRC/transcribe.command" ]; then
    chmod +x "$SCRIPTS_SRC/transcribe.command"
fi

# ---- 選配：選檔視窗的拖拉功能（tkinterdnd2）-------------------------------
# 要把檔案拖進視窗，開視窗的 Python 得有 Tk（8.6 以上）並裝好 tkinterdnd2。引擎 venv 有 Tk
# 就直接裝進去；沒有（例如 Homebrew 的 Python）就另外建一個只給視窗用的 gui-venv。
# 這一步失敗只會少了拖拉，按鈕選檔照常可用，所以不讓整個安裝失敗。
[ -f "$SCRIPTS_SRC/audio_md_gui.command" ] && chmod +x "$SCRIPTS_SRC/audio_md_gui.command"
has_tk() { "$1" -c 'import sys, tkinter; sys.exit(0 if tkinter.TkVersion >= 8.6 else 1)' >/dev/null 2>&1; }
gui_py=""
if [ -f "$SCRIPTS_SRC/requirements-dnd.txt" ]; then
    if has_tk "$VENV_PY"; then
        gui_py="$VENV_PY"
    elif [ -x "$INSTALL_DIR/gui-venv/bin/python3" ] && has_tk "$INSTALL_DIR/gui-venv/bin/python3"; then
        gui_py="$INSTALL_DIR/gui-venv/bin/python3"
    else
        uv_py="$(command -v uv >/dev/null 2>&1 && uv python find 3.12 2>/dev/null || true)"
        # uv's 3.12 first, then whatever newer-to-older python3.x is on PATH
        for base in "$uv_py" $(for m in 13 12 11 10; do printf 'python3.%s ' "$m"; done) python3; do
            [ -n "$base" ] || continue
            if command -v "$base" >/dev/null 2>&1 && has_tk "$base"; then
                rm -rf "$INSTALL_DIR/gui-venv"
                if "$base" -m venv "$INSTALL_DIR/gui-venv"; then
                    gui_py="$INSTALL_DIR/gui-venv/bin/python3"
                fi
                break
            fi
        done
    fi
fi
if [ -z "$gui_py" ]; then
    echo "   ⚠️  找不到帶 Tk 的 Python，選檔視窗先不裝拖拉功能（按鈕選檔照常可用）"
elif "$gui_py" -m pip install --upgrade --quiet -r "$SCRIPTS_SRC/requirements-dnd.txt" && "$gui_py" -c 'import tkinterdnd2' >/dev/null 2>&1; then
    echo "   ✅ 選檔視窗可以直接拖拉檔案了"
else
    echo "   ⚠️  拖拉套件 tkinterdnd2 沒裝成功，選檔視窗照樣能用按鈕選檔"
fi

# 這台電腦已有三 Agent 共用的 Python 工具 loader（chezmoi 管理）時，不碰 shell profile：
# 共用指令 audio-to-md 由 python-tools 的 bin/ 提供，PATH 交給 loader 處理。
SHARED_LOADER="$HOME/.config/agent-tools/python-tools.env"
if [ -f "$SHARED_LOADER" ]; then
    echo "   ⏭️  已有共用 loader（${SHARED_LOADER}），不修改 shell profile；請直接用共用指令 audio-to-md。"
else
    profile_file=""
    for rc_candidate in "$HOME/.zshrc" "$HOME/.bash_profile" "$HOME/.bashrc"; do
        if [ -f "$rc_candidate" ]; then
            profile_file="$rc_candidate"
            break
        fi
    done
    if [ -n "$profile_file" ] && ! grep -q "audio-to-md" "$profile_file" 2>/dev/null; then
        printf '\n# audio-to-md\nexport PATH="$HOME/.codex/audio-to-md:$PATH"\n' >> "$profile_file"
    fi
fi

# ── 第 4/4 步：先把 Whisper turbo 模型下載好（約 1.5GB）──────────────────
echo ""
echo "🧠 第 4/4 步：預先下載 Whisper 的 turbo 模型（large-v3-turbo，約 1.5GB）..."
echo "   ⏳ 這一步是 audio-to-md 才有的，第一次要等幾分鐘。"
echo "      （中文固定用 turbo 當品質底線，不會換成較小的模型）"
set +e   # 下載失敗（通常是網路斷了）不讓整個安裝停下來；第一次轉錄時會自動補下載
"$VENV_PY" - "$MODEL_NAME" <<'FETCH_MODEL'
import sys

import faster_whisper

name = sys.argv[1]
faster_whisper.WhisperModel(name, compute_type="int8", device="cpu")
print("   ✅ 模型準備好了：" + name)
FETCH_MODEL
fetch_status=$?
set -e
if [ "$fetch_status" -ne 0 ]; then
    echo "   ⚠ 模型這次沒有下載完（多半是網路問題），安裝還是算完成；第一次轉錄時會自動補下載，也可以再跑一次本安裝器。"
fi

# ── 最後檢查 ─────────────────────────────────────────────────────────────
echo ""
echo "🧪 檢查安裝結果..."
"$VENV_PY" -c "import av, ctranslate2, faster_whisper; print('   核心套件都能載入')"
"$INSTALL_DIR/audio-to-md" --help >/dev/null 2>&1 && echo "   ✅ 指令啟動器可以正常執行"
# 另外兩個本機備援不由本安裝器安裝，只回報有沒有，免得第一次走到備援才發現少了。
# WhisperX 要同時有 whisperx-python 和 video-processing-automation 的 transcribe_whisperx.py；
# 直接問 audio_to_md_whisperx.py（find_whisperx_python 與 SHARED_SCRIPT），找的位置和實際轉錄時一樣。
WX_STATUS="$("$VENV_PY" - "$(dirname "$ROUTER_PATH")" 2>/dev/null <<'WX_CHECK' || true
import sys
sys.path.insert(0, sys.argv[1])
import audio_to_md_whisperx as wx
if wx.find_whisperx_python() is None:
    print("no-runtime")
elif not wx.SHARED_SCRIPT.is_file():
    print("no-shared " + str(wx.SHARED_SCRIPT))
else:
    print("ok")
WX_CHECK
)"
case "$WX_STATUS" in
    ok)
        echo "   ✅ WhisperX（第一個本機備援，也負責分辨說話者）可以用" ;;
    no-shared*)
        echo "   ⚠️  有 whisperx-python，但找不到共用腳本 transcribe_whisperx.py（${WX_STATUS#no-shared }）："
        echo "      WhisperX 路線與 --speakers 都不能用；請確認全域技能 video-processing-automation 也在。" ;;
    *)
        echo "   ℹ️  沒有 WhisperX（whisperx-python）：本機轉錄會從 faster-whisper 開始，--speakers 也不能用。"
        echo "      要裝就跑 video-processing-automation/scripts/install_whisperx.sh" ;;
esac
# MacWhisper 也直接問 audio_to_md_macwhisper.availability()：要有共用腳本 transcribe_macwhisper.py、
# 找得到 mw 而且能執行；和選檔視窗的 --check、實際轉錄前的檢查是同一套，不會這裡說能用、轉錄時才說不能用。
MW_STATUS="$("$VENV_PY" - "$(dirname "$ROUTER_PATH")" 2>/dev/null <<'MW_CHECK' || true
import sys
sys.path.insert(0, sys.argv[1])
import audio_to_md_macwhisper as mw
ok, note = mw.availability()[:2]
print(("ok " if ok else "no ") + note)
MW_CHECK
)"
case "$MW_STATUS" in
    ok*)
        echo "   ✅ MacWhisper（最後一個本機備援）可以用：${MW_STATUS#ok }" ;;
    no*)
        echo "   ℹ️  MacWhisper 不能用：${MW_STATUS#no }"
        echo "      最後一個備援會略過（選配，不影響其他引擎）" ;;
    *)
        echo "   ℹ️  沒辦法檢查 MacWhisper（讀不到 audio_to_md_macwhisper.py）：最後一個備援會略過（選配）" ;;
esac

echo ""
echo "  ──────────────────────────────────────────────"
echo "    🎉 安裝完成"
echo "  ──────────────────────────────────────────────"
echo "    技能本身就在三 Agent 共用的主版本裡。"
echo "    Codex／Claude／AntiGravity 的入口請照 LazyPack Item 16 確認，"
echo "    重新載入後，三個 Agent 都用同一份 Markdown 做 Phase 2。"
echo ""
echo "    最簡單的用法：到全域技能的 scripts/ 資料夾，"
echo "    雙擊 👉 transcribe.command（轉逐字稿.command），"
echo "    把錄音或影片拖進視窗按 Enter，成品會出現在原始檔旁邊。"
echo "  ──────────────────────────────────────────────"
echo ""
echo "  拿到 .md 之後交給當前 Codex、Claude 或 AntiGravity，說「請校對並完成這份逐字稿知識庫」。"
echo "  🔧 想自己下指令：$INSTALL_DIR/audio-to-md ~/Desktop/錄音.m4a"
echo "  🔒 素材不能上傳時：$INSTALL_DIR/audio-to-md --local-only ~/Desktop/錄音.m4a"
echo ""
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_INSTALL_SH_E076E43CB8

# audio-to-md/scripts/place_desktop_launcher.ps1
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/place_desktop_launcher.ps1" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737'
﻿# 把 transcribe.bat 複製到桌面，變成可以直接把檔案拖上去的「🎤 拖檔轉逐字稿.bat」。
# 刻意放 .bat 本體、不建 .lnk 捷徑：檔案拖到 .bat 上，Windows 才會穩定地把路徑當成 %1 傳進去；
# 拖到指向 .bat 的捷徑時，實機上常常沒帶參數（學員回報過視窗一閃就關、什麼都沒輸出）。
# 編碼提醒：Windows PowerShell 5.1 要看到 BOM 才會用 UTF-8 讀這個檔，否則下面的中文與 emoji 會變成亂碼。
# 桌面位置用 GetFolderPath('Desktop') 取得，被 OneDrive 重新導向的桌面也找得到；Copy-Item 處理 Unicode 檔名沒問題。
$ErrorActionPreference = 'Stop'
$engineDir = Join-Path $env:USERPROFILE '.audio-to-md'
$launcher  = Join-Path $engineDir 'transcribe.bat'
$iconName  = '🎤 拖檔轉逐字稿'
try {
    if (-not (Test-Path $launcher)) {
        Write-Host "   沒有 $launcher，這次不放桌面啟動器。"
        exit 0
    }
    $desk = [Environment]::GetFolderPath('Desktop')
    if (-not $desk) { $desk = Join-Path $env:USERPROFILE 'Desktop' }   # 空字串或 $null 時退回家目錄的 Desktop
    # 舊版放過不能用的 .lnk 捷徑。不清掉的話桌面會同時有 .lnk 和 .bat，隱藏副檔名時看起來一模一樣，學員容易點錯。
    $staleLink = Join-Path $desk ($iconName + '.lnk')
    if (Test-Path -LiteralPath $staleLink) {
        Remove-Item -ErrorAction SilentlyContinue -Force -LiteralPath $staleLink
        Write-Host "   （舊版的桌面捷徑 .lnk 已移除）"
    }
    $target = Join-Path $desk ($iconName + '.bat')
    Copy-Item -LiteralPath $launcher -Destination $target -Force
    Write-Host "   ✅ 桌面上已經有可以拖檔的啟動器：$iconName.bat"
} catch {
    Write-Host "   （桌面啟動器沒放成功，但不影響使用：$($_.Exception.Message)）"
    Write-Host "   一樣可以把檔案拖到：$launcher"
    exit 0
}
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_PLACE_DESKTOP_LAUNCHER_PS1_AEB4369737

# audio-to-md/scripts/requirements-dnd.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements-dnd.txt")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements-dnd.txt" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F'
# 選配：讓選檔視窗可以直接把檔案拖進來（tkdnd 的 Python 包裝）。
# 裝不起來只會少了拖拉，按鈕選檔照常可用；不鎖版本。
tkinterdnd2
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_DND_TXT_2B14A4A45F

# audio-to-md/scripts/requirements.txt
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/requirements.txt" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94'
faster-whisper
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_REQUIREMENTS_TXT_7A3CE58E94

# audio-to-md/scripts/transcribe.bat
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat")"
python3 - "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.bat" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413'
import base64
from pathlib import Path
import sys
payload = """QGVjaG8gb2ZmDQpjaGNwIDY1MDAxID5udWwgMj4mMQ0KcmVtIFRoaXMgbGF1bmNoZXIgaGFzIHRv
IHN0YXkgcHVyZSBBU0NJSS4gQSB6aC1UVyBjb25zb2xlIChCaWc1LCBhIERCQ1MgY29kZXBhZ2Up
IGRlY29kZXMgdGhlDQpyZW0gLmJhdCB3aXRoIHRoZSBzeXN0ZW0gY29kZXBhZ2UsIHRoZSBtdWx0
aWJ5dGUgc2VxdWVuY2VzIHRoZW4gZGVzeW5jIGxpbmUgcGFyc2luZyBhbmQgY29tbWFuZHMNCnJl
bSBjb21lIG91dCBjaG9wcGVkIChzZXRsb2NhbCB0dXJucyBpbnRvICJ0bG9jYWwiLCBlY2hvIGlu
dG8gImhvIiBhbmQgc28gb24pLiBUaGUgQ2hpbmVzZQ0KcmVtIGd1aWRhbmNlIGlzIHByaW50ZWQg
YnkgdGhlIFB5dGhvbiBzY3JpcHRzIGluIFVURi04IGluc3RlYWQ7IHRoZSBjaGNwIDY1MDAxIGxp
bmUgYWJvdmUgZXhpc3RzDQpyZW0gb25seSBzbyB0aGF0IHRoZWlyIG91dHB1dCBzaG93cyBjb3Jy
ZWN0bHkuIERvIG5vdCBhZGQgYW55IG5vbi1BU0NJSSB0ZXh0IHRvIHRoaXMgZmlsZS4NCnNldGxv
Y2FsIEVuYWJsZUV4dGVuc2lvbnMNCnRpdGxlIGF1ZGlvLXRvLW1kIGRyb3AgbGF1bmNoZXINCg0K
c2V0ICJBVE1fSE9NRT0lVVNFUlBST0ZJTEUlXC5hdWRpby10by1tZCINCnNldCAiQVRNX1BZPSVB
VE1fSE9NRSVcdmVudlxTY3JpcHRzXHB5dGhvbi5leGUiDQpzZXQgIkFUTV9MT0c9JUFUTV9IT01F
JVxsYXN0X3J1bi5sb2ciDQo+IiVBVE1fTE9HJSIgZWNobyBbc3RhcnRdICVEQVRFJSAlVElNRSUg
Zmlyc3Q9IiV+MSIgMj5udWwNCnNldCAiTl9PSz0wIg0Kc2V0ICJOX0JBRD0wIg0KDQppZiBub3Qg
ZXhpc3QgIiVBVE1fUFklIiAoDQogICAgY2FsbCA6bm90ZSAiW2Vycm9yXSBlbmdpbmUtbWlzc2lu
ZyIgIiVBVE1fUFklIg0KICAgIGVjaG8uDQogICAgZWNobyBUaGUgbG9jYWwgZW5naW5lIGlzIG1p
c3Npbmc6ICIlQVRNX0hPTUUlIg0KICAgIGVjaG8gUnVuIGluc3RhbGwuYmF0IG9uY2UsIHRoZW4g
ZHJvcCB5b3VyIGZpbGVzIG9uIHRoaXMgbGF1bmNoZXIgYWdhaW4uDQogICAgZWNoby4NCiAgICBw
YXVzZQ0KICAgIGV4aXQgL2IgMQ0KKQ0KDQppZiAiJX4xIj09IiIgKA0KICAgID4+IiVBVE1fTE9H
JSIgZWNobyBbaW5mb10gbm8gZmlsZSBkcm9wcGVkIDI+bnVsDQogICAgZWNoby4NCiAgICBlY2hv
IFVzYWdlOiBkcm9wIG9uZSBvciBtb3JlIGF1ZGlvIG9yIHZpZGVvIGZpbGVzIG9udG8gdGhpcyAu
YmF0IGljb24gYW5kIGxldCBnby4NCiAgICBlY2hvIE9wZW5pbmcgaXQgd2l0aCBhIGRvdWJsZS1j
bGljayBoYW5kcyBpdCBubyBmaWxlIHRvIHdvcmsgb24uDQogICAgZWNoby4NCiAgICBwYXVzZQ0K
ICAgIGV4aXQgL2IgMA0KKQ0KDQo6bmV4dF9maWxlDQppZiAiJX4xIj09IiIgZ290byBzdW1tYXJ5
DQpjYWxsIDpub3RlICJbZmlsZV0iICIlfm54MSINCmVjaG8uDQplY2hvID09PT09PT09PT09PT09
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQ0KY2FsbCA6c2F5
ICJOb3cgdHJhbnNjcmliaW5nIiAiJX5ueDEiDQplY2hvIChUaGUgZmlyc3QgbG9jYWwgcnVuIGRv
d25sb2FkcyBhIHNwZWVjaCBtb2RlbCBvZiBhYm91dCAxLjVHQiwgc28gaXQgdGFrZXMgYSB3aGls
ZS4pDQplY2hvID09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PQ0KcmVtIFRoZSBmb2xkZXIgZnJvbSAlfmRwMSBhbHdheXMgZW5kcyBpbiBh
IGJhY2tzbGFzaC4gR2l2ZW4gYXMgLW8gIkM6XGRpclwiIHRoZSBmaW5hbCBcIiBjb3VudHMNCnJl
bSBhcyBhbiBlc2NhcGVkIHF1b3RlIHVuZGVyIHRoZSBXaW5kb3dzIEMgcnVudGltZSBydWxlcyBh
bmQgUHl0aG9uIGdldHMgYSBicm9rZW4gcGF0aCwgc28gdGhlDQpyZW0gbGFzdCBjaGFyYWN0ZXIg
aXMgcmVtb3ZlZCBmaXJzdC4NCnNldCAiT1VURElSPSV+ZHAxIg0KaWYgIiVPVVRESVI6fi0xJSI9
PSJcIiBzZXQgIk9VVERJUj0lT1VURElSOn4wLC0xJSINCiIlQVRNX1BZJSIgIiVBVE1fSE9NRSVc
YXVkaW9fdG9fbWRfYXV0by5weSIgIiV+MSIgLW8gIiVPVVRESVIlIg0KaWYgZXJyb3JsZXZlbCAx
ICgNCiAgICBjYWxsIDpub3RlICJbZmFpbF0iICIlfm54MSINCiAgICBjYWxsIDpzYXkgIltYXSBG
QUlMRUQiICIlfm54MSINCiAgICBzZXQgL2EgTl9CQUQrPTENCikgZWxzZSAoDQogICAgY2FsbCA6
bm90ZSAiW29rXSIgIiV+bngxIg0KICAgIGNhbGwgOnNheSAiW09LXSBmaW5pc2hlZCIgIiV+bngx
Ig0KICAgIHNldCAvYSBOX09LKz0xDQogICAgc3RhcnQgIiIgIiVPVVRESVIlIg0KKQ0Kc2hpZnQN
CmdvdG8gbmV4dF9maWxlDQoNCjpzdW1tYXJ5DQo+PiIlQVRNX0xPRyUiIGVjaG8gW2RvbmVdIERP
TkU9JU5fT0slIEZBSUw9JU5fQkFEJSAyPm51bA0KZWNoby4NCmVjaG8gLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tDQppZiAlTl9CQUQl
IGd0ciAwICgNCiAgICBlY2hvIEZpbmlzaGVkICVOX09LJSwgZmFpbGVkICVOX0JBRCUuIFRha2Ug
YSBzY3JlZW5zaG90IG9mIHRoaXMgd2luZG93IGZvciB5b3VyIHRlYWNoZXIuDQogICAgZWNobyBM
b2cgZmlsZTogIiVBVE1fTE9HJSINCikgZWxzZSAoDQogICAgZWNobyBFdmVyeXRoaW5nIGZpbmlz
aGVkIF4oJU5fT0slIGZpbGVeKHNeKV4pLg0KKQ0KZWNobyBFYWNoIHRyYW5zY3JpcHQgLm1kIGlz
IHdyaXR0ZW4gYmVzaWRlIGl0cyBvcmlnaW5hbCBmaWxlLg0KZWNobyBOZXh0OiBoYW5kIHRoYXQg
Lm1kIHRvIHRoZSBjdXJyZW50IENvZGV4LCBDbGF1ZGUgb3IgQW50aUdyYXZpdHkgYWdlbnQgZm9y
IFBoYXNlIDIuDQplY2hvIC0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLQ0KZWNoby4NCnBhdXNlDQpleGl0IC9iIDANCg0KcmVtIC0tIHBy
aW50IGEgbGFiZWwgYW5kIGEgZmlsZSBuYW1lOyBkZWxheWVkIGV4cGFuc2lvbiBrZWVwcyBuYW1l
cyB3aXRoIHNoZWxsIG1ldGFjaGFyYWN0ZXJzIGludGFjdCAtLQ0KOnNheQ0Kc2V0bG9jYWwgRW5h
YmxlRGVsYXllZEV4cGFuc2lvbg0Kc2V0ICJzYXlfbGFiZWw9JX4xIg0Kc2V0ICJzYXlfbmFtZT0l
fjIiDQplY2hvICFzYXlfbGFiZWwhOiAhc2F5X25hbWUhDQplbmRsb2NhbA0KZ290byA6ZW9mDQoN
CnJlbSAtLSBhZGQgb25lIGxpbmUgdG8gbGFzdF9ydW4ubG9nOyBjYWxsZXJzIHF1b3RlIHRoZSBu
YW1lLCBzbyB0aGlzIGFsc28gd29ya3MgaW5zaWRlIHBhcmVudGhlc2lzZWQgYmxvY2tzIC0tDQo6
bm90ZQ0KPj4iJUFUTV9MT0clIiBlY2hvICV+MSAlfjIgMj5udWwNCmdvdG8gOmVvZg0K"""
Path(sys.argv[1]).write_bytes(base64.b64decode(payload))
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_BAT_5D0AEA4413

# audio-to-md/scripts/transcribe.command
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command" <<'AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D'
#!/bin/bash
# audio-to-md 的 Mac 拖檔啟動器：雙擊打開，把錄音或影片拖進視窗再按 Enter，就會產生逐字稿知識庫。
# 拖檔會照常駐同意檔決定要不要先上傳 Groq；不能上傳的素材別用拖檔，改在 Terminal 執行
#   audio-to-md --local-only "<檔案>"
# 也可以帶參數執行本檔（例如 transcribe.command --local-only），多出來的參數會原封不動交給 router。
#
# 依下列順序找 router，不假設安裝資料夾裡一定有複本：
#   1. 本檔所在資料夾的 audio_to_md_auto.py（在全域技能 scripts/ 裡雙擊時，用的就是主版本）
#   2. install.sh 建立的指令啟動器 ~/.codex/audio-to-md/audio-to-md（指向主版本，或解壓安裝時留下的複本）
#   3. 舊版安裝留下的 ~/.codex/audio-to-md/audio_to_md_auto.py
ENGINE_HOME="$HOME/.codex/audio-to-md"
VENV_PY="$ENGINE_HOME/venv/bin/python3"
HERE="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
LAUNCH=()

pause_window() {
    read -r -p "按 Enter 關閉視窗..." _
}

if [ -x "$VENV_PY" ] && [ -n "$HERE" ] && [ -f "$HERE/audio_to_md_auto.py" ]; then
    LAUNCH=("$VENV_PY" "$HERE/audio_to_md_auto.py")
elif [ -x "$ENGINE_HOME/audio-to-md" ]; then
    LAUNCH=("$ENGINE_HOME/audio-to-md")
elif [ -x "$VENV_PY" ] && [ -f "$ENGINE_HOME/audio_to_md_auto.py" ]; then
    LAUNCH=("$VENV_PY" "$ENGINE_HOME/audio_to_md_auto.py")
fi

if [ "${#LAUNCH[@]}" -eq 0 ]; then
    echo "找不到本機引擎：${VENV_PY} 不存在，或是旁邊沒有 audio_to_md_auto.py。"
    echo "請先到全域技能 audio-to-md/scripts/ 執行一次 install.sh，再回來用這個啟動器。"
    pause_window
    exit 1
fi

echo "=================================================="
echo "  audio-to-md｜拖進檔案，轉成逐字稿"
echo "=================================================="
echo "請把錄音或影片拖進這個視窗，再按 Enter："
read -r -e dropped

# Terminal 拖檔時，路徑可能被一對引號包住，也可能把空格、括號、&、單引號用反斜線跳脫；兩種都還原成原本的路徑。
dropped="${dropped# }"
dropped="${dropped% }"
first_ch="${dropped:0:1}"
last_ch="${dropped: -1}"
if [ "$first_ch" = '"' ] && [ "$last_ch" = '"' ]; then
    dropped="${dropped#\"}"
    dropped="${dropped%\"}"
elif [ "$first_ch" = "'" ] && [ "$last_ch" = "'" ]; then
    dropped="${dropped#\'}"
    dropped="${dropped%\'}"
else
    dropped="$(printf '%s' "$dropped" | sed -E 's/\\(.)/\1/g')"
fi

if [ -z "$dropped" ] || [ ! -f "$dropped" ]; then
    echo "收到的不是一個存在的檔案路徑。"
    pause_window
    exit 1
fi

dest_dir="$(dirname "$dropped")"
echo ""
echo "正在轉錄：$(basename "$dropped")"
echo "（先試 Groq；改走本機時，第一次要下載約 1.5GB 的語音模型，會等上幾分鐘）"
"${LAUNCH[@]}" "$dropped" -o "$dest_dir" "$@"
code=$?
echo ""
if [ "$code" -ne 0 ]; then
    echo "⚠ 這次沒有轉成功，請把這個視窗截圖給老師。"
else
    [ -n "${AUDIO_TO_MD_NO_OPEN:-}" ] || open "$dest_dir" 2>/dev/null
    echo "✅ 好了。產生的「*_逐字稿知識庫.md」就放在原始檔旁邊。"
    echo "接著把那個 .md 交給當前 Codex、Claude 或 AntiGravity，對它說："
    echo "「請校對並完成這份逐字稿知識庫（簡繁、錯字、斷句，再加上段落摘要與重點）」"
fi
echo ""
pause_window
AGENT_LAZYPACK_AUDIO_TO_MD_SCRIPTS_TRANSCRIBE_COMMAND_738AE21A9D
chmod +x "{{SYNC_ROOT}}/skills/audio-to-md/scripts/transcribe.command"

# audio-to-md/tests/test_audio_notes.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_notes.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_notes.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_NOTES_PY_5EA990A79D'
"""語音備忘與精華筆記（audio_notes.py）：入口、骨架、時間點與原稿的對應檢查。

不上傳、不轉錄：輸入一律是假的逐字稿；「音檔」入口用一支假的 router 取代。聽錯詞表用暫存資料夾裡的假表。
"""
from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
os.environ["MISHEAR_TABLE"] = "off"          # 測試不讀真的聽錯詞表；要用的測試自己給 --table
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper

import audio_notes as notes  # noqa: E402

SCAFFOLD = """---
title: "memo"
segments: 4
---

# memo｜影音逐字稿知識庫

## ⏱ 00:00–06:00

> **段落摘要**：（當前 Agent 將填入：2-3 句重點）

**[00:03]** 明天下午三點前把報價單寄給王小明

**[00:11]** 🔸然後打開 call desk 看一下排程

**[00:20]** 週五要交的簡報先做大綱

**[01:05]** 剛剛說週五，不對，是週四
"""

TABLE = """| 常被聽成 | 正確寫法 | 類別 | 備註 |
| :-- | :-- | :-- | :-- |
| Call Desk | Codex | 工具 | |
"""

FAKE_ROUTER = '''import sys
from pathlib import Path
args = sys.argv[1:]
out = Path(args[args.index("-o") + 1])
if "--fail" in args:
    sys.exit(7)
(out / "seen-args.txt").write_text(" ".join(args[3:]), encoding="utf-8")
if "--dry-run" not in args:
    (out / (Path(args[0]).stem + "_逐字稿知識庫.md")).write_text("**[00:01]** 買牛奶\\n", encoding="utf-8")
'''


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = notes.main([str(a) for a in argv])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.desk = tempfile.TemporaryDirectory()
        self.addCleanup(self.desk.cleanup)
        self.dir = Path(self.desk.name)
        self.transcript = self.put("memo_逐字稿知識庫.md", SCAFFOLD)

    def put(self, name, text):
        place = self.dir / name
        place.write_text(text, encoding="utf-8")
        return place

    def read(self, name):
        return (self.dir / name).read_text(encoding="utf-8")


class MemoTests(Base):
    def make(self):
        self.assertEqual(run("memo", self.transcript)[0], 0)
        return self.dir / "memo_語音備忘.md"

    def fill(self, note, todo="- [ ] 寄報價單（對象：王小明；期限：明天 15:00 前）\n- [ ] 做簡報大綱（期限：週四）",
             unsure="無"):
        text = note.read_text(encoding="utf-8")
        lines = []
        for line in text.splitlines():
            if line.startswith("- [ ] " + notes.PLACEHOLDER):
                lines.append(todo)
            elif line.startswith(notes.PLACEHOLDER):
                lines.append(unsure)
            else:
                lines.append(line)
        note.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_skeleton_keeps_the_transcript_word_for_word(self):
        note = self.make()
        text = note.read_text(encoding="utf-8")
        self.assertIn("type: voice-memo", text)
        self.assertIn("## 待辦", text)
        self.assertIn("## 不確定的詞", text)
        self.assertIn("**[00:11]** 然後打開 call desk 看一下排程", text)
        self.assertEqual(self.transcript.read_text(encoding="utf-8"), SCAFFOLD)

    def test_unfilled_skeleton_fails(self):
        note = self.make()
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("RESULT=FAIL", out)
        self.assertIn("沒換掉", out)

    def test_filled_memo_passes(self):
        note = self.make()
        self.fill(note)
        code, out, _ = run("check", note)
        self.assertEqual((code, out.strip().splitlines()[-1]), (0, "RESULT=PASS"))

    def test_no_todo_is_written_as_none(self):
        note = self.make()
        self.fill(note, todo="無")
        self.assertEqual(run("check", note)[0], 0)

    def test_todo_must_be_one_line_each(self):
        note = self.make()
        self.fill(note, todo="- [ ] 寄報價單\n  對象是王小明\n這一行不是待辦")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("每項一行", out)

    def test_unsure_mark_needs_the_unsure_section(self):
        note = self.make()
        self.fill(note, todo="- [ ] 打開〔？call desk〕看排程")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("〔？…〕", out)
        note2 = self.dir / "memo_語音備忘.md"
        note2.write_text(note2.read_text(encoding="utf-8").replace("\n無\n", "\n- 〔？call desk〕[00:11]\n", 1), encoding="utf-8")
        self.assertEqual(run("check", note2)[0], 0)

    def test_rewriting_the_kept_transcript_fails(self):
        note = self.make()
        self.fill(note)
        note.write_text(note.read_text(encoding="utf-8").replace("明天下午三點前把報價單寄給王小明", "寄報價單"), encoding="utf-8")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("原始逐字稿", out)

    def test_source_transcript_gone_fails(self):
        note = self.make()
        self.fill(note)
        self.transcript.rename(self.dir / "moved.md")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("來源逐字稿不在", out)
        self.assertEqual(run("check", note, "--transcript", self.dir / "moved.md")[0], 0)

    def test_existing_note_is_not_overwritten(self):
        note = self.make()
        note.write_text("我整理好的\n", encoding="utf-8")
        code, _, err = run("memo", self.transcript)
        self.assertEqual(code, 2)
        self.assertIn("已經在了", err)
        self.assertEqual(note.read_text(encoding="utf-8"), "我整理好的\n")
        self.assertEqual(run("memo", self.transcript, "--force")[0], 0)
        kept = [p for p in self.dir.iterdir() if ".before-" in p.name]
        self.assertEqual([p.read_text(encoding="utf-8") for p in kept], ["我整理好的\n"])

    def test_plain_text_and_srt_inputs(self):
        plain = self.put("口述.txt", "買牛奶\n週五前回信給房東\n")
        self.assertEqual(run("memo", plain)[0], 0)
        self.assertIn("週五前回信給房東", self.read("口述_語音備忘.md"))
        srt = self.put("clip.srt", "1\n00:00:01,000 --> 00:00:02,000\n買牛奶\n還有雞蛋\n\n2\n00:01:05,500 --> 00:01:07,000\n回信\n")
        self.assertEqual(run("memo", srt)[0], 0)
        text = self.read("clip_語音備忘.md")
        self.assertIn("**[00:01]** 買牛奶 還有雞蛋", text)
        self.assertIn("**[01:05]** 回信", text)

    def test_mishear_table_hits_are_listed(self):
        table = self.put("表.md", TABLE)
        code, out, _ = run("memo", self.transcript, "--table", table)
        self.assertEqual(code, 0)
        self.assertIn("聽錯詞表命中 1 處", out)
        self.assertIn("「call desk」→ Codex", self.read("memo_語音備忘.md"))

    def test_missing_table_is_one_quiet_line(self):
        code, out, err = run("memo", self.transcript)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("這次不用聽錯詞表", out)

    def test_missing_mishear_script_is_not_an_error(self):
        lines, said = notes.mishear_hits([self.transcript], script=None) if notes.find_mishear() is None else \
            notes.mishear_hits([self.transcript], script=self.dir / "nowhere.py")
        self.assertEqual(lines, [])
        self.assertIn("沒有查", said)

    def test_empty_transcript_is_refused(self):
        empty = self.put("空.md", "# 沒有逐字稿\n")
        self.assertEqual(run("memo", empty)[0], 2)


class EntryTests(Base):
    """輸入是音檔：轉錄交給 router，旗標原樣轉過去；這裡用假的 router。"""

    def test_media_goes_through_the_router_with_the_flags(self):
        router = self.put("fake_router.py", FAKE_ROUTER)
        media = self.dir / "memo2.m4a"
        media.write_bytes(b"not really audio")
        out = self.dir / "out"
        made = notes.transcribe(media, out, ["--local-only", "--speakers", "off"], router)
        self.assertEqual([p.name for p in made], ["memo2_逐字稿知識庫.md"])
        self.assertEqual((out / "seen-args.txt").read_text(encoding="utf-8"), "--local-only --speakers off")

    def test_router_failure_stops_without_a_note(self):
        router = self.put("fake_router.py", FAKE_ROUTER)
        media = self.dir / "memo3.m4a"
        media.write_bytes(b"x")
        with self.assertRaises(SystemExit) as stopped, contextlib.redirect_stderr(io.StringIO()):
            notes.transcribe(media, self.dir / "out", ["--fail"], router)
        self.assertEqual(stopped.exception.code, 1)
        self.assertEqual(list((self.dir / "out").glob("*語音備忘*")), [])

    def test_local_only_and_passthrough_reach_the_router(self):
        router = self.put("fake_router.py", FAKE_ROUTER)
        media = self.dir / "memo4.m4a"
        media.write_bytes(b"x")
        old = notes.ROUTER
        notes.ROUTER = router
        try:
            code, out, _ = run("memo", media, "--local-only", "--", "--language", "zh")
        finally:
            notes.ROUTER = old
        self.assertEqual(code, 0)
        self.assertEqual((self.dir / "seen-args.txt").read_text(encoding="utf-8"), "--language zh --local-only")
        self.assertIn("**[00:01]** 買牛奶", self.read("memo4_語音備忘.md"))

    def test_passthrough_flags_are_refused_for_a_transcript(self):
        code, _, err = run("memo", self.transcript, "--", "--language", "zh")
        self.assertEqual(code, 2)
        self.assertIn("用不到", err)

    def test_real_router_accepts_what_is_passed(self):
        import audio_to_md_auto as router
        args = router.build_parser().parse_args(["x.m4a", "-o", "out", "--local-only"])
        self.assertTrue(args.local_only)


def part(number, total, start):
    rows = "\n\n".join(f"**[{notes.clock(start + k * 60)}]** 第 {number} 部分第 {k} 句" for k in range(3))
    return f"---\nsegments: 3\n---\n\n## ⏱ 段\n\n{rows}\n"


class HighlightsTests(Base):
    def setUp(self):
        super().setUp()
        self.parts = [self.put(f"talk_逐字稿知識庫_part{n}of2.md", part(n, 2, (n - 1) * 1200)) for n in (1, 2)]

    def make(self):
        self.assertEqual(run("highlights", *reversed(self.parts))[0], 0)
        return self.dir / "talk_精華筆記.md"

    def fill(self, note, topics, fixes="無", index=True):
        text = note.read_text(encoding="utf-8")
        head, rest = text.split("\n## 主題：", 1)
        head += "\n"
        tail = rest[rest.index("## 聽錯詞表命中"):]
        if index:
            head = head.replace(f"- {notes.PLACEHOLDER}：這個 part 講到的主題與時間點）", "- 開場 [00:00]")
        note.write_text(head + topics + "\n## 更正\n\n" + fixes + "\n\n" + tail, encoding="utf-8")

    GOOD = "## 主題：工具\n\n- 先講工具 [21:00]\n- 再補一句 [00:00]\n\n## 主題：流程\n\n- 流程一 [01:00] [22:00]\n"

    def test_skeleton_lists_parts_in_order_and_keeps_the_sources_out(self):
        note = self.make()
        text = note.read_text(encoding="utf-8")
        self.assertIn("type: highlights", text)
        self.assertLess(text.index("part1of2"), text.index("part2of2"))
        self.assertIn("### part 1（talk_逐字稿知識庫_part1of2.md，00:00–02:00）", text)
        self.assertIn("### part 2（talk_逐字稿知識庫_part2of2.md，20:00–22:00）", text)
        self.assertNotIn("第 1 部分第 0 句", text)

    def test_single_transcript_has_no_part_index(self):
        self.assertEqual(run("highlights", self.transcript)[0], 0)
        self.assertNotIn("分段索引", self.read("memo_精華筆記.md"))

    def test_unfilled_fails(self):
        note = self.make()
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("沒換掉", out)

    def test_filled_by_topic_passes(self):
        note = self.make()
        self.fill(note, self.GOOD)
        code, out, _ = run("check", note)
        self.assertEqual((code, out.strip().splitlines()[-1]), (0, "RESULT=PASS"), out)
        self.assertNotIn("WARN", out)

    def test_time_point_not_in_the_transcript_fails(self):
        note = self.make()
        self.fill(note, self.GOOD.replace("[21:00]", "[21:30]"))
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("[21:30]", out)
        self.assertIn("找不到", out)

    def test_topic_without_a_time_point_fails(self):
        note = self.make()
        self.fill(note, self.GOOD + "\n## 主題：沒有出處\n\n- 憑印象寫的\n")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("主題「沒有出處」沒有任何時間點", out)

    def test_bullet_without_a_time_point_is_a_warning(self):
        note = self.make()
        self.fill(note, self.GOOD + "- 少了時間的一條\n")
        code, out, _ = run("check", note)
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        self.assertIn("沒帶時間點", out)

    def test_no_topics_fails(self):
        note = self.make()
        self.fill(note, "- 只有流水帳 [00:00]\n")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("沒有任何「## 主題：」", out)

    def test_chronological_copy_is_a_warning(self):
        note = self.make()
        self.fill(note, "## 主題：前半\n\n- a [00:00]\n- b [01:00]\n\n## 主題：後半\n\n- c [20:00]\n- d [21:00]\n")
        code, out, _ = run("check", note)
        self.assertEqual(code, 0)
        self.assertIn("照先後排列", out)

    def test_corrections_need_time_points(self):
        note = self.make()
        self.fill(note, self.GOOD, fixes="- 原本說週五 → 更正為週四")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("「更正」有 1 筆沒帶時間點", out)
        note.write_text(note.read_text(encoding="utf-8").replace("- 原本說週五 → 更正為週四", "- [01:00] 原本說週五 → 更正為週四（[22:00]）"),
                        encoding="utf-8")
        self.assertEqual(run("check", note)[0], 0)

    def test_missing_corrections_section_fails(self):
        note = self.make()
        self.fill(note, self.GOOD)
        note.write_text(note.read_text(encoding="utf-8").replace("## 更正\n\n無\n", ""), encoding="utf-8")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("沒有「## 更正」", out)

    def test_changed_transcript_is_a_warning_and_time_points_use_the_new_one(self):
        note = self.make()
        self.fill(note, self.GOOD)
        self.parts[0].write_text(self.parts[0].read_text(encoding="utf-8").replace("第 1 部分第 0 句", "校過的第 0 句"), encoding="utf-8")
        code, out, _ = run("check", note)
        self.assertEqual(code, 0)
        self.assertIn("改過", out)

    def test_transcript_without_timestamps_is_refused(self):
        plain = self.put("沒時間.txt", "一句\n兩句\n")
        code, _, err = run("highlights", plain)
        self.assertEqual(code, 2)
        self.assertIn("沒有時間戳", err)

    def test_check_refuses_a_file_that_is_not_a_note(self):
        self.assertEqual(run("check", self.transcript)[0], 2)


class ReviewFixTests(HighlightsTests):
    """審查（2027-01-01）：少一個 part 要報；看不懂的時間點要報，不能略過後仍 PASS。"""

    def test_missing_part_is_refused_when_making(self):
        three = [self.put(f"long_逐字稿知識庫_part{n}of3.md", part(n, 3, (n - 1) * 1200)) for n in (1, 3)]
        code, _, err = run("highlights", *three)
        self.assertEqual(code, 2)
        self.assertIn("少了第 2 個", err)
        self.assertFalse((self.dir / "long_精華筆記.md").exists())
        code, _, err = run("highlights", self.parts[0])                  # 只給 part1of2
        self.assertEqual(code, 2)
        self.assertIn("少了第 2 個", err)

    def test_mixed_or_repeated_parts_are_refused(self):
        other = self.put("long_逐字稿知識庫_part1of3.md", part(1, 3, 0))
        self.assertEqual(run("highlights", self.parts[0], self.parts[1], other)[0], 2)
        self.assertEqual(run("highlights", self.parts[0], self.parts[1], self.transcript)[0], 2)
        self.assertIsNone(notes.parts_problem(self.parts))
        self.assertIsNone(notes.parts_problem([self.transcript]))

    def test_part_missing_at_check_time_fails(self):
        note = self.make()
        self.fill(note, self.GOOD)
        self.assertEqual(run("check", note)[0], 0)
        code, out, _ = run("check", note, "--transcript", self.parts[0])
        self.assertEqual(code, 1)
        self.assertIn("少了第 2 個", out)

    def test_time_point_formats(self):
        self.assertEqual(notes.point_seconds("122:03"), 122 * 60 + 3)
        self.assertEqual(notes.point_seconds("1:02:03"), 3723)
        self.assertEqual(notes.point_seconds("02:05"), 125)
        for odd in ("0:5", "1:2:3", "00:75", "1:75:00", "5"):
            self.assertIsNone(notes.point_seconds(odd) if ":" in odd else None, odd)

    def test_odd_time_points_are_reported_not_skipped(self):
        note = self.make()
        self.fill(note, self.GOOD + "- 另一條 [0:5]\n- 再一條 [1:2:3]\n")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("2 個看不懂的時間點：[0:5]、[1:2:3]", out)

    def test_long_minutes_and_hour_forms_are_understood(self):
        long = self.put("lec_逐字稿知識庫.md", "**[02:02:03]** 兩小時後\n\n**[00:21:00]** 前面\n")
        self.assertEqual(run("highlights", long)[0], 0)
        note = self.dir / "lec_精華筆記.md"
        text = note.read_text(encoding="utf-8")
        head, rest = text.split("\n## 主題：", 1)
        tail = rest[rest.index("## 聽錯詞表命中"):]
        note.write_text(head + "\n## 主題：甲\n\n- 後段 [122:03] [2:02:03]\n- 前段 [21:00]\n\n## 更正\n\n無\n\n" + tail, encoding="utf-8")
        code, out, _ = run("check", note)
        self.assertEqual(code, 0, out)
        note.write_text(note.read_text(encoding="utf-8").replace("[122:03]", "[123:03]"), encoding="utf-8")
        code, out, _ = run("check", note)
        self.assertEqual(code, 1)
        self.assertIn("[123:03]", out)


class DocumentTests(unittest.TestCase):
    def test_skill_names_both_modes_and_the_table(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for word in ("audio_notes.py memo", "audio_notes.py highlights", "audio_notes.py check",
                     "{{SYNC_ROOT}}/knowledge/聽錯詞表.md", "mishear_terms.py"):
            self.assertIn(word, text)


class FakeConverter:
    """測試用：只換幾個字，另外故意把「余」換成「餘」，用來確認繁體行不會被送去轉。"""
    MAP = {"录": "錄", "这": "這", "个": "個", "视": "視", "频": "頻", "余": "餘"}

    def convert(self, text):
        return "".join(self.MAP.get(ch, ch) for ch in text)


class PromptAndSimplifiedHints(Base):
    """2027-01-01 晚修：主題詞聽錯時沒有提醒可以給名詞提示；簡體字只提醒、沒說怎麼轉；沒有 OpenCC 時連提醒都沒有。"""

    def media_run(self, *extra):
        router = self.put("fake_router.py", FAKE_ROUTER)
        media = self.dir / "talk.m4a"
        media.write_bytes(b"x")
        old = notes.ROUTER
        notes.ROUTER = router
        try:
            return run("memo", media, "--force", *extra)
        finally:
            notes.ROUTER = old

    def test_media_without_a_prompt_gets_the_hint(self):
        code, out, _ = self.media_run()
        self.assertEqual(code, 0)
        self.assertIn("沒有給名詞提示", out)
        self.assertIn("--prompt", out)

    def test_no_hint_when_a_prompt_was_given_or_the_input_is_a_transcript(self):
        code, out, _ = self.media_run("--", "--prompt", "蚊子、登革熱")
        self.assertEqual(code, 0)
        self.assertNotIn("沒有給名詞提示", out)
        code, out, _ = run("memo", self.transcript)
        self.assertEqual(code, 0)
        self.assertNotIn("沒有給名詞提示", out)

    def test_simplified_lines_are_counted_without_opencc_and_the_command_is_printed(self):
        old = notes.converter_or_none
        notes.converter_or_none = lambda: None
        try:
            plain = self.put("s_逐字稿知識庫.md", "**[00:01]** 这个视频是上周录制的\n\n**[00:05]** 余致力國民革命\n")
            code, out, _ = run("memo", plain)
        finally:
            notes.converter_or_none = old
        self.assertEqual(code, 0)
        self.assertIn("有 1 行含簡體字", out)
        self.assertIn("traditional", out)
        self.assertIn(str(plain), out)
        code, out, _ = run("memo", self.transcript, "--force")          # 全繁體：不提
        self.assertNotIn("簡體", out)

    def test_traditional_writes_a_new_file_and_leaves_traditional_lines_alone(self):
        source = self.put("s_逐字稿知識庫.md", "**[00:01]** 这个视频是上周录制的\n\n**[00:05]** 余致力國民革命\n")
        before = source.read_bytes()
        old = notes.converter_or_none
        notes.converter_or_none = FakeConverter
        try:
            code, out, _ = run("traditional", source)
            self.assertEqual(code, 0)
            made = self.dir / "s_逐字稿知識庫_繁體.md"
            self.assertEqual(made.read_text(encoding="utf-8"), "**[00:01]** 這個視頻是上周錄制的\n\n**[00:05]** 余致力國民革命\n")
            self.assertEqual(source.read_bytes(), before)
            self.assertIn("轉了 1 行", out)
            code, _, err = run("traditional", source)                   # 不覆寫
            self.assertEqual(code, 2)
            self.assertIn("已經在了", err)
            code, out, _ = run("traditional", self.transcript)          # 沒有簡體：不另存
            self.assertEqual(code, 0)
            self.assertFalse((self.dir / "memo_逐字稿知識庫_繁體.md").exists())
        finally:
            notes.converter_or_none = old

    def test_traditional_without_opencc_says_how_to_run_it(self):
        source = self.put("s_逐字稿知識庫.md", "**[00:01]** 这个\n")
        old = notes.converter_or_none
        notes.converter_or_none = lambda: None
        try:
            code, _, err = run("traditional", source)
        finally:
            notes.converter_or_none = old
        self.assertEqual(code, 2)
        self.assertIn("python-tools-python", err)
        self.assertFalse((self.dir / "s_逐字稿知識庫_繁體.md").exists())


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_NOTES_PY_5EA990A79D

# audio-to-md/tests/test_audio_to_md.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_audio_to_md.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1'
"""audio-to-md 腳本測試：分檔、Groq 路線、router、校稿自檢、拖檔啟動器、文件旗標一致性。

不上傳、不轉錄、不下載模型：Groq 呼叫用假資料取代，啟動器用假的 venv python。
執行：python3 -m unittest discover -s tests（在 audio-to-md 資料夾裡）
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper（第三輪審查第 4 條）

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

import audio_to_md_split as split  # noqa: E402
import audio_to_md_groq as groq  # noqa: E402
import audio_to_md_auto as router  # noqa: E402
import audio_to_md_whisperx as wx  # noqa: E402
import check_proofread as proof  # noqa: E402


def make_segments(minutes: int, step_sec: int = 30, logprob: float = -0.3) -> list[dict]:
    segs = []
    for start in range(0, minutes * 60, step_sec):
        segs.append({"start": float(start), "end": float(start + step_sec - 1),
                     "text": f"第{start}秒這一句話", "avg_logprob": logprob})
    return segs


class SplitTests(unittest.TestCase):
    def test_short_audio_is_not_split(self):
        segs = make_segments(20)
        do_split, minutes, parts = split.plan_parts(segs, 20 * 60, 6, 35, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)
        self.assertEqual(len(parts[0]), len(segs))
        self.assertEqual(minutes, 18)

    def test_long_audio_splits_into_aligned_parts(self):
        segs = make_segments(50)
        do_split, minutes, parts = split.plan_parts(segs, 50 * 60, 6, 35, 18)
        self.assertTrue(do_split)
        self.assertEqual(minutes, 18)
        self.assertEqual(len(parts), 3)
        self.assertEqual(sum(len(p) for p in parts), len(segs))
        self.assertTrue(all(s["start"] < 18 * 60 for s in parts[0]))

    def test_split_min_zero_disables_splitting(self):
        segs = make_segments(90)
        do_split, _, parts = split.plan_parts(segs, 90 * 60, 6, 0, 18)
        self.assertFalse(do_split)
        self.assertEqual(len(parts), 1)

    def test_write_transcripts_writes_parts_and_guide(self):
        segs = make_segments(40)
        with tempfile.TemporaryDirectory() as tmp:
            result = split.write_transcripts(
                tmp, "demo_逐字稿知識庫", "demo_長稿校稿說明.txt", segs, 40 * 60, 6, 35, 18,
                lambda pseg, info: f"parts={len(pseg)} info={bool(info)}\n", lambda sec: f"{int(sec)}s")
            names = sorted(os.listdir(tmp))
            self.assertTrue(result["split"])
            self.assertIn("demo_逐字稿知識庫_part1of3.md", names)
            self.assertIn("demo_長稿校稿說明.txt", names)
            guide = Path(tmp, "demo_長稿校稿說明.txt").read_text(encoding="utf-8")
            self.assertIn("check_proofread.py", guide)


class GroqRouteTests(unittest.TestCase):
    def test_normalize_keeps_avg_logprob(self):
        data = {"segments": [{"start": 0, "end": 2, "text": " 你好 ", "avg_logprob": -1.2},
                             {"start": 2, "end": 3, "text": "  "}]}
        segs = groq.normalize_segments(data)
        self.assertEqual(len(segs), 1)
        self.assertEqual(segs[0]["avg_logprob"], -1.2)

    def test_scaffold_marks_low_confidence(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "清楚發音", "avg_logprob": -1.5},
                {"start": 3.0, "end": 5.0, "text": "正常一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("demo", "demo.m4a", "m", "zh", 5.0, segs, 6)
        self.assertIn("**[00:00]** 🔸清楚發音", md)
        self.assertIn("**[00:03]** 正常一句", md)

    def _run_process(self, minutes: int, extra: list[str]) -> tuple[Path, dict]:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "lecture.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": minutes * 60.0, "language": "zh",
                "segments": make_segments(minutes, logprob=-0.2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out"), *extra])
        with mock.patch.object(groq, "transcribe_groq", return_value=data), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.process(args), 0)
        manifest = json.loads((tmp / "out" / "lecture_groq_manifest.json").read_text(encoding="utf-8"))
        return tmp / "out", manifest

    def test_groq_long_audio_is_split_like_local_route(self):
        out, manifest = self._run_process(60, [])
        self.assertTrue(manifest["split"])
        self.assertEqual(len(manifest["parts"]), 4)
        self.assertTrue((out / "lecture_groq_逐字稿知識庫_part1of4.md").is_file())
        self.assertTrue((out / "lecture_groq_長稿校稿說明.txt").is_file())
        part = (out / "lecture_groq_逐字稿知識庫_part2of4.md").read_text(encoding="utf-8")
        self.assertIn("長稿分檔：第 2 / 4 部分", part)

    def test_groq_short_audio_stays_single_file(self):
        out, manifest = self._run_process(10, [])
        self.assertFalse(manifest["split"])
        self.assertTrue((out / "lecture_groq_逐字稿知識庫.md").is_file())

    def test_groq_split_can_be_disabled(self):
        _, manifest = self._run_process(60, ["--split-min", "0"])
        self.assertFalse(manifest["split"])


    def test_unsupported_format_is_transcoded_and_temp_removed_on_failure(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.aiff"
        audio.write_bytes(b"fake")
        self.assertTrue(groq.needs_transcode(audio, 0.1))
        self.assertFalse(groq.needs_transcode(tmp / "memo.m4a", 0.1))
        self.assertTrue(groq.needs_transcode(tmp / "memo.m4a", groq.SIZE_LIMIT_MB + 1))
        made: list[Path] = []
        uploaded: list[Path] = []

        def fake_compress(src, dst):
            made.append(dst)
            dst.write_bytes(b"mp3")
            return dst

        def fake_post(path, *rest):
            uploaded.append(path)
            raise SystemExit("[ERR] Groq API 錯誤 401：bad key")

        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio", side_effect=fake_compress), \
                mock.patch.object(groq, "_post", side_effect=fake_post), \
                redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                groq.transcribe_groq(audio, "m", "zh", "")
        self.assertEqual(uploaded, made, "aiff 要先轉檔，上傳的是轉好的 mp3，不是原檔")
        self.assertFalse(made[0].exists(), "上傳失敗也要刪掉暫存 mp3")

    def test_native_format_is_uploaded_as_is(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "memo.m4a"
        audio.write_bytes(b"fake")
        with mock.patch.object(groq, "load_api_key", return_value="k"), \
                mock.patch.object(groq, "compress_audio") as compress, \
                mock.patch.object(groq, "_post", return_value={"text": "x"}) as post, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(groq.transcribe_groq(audio, "m", "zh", ""), {"text": "x"})
        compress.assert_not_called()
        self.assertEqual(post.call_args[0][0], audio)

    def test_blank_env_key_stops_before_upload(self):
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": "   \n"}):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))
        with mock.patch.dict(os.environ, {"GROQ_API_KEY": " k1 "}):
            self.assertEqual(groq.load_api_key(), "k1")

    def test_empty_key_file_stops_before_upload(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "secrets").mkdir(parents=True)
        (home / ".codex" / "secrets" / "groq_api_key").write_text("\n")
        env = {k: v for k, v in os.environ.items() if k != "GROQ_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(groq.Path, "home", return_value=home):
            with self.assertRaises(SystemExit) as ctx:
                groq.load_api_key()
        self.assertIn("[ERR]", str(ctx.exception.code))

    def test_zero_chunk_min_does_not_crash_scaffold(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))


def run_router(args: list[str], env_extra: dict | None = None) -> subprocess.CompletedProcess:
    home = tempfile.mkdtemp()
    try:
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = home
        env.update(env_extra or {})
        return subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), *args],
                              capture_output=True, text=True, env=env, timeout=60)
    finally:
        shutil.rmtree(home, ignore_errors=True)


class RouterTests(unittest.TestCase):
    def test_groq_command_receives_split_settings(self):
        result = run_router(["talk.m4a", "--allow-cloud", "--dry-run", "--split-min", "40", "--part-min", "12"])
        self.assertEqual(result.returncode, 0, result.stderr)
        groq_line = next(l for l in result.stdout.splitlines() if "audio_to_md_groq.py" in l)
        self.assertIn("--split-min 40", groq_line)
        self.assertIn("--part-min 12", groq_line)
        self.assertIn("--lowconf-threshold", groq_line)

    def test_local_only_never_routes_to_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--allow-cloud", "--dry-run"],
                            {"AUDIO_TO_MD_ALLOW_CLOUD": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("local-only=yes upload=no", result.stdout)
        self.assertNotIn("route=groq", result.stdout)
        self.assertNotIn("audio_to_md_groq.py", result.stdout)
        self.assertIn("skip=groq reason=local-only", result.stdout)
        self.assertIn("engine_planned=whisperx", result.stdout)

    def test_local_only_ignores_standing_approval_file(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        (home / ".codex" / "audio-to-md").mkdir(parents=True)
        (home / ".codex" / "audio-to-md" / "cloud-upload-approved").write_text("approved\n")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(home)
        base = [sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), "talk.m4a", "--dry-run"]
        with_approval = subprocess.run(base, capture_output=True, text=True, env=env, timeout=60)
        self.assertIn("route=groq", with_approval.stdout)
        local = subprocess.run(base + ["--local-only"], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotIn("route=groq", local.stdout)

    def test_local_only_conflicts_with_engine_groq(self):
        result = run_router(["talk.m4a", "--local-only", "--engine", "groq", "--dry-run"])
        self.assertEqual(result.returncode, 2)

    def test_engine_faster_whisper_is_local(self):
        result = run_router(["talk.m4a", "--engine", "faster-whisper", "--allow-cloud", "--dry-run"])
        self.assertNotIn("route=groq", result.stdout)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md.py" in l)
        self.assertIn("--split-min 35", local_line)

    def test_router_lines_come_before_child_output_when_piped(self):
        # 子程序（本機路線）會因為格式不支援而失敗，但 router 的第一行一定要是 local-only=yes upload=no。
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bad = tmp / "notes.txt"
        bad.write_text("x")
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(tmp)
        env["PATH"] = "/usr/bin:/bin"   # 不要找到真的 audio-to-md-python
        result = subprocess.run([sys.executable, str(SCRIPTS / "audio_to_md_auto.py"), str(bad), "--local-only",
                                 "-o", str(tmp / "out")], capture_output=True, text=True, env=env, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "local-only=yes upload=no", result.stdout)
        self.assertEqual(lines[1], "skip=groq reason=local-only", result.stdout)
        self.assertEqual(lines[2], "route=whisperx model=large-v3-turbo", result.stdout)
        self.assertIn("route=faster-whisper model=large-v3-turbo", result.stdout)
        self.assertNotIn("engine_used", result.stdout)

    def test_invalid_numbers_are_rejected(self):
        for flags in (["--chunk-min", "0"], ["--part-min", "0"], ["--split-min", "-1"], ["--beam-size", "0"]):
            result = run_router(["talk.m4a", "--local-only", "--dry-run", *flags])
            self.assertEqual(result.returncode, 2, flags)
        self.assertEqual(run_router(["talk.m4a", "--local-only", "--dry-run", "--split-min", "0"]).returncode, 0)

    def test_dry_run_warns_about_missing_input(self):
        result = run_router(["no-such-file.m4a", "--local-only", "--dry-run"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("warning=input-missing", result.stdout)

    def test_failure_reason_uses_last_err_line(self):
        stderr = "[INFO] x\n[ERR] Groq API 錯誤 429：{\"error\": {\"message\": \"rate   limit\"}}\n"
        self.assertEqual(router.groq_failure_reason(stderr, 1),
                         'groq-exit-1: Groq API 錯誤 429：{"error": {"message": "rate limit"}}')
        self.assertEqual(router.groq_failure_reason("", 3), "groq-exit-3")
        self.assertTrue(router.groq_failure_reason("Traceback\nKeyError: 'x'\n", 1).endswith("KeyError: 'x'"))


RAW = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

> [!danger] 鐵律

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）
> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）

<!-- 原始逐字 -->

**[00:00]** 今天我们来谈谈怎么准备一场报告然后要先想清楚听众是谁

**[00:05]** 🔸然后呢就是那个结构要先讲结论再讲理由

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）

**[06:01]** 第二段我们讲声音的部分要注意停顿和重音

**[06:20]** 最后提醒大家每天练习十分钟就会有进步

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：（當前 Agent 將填入）
"""

GOOD = """---
title: "demo"
segments: 4
---

# demo｜影音逐字稿知識庫

## ⏱ 00:00–06:00

> [!note] 段落摘要
> **摘要**：準備報告先想聽眾。
> **關鍵字**：報告、聽眾

**[00:00]** **講者A：** 今天我們來談談，怎麼準備一場報告？
然後要先想清楚：聽眾是誰。

**[00:05]** 🔸然後呢，就是那個結構，要先講結論，再講理由。

## ⏱ 06:00–12:00

> [!note] 段落摘要
> **摘要**：聲音要注意停頓。

**[06:01]** 第二段我們講聲音的部分，要注意停頓和重音。

**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。

---

## 📌 全篇重點（當前 Agent 填）

> **3-5 個重點**：先想聽眾、先講結論。
"""


class ProofreadCheckTests(unittest.TestCase):
    def test_simplified_vs_traditional_is_not_a_diff_with_opencc(self):
        converter = proof._load_converter()
        if converter is None:
            self.skipTest("這個直譯器沒有 OpenCC（用 python-tools-python 跑才測得到）")
        _, lines = proof.check(RAW, GOOD, converter=converter)
        self.assertFalse([l for l in lines if l.startswith("DIFF")], "\n".join(lines))

    def test_good_proofread_passes_final(self):
        ok, lines = proof.check(RAW, GOOD, final=True)
        self.assertTrue(ok, "\n".join(lines))
        self.assertIn("RESULT=PASS", lines[-1])
        self.assertTrue(any("原稿行數 2／校稿行數 2" in l for l in lines))

    def test_missing_timestamp_fails(self):
        bad = GOOD.replace("**[06:20]** 最後提醒大家，每天練習十分鐘，就會有進步。\n", "")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("少了時間戳：06:20" in l for l in lines))
        self.assertTrue(any("少於 YAML segments 4" in l for l in lines))

    def test_summarised_section_fails(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。", "談報告。")
        ok, lines = proof.check(RAW, bad)
        self.assertFalse(ok)
        self.assertTrue(any("掉超過 10%" in l for l in lines))

    def test_annotations_do_not_mask_deletion(self):
        bad = GOOD.replace("今天我們來談談，怎麼準備一場報告？\n然後要先想清楚：聽眾是誰。",
                           "今天談報告。（查證：原聽寫「一二三四五六七八九十一二三四五六七八九十」→「X」）")
        ok, _ = proof.check(RAW, bad)
        self.assertFalse(ok)

    def test_placeholders_block_final_only(self):
        unfinished = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：（當前 Agent 將填入這段的 2-3 句重點）")
        self.assertTrue(proof.check(RAW, unfinished)[0])
        ok, lines = proof.check(RAW, unfinished, final=True)
        self.assertFalse(ok)
        self.assertTrue(any("沒換掉" in l for l in lines))

    def test_deleted_filler_is_listed_and_strict_fails(self):
        raw = RAW.replace("🔸然后呢就是那个结构要先讲结论再讲理由", "🔸然後呢就是那個結構要先講結論再講理由")
        trimmed = GOOD.replace("🔸然後呢，就是那個結構", "🔸結構")
        ok, lines = proof.check(raw, trimmed)
        self.assertTrue(any(l.startswith("DIFF") and "刪" in l for l in lines), "\n".join(lines))
        strict_ok, _ = proof.check(raw, trimmed, strict=True)
        self.assertFalse(strict_ok)

    def test_final_requires_todo_and_quote_fields(self):
        raw = RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                          "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        left = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                            "> **3-5 個重點**：先想聽眾、先講結論。\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")
        ok, lines = proof.check(raw, left, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        self.assertTrue(proof.check(raw, left)[0], "沒加 --final 時不擋")
        hidden = left.replace("**待辦或行動項**：（若有）", "**待辦或行動項**：無").replace("（1-3 句）", "<!-- 還沒挑 -->")
        ok, lines = proof.check(raw, hidden, final=True)
        self.assertFalse(ok, "只寫在註解裡的等於沒填")
        filled = left.replace("**待辦或行動項**：（若有）", "**待辦或行動項**：無").replace(
            "**可摘金句**：（1-3 句）", "**可摘金句**：先講結論再講理由。")
        self.assertTrue(proof.check(raw, filled, final=True)[0])

    def _raw_with_todo(self):
        return RAW.replace("> **3-5 個重點**：（當前 Agent 將填入）\n",
                           "> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n> **可摘金句**：（1-3 句）\n")

    def test_final_accepts_bulleted_values_on_following_lines(self):
        bulleted = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                                "> **3-5 個重點**：\n> - 先想聽眾\n> - 先講結論\n"
                                "> **待辦或行動項**：\n> - 每天練十分鐘\n> **可摘金句**：先講結論再講理由。\n")
        ok, lines = proof.check(self._raw_with_todo(), bulleted, final=True)
        self.assertTrue(ok, "\n".join(lines))

    def test_final_empty_field_followed_by_next_field_is_unfilled(self):
        empty = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                             "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：\n> **可摘金句**：\n\n> 不相干的引言\n")
        ok, lines = proof.check(self._raw_with_todo(), empty, final=True)
        self.assertFalse(ok, "\n".join(lines))

    def test_final_catches_halfwidth_and_unspaced_placeholders(self):
        sloppy = GOOD.replace("> **3-5 個重點**：先想聽眾、先講結論。\n",
                              "> **3-5 個重點**：先想聽眾。\n> **待辦或行動項**：(若有)\n> **可摘金句**：（1-3句）\n")
        ok, lines = proof.check(self._raw_with_todo(), sloppy, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("待辦或行動項" in l and "可摘金句" in l for l in lines if l.startswith("FAIL")))
        halfwidth = GOOD.replace("**摘要**：準備報告先想聽眾。", "**摘要**：(當前Agent將填入這段的2-3句重點)")
        self.assertFalse(proof.check(RAW, halfwidth, final=True)[0])

    def test_final_fails_when_summary_fields_are_deleted(self):
        no_summary = GOOD.replace("> **摘要**：聲音要注意停頓。\n", "")
        ok, lines = proof.check(RAW, no_summary, final=True)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("「摘要」要填 2 個，只填了 1 個" in l for l in lines))
        no_points = GOOD.split("## 📌 全篇重點")[0]
        self.assertFalse(proof.check(RAW, no_points, final=True)[0])

    def _whisperx_raw(self):
        words = ["對", "好啊", "嗯嗯", "我覺得可以", "沒問題", "對對對", "那就這樣", "好", "是喔", "可以啊"] * 2
        lines = [{"start": i * 2.0, "end": i * 2.0 + 1.5, "avg_logprob": -0.2,
                  "text": f"**說話者 {'AB'[i % 2]}**：{word}"} for i, word in enumerate(words)]
        return split.render_scaffold("whisperx", "talk", "talk.m4a", "large-v3-turbo", "zh", 40.0, lines, 6)

    def test_whisperx_speaker_labels_are_not_counted_as_words(self):
        # WhisperX 骨架每行開頭有「**說話者 A**：」。照文件換成真名不是刪字（--strict 也要過）；
        # 代號的字也不能把內容被刪掉的比例稀釋掉（以前刪掉近一成內容還是 PASS）。
        raw = self._whisperx_raw()
        renamed = raw.replace("說話者 A", "阿明").replace("說話者 B", "小華")
        ok, lines = proof.check(raw, renamed, strict=True)
        self.assertTrue(ok, "\n".join(lines))
        deleted = raw.replace("**：我覺得可以\n", "**：\n", 1)
        ok, lines = proof.check(raw, deleted)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any(l.startswith("DIFF") and "我覺得可以" in l for l in lines))

    def test_speaker_label_does_not_swallow_a_line_ending_with_colon(self):
        raw = self._whisperx_raw().replace("**：嗯嗯\n", "**：他接著說：\n", 1)
        trimmed = raw.replace("他接著說：", "：", 1)
        ok, lines = proof.check(raw, trimmed)
        self.assertTrue(any(l.startswith("DIFF") and "他接著說" in l for l in lines), "\n".join(lines))

    def test_cli_refuses_same_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "a.md")
            path.write_text(RAW, encoding="utf-8")
            self.assertEqual(proof.main([str(path), str(path)]), 2)


class LocalScaffoldTests(unittest.TestCase):
    def test_local_scaffold_survives_zero_chunk_min(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        self.assertIn("**[00:00]** 一句", local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 0))

    def test_local_manifest_names_engine(self):
        source = (SCRIPTS / "audio_to_md.py").read_text(encoding="utf-8")
        self.assertIn('"engine": "faster-whisper"', source)
        self.assertNotIn("弱機可改 small", source)



class ScaffoldParityTests(unittest.TestCase):
    """每條路線的骨架都要帶同一套校稿規則；以前 Groq 版少了好幾條。"""

    KEY_RULES = ("一次回覆只交一段", "（查證：原「", "⚠️ 專名待查證", "沒有上網查的工具",
                 "check_proofread.py", "_校稿.md", "看這個詞在句子裡扮演什麼角色")

    def test_both_engines_share_every_rule(self):
        for engine in ("local", "groq", "whisperx", "macwhisper"):
            header = split.proofread_header(engine)
            for rule in self.KEY_RULES:
                self.assertIn(rule, header, f"{engine} 少了：{rule}")
        self.assertIn("Groq", split.proofread_header("groq"))
        self.assertNotIn("上傳到 Groq", split.proofread_header("local"))
        with self.assertRaises(ValueError):
            split.proofread_header("other")

    def test_groq_scaffold_uses_shared_header(self):
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("groq"), md)

    def test_local_scaffold_uses_shared_header(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        segs = [{"start": 0.0, "end": 2.0, "text": "一句", "avg_logprob": -0.1}]
        md = local.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn(split.proofread_header("local"), md)

    def test_groq_run_ends_with_next_step_and_done_line(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        audio = tmp / "talk.m4a"
        audio.write_bytes(b"fake")
        data = {"duration": 120.0, "language": "zh", "segments": make_segments(2)}
        args = groq.build_parser().parse_args([str(audio), "-o", str(tmp / "out")])
        buf = io.StringIO()
        with mock.patch.object(groq, "transcribe_groq", return_value=data), redirect_stdout(buf):
            self.assertEqual(groq.process(args), 0)
        out = buf.getvalue()
        self.assertIn("Phase 2", out)
        self.assertIn("[DONE] Phase 1 done.", out.strip().splitlines()[-1])

    def test_router_accepts_older_flags(self):
        result = run_router(["talk.m4a", "--local-only", "--dry-run", "--auto", "--model", "large-v3"])
        self.assertEqual(result.returncode, 0, result.stderr)
        local_line = next(l for l in result.stdout.splitlines() if "audio_to_md_whisperx.py" in l)
        self.assertIn("--model large-v3", local_line)


class LauncherTests(unittest.TestCase):
    def _home_with_fake_python(self, tmp: Path) -> Path:
        venv_bin = tmp / "home" / ".codex" / "audio-to-md" / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        fake = venv_bin / "python3"
        fake.write_text('#!/bin/bash\nprintf "%s\\n" "$@" > "$HOME/argv.log"\nexit 0\n')
        fake.chmod(0o755)
        return tmp / "home"

    def _run(self, command: Path, home: Path, media: Path, *args: str) -> subprocess.CompletedProcess:
        env = {**os.environ, "HOME": str(home), "AUDIO_TO_MD_NO_OPEN": "1"}
        return subprocess.run(["/bin/bash", str(command), *args], input=f"{media}\n\n", capture_output=True,
                              text=True, env=env, timeout=30)

    def test_uses_router_next_to_the_command(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        skill_scripts = tmp / "skill" / "scripts"
        skill_scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", skill_scripts / "transcribe.command")
        (skill_scripts / "audio_to_md_auto.py").write_text("# router\n")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(skill_scripts / "transcribe.command", home, media, "--local-only")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        argv = (home / "argv.log").read_text().splitlines()
        self.assertEqual(os.path.realpath(argv[0]), os.path.realpath(skill_scripts / "audio_to_md_auto.py"))
        self.assertIn(str(media), argv)
        self.assertEqual(argv[-1], "--local-only")

    def test_falls_back_to_installed_launcher(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        launcher = home / ".codex" / "audio-to-md" / "audio-to-md"
        launcher.write_text('#!/bin/bash\nprintf "%s\\n" launcher "$@" > "$HOME/argv.log"\n')
        launcher.chmod(0o755)
        project = tmp / "project" / "200_Reference" / "scripts"
        project.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", project / "transcribe.command")
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        result = self._run(project / "transcribe.command", home, media)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((home / "argv.log").read_text().splitlines()[0], "launcher")

    def test_reports_missing_engine(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "home").mkdir()
        lone = tmp / "lone"
        lone.mkdir()
        shutil.copy(SCRIPTS / "transcribe.command", lone / "transcribe.command")
        result = self._run(lone / "transcribe.command", tmp / "home", tmp / "none.m4a")
        self.assertEqual(result.returncode, 1)
        self.assertIn("找不到本機引擎", result.stdout)

    def test_shell_scripts_parse_and_command_is_executable(self):
        for name in ("install.sh", "transcribe.command"):
            subprocess.run(["/bin/bash", "-n", str(SCRIPTS / name)], check=True)
        self.assertTrue(os.access(SCRIPTS / "transcribe.command", os.X_OK))
        install = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("audio_to_md_split.py", install)
        self.assertIn("audio_to_md_split.py", (SCRIPTS / "install.bat").read_text(encoding="utf-8"))


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_every_documented_router_flag_is_accepted(self):
        parser = router.build_parser()
        known = {opt for action in parser._actions for opt in action.option_strings}
        rows = [line for line in self.skill.splitlines() if line.startswith("| `--")]
        self.assertGreater(len(rows), 4)
        for row in rows:
            flag = re.match(r"\| `(--[a-z-]+)", row).group(1)
            self.assertIn(flag, known, f"SKILL.md 旗標表寫了 router 不接受的 {flag}")

    def test_local_only_route_is_documented(self):
        self.assertIn("--local-only", self.skill)
        self.assertIn("--engine faster-whisper", self.skill)
        self.assertIn("check_proofread.py", self.skill)

    def test_usage_guide_does_not_allow_merging_timestamp_lines(self):
        guide = (SKILL / "references" / "usage-guide.md").read_text(encoding="utf-8")
        self.assertNotIn("整併成通順段落", guide)
        self.assertIn("不合併", guide)

    def test_no_dangling_doc_vlm_pointer(self):
        self.assertNotIn("doc-vlm-to-md", self.skill)


class InstallerPipTests(unittest.TestCase):
    """A moved venv keeps a working python3 but bin/pip's shebang points at the old place (exit 126)."""

    def test_installer_runs_pip_through_python(self):
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertNotRegex(text, r'venv/bin/pip"\s')
        self.assertIn('venv/bin/python3" -m pip install --upgrade -r', text)

    def test_installer_runs_with_moved_venv(self):
        """Run the pip step of install.sh against a venv whose bin/pip has a dead shebang."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        venv_bin = tmp / "venv" / "bin"
        venv_bin.mkdir(parents=True)
        (venv_bin / "pip").write_text("#!/nonexistent/python3\n", encoding="utf-8")
        (venv_bin / "pip").chmod(0o755)
        log = tmp / "calls.txt"
        fake = venv_bin / "python3"
        fake.write_text(f'#!/bin/bash\necho "$@" >> "{log}"\n', encoding="utf-8")
        fake.chmod(0o755)
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        start = text.index('"$INSTALL_DIR/venv/bin/python3" -m pip install --upgrade pip')
        end = text.index("fi", text.index("if ! ", start)) + 2
        snippet = "set -e\n" + text[start:end] + "\necho DONE\n"
        out = subprocess.run(["bash", "-c", snippet], capture_output=True, text=True,
                             env={**os.environ, "INSTALL_DIR": str(tmp), "SKILL_SRC": str(SKILL)})
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("DONE", out.stdout)
        self.assertIn("-m pip install --upgrade -r", log.read_text(encoding="utf-8"))



class ScaffoldContractTests(unittest.TestCase):
    """骨架格式是 Phase 2 與 check_proofread.py 的介面：欄位、標題與佔位字一個都不能走樣。"""

    SEGS = [{"start": 0.4, "end": 2.0, "text": " 開場白 ", "avg_logprob": -1.2},
            {"start": 400.0, "end": 402.0, "text": "第二段", "avg_logprob": None}]

    def _local(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        return local

    def test_frontmatter_keys_and_model_prefix(self):
        for module, prefix in ((self._local(), "faster-whisper"), (groq, "groq")):
            md = module.build_scaffold("my_talk", "my talk.m4a", "M1", "zh", 402.0, self.SEGS, 6)
            head = md.split("\n---\n\n", 1)[0].splitlines()
            keys = [line.split(":", 1)[0] for line in head[1:]]
            self.assertEqual(keys, ["title", "source", "type", "model", "language", "duration",
                                    "segments", "generated_at", "lang_out"])
            self.assertIn('title: "my talk"', head)
            self.assertIn(f"model: {prefix} / M1", head)
            self.assertIn('duration: "06:42"', head)
            self.assertIn("segments: 2", head)
            self.assertIn("# my talk｜影音逐字稿知識庫", md)

    def test_sections_placeholders_and_closing_fields(self):
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 402.0, self.SEGS, 6)
        self.assertEqual(md.count("\n## ⏱ "), 2)
        self.assertIn("## ⏱ 00:00–06:00", md)
        self.assertIn("## ⏱ 06:00–06:42", md)
        self.assertEqual(md.count("> **摘要**：（當前 Agent 將填入這段的 2-3 句重點）"), 2)
        self.assertEqual(md.count("> **關鍵字**：（當前 Agent 將填入 4-8 個檢索關鍵字）"), 2)
        self.assertTrue(md.endswith("> **3-5 個重點**：（當前 Agent 將填入）\n> **待辦或行動項**：（若有）\n"
                                    "> **可摘金句**：（1-3 句）\n"))
        self.assertIn("**[00:00]** 🔸 開場白 \n", md, "Groq 路線不去頭尾空白")
        self.assertIn("**[06:40]** 第二段\n", md, "沒有分數的片段不加 🔸")

    def test_local_route_trims_text_and_uses_its_own_comment(self):
        md = self._local().build_scaffold("d", "d.m4a", "m", "zh", 402.0, self.SEGS, 6)
        self.assertIn("**[00:00]** 🔸開場白\n", md)
        self.assertIn("每個 **[時間戳]** 行獨立保留 -->", md)
        self.assertIn("禁止刪句或跨時間戳搬移文字 -->", groq.build_scaffold("d", "d.m4a", "m", "zh", 402.0,
                                                                     self.SEGS, 6))

    def test_hour_long_recordings_use_hh_mm_ss(self):
        segs = [{"start": 3725.0, "end": 3730.0, "text": "後段", "avg_logprob": -0.1}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 3730.0, segs, 6)
        self.assertIn("**[01:02:05]** 後段", md)
        self.assertIn("## ⏱ 01:00:00–01:02:10", md)

    def test_part_banner(self):
        info = {"idx": 2, "total": 3, "start": "18:00", "end": "35:59", "guide": "x_長稿校稿說明.txt"}
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 3000.0, self.SEGS, 6, part_info=info)
        self.assertIn("長稿分檔：第 2 / 3 部分（18:00–35:59）", md)
        self.assertIn("做法見 `x_長稿校稿說明.txt`", md)

    def test_low_confidence_threshold_is_strict(self):
        segs = [{"start": 0.0, "end": 1.0, "text": "剛好門檻", "avg_logprob": -0.8},
                {"start": 1.0, "end": 2.0, "text": "低一點", "avg_logprob": -0.81}]
        md = groq.build_scaffold("d", "d.m4a", "m", "zh", 2.0, segs, 6)
        self.assertIn("**[00:00]** 剛好門檻\n", md)
        self.assertIn("**[00:01]** 🔸低一點\n", md)


class SharedHelperTests(unittest.TestCase):
    def test_fmt_ts(self):
        self.assertEqual(split.fmt_ts(3725.9, False), "02:05")
        self.assertEqual(split.fmt_ts(3725.9, True), "01:02:05")
        self.assertEqual(split.fmt_ts(59.99, False), "00:59")

    def test_safe_stem(self):
        self.assertEqual(split.safe_stem("/a/My Talk (final).m4a"), "My_Talk_final")
        self.assertEqual(split.safe_stem("/a/會議 2026-11-30.mp4"), "會議_2026-11-30")
        self.assertEqual(split.safe_stem("/a/###.m4a"), "audio")

    def test_part_length_rounds_to_section_multiples(self):
        segs = make_segments(60)
        self.assertEqual(split.plan_parts(segs, 3600, 7, 35, 20)[1], 21)
        self.assertEqual(split.plan_parts(segs, 3600, 6, 35, 0)[1], 6)
        self.assertEqual(split.plan_parts(segs, 3600, 0, 35, 18)[1], 18)

    def test_guide_lists_parts_in_order_with_steps(self):
        guide = split.build_guide(2995.0, [("a_part1of2.md", 10, "00:00", "17:59"),
                                           ("a_part2of2.md", 8, "18:00", "49:55")])
        self.assertIn("約 50 分鐘", guide)
        self.assertLess(guide.index("a_part1of2.md　（00:00–17:59）"), guide.index("a_part2of2.md　（18:00–49:55）"))
        self.assertIn("RESULT=PASS", guide)
        self.assertIn("--final", guide)
        self.assertTrue(guide.endswith("\n"))

    def test_announce_done_ends_with_done_line(self):
        buf = io.StringIO()
        outcome = {"split": False, "part_minutes": 18, "written": [("x.md", 3, "00:00", "01:00")], "guide": None}
        with redirect_stdout(buf):
            split.announce_done("headline", "01:00", "zh", 3, 0, outcome, "/tmp/out", extras=("extra line",))
        lines = buf.getvalue().splitlines()
        self.assertEqual(lines[-1], "[DONE] Phase 1 done. output dir: /tmp/out")
        self.assertIn("extra line", lines)
        self.assertTrue(any("/tmp/out/x.md" in line for line in lines))


class LocalProcessTests(unittest.TestCase):
    def test_process_with_fake_engine_writes_scaffold_and_manifest(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "Talk One.mp4"
        media.write_bytes(b"x")
        info = SimpleNamespace(language="zh", duration=40 * 60.0)
        buf = io.StringIO()
        with mock.patch.object(local, "HAS_FW", True), \
                mock.patch.object(local, "transcribe", return_value=(make_segments(40), info)), \
                redirect_stdout(buf):
            self.assertEqual(local.process(str(media), str(tmp / "out"), "large-v3-turbo", "auto",
                                           "cpu", "int8", 5, 6), 0)
        manifest = json.loads((tmp / "out" / "Talk_One_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(list(manifest), ["source", "kind", "engine", "model", "language", "duration_sec",
                                          "segments", "lowconf_segments", "doubtful_segments", "split", "parts",
                                          "generated_at"])
        self.assertEqual((manifest["kind"], manifest["engine"], manifest["split"]), ("影片", "faster-whisper", True))
        self.assertTrue((tmp / "out" / "Talk_One_長稿校稿說明.txt").is_file())
        self.assertTrue(buf.getvalue().strip().splitlines()[-1].startswith("[DONE] Phase 1 done. output dir:"))

    def test_process_rejects_unsupported_input(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp, "a.txt")
            note.write_text("x")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(local.process(str(note), tmp, "m", "auto", "cpu", "int8", 5, 6), 1)
                self.assertEqual(local.process(str(Path(tmp, "none.m4a")), tmp, "m", "auto", "cpu", "int8", 5, 6), 1)


class LauncherPathTests(LauncherTests):
    """拖檔路徑可能帶引號或反斜線跳脫，啟動器要還原成真正的檔名。"""

    def _argv_for(self, typed: str, media: Path, home: Path, command: Path) -> list[str]:
        env = {**os.environ, "HOME": str(home), "AUDIO_TO_MD_NO_OPEN": "1"}
        result = subprocess.run(["/bin/bash", str(command)], input=f"{typed}\n\n", capture_output=True,
                                text=True, env=env, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return (home / "argv.log").read_text().splitlines()

    def test_quoted_and_escaped_paths(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        scripts = tmp / "skill" / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", scripts / "transcribe.command")
        (scripts / "audio_to_md_auto.py").write_text("# router\n")
        media = tmp / "my talk (1).m4a"
        media.write_bytes(b"x")
        escaped = str(media).replace(" ", "\\ ").replace("(", "\\(").replace(")", "\\)")
        for typed in (f'"{media}"', f"'{media}'", escaped, f" {media} "):
            argv = self._argv_for(typed, media, home, scripts / "transcribe.command")
            self.assertEqual(argv[1], str(media), typed)
            self.assertEqual(argv[2:4], ["-o", str(tmp)], typed)

    def test_missing_file_is_reported(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = self._home_with_fake_python(tmp)
        scripts = tmp / "skill" / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy(SCRIPTS / "transcribe.command", scripts / "transcribe.command")
        (scripts / "audio_to_md_auto.py").write_text("# router\n")
        result = self._run(scripts / "transcribe.command", home, tmp / "nope.m4a")
        self.assertEqual(result.returncode, 1)
        self.assertFalse((home / "argv.log").exists())


class WindowsScriptTests(unittest.TestCase):
    def test_batch_files_stay_pure_ascii(self):
        for name in ("install.bat", "transcribe.bat"):
            data = (SCRIPTS / name).read_bytes()
            self.assertTrue(all(byte < 128 for byte in data), f"{name} 含有非 ASCII 位元組")

    def test_drop_launcher_keeps_its_contract(self):
        text = (SCRIPTS / "transcribe.bat").read_text(encoding="ascii")
        for needle in ("last_run.log", "audio_to_md_auto.py", "%~dp1", ":~0,-1%", "shift", "EnableDelayedExpansion"):
            self.assertIn(needle, text)

    def test_installer_copies_every_runtime_script(self):
        text = (SCRIPTS / "install.bat").read_text(encoding="ascii")
        for name in ("audio_to_md.py", "audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md_auto.py",
                     "audio_to_md_macwhisper.py", "audio_to_md_split.py", "check_proofread.py", "requirements.txt",
                     "transcribe.bat"):
            self.assertIn(name, text)

    def test_batch_files_keep_crlf_line_endings(self):
        # cmd.exe 讀只有 LF 的 .bat 時，標籤與 goto 會錯位；在 Mac 上改檔很容易不小心存成 LF
        for path in SCRIPTS.glob("*.bat"):
            data = path.read_bytes()
            self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), f"{path.name} 有只用 LF 的行")

    def test_mac_installer_reports_the_other_local_engines(self):
        text = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("whisperx-python", text)
        self.assertIn("install_whisperx.sh", text)
        # 第二輪審查第 10 條：MacWhisper 改問 audio_to_md_macwhisper.availability()，不再自己猜路徑
        self.assertIn("mw.availability()", text)
        self.assertNotIn("MacWhisper.app/Contents/MacOS/mw", text)



class PickerWindowTests(unittest.TestCase):
    """audio_md_gui.py plans router commands; the window itself is not opened here."""

    def setUp(self):
        import audio_md_gui
        self.gui = audio_md_gui

    def test_plan_keeps_local_only_and_cloud_choices_apart(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        talk, notes = tmp / "talk.m4a", tmp / "notes.txt"
        talk.write_bytes(b"x")
        notes.write_text("x", encoding="utf-8")
        local, skipped = self.gui.plan_jobs([talk, notes], self.gui.Options(local_only=True, allow_cloud_once=True), "PY")
        self.assertIn("--local-only", local[0].argv)
        self.assertNotIn("--allow-cloud", local[0].argv)  # local-only always wins
        self.assertEqual(len(skipped), 1)
        cloud, _ = self.gui.plan_jobs([talk], self.gui.Options(allow_cloud_once=True, language="zh",
                                                               out_dir=str(tmp / "out")), "PY")
        self.assertIn("--allow-cloud", cloud[0].argv)
        self.assertEqual(cloud[0].argv[cloud[0].argv.index("--language") + 1], "zh")
        self.assertEqual(cloud[0].result_dir, tmp / "out")
        plain, _ = self.gui.plan_jobs([talk], self.gui.Options(), "PY")
        self.assertFalse({"--local-only", "--allow-cloud", "--language", "--speakers"} & set(plain[0].argv))
        self.assertEqual(plain[0].result_dir, tmp)

    def test_plan_for_two_or_more_speakers_never_asks_for_groq(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        talk = tmp / "talk.m4a"
        talk.write_bytes(b"x")
        jobs, _ = self.gui.plan_jobs([talk], self.gui.Options(allow_cloud_once=True, speakers=True), "PY")
        argv = jobs[0].argv
        self.assertEqual(argv[argv.index("--speakers") + 1], "on")
        self.assertNotIn("--allow-cloud", argv)
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.gui.main(["--plan", "--speakers", str(talk)]), 0)
        self.assertIn("--speakers on", out.getvalue())

    def test_folder_adds_only_top_level_media(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "b.mp4").write_bytes(b"x")
        (tmp / "a.wav").write_bytes(b"x")
        (tmp / ".hidden.mp3").write_bytes(b"x")
        (tmp / "readme.md").write_text("x", encoding="utf-8")
        (tmp / "sub").mkdir()
        (tmp / "sub" / "c.mp3").write_bytes(b"x")
        self.assertEqual([p.name for p in self.gui.media_in(tmp)], ["a.wav", "b.mp4"])

    def test_consent_follows_the_same_files_as_the_router(self):
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        env = {k: v for k, v in os.environ.items() if k != "AUDIO_TO_MD_ALLOW_CLOUD"}
        env["HOME"] = str(home)
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertFalse(self.gui.cloud_consent())
            consent = home / ".codex" / "audio-to-md" / "cloud-upload-approved"
            consent.parent.mkdir(parents=True)
            consent.write_text("approved", encoding="utf-8")
            self.assertTrue(self.gui.cloud_consent())

    def test_run_jobs_streams_router_output(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        talk = tmp / "talk.m4a"
        talk.write_bytes(b"x")
        jobs, _ = self.gui.plan_jobs([talk], self.gui.Options(local_only=True), sys.executable)
        jobs[0].argv.append("--dry-run")  # never transcribe or upload in a unit test
        seen = []
        outcome = self.gui.run_jobs(jobs, seen.append)
        self.assertEqual(outcome[0][1], 0)
        self.assertTrue(any("local-only=yes upload=no" in line for line in seen))

    def test_launchers(self):
        bat = (SCRIPTS / "audio_md_gui.bat").read_bytes()
        self.assertTrue(all(byte < 128 for byte in bat), "the .bat must stay pure ASCII")
        command = SCRIPTS / "audio_md_gui.command"
        self.assertTrue(os.access(command, os.X_OK))
        self.assertEqual(subprocess.run(["bash", "-n", str(command)]).returncode, 0)

    def test_drag_and_drop_is_an_optional_install_step(self):
        requirement = (SCRIPTS / "requirements-dnd.txt").read_text(encoding="utf-8")
        self.assertIn("tkinterdnd2", requirement)
        self.assertNotRegex(requirement, r"tkinterdnd2\s*[=<>~]")
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("requirements-dnd.txt", shell)
        self.assertIn("gui-venv", shell)
        batch = (SCRIPTS / "install.bat").read_bytes()
        self.assertIn(b"requirements-dnd.txt", batch)
        self.assertTrue(all(byte < 128 for byte in batch))
        launcher = (SCRIPTS / "audio_md_gui.command").read_text(encoding="utf-8")
        self.assertLess(launcher.index("gui-venv"), launcher.index("/venv/bin/python3"))
        self.assertIn("import tkinter, tkinterdnd2", launcher)


class WhisperXRouteTests(unittest.TestCase):
    """2026-12-15 起：Groq → WhisperX → faster-whisper → MacWhisper；多人講者（--speakers on）直接 WhisperX。"""

    def route(self, flags, results=None, approved=True):
        results = results or {}
        calls = []

        def fake(command, dry_run, capture_stderr=False):
            name = Path(command[1]).name
            calls.append(command)
            code = results.get(name, 0)
            code = code.pop(0) if isinstance(code, list) else code
            return code, ("[ERR] Groq API 錯誤 429" if name == "audio_to_md_groq.py" and code else "")

        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "talk.m4a").write_bytes(b"fake")
        buf = io.StringIO()
        with mock.patch.object(router, "run_command", side_effect=fake), \
             mock.patch.object(router, "cloud_is_approved", return_value=approved), redirect_stdout(buf):
            code = router.main([str(tmp / "talk.m4a"), *flags])
        return code, buf.getvalue(), [Path(c[1]).name for c in calls], calls

    def test_groq_failure_goes_to_whisperx(self):
        code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1})
        self.assertEqual(code, 0)
        self.assertIn("fallback=whisperx reason=groq-exit-1: Groq API 錯誤 429", out)
        self.assertIn("engine_used=whisperx", out)
        self.assertEqual(scripts, ["audio_to_md_groq.py", "audio_to_md_whisperx.py"])

    def test_whisperx_failure_goes_to_faster_whisper(self):
        code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1, "audio_to_md_whisperx.py": 3})
        self.assertEqual(code, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertEqual(scripts, ["audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md.py"])

    def test_speakers_on_skips_groq_and_has_no_fallback(self):
        code, out, scripts, calls = self.route(["--speakers", "on"])
        self.assertEqual(code, 0)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertIn("--speakers on", " ".join(calls[0]))
        code, _, scripts, _ = self.route(["--speakers", "on"], {"audio_to_md_whisperx.py": 6})
        self.assertEqual(code, 6)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])

    def test_speakers_auto_single_speaker_continues_normal_route(self):
        code, out, scripts, calls = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": [10, 0]})
        self.assertEqual(code, 0)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py", "audio_to_md_groq.py"])
        self.assertIn("engine_used=groq", out)
        code, out, scripts, _ = self.route(["--speakers", "auto"])
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertIn("engine_used=whisperx", out)

    def test_speakers_auto_multi_then_failure_stops_without_groq(self):
        # 探測已經聽到兩位以上，之後 WhisperX 失敗：照 --speakers on 停下，不能改走 Groq 或沒有說話者的引擎
        err = io.StringIO()
        with redirect_stderr(err):
            code, out, scripts, _ = self.route(["--speakers", "auto"],
                                               {"audio_to_md_whisperx.py": wx.EXIT_AFTER_MULTI + 4})
        self.assertEqual(code, 4)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertNotIn("route=groq", out)
        self.assertNotIn("speakers_probe=skipped", out)
        self.assertIn("reason=whisperx-transcribe-failed", err.getvalue())

    def test_speakers_auto_without_token_stops_without_groq(self):
        # 2026-12-19 使用者決定：探測沒跑起來（沒有 token）也停下，不再照一般順序上傳 Groq
        with redirect_stderr(io.StringIO()) as err:
            code, out, scripts, _ = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": [6, 0]})
        self.assertEqual(code, 6)
        self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
        self.assertNotIn("route=groq", out)
        self.assertIn("engine_failed=whisperx reason=whisperx-hf-token-missing", out)
        self.assertIn("could not count the speakers", err.getvalue())

    def test_missing_whisperx_script_counts_as_runtime_missing(self):
        with mock.patch.object(router, "WHISPERX_SCRIPT", Path("/no/such/audio_to_md_whisperx.py")):
            code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1})
        self.assertEqual(code, 0)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertNotIn("audio_to_md_whisperx.py", scripts)

    def test_installers_copy_the_whisperx_script(self):
        for name in ("install.sh", "install.bat"):
            text = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIn("audio_to_md_whisperx.py", text, name)
            self.assertIn("audio_to_md_macwhisper.py", text, name)

    def test_faster_whisper_failure_goes_to_macwhisper(self):
        # 全域順序的最後一個是 MacWhisper（2026-12-15）
        code, out, scripts, _ = self.route([], {"audio_to_md_groq.py": 1, "audio_to_md_whisperx.py": 3,
                                                "audio_to_md.py": 1})
        self.assertEqual(code, 0)
        self.assertIn("fallback=macwhisper reason=faster-whisper-exit-1", out)
        self.assertIn("engine_used=macwhisper", out)
        self.assertEqual(scripts, ["audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md.py",
                                   "audio_to_md_macwhisper.py"])

    def test_every_engine_failing_names_the_last_one(self):
        code, out, _, _ = self.route(["--local-only"], {"audio_to_md_whisperx.py": 3, "audio_to_md.py": 1,
                                                        "audio_to_md_macwhisper.py": 3})
        self.assertEqual(code, 3)
        self.assertNotIn("engine_used", out)
        self.assertIn("fallback=faster-whisper reason=whisperx-runtime-missing", out)
        self.assertIn("fallback=macwhisper reason=faster-whisper-exit-1", out)
        self.assertEqual(out.strip().splitlines()[-1],
                         "engine_failed=macwhisper reason=macwhisper-unavailable")

    def test_single_engine_failures_are_named(self):
        cases = ((["--engine", "faster-whisper"], {"audio_to_md.py": 1}, "engine_failed=faster-whisper reason=faster-whisper-exit-1"),
                 (["--engine", "whisperx"], {"audio_to_md_whisperx.py": 4}, "engine_failed=whisperx reason=whisperx-transcribe-failed"),
                 (["--engine", "macwhisper"], {"audio_to_md_macwhisper.py": 4}, "engine_failed=macwhisper reason=macwhisper-transcribe-failed"),
                 (["--engine", "groq"], {"audio_to_md_groq.py": 1}, "engine_failed=groq reason=groq-exit-1: Groq API 錯誤 429"))
        for flags, results, line in cases:
            with redirect_stderr(io.StringIO()):
                code, out, scripts, _ = self.route(flags, results)
            self.assertNotEqual(code, 0, flags)
            self.assertIn(line, out, flags)
            self.assertEqual(len(scripts), 1, flags)

    def test_speakers_on_says_groq_is_skipped(self):
        _, out, _, _ = self.route(["--speakers", "on"])
        self.assertLess(out.index("skip=groq reason=speakers-on"), out.index("route=whisperx"))
        with redirect_stderr(io.StringIO()):
            _, out, _, _ = self.route(["--speakers", "on"], {"audio_to_md_whisperx.py": 6})
        self.assertIn("engine_failed=whisperx reason=whisperx-hf-token-missing", out)

    def test_speakers_need_whisperx(self):
        code, _, scripts, _ = self.route(["--speakers", "on", "--engine", "faster-whisper"])
        self.assertEqual(code, 2)
        self.assertEqual(scripts, [])


class MacWhisperRouteTests(unittest.TestCase):
    """最後一個本機備援：MacWhisper 的字幕檔整理成同格式的骨架。"""

    SRT = ("1\n00:00:00,000 --> 00:00:02,500\n今天我們來測試\n語音轉文字。\n\n"
           "2\n00:00:02,800 --> 00:00:05,100\nThis is a short\ntest recording.\n\n"
           "3\n00:00:05,100 --> 00:00:05,600\n\n")

    def test_srt_blocks_become_lines(self):
        import audio_to_md_macwhisper as mw
        rows = mw.segments_from_srt(self.SRT)
        self.assertEqual([r["text"] for r in rows], ["今天我們來測試語音轉文字。", "This is a short test recording."])
        self.assertEqual((rows[1]["start"], rows[1]["end"]), (2.8, 5.1))
        self.assertTrue(all(r["avg_logprob"] is None for r in rows))

    def _process(self, shared, srt_text=None, code=0, name="talk.m4a"):
        import audio_to_md_macwhisper as mw
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / name
        media.write_bytes(b"x")
        calls = []

        def fake_run(command, check=False, **kwargs):
            calls.append(command)
            if srt_text is not None:
                Path(command[command.index("--out") + 1]).write_text(srt_text, encoding="utf-8")
            return SimpleNamespace(returncode=code)

        args = mw.build_parser().parse_args([str(media), "-o", str(tmp / "out")])
        with mock.patch.object(mw, "load_shared", return_value=shared), \
             mock.patch.object(mw.subprocess, "run", side_effect=fake_run), redirect_stdout(io.StringIO()) as buf:
            result = mw.process(args)
        return result, tmp / "out", calls, buf.getvalue()

    def test_process_writes_scaffold_and_manifest(self):
        shared = SimpleNamespace(find_binary=lambda: "/usr/bin/true", DEFAULT_MODEL="whisperkit:test")
        code, out_dir, calls, log_text = self._process(shared, self.SRT)
        self.assertEqual(code, 0, log_text)
        md = (out_dir / "talk_macwhisper_逐字稿知識庫.md").read_text(encoding="utf-8")
        self.assertIn("model: macwhisper / whisperkit:test", md)
        self.assertIn("**[00:00]** 今天我們來測試語音轉文字。", md)
        self.assertIn(split.proofread_header("macwhisper"), md)
        manifest = json.loads((out_dir / "talk_macwhisper_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["engine"], "macwhisper")
        self.assertEqual(manifest["segments"], 2)
        self.assertIn("talk_macwhisper.srt", manifest["outputs"])
        self.assertIn("--language", calls[0])
        self.assertIn("[DONE] Phase 1 done.", log_text.strip().splitlines()[-1])

    def test_unavailable_and_failed_runs(self):
        missing = SimpleNamespace(find_binary=lambda: None)
        self.assertEqual(self._process(missing)[0], 3)
        self.assertEqual(self._process(None)[0], 3)
        ok = SimpleNamespace(find_binary=lambda: "/usr/bin/true")
        self.assertEqual(self._process(ok, code=1)[0], 4)
        self.assertEqual(self._process(ok, "1\n00:00:00,000 --> 00:00:01,000\n\n")[0], 1)
        self.assertEqual(self._process(ok, self.SRT, name="notes.txt")[0], 2)

    def test_real_shared_adapter_is_found(self):
        import audio_to_md_macwhisper as mw
        shared = mw.load_shared()
        if shared is None:
            self.skipTest("找不到 video-processing-automation 的 transcribe_macwhisper.py")
        self.assertTrue(callable(shared.find_binary))



class WhisperXScaffoldTests(unittest.TestCase):
    def payload(self):
        rows = [("大", 0.0, 0.3, "S0"), ("家", 0.3, 0.6, "S0"), ("好", 0.6, 0.9, "S0"), ("。", 0.9, 0.9, "S0"),
                ("謝", 1.2, 1.5, "S1"), ("謝", 1.5, 1.8, "S1"), ("。", 1.8, 1.8, "S1")]
        return {"language": "zh", "speaker_labels": {"S0": "說話者 A", "S1": "說話者 B"},
                "segments": [{"start": 0.0, "end": 1.8, "text": "大家好。謝謝。", "avg_logprob": -1.2}],
                "words": [{"word": w, "start": s, "end": e, "speaker": who} for w, s, e, who in rows]}

    def test_lines_split_at_sentence_end_and_speaker_change(self):
        lines = wx.label_lines(wx.lines_from_words(self.payload()), self.payload()["speaker_labels"])
        self.assertEqual([line["text"] for line in lines], ["**說話者 A**：大家好。", "**說話者 B**：謝謝。"])
        self.assertEqual(lines[1]["start"], 1.2)
        self.assertEqual(lines[0]["avg_logprob"], -1.2)

    def test_whisperx_scaffold_keeps_the_shared_contract(self):
        lines = wx.label_lines(wx.lines_from_words(self.payload()), self.payload()["speaker_labels"])
        md = split.render_scaffold("whisperx", "talk", "talk.m4a", "large-v3-turbo", "zh", 1.8, lines, 6)
        self.assertIn("model: whisperx / large-v3-turbo", md)
        self.assertIn("**[00:00]** 🔸**說話者 A**：大家好。", md)
        self.assertIn("說話者代號跟著原來那一行", md)

    def test_main_speaker_count_matches_shared_router(self):
        turns = [{"start": 0, "end": 500, "speaker": "A"}, {"start": 500, "end": 505, "speaker": "B"}]
        self.assertEqual(wx.main_speaker_count(turns), 1)

    def _auto_run(self, probe_turns, probe_code=0, later_code=0):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        calls = []

        def fake_run(command):
            calls.append(command)
            if "--diarize-only" in command:
                probe = Path(command[command.index("--speakers-json") + 1])
                probe.write_text(json.dumps({"turns": probe_turns}), encoding="utf-8")
                return probe_code
            return later_code

        args = wx.build_parser().parse_args([str(media), "--speakers", "auto", "-o", str(tmp / "out")])
        with mock.patch.object(wx, "find_whisperx_python", return_value="PY"), \
             mock.patch.object(wx, "SHARED_SCRIPT", SCRIPTS / "audio_to_md_whisperx.py"), \
             mock.patch.object(wx, "run_shared", side_effect=fake_run), redirect_stdout(io.StringIO()):
            return wx.process(args), calls

    def test_auto_multi_then_failure_is_marked_for_the_router(self):
        two = [{"start": 0, "end": 60, "speaker": "S0"}, {"start": 60, "end": 120, "speaker": "S1"}]
        code, calls = self._auto_run(two, later_code=4)
        self.assertEqual(code, wx.EXIT_AFTER_MULTI + 4)
        self.assertEqual(len(calls), 2)
        self.assertIn("--turns-json", calls[1])
        one = [{"start": 0, "end": 120, "speaker": "S0"}]
        self.assertEqual(self._auto_run(one)[0], wx.EXIT_SINGLE_SPEAKER)
        self.assertEqual(self._auto_run(two, probe_code=6)[0], 6)   # 探測本身失敗：不加標記，router 照一般順序


# ── 2026-12-19 獨立審查後補的測試 ──────────────────────────────────────────────

FAKE_GROQ = '''"""測試用的假 Groq 路線：不連網，只記下 router 選了上傳。"""
import os
import pathlib
import sys

pathlib.Path(os.environ["LAB_MARKER"]).write_text("FAKE_GROQ_UPLOAD " + sys.argv[1] + "\\n")
print("FAKE GROQ UPLOAD (no network)")
'''

# 假的 whisperx-python：探測（--diarize-only）寫兩位各 60 秒的時間段，或照 LAB_PROBE_SIG 用訊號結束自己；
# 正式轉錄照 LAB_SIG 用訊號結束自己，LAB_SIG=ok0 時回 0 卻沒寫 --out（共用腳本回 0 但沒有 JSON）。
FAKE_WHISPERX = r'''#!/bin/bash
args=("$@")
for ((i=0;i<${#args[@]};i++)); do
  if [ "${args[$i]}" = "--speakers-json" ]; then sj="${args[$((i+1))]}"; fi
done
for a in "$@"; do
  if [ "$a" = "--diarize-only" ]; then
    if [ -n "${LAB_PROBE_SIG:-}" ]; then kill -"${LAB_PROBE_SIG}" $$; fi
    printf '%s' '{"turns":[{"start":0,"end":60,"speaker":"S0"},{"start":60,"end":120,"speaker":"S1"}]}' > "$sj"
    exit 0
  fi
done
if [ "${LAB_SIG:-KILL}" = "ok0" ]; then exit 0; fi
kill -"${LAB_SIG:-KILL}" $$
'''


@unittest.skipIf(os.name == "nt", "假 whisperx-python 是 bash 腳本")
class SpeakersAutoPrivacyTests(unittest.TestCase):
    """審查第 1 條：--speakers auto 已聽到兩位以上之後，WhisperX 被訊號結束或出例外，都不能改走 Groq。"""

    def lab(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        scripts = tmp / "skills" / "audio-to-md" / "scripts"
        shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        (scripts / "audio_to_md_groq.py").write_text(FAKE_GROQ, encoding="utf-8")
        shared = tmp / "skills" / "video-processing-automation" / "scripts"
        shared.mkdir(parents=True)
        (shared / "transcribe_whisperx.py").write_text("# 假 whisperx-python 不會執行這個檔\n", encoding="utf-8")
        fakebin = tmp / "bin"
        fakebin.mkdir()
        (fakebin / "whisperx-python").write_text(FAKE_WHISPERX, encoding="utf-8")
        (fakebin / "whisperx-python").chmod(0o755)
        consent = tmp / "home" / ".codex" / "audio-to-md" / "cloud-upload-approved"
        consent.parent.mkdir(parents=True)
        consent.write_text("approved\n", encoding="utf-8")   # 有常駐同意：最危險的情況
        (tmp / "interview.m4a").write_bytes(b"x")
        return tmp

    def run_router(self, lab: Path, name: str, **env) -> tuple[subprocess.CompletedProcess, Path]:
        marker = lab / f"marker_{name}.txt"
        clean = {"HOME": str(lab / "home"), "PATH": f"{lab / 'bin'}:/usr/bin:/bin", "LAB_MARKER": str(marker),
                 "MACWHISPER_DISABLE": "1", **env}
        result = subprocess.run(
            [sys.executable, str(lab / "skills" / "audio-to-md" / "scripts" / "audio_to_md_auto.py"),
             str(lab / "interview.m4a"), "-o", str(lab / f"out_{name}"), "--speakers", "auto"],
            env=clean, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        return result, marker

    def test_multi_then_signal_or_missing_json_never_uploads(self):
        lab = self.lab()
        for sig in ("KILL", "SEGV", "ABRT", "TERM", "ok0"):
            with self.subTest(sig=sig):
                result, marker = self.run_router(lab, sig, LAB_SIG=sig)
                output = result.stdout + result.stderr
                self.assertNotEqual(result.returncode, 0, output)
                self.assertNotIn("route=groq", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn("speakers_probe=multi", result.stdout, output)
                self.assertIn("heard two or more speakers", result.stderr, output)
                self.assertIn("engine_failed=whisperx reason=whisperx-interrupted", result.stdout, output)
                self.assertEqual(result.returncode, wx.EXIT_INTERRUPTED, output)

    def test_probe_killed_stops_without_claiming_two_speakers(self):
        lab = self.lab()
        result, marker = self.run_router(lab, "probe", LAB_PROBE_SIG="KILL")
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, wx.EXIT_INTERRUPTED, output)
        self.assertNotIn("route=groq", result.stdout, output)
        self.assertFalse(marker.exists(), output)
        self.assertNotIn("heard two or more speakers", output)
        self.assertIn("before the speaker count was settled", result.stderr, output)

    def test_wrapper_folds_signals_crashes_and_unknown_codes_into_one_code(self):
        for raw, expected in ((0, 0), (4, 4), (7, 7), (-9, 8), (-11, 8), (1, 8), (255, 8), (3221225477, 8)):
            self.assertEqual(wx.normalize_shared_code(raw), expected, raw)

    def test_wrapper_keeps_the_multi_mark_when_writing_the_scaffold_raises(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")

        def fake_run(command, check=False):
            if "--diarize-only" in command:
                Path(command[command.index("--speakers-json") + 1]).write_text(json.dumps(
                    {"turns": [{"start": 0, "end": 60, "speaker": "S0"}, {"start": 60, "end": 120, "speaker": "S1"}]}),
                    encoding="utf-8")
                return SimpleNamespace(returncode=0)
            return SimpleNamespace(returncode=0)

        args = wx.build_parser().parse_args([str(media), "--speakers", "auto", "-o", str(tmp / "out")])
        with mock.patch.object(wx, "find_whisperx_python", return_value="PY"), \
             mock.patch.object(wx, "SHARED_SCRIPT", SCRIPTS / "audio_to_md_whisperx.py"), \
             mock.patch.object(wx.subprocess, "run", side_effect=fake_run), \
             mock.patch.object(wx, "write_scaffold", side_effect=ValueError("broken JSON")), \
             redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(wx.process(args), wx.EXIT_AFTER_MULTI + wx.EXIT_INTERRUPTED)


class SpeakersAutoRouterDefaultDenyTests(unittest.TestCase):
    """router 預設擋下：只有「單人」才照一般順序（可能上傳 Groq）；探測沒跑起來也停下（2026-12-19 使用者決定）。"""

    route = WhisperXRouteTests.route

    def test_only_single_speaker_may_reach_groq(self):
        # 第二輪審查第 3 條起只剩「單人」與「探測根本沒跑起來」能照一般順序；2026-12-19 使用者決定後者（3 沒裝
        # WhisperX、6 沒有 token）也停下。2（輸入或參數）、7（說話者分辨跑了但失敗）、9（一位都沒聽到）照舊停下
        for result in (wx.EXIT_SINGLE_SPEAKER,):
            with self.subTest(result=result):
                _, out, scripts, _ = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": [result, 0]})
                self.assertEqual(scripts, ["audio_to_md_whisperx.py", "audio_to_md_groq.py"], out)
        for result in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 30, 255, -9, -11, 3221225477):
            with self.subTest(result=result):
                with redirect_stderr(io.StringIO()) as err:
                    code, out, scripts, _ = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": result})
                self.assertEqual(scripts, ["audio_to_md_whisperx.py"], out)
                self.assertNotIn("route=groq", out)
                self.assertTrue(0 < code < 256, code)
                self.assertNotIn("heard two or more speakers", err.getvalue())

    def test_dry_run_auto_explains_the_conditional_route(self):
        _, out, _, _ = self.route(["--speakers", "auto", "--dry-run"])
        self.assertIn("speakers_auto_plan=", out)
        self.assertIn("never groq", out)
        _, out, _, _ = self.route(["--speakers", "auto", "--dry-run", "--local-only"])
        plan = next(line for line in out.splitlines() if line.startswith("speakers_auto_plan="))
        self.assertIn("no upload", plan)


class ShortRecordingSpeakerTests(unittest.TestCase):
    """審查第 3 條（和 transcribe_preferred.py 同一個規則）：沒有人講滿 10 秒時，改用「佔 3% 而且至少 1 秒」再算一次。"""

    def turns(self, *pairs):
        out, t = [], 0.0
        for speaker, seconds in pairs:
            out.append({"start": t, "end": t + seconds, "speaker": speaker})
            t += seconds
        return out

    def test_short_two_person_recording_counts_as_multi(self):
        self.assertEqual(wx.main_speaker_count(self.turns(("A", 8.5), ("B", 8.5))), 2)
        self.assertEqual(wx.main_speaker_count(self.turns(("A", 9), ("B", 1.2))), 2)

    def test_blips_and_one_main_speaker_stay_single(self):
        self.assertEqual(wx.main_speaker_count(self.turns(("A", 8), ("B", 0.5))), 1)
        # 第二輪審查第 1 條：30＋5 秒是兩人對話（5 秒佔 14%），以前因為 10 秒門檻被判成單人送去 Groq
        self.assertEqual(wx.main_speaker_count(self.turns(("A", 30), ("B", 5))), 2)
        self.assertEqual(wx.main_speaker_count([]), 0)


class WhisperXSpeakerCountTests(unittest.TestCase):
    """審查第 5 條：只給 --max-speakers 時，下限仍是 2（max 是 1 時用 1）。"""

    def command_for(self, *extra) -> list:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        seen = []
        args = wx.build_parser().parse_args([str(media), "--speakers", "on", "-o", str(tmp / "out"), *extra])
        with mock.patch.object(wx, "find_whisperx_python", return_value="PY"), \
             mock.patch.object(wx, "SHARED_SCRIPT", SCRIPTS / "audio_to_md_whisperx.py"), \
             mock.patch.object(wx, "run_shared", side_effect=lambda c: seen.append(c) or 4), \
             redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            wx.process(args)
        return seen[0]

    def value(self, command, flag):
        return command[command.index(flag) + 1] if flag in command else None

    def test_max_only_keeps_the_default_floor(self):
        command = self.command_for("--max-speakers", "3")
        self.assertEqual((self.value(command, "--min-speakers"), self.value(command, "--max-speakers")), ("2", "3"))
        command = self.command_for("--max-speakers", "1")
        self.assertEqual((self.value(command, "--min-speakers"), self.value(command, "--max-speakers")), ("1", "1"))
        command = self.command_for()
        self.assertEqual((self.value(command, "--min-speakers"), self.value(command, "--max-speakers")), ("2", None))
        command = self.command_for("--min-speakers", "3")
        self.assertEqual(self.value(command, "--min-speakers"), "3")


class SentenceAndJoinTests(unittest.TestCase):
    def words(self, text, speaker="S0"):
        return [{"word": " " + w, "start": i * 0.4, "end": i * 0.4 + 0.3, "speaker": speaker}
                for i, w in enumerate(text.split())]

    def test_english_full_stop_ends_a_line_but_abbreviations_do_not(self):
        # 審查第 6 條：英文句號也是句末；Mr.、e.g.、單一字母縮寫不斷行
        data = {"segments": [], "words": self.words("Hello everyone. Mr. Smith met J. Doe, e.g. at work. It was 2020.")}
        self.assertEqual([line["text"] for line in wx.lines_from_words(data)],
                         ["Hello everyone.", "Mr. Smith met J. Doe, e.g. at work.", "It was 2020."])

    def test_kana_lines_join_without_spaces(self):
        # 審查第 7 條：日文假名之間不補空格；英文逗號後、韓文、拉丁字母照樣補一個空格
        import audio_to_md_macwhisper as mw
        self.assertEqual(mw.join_wrapped(["今日はとても", "いい天気ですね"]), "今日はとてもいい天気ですね")
        self.assertEqual(mw.join_wrapped(["カタカナの", "テスト"]), "カタカナのテスト")
        self.assertEqual(mw.join_wrapped(["I went to the store,", "and bought milk."]),
                         "I went to the store, and bought milk.")
        self.assertEqual(mw.join_wrapped(["안녕하세요", "여러분"]), "안녕하세요 여러분")
        self.assertEqual(mw.join_wrapped(["我們用", "Python"]), "我們用Python")


class ProofreadRawGuardTests(unittest.TestCase):
    def test_raw_without_timestamps_or_sections_is_rejected(self):
        # 審查第 4 條：把 _長稿校稿說明.txt 或 manifest 當原稿時，比例會算成 100% 而 PASS
        with tempfile.TemporaryDirectory() as tmp:
            guide = Path(tmp, "talk_長稿校稿說明.txt")
            guide.write_text("這支錄音拆成 3 個檔，一次校一個。\n", encoding="utf-8")
            no_sections = Path(tmp, "flat.md")
            no_sections.write_text("**[00:00]** 今天我們來談談報告\n", encoding="utf-8")
            done = Path(tmp, "talk_校稿.md")
            done.write_text(GOOD, encoding="utf-8")
            for raw in (guide, no_sections):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(proof.main([str(raw), str(done), "--final"]), 2, raw.name)
                self.assertIn("不是 Phase 1 骨架", err.getvalue())
            ok, lines = proof.check(guide.read_text(encoding="utf-8"), GOOD, final=True)
            self.assertFalse(ok)

    def test_new_timestamp_lines_do_not_mask_deleted_words(self):
        # 審查建議：原稿沒有的時間戳行不算進校稿字數（仍列 DIFF），不能用新增的行補回被刪的字
        masked = GOOD.replace("**[00:05]** 🔸然後呢，就是那個結構，要先講結論，再講理由。",
                              "**[00:05]** 🔸結構。\n\n**[00:07]** 然後呢就是那個要先講結論再講理由我再多講一些補充內容")
        ok, lines = proof.check(RAW, masked)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("原稿沒有這個時間戳" in l for l in lines))
        self.assertTrue(any("不算進字數" in l for l in lines), "\n".join(lines))


@unittest.skipIf(os.name == "nt", "process groups are POSIX here; Windows uses taskkill /T")
class PickerStopTests(unittest.TestCase):
    """審查第 2 條：按「停止」要連 router 叫起來的子程序（上傳 Groq、WhisperX）一起停。"""

    def test_stop_ends_the_whole_router_process_group(self):
        import audio_md_gui as gui
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        marker = tmp / "uploaded.txt"
        upload = tmp / "upload.py"   # 代表 router 叫起來的上傳或轉錄子程序：1.5 秒後才寫出成品
        upload.write_text("import pathlib, sys, time\ntime.sleep(1.5)\n"
                          "pathlib.Path(sys.argv[1]).write_text('uploaded')\n", encoding="utf-8")
        router_stub = tmp / "router.py"
        router_stub.write_text(
            "import subprocess, sys, time\n"
            "subprocess.Popen([sys.executable, sys.argv[1], sys.argv[2]], stdin=subprocess.DEVNULL,\n"
            "                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
            "print('route=groq', flush=True)\n"
            "time.sleep(30)\n", encoding="utf-8")
        job = gui.Job(tmp / "talk.m4a", [sys.executable, str(router_stub), str(upload), str(marker)], tmp)
        stop = threading.Event()
        seen = []

        def emit(text):
            seen.append(text)
            if "route=groq" in text:
                stop.set()   # 和視窗的「停止」一樣：router 正在上傳時按下

        started = time.time()
        outcome = gui.run_jobs([job], emit, stop)
        self.assertTrue(any("route=groq" in line for line in seen), seen)
        self.assertLess(time.time() - started, 15)
        self.assertNotEqual(outcome[0][1], 0)
        time.sleep(2.5)
        self.assertFalse(marker.exists(), "停止之後，router 叫起來的子程序還在跑")


class PickerEngineStatusTests(unittest.TestCase):
    def setUp(self):
        import audio_md_gui
        self.gui = audio_md_gui

    def test_speakers_box_is_disabled_without_whisperx(self):
        state, note = self.gui.speakers_option(False, "找不到 whisperx-python")
        self.assertEqual(state, "disabled")
        self.assertIn("WhisperX", note)
        self.assertIn("只用本機", note)
        self.assertEqual(self.gui.speakers_option(True, "/x/whisperx-python"), ("normal", ""))

    def test_whisperx_status_needs_runtime_and_shared_script(self):
        with mock.patch.object(wx, "find_whisperx_python", return_value=None):
            self.assertFalse(self.gui.whisperx_status()[0])
        with mock.patch.object(wx, "find_whisperx_python", return_value="/x/whisperx-python"), \
             mock.patch.object(wx, "SHARED_SCRIPT", Path("/no/such/transcribe_whisperx.py")):
            ok, note = self.gui.whisperx_status()
        self.assertFalse(ok)
        self.assertIn("transcribe_whisperx.py", note)
        with mock.patch.object(wx, "find_whisperx_python", return_value="/x/whisperx-python"), \
             mock.patch.object(wx, "SHARED_SCRIPT", SCRIPTS / "audio_to_md_whisperx.py"):
            self.assertTrue(self.gui.whisperx_status()[0])

    def test_check_reports_the_local_engines(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.gui.main(["--check"]), 0)
        self.assertRegex(out.getvalue(), r"(?m)^whisperx=(yes|no)")
        self.assertRegex(out.getvalue(), r"(?m)^macwhisper=(yes|no)")


class InstallerSourceTests(unittest.TestCase):
    """審查第 8 條：已解壓的腳本資料夾（沒有 scripts/ 這一層）也要找得到 requirements.txt。"""

    def locate(self, folder: Path) -> subprocess.CompletedProcess:
        # PATH 裡沒有任何 python：找到來源之後會停在第 1/4 步「沒有可用的 Python」，不會建 venv 或連網
        fakebin = folder.parent / "bin"
        fakebin.mkdir(exist_ok=True)
        for tool in ("dirname", "cut", "uname", "mktemp", "unzip", "rm"):
            found = shutil.which(tool, path="/usr/bin:/bin")
            if found and not (fakebin / tool).exists():
                (fakebin / tool).symlink_to(found)
        env = {"HOME": str(folder.parent / "home"), "PATH": str(fakebin), "MACWHISPER_DISABLE": "1"}
        return subprocess.run(["/bin/bash", str(folder / "install.sh")], env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=60)

    @unittest.skipIf(os.name == "nt", "install.sh is the Mac/Linux installer")
    def test_unpacked_script_folder_and_skill_folder_are_both_found(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        flat = tmp / "flat"
        flat.mkdir()
        for name in ("install.sh", "audio_to_md.py", "audio_to_md_auto.py", "requirements.txt"):
            shutil.copy(SCRIPTS / name, flat / name)
        skill = tmp / "skill"
        (skill / "scripts").mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: audio-to-md\n---\n", encoding="utf-8")
        for name in ("install.sh", "audio_to_md.py", "requirements.txt"):
            shutil.copy(SCRIPTS / name, skill / "scripts" / name)
        for folder in (flat, skill / "scripts"):
            result = self.locate(folder)
            output = result.stdout + result.stderr
            self.assertNotIn("安裝包缺檔", output, folder)
            self.assertIn("第 1/4 步", output, folder)

    def test_scripts_are_read_from_one_source_folder(self):
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertNotIn("$SKILL_SRC/scripts/", shell)
        self.assertIn('SCRIPTS_SRC="$HERE_DIR"', shell)
        batch = (SCRIPTS / "install.bat").read_text(encoding="ascii")
        self.assertNotIn("%ATM_SKILL%\\scripts\\", batch)
        self.assertIn('set "ATM_SRC=%ATM_HERE%."', batch)

    def test_installer_checks_the_shared_whisperx_script_too(self):
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        self.assertIn("SHARED_SCRIPT", shell)
        self.assertIn("transcribe_whisperx.py", shell)



# ── 2026-12-19 第二輪審查後補的測試（audio-to-md＋video-processing-automation 一起改）──────────────────

def setUpModule():
    # 測試永遠不能跑到 /Applications 裡真的 MacWhisper：app 自己的 mw 指到不存在的路徑
    os.environ["MACWHISPER_APP_BINARY"] = "/nonexistent/LAB/MacWhisper.app/Contents/MacOS/mw"


def tearDownModule():
    os.environ.pop("MACWHISPER_APP_BINARY", None)


# 和 video-processing-automation/tests/test_speakers_review2.py 一模一樣的案例：兩邊的 main_speaker_count 必須一致
SPEAKER_COUNT_CASES = (
    ("12＋8 秒兩人對話", (("A", 12), ("B", 8)), 2),
    ("110＋9 秒兩人對話", (("A", 110), ("B", 9)), 2),
    ("30＋5 秒兩人對話", (("A", 30), ("B", 5)), 2),
    ("9.9＋9 秒兩人對話", (("A", 9.9), ("B", 9)), 2),
    ("10＋9 秒兩人對話", (("A", 10), ("B", 9)), 2),
    ("8.5＋8.5 秒短對話", (("A", 8.5), ("B", 8.5)), 2),
    ("一小時單人講課加 5 秒雜訊", (("A", 3600), ("B", 5)), 1),
    ("60 秒單人", (("A", 60),), 1),
    ("8 秒加 0.5 秒笑聲", (("A", 8), ("B", 0.5)), 1),
    ("500 秒主講加 5 秒插話", (("A", 500), ("B", 5)), 1),
    ("講者 3600 秒＋訪問者 100 秒（3% 最多算到 30 秒）", (("A", 3600), ("B", 100)), 2),
    ("講者 3600 秒＋訪問者 29 秒", (("A", 3600), ("B", 29)), 1),
    ("沒有任何說話者", (), 0),
)


def as_turns(pairs) -> list:
    out, t = [], 0.0
    for speaker, seconds in pairs:
        out.append({"start": t, "end": t + seconds, "speaker": speaker})
        t += seconds
    return out


class SpeakerCountRuleTests(unittest.TestCase):
    """第二輪審查第 1 條：說話時間 ≥ max(1 秒, 總說話時間 × 3%) 就算一位，兩位以上是多人；沒有 10 秒門檻。"""

    def test_shared_case_table(self):
        for name, pairs, expected in SPEAKER_COUNT_CASES:
            with self.subTest(name):
                self.assertEqual(wx.main_speaker_count(as_turns(pairs)), expected)

    def test_no_cliff_at_ten_seconds(self):
        # 以前 9.9＋9 算 2 人、10＋9 反而變 1 人；第二位講得越多，人數只會變多
        for second in (0.5, 1, 5, 9, 9.9, 10, 10.1, 30):
            counts = [wx.main_speaker_count(as_turns((("A", first), ("B", second))))
                      for first in (9.5, 9.9, 10.0, 10.1, 12, 20)]
            self.assertEqual(len(set(counts)), 1, (second, counts))
        previous = 0
        for tenths in range(0, 400):
            count = wx.main_speaker_count(as_turns((("A", 30), ("B", tenths / 10))))
            self.assertGreaterEqual(count, previous, tenths / 10)
            previous = count

    def test_same_rule_as_the_video_router(self):
        shared = SKILL.parent / "video-processing-automation" / "scripts" / "transcribe_preferred.py"
        if not shared.is_file():
            self.skipTest("沒有 video-processing-automation 技能")
        import importlib.util
        spec = importlib.util.spec_from_file_location("vpa_transcribe_preferred", shared)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, pairs, expected in SPEAKER_COUNT_CASES:
            self.assertEqual(module.main_speaker_count(as_turns(pairs)), expected, name)
        for first in (0.5, 1, 3, 9.9, 10, 31, 120, 3600):
            for second in (0, 0.9, 1, 2, 5, 9, 10, 40):
                turns = as_turns((("A", first), ("B", second), ("C", 0.4)))
                self.assertEqual(module.main_speaker_count(turns), wx.main_speaker_count(turns), (first, second))


class SpeakersAutoReview2RouterTests(unittest.TestCase):
    """第二輪審查第 3、7、9 條與建議：router 的允許清單、訊號結束代碼、dry-run 說明、人數範圍檢查。"""

    route = WhisperXRouteTests.route

    def test_diarization_failure_and_bad_input_stop_without_groq(self):
        for result, reason in ((7, "whisperx-diarize-failed"), (2, "whisperx-bad-input"),
                               (wx.EXIT_NO_SPEAKERS, "whisperx-probe-heard-no-speaker")):
            with self.subTest(result=result):
                with redirect_stderr(io.StringIO()) as err:
                    code, out, scripts, _ = self.route(["--speakers", "auto"], {"audio_to_md_whisperx.py": result})
                self.assertEqual(code, result)
                self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
                self.assertNotIn("route=groq", out)
                self.assertIn(f"engine_failed=whisperx reason={reason}", out)
                self.assertIn("nothing was uploaded", err.getvalue())

    def test_probe_that_could_not_run_stops_without_upload(self):
        # 2026-12-19 使用者決定：沒裝 WhisperX（3）、沒有 token（6）時也停下，不照一般順序；--local-only 也一樣停
        for result, reason in ((3, "whisperx-runtime-missing-run-install_whisperx.sh"),
                               (6, "whisperx-hf-token-missing")):
            for extra in ([], ["--local-only"]):
                with self.subTest(result=result, extra=extra):
                    with redirect_stderr(io.StringIO()) as err:
                        code, out, scripts, _ = self.route(["--speakers", "auto", *extra],
                                                           {"audio_to_md_whisperx.py": [result, 0]})
                    self.assertEqual(code, result)
                    self.assertEqual(scripts, ["audio_to_md_whisperx.py"])
                    self.assertNotIn("route=groq", out)
                    self.assertNotIn("speakers_probe=skipped", out)
                    self.assertIn(f"engine_failed=whisperx reason={reason}", out)
                    self.assertIn("nothing was uploaded", err.getvalue())
                    self.assertIn("install_whisperx.sh", err.getvalue())

    def test_missing_whisperx_script_with_auto_stops(self):
        with mock.patch.object(router, "WHISPERX_SCRIPT", Path("/no/such/audio_to_md_whisperx.py")):
            with redirect_stderr(io.StringIO()):
                code, out, scripts, _ = self.route(["--speakers", "auto"])
        self.assertEqual(code, 3)
        self.assertEqual(scripts, [])
        self.assertNotIn("route=groq", out)
        self.assertIn("engine_failed=whisperx reason=whisperx-runtime-missing", out)

    def test_signal_exit_is_128_plus_signal_everywhere(self):
        cases = ((["--engine", "faster-whisper"], "faster-whisper-killed-by-signal-9"),
                 (["--engine", "whisperx"], "whisperx-killed-by-signal-9"),
                 (["--engine", "macwhisper"], "macwhisper-killed-by-signal-9"),
                 (["--engine", "groq"], "groq-killed-by-signal-9"),
                 ([], "macwhisper-killed-by-signal-9"),
                 (["--speakers", "on"], "whisperx-killed-by-signal-9"),
                 (["--speakers", "auto"], "whisperx-killed-by-signal-9"))
        names = ("audio_to_md_groq.py", "audio_to_md_whisperx.py", "audio_to_md.py", "audio_to_md_macwhisper.py")
        for flags, reason in cases:
            with self.subTest(flags=flags):
                with redirect_stderr(io.StringIO()):
                    code, out, _, _ = self.route(flags, {name: -9 for name in names})
                self.assertEqual(code, 137, out)
                self.assertIn(f"engine_failed={reason.split('-killed')[0]} reason={reason}", out)
        self.assertEqual(router.exit_status(-11), 139)
        self.assertEqual(router.exit_status(4), 4)

    def test_dry_run_plan_says_a_probe_that_could_not_run_stops(self):
        _, out, _, _ = self.route(["--speakers", "auto", "--dry-run"])
        plan = next(line for line in out.splitlines() if line.startswith("speakers_auto_plan="))
        self.assertIn("probe could not run (no WhisperX, no Hugging Face token), diarization failed, "
                      "no speaker heard, crash or signal -> stop, nothing uploaded", plan)
        self.assertIn("one speaker -> groq first (upload approved)", plan)
        self.assertNotIn("may upload", plan)
        _, out, _, _ = self.route(["--speakers", "auto", "--dry-run"], approved=False)
        plan = next(line for line in out.splitlines() if line.startswith("speakers_auto_plan="))
        self.assertNotIn("may upload", plan)
        self.assertIn("(no upload)", plan)

    def test_speaker_range_is_checked_before_anything_runs(self):
        for flags in (["--speakers", "on", "--min-speakers", "3", "--max-speakers", "2"],
                      ["--speakers", "auto", "--max-speakers", "1"],
                      ["--speakers", "auto", "--min-speakers", "2", "--max-speakers", "1"]):
            with self.subTest(flags=flags):
                with redirect_stderr(io.StringIO()) as err:
                    code, _, scripts, _ = self.route(flags)
                self.assertEqual(code, 2)
                self.assertEqual(scripts, [])
                self.assertIn("speakers", err.getvalue())
        code, _, scripts, _ = self.route(["--speakers", "on", "--max-speakers", "1"])
        self.assertEqual((code, scripts), (0, ["audio_to_md_whisperx.py"]))

    def test_wrapper_rejects_the_same_ranges(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        for extra in (["--speakers", "auto", "--max-speakers", "1"], ["--speakers", "on", "--min-speakers", "4",
                                                                       "--max-speakers", "3"]):
            args = wx.build_parser().parse_args([str(media), "-o", str(tmp / "out"), *extra])
            with mock.patch.object(wx, "run_shared", side_effect=AssertionError("must not run")), \
                 redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(wx.process(args), 2, extra)


class SpeakersAutoProbeOutcomeTests(unittest.TestCase):
    """建議：探測一位說話者都沒聽到時人數不明，wrapper 回 9，不當成單人。"""

    _auto_run = WhisperXScaffoldTests._auto_run

    def test_zero_speakers_is_unknown_not_single(self):
        code, calls = self._auto_run([])
        self.assertEqual(code, wx.EXIT_NO_SPEAKERS)
        self.assertEqual(len(calls), 1)
        self.assertNotEqual(code, wx.EXIT_SINGLE_SPEAKER)

    def test_short_two_person_turns_go_to_whisperx_with_labels(self):
        # 12＋8 秒是多人：探測之後接著做有說話者的轉錄（這裡讓它失敗，結束代碼帶「已聽到多人」的 20＋原因）
        code, calls = self._auto_run(as_turns((("S0", 12), ("S1", 8))), later_code=4)
        self.assertEqual(code, wx.EXIT_AFTER_MULTI + 4)
        self.assertEqual(len(calls), 2)
        self.assertIn("--turns-json", calls[1])


FAKE_WHISPERX_REVIEW2 = r'''#!/bin/bash
# 假的 whisperx-python：探測照 LAB_PROBE_EXIT 結束、照 LAB_TURNS 寫時間段；正式轉錄照 LAB_SIG 用訊號結束
args=("$@")
for ((i=0;i<${#args[@]};i++)); do
  if [ "${args[$i]}" = "--speakers-json" ]; then sj="${args[$((i+1))]}"; fi
done
for a in "$@"; do
  if [ "$a" = "--diarize-only" ]; then
    if [ -n "${LAB_PROBE_EXIT:-}" ]; then exit "${LAB_PROBE_EXIT}"; fi
    printf '%s' "${LAB_TURNS}" > "$sj"
    exit 0
  fi
done
kill -"${LAB_SIG:-KILL}" $$
'''


@unittest.skipIf(os.name == "nt", "假 whisperx-python 是 bash 腳本")
class SpeakersAutoReview2EndToEndTests(unittest.TestCase):
    """真的跑 router（假 Groq、假 whisperx-python、有常駐同意檔）：12＋8 秒對話、探測回 7、一位都沒聽到，都不上傳。"""

    lab = SpeakersAutoPrivacyTests.lab

    def run_router(self, lab: Path, name: str, extra=(), **env):
        if (lab / "bin" / "whisperx-python").exists():
            (lab / "bin" / "whisperx-python").write_text(FAKE_WHISPERX_REVIEW2, encoding="utf-8")
        marker = lab / f"marker_{name}.txt"
        clean = {"HOME": str(lab / "home"), "PATH": f"{lab / 'bin'}:/usr/bin:/bin", "LAB_MARKER": str(marker),
                 "MACWHISPER_APP_BINARY": "/nonexistent/mw", **env}
        result = subprocess.run(
            [sys.executable, str(lab / "skills" / "audio-to-md" / "scripts" / "audio_to_md_auto.py"),
             str(lab / "interview.m4a"), "-o", str(lab / f"out_{name}"), "--speakers", "auto", *extra],
            env=clean, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        return result, marker

    def test_short_dialogue_probe_failure_and_silence_never_upload(self):
        lab = self.lab()
        cases = (("12-8", {"LAB_TURNS": json.dumps({"turns": as_turns((("S0", 12), ("S1", 8)))})},
                  "speakers_probe=multi"),
                 ("110-9", {"LAB_TURNS": json.dumps({"turns": as_turns((("S0", 110), ("S1", 9)))})},
                  "speakers_probe=multi"),
                 ("probe7", {"LAB_PROBE_EXIT": "7"}, "reason=whisperx-diarize-failed"),
                 ("silence", {"LAB_TURNS": json.dumps({"turns": []})}, "speakers_probe=unknown"))
        for name, env, expected in cases:
            with self.subTest(name):
                result, marker = self.run_router(lab, name, **env)
                output = result.stdout + result.stderr
                self.assertNotEqual(result.returncode, 0, output)
                self.assertNotIn("route=groq", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn(expected, output)

    def test_probe_that_could_not_run_never_uploads(self):
        # 2026-12-19 使用者決定：沒辦法數人數（沒裝 WhisperX、找不到共用腳本、沒有 token）也停下；
        # --local-only、--engine whisperx 一樣停，而且沒有任何引擎被執行
        cases = (("exit-3", {"LAB_PROBE_EXIT": "3"}, (), 3, "whisperx-runtime-missing"),
                 ("exit-6", {"LAB_PROBE_EXIT": "6"}, (), 6, "whisperx-hf-token-missing"),
                 ("exit-6-local", {"LAB_PROBE_EXIT": "6"}, ("--local-only",), 6, "whisperx-hf-token-missing"),
                 ("exit-6-whisperx", {"LAB_PROBE_EXIT": "6"}, ("--engine", "whisperx"), 6,
                  "whisperx-hf-token-missing"))
        lab = self.lab()
        for name, env, extra, expected, reason in cases:
            with self.subTest(name):
                result, marker = self.run_router(lab, name, extra, **env)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, expected, output)
                self.assertNotIn("route=groq", result.stdout, output)
                self.assertNotIn("fallback=", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn(f"engine_failed=whisperx reason={reason}", result.stdout)
                self.assertIn("install_whisperx.sh", result.stderr)
        no_python = self.lab()
        (no_python / "bin" / "whisperx-python").unlink()
        no_script = self.lab()
        (no_script / "skills" / "video-processing-automation" / "scripts" / "transcribe_whisperx.py").unlink()
        for name, missing_lab in (("no-python", no_python), ("no-script", no_script)):
            with self.subTest(name):
                result, marker = self.run_router(missing_lab, name)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, 3, output)
                self.assertNotIn("route=groq", result.stdout, output)
                self.assertFalse(marker.exists(), output)
                self.assertIn("engine_failed=whisperx reason=whisperx-runtime-missing", result.stdout)

    def test_signal_after_multi_exits_with_the_wrapper_code(self):
        lab = self.lab()
        result, marker = self.run_router(lab, "kill", LAB_TURNS=json.dumps({"turns": as_turns((("S0", 30), ("S1", 5)))}),
                                         LAB_SIG="KILL")
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, wx.EXIT_INTERRUPTED, output)
        self.assertFalse(marker.exists(), output)


class ProofreadReview2Tests(unittest.TestCase):
    """第二輪審查第 5、6 條：英文、日文也算字數；原稿 0 字無法驗證；同一行複製兩份補不回別行被刪的字。"""

    def doc(self, lines: list, header: str = "## ⏱ 00:00–00:20") -> str:
        body = "\n\n".join(f"**[{ts}]** {text}" for ts, text in lines)
        return f"---\ntitle: \"x\"\nsegments: {len(lines)}\n---\n\n{header}\n\n{body}\n"

    ENGLISH = [("00:00", "**Speaker A**：Hello everyone, today we are going to talk about the quarterly budget, "
                         "the hiring plan and the new office lease in great detail."),
               ("00:01", "**Speaker B**：Thanks. I agree with most of it, but the lease terms worry me, especially "
                         "the five year lock in and the penalty clause.")]
    JAPANESE = [("00:00", "今日はとてもいい天気ですね、みんなで公園に行きましょう。"),
                ("00:05", "それではお弁当を持って出かけることにしましょうか。")]

    def test_english_and_japanese_deletions_fail(self):
        for raw_lines, cut in ((self.ENGLISH, ["**Speaker A**：Hi.", "**Speaker B**：OK."]),
                               (self.JAPANESE, ["はい。", "ええ。"])):
            raw = self.doc(raw_lines)
            proofread = self.doc([(ts, text) for (ts, _), text in zip(raw_lines, cut)])
            ok, lines = proof.check(raw, proofread)
            self.assertFalse(ok, "\n".join(lines))
            self.assertTrue(any("全文字數只剩" in line for line in lines), "\n".join(lines))

    def test_english_light_proofread_still_passes(self):
        raw = self.doc(self.ENGLISH)
        fixed = self.doc([(ts, text.replace("five year", "five-year").replace("lock in", "lock-in"))
                          for ts, text in self.ENGLISH])
        ok, lines = proof.check(raw, fixed)
        self.assertTrue(ok, "\n".join(lines))

    def test_raw_without_countable_words_is_unverifiable(self):
        raw = self.doc([("00:00", "♪♪ 123"), ("00:05", "……")])
        ok, lines = proof.check(raw, raw)
        self.assertFalse(ok, "\n".join(lines))
        self.assertTrue(any("無法驗證" in line for line in lines), "\n".join(lines))
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp, "raw.md"), Path(tmp, "raw_校稿.md")
            a.write_text(raw, encoding="utf-8")
            b.write_text(raw, encoding="utf-8")
            with redirect_stdout(io.StringIO()) as out:
                self.assertNotEqual(proof.main([str(a), str(b)]), 0)
            self.assertIn("RESULT=FAIL", out.getvalue())

    def test_duplicated_line_cannot_refill_deleted_words(self):
        first = "今天我們要談的是第三季的預算規劃還有新的人力招募計畫以及辦公室租約的細節"
        second = "我同意大部分的內容但是租約的條件讓我很擔心尤其是五年的綁約和違約金的條款"
        raw = self.doc([("00:01", first), ("00:10", second)])
        dup = self.doc([("00:01", first), ("00:01", first), ("00:10", "我同意。")])
        ok, lines = proof.check(raw, dup)
        self.assertFalse(ok, "\n".join(lines))

    def test_repeated_timestamps_in_the_raw_are_still_counted_in_full(self):
        lines = [("00:01", "今天我們來談談報告"), ("00:01", "然後要先想清楚聽眾是誰"), ("00:05", "最後提醒大家每天練習")]
        raw = self.doc(lines)
        ok, out = proof.check(raw, self.doc([(ts, text + "。") for ts, text in lines]))
        self.assertTrue(ok, "\n".join(out))

    def test_unit_count_covers_each_script(self):
        self.assertEqual(proof.unit_count("用Notion寫書"), 4)
        self.assertEqual(proof.unit_count("Hello everyone, don't stop."), 4)
        self.assertEqual(proof.unit_count("今日はいい天気"), 7)
        self.assertEqual(proof.unit_count("안녕하세요 여러분"), 8)
        self.assertEqual(proof.unit_count("**說話者 A**：（聽不清）"), 0)


@unittest.skipIf(os.name == "nt", "process groups are POSIX here; Windows uses taskkill /T")
class PickerCloseWindowTests(unittest.TestCase):
    """第二輪審查第 4 條：轉錄中關掉選檔視窗（或 Cmd-Q），router 和它叫起來的上傳都要一起停。

    不開真的視窗：把 tkinter 換成假的模組，launch_window 照常接線，mainloop 裡模擬使用者按關閉。"""

    def stub_job(self, tmp: Path):
        import audio_md_gui as gui
        marker = tmp / "uploaded.txt"
        upload = tmp / "upload.py"   # 代表 router 叫起來的上傳：2 秒後才寫出成品
        upload.write_text("import pathlib, sys, time\ntime.sleep(2)\npathlib.Path(sys.argv[1]).write_text('uploaded')\n",
                          encoding="utf-8")
        stub = tmp / "router.py"
        stub.write_text("import subprocess, sys, time\n"
                        "subprocess.Popen([sys.executable, sys.argv[1], sys.argv[2]], stdin=subprocess.DEVNULL,\n"
                        "                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
                        "print('route=groq', flush=True)\n"
                        "time.sleep(30)\n", encoding="utf-8")
        return gui.Job(tmp / "talk.m4a", [sys.executable, str(stub), str(upload), str(marker)], tmp), marker

    def open_and_close(self, use_close_button: bool):
        import audio_md_gui as gui
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        job, marker = self.stub_job(tmp)
        fake_tk = mock.MagicMock()
        root = fake_tk.Tk.return_value
        handlers = {}
        root.protocol.side_effect = lambda name, func: handlers.__setitem__(name, func)

        def mainloop():
            start_cmd = next(c.kwargs["command"] for c in fake_tk_ttk.Button.return_value.configure.call_args_list
                             if c.kwargs.get("command") and c.kwargs["command"].__name__ == "start")
            with mock.patch.object(gui, "plan_jobs", return_value=([job], [])):
                start_cmd()
            deadline = time.time() + 10
            while gui.run_jobs.current is None and time.time() < deadline:
                time.sleep(0.05)
            time.sleep(0.3)
            if use_close_button:
                handlers["WM_DELETE_WINDOW"]()

        root.mainloop.side_effect = mainloop
        fake_tk_ttk = mock.MagicMock()
        modules = {"tkinter": fake_tk, "tkinter.filedialog": mock.MagicMock(), "tkinter.messagebox": mock.MagicMock(),
                   "tkinter.ttk": fake_tk_ttk, "tkinter.scrolledtext": mock.MagicMock(), "tkinterdnd2": None}
        fake_tk.filedialog, fake_tk.messagebox, fake_tk.ttk = (modules["tkinter.filedialog"],
                                                               modules["tkinter.messagebox"], fake_tk_ttk)
        started = time.time()
        with mock.patch.dict(sys.modules, modules), \
             mock.patch.object(gui, "runtime_python", return_value=sys.executable):
            gui.launch_window([tmp / "talk.m4a"])
        self.assertLess(time.time() - started, 20)
        self.assertIn("WM_DELETE_WINDOW", handlers)
        time.sleep(3)
        self.assertFalse(marker.exists(), "關掉視窗之後，router 叫起來的上傳還在跑")
        self.assertIsNone(gui.run_jobs.current)

    def test_close_button_stops_the_router_group(self):
        self.open_and_close(use_close_button=True)

    def test_window_ending_any_other_way_stops_it_too(self):
        self.open_and_close(use_close_button=False)


class PickerSpeakersTokenTests(unittest.TestCase):
    """建議：「兩人以上」那格也要有 Hugging Face token 才能勾（只看有沒有設，不讀內容）。"""

    def setUp(self):
        import audio_md_gui
        self.gui = audio_md_gui
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def status(self, env_token: str | None, file_text: str | None):
        token_file = self.tmp / "huggingface_api_key"
        if file_text is not None:
            token_file.write_text(file_text, encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k != "HF_TOKEN"}
        if env_token is not None:
            env["HF_TOKEN"] = env_token
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(self.gui, "HF_TOKEN_FILE", token_file), \
             mock.patch.object(self.gui, "whisperx_status", return_value=(True, "/x/whisperx-python")):
            return self.gui.speakers_status()

    def test_needs_a_token_from_env_or_a_non_empty_file(self):
        ok, note = self.status(None, None)
        self.assertFalse(ok)
        self.assertIn("Hugging Face token", note)
        self.assertEqual(self.gui.speakers_option(ok, note)[0], "disabled")
        self.assertFalse(self.status(None, "")[0])
        self.assertTrue(self.status("hf_dummy", None)[0])
        self.assertTrue(self.status(None, "hf_dummy\n")[0])

    def test_token_file_content_is_never_read(self):
        token_file = self.tmp / "huggingface_api_key"
        token_file.write_text("hf_should_not_be_read", encoding="utf-8")
        with mock.patch.object(self.gui, "HF_TOKEN_FILE", token_file), \
             mock.patch.object(Path, "read_text", side_effect=AssertionError("token content read")), \
             mock.patch.object(Path, "read_bytes", side_effect=AssertionError("token content read")), \
             mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "HF_TOKEN"}, clear=True):
            self.assertTrue(self.gui.hf_token_present())

    def test_check_shows_presence_only(self):
        env = dict(os.environ, HF_TOKEN="hf_secret_value_for_test")
        out = io.StringIO()
        with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(out):
            self.assertEqual(self.gui.main(["--check"]), 0)
        self.assertIn("hf_token=yes", out.getvalue())
        self.assertNotIn("hf_secret_value_for_test", out.getvalue())
        self.assertRegex(out.getvalue(), r"(?m)^speakers=(yes|no)")


class MacWhisperAvailabilityTests(unittest.TestCase):
    """第二輪審查第 10 條：--check、install.sh 與實際轉錄用同一個 availability()，說法一致。"""

    def test_non_executable_mw_is_unavailable_in_all_three_places(self):
        import audio_md_gui as gui
        import audio_to_md_macwhisper as mw
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        binary = tmp / "mw"
        binary.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        binary.chmod(0o644)
        shared = SimpleNamespace(find_binary=lambda: str(binary))
        with mock.patch.object(mw, "load_shared", return_value=shared):
            ok, note = mw.availability()[:2]
            self.assertFalse(ok)
            self.assertIn("不能執行", note)
            self.assertFalse(gui.macwhisper_status()[0])
            media = tmp / "talk.m4a"
            media.write_bytes(b"x")
            args = mw.build_parser().parse_args([str(media), "-o", str(tmp / "out")])
            with mock.patch.object(mw.subprocess, "run", side_effect=AssertionError("must not run")), \
                 redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(mw.process(args), mw.EXIT_UNAVAILABLE)

    def test_shared_exit_2_means_unavailable_and_stdin_is_closed(self):
        import audio_to_md_macwhisper as mw
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        seen = {}

        def fake_run(command, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(returncode=2)

        args = mw.build_parser().parse_args([str(media), "-o", str(tmp / "out")])
        with mock.patch.object(mw, "load_shared", return_value=SimpleNamespace(find_binary=lambda: "/usr/bin/true")), \
             mock.patch.object(mw.subprocess, "run", side_effect=fake_run), \
             redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(mw.process(args), mw.EXIT_UNAVAILABLE)
        self.assertIs(seen.get("stdin"), subprocess.DEVNULL)

    def installer_check(self, folder: Path, home: Path, app: str = "/nonexistent/mw") -> str:
        shell = (SCRIPTS / "install.sh").read_text(encoding="utf-8")
        code = shell.split("<<'MW_CHECK' || true\n", 1)[1].split("\nMW_CHECK\n", 1)[0]
        # MACWHISPER_APP_BINARY 有設時只用它（第三輪審查第 4 條）：預設指到不存在的路徑，要測假的 CLI 時才指給它
        env = {"HOME": str(home), "PATH": "/usr/bin:/bin", "MACWHISPER_APP_BINARY": app,
               "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run([sys.executable, "-", str(folder)], input=code, env=env, capture_output=True,
                                text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    @unittest.skipIf(os.name == "nt", "install.sh is the Mac/Linux installer")
    def test_installer_uses_the_same_check(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        home = tmp / "home"
        home.mkdir()
        flat = tmp / "zipinstall"   # zip 安裝：腳本複製到 ~/.codex/audio-to-md，旁邊沒有 video 技能
        flat.mkdir()
        for name in ("audio_to_md_macwhisper.py", "audio_to_md_split.py"):
            shutil.copy(SCRIPTS / name, flat / name)
        self.assertTrue(self.installer_check(flat, home).startswith("no "))
        self.assertIn("transcribe_macwhisper.py", self.installer_check(flat, home))
        if not (SKILL.parent / "video-processing-automation" / "scripts" / "transcribe_macwhisper.py").is_file():
            self.skipTest("沒有 video-processing-automation 技能")
        self.assertTrue(self.installer_check(SCRIPTS, home).startswith("no "))   # 找不到 mw
        cli = home / ".codex" / "python-tools" / "bin" / "macwhisper-cli"
        cli.parent.mkdir(parents=True)
        cli.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        cli.chmod(0o644)
        self.assertIn("不能執行", self.installer_check(SCRIPTS, home, str(cli)))
        cli.chmod(0o755)
        self.assertTrue(self.installer_check(SCRIPTS, home, str(cli)).startswith("ok "))
        self.assertTrue(self.installer_check(SCRIPTS, home).startswith("no "))   # 有設路徑就只用它，不找 HOME 裡的



import signal  # noqa: E402

# ── 2026-12-19 第三輪審查後補的測試 ──────────────────────────────────────────────────────────────

FAKE_SLOW_GROQ = '''"""測試用的假 Groq 路線：不連網；開始時寫 STARTED，2 秒後才寫 FINISHED_UPLOAD（代表上傳做完）。"""
import os
import pathlib
import time

marker = pathlib.Path(os.environ["LAB_MARKER"])
marker.write_text("STARTED\\n")
time.sleep(2)
marker.write_text("STARTED\\nFINISHED_UPLOAD\\n")
'''


@unittest.skipIf(os.name == "nt", "POSIX signals")
class RouterStopSignalTests(unittest.TestCase):
    """第三輪審查第 2 條：router 被 SIGTERM／SIGHUP／SIGINT 結束時，正在跑的上傳要一起停，router 以 128＋N 結束。"""

    def lab(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        scripts = tmp / "skills" / "audio-to-md" / "scripts"
        shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        (scripts / "audio_to_md_groq.py").write_text(FAKE_SLOW_GROQ, encoding="utf-8")
        (tmp / "home").mkdir()
        (tmp / "talk.m4a").write_bytes(b"x")
        return tmp

    def run_and_stop(self, lab: Path, signum: int, whole_group: bool):
        marker = lab / f"marker_{signum}_{whole_group}.txt"
        env = {"HOME": str(lab / "home"), "PATH": "/usr/bin:/bin", "LAB_MARKER": str(marker),
               "MACWHISPER_DISABLE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        proc = subprocess.Popen([sys.executable, str(lab / "skills" / "audio-to-md" / "scripts" / "audio_to_md_auto.py"),
                                 str(lab / "talk.m4a"), "-o", str(lab / "out"), "--allow-cloud"],
                                env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, start_new_session=True)
        deadline = time.time() + 20
        while not marker.exists() and time.time() < deadline:
            time.sleep(0.05)
        self.assertTrue(marker.exists(), "假上傳沒有開始")
        time.sleep(0.2)
        if whole_group:
            os.killpg(proc.pid, signum)   # 像 Agent 工具逾時那樣停掉 router 整個程序群組
        else:
            os.kill(proc.pid, signum)     # 只停 router 本身
        out = proc.communicate(timeout=30)[0]
        time.sleep(2.5)                   # 假上傳要 2 秒：沒被停掉的話，這時已經寫出 FINISHED_UPLOAD
        return proc.returncode, out, marker.read_text()

    def test_stop_signals_reach_the_running_upload(self):
        lab = self.lab()
        for signum, whole_group in ((signal.SIGTERM, False), (signal.SIGHUP, False), (signal.SIGINT, False),
                                    (signal.SIGTERM, True)):
            with self.subTest(signal=signum, whole_group=whole_group):
                code, out, marker = self.run_and_stop(lab, signum, whole_group)
                self.assertEqual(code, 128 + signum, out)
                self.assertNotIn("FINISHED_UPLOAD", marker, out)
                self.assertIn("route=groq", out)
                self.assertIn(f"stopped_by_signal={signum}", out)

    def test_group_sigkill_also_stops_the_upload(self):
        # 最後驗收：引擎若開在自己的程序群組，整組 SIGKILL（router 攔不到）後會脫離、把上傳做完
        code, out, marker = self.run_and_stop(self.lab(), signal.SIGKILL, True)
        self.assertEqual(code, -signal.SIGKILL, out)
        self.assertNotIn("FINISHED_UPLOAD", marker, out)


class WhisperXWrapperCrashTests(unittest.TestCase):
    """第三輪審查第 7 條：WhisperX 包裝層一載入就當掉（Python 結束代碼 1）不能報成「沒轉出文字」。"""

    route = WhisperXRouteTests.route

    def test_exit_1_is_a_crash_and_11_is_no_text(self):
        _, out, _, _ = self.route([], {"audio_to_md_groq.py": 1, "audio_to_md_whisperx.py": 1})
        self.assertIn("fallback=faster-whisper reason=whisperx-wrapper-crashed", out)
        _, out, _, _ = self.route([], {"audio_to_md_groq.py": 1, "audio_to_md_whisperx.py": wx.EXIT_NO_TEXT})
        self.assertIn("fallback=faster-whisper reason=whisperx-no-text", out)
        self.assertEqual(wx.EXIT_NO_TEXT, 11)

    def test_no_text_after_multi_still_stops_with_its_own_reason(self):
        with redirect_stderr(io.StringIO()) as err:
            code, out, scripts, _ = self.route(["--speakers", "auto"],
                                               {"audio_to_md_whisperx.py": wx.EXIT_AFTER_MULTI + wx.EXIT_NO_TEXT})
        self.assertEqual((code, scripts), (wx.EXIT_NO_TEXT, ["audio_to_md_whisperx.py"]))
        self.assertIn("heard two or more speakers", err.getvalue())
        self.assertIn("engine_failed=whisperx reason=whisperx-no-text", out)

    def test_wrapper_returns_11_when_nothing_was_transcribed(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media = tmp / "talk.m4a"
        media.write_bytes(b"x")
        raw = tmp / "talk_whisperx.json"
        raw.write_text(json.dumps({"language": "zh", "segments": [], "words": []}), encoding="utf-8")
        args = wx.build_parser().parse_args([str(media), "-o", str(tmp)])
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(wx.write_scaffold(args, media, tmp, "talk", raw, tmp / "s.json"), 11)

    def test_real_import_crash_is_reported_as_a_crash(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        scripts = tmp / "scripts"
        shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
        wrapper = scripts / "audio_to_md_whisperx.py"
        wrapper.write_text('raise ImportError("simulated: cannot import from audio_to_md_split")\n'
                           + wrapper.read_text(encoding="utf-8"), encoding="utf-8")
        (tmp / "talk.m4a").write_bytes(b"x")
        env = {"HOME": str(tmp), "PATH": "/usr/bin:/bin", "MACWHISPER_DISABLE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run([sys.executable, str(scripts / "audio_to_md_auto.py"), str(tmp / "talk.m4a"),
                                 "--engine", "whisperx", "-o", str(tmp / "out")], env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("engine_failed=whisperx reason=whisperx-wrapper-crashed", result.stdout)


class DryRunAutoPlanTests(unittest.TestCase):
    """第三輪審查第 5 條：--speakers auto --dry-run 的最後一行和 transcribe_preferred.py 一樣是 decided-by-probe。"""

    route = WhisperXRouteTests.route

    def test_last_line_says_the_probe_decides(self):
        code, out, _, _ = self.route(["--speakers", "auto", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(out.strip().splitlines()[-1], "engine_planned=decided-by-probe")
        self.assertNotIn("engine_planned=whisperx", out)


class SameStemOutputTests(unittest.TestCase):
    """第三輪審查第 10 條：同一個資料夾裡的 meeting.mp3 與 meeting.wav 不能互相覆寫輸出。"""

    def test_twin_media_get_their_extension_in_the_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("meeting.mp3", "meeting.wav", "talk.m4a", "talk.txt", "solo.mp4"):
                Path(tmp, name).write_bytes(b"x")
            self.assertEqual(split.safe_stem(str(Path(tmp, "meeting.mp3"))), "meeting-mp3")
            self.assertEqual(split.safe_stem(str(Path(tmp, "meeting.wav"))), "meeting-wav")
            self.assertEqual(split.safe_stem(str(Path(tmp, "talk.m4a"))), "talk")   # talk.txt 不是錄音
            self.assertEqual(split.safe_stem(str(Path(tmp, "solo.mp4"))), "solo")

    def test_both_transcripts_survive_in_one_output_folder(self):
        import audio_to_md_macwhisper as mw
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        srt = "1\n00:00:00,000 --> 00:00:02,000\n{}\n"

        def fake_run(command, **kwargs):
            source = Path(command[2]).name
            Path(command[command.index("--out") + 1]).write_text(srt.format(source), encoding="utf-8")
            return SimpleNamespace(returncode=0)

        for name in ("meeting.mp3", "meeting.wav"):
            (tmp / name).write_bytes(b"x")
        shared = SimpleNamespace(find_binary=lambda: "/usr/bin/true", DEFAULT_MODEL="whisperkit:test")
        with mock.patch.object(mw, "load_shared", return_value=shared), \
             mock.patch.object(mw.subprocess, "run", side_effect=fake_run), redirect_stdout(io.StringIO()):
            for name in ("meeting.mp3", "meeting.wav"):
                args = mw.build_parser().parse_args([str(tmp / name), "-o", str(tmp / "out")])
                self.assertEqual(mw.process(args), 0)
        sources = sorted(json.loads(p.read_text(encoding="utf-8"))["source"]
                         for p in (tmp / "out").glob("*_macwhisper_manifest.json"))
        self.assertEqual([Path(s).name for s in sources], ["meeting.mp3", "meeting.wav"])


class MacWhisperIsolationTests(unittest.TestCase):
    """第三輪審查第 4 條：MACWHISPER_DISABLE=1 一律不可用；MACWHISPER_APP_BINARY 有設時只用它。"""

    def test_this_test_module_turns_macwhisper_off(self):
        self.assertEqual(os.environ.get("MACWHISPER_DISABLE"), "1")

    def test_availability_follows_the_two_switches(self):
        import audio_to_md_macwhisper as mw
        if mw.load_shared() is None:
            self.skipTest("沒有 video-processing-automation 技能")
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cli = tmp / "home" / ".codex" / "python-tools" / "bin" / "macwhisper-cli"
        cli.parent.mkdir(parents=True)
        cli.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        cli.chmod(0o755)
        base = {"HOME": str(tmp / "home"), "PATH": "/usr/bin:/bin"}
        with mock.patch.dict(os.environ, {**base, "MACWHISPER_DISABLE": "1", "MACWHISPER_APP_BINARY": str(cli)},
                             clear=True):
            self.assertFalse(mw.availability()[0])
        with mock.patch.dict(os.environ, {**base, "MACWHISPER_APP_BINARY": str(tmp / "missing" / "mw")}, clear=True):
            self.assertFalse(mw.availability()[0])   # HOME 裡的 macwhisper-cli 不再被找
        with mock.patch.dict(os.environ, {**base, "MACWHISPER_APP_BINARY": str(cli)}, clear=True):
            self.assertEqual(mw.availability()[:2], (True, str(cli)))


CANNED = "字幕視聴ありがとうございました。"   # 聽寫在沒人講話時常編的一句


class ProofreadCommentTests(unittest.TestCase):
    """校稿時 `<!-- 🔸 理由 -->` 會被刪掉、改寫、折成幾行或搬到行內：都不算逐字，也不能拿來補被刪掉的字。"""

    NOTE = "<!-- 🔸 聽寫常編的句子 -->"
    LINE = f"**[00:04]** 🔸{CANNED}"
    LONG = "聽寫常編的句子，回聽過那幾秒，確定原音沒有人講這一句"
    RAW = ("---\nsegments: 3\n---\n\n## ⏱ 00:00–00:12\n\n**[00:00]** 今天先講排程怎麼設定。\n\n"
           f"{NOTE}\n{LINE}\n\n**[00:08]** 最後回到一開始的問題。\n")

    def result(self, *changes) -> tuple:
        text = self.RAW
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new)
        ok, lines = proof.check(self.RAW, text)
        return ok, "\n".join(lines)

    def test_editing_the_note_changes_nothing(self):
        for name, new in (("刪掉", ""), ("改寫", f"<!-- {self.LONG} -->"), ("折成幾行", f"<!-- 🔸 聽寫常編的句子\n{self.LONG}\n-->")):
            with self.subTest(name):
                ok, said = self.result((self.NOTE + "\n", new + "\n"))
                self.assertTrue(ok, said)
                self.assertNotIn("DIFF", said)
        ok, said = self.result((f"{self.NOTE}\n{self.LINE}", f"{self.LINE} {self.NOTE}"))
        self.assertTrue(ok, said)
        self.assertNotIn("DIFF", said)

    def test_a_note_cannot_stand_in_for_deleted_words(self):
        ok, said = self.result((f"{self.NOTE}\n{self.LINE}", f"**[00:04]** <!-- 🔸 {self.LONG} -->"))
        self.assertFalse(ok, said)
        ok, said = self.result(("今天先講排程怎麼設定。", "今天。"), (self.NOTE, f"<!-- 🔸\n{self.LONG}\n-->"))
        self.assertFalse(ok, said)

    def test_a_line_wrapped_in_a_comment_is_missing(self):
        ok, said = self.result((f"{self.NOTE}\n{self.LINE}", f"<!-- 🔸 聽寫常編的句子\n{self.LINE}\n-->"))
        self.assertFalse(ok, said)
        self.assertIn("少了時間戳：00:04", said)

    def test_a_comment_opened_behind_a_line_hides_the_next_one(self):
        ok, said = self.result((self.NOTE + "\n", ""), ("排程怎麼設定。", "排程怎麼設定。 <!-- 先放著"), (self.LINE, f"{self.LINE}\n-->"))
        self.assertFalse(ok, said)
        self.assertIn("少了時間戳：00:04", said)

    def test_a_comment_in_front_of_the_timestamp_is_fine(self):
        ok, said = self.result((f"{self.NOTE}\n{self.LINE}", f"{self.NOTE} {self.LINE}"))
        self.assertTrue(ok, said)


class DoubtfulLineTests(unittest.TestCase):
    """可能是聽寫編出來的句子：判斷借 video-processing-automation 的 review_subtitle_terms.py，這裡只標記。"""

    SEGMENTS = [
        {"start": 0.0, "end": 4.0, "text": "今天先講排程怎麼設定。", "avg_logprob": -0.2, "compression_ratio": 1.1},
        {"start": 4.0, "end": 9.0, "text": CANNED, "avg_logprob": -0.2, "compression_ratio": 1.0},
        {"start": 9.0, "end": 14.0, "text": "我的電話是 0912-345-678，寫信也可以。", "avg_logprob": -1.3, "compression_ratio": 1.2},
        {"start": 14.0, "end": 20.0, "text": "接著看 Python 3.12 的 24 個步驟。", "avg_logprob": -0.2, "compression_ratio": 2.9},
        {"start": 20.0, "end": 24.0, "text": "最後回到一開始的問題。", "avg_logprob": -0.2, "compression_ratio": 1.1},
    ]

    def setUp(self):
        if not any(path.is_file() for path in split.JUDGE_CANDIDATES):
            self.skipTest("沒有 video-processing-automation 技能")
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.media = self.tmp / "talk.m4a"
        self.media.write_bytes(b"x")
        self.out = self.tmp / "out"

    def segments(self):
        return [dict(seg) for seg in self.SEGMENTS]

    def run_groq(self, segments=None, duration=24.0, extra=()):
        args = groq.build_parser().parse_args([str(self.media), "-o", str(self.out), *extra])
        reply = {"duration": duration, "segments": segments or self.segments()}
        with mock.patch.object(groq, "transcribe_groq", return_value=reply), redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(groq.process(args), 0)
        md = "".join(p.read_text(encoding="utf-8") for p in sorted(self.out.glob("*_groq_逐字稿知識庫*.md")))
        return md, json.loads((self.out / "talk_groq_manifest.json").read_text(encoding="utf-8")), buf.getvalue()

    def assert_only_canned_is_marked(self, md, line=f"**[00:04]** 🔸{CANNED}"):
        self.assertIn(f"<!-- 🔸 聽寫常編的句子 -->\n{line}\n", md)
        self.assertIn("今天先講排程怎麼設定。", md)
        self.assertNotIn("🔸今天先講", md)
        self.assertNotIn("🔸最後回到", md)

    def test_groq_marks_text_and_compression_but_not_personal_details(self):
        md, manifest, said = self.run_groq()
        self.assert_only_canned_is_marked(md)
        self.assertIn("<!-- 🔸 內容一直重複:壓縮比 2.9 -->\n**[00:14]** 🔸接著看 Python 3.12", md)
        self.assertIn("\n\n**[00:09]** 🔸我的電話是", md)     # 只有原本的把握低，上一行沒有理由
        self.assertNotIn("個資", md)
        self.assertEqual((manifest["lowconf_segments"], manifest["doubtful_segments"]), (1, 2))
        self.assertIn("🔸 低信心 1 個｜🔸 可能是聽寫編的 2 個", said)

    def test_faster_whisper_route_passes_its_compression_ratio(self):
        try:
            import audio_to_md as local
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"audio_to_md 匯入失敗：{exc}")
        info = SimpleNamespace(language="zh", duration=24.0)
        model = mock.Mock(return_value=SimpleNamespace(
            transcribe=lambda *a, **k: (iter(SimpleNamespace(**seg) for seg in self.segments()), info)))
        with mock.patch.object(local, "HAS_FW", True), mock.patch.object(local, "WhisperModel", model), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(local.process(str(self.media), str(self.out), "large-v3-turbo", "zh", "cpu", "int8", 5, 6), 0)
        md = (self.out / "talk_逐字稿知識庫.md").read_text(encoding="utf-8")
        self.assert_only_canned_is_marked(md)
        self.assertIn("<!-- 🔸 內容一直重複:壓縮比 2.9 -->", md)
        manifest = json.loads((self.out / "talk_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["lowconf_segments"], manifest["doubtful_segments"]), (1, 2))
        with mock.patch.object(local, "HAS_FW", True), mock.patch.object(local, "WhisperModel", model), \
                mock.patch.object(split, "JUDGE_CANDIDATES", ()), redirect_stdout(io.StringIO()):
            self.assertEqual(local.process(str(self.media), str(self.out), "large-v3-turbo", "zh", "cpu", "int8", 5, 6), 0)
        manifest = json.loads((self.out / "talk_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["lowconf_segments"], manifest["doubtful_segments"]), (1, None))   # 沒檢查不是零處

    def doubts_of(self, *said) -> list:
        """said 是 (說話者, 文字)；回傳每一行的理由。"""
        rows = [{"start": 5.0 * i, "end": 5.0 * i + 2, "text": text, "speaker": who} for i, (who, text) in enumerate(said)]
        split.mark_doubtful(rows, 600.0)
        return [row.get("doubts") for row in rows]

    def test_two_speakers_agreeing_is_not_a_repeat(self):
        for text in ("對啊。", "真的假的？", "我也是這樣覺得。", "Yeah, that's right."):
            with self.subTest(text):
                mark = ["重複:和 [00:00] 那一句相同"]
                self.assertEqual(self.doubts_of(("S0", text), ("S1", text)), [None, None])
                self.assertEqual(self.doubts_of(("S0", text), ("S0", text)), [None, mark])          # 同一人連講照標
                self.assertEqual(self.doubts_of((None, text), (None, text)), [None, mark])          # 沒有說話者資訊
                self.assertEqual(self.doubts_of(("S0", text), (None, text)), [None, mark])          # 只知道一邊是誰
        # 看的是被指到的那一句：B 附和之後自己又講一次，第三句照標；中間隔了別句的附和也不標
        self.assertEqual(self.doubts_of(("S0", "對啊。"), ("S1", "對啊。"), ("S1", "對啊。")),
                         [None, None, ["重複:和 [00:05] 那一句相同"]])
        self.assertEqual(self.doubts_of(("S0", "真的假的？"), ("S0", "昨天才發生的事。"), ("S1", "真的假的？")), [None] * 3)

    def test_the_same_words_passed_back_and_forth_are_marked_after_a_while(self):
        doubts = self.doubts_of(*(("S0" if i % 2 else "S1", "對啊。") for i in range(6)))
        self.assertEqual([bool(d) for d in doubts], [False, False, False, True, True, True])
        doubts = self.doubts_of(*(("S0" if i % 2 else "S1", text) for i, text in enumerate(("OK。", "ok", "Ok，", "OK", "ok。", "OK！"))))
        self.assertEqual([bool(d) for d in doubts], [False, False, False, True, True, True])

    def test_echo_only_excuses_the_repeat_and_only_when_short(self):
        long_line = "這一步要先存檔再關掉視窗。"
        self.assertEqual(self.doubts_of(("S0", long_line), ("S1", long_line)), [None, ["重複:和 [00:00] 那一句相同"]])
        self.assertEqual(self.doubts_of(("S0", "褲子褲子褲子褲子"), ("S1", "褲子褲子褲子褲子")), [["同一個詞一直重複"]] * 2)

    def test_whisperx_scaffold_leaves_agreement_unmarked(self):
        said = [("S0", "今天先講到這裡好嗎？"), ("S0", "對啊。"), ("S1", "對啊。"), ("S1", "沒問題。"), ("S1", "沒問題。")]
        words = [{"word": text, "start": 3.0 * i, "end": 3.0 * i + 2, "speaker": who} for i, (who, text) in enumerate(said)]
        raw = self.tmp / "raw.json"
        raw.write_text(json.dumps({"language": "zh", "speaker_labels": {"S0": "說話者 A", "S1": "說話者 B"},
                                   "segments": [], "words": words}), encoding="utf-8")
        self.out.mkdir()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(wx.write_scaffold(wx.build_parser().parse_args([str(self.media)]), self.media, self.out,
                                               "talk", raw, self.tmp / "s.json"), 0)
        md = (self.out / "talk_whisperx_逐字稿知識庫.md").read_text(encoding="utf-8")
        self.assertIn("\n\n**[00:06]** **說話者 B**：對啊。", md)
        self.assertIn("<!-- 🔸 重複:和 [00:09] 那一句相同 -->\n**[00:12]** 🔸**說話者 B**：沒問題。", md)
        self.assertEqual(json.loads((self.out / "talk_whisperx_manifest.json").read_text(encoding="utf-8"))["doubtful_segments"], 1)

    def test_compression_mark_stays_on_its_own_line(self):
        """零長度、時間重疊的片段：壓縮比要標在自己那一行，不能標到隔壁正常的那一行。"""
        for name, times in (("零長度", [(0, 10), (10, 10), (10, 20)]), ("重疊", [(0, 10), (12, 20), (4, 8)]),
                            ("零長度又有小數", [(0, 10), (12, 20), (29.9804, 29.9804)])):
            with self.subTest(name):
                rows = [{"start": float(start), "end": float(end), "text": text, "compression_ratio": ratio}
                        for (start, end), text, ratio in zip(times, ("正常的第一句。", "正常的第二句。", "卡住的那一句。"), (1.0, 1.0, 2.9))]
                self.assertEqual(split.mark_doubtful(rows, 40.0), 1)
                self.assertEqual([row.get("doubts") for row in rows], [None, None, ["內容一直重複:壓縮比 2.9"]])

    PROMPT = "這堂課會提到潮汐發電、離岸風機與儲能系統。"   # 字幕路線內建的提示詞裡沒有這句，要真的傳過去才抓得到

    def test_whisperx_route_judges_before_adding_speakers(self):
        rows = [*self.SEGMENTS, {"start": 24.0, "end": 28.0, "text": "提到潮汐發電、離岸風機與儲能。"}]
        words = [{"word": seg["text"], "start": seg["start"], "end": seg["end"], "speaker": "S0"} for seg in rows]
        raw = self.tmp / "raw.json"
        raw.write_text(json.dumps({"language": "zh", "speaker_labels": {"S0": "說話者 A"}, "segments": [],
                                   "words": words}), encoding="utf-8")
        args = wx.build_parser().parse_args([str(self.media), "--prompt", self.PROMPT])
        self.out.mkdir()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(wx.write_scaffold(args, self.media, self.out, "talk", raw, self.tmp / "s.json"), 0)
        md = (self.out / "talk_whisperx_逐字稿知識庫.md").read_text(encoding="utf-8")
        self.assert_only_canned_is_marked(md, f"**[00:04]** 🔸**說話者 A**：{CANNED}")
        self.assertIn("<!-- 🔸 聽寫提示詞漏進來 -->\n**[00:24]** 🔸**說話者 A**：提到潮汐", md)

    def test_macwhisper_route_marks_from_text_alone(self):
        import audio_to_md_macwhisper as mw
        srt = "\n\n".join(f"{i}\n00:00:{int(s['start']):02d},000 --> 00:00:{int(s['end']):02d},000\n{s['text']}"
                          for i, s in enumerate(self.SEGMENTS, 1))

        def fake_run(command, **kwargs):
            Path(command[command.index("--out") + 1]).write_text(srt, encoding="utf-8")
            return SimpleNamespace(returncode=0)

        args = mw.build_parser().parse_args([str(self.media), "-o", str(self.out)])
        with mock.patch.object(mw, "availability", return_value=(True, "", SimpleNamespace(), "mw")), \
                mock.patch.object(mw.subprocess, "run", side_effect=fake_run), redirect_stdout(io.StringIO()):
            self.assertEqual(mw.process(args), 0)
        self.assert_only_canned_is_marked((self.out / "talk_macwhisper_逐字稿知識庫.md").read_text(encoding="utf-8"))

    def test_leaked_prompt_and_repeats_point_at_timestamps(self):
        texts = ["今天先講排程怎麼設定。", "提到潮汐發電、離岸風機與儲能。", "這一步要先存檔再關掉。", "這一步要先存檔再關掉。",
                 "褲子褲子褲子褲子褲子。", "最後回到一開始的問題。"]
        rows = [{"start": 3000.0 + 5 * i, "end": 3004.0 + 5 * i, "text": text} for i, text in enumerate(texts)]
        md, manifest, _ = self.run_groq(rows, duration=3700.0, extra=["--prompt", self.PROMPT])   # 會拆檔，也會用 hh:mm:ss
        self.assertIn("<!-- 🔸 聽寫提示詞漏進來 -->\n**[00:50:05]** 🔸提到潮汐", md)
        self.assertIn("<!-- 🔸 重複:和 [00:50:10] 那一句相同 -->\n**[00:50:15]** 🔸這一步", md)
        self.assertIn("<!-- 🔸 同一個詞一直重複 -->\n**[00:50:20]** 🔸褲子", md)
        self.assertEqual(manifest["doubtful_segments"], 3)

    def test_ordinary_talk_is_not_marked(self):
        texts = ["大家好，歡迎收聽這一集。", "對對對，我也是這樣想。", "對啊。", "好。", "好。", "哈哈哈哈哈哈哈哈。", "慢慢來，慢慢來就好。",
                 "Python 3.12 出了。", "字幕要不要開？", "我們的字幕是自己做的。", "字幕的字級要大一點。", "謝謝。"]
        rows = [{"start": 5.0 * i, "end": 5.0 * i + 4, "text": text} for i, text in enumerate(texts)]
        self.assertEqual(split.mark_doubtful(rows, 60.0), 0)
        self.assertFalse([row for row in rows if "doubts" in row])

    def test_text_and_times_stay_and_the_proofread_check_still_passes(self):
        rows = self.segments()
        split.mark_doubtful(rows, 24.0)
        self.assertEqual([{k: v for k, v in row.items() if k != "doubts"} for row in rows], self.SEGMENTS)
        md, _, _ = self.run_groq()
        clean = re.sub(r"<!-- 🔸 .*? -->\n", "", md).replace("🔸", "").replace(CANNED, CANNED + "（查證：原音沒有這一句）")
        for proofread in (md, clean):
            ok, lines = proof.check(md, proofread, strict=True)
            self.assertTrue(ok, "\n".join(lines))
        self.assertEqual(proof.Doc(md).ts_lines, len(self.SEGMENTS))

    def test_missing_or_broken_judge_only_skips_the_marks(self):
        broken = self.tmp / "review_subtitle_terms.py"
        broken.write_text("raise RuntimeError('壞掉的判斷')\n", encoding="utf-8")
        quits = self.tmp / "quits.py"      # 對方自己 sys.exit：也不能連逐字稿一起帶走
        quits.write_text("import sys\ndef review_rows(*args):\n    sys.exit('缺少套件')\n", encoding="utf-8")
        for candidates, why in (((self.tmp / "none.py",), "找不到 video-processing-automation 技能"),
                                ((broken,), "壞掉的判斷"), ((quits,), "缺少套件")):
            before = list(sys.path), sys.dont_write_bytecode
            with self.subTest(why), mock.patch.object(split, "JUDGE_CANDIDATES", candidates):
                md, manifest, said = self.run_groq()
                self.assertEqual(said.count("略過「可能是聽寫編的」標記"), 1)
                self.assertIn(why, said)
                self.assertNotIn("可能是聽寫編的 ", said)
                self.assertIsNone(re.search(r"^<!-- 🔸", md, re.M))
                self.assertIn(f"**[00:04]** {CANNED}", md)
                self.assertIn("**[00:09]** 🔸我的電話是", md)
                self.assertIsNone(manifest["doubtful_segments"])
                self.assertEqual((sys.path, sys.dont_write_bytecode), before)

    def test_copied_install_finds_the_judge_through_the_agent_entry(self):
        """zip 與 Windows 安裝把腳本複製到家目錄下：旁邊沒有技能，要從三個 Agent 的 skills 入口找。"""
        judge = next(path for path in split.JUDGE_CANDIDATES if path.is_file())
        home, install = self.tmp / "home", self.tmp / "home" / ".audio-to-md"
        install.mkdir(parents=True)
        shutil.copy(SCRIPTS / "audio_to_md_split.py", install)
        code = ("import audio_to_md_split as s; rows = [{'start': 0.0, 'end': 4.0, 'text': '%s'}]; "
                "print('marked', s.mark_doubtful(rows, 4.0))" % CANNED)

        def run():
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONDONTWRITEBYTECODE": "1",
                   "PYTHONPATH": str(install)}
            return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8",
                                  env=env, cwd=self.tmp, check=True).stdout

        self.assertIn("略過「可能是聽寫編的」標記", run())
        for entry in (".codex/skills", ".claude/skills", ".gemini/config/skills"):
            link = home / entry
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(judge.parents[2], target_is_directory=True)
            with self.subTest(entry):
                self.assertEqual(run().strip(), "marked 1")
            link.unlink()

    def test_every_scaffold_explains_the_mark(self):
        for engine in ("local", "whisperx", "macwhisper", "groq"):
            header = split.proofread_header(engine)
            self.assertIn("`<!-- 🔸 理由 -->`", header)
            self.assertTrue(header.endswith("列給使用者。\n\n"))
            self.assertNotIn("不會出現 🔸", header)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_AUDIO_TO_MD_PY_C2CA3267C1

# audio-to-md/tests/test_context_default.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_context_default.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_context_default.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_CONTEXT_DEFAULT_PY_A03D3F4BA7'
"""本機 faster-whisper 預設不帶前一段文字（2027-01-01 起）；--carry-context 才帶；舊的 --fresh-context 照收。

不轉錄、不下載模型：faster-whisper 用假的模型取代。
"""
from __future__ import annotations

import os
from pathlib import Path
import sys
import types
import unittest
from unittest import mock
os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

import audio_to_md_auto as router  # noqa: E402
import audio_notes as notes  # noqa: E402

VIDEO = SKILL.parent / "video-processing-automation" / "scripts"


def local_module():
    """載入 audio_to_md.py；這個 Python 沒有 faster-whisper 時用空的替身模組。"""
    if "faster_whisper" not in sys.modules:
        try:
            import faster_whisper  # noqa: F401
        except ImportError:
            sys.modules["faster_whisper"] = types.SimpleNamespace(WhisperModel=object)
    import audio_to_md
    return audio_to_md


class FakeModel:
    calls: list = []

    def __init__(self, *args, **kwargs):
        pass

    def transcribe(self, media, **options):
        FakeModel.calls.append((media, options))
        return iter(()), types.SimpleNamespace(duration=1.0, language="zh")


class LocalRouteTests(unittest.TestCase):
    def setUp(self):
        self.local = local_module()
        FakeModel.calls = []

    def run_transcribe(self, **extra):
        with mock.patch.object(self.local, "WhisperModel", FakeModel), mock.patch.object(self.local, "log", lambda *a, **k: None):
            self.local.transcribe("a.wav", model_name="large-v3-turbo", lang="zh", device="cpu", compute="int8", beam=5, **extra)
        return FakeModel.calls[-1][1]

    def test_default_does_not_carry_the_previous_text(self):
        self.assertIs(self.run_transcribe()["condition_on_previous_text"], False)
        self.assertEqual(self.local.context_options(), {"condition_on_previous_text": False})

    def test_carry_context_goes_back_to_the_engine_default(self):
        self.assertNotIn("condition_on_previous_text", self.run_transcribe(carry_context=True))
        self.assertEqual(self.local.context_options(True), {})

    def test_file_that_this_python_cannot_open_is_decoded_with_ffmpeg(self):
        class Picky(FakeModel):
            def transcribe(self, media, **options):
                if isinstance(media, str):
                    raise TypeError("open() got an unexpected keyword argument 'metadata_errors'")
                return super().transcribe(media, **options)
        with mock.patch.object(self.local, "decoded_with_ffmpeg", return_value=[0.0, 0.1]), \
                mock.patch.object(self.local, "log", lambda *a, **k: None), mock.patch("sys.stderr"):
            self.local.transcribe_any(Picky(), "a.wav", beam_size=5)
        self.assertEqual(FakeModel.calls[-1][0], [0.0, 0.1])
        with self.assertRaises(TypeError):
            class Broken(FakeModel):
                def transcribe(self, media, **options):
                    raise TypeError("something else")
            self.local.transcribe_any(Broken(), "a.wav")


class RouterTests(unittest.TestCase):
    def command(self, *flags):
        args = router.build_parser().parse_args(["in.m4a", "-o", "out", *flags])
        return router.local_command(args)

    def test_default_and_old_flag_pass_nothing_and_new_flag_reaches_the_local_script(self):
        self.assertNotIn("--carry-context", self.command())
        self.assertNotIn("--carry-context", self.command("--fresh-context"))
        self.assertNotIn("--fresh-context", self.command("--fresh-context"))
        self.assertIn("--carry-context", self.command("--carry-context"))

    def test_cloud_and_whisperx_routes_are_not_touched(self):
        args = router.build_parser().parse_args(["in.m4a", "-o", "out", "--carry-context"])
        for command in (router.groq_command(args), router.whisperx_command(args)):
            self.assertNotIn("--carry-context", command)
            self.assertNotIn("--fresh-context", command)

    def test_local_script_accepts_both_flags(self):
        source = (SKILL / "scripts" / "audio_to_md.py").read_text(encoding="utf-8")
        self.assertIn('"--carry-context"', source)
        self.assertIn('"--fresh-context"', source)

    def test_notes_entry_hands_the_flag_to_the_router(self):
        import tempfile
        with tempfile.TemporaryDirectory() as desk:
            desk = Path(desk)
            fake = desk / "router.py"
            fake.write_text("import sys\nfrom pathlib import Path\na = sys.argv[1:]\nout = Path(a[a.index('-o') + 1])\n"
                            "(out / 'seen.txt').write_text(' '.join(a[3:]), encoding='utf-8')\n"
                            "(out / (Path(a[0]).stem + '_逐字稿知識庫.md')).write_text('**[00:01]** 買牛奶\\n', encoding='utf-8')\n", encoding="utf-8")
            media = desk / "m.m4a"
            media.write_bytes(b"x")
            notes.transcribe(media, desk / "o", ["--local-only", "--carry-context"], fake)
            self.assertEqual((desk / "o" / "seen.txt").read_text(encoding="utf-8"), "--local-only --carry-context")


@unittest.skipUnless(VIDEO.is_dir(), "旁邊沒有 video-processing-automation")
class SharedScriptTests(unittest.TestCase):
    def test_the_shared_local_script_has_the_same_default(self):
        source = (VIDEO / "transcribe_local.py").read_text(encoding="utf-8")
        self.assertIn('return {} if carry_context else {"condition_on_previous_text": False}', source)
        self.assertIn('"--carry-context"', source)
        self.assertIn('"--fresh-context"', source)
        groq = (VIDEO / "transcribe_groq.py").read_text(encoding="utf-8")
        self.assertNotIn("carry", groq)
        self.assertNotIn("condition_on_previous_text", groq)


class DocumentTests(unittest.TestCase):
    def test_documents_describe_the_new_default_with_the_numbers(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("--carry-context", skill)
        self.assertIn("現在預設不帶", skill)
        if VIDEO.is_dir():
            text = (VIDEO.parent / "references" / "audio-subtitle.md").read_text(encoding="utf-8")
            for word in ("2027-01-01", "91 個字", "22 次全錯", "錯 7 次", "各跑一次", "--carry-context", "WhisperX", "已被實測二取代"):
                self.assertIn(word, text)


class SkeletonTests(unittest.TestCase):
    def test_rule_text_has_no_line_that_looks_like_a_section_heading(self):
        import tempfile
        with tempfile.TemporaryDirectory() as desk:
            source = Path(desk) / "t_逐字稿知識庫.md"
            source.write_text("**[00:01]** 一句\n", encoding="utf-8")
            text = notes.highlights_text("t", [source], 1, [], "")
            self.assertEqual(text.count("## 更正"), 1, "「## 更正」只能出現在真正的節標題")
            self.assertEqual(text.count("## 主題："), 1)
            for line in text.splitlines():
                if line.startswith(">"):
                    self.assertNotIn("## ", line)
            memo = notes.memo_text("t", [source], [("00:01", "一句")], [], "")
            self.assertEqual(memo.count("## 待辦"), 1)

    def test_simplified_lines_are_counted_when_opencc_is_there(self):
        count = notes.simplified_lines(["录制者姓名", "這一行是繁體"])
        self.assertIn(count, (0, 1))                                      # 沒有 OpenCC 的 Python 回 0，不猜
        try:
            import opencc  # noqa: F401
        except ImportError:
            return
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_CONTEXT_DEFAULT_PY_A03D3F4BA7

# audio-to-md/tests/test_fix7.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_fix7.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_fix7.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_FIX7_PY_F18D0ACC22'
#!/usr/bin/env python3
"""第三輪複驗（2027-01-02）的修正：A1 內文提到的來源檔名不拆開；B6 逐字稿裡落單的 ``` 不把後面的小節藏起來。"""
import importlib.util
import os
import sys
import unittest
from pathlib import Path

os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audio_notes.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("audio_notes_fix7", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

BODY = "<p>我們用 AI 做圖，共 3 堂課，第 3 章的內容很多。</p>" * 12

NOTE = ("---\ntype: voice-memo\n---\n# 會議3逐字稿｜語音備忘\n\n## 摘要\n\n來源是 會議3.m4a 與 錄音001.wav，另存 素材/第3週/圖1.png。\n\n"
        "## 原始逐字稿\n\n我用GPT寫了3次\n```\n還是逐字稿用AI\n\n## 後記\n\n自己寫的用AI做圖\n")


class Notes(unittest.TestCase):
    def test_file_names_in_the_body_are_left_alone(self):
        clean = NOTE.replace("自己寫的用AI做圖", "自己寫的")
        self.assertEqual(mod.missing_spaces(clean), [])
        self.assertEqual(mod.fix_spaces(clean), (clean, 0))

    def test_a_lone_fence_in_the_transcript_does_not_hide_what_follows(self):
        self.assertEqual(mod.missing_spaces(NOTE), ["自己寫的用AI做圖"])
        fixed, count = mod.fix_spaces(NOTE)
        self.assertEqual(count, 2)
        self.assertIn("自己寫的用 AI 做圖", fixed)
        self.assertIn("我用GPT寫了3次\n```\n還是逐字稿用AI", fixed, "照抄來源的那一節不動")


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_FIX7_PY_F18D0ACC22

# audio-to-md/tests/test_notes_spacing.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_notes_spacing.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_notes_spacing.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_NOTES_SPACING_PY_912A83FF4B'
"""audio_notes.py check 的中英文空白：沒補就 FAIL；--fix-spacing 會補；照抄來源的兩節（含底下的小標題）不看也不補。"""

from __future__ import annotations

import os
import sys
import unittest

os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper

import test_audio_notes as base

notes = base.notes


def hits(sentence):
    return notes.missing_spaces(f"---\ntype: voice-memo\nsources: [\"a1b2逐字稿.md\"]\n---\n# 備忘\n\n## 待辦\n\n- [ ] {sentence}\n")


class SpacingUnit(unittest.TestCase):
    def test_reports_all_four_directions(self):
        for sentence in ("把檔案傳到Notion", "打開 Notion的資料庫", "買3 瓶牛奶", "買 3瓶牛奶", "用**Notion**整理"):
            self.assertEqual(len(hits(sentence)), 1, sentence)

    def test_not_reported(self):
        for sentence in ("把檔案傳到 Notion，買 3 瓶牛奶（期限：明天 15:00 前）", "印 A4、轉 MP4、1080p。", "先講工具 [21:00]",
                         "他說「用GPT改3次」", "聽到〔？Call Desk的設定〕", "檔案是meeting_01.m4a那個", "執行`ffmpeg -i a.mp4`後",
                         "見https://example.com/x的說明", "放在100_Todo/drafts/裡", "官網是example.com那個"):
            self.assertEqual(hits(sentence), [], sentence)

    def test_dates_full_width_and_speaker_codes_are_reported_as_written(self):
        self.assertEqual(hits("期限是3/31前"), ["期限是3/31前"])
        self.assertEqual(hits("買３瓶牛奶"), ["買３瓶牛奶"])
        self.assertEqual(hits("講者A說要改期"), ["講者A說要改期"])   # 自己寫的摘要裡，說話者代碼照樣要補成「講者 A」

    def test_copied_sections_and_front_matter_are_skipped(self):
        note = ("---\ntype: highlights\nnote: 共3段\n---\n## 主題：工具\n\n- 先講工具 [00:01]\n\n"
                "## 聽錯詞表命中\n\n- 第3行Call Desk\n\n## 原始逐字稿\n\n**[00:01]** 我用GPT寫了3次\n")
        self.assertEqual(notes.missing_spaces(note), [])

    def test_subheadings_under_a_copied_section_are_skipped_too(self):  # F17
        self.assertEqual(notes.missing_spaces("## 原始逐字稿\n\n### meeting_01.md\n\n**[00:01]** 我用GPT寫了3次"), [])
        self.assertEqual(notes.missing_spaces("# 原始逐字稿\n\n## 片段\n\n我用GPT寫了3次\n\n### 更小的\n\n第3段"), [])
        note = ("## 待辦\n\n- [ ] 買3瓶牛奶\n\n## 聽錯詞表命中\n\n### 第1份\n\n- 第3行Call Desk\n\n"
                "## 原始逐字稿\n\n### meeting_01.md\n\n我用GPT寫了3次\n\n```\n## 這不是標題\n```\n\n#### 更小\n\n第3段\n\n## 後記\n\n共2份檔案\n")
        self.assertEqual(notes.missing_spaces(note), ["買3瓶牛奶", "共2份檔案"])   # 同層的下一節又開始看

    def test_fix_leaves_yaml_copied_sections_and_quotes_alone(self):
        note = ("\ufeff---\ntype: voice-memo\nnote: 共3段\n---\n# 備忘\n\n## 待辦\n\n- [ ] 把報價單傳到Notion，買3瓶；他說「用GPT改3次」，"
                "聽到〔？Call Desk的設定〕，檔案是meeting_01.m4a那個\n\n## 原始逐字稿\n\n### meeting_01.md\n\n**[00:01]** 我用GPT寫了3次\n")
        fixed, added = notes.fix_spaces(note)
        self.assertEqual(added, 3)
        self.assertEqual(fixed, note.replace("傳到Notion，買3瓶", "傳到 Notion，買 3 瓶"))
        self.assertEqual(notes.missing_spaces(fixed), [])


class SpacingInCheck(base.MemoTests):
    GAP = "- [ ] 把報價單傳到Notion（期限：明天 15:00 前）"

    def test_missing_space_fails_the_check(self):
        note = self.make()
        self.fill(note, todo=self.GAP)
        code, out, _ = base.run("check", note)
        self.assertEqual((code, out.strip().splitlines()[-1]), (1, "RESULT=FAIL"), out)
        self.assertIn("FAIL  中文和英文、數字之間沒有半形空白 1 處", out)
        self.assertIn("傳到Notion", out)
        self.assertIn("--fix-spacing", out)

    def test_fix_spacing_rewrites_the_note_and_nothing_else(self):
        note = self.make()
        self.fill(note, todo=self.GAP)
        before = note.read_bytes()
        code, out, _ = base.run("check", note, "--fix-spacing")
        self.assertEqual((code, out.strip().splitlines()[-1]), (0, "RESULT=PASS"), out)
        self.assertIn("--fix-spacing：補了 1 處半形空白，已寫回筆記", out)
        self.assertEqual(note.read_bytes(), before.replace("傳到Notion".encode(), "傳到 Notion".encode()))
        code, out, _ = base.run("check", note, "--fix-spacing")
        self.assertEqual(code, 0, out)
        self.assertIn("補了 0 處半形空白，筆記沒有改", out)

    def test_the_transcript_section_is_never_fixed(self):
        self.transcript = self.put("memo_逐字稿知識庫.md", base.SCAFFOLD.replace("打開 call desk 看一下排程", "打開call desk看3次排程"))
        note = self.make()
        self.fill(note, todo=self.GAP)
        before = note.read_text(encoding="utf-8")
        self.assertIn("打開call desk看3次排程", before)
        code, out, _ = base.run("check", note, "--fix-spacing")
        self.assertEqual(code, 0, out)
        self.assertEqual(note.read_text(encoding="utf-8"), before.replace("傳到Notion", "傳到 Notion"))

    def test_allow_needs_a_reason(self):
        note = self.make()
        self.fill(note, todo="- [ ] 準備 iPhone15發表會的筆記（期限：明天 15:00 前）")
        self.assertEqual(base.run("check", note)[0], 1)
        code, out, _ = base.run("check", note, "--allow-spacing", "iPhone15發表會", "")
        self.assertEqual(code, 1)
        self.assertIn("放行理由是空的", out)
        self.assertIn("半形空白 1 處", out)
        code, out, _ = base.run("check", note, "--allow-spacing", "iPhone15發表會", "活動的正式名稱")
        self.assertEqual((code, out.strip().splitlines()[-1]), (0, "RESULT=PASS"), out)
        self.assertRegex(out, r"中英緊貼照原樣放行：「iPhone15發表會」（理由：活動的正式名稱）：放行 1 處（第 \d+ 行）")

    def test_the_title_taken_from_the_file_name_is_the_user_s_own_words(self):
        """複驗 N4：來源檔名是「會議3逐字稿.md」時，程式自己產生的大標題被擋，--fix-spacing 還會改它。"""
        self.transcript = self.put("會議3逐字稿.md", base.SCAFFOLD)
        self.assertEqual(base.run("memo", self.transcript)[0], 0)
        note = next(self.dir.glob("會議3*語音備忘.md"))
        self.fill(note, todo="- [ ] 把報價單傳到Notion（期限：明天 15:00 前）")
        title = next(line for line in note.read_text(encoding="utf-8").splitlines() if line.startswith("# "))
        self.assertIn("會議3", title)
        code, out, _ = base.run("check", note)
        self.assertIn("半形空白 1 處：「把報價單傳到Notion」", out)
        code, out, _ = base.run("check", note, "--fix-spacing")
        self.assertEqual((code, out.strip().splitlines()[-1]), (0, "RESULT=PASS"), out)
        self.assertIn("補了 1 處半形空白", out)
        self.assertIn(title, note.read_text(encoding="utf-8").splitlines())

    def test_an_allowance_must_hold_a_gap_and_says_what_it_let_through(self):
        """複驗 N3。"""
        note = self.make()
        self.fill(note, todo="- [ ] 先用AI整理，AI很快，共13頁")
        code, out, _ = base.run("check", note, "--allow-spacing", "AI", "縮寫")
        self.assertEqual(code, 1)
        self.assertIn("「AI」太短", out)
        self.assertIn("半形空白 3 處", out)
        code, out, _ = base.run("check", note, "--allow-spacing", "先用AI整", "講者的說法", "--allow-spacing", "第9章", "沒有這一段")
        self.assertRegex(out, r"「先用AI整」（理由：講者的說法）：放行 1 處（第 \d+ 行）")
        self.assertIn("「第9章」（理由：沒有這一段）：沒有對到任何一處", out)
        self.assertIn("半形空白 2 處", out)

    def test_a_refused_allowance_stops_the_fix(self):
        note = self.make()
        self.fill(note, todo="- [ ] 先用AI整理")
        before = note.read_bytes()
        code, out, _ = base.run("check", note, "--fix-spacing", "--allow-spacing", "AI", "縮寫")
        self.assertEqual(code, 1)
        self.assertIn("--fix-spacing 沒有執行", out)
        self.assertEqual(note.read_bytes(), before, "想留的那一段不能被補上空白")

    def test_a_lone_fence_hides_nothing_and_is_pointed_out(self):
        """複驗 N6。"""
        note = self.make()
        self.fill(note, todo="- [ ] 第一件用AI\n```\n- [ ] 第二件用AI做圖")
        code, out, _ = base.run("check", note)
        self.assertIn("半形空白 2 處", out)
        self.assertRegex(out, r"WARN  第 \d+ 行的 ``` 沒有成對")

    def test_spaced_note_has_no_spacing_warning(self):
        note = self.make()
        self.fill(note, todo="- [ ] 把報價單傳到 Notion（期限：明天 15:00 前）")
        self.assertNotIn("半形空白", base.run("check", note)[1])


class Round2Unit(unittest.TestCase):
    def test_links_tags_and_paths_with_chinese_are_left_alone(self):
        """複驗 N1。"""
        sentence = ("看 <https://example.com/第3章> 與 ![圖](../素材/第3週/)，筆記在 [[第3章筆記]]，標籤 #第3週 ，"
                    "檔案 ~/Documents/第3章/a.txt ，網站 www.example.com/第3章 ，買3瓶")
        self.assertEqual(hits(sentence), ["買3瓶"])
        note = f"---\ntype: voice-memo\n---\n# 備忘\n\n- [ ] {sentence}\n"
        self.assertEqual(notes.fix_spaces(note)[0], note.replace("買3瓶", "買 3 瓶"))

    def test_ordinary_words_with_a_slash_or_a_dot_are_still_reported(self):
        """複驗 N5，以及上一輪修好的 AI/ML、3/31。"""
        for sentence in ("用AI/ML工具", "期限是3/31止", "1.AI工具很好用", "Mr.Wang說好", "用pull/push模式", "排名#1的工具",
                         "用[Notion](https://example.com)整理", "我們用AI寫.NET程式"):
            self.assertTrue(hits(sentence), sentence)

    def test_only_the_first_title_is_left_alone(self):
        note = "---\ntype: voice-memo\n---\n# 會議3逐字稿｜語音備忘\n\n# 第2個大標題\n\n## 第3節\n"
        self.assertEqual(notes.missing_spaces(note), ["第2個大標題", "第3節"])

    def test_a_fence_inside_the_copied_transcript_does_not_pair_with_one_outside(self):
        note = ("---\ntype: voice-memo\n---\n# 備忘\n\n## 待辦\n\n- [ ] 買3瓶\n\n## 原始逐字稿\n\n```\n我用GPT寫了3次\n")
        self.assertEqual(notes.missing_spaces(note), ["買3瓶"])
        self.assertEqual(notes.spacing_lone_fence(notes._spacing_view(note)), 0)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_NOTES_SPACING_PY_912A83FF4B

# audio-to-md/tests/test_spacing_core.py
mkdir -p "$(dirname "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_spacing_core.py")"
cat > "{{SYNC_ROOT}}/skills/audio-to-md/tests/test_spacing_core.py" <<'AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_SPACING_CORE_PY_CD0A062751'
#!/usr/bin/env python3
"""中英空白共用核心：和其他技能同一張案例表、同一段核心（用雜湊核對）、長而沒有空白的輸入不會卡住。

這個檔由同一份樣板產生，每個帶 spacing-core 的技能各有一份；案例表或核心要改時，每一份一起改。
"""
import os; os.environ["MACWHISPER_DISABLE"] = "1"   # 測試永遠碰不到真的 MacWhisper
import hashlib
import importlib.util
import json
import sys
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audio_notes.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPT.parent))
_spec = importlib.util.spec_from_file_location("spacing_core_under_test_audio_to_md", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mod
_spec.loader.exec_module(mod)

TEXT_CORE_SHA256 = "1b5c10573b10f9582c5a576b1ea31532f7fccfc85e58bdafefb91d4e1ac786a3"
HTML_CORE_SHA256 = "95d35d83d0ab067674bfcb09ef1e1f8f10c85c4505a212fd6e8e4c2c4fcd019b"
HAS_HTML = False
# [輸入, 該列出的片段, 補好空白的結果]
TEXT_CASES = json.loads(r'''[
[
"我們用AI做圖",
[
"我們用AI做圖"
],
"我們用 AI 做圖"
],
[
"Claude很好用",
[
"Claude很好用"
],
"Claude 很好用"
],
[
"第3章",
[
"第3章"
],
"第 3 章"
],
[
"共3堂課",
[
"共3堂課"
],
"共 3 堂課"
],
[
"我們用 AI 做圖，第 3 章",
[],
"我們用 AI 做圖，第 3 章"
],
[
"用3D列印",
[
"用3D列印"
],
"用 3D 列印"
],
[
"買A4紙",
[
"買A4紙"
],
"買 A4 紙"
],
[
"看1080p影片",
[
"看1080p影片"
],
"看 1080p 影片"
],
[
"これはAIです",
[],
"これはAIです"
],
[
"報名到3/31止，1/15開課，24/7客服",
[
"報名到3/31止",
"1/15開課",
"24/7客服"
],
"報名到 3/31 止，1/15 開課，24/7 客服"
],
[
"有3/4的人用AI/ML工具",
[
"有3/4的人用AI",
"/ML工具"
],
"有 3/4 的人用 AI/ML 工具"
],
[
"2027/1/2開課",
[
"27/1/2開課"
],
"2027/1/2 開課"
],
[
"下午3:30開始",
[
"下午3",
"30開始"
],
"下午 3:30 開始"
],
[
"時速60km/h的車",
[
"時速60km/h的"
],
"時速 60km/h 的車"
],
[
"#AI工具用AI做圖第3章都沒空白",
[],
"#AI工具用AI做圖第3章都沒空白"
],
[
"#AI工具 很好用",
[],
"#AI工具 很好用"
],
[
"排名#1的AI工具用AI做圖",
[
"排名#1的AI工具用AI做"
],
"排名#1 的 AI 工具用 AI 做圖"
],
[
"追蹤@arry老師用AI",
[
"老師用AI"
],
"追蹤@arry老師用 AI"
],
[
"原價$3000的AI課，早鳥$2000起",
[
"價$3000的AI課",
"鳥$2000起"
],
"原價$3000 的 AI 課，早鳥$2000 起"
],
[
"$x^2+1$是算式",
[],
"$x^2+1$是算式"
],
[
"用\\(x_1\\)算",
[],
"用\\(x_1\\)算"
],
[
"請到example.com報名",
[],
"請到example.com報名"
],
[
"請到www.example.com報名",
[],
"請到www.example.com報名"
],
[
"到https://example.com/a?b=1報名",
[],
"到https://example.com/a?b=1報名"
],
[
"寄到amy@example.com就好",
[],
"寄到amy@example.com就好"
],
[
"放在scripts/run.py裡面",
[],
"放在scripts/run.py裡面"
],
[
"放在drive/quotes/底下",
[],
"放在drive/quotes/底下"
],
[
"放在~/Documents/a.txt裡",
[],
"放在~/Documents/a.txt裡"
],
[
"在knowledge/REPOS裡",
[
"在knowledge",
"/REPOS裡"
],
"在 knowledge/REPOS 裡"
],
[
"看report.md裡",
[],
"看report.md裡"
],
[
"看報告v2.md裡",
[],
"看報告v2.md裡"
],
[
"放在第3章.md裡",
[],
"放在第3章.md裡"
],
[
"在.env裡",
[],
"在.env裡"
],
[
"用Node.js寫",
[],
"用Node.js寫"
],
[
"他說「用AI做圖」很快",
[],
"他說「用AI做圖」很快"
],
[
"他說『用AI做圖』很快",
[],
"他說『用AI做圖』很快"
],
[
"他說\"用AI做圖\"很快",
[
"他說\"用AI做圖\"很快"
],
"他說\"用 AI 做圖\"很快"
],
[
"他說“用AI做圖”很快",
[
"他說“用AI做圖”很快"
],
"他說“用 AI 做圖”很快"
],
[
"用**Zoom**上課",
[
"用**Zoom**上"
],
"用 **Zoom** 上課"
],
[
"先用**GTD**整理",
[
"先用**GTD**整"
],
"先用 **GTD** 整理"
],
[
"`用AI`做圖",
[],
"`用AI`做圖"
],
[
"{{name}}好，{title}好",
[],
"{{name}}好，{title}好"
],
[
"〔？用AI〕聽不清",
[],
"〔？用AI〕聽不清"
],
[
"<!-- 用AI -->好",
[],
"<!-- 用AI -->好"
],
[
"> 對方說用AI做圖\n我回用AI做圖",
[
"我回用AI做圖"
],
"> 對方說用AI做圖\n我回用 AI 做圖"
],
[
"```\n用AI\n```\n外面用AI",
[
"外面用AI"
],
"```\n用AI\n```\n外面用 AI"
],
[
"費用是１，２００元",
[
"費用是１",
"２００元"
],
"費用是 １，２００ 元"
],
[
"我們用ＡＩ做圖",
[
"我們用ＡＩ做圖"
],
"我們用 ＡＩ 做圖"
],
[
"第３章",
[
"第３章"
],
"第 ３ 章"
],
[
"我們用\nAI做圖",
[
"AI做圖"
],
"我們用\nAI 做圖"
],
[
"第一行\n第二行用AI",
[
"第二行用AI"
],
"第一行\n第二行用 AI"
],
[
"<https://example.com/第3章>",
[],
"<https://example.com/第3章>"
],
[
"看 https://example.com/第3章 的說明",
[],
"看 https://example.com/第3章 的說明"
],
[
"(https://example.com/a)用AI",
[
"用AI"
],
"(https://example.com/a)用 AI"
],
[
"https://zh.example.org/wiki/AI_(第3版)",
[],
"https://zh.example.org/wiki/AI_(第3版)"
],
[
"www.example.com/第3章",
[],
"www.example.com/第3章"
],
[
"example.com/第3章",
[],
"example.com/第3章"
],
[
"![圖](../素材/第3週/)",
[],
"![圖](../素材/第3週/)"
],
[
"[說明](第3章/筆記.md)",
[],
"[說明](第3章/筆記.md)"
],
[
"[[第3章筆記]]",
[],
"[[第3章筆記]]"
],
[
"[[筆記#第3節|看這裡]]",
[],
"[[筆記#第3節|看這裡]]"
],
[
"#第3週",
[],
"#第3週"
],
[
"#AI工具 很好用，用AI做圖",
[
"用AI做圖"
],
"#AI工具 很好用，用 AI 做圖"
],
[
"加上#AI標籤",
[],
"加上#AI標籤"
],
[
"看#第3週的筆記 ，用AI",
[
"用AI"
],
"看#第3週的筆記 ，用 AI"
],
[
"請 @王小明3號 看",
[],
"請 @王小明3號 看"
],
[
"C#很好用，寄 a@b.com用AI",
[
"用AI"
],
"C#很好用，寄 a@b.com用 AI"
],
[
"色碼#4AB897很亮，#E27F2E也亮",
[],
"色碼#4AB897很亮，#E27F2E也亮"
],
[
"排名#123的工具",
[
"排名#123的工具"
],
"排名#123 的工具"
],
[
"~/Documents/第3章/a.txt",
[],
"~/Documents/第3章/a.txt"
],
[
"請看 ./第3章/筆記 這份",
[],
"請看 ./第3章/筆記 這份"
],
[
"../素材/第3週/",
[],
"../素材/第3週/"
],
[
"看 /素材/第3週/ 裡",
[],
"看 /素材/第3週/ 裡"
],
[
"scripts/第3章/run.py裡",
[],
"scripts/第3章/run.py裡"
],
[
"docs/第3章.md裡面",
[],
"docs/第3章.md裡面"
],
[
"放在drive/quotes/底下用AI",
[
"底下用AI"
],
"放在drive/quotes/底下用 AI"
],
[
"在/usr/local/第3章/裡用AI",
[
"裡用AI"
],
"在/usr/local/第3章/裡用 AI"
],
[
"看<span title=\"第3章\">這裡</span>用AI",
[
"用AI"
],
"看<span title=\"第3章\">這裡</span>用 AI"
],
[
"A / B測試",
[
"B測試"
],
"A / B 測試"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"1.AI工具很好用",
[
"1.AI工具很好用"
],
"1.AI 工具很好用"
],
[
"2.GPT很強",
[
"2.GPT很強"
],
"2.GPT 很強"
],
[
"Mr.Wang說好",
[
"r.Wang說好"
],
"Mr.Wang 說好"
],
[
"用pull/push模式",
[
"用pull/push模"
],
"用 pull/push 模式"
],
[
"用input/output裝置",
[
"用input/output裝"
],
"用 input/output 裝置"
],
[
"排名#1的工具",
[
"排名#1的工具"
],
"排名#1 的工具"
],
[
"用[Claude](https://claude.ai)做圖",
[
"用[Claude"
],
"用 [Claude](https://claude.ai) 做圖"
],
[
"用**[Claude](https://claude.ai)**做圖",
[
"用**[Claude"
],
"用 **[Claude](https://claude.ai)** 做圖"
],
[
"參考[1]的做法",
[],
"參考[1]的做法"
],
[
"我們公司用AI寫.NET程式",
[
"我們公司用AI寫.NET程"
],
"我們公司用 AI 寫.NET 程式"
],
[
"vs.AI的差別",
[
"vs.AI的差別"
],
"vs.AI 的差別"
],
[
"讀README.MD裡",
[],
"讀README.MD裡"
],
[
"第一段用AI\n```\n第二段用AI做圖",
[
"第一段用AI",
"第二段用AI做圖"
],
"第一段用 AI\n```\n第二段用 AI 做圖"
],
[
"```\n用AI\n```\n中間用AI\n```\n後面用AI",
[
"中間用AI",
"後面用AI"
],
"```\n用AI\n```\n中間用 AI\n```\n後面用 AI"
],
[
"開啟 圖3.png 看",
[],
"開啟 圖3.png 看"
],
[
"附件2.pdf請查收",
[],
"附件2.pdf請查收"
],
[
"會議3.m4a",
[],
"會議3.m4a"
],
[
"錄音001.wav",
[],
"錄音001.wav"
],
[
"報告2027.pdf",
[],
"報告2027.pdf"
],
[
"表1.csv",
[],
"表1.csv"
],
[
"照片3.JPG在這",
[],
"照片3.JPG在這"
],
[
"放在 素材/第3週/圖1.png 這裡",
[],
"放在 素材/第3週/圖1.png 這裡"
],
[
"素材/第3週/img/圖1.png",
[],
"素材/第3週/img/圖1.png"
],
[
"第3章/",
[],
"第3章/"
],
[
"素材/第3週/ 裡面",
[],
"素材/第3週/ 裡面"
],
[
"花3/4的時間讀圖3.png",
[
"花3/4的時間讀"
],
"花 3/4 的時間讀圖3.png"
],
[
"用AI/ML工具看表1.csv",
[
"用AI/ML工具"
],
"用 AI/ML 工具看表1.csv"
],
[
"第1.AI工具",
[
"第1.AI工具"
],
"第 1.AI 工具"
],
[
"步驟1.open設定",
[
"步驟1.open設"
],
"步驟 1.open 設定"
],
[
"1.mp4是影片",
[
"1.mp4是影片"
],
"1.mp4 是影片"
],
[
"共3.5小時",
[
"共3.5小時"
],
"共 3.5 小時"
],
[
"版本1.2.3已發布",
[
"版本1.2.3已發"
],
"版本 1.2.3 已發布"
],
[
"素材/第3週",
[
"素材/第3週"
],
"素材/第 3 週"
],
[
"和/或3天",
[
"和/或3天"
],
"和/或 3 天"
],
[
"@帳號看更多AI工具",
[
"@帳號看更多AI工具"
],
"@帳號看更多 AI 工具"
],
[
"追蹤 @arry看更多AI工具",
[
"看更多AI工具"
],
"追蹤 @arry看更多 AI 工具"
],
[
"請 @王小明3號 看第3章",
[
"看第3章"
],
"請 @王小明3號 看第 3 章"
],
[
"@org/repo用AI",
[
"用AI"
],
"@org/repo用 AI"
],
[
"網址是https://example.com我們來看第3章",
[
"我們來看第3章"
],
"網址是https://example.com我們來看第 3 章"
],
[
"到www.example.com報名第3梯",
[
"報名第3梯"
],
"到www.example.com報名第 3 梯"
],
[
"網址是https://example.com/我們來看第3章",
[],
"網址是https://example.com/我們來看第3章"
],
[
"步驟[a](打開Claude)做圖用AI",
[
"步驟[a](打開",
"de)做圖用AI"
],
"步驟 [a](打開Claude) 做圖用 AI"
]
]''')
# [輸入, [[行號, 片段]], 補好空白的結果, 沒關上的略過元素]
HTML_CASES = json.loads(r'''[]''')
# 長而沒有空白的輸入：以前會平方級變慢的樣式
LONG_TEXT = ["a", "中", "a.", "_", "{", "\\(", "中a", "「", "$", "#a", "a@", "中.md", "a*中", "/",
             "[a](", " #中a", "../中a/", "www.a(中", "[中](a)b", "\n```"]
LONG_HTML = ["<a ", "<a \"", "<li>x", "<b>", "<", "&#x41;", "<p class=\"a b\" data-x>中a",
             "<span class=\"n\">1</span>中", "<b>中</b>a"]
LIMITS = ((50_000, 0.2), (2_000_000, 2.0))
# 這個技能自己的入口（整支檢查實際會呼叫的那一個）也要一樣快
ENTRIES = {"missing_spaces": (mod.missing_spaces, "## 待辦\\n{}"), "fix_spaces": (mod.fix_spaces, "## 待辦\\n{}")}


def block(name):
    source = SCRIPT.read_text(encoding="utf-8")
    begin, end = f"# ==== spacing-core:{name} begin ====", f"# ==== spacing-core:{name} end ===="
    return source[source.index(begin):source.index(end) + len(end)]


def fastest(call, arg, limit, tries=3):
    """用掉的處理器時間（不受同時在跑的其他測試影響）；第一次就在限制內就不重跑。"""
    best = None
    for _ in range(tries):
        started = time.process_time()
        call(arg)
        spent = time.process_time() - started
        best = spent if best is None else min(best, spent)
        if best < limit:
            break
    return best


class SameCore(unittest.TestCase):
    def test_the_text_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("text").encode("utf-8")).hexdigest(), TEXT_CORE_SHA256,
                         "spacing-core:text 和其他技能不同了；要改就每一份一起改，並更新每一份測試的雜湊")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_the_html_core_is_the_shared_one(self):
        self.assertEqual(hashlib.sha256(block("html").encode("utf-8")).hexdigest(), HTML_CORE_SHA256)


class SameAnswers(unittest.TestCase):
    def test_text_cases(self):
        for text, pieces, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], pieces)
                self.assertEqual(mod.spacing_fix(text)[0], fixed)
                self.assertEqual(mod.spacing_gaps(fixed), [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), text.replace(" ", ""), "只能多出半形空白")

    def test_the_fix_count_is_the_number_of_spaces_added(self):
        for text, _, fixed in TEXT_CASES:
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_fix(text)[1], len(fixed) - len(text))

    def test_full_width_pieces_are_quoted_as_written(self):
        self.assertEqual([piece for _, piece in mod.spacing_gaps("共３堂ＡＩ課")], ["共３堂ＡＩ課"])

    def test_the_offset_is_where_the_gap_is(self):
        text = "第一行沒事\n第二行沒事\n第三行有第3章"
        offsets = [offset for offset, _ in mod.spacing_gaps(text)]
        self.assertEqual(mod.spacing_lines(text, offsets), [3])

    def test_an_allowed_piece_is_left_alone(self):
        text = "我們用AI做圖，第3章"
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text, (), ["用AI做"])], ["第3章"])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI做"])[0], "我們用AI做圖，第 3 章")

    def test_an_allowance_needs_a_piece_and_a_reason(self):
        fine, wrong = mod.spacing_allowances([("iPhone15發表會", "活動正式名稱"), ("用AI", ""), ("用AI", "  "), ("", "理由")])
        self.assertEqual(fine, ["iPhone15發表會"])
        self.assertEqual(len(wrong), 3)

    def test_a_piece_with_no_gap_of_its_own_is_not_an_allowance(self):
        fine, wrong = mod.spacing_allowances([("AI", "英文縮寫照寫"), ("3", "數字照原樣"), ("用AI", "使用者的原話")])
        self.assertEqual(fine, ["用AI"])
        self.assertEqual(len(wrong), 2)
        self.assertIn("太短", wrong[0])

    def test_an_allowance_reason_has_to_say_something(self):
        # A3：理由至少 4 個字，佔位詞不算
        for reason in ("x", "ok", "TODO", "n/a", "N/A", "同上", "asdf", "待補", "TODO: 之後補", "品名", "aaaa", "。。。。", "ＯＫ"):
            with self.subTest(reason=reason):
                self.assertTrue(mod.spacing_reason_gap(reason))
                fine, wrong = mod.spacing_allowances([("iPhone15發表會", reason)])
                self.assertEqual((fine, len(wrong)), ([], 1))
        for reason in ("產品正式名稱", "brand name", "使用者的原話", "客戶指定寫法"):
            with self.subTest(reason=reason):
                self.assertEqual(mod.spacing_reason_gap(reason), "")

    def test_an_allowed_piece_does_not_reach_into_a_longer_word(self):
        # B9：放行「3堂」不連「13堂」一起放
        self.assertEqual(mod.spacing_fix("3堂和13堂共3堂", (), ["3堂"])[0], "3堂和 13 堂共 3堂")
        self.assertEqual(mod.spacing_fix("我們用AI做圖用AIX", (), ["用AI"])[0], "我們用AI 做圖用 AIX")

    def test_a_chinese_name_with_a_number_is_still_a_file_name(self):
        # A1：圖3.png 不拆開、不報；1.AI 這種編號照報
        for text in ("開啟 圖3.png 看", "附件2.pdf請查收", "會議3.m4a", "錄音001.wav", "放在 素材/第3週/圖1.png 這裡", "報告v2.md", "第3章.md"):
            with self.subTest(text=text):
                self.assertEqual(mod.spacing_gaps(text), [])
                self.assertEqual(mod.spacing_fix(text), (text, 0))
        self.assertEqual(mod.spacing_fix("1.AI工具")[0], "1.AI 工具")
        self.assertEqual(mod.spacing_fix("第1.AI工具")[0], "第 1.AI 工具")
        self.assertEqual(mod.spacing_fix("步驟1.open設定")[0], "步驟 1.open 設定")

    def test_the_sentence_after_a_handle_or_a_host_is_still_checked(self):
        self.assertEqual(mod.spacing_fix("@帳號看更多AI工具")[0], "@帳號看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("追蹤 @arry看更多AI工具")[0], "追蹤 @arry看更多 AI 工具")
        self.assertEqual(mod.spacing_fix("網址是https://example.com我們來看第3章")[0], "網址是https://example.com我們來看第 3 章")
        self.assertEqual(mod.spacing_fix("請 @王小明3號 看 https://example.com/第3章/筆記"), ("請 @王小明3號 看 https://example.com/第3章/筆記", 0))

    def test_an_allowance_only_covers_the_gaps_inside_it_and_says_where(self):
        text = "我們用AI做圖\n第二行也用AI做圖，13頁"
        used = []
        self.assertEqual(len(mod.spacing_gaps(text, (), ["用AI"], used)), 3, "片段邊上的「I做」與別處的「13頁」照報")
        self.assertEqual(used, [(0, 1), (0, 2)])
        self.assertEqual(mod.spacing_allowed(["用AI", "第3章"], used), [("用AI", 2, "第 1、2 行"), ("第3章", 0, "")])
        self.assertEqual(mod.spacing_fix(text, (), ["用AI"])[0], "我們用AI 做圖\n第二行也用AI 做圖，13 頁")

    def test_a_lone_fence_is_not_code_and_is_pointed_out(self):
        text = "第一段\n```\n第二段用AI"
        self.assertEqual(mod.spacing_lone_fence(text), 2)
        self.assertEqual(mod.spacing_lone_fence("```\n用AI\n```\n好"), 0)
        self.assertEqual([piece for _, piece in mod.spacing_gaps(text)], ["第二段用AI"])

    def test_the_list_stops_at_the_limit_and_says_how_many_more(self):
        spots = [f"「第{n}章」" for n in range(mod.SP_SHOWN + 5)]
        listed = mod.spacing_listed(spots)
        self.assertIn(spots[mod.SP_SHOWN - 1], listed)
        self.assertNotIn(spots[mod.SP_SHOWN], listed)
        self.assertTrue(listed.endswith("還有 5 處"))
        self.assertNotIn("還有", mod.spacing_listed(spots[:mod.SP_SHOWN]))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_cases(self):
        for source, gaps, fixed, unclosed in HTML_CASES:
            with self.subTest(source=source):
                found, cuts, left_open = mod.spacing_html_scan(source)
                self.assertEqual([list(gap) for gap in found], gaps)
                self.assertEqual(list(left_open) if left_open else None, unclosed)
                self.assertEqual(mod.spacing_html_fix(source), (fixed, len(cuts)))
                self.assertEqual(mod.spacing_html_scan(fixed)[0], [], "補完再查要是 0 處")
                self.assertEqual(fixed.replace(" ", ""), source.replace(" ", ""), "只能多出半形空白")

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_fix_only_touches_text_nodes(self):
        source = ('<p class="用AI" title="第3章" data-x=用AI>我們用<b class="k">AI</b>做圖<code>用AI</code>'
                  '<script>var s = "用AI";</script><style>.a::after{content:"第3章"}</style><!-- 用AI --></p>')
        fixed, count = mod.spacing_html_fix(source)
        self.assertEqual(count, 2)
        self.assertEqual(fixed, source.replace('我們用<b class="k">AI</b>做圖', '我們用 <b class="k">AI</b> 做圖'))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_elements_marked_as_not_checked_are_listed(self):
        # A3：data-verbatim、data-spacing-ignore 要留痕跡（幾個、在第幾行）
        note, blocked = mod.spacing_html_marks('<p>第一行</p>\n<p data-spacing-ignore="x">共3堂</p>\n<h1 data-verbatim>用AI做圖卡</h1>\n'
                                               '<p data-verbatim="false">好</p><blockquote>引文</blockquote><span aria-hidden="true">x</span>')
        self.assertEqual(blocked, [])
        self.assertIn("有 2 個元素", note)
        self.assertIn("第 2 行 <p data-spacing-ignore>（3 個字）", note)
        self.assertIn("第 3 行 <h1 data-verbatim>（6 個字）", note)
        self.assertEqual(mod.spacing_html_marks("<p>我們用 AI 做圖</p>"), ("", []))

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_marking_the_whole_page_as_not_checked_is_refused(self):
        body = "<p>我們用AI做圖，共3堂課，第3章的內容很多。</p>" * 12
        for page in ("<html><body data-spacing-ignore>" + body + "</body></html>", '<body data-verbatim="x">' + body + "</body>",
                     '<html data-verbatim><body>' + body, '<body class="verbatim">' + body + "</body>", "<body><main data-verbatim><p>共3堂</p></main></body>",
                     '<body><div class="wrap" data-spacing-ignore>' + body + "</div><p>頁尾</p></body>"):
            with self.subTest(page=page[:40]):
                self.assertEqual(len(mod.spacing_html_marks(page)[1]), 1)
        # 一小段照抄的區塊不算整頁
        self.assertEqual(mod.spacing_html_marks("<body><div data-verbatim>使用者的原話用AI</div>" + body + "</body>")[1], [])

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_allowance(self):
        used = []
        self.assertEqual(mod.spacing_html_scan("<p>第一行</p>\n<p>我們用<b>AI</b>做圖，第3章</p>", ["用AI做"], used)[0], [(2, "第3章")])
        self.assertEqual(used, [(0, 2)], "一次出現放掉兩個交界，只算一處")


class LongLines(unittest.TestCase):
    def check(self, call, samples, wrap="{}"):
        for size, limit in LIMITS:
            for unit in samples:
                text = wrap.format((unit * (size // len(unit) + 1))[:size])
                with self.subTest(size=size, unit=unit):
                    self.assertLess(fastest(call, text, limit), limit)

    def test_text_core(self):
        self.check(mod.spacing_gaps, LONG_TEXT)
        self.check(mod.spacing_fix, LONG_TEXT)

    @unittest.skipUnless(HAS_HTML, "這個技能沒有 HTML 那一段")
    def test_html_core(self):
        self.check(mod.spacing_html_scan, LONG_TEXT, "<p>{}</p>")
        self.check(mod.spacing_html_scan, LONG_HTML)

    def test_this_skill_s_own_entry(self):
        for name, (call, wrap) in ENTRIES.items():
            with self.subTest(entry=name):
                self.check(call, LONG_TEXT, wrap)


if __name__ == "__main__":
    unittest.main()
AGENT_LAZYPACK_AUDIO_TO_MD_TESTS_TEST_SPACING_CORE_PY_CD0A062751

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
  printf '%s\n' "audio-to-md：重裝前的舊版已整份備份到 $lazypack_backup"
  if [ -n "$lazypack_changed" ]; then
    printf '%s\n' "audio-to-md：下列檔案和舊版內容不同（已換成新版，舊內容在備份裡）：" "$lazypack_changed"
  fi
  if [ -n "$lazypack_removed" ]; then
    printf '%s\n' "audio-to-md：下列檔案舊版有、新版沒有（沒有刪除，仍留在技能資料夾）：" "$lazypack_removed"
  fi
  if [ -z "$lazypack_changed$lazypack_removed" ]; then
    printf '%s\n' "audio-to-md：和舊版相比沒有內容不同或多出來的檔"
  fi
fi
test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md" && echo "audio-to-md installed for Codex, Claude, and AntiGravity"
LAZYPACK_INSTALL_EOF
````

安裝完成後，請開新 Agent 對話或重啟對應 App，再測試 skill 是否能被讀取。

<!-- END EMBEDDED_SKILLS -->

## 驗證

```bash
test -f "{{SYNC_ROOT}}/skills/audio-to-md/SKILL.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/usage-guide.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/references/execution-notes.md"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md.py"
test -f "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
python3 -m py_compile "{{SYNC_ROOT}}/skills/audio-to-md/scripts/audio_to_md_groq.py"
```

本機引擎驗證：

```bash
{{CODEX_HOME}}/audio-to-md/audio-to-md --help
```
