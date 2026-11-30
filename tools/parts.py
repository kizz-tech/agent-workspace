"""What the code parts of this repository are to each other, not what they do.

A part is projects/<id> from workspace.json.
"""
import re, subprocess
from pathlib import Path

# Integrated proofs and documents may name neighbours; shipped code and its build may not.
CODE = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cs", ".csproj"}
BUILD = re.compile(r"^(Dockerfile.*|docker-compose.*\.ya?ml|compose.*\.ya?ml)$")
OUTSIDE_SHIPPING = ("tools", "tests", "docs", "deploy", "work", "outputs", "node_modules", ".venv", "bin", "obj", "dist", ".next")
# The graph and the CI itself: a change to them may change any part's check.
ROOT_FILES = {
    "workspace.json", "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml", ".nvmrc", "global.json",
    "eslint.config.mjs", ".prettierrc.json", ".prettierignore",
}
ROOT_FOLDER = ".github/workflows/"


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout


def part_of(path):
    bits = Path(path).parts
    return bits[1] if len(bits) > 2 and bits[0] == "projects" else None


def by_id(cfg):
    return {part["id"]: part for part in cfg["parts"]}


def affected(cfg, direct):
    """Supplier -> consumer closure of the given parts."""
    parts = by_id(cfg)
    selected, pending = set(direct), list(direct)
    while pending:
        for consumer in parts.get(pending.pop(), {}).get("consumers", []):
            if consumer not in selected:
                selected.add(consumer)
                pending.append(consumer)
    return selected


def selected(cfg, names):
    """Parts whose checks a change of these paths needs."""
    direct = {part for part in map(part_of, names) if part}
    if any(name in ROOT_FILES or name.startswith(ROOT_FOLDER) for name in names):
        direct.update(by_id(cfg))
    return affected(cfg, direct)


def changed(root, cfg, base=None):
    if base is None:
        known = subprocess.run(["git", "rev-parse", "--verify", "-q", "origin/main"], cwd=root, capture_output=True, text=True)
        base = "origin/main" if known.returncode == 0 else "HEAD"
    names = git(root, "diff", "--name-only", "--no-renames", base).splitlines() + git(root, "ls-files", "--others", "--exclude-standard").splitlines()
    direct = {part for part in map(part_of, names) if part}
    parts = by_id(cfg)
    unknown = direct - set(parts)
    if unknown:
        raise ValueError(f"parts missing from workspace.json: {sorted(unknown)}")
    return sorted(selected(cfg, names))


def check(root, cfg, part):
    print("==", part, flush=True)
    record = by_id(cfg)[part]
    results = []
    for name in record.get("verify", ["verify"]):
        print("--", name, flush=True)
        results.append(subprocess.run(record["checks"][name]["argv"], cwd=root / record["path"]).returncode == 0)
    return all(results)


def boundaries(root, cfg):
    problems = []
    names = "|".join(map(re.escape, sorted(by_id(cfg), key=len, reverse=True)))
    neighbour = re.compile(r"\.\./(?:\.\./)*(?:projects/)?(?:" + names + r")(?:/|['\"])")
    for path in map(Path, git(root, "ls-files", "projects").splitlines()):
        full = root / path
        inner = path.parts[2:]
        if not full.is_file() or (inner and inner[0] in OUTSIDE_SHIPPING):
            continue
        if BUILD.match(path.name):
            if re.search(r"^\s*(context:\s*\.\.|COPY\s+\.\./)", full.read_text(errors="ignore"), re.M):
                problems.append(f"{path}: builds from outside its part")
        elif path.suffix in CODE and neighbour.search(full.read_text(errors="ignore")):
            problems.append(f"{path}: reads another part")
    return problems
