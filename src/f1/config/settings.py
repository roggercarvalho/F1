from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class F1Settings:
    base_url: str = "https://api.openf1.org/v1"
    timeout: float = 30.0
    max_retries: int = 2
    output_dir: Path = Path("data")

    def __post_init__(self) -> None:
        if not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        if self.timeout <= 0:
            raise ValueError("timeout must be greater than zero")
        if self.max_retries < 0:
            raise ValueError("max_retries cannot be negative")
