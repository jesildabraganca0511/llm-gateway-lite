from fastapi import FastAPI,APIRouter,Depends
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from ..validation import RequestModel,ResponseModel
import httpx
from httpx import AsyncClient
from ..config import Settings
from ..exceptions.exceptions import LlmFailure, LlmTimeout
from ..validation import ResponseModel,RequestModel
import  time

settings=Settings()




chat_router=APIRouter(
    prefix="/chat",
    tags=["chats"],
    
)



@chat_router.post("",response_model=ResponseModel)
async def chat_with_groq(request: RequestModel):
    try:
        # everything that can fail goes inside "try"
        async with AsyncClient(timeout=20) as client:   
            before=time.perf_counter()   # 20 seconds, not 0.4
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    # use the exact field name from your Settings class
                    "Authorization": f"Bearer {settings.llm_key.get_secret_value()}"
                },
                json={
                    "model": settings.llm_model,
                    "messages": [{"role": "user", "content": request.prompt}],
                },
            )
            after=time.perf_counter()
            # turns a Groq error reply (like 401 or 429) into an httpx exception
            response.raise_for_status()

    # 1. Groq took too long. This must come FIRST.
    except httpx.TimeoutException:
        raise LlmTimeout("Groq took too long to reply")

    # 2. Groq replied, but with an error code (bad key, rate limit, server error)
    #except httpx.HTTPStatusError:
        #raise LlmFailure("Groq returned an error")

    # 3. Couldn't reach Groq at all (no internet, connection refused)
    except httpx.RequestError:
        raise LlmFailure("Could not reach Groq")
    
    except httpx.HTTPStatusError as exc:
        print("Groq status:", exc.response.status_code)
        print("Groq response:", exc.response.text)
        raise LlmFailure("Groq returned an error") from exc

    # if we get here, the call worked
    results = response.json()
    return {"answer": results["choices"][0]["message"]["content"],
            "llm_model":settings.llm_model,
            "latency":round((after-before)*1000)}