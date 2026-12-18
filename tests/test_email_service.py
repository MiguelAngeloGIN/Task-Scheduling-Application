
from unittest.mock import Mock

import pytest

import services.email_service as email_module
from services.email_service import EmailService

EMAIL = "valid.user@example.com"
RESET_LINK = "http://localhost:5001/auth/new-password?token=test-token"
COMPANY = "Test Company"


def test_send_reset_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a password reset email is prepared and sent with the correct recipient, subject, and content.
    Expected Result: The email function is called once with the correct details and HTML enabled.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    EmailService.send_reset_email(EMAIL, RESET_LINK)

    send.assert_called_once()
    assert send.call_args.kwargs["to_email"] == EMAIL
    assert send.call_args.kwargs["subject"] == "Your password reset token"
    assert RESET_LINK in send.call_args.kwargs["body"]
    assert send.call_args.kwargs["html"] is True


def test_send_reset_email_failure(monkeypatch):
    """
    Test Level: Unit
    Technique: Exception Handling Testing / Negative Testing
    Purpose: Verify that a failure in the underlying email function is handled when sending a password reset email.
    Expected Result: A ValueError is raised with the message 'Failed to send reset token'.
    """
    monkeypatch.setattr(
        email_module,
        "send_email",
        Mock(side_effect=Exception("Email failed"))
    )

    with pytest.raises(ValueError, match="Failed to send reset token"):
        EmailService.send_reset_email(EMAIL, RESET_LINK)


def test_send_reset_email_invalid_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that an invalid email address is rejected before attempting to send a password reset email.
    Expected Result: A ValueError is raised and the email function is not called.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    with pytest.raises(ValueError):
        EmailService.send_reset_email("invalid-email", RESET_LINK)

    send.assert_not_called()


def test_send_reset_confirmation_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a password reset confirmation email is sent to the correct recipient.
    Expected Result: The email function is called once with the expected recipient and subject.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    EmailService.send_reset_confirmation_email(EMAIL)

    send.assert_called_once()
    assert send.call_args.kwargs["to_email"] == EMAIL
    assert send.call_args.kwargs["subject"] == "Your password has been reset"


def test_send_reset_confirmation_email_failure(monkeypatch):
    """
    Test Level: Unit
    Technique: Exception Handling Testing / Negative Testing
    Purpose: Verify that a failure in the underlying email function is handled when sending a password reset confirmation.
    Expected Result: A ValueError is raised with the message 'Failed to send confirmation email'.
    """
    monkeypatch.setattr(
        email_module,
        "send_email",
        Mock(side_effect=Exception("Email failed"))
    )

    with pytest.raises(ValueError, match="Failed to send confirmation email"):
        EmailService.send_reset_confirmation_email(EMAIL)


def test_send_reset_confirmation_email_invalid_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that an invalid email address is rejected before attempting to send a password reset confirmation.
    Expected Result: A ValueError is raised and the email function is not called.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    with pytest.raises(ValueError):
        EmailService.send_reset_confirmation_email("invalid-email")

    send.assert_not_called()


def test_send_invitation_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an invitation email contains the correct recipient, company name, invitation link, and subject.
    Expected Result: The email function is called once with the expected details and HTML enabled.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    EmailService.send_invitation_email(EMAIL, RESET_LINK, COMPANY)

    send.assert_called_once()
    assert send.call_args.kwargs["to_email"] == EMAIL
    assert send.call_args.kwargs["subject"] == f"Invitation from {COMPANY}"
    assert COMPANY in send.call_args.kwargs["body"]
    assert RESET_LINK in send.call_args.kwargs["body"]
    assert send.call_args.kwargs["html"] is True


def test_send_invitation_email_failure(monkeypatch):
    """
    Test Level: Unit
    Technique: Exception Handling Testing / Negative Testing
    Purpose: Verify that a failure in the underlying email function is handled when sending an invitation.
    Expected Result: A ValueError is raised with the message 'Failed to send invitation email'.
    """
    monkeypatch.setattr(
        email_module,
        "send_email",
        Mock(side_effect=Exception("Email failed"))
    )

    with pytest.raises(ValueError, match="Failed to send invitation email"):
        EmailService.send_invitation_email(EMAIL, RESET_LINK, COMPANY)


def test_send_invitation_email_invalid_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that an invalid email address is rejected before attempting to send an invitation.
    Expected Result: A ValueError is raised and the email function is not called.
    """
    send = Mock()
    monkeypatch.setattr(email_module, "send_email", send)

    with pytest.raises(ValueError):
        EmailService.send_invitation_email(
            "invalid-email",
            RESET_LINK,
            COMPANY
        )

    send.assert_not_called()
