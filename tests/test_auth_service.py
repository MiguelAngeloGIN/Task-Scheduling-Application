
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from argon2.exceptions import VerifyMismatchError

import services.auth_service as auth_module
from crud.add_crud import Add_Sql
from database import models
from services.auth_service import AuthService

EMAIL = "valid.user@example.com"
PASSWORD = "Password123!"


@pytest.fixture
def no_transaction_db(monkeypatch):
    monkeypatch.setattr(models.session, "commit", lambda: None)
    monkeypatch.setattr(models.session, "rollback", lambda: None)


@pytest.fixture
def valid_user():
    return SimpleNamespace(
        user_id=1,
        email=EMAIL,
        password_hash="hashed_password",
        is_admin=False,
        reset_token="reset-token",
        reset_token_expires_at=datetime.now(timezone.utc) + timedelta(minutes=30)
    )


def test_sign_up(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can successfully sign up with valid details.
    Expected Result: User creation is requested through query_handling and the result is returned.
    """
    monkeypatch.setattr(AuthService, "ph", SimpleNamespace(hash=lambda password: "hashed"))
    monkeypatch.setattr(auth_module.InputValidator, "validate_name", lambda value: value)
    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.InputValidator, "validate_password", lambda value: value)

    query = Mock(return_value="created")
    monkeypatch.setattr(auth_module, "query_handling", query)

    result = AuthService.sign_up("John", "Smith", EMAIL, PASSWORD)

    assert result == "created"
    query.assert_called_once()
    assert query.call_args.args[0] == Add_Sql.add_user


def test_generate_jwt(monkeypatch, valid_user):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a JWT is generated with the correct user information.
    Expected Result: A JWT token is returned with the correct subject, email, admin status and expiration.
    """
    generate = Mock(return_value="jwt-token")
    monkeypatch.setattr(auth_module.JWTUtils, "generate_jwt", generate)

    result = AuthService.generate_jwt(valid_user)

    assert result == "jwt-token"
    payload = generate.call_args.args[0]
    assert payload["sub"] == "1"
    assert payload["email"] == EMAIL
    assert payload["admin"] is False
    assert payload["exp"] > payload["iat"]


def test_login(monkeypatch, valid_user):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can log in with valid credentials.
    Expected Result: A JWT token is returned after successful authentication.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[valid_user]))
    monkeypatch.setattr(AuthService, "ph", SimpleNamespace(verify=lambda hashed, password: True))
    monkeypatch.setattr(AuthService, "generate_jwt", Mock(return_value="jwt-token"))

    assert AuthService.login(EMAIL, PASSWORD) == "jwt-token"


def test_login_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that login is rejected when the supplied email does not belong to an existing user.
    Expected Result: A ValueError is raised with an incorrect email or password message.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Incorrect email or password"):
        AuthService.login(EMAIL, PASSWORD)


def test_login_wrong_password(monkeypatch, valid_user):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that login is rejected when the user provides an incorrect password.
    Expected Result: A ValueError is raised with an incorrect email or password message.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[valid_user]))
    monkeypatch.setattr(
        AuthService,
        "ph",
        SimpleNamespace(
            verify=Mock(side_effect=VerifyMismatchError("Incorrect password"))
        )
    )

    with pytest.raises(ValueError, match="Incorrect email or password"):
        AuthService.login(EMAIL, PASSWORD)


def test_create_password_reset(monkeypatch, valid_user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that a password reset can be initiated for an existing user.
    Expected Result: A reset token is generated, the user record is updated, and a reset email is requested.
    """
    valid_user.reset_token = None

    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[valid_user]))
    monkeypatch.setattr(auth_module.secrets, "token_urlsafe", lambda length: "new-token")

    query = Mock()
    email = Mock()

    monkeypatch.setattr(auth_module, "query_handling", query)
    monkeypatch.setattr(auth_module.EmailService, "send_reset_email", email)

    result = AuthService.create_password_reset(EMAIL)

    assert result.endswith("token=new-token")
    query.assert_called_once()
    email.assert_called_once_with(EMAIL, result)


def test_create_password_reset_user_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a password reset cannot be initiated for a nonexistent user.
    Expected Result: A ValueError is raised indicating that the user does not exist.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_email", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="does not exist"):
        AuthService.create_password_reset(EMAIL)


def test_verify_reset_token(monkeypatch, valid_user):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a valid, unexpired reset token is accepted.
    Expected Result: The user associated with the token is returned.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_str", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[valid_user]))

    assert AuthService.verify_reset_token("reset-token") == valid_user


def test_verify_reset_token_invalid(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invalid or nonexistent reset token is rejected.
    Expected Result: A ValueError is raised indicating that the token is invalid or expired.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_str", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Invalid or expired"):
        AuthService.verify_reset_token("invalid-token")


def test_verify_reset_token_expired(monkeypatch, valid_user):
    """
    Test Level: Unit
    Technique: Time-based Testing / Negative Testing
    Purpose: Verify that a reset token is rejected after its expiration time.
    Expected Result: A ValueError is raised indicating that the token has expired, and the token is invalidated.
    """
    valid_user.reset_token_expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)

    monkeypatch.setattr(auth_module.InputValidator, "validate_str", lambda value: value)
    monkeypatch.setattr(auth_module.Get_Sql, "get_sql", Mock(return_value=[valid_user]))

    query = Mock()
    monkeypatch.setattr(auth_module, "query_handling", query)

    with pytest.raises(ValueError, match="expired"):
        AuthService.verify_reset_token("reset-token")

    query.assert_called_once()


def test_reset_password(monkeypatch, valid_user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can reset their password using a valid reset token and password.
    Expected Result: The password is updated and a password-reset confirmation email is requested.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_str", lambda value: value)
    monkeypatch.setattr(auth_module.InputValidator, "validate_password", lambda value: value)
    monkeypatch.setattr(AuthService, "verify_reset_token", Mock(return_value=valid_user))
    monkeypatch.setattr(AuthService, "ph", SimpleNamespace(hash=lambda password: "new-hash"))

    query = Mock()
    email = Mock()

    monkeypatch.setattr(auth_module, "query_handling", query)
    monkeypatch.setattr(auth_module.EmailService, "send_reset_confirmation_email", email)

    AuthService.reset_password("reset-token", PASSWORD)

    query.assert_called_once()
    email.assert_called_once_with(EMAIL)


def test_reset_password_email_failure_is_handled(monkeypatch, valid_user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Exception Handling Testing
    Purpose: Verify that the password-reset process handles a failure when sending the confirmation email.
    Expected Result: The email exception is handled without propagating to the caller.
    """
    monkeypatch.setattr(auth_module.InputValidator, "validate_str", lambda value: value)
    monkeypatch.setattr(auth_module.InputValidator, "validate_password", lambda value: value)
    monkeypatch.setattr(AuthService, "verify_reset_token", Mock(return_value=valid_user))
    monkeypatch.setattr(AuthService, "ph", SimpleNamespace(hash=lambda password: "new-hash"))
    monkeypatch.setattr(auth_module, "query_handling", Mock())
    monkeypatch.setattr(
        auth_module.EmailService,
        "send_reset_confirmation_email",
        Mock(side_effect=Exception("Email failed"))
    )

    AuthService.reset_password("reset-token", PASSWORD)
