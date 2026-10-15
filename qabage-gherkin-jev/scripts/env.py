#!/usr/bin/env python3
"""
env.py — check or create the shared environment (copied from gherkin-quality-metrics-jev).
qabage-gherkin-jev adds spaCy and its pinned English model; the other pins are identical, so
both skills can share one environment home (setup adds the extra packages).

Runs with ANY python3 (standard library only). It manages one shared
environment home, by default ~/.gherkin-quality-metrics, containing:

    <home>/.venv/                 Python venv with the pinned packages
                                  (gherkin-official = official Cucumber parser,
                                  openpyxl = Excel writer, spaCy + en_core_web_md =
                                  linguistic preprocessing of qabage-gherkin-jev)
    <home>/node/node_modules/     pinned gherkin-lint (the real linter)

Commands
    check  [--home H] [--save-config]   one-line verdict; exit 0 if ready, 1 if not
    setup  [--home H] [--save-config]   create/repair the environment, then check

--save-config writes ./.gherkin-metrics.json ({"env_home": H}) in the current
directory so later runs in this project find the environment without asking.

Design rule: if setup fails, it prints the failing command and exits. It never
edits scripts or installs anything system-wide (Node.js itself must already be
installed). The agent must report the failure to the user, not improvise.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_FILES = HERE / "env"
DEFAULT_HOME = Path.home() / ".gherkin-quality-metrics"
PROJECT_CONFIG = ".gherkin-metrics.json"


def pinned_python() -> dict:
    """{package: version} for every '==' pin and every 'name @ url' wheel (its version is read
    from the wheel file name, e.g. en_core_web_md-3.8.0-py3-none-any.whl)."""
    pins = {}
    for line in (ENV_FILES / "requirements.txt").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" in line:
            name, version = line.split("==", 1)
            pins[name.strip()] = version.strip()
        elif " @ " in line:
            name, url = (part.strip() for part in line.split(" @ ", 1))
            wheel = url.rsplit("/", 1)[-1]
            pins[name] = wheel.split("-")[1]
    return pins


def pinned_node() -> dict:
    return json.loads((ENV_FILES / "package.json").read_text())["dependencies"]


def venv_python(home: Path) -> Path:
    if os.name == "nt":
        return home / ".venv" / "Scripts" / "python.exe"
    return home / ".venv" / "bin" / "python"


def resolve_home(arg_home):
    if arg_home:
        return Path(arg_home).expanduser().resolve()
    cfg = Path.cwd() / PROJECT_CONFIG
    if cfg.exists():
        try:
            return Path(json.loads(cfg.read_text())["env_home"]).expanduser().resolve()
        except (KeyError, ValueError):
            pass
    return DEFAULT_HOME


def jev_status() -> dict:
    """Reported separately from the 'ok' verdict: the parser/linter environment and the Jev
    key are different problems with different fixes."""
    route = os.environ.get("JEV_ROUTE", "openrouter").strip().lower()
    key_var = "OPENROUTER_API_KEY" if route == "openrouter" else "TYPESAFE_API_KEY"
    configured = bool(os.environ.get(key_var))
    return {"route": route, "key_env_var": key_var, "configured": configured}


def check(home: Path) -> dict:
    problems = []
    info = {"env_home": str(home)}

    py = venv_python(home)
    info["python"] = str(py)
    if not py.exists():
        problems.append(f"no venv at {home / '.venv'}")
    else:
        code = ("import json, importlib.metadata as m; "
                "print(json.dumps({n: m.version(n) for n in %r}))" % list(pinned_python().keys()))
        proc = subprocess.run([str(py), "-c", code], capture_output=True, text=True)
        if proc.returncode != 0:
            problems.append("venv exists but pinned Python packages are missing")
        else:
            installed = json.loads(proc.stdout)
            info["python_packages"] = installed
            for name, want in pinned_python().items():
                if installed.get(name) != want:
                    problems.append(f"{name} is {installed.get(name)}, pinned {want}")

    node = shutil.which("node")
    if not node:
        problems.append("Node.js not found on PATH (install Node.js >= 18; this script will not install it)")
    else:
        info["node"] = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip()

    for name, want in pinned_node().items():
        pkg = home / "node" / "node_modules" / name / "package.json"
        if not pkg.exists():
            problems.append(f"{name} not installed under {home / 'node'}")
        else:
            have = json.loads(pkg.read_text())["version"]
            info.setdefault("node_packages", {})[name] = have
            if have != want:
                problems.append(f"{name} is {have}, pinned {want}")

    info["ok"] = not problems
    info["problems"] = problems
    info["jev"] = jev_status()
    return info


def run(cmd, **kw):
    print("+ " + " ".join(str(c) for c in cmd), flush=True)
    proc = subprocess.run([str(c) for c in cmd], **kw)
    if proc.returncode != 0:
        print(f"SETUP FAILED at: {' '.join(str(c) for c in cmd)}\n"
              "Report this to the user. Do not modify the skill's scripts or install packages by hand.",
              file=sys.stderr)
        sys.exit(1)


def setup(home: Path) -> None:
    home.mkdir(parents=True, exist_ok=True)
    py = venv_python(home)
    if not py.exists():
        run([sys.executable, "-m", "venv", home / ".venv"])
    run([py, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
         "-r", ENV_FILES / "requirements.txt"])
    if not shutil.which("npm"):
        print("SETUP FAILED: npm not found on PATH. Install Node.js (which includes npm) and re-run setup.",
              file=sys.stderr)
        sys.exit(1)
    node_dir = home / "node"
    node_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(ENV_FILES / "package.json", node_dir / "package.json")
    run([shutil.which("npm"), "install", "--silent", "--no-audit", "--no-fund", "--prefix", node_dir])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "setup"])
    ap.add_argument("--home", help=f"environment home (default: ./{PROJECT_CONFIG} if present, else {DEFAULT_HOME})")
    ap.add_argument("--save-config", action="store_true", help=f"write ./{PROJECT_CONFIG} pointing at this home")
    args = ap.parse_args()

    home = resolve_home(args.home)
    if args.command == "setup":
        setup(home)
    result = check(home)
    if args.save_config and result["ok"]:
        (Path.cwd() / PROJECT_CONFIG).write_text(json.dumps({"env_home": str(home)}, indent=2))
        result["saved_config"] = str(Path.cwd() / PROJECT_CONFIG)

    if result["ok"]:
        print(f"ENV OK — python: {result['python']}  |  run the tool with this python.")
    else:
        print("ENV NOT READY — " + "; ".join(result["problems"]))
    jev = result["jev"]
    if jev["configured"]:
        print(f"Jev: {jev['key_env_var']} is set (route={jev['route']}). Run "
              "`python3 scripts/jev_client.py selftest` once before a real analysis if you haven't already.")
    else:
        print(f"Jev: not configured ({jev['key_env_var']} is not set). This skill needs Jev; see README.md.")
    print(json.dumps(result))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
