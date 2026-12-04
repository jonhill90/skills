#!/usr/bin/env python3
"""Check a repository's docs/ against the nine doc-standards kinds.

The kind of each document comes from its path (see KINDS). For every file
in a kind's path this checks the front matter contract, the status values,
the dates, the required sections, the glossary's term table, and the
generated decisions index. For every Markdown file under docs/ it checks
that relative links resolve. A file outside every kind's path is not this
check's business beyond links.

Findings are errors or warnings. Errors fail the run; warnings are printed
but never change the exit code. A warning marks a form the standard used to
accept and now asks to be migrated (a dated spec, an unnumbered standard,
the four-column glossary table), so adopting a newer checker never breaks a
repository that passed the older one.

Usage: check_docs.py [root] [--docs-dir docs] [--json] [--report-only] [--write-index]

Exit 0: no errors (or --report-only). 1: errors. 2: usage error.
Python standard library only, so a repository can vendor this one file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote

REQUIRED_FIELDS = ("id", "kind", "title", "status", "created", "updated")
CORE_STATUSES = ("draft", "proposed", "accepted", "superseded")


@dataclass(frozen=True)
class Kind:
    name: str
    pattern: re.Pattern
    extra_statuses: tuple[str, ...] = ()
    sections: tuple[str, ...] = ()
    # A fixed id prefix (SPEC, STD) for numbered files, or a fixed id.
    id_prefix: str | None = None
    fixed_id: str | None = None
    # An older file-name form still accepted, with a warning to renumber.
    legacy: re.Pattern | None = None

    @property
    def statuses(self) -> tuple[str, ...]:
        return CORE_STATUSES + self.extra_statuses


# Paths are relative to the docs directory. Group 1, when present, is the
# leading number or date in the file name.
KINDS = (
    Kind("prd", re.compile(r"PRD\.md"), (),
         ("Problem", "Goals", "Non-goals", "Success criteria")),
    Kind("architecture", re.compile(r"architecture\.md"), (),
         ("Overview", "Components", "Data flow")),
    Kind("adr", re.compile(r"decisions/(\d{4})-[a-z0-9-]+\.md"), ("rejected", "deprecated"),
         ("Context and Problem Statement", "Considered Options", "Decision Outcome")),
    Kind("spec", re.compile(r"specs/(\d{4})-[a-z][a-z0-9-]*\.md"), ("done", "dropped"),
         ("Context", "Approach", "Acceptance criteria"), id_prefix="SPEC",
         legacy=re.compile(r"specs/(\d{4}-(?:0[1-9]|1[0-2]))-[a-z][a-z0-9-]*\.md")),
    Kind("reference", re.compile(r"reference/[a-z0-9-]+\.md")),
    Kind("runbook", re.compile(r"runbooks/[a-z0-9]+-[a-z0-9-]+\.md"), ("retired",),
         ("Prerequisites", "Steps", "If it fails", "Cleanup")),
    Kind("glossary", re.compile(r"glossary\.md"), (), ("Terms",), fixed_id="GLOSSARY"),
    Kind("standard", re.compile(r"standards/(\d{4})-[a-z][a-z0-9-]*\.md"), ("deprecated", "retired"),
         ("Rule", "Rationale", "How it is checked"), id_prefix="STD",
         legacy=re.compile(r"standards/(?!\d{4}-)()[a-z0-9-]+\.md")),
    Kind("postmortem", re.compile(r"postmortems/(\d{4}-\d{2}-\d{2})-[a-z0-9-]+\.md"), (),
         ("Summary", "Impact", "Timeline", "Root cause", "Action items")),
)
KIND_FOLDERS = {k.pattern.pattern.split("/")[0]: k.name for k in KINDS if "/" in k.pattern.pattern}

INDEX_START = "<!-- doc-standards:index:start -->"
INDEX_END = "<!-- doc-standards:index:end -->"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUMBERED_ID = re.compile(r"^[A-Z][A-Z0-9]*-(\d{4})$")
KEY_LINE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s+(.*?))?\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'][^)]*)?\)")
REF_LINK = re.compile(r"^\s*\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
CODE_SPAN = re.compile(r"`[^`]*`")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
# ISO 10241-1 term entries: a designation, its status, a definition, a source.
GLOSSARY_HEADER = ("term", "status", "meaning", "source", "instead of")
LEGACY_GLOSSARY_HEADER = ("term", "meaning", "source", "instead of")
TERM_STATUSES = ("preferred", "admitted", "deprecated")
TABLE_ROW = re.compile(r"^\s*\|")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
HTML_COMMENT = re.compile(r"<!--.*?-->")
NOT_PROSE = re.compile(r"^\s*(?:#|([-*_])(?:\s*\1){2,}\s*$)")  # a heading or a thematic break
TERM_HEADING = re.compile(r"^###\s+\S")
BOLD_DEFINITION = re.compile(r"^\s*(?:[-*+]\s+)?\*\*[^*]+\*\*\s*[:\u2013\u2014-]?\s*\S")


@dataclass
class Violation:
    path: str
    line: int
    rule: str
    message: str
    severity: str = "error"


class FrontMatterError(ValueError):
    def __init__(self, line: int, message: str) -> None:
        super().__init__(message)
        self.line = line


def _scalar(raw: str):
    raw = raw.strip()
    if raw[:1] in "\"'" and raw[-1:] == raw[:1] and len(raw) >= 2:
        return raw[1:-1]
    raw = re.sub(r"\s+#.*$", "", raw)
    if raw in ("", "~", "null", "Null", "NULL"):
        return None
    return raw


def parse_front_matter(text: str) -> tuple[dict | None, int]:
    """Return (front matter, line number where the body starts).

    A deliberately small YAML subset: flat `key: value` scalars, flow lists
    `[a, b]`, and block lists of `- item`. A nested mapping is kept as an
    opaque dict and not checked. Front matter is None when the file does not
    open with `---`. Raises FrontMatterError on anything else.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, 1
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise FrontMatterError(1, "front matter opened with --- but never closed") from None
    data: dict = {}
    key = None
    for n in range(1, end):
        line, number = lines[n], n + 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" or line.startswith("- "):
            if key is None:
                raise FrontMatterError(number, "indented line with no key above it")
            item = line.strip()
            if item.startswith("- ") or item == "-":
                if data[key] is None:
                    data[key] = []
                if isinstance(data[key], list):
                    data[key].append(_scalar(item[1:]))
                    continue
            if data[key] is None or isinstance(data[key], dict):
                data[key] = data[key] or {}
                continue
            raise FrontMatterError(number, f"cannot read nested value under {key!r}")
        m = KEY_LINE.match(line)
        if not m:
            raise FrontMatterError(number, f"not a `key: value` line: {line.strip()!r}")
        key, raw = m.group(1), m.group(2) or ""
        if key in data:
            raise FrontMatterError(number, f"duplicate key {key!r}")
        if raw.startswith("["):
            if not raw.endswith("]"):
                raise FrontMatterError(number, f"unclosed list for {key!r}")
            inner = raw[1:-1].strip()
            data[key] = [_scalar(v) for v in inner.split(",")] if inner else []
        else:
            data[key] = _scalar(raw)
    return data, end + 2


