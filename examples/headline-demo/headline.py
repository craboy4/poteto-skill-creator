"""Export a validated newsletter headline. Uses the Python standard library."""

import json
import sys


LIMIT = 30


def main(args):
    if len(args) != 1:
        sys.exit('Usage: python headline.py "Headline"')
    title = args[0]
    if not title.strip() or title.splitlines() != [title]:
        sys.exit("Provide a nonempty headline on one line.")
    if len(title) > LIMIT:
        sys.exit(f"Headline has {len(title)} code points. Rewrite it in {LIMIT} or fewer.")
    print(json.dumps({"headline": title}))


if __name__ == "__main__":
    main(sys.argv[1:])
