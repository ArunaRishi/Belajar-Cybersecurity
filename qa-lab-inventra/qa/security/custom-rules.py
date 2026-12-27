# File Unit Test untuk Aturan Semgrep (Modul 2)
# Jalankan dengan: semgrep --test --config qa/security/custom-rules.yaml qa/security/custom-rules.py


def contoh_rentan(conn, keyword):
    # ruleid: inventra-hindari-raw-sql-python
    return conn.execute(f"SELECT * FROM items WHERE name LIKE '%{keyword}%'")


def contoh_aman(conn, keyword):
    # ok: inventra-hindari-raw-sql-python
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",))
