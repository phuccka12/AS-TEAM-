from sqlmodel import SQLModel, create_engine, Session
import os

DATABASE_FILE = "database.db"
DATABASE_URL = f"sqlite:///{DATABASE_FILE}"

# Connect args needed for SQLite concurrent access
connect_args = {"check_same_thread": False}
engine = create_engine(DATABASE_URL, connect_args=connect_args)

def create_db_and_tables():
    # Force import models so SQLModel registers table schemas before creating tables
    import backend.models
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
