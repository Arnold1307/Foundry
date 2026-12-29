"""Eine Pipeline, lokal und in CI. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler."""

import argparse
import sys
from pathlib import Path

from foundry import build_events, config, doctor, events, lint, pipeline


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="foundry", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="foundry.toml aus dem Repo vorschlagen")
    init.add_argument("repo", nargs="?", default=".", type=Path)

    run = commands.add_parser("run", help="alle Stufen oder eine ausführen")
    run.add_argument("repo", nargs="?", default=".", type=Path)
    run.add_argument("--stage", choices=config.STAGES)
    run.add_argument("--report", type=Path, help="Standard: <repo>/out/report.json")
    run.add_argument("--events", type=Path, help="build.completed an diese Datei anhängen")

    check = commands.add_parser("doctor", help="Toolchain-Angaben vergleichen")
    check.add_argument("repos", nargs="*", default=[Path(".")], type=Path)

    workflows = commands.add_parser("lint-ci", help="GitHub-Workflows prüfen")
    workflows.add_argument("repos", nargs="*", default=[Path(".")], type=Path)
    workflows.add_argument("--fix", action="store_true", help="Tags durch SHA ersetzen (fragt github.com)")
    return parser


def _print(findings: list[lint.Finding], root: Path) -> int:
    for item in findings:
        place = f"{root.resolve().name}/{item.path.relative_to(root).as_posix()}:{item.line}"
        print(f"{item.level.upper():7} {item.rule:22} {place}: {item.message}")
    return sum(item.level == "error" for item in findings)


def _run(args) -> int:
    settings = config.load(args.repo / "foundry.toml")
    report = pipeline.run(settings, args.repo, args.stage)
    target = args.report or args.repo / "out/report.json"
    pipeline.write(report, target)
    print(pipeline.summary(report))
    if args.events and not args.stage:
        events.append(args.events, *build_events.build(settings, report))
    return 0 if report["status"] == "passed" else 1


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "init":
            target = args.repo / "foundry.toml"
            if target.exists():
                print(f"{target} gibt es schon", file=sys.stderr)
                return 2
            target.write_text(config.detect(args.repo), encoding="utf-8", newline="\n")
            print(target)
            return 0
        if args.command == "run":
            return _run(args)
        errors = 0
        for root in args.repos:
            if args.command == "lint-ci" and args.fix:
                changed, unresolved = lint.pin(root)
                print(f"{root.resolve().name}: {changed} Actions gepinnt")
                for name in unresolved:
                    print(f"  nicht auflösbar: {name}")
            errors += _print((doctor if args.command == "doctor" else lint).check(root), root)
        print(f"{errors} Fehler in {len(args.repos)} Repos")
        return 1 if errors else 0
    except (OSError, ValueError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
