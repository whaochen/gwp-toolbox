# 自動化測試與瀏覽器回歸測試報告（TEST_REPORT.md）

- **執行日期**：2026-12-17
- **測試環境**：Windows PowerShell 5.1 / Python 3.12.10 / Node.js / 本機靜態伺服器 `http://localhost:8080`

## 1. 命令列自動化測試實測結果

| 測試命令 | 退出碼 | 通過 / 總數 | 涵蓋測試項目 |
|---|---:|---|---|
| `python gwp-toolbox\scripts\reparse_ghgp_2024.py` | `0` | 258 列 / 0 警告 | P0-01 X 座標精準分欄，10 項 CFC/HCFC/PFC-C-318 全數命中 |
| `python gwp-toolbox\scripts\build_gwp_master.py` | `0` | 382 項目 / 0 臺灣混合冷媒差異 | 全庫重建、330 組混合冷媒 `Decimal` 重算、2,292 筆差異對帳 |
| `python gwp-toolbox\scripts\test_audit_suite.py` | `0` | **13 / 13 PASS** (0 FAIL) | T01, T02, T03, T04, T05, T06, T07, T08, T09, T10, T11, T12, T17 |
| `python gwp-toolbox\scripts\verify_gwp.py` | `0` | **14 / 14 PASS** (12 Golden + Citation + 297/297) | 12 筆 Golden Tests + 382 筆 `citation_id` 完整性 + 297/297 代碼表覆蓋率 |
| `node --check gwp-toolbox\src\app.js` | `0` | PASS | ES Module 語法零錯誤 |

### 獨立測試抓出並修復之真值差異（T08）
- 初次執行 `test_audit_suite.py` 時，T08 實測直接讀取原始 `溫室氣體排放量清冊表單(範例)_服務業V3.ods` 工作表 `化石燃料表(參考)`，發現實際為 **291 筆**（`固定燃燒` 72、`移動燃燒` 72、`製程` 72、`逸散` 72、`外購蒸汽` 2、`外購電力` 1），修正了先前漏計 R2/R3 致誤寫為 289 筆（固定燃燒 70 筆）之錯誤，重跑後 13/13 全數 PASS。

## 2. 瀏覽器實機回歸測試（T13–T16）

- **測試網址**：`http://localhost:8080/#query`、`http://localhost:8080/#guide`
- **Console / JS Errors**：**`0`**
- **截圖證據**：`audit/browser_regression_screenshot.png`

| 實測項目 | 預期結果 | 實測結果 | 狀態 |
|---|---|---|---|
| 首頁載入與統計卡 | 382 項目（物質 316・混合 55・情境 4・代碼 7）、異常 4 | 完全相符 | PASS |
| 試算器：`R-410A` × 1 kg（環境部 / AR5） | `1,923.5 kgCO2e (1.9235 tCO2e)` | `1,923.5 kgCO2e (1.9235 tCO2e)` | PASS |
| 試算器：`R-407C` × 1 kg（AR6 Errata v7） | `1,837.79 kgCO2e (1.83779 tCO2e)` | `1,837.79 kgCO2e (1.83779 tCO2e)` | PASS |
| 試算器負面測試：`R-406A` (110%) | 阻擋計算並顯示 110% 錯誤 | 顯示 `⛔ 計算阻擋：R-406A 原表組成比例合計為 110%` | PASS |
| 試算器負面測試：負值 `-5 kg` | 阻擋計算 | 顯示 `⛔ 輸入阻擋：必須為大於或等於 0 的有限數值` | PASS |
| 搜尋 `CFC-11` 與詳情抽屜 | AR4=`4,750`、AR5=`4,660`、環境部紅字「停用」 | 完全相符，抽屜開關正常 | PASS |
| 指南分頁（`#guide`）與深色模式 | 5 章節、化石燃料表 291 筆、6 引用範本、11 來源、深色模式正常 | 全部正常渲染，桌面版無版面崩壞（窄螢幕表格有水平捲軸） | PASS |
