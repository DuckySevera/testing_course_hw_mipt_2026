from dataclasses import dataclass
import os


def _parse_bool(value: str | None, *, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BASE_URL", "http://www.uitestingplayground.com").rstrip("/")
    browser_name: str = os.getenv("BROWSER_NAME", "chromium").strip().lower()
    headless: bool = _parse_bool(os.getenv("HEADLESS"), default=True)
    timeout_ms: int = int(os.getenv("TIMEOUT_MS", "15000"))
    viewport_width: int = int(os.getenv("VIEWPORT_WIDTH", "1440"))
    viewport_height: int = int(os.getenv("VIEWPORT_HEIGHT", "900"))
    browser_executable: str | None = os.getenv("BROWSER_EXECUTABLE") or None


settings = Settings()
