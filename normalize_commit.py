#!/usr/bin/env python3
"""Commit message normalizer: enforces consistent formatting conventions."""

import re
import sys
import textwrap

SUBJECT_SOFT_LIMIT = 50
BODY_HARD_WRAP = 72
TRAILING_PUNCT = re.compile(r"[.!?,;:]+$")


def sentence_case(text: str) -> str:
    """Capitalize the first letter, leave the rest unchanged."""
    if not text:
        return text
    return text[0].upper() + text[1:]


def strip_trailing_punctuation(text: str) -> str:
    return TRAILING_PUNCT.sub("", text).rstrip()


def wrap_body_line(line: str, width: int = BODY_HARD_WRAP) -> str:
    """Wrap a single body paragraph to the given width."""
    if len(line) <= width:
        return line
    return textwrap.fill(line, width=width)


def normalize(message: str) -> str:
    """Normalize a commit message string and return the normalized form."""
    lines = message.split("\n")

    # Strip leading/trailing blank lines from the whole message
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return ""

    # --- Subject line ---
    subject = lines[0].strip()
    subject = sentence_case(subject)
    subject = strip_trailing_punctuation(subject)

    if not lines[1:]:
        return subject

    # Ensure blank separator between subject and body
    rest = lines[1:]
    while rest and not rest[0].strip():
        rest.pop(0)

    # Wrap each body paragraph
    wrapped_body_lines = []
    for line in rest:
        stripped = line.rstrip()
        if not stripped:
            wrapped_body_lines.append("")
        else:
            wrapped_body_lines.append(wrap_body_line(stripped))

    # Strip trailing blank lines from body
    while wrapped_body_lines and not wrapped_body_lines[-1]:
        wrapped_body_lines.pop()

    if wrapped_body_lines:
        return subject + "\n\n" + "\n".join(wrapped_body_lines)
    return subject


def normalize_file(path: str) -> None:
    """Read a commit message file, normalize it, and write it back."""
    with open(path, "r", encoding="utf-8") as fh:
        original = fh.read()

    # Preserve comment lines (lines starting with #) at the end
    content_lines = []
    comment_lines = []
    for line in original.split("\n"):
        if line.startswith("#"):
            comment_lines.append(line)
        else:
            content_lines.append(line)

    normalized = normalize("\n".join(content_lines))

    result = normalized
    if comment_lines:
        result += "\n" + "\n".join(comment_lines)
    if not result.endswith("\n"):
        result += "\n"

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(result)


def main() -> None:
    if len(sys.argv) == 2:
        normalize_file(sys.argv[1])
    elif len(sys.argv) == 1:
        message = sys.stdin.read()
        print(normalize(message), end="")
    else:
        print(f"Usage: {sys.argv[0]} [COMMIT_MSG_FILE]", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
