import json
from pathlib import Path
from typing import Any

from f1.config import F1Settings


class JsonStorage:
    def __init__(self, settings: F1Settings) -> None:
        self.output_dir = settings.output_dir

    def write_json(
        self,
        data: list[dict[str, Any]],
        relative_path: str,
    ) -> Path:
        path = self.output_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(path)
        return path

    def write_raw(
        self,
        endpoint: str,
        records: list[dict[str, Any]],
        *,
        meeting_key: int | str | None = None,
        session_key: int | str | None = None,
    ) -> Path:
        parts = ["raw", str(meeting_key or "all")]
        if session_key is not None:
            parts.append(str(session_key))
        parts.append(f"{endpoint}.json")
        return self.write_json(records, "/".join(parts))

    def write_curated(
        self,
        endpoint: str,
        records: list[dict[str, Any]],
        *,
        meeting_key: int | str | None = None,
        session_key: int | str | None = None,
    ) -> Path:
        parts = ["curated", str(meeting_key or "all")]
        if session_key is not None:
            parts.append(str(session_key))
        parts.append(f"{endpoint}.json")
        return self.write_json(records, "/".join(parts))
