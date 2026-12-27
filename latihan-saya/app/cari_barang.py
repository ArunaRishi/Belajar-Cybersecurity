def cari_barang_berbahaya(conn, keyword):
    # SUDAH DIPERBAIKI: sekarang memakai parameterized query (?)
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",)).fetchall()

def cari_barang_aman(conn, keyword):
    # AMAN: memakai parameterized query (?)
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",)).fetchall()
