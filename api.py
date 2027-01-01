import hashlib
import json
import re
from pathlib import Path

import redis
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from google import genai
from pydantic import BaseModel, Field
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from db import delete_wrong, get_wrong, save_wrong

BASE_DIR = Path(__file__).parent
PDF = BASE_DIR / "tailieu.pdf"
load_dotenv(BASE_DIR / ".env")

pages = [p.extract_text() or "" for p in PdfReader(PDF).pages]
chunks = []
for page_num, raw in enumerate(pages, start=1):
    text = re.sub(r"\s+", " ", raw).strip()
    for i in range(0, len(text), 680):
        part = text[i:i + 800]
        if len(part) >= 50:
            chunks.append({"page": page_num, "text": part})

model = SentenceTransformer("intfloat/multilingual-e5-small")
vectors = model.encode(["passage: " + c["text"] for c in chunks], normalize_embeddings=True)
client = genai.Client()
cache = redis.Redis(host="127.0.0.1", port=6379, decode_responses=True)
app = FastAPI(title="Trợ lý ôn thi")


class Question(BaseModel):
    question: str
    options: list[str] = Field(min_length=4, max_length=4)
    answer: int = Field(ge=0, le=3)
    explain: str


def generate(prompt, config=None):
    for name in ["gemini-3.5-flash-lite", "gemini-3.8-flash"]:
        try:
            return client.models.generate_content(model=name, contents=prompt, config=config).text
        except Exception as e:
            print(f"{name} lỗi: {e}")
    raise HTTPException(503, "Gemini đang bận hoặc hết lượt, thử lại sau.")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/ask")
def ask(question: str):
    raw = f"{PDF.stat().st_mtime}:{question.strip().lower()}"
    key = "ask:" + hashlib.sha256(raw.encode()).hexdigest()
    saved = cache.get(key)
    if saved:
        return {"answer": saved, "cached": True}

    q = model.encode("query: " + question, normalize_embeddings=True)
    top = (vectors @ q).argsort()[::-1][:5]
    context = "\n\n".join(f"[Trang {chunks[i]['page']}]\n{chunks[i]['text']}" for i in top)
    answer = generate(f"""Chỉ trả lời dựa trên TÀI LIỆU, ghi rõ số trang.
Trả lời bằng văn bản thường, không dùng Markdown.
Nếu không có thông tin, nói "Không tìm thấy trong giáo trình".

TÀI LIỆU:
{context}

CÂU HỎI: {question}""")
    cache.set(key, answer, ex=3600)
    return {"answer": answer, "cached": False}


@app.get("/quiz")
def quiz(start: int, end: int):
    if not (1 <= start <= end <= len(pages)) or end - start >= 15:
        raise HTTPException(400, f"Chọn trang từ 1 đến {len(pages)}, tối đa 15 trang.")
    text = "\n".join(pages[start - 1:end])
    result = generate(f"""Tạo 5 câu trắc nghiệm tiếng Việt, chỉ dựa trên tài liệu dưới đây.
Trả về danh sách JSON, mỗi phần tử gồm:
"question", "options" (4 chuỗi, không ghi A B C D), "answer" (số 0-3), "explain".

TÀI LIỆU:
{text}""", {"response_mime_type": "application/json"})
    try:
        return [Question(**item) for item in json.loads(result)]
    except (ValueError, TypeError):
        raise HTTPException(502, "AI trả về đề sai định dạng, bấm tạo lại.")


@app.get("/wrong")
def list_wrong():
    return [{"id": qid, "data": data} for qid, data in get_wrong()]


@app.post("/wrong")
def add_wrong(q: Question):
    save_wrong([q.model_dump()])
    return {"ok": True}


@app.delete("/wrong/{qid}")
def remove_wrong(qid: int):
    delete_wrong(qid)
    return {"ok": True}