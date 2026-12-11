# AI-Based Smart Expense Tracker

An intelligent, full-stack personal finance and smart expense tracking web application powered by **Python**, **Flask**, **SQLite**, and **Scikit-learn**.

Developed following modern software engineering principles, secure coding standards, and machine learning pipelines. Suitable for university and college-level software engineering project demonstrations, viva evaluations, and real-world personal finance management.

---

## 1. Key Features

- **Module 1: User Authentication**: Secure registration, login, logout, PBKDF2/SHA-256 password hashing, CSRF protection, session management, and strict multi-tenant data isolation.
- **Module 2: Real-Time Financial Dashboard**: All-time balance, monthly income, monthly expenses, savings rate, budget alerts, 6-month historical trends, and interactive Chart.js visualizations.
- **Module 3: Expense Management (CRUD)**: Add, edit, filter, search, sort, and paginate income and expense transactions across 13 predefined categories and multiple payment methods.
- **Module 4: AI Automatic Expense Categorization**: Natural Language Processing (NLP) text classification using **TF-IDF Vectorization** + **Multinomial Naive Bayes** to auto-predict categories in real time as users type descriptions.
- **Module 5: AI Expense Prediction**: Multi-period historical trend analysis using **Random Forest Regression** to forecast next month's spending and category-wise allocations with interactive projection charts.
- **Module 6: AI Spending Analysis & Habit Detection**: Identifies highest/lowest spending categories, average daily/monthly burn rate, month-over-month surges, and recurring purchase habits.
- **Module 7: Unusual Expense & Anomaly Detection**: Unsupervised anomaly detection powered by **Isolation Forest** and statistical deviation thresholds to detect anomalous spikes (e.g. sudden large purchases) for review without false fraud accusations.
- **Module 8: Smart Budget Management**: Monthly overall and category-specific budget limits with color-coded utilization progress indicators (On Track <80%, Near Limit 80-100%, Exceeded >100%).
- **Module 9: AI Saving Recommendations**: Rule- and data-driven financial advice engine generating personalized, numbers-backed suggestions to help users reach their savings goals.
- **Module 10: Reports & Multi-Format Export**: Custom timeframe filtering (This Month, Last Month, This Week, This Year, Custom Date Range), itemized ledgers, instant **CSV downloads**, and **PDF financial statements** generated with ReportLab.

---

## 2. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, JavaScript (ES6+), Chart.js |
| **Backend** | Python 3.12, Flask Framework 3.0.3, Jinja2 |
| **Database** | SQLite, SQLAlchemy ORM |
| **Security & Auth** | Flask-Login, Flask-WTF (CSRF), Werkzeug Security |
| **Machine Learning & AI** | Scikit-learn, Pandas, NumPy, Joblib, TF-IDF Vectorizer, Multinomial Naive Bayes, Random Forest Regressor, Isolation Forest |
| **Document Generation**| ReportLab (PDF generator), Python CSV module |

---

## 3. Project Directory Structure

```
d:\aiexpensetrac\
│
├── app.py                      # Flask Application Factory & extension initialization
├── config.py                   # Centralized configuration (Database URI, CSRF, Secret Keys)
├── forms.py                    # Flask-WTF Form definitions with server-side validation
├── requirements.txt            # Production-pinned Python dependencies
├── seed_demo_data.py           # Database seeder for instant, rich project demonstration
├── README.md                   # Complete architectural guide & documentation
│
├── models/                     # Database Models (SQLAlchemy ORM)
│   ├── __init__.py
│   └── database.py             # User, Transaction, Budget, and AIInsight entities
│
├── routes/                     # Blueprint Architecture
│   ├── __init__.py
│   ├── auth.py                 # Registration, login, logout, profile updates
│   ├── dashboard.py            # Summary KPIs, budget warnings, Chart.js API
│   ├── transactions.py         # Full transaction CRUD, filtering, pagination
│   ├── budgets.py              # Budget thresholds, real-time spend tracking
│   ├── analytics.py            # AI Insights, predictions, live categorization API
│   └── reports.py              # Statement generation, CSV and ReportLab PDF export
│
├── ai/                         # Machine Learning Modules
│   ├── __init__.py
│   ├── categorizer.py          # TF-IDF + Multinomial Naive Bayes classifier
│   ├── predictor.py            # Random Forest Regressor for monthly forecasts
│   ├── anomaly_detector.py     # Isolation Forest for unusual spending spikes
│   ├── recommendations.py      # Behavioral spending analysis & saving recommendations
│   └── train_models.py         # Model training pipeline script
│
├── datasets/                   # Training Data
│   └── sample_transactions.csv # Labeled transaction descriptions across categories
│
├── saved_models/               # Serialized ML Artifacts
│   └── categorizer.joblib      # Pre-trained NLP classification pipeline
│
├── templates/                  # Jinja2 HTML5 UI Templates
│   ├── base.html               # Responsive master layout with navigation & alerts
│   ├── login.html              # Modern authentication sign-in
│   ├── register.html           # User account creation
│   ├── profile.html            # Profile details and password change
│   ├── dashboard.html          # Fintech dashboard with KPI cards and charts
│   ├── transactions.html       # Transaction history ledger with filter toolbar
│   ├── add_transaction.html    # Income/Expense entry form with AI category suggestion
│   ├── budgets.html            # Smart budget management and progress bars
│   ├── ai_insights.html        # Anomaly detection, habit breakdown, and AI recommendations
│   ├── predictions.html        # Future spending forecast graph and allocations
│   └── reports.html            # Periodic statement and PDF/CSV download center
│
├── static/                     # Static Web Assets
│   ├── css/
│   │   └── style.css           # Custom Fintech UI styles (Navy & Indigo theme)
│   └── js/
│       └── dashboard.js        # Dynamic Chart.js visualizations
│
├── instance/
│   └── expense_tracker.db      # SQLite relational database
│
└── tests/
    ├── test_phase2.py          # Database ORM and relationship tests
    ├── test_phase3.py          # Authentication and session tests
    ├── test_phase4_5.py        # Transaction CRUD and budget tests
    ├── test_phase6.py          # AI models and prediction tests
    ├── test_phase7.py          # Reports, CSV, and PDF export tests
    └── test_phase8_full.py     # Comprehensive 10-point E2E integration test
```

