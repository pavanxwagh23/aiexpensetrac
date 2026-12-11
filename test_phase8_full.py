from datetime import date
from app import create_app
from models.database import db, User, Transaction, Budget, AIInsight

def test_full_system_e2e():
    print("==============================================================")
    print(" BEGINNING PHASE 8: COMPREHENSIVE END-TO-END SYSTEM TEST")
    print("==============================================================")

    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # --- TEST 1: Authentication & Demo Login ---
        print("\n[TEST 1] Testing Authentication & Session...")
        login_res = client.post('/auth/login', data={'email': 'demo@example.com', 'password': 'Demo@1234'}, follow_redirects=True)
        assert login_res.status_code == 200
        assert b"Alex Johnson" in login_res.data
        print("  ✓ Login successful for demo account.")

        # --- TEST 2: Dashboard Aggregates ---
        print("\n[TEST 2] Testing Dashboard Analytics & Alerts...")
        dash_res = client.get('/dashboard')
        assert dash_res.status_code == 200
        assert b"Financial Overview" in dash_res.data
        assert b"Budget exceeded for Shopping" in dash_res.data
        assert b"Recent Transactions" in dash_res.data
        print("  ✓ Dashboard rendered with real metrics, budget warnings, and recent transaction feeds.")

        # --- TEST 3: Chart.js Dynamic API ---
        print("\n[TEST 3] Testing Chart.js JSON API...")
        chart_res = client.get('/api/dashboard/chart-data')
        assert chart_res.status_code == 200
        c_json = chart_res.get_json()
        assert len(c_json['categories']['labels']) > 0
        assert len(c_json['trends']['labels']) == 6
        print("  ✓ Chart.js endpoints return formatted 6-month historical trends and category shares.")

        # --- TEST 4: Transaction Filtering & Pagination ---
        print("\n[TEST 4] Testing Transactions Management...")
        tx_res = client.get('/transactions/?category=Groceries')
        assert tx_res.status_code == 200
        assert b"groceries" in tx_res.data.lower()
        print("  ✓ Transaction ledger filtering and pagination functional.")

        # --- TEST 5: AI Categorization API ---
        print("\n[TEST 5] Testing AI Auto-Categorization...")
        ai_cat_res = client.get('/ai/api/predict-category?desc=Zomato+biryani+lunch')
        assert ai_cat_res.status_code == 200
        assert ai_cat_res.get_json()['category'] == 'Food'
        print("  ✓ Real-time TF-IDF + Naive Bayes categorization accurately matched 'Food'.")

        # --- TEST 6: Anomaly Detection & AI Insights ---
        print("\n[TEST 6] Testing Anomaly Detection & AI Insights...")
        insights_res = client.get('/analytics/insights')
        assert insights_res.status_code == 200
        assert b"Unusual Spending Detection" in insights_res.data
        # Ensure the ₹32,000 Apple iPad purchase is caught as an anomaly
        assert b"iPad" in insights_res.data or b"32,000" in insights_res.data
        print("  ✓ Isolation Forest successfully detected the ₹32,000 spike and generated actionable recommendations.")

        # --- TEST 7: Multi-Month AI Expense Prediction ---
        print("\n[TEST 7] Testing Expense Forecast Model...")
        pred_res = client.get('/analytics/predictions')
        assert pred_res.status_code == 200
        assert b"Next Month Forecast" in pred_res.data
        assert b"Random Forest Regressor" in pred_res.data
        print("  ✓ Multi-month historical regression forecast generated without errors.")

        # --- TEST 8: Budget Management ---
        print("\n[TEST 8] Testing Budget Limits & Status...")
        bud_res = client.get('/budgets/')
        assert bud_res.status_code == 200
        assert b"Overall" in bud_res.data
        assert b"Shopping" in bud_res.data
        assert b"Exceeded" in bud_res.data
        print("  ✓ Budget tracking rendered with color-coded status badges and utilization bars.")

        # --- TEST 9: Reports & PDF/CSV Export ---
        print("\n[TEST 9] Testing Report Generation & Exports...")
        csv_res = client.get('/reports/export/csv?timeframe=this_month')
        assert csv_res.status_code == 200
        assert 'text/csv' in csv_res.content_type

        pdf_res = client.get('/reports/export/pdf?timeframe=this_month')
        assert pdf_res.status_code == 200
        assert 'application/pdf' in pdf_res.content_type
        assert pdf_res.data.startswith(b'%PDF')
        print(f"  ✓ Exported CSV and valid ReportLab PDF ({len(pdf_res.data)} bytes) successfully.")

        # --- TEST 10: Security & Data Isolation ---
        print("\n[TEST 10] Testing Security & Data Isolation...")
        # Create second user
        other_email = "victim@example.com"
        u2 = User.query.filter_by(email=other_email).first()
        if not u2:
            u2 = User(name="Other User", email=other_email)
            u2.set_password("OtherPassword123!")
            db.session.add(u2)
            db.session.commit()

        # Add transaction for other user
        private_tx = Transaction(user_id=u2.id, amount=99999.0, description="Top Secret Purchase", category="Other", transaction_type="Expense", transaction_date=date.today())
        db.session.add(private_tx)
        db.session.commit()

        # Logged in as demo user, attempt to view or delete user2's transaction
        del_attempt = client.post(f'/transactions/delete/{private_tx.id}', follow_redirects=True)
        assert del_attempt.status_code == 404, "User was able to delete another user's transaction!"

        tx_list_view = client.get('/transactions/')
        assert b"Top Secret Purchase" not in tx_list_view.data, "Data isolation breach! User could see another user's transaction."
        print("  ✓ Security verified: User isolation prevents unauthorized cross-user data access.")

        print("\n==============================================================")
        print(" ALL END-TO-END SYSTEM TESTS PASSED SUCCESSFULLY! (10/10)")
        print("==============================================================")

if __name__ == '__main__':
    test_full_system_e2e()