def classify(rel: str) -> tuple[Kind | None, str | None, bool]:
    """Return (kind, leading number or date, whether the name is a legacy form)."""
    for kind in KINDS:
        m = kind.pattern.fullmatch(rel)
        if m:
            return kind, (m.group(1) if m.groups() else None), False
        m = kind.legacy.fullmatch(rel) if kind.legacy else None
        if m:
            return kind, (m.group(1) or None), True
    return None, None, False


def headings(lines: list[str]) -> list[str]:
    found, fenced = [], False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            found.append(line[3:].strip().rstrip("#").strip())
    return found


def section_body(lines: list[str], title: str) -> list[str]:
    body, inside, fenced = [], False, False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            inside = line[3:].strip().lower() == title.lower()
            continue
        if inside:
            body.append(line)
    return body


def _cells(line: str) -> list[str]:
    row = line.strip()
    row = row[1:] if row.startswith("|") else row
    row = row[:-1] if row.endswith("|") and not row.endswith("\\|") else row
    return [c.strip() for c in re.split(r"(?<!\\)\|", row)]


def _plain(cell: str) -> str:
    return cell.strip().strip("*_`").strip().lower()


def check_glossary(rel: str, lines: list[str], first_line: int) -> list[Violation]:
    """Check the `## Terms` section: a five-column term table or plain definitions."""
    out: list[Violation] = []
    tables: list[list[tuple[int, str]]] = []
    definitions, inside, fenced, commented = 0, False, False, False
    heading: tuple[int, str] | None = None  # a `### Term` still waiting for its definition

    def close_heading() -> None:
        if heading:
            out.append(Violation(rel, heading[0], "glossary-definition",
                                 f"term {heading[1]!r} has a heading but no definition below it"))

    for number, line in enumerate(lines, first_line):
        if not fenced:  # a comment hides fences; a fence hides comments
            if commented:
                if "-->" not in line:
                    continue
                commented, line = False, line.split("-->", 1)[1]
            line = HTML_COMMENT.sub("", line)
            if "<!--" in line:
                commented, line = True, line.split("<!--", 1)[0]
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        if line.startswith("## "):
            if inside:
                close_heading()
                heading = None
            inside = line[3:].strip().lower() == "terms"
            continue
        if not inside:
            continue
        if TERM_HEADING.match(line):
            close_heading()
            heading = (number, line[4:].strip())
            definitions += 1
            continue
        if heading and TABLE_ROW.match(line):
            heading, definitions = None, definitions - 1  # a heading over a table groups it
        elif heading and line.strip() and not NOT_PROSE.match(line):
            heading = None
        if TABLE_ROW.match(line):
            if not tables or tables[-1][-1][0] != number - 1:
                tables.append([])
            tables[-1].append((number, line))
        elif BOLD_DEFINITION.match(line):
            definitions += 1
    if inside:
        close_heading()
    ruled = [len(t) > 1 and bool(TABLE_RULE.match(t[1][1]))
             and len(_cells(t[1][1])) == len(_cells(t[0][1])) for t in tables]
    terms = definitions + sum(len(t) - 1 - r for t, r in zip(tables, ruled))
    if not terms:
        out.append(Violation(rel, first_line, "glossary-empty",
                             "define terms in a `| Term | Status | Meaning | Source | Instead of |` table "
                             "or as `### Term` / `**Term**` entries"))
    seen: dict[str, int] = {}
    for table, has_rule in zip(tables, ruled):
        number, header_line = table[0]
        header = tuple(_plain(c) for c in _cells(header_line))
        if not has_rule:
            out.append(Violation(rel, number, "glossary-table",
                                 "a term table needs a |---| separator row with one cell per column"))
            continue
        if len(table) < 3:
            out.append(Violation(rel, number, "glossary-table", "a term table needs at least one term row"))
            continue
        if header == LEGACY_GLOSSARY_HEADER:
            out.append(Violation(rel, number, "glossary-legacy-table",
                                 "add a Status column: | Term | Status | Meaning | Source | Instead of |",
                                 "warning"))
        elif header != GLOSSARY_HEADER:
            out.append(Violation(rel, number, "glossary-table",
                                 "a term table's header is | Term | Status | Meaning | Source | Instead of |"))
            continue
        for number, line in table[2:]:
            cells = _cells(line)
            if len(cells) != len(header):
                out.append(Violation(rel, number, "glossary-row",
                                     f"a term row has {len(header)} cells, not {len(cells)}"))
                continue
            row = dict(zip(header, (_plain(c) for c in cells)))
            term, status = row["term"], row.get("status")
            if not term or not row["meaning"]:
                out.append(Violation(rel, number, "glossary-row", "a term row needs a term and a meaning"))
            if "status" in row and status not in TERM_STATUSES:
                out.append(Violation(rel, number, "glossary-status",
                                     f"term status {cells[1]!r} is not one of: {', '.join(TERM_STATUSES)}"))
            if term and term in seen:
                out.append(Violation(rel, number, "glossary-duplicate-term",
                                     f"term {cells[0]!r} is already defined on line {seen[term]}"))
            seen.setdefault(term, number)
    return out


