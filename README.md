# Industrial Machinery Manufacturers Directory

[![Validate Manufacturers Dataset](https://github.com/wesellmachines/industrial-machinery-manufacturers/actions/workflows/validate.yml/badge.svg)](https://github.com/wesellmachines/industrial-machinery-manufacturers/actions/workflows/validate.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![OEMs](https://img.shields.io/badge/OEMs-362-blue.svg)](./data/manufacturers.json)
[![WSM Verified URLs](https://img.shields.io/badge/WSM%20Live%20URLs-300-success.svg)](https://www.wesellmachines.com/brands/)

An open, machine-readable directory of **362 industrial machinery manufacturers (OEMs)** across **16 manufacturing segments**, maintained by [WeSellMachines.com](https://www.wesellmachines.com/).

Each record provides structured reference metadata designed for secondary-market valuation, ERP/catalog normalization, industrial procurement, research, and AI agents:

- **Country of origin** (ISO 3166-1 alpha-2)
- **Founding year**
- **Corporate status** (`active`, `acquired`, `defunct`, `unknown`) and **parent group**
- **Primary industrial segment** (16 standardized sectors)
- **Flagship machine series / models**
- **Official website**
- **Used-stock reference** (typical equipment traded on the secondary market)
- **Verified live inventory deep link** (`https://www.wesellmachines.com/brands/<Brand>/`, HTTP 200 verified for 300 brands)

---

## Dataset Summary

| Metric | Count |
|---|---:|
| **Total OEMs** | **362** |
| Brands with verified live WSM URLs (HTTP 200) | 300 |
| Supplemental Tier-1 global OEMs | 62 |
| Industrial segments | 16 |
| Status: `active` / `acquired` / `defunct` / `unknown` | 237 / 92 / 18 / 15 |
| Confidence: `high` / `medium` / `low` | 295 / 54 / 13 |

### Top 10 Countries

| Country | DE | IT | PL | JP | CH | US | SE | AT | CN | GB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **OEMs** | 111 | 50 | 49 | 21 | 15 | 14 | 10 | 9 | 9 | 7 |

---

## Browse by Segment

Full browsable Markdown tables are generated in [`docs/index.md`](./docs/index.md):

| Segment | OEMs | Segment | OEMs |
|---|---:|---|---:|
| [Woodworking & Panel](./docs/woodworking-and-panel.md) | 72 | [Surface Finishing & Dust Extraction](./docs/surface-finishing-and-dust-extraction.md) | 14 |
| [CNC Metalworking](./docs/cnc-metalworking.md) | 68 | [Material Handling & Lifting](./docs/material-handling-and-lifting.md) | 12 |
| [Printing & Packaging](./docs/printing-and-packaging.md) | 30 | [Plastics & Rubber](./docs/plastics-and-rubber.md) | 12 |
| [Other Industrial](./docs/other-industrial.md) | 28 | [Compressors & Energy](./docs/compressors-and-energy.md) | 11 |
| [Sheet Metal & Laser](./docs/sheet-metal-and-laser.md) | 26 | [Robotics & Automation](./docs/robotics-and-automation.md) | 11 |
| [Construction & Earthmoving](./docs/construction-and-earthmoving.md) | 25 | [Welding & Cutting](./docs/welding-and-cutting.md) | 7 |
| [Sawmilling & Primary Wood](./docs/sawmilling-and-primary-wood.md) | 19 | [Electronics & PCB](./docs/electronics-and-pcb.md) | 6 |
| [Food & Beverage Processing](./docs/food-and-beverage-processing.md) | 17 | [Hydraulics & Pumps](./docs/hydraulics-and-pumps.md) | 4 |

Entries flagged with `low` confidence, missing country, or `unknown` status are tracked in [`docs/review-needed.md`](./docs/review-needed.md).

---

## Repository Structure

```text
data/
  manufacturers.json         # Canonical dataset (JSON Schema validated)
  manufacturers.csv          # Flat spreadsheet-ready export (362 rows)
docs/
  index.md                   # Segment index & geographic distribution
  <segment>.md               # Browsable OEM tables with website & WSM links
  review-needed.md           # Low-confidence / incomplete entries for review
schema/
  manufacturers.schema.json  # JSON Schema (Draft 2020-12)
scripts/
  build_formats.py           # Deterministic CSV + Markdown generator
  check_urls.py              # Live HTTP 200 checker for WSM brand URLs
tests/
  test_dataset.py            # Schema, integrity, uniqueness, URL & CSV checks
CITATION.cff                 # Machine-readable citation metadata
```

---

## Quick Usage

### Python

```python
import json
from urllib.request import urlopen

url = "https://raw.githubusercontent.com/wesellmachines/industrial-machinery-manufacturers/main/data/manufacturers.json"
data = json.load(urlopen(url))

german_cnc = [
    m["brand_name"]
    for m in data["manufacturers"]
    if m["country"] == "DE" and m["segment"] == "CNC Metalworking"
]
print(f"German CNC OEMs ({len(german_cnc)}):", ", ".join(german_cnc[:10]))
```

### `jq`

```bash
jq -r '.manufacturers[] | select(.status == "acquired") | "\(.brand_name) -> \(.parent_group)"' data/manufacturers.json
```

### Validation & Link Checking

```bash
pip install -r requirements-dev.txt
python scripts/build_formats.py
pytest -v
python scripts/check_urls.py --workers 4
```

---

## WeSellMachines Open-Source Ecosystem

| Repository | Purpose |
|---|---|
| [`wesellmachines/wesellmachines-mcp`](https://github.com/wesellmachines/wesellmachines-mcp) | Installable MCP server & CLI for querying live inventory & submitting RFQs |
| [`wesellmachines/used-machinery-taxonomy`](https://github.com/wesellmachines/used-machinery-taxonomy) | 33-language taxonomy of 318 machinery categories mapped to HS 2022, EU CN 2026 & UNSPSC v26 |
| **`wesellmachines/industrial-machinery-manufacturers`** | **This repository** — open directory of 362 global OEMs across 16 sectors with verified WSM links |
| [`wesellmachines/used-machinery-inspection-checklists`](https://github.com/wesellmachines/used-machinery-inspection-checklists) | Engineering pre-purchase inspection checklists & interactive PDF web app ([GitHub Pages](https://wesellmachines.github.io/used-machinery-inspection-checklists/)) |
| [`wesellmachines/european-used-machinery-price-index`](https://github.com/wesellmachines/european-used-machinery-price-index) | Quarterly anonymized European pricing, depreciation & liquidity benchmarks (SVG charts, CSV, JSON) |
| [`Spartacus-Machinery/a2machine-agent`](https://github.com/Spartacus-Machinery/a2machine-agent) | Multi-protocol agent manifests (**A2A v1.0**, **MCP Streamable HTTP**, **OpenAPI 3.1**, **Poppy 1.0**) |

- Live marketplace & brand index: [www.wesellmachines.com/brands/](https://www.wesellmachines.com/brands/)

---

## License & Citation

Released under [Creative Commons Attribution 4.0 International (CC BY 4.0)](./LICENSE). You are free to share and adapt the dataset for any purpose (including commercial) with appropriate attribution to **WeSellMachines.com**. See [`CITATION.cff`](./CITATION.cff).

## Contributing

Corrections to corporate acquisitions, founding years, defunct statuses, or flagship machine series are welcome via Pull Request or Issue. Edit `data/manufacturers.json`, run `python scripts/build_formats.py`, and confirm `pytest -v` passes.
