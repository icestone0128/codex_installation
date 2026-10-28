"""Reconstruct Item 18 and verify it in an unregistered, clean local runtime.

Run with an existing Python 3.12 interpreter. Reuses uv's download cache only;
does not alter HOME, existing Agent entrypoints, shell profiles or runtimes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def run(command, *, env, log, cwd=None):
    result = subprocess.run([str(x) for x in command], env=env, cwd=cwd,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(result.stdout, encoding="utf-8")
    print(f"STEP={log.stem} EXIT={result.returncode}", flush=True)
    if result.returncode:
        print(result.stdout[-6000:], flush=True)
        raise RuntimeError(f"Failed: {log.name}")
    return result.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item", type=Path, required=True)
    ap.add_argument("--audit-root", type=Path, required=True)
    ap.add_argument("--source-skill", type=Path, required=True)
    ap.add_argument("--fixture", type=Path, required=True)
    args = ap.parse_args()
    root = args.audit_root.resolve()
    if root.exists():
        raise ValueError("Audit directory must be new; previous evidence is preserved")
    root.mkdir(parents=True)
    text = args.item.read_text(encoding="utf-8")
    body = text.split("<!-- BEGIN EMBEDDED_SKILLS -->", 1)[1]
    match = re.search(r"````bash\n(.*?)\n````", body, re.S)
    if not match:
        raise ValueError("Self-contained shell block not found")
    staging = root / "extracted"
    bootstrap = root / "rebuild-item18.sh"
    bootstrap.write_text(match[1].replace("{{SYNC_ROOT}}", str(staging)), encoding="utf-8")
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    env["AGENT_DATA_HOME"] = str(root / "local-data")
    env["PYTHONNOUSERSITE"] = "1"
    env["PYTHONPYCACHEPREFIX"] = str(root / "cache/python")
    logs = root / "logs"
    run(["bash", bootstrap], env=env, log=logs / "01-rebuild.log")
    package = staging / "skills/doc-to-md"
    inventory = []
    for source in sorted(args.source_skill.rglob("*")):
        rel = source.relative_to(args.source_skill)
        if not source.is_file() or any(p in ("__pycache__", ".git") for p in rel.parts):
            continue
        target = package / rel
        expected = source.read_bytes().replace(b"{{SYNC_ROOT}}", str(staging).encode())
        if not target.is_file() or expected != target.read_bytes():
            raise ValueError(f"Package mismatch: {rel}")
        inventory.append(rel.as_posix())
    print(f"RECONSTRUCTED_IDENTICAL={len(inventory)}", flush=True)
    runtime = root / "runtime"
    run([sys._base_executable, "-m", "venv", runtime], env=env, log=logs / "02-venv.log")
    python = runtime / "bin/python3"
    # Same declared requirements as install.sh --with-ocr, in a new venv.
    # uv reuses its package-download cache; no installed package is inherited.
    run(["uv", "pip", "install", "--python", python, "--upgrade",
         "-r", package / "scripts/requirements.txt",
         "-r", package / "scripts/requirements-ocr.txt"], env=env, log=logs / "03-dependencies.log")
    scripts = package / "scripts"
    run([python, scripts / "ocr_to_md.py", "--doctor", "--warmup"], env=env,
        log=logs / "04-fresh-models.log")
    run([python, "-m", "unittest", "discover", "-s", scripts / "tests", "-q"],
        env=env, log=logs / "05-tests.log", cwd=root)
    run([python, scripts / "doc_md_router.py", args.fixture.resolve(),
         "-o", root / "conversion", "--bundled-only", "--no-convert-chinese",
         "--output-mode", "combined"], env=env, log=logs / "06-real-conversion.log", cwd=root)
    manifests = list((root / "conversion").glob("*/*_manifest.json"))
    if len(manifests) != 1:
        raise ValueError("Expected one conversion manifest")
    data = json.loads(manifests[0].read_text(encoding="utf-8"))
    summary = {
        "item_sha256": hashlib.sha256(args.item.read_bytes()).hexdigest(),
        "files": inventory, "python_scripts": [p for p in inventory if p.endswith(".py")],
        "fresh_venv": True, "fresh_model_cache": str(root / "local-data/doc-to-md/ocr-models"),
        "placeholder_expansion": "Only the documented SYNC_ROOT substitution",
        "engine_version": data["engine_version"], "pages": data["pages"],
        "methods": [p["method"] for p in data["page_results"]],
        "statuses": [p["status"] for p in data["page_results"]],
        "raw_text": [p["raw_text"] for p in data["page_results"]],
        "all_pages_succeeded": all(not p["error"] for p in data["page_results"]),
        "test_log": str(logs / "05-tests.log"),
        "limits": ["Mac clean runtime only; not a Windows-machine test",
                   "Required dependencies installed from embedded lists with uv",
                   "Original OS installers inspected; shell-profile changes not executed",
                   "AI proofreading remains agent-dependent"],
    }
    (root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("files", "raw_text")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
