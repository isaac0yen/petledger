from app.db import connect


def top_items(n=5):
    try:
        n = int(n)
    except (TypeError, ValueError):
        raise ValueError("n must be a whole number")
    if n < 1:
        raise ValueError("n must be at least 1")
    n = min(n, 20)
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT p.name AS name, SUM(pu.quantity) AS quantity "
            "FROM purchases pu JOIN products p ON p.id = pu.product_id "
            "GROUP BY p.id, p.name ORDER BY quantity DESC, p.name ASC"
        ).fetchall()
        if not rows:
            return []
        cutoff = rows[min(n, len(rows)) - 1]["quantity"]
        return [
            {"name": row["name"], "quantity": int(row["quantity"])}
            for row in rows
            if row["quantity"] >= cutoff
        ]
    finally:
        conn.close()


def total_sales(item=None):
    conn = connect()
    try:
        item_name = str(item or "").strip()
        if item_name:
            row = conn.execute(
                "SELECT id, name FROM products WHERE LOWER(name) = LOWER(?)",
                (item_name,),
            ).fetchone()
            if not row:
                matches = conn.execute(
                    "SELECT id, name FROM products WHERE LOWER(name) LIKE LOWER(?) ORDER BY id LIMIT 2",
                    (f"%{item_name}%",),
                ).fetchall()
                if len(matches) == 1:
                    row = matches[0]
            if not row:
                raise ValueError("item not found")
            total = conn.execute(
                "SELECT COALESCE(SUM(quantity * price), 0) AS total FROM purchases WHERE product_id = ?",
                (row["id"],),
            ).fetchone()["total"]
            return round(float(total), 2)
        total = conn.execute(
            "SELECT COALESCE(SUM(quantity * price), 0) AS total FROM purchases"
        ).fetchone()["total"]
        return round(float(total), 2)
    finally:
        conn.close()
