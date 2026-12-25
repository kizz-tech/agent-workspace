"""Advisory comparison of knowledge citations against committed Git content."""
import posixpath
import re
import subprocess
from urllib.parse import unquote

from workspace_cli import LINK, WorkspaceError, git_read, markdown_body, read_source, safe_path

RECHECK = re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Recheck:(?:\*\*)?", re.IGNORECASE)
REVISION = re.compile(r"(?<![\w/.-])(?=[0-9]*[a-f])[0-9a-f]{7,40}(?![\w/-]|\.\w)")
MEANING = ("Changed citations are prompts to review a note. Only committed blobs are compared. "
           "Uncommitted edits are outside HEAD drift coverage.")


def link_paths(line):
    """Resolve Markdown links relative to the note, ignoring fragments and titles."""
    for link in LINK.finditer(line):
        raw = next(group for group in link.groups() if group).strip()
        if not raw:
            continue
        address = raw[1:raw.index(">")] if raw.startswith("<") and ">" in raw else raw.split()[0]
        yield unquote(re.split(r"[?#]", address, 1)[0]), "knowledge"


def citations(text):
    """Inline code names repository paths, with ../ also allowed from the note."""
    revision, paths = None, set()
    for line in markdown_body(text).splitlines():
        recheck = RECHECK.match(line)
        if recheck and not revision:
            match = REVISION.search(line, recheck.end())
            if match:
                revision = match.group()
        targets = list(link_paths(line))
        for raw in re.findall(r"`([^`]+)`", LINK.sub("", line)):
            targets.append((raw, "knowledge" if raw.startswith("../") else ""))
        for raw, base in targets:
            path = re.sub(r":\d+$", "", raw)
            if not path or path.startswith("/") or "\0" in path or re.match(r"[a-zA-Z][\w+.-]*:", path):
                continue
            path = posixpath.normpath(posixpath.join(base, path))
            if path in {".", ".."} or path.startswith("../"):
                continue
            if path.lower().endswith(".md") and not (recheck and re.fullmatch(r"decisions/[^/]+\.md", path)):
                continue
            paths.add(path)
    return revision, paths


def blobs(root, revision, paths):
    """Look up literal paths in the tree, including files deleted since the baseline."""
    if not paths:
        return {}
    tree = git_read(root, ["--literal-pathspecs", "ls-tree", "-z", revision, "--", *sorted(paths)])
    result = {}
    for entry in tree.split("\0"):
        if entry:
            metadata, path = entry.split("\t", 1)
            _, kind, sha = metadata.split()
            if kind == "blob" and path in paths:
                result[path] = sha
    return result


def compare_note(root, note, report):
    text = read_source(root, note)[0].decode("utf-8")
    baseline, paths = citations(text)
    if baseline:
        try:
            git_read(root, ["cat-file", "-e", baseline + "^{commit}"])
        except WorkspaceError:
            report["unresolved"].append({"note": note, "unresolved_revisions": [baseline]})
            return
    else:
        baseline = git_read(root, ["--literal-pathspecs", "log", "-n", "1", "--format=%H",
                                   report["head"], "--", note])
        if not baseline:
            report["unresolved"].append({"note": note, "reason": "No baseline commit for this note"})
            return
    before = blobs(root, baseline, paths)
    after = blobs(root, report["head"], paths)
    if not before and not after:
        return
    report["checked_notes"] += 1
    changed = sorted(path for path in after if before.get(path) != after[path])
    deleted = sorted(before.keys() - after.keys())
    if changed or deleted:
        report["stale"].append({"note": note, "baseline": baseline, "changed": changed, "deleted": deleted})


def drift(root):
    try:
        if git_read(root, ["rev-parse", "--show-toplevel"]) != str(root):
            return {"available": False, "reason": "Workspace is not a Git repository root"}
        if git_read(root, ["rev-parse", "--is-shallow-repository"]) == "true":
            return {"available": False, "reason": "Shallow Git clone. Fetch full history to check drift."}
        try:
            head = git_read(root, ["rev-parse", "--verify", "HEAD"])
        except WorkspaceError:
            return {"available": False, "reason": "Git repository has no HEAD commit"}
        report = {"available": True, "head": head, "checked_notes": 0, "stale": [], "unresolved": [],
                  "uncommitted_changes_present": bool(git_read(root, ["status", "--porcelain"])),
                  "meaning": MEANING}
        for path in sorted(safe_path(root, "knowledge").glob("*.md")):
            if path.name == "README.md":
                continue
            note = path.relative_to(root).as_posix()
            try:
                compare_note(root, note, report)
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                report["unresolved"].append({"note": note, "reason": str(error)})
        return report
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        return {"available": False, "reason": str(error)}
