import json, os, re, zipfile, xml.etree.ElementTree as ET
import pymupdf

BASE_JSON = r"d:\Projects\ghg-inventory-system\gwp-toolbox\audit\baseline\gwp_master_baseline.json"
REF_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp"

with open(BASE_JSON, encoding="utf-8") as f:
    base = json.load(f)

print(f"=== 1. Baseline GWP type/misalignment scan ({len(base)} records) ===")
bad_cells = []
for r in base:
    for col in ("ar4", "ar5", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        v = r[col]["value"]
        if v == "not_in_source" or isinstance(v, (int, float)):
            continue
        if isinstance(v, str) and re.match(r"^[<>]\s*\d+(\.\d+)?$", v.replace(",", "")):
            continue
        bad_cells.append((r["id"], r["name_en"], col, v))
print(f"Total non-numeric/corrupted GWP cells in baseline: {len(bad_cells)}")
for b in bad_cells[:30]:
    print(" ", b)
if len(bad_cells) > 30:
    print(f"  ... and {len(bad_cells) - 30} more")

print("\n=== 2. Check misclassified items in 混合冷媒（環境部代碼表） ===")
for r in base:
    if r["category"] == "混合冷媒（環境部代碼表）":
        if not re.match(r"^R-?\d", r["name_en"], re.I):
            print("  NON-R BLEND:", r["id"], r["name_en"], "|", r["formula"], "|", r.get("moenv_platform"))

print("\n=== 3. Check R-406A, R-506, R507/R-507A, R-600A in MOENV Service V3 ODS raw cells ===")
ods = os.path.join(REF_DIR, "溫室氣體排放量清冊表單(範例)_服務業V3.ods")
with zipfile.ZipFile(ods) as z:
    root = ET.fromstring(z.read("content.xml"))
ns = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
for sheet in root.findall(".//table:table", ns):
    if sheet.attrib.get(f"{{{ns['table']}}}name") == "代碼表(參考)":
        for r_idx, row in enumerate(sheet.findall("table:table-row", ns), 1):
            cells = []
            for cell in row.findall("table:table-cell", ns):
                rep = int(cell.attrib.get(f"{{{ns['table']}}}number-columns-repeated", "1"))
                val = "\n".join("".join(p.itertext()) for p in cell.findall("text:p", ns)).strip()
                if rep > 100 and val == "": continue
                cells.extend([val] * rep)
            if len(cells) > 39 and cells[37]:
                desc = cells[38]
                if any(k in desc for k in ("406A", "506", "507", "600A", "PFPMIE", "chloro-2-fluoro")):
                    print(f"  R{r_idx}: AL={cells[37]} | AM={desc} | AN={cells[39]} | AO={cells[40] if len(cells)>40 else ''}")

print("\n=== 4. Check 氣候變遷專有名詞手冊.pdf cover & copyright page ===")
doc_cca = pymupdf.open(os.path.join(REF_DIR, "氣候變遷專有名詞手冊.pdf"))
print("  Total pages:", len(doc_cca))
for pno in [1, 2, len(doc_cca)-1, len(doc_cca)]:
    txt = doc_cca[pno-1].get_text("text").strip().replace("\n", " | ")
    print(f"  p.{pno}: {txt[:300]}")

print("\n=== 5. Check WGIII Annex II Sec A.II.9.2 (p.13) exact text ===")
doc_wg3 = pymupdf.open(os.path.join(REF_DIR, "IPCC_AR6_WGIII_Annex-II(第11頁).pdf"))
p13 = doc_wg3[12].get_text("text")
idx = p13.find("A.II.9.2")
print(p13[idx:idx+2500] if idx >= 0 else p13[:2000])
