from collections.abc import Iterable
from typing import Any


class DataQualityError(ValueError):
    pass


def find_duplicates(
    records: Iterable[dict[str, Any]],
    key_fields: tuple[str, ...],
) -> list[dict[str, Any]]:
    seen: set[tuple[Any, ...]] = set()
    duplicates: list[dict[str, Any]] = []
    for record in records:
        key = tuple(record.get(field) for field in key_fields)
        if key in seen:
            duplicates.append(record)
        else:
            seen.add(key)
    return duplicates


def validate_unique(
    records: list[dict[str, Any]],
    key_fields: tuple[str, ...],
) -> None:
    duplicates = find_duplicates(records, key_fields)
    if duplicates:
        fields = ", ".join(key_fields)
        raise DataQualityError(f"Duplicate records found for key fields: {fields}")
