import streamlit as st
from rag import ask, MIN_SCORE
from search_mongo import search
from db import get_collection

st.set_page_config(page_title="VTU StudyBuddy")
st.title("VTU StudyBuddy")
st.caption("Ask questions about your notes. Answers come only from your documents, with sources.")


@st.cache_data(ttl=60)
def indexed_docs():
    col = get_collection()
    return {s: col.count_documents({"source": s}) for s in col.distinct("source")}


with st.sidebar:
    st.header("Indexed documents")
    docs = indexed_docs()
    if docs:
        for name, n in docs.items():
            st.write(f"{name} ({n} chunks)")
    else:
        st.warning("No documents found in the database.")
    st.caption(f"Refusal threshold: {MIN_SCORE}")

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message("user"):
        st.write(item["question"])
    with st.chat_message("assistant"):
        st.write(item["answer"])
        st.caption(f"Best retrieval score: {item['best']:.2f}")
        if item["cites"]:
            with st.expander("Sources"):
                for i, src, p1, p2 in item["cites"]:
                    st.markdown(f"**Source {i}**: {src}, pages {p1}-{p2}")
                    if i - 1 < len(item["results"]):
                        st.write(item["results"][i - 1][1]["text"])

question = st.chat_input("Ask a question about your notes...")
if question:
    with st.spinner("Searching your notes and asking Gemini..."):
        answer, cites, best = ask(question)
        results = search(question, top_k=6)
    st.session_state.history.append({
        "question": question, "answer": answer,
        "cites": cites, "best": best, "results": results,
    })
    st.rerun()
    