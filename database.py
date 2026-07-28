import sqlite3

def init_db():
    """Baza va jadvallarni yaratish"""
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT,
            username TEXT,
            mode TEXT DEFAULT 'standard',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_user(user_id: int, first_name: str, username: str):
    """Foydalanuvchini bazaga qo'shish yoki yangilash"""
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO users (user_id, first_name, username)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            first_name=excluded.first_name,
            username=excluded.username
    ''', (user_id, first_name, username))
    conn.commit()
    conn.close()

def set_user_mode(user_id: int, mode: str):
    """Foydalanuvchining AI rejimini saqlash"""
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET mode = ? WHERE user_id = ?', (mode, user_id))
    conn.commit()
    conn.close()

def get_user_mode(user_id: int) -> str:
    """Foydalanuvchining rejimini olish"""
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute('SELECT mode FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else "standard"

def get_total_users_count() -> int:
    """Admin uchun: Jami foydalanuvchilar soni"""
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM users')
    count = cursor.fetchone()[0]
    conn.close()
    return count