"""Vorführung: derselbe Lauf grün und rot, dazu ein Workflow mit typischen Fehlern."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from foundry.cli import main  # noqa: E402

REPO = ROOT / "out/demo/shop"
TOML = """[repo]
name = "shop-backend"
version = "3.3.0"

[[component]]
name = "backend"
build = "PYTHON build.py"
artifact = "dist/app.txt"

[stages]
"test:unit" = "PYTHON test.py"
""".replace("PYTHON", f"'{sys.executable}'" if " " in sys.executable else Path(sys.executable).as_posix())


def run(expected: int, *args) -> None:
    print("\n$ foundry", *args, flush=True)
    code = main([str(arg) for arg in args])
    if code != expected:
        sys.exit(f"Erwartet war Exit-Code {expected}, erhalten {code}")


def git(*args) -> None:
    subprocess.run(["git", "-C", str(REPO), "-c", "user.name=Demo", "-c", "user.email=demo@example.org", *args],
                   check=True)


def writable(remove, path, _):
    """Git legt Objekte schreibgeschützt an, Windows löscht sie sonst nicht."""
    Path(path).chmod(0o700)
    remove(path)


if (ROOT / "out/demo").exists():
    shutil.rmtree(ROOT / "out/demo", onexc=writable)
(REPO / ".github/workflows").mkdir(parents=True)
(REPO / "foundry.toml").write_text(TOML, encoding="utf-8")
(REPO / "build.py").write_text(
    "import pathlib\np=pathlib.Path('dist'); p.mkdir(exist_ok=True); (p/'app.txt').write_text('3.3.0')\n",
    encoding="utf-8")
(REPO / "test.py").write_text("print('1 Test grün')\n", encoding="utf-8")
(REPO / ".gitignore").write_text("dist/\nout/\n", encoding="utf-8")
(REPO / ".github/workflows/ci.yml").write_text(
    "jobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n", encoding="utf-8")
git("init", "-q")
git("add", ".")
git("commit", "-q", "-m", "Demo")

run(0, "run", REPO, "--events", ROOT / "out/demo/events.jsonl")
event = json.loads((ROOT / "out/demo/events.jsonl").read_text(encoding="utf-8"))
print("Ereignis:", event["event_type"], event["payload"]["artifact_digest"][:19])
(REPO / "test.py").write_text("raise SystemExit(1)\n", encoding="utf-8")
run(1, "run", REPO)
run(1, "lint-ci", REPO)
print("\nDemo in Ordnung")