---

## 4. Setup & Installation

### Step 1: Clone or Navigate to Project Directory
```powershell
cd d:\aiexpensetrac
```

### Step 2: Set Up Python Virtual Environment
```powershell
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux / macOS:
source venv/bin/activate
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Populate Demonstration Data (Recommended)
To immediately populate the application with a multi-month historical dataset, demo transactions, and budget alerts:
```powershell
python seed_demo_data.py
```
> **Pre-configured Demo Credentials:**
> - **Email**: `demo@example.com`
> - **Password**: `Demo@1234`

### Step 5: Start the Web Application
```powershell
python app.py
```
Open your web browser and visit: **`http://127.0.0.1:5000`**

---

## 5. College Project Demonstration Guide

When presenting this project to professors, evaluators, or in viva examinations, follow this demonstration workflow:

1. **Sign In**:
   - Log in using `demo@example.com` / `Demo@1234` (or register a fresh account).
2. **Dashboard Overview**:
   - Highlight that statistics (Total Income, Total Expenses, Available Balance, Savings Rate) are computed live from the SQLite database.
   - Point out the interactive **Chart.js** 6-month trends and current month expense doughnut breakdown.
   - Show the dynamic **Budget Exceeded Warning** banner for over-limit categories.
3. **Transaction Management & AI Auto-Categorization**:
   - Navigate to **Transactions** -> **Add Transaction**.
   - Type *"Zomato butter chicken delivery"* in the description box.
   - Observe how the **AI Auto-Categorization** engine suggests **Food** with confidence scoring.
   - Try typing *"Uber cab ride to railway station"* -> auto-suggests **Transportation**.
   - Try typing *"Electricity bill"* -> auto-suggests **Utilities**.
4. **AI Financial Insights & Anomaly Detection**:
   - Navigate to **AI Insights & Habits**.
   - Show the **Isolation Forest Unusual Spending Detection** table: point out how the ₹32,000 Apple iPad purchase was flagged because it is 3.5x higher than normal shopping averages.
   - Point out that it flags items for review rather than accusing legitimate users of fraud.
   - Review the personalized **AI Saving Recommendations** (e.g. Shopping optimization advice, savings rate assessment).
5. **AI Future Expense Prediction**:
   - Navigate to **Expense Prediction**.
   - Show the **Random Forest Regression** forecast projecting next month's spending.
   - Point out the projected category breakdown table.
   - Explain how the application guards against misleading predictions if less than 2 months of history exist.
6. **Smart Budget Tracking**:
   - Navigate to **Budgets**.
   - Demonstrate the color-coded progress bars: Green (<80%), Amber (80-100%), and Red (>100% exceeded).
7. **Reports & Exports**:
   - Navigate to **Reports & Export**.
   - Filter by timeframe (e.g. This Month or Last Month).
   - Click **Export CSV** to view the spreadsheet data.
   - Click **Export PDF Statement** to view the formatted statement generated via ReportLab.

---

## 6. Machine Learning Architecture Deep Dive

### 1. NLP Categorization Pipeline
- **Algorithm**: Multinomial Naive Bayes (`MultinomialNB`) with `TfidfVectorizer`.
- **Text Features**: Lowercased, stripped, English stopwords removed, sublinear term-frequency scaling, unigram + bigram combinations.
- **Workflow**: Raw Description $\rightarrow$ TF-IDF Feature Matrix $\rightarrow$ Posterior Class Probabilities $\rightarrow$ Best Category + Confidence Score.

### 2. Time-Series Expense Prediction
- **Algorithm**: `RandomForestRegressor` with historical period index and lag features.
- **Workflow**: Historical Monthly Aggregation $\rightarrow$ Minimum History Verification ($\ge 2$ months) $\rightarrow$ Non-linear Trend Fitting $\rightarrow$ Category Contribution Weighting $\rightarrow$ Forecast Target.

### 3. Anomaly Detection
- **Algorithm**: `IsolationForest` (contamination=0.08) coupled with category-specific standard deviation thresholds.
- **Workflow**: Per-category Mean and Standard Deviation computation $\rightarrow$ Isolation Forest Tree Ensembles $\rightarrow$ Outlier Scoring $\rightarrow$ Multiplier Deviation Flagging.

---

## 7. Automated Test Suites

The project includes modular unit and integration tests:

| Test Script | Coverage |
|---|---|
| `python test_phase2.py` | Database schema, foreign keys, relationships, cascade deletion |
| `python test_phase3.py` | Registration, login, duplicate email prevention, session management |
| `python test_phase4_5.py` | Transaction CRUD, search, filter, budgets, dashboard aggregates |
| `python test_phase6.py` | AI Categorizer, Isolation Forest, Random Forest predictor, recommendations |
| `python test_phase7.py` | Reports view, CSV export, ReportLab PDF statement generation |
| `python test_phase8_full.py` | Comprehensive 10-point end-to-end integration & security isolation test |

To execute the complete E2E test suite:
```powershell
.\venv\Scripts\python.exe test_phase8_full.py
```

---

## 8. License & Authorship

Developed for educational demonstration and modern personal finance tracking. Built with Python, Flask, SQLite, Scikit-learn, and Bootstrap 5.
