from flask import Flask, render_template, request
import sqlite3
import json
import re
import numpy as np
from fastembed import TextEmbedding

app = Flask(__name__)

model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")

NORMAL_THRESHOLD = 0.55
REPEAT_THRESHOLD = 0.65


def get_database_questions():
    connection = sqlite3.connect("questions.db")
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


def compare_questions(question, records):
    query_embedding = np.array(
        list(model.embed([question]))[0]
    )

    matches = []

    for record in records:
        stored_embedding = np.array(json.loads(record[5]))

        score = np.dot(query_embedding, stored_embedding) / (
            np.linalg.norm(query_embedding) *
            np.linalg.norm(stored_embedding)
        )

        matches.append((score, record))

    matches.sort(key=lambda item: item[0], reverse=True)
    return matches


def save_history(question, matched_id=None):
    connection = sqlite3.connect("questions.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO search_history
        (student_question, matched_question_id)
        VALUES (?, ?)
    """, (question, matched_id))

    connection.commit()
    connection.close()


def get_year_questions(year):
    connection = sqlite3.connect("questions.db")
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


def find_repeated_question(question, records):
    target = re.sub(
        r"(?i)^how many times has\s+|\s+been asked[?.!]*$",
        "",
        question
    ).strip(" \"'")

    if not target or target.lower() == question.lower():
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
        record[3] for score, record in repeated_matches
    })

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
                any(word in question.lower() for word in
                    ["question", "questions", "paper", "papers"])
            )

            is_repeat_search = any(phrase in question.lower() for phrase in [
                "how many times",
                "how often",
                "repeated question",
                "repeat question",
                "which years",
                "in how many years"
            ])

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
                    save_history(question, result["question_id"])
                else:
                    save_history(question)

    connection = sqlite3.connect("questions.db")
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
    app.run(debug=True)