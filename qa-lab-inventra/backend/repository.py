"""Inventra Lab - Database & Repository Layer.

CATATAN LAB: File ini SENGAJA memiliki 1 celah keamanan Raw SQL (SQL Injection)
pada fungsi search_items() untuk bahan praktik Modul 2 (Semgrep SAST).
"""

import os
import sqlite3
from pathlib import Path

DB_PATH = Path(
    os.getenv("INVENTRA_DB_PATH", str(Path(__file__).resolve().parent.parent / "inventra_lab.db"))
)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.execute("PRAGMA journal_mode = WAL;")
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL,
            qty INTEGER NOT NULL,
            note TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_by TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    # Seed akun QA lab (khusus pembelajaran lokal)
    seed_users = [
        ("qa_staff", "StaffLab123!", "staff"),
        ("qa_staff2", "StaffLab456!", "staff"),
        ("qa_manager", "ManagerLab123!", "manager"),
    ]
    for username, password, role in seed_users:
        cur.execute(
            "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, password, role),
        )

    seed_items = [
        ("INV-LT-001", "Laptop Kerja 14 Inci", 25),
        ("INV-MN-002", "Monitor IPS 27 Inci", 15),
        ("INV-KB-003", "Keyboard Mekanik", 40),
    ]
    for sku, name, stock in seed_items:
        cur.execute(
            "INSERT OR IGNORE INTO items (sku, name, stock) VALUES (?, ?, ?)",
            (sku, name, stock),
        )

    conn.commit()
    conn.close()


def find_user(username: str, password: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def list_items():
    conn = get_connection()
    rows = conn.execute("SELECT id, sku, name, stock FROM items ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_item(sku: str, name: str, stock: int):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO items (sku, name, stock) VALUES (?, ?, ?)",
            (sku, name, stock),
        )
        conn.commit()
        new_id = cur.lastrowid
        return {"id": new_id, "sku": sku, "name": name, "stock": stock}
    finally:
        conn.close()


def search_items(keyword: str):
    """[FIXED - MODUL 2] Menggunakan parameterized query (?) agar aman dari SQL Injection."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, sku, name, stock FROM items WHERE name LIKE ?",
        (f"%{keyword}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_order(sku: str, qty: int, note: str, created_by: str):
    conn = get_connection()
    try:
        cur = conn.cursor()
        item = cur.execute("SELECT id, stock FROM items WHERE sku = ?", (sku,)).fetchone()
        if not item:
            return None, "SKU tidak ditemukan"
        if item["stock"] < qty:
            return None, "Stok tidak mencukupi"

        cur.execute("UPDATE items SET stock = stock - ? WHERE sku = ?", (qty, sku))
        cur.execute(
            "INSERT INTO orders (sku, qty, note, status, created_by) VALUES (?, ?, ?, 'PENDING', ?)",
            (sku, qty, note, created_by),
        )
        order_id = cur.lastrowid
        conn.commit()
        row = cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return dict(row), None
    finally:
        conn.close()


def get_order(order_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def approve_order(order_id: int):
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not row:
        conn.close()
        return None
    cur.execute("UPDATE orders SET status = 'APPROVED' WHERE id = ?", (order_id,))
    conn.commit()
    updated = cur.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()
    return dict(updated)
