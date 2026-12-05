import json
import re
import sys

LEVEL = re.compile(r"\b(DEBUG|INFO|WARNING|ERROR)\b")


def keep(line: str) -> bool:
    match = LEVEL.search(line)
    return match is None or match.group(1) != "DEBUG"


def _parse_legacy(line: str):
    # The old format put the level in square brackets at the start.
    if line.startswith("["):
        level, _, rest = line[1:].partition("]")
        return level, rest.strip()
    return None, line


def main(path: str) -> None:
    with open(path) as handle:
        for line in handle:
            if keep(line):
                sys.stdout.write(line)


if __name__ == "__main__":
    main(sys.argv[1])
