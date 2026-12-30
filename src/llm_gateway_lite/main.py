from fastapi import FastAPI
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from .config import Settings
from .routers import chat

app=FastAPI()

@app.get("/health")
async def health():
    return {"status":"okay"}



settings=Settings()

app.include_router(chat.chat_router,prefix='/v1')





