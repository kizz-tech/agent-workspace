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
        for module in ("workspace_cli.py", "parts.py"):
            shutil.copyfile(MODULE_PATH.parent / module, self.root / "tools" / module)
        entry = self.root / "tools" / "workspace"
        entry.write_text("#!/usr/bin/env python3\nfrom pathlib import Path\nfrom workspace_cli import main\nraise SystemExit(main(Path(__file__).resolve().parent.parent))\n")
        entry.chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def write_config(self):
        (self.root / "workspace.json").write_text(json.dumps(self.config))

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
