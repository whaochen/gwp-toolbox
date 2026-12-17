import json, os

AUDIT_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\data\audit"

with open(os.path.join(AUDIT_DIR, "parsed_ar6_wgi_sm.json"), encoding="utf-8") as f:
    sm_raw = json.load(f)

with open(os.path.join(AUDIT_DIR, "errata_table_7_sm_7.json"), encoding="utf-8") as f:
    errata = json.load(f)

# Filter sm_raw to actual gas rows (skip header rows & category rows where formula == '')
sm_gases = []
cur_cat = ""
for r in sm_raw:
    c = r["cells"]
    if not c or len(c) < 8:
        continue
    if c[0] == "Name" and c[1] == "Formula":
        continue
    if c[1] == "" and c[2] == "" and c[7] == "":
        cur_cat = c[0]
        continue
    sm_gases.append({
        "page": r["page"],
        "category": cur_cat,
        "name": c[0],
        "formula": c[1],
        "lifetime": c[2],
        "re": c[3],
        "gwp20": c[5],
        "gwp100": c[7],
        "gwp500": c[9],
    })

print(f"Original SM Table 7.SM.7 gas rows: {len(sm_gases)}")
print(f"Errata Table 7.SM.7 gas rows:      {len(errata)}")

# Align and compare
def norm(s):
    return s.lower().replace(" ", "").replace("-", "").replace("'", "").replace("1", "1")

anomalies = []
for i, (s, e) in enumerate(zip(sm_gases, errata)):
    s_name = s["name"]
    e_name = e["name"]
    try:
        s_val = float(s["gwp100"])
        e_val = float(e["gwp100"])
    except Exception:
        anomalies.append((i, s_name, e_name, s["gwp100"], e["gwp100"], "parse_err"))
        continue
    if s_val > 0 and e_val > 0:
        ratio = e_val / s_val
        # Expected ratio: CO2 = 1.0, CH4 = 26.2/27.9 = 0.939, N2O = 267/273 = 0.978, others ~ 0.962 (0.0895/0.093)
        if not (0.92 <= ratio <= 1.01) and s_val >= 0.05:
            anomalies.append((i, s_name, e_name, s_val, e_val, f"ratio={ratio:.4f}"))
    elif (s_val == 0) != (e_val == 0):
        anomalies.append((i, s_name, e_name, s_val, e_val, "zero_mismatch"))

print(f"\nRatio/alignment anomalies ({len(anomalies)}):")
for a in anomalies:
    print(" ", a)

# Check if any names differ significantly
name_diffs = []
for i, (s, e) in enumerate(zip(sm_gases, errata)):
    sn = s["name"].lower().replace(" ", "").replace("-", "")
    en = e["name"].lower().replace(" ", "").replace("-", "")
    if sn[:8] != en[:8]:
        name_diffs.append((i, s["name"], e["name"]))
print(f"\nName prefix diffs ({len(name_diffs)}):")
for d in name_diffs[:20]:
    print(" ", d)
