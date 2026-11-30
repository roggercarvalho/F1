from collections.abc import Mapping

from f1.clients import OpenF1Client
from f1.schemas import validate_records
from f1.transformations import normalize_records

SUPPORTED_ENDPOINTS = (
    "meetings",
    "sessions",
    "drivers",
    "laps",
    "session_result",
    "weather",
    "pit",
    "stints",
)


class OpenF1Ingestion:
    def __init__(self, client: OpenF1Client) -> None:
        self.client = client

    def fetch(
        self,
        endpoint: str,
        params: Mapping[str, object] | None = None,
        *,
        normalize: bool = True,
    ) -> list[dict[str, object]]:
        if endpoint not in SUPPORTED_ENDPOINTS:
            raise ValueError(f"Unsupported endpoint: {endpoint}")
        raw = self.client.get(endpoint, params)
        validated = validate_records(endpoint, raw)
        if normalize:
            return normalize_records(validated)
        return validated
