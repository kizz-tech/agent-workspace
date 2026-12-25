"""Small local mechanics. Classification and acceptance remain human/agent decisions."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys

SCHEMA = "workspace/v5"
ROOT_FILES = {"AGENTS.md", "CLAUDE.md", "README.md", "direction.md", "project.md", "workspace.json", ".gitignore", ".gitattributes", ".claude/settings.json", ".codex/config.toml"}
# Claude Code discovers skills in .claude/skills, Codex in .agents/skills: one tree, one alias.
DIRECTORY_ALIASES = {".claude/skills": ".agents/skills"}
DOCUMENT_DIRS = {"standards", "processes", "templates", "tools", "knowledge", "decisions", "cases", ".agents/skills", ".claude/skills", ".codex/rules"}
SKIP_DIRS = {".git", ".local", "work", "outputs", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv", "dist", "build", ".ssh", ".aws", ".config", ".cache", "credentials", "secrets"}
# "root" covers top-level documents only; directories are walked recursively.
SCOPES = ("knowledge", "decisions", "cases", "processes", "standards", "tools", "root")
MAX_FILE_BYTES = 32 * 1024 * 1024
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,79}\Z")
CHECK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z")
PROGRAM = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}\Z")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^\n]+?)\)|!\[[^\]]*\]\(([^\n]+?)\)|^ {0,3}\[(?!\^)[^\]]+\]:[ \t]*(\S+)", re.MULTILINE)
REFERENCE_USE = re.compile(r"(?<!\])\[([^\]]+)\]\[([^\]]*)\]")
REFERENCE_DEF = re.compile(r"^ {0,3}\[(?!\^)([^\]]+)\]:", re.MULTILINE)


class WorkspaceError(ValueError):
    pass


def mechanics(name):
    """Load adjacent mechanics even when this module is imported by a host tool."""
    import importlib
    location = str(Path(__file__).resolve().parent)
    if location not in sys.path:
        sys.path.insert(0, location)
    return importlib.import_module(name)


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def relative_path(value, label="path"):
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise WorkspaceError(f"{label}: expected a nonempty relative POSIX path")
    p = PurePosixPath(value)
    if p.is_absolute() or any(part in (".", "..") for part in value.split("/")) or "//" in value or value.endswith("/"):
        raise WorkspaceError(f"{label}: noncanonical or escaping path: {value}")
    return p


def is_alias(root, name):
    """A declared alias is a relative symlink to its target directory; its files are checked there."""
    target = DIRECTORY_ALIASES.get(name)
    link = root / name
    if target is None or not link.is_symlink():
        return False
    expected = os.path.relpath(root / target, link.parent)
    if os.readlink(link) != expected:
        raise WorkspaceError(f"{name}: alias must be a relative symlink to {target}")
    return True


def safe_path(root, value, label="path", must_exist=False):
    p = relative_path(value, label)
    root = root.resolve()
    current = root
    for part in p.parts:
        current = current / part
        if current.is_symlink():
            raise WorkspaceError(f"{label}: symlink is not allowed: {value}")
    if not current.resolve().is_relative_to(root):
        raise WorkspaceError(f"{label}: outside workspace: {value}")
    if must_exist and not current.exists():
        raise WorkspaceError(f"{label}: missing: {value}")
    return current


def require_object(value, label):
    if not isinstance(value, dict):
        raise WorkspaceError(f"{label}: expected object")
    return value


def strict_keys(obj, allowed, label, required=()):
    require_object(obj, label)
    unexpected = set(obj) - set(allowed)
    missing = set(required) - set(obj)
    if unexpected or missing:
        raise WorkspaceError(f"{label}: unexpected {sorted(unexpected)}, missing {sorted(missing)}")


def check_prerequisites(items, label):
    if not isinstance(items, list):
        raise WorkspaceError(f"{label}: expected list")
    # A prerequisite is a program name, not a setup command or a host path.
    for item in items:
        if not isinstance(item, str) or not PROGRAM.fullmatch(item):
            raise WorkspaceError(f"{label}: prerequisite must be a program name")
    if len(set(items)) != len(items):
        raise WorkspaceError(f"{label}: duplicate program")


def check_commands(checks, label):
    require_object(checks, label)
    for name, command in checks.items():
        if not CHECK_ID.fullmatch(name):
            raise WorkspaceError(f"{label}: invalid check name")
        strict_keys(command, {"argv", "effect", "timeout"}, f"{label}.{name}", {"argv", "effect"})
        if "timeout" in command and (type(command["timeout"]) is not int or not 1 <= command["timeout"] <= 7200):
            raise WorkspaceError(f"{label}.{name}.timeout: expected 1..7200 seconds")
        argv = command["argv"]
        if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) and arg and "\x00" not in arg for arg in argv):
            raise WorkspaceError(f"{label}.{name}: argv must be a nonempty string list")
        if command["effect"] != "local":
            raise WorkspaceError(f"{label}.{name}: only explicitly classified local checks can run")
        if "\\" in argv[0] or Path(argv[0]).is_absolute() or ".." in PurePosixPath(argv[0]).parts:
            raise WorkspaceError(f"{label}.{name}: executable must be a program name or owner-relative path")


def read_source(root, relative):
    """Read a regular source through no-follow descriptor-relative traversal."""
    parts = relative_path(relative, "source path").parts
    if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise WorkspaceError("safe portable source reads require POSIX descriptor-relative no-follow support")
    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    descriptor = os.open(root, flags | os.O_DIRECTORY)
    try:
        for part in parts[:-1]:
            next_fd = os.open(part, flags | os.O_DIRECTORY, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_fd
        file_fd = os.open(parts[-1], flags | getattr(os, "O_NONBLOCK", 0), dir_fd=descriptor)
    finally:
        os.close(descriptor)
    with os.fdopen(file_fd, "rb") as stream:
        metadata = os.fstat(stream.fileno())
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > MAX_FILE_BYTES:
            raise WorkspaceError(f"source must be a bounded regular file: {relative}")
        data = stream.read(MAX_FILE_BYTES + 1)
        if len(data) > MAX_FILE_BYTES:
            raise WorkspaceError(f"source exceeds size limit: {relative}")
        return data, 0o755 if metadata.st_mode & 0o111 else 0o644


def git_environment():
    # Explicit local Git mechanics must not inherit another worktree, injected
    # command config, host templates, hooks or remotes.
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}


def load_config(root):
    safe_path(root, "workspace.json", must_exist=True)
    try:
        cfg = json.loads(read_source(root, "workspace.json")[0])
    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        raise WorkspaceError(f"workspace.json: {e}") from e
    strict_keys(cfg, {"schema", "name", "parts", "products", "checks", "prerequisites", "environments"}, "workspace.json", {"schema", "name", "parts", "products", "checks", "prerequisites"})
    if cfg["schema"] != SCHEMA:
        raise WorkspaceError("workspace.json: unsupported schema")
    if not isinstance(cfg["name"], str) or not cfg["name"].strip() or len(cfg["name"]) > 120 or any(ord(c) < 32 for c in cfg["name"]):
        raise WorkspaceError("workspace.json: invalid name")
    check_commands(cfg["checks"], "checks")
    check_prerequisites(cfg["prerequisites"], "prerequisites")
    if not isinstance(cfg["parts"], list):
        raise WorkspaceError("parts must be a list")
    ids, paths = set(), []
    for part in cfg["parts"]:
        strict_keys(part, {"id", "path", "checks", "verify", "consumers", "prerequisites"}, "part", {"id", "path"})
        if not isinstance(part["id"], str) or not CHECK_ID.fullmatch(part["id"]) or part["id"] in ids or part["id"] in {"workspace", "root"}:
            raise WorkspaceError("part: invalid, duplicate or reserved id")
        ids.add(part["id"])
        path = safe_path(root, part["path"], "part.path")
        if part["path"] != "projects/" + part["id"]:
            raise WorkspaceError("part.path must be projects/<id>")
        paths.append(path)
        check_commands(part.get("checks", {}), f"part.{part['id']}.checks")
        if "verify" in part:
            checks = part["verify"]
            if (not isinstance(checks, list) or not checks or not all(isinstance(name, str) for name in checks)
                    or len(set(checks)) != len(checks) or "verify" not in checks or not set(checks) <= set(part.get("checks", {}))):
                raise WorkspaceError(f"part.{part['id']}.verify: expected unique declared checks including verify")
        check_prerequisites(part.get("prerequisites", []), f"part.{part['id']}.prerequisites")
    for part in cfg["parts"]:
        consumers = part.get("consumers", [])
        if not isinstance(consumers, list) or not all(isinstance(name, str) for name in consumers) or len(set(consumers)) != len(consumers):
            raise WorkspaceError(f"part.{part['id']}.consumers: expected unique part ids")
        unknown = set(part.get("consumers", [])) - ids
        if unknown:
            raise WorkspaceError(f"part.{part['id']}.consumers: unknown {sorted(unknown)}")
    check_products(cfg["products"], ids)
    check_environments(cfg.get("environments", {}))
    return cfg


def check_products(products, part_ids):
    if not isinstance(products, list):
        raise WorkspaceError("products: expected list")
    ids, members = set(), set()
    for product in products:
        strict_keys(product, {"id", "parts", "up"}, "product", {"id", "parts"})
        ident = product["id"]
        if not isinstance(ident, str) or not CHECK_ID.fullmatch(ident) or ident in ids:
            raise WorkspaceError("product: invalid or duplicate id")
        ids.add(ident)
        parts = product["parts"]
        if (not isinstance(parts, list) or not parts or not all(isinstance(part, str) for part in parts)
                or len(set(parts)) != len(parts) or not set(parts) <= part_ids or members & set(parts)):
            raise WorkspaceError(f"product.{ident}.parts: expected unique known parts belonging to one product")
        members.update(parts)
        if "up" in product:
            up = product["up"]
            strict_keys(up, {"part", "argv"}, f"product.{ident}.up", {"part", "argv"})
            if not isinstance(up["part"], str) or up["part"] not in parts:
                raise WorkspaceError(f"product.{ident}.up.part: expected a member of the product")
            check_commands({"up": {"argv": up["argv"], "effect": "local"}}, f"product.{ident}")
    if members != part_ids:
        raise WorkspaceError(f"products: every part must belong to exactly one product; missing {sorted(part_ids - members)}")


def product_by_id(cfg, ident):
    for product in cfg["products"]:
        if product["id"] == ident:
            return product
    raise WorkspaceError(f"unregistered product: {ident}")


ENVIRONMENT_ID = re.compile(r"[a-z][a-z0-9-]{0,31}\Z")
PLATFORM_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}\Z")
REPOSITORY = re.compile(r"[a-z0-9.-]+(?::[0-9]+)?(?:/[A-Za-z0-9_.-]+)+\Z")
OPTION_TYPES = {"uuid", "sha", "int", "flag"}


def check_https(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?(?:/[A-Za-z0-9._~/-]*)?", value):
        raise WorkspaceError(f"{label}: expected an https URL without query or credentials")


def check_argv(argv, label):
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and a and "\x00" not in a and "\n" not in a for a in argv):
        raise WorkspaceError(f"{label}: argv must be a nonempty string list")


def check_environments(environments):
    """Declared deployment environments; personal access stays in .local/<id>/."""
    require_object(environments, "environments")
    for ident, env in environments.items():
        label = f"environments.{ident}"
        if not ENVIRONMENT_ID.fullmatch(ident):
            raise WorkspaceError(f"{label}: invalid id")
        strict_keys(env, {"platform", "origin", "project", "environment", "token_env", "credential", "resources", "commands", "logs_summary"},
                    label, {"platform", "origin", "project", "environment", "resources"})
        if env["platform"] != "coolify":
            raise WorkspaceError(f"{label}: unsupported platform")
        check_https(env["origin"], f"{label}.origin")
        if urlsplit_path(env["origin"]) not in {"", "/"}:
            raise WorkspaceError(f"{label}.origin: expected an origin without path")
        for key in ("project", "environment"):
            if not isinstance(env[key], str) or not PLATFORM_NAME.fullmatch(env[key]):
                raise WorkspaceError(f"{label}.{key}: invalid name")
        if "token_env" in env and (not isinstance(env["token_env"], str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,63}", env["token_env"])):
            raise WorkspaceError(f"{label}.token_env: invalid variable name")
        resources = require_object(env["resources"], f"{label}.resources")
        if not resources:
            raise WorkspaceError(f"{label}.resources: at least one resource is required")
        for role, resource in resources.items():
            rlabel = f"{label}.resources.{role}"
            if not ENVIRONMENT_ID.fullmatch(role):
                raise WorkspaceError(f"{rlabel}: invalid role")
            strict_keys(resource, {"names", "branch", "repositories", "remote", "health", "read"}, rlabel, {"names", "branch", "repositories"})
            if "read" in resource:
                read = require_object(resource["read"], f"{rlabel}.read")
                strict_keys(read, {"base", "auth"}, f"{rlabel}.read", {"base", "auth"})
                check_https(read["base"], f"{rlabel}.read.base")
                if not (isinstance(read["auth"], list) and len(read["auth"]) == 2 and all(isinstance(n, str) and re.fullmatch(r"[A-Z][A-Z0-9_]*", n) for n in read["auth"])):
                    raise WorkspaceError(f"{rlabel}.read.auth: expected the names of two variables")
            if not isinstance(resource["names"], list) or not resource["names"] or not all(isinstance(n, str) and PLATFORM_NAME.fullmatch(n) for n in resource["names"]):
                raise WorkspaceError(f"{rlabel}.names: expected platform names")
            if not isinstance(resource["branch"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,99}", resource["branch"]):
                raise WorkspaceError(f"{rlabel}.branch: invalid branch")
            if not isinstance(resource["repositories"], list) or not resource["repositories"] or not all(isinstance(r, str) and REPOSITORY.fullmatch(r) for r in resource["repositories"]):
                raise WorkspaceError(f"{rlabel}.repositories: expected normalized host/path names")
            if "remote" in resource and (not isinstance(resource["remote"], str) or not re.fullmatch(r"(?:ssh|https)://[A-Za-z0-9@.:/_-]+", resource["remote"])):
                raise WorkspaceError(f"{rlabel}.remote: expected an ssh or https Git URL")
            if "health" in resource:
                check_https(resource["health"], f"{rlabel}.health")
        commands = require_object(env.get("commands", {}), f"{label}.commands")
        for name, command in commands.items():
            clabel = f"{label}.commands.{name}"
            if not ENVIRONMENT_ID.fullmatch(name):
                raise WorkspaceError(f"{clabel}: invalid name")
            strict_keys(command, {"resources", "argv", "options", "timeout", "summary", "container"}, clabel, {"resources", "argv", "timeout"})
            if "container" in command and not (type(command["container"]) is str and re.fullmatch(r"[a-z][a-z0-9-]*", command["container"])):
                raise WorkspaceError(f"{clabel}.container: expected a service name")
            if not isinstance(command["resources"], list) or not command["resources"] or not set(command["resources"]) <= set(resources):
                raise WorkspaceError(f"{clabel}.resources: expected declared roles")
            check_argv(command["argv"], f"{clabel}.argv")
            if type(command["timeout"]) is not int or not 1 <= command["timeout"] <= 3600:
                raise WorkspaceError(f"{clabel}.timeout: expected 1..3600 seconds")
            options = require_object(command.get("options", {}), f"{clabel}.options")
            for option, spec in options.items():
                olabel = f"{clabel}.options.{option}"
                if not ENVIRONMENT_ID.fullmatch(option):
                    raise WorkspaceError(f"{olabel}: invalid option name")
                strict_keys(spec, {"type", "default", "min", "max", "requires"}, olabel, {"type"})
                if spec["type"] not in OPTION_TYPES:
                    raise WorkspaceError(f"{olabel}: unsupported type")
                if spec["type"] != "int" and ({"min", "max"} & set(spec)):
                    raise WorkspaceError(f"{olabel}: bounds apply only to int")
                for bound in ("min", "max", "default"):
                    if bound in spec and spec["type"] == "int" and type(spec[bound]) is not int:
                        raise WorkspaceError(f"{olabel}.{bound}: expected int")
                if "default" in spec and spec["type"] != "int":
                    raise WorkspaceError(f"{olabel}.default: only int options take a default")
                if not isinstance(spec.get("requires", []), list) or not set(spec.get("requires", [])) <= set(options):
                    raise WorkspaceError(f"{olabel}.requires: expected declared options")
            if "summary" in command:
                check_argv(command["summary"], f"{clabel}.summary")
        if "logs_summary" in env:
            check_argv(env["logs_summary"], f"{label}.logs_summary")


def urlsplit_path(url):
    return re.sub(r"^https://[^/]+", "", url)


def owner(root, cfg, name):
    if name in {"workspace", "root"}:
        return root, cfg
    for part in cfg["parts"]:
        if part["id"] == name:
            return safe_path(root, part["path"]), part
    raise WorkspaceError(f"unregistered part: {name}")


def forbidden_filename(path):
    name = path.name.lower()
    return (name == ".env" or name.endswith(".env") or (name.startswith(".env.") and name not in {".env.example", ".env.template"})
            or name in {"credentials.json", "credentials.toml", "credentials.yaml", "credentials.yml", "secrets.json", "secrets.toml", "secrets.yaml", "secrets.yml", "id_rsa", "id_ed25519", "known_hosts", "kubeconfig", ".netrc", ".npmrc", ".pypirc"}
            or name.endswith((".pem", ".key", ".p12", ".pfx", ".keystore")))


def tracked_files(root):
    proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True, env=git_environment())
    return set(proc.stdout.split("\0")) - {""} if proc.returncode == 0 else set()


def selected_files(root):
    """The documents of the workspace itself; part code answers to its own checks."""
    result = []
    for name in sorted(ROOT_FILES):
        path = safe_path(root, name)
        if path.is_file():
            result.append(path)
    for name in sorted(DOCUMENT_DIRS | {"projects", "outputs"}):
        if is_alias(root, name):
            continue
        directory = safe_path(root, name)
        if not directory.is_dir():
            continue
        if name in {"projects", "outputs"}:
            path = safe_path(root, f"{name}/README.md")
            if path.exists():
                result.append(path)
            continue
        for current, dirs, files in os.walk(directory, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for d in dirs:
                if (Path(current) / d).is_symlink():
                    raise WorkspaceError(f"source symlink: {(Path(current) / d).relative_to(root)}")
            for filename in sorted(files):
                path = Path(current) / filename
                if forbidden_filename(path) or filename.endswith((".pyc", ".pyo")) or filename == ".DS_Store":
                    continue
                safe_path(root, path.relative_to(root).as_posix(), must_exist=True)
                if not path.is_file():
                    raise WorkspaceError(f"source must be regular: {path.relative_to(root)}")
                result.append(path)
    return sorted(set(result), key=lambda p: p.relative_to(root).as_posix())


def markdown_body(text):
    """Ignore fenced examples when inspecting live Markdown links/headings."""
    output, fence = [], None
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            output.append("")
        else:
            output.append(line if fence is None else "")
    return "\n".join(output)


def markdown_anchors(text):
    body = markdown_body(text)
    anchors, counts = set(), {}
    for line in body.splitlines():
        match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        heading = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", match.group(1))
        heading = re.sub(r"<[^>]+>", "", heading)
        heading = heading.lower()
        slug = "".join(c for c in heading if c.isalnum() or c in " _-").replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        anchors.add(slug if not count else f"{slug}-{count}")
    anchors.update(re.findall(r"(?i)<(?:a|[^>]+)\s[^>]*(?:id|name)=[\"']([^\"']+)", body))
    return anchors


# Knowledge and decisions must stay true on another computer, so they carry what they
# need instead of naming a place on this one. Cases keep such paths as historical record.
SELF_CONTAINED_DIRS = {"knowledge", "decisions"}
MACHINE_PATH = re.compile(r"/Users/[\w.-]+|(?<![\w./-])~/\S|Desktop/Projects/")
UNSHARED_PATH = re.compile(r"(?<![\w./-])(?:\.local/[\w.-]|outputs/[\w.-]|work/(?:worktrees|motion|dev|check-evidence|[\w.-]*\d{4}))")


def machine_path_failures(root, selected):
    failures = []
    for path in selected:
        relative = path.relative_to(root)
        top = relative.parts[0]
        if path.suffix != ".md" or top in {"cases", "templates"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found = MACHINE_PATH.search(text)
        if top in SELF_CONTAINED_DIRS and found is None:
            found = UNSHARED_PATH.search(text)
        if top not in SELF_CONTAINED_DIRS and (found is None or found.group().startswith("~/") or found.group() == "Desktop/Projects/"):
            continue
        if found:
            failures.append({"file": relative.as_posix(), "target": found.group(), "reason": "place outside the shared workspace; keep the material in the workspace and link it"})
    return failures


def doc_links(root):
    from urllib.parse import unquote
    checked, anchor_count, failures = 0, 0, []
    selected = selected_files(root)
    # A live link must survive a clean clone: work/, outputs/ and .local/ are absent there, tracked code is not.
    shared = {p.relative_to(root).as_posix() for p in selected} | tracked_files(root)
    shared_dirs = {parent.as_posix() for name in shared for parent in PurePosixPath(name).parents}
    documents = [p for p in selected if p.suffix == ".md" and p.relative_to(root).parts[0] != "templates" and "sources" not in p.relative_to(root).parts]
    for path in documents:
        body = markdown_body(read_source(root, path.relative_to(root).as_posix())[0].decode("utf-8"))
        defined = {label.casefold() for label in REFERENCE_DEF.findall(body)}
        for text, label in REFERENCE_USE.findall(re.sub(r"`[^`\n]*`", "", body)):
            checked += 1
            if (label or text).casefold() not in defined:
                failures.append({"file": path.relative_to(root).as_posix(), "target": f"[{label or text}]", "reason": "undefined reference link"})
        for match in LINK.finditer(body):
            raw = (match.group(1) or match.group(2) or match.group(3)).strip()
            target = raw[1:raw.find(">") ] if raw.startswith("<") and ">" in raw else raw.split()[0]
            if target.lower().startswith("file:"):
                checked += 1
                failures.append({"file": path.relative_to(root).as_posix(), "target": target, "reason": "file: links point to one host"})
                continue
            if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                continue
            checked += 1
            if "{{" in target or "}}" in target:
                failures.append({"file": path.relative_to(root).as_posix(), "target": target, "reason": "unresolved placeholder outside templates"})
                continue
            address, _, fragment = target.partition("#")
            address = unquote(address.split("?", 1)[0])
            linked = path if not address else Path(os.path.normpath(str(path.parent / address)))
            if Path(address).is_absolute() or not linked.is_relative_to(root):
                failures.append({"file": path.relative_to(root).as_posix(), "target": target, "reason": "link outside workspace"})
                continue
            try:
                relative = linked.relative_to(root).as_posix()
                safe_path(root, relative, "documentation link", must_exist=True)
                if relative != "." and relative not in shared and relative not in shared_dirs:
                    raise WorkspaceError("link target is not in the repository; name a work/ or outputs/ path in code")
                if fragment and linked.suffix == ".md":
                    anchor_count += 1
                    if unquote(fragment) not in markdown_anchors(read_source(root, linked.relative_to(root).as_posix())[0].decode("utf-8")):
                        raise WorkspaceError(f"missing Markdown anchor: {fragment}")
            except (WorkspaceError, OSError, UnicodeError) as e:
                failures.append({"file": path.relative_to(root).as_posix(), "target": target, "reason": str(e)})
    failures += machine_path_failures(root, selected)
    return {"documents": len(documents), "local_links": checked, "markdown_anchors": anchor_count, "failures": failures, "anchors_checked": "Markdown ATX headings and explicit HTML anchors; no remote or rendered HTML validation"}


def check(root, args):
    cfg = load_config(root)
    links = doc_links(root)
    agent_config = mechanics("workspace_agent_config").check(root)
    return {"ok": not (links["failures"] or agent_config["failures"]), "schema": cfg["schema"],
            "parts": len(cfg["parts"]), "documentation": links, "agent_config": agent_config}


def drift(root, args):
    return mechanics("workspace_drift").drift(root)


def git_read(path, argv):
    proc = subprocess.run(["git", "--no-replace-objects", "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-C", str(path), *argv], capture_output=True, text=True, env=git_environment(), timeout=30)
    if proc.returncode:
        raise WorkspaceError(f"git {' '.join(argv)}: {proc.stderr.strip()}")
    return proc.stdout.strip()


def status_report(root, args):
    cfg = load_config(root)
    parts = []
    for part in cfg["parts"]:
        path = safe_path(root, part["path"])
        entry = next((name for name in ("AGENTS.md", "README.md") if (path / name).is_file()), None)
        record = {"id": part["id"], "path": part["path"], "entry": entry, "ok": entry is not None}
        if entry is None:
            record["error"] = "part has no AGENTS.md or README.md entry"
        parts.append(record)
    repository = {key: git_read(root, argv) for key, argv in (("head", ["rev-parse", "HEAD"]), ("branch", ["branch", "--show-current"]))}
    repository["changes"] = git_read(root, ["status", "--short"]).splitlines()
    return {"ok": all(p["ok"] for p in parts), "name": cfg["name"], "repository": repository, "parts": parts, "mutated": False}


def doctor(root, args):
    """Confirm programs and entry files that the workspace and its parts declare; never set them up."""
    cfg = load_config(root)
    owners = [("workspace", "", cfg)] + [(p["id"], p["path"] + "/", p) for p in cfg["parts"]]
    programs, files = {}, {}
    for name, prefix, record in owners:
        for program in record.get("prerequisites", []):
            programs.setdefault(program, []).append(name)
        for check_name, command in sorted(record.get("checks", {}).items()):
            executable = command["argv"][0]
            if "/" in executable:
                files.setdefault(prefix + executable.removeprefix("./"), []).append(f"{name}/{check_name}")
            else:
                programs.setdefault(executable, []).append(f"{name}/{check_name}")
    checks = [{"name": "python", "ok": sys.version_info >= (3, 11), "version": sys.version.split()[0]}]
    for program, required_by in sorted(programs.items()):
        available = shutil.which(program) is not None
        checks.append({"name": program, "ok": available, "available": available, "required_by": required_by})
    # Files made by setup, such as a virtual environment, are reported, not demanded.
    for relative, required_by in sorted(files.items()):
        record = {"name": relative, "required_by": required_by, "ok": True}
        try:
            # A virtual environment under work/ links its interpreter outside the repository by design.
            path = root / relative if "/work/" in relative else safe_path(root, relative, "check executable")
            record["present"] = path.is_file() and os.access(path, os.X_OK)
        except WorkspaceError as e:
            record.update(ok=False, error=str(e))
        checks.append(record)
    return {"ok": all(v["ok"] for v in checks), "checks": checks, "runtime_ready": "not assessed", "effects": "none"}


def search(root, args):
    load_config(root)
    if not args.query or args.limit < 1 or args.limit > 1000:
        raise WorkspaceError("search requires a nonempty literal query and limit 1..1000")
    scopes = SCOPES if args.scope == "all" else (args.scope,)
    matches, errors, covered, scanned, total_matches = [], [], [], 0, 0
    needle = args.query if args.exact else args.query.casefold()
    for scope in scopes:
        base = root if scope == "root" else safe_path(root, scope)
        if not base.is_dir():
            errors.append({"scope": scope, "error": "scope directory missing"})
            continue
        covered.append(scope)
        for current, dirs, files in os.walk(base, followlinks=False, onerror=lambda e: errors.append({"scope": scope, "error": str(e)})):
            if scope == "root":
                dirs[:] = []
            kept = []
            for d in sorted(dirs):
                if d in SKIP_DIRS or (d == "sources" and not args.include_sources):
                    continue
                if (Path(current) / d).is_symlink():
                    errors.append({"path": str((Path(current) / d).relative_to(root)), "error": "symlink skipped"})
                    continue
                kept.append(d)
            dirs[:] = kept
            for filename in sorted(files):
                path = Path(current) / filename
                if path.suffix not in {".md", ".txt", ".json", ".toml"} or forbidden_filename(path):
                    continue
                try:
                    safe_path(root, path.relative_to(root).as_posix(), must_exist=True)
                    data, _ = read_source(root, path.relative_to(root).as_posix())
                    text = data.decode("utf-8")
                    scanned += 1
                    file_hash = digest(data)
                    for number, line in enumerate(io.StringIO(text), 1):
                        line = line.rstrip("\r\n")
                        if needle in (line if args.exact else line.casefold()):
                            total_matches += 1
                            if len(matches) < args.limit:
                                matches.append({"path": path.relative_to(root).as_posix(), "line": number, "sha256": file_hash, "excerpt": line[:1000]})
                except (OSError, UnicodeError, WorkspaceError) as e:
                    errors.append({"path": path.relative_to(root).as_posix(), "error": str(e)})
    truncated = total_matches > args.limit
    result = {"ok": not errors, "query": args.query, "literal": True, "case_sensitive": args.exact, "coverage": covered, "files_scanned": scanned, "sources_included": args.include_sources, "errors": errors, "partial": bool(errors) or truncated, "truncated": truncated, "total_matches": total_matches, "matches": matches, "absence_proves_no_obligation": False}
    return result


def run_check(root, args):
    cfg = load_config(root)
    location, record = owner(root, cfg, args.owner)
    if args.check not in record.get("checks", {}):
        raise WorkspaceError(f"undeclared check: {args.owner}/{args.check}")
    command = record["checks"][args.check]
    if not location.is_dir():
        raise WorkspaceError("owner folder is missing; no implicit setup")
    argv = command["argv"]
    if "/" in argv[0]:
        safe_path(location, argv[0].removeprefix("./"), "check executable", must_exist=True)
    completed = subprocess.run(argv, cwd=location, check=False)
    return {"ok": completed.returncode == 0, "owner": args.owner, "check": args.check, "exit_code": completed.returncode, "effect": "local", "argv": argv}


def new_record(root, args):
    load_config(root)
    if not SLUG.fullmatch(args.slug) or not args.title.strip() or any(ord(c) < 32 for c in args.title):
        raise WorkspaceError("record requires a lowercase slug and nonempty single-line title")
    template = safe_path(root, f"templates/{args.kind}.md")
    if not template.is_file():
        template = safe_path(root, f"templates/{args.kind}/README.md", must_exist=True)
    text = read_source(root, template.relative_to(root).as_posix())[0].decode("utf-8")
    text = re.sub(r"\{\{(title|slug)\}\}", lambda match: {"title": args.title, "slug": args.slug}[match.group(1)], text)
    if args.kind == "decision":
        if re.search(r"(?im)^status:\s*accepted", text):
            raise WorkspaceError("decision template must start proposed, never accepted")
        if not re.search(r"(?im)^status:\s*proposed", text):
            text = "---\nstatus: proposed\n---\n\n" + text
    directory = {"case": "cases", "knowledge": "knowledge", "decision": "decisions"}[args.kind]
    record_path = f"cases/{args.slug}/README.md" if args.kind == "case" else f"{directory}/{args.slug}.md"
    target = safe_path(root, record_path)
    if args.kind == "case" and target.parent.exists():
        raise WorkspaceError("case directory exists; no overwrite")
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with target.open("x", encoding="utf-8") as stream:
            stream.write(text)
    except FileExistsError as e:
        raise WorkspaceError(f"record exists; no overwrite: {target.relative_to(root)}") from e
    return {"ok": True, "path": target.relative_to(root).as_posix(), "acceptance": False, "status": "proposed" if args.kind == "decision" else "draft"}


def parts_changed(root, args):
    return {"ok": True, "parts": mechanics("parts").changed(root, load_config(root), args.base)}


def parts_verify(root, args):
    tool = mechanics("parts")
    cfg = load_config(root)
    selected = product_by_id(cfg, args.product)["parts"] if args.product else tool.changed(root, cfg, args.base)
    failed = [part for part in selected if not tool.check(root, cfg, part)]
    problems = tool.boundaries(root, cfg)  # CI runs it in the tools job; a local verify must not pass what CI refuses
    return {"ok": not failed and not problems, "parts": selected, "failed": failed, "boundaries": problems}


def product_up(root, args):
    cfg = load_config(root)
    product = product_by_id(cfg, args.product)
    if "up" not in product:
        raise WorkspaceError(f"product {args.product} has no declared up command")
    up = product["up"]
    location, _ = owner(root, cfg, up["part"])
    if "/" in up["argv"][0]:
        safe_path(location, up["argv"][0].removeprefix("./"), "up executable", must_exist=True)
    try:
        code = subprocess.call(up["argv"], cwd=location)
        code = code if code >= 0 else 128 - code
    except KeyboardInterrupt:
        code = 130
    return {"ok": code == 0, "product": args.product, "exit_code": code}


def parts_boundaries(root, args):
    problems = mechanics("parts").boundaries(root, load_config(root))
    return {"ok": not problems, "problems": problems}


def parser():
    p = argparse.ArgumentParser(description="Documents, parts and checks of this repository")
    p.add_argument("--workspace", type=Path, help="operate on this workspace root")
    p.add_argument("--json", action="store_true", help="structured output (default except search)")
    sub = p.add_subparsers(dest="command", required=True)
    for command in ("check", "doctor"):
        sub.add_parser(command)
    sub.add_parser("status")
    sub.add_parser("drift", help="report knowledge citations changed since their baseline")
    find = sub.add_parser("search", help="literal text discovery, never obligation resolution")
    find.add_argument("query")
    find.add_argument("--scope", choices=(*SCOPES, "all"), default="all")
    find.add_argument("--limit", type=int, default=20)
    find.add_argument("--exact", action="store_true", help="case-sensitive literal matching")
    find.add_argument("--include-sources", action="store_true")
    find.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    run = sub.add_parser("run", help="run one declared local argv check")
    run.add_argument("owner")
    run.add_argument("check")
    new = sub.add_parser("new", help="copy a record scaffold; never accept a decision")
    new.add_argument("kind", choices=("case", "knowledge", "decision"))
    new.add_argument("slug")
    new.add_argument("--title", default="")
    changed = sub.add_parser("changed", help="parts touched since BASE and all transitive consumers")
    changed.add_argument("base", nargs="?")
    verify = sub.add_parser("verify", help="run the check of each of those parts")
    selection = verify.add_mutually_exclusive_group()
    selection.add_argument("base", nargs="?")
    selection.add_argument("--product", help="verify all parts of a product instead of changed parts")
    up = sub.add_parser("up", help="stream the declared local run command of a product")
    up.add_argument("product")
    sub.add_parser("boundaries", help="a part builds from its own folder and reads no other part's code")
    for child in sub.choices.values():
        if "--json" not in child._option_string_actions:
            child.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
        child.add_argument("--workspace", type=Path, default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    return p


def main(root=None, argv=None):
    root = (root or Path(__file__).resolve().parent.parent).resolve()
    args = parser().parse_args(argv)
    if args.workspace:
        root = args.workspace.expanduser().resolve()
    if sys.version_info < (3, 11):
        emit({"ok": False, "error": "Python 3.11+ is required"})
        return 1
    try:
        handlers = {"check": check, "status": status_report, "doctor": doctor, "search": search, "run": run_check, "new": new_record,
                    "changed": parts_changed, "verify": parts_verify, "boundaries": parts_boundaries,
                    "up": product_up, "drift": drift}
        result = handlers[args.command](root, args)
        if args.command == "search" and not args.json:
            for item in result["matches"]:
                print(f"{item['path']}:{item['line']}: {item['excerpt']}")
            print(f"Coverage: {', '.join(result['coverage'])}; files={result['files_scanned']}; total={result['total_matches']}; partial={str(result['partial']).lower()}")
            for error in result["errors"]:
                print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        else:
            emit(result)
        if args.command == "drift":
            return 0
        return result["exit_code"] if args.command == "up" else (0 if result["ok"] else 1)
    except (ValueError, RuntimeError, OSError, UnicodeError, subprocess.SubprocessError) as e:
        emit({"ok": False, "error": str(e)})
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
