"""[edge] /nl-query——跟 infra/db.py 的 Db 同一招:LlmClient 是「借一個 LLM client 來用」
的依賴注入,預設真的連 OpenRouter,測試可用 app.dependency_overrides 換成假的。
不需要 db 依賴:answer_question 內部走 ro_engine,跟這個 router 的請求生命週期無關。
"""
from fastapi import APIRouter

from app.infra.llm import LlmClient
from app.schemas import NLQueryIn, NLQueryOut
from app.services import ai as ai_service

router = APIRouter(tags=["ai"])


@router.post("/nl-query", response_model=NLQueryOut)
def nl_query(body: NLQueryIn, llm_client: LlmClient):
    return ai_service.answer_question(llm_client, body.question)
