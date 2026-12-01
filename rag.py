import re
import time
from google import genai
from google.genai import errors
from search_mongo import search

client = genai.Client()
MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite"]
MIN_SCORE =  0.65
NOT_FOUND = "I could not find this in the uploaded material."
BUSY = "The AI service is busy right now. Please try again in a minute."


def build_prompt(question, results):
    context = ""
    for i, (score, ch) in enumerate(results, 1):
        context += (f"[Source {i}: {ch['source']}, pages {ch['page']}-{ch['page_end']}]\n"
                    f"{ch['text']}\n\n")

    return f"""You are a study assistant for VTU engineering students.
Answer the question using ONLY the context below.
If the answer is not in the context, reply exactly: "{NOT_FOUND}"
Mention which source numbers you used.

CONTEXT:
{context}
QUESTION: {question}
ANSWER:"""


def generate(prompt):
    for model_name in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                return response.text
            except errors.ServerError:
                time.sleep(2 * (attempt + 1))
    return None


def ask(question, top_k=6):
    results = search(question, top_k=top_k)
    if not results or results[0][0] < MIN_SCORE:
        best = results[0][0] if results else 0.0
        return NOT_FOUND, [], best

    text = generate(build_prompt(question, results))
    if text is None:
        return BUSY, [], results[0][0]

    if text.strip().startswith("I could not find"):
        return NOT_FOUND, [], results[0][0]

    used = {int(n) for n in re.findall(r"Source (\d+)", text)}
    citations = [(i, ch["source"], ch["page"], ch["page_end"])
                 for i, (_, ch) in enumerate(results, 1)
                 if i in used or not used]
    return text, citations, results[0][0]


if __name__ == "__main__":
    while True:
        q = input("\nAsk: ")
        if q.lower() == "exit":
            break
        if not q.strip():
            continue
        answer, cites, best = ask(q)
        print(f"\n{answer}")
        print(f"\n(best retrieval score: {best:.2f})")
        if cites:
            print("Sources:")
            for i, src, p1, p2 in cites:
                print(f"  Source {i}: {src}, pages {p1}-{p2}")