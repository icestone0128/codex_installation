#!/usr/bin/env python3
"""Hardware gate and installer for the AI short-film workflow (local-ai-short-film skill).

Subcommands:
  detect   report OS, NVIDIA GPU/VRAM, RAM, disk and the matching upstream tier
  install  clone or fast-forward the selected tier repo, write install-state.json;
           the colab tier also installs the Google Colab CLI with uv
  status   show the recorded install state and whether upstream has moved
  record-runtime  mark the runtime as installed after the upstream smoke test passed
  groq-pick       install / remove the Groq-first ASR picker over the upstream one
  colab-ack       record that the user accepted the MiniMax H3 licence-region risk of Colab
  colab           run the upstream cloud/colab_h3.py (or hybrid_h3.py) with a Python 3.12+
                  interpreter; anything that starts or keeps a Colab VM needs --yes; `film` on a film
                  whose lines came from voice-reply (film_voice_reply.py) refuses `voices`, a missing
                  stage list, and later stages without a passing film_voice_reply.py check

Standard library only, Python 3.9+, macOS / Linux / Windows.
The local runtime (ComfyUI, four Python environments, ~150 GB of models) is not
installed here: on an eligible Windows + NVIDIA machine the agent follows the
cloned repo's own AGENT_SETUP.md with the user's confirmation. On Colab the
upstream script installs everything on the rented VM.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import http.client
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.6.0"
OWNER = "mathruffian-dot"
# Highest tier first. Thresholds follow the upstream AGENT_SETUP tier table
# (a "32GB" card reports a little under 32, so the cut-offs sit at 30 / 15 / 60 / 30).
TIERS = [
    {"id": "32gvram-64gram", "min_vram": 30, "min_ram": 60, "label": "32GB VRAM＋64GB RAM（完整版）"},
    {"id": "16gvram-64gram", "min_vram": 15, "min_ram": 60, "label": "16GB VRAM＋64GB RAM"},
    {"id": "16gvram-32gram", "min_vram": 15, "min_ram": 30, "label": "16GB VRAM＋32GB RAM"},
]
TIER_BY_ID = {t["id"]: t for t in TIERS}
HIGHEST = TIERS[0]
# The fourth upstream repo: same workflow, H3 (or everything) runs on a rented Colab G4.
COLAB = {"id": "colab", "label": "Google Colab 雲端（H3 用 Colab 的 G4 顯卡）"}
ALL_TIERS = {**TIER_BY_ID, COLAB["id"]: COLAB}
RUNTIME_DISK_GB = 250
STATE_FILE = "install-state.json"
GROQ_MARKER = "local-ai-short-film groq-first picker"
COLAB_PACKAGE = "google-colab-cli"
# colab_h3.py subcommands that neither start nor keep a VM (no compute units spent).
COLAB_FREE = {"check", "status", "stop"}
# Stages that read the voice-reply lines: colab film runs them only after film_voice_reply.py check passed.
VOICE_CHECKED_STAGES = {"h3", "amb", "edl", "music", "cut", "review"}
# Rough cost notes, measured upstream 2026-10-10/11 on a Google AI Pro account (Colab prices change).
COLAB_COST = {
    "start": "預設完整安裝約 10.5 分鐘、約 1.5 單元；加 --h3-only 約 3.7 分鐘、約 0.55 單元",
    "full-setup": "同預設 start：約 10.5 分鐘、約 1.5 單元",
    "batch": "沒開機會先 start；之後 H3 每鏡約 0.07–0.1 單元（30 鏡短片約 3 單元含開機）",
    "smoke": "全雲端 smoke test 約 13 分鐘、約 2 單元",
    "film": "全雲端做完一支範本短片（含安裝）約 54 分鐘、約 8 單元",
    "keepalive": "保持開機每小時約 8.9 單元",
    "hybrid": "本機＋Colab 一起跑：雲端只裝 H3，舊分配方式 34 鏡實測約 2 單元（現在雲端預留約三分之二，可能略多）",
}
# Upstream colab_h3.py film forwards OPENAI_API_KEY to the VM when it is set, and hybrid_h3.py opens one more G4 per
# HYBRID_COLAB_HOMES entry (each billed to another account), which the cost prompt above does not cover. Neither is
# passed on from the caller's environment; hybrid --machines 2 sets its own value for the signed-in account only.
COLAB_ENV_DROP = ("OPENAI_API_KEY", "HYBRID_COLAB_HOMES")
# hybrid --machines 2 opens a second G4 on the signed-in account only; other accounts stay refused.
MAX_HYBRID_MACHINES = 2
# The same places upstream colab_h3.py batch and h3_shot.py read assets from.
SPEC_FILE_KEYS = ("first_frame", "last_frame", "first_clip")
BATCH_VALUE_OPTIONS = ("--gpu", "--instances", "--encoder")
BATCH_MAX_SPECS = 10  # upstream colab_plan.py: larger batches (about 96 MB) fail in one upload
DEFAULT_COMFY_HOST = "http://127.0.0.1:8188"
# Rap battle folders (battle.json): colab_h3.py film runs make_battle.py. A bare film would run songs through srt.
BATTLE_STAGES = {"songtext", "yue", "songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"}
BATTLE_IMAGE_STAGES = {"chars", "scenes", "frames"}
# make_battle.py runs the stages in the order given, so `audio h3 specs` would shoot before the new specs are written.
BATTLE_ORDER = ["songtext", "yue", "songs", "dj", "audio", "chars", "scenes", "frames", "specs", "h3", "cut", "review", "srt"]
# Upstream's segments: each ends at a human review, so one film call may not cross from one group into the next.
BATTLE_GATE_GROUPS = ({"songtext", "yue"}, {"songs", "dj", "audio"}, BATTLE_IMAGE_STAGES, {"specs", "h3"}, {"cut", "review", "srt"})
# These may follow a leading audio stage: that audio only re-mixes, so it does not take the film past a human review.
BATTLE_AFTER_AUDIO = ({"specs", "h3"}, {"cut", "review", "srt"})
BATTLE_FILM_COST = "饒舌對決（上游 49 鏡整場估 1.5–2 小時、15–18 單元；分段時依這次的 stage 與鏡數估）"
# colab_h3.py film ends with FILM_EXIT <code> from the VM, yet exits 0 itself. A stage's reason stays in the VM's log.
FILM_EXIT_LINE = re.compile(r"FILM_EXIT (\d+)")
# make_battle.py reports shots that were not made on these lines (cut puts a still in their place), and still exits 0.
FILM_SHOT_FAILURE = re.compile(r"^(失敗：|沒做出來：|⚠ 這 \d+ 鏡還沒有 H3)")
# Printed when upstream stops watching (a Traceback in the log, or its 2-hour limit) without bringing out/ back;
# the run on the VM may well continue.
FILM_POLL_GAVE_UP = ("VM 上失敗了", "等太久")
# Upstream's VM commands use the folder path unquoted, so a space or shell character breaks them or hits another folder.
SAFE_FILM_PATH = re.compile(r"[\w./-]+")
FILM_LOG_MARK = "FILM_LOG_BEGIN"
SYNC_MARK = "FILM_OUT_ZIP "
PREP_MARK = "FILM_PREP "
JOB_MARK = "VM_JOB "
# google-colab-cli prints "[colab] Session 'h3' not found." or "... appears to be lost (404/401)"; older text kept too.
SESSION_GONE = re.compile(r"Session not found|[Ss]ession '[^']*' (not found|appears to be lost)")
# Upstream starts the full install again whenever h3_state.json lacks "full": true, and smoke every time, without
# looking whether an earlier run is still going; two copies download the same models and kill each other's ComfyUI.
SETUP_JOBS = {
    "full": ("install_full.sh", "/content/install_full.log", "FULL_DONE"),
    "h3": ("setup_h3.py", "/content/setup_h3.log", "SETUP_DONE"),
    "smoke": ("smoke_test.py", "/content/smoke.log", "Watch setup/smoke_out"),
}
# Upstream prints the first line just before it uploads (from then on the VM may hold newer out/ files than this
# computer); the second means the upload failed, so nothing on the VM changed.
FILM_UPLOAD_LINE = "[film] 上傳 "
FILM_UPLOAD_FAILED = "上傳失敗："
FORGOT_MARK = "FORGOT "
# Stage names of upstream make_film.py. It drops unknown names and, when none is left, runs every stage.
FILM_STAGES = {"chars", "masters", "frames", "voices", "h3", "amb", "edl", "music", "ending", "cut", "review"}
SECRET_ENV_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|AUTH|BEARER|COOKIE", re.IGNORECASE)


def repo_name(tier: dict) -> str:
    return f"shanshiba-workflow-{tier['id']}"


def repo_url(tier: dict) -> str:
    return f"https://github.com/{OWNER}/{repo_name(tier)}.git"


def run(cmd: list[str], timeout: int = 20) -> str | None:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def default_home() -> Path:
    env = os.environ.get("LOCAL_AI_FILM_HOME")
    if env:
        return Path(env).expanduser()
    if platform.system() == "Windows":
        return Path("C:/AI/local-ai-film")
    data = os.environ.get("AGENT_DATA_HOME") or str(Path.home() / ".local/share/agent-tools")
    return Path(data).expanduser() / "local-ai-short-film"


# ---------------------------------------------------------------- detection

def detect_nvidia() -> dict:
    out = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
               "--format=csv,noheader,nounits"])
    if not out:
        return {}
    best = {}
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3 or not parts[1].isdigit():
            continue
        gpu = {"vendor": "nvidia", "name": parts[0],
               "vram_gb": round(int(parts[1]) / 1024, 1), "driver": parts[2]}
        if gpu["vram_gb"] > best.get("vram_gb", -1):
            best = gpu
    cuda = run(["nvidia-smi"])
    if best and cuda:
        m = re.search(r"CUDA Version:\s*([\d.]+)", cuda)
        if m:
            best["cuda"] = m.group(1)
    return best


def detect_other_gpu(system: str) -> dict:
    if system == "Darwin":
        chip = run(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Mac"
        kind = "apple-silicon" if chip.startswith("Apple") else "mac-intel"
        return {"vendor": "apple", "name": chip, "vram_gb": 0, "kind": kind,
                "note": "統一記憶體，沒有 CUDA"}
    if system == "Linux":
        out = run(["lspci"]) or ""
        names = [l.split(": ", 1)[-1] for l in out.splitlines() if "VGA" in l or "3D controller" in l]
        if names:
            return {"vendor": "other", "name": "; ".join(names), "vram_gb": 0}
    return {"vendor": "none", "name": "找不到 NVIDIA 顯卡", "vram_gb": 0}


def detect_ram(system: str) -> dict:
    total = avail = None
    if system == "Windows":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        status = Status()
        status.dwLength = ctypes.sizeof(Status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            total, avail = status.ullTotalPhys, status.ullAvailPhys
    elif system == "Darwin":
        memsize = run(["sysctl", "-n", "hw.memsize"])
        total = int(memsize) if memsize and memsize.isdigit() else None
        vm = run(["vm_stat"]) or ""
        page = re.search(r"page size of (\d+) bytes", vm)
        if page:
            pages = 0
            for key in ("Pages free", "Pages inactive", "Pages speculative"):
                m = re.search(key + r":\s+(\d+)", vm)
                pages += int(m.group(1)) if m else 0
            avail = pages * int(page.group(1))
    else:
        try:
            info = Path("/proc/meminfo").read_text()
            total = int(re.search(r"MemTotal:\s+(\d+)", info).group(1)) * 1024
            m = re.search(r"MemAvailable:\s+(\d+)", info)
            avail = int(m.group(1)) * 1024 if m else None
        except (OSError, AttributeError):
            pass
    gib = 2 ** 30
    return {"total_gb": round(total / gib, 1) if total else 0,
            "available_now_gb": round(avail / gib, 1) if avail else None}


def detect_disk(system: str) -> dict:
    target = Path("C:/") if system == "Windows" else Path.home()
    try:
        free = shutil.disk_usage(str(target)).free
    except OSError:
        free = 0
    return {"path": str(target), "free_gb": round(free / 2 ** 30)}


def detect_tools(system: str) -> dict:
    found = {}
    for name in ("git", "ffmpeg", "uv", "nvidia-smi"):
        found[name] = bool(shutil.which(name))
    if system == "Windows":
        found["python3.12"] = run(["py", "-3.12", "--version"]) is not None
    else:
        found["python3.12"] = bool(shutil.which("python3.12"))
    return found


def detect() -> dict:
    system = platform.system()
    gpu = detect_nvidia() or detect_other_gpu(system)
    return {"os": system, "os_detail": platform.platform(), "gpu": gpu,
            "ram": detect_ram(system), "disk": detect_disk(system),
            "tools": detect_tools(system)}


def assumed_hardware(raw: str) -> dict:
    """Test hook: build a hardware report from JSON instead of probing this machine."""
    data = json.loads(raw)
    vram = float(data.get("vram_gb", 0))
    vendor = data.get("gpu_vendor", "nvidia" if vram else "none")
    return {"os": data.get("os", "Windows"), "os_detail": "assumed",
            "gpu": {"vendor": vendor, "name": data.get("gpu_name", "assumed GPU"), "vram_gb": vram},
            "ram": {"total_gb": float(data.get("ram_gb", 0)),
                    "available_now_gb": data.get("ram_available_gb")},
            "disk": {"path": "assumed", "free_gb": int(data.get("disk_free_gb", 0))},
            "tools": data.get("tools", {}), "assumed": True}


# ---------------------------------------------------------------- evaluation

def fits(tier: dict, vram: float, ram: float) -> bool:
    return vram >= tier["min_vram"] and ram >= tier["min_ram"]


def evaluate(hw: dict) -> dict:
    gpu, ram = hw["gpu"], hw["ram"]["total_gb"]
    vram = gpu.get("vram_gb", 0) if gpu.get("vendor") == "nvidia" else 0
    tier = next((t for t in TIERS if fits(t, vram, ram)), None)
    blockers, notes = [], []
    if hw["os"] == "Darwin":
        blockers.append("macOS 沒有 CUDA：ComfyUI＋H3、RTX VSR 等元件只支援 NVIDIA 顯卡")
    elif hw["os"] == "Linux":
        blockers.append("上游只在 Windows 11＋NVIDIA 驗證過；Linux 的腳本路徑與 .cmd 啟動檔要自行改寫，未驗證")
    elif hw["os"] != "Windows":
        blockers.append(f"不支援的作業系統：{hw['os']}")
    if gpu.get("vendor") != "nvidia":
        blockers.append("找不到 NVIDIA 顯卡（nvidia-smi 無回應）")
    if tier is None:
        blockers.append(f"VRAM {vram}GB／RAM {ram}GB，低於最低需求 16GB VRAM＋32GB RAM，H3 跑不動")
    if hw["disk"]["free_gb"] < RUNTIME_DISK_GB:
        blockers.append(f"{hw['disk']['path']} 只剩 {hw['disk']['free_gb']}GB，runtime 需要 {RUNTIME_DISK_GB}GB 以上（模型約 150GB）")
    if vram >= 30 and 30 <= ram < 60:
        notes.append("32GB 顯卡但記憶體不到 64GB：照 16gvram-32gram 的記憶體規則跑（一次一件 GPU 工作、生成時關掉大程式）")
    if gpu.get("vendor") == "nvidia" and not re.search(r"RTX\s*[345]0", gpu.get("name", "")):
        notes.append("顯卡不是 RTX 30／40／50 系列：comfy kitchen INT8 注意力與 RTX VSR 未驗證")
    avail = hw["ram"].get("available_now_gb")
    if avail is not None and ram and ram - avail > 14:
        notes.append(f"常駐程式已佔用約 {ram - avail:.0f}GB；生成影片時請關掉瀏覽器等大程式")
    if tier is None and gpu.get("vendor") == "nvidia" and vram >= 8:
        # Upstream split for machines below the H3 tiers: voice needs 8GB, local Qwen first frames 12GB.
        parts = ["配音"] + (["首幀"] if vram >= 12 else [])
        notes.append(f"這張 {vram}GB 顯卡可在本機做{'、'.join(parts)}，H3 送 Colab（上游 README 的分工；本 skill 未在這種配置驗證）")
    return {"vram_gb": vram, "ram_gb": ram,
            "recommended_tier": tier["id"] if tier else None,
            "runtime_eligible": not blockers, "blockers": blockers, "notes": notes,
            "colab_recommended": bool(blockers)}


def choose(requested: str, ev: dict) -> tuple[dict, str, list[str]]:
    """Return (tier, mode, extra notes). mode is 'runtime-eligible', 'reference' or 'colab'."""
    extra = []
    if requested == "colab":
        return COLAB, "colab", extra
    if requested == "auto":
        if not ev["runtime_eligible"]:
            extra.append("這台跑不動本機 runtime，改裝 Colab 版：H3（或整套流程）送 Google Colab 跑；"
                         "只要參考副本就加 --tier 32gvram-64gram")
            return COLAB, "colab", extra
        tier = TIER_BY_ID[ev["recommended_tier"]]
    else:
        tier = TIER_BY_ID[requested]
    runnable = ev["runtime_eligible"] and fits(tier, ev["vram_gb"], ev["ram_gb"])
    if ev["runtime_eligible"] and not runnable:
        extra.append(f"指定的 {tier['id']} 超過這台硬體；這台只能當參考副本，要跑請改用 {ev['recommended_tier']}")
    return tier, ("runtime-eligible" if runnable else "reference"), extra


# ---------------------------------------------------------------- output

def print_report(hw: dict, ev: dict) -> None:
    gpu = hw["gpu"]
    print("=== 硬體檢查 ===")
    print(f"作業系統：{hw['os']}（{hw['os_detail']}）")
    gpu_line = f"顯卡：{gpu.get('name')}"
    if gpu.get("vendor") == "nvidia":
        gpu_line += f"，VRAM {gpu['vram_gb']}GB，驅動 {gpu.get('driver', '?')}，CUDA {gpu.get('cuda', '?')}"
    elif gpu.get("note"):
        gpu_line += f"（{gpu['note']}）"
    print(gpu_line)
    avail = hw["ram"].get("available_now_gb")
    print(f"記憶體：{hw['ram']['total_gb']}GB" + (f"（目前可用約 {avail}GB）" if avail is not None else ""))
    print(f"硬碟：{hw['disk']['path']} 可用 {hw['disk']['free_gb']}GB")
    if hw.get("tools"):
        print("工具：" + "、".join(f"{k} {'✓' if v else '✗'}" for k, v in hw["tools"].items()))
    print("=== 判斷 ===")
    tier = TIER_BY_ID.get(ev["recommended_tier"] or "")
    print(f"對應版本：{repo_name(tier) + '（' + tier['label'] + '）' if tier else '無（低於最低需求）'}")
    print(f"能不能在這台跑 runtime：{'可以' if ev['runtime_eligible'] else '不行'}")
    for b in ev["blockers"]:
        print(f"  ✗ {b}")
    for n in ev["notes"]:
        print(f"  ! {n}")
    if ev.get("colab_recommended"):
        print(f"建議：{repo_name(COLAB)}（{COLAB['label']}），需要 Google AI 方案或 Colab 運算單元")


def git(args: list[str], cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(cwd) if cwd else None,
                          capture_output=True, text=True, timeout=timeout)


def fetch_upstream(tier: dict, home: Path) -> dict:
    target = home / repo_name(tier)
    url = repo_url(tier)
    if (target / ".git").is_dir():
        origin = git(["remote", "get-url", "origin"], target).stdout.strip()
        if origin.rstrip("/").removesuffix(".git") != url.removesuffix(".git"):
            raise SystemExit(f"STOP：{target} 的 origin 是 {origin}，不是 {url}；不覆蓋，請先確認這個資料夾")
        pulled = git(["pull", "--ff-only"], target)
        if pulled.returncode != 0:
            raise SystemExit(f"STOP：git pull --ff-only 失敗（本機有改動或分岔），不強制覆蓋：\n{pulled.stderr.strip()}")
        action = "updated"
    elif target.exists() and any(target.iterdir()):
        raise SystemExit(f"STOP：{target} 已存在且不是這個 repo 的 git clone；不覆蓋")
    else:
        home.mkdir(parents=True, exist_ok=True)
        cloned = git(["clone", url, str(target)])
        if cloned.returncode != 0:
            raise SystemExit(f"STOP：git clone 失敗：\n{cloned.stderr.strip()}")
        action = "cloned"
    head = git(["rev-parse", "HEAD"], target).stdout.strip()
    date = git(["log", "-1", "--format=%cI"], target).stdout.strip()
    return {"repo": repo_name(tier), "url": url, "path": str(target),
            "commit": head, "commit_date": date, "action": action}


def next_steps(mode: str, tier: dict, upstream: dict, ev: dict, cli: dict | None = None) -> list[str]:
    path = upstream["path"] if upstream else f"<home>/{repo_name(tier)}"
    if mode == "colab":
        cli = cli or {}
        steps = [f"已備妥 Colab 版：{path}"]
        if cli.get("dry_run"):
            steps = [f"實際 install 會 clone Colab 版到 {path}"
                     + (f"，並用 uv tool install -U {COLAB_PACKAGE} 安裝 Colab CLI（要先有 uv）。" if cli.get("want_cli")
                        else "；加了 --no-cli，不安裝 Colab CLI。")]
        elif not cli.get("path"):
            steps.append(f"還沒有 Colab CLI：裝好 uv 後重跑 install，或自己執行 uv tool install {COLAB_PACKAGE}。")
        elif not cli.get("logged_in"):
            steps.append("Colab CLI 已安裝、還沒登入：請使用者自己在終端機執行 colab usage。它只會印出一條授權網址、"
                         "不會自己開瀏覽器：把網址貼到瀏覽器，選有 Google AI 方案（或已買運算單元）的帳號、按允許，"
                         "再把頁面上的授權碼貼回終端機。Agent 不經手授權碼。")
        steps += [
            "登入後：local_film_setup.py colab check 會顯示餘額（不花單元）；是 0 單元就先別開機，"
            "原因見 references/colab-cloud.md〈常見狀況〉。",
            "第一次開 Colab 跑 H3 前：先讓使用者讀 references/colab-cloud.md 的授權地區說明，"
            "使用者同意後執行 colab-ack --accept-h3-region-risk。",
            "每次開機、跑批次、全雲端做片都要先報花費並取得同意，才加 --yes；用完一定 local_film_setup.py colab stop。",
        ]
        return steps
    if mode == "runtime-eligible":
        return [
            "這台可以跑 runtime，但還沒裝。開始前請使用者確認三件事：",
            "  1. 授權：預設只能非商業使用；MiniMax H3 授權排除美國、歐盟、英國、南韓。",
            "  2. 下載量：模型約 150GB，加工作空間要 250GB 以上。",
            "  3. Windows 分頁檔維持「系統管理」（系統設定，請使用者自己確認）。",
            f"確認後照 {path}/AGENT_SETUP.md 第 1～5 節逐步安裝與驗證（以該檔當下內容為準）。",
        ]
    return [
        f"已備妥 {tier['id']} 參考副本：{path}",
        "這台不安裝 runtime（ComfyUI、模型、語音環境）。原因：" + "；".join(ev["blockers"] or ["指定版本超過硬體"]),
        "在符合需求的 Windows＋NVIDIA 電腦上重跑 install，會自動改選對應版本並進入 runtime 安裝。",
        "這台仍可以寫劇本與鏡表（不需要顯卡），寫法見 skill 的 references/production-flow.md。",
    ]


# ---------------------------------------------------------------- colab helpers

def uv_tool_bin() -> Path | None:
    out = run(["uv", "tool", "dir", "--bin"]) if shutil.which("uv") else None
    return Path(out) if out else None


def colab_env() -> dict:
    """Environment for running the colab CLI: uv's tool bin dir on PATH, UTF-8 I/O, minus COLAB_ENV_DROP."""
    env = {k: v for k, v in os.environ.items() if k not in COLAB_ENV_DROP}
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    bindir = uv_tool_bin()
    if bindir and str(bindir) not in env.get("PATH", "").split(os.pathsep):
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    return env


