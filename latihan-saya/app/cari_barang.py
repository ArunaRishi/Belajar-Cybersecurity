def cari_barang_berbahaya(conn, keyword):
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",)).fetchall()

def cari_barang_aman(conn, keyword):
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",)).fetchall()
