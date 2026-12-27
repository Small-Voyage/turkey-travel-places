# turkey-travel-places

[![check](https://github.com/Small-Voyage/turkey-travel-places/actions/workflows/check.yml/badge.svg)](https://github.com/Small-Voyage/turkey-travel-places/actions/workflows/check.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

An open dataset of places to visit in Turkey: cities, towns, ancient sites, museums and natural sights, with their
English name, type, region, coordinates, verified Wikidata id and a page describing each one. For the museums and
ancient sites run by the Ministry of Culture and Tourism it also gives the entry fee, opening hours, MüzeKart and
MuseumPass Türkiye, copied from the Ministry's own site [muze.gov.tr](https://muze.gov.tr) with the date checked.

Built and used in production at [Small Voyage](https://www.smallvoyage.com), which runs small-group tours of Turkey.
The dataset is described at **[smallvoyage.com/open-data/](https://www.smallvoyage.com/open-data/)**.

| | |
|---|---|
| Places | 145 |
| With a verified Wikidata id | 139 |
| With visitor facts from muze.gov.tr | 50 (checked 2026-12-21) |
| Formats | CSV, JSON, [Frictionless Data Package](https://datapackage.org) |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Version | 2.0.3 (December 2026) |

## Files

- [`data/turkey-travel-places.csv`](data/turkey-travel-places.csv): one row per place, UTF-8.
- [`data/turkey-travel-places.json`](data/turkey-travel-places.json): the same rows, with the licence, the credit line and
  the column descriptions.
- [`data/datapackage.json`](data/datapackage.json): the Data Package descriptor (schema, types, primary key).

The files here are dated releases. The current data, always in step with the website, is at
<https://www.smallvoyage.com/open-data/turkey-travel-places.csv> and
<https://www.smallvoyage.com/open-data/turkey-travel-places.json>.

## Columns

| Column | What it holds |
|---|---|
| `id` | A stable identifier: the place's slug on smallvoyage.com. |
| `name` | The place's English name, as the site uses it. |
| `type` | `city`, `town`, `ancient_site`, `museum`, `natural` or `other`. |
| `region` | Which of Turkey's seven geographical regions it lies in. |
| `within` | The place it is part of, such as the city around a museum. |
| `latitude`, `longitude` | WGS 84, decimal degrees. Empty for a long-distance trail, which has no single point. |
| `wikidata` | The Wikidata item id (`Q…`), only where it has been verified. |
| `url` | The place's page on smallvoyage.com. |
| `fee_eur` | The ticket for a foreign visitor in euros, as muze.gov.tr lists it. Empty when free or not listed. |
| `free_entry` | `true` when muze.gov.tr lists entry as free. |
| `opening_time`, `closing_time`, `last_entry` | Local times (`HH:MM`) on muze.gov.tr on the date checked; `last_entry` is when the ticket office closes. Hours change between summer and winter. |
| `closed_days` | The closed days as the Ministry gives them, e.g. `Open every day`. |
| `muzekart` | `true` when the Ministry says MüzeKart (the museum card for Turkish citizens) is valid. |
| `museum_pass` | `true` when the place is on the official list of MuseumPass Türkiye. |
| `open_when_checked` | Whether the Ministry listed the place as open on the date checked. |
| `status_note_tr` | The Ministry's own status line, in Turkish, word for word (temporary closures, shared tickets). |
| `official_page` | The place's page on muze.gov.tr: the source of the visitor columns. |
| `checked` | The date the visitor columns were copied from muze.gov.tr (`YYYY-MM-DD`). |

The visitor columns are empty for places the Ministry does not run: mosques, bazaars, squares, the National Palaces
(Topkapı, Dolmabahçe) and the Basilica Cistern.

## Example

```python
import csv, urllib.request

url = "https://www.smallvoyage.com/open-data/turkey-travel-places.csv"
with urllib.request.urlopen(url) as response:
    rows = list(csv.DictReader(response.read().decode("utf-8").splitlines()))

sites = [row["name"] for row in rows if row["type"] == "ancient_site" and row["region"] == "Aegean Region"]
cheapest = sorted((float(row["fee_eur"]), row["name"]) for row in rows if row["fee_eur"])[:5]
```

## Where the data comes from

- **Names and coordinates** are those on the place pages of smallvoyage.com, written and checked by the Small Voyage
  team. Each place has one English name, used the same way on every page. Twelve coordinates were corrected from
  Wikidata (CC0) in 2.0.1, and five more in 2.0.3.
- **Wikidata ids** were looked up in Wikidata's own search, one by one, and kept only after the label and description
  were read and matched to the place. Where the search returned two candidates, or none that clearly fitted, the
  column is empty rather than holding a guess.

- **Entry fees, hours, MüzeKart and MuseumPass** come only from the place's page on muze.gov.tr and from the official
  MuseumPass Türkiye list there. Nothing is filled in from elsewhere: where the Ministry's page gives no price, the fee
  column stays empty.

## Keeping it current

Fees in Turkey change every year (usually in January) and opening hours change between the summer and winter
seasons. Every row is checked again against muze.gov.tr at least once a year and at each change of season, and a new
release is cut. Before you travel, confirm on the `official_page` of the row.

## Licence and credit

[Creative Commons Attribution 4.0 International](LICENSE). You may copy, change and combine the data and use it
commercially. Credit it, with a link where the medium allows:

> Source: Small Voyage (smallvoyage.com) — https://www.smallvoyage.com/open-data/

## Corrections

Open an issue with the place's `id` and the correction, or write to info@smallvoyage.com. Run
`python scripts/check.py` before a pull request; CI runs it on every push.
