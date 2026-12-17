import os, json, re, pymupdf

PDF_PATH = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp\GWP值-2024年8月.pdf"
OUT_PATH = r"d:\Projects\ghg-inventory-system\gwp-toolbox\data\audit\parsed_ghgp_2024_clean.json"

doc = pymupdf.open(PDF_PATH)

def parse_gwp_val(s):
    s = s.strip()
    if not s or s.upper() in ("N/A", "NA", "-", "—"):
        return None
    s_clean = s.replace(",", "").replace(" ", "")
    if re.match(r"^[<>]\d+(\.\d+)?$", s_clean):
        return s_clean
    try:
        f = float(s_clean)
        return int(f) if f.is_integer() and "." not in s_clean else f
    except ValueError:
        return s

rows_out = []
cur_cat = "Major Greenhouse Gases"

for pno in range(2, len(doc) + 1):
    page = doc[pno - 1]
    words = page.get_text("words")  # (x0, y0, x1, y1, word, block, line, word_no)
    # Detect header x boundaries on this page
    # Find x0 of "Chemical" (header), "Fourth", "Fifth", "Sixth"
    x_formula = x_ar4 = x_ar5 = x_ar6 = None
    header_y_max = 0
    for w in words:
        txt = w[4]
        if txt == "Chemical" and w[1] < 160:
            x_formula = w[0] - 8
        elif txt == "Fourth" and w[1] < 160:
            x_ar4 = w[0] - 8
            header_y_max = max(header_y_max, w[3])
        elif txt == "Fifth" and w[1] < 160:
            x_ar5 = w[0] - 8
            header_y_max = max(header_y_max, w[3])
        elif txt == "Sixth" and w[1] < 160:
            x_ar6 = w[0] - 8
            header_y_max = max(header_y_max, w[3])
    if x_formula is None:
        x_formula = 230
    if x_ar4 is None:
        x_ar4 = 360
    if x_ar5 is None:
        x_ar5 = 430
    if x_ar6 is None:
        x_ar6 = 500
    # Wait for full header block (including "(AR4)", "(AR5)", "(AR6)")
    for w in words:
        if w[4] in ("(AR4)", "(AR5)", "(AR6)") and w[1] < 170:
            header_y_max = max(header_y_max, w[3])

    # Group body words into horizontal rows by y-center (tolerance 3.5 pt)
    body_words = [w for w in words if w[1] > header_y_max + 2 and w[1] < 735]
    body_words.sort(key=lambda w: (round(w[1], 1), w[0]))

    lines = []
    for w in body_words:
        yc = (w[1] + w[3]) / 2
        if lines and abs(yc - lines[-1]["yc"]) <= 4.0:
            lines[-1]["words"].append(w)
        else:
            lines.append({"yc": yc, "words": [w]})

    # Merge multi-line wrapped names/formulas: if a line has ONLY name or formula and no GWP, and next/prev?
    # Actually let's bucket each line's words into 5 columns: name, formula, ar4, ar5, ar6
    page_items = []
    for ln in lines:
        ln["words"].sort(key=lambda w: w[0])
        cols = {"name": [], "formula": [], "ar4": [], "ar5": [], "ar6": []}
        for w in ln["words"]:
            xc = (w[0] + w[2]) / 2
            if xc < x_formula:
                cols["name"].append(w[4])
            elif xc < x_ar4:
                cols["formula"].append(w[4])
            elif xc < x_ar5:
                cols["ar4"].append(w[4])
            elif xc < x_ar6:
                cols["ar5"].append(w[4])
            else:
                cols["ar6"].append(w[4])
        item = {k: " ".join(v).strip() for k, v in cols.items()}
        full_txt = " ".join(w[4] for w in ln["words"])
        if full_txt.startswith("Additional notes:") or full_txt.startswith("dads dsa"):
            break
        if full_txt.startswith("* ") or full_txt.startswith("a ") or full_txt.startswith("b ") or full_txt.startswith("c ") or full_txt.startswith("Source:"):
            continue
        # Category header row: centered or spans across name/formula with no GWP and no formula-like tokens
        if not item["ar4"] and not item["ar5"] and not item["ar6"] and (
            full_txt in (
                "Major Greenhouse Gases",
                "Hydrofluorocarbons (includes unsaturated hydrofluorocarbons)*",
                "Perfluorocarbons (includes unsaturated perfluorocarbons)",
                "Chlorofluorocarbons",
                "Hydrochlorofluorocarbons (includes unsaturated hydrochlorofluorocarbons)*",
                "Chlorocarbons and Hydrochlorocarbons",
                "Bromocarbons, Hydrobromocarbons and Halons",
                "Fully Fluorinated Species",
                "Halogenated Alcohols, Ethers, Furans, Aldehydes and Ketones",
                "Miscellaneous Compounds",
            ) or full_txt.startswith("Hydrofluorocarbons") or full_txt.startswith("Perfluorocarbons") or full_txt.startswith("Hydrochlorofluorocarbons") or full_txt.startswith("Halogenated Alcohols")
        ):
            cur_cat = full_txt
            continue

        # Check if continuation line of previous item (wrapped long name or formula, no GWP values)
        if page_items and not item["ar4"] and not item["ar5"] and not item["ar6"]:
            prev = page_items[-1]
            if item["name"]:
                prev["name"] = (prev["name"] + " " + item["name"]).strip()
            if item["formula"]:
                prev["formula"] = (prev["formula"] + item["formula"]).strip()
            continue

        item["page"] = pno
        item["category"] = cur_cat
        page_items.append(item)

    for it in page_items:
        name = re.sub(r"\s+[a-c]$", "", it["name"]).strip()
        if not name or not it["formula"]:
            continue
        ar4 = parse_gwp_val(it["ar4"])
        ar5 = parse_gwp_val(it["ar5"])
        ar6 = parse_gwp_val(it["ar6"])
        # Validate no chemical formula leaked into GWP columns!
        for col_k, col_v in (("ar4", ar4), ("ar5", ar5), ("ar6", ar6)):
            if isinstance(col_v, str) and not re.match(r"^[<>]\d+(\.\d+)?$", col_v):
                print(f"  [WARN] P{pno} {name} {col_k}={col_v}")
        rows_out.append({
            "page": pno,
            "category": it["category"],
            "name": name,
            "formula": it["formula"],
            "ar4": ar4,
            "ar5": ar5,
            "ar6": ar6,
        })

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(rows_out, f, ensure_ascii=False, indent=2)

print(f"Clean GHGP 2024 parsed: {len(rows_out)} rows")
# Verify P0-01 regression cases!
check_names = ["CFC-11", "CFC-12", "CFC-13", "CFC-113", "CFC-114", "CFC-115", "HCFC-22", "HCFC-141b", "HCFC-142b", "PFC-C-318"]
for cn in check_names:
    hits = [r for r in rows_out if r["name"].startswith(cn)]
    print(f"  {cn}: {hits}")
