from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
import re
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, 'students.db')

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        mobile TEXT NOT NULL,
        dob TEXT NOT NULL,
        gender TEXT NOT NULL,
        course TEXT NOT NULL,
        address TEXT NOT NULL,
        created_at TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

app = Flask(__name__, template_folder='templates', static_folder='static')

def valid_email(email: str) -> bool:
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


def valid_mobile(mobile: str) -> bool:
    return mobile.isdigit() and len(mobile) == 10


@app.route('/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = {k: request.form.get(k, '').strip() for k in (
            'full_name', 'email', 'mobile', 'dob', 'gender', 'course', 'address')}

        # Basic validation
        missing = [k for k, v in data.items() if not v]
        if missing:
            return render_template('register.html', error='Please fill all fields.', form=data)

        if not valid_email(data['email']):
            return render_template('register.html', error='Invalid email format.', form=data)

        if not valid_mobile(data['mobile']):
            return render_template('register.html', error='Mobile must be 10 digits.', form=data)

        # Insert into DB
        try:
            conn = get_conn()
            c = conn.cursor()
            c.execute('INSERT INTO students (full_name, email, mobile, dob, gender, course, address, created_at) VALUES (?,?,?,?,?,?,?,?)',
                      (data['full_name'], data['email'], data['mobile'], data['dob'], data['gender'], data['course'], data['address'], datetime.utcnow().isoformat()))
            conn.commit()
            student_id = c.lastrowid
            conn.close()
            return redirect(url_for('student_detail', student_id=student_id))
        except sqlite3.IntegrityError:
            return render_template('register.html', error='Email already registered.', form=data)

    return render_template('register.html')


@app.route('/students')
def students():
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT id, full_name, email, mobile, course FROM students ORDER BY id DESC')
    rows = c.fetchall()
    conn.close()
    return render_template('students.html', students=rows)


@app.route('/students/<int:student_id>')
def student_detail(student_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT * FROM students WHERE id=?', (student_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return render_template('not_found.html'), 404
    return render_template('student_detail.html', s=row)


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
    
