import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from larpedin.models import User

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])
Session = sessionmaker(engine)


if __name__ == "__main__":
    with Session() as session:
        for user in session.scalars(select(User)):
            print(user.id, user.email)
