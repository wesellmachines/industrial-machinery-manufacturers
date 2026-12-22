#!/usr/bin/env python3
"""Link checker for WeSellMachines.com brand deep links in data/manufacturers.json."""

import argparse
import concurrent.futures
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "manufacturers.json"


def check_url(item: tuple[str, str]) -> tuple[str, str, int | str]:
    brand, url = item
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WSM-Manufacturers-LinkCheck/1.0 (+https://github.com/wesellmachines/industrial-machinery-manufacturers)"},
        method="HEAD",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return brand, url, resp.status
    except urllib.error.HTTPError as e:
        if e.code == 405:
            try:
                req2 = urllib.request.Request(
                    url,
                    headers={"User-Agent": "WSM-Manufacturers-LinkCheck/1.0"},
                    method="GET",
                )
                with urllib.request.urlopen(req2, timeout=15) as resp2:
                    return brand, url, resp2.status
            except urllib.error.HTTPError as e2:
                return brand, url, e2.code
        return brand, url, e.code
    except Exception as e:
        return brand, url, f"ERR:{type(e).__name__}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--include-websites", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    targets = []
    for m in data["manufacturers"]:
        if m.get("wsm_url"):
            targets.append((m["brand_name"], m["wsm_url"]))
        if args.include_websites and m.get("website"):
            targets.append((f"{m['brand_name']} (site)", m["website"]))

    if args.limit > 0:
        targets = targets[: args.limit]

    print(f"Checking {len(targets)} URLs (workers={args.workers})...")
    broken = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for brand, url, status in ex.map(check_url, targets):
            if status != 200:
                broken.append((brand, url, status))

    print(f"OK: {len(targets) - len(broken)}/{len(targets)} | Non-200: {len(broken)}")
    for brand, url, status in broken[:30]:
        print(f"  [{status}] {brand}: {url}")

    if broken:
        sys.exit(1)


if __name__ == "__main__":
    main()
