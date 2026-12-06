import os

import requests
import streamlit as st

API_URL = os.getenv("BACKEND_URL", "http://localhost:7860").rstrip("/")

st.set_page_config(page_title="AuroraStay Policy Q&A", page_icon="🏨", layout="centered")
st.title("🏨 AuroraStay Policy Q&A")
st.caption("Ask a question about AuroraStay's booking and property policies.")

with st.sidebar:
    k = st.slider("Policy passages to retrieve", 1, 10, 3)
    temperature = st.slider("Answer creativity", 0.0, 1.0, 0.0, 0.1)
    max_tokens = st.slider("Answer length", 64, 1024, 512, 64)
    show_sources = st.checkbox("Show supporting passages", True)

question = st.text_input("Your question", placeholder="What is the pet fee?")
if st.button("Ask", type="primary", disabled=not question.strip()):
    endpoint = "/v1/answer_with_relevant_chunks" if show_sources else "/v1/answer"
    payload = {"query": question, "k": k, "temperature": temperature, "max_tokens": max_tokens}
    try:
        with st.spinner("Looking through the policy documents…"):
            response = requests.post(f"{API_URL}{endpoint}", json=payload, timeout=180)
        if response.ok:
            result = response.json()
            st.subheader("Answer")
            st.write(result["answer"])
            if show_sources:
                st.subheader("Supporting passages")
                for i, chunk in enumerate(result.get("relevant_chunks", []), start=1):
                    with st.expander(f"Passage {i}"):
                        st.write(chunk)
        else:
            st.error(response.json().get("error", f"Backend returned HTTP {response.status_code}."))
    except requests.RequestException as exc:
        st.error(f"Could not reach the backend at {API_URL}: {exc}")
