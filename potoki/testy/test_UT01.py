from potoki.pogoda import odczytaj_parametry_pogody

def test_standardowa_depesza_metar_dla_krakowa():
    depesza = "METAR EPKK 290830Z 08013KT CAVOK M06/M10 Q1038="

    wynik = odczytaj_parametry_pogody(depesza)

    assert wynik == {
        "kierunek_wiatru": 80,
        "predkosc_wiatru": 6.69,
        "widzialnosc": 9999,
        "temperatura": -6.0,
        "cisnienie": 1038,
    }


def test_wiatr_zmienny_i_widzialnosc_w_metrach():
    depesza = "METAR EPKK 290900Z VRB05KT 0200 FG OVC001 02/01 Q1012="

    wynik = odczytaj_parametry_pogody(depesza)

    assert wynik == {
        "kierunek_wiatru": None,
        "predkosc_wiatru": 2.57,
        "widzialnosc": 200,
        "temperatura": 2.0,
        "cisnienie": 1012,
    }