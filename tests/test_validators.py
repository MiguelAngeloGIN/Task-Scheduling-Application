
import pytest
from datetime import datetime, timedelta

from library.validators import InputValidator


@pytest.mark.parametrize("name", ["Miguel", "AB", "A" * 100])
def test_validate_name_valid(name):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that valid names within the permitted length range are accepted.
    Expected Result: The original valid name is returned.
    """
    assert InputValidator.validate_name(name) == name


@pytest.mark.parametrize("name", ["A", "A" * 101, "", "   ", 123])
def test_validate_name_invalid(name):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that names with invalid types, lengths or empty values are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_name(name)


def test_validate_name_strips_whitespace():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that leading and trailing whitespace is removed from a valid name.
    Expected Result: The trimmed name is returned.
    """
    assert InputValidator.validate_name(" Miguel ") == "Miguel"


@pytest.mark.parametrize("description", ["Task description", "", "A" * 500])
def test_validate_description_valid(description):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that valid descriptions, including empty descriptions, are accepted.
    Expected Result: The supplied description is returned.
    """
    assert InputValidator.validate_description(description) == description


@pytest.mark.parametrize("description", ["A" * 501, 123, None])
def test_validate_description_invalid(description):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that descriptions exceeding the length limit or having invalid types are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_description(description)


def test_validate_description_strips_whitespace():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that leading and trailing whitespace is removed from a description.
    Expected Result: The trimmed description is returned.
    """
    assert InputValidator.validate_description(" Task ") == "Task"


@pytest.mark.parametrize("value", ["Hello", "123", " A "])
def test_validate_str_valid(value):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that valid non-empty string inputs are accepted.
    Expected Result: The trimmed string is returned.
    """
    assert InputValidator.validate_str(value) == value.strip()


@pytest.mark.parametrize("value", ["", "   ", 123, None])
def test_validate_str_invalid(value):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that empty strings, whitespace-only strings and non-string values are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_str(value)


@pytest.mark.parametrize("email", [
    "test@example.com",
    "user123@gmail.com",
    " user@example.com "
])
def test_validate_email_valid(email):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that valid email addresses are accepted, including those with surrounding whitespace.
    Expected Result: The trimmed email address is returned.
    """
    assert InputValidator.validate_email(email) == email.strip()


@pytest.mark.parametrize("email", [
    "test",
    "test@",
    "@example.com",
    "a@b.c",
    "A" * 101,
    123,
    None
])
def test_validate_email_invalid(email):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that malformed, oversized and non-string email inputs are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_email(email)


@pytest.mark.parametrize("password", [
    "Password1!",
    "Test1234@",
    "Abcdefg1#",
    "A" * 7 + "1a!"
])
def test_validate_password_valid(password):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that passwords satisfying the required length and character rules are accepted.
    Expected Result: The original valid password is returned.
    """
    assert InputValidator.validate_password(password) == password


@pytest.mark.parametrize("password", [
    "Pass1!",
    "A" * 18 + "1a!",
    "password1!",
    "PASSWORD1!",
    "Password!!",
    "Password123",
    12345678,
    None
])
def test_validate_password_invalid(password):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that passwords failing length, character or type requirements are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_password(password)


@pytest.mark.parametrize("importance", [1, 2, 3, 4, 5])
def test_validate_importance_valid(importance):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Boundary Value Analysis / Positive Testing
    Purpose: Verify that importance values within the permitted range are accepted.
    Expected Result: The supplied importance value is returned.
    """
    assert InputValidator.validate_importance(importance) == importance


@pytest.mark.parametrize("importance", [0, 6, -1, 2.5, "3", None])
def test_validate_importance_invalid(importance):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Boundary Value Analysis / Negative Testing
    Purpose: Verify that importance values outside the permitted range or with invalid types are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_importance(importance)


def test_validate_deadline_valid():
    """
    Test Level: Unit
    Technique: Positive Testing
    Purpose: Verify that a future datetime is accepted as a valid deadline.
    Expected Result: The supplied future deadline is returned.
    """
    deadline = datetime.now() + timedelta(days=1)
    assert InputValidator.validate_deadline(deadline) == deadline


@pytest.mark.parametrize("deadline", [
    datetime.now() - timedelta(days=1),
    datetime.now(),
    "2027-01-01",
    None
])
def test_validate_deadline_invalid(deadline):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Boundary Value Analysis / Negative Testing
    Purpose: Verify that past, current and non-datetime deadlines are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_deadline(deadline)


@pytest.mark.parametrize("value, expected", [
    (1, 1),
    ("10", 10),
    ("25", 25),
    (-5, -5)
])
def test_validate_id_valid(value, expected):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that integer values and convertible integer strings are accepted.
    Expected Result: The input is returned as an integer.
    """
    assert InputValidator.validate_id(value) == expected


@pytest.mark.parametrize("value", ["abc", None, "1.5"])
def test_validate_id_invalid(value):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that values that cannot be converted into integers are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_id(value)


@pytest.mark.parametrize("dependencies", [
    [1, 2, 3],
    [5],
    [],
    None
])
def test_validate_dependencies_valid(dependencies):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Positive Testing
    Purpose: Verify that valid dependency lists, empty lists and None are accepted.
    Expected Result: The dependency list is returned, with None converted to an empty list.
    """
    assert InputValidator.validate_dependencies(dependencies) == (dependencies or [])


@pytest.mark.parametrize("dependencies", [
    "1,2,3",
    123,
    [1, "2", 3],
    [None]
])
def test_validate_dependencies_invalid(dependencies):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Negative Testing
    Purpose: Verify that dependency inputs with invalid types or non-integer elements are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_dependencies(dependencies)


@pytest.mark.parametrize("progress", [0, 25, 50, 75, 100, 50.5])
def test_validate_progress_valid(progress):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Boundary Value Analysis / Positive Testing
    Purpose: Verify that progress values within the permitted range are accepted.
    Expected Result: The supplied progress value is returned.
    """
    assert InputValidator.validate_progress(progress) == progress


@pytest.mark.parametrize("progress", [-1, 101, "50", None])
def test_validate_progress_invalid(progress):
    """
    Test Level: Unit
    Technique: Equivalence Partitioning (EP) / Boundary Value Analysis / Negative Testing
    Purpose: Verify that progress values outside the permitted range or with invalid types are rejected.
    Expected Result: A ValueError is raised.
    """
    with pytest.raises(ValueError):
        InputValidator.validate_progress(progress)
