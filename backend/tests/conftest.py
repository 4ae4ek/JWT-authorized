from __future__ import annotations

import os
import pathlib
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.api.deps import get_db
from app.db.base import Base
from app.core.config import settings


TEST_DB_URL = "sqlite+pysqlite:///./test.db"


@pytest.fixture(autouse=True)
def _configure_settings() -> None:
    # Stable JWT secret for deterministic tests
    settings.jwt_secret_key = "testsecretkey"


@pytest.fixture()
def client():
    # Ensure test db file exists in repo root inside container
    engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Fresh schema per test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    # Cleanup overrides
    app.dependency_overrides.clear()


