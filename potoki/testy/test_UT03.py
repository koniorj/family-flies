from datetime import datetime, timezone

import pytest

from potoki.pogoda import przetworz_depesze


@pytest.mark.parametrize(
    "bledna_depesza, fragment_powodu",
    [
        (
            "METAR EPKK 290800Z 08013KT CAVOK M99/M10 Q1038=",
            "Temperatura poza zakresem",
        ),
        (
            "METAR EPKK 2908XZ 08013KT CAVOK M06/M10 Q1038=",
            "Brak wymaganej grupy METAR",
        ),
    ],
    ids=["temperatura_poza_zakresem", "uszkodzona_grupa_czasu"],
)
def test_bledna_depesza_trafia_do_kwarantanny_a_kolejna_do_stage(
    bledna_depesza, fragment_powodu
):
    poprawna_depesza = "METAR EPKK 290830Z 08013KT CAVOK M06/M10 Q1038="
    czas_pobrania = datetime(2026, 11, 29, 8, 40, tzinfo=timezone.utc)

    rekordy_stage, kwarantanna = przetworz_depesze(
        [bledna_depesza, poprawna_depesza],
        czas_pobrania,
    )

    assert len(kwarantanna) == 1
    assert kwarantanna[0]["depesza"] == bledna_depesza
    assert fragment_powodu in kwarantanna[0]["powod"]

    assert len(rekordy_stage) == 1
    assert rekordy_stage[0]["temperatura"] == -6.0
    assert rekordy_stage[0]["data_i_godzina_utc"] == datetime(
        2026, 11, 29, 8, 30, tzinfo=timezone.utc
    )
