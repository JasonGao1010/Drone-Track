import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ClaimConsistencyTests(unittest.TestCase):
    def read_text(self, relative_path: str) -> str:
        return (ROOT / relative_path).read_text(encoding="utf-8")

    def test_manuscripts_withdraw_historical_performance_claims(self):
        expectations = {
            "paper/IEEE_JOURNAL_ENGLISH.tex": (
                "Historical exploratory artifact---performance claims withdrawn.",
                "must not be cited as formal results",
            ),
            "paper/REPORT_XELATEX.tex": (
                "历史探索性文稿——性能结论已撤回。",
                "不得作为正式结果引用",
            ),
        }
        for relative_path, phrases in expectations.items():
            text = self.read_text(relative_path)
            for phrase in phrases:
                self.assertIn(phrase, text, relative_path)

    def test_readme_withdraws_strict_test_and_r034_superiority_claims(self):
        text = self.read_text("README.md")
        self.assertIn("The previous claim that R034 is the strongest clean route is withdrawn", text)
        self.assertIn("false-positive rate is unavailable rather than zero", text)
        self.assertIn("not reportable held-out test results", text)

    def test_current_manuscripts_do_not_revert_r010_to_333_fragments(self):
        expectations = {
            "paper/IEEE_JOURNAL_ENGLISH.tex": re.compile(
                r"Score-filtered clean-split reference \(\\route\{R010\}\).*?0\.858 & 8\.00 & 8 \\\\",
                re.S,
            ),
            "paper/REPORT_XELATEX.tex": re.compile(
                r"\\route\{R010\} & 0\.902 & 0\.858 & 8\.00 & 8 \\\\"
            ),
        }
        stale_pattern = re.compile(r"R010[\s\S]{0,200}?3\.33")
        for relative_path, corrected_pattern in expectations.items():
            text = self.read_text(relative_path)
            self.assertNotRegex(text, stale_pattern, relative_path)
            self.assertRegex(text, corrected_pattern, relative_path)

    def test_current_artifacts_do_not_reintroduce_obsolete_global_r023b_phrase(self):
        stale_phrase = "1 fragment per GT track"
        for relative_path in (
            "paper/REPORT_XELATEX.tex",
            "paper/IEEE_JOURNAL_ENGLISH.tex",
            "refine-logs/PIPELINE_SUMMARY.md",
        ):
            text = self.read_text(relative_path)
            self.assertNotIn(stale_phrase, text, relative_path)

    def test_pipeline_summary_marks_markdown_exports_as_legacy(self):
        text = self.read_text("refine-logs/PIPELINE_SUMMARY.md")
        self.assertIn("not the preferred submission artifact", text)
        self.assertIn("legacy", text)

    def test_current_artifacts_do_not_overstate_no_target_scope(self):
        stale_phrases = (
            "zero no-target false alarms",
            "零无目标误报",
            "无目标 FPR 为零",
        )
        for relative_path in (
            "paper/REPORT_XELATEX.tex",
            "paper/IEEE_JOURNAL_ENGLISH.tex",
        ):
            text = self.read_text(relative_path)
            for phrase in stale_phrases:
                self.assertNotIn(phrase, text, f"{relative_path}: {phrase}")

    def test_pipeline_summary_does_not_advertise_retired_paper_artifacts(self):
        text = self.read_text("refine-logs/PIPELINE_SUMMARY.md")
        retired_paths = (
            "paper/REPORT_DRAFT.md",
            "paper/REPORT_FINAL.md",
            "paper/REPORT_FINAL.tex",
            "paper/REPORT_FINAL.pdf",
            "paper/CLAIM_AUDIT_20260420.md",
        )
        for relative_path in retired_paths:
            self.assertNotIn(relative_path, text, relative_path)
        self.assertIn("paper/IEEE_JOURNAL_ENGLISH.tex", text)
        self.assertIn("paper/REPORT_XELATEX.tex", text)

    def test_active_manuscripts_do_not_reference_retired_claim_audit(self):
        for relative_path in (
            "paper/IEEE_JOURNAL_ENGLISH.tex",
            "paper/REPORT_XELATEX.tex",
        ):
            text = self.read_text(relative_path)
            self.assertNotIn("paper/CLAIM_AUDIT_20260420.md", text, relative_path)

    def test_active_manuscripts_reference_existing_graphics(self):
        include_pattern = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
        search_paths = {
            "paper/IEEE_JOURNAL_ENGLISH.tex": (
                ROOT / "paper",
                ROOT / "paper" / "figures",
                ROOT / "experiments" / "exp-20260419-r013-qualitative-packaging",
            ),
            "paper/REPORT_XELATEX.tex": (
                ROOT / "paper",
                ROOT / "experiments" / "exp-20260419-r013-qualitative-packaging",
            ),
        }
        for relative_path, directories in search_paths.items():
            text = self.read_text(relative_path)
            for graphic_name in include_pattern.findall(text):
                self.assertTrue(
                    any((directory / graphic_name).exists() for directory in directories),
                    f"{relative_path}: missing graphic asset {graphic_name}",
                )

    def test_paper_directory_keeps_only_the_active_manuscript_pair(self):
        removed_paths = (
            "paper/REPORT_DRAFT.md",
            "paper/REPORT_FINAL.md",
            "paper/REPORT_FINAL.tex",
            "paper/REPORT_FINAL.pdf",
            "paper/CLAIM_AUDIT_20260420.md",
        )
        for relative_path in removed_paths:
            self.assertFalse((ROOT / relative_path).exists(), relative_path)


if __name__ == "__main__":
    unittest.main()
