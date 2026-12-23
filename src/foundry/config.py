"""foundry.toml lesen. Die Datei beschreibt nur, sie enthält keine Logik."""

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

STAGES = ("prepare", "build", "test:unit", "test:service", "test:contract", "scan", "package", "publish", "test:e2e")
COMPONENT_STAGES = ("prepare", "build", "package")


class ConfigError(ValueError):
    """foundry.toml ist unvollständig oder widersprüchlich."""


@dataclass(frozen=True)
class Component:
    name: str
    path: str = "."
    prepare: str | None = None
    build: str | None = None
    package: str | None = None
    artifact: str | None = None
    image: str | None = None
    sbom: str | None = None


@dataclass(frozen=True)
class Config:
    name: str
    version: str
    components: list[Component]
    stages: dict[str, str] = field(default_factory=dict)


def load(path: Path) -> Config:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"{path} fehlt. `foundry init` legt eine Vorlage an.") from None
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"{path}: {error}") from error
    if not data.get("repo", {}).get("name"):
        raise ConfigError("[repo] name fehlt")
    try:
        components = [Component(**item) for item in data.get("component", [])]
    except TypeError as error:
        raise ConfigError(f"[[component]]: {error}") from error
    names = [component.name for component in components]
    if len(set(names)) != len(names):
        raise ConfigError("Komponentennamen müssen eindeutig sein")
    for component in components:
        if component.artifact and component.image:
            raise ConfigError(f"{component.name}: entweder artifact oder image, nicht beides")
    stages = data.get("stages", {})
    unknown = set(stages) - (set(STAGES) - set(COMPONENT_STAGES))
    if unknown:
        raise ConfigError(f"[stages] kennt nicht: {', '.join(sorted(unknown))}")
    return Config(data["repo"]["name"], str(data["repo"].get("version", "0.0.0")), components, stages)


def detect(root: Path) -> str:
    """Vorlage aus dem, was im Repo liegt. Ein Vorschlag, keine Erkennung mit Garantie."""
    lines = ["[repo]", f'name = "{root.resolve().name.lower()}"', 'version = "0.1.0"', ""]
    for folder in [root, *sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("."))]:
        relative = folder.relative_to(root).as_posix()
        name = "app" if folder == root else folder.name
        block = [f'[[component]]\nname = "{name}"', f'path = "{relative}"']
        if (folder / "pom.xml").is_file():
            wrapper = "./mvnw" if (folder / "mvnw").is_file() else "mvn"
            block.append(f'build = "{wrapper} -B -q -DskipTests package"')
        elif (folder / "package-lock.json").is_file():
            block += ['prepare = "npm ci"', 'build = "npm run build"']
        elif (folder / "pyproject.toml").is_file():
            block += ['build = "python -m pip wheel --no-deps -w ../out/dist ."' if folder != root
                      else 'build = "python -m pip wheel --no-deps -w out/dist ."']
        else:
            continue
        lines += [*block, ""]
    lines += ["[stages]", '# "test:unit" = "crucible run --stage unit"', '# scan = "aegis gate out/security"', ""]
    return "\n".join(lines)
