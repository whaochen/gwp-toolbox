let CITATIONS = {};
let CITATIONS_LIST = [];
let MASTER = [];
let FILTERED = [];

const state = {
  tab: "query",
  search: "",
  category: "all",
  quickFilter: "all",
};

const CITATION_TEMPLATES = [
  {
    title: "1. IPCC AR4 (2007)",
    cid: "C-GHGP-2024",
    url: "https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf",
    zh: "本盤查作業所採用之 100 年期溫暖化潛勢（GWP100）數值，係依據聯合國政府間氣候變化專門委員會（IPCC）第四次評估報告（AR4, 2007）第一工作組報告（WGI）Table 2.14（並參照 GHG Protocol Global Warming Potential Values v2.0, Aug 2024 彙整對照表）。",
    en: "100-year Global Warming Potential (GWP100) values are sourced from IPCC Fourth Assessment Report (AR4), Working Group I (Forster et al., 2007, Table 2.14), as compiled in GHG Protocol, Global Warming Potential Values (Version 2.0, August 7, 2024).",
  },
  {
    title: "2. IPCC AR5 (2013/2014)",
    cid: "C-GHGP-2024",
    url: "https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20%28August%202024%29.pdf",
    zh: "本盤查作業所採用之 100 年期溫暖化潛勢（GWP100）數值，係依據 IPCC 第五次評估報告（AR5, 2013）第一工作組報告（WGI）Chapter 8, Table 8.A.1（不含氣候-碳循環回饋值；非化石甲烷為 28，石化甲烷為 30）。",
    en: "100-year Global Warming Potential (GWP100) values are sourced from the Working Group I contribution to the Fifth Assessment Report of the IPCC (AR5, 2013), Chapter 8: Anthropogenic and Natural Radiative Forcing, Table 8.A.1 (Myhre et al., 2013).",
  },
  {
    title: "3. 臺灣環境部 113/2/5 公告（附表四）暨 114 年度起資訊平台甲烷修正",
    cid: "C-MOENV-113",
    url: "https://ghgregistry.moenv.gov.tw/epa_ghg/Downloads/FileDownloads.aspx?Type_ID=6",
    zh: "本盤查清冊之溫暖化潛勢（GWP）係依據環境部中華民國 113 年 2 月 5 日環部授氣字第 1139101231 號公告《溫室氣體排放係數》附表四（資料來源為 IPCC AR5, 2013 WGI Chapter 8, Table 8.A.1）。甲烷適用依環境部資訊平台公告修正（自 114 年度盤查資料起，並實作於清冊表單《化石燃料表(參考)》）：化石燃料之「製程」與「逸散」排放源採石化甲烷（30），「固定燃燒」與「移動燃燒」採一般甲烷（28）；標示「<1」者依附表四註 2 僅需定性揭露；附表四未列者依註 3 引用 IPCC 最新版次評估報告之 GWP（若引用代碼表 AN/AO 欄標示者，註明其來源版本）。",
    en: "GWP100 values follow Taiwan Ministry of Environment (MOENV) Announcement No. 1139101231 (February 5, 2024), Greenhouse Gas Emission Factors, Appendix 4 (sourced from IPCC AR5 WGI Ch. 8, Table 8.A.1). For CH4 in Taiwan's GHG Registry (effective from the 2025/114 inventory year per MOENV platform notice and Service V3 template 'Fossil Fuel Reference Table'): fossil fuel process and fugitive sources use fossil CH4 (30), while stationary and mobile combustion sources use non-fossil CH4 (28). Substances marked '<1' are qualitative only (Note 2); unlisted gases follow Note 3.",
  },
  {
    title: "4. AR6 WGI 原版 (2021) / GHG Protocol (2024)",
    cid: "C-IPCC-AR6-WGI-SM",
    url: "https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07_SM.pdf",
    zh: "本盤查作業採用 IPCC 第六次評估報告（AR6, 2021）第一工作組（WGI）Chapter 7 Table 7.15 及 Supplementary Material Table 7.SM.7 之 GWP100 原版數值（亦對應 GHG Protocol Global Warming Potential Values v2.0, August 7, 2024；甲烷燃燒源依 GHG Protocol 指引採非化石值 27.0 以避免與 CO2 排放係數重複計算）。",
    en: "GWP100 values are taken from IPCC Sixth Assessment Report (AR6, 2021), Working Group I, Chapter 7, Table 7.15 and Supplementary Material Table 7.SM.7 (Forster et al., 2021), consistent with GHG Protocol, Global Warming Potential Values (Version 2.0, August 7, 2024).",
  },
  {
    title: "5. AR6 WGIII Annex II Table 9 (2022)",
    cid: "C-IPCC-AR6-WGIII-AII",
    url: "https://doi.org/10.1017/9781009157926.021",
    zh: "本報告採用 IPCC AR6 第三工作組（WGIII, 2022）Annex II Table 9（p.1831）之 GWP100 數值（包含 CH4 三分類：生質 27.0、化石燃燒 27.0、化石逸散與製程 29.8，以及未四捨五入之細部有效位數；註：Table 9 之 SF6 採 3,200 年壽命為 25,184）。",
    en: "IPCC, 2022: Annex II: Definitions, Units and Conventions [Al Khourdajie, A., R. van Diemen, W.F. Lamb, M. Pathak, A. Reisinger, S. de la Rue du Can, et al. (eds.)]. In Climate Change 2022: Mitigation of Climate Change. Contribution of Working Group III to the Sixth Assessment Report of the IPCC. Cambridge University Press, Cambridge, UK and New York, NY, USA, Table 9 (p. 1831). doi: 10.1017/9781009157926.021",
  },
  {
    title: "6. AR6 WGI Errata Version 7 (2025/10/07 勘誤修正版)",
    cid: "C-IPCC-AR6-WGI-ERRATA",
    url: "https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Errata.pdf",
    zh: "本報告採用 IPCC AR6 第一工作組（WGI）《Climate Change 2021: The Physical Science Basis》Table 7.15 及 Supplementary Material Table 7.SM.7 之 GWP100 數值（含 2025 年 10 月 7 日發布之 Errata Version 7 勘誤修正版，已反映 Section 7.6.1.1 輻射效率修正後之下修值，如 CH4-fossil 28.1、CH4-non fossil 25.3、N2O 267、SF6 23,500）。",
    en: "GWP100 values are sourced from IPCC AR6 WGI (2021), Chapter 7 Table 7.15 and Supplementary Material Table 7.SM.7, incorporating the official IPCC AR6 WGI Errata (Version 7, October 7, 2025; p. 3 & pp. 5–14) following the Section 7.6.1.1 radiative efficiency calculation correction.",
  },
];

