from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def przelicz_na_utc(
    czas_lokalny: datetime,
    nazwa_strefy: str,
) -> tuple[datetime | None, bool]:
    if czas_lokalny.tzinfo is not None:
        raise ValueError("Podaj czas lokalny bez przypisanej strefy.")

    strefa = ZoneInfo(nazwa_strefy)
    mozliwe_czasy_utc = set()

    for fold in (0, 1):
        czas_w_strefie = czas_lokalny.replace(tzinfo=strefa, fold=fold)
        czas_utc = czas_w_strefie.astimezone(timezone.utc)

        czas_po_powrocie = czas_utc.astimezone(strefa).replace(tzinfo=None)
        if czas_po_powrocie == czas_lokalny:
            mozliwe_czasy_utc.add(czas_utc)

    if len(mozliwe_czasy_utc) == 1:
        return mozliwe_czasy_utc.pop(), False

    return None, True