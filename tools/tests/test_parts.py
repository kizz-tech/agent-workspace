"""Part graph and boundaries against a synthetic registry, independent of the real parts."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import parts as tool

CFG = {"parts": [
    {"id": "api", "path": "projects/api", "consumers": ["contracts"]},
    {"id": "contracts", "path": "projects/contracts", "consumers": ["web"]},
    {"id": "ui", "path": "projects/ui", "consumers": ["web"]},
    {"id": "web", "path": "projects/web", "consumers": []},
]}


def names(*lines):
    return ["\n".join(lines) + "\n", ""]


class Parts(unittest.TestCase):
    def changed(self, *lines):
        with patch.object(tool, "git", side_effect=names(*lines)):
            return tool.changed(ROOT, CFG, "HEAD")

    def test_a_path_belongs_to_its_part(self):
        self.assertEqual(tool.part_of("projects/web/src/a.tsx"), "web")
        self.assertIsNone(tool.part_of("projects/README.md"))
        self.assertIsNone(tool.part_of("tools/parts.py"))
        self.assertIsNone(tool.part_of("knowledge/a.md"))

    def test_a_supplier_change_reaches_transitive_consumers(self):
        self.assertEqual(self.changed("projects/api/src/a.cs"), ["api", "contracts", "web"])
        self.assertEqual(self.changed("projects/ui/src/button.tsx"), ["ui", "web"])
        self.assertEqual(self.changed("projects/web/src/page.tsx"), ["web"])

    def test_check_definitions_affect_all_parts(self):
        for path in ("workspace.json", ".github/workflows/ci.yml", "pnpm-lock.yaml",
                     "eslint.config.mjs", ".prettierrc.json", ".prettierignore"):
            self.assertEqual(self.changed(path), sorted(tool.by_id(CFG)))

    def test_untracked_files_are_included(self):
        with patch.object(tool, "git", side_effect=["", "projects/ui/src/new.tsx\n"]):
            self.assertEqual(tool.changed(ROOT, CFG, "HEAD"), ["ui", "web"])

    def test_closure_handles_cycles_and_diamonds(self):
        cfg = {"parts": [{"id": "a", "consumers": ["b", "c"]}, {"id": "b", "consumers": ["d"]},
                         {"id": "c", "consumers": ["d"]}, {"id": "d", "consumers": ["a"]}]}
        self.assertEqual(tool.affected(cfg, ["a"]), {"a", "b", "c", "d"})

    def test_a_change_outside_parts_touches_no_part(self):
        self.assertEqual(self.changed("tools/parts.py", "knowledge/a.md", "cases/b/README.md"), [])

    def test_an_unregistered_part_stops_the_check(self):
        with self.assertRaises(ValueError):
            self.changed("projects/new/a.py")


class RealRegistry(unittest.TestCase):
    def test_every_registered_part_has_an_entry_and_verify(self):
        cfg = json.loads((ROOT / "workspace.json").read_text())
        for part in cfg["parts"]:
            self.assertIn("verify", part["checks"], part["id"])
            self.assertTrue((ROOT / part["path"] / "AGENTS.md").is_file(), part["id"])


class Boundaries(unittest.TestCase):
    def check(self, files):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            with patch.object(tool, "git", return_value="\n".join(files)):
                return tool.boundaries(root, CFG)

    def test_shipped_code_cannot_read_a_neighbour(self):
        self.assertTrue(self.check({"projects/web/src/a.tsx": "import '../../ui/src/button'"}))
        self.assertTrue(self.check({"projects/api/src/a.cs": "File.ReadAllText(\"../web/x\")"}))

    def test_a_build_cannot_leave_its_part(self):
        self.assertTrue(self.check({"projects/web/Dockerfile": "COPY ../ui /x"}))
        self.assertTrue(self.check({"projects/api/compose.yaml": "    context: ../other"}))

    def test_a_package_import_is_not_a_boundary_problem(self):
        self.assertFalse(self.check({"projects/web/src/a.tsx": "import { Button } from '@example/ui'"}))

    def test_integrated_proofs_and_documents_may_name_a_neighbour(self):
        self.assertFalse(self.check({"projects/web/tests/e2e.ts": "'../api/x'", "projects/web/README.md": "../ui/"}))


if __name__ == "__main__":
    unittest.main()
