"""The CHANGELOG.md section that release 0.3.0 closed, for the tests that check what it announces."""

from __future__ import annotations

import re

RELEASE_HEADING = re.compile(r"(?m)^## 0\.3\.0 - \d{4}-\d{2}-\d{2}$")


def release_heading(changelog: str) -> str:
    match = RELEASE_HEADING.search(changelog)

    if match is None:
        raise AssertionError("CHANGELOG.md has no dated 0.3.0 section")

    return match.group(0)


def release_section(changelog: str) -> str:
    """The body of the section, from the newline after its heading to the next `## ` heading."""
    body = changelog.split(release_heading(changelog), 1)[1]

    return body.split("\n## ", 1)[0]
