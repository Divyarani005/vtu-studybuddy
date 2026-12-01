import glob
from sentence_transformers import SentenceTransformer
from ingest import build_chunks
from db import get_collection

col = get_collection()
model = SentenceTransformer("all-MiniLM-L6-v2")

for pdf in sorted(glob.glob("data/*.pdf")):
    name = pdf.replace("\\", "/")
    chunks = build_chunks(name)
    if not chunks:
        print("Skipped (no text found):", name)
        continue

    embeddings = model.encode([c["text"] for c in chunks], normalize_embeddings=True)

    col.delete_many({"source": name})
    docs = []
    for chunk, emb in zip(chunks, embeddings):
        doc = dict(chunk)
        doc["embedding"] = emb.tolist()
        docs.append(doc)
    col.insert_many(docs)
    print(f"Stored {len(docs)} chunks from {name}")