import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app
from rag.legal_guides import GUIDES


class ConsultTests(unittest.TestCase):
    def test_starter_guides_answer_without_generating_or_retrieving(self):
        with TestClient(app) as api, patch("rag.retriever.retrieve") as retrieve, patch(
            "rag.generator.generate_answer"
        ) as generate:
            for guide in GUIDES:
                with self.subTest(question=guide.questions[0]):
                    response = api.post("/chat", json={"query": guide.questions[0]})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json()["answer"], guide.answer)
                    self.assertEqual(response.json()["sources"][0]["url"], guide.url)
            retrieve.assert_not_called()
            generate.assert_not_called()

    def test_general_queries_include_official_evidence_and_only_return_cited_sources(self):
        with TestClient(app) as api, patch(
            "rag.retriever.retrieve", return_value=["Indexed Q&A."]
        ), patch("rag.generator.generate_answer", return_value="See [S1].") as generate:
            response = api.post("/chat", json={"query": "Can I get an RTI reply sooner?"})
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data["answer"], "See [S1].")
            self.assertEqual(len(data["sources"]), 1)
            self.assertIn("indiacode.nic.in", data["sources"][0]["url"])
            self.assertIn("Indexed Q&A.", generate.call_args.args[1][1])

    def test_unsupported_or_invalid_input(self):
        with TestClient(app) as api, patch(
            "rag.retriever.retrieve", return_value=["Indexed Q&A."]
        ), patch("rag.generator.generate_answer", return_value="An invented answer [S9]."):
            response = api.post("/chat", json={"query": "What is an ordinary contract?"})
            self.assertIn("couldn't find enough support", response.json()["answer"])
            self.assertEqual(response.json()["sources"], [])
            self.assertEqual(api.post("/chat", json={"query": "  "}).status_code, 422)

    def test_keyword_fallback_uses_checked_in_index(self):
        from rag.retriever import retrieve

        with patch("rag.retriever.encode_text", side_effect=ImportError):
            with self.assertLogs("rag.retriever", "WARNING"):
                matches = retrieve("Kesavananda Bharati basic structure")
        self.assertTrue(any("kesavananda" in match.casefold() for match in matches))
