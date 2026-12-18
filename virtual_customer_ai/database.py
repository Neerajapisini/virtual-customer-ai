import sqlite3
import json
import hashlib
import secrets

DB_NAME = "virtual_customer_research.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS accounts (
            account_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS research_notes (
            note_id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id INTEGER,
            note TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id INTEGER,
            name TEXT, age INTEGER, occupation TEXT, interests TEXT,
            budget TEXT, behavior TEXT, psychology TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS feedback (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id INTEGER,
            user_name TEXT, feature TEXT, rating INTEGER)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS experiments (
            experiment_id INTEGER PRIMARY KEY AUTOINCREMENT, product TEXT,
            description TEXT, number_of_users INTEGER, status TEXT,
            result TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS interviews (
            interview_id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id INTEGER,
            user_name TEXT, question TEXT, answer TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS journeys (
            journey_id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id INTEGER,
            user_name TEXT, journey TEXT)""")
        conn.commit()

def save_experiment(product, description, n, personas, interviews, feedback, journeys, result):
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO experiments(product,description,number_of_users,status,result) VALUES(?,?,?,?,?)",
                    (product, description, n, "Completed", result))
        eid = cur.lastrowid
        for p in personas:
            cur.execute("INSERT INTO users(experiment_id,name,age,occupation,interests,budget,behavior,psychology) VALUES(?,?,?,?,?,?,?,?)",
                        (eid,p["name"],p["age"],p["occupation"],p["interests"],p["budget"],p["behavior"],json.dumps(p["psychology"])))
        for f in feedback:
            cur.execute("INSERT INTO feedback(experiment_id,user_name,feature,rating) VALUES(?,?,?,?)",
                        (eid,f["user"],f["feature"],f["rating"]))
        for x in interviews:
            cur.execute("INSERT INTO interviews(experiment_id,user_name,question,answer) VALUES(?,?,?,?)",
                        (eid,x["user"],x["question"],x["answer"]))
        for j in journeys:
            cur.execute("INSERT INTO journeys(experiment_id,user_name,journey) VALUES(?,?,?)",
                        (eid,j["user"]," -> ".join(j["journey"])))
        conn.commit()
        return eid

def get_experiments():
    with get_connection() as conn:
        return conn.execute("SELECT experiment_id,product,number_of_users,status,result,created_at FROM experiments ORDER BY experiment_id DESC").fetchall()

def get_experiment_data(eid):
    with get_connection() as conn:
        users = conn.execute("SELECT name,age,occupation,interests,budget,behavior,psychology FROM users WHERE experiment_id=?", (eid,)).fetchall()
        feedback = conn.execute("SELECT user_name,feature,rating FROM feedback WHERE experiment_id=?", (eid,)).fetchall()
        interviews = conn.execute("SELECT user_name,question,answer FROM interviews WHERE experiment_id=?", (eid,)).fetchall()
        journeys = conn.execute("SELECT user_name,journey FROM journeys WHERE experiment_id=?", (eid,)).fetchall()
    return users, feedback, interviews, journeys


def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000).hex()
    return f"{salt}${digest}"

def create_account(username, password):
    username = username.strip().lower()
    if not username or len(password) < 8:
        return False, "Use a user ID and a password with at least 8 characters."
    try:
        with get_connection() as conn:
            conn.execute("INSERT INTO accounts(username,password_hash) VALUES(?,?)",
                         (username, _hash_password(password)))
        return True, "Account created. Please log in."
    except sqlite3.IntegrityError:
        return False, "That user ID already exists."

def verify_account(username, password):
    with get_connection() as conn:
        row = conn.execute("SELECT password_hash FROM accounts WHERE username=?",
                           (username.strip().lower(),)).fetchone()
    if not row:
        return False
    try:
        salt, _ = row[0].split("$", 1)
        return secrets.compare_digest(row[0], _hash_password(password, salt))
    except ValueError:
        return False

def save_research_note(experiment_id, note):
    with get_connection() as conn:
        conn.execute("INSERT INTO research_notes(experiment_id,note) VALUES(?,?)",
                     (experiment_id, note.strip()))

def get_research_notes(experiment_id):
    with get_connection() as conn:
        return conn.execute("SELECT note,created_at FROM research_notes WHERE experiment_id=? ORDER BY note_id DESC",
                            (experiment_id,)).fetchall()
