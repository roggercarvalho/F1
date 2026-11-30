from pathlib import Path

import pytest

from f1.config import F1Settings
from f1.schemas import SchemaValidationError, validate_records
from f1.storage import JsonStorage
from f1.transformations import normalize_record
from f1.validation import DataQualityError, find_duplicates, validate_unique


def test_settings_validation(tmp_path: Path) -> None:
    settings = F1Settings(output_dir=tmp_path)
    assert settings.timeout == 30
    with pytest.raises(ValueError):
        F1Settings(timeout=0)
    with pytest.raises(ValueError):
        F1Settings(base_url="ftp://example")


def test_schema_requires_fields() -> None:
    assert validate_records("sessions", [{"session_key": 1, "meeting_key": 2}])
    with pytest.raises(SchemaValidationError):
        validate_records("sessions", [{"session_key": 1}])


def test_normalization_preserves_special_values() -> None:
    record = {
        "date": "2024-01-01T10:00:00Z",
        "gap": "+1 LAP",
        "pit_duration": 20,
        "country_code": "BRA",
    }
    result = normalize_record(record)
    assert result["date"] == "2024-01-01T10:00:00+00:00"
    assert result["gap"] == "+1 LAP"
    assert "pit_duration" not in result
    assert "country_code" not in result


def test_duplicate_validation() -> None:
    records = [{"lap": 1}, {"lap": 1}, {"lap": 2}]
    assert len(find_duplicates(records, ("lap",))) == 1
    with pytest.raises(DataQualityError):
        validate_unique(records, ("lap",))


def test_json_storage(tmp_path: Path) -> None:
    storage = JsonStorage(F1Settings(output_dir=tmp_path))
    path = storage.write_raw(
        "laps", [{"lap_number": 1}], meeting_key=10, session_key=20
    )
    assert path.exists()
    assert '"lap_number": 1' in path.read_text(encoding="utf-8")
