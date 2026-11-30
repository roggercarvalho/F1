import json
import time
from collections.abc import Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from f1.config import F1Settings


class OpenF1Error(Exception):
    pass


class OpenF1HTTPError(OpenF1Error):
    def __init__(self, status: int, endpoint: str, detail: str = "") -> None:
        super().__init__(f"OpenF1 returned HTTP {status} for /{endpoint}: {detail}")
        self.status = status
        self.endpoint = endpoint


class OpenF1TransportError(OpenF1Error):
    pass


class OpenF1JSONError(OpenF1Error):
    pass


def encode_params(params: Mapping[str, object] | None = None) -> str:
    if not params:
        return ""
    clean = {str(key): str(value) for key, value in params.items() if value is not None}
    return urlencode(clean)


class OpenF1Client:
    RETRYABLE_STATUSES = {429, 500, 502, 503, 504}

    def __init__(
        self,
        settings: F1Settings | None = None,
        opener=None,
        sleep=time.sleep,
    ) -> None:
        self.settings = settings or F1Settings()
        self.opener = opener or urlopen
        self.sleep = sleep

    def get(
        self,
        endpoint: str,
        params: Mapping[str, object] | None = None,
    ) -> list[dict[str, object]]:
        endpoint = endpoint.strip("/")
        if not endpoint or "/" in endpoint:
            raise ValueError("endpoint must be a single OpenF1 resource name")

        query = encode_params(params)
        url = f"{self.settings.base_url.rstrip('/')}/{endpoint}"
        if query:
            url = f"{url}?{query}"

        for attempt in range(self.settings.max_retries + 1):
            request = Request(url, headers={"Accept": "application/json"})
            try:
                with self.opener(request, timeout=self.settings.timeout) as response:
                    raw = response.read()
            except HTTPError as exc:
                detail = exc.read().decode("utf-8", errors="replace")
                if (
                    exc.code in self.RETRYABLE_STATUSES
                    and attempt < self.settings.max_retries
                ):
                    self.sleep(2**attempt)
                    continue
                raise OpenF1HTTPError(exc.code, endpoint, detail) from exc
            except URLError as exc:
                if attempt < self.settings.max_retries:
                    self.sleep(2**attempt)
                    continue
                raise OpenF1TransportError(
                    f"Could not reach OpenF1 at /{endpoint}: {exc.reason}"
                ) from exc

            try:
                payload = json.loads(raw)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise OpenF1JSONError(
                    f"OpenF1 returned invalid JSON for /{endpoint}"
                ) from exc
            if not isinstance(payload, list):
                raise OpenF1JSONError(
                    f"OpenF1 returned a non-list JSON payload for /{endpoint}"
                )
            if not all(isinstance(record, dict) for record in payload):
                raise OpenF1JSONError(
                    f"OpenF1 returned invalid records for /{endpoint}"
                )
            return payload

        raise OpenF1TransportError("OpenF1 request failed unexpectedly")
