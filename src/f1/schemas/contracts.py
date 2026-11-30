from collections.abc import Iterable, Mapping

REQUIRED_FIELDS = {
    "meetings": ("meeting_key",),
    "sessions": ("session_key", "meeting_key"),
    "drivers": ("driver_number", "session_key"),
    "laps": ("lap_number", "driver_number", "session_key"),
    "session_result": ("position", "driver_number", "session_key"),
    "weather": ("date", "session_key"),
    "pit": ("date", "driver_number", "session_key"),
    "stints": ("driver_number", "lap_start", "lap_end", "session_key"),
}


class SchemaValidationError(ValueError):
    def __init__(self, endpoint: str, missing: Iterable[str], index: int) -> None:
        fields = ", ".join(sorted(set(missing)))
        super().__init__(
            f"Invalid /{endpoint} record at index {index}: missing fields: {fields}"
        )
        self.endpoint = endpoint
        self.missing = tuple(sorted(set(missing)))
        self.index = index


def validate_records(
    endpoint: str,
    records: list[dict[str, object]],
) -> list[dict[str, object]]:
    required = REQUIRED_FIELDS.get(endpoint, ())
    for index, record in enumerate(records):
        missing = [
            field for field in required if field not in record or record[field] is None
        ]
        if missing:
            raise SchemaValidationError(endpoint, missing, index)
    return records


def validate_mapping(record: Mapping[str, object]) -> dict[str, object]:
    return dict(record)
