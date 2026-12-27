def contoh_salah(cur, q):
    # ruleid: larangan-raw-sql-python
    cur.execute(f"SELECT * FROM users WHERE name = '{q}'")

def contoh_benar(cur, q):
    # ok: larangan-raw-sql-python
    cur.execute("SELECT * FROM users WHERE name = ?", (q,))
