# GWP 權威來源萃取與稽核報告（extraction_report.md）

## 1. 來源盤點與萃取筆數統計

| Citation ID | 來源文件 | 本地檔名 | 萃取方式 | 萃取筆數 / 範圍 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `C-CCA-GLOSSARY` | 環境部《氣候變遷專有名詞手冊》(112年3月) | `氣候變遷專有名詞手冊.pdf` | PyMuPDF 向量文字萃取 | p.7 (`CO2e`)、p.14 (`GWP`) 定義全文 | `verified` |
| `C-MOENV-113` | 環境部《113年2月5日公告溫室氣體排放係數》 | `113年2月5日公告溫室氣體排放係數.ods` | ODS XML 直接解析 (`附表四`) | 共 66 種氣體（數值 51 筆、`<1` 定性 16 筆）＋ 註 1～註 4 | `verified` |
| `C-MOENV-CODES` | 環境部《溫室氣體盤查作業相關代碼檔V2》 | `溫室氣體盤查作業相關代碼檔V2.ods` | ODS XML 直接解析 (`代碼表` 附表十) | 297 筆原(燃)物料與氣體代碼 | `verified` |
| `C-GHGP-2024` | GHG Protocol *Global Warming Potential Values* (v2.0, Aug 2024) | `GWP值-2024年8月.pdf` | PyMuPDF 表格萃取 (p.1–10) | 265 筆氣體 (AR4 / AR5 / AR6) ＋ p.1 CH₄ 指引 | `verified` |
| `C-IPCC-AR6-WGI-SM` | IPCC AR6 WGI Chapter 7 SM (2021) | `IPCC_AR6_WGI_Chapter07_SM(GWP 16頁).pdf` | PyMuPDF 表格萃取 (p.16–27) | 249 筆氣體 (`Table 7.SM.7` 原版全表) | `verified` |
| `C-IPCC-AR6-WGI-ERRATA` | IPCC AR6 WGI Errata (Version 7, Oct 2025) | `IPCC_AR6_WGI_Errata.pdf` | p.3–4 向量文字 ＋ p.5–14 高解析度原圖視覺萃取與原表 249 列比率交叉核對 | `Table 7.15` (8 列) ＋ `Table 7.SM.7` 全表 249 筆氣體 | `verified` (含 3 筆原圖排版異常標記) |
| `C-IPCC-AR6-WGIII-AII` | IPCC AR6 WGIII Annex II (2022) | `IPCC_AR6_WGIII_Annex-II(第11頁).pdf` | PyMuPDF 向量文字與表格萃取 | `Table 9` (26 種氣體，含 CH₄ 三分類)、Sec. A.II.8 & A.II.9.2 | `verified` |

## 2. 主資料表（`src/data/gwp_master.json`）合併統計

- **總收錄氣體／條目數**：**354** 筆（含 CO₂、CH₄ 4 種情境分類、N₂O 與所有聯集氟化／鹵化溫室氣體）
- **環境部 113 公告（附表四）狀態統計**：
  - 已列數值：**51** 筆
  - `<1`（僅需定性，註 2）：**16** 筆
  - 未列入（註 3，得引用 IPCC 最新版次）：**62** 筆

## 3. Errata p.5–14 高解析度圖片萃取品質與 `needs_manual_check` 清單

- **原圖品質**：`IPCC_AR6_WGI_Errata.pdf` p.5–14 嵌入之 10 張原圖皆為高解析度橫向圖檔（約 `2930 × 2100 px`），文字與小數點極為清晰，無需低精度 OCR；經逐頁視覺萃取並與原版 `Table 7.SM.7` 共 249 列逐筆執行名稱與數值比率（預期約 `0.962`）交叉檢核，全數 249 列順序與名稱 100% 對齊。
- **發現之 IPCC 原檔排版異常（標記 `needs_manual_check`，共 3 筆）**：

| 頁碼 | 氣體名稱 | 化學式 | 原版 SM GWP-100 | Errata v7 p.7 原圖顯示值 | 異常原因說明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| p.7 | `HFO-1123` | `CHF=CF2` | `0.005` | `2780` | IPCC Errata v7 p.7 原圖 AGWP/GWP 欄位疑排版複製貼上誤植為上方 `HFC-329p` 之數值（同列 GTP-100 為正常值 `0.001`） |
| p.7 | `HFO-1132a` | `CH2=CF2` | `0.052` | `880` | IPCC Errata v7 p.7 原圖 AGWP/GWP 欄位疑排版複製貼上誤植為上方 `HFC-365mfc` 之數值（同列 GTP-100 為正常值 `0.009`） |
| p.7 | `HFO-1141` | `CH2=CHF` | `0.024` | `1540` | IPCC Errata v7 p.7 原圖 AGWP/GWP 欄位疑排版複製貼上誤植為上方 `HFC-43-10mee` 之數值（同列 GTP-100 為正常值 `0.004`） |

- **額外發現之實質修正（非排版異常，已確認原圖無誤）**：
  - `HFO-1225ye(Z)`：`0.344 → 0.005`（Errata v7 p.7）
  - `HFO-1225ye(E)`：`0.118 → 0.051`（Errata v7 p.7）
  - `HFO-1234ze(Z)`：`0.315 → 0.023`（Errata v7 p.7）
  - `HFO-1234ze(E)`：`1.37 → 0.332`（Errata v7 p.7）

## 4. `SF6` 跨版本差異實測核對結果

| 來源版本 | 實測大氣壽命 (yr) | 實測 GWP-100 | 差異原因（均直接源自官方原文） |
| :--- | :--- | :--- | :--- |
| `AR4 (2007)` (GHGP 2024 p.2) | 3,200 | `22,800` | AR4 評估參數 |
| `AR5 (2013)` / `MOENV 113 附表四` | 3,200 | `23,500` | AR5 WGI Table 8.A.1 |
| `AR6-WGI SM Table 7.SM.7 (2021)` / `GHGP 2024 p.2` | **1,000** | **`24,300`** | Table 7.SM.7 表頭明載：`For SF6 the assessed lifetime from Section 2.2.4.3 is used`（採 1,000 年壽命，非 Hodnebrog et al. 2020 之 3,200 年） |
| `AR6-WGIII Annex II Table 9 (2022)` | **3,200** | **`25,184`** | Table 9 p.11 (印刷 p.1831) 實測記載壽命為 `3200` yr，因而 GWP-100 為 `25,184`（較 WGI Table 7.SM.7 高約 3.64%） |
| `AR6-WGI Errata v7 (2025/10/07)` p.9 | **1,000** | **`23,500`** | 沿用 1,000 yr 壽命，因 CO₂ 輻射效率由 `1.33e-5` 修正為 `1.39e-5 W m⁻² ppb⁻¹`（AGWP-100 CO₂ 由 `0.0895` 升為 `0.093`），致 GWP-100 由 `24,300` 下修為 `23,500` |
