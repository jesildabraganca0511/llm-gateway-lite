from fastapi import FastAPI,APIRouter,Depends
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from ..validation import RequestModel,ResponseModel
from httpx import AsyncClient
from ..config import Settings

settings=Settings()




chat_router=APIRouter(
    prefix="/chat",
    tags=["chats"],
    
)


@chat_router.post("")
async def chat_with_groq(request:RequestModel):
    async with AsyncClient(timeout=0.4) as client:
        response= await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization":(f"Bearer {settings.LLM_KEY.get_secret_value()}")
            },
            json={
                "model":settings.llm_model,
                 "messages": [
                    {"role": "user", "content": request.prompt}
                ],
            },
        )


    response.raise_for_status()
    results=response.json()
    return {"reply": results["choices"][0]["message"]["content"]}


