from fastapi import FastAPI,APIRouter,Depends
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


chat_router=APIRouter(
    prefix="/chat",
    tags=["chats"],
    
)

@chat_router.post("")
async def chat_with_groq():
    return {"msg":"HI"}