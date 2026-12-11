from datetime import date, timedelta
from app import create_app
from models.database import db, User, Transaction, AIInsight
from ai.categorizer import categorizer
from ai.predictor import ExpensePredictor
from ai.anomaly_detector import ExpenseAnomalyDetector
from ai.recommendations import ExpenseRecommendationEngine

def test_ai_modules():
    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # 1. Test Categorizer
        print("--- Testing AI Categorizer ---")
        cat, conf = categorizer.predict("Uber cab ride to office")
        assert cat == "Transportation", f"Expected Transportation, got {cat}"
        assert conf > 0.4
        print(f"[✓] Categorizer: 'Uber cab ride to office' -> {cat} ({conf*100:.1f}%)")

        cat2, conf2 = categorizer.predict("Swiggy cheese burger delivery")
        assert cat2 in ["Food", "Groceries"], f"Expected Food, got {cat2}"
        print(f"[✓] Categorizer: 'Swiggy cheese burger delivery' -> {cat2} ({conf2*100:.1f}%)")

        cat3, conf3 = categorizer.predict("Monthly electricity power bill")
        assert cat3 == "Utilities", f"Expected Utilities, got {cat3}"
        print(f"[✓] Categorizer: 'Monthly electricity power bill' -> {cat3} ({conf3*100:.1f}%)")

        # Test live API endpoint
        res = client.get('/ai/api/predict-category?desc=Amazon+shopping+running+shoes')
        assert res.status_code == 200
        json_data = res.get_json()
        assert json_data['category'] == 'Shopping'
        print(f"[✓] Live Categorization API: 'Amazon shopping running shoes' -> {json_data['category']}")

        # 2. Setup user with multi-month data for Anomaly & Predictor tests
        test_email = "aiuser@example.com"
        u = User.query.filter_by(email=test_email).first()
        if u:
            db.session.delete(u)
            db.session.commit()

        u = User(name="AI Test User", email=test_email)
        u.set_password("SecurePassword@123")
        db.session.add(u)
        db.session.commit()

        # Add baseline shopping expenses (₹600 - ₹1,500)
        today = date.today()
        # Month 1 (two months ago)
        date_m1 = today - timedelta(days=65)
        # Month 2 (one month ago)
        date_m2 = today - timedelta(days=35)
        # Current Month
        date_m3 = today

        txs = [
            # Two months ago
            Transaction(user_id=u.id, amount=1200.0, description="Mall shopping shirt", category="Shopping", transaction_type="Expense", payment_method="Card", transaction_date=date_m1),
            Transaction(user_id=u.id, amount=3000.0, description="Monthly provisions", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date_m1),
            Transaction(user_id=u.id, amount=40000.0, description="Salary credit", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date_m1),

            # Last month
            Transaction(user_id=u.id, amount=1500.0, description="Zara pants shopping", category="Shopping", transaction_type="Expense", payment_method="Card", transaction_date=date_m2),
            Transaction(user_id=u.id, amount=3500.0, description="Supermarket groceries", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date_m2),
            Transaction(user_id=u.id, amount=40000.0, description="Salary credit", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date_m2),

            # Current month
            Transaction(user_id=u.id, amount=900.0, description="Accessories shopping", category="Shopping", transaction_type="Expense", payment_method="Card", transaction_date=date_m3),
            Transaction(user_id=u.id, amount=3200.0, description="Weekly grocery basket", category="Groceries", transaction_type="Expense", payment_method="UPI", transaction_date=date_m3),
            Transaction(user_id=u.id, amount=40000.0, description="Salary credit", category="Salary", transaction_type="Income", payment_method="Net Banking", transaction_date=date_m3),

            # UNUSUAL SPIKE ANOMALY: A sudden ₹25,000 shopping expense!
            Transaction(user_id=u.id, amount=25000.0, description="Luxury designer watch purchase", category="Shopping", transaction_type="Expense", payment_method="Credit Card", transaction_date=date_m3)
        ]
        db.session.add_all(txs)
        db.session.commit()

        # 3. Test Anomaly Detector
        print("\n--- Testing Anomaly Detector ---")
        user_txs = Transaction.query.filter_by(user_id=u.id).all()
        detector = ExpenseAnomalyDetector(user_txs)
        anomalies = detector.detect_anomalies()
        assert len(anomalies) > 0, "Expected at least 1 anomaly flagged"
        flagged_watch = next((a for a in anomalies if a['amount'] == 25000.0), None)
        assert flagged_watch is not None, "Luxury watch was not flagged by anomaly detector!"
        print(f"[✓] Anomaly detected: {flagged_watch['description']} (₹{flagged_watch['amount']}) -> {flagged_watch['reason']}")

        # 4. Test Expense Predictor
        print("\n--- Testing Expense Predictor ---")
        predictor = ExpensePredictor(user_txs)
        pred_res = predictor.predict_next_month()
        assert pred_res['has_sufficient_data'] is True
        assert pred_res['predicted_total'] > 0
        assert len(pred_res['category_predictions']) > 0
        print(f"[✓] Expense Predictor: Next Month Projected Total = ₹{pred_res['predicted_total']:,.2f}")
        for cp in pred_res['category_predictions']:
            print(f"    - {cp['category']}: ₹{cp['predicted_amount']:,.2f} ({cp['percentage']}%)")

        # 5. Test Recommendations Engine
        print("\n--- Testing Recommendations Engine ---")
        rec_engine = ExpenseRecommendationEngine(user_txs)
        habits = rec_engine.analyze_spending_habits()
        recs = rec_engine.generate_recommendations()
        assert habits['highest_category'] is not None
        assert len(recs) > 0
        print(f"[✓] Highest spending category: {habits['highest_category']['name']} (₹{habits['highest_category']['amount']:,.2f})")
        print(f"[✓] Savings rate: {habits['savings_pct']}%")
        print(f"[✓] Generated {len(recs)} personalized recommendations:")
        for r in recs:
            print(f"    - [{r['type']}] {r['title']}: {r['message'][:80]}...")

        print("\nAll Phase 6 AI Integration tests PASSED successfully!")

if __name__ == '__main__':
    test_ai_modules()
