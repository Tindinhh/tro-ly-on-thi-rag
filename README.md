# Trợ lý ôn thi (RAG)

Hỏi đáp trên giáo trình PDF, câu trả lời kèm số trang. Đang phát triển.

## Cách hoạt động
PDF → chia đoạn → embedding (multilingual-e5-small) → tìm 5 đoạn gần nhất → Gemini trả lời

## Cách chạy
1. `pip install pypdf sentence-transformers google-genai python-dotenv`
2. Đặt giáo trình tên `tailieu.pdf` cạnh `main.py`
3. Tạo file `.env`: `GEMINI_API_KEY=key_của_bạn`
4. `python main.py`

## Sắp làm
- Tạo câu trắc nghiệm
- Lưu câu làm sai vào PostgreSQL
- Redis, Docker
