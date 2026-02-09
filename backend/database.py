import sqlite3

# ✅ Database file name
DB_NAME = "quiz.db"

# -----------------------------
# Connect to SQLite DB
# -----------------------------
def connect_db():
    return sqlite3.connect(DB_NAME)

# -----------------------------
# Create MCQs table (with subject + difficulty)
# -----------------------------
def create_tables():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mcqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL,
            subject TEXT,
            difficulty TEXT
        );
    """)
    conn.commit()
    conn.close()

# -----------------------------
# Fetch all MCQs
# -----------------------------
def get_sample_mcqs():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mcqs")
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row[0],
            "question": row[1],
            "options": {
                "A": row[2],
                "B": row[3],
                "C": row[4],
                "D": row[5]
            },
            "correct_option": row[6],
            "subject": row[7],
            "difficulty": row[8]
        }
        for row in rows
    ]

# -----------------------------
# Insert a new MCQ
# -----------------------------
def insert_mcq(question, option_a, option_b, option_c, option_d, correct_option, subject=None, difficulty=None):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO mcqs (
            question, option_a, option_b, option_c, option_d,
            correct_option, subject, difficulty
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        question, option_a, option_b, option_c, option_d,
        correct_option, subject, difficulty
    ))
    conn.commit()
    conn.close()
