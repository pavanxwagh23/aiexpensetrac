from app import create_app
from models.database import db, User, Transaction
from ai.llm_advisor import get_effective_api_key, is_llm_active, generate_llm_financial_advice

def test_hybrid_llm():
    print("=== Testing Hybrid AI & Gemini Integration (Centralized Key) ===")
    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # Setup test user (no per-user API key column)
        test_email = "llm_tester@example.com"
        u = User.query.filter_by(email=test_email).first()
        if u:
            db.session.delete(u)
            db.session.commit()

        u = User(name="LLM Tester", email=test_email)
        u.set_password("SecurePass123!")
        db.session.add(u)
        db.session.commit()

        # 1. Test that is_llm_active() uses global .env config (no user arg)
        print("\n[TEST 1] Testing Global API Key Resolution...")
        active = is_llm_active()
        # Key may or may not be configured in .env — both states are valid
        if active:
            print("  ✓ Global Gemini API key IS configured. Gemini features are enabled for ALL users.")
        else:
            print("  ✓ No global Gemini key set — running on native Scikit-Learn ML (graceful fallback).")

        # 2. Test graceful fallback when key is not set (simulate by overriding config)
        print("\n[TEST 2] Testing Graceful LLM Fallback...")
        saved_key = app.config.get('GEMINI_API_KEY', '')
        app.config['GEMINI_API_KEY'] = ''  # Temporarily clear key
        fallback = generate_llm_financial_advice(u, {}, [], [])
        assert fallback['is_llm'] is False, "Expected fallback to local ML when key is empty"
        assert 'Local Machine Learning Engine' in fallback['source']
        print("  ✓ Graceful fallback verified: app uses native ML when GEMINI_API_KEY is empty.")
        app.config['GEMINI_API_KEY'] = saved_key  # Restore key

        # 3. Test centralized key retrieval
        print("\n[TEST 3] Testing Centralized Key Retrieval...")
        app.config['GEMINI_API_KEY'] = 'AIzaSyTest-centralized-key-9999'
        key = get_effective_api_key()
        assert key == 'AIzaSyTest-centralized-key-9999', f"Expected centralized key, got: {key}"
        assert is_llm_active() is True
        print("  ✓ Centralized GEMINI_API_KEY from app config is used (no per-user key).")
        app.config['GEMINI_API_KEY'] = saved_key  # Restore

        # 4. Test AI Chat endpoint validation
        print("\n[TEST 4] Testing AI Chat Endpoint...")
        client.post('/auth/login', data={'email': test_email, 'password': 'SecurePass123!'}, follow_redirects=True)
        res_chat = client.post('/analytics/api/ai-chat', json={'question': ''})
        assert res_chat.status_code == 400
        print("  ✓ AI Chat validation verified (rejects empty questions).")

        # 5. Test Receipt Parsing endpoint validation
        print("\n[TEST 5] Testing Receipt Parsing Endpoint...")
        res_parse = client.post('/transactions/api/parse-receipt', json={'text': ''})
        assert res_parse.status_code == 400
        print("  ✓ Receipt parsing validation verified (rejects empty text).")

        # 6. Verify user model has NO openai_api_key / gemini_api_key column
        print("\n[TEST 6] Verifying no per-user API key on User model...")
        assert not hasattr(u, 'openai_api_key'), "openai_api_key should NOT exist on User model"
        assert not hasattr(u, 'gemini_api_key'), "gemini_api_key should NOT exist on User model"
        print("  ✓ User model is clean — no per-user API key attribute.")

        print("\n[✓] All Hybrid AI & Gemini Integration tests PASSED successfully!")

if __name__ == '__main__':
    test_hybrid_llm()
