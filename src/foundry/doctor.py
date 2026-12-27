"""Findet widersprüchliche Toolchain-Angaben, bevor es die CI tut."""

import re
from pathlib import Path

from foundry.lint import Finding, workflows

DECLARED = {"java": ".java-version", "node": ".nvmrc", "python": ".python-version"}
SKIP = {"node_modules", "target", ".git", ".venv", "dist", "build", "out"}
NODE_VERSION_FILE = re.compile(r"^\s*node-version-file:\s*(['\"]?)([^'\"\s]+)\1\s*(?:#.*)?$")


def major(version: str, tool: str) -> str:
    parts = re.findall(r"\d+", version)
    return ".".join(parts[:2] if tool == "python" else parts[:1])


def _used(lines: list[str], tool: str):
    for number, line in enumerate(lines, 1):
        match = re.match(rf"^\s*(?:-\s+)?{tool}(?:-version)?:\s*(.+?)\s*(?:#.*)?$", line)
        if match and "${{" not in match[1]:
            for value in re.findall(r"\d+(?:\.\d+)*", match[1]):
                yield number, major(value, tool)


def _node_version_files(lines: list[str]):
    for number, line in enumerate(lines, 1):
        match = NODE_VERSION_FILE.match(line)
        if match and "${{" not in match[2]:
            yield number, match[2]


def check(root: Path) -> list[Finding]:
    findings = []
    for tool, name in DECLARED.items():
        files = [p for p in sorted([root / name, *root.glob(f"*/{name}")]) if p.is_file()
                 and not SKIP.intersection(p.relative_to(root).parts)]
        declared = {path: major(path.read_text(encoding="utf-8-sig"), tool) for path in files}
        wanted = {version for version in declared.values() if version}
        if len(wanted) > 1 and tool != "node":
            findings.append(Finding("TOOLCHAIN_CONFLICT", files[1], 1,
                                    f"{tool}: mehrere Versionen im Repo ({', '.join(sorted(wanted))})"))
        for path in workflows(root):
            lines = path.read_text(encoding="utf-8-sig").splitlines()
            used = list(_used(lines, tool))
            if tool == "node":
                references = list(_node_version_files(lines))
                for number, reference in references:
                    candidate = Path(reference)
                    if candidate.is_absolute() or ".." in candidate.parts:
                        findings.append(Finding("TOOLCHAIN_NOT_DECLARED", path, number,
                                                f"node-version-file verweist unzulässig auf {reference}"))
                    elif not (root / candidate).is_file():
                        findings.append(Finding("TOOLCHAIN_NOT_DECLARED", path, number,
                                                f"node-version-file {reference} fehlt"))
                    elif not major((root / candidate).read_text(encoding="utf-8-sig"), tool):
                        findings.append(Finding("TOOLCHAIN_NOT_DECLARED", path, number,
                                                f"node-version-file {reference} enthält keine Node-Version"))
                if references:
                    continue
            if used and not wanted:
                findings.append(Finding("TOOLCHAIN_NOT_DECLARED", path, used[0][0],
                                        f"{tool} {used[0][1]} steht nur in der CI, {name} fehlt", "warning"))
            elif used and not wanted & {version for _, version in used}:
                findings.append(Finding("TOOLCHAIN_CONFLICT", path, used[0][0],
                                        f"CI nutzt {tool} {used[0][1]}, {name} sagt {', '.join(sorted(wanted))}"))
    return findings
