"""Regeln für GitHub-Workflows, mit Reparatur für ungepinnte Actions."""

import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

USES = re.compile(r"^(?P<head>\s*(?:-\s+)?uses:\s*)(?P<quote>['\"]?)(?P<action>[^@\s'\"#]+)@(?P<ref>[^\s'\"#]+)"
                  r"(?P=quote)(?P<tail>\s*(?:#.*)?)$")
SHA = re.compile(r"[0-9a-f]{40}")
HEAD_CHECKOUT = re.compile(r"github\.event\.pull_request\.head|github\.head_ref")
INJECTION = re.compile(r"\$\{\{\s*github\.(?:event\.(?:issue|pull_request|comment|review)\.(?:title|body)|head_ref)")
Resolver = Callable[[str, str], str | None]


@dataclass(frozen=True)
class Finding:
    rule: str
    path: Path
    line: int
    message: str
    level: str = "error"


@cache
def resolve(repository: str, ref: str) -> str | None:
    """SHA zu einem Tag. Bei annotierten Tags zählt der Commit (^{}), nicht das Tag-Objekt."""
    result = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{repository}", f"refs/tags/{ref}", f"refs/tags/{ref}^{{}}"],
        capture_output=True, text=True, timeout=60)
    found = dict(reversed(line.split("\t")) for line in result.stdout.splitlines() if "\t" in line)
    return found.get(f"refs/tags/{ref}^{{}}") or found.get(f"refs/tags/{ref}")


def workflows(root: Path) -> list[Path]:
    folder = root / ".github/workflows"
    actions = [p for p in (root / "action.yml", root / "action.yaml") if p.is_file()]
    return actions + sorted([*folder.glob("*.yml"), *folder.glob("*.yaml")])


def _external(match: re.Match | None) -> bool:
    return bool(match) and not match["action"].startswith(("./", "docker://")) and "<" not in match["action"]


def _run_blocks(lines: list[str]):
    """Zeilen, die eine Shell ausführt: `run: x` und eingerückte Blöcke unter `run: |`."""
    indent = None
    for number, line in enumerate(lines, 1):
        stripped = line.lstrip()
        depth = len(line) - len(stripped)
        if indent is not None and stripped and depth <= indent:
            indent = None
        if indent is not None:
            yield number, line
        elif match := re.match(r"^(\s*(?:-\s+)?)run:\s*(.*)$", line):
            if re.fullmatch(r"[|>][+-]?\d?\s*", match[2]):
                indent = len(match[1])
            else:
                yield number, line


def check(root: Path) -> list[Finding]:
    findings = []
    for path in workflows(root):
        text = path.read_text(encoding="utf-8-sig")
        lines = text.splitlines()
        for number, line in enumerate(lines, 1):
            match = USES.match(line)
            if _external(match) and not SHA.fullmatch(match["ref"]):
                findings.append(Finding("ACTION_NOT_PINNED", path, number,
                                        f"{match['action']}@{match['ref']} ist nicht per SHA gepinnt"))
        for number, line in _run_blocks(lines):
            if INJECTION.search(line):
                findings.append(Finding("SCRIPT_INJECTION", path, number,
                                        "Fremdtext landet direkt in der Shell, über env: übergeben"))
        if path.parent == root:
            continue
        if not re.search(r"^\s*permissions:", text, re.MULTILINE):
            findings.append(Finding("PERMISSIONS_MISSING", path, 1, "permissions: fehlt, das Token darf zu viel"))
        if "pull_request_target" in text and HEAD_CHECKOUT.search(text):
            findings.append(Finding("UNTRUSTED_CHECKOUT", path, 1, "pull_request_target checkt fremden Code aus"))
        if not re.search(r"^\s*concurrency:", text, re.MULTILINE):
            findings.append(Finding("CONCURRENCY_MISSING", path, 1, "alte Läufe werden nicht abgebrochen", "warning"))
        if "runs-on:" in text and "timeout-minutes:" not in text:
            findings.append(Finding("TIMEOUT_MISSING", path, 1, "timeout-minutes fehlt, Standard sind 6 Stunden",
                                    "warning"))
    return findings


def pin(root: Path, resolver: Resolver = resolve) -> tuple[int, list[str]]:
    """Ersetzt Tags durch SHA mit Versionskommentar. Zeilenenden bleiben, wie sie sind."""
    changed, unresolved = 0, []
    for path in workflows(root):
        with path.open(encoding="utf-8", newline="") as stream:
            lines = stream.read().splitlines(keepends=True)
        before = changed
        for index, raw in enumerate(lines):
            line = raw.rstrip("\r\n")
            match = USES.match(line)
            if not _external(match) or SHA.fullmatch(match["ref"]):
                continue
            sha = resolver("/".join(match["action"].split("/")[:2]), match["ref"])
            if not sha:
                unresolved.append(f"{match['action']}@{match['ref']}")
                continue
            comment = match["tail"].strip().lstrip("# ")
            note = f"{match['ref']} {comment}".strip()
            lines[index] = f"{match['head']}{match['action']}@{sha} # {note}{raw[len(line):]}"
            changed += 1
        if changed > before:
            with path.open("w", encoding="utf-8", newline="") as stream:
                stream.write("".join(lines))
    return changed, sorted(set(unresolved))
