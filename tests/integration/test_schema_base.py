import pytest
from pydantic import ValidationError
from app.schemas.base import UserBase, PasswordMixin, UserCreate, UserLogin
from app.schemas.user import PasswordUpdate, check_password_strength

def test_user_base_valid():
    """Test UserBase with valid data."""
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "username": "johndoe",
    }
    user = UserBase(**data)
    assert user.first_name == "John"
    assert user.email == "john.doe@example.com"


def test_user_base_invalid_email():
    """Test UserBase with invalid email."""
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "invalid-email",
        "username": "johndoe",
    }
    with pytest.raises(ValidationError):
        UserBase(**data)


def test_password_mixin_valid():
    """Test PasswordMixin with valid password."""
    data = {"password": "SecurePass123"}
    password_mixin = PasswordMixin(**data)
    assert password_mixin.password == "SecurePass123"


def test_password_mixin_invalid_short_password():
    """Test PasswordMixin with short password."""
    data = {"password": "short"}
    with pytest.raises(ValidationError):
        PasswordMixin(**data)


def test_password_mixin_no_uppercase():
    """Test PasswordMixin with no uppercase letter."""
    data = {"password": "lowercase1"}
    with pytest.raises(ValidationError, match="Password must contain at least one uppercase letter"):
        PasswordMixin(**data)


def test_password_mixin_no_lowercase():
    """Test PasswordMixin with no lowercase letter."""
    data = {"password": "UPPERCASE1"}
    with pytest.raises(ValidationError, match="Password must contain at least one lowercase letter"):
        PasswordMixin(**data)


def test_password_mixin_no_digit():
    """Test PasswordMixin with no digit."""
    data = {"password": "NoDigitsHere"}
    with pytest.raises(ValidationError, match="Password must contain at least one digit"):
        PasswordMixin(**data)


def test_user_create_valid():
    """Test UserCreate with valid data."""
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "username": "johndoe",
        "password": "SecurePass123",
    }
    user_create = UserCreate(**data)
    assert user_create.username == "johndoe"
    assert user_create.password == "SecurePass123"


def test_user_create_invalid_password():
    """Test UserCreate with invalid password."""
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "username": "johndoe",
        "password": "short",
    }
    with pytest.raises(ValidationError):
        UserCreate(**data)


def test_user_login_valid():
    """Test UserLogin with valid data."""
    data = {"username": "johndoe", "password": "SecurePass123"}
    user_login = UserLogin(**data)
    assert user_login.username == "johndoe"


def test_user_login_invalid_username():
    """Test UserLogin with short username."""
    data = {"username": "jd", "password": "SecurePass123"}
    with pytest.raises(ValidationError):
        UserLogin(**data)


def test_user_login_invalid_password():
    """Test UserLogin with invalid password."""
    data = {"username": "johndoe", "password": "short"}
    with pytest.raises(ValidationError):
        UserLogin(**data)

# tests/unit/test_user_schemas.py

import pytest
from pydantic import ValidationError
from app.schemas.user import PasswordUpdate, check_password_strength


@pytest.mark.parametrize("password", [
    "StrongPass1!",
    "Abcdef1@",         # exactly 8 characters
    "Another-Pass9",
])
def test_check_password_strength_accepts_strong_passwords(password):
    """A password meeting every rule is returned unchanged"""
    assert check_password_strength(password) == password


@pytest.mark.parametrize("password, message", [
    ("Ab1!", "at least 8 characters"),
    ("lowercase1!", "uppercase letter"),
    ("UPPERCASE1!", "lowercase letter"),
    ("NoDigits!!", "digit"),
    ("NoSpecial123", "special character"),
])
def test_check_password_strength_rejects_weak_passwords(password, message):
    """Each broken rule gives its own error message"""
    with pytest.raises(ValueError, match=message):
        check_password_strength(password)


def make_password_update(**overrides):
    """Build a valid password update body, changing only what a test needs"""
    data = {
        "current_password": "OldPass123!",
        "new_password": "NewPass456!",
        "confirm_new_password": "NewPass456!",
    }
    data.update(overrides)
    return data


def test_password_update_valid():
    """A valid password change is accepted"""
    update = PasswordUpdate(**make_password_update())
    assert update.new_password == "NewPass456!"


def test_password_update_confirmation_mismatch():
    """The new password and its confirmation must match"""
    with pytest.raises(ValidationError, match="do not match"):
        PasswordUpdate(**make_password_update(confirm_new_password="Different789!"))


def test_password_update_same_as_current():
    """The new password must be different from the current one"""
    with pytest.raises(ValidationError, match="must be different"):
        PasswordUpdate(**make_password_update(
            new_password="OldPass123!", confirm_new_password="OldPass123!"
        ))


@pytest.mark.parametrize("new_password, message", [
    ("alllowercase1!", "uppercase letter"),
    ("NoDigitsHere!", "digit"),
    ("NoSpecial1234", "special character"),
])
def test_password_update_weak_new_password(new_password, message):
    """The new password must meet the strength rules"""
    with pytest.raises(ValidationError, match=message):
        PasswordUpdate(**make_password_update(
            new_password=new_password, confirm_new_password=new_password
        ))


def test_password_update_short_new_password():
    """A new password under 8 characters is rejected"""
    with pytest.raises(ValidationError):
        PasswordUpdate(**make_password_update(
            new_password="Ab1!", confirm_new_password="Ab1!"
        ))