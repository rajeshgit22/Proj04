import os
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

data_dir = Path(os.getenv("POLICY_DATA_DIR", "data/policies"))
pdfs = sorted(data_dir.glob("*.pdf"))
if not pdfs:
    raise SystemExit(f"No policy PDFs found in {data_dir}")

documents = []
for pdf in pdfs:
    documents.extend(PyPDFLoader(str(pdf)).load())
splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
chunks = splitter.split_documents(documents)
if not chunks:
    raise SystemExit("The policy PDFs did not produce any text chunks")

embeddings = HuggingFaceEmbeddings(
    model_name=os.getenv("EMBED_MODEL", "HarishMaths/Hotel-Policy-Embedding"),
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True},
)
index_path = Path(os.getenv("FAISS_INDEX_PATH", "faiss_index"))
index_path.parent.mkdir(parents=True, exist_ok=True)
FAISS.from_documents(chunks, embeddings).save_local(str(index_path))
print(f"Built FAISS index with {len(chunks)} chunks from {len(pdfs)} policy PDFs")
