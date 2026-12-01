import sqlite3
import json
from fastembed import TextEmbedding

model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")

connection = sqlite3.connect("questions.db")
cursor = connection.cursor()

cursor.execute("""
    SELECT question_id, question_text
    FROM questions
    WHERE embedding IS NULL
""")

questions = cursor.fetchall()

for question_id, question_text in questions:
    embedding = list(model.embed([question_text]))[0].tolist()

    cursor.execute("""
        UPDATE questions
        SET embedding = ?
        WHERE question_id = ?
    """, (json.dumps(embedding), question_id))

connection.commit()
connection.close()

print("Question embeddings generated successfully!")