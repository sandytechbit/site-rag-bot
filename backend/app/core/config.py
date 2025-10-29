import os
from typing import List, Union, Optional
from pydantic import AnyHttpUrl, PostgresDsn, validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API settings
    API_V1_STR: str = "/api/v1"
    
    # CORS settings
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database settings
    DATABASE_URL: PostgresDsn
    
    # Vector store settings
    VECTOR_STORE_TYPE: str = "pgvector"  # or "faiss"
    EMBEDDING_DIMENSION: int = 1536  # OpenAI embedding dimension
    
    # OpenAI settings
    OPENAI_API_KEY: str
    
    # AWS Bedrock settings (optional)
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: Optional[str] = None
    
    # Crawler settings
    MAX_CRAWL_DEPTH: int = 3
    MAX_PAGES_PER_SITE: int = 100
    USER_AGENT: str = "Site RAG Bot Crawler"
    
    # Chunking settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Retrieval settings
    TOP_K_RESULTS: int = 5
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()