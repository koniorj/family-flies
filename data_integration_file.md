# Plan Integracji Danych (Lista Źródeł)

**Co robimy:** identyfikacja systemów źródłowych i wstępne mapowanie pól.

## Lista źródeł

| Byt                                             | Źródło                                                    | Typ                            | Klucz do połączenia                   |
| ----------------------------------------------- | --------------------------------------------------------- | ------------------------------ | ------------------------------------- |
| Lot, Operacje lotniskowe                        | system operacyjny Kraków Airport (rozkład lotów, statusy) | wewnętrzny, nazwa do ustalenia | numer lotu + data                     |
| Lot (dane uzupełniające), Samolot               | OpenSky Network                                           | publiczne API                  | ICAO24, znak wywoławczy               |
| Linia lotnicza                                  | dane od linii / system lotniska                           | wewnętrzny / partner           | ID przewoźnika                        |
| Samolot                                         | rejestr statków powietrznych (ULC) lub baza OpenSky       | publiczny                      | numer rejestracyjny, ICAO24           |
| Lotnisko                                        | zbiór kodów IATA/ICAO                                     | statyczny słownik              | kod IATA, kod ICAO                    |
| Opóźnienie, Przyczyna opóźnienia                | system lotniska / linie, kody IATA                        | wewnętrzny + słownik           | ID lotu, kod przyczyny                |
| Pogoda                                          | IMGW-PIB Awiacja (METAR/TAF, EPKK)                        | publiczne dane                 | data i godzina (UTC)                  |
| Zakłócenie operacyjne, Stanowisko, Pas startowy | systemy operacyjne lotniska                               | wewnętrzny                     | ID zakłócenia, ID stanowiska, ID pasa |
| Przestrzeń powietrzna                           | dostawca usług żeglugi powietrznej (PANSA)                | partner                        | data i obszar                         |

## Do ujednolicenia

