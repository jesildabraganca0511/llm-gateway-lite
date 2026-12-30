from fastapi import FastAPI,Request
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from .config import Settings
from .routers import chat
from fastapi.responses import JSONResponse

from .exceptions.exceptions import LlmFailure, LlmTimeout
app=FastAPI()

@app.get("/health")
async def health():
    return {"status":"okay"}



settings=Settings()

@app.exception_handler(LlmFailure)
async def failure_exception_handler(request:Request,exc:LlmFailure):
    return JSONResponse(
        status_code=502,
        content={"msg":"llm_ call failed"}
    )


@app.exception_handler(LlmTimeout)
async def timeout_exception_handler(request:Request,exc:LlmTimeout):
    return JSONResponse(
        status_code=503,
        content={"msg":"llm call timed out"}
    )

app.include_router(chat.chat_router,prefix='/v1')





