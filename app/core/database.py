from collections.abc import Generator
from urllib.parse import quote, quote_plus

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


def build_mysql_url() -> str:
    s = get_settings()
    user = quote_plus(s.db_user)
    password = quote_plus(s.db_password)
    db_path = quote(s.db_name, safe="")
    return (
        f"mysql+pymysql://{user}:{password}@{s.db_host}:{s.db_port}/{db_path}"
    )


_settings = get_settings()
_connect_args: dict = {}
if _settings.db_ssl_ca:
    _connect_args["ssl"] = {"ca": _settings.db_ssl_ca}

engine = create_engine(
    build_mysql_url(),
    echo=_settings.debug,
    connect_args=_connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
