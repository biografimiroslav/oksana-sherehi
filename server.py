import sqlite3
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_NAME = "db.sqlite3"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Таблиця майстрів
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS team (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role_text TEXT NOT NULL,
            description TEXT NOT NULL,
            image_url TEXT NOT NULL
        )
    ''')
    
    # 2. Таблиця відгуків
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author_name TEXT NOT NULL,
            procedure_name TEXT NOT NULL,
            review_text TEXT NOT NULL
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM reviews")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO reviews (author_name, procedure_name, review_text)
            VALUES (?, ?, ?)
        ''', (
            "Мирослав Куклишин",
            "чистка лиця",
            "Дуже задоволений результатом! Індивідуальний підхід та професійне обладнання. Рекомендую всім в Ужгороді."
        ))
        conn.commit()
        print("Таблицю відгуків створено, тестовий запис додано!")
        
    conn.close()

@app.route('/api/team', methods=['GET'])
def get_team():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT name, role_text, description, image_url FROM team")
    rows = cursor.fetchall()
    
    team_list = []
    for row in rows:
        team_list.append({
            "name": row["name"],
            "role": row["role_text"],
            "description": row["description"],
            "image_url": row["image_url"]
        })
        
    conn.close()
    return jsonify({"team": team_list})

@app.route('/api/reviews', methods=['GET'])
def get_reviews():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 4))
    offset = (page - 1) * limit

    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 1. Дізнаємося загальну кількість відгуків
    cursor.execute("SELECT COUNT(*) FROM reviews")
    total_reviews = cursor.fetchone()[0]
    
    # 2. Захист від дублювання та зависання кнопки
    if offset >= total_reviews:
        conn.close()
        return jsonify({
            "reviews": [],
            "has_more": False
        })

    # 3. Тягнемо потрібну порцію
    cursor.execute("SELECT author_name, procedure_name, review_text FROM reviews ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))
    rows = cursor.fetchall()
    
    reviews_list = []
    for row in rows:
        reviews_list.append({
            "name": row["author_name"],
            "procedure": row["procedure_name"],
            "text": row["review_text"]
        })
        
    conn.close()
    
    # Визначаємо, чи є ще відгуки для наступної сторінки
    has_more = total_reviews > (offset + len(reviews_list))
    
    return jsonify({
        "reviews": reviews_list,
        "has_more": has_more
    })

if __name__ == '__main__':
    init_db()
    print("Сервер запущено на http://127.0.0.1:5000")
    app.run(debug=True, port=5000)