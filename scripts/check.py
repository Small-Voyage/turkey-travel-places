"""Check the dataset before a release: run `python scripts/check.py`.

The CSV and the JSON hold the same rows, every id is unique and slug-shaped,
every type is known, coordinates fall inside Turkey, Wikidata ids look like
Q-ids and every URL is a smallvoyage.com page. Exits 1 with a list of
problems, 0 when there are none. Standard library only.
"""

import csv
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
TYPES = {"city", "town", "ancient_site", "museum", "natural", "other"}
# Turkey's bounding box, with a margin for islands off the coast.
LAT, LNG = (35.5, 42.5), (25.5, 45.0)


def main():
    problems = []
    package = json.loads((DATA / "datapackage.json").read_text(encoding="utf-8"))
    columns = [field["name"] for field in package["resources"][0]["schema"]["fields"]]
    with open(DATA / "turkey-travel-places.csv", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != columns:
            problems.append(f"CSV columns {reader.fieldnames} != datapackage {columns}")
        rows = list(reader)
    document = json.loads((DATA / "turkey-travel-places.json").read_text(encoding="utf-8"))
    places = document["places"]
    if [row["id"] for row in rows] != [place["id"] for place in places]:
        problems.append("CSV and JSON list different places")
    seen = set()
    for row in rows:
        pid = row["id"]
        if pid in seen:
            problems.append(f"{pid}: duplicate id")
        seen.add(pid)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", pid):
            problems.append(f"{pid}: id is not a slug")
        if not row["name"].strip():
            problems.append(f"{pid}: no name")
        if row["type"] not in TYPES:
            problems.append(f"{pid}: unknown type {row['type']!r}")
        if bool(row["latitude"]) != bool(row["longitude"]):
            problems.append(f"{pid}: only one coordinate")
        if row["latitude"]:
            lat, lng = float(row["latitude"]), float(row["longitude"])
            if not (LAT[0] <= lat <= LAT[1] and LNG[0] <= lng <= LNG[1]):
                problems.append(f"{pid}: {lat}, {lng} is outside Turkey")
        if row["wikidata"] and not re.fullmatch(r"Q\d+", row["wikidata"]):
            problems.append(f"{pid}: bad Wikidata id {row['wikidata']!r}")
        if row["url"] != f"https://www.smallvoyage.com/destination/{pid}/":
            problems.append(f"{pid}: unexpected url {row['url']}")
        # Version 2: the visitor columns come from muze.gov.tr, with a date.
        if row.get("official_page"):
            if not row["official_page"].startswith("https://muze.gov.tr/muze-detay?SectionId="):
                problems.append(f"{pid}: official_page is not a muze.gov.tr page")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row.get("checked", "")):
                problems.append(f"{pid}: visitor columns without a checked date")
            for col in ("opening_time", "closing_time", "last_entry"):
                if row[col] and not re.fullmatch(r"\d{2}:\d{2}", row[col]):
                    problems.append(f"{pid}: {col} is not HH:MM")
            if row["fee_eur"] and row["free_entry"] == "true":
                problems.append(f"{pid}: both a fee and free entry")
            if row["fee_eur"] and not 0 < float(row["fee_eur"]) < 200:
                problems.append(f"{pid}: fee {row['fee_eur']} looks wrong")
        elif any(row.get(col) for col in ("fee_eur", "opening_time", "checked")):
            problems.append(f"{pid}: visitor columns without an official_page")
    for problem in problems:
        print(problem)
    print(f"{len(rows)} places, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