- Kody IATA i ICAO: [OurAirports – airports.csv](https://davidmegginson.github.io/ourairports-data/airports.csv) (mapowanie kodów IATA/ICAO)
- Numer rejestracyjny (w jednych źródłach) i adres ICAO24 (w innych)

## Opis źródeł

### Lot, Operacje lotniskowe

Dane o rozkładzie lotów, statusach, czasach planowych i rzeczywistych oraz przypisaniu lotu do stanowiska i pasa pochodzą z wewnętrznego systemu operacyjnego Kraków Airport. Nie jest on publiczny, więc jego nazwa i format zostaną ustalone z lotniskiem. Kluczem łączącym jest numer lotu wraz z datą w UTC. Opis zaplecza operacyjnego lotniska: [Kraków Airport – zaplecze operacyjne](https://krakowairport.pl/pl/firma/lotnisko/port-lotniczy/informacje-operacyjne/zaplecze-operacyjne)

### Lot (dane uzupełniające), Samolot

OpenSky ma [REST API](https://openskynetwork.github.io/opensky-api/rest.html), a jego funkcje obejmują loty, przyloty i odloty dla lotniska oraz loty konkretnego statku (przez ICAO24). Zapytania mają limit czasu: przedział między początkiem a końcem musi być krótszy niż siedem dni.

- **Co mamy:** system operacyjny lotniska zakładamy, że da nam numer, czasy planowe i rzeczywiste, status, kierunek, lotniska.
- **Czego brakuje:** opóźnienie (ale to wynik obliczenia: rzeczywisty − planowy).

### Linia lotnicza

Dane o przewoźnikach (nazwa, kraj, identyfikator) pochodzą od linii lub z systemu lotniska. Linie mają dwa rodzaje kodów, IATA i ICAO, więc trzeba utrzymywać słownik mapujący jedne na drugie. Wyjaśnienie różnic: [IATA vs ICAO codes](https://airlabs.co/iata-vs-icao-codes)

- **Czego nie mamy:** słownika przewoźników (kody IATA/ICAO, nazwa, kraj). Źródło do ustalenia.

### Samolot

Statek jest identyfikowany przez numer rejestracyjny (w jednych źródłach) i adres ICAO24 (w innych), dlatego tabela Samolot przechowuje oba. Źródłem są [OpenSky](https://openskynetwork.github.io/opensky-api/rest.html) oraz [Rejestr Cywilnych Statków Powietrznych ULC](https://ulc.gov.pl/pl/technika-lotnicza/rejestr-cywilnych-statkow-powietrznych). Rejestr ULC obejmuje statki z polską rejestracją, a znakiem polskiej przynależności państwowej są litery „SP”, więc uzupełnia dane tylko na temat lotów samolotów o polskiej rejestracji.

- **Czego nie mamy:** pojemności w pasażerach. Można ją sprawdzać na stronie przewoźnika bezpośrednio.

### Lotnisko

Słownik kodów IATA (trzyliterowy, np. KRK) i ICAO (czteroliterowy, np. EPKK) jest dla każdego lotniska stały. Dla Krakowa potwierdza to [strona z pogodą](https://uk.flightaware.com/resources/airport/EPKK/weather), która podaje kod ICAO EPKK i kod IATA KRK. Różnice między kodami: [IATA vs ICAO codes](https://airlabs.co/iata-vs-icao-codes)

### Opóźnienie, Przyczyna opóźnienia

Opóźnienie jest rekordem powiązanym z lotem (długość w minutach, moment, kod przyczyny), a dane pochodzą z systemu lotniska i od linii. Przyczyny opisuje standardowy [słownik kodów IATA](https://www.capripilot.com/wx-flight-planning/delay-codes). Podział opóźnień według tych kodów stosuje też [Eurocontrol](https://www.eurocontrol.int/archive_download/all/node/13684) w swoich analizach.

- **Uwaga:** zakładamy, że kod przyczyny jest dostępny w danych lotniska.

### Pogoda

IMGW-PIB udostępnia publiczne komunikaty METAR dla lotniska Kraków-Balice (EPKK). Z komunikatów będziemy odczytywać datę i godzinę obserwacji w UTC, temperaturę, wiatr, widoczność, zachmurzenie, ciśnienie oraz zgłoszone zjawiska pogodowe. Na podstawie czasu obserwacji przypiszemy każdemu przylotowi i odlotowi ostatni dostępny wówczas raport.

- [Awiacja IMGW-PIB – METAR i TAF](https://awiacja.imgw.pl/metar-i-taf) (dane)
- [Met Office – METAR decode](https://docs.mavis.metoffice.gov.uk/guidance/metar-decode) (omówienie zapisu danych)

**Co mamy:** czas UTC, temperatura, wiatr, kierunek, widzialność, opady i mgła, zachmurzenie i ciśnienie.

Przykładowy raport:

```
METAR EPKK 290830Z 08013KT 9999 BKN017 M06/M10 Q1038=
```

- `METAR EPKK`: rodzaj raportu i miejsce obserwacji. METAR oznacza rutynowy lotniskowy raport meteorologiczny, a EPKK to kod ICAO lotniska Kraków-Balice.
- `290830Z`: czas obserwacji. Pierwsze dwie cyfry (29) oznaczają dzień miesiąca, kolejne cztery (0830) oznaczają godzinę 08:30, a litera Z wskazuje czas UTC. W tym przypadku obserwację wykonano 29 listopada o godz. 09:30 czasu polskiego.
- `08013KT`: kierunek i prędkość wiatru. Wiatr wiał z kierunku 080°, czyli niemal dokładnie ze wschodu. Jego prędkość wynosiła 13 węzłów (około 24 km/h).
- `9999`: widzialność pozioma wynosiła co najmniej 10 km.
- `BKN017`: zachmurzenie. BKN oznacza, że warstwa chmur pokrywała od 5/8 do 7/8 nieba. Liczba 017 określa wysokość podstawy chmur w setkach stóp. Podstawa znajdowała się więc 1700 stóp (około 520 m) nad lotniskiem.
- `M06/M10`: temperatura powietrza i punkt rosy. Przed ukośnikiem podano temperaturę powietrza (−6°C), a po nim temperaturę punktu rosy (−10°C). Litera M oznacza minus.
- `Q1038`: ciśnienie QNH wynosiło 1038 hPa. Wartość ta służy do ustawienia wysokościomierza w samolocie.
- `=`: koniec komunikatu.

### Zakłócenie operacyjne, Stanowisko, Pas startowy

Dane o awariach, zamknięciach pasa, dostępności stanowisk postojowych oraz godzinach otwarcia pasa pochodzą z wewnętrznych systemów operacyjnych lotniska. Są niepubliczne, więc zakładamy ich udostępnienie przez lotnisko. Ogólny opis służb i infrastruktury portu lotniczego: [ULC – Doc 9137, Służby operacyjne](https://ulc.gov.pl/_download/lotniska/Doc_9137_8_S%C5%82u%C5%BCby_operacyjne_pl.pdf)

### Przestrzeń powietrzna

PAŻP publikuje plan użytkowania przestrzeni powietrznej (AUP) oraz jego aktualizacje (UUP). Na ich podstawie będziemy odczytywać oznaczenie i rodzaj strefy, jej zasięg oraz planowany czas aktywności w UTC. Dane pozwolą sprawdzić, które strefy w rejonie lotniska były objęte planem w czasie danego przylotu lub odlotu.

- [airspace.pansa.pl](https://airspace.pansa.pl/)
- [PAŻP – omówienie stref](https://www.pansa.pl/OPS/ops_know_how_pl.htm)

## Plan ujednolicenia identyfikatorów

Źródła nazywają te same rzeczy różnymi kodami, więc w naszej bazie każda rzecz dostaje jeden własny numer (np. ID lotniska, ID samolotu), a kody ze źródeł zapisujemy obok niego jako „tłumaczenie”. Dzięki temu dane z różnych systemów łączymy po jednym wspólnym numerze.

- **Lotniska:** tabela Lotnisko zawiera kod IATA i kod ICAO tego samego lotniska (np. KRK i EPKK), z otwartego zbioru OurAirports. Niezależnie od tego, jaki kod poda źródło, trafiamy w to samo lotnisko.
- **Linie lotnicze:** tabela Linia lotnicza zawiera kod IATA i kod ICAO przewoźnika. Dzięki niej numer lotu z rozkładu zamieniamy na ten używany przez OpenSky.
- **Samoloty:** tabela Samolot zawiera numer rejestracyjny i adres ICAO24 tego samego samolotu, więc dane z rozkładu i z OpenSky trafiają do jednego rekordu.
- **Czas i jednostki:** wszystkie godziny zapisujemy w UTC, a jednostki (np. węzły) przeliczamy na wspólne.
- **Brak dopasowania:** jeśli rekordu nie da się połączyć automatycznie, trafia do ręcznej weryfikacji, a ich odsetek monitorujemy (to nasz wskaźnik jakości).

## Mapowanie pól

### Lot

| Pole encji                   | Źródło                                 | Przekształcenie                                                                                                                              |
| ---------------------------- | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| ID lotu                      | generowane w bazie                     | klucz wewnętrzny                                                                                                                             |
| Numer lotu                   | system lotniska                        | normalizacja zapisu (wielkie litery, bez spacji); mapowanie kodu linii IATA ↔ ICAO, żeby połączyć z OpenSky                                  |
| Data lotu                    | system lotniska                        | zapis w UTC, czas krakowski wyliczany w raportach                                                                                            |
| Typ operacji                 | system lotniska                        | alternatywnie: przylot, gdy lotnisko docelowe to EPKK, odlot, gdy początkowe                                                                 |
| Planowy czas                 | system lotniska                        | konwersja do UTC                                                                                                                             |
| Rzeczywisty czas             | system lotniska, uzupełniająco OpenSky | konwersja do UTC; OpenSky tylko jako kontrola (ADS-B)                                                                                        |
| Status                       | system lotniska                        | ujednolicenie do czterech wartości; próg „opóźniony” do ustalenia (Eurocontrol liczy punktualność przylotów w oknie 15 minut względem planu) |
| Opóźnienie                   | obliczane                              | rzeczywisty − planowy, w minutach                                                                                                            |
| ID przewoźnika               | system lotniska, słownik linii         | dopasowanie po kodzie IATA/ICAO                                                                                                              |
| ID samolotu                  | rejestracja lub ICAO24                 | dopasowanie przez tabelę Samolot                                                                                                             |
| Lotnisko początkowe/docelowe | system lotniska                        | dopasowanie po kodzie IATA lub ICAO przez tabelę Lotnisko                                                                                    |

### Samolot

**Dlaczego ICAO24 w encji Samolot.** Bez niego nie połączymy danych, bo źródła używają różnych identyfikatorów statku:

- system lotniska i linie podają samolot zwykle przez numer rejestracyjny (np. SP-xxx),
- OpenSky identyfikuje statek adresem ICAO24, czyli szesnastkowym adresem transpondera (np. `3c6444`),
- zapytania o loty konkretnego samolotu w OpenSky przyjmują ICAO24, np. `rest.aircraft(icao24="3c6444", begin=..., end=...)` ([dokumentacja REST API](https://openskynetwork.github.io/opensky-api/rest.html)).

| Pole encji                       | Źródło                            | Przekształcenie                                   |
| -------------------------------- | --------------------------------- | ------------------------------------------------- |
| ID samolotu                      | generowane                        | klucz wewnętrzny                                  |
| Numer rejestracyjny              | OpenSky, uzupełniająco ULC        | normalizacja zapisu (np. wielkie litery, myślnik) |
| ICAO24                           | OpenSky                           | adres szesnastkowy, małe litery                   |
| Model, Producent, Data produkcji | OpenSky zwraca kategorię samolotu | w razie braku: pola opcjonalne                    |
| Pojemność w pasażerach           | brak źródła                       | pole opcjonalne                                   |

### Lotnisko

**Dlaczego ICAO w encji Lotnisko.** Bez niego nie połączymy danych, bo źródła używają różnych kodów:

- rozkład lotów i pasażerowie używają zwykle IATA (KRK),
- METAR zaczyna się od kodu ICAO (`METAR EPKK`),
- OpenSky pyta o lotniska kodem ICAO, np. `rest.arrival(airport="EHAM", ...)`.

| Pole encji          | Źródło                 | Przekształcenie                                   |
| ------------------- | ---------------------- | ------------------------------------------------- |
| ID lotniska         | generowane             | klucz wewnętrzny                                  |
| Nazwa, Miasto, Kraj | słownik lotnisk        | ujednolicenie nazw                                |
| Kod IATA            | słownik lotnisk        | trzy litery, wielkie                              |
| Kod ICAO            | słownik lotnisk, METAR | cztery litery, wielkie; klucz do OpenSky i pogody |

### Pogoda

Na przykładzie raportu `METAR EPKK 290830Z 08013KT 9999 BKN017 M06/M10 Q1038=`:

| Pole encji      | Fragment METAR                                     | Przekształcenie                                                                                                     |
| --------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| ID pomiaru      | EPKK + czas obserwacji                             | klucz złożony                                                                                                       |
| Data i godzina  | `290830Z`                                          | METAR podaje tylko dzień miesiąca i godzinę, więc miesiąc i rok trzeba wziąć z daty publikacji raportu; zapis w UTC |
| Temperatura     | `M06`                                              | M oznacza minus, więc −6°C                                                                                          |
| Prędkość wiatru | `13KT`                                             | węzły na km/h (×1,852) lub m/s (×0,514); `00000KT` to cisza                                                         |
| Kierunek wiatru | `080`                                              | stopnie; `VRB` oznacza wiatr zmienny, więc w polu liczbowym wartość pusta plus znacznik                             |
| Widzialność     | `9999`                                             | 9999 oznacza co najmniej 10 km, więc 10 000 m ze znacznikiem „≥”; `CAVOK` też oznacza co najmniej 10 km             |
| Opady           | grupa zjawisk (np. `RA`, `SN`), brak w przykładzie | brak grupy = „brak opadów”, nie wartość pusta                                                                       |
| Mgła            | grupa zjawisk (np. `FG`, `BR`), brak w przykładzie | brak grupy = „brak mgły”                                                                                            |
| Zachmurzenie    | `BKN017`                                           | stopień pokrycia (BKN = 5/8-7/8) i podstawa chmur 1700 ft ≈ 520 m                                                   |
| Ciśnienie       | `Q1038`                                            | hPa, bez przekształcenia                                                                                            |

### Strefa przestrzeni powietrznej

| Pole encji          | Źródło                              | Przekształcenie                                       |
| ------------------- | ----------------------------------- | ----------------------------------------------------- |
| ID strefy           | generowane                          | nadanie klucza wewnętrznego                           |
| Oznaczenie strefy   | PAŻP – AUP/UUP                      | zachowanie pełnego oznaczenia strefy lub jej segmentu |
| Rodzaj strefy       | PAŻP – klasyfikacja stref           | zapis skrótu wielkimi literami, np. TSA, TRA, R       |
| Zasięg geograficzny | PAŻP – mapa przestrzeni powietrznej | zapis poziomych granic strefy jako geometrii obszaru  |

### Planowana aktywność strefy

| Pole encji              | Źródło                             | Przekształcenie                                                                                     |
| ----------------------- | ---------------------------------- | --------------------------------------------------------------------------------------------------- |
| ID aktywności           | generowane                         | nadanie klucza wewnętrznego                                                                         |
| ID strefy               | PAŻP – oznaczenie strefy w AUP/UUP | przypisanie klucza obcego na podstawie pełnego oznaczenia strefy lub segmentu                       |
| Początek aktywności     | PAŻP – AUP/UUP                     | połączenie daty i godziny rozpoczęcia w znacznik czasu UTC                                          |
| Koniec aktywności       | PAŻP – AUP/UUP                     | połączenie daty i godziny zakończenia w znacznik czasu UTC, z uwzględnieniem przejścia przez północ |
| Dolna granica wysokości | PAŻP – AUP/UUP                     | zachowanie wartości i poziomu odniesienia, np. GND                                                  |
| Górna granica wysokości | PAŻP – AUP/UUP                     | zachowanie wartości i poziomu odniesienia, np. FL095                                                |
| Typ planu               | PAŻP – oznaczenie publikacji       | zapis wartości AUP dla planu dziennego lub UUP dla aktualizacji                                     |
| Wersja planu            | PAŻP – oznaczenie wydania          | powiązanie wpisu z konkretnym wydaniem planu dla danego dnia                                        |

**FL095** (poziom lotu 95) odpowiada wskazaniu 9500 stóp na wysokościomierzu ustawionym na standardowe ciśnienie 1013,25 hPa. Liczbę po „FL” zawsze mnoży się przez 100. Rzeczywista wysokość tego poziomu nad morzem zależy od warunków atmosferycznych.
