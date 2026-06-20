from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MCP_",
        env_file=".env",
        extra="ignore",
    )

    project_path: str
    host: str = "127.0.0.1"
    port: int = 8000


settings = Settings()  # type: ignore
