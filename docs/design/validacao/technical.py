"""WD-01: run identical commands in disposable, secret-free Git archives."""
import json
import os
import pathlib
import platform
import shutil
import subprocess
import tarfile
import time

OUT = pathlib.Path(os.environ["WD_OUT"])
CHECKOUTS = pathlib.Path(os.environ["WD_CHECKOUTS"])
BASE = os.environ["WD_BASE"]
HEAD = os.environ["GITHUB_SHA"]
LOGS = OUT / "03-testes"
LOGS.mkdir(parents=True, exist_ok=True)
CHECKOUTS.mkdir(parents=True, exist_ok=True)
SAFE_ENV = {k: v for k, v in os.environ.items() if k in {
    "PATH", "HOME", "USER", "LOGNAME", "LANG", "LC_ALL", "TMPDIR", "BUN_INSTALL"
}}
SAFE_ENV["CI"] = "true"
SAFE_ENV["TZ"] = "UTC"


def run(name, cmd, cwd, timeout=240):
    started = time.monotonic()
    target = LOGS / (name + ".txt")
    result = {"command": cmd, "status": "NOT_RUN", "exit_code": None, "log": str(target.relative_to(OUT))}
    with target.open("w", encoding="utf-8") as log:
        log.write("COMMAND: " + " ".join(cmd) + "\n")
        log.flush()
        try:
            completed = subprocess.run(cmd, cwd=cwd, env=SAFE_ENV, stdout=log,
                                       stderr=subprocess.STDOUT, timeout=timeout, check=False)
            result["exit_code"] = completed.returncode
            result["status"] = "PASS" if completed.returncode == 0 else "FAIL"
        except (OSError, subprocess.TimeoutExpired) as exc:
            log.write("\nBLOCKED: " + str(exc) + "\n")
            result["status"] = "BLOCKED"
        log.write("\nEXIT_CODE=" + str(result["exit_code"]) + "\n")
    result["seconds"] = round(time.monotonic() - started, 3)
    return result


def archive(sha, dest):
    dest.mkdir(parents=True, exist_ok=False)
    with subprocess.Popen(["git", "archive", sha], stdout=subprocess.PIPE, env=SAFE_ENV) as process:
        with tarfile.open(fileobj=process.stdout, mode="r|") as tar:
            tar.extractall(dest, filter="data")
        if process.wait() != 0:
            raise RuntimeError("git archive failed")
    # Remove all dotenv files from disposable copies, without reading their values.
    for path in dest.rglob(".env*"):
        if path.is_file() or path.is_symlink():
            path.unlink()


commands = {
    "build": ["bun", "run", "build"],
    "lint": ["bun", "run", "lint"],
    "typecheck": ["bun", "x", "--no-install", "tsc", "--noEmit"],
    "testes": ["bun", "test", "src/lib/mcp/schemas.test.ts"],
}
report = {"baseline": BASE, "head": HEAD, "platform": platform.platform(), "runs": {}}
for tool in ("node", "bun", "git"):
    report[tool] = run("versao-" + tool, [tool, "--version"], pathlib.Path.cwd(), 20)
for label, sha in (("baseline", BASE), ("wd01", HEAD)):
    dest = CHECKOUTS / label
    entry = {"sha": sha, "commands": {}}
    report["runs"][label] = entry
    try:
        archive(sha, dest)
        entry["install"] = run("install-" + label, ["bun", "install", "--frozen-lockfile"], dest, 360)
        for name, cmd in commands.items():
            if entry["install"]["status"] == "PASS":
                entry["commands"][name] = run(name + "-" + label, cmd, dest)
            else:
                p = LOGS / (name + "-" + label + ".txt")
                p.write_text("BLOCKED: dependency installation did not pass.\n", encoding="utf-8")
                entry["commands"][name] = {"status": "BLOCKED", "exit_code": None, "log": str(p.relative_to(OUT))}
    except Exception as exc:
        entry["error"] = str(exc)
    finally:
        (LOGS / "technical.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
# Explicitly leave failures to the evidence report; never claim PASS based on job exit.
