import pytest

from crud.get_crud import Get_Sql
from database import models
from services.company_service import CompanyService


def test_create_invitation_valid_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning
    Purpose: Verify a valid invitation is created for a valid email and company.
    Expected Result: Function returns an invitation link string.
    """
    company = company_factory()
    admin = user_factory(company_id=company.company_id, is_admin=True)
    invited = user_factory(company_id=None)

    link = CompanyService.create_invitation(
        invited_email=invited.email,
        company_id=company.company_id,
        invited_by=admin.user_id
    )

    assert isinstance(link, str)
    assert "accept-invitation" in link


def test_create_invitation_invalid_email_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning
    Purpose: Ensure invalid email fails validation.
    Expected Result: Raises ValueError.
    """
    company = company_factory()
    admin = user_factory(company_id=company.company_id, is_admin=True)

    with pytest.raises(ValueError):
        CompanyService.create_invitation(
            invited_email="not-an-email",
            company_id=company.company_id,
            invited_by=admin.user_id
        )


def test_create_invitation_user_already_in_company_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning
    Purpose: Ensure invitation cannot be created for a user already in the company.
    Expected Result: Raises ValueError.
    """
    company = company_factory()
    admin = user_factory(company_id=company.company_id, is_admin=True)
    invited = user_factory(company_id=company.company_id)

    with pytest.raises(ValueError):
        CompanyService.create_invitation(
            invited_email=invited.email,
            company_id=company.company_id,
            invited_by=admin.user_id
        )


def test_create_invitation_admin_not_in_company_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning
    Purpose: Ensure admin must belong to the company to invite.
    Expected Result: Raises ValueError.
    """
    company = company_factory()
    admin = user_factory(company_id=None, is_admin=True)
    invited = user_factory(company_id=None)

    with pytest.raises(ValueError):
        CompanyService.create_invitation(
            invited_email=invited.email,
            company_id=company.company_id,
            invited_by=admin.user_id
        )


def test_accept_invitation_valid_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: State Transition Testing
    Purpose: Ensure user transitions from invited → accepted.
    Expected Result: User.company_id updated, invitation deleted.
    """
    company = company_factory()
    admin = user_factory(company_id=company.company_id, is_admin=True)
    invited = user_factory(company_id=None)

    link = CompanyService.create_invitation(
        invited_email=invited.email,
        company_id=company.company_id,
        invited_by=admin.user_id
    )

    token = link.split("token=")[1]

    result = CompanyService.accept_invitation(
        user_id=invited.user_id,
        company_id=company.company_id,
        token=token
    )

    assert result is True

    updated = Get_Sql.get_sql(models.User, user_id=invited.user_id)[0]
    assert updated.company_id == company.company_id


def test_accept_invitation_wrong_company_unit(db_session, company_factory, user_factory):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning
    Purpose: Ensure invitation cannot be accepted for the wrong company.
    Expected Result: Raises ValueError.
    """
    company1 = company_factory()
    company2 = company_factory(name="OtherCompany")

    admin = user_factory(company_id=company1.company_id, is_admin=True)
    invited = user_factory(company_id=None)

    link = CompanyService.create_invitation(
        invited_email=invited.email,
        company_id=company1.company_id,
        invited_by=admin.user_id
    )

    token = link.split("token=")[1]

    with pytest.raises(ValueError):
        CompanyService.accept_invitation(
            user_id=invited.user_id,
            company_id=company2.company_id,
            token=token
        )
