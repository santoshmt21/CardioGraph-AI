import json
import unittest

from agent.answer import CardioGraphAgent


class StructuredAnswerTests(unittest.TestCase):

    def setUp(self):
        self.agent = CardioGraphAgent.__new__(CardioGraphAgent)
        self.sources = [
            {"id": "S1"},
            {"id": "S2"}
        ]

    def test_formats_valid_paragraphs_with_citations(self):
        content = json.dumps({
            "paragraphs": [
                {
                    "text": "Supported explanation.",
                    "source_ids": ["S1", "S2"]
                }
            ],
            "insufficient_evidence": False
        })

        answer, valid = self.agent.parse_structured_answer(
            content,
            self.sources
        )

        self.assertTrue(valid)
        self.assertEqual(
            "Supported explanation. [S1] [S2]",
            answer
        )
        self.assertTrue(
            self.agent.validate_citations(answer, self.sources)["valid"]
        )

    def test_rejects_unknown_source_ids(self):
        content = json.dumps({
            "paragraphs": [
                {
                    "text": "Unsupported explanation.",
                    "source_ids": ["S3"]
                }
            ],
            "insufficient_evidence": False
        })

        self.assertEqual(
            ("", False),
            self.agent.parse_structured_answer(
                content,
                self.sources
            )
        )

    def test_rejects_paragraph_without_sources(self):
        content = json.dumps({
            "paragraphs": [
                {
                    "text": "Uncited explanation.",
                    "source_ids": []
                }
            ],
            "insufficient_evidence": False
        })

        self.assertEqual(
            ("", False),
            self.agent.parse_structured_answer(
                content,
                self.sources
            )
        )

    def test_rejects_inline_citation_markers(self):
        content = json.dumps({
            "paragraphs": [
                {
                    "text": "Explanation [S1].",
                    "source_ids": ["S1"]
                }
            ],
            "insufficient_evidence": False
        })

        self.assertEqual(
            ("", False),
            self.agent.parse_structured_answer(
                content,
                self.sources
            )
        )

    def test_rejects_insufficient_evidence_response(self):
        content = json.dumps({
            "paragraphs": [],
            "insufficient_evidence": True
        })

        self.assertEqual(
            ("", False),
            self.agent.parse_structured_answer(
                content,
                self.sources
            )
        )


if __name__ == "__main__":
    unittest.main()
