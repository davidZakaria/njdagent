"""
Configuration management for the AI Sales Agent
"""
import os
from typing import Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # LLM Configuration
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    primary_llm: Literal["openai", "anthropic"] = Field(default="openai", alias="PRIMARY_LLM")
    
    # Database Configuration
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(default="sales_agent", alias="POSTGRES_DB")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="", alias="POSTGRES_PASSWORD")
    
    # Redis Configuration
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_password: str = Field(default="", alias="REDIS_PASSWORD")
    
    # ChromaDB Configuration
    chroma_persist_directory: str = Field(default="./data/chroma", alias="CHROMA_PERSIST_DIRECTORY")
    
    # Email Configuration
    sendgrid_api_key: str = Field(default="", alias="SENDGRID_API_KEY")
    smtp_host: str = Field(default="smtp.gmail.com", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str = Field(default="", alias="SMTP_USER")
    smtp_password: str = Field(default="", alias="SMTP_PASSWORD")
    email_from: str = Field(default="sales@yourcompany.com", alias="EMAIL_FROM")
    
    # CRM Configuration
    hubspot_api_key: str = Field(default="", alias="HUBSPOT_API_KEY")
    salesforce_instance_url: str = Field(default="", alias="SALESFORCE_INSTANCE_URL")
    salesforce_access_token: str = Field(default="", alias="SALESFORCE_ACCESS_TOKEN")
    
    # Lead Enrichment APIs
    clearbit_api_key: str = Field(default="", alias="CLEARBIT_API_KEY")
    hunter_api_key: str = Field(default="", alias="HUNTER_API_KEY")
    proxycurl_api_key: str = Field(default="", alias="PROXYCURL_API_KEY")
    
    # Calendar
    google_calendar_credentials_file: str = Field(
        default="./config/google_credentials.json", 
        alias="GOOGLE_CALENDAR_CREDENTIALS_FILE"
    )
    
    # Agent Settings
    agent_mode: Literal["autonomous", "human_in_loop"] = Field(
        default="autonomous", 
        alias="AGENT_MODE"
    )
    agent_name: str = Field(default="Alex", alias="AGENT_NAME")
    company_name: str = Field(default="Your Company", alias="COMPANY_NAME")
    company_description: str = Field(
        default="We help businesses grow through innovative solutions", 
        alias="COMPANY_DESCRIPTION"
    )
    max_retries: int = Field(default=3, alias="MAX_RETRIES")
    rate_limit_requests_per_minute: int = Field(default=30, alias="RATE_LIMIT_REQUESTS_PER_MINUTE")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @property
    def database_url(self) -> str:
        """Get PostgreSQL connection URL"""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def redis_url(self) -> str:
        """Get Redis connection URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/0"
        return f"redis://{self.redis_host}:{self.redis_port}/0"


# Global settings instance
settings = Settings()

