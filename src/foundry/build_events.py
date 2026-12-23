"""build.completed je Artefakt. Lokale Läufe weisen ehrlich `slsa_level: none` aus."""

from foundry import events
from foundry.config import Config


def build(config: Config, report: dict) -> list[dict]:
    if report["status"] != "passed" or not report["commit"]:
        return []
    sboms = {component.name: component.sbom for component in config.components}
    items = []
    for item in report["artifacts"]:
        payload = {
            "artifact_digest": item["digest"], "repo": report["repo"], "component": item["component"],
            "commit": report["commit"], "version": report["version"], "slsa_level": "none",
            "stages": {name: stage["status"] for name, stage in report["stages"].items()},
            "duration_s": report["duration_s"],
        }
        if item.get("image"):
            payload["image"] = item["image"]
        if sboms.get(item["component"]):
            payload["sbom_uri"] = sboms[item["component"]]
        items.append(events.build("build.completed", payload, key=f"{item['digest']}|{report['commit']}"))
    return items