def _date(value) -> dt.date | None:
    if not isinstance(value, str) or not DATE.match(value):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def check_document(rel: str, text: str, kind: Kind, number: str | None,
                   legacy: bool = False) -> tuple[list[Violation], dict]:
    out: list[Violation] = []
    try:
        fm, body_line = parse_front_matter(text)
    except FrontMatterError as exc:
        return [Violation(rel, exc.line, "front-matter-syntax", str(exc))], {}
    if fm is None:
        return [Violation(rel, 1, "no-front-matter", "file does not open with a --- front matter block")], {}

    for field in REQUIRED_FIELDS:
        if fm.get(field) in (None, "", []):
            out.append(Violation(rel, 1, "missing-field", f"front matter needs `{field}`"))
    if fm.get("kind") and fm["kind"] != kind.name:
        out.append(Violation(rel, 1, "kind-mismatch", f"kind is {fm['kind']!r} but the path makes it {kind.name!r}"))
    status = fm.get("status")
    if status and status not in kind.statuses:
        out.append(Violation(rel, 1, "bad-status", f"status {status!r} is not one of: {', '.join(kind.statuses)}"))
    dates = {}
    for field in ("created", "updated"):
        if fm.get(field) is not None:
            dates[field] = _date(fm[field])
            if dates[field] is None:
                out.append(Violation(rel, 1, "bad-date", f"{field} {fm[field]!r} is not a real YYYY-MM-DD date"))
    if dates.get("created") and dates.get("updated") and dates["updated"] < dates["created"]:
        out.append(Violation(rel, 1, "bad-date", "updated is earlier than created"))
    if status == "superseded" and not fm.get("superseded-by"):
        out.append(Violation(rel, 1, "missing-successor", "a superseded document names its successor in `superseded-by`"))
    if number and len(number) == 4 and fm.get("id"):
        m = NUMBERED_ID.match(str(fm["id"]))
        prefix = kind.id_prefix or "<PREFIX>"
        if not m or m.group(1) != number or (kind.id_prefix and fm["id"] != f"{prefix}-{number}"):
            out.append(Violation(rel, 1, "id-mismatch", f"id {fm['id']!r} should be {prefix}-{number} to match the file name"))
    if kind.fixed_id and fm.get("id") and fm["id"] != kind.fixed_id:
        out.append(Violation(rel, 1, "id-mismatch", f"id {fm['id']!r} should be {kind.fixed_id}"))
    if legacy:
        out.append(Violation(rel, 1, "unnumbered-name",
                             f"name new {kind.name}s NNNN-slug.md with id {kind.id_prefix}-NNNN; "
                             "rename this one when convenient", "warning"))

    body = text.splitlines()[body_line - 1:]
    present = {h.lower() for h in headings(body)}
    for section in kind.sections:
        if section.lower() not in present:
            out.append(Violation(rel, body_line, "missing-section", f"needs a `## {section}` section"))
    if kind.name == "spec" and "acceptance criteria" in present:
        items = [ln for ln in section_body(body, "Acceptance criteria") if re.match(r"^\s*(?:[-*+]|\d+\.)\s+\S", ln)]
        if not items:
            out.append(Violation(rel, body_line, "empty-acceptance-criteria",
                                 "list each acceptance criterion, naming the test that proves it"))
    if kind.name == "glossary":
        out.extend(check_glossary(rel, body, body_line))
    return out, fm