function fmtVal(obsOrVal) {
  const isObj = obsOrVal && typeof obsOrVal === "object" && "value" in obsOrVal;
  const val = isObj ? obsOrVal.value : obsOrVal;
  const kind = isObj ? obsOrVal.value_kind : null;
  const elig = isObj ? obsOrVal.calculation_eligible : true;
  const status = isObj ? obsOrVal.availability_status : null;

  if (val === "not_in_source" || val === null || val === undefined) {
    return `<span class="val-missing">來源未收錄</span>`;
  }
  if (status === "needs_manual_check" || elig === false && typeof val === "number") {
    return `<span class="val-non-numeric" title="原始文件疑似異常，已隔離不進正式試算">${val.toLocaleString("en-US", { maximumFractionDigits: 4 })} ⚠</span>`;
  }
  if (typeof val === "number") {
    const s = val.toLocaleString("en-US", { maximumFractionDigits: 4 });
    if (kind === "derived_value") {
      return `<div>${s}</div><div style="font-size:10.5px; color:var(--accent); font-weight:500;" title="依成分質量比加權計算之衍生值（原表未直接收錄）">衍生計算值</div>`;
    }
    return s;
  }
  return `<span class="val-non-numeric">${escapeHtml(String(val))}</span>`;
}

function fmtMoenvCell(m) {
  if (!m) return `<span class="badge-not-listed">未列</span>`;
  if (m.status === "listed") {
    const valStr = typeof m.value === "number" ? m.value.toLocaleString("en-US") : escapeHtml(String(m.value));
    const star = m.note && m.note.includes("註1") ? `<sup title="註1：適用於化石燃料所排放之甲烷">註1</sup>` : "";
    return `${valStr}${star}`;
  }
  if (m.status === "qualitative_lt1") {
    return `<span class="badge-qual" title="註2：「<1」表僅需定性">&lt;1 (定性)</span>`;
  }
  if (m.status === "moenv_cited_ipcc_latest") {
    const valStr = typeof m.value === "number" ? m.value.toLocaleString("en-US", { maximumFractionDigits: 4 }) : escapeHtml(String(m.value));
    return `<div><strong>${valStr}</strong></div><div style="font-size:11px; color:var(--primary); font-weight:500;" title="${escapeHtml(m.note || "")}">非屬附表四・引IPCC最新</div>`;
  }
  if (m.status === "moenv_blend") {
    const valStr = typeof m.value === "number" ? m.value.toLocaleString("en-US", { maximumFractionDigits: 4 }) : escapeHtml(String(m.value));
    const sub = m.note && m.note.includes("非氣候法") ? "混合冷媒（非氣候法計0）" : "代碼表混合冷媒";
    return `<div><strong>${valStr}</strong></div><div style="font-size:11px; color:var(--text-subtle); font-weight:500;" title="${escapeHtml(m.note || "")}">${sub}</div>`;
  }
  if (m.status === "moenv_unidentified") {
    return `<div><span class="badge-qual" title="${escapeHtml(m.note || "")}">停用（待辨識）</span></div><div style="font-size:10.5px; color:var(--non-numeric); margin-top:2px;">不可自動計 0</div>`;
  }
  if (m.status === "moenv_disabled") {
    const label = m.value === "0" ? "0 (非氣候法)" : "停用";
    const sub = m.note && m.note.includes("未能辨識") ? "未辨識冷媒" : "非氣候法清冊排除";
    return `<div><span class="badge-qual" title="${escapeHtml(m.note || "")}">${label}</span></div><div style="font-size:10.5px; color:var(--non-numeric); margin-top:2px;">${sub}</div>`;
  }
  return `<span class="badge-not-listed" title="附表四與代碼表皆未列（依附表四註3得引用 IPCC 最新版次評估報告之 GWP）">未列</span>`;
}

