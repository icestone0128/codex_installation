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
  runpod-ack      record that the user accepted the MiniMax H3 licence-region risk of RunPod pods
  runpod          run the upstream cloud/runpod_h3.py (Colab has no G4: rent a RunPod GPU with the
                  user's own prepaid account); start/batch need runpod-ack and --yes, batch also needs
                  --stop-after or --keep-running; the API key is read from ~/.codex/secrets/runpod_api_key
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
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL_VERSION = "0.7.0"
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
    "batch": "機器不在或還沒裝好時先整套安裝（約 10.5 分鐘、約 1.5 單元；加 --h3-only 只裝 H3，約 0.55 單元）；之後 H3 每鏡約 0.07–0.1 單元（只裝 H3 時 30 鏡約 3 單元含開機）",
    "smoke": "全雲端 smoke test 約 13 分鐘、約 2 單元",
    "film": "全雲端做完一支範本短片（含安裝）約 54 分鐘、約 8 單元",
    "keepalive": "保持開機每小時約 8.9 單元",
    "hybrid": "本機＋Colab 一起跑：雲端只裝 H3，舊分配方式 34 鏡實測約 2 單元（現在雲端預留約三分之二，可能略多）",
}
# RunPod fallback (upstream cloud/runpod_h3.py, added 2026-11-13): real money from the user's prepaid RunPod balance.
RUNPOD_FREE = {"check", "status", "stop"}
RUNPOD_PAID = {"start", "batch"}
RUNPOD_GPUS = {"5090": (1.39, 70), "pro6000": (2.82, 59)}  # upstream 2026-11-13: US$/hour, seconds per 5 s DMAD shot
RUNPOD_BOOT_MIN = 4  # upstream: rent + install + 55 GB of models, about 4 minutes every time (models die with the pod)
RUNPOD_KEEP = "--keep-running"
RUNPOD_KEY_FILE = Path.home() / ".codex" / "secrets" / "runpod_api_key"
RUNPOD_UPSTREAM_STATE = Path.home() / ".shanshiba_runpod.json"  # upstream remembers one pod here; stop deletes it
RUNPOD_MIN_DISK = 100  # upstream default 120 GB: 55 GB of models + torch/ComfyUI; smaller fails only after billing starts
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
# Stages that record, mix or film to the DJ lines (specs and h3 shoot to the mixed audio, cut and later use it).
BATTLE_DJ_USERS = {"dj", "audio", "specs", "h3", "cut", "review", "srt"}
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
# A session name that every terminal takes as is (cmd, PowerShell, sh): printed commands need no quoting, and no leading -
SAFE_SESSION = re.compile(r"\w[\w.-]*")
FILM_LOG_MARK = "FILM_LOG_BEGIN"
SYNC_MARK = "FILM_OUT_ZIP "
PREP_MARK = "FILM_PREP "
# google-colab-cli prints "[colab] Session 'h3' not found." or "... appears to be lost (404/401)"; older text kept too.
SESSION_GONE = re.compile(r"Session not found|[Ss]ession '[^']*' (not found|appears to be lost)")
# Upstream prints the first line just before it uploads (from then on the VM may hold newer out/ files than this
# computer); the second means the upload failed, so nothing on the VM changed.
FILM_UPLOAD_LINE = "[film] 上傳 "
FILM_UPLOAD_FAILED = "上傳失敗："
FORGOT_MARK = "FORGOT "
STATE_MARK = "VM_STATE "
SMOKE_MARK = "SMOKE_OUT "
BATCH_MARK = "BATCH_STATE "
# Upstream's start, full-setup and smoke start these with nohup without looking whether an interrupted earlier run is
# still going; a second copy downloads the same models again, and install_full.sh kills every running ComfyUI.
# Each is busy while its process is there and its log has no end marker yet: install_full.sh starts ComfyUI from a
# subshell that keeps the script's command line for as long as ComfyUI runs, so the process alone stays found.
SETUP_SCRIPTS = {"full": ("install_full.sh", "/content/install_full.log", "FULL_DONE"),
                 "h3": ("setup_h3.py", "/content/setup_h3.log", "SETUP_DONE"),
                 "smoke": ("smoke_test.py", "/content/smoke.log", "Watch setup/smoke_out"),
                 "batch": ("run_batch.py", "", "")}
GUARDED_SUBS = ("start", "full-setup", "smoke", "batch", "film")
FAILS_OK_FILE = "/content/setup_fails_ok"
# Upstream's film runs `sh -c '... make_film.py ... > /content/film.log 2>&1; echo FILM_EXIT $? >> /content/film.log'`:
# that shell lives exactly as long as the run, so its command line tells a running film from one that was killed.
FILM_PROC = "echo FILM_EXIT"
ACCEPT_FAILS = "--accept-setup-failures"
BATCH_UPLOAD_LINE = re.compile(r"\[batch\] \d+ 鏡，上傳 ")
BATCH_DONE_LINE = "[batch] 完成 "
BATCH_POLL_MISS = "[batch] 查進度沒拿到回應"
UPLOAD_RETRY_LINE = "[colab] 上傳失敗（第"  # upstream's upload() before it sends the same file again
# One upload try may take 1800 seconds; after a retry line, wait this long before calling a run missing. Retries that
# upstream's cx() makes on its own (502/503, dropped connections) print nothing, so they are not seen here.
UPLOAD_QUIET = 2400
FILM_STATE_MARK = "FILM_STATE "
BATCH_JOB_LINE = re.compile(r"^   \S+: (OK|FAIL) ")
G4_UNITS_PER_HOUR = 8.9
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


def next_steps(mode: str, tier: dict, upstream: dict, ev: dict, cli: dict | None = None, home: Path | None = None) -> list[str]:
    path = upstream["path"] if upstream else f"<home>/{repo_name(tier)}"
    if mode == "colab":
        cli = cli or {}
        steps = [f"已備妥 Colab 版：{path}"]
        if cli.get("dry_run"):
            steps = [f"實際 install 會 clone Colab 版到 {path}"
                     + (f"，並用 uv tool install -U {COLAB_PACKAGE} 安裝 Colab CLI（要先有 uv）。" if cli.get("want_cli")
                        else "；加了 --no-cli，不安裝 Colab CLI。")]
        elif not cli.get("path"):
            steps.append(f"還沒有 Colab CLI：裝好 uv 後重跑 {tool_command('install', '--tier colab', home)}，或自己執行 uv tool install {COLAB_PACKAGE}。")
        elif not cli.get("logged_in"):
            steps.append("Colab CLI 已安裝、還沒登入：請使用者自己在終端機執行 colab usage。它只會印出一條授權網址、"
                         "不會自己開瀏覽器：把網址貼到瀏覽器，選有 Google AI 方案（或已買運算單元）的帳號、按允許，"
                         "再把頁面上的授權碼貼回終端機。Agent 不經手授權碼。")
        steps += [
            f"登入後：{tool_command('colab', 'check', home)} 會顯示餘額（不花單元）；是 0 單元就先別開機，"
            "原因見 references/colab-cloud.md〈常見狀況〉。",
            "第一次開 Colab 跑 H3 前：先讓使用者讀 references/colab-cloud.md 的授權地區說明，"
            f"使用者同意後執行 {tool_command('colab-ack', '--accept-h3-region-risk', home)}。",
            f"每次開機、跑批次、全雲端做片都要先報花費並取得同意，才加 --yes；用完一定 {tool_command('colab', 'stop', home)}。",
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
        for line in next_steps(mode, tier, {}, ev, {"dry_run": True, "want_cli": want_cli}, home=args.home):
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
                  f"Windows 用 winget install --id astral-sh.uv -e，裝好後重跑 {install_rerun(args, mode)}")
        if cli.get("needs_windows_patch"):
            print("  ! Colab CLI 在 Windows 上仍因 termios 啟動失敗：用 Python 3.12 以上執行副本裡的 cloud/colab_cli_windows_patch.py")
    print(f"狀態檔：{path}")
    print("=== 下一步 ===")
    for line in next_steps(mode, tier, upstream, ev, cli, home=args.home):
        print(line)
    tail = ""
    if cli is not None:
        tail = f" cli={'ok' if cli.get('path') else 'missing'} login={'yes' if cli.get('logged_in') else 'no'}"
    print(f"RESULT mode={mode} tier={tier['id']} commit={upstream['commit'][:7]}{tail}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"尚未安裝：找不到 {path}。先跑 {tool_command('install', '', args.home)}。")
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
        cli_flag = " --colab-cli" if state.get("colab_cli") and state.get("mode") != "colab" else ""
        again = tool_command("install", f"--tier {state.get('selected_tier', 'auto')}{cli_flag}", args.home)
        print("上游狀態：" + ("已是最新" if head == local else f"上游有新 commit {head[:7]}，重跑 {again} 可以更新{reinstall_note(state)}"))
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
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '--tier colab', args.home)}。")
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
    i, named = 0, 0
    while i < len(rest):
        tok = rest[i]
        if tok == "--name" or tok.startswith("--name="):
            named += 1
            if named > 1:
                return None, "--name 只能寫一次（腳本看第一個、上游用最後一個，會檢查一台卻操作另一台）"
            i += 2 if tok == "--name" else 1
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
    """batch and hybrid run with the upstream copy as cwd, so relative paths start there (upstream expands no ~)."""
    path = Path(token)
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


def batch_specs(args: list[str]) -> list[str]:
    """The spec paths of a `colab batch` command line, in the order upstream gives them job numbers."""
    specs, i = [], 0
    while i < len(args):
        tok = args[i]
        if tok in BATCH_VALUE_OPTIONS:
            i += 2
            continue
        if not tok.startswith("-"):
            specs.append(tok)
        i += 1
    return specs


def batch_jobs(repo: Path, args: list[str]) -> dict[str, str]:
    """Upstream's job id for each spec (same numbering and naming as colab_h3.py batch) -> the folder its outputs go to."""
    jobs = {}
    for n, tok in enumerate(batch_specs(args)):
        spec = copy_relative(repo, tok).resolve()
        jid = f"{n:03d}_" + re.sub(r"[^A-Za-z0-9_-]", "_", spec.parent.name if spec.name == "spec.json" else spec.stem)[:40]
        jobs[jid] = str(spec.parent if spec.name == "spec.json" else spec.with_suffix(""))
    return jobs


def batch_preflight_error(repo: Path, args: list[str]) -> str | None:
    """STOP reason found before `colab batch` boots a VM, or None; upstream reads the specs only after booting."""
    specs = batch_specs(args)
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
        return ("這些鏡已經有 clip.mp4，上游會跳過它們，但要不要開雲端是照接力鏡以外的鏡數算：" + "、".join(done)
                + "。從清單拿掉；要重拍就先把舊的 clip.mp4 改名，並改 spec 的 seed")
    return comfy_error()


def film_path_error(repo: Path, fd: Path) -> str | None:
    """STOP reason when the film folder's path cannot go into upstream's unquoted VM commands, or None."""
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    if SAFE_FILM_PATH.fullmatch(rel):
        return None
    return f"片資料夾路徑只能有文字、數字與 _ - . /（上游的雲端指令沒有加引號，空白、括號、& 會讓它壞掉或跑錯資料夾）：{rel}"


