
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import services.company_service as company_module
from crud.add_crud import Add_Sql
from crud.delete_crud import Delete_Sql
from crud.update_crud import Update_Sql
from database import models
from services.company_service import CompanyService

EMAIL = "valid.user@example.com"
TOKEN = "test-invitation-token"


@pytest.fixture(autouse=True)
def valid_inputs(monkeypatch):
    monkeypatch.setattr(company_module.InputValidator, "validate_id", lambda value: value)
    monkeypatch.setattr(company_module.InputValidator, "validate_name", lambda value: value)
    monkeypatch.setattr(company_module.InputValidator, "validate_email", lambda value: value)


@pytest.fixture
def no_transaction_db(monkeypatch):
    monkeypatch.setattr(models.session, "commit", lambda: None)
    monkeypatch.setattr(models.session, "rollback", lambda: None)


@pytest.fixture
def company():
    return SimpleNamespace(company_id=1, name="Test Company")


@pytest.fixture
def user():
    return SimpleNamespace(
        user_id=1,
        email=EMAIL,
        company_id=None
    )


@pytest.fixture
def invitation():
    return SimpleNamespace(
        company_id=1,
        invited_email=EMAIL,
        token=TOKEN,
        expires_at=None
    )


def test_add_user_to_company(monkeypatch, company, user):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an existing user can be successfully added to an existing company.
    Expected Result: The user's company association is updated.
    """
    get = Mock(side_effect=[[company], [user]])
    query = Mock()

    monkeypatch.setattr(company_module.Get_Sql, "get_sql", get)
    monkeypatch.setattr(company_module, "query_handling", query)

    CompanyService.add_user_to_company(1, 1)

    assert get.call_count == 2
    query.assert_called_once()
    assert query.call_args.args[0] == Update_Sql.update_sql


def test_add_user_to_company_company_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a user cannot be added when the specified company does not exist.
    Expected Result: A ValueError is raised indicating that the company does not exist.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="Company does not exist"):
        CompanyService.add_user_to_company(1, 1)


def test_add_user_to_company_user_not_found(monkeypatch, company):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a nonexistent user cannot be added to a company.
    Expected Result: A ValueError is raised indicating that the user does not exist.
    """
    get = Mock(side_effect=[[company], []])
    monkeypatch.setattr(company_module.Get_Sql, "get_sql", get)

    with pytest.raises(ValueError, match="User does not exist"):
        CompanyService.add_user_to_company(1, 1)


def test_add_user_to_company_already_belongs_to_company(monkeypatch, company, user):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a user who already belongs to another company cannot be added again.
    Expected Result: A ValueError is raised indicating that the user already belongs to a company.
    """
    user.company_id = 2

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[company], [user]])
    )

    with pytest.raises(ValueError, match="already belongs"):
        CompanyService.add_user_to_company(1, 1)


def test_delete_invitation(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an invitation can be successfully deleted.
    Expected Result: The deletion operation is executed and its result is returned.
    """
    query = Mock(return_value="Invitation deleted")
    monkeypatch.setattr(company_module, "query_handling", query)

    result = CompanyService.delete_invitation(TOKEN)

    assert result == "Invitation deleted"
    query.assert_called_once()
    assert query.call_args.args[0] == Delete_Sql.delete_sql


def test_create_company(monkeypatch, user, company, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a registered user without an existing company can create a company.
    Expected Result: The company is created, the user is added to it, and the company is returned.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[user])
    )
    monkeypatch.setattr(
        company_module,
        "query_handling",
        Mock(return_value=company)
    )
    add_user = Mock()
    monkeypatch.setattr(CompanyService, "add_user_to_company", add_user)

    result = CompanyService.create_company("Test Company", 1)

    assert result == company
    add_user.assert_called_once_with(user_id=1, company_id=1)


def test_create_company_user_not_registered(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an unregistered user cannot create a company.
    Expected Result: A ValueError is raised indicating that the user is not registered.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="not registered"):
        CompanyService.create_company("Test Company", 1)


