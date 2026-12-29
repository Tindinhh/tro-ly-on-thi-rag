
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from pathlib import Path
from dotenv import load_dotenv
from google import genai
import re

# =========================
# 1. ĐỌC FILE PDF
# =========================

BASE_DIR = Path(__file__).parent
reader = PdfReader(BASE_DIR / "tailieu.pdf")

chunks = []
size = 800
overlap = 120

for page_num, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        continue

    for i in range(0, len(text), size - overlap):
        chunk_text = text[i:i + size].strip()

        if len(chunk_text) >= 50:
            chunks.append({
                "page": page_num,
                "text": chunk_text
            })

print("Số đoạn:", len(chunks))

if not chunks:
    raise ValueError("Không đọc được nội dung PDF!")

# =========================
# 2. TẠO EMBEDDING
# =========================

embedding_model = SentenceTransformer(
    "intfloat/multilingual-e5-small"
)

vectors = embedding_model.encode(
    ["passage: " + c["text"] for c in chunks],
    normalize_embeddings=True
)

# =========================
# 3. NHẬP CÂU HỎI
# =========================

question = input("\nHỏi gì về giáo trình? ")

query_vector = embedding_model.encode(
    ["query: " + question],
    normalize_embeddings=True
)[0]

# =========================
# 4. TÌM KIẾM NGỮ NGHĨA
# =========================

scores = vectors @ query_vector

top_k = min(5, len(chunks))
top_indices = scores.argsort()[::-1][:top_k]

print("\nCác đoạn tìm được:")

selected_chunks = []

for idx in top_indices:
    score = float(scores[idx])

    print(
        f"\nTrang {chunks[idx]['page']} "
        f"| Điểm: {score:.4f}"
    )

    selected_chunks.append(chunks[idx])

# =========================
# 5. TẠO CONTEXT
# =========================

context = "\n\n".join(
    f"[Trang {c['page']}]\n{c['text']}"
    for c in selected_chunks
)

prompt = f"""
Bạn là trợ lý ôn thi môn Giáo dục học đại cương.

NHIỆM VỤ:
- Trả lời chính xác câu hỏi dựa trên tài liệu.
- Không tự ý thêm thông tin ngoài giáo trình.
- Trình bày rõ ràng, dễ hiểu.
- Nếu câu hỏi yêu cầu liệt kê, hãy liệt kê đầy đủ.
- Ghi rõ số trang chứa thông tin.
- Nếu tài liệu không có thông tin liên quan,
  hãy trả lời: "Không tìm thấy trong giáo trình".

TÀI LIỆU:
{context}

CÂU HỎI:
{question}
"""

# =========================
# 6. KẾT NỐI GEMINI
# =========================

load_dotenv(BASE_DIR / ".env")
client = genai.Client()

models = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash"
]

for name in models:
    try:
        print(f"\nĐang sử dụng: {name}")

        response = client.models.generate_content(
            model=name,
            contents=prompt
        )

        print(f"\nKẾT QUẢ ({name}):")
        print(response.text)
        break

    except Exception as e:
        print(f"{name} lỗi: {e}")
