from sentence_transformers import SentenceTransformer
from db import get_collection

model = SentenceTransformer("all-MiniLM-L6-v2")
col = get_collection()


def search(question, top_k=3):
    q_vec = model.encode([question], normalize_embeddings=True)[0]
    pipeline = [
        {"$vectorSearch": {
            "index": "vector_index",
            "path": "embedding",
            "queryVector": q_vec.tolist(),
            "numCandidates": 100,
            "limit": top_k,
        }},
        {"$project": {
            "_id": 0, "text": 1, "source": 1, "page": 1, "page_end": 1,
            "score": {"$meta": "vectorSearchScore"},
        }},
    ]
    return [(d["score"], d) for d in col.aggregate(pipeline)]


if __name__ == "__main__":
    while True:
        q = input("\nAsk: ")
        if q.lower() == "exit":
            break
        if not q.strip():
            continue
        for score, ch in search(q):
            print(f"\n[{score:.2f}] pages {ch['page']}-{ch['page_end']}")
            print(ch["text"][:200], "...")