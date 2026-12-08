from datetime import datetime


def oblicz_opoznienie(
    status_lotu: str,
    czas_planowy_utc: datetime,
    czas_rzeczywisty_utc: datetime | None,
) -> dict | None:
    if status_lotu not in {"ZREALIZOWANY", "OPOZNIONY"}:
        return None

    if czas_rzeczywisty_utc is None:
        return None

    roznica = czas_rzeczywisty_utc - czas_planowy_utc
    dlugosc_opoznienia_min = int(roznica.total_seconds() // 60)

    if dlugosc_opoznienia_min <= 0:
        return None

    return {
        "dlugosc_opoznienia_min": dlugosc_opoznienia_min,
        "czy_powyzej_15min": dlugosc_opoznienia_min > 15,
        "czy_krytyczne_powyzej_180min": dlugosc_opoznienia_min > 180,
    }

def znajdz_id_lotu_poprzedzajacego(odlot, loty):
    if odlot["typ_operacji"] != "ODLOT" or odlot["id_samolotu"] is None:
        return None

    ostatni_przylot = None

    for lot in loty:
        if lot["typ_operacji"] != "PRZYLOT":
            continue

        if lot["id_samolotu"] != odlot["id_samolotu"]:
            continue

        czas_ladowania = lot["czas_rzeczywisty_utc"]
        if czas_ladowania is None or czas_ladowania >= odlot["czas_planowy_utc"]:
            continue

        opoznienie = oblicz_opoznienie(
            lot["status_lotu"],
            lot["czas_planowy_utc"],
            czas_ladowania,
        )
        if opoznienie is None:
            continue

        if (
            ostatni_przylot is None
            or czas_ladowania > ostatni_przylot["czas_rzeczywisty_utc"]
        ):
            ostatni_przylot = lot

    if ostatni_przylot is None:
        return None

    return ostatni_przylot["id_lotu"]