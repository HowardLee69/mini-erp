"""BUILD-SPEC §9 測試 10:mini_erp_ro 角色——合法 SELECT 能查、寫入被權限擋下。"""
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError


def test_ro_role_can_select_but_cannot_insert(test_ro_engine):
    with test_ro_engine.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1

    with pytest.raises(DBAPIError):
        with test_ro_engine.begin() as conn:
            conn.execute(text("INSERT INTO customers (type, name) VALUES ('individual', 'x')"))
