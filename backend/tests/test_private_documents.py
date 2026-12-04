import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fitz
import numpy as np
from fastapi.testclient import TestClient

from app import app


def pdf_with_text(text):
    with fitz.open() as document:
        document.new_page().insert_text((72, 72), text)
        return document.tobytes()


class PrivateDocumentTests(unittest.TestCase):
    def test_two_accounts_have_separate_documents_and_page_sources(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            TestClient(app) as api,
            patch("storage.DATABASE", Path(directory) / "test.sqlite3"),
            patch("routes.documents.encode_text", side_effect=lambda texts: np.ones((len(texts), 4))),
            patch("routes.documents.generate_answer", return_value="Answer supported by [S1].") as generate,
        ):
            users = []
            for email in ("first@example.com", "second@example.com"):
                credentials = {"email": email, "password": "test-password-long"}
                self.assertEqual(api.post("/auth/signup", json=credentials).status_code, 201)
                sign_in = api.post("/auth/signin", json=credentials)
                self.assertEqual(sign_in.status_code, 200)
                users.append({"Authorization": f"Bearer {sign_in.json()['token']}"})
            self.assertEqual(api.get("/documents").status_code, 401)

            documents = []
            for headers, text in zip(users, ("First judgment.", "Second judgment.")):
                response = api.post("/upload", headers=headers, files={
                    "file": ("judgment.pdf", pdf_with_text(text), "application/pdf"),
                })
                self.assertEqual(response.status_code, 201)
                documents.append(response.json())
            first, second = users
            document, other_document = documents
            path = f"/documents/{document['id']}"
            question = {"query": "What does this judgment say?"}

            self.assertEqual(api.get("/documents", headers=first).json(), [document])
            self.assertEqual(api.get("/documents", headers=second).json(), [other_document])
            another = api.post("/upload", headers=first, files={
                "file": ("another.pdf", pdf_with_text("Another judgment."), "application/pdf"),
            })
            self.assertEqual(another.status_code, 201)
            self.assertEqual(api.get("/documents", headers=first).json(), [another.json(), document])
            self.assertEqual(api.get(f"{path}/pdf", headers=second).status_code, 404)
            self.assertEqual(api.post(f"{path}/query", headers=second, json=question).status_code, 404)
            self.assertEqual(api.delete(path, headers=second).status_code, 404)
            generate.assert_not_called()

            result = api.post(f"{path}/query", headers=first, json=question)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["sources"], [{
                "id": "S1", "filename": "judgment.pdf", "page": 1, "text": "First judgment.",
            }])
            generate.assert_called_once_with(question["query"], ["[S1] Page 1\nFirst judgment."], document=True)
            self.assertEqual(api.get(f"{path}/pdf", headers=first).status_code, 200)
            self.assertEqual(api.delete(path, headers=first).status_code, 204)
            self.assertEqual(api.get("/documents", headers=first).json(), [another.json()])
            self.assertEqual(api.post("/auth/logout", headers=first).status_code, 204)
            self.assertEqual(api.get("/documents", headers=first).status_code, 401)

    def test_invalid_pdf_is_rejected(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            TestClient(app) as api,
            patch("storage.DATABASE", Path(directory) / "test.sqlite3"),
            patch("routes.documents.encode_text") as embed,
        ):
            credentials = {"email": "user@example.com", "password": "test-password-long"}
            api.post("/auth/signup", json=credentials)
            token = api.post("/auth/signin", json=credentials).json()["token"]
            result = api.post("/upload", headers={"Authorization": f"Bearer {token}"}, files={
                "file": ("invalid.pdf", b"not a PDF", "application/pdf"),
            })
            self.assertEqual(result.status_code, 422)
            embed.assert_not_called()
