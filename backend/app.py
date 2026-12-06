import os
from pathlib import Path

from flask import Flask, jsonify, request
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI

EMBED_MODEL = os.getenv("EMBED_MODEL", "HarishMaths/Hotel-Policy-Embedding")
INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "faiss_index")

app = Flask(__name__)
embeddings = HuggingFaceEmbeddings(
    model_name=EMBED_MODEL,
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True},
)
index_file = Path(INDEX_PATH) / "index.faiss"
if not index_file.exists():
    raise RuntimeError(f"FAISS index not found at {INDEX_PATH}; build the backend image first.")
vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)


def retrieve(query: str, k: int) -> list[str]:
    return [
        f"Content:\n{doc.page_content}\n\nSource: {doc.metadata.get('source', 'unknown')}"
        for doc in vectorstore.similarity_search(query, k=k)
    ]


def answer_query(data: dict, include_chunks: bool):
    query = str(data.get("query", "")).strip()
    if not query:
        return jsonify({"error": "A non-empty 'query' is required."}), 400

    k = max(1, min(int(data.get("k", 3)), 10))
    chunks = retrieve(query, k)
    if not chunks:
        return jsonify({"error": "No policy passages were retrieved."}), 404
    if not os.getenv("OPENAI_API_KEY"):
        return jsonify({"error": "OPENAI_API_KEY is not configured."}), 503

    model_args = {
        "model": data.get("model_name", os.getenv("OPENAI_MODEL", "gpt-4o-mini")),
        "temperature": float(data.get("temperature", 0.0)),
        "max_tokens": int(data.get("max_tokens", 512)),
        "api_key": os.environ["OPENAI_API_KEY"],
    }
    base_url = os.getenv("OPENAI_API_BASE")
    if base_url:
        model_args["base_url"] = base_url
    model = ChatOpenAI(**model_args)
    prompt = f"""You answer questions about AuroraStay hotel policies.
Use only the policy passages below. Do not guess or use outside knowledge.
Include relevant conditions and exceptions. If the passages do not answer the
question, say: \"The available policy documents do not contain enough information to answer this question.\"
Keep the answer concise and mention the source document when useful.

Question: {query}

Policy passages:
{chr(10).join(chunks)}
"""
    answer = model.invoke(prompt).content
    result = {"query": query, "answer": answer}
    if include_chunks:
        result.update({"k": k, "relevant_chunks": chunks})
    return jsonify(result)


@app.get("/")
def home():
    return "AuroraStay policy Q&A API"


@app.get("/health")
def health():
    return jsonify({"status": "ok", "vectors": vectorstore.index.ntotal})


@app.post("/v1/relevant_chunks")
def relevant_chunks():
    data = request.get_json(silent=True) or {}
    query = str(data.get("query", "")).strip()
    if not query:
        return jsonify({"error": "A non-empty 'query' is required."}), 400
    k = max(1, min(int(data.get("k", 3)), 10))
    return jsonify({"query": query, "k": k, "relevant_chunks": retrieve(query, k)})


@app.post("/v1/answer")
def answer_only():
    return answer_query(request.get_json(silent=True) or {}, False)


@app.post("/v1/answer_with_relevant_chunks")
def answer_with_chunks():
    return answer_query(request.get_json(silent=True) or {}, True)