def test_create_company_user_already_has_company(monkeypatch, user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a user who already belongs to a company cannot create another company.
    Expected Result: A ValueError is raised indicating that the user already belongs to a company.
    """
    user.company_id = 2

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[user])
    )

    with pytest.raises(ValueError, match="already belongs"):
        CompanyService.create_company("Test Company", 1)


def test_accept_invitation(monkeypatch, invitation, user, no_transaction_db):
    """
    Test Level: Unit
    Technique: State Transition Testing
    Purpose: Verify that a user transitions from invited to accepted.
    Expected Result: The user is added to the invited company and the invitation is deleted.
    """
    get = Mock(side_effect=[[invitation], [user]])
    query = Mock()
    add_user = Mock()

    monkeypatch.setattr(company_module.Get_Sql, "get_sql", get)
    monkeypatch.setattr(company_module, "query_handling", query)
    monkeypatch.setattr(CompanyService, "add_user_to_company", add_user)

    result = CompanyService.accept_invitation(1, 1, TOKEN)

    assert result is True
    add_user.assert_called_once_with(user_id=1, company_id=1)
    query.assert_called_once()
    assert query.call_args.args[0] == Delete_Sql.delete_sql


def test_accept_invitation_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation that does not exist or has expired cannot be accepted.
    Expected Result: A ValueError is raised indicating that the invitation does not exist or has expired.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="does not exist or has expired"):
        CompanyService.accept_invitation(1, 1, TOKEN)


def test_accept_invitation_wrong_company(monkeypatch, invitation, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation cannot be accepted for a company different from the invited company.
    Expected Result: A ValueError is raised indicating that the invitation does not belong to the specified company.
    """
    invitation.company_id = 2

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[invitation])
    )

    with pytest.raises(ValueError, match="does not belong"):
        CompanyService.accept_invitation(1, 1, TOKEN)


def test_accept_invitation_user_not_found(monkeypatch, invitation, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation cannot be accepted by a nonexistent user.
    Expected Result: A ValueError is raised indicating that the user does not exist.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[invitation], []])
    )

    with pytest.raises(ValueError, match="User does not exist"):
        CompanyService.accept_invitation(1, 1, TOKEN)


def test_accept_invitation_email_mismatch(monkeypatch, invitation, user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a user cannot accept an invitation sent to a different email address.
    Expected Result: A ValueError is raised indicating that the email does not match.
    """
    user.email = "different.user@example.com"

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[invitation], [user]])
    )

    with pytest.raises(ValueError, match="email does not match"):
        CompanyService.accept_invitation(1, 1, TOKEN)


def test_create_invitation(monkeypatch, company, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an administrator can successfully create an invitation for an eligible user.
    Expected Result: An invitation is stored, an invitation link is generated, and an invitation email is requested.
    """
    admin = SimpleNamespace(user_id=1, company_id=1)
    invited_user = SimpleNamespace(user_id=2, email=EMAIL, company_id=None)

    get = Mock(side_effect=[
        [company],
        [admin],
        [invited_user],
        []
    ])
    query = Mock()
    send_email = Mock()

    monkeypatch.setattr(company_module.Get_Sql, "get_sql", get)
    monkeypatch.setattr(company_module, "query_handling", query)
    monkeypatch.setattr(company_module.secrets, "token_urlsafe", lambda length: TOKEN)
    monkeypatch.setattr(company_module.EmailService, "send_invitation_email", send_email)

    result = CompanyService.create_invitation(EMAIL, 1, 1)

    assert result.endswith(f"token={TOKEN}")
    query.assert_called_once()
    assert query.call_args.args[0] == Add_Sql.add_invitation
    send_email.assert_called_once()


def test_create_invitation_company_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation cannot be created for a nonexistent company.
    Expected Result: A ValueError is raised indicating that the company does not exist.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="Company does not exist"):
        CompanyService.create_invitation(EMAIL, 1, 1)


def test_create_invitation_admin_not_found(monkeypatch, company, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation cannot be created when the inviting administrator does not exist.
    Expected Result: A ValueError is raised indicating that the inviting user does not exist.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[company], []])
    )

    with pytest.raises(ValueError, match="Inviting user does not exist"):
        CompanyService.create_invitation(EMAIL, 1, 1)


def test_create_invitation_user_not_found(monkeypatch, company, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an invitation cannot be created for an email that does not belong to a registered user.
    Expected Result: A ValueError is raised indicating that the user with the supplied email does not exist.
    """
    admin = SimpleNamespace(user_id=1, company_id=1)

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[company], [admin], []])
    )

    with pytest.raises(ValueError, match="User with this email does not exist"):
        CompanyService.create_invitation(EMAIL, 1, 1)


def test_remove_user_from_company(monkeypatch, user, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an existing user can be removed from their company.
    Expected Result: The user's company association is updated and the removal result is returned.
    """
    user.company_id = 1
    query = Mock(return_value="User removed")

    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[user])
    )
    monkeypatch.setattr(company_module, "query_handling", query)

    result = CompanyService.remove_user_from_company(1)

    assert result == "User removed"
    query.assert_called_once()
    assert query.call_args.args[0] == Update_Sql.update_sql


def test_remove_user_from_company_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that a nonexistent user cannot be removed from a company.
    Expected Result: A ValueError is raised indicating that the user does not exist.
    """
    monkeypatch.setattr(
        company_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="User does not exist"):
        CompanyService.remove_user_from_company(1)
