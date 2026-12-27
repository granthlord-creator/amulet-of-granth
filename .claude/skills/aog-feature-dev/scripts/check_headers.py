"""
Classes or Structs:
    HeaderIssue: Frozen dataclass describing one problem found in a file header.

Purpose:
    This script checks that every Python file in the project starts with the required header.
    It catches missing sections and wrong sentence counts before code is handed over.
    It keeps the documentation rule consistent across all modules without manual review.

Description:
    The script reads each file's module docstring with the ast module and splits it into sections.
    It requires the headings Classes or Structs, Purpose and Description in that order.
    Purpose and Description are counted sentence by sentence and must contain exactly three.
"""
from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HEADINGS: tuple[str, ...] = ("Classes or Structs:", "Purpose:", "Description:")
REQUIRED_SENTENCES: int = 3
SKIPPED_DIRS: frozenset[str] = frozenset({".venv", "venv", "__pycache__", ".git", ".pytest_cache"})
SENTENCE_END = re.compile(r"[.!?](?=\s|$)")


@dataclass(frozen=True, slots=True)
class HeaderIssue:
    path: Path
    message: str


def count_sentences(text: str) -> int:
    # Ignore dots inside common abbreviations and dotted names like "e.g." or "aog.core".
    cleaned = re.sub(r"\b(e\.g|i\.e|etc|vs)\.", "", text)
    cleaned = re.sub(r"(\w)\.(\w)", r"\1\2", cleaned)
    return len(SENTENCE_END.findall(cleaned.strip()))


def split_sections(docstring: str) -> dict[str, str] | None:
    positions = [docstring.find(heading) for heading in HEADINGS]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        return None
    sections: dict[str, str] = {}
    for index, heading in enumerate(HEADINGS):
        start = positions[index] + len(heading)
        end = positions[index + 1] if index + 1 < len(HEADINGS) else len(docstring)
        sections[heading] = " ".join(docstring[start:end].split())
    return sections


def check_file(path: Path) -> list[HeaderIssue]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    except (SyntaxError, UnicodeDecodeError) as error:
        return [HeaderIssue(path, f"cannot parse file: {error}")]
    docstring = ast.get_docstring(tree)
    if not docstring:
        return [HeaderIssue(path, "missing module docstring header")]
    sections = split_sections(docstring)
    if sections is None:
        return [HeaderIssue(path, "headings missing or out of order: " + ", ".join(HEADINGS))]
    issues: list[HeaderIssue] = []
    if not sections["Classes or Structs:"]:
        issues.append(HeaderIssue(path, "'Classes or Structs:' is empty (write 'None' if no classes)"))
    for heading in ("Purpose:", "Description:"):
        count = count_sentences(sections[heading])
        if count != REQUIRED_SENTENCES:
            issues.append(
                HeaderIssue(path, f"'{heading}' has {count} sentences, needs {REQUIRED_SENTENCES}")
            )
    return issues


def collect_files(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for target in targets:
        path = Path(target)
        if path.is_file() and path.suffix == ".py":
            files.append(path)
        elif path.is_dir():
            files.extend(
                file
                for file in sorted(path.rglob("*.py"))
                if not SKIPPED_DIRS.intersection(file.parts)
            )
    return files


def main(argv: list[str]) -> int:
    files = collect_files(argv or ["."])
    issues = [issue for file in files for issue in check_file(file)]
    for issue in issues:
        print(f"{issue.path}: {issue.message}")
    print(f"Checked {len(files)} file(s), {len(issues)} issue(s).")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
