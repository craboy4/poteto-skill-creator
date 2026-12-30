---
name: headline-demo
description: Draft a headline for a supplied newsletter story and return a validated JSON record.
---

# Newsletter headline

Choose a concrete angle supported by the story. Keep any qualifier that changes the claim.

Pass the candidate as one argument to [the exporter](headline.py) from this directory. Use an argument list to preserve punctuation.

```sh
python headline.py "How honeybees cool their hives"
```

If the exporter rejects the headline, rewrite it using the error message. If meeting the limit would change the meaning, report the conflict. Return only the exporter's successful JSON as the finished record. Never publish the story.
