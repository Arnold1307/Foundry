"""Stufen in fester Reihenfolge ausführen. Eine rote Stufe stoppt alles danach, der Bericht kommt immer."""

import hashlib
import json
import os
import shutil
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from foundry.config import COMPONENT_STAGES, STAGES, Component, Config

Runner = Callable[[str, Path], int]


def shell(command: str, cwd: Path) -> int:
    print(f"  $ {command}", flush=True)
    return subprocess.run(command, cwd=cwd, shell=True).returncode


def digest(path: Path) -> str:
    """Datei: SHA-256 des Inhalts. Ordner: SHA-256 über sortierte Pfade und Datei-Prüfsummen."""
    if path.is_file():
        with path.open("rb") as stream:
            return "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest()
    total = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        total.update(f"{file.relative_to(path).as_posix()}\0{digest(file)}\n".encode())
    return "sha256:" + total.hexdigest()


def image_digest(image: str) -> str | None:
    if not shutil.which("docker"):
        return None
    result = subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                            capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def artifact(component: Component, root: Path) -> dict | None:
    """Das gebaute Artefakt mit Prüfsumme. Mehrdeutige Muster sind ein Fehler, kein Ratespiel."""
    if component.image:
        value = image_digest(component.image)
        if value is None:
            raise FileNotFoundError(f"{component.name}: Image {component.image} gibt es lokal nicht")
        return {"component": component.name, "image": component.image, "digest": value}
    if component.artifact:
        base = root / component.path
        hits = sorted(base.glob(component.artifact))
        if len(hits) != 1:
            raise FileNotFoundError(f"{component.name}: {component.artifact} trifft {len(hits)} Dateien, nicht genau 1")
        return {"component": component.name, "file": hits[0].relative_to(root).as_posix(), "digest": digest(hits[0])}
    return None


def commit(root: Path) -> str | None:
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def is_dirty(root: Path) -> bool:
    result = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True)
    return bool(result.stdout.strip())


def _commands(config: Config, stage: str) -> list[tuple[str, str]]:
    if stage in COMPONENT_STAGES:
        return [(c.path, command) for c in config.components if (command := getattr(c, stage))]
    return [(".", config.stages[stage])] if stage in config.stages else []


def run(config: Config, root: Path, only: str | None = None, runner: Runner = shell) -> dict:
    stages, failed, artifacts, started = {}, None, [], time.monotonic()
    for stage in STAGES:
        commands = _commands(config, stage)
        if only and stage != only:
            continue
        if failed:
            stages[stage] = {"status": "blocked"}
            continue
        has_artifacts = stage == "package" and any(c.artifact or c.image for c in config.components)
        if not commands and not has_artifacts:
            stages[stage] = {"status": "not_configured"}
            continue
        print(f"\n== {stage}", flush=True)
        begin, status, detail = time.monotonic(), "passed", None
        for path, command in commands:
            code = runner(command, root / path)
            if code != 0:
                status, detail = "failed", f"Exit-Code {code}: {command}"
                break
        if status == "passed" and stage == "package":
            try:
                artifacts = [found for c in config.components if (found := artifact(c, root))]
            except FileNotFoundError as error:
                status, detail = "failed", str(error)
        stages[stage] = {"status": status, "duration_s": round(time.monotonic() - begin, 1)}
        if detail:
            stages[stage]["detail"] = detail
            failed = stage
    return {
        "repo": config.name, "version": config.version, "commit": commit(root), "dirty": is_dirty(root),
        "environment": "ci" if os.environ.get("CI") else "local",
        "status": "failed" if failed else "passed", "failed_stage": failed,
        "duration_s": round(time.monotonic() - started, 1), "stages": stages, "artifacts": artifacts,
    }


def write(report: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def summary(report: dict) -> str:
    names = {"passed": "grün", "failed": "ROT", "blocked": "nicht gelaufen", "not_configured": "nicht eingerichtet"}
    lines = [f"\n{'Stufe':16}{'Ergebnis':20}Dauer"]
    for name, stage in report["stages"].items():
        duration = f"{stage['duration_s']} s" if "duration_s" in stage else ""
        lines.append(f"{name:16}{names[stage['status']]:20}{duration}")
        if "detail" in stage:
            lines.append(f"{'':16}{stage['detail']}")
    lines += [f"{item['component']}: {item['digest']}" for item in report["artifacts"]]
    return "\n".join(lines)
