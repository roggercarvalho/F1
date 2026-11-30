from f1.dashboard import (
    RESULT_COLUMNS,
    available_years,
    build_result_rows,
    format_duration,
    race_sessions_for_year,
)


def test_available_years_are_unique_and_descending() -> None:
    records = [
        {"year": 2022},
        {"year": 2023},
        {"year": 2025},
        {"year": 2023},
        {"year": 2027},
        {"year": None},
    ]

    assert available_years(records, current_year=2026) == [2025, 2023]


def test_race_sessions_are_joined_with_host_country() -> None:
    sessions = [
        {
            "session_key": 1,
            "meeting_key": 10,
            "session_type": "Practice",
            "date_start": "2024-03-01",
        },
        {
            "session_key": 2,
            "meeting_key": 10,
            "session_type": "Race",
            "date_start": "2024-03-02",
            "country_name": "Bahrain",
            "circuit_short_name": "Sakhir",
        },
        {
            "session_key": 3,
            "meeting_key": 11,
            "session_type": "Race",
            "is_cancelled": True,
            "date_start": "2024-03-09",
        },
    ]
    meetings = [
        {
            "meeting_key": 10,
            "meeting_name": "Bahrain Grand Prix",
            "country_name": "Bahrain",
        }
    ]

    races = race_sessions_for_year(sessions, meetings)

    assert len(races) == 1
    assert races[0]["meeting_name"] == "Bahrain Grand Prix"
    assert races[0]["country_name"] == "Bahrain"
    assert races[0]["session_key"] == 2


def test_build_result_rows_joins_drivers_and_orders_positions() -> None:
    results = [
        {
            "position": None,
            "driver_number": 44,
            "number_of_laps": 30,
            "duration": None,
            "dnf": True,
        },
        {
            "position": 1,
            "driver_number": 1,
            "number_of_laps": 69,
            "duration": 7614.43,
        },
    ]
    drivers = [
        {
            "driver_number": 1,
            "full_name": "Max VERSTAPPEN",
            "name_acronym": "VER",
            "team_name": "Red Bull Racing",
        }
    ]

    rows = build_result_rows(results, drivers)

    assert list(rows[0]) == RESULT_COLUMNS
    assert rows[0] == {
        "Pos": 1,
        "Piloto": "Max VERSTAPPEN",
        "Acrônimo": "VER",
        "Equipe": "Red Bull Racing",
        "Volta": 69,
        "Tempo": "2:06:54.430",
    }
    assert rows[1]["Pos"] == "DNF"
    assert rows[1]["Piloto"] == "Piloto 44"


def test_format_duration_preserves_text_and_lists() -> None:
    assert format_duration(81.322) == "01:21.322"
    assert format_duration("+1 LAP") == "+1 LAP"
    assert format_duration([81.322, 82.1]) == "01:21.322 / 01:22.100"
    assert format_duration(None) == "—"
