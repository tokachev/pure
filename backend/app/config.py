from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "dev"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://app:app@db:5432/dating_copilot"

    browser_profile_root: str = "/app/browser-profiles"
    artifact_root: str = "/app/artifacts"

    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    llm_provider: str = "ollama"
    ollama_base_url: str = "http://ollama:11434"
    openai_api_key: str = ""
    openai_base_url: str = ""

    model_summary: str = "qwen2.5:7b"
    model_draft: str = "qwen2.5:7b"
    model_classify: str = "qwen2.5:7b"

    scan_interval_pure_seconds: int = 120
    scan_interval_tinder_seconds: int = 300
    followup_interval_seconds: int = 1800
    cleanup_interval_seconds: int = 86400

    draft_max_length: int = 180
    draft_variants: int = 3

    priority_weight_recency: float = 0.35
    priority_weight_response: float = 0.25
    priority_weight_engagement: float = 0.15
    priority_weight_compatibility: float = 0.15
    priority_weight_meeting: float = 0.10

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
