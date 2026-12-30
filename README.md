<p align="center">
  <img src="assets/banner.png" width="100%" alt="Poteto Skill Creator">
</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="docs/compatibility.md">Host support</a> · <a href="https://github.com/craboy4/poteto-skill-creator/releases/latest">Downloads</a>
</p>

<p align="center">
  <a href="https://github.com/craboy4/poteto-skill-creator/actions/workflows/checks.yml"><img alt="Build checks" src="https://github.com/craboy4/poteto-skill-creator/actions/workflows/checks.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-54549b"></a>
  <img alt="Python 3.9 or newer" src="https://img.shields.io/badge/Python-3.9%2B-306998">
  <a href="https://agentskills.io/specification"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-d55432"></a>
</p>

**Poteto Skill Creator is an independent project inspired by [Lauren Tan (@poteto)’s pstack](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md).**

Try to design away recurring mistakes first. Turn remaining mechanical rules into checks, prove them with a failing example, and reserve human-readable guidance for decisions that need judgment. New skills use this process by default with routing enabled. Existing skills enter it only on request.

Suppose a newsletter limits headlines to 30 characters. A reminder can be missed. In the [working example](examples/headline-demo/README.md), a 31-character headline makes the exporter explain the error and emit **zero records**. At 30 it returns the exact original text. Choosing a better headline stays with the writer.

## Try it

With Python 3.9+ and Git, run this from a terminal. Substitute `python3` or `py -3` if needed. The installer uses only the standard library.

```sh
git clone https://github.com/craboy4/poteto-skill-creator.git
cd poteto-skill-creator
python install.py --user --host codex antigravity --with-rules
python install.py --user --host codex antigravity --with-rules --apply
python install.py --user --host codex antigravity --with-rules --check
```

The first command after `cd` previews the paths. The second installs both skills once in `~/.agents/skills/` and appends a marked routing block to the Codex and Antigravity `AGENTS.md` files. The final command compares installed files to this checkout. Open a **fresh session** in your client.

| Ask the agent | Expected behavior |
|---|---|
| “Create a new skill called `memo-export` that turns a memo into JSON. Reject blank titles.” | [poteto-skill-creator](skills/poteto-skill-creator/SKILL.md) checks for a collision, builds the skill and tests the output. |
| “Use `memo-export`.” or “Fix a typo in its description.” | Ordinary use or a focused edit. No refactor. |
| “Use Poteto Skill Creator to audit `memo-export`. Show findings only.” | [poteto-skill-refactor](skills/poteto-skill-refactor/SKILL.md) inspects the specified source without changing it. |
| “Use Poteto Skill Creator to refactor `memo-export` and apply the tested fix.” | Establish a baseline in an isolated copy, compare behavior and apply the requested change to that source. |

Where the host requires explicit selection, pick **poteto-skill-refactor** or use `$poteto-skill-refactor` in Codex and `/poteto-skill-refactor` in supported slash menus. If the picker is unavailable, specify the relevant `SKILL.md` by path. A newly created skill becomes an existing skill immediately.

## Other environments

| Need | Command from the checkout |
|---|---|
| One project, shared skills and routing | `python install.py --project ../my-project --host codex antigravity --with-rules --apply` |
| Shared skills only, no instruction edits | `python install.py --user --apply` |
| Claude Code and Cursor with native manual-only refactoring metadata | `python install.py --user --host claude cursor --apply` |
| Standalone Antigravity IDE with its own global directory | `python install.py --user --host antigravity-ide --apply` |
| A custom skill directory, container or remote worker | `python install.py --target ./bundle/skills --apply` |
| Agent with file uploads or plain chat | Download the individual ZIPs or attach **poteto-skill-creator-chat.md** from [Releases](https://github.com/craboy4/poteto-skill-creator/releases/latest). |

Only select the paths you need. For the Antigravity App, IDE and CLI together, prefer the shared **project** install or the IDE's global directory for the Antigravity family. Avoid duplicate copies. Hosts that read the same shared directory may also discover these skills. See the [compatibility matrix](docs/compatibility.md) for Gemini CLI, OpenCode, Copilot, remote jobs, prompts and host-specific limits.

**What is enforced?** `new` refuses an occupied destination. `guard` reports a proposed route and never modifies a target. It relies on its caller to set `--explicit` honestly. Default activation depends on the host and its instructions. For strict read-only reviews, use a read-only workspace. A chat attachment gives guidance for that conversation, with no automatic installation.

## Run the checks yourself

```sh
python skills/poteto-skill-creator/scripts/poteto.py new memo-export --root ./scratch
python skills/poteto-skill-creator/scripts/poteto.py check ./scratch/memo-export --json
```

The draft intentionally **fails** until you replace the marked text. Repeat `new` to see collision protection. The checker looks at names, descriptions, draft markers, the body and inline local Markdown references. It handles common YAML scalars and skips remote URLs. Use a host validator for full platform-specific parsing.

```sh
python skills/poteto-skill-creator/scripts/poteto.py guard ./scratch/memo-export --intent audit --explicit
python -B -m unittest discover -s tests -v
python pack.py --out ./dist
```

All three helper commands accept `--json`. Exit codes are `0` for success, `1` for a blocked route or validation error, and `2` for invalid arguments. The [design guide](skills/poteto-skill-creator/references/design.md) covers failure examples and comparing old and new behavior.

## Migrating from v1.0

The repository and skill IDs changed in v1.1. Run `git remote set-url origin https://github.com/craboy4/poteto-skill-creator.git` in your old clone and pull the new version. Back up and move the old `skill-kiln` and `skill-kiln-refactor` folders outside the skills directory. In each rules file, remove only the old block from `<!-- skill-kiln:begin -->` through `<!-- skill-kiln:end -->`. Re-run the install commands above. Your own skills remain unchanged.

## Updating and removing

Run the same install command with `--check` instead of `--apply`. A missing or changed expected file fails the check. The installer preflights conflicts and leaves modified copies alone. Back up and move the two installed directories outside discovery paths before reinstalling a new version. Review any local edits first. To uninstall, move those directories out and remove only the block between `<!-- poteto-skill-creator:begin -->` and `<!-- poteto-skill-creator:end -->` in the files listed by the preview, including both markers. Restart the host.

## Contributing and credits

For a fix, include a small failing input, the expected behavior and a regression test. For a host report, include the client version, scope, prompt and observed result. Redact local paths and private data.

Independent [MIT](LICENSE) project. Inspired by Lauren Tan's [pstack authoring playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md), [correct](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md) and [no-prose](https://github.com/cursor/plugins/blob/main/pstack/skills/no-prose/SKILL.md), the [Agent Skills specification](https://agentskills.io/specification) and [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator). Poteto Skill Creator is independently maintained and has no official affiliation with these projects.
