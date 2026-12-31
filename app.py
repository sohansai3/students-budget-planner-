import csv
import io
import os
import sqlite3
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    flash,
    g,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "budget_planner.db")
CATEGORIES = [
    "Food",
    "Transportation",
    "Books & Study",
    "Housing",
    "Health",
    "Entertainment",
    "Shopping",
    "Bills",
    "Savings",
    "Miscellaneous",
]
INCOME_CATEGORIES = ["Pocket Money", "Part-Time Job", "Scholarship", "Allowance", "Other"]

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-key-change-me"),
    DATABASE=DATABASE,
)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            monthly_budget REAL NOT NULL DEFAULT 10000,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kind TEXT NOT NULL CHECK (kind IN ('income', 'expense')),
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount > 0),
            transaction_date TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS transactions_user_date
            ON transactions(user_id, transaction_date);
        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            target REAL NOT NULL CHECK (target > 0),
            saved REAL NOT NULL DEFAULT 0 CHECK (saved >= 0),
            deadline TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    db.commit()


@app.before_request
def prepare_database():
    init_db()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def current_month():
    return date.today().strftime("%Y-%m")


def last_six_months():
    month = date.today().replace(day=1)
    months = [month]
    for _ in range(5):
        month = (month - timedelta(days=1)).replace(day=1)
        months.append(month)
    return list(reversed(months))


def valid_month(value):
    try:
        return datetime.strptime(value, "%Y-%m").strftime("%Y-%m") == value
    except (TypeError, ValueError):
        return False


def user_transactions(month=None, kind=None):
    sql = "SELECT * FROM transactions WHERE user_id = ?"
    params = [session["user_id"]]
    if month:
        sql += " AND substr(transaction_date, 1, 7) = ?"
        params.append(month)
    if kind in ("income", "expense"):
        sql += " AND kind = ?"
        params.append(kind)
    sql += " ORDER BY transaction_date DESC, id DESC"
    return get_db().execute(sql, params).fetchall()


@app.context_processor
def inject_user():
    user = None
    if session.get("user_id"):
        user = get_db().execute(
            "SELECT id,name,email,monthly_budget FROM users WHERE id = ?",
            (session["user_id"],),
        ).fetchone()
    return {"current_user": user, "today": date.today().isoformat()}


