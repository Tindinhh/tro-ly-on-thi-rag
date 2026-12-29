from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from pathlib import Path
reader = PdfReader(Path(__file__).parent / "tailieu.pdf")   
size, overlap = 800, 100
chunks = []

for page_num, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    for i in range(0, len(text), size - overlap):
        chunks.append({"page": page_num, "text": text[i:i + size]})

print("Số đoạn:", len(chunks))
if chunks:
    print("Trang", chunks[0]["page"])
    print(chunks[0]["text"])
else:
    print("Không đọc được chữ")
    from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/multilingual-e5-small")
vectors = model.encode(
    ["passage: " + c["text"] for c in chunks], normalize_embeddings=True
)

question = input("\nHỏi gì về giáo trình? ")
q = model.encode("query: " + question, normalize_embeddings=True)
scores = vectors @ q  # điểm càng cao, nghĩa càng gần

for i in scores.argsort()[::-1][:3]:
    print(f"\n--- Trang {chunks[i]['page']} (điểm {scores[i]:.2f}) ---")
    print(chunks[i]["text"][:300])