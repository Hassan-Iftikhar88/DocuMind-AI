from pathlib import Path
import streamlit as st
from vector_store import build_index
from rag_pipeline import answer_question
from memory import Memory

DOCS = Path("data/raw_documents")
DOCS.mkdir(parents=True, exist_ok=True)

st.title("DocuMind AI")
if "memory" not in st.session_state:
    st.session_state.memory = Memory()
memory = st.session_state.memory

with st.sidebar:
    files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
    if st.button("Process Documents"):
        for f in files or []:
            (DOCS / Path(f.name).name).write_bytes(f.getvalue())
        with st.spinner("Indexing..."):
            build_index(500, 100)
            build_index(1000, 150)
        st.success("Documents indexed")

    names = sorted(p.name for p in DOCS.glob("*.pdf"))
    st.write("**Documents:**", ", ".join(names))
    choice = st.selectbox("Search in", ["All documents"] + names)
    setting = st.radio("Configuration", ["500 chars, Top-3", "1000 chars, Top-5"])
    if st.button("Clear History"):
        memory.clear()

size, top_k = (500, 3) if setting.startswith("500") else (1000, 5)

def show(item):
    result = item["result"]
    st.chat_message("user").write(item["question"])
    with st.chat_message("assistant"):
        st.write(result["answer"])
        if result["sources"]:
            st.caption("Sources" if result["cited"] else "Retrieved passages (model cited none)")
            for s in result["sources"]:
                st.markdown(f"**{s['document']}, page {s['page']}**")
                st.text(s["text"])
        with st.expander("All retrieved chunks"):
            for r in result["retrieved"]:
                st.write(f"{r['document']} | page {r['page']} | score {r['score']:.2f}")
                st.text(r["text"])

for item in memory.history:
    show(item)

question = st.chat_input("Ask a question about your documents")
if question:
    full_question = memory.make_question(question)
    document = None if choice == "All documents" else choice
    with st.spinner("Searching and answering (this can take a few minutes)..."):
        result = answer_question(full_question, size, top_k, document)
    memory.add(question, result)
    show(memory.history[-1])