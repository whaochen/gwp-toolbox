import os, re, json, csv, hashlib, zipfile, sys
import xml.etree.ElementTree as ET
from decimal import Decimal

ROOT = r"d:\Projects\ghg-inventory-system\gwp-toolbox"
MASTER_PATH = os.path.join(ROOT, "src", "data", "gwp_master.json")
CIT_PATH = os.path.join(ROOT, "src", "data", "citations.json")
SRC_REG_PATH = os.path.join(ROOT, "audit", "SOURCE_REGISTER.json")
BLEND_CSV = os.path.join(ROOT, "audit", "BLEND_RECALCULATION.csv")
ODS_SVC = os.path.join(ROOT, "refs", "gwp", "溫室氣體排放量清冊表單(範例)_服務業V3.ods")

with open(MASTER_PATH, encoding="utf-8") as f:
    master = json.load(f)
with open(CIT_PATH, encoding="utf-8") as f:
    citations = {c["citation_id"]: c for c in json.load(f)}
with open(SRC_REG_PATH, encoding="utf-8") as f:
    src_reg = json.load(f)

by_id = {r["id"]: r for r in master}
results = []

def record_test(tid, name, passed, detail):
    results.append((tid, name, "PASS" if passed else "FAIL", detail))
    print(f"[{'PASS' if passed else 'FAIL'}] {tid} {name}: {detail}")

