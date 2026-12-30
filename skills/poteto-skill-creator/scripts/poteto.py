#!/usr/bin/env python3
"""Poteto Skill Creator: local routing, exclusive scaffolding, and focused SKILL.md checks."""

import argparse
import json
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote


STARTER = """---
name: "{name}"
description: POTETO_DRAFT Replace with the task, its trigger, and any useful exclusion.
---

# {name}

POTETO_DRAFT Replace this paragraph with decisions the agent needs to make.
Point to existing checks for mechanical rules. Describe how to verify the result.
"""


def require_name(name):
    if len(name) > 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("use 1–64 lowercase ASCII letters or digits, separated by single hyphens")
    if re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", name):
        raise ValueError("choose a name that is not a reserved Windows device")


def is_link(info):
    # Treat Windows junctions as links even on Python versions before 3.12.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def skill_entry(folder):
    entry = folder / "SKILL.md"
    try:
        info = entry.lstat()
    except (FileNotFoundError, NotADirectoryError):
        raise ValueError("supply a skill folder with a regular SKILL.md")
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        raise ValueError("specify an ordinary SKILL.md, not a link or special file")
    return entry


def guard(folder, intent, explicit):
    """Decide a route without writing. This is not an authorization mechanism."""
    try:
        info = folder.lstat()
    except FileNotFoundError:
        if intent != "create":
            raise ValueError("no skill here; specify an existing skill directory")
        require_name(folder.name)
        return "create"
    if intent == "create":
        raise ValueError("destination exists; choose a new name or request an existing-skill operation")
    if is_link(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError("specify the actual skill directory, not a file, link or junction")
    skill_entry(folder)
    if intent in ("edit", "use"):
        return "passthrough"
    if not explicit:
        raise ValueError("use --explicit only when the user requests this action on this skill")
    return intent


def scaffold(folder, name):
    require_name(name)
    # mkdir is the exclusive claim, even if a previous guard saw a missing path.
    try:
        folder.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise ValueError("destination exists; choose an unused skill directory")
    with (folder / "SKILL.md").open("x", encoding="utf-8", newline="\n") as out:
        out.write(STARTER.format(name=name))


def scalar(lines):
    """Read common plain, quoted and block scalars. Not a full YAML parser."""
    first, *rest = lines
    first = first.strip()
    if re.fullmatch(r"[>|][+0-9-]*([ \t]+#.*)?", first):
        return " ".join(part.strip() for part in rest).strip()
    text = " ".join(part.strip() for part in lines if part.strip()).strip()
    if text.startswith(("'", '"')):
        match = re.fullmatch(r"""('(?:''|[^'])*'|"(?:\\.|[^"\\])*")(?:\s+#.*)?""", text)
        if not match:
            raise ValueError("close the quoted scalar")
        return match[1][1:-1].replace("''", "'").strip()
    text = re.sub(r"(^|\s+)#.*", "", text).strip()
    if (text.lower() in {"null", "~", "true", "false"} or text.startswith(("[", "{", "- "))
            or re.search(r":(?:\s|$)", text)):
        raise ValueError("use a text scalar; quote descriptions containing a colon followed by a space")
    return text


def fields(lines, errors):
    blocks = {}
    current = None
    for n, line in enumerate(lines, start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            if current:
                blocks[current].append(line)
            continue
        field = re.fullmatch(r"""(['"]?)([\w-]+)\1:(?:[ \t]+(.*))?""", line.rstrip())
        current = field[2] if field else None
        if current in ("name", "description"):
            if current in blocks:
                errors.append(f"SKILL.md:{n}: keep only one {current} field")
            blocks[current] = [field[3] or ""]
        else:
            current = None
    result = {}
    for key in ("name", "description"):
        try:
            value = scalar(blocks.get(key, [""]))
            if not value:
                raise ValueError("provide a nonempty top-level field")
            result[key] = value
        except ValueError as exc:
            errors.append(f"SKILL.md: {key}: {exc}")
    return result


# Inline links, including angle-bracket paths, a title and one level of parentheses.
LINK = re.compile(
    r"""\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()]*\))+))"""
    r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
)


def local_links(lines, start):
    fence = None
    for n, line in enumerate(lines, start):
        tick = re.match(r"^\s*(?:[-+*]\s+)?(`{3,}|~{3,})(.*)$", line)
        if tick:
            if not fence:
                fence = tick[1]
            elif tick[1].startswith(fence) and not tick[2].strip():
                fence = None
            continue
        if fence or line.startswith(("    ", "\t")):
            continue
        visible = re.sub(r"(`+).*?\1", "", line)
        for link in LINK.finditer(visible):
            target = unquote(re.split(r"[?#]", link[1] or link[2], maxsplit=1)[0]).replace("\\", "/")
            if target and not target.startswith(("/", "~")) and ":" not in target:
                yield n, target


def check_link(folder, relative, errors, warnings, location):
    # Only stat local files in this skill or a sibling. Never read link contents.
    root = folder.parent
    parts = [folder.name]
    for part in Path(relative).parts:
        if part == "..":
            if not parts:
                warnings.append(f"{location}: outside skill collection, skipped {relative}")
                return
            parts.pop()
        else:
            parts.append(part)
    candidate = root
    for part in parts:
        candidate = candidate / part
        try:
            info = candidate.lstat()
        except (FileNotFoundError, NotADirectoryError):
            errors.append(f"{location}: missing {relative}; fix the link or supply the resource")
            return
        if is_link(info):
            warnings.append(f"{location}: link or junction, skipped {relative}")
            return


def check(folder, errors, warnings):
    entry = skill_entry(folder)
    try:
        lines = entry.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise ValueError("SKILL.md: save the file as UTF-8")
    if not lines or lines[0].rstrip() != "---":
        raise ValueError("SKILL.md: start with a --- frontmatter delimiter")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        raise ValueError("SKILL.md: close the frontmatter with --- on its own line")
    data = fields(lines[1:end], errors)
    if "name" in data:
        try:
            require_name(data["name"])
        except ValueError as exc:
            errors.append(f"SKILL.md: name: {exc}")
        if data["name"] != folder.name:
            errors.append(f"SKILL.md: align name with directory {folder.name!r}")
    if len(data.get("description", "")) > 1024:
        errors.append("SKILL.md: shorten description to at most 1024 characters")
    body = lines[end + 1:]
    if not any(line.strip() for line in body):
        errors.append("SKILL.md: add actionable instructions below the frontmatter")
    for n, line in enumerate(lines, 1):
        if "POTETO_DRAFT" in line or "KILN_DRAFT" in line:
            marker = "POTETO_DRAFT" if "POTETO_DRAFT" in line else "KILN_DRAFT"
            errors.append(f"SKILL.md:{n}: replace the {marker} scaffold")
    for n, link in local_links(body, end + 2):
        check_link(folder, link, errors, warnings, f"SKILL.md:{n}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="create a fresh draft without overwriting anything")
    new.add_argument("name")
    new.add_argument("--root", required=True, type=Path, help="parent directory for skills")
    route = commands.add_parser("guard", help="check a proposed route, without executing it")
    route.add_argument("path", type=Path)
    route.add_argument("--intent", required=True, choices=["create", "audit", "refactor", "edit", "use"])
    route.add_argument("--explicit", action="store_true", help="user named this action and target")
    lint = commands.add_parser("check", help="check SKILL.md fields, draft markers and local links")
    lint.add_argument("path", type=Path)
    for sub in (new, route, lint):
        sub.add_argument("--json", action="store_true", help="emit machine-readable results")
    args = parser.parse_args()
    path = (args.root / args.name if args.command == "new" else args.path).absolute()
    action = "blocked"
    errors, warnings = [], []
    try:
        if args.command == "new":
            scaffold(path, args.name)
            action = "created"
        elif args.command == "guard":
            action = guard(path, args.intent, args.explicit)
        else:
            action = "check"
            check(path, errors, warnings)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    if args.json:
        print(json.dumps(dict(ok=not errors, action=action, path=str(path), errors=errors, warnings=warnings)))
    else:
        print(f"{action}: {path}")
        for label, messages in (("warning", warnings), ("error", errors)):
            for message in messages:
                print(f"  {label}: {message}")
    return int(bool(errors))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
