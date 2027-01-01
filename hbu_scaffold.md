# hbu_scaffold.py

A lightweight highest-and-best-use (HBU) worksheet generator for U.S. residential property.
Standalone demo tool — standard library only, no API keys, no logins.

Given an address, it geocodes it, retrieves the few public facts available without a key
(matched address, coordinates, state, county/FIPS, FEMA flood zone), and writes an HBU
four-test worksheet in Markdown. Retrieved facts are filled in; every judgment field is
left as a clearly marked blank for a signing appraiser.

## Contents

- [Requirements](#requirements)
- [Usage](#usage)
  - [Options](#options)
- [Data sources](#data-sources)
- [Sample output](#sample-output)
  - [Failed lookups](#failed-lookups)
  - [Address outside any mapped flood zone](#address-outside-any-mapped-flood-zone)
  - [Narrative report type](#narrative-report-type)
- [Source](#source)

## Requirements

Python 3.9+ on a clean install. No third-party packages.

## Usage

```bash
# Print the worksheet to stdout
python hbu_scaffold.py "123 Main St, Canton, TX 75103"

# Write the worksheet to a file
python hbu_scaffold.py "123 Main St, Canton, TX 75103" --out worksheet.md

# Narrative report type, explicit effective date
python hbu_scaffold.py "123 Main St, Canton, TX 75103" \
    --report-type narrative --effective-date 2027-01-01

# Also emit the raw retrieved facts as JSON
#   With --out, the worksheet goes to the file and stdout is pure JSON:
python hbu_scaffold.py "123 Main St, Canton, TX 75103" --out worksheet.md --json
```

### Options

| Option | Description |
| --- | --- |
| `address` (positional) | Full street, city, state, ZIP as one quoted string. |
| `--effective-date` | ISO date. Default: today. |
| `--report-type` | `uad36` (default) or `narrative`. |
| `--out` | Worksheet output file path. Default: stdout. |
| `--json` | Also print the raw retrieved facts as JSON to stdout. |

## Data sources

1. **U.S. Census Geocoder** (`onelineaddress`, public/keyless) — matched address, lat/long,
   state abbreviation, county name and FIPS.
2. **FEMA National Flood Hazard Layer** (NFHL ArcGIS REST, layer 28) — flood zone at the point.

Every network call has a timeout and a try/except. On any failure the affected field is set
to `NOT RETRIEVED — verify manually` and the script continues; it never crashes on a failed
or slow lookup. Owner and buyer names are never fetched, stored, or printed.

**Non-disclosure states** (AK, ID, KS, LA, MS, MT, NM, ND, TX, UT, WY) trigger a flag noting
that sale prices may not be public and that four-test steps 3 and 4 cannot be completed from
public data until MLS or file sales are added.

> Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.

## Sample output

Running `python hbu_scaffold.py "123 Main St, Canton, TX 75103" --effective-date 2027-01-01` produces (shown as raw Markdown; Texas triggers the non-disclosure flag):

```markdown
# Highest-and-Best-Use Worksheet

**Subject (matched):** 123 N MAIN ST, CANTON, TX, 75103
**Effective date:** 2027-01-01
**Report type:** uad36

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

> ⚠️ **Non-disclosure state (TX).** Sale prices may not be publicly available. Four-test steps 3 (financially feasible) and 4 (maximally productive) cannot be completed from public data until MLS or file sales are added.

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | 123 N MAIN ST, CANTON, TX, 75103 | U.S. Census Geocoder |
| Coordinates (lat, long) | 32.556559, -95.862026 | U.S. Census Geocoder |
| State | TX | U.S. Census Geocoder |
| County | Van Zandt County (FIPS 48467) | U.S. Census Geocoder |
| FEMA flood zone | X (AREA OF MINIMAL FLOOD HAZARD) | FEMA National Flood Hazard Layer |

## Four tests of highest and best use

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **X (AREA OF MINIMAL FLOOD HAZARD)**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Conclusion: _____________________ (appraiser to complete)

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
```

Adding `--json` (with `--out` so stdout is pure JSON) also emits the raw retrieved facts:

```json
{
  "matched_address": "123 N MAIN ST, CANTON, TX, 75103",
  "latitude": 32.556558802273,
  "longitude": -95.862025949448,
  "state": "TX",
  "county": "Van Zandt County",
  "county_fips": "48467",
  "flood_zone": "X (AREA OF MINIMAL FLOOD HAZARD)",
  "effective_date": "2027-01-01",
  "report_type": "uad36",
  "non_disclosure_state": true,
  "sources": {
    "geocode": "U.S. Census Geocoder (onelineaddress)",
    "flood_zone": "FEMA National Flood Hazard Layer (NFHL) layer 28"
  }
}
```

For comparison, Washington, DC is **not** a non-disclosure state, so there is no flag and tests 3 and 4 carry no warning (`python hbu_scaffold.py "1600 Pennsylvania Ave NW, Washington, DC 20500" --effective-date 2027-01-01`):

```markdown
# Highest-and-Best-Use Worksheet

**Subject (matched):** 1600 PENNSYLVANIA AVE NW, WASHINGTON, DC, 20500
**Effective date:** 2027-01-01
**Report type:** uad36

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | 1600 PENNSYLVANIA AVE NW, WASHINGTON, DC, 20500 | U.S. Census Geocoder |
| Coordinates (lat, long) | 38.898703, -77.035189 | U.S. Census Geocoder |
| State | DC | U.S. Census Geocoder |
| County | District of Columbia (FIPS 11001) | U.S. Census Geocoder |
| FEMA flood zone | X (AREA OF MINIMAL FLOOD HAZARD) | FEMA National Flood Hazard Layer |

## Four tests of highest and best use

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **X (AREA OF MINIMAL FLOOD HAZARD)**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- Conclusion: _____________________ (appraiser to complete)

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
```

With `--json`, the DC facts come back as (`non_disclosure_state` is `false`):

```json
{
  "matched_address": "1600 PENNSYLVANIA AVE NW, WASHINGTON, DC, 20500",
  "latitude": 38.898702605245,
  "longitude": -77.035189204737,
  "state": "DC",
  "county": "District of Columbia",
  "county_fips": "11001",
  "flood_zone": "X (AREA OF MINIMAL FLOOD HAZARD)",
  "effective_date": "2027-01-01",
  "report_type": "uad36",
  "non_disclosure_state": false,
  "sources": {
    "geocode": "U.S. Census Geocoder (onelineaddress)",
    "flood_zone": "FEMA National Flood Hazard Layer (NFHL) layer 28"
  }
}
```

### Failed lookups

When the Census Geocoder and FEMA services are unreachable or slow, the script does not crash: each affected field is set to `NOT RETRIEVED — verify manually` (coordinates become `null` in the JSON), the worksheet is still produced in full, and the process exits `0`. The non-disclosure flag stays off because the state is unknown.

```markdown
# Highest-and-Best-Use Worksheet

**Subject (matched):** NOT RETRIEVED — verify manually
**Effective date:** 2027-01-01
**Report type:** uad36

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | NOT RETRIEVED — verify manually | U.S. Census Geocoder |
| Coordinates (lat, long) | NOT RETRIEVED — verify manually | U.S. Census Geocoder |
| State | NOT RETRIEVED — verify manually | U.S. Census Geocoder |
| County | NOT RETRIEVED — verify manually | U.S. Census Geocoder |
| FEMA flood zone | NOT RETRIEVED — verify manually | FEMA National Flood Hazard Layer |

## Four tests of highest and best use

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **NOT RETRIEVED — verify manually**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- Conclusion: _____________________ (appraiser to complete)

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
```

And the JSON:

```json
{
  "matched_address": "NOT RETRIEVED — verify manually",
  "latitude": null,
  "longitude": null,
  "state": "NOT RETRIEVED — verify manually",
  "county": "NOT RETRIEVED — verify manually",
  "county_fips": "NOT RETRIEVED — verify manually",
  "flood_zone": "NOT RETRIEVED — verify manually",
  "effective_date": "2027-01-01",
  "report_type": "uad36",
  "non_disclosure_state": false,
  "sources": {
    "geocode": "U.S. Census Geocoder (onelineaddress)",
    "flood_zone": "FEMA National Flood Hazard Layer (NFHL) layer 28"
  }
}
```

### Address outside any mapped flood zone

A successful FEMA query that returns no intersecting polygon is **not** a failed lookup. The point simply is not inside a published flood-hazard area, so the flood field reads `Area not included in published FEMA flood map (verify manually)` rather than the `NOT RETRIEVED` message, and the appraiser should confirm on the FEMA Map Service Center:

```markdown
# Highest-and-Best-Use Worksheet

**Subject (matched):** 400 BROAD ST, SEATTLE, WA, 98109
**Effective date:** 2027-01-01
**Report type:** uad36

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | 400 BROAD ST, SEATTLE, WA, 98109 | U.S. Census Geocoder |
| Coordinates (lat, long) | 47.619823, -122.348868 | U.S. Census Geocoder |
| State | WA | U.S. Census Geocoder |
| County | King County (FIPS 53033) | U.S. Census Geocoder |
| FEMA flood zone | Area not included in published FEMA flood map (verify manually) | FEMA National Flood Hazard Layer |

## Four tests of highest and best use

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **Area not included in published FEMA flood map (verify manually)**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- Conclusion: _____________________ (appraiser to complete)

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
```

And the JSON:

```json
{
  "matched_address": "400 BROAD ST, SEATTLE, WA, 98109",
  "latitude": 47.619822816651,
  "longitude": -122.348868336565,
  "state": "WA",
  "county": "King County",
  "county_fips": "53033",
  "flood_zone": "Area not included in published FEMA flood map (verify manually)",
  "effective_date": "2027-01-01",
  "report_type": "uad36",
  "non_disclosure_state": false,
  "sources": {
    "geocode": "U.S. Census Geocoder (onelineaddress)",
    "flood_zone": "FEMA National Flood Hazard Layer (NFHL) layer 28"
  }
}
```

### Narrative report type

Adding `--report-type narrative` replaces the single four-test block with two sections — the site analyzed **as if vacant**, then **as improved** — each running all four tests (`python hbu_scaffold.py "123 Main St, Canton, TX 75103" --report-type narrative --effective-date 2027-01-01`):

```markdown
# Highest-and-Best-Use Worksheet

**Subject (matched):** 123 N MAIN ST, CANTON, TX, 75103
**Effective date:** 2027-01-01
**Report type:** narrative

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

> ⚠️ **Non-disclosure state (TX).** Sale prices may not be publicly available. Four-test steps 3 (financially feasible) and 4 (maximally productive) cannot be completed from public data until MLS or file sales are added.

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | 123 N MAIN ST, CANTON, TX, 75103 | U.S. Census Geocoder |
| Coordinates (lat, long) | 32.556559, -95.862026 | U.S. Census Geocoder |
| State | TX | U.S. Census Geocoder |
| County | Van Zandt County (FIPS 48467) | U.S. Census Geocoder |
| FEMA flood zone | X (AREA OF MINIMAL FLOOD HAZARD) | FEMA National Flood Hazard Layer |

## Highest and best use — as if vacant

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **X (AREA OF MINIMAL FLOOD HAZARD)**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Conclusion: _____________________ (appraiser to complete)

- Ideal use / likely buyer or user: _____________________

## Highest and best use — as improved

### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **X (AREA OF MINIMAL FLOOD HAZARD)**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

- ⚠️ Cannot be completed from public data in TX (non-disclosure state). Add MLS or file sales.
- Conclusion: _____________________ (appraiser to complete)

- Recommended action (keep, renovate, convert, demolish, or hold): _____________________ (appraiser to complete, with the calculation shown)

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
```

## Source

```python
#!/usr/bin/env python3
"""hbu_scaffold.py — Highest-and-best-use worksheet generator (demo tool).

Geocode a U.S. residential address, pull the few public facts available
without any key or login, and write an HBU four-test worksheet in Markdown:
facts filled in, judgment fields left as marked blanks for a signing
appraiser. Standard library only; every network call has a timeout and a
try/except, so a failed lookup becomes "NOT RETRIEVED — verify manually"
and the script continues. Owner and buyer names are never touched.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from datetime import date

MISSING = "NOT RETRIEVED — verify manually"
TIMEOUT = 20  # seconds, per network call

# States commonly cited as non-disclosure: sale prices may not be public.
NON_DISCLOSURE_STATES = {"AK", "ID", "KS", "LA", "MS", "MT", "NM", "ND", "TX", "UT", "WY"}


def fetch_json(url):
    """Return parsed JSON from url, or None on any failure (never raises)."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "hbu-scaffold-demo"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception as exc:  # noqa: BLE001 - demo tool must never crash
        print(f"  [lookup failed] {exc}", file=sys.stderr)
        return None


def geocode(address):
    """U.S. Census Geocoder (public, keyless). Any unreadable field -> MISSING."""
    facts = {"matched_address": MISSING, "lat": None, "lon": None,
             "state": MISSING, "county": MISSING, "county_fips": MISSING}
    query = urllib.parse.urlencode({
        "address": address,
        "benchmark": "Public_AR_Current",
        "vintage": "Current_Current",
        "format": "json",
    })
    data = fetch_json(
        "https://geocoding.geo.census.gov/geocoder/geographies/onelineaddress?" + query)
    if not data:
        return facts
    try:
        matches = data["result"]["addressMatches"]
        if not matches:  # empty list = no match
            return facts
        m = matches[0]
        facts["matched_address"] = m.get("matchedAddress", MISSING)
        coords = m.get("coordinates", {})
        facts["lon"] = coords.get("x")  # x = longitude, y = latitude
        facts["lat"] = coords.get("y")
        geo = m.get("geographies", {})
        states = geo.get("States", [])
        if states:  # STUSAB (2-letter abbr) lives only in States
            facts["state"] = states[0].get("STUSAB", MISSING)
        counties = geo.get("Counties", [])
        if counties:
            c = counties[0]
            facts["county"] = c.get("NAME", MISSING)
            facts["county_fips"] = c.get("GEOID", MISSING)  # 5-digit state+county
    except Exception as exc:  # noqa: BLE001
        print(f"  [geocode parse failed] {exc}", file=sys.stderr)
    return facts


def flood_zone(lat, lon):
    """FEMA NFHL layer 28 (Flood Hazard Zones). Returns zone text or MISSING."""
    if lat is None or lon is None:
        return MISSING
    query = urllib.parse.urlencode({
        "geometry": f"{lon},{lat}",  # lon,lat (X,Y) order
        "geometryType": "esriGeometryPoint",
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "outFields": "FLD_ZONE,ZONE_SUBTY",
        "returnGeometry": "false",
        "f": "json",
    })
    data = fetch_json(
        "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer/28/query?" + query)
    if not data:
        return MISSING
    try:
        features = data.get("features", [])
        if not features:  # point outside any mapped polygon
            return "Area not included in published FEMA flood map (verify manually)"
        attrs = features[0].get("attributes", {})
        zone = attrs.get("FLD_ZONE")
        subty = attrs.get("ZONE_SUBTY")
        if not zone:
            return MISSING
        return f"{zone} ({subty})" if subty and subty.strip() else zone
    except Exception as exc:  # noqa: BLE001
        print(f"  [flood parse failed] {exc}", file=sys.stderr)
        return MISSING


def _four_tests(flood, nd_note):
    """The four HBU tests as one block. nd_note goes under tests 3 and 4."""
    return f"""### 1. Legally permissible
*What zoning, deed restrictions, or land-use rules control the site?*

- Zoning / permitted uses / restrictions: _____________________ (appraiser to verify)

### 2. Physically possible
*What do the site's size, shape, access, and hazards allow?*

- FEMA flood zone (pre-filled): **{flood}**
- Size / shape / access / utilities: _____________________ (appraiser to verify)

### 3. Financially feasible
*Of the legal and physical uses, which produce a positive return?*

{nd_note}- Supported conclusion: _____________________ (appraiser to supply sales/market evidence)

### 4. Maximally productive
*Of the feasible uses, which yields the highest value?*

{nd_note}- Conclusion: _____________________ (appraiser to complete)"""


def build_worksheet(facts, flood, effective_date, report_type, non_disclosure):
    coords = MISSING
    if facts["lat"] is not None and facts["lon"] is not None:
        coords = f"{facts['lat']:.6f}, {facts['lon']:.6f}"
    county = facts["county"]
    if facts["county_fips"] != MISSING and facts["county"] != MISSING:
        county = f"{facts['county']} (FIPS {facts['county_fips']})"

    nd_banner = ""
    nd_note = ""
    if non_disclosure:
        nd_banner = (
            f"\n> ⚠️ **Non-disclosure state ({facts['state']}).** Sale prices may not be "
            "publicly available. Four-test steps 3 (financially feasible) and 4 "
            "(maximally productive) cannot be completed from public data until MLS or "
            "file sales are added.\n")
        nd_note = (f"- ⚠️ Cannot be completed from public data in {facts['state']} "
                   "(non-disclosure state). Add MLS or file sales.\n")

    if report_type == "narrative":
        # A narrative HBU analyzes the site as if vacant, then as improved.
        tests_section = (
            "## Highest and best use — as if vacant\n\n"
            + _four_tests(flood, nd_note)
            + "\n\n- Ideal use / likely buyer or user: _____________________"
            + "\n\n## Highest and best use — as improved\n\n"
            + _four_tests(flood, nd_note)
            + "\n\n- Recommended action (keep, renovate, convert, demolish, or hold): "
            "_____________________ (appraiser to complete, with the calculation shown)"
        )
    else:
        tests_section = "## Four tests of highest and best use\n\n" + _four_tests(flood, nd_note)

    return f"""# Highest-and-Best-Use Worksheet

**Subject (matched):** {facts['matched_address']}
**Effective date:** {effective_date}
**Report type:** {report_type}

> **Draft — not verified.** Every entry below is an unverified draft assembled from \
public data for the signing appraiser, who must verify all facts and complete all \
judgment fields before use.
{nd_banner}
## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | {facts['matched_address']} | U.S. Census Geocoder |
| Coordinates (lat, long) | {coords} | U.S. Census Geocoder |
| State | {facts['state']} | U.S. Census Geocoder |
| County | {county} | U.S. Census Geocoder |
| FEMA flood zone | {flood} | FEMA National Flood Hazard Layer |

{tests_section}

## Conclusion — highest and best use

- As if vacant: _____________________
- As improved: _____________________

## Verification checklist

- [ ] Zoning confirmed with the governing jurisdiction
- [ ] Lot size / dimensions taken from deed or survey
- [ ] Flood zone confirmed on the FEMA Map Service Center (MSC)
- [ ] Sale data source identified (MLS, public record, or file sales)
- [ ] License and competency cover this location

---
*Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.*
"""


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Generate a highest-and-best-use four-test worksheet from public data.")
    p.add_argument("address", help='Full address, one quoted string: "123 Main St, City, ST 00000"')
    p.add_argument("--effective-date", default=date.today().isoformat(),
                   help="ISO date (default: today).")
    p.add_argument("--report-type", choices=["uad36", "narrative"], default="uad36",
                   help="Report type (default: uad36).")
    p.add_argument("--out", help="Worksheet output file path (default: stdout).")
    p.add_argument("--json", action="store_true",
                   help="Also print the raw retrieved facts as JSON to stdout "
                        "(combine with --out to keep the worksheet in its own file).")
    args = p.parse_args(argv)

    print(f"Geocoding: {args.address}", file=sys.stderr)
    facts = geocode(args.address)
    print("Querying FEMA flood zone...", file=sys.stderr)
    flood = flood_zone(facts["lat"], facts["lon"])
    non_disclosure = facts["state"] in NON_DISCLOSURE_STATES

    worksheet = build_worksheet(
        facts, flood, args.effective_date, args.report_type, non_disclosure)

    # Raw retrieved facts, for --json. No owner/buyer data is ever included.
    raw = {
        "matched_address": facts["matched_address"],
        "latitude": facts["lat"],
        "longitude": facts["lon"],
        "state": facts["state"],
        "county": facts["county"],
        "county_fips": facts["county_fips"],
        "flood_zone": flood,
        "effective_date": args.effective_date,
        "report_type": args.report_type,
        "non_disclosure_state": non_disclosure,
        "sources": {
            "geocode": "U.S. Census Geocoder (onelineaddress)",
            "flood_zone": "FEMA National Flood Hazard Layer (NFHL) layer 28",
        },
    }
    facts_json = json.dumps(raw, indent=2, ensure_ascii=False)

    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(worksheet)
            print(f"Wrote worksheet to {args.out}", file=sys.stderr)
        except OSError as exc:
            print(f"Could not write {args.out}: {exc}", file=sys.stderr)
            sys.exit(1)
        if args.json:
            print(facts_json)  # worksheet is in the file; stdout is free for JSON
    else:
        print(worksheet)
        if args.json:
            print("\n" + facts_json)


if __name__ == "__main__":
    main()
```
