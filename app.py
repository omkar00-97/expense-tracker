import os
from flask import Flask, redirect, render_template, request

import cache
import db

app = Flask(__name__)
CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Other"]


@app.route("/")
def index():
    expenses = db.get_expenses()

    # Try reading the summary from Redis first
    try:
        summary = cache.get_summary()
        if summary:
            cache_status = "HIT"
        else:
            summary = db.get_summary()
            cache.save_summary(summary)
            cache_status = "MISS"
    except Exception:
        # If Redis is down, fall back to Postgres
        summary = db.get_summary()
        cache_status = "OFF"

    return render_template(
        "index.html",
        expenses=expenses,
        summary=summary,
        categories=CATEGORIES,
        cache_status=cache_status,
        db_host=db.DB_HOST,
        redis_host=cache.REDIS_HOST,
    )


@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"].strip()
    amount = float(request.form["amount"])
    category = request.form["category"]

    if title and amount >= 0:
        db.add_expense(title, amount, category)
        try:
            cache.clear_summary()
        except Exception:
            pass

    return redirect("/")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete(expense_id):
    db.delete_expense(expense_id)
    try:
        cache.clear_summary()
    except Exception:
        pass

    return redirect("/")


@app.route("/cache/clear", methods=["POST"])
def clear_cache():
    try:
        cache.clear_summary()
    except Exception:
        pass

    return redirect("/")


if __name__ == "__main__":
    db.init_db()
    port = int(os.getenv("PORT", "5000"))
    # 0.0.0.0 lets Docker expose this port to your browser
    app.run(host="0.0.0.0", port=port)
