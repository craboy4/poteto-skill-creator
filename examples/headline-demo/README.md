# A headline that fits · 标题长度检查

“Keep the headline under control” leaves the agent guessing. This demo newsletter accepts one line of up to 30 Unicode code points, counting spaces and punctuation. The agent chooses the wording. The exporter either emits one JSON record or explains how to fix the input. It never cuts the headline or publishes it.

这份示例简报允许单行标题，最多 30 个 Unicode 码点，含空格和标点。智能体负责选词，导出程序负责计数。超长时程序给出修改建议，保留原文，不截断、不发布。

Run from the repository root with Python 3.9+ · 在仓库根目录运行以下命令。

```sh
python examples/headline-demo/headline.py "How honey bees cool their hives"
python examples/headline-demo/headline.py "How honeybees cool their hives"
```

1. **31 → rejected · 拒绝导出**

   Exit 1, empty stdout. The error goes to stderr so a downstream reader receives no record.

   退出码为 1。标准输出为空，错误信息单独写入标准错误流，下游拿不到违规标题。
2. **30 → accepted · 成功导出**

   Exit 0. The revised headline reaches the next step exactly as written.

   退出码为 0。改写后的标题原样交给下一步。

```json
{"headline": "How honeybees cool their hives"}
```

[Skill instructions · 技能说明](SKILL.example.md) · [Exporter · 导出程序](headline.py) · [Boundary tests · 边界测试](../../tests/test_example.py)

The example uses a different filename to stay out of skill discovery.

示例文件名有意避开自动发现机制，安装时不会多出一个标题技能。
