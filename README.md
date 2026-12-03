AI-Powered Interactive Learning Assistant

Live Demo

Live Website: 
https://ai-powered-interactive-learning-2tul.onrender.com

Project Overview

The AI-Powered Interactive Learning Assistant is a web-based learning application designed to help students access previous public examination questions and answers.

The application provides a simple interface for students to search questions using natural English. It retrieves relevant answers from the stored question dataset and also supports examination-year searches and repeated-question identification.

The project interface is titled SSLC and HSC Learning Support. The currently available question dataset focuses on SSLC English.

Features

1.Search questions using natural English.
2.Retrieve relevant answers from previous examination questions.
3.Search questions by examination year (2023–2026).
4.Identify repeated questions and their examination years.
5.Display answers, examination years, and marks.
6.View previous search history.
7.Reopen previous searches.
8.Display a message when a question is unavailable in the database.
9.Support for the currently available SSLC English question dataset.

Technologies Used

1.Python
2.Flask
3.HTML
4.CSS
5.SQLite
6.JSON
7.Regular Expressions

Project Structure

1."app.py" – Main Flask application and question-matching logic.
2."database.py" – Database creation.
3."import_questions.py" – Imports questions into the database.
4."generate_embeddings.py" – Generates question embeddings during dataset preparation.
5."export_embeddings.py" – Exports prepared question data into JSON format.
6."questions.csv" – Question and answer dataset.
7."questions_data.json" – Prepared question and answer data.
8."questions.db" – Local database file.
9."templates/index.html" – Frontend page.
10."static/style.css" – Frontend styling.
11."requirements.txt" – Required Python packages.
12."Procfile" – Deployment configuration.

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
   
   git clone https://github.com/ashwathijayaraman-cloud/AI-Powered-Interactive-Learning-Assistant.git

2. Open the project folder.

3. Install the required packages:
   
   pip install -r requirements.txt

4. Make sure "questions_data.json" is available in the project folder.

5. Run the application:
   
   python app.py

6. Open the following URL in your browser:
   
   http://127.0.0.1:5000

Project Purpose

The purpose of this project is to make previous public examination questions and answers easier for students to access and study through a simple, interactive web-based learning application.

Author

Ashwathi J
Nageshwari S
Mahalakshmi M