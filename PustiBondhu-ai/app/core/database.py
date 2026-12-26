import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

URL = os.getenv("DATABASE_URL") or "sqlite:///./pushtibondhu.db"
for prefix in ("postgresql://", "postgres://"):
    if URL.startswith(prefix):
        URL = "postgresql+psycopg://" + URL[len(prefix):]
engine = create_engine(URL, pool_pre_ping=True,
                       connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
Session = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


def get_db():
    with Session() as db:
        yield db
