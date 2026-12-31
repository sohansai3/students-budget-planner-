# Pennywise - Student Budget Planner

Pennywise is a personal finance dashboard designed for students. Track monthly income and expenses, set a spending budget, review category breakdowns, and save toward personal goals. Each account's financial data is private to that user.

## Features

- Student account registration and login
- Monthly budget planning with spending alerts
- Income and expense records with dates and categories
- Dashboard summary and six-month income/expense chart
- Savings goals with progress tracking and contributions
- Monthly reports with downloadable CSV export
- Responsive desktop and mobile layouts
- SQLite database initialized automatically

## Run locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Visit [http://127.0.0.1:5000](http://127.0.0.1:5000), then create an account.

The app creates `database/budget_planner.db` on first run. For deployments, set a unique `SECRET_KEY` environment variable. `FLASK_DEBUG=1` enables Flask debug mode for local development.

New accounts start with an empty transaction history and a default monthly budget of ₹10,000.

## Project structure

```text
app.py
requirements.txt
database/                 # SQLite database created at runtime
static/
  css/style.css
  js/dashboard.js
templates/
```

## Notes

This is a budgeting and financial-literacy tool. It does not connect to banks or process payments. Amounts are displayed in Indian rupees (₹).
