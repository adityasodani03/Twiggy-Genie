
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from apps.commerce_api.config import settings


# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_recycle=3600
)


# Create database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Dependency for FastAPI database sessions
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Verify database connection
def check_db_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT DATABASE()")
            )

            database_name = result.scalar_one()

            print(
                f"Successfully connected to MySQL: {database_name}"
            )

            return True

    except Exception as error:
        print(f"Database connection failed: {error}")
        return False
