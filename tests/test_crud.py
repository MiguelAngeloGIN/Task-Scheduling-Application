
import uuid
from datetime import datetime, timedelta

import pytest

from crud.add_crud import Add_Sql
from crud.delete_crud import Delete_Sql
from crud.get_crud import Get_Sql
from crud.update_crud import Update_Sql
from database import models


@pytest.fixture
def company(db_session):
    item = models.Company(
        name=f"Test Company {uuid.uuid4().hex[:8]}"
    )
    db_session.add(item)
    db_session.flush()
    return item


@pytest.fixture
def user(db_session):
    item = models.User(
        first_name="Test",
        last_name="User",
        email="test@example.com",
        password_hash="test_hash"
    )
    db_session.add(item)
    db_session.flush()
    return item


@pytest.fixture
def team(db_session, company):
    item = models.Team(name="Test Team", company_id=company.company_id)
    db_session.add(item)
    db_session.flush()
    return item


@pytest.fixture
def objective(db_session, company):
    item = models.Objective(
        name="Test Objective",
        description="Test description",
        company_id=company.company_id
    )
    db_session.add(item)
    db_session.flush()
    return item


@pytest.fixture
def task(db_session, team, objective):
    item = models.Task(
        name="Test Task",
        description="Test description",
        status="pending",
        importance=3,
        deadline=datetime.now() + timedelta(days=5),
        team_id=team.team_id,
        objective_id=objective.objective_id
    )
    db_session.add(item)
    db_session.flush()
    return item


@pytest.fixture
def second_task(db_session, team, objective):
    item = models.Task(
        name="Second Task",
        description="Another task",
        status="pending",
        importance=2,
        deadline=datetime.now() + timedelta(days=7),
        team_id=team.team_id,
        objective_id=objective.objective_id
    )
    db_session.add(item)
    db_session.flush()
    return item


