#!/usr/bin/env python3
"""Preview, install, or compare Poteto Skill Creator. No network calls or dependencies."""
import argparse
import os
from pathlib import Path
import stat
import sys
from tempfile import NamedTemporaryFile


SOURCE = Path(__file__).resolve().parent / "skills"
NAMES = ("poteto-skill-creator", "poteto-skill-refactor")
HOSTS = ("shared", "codex", "antigravity", "antigravity-ide", "gemini",
         "opencode", "copilot", "claude", "cursor")
BEGIN = "<!-- poteto-skill-creator:begin -->"
END = "<!-- poteto-skill-creator:end -->"
ROUTE = f"""{BEGIN}
## Poteto Skill Creator
When asked to create a genuinely new agent skill, use poteto-skill-creator by default. Check for an existing target first. For existing skills, keep normal use and edits scoped. Use poteto-skill-refactor only if the user explicitly selects poteto-skill-refactor or the Poteto method (土豆姐) to audit or refactor a named target. Audits are read-only. When invocation by name is unavailable, read the corresponding SKILL.md from the installed skills directory.
{END}"""


def paths(args):
    if args.target:
        if args.with_rules or args.host:
            raise ValueError("--target takes a raw skills directory without --host or --with-rules")
        return {args.target.expanduser().absolute(): False}, set()
    roots, rules = {}, set()
    project = args.project and args.project.expanduser().absolute()
    base = project or Path.home()
    for host in args.host or ["shared"]:
        folder = ".agents/skills"
        if host in ("claude", "cursor"):
            folder = f".{host}/skills"
        elif host == "antigravity-ide" and not project:
            folder = ".gemini/config/skills"
        roots[base / folder] = host in ("claude", "cursor")
        if not args.with_rules:
            continue
        if host == "claude":
            rules.add((project or base / ".claude") / "CLAUDE.md")
        elif host == "gemini":
            rules.add((project or base / ".gemini") / "GEMINI.md")
        elif project:
            rules.add(project / "AGENTS.md")
        elif host == "codex":
            home = Path(os.environ.get("CODEX_HOME") or base / ".codex").expanduser().absolute()
            if (home / "AGENTS.override.md").is_file():
                raise ValueError("Codex override present. Install without --with-rules and merge routing manually.")
            rules.add(home / "AGENTS.md")
        elif host in ("antigravity", "antigravity-ide"):
            rules.add(base / ".gemini/AGENTS.md")
        else:
            raise ValueError(f"No global rule adapter for {host}. Specify a host or omit --with-rules.")
    return roots, rules


def ensure_regular(path):
    try:
        attr = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(attr.st_mode) or getattr(attr, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Review linked destination manually: {path}")
    if not (stat.S_ISREG(attr.st_mode) or stat.S_ISDIR(attr.st_mode)):
        raise ValueError(f"Unexpected filesystem entry: {path}")
    return True


def bundle(name, manual):
    files = {}
    for file in sorted((SOURCE / name).rglob("*")):
        rel = file.relative_to(SOURCE / name)
        if any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
            continue
        if not ensure_regular(file) or file.is_dir() or file.suffix == ".pyc":
            continue
        data = file.read_bytes()
        if file.suffix in (".md", ".py", ".yaml"):
            data = data.replace(b"\r\n", b"\n")
        if manual and name == NAMES[1] and rel == Path("SKILL.md"):
            data = data.replace(b"---\n", b"---\ndisable-model-invocation: true\n", 1)
        files[rel] = data
    if Path("SKILL.md") not in files:
        raise ValueError(f"Incomplete source for {name}")
    return files


def append_route(path):
    old = path.read_bytes() if ensure_regular(path) else None
    raw = old or b""
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if "<!-- skill-kiln:begin -->" in text or "<!-- skill-kiln:end -->" in text:
        raise ValueError(f"Previous v1.0 routing found in {path}. Follow the README migration steps first.")
    if BEGIN in text or END in text:
        if text.count(BEGIN) == text.count(END) == 1 and ROUTE in text:
            return None
        raise ValueError(f"Review the existing Poteto Skill Creator routing block in {path}")
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    extra = (nl if raw.endswith(b"\n") else nl * 2) if raw else b""
    return old, raw + extra + ROUTE.encode().replace(b"\n", nl) + nl


def plan(args):
    roots, rules = paths(args)
    tasks = []
    for root, manual in roots.items():
        ensure_regular(root)
        for name in NAMES:
            dest = root / name
            files = bundle(name, manual)
            if not ensure_regular(dest):
                tasks.append(("install", dest, files))
                continue
            if not dest.is_dir():
                raise ValueError(f"Expected a directory: {dest}")
            for rel, data in files.items():
                for parent in reversed(rel.parents):
                    ensure_regular(dest / parent)
                f = dest / rel
                if not ensure_regular(f) or not f.is_file() or f.read_bytes() != data:
                    raise ValueError(f"Conflict at {f}. Compare or back up this installation before replacing it.")
            print(f"match   {dest}")
    for path in sorted(rules):
        change = append_route(path)
        if change:
            tasks.append(("route", path, change))
        else:
            print(f"match   {path}")
    return tasks


def write_route(path, old, new):
    path.parent.mkdir(parents=True, exist_ok=True)
    if old is None:
        with path.open("xb") as out:
            out.write(new)
        return
    with NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        out.write(new)
    try:
        tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        if not ensure_regular(path) or path.read_bytes() != old:
            raise ValueError(f"File changed during install: {path}")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--user", action="store_true", help="install for the current user")
    scope.add_argument("--project", type=Path, help="workspace root")
    scope.add_argument("--target", type=Path, help="custom parent for both skills")
    parser.add_argument("--host", nargs="+", choices=HOSTS, help="default: shared")
    parser.add_argument("--with-rules", action="store_true", help="also append the routing block to host instructions")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--apply", action="store_true", help="execute the plan (default: preview)")
    action.add_argument("--check", action="store_true", help="read-only, fail if missing or different")
    args = parser.parse_args()
    try:
        tasks = plan(args)
        for op, path, contents in tasks:
            print(f"{op:7} {path}")
            if not args.apply:
                continue
            if op == "install":
                path.mkdir(parents=True, exist_ok=False)
                for rel, data in contents.items():
                    target = path / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open("xb") as out:
                        out.write(data)
            else:
                write_route(path, *contents)
        if args.apply and plan(args):
            raise ValueError("Installation did not verify")
        if args.check and tasks:
            return 1
        if tasks and not args.apply:
            print("Preview only. Add --apply to write.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
