#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only / no-credential trial of existing open-source QQ group-join projects (group A).
Runs ONLY on a disposable cloud Ubuntu runner. Never logs into any QQ account.
"""
import json, os, re, shutil, subprocess, sys, time, hashlib
from pathlib import Path

BASE = Path("/tmp/qqgrp_probe_C")
BASE.mkdir(parents=True, exist_ok=True)
REPOS = [
    ("Hxjjxg/qq_group_join", "QQ扫码登录一键生成任意群加群链接CLI"),
    ("Hxjjxg/qq_group_join_extension", "MV3扩展复用qun.qq.com会话生成加群链接"),
    ("zjj1280637679-ship-it/astrbot_plugin_auto_join_group_invite", "邀请入群自动审批+白名单风控"),
    ("keaikeai1234567/qq-group-join-leave-manager", "qfun入退群管家脚本"),
    ("LinYiOWO/QQ_group_join", "QQ群加入相关(描述空,待核验)"),
]
KEYWORDS = ["joinGroup", "join_group", "searchGroup", "search_group", "set_group_add_request",
            "加群", "搜群", "采集群", "入群问题", "验证问题", "answer", "答题", "批量"]
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".rar", ".7z", ".exe", ".dll", ".so", ".mp4"}

def run(cmd, cwd=None, timeout=60):
    try:
        p = subprocess.run(cmd, cwd=cwd, shell=False, capture_output=True, text=True,
                           timeout=timeout, errors="replace")
        return p.returncode, (p.stdout or "") + ("\n[stderr]\n" + p.stderr if p.stderr else "")
    except subprocess.TimeoutExpired as e:
        return 124, f"[TIMEOUT {timeout}s]"
    except Exception as e:
        return -1, f"[ERR {type(e).__name__}: {e}]"

def probe(full, claim):
    name = full.split("/")[-1]
    dest = BASE / name
    rec = {"repo": full, "claim": claim, "url": "https://github.com/" + full,
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    # GitHub metadata (read-only)
    rc, out = run(["curl", "-sSL", "--max-time", "20",
                   "https://api.github.com/repos/" + full], timeout=25)
    try:
        meta = json.loads(out)
        rec["github"] = {k: meta.get(k) for k in
                         ("full_name", "description", "stargazers_count", "pushed_at",
                          "archived", "license", "default_branch", "language")}
        rec["github"]["spdx"] = (meta.get("license") or {}).get("spdx_id")
    except Exception:
        rec["github"] = {"fetch_rc": rc, "raw_head": out[:200]}
    # Clone
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    rc, out = run(["git", "clone", "--depth", "1", "--filter=blob:none",
                   "https://github.com/" + full + ".git", str(dest)], timeout=120)
    rec["clone_rc"] = rc
    rec["clone_log"] = out[-600:]
    if rc != 0 or not dest.exists():
        rec["status"] = "clone_failed"
        return rec
    files = []
    for p in dest.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            files.append(str(p.relative_to(dest)))
    rec["file_count"] = len(files)
    rec["files_sample"] = sorted(files)[:80]
    # README excerpt
    readmes = [f for f in files if re.match(r"^readme(\.|$|[-_.])", f, re.I)]
    rec["readme"] = readmes[0] if readmes else ""
    if readmes:
        try:
            txt = (dest / readmes[0]).read_text(encoding="utf-8", errors="replace")
            rec["readme_head"] = txt[:3000]
            rec["readme_join_hits"] = [ln.strip()[:200] for ln in txt.splitlines()
                                       if any(k.lower() in ln.lower() for k in ("加群", "搜群", "答题", "入群问题", "join", "风控"))][:30]
        except Exception as e:
            rec["readme_error"] = str(e)
    # Dependency manifests
    deps = [f for f in files if os.path.basename(f) in ("requirements.txt", "package.json", "pyproject.toml",
            "go.mod", "pom.xml", "Cargo.toml", "composer.json", "docker-compose.yml", "compose.yaml")]
    rec["manifests"] = deps[:20]
    for d in deps[:4]:
        try:
            rec["manifest_" + d.replace("/", "_")] = (dest / d).read_text(encoding="utf-8", errors="replace")[:1800]
        except Exception:
            pass
    # Static keyword scan of source (read-only)
    hits = {}
    scanned = 0
    for rel in files:
        if Path(rel).suffix.lower() in SKIP_EXT:
            continue
        fp = dest / rel
        if fp.stat().st_size > 400000:
            continue
        try:
            txt = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        scanned += 1
        found = sorted(k for k in KEYWORDS if k.lower() in txt.lower())
        if found:
            hits[rel] = found
    rec["scanned_text_files"] = scanned
    rec["keyword_hits"] = dict(list(hits.items())[:40])
    rec["keyword_file_total"] = len(hits)
    # Attempt harmless entrypoint / dependency check (no account, no network login)
    cmds = []
    if (dest / "requirements.txt").exists():
        cmds.append(("pip_install_dry", [sys.executable, "-m", "pip", "install", "--dry-run", "-r", "requirements.txt"]))
    if (dest / "pyproject.toml").exists():
        cmds.append(("python_compile_all", [sys.executable, "-m", "compileall", "-q", str(dest)]))
    if (dest / "package.json").exists():
        cmds.append(("npm_manifest_check", ["npm", "pkg", "get", "name", "version", "scripts"]))
    trials = {}
    for label, c in cmds:
        rrc, rout = run(c, cwd=str(dest), timeout=60)
        trials[label] = {"rc": rrc, "out": rout[-1500:]}
    rec["trials"] = trials
    rec["status"] = "cloned_and_probed"
    return rec

def main():
    results = []
    for full, claim in REPOS:
        print("PROBING", full, flush=True)
        try:
            results.append(probe(full, claim))
        except Exception as e:
            results.append({"repo": full, "status": "error", "error": repr(e)})
    out = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "oss_probe_C.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE", len(results), "->", out, flush=True)

if __name__ == "__main__":
    main()
