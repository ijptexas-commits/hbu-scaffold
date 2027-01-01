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
