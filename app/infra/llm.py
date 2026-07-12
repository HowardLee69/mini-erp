"""[infra] LLM 介面(BUILD-SPEC §7.4):generate_sql(question, schema_doc) -> str。
測試走 fake client(見 tests/),不打真網路;這裡只有 OpenRouter 這個真實實作。
"""
import os
from typing import Annotated, Protocol

import requests
from fastapi import Depends

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class LLMClient(Protocol):
    def generate_sql(self, question: str, schema_doc: str) -> str: ...


def _clean_sql(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("sql"):
            text = text[3:]
    return text.strip()


class OpenRouterLLMClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ["OPENROUTER_API_KEY"]
        self.model = model or os.environ.get("LLM_MODEL", "openai/gpt-4o-mini")

    def generate_sql(self, question: str, schema_doc: str) -> str:
        messages = [
            {
                "role": "system",
                "content": (
                    "你是資深 SQL 分析師。只回傳一句合法的 PostgreSQL SELECT 或 WITH 查詢,"
                    "不要任何說明文字、不要 markdown code fence、不要分號結尾多語句。\n"
                    f"資料庫 schema:\n{schema_doc}"
                ),
            },
            {"role": "user", "content": question},
        ]
        resp = requests.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={"model": self.model, "messages": messages, "temperature": 0},
            timeout=30,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return _clean_sql(content)


def get_llm_client() -> LLMClient:
    return OpenRouterLLMClient()


# 跟 infra/db.py 的 Db 同一招:router 只認這個型別,測試用
# app.dependency_overrides[get_llm_client] = lambda: FakeClient(...) 換掉真實客戶端。
LlmClient = Annotated[LLMClient, Depends(get_llm_client)]
