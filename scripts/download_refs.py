import os
import urllib.request
import ssl

OUT_DIR = r"d:\Projects\ghg-inventory-system\gwp-toolbox\refs\gwp"
os.makedirs(OUT_DIR, exist_ok=True)

FILES = [
    (
        "氣候變遷專有名詞手冊.pdf",
        "https://service.cca.gov.tw/File/Get/cca/zh-tw/jOcI8bQFGSbDXdc",
    ),
    (
        "GWP值-2024年8月.pdf",
        "https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf",
    ),
    (
        "IPCC_AR6_WGI_Chapter07_SM(GWP 16頁).pdf",
        "https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07_SM.pdf",
    ),
    (
        "IPCC_AR6_WGI_Errata.pdf",
        "https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Errata.pdf",
    ),
    (
        "IPCC_AR6_WGIII_Annex-II(第11頁).pdf",
        "https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_Annex-II.pdf",
    ),
]

ctx = ssl.create_default_context()
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

for filename, url in FILES:
    dest = os.path.join(OUT_DIR, filename)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print(f"SKIP (exists): {filename} ({os.path.getsize(dest)} bytes)")
        continue
    print(f"Downloading {filename} from {url} ...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=60) as resp:
            data = resp.read()
        with open(dest, "wb") as f:
            f.write(data)
        print(f"OK: {filename} ({len(data)} bytes)")
    except Exception as e:
        print(f"FAIL: {filename} -> {e}")
