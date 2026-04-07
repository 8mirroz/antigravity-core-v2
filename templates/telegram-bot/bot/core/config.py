from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: list[int] = []
    DEBUG: bool = False

    class Config:
        env_file = ".env"


settings = Settings()