def find_colab_cli() -> str | None:
    found = shutil.which("colab")
    if found:
        return found
    bindir = uv_tool_bin()
    for name in ("colab", "colab.exe"):
        if bindir and (bindir / name).is_file():
            return str(bindir / name)
    return None


def colab_token() -> Path:
    # google-colab-cli's default oauth2 flow caches the token here on every OS (colab_cli/auth.py).
    return Path.home() / ".config" / "colab-cli" / "token.json"


def colab_logged_in() -> bool:
    """A non-empty cached token; tightens it to 0600 on macOS / Linux (the CLI writes it world-readable)."""
    token = colab_token()
    if not token.is_file() or token.stat().st_size == 0:
        return False
    if platform.system() != "Windows" and token.stat().st_mode & 0o077:
        try:
            token.chmod(0o600)
        except OSError:
            pass
    return True


def colab_cli_info() -> dict:
    exe = find_colab_cli()
    info = {"path": exe, "version": None, "logged_in": colab_logged_in()}
    if exe:
        try:
            done = subprocess.run([exe, "version"], capture_output=True, text=True, timeout=60,
                                  env=colab_env(), stdin=subprocess.DEVNULL)
            text = (done.stdout + done.stderr).strip()
            info["version"] = text.splitlines()[-1][:120] if text else None
            if "termios" in text:
                info["needs_windows_patch"] = True
        except (OSError, subprocess.SubprocessError):
            pass
    return info