@pytest.mark.add
def test_add_company(db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a company can be successfully inserted into the database.
    Expected Result: A company record is created with a generated ID and the supplied name.
    """
    result = Add_Sql.add_company("New Company")
    db_session.flush()

    assert result.company_id is not None
    assert result.name == "New Company"


@pytest.mark.add
def test_add_user(db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a user can be successfully inserted into the database.
    Expected Result: A user record is created with a generated ID and the supplied email.
    """
    result = Add_Sql.add_user(
        "John",
        "Smith",
        "john@example.com",
        "hashed_password"
    )
    db_session.flush()

    assert result.user_id is not None
    assert result.email == "john@example.com"


@pytest.mark.add
def test_add_team(company, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a team can be created and associated with an existing company.
    Expected Result: A team record is created with a generated ID and the correct company ID.
    """
    result = Add_Sql.add_team("New Team", company.company_id)
    db_session.flush()

    assert result.team_id is not None
    assert result.name == "New Team"
    assert result.company_id == company.company_id


@pytest.mark.add
def test_add_objective(company, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that an objective can be created for an existing company.
    Expected Result: An objective record is created with a generated ID and the supplied name.
    """
    result = Add_Sql.add_objective(
        "New Objective",
        "Objective description",
        company.company_id
    )
    db_session.flush()

    assert result.objective_id is not None
    assert result.name == "New Objective"


@pytest.mark.add
def test_add_task(team, objective, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a task can be created and associated with a team and objective.
    Expected Result: A task record is created with a generated ID, supplied name and pending status.
    """
    deadline = datetime.now() + timedelta(days=5)

    result = Add_Sql.add_task(
        "New Task",
        "Task description",
        "pending",
        3,
        deadline,
        team.team_id,
        objective.objective_id
    )

    assert result.task_id is not None
    assert result.name == "New Task"
    assert result.status == "pending"


@pytest.mark.add
def test_add_dependency(task, second_task, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a dependency can be created between two existing tasks.
    Expected Result: A dependency record is created with the correct dependant and dependency IDs.
    """
    result = Add_Sql.add_dependency(
        task.task_id,
        second_task.task_id
    )
    db_session.flush()

    assert result.dependant == task.task_id
    assert result.dependency == second_task.task_id


@pytest.mark.add
def test_add_task_history(user, task, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a task history record can be created for an existing task.
    Expected Result: A history record is created with the correct action, author and task IDs.
    """
    result = Add_Sql.add_task_history(
        "create",
        "Task created",
        user.user_id,
        task.task_id
    )

    assert result.task_history_id is not None
    assert result.action == "create"
    assert result.author == user.user_id


@pytest.mark.add
def test_add_invitation(company, user, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that an invitation can be stored for an existing company and user.
    Expected Result: An invitation record is created with a generated ID and the supplied email.
    """
    expiry = datetime.now() + timedelta(days=2)

    result = Add_Sql.add_invitation(
        company.company_id,
        "invited@example.com",
        user.user_id,
        "test_invitation_token",
        expiry
    )
    db_session.flush()

    assert result.invitation_id is not None
    assert result.invited_email == "invited@example.com"


@pytest.mark.add
def test_add_team_member(team, user, db_session):
    """
    Test Level: Integration
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a user transitions from a non-member to a member of an existing team.
    Expected Result: The user is initially not a team member and becomes a member after the operation.
    """
    existing = db_session.query(models.TeamMember).filter_by(
        team_id=team.team_id,
        user_id=user.user_id
    ).first()

    assert existing is None

    result = Add_Sql.add_team_member(
        team.team_id,
        user.user_id
    )
    db_session.flush()

    assert result.team_id == team.team_id
    assert result.user_id == user.user_id

    existing = db_session.query(models.TeamMember).filter_by(
        team_id=team.team_id,
        user_id=user.user_id
    ).first()

    assert existing is not None


@pytest.mark.delete
def test_delete_sql(company, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that an existing company can be deleted from the database.
    Expected Result: The deletion confirmation is returned and the company record no longer exists.
    """
    result = Delete_Sql.delete_sql(
        models.Company,
        pk_value=company.company_id
    )

    assert result == "Company deleted."
    assert db_session.query(models.Company).filter_by(
        company_id=company.company_id
    ).first() is None


@pytest.mark.delete
def test_delete_sql_by_token(company, user, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that an invitation can be deleted using its token.
    Expected Result: The deletion confirmation is returned and the invitation record no longer exists.
    """
    invitation = Add_Sql.add_invitation(
        company.company_id,
        "invited@example.com",
        user.user_id,
        "delete_token",
        datetime.now() + timedelta(days=2)
    )
    db_session.flush()

    result = Delete_Sql.delete_sql(
        models.Invitation,
        token="delete_token"
    )

    assert result == "Invitation deleted."
    assert db_session.query(models.Invitation).filter_by(
        invitation_id=invitation.invitation_id
    ).first() is None


@pytest.mark.delete
def test_delete_sql_team_member(team, user, db_session):
    """
    Test Level: Integration
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a user transitions from being a team member to no longer being a member.
    Expected Result: The membership initially exists and is removed after the deletion.
    """
    Add_Sql.add_team_member(team.team_id, user.user_id)
    db_session.flush()

    existing = db_session.query(models.TeamMember).filter_by(
        team_id=team.team_id,
        user_id=user.user_id
    ).first()

    assert existing is not None

    result = Delete_Sql.delete_sql(
        models.TeamMember,
        pk_value={
            "team_id": team.team_id,
            "user_id": user.user_id
        }
    )

    assert result == "TeamMember deleted."

    existing = db_session.query(models.TeamMember).filter_by(
        team_id=team.team_id,
        user_id=user.user_id
    ).first()

    assert existing is None


@pytest.mark.delete
def test_delete_dependencies_by_task(task, second_task, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that all dependencies involving a specified task can be deleted.
    Expected Result: No dependency records involving the specified task remain in the database.
    """
    Add_Sql.add_dependency(task.task_id, second_task.task_id)
    db_session.flush()

    Delete_Sql.delete_dependencies_by_task(task.task_id)
    db_session.flush()

    result = db_session.query(models.Dependency).filter(
        (models.Dependency.dependant == task.task_id) |
        (models.Dependency.dependency == task.task_id)
    ).all()

    assert result == []


@pytest.mark.get
def test_get_sql(company):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that a company can be retrieved from the database using its ID.
    Expected Result: Exactly one matching company is returned with the correct name.
    """
    result = Get_Sql.get_sql(
        models.Company,
        company_id=company.company_id
    )

    assert len(result) == 1
    assert result[0].name == company.name


@pytest.mark.get
def test_get_sql_invalid_attribute():
    """
    Test Level: Integration
    Technique: Negative Testing
    Purpose: Verify that a database query rejects an invalid model attribute.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        Get_Sql.get_sql(models.Company, invalid_field="value")


@pytest.mark.get
def test_search_by_company_sql(company, user, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that users can be searched by email within a specific company.
    Expected Result: The matching user belonging to the specified company is returned.
    """
    user.company_id = company.company_id
    db_session.flush()

    result = Get_Sql.search_by_company_sql(
        models.User,
        company.company_id,
        "test@example",
        "email"
    )

    assert len(result) == 1
    assert result[0].email == "test@example.com"


@pytest.mark.get
def test_search_by_company_sql_invalid_attribute(company):
    """
    Test Level: Integration
    Technique: Negative Testing
    Purpose: Verify that searching by an invalid model attribute is rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        Get_Sql.search_by_company_sql(
            models.User,
            company.company_id,
            "test",
            "invalid_field"
        )


@pytest.mark.get
def test_search_all_users(user):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that users can be retrieved through a general email search.
    Expected Result: The matching user is returned.
    """
    result = Get_Sql.search_all_users("test@example")

    assert len(result) == 1
    assert result[0].email == "test@example.com"


@pytest.mark.get
def test_search_all_users_excluding_user(user):
    """
    Test Level: Integration
    Technique: Negative Testing
    Purpose: Verify that a specified user can be excluded from search results.
    Expected Result: The excluded user is not included in the returned results.
    """
    result = Get_Sql.search_all_users(
        "test@example",
        exclude_user_id=user.user_id
    )

    assert result == []


@pytest.mark.update
def test_update_sql(company, db_session):
    """
    Test Level: Integration
    Technique: Positive Testing
    Purpose: Verify that an existing company record can be updated.
    Expected Result: The company record contains the updated name in the database.
    """
    Update_Sql.update_sql(
        models.Company,
        company_id=company.company_id,
        name="Updated Company"
    )
    db_session.flush()

    result = db_session.query(models.Company).filter_by(
        company_id=company.company_id
    ).first()

    assert result.name == "Updated Company"


@pytest.mark.update
def test_update_sql_invalid_attribute(company):
    """
    Test Level: Integration
    Technique: Negative Testing
    Purpose: Verify that an update using an invalid model attribute is rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        Update_Sql.update_sql(
            models.Company,
            company_id=company.company_id,
            invalid_field="value"
        )


@pytest.mark.update
def test_update_sql_missing_record():
    """
    Test Level: Integration
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that an update cannot be performed on a nonexistent company record.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        Update_Sql.update_sql(
            models.Company,
            company_id=999999,
            name="Missing Company"
        )
