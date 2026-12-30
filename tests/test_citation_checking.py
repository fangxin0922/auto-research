"""Offline tests with synthetic records only. Run from the repository root."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import citation_audit as audit
from scripts import pubmed_records as pubmed


class WorksheetTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        folder = Path(self.tmp.name)
        inventory = folder / "pairs.csv"
        inventory.write_text(
            'id,location,reference,claim,reported_numbers\n'
            'A,Intro,"Example A, 2020","There were 25 cases, all incident",25\n'
            'B,Discussion,"Example A, 2020",The study established causation,na\n',
            encoding="utf-8")
        self.pairs = audit.inventory(inventory)
        self.sheet = folder / "checks.csv"
        audit.prepare(self.pairs, self.sheet)
        self.rows = list(audit.read(self.sheet, audit.CHECKS))
        for row in self.rows:
            row.update(identity="match", access="abstract", source="https://example.org/article",
                       locator="Abstract, Results", notices="none_found", date="2025-01-01")
            if row["id"] == "A":
                row.update(numbers="match", observed="25", support="partial",
                           evidence="Count matches. Incidence is unspecified.")
            else:
                row.update(support="unverified", evidence="Study design is missing.")

    def test_repeated_work_has_separate_checks_and_no_overwrite(self):
        self.assertEqual(len(self.rows), 6)
        self.assertEqual(audit.validate(self.pairs, self.rows), [])
        with self.assertRaises(FileExistsError):
            audit.prepare(self.pairs, self.sheet)

    def test_missing_repeated_reordered_or_omitted_pair(self):
        a, b, c = self.rows[:3]
        for subset in ([a, c], [a, b, b, c], [b, a, c], []):
            with self.subTest(stages=[r["stage"] for r in subset]):
                self.assertTrue(audit.validate(self.pairs, subset + self.rows[3:]))

    def test_content_requires_the_intended_work_and_direct_evidence(self):
        for change in [dict(access="metadata"), dict(identity="wrong_work"),
                       dict(access="not_found"), dict(observed=""), dict(claim="Changed"),
                       dict(numbers="na"), dict(support="unsupported"), dict(locator="")]:
            with self.subTest(change=change):
                rows = [dict(self.rows[0], **change)] + self.rows[1:]
                self.assertTrue(audit.validate(self.pairs, rows))

    def test_blocked_access_is_recorded_without_verdict(self):
        self.rows[2].update(access="unavailable", identity="unverified", support="unverified",
                            numbers="unverified", observed="", locator="Access blocked",
                            notices="unchecked", evidence="Publisher unavailable")
        self.assertEqual(audit.validate(self.pairs, self.rows), [])


class PubMedTest(unittest.TestCase):
    def test_identifiers_inline_text_notices_and_missing_records(self):
        xml = b"""<PubmedArticleSet><PubmedArticle><MedlineCitation>
        <PMID>7</PMID><Article><ArticleTitle>Example <i>study</i></ArticleTitle>
        <Abstract><AbstractText Label="RESULTS">25 <b>cases</b>.</AbstractText></Abstract>
        </Article><CommentsCorrectionsList><CommentsCorrections RefType="ErratumIn">
        <PMID>8</PMID></CommentsCorrections></CommentsCorrectionsList>
        </MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="doi">10.0000/example</ArticleId>
        </ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"""
        result = pubmed.collect(["6", "7"], lambda ids: xml)
        self.assertEqual(result["missing_pmids"], ["6"])
        record = result["records"][0]
        self.assertEqual(record["title"], "Example study")
        self.assertEqual(record["abstract"], [{"label": "RESULTS", "text": "25 cases."}])
        self.assertEqual(record["identifiers"]["doi"], "10.0000/example")
        self.assertEqual(record["linked_records"], [{"type": "ErratumIn", "PMID": "8"}])

    def test_unexpected_response_is_an_error(self):
        result = pubmed.collect(["42"], lambda ids: b"<html>Access denied</html>")
        self.assertTrue(result["errors"])
        self.assertEqual(result["records"], [])
        self.assertEqual(result["missing_pmids"], ["42"])


if __name__ == "__main__":
    unittest.main()
