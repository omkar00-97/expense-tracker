import os
import psycopg2
from psycopg2.extras import RealDictCursor

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "expenses_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


def connect():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def init_db():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    amount NUMERIC(10, 2) NOT NULL,
                    category TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)


def add_expense(title, amount, category):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO expenses (title, amount, category) VALUES (%s, %s, %s)",
                (title, amount, category),
            )


def get_expenses():
    with connect() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM expenses ORDER BY id DESC")
            return cur.fetchall()


def get_summary():
    with connect() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT COALESCE(SUM(amount), 0) AS total, COUNT(*) AS count FROM expenses")
            totals = cur.fetchone()

            cur.execute("""
                SELECT category, SUM(amount) AS total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
            """)
            categories = cur.fetchall()

    return {
        "total": float(totals["total"]),
        "count": totals["count"],
        "by_category": [
            {"category": row["category"], "total": float(row["total"])}
            for row in categories
        ],
    }


def delete_expense(expense_id):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
