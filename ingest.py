import fitz  # PyMuPDF

def extract_pages(pdf_path):
    """Return a list of (page_number, text) for every page."""
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            pages.append((i + 1, text))   # pages start from 1 for humans
    return pages

def chunk_text(text, chunk_size=500, overlap=80):
    """Split text into overlapping chunks of ~chunk_size words."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap     # step forward, but keep some overlap
    return chunks

def build_chunks(pdf_path, chunk_size=150, overlap=30, min_words=20):
    """Chunk across page boundaries, remember which pages each chunk covers."""
    words = []                      # list of (word, page_number)
    for page_no, text in extract_pages(pdf_path):
        for w in text.split():
            words.append((w, page_no))

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        piece = words[start:end]
        if len(piece) >= min_words:                 # skip tiny leftovers
            chunks.append({
                "text": " ".join(w for w, _ in piece),
                "source": pdf_path,
                "page": piece[0][1],                # first page of the chunk
                "page_end": piece[-1][1],           # last page of the chunk
            })
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks

if __name__ == "__main__":
    chunks = build_chunks("data/sample.pdf")   # change to your PDF name
    print(f"Total chunks: {len(chunks)}")
    print(chunks[0])