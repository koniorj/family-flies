import pytest

from potoki.identyfikatory import normalizuj_numer_lotu, normalizuj_rejestracje

LINIE_LOTNICZE = [
    {"id_przewoznika": 1, "kod_iata": "LO", "kod_icao": "LOT"},
    {"id_przewoznika": 2, "kod_iata": "LH", "kod_icao": "DLH"},
]


@pytest.mark.parametrize(
    "numer_zrodlowy, oczekiwany",
    [
        ("lo 3924", "LO3924"),
        ("LOT3924", "LO3924"),
        ("LO3924", "LO3924"),
        ("DLH123", "LH123"),
    ],
)
def test_normalizacja_numeru_lotu(numer_zrodlowy, oczekiwany):
    assert normalizuj_numer_lotu(numer_zrodlowy, LINIE_LOTNICZE) == oczekiwany


@pytest.mark.parametrize("numer_zrodlowy", ["sp-abc", "SPABC", "sp abc"])
def test_normalizacja_rejestracji(numer_zrodlowy):
    assert normalizuj_rejestracje(numer_zrodlowy) == "SPABC"