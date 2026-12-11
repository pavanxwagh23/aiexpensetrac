import os
import sys
from datetime import date, timedelta
from app import create_app
from models.database import db, User, Transaction, Budget, AIInsight

def seed_demo_data():
    app = create_app()

    with app.app_context():
        # Clean existing demo user if present
        demo_email = "demo@example.com"
        existing = User.query.filter_by(email=demo_email).first()
        if existing:
            db.session.delete(existing)
            db.session.commit()
            print(f"Removed previous demo user: {demo_email}")

        # 1. Create Demo User
        user = User(
            name="Alex Johnson",
            email=demo_email
        )
        user.set_password("Demo@1234")
        db.session.add(user)
        db.session.commit()
        print(f"[✓] Created Demo User: {user.name} ({user.email}) / Password: Demo@1234")

        today = date.today()

        # Helper for dates in past months
        # Month 1: 2 months ago
        d_m1 = today - timedelta(days=62)
        # Month 2: 1 month ago
        d_m2 = today - timedelta(days=32)
        # Month 3: Current month
        d_m3 = today

        transactions = [
            # ================= Month 1 (Two Months Ago) =================
            Transaction(user_id=user.id, amount=75000.0, description="Monthly Software Engineer Salary", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date(d_m1.year, d_m1.month, 1), notes="Company direct payroll deposit"),
            Transaction(user_id=user.id, amount=18000.0, description="Apartment Flat Rent Transfer", category="Rent", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(d_m1.year, d_m1.month, 2), notes="Monthly rent to landlord"),
            Transaction(user_id=user.id, amount=6200.0, description="Nature's Basket grocery provisions", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date(d_m1.year, d_m1.month, 5), notes="Monthly flour, rice, pulses"),
            Transaction(user_id=user.id, amount=2400.0, description="Electricity and water utility bill", category="Utilities", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(d_m1.year, d_m1.month, 8), notes="Power supply"),
            Transaction(user_id=user.id, amount=3100.0, description="Uber cab rides to office and client meetings", category="Transportation", transaction_type="Expense", payment_method="UPI", transaction_date=date(d_m1.year, d_m1.month, 12), notes="Weekly commute"),
            Transaction(user_id=user.id, amount=4500.0, description="Weekend Italian dinner with friends", category="Food", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(d_m1.year, d_m1.month, 15), notes="Dining out"),
            Transaction(user_id=user.id, amount=3800.0, description="Zara casual apparel shopping", category="Shopping", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(d_m1.year, d_m1.month, 20), notes="Weekend shopping"),
            Transaction(user_id=user.id, amount=1200.0, description="Netflix and Spotify subscriptions", category="Entertainment", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(d_m1.year, d_m1.month, 25), notes="Digital streaming"),

            # ================= Month 2 (Last Month) =================
            Transaction(user_id=user.id, amount=75000.0, description="Monthly Software Engineer Salary", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date(d_m2.year, d_m2.month, 1), notes="Company direct payroll deposit"),
            Transaction(user_id=user.id, amount=18000.0, description="Apartment Flat Rent Transfer", category="Rent", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(d_m2.year, d_m2.month, 2), notes="Monthly rent to landlord"),
            Transaction(user_id=user.id, amount=6800.0, description="Supermarket groceries and vegetables", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date(d_m2.year, d_m2.month, 6), notes="Provisions"),
            Transaction(user_id=user.id, amount=2600.0, description="Airtel Broadband & Electricity Bill", category="Utilities", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(d_m2.year, d_m2.month, 9), notes="Fiber WiFi"),
            Transaction(user_id=user.id, amount=3400.0, description="Metro Card and Uber cab rides", category="Transportation", transaction_type="Expense", payment_method="UPI", transaction_date=date(d_m2.year, d_m2.month, 14), notes="Office commute"),
            Transaction(user_id=user.id, amount=4900.0, description="Zomato and Swiggy food orders", category="Food", transaction_type="Expense", payment_method="UPI", transaction_date=date(d_m2.year, d_m2.month, 18), notes="Food delivery"),
            Transaction(user_id=user.id, amount=4200.0, description="Amazon electronics and book shopping", category="Shopping", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(d_m2.year, d_m2.month, 22), notes="Study books"),
            Transaction(user_id=user.id, amount=1500.0, description="PVR IMAX movie tickets with snacks", category="Entertainment", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(d_m2.year, d_m2.month, 27), notes="Movie night"),

            # ================= Month 3 (Current Month) =================
            Transaction(user_id=user.id, amount=75000.0, description="Monthly Software Engineer Salary", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date(today.year, today.month, 1), notes="Company direct payroll deposit"),
            Transaction(user_id=user.id, amount=8000.0, description="Freelance Python AI consulting stipend", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date(today.year, today.month, 4), notes="Side project payout"),
            Transaction(user_id=user.id, amount=18000.0, description="Apartment Flat Rent Transfer", category="Rent", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(today.year, today.month, 2), notes="Monthly rent to landlord"),
            Transaction(user_id=user.id, amount=7400.0, description="BigBasket and local fresh market groceries", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date(today.year, today.month, 6), notes="Monthly provisions"),
            Transaction(user_id=user.id, amount=2500.0, description="Electricity and piped gas bill", category="Utilities", transaction_type="Expense", payment_method="Net Banking", transaction_date=date(today.year, today.month, 8), notes="Utility bills"),
            Transaction(user_id=user.id, amount=3200.0, description="Uber cab ride and fuel recharge", category="Transportation", transaction_type="Expense", payment_method="UPI", transaction_date=date(today.year, today.month, 10), notes="Fuel & taxi"),
            Transaction(user_id=user.id, amount=5100.0, description="Swiggy dinner and cafe coffees", category="Food", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(today.year, today.month, 12), notes="Dining & coffee"),
            Transaction(user_id=user.id, amount=1800.0, description="Apollo pharmacy medicines and health checkup", category="Healthcare", transaction_type="Expense", payment_method="Debit Card", transaction_date=date(today.year, today.month, 14), notes="Vitamins & tablets"),

            # INTENTIONAL ANOMALY: Sudden high shopping expense for anomaly detection demonstration!
            Transaction(user_id=user.id, amount=32000.0, description="High-end Apple iPad and Apple Pencil Shopping", category="Shopping", transaction_type="Expense", payment_method="Credit Card", transaction_date=date(today.year, today.month, 15), notes="Major electronics hardware purchase")
        ]

        db.session.add_all(transactions)
        db.session.commit()
        print(f"[✓] Added {len(transactions)} realistic multi-month transactions across all categories.")

        # 2. Add Monthly Budgets for Current Month
        budgets = [
            Budget(user_id=user.id, category="Overall", budget_amount=70000.0, month=today.month, year=today.year),
            Budget(user_id=user.id, category="Rent", budget_amount=18000.0, month=today.month, year=today.year),
            Budget(user_id=user.id, category="Groceries", budget_amount=8000.0, month=today.month, year=today.year),
            Budget(user_id=user.id, category="Food", budget_amount=5000.0, month=today.month, year=today.year), # Exceeded budget!
            Budget(user_id=user.id, category="Shopping", budget_amount=10000.0, month=today.month, year=today.year), # Substantially Exceeded!
            Budget(user_id=user.id, category="Utilities", budget_amount=3500.0, month=today.month, year=today.year), # On track!
        ]
        db.session.add_all(budgets)
        db.session.commit()
        print(f"[✓] Added {len(budgets)} active budgets with realistic limits (including on-track and exceeded alerts).")

        print("\n=======================================================")
        print(" DEMONSTRATION DATA SEEDING COMPLETE!")
        print(" Login Email    : demo@example.com")
        print(" Login Password : Demo@1234")
        print("=======================================================\n")

if __name__ == '__main__':
    seed_demo_data()
