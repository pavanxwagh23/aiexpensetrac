from datetime import date
from app import create_app
from models.database import db, User, Transaction

def test_phase7():
    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # Setup test user with transactions
        test_email = "reportsuser@example.com"
        u = User.query.filter_by(email=test_email).first()
        if u:
            db.session.delete(u)
            db.session.commit()

        u = User(name="Reports Tester", email=test_email)
        u.set_password("SecureReports123!")
        db.session.add(u)
        db.session.commit()

        # Login
        client.post('/auth/login', data={'email': test_email, 'password': 'SecureReports123!'}, follow_redirects=True)

        today = date.today()
        # Add sample transactions
        t1 = Transaction(user_id=u.id, amount=65000.0, description="Monthly Salary", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=today)
        t2 = Transaction(user_id=u.id, amount=4500.0, description="Supermarket Groceries", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=today)
        t3 = Transaction(user_id=u.id, amount=2200.0, description="Weekend Dinner", category="Food", transaction_type="Expense", payment_method="Card", transaction_date=today)
        db.session.add_all([t1, t2, t3])
        db.session.commit()

        # 1. Test Reports View
        res = client.get('/reports/?timeframe=this_month')
        assert res.status_code == 200
        assert b"Financial Reports" in res.data
        assert b"65,000.00" in res.data
        assert b"6,700.00" in res.data
        print("[✓] Reports view and period summary verified.")

        # 2. Test CSV Export
        res_csv = client.get('/reports/export/csv?timeframe=this_month')
        assert res_csv.status_code == 200
        assert 'text/csv' in res_csv.content_type
        assert 'Expense_Report_' in res_csv.headers['Content-Disposition']
        csv_text = res_csv.data.decode('utf-8')
        assert "Transaction ID,Date,Description,Category,Type,Payment Method,Amount (INR),Notes" in csv_text
        assert "Monthly Salary" in csv_text
        assert "Supermarket Groceries" in csv_text
        print("[✓] CSV Export verified with full columns and transaction rows.")

        # 3. Test PDF Export
        res_pdf = client.get('/reports/export/pdf?timeframe=this_month')
        assert res_pdf.status_code == 200
        assert 'application/pdf' in res_pdf.content_type
        assert 'Financial_Report_' in res_pdf.headers['Content-Disposition']
        # PDF magic header
        assert res_pdf.data.startswith(b'%PDF'), "Response is not a valid PDF binary"
        assert len(res_pdf.data) > 1000
        print(f"[✓] PDF Export verified: Generated valid {len(res_pdf.data)} bytes PDF statement.")

        print("\nAll Phase 7 Reports and Export tests PASSED successfully!")

if __name__ == '__main__':
    test_phase7()
