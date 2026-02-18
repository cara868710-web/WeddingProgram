import sqlite3

def init_db():
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS guests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            khmer_money INTEGER DEFAULT 0,
            dollar_money REAL DEFAULT 0,
            address TEXT,
            other TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_guest(name, khmer, dollar, address, other):
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO guests (name, khmer_money, dollar_money, address, other)
        VALUES (?, ?, ?, ?, ?)
    ''', (name, khmer, dollar, address, other))
    conn.commit()
    conn.close()

def get_all_guests():
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM guests')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_guest_by_name(name):
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM guests WHERE name = ?', (name,))
    row = cursor.fetchone()
    conn.close()
    return row

def update_guest(guest_id, khmer, dollar, address, other):
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE guests 
        SET khmer_money = ?, dollar_money = ?, address = ?, other = ?
        WHERE id = ?
    ''', (khmer, dollar, address, other, guest_id))
    conn.commit()
    conn.close()

def delete_guest(guest_id):
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM guests WHERE id = ?', (guest_id,))
    conn.commit()
    conn.close()

def get_totals():
    conn = sqlite3.connect('wedding.db')
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*), SUM(khmer_money), SUM(dollar_money) FROM guests')
    result = cursor.fetchone()
    conn.close()
    return result if result else (0, 0, 0)
