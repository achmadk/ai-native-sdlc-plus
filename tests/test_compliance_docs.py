"""Offline checks for conservative compliance mapping documentation."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    ROOT / "docs" / "compliance" / "CRA.md",
    ROOT / "docs" / "compliance" / "EU-AI-ACT.md",
    ROOT / "docs" / "compliance" / "NIST-AI-RMF.md",
    ROOT / "docs" / "compliance" / "SOC2-TYPE2.md",
]
FORBIDDEN = [
    r"suite\s+satisfies",
    r"restores\s+auditor-verifiable",
    r"signed\s+spec\s+amendment",
    r"bot\s+cannot\s+approve",
    r"maps\s+directly\s+to\s+compliance\s+obligations",
    r"mandatory\s+human\s+approval\s+and\s+fail-closed\s+escalation",
]


class ComplianceDocsContract(unittest.TestCase):
    def test_both_essential_markers_are_present(self):
        for page in PAGES:
            with self.subTest(page=page.name):
                text = page.read_text(encoding="utf-8")
                self.assertIn("Mapping aid only", text, "each page must state it is a mapping aid")
                self.assertRegex(text, r"(?i)human legal review[^\n]*pending|pending[^\n]*human legal review",
                                 "each page must state human legal review is pending")
                self.assertRegex(text, r"(?i)retrieved:\s*\d{4}-\d{2}-\d{2}",
                                 "each page must carry a retrieval date")
                self.assertRegex(text, r"Primary sources?:\s*\n?(?:[-*]\s*)?\[[^\]]+\]\(https://[^)]+\)",
                                 "each page must cite at least one primary source link")

    def test_forbidden_overclaims_are_absent(self):
        for page in PAGES:
            text = page.read_text(encoding="utf-8")
            for pattern in FORBIDDEN:
                with self.subTest(page=page.name, pattern=pattern):
                    self.assertIsNone(re.search(pattern, text, re.I),
                                      "forbidden compliance overclaim in %s" % page.name)

    def test_autonomy_policy_remains_the_controlling_position(self):
        skill = (ROOT / "skills" / "autonomy-policy" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Regulated use is unsupported today", skill)
        for page in PAGES:
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertRegex(text, r"skills/autonomy-policy/SKILL\.md|autonomy-policy",
                                 "page must reference the controlling autonomy policy")


if __name__ == "__main__":
    unittest.main()
