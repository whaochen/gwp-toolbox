import os
import zipfile
import xml.etree.ElementTree as ET
import pymupdf

REF_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp"

def inspect_ods(filename):
    path = os.path.join(REF_DIR, filename)
    print(f"=== ODS: {filename} ===")
    with zipfile.ZipFile(path) as z:
        xml_data = z.read("content.xml")
    root = ET.fromstring(xml_data)
    ns = {
        "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
        "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    }
    for sheet in root.findall(".//table:table", ns):
        name = sheet.attrib.get(f"{{{ns['table']}}}name")
        rows = sheet.findall("table:table-row", ns)
        print(f"  Sheet: {name} ({len(rows)} xml rows)")

def inspect_pdf(filename, pages_to_check):
    path = os.path.join(REF_DIR, filename)
    doc = pymupdf.open(path)
    print(f"=== PDF: {filename} ({len(doc)} pages) ===")
    for pno in pages_to_check:
        if 1 <= pno <= len(doc):
            page = doc[pno - 1]
            txt = page.get_text("text")
            imgs = page.get_images()
            print(f"  p.{pno}: rotation={page.rotation}, rect={page.rect}, text_len={len(txt)}, images={len(imgs)}")
            preview = txt[:300].replace("\n", " | ")
            print(f"    preview: {preview}")

inspect_ods("113年2月5日公告溫室氣體排放係數.ods")
inspect_ods("溫室氣體盤查作業相關代碼檔V2.ods")
inspect_pdf("氣候變遷專有名詞手冊.pdf", [7, 14])
inspect_pdf("GWP值-2024年8月.pdf", [1, 2, 3])
inspect_pdf("IPCC_AR6_WGI_Chapter07_SM(GWP 16頁).pdf", [3, 4, 15, 16, 17, 27])
inspect_pdf("IPCC_AR6_WGI_Errata.pdf", [1, 3, 4, 5, 9, 14])
inspect_pdf("IPCC_AR6_WGIII_Annex-II(第11頁).pdf", [1, 10, 11, 13, 14])
