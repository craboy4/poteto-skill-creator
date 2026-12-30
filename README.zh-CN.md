<p align="center">
  <img src="assets/banner.png" width="100%" alt="Poteto Skill Creator · 土豆姐的技能开发方法">
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> · <a href="docs/compatibility.md">客户端兼容性</a> · <a href="https://github.com/craboy4/poteto-skill-creator/releases/latest">下载</a>
</p>

<p align="center">
  <a href="https://github.com/craboy4/poteto-skill-creator/actions/workflows/checks.yml"><img alt="自动测试" src="https://github.com/craboy4/poteto-skill-creator/actions/workflows/checks.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="MIT 许可证" src="https://img.shields.io/badge/license-MIT-54549b"></a>
  <img alt="Python 3.9 及以上" src="https://img.shields.io/badge/Python-3.9%2B-306998">
  <a href="https://agentskills.io/specification"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-d55432"></a>
</p>

**Poteto Skill Creator 是按[土豆姐（Lauren Tan，@poteto）的 pstack 方法](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)开发其他 Skill 的独立开源工具。**

先从设计上消除反复出现的错误。能由程序判定的要求，写进实际执行流程，用一个失败样例证明它能拦住错误。需要判断的经验，留在技能说明里。开启默认触发后，新技能直接按这套方法开发，已有技能只有在你点名时才进入专项审计或改造。

举个例子，简报标题最多 30 个字符。把要求写进提示词后，模型仍可能忘记。[这个可运行的示例](examples/headline-demo/README.md)把字数检查放到了导出环节。31 个字符时，程序给出修改提示，**不会输出任何记录**。改成 30 个字符后，程序原样导出。标题怎么写更吸引人，仍由写作者判断。

## 开始使用

准备 Git 和 Python 3.9 或更新版本。安装器只用 Python 标准库。若系统找不到 `python`，可换成 `python3` 或 `py -3`。

```sh
git clone https://github.com/craboy4/poteto-skill-creator.git
cd poteto-skill-creator
python install.py --user --host codex antigravity --with-rules
python install.py --user --host codex antigravity --with-rules --apply
python install.py --user --host codex antigravity --with-rules --check
```

进入目录后的三条命令依次预览、安装、核对。Codex 和 Antigravity 共用 `~/.agents/skills/` 中的两个技能。加上 `--with-rules` 后，安装器会在两端各自的 `AGENTS.md` 中追加一段带标记的触发指引，保留已有文字。安装后请**开启新会话**。

| 你可以这样说 | 实际行为 |
|---|---|
| “新建一个 memo-export 技能，把备忘录转成 JSON，拒绝空标题。” | [poteto-skill-creator](skills/poteto-skill-creator/SKILL.md) 检查重名，创建技能，验证输出。 |
| “用 memo-export 整理这段话。”或“修正它说明中的一个错字。” | 正常使用或局部修改，不启动专项改造。 |
| “用土豆姐的方法审计 memo-export，只给建议。” | [poteto-skill-refactor](skills/poteto-skill-refactor/SKILL.md) 只读指定目标，列出证据与改进建议。 |
| “用 Poteto Skill Creator 改造 memo-export，验证后应用修改。” | 在隔离副本里记录原有行为，对比改造前后结果，仅改动指定的维护源。 |

需要手动选择时，请在客户端里点选 **poteto-skill-refactor**。Codex 可用 `$poteto-skill-refactor`，支持斜杠菜单的客户端可用 `/poteto-skill-refactor`。也可以直接指定相应的 `SKILL.md` 路径。刚建好的技能同样受存量保护。

## 选择其他安装方式

