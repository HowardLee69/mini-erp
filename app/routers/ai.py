"""[edge] /nl-query——LlmClient + RoEngine 都是依賴注入(跟 Db 同一招):預設真的連
OpenRouter + app 的 ro_engine,測試可用 app.dependency_overrides 兩個都換成假的/測試用的。
"""
from fastapi import APIRouter

from app.infra.db import RoEngine
from app.infra.llm import LlmClient
from app.schemas import NLQueryIn, NLQueryOut
from app.services import ai as ai_service

router = APIRouter(tags=["ai"])


@router.post("/nl-query", response_model=NLQueryOut)
def nl_query(body: NLQueryIn, llm_client: LlmClient, ro_engine: RoEngine):
    return ai_service.answer_question(llm_client, ro_engine, body.question)
