from collections.abc import Callable
from typing import Any

from f1.clients import OpenF1Client
from f1.config import F1Settings
from f1.ingestion import OpenF1Ingestion
from f1.schemas import validate_records
from f1.storage import JsonStorage
from f1.transformations import normalize_records


class HistoricalPipeline:
    ENDPOINTS = (
        "sessions",
        "meetings",
        "drivers",
        "laps",
        "session_result",
        "weather",
        "pit",
        "stints",
    )

    def __init__(
        self,
        settings: F1Settings | None = None,
        client: OpenF1Client | None = None,
    ) -> None:
        self.settings = settings or F1Settings()
        self.client = client or OpenF1Client(self.settings)
        self.ingestion = OpenF1Ingestion(self.client)
        self.storage = JsonStorage(self.settings)

    def run(
        self,
        *,
        year: int | None = None,
        meeting_key: int | None = None,
        session_key: int | None = None,
        driver_number: int | None = None,
        logger: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        log = logger or (lambda message: None)
        if year is not None and year < 2023:
            raise ValueError("Historical OpenF1 data starts in 2023")
        if not any((year, meeting_key, session_key)):
            raise ValueError("Provide year, meeting_key or session_key")

        session_params: dict[str, object] = {}
        if session_key is not None:
            session_params["session_key"] = session_key
        elif meeting_key is not None:
            session_params["meeting_key"] = meeting_key
        elif year is not None:
            session_params["year"] = year

        log("Collecting sessions")
        raw_sessions = self.client.get("sessions", session_params)
        validate_records("sessions", raw_sessions)
        if not raw_sessions:
            raise ValueError(
                "No sessions found for "
                f"year={year}, meeting_key={meeting_key}, session_key={session_key}"
            )
        sessions = normalize_records(raw_sessions)

        counts: dict[str, int] = {"sessions": len(sessions)}
        stored: dict[str, list[str]] = {"raw": [], "curated": []}
        sessions_raw_path = self.storage.write_raw(
            "sessions",
            raw_sessions,
            meeting_key=meeting_key,
            session_key=session_key,
        )
        sessions_curated_path = self.storage.write_curated(
            "sessions",
            normalize_records(sessions),
            meeting_key=meeting_key,
            session_key=session_key,
        )
        stored["raw"].append(str(sessions_raw_path))
        stored["curated"].append(str(sessions_curated_path))

        for session in sessions:
            current_meeting = session["meeting_key"]
            current_session = session["session_key"]
            filter_params: dict[str, object] = {
                "meeting_key": current_meeting,
                "session_key": current_session,
            }
            if driver_number is not None:
                filter_params["driver_number"] = driver_number

            log(f"Collecting session {current_session} (meeting {current_meeting})")
            for endpoint in self.ENDPOINTS:
                if endpoint == "sessions":
                    continue
                endpoint_params = (
                    {"meeting_key": current_meeting}
                    if endpoint == "meetings"
                    else filter_params
                )
                raw = self.client.get(endpoint, endpoint_params)
                validate_records(endpoint, raw)

                raw_path = self.storage.write_raw(
                    endpoint,
                    raw,
                    meeting_key=current_meeting,
                    session_key=current_session,
                )
                curated = normalize_records(raw)
                curated_path = self.storage.write_curated(
                    endpoint,
                    curated,
                    meeting_key=current_meeting,
                    session_key=current_session,
                )
                counts[endpoint] = counts.get(endpoint, 0) + len(curated)
                stored["raw"].append(str(raw_path))
                stored["curated"].append(str(curated_path))

        return {
            "counts": counts,
            "stored": stored,
            "meeting_keys": sorted(
                {int(str(record["meeting_key"])) for record in sessions}
            ),
            "session_keys": sorted(
                {int(str(record["session_key"])) for record in sessions}
            ),
        }
