import pytest
from sqlalchemy.orm import Session

from larpedin.db import engine


@pytest.fixture
def session():
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()
