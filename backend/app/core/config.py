from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Security Evaluation Platform"
    app_env: str = "dev"
    database_url: str = "sqlite:///./aisec.db"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://107.175.207.174:5173"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AISEC_")


settings = Settings()
