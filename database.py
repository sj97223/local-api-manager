from sqlmodel import SQLModel, Session, create_engine
from typing import Generator

# Import models to ensure they are registered with SQLModel.metadata
from models import Provider, LocalKey, User

sqlite_file_name = "local_ai_gateway.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# check_same_thread=False is needed for SQLite with FastAPI's threading model
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def init_db():
    """
    Initializes the database by creating all tables defined in SQLModel metadata.
    
    This function should be called on application startup.
    """
    SQLModel.metadata.create_all(engine)

def get_session() -> Generator[Session, None, None]:
    """
    Dependency generator that yields a database session.
    
    Yields:
        Session: A SQLModel session connected to the SQLite database.
        
    Usage:
        def my_route(session: Session = Depends(get_session)):
            ...
    """
    with Session(engine) as session:
        yield session