function fmtDiffStatus(r) {
  const badges = [];
  if (r.verification_status === "needs_manual_check") {
    badges.push(`<span class="badge-warn" title="IPCC Errata v7 p.7 原圖疑有排版誤植，需人工核對">⚠ 需人工核對</span>`);
  } else if (typeof r.errata_delta_pct === "number" && r.errata_delta_pct !== 0) {
    const sign = r.errata_delta_pct > 0 ? "+" : "";
    badges.push(`<span class="badge-delta-down" title="AR6-WGI 原版 → 2025 Errata 變動幅度">Errata ${sign}${r.errata_delta_pct}%</span>`);
  }
  if (r.moenv_platform) {
    if (r.moenv_platform.an_gwp === "停用") {
      badges.push(`<span class="badge-qual" title="${escapeHtml(r.moenv_platform.ao_note || "代碼表(參考) AN欄標示停用")}">表單:停用</span>`);
    } else if (r.moenv_platform.ao_note && r.moenv_platform.ao_note.includes("引用IPCC最新版次")) {
      badges.push(`<span class="badge-qual" title="${escapeHtml(r.moenv_platform.ao_note)}">表單引AR6:${escapeHtml(r.moenv_platform.an_gwp)}</span>`);
    }
  }
  if (r.id === "sf6") {
    badges.push(`<span class="badge-qual" title="WGIII Table 9 (3200 yr) vs WGI SM (1000 yr)">壽命差異</span>`);
  }
  if (!badges.length) {
    return `<span class="val-missing">—</span>`;
  }
  return badges.join(" ");
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  setTimeout(() => el.classList.remove("show"), 2200);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    showToast("已複製到剪貼簿");
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    showToast("已複製到剪貼簿");
  }
}

function openCitationModal(cid) {
  const c = CITATIONS[cid];
  if (!c) return;
  document.getElementById("cite-modal-title").textContent = `[${c.citation_id}] ${c.title}`;
  document.getElementById("cite-modal-body").innerHTML = `
    <p><strong>發布機關：</strong>${escapeHtml(c.publisher)}</p>
    <p><strong>版本 / 公告日期：</strong>${escapeHtml(c.version_date)}</p>
    <p><strong>關鍵定位（Locator）：</strong>${escapeHtml(c.locator)}</p>
    <p><strong>本地參考檔：</strong><code>refs/gwp/${escapeHtml(c.local_file)}</code></p>
    <p><strong>驗證狀態：</strong><code>${escapeHtml(c.verification_status)}</code></p>
    <p style="margin-top:14px;">
      <a href="${escapeHtml(c.official_url)}" target="_blank" rel="noopener noreferrer" class="btn-primary" style="text-decoration:none; display:inline-block;">前往官方來源連結 ↗</a>
    </p>
  `;
  document.getElementById("cite-modal").classList.add("open");
}

function closeCitationModal() {
  document.getElementById("cite-modal").classList.remove("open");
}

function renderBlendDetailHtml(rec) {
  const bi = rec.blend_info;
  if (!bi) return "";
  const sumWarn = !bi.composition_valid
    ? `<div class="callout callout-warn" style="margin:8px 0;"><strong>⛔ 組成比例異常（合計 ${bi.mass_pct_sum}% ≠ 100%）</strong><br/>系統已阻擋以該異常組成進行加權計算。${bi.standard_override ? `<br/>ASHRAE 34 標準參考組成：<code>${escapeHtml(bi.standard_override.formula)}</code>` : ""}</div>`
    : "";
  const compRows = bi.components.map((c) => {
    const sub = c.substance_id ? MASTER.find((x) => x.id === c.substance_id) : null;
    const ar5v = sub ? sub.ar5.value : "not_in_source";
    const ar6v = sub ? sub.ar6_wgi.value : "not_in_source";
    const errv = sub ? sub.ar6_errata_2025.value : "not_in_source";
    return `
      <tr>
        <td><strong>${escapeHtml(c.raw_name)}</strong></td>
        <td style="text-align:right;">${c.mass_pct}%</td>
        <td style="text-align:center;">${c.tw_ccra_included ? "計入" : `<span class="val-non-numeric">排除(計0)</span>`}</td>
        <td style="text-align:right;">${fmtVal(ar5v)}</td>
        <td style="text-align:right;">${fmtVal(ar6v)}</td>
        <td style="text-align:right;">${fmtVal(errv)}</td>
      </tr>
    `;
  }).join("");
  const tw = bi.derived_tw_statutory;
  return `
    <div style="border:1px solid var(--border); border-radius:8px; padding:12px; background:var(--surface-alt);">
      <h4 style="margin:0 0 8px 0;">🧪 混合冷媒成分與跨版本加權重算（Σ wᵢ × GWPᵢ）</h4>
      <div style="font-size:12.5px; color:var(--text-muted); margin-bottom:6px;">
        原表組成：<code>${escapeHtml(bi.composition_raw)}</code>（質量% 合計：<strong>${bi.mass_pct_sum}%</strong>）
      </div>
      ${sumWarn}
      <table class="info-table" style="font-size:12px; margin:8px 0;">
        <thead><tr><th>成分</th><th style="text-align:right;">質量%</th><th style="text-align:center;">臺灣氣候法</th><th style="text-align:right;">AR5</th><th style="text-align:right;">AR6 WGI</th><th style="text-align:right;">Errata v7</th></tr></thead>
        <tbody>${compRows}</tbody>
      </table>
      <div style="font-size:12.5px;">
        <strong>臺灣法定認列（AR5，非氣候法成分計 0、不重新正規化）重算值：</strong>
        ${tw.value !== null ? `<strong>${tw.value.toLocaleString("en-US", { maximumFractionDigits: 4 })}</strong>` : `<span class="val-non-numeric">${escapeHtml(tw.reason)}</span>`}
        ${bi.official_template_diff !== null ? `（與環境部 AN 欄表單值差異：<code>${bi.official_template_diff}</code>）` : ""}
      </div>
    </div>
  `;
}

