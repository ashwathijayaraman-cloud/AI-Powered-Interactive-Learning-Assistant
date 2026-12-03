import os
import json
import re
import sqlite3

from flask import Flask, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "questions.db")
DATA_FILE = os.path.join(BASE_DIR, "questions_data.json")

NORMAL_THRESHOLD = 0.20
REPEAT_THRESHOLD = 0.20

# Load question data
with open(DATA_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

records = [
    (
        index,
        item["question"],
        item["answer"],
        item["year"],
        item["marks"],
        json.dumps(item.get("embedding", []))
    )
    for index, item in enumerate(data, start=1)
]


def create_database():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_question TEXT NOT NULL,
            matched_question_id INTEGER,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_database()


def is_unsupported_subject(question):
    question_lower = question.lower()

    unsupported_subjects = [
        "tamil",
        "math",
        "maths",
        "mathematics",
        "science",
        "social science",
        "social studies",
        "physics",
        "chemistry",
        "biology",
        "history",
        "geography",
        "computer science",
        "hindi",
        "telugu",
        "malayalam",
        "kannada",
        "sanskrit",
        "economics",
        "commerce",
        "accountancy",
        "business studies",
        "political science"
    ]

    for subject in unsupported_subjects:
        pattern = r"\b" + re.escape(subject) + r"\b"

        if re.search(pattern, question_lower):
            return True

    # Reject non-English scripts
    if any(
        char.isalpha() and not ("a" <= char.lower() <= "z")
        for char in question
    ):
        return True

    return False


def clean_text(text):
    text = re.sub(r"[^a-zA-Z0-9 ]", " ", text.lower())

    ignored_words = {
        "the", "is", "a", "an", "and", "or", "of",
        "to", "in", "on", "for", "what", "how",
        "why", "explain", "write", "about", "please",
        "i", "want", "give", "me", "show", "find"
    }

    return {
        word for word in text.split()
        if word not in ignored_words
    }


def compare_questions(question, records):
    query_words = clean_text(question)
    matches = []

    for record in records:
        stored_words = clean_text(record[1])

        if not query_words or not stored_words:
            continue

        common_words = query_words.intersection(stored_words)
        all_words = query_words.union(stored_words)

        score = len(common_words) / len(all_words)

        matches.append((score, record))

    matches.sort(key=lambda item: item[0], reverse=True)

    return matches


def save_history(question, matched_id=None):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO search_history
        (student_question, matched_question_id)
        VALUES (?, ?)
    """, (question, matched_id))

    connection.commit()
    connection.close()


def get_year_questions(year):
    return [
        {
            "question": row[1],
            "answer": row[2],
            "year": row[3],
            "marks": row[4]
        }
        for row in records
        if row[3] == year
    ]


def find_repeated_question(question, records):
    target = re.sub(
        r"(?i)^.*?how many times has\s+",
        "",
        question
    )

    target = re.sub(
        r"(?i)\s+been asked[?.!]*$",
        "",
        target
    ).strip(" \"'")

    if not target:
        target = question

    matches = compare_questions(target, records)

    repeated_matches = [
        (score, record)
        for score, record in matches
        if score >= REPEAT_THRESHOLD
    ]

    if not repeated_matches:
        return None

    years = sorted({
        record[3]
        for score, record in repeated_matches
        if record[3] is not None
    })

    if not years:
        return None

    return {
        "count": len(years),
        "years": years,
        "question": repeated_matches[0][1][1]
    }


def find_answer(question, records):
    matches = compare_questions(question, records)

    if not matches or matches[0][0] < NORMAL_THRESHOLD:
        return None

    best_match = matches[0][1]

    return {
        "answer": best_match[2],
        "year": best_match[3],
        "marks": best_match[4],
        "matched_question": best_match[1],
        "question_id": best_match[0]
    }


@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    result = None
    year_questions = []
    repeat_info = None
    unsupported_subject = False

    if request.method == "POST":
        question = request.form.get("question", "").strip()

        if question:

            # Subject check must happen before year search
            if is_unsupported_subject(question):
                unsupported_subject = True
                save_history(question)

            else:
                year_match = re.search(
                    r"\b(2023|2024|2025|2026)\b",
                    question
                )

                is_year_search = (
                    year_match is not None
                    and any(
                        word in question.lower()
                        for word in [
                            "question",
                            "questions",
                            "paper",
                            "papers"
                        ]
                    )
                )

                is_repeat_search = any(
                    phrase in question.lower()
                    for phrase in [
                        "how many times",
                        "how often",
                        "repeated question",
                        "repeat question",
                        "which years",
                        "in how many years"
                    ]
                )

                if is_year_search:
                    year = int(year_match.group(1))
                    year_questions = get_year_questions(year)
                    save_history(question)

                elif is_repeat_search:
                    repeat_info = find_repeated_question(
                        question, records
                    )
                    save_history(question)

                else:
                    result = find_answer(question, records)

                    if result:
                        save_history(
                            question,
                            result["question_id"]
                        )
                    else:
                        save_history(question)

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT student_question
        FROM search_history
        ORDER BY searched_at DESC
        LIMIT 10
    """)

    history = cursor.fetchall()
    connection.close()

    return render_template(
        "index.html",
        submitted_question=question,
        result=result,
        history=history,
        year_questions=year_questions,
        repeat_info=repeat_info,
        unsupported_subject=unsupported_subject
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )