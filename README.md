# turkey-travel-places

[![check](https://github.com/Small-Voyage/turkey-travel-places/actions/workflows/check.yml/badge.svg)](https://github.com/Small-Voyage/turkey-travel-places/actions/workflows/check.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

An open dataset of places to visit in Turkey: cities, towns, ancient sites, museums and natural sights, with their
English name, type, region, coordinates, verified Wikidata id and a page describing each one.

Built and used in production at [Small Voyage](https://www.smallvoyage.com), which runs small-group tours of Turkey.
The dataset is described at **[smallvoyage.com/open-data/](https://www.smallvoyage.com/open-data/)**.

| | |
|---|---|
| Places | 145 |
| With a verified Wikidata id | 52 |
| Formats | CSV, JSON, [Frictionless Data Package](https://datapackage.org) |
| Licence | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Version | 1.0.0 (December 2026) |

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

## Example

```python
import csv, urllib.request

url = "https://www.smallvoyage.com/open-data/turkey-travel-places.csv"
with urllib.request.urlopen(url) as response:
    rows = list(csv.DictReader(response.read().decode("utf-8").splitlines()))

sites = [row["name"] for row in rows if row["type"] == "ancient_site" and row["region"] == "Aegean Region"]
```

## Where the data comes from

- **Names and coordinates** are those on the place pages of smallvoyage.com, written and checked by the Small Voyage
  team. Each place has one English name, used the same way on every page.
- **Wikidata ids** were looked up in Wikidata's own search, one by one, and kept only after the label and description
  were read and matched to the place. Where the search returned two candidates, or none that clearly fitted, the
  column is empty rather than holding a guess.

## Not in this version

Entry fees and opening hours. Museum and site fees in Turkey change every year and opening hours change with the
season, so an unchecked figure goes stale within months. A later version will add them for state museums and ancient
sites, each checked against the official source and marked with the date it was checked.

## Licence and credit

[Creative Commons Attribution 4.0 International](LICENSE). You may copy, change and combine the data and use it
commercially. Credit it, with a link where the medium allows:

> Source: Small Voyage (smallvoyage.com) — https://www.smallvoyage.com/open-data/

## Corrections

Open an issue with the place's `id` and the correction, or write to info@smallvoyage.com. Run
`python scripts/check.py` before a pull request; CI runs it on every push.
