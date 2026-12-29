import json
from pathlib import Path

path = Path(__file__).parent / "wrong.json"
wrong = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
print(f"Có {len(wrong)} câu cần ôn")

still_wrong = []
for q in wrong:
    print("\n" + q["question"])
    for letter, option in zip("ABCD", q["options"]):
        print(f"  {letter}. {option}")

    choice = input("Chọn A/B/C/D: ").strip().upper()
    correct = "ABCD"[q["answer"]]
    if choice == correct:
        print("✅ Đúng!")
    else:
        print(f"❌ Đáp án là {correct}. {q['explain']}")
        still_wrong.append(q)

path.write_text(json.dumps(still_wrong, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nCòn {len(still_wrong)} câu chưa thuộc")
