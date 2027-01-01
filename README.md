# Trợ lý ôn thi (RAG)

Hỏi đáp và luyện trắc nghiệm từ giáo trình PDF.

## Chức năng
- API hỏi đáp kèm số trang (FastAPI), cache bằng Redis
- Tạo câu trắc nghiệm theo khoảng trang (Gemini)
- Lưu và ôn lại câu sai (PostgreSQL)

## Công nghệ
Python, multilingual-e5-small, Gemini API, FastAPI, PostgreSQL, Redis, Docker Compose

## Cách chạy
1. `pip install pypdf sentence-transformers google-genai python-dotenv fastapi uvicorn redis "psycopg[binary]"`
2. Đặt `tailieu.pdf` vào thư mục, tạo `.env` chứa `GEMINI_API_KEY=...`
3. `docker compose up -d`
4. API: `python -m uvicorn api:app`
5. Quiz: `python quiz.py`, ôn lại: `python review.py`
