from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    LLM_KEY:SecretStr
    llm_model:str ="llama-3.1-8b-instant"
    DB_URL:str

    model_config=SettingsConfigDict(env_file=".env",env_file_encoding="utf-8")

