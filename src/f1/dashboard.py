import math
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

import pandas as pd
import streamlit as st

from f1.clients import OpenF1Client, OpenF1Error

RESULT_COLUMNS = ["Pos", "Piloto", "Acrônimo", "Equipe", "Volta", "Tempo"]


def available_years(
    records: Sequence[Mapping[str, Any]],
    current_year: int | None = None,
) -> list[int]:
    latest_year = current_year or datetime.now(UTC).year
    return sorted(
        {
            int(record["year"])
            for record in records
            if record.get("year") is not None
            and 2023 <= int(record["year"]) <= latest_year
        },
        reverse=True,
    )


def race_sessions_for_year(
    sessions: Sequence[Mapping[str, Any]],
    meetings: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    meetings_by_key = {str(item["meeting_key"]): item for item in meetings}
    races: list[dict[str, Any]] = []

    for session in sessions:
        if session.get("session_type") != "Race" or session.get("is_cancelled"):
            continue

        meeting = meetings_by_key.get(str(session["meeting_key"]), {})
        races.append(
            {
                "session_key": session["session_key"],
                "meeting_key": session["meeting_key"],
                "meeting_name": meeting.get("meeting_name")
                or session.get("circuit_short_name")
                or "Evento",
                "country_name": meeting.get("country_name")
                or session.get("country_name")
                or "País desconhecido",
                "circuit_short_name": session.get("circuit_short_name", ""),
                "date_start": session.get("date_start", ""),
            }
        )

    return sorted(
        races,
        key=lambda race: (str(race["date_start"]), str(race["meeting_key"])),
    )


def format_duration(value: object) -> str:
    if value is None:
        return "—"
    if isinstance(value, list):
        return " / ".join(format_duration(item) for item in value)
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int | float):
        seconds = float(value)
        if not math.isfinite(seconds):
            return str(value)
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{int(hours)}:{int(minutes):02d}:{seconds:06.3f}"
        return f"{int(minutes):02d}:{seconds:06.3f}"
    return str(value)


def build_result_rows(
    results: Sequence[Mapping[str, Any]],
    drivers: Sequence[Mapping[str, Any]],
) -> list[dict[str, object]]:
    drivers_by_number = {str(item["driver_number"]): item for item in drivers}
    sorted_results = sorted(
        results,
        key=lambda item: (
            item.get("position") is None,
            item.get("position") or math.inf,
            str(item.get("driver_number", "")),
        ),
    )
    rows: list[dict[str, object]] = []

    for result in sorted_results:
        driver_number = str(result.get("driver_number", ""))
        driver = drivers_by_number.get(driver_number, {})
        position = result.get("position")
        if position is None:
            if result.get("dsq"):
                position = "DSQ"
            elif result.get("dns"):
                position = "DNS"
            elif result.get("dnf"):
                position = "DNF"
            else:
                position = "—"

        rows.append(
            {
                "Pos": position,
                "Piloto": driver.get("full_name") or f"Piloto {driver_number}",
                "Acrônimo": driver.get("name_acronym") or "—",
                "Equipe": driver.get("team_name") or "—",
                "Volta": result.get("number_of_laps", "—"),
                "Tempo": format_duration(result.get("duration")),
            }
        )
    return rows


@st.cache_data(ttl=86_400)
def get_available_years() -> list[int]:
    return available_years(OpenF1Client().get("sessions"))


@st.cache_data(ttl=3_600)
def get_year_races(year: int) -> list[dict[str, Any]]:
    client = OpenF1Client()
    sessions = client.get("sessions", {"year": year})
    meetings = client.get("meetings", {"year": year})
    return race_sessions_for_year(sessions, meetings)


@st.cache_data(ttl=3_600)
def get_race_results(session_key: int) -> list[dict[str, object]]:
    client = OpenF1Client()
    results = client.get("session_result", {"session_key": session_key})
    drivers = client.get("drivers", {"session_key": session_key})
    return build_result_rows(results, drivers)


def render_dashboard() -> None:
    st.set_page_config(page_title="Resultados da Fórmula 1", layout="wide")
    st.title("Resultados da Fórmula 1")
    st.caption("Resultados históricos oficiais disponibilizados pela OpenF1.")

    try:
        years = get_available_years()
    except OpenF1Error as exc:
        st.error(f"Não foi possível consultar os anos disponíveis na API: {exc}")
        return

    if not years:
        st.info("A API não retornou temporadas disponíveis.")
        return

    year = st.selectbox("Temporada", years)
    try:
        races = get_year_races(year)
    except OpenF1Error as exc:
        st.error(f"Não foi possível carregar as etapas de {year}: {exc}")
        return

    if not races:
        st.info(f"A API não retornou corridas para a temporada {year}.")
        return

    countries = sorted({str(race["country_name"]) for race in races})
    country = st.selectbox("País sede", ["Todos"] + countries)
    filtered_races = [
        race for race in races if country == "Todos" or race["country_name"] == country
    ]
    selected_race = st.selectbox(
        "Grande Prêmio",
        filtered_races,
        format_func=lambda race: (
            f"{race['meeting_name']} · {race['country_name']} · "
            f"{str(race['date_start'])[:10]}"
        ),
    )

    st.subheader(f"{selected_race['meeting_name']} — {selected_race['country_name']}")
    circuit = selected_race["circuit_short_name"]
    if circuit:
        st.caption(f"Circuito: {circuit} · Temporada {year}")

    try:
        rows = get_race_results(int(selected_race["session_key"]))
    except OpenF1Error as exc:
        st.error(f"Não foi possível carregar o resultado desta corrida: {exc}")
        return

    if not rows:
        st.info("A API ainda não disponibilizou o resultado desta corrida.")
        return

    st.dataframe(
        pd.DataFrame(rows, columns=RESULT_COLUMNS),
        hide_index=True,
        use_container_width=True,
    )


if __name__ == "__main__":
    render_dashboard()
