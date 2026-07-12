"""[test] fixture 順序寫死指向 mini_erp_test,不吃 .env 的 dev URL(BUILD-SPEC §9)。
前置(人跑一次,README 記):createdb mini_erp_test;setup_roles.sql 已對 cluster 跑過。

F4:RW 連線不寫死 OS 使用者名(`getpass.getuser()`——RW 走本機 socket peer-auth,對應的
角色名就是當前 OS 使用者),兩個測試連線字串都可被環境變數整條覆寫(換機器/CI 不用改檔)。
"""
import getpass
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.infra.db import get_db, get_ro_engine
from app.main import app
from app.models import Base

TEST_RW_URL = os.environ.get(
    "TEST_DATABASE_URL", f"postgresql+psycopg://{getpass.getuser()}@/mini_erp_test"
)
TEST_RO_URL = os.environ.get(
    "TEST_DATABASE_URL_RO", "postgresql+psycopg://mini_erp_ro:ro_local_dev@localhost/mini_erp_test"
)

GRANT_RO_SQL_PATH = Path(__file__).resolve().parent.parent / "scripts" / "grant_ro.sql"


def _statements_from_sql_file(path: Path) -> list[str]:
    # 先濾掉整行註解(--開頭),註解本身可能含中文全形/半形分號,不能直接對全檔按 ; 切
    lines = [line for line in path.read_text().splitlines() if not line.strip().startswith("--")]
    body = "\n".join(lines)
    return [stmt.strip() for stmt in body.split(";") if stmt.strip()]


@pytest.fixture(scope="session")
def test_rw_engine():
    engine = create_engine(TEST_RW_URL)
    Base.metadata.create_all(engine)

    # 逐句執行(不整檔一次 execute)——psycopg 多 statement 行為不保證,BUILD-SPEC §9 v1 獵洞 H1
    with engine.begin() as conn:
        for statement in _statements_from_sql_file(GRANT_RO_SQL_PATH):
            conn.execute(text(statement))

    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture(scope="session")
def test_ro_engine():
    engine = create_engine(TEST_RO_URL)
    yield engine
    engine.dispose()


@pytest.fixture
def db(test_rw_engine):
    """每個測試一個乾淨 session;測試結束後 truncate 全表——commit-based app code
    (services 內部自己 db.commit())不適用經典的 rollback 隔離招,truncate 更直接可靠。
    """
    session_factory = sessionmaker(bind=test_rw_engine)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        table_names = ", ".join(t.name for t in Base.metadata.sorted_tables)
        with test_rw_engine.begin() as conn:
            conn.execute(text(f"TRUNCATE {table_names} RESTART IDENTITY CASCADE"))


@pytest.fixture
def client(test_rw_engine, test_ro_engine, db):
    """FastAPI TestClient,把 app 的 get_db / get_ro_engine 依賴換成指向 mini_erp_test。"""

    def _override_get_db():
        yield db

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_ro_engine] = lambda: test_ro_engine
    yield TestClient(app)
    app.dependency_overrides.clear()
