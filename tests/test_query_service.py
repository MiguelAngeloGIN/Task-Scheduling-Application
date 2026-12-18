
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from crud.get_crud import Get_Sql
from database import models
from library.validators import InputValidator
from services.query_service import QueryService


@pytest.fixture(autouse=True)
def valid_inputs(monkeypatch):
    monkeypatch.setattr(InputValidator, "validate_id", lambda value: value)
    monkeypatch.setattr(InputValidator, "validate_str", lambda value: value)


def make_user(**kwargs):
    defaults = {
        "user_id": 1,
        "company_id": 10,
        "led_team_id": None,
        "email": "user@example.com"
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def make_team(**kwargs):
    defaults = {
        "team_id": 1,
        "company_id": 10,
        "name": "Development"
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def make_task(**kwargs):
    defaults = {
        "task_id": 1,
        "objective_id": 10,
        "team_id": 5,
        "status": "pending",
        "name": "Test task"
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


# get_company_users

def test_get_company_users(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an administrator can retrieve users belonging to their company.
    Expected Result: The company's user list is returned successfully.
    """
    admin = make_user()
    users = [admin, make_user(user_id=2)]

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(side_effect=[[admin], users]))

    result = QueryService.get_company_users(1)

    assert result == users


def test_get_company_users_admin_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that company user retrieval is rejected when the administrator does not exist.
    Expected Result: A ValueError is raised with the message 'Admin does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Admin does not exist"):
        QueryService.get_company_users(1)


def test_get_company_users_admin_without_company(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that an administrator without an associated company cannot retrieve company users.
    Expected Result: A ValueError is raised indicating that the administrator does not belong to a company.
    """
    admin = make_user(company_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[admin]))

    with pytest.raises(ValueError, match="does not belong to a company"):
        QueryService.get_company_users(1)


# get_company_user

def test_get_company_user(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a specific user can be retrieved from the specified company.
    Expected Result: The matching user is returned successfully.
    """
    user = make_user()
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    result = QueryService.get_company_user(1, 10)

    assert result == user


def test_get_company_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that retrieval is rejected when the specified user does not belong to the company.
    Expected Result: A ValueError is raised with the message 'User does not exist in this company'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist in this company"):
        QueryService.get_company_user(1, 10)


# get_company_teams

def test_get_company_teams(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an administrator can retrieve the teams belonging to their company.
    Expected Result: The company's team list is returned successfully.
    """
    admin = make_user()
    teams = [make_team()]

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(side_effect=[[admin], teams]))

    result = QueryService.get_company_teams(1)

    assert result == teams


def test_get_company_teams_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that company teams can be retrieved using a search term.
    Expected Result: The matching team list is returned and the retrieval operation is called twice.
    """
    admin = make_user()
    teams = [make_team()]

    get_sql = Mock(side_effect=[[admin], teams])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    result = QueryService.get_company_teams(1, "Dev")

    assert result == teams
    assert get_sql.call_count == 2


def test_get_company_teams_admin_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that team retrieval is rejected when the administrator does not exist.
    Expected Result: A ValueError is raised with the message 'Admin does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Admin does not exist"):
        QueryService.get_company_teams(1)


def test_get_company_teams_admin_without_company(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that an administrator without an associated company cannot retrieve company teams.
    Expected Result: A ValueError is raised indicating that the administrator does not belong to a company.
    """
    admin = make_user(company_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[admin]))

    with pytest.raises(ValueError, match="does not belong to a company"):
        QueryService.get_company_teams(1)


# get_company_team

def test_get_company_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a specific team can be retrieved from the specified company.
    Expected Result: The matching team is returned successfully.
    """
    team = make_team()
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[team]))

    assert QueryService.get_company_team(1, 10) == team


def test_get_company_team_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that team retrieval is rejected when the specified team does not belong to the company.
    Expected Result: A ValueError is raised with the message 'Team does not exist in this company'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Team does not exist in this company"):
        QueryService.get_company_team(1, 10)


# Basic record retrieval methods

@pytest.mark.parametrize(
    "method,model_name,argument",
    [
        (QueryService.get_user, "User", 1),
        (QueryService.get_task, "Task", 1),
        (QueryService.get_company, "Company", 10),
        (QueryService.get_team, "Team", 1),
        (QueryService.get_invitation, "Invitation", "token123"),
        (QueryService.get_objective, "Objective", 10),
    ]
)
def test_basic_get_methods(monkeypatch, method, model_name, argument):
    """
    Test Level: Unit
    Technique: Positive Testing / Parametrized Testing
    Purpose: Verify that the basic retrieval methods return existing records for their respective models.
    Expected Result: Each retrieval method returns the matching record successfully.
    """
    record = SimpleNamespace()
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[record]))

    result = method(argument)

    assert result == record


@pytest.mark.parametrize(
    "method,argument,error_message",
    [
        (QueryService.get_user, 1, "User does not exist"),
        (QueryService.get_task, 1, "Task does not exist"),
        (QueryService.get_company, 10, "Company does not exist"),
        (QueryService.get_team, 1, "Team does not exist"),
        (QueryService.get_invitation, "token123", "Invitation does not exist"),
        (QueryService.get_objective, 10, "Objective does not exist"),
    ]
)
def test_basic_get_methods_not_found(
    monkeypatch, method, argument, error_message
):
    """
    Test Level: Unit
    Technique: Negative Testing / Parametrized Testing
    Purpose: Verify that each basic retrieval method handles records that do not exist.
    Expected Result: Each method raises a ValueError with its corresponding error message.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match=error_message):
        method(argument)


# get_user_by_email

def test_get_user_by_email(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can be retrieved using their email address.
    Expected Result: The matching user is returned successfully.
    """
    user = make_user()
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    assert QueryService.get_user_by_email("user@example.com") == user


def test_get_user_by_email_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that email-based retrieval handles an email address with no matching user.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        QueryService.get_user_by_email("user@example.com")


# get_team_by_leader

def test_get_team_by_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that the team associated with a team leader can be retrieved.
    Expected Result: The leader's team is returned successfully.
    """
    user = make_user(led_team_id=5)
    team = make_team(team_id=5)

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[user], [team]])
    )

    assert QueryService.get_team_by_leader(1) == team


