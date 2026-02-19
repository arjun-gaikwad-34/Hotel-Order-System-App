from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Hotel Order System"
    environment: str = "development"
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()