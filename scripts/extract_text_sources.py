import os
import json
import zipfile
import xml.etree.ElementTree as ET
import pymupdf
from PIL import Image
import io

REF_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp"
OUT_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\data\audit"
IMG_DIR = os.path.join(OUT_DIR, "errata_pages")
os.makedirs(IMG_DIR, exist_ok=True)

def read_ods_sheet(ods_path, sheet_name):
    with zipfile.ZipFile(ods_path) as z:
        xml_data = z.read("content.xml")
    root = ET.fromstring(xml_data)
    ns = {
        "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
        "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
        "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    }
    for sheet in root.findall(".//table:table", ns):
        if sheet.attrib.get(f"{{{ns['table']}}}name") == sheet_name:
            rows_out = []
            for row in sheet.findall("table:table-row", ns):
                rep_row = int(row.attrib.get(f"{{{ns['table']}}}number-rows-repeated", "1"))
                cells_out = []
                for cell in row.findall("table:table-cell", ns):
                    rep_col = int(cell.attrib.get(f"{{{ns['table']}}}number-columns-repeated", "1"))
                    texts = ["".join(p.itertext()) for p in cell.findall("text:p", ns)]
                    val = "\n".join(texts).strip()
                    if rep_col > 20 and val == "":
                        continue
                    cells_out.extend([val] * rep_col)
                while cells_out and cells_out[-1] == "":
                    cells_out.pop()
                if rep_row > 20 and not cells_out:
                    continue
                for _ in range(rep_row):
                    rows_out.append(cells_out)
            return rows_out
    return []

# 1. MOENV 113 附表四
moenv_rows = read_ods_sheet(os.path.join(REF_DIR, "113年2月5日公告溫室氣體排放係數.ods"), "附表四")
with open(os.path.join(OUT_DIR, "raw_moenv_113.json"), "w", encoding="utf-8") as f:
    json.dump(moenv_rows, f, ensure_ascii=False, indent=2)
print(f"MOENV 113 附表四: {len(moenv_rows)} rows")
for i, r in enumerate(moenv_rows[:5], 1):
    print(f"  R{i}: {r}")
print("  ...")
for i, r in enumerate(moenv_rows[-6:], len(moenv_rows)-5):
    print(f"  R{i}: {r}")

# 2. MOENV 代碼檔 V2 -> 附表十
code_rows = read_ods_sheet(os.path.join(REF_DIR, "溫室氣體盤查作業相關代碼檔V2.ods"), "代碼表")
gwp_code_rows = []
in_t10 = False
for i, r in enumerate(code_rows):
    joined = " ".join(r)
    if "附表十" in joined or ("GWP" in joined and "附表" in joined):
        in_t10 = True
    elif in_t10 and "附表十一" in joined:
        break
    if in_t10:
        gwp_code_rows.append((i + 1, r))
with open(os.path.join(OUT_DIR, "raw_moenv_codes_t10.json"), "w", encoding="utf-8") as f:
    json.dump(gwp_code_rows, f, ensure_ascii=False, indent=2)
print(f"MOENV 代碼表 附表十: {len(gwp_code_rows)} rows")
for idx, r in gwp_code_rows[:5]:
    print(f"  R{idx}: {r}")

# 3. CCA Glossary p.7 & p.14
doc_cca = pymupdf.open(os.path.join(REF_DIR, "氣候變遷專有名詞手冊.pdf"))
cca_txt = {
    "p7": doc_cca[6].get_text("text"),
    "p14": doc_cca[13].get_text("text"),
}
with open(os.path.join(OUT_DIR, "raw_cca_glossary.json"), "w", encoding="utf-8") as f:
    json.dump(cca_txt, f, ensure_ascii=False, indent=2)
print("CCA Glossary extracted.")

# 4. Errata p.3 & p.4 text + p.5-14 images
doc_err = pymupdf.open(os.path.join(REF_DIR, "IPCC_AR6_WGI_Errata.pdf"))
err_txt = {
    "p3": doc_err[2].get_text("text"),
    "p4": doc_err[3].get_text("text"),
}
with open(os.path.join(OUT_DIR, "raw_errata_p3_p4.json"), "w", encoding="utf-8") as f:
    json.dump(err_txt, f, ensure_ascii=False, indent=2)
print("Errata p.3-p.4 extracted.")

for pno in range(5, 15):
    page = doc_err[pno - 1]
    imgs = page.get_images(full=True)
    if imgs:
        xref = imgs[0][0]
        base = doc_err.extract_image(xref)
        img = Image.open(io.BytesIO(base["image"]))
        if img.mode != "RGB":
            img = img.convert("RGB")
        print(f"Errata p.{pno} raw image size: {img.size}, ext={base['ext']}")
        img.save(os.path.join(IMG_DIR, f"errata_p{pno:02d}_raw.png"))

# 5. WGIII Annex II p.1, 10, 11, 13-16
doc_wg3 = pymupdf.open(os.path.join(REF_DIR, "IPCC_AR6_WGIII_Annex-II(第11頁).pdf"))
wg3_txt = {f"p{p}": doc_wg3[p - 1].get_text("text") for p in [1, 10, 11, 13, 14, 15, 16]}
with open(os.path.join(OUT_DIR, "raw_wg3_annex2.json"), "w", encoding="utf-8") as f:
    json.dump(wg3_txt, f, ensure_ascii=False, indent=2)
print("WGIII Annex II extracted.")
