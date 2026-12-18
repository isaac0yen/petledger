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


def top_customers(n=5):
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
            "SELECT pu.username AS customer, COUNT(DISTINCT pu.created_at) AS purchases, "
            "SUM(pu.quantity) AS items, SUM(pu.quantity * pu.price) AS total_spent "
            "FROM purchases pu GROUP BY pu.username "
            "ORDER BY purchases DESC, items DESC, total_spent DESC, customer ASC"
        ).fetchall()
        if not rows:
            return []
        cutoff = rows[min(n, len(rows)) - 1]["purchases"]
        return [
            {
                "customer": row["customer"],
                "purchases": int(row["purchases"]),
                "items": int(row["items"]),
                "total_spent": round(float(row["total_spent"]), 2),
            }
            for row in rows
            if row["purchases"] >= cutoff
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
