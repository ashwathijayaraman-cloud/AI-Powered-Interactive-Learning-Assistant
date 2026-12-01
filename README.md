AI-Powered Interactive Learning Assistant

Live Demo

Live Website: https://ai-powered-interactive-learning-2tul.onrender.com

Project Overview

The AI-Powered Interactive Learning Assistant is a web-based learning application designed to help SSLC English students search previous public examination questions and answers.

Students can enter questions in natural English and receive relevant answers from the stored question dataset. The application also supports examination-year searches and repeated-question identification.

Features

- Search questions using natural English.
- Retrieve relevant answers from previous examination questions.
- Search questions by examination year (2023–2026).
- Identify repeated questions and their examination years.
- Display answers, examination years, and marks.
- View previous search history.
- Reopen previous searches.
- Display a message when a question is unavailable in the database.

Technologies Used

- Python
- Flask
- HTML
- CSS
- SQLite
- JSON
- Regular Expressions

Project Structure

- "app.py" – Main Flask application and question-matching logic.
- "database.py" – Database creation.
- "import_questions.py" – Imports questions into the database.
- "generate_embeddings.py" – Generates question embeddings during dataset preparation.
- "export_embeddings.py" – Exports prepared question data into JSON format.
- "questions.csv" – Question and answer dataset.
- "questions_data.json" – Prepared question and answer data.
- "questions.db" – Local database file.
- "templates/index.html" – Frontend page.
- "static/style.css" – Frontend styling.
- "requirements.txt" – Required Python packages.
- "Procfile" – Deployment configuration.

How It Works

1. Previous examination questions and answers are prepared and stored in a JSON dataset.
2. The Flask application loads the prepared question data.
3. Students enter their questions through the web interface.
4. The application compares the words in the student's question with the stored questions using a text-matching method.
5. The best matching question is selected based on its similarity score.
6. The corresponding answer, examination year, and marks are displayed.
7. Search history is stored in the SQLite database.

The current deployed version uses lightweight word-based matching to reduce server memory usage.

Installation and Execution

1. Clone this repository:
   
   "git clone https://github.com/ashwathijayaraman-cloud/AI-Powered-Interactive-Learning-Assistant.git"

2. Open the project folder.

3. Install the required packages:
   
   "pip install -r requirements.txt"

4. Make sure "questions_data.json" is available in the project folder.

5. Run the application:
   
   "python app.py"

6. Open the following URL in your browser:
   
   "http://127.0.0.1:5000"

Project Purpose

The purpose of this project is to make previous public examination question papers and answers easier for SSLC English students to access and study through a simple web-based learning application.

Author

Ashwathi J
Nageshwari S
Mahalakshmi M
