"""A tiny semantic-version helper, which can be used to practise CI.

Semantic versions look like MAJOR.MINOR.PATCH, for example 1.4.2:
  - patch: bug fixes            1.4.2 -> 1.4.3
  - minor: new features         1.4.2 -> 1.5.0
  - major: breaking changes     1.4.2 -> 2.0.0
"""

import sys

PARTS = ("major", "minor", "patch")


def parse(version):
    """Turn "1.4.2" (or "v1.4.2") into the numbers (1, 4, 2).

    Raises ValueError if the text is not a valid version.
    """
    pieces = version.strip().lstrip("v").split(".")
    if len(pieces) != 3 or not all(p.isdigit() for p in pieces):
        raise ValueError(f"not a valid version: {version!r}")
    major, minor, patch = (int(p) for p in pieces)
    return major, minor, patch


def bump(version, part="patch"):
    """Return the next version, e.g. bump("1.4.2", "minor") -> "1.5.0"."""
    major, minor, patch = parse(version)
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    raise ValueError(f"part must be one of {PARTS}, got {part!r}")


# Lets you run it from the command line:
#   python -m app.version 1.4.2 minor     ->  1.5.0
if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print("usage: python -m app.version <version> [major|minor|patch]")
        sys.exit(2)
    print(bump(*sys.argv[1:]))
