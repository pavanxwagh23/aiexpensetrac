from app import create_app
from models.database import db, User

def test_authentication():
    app = create_app()
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF in programmatic client test
    app.config['TESTING'] = True

    client = app.test_client()

    with app.app_context():
        # Clean existing test user if present
        test_email = "authuser@example.com"
        u = User.query.filter_by(email=test_email).first()
        if u:
            db.session.delete(u)
            db.session.commit()

        # 1. Test Unauthenticated access to protected route redirects to login
        res = client.get('/dashboard', follow_redirects=False)
        assert res.status_code == 302
        assert '/auth/login' in res.headers['Location']
        print("[✓] Protected route redirects unauthenticated user to /auth/login.")

        # 2. Test User Registration
        res = client.post('/auth/register', data={
            'name': 'Auth Tester',
            'email': test_email,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123'
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Your account has been created successfully" in res.data
        print("[✓] User registration succeeded.")

        # 3. Test Duplicate Email Prevention
        res = client.post('/auth/register', data={
            'name': 'Duplicate Tester',
            'email': test_email,
            'password': 'StrongPassword@123',
            'confirm_password': 'StrongPassword@123'
        }, follow_redirects=True)
        assert b"This email is already registered" in res.data
        print("[✓] Duplicate email registration prevented with validation error.")

        # 4. Test Login with Wrong Password
        res = client.post('/auth/login', data={
            'email': test_email,
            'password': 'WrongPassword123'
        }, follow_redirects=True)
        assert b"Invalid email or password" in res.data
        print("[✓] Invalid password rejected.")

        # 5. Test Successful Login
        res = client.post('/auth/login', data={
            'email': test_email,
            'password': 'StrongPassword@123'
        }, follow_redirects=True)
        assert res.status_code == 200
        assert b"Welcome back, Auth Tester" in res.data
        print("[✓] Successful login establishes authenticated session.")

        # 6. Test Access to Protected Dashboard with Authenticated Session
        res = client.get('/dashboard')
        assert res.status_code == 200
        assert b"Financial Dashboard" in res.data
        print("[✓] Authenticated session can access protected dashboard.")

        # 7. Test Logout
        res = client.get('/auth/logout', follow_redirects=True)
        assert res.status_code == 200
        assert b"You have been logged out successfully" in res.data
        print("[✓] User logout clears session.")

        # 8. Verify Dashboard is protected again after logout
        res = client.get('/dashboard', follow_redirects=False)
        assert res.status_code == 302
        print("[✓] Session terminated after logout.")

        print("\nAll Phase 3 Authentication tests PASSED successfully!")

if __name__ == '__main__':
    test_authentication()
