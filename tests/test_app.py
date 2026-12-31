import os
import tempfile
import unittest
from datetime import date

from app import app


class BudgetPlannerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database = app.config["DATABASE"]
        self.original_testing = app.config["TESTING"]
        app.config.update(
            DATABASE=os.path.join(self.temp_dir.name, "test.db"),
            TESTING=True,
            SECRET_KEY="test-secret",
        )
        self.client = app.test_client()
        self.client.get("/")

    def tearDown(self):
        app.config["DATABASE"] = self.original_database
        app.config["TESTING"] = self.original_testing
        self.temp_dir.cleanup()

    def register(self, name, email):
        return self.client.post(
            "/register",
            data={"name": name, "email": email, "password": "password123"},
        )

    def add_expense(self, title):
        return self.client.post(
            "/transactions/add",
            data={
                "kind": "expense",
                "title": title,
                "category": "Food",
                "amount": "125.50",
                "transaction_date": date.today().isoformat(),
            },
        )

    def test_student_can_manage_budget_goals_and_export_report(self):
        self.register("A Student", "student@example.com")
        self.assertEqual(self.client.get("/dashboard").status_code, 200)
        self.add_expense("Lunch")
        self.assertIn(b"Lunch", self.client.get("/transactions").data)

        self.client.post("/budget", data={"monthly_budget": "12000"})
        self.client.post(
            "/goals",
            data={"name": "Laptop", "target": "50000", "saved": "2000"},
        )
        self.assertIn(b"Laptop", self.client.get("/goals").data)
        self.assertEqual(self.client.post("/goals/1/contribute", data={"amount": "500"}).status_code, 302)
        self.assertEqual(self.client.get("/reports").status_code, 200)

        export = self.client.get("/reports/export")
        self.assertEqual(export.mimetype, "text/csv")
        self.assertIn(b"Lunch", export.data)

    def test_accounts_cannot_read_or_delete_another_students_transactions(self):
        self.register("Student One", "one@example.com")
        self.add_expense("Private lunch")
        self.client.post("/logout")

        self.register("Student Two", "two@example.com")
        self.assertNotIn(b"Private lunch", self.client.get("/transactions").data)
        self.client.post("/transactions/1/delete")
        self.client.post("/logout")

        self.client.post(
            "/login",
            data={"email": "one@example.com", "password": "password123"},
        )
        self.assertIn(b"Private lunch", self.client.get("/transactions").data)

    def test_invalid_and_future_dated_transactions_are_not_saved(self):
        self.register("A Student", "student@example.com")
        response = self.client.post(
            "/transactions/add",
            data={
                "kind": "expense",
                "title": "Invalid expense",
                "category": "Food",
                "amount": "-10",
                "transaction_date": date.today().isoformat(),
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(b"Invalid expense", self.client.get("/transactions").data)

        response = self.client.post(
            "/transactions/add",
            data={
                "kind": "expense",
                "title": "Tomorrow",
                "category": "Food",
                "amount": "10",
                "transaction_date": "2999-01-01",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(b"Tomorrow", self.client.get("/transactions").data)


if __name__ == "__main__":
    unittest.main()
