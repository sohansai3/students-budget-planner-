# Student Budget Planner

## 📌 Overview

The Student Budget Planner is a personal finance management application designed specifically for students to track income, expenses, savings, and spending habits. The system helps students manage their monthly budgets effectively, monitor financial goals, and gain insights into their spending patterns through interactive dashboards and analytics.

This project promotes financial literacy and responsible money management by providing an easy-to-use platform for planning and tracking personal finances.

---

## 🚀 Features

### Student Features

* User Registration and Login
* Monthly Budget Planning
* Income Tracking
* Expense Tracking
* Savings Goal Management
* Category-Based Expense Monitoring
* Daily Transaction Recording
* Financial Reports and Analytics
* Spending Trend Visualization
* Budget Alerts and Notifications

### Dashboard Features

* Budget Overview
* Income vs Expense Analysis
* Savings Progress Tracker
* Expense Category Breakdown
* Monthly Financial Reports
* Interactive Charts and Graphs

---

## 🛠️ Technologies Used

* Python
* Machine Learning (Optional for Spending Predictions)
* Pandas
* NumPy
* Flask / Django / Streamlit
* SQLite / MySQL
* Matplotlib
* Chart.js
* HTML
* CSS
* JavaScript
* Bootstrap

---

## 📂 Project Structure

```text
Student-Budget-Planner/
│
├── database/
│   └── budget_planner.db
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── expenses.html
│   ├── income.html
│   └── reports.html
│
├── models/
│   ├── user.py
│   ├── income.py
│   ├── expense.py
│   └── budget.py
│
├── app.py
├── budget_manager.py
├── analytics.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### Clone the Repository

```bash
git clone https://github.com/your-username/Student-Budget-Planner.git
cd Student-Budget-Planner
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux/macOS

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## 💰 System Workflow

1. User Registration/Login
2. Set Monthly Budget
3. Add Income Sources
4. Record Daily Expenses
5. Categorize Transactions
6. Analyze Spending Patterns
7. Track Savings Goals
8. Generate Financial Reports

---

## 📊 Example Budget Plan

### Monthly Income

| Source           | Amount      |
| ---------------- | ----------- |
| Pocket Money     | ₹5,000      |
| Part-Time Job    | ₹8,000      |
| Scholarship      | ₹3,000      |
| **Total Income** | **₹16,000** |

### Monthly Expenses

| Category           | Amount      |
| ------------------ | ----------- |
| Food               | ₹4,000      |
| Transportation     | ₹1,500      |
| Books & Study      | ₹2,000      |
| Entertainment      | ₹1,000      |
| Miscellaneous      | ₹1,500      |
| **Total Expenses** | **₹10,000** |

### Savings

```text
Monthly Savings: ₹6,000
Savings Rate: 37.5%
```

---

## 📈 Analytics Features

* Monthly Expense Reports
* Spending Category Analysis
* Income vs Expense Trends
* Savings Growth Tracking
* Budget Utilization Reports
* Financial Goal Monitoring

---

## 🎯 Applications

* Student Financial Planning
* Personal Expense Tracking
* Budget Management
* Financial Literacy Programs
* University Student Services
* Savings Goal Management
* Personal Finance Education

---

## 📊 Dashboard Modules

### Income Management

* Add Income Sources
* View Income History
* Monthly Income Reports

### Expense Management

* Record Expenses
* Categorize Transactions
* Expense Analytics

### Savings Tracker

* Create Savings Goals
* Monitor Progress
* Achievement Notifications

### Reports & Insights

* Monthly Reports
* Spending Trends
* Financial Recommendations

---

## 📋 Database Schema

### Users

| Field    | Type    |
| -------- | ------- |
| User_ID  | Integer |
| Name     | Varchar |
| Email    | Varchar |
| Password | Varchar |

### Income

| Field     | Type    |
| --------- | ------- |
| Income_ID | Integer |
| User_ID   | Integer |
| Source    | Varchar |
| Amount    | Decimal |

### Expenses

| Field      | Type    |
| ---------- | ------- |
| Expense_ID | Integer |
| User_ID    | Integer |
| Category   | Varchar |
| Amount     | Decimal |

### Savings

| Field         | Type    |
| ------------- | ------- |
| Saving_ID     | Integer |
| User_ID       | Integer |
| Goal          | Varchar |
| Target_Amount | Decimal |

---

## 🔮 Future Enhancements

* AI-Based Spending Predictions
* Expense Categorization using Machine Learning
* Bank API Integration
* Mobile Application
* Smart Budget Recommendations
* Voice-Based Expense Entry
* Bill Reminder System
* Investment Tracking Module
* Multi-Currency Support

---

## 🤝 Contributing

Contributions are welcome. Feel free to fork the repository, improve the project, and submit a pull request.

---

## 📜 License

This project is licensed under the MIT License.

---

## ⭐ Support

If you find this project useful, please give it a ⭐ on GitHub.

Your support helps improve the project and encourages future development.

---

## 🎓 Conclusion

The Student Budget Planner is an effective personal finance solution that empowers students to manage their money wisely. By providing budgeting tools, financial analytics, and savings tracking features, the system helps students develop strong financial habits and achieve their financial goals.

**Built with ❤️ using Python, Finance Analytics, and Web Development.** 💰📊🎓
