"""Configuration comes from environment variables only. No secrets, no model ids in code."""
import os
from dataclasses import dataclass, field

# --8<-- [start:settings]
@dataclass(frozen=True)
class Settings:
    checkpoint_db: str = field(default_factory=lambda: os.getenv("CHECKPOINT_DB", ":memory:"))
    api_key: str | None = field(default_factory=lambda: os.getenv("API_KEY") or None)     # optional shared secret
    request_timeout_s: float = field(default_factory=lambda: float(os.getenv("REQUEST_TIMEOUT_S", "30")))
    llm_mode: str = field(default_factory=lambda: os.getenv("LLM_MODE", "offline"))
# --8<-- [end:settings]
