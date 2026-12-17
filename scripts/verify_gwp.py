import json
import os
import sys

DATA_PATH = r"d:\Projects\ghg-inventory-system\gwp-toolbox\src\data\gwp_master.json"
CIT_PATH = r"d:\Projects\ghg-inventory-system\gwp-toolbox\src\data\citations.json"

with open(DATA_PATH, encoding="utf-8") as f:
    master = json.load(f)
with open(CIT_PATH, encoding="utf-8") as f:
    citations = {c["citation_id"]: c for c in json.load(f)}

by_id = {r["id"]: r for r in master}

TESTS = [
    (
        "1. CO2",
        "co2",
        {"ar4": 1, "ar5": 1, "moenv_113": 1, "ar6_wgi": 1, "ar6_wgiii_t9": 1, "ar6_errata_2025": 1},
    ),
    (
        "2. CH4 (non-fossil / biogenic)",
        "ch4_non_fossil",
        {"ar4": 25, "ar5": 28, "moenv_113": 28, "ar6_wgi": 27.0, "ar6_wgiii_t9": 27.0, "ar6_errata_2025": 25.3},
    ),
    (
        "3. CH4 (fossil - fugitive/process)",
        "ch4_fossil_fugitive",
        {"ar4": "not_in_source", "ar5": 30, "moenv_113": 30, "ar6_wgi": 29.8, "ar6_wgiii_t9": 29.8, "ar6_errata_2025": 28.1},
    ),
    (
        "4. CH4 (fossil - combustion)",
        "ch4_fossil_combustion",
        {"ar6_wgiii_t9": 27.0},
    ),
    (
        "5. CH4 (Table 7.SM.7 unadjusted)",
        "ch4_sm_unadjusted",
        {"ar6_wgi": 27.9, "ar6_errata_2025": 26.2},
    ),
    (
        "6. N2O",
        "n2o",
        {"ar4": 298, "ar5": 265, "moenv_113": 265, "ar6_wgi": 273, "ar6_wgiii_t9": 273, "ar6_errata_2025": 267},
    ),
    (
        "7. HFC-32",
        "hfc32",
        {"ar4": 675, "ar5": 677, "moenv_113": 677, "ar6_wgi": 771, "ar6_wgiii_t9": 770, "ar6_errata_2025": 743},
    ),
    (
        "8. HFC-134a",
        "hfc134a",
        {"ar4": 1430, "ar5": 1300, "moenv_113": 1300, "ar6_wgi": 1530, "ar6_wgiii_t9": 1526, "ar6_errata_2025": 1470},
    ),
    (
        "9. HFC-125",
        "hfc125",
        {"ar4": 3500, "ar5": 3170, "moenv_113": 3170, "ar6_wgi": 3740, "ar6_wgiii_t9": 3744, "ar6_errata_2025": 3610},
    ),
    (
        "10. HFC-1234yf / HFO-1234yf",
        "hfo_1234yf",
        {"moenv_113": "<1", "moenv_status": "qualitative_lt1", "ar6_errata_2025": 0.483},
    ),
    (
        "11. PFC-14 (CF4)",
        "pfc_14",
        {"ar4": 7390, "ar5": 6630, "moenv_113": 6630, "ar6_wgi": 7380, "ar6_wgiii_t9": 7379, "ar6_errata_2025": 7110},
    ),
    (
        "12. SF6",
        "sf6",
        {"ar4": 22800, "ar5": 23500, "moenv_113": 23500, "ar6_wgi": 24300, "ar6_wgiii_t9": 25184, "ar6_errata_2025": 23500},
    ),
]

all_pass = True
print("=== GWP Master Golden Tests (12 Cases) ===")
for label, gid, expected in TESTS:
    rec = by_id.get(gid)
    if not rec:
        print(f"[FAIL] {label}: id '{gid}' not found in gwp_master.json")
        all_pass = False
        continue
    mismatches = []
    for k, exp in expected.items():
        if k == "moenv_status":
            actual = rec["moenv_113"]["status"]
        else:
            actual = rec[k]["value"]
        if actual != exp:
            mismatches.append(f"{k}: expected={exp}, actual={actual}")
    if mismatches:
        print(f"[FAIL] {label}: " + "; ".join(mismatches))
        all_pass = False
    else:
        vals = ", ".join(f"{k}={rec['moenv_113']['status'] if k=='moenv_status' else rec[k]['value']}" for k in expected)
        print(f"[PASS] {label} ({vals})")

# Citation integrity check
bad_cits = []
for rec in master:
    for col in ("ar4", "ar5", "moenv_113", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        cid = rec[col].get("citation_id")
        if cid is not None and cid not in citations:
            bad_cits.append((rec["id"], col, cid))
if bad_cits:
    print(f"\n[FAIL] Citation integrity check: {len(bad_cits)} unknown citation_ids")
    all_pass = False
else:
    print(f"\n[PASS] Citation integrity check: all citation_ids across {len(master)} records valid.")

# MOENV Service V3 代碼表(參考) 297/297 full coverage check
import zipfile, xml.etree.ElementTree as ET
ods_path = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp\溫室氣體排放量清冊表單(範例)_服務業V3.ods"
with zipfile.ZipFile(ods_path) as z:
    root = ET.fromstring(z.read("content.xml"))
ns = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
ods_codes = set()
for sheet in root.findall(".//table:table", ns):
    if sheet.attrib.get(f"{{{ns['table']}}}name") == "代碼表(參考)":
        for r_idx, row in enumerate(sheet.findall("table:table-row", ns), 1):
            if r_idx == 1:
                continue
            cells = []
            for cell in row.findall("table:table-cell", ns):
                rep = int(cell.attrib.get(f"{{{ns['table']}}}number-columns-repeated", "1"))
                val = "\n".join("".join(p.itertext()) for p in cell.findall("text:p", ns)).strip()
                if rep > 100 and val == "":
                    continue
                cells.extend([val] * rep)
            if len(cells) > 39 and cells[37]:
                ods_codes.add(cells[37])

master_codes = set()
for rec in master:
    if rec.get("moenv_platform"):
        master_codes.add(rec["moenv_platform"]["code"])
    for extra in rec.get("moenv_platform_extra", []):
        master_codes.add(extra["code"])

missing_codes = ods_codes - master_codes
if missing_codes:
    print(f"[FAIL] MOENV 代碼表(參考) 297 coverage: missing {len(missing_codes)} codes: {sorted(missing_codes)[:10]}")
    all_pass = False
else:
    print(f"[PASS] MOENV 代碼表(參考) coverage: {len(ods_codes)}/{len(ods_codes)} (100%) codes present in gwp_master.json.")

sys.exit(0 if all_pass else 1)
