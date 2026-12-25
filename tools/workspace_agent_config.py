"""Static checks for optional project-level agent configuration."""
import json
from pathlib import Path
import re
import tomllib

from workspace_cli import read_source, require_object


def invalid_constant(value):
    raise ValueError(f"invalid JSON number: {value}")


def local_file(base, path, suffix=""):
    if not isinstance(path, str) or not path.strip() or Path(path).is_absolute():
        return False
    try:
        target = (base / path / suffix).resolve(strict=True)
        return target.is_relative_to(base) and target.is_file()
    except (OSError, RuntimeError, ValueError):
        return False


def codex(root, config):
    for name, server in require_object(config.get("mcp_servers", {}), "mcp_servers").items():
        if not isinstance(server, dict) or not any(
            isinstance(server.get(key), str) and server[key].strip() for key in ("command", "url")
        ):
            yield f"mcp_servers.{name}: expected command or url"
    for name, agent in require_object(config.get("agents", {}), "agents").items():
        # Scalar settings such as max_threads are not agent entries.
        if isinstance(agent, dict) and not local_file(root / ".codex", agent.get("config_file")):
            yield f"agents.{name}.config_file: expected a regular file inside .codex/"


def marketplace(root, config):
    plugins = config.get("plugins", [])
    if not isinstance(plugins, list):
        yield "plugins: expected a list"
        return
    for index, plugin in enumerate(plugins):
        label = f"plugins[{index}]"
        skills = require_object(plugin, label).get("skills", [])
        if isinstance(skills, str):
            skills = [skills]
        if not isinstance(skills, list):
            yield f"{label}.skills: expected a path or list of paths"
            continue
        for skill in skills:
            if isinstance(skill, str) and re.match(r"[a-zA-Z][\w+.-]*://", skill):
                continue
            if not local_file(root, skill, "SKILL.md"):
                yield f"{label}.skills: expected a SKILL.md file inside the repository at {skill!r}"


def check(root):
    checked, failures = [], []
    for name in (".codex/config.toml", ".claude/settings.json", ".claude-plugin/marketplace.json"):
        try:
            data = read_source(root, name)[0].decode("utf-8")
        except FileNotFoundError:
            continue
        except (OSError, ValueError) as error:
            failures.append({"file": name, "reason": str(error)})
            continue
        checked.append(name)
        try:
            if name.endswith(".toml"):
                errors = codex(root, tomllib.loads(data))
            else:
                config = require_object(json.loads(data, parse_constant=invalid_constant), name)
                errors = marketplace(root, config) if name.endswith("marketplace.json") else []
            failures.extend({"file": name, "reason": reason} for reason in errors)
        except ValueError as error:
            failures.append({"file": name, "reason": str(error)})
    return {"checked": checked, "failures": failures}
