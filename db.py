import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def get_connection():
    """Membuka koneksi baru ke database MySQL/MariaDB."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[DB ERROR] Gagal konek ke database: {e}")
        return None


def query(sql, params=None, fetch=True, many=False):
    """
    Menjalankan query SQL.
    - fetch=True  -> mengembalikan hasil SELECT (list of dict)
    - fetch=False -> untuk INSERT/UPDATE/DELETE, mengembalikan lastrowid
    """
    conn = get_connection()
    if conn is None:
        return [] if fetch else None

    result = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())

        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid

        cursor.close()
    except Error as e:
        print(f"[DB ERROR] Query gagal: {e}")
        result = [] if fetch else None
    finally:
        conn.close()

    return result
