# VTU StudyBuddy

A Retrieval-Augmented Generation (RAG) assistant that answers questions from your own study notes. Upload notes as PDFs, ask a question in plain English, and get an answer written only from those documents, with the source file and page numbers.

![VTU StudyBuddy screenshot](docs/screenshot.png)

## Why this project

Uploading a PDF to a general chatbot works for one small file. This project is about building the system behind that feature: splitting documents into chunks, embedding them, storing them in a vector database, retrieving only the relevant parts, and making the model answer from them or refuse. It also shows where each answer came from, so it can be checked.

## How it works

```
PDF notes
   |  PyMuPDF (text + page numbers)
   v
Chunking (overlapping, merged across pages)
   |  Sentence-Transformers (all-MiniLM-L6-v2, 384 dimensions)
   v
MongoDB Atlas  <-- Vector Search index (cosine)

Question --> embed --> $vectorSearch (top 6 chunks)
   |
   |  best score below threshold?  --> "I could not find this in the uploaded material."
   v
Prompt = question + retrieved chunks + "answer only from the context"
   |  Gemini API
   v
Answer + sources (file, pages, source text) shown in a Streamlit chat page
```

There are two guardrails against made-up answers:

1. **Similarity threshold (0.65):** clearly unrelated questions are refused before the language model is called.
2. **Grounded prompt:** if the retrieved text does not contain the answer, the model is told to say so. This catches questions that are close in topic but not covered.

## Tech stack

| Part | Choice |
|---|---|
| Language | Python |
| PDF reading | PyMuPDF |
| Embeddings | Sentence-Transformers (`all-MiniLM-L6-v2`) |
| Vector database | MongoDB Atlas Vector Search |
| LLM | Gemini API (with retry and a lighter fallback model) |
| Web interface | Streamlit |

## Project structure

```
app.py                 Streamlit chat interface
rag.py                 Retrieval + prompt + Gemini answer (ask function)
search_mongo.py        Vector search against Atlas
ingest.py              PDF -> chunks
ingest_to_mongo.py     Chunks -> embeddings -> Atlas
db.py                  MongoDB connection
test_scores_mongo.py   Prints retrieval scores for in-scope and out-of-scope questions
data/                  PDFs to index
```

## Run it yourself

**1. Install**

```bash
git clone https://github.com/Divyarani005/vtu-studybuddy.git
cd vtu-studybuddy
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

**2. Add your keys.** Copy `.env.example` to `.env` and fill in your own values (a free Atlas cluster and a Gemini API key). Never commit `.env`.

**3. Create the vector index in Atlas.** In the `chunks` collection of the `studybuddy` database, create a Vector Search index named `vector_index` with:

```json
{
  "fields": [
    { "type": "vector", "path": "embedding", "numDimensions": 384, "similarity": "cosine" }
  ]
}
```

Also add your IP address under Network Access.

**4. Index your PDFs.** Put them in `data/`, then:

```bash
python ingest_to_mongo.py
```

**5. Start the app.**

```bash
streamlit run app.py
```

## Problems I ran into and how I fixed them

- **Titles and page numbers ranked first.** My notes were slide-style, and chunking page by page produced tiny chunks that matched keywords but held no content. I chunk across page boundaries and drop very short chunks.
- **Chunks longer than the embedding model's limit.** The model reads about 256 tokens, and my first chunks of 250 words were longer, so the end was ignored. I reduced chunks to 150 words with 30 words of overlap.
- **Choosing the refusal threshold.** I did not guess it. I measured top scores for questions that are in the notes and for questions that are not, and set the threshold in the gap between them. Atlas reports cosine scores on a different scale from raw cosine similarity, so I re-tuned it after moving to Atlas.
- **Same topic, not covered.** A question like "What is a deadlock?" scored as high as real questions about a database notes file, because it is close in subject. A similarity score only shows topic closeness, not whether the answer exists. The grounded prompt handles these cases.
- **Gemini overload (503).** Calls retry with a short wait, then fall back to a lighter model, and show a friendly message if both fail.

## Limitations and next steps

- No retrieval evaluation numbers yet. Planned: a set of 30 to 40 questions with expected pages, measuring Hit Rate@k, to tune chunk size, top-k and the threshold.
- Text-only PDFs. Scanned pages and text inside images are not read (no OCR).
- Planned: hybrid search (keyword + vector), reranking, and analysis of repeated topics across previous years' question papers.
- A single similarity threshold cannot separate every uncovered question, which is why the grounded prompt is also needed.

## Note on the sample data

`data/dbms_normalization_notes.pdf` is sample study material written for testing. Use your own notes, and do not upload copyrighted books or papers to a public repository.
