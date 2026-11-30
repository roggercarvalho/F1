import io
from urllib.error import HTTPError, URLError

import pytest

from f1.clients import OpenF1Client, OpenF1HTTPError, OpenF1TransportError


class Response:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    def __enter__(self) -> "Response":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.payload


def test_get_and_encode_params() -> None:
    def opener(request: object, timeout: float) -> Response:
        assert timeout == 30
        assert "lap_duration%3E%3D120" in request.full_url
        return Response(b'[{"lap_number": 1}]')

    client = OpenF1Client(opener=opener)
    result = client.get("laps", {"lap_duration>=120": 120})
    assert result == [{"lap_number": 1}]


def test_http_error_not_retried_for_404() -> None:
    def opener(request: object, timeout: float) -> None:
        raise HTTPError(request.full_url, 404, "missing", {}, io.BytesIO(b"missing"))

    client = OpenF1Client(opener=opener)
    with pytest.raises(OpenF1HTTPError) as exc:
        client.get("sessions")
    assert exc.value.status == 404


def test_transport_retries_then_fails() -> None:
    attempts = 0

    def opener(request: object, timeout: float) -> None:
        nonlocal attempts
        attempts += 1
        raise URLError("offline")

    client = OpenF1Client(opener=opener, sleep=lambda seconds: None)
    with pytest.raises(OpenF1TransportError):
        client.get("sessions")
    assert attempts == 3
