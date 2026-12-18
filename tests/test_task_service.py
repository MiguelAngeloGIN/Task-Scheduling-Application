
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import services.task_service as task_module
from crud.add_crud import Add_Sql
from crud.delete_crud import Delete_Sql
from crud.update_crud import Update_Sql
from database import models
from services.task_service import TaskService


@pytest.fixture(autouse=True)
def valid_inputs(monkeypatch):
    monkeypatch.setattr(task_module.InputValidator, "validate_id", lambda value: value)
    monkeypatch.setattr(
        TaskService,
        "validators",
        {
            "name": lambda value: value,
            "description": lambda value: value,
            "importance": lambda value: value,
            "deadline": lambda value: value
        }
    )


@pytest.fixture
def no_transaction_db(monkeypatch):
    monkeypatch.setattr(models.session, "commit", lambda: None)
    monkeypatch.setattr(models.session, "rollback", lambda: None)


@pytest.fixture
def task():
    return SimpleNamespace(
        task_id=1,
        name="Test Task",
        description="Description",
        status="pending",
        importance=3,
        deadline=datetime.now() + timedelta(days=5),
        team_id=1,
        objective_id=1,
        priority_score=0
    )


def test_create_task(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a task can be created with valid details and associated with an objective and team.
    Expected Result: The created task is returned, and task creation and history recording are called.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[Mock()]))

    add_task = Mock(return_value=task)
    add_history = Mock()

    monkeypatch.setattr(Add_Sql, "add_task", add_task)
    monkeypatch.setattr(Add_Sql, "add_task_history", add_history)

    result = TaskService.create_task(
        "Test Task",
        "Description",
        3,
        "2027-01-20T12:00:00",
        1,
        1,
        5
    )

    assert result == task
    add_task.assert_called_once()
    add_history.assert_called_once()


def test_create_task_objective_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task creation is rejected when the specified objective does not exist.
    Expected Result: A ValueError is raised, and the task creation operation is not called.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[]))
    add_task = Mock()
    monkeypatch.setattr(Add_Sql, "add_task", add_task)

    with pytest.raises(ValueError, match="valid objective"):
        TaskService.create_task(
            "Test Task",
            "Description",
            3,
            "2027-01-20T12:00:00",
            1,
            1,
            5
        )

    add_task.assert_not_called()


def test_delete_task(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an existing task can be deleted and its deletion recorded in task history.
    Expected Result: The task deletion and history recording operations are called successfully.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))
    delete = Mock()
    history = Mock()

    monkeypatch.setattr(Delete_Sql, "delete_sql", delete)
    monkeypatch.setattr(Add_Sql, "add_task_history", history)

    result = TaskService.delete_task(1, 5)

    assert result is True
    delete.assert_called_once_with(models.Task, 1)
    history.assert_called_once()


def test_update_task(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an existing task can be updated with valid changes.
    Expected Result: The task update operation is called with the specified task ID and updated name.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))
    update = Mock()
    monkeypatch.setattr(Update_Sql, "update_sql", update)

    result = TaskService.update_task(1, name="Updated Task")

    assert result is True
    update.assert_called_once_with(
        models.Task,
        task_id=1,
        name="Updated Task"
    )


def test_update_task_invalid_field(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a task cannot be updated using an unsupported field.
    Expected Result: A ValueError is raised with the message 'Cannot update field'.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))

    with pytest.raises(ValueError, match="Cannot update field"):
        TaskService.update_task(1, unknown_field="value")


def test_update_task_no_changes(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that an update is rejected when the provided value does not change the existing task.
    Expected Result: A ValueError is raised with the message 'No updates provided'.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))

    with pytest.raises(ValueError, match="No updates provided"):
        TaskService.update_task(1, name="Test Task")


def test_add_dependencies(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a valid dependency can be added between two tasks belonging to the same objective.
    Expected Result: The dependency creation operation is called with the correct task IDs.
    """
    dependant = SimpleNamespace(task_id=1, objective_id=10)
    dependency = SimpleNamespace(task_id=2, objective_id=10)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[dependant], [dependency]])
    )
    monkeypatch.setattr(
        task_module.QueryService,
        "get_dependencies_by_objective",
        Mock(return_value=[])
    )
    monkeypatch.setattr(task_module, "check_self_dependency", Mock())
    monkeypatch.setattr(
        task_module,
        "check_circular_dependencies",
        Mock(return_value={"has_cycle": False})
    )

    add_dependency = Mock()
    monkeypatch.setattr(Add_Sql, "add_dependency", add_dependency)

    result = TaskService.add_dependencies(1, [2])

    assert result is True
    add_dependency.assert_called_once_with(1, 2)


def test_add_dependencies_self_dependency(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a task cannot be assigned as a dependency of itself.
    Expected Result: A ValueError is raised indicating that a task cannot depend on itself.
    """
    dependant = SimpleNamespace(task_id=1, objective_id=10)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[dependant], [dependant]])
    )
    monkeypatch.setattr(
        task_module.QueryService,
        "get_dependencies_by_objective",
        Mock(return_value=[])
    )
    monkeypatch.setattr(
        task_module,
        "check_self_dependency",
        Mock(side_effect=ValueError("A task cannot depend on itself"))
    )

    with pytest.raises(ValueError, match="cannot depend on itself"):
        TaskService.add_dependencies(1, [1])


def test_add_dependencies_different_objectives(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that dependencies cannot be created between tasks belonging to different objectives.
    Expected Result: A ValueError is raised indicating that both tasks must belong to the same objective.
    """
    dependant = SimpleNamespace(task_id=1, objective_id=10)
    dependency = SimpleNamespace(task_id=2, objective_id=20)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[dependant], [dependency]])
    )
    monkeypatch.setattr(
        task_module.QueryService,
        "get_dependencies_by_objective",
        Mock(return_value=[])
    )
    monkeypatch.setattr(task_module, "check_self_dependency", Mock())

    with pytest.raises(ValueError, match="same objective"):
        TaskService.add_dependencies(1, [2])


def test_add_dependencies_circular_dependency(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that adding a dependency that creates a circular dependency is rejected.
    Expected Result: A ValueError is raised with the message 'Circular dependency'.
    """
    dependant = SimpleNamespace(task_id=1, objective_id=10)
    dependency = SimpleNamespace(task_id=2, objective_id=10)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(side_effect=[[dependant], [dependency]])
    )
    monkeypatch.setattr(
        task_module.QueryService,
        "get_dependencies_by_objective",
        Mock(return_value=[])
    )
    monkeypatch.setattr(task_module, "check_self_dependency", Mock())
    monkeypatch.setattr(
        task_module,
        "check_circular_dependencies",
        Mock(return_value={"has_cycle": True, "cycle": [1, 2, 1]})
    )

    with pytest.raises(ValueError, match="Circular dependency"):
        TaskService.add_dependencies(1, [2])


def test_remove_dependencies(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that an existing dependency can be removed from a task.
    Expected Result: The dependency deletion operation is called with the correct dependency ID.
    """
    dependency = SimpleNamespace(dependant=1, dependency=2)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(return_value=[dependency])
    )
    delete = Mock()
    monkeypatch.setattr(Delete_Sql, "delete_sql", delete)

    result = TaskService.remove_dependencies(1, [2])

    assert result is True
    delete.assert_called_once_with(models.Dependency, 2)


def test_remove_dependencies_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that dependency removal is rejected when the specified dependency does not exist.
    Expected Result: A ValueError is raised with the message 'Dependency not found'.
    """
    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="Dependency not found"):
        TaskService.remove_dependencies(1, [2])


def test_remove_dependencies_wrong_task(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a dependency cannot be removed through a task to which it does not belong.
    Expected Result: A ValueError is raised indicating that the dependency does not belong to the specified task.
    """
    dependency = SimpleNamespace(dependant=5, dependency=2)

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(return_value=[dependency])
    )

    with pytest.raises(ValueError, match="does not belong"):
        TaskService.remove_dependencies(1, [2])


def test_complete_task(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: State Transition Testing / Positive Testing
    Purpose: Verify that a pending task transitions to the completed state.
    Expected Result: The task status is updated to completed, its dependencies are removed, and task history is recorded.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))

    update = Mock()
    delete = Mock()
    history = Mock()

    monkeypatch.setattr(Update_Sql, "update_sql", update)
    monkeypatch.setattr(Delete_Sql, "delete_dependencies_by_task", delete)
    monkeypatch.setattr(Add_Sql, "add_task_history", history)

    result = TaskService.complete_task(1, 5)

    assert result is True
    update.assert_called_once_with(models.Task, task_id=1, status="completed")
    delete.assert_called_once_with(1)
    history.assert_called_once()


def test_complete_task_not_found(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task completion is rejected when the specified task does not exist.
    Expected Result: A ValueError is raised with the message 'Task not found'.
    """
    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[]))

    with pytest.raises(ValueError, match="Task not found"):
        TaskService.complete_task(1, 5)


def test_complete_task_already_completed(monkeypatch, task, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a task that is already completed cannot be completed again.
    Expected Result: A ValueError is raised with a message indicating that the task is already completed.
    """
    task.status = "completed"

    monkeypatch.setattr(task_module.Get_Sql, "get_sql", Mock(return_value=[task]))

    with pytest.raises(ValueError, match="already completed"):
        TaskService.complete_task(1, 5)


def test_get_sorted_tasks_by_objective(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that tasks belonging to an objective can be retrieved and processed for priority and dependency ordering.
    Expected Result: The sorted task list is returned after priority calculation and dependency ordering.
    """
    tasks = [
        SimpleNamespace(
            task_id=1,
            deadline=datetime.now() + timedelta(days=5),
            importance=3,
            priority_score=0
        ),
        SimpleNamespace(
            task_id=2,
            deadline=datetime.now() + timedelta(days=2),
            importance=5,
            priority_score=0
        )
    ]

    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(return_value=tasks)
    )
    monkeypatch.setattr(
        task_module.PriorityService,
        "calculate_priority",
        Mock(return_value=0.8)
    )
    monkeypatch.setattr(
        task_module.PriorityService,
        "sort_tasks_by_priority",
        Mock(side_effect=lambda items: items)
    )
    monkeypatch.setattr(
        task_module.QueryService,
        "get_dependencies_by_objective",
        Mock(return_value=[])
    )

    apply_order = Mock(return_value=tasks)
    monkeypatch.setattr(
        task_module.PriorityService,
        "apply_dependency_order",
        apply_order
    )

    result = TaskService.get_sorted_tasks_by_objective(1)

    assert result == tasks
    apply_order.assert_called_once()


def test_get_sorted_tasks_by_objective_no_tasks(monkeypatch, no_transaction_db):
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that task retrieval is rejected when an objective has no tasks.
    Expected Result: A ValueError is raised with the message 'No tasks found'.
    """
    monkeypatch.setattr(
        task_module.Get_Sql,
        "get_sql",
        Mock(return_value=[])
    )

    with pytest.raises(ValueError, match="No tasks found"):
        TaskService.get_sorted_tasks_by_objective(1)