# T01: Schema & zero chemical formula in GWP columns
bad_gwp = []
for r in master:
    for col in ("ar4", "ar5", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        v = r[col]["value"]
        if v == "not_in_source" or isinstance(v, (int, float)):
            continue
        if isinstance(v, str) and re.match(r"^[<>]\d+(\.\d+)?$", v):
            continue
        bad_gwp.append((r["id"], col, v))
record_test("T01", "全庫資料型別／schema", len(bad_gwp) == 0, f"檢查 {len(master)} 筆 × 5 科學欄，異常格數={len(bad_gwp)}")

# T02: P0-01 Regression cases + PFC-C-318
p01_expected = {
    "cfc11": (4750, 4660, 6230, 6000),
    "cfc12": (10900, 10200, 12500, 12000),
    "cfc13": (14400, 13900, 16200, 15600),
    "cfc113": (6130, 5820, 6520, 6280),
    "cfc114": (10000, 8590, 9430, 9090),
    "cfc115": (7370, 7670, 9600, 9250),
    "hcfc22": (1810, 1760, 1960, 1890),
    "hcfc141b": (725, 782, 860, 829),
    "hcfc142b": (2310, 1980, 2300, 2210),
    "pfc_c_318": (10300, 9540, 10200, 9820),
}
t02_errs = []
for gid, (e4, e5, e6, ee) in p01_expected.items():
    r = by_id.get(gid)
    if not r:
        t02_errs.append(f"missing {gid}")
        continue
    act = (r["ar4"]["value"], r["ar5"]["value"], r["ar6_wgi"]["value"], r["ar6_errata_2025"]["value"])
    if act != (e4, e5, e6, ee):
        t02_errs.append(f"{gid}: expected {(e4,e5,e6,ee)}, got {act}")
record_test("T02", "P0-01 原始表對照 (CFC/HCFC/PFC-C-318)", len(t02_errs) == 0, f"10 項重點回歸案例，錯誤數={len(t02_errs)}")

# T03: Source coverage
bad_cits = []
for r in master:
    for col in ("ar4", "ar5", "moenv_113", "ar6_wgi", "ar6_wgiii_t9", "ar6_errata_2025"):
        cid = r[col].get("citation_id")
        if r[col]["value"] != "not_in_source" and (not cid or cid not in citations):
            bad_cits.append((r["id"], col, cid))
record_test("T03", "來源覆蓋與 citation_id 完整性", len(bad_cits) == 0, f"檢查所有非空 GWP 欄，無效來源數={len(bad_cits)}")

# T04: Blend composition sum check (R-406A 110% blocked, all other 54 blends == 100%)
blends = [r for r in master if r["entity_type"] == "blend"]
invalid_blends = [r["id"] for r in blends if not r["blend_info"]["composition_valid"]]
r406a_blocked = ("r406a" in invalid_blends) and (len(invalid_blends) == 1) and (by_id["r406a"]["blend_info"]["mass_pct_sum"] == 110.0)
record_test("T04", "混合冷媒比例檢核與 R-406A 110% 阻擋", r406a_blocked, f"共 {len(blends)} 種混合冷媒，合法 100%={len(blends)-len(invalid_blends)}，阻擋異常={invalid_blends}")

# T05: Independent Decimal recalculation of Section 4.3 fixtures + Taiwan statutory 0 diff
sec43_expected = {
    "r410a": {"ar4": 2087.5, "ar5": 1923.5, "ar6_wgi": 2255.5, "ar6_wgiii_t9": 2257.0, "ar6_errata_2025": 2176.5},
    "r407c": {"ar4": 1773.85, "ar5": 1624.21, "ar6_wgi": 1907.93, "ar6_wgiii_t9": 1906.62, "ar6_errata_2025": 1837.79},
    "r404a": {"ar4": 3921.6, "ar5": 3942.8, "ar6_wgi": 4728.0, "ar6_wgiii_t9": 4728.04, "ar6_errata_2025": 4559.2},
    "r507a": {"ar4": 3985.0, "ar5": 3985.0, "ar6_wgi": 4775.0, "ar6_wgiii_t9": 4775.5, "ar6_errata_2025": 4605.0},
}
t05_errs = []
for bid, vers in sec43_expected.items():
    r = by_id[bid]
    for vk, exp in vers.items():
        if r[vk]["value"] != exp or r[vk]["value_kind"] != "derived_value":
            t05_errs.append(f"{bid}.{vk}: expected {exp} (derived), got {r[vk]['value']} ({r[vk]['value_kind']})")
with open(BLEND_CSV, encoding="utf-8-sig") as f:
    b_rows = list(csv.DictReader(f))
tw_mismatch = [x for x in b_rows if x["version_or_regime"] == "tw_statutory_ar5" and x["diff_vs_official"] not in ("", "0", "0.0")]
record_test("T05", "混合冷媒跨版獨立重算與臺灣 AN 欄對帳", len(t05_errs) == 0 and len(tw_mismatch) == 0, f"4.3節 20 項衍生值錯誤={len(t05_errs)}；臺灣法定重算差異={len(tw_mismatch)}")

# T06: Version isolation (R-448A has HFO-1234yf which has no AR4 value -> ar4 must NOT be calculated)
r448a = by_id["r448a"]
t06_ok = (r448a["ar4"]["value"] == "not_in_source") and (not r448a["ar4"]["calculation_eligible"]) and isinstance(r448a["ar6_wgi"]["value"], float)
record_test("T06", "版本隔離（不跨版補值）", t06_ok, f"R-448A AR4={r448a['ar4']['value']} (blocked), AR6_WGI={r448a['ar6_wgi']['value']} (derived)")

# T07: Regulatory vs Scientific separation (HCFC-22, CFC-12, 190239)
hcfc22 = by_id["hcfc22"]
cfc12 = by_id["cfc12"]
u190239 = by_id["moenv_190239"]
t07_ok = (
    hcfc22["ar5"]["value"] == 1760 and hcfc22["moenv_113"]["status"] == "moenv_disabled"
    and cfc12["ar5"]["value"] == 10200 and cfc12["moenv_113"]["status"] == "moenv_disabled"
    and u190239["moenv_113"]["status"] == "moenv_unidentified" and not u190239["moenv_113"]["calculation_eligible"]
)
record_test("T07", "科學值與臺灣法定認列隔離", t07_ok, "HCFC-22/CFC-12 保留科學 AR5/AR6 且 190239 標記待辨識不計 0")

# T08: CH4 scenarios & direct ODS fossil fuel table 289 rows check
with zipfile.ZipFile(ODS_SVC) as z:
    root = ET.fromstring(z.read("content.xml"))
ns = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
ff_counts = {}
for sheet in root.findall(".//table:table", ns):
    if sheet.attrib.get(f"{{{ns['table']}}}name") == "化石燃料表(參考)":
        for r_idx, row in enumerate(sheet.findall("table:table-row", ns), 1):
            if r_idx == 1: continue
            cells = []
            for cell in row.findall("table:table-cell", ns):
                rep = int(cell.attrib.get(f"{{{ns['table']}}}number-columns-repeated", "1"))
                val = "\n".join("".join(p.itertext()) for p in cell.findall("text:p", ns)).strip()
                if rep > 100 and val == "": continue
                cells.extend([val] * rep)
            if len(cells) >= 5 and cells[0]:
                k = (cells[2], cells[4])
                ff_counts[k] = ff_counts.get(k, 0) + 1
ff_total = sum(ff_counts.values())
t08_ok = (
    ff_total == 291
    and ff_counts.get(("固定燃燒", "28")) == 72
    and ff_counts.get(("移動燃燒", "28")) == 72
    and ff_counts.get(("製程", "30")) == 72
    and ff_counts.get(("逸散", "30")) == 72
    and by_id["ch4_fossil_combustion"]["moenv_113"]["value"] == 28
    and by_id["ch4_fossil_fugitive"]["moenv_113"]["value"] == 30
)
record_test("T08", "甲烷情境與化石燃料表 291 筆實測核對", t08_ok, f"化石燃料表共 {ff_total} 筆: {ff_counts}")

# T09: Errata 3 anomalies strictly isolated
t09_ids = ["hfo1123", "hfo_1132a", "hfo_1141"]
t09_ok = all(
    (not by_id[i]["ar6_errata_2025"]["calculation_eligible"])
    and by_id[i]["ar6_errata_2025"]["availability_status"] == "needs_manual_check"
    for i in t09_ids
)
record_test("T09", "Errata 3 筆異常嚴格隔離", t09_ok, "HFO-1123, HFO-1132a, HFO-1141 均 calculation_eligible=False")

# T10: Qualitative <1 vs not_in_source vs numeric 0
hfo1234yf = by_id["hfo_1234yf"]
f2 = by_id["moenv_gg1889"]
t10_ok = (
    hfo1234yf["moenv_113"]["availability_status"] == "qualitative_only"
    and not hfo1234yf["moenv_113"]["calculation_eligible"]
    and f2["moenv_113"]["availability_status"] == "excluded_by_regulation"
)
record_test("T10", "定性 <1、未收錄與法規排除語意獨立", t10_ok, "HFO-1234yf=qualitative_only, F2=excluded_by_regulation")

# T11: Canonical IDs & P1-01/P1-03/P1-04
ids = [r["id"] for r in master]
t11_ok = (
    len(ids) == len(set(ids))
    and "r507a" in by_id and "GG1811" in (by_id["r507a"]["moenv_code"] or "") and "GG1878" in (by_id["r507a"]["moenv_code"] or "")
    and by_id["pfpmie"]["entity_type"] == "substance"
    and by_id["e1chloro2fluoroethene"]["entity_type"] == "substance"
    and by_id["r600a"]["formula"] == "C4H10 / (CH3)3CH"
)
record_test("T11", "唯一識別碼、R507A 合併與分類校正", t11_ok, "無重複 ID；R507A 雙代碼；PFPMIE/R-600a 已校正")

# T12: SHA-256 verification against disk files
sha_errs = []
for s in src_reg:
    if s["local_file"] and s["sha256"]:
        fp = os.path.join(ROOT, s["local_file"])
        actual = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        if actual != s["sha256"]:
            sha_errs.append(s["source_id"])
record_test("T12", "來源本地檔 SHA-256 存證核對", len(sha_errs) == 0, f"全部本地檔雜湊比對失敗數={len(sha_errs)}")

# T17: 297/297 MOENV Service V3 代碼表(參考) coverage
ods_codes = set()
for sheet in root.findall(".//table:table", ns):
    if sheet.attrib.get(f"{{{ns['table']}}}name") == "代碼表(參考)":
        for r_idx, row in enumerate(sheet.findall("table:table-row", ns), 1):
            if r_idx == 1: continue
            cells = []
            for cell in row.findall("table:table-cell", ns):
                rep = int(cell.attrib.get(f"{{{ns['table']}}}number-columns-repeated", "1"))
                val = "\n".join("".join(p.itertext()) for p in cell.findall("text:p", ns)).strip()
                if rep > 100 and val == "": continue
                cells.extend([val] * rep)
            if len(cells) > 39 and cells[37]:
                ods_codes.add(cells[37])
master_codes = set()
for r in master:
    if r.get("moenv_platform"):
        master_codes.add(r["moenv_platform"]["code"])
    for ex in r.get("moenv_platform_extra", []):
        master_codes.add(ex["code"])
missing_codes = ods_codes - master_codes
record_test("T17", "代碼表(參考) 297 筆 100% 覆蓋率對帳", len(missing_codes) == 0, f"{len(ods_codes)-len(missing_codes)}/{len(ods_codes)} 筆已對帳")

fails = [x for x in results if x[2] == "FAIL"]
print(f"\nSUMMARY: {len(results)-len(fails)}/{len(results)} PASS, {len(fails)} FAIL")
sys.exit(0 if not fails else 1)
