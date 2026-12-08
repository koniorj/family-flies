import re
from datetime import datetime, timedelta, timezone


def znajdz_grupe(grupy, wzorzec):
    for grupa in grupy:
        dopasowanie = re.fullmatch(wzorzec, grupa)
        if dopasowanie:
            return dopasowanie

    raise ValueError(f"Brak wymaganej grupy METAR dla wzorca {wzorzec}")


def odczytaj_parametry_pogody(depesza):
    grupy = depesza.strip().removesuffix("=").split()

    wiatr = znajdz_grupe(grupy, r"(VRB|[0-9]{3})([0-9]{2,3})(?:G[0-9]{2,3})?KT")
    kierunek, predkosc = wiatr.groups()

    temperatura_i_punkt_rosy = znajdz_grupe(
        grupy, r"(M?[0-9]{2})/(?:M?[0-9]{2}|//)"
    )
    temperatura = temperatura_i_punkt_rosy.group(1).replace("M", "-")

    if "CAVOK" in grupy:
        widzialnosc = 9999
    else:
        widzialnosc = int(znajdz_grupe(grupy, r"[0-9]{4}").group())

    cisnienie = znajdz_grupe(grupy, r"Q([0-9]{4})")

    return {
        "kierunek_wiatru": None if kierunek == "VRB" else int(kierunek),
        "predkosc_wiatru": round(int(predkosc) * 0.5144, 2),
        "widzialnosc": widzialnosc,
        "temperatura": float(temperatura),
        "cisnienie": int(cisnienie.group(1)),
    }

def odczytaj_czas_pomiaru(depesza: str, czas_pobrania: datetime) -> datetime:
    if czas_pobrania.utcoffset() is None:
        raise ValueError("Czas pobrania musi mieć określoną strefę czasową.")

    data_pobrania_utc = czas_pobrania.astimezone(timezone.utc).date()
    grupy = depesza.strip().removesuffix("=").split()

    czas = znajdz_grupe(grupy, r"([0-9]{2})([0-9]{2})([0-9]{2})Z")
    dzien, godzina, minuta = map(int, czas.groups())

    miesiac_pomiaru = data_pobrania_utc.replace(day=1)
    if dzien > data_pobrania_utc.day:
        miesiac_pomiaru -= timedelta(days=1)

    return datetime(
        miesiac_pomiaru.year,
        miesiac_pomiaru.month,
        dzien,
        godzina,
        minuta,
        tzinfo=timezone.utc,
    )

def sprawdz_parametry_pogody(parametry):
    if not -60 <= parametry["temperatura"] <= 50:
        raise ValueError("Temperatura poza zakresem od -60 do 50°C.")

    if not 0 <= parametry["predkosc_wiatru"] <= 100:
        raise ValueError("Prędkość wiatru poza zakresem od 0 do 100 m/s.")

    kierunek = parametry["kierunek_wiatru"]
    if kierunek is not None and not 0 <= kierunek <= 360:
        raise ValueError("Kierunek wiatru poza zakresem od 0 do 360 stopni.")

    if not 900 <= parametry["cisnienie"] <= 1100:
        raise ValueError("Ciśnienie poza zakresem od 900 do 1100 hPa.")

    if not 0 <= parametry["widzialnosc"] <= 9999:
        raise ValueError("Widzialność poza zakresem od 0 do 9999 m.")


def przetworz_depesze(depesze, czas_pobrania):
    if czas_pobrania.utcoffset() is None:
        raise ValueError("Czas pobrania musi mieć określoną strefę czasową.")

    rekordy_stage = []
    kwarantanna = []

    for depesza in depesze:
        try:
            czas_pomiaru = odczytaj_czas_pomiaru(depesza, czas_pobrania)
            parametry = odczytaj_parametry_pogody(depesza)
            sprawdz_parametry_pogody(parametry)
        except ValueError as blad:
            kwarantanna.append({
                "depesza": depesza,
                "powod": str(blad),
            })
            continue

        rekordy_stage.append({
            "data_i_godzina_utc": czas_pomiaru,
            **parametry,
        })

    return rekordy_stage, kwarantanna