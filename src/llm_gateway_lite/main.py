from fastapi import FastAPI
from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from .config import Settings
app=FastAPI()

@app.get("/health")
async def health():
    return {"status":200}



settings=Settings()




