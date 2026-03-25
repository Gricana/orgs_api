from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    API_KEY: str
    DATABASE_URL: str
    DATABASE_URL_SYNC: str

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000


settings = Settings()

