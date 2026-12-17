import os
import re
import csv
import json
import zipfile
import xml.etree.ElementTree as ET
from decimal import Decimal, ROUND_HALF_UP

ROOT = r"d:\Projects\ghg-inventory-system\gwp-toolbox"
REF_DIR = os.path.join(ROOT, "refs", "gwp")
AUDIT_DATA_DIR = os.path.join(ROOT, "data", "audit")
AUDIT_OUT_DIR = os.path.join(ROOT, "audit")
DATA_DIR = os.path.join(ROOT, "src", "data")
os.makedirs(AUDIT_OUT_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# Sync citations.json from audit/SOURCE_REGISTER.json
with open(os.path.join(AUDIT_OUT_DIR, "SOURCE_REGISTER.json"), encoding="utf-8") as f:
    src_reg = json.load(f)

citations_public = []
for s in src_reg:
    citations_public.append({
        "citation_id": s["source_id"],
        "title": s["title"],
        "publisher": s["publisher_as_published"],
        "current_custodian": s["current_custodian"],
        "version_date": s["publication_date"] or s["edition"] or "詳見來源說明",
        "applicable_period": s["applicable_period"],
        "locator": s["locator"],
        "official_url": s["landing_url"],
        "direct_file_url": s["direct_file_url"],
        "local_file": os.path.basename(s["local_file"]) if s["local_file"] else None,
        "sha256": s["sha256"],
        "verification_status": s["verification_status"],
        "verification_notes": s["verification_notes"],
    })
with open(os.path.join(DATA_DIR, "citations.json"), "w", encoding="utf-8") as f:
    json.dump(citations_public, f, ensure_ascii=False, indent=2)

# Load raw parsed datasets
with open(os.path.join(AUDIT_DATA_DIR, "raw_moenv_113.json"), encoding="utf-8") as f:
    moenv_raw = json.load(f)
with open(os.path.join(AUDIT_DATA_DIR, "parsed_ghgp_2024_clean.json"), encoding="utf-8") as f:
    ghgp_clean = json.load(f)
with open(os.path.join(AUDIT_DATA_DIR, "parsed_ar6_wgi_sm.json"), encoding="utf-8") as f:
    sm_raw = json.load(f)
with open(os.path.join(AUDIT_DATA_DIR, "parsed_wg3_table9.json"), encoding="utf-8") as f:
    wg3_raw = json.load(f)
with open(os.path.join(AUDIT_DATA_DIR, "errata_table_7_sm_7.json"), encoding="utf-8") as f:
    errata_sm = json.load(f)

def parse_service_v3_codebook(ods_path):
    entries = []
    with zipfile.ZipFile(ods_path) as z:
        root = ET.fromstring(z.read("content.xml"))
    ns = {
        "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
        "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    }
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
                    entries.append({
                        "row": r_idx,
                        "code": cells[37],
                        "desc": cells[38] if len(cells) > 38 else "",
                        "an_gwp": cells[39] if len(cells) > 39 else "",
                        "ao_note": cells[40] if len(cells) > 40 else "",
                    })
    return entries

svc_v3_entries = parse_service_v3_codebook(os.path.join(REF_DIR, "溫室氣體排放量清冊表單(範例)_服務業V3.ods"))

def parse_num(val):
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.upper() in ("N/A", "NA", "-", "—", ""):
        return None
    s_clean = s.replace(",", "").replace(" ", "")
    if re.match(r"^[<>]\d+(\.\d+)?$", s_clean):
        return s_clean
    try:
        f = float(s_clean)
        return int(f) if f.is_integer() and "." not in s_clean else f
    except ValueError:
        return s

def norm_key(name):
    s = name.lower().strip()
    s = re.sub(r"\s+[a-c]$", "", s)
    s = re.sub(r"註\d+", "", s)
    s = s.replace("sulphur", "sulfur")
    s = s.replace("’", "'").replace("–", "-").replace("—", "-")
    s = re.sub(r"[\s\-_,;()\[\]]+", "", s)
    return s

def make_obs(value, citation_id, note, value_kind="scientific_source_value", availability_status=None, calculation_eligible=None, comparator=None):
    if value == "not_in_source" or value is None:
        return {
            "value": "not_in_source",
            "comparator": None,
            "value_kind": value_kind,
            "availability_status": availability_status or "not_in_source",
            "calculation_eligible": False,
            "citation_id": citation_id,
            "note": note,
        }
    comp = comparator
    if isinstance(value, str) and value.startswith(("<", ">")):
        comp = value[0]
    elig = calculation_eligible
    if elig is None:
        elig = isinstance(value, (int, float))
    return {
        "value": value,
        "comparator": comp,
        "value_kind": value_kind,
        "availability_status": availability_status or "verified",
        "calculation_eligible": elig,
        "citation_id": citation_id,
        "note": note,
    }

# --- 1. Parse MOENV 113 Appendix 4 ---
moenv_gases = []
moenv_cat = "主要溫室氣體"
for i, r in enumerate(moenv_raw[2:], start=3):
    if not r or r[0].startswith("註"):
        continue
    if len(r) == 1 or (len(r) >= 2 and r[1] == ""):
        moenv_cat = r[0]
        continue
    if len(r) >= 3:
        raw_name = r[0].strip()
        formula = r[1].strip()
        gwp_raw = r[2].strip()
        m = re.match(r"^(.*)（([^（）]+)）(.*)$", raw_name)
        zh_name = m.group(1).strip() if m else raw_name
        en_name = m.group(2).strip() if m else raw_name
        note_tag = m.group(3).strip() if m else ""
        status = "qualitative_lt1" if gwp_raw == "<1" else "listed"
        moenv_gases.append({
            "row": i, "raw_name": raw_name, "zh_name": zh_name, "en_name": en_name,
            "note_tag": note_tag, "formula": formula, "gwp_raw": gwp_raw,
            "gwp_val": "<1" if gwp_raw == "<1" else parse_num(gwp_raw),
            "status": status, "moenv_cat": moenv_cat,
        })

# --- 2. Parse AR6 WGI SM Table 7.SM.7 ---
sm_gases = []
sm_cat = "Major Greenhouse Gases"
for r in sm_raw:
    c = r["cells"]
    if not c or len(c) < 10 or (c[0] == "Name" and c[1] == "Formula"):
        continue
    if c[1] == "" and c[2] == "" and c[7] == "":
        sm_cat = c[0]
        continue
    sm_gases.append({
        "page": r["page"], "category": sm_cat, "name": c[0].strip(), "formula": c[1].strip(),
        "lifetime": parse_num(c[2]), "re": c[3].strip(),
        "gwp20": parse_num(c[5]), "gwp100": parse_num(c[7]), "gwp500": parse_num(c[9]),
    })

# --- 3. Parse AR6 WGIII Table 9 ---
wg3_map = {}
for r in wg3_raw[1:]:
    if len(r) < 3:
        continue
    g_raw = r[0].strip()
    g_clean = g_raw
    if g_raw == "CO 2": g_clean = "CO2"
    elif g_raw == "NO 2": g_clean = "N2O"
    elif "biogenic" in g_raw: g_clean = "CH4 (biogenic)"
    elif "combustion" in g_raw: g_clean = "CH4 (fossil - combustion)"
    elif "fugitive" in g_raw: g_clean = "CH4 (fossil - fugitive and process)"
    wg3_map[g_clean] = {"name": g_clean, "gwp100": parse_num(r[1]), "lifetime": parse_num(r[2])}

def map_category(name, formula, raw_cat=""):
    n = name.upper()
    rc = raw_cat.lower()
    if n in ("CARBON DIOXIDE", "CO2", "N2O", "NITROUS OXIDE") or "METHANE" in n or n.startswith("CH4"):
        return "主要溫室氣體"
    if n in ("SF6", "SULFUR HEXAFLUORIDE", "SULPHUR HEXAFLUORIDE", "NF3", "NITROGEN TRIFLUORIDE", "SF5CF3", "SO2F2") or "TRIFLUORIDE" in n or "HEXAFLUORIDE" in n or "SULFURYL" in n:
        return "NF3 / SF6 與含硫氟化物"
    if n.startswith("HFO") or "HCFO" in n or "1234" in n or "1225" in n or "1336" in n or "1243" in n or "1345" in n or "1123" in n or "1132" in n or "1141" in n:
        return "HFOs (不飽和氫氟碳化物)"
    if n.startswith("HFC"):
        return "HFCs (氫氟碳化物)"
    if n.startswith("PFC") or n in ("CF4", "C2F6", "C3F8", "C4F10", "C5F12", "C6F14", "C7F16", "C-C4F8", "OCTAFLUORO-1-BUTENE", "OCTAFLUORO-2-BUENE", "OCTAFLUOROCYCLOPENTENE", "HEXAFLUOROCYCLOBUTENE") or "PERFLUORO" in n or "OCTADECAFLUORO" in n or "HEXAFLUOROBUTA" in n:
        return "PFCs (全氟碳化物)"
    if n.startswith("CFC") or n.startswith("HCFC") or n.startswith("HALON") or "CHLORO" in rc or "BROMO" in rc:
        return "CFCs / HCFCs / Halons"
    if n.startswith("HFE") or n.startswith("HCFE") or n.startswith("HG") or n.startswith("PFPMIE") or "ETHER" in rc or "ALCOHOL" in rc:
        return "HFEs 與含氟醚/醇類"
    return "其他溫室氣體"

ALIAS_TO_CANON = {
    "carbondioxide": "co2", "co2": "co2",
    "nitrousoxide": "n2o", "n2o": "n2o", "氧化亞氮": "n2o",
    "nitrogentrifluoride": "nf3", "nf3": "nf3",
    "sulfurhexafluoride": "sf6", "sulphurhexafluoride": "sf6", "sf6": "sf6",
    "pfc14": "pfc_14", "cf4": "pfc_14", "carbontetrafluoride": "pfc_14",
    "pfc116": "pfc_116", "c2f6": "pfc_116", "hexafluoroethane": "pfc_116",
    "pfc218": "pfc_218", "c3f8": "pfc_218", "octafluoropropane": "pfc_218",
    "pfc3110": "pfc_31_10", "c4f10": "pfc_31_10",
    "pfc4112": "pfc_41_12", "c5f12": "pfc_41_12",
    "pfc5114": "pfc_51_14", "c6f14": "pfc_51_14",
    "pfc6116": "pfc_61_16", "c7f16": "pfc_61_16",
    "pfc7118": "pfc_71_18", "c8f18": "pfc_71_18",
    "pfc9118": "pfc_91_18", "c10f18": "pfc_91_18",
    "pfcc318": "pfc_c_318", "pfc318": "pfc_c_318", "pfcc318pfc318": "pfc_c_318",
    "cc4f8": "pfc_c_318", "perfluorocyclobutane": "pfc_c_318",
    "perfluorocyclopentene": "octafluorocyclopentene",
    "octafluorocyclopenteneperfluorocyclopentene": "octafluorocyclopentene",
    "perfluorodecalintrans": "112233444a556677888aoctadecafluoronaphthalenee",
    "112233444a556677888aoctadecafluoronaphthaleneperfluorodecalintrans": "112233444a556677888aoctadecafluoronaphthalenee",
    "112233444a556677888aoctadecafluoronaphthaleneperfluorodecalincis": "112233444a556677888aoctadecafluoronaphthalenez",
    "zhfc1336": "hfo1336mzzz",
    "hfc4310mee": "hfc_43_10mee",
    "hfc1234yf": "hfo_1234yf", "hfo1234yf": "hfo_1234yf",
    "hfc1234zee": "hfo_1234ze_e", "ehfc1234ze": "hfo_1234ze_e", "hfo1234zee": "hfo_1234ze_e",
    "hfc1234zez": "hfo_1234ze_z", "zhfc1234ze": "hfo_1234ze_z", "hfo1234zez": "hfo_1234ze_z",
    "hfc1225yez": "hfo_1225ye_z", "zhfc1225ye": "hfo_1225ye_z", "hfo1225yez": "hfo_1225ye_z",
    "hfc1225yee": "hfo_1225ye_e", "ehfc1225ye": "hfo_1225ye_e", "hfo1225yee": "hfo_1225ye_e",
    "hfc1243zf": "hfo_1243zf", "hfo1243zf": "hfo_1243zf",
    "hfc1345zfc": "hfo_1345zfc", "hfo1345zfc": "hfo_1345zfc",
    "hfc1132a": "hfo_1132a", "hfo1132a": "hfo_1132a",
    "hfc1141": "hfo_1141", "hfo1141": "hfo_1141",
    "perfluorobuta13diene": "112344hexafluorobuta13diene", "c4f6": "112344hexafluorobuta13diene",
    "112344hexafluorobuta13diene": "112344hexafluorobuta13diene",
    "perfluorobut1ene": "octafluoro1butene", "octafluoro1butene": "octafluoro1butene",
    "perfluorobut2ene": "octafluoro2butene", "octafluoro2buene": "octafluoro2butene", "octafluoro2butene": "octafluoro2butene",
    "pfc1114": "pfc_1114", "pfc1216": "pfc_1216",
    "hcfe236ea2": "hfe236ea2", "hfe236ea2": "hfe236ea2",
    "hfe263fb2": "hfe263mf", "hfe263mfhfe263fb2": "hfe263mf",
    "hfe449sl": "hfe449s1", "hfe449s1hfe7100": "hfe449s1",
    "hfe569sf2hfe7200": "hfe569sf2",
    "22334455octafluorocyclopentanol": "22334455octafluorocyclopentan1ol",
    "trifluromethylsulfurpentafluoride": "sf5cf3", "trifluoromethylsulfurpentafluoride": "sf5cf3", "sf5cf3": "sf5cf3",
    "trans1chloro333trifluoroprop1ene": "hcfo1233zde", "hcfo1233zde": "hcfo1233zde",
    "cis1chloro333trifluoroprop1ene": "hcfo1233zdz", "hcfo1233zdz": "hcfo1233zdz",
    "e1chloro2fluoroethene": "e1chloro2fluoroethene",
    "pfpmie": "pfpmie", "pfpmieperfluoropolymethylisopropylether": "pfpmie",
}

def get_canon_id(name):
    nk = norm_key(name)
    return ALIAS_TO_CANON.get(nk, nk)

records = {}

def ensure_rec(cid, name_en, formula, category, entity_type="substance"):
    if cid not in records:
        records[cid] = {
            "id": cid,
            "entity_type": entity_type,  # substance | scenario | blend | code_item
            "name_zh": "",
            "name_en": name_en,
            "aliases": [],
            "formula": formula,
            "category": category,
            "moenv_code": None,
            "moenv_platform": None,
            "ar4": make_obs("not_in_source", None, "來源未收錄"),
            "ar5": make_obs("not_in_source", None, "來源未收錄"),
            "moenv_113": {
                "status": "not_listed",
                "value": "not_in_source",
                "value_kind": "official_announcement_value",
                "availability_status": "not_in_source",
                "calculation_eligible": False,
                "citation_id": "C-MOENV-113",
                "note": "附表四未列（依註3得引用 IPCC 最新版次評估報告之 GWP）",
            },
            "ar6_wgi": make_obs("not_in_source", None, "來源未收錄"),
            "ar6_wgiii_t9": make_obs("not_in_source", None, "Table 9 未收錄（僅收錄 26 種主要溫室氣體）"),
            "ar6_errata_2025": make_obs("not_in_source", None, "來源未收錄"),
            "metrics": {
                "lifetime_yr": None, "radiative_efficiency": None,
                "gwp20_ar6": None, "gwp20_errata": None, "gwp500_ar6": None, "gwp500_errata": None,
            },
            "errata_delta_pct": None,
            "blend_info": None,
            "notes": [],
            "verification_status": "verified",
        }
    return records[cid]

# --- Special Explicit Entries: CO2, 4 CH4 Scenarios ---
r_co2 = ensure_rec("co2", "Carbon dioxide", "CO2", "主要溫室氣體", "substance")
r_co2["name_zh"] = "二氧化碳"
r_co2["aliases"] = ["CO2", "二氧化碳", "Carbon dioxide"]
r_co2["ar4"] = make_obs(1, "C-GHGP-2024", "GHGP 2024 p.2 / IPCC AR4")
r_co2["ar5"] = make_obs(1, "C-GHGP-2024", "GHGP 2024 p.2 / IPCC AR5 Table 8.A.1")
r_co2["moenv_113"] = {"status": "listed", "value": 1, "value_kind": "official_announcement_value", "availability_status": "verified", "calculation_eligible": True, "citation_id": "C-MOENV-113", "note": "附表四 R3"}
r_co2["ar6_wgi"] = make_obs(1, "C-IPCC-AR6-WGI-SM", "AR6 WGI Table 7.15 & Table 7.SM.7 (p.16)")
r_co2["ar6_wgiii_t9"] = make_obs(1, "C-IPCC-AR6-WGIII-AII", "AR6 WGIII Annex II Table 9 (p.11 / p.1831)")
r_co2["ar6_errata_2025"] = make_obs(1, "C-IPCC-AR6-WGI-ERRATA", "Errata v7 p.3 (Table 7.15) & p.5 (Table 7.SM.7)")
r_co2["metrics"].update({"lifetime_yr": "Multiple", "radiative_efficiency": "1.39 × 10⁻⁵ (Errata; 原版 1.33 × 10⁻⁵)", "gwp20_ar6": 1, "gwp20_errata": 1, "gwp500_ar6": 1, "gwp500_errata": 1})

r_ch4_nf = ensure_rec("ch4_non_fossil", "Methane (non-fossil / biogenic)", "CH4", "主要溫室氣體", "scenario")
r_ch4_nf["name_zh"] = "甲烷（非化石／生質源）"
r_ch4_nf["aliases"] = ["CH4", "甲烷", "Methane - non-fossil", "CH4 (biogenic)", "生質甲烷"]
r_ch4_nf["ar4"] = make_obs(25, "C-GHGP-2024", "IPCC AR4 未區分化石／非化石，單一值 25")
r_ch4_nf["ar5"] = make_obs(28, "C-GHGP-2024", "IPCC AR5 Table 8.A.1 (non-fossil)")
r_ch4_nf["moenv_113"] = {"status": "listed", "value": 28, "value_kind": "official_announcement_value", "availability_status": "verified", "calculation_eligible": True, "citation_id": "C-MOENV-113", "note": "附表四 R4：甲烷（Methane）"}
r_ch4_nf["ar6_wgi"] = make_obs(27.0, "C-GHGP-2024", "AR6 WGI Table 7.15 (CH4-non fossil) / GHGP 2024 p.2")
r_ch4_nf["ar6_wgiii_t9"] = make_obs(27.0, "C-IPCC-AR6-WGIII-AII", "AR6 WGIII Annex II Table 9 (p.11): CH4 (biogenic)")
r_ch4_nf["ar6_errata_2025"] = make_obs(25.3, "C-IPCC-AR6-WGI-ERRATA", "Errata v7 p.3 Table 7.15 (CH4-non fossil: 25.3 ± 10.4)")
r_ch4_nf["metrics"].update({"lifetime_yr": 11.8, "radiative_efficiency": "5.5 × 10⁻⁴ (含化學調整)", "gwp20_ar6": 79.7, "gwp20_errata": 74.7, "gwp500_ar6": 7.2, "gwp500_errata": 6.8})

r_ch4_ff = ensure_rec("ch4_fossil_fugitive", "Methane (fossil — fugitive & process)", "CH4", "主要溫室氣體", "scenario")
r_ch4_ff["name_zh"] = "石化甲烷（化石逸散／製程源）"
r_ch4_ff["aliases"] = ["CH4", "石化甲烷", "Fossil methane", "Methane - fossil", "CH4 (fossil - fugitive and process)"]
r_ch4_ff["ar4"] = make_obs("not_in_source", "C-GHGP-2024", "AR4 未拆分石化甲烷（GHGP 2024 標記 N/A）")
r_ch4_ff["ar5"] = make_obs(30, "C-GHGP-2024", "IPCC AR5 Table 8.A.1 (fossil methane)")
r_ch4_ff["moenv_113"] = {"status": "listed", "value": 30, "value_kind": "official_announcement_value", "availability_status": "verified", "calculation_eligible": True, "citation_id": "C-MOENV-113", "note": "附表四 R5 註1；依環境部新聞稿及服務業V3清冊「化石燃料表(參考)」D/E欄，化石燃料「製程」(72筆)與「逸散」(72筆)採石化甲烷 30"}
r_ch4_ff["ar6_wgi"] = make_obs(29.8, "C-GHGP-2024", "AR6 WGI Table 7.15 (CH4-fossil) / GHGP 2024 p.2")
r_ch4_ff["ar6_wgiii_t9"] = make_obs(29.8, "C-IPCC-AR6-WGIII-AII", "AR6 WGIII Annex II Table 9 (p.11): CH4 (fossil – fugitive and process)")
r_ch4_ff["ar6_errata_2025"] = make_obs(28.1, "C-IPCC-AR6-WGI-ERRATA", "Errata v7 p.3 Table 7.15 (CH4-fossil: 28.1 ± 10.4)")
r_ch4_ff["metrics"].update({"lifetime_yr": 11.8, "radiative_efficiency": "5.5 × 10⁻⁴ (含化學調整)", "gwp20_ar6": 82.5, "gwp20_errata": 77.4, "gwp500_ar6": 10.0, "gwp500_errata": 9.5})

r_ch4_fc = ensure_rec("ch4_fossil_combustion", "Methane (fossil — combustion)", "CH4", "主要溫室氣體", "scenario")
r_ch4_fc["name_zh"] = "甲烷（化石燃料燃燒源）"
r_ch4_fc["aliases"] = ["CH4", "化石燃燒甲烷", "CH4 (fossil - combustion)"]
r_ch4_fc["ar4"] = make_obs("not_in_source", None, "AR4 未單獨區分燃燒源")
r_ch4_fc["ar5"] = make_obs("not_in_source", None, "AR5 原表未單列燃燒源（若 CO2 係數採 100% 氧化，依 GHGP 2024 p.1 方法學原則採非化石值 28 避免重複計算）")
r_ch4_fc["moenv_113"] = {"status": "listed", "value": 28, "value_kind": "official_template_value", "availability_status": "verified", "calculation_eligible": True, "citation_id": "C-MOENV-TEMPLATE", "note": "114年度盤查資料起於資訊平台適用；服務業V3清冊「化石燃料表(參考)」D/E欄明確指定「固定燃燒」(72筆)與「移動燃燒」(72筆)採 28（配合環境部新聞稿修正，單篇 Record_ID 待補）"}
r_ch4_fc["ar6_wgi"] = make_obs(27.0, "C-GHGP-2024", "方法學適用值（非 Table 7.15 獨立列）：依 GHGP 2024 p.1，若採用 100% 氧化 CO2 係數，燃燒源 CH4 採非化石值 27.0 避免重複計算", value_kind="derived_value")
r_ch4_fc["ar6_wgiii_t9"] = make_obs(27.0, "C-IPCC-AR6-WGIII-AII", "AR6 WGIII Annex II Table 9 (p.11) 註腳 6：燃燒源 CH4 氧化效應已計入 CO2 係數，故採 27.0")
r_ch4_fc["ar6_errata_2025"] = make_obs("not_in_source", "C-IPCC-AR6-WGI-ERRATA", "Errata v7 Table 7.15 未單列燃燒源（若依相同 100% 氧化不重複計算前提推導，對應 non-fossil 25.3，非獨立原表值）")
r_ch4_fc["metrics"].update({"lifetime_yr": 11.8, "radiative_efficiency": "5.5 × 10⁻⁴"})

r_ch4_sm = ensure_rec("ch4_sm_unadjusted", "Methane (Table 7.SM.7 — without carbon content adjustment)", "CH4", "主要溫室氣體", "scenario")
r_ch4_sm["name_zh"] = "甲烷（Table 7.SM.7 未含碳含量調整基準）"
r_ch4_sm["aliases"] = ["CH4", "Methane1", "Table 7.SM.7 CH4"]
r_ch4_sm["ar6_wgi"] = make_obs(27.9, "C-IPCC-AR6-WGI-SM", "Table 7.SM.7 p.16 註腳 1：未計入甲烷碳含量，供獨立碳預算用（非一般盤查直接適用值）")
r_ch4_sm["ar6_errata_2025"] = make_obs(26.2, "C-IPCC-AR6-WGI-ERRATA", "Errata v7 p.5 Table 7.SM.7 註腳 1：27.9 → 26.2（非一般盤查直接適用值）")
r_ch4_sm["metrics"].update({"lifetime_yr": 11.8, "radiative_efficiency": "0.000374 (Errata; 原版 0.000388)", "gwp20_ar6": 81.2, "gwp20_errata": 76.2, "gwp500_ar6": 7.95, "gwp500_errata": 7.47})

# --- 4. Populate from AR6 WGI SM (249) + Errata SM (249) ---
for sm_item, err_item in zip(sm_gases, errata_sm):
    if sm_item["name"] in ("Carbon dioxide", "Methane1"):
        continue
    cid = get_canon_id(sm_item["name"])
    # Disambiguate Z-C10F18 vs E-C10F18 (same name in SM)
    if sm_item["formula"] == "Z-C10F18":
        cid = "112233444a556677888aoctadecafluoronaphthalenez"
    elif sm_item["formula"] == "E-C10F18":
        cid = "112233444a556677888aoctadecafluoronaphthalenee"
    cat = map_category(sm_item["name"], sm_item["formula"], sm_item["category"])
    rec = ensure_rec(cid, sm_item["name"], sm_item["formula"], cat, "substance")
    rec["ar6_wgi"] = make_obs(sm_item["gwp100"], "C-IPCC-AR6-WGI-SM", f"Table 7.SM.7 (p.{sm_item['page']})")
    err_note = f"Errata v7 Table 7.SM.7 (p.{err_item['page']})"
    is_anomaly = "errata_anomaly" in err_item
    if is_anomaly:
        err_note += f" — {err_item['errata_anomaly']}"
        rec["verification_status"] = "needs_manual_check"
        rec["notes"].append(err_item["errata_anomaly"])
    rec["ar6_errata_2025"] = make_obs(
        err_item["gwp100"],
        "C-IPCC-AR6-WGI-ERRATA",
        err_note,
        availability_status="needs_manual_check" if is_anomaly else "verified",
        calculation_eligible=False if is_anomaly else isinstance(err_item["gwp100"], (int, float)),
    )
    rec["metrics"].update({
        "lifetime_yr": err_item["lifetime"],
        "radiative_efficiency": err_item["re"],
        "gwp20_ar6": sm_item["gwp20"],
        "gwp20_errata": err_item["gwp20"],
        "gwp500_ar6": sm_item["gwp500"],
        "gwp500_errata": err_item["gwp500"],
    })

# --- 5. Merge Clean GHGP 2024 (X-coordinate parsed, ZERO misalignment!) ---
for g in ghgp_clean:
    if g["name"] in ("Carbon dioxide", "Methane – non-fossil", "Methane – fossil"):
        continue
    cid = get_canon_id(g["name"])
    if "(Z)-C10F18" in g["formula"] or "(cis)" in g["name"]:
        cid = "112233444a556677888aoctadecafluoronaphthalenez"
    elif "(E)-C10F18" in g["formula"] or "(trans)" in g["name"]:
        cid = "112233444a556677888aoctadecafluoronaphthalenee"
    cat = map_category(g["name"], g["formula"], g["category"])
    rec = ensure_rec(cid, g["name"], g["formula"], cat, "substance")
    if g["ar4"] is not None:
        rec["ar4"] = make_obs(g["ar4"], "C-GHGP-2024", f"GHGP 2024 (p.{g['page']}) / IPCC AR4")
    if g["ar5"] is not None:
        rec["ar5"] = make_obs(g["ar5"], "C-GHGP-2024", f"GHGP 2024 (p.{g['page']}) / IPCC AR5")
    if g["ar6"] is not None and rec["ar6_wgi"]["value"] == "not_in_source":
        rec["ar6_wgi"] = make_obs(g["ar6"], "C-GHGP-2024", f"GHGP 2024 (p.{g['page']}) / IPCC AR6")
    if g["name"] not in rec["aliases"] and g["name"] != rec["name_en"]:
        rec["aliases"].append(g["name"])

# --- 6. Merge MOENV 113 Appendix 4 ---
for m in moenv_gases:
    if m["formula"] in ("CO2", "CH4"):
        continue
    cid = get_canon_id(m["en_name"])
    if cid not in records:
        for k, v in records.items():
            if norm_key(v["formula"]) == norm_key(m["formula"]) and m["formula"] not in ("CH4", ""):
                cid = k
                break
    cat = map_category(m["en_name"], m["formula"], m["moenv_cat"])
    rec = ensure_rec(cid, m["en_name"], m["formula"], cat, "substance")
    rec["name_zh"] = m["zh_name"]
    if m["en_name"] not in rec["aliases"] and m["en_name"] != rec["name_en"]:
        rec["aliases"].append(m["en_name"])
    note_str = f"附表四 R{m['row']}"
    if m["status"] == "qualitative_lt1":
        note_str += "（註2：「<1」表僅需定性）"
    elif m["note_tag"]:
        note_str += f"（{m['note_tag']}）"
    rec["moenv_113"] = {
        "status": m["status"],
        "value": m["gwp_val"],
        "comparator": "<" if m["status"] == "qualitative_lt1" else None,
        "value_kind": "official_announcement_value",
        "availability_status": "qualitative_only" if m["status"] == "qualitative_lt1" else "verified",
        "calculation_eligible": m["status"] == "listed",
        "citation_id": "C-MOENV-113",
        "note": note_str,
    }

# --- 7. Merge WGIII Table 9 ---
for g_name, w in wg3_map.items():
    if g_name in ("CO2", "CH4 (biogenic)", "CH4 (fossil - combustion)", "CH4 (fossil - fugitive and process)"):
        continue
    cid = get_canon_id(g_name)
    if cid in records:
        note = f"AR6 WGIII Annex II Table 9 (p.11 / p.1831; 壽命 {w['lifetime']} yr)"
        if cid == "sf6":
            note += " — Table 9 記載壽命 3,200 yr 得 25,184；WGI SM Table 7.SM.7 依 Sec. 2.2.4.3 採 1,000 yr 得 24,300"
        elif cid == "pfc_c_318":
            note += " — Table 9 記載 c-C4F8 壽命 3,000 yr、GWP100=13,902；WGI SM Table 7.SM.7 記載 3,200 yr、GWP100=10,200（兩表差異原因未於原文說明，標註待解）"
        records[cid]["ar6_wgiii_t9"] = make_obs(w["gwp100"], "C-IPCC-AR6-WGIII-AII", note)

# --- 8. Merge ALL 297 MOENV Service V3 代碼表(參考) entries (100% coverage + P0-02/P1-01~P1-04 fixes!) ---
EXPLICIT_CODE_TO_CID = {
    "180014": "co2", "180122": "sf6", "180123": "nf3",
    "180176": "ch4_fossil_fugitive", "180177": "ch4_non_fossil",
    "GG1802": "n2o", "GG1808": "pfc_c_318", "GG18F0": "pfc_c_318",
    "GG1811": "r507a", "GG1878": "r507a",  # P1-01: Merge R507 & R-507A into canonical r507a
    "GG1885": "112344hexafluorobuta13diene", "GG1886": "octafluorocyclopentene", "GG18F1": "octafluorocyclopentene",
    "GG18BC": "hfo1336mzzz", "GG18GB": "hfe263mf", "GG18H3": "hfe347mcf2",
    "GG18I0": "22334455octafluorocyclopentan1ol", "GG18K2": "2chloro112trifluoro1methoxyethane",
    "GG18K9": "222trifluoroethylformate", "GG18LC": "2233444heptafluorobutan1ol",
    "GG18LD": "112trifluoro2trifluoromethoxyethane",
    "GG18D6": "e1chloro2fluoroethene",  # P1-04: NOT a blend!
    "GG18K3": "pfpmie",                 # P1-04: NOT a blend!
    "GG18MF": "hfo_1225ye_z", "GG18N0": "hfo_1225ye_e",
    "GG18N1": "hfo_1234ze_z", "GG18N3": "hfo_1234ze_e",
    "GG18N6": "334455666nonafluorohex1ene",
    "GG18N7": "3344556677888tridecafluorooct1ene",
    "GG18N8": "33445566778899101010heptadecafluorodec1ene",
}

for e in svc_v3_entries:
    code, desc, an_gwp, ao_note = e["code"], e["desc"], e["an_gwp"], e["ao_note"]
    # Strict blend detection: starts with R-4xx / R-5xx / R4xx / R5xx and has '/'
    is_blend = bool(re.match(r"^R-?[45]\d{2}[A-Za-z]?(\b|[,，\s])", desc)) and ("/" in desc)

    matched_cid = EXPLICIT_CODE_TO_CID.get(code)
    if not matched_cid and not is_blend:
        for p in re.split(r"[,，（）()\s]+", desc):
            p = p.strip()
            if p and get_canon_id(p) in records:
                matched_cid = get_canon_id(p)
                break
        if not matched_cid and ("，" in desc or "," in desc):
            last_tok = re.split(r"[,，]", desc)[-1].strip()
            nk_f = norm_key(last_tok)
            if nk_f and nk_f != "ch4":
                for k, v in records.items():
                    if norm_key(v["formula"]) == nk_f:
                        matched_cid = k
                        break

    if not matched_cid or matched_cid not in records:
        if matched_cid == "r507a":
            new_cid = "r507a"
            rec = ensure_rec(new_cid, "R-507A (R507)", "HFC-125/HFC-143a (50.0/50.0)", "混合冷媒（環境部代碼表）", "blend")
            rec["name_zh"] = "R-507A（歷史別名 R507）"
            rec["aliases"] = ["R507", "R-507", "R-507A", "GG1811", "GG1878"]
        elif is_blend:
            m_r = re.match(r"^(R-?[45]\d{2}[A-Za-z]?)\s*[,，]\s*(.+)$", desc)
            r_name = m_r.group(1).upper() if m_r else desc.split(",")[0].strip()
            if not r_name.startswith("R-"):
                r_name = "R-" + r_name[1:]
            comp_str = m_r.group(2).strip() if m_r else desc
            new_cid = norm_key(r_name)
            rec = ensure_rec(new_cid, r_name, comp_str, "混合冷媒（環境部代碼表）", "blend")
            rec["name_zh"] = r_name
            rec["aliases"] = list(set(rec["aliases"] + [code, r_name, r_name.replace("-", "")]))
        else:
            new_cid = f"moenv_{code.lower()}"
            if "，" in desc:
                n_part, f_part = desc.split("，", 1)
            elif "," in desc:
                n_part, f_part = desc.split(",", 1)
            else:
                n_part, f_part = desc, "—"
            n_part, f_part = n_part.strip(), f_part.strip()
            etype = "code_item"
            # P1-03: Fix R-600a chemical formula & naming while preserving ODS raw string
            if code == "GG1882":
                new_cid = "r600a"
                n_part = "R-600a (Isobutane / 異丁烷)"
                f_part = "C4H10 / (CH3)3CH"
                etype = "substance"
            rec = ensure_rec(new_cid, n_part, f_part, "環境部代碼表專屬項目", etype)
            rec["name_zh"] = n_part
            rec["aliases"] = [code, desc]
            if code == "GG1882":
                rec["aliases"].extend(["R-600a", "R-600A", "Isobutane", "異丁烷"])
                rec["notes"].append("環境部原始 ODS R87 化學式寫作 (CH3)CHCH3（漏寫下標 3），正確化學式為 C4H10 / (CH3)3CH。")
            if code == "190239":
                rec["notes"].append("未辨識冷媒種類（通用代碼 190239）：表單停用係因無法辨識冷媒種類，絕不代表科學 GWP 為 0，必須先辨識實際冷媒種類。")
        matched_cid = new_cid

    rec = records[matched_cid]
    if not rec["moenv_code"]:
        rec["moenv_code"] = code
    elif code not in rec["moenv_code"]:
        rec["moenv_code"] = f"{rec['moenv_code']} / {code}"

    pf_obj = {
        "code": code, "desc": desc, "an_gwp": an_gwp, "ao_note": ao_note,
        "row": e["row"], "citation_id": "C-MOENV-TEMPLATE",
    }
    if not rec["moenv_platform"]:
        rec["moenv_platform"] = pf_obj
    else:
        rec.setdefault("moenv_platform_extra", []).append(pf_obj)

    # Set moenv_113 only if not already listed in Appendix 4
    if rec["moenv_113"]["status"] == "not_listed":
        if code == "190239":
            rec["moenv_113"] = {
                "status": "moenv_unidentified",
                "value": "停用（待辨識）",
                "value_kind": "official_template_value",
                "availability_status": "unknown",
                "calculation_eligible": False,
                "citation_id": "C-MOENV-TEMPLATE",
                "note": f"代碼表(參考) R{e['row']} ({code})：{ao_note}（不可自動計為 0）",
            }
        elif "引用IPCC最新版次" in ao_note:
            rec["moenv_113"] = {
                "status": "moenv_cited_ipcc_latest",
                "value": parse_num(an_gwp),
                "value_kind": "official_template_value",
                "availability_status": "verified",
                "calculation_eligible": True,
                "citation_id": "C-MOENV-TEMPLATE",
                "note": f"代碼表(參考) R{e['row']} ({code})：{ao_note}",
            }
        elif an_gwp == "停用" or an_gwp == "0":
            rec["moenv_113"] = {
                "status": "moenv_disabled",
                "value": an_gwp,
                "value_kind": "official_template_value",
                "availability_status": "excluded_by_regulation",
                "calculation_eligible": False,
                "citation_id": "C-MOENV-TEMPLATE",
                "note": f"代碼表(參考) R{e['row']} ({code})：{ao_note}（僅限臺灣氣候法法定清冊排除，不等於科學 GWP 為 0）",
            }
        elif an_gwp == "<1":
            rec["moenv_113"] = {
                "status": "qualitative_lt1",
                "value": "<1",
                "comparator": "<",
                "value_kind": "official_template_value",
                "availability_status": "qualitative_only",
                "calculation_eligible": False,
                "citation_id": "C-MOENV-TEMPLATE",
                "note": f"代碼表(參考) R{e['row']} ({code})：{ao_note}",
            }
        elif is_blend:
            rec["moenv_113"] = {
                "status": "moenv_blend",
                "value": parse_num(an_gwp),
                "value_kind": "official_template_value",
                "availability_status": "verified",
                "calculation_eligible": True,
                "citation_id": "C-MOENV-TEMPLATE",
                "note": f"代碼表(參考) R{e['row']} ({code}) 混合冷媒官方表單值" + (f"（{ao_note}）" if ao_note else ""),
            }

# --- 9. P1-07: Add 5 Modern ASHRAE 34 Blends (R-448A, R-449A, R-452A, R-454B, R-513A) ---
MODERN_BLENDS = [
    ("r448a", "R-448A", "HFC-32/HFC-125/HFC-134a/HFO-1234yf/HFO-1234ze(E) (26.0/26.0/21.0/20.0/7.0)",
     [("hfc32", "26.0"), ("hfc125", "26.0"), ("hfc134a", "21.0"), ("hfo_1234yf", "20.0"), ("hfo_1234ze_e", "7.0")]),
    ("r449a", "R-449A", "HFC-32/HFC-125/HFC-134a/HFO-1234yf (24.3/24.7/25.7/25.3)",
     [("hfc32", "24.3"), ("hfc125", "24.7"), ("hfc134a", "25.7"), ("hfo_1234yf", "25.3")]),
    ("r452a", "R-452A", "HFC-32/HFC-125/HFO-1234yf (11.0/59.0/30.0)",
     [("hfc32", "11.0"), ("hfc125", "59.0"), ("hfo_1234yf", "30.0")]),
    ("r454b", "R-454B", "HFC-32/HFO-1234yf (68.9/31.1)",
     [("hfc32", "68.9"), ("hfo_1234yf", "31.1")]),
    ("r513a", "R-513A", "HFO-1234yf/HFC-134a (56.0/44.0)",
     [("hfo_1234yf", "56.0"), ("hfc134a", "44.0")]),
]
for cid, r_name, comp_str, _ in MODERN_BLENDS:
    rec = ensure_rec(cid, r_name, comp_str, "混合冷媒（ASHRAE 34 新型）", "blend")
    rec["name_zh"] = f"{r_name}（新型 HFC/HFO 混合冷媒）"
    rec["aliases"] = [r_name, r_name.replace("-", "")]
    rec["moenv_113"]["note"] = "附表四與服務業V3代碼表皆未直接收錄；可依成分與適用版本進行衍生加權試算（參考 ASHRAE 34 標準質量組成）"

# --- 10. Blend Component Parser & High-Precision Decimal Recalculation (Section 4) ---
COMP_MAP = {
    "hfc-32": "hfc32", "r-32": "hfc32",
    "hfc-23": "hfc23", "r-23": "hfc23",
    "hfc-125": "hfc125", "r-125": "hfc125",
    "hfc-134a": "hfc134a", "r-134a": "hfc134a",
    "hfc-143a": "hfc143a", "r-143a": "hfc143a",
    "hfc-152a": "hfc152a", "r-152a": "hfc152a",
    "hfc-227ea": "hfc227ea", "r-227ea": "hfc227ea",
    "hfc-236fa": "hfc236fa",
    "hfo-1234yf": "hfo_1234yf", "r-1234yf": "hfo_1234yf",
    "hfo-1234ze(e)": "hfo_1234ze_e", "r-1234ze(e)": "hfo_1234ze_e",
    "pfc-116": "pfc_116", "pfc-218": "pfc_218", "pfc-318": "pfc_c_318",
    "hcfc-22": "hcfc22", "hcfc-31": "hcfc31", "cfc-31": "hcfc31",  # R-506 ODS typo CFC-31 -> HCFC-31
    "hcfc-124": "hcfc124", "hcfc-142b": "hcfc142b",
    "cfc-12": "cfc12", "cfc-13": "cfc13", "cfc-114": "cfc114", "cfc-115": "cfc115",
    "hc-290": "propane", "r-290": "propane",
    "hc-600": "butane", "r-600": "butane",
    "hc-600a": "r600a", "r-600a": "r600a",
    "hc-1270": None, "he-e170": None, "re-170": None, "r-744": "co2",
}

def is_tw_ccra_gas(cid):
    """Under Taiwan CCRA / MOENV 113 Appendix 4, CFCs, HCFCs, HCs are excluded (counted as 0 in blends)."""
    if cid is None:
        return False
    rec = records.get(cid)
    if not rec:
        return False
    return rec["moenv_113"]["status"] in ("listed", "qualitative_lt1")

blend_csv_rows = []

for rec in records.values():
    if rec["entity_type"] != "blend":
        continue
    formula = rec["formula"]
    m = re.match(r"^(.+?)\s*\(([\d\./]+)\)$", formula.strip())
    if not m:
        continue
    raw_names = [x.strip() for x in m.group(1).split("/")]
    raw_pcts = [Decimal(x.strip()) for x in m.group(2).split("/")]
    pct_sum = sum(raw_pcts)
    is_sum_valid = (pct_sum == Decimal("100"))

    # Handle P0-02 (R-406A 110% in ODS) and P1-02 (R-506 CFC-31 typo in ODS)
    std_override = None
    if rec["id"] == "r406a":
        rec["verification_status"] = "needs_manual_check"
        rec["notes"].append(
            "P0-02 異常：環境部原始 ODS R53 記載 HCFC-22/HC-600a/HCFC-142b (55.0/14.0/41.0)，比例合計 110.0%（錯誤）；依 ASHRAE 34 標準組成為 R-22/R-142b/R-600a (55.0/41.0/4.0 = 100.0%)。系統保留原文並阻擋 110% 計算。"
        )
        std_override = {"source": "C-ASHRAE-34", "formula": "HCFC-22/HC-600a/HCFC-142b (55.0/4.0/41.0)"}
    elif rec["id"] == "r506":
        rec["notes"].append(
            "P1-02 註記：環境部原始 ODS R82 成分誤寫為 CFC-31/CFC-114 (55.1/44.9)；依 ASHRAE 34 標準，R-31 實為 HCFC-31 (CH2ClF)，故標準組成為 HCFC-31/CFC-114 (55.1/44.9)。"
        )

    components = []
    for cname, pct in zip(raw_names, raw_pcts):
        c_cid = COMP_MAP.get(cname.lower())
        components.append({
            "raw_name": cname,
            "substance_id": c_cid,
            "mass_pct": float(pct),
            "tw_ccra_included": is_tw_ccra_gas(c_cid),
        })

    # Compute derived GWP across 5 scientific versions + Taiwan statutory AR5
    derived = {}
    for ver in ("ar4", "ar5", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        if not is_sum_valid:
            derived[ver] = {"status": "blocked_invalid_composition", "value": None, "reason": f"組成合計 {pct_sum}% ≠ 100%，阻擋計算"}
            continue
        total = Decimal("0")
        missing = []
        for comp, pct in zip(components, raw_pcts):
            c_cid = comp["substance_id"]
            if not c_cid or c_cid not in records:
                missing.append(comp["raw_name"])
                continue
            obs = records[c_cid][ver]
            if not obs["calculation_eligible"] or not isinstance(obs["value"], (int, float)):
                missing.append(f"{comp['raw_name']}({obs['availability_status']})")
                continue
            total += (pct / Decimal("100")) * Decimal(str(obs["value"]))
        if missing:
            derived[ver] = {"status": "not_calculable", "value": None, "reason": f"缺少可用成分值: {', '.join(missing)}"}
        else:
            val_dec = total.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP).normalize()
            derived[ver] = {"status": "derived_ok", "value": float(val_dec), "reason": "Σ(w_i × GWP_i) 精準加權計算"}
            # Populate scientific columns as derived_value (distinct from direct source values!)
            rec[ver] = make_obs(
                float(val_dec),
                "C-ASHRAE-34" if rec["id"] in ("r448a", "r449a", "r452a", "r454b", "r513a") else "C-MOENV-TEMPLATE",
                f"衍生計算值：依標稱質量比加權計算 Σ(w_i × GWP_i)（原表未直接列混合冷媒）",
                value_kind="derived_value",
                availability_status="verified",
                calculation_eligible=True,
            )

    # Taiwan statutory AR5 recalculation (non-CCRA components = 0, NO renormalization!)
    if not is_sum_valid:
        tw_recalc = {"status": "blocked_invalid_composition", "value": None, "reason": f"組成合計 {pct_sum}% ≠ 100%，阻擋計算"}
    else:
        tw_total = Decimal("0")
        tw_has_qual = False
        for comp, pct in zip(components, raw_pcts):
            c_cid = comp["substance_id"]
            if not comp["tw_ccra_included"]:
                continue
            m_obs = records[c_cid]["moenv_113"]
            if m_obs["status"] == "qualitative_lt1":
                tw_has_qual = True
            elif isinstance(m_obs["value"], (int, float)):
                tw_total += (pct / Decimal("100")) * Decimal(str(m_obs["value"]))
        val_tw = tw_total.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP).normalize()
        tw_recalc = {
            "status": "derived_with_lt1_qualitative" if tw_has_qual else "derived_ok",
            "value": float(val_tw),
            "reason": "臺灣法定 AR5 認列重算（非氣候法成分計 0，保留原質量分率不正規化）" + ("；含 <1 定性成分僅計已量化成分" if tw_has_qual else ""),
        }

    official_val = rec["moenv_113"]["value"] if rec["moenv_113"]["status"] == "moenv_blend" else None
    diff_tw = None
    if isinstance(official_val, (int, float)) and tw_recalc["value"] is not None:
        diff_tw = round(tw_recalc["value"] - official_val, 4)

    rec["blend_info"] = {
        "composition_raw": formula,
        "mass_pct_sum": float(pct_sum),
        "composition_valid": is_sum_valid,
        "standard_override": std_override,
        "components": components,
        "derived_scientific": derived,
        "derived_tw_statutory": tw_recalc,
        "official_template_diff": diff_tw,
    }

    for ver_k in ("tw_statutory_ar5", "ar4", "ar5", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        res = tw_recalc if ver_k == "tw_statutory_ar5" else derived[ver_k]
        blend_csv_rows.append({
            "blend_id": rec["id"],
            "blend_name": rec["name_en"],
            "moenv_code": rec["moenv_code"] or "",
            "composition_raw": formula,
            "mass_pct_sum": str(pct_sum),
            "composition_valid": is_sum_valid,
            "version_or_regime": ver_k,
            "recalculated_gwp100": "" if res["value"] is None else res["value"],
            "official_template_gwp100": official_val if ver_k == "tw_statutory_ar5" and official_val is not None else "",
            "diff_vs_official": diff_tw if ver_k == "tw_statutory_ar5" and diff_tw is not None else "",
            "status": res["status"],
            "reason": res["reason"],
        })

# Add common zh & refrigerant aliases
COMMON_ALIASES = {
    "n2o": ("氧化亞氮", ["N2O", "笑氣", "一氧化二氮"]),
    "nf3": ("三氟化氮", ["NF3"]),
    "sf6": ("六氟化硫", ["SF6"]),
    "hfc32": ("二氟甲烷 (HFC-32)", ["R-32", "R32", "HFC-32"]),
    "hfc134a": ("1,1,1,2-四氟乙烷 (HFC-134a)", ["R-134a", "R134a", "HFC-134a"]),
    "hfc125": ("五氟乙烷 (HFC-125)", ["R-125", "R125", "HFC-125"]),
    "hfc23": ("三氟甲烷 (HFC-23)", ["R-23", "R23", "HFC-23"]),
    "hfc143a": ("1,1,1-三氟乙烷 (HFC-143a)", ["R-143a", "R143a", "HFC-143a"]),
    "hfc152a": ("1,1-二氟乙烷 (HFC-152a)", ["R-152a", "R152a", "HFC-152a"]),
    "hfc227ea": ("1,1,1,2,3,3,3-七氟丙烷 (HFC-227ea)", ["R-227ea", "FM-200", "HFC-227ea"]),
    "hfo_1234yf": ("2,3,3,3-四氟1-丙烯 (HFO-1234yf / HFC-1234yf)", ["R-1234yf", "HFC-1234yf", "HFO-1234yf"]),
    "hfo_1234ze_e": ("（反）1,3,3,3-四氟1-丙烯 (HFO-1234ze(E))", ["R-1234ze(E)", "HFC-1234ze(E)", "HFO-1234ze(E)"]),
    "pfc_14": ("四氟化碳 (PFC-14)", ["CF4", "R-14", "PFC-14"]),
    "pfc_116": ("六氟乙烷 (PFC-116)", ["C2F6", "R-116", "PFC-116"]),
    "pfc_218": ("八氟丙烷 (PFC-218)", ["C3F8", "R-218", "PFC-218"]),
    "hcfc22": ("二氟一氯甲烷 (HCFC-22)", ["R-22", "R22", "HCFC-22"]),
    "cfc11": ("三氯一氟甲烷 (CFC-11)", ["R-11", "CFC-11"]),
    "cfc12": ("二氯二氟甲烷 (CFC-12)", ["R-12", "CFC-12"]),
}
for cid, (zh, als) in COMMON_ALIASES.items():
    if cid in records:
        if not records[cid]["name_zh"]:
            records[cid]["name_zh"] = zh
        for a in als:
            if a not in records[cid]["aliases"]:
                records[cid]["aliases"].append(a)

# Compute errata_delta_pct
for rec in records.values():
    v_ar6 = rec["ar6_wgi"]["value"]
    v_err = rec["ar6_errata_2025"]["value"]
    if isinstance(v_ar6, (int, float)) and isinstance(v_err, (int, float)) and v_ar6 > 0:
        if rec["ar6_errata_2025"]["calculation_eligible"]:
            rec["errata_delta_pct"] = round((v_err - v_ar6) / v_ar6 * 100, 2)

PRIORITY = ["co2", "ch4_non_fossil", "ch4_fossil_fugitive", "ch4_fossil_combustion", "ch4_sm_unadjusted", "n2o", "nf3", "sf6", "hfc32", "hfc134a", "hfc125", "hfc23", "hfc143a", "hfc227ea", "hfo_1234yf", "pfc_14", "pfc_116", "pfc_218", "pfc_c_318", "r410a", "r407c", "r404a", "r507a"]
def sort_key(r):
    if r["id"] in PRIORITY:
        return (0, PRIORITY.index(r["id"]), r["name_en"])
    rank_map = {"listed": 1, "qualitative_lt1": 2, "moenv_cited_ipcc_latest": 3, "moenv_blend": 4, "moenv_disabled": 5, "moenv_unidentified": 6, "not_listed": 7}
    return (rank_map.get(r["moenv_113"]["status"], 8), 0, r["category"], r["name_en"])

master_list = sorted(records.values(), key=sort_key)

with open(os.path.join(DATA_DIR, "gwp_master.json"), "w", encoding="utf-8") as f:
    json.dump(master_list, f, ensure_ascii=False, indent=2)

# Write audit/BLEND_RECALCULATION.csv
with open(os.path.join(AUDIT_OUT_DIR, "BLEND_RECALCULATION.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(blend_csv_rows[0].keys()))
    w.writeheader()
    w.writerows(blend_csv_rows)

# Write audit/GWP_VALUE_RECONCILIATION.csv comparing baseline vs new
with open(os.path.join(AUDIT_OUT_DIR, "baseline", "gwp_master_baseline.json"), encoding="utf-8") as f:
    base_list = json.load(f)
base_by_id = {r["id"]: r for r in base_list}

recon_rows = []
for r in master_list:
    b = base_by_id.get(r["id"])
    for col in ("ar4", "ar5", "moenv_113", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        old_v = b[col]["value"] if b and col in b else "NEW_ENTITY"
        new_v = r[col]["value"]
        changed = str(old_v) != str(new_v)
        recon_rows.append({
            "entity_id": r["id"],
            "entity_type": r["entity_type"],
            "name_en": r["name_en"],
            "version_col": col,
            "old_value": old_v,
            "new_value": new_v,
            "changed": changed,
            "value_kind": r[col].get("value_kind", ""),
            "availability_status": r[col].get("availability_status", ""),
            "calculation_eligible": r[col].get("calculation_eligible", False),
            "citation_id": r[col].get("citation_id") or "",
            "note": r[col].get("note") or "",
        })

with open(os.path.join(AUDIT_OUT_DIR, "GWP_VALUE_RECONCILIATION.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(recon_rows[0].keys()))
    w.writeheader()
    w.writerows(recon_rows)

# Summary prints
print(f"Total items in gwp_master.json: {len(master_list)}")
for et in ("substance", "scenario", "blend", "code_item"):
    print(f"  entity_type={et}: {sum(1 for r in master_list if r['entity_type'] == et)}")
print(f"Total reconciliation rows: {len(recon_rows)}, changed cells vs baseline: {sum(1 for x in recon_rows if x['changed'])}")
print(f"Total blend recalculation rows: {len(blend_csv_rows)}")
tw_diffs = [x for x in blend_csv_rows if x["version_or_regime"] == "tw_statutory_ar5" and x["diff_vs_official"] not in ("", 0, 0.0)]
print(f"Taiwan blend recalculation diffs vs official AN column: {len(tw_diffs)}")
for d in tw_diffs:
    print(" ", d)
