import re


def oczysc_identyfikator(wartosc):
    return re.sub(r"[\W_]+", "", wartosc.upper())


def normalizuj_rejestracje(numer_rejestracyjny):
    return oczysc_identyfikator(numer_rejestracyjny)


def normalizuj_numer_lotu(numer_lotu, linie_lotnicze):
    numer_lotu = oczysc_identyfikator(numer_lotu)

    # Trzyliterowy prefiks ICAO, numer rejsu i opcjonalny sufiks literowy.
    dopasowanie = re.fullmatch(r"([A-Z]{3})([0-9]{1,4}[A-Z]?)", numer_lotu)
    if dopasowanie is None:
        return numer_lotu

    kod_icao, numer_rejsu = dopasowanie.groups()

    for linia in linie_lotnicze:
        if linia["kod_icao"] == kod_icao and linia["kod_iata"]:
            return linia["kod_iata"] + numer_rejsu

    # Zachowujemy nieznany prefiks, żeby można było zgłosić problem w UT-05.
    return numer_lotu


def sprawdz_identyfikatory_lotu(
    numer_lotu,
    kod_lotniska_poczatkowego,
    kod_lotniska_docelowego,
    linie_lotnicze,
    lotniska,
):
    numer_lotu = normalizuj_numer_lotu(numer_lotu, linie_lotnicze)

    id_lotnisk_wedlug_kodu = {}
    for lotnisko in lotniska:
        for kod in (lotnisko["kod_iata"], lotnisko["kod_icao"]):
            if kod:
                id_lotnisk_wedlug_kodu[kod] = lotnisko["id_lotniska"]

    kod_poczatkowy = kod_lotniska_poczatkowego.strip().upper()
    kod_docelowy = kod_lotniska_docelowego.strip().upper()

    id_poczatkowego = id_lotnisk_wedlug_kodu.get(kod_poczatkowy)
    id_docelowego = id_lotnisk_wedlug_kodu.get(kod_docelowy)

    kwarantanna = []

    for pole, kod, id_lotniska in (
        ("id_lotniska_poczatkowego", kod_poczatkowy, id_poczatkowego),
        ("id_lotniska_docelowego", kod_docelowy, id_docelowego),
    ):
        if id_lotniska is None:
            kwarantanna.append({
                "numer_lotu": numer_lotu,
                "pole": pole,
                "wartosc": kod,
                "powod": "Nieznane lotnisko",
            })

    if kwarantanna:
        return None, kwarantanna

    id_przewoznika = None
    dopasowanie = re.fullmatch(r"([A-Z0-9]{2})[0-9]{1,4}[A-Z]?", numer_lotu)

    if dopasowanie:
        kod_iata = dopasowanie.group(1)
        for linia in linie_lotnicze:
            if linia["kod_iata"] == kod_iata:
                id_przewoznika = linia["id_przewoznika"]
                break

    if id_przewoznika is None:
        kwarantanna.append({
            "numer_lotu": numer_lotu,
            "pole": "id_przewoznika",
            "wartosc": numer_lotu,
            "powod": "Nie rozpoznano przewoznika",
        })

    rekord_stage = {
        "numer_lotu": numer_lotu,
        "id_przewoznika": id_przewoznika,
        "id_lotniska_poczatkowego": id_poczatkowego,
        "id_lotniska_docelowego": id_docelowego,
        "flaga_wymaga_weryfikacji": id_przewoznika is None,
    }

    return rekord_stage, kwarantanna