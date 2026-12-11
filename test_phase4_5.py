from datetime import date
from app import create_app
from models.database import db, User, Transaction, Budget

def test_phase4_and_5():
    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # Setup test user
        test_email = "trackeruser@example.com"
        user = User.query.filter_by(email=test_email).first()
        if user:
            db.session.delete(user)
            db.session.commit()

        user = User(name="Financial User", email=test_email)
        user.set_password("SecurePass123!")
        db.session.add(user)
        db.session.commit()

        # Login
        client.post('/auth/login', data={'email': test_email, 'password': 'SecurePass123!'}, follow_redirects=True)
        print("[✓] Authenticated test user logged in.")

        # 1. Add Income Transaction
        res = client.post('/transactions/add', data={
            'amount': 50000.0,
            'description': 'Monthly Tech Company Salary',
            'category': 'Salary',
            'transaction_type': 'Income',
            'payment_method': 'Net Banking',
            'transaction_date': date.today().isoformat(),
            'notes': 'Direct deposit'
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Monthly Tech Company Salary" in res.data
        print("[✓] Added Income transaction successfully.")

        # 2. Add Expense Transactions
        expenses = [
            (4200.0, "Supermarket grocery haul", "Groceries", "UPI"),
            (1500.0, "Electricity and water bill", "Utilities", "Net Banking"),
            (2500.0, "Weekend family dinner", "Food", "Credit Card")
        ]
        for amt, desc, cat, method in expenses:
            res = client.post('/transactions/add', data={
                'amount': amt,
                'description': desc,
                'category': cat,
                'transaction_type': 'Expense',
                'payment_method': method,
                'transaction_date': date.today().isoformat(),
                'notes': ''
            }, follow_redirects=True)
            assert res.status_code == 200
        print("[✓] Added multiple Expense transactions successfully.")

        # Verify database records
        tx_count = Transaction.query.filter_by(user_id=user.id).count()
        assert tx_count == 4
        print(f"[✓] Verified 4 total transactions created in database.")

        # 3. Edit Transaction
        first_tx = Transaction.query.filter_by(user_id=user.id, category='Food').first()
        res = client.post(f'/transactions/edit/{first_tx.id}', data={
            'amount': 2800.0,
            'description': 'Weekend family dinner + dessert',
            'category': 'Food',
            'transaction_type': 'Expense',
            'payment_method': 'Credit Card',
            'transaction_date': date.today().isoformat(),
            'notes': 'Added dessert'
        }, follow_redirects=True)
        assert res.status_code == 200
        updated_tx = db.session.get(Transaction, first_tx.id)
        assert updated_tx.amount == 2800.0
        print("[✓] Transaction edit verified.")

        # 4. Filter Transactions
        res = client.get('/transactions/?category=Groceries')
        assert res.status_code == 200
        assert b"Supermarket grocery haul" in res.data
        assert b"Electricity and water bill" not in res.data
        print("[✓] Transaction category filtering verified.")

        # 5. Set Budget & Track Utilization
        today = date.today()
        res = client.post(f'/budgets/?month={today.month}&year={today.year}', data={
            'category': 'Groceries',
            'budget_amount': 5000.0,
            'month': str(today.month),
            'year': today.year
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Budget for Groceries" in res.data
        print("[✓] Budget set and rendered successfully.")

        # 6. Test Dashboard Calculations
        res = client.get('/dashboard')
        assert res.status_code == 200
        # Income is 50,000, Expenses = 4200 + 1500 + 2800 = 8500
        # Available balance = 41,500
        assert b"41,500.00" in res.data
        assert b"50,000.00" in res.data
        assert b"8,500.00" in res.data
        print("[✓] Dashboard financial aggregates (Balance, Income, Expense) verified.")

        # 7. Test Chart Data API
        res = client.get('/api/dashboard/chart-data')
        assert res.status_code == 200
        chart_json = res.get_json()
        assert 'categories' in chart_json
        assert 'trends' in chart_json
        assert 'Groceries' in chart_json['categories']['labels']
        print("[✓] Chart.js dynamic data endpoint verified.")

        # 8. Delete Transaction
        tx_to_delete = Transaction.query.filter_by(user_id=user.id, category='Utilities').first()
        res = client.post(f'/transactions/delete/{tx_to_delete.id}', follow_redirects=True)
        assert res.status_code == 200
        assert db.session.get(Transaction, tx_to_delete.id) is None
        print("[✓] Transaction deletion verified.")

        print("\nAll Phase 4 & Phase 5 Tests PASSED successfully!")

if __name__ == '__main__':
    test_phase4_and_5()
