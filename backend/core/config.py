from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "postgresql://podna:podna_dev_password@localhost:5432/podna"
    REDIS_URL: str = "redis://localhost:6379/0"

    # Google Cloud
    GOOGLE_CLOUD_PROJECT: str = ""
    GOOGLE_APPLICATION_CREDENTIALS: str = "./service-account.json"

    # AI Settings
    MIN_PORTFOLIO_IMAGES: int = 50
    EPSILON: float = 0.1

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000"]

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"

    # Pydantic-settings v2 configuration: read .env and ignore unknown keys
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
