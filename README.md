# AuroraStay Policy Q&A

Dockerized retrieval-augmented Q&A over the four AuroraStay policy PDFs. The backend extracts policy text, builds a FAISS vector index, retrieves relevant passages, and sends those passages to an OpenAI-compatible chat model. The Streamlit page lets staff ask questions and inspect supporting passages.

## Run with Docker Compose

1. Install and start Docker Desktop.
2. Copy `.env.example` to `.env` and set `OPENAI_API_KEY` (and `OPENAI_API_BASE` if using a compatible provider).
3. From this directory, run `docker compose up --build`.
4. Open <http://localhost:8501>. The API health endpoint is <http://localhost:7860/health>.

The first backend build downloads the embedding model and creates the vector index, so it can take a while and needs network access. The finished image includes the index. Keep `.env` private and do not upload API keys to GitHub.

## API

- `GET /health` reports status and indexed vector count.
- `POST /v1/relevant_chunks` with `{"query":"What is the pet fee?","k":3}` returns passages.
- `POST /v1/answer` returns a grounded answer.
- `POST /v1/answer_with_relevant_chunks` returns the answer and passages.

The PDFs are read from `Datasets/Dataset/Data` during the Docker build. Rebuild the backend image after changing those documents.
