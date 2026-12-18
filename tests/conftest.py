
import os
import uuid
from datetime import datetime

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from database import models
from crud import add_crud, delete_crud, get_crud, update_crud
from crud.get_crud import Get_Sql
from crud.add_crud import Add_Sql


load_dotenv()

test_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("MY_USER"),
    password=os.getenv("MY_PASSWORD"),
    host="localhost",
    database="scheduler_test"
)

test_engine = create_engine(test_url)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    models.Base.metadata.create_all(bind=test_engine)
    yield
    models.Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session(monkeypatch, setup_test_database):
    connection = test_engine.connect()
    transaction = connection.begin()

    TestSession = sessionmaker(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )
    session = TestSession()

    monkeypatch.setattr(models, "session", session)
    monkeypatch.setattr(add_crud, "session", session)
    monkeypatch.setattr(delete_crud, "session", session)
    monkeypatch.setattr(get_crud, "session", session)
    monkeypatch.setattr(update_crud, "session", session)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def patch_crud_sessions(db_session):
    return db_session


@pytest.fixture
def company_factory(db_session):
    def create_company(name="Test Company"):
        company = models.Company(
            name=f"{name} {uuid.uuid4().hex[:8]}",
            is_active=True
        )
        db_session.add(company)
        db_session.flush()
        return company

    return create_company


@pytest.fixture
def user_factory(db_session):
    def create_user(
        first_name="Test",
        last_name="User",
        email=None,
        password_hash="hashed_password",
        is_admin=False,
        company_id=None
    ):
        if email is None:
            email = f"test_{uuid.uuid4().hex}@example.com"

        user = models.User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password_hash=password_hash,
            is_admin=is_admin,
            company_id=company_id
        )
        db_session.add(user)
        db_session.flush()
        return user

    return create_user


@pytest.fixture
def objective_factory(db_session, company_factory):
    def create_objective(
        name="Test Objective",
        description="Test description",
        company_id=None
    ):
        if company_id is None:
            company = company_factory()
            company_id = company.company_id

        objective = models.Objective(
            name=f"{name} {uuid.uuid4().hex[:8]}",
            description=description,
            company_id=company_id
        )
        db_session.add(objective)
        db_session.flush()
        return objective

    return create_objective


@pytest.fixture
def team_factory(db_session, company_factory):
    def create_team(name="Test Team", company_id=None):
        if company_id is None:
            company = company_factory()
            company_id = company.company_id

        team = models.Team(
            name=name,
            company_id=company_id,
            is_active=True
        )
        db_session.add(team)
        db_session.flush()
        return team

    return create_team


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
        if objective_id is None:
            objective = objective_factory()
            objective_id = objective.objective_id
        else:
            objective = Get_Sql.get_sql(
                models.Objective,
                objective_id=objective_id
            )[0]

        if team_id is None:
            team = team_factory(company_id=objective.company_id)
            team_id = team.team_id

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
