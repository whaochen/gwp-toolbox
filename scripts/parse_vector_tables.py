import os
import json
import re
import pymupdf

REF_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp"
OUT_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\data\audit"

# --- 1. Parse GHG Protocol 2024 (GWP值-2024年8月.pdf) ---
doc_ghgp = pymupdf.open(os.path.join(REF_DIR, "GWP值-2024年8月.pdf"))
ghgp_p1 = doc_ghgp[0].get_text("text")
ghgp_rows = []
for pno in range(2, len(doc_ghgp) + 1):
    page = doc_ghgp[pno - 1]
    tabs = page.find_tables()
    for t in tabs:
        for r in t.extract():
            ghgp_rows.append({"page": pno, "cells": [c.replace("\n", " ").strip() if c else "" for c in r]})

with open(os.path.join(OUT_DIR, "parsed_ghgp_2024.json"), "w", encoding="utf-8") as f:
    json.dump({"p1_text": ghgp_p1, "rows": ghgp_rows}, f, ensure_ascii=False, indent=2)
print(f"GHGP 2024: {len(ghgp_rows)} raw table rows across pages 2-{len(doc_ghgp)}")
for r in ghgp_rows[:12]:
    print(" ", r)

# --- 2. Parse IPCC AR6 WGI SM Table 7.SM.7 (p.16-27) ---
doc_sm = pymupdf.open(os.path.join(REF_DIR, "IPCC_AR6_WGI_Chapter07_SM(GWP 16頁).pdf"))
sm_rows = []
for pno in range(16, 28):
    page = doc_sm[pno - 1]
    tabs = page.find_tables()
    if tabs and len(tabs.tables) > 0:
        for t in tabs:
            for r in t.extract():
                sm_rows.append({"page": pno, "cells": [c.replace("\n", " ").strip() if c else "" for c in r]})
    else:
        print(f"  SM p.{pno}: no tables detected by find_tables()")

with open(os.path.join(OUT_DIR, "parsed_ar6_wgi_sm.json"), "w", encoding="utf-8") as f:
    json.dump(sm_rows, f, ensure_ascii=False, indent=2)
print(f"AR6 WGI SM Table 7.SM.7: {len(sm_rows)} raw table rows")
for r in sm_rows[:8]:
    print(" ", r)

# Check SF6 in both GHGP and AR6 WGI SM
print("\n--- SF6 check in GHGP ---")
for r in ghgp_rows:
    if any("SF6" in c or "Sulfur hexafluoride" in c or "Sulphur hexafluoride" in c for c in r["cells"]):
        print(" ", r)

print("\n--- SF6 check in AR6 WGI SM ---")
for r in sm_rows:
    if any("SF6" in c or "Sulfur hexafluoride" in c or "Sulphur hexafluoride" in c for c in r["cells"]):
        print(" ", r)

# --- 3. Parse IPCC AR6 WGIII Annex II Table 9 (p.11) ---
doc_wg3 = pymupdf.open(os.path.join(REF_DIR, "IPCC_AR6_WGIII_Annex-II(第11頁).pdf"))
p11 = doc_wg3[10]
wg3_t9_rows = []
for t in p11.find_tables():
    for r in t.extract():
        wg3_t9_rows.append([c.replace("\n", " ").strip() if c else "" for c in r])
with open(os.path.join(OUT_DIR, "parsed_wg3_table9.json"), "w", encoding="utf-8") as f:
    json.dump(wg3_t9_rows, f, ensure_ascii=False, indent=2)
print(f"\nWGIII Annex II Table 9: {len(wg3_t9_rows)} rows")
for r in wg3_t9_rows:
    print(" ", r)
