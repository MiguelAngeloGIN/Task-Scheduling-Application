
from unittest.mock import Mock

import pytest

import services.objective_service as objective_module
from crud.add_crud import Add_Sql
from crud.update_crud import Update_Sql
from database import models
from services.objective_service import ObjectiveService


@pytest.fixture(autouse=True)
def valid_inputs(monkeypatch):
    monkeypatch.setattr(objective_module.InputValidator, "validate_id", lambda value: value)
    monkeypatch.setattr(objective_module.InputValidator, "validate_name", lambda value: value)


@pytest.fixture
def no_transaction_db(monkeypatch):
    monkeypatch.setattr(models.session, "commit", lambda: None)
    monkeypatch.setattr(models.session, "rollback", lambda: None)


@pytest.fixture
def company():
    return Mock(company_id=1)


@pytest.fixture
def objective():
    return Mock(objective_id=1, archived=False)


def test_create_objective(monkeypatch, company, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an objective can be created for an existing company.
    Expected Result: The created objective is returned and the database operation is called.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[company]))
    query = Mock(return_value=objective)
    monkeypatch.setattr(objective_module, "query_handling", query)

    result = ObjectiveService.create_objective("Test Objective", 1, "Description")

    assert result == objective
    query.assert_called_once()
    assert query.call_args.args[0] == Add_Sql.add_objective


def test_create_objective_company_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that objective creation is rejected when the specified company is not registered.
    Expected Result: A ValueError is raised with the message 'Company is not registered'.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Company is not registered"):
        ObjectiveService.create_objective("Test Objective", 1, "Description")


def test_create_objective_database_failure(monkeypatch, company, no_transaction_db):
    """
    Test Level: Unit
    Technique: Exception Handling Testing
    Purpose: Verify that a database operation failure during objective creation is handled correctly.
    Expected Result: The ValueError raised by the database operation is propagated with its error message.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[company]))
    monkeypatch.setattr(
        objective_module,
        "query_handling",
        Mock(side_effect=ValueError("Objective name already exists"))
    )

    with pytest.raises(ValueError, match="already exists"):
        ObjectiveService.create_objective("Test Objective", 1, "Description")


def test_archive_objective(monkeypatch, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing / State Transition Testing
    Purpose: Verify that an existing objective can be archived.
    Expected Result: The method returns True and requests the objective update operation.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[objective]))
    query = Mock()
    monkeypatch.setattr(objective_module, "query_handling", query)

    result = ObjectiveService.archive_objective(1)

    assert result is True
    query.assert_called_once()
    assert query.call_args.args[0] == Update_Sql.update_sql


def test_archive_objective_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that archiving is rejected when the specified objective does not exist.
    Expected Result: A ValueError is raised with the message 'Objective not found'.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Objective not found"):
        ObjectiveService.archive_objective(1)


def test_calculate_objective_progress_all_completed(monkeypatch, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing / Boundary Value Testing
    Purpose: Verify objective progress when all associated tasks are completed.
    Expected Result: Objective progress is calculated as 100%.
    """
    tasks = [
        Mock(status="completed"),
        Mock(status="completed")
    ]

    monkeypatch.setattr(
        objective_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[objective], tasks])
    )

    assert ObjectiveService.calculate_objective_progress(1) == 100


def test_calculate_objective_progress_partially_completed(monkeypatch, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify objective progress when only some associated tasks are completed.
    Expected Result: Objective progress is calculated as 25%.
    """
    tasks = [
        Mock(status="completed"),
        Mock(status="pending"),
        Mock(status="pending"),
        Mock(status="pending")
    ]

    monkeypatch.setattr(
        objective_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[objective], tasks])
    )

    assert ObjectiveService.calculate_objective_progress(1) == 25


def test_calculate_objective_progress_none_completed(monkeypatch, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing / Boundary Value Testing
    Purpose: Verify objective progress when none of the associated tasks are completed.
    Expected Result: Objective progress is calculated as 0%.
    """
    tasks = [
        Mock(status="pending"),
        Mock(status="pending")
    ]

    monkeypatch.setattr(
        objective_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[objective], tasks])
    )

    assert ObjectiveService.calculate_objective_progress(1) == 0


def test_calculate_objective_progress_no_tasks(monkeypatch, objective, no_transaction_db):
    """
    Test Level: Unit
    Technique: Boundary Value Testing
    Purpose: Verify objective progress when the objective has no associated tasks.
    Expected Result: Objective progress is calculated as 0%.
    """
    monkeypatch.setattr(
        objective_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[objective], []])
    )

    assert ObjectiveService.calculate_objective_progress(1) == 0


def test_calculate_objective_progress_objective_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that progress calculation is rejected when the specified objective does not exist.
    Expected Result: A ValueError is raised with the message 'Objective not found'.
    """
    monkeypatch.setattr(objective_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Objective not found"):
        ObjectiveService.calculate_objective_progress(1)
