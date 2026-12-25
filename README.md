# Rozvrh pro TRMNL

Plugin, který na e-ink displeji [TRMNL](https://trmnl.com) (OG, 800×480) ukazuje aktuální rozvrh třídy z veřejných stránek Bakalářů.

## Co umí

- Zobrazí celý týden, o víkendu rovnou ten příští.
- Zvýrazní dnešní den.
- Změněné hodiny orámuje tlustou čarou, odpadlé přeškrtne.
- Školní akce ukáže jako jednu širokou buňku, prázdniny a svátky přes celý řádek.
- Rozlišuje skupiny a lichý/sudý týden.
- Ročník si spočítá sám, takže se v září nemusí nic přepisovat.

## Jak to funguje

1. GitHub Actions každých 30 minut spustí `sync/main.py`.
2. Skript stáhne rozvrh z Bakalářů a vybere z něj hodiny pro danou skupinu.
3. Data pošle na webhook pluginu v TRMNL.
4. TRMNL je vloží do šablony `full.liquid` a zobrazí na displeji.

## Struktura projektu

| Soubor                           | K čemu je                                        |
| -------------------------------- | ------------------------------------------------ |
| `sync/main.py`                   | Hlavní skript, stáhne rozvrh a pošle ho do TRMNL |
| `sync/source.py`                 | Stažení a zpracování dat z Bakalářů              |
| `sync/trmnl.py`                  | Odeslání dat na webhook                          |
| `sync/preview.py`                | Náhled šablony v prohlížeči                      |
| `plugin/src/full.liquid`         | Šablona rozvrhu pro celou obrazovku              |
| `plugin/src/settings.yml`        | Nastavení pluginu v TRMNL                        |
| `.github/workflows/schedule.yml` | Pravidelné spouštění                             |