function initCalculator() {
  const gasSel = document.getElementById("calc-gas");
  const verSel = document.getElementById("calc-version");
  const kgInput = document.getElementById("calc-kg");
  const outEl = document.getElementById("calc-result");
  if (!gasSel || !verSel || !kgInput || !outEl) return;

  gasSel.innerHTML = MASTER.map((r) => {
    const label = `${r.name_zh ? r.name_zh + " — " : ""}${r.name_en} [${r.formula || "—"}]`;
    return `<option value="${escapeHtml(r.id)}">${escapeHtml(label)}</option>`;
  }).join("");
  // Default select R-410A if present
  if (MASTER.some((r) => r.id === "r410a")) gasSel.value = "r410a";

  function runCalc() {
    const rec = MASTER.find((r) => r.id === gasSel.value);
    const ver = verSel.value;
    const rawKg = kgInput.value.trim();
    const kg = Number(rawKg);
    if (!rec) return;
    if (rawKg === "" || !Number.isFinite(kg) || Number.isNaN(kg) || kg < 0) {
      outEl.innerHTML = `<div class="callout callout-warn" style="margin:0;">⛔ 輸入阻擋：逸散／排放量必須為大於或等於 0 的有限數值（拒絕負值、空值、NaN 或無窮大）。</div>`;
      return;
    }
    if (rec.blend_info && !rec.blend_info.composition_valid) {
      outEl.innerHTML = `<div class="callout callout-warn" style="margin:0;">⛔ 計算阻擋：<code>${escapeHtml(rec.name_en)}</code> 原表組成比例合計為 ${rec.blend_info.mass_pct_sum}%（≠ 100%），禁止進行試算。</div>`;
      return;
    }
    const obs = rec[ver];
    if (!obs || !obs.calculation_eligible || typeof obs.value !== "number") {
      outEl.innerHTML = `<div class="callout callout-warn" style="margin:0;">⛔ 計算阻擋：<code>${escapeHtml(rec.name_en)}</code> 在所選版本（<code>${escapeHtml(ver)}</code>）狀態為 <strong>${escapeHtml(obs?.availability_status || obs?.status || "unavailable")}</strong>，不可用於正式試算。<br/>說明：${escapeHtml(obs?.note || "來源未收錄或已隔離")}</div>`;
      return;
    }
    const gwp = obs.value;
    // Decimal-safe rounding to 6 decimal places to avoid binary float artifacts
    const kgCO2e = Math.round(kg * gwp * 1e6) / 1e6;
    const tCO2e = Math.round((kgCO2e / 1000) * 1e9) / 1e9;
    const kindBadge = obs.value_kind === "derived_value"
      ? `<span class="badge-delta-down">衍生計算值</span>`
      : `<span class="badge-delta-down">${escapeHtml(obs.value_kind || "source_value")}</span>`;
    outEl.innerHTML = `
      <div class="callout callout-info" style="margin:0;">
        <strong>試算結果</strong> ${kindBadge}：
        <code>${kg} kg</code> × GWP100 <code>${gwp}</code> =
        <strong>${kgCO2e.toLocaleString("en-US", { maximumFractionDigits: 6 })} kgCO<sub>2</sub>e</strong>
        （<strong>${tCO2e.toLocaleString("en-US", { maximumFractionDigits: 6 })} tCO<sub>2</sub>e</strong>）<br/>
        <span style="font-size:12px; color:var(--text-muted);">依據：${obs.citation_id ? `[${escapeHtml(obs.citation_id)}] ` : ""}${escapeHtml(obs.note || "")}</span>
      </div>
    `;
  }

  document.getElementById("calc-run-btn").onclick = runCalc;
  gasSel.onchange = runCalc;
  verSel.onchange = runCalc;
  runCalc();
}

function openDrawer(rec) {
  const titleZh = rec.name_zh ? `${rec.name_zh} — ` : "";
  document.getElementById("drawer-title").textContent = `${titleZh}${rec.name_en}`;
  document.getElementById("drawer-sub").innerHTML = `
    <span class="formula-pill">${escapeHtml(rec.formula || "—")}</span>
    <span style="margin-left:8px;">分類：${escapeHtml(rec.category)}</span>
    ${rec.moenv_code ? `<span style="margin-left:8px;">環境部代碼：<code>${escapeHtml(rec.moenv_code)}</code></span>` : ""}
  `;

  const cols = [
    { label: "AR4 (2007)", obj: rec.ar4 },
    { label: "AR5 (2013)", obj: rec.ar5 },
    { label: "環境部 113 公告（附表四）", obj: rec.moenv_113, isMoenv: true },
    { label: "AR6-WGI 原版 (2021)", obj: rec.ar6_wgi },
    { label: "AR6-WGIII Table 9 (2022)", obj: rec.ar6_wgiii_t9 },
    { label: "AR6-WGI 更正版 (2025 Errata)", obj: rec.ar6_errata_2025 },
  ];

  const rowsHtml = cols.map(({ label, obj, isMoenv }) => {
    const valHtml = isMoenv ? fmtMoenvCell(obj) : fmtVal(obj);
    const cidBtn = obj.citation_id
      ? `<button class="cite-tag" data-cite="${escapeHtml(obj.citation_id)}">[${escapeHtml(obj.citation_id)}]</button>`
      : "";
    return `
      <tr>
        <td style="font-weight:600;">${escapeHtml(label)}</td>
        <td style="text-align:right; font-variant-numeric:tabular-nums; font-weight:700;">${valHtml}</td>
        <td style="font-size:12.5px; color:var(--text-muted);">${cidBtn} ${escapeHtml(obj.note || "")}</td>
      </tr>
    `;
  }).join("");

  const blendHtml = rec.blend_info ? renderBlendDetailHtml(rec) : "";

  const warnHtml = rec.verification_status === "needs_manual_check"
    ? `<div class="callout callout-warn"><strong>⚠ 稽核異常警示（needs_manual_check）</strong><br/>${escapeHtml(rec.notes.join("；"))}</div>`
    : "";

  const mp = rec.moenv_platform;
  const mpAll = mp ? [mp, ...(rec.moenv_platform_extra || [])] : [];
  const platformHtml = mpAll.length
    ? `<div class="callout callout-info" style="margin:0;">
        <strong>環境部清冊表單《代碼表(參考)》AN・AO 欄官方註記（共 ${mpAll.length} 筆對應代碼）</strong>
        ${mpAll.map((item) => `
          <div style="font-size:13px; margin-top:6px; padding-top:6px; border-top:1px dashed var(--border);">
            代碼（AL 欄）：<code>${escapeHtml(item.code)}</code>
            <button class="cite-tag" data-cite="C-MOENV-TEMPLATE">[C-MOENV-TEMPLATE R${item.row}]</button><br/>
            名稱（AM 欄）：${escapeHtml(item.desc || "—")}<br/>
            表單 GWP（AN 欄）：<strong>${escapeHtml(item.an_gwp || "—")}</strong><br/>
            備註說明（AO 欄）：${escapeHtml(item.ao_note || "（無額外備註）")}
          </div>
        `).join("")}
      </div>`
    : "";

  const m = rec.metrics || {};
  const isErrataBlocked = rec.ar6_errata_2025.availability_status === "needs_manual_check";
  const errataQuoteVal = isErrataBlocked
    ? `需人工核對（Errata v7 p.7 原圖疑有排版異常，已隔離不可直接用於正式計算）`
    : (rec.ar6_errata_2025.value === "not_in_source" ? "來源未收錄" : rec.ar6_errata_2025.value);
  const moenvQuoteVal = rec.moenv_113.status === "listed"
    ? `${rec.moenv_113.value}（附表四）`
    : (rec.moenv_113.status === "qualitative_lt1"
      ? "<1（僅需定性，註2）"
      : (rec.moenv_113.status === "moenv_cited_ipcc_latest"
        ? `${rec.moenv_113.value}（非屬附表四，代碼表引 IPCC 最新版次）`
        : (rec.moenv_113.status === "moenv_blend"
          ? `${rec.moenv_113.value}（代碼表混合冷媒）`
          : (rec.moenv_113.status === "moenv_disabled"
            ? "臺灣法定清冊排除／停用（不等於科學 GWP 為 0）"
            : (rec.moenv_113.status === "moenv_unidentified" ? "停用（未辨識冷媒種類，不可自動計 0）" : "未列（依註3得引用 IPCC 最新版次）")))));
  const zhQuote = `${rec.name_zh || rec.name_en}（${rec.formula}）之 100 年期溫暖化潛勢（GWP100）：環境部 113 公告／代碼表為 ${moenvQuoteVal}；IPCC AR6 WGI 原版（2021）為 ${rec.ar6_wgi.value === "not_in_source" ? "來源未收錄" : rec.ar6_wgi.value}${rec.ar6_wgi.value_kind === "derived_value" ? "（衍生計算值）" : ""}；IPCC AR6 WGI Errata Version 7（2025/10/07）為 ${errataQuoteVal}。`;
  const enQuote = `GWP100 of ${rec.name_en} (${rec.formula}): IPCC AR4=${rec.ar4.value}, AR5=${rec.ar5.value}, AR6 WGI (2021)=${rec.ar6_wgi.value}${rec.ar6_wgi.value_kind === "derived_value" ? " [derived]" : ""}, AR6 WGIII Table 9 (2022)=${rec.ar6_wgiii_t9.value}, AR6 WGI Errata v7 (Oct 2025)=${isErrataBlocked ? "NEEDS_MANUAL_CHECK (excluded from calculation)" : rec.ar6_errata_2025.value}.`;

  document.getElementById("drawer-body").innerHTML = `
    ${warnHtml}
    ${platformHtml}
    ${blendHtml}
    <div>
      <h4 style="margin:0 0 8px 0;">六版本 GWP-100 數值與溯源</h4>
      <table class="info-table" style="font-size:13px;">
        <thead><tr><th>版本</th><th style="text-align:right;">GWP-100</th><th>來源與備註</th></tr></thead>
        <tbody>${rowsHtml}</tbody>
      </table>
    </div>

    <div>
      <h4 style="margin:0 0 8px 0;">物理參數與多時間尺度指標（AR6 WGI / Errata v7）</h4>
      <div class="kv-grid">
        <div class="kv-item"><div class="kv-label">大氣壽命 (Lifetime)</div><div class="kv-val">${m.lifetime_yr ?? "來源未收錄"} ${typeof m.lifetime_yr === "number" ? "yr" : ""}</div></div>
        <div class="kv-item"><div class="kv-label">輻射效率 (W m⁻² ppb⁻¹)</div><div class="kv-val">${m.radiative_efficiency ?? "來源未收錄"}</div></div>
        <div class="kv-item"><div class="kv-label">GWP-20（原版 → Errata）</div><div class="kv-val">${m.gwp20_ar6 ?? "—"} → ${m.gwp20_errata ?? "—"}</div></div>
        <div class="kv-item"><div class="kv-label">GWP-500（原版 → Errata）</div><div class="kv-val">${m.gwp500_ar6 ?? "—"} → ${m.gwp500_errata ?? "—"}</div></div>
        <div class="kv-item"><div class="kv-label">Errata 變動幅度 (GWP-100)</div><div class="kv-val">${typeof rec.errata_delta_pct === "number" ? `${rec.errata_delta_pct > 0 ? "+" : ""}${rec.errata_delta_pct}%` : "—"}</div></div>
        <div class="kv-item"><div class="kv-label">檢索別名</div><div class="kv-val" style="font-size:12.5px; font-weight:500;">${rec.aliases.length ? escapeHtml(rec.aliases.join(", ")) : "—"}</div></div>
      </div>
    </div>

    <div>
      <h4 style="margin:0 0 8px 0;">一鍵複製該氣體引用句</h4>
      <div class="tpl-block" style="margin-bottom:10px;">
        <div class="tpl-label"><span>中文報告書引用句</span><button class="copy-btn" id="copy-gas-zh">複製中文</button></div>
        <div>${escapeHtml(zhQuote)}</div>
      </div>
      <div class="tpl-block">
        <div class="tpl-label"><span>英文摘要引用句</span><button class="copy-btn" id="copy-gas-en">複製英文</button></div>
        <div>${escapeHtml(enQuote)}</div>
      </div>
    </div>
  `;

  document.getElementById("copy-gas-zh").onclick = () => copyText(zhQuote);
  document.getElementById("copy-gas-en").onclick = () => copyText(enQuote);
  document.querySelectorAll("#drawer-body .cite-tag").forEach((btn) => {
    btn.onclick = (e) => {
      e.stopPropagation();
      openCitationModal(btn.dataset.cite);
    };
  });

  document.getElementById("drawer-backdrop").classList.add("open");
  document.getElementById("gas-drawer").classList.add("open");
  document.getElementById("gas-drawer").setAttribute("aria-hidden", "false");
}

function closeDrawer() {
  document.getElementById("drawer-backdrop").classList.remove("open");
  document.getElementById("gas-drawer").classList.remove("open");
  document.getElementById("gas-drawer").setAttribute("aria-hidden", "true");
}

function applyFilters() {
  const q = state.search.trim().toLowerCase();
  FILTERED = MASTER.filter((r) => {
    if (state.category !== "all" && r.category !== state.category) return false;
    if (state.quickFilter === "moenv_listed" && r.moenv_113.status !== "listed") return false;
    if (state.quickFilter === "moenv_lt1" && r.moenv_113.status !== "qualitative_lt1") return false;
    if (state.quickFilter === "moenv_cited_ipcc_latest" && r.moenv_113.status !== "moenv_cited_ipcc_latest") return false;
    if (state.quickFilter === "moenv_blend" && r.entity_type !== "blend") return false;
    if (state.quickFilter === "moenv_disabled" && !["moenv_disabled", "moenv_unidentified"].includes(r.moenv_113.status)) return false;
    if (state.quickFilter === "moenv_not_listed" && r.moenv_113.status !== "not_listed") return false;
    if (state.quickFilter === "errata_changed" && !(typeof r.errata_delta_pct === "number" && r.errata_delta_pct !== 0)) return false;
    if (state.quickFilter === "wgiii_t9" && r.ar6_wgiii_t9.value === "not_in_source") return false;
    if (q) {
      const hay = [
        r.name_zh,
        r.name_en,
        r.formula,
        r.category,
        r.moenv_code || "",
        ...(r.aliases || []),
      ].join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  renderTable();
}

function renderTable() {
  const tbody = document.getElementById("matrix-tbody");
  document.getElementById("result-count").textContent = `顯示 ${FILTERED.length} / ${MASTER.length} 筆（點擊任一列展開詳情與溯源）`;
  if (!FILTERED.length) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; padding:32px; color:var(--text-subtle);">查無符合條件之溫室氣體，請調整關鍵字或篩選條件。</td></tr>`;
    return;
  }

  tbody.innerHTML = FILTERED.map((r, idx) => `
    <tr data-idx="${idx}">
      <td>
        ${r.name_zh ? `<div class="gas-name-zh">${escapeHtml(r.name_zh)}</div>` : ""}
        <div class="${r.name_zh ? "gas-name-en" : "gas-name-zh"}">${escapeHtml(r.name_en)}</div>
        <div class="gas-meta">
          <span class="formula-pill">${escapeHtml(r.formula || "—")}</span>
          <span class="cat-pill">${escapeHtml(r.category)}</span>
        </div>
      </td>
      <td>${fmtVal(r.ar4)}</td>
      <td>${fmtVal(r.ar5)}</td>
      <td class="col-moenv">${fmtMoenvCell(r.moenv_113)}</td>
      <td>${fmtVal(r.ar6_wgi)}</td>
      <td>${fmtVal(r.ar6_wgiii_t9)}</td>
      <td>${fmtVal(r.ar6_errata_2025)}</td>
      <td>${fmtDiffStatus(r)}</td>
    </tr>
  `).join("");

  tbody.querySelectorAll("tr[data-idx]").forEach((tr) => {
    tr.onclick = () => openDrawer(FILTERED[Number(tr.dataset.idx)]);
  });
}

function exportCsv() {
  const headers = [
    "ID", "中文名稱", "英文名稱", "化學式", "分類", "環境部代碼",
    "AR4 (2007)", "AR4_Citation",
    "AR5 (2013)", "AR5_Citation",
    "環境部113公告狀態", "環境部113公告值", "環境部113_Citation",
    "AR6-WGI 原版 (2021)", "AR6-WGI_Citation",
    "AR6-WGIII Table 9 (2022)", "AR6-WGIII_Citation",
    "AR6-WGI 更正版 (2025 Errata)", "Errata_Citation", "Errata_Calculation_Eligible",
    "Errata變動(%)", "大氣壽命(yr)", "環境部表單AN欄(GWP/停用)", "環境部表單AO欄(備註說明)", "項目類型", "驗證狀態"
  ];
  const csvEsc = (v) => `"${String(v ?? "").replaceAll('"', '""')}"`;
  const lines = [headers.map(csvEsc).join(",")];
  for (const r of FILTERED) {
    lines.push([
      r.id, r.name_zh, r.name_en, r.formula, r.category, r.moenv_code || "",
      r.ar4.value, r.ar4.citation_id || "",
      r.ar5.value, r.ar5.citation_id || "",
      r.moenv_113.status, r.moenv_113.value, r.moenv_113.citation_id || "",
      r.ar6_wgi.value, r.ar6_wgi.citation_id || "",
      r.ar6_wgiii_t9.value, r.ar6_wgiii_t9.citation_id || "",
      r.ar6_errata_2025.value, r.ar6_errata_2025.citation_id || "", r.ar6_errata_2025.calculation_eligible,
      r.errata_delta_pct ?? "", r.metrics?.lifetime_yr ?? "",
      r.moenv_platform?.an_gwp ?? "", r.moenv_platform?.ao_note ?? "",
      r.entity_type, r.verification_status
    ].map(csvEsc).join(","));
  }
  const blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `GWP_CrossVersion_Matrix_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
  showToast(`已匯出 ${FILTERED.length} 筆 CSV`);
}

function renderGuideStaticData() {
  const tplGrid = document.getElementById("citation-templates-grid");
  tplGrid.innerHTML = CITATION_TEMPLATES.map((t, i) => `
    <div class="tpl-card">
      <h3>
        <span>${escapeHtml(t.title)}</span>
        <button class="cite-tag" data-cite="${escapeHtml(t.cid)}">[${escapeHtml(t.cid)}]</button>
      </h3>
      <div class="tpl-block">
        <div class="tpl-label"><span>中文報告書寫法</span><button class="copy-btn" data-tpl-zh="${i}">一鍵複製</button></div>
        <div>${escapeHtml(t.zh)}</div>
      </div>
      <div class="tpl-block">
        <div class="tpl-label"><span>英文學術／國際揭露寫法</span><button class="copy-btn" data-tpl-en="${i}">一鍵複製</button></div>
        <div>${escapeHtml(t.en)}</div>
      </div>
      <div style="font-size:12px;">
        官方連結：<a href="${escapeHtml(t.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--primary); word-break:break-all;">${escapeHtml(t.url)} ↗</a>
      </div>
    </div>
  `).join("");

  tplGrid.querySelectorAll("[data-tpl-zh]").forEach((btn) => {
    btn.onclick = () => copyText(CITATION_TEMPLATES[Number(btn.dataset.tplZh)].zh);
  });
  tplGrid.querySelectorAll("[data-tpl-en]").forEach((btn) => {
    btn.onclick = () => copyText(CITATION_TEMPLATES[Number(btn.dataset.tplEn)].en);
  });

  const srcTbody = document.getElementById("sources-tbody");
  srcTbody.innerHTML = CITATIONS_LIST.map((c) => `
    <tr>
      <td><code>${escapeHtml(c.citation_id)}</code></td>
      <td><strong>${escapeHtml(c.title)}</strong><div style="font-size:12px; color:var(--text-subtle);">本地檔：<code>${escapeHtml(c.local_file)}</code></div></td>
      <td>${escapeHtml(c.publisher)}</td>
      <td>${escapeHtml(c.version_date)}</td>
      <td style="font-size:13px;">${escapeHtml(c.locator)}</td>
      <td>
        <span class="badge-delta-down">${escapeHtml(c.verification_status)}</span><br/>
        <a href="${escapeHtml(c.official_url)}" target="_blank" rel="noopener noreferrer" style="font-size:12.5px; color:var(--primary); display:inline-block; margin-top:4px;">官方連結 ↗</a>
      </td>
    </tr>
  `).join("");
}

function switchTab(tab) {
  state.tab = tab;
  document.getElementById("panel-query").classList.toggle("active", tab === "query");
  document.getElementById("panel-guide").classList.toggle("active", tab === "guide");
  document.getElementById("tab-btn-query").classList.toggle("active", tab === "query");
  document.getElementById("tab-btn-guide").classList.toggle("active", tab === "guide");
  if (location.hash !== `#${tab}`) {
    history.replaceState(null, "", `#${tab}`);
  }
}

async function init() {
  const [citRes, masterRes] = await Promise.all([
    fetch("./src/data/citations.json"),
    fetch("./src/data/gwp_master.json"),
  ]);
  CITATIONS_LIST = await citRes.json();
  CITATIONS = Object.fromEntries(CITATIONS_LIST.map((c) => [c.citation_id, c]));
  MASTER = await masterRes.json();

  // Stats (P1-08: 資料庫收錄項目數 + 類型拆分)
  document.getElementById("stat-total").textContent = MASTER.length;
  const subCnt = MASTER.filter((r) => r.entity_type === "substance").length;
  const blCnt = MASTER.filter((r) => r.entity_type === "blend").length;
  const scCnt = MASTER.filter((r) => r.entity_type === "scenario").length;
  const cdCnt = MASTER.filter((r) => r.entity_type === "code_item").length;
  document.getElementById("stat-breakdown").textContent = `物質 ${subCnt}・混合 ${blCnt}・情境 ${scCnt}・代碼 ${cdCnt}`;
  document.getElementById("stat-moenv-listed").textContent = MASTER.filter((r) => r.moenv_113.status === "listed").length;
  document.getElementById("stat-moenv-lt1").textContent = MASTER.filter((r) => r.moenv_113.status === "qualitative_lt1").length;
  document.getElementById("stat-moenv-ipcc").textContent = MASTER.filter((r) => r.moenv_113.status === "moenv_cited_ipcc_latest").length;
  document.getElementById("stat-moenv-blend").textContent = blCnt;
  document.getElementById("stat-moenv-disabled").textContent = MASTER.filter((r) => ["moenv_disabled", "moenv_unidentified"].includes(r.moenv_113.status)).length;
  document.getElementById("stat-manual").textContent = MASTER.filter((r) => r.verification_status === "needs_manual_check").length;

  initCalculator();

  // Categories dropdown
  const cats = [...new Set(MASTER.map((r) => r.category))];
  const catSel = document.getElementById("category-select");
  cats.forEach((cat) => {
    const opt = document.createElement("option");
    opt.value = cat;
    opt.textContent = cat;
    catSel.appendChild(opt);
  });

  renderGuideStaticData();
  applyFilters();

  // Bind citation tags in guide
  document.querySelectorAll(".cite-tag").forEach((btn) => {
    btn.onclick = () => openCitationModal(btn.dataset.cite);
  });

  // Tab bindings
  document.getElementById("tab-btn-query").onclick = () => switchTab("query");
  document.getElementById("tab-btn-guide").onclick = () => switchTab("guide");
  const atlasLink = document.getElementById("atlas-card-link");
  if (atlasLink) {
    atlasLink.onclick = (e) => {
      e.preventDefault();
      switchTab("guide");
      document.getElementById("sec-diff")?.scrollIntoView({ behavior: "smooth" });
    };
  }
  if (location.hash === "#guide") switchTab("guide");

  // Search & Filters
  document.getElementById("search-input").addEventListener("input", (e) => {
    state.search = e.target.value;
    applyFilters();
  });
  catSel.addEventListener("change", (e) => {
    state.category = e.target.value;
    applyFilters();
  });
  document.querySelectorAll("#quick-filters .chip").forEach((chip) => {
    chip.onclick = () => {
      document.querySelectorAll("#quick-filters .chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.quickFilter = chip.dataset.filter;
      applyFilters();
    };
  });
  document.getElementById("export-csv-btn").onclick = exportCsv;

  // Drawer & Modal close
  document.getElementById("drawer-close").onclick = closeDrawer;
  document.getElementById("drawer-backdrop").onclick = closeDrawer;
  document.getElementById("cite-modal-close").onclick = closeCitationModal;
  document.getElementById("cite-modal").onclick = (e) => {
    if (e.target.id === "cite-modal") closeCitationModal();
  };
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeDrawer();
      closeCitationModal();
    }
  });

  // Dynamically sync sticky header height so table thead sticks cleanly right underneath
  const siteHeader = document.querySelector(".site-header");
  if (siteHeader) {
    const syncHeaderH = () => {
      document.documentElement.style.setProperty("--header-height", `${Math.ceil(siteHeader.getBoundingClientRect().height)}px`);
    };
    syncHeaderH();
    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(syncHeaderH).observe(siteHeader);
    }
    window.addEventListener("resize", syncHeaderH);
  }

  // Theme toggle
  const themeBtn = document.getElementById("theme-toggle");
  const savedTheme = localStorage.getItem("gwp-theme") || "light";
  if (savedTheme === "dark") {
    document.documentElement.setAttribute("data-theme", "dark");
    themeBtn.textContent = "☀️ 淺色";
  }
  themeBtn.onclick = () => {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    document.documentElement.setAttribute("data-theme", isDark ? "light" : "dark");
    localStorage.setItem("gwp-theme", isDark ? "light" : "dark");
    themeBtn.textContent = isDark ? "🌙 深色" : "☀️ 淺色";
  };
}

init().catch((err) => {
  console.error(err);
  document.getElementById("matrix-tbody").innerHTML = `<tr><td colspan="8" style="text-align:center; color:red; padding:24px;">資料載入失敗：${escapeHtml(err.message)}（請透過 HTTP 靜態伺服器開啟，例如 python -m http.server）</td></tr>`;
});
