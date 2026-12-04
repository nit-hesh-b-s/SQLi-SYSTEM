from functools import lru_cache
import os
from sqlalchemy import create_engine


@lru_cache(maxsize=8)
def engine(kind: str = "app"):
    key = {
        "app": "DATABASE_URL",
        "analyst": "ANALYST_DATABASE_URL",
        "admin": "ADMIN_DATABASE_URL",
        "investigator": "INVESTIGATOR_DATABASE_URL",
    }[kind]
    url = os.environ.get(key)
    if not url:
        raise RuntimeError(f"{key} is not configured")
    return create_engine(
        url, pool_pre_ping=True, connect_args={"connect_timeout": 3}, pool_size=5, max_overflow=15
    )