@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or len(name) > 80 or "@" not in email or len(password) < 8:
            return render_template(
                "register.html",
                error="Enter your name, a valid email, and a password of at least 8 characters.",
            )
        db = get_db()
        try:
            cursor = db.execute(
                "INSERT INTO users (name,email,password) VALUES (?,?,?)",
                (name, email, generate_password_hash(password)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return render_template(
                "register.html", error="An account with that email already exists."
            )
        session.clear()
        session["user_id"] = cursor.lastrowid
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id,password FROM users WHERE email = ?", (email,)
        ).fetchone()
        if not user or not check_password_hash(user["password"], password):
            return render_template("login.html", error="Email or password is incorrect.")
        session.clear()
        session["user_id"] = user["id"]
        destination = request.args.get("next", "")
        if destination.startswith("/") and not destination.startswith("//"):
            return redirect(destination)
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    month = current_month()
    user_id = session["user_id"]
    user = db.execute(
        "SELECT monthly_budget FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    totals = db.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN kind='income' THEN amount END),0) income,
            COALESCE(SUM(CASE WHEN kind='expense' THEN amount END),0) expenses
        FROM transactions WHERE user_id=? AND substr(transaction_date,1,7)=?
        """,
        (user_id, month),
    ).fetchone()
    budget = user["monthly_budget"]
    expenses = totals["expenses"]
    percent = round(expenses / budget * 100) if budget else 0
    categories = db.execute(
        """
        SELECT category, SUM(amount) amount FROM transactions
        WHERE user_id=? AND kind='expense' AND substr(transaction_date,1,7)=?
        GROUP BY category ORDER BY amount DESC
        """,
        (user_id, month),
    ).fetchall()
    start_month = last_six_months()[0].isoformat()
    monthly_rows = db.execute(
        """
        SELECT substr(transaction_date,1,7) month,
            SUM(CASE WHEN kind='income' THEN amount ELSE 0 END) income,
            SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END) expenses
        FROM transactions WHERE user_id=? AND transaction_date >= ?
        GROUP BY substr(transaction_date,1,7) ORDER BY month
        """,
        (user_id, start_month),
    ).fetchall()
    monthly_map = {row["month"]: row for row in monthly_rows}
    monthly = [
        {
            "month": month.strftime("%b"),
            "income": monthly_map[month.strftime("%Y-%m")]["income"]
            if month.strftime("%Y-%m") in monthly_map
            else 0,
            "expenses": monthly_map[month.strftime("%Y-%m")]["expenses"]
            if month.strftime("%Y-%m") in monthly_map
            else 0,
        }
        for month in last_six_months()
    ]
    goals = db.execute(
        "SELECT * FROM savings_goals WHERE user_id=? ORDER BY deadline IS NULL, deadline LIMIT 3",
        (user_id,),
    ).fetchall()
    transactions = db.execute(
        "SELECT * FROM transactions WHERE user_id=? ORDER BY transaction_date DESC,id DESC LIMIT 6",
        (user_id,),
    ).fetchall()
    month_label = date.today().strftime("%B %Y")
    return render_template(
        "dashboard.html",
        month=month_label,
        income=totals["income"],
        expenses=expenses,
        balance=totals["income"] - expenses,
        budget=budget,
        budget_percent=percent,
        remaining=max(0, budget - expenses),
        categories=categories,
        monthly=monthly,
        goals=goals,
        transactions=transactions,
        expense_categories=CATEGORIES,
    )


def parse_transaction(form):
    kind = form.get("kind", "")
    title = form.get("title", "").strip()
    category = form.get("category", "").strip()
    raw_amount = form.get("amount", "").strip()
    transaction_date = form.get("transaction_date", "")
    note = form.get("note", "").strip()
    allowed = INCOME_CATEGORIES if kind == "income" else CATEGORIES
    try:
        amount = round(float(raw_amount), 2)
    except (TypeError, ValueError):
        amount = 0
    try:
        parsed_date = date.fromisoformat(transaction_date)
    except (TypeError, ValueError):
        parsed_date = None
    if (
        kind not in ("income", "expense")
        or not title
        or len(title) > 100
        or category not in allowed
        or amount <= 0
        or amount > 100000000
        or not parsed_date
        or parsed_date > date.today()
    ):
        raise ValueError("Enter a title, valid category, positive amount, and date not in the future.")
    return kind, title, category, amount, parsed_date.isoformat(), note[:300]


@app.route("/transactions")
@login_required
def transactions():
    month = request.args.get("month", current_month())
    if not valid_month(month):
        month = current_month()
    kind = request.args.get("kind")
    if kind not in ("income", "expense"):
        kind = ""
    rows = user_transactions(month, kind)
    totals = get_db().execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN kind='income' THEN amount ELSE 0 END),0) income,
            COALESCE(SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END),0) expenses
        FROM transactions WHERE user_id=? AND substr(transaction_date,1,7)=?
        """,
        (session["user_id"], month),
    ).fetchone()
    return render_template(
        "transactions.html",
        transactions=rows,
        month=month,
        kind=kind,
        income=totals["income"],
        expenses=totals["expenses"],
        expense_categories=CATEGORIES,
        income_categories=INCOME_CATEGORIES,
    )


@app.route("/transactions/add", methods=["POST"])
@login_required
def add_transaction():
    try:
        transaction = parse_transaction(request.form)
    except ValueError as error:
        flash(str(error), "error")
        return redirect(request.referrer or url_for("transactions"))
    db = get_db()
    db.execute(
        """
        INSERT INTO transactions
            (user_id,kind,title,category,amount,transaction_date,note)
        VALUES (?,?,?,?,?,?,?)
        """,
        (session["user_id"], *transaction),
    )
    db.commit()
    flash("Transaction added.", "success")
    return redirect(request.referrer or url_for("transactions"))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
@login_required
def delete_transaction(transaction_id):
    db = get_db()
    cursor = db.execute(
        "DELETE FROM transactions WHERE id=? AND user_id=?",
        (transaction_id, session["user_id"]),
    )
    db.commit()
    flash("Transaction deleted." if cursor.rowcount else "Transaction not found.", "success")
    return redirect(request.referrer or url_for("transactions"))


