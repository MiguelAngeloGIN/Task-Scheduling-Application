import pytest
from datetime import datetime

from database import models
from crud.get_crud import Get_Sql
from crud.add_crud import Add_Sql

@pytest.fixture
def db_session():
    """Provides a clean DB session for each test."""
    session = models.session
    yield session
    session.rollback()

@pytest.fixture
def task_factory(db_session, objective_factory, team_factory, user_factory):
    def create_task(
        name="TaskA",
        description="Desc",
        importance=5,
        deadline="2030-01-01T12:00:00",
        status="pending",
        objective_id=None,
        team_id=None,
        author_id=None
    ):
        # Ensure objective exists
        if objective_id is None:
            objective = objective_factory()
            objective_id = objective.objective_id
        else:
            objective = Get_Sql.get_sql(models.Objective, objective_id=objective_id)[0]

        # Ensure team exists
        if team_id is None:
            team = team_factory(company_id=objective.company_id)
            team_id = team.team_id

        # Ensure author exists
        if author_id is None:
            author = user_factory(company_id=objective.company_id)
            author_id = author.user_id

        deadline_dt = datetime.fromisoformat(deadline)

        task = Add_Sql.add_task(
            name=name,
            description=description,
            status=status,
            importance=importance,
            deadline=deadline_dt,
            team_id=team_id,
            objective_id=objective_id
        )

        db_session.flush()
        return task
    return create_task
