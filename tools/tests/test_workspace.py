"""Behavior tests against synthetic portable projects, never host credentials."""
import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

MODULE_PATH = Path(__file__).resolve().parents[1] / "workspace_cli.py"
spec = importlib.util.spec_from_file_location("portable_workspace", MODULE_PATH)
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


def args(**kwargs):
    return argparse.Namespace(**kwargs)


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.root = self.base / "source"
        self.root.mkdir()
        self.config = {"schema": "workspace/v5", "name": "Synthetic", "parts": [], "products": [], "checks": {}, "prerequisites": ["git"]}
        self.write_config()
        for name in ("knowledge", "decisions", "cases", "projects", "outputs", "standards", "processes", "templates", "tools", "examples"):
            (self.root / name).mkdir()
            (self.root / name / "README.md").write_text(f"# {name}\n")
        (self.root / "AGENTS.md").write_text("# Start\n[Process](processes/README.md)\n")
        (self.root / "README.md").write_text("# Synthetic\n")
        (self.root / "project.md").write_text("Unbound project\n")
        (self.root / "direction.md").write_text("Unset direction\n")
        (self.root / ".gitignore").write_text(".local/\nwork/\noutputs/*\n!outputs/README.md\n")
        for kind in ("case", "knowledge", "decision"):
            (self.root / "templates" / f"{kind}.md").write_text("# {{title}}\n" + ("\nstatus: proposed\n" if kind == "decision" else ""))
        for module in ("workspace_cli.py", "workspace_agent_config.py", "workspace_drift.py", "parts.py"):
            shutil.copyfile(MODULE_PATH.parent / module, self.root / "tools" / module)
        entry = self.root / "tools" / "workspace"
        entry.write_text("#!/usr/bin/env python3\nfrom pathlib import Path\nfrom workspace_cli import main\nraise SystemExit(main(Path(__file__).resolve().parent.parent))\n")
        entry.chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def write_config(self):
        (self.root / "workspace.json").write_text(json.dumps(self.config))

    def cli(self, command, status=0, root=None):
        entry = (root or self.root) / "tools/workspace"
        result = subprocess.run([sys.executable, "-B", str(entry), command], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def git(self, *argv):
        return subprocess.run(["git", "-C", str(self.root), *argv], env=w.git_environment(),
                              capture_output=True, text=True, check=True).stdout.strip()

    def snapshot(self):
        self.git("add", "-A")
        self.git("-c", "user.name=test", "-c", "user.email=t@example.invalid", "commit", "-qm", "snapshot")
        return self.git("rev-parse", "HEAD")

    def package(self, name="test-export"):
        return w.package(self.root, args(name=name))

    def search(self, query, **overrides):
        values = dict(query=query, scope="all", limit=20, exact=False, include_sources=False, json=True)
        values.update(overrides)
        return w.search(self.root, args(**values))

    def test_document_symlinks_fail(self):
        (self.root / "tools" / "outside.py").symlink_to(MODULE_PATH)
        with self.assertRaises(w.WorkspaceError):
            w.check(self.root, args())

    def test_skills_alias_is_skipped_and_must_point_at_agents_skills(self):
        (self.root / ".agents/skills/s").mkdir(parents=True)
        (self.root / ".agents/skills/s/SKILL.md").write_text("# Skill\n")
        (self.root / ".claude").mkdir()
        (self.root / ".claude/skills").symlink_to("../.agents/skills")
        self.assertTrue(w.check(self.root, args())["ok"])
        (self.root / ".claude/skills").unlink()
        (self.root / ".claude/skills").symlink_to("../tools")
        with self.assertRaises(w.WorkspaceError):
            w.check(self.root, args())

    def test_config_rejects_missing_unknown_invalid_schema(self):
        for mutation in ({"schema": "wrong"}, {"repositories": []}, {"unexpected": 1}, {"parts": {}}, {"name": "\n"}):
            with self.subTest(mutation=mutation):
                cfg = dict(self.config, **mutation)
                (self.root / "workspace.json").write_text(json.dumps(cfg))
                with self.assertRaises(w.WorkspaceError):
                    w.load_config(self.root)

    def test_part_symlink_refused(self):
        (self.root / "projects" / "app").symlink_to(self.base, target_is_directory=True)
        self.config["products"] = [{"id": "app", "parts": ["app"]}]
        self.config["parts"] = [{"id": "app", "path": "projects/app", "checks": {}}]
        self.write_config()
        with self.assertRaises(w.WorkspaceError):
            w.load_config(self.root)

    def test_part_lives_at_its_id_and_names_known_consumers(self):
        for part in ({"id": "app", "path": "projects/other"}, {"id": "app", "path": "tools/app"}, {"id": "app", "path": "projects/app", "consumers": ["ghost"]}):
            with self.subTest(part=part):
                self.config["products"] = [{"id": "app", "parts": ["app"]}]
                self.config["parts"] = [part]
                self.write_config()
                with self.assertRaises(w.WorkspaceError):
                    w.load_config(self.root)

    def test_missing_prerequisite_not_setup(self):
        self.config["prerequisites"] = ["portable-program-that-does-not-exist-3489"]
        self.write_config()
        self.assertFalse(w.doctor(self.root, args())["ok"])

    def test_entry_runs_in_isolated_python(self):
        entry = MODULE_PATH.parent / "workspace"
        completed = subprocess.run([sys.executable, "-I", str(entry), "--help"], capture_output=True)
        self.assertEqual(completed.returncode, 0, completed.stderr.decode())

    def test_check_timeout_must_be_bounded_seconds(self):
        for timeout in (0, 7201, "60"):
            with self.subTest(timeout=timeout), self.assertRaises(w.WorkspaceError):
                w.check_commands({"unit": {"argv": ["python3"], "effect": "local", "timeout": timeout}}, "checks")
        w.check_commands({"unit": {"argv": ["python3"], "effect": "local", "timeout": 3600}}, "checks")

    def test_part_checks_are_optional(self):
        self.config["products"] = [{"id": "app", "parts": ["app"]}]
        self.config["parts"] = [{"id": "app", "path": "projects/app"}]
        self.write_config()
        self.assertEqual(w.load_config(self.root)["parts"][0]["id"], "app")
        (self.root / "projects" / "app").mkdir()
        with self.assertRaises(w.WorkspaceError):
            w.run_check(self.root, args(owner="app", check="unit"))

    def test_doctor_requires_programs_of_registered_checks(self):
        missing = "portable-program-that-does-not-exist-3489"
        self.config["prerequisites"] = ["python3"]
        self.config["checks"] = {"unit": {"argv": [missing, "run"], "effect": "local"},
                                 "tools": {"argv": ["python3", "-c", "pass"], "effect": "local"}}
        self.write_config()
        report = w.doctor(self.root, args())
        self.assertFalse(report["ok"])
        entries = {c["name"]: c for c in report["checks"]}
        self.assertFalse(entries[missing]["ok"])
        self.assertEqual(entries[missing]["required_by"], ["workspace/unit"])
        self.assertEqual(entries["python3"]["required_by"], ["workspace", "workspace/tools"])

    def test_doctor_requires_part_programs_and_refuses_symlinked_entry(self):
        missing = "portable-program-that-does-not-exist-3489"
        self.config["products"] = [{"id": "app", "parts": ["app"]}]
        self.config["parts"] = [{"id": "app", "path": "projects/app", "prerequisites": [missing],
                                 "checks": {"unit": {"argv": ["./tools/test", "--fast"], "effect": "local"}}}]
        self.write_config()
        report = w.doctor(self.root, args())
        entries = {c["name"]: c for c in report["checks"]}
        self.assertFalse(report["ok"])
        self.assertEqual(entries[missing]["required_by"], ["app"])
        self.assertEqual(entries["projects/app/tools/test"], {"name": "projects/app/tools/test", "required_by": ["app/unit"], "ok": True, "present": False})
        self.config["parts"][0]["prerequisites"] = []
        self.write_config()
        self.assertTrue(w.doctor(self.root, args())["ok"])
        project = self.root / "projects" / "app"
        (project / "tools").mkdir(parents=True)
        (project / "tools" / "test").symlink_to(MODULE_PATH)
        report = w.doctor(self.root, args())
        self.assertFalse(report["ok"])
        self.assertIn("symlink", report["checks"][-1]["error"])

    def test_doc_missing_and_outside_link_fail(self):
        (self.root / "README.md").write_text("[missing](standards/absent.md)\n[outside](../outside.md)\n")
        report = w.check(self.root, args())
        self.assertFalse(report["ok"])
        self.assertEqual(len(report["documentation"]["failures"]), 2)

    def test_check_optional_and_valid_agent_configs(self):
        self.assertEqual(self.cli("check")["agent_config"], {"checked": [], "failures": []})
        (self.root / ".codex/agents").mkdir(parents=True)
        (self.root / ".codex/agents/reviewer.toml").write_text("model = 'local'\n")
        (self.root / ".codex/config.toml").write_text(
            "[agents]\nmax_threads = 2\n[agents.reviewer]\nconfig_file = 'agents/reviewer.toml'\n"
            "[mcp_servers.local]\ncommand = 'tool'\n[mcp_servers.remote]\nurl = 'https://example.org'\n")
        (self.root / ".claude").mkdir()
        (self.root / ".claude/settings.json").write_text("{}")
        (self.root / ".agents/skills/demo").mkdir(parents=True)
        (self.root / ".agents/skills/demo/SKILL.md").write_text("# Skill\n")
        (self.root / ".claude-plugin").mkdir()
        (self.root / ".claude-plugin/marketplace.json").write_text(
            json.dumps({"plugins": [{"skills": ["./.agents/skills/demo"]}]}))
        report = self.cli("check")
        self.assertTrue(report["ok"])
        self.assertEqual(report["agent_config"]["failures"], [])
        self.assertCountEqual(report["agent_config"]["checked"],
                              [".codex/config.toml", ".claude/settings.json", ".claude-plugin/marketplace.json"])

    def test_check_rejects_invalid_agent_config_syntax_and_shapes(self):
        for name, data in ((".codex/config.toml", "[broken"), (".claude/settings.json", "{"),
                           (".claude/settings.json", "[]"), (".claude-plugin/marketplace.json", "null"),
                           (".claude-plugin/marketplace.json", '{"plugins": {}}')):
            with self.subTest(name=name, data=data):
                path = self.root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text(data)
                report = self.cli("check", 1)
                self.assertFalse(report["ok"])
                self.assertEqual(report["agent_config"]["failures"][0]["file"], name)
                path.unlink()

    def test_check_agent_missing_transport_and_invalid_config_files(self):
        codex = self.root / ".codex"
        codex.mkdir()
        (codex / "escape").symlink_to(self.root / "README.md")
        (codex / "config.toml").write_text(
            "[mcp_servers.broken]\nargs = []\n[agents.missing]\nconfig_file = 'missing.toml'\n"
            "[agents.empty]\n[agents.outside]\nconfig_file = '../README.md'\n"
            "[agents.link]\nconfig_file = 'escape'\n[agents.directory]\nconfig_file = '.'\n")
        failures = self.cli("check", 1)["agent_config"]["failures"]
        self.assertCountEqual([item["reason"].split(":")[0] for item in failures],
                              ["mcp_servers.broken", "agents.missing.config_file", "agents.empty.config_file",
                               "agents.outside.config_file", "agents.link.config_file", "agents.directory.config_file"])

    def test_check_marketplace_requires_local_skill_file_inside_workspace(self):
        (self.root / ".claude-plugin").mkdir()
        (self.base / "SKILL.md").write_text("# Outside\n")
        (self.root / "escape").symlink_to(self.base)
        (self.root / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "plugins": [{"skills": ["./missing", "./projects"]}, {"skills": ["../", "./escape"]}]}))
        failures = self.cli("check", 1)["agent_config"]["failures"]
        self.assertEqual(len(failures), 4)
        self.assertTrue(all("SKILL.md" in item["reason"] for item in failures))

    def test_drift_unavailable_outside_git_and_before_first_commit(self):
        report = self.cli("drift")
        self.assertFalse(report["available"])
        self.assertIn("git", report["reason"].lower())
        self.git("init", "-q")
        report = self.cli("drift")
        self.assertFalse(report["available"])
        self.assertIn("HEAD", report["reason"])

    def test_drift_unavailable_in_shallow_clone(self):
        self.git("init", "-q")
        self.snapshot()
        clone = self.base / "shallow"
        self.git("clone", "--depth=1", self.root.as_uri(), str(clone))
        report = self.cli("drift", root=clone)
        self.assertFalse(report["available"])
        self.assertIn("shallow", report["reason"].lower())

    def test_drift_flags_modified_and_deleted_citations_but_ignores_reverts(self):
        self.git("init", "-q")
        (self.root / "knowledge/topic.md").write_text(
            "Recheck: 20261225 and 1234567. See `tools/a.py:42` and [file](../tools/b.py#L1).\n")
        a, b = self.root / "tools/a.py", self.root / "tools/b.py"
        a.write_text("before")
        b.write_text("before")
        baseline = self.snapshot()
        a.write_text("after")
        b.unlink()
        head = self.snapshot()
        report = self.cli("drift")
        self.assertTrue(report["available"])
        self.assertEqual(report["head"], head)
        self.assertFalse(report["uncommitted_changes_present"])
        self.assertEqual(report["checked_notes"], 1)
        self.assertEqual(report["stale"], [{"note": "knowledge/topic.md", "baseline": baseline,
                                            "changed": ["tools/a.py"], "deleted": ["tools/b.py"]}])
        a.write_text("before")
        b.write_text("before")
        self.snapshot()
        self.assertEqual(self.cli("drift")["stale"], [])

    def test_drift_explicit_revision_takes_precedence_over_note_commit(self):
        self.git("init", "-q")
        source = self.root / "tools/demo.py"
        source.write_text("original")
        base = self.snapshot()
        revision = base[:10] if not base[:10].isdigit() else base
        source.write_text("new")
        (self.root / "knowledge/claim.md").write_text(f"Recheck: `{revision}` in `tools/demo.py`\n")
        self.snapshot()
        report = self.cli("drift")
        self.assertEqual(report["stale"][0]["baseline"], revision)
        self.assertEqual(report["stale"][0]["changed"], ["tools/demo.py"])
        self.assertTrue(self.cli("check")["ok"])

    def test_drift_unresolved_and_uncommitted_notes_and_working_tree(self):
        self.git("init", "-q")
        (self.root / "knowledge/bad.md").write_text("Recheck: deadbeef in `workspace.json`\n")
        (self.root / "knowledge/valid.md").write_text("See `workspace.json`\n")
        self.snapshot()
        (self.root / "knowledge/new.md").write_text("See `workspace.json`\n")
        (self.root / "workspace.json").write_text("{}")
        report = self.cli("drift")
        self.assertEqual(report["stale"], [])
        self.assertEqual(report["checked_notes"], 1)
        self.assertTrue(report["uncommitted_changes_present"])
        self.assertIn("Uncommitted", report["meaning"])
        bad, new = report["unresolved"]
        self.assertEqual(bad, {"note": "knowledge/bad.md", "unresolved_revisions": ["deadbeef"]})
        self.assertEqual(new["note"], "knowledge/new.md")
        self.assertIn("baseline", new["reason"])

    def test_drift_uses_only_exact_local_paths_and_recheck_decisions(self):
        self.git("init", "-q")
        (self.root / "knowledge/topic.md").write_text(
            "Recheck: [choice](../decisions/one.md) and `./tools/cfg.toml`.\n"
            "See `decisions/two.md`, `README.md`, `demo.py`, [outside](../../tools/demo.py), "
            "[remote](https://example.org/tools/demo.py), `tools/*.py`.\n"
            "```\nRecheck: deadbeef `tools/demo.py`\n```\n")
        (self.root / "knowledge/README.md").write_text("See `tools/demo.py`\n")
        (self.root / "knowledge/sources").mkdir()
        (self.root / "knowledge/sources/raw.md").write_text("See `tools/demo.py`\n")
        files = ("decisions/one.md", "decisions/two.md", "README.md", "tools/demo.py", "tools/cfg.toml")
        for value in ("before", "after"):
            for name in files:
                (self.root / name).write_text(value)
            self.snapshot()
        report = self.cli("drift")
        self.assertEqual(report["checked_notes"], 1)
        self.assertEqual(report["unresolved"], [])
        self.assertEqual(report["stale"][0]["changed"], ["decisions/one.md", "tools/cfg.toml"])

    def test_doc_links_must_survive_a_clean_clone(self):
        for relative in ("work/note.md", "outputs/report.md", "projects/app/AGENTS.md", ".local/journal.md"):
            (self.root / relative).parent.mkdir(parents=True, exist_ok=True)
            (self.root / relative).write_text("local\n")
        (self.root / "README.md").write_text(
            "[host](file:///etc/hosts)\n[work](work/note.md)\n[report](outputs/report.md)\n"
            "[code](projects/app/AGENTS.md)\n[journal](.local/journal.md)\n"
            "[outputs](outputs/README.md) [projects](projects/README.md) [tools](tools/)\n"
            "[defined][std] [missing][nowhere] [collapsed][] `x[0][1]`\n\n"
            "[std]: standards/README.md\n[gone]: standards/none.md\n[^1]: footnote text\n")
        (self.root / "cases" / "sources").mkdir()
        (self.root / "cases" / "sources" / "raw.md").write_text("[old](../../work/note.md)\n")
        failures = w.check(self.root, args())["documentation"]["failures"]
        self.assertEqual(sorted(f["target"] for f in failures),
                         sorted([".local/journal.md", "[collapsed]", "[nowhere]", "file:///etc/hosts",
                                 "outputs/report.md", "projects/app/AGENTS.md", "standards/none.md", "work/note.md"]))

    def test_doc_links_reach_tracked_code(self):
        if not shutil.which("git"):
            self.skipTest("git unavailable")
        (self.root / "projects" / "app").mkdir()
        (self.root / "projects" / "app" / "AGENTS.md").write_text("# App\n")
        (self.root / "projects" / "app" / "scratch.md").write_text("local\n")
        (self.root / "README.md").write_text("[code](projects/app/AGENTS.md)\n[scratch](projects/app/scratch.md)\n")
        environment = w.git_environment()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=environment)
        subprocess.run(["git", "-C", str(self.root), "add", "projects/app/AGENTS.md"], check=True, env=environment)
        failures = w.check(self.root, args())["documentation"]["failures"]
        self.assertEqual([f["target"] for f in failures], ["projects/app/scratch.md"])

    def test_search_root_documents_and_tools_scopes(self):
        (self.root / "README.md").write_text("entry phrase\n")
        (self.root / "tools" / "README.md").write_text("entry phrase in tool reference\n")
        root_hits = self.search("entry phrase", scope="root")
        self.assertEqual([m["path"] for m in root_hits["matches"]], ["README.md"])
        self.assertEqual([m["path"] for m in self.search("entry phrase", scope="tools")["matches"]], ["tools/README.md"])
        self.assertEqual(self.search("entry phrase")["total_matches"], 2)

    def test_status_reports_repository_and_requires_part_entry(self):
        if not shutil.which("git"):
            self.skipTest("git unavailable")
        self.config["products"] = [{"id": "app", "parts": ["app"]}]
        self.config["parts"] = [{"id": "app", "path": "projects/app"}]
        self.write_config()
        environment = w.git_environment()
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True, env=environment)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "start"], check=True, env=environment)
        report = w.status_report(self.root, args())
        self.assertFalse(report["ok"])
        self.assertEqual(report["repository"]["branch"], "main")
        self.assertIsNone(report["parts"][0]["entry"])
        project = self.root / "projects" / "app"
        project.mkdir()
        (project / "AGENTS.md").write_text("# App\n")
        report = w.status_report(self.root, args())
        self.assertTrue(report["ok"])
        self.assertEqual(report["parts"][0]["entry"], "AGENTS.md")

    def test_literal_search_no_execution_regex_or_hidden_sources(self):
        query = "$(touch outside);.*"
        (self.root / "knowledge" / "subject.md").write_text(query + "\nMeaningful Billing concept\n")
        (self.root / "knowledge" / "sources").mkdir()
        (self.root / "knowledge" / "sources" / "raw.md").write_text(query)
        result = self.search(query)
        self.assertTrue(result["ok"])
        self.assertEqual(result["total_matches"], 1)
        self.assertEqual(result["matches"][0]["line"], 1)
        self.assertEqual(len(result["matches"][0]["sha256"]), 64)
        self.assertFalse((self.root / "outside").exists())
        self.assertEqual(self.search(query, include_sources=True)["total_matches"], 2)
        self.assertEqual(self.search("billing")["total_matches"], 1)
        self.assertEqual(self.search("billing", exact=True)["total_matches"], 0)

    def test_search_limit_reports_partial_full_count(self):
        (self.root / "knowledge" / "many.md").write_text("finding\nfinding\nfinding\n")
        result = self.search("finding", limit=1)
        self.assertTrue(result["ok"])
        self.assertTrue(result["partial"])
        self.assertTrue(result["truncated"])
        self.assertEqual(result["total_matches"], 3)

    def test_search_decode_and_symlink_errors_visible(self):
        (self.root / "knowledge" / "broken.md").write_bytes(b"\xff")
        (self.root / "knowledge" / "linked.md").symlink_to(self.root / "README.md")
        result = self.search("subject")
        self.assertFalse(result["ok"])
        self.assertTrue(result["partial"])
        self.assertEqual(len(result["errors"]), 2)

    def test_search_missing_scope_does_not_claim_complete(self):
        shutil.rmtree(self.root / "knowledge")
        result = self.search("subject", scope="knowledge")
        self.assertFalse(result["ok"])
        self.assertEqual(result["coverage"], [])
        self.assertTrue(result["partial"])

    def test_run_local_argv_in_owner_directory_not_shell(self):
        (self.root / "tools" / "check.py").write_text("import pathlib,sys\npathlib.Path('result.txt').write_text(sys.argv[1])\n")
        self.config["checks"] = {"literal": {"argv": ["python3", "tools/check.py", "$(touch hacked); *"], "effect": "local"}}
        self.write_config()
        self.assertTrue(w.run_check(self.root, args(owner="workspace", check="literal"))["ok"])
        self.assertEqual((self.root / "result.txt").read_text(), "$(touch hacked); *")
        self.assertFalse((self.root / "hacked").exists())

    def test_run_part_and_exit_failure(self):
        project = self.root / "projects" / "app"
        project.mkdir()
        (project / "check.py").write_text("import pathlib\nassert pathlib.Path.cwd().name == 'app'\nraise SystemExit(7)\n")
        self.config["products"] = [{"id": "app", "parts": ["app"]}]
        self.config["parts"] = [{"id": "app", "path": "projects/app", "checks": {"fails": {"argv": ["python3", "check.py"], "effect": "local"}}}]
        self.write_config()
        report = w.run_check(self.root, args(owner="app", check="fails"))
        self.assertFalse(report["ok"])
        self.assertEqual(report["exit_code"], 7)

    def test_up_cli_streams_output_uses_member_folder_and_preserves_exit_code(self):
        project = self.root / "projects" / "app"
        project.mkdir()
        self.config["parts"] = [{"id": "app", "path": "projects/app"}]
        self.config["products"] = [{"id": "product", "parts": ["app"], "up": {
            "part": "app", "argv": [sys.executable.rsplit("/", 1)[-1], "-c",
                                    "import pathlib; print(pathlib.Path.cwd().name, flush=True); raise SystemExit(7)"]}}]
        self.write_config()
        result = subprocess.run([sys.executable, str(self.root / "tools/workspace"), "up", "product"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertTrue(result.stdout.startswith("app\n"), result.stdout)
        self.assertEqual(json.loads(result.stdout.removeprefix("app\n"))["exit_code"], 7)

    def test_verify_product_cli_runs_all_declared_checks_after_a_failure(self):
        project = self.root / "projects" / "app"
        project.mkdir()
        self.config["parts"] = [{"id": "app", "path": "projects/app", "verify": ["verify", "edge"], "checks": {
            "verify": {"argv": ["python3", "-c", "raise SystemExit(7)"], "effect": "local"},
            "edge": {"argv": ["python3", "-c", "from pathlib import Path; Path('edge-ran').touch()"], "effect": "local"}}}]
        self.config["products"] = [{"id": "product", "parts": ["app"]}]
        self.write_config()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=w.git_environment())  # verify reads tracked files for boundaries
        result = subprocess.run([sys.executable, str(self.root / "tools/workspace"), "verify", "--product", "product"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertTrue((project / "edge-ran").is_file())
        self.assertIn('"failed": [\n    "app"\n  ]', result.stdout)
        result = subprocess.run([sys.executable, str(self.root / "tools/workspace"), "verify", "HEAD", "--product", "product"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_run_refuses_undeclared_external_and_path_escape(self):
        with self.assertRaises(w.WorkspaceError):
            w.run_check(self.root, args(owner="workspace", check="undeclared"))
        with self.assertRaises(w.WorkspaceError):
            w.run_check(self.root, args(owner="unknown", check="undeclared"))
        for command in ({"argv": ["python3", "-c", "pass"], "effect": "external"}, {"argv": ["../outside"], "effect": "local"}):
            with self.subTest(command=command):
                self.config["checks"] = {"bad": command}
                self.write_config()
                with self.assertRaises(w.WorkspaceError):
                    w.run_check(self.root, args(owner="workspace", check="bad"))

    def test_new_records_never_accept_and_never_overwrite(self):
        for kind, output in (("case", "cases/topic/README.md"), ("knowledge", "knowledge/topic.md"), ("decision", "decisions/topic.md")):
            result = w.new_record(self.root, args(kind=kind, slug="topic", title="Useful topic"))
            self.assertEqual(result["path"], output)
            self.assertIn("Useful topic", (self.root / output).read_text())
            self.assertFalse(result["acceptance"])
            with self.assertRaises(w.WorkspaceError):
                w.new_record(self.root, args(kind=kind, slug="topic", title="Overwrite"))
        self.assertIn("status: proposed", (self.root / "decisions" / "topic.md").read_text())

    def test_missing_heading_anchor_fails_and_fenced_examples_ignored(self):
        (self.root / "standards" / "README.md").write_text("# Topic\n## A useful heading\n")
        (self.root / "README.md").write_text("[works](standards/README.md#a-useful-heading)\n```md\n[example](not-real.md)\n```\n")
        self.assertTrue(w.check(self.root, args())["ok"])
        (self.root / "README.md").write_text("[broken](standards/README.md#missing)\n")
        self.assertFalse(w.check(self.root, args())["ok"])

    def test_dense_search_keeps_bounded_snippets_and_complete_count(self):
        (self.root / "knowledge" / "dense.md").write_text("a\n" * 100000)
        report = self.search("a", scope="knowledge", limit=1)
        self.assertEqual(len(report["matches"]), 1)
        self.assertEqual(report["total_matches"], 100000)
        self.assertTrue(report["truncated"])

    def test_cli_failure_exit_code_and_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = w.main(self.root, ["run", "workspace", "undeclared"])
        self.assertEqual(result, 1)
        self.assertFalse(json.loads(buf.getvalue())["ok"])


if __name__ == "__main__":
    unittest.main()
