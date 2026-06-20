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
    log_tail_lines: int = 50
    rollout_timeout: int = 300
    namespace: str
    backend_image: str
    backend_image_remote: str
    frontend_image: str
    frontend_image_remote: str


settings = Settings()  # type: ignore
