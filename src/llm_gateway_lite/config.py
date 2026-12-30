from pydantic import BaseModel,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    llm_key:SecretStr
    llm_model:str 
    DB_URL:str

    model_config=SettingsConfigDict(env_file=".env",env_file_encoding="utf-8")

