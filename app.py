import os
import csv
import sqlite3
import json
import re
import numpy as np

from flask import Flask, render_template, request
from fastembed import TextEmbedding

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "questions.db")
CSV_FILE = os.path.join(BASE_DIR, "questions.csv")

model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2",threads=1)

NORMAL_THRESHOLD = 0.55
REPEAT_THRESHOLD = 0.65


# 1. Create database tables
def create_database():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            question_id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_text TEXT NOT NULL,
            answer_text TEXT NOT NULL,
            exam_year INTEGER,
            marks INTEGER,
            embedding TEXT
        )
    """)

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


# 2. Import questions from CSV
def import_questions():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM questions")
    count = cursor.fetchone()[0]

    if count == 0:
        if not os.path.exists(CSV_FILE):
            raise FileNotFoundError("questions.csv file not found!")

        with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                question = row.get("question_text", "").strip()
                answer = row.get("answer_text", "").strip()
                year = row.get("exam_year", "").strip()
                marks = row.get("marks", "").strip()

                if not question or not answer:
                    continue

                year_match = re.search(r"\d{4}", year)
                marks_match = re.search(r"\d+", marks)

                cursor.execute("""
                    INSERT INTO questions
                    (question_text, answer_text, exam_year, marks)
                    VALUES (?, ?, ?, ?)
                """, (
                    question,
                    answer,
                    int(year_match.group()) if year_match else None,
                    int(marks_match.group()) if marks_match else None
                ))

    connection.commit()
    connection.close()


# 3. Generate embeddings for questions
def generate_embeddings():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT question_id, question_text
        FROM questions
        WHERE embedding IS NULL
    """)

    records = cursor.fetchall()

    for start in range(0, len(records), 32):
        batch = records[start:start + 32]

        question_texts = [row[1] for row in batch]
        embeddings = list(model.embed(question_texts))

        for row, embedding in zip(batch, embeddings):
            cursor.execute("""
                UPDATE questions
                SET embedding = ?
                WHERE question_id = ?
            """, (
                json.dumps(embedding.tolist()),
                row[0]
            ))

        connection.commit()

    connection.close()


# 4. Initialize database automatically
def initialize_database():
    create_database()
    import_questions()
    generate_embeddings()


initialize_database()


# 5. Get questions from database
def get_database_questions():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT question_id, question_text, answer_text,
               exam_year, marks, embedding
        FROM questions
        WHERE embedding IS NOT NULL
    """)

    records = cursor.fetchall()
    connection.close()

    return records


# 6. Compare questions using cosine similarity
def compare_questions(question, records):
    query_embedding = np.array(
        list(model.embed([question]))[0]
    )

    matches = []

    for record in records:
        stored_embedding = np.array(json.loads(record[5]))

        denominator = (
            np.linalg.norm(query_embedding) *
            np.linalg.norm(stored_embedding)
        )

        if denominator == 0:
            continue

        score = np.dot(
            query_embedding, stored_embedding
        ) / denominator

        matches.append((float(score), record))

    matches.sort(key=lambda item: item[0], reverse=True)

    return matches


# 7. Save search history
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


# 8. Search questions by year
def get_year_questions(year):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT question_text, answer_text, exam_year, marks
        FROM questions
        WHERE exam_year = ?
        ORDER BY question_id
    """, (year,))

    questions = cursor.fetchall()
    connection.close()

    return [
        {
            "question": row[0],
            "answer": row[1],
            "year": row[2],
            "marks": row[3]
        }
        for row in questions
    ]


# 9. Find repeated questions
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

    return {
        "count": len(years),
        "years": years,
        "question": repeated_matches[0][1][1]
    }


# 10. Find answer for normal questions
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


# 11. Main application route
@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    result = None
    year_questions = []
    repeat_info = None

    if request.method == "POST":
        question = request.form.get("question", "").strip()

        if question:
            records = get_database_questions()

            year_match = re.search(
                r"\b(2023|2024|2025|2026)\b",
                question
            )

            is_year_search = (
                year_match and
                any(word in question.lower() for word in [
                    "question", "questions", "paper", "papers"
                ])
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
        repeat_info=repeat_info
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
