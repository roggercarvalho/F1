from pathlib import Path

import pytest

from f1.config import F1Settings
from f1.pipelines import HistoricalPipeline


class MockClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, object]]] = []

    def get(self, endpoint: str, params: dict[str, object]) -> list[dict[str, object]]:
        self.calls.append((endpoint, params))
        if endpoint == "sessions":
            return [{"session_key": 9161, "meeting_key": 1219, "year": 2024}]
        if endpoint == "meetings":
            return [{"meeting_key": 1219, "year": 2024}]
        if endpoint == "drivers":
            return [{"driver_number": 1, "session_key": 9161}]
        if endpoint == "laps":
            return [{"lap_number": 1, "driver_number": 1, "session_key": 9161}]
        if endpoint == "session_result":
            return [{"position": 1, "driver_number": 1, "session_key": 9161}]
        if endpoint == "weather":
            return [{"date": "2024-01-01T10:00:00Z", "session_key": 9161}]
        if endpoint == "pit":
            return [
                {
                    "date": "2024-01-01T10:00:00Z",
                    "driver_number": 1,
                    "session_key": 9161,
                }
            ]
        if endpoint == "stints":
            return [
                {
                    "driver_number": 1,
                    "lap_start": 1,
                    "lap_end": 2,
                    "session_key": 9161,
                }
            ]
        return []


def test_historical_pipeline(tmp_path: Path) -> None:
    client = MockClient()
    pipeline = HistoricalPipeline(F1Settings(output_dir=tmp_path), client=client)
    result = pipeline.run(session_key=9161)

    assert result["session_keys"] == [9161]
    assert result["counts"]["sessions"] == 1
    assert (tmp_path / "raw" / "9161" / "9161" / "laps.json").exists() is False
    assert (tmp_path / "raw" / "1219" / "9161" / "laps.json").exists()
    assert (tmp_path / "curated" / "1219" / "9161" / "laps.json").exists()


def test_pipeline_requires_selector(tmp_path: Path) -> None:
    pipeline = HistoricalPipeline(F1Settings(output_dir=tmp_path), client=MockClient())
    with pytest.raises(ValueError, match="Provide year"):
        pipeline.run()


def test_pipeline_rejects_pre_2023(tmp_path: Path) -> None:
    pipeline = HistoricalPipeline(F1Settings(output_dir=tmp_path), client=MockClient())
    with pytest.raises(ValueError, match="2023"):
        pipeline.run(year=2022)


def test_cli_parser(tmp_path: Path) -> None:
    from f1.cli import build_parser

    args = build_parser().parse_args(
        ["collect", "--session-key", "9161", "--output", str(tmp_path)]
    )
    assert args.session_key == 9161
