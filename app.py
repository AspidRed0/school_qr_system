from flask import Flask, render_template, request, jsonify
import sqlite3
import qrcode
import os
import random

app = Flask(__name__)
DB = "database.db"

# --- создание БД ---
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("CREATE TABLE districts (id INTEGER PRIMARY KEY, name TEXT)")
    cur.execute("CREATE TABLE schools (id INTEGER PRIMARY KEY, name TEXT, district_id INTEGER)")
    cur.execute("CREATE TABLE classes (id INTEGER PRIMARY KEY, name TEXT, school_id INTEGER)")
    cur.execute("CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, class_id INTEGER)")

    conn.commit()
    conn.close()

# --- генерация данных ---
def seed_data():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    districts = ["Северный", "Южный", "Западный", "Восточный", "Центральный"]

    last_names = ["Иванов", "Петров", "Сидоров", "Кузнецов", "Смирнов", "Васильев"]
    first_names = ["Алексей", "Мария", "Иван", "Анна", "Дмитрий", "Елена"]
    middle_names = ["Иванович", "Петрович", "Сергеевич", "Алексеевна", "Дмитриевна"]

    for d in districts:
        cur.execute("INSERT INTO districts (name) VALUES (?)", (d,))

    school_id = 1
    class_id = 1

    for d_id in range(1, 6):
        for i in range(10):  # 50 школ
            school_name = f"Школа №{school_id}"
            cur.execute("INSERT INTO schools VALUES (?, ?, ?)", (school_id, school_name, d_id))

            for cls in ["7А", "8А", "9А", "10А"]:
                cur.execute("INSERT INTO classes VALUES (?, ?, ?)", (class_id, cls, school_id))

                for s in range(6):
                    fio = f"{random.choice(last_names)} {random.choice(first_names)} {random.choice(middle_names)}"
                    cur.execute(
                        "INSERT INTO students (name, class_id) VALUES (?, ?)",
                        (fio, class_id)
                    )

                class_id += 1

            school_id += 1

    conn.commit()
    conn.close()

# --- главная ---
@app.route('/')
def index():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    districts = cur.execute("SELECT * FROM districts").fetchall()
    conn.close()
    return render_template("index.html", districts=districts)

# --- API ---
@app.route('/schools/<district_id>')
def get_schools(district_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    data = cur.execute("SELECT * FROM schools WHERE district_id=?", (district_id,)).fetchall()
    conn.close()
    return jsonify(data)

@app.route('/classes/<school_id>')
def get_classes(school_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    data = cur.execute("SELECT * FROM classes WHERE school_id=?", (school_id,)).fetchall()
    conn.close()
    return jsonify(data)

@app.route('/students/<class_id>')
def get_students(class_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    data = cur.execute("SELECT * FROM students WHERE class_id=?", (class_id,)).fetchall()
    conn.close()
    return jsonify(data)

# --- QR ---
@app.route('/generate_qr', methods=['POST'])
def generate_qr():
    student_id = request.form['student']

    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    student = cur.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    conn.close()

    data = f"ID:{student[0]}|NAME:{student[1]}"

    img = qrcode.make(data)
    path = "static/qr.png"
    img.save(path)

    return jsonify({"qr": path, "name": student[1]})

# --- запуск ---
if __name__ == '__main__':
    if not os.path.exists(DB):
        init_db()
        seed_data()

    app.run(host="0.0.0.0", port=5008)