
import pytest

from utils.dependencies_util import (
    check_circular_dependencies,
    check_self_dependency
)


def test_check_circular_dependencies_no_cycle():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a graph containing valid dependencies without circular references is accepted.
    Expected Result: The function returns has_cycle=False.
    """
    task_graph = {
        1: [2],
        2: [3],
        3: []
    }

    result = check_circular_dependencies(task_graph)

    assert result["has_cycle"] is False


def test_check_circular_dependencies_direct_cycle():
    """
    Test Level: Unit
    Technique: Negative Testing / Cycle Detection
    Purpose: Verify that a direct circular dependency between two tasks is detected.
    Expected Result: The function identifies the cycle and returns the task IDs involved.
    """
    task_graph = {
        1: [2],
        2: [1]
    }

    result = check_circular_dependencies(task_graph)

    assert result["has_cycle"] is True
    assert result["culprit"] == 1
    assert result["cycle"] == [1, 2, 1]


def test_check_circular_dependencies_indirect_cycle():
    """
    Test Level: Unit
    Technique: Negative Testing / Cycle Detection
    Purpose: Verify that an indirect circular dependency involving multiple tasks is detected.
    Expected Result: The function identifies the complete cycle.
    """
    task_graph = {
        1: [2],
        2: [3],
        3: [1]
    }

    result = check_circular_dependencies(task_graph)

    assert result["has_cycle"] is True
    assert result["culprit"] == 1
    assert result["cycle"] == [1, 2, 3, 1]


def test_check_circular_dependencies_disconnected_cycle():
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a circular dependency in a disconnected part of the graph is still detected.
    Expected Result: The function identifies the cycle even when it is not connected to the first task.
    """
    task_graph = {
        1: [2],
        2: [],
        3: [4],
        4: [3]
    }

    result = check_circular_dependencies(task_graph)

    assert result["has_cycle"] is True
    assert result["cycle"] == [3, 4, 3]


def test_check_circular_dependencies_empty_graph():
    """
    Test Level: Unit
    Technique: Edge Case Testing
    Purpose: Verify the behaviour when the task graph contains no tasks.
    Expected Result: The function returns has_cycle=False.
    """
    result = check_circular_dependencies({})

    assert result["has_cycle"] is False


def test_check_self_dependency():
    """
    Test Level: Unit
    Technique: Negative Testing
    Purpose: Verify that a task cannot be assigned itself as a dependency.
    Expected Result: A ValueError is raised with the appropriate error message.
    """
    with pytest.raises(
        ValueError,
        match="A task can not depend on itself."
    ):
        check_self_dependency(1, 1)


def test_check_self_dependency_valid():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that two different task IDs are accepted as a valid dependency relationship.
    Expected Result: No exception is raised.
    """
    check_self_dependency(1, 2)
