"""[infra] 兩個資料庫連線(BUILD-SPEC §2/§5):
- rw_engine:一般 app 操作(routers/services/repositories 走這條)
- ro_engine:R-6 AI 查詢的唯一入口,綁定 mini_erp_ro 這個唯讀角色
"""
import os
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

load_dotenv()

rw_engine = create_engine(os.environ["DATABASE_URL"])
ro_engine = create_engine(os.environ["DATABASE_URL_RO"])

SessionLocal = sessionmaker(bind=rw_engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_ro_engine() -> Engine:
    return ro_engine


Db = Annotated[Session, Depends(get_db)]
# 跟 LlmClient 同一招:services/ai.py 不寫死 ro_engine,測試用
# app.dependency_overrides[get_ro_engine] = lambda: test_ro_engine 換成指向 mini_erp_test 的連線。
RoEngine = Annotated[Engine, Depends(get_ro_engine)]
