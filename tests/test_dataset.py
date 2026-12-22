import csv
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "manufacturers.json"
DATA_CSV = ROOT / "data" / "manufacturers.csv"
SCHEMA_JSON = ROOT / "schema" / "manufacturers.schema.json"
DOCS_INDEX = ROOT / "docs" / "index.md"


def load_data():
    return json.loads(DATA_JSON.read_text(encoding="utf-8"))


def test_json_schema_valid():
    data = load_data()
    schema = json.loads(SCHEMA_JSON.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = list(validator.iter_errors(data))
    assert not errors, "\n".join(e.message for e in errors[:10])


def test_metadata_counts_match():
    data = load_data()
    items = data["manufacturers"]
    meta = data["metadata"]
    assert meta["total_manufacturers"] == len(items)
    assert meta["wsm_verified_urls"] == sum(1 for m in items if m.get("wsm_url"))
    assert meta["supplemental_oems"] == sum(1 for m in items if m["source"] == "supplemental_global")
    assert len(items) >= 300


def test_unique_ids_and_slugs():
    items = load_data()["manufacturers"]
    ids = [m["id"] for m in items]
    slugs = [m["slug"] for m in items]
    assert len(ids) == len(set(ids)), "Duplicate manufacturer IDs found"
    assert len(slugs) == len(set(slugs)), "Duplicate manufacturer slugs found"


def test_csv_row_count_matches_json():
    items = load_data()["manufacturers"]
    with DATA_CSV.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(items)
    assert {r["id"] for r in rows} == {m["id"] for m in items}


def test_no_placeholder_brands():
    forbidden = {"unknown", "various", "other", "unbranded", "none", "n/a"}
    for m in load_data()["manufacturers"]:
        low = m["brand_name"].strip().lower()
        assert low not in forbidden, f"Forbidden placeholder brand: {m['brand_name']}"
        assert "unknown" not in low, f"Unknown brand leaked: {m['brand_name']}"


def test_docs_index_exists_and_nonempty():
    assert DOCS_INDEX.exists()
    content = DOCS_INDEX.read_text(encoding="utf-8")
    assert "Industrial Machinery Manufacturers" in content
    assert "Browse by Segment" in content


def test_wsm_urls_well_formed():
    for m in load_data()["manufacturers"]:
        url = m.get("wsm_url")
        if url is not None:
            assert url.startswith("https://www.wesellmachines.com/brands/")
            assert url.endswith("/")
            assert "%2F" not in url and "%2f" not in url
