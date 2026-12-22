#!/usr/bin/env python3
"""Generate derived formats (CSV + Markdown docs) deterministically from data/manufacturers.json."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "data" / "manufacturers.json"
DATA_CSV = ROOT / "data" / "manufacturers.csv"
DOCS_DIR = ROOT / "docs"

CSV_COLUMNS = [
    "id",
    "brand_name",
    "slug",
    "country",
    "founded",
    "status",
    "parent_group",
    "segment",
    "flagship_series",
    "website",
    "used_stock_reference",
    "wsm_url",
    "wsm_active_listings",
    "source",
    "confidence",
]


def slugify(text: str) -> str:
    s = text.lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "segment"


def md_escape(text: str | None) -> str:
    if not text:
        return "—"
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def build_csv(manufacturers: list[dict]) -> None:
    DATA_CSV.parent.mkdir(parents=True, exist_ok=True)
    with DATA_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for m in manufacturers:
            row = {
                "id": m["id"],
                "brand_name": m["brand_name"],
                "slug": m["slug"],
                "country": m["country"] or "",
                "founded": m["founded"] if m["founded"] is not None else "",
                "status": m["status"],
                "parent_group": m["parent_group"] or "",
                "segment": m["segment"],
                "flagship_series": "; ".join(m.get("flagship_series", [])),
                "website": m["website"] or "",
                "used_stock_reference": m["used_stock_reference"] or "",
                "wsm_url": m["wsm_url"] or "",
                "wsm_active_listings": m["wsm_active_listings"],
                "source": m["source"],
                "confidence": m["confidence"],
            }
            writer.writerow(row)


def render_table(items: list[dict]) -> list[str]:
    lines = [
        "| Brand | Country | Founded | Status | Parent Group | Flagship Series | Used Stock Reference | Links |",
        "|---|---|---:|---|---|---|---|---|",
    ]
    for m in items:
        links = []
        if m.get("website"):
            links.append(f"[Website]({m['website']})")
        if m.get("wsm_url"):
            label = f"WSM ({m['wsm_active_listings']})" if m["wsm_active_listings"] > 0 else "WSM"
            links.append(f"[{label}]({m['wsm_url']})")
        series = ", ".join(m.get("flagship_series", [])[:4]) or "—"
        lines.append(
            "| "
            + " | ".join(
                [
                    f"**{md_escape(m['brand_name'])}**",
                    md_escape(m["country"]),
                    str(m["founded"]) if m["founded"] is not None else "—",
                    md_escape(m["status"]),
                    md_escape(m["parent_group"]),
                    md_escape(series),
                    md_escape(m["used_stock_reference"]),
                    " · ".join(links) if links else "—",
                ]
            )
            + " |"
        )
    return lines


def build_docs(data: dict) -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove stale generated segment markdown files
    for old in DOCS_DIR.glob("*.md"):
        old.unlink()

    manufacturers = data["manufacturers"]
    by_segment: dict[str, list[dict]] = defaultdict(list)
    for m in manufacturers:
        by_segment[m["segment"]].append(m)

    # Index page
    index_lines = [
        "# Industrial Machinery Manufacturers — Directory Index",
        "",
        f"Total OEMs: **{len(manufacturers)}** across **{len(by_segment)}** industrial segments. "
        f"Licensed under [CC-BY-4.0](../LICENSE).",
        "",
        "## Browse by Segment",
        "",
        "| Segment | OEMs | With Live WSM URL | Top Countries |",
        "|---|---:|---:|---|",
    ]

    for seg in sorted(by_segment.keys(), key=lambda s: (-len(by_segment[s]), s)):
        items = sorted(by_segment[seg], key=lambda x: (-x["wsm_active_listings"], x["brand_name"].lower()))
        seg_slug = slugify(seg)
        wsm_cnt = sum(1 for x in items if x.get("wsm_url"))
        top_c = ", ".join(f"{c} ({n})" for c, n in Counter(x["country"] for x in items if x["country"]).most_common(3)) or "—"
        index_lines.append(f"| [{seg}](./{seg_slug}.md) | {len(items)} | {wsm_cnt} | {top_c} |")

        seg_lines = [
            f"# {seg}",
            "",
            f"[← Back to Directory Index](./index.md) · **{len(items)}** manufacturers · "
            f"[JSON](../data/manufacturers.json) · [CSV](../data/manufacturers.csv)",
            "",
        ]
        seg_lines.extend(render_table(items))
        seg_lines.append("")
        (DOCS_DIR / f"{seg_slug}.md").write_text("\n".join(seg_lines), encoding="utf-8")

    # Country summary
    country_counts = Counter(m["country"] for m in manufacturers if m["country"])
    index_lines.extend([
        "",
        "## Geographic Distribution (Top 15 Countries)",
        "",
        "| Country (ISO-2) | OEMs |",
        "|---|---:|",
    ])
    for code, cnt in country_counts.most_common(15):
        index_lines.append(f"| {code} | {cnt} |")

    index_lines.extend([
        "",
        "## Review Queue",
        "",
        "See [review-needed.md](./review-needed.md) for low-confidence or missing-metadata entries flagged for human verification.",
        "",
    ])
    (DOCS_DIR / "index.md").write_text("\n".join(index_lines), encoding="utf-8")

    # Review queue
    review = [
        m for m in manufacturers
        if m["confidence"] == "low" or m["country"] is None or m["status"] == "unknown"
    ]
    review.sort(key=lambda x: (-x["wsm_active_listings"], x["brand_name"].lower()))
    rev_lines = [
        "# Entries Flagged for Expert Review",
        "",
        f"[← Back to Directory Index](./index.md) · **{len(review)}** entries marked `low` confidence, missing country, or `unknown` status.",
        "",
    ]
    if review:
        rev_lines.extend(render_table(review))
    else:
        rev_lines.append("All entries have verified metadata.")
    rev_lines.append("")
    (DOCS_DIR / "review-needed.md").write_text("\n".join(rev_lines), encoding="utf-8")


def main() -> None:
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    build_csv(data["manufacturers"])
    build_docs(data)
    print(f"Built CSV ({len(data['manufacturers'])} rows) and Markdown docs in {DOCS_DIR}")


if __name__ == "__main__":
    main()
