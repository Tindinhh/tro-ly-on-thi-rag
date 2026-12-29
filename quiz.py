import json
from pathlib import Path
from pypdf import PdfReader
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")
reader = PdfReader(BASE_DIR / "tailieu.pdf")

start = int(input("Từ trang: "))
end = int(input("Đến trang: "))
text = "\n".join(p.extract_text() or "" for p in reader.pages[start - 1:end])

prompt = f"""Tạo 5 câu trắc nghiệm tiếng Việt, chỉ dựa trên tài liệu dưới đây.
Trả về danh sách JSON, mỗi phần tử gồm:
"question", "options" (4 chuỗi, không ghi A B C D), "answer" (số 0-3), "explain".

TÀI LIỆU:
{text}"""

client = genai.Client()
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={"response_mime_type": "application/json"},
)
quiz = json.loads(response.text)

wrong = []
for n, q in enumerate(quiz, start=1):
    print(f"\nCâu {n}: {q['question']}")
    for letter, option in zip("ABCD", q["options"]):
        print(f"  {letter}. {option}")

    choice = ""
    while choice not in ["A", "B", "C", "D"]:
        choice = input("Chọn A/B/C/D: ").strip().upper()

    correct = "ABCD"[q["answer"]]
    if choice == correct:
        print("✅ Đúng!")
    else:
        print(f"❌ Sai, đáp án là {correct}")
        wrong.append(q)
    print(q["explain"])

print(f"\nĐiểm: {len(quiz) - len(wrong)}/{len(quiz)}")
(BASE_DIR / "wrong.json").write_text(
    json.dumps(wrong, ensure_ascii=False, indent=2), encoding="utf-8"
)
