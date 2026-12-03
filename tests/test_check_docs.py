from __future__ import annotations

import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SKILL_DIR = Path(__file__).parents[1] / "skills" / "doc-standards"
SCRIPT_PATH = SKILL_DIR / "scripts" / "check_docs.py"
SPEC = importlib.util.spec_from_file_location("check_docs", SCRIPT_PATH)
assert SPEC and SPEC.loader
check_docs = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_docs
SPEC.loader.exec_module(check_docs)

# One concrete path per kind for the templates in references/templates.md.
TEMPLATE_PATHS = {
    "PRD": "docs/PRD.md",
    "Architecture": "docs/architecture.md",
    "ADR": "docs/decisions/0001-example.md",
    "Spec": "docs/specs/0001-example.md",
    "Reference": "docs/reference/example.md",
    "Runbook": "docs/runbooks/restore-backup.md",
    "Glossary": "docs/glossary.md",
    "Standard": "docs/standards/0001-example.md",
    "Postmortem": "docs/postmortems/2026-01-15-example.md",
}


def templates() -> dict[str, str]:
    text = (SKILL_DIR / "references" / "templates.md").read_text()
    found, heading, block = {}, None, None
    for line in text.splitlines(keepends=True):
        if block is not None:
            if line.rstrip() == "````":
                found[heading], block = "".join(block), None
            else:
                block.append(line)
        elif line.startswith("````markdown"):
            block = []
        elif line.startswith("## "):
            heading = line[3:].strip()
    return found


VALID_ADR = templates()["ADR"].replace("status: proposed", "status: accepted")


class DocsFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)
        (self.root / "docs").mkdir()

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def write_all_kinds(self) -> None:
        for name, rel in TEMPLATE_PATHS.items():
            self.write(rel, templates()[name])
        check_docs.check(self.root, write=True)

    def rules(self) -> list[str]:
        return [v.rule for v in check_docs.check(self.root)[1]]

    def run_main(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            try:
                code = check_docs.main([str(self.root), *argv])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue()


class TemplateTests(DocsFixture):
    def test_templates_cover_all_nine_kinds(self) -> None:
        self.assertEqual(set(templates()), set(TEMPLATE_PATHS))
        kinds = {check_docs.classify(rel[len("docs/"):])[0].name for rel in TEMPLATE_PATHS.values()}
        self.assertEqual(kinds, {k.name for k in check_docs.KINDS})
        self.assertEqual(len(kinds), 9)

    def test_every_template_passes_at_its_path(self) -> None:
        self.write_all_kinds()
        checked, violations = check_docs.check(self.root)
        self.assertEqual(violations, [])
        self.assertEqual(checked, 9)


class FrontMatterTests(DocsFixture):
    def setUp(self) -> None:
        super().setUp()
        self.write_all_kinds()
        self.adr = self.root / "docs/decisions/0001-example.md"

    def edit(self, old: str, new: str) -> None:
        self.adr.write_text(self.adr.read_text().replace(old, new, 1))

    def test_missing_front_matter_fails(self) -> None:
        self.write("docs/reference/bare.md", "# Bare\n")
        self.assertIn("no-front-matter", self.rules())

    def test_missing_required_field_fails(self) -> None:
        self.edit("created: 2026-01-15\n", "")
        self.assertIn("missing-field", self.rules())

    def test_unclosed_front_matter_fails(self) -> None:
        self.write("docs/reference/open.md", "---\nid: x\n# Open\n")
        self.assertIn("front-matter-syntax", self.rules())

    def test_duplicate_key_fails(self) -> None:
        self.edit("kind: adr\n", "kind: adr\nkind: adr\n")
        self.assertIn("front-matter-syntax", self.rules())

    def test_bad_status_fails(self) -> None:
        self.edit("status: proposed", "status: done")
        self.assertIn("bad-status", self.rules())

    def test_kind_extra_status_passes(self) -> None:
        self.edit("status: proposed", "status: rejected")
        check_docs.check(self.root, write=True)
        self.assertEqual(self.rules(), [])

    def test_kind_mismatch_fails(self) -> None:
        self.edit("kind: adr", "kind: spec")
        self.assertIn("kind-mismatch", self.rules())

    def test_bad_date_format_fails(self) -> None:
        self.edit("created: 2026-01-15", "created: 15/01/2026")
        self.assertIn("bad-date", self.rules())

    def test_impossible_date_fails(self) -> None:
        self.edit("updated: 2026-01-15", "updated: 2026-02-30")
        self.assertIn("bad-date", self.rules())

    def test_updated_before_created_fails(self) -> None:
        self.edit("updated: 2026-01-15", "updated: 2025-12-31")
        self.assertIn("bad-date", self.rules())

    def test_superseded_without_successor_fails(self) -> None:
        self.edit("status: proposed", "status: superseded")
        self.assertIn("missing-successor", self.rules())

    def test_superseded_with_successor_passes(self) -> None:
        self.edit("status: proposed", "status: superseded")
        self.edit("superseded-by: null", "superseded-by: ADR-0002")
        check_docs.check(self.root, write=True)
        self.assertEqual(self.rules(), [])

    def test_id_must_match_file_number(self) -> None:
        self.edit("id: ADR-0001", "id: ADR-0002")
        self.assertIn("id-mismatch", self.rules())

    def test_nested_mapping_is_tolerated(self) -> None:
        self.edit("supersedes: []\n", "accepted-evidence:\n  approved-by: owner\n  merged: yes\n")
        self.assertEqual(self.rules(), [])

    def test_block_list_parses(self) -> None:
        data, _ = check_docs.parse_front_matter("---\nsupersedes:\n  - ADR-0001\n  - 'ADR-0002'\n---\n")
        self.assertEqual(data["supersedes"], ["ADR-0001", "ADR-0002"])


class SectionAndPathTests(DocsFixture):
    def setUp(self) -> None:
        super().setUp()
        self.write_all_kinds()

    def test_missing_required_section_fails(self) -> None:
        pm = self.root / "docs/postmortems/2026-01-15-example.md"
        pm.write_text(pm.read_text().replace("## Root cause", "## Why"))
        self.assertIn("missing-section", self.rules())

    def test_heading_inside_code_fence_does_not_count(self) -> None:
        rb = self.root / "docs/runbooks/restore-backup.md"
        rb.write_text(rb.read_text().replace("## Cleanup", "```\n## Cleanup\n```"))
        self.assertIn("missing-section", self.rules())

    def test_spec_acceptance_criteria_must_list_items(self) -> None:
        spec = self.root / "docs/specs/0001-example.md"
        text = spec.read_text()
        spec.write_text(text[: text.index("## Acceptance criteria")] + "## Acceptance criteria\n\nTBD.\n")
        self.assertIn("empty-acceptance-criteria", self.rules())

    def test_dated_spec_name_passes(self) -> None:
        spec = self.root / "docs/specs/0001-example.md"
        text = spec.read_text().replace("id: SPEC-0001", "id: SPEC-2026-01-example")
        spec.unlink()
        self.write("docs/specs/2026-01-example.md", text)
        self.assertEqual(self.rules(), [])

    def test_spec_name_with_bad_month_or_full_date_fails(self) -> None:
        spec = (self.root / "docs/specs/0001-example.md").read_text()
        self.write("docs/specs/2026-13-example.md", spec)
        self.write("docs/specs/2026-01-15-example.md", spec)
        self.assertEqual(self.rules().count("bad-path"), 2)

    def test_postmortem_with_impossible_date_fails(self) -> None:
        pm = (self.root / "docs/postmortems/2026-01-15-example.md").read_text()
        self.write("docs/postmortems/2026-02-30-example.md", pm)
        self.assertIn("bad-path", self.rules())

    def test_nested_file_in_kind_folder_fails(self) -> None:
        self.write("docs/decisions/archive/0002-old.md", VALID_ADR)
        self.assertIn("bad-path", self.rules())

    def test_mixed_id_prefixes_in_one_kind_fail(self) -> None:
        adr = (self.root / "docs/decisions/0001-example.md").read_text()
        self.write("docs/decisions/0002-other.md", adr.replace("ADR-0001", "SPEC-0002"))
        check_docs.check(self.root, write=True)
        self.assertIn("id-prefix", self.rules())

    def test_other_prefix_used_consistently_passes(self) -> None:
        adr = self.root / "docs/decisions/0001-example.md"
        adr.write_text(adr.read_text().replace("ADR-0001", "D-0001"))
        check_docs.check(self.root, write=True)
        self.assertEqual(self.rules(), [])

    def test_misnamed_file_in_kind_folder_fails(self) -> None:
        self.write("docs/decisions/use-postgres.md", VALID_ADR)
        self.assertIn("bad-path", self.rules())

    def test_files_outside_kind_paths_are_not_kind_checked(self) -> None:
        self.write("docs/notes/scratch.md", "# No front matter here\n")
        self.write("docs/runbooks/README.md", "# Runbooks\n")
        self.assertEqual(self.rules(), [])


class LinkTests(DocsFixture):
    def test_broken_relative_link_fails(self) -> None:
        self.write("docs/README.md", "See [the guide](reference/missing.md).\n")
        self.assertIn("broken-link", self.rules())

    def test_broken_reference_style_link_fails(self) -> None:
        self.write("docs/README.md", "See [guide].\n\n[guide]: ./gone.md\n")
        self.assertIn("broken-link", self.rules())

    def test_resolving_and_external_links_pass(self) -> None:
        self.write("docs/other.md", "# Other\n")
        self.write("README.md", "# Root\n")
        self.write(
            "docs/README.md",
            "[a](other.md#part) [b](/README.md) [c](https://example.com/x.md) "
            "[d](#local) [e](mailto:someone@example.com)\n",
        )
        self.assertEqual(self.rules(), [])

    def test_links_in_code_are_ignored(self) -> None:
        self.write("docs/README.md", "`[x](nope.md)`\n\n```\n[y](nope.md)\n```\n")
        self.assertEqual(self.rules(), [])


class IndexTests(DocsFixture):
    def test_missing_index_fails(self) -> None:
        self.write("docs/decisions/0001-example.md", VALID_ADR)
        self.assertIn("index-missing", self.rules())

    def test_write_index_then_passes_and_keeps_prose(self) -> None:
        self.write("docs/decisions/0001-example.md", VALID_ADR)
        self.write("docs/decisions/README.md", "# Decisions\n\nWhy we keep these.\n")
        check_docs.check(self.root, write=True)
        self.assertEqual(self.rules(), [])
        readme = (self.root / "docs/decisions/README.md").read_text()
        self.assertIn("Why we keep these.", readme)
        self.assertIn("| [ADR-0001](0001-example.md) |", readme)

    def test_stale_index_fails(self) -> None:
        adr = self.write("docs/decisions/0001-example.md", VALID_ADR)
        check_docs.check(self.root, write=True)
        adr.write_text(VALID_ADR.replace("status: accepted", "status: rejected"))
        self.assertIn("index-stale", self.rules())


class CliTests(DocsFixture):
    def test_exit_zero_when_clean(self) -> None:
        self.write_all_kinds()
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("9 documents checked, 0 violations", out)

    def test_exit_one_on_violations(self) -> None:
        self.write("docs/reference/bare.md", "# Bare\n")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("docs/reference/bare.md:1: no-front-matter", out)

    def test_report_only_exits_zero(self) -> None:
        self.write("docs/reference/bare.md", "# Bare\n")
        code, out = self.run_main("--report-only")
        self.assertEqual(code, 0)
        self.assertIn("no-front-matter", out)

    def test_json_output(self) -> None:
        self.write("docs/reference/bare.md", "# Bare\n")
        code, out = self.run_main("--json")
        report = json.loads(out)
        self.assertEqual(code, 1)
        self.assertFalse(report["ok"])
        self.assertEqual(report["violations"][0]["rule"], "no-front-matter")

    def test_missing_docs_dir_is_usage_error(self) -> None:
        code, _ = self.run_main("--docs-dir", "nope")
        self.assertEqual(code, 2)

    def test_unknown_flag_is_usage_error(self) -> None:
        code, _ = self.run_main("--bogus")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
