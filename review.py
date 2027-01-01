from db import get_wrong, delete_wrong

rows = get_wrong()
print(f"Có {len(rows)} câu cần ôn")

for qid, q in rows:
    print("\n" + q["question"])
    for letter, option in zip("ABCD", q["options"]):
        print(f"  {letter}. {option}")

    choice = input("Chọn A/B/C/D: ").strip().upper()
    correct = "ABCD"[q["answer"]]
    if choice == correct:
        print("✅ Đúng!")
        delete_wrong(qid)
    else:
        print(f"❌ Đáp án là {correct}. {q['explain']}")