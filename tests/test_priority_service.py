
from types import SimpleNamespace

from services.priority_service import PriorityService


def test_calculate_priority_equal_deadlines():
    """
    Test Level: Unit
    Technique: Positive Testing / Boundary Value Testing
    Purpose: Verify that priority is calculated correctly when the minimum and maximum deadlines are equal.
    Expected Result: The calculated priority score is 0.75.
    """
    score = PriorityService.calculate_priority(
        deadline=10,
        importance=3,
        max_deadline=10,
        min_deadline=10
    )

    assert score == 0.75


def test_calculate_priority_earlier_deadline_gets_higher_score():
    """
    Test Level: Unit
    Technique: Positive Testing / Comparative Testing
    Purpose: Verify that an earlier deadline produces a higher priority score than a later deadline.
    Expected Result: The task with the earlier deadline receives a higher score.
    """
    earliest = PriorityService.calculate_priority(10, 3, 20, 10)
    latest = PriorityService.calculate_priority(20, 3, 20, 10)

    assert earliest > latest


def test_calculate_priority_higher_importance_gets_higher_score():
    """
    Test Level: Unit
    Technique: Positive Testing / Comparative Testing
    Purpose: Verify that a higher importance value increases the calculated priority score.
    Expected Result: The task with higher importance receives a higher score.
    """
    low = PriorityService.calculate_priority(10, 1, 10, 10)
    high = PriorityService.calculate_priority(10, 5, 10, 10)

    assert high > low


def test_sort_tasks_by_priority():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that tasks are sorted according to their priority scores in descending order.
    Expected Result: Tasks are returned from highest to lowest priority.
    """
    tasks = [
        SimpleNamespace(task_id=1, priority_score=0.3),
        SimpleNamespace(task_id=2, priority_score=0.9),
        SimpleNamespace(task_id=3, priority_score=0.6)
    ]

    result = PriorityService.sort_tasks_by_priority(tasks)

    assert [task.task_id for task in result] == [2, 3, 1]


def test_sort_tasks_by_priority_empty_list():
    """
    Test Level: Unit
    Technique: Negative Testing / Boundary Value Testing
    Purpose: Verify that sorting handles an empty task list.
    Expected Result: An empty list is returned without raising an exception.
    """
    result = PriorityService.sort_tasks_by_priority([])

    assert result == []


def test_apply_dependency_order():
    """
    Test Level: Unit
    Technique: Positive Testing / State-Based Testing
    Purpose: Verify that task dependencies determine the order in which tasks are returned.
    Expected Result: Dependencies are respected, so prerequisite tasks appear before dependent tasks.
    """
    tasks = [
        SimpleNamespace(task_id=1, priority_score=0.9),
        SimpleNamespace(task_id=2, priority_score=0.8),
        SimpleNamespace(task_id=3, priority_score=0.7)
    ]

    dependencies = [
        SimpleNamespace(dependant=1, dependency=2),
        SimpleNamespace(dependant=2, dependency=3)
    ]

    result = PriorityService.apply_dependency_order(tasks, dependencies)

    assert [task.task_id for task in result] == [3, 2, 1]


def test_apply_dependency_order_without_dependencies():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that task ordering works when no dependencies exist.
    Expected Result: Tasks retain their original priority order.
    """
    tasks = [
        SimpleNamespace(task_id=1, priority_score=0.9),
        SimpleNamespace(task_id=2, priority_score=0.8)
    ]

    result = PriorityService.apply_dependency_order(tasks, [])

    assert [task.task_id for task in result] == [1, 2]

def test_normalization_does_not_exceed_one():
    """
    Test Level: Unit
    Technique: Boundary Value Testing / Negative Testing
    Purpose: Verify that the priority score does not exceed the maximum allowed value.
    Expected Result: The calculated priority score is no greater than 1.
    """
    score = PriorityService.calculate_priority(
        deadline=10,
        importance=5,
        max_deadline=20,
        min_deadline=10
    )

    assert score <= 1 