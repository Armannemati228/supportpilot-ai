from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "SupportPilot AI"
    environment: str = "development"
    allowed_origins: str = "http://localhost:3000"
    knowledge_file: str = "data/knowledge.md"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]

settings = Settings()
