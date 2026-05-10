from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    sqlite_db_path: str = "./orbit.db"
    gemma_api_url: str = "http://localhost:1234/api/v1/chat"
    gemma_model: str = "google/gemma-4-e4b"
    scrape_schedule_hour: int = 8
    github_token: str = ""
    youtube_api_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
