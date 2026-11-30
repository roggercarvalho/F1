from datetime import datetime
from typing import Any

OBSOLETE_FIELDS = {"pit_duration", "country_code"}


def normalize_datetime(value: object) -> object:
    if not isinstance(value, str):
        return value
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    if parsed.tzinfo is None:
        return value
    return parsed.isoformat()


def normalize_record(
    record: dict[str, Any],
    *,
    drop_obsolete_fields: bool = True,
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in record.items():
        if drop_obsolete_fields and key in OBSOLETE_FIELDS:
            continue
        if key == "date" or key.startswith("date_"):
            result[key] = normalize_datetime(value)
        else:
            result[key] = value
    return result


def normalize_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [normalize_record(record) for record in records]
