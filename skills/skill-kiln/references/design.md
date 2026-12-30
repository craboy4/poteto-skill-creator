# Choosing what to enforce

Follow one request from input to the result a user sees. At each point where a wrong choice matters, ask which component can actually prevent it. Reuse existing enforcement before adding another layer.

| Example failure | Practical intervention | Evidence |
| --- | --- | --- |
| A template and an exporter disagree on a limit | Read one setting from the exporter or its public configuration | Changing the setting once changes both results |
| An exporter silently assumes a currency | Require a currency in its input schema | Missing currency fails before output is created |
| A skill references a deleted template | Resolve the relative path in a packaging check | Removing the template from a test copy breaks the check and names the missing file |
| A retry creates two drafts | Reuse the operation ID across retries | Simulate a timeout after saving and observe one draft |
| A summary hides an important caveat | Give the editor a decision criterion and a contrasting example | A reviewer can find the caveat in the resulting summary |

An error message should identify the offending input and the next valid action. For example, `Line 8 lacks a currency. Supply the ISO code from the invoice or return the row for review.` Never invent a value merely to satisfy a check.

## Verify the real path

- Keep a realistic failing example, anonymized if needed. Exercise the public entry point with it, then with a valid neighbor. A passing helper test alone leaves open whether the normal workflow calls it.
- For irreversible actions, test against fixtures or a recording stub. Inspect both the returned message and which writes or calls occurred. Preserve permission checks in every supported path.
- When a rule changes, inspect duplicate defaults, installed copies, and generated instructions. If another component owns the behavior, link to that component. Keep the operational instruction until every affected path has demonstrated equivalent protection.

## When to compare alternatives

For expensive or uncertain changes, choose representative tasks and a success criterion **before** measuring. Compare the original and candidate using the same inputs, tools, and model settings in fresh contexts. Include a tricky case and a request the skill should ignore. Blind the output labels for subjective review. If results vary, repeat and report the spread. A shorter instruction file alone does not establish quality or runtime savings.
