import pandas as pd
import json
import uuid
import os

CSV_PATH = "data/raw/Software Questions.csv"
OUTPUT_PATH = "data/raw/interviews.json"


def find_column(columns, keywords, exclude=None):
    """Case-insensitive column dhundo jisme keyword ho."""
    exclude = exclude or []
    for col in columns:
        name = col.strip().lower()
        if any(k in name for k in keywords) and not any(e in name for e in exclude):
            return col
    return None


def clean(value, default=""):
    if pd.isna(value):
        return default
    return str(value).strip()


def csv_to_json(csv_path):
    df = pd.read_csv(csv_path, encoding="latin-1")
    columns = df.columns.tolist()
    print("Columns mile:", columns)

    q_col = find_column(columns, ["question"], exclude=["number", "no", "id"])
    a_col = find_column(columns, ["answer", "solution", "response"])
    t_col = find_column(columns, ["category", "topic", "type", "subject"])
    d_col = find_column(columns, ["difficulty", "level"])

    print(f"Question column : {q_col}")
    print(f"Answer column   : {a_col}")
    print(f"Topic column    : {t_col}")
    print(f"Difficulty col  : {d_col}")

    if not q_col or not a_col:
        print("\nQuestion ya Answer column nahi mila. Upar wale Columns list paste karo, mapping manually fix karte hain.")
        return

    interviews = []
    for _, row in df.iterrows():
        question = clean(row[q_col])
        answer = clean(row[a_col])

        # khali rows skip karo
        if not question or not answer:
            continue

        interviews.append({
            "id": str(uuid.uuid4())[:8],
            "category": "interview",
            "field": "Software Engineering",
            "role": "Software Engineer",
            "question": question,
            "answer": answer,
            "difficulty": clean(row[d_col], "medium").lower() if d_col else "medium",
            "topic": clean(row[t_col], "General") if t_col else "General",
            "source": "kaggle",
            "date": "2026-10"
        })

    os.makedirs("data/raw", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(interviews, f, indent=2, ensure_ascii=False)

    print(f"\nTotal interviews saved: {len(interviews)}")
    if interviews:
        print("\nPehli entry check karo:")
        print(json.dumps(interviews[0], indent=2, ensure_ascii=False))


csv_to_json(CSV_PATH)