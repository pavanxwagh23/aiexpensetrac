import os
from datetime import date
from app import create_app
from models.database import db, User, Transaction, Budget, AIInsight

def test_database():
    app = create_app()
    with app.app_context():
        # Ensure fresh tables
        db.create_all()
        print("[✓] SQLite database and tables verified successfully.")

        # Test User creation and password hashing
        test_email = "testuser@example.com"
        existing_user = User.query.filter_by(email=test_email).first()
        if existing_user:
            db.session.delete(existing_user)
            db.session.commit()

        user = User(name="Test User", email=test_email)
        user.set_password("SecurePassword@123")
        db.session.add(user)
        db.session.commit()
        print(f"[✓] Created test user: {user.name} ({user.email})")

        # Verify password hashing
        assert user.check_password("SecurePassword@123") is True
        assert user.check_password("WrongPassword") is False
        assert user.password_hash != "SecurePassword@123"
        print("[✓] Secure password hashing verified.")

        # Test Transaction creation
        tx = Transaction(
            user_id=user.id,
            amount=1450.50,
            description="Supermarket Grocery Shopping",
            category="Groceries",
            transaction_type="Expense",
            payment_method="UPI",
            transaction_date=date.today(),
            notes="Weekly vegetables and staples"
        )
        db.session.add(tx)
        db.session.commit()
        print(f"[✓] Created transaction: {tx}")

        # Test Budget creation
        b = Budget(
            user_id=user.id,
            category="Groceries",
            budget_amount=6000.0,
            month=date.today().month,
            year=date.today().year
        )
        db.session.add(b)
        db.session.commit()
        print(f"[✓] Created monthly budget: {b}")

        # Test AIInsight creation
        insight = AIInsight(
            user_id=user.id,
            insight_type="Spending Analysis",
            message="Your groceries spending represents 24% of your monthly budget."
        )
        db.session.add(insight)
        db.session.commit()
        print(f"[✓] Created AI insight: {insight}")

        # Verify relationships
        fetched_user = db.session.get(User, user.id)
        assert len(fetched_user.transactions) == 1
        assert len(fetched_user.budgets) == 1
        assert len(fetched_user.insights) == 1
        print("[✓] User relationships verified (transactions, budgets, insights).")

        # Test Cascade Deletion
        db.session.delete(fetched_user)
        db.session.commit()

        assert Transaction.query.filter_by(user_id=user.id).count() == 0
        assert Budget.query.filter_by(user_id=user.id).count() == 0
        assert AIInsight.query.filter_by(user_id=user.id).count() == 0
        print("[✓] Cascade deletion verified (all user data purged cleanly).")

        print("\nAll Phase 2 Database tests PASSED successfully!")

if __name__ == '__main__':
    test_database()
