import sqlite3
import os

DB_NAME = 'data.db'

def get_db_connection():
    """
    Veritabanı bağlantısı oluşturur ve satırları sözlük benzeri erişim için yapılandırır.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    schema.sql dosyasını kullanarak veritabanını ilklendirir.
    """
    if not os.path.exists(DB_NAME):
        conn = get_db_connection()
        with open('schema.sql', 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        print("Veritabanı başarıyla oluşturuldu ve ilklendirildi.")
    else:
        print("Veritabanı zaten mevcut.")

def query_db(query, args=(), one=False):
    """
    Veritabanı üzerinde sorgu çalıştırır ve sonuçları döner.
    """
    conn = get_db_connection()
    cur = conn.execute(query, args)
    rv = cur.fetchall()
    conn.commit()
    conn.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=()):
    """
    Veritabanı üzerinde INSERT, UPDATE, DELETE işlemleri çalıştırır.
    """
    try:
        conn = get_db_connection()
        conn.execute(query, args)
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Veritabanı hatası: {e}")
        return False

if __name__ == '__main__':
    init_db()
