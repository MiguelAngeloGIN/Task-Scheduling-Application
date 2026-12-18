from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from crud.add_crud import Add_Sql
from crud.delete_crud import Delete_Sql
from crud.get_crud import Get_Sql
from crud.update_crud import Update_Sql
from database import models
from library.validators import InputValidator
from services.team_service import TeamService


@pytest.fixture(autouse=True)
def valid_inputs(monkeypatch):
    monkeypatch.setattr(InputValidator, "validate_id", lambda value: value)
    monkeypatch.setattr(InputValidator, "validate_name", lambda value: value)


def make_user(**kwargs):
    defaults = {
        "user_id": 1,
        "company_id": 10,
        "is_admin": False,
        "led_team_id": None
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def make_team(**kwargs):
    defaults = {
        "team_id": 5,
        "company_id": 10,
        "is_active": True
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


# create_team

def test_create_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a team can be created for an existing company.
    Expected Result: The newly created team is returned successfully.
    """
    company = SimpleNamespace(company_id=10)
    created_team = make_team()

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[company]))
    monkeypatch.setattr(
        "services.team_service.query_handling",
        Mock(return_value=created_team)
    )

    result = TeamService.create_team("Development", 10)

    assert result == created_team


def test_create_team_company_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that team creation is rejected when the specified company does not exist.
    Expected Result: A ValueError is raised with the message 'Company does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Company does not exist"):
        TeamService.create_team("Development", 10)


# deactivate_team

def test_deactivate_team(monkeypatch):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that an active team transitions to an inactive state.
    Expected Result: The team update operation is called with is_active set to False.
    """
    team = make_team()
    update = Mock(return_value=True)

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[team]))
    monkeypatch.setattr(
        "services.team_service.query_handling", update
    )

    result = TeamService.deactivate_team(5)

    assert result is True
    update.assert_called_once_with(
        Update_Sql.update_sql,
        model=models.Team,
        team_id=5,
        is_active=False
    )


def test_deactivate_team_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that deactivation is rejected when the specified team does not exist.
    Expected Result: A ValueError is raised with the message 'Team does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Team does not exist"):
        TeamService.deactivate_team(5)


# add_user_to_team

def test_add_user_to_team(monkeypatch):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a user transitions from a non-member to a member of an existing team.
    Expected Result: The team membership creation operation is successfully executed.
    """
    user = make_user()
    team = make_team()
    membership = []

    get_sql = Mock(side_effect=[[user], [team], membership])
    add_member = Mock(return_value=True)

    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)
    monkeypatch.setattr(
        "services.team_service.query_handling", add_member
    )

    result = TeamService.add_user_to_team(1, 5)

    assert result is True
    add_member.assert_called_once_with(
        Add_Sql.add_team_member, 5, 1
    )


def test_add_user_to_team_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that a user cannot be added to a team if the user does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        TeamService.add_user_to_team(1, 5)


def test_add_user_to_team_admin(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that administrator accounts cannot be added as team members.
    Expected Result: A ValueError is raised with the message 'Admin users cannot be added'.
    """
    admin = make_user(is_admin=True)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[admin]))

    with pytest.raises(ValueError, match="Admin users cannot be added"):
        TeamService.add_user_to_team(1, 5)


def test_add_user_to_team_team_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that a user cannot be added when the specified team does not exist.
    Expected Result: A ValueError is raised with the message 'Team does not exist'.
    """
    user = make_user()
    get_sql = Mock(side_effect=[[user], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="Team does not exist"):
        TeamService.add_user_to_team(1, 5)


def test_add_user_to_team_already_member(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that an existing team member cannot be added to the same team again.
    Expected Result: A ValueError is raised with a message indicating that the user is already a member.
    """
    user = make_user()
    team = make_team()
    membership = [SimpleNamespace(user_id=1, team_id=5)]

    get_sql = Mock(side_effect=[[user], [team], membership])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="already a member"):
        TeamService.add_user_to_team(1, 5)


def test_add_user_to_team_different_company(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user cannot be added to a team belonging to a different company.
    Expected Result: A ValueError is raised with a message indicating that both must belong to the same company.
    """
    user = make_user(company_id=20)
    team = make_team(company_id=10)

    get_sql = Mock(side_effect=[[user], [team], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="same company"):
        TeamService.add_user_to_team(1, 5)


# remove_user_from_team

def test_remove_user_from_team(monkeypatch):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a user transitions from being a team member to no longer being a member.
    Expected Result: The team membership deletion operation is successfully executed.
    """
    user = make_user()
    team = make_team()
    membership = [SimpleNamespace(user_id=1, team_id=5)]

    get_sql = Mock(side_effect=[[user], [team], membership])
    delete = Mock(return_value=True)

    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)
    monkeypatch.setattr(
        "services.team_service.query_handling", delete
    )

    result = TeamService.remove_user_from_team(1, 5)

    assert result is True
    delete.assert_called_once_with(
        Delete_Sql.delete_sql,
        model=models.TeamMember,
        pk_value={"team_id": 5, "user_id": 1}
    )


