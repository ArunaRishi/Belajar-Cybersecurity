def cari_barang_berbahaya(conn, keyword):
    # UJI SABOTASE PR: Sengaja sisipkan Raw SQL agar diblokir Stage 1 + SARIF
    return conn.execute(f"SELECT * FROM items WHERE name LIKE '%{keyword}%'").fetchall()

def cari_barang_aman(conn, keyword):
    return conn.execute("SELECT * FROM items WHERE name LIKE ?", (f"%{keyword}%",)).fetchall()
