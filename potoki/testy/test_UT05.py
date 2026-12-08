import pytest

from potoki.identyfikatory import sprawdz_identyfikatory_lotu

LINIE_LOTNICZE = [
    {"id_przewoznika": 1, "kod_iata": "LO", "kod_icao": "LOT"},
]

LOTNISKA = [
    {"id_lotniska": 10, "kod_iata": "KRK", "kod_icao": "EPKK"},
    {"id_lotniska": 20, "kod_iata": "WAW", "kod_icao": "EPWA"},
]


def test_znane_identyfikatory_trafiaja_do_stage():
    rekord, kwarantanna = sprawdz_identyfikatory_lotu(
        "LOT3924", "KRK", "EPWA", LINIE_LOTNICZE, LOTNISKA
    )

    assert rekord == {
        "numer_lotu": "LO3924",
        "id_przewoznika": 1,
        "id_lotniska_poczatkowego": 10,
        "id_lotniska_docelowego": 20,
        "flaga_wymaga_weryfikacji": False,
    }
    assert kwarantanna == []


def test_nieznany_przewoznik_zostawia_lot_w_stage_z_flaga():
    rekord, kwarantanna = sprawdz_identyfikatory_lotu(
        "XYZ123", "KRK", "WAW", LINIE_LOTNICZE, LOTNISKA
    )

    assert rekord["numer_lotu"] == "XYZ123"
    assert rekord["id_przewoznika"] is None
    assert rekord["flaga_wymaga_weryfikacji"] is True
    assert len(kwarantanna) == 1
    assert kwarantanna[0]["pole"] == "id_przewoznika"


@pytest.mark.parametrize(
    "poczatkowe, docelowe, oczekiwane_pole",
    [
        ("ZZZ", "WAW", "id_lotniska_poczatkowego"),
        ("KRK", "ZZZ", "id_lotniska_docelowego"),
    ],
)
def test_nieznane_lotnisko_odrzuca_lot(poczatkowe, docelowe, oczekiwane_pole):
    rekord, kwarantanna = sprawdz_identyfikatory_lotu(
        "LO3924", poczatkowe, docelowe, LINIE_LOTNICZE, LOTNISKA
    )

    assert rekord is None
    assert len(kwarantanna) == 1
    assert kwarantanna[0]["pole"] == oczekiwane_pole
    assert kwarantanna[0]["wartosc"] == "ZZZ"