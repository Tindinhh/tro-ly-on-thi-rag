from pypdf import PdfReader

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