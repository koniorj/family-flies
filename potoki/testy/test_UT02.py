from datetime import datetime, timezone

import pytest

from potoki.pogoda import odczytaj_czas_pomiaru


@pytest.mark.parametrize(
    "grupa_czasu, czas_pobrania, oczekiwany_czas",
    [
        (
            "312350Z",
            datetime(2027, 1, 1, 0, 5, tzinfo=timezone.utc),
            datetime(2026, 12, 31, 23, 50, tzinfo=timezone.utc),
        ),
        (
            "312350Z",
            datetime(2026, 4, 1, 0, 5, tzinfo=timezone.utc),
            datetime(2026, 3, 31, 23, 50, tzinfo=timezone.utc),
        ),
        (
            "290830Z",
            datetime(2026, 11, 29, 8, 40, tzinfo=timezone.utc),
            datetime(2026, 11, 29, 8, 30, tzinfo=timezone.utc),
        ),
    ],
    ids=["przelom_roku", "przelom_miesiaca", "ten_sam_miesiac"],
)
def test_odczyt_czasu_pomiaru(grupa_czasu, czas_pobrania, oczekiwany_czas):
    depesza = f"METAR EPKK {grupa_czasu} 08013KT CAVOK M06/M10 Q1038="

    assert odczytaj_czas_pomiaru(depesza, czas_pobrania) == oczekiwany_czas