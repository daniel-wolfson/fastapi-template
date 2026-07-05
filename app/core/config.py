"""Application settings and configuration"""
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    app_name: str = "Issue Tracker API"
    debug: bool = False
    data_dir: str = "data"
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file_enabled: bool = True
    log_dir: str = "logs"
    log_file_suffix: str = "%Y-%m-%d.log"
    interval: int = 1  # days
    secret_key: str = "your-secret-key-change-in-production"
    
    # Database
    database_url: str = "postgresql+asyncpg://postgres:123456@localhost:5432/issue_tracker"
    use_database: bool = True  # Set to False to use file storage
    db_pool_size: int = 10
    db_max_overflow: int = 20
    
    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60
    
    # CORS
    cors_origins: list[str] = ["*"]
    
    @field_validator('cors_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            if v.startswith('['):
                import json
                return json.loads(v)
            return [origin.strip() for origin in v.split(',')]
        return v
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


settings = Settings()
