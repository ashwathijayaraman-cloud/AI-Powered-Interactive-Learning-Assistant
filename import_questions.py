import sqlite3
import csv

connection = sqlite3.connect("questions.db")
cursor = connection.cursor()

with open("questions.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        cursor.execute("""
            INSERT INTO questions
            (question_text, answer_text, exam_year, marks)
            VALUES (?, ?, ?, ?)
        """, (
            row["question_text"],
            row["answer_text"],
            int(row["exam_year"]),
            int(row["marks"])
        ))

connection.commit()
connection.close()

print("Questions imported successfully!")