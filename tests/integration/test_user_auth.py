# tests/integration/test_user_auth.py

import pytest
from uuid import UUID, uuid4
import pydantic_core
from sqlalchemy.exc import IntegrityError
from app.models.user import User
from fastapi.testclient import TestClient
from app.main import app

def test_password_hashing(db_session, fake_user_data):
    """Test password hashing and verification functionality"""
    original_password = "TestPass123"  # Use known password for test
    hashed = User.hash_password(original_password)
    
    user = User(
        first_name=fake_user_data['first_name'],
        last_name=fake_user_data['last_name'],
        email=fake_user_data['email'],
        username=fake_user_data['username'],
        password=hashed
    )
    
    assert user.verify_password(original_password) is True
    assert user.verify_password("WrongPass123") is False
    assert hashed != original_password

def test_user_registration(db_session, fake_user_data):
    """Test user registration process"""
    fake_user_data['password'] = "TestPass123"
    
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    
    assert user.first_name == fake_user_data['first_name']
    assert user.last_name == fake_user_data['last_name']
    assert user.email == fake_user_data['email']
    assert user.username == fake_user_data['username']
    assert user.is_active is True
    assert user.is_verified is False
    assert user.verify_password("TestPass123") is True

def test_duplicate_user_registration(db_session):
    """Test registration with duplicate email/username"""
    # First user data
    user1_data = {
        "first_name": "Test",
        "last_name": "User1",
        "email": "unique.test@example.com",
        "username": "uniqueuser1",
        "password": "TestPass123"
    }
    
    # Second user data with same email
    user2_data = {
        "first_name": "Test",
        "last_name": "User2",
        "email": "unique.test@example.com",  # Same email
        "username": "uniqueuser2",
        "password": "TestPass123"
    }
    
    # Register first user
    first_user = User.register(db_session, user1_data)
    db_session.commit()
    db_session.refresh(first_user)
    
    # Try to register second user with same email
    with pytest.raises(ValueError, match="Username or email already exists"):
        User.register(db_session, user2_data)

def test_user_authentication(db_session, fake_user_data):
    """Test user authentication and token generation"""
    # Use fake_user_data from fixture
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    
    # Test successful authentication
    auth_result = User.authenticate(
        db_session,
        fake_user_data['username'],
        "TestPass123"
    )
    
    assert auth_result is not None
    assert "access_token" in auth_result
    assert "token_type" in auth_result
    assert auth_result["token_type"] == "bearer"
    assert "user" in auth_result

def test_user_last_login_update(db_session, fake_user_data):
    """Test that last_login is updated on authentication"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    
    # Authenticate and check last_login
    assert user.last_login is None
    auth_result = User.authenticate(db_session, fake_user_data['username'], "TestPass123")
    db_session.refresh(user)
    assert user.last_login is not None

def test_unique_email_username(db_session):
    """Test uniqueness constraints for email and username"""
    # Create first user with specific test data
    user1_data = {
        "first_name": "Test",
        "last_name": "User1",
        "email": "unique_test@example.com",
        "username": "uniqueuser",
        "password": "TestPass123"
    }
    
    # Register and commit first user
    User.register(db_session, user1_data)
    db_session.commit()
    
    # Try to create user with same email
    user2_data = {
        "first_name": "Test",
        "last_name": "User2",
        "email": "unique_test@example.com",  # Same email
        "username": "differentuser",
        "password": "TestPass123"
    }
    
    with pytest.raises(ValueError, match="Username or email already exists"):
        User.register(db_session, user2_data)

def test_short_password_registration(db_session):
    """Test that registration fails with a short password"""
    # Prepare test data with a 5-character password
    test_data = {
        "first_name": "Password",
        "last_name": "Test",
        "email": "short.pass@example.com",
        "username": "shortpass",
        "password": "Shor1"  # 5 characters, should fail
    }
    
    # Attempt registration with short password
    with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
        User.register(db_session, test_data)

def test_invalid_token():
    """Test that invalid tokens are rejected"""
    invalid_token = "invalid.token.string"
    result = User.verify_token(invalid_token)
    assert result is None

def test_token_creation_and_verification(db_session, fake_user_data):
    """Test token creation and verification"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    
    # Create token
    token = User.create_access_token({"sub": str(user.id)})
    
    # Verify token
    decoded_user_id = User.verify_token(token)
    assert decoded_user_id == user.id

def test_authenticate_with_email(db_session, fake_user_data):
    """Test authentication using email instead of username"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    
    # Test authentication with email
    auth_result = User.authenticate(
        db_session,
        fake_user_data['email'],  # Using email instead of username
        "TestPass123"
    )
    
    assert auth_result is not None
    assert "access_token" in auth_result

def test_user_model_representation(test_user):
    """Test the string representation of User model"""
    expected = f"<User(name={test_user.first_name} {test_user.last_name}, email={test_user.email})>"
    assert str(test_user) == expected

def test_missing_password_registration(db_session):
    """Test that registration fails when no password is provided."""
    test_data = {
        "first_name": "NoPassword",
        "last_name": "Test",
        "email": "no.password@example.com",
        "username": "nopassworduser",
        # Password is missing
    }
    
    # Adjust the expected error message
    with pytest.raises(ValueError, match="Password must be at least 6 characters long"):
        User.register(db_session, test_data)

# ---------------------------------------------------------------------------
# Password change and profile update (model)
# ---------------------------------------------------------------------------

def test_change_password_success(db_session, fake_user_data):
    """Test changing the password replaces the stored hash"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    old_hash = user.password

    user.change_password("TestPass123", "NewPass456!")
    db_session.commit()

    assert user.password != old_hash
    assert user.verify_password("NewPass456!") is True
    assert user.verify_password("TestPass123") is False

def test_change_password_wrong_current_password(db_session, fake_user_data):
    """Test that a wrong current password is rejected and nothing changes"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()

    with pytest.raises(ValueError, match="Current password is incorrect"):
        user.change_password("WrongPass123", "NewPass456!")

    assert user.verify_password("TestPass123") is True

def test_change_password_same_as_current(db_session, fake_user_data):
    """Test that the new password must differ from the current one"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()

    with pytest.raises(ValueError, match="must be different"):
        user.change_password("TestPass123", "TestPass123")

def test_update_profile_changes_allowed_fields(db_session, fake_user_data):
    """Test updating the name, username and email"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()

    new_username = f"renamed_{uuid4().hex[:8]}"
    new_email = f"{new_username}@example.com"
    user.update_profile(db_session, {
        "first_name": "Updated",
        "username": new_username,
        "email": new_email,
    })
    db_session.commit()

    assert user.first_name == "Updated"
    assert user.username == new_username
    assert user.email == new_email
    assert user.last_name == fake_user_data['last_name']  # untouched

def test_update_profile_ignores_none_and_unknown_fields(db_session, fake_user_data):
    """Test that None values and fields outside the allowed list are ignored"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()
    old_hash = user.password

    user.update_profile(db_session, {
        "first_name": None,
        "password": "HackedPass123!",
        "is_verified": True,
    })
    db_session.commit()

    assert user.first_name == fake_user_data['first_name']
    assert user.password == old_hash
    assert user.is_verified is False

def test_update_profile_duplicate_username_or_email(db_session):
    """Test that another user's username or email cannot be taken"""
    suffix = uuid4().hex[:8]
    first = User.register(db_session, {
        "first_name": "First", "last_name": "User",
        "email": f"first_{suffix}@example.com", "username": f"first_{suffix}",
        "password": "TestPass123"
    })
    second = User.register(db_session, {
        "first_name": "Second", "last_name": "User",
        "email": f"second_{suffix}@example.com", "username": f"second_{suffix}",
        "password": "TestPass123"
    })
    db_session.commit()

    with pytest.raises(ValueError, match="Username is already in use"):
        second.update_profile(db_session, {"username": first.username})
    with pytest.raises(ValueError, match="Email is already in use"):
        second.update_profile(db_session, {"email": first.email})

def test_update_profile_keeping_own_username_is_allowed(db_session, fake_user_data):
    """Test that sending your own current username is not treated as a duplicate"""
    fake_user_data['password'] = "TestPass123"
    user = User.register(db_session, fake_user_data)
    db_session.commit()

    user.update_profile(db_session, {"username": user.username, "first_name": "Same"})
    assert user.first_name == "Same"


# ---------------------------------------------------------------------------
# Profile and password routes (run in-process with TestClient)
# ---------------------------------------------------------------------------

@pytest.fixture
def client():
    return TestClient(app)

def register_account(client, password="SecurePass123!"):
    """Register a fresh user, log in, and return the user data and auth headers"""
    suffix = uuid4().hex[:10]
    user = {
        "first_name": "Profile", "last_name": "Tester",
        "email": f"profile_{suffix}@example.com", "username": f"profile_{suffix}",
        "password": password, "confirm_password": password,
    }
    assert client.post("/auth/register", json=user).status_code == 201
    login = client.post("/auth/login", json={"username": user["username"], "password": password})
    return user, {"Authorization": f"Bearer {login.json()['access_token']}"}

def password_body(current="SecurePass123!", new="NewPass456!", confirm=None):
    """Build the request body for the change password route"""
    return {
        "current_password": current,
        "new_password": new,
        "confirm_new_password": new if confirm is None else confirm,
    }

def test_get_profile(client):
    """Test that /users/me returns the logged-in user without the password"""
    user, headers = register_account(client)

    response = client.get("/users/me", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["username"] == user["username"]
    assert body["email"] == user["email"]
    assert "password" not in body

@pytest.mark.parametrize("method, url", [
    ("get", "/users/me"),
    ("patch", "/users/me"),
    ("post", "/users/me/password"),
])
def test_profile_routes_require_login(client, method, url):
    """Test that every profile route rejects requests without a token"""
    response = client.request(method.upper(), url)
    assert response.status_code == 401

def test_update_profile_persists(client):
    """Test that a PATCH is saved and visible on the next GET"""
    user, headers = register_account(client)
    new_username = f"renamed_{uuid4().hex[:8]}"

    response = client.patch(
        "/users/me",
        json={"first_name": "Updated", "username": new_username},
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["first_name"] == "Updated"

    profile = client.get("/users/me", headers=headers).json()
    assert profile["first_name"] == "Updated"
    assert profile["username"] == new_username
    assert profile["last_name"] == "Tester"  # untouched

def test_update_profile_cannot_change_password(client):
    """Test that a password sent to PATCH is ignored"""
    user, headers = register_account(client)

    response = client.patch(
        "/users/me",
        json={"first_name": "Updated", "password": "HackedPass123!"},
        headers=headers
    )
    assert response.status_code == 200

    login = client.post("/auth/login", json={
        "username": user["username"], "password": user["password"]
    })
    assert login.status_code == 200

@pytest.mark.parametrize("field", ["username", "email"])
def test_update_profile_duplicate_returns_409(client, field):
    """Test that taking another user's username or email is a 409"""
    first, _ = register_account(client)
    _, headers = register_account(client)

    response = client.patch("/users/me", json={field: first[field]}, headers=headers)

    assert response.status_code == 409
    assert "already in use" in response.json()["detail"]

@pytest.mark.parametrize("changes", [
    {"email": "not-an-email"},
    {"username": "ab"},
    {"first_name": ""},
])
def test_update_profile_invalid_data_returns_422(client, changes):
    """Test that invalid profile data is rejected by the schema"""
    _, headers = register_account(client)
    response = client.patch("/users/me", json=changes, headers=headers)
    assert response.status_code == 422

def test_change_password_success(client):
    """Test that after a change only the new password logs in"""
    user, headers = register_account(client)

    response = client.post("/users/me/password", json=password_body(), headers=headers)
    assert response.status_code == 204

    old_login = client.post("/auth/login", json={
        "username": user["username"], "password": user["password"]
    })
    new_login = client.post("/auth/login", json={
        "username": user["username"], "password": "NewPass456!"
    })
    assert old_login.status_code == 401
    assert new_login.status_code == 200

def test_change_password_wrong_current_password(client):
    """Test that a wrong current password is a 400 and the password is kept"""
    user, headers = register_account(client)

    response = client.post(
        "/users/me/password",
        json=password_body(current="WrongPass123!"),
        headers=headers
    )

    assert response.status_code == 400
    assert "Current password is incorrect" in response.json()["detail"]
    login = client.post("/auth/login", json={
        "username": user["username"], "password": user["password"]
    })
    assert login.status_code == 200

@pytest.mark.parametrize("body", [
    password_body(new="alllowercase1!"),                  # no uppercase letter
    password_body(new="NoSpecial12345"),                  # no special character
    password_body(new="NewPass456!", confirm="Other789!"),  # confirmation mismatch
    password_body(new="SecurePass123!"),                  # same as the current password
])
def test_change_password_invalid_body_returns_422(client, body):
    """Test that weak, mismatched or unchanged passwords are rejected"""
    _, headers = register_account(client)
    response = client.post("/users/me/password", json=body, headers=headers)
    assert response.status_code == 422