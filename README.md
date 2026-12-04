# VidhikAI

VidhikAI provides Indian legal Q&A and private question answering over uploaded PDFs.

## Run locally

In the backend directory, install the dependencies and start the API.

```sh
cd backend
python -m pip install -r requirements.txt
python app.py
```

Set `GEMINI_API_KEY` in the backend environment or its `.env` file before asking questions. The API listens on port 8080 by default. The first request for each workflow loads its embedding model.

In a second terminal, start the frontend.

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 and create a new account. Browser-only accounts from the old version do not carry over. Email verification and password recovery require a separate delivery service and are currently unavailable.

## Private PDF demo

1. Sign in and upload a text-based PDF. You can upload more than one and choose which to query.
2. Ask a question, then use the answer's source IDs to inspect retrieved excerpts and open the original PDF at the cited page.
3. Use a second account to upload a different PDF. Its document list shows only its own uploads.

Retrieved PDF excerpts are sent to Gemini for generation. PDF ownership, sessions, original files, and embeddings are stored in SQLite. Keep `VIDHIKAI_DB_PATH` on a persistent volume when deploying. This storage configuration is intended for one deployment instance. Use HTTPS and configure `VIDHIKAI_ALLOWED_ORIGINS` as a comma-separated list of frontend origins. Set the frontend's `VITE_API_BASE_URL` to the backend origin at build time.

The checked-in legal index uses MiniLM. Private PDF retrieval uses BGE. Each document records the embedding model used to index it.

## Test document access

From the backend directory, install `httpx` if needed and run:

```sh
python -m unittest discover -s tests
```

The tests exercise FastAPI, SQLite, account sessions, and PDF parsing with deterministic stand-ins for embeddings and Gemini.
