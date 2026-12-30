---
name: poteto-skill-creator
description: Create a new reusable agent skill from scratch, including requests like "make this workflow a skill" or "把这个流程做成新技能". Use for first-time authoring only. Exclude installing, running, editing, or reviewing existing skills.
---

# Poteto Skill Creator

Respond in the user's language. Apply this workflow to the new skill only, even when the request also mentions existing ones.

## Confirm the boundary

Identify the intended result, skill name, and destination. Check the destination and visible skill catalog before writing. A matching skill, existing directory, or link calls for a different name or an ordinary update. Never overwrite it or switch to a refactor automatically. If a collision is ambiguous, ask which target the user wants. A missing local copy of an existing skill does not turn an update into a new build.

## Build the smallest useful skill

1. Start with one realistic request and one nearby request that should stay outside the skill. Define what a person could inspect in the result to tell whether it worked.
2. Choose one initializer. Use the host's creator when its packaging matters. Otherwise, with Python 3.9+, run the bundled [helper](scripts/poteto.py) from this skill's directory. Replace `NAME` with up to 64 lowercase ASCII letters or digits separated as needed by single hyphens. Replace `ROOT` with the parent directory.

   ```sh
   python scripts/poteto.py guard "ROOT/NAME" --intent create
   python scripts/poteto.py new NAME --root "ROOT"
   ```

   Stop on a failed guard or creation. Replace the starter's draft marker, description, and body before validation. Without a shell, use a create-only file operation. If you cannot check for collisions, return a proposed file tree and contents without installing them.
3. Put the capability and trigger in the `SKILL.md` description. Keep only decisions, constraints, and actions the agent would otherwise miss in the body. Move bulky examples into linked references. Keep a simple editorial skill in a single file when that suffices.
4. Give each rule one owner. Prefer a design that removes the error, then an input contract, a static check, or an observable behavior test. Put checks where a bad result can still be stopped. Keep judgment and operational limits visible. Read [design and verification](references/design.md) for scripts, shared policies, or costly failures.

## Verify before handing over

Run `python scripts/poteto.py check "ROOT/NAME"` when available and use the host validator if provided. Exercise the intended request and the near miss. For each new check, show a bad case failing and a corrected case succeeding. Use isolated fixtures for actions with side effects.

Report the destination, how to invoke the skill, what passed, and what remains untested. Label a manual walkthrough as such. Discovery in a live host requires a separate check.