def battle_unreviewed_lines(fd: Path, engine: str, lines=None) -> list[str]:
    """DJ lines whose picked take failed the listening check and whose file is still what `audio` would mix in. Given
    battle.json's dj.lines (a non-empty dict), only those lines: `audio` mixes only them, and a renamed line's old note
    is moot (rap-battle's dj_redo.py keeps such notes and refuses a line battle.json does not have)."""
    lines = lines if isinstance(lines, dict) and lines else None
    voice = fd / "out" / "voice" / ("ming" if engine == "ming" else "bv")
    try:
        picks = json.loads((voice / ("asr_picks.json" if engine == "ming" else "picks.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(picks, dict):
        return []
    return sorted(name for name, pick in picks.items()
                  if isinstance(pick, dict) and pick.get("needs_review") and (voice / f"{name}.wav").is_file()
                  and (lines is None or (name.startswith("dj_") and name[3:] in lines)))


def battle_cut_lines(fd: Path, lines) -> list[str]:
    """Ming DJ lines of battle.json that upstream gave up on because every candidate was cut short: a failed ASR note
    and no take at all, which `audio` cannot mix and ALLOW_REVIEW cannot let through."""
    voice = fd / "out" / "voice" / "ming"
    try:
        picks = json.loads((voice / "asr_picks.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(picks, dict) or not isinstance(lines, dict):
        return []
    return sorted(name for name, pick in picks.items() if isinstance(pick, dict) and pick.get("needs_review")
                  and name.startswith("dj_") and name[3:] in lines and not (voice / f"{name}.wav").is_file())


def dj_timing_used(fd: Path) -> bool:
    """The film ran upstream dj_align.py or dj_pause.py (their files sit in out/voice/ming), or dj_redo.py recorded pauses
    for it (a new DJ voice clears the files, the settings stay)."""
    voice = fd / "out" / "voice" / "ming"
    return ((voice / "dj_align.json").is_file() or (voice / "dj_align_orig.json").is_file() or any(voice.glob("dj_*_orig.wav"))
            or bool(dj_recorded_pauses(fd)))


def dj_recorded_pauses(fd: Path) -> dict[str, list]:
    """Lines with a pause recorded in dj_redo.py's settings, and the pause."""
    pauses = dj_redo_ledger(fd).get("pauses")
    if not isinstance(pauses, dict):
        return {}
    return {name: entry["args"] for name, entry in pauses.items()
            if isinstance(entry, dict) and isinstance(entry.get("args"), list) and entry["args"]}


def dj_broken_files(fd: Path, env: dict[str, str]) -> list[str]:
    """pause_settings.json, and for Ming asr_picks.json, when the file is there but is not a JSON object. The guard reads
    both as empty otherwise, which would let a film through that rap-battle's dj_redo.py itself stops on."""
    voice = fd / "out" / "voice" / "ming"
    names = ["pause_settings.json"] + (["asr_picks.json"] if env.get("DJ_TTS", "ming") == "ming" else [])
    broken = []
    for name in names:
        if not (voice / name).is_file():
            continue
        try:
            ok = isinstance(json.loads((voice / name).read_text(encoding="utf-8")), dict)
        except (OSError, ValueError):
            ok = False
        if not ok:
            broken.append(name)
    return broken


def dj_redo_ledger(fd: Path) -> dict:
    """rap-battle dj_redo.py's out/voice/ming/pause_settings.json, or {} when it is missing or unreadable."""
    try:
        data = json.loads((fd / "out" / "voice" / "ming" / "pause_settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def dj_take_matches(fd: Path, name: str, hashes) -> bool:
    """True when hashes[name] is the sha256 of the line's recording in out/voice/ming now."""
    wav = fd / "out" / "voice" / "ming" / f"dj_{name}.wav"
    want = hashes.get(name) if isinstance(hashes, dict) else None
    return isinstance(want, str) and bool(want) and wav.is_file() and hashlib.sha256(wav.read_bytes()).hexdigest() == want


# rap-battle's dj_redo.py runs where the Voice environment is. Both trips replace a whole folder: a merge leaves the
# other side's old takes and pause originals, which dj_redo.py would then cut from.
# The way back brings out/voice/ming, and battle.json when it was edited there (dj_redo.py asks for a new dj.tts when a line
# fails the ASR check again): the next trip over replaces that computer's folder. The wording names no dj.tts, since the
# hint for a run that only crashed must not suggest new text.
DJ_REDO_BRING_BACK = "做完用那台的 out/voice/ming 整個取代這台的（先把這台的移走，不要合併）；在那台改過 battle.json 的話，也把它帶回來蓋掉這台的"
DJ_REDO_ELSEWHERE = ("本機 runtime 在別台電腦的話，把這台的片資料夾整個帶過去、取代那台的舊資料夾（先把那台的移走，不要合併：合併會留下那台的舊口白與插停頓的原檔），"
                     "在那台用它的路徑跑同一支工具，" + DJ_REDO_BRING_BACK)


def dj_redo_command(fd: Path, keys: str) -> str:
    """rap-battle's dj_redo.py for this film, with full paths so it runs as printed from any folder."""
    tool = Path(__file__).resolve().parents[2] / "rap-battle" / "scripts" / "dj_redo.py"
    where = shell_arg(str(tool)) if tool.is_file() else "<rap-battle skill 資料夾>/scripts/dj_redo.py"
    return f"{'py -3' if on_windows() else 'python3'} {where} {shell_arg(str(fd.resolve()))} {keys}"


def battle_film_error(fd: Path, stages: list[str], env: dict[str, str] | None = None, session: str = "h3",
                      rel: str = "<片資料夾>") -> str | None:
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
    pending = dj_redo_ledger(fd).get("pending")
    if isinstance(pending, dict) and set(stages) & BATTLE_DJ_USERS:
        redo = pending.get("mode") == "redo"
        again = " ".join(pending.get("keys") or []) if redo else "--rebuild"
        failed = pending.get("failed") if isinstance(pending.get("failed"), dict) else {}
        cut = pending.get("cut") if isinstance(pending.get("cut"), list) else []
        stopped = redo and pending.get("stage") == "dj" and bool(failed or cut)
        # dj_redo keeps exactly the takes a person heard, and only while no line is unfinished or cut short
        heard_ok = (stopped and bool(failed) and not (pending.get("missing") or pending.get("early") or cut)
                    and all(dj_take_matches(fd, k, failed) for k in failed))
        return (f"上一次 dj_redo（{'重念 ' + again if redo else again}）還沒做完：DJ 口白、對齊或停頓還沒弄好，"
                f"含 {' '.join(s for s in stages if s in BATTLE_DJ_USERS)} 的 film 先不要跑。在有本機 runtime（Voice 環境）的電腦上用同一個指令接著做："
                f"{dj_redo_command(fd, again)}"
                + (f"（上一次停在聽寫沒過或候選全被判句尾截斷：{'、'.join([*failed, *cut])}，先改 battle.json 那幾句的 dj.tts 再跑"
                   + ("；人實際聽過沒過的那幾句、確定只是聽寫聽錯，就不用改，在同一個指令加 --allow-review" if heard_ok else "") + "）"
                   if stopped else "")
                + f"；做完再下 colab film。要放棄這一輪、把檔案放回開始前的樣子，就跑 {dj_redo_command(fd, '--abandon')}。"
                + DJ_REDO_ELSEWHERE)
    # after the unfinished-run check: dj_redo.py itself sets aside an asr_picks.json upstream left half written during its run
    broken = dj_broken_files(fd, env) if set(stages) & BATTLE_DJ_USERS else []
    if broken:
        used = " ".join(s for s in stages if s in BATTLE_DJ_USERS)
        return "；".join(
            (f"out/voice/ming/pause_settings.json 壞了（不是 JSON 物件；dj_redo 都是寫好暫存檔才換上，多半是手動改過或磁碟出錯）：讀不出 dj_redo 記下的停頓與還沒做完的一輪，"
             f"含 {used} 的 film 先不要跑。改回正確的 JSON；救不回來就把它移到別處，dj_redo 會忘記記下的停頓與還沒做完的一輪"
             "（那一輪開始前的舊檔在片資料夾旁的 .dj_redo_backup/，插過停頓的句子之後要重新給 --pause）")
            if name == "pause_settings.json" else
            (f"out/voice/ming/asr_picks.json 壞了（多半是上游寫聽寫結果時被中斷）：看不出哪幾句沒過聽寫，含 {used} 的 film 先不要跑。"
             "把它移到別處；移走後已經念好的句子都沒有聽寫紀錄，不確定有沒有過聽寫的句子要重念（跑過 dj_align.py 或 dj_pause.py 的片在本機 runtime 用 "
             f"{dj_redo_command(fd, '<key…>')}，其他照 rap-battle 說明清掉重念），或由人實際聽過確認沒問題")
            for name in broken)
    # out/bv.json (the dj job list) and out/voice/bv/picks.json stay when the lines themselves are forgotten
    bv_used = ((fd / "out" / "bv.json").is_file() or (fd / "out" / "voice" / "bv" / "picks.json").is_file()
               or any((fd / "out" / "voice" / "bv").glob("dj_*.wav")))
    if {"dj", "audio"} & set(stages) and "DJ_TTS" not in env and bv_used:
        return ("這支片用過 BreezyVoice 念 DJ 口白（有 out/bv.json 或 out/voice/bv/）：含 dj 或 audio 的 film 都要帶 --env DJ_TTS=breezyvoice，"
                "否則 dj 會改用 Ming、audio 會去讀 out/voice/ming；確定改回 Ming 就帶 --env DJ_TTS=ming")
    dj_lines = config.get("dj", {}).get("lines", {}) if isinstance(config.get("dj"), dict) else {}
    # upstream dj designs a new reference when out/voice/ref_K.wav is missing and skips every line that has a take: those
    # stay in the old voice (forget sets the local copy aside too, so here is where the VM's copy went)
    ming = env.get("DJ_TTS", "ming") == "ming"
    takes = fd / "out" / "voice" / ("ming" if ming else "bv")
    old = sorted(n for n in dj_lines if (takes / f"dj_{n}.wav").is_file()) if isinstance(dj_lines, dict) else []
    if "dj" in stages and old and not (fd / "out" / "voice" / "ref_K.wav").is_file():
        sub = "ming" if ming else "bv"
        clear = ["out/voice/ref_K.wav", f"out/voice/{sub}/dj_*", f"out/voice/{sub}/cand/dj_*"] + (["out/voice/ming/cand_trunc/dj_*"] if ming else [])
        forget = colab_command(session, f"forget {rel} " + " ".join(shell_arg(p) for p in clear))
        if ming and dj_timing_used(fd):
            # clearing dj_* takes the pause originals with it: a pause put in by hand is only known while they are there
            how = (f"這支片跑過 dj_align.py 或 dj_pause.py，清之前先在有本機 runtime（Voice 環境）的電腦跑 {dj_redo_command(fd, '--rebuild --dry-run')}，"
                   "它會列出設定裡沒有紀錄的停頓（手動插的；只列句子，字和秒數要自己記下來）；再 " + forget
                   + "，清完只跑 dj（有句子沒過聽寫時先用 dj_redo 重念那幾句），再跑 " + dj_redo_command(fd, "--rebuild")
                   + "（沒有紀錄的那幾句用 --pause 給）把停頓插回去，最後才跑 audio。"
                   "本機 runtime 在別台電腦的話，dj_redo 都在那台用它的路徑跑：清之前把這台的片資料夾整個帶過去、取代那台的舊資料夾"
                   "（先把那台的移走，不要合併：合併會留下那台的舊口白與插停頓的原檔），跑 --rebuild --dry-run；這台跑完 dj 之後再照同樣方式整個帶一次，"
                   "沒過聽寫的重念和 --rebuild 都在那台接著做完，中間不要再從這台帶；" + DJ_REDO_BRING_BACK + "，再跑 audio")
        else:
            how = "先 " + forget + "，再跑 dj"
        return (f"out/voice/ref_K.wav 不在，但 {'、'.join(old)} 已經有口白：上游 dj 會重新設計參考音，卻略過已經有口白的句子，"
                "這幾句會留在舊聲音、新念的句子變新聲音，一支片混兩種聲音（之後解壓回本機的檔案時間也看不出來）。"
                f"不換聲音：把原本的 ref_K.wav 放回 out/voice/（用 colab forget 移走的，在工具資料夾的 forgotten/{fd.name}/ 底下）再跑。"
                "要換聲音：照 rap-battle 說明換聲音的順序整片重念，" + how)
    # a new DJ voice clears dj_* (the pause originals too) and keeps the settings: mixing now loses those pauses
    later = [s for s in stages if s in BATTLE_DJ_USERS - {"dj"}]
    # only lines still in battle.json: dj_redo.py --rebuild works on those, and a renamed line's old setting is moot
    lost = sorted(n for n in dj_recorded_pauses(fd)
                  if isinstance(dj_lines, dict) and n in dj_lines and not (fd / "out" / "voice" / "ming" / f"dj_{n}_orig.wav").is_file())
    if later and lost and env.get("DJ_TTS", "ming") == "ming":
        heard = dj_redo_ledger(fd).get("approved")
        # a take a person kept with --allow-review is not sent to be recorded again
        failed = [n for n in (key[3:] if key.startswith("dj_") else key for key in battle_unreviewed_lines(fd, "ming", dj_lines))
                  if not dj_take_matches(fd, n, heard)]
        # a line with no take at all (every candidate cut short) has to be re-recorded along with them
        absent = [n for n in dj_lines if n not in failed and not (fd / "out" / "voice" / "ming" / f"dj_{n}.wav").is_file()]
        todo = failed + absent
        what = "或".join(part for part in ("沒過聽寫" if failed else "", "沒有口白" if absent else "") if part)
        first = (f"有句子{what}（{'、'.join(todo)}）：先改 battle.json 的 dj.tts，再在有本機 runtime（Voice 環境）的電腦用 "
                 f"{dj_redo_command(fd, ' '.join(todo))} 重念，它會列出記下的停頓，照舊就照它列的寫法給 --pause"
                 + (f"（沒過聽寫的 {'、'.join(failed)} 人實際聽過、確定只是聽寫聽錯，就不用重念，從指令拿掉，之後含 audio 的 film 帶 --env ALLOW_REVIEW=1）"
                    if failed else "") + "；" if todo else "")
        return (f"out/voice/ming/pause_settings.json 記著 {'、'.join(lost)} 的停頓，但片裡沒有它們插停頓的原檔（換過 DJ 聲音，或清掉過 out/voice/ming/dj_*）："
                f"含 {' '.join(later)} 的 film 現在跑會混出沒有停頓的口白，之後補上停頓時 DJ 鏡還要重拍。照換聲音的順序做：dj 單獨跑完；{first}"
                f"再在有本機 runtime 的電腦跑 {dj_redo_command(fd, '--rebuild')} 把停頓插回去；最後才跑 audio。"
                + DJ_REDO_ELSEWHERE + "。"
                "確定這些停頓都不要了（列出的每一句都改成不插"
                + (f"；{'、'.join(absent)} 要先照上面重念出口白，這個指令才跑得動" if absent else "") + "），就在那台跑："
                + dj_redo_command(fd, "--rebuild " + " ".join(f"--pause {shell_arg(n)}" for n in lost)))
    shots = sorted(d for d in (fd / "out" / "h3").iterdir() if d.is_dir()) if (fd / "out" / "h3").is_dir() else []
    made = [d for d in shots if (d / "clip.mp4").is_file()]
    only = (env.get("ONLY") or os.environ.get("ONLY") or "").split()
    if "h3" in stages and made:
        # After a fresh machine took the whole out/ again, clip and spec times are scrambled until it stops: upstream may
        # reshoot every shot, or skip a listed one whose old clip looks newer. Only a missing clip.mp4 is certain.
        todo = [d.name for d in shots if (d / "spec.json").is_file() and not (d / "clip.mp4").is_file()]
        if not only:
            return (f"這支片已經有 {len(made)} 鏡拍好：含 h3 的 film 要用 --env \"ONLY=<鏡號> …\" 列出這次要拍的鏡，"
                    f"不列的話機器重開過時檔案時間是亂的，可能整批重拍。要重拍的鏡先用 {colab_command(session, f'forget {rel} out/h3/<鏡號>/clip.mp4')} 移開舊的 clip.mp4。"
                    f"現在還沒有 clip.mp4 的鏡（{len(todo)} 鏡）：{' '.join(todo) or '（沒有）'}")
        still = [name for name in only if (fd / "out" / "h3" / name / "clip.mp4").is_file()]
        if still:
            redo = " ".join(f"out/h3/{name}/clip.mp4" for name in still)
            return (f"ONLY 裡這幾鏡還留著舊的 clip.mp4：{' '.join(still)}。檔案時間亂掉時上游可能當成已拍好而跳過。"
                    f"要重拍就先 {colab_command(session, f'forget {rel} ' + redo)}，不重拍就從 ONLY 拿掉")
    if "audio" in stages:
        # upstream writes the best failed take, stops once, and then skips that line on every later run
        engine = env.get("DJ_TTS", "ming")
        unreviewed = [] if allow_review else battle_unreviewed_lines(fd, engine, dj_lines)
        cut = battle_cut_lines(fd, dj_lines) if engine == "ming" else []
        if unreviewed or cut:
            voice = "out/voice/" + ("ming" if engine == "ming" else "bv")
            folders = ("cand", "cand_trunc") if engine == "ming" else ("cand",)
            names = [key[3:] if key.startswith("dj_") else key for key in unreviewed]
            what = "；".join(part for part in (f"這幾句 DJ 口白沒通過聽寫：{' '.join(unreviewed)}" if unreviewed else "",
                                               f"這幾句 DJ 口白的候選全被判句尾截斷、沒有口白檔：{' '.join(cut)}" if cut else "") if part)
            if engine == "ming" and dj_timing_used(fd):
                # dj_align.json and dj_align_orig.json are shared by every line; clearing them breaks the other pauses
                ledger = dj_redo_ledger(fd)  # an unfinished run (its "pending") already stopped the film above
                heard = [n for n in names if dj_take_matches(fd, n, ledger.get("approved"))]
                failed = [n for n in names if n not in heard]
                todo = failed + [key[3:] for key in cut]
                if not todo:
                    return (f"這幾句 DJ 口白沒通過聽寫：{' '.join(unreviewed)}，但已經有人聽過、用 dj_redo 的 --allow-review 留下這一版。"
                            + ("確定就是這一版：先單獨跑 dj（不帶 ALLOW_REVIEW），再用帶 --env ALLOW_REVIEW=1 的 film 跑 audio 和之後的階段"
                               if "dj" in stages else "確定就是這一版，同一個指令加 --env ALLOW_REVIEW=1 再跑")
                            + "；不要再用 dj_redo 重念，會換掉人聽過的那一版")
                pauses = ledger.get("pauses") if isinstance(ledger.get("pauses"), dict) else {}
                left = {n: entry.get("wav") for n, entry in pauses.items() if isinstance(entry, dict)}
                first = [n for n in todo if not dj_take_matches(fd, n, left)
                         and ((fd / voice / f"dj_{n}_orig.wav").is_file() or (isinstance(pauses.get(n), dict) and pauses[n].get("args")))]
                pause = (f"（{'、'.join(first)} 插過或記過停頓、但口白不是工具上次留下的那一版，要加 --pause \"{first[0]} 字=秒 …\"，"
                         "寫現在要的字和秒數；沒加時工具會先停下，有記下的設定就一併列出）" if first else "")
                also = (f"（{'、'.join(heard)} 已經有人聽過留下，不用重念；這幾句處理好之後，含 audio 的 film 帶 --env ALLOW_REVIEW=1）" if heard else "")
                return (f"{what}。這支片跑過 dj_align.py 或 dj_pause.py，不要用 forget 清："
                        f"先改 battle.json 的 dj.tts，再在有本機 runtime（Voice 環境）的電腦上跑：{dj_redo_command(fd, ' '.join(todo))}。"
                        f"它會依序重念、檢查聽寫、重新對齊、更新 dj_align_orig.json、重插停頓{pause}{also}；做完再跑 audio。"
                        + DJ_REDO_ELSEWHERE + "，再下 colab film。"
                        + (f"沒過聽寫的 {'、'.join(failed)} 也可以由人實際聽過確認沒問題，再帶 --env ALLOW_REVIEW=1" if failed else ""))
            files = " ".join(shell_arg(p) for key in unreviewed + cut
                             for p in [f"{voice}/{key}.wav"] + [f"{voice}/{d}/{key}_*" for d in folders])
            tw = " ".join(f"out/voice/tw_{n}.wav" for n in names)
            return (f"{what}。改 battle.json 的 dj.tts 後用 {colab_command(session, f'forget {rel} {files}')} "
                    "清掉一起重念" + ("" if engine == "ming" else f"（改了 lines 的文字時，同一行再加 {tw}）")
                    + ("，沒過聽寫的句子也可以由人實際聽過確認沒問題，再帶 --env ALLOW_REVIEW=1" if unreviewed else ""))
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


def colab_exec(cli: str, session: str, code: str, marker: str, tries: int = 3, timeout: int = 300) -> str | None:
    """Text after `marker` from Python run on the VM. "" when the machine is gone, None when it could not be reached."""
    for attempt in range(tries):
        if attempt:
            time.sleep(5)
        try:
            done = subprocess.run([cli, "exec", "-s", session], input=code, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=timeout, env=colab_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        output = done.stdout + done.stderr
        if marker in output:
            return output.split(marker, 1)[1].lstrip(" \n")
        if SESSION_GONE.search(output):
            return ""
    return None


def read_film_log(cli: str, session: str) -> tuple[str, str | None]:
    """(state, log): "ok", "dead" (film.log without FILM_EXIT and upstream's shell gone), "none" (no film.log), "gone" or "unreachable"."""
    # look for the process first: once it is gone, its FILM_EXIT line is already in the log
    code = ("import os, subprocess\np = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            f"print({FILM_LOG_MARK!r} + ('|' if os.path.exists(p) else '-') + ('!' if os.path.exists(p) and not alive and 'FILM_EXIT' not in text else ''))\n"
            "print(text)\n")
    answer = colab_exec(cli, session, code, FILM_LOG_MARK)
    if answer is None:
        return "unreachable", None
    if not answer:
        return "gone", None
    if answer[0] != "|":
        return "none", None
    if answer[1:2] == "!":
        return "dead", answer[2:].lstrip("\n")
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


def on_windows() -> bool:
    return platform.system() == "Windows"


def shell_arg(text: str) -> str:
    """text as one argument when the user pastes a printed command into this computer's terminal.

    POSIX shells get shlex quoting. On Windows a plain name or path (word characters and . : \\ / -) stays bare;
    anything else goes in double quotes by the C runtime rules (backslashes before a quote doubled), which cmd and
    PowerShell both read literally for & | < > ^ ; ( ) , and spaces. Still not safe in both: % (cmd), $ and `
    (PowerShell), quote marks (including the curly ones PowerShell also takes as quotes), ! in a cmd with delayed
    expansion, and a backslash right before the closing quote, which newer PowerShell may pass on doubled. Commands that
    boot or keep a machine therefore refuse session names outside SAFE_SESSION; an older machine's name or a --home path
    with those characters may still need quoting by hand on Windows.
    """
    if re.fullmatch(r"[\w.-]+", text):
        return text
    if not on_windows():
        return shlex.quote(text)
    if re.fullmatch(r"[\w.:\\/-]+", text):
        return text
    out, slashes = [], 0
    for ch in text:
        if ch == "\\":
            slashes += 1
            continue
        out.append("\\" * (2 * slashes + 1) + ch if ch == '"' else "\\" * slashes + ch)
        slashes = 0
    return '"' + "".join(out) + "\\" * (2 * slashes) + '"'


HOME_OPTION = ""  # "--home DIR " while a colab command given --home runs: its printed next steps must read the same records


def colab_command(session: str, rest: str) -> str:
    """How to type a colab subcommand for this machine: one started with --name needs it on every later call."""
    head = "local_film_setup.py colab " + HOME_OPTION
    if session == "h3":
        return head + rest
    flag = f"--name={shell_arg(session)}" if session.startswith("-") else f"--name {shell_arg(session)}"  # upstream reads -x as an option
    return f"{head}{flag} {rest}"


def home_option(home: Path | None = None) -> str:
    """ "--home DIR " when this run reads a tool folder other than the default one, so a printed command reads it too."""
    if home is None:
        return HOME_OPTION
    return f"--home {shell_arg(str(home))} " if home != default_home() else ""


def install_for_colab(state: dict | None) -> str:
    """The install that gives this computer what colab needs, without turning a local install into the Colab tier."""
    state = state or {}
    if state.get("mode") in (None, "colab"):
        return tool_command("install", "--tier colab")
    return tool_command("install", f"--tier {state.get('selected_tier', 'auto')} --colab-cli") + reinstall_note(state)


def reinstall_note(state: dict) -> str:
    """What running install again does to an existing install, beyond adding what was asked for."""
    copy = str((state.get("upstream") or {}).get("path") or "")
    steps = ["先更新副本（git pull --ff-only，副本有本機改動時可能停下）" if copy and Path(copy).is_dir() else "重新下載副本"]
    if state.get("mode") == "colab" or state.get("colab_cli"):
        steps.append("順便更新 Colab CLI")
    redo = (["runtime 安裝紀錄（之後要再跑 record-runtime）"] if state.get("runtime_installed") else []) + \
           (["Groq 挑音的紀錄（tools 裡的檔不動，要讓 status 再顯示就重跑 groq-pick --enable）"] if state.get("groq_pick") else [])
    return "（重裝會" + "、".join(steps) + "；安裝狀態也會重寫" + (f"，{'、'.join(redo)}要重做" if redo else "") + "）"


def install_rerun(args: argparse.Namespace, mode: str) -> str:
    """The install command to run again: the same tier, --colab-cli and --home as this run."""
    rest = "--tier colab" if mode == "colab" else f"--tier {args.tier}" + (" --colab-cli" if getattr(args, "colab_cli", False) else "")
    return tool_command("install", rest, args.home)


def tool_command(sub: str, rest: str, home: Path | None = None) -> str:
    """Another subcommand of this script as a next step; --home right after the subcommand is where both parsers read it."""
    return f"local_film_setup.py {sub} {home_option(home)}{rest}".rstrip()


def pull_command(session: str, rel: str) -> str:
    return colab_command(session, f"pull {rel}")


def hybrid_sessions(machines: int) -> list[str]:
    """Session names hybrid_h3.py uses: COLAB_NAME (default h3) for the first machine, <name>_2 for the second."""
    name = os.environ.get("COLAB_NAME", "h3")
    return [name] + [f"{name}_{k}" for k in range(2, machines + 1)]


def hybrid_taken(cli: str, machines: int) -> tuple[list[str], list[str]]:
    """(already on, could not tell) for the hybrid sessions before the run: upstream neither uses nor stops one that is on.

    With COLAB_REUSE=1 or any HYBRID_KEEP value upstream reuses a running one instead, so none count as left alone.
    """
    if hybrid_reuses():
        return [], []
    print("[local-ai-short-film] 先查同名的雲端機器是不是已經開著（不花單元，每台最多約 1 分鐘）。", flush=True)
    taken, unknown = [], []
    for name in hybrid_sessions(machines):
        answer = colab_exec(cli, name, f"print({STATE_MARK!r} + 'ON')\n", STATE_MARK, tries=1, timeout=60)
        if answer is None:
            unknown.append(name)
        elif answer.startswith("ON"):
            taken.append(name)
    return taken, unknown


def hybrid_min() -> int | None:
    """Upstream's HYBRID_MIN (None when upstream's int() would fail): with fewer shared shots no Colab opens at all."""
    try:
        return int(os.environ.get("HYBRID_MIN", "8"))
    except ValueError:
        return None


def hybrid_env_error() -> str | None:
    """STOP reason when hybrid_h3.py could not read HYBRID_CHUNK or HYBRID_MIN (it calls int() on both first), or None."""
    for name in ("HYBRID_CHUNK", "HYBRID_MIN"):
        try:
            int(os.environ.get(name, "8"))
        except ValueError:
            return f"環境變數 {name} 要是整數（上游讀不懂時會直接結束），改好再跑"
    return None


def hybrid_share_ok() -> bool:
    """Upstream calls float() on HYBRID_CLOUD_SHARE, only when a Colab opens."""
    try:
        float(os.environ.get("HYBRID_CLOUD_SHARE", "0.5"))
    except ValueError:
        return False
    return True


def hybrid_shared_shots(repo: Path, shots: list[str]) -> int:
    """Shots upstream may send to Colab: a relay shot (its spec has first_clip) always runs locally, in order."""
    count = 0
    for tok in shots:
        try:
            relay = "first_clip" in json.loads((copy_relative(repo, tok) / "spec.json").read_text(encoding="utf-8"))
        except Exception:  # upstream's _relay treats anything unreadable as shared
            relay = False
        count += not relay
    return count


def hybrid_reuses() -> bool:
    """Upstream reuses a same-name machine that is already on (and the script does not look for one first)."""
    return os.environ.get("COLAB_REUSE") == "1" or bool(os.environ.get("HYBRID_KEEP"))


def hybrid_stop_steps(machines: int, taken: list[str] | tuple[str, ...] = (), interrupted: bool = False,
                      cloud: bool = True, unknown: list[str] | tuple[str, ...] | None = None) -> str:
    """How to be sure no machine this hybrid run opened is left on, without touching one that was on before it.

    Upstream stops a machine only once its queue loop has started. A same-name machine that is already on is skipped
    (neither used nor stopped) unless COLAB_REUSE=1 or HYBRID_KEEP has any value: then it is reused, and stopped at the
    end unless HYBRID_KEEP is 1.
    """
    if not cloud:
        return f"鏡頭（不含接力鏡）少於 {hybrid_min()} 支（HYBRID_MIN），上游全部在本機跑，不會開雲端機器"
    keep = os.environ.get("HYBRID_KEEP")
    if hybrid_reuses():
        if interrupted:
            before = "設了 COLAB_REUSE=1 或 HYBRID_KEEP 時，開跑前就開著的同名機器（如果有）會被上游沿用；那台若是別的工作還在用，先和使用者確認再關"
        else:
            before = ("設了 COLAB_REUSE=1 或 HYBRID_KEEP，上游會沿用已經開著的同名機器"
                      + ("，做完不關（那台若是別的工作還在用，會互相干擾）" if keep == "1"
                         else "，做完連它一起關掉（那台若是別的工作還在用，成果會跟著沒了）"))
    else:
        # unknown is None when no check ran (the cost gate); otherwise the names the check could not reach
        own = "（確定是自己留著的：要接著用就設 COLAB_REUSE=1 再跑，不用了再自己關）"
        parts = [f"{'、'.join(taken)} 開跑前就開著：上游不會用也不會關，那不是這次開的機器，不要關它{own}"] if taken else []
        if unknown is None or unknown:
            where = f"（{'、'.join(unknown)} 沒查到）" if unknown else ""
            parts.append(f"log 出現「同名 session 已經開著」的那台不是這次開的，上游沒用也沒關，不要關它{where}"
                         + ("" if taken else own))
        before = "；".join(parts)
    mine = [n for n in hybrid_sessions(machines) if n not in taken]
    if not mine:
        return (before + "；" if before else "") + "這次沒有開新的雲端機器，鏡頭全部在本機做"
    each = "（每台各關一次）" if len(mine) > 1 else ""
    stops = "、".join(colab_command(n, "stop") for n in mine)
    status = colab_command("h3", "status")
    tail = f"。{before}" if before else ""
    if interrupted:
        return f"中斷時上游不會關掉這次開的機器，要自己關{each}：{stops}，再用 {status} 確認{tail}"
    return (f"跑完一律用 {status} 確認：佇列做完上游會在背景關掉這次開的機器，"
            f"但設了 HYBRID_KEEP=1、中途中斷，或雲端開機安裝失敗時不會關，要自己關{each}：{stops}{tail}")


def gate_stop_hint(sub: str, session: str, machines: int = 1, cloud: bool = True) -> str:
    """What the cost gate says about shutting the machine down afterwards."""
    if sub == "hybrid":  # hybrid takes no --name: upstream names its machines from COLAB_NAME
        if not cloud:
            return hybrid_stop_steps(machines, cloud=False)
        if hybrid_reuses():
            return hybrid_stop_steps(machines)
        return "開跑前腳本會先查同名機器，開跑時再列出實際要關的機器；" + hybrid_stop_steps(machines)
    return f"閒置約 20 分鐘會被收回；用完一定 {colab_command(session, 'stop')}"


def film_pending_error(home: Path, repo: Path, fd: Path, session: str | None = None) -> str | None:
    """STOP reason for a new `film` while the last one's out/ (or another film's on the same machine) has not come back."""
    pending = film_pending_file(home, repo, fd)
    if not pending.is_file():
        folder = home / "film-pending"
        others = [read_pending(f) for f in sorted(folder.glob("*.json"))] if session and folder.is_dir() else []
        others = [str(i["film"]) for i in others if i.get("film") and str(i.get("session", "h3")) == session]
        if others:
            return (f"這台機器（session {session}）上的 {others[0]} 還沒把 out/ 拿回本機。雲端只有一份 film.log，現在開另一支片，"
                    f"之後拿回 {others[0]} 時會讀到這一支的紀錄。先執行 {pull_command(session, others[0])}")
        return None
    info = read_pending(pending)
    rel = fd.resolve().relative_to(repo.resolve()).as_posix()
    return (f"上一次 film（session {info.get('session', 'h3')}，{info.get('started', '時間不明')} 開始上傳）的 out/ 沒有同步回本機。"
            "重跑會用本機的舊檔蓋掉雲端剛做好的新檔，雲端若還在跑也會兩支一起跑。"
            f"先執行 {pull_command(str(info.get('session', 'h3')), rel)}，它會等雲端跑完再拿回來，雲端沒東西時直接放行")


def stop_pending_error(home: Path, session: str) -> str | None:
    """STOP reason for `local_film_setup.py colab stop` while a film on that machine has not brought out/ back, or None."""
    films = pending_films(home, session)
    if not films:
        batch = batch_pending_error(home, session)
        return (batch + "。stop 之後雲端那份就沒了；確定不要雲端的成果，把工具資料夾 batch-pending/ 裡對應的檔移到垃圾桶再 stop") if batch else None
    return (f"這台機器（session {session}）上還有片的 out/ 沒有同步回本機：{'、'.join(films)}。stop 之後雲端那份就沒了。"
            f"先執行 {pull_command(session, films[0])}（每支片各跑一次）；確定不要雲端的成果，把工具資料夾 film-pending/ 裡對應的檔移到垃圾桶再 stop")


def prepare_film_log(cli: str, session: str) -> str:
    """"ready" once the last run's film.log is moved aside, "running" while a film is still going, else "gone" or "unreachable".

    Upstream empties the log only when the new run starts, so after an upload that was cut short `local_film_setup.py colab pull` would
    otherwise read the last run's FILM_EXIT and report it as this one.
    """
    code = ("import os, subprocess\np = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "busy = alive and os.path.exists(p) and 'FILM_EXIT' not in open(p, errors='replace').read()\n"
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
    """("ended" | "dead" | "gone" | "none" | "timeout" | "unreachable", last log read).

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
        if state == "dead":
            return "dead", current
        if current is None:
            misses += 1
            if log is None and misses >= 5:
                return "unreachable", None  # never got an answer: the colab command itself is failing
            continue
        log = current
        if FILM_EXIT_LINE.search(log):
            return "ended", log
    return "timeout", log


def download_file(cli: str, session: str, remote: str, local: Path) -> bool:
    """`colab download` with retries; True once the file is here."""
    for attempt in range(3):
        if attempt:
            time.sleep(10)
        try:
            done = subprocess.run([cli, "download", "-s", session, remote, str(local)], capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=3600, env=colab_env())
        except (OSError, subprocess.TimeoutExpired):
            continue
        if "Downloaded" in done.stdout + done.stderr and local.is_file():
            return True
    return False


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
        if not download_file(cli, session, "/content/film_out.zip", local):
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
            echo("STOP：雲端沒有這一段的紀錄（/content/film.log）：上傳後解壓或開跑那一步沒成功（上游不一定印出原因），這段沒有做，"
                 f"out/ 沒有同步回本機。機器開著照常扣單元；先把情況告訴使用者，要重送再跑 film，不用就 {colab_command(session, 'stop')}。\n")
            return 1
        echo("[local-ai-short-film] 雲端機器上沒有 film 的紀錄（/content/film.log），沒有東西要拿回來。中間機器被收回或重開過的話，上一段沒拿回來的成果已經沒了，本機 out/ 停在上一次同步；可以再跑 film。\n")
        return 0
    if state == "dead":
        synced = sync_film_out(cli, session, repo, fd)
        save_film_log(fd, log)  # after the sync: the VM's out/ holds an older film.log
        if synced:
            pending.unlink(missing_ok=True)
        echo("STOP：雲端這一段中途停了：film.log 沒有結束標記，跑它的程式也不在了（多半是機器重啟或記憶體不夠）。"
             + ("已經做好的部分同步回 out/ 了；" if synced else f"out/ 沒有同步回本機，馬上再執行 {again}；")
             + "out/film.log 是停下前的輸出。停下當時正在拍的鏡可能留下寫到一半的 clip.mp4，上游重跑會當成已經拍好："
             f"先看 out/film.log 最後在做哪幾鏡，趁機器還開著用 {colab_command(session, f'forget {rel} out/h3/<鏡號>/clip.mp4')} "
             "清掉那幾鏡的 clip.mp4（<鏡號> 換成實際的鏡號，可以一次列好幾個）再重跑。"
             f"重跑這一段要再花單元，先告訴使用者；機器開著照常扣單元，不重跑就 {colab_command(session, 'stop')}"
             "（沒有人在查的話閒置約 20 分鐘也會被收回）。\n")
        return 1
    if state == "unreachable":
        echo(f"STOP：連不上雲端機器（colab 指令一直失敗），out/ 沒有同步回本機。先用 {colab_command(session, 'status')} 確認，再執行 {again}；不要重跑 film。\n")
        return 1
    if state == "timeout":
        save_film_log(fd, log)
        echo("STOP：雲端還沒結束（或一直連不上），out/ 沒有同步回本機。一段跑滿 2 小時多半是卡住了，機器開著照常扣單元"
             "（G4 每小時約 8.9 單元），out/film.log 是目前的進度。把已經花的時間告訴使用者，由使用者決定："
             f"繼續等就問使用者要等多久，馬上執行 {again} --wait <分鐘>（沒有人在等的話機器閒置約 20 分鐘就會被收回）；放棄就把工具資料夾 film-pending/ 裡這支片的紀錄移到垃圾桶，"
             f"再 {colab_command(session, 'stop')}，雲端的成果會跟著沒了。不要重跑 film，會用本機的舊檔蓋掉雲端的新檔。\n")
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


def film_state(cli: str, session: str) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", whether film.log exists and ended, whether upstream's shell runs, the film.zip time)."""
    code = ("import json, os, subprocess, time\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "p, z = '/content/film.log', '/content/film.zip'\n"
            "text = open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            "info = {'alive': alive, 'log': os.path.exists(p), 'exit': 'FILM_EXIT' in text,\n"
            "        'zip_mtime': os.path.getmtime(z) if os.path.exists(z) else 0, 'now': time.time()}\n"
            f"print({FILM_STATE_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, FILM_STATE_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def film_watchdog(cli: str, session: str, epoch: float, proc, stop: threading.Event, watch: dict,
                  every: float = 300, missing_after: float = 600) -> None:
    """End upstream's two-hour wait when the run never started, died, or the machine is gone."""
    while not stop.wait(every):
        status, info = film_state(cli, session)
        if stop.is_set():
            return
        why = None
        if status == "gone":
            why = "gone"
        elif status == "ok" and info.get("log"):
            why = "dead" if not info.get("exit") and not info.get("alive") else None
        elif status == "ok":
            zipped = info.get("zip_mtime") or 0  # the zip appears once the upload is complete
            retry = watch.get("retry_at")
            quiet = retry is None or time.monotonic() - retry >= UPLOAD_QUIET
            if zipped >= epoch - 60 and (info.get("now") or 0) - zipped >= missing_after and quiet:
                why = "missing"
        if why:
            watch["why"] = why
            proc.terminate()
            return


VOICE_DIR = "out/voice/ming"
VOICE_SYNC_MARK = "VOICE_SYNC "


def push_voice_edits(cli: str, session: str, repo: Path, fd: Path) -> bool:
    """Make the VM's out/voice/ming match this computer's before upstream uploads the film.

    dj_align.py, dj_pause.py and rap-battle's dj_redo.py rewrite files in out/voice/ming here, often to the same length
    (a pause moved to another word keeps the line's length), and dj_redo.py moves recordings, candidates and pause
    originals aside. Upstream skips an out/ file whose size matches the VM's copy and later unpacks the VM's whole out/
    over ours. So a file anywhere under out/voice/ming (cand/ and cand_trunc/ included) whose VM copy differs, or that is
    no longer here, is removed from the VM first: a changed one is then uploaded, and one moved aside here does not come
    back. Right after a film's out/ came back both sides match, and an out/ that did not come back blocks the next film,
    so a difference here is a change made on this computer. A film with no out/voice/ming here is left alone.
    """
    folder = fd / VOICE_DIR
    if not folder.is_dir():
        return True
    try:
        local = {f"{VOICE_DIR}/{f.relative_to(folder).as_posix()}": hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in sorted(folder.rglob("*")) if f.is_file()}
    except OSError as err:
        echo(f"STOP：讀不了這台的 {VOICE_DIR} 裡的檔（{err}），film 沒有開始。關掉開著它的程式再重跑同一個指令。\n")
        return False
    root = "/content/repo/" + fd.resolve().relative_to(repo.resolve()).as_posix()
    code = ("import hashlib, json, os\n"
            "def sha(p):\n    with open(p, 'rb') as f:\n        return hashlib.sha256(f.read()).hexdigest()\n"
            f"root = {json.dumps(root)}\nlocal = {json.dumps(local)}\nfolder = os.path.join(root, {json.dumps(VOICE_DIR)})\ngone = []\n"
            "for base, _, names in sorted(os.walk(folder)):\n"
            "    for name in sorted(names):\n"
            "        p = os.path.join(base, name)\n"
            f"        rel = {json.dumps(VOICE_DIR)} + '/' + os.path.relpath(p, folder).replace(os.sep, '/')\n"
            "        if rel not in local or sha(p) != local[rel]:\n"
            "            os.remove(p)\n"
            "            gone.append(rel)\n"
            f"print({VOICE_SYNC_MARK!r} + json.dumps(gone))\n")
    answer = colab_exec(cli, session, code, VOICE_SYNC_MARK)
    if answer is None:
        echo("STOP：連不上雲端機器，或雲端的比對程式出錯，沒辦法比對 DJ 口白與對齊檔，film 沒有開始（不比對的話，本機改過、長度又剛好一樣的檔不會上傳，"
             "跑完拿回來時還會被雲端的舊版蓋掉）。稍後重跑同一個指令。\n")
        return False
    if not answer:
        echo(f"STOP：雲端機器不在（還沒 start，或已被收回），沒辦法比對 DJ 口白與對齊檔，film 沒有開始。先用 {colab_command(session, 'status')} 確認。\n")
        return False
    try:
        gone = json.loads(answer.splitlines()[0])
        if not isinstance(gone, list):
            raise ValueError(answer)
    except (ValueError, IndexError):
        echo("STOP：雲端回的 DJ 口白與對齊檔比對結果看不懂，film 沒有開始。稍後重跑同一個指令。\n")
        return False
    if gone:
        echo("[local-ai-short-film] 本機改過或移走的 DJ 口白、候選與對齊檔，先刪掉雲端那份（改過的這次一定重新上傳，移走的不會再被拿回來）："
             f"{'、'.join(gone)}\n")
    return True


def run_film(cli: str, cmd: list[str], repo: Path, stdin, session: str, fd: Path | None, home: Path,
             watch_every: float = 300) -> int:
    """Run colab_h3.py film and report what really happened on the VM."""
    pending = film_pending_file(home, repo, fd) if fd is not None else None
    keep_awake()
    if fd is not None:
        state = prepare_film_log(cli, session)
        if state != "ready":
            echo({"running": f"STOP：雲端還有一段 film 沒跑完，不能再開一段。先用 {colab_command(session, 'pull <那支片的資料夾>')} 等它跑完、把 out/ 拿回來。\n",
                  "gone": f"STOP：雲端機器不在（還沒 start，或已被收回），film 沒有開始。先 {colab_command(session, 'status')} 確認，要開機先報價。\n",
                  "unreachable": f"STOP：連不上雲端機器，film 沒有開始。先用 {colab_command(session, 'status')} 確認再重跑。\n"}[state])
            return 2
        if (fd / "battle.json").is_file() and not push_voice_edits(cli, session, repo, fd):
            return 2
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    vm_exit, gave_up, upload_failed, timed_out, uploaded = None, False, False, False, None
    watch, stop, watcher = {"why": None}, threading.Event(), None
    for line in proc.stdout:
        echo(line)
        if line.startswith(UPLOAD_RETRY_LINE):
            watch["retry_at"] = time.monotonic()
        if line.startswith(FILM_UPLOAD_LINE) and uploaded is None:
            uploaded = time.monotonic()
            if fd is not None:
                watcher = threading.Thread(target=film_watchdog, args=(cli, session, time.time(), proc, stop, watch),
                                           kwargs={"every": watch_every}, daemon=True)
                watcher.start()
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
    stop.set()
    if watcher is not None:
        watcher.join(timeout=10)
    code = proc.wait()
    if watch["why"] and fd is not None:
        echo({"gone": "[local-ai-short-film] 雲端機器已經不在，上游還在空等，已經結束它。\n",
              "dead": "[local-ai-short-film] 雲端這一段中途停了，上游還在空等，已經結束它。\n",
              "missing": "[local-ai-short-film] 上傳完成後 10 分鐘，雲端都沒有開跑這一段（解壓或開跑那一步沒成功，上游不會印原因），"
                         "上游還在空等，已經結束它。\n"}[watch["why"]])
        return pull_film(cli, session, repo, fd, home, minutes=1, expect_run=True)
    if code != 0 and fd is not None and (gave_up or vm_exit is not None):
        # The stages started but upstream stopped before out/ came back: it gave up watching, or the download failed.
        echo("[local-ai-short-film] 上游沒有把 out/ 帶回本機，雲端可能還在跑。\n")
        spent = int((time.monotonic() - uploaded) // 60) if uploaded is not None else 0
        return pull_film(cli, session, repo, fd, home, minutes=1 if timed_out else max(1, 120 - spent), expect_run=True)
    if vm_exit is None:
        # Stopped before the stages ended; upstream's own message is already on screen.
        if pending is not None and pending.is_file():
            if upload_failed:
                pending.unlink()
            else:
                again = pull_command(session, fd.resolve().relative_to(repo.resolve()).as_posix())
                echo(f"[local-ai-short-film] out/ 沒有同步回本機：雲端這一段可能已經開始。下一次 film 前先執行 {again}（腳本會擋），雲端沒東西時它會直接放行。\n")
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


def parse_wait(args: list[str]) -> tuple[list[str], int | None, str | None]:
    """(other arguments, minutes from --wait or None, STOP reason or None)."""
    args = list(args)
    for i, tok in enumerate(args):
        if tok == "--wait" or tok.startswith("--wait="):
            value = tok.split("=", 1)[1] if "=" in tok else (args[i + 1] if i + 1 < len(args) else "")
            if not value.isdecimal() or not 1 <= int(value) <= 240:
                return args, None, "--wait 要寫 1 到 240 的分鐘數，例如 --wait 30"
            del args[i:i + (1 if "=" in tok else 2)]
            return args, int(value), None
    return args, None, None


def wait_minutes(info: dict, wait: int | None, what: str) -> int:
    """Minutes left of the about-2-hour wait counted from info["started"] (the upload), or the user's --wait."""
    if wait:
        echo(f"[local-ai-short-film] 照使用者的決定再等最多 {wait} 分鐘（機器開著照常扣單元，G4 約 {wait * G4_UNITS_PER_HOUR / 60:.1f} 單元）。\n")
        return wait
    try:
        started = dt.datetime.strptime(str(info.get("started", "")), "%Y-%m-%d %H:%M")
    except ValueError:
        return 120
    spent = int((dt.datetime.now() - started).total_seconds() // 60)
    if spent >= 120:
        echo(f"[local-ai-short-film] {what}開始上傳已經超過 2 小時，只再看一次雲端；要繼續等，問使用者等多久，再加 --wait <分鐘>。\n")
    return min(120, max(1, 120 - spent))


def cmd_colab_pull(home: Path, repo: Path, rest: list[str], idx: int, cli: str) -> int:
    """Wait for the film on the VM to end and bring out/ back, without uploading anything or starting a machine."""
    args, wait, why = parse_wait(rest[idx + 1:])
    if why:
        print(f"STOP：{why}。")
        return 2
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
    return pull_film(cli, session, repo, fd, home, minutes=wait_minutes(read_pending(pending), wait, "這一段"))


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
    code = ("import glob, json, os, subprocess\n"
            "log = '/content/film.log'\n"
            f"alive = subprocess.run(['pgrep', '-f', {FILM_PROC!r}], capture_output=True).returncode == 0\n"
            "running = alive and os.path.exists(log) and 'FILM_EXIT' not in open(log, errors='replace').read()\n"
            f"root = {json.dumps(root)}\npatterns = {json.dumps(patterns)}\n"
            "gone = [] if running else sorted({f for p in patterns for f in glob.glob(os.path.join(glob.escape(root), p)) if os.path.isfile(f)})\n"
            "for f in gone:\n    os.remove(f)\n"
            f"print({FORGOT_MARK!r} + ('RUNNING' if running else json.dumps([os.path.relpath(f, root) for f in gone])))\n")
    session = colab_session_name(rest, idx)
    answer = colab_exec(cli, session, code, FORGOT_MARK)
    if answer is None:
        print(f"STOP：連不上雲端機器，本機的檔沒有動。稍後重試，或確認機器還開著（{colab_command(session, 'status')}）。")
        return 2
    if answer.startswith("RUNNING"):
        print("STOP：雲端還有一段 film 在跑，forget 會刪到它可能正在用的檔，雲端和本機的檔都沒有動。"
              f"等它跑完、用 {colab_command(session, 'pull <那支片的資料夾>')} 拿回來後再 forget。")
        return 2
    print(f"[local-ai-short-film] 雲端找不到 session {session} 的機器，只處理本機的檔。機器已被收回就沒關係；"
          "開機時用了 --name 的話，這次也要帶同一個 --name 再跑一次，雲端的舊檔才會刪掉。" if answer == ""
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


def vm_setup_state(cli: str, session: str) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", what is running or finished on the VM), read in one call."""
    code = ("import json, os, subprocess\n"
            "def busy(p):\n    return subprocess.run(['pgrep', '-f', p], capture_output=True).returncode == 0\n"
            "def read(p):\n    return open(p, errors='replace').read() if os.path.exists(p) else ''\n"
            f"scripts = {json.dumps(SETUP_SCRIPTS)}\n"
            "alive = {k: busy(s) for k, (s, log, end) in scripts.items()}\n"
            f"film_alive = busy({FILM_PROC!r})\n"
            "logs = {k: read(log) if log else '' for k, (s, log, end) in scripts.items()}  # once, after the processes\n"
            "full, film = logs['full'], read('/content/film.log')\n"
            "fails = [l for l in full.splitlines() if 'FAILED' in l][-10:]\n"
            "info = {k + '_busy': alive[k] and not (end and end in logs[k]) for k, (s, log, end) in scripts.items()}\n"
            "info.update(film_busy=bool(film) and 'FILM_EXIT' not in film and film_alive, full_done='FULL_DONE' in full,\n"
            "            full_started=bool(full), full_mtime=os.path.getmtime(scripts['full'][1]) if full else 0,\n"
            "            setup_done='SETUP_DONE' in logs['h3'], fails=fails,\n"
            f"            fails_ok=bool(fails) and read({FAILS_OK_FILE!r}) == chr(10).join(fails),\n"
            "            smoke_tail=logs['smoke'][-3000:])\n"
            f"print({STATE_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, STATE_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def wait_for_jobs(cli: str, session: str, jobs: tuple[str, ...], minutes: int = 60) -> tuple[str, dict]:
    """Wait until none of `jobs` runs on the VM: ("ok" | "gone" | "unreachable" | "timeout", last state read)."""
    info, misses = {}, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        status, current = vm_setup_state(cli, session)
        if status == "gone":
            return "gone", info
        if status == "unreachable":
            misses += 1
            if misses >= 5:
                return "unreachable", info
            continue
        info, misses = current, 0
        if not any(info.get(f"{job}_busy") for job in jobs):
            return "ok", info
    return "timeout", info


def smoke_lines(tail: str) -> str:
    return "\n".join(line for line in tail.splitlines() if re.match(r"(OK|FAIL) |ALL OK|FAILED:", line))


def smoke_passed(tail: str) -> bool:
    return "ALL OK" in tail and "FAILED:" not in tail


def fetch_smoke_out(cli: str, session: str, repo: Path) -> bool:
    """What upstream's smoke does at its end: zip setup/smoke_out on the VM and unpack it into setup/smoke_out_colab/."""
    code = ("import os, shutil\nd = '/content/repo/setup'\nz = os.path.join(d, 'smoke_out.zip')\n"
            "if os.path.exists(z):\n    os.remove(z)\n"
            "if os.path.isdir(os.path.join(d, 'smoke_out')):\n    shutil.make_archive(z[:-4], 'zip', os.path.join(d, 'smoke_out'))\n"
            f"print({SMOKE_MARK!r} + ('OK' if os.path.isfile(z) else 'NONE'))\n")
    if not (colab_exec(cli, session, code, SMOKE_MARK) or "").startswith("OK"):
        return False
    dest = repo / "setup" / "smoke_out_colab"
    dest.mkdir(parents=True, exist_ok=True)
    if not download_file(cli, session, "/content/repo/setup/smoke_out.zip", dest / "smoke_out.zip"):
        return False
    try:
        with zipfile.ZipFile(dest / "smoke_out.zip") as archive:
            archive.extractall(dest)
    except (OSError, zipfile.BadZipFile):
        return False
    return True


def wait_stop_message(status: str, what: str, sub: str, session: str = "h3") -> str:
    return {"gone": f"STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），{sub} 沒有開始。要再開機先報價、取得同意。\n",
            "unreachable": f"STOP：等{what}時一直連不上雲端，{sub} 沒有開始。先用 {colab_command(session, 'status')} 確認再重跑。\n",
            "timeout": f"STOP：等了 60 分鐘，雲端的{what}還在跑，多半是卡住了，機器開著照常扣單元。{sub} 沒有開始；"
                       f"把已花的時間告訴使用者，由使用者決定再等（重跑同一個指令）或 {colab_command(session, 'stop')}。\n"}[status]


def install_fail_message(fails: list[str], blocked: str, session: str = "h3") -> str:
    return ("STOP：這台的完整安裝有步驟失敗：\n" + "\n".join(fails) + "\n"
            f"上游的安裝腳本不論成敗最後都把機器標成裝好，重跑 start 只會沿用這個環境，不會補裝。{blocked}由使用者決定："
            f"先 {colab_command(session, 'stop')} 再 {colab_command(session, 'start')}（新機器整套重裝，再付一次開機與安裝的單元，先報價）；"
            f"或確認失敗的部分這次用不到（例如用 Suno 時的 YuE2），下一個子指令（例如重跑這一個）同一行加 {ACCEPT_FAILS}，這台之後就不再擋。\n")


def setup_guard(cli: str, session: str, sub: str, repo: Path, accept_fails: bool) -> int | None:
    """Exit code when `sub` must not be handed to upstream now, or None to go on.

    Upstream starts its install or smoke on the VM again without looking whether an interrupted earlier run is still
    going, and install_full.sh marks the machine installed even when a step failed, so a later start reuses it as is.
    """
    status, info = vm_setup_state(cli, session)
    if status == "unreachable":
        echo(f"STOP：連不上雲端機器（colab 指令一直失敗），{sub} 沒有開始，免得雲端還在跑的安裝或 smoke 被重複啟動。"
             f"先用 {colab_command(session, 'status')} 確認再重跑。\n")
        return 2
    if status == "gone":
        if sub == "smoke":  # upstream would keep asking a machine that is not there for two hours
            echo(f"STOP：雲端機器不在（還沒 start，或已被收回），smoke 沒有開始。要開機先報價，取得同意後 {colab_command(session, 'start --yes')}。\n")
            return 2
        return None  # start, full-setup and batch boot a new machine; film stops in run_film
    if info.get("batch_busy"):
        echo(f"STOP：雲端還有一批 batch 在跑，{sub} 會和它搶同一組 ComfyUI（重裝還會把它關掉），這次沒有開始。"
             f"等它跑完再做；是這個工具送出的批次，就用 {batch_pull_command(session)} 等它跑完、把成果拿回來。\n")
        return 2
    if info.get("film_busy") and sub != "film":  # run_film reports a running film itself
        echo(f"STOP：雲端還有一段 film 在跑，{sub} 會和它搶同一組 ComfyUI，這次沒有開始。"
             f"先用 {colab_command(session, 'pull <那支片的資料夾>')} 等它跑完、把 out/ 拿回來。\n")
        return 2
    if info.get("full_busy") or info.get("h3_busy"):
        keep_awake()
        echo(f"[local-ai-short-film] 雲端上一次的安裝還在跑（多半是前一次 start 被中斷），不再起第二份，等它跑完再接著 {sub}"
             "（最多 60 分鐘，每分鐘看一次，機器開著照常扣單元）。\n")
        status, info = wait_for_jobs(cli, session, ("full", "h3"))
        if status != "ok":
            echo(wait_stop_message(status, "安裝", sub, session))
            return 1
        if sub in ("start", "full-setup") and info.get("full_started") and not info.get("full_done"):
            echo(f"STOP：等的時候，雲端的完整安裝停了，沒有跑完。{sub} 沒有開始：再跑會整套重裝（約 10.5 分鐘、約 1.5 單元），"
                 "先把花費告訴使用者，取得同意後再跑同一個指令。\n")
            return 1
    if info.get("full_started") and not info.get("full_done") and sub in ("smoke", "film"):
        echo(f"STOP：雲端的完整安裝沒有跑完（中途停了，紀錄裡沒有 FULL_DONE），{sub} 沒有開始。"
             f"重跑 {colab_command(session, 'start --yes')} 會整套重裝（約 10.5 分鐘、約 1.5 單元，先報價）。\n")
        return 1
    # only an install that ran to the end is marked installed; one that died midway is installed again by upstream
    fails = [str(line) for line in info.get("fails", [])] if info.get("full_done") else []
    if fails and not info.get("fails_ok"):
        if not accept_fails:
            echo(install_fail_message(fails, f"{sub} 沒有開始。", session))
            return 1
        written = colab_exec(cli, session, f"open({FAILS_OK_FILE!r}, 'w').write({json.dumps(chr(10).join(fails))})\n"
                                           f"print({STATE_MARK!r} + 'OK')\n", STATE_MARK)
        if not (written or "").startswith("OK"):
            echo(f"STOP：連不上雲端機器，沒記下使用者的確認，{sub} 沒有開始。稍後重跑同一個指令。\n")
            return 2
        echo("[local-ai-short-film] 使用者確認下面這些安裝失敗這次用不到，這台之後不再為它們停下：\n" + "\n".join(fails) + "\n")
    if info.get("full_done") and not info.get("setup_done"):
        # upstream's start writes this right after a full install; an interrupted start never got there, and batch looks for it
        colab_exec(cli, session, f"open('/content/setup_h3.log', 'a').write('SETUP_DONE\\n')\nprint({STATE_MARK!r} + 'OK')\n", STATE_MARK)
    if info.get("smoke_busy") and sub not in ("start", "full-setup"):
        keep_awake()
        echo("[local-ai-short-film] 雲端上一次的 smoke 還在跑（多半是前一次被中斷），不再起第二份，先等它跑完"
             "（最多 60 分鐘，機器開著照常扣單元）。\n")
        status, info = wait_for_jobs(cli, session, ("smoke",))
        if status != "ok":
            echo(wait_stop_message(status, " smoke ", sub, session))
            return 1
        tail = str(info.get("smoke_tail", ""))
        echo(smoke_lines(tail) + "\n")
        if not smoke_passed(tail):
            where = (f"完整結果下載到 {repo / 'setup' / 'smoke_out_colab'}。" if sub == "smoke" and fetch_smoke_out(cli, session, repo)
                     else "")
            echo(f"STOP：先前那次 smoke 沒有全部 OK（上面是它的結果），{sub} 沒有執行。{where}照結果處理後再跑。\n")
            return 1
        if sub == "smoke":
            if fetch_smoke_out(cli, session, repo):
                echo(f"[local-ai-short-film] 先前那次 smoke 已經跑完、全部 OK，結果下載到 {repo / 'setup' / 'smoke_out_colab'}，不再重跑。\n")
                return 0
            echo("STOP：先前那次 smoke 全部 OK，但結果下載失敗。機器閒置約 20 分鐘會被收回；"
                 "要結果就再跑一次 smoke（會整個重跑，約 13 分鐘、約 2 單元，先問使用者）。\n")
            return 1
        echo(f"[local-ai-short-film] 先前那次 smoke 全部 OK，接著跑 {sub}。\n")
    return None


def wants_flag(args: list[str], flag: str, shortest: int) -> bool:
    """Whether upstream's argparse reads `flag` here; it also takes unique abbreviations at least `shortest` long."""
    return any(len(tok.split("=", 1)[0]) >= shortest and flag.startswith(tok.split("=", 1)[0]) for tok in args if tok.startswith("--"))


def wants_h3_only(args: list[str]) -> bool:
    """--h3 and longer prefixes mean --h3-only; --h is ambiguous with --help and refused by upstream."""
    return wants_flag(args, "--h3-only", 4)


def post_setup_check(cli: str, session: str, h3_only: bool, code: int) -> int:
    """After upstream's start or full-setup: the real next step when the install did not end cleanly."""
    if h3_only:
        if code != 0:
            echo("[local-ai-short-film] 只裝 H3 時，上游的安裝程式遇到失敗就結束了，背景可能還有模型在下載。"
                 f"重跑 start --h3-only 會再付一次安裝費，而且可能跳過裝失敗的那一步；可靠的做法是 {colab_command(session, 'stop')} "
                 f"再 {colab_command(session, 'start --h3-only')}（新機器重裝，先報價）。失敗的不是安裝（例如開機被拒），就照上面上游的訊息處理。\n")
        return code
    status, info = vm_setup_state(cli, session)
    if status != "ok":
        return code
    if info.get("full_busy"):
        echo("[local-ai-short-film] 上游已經不等了（多半是看到第一個 FAILED），但雲端的完整安裝還在背景跑。不要 stop：直接重跑同一個指令，"
             "腳本會先等它跑完、再列出失敗的步驟讓使用者決定；安裝在等待中正常跑完就不會重裝，報價時照實說這一步只會等。\n")
        return code or 1
    if info.get("full_started") and not info.get("full_done"):
        echo("[local-ai-short-film] 雲端的完整安裝中途停了（跑它的程式不在，紀錄裡沒有 FULL_DONE）。重跑 start 會整套重裝"
             "（約 10.5 分鐘、約 1.5 單元）：先把花費告訴使用者，取得同意再加 --yes 重跑。\n")
        return code or 1
    fails = [str(line) for line in info.get("fails", [])] if info.get("full_done") else []
    if fails and not info.get("fails_ok"):
        echo(install_fail_message(fails, "之後的 smoke、batch、film 都會先停下。", session))
        return 1
    return code


def setup_watchdog(cli: str, session: str, epoch: float, proc, stop: threading.Event, watch: dict, every: float = 300) -> None:
    """Upstream's start waits two hours for FULL_DONE even when install_full.sh is gone; end it when the install died."""
    seen = False
    while not stop.wait(every):
        status, info = vm_setup_state(cli, session)
        if stop.is_set():
            return
        if status == "ok":
            seen = True
            this_run = (info.get("full_mtime") or 0) >= epoch - 60  # a log left by an earlier try is not this run's
            if not (this_run and info.get("full_started") and not info.get("full_busy") and not info.get("full_done")):
                continue
            why = "dead"
        elif status == "gone" and seen:
            why = "gone"
        else:
            continue
        watch["why"] = why
        proc.terminate()
        return


def run_setup(cli: str, cmd: list[str], repo: Path, stdin, session: str, watch_every: float = 300) -> int:
    """Run upstream's full install (start or full-setup) with a watch on the VM; the output goes straight to the screen."""
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin)
    watch, stop = {"why": None}, threading.Event()
    watcher = threading.Thread(target=setup_watchdog, args=(cli, session, time.time(), proc, stop, watch),
                               kwargs={"every": watch_every}, daemon=True)
    watcher.start()
    code = proc.wait()
    stop.set()
    watcher.join(timeout=10)
    if watch["why"] == "gone":
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），安裝沒有完成。要再開機先報價、取得同意。\n")
        return 1
    if watch["why"] == "dead":
        echo("[local-ai-short-film] 雲端的完整安裝停了，上游還在空等，已經結束它。\n")
        return 1
    return code


def pending_films(home: Path, session: str) -> list[str]:
    """Film folders whose out/ has not come back from that machine yet."""
    folder = home / "film-pending"
    infos = [{**read_pending(f), "file": f.name} for f in sorted(folder.glob("*.json"))] if folder.is_dir() else []
    return [str(i.get("film", i["file"])) for i in infos if str(i.get("session", "h3")) == session]


def stop_after_film_error(home: Path, session: str) -> str | None:
    """STOP reason for `batch --stop-after` while a film on that machine has not brought out/ back, or None."""
    films = pending_films(home, session)
    if not films:
        return None
    return (f"這批加了 --stop-after，但這台機器（session {session}）上還有片的 out/ 沒拿回本機：{'、'.join(films)}。"
            f"這批拍完會關機，那支片的成果就跟著沒了。先執行 {pull_command(session, films[0])}（每支片各跑一次），或拿掉 --stop-after 再送這批")


def batch_pending_file(home: Path, session: str) -> Path:
    """Exists from the upload of a `colab batch` until its outputs are back next to each spec."""
    return home / "batch-pending" / (re.sub(r"[^\w.-]", "_", session) + ".json")


def batch_pull_command(session: str) -> str:
    return colab_command(session, "batch-pull")


def batch_pending_error(home: Path, session: str) -> str | None:
    """STOP reason while the last batch on that machine has not brought its outputs back, or None."""
    pending = batch_pending_file(home, session)
    if not pending.is_file():
        return None
    info = read_pending(pending)
    count = len(info["jobs"]) if isinstance(info.get("jobs"), dict) else "?"
    return (f"上一批 batch（session {session}，{info.get('started', '時間不明')} 送出，{count} 鏡）的成果還沒拿回本機。"
            "重跑會用新的批次名稱整批重拍，雲端還在跑時兩批會搶同一組 ComfyUI。"
            f"先執行 {batch_pull_command(session)}，它會等雲端跑完，再把成果放回各 spec 旁邊")


def batch_watchdog(cli: str, session: str, after: str, ids: list[str], proc, stop: threading.Event, watch: dict,
                   every: float = 300, missing_after: float = 600, limit: float = 7200) -> None:
    """Upstream's batch waits for DONE with no limit; end it when the batch never showed up, stopped, or ran too long."""
    started = time.monotonic()
    while not stop.wait(every):
        status, info = batch_state(cli, session, after, ids)
        if stop.is_set() or watch.get("done"):
            return  # upstream already brought the outputs back (with --stop-after it also stops the machine)
        elapsed = time.monotonic() - started
        why = None
        if status == "gone":
            why = "gone"
        elif status == "ok" and not info.get("batch"):
            # the zip appears once an upload is complete; after a retry line upstream may be sending it again
            age, retry = info.get("uploaded_age"), watch.get("retry_at")
            quiet = retry is None or time.monotonic() - retry >= UPLOAD_QUIET
            why = "missing" if isinstance(age, (int, float)) and age >= missing_after and quiet else None
        elif status == "ok" and not info.get("running") and not info.get("done"):
            why = "dead"
        if why is None and elapsed >= limit and not info.get("done"):
            why = "timeout"
        if why:
            watch["why"] = why
            proc.terminate()
            return


def run_batch(cli: str, cmd: list[str], repo: Path, stdin, session: str, jobs: dict[str, str], home: Path,
              watch_every: float = 300, stop_after: bool = False) -> int:
    """Run colab_h3.py batch, keeping a record from the upload until the outputs are back so they can still be fetched."""
    pending = batch_pending_file(home, session)
    after = dt.datetime.now().strftime("b%Y%m%d_%H%M%S")  # upstream names the batch after the local time, a moment later
    keep_awake()
    proc = subprocess.Popen(cmd, cwd=str(repo), env=colab_env(), stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    done, upload_failed, gone, misses = False, False, False, 0
    watch, stop, watcher = {"why": None}, threading.Event(), None
    for line in proc.stdout:
        echo(line)
        if line.startswith(UPLOAD_RETRY_LINE):
            watch["retry_at"] = time.monotonic()
        if line.startswith(BATCH_POLL_MISS):
            misses += 1
        elif BATCH_JOB_LINE.match(line) or line.startswith("[batch] "):
            misses = 0  # real progress; other lines can be the rest of the CLI's answer that the miss line began
        if BATCH_UPLOAD_LINE.match(line) and not pending.is_file():
            pending.parent.mkdir(parents=True, exist_ok=True)
            pending.write_text(json.dumps({"session": session, "after": after, "jobs": jobs, "epoch": time.time(), "stop_after": stop_after,
                                           "started": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False), encoding="utf-8")
            watcher = threading.Thread(target=batch_watchdog, args=(cli, session, after, list(jobs), proc, stop, watch),
                                       kwargs={"every": watch_every}, daemon=True)
            watcher.start()
        if line.startswith(BATCH_DONE_LINE):
            done = watch["done"] = True
        upload_failed = upload_failed or FILM_UPLOAD_FAILED in line
        # upstream asks every 15 seconds with no time limit and shows only the end of the CLI's answer
        if misses and (SESSION_GONE.search(line) or (line.startswith(BATCH_POLL_MISS) and misses % 20 == 0
                                                     and vm_setup_state(cli, session)[0] == "gone")):
            gone = True
            proc.terminate()
            break
    stop.set()
    if watcher is not None:
        watcher.join(timeout=10)
    code = proc.wait()
    if done:
        pending.unlink(missing_ok=True)  # upstream put every output back itself
        return code if code >= 0 else 0  # ended by the watch only after the outputs were already back
    gone = gone or watch["why"] == "gone"
    if watch["why"] == "missing":
        pending.unlink(missing_ok=True)
        echo("STOP：上傳完成後 10 分鐘，雲端都沒有解開這一批（解壓或開跑那一步沒成功，上游不會印原因），這批沒有開始拍。"
             f"機器開著照常扣單元；重送前先把情況告訴使用者，不用就 {colab_command(session, 'stop')}。\n")
        return 1
    if watch["why"] in ("dead", "timeout"):
        echo(("STOP：雲端的批次程式停了，沒有跑完。成果還沒拿回本機，" if watch["why"] == "dead" else
              "STOP：這批從上傳算起跑了 2 小時還沒完，多半是卡住了，機器開著照常扣單元。成果還沒拿回本機，")
             + f"馬上執行 {batch_pull_command(session)}，沒有人在查的話機器閒置約 20 分鐘就會被收回。"
             + ("它會拿回已經拍好的鏡。" if watch["why"] == "dead" else
                "雲端還在跑時它會等到時間到，再先把已經拍好的鏡拿回來；要等多久先問使用者（--wait <分鐘>）。")
             + "不要重跑 batch。\n")
        return 1
    if gone:
        pending.unlink(missing_ok=True)
        echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），這批還沒拿回來的成果沒了。重拍要再開機、再花單元，先告訴使用者。\n")
        return 1
    if pending.is_file():
        if upload_failed:
            pending.unlink()
            return code
        echo("STOP：這批的成果還沒拿回本機，雲端可能還在拍。不要重跑 batch（會用新的批次名稱整批重拍，兩批還會搶同一組 ComfyUI）；"
             f"馬上執行 {batch_pull_command(session)}，它只等和下載，不上傳也不開機。機器閒置約 20 分鐘會被收回。\n")
        return code or 1
    return code


def batch_state(cli: str, session: str, after: str, ids: list[str]) -> tuple[str, dict]:
    """("ok" | "gone" | "unreachable", info): the newest batch with exactly these jobs (name, running, done), the VM's boot time,
    whether /content/jobs exists, and how long ago the batch's zip appeared (the CLI writes it once the upload is complete)."""
    code = ("import glob, json, os, subprocess\n"
            f"after, ids, found = {json.dumps(after)}, {json.dumps(sorted(ids))}, None\n"
            "for f in sorted(glob.glob('/content/jobs/b*/jobs.json')):\n"
            "    name = os.path.basename(os.path.dirname(f))\n"
            "    try:\n        mine = sorted(j['id'] for j in json.load(open(f, encoding='utf-8')))\n"
            "    except Exception:\n        continue\n"
            "    if name >= after and mine == ids:\n        found = name\n"
            "import time\n"
            "info = {'batch': found, 'boot': time.time() - float(open('/proc/uptime').read().split()[0]),\n"
            "        'jobs_dir': os.path.isdir('/content/jobs')}\n"
            "zips = [z for z in glob.glob('/content/jobs/b*.zip') if not z.endswith(('_out.zip', '_pull.zip'))\n"
            "        and os.path.basename(z)[:-4] >= after]\n"
            "if zips:\n    info['uploaded_age'] = time.time() - max(os.path.getmtime(z) for z in zips)\n"
            "if found:\n"
            "    running = subprocess.run(['pgrep', '-f', 'run_batch.py ' + found], capture_output=True).returncode == 0\n"
            "    p = '/content/jobs/' + found + '/progress.jsonl'\n"
            "    prog = open(p, errors='replace').read() if os.path.exists(p) else ''  # read after: DONE is written before it ends\n"
            "    info.update(running=running, done='\"event\": \"DONE\"' in prog)\n"
            f"print({BATCH_MARK!r} + json.dumps(info))\n")
    answer = colab_exec(cli, session, code, BATCH_MARK)
    if answer is None:
        return "unreachable", {}
    if not answer:
        return "gone", {}
    try:
        info = json.loads(answer.splitlines()[0])
    except (ValueError, IndexError):
        return "unreachable", {}
    return ("ok", info) if isinstance(info, dict) else ("unreachable", {})


def fetch_batch_out(cli: str, session: str, batch: str, jobs: dict[str, str]) -> tuple[list[str], dict] | None:
    """Zip every job's out/ on the VM, download it and put each file next to its spec.

    Only jobs upstream has logged as finished (progress.jsonl) are taken, so this also works while the batch still runs
    and never copies a clip that is being written. Returns the ids that came out right and the error text of the failed ones.
    """
    code = ("import json, os, zipfile\n"
            f"d, ids = '/content/jobs/' + {json.dumps(batch)}, {json.dumps(sorted(jobs))}\n"
            "made, errs, finished = set(), {}, set()\n"
            "p = d + '/progress.jsonl'\n"
            "for l in (open(p, errors='replace').read().splitlines() if os.path.exists(p) else []):\n"
            "    try:\n        e = json.loads(l)\n    except ValueError:\n        continue\n"
            "    if e.get('event') == 'job':\n"
            "        finished.add(e.get('id'))\n"
            "        if e.get('ok'):\n            made.add(e.get('id'))\n"
            "        else:\n            errs[e.get('id')] = str(e.get('err', ''))[-300:]\n"
            "made = sorted(made)\n"
            "with zipfile.ZipFile(d + '_pull.zip', 'w', zipfile.ZIP_STORED) as z:\n"
            "    for i in ids:\n"
            "        out = os.path.join(d, i, 'out')\n"
            "        if i not in finished:\n            continue\n"
            "        for r, _, fs in os.walk(out):\n"
            "            for f in fs:\n"
            "                z.write(os.path.join(r, f), i + '/' + os.path.relpath(os.path.join(r, f), out).replace(os.sep, '/'))\n"
            f"print({BATCH_MARK!r} + json.dumps({{'made': made, 'errs': errs}}))\n")
    answer = colab_exec(cli, session, code, BATCH_MARK)
    try:
        found = json.loads(answer.splitlines()[0]) if answer else None
    except (ValueError, IndexError):
        found = None
    if not isinstance(found, dict) or not isinstance(found.get("made"), list):
        return None
    made, errs = found["made"], found.get("errs") if isinstance(found.get("errs"), dict) else {}
    with tempfile.TemporaryDirectory() as temporary:
        local = Path(temporary) / "batch_pull.zip"
        if not download_file(cli, session, f"/content/jobs/{batch}_pull.zip", local):
            return None
        try:
            with zipfile.ZipFile(local) as archive:
                for member in archive.namelist():
                    jid, _, rel = member.partition("/")
                    if jid not in jobs or not rel or any(part in ("", ".", "..") for part in rel.split("/")):
                        continue
                    target = Path(jobs[jid]) / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(member))
        except (OSError, zipfile.BadZipFile):
            return None
    return [str(i) for i in made], {str(k): str(v) for k, v in errs.items()}


def cmd_colab_batch_pull(home: Path, rest: list[str], idx: int, cli: str) -> int:
    """Wait for the recorded batch on the VM to end and put its outputs next to each spec, without uploading or booting."""
    args, wait, why = parse_wait(rest[idx + 1:])
    if why or args:
        print(f"STOP：{why or '用法：local_film_setup.py colab [--name 名稱] batch-pull [--wait 分鐘]'}。")
        return 2
    session = colab_session_name(rest, idx)
    pending = batch_pending_file(home, session)
    if not pending.is_file():
        print(f"[local-ai-short-film] session {session} 沒有還沒拿回來的 batch。")
        return 0
    info = read_pending(pending)
    jobs = info.get("jobs")
    if not isinstance(jobs, dict) or not jobs or not isinstance(info.get("after"), str):
        print(f"STOP：中斷紀錄讀不懂（{pending}）。確認雲端那批不要了，就把這個檔移到垃圾桶。")
        return 2
    again = batch_pull_command(session)
    minutes = wait_minutes(info, wait, "這一批")
    keep_awake()
    echo(f"[local-ai-short-film] 等雲端這批跑完（最久 {minutes} 分鐘，每分鐘看一次，機器開著照常扣單元），再把成果放回各 spec 旁邊。\n")
    state, misses = {}, 0
    for attempt in range(minutes):
        if attempt:
            time.sleep(60)
        status, current = batch_state(cli, session, info["after"], list(jobs))
        if status == "gone":
            pending.unlink(missing_ok=True)
            echo("STOP：雲端機器已經不在（閒置約 20 分鐘會被收回），這批還沒拿回來的成果沒了。重拍要再開機、再花單元，先告訴使用者。\n")
            return 1
        if status == "unreachable":
            misses += 1
            if not state and misses >= 5:
                echo(f"STOP：連不上雲端機器（colab 指令一直失敗），成果還沒拿回來。先用 {colab_command(session, 'status')} 確認，再執行 {again}；不要重跑 batch。\n")
                return 1
            continue
        state, misses = current, 0
        if not state.get("batch"):
            pending.unlink(missing_ok=True)
            epoch, boot = info.get("epoch"), state.get("boot")
            # upstream makes /content/jobs right before the upload, so a machine without it is not the one the batch went to
            if state.get("jobs_dir") is False or (isinstance(epoch, (int, float)) and isinstance(boot, (int, float)) and boot > epoch + 60):
                echo("STOP：現在這台機器是這批送出之後才開的，送出時那台已經被收回，這批的成果沒了。重拍要再花單元，先告訴使用者。\n")
                return 1
            echo("[local-ai-short-film] 雲端沒有這一批（上傳完成前就停了），沒有東西要拿回來，可以重跑 batch。\n")
            return 0
        if not state.get("running"):
            break
    else:
        partial = fetch_batch_out(cli, session, str(state["batch"]), {str(k): str(v) for k, v in jobs.items()}) if state.get("batch") else None
        got = (f"已經拍好的 {len(partial[0])} 鏡先拿回來放到各 spec 旁邊了（{' '.join(partial[0]) or '還沒有'}）；"
               if partial is not None else "")
        echo("STOP：雲端這批還沒跑完（或一直連不上），機器開著照常扣單元（G4 每小時約 8.9 單元）。" + got
             + f"紀錄還留著。把已經花的時間告訴使用者，由使用者決定：繼續等就問要等多久，馬上執行 {again} --wait <分鐘>；"
             f"放棄就把工具資料夾 batch-pending/ 裡這台的紀錄移到垃圾桶，再 {colab_command(session, 'stop')}，還沒拿回的成果會跟著沒了。"
             "沒有人在查的話，機器閒置約 20 分鐘就會被收回。\n")
        return 1
    fetched = fetch_batch_out(cli, session, str(state["batch"]), {str(k): str(v) for k, v in jobs.items()})
    if fetched is None:
        echo(f"STOP：雲端這批已經結束，但下載失敗，成果還沒拿回本機。不要重跑 batch；機器閒置約 20 分鐘會被收回，馬上再執行 {again}。\n")
        return 1
    pending.unlink(missing_ok=True)
    made, errs = fetched
    missing = sorted(set(jobs) - set(made))
    stopped = ""
    if info.get("stop_after") is True and not state.get("done"):
        stopped = ("這批原本加了 --stop-after，但雲端那批沒有正常跑完，先不關機：要重拍沒拍出來的鏡就用這台（重開機要再整套安裝），"
                   f"不需要就 {colab_command(session, 'stop')}。")
    elif info.get("stop_after") is True:
        films = pending_films(home, session)
        if films:
            stopped = (f"這批原本加了 --stop-after，但這台還有片的 out/ 沒拿回本機（{'、'.join(films)}），先不關機。"
                       f"先執行 {pull_command(session, films[0])}（每支片各跑一次），拿回來後再 {colab_command(session, 'stop')}。")
        else:
            try:
                done = subprocess.run([cli, "stop", "-s", session], capture_output=True, text=True, encoding="utf-8",
                                      errors="replace", timeout=300, env=colab_env())
                said = (done.stdout + done.stderr).strip()
                stopped = ("機器已經不在了，不用關機。" if SESSION_GONE.search(said) else
                           "照這批原本的 --stop-after 關機了：" + said[-200:] + "。" if done.returncode == 0 else "")
            except (OSError, subprocess.TimeoutExpired):
                stopped = ""
            stopped = stopped or f"這批原本加了 --stop-after，但關機沒有成功，用 {colab_command(session, 'stop')} 再關一次。"
    for jid in missing:
        echo(f"   {jid}: 沒拍出來" + (f"\n      {errs[jid]}" if errs.get(jid) else "") + "\n")
    echo(f"[local-ai-short-film] 這批 {len(jobs)} 鏡拿回 {len(made)} 鏡，成品放回各 spec 旁邊。"
         + (f"沒拍出來：{' '.join(missing)}（原因在上面；要重拍就只送這幾鏡）。" if missing else "")
         + ("" if state.get("done") else "雲端那批沒有正常跑完，只拿回已經拍好的鏡。")
         + (stopped or f"機器還開著，不再需要就 {colab_command(session, 'stop')}。") + "\n")
    return 1 if missing else 0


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
        return battle_film_error(fd, pos[1:], env_values, colab_session_name(rest, idx), fd.resolve().relative_to(repo.resolve()).as_posix())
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
    global HOME_OPTION
    saved = HOME_OPTION
    HOME_OPTION = f"--home {shell_arg(str(args.home))} " if getattr(args, "home_given", False) else ""
    try:
        return colab_main(args)
    finally:
        HOME_OPTION = saved


def colab_main(args: argparse.Namespace) -> int:
    accept_fails = ACCEPT_FAILS in args.colab_args
    rest = [t for t in args.colab_args if t not in ("--yes", ACCEPT_FAILS)]
    approved = "--yes" in args.colab_args
    if rest[:1] == ["--"]:
        rest = rest[1:]
    idx, refused = colab_subcommand(rest)
    if refused:
        print(f"STOP：{refused}。")
        return 2
    if idx is None:
        print("用法：local_film_setup.py colab [--name 名稱] <check|status|stop|start|batch|smoke|film|pull|batch-pull|forget|keepalive|full-setup|hybrid> [參數] [--yes]")
        return 2
    for i, tok in enumerate(rest[:idx]):
        if tok == "--name" and rest[i + 1].startswith("-"):  # upstream argparse would read -x as an option
            rest[i:i + 2] = [f"--name={rest[i + 1]}"]
            idx -= 1
            break
    sub = "help" if rest[idx] in ("-h", "--help") else rest[idx]
    if sub not in COLAB_FREE | {"pull", "batch-pull", "forget", "help"}:
        name, where = (hybrid_sessions(1)[0], "COLAB_NAME") if sub == "hybrid" else (colab_session_name(rest, idx), "--name")
        if not SAFE_SESSION.fullmatch(name):
            print(f"STOP：會開機或讓機器開著的指令，session 名稱只能用文字、數字與 _ - .，而且不能用 - 或 . 開頭（{where} 是 {name!r}）："
                  "腳本印給使用者照做的指令沒辦法在每種終端機都安全加上引號。換一個名稱再跑；"
                  f"這個名稱的機器若已經開著，換名稱會另開一台、舊的照樣扣單元：先把要的成果拿回來，再用 {colab_command(name, 'stop')} 關掉它"
                  + ("（hybrid --machines 2 的第二台是同名加 _2，也要一起關）" if sub == "hybrid" else "") + "。")
            return 2
    path, state = load_state(args.home)
    up = (state or {}).get("upstream") or {}
    repo = Path(up.get("path", "")) if up.get("path") else None
    if not repo or not (repo / "cloud" / "colab_h3.py").is_file():
        print(f"STOP：找不到含 cloud/colab_h3.py 的上游副本；先跑 {install_for_colab(state)}。")
        return 2
    machines, hybrid_cloud = 1, True
    if sub == "batch":
        why = (batch_preflight_error(repo, rest[idx + 1:]) or batch_pending_error(args.home, colab_session_name(rest, idx))
               or (stop_after_film_error(args.home, colab_session_name(rest, idx)) if wants_flag(rest[idx + 1:], "--stop-after", 3) else None))
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub == "film":
        fd = film_folder(repo, rest[idx + 1:])
        why = film_voice_guard(repo, rest, idx) or (film_pending_error(args.home, repo, fd, colab_session_name(rest, idx))
                                                    if fd is not None else None)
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
        why = hybrid_env_error()
        if why:
            print(f"STOP：{why}。")
            return 2
        hybrid_cloud = hybrid_shared_shots(repo, tail) >= hybrid_min()  # fewer shared shots: upstream opens no Colab at all
        if hybrid_cloud and not hybrid_share_ok():
            print("STOP：環境變數 HYBRID_CLOUD_SHARE 要是數字（例如 0.6；上游讀不懂時會直接結束），改好或拿掉再跑。")
            return 2
    # Check the token before running the CLI at all (colab_cli_info would call `colab version`).
    if not find_colab_cli():
        print(f"STOP：找不到 colab 指令；重跑 {install_for_colab(state)}，或 uv tool install {COLAB_PACKAGE}。")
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
    if sub == "batch-pull":
        return cmd_colab_batch_pull(args.home, rest, idx, find_colab_cli())
    if sub not in COLAB_FREE | {"help"}:
        cost = COLAB_COST.get(sub, "會開或保持 Colab 機器，依開機時間扣運算單元（G4 每小時約 8.9 單元）")
        if sub == "film" and film_is_battle(repo, rest[idx + 1:]):
            cost = BATTLE_FILM_COST
        if machines > 1:
            cost = f"同一帳號開 {machines} 台 G4，開著時合計約 20 單元／小時，每台各自開機；單台參考：{cost}"
        if not hybrid_cloud:
            cost = f"鏡頭（不含接力鏡）少於 {hybrid_min()} 支（HYBRID_MIN），上游預計全部在本機跑、不開雲端機器，不花單元"
        if not state.get("colab_h3_region_ack"):
            print("STOP：使用者還沒確認 MiniMax H3 授權地區風險（Colab G4 機房在美國／歐盟，屬授權排除地區）。"
                  f"先讓使用者讀 references/colab-cloud.md〈授權地區〉，同意後執行 {tool_command('colab-ack', '--accept-h3-region-risk')}。")
            return 3
        if not approved:
            if hybrid_cloud:
                print(f"STOP：{sub} 會花 Colab 運算單元：{cost}。{gate_stop_hint(sub, colab_session_name(rest, idx), machines, hybrid_cloud)}。"
                      "把花費告訴使用者、取得同意後，同一行加 --yes 再執行。")
            else:
                print(f"STOP：hybrid 這次預計不花 Colab 運算單元：{cost}。把這點告訴使用者、取得同意後，同一行加 --yes 再執行。")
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
    taken, unknown = hybrid_taken(find_colab_cli(), machines) if sub == "hybrid" and hybrid_cloud else ([], [])
    if sub == "hybrid":
        print("[local-ai-short-film] " + (f"第二台的 session 名稱是 {hybrid_sessions(machines)[1]}。" if machines > 1 and hybrid_cloud else "")
              + hybrid_stop_steps(machines, taken, cloud=hybrid_cloud, unknown=unknown) + "。", flush=True)
    if sub in GUARDED_SUBS:
        stopped = setup_guard(find_colab_cli(), colab_session_name(rest, idx), sub, repo, accept_fails)
        if stopped is not None:
            return stopped
    if sub == "film":
        return run_film(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx), film_folder(repo, rest[idx + 1:]), args.home)
    if sub == "batch":
        return run_batch(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx), batch_jobs(repo, rest[idx + 1:]), args.home,
                         stop_after=wants_flag(rest[idx + 1:], "--stop-after", 3))
    if sub not in COLAB_FREE | {"help"}:
        keep_awake()  # start, smoke, keepalive, batch and hybrid wait on the VM too; a sleeping computer stops the polling
    h3_only = sub == "start" and wants_h3_only(rest[idx + 1:])
    if sub in ("start", "full-setup") and not h3_only:
        code = run_setup(find_colab_cli(), cmd, repo, stdin, colab_session_name(rest, idx))
    else:
        try:
            code = subprocess.call(cmd, cwd=str(repo), env=hybrid_env(machines) if sub == "hybrid" else colab_env(), stdin=stdin)
        except KeyboardInterrupt:
            if sub == "hybrid":  # an interrupted run is one upstream does not clean up
                print("\n[local-ai-short-film] hybrid 被中斷。" + hybrid_stop_steps(machines, taken, True, hybrid_cloud, unknown) + "。", flush=True)
            raise
    if sub == "hybrid":  # the note printed at the start has scrolled away by now
        print(f"[local-ai-short-film] hybrid 結束（結束代碼 {code}）。" + hybrid_stop_steps(machines, taken, cloud=hybrid_cloud, unknown=unknown) + "。", flush=True)
    if sub in ("start", "full-setup"):
        return post_setup_check(find_colab_cli(), colab_session_name(rest, idx), h3_only, code)
    return code


def cmd_runpod_ack(args: argparse.Namespace) -> int:
    path, state = load_state(args.home)
    if state is None:
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '--tier colab', args.home)}（或本機版的 install）。")
        return 1
    if args.revoke:
        state.pop("runpod_h3_region_ack", None)
        path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("已撤銷：之後開 RunPod 跑 H3 前要重新確認。")
        return 0
    if not args.accept_h3_region_risk:
        print("要先由使用者讀過 references/colab-cloud.md〈Colab 開不到 G4 時：RunPod〉的授權地區說明，親口同意後才加 --accept-h3-region-risk。")
        return 2
    state["runpod_h3_region_ack"] = {"at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                                     "note": "user accepted: RunPod pods can land in the US/EU/UK/KR, excluded by the MiniMax H3 licence"}
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"已記錄使用者確認 RunPod 的 H3 授權地區風險：{path}")
    return 0


def runpod_key_env() -> tuple[dict | None, str | None]:
    """Environment for runpod_h3.py with the key file from ~/.codex/secrets, or (None, STOP reason). Never reads the key.

    Upstream prefers RUNPOD_API_KEY over the file and accepts RUNPOD_KEY_FILE anywhere; both are dropped so the
    only key it can use is the one kept in ~/.codex/secrets.
    """
    env = dict(os.environ)
    for name in (*COLAB_ENV_DROP, "RUNPOD_API_KEY", "RUNPOD_KEY_FILE"):
        env.pop(name, None)
    keyfile = RUNPOD_KEY_FILE
    if not keyfile.is_file():
        return None, (f"找不到 RunPod API 金鑰檔 {keyfile}。請使用者自己在 RunPod 建金鑰（REST 的 Pods 要 Read／Write、GraphQL 給 Read），"
                      "存成這個檔、權限 600；不要貼進聊天、repo 或 .env")
    if not on_windows() and keyfile.stat().st_mode & 0o077:
        return None, f"{keyfile} 的權限太寬，先執行 chmod 600 {shell_arg(str(keyfile))}"
    env["RUNPOD_KEY_FILE"] = str(keyfile)
    return env, None


def runpod_parse(rest: list[str]) -> tuple[str | None, dict, str | None]:
    """(subcommand, options, STOP reason). Only exact option names pass: upstream argparse accepts abbreviations."""
    if not rest or rest[0] in ("-h", "--help"):
        return None, {}, None
    sub, opts = rest[0], {"gpu": "5090", "specs": [], "stop_after": False, "keep": False}
    if sub not in RUNPOD_FREE | RUNPOD_PAID:
        return None, {}, f"runpod 只接受 check、status、stop、start、batch，看到 {sub}"
    i, tail = 1, rest[1:]
    if sub in RUNPOD_FREE and tail:
        return sub, opts, f"{sub} 不接受其他參數"
    while i < len(rest):
        tok = rest[i]
        name, eq, value = tok.partition("=")
        if name in ("--gpu", "--disk"):
            if not eq:
                if i + 1 >= len(rest):
                    return sub, opts, f"{name} 後面要接值"
                value, i = rest[i + 1], i + 1
            if name == "--gpu" and value not in RUNPOD_GPUS:
                return sub, opts, f"--gpu 只能是 {'、'.join(RUNPOD_GPUS)}"
            if name == "--disk" and not (value.isascii() and value.isdigit() and int(value) >= RUNPOD_MIN_DISK):
                return sub, opts, f"--disk 要是 {RUNPOD_MIN_DISK} 以上的整數（GB；模型約 55 GB 加上 torch 與 ComfyUI，太小會在開機計費後才失敗）"
            if name == "--gpu":
                opts["gpu"] = value
        elif tok == "--stop-after" and sub == "batch":
            opts["stop_after"] = True
        elif tok == RUNPOD_KEEP and sub == "batch":
            opts["keep"] = True
        elif tok.startswith("-"):
            return sub, opts, f"不認得的選項 {tok}（縮寫或其他選項一律不放行）"
        elif sub == "batch":
            opts["specs"].append(tok)
        else:
            return sub, opts, f"start 不接受 spec，看到 {tok}；要跑鏡頭用 batch"
        i += 1
    if sub == "batch":
        if not opts["specs"]:
            return sub, opts, "batch 至少要一個 spec.json"
        if len(opts["specs"]) > BATCH_MAX_SPECS:
            return sub, opts, (f"一次 batch 最多 {BATCH_MAX_SPECS} 鏡（沿用 Colab 的上限：上游把整批壓成一個檔上傳），"
                               f"這次是 {len(opts['specs'])} 鏡；分批送，前面幾批用 {RUNPOD_KEEP}，最後一批用 --stop-after")
        if opts["stop_after"] == opts["keep"]:
            return sub, opts, (f"batch 要明寫 --stop-after（跑完刪機、停止計費）或 {RUNPOD_KEEP}（機器留著給下一批，之後一定要 runpod stop）其中一個")
    return sub, opts, None


def runpod_cost(sub: str, opts: dict) -> str:
    price, sec = RUNPOD_GPUS[opts["gpu"]]
    base = (f"{opts['gpu']} 上游 2026-11-13 實測約 US${price}／小時（實際單價看 runpod check），從開機到 stop 一直計費；"
            f"每次開機到可拍約 {RUNPOD_BOOT_MIN} 分鐘（含重下 55 GB 模型）")
    if sub == "start":
        return base + f"，光開機約 US${price * RUNPOD_BOOT_MIN / 60:.2f}，之後每開著一小時約 US${price}"
    n = len(opts["specs"])
    minutes = RUNPOD_BOOT_MIN + n * sec / 60
    return (base + f"；這批 {n} 鏡以 5 秒 DMAD 估約 {minutes:.0f} 分鐘、約 US${price * minutes / 60:.2f}"
            "（14 步或較長的鏡會加倍；機器已開著時不含開機）" + ("，跑完自動刪機" if opts["stop_after"] else "，跑完機器仍開著、繼續計費"))


def runpod_install(state: dict | None) -> str:
    """The install that fetches or updates the copy (runpod needs no Colab CLI, so a local install keeps its tier)."""
    state = state or {}
    tier = "colab" if state.get("mode") in (None, "colab") else state.get("selected_tier", "auto")
    return tool_command("install", f"--tier {tier}") + (reinstall_note(state) if state else "")


def cmd_runpod(args: argparse.Namespace) -> int:
    rest = [t for t in args.runpod_args if t != "--yes"]
    approved = "--yes" in args.runpod_args
    sub, opts, why = runpod_parse(rest)
    if why:
        print(f"STOP：{why}。")
        return 2
    if sub is None:
        print("用法：local_film_setup.py runpod [--home DIR] <check|status|stop|start [--gpu 5090|pro6000]|"
              f"batch spec.json ... (--stop-after|{RUNPOD_KEEP})> [--yes]")
        return 2
    path, state = load_state(args.home)
    up = (state or {}).get("upstream") or {}
    repo = Path(up.get("path", "")) if up.get("path") else None
    if not repo or not (repo / "cloud" / "colab_h3.py").is_file():
        print(f"STOP：找不到上游副本；先跑 {runpod_install(state)}。")
        return 2
    if not (repo / "cloud" / "runpod_h3.py").is_file():
        print(f"STOP：副本裡沒有 cloud/runpod_h3.py（上游 2026-11-13 才加入）；先重跑 install 更新副本：{runpod_install(state)}。")
        return 2
    env, why = runpod_key_env()
    if why:
        print(f"STOP：{why}。")
        return 2
    for tok in opts["specs"]:
        why = spec_error(copy_relative(repo, tok), tok)
        if why:
            print(f"STOP：{why}。")
            return 2
    if sub in RUNPOD_PAID:
        cost = runpod_cost(sub, opts)
        if not state.get("runpod_h3_region_ack"):
            print("STOP：使用者還沒確認 RunPod 的 MiniMax H3 授權地區風險（RunPod 機房可能在美國／歐盟／英國／南韓，屬授權排除地區）。"
                  "先讓使用者讀 references/colab-cloud.md〈Colab 開不到 G4 時：RunPod〉，同意後執行 "
                  f"{tool_command('runpod-ack', '--accept-h3-region-risk', args.home)}。")
            return 3
        last = (state.get("runpod_last") or {})
        if RUNPOD_UPSTREAM_STATE.exists() and last.get("code") != 0:
            # Upstream rents a NEW pod when the remembered one is running but not installed, and forgets the old one.
            print("STOP：上一次 runpod start／batch 沒有正常結束（被中斷、逾時或失敗），那台可能裝到一半還開著、持續扣錢；"
                  "這時重跑，上游會另租一台、改記新的那台，舊的就沒人管了。先跑 "
                  f"{tool_command('runpod', 'status', args.home)}，再 {tool_command('runpod', 'stop', args.home)}，"
                  "並請使用者到 RunPod 網頁的 Pods 頁確認沒有多出來的機器，之後才重新開始。")
            return 2
        if not approved:
            print(f"STOP：{sub} 會從使用者的 RunPod 儲值扣錢：{cost}。把花費告訴使用者、取得同意後，同一行加 --yes 再執行。")
            return 3
        print(f"[local-ai-short-film] 已取得同意：runpod {sub}（{cost}）")
    py = python_312()
    if not py:
        print("STOP：找不到 Python 3.12 以上（上游雲端腳本用到 3.12 才有的語法）。")
        return 2
    cmd = py + ["cloud/runpod_h3.py", *[t for t in rest if t != RUNPOD_KEEP]]
    if sub in RUNPOD_PAID:
        # Written before the run: if this process is killed (agent timeout, Ctrl-C) the record stays "not finished".
        set_state_field(args.home, runpod_last={"sub": sub, "code": None,
                                                "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")})
        if not opts["stop_after"]:
            print(f"[local-ai-short-film] 這台機器會一直開著扣錢，直到 {tool_command('runpod', 'stop', args.home)}。", flush=True)
    code = subprocess.call(cmd, cwd=str(repo), env=env)
    if sub in RUNPOD_PAID:
        set_state_field(args.home, runpod_last={"sub": sub, "code": code,
                                                "at": dt.datetime.now().astimezone().isoformat(timespec="seconds")})
    if sub in RUNPOD_PAID and (code != 0 or not opts["stop_after"]):
        print(f"[local-ai-short-film] 提醒：機器可能還開著、持續扣錢。先用 {tool_command('runpod', 'status', args.home)} 確認，"
              f"用完一定要 {tool_command('runpod', 'stop', args.home)}；刪除失敗時到 RunPod 網頁的 Pods 手動 Terminate。")
    return code


def cmd_record_runtime(args: argparse.Namespace) -> int:
    path = args.home / STATE_FILE
    if not path.is_file():
        print(f"STOP：找不到 {path}，先跑 {tool_command('install', '', args.home)}。")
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
        rest, home, given = argv[1:], default_home(), False
        if rest[:1] == ["--home"] and len(rest) > 1:
            home, rest, given = Path(rest[1]).expanduser(), rest[2:], True
        return cmd_colab(argparse.Namespace(home=home, colab_args=rest, home_given=given))
    if argv[:1] == ["runpod"]:
        rest, home = argv[1:], default_home()
        if rest[:1] == ["--home"] and len(rest) > 1:
            home, rest = Path(rest[1]).expanduser(), rest[2:]
        return cmd_runpod(argparse.Namespace(home=home, runpod_args=rest))
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("colab", help="run upstream cloud/colab_h3.py: colab [--home DIR] <colab_h3 args> [--yes]")
    sub.add_parser("runpod", help="run upstream cloud/runpod_h3.py: runpod [--home DIR] <check|status|stop|start|batch> [--yes]")
    for name in ("detect", "install", "status", "record-runtime", "groq-pick", "colab-ack", "runpod-ack"):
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
        if name in ("colab-ack", "runpod-ack"):
            mode = p.add_mutually_exclusive_group()
            mode.add_argument("--accept-h3-region-risk", action="store_true",
                              help="record that the user read and accepted the MiniMax H3 licence-region risk")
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
                "record-runtime": cmd_record_runtime, "groq-pick": cmd_groq_pick, "colab-ack": cmd_colab_ack,
                "runpod-ack": cmd_runpod_ack}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
