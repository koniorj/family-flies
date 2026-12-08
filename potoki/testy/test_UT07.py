from datetime import datetime, timedelta, timezone

from potoki.opoznienia import oblicz_opoznienie


def test_opoznienie_dokladnie_15_minut():
    czas_planowy_utc = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
    czas_rzeczywisty_utc = czas_planowy_utc + timedelta(minutes=15)

    wynik = oblicz_opoznienie(
        status_lotu="ZREALIZOWANY",
        czas_planowy_utc=czas_planowy_utc,
        czas_rzeczywisty_utc=czas_rzeczywisty_utc,
    )

    assert wynik == {
        "dlugosc_opoznienia_min": 15,
        "czy_powyzej_15min": False,
        "czy_krytyczne_powyzej_180min": False,
    }

def test_opoznienie_16_minut():
    czas_planowy_utc = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
    czas_rzeczywisty_utc = czas_planowy_utc + timedelta(minutes=16)

    wynik = oblicz_opoznienie("ZREALIZOWANY", czas_planowy_utc, czas_rzeczywisty_utc)

    assert wynik == {
        "dlugosc_opoznienia_min": 16,
        "czy_powyzej_15min": True,
        "czy_krytyczne_powyzej_180min": False,
    }


def test_opoznienie_181_minut():
    czas_planowy_utc = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
    czas_rzeczywisty_utc = czas_planowy_utc + timedelta(minutes=181)

    wynik = oblicz_opoznienie("OPOZNIONY", czas_planowy_utc, czas_rzeczywisty_utc)

    assert wynik == {
        "dlugosc_opoznienia_min": 181,
        "czy_powyzej_15min": True,
        "czy_krytyczne_powyzej_180min": True,
    }


def test_lot_przed_czasem():
    czas_planowy_utc = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
    czas_rzeczywisty_utc = czas_planowy_utc - timedelta(minutes=5)

    wynik = oblicz_opoznienie("ZREALIZOWANY", czas_planowy_utc, czas_rzeczywisty_utc)

    assert wynik is None