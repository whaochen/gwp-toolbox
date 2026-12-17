# IPCC AR4 / AR5 / 環境部 113 公告 / AR6（3 版本）GWP 對照查詢與引用指南系統

獨立純靜態工具箱（零後端、繁體中文 UI、支援深／淺色模式），所有數值、定義、異動說明與引用格式均嚴格遵循「零捏造與逐句溯源（Strict Provenance）」原則，直接萃取自 `refs/gwp/` 本地權威參考檔與官方連結。

## 目錄結構

- `index.html`：雙分頁主頁（GWP 跨版本對照查詢系統 `#query` ／ 指南與版本依據 `#guide`）
- `src/styles.css`、`src/app.js`：前端介面與互動查詢邏輯（支援搜尋、別名、分類、快速篩選、詳情抽屜、一鍵複製引用句、CSV 匯出）
- `src/data/citations.json`：8 份權威來源清單
- `src/data/gwp_master.json`：6 版本合併主資料（292 筆溫室氣體條目）
- `data/audit/extraction_report.md`：來源萃取筆數、Errata p.5–14 核對與 `needs_manual_check` 稽核報告
- `scripts/`：資料下載、解析、合併與 12 筆 Golden Test 驗證腳本（`verify_gwp.py`）
- `refs/gwp/`：原始官方 PDF 與環境部 ODS 參考檔案

## 本地啟動與獨立發布

本專案為純靜態站點，可直接部署至 Cloudflare Pages、GitHub Pages、Netlify 或任何靜態檔案伺服器（根目錄設為 `gwp-toolbox/` 即可）。

本地預覽：
```bash
cd gwp-toolbox
python -m http.server 8080
```
開啟 `http://localhost:8080` 即可使用。

執行資料驗證（12 筆 Golden Test + 引用完整性）：
```bash
python scripts/verify_gwp.py
```
