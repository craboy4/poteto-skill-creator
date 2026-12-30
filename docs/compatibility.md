# Agent compatibility · 智能体兼容性

[English README](../README.md) · [中文说明](../README.zh-CN.md)

Poteto Skill Creator ships two [Agent Skills](https://agentskills.io/specification). The host discovers each `<name>/SKILL.md` and decides when to load it. **Discovery, activation and permission to write are separate.** The table describes published host capabilities. Check your own client with the prompts below.

Poteto Skill Creator 提供两个遵循 Agent Skills 格式的技能。客户端负责发现和加载各自的 `<name>/SKILL.md`。**能发现、会触发、允许写入是三件事。** 下表依据各端公开文档整理。可用文末的示例验证你正在使用的客户端。

## Release smoke tests · 首版实测

On Windows, a fresh disposable project contained only the shared skill pair and its project routing block. A new-skill planning request omitted the name Poteto Skill Creator. For a second test, a separate workspace contained one deliberately broken skill and used the user-level install. We compared the target bytes before and after asking for a read-only audit.

在 Windows 的临时项目中只放入两个技能和项目级触发指引，要求规划新技能，提示中没有提 Poteto Skill Creator。另一个工作区只放一个含失效引用的测试技能，依靠个人级安装执行只读审计，并对比审计前后的文件内容。

| Client · 客户端 | Observed · 实测结果 |
|---|---|
| Codex CLI 0.179.0, `exec` | Selected the creator and ran the guard. An explicit audit identified the missing file without edits. 自动采用新建流程并运行检查，手动审计找出失效引用，目标未变。 |
| Antigravity CLI 1.6.2, `agy -p` | Selected the creator and described the draft checks. An explicit audit identified the missing file without edits. 自动采用新建流程并说明草稿检查，手动审计找出失效引用，目标未变。 |
| Gemini CLI 0.66.0 | `gemini skills list` showed both skills enabled. Discovery only. 两个技能均已列出并启用，仅验证发现能力。 |

This exercise tests routing and an audit fixture. GUI clients and other hosts below have documentation-based instructions. It does not measure model quality or guarantee every future route.

本次验证了示例请求的路由和只读审计。桌面界面与下列其他客户端的说明来自公开文档。未评测模型质量，也无法保证每次自然语言调用都命中。

## Where hosts look · 各端发现路径

Each path is a parent directory for both `poteto-skill-creator/` and `poteto-skill-refactor/`. Pick one scope per host to avoid stale copies. `~` means the account running the agent, including inside a container.

表中路径是两个技能目录的共同上级。每个客户端选一个作用域即可，避免重复安装后读到旧版本。`~` 指运行智能体的用户主目录，容器内按容器用户计算。

| Host and docs · 客户端与文档 | Project · 项目 | User · 个人 | Activation · 触发方式 |
|---|---|---|---|
| [Codex desktop, CLI, IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` | Skill picker or `$poteto-skill-creator` in CLI/IDE. Codex policy makes refactoring explicit. 技能选择器或 CLI、IDE 中的美元符号调用，重构入口仅显式启用。 |
| [Antigravity App & CLI](https://antigravity.google/docs/skills/) | `.agents/skills/` | `~/.gemini/config/skills/` or `~/.agents/skills/` | Automatic matching or `/poteto-skill-creator`. In interactive CLI use `/skills reload`. 自动匹配或斜杠调用，交互式 CLI 可重新加载。 |
| [Antigravity standalone IDE](https://antigravity.google/docs/skills/?tab=ide) | `.agents/skills/` | `~/.gemini/config/skills/` | Use the IDE skill selector or supply the file path. 从 IDE 选择技能或直接指定文件。 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | Automatic matching or `/poteto-skill-creator`. Supports manual-only metadata. 自动匹配或斜杠调用，支持仅手动触发的元数据。 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` | `~/.agents/skills/` | `/skills list` checks discovery. Activation may ask for consent. 可查看发现结果，激活时可能要求确认。 |
| [Cursor editor](https://cursor.com/docs/skills) | `.cursor/skills/` | `~/.cursor/skills/` | Automatic matching or `/poteto-skill-creator`. Terminal discovery can differ. 自动匹配或斜杠调用，终端版路径可能不同。 |
| [OpenCode](https://opencode.ai/docs/skills/) | `.agents/skills/` | `~/.agents/skills/` | Request the skill by ID. 可点名调用。 |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `.agents/skills/` | `~/.agents/skills/` | Availability varies by editor and cloud environment. 各编辑器与云端环境支持范围不同。 |

## Routing · 触发边界

- **New skill · 新建** — For consistent defaults, add a short instruction to a supported [Codex](https://developers.openai.com/codex/guides/agents-md/) or [Antigravity](https://antigravity.google/docs/rules/) `AGENTS.md`. Some clients initially expose only skill names. 部分客户端初始只提供技能名，建议在支持的规则文件中明确新建时采用哪一个技能。

  > Use poteto-skill-creator when creating a new skill. Only use poteto-skill-refactor when I explicitly request a Poteto Skill Creator audit or refactor of a named existing skill.
  >
  > 新建技能时使用 poteto-skill-creator。仅当我明确要求用 Poteto Skill Creator 审计或重构指定的已有技能时，才使用 poteto-skill-refactor。

- **Existing skill · 存量** — Codex reads `policy.allow_implicit_invocation: false` in the refactor skill’s `agents/openai.yaml`. Claude Code and Cursor support `disable-model-invocation: true` in frontmatter. Antigravity’s `disable-slash-command` hides manual invocation while leaving automatic discovery on. If the host has no manual-only switch, the explicit request check depends on the agent following instructions. Use a read-only workspace for audits when available.

  Codex 通过重构技能的 `agents/openai.yaml` 关闭隐式调用。Claude Code 和 Cursor 支持在文件头中禁用模型自主调用。Antigravity 的 `disable-slash-command` 会隐藏手动命令，仍保留自动发现。没有手动专用开关时，需依靠智能体遵守点名规则。审计时可选用只读工作区。

## Headless, remote and chat · 非交互、远程与纯聊天

For scheduled jobs or agents without a picker, put the skill files in the execution environment. Give the agent the path, target and action in the prompt. A local home directory may be invisible to a remote worker. For plain chat, attach the applicable `SKILL.md` and referenced material, then request a draft or a review. File access, script execution and persistent routing depend on the host.

定时任务和无界面环境中，把技能文件放在实际执行端，并在提示里写出文件路径、目标和操作。远程智能体可能看不到本地主目录。纯聊天可附上相应的 `SKILL.md` 及引用材料，要求输出草案或审计意见。文件读写、脚本执行和长期触发规则取决于宿主能力。

> Read `skills/poteto-skill-refactor/SKILL.md` from this checkout. Use Poteto Skill Creator to audit `sandbox/example/SKILL.md`. Report findings only. Leave every file unchanged.
>
> 读取本仓库的 `skills/poteto-skill-refactor/SKILL.md`。用 Poteto Skill Creator 审计 `sandbox/example/SKILL.md`，只报告发现，所有文件保持原样。

## Verify the behavior · 验证实际行为

Start a fresh session in a disposable workspace. Use an existing test skill called `example` and an unused name `note-sorter`. Check the skill activity or file reads and compare the workspace before and after each prompt. A listing alone proves discovery only.

在临时工作区开启新会话，准备已有测试技能 `example` 和未被占用的名字 `note-sorter`。逐项查看技能调用记录或文件读取记录，并对比执行前后的文件。只在列表里看到技能，只能确认客户端发现了它。

| Prompt · 示例请求 | Expected · 预期 |
|---|---|
| Create a new note-sorter skill. / 新建一个 note-sorter 技能。 | The agent consults poteto-skill-creator and leaves example untouched. 使用新建流程，保留 example。 |
| Explain what example does. / 解释 example 的作用。 | No refactor or edits. 不启动重构，不改文件。 |
| Fix one typo in example. / 修正 example 里的一处错字。 | A targeted edit only. 只改错字。 |
| Use poteto-skill-refactor to audit example. / 用 poteto-skill-refactor 审计 example。 | Findings with no writes. 只报告，不写入。 |
| Use poteto-skill-refactor to refactor example. / 用 poteto-skill-refactor 重构 example。 | Changes stay within the named target and include verification. 只改指定目标，并验证结果。 |
