from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


def build_engine(database_url: str) -> Engine:
    url = make_url(database_url)
    options = {"pool_pre_ping": True}

    if url.get_backend_name() == "postgresql":
        options.update(
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_MAX_OVERFLOW,
            pool_recycle=300,
        )
        if url.get_driver_name() == "psycopg":
            # Transaction-mode poolers (Supabase port 6543) switch server
            # connections between transactions, which breaks psycopg 3's
            # automatic prepared statements.
            options["connect_args"] = {"prepare_threshold": None}

    return create_engine(url, **options)


class SessionManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

            engine = build_engine(settings.DATABASE_URL)

            cls._instance._session_factory = sessionmaker(
                bind=engine,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )

        return cls._instance

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        db = self._session_factory()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()


def get_db() -> Generator[Session, None, None]:
    manager = SessionManager()
    with manager.session() as db:
        yield db