def python_312() -> list[str] | None:
    """A Python 3.12+ command line; the upstream cloud scripts use 3.12-only f-string syntax."""
    if sys.version_info >= (3, 12):
        return [sys.executable]
    if platform.system() == "Windows":
        candidates = [["py", f"-3.{m}"] for m in range(20, 11, -1)] + [["py", "-3"], ["python"]]
    else:
        candidates = [[f"python3.{m}"] for m in range(20, 11, -1)] + [["python3"]]
    for cmd in candidates:
        out = run(cmd + ["-c", "import sys; print(sys.version_info >= (3, 12))"])
        if out == "True":
            return cmd
    return None


def ensure_colab_cli(skip: bool) -> dict:
    info = colab_cli_info()
    if skip:
        info["action"] = "skipped (--no-cli)"
        return info
    if not shutil.which("uv"):
        info["action"] = "uv missing"
        return info
    # uv picks (or downloads) a Python the package supports; -U keeps an existing install current.
    done = subprocess.run(["uv", "tool", "install", "-U", COLAB_PACKAGE], capture_output=True, text=True,
                          timeout=900, stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        info["action"] = "uv tool install failed: " + (done.stderr.strip().splitlines() or ["?"])[-1][:200]
        return info
    info = colab_cli_info()
    info["action"] = "installed or upgraded"
    return info


def write_state(home: Path, state: dict) -> Path:
    path = home / STATE_FILE
    history = []
    if path.is_file():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
            history = old.get("history", [])
        except (OSError, ValueError):
            pass
    history.append({k: state[k] for k in ("installed_at", "selected_tier", "mode")}
                   | {"commit": (state.get("upstream") or {}).get("commit")})
    state["history"] = history[-20:]
    home.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------- commands

def cmd_detect(args: argparse.Namespace) -> int:
    hw = assumed_hardware(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    if args.json:
        print(json.dumps({"hardware": hw, "evaluation": ev}, ensure_ascii=False, indent=1))
    else:
        print_report(hw, ev)
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    hw = assumed_hardware(args.assume_hardware) if args.assume_hardware else detect()
    ev = evaluate(hw)
    tier, mode, extra = choose(args.tier, ev)
    ev["notes"].extend(extra)
    print_report(hw, ev)
    print("=== 安裝 ===")
    print(f"選用版本：{repo_name(tier)}（{tier['label']}）")
    print("模式：" + {"runtime-eligible": "runtime 可安裝", "reference": "參考副本（不裝 runtime）",
                      "colab": "Colab 雲端（本機只放副本與 Colab CLI）"}[mode])
    print(f"位置：{args.home / repo_name(tier)}")
    if args.dry_run:
        want_cli = (mode == "colab" and not args.no_cli) or args.colab_cli
        print("DRY_RUN：沒有 clone、沒有安裝、沒有寫入" + (f"（實際執行會 uv tool install -U {COLAB_PACKAGE}）"
                                                    if want_cli else ""))
        for line in next_steps(mode, tier, {}, ev, {"dry_run": True, "want_cli": want_cli}):
            print(line)
        return 0
    if not shutil.which("git"):
        print("STOP：找不到 git。Windows：winget install --id Git.Git -e；macOS：xcode-select --install；裝好後重跑。")
        return 2
    upstream = fetch_upstream(tier, args.home)
    old_state = {}
    if (args.home / STATE_FILE).is_file():
        try:
            old_state = json.loads((args.home / STATE_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    state = {"skill": "local-ai-short-film", "skill_version": SKILL_VERSION,
             "installed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "selected_tier": tier["id"], "mode": mode, "runtime_installed": False,
             "hardware": hw, "evaluation": ev, "upstream": upstream}
    cli = None
    # Every upstream tier ships the same cloud/ folder, so a local tier can add the CLI for hybrid runs.
    if mode == "colab" or args.colab_cli:
        cli = ensure_colab_cli(args.no_cli and not args.colab_cli)
        if cli.get("path") and platform.system() == "Windows":
            py = python_312()
            if py:
                patch = Path(upstream["path"]) / "cloud" / "colab_cli_windows_patch.py"
                subprocess.run(py + [str(patch)], env=colab_env(), timeout=120, stdin=subprocess.DEVNULL)
                cli = {**colab_cli_info(), "action": cli.get("action")}
        state["colab_cli"] = cli
    # The licence-region acknowledgement belongs to the user, not to one install run: keep it.
    if old_state.get("colab_h3_region_ack"):
        state["colab_h3_region_ack"] = old_state["colab_h3_region_ack"]
    path = write_state(args.home, state)
    print(f"上游：{upstream['action']} {upstream['repo']} @ {upstream['commit'][:7]}（{upstream['commit_date']}）")
    if cli is not None:
        print(f"Colab CLI：{cli.get('action')}；{cli.get('path') or '找不到 colab 指令'}"
              + (f"（{cli['version']}）" if cli.get("version") else "")
              + f"；登入：{'已登入' if cli.get('logged_in') else '還沒登入'}")
        if cli.get("action") == "uv missing":
            print("  ! 找不到 uv：macOS／Linux 用 curl -LsSf https://astral.sh/uv/install.sh | sh，"
                  "Windows 用 winget install --id astral-sh.uv -e，裝好後重跑 install")
        if cli.get("needs_windows_patch"):
            print("  ! Colab CLI 在 Windows 上仍因 termios 啟動失敗：用 Python 3.12 以上執行副本裡的 cloud/colab_cli_windows_patch.py")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    for line in next_steps(mode, tier, upstream, ev, cli):
        print(line)
    tail = ""
    if cli is not None:
        tail = f" cli={'ok' if cli.get('path') else 'missing'} login={'yes' if cli.get('logged_in') else 'no'}"
    print(f"RESULT mode={mode} tier={tier['id']} commit={upstream['commit'][:7]}{tail}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"尚未安裝：找不到 {path}。先跑 install。")
        return 1
    state = json.loads(path.read_text(encoding="utf-8"))
    up = state.get("upstream") or {}
    print(f"版本：{state['selected_tier']}  模式：{state['mode']}  安裝時間：{state['installed_at']}")
    print(f"runtime 已安裝：{'是' if state.get('runtime_installed') else '否'}"
          + (f"  挑音聽寫：{'Groq 優先' if state.get('groq_pick') == 'enabled' else '上游原版'}" if state.get("groq_pick") else ""))
    local = git(["rev-parse", "HEAD"], Path(up["path"])).stdout.strip() if Path(up.get("path", "")).is_dir() else ""
    print(f"上游副本：{up.get('path')}  本機 commit {local[:7] or '（資料夾不見了）'}")
    remote = run(["git", "ls-remote", up.get("url", ""), "HEAD"], timeout=30)
    if remote:
        head = remote.split()[0]
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}，重跑 install 會 fast-forward"))
    else:
        print("上游狀態：查不到（離線或網路受限）")
    if state.get("mode") == "colab":
        cli = colab_cli_info()
        print(f"Colab CLI：{cli['path'] or '沒裝'}" + (f"（{cli['version']}）" if cli.get("version") else "")
              + f"；登入：{'已登入（token 在）' if cli['logged_in'] else '還沒登入'}")
        ack = state.get("colab_h3_region_ack")
        print(f"H3 授權地區風險：{'使用者已確認（' + ack['at'] + '）' if ack else '使用者還沒確認，不能開 Colab 跑 H3'}")
    return 0


def load_state(home: Path) -> tuple[Path, dict | None]:
    path = home / STATE_FILE
    if not path.is_file():
        return path, None
    return path, json.loads(path.read_text(encoding="utf-8"))


def cmd_colab_ack(args: argparse.Namespace) -> int:
    path, state = load_state(args.home)
    if state is None:
        print(f"STOP：找不到 {path}，先跑 install --tier colab。")
        return 1
    if args.revoke:
        state.pop("colab_h3_region_ack", None)
        path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("已撤銷：之後開 Colab 跑 H3 前要重新確認。")
        return 0
    if not args.accept_h3_region_risk:
        print("要先由使用者讀過 references/colab-cloud.md〈授權地區〉，親口同意後才加 --accept-h3-region-risk。")
        return 2
    state["colab_h3_region_ack"] = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                    "note": "user accepted: Colab G4 VMs run in the US/EU, excluded by the MiniMax H3 licence"}
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄使用者確認 H3 授權地區風險：{path}")
    return 0


def colab_subcommand(rest: list[str]) -> tuple[int | None, str | None]:
    """Index of the colab_h3.py subcommand, or (None, reason).

    Only the exact global option --name VALUE / --name=VALUE may come before it. Upstream argparse also
    accepts abbreviations such as --na, so `--na check start` would run start while looking like check:
    any other option before the subcommand is refused instead of guessed.
    """
    i = 0
    while i < len(rest):
        tok = rest[i]
        if tok == "--name":
            i += 2
            continue
        if tok.startswith("--name="):
            i += 1
            continue
        if tok in ("-h", "--help"):
            return i, None
        if tok.startswith("-"):
            return None, f"子指令前只接受完整的 --name 名稱，看到 {tok}（縮寫或其他選項一律不放行）"
        return i, None
    return None, None


def parse_hybrid_machines(args: list[str]) -> tuple[list[str], int, str | None]:
    """Remove --machines N from the arguments after `hybrid`; returns (arguments, machines, STOP reason)."""
    kept, machines, i = [], 1, 0
    while i < len(args):
        tok = args[i]
        if tok == "--machines" or tok.startswith("--machines="):
            value = (args[i + 1] if i + 1 < len(args) else "") if tok == "--machines" else tok.split("=", 1)[1]
            if value not in {str(n) for n in range(1, MAX_HYBRID_MACHINES + 1)}:
                return args, 1, f"--machines 只接受 1 到 {MAX_HYBRID_MACHINES}，看到「{value}」"
            machines = int(value)
            i += 2 if tok == "--machines" else 1
            continue
        kept.append(tok)
        i += 1
    return kept, machines, None


def hybrid_machines_error(state: dict, machines: int) -> str | None:
    """A second G4 only helps a run that also uses a working local H3; otherwise the local worker dies and both VMs bill."""
    if machines > 1 and not state.get("runtime_installed"):
        return "--machines 2 要本機 runtime 已通過 record-runtime；全雲端或還沒驗證的電腦維持一台"
    return None


def hybrid_env(machines: int) -> dict:
    """colab_env for hybrid_h3.py; a second machine reuses the signed-in account (session h3_2)."""
    env = colab_env()
    if machines > 1:
        env["HYBRID_COLAB_HOMES"] = os.pathsep.join(["default"] * machines)
    return env


def copy_relative(repo: Path, token: str) -> Path:
    """batch and hybrid run with the upstream copy as cwd, so relative paths start there."""
    path = Path(token).expanduser()
    return path if path.is_absolute() else repo / path


def spec_assets(spec: dict) -> list[str]:
    """Every asset path inside an h3_shot spec."""
    found = [spec[k] for k in SPEC_FILE_KEYS if isinstance(spec.get(k), str)]
    audio = spec.get("audio") if isinstance(spec.get("audio"), dict) else {}
    entries = [audio.get("fixed"), audio.get("voice_ref"), spec.get("camera_video")]
    control = spec.get("control")
    entries += control if isinstance(control, list) else [control]
    found += [e["file"] for e in entries if isinstance(e, dict) and isinstance(e.get("file"), str) and e["file"]]
    for subject in spec.get("subjects") if isinstance(spec.get("subjects"), list) else []:
        if isinstance(subject, dict) and isinstance(subject.get("identity_image"), str) and subject["identity_image"]:
            found.append(subject["identity_image"])
    return found


def spec_error(path: Path, shown: str, relay_ok: bool = False) -> str | None:
    """Why this spec would only fail after a VM has already booted, or None."""
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        return f"{shown} 讀不出來（路徑以副本根為準，例如 pipeline/<片名>/out/h3/S01/spec.json）：{err}"
    if not isinstance(spec, dict):
        return f"{shown} 的內容要是物件"
    audio = spec.get("audio") if isinstance(spec.get("audio"), dict) else {}
    if audio.get("voice_refs"):
        return f"{shown} 用了多人 voice_refs：上游 batch 不打包這個欄位，雲端開機後才會失敗；這一鏡改在本機 runtime 拍"
    for value in spec_assets(spec):
        if relay_ok and value == spec.get("first_clip"):
            continue  # hybrid renders relay shots last and locally, after the shot that makes this file
        asset = Path(value)
        if not (asset if asset.is_absolute() else path.parent / asset).exists():
            return f"{shown} 裡的素材找不到：{value}（相對路徑以 spec 的資料夾為準；全雲端同步回來的 /content/… 要先改成本機路徑）"
    try:
        last = json.loads(((path.parent if path.name == "spec.json" else path.with_suffix("")) / "meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(last, dict) and last.get("ok") and last.get("seed") == spec.get("seed", 42):
        return f"{shown} 的 seed 和上次拍好的一樣（{last.get('seed')}），會付錢拍出同一支；先改這份 spec 的 seed（改 film.json 的 seeds 對舊 spec 沒有作用）"
    return None


def batch_preflight_error(repo: Path, args: list[str]) -> str | None:
    """STOP reason found before `colab batch` boots a VM, or None; upstream reads the specs only after booting."""
    specs, i = [], 0
    while i < len(args):
        tok = args[i]
        if tok in BATCH_VALUE_OPTIONS:
            i += 2
            continue
        if not tok.startswith("-"):
            specs.append(tok)
        i += 1
    if len(specs) > BATCH_MAX_SPECS:
        return (f"一次 batch 最多 {BATCH_MAX_SPECS} 鏡（上游實測約 96 MB 一次上傳會失敗），這次是 {len(specs)} 鏡；"
                "分批送，機器留著，最後一批才加 --stop-after")
    for tok in specs:
        why = spec_error(copy_relative(repo, tok), tok)
        if why:
            return why
    return None


def comfy_error() -> str | None:
    """hybrid's local worker needs ComfyUI: without it every local shot fails at once while the VMs still boot."""
    host = os.environ.get("COMFY_HOST", DEFAULT_COMFY_HOST).rstrip("/")
    try:
        with urllib.request.urlopen(f"{host}/queue", timeout=3):
            return None
    except (OSError, ValueError, http.client.HTTPException) as err:
        return f"本機 ComfyUI 連不上（{host}：{err}）；先開好 ComfyUI 再跑，否則本機那一半會全部失敗、雲端照樣開機"


def hybrid_preflight_error(repo: Path, args: list[str]) -> str | None:
    """STOP reason found before `colab hybrid` boots anything, or None."""
    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        return f"hybrid 只接受鏡頭資料夾與 --machines，看到 {unknown[0]}"
    if not args:
        return "hybrid 要列出鏡頭資料夾，例如 pipeline/<片名>/out/h3/S01"
    done = []
    for tok in args:
        folder = copy_relative(repo, tok)
        if not (folder / "spec.json").is_file():
            return (f"{tok} 裡沒有 spec.json。路徑以副本根為準（例如 pipeline/<片名>/out/h3/S01），而且 hybrid 只吃已經有 spec 的鏡頭："
                    "手寫 spec 或重拍；一般範本第一次拍時 spec 在 h3 階段才產生")
        why = spec_error(folder / "spec.json", f"{tok}/spec.json", relay_ok=True)
        if why:
            return why
        if (folder / "clip.mp4").exists():
            done.append(tok)
    if done:
        return ("這些鏡已經有 clip.mp4，上游會跳過它們，但要不要開雲端是照全部鏡數算：" + "、".join(done)
                + "。從清單拿掉；要重拍就先把舊的 clip.mp4 改名，並改 spec 的 seed")
    return comfy_error()


def film_path_error(repo: Path, fd: Path) -> str | None:
    """STOP reason when the film folder's path cannot go into upstream's unquoted VM commands, or None."""
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    if SAFE_FILM_PATH.fullmatch(rel):
        return None
    return f"片資料夾路徑只能有文字、數字與 _ - . /（上游的雲端指令沒有加引號，空白、括號、& 會讓它壞掉或跑錯資料夾）：{rel}"


def battle_unreviewed_lines(fd: Path, engine: str) -> list[str]:
    """DJ lines whose picked take failed the listening check and whose file is still what `audio` would mix in."""
    voice = fd / "out" / "voice" / ("ming" if engine == "ming" else "bv")
    try:
        picks = json.loads((voice / ("asr_picks.json" if engine == "ming" else "picks.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(picks, dict):
        return []
    return sorted(name for name, pick in picks.items()
                  if isinstance(pick, dict) and pick.get("needs_review") and (voice / f"{name}.wav").is_file())


def battle_film_error(fd: Path, stages: list[str], env: dict[str, str] | None = None) -> str | None:
    """STOP reason for `colab film` on a rap battle folder, or None. The flow itself is in the rap-battle skill."""
    env = env or {}
    if not stages:
        return "饒舌對決資料夾要明列 stage，不給 stage 會從 songs 一路跑到 srt、中間沒有人工關卡"
    unknown = sorted(set(stages) - BATTLE_STAGES)
    if unknown:
        return f"不認得的饒舌對決 stage：{' '.join(unknown)}"
    gated = set(stages)
    after_audio = gated - {"audio"}
    if stages[0] == "audio" and any(after_audio and after_audio <= group for group in BATTLE_AFTER_AUDIO):
        gated = after_audio
    if sum(1 for group in BATTLE_GATE_GROUPS if group & gated) > 1:
        return "饒舌對決一次只跑一段，不跨人工關卡：yue、songs dj audio、chars scenes frames、audio specs h3、audio cut review srt 分開跑"
    if stages != sorted(stages, key=BATTLE_ORDER.index):
        return f"stage 要照上游的順序寫（{' '.join(BATTLE_ORDER)}）：上游照給的順序執行，例如 h3 寫在 specs 前面會先拍再寫新的 spec"
    try:
        config = json.loads((fd / "battle.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        return f"battle.json 讀不出來：{err}"
    if not isinstance(config, dict):
        return "battle.json 的內容要是物件"
    if config.get("image_backend", "qwen") == "img25" and BATTLE_IMAGE_STAGES & set(stages):
        # img25 needs OPENAI_API_KEY on the VM, which colab_env never forwards
        return "battle.json 的 image_backend 是 img25：金鑰不帶到雲端機器，Colab 上請改成 qwen，或在本機 runtime 畫圖"
    rappers = config.get("rappers")
    songs_here = isinstance(rappers, dict) and any(
        isinstance(r, dict) and isinstance(r.get("song"), str) and (fd / r["song"]).is_file() for r in rappers.values())
    if songs_here and {"specs", "cut"} & set(stages) and stages[0] != "audio":
        # film re-uploads song/ and zip extraction stamps it "now", so upstream's need_fresh_audio would stop the run
        return "specs、cut 前面要帶 audio（例如 audio specs h3、audio cut review srt）：每次 film 都重傳 song/，解壓後檔案時間變新，上游會以為換過歌而中止"
    allow_review = env.get("ALLOW_REVIEW", os.environ.get("ALLOW_REVIEW")) == "1"
    if "dj" in stages and allow_review:
        return ("dj 不能和 ALLOW_REVIEW=1 一起跑（本機環境變數有設也算，上游會自動帶上去）：上游放行時，這次新念壞的句子不會停下，"
                "會直接混進 audio。先單獨跑 dj、不帶 ALLOW_REVIEW，人聽過沒通過的句子，再跑帶 --env ALLOW_REVIEW=1 的 audio")
    # out/bv.json (the dj job list) and out/voice/bv/picks.json stay when the lines themselves are forgotten
    bv_used = ((fd / "out" / "bv.json").is_file() or (fd / "out" / "voice" / "bv" / "picks.json").is_file()
               or any((fd / "out" / "voice" / "bv").glob("dj_*.wav")))
    if {"dj", "audio"} & set(stages) and "DJ_TTS" not in env and bv_used:
        return ("這支片用過 BreezyVoice 念 DJ 口白（有 out/bv.json 或 out/voice/bv/）：含 dj 或 audio 的 film 都要帶 --env DJ_TTS=breezyvoice，"
                "否則 dj 會改用 Ming、audio 會去讀 out/voice/ming；確定改回 Ming 就帶 --env DJ_TTS=ming")
    shots = sorted(d for d in (fd / "out" / "h3").iterdir() if d.is_dir()) if (fd / "out" / "h3").is_dir() else []
    made = [d for d in shots if (d / "clip.mp4").is_file()]
    only = (env.get("ONLY") or os.environ.get("ONLY") or "").split()
    if "h3" in stages and made:
        # After a fresh machine took the whole out/ again, clip and spec times are scrambled until it stops: upstream may
        # reshoot every shot, or skip a listed one whose old clip looks newer. Only a missing clip.mp4 is certain.
        todo = [d.name for d in shots if (d / "spec.json").is_file() and not (d / "clip.mp4").is_file()]
        if not only:
            return (f"這支片已經有 {len(made)} 鏡拍好：含 h3 的 film 要用 --env \"ONLY=<鏡號> …\" 列出這次要拍的鏡，"
                    "不列的話機器重開過時檔案時間是亂的，可能整批重拍。要重拍的鏡先用 local_film_setup.py colab forget 移開它的 out/h3/<鏡號>/clip.mp4。"
                    f"現在還沒有 clip.mp4 的鏡（{len(todo)} 鏡）：{' '.join(todo) or '（沒有）'}")
        still = [name for name in only if (fd / "out" / "h3" / name / "clip.mp4").is_file()]
        if still:
            return (f"ONLY 裡這幾鏡還留著舊的 clip.mp4：{' '.join(still)}。檔案時間亂掉時上游可能當成已拍好而跳過。"
                    f"要重拍就先 local_film_setup.py colab forget <片資料夾> " + " ".join(f"out/h3/{name}/clip.mp4" for name in still) + "，不重拍就從 ONLY 拿掉")
    if "audio" in stages:
        # upstream writes the best failed take, stops once, and then skips that line on every later run
        unreviewed = battle_unreviewed_lines(fd, env.get("DJ_TTS", "ming"))
        if unreviewed and not allow_review:
            return (f"這幾句 DJ 口白沒通過聽寫：{' '.join(unreviewed)}。改 battle.json 的 dj.tts 後用 local_film_setup.py colab forget 清掉一起重念，"
                    "或人實際聽過確認沒問題再帶 --env ALLOW_REVIEW=1")
    return None


def film_folder(repo: Path, args: list[str]) -> Path | None:
    """The folder named by the first positional argument of `film`."""
    i = 0
    while i < len(args):
        tok = args[i]
        if tok == "--env":
            i += 2
            continue
        if tok.startswith("-"):
            i += 1
            continue
        fd = Path(tok).expanduser()
        return fd if fd.is_absolute() else repo / fd
    return None


def film_is_battle(repo: Path, args: list[str]) -> bool:
    fd = film_folder(repo, args)
    return bool(fd and (fd / "battle.json").exists())


def colab_session_name(rest: list[str], idx: int) -> str:
    """The session colab_h3.py will use: --name before the subcommand, else its default."""
    for i, tok in enumerate(rest[:idx]):
        if tok == "--name" and i + 1 < idx:
            return rest[i + 1]
        if tok.startswith("--name="):
            return tok.split("=", 1)[1]
    return "h3"


def colab_exec(cli: str, session: str, code: str, marker: str, tries: int = 3) -> str | None:
    """Text after `marker` from Python run on the VM. "" when the machine is gone, None when it could not be reached."""
    for attempt in range(tries):
        if attempt:
            time.sleep(5)
        try:
            done = subprocess.run([cli, "exec", "-s", session], input=code, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300, env=colab_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        output = done.stdout + done.stderr
        if marker in output:
            return output.split(marker, 1)[1].lstrip(" \n")
        if SESSION_GONE.search(output):
            return ""
    return None


def read_film_log(cli: str, session: str) -> tuple[str, str | None]:
    """(state, log): state is "ok", "none" (the machine has no film.log), "gone" (no machine) or "unreachable"."""
    code = ("import os\np = '/content/film.log'\n"
            f"print({FILM_LOG_MARK!r} + ('|' if os.path.exists(p) else '-'))\n"
            "print(open(p, errors='replace').read() if os.path.exists(p) else '')\n")
    answer = colab_exec(cli, session, code, FILM_LOG_MARK)
    if answer is None:
        return "unreachable", None
    if not answer:
        return "gone", None
    if answer[0] != "|":
        return "none", None
    return "ok", answer[1:].lstrip("\n")


def fetch_film_log(cli: str, session: str) -> str | None:
    return read_film_log(cli, session)[1]


def echo(text: str) -> None:
    """Print text that came from upstream; a console codepage must not be able to stop the run halfway."""
    encoding = sys.stdout.encoding or "utf-8"
    sys.stdout.write(text.encode(encoding, "replace").decode(encoding))
    sys.stdout.flush()


def film_pending_file(home: Path, repo: Path, fd: Path) -> Path:
    """Exists while a film's out/ may be newer on the VM than here: from upstream's upload until out/ is back."""
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    return home / "film-pending" / (rel.replace("/", "__") + ".json")


def read_pending(path: Path) -> dict:
    try:
        info = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        info = None
    return info if isinstance(info, dict) else {}


def pull_command(session: str, rel: str) -> str:
    return "local_film_setup.py colab " + (f"--name {session} " if session != "h3" else "") + f"pull {rel}"


def film_pending_error(home: Path, repo: Path, fd: Path) -> str | None:
    """STOP reason for a new `film` while the last one's out/ has not come back, or None."""
    pending = film_pending_file(home, repo, fd)
    if not pending.is_file():
        return None
    info = read_pending(pending)
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    return (f"上一次 film（session {info.get('session', 'h3')}，{info.get('started', '時間不明')} 開始上傳）的 out/ 沒有同步回本機。"
            "重跑會用本機的舊檔蓋掉雲端剛做好的新檔，雲端若還在跑也會兩支一起跑。"
            f"先執行 {pull_command(str(info.get('session', 'h3')), rel)}，它會等雲端跑完再拿回來，雲端沒東西時直接放行")


def stop_pending_error(home: Path, session: str) -> str | None:
    """STOP reason for `local_film_setup.py colab stop` while a film on that machine has not brought out/ back, or None."""
    folder = home / "film-pending"
    infos = [{**read_pending(f), "file": f.name} for f in sorted(folder.glob("*.json"))] if folder.is_dir() else []
    films = [i.get("film", i["file"]) for i in infos if str(i.get("session", "h3")) == session]
    if not films:
        return None
    return (f"這台機器（session {session}）上還有片的 out/ 沒有同步回本機：{'、'.join(films)}。stop 之後雲端那份就沒了。"
            f"先執行 {pull_command(session, films[0])}（每支片各跑一次）；確定不要雲端的成果，把工具資料夾 film-pending/ 裡對應的檔移到垃圾桶再 stop")


def prepare_film_log(cli: str, session: str) -> str:
    """"ready" once the last run's film.log is moved aside, "running" while a film is still going, else "gone" or "unreachable".

    Upstream empties the log only when the new run starts, so after an upload that was cut short `local_film_setup.py colab pull` would
    otherwise read the last run's FILM_EXIT and report it as this one.
    """
    code = ("import os\np = '/content/film.log'\n"
            "busy = os.path.exists(p) and 'FILM_EXIT' not in open(p, errors='replace').read()\n"
            "if os.path.exists(p) and not busy:\n    os.replace(p, '/content/film.prev.log')\n"
            f"print({PREP_MARK!r} + ('RUNNING' if busy else 'READY'))\n")
    answer = colab_exec(cli, session, code, PREP_MARK)
    if answer is None:
        return "unreachable"
    if not answer:
        return "gone"
    return "running" if answer.startswith("RUNNING") else "ready"


def keep_awake() -> None:
    """macOS: no idle sleep while this process waits; its polling is what keeps the Colab machine from being reclaimed."""
    tool = shutil.which("caffeinate") if sys.platform == "darwin" else None
    if tool:
        subprocess.Popen([tool, "-i", "-w", str(os.getpid())], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def save_film_log(fd: Path | None, log: str | None) -> None:
    if log is not None and fd is not None and (fd / "out").is_dir():
        (fd / "out" / "film.log").write_text(log, encoding="utf-8")
        echo(f"[local-ai-short-film] 雲端完整輸出存在 {fd / 'out' / 'film.log'}\n")


def wait_for_film_end(cli: str, session: str, minutes: int = 120) -> tuple[str, str | None]:
    """("ended" | "gone" | "none" | "timeout" | "unreachable", last log read).

    Asking every minute also keeps the machine from being reclaimed as idle. A read that fails is tried again until
    time runs out, so a passing network problem does not end the wait while the run is still going.
    """
    log, misses = None, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        state, current = read_film_log(cli, session)
        if state in ("gone", "none"):
            return state, log
        if current is None:
            misses += 1
            if log is None and misses >= 5:
                return "unreachable", None  # never got an answer: the colab command itself is failing
            continue
        log = current
        if FILM_EXIT_LINE.search(log):
            return "ended", log
    return "timeout", log


def sync_film_out(cli: str, session: str, repo: Path, fd: Path) -> bool:
    """Bring the VM's out/ back the way upstream's film does at its end (zip on the VM, download, unpack). Nothing is uploaded."""
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import os, shutil\n"
            f"out = os.path.join({json.dumps(root)}, 'out')\nzipped = '/content/film_out.zip'\n"
            "if os.path.exists(zipped):\n    os.remove(zipped)\n"
            "if os.path.isdir(out):\n    shutil.make_archive(zipped[:-4], 'zip', out)\n"
            f"print({SYNC_MARK!r} + ('OK' if os.path.isfile(zipped) else 'NONE'))\n")
    if not (colab_exec(cli, session, code, SYNC_MARK) or "").startswith("OK"):
        return False
    with tempfile.TemporaryDirectory() as temporary:
        local = Path(temporary) / "film_out.zip"
        for attempt in range(3):
            if attempt:
                time.sleep(10)
            try:
                done = subprocess.run([cli, "download", "-s", session, "/content/film_out.zip", str(local)], capture_output=True,
                                      text=True, encoding="utf-8", errors="replace", timeout=3600, env=colab_env())
            except (OSError, subprocess.TimeoutExpired):
                continue
            if "Downloaded" in done.stdout + done.stderr and local.is_file():
                break
        else:
            return False
        try:
            with zipfile.ZipFile(local) as archive:
                archive.extractall(fd / "out")
        except (OSError, zipfile.BadZipFile):
            return False
    return True


def judge_film(vm_exit: int, log: str | None, code: int) -> int:
    """Exit code once the stages have ended on the VM and out/ is back."""
    lines = (log or "").splitlines()
    if vm_exit != 0:
        tail = "\n".join(lines[-30:]) or "（抓不到雲端的 film.log，機器可能已被收回）"
        echo(f"STOP：雲端的階段失敗了（FILM_EXIT {vm_exit}），不要往下一段走。原因：\n{tail}\n")
        return 1
    if log is None:
        echo("STOP：抓不到雲端的 film.log，這一段的警告與沒拍出來的鏡無法確認。人工看過 out/ 每一鏡都在，再往下一段走。\n")
        return 1
    failed = [line for line in lines if FILM_SHOT_FAILURE.match(line)]
    if failed:
        echo("STOP：有鏡頭沒拍出來，不要往下一段走：\n" + "\n".join(failed) + "\n")
        return 1
    return code


def pull_film(cli: str, session: str, repo: Path, fd: Path, home: Path, minutes: int = 120, expect_run: bool = False) -> int:
    """Wait for the film on the VM to end, then bring out/ back.

    Running `film` again instead would upload the older local out/ files over the newer ones on the VM (upstream skips
    only files of the same size), so a paid retake such as a new clip.mp4 would be lost and then look up to date.
    """
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    again = pull_command(session, rel)
    pending = film_pending_file(home, repo, fd)
    keep_awake()
    echo(f"[local-ai-short-film] 等雲端這一段結束（最久 {minutes} 分鐘，每分鐘看一次，機器開著照常扣單元），結束後把 out/ 拿回本機。\n"
         if minutes > 1 else "[local-ai-short-film] 再看一次雲端的狀態。\n")
    state, log = wait_for_film_end(cli, session, minutes)
    if state == "gone":
        save_film_log(fd, log)
        pending.unlink(missing_ok=True)
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），out/ 沒有同步回本機，這一段的成果沒了，本機 out/ 停在上一次同步。"
             "重跑 film 會重做這些，要再花運算單元，先告訴使用者。\n")
        return 1
    if state == "none":
        pending.unlink(missing_ok=True)
        if expect_run:
            echo("STOP：雲端沒有這一段的紀錄（/content/film.log）：上傳後解壓或開跑那一步沒成功，這段沒有做，out/ 沒有同步回本機。"
                 "看上面上游的訊息處理後再跑 film。\n")
            return 1
        echo("[local-ai-short-film] 雲端機器上沒有 film 的紀錄（/content/film.log），沒有東西要拿回來。中間機器被收回或重開過的話，上一段沒拿回來的成果已經沒了，本機 out/ 停在上一次同步；可以再跑 film。\n")
        return 0
    if state == "unreachable":
        echo(f"STOP：連不上雲端機器（colab 指令一直失敗），out/ 沒有同步回本機。先用 local_film_setup.py colab status 確認，再執行 {again}；不要重跑 film。\n")
        return 1
    if state == "timeout":
        save_film_log(fd, log)
        echo("STOP：雲端還沒結束（或一直連不上），out/ 沒有同步回本機。一段跑滿 2 小時多半是卡住了，機器開著照常扣單元"
             "（G4 每小時約 8.9 單元），out/film.log 是目前的進度。把已經花的時間告訴使用者，由使用者決定："
             f"繼續等就問使用者要等多久，馬上執行 {again} --wait <分鐘>（沒有人在等的話機器閒置約 20 分鐘就會被收回）；放棄就把工具資料夾 film-pending/ 裡這支片的紀錄移到垃圾桶，"
             "再 local_film_setup.py colab stop，雲端的成果會跟著沒了。不要重跑 film，會用本機的舊檔蓋掉雲端的新檔。\n")
        return 1
    ended = int(FILM_EXIT_LINE.search(log).group(1))
    if not sync_film_out(cli, session, repo, fd):
        save_film_log(fd, log)
        echo(f"STOP：雲端已結束（FILM_EXIT {ended}），但下載失敗，out/ 沒有同步回本機。不要重跑 film；機器閒置約 20 分鐘會被收回，馬上再執行 {again}。\n")
        return 1
    pending.unlink(missing_ok=True)
    echo(f"[local-ai-short-film] out/ 已同步回 {fd / 'out'}。\n")
    save_film_log(fd, log)
    return judge_film(ended, log, 0)


def run_film(cli: str, cmd: list[str], repo: Path, stdin, session: str, fd: Path | None, home: Path) -> int:
    """Run colab_h3.py film and report what really happened on the VM."""
    pending = film_pending_file(home, repo, fd) if fd is not None else None
    keep_awake()
    if fd is not None:
        state = prepare_film_log(cli, session)
        if state != "ready":
            echo({"running": "STOP：雲端還有一段 film 沒跑完，不能再開一段。先用 local_film_setup.py colab pull <那支片的資料夾> 等它跑完、把 out/ 拿回來。\n",
                  "gone": "STOP：雲端機器不在（還沒 start，或已被收回），film 沒有開始。先 local_film_setup.py colab status 確認，要開機先報價。\n",
                  "unreachable": "STOP：連不上雲端機器，film 沒有開始。先用 local_film_setup.py colab status 確認再重跑。\n"}[state])
            return 2
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    vm_exit, gave_up, upload_failed, timed_out = None, False, False, False
    for line in proc.stdout:
        echo(line)
        if pending is not None and line.startswith(FILM_UPLOAD_LINE) and not pending.is_file():
            pending.parent.mkdir(parents=True, exist_ok=True)
            pending.write_text(json.dumps({"session": session, "film": fd.resolve().relative_to(repo.resolve()).as_posix(),
                                           "started": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False), encoding="utf-8")
        upload_failed = upload_failed or FILM_UPLOAD_FAILED in line
        gave_up = gave_up or any(mark in line for mark in FILM_POLL_GAVE_UP)
        timed_out = timed_out or FILM_POLL_GAVE_UP[1] in line
        found = FILM_EXIT_LINE.search(line)
        if found:
            vm_exit = int(found.group(1))
    code = proc.wait()
    if code != 0 and fd is not None and (gave_up or vm_exit is not None):
        # The stages started but upstream stopped before out/ came back: it gave up watching, or the download failed.
        echo("[local-ai-short-film] 上游沒有把 out/ 帶回本機，雲端可能還在跑。\n")
        return pull_film(cli, session, repo, fd, home, minutes=1 if timed_out else 120, expect_run=True)
    if vm_exit is None:
        # Stopped before the stages ended; upstream's own message is already on screen.
        if pending is not None and pending.is_file():
            if upload_failed:
                pending.unlink()
            else:
                echo("[local-ai-short-film] out/ 沒有同步回本機：雲端這一段可能已經開始。下一次 film 前先執行 local_film_setup.py colab pull（腳本會擋），雲端沒東西時它會直接放行。\n")
        return code
    if code == 0 and pending is not None:
        pending.unlink(missing_ok=True)  # upstream brought out/ back itself
    log = fetch_film_log(cli, session)
    save_film_log(fd, log)
    return judge_film(vm_exit, log, code)


def local_film_dir(repo: Path, arg: str) -> tuple[Path | None, str | None]:
    """The film folder named on the command line, or a STOP reason."""
    fd = Path(arg).expanduser()
    fd = fd if fd.is_absolute() else repo / fd
    try:
        fd.resolve().relative_to(repo.resolve())
    except ValueError:
        return None, f"片資料夾要放在副本底下（例如 pipeline/<片名>）：{arg}"
    if not fd.is_dir():
        return None, f"找不到片資料夾 {arg}（路徑以副本根為準，例如 pipeline/<片名>）"
    why = film_path_error(repo, fd)
    return (None, why) if why else (fd, None)


def vm_job_states(cli: str, session: str) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", {job: {"busy", "done", "tail", "fails"}}) for every job in SETUP_JOBS."""
    jobs = {job: list(spec) for job, spec in SETUP_JOBS.items()}
    code = ("import json, os, subprocess\n"
            f"jobs = {json.dumps(jobs)}\nout = {{}}\n"
            "for job, (pattern, log, done) in jobs.items():\n"
            "    busy = subprocess.run(['pgrep', '-f', pattern], capture_output=True).returncode == 0\n"
            "    text = open(log, errors='replace').read() if os.path.exists(log) else ''\n"
            "    fails = [l for l in text.splitlines() if 'FAILED' in l and (l.split() or [''])[0] not in ('OK', 'FAIL')][-10:]\n"
            "    out[job] = {'busy': busy, 'done': done in text, 'tail': text[-3000:], 'fails': fails}\n"
            f"print({JOB_MARK!r} + json.dumps(out))\n")
    answer = colab_exec(cli, session, code, JOB_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        jobs = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", jobs) if isinstance(jobs, dict) else ("unreachable", {})


def vm_job_state(cli: str, session: str, job: str) -> tuple[str, str, list[str]]:
    """("running" | "done" | "idle" | "gone" | "unreachable", end of its log, lines that report a failed step)."""
    status, jobs = vm_job_states(cli, session)
    if status != "ok":
        return status, "", []
    info = jobs.get(job) or {}
    state = "running" if info.get("busy") else "done" if info.get("done") else "idle"
    return state, str(info.get("tail", "")), [str(line) for line in info.get("fails", [])]


def wait_for_setup(cli: str, session: str, job: str, sub: str, minutes: int = 60) -> int:
    """Wait for an install or smoke that is still running on the VM instead of starting a second copy."""
    echo(f"[local-ai-short-film] 雲端上一次的 {sub} 還在跑（多半是前一次被中斷），不再起第二份，改成等它跑完"
         f"（最多 {minutes} 分鐘，機器開著照常扣單元）。\n")
    state, tail, fails = "running", "", []
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        state, text, found = vm_job_state(cli, session, job)
        tail, fails = text or tail, found or fails
        if state == "gone":
            echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回）。要再開機先報價、取得同意。\n")
            return 1
        if state in ("done", "idle"):
            break
    else:
        echo(f"STOP：等了 {minutes} 分鐘，雲端的 {sub} 還在跑，多半是卡住了，機器開著照常扣單元。最後的輸出：\n"
             + "\n".join(tail.splitlines()[-20:]) + "\n把已花的時間告訴使用者，由使用者決定繼續等或 local_film_setup.py colab stop。\n")
        return 1
    lines = tail.splitlines()
    if job == "smoke":
        echo("\n".join(line for line in lines if re.match(r"(OK|FAIL) |ALL OK|FAILED:", line)) + "\n")
        if "ALL OK" in tail and "FAILED:" not in tail:
            echo("[local-ai-short-film] 先前那次 smoke 已經跑完，全部 OK（只看雲端的紀錄，smoke_out 沒有下載）。\n")
            return 0
        echo("STOP：先前那次 smoke 沒有全部 OK，照上面的結果處理後再重跑 smoke。\n")
        return 1
    if fails:
        # upstream's own watcher stops at the first FAILED line, while install_full.sh goes on and still ends with FULL_DONE
        echo("STOP：先前那份安裝有步驟失敗，不能沿用：\n" + "\n".join(fails) + "\n處理原因後再跑 start（會重新安裝、再付一次安裝的單元，先問使用者）。\n")
        return 1
    if state == "done":
        if job == "full":  # what upstream's start writes after a full install, so a later batch --h3-only reuses it
            colab_exec(cli, session, f"open('/content/setup_h3.log', 'a').write('SETUP_DONE\\n')\nprint({JOB_MARK!r} + 'OK')\n", JOB_MARK)
        echo("[local-ai-short-film] 先前那份安裝已經完成，這台可以沿用。\n")
        return 0
    echo("STOP：先前那份安裝停了，但沒有完成。最後的輸出：\n" + "\n".join(lines[-30:])
         + "\n再跑一次 start 會重新安裝、再付一次安裝的單元，先問使用者。\n")
    return 1


def cmd_colab_pull(home: Path, repo: Path, rest: list[str], idx: int, cli: str) -> int:
    """Wait for the film on the VM to end and bring out/ back, without uploading anything or starting a machine."""
    args, wait = list(rest[idx + 1:]), None
    for i, tok in enumerate(args):
        if tok == "--wait" or tok.startswith("--wait="):
            value = tok.split("=", 1)[1] if "=" in tok else (args[i + 1] if i + 1 < len(args) else "")
            if not value.isdigit() or not 1 <= int(value) <= 240:
                print("STOP：--wait 要寫 1 到 240 的分鐘數，例如 --wait 30。")
                return 2
            wait = int(value)
            del args[i:i + (1 if "=" in tok else 2)]
            break
    if len(args) != 1:
        print("STOP：用法：local_film_setup.py colab pull <片資料夾> [--wait 分鐘]，例如 local_film_setup.py colab pull pipeline/<片名>。")
        return 2
    fd, why = local_film_dir(repo, args[0])
    if why:
        print(f"STOP：{why}。")
        return 2
    session = colab_session_name(rest, idx)
    pending = film_pending_file(home, repo, fd)
    if pending.is_file():
        recorded = str(read_pending(pending).get("session", session))
        if not any(tok == "--name" or tok.startswith("--name=") for tok in rest[:idx]):
            session = recorded
        elif recorded != session:
            print(f"STOP：這支片的中斷紀錄記的是 session {recorded}，這次指定的是 {session}；確認是哪一台機器再跑。")
            return 2
    minutes = 120
    try:
        started = dt.datetime.strptime(str(read_pending(pending).get("started", "")), "%Y-%m-%d %H:%M")
        minutes = max(1, 120 - int((dt.datetime.now() - started).total_seconds() // 60))
    except ValueError:
        pass
    if wait:
        minutes = wait  # the user chose to keep waiting this long
    elif minutes == 1:
        echo("[local-ai-short-film] 這一段開始上傳已經超過 2 小時，只再看一次雲端；要繼續等，問使用者等多久，再加 --wait <分鐘>。\n")
    return pull_film(cli, session, repo, fd, home, minutes=minutes)


def forget_targets(repo: Path, args: list[str]) -> tuple[Path | None, list[str], str | None]:
    """Film folder and file patterns for `local_film_setup.py colab forget`, or a STOP reason."""
    if len(args) < 2:
        return None, [], "用法：local_film_setup.py colab forget <片資料夾> <out/ 底下的檔案樣式…>，例如 local_film_setup.py colab forget pipeline/<片名> out/first/L06.png"
    fd, why = local_film_dir(repo, args[0])
    if why:
        return None, [], why
    for pattern in args[1:]:
        parts = pattern.split("/")
        if (parts[0] != "out" or len(parts) < 3 or any(part in ("", ".", "..") for part in parts)
                or set("\\?[]") & set(pattern)):
            return None, [], f"只能指定 out/ 底下子資料夾裡的檔案，萬用字元只收 *：{pattern}"
        if any("*" in part for part in parts[:-1]) or not parts[-1].replace("*", "") or "**" in pattern:
            return None, [], f"* 只能用在檔名，而且檔名要有固定的文字：{pattern}"
    return fd, args[1:], None


def cmd_colab_forget(home: Path, repo: Path, rest: list[str], idx: int, cli: str) -> int:
    """Delete chosen out/ files on the VM and set the local copies aside, so the next `film` makes them again."""
    fd, patterns, why = forget_targets(repo, rest[idx + 1:])
    if why:
        print(f"STOP：{why}。")
        return 2
    local_files = sorted({f for pattern in patterns for f in fd.glob(pattern) if f.is_file()})
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import glob, json, os\n"
            f"root = {json.dumps(root)}\npatterns = {json.dumps(patterns)}\n"
            "gone = sorted({f for p in patterns for f in glob.glob(os.path.join(glob.escape(root), p)) if os.path.isfile(f)})\n"
            "for f in gone:\n    os.remove(f)\n"
            f"print({FORGOT_MARK!r} + json.dumps([os.path.relpath(f, root) for f in gone]))\n")
    answer = colab_exec(cli, colab_session_name(rest, idx), code, FORGOT_MARK)
    if answer is None:
        print("STOP：連不上雲端機器，本機的檔沒有動。稍後重試，或確認機器還開著（local_film_setup.py colab status）。")
        return 2
    print("[local-ai-short-film] 機器已經不在，只處理本機的檔。" if answer == ""
          else f"[local-ai-short-film] 雲端刪除：{answer.splitlines()[0]}")
    keep = home / "forgotten" / fd.name / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    moved = 0
    for local in local_files:
        target = keep / local.relative_to(fd)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(local), str(target))
        moved += 1
    print(f"[local-ai-short-film] 本機移走 {moved} 個檔" + (f"到 {keep}（要救回就搬回原位）。" if moved else "。"))
    return 0


def film_voice_guard(repo: Path, rest: list[str], idx: int) -> str | None:
    """STOP reason for `colab film` on a film whose lines came from voice-reply, or None.

    film_voice_reply.py make leaves out/voice/vr/manifest.json. On such a film the upstream `voices` stage (also run
    when no stage is given) would speak the lines again with BreezyVoice and overwrite out/voice_picks.json, so it is
    refused; the stages that read the lines need a check.json whose ok is true and whose hashes still match.
    """
    pos, i, args, env_values = [], 0, rest[idx + 1:], {}
    while i < len(args):
        tok = args[i]
        if tok == "--":
            pos.extend(args[i + 1:])
            break
        if tok == "--env" or tok.startswith("--env="):
            kv = args[i + 1] if tok == "--env" and i + 1 < len(args) else tok.removeprefix("--env=")
            if not kv or kv.startswith("-") or kv == "--env":
                return "--env 需要完整的 KEY=VALUE 參數"
            if SECRET_ENV_NAME.search(kv.split("=", 1)[0]):
                return f"--env 不帶金鑰類變數到雲端機器：{kv.split('=', 1)[0]}"
            name, _, value = kv.partition("=")
            env_values[name] = value
            i += 2 if tok == "--env" else 1
            continue
        if tok in ("-h", "--help"):
            return None
        if tok.startswith("-"):
            return f"film 只接受完整的 --env 選項，拒絕縮寫或未知選項 {tok}"
        pos.append(tok)
        i += 1
    if not pos:
        return None
    bad_stage = next((s for s in pos[1:] if not re.fullmatch(r"[A-Za-z0-9_]+", s)), None)
    if bad_stage:
        return f"stage 名稱不合法：{bad_stage}（選項要放在 -- 前面）"
    fd = Path(pos[0]).expanduser()
    fd = fd if fd.is_absolute() else repo / fd
    try:
        fd.resolve().relative_to(repo.resolve())
    except ValueError:
        return f"片資料夾要放在副本底下（例如 pipeline/<片名>）：{pos[0]}"
    if not fd.is_dir():
        return f"找不到片資料夾 {pos[0]}（路徑以副本根為準，例如 pipeline/<片名>）"
    why = film_path_error(repo, fd)
    if why:
        return why
    if (fd / "battle.json").exists():
        return battle_film_error(fd, pos[1:], env_values)
    unknown = sorted(set(pos[1:]) - FILM_STAGES)
    if unknown:
        return (f"不認得的 stage：{' '.join(unknown)}（上游遇到全部不認得時會整條跑完，連 voices 一起）。"
                f"可用的有 {' '.join(sorted(FILM_STAGES))}")
    vr = fd / "out" / "voice" / "vr"
    if not (vr / "manifest.json").is_file():
        return None
    stages = pos[1:]
    if not stages or "voices" in stages:
        return ("這支片的台詞是 voice-reply 產生的；" + ("不給 stage 會連 voices 一起跑，" if not stages else "")
                + "voices 會改用 BreezyVoice 重念並蓋掉 out/voice_picks.json。stage 要明列且不含 voices，例如 h3，或 amb edl music ending cut review")
    if not VOICE_CHECKED_STAGES & set(stages):
        return None
    from film_voice_reply import checked_report_error
    return checked_report_error(fd)


def cmd_colab(args: argparse.Namespace) -> int:
    rest = [t for t in args.colab_args if t != "--yes"]
    approved = len(rest) != len(args.colab_args)
    if rest[:1] == ["--"]:
        rest = rest[1:]
    idx, refused = colab_subcommand(rest)
    if refused:
        print(f"STOP：{refused}。")
        return 2
    if idx is None:
        print("用法：colab [--name 名稱] <check|status|stop|start|batch|smoke|film|pull|forget|keepalive|full-setup|hybrid> [參數] [--yes]")
        return 2
    sub = "help" if rest[idx] in ("-h", "--help") else rest[idx]
    path, state = load_state(args.home)
    up = (state or {}).get("upstream") or {}
    repo = Path(up.get("path", "")) if up.get("path") else None
    if not repo or not (repo / "cloud" / "colab_h3.py").is_file():
        print("STOP：找不到含 cloud/colab_h3.py 的上游副本；先跑 install --tier colab。")
        return 2
    machines = 1
    if sub == "batch":
        why = batch_preflight_error(repo, rest[idx + 1:])
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "film":
        fd = film_folder(repo, rest[idx + 1:])
        why = film_voice_guard(repo, rest, idx) or (film_pending_error(args.home, repo, fd) if fd is not None else None)
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "stop":
        why = stop_pending_error(args.home, colab_session_name(rest, idx))
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "hybrid":
        if idx > 0:
            print("STOP：hybrid 不接受 --name；要換 session 名稱，改設環境變數 COLAB_NAME。")
            return 2
        tail, machines, why = parse_hybrid_machines(rest[idx + 1:])
        why = why or hybrid_machines_error(state, machines) or hybrid_preflight_error(repo, tail)
        if why:
            print(f"STOP：{why}。")
            return 2
        rest = rest[:idx + 1] + tail
    # Check the token before running the CLI at all (colab_cli_info would call `colab version`).
    if not find_colab_cli():
        print(f"STOP：找不到 colab 指令；重跑 install --tier colab，或 uv tool install {COLAB_PACKAGE}。")
        return 2
    if not colab_logged_in():
        # Without a cached token the CLI waits for a pasted code on stdin: never let an agent hang on it.
        print("STOP：Colab CLI 還沒登入。請使用者自己在終端機執行 colab usage，把印出的授權網址貼到瀏覽器"
              "（CLI 不會自己開），選有 Google AI 方案（或運算單元）的帳號、按允許，再把授權碼貼回終端機。")
        return 2
    if sub == "forget":
        return cmd_colab_forget(args.home, repo, rest, idx, find_colab_cli())
    if sub == "pull":
        return cmd_colab_pull(args.home, repo, rest, idx, find_colab_cli())
    if sub not in COLAB_FREE | {"help"}:
        cost = COLAB_COST.get(sub, "會開或保持 Colab 機器，依開機時間扣運算單元（G4 每小時約 8.9 單元）")
        if sub == "film" and film_is_battle(repo, rest[idx + 1:]):
            cost = BATTLE_FILM_COST
        if machines > 1:
            cost = f"同一帳號開 {machines} 台 G4，開著時合計約 20 單元／小時，每台各自開機；單台參考：{cost}"
        if not state.get("colab_h3_region_ack"):
            print("STOP：使用者還沒確認 MiniMax H3 授權地區風險（Colab G4 機房在美國／歐盟，屬授權排除地區）。"
                  "先讓使用者讀 references/colab-cloud.md〈授權地區〉，同意後執行 colab-ack --accept-h3-region-risk。")
            return 3
        if not approved:
            print(f"STOP：{sub} 會花 Colab 運算單元：{cost}。閒置約 20 分鐘會被收回；用完一定 local_film_setup.py colab stop。"
                  "把花費告訴使用者、取得同意後，同一行加 --yes 再執行。")
            return 3
        print(f"[local-ai-short-film] 已取得同意：{sub}（{cost}）")
    py = python_312()
    if not py:
        print("STOP：上游雲端腳本要 Python 3.12 以上，這台找不到。macOS：brew install python；"
              "Windows：winget install --id Python.Python.3.12 -e；或 uv python install 3.12。")
        return 2
    script = "hybrid_h3.py" if sub == "hybrid" else "colab_h3.py"
    if sub == "hybrid":
        del rest[idx]
    cmd = py + [str(repo / "cloud" / script)] + rest
    print("[local-ai-short-film] " + " ".join(cmd), flush=True)
    stdin = None if sys.stdin and sys.stdin.isatty() else subprocess.DEVNULL
    if machines > 1:
        print("[local-ai-short-film] 第二台的 session 名稱是 h3_2（有設 COLAB_NAME 時是 <COLAB_NAME>_2）；"
              "設了 HYBRID_KEEP=1 時兩台都要各自 stop。", flush=True)
    if sub in ("start", "full-setup", "smoke", "batch", "film"):
        # Upstream would start a second install (start, full-setup, batch) or fail against a half-installed machine
        # (smoke, film) while an interrupted earlier run is still going.
        status, jobs = vm_job_states(find_colab_cli(), colab_session_name(rest, idx))
        busy = [job for job in ("full", "h3", "smoke") if (jobs.get(job) or {}).get("busy")]
        if busy:
            keep_awake()
            label = {"full": "start", "h3": "start --h3-only", "smoke": "smoke"}[busy[0]]
            code = wait_for_setup(find_colab_cli(), colab_session_name(rest, idx), busy[0], label)
            if code or sub in ("start", "full-setup") or busy[0] == "smoke":
                return code
            echo(f"[local-ai-short-film] 接著跑 {sub}。\n")
    if sub == "film":
        return run_film(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx), film_folder(repo, rest[idx + 1:]), args.home)
    if sub not in COLAB_FREE | {"help"}:
        keep_awake()  # start, smoke, keepalive, batch and hybrid wait on the VM too; a sleeping computer stops the polling
    return subprocess.call(cmd, cwd=str(repo), env=hybrid_env(machines) if sub == "hybrid" else colab_env(), stdin=stdin)


def cmd_record_runtime(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"STOP：找不到 {path}，先跑 install。")
        return 1
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("mode") != "runtime-eligible":
        print(f"STOP：目前模式是 {state.get('mode')}，這台不是 runtime 可安裝的版本，不記錄。")
        return 2
    log = Path(args.smoke_log)
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    # upstream smoke_test.py ends with "ALL OK", or prints FAIL lines and "FAILED: [...]"
    if "ALL OK" not in text or re.search(r"\bFAIL", text):
        print(f"STOP：{log} 沒有 ALL OK 或含 FAIL；smoke_test 全部 OK 才能記錄。")
        return 2
    state.update(runtime_installed=True, smoke_log=str(log),
                 runtime_verified_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄 runtime 安裝完成：{path}")
    return 0


def default_tools_dir() -> Path:
    return Path(os.environ.get("AI_TOOLS") or "C:/AI/tools")


def set_state_field(home: Path, **fields) -> None:
    path = home / STATE_FILE
    if not path.is_file():
        return
    state = json.loads(path.read_text(encoding="utf-8"))
    state.update(fields)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def groq_key_present() -> bool:
    if os.environ.get("GROQ_API_KEY", "").strip():
        return True
    key = Path.home() / ".codex" / "secrets" / "groq_api_key"
    return key.is_file() and key.stat().st_size > 0


def cmd_groq_pick(args: argparse.Namespace) -> int:
    tools = args.tools_dir
    target, original = tools / "breezyvoice_pick.py", tools / "breezyvoice_pick_local.py"
    ours = Path(__file__).resolve().parent / "groq_pick.py"
    if not target.is_file():
        print(f"STOP：找不到 {target}。runtime 還沒裝好（或 AI_TOOLS 指錯），先照 AGENT_SETUP.md 裝完。")
        return 2
    installed = GROQ_MARKER in target.read_text(encoding="utf-8", errors="replace")
    key = "有" if groq_key_present() else "沒有（會全部改用本機 faster-whisper）"
    if args.action == "status":
        stale = installed and target.read_bytes() != ours.read_bytes()
        print(f"挑音聽寫：{'Groq 優先' if installed else '上游原版（本機 faster-whisper）'}；Groq 金鑰：{key}"
              + ("；這台的 Groq 版比 skill 舊，要更新：重跑 groq-pick --enable" if stale else ""))
        return 0
    if args.action == "enable":
        if not installed:
            if "WhisperModel" not in target.read_text(encoding="utf-8", errors="replace"):
                print(f"STOP：{target} 不像上游的挑音程式，不覆蓋。")
                return 2
            shutil.copy2(target, original)
        elif not original.is_file():
            print(f"STOP：{target} 已是 Groq 版，但找不到原版 {original.name}；請重新複製上游 tools 後再啟用。")
            return 2
        shutil.copy2(ours, target)
        set_state_field(args.home, groq_pick="enabled")
        print(f"已啟用 Groq 優先挑音：{target}（原版保留為 {original.name}）。Groq 金鑰：{key}")
        return 0
    if not installed:
        print("挑音聽寫本來就是上游原版，不用還原。")
        set_state_field(args.home, groq_pick="disabled")
        return 0
    if not original.is_file():
        print(f"STOP：找不到原版 {original}，無法還原；請重新複製上游 tools。")
        return 2
    shutil.move(str(original), str(target))
    set_state_field(args.home, groq_pick="disabled")
    print(f"已還原上游挑音程式：{target}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["colab"]:
        # Pass everything after `colab` to the upstream script untouched (it has its own options).
        rest, home = argv[1:], default_home()
        if rest[:1] == ["--home"] and len(rest) > 1:
            home, rest = Path(rest[1]).expanduser(), rest[2:]
        return cmd_colab(argparse.Namespace(home=home, colab_args=rest))
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("colab", help="run upstream cloud/colab_h3.py: colab [--home DIR] <colab_h3 args> [--yes]")
    for name in ("detect", "install", "status", "record-runtime", "groq-pick", "colab-ack"):
        p = sub.add_parser(name)
        p.add_argument("--home", type=lambda v: Path(v).expanduser(), default=default_home(),
                       help="where tier repos and install-state.json live (env LOCAL_AI_FILM_HOME)")
        if name in ("detect", "install"):
            p.add_argument("--assume-hardware", metavar="JSON",
                           help="test only: use this hardware instead of probing, e.g. "
                                '\'{"os":"Windows","vram_gb":16,"ram_gb":32,"disk_free_gb":400}\'')
        if name == "detect":
            p.add_argument("--json", action="store_true")
        if name == "install":
            p.add_argument("--tier", default="auto", choices=["auto", *ALL_TIERS])
            p.add_argument("--dry-run", action="store_true")
            p.add_argument("--no-cli", action="store_true", help=f"colab tier: do not run uv tool install {COLAB_PACKAGE}")
            p.add_argument("--colab-cli", action="store_true",
                           help="local tiers: also install the Colab CLI (for hybrid local + Colab H3 runs)")
        if name == "colab-ack":
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--accept-h3-region-risk", action="store_true",
                              help="record that the user read and accepted the MiniMax H3 licence-region risk of Colab")
            mode.add_argument("--revoke", action="store_true")
        if name == "groq-pick":
            mode = p.add_mutually_exclusive_group(required=True)
            mode.add_argument("--enable", dest="action", action="store_const", const="enable")
            mode.add_argument("--disable", dest="action", action="store_const", const="disable")
            mode.add_argument("--status", dest="action", action="store_const", const="status")
            p.add_argument("--tools-dir", type=Path, default=default_tools_dir(),
                           help="runtime tools folder (env AI_TOOLS, default C:\\AI\\tools)")
        if name == "record-runtime":
            p.add_argument("--smoke-log", required=True, help="saved output of the upstream smoke_test.py run")
    args = parser.parse_args(argv)
    commands = {"detect": cmd_detect, "install": cmd_install, "status": cmd_status,
                "record-runtime": cmd_record_runtime, "groq-pick": cmd_groq_pick, "colab-ack": cmd_colab_ack}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