def test_get_team_by_leader_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that team retrieval is rejected when the specified user does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        QueryService.get_team_by_leader(1)


def test_get_team_by_leader_user_not_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a user who is not a team leader cannot retrieve a team through the leader lookup.
    Expected Result: A ValueError is raised with the message 'User is not a team leader'.
    """
    user = make_user(led_team_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    with pytest.raises(ValueError, match="User is not a team leader"):
        QueryService.get_team_by_leader(1)


# get_objectives_by_company

def test_get_objectives_by_company(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that objectives belonging to a company can be retrieved.
    Expected Result: The company's objective list is returned successfully.
    """
    objectives = [SimpleNamespace(objective_id=1)]
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=objectives))

    assert QueryService.get_objectives_by_company(10) == objectives


def test_get_objectives_by_company_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that company objectives can be retrieved using a search term.
    Expected Result: The matching objectives are returned and the retrieval operation is executed.
    """
    objectives = [SimpleNamespace(objective_id=1)]
    get_sql = Mock(return_value=objectives)
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    result = QueryService.get_objectives_by_company(10, "Project")

    assert result == objectives
    assert get_sql.called


def test_get_objectives_by_company_empty(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that objective retrieval handles a company with no objectives.
    Expected Result: A ValueError is raised with the message 'No objectives found'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="No objectives found"):
        QueryService.get_objectives_by_company(10)


# get_objective_by_task

def test_get_objective_by_task(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that the objective associated with an existing task can be retrieved.
    Expected Result: The task's objective is returned successfully.
    """
    objective = SimpleNamespace(objective_id=10)
    task = make_task(objective=objective)

    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[task]))

    assert QueryService.get_objective_by_task(1) == objective


def test_get_objective_by_task_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that objective retrieval is rejected when the specified task does not exist.
    Expected Result: A ValueError is raised with the message 'Task does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Task does not exist"):
        QueryService.get_objective_by_task(1)


def test_get_objective_by_task_without_objective(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that objective retrieval handles a task without an associated objective.
    Expected Result: A ValueError is raised with the message 'Objective does not exist'.
    """
    task = make_task(objective=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[task]))

    with pytest.raises(ValueError, match="Objective does not exist"):
        QueryService.get_objective_by_task(1)


# get_tasks_by_objective

def test_get_tasks_by_objective(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that tasks associated with an existing objective can be retrieved.
    Expected Result: The objective's task list is returned successfully.
    """
    objective = SimpleNamespace(objective_id=10)
    tasks = [make_task()]

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[objective], tasks])
    )

    assert QueryService.get_tasks_by_objective(10, 20) == tasks


def test_get_tasks_by_objective_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval is rejected when the specified objective does not exist.
    Expected Result: A ValueError is raised with the message 'Objective not found'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Objective not found"):
        QueryService.get_tasks_by_objective(10, 20)


def test_get_tasks_by_objective_no_tasks(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval handles an objective with no associated tasks.
    Expected Result: A ValueError is raised with the message 'No tasks found'.
    """
    objective = SimpleNamespace(objective_id=10)

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[objective], []])
    )

    with pytest.raises(ValueError, match="No tasks found"):
        QueryService.get_tasks_by_objective(10, 20)


# get_tasks_by_team_leader

def test_get_tasks_by_team_leader(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a team leader can retrieve tasks assigned to their team.
    Expected Result: The team's task list is returned successfully.
    """
    user = make_user(led_team_id=5)
    tasks = [make_task(team_id=5)]

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[user], tasks])
    )

    assert QueryService.get_tasks_by_team_leader(1) == tasks


def test_get_tasks_by_team_leader_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a team leader can search tasks assigned to their team.
    Expected Result: The matching tasks are returned and the retrieval operation is called twice.
    """
    user = make_user(led_team_id=5)
    tasks = [make_task(team_id=5)]
    get_sql = Mock(side_effect=[[user], tasks])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    result = QueryService.get_tasks_by_team_leader(1, "Test")

    assert result == tasks
    assert get_sql.call_count == 2


def test_get_tasks_by_team_leader_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval is rejected when the specified team leader does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        QueryService.get_tasks_by_team_leader(1)


def test_get_tasks_by_team_leader_no_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval is rejected when the user is not assigned as a team leader.
    Expected Result: A ValueError is raised with the message 'Team not found'.
    """
    user = make_user(led_team_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    with pytest.raises(ValueError, match="Team not found"):
        QueryService.get_tasks_by_team_leader(1)


def test_get_tasks_by_team_leader_no_tasks(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval handles a team leader whose team has no tasks.
    Expected Result: A ValueError is raised with the message 'No tasks found'.
    """
    user = make_user(led_team_id=5)
    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[user], []])
    )

    with pytest.raises(ValueError, match="No tasks found"):
        QueryService.get_tasks_by_team_leader(1)


# is_team_leader

def test_is_team_leader_true(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that the method identifies a user who is a team leader.
    Expected Result: The method returns True.
    """
    user = make_user(led_team_id=5)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    assert QueryService.is_team_leader(1) is True


def test_is_team_leader_false(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that the method identifies a user who is not a team leader.
    Expected Result: The method returns False.
    """
    user = make_user(led_team_id=None)
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[user]))

    assert QueryService.is_team_leader(1) is False


def test_is_team_leader_user_not_found(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that team leader verification handles a user who does not exist.
    Expected Result: A ValueError is raised with the message 'User does not exist'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User does not exist"):
        QueryService.is_team_leader(1)


# Search methods

def test_search_user(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that users can be searched by email within a specified company.
    Expected Result: The matching users are returned and the search operation receives the correct arguments.
    """
    users = [make_user()]
    search = Mock(return_value=users)
    monkeypatch.setattr(Get_Sql, "search_by_company_sql", search)

    result = QueryService.search_user("user", 10)

    assert result == users
    search.assert_called_once_with(models.User, 10, "user", "email")


def test_search_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that teams can be searched by name within a specified company.
    Expected Result: The matching teams are returned and the search operation receives the correct arguments.
    """
    teams = [make_team()]
    search = Mock(return_value=teams)
    monkeypatch.setattr(Get_Sql, "search_by_company_sql", search)

    result = QueryService.search_team("Dev", 10)

    assert result == teams
    search.assert_called_once_with(models.Team, 10, "Dev", "name")


def test_search_all_users(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that users can be searched across all companies while excluding a specified user.
    Expected Result: The matching users are returned and the exclusion ID is passed to the search operation.
    """
    users = [make_user()]
    search = Mock(return_value=users)
    monkeypatch.setattr(Get_Sql, "search_all_users", search)

    result = QueryService.search_all_users("user", exclude_user_id=1)

    assert result == users
    search.assert_called_once_with("user", exclude_user_id=1)


# get_tasks_for_dependency

def test_get_tasks_for_dependency(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that tasks available as dependencies for a specified task can be retrieved.
    Expected Result: The available task list is returned successfully.
    """
    task = make_task()
    tasks = [make_task(task_id=2)]

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[[task], tasks])
    )

    result = QueryService.get_tasks_for_dependency(1)

    assert result == tasks


def test_get_tasks_for_dependency_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that available dependency tasks can be filtered using a search term.
    Expected Result: The matching task list is returned and the retrieval operation is called twice.
    """
    task = make_task()
    tasks = [make_task(task_id=2)]
    get_sql = Mock(side_effect=[[task], tasks])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    result = QueryService.get_tasks_for_dependency(1, "Test")

    assert result == tasks
    assert get_sql.call_count == 2


# get_dependencies_by_objective

def test_get_dependencies_by_objective(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that dependencies associated with an objective can be retrieved.
    Expected Result: The matching dependencies are returned from the query.
    """
    dependencies = [SimpleNamespace(dependant=1, dependency=2)]

    query = Mock()
    query.join.return_value = query
    query.filter.return_value = query
    query.all.return_value = dependencies

    fake_session = SimpleNamespace(query=Mock(return_value=query))
    monkeypatch.setattr(models, "session", fake_session)

    result = QueryService.get_dependencies_by_objective(10)

    assert result == dependencies
    query.all.assert_called_once()


# get_tasks_by_user

def test_get_tasks_by_user(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can retrieve tasks assigned to their team.
    Expected Result: The tasks associated with the user's team are returned successfully.
    """
    memberships = [SimpleNamespace(team_id=5)]
    tasks = [make_task(team_id=5)]

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[memberships, tasks])
    )

    assert QueryService.get_tasks_by_user(1) == tasks


def test_get_tasks_by_user_not_in_team(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval is rejected when the user is not a member of any team.
    Expected Result: A ValueError is raised with the message 'User is not part of any team'.
    """
    monkeypatch.setattr(Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="User is not part of any team"):
        QueryService.get_tasks_by_user(1)


def test_get_tasks_by_user_no_tasks(monkeypatch):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval handles a user whose team has no available tasks.
    Expected Result: A ValueError is raised with the message 'No available tasks found'.
    """
    memberships = [SimpleNamespace(team_id=5)]

    monkeypatch.setattr(
        Get_Sql, "get_sql", Mock(side_effect=[memberships, []])
    )

    with pytest.raises(ValueError, match="No available tasks found"):
        QueryService.get_tasks_by_user(1)


def test_get_tasks_by_user_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a user can search tasks assigned to their team.
    Expected Result: The matching tasks are returned and the retrieval operation is called twice.
    """
    memberships = [SimpleNamespace(team_id=5)]
    tasks = [make_task(team_id=5)]
    get_sql = Mock(side_effect=[memberships, tasks])
    monkeypatch.setattr(Get_Sql, "get_sql", get_sql)

    result = QueryService.get_tasks_by_user(1, "Test")

    assert result == tasks
    assert get_sql.call_count == 2


# get_dependencies_by_task

def test_get_dependencies_by_task(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that dependencies associated with a specific task can be retrieved.
    Expected Result: The matching dependencies are returned from the query.
    """
    dependencies = [SimpleNamespace(dependant=1, dependency=2)]

    query = Mock()
    query.join.return_value = query
    query.filter.return_value = query
    query.all.return_value = dependencies

    fake_session = SimpleNamespace(query=Mock(return_value=query))
    monkeypatch.setattr(models, "session", fake_session)

    result = QueryService.get_dependencies_by_task(1)

    assert result == dependencies
    query.all.assert_called_once()


def test_get_dependencies_by_task_with_search(monkeypatch):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that dependencies associated with a task can be filtered using a search term.
    Expected Result: The matching dependencies are returned and the query applies the expected filters.
    """
    dependencies = [SimpleNamespace(dependant=1, dependency=2)]

    query = Mock()
    query.join.return_value = query
    query.filter.return_value = query
    query.all.return_value = dependencies

    fake_session = SimpleNamespace(query=Mock(return_value=query))
    monkeypatch.setattr(models, "session", fake_session)

    result = QueryService.get_dependencies_by_task(1, "Test")

    assert result == dependencies
    assert query.filter.call_count == 2
