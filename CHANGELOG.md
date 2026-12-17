# Changelog — GWP 跨版本對照查詢與引用指南系統

## [2.0.0] - 2026-12-17（全面修正與自我稽核發布）

### 重大缺陷修復（P0）
- **P0-01**：新增 X 座標精準分欄解析器 `scripts/reparse_ghgp_2024.py`，徹底根除基準版 35 筆 AR4 欄位誤植化學式與 AR5 欄位位移問題（`CFC-11`~`HCFC-142b` 等全部恢復正確數值，並補齊 `PFC-C-318` AR4 `10,300` / AR5 `9,540`）。
- **P0-02**：核實 `R-406A` 110% (`55.0/14.0/41.0`) 源自環境部服務業 V3 ODS R53 原文；保留原文並標記 `composition_valid=false` 阻擋計算，另列 ASHRAE 34 標準組成 `55.0/4.0/41.0`。
- **P0-03**：嚴格隔離 IPCC AR6 WGI Errata v7 p.7 三筆疑似排版異常（`HFO-1123`、`HFO-1132a`、`HFO-1141`），設定 `calculation_eligible=false`，阻擋試算器使用並於引用句及 CSV 明確標記。
- **P0-04**：分離科學 GWP、臺灣法定認列與表單狀態（`value_kind`、`availability_status`、`calculation_eligible`）；`HCFC-22`/`CFC-12` 保留完整科學 GWP；未辨識冷媒 `190239` 標記 `moenv_unidentified` 不可計 0；補齊《氣候變遷因應法》第 3 條原文。
- **P0-05 & P0-06**：修訂甲烷 114 年度起資訊平台適用規則、校正化石燃料表(參考)為實測真值 291 筆（固定燃燒 72 筆）、限定 WGIII `6Cb1`/`6D` 為 EDGAR 全球資料集處理原則。

### 功能與資料完整性升級（P1）
- **混合冷媒重算與試算器**：全部 55 種混合冷媒（含新增 `R-448A`、`R-449A`、`R-452A`、`R-454B`、`R-513A`）採 Python `Decimal` 精準重算 6 版本／制度（330 組，臺灣法定重算與 AN 欄 0 筆差異）；新增前端排放量試算器（含負值、NaN、110%、異常隔離阻擋）。
- **物質識別與分類校正**：合併 `R507`/`R-507A` 為 `r507a`（保留雙代碼 `GG1811 / GG1878`）；校正 `R-506` (`HCFC-31`)、`R-600a` (`C4H10 / (CH3)3CH`)；修正 `PFPMIE` 與 `(e)-1-chloro-2-fluoroethene` 誤分至混合冷媒之問題。
- **來源存證與稽核交付物**：產出 `audit/SOURCE_REGISTER.json`（含 SHA-256）、`audit/GWP_VALUE_RECONCILIATION.csv`、`audit/BLEND_RECALCULATION.csv`、`audit/CLAIM_VERIFICATION.csv`、`audit/TEST_REPORT.md`、`audit/UNRESOLVED_ISSUES.md`、`audit/GWP_AUDIT_REPORT.md`。

## [1.0.0] - 2026-12-17（初始建置）
- 建立純靜態雙分頁 GWP 對照查詢與引用指南工具箱初版。
