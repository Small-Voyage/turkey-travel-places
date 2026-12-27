"""Build the upload folders for the Kaggle and Hugging Face copies of a release.

    python scripts/mirrors.py --kaggle-owner OWNER [--out build]

Writes `<out>/kaggle/` (the two data files and `dataset-metadata.json`) and
`<out>/huggingface/` (the data files, the licence and a README with the dataset
card's header). Both are made from README.md and data/, so the copies cannot
drift from the release. It uploads nothing; the commands are:

    kaggle datasets create -p build/kaggle --public        # the first time
    kaggle datasets version -p build/kaggle -m "2.0.3"     # after that
    hf upload OWNER/turkey-travel-places build/huggingface . --repo-type dataset

Standard library only.
"""

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "turkey-travel-places"
REPO = f"https://github.com/Small-Voyage/{NAME}"
SUBTITLE = "145 places with coordinates, Wikidata ids, entry fees and opening hours"
KAGGLE_TYPES = {"date": "datetime", "time": "string", "integer": "number"}

CARD = """---
pretty_name: Turkey travel places
license: cc-by-4.0
language:
- en
- tr
size_categories:
- n<1K
tags:
- travel
- tourism
- turkey
- geospatial
- museums
- wikidata
configs:
- config_name: default
  data_files:
  - split: train
    path: data/turkey-travel-places.csv
---

"""


def write_kaggle(folder, owner, readme, package):
    folder.mkdir(parents=True)
    for suffix in ("csv", "json"):
        shutil.copy(ROOT / "data" / f"{NAME}.{suffix}", folder)
    # Kaggle shows the title and the licence itself, and has no relative links.
    text = re.sub(r"^# .*\n", "", readme, count=1)
    text = re.sub(r"^\[!\[.*\n", "", text, flags=re.M).strip()
    text = re.sub(r"\]\((?!https?://|mailto:|#)([^)]+)\)", rf"]({REPO}/blob/main/\1)", text)
    # Kaggle takes <https://…> for an HTML tag and drops everything after it.
    text = re.sub(r"<(https?://[^>\s]+)>", r"[\1](\1)", text)
    resource = package["resources"][0]
    fields = [
        {
            "name": field["name"],
            "description": field["description"],
            "type": KAGGLE_TYPES.get(field["type"], field["type"]),
        }
        for field in resource["schema"]["fields"]
    ]
    metadata = {
        "title": package["title"],
        "subtitle": SUBTITLE,
        "description": text,
        "id": f"{owner}/{NAME}",
        "licenses": [{"name": "CC-BY-4.0"}],
        "keywords": ["travel", "geography", "museums"],
        "resources": [
            {"path": f"{NAME}.csv", "description": "One row per place.", "schema": {"fields": fields}},
            {
                "path": f"{NAME}.json",
                "description": "The same rows, with the licence, the credit line and the column descriptions.",
            },
        ],
    }
    assert 6 <= len(metadata["title"]) <= 50 and 20 <= len(SUBTITLE) <= 80
    (folder / "dataset-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def write_huggingface(folder, readme):
    shutil.copytree(ROOT / "data", folder / "data")
    shutil.copy(ROOT / "LICENSE", folder)
    (folder / "README.md").write_text(CARD + readme, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kaggle-owner", required=True, help="Kaggle user or organisation slug")
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    args = parser.parse_args()
    kaggle, huggingface = args.out / "kaggle", args.out / "huggingface"
    for folder in (kaggle, huggingface):
        if folder.exists():
            parser.error(f"{folder} exists already; remove it or pass another --out")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    package = json.loads((ROOT / "data" / "datapackage.json").read_text(encoding="utf-8"))
    places = len(json.loads((ROOT / "data" / f"{NAME}.json").read_text(encoding="utf-8"))["places"])
    if not SUBTITLE.startswith(f"{places} "):
        parser.error(f"SUBTITLE is out of date: the data has {places} places")
    write_kaggle(kaggle, args.kaggle_owner, readme, package)
    write_huggingface(huggingface, readme)
    print(f"{package['version']}: {kaggle} and {huggingface} are ready to upload")


if __name__ == "__main__":
    main()