| 使用场景 | 在本仓库中运行 |
|---|---|
| 单个项目，包含默认触发指引 | `python install.py --project ../my-project --host codex antigravity --with-rules --apply` |
| 只安装共享技能，不改任何规则文件 | `python install.py --user --apply` |
| Claude Code 与 Cursor，为改造入口加上手动调用标记 | `python install.py --user --host claude cursor --apply` |
| Antigravity 独立 IDE 专用全局目录 | `python install.py --user --host antigravity-ide --apply` |
| 自定义目录、容器或远程执行端 | `python install.py --target ./bundle/skills --apply` |
| 支持上传文件的智能体、纯聊天网页 | 从[发布页](https://github.com/craboy4/poteto-skill-creator/releases/latest)下载单独的技能 ZIP 或上传 **poteto-skill-creator-chat.md**。 |

同一客户端尽量只选一条安装路径。若同时使用 Antigravity App、独立 IDE 和 CLI，优先使用项目安装，或为整个 Antigravity 系列选用独立 IDE 的全局目录。其他读取共享目录的智能体也可能发现这两个技能。更多客户端和无界面调用方法见[兼容性表与验证示例](docs/compatibility.md)。

**哪些约束能强制执行？** `new` 在目标目录已被占用时拒绝写入。`guard` 只报告该走哪条流程，调用方需要根据用户授权正确传递 `--explicit`。自动选择技能依赖客户端及其指令。严格只读的场景请使用只读工作区。对话版仅在当前上下文中提供指导，无法自动安装。

## 自己跑一遍检查

```sh
python skills/poteto-skill-creator/scripts/poteto.py new memo-export --root ./scratch
python skills/poteto-skill-creator/scripts/poteto.py check ./scratch/memo-export --json
```

刚创建的模板会**有意检查失败**。替换占位文字后重试，即可验证成品。重复执行 `new` 可以验证同名保护。检查器覆盖命名、描述、草稿标记、正文和常见 Markdown 内联本地引用。它只解析常用的 YAML 标量写法，不访问外部链接。客户端有专用校验器时，建议一起运行。

```sh
python skills/poteto-skill-creator/scripts/poteto.py guard ./scratch/memo-export --intent audit --explicit
python -B -m unittest discover -s tests -v
python pack.py --out ./dist
```

`new`、`check`、`guard` 都支持 `--json`。退出码 0 表示成功，1 表示操作被拦截或检查失败，2 表示参数错误。[设计指南](skills/poteto-skill-creator/references/design.md)说明如何选择规则的实现位置，以及何时需要做对照实验。

## 从 v1.0 迁移

v1.1 更新了仓库名和技能名。在旧仓库中执行 `git remote set-url origin https://github.com/craboy4/poteto-skill-creator.git` 后拉取新版。先备份旧的 `skill-kiln` 和 `skill-kiln-refactor` 目录并将其移出扫描范围。在对应规则文件中仅移除 `<!-- skill-kiln:begin -->` 到 `<!-- skill-kiln:end -->` 的旧段落，再按上文重新安装。自己开发的其他技能无需改名。

## 更新与移除

将安装命令中的 `--apply` 换成 `--check`，检查所需文件是否缺失或变动。安装器发现冲突会停止。更新前请先检查本地改动，备份并移出旧版两个技能目录，再安装新版。卸载时将这两个目录移出客户端扫描范围，只移除对应规则文件中从 `<!-- poteto-skill-creator:begin -->` 到 `<!-- poteto-skill-creator:end -->` 的整段内容，保留其他规则，然后重启客户端。

## 参与贡献与致谢

修复问题时，欢迎附上最小失败输入、预期行为和回归测试。反馈兼容性时，请注明客户端版本、安装范围、提示语和观察结果，并隐去私人路径和数据。

项目采用 [MIT 许可证](LICENSE)。设计借鉴了 Lauren Tan（@poteto，土豆姐）的 [pstack 技能开发流程](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)、[correct](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md)、[no-prose](https://github.com/cursor/plugins/blob/main/pstack/skills/no-prose/SKILL.md)，以及 [Agent Skills 规范](https://agentskills.io/specification)和 [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator)。Poteto Skill Creator 由社区独立维护，与上述项目没有官方隶属关系。
