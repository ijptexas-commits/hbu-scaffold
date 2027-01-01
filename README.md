# hbu-scaffold

A lightweight highest-and-best-use (HBU) worksheet generator for U.S. residential property.
Standalone demo tool — standard library only, no API keys, no logins.

Given a property address, `hbu_scaffold.py` geocodes it, retrieves the few public facts
available without a key (matched address, coordinates, state, county/FIPS, FEMA flood zone),
and writes an HBU four-test worksheet in Markdown. Retrieved facts are filled in; every
judgment field is left as a clearly marked blank for a signing appraiser.

> Independent demo tool. Not legal, appraisal, or compliance advice. Verify all data before use.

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

# Also emit the raw retrieved facts as JSON.
# With --out, the worksheet goes to the file and stdout is pure JSON:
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

Progress messages go to stderr, so piping stdout to a `.md` file yields clean Markdown.

### Example run

```console
$ python hbu_scaffold.py "123 Main St, Canton, TX 75103"
Geocoding: 123 Main St, Canton, TX 75103
Querying FEMA flood zone...
# Highest-and-Best-Use Worksheet

**Subject (matched):** 123 N MAIN ST, CANTON, TX, 75103
**Effective date:** 2027-01-01
**Report type:** uad36

> **Draft — not verified.** Every entry below is an unverified draft assembled from public data for the signing appraiser, who must verify all facts and complete all judgment fields before use.

> ⚠️ **Non-disclosure state (TX).** Sale prices may not be publicly available. ...

## Retrieved facts

| Fact | Value | Source |
| --- | --- | --- |
| Matched address | 123 N MAIN ST, CANTON, TX, 75103 | U.S. Census Geocoder |
| Coordinates (lat, long) | 32.556559, -95.862026 | U.S. Census Geocoder |
| State | TX | U.S. Census Geocoder |
| County | Van Zandt County (FIPS 48467) | U.S. Census Geocoder |
| FEMA flood zone | X (AREA OF MINIMAL FLOOD HAZARD) | FEMA National Flood Hazard Layer |

... (four tests, conclusion, verification checklist, and footer follow)
```

The first two lines go to stderr; the worksheet itself goes to stdout. See
[`hbu_scaffold.md`](hbu_scaffold.md) for the full output of this and other cases.

The `--report-type` flag changes the worksheet body. `uad36` (the default) gives a
single four-test block. `narrative` analyzes the site **as if vacant** and then **as
improved**, running all four tests under each:

```console
$ python hbu_scaffold.py "123 Main St, Canton, TX 75103" --report-type narrative
...
## Highest and best use — as if vacant

### 1. Legally permissible
...
### 4. Maximally productive
...
- Ideal use / likely buyer or user: _____________________

## Highest and best use — as improved

### 1. Legally permissible
...
- Recommended action (keep, renovate, convert, demolish, or hold): _____________________ (appraiser to complete, with the calculation shown)
```

The FEMA flood zone is pre-filled in the physical-possibility test of both sections, and
in a non-disclosure state the feasibility tests carry the same flag in both sections.

Rendered, a narrative worksheet looks like this:

![Narrative report rendered as Markdown, showing the "as if vacant" and "as improved" sections](docs/narrative-example.png)

## Data sources

1. **U.S. Census Geocoder** (`onelineaddress`, public/keyless) — matched address, lat/long,
   state abbreviation, county name and FIPS.
2. **FEMA National Flood Hazard Layer** (NFHL ArcGIS REST, layer 28) — flood zone at the point.

Every network call has a timeout and a try/except. On any failure the affected field is set
to `NOT RETRIEVED — verify manually` and the script continues; it never crashes on a failed
or slow lookup, and it exits `0`. Owner and buyer names are never fetched, stored, or printed.

**Non-disclosure states** (AK, ID, KS, LA, MS, MT, NM, ND, TX, UT, WY) trigger a flag noting
that sale prices may not be public and that four-test steps 3 and 4 cannot be completed from
public data until MLS or file sales are added.

## Sample output

See [`hbu_scaffold.md`](hbu_scaffold.md) for worked examples: a Texas address (non-disclosure
flag), a Washington, DC address (no flag), a failed-lookup run (all fields show
`NOT RETRIEVED`), and an address outside any mapped FEMA flood zone — each with both the
Markdown worksheet and the matching `--json` output.

## License

[MIT](LICENSE).
