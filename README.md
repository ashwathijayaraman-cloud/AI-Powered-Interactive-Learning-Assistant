AI-Powered Interactive Learning Assistant

Project Overview

The AI-Powered Interactive Learning Assistant is a web-based learning application designed to help SSLC English students search previous public examination questions and answers.

Students can enter questions in natural English and receive relevant answers from the stored question database.

Features

- Search questions using natural English.
- Retrieve answers from previous examination questions.
- Search questions by examination year (2023–2026).
- Identify repeated questions and their examination years.
- Display answer, exam year, and marks.
- View previous search history.
- Reopen previous searches.
- Display a message when a question is unavailable in the database.

Technologies Used

- Python
- Flask
- HTML
- CSS
- SQLite
- FastEmbed
- Sentence Transformers (all-MiniLM-L6-v2)
- NumPy

Project Structure

- "app.py" – Main Flask application
- "database.py" – Database creation
- "import_questions.py" – Import questions into the database
- "generate_embeddings.py" – Generate question embeddings
- "questions.csv" – Question and answer dataset
- "templates/index.html" – Frontend page
- "static/style.css" – Frontend styling

How It Works

1. Previous examination questions and answers are stored in a database.
2. Sentence embeddings are generated for the stored questions.
3. The student's input question is converted into an embedding.
4. Cosine similarity is used to identify a relevant question.
5. The matching answer and examination details are displayed.

Installation and Execution

1. Clone this repository.
2. Install the required Python libraries:
   "pip install flask numpy fastembed"
3. Create the database:
   "python database.py"
4. Import the questions:
   "python import_questions.py"
5. Generate embeddings:
   "python generate_embeddings.py"
6. Run the application:
   "python app.py"
7. Open "http://127.0.0.1:5000" in your browser.

Project Purpose

To make previous public examination question papers and answers easier for SSLC English students to access and study.

Author

Ashwathi J
Nageshwari S
Mahalakshmi M
