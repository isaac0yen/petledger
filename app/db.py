import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "petledger.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    description TEXT NOT NULL,
    image_url TEXT NOT NULL,
    image_credit TEXT NOT NULL,
    image_credit_url TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_purchases_username_created
    ON purchases (username, created_at);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def list_products():
    conn = connect()
    rows = conn.execute("SELECT * FROM products ORDER BY id").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_product(product_id):
    conn = connect()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def clean_items(items):
    merged = {}
    for item in items:
        try:
            product_id = int(item.get("product_id"))
            quantity = int(item.get("quantity"))
        except (AttributeError, TypeError, ValueError):
            raise ValueError("Your cart has an invalid item.")
        if quantity < 1 or quantity > 99:
            raise ValueError("Quantities must be between 1 and 99.")
        merged[product_id] = merged.get(product_id, 0) + quantity
        if merged[product_id] > 99:
            raise ValueError("Quantities must be between 1 and 99.")
    return merged


def place_order(username, items):
    username = str(username or "").strip()
    if not username or len(username) > 40:
        return {"ok": False, "error": "Please enter your name."}
    if not isinstance(items, list) or not items:
        return {"ok": False, "error": "Your cart is empty."}
    try:
        merged = clean_items(items)
    except ValueError as error:
        return {"ok": False, "error": str(error)}
    conn = connect()
    try:
        prices = {}
        for product_id in merged:
            row = conn.execute("SELECT id, price FROM products WHERE id = ?", (product_id,)).fetchone()
            if not row:
                return {"ok": False, "error": "One item in your cart is no longer available."}
            prices[product_id] = row["price"]
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for product_id, quantity in merged.items():
            conn.execute(
                "INSERT INTO purchases (username, product_id, quantity, price, created_at) VALUES (?, ?, ?, ?, ?)",
                (username, product_id, quantity, prices[product_id], created_at),
            )
        conn.commit()
        return {"ok": True, "created_at": created_at}
    except Exception:
        conn.rollback()
        return {"ok": False, "error": "Could not place order. Please try again."}
    finally:
        conn.close()


def format_time(value):
    try:
        stamp = datetime.fromisoformat(value)
        return stamp.strftime("%d %b %Y, %H:%M UTC")
    except ValueError:
        return value


def list_orders(username):
    username = str(username or "").strip()
    if not username:
        return []
    conn = connect()
    rows = conn.execute(
        "SELECT p.name, pu.product_id, pu.quantity, pu.price, pu.created_at "
        "FROM purchases pu JOIN products p ON p.id = pu.product_id "
        "WHERE pu.username = ? ORDER BY pu.created_at DESC, pu.id DESC",
        (username,),
    ).fetchall()
    conn.close()
    orders = []
    by_time = {}
    for row in rows:
        key = row["created_at"]
        if key not in by_time:
            order = {"created_at": key, "display_time": format_time(key), "items": [], "total": 0.0}
            by_time[key] = order
            orders.append(order)
        subtotal = round(row["quantity"] * row["price"], 2)
        by_time[key]["items"].append({
            "product_id": row["product_id"],
            "name": row["name"],
            "quantity": row["quantity"],
            "price": row["price"],
            "subtotal": subtotal,
        })
        by_time[key]["total"] = round(by_time[key]["total"] + subtotal, 2)
    return orders


def clear_purchases():
    conn = connect()
    conn.execute("DELETE FROM purchases")
    conn.commit()
    conn.close()
