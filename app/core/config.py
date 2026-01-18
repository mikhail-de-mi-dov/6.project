from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Order Management System API"
    
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_NAME: str = "order_management"
    DATABASE_URL: str = ""

    CORS_ORIGINS: List[str] = ["*"]
    
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.DATABASE_URL:
            self.DATABASE_URL = (
                f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )


settings = Settings()
