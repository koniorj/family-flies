from datetime import datetime, timezone

import pytest

from potoki.strefy_czasowe import przelicz_na_utc


@pytest.mark.parametrize(
    "czas_lokalny, oczekiwany_utc",
    [
        (
            datetime(2026, 1, 15, 12, 0),
            datetime(2026, 1, 15, 11, 0, tzinfo=timezone.utc),
        ),
        (
            datetime(2026, 7, 15, 12, 0),
            datetime(2026, 7, 15, 10, 0, tzinfo=timezone.utc),
        ),
    ],
    ids=["czas_zimowy", "czas_letni"],
)
def test_przeliczenie_czasu_lokalnego_na_utc(czas_lokalny, oczekiwany_utc):
    czas_utc, flaga_wymaga_weryfikacji = przelicz_na_utc(
        czas_lokalny, "Europe/Warsaw"
    )

    assert czas_utc == oczekiwany_utc
    assert flaga_wymaga_weryfikacji is False


@pytest.mark.parametrize(
    "czas_lokalny",
    [
        datetime(2026, 3, 29, 2, 30),
        datetime(2026, 10, 25, 2, 30),
    ],
    ids=["godzina_nieistniejaca", "godzina_dwuznaczna"],
)
def test_zmiana_czasu_wymaga_weryfikacji(czas_lokalny):
    czas_utc, flaga_wymaga_weryfikacji = przelicz_na_utc(
        czas_lokalny, "Europe/Warsaw"
    )

    assert czas_utc is None
    assert flaga_wymaga_weryfikacji is True