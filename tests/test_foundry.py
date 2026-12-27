import json
import subprocess

import pytest

from foundry import build_events, config, doctor, lint, pipeline
from foundry.cli import main

TOML = """
[repo]
name = "shop"
version = "1.2.0"
[[component]]
name = "api"
build = "bauen"
artifact = "dist/*.txt"
[stages]
"test:unit" = "testen"
"test:contract" = "vertrag"
scan = "scannen"
"""
SHA = "a" * 40


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "foundry.toml").write_text(TOML, encoding="utf-8")
    (tmp_path / "dist").mkdir()
    (tmp_path / "dist/app.txt").write_bytes(b"app")
    return tmp_path


def workflow(root, text, name="ci.yml"):
    path = root / ".github/workflows" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())
    return path


def rules(findings):
    return [finding.rule for finding in findings]


def test_green_run_reports_the_artifact_digest(repo):
    report = pipeline.run(config.load(repo / "foundry.toml"), repo, runner=lambda *_: 0)
    assert report["status"] == "passed"
    assert report["artifacts"][0]["digest"] == (
        "sha256:a172cedcae47474b615c54d510a5d84a8dea3032e958587430b413538be3f333")
    assert report["stages"]["test:service"]["status"] == "not_configured"


def test_ak6_red_contract_stage_blocks_everything_after_it(repo):
    called = []

    def runner(command, _):
        called.append(command)
        return 1 if command == "vertrag" else 0

    report = pipeline.run(config.load(repo / "foundry.toml"), repo, runner=runner)
    assert called == ["bauen", "testen", "vertrag"]
    assert report["failed_stage"] == "test:contract"
    assert report["stages"]["package"]["status"] == "blocked"
    assert report["artifacts"] == []
    assert "ROT" in pipeline.summary(report)


@pytest.mark.parametrize("files", [[], ["a.txt", "b.txt"]])
def test_missing_or_ambiguous_artifact_is_red(repo, files):
    (repo / "dist/app.txt").unlink()
    for name in files:
        (repo / "dist" / name).write_text("x", encoding="utf-8")
    report = pipeline.run(config.load(repo / "foundry.toml"), repo, runner=lambda *_: 0)
    assert report["failed_stage"] == "package"


def test_folder_digest_depends_on_names_and_content(tmp_path):
    (tmp_path / "a").write_text("1", encoding="utf-8")
    first = pipeline.digest(tmp_path)
    (tmp_path / "a").rename(tmp_path / "b")
    assert pipeline.digest(tmp_path) != first


def test_event_only_for_green_runs_with_a_commit(repo):
    settings = config.load(repo / "foundry.toml")
    report = pipeline.run(settings, repo, runner=lambda *_: 0)
    report["commit"] = SHA
    [event] = build_events.build(settings, report)
    assert event["event_type"] == "build.completed"
    assert event["payload"]["slsa_level"] == "none"
    assert build_events.build(settings, {**report, "status": "failed"}) == []


@pytest.mark.parametrize("text, message", [
    ("[repo]\n", "name fehlt"),
    ('[repo]\nname="x"\n[stages]\ntset="y"\n', "tset"),
    ('[repo]\nname="x"\n[[component]]\nname="a"\nfarbe="rot"\n', "farbe"),
    ('[repo]\nname="x"\n[[component]]\nname="a"\n[[component]]\nname="a"\n', "eindeutig"),
])
def test_typos_in_the_config_are_errors(tmp_path, text, message):
    path = tmp_path / "foundry.toml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(config.ConfigError, match=message):
        config.load(path)


GOOD = f"""permissions: {{}}
concurrency: x
jobs:
  a:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@{SHA} # v7
      - uses: ./lokal
"""


def test_clean_workflow_has_no_findings(tmp_path):
    workflow(tmp_path, GOOD)
    assert lint.check(tmp_path) == []


def test_ak4_unpinned_action_is_reported_with_line(tmp_path):
    workflow(tmp_path, GOOD.replace(f"{SHA} # v7", "v4"))
    [finding] = lint.check(tmp_path)
    assert (finding.rule, finding.line) == ("ACTION_NOT_PINNED", 8)


def test_injection_is_found_in_shell_but_not_in_env(tmp_path):
    bad = "      - run: |\n          echo ${{ github.event.issue.title }}\n"
    good = "      - env:\n          T: ${{ github.event.issue.title }}\n        run: echo \"$T\"\n"
    workflow(tmp_path, GOOD + bad + good)
    assert rules(lint.check(tmp_path)) == ["SCRIPT_INJECTION"]


def test_untrusted_checkout(tmp_path):
    workflow(tmp_path, "on: pull_request_target\n" + GOOD + "        with:\n          ref: ${{ github.head_ref }}\n")
    assert rules(lint.check(tmp_path)) == ["UNTRUSTED_CHECKOUT"]


def test_pin_keeps_line_endings_and_comments_and_reports_the_rest(tmp_path):
    path = workflow(tmp_path, "  - uses: a/b/sub@v1 # wichtig\r\n  - uses: 'c/d@main'\r\n  - uses: ./x\r\n")
    changed, unresolved = lint.pin(tmp_path, lambda name, ref: SHA if name == "a/b" else None)
    assert (changed, unresolved) == (1, ["c/d@main"])
    assert path.read_bytes() == (f"  - uses: a/b/sub@{SHA} # v1 wichtig\r\n"
                                 "  - uses: 'c/d@main'\r\n  - uses: ./x\r\n").encode()


def test_ak3_ci_contradicts_the_declared_java_version(tmp_path):
    (tmp_path / ".java-version").write_text("25\n", encoding="utf-8")
    path = workflow(tmp_path, "x: 1\njava-version: '21'\n")
    [finding] = doctor.check(tmp_path)
    assert (finding.rule, finding.path, finding.line) == ("TOOLCHAIN_CONFLICT", path, 2)
    workflow(tmp_path, "java-version: ['21', '25']\n")
    assert doctor.check(tmp_path) == []


def test_doctor_accepts_project_scoped_node_version_files(tmp_path):
    (tmp_path / ".nvmrc").write_text("26\n", encoding="utf-8")
    website = tmp_path / "website"
    website.mkdir()
    (website / ".nvmrc").write_text("22\n", encoding="utf-8")
    workflow(tmp_path, "node-version-file: website/.nvmrc\n")
    assert doctor.check(tmp_path) == []


def test_doctor_reports_a_missing_node_version_file(tmp_path):
    path = workflow(tmp_path, "node-version-file: website/.nvmrc\n")
    [finding] = doctor.check(tmp_path)
    assert (finding.rule, finding.path, finding.line) == ("TOOLCHAIN_NOT_DECLARED", path, 1)


def test_cli_init_and_run_end_to_end(tmp_path):
    (tmp_path / "package-lock.json").write_text("{}", encoding="utf-8")
    assert main(["init", str(tmp_path)]) == 0
    assert config.load(tmp_path / "foundry.toml").components[0].prepare == "npm ci"
    assert main(["init", str(tmp_path)]) == 2

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "foundry.toml").write_text(
        '[repo]\nname="x"\n[stages]\nscan = "exit 3"\n', encoding="utf-8")
    assert main(["run", str(tmp_path)]) == 1
    report = json.loads((tmp_path / "out/report.json").read_text(encoding="utf-8"))
    assert report["stages"]["scan"]["detail"].startswith("Exit-Code 3")