@app.route("/budget", methods=["GET", "POST"])
@login_required
def budget():
    db = get_db()
    if request.method == "POST":
        try:
            amount = round(float(request.form.get("monthly_budget", "")), 2)
        except (ValueError, TypeError):
            amount = 0
        if amount <= 0 or amount > 100000000:
            flash("Set a monthly budget greater than zero.", "error")
        else:
            db.execute(
                "UPDATE users SET monthly_budget=? WHERE id=?",
                (amount, session["user_id"]),
            )
            db.commit()
            flash("Monthly budget updated.", "success")
            return redirect(url_for("budget"))
    user = db.execute(
        "SELECT monthly_budget FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()
    spending = db.execute(
        """
        SELECT category,SUM(amount) amount FROM transactions
        WHERE user_id=? AND kind='expense' AND substr(transaction_date,1,7)=?
        GROUP BY category ORDER BY amount DESC
        """,
        (session["user_id"], current_month()),
    ).fetchall()
    return render_template("budget.html", budget=user["monthly_budget"], spending=spending)


@app.route("/goals", methods=["GET", "POST"])
@login_required
def goals():
    db = get_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        deadline = request.form.get("deadline", "").strip() or None
        try:
            target = round(float(request.form.get("target", "")), 2)
            saved = round(float(request.form.get("saved", "0") or 0), 2)
            if deadline and date.fromisoformat(deadline) < date.today():
                raise ValueError
        except (TypeError, ValueError):
            flash("Enter a valid target, starting amount, and future deadline.", "error")
            return redirect(url_for("goals"))
        if not name or len(name) > 100 or target <= 0 or saved < 0 or target > 100000000:
            flash("Enter a goal name and positive target amount.", "error")
            return redirect(url_for("goals"))
        db.execute(
            "INSERT INTO savings_goals (user_id,name,target,saved,deadline) VALUES (?,?,?,?,?)",
            (session["user_id"], name, target, saved, deadline),
        )
        db.commit()
        flash("Savings goal created.", "success")
        return redirect(url_for("goals"))
    rows = db.execute(
        "SELECT * FROM savings_goals WHERE user_id=? ORDER BY deadline IS NULL, deadline",
        (session["user_id"],),
    ).fetchall()
    return render_template("goals.html", goals=rows)


@app.route("/goals/<int:goal_id>/contribute", methods=["POST"])
@login_required
def contribute_goal(goal_id):
    try:
        amount = round(float(request.form.get("amount", "")), 2)
    except (ValueError, TypeError):
        amount = 0
    if amount <= 0 or amount > 100000000:
        flash("Enter a contribution greater than zero.", "error")
        return redirect(url_for("goals"))
    db = get_db()
    cursor = db.execute(
        "UPDATE savings_goals SET saved=saved+? WHERE id=? AND user_id=?",
        (amount, goal_id, session["user_id"]),
    )
    db.commit()
    flash("Contribution added." if cursor.rowcount else "Savings goal not found.", "success")
    return redirect(url_for("goals"))


@app.route("/goals/<int:goal_id>/delete", methods=["POST"])
@login_required
def delete_goal(goal_id):
    db = get_db()
    cursor = db.execute(
        "DELETE FROM savings_goals WHERE id=? AND user_id=?",
        (goal_id, session["user_id"]),
    )
    db.commit()
    flash("Savings goal deleted." if cursor.rowcount else "Savings goal not found.", "success")
    return redirect(url_for("goals"))


@app.route("/reports")
@login_required
def reports():
    month = request.args.get("month", current_month())
    if not valid_month(month):
        month = current_month()
    rows = user_transactions(month)
    income = sum(row["amount"] for row in rows if row["kind"] == "income")
    expenses = sum(row["amount"] for row in rows if row["kind"] == "expense")
    category_rows = get_db().execute(
        """
        SELECT category,SUM(amount) amount FROM transactions
        WHERE user_id=? AND kind='expense' AND substr(transaction_date,1,7)=?
        GROUP BY category ORDER BY amount DESC
        """,
        (session["user_id"], month),
    ).fetchall()
    budget = get_db().execute(
        "SELECT monthly_budget FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()["monthly_budget"]
    return render_template(
        "reports.html",
        month=month,
        transactions=rows,
        income=income,
        expenses=expenses,
        savings=income - expenses,
        categories=category_rows,
        budget=budget,
        budget_percent=round(expenses / budget * 100) if budget else 0,
    )


@app.route("/reports/export")
@login_required
def export_report():
    month = request.args.get("month", current_month())
    if not valid_month(month):
        month = current_month()
    rows = user_transactions(month)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Type", "Title", "Category", "Amount (INR)", "Note"])
    for row in rows:
        writer.writerow(
            [
                row["transaction_date"],
                row["kind"].title(),
                row["title"],
                row["category"],
                f'{row["amount"]:.2f}',
                row["note"],
            ]
        )
    response = make_response("\ufeff" + output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = f'attachment; filename="budget-report-{month}.csv"'
    return response


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
