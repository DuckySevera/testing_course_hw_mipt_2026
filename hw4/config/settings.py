from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("API_BASE_URL", "http://localhost:8080").rstrip("/")
    timeout_seconds: float = float(os.getenv("API_TIMEOUT_SECONDS", "10.0"))


settings = Settings()
