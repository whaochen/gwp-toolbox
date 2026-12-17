# 未解決項目、原始來源限制與風險清單（UNRESOLVED_ISSUES.md）

本文件嚴格遵循零捏造原則，忠實記錄所有尚未完全解決之原始來源異常、待補第一手檔案與外部限制。

| ID | 類別 | 影響範圍 | 現況與原因 | 系統隔離措施 | 建議下一步 |
|---|---|---|---|---|---|
| `UI-01` | 原始官方文件異常（P0-03） | `HFO-1123`、`HFO-1132a`、`HFO-1141` 之 `AR6 WGI Errata v7 (2025)` 欄位 | `IPCC_AR6_WGI_Errata.pdf` Version 7 (2025-10-07) p.7 原圖中，此 3 列之 AGWP/GWP 欄位疑似排版複製貼上誤植為上方 3 列（2780 / 880 / 1540），惟同列 GTP-100 仍為正常值。IPCC 尚未發布 Version 8 更正。 | 已設 `calculation_eligible: false`、`availability_status: "needs_manual_check"`；試算器阻擋計算、引用句強制加註警示、CSV 明確匯出 `Errata_Calculation_Eligible=false`。 | 持續追蹤 IPCC AR6 WGI Errata 後續版本（v8+），若官方更正再新增版本鏈紀錄。 |
| `UI-02` | 原始官方表單錯誤（P0-02） | `R-406A` (`GG1848`) 環境部清冊表單組成 | `溫室氣體排放量清冊表單(範例)_服務業V3.ods` 工作表 `代碼表(參考)` R53 原文記載 `HCFC-22/HC-600a/HCFC-142b (55.0/14.0/41.0)`，質量百分比合計 **110.0%**（ASHRAE 34 標準組成為 `55.0/4.0/41.0 = 100.0%`）。 | 保留官方原文不靜默覆寫，設 `composition_valid: false`、`verification_status: "needs_manual_check"`；試算器與重算腳本強制阻擋 110% 計算，並於詳情抽屜顯示 ASHRAE 34 標準對照。 | 待環境部後續版本清冊表單修正 R53 原文後再同步更新。 |
| `UI-03` | 來源單篇連結待補（P0-05） | `C-MOENV-NEWS-CH4`（環境部甲烷／石化甲烷修正新聞稿） | 已透過外部搜尋核對公告主旨、適用年度（114 年度盤查資料起）與原則，且於 `服務業V3.ods` 化石燃料表(參考) 291 筆實測驗證完全吻合；惟單篇新聞稿之確切 `Record_ID` 與發文日期尚未直接擷取原網頁 HTML。 | `SOURCE_REGISTER.json` 與 `citations.json` 誠實標記 `verification_status: "needs_manual_check"`，不以新聞列表頁冒充已驗證單篇公告。 | 由使用者或可連外瀏覽器補齊該篇新聞稿確切 `Record_ID`、發文日期與公告原文存檔。 |
| `UI-04` | 第一手科學報告存證待補（P1-11） | `AR4 (2007)`、`AR5 (2013)` 原始 PDF | 目前 AR4/AR5 科學值係由本地 `GWP值-2024年8月.pdf`（GHG Protocol v2.0 彙整表，X 座標精準解析）與環境部 `113 附表四`（AR5）交叉核對；尚未下載 IPCC AR4 WGI Ch.2 Table 2.14 與 AR5 WGI Ch.8 Table 8.A.1 第一手 PDF 至本地計算 SHA-256。 | 所有數值來源皆誠實標註為 `C-GHGP-2024`（二次彙整）或 `C-MOENV-113`，不冒充為 AR4/AR5 第一手 PDF 直接解析。 | 下載 IPCC AR4 WGI Ch.2 與 AR5 WGI Ch.8 官方 PDF 至 `refs/gwp/` 並補做第一手對照。 |
| `UI-05` | 跨報告數值未解差異（任務書第 5 節） | `c-C4F8 (PFC-C-318)` 在 AR6 WGI SM (`10,200`, 3200 yr) vs AR6 WGIII Table 9 (`13,902`, 3000 yr) | 實測兩份 IPCC 官方原文確有此顯著差異，但兩份原文均未說明原因。 | 兩表原值均原樣保留，並於詳情與指南中誠實標註「差異原因原文未明示，待解」，不自行推論。 | 待 IPCC 官方後續勘誤或技術說明釋疑。 |
