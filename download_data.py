"""Fetch actual product names from the UCI Online Retail data."""
import csv
import hashlib
import io
import json
from pathlib import Path
import random
from urllib.request import urlopen


URL = "https://archive.ics.uci.edu/static/public/352/data.csv"


def main():
    with urlopen(URL, timeout=90) as response:
        raw = response.read()
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    titles = sorted({
        " ".join(row["Description"].split()).upper()
        for row in rows
        if row["Description"] and int(row["Quantity"]) > 0 and float(row["UnitPrice"]) > 0
    })
    sample = sorted(random.Random(42).sample(titles, 800))
    directory = Path("data")
    directory.mkdir(exist_ok=True)
    path = directory / "titles.txt"
    path.write_bytes(("\n".join(sample) + "\n").encode("utf-8"))
    provenance = {
        "dataset": "Online Retail", "author": "Daqing Chen", "year": 2015,
        "doi": "10.24432/C5BW33", "license": "CC BY 4.0", "url": URL,
        "original_sha256": hashlib.sha256(raw).hexdigest(),
        "selection": "positive quantity and price, whitespace and case normalized, deduplicated",
        "unique_titles": len(titles), "sample_size": len(sample), "sample_seed": 42,
        "titles_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    (directory / "source.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