def test_remove_user_from_team_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that team membership removal is rejected when the specified user does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(side_effect=[[], []]))

    with pytest.raises(ValueError, match="User does not exist"):
        TeamService.remove_user_from_team(1, 5)


def test_remove_user_from_team_team_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that membership removal is rejected when the specified team does not exist.
    Expected Result: A ValueError is raised with the message 'Team does not exist'.
    """
    user = make_user()
    get_sql = Mock(side_effect=[[user], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="Team does not exist"):
        TeamService.remove_user_from_team(1, 5)


def test_remove_user_from_team_not_member(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who is not a member of a team cannot be removed from it.
    Expected Result: A ValueError is raised with a message indicating that the user is not a member.
    """
    user = make_user()
    team = make_team()
    get_sql = Mock(side_effect=[[user], [team], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="not a member"):
        TeamService.remove_user_from_team(1, 5)


# assign_team_leader

def test_assign_team_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that an eligible team member transitions into the team leader role.
    Expected Result: The user update operation is called with led_team_id set to the specified team's ID.
    """
    user = make_user()
    team = make_team()
    membership = [SimpleNamespace(user_id=1, team_id=5)]
    get_sql = Mock(side_effect=[[user], [team], membership])
    update = Mock(return_value=True)

    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)
    monkeypatch.setattr(
        "services.team_service.query_handling", update
    )

    result = TeamService.assign_team_leader(1, 5)

    assert result is True
    update.assert_called_once_with(
        Update_Sql.update_sql,
        model=models.User,
        user_id=1,
        led_team_id=5
    )


def test_assign_team_leader_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that team leader assignment is rejected when the specified user does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_admin(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that administrator accounts cannot be assigned as team leaders.
    Expected Result: A ValueError is raised with the message 'Admin users cannot be assigned'.
    """
    admin = make_user(is_admin=True)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[admin]))

    with pytest.raises(ValueError, match="Admin users cannot be assigned"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_team_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that team leader assignment is rejected when the specified team does not exist.
    Expected Result: A ValueError is raised with the message 'Team does not exist'.
    """
    user = make_user()
    get_sql = Mock(side_effect=[[user], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="Team does not exist"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_different_company(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user cannot become the leader of a team belonging to a different company.
    Expected Result: A ValueError is raised with a message indicating that both must belong to the same company.
    """
    user = make_user(company_id=20)
    team = make_team(company_id=10)
    get_sql = Mock(side_effect=[[user], [team]])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="same company"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_not_member(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who is not a member of a team cannot be assigned as its leader.
    Expected Result: A ValueError is raised with a message indicating that the user is not a member.
    """
    user = make_user()
    team = make_team()
    get_sql = Mock(side_effect=[[user], [team], []])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="not a member"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_already_leads_another_team(
    monkeypatch
):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who already leads another team cannot be assigned to lead an additional team.
    Expected Result: A ValueError is raised with a message indicating that the user already leads another team.
    """
    user = make_user(led_team_id=8)
    team = make_team()
    membership = [SimpleNamespace(user_id=1, team_id=5)]
    get_sql = Mock(side_effect=[[user], [team], membership])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="another team"):
        TeamService.assign_team_leader(1, 5)


def test_assign_team_leader_already_leads_this_team(
    monkeypatch
):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who is already the leader of a team cannot be assigned as its leader again.
    Expected Result: A ValueError is raised with a message indicating that the user already leads this team.
    """
    user = make_user(led_team_id=5)
    team = make_team()
    membership = [SimpleNamespace(user_id=1, team_id=5)]
    get_sql = Mock(side_effect=[[user], [team], membership])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    with pytest.raises(ValueError, match="already the leader of this team"):
        TeamService.assign_team_leader(1, 5)


# remove_team_leader

def test_remove_team_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a team leader transitions back to a regular team member.
    Expected Result: The user update operation is called with led_team_id set to None.
    """
    user = make_user(led_team_id=5)
    update = Mock(return_value=True)

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))
    monkeypatch.setattr(
        "services.team_service.query_handling", update
    )

    result = TeamService.remove_team_leader(1, 5)

    assert result is True
    update.assert_called_once_with(
        Update_Sql.update_sql,
        model=models.User,
        user_id=1,
        led_team_id=None
    )


def test_remove_team_leader_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning / Negative Testing
    Purpose: Verify that team leader removal is rejected when the specified user does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        TeamService.remove_team_leader(1, 5)


def test_remove_team_leader_user_not_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who is not a team leader cannot have their team leader role removed.
    Expected Result: A ValueError is raised with a message indicating that the user is not a team leader.
    """
    user = make_user(led_team_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    with pytest.raises(ValueError, match="not a team leader"):
        TeamService.remove_team_leader(1, 5)


def test_remove_team_leader_wrong_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user's team leader role cannot be removed for a team they do not lead.
    Expected Result: A ValueError is raised with a message indicating that the user is not the leader of the specified team.
    """
    user = make_user(led_team_id=8)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    with pytest.raises(ValueError, match="not the leader of this team"):
        TeamService.remove_team_leader(1, 5)