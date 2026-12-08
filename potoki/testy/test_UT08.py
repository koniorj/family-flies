from datetime import datetime, timezone

from potoki.opoznienia import znajdz_id_lotu_poprzedzajacego


def czas(godzina, minuta):
    return datetime(2026, 12, 8, godzina, minuta, tzinfo=timezone.utc)


def przylot(id_lotu, id_samolotu, planowy, rzeczywisty):
    return {
        "id_lotu": id_lotu,
        "id_samolotu": id_samolotu,
        "typ_operacji": "PRZYLOT",
        "status_lotu": "ZREALIZOWANY",
        "czas_planowy_utc": planowy,
        "czas_rzeczywisty_utc": rzeczywisty,
    }


ODLOT = {
    "id_lotu": 200,
    "id_samolotu": 7,
    "typ_operacji": "ODLOT",
    "status_lotu": "ZREALIZOWANY",
    "czas_planowy_utc": czas(12, 0),
    "czas_rzeczywisty_utc": czas(12, 30),
}


def test_wybiera_ostatni_pasujacy_przylot():
    loty = [
        przylot(102, 7, czas(11, 0), czas(11, 20)),
        przylot(101, 7, czas(9, 0), czas(9, 15)),
        przylot(103, 8, czas(11, 0), czas(11, 40)),
        przylot(104, 7, czas(11, 30), czas(12, 5)),
    ]

    assert znajdz_id_lotu_poprzedzajacego(ODLOT, loty) == 102


def test_punktualny_przylot_nie_tworzy_powiazania():
    loty = [przylot(105, 7, czas(11, 0), czas(11, 0))]

    assert znajdz_id_lotu_poprzedzajacego(ODLOT, loty) is None


def test_ladowanie_dokladnie_o_czasie_planowego_odlotu():
    loty = [przylot(106, 7, czas(11, 30), czas(12, 0))]

    assert znajdz_id_lotu_poprzedzajacego(ODLOT, loty) is None