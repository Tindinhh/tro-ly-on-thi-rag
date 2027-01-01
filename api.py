import hashlib
import re
from pathlib import Path
import redis
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from fastapi.responses import RedirectResponse

BASE_DIR = Path(__file__).parent
PDF = BASE_DIR / "tailieu.pdf"
load_dotenv(BASE_DIR / ".env")

chunks = []
for page_num, page in enumerate(PdfReader(PDF).pages, start=1):
    text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
    for i in range(0, len(text), 680):
        part = text[i:i + 800]
        if len(part) >= 50:
            chunks.append({"page": page_num, "text": part})

model = SentenceTransformer("intfloat/multilingual-e5-small")
vectors = model.encode(["passage: " + c["text"] for c in chunks], normalize_embeddings=True)
client = genai.Client()
cache = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
app = FastAPI(title="Trợ lý ôn thi")

@app.get("/ask")
def ask(question: str):
    # đổi file PDF thì key cũng đổi, không lấy nhầm câu trả lời cũ
    raw = f"{PDF.stat().st_mtime}:{question.strip().lower()}"
    key = "ask:" + hashlib.sha256(raw.encode()).hexdigest()
    saved = cache.get(key)
    if saved:
        return {"answer": saved, "cached": True}

    q = model.encode("query: " + question, normalize_embeddings=True)
    top = (vectors @ q).argsort()[::-1][:5]
    context = "\n\n".join(f"[Trang {chunks[i]['page']}]\n{chunks[i]['text']}" for i in top)
    prompt = f"""Chỉ trả lời dựa trên TÀI LIỆU, ghi rõ số trang.
Nếu không có thông tin, nói "Không tìm thấy trong giáo trình".

TÀI LIỆU:
{context}

CÂU HỎI: {question}"""
    for name in ["gemini-3.5-flash-lite", "gemini-3.8-flash"]:
        try:
            answer = client.models.generate_content(model=name, contents=prompt).text
            cache.set(key, answer, ex=3600)  # giữ 1 tiếng
            return {"answer": answer, "cached": False}
        except Exception as e:
            print(f"{name} lỗi: {e}")
    raise HTTPException(503, "Gemini đang lỗi, thử lại sau")
@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")