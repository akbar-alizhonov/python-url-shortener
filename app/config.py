from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_path: str = Field("./data/app.db")
    code_length: int = Field(7)


def get_settings() -> Settings:
    return Settings()