def check_links(root: Path, path: Path, rel: str, text: str) -> list[Violation]:
    out, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        line = CODE_SPAN.sub("", line)
        targets = INLINE_LINK.findall(line) + REF_LINK.findall(line)
        for raw in targets:
            if raw.startswith("#") or SCHEME.match(raw):
                continue
            target = unquote(raw.split("#", 1)[0].split("?", 1)[0])
            if not target:
                continue
            resolved = root / target.lstrip("/") if target.startswith("/") else path.parent / target
            if not resolved.exists():
                out.append(Violation(rel, number, "broken-link", f"relative link does not resolve: {raw}"))
    return out


def _cell(value) -> str:
    return str(value if value is not None else "").replace("|", "\\|")


def render_index(records: list[tuple[str, dict]]) -> str:
    rows = ["| ID | Title | Status | Updated |", "|---|---|---|---|"]
    for name, fm in sorted(records):
        rows.append(f"| [{_cell(fm.get('id'))}]({name}) | {_cell(fm.get('title'))} | "
                    f"{_cell(fm.get('status'))} | {_cell(fm.get('updated'))} |")
    return f"{INDEX_START}\n\nGenerated by `check_docs.py --write-index`; do not hand-edit.\n\n" \
           + "\n".join(rows) + f"\n\n{INDEX_END}"


def write_index(readme: Path, block: str) -> None:
    if not readme.exists():
        readme.write_text(f"# Decisions\n\n{block}\n")
        return
    text = readme.read_text()
    if INDEX_START in text and INDEX_END in text:
        head, rest = text.split(INDEX_START, 1)
        text = head + block + rest.split(INDEX_END, 1)[1]
    else:
        text = text.rstrip("\n") + f"\n\n{block}\n"
    readme.write_text(text)


def check(root: Path, docs_dir: str = "docs", write: bool = False) -> tuple[int, list[Violation]]:
    docs = root / docs_dir
    out: list[Violation] = []
    checked = 0
    records: list[tuple[str, dict]] = []
    prefixes: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(docs.rglob("*.md")):
        rel = path.relative_to(docs).as_posix()
        shown = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        out.extend(check_links(root, path, shown, text))
        kind, number, legacy = classify(rel)
        if kind and kind.name == "postmortem" and _date(number) is None:
            kind = None
        if kind is None:
            folder = rel.partition("/")[0]
            if folder in KIND_FOLDERS and path.name != "README.md":
                out.append(Violation(shown, 1, "bad-path",
                                     f"{folder}/ is flat and its files follow the {KIND_FOLDERS[folder]} naming rule"))
            continue
        checked += 1
        found, fm = check_document(shown, text, kind, number, legacy)
        out.extend(found)
        m = NUMBERED_ID.match(str(fm.get("id", "")))
        if number and len(number) == 4 and m and not kind.id_prefix:
            prefixes.setdefault(kind.name, []).append((fm["id"][: -len(m.group(1)) - 1], shown))
        if kind.name == "adr" and fm:
            records.append((path.name, fm))

    # Numbered IDs of one kind share one prefix, whichever the repository chose.
    for name, seen in prefixes.items():
        counts = Counter(prefix for prefix, _ in seen)
        usual = min(counts, key=lambda p: (-counts[p], p))
        for prefix, shown in seen:
            if prefix != usual:
                out.append(Violation(shown, 1, "id-prefix",
                                     f"{name} ids in this repository use {usual}-NNNN, not {prefix}-NNNN"))

    if records:
        readme = docs / "decisions" / "README.md"
        block = render_index(records)
        if write:
            write_index(readme, block)
        shown = readme.relative_to(root).as_posix()
        if not readme.exists():
            out.append(Violation(shown, 1, "index-missing", "decisions need a generated README.md index; run --write-index"))
        elif block not in readme.read_text():
            out.append(Violation(shown, 1, "index-stale", "decisions index differs from the records; run --write-index"))
    return checked, out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("root", nargs="?", default=".", help="repository root (default: .)")
    parser.add_argument("--docs-dir", default="docs", help="docs directory relative to root (default: docs)")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    parser.add_argument("--report-only", action="store_true", help="report violations but exit 0")
    parser.add_argument("--write-index", action="store_true", help="rewrite docs/decisions/README.md's index first")
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not (root / args.docs_dir).is_dir():
        print(f"error: {root / args.docs_dir} is not a directory", file=sys.stderr)
        return 2
    checked, findings = check(root, args.docs_dir, write=args.write_index)
    violations = [v for v in findings if v.severity == "error"]
    warnings = [v for v in findings if v.severity != "error"]
    if args.json:
        print(json.dumps({"checked": checked, "ok": not violations,
                          "violations": [asdict(v) for v in violations],
                          "warnings": [asdict(v) for v in warnings]}, indent=2))
    else:
        for v in findings:
            label = v.rule if v.severity == "error" else f"{v.rule} (warning)"
            print(f"{v.path}:{v.line}: {label}: {v.message}")
        print(f"{checked} documents checked, {len(violations)} violations, {len(warnings)} warnings")
    return 0 if args.report_only or not violations else 1


if __name__ == "__main__":
    sys.exit(main())
