"""Generate a standalone interactive 4-page HTML dashboard from validated project data."""

import json
from pathlib import Path
import sys
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "Data" / "Processed"
REPORT_DIR = BASE_DIR / "Reports"
POWERBI_DIR = BASE_DIR / "PowerBI"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Supplier Reliability &amp; Procurement Risk Intelligence</title>
  <style>
    :root {
      --navy: #1B365D;
      --slate: #2E86AB;
      --bg: #F4F6F9;
      --card: #FFFFFF;
      --border: #E5E7EB;
      --text: #1F2937;
      --muted: #6B7280;
      --high: #C0392B;
      --high-bg: #FDEDEC;
      --med: #D68910;
      --med-bg: #FEF5E7;
      --low: #1E8449;
      --low-bg: #EAFAF1;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.4;
    }
    header {
      background: linear-gradient(135deg, #152A4A 0%, #1B365D 65%, #23497D 100%);
      color: #FFFFFF;
      padding: 16px 24px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.12);
    }
    .header-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .header-title h1 {
      font-size: 1.25rem;
      letter-spacing: 0.4px;
      font-weight: 700;
    }
    .header-title p {
      font-size: 0.8rem;
      color: #CBD5E1;
      margin-top: 2px;
    }
    .sim-badge {
      background: rgba(255,255,255,0.14);
      border: 1px solid rgba(255,255,255,0.28);
      padding: 5px 10px;
      border-radius: 999px;
      font-size: 0.75rem;
      color: #F8FAFC;
    }
    nav.tabs {
      display: flex;
      gap: 8px;
      margin-top: 14px;
      flex-wrap: wrap;
    }
    .tab-btn {
      background: rgba(255,255,255,0.12);
      color: #E2E8F0;
      border: 1px solid rgba(255,255,255,0.2);
      padding: 8px 14px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 0.85rem;
      font-weight: 600;
      transition: all 0.15s ease;
    }
    .tab-btn:hover { background: rgba(255,255,255,0.22); }
    .tab-btn.active {
      background: #FFFFFF;
      color: var(--navy);
      border-color: #FFFFFF;
    }
    main {
      max-width: 1440px;
      margin: 0 auto;
      padding: 18px 20px 36px;
    }
    .slicer-bar {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px 16px;
      margin-bottom: 16px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      align-items: end;
    }
    .slicer-group label {
      display: block;
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--navy);
      margin-bottom: 4px;
      letter-spacing: 0.4px;
    }
    .slicer-group select, .slicer-group input {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid #D1D5DB;
      border-radius: 6px;
      font-size: 0.85rem;
      background: #FFFFFF;
      color: var(--text);
    }
    .btn-reset {
      padding: 8px 14px;
      border: 1px solid var(--navy);
      background: #FFFFFF;
      color: var(--navy);
      border-radius: 6px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }
    .btn-reset:hover { background: var(--navy); color: #FFFFFF; }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 3px solid var(--navy);
      border-radius: 8px;
      padding: 14px 16px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .kpi-card.danger { border-top-color: var(--high); }
    .kpi-card.warn { border-top-color: var(--med); }
    .kpi-card.good { border-top-color: var(--low); }
    .kpi-label {
      font-size: 0.75rem;
      color: var(--muted);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.3px;
    }
    .kpi-value {
      font-size: 1.65rem;
      font-weight: 700;
      color: var(--navy);
      margin-top: 4px;
    }
    .kpi-sub {
      font-size: 0.74rem;
      color: var(--muted);
      margin-top: 2px;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 16px;
    }
    @media (max-width: 980px) {
      .grid-2 { grid-template-columns: 1fr; }
    }
    .panel {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .panel h2 {
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--navy);
      margin-bottom: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .panel h2 span.hint {
      font-size: 0.72rem;
      font-weight: 500;
      color: var(--muted);
    }
    .bar-list { display: flex; flex-direction: column; gap: 8px; }
    .bar-row {
      display: grid;
      grid-template-columns: 130px 1fr 66px;
      align-items: center;
      gap: 10px;
      font-size: 0.8rem;
    }
    .bar-label {
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      font-weight: 600;
      color: #374151;
    }
    .bar-track {
      height: 16px;
      background: #EEF2F7;
      border-radius: 4px;
      position: relative;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      border-radius: 4px;
      transition: width 0.25s ease;
    }
    .bar-val {
      text-align: right;
      font-variant-numeric: tabular-nums;
      font-weight: 700;
      color: #1F2937;
    }
    .threshold-line {
      position: absolute;
      top: 0;
      bottom: 0;
      width: 1.5px;
      border-left: 1.5px dashed;
      pointer-events: none;
    }
    .donut-wrap {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 28px;
      flex-wrap: wrap;
      padding: 10px 0;
    }
    .legend-list { display: flex; flex-direction: column; gap: 10px; }
    .legend-item { display: flex; align-items: center; gap: 8px; font-size: 0.85rem; }
    .dot { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
    .pill {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 700;
      white-space: nowrap;
    }
    .pill.high { background: var(--high-bg); color: var(--high); }
    .pill.med { background: var(--med-bg); color: var(--med); }
    .pill.low { background: var(--low-bg); color: var(--low); }
    .pill.na { background: #F3F4F6; color: #4B5563; }
    .table-wrap { overflow-x: auto; max-height: 440px; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.8rem;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      font-variant-numeric: tabular-nums;
    }
    th {
      background: #F8FAFC;
      color: var(--navy);
      font-weight: 700;
      position: sticky;
      top: 0;
      z-index: 1;
    }
    tr:hover td { background: #F9FAFB; }
    .num { text-align: right; }
    .page { display: none; }
    .page.active { display: block; }
    .profile-banner {
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-left: 5px solid var(--navy);
      border-radius: 8px;
      padding: 14px 18px;
      margin-bottom: 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .grouped-row {
      display: grid;
      grid-template-columns: 110px 1fr;
      gap: 10px;
      align-items: center;
      margin-bottom: 10px;
      font-size: 0.78rem;
    }
    .mini-bars { display: flex; flex-direction: column; gap: 3px; }
    .mini-bar {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .mini-track { flex: 1; height: 8px; background: #EEF2F7; border-radius: 3px; overflow: hidden; }
    .mini-fill { height: 100%; border-radius: 3px; }
    footer {
      max-width: 1440px;
      margin: 0 auto;
      padding: 0 20px 24px;
      font-size: 0.76rem;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
  </style>
</head>
<body>
  <header>
    <div class="header-top">
      <div class="header-title">
        <h1>SUPPLIER RELIABILITY &amp; PROCUREMENT RISK INTELLIGENCE</h1>
        <p>Interactive 4-Page Analytics Dashboard &bull; Standardized OTIF &amp; Rule-Based Risk Model</p>
      </div>
      <div class="sim-badge">Simulated 2025 Dataset &bull; 20 Suppliers &bull; 1,200 POs (Non-HCL Demo)</div>
    </div>
    <nav class="tabs" role="tablist">
      <button class="tab-btn active" data-page="page1">Page 1: Executive Overview</button>
      <button class="tab-btn" data-page="page2">Page 2: Supplier Performance</button>
      <button class="tab-btn" data-page="page3">Page 3: Procurement Risk Intelligence</button>
      <button class="tab-btn" data-page="page4">Page 4: Supplier Drilldown</button>
    </nav>
  </header>

  <main>
    <section class="slicer-bar" id="global-slicers">
      <div class="slicer-group">
        <label for="f-region">Region</label>
        <select id="f-region"><option value="ALL">All Regions</option></select>
      </div>
      <div class="slicer-group">
        <label for="f-tier">Contract Tier</label>
        <select id="f-tier"><option value="ALL">All Tiers</option></select>
      </div>
      <div class="slicer-group">
        <label for="f-category">Item Category (PO)</label>
        <select id="f-category"><option value="ALL">All Categories</option></select>
      </div>
      <div class="slicer-group">
        <label for="f-risk">Risk Category</label>
        <select id="f-risk">
          <option value="ALL">All Risk Tiers</option>
          <option value="High Risk">High Risk (&ge; 70)</option>
          <option value="Medium Risk">Medium Risk (45–69.99)</option>
          <option value="Low Risk">Low Risk (&lt; 45)</option>
        </select>
      </div>
      <div class="slicer-group">
        <label for="f-supplier">Supplier</label>
        <select id="f-supplier"><option value="ALL">All Suppliers</option></select>
      </div>
      <div>
        <button class="btn-reset" id="btn-reset">Reset All Filters</button>
      </div>
    </section>

    <!-- PAGE 1: EXECUTIVE OVERVIEW -->
    <section class="page active" id="page1">
      <div class="kpi-grid" id="p1-kpis"></div>
      <div class="grid-2">
        <div class="panel">
          <h2>Supplier Risk Distribution <span class="hint">Rule-based tier count</span></h2>
          <div class="donut-wrap" id="p1-donut"></div>
        </div>
        <div class="panel">
          <h2>Top 5 Highest-Risk Suppliers <span class="hint">Immediate attention priority</span></h2>
          <div class="bar-list" id="p1-top5"></div>
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h2>Risk Score by Region <span class="hint">Mean supplier risk score</span></h2>
          <div class="bar-list" id="p1-region-risk"></div>
        </div>
        <div class="panel">
          <h2>Supplier Performance Overview <span class="hint">On-Time (Blue) vs In-Full (Green) vs OTIF (Navy)</span></h2>
          <div id="p1-perf-overview" style="max-height:360px;overflow-y:auto;"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 2: SUPPLIER PERFORMANCE -->
    <section class="page" id="page2">
      <div class="grid-2">
        <div class="panel">
          <h2>Supplier-Wise OTIF Rate % <span class="hint">Delivered orders only</span></h2>
          <div class="bar-list" id="p2-otif"></div>
        </div>
        <div class="panel">
          <h2>On-Time Delivery Rate % <span class="hint">actual &le; expected</span></h2>
          <div class="bar-list" id="p2-ontime"></div>
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h2>In-Full Delivery Rate % <span class="hint">received &ge; ordered (delivered POs)</span></h2>
          <div class="bar-list" id="p2-infull"></div>
        </div>
        <div class="panel">
          <h2>Average Delivery Delay (Days) <span class="hint">Mean calendar days vs expected</span></h2>
          <div class="bar-list" id="p2-delay"></div>
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h2>Region-Wise Performance <span class="hint">OTIF / On-Time / In-Full</span></h2>
          <div id="p2-region-perf"></div>
        </div>
        <div class="panel">
          <h2>Category-Wise Performance (PO Item Category) <span class="hint">OTIF / On-Time / In-Full</span></h2>
          <div id="p2-category-perf"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 3: PROCUREMENT RISK INTELLIGENCE -->
    <section class="page" id="page3">
      <div class="grid-2">
        <div class="panel">
          <h2>Supplier Risk Ranking <span class="hint">Dashed lines: 45 (Medium) &amp; 70 (High)</span></h2>
          <div class="bar-list" id="p3-ranking"></div>
        </div>
        <div class="panel">
          <h2>Risk Component Breakdown <span class="hint">Weighted contribution (40% OTIF / 25% Late / 25% Incomp / 10% Delay)</span></h2>
          <div id="p3-components" style="max-height:540px;overflow-y:auto;"></div>
        </div>
      </div>
      <div class="grid-2">
        <div class="panel">
          <h2>Risk by Region <span class="hint">Avg &amp; Max supplier risk score</span></h2>
          <div class="bar-list" id="p3-region-risk"></div>
        </div>
        <div class="panel">
          <h2>Risk by Contract Tier <span class="hint">Strategic vs Preferred vs Standard</span></h2>
          <div class="bar-list" id="p3-tier-risk"></div>
        </div>
      </div>
      <div class="panel">
        <h2>Supplier Risk &amp; Action Intelligence Table <span class="hint">Sorted by Risk Score descending</span></h2>
        <div class="table-wrap">
          <table id="p3-table"></table>
        </div>
      </div>
    </section>

    <!-- PAGE 4: SUPPLIER DRILLDOWN -->
    <section class="page" id="page4">
      <div class="slicer-bar" style="grid-template-columns: 280px 1fr;">
        <div class="slicer-group">
          <label for="d-supplier">Select Supplier for Drilldown</label>
          <select id="d-supplier"></select>
        </div>
        <div class="slicer-group">
          <label for="d-search">Filter Orders (PO ID, Category, or Status)</label>
          <input id="d-search" type="text" placeholder="Type PO00006, MRO, Open..." />
        </div>
      </div>
      <div class="profile-banner" id="p4-profile"></div>
      <div class="kpi-grid" id="p4-kpis"></div>
      <div class="grid-2">
        <div class="panel">
          <h2>Risk Component Scores (0–100 Scale) <span class="hint">Unweighted component severity</span></h2>
          <div class="bar-list" id="p4-components"></div>
        </div>
        <div class="panel">
          <h2>Item Category Breakdown for Supplier <span class="hint">POs &amp; OTIF % by item category</span></h2>
          <div id="p4-categories"></div>
        </div>
      </div>
      <div class="panel">
        <h2>Order-Level Details <span class="hint" id="p4-order-count"></span></h2>
        <div class="table-wrap">
          <table id="p4-orders-table"></table>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <span>Methodology: Delivery KPIs exclude orders missing actual_delivery_date (standardized denominator).</span>
    <span>Formula: 40% OTIF Failure + 25% Late Delivery + 25% Incomplete Delivery + 10% Normalized Delay (cap 15d).</span>
  </footer>

  <script>
    const SUPPLIERS = __SUPPLIERS_JSON__;
    const ORDERS = __ORDERS_JSON__;

    const state = {
      region: "ALL",
      tier: "ALL",
      category: "ALL",
      risk: "ALL",
      supplier: "ALL",
      drillSupplier: SUPPLIERS[0]?.supplier_id || "SUP003",
      drillSearch: ""
    };

    const round2 = (v) => (v === null || Number.isNaN(v) ? null : Math.round((v + Number.EPSILON) * 100) / 100);
    const fmtPct = (v) => (v === null ? "N/A" : v.toFixed(2) + "%");
    const fmtNum = (v, d = 2) => (v === null ? "N/A" : Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }));
    const fmtInt = (v) => Number(v || 0).toLocaleString("en-US");

    function classifyRisk(score) {
      if (score === null) return "No Completed Deliveries";
      if (score >= 70) return "High Risk";
      if (score >= 45) return "Medium Risk";
      return "Low Risk";
    }

    function riskColor(cat) {
      if (cat === "High Risk") return "#C0392B";
      if (cat === "Medium Risk") return "#D68910";
      if (cat === "Low Risk") return "#1E8449";
      return "#6B7280";
    }

    function riskPill(cat) {
      const cls = cat === "High Risk" ? "high" : (cat === "Medium Risk" ? "med" : (cat === "Low Risk" ? "low" : "na"));
      return `<span class="pill ${cls}">${cat}</span>`;
    }

    function computeSupplierRow(sup, supOrders) {
      const totalOrders = supOrders.length;
      const delivered = supOrders.filter(o => o.actual_delivery_date !== "");
      const deliveredCount = delivered.length;

      let onTimeCount = 0, inFullCount = 0, otifCount = 0, delaySum = 0;
      delivered.forEach(o => {
        const onTime = o.actual_delivery_date <= o.expected_delivery_date;
        const inFull = o.quantity_received >= o.quantity_ordered;
        if (onTime) onTimeCount++;
        if (inFull) inFullCount++;
        if (onTime && inFull) otifCount++;
        delaySum += o.delay_days;
      });

      const onTimePct = deliveredCount > 0 ? round2((onTimeCount / deliveredCount) * 100) : null;
      const inFullPct = deliveredCount > 0 ? round2((inFullCount / deliveredCount) * 100) : null;
      const otifPct = deliveredCount > 0 ? round2((otifCount / deliveredCount) * 100) : null;
      const avgDelay = deliveredCount > 0 ? round2(delaySum / deliveredCount) : null;

      let otifFail = null, lateRisk = null, incompRisk = null, delayRisk = null, riskScore = null;
      if (deliveredCount > 0) {
        otifFail = round2(100 - otifPct);
        lateRisk = round2(100 - onTimePct);
        incompRisk = round2(100 - inFullPct);
        const rawDelayRisk = (Math.min(Math.max(avgDelay, 0), 15) / 15) * 100;
        riskScore = round2(otifFail * 0.40 + lateRisk * 0.25 + incompRisk * 0.25 + rawDelayRisk * 0.10);
        delayRisk = round2(rawDelayRisk);
      }

      const riskCategory = classifyRisk(riskScore);
      const totalShortfall = supOrders.reduce((a, o) => a + o.quantity_shortfall, 0);
      const totalSpend = round2(supOrders.reduce((a, o) => a + o.order_value, 0));

      return {
        ...sup,
        total_orders: totalOrders,
        delivered_orders: deliveredCount,
        missing_delivery_orders: totalOrders - deliveredCount,
        on_time_orders: onTimeCount,
        in_full_orders: inFullCount,
        otif_orders: otifCount,
        on_time_rate_pct: onTimePct,
        in_full_rate_pct: inFullPct,
        otif_rate_pct: otifPct,
        average_delay_days: avgDelay,
        otif_failure_risk: otifFail,
        late_delivery_risk: lateRisk,
        incomplete_delivery_risk: incompRisk,
        delay_risk: delayRisk,
        risk_score: riskScore,
        risk_category: riskCategory,
        action_priority: riskCategory === "High Risk" ? "Immediate Corrective Action" : (riskCategory === "Medium Risk" ? "Close Monitoring" : (riskCategory === "Low Risk" ? "Maintain Partnership" : "Verify Delivery Records")),
        total_shortfall_qty: totalShortfall,
        total_order_value: totalSpend
      };
    }

    function getFilteredData() {
      const supCandidates = SUPPLIERS.filter(s =>
        (state.region === "ALL" || s.region === state.region) &&
        (state.tier === "ALL" || s.contract_tier === state.tier) &&
        (state.supplier === "ALL" || s.supplier_id === state.supplier)
      );
      const supIds = new Set(supCandidates.map(s => s.supplier_id));

      const orderCandidates = ORDERS.filter(o =>
        supIds.has(o.supplier_id) &&
        (state.category === "ALL" || o.item_category === state.category)
      );

      let rows = supCandidates.map(s =>
        computeSupplierRow(s, orderCandidates.filter(o => o.supplier_id === s.supplier_id))
      );

      if (state.risk !== "ALL") {
        rows = rows.filter(r => r.risk_category === state.risk);
      }

      const finalSupIds = new Set(rows.map(r => r.supplier_id));
      const finalOrders = orderCandidates.filter(o => finalSupIds.has(o.supplier_id));

      rows.sort((a, b) => (b.risk_score ?? -1) - (a.risk_score ?? -1) || (a.otif_rate_pct ?? 999) - (b.otif_rate_pct ?? 999));
      rows.forEach((r, idx) => { r.risk_rank = idx + 1; });

      return { rows, orders: finalOrders };
    }

    function renderBarList(elId, items, maxVal, colorFn, valFmt, showThresholds = false) {
      const el = document.getElementById(elId);
      if (!items.length) { el.innerHTML = "<p style='color:#6B7280;font-size:0.85rem;'>No matching records.</p>"; return; }
      el.innerHTML = items.map(it => {
        const pct = it.value === null ? 0 : Math.min(Math.max((it.value / maxVal) * 100, 0), 100);
        const thresholds = showThresholds
          ? `<div class="threshold-line" style="left:45%;border-color:#D68910;"></div><div class="threshold-line" style="left:70%;border-color:#C0392B;"></div>`
          : "";
        return `
          <div class="bar-row" title="${it.tooltip || it.label}">
            <div class="bar-label">${it.label}</div>
            <div class="bar-track">
              <div class="bar-fill" style="width:${pct}%;background:${colorFn(it)};"></div>
              ${thresholds}
            </div>
            <div class="bar-val">${valFmt(it.value)}</div>
          </div>
        `;
      }).join("");
    }

    function renderDonut(elId, rows) {
      const counts = {
        "High Risk": rows.filter(r => r.risk_category === "High Risk").length,
        "Medium Risk": rows.filter(r => r.risk_category === "Medium Risk").length,
        "Low Risk": rows.filter(r => r.risk_category === "Low Risk").length
      };
      const total = Math.max(rows.length, 1);
      const r = 56, c = 2 * Math.PI * r;
      const segs = [
        { name: "High Risk", count: counts["High Risk"], color: "#C0392B" },
        { name: "Medium Risk", count: counts["Medium Risk"], color: "#D68910" },
        { name: "Low Risk", count: counts["Low Risk"], color: "#1E8449" }
      ];
      let offset = 0;
      const circles = segs.map(s => {
        const len = (s.count / total) * c;
        const dash = `${len} ${c - len}`;
        const el = `<circle cx="75" cy="75" r="${r}" fill="none" stroke="${s.color}" stroke-width="22" stroke-dasharray="${dash}" stroke-dashoffset="${-offset}" transform="rotate(-90 75 75)" />`;
        offset += len;
        return el;
      }).join("");
      document.getElementById(elId).innerHTML = `
        <svg width="150" height="150" viewBox="0 0 150 150">
          <circle cx="75" cy="75" r="${r}" fill="none" stroke="#EEF2F7" stroke-width="22" />
          ${circles}
          <text x="75" y="72" text-anchor="middle" font-size="20" font-weight="700" fill="#1B365D">${rows.length}</text>
          <text x="75" y="90" text-anchor="middle" font-size="11" fill="#6B7280">Suppliers</text>
        </svg>
        <div class="legend-list">
          ${segs.map(s => `<div class="legend-item"><span class="dot" style="background:${s.color}"></span><strong>${s.name}:</strong> ${s.count} (${((s.count/total)*100).toFixed(0)}%)</div>`).join("")}
        </div>
      `;
    }

    function renderGroupedPerf(elId, groups) {
      const el = document.getElementById(elId);
      el.innerHTML = groups.map(g => `
        <div class="grouped-row">
          <div class="bar-label" title="${g.label}">${g.label}</div>
          <div class="mini-bars">
            <div class="mini-bar"><span style="width:48px;color:#2E86AB;font-weight:600;">On-Time</span><div class="mini-track"><div class="mini-fill" style="width:${g.onTime ?? 0}%;background:#2E86AB;"></div></div><span style="width:46px;text-align:right;font-weight:600;">${fmtPct(g.onTime)}</span></div>
            <div class="mini-bar"><span style="width:48px;color:#1E8449;font-weight:600;">In-Full</span><div class="mini-track"><div class="mini-fill" style="width:${g.inFull ?? 0}%;background:#1E8449;"></div></div><span style="width:46px;text-align:right;font-weight:600;">${fmtPct(g.inFull)}</span></div>
            <div class="mini-bar"><span style="width:48px;color:#1B365D;font-weight:700;">OTIF</span><div class="mini-track"><div class="mini-fill" style="width:${g.otif ?? 0}%;background:#1B365D;"></div></div><span style="width:46px;text-align:right;font-weight:700;">${fmtPct(g.otif)}</span></div>
          </div>
        </div>
      `).join("");
    }

    function aggregateGroup(items, keyFn) {
      const map = new Map();
      items.forEach(it => {
        const k = keyFn(it);
        if (!map.has(k)) map.set(k, []);
        map.get(k).push(it);
      });
      return Array.from(map.entries()).map(([k, list]) => ({ key: k, list }));
    }

    function renderDashboard() {
      const { rows, orders } = getFilteredData();
      const delivered = orders.filter(o => o.actual_delivery_date !== "");
      const delCount = delivered.length;
      const otCount = delivered.filter(o => o.actual_delivery_date <= o.expected_delivery_date).length;
      const ifCount = delivered.filter(o => o.quantity_received >= o.quantity_ordered).length;
      const otifCount = delivered.filter(o => o.actual_delivery_date <= o.expected_delivery_date && o.quantity_received >= o.quantity_ordered).length;

      const portOnTime = delCount ? round2((otCount / delCount) * 100) : null;
      const portInFull = delCount ? round2((ifCount / delCount) * 100) : null;
      const portOtif = delCount ? round2((otifCount / delCount) * 100) : null;

      const validRiskRows = rows.filter(r => r.risk_score !== null);
      const avgRisk = validRiskRows.length ? round2(validRiskRows.reduce((a, r) => a + r.risk_score, 0) / validRiskRows.length) : null;
      const highCount = rows.filter(r => r.risk_category === "High Risk").length;

      // PAGE 1
      document.getElementById("p1-kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-label">Total Suppliers</div><div class="kpi-value">${rows.length}</div><div class="kpi-sub">Active filtered vendors</div></div>
        <div class="kpi-card"><div class="kpi-label">Purchase Orders</div><div class="kpi-value">${fmtInt(orders.length)}</div><div class="kpi-sub">${fmtInt(delCount)} delivered (${fmtInt(orders.length - delCount)} missing date)</div></div>
        <div class="kpi-card warn"><div class="kpi-label">Portfolio OTIF %</div><div class="kpi-value">${fmtPct(portOtif)}</div><div class="kpi-sub">On-Time &amp; In-Full combined</div></div>
        <div class="kpi-card"><div class="kpi-label">On-Time Delivery %</div><div class="kpi-value">${fmtPct(portOnTime)}</div><div class="kpi-sub">Delivered on/before expected</div></div>
        <div class="kpi-card good"><div class="kpi-label">In-Full Delivery %</div><div class="kpi-value">${fmtPct(portInFull)}</div><div class="kpi-sub">Delivered &ge; ordered qty</div></div>
        <div class="kpi-card danger"><div class="kpi-label">High-Risk Suppliers</div><div class="kpi-value" style="color:var(--high);">${highCount}</div><div class="kpi-sub">Risk Score &ge; 70</div></div>
        <div class="kpi-card warn"><div class="kpi-label">Avg Supplier Risk</div><div class="kpi-value">${fmtNum(avgRisk)}</div><div class="kpi-sub">Weighted 0–100 index</div></div>
      `;

      renderDonut("p1-donut", rows);

      renderBarList(
        "p1-top5",
        rows.slice(0, 5).map(r => ({ label: `${r.supplier_id} (${r.region})`, value: r.risk_score, cat: r.risk_category, tooltip: `${r.supplier_name} | OTIF: ${fmtPct(r.otif_rate_pct)}` })),
        100,
        it => riskColor(it.cat),
        v => fmtNum(v)
      );

      const regionGroups = aggregateGroup(validRiskRows, r => r.region).map(g => ({
        label: g.key,
        value: round2(g.list.reduce((a, r) => a + r.risk_score, 0) / g.list.length),
        max: Math.max(...g.list.map(r => r.risk_score))
      })).sort((a, b) => b.value - a.value);

      renderBarList("p1-region-risk", regionGroups, 100, it => riskColor(classifyRisk(it.value)), v => fmtNum(v));
      renderGroupedPerf("p1-perf-overview", [...rows].sort((a, b) => (b.otif_rate_pct ?? -1) - (a.otif_rate_pct ?? -1)).map(r => ({
        label: r.supplier_id, onTime: r.on_time_rate_pct, inFull: r.in_full_rate_pct, otif: r.otif_rate_pct
      })));

      // PAGE 2
      renderBarList("p2-otif", [...rows].sort((a,b)=>(b.otif_rate_pct??-1)-(a.otif_rate_pct??-1)).map(r=>({label:r.supplier_id, value:r.otif_rate_pct})), 100, ()=>"#1B365D", fmtPct);
      renderBarList("p2-ontime", [...rows].sort((a,b)=>(b.on_time_rate_pct??-1)-(a.on_time_rate_pct??-1)).map(r=>({label:r.supplier_id, value:r.on_time_rate_pct})), 100, ()=>"#2E86AB", fmtPct);
      renderBarList("p2-infull", [...rows].sort((a,b)=>(b.in_full_rate_pct??-1)-(a.in_full_rate_pct??-1)).map(r=>({label:r.supplier_id, value:r.in_full_rate_pct})), 100, ()=>"#1E8449", fmtPct);
      renderBarList("p2-delay", [...rows].sort((a,b)=>(b.average_delay_days??-99)-(a.average_delay_days??-99)).map(r=>({label:r.supplier_id, value:r.average_delay_days})), 15, it => (it.value >= 7 ? "#C0392B" : "#D68910"), v => v===null?"N/A":v.toFixed(2)+" d");

      const regPerf = aggregateGroup(validRiskRows, r => r.region).map(g => ({
        label: g.key,
        onTime: round2(g.list.reduce((a,r)=>a+r.on_time_rate_pct,0)/g.list.length),
        inFull: round2(g.list.reduce((a,r)=>a+r.in_full_rate_pct,0)/g.list.length),
        otif: round2(g.list.reduce((a,r)=>a+r.otif_rate_pct,0)/g.list.length)
      }));
      renderGroupedPerf("p2-region-perf", regPerf);

      const catPerf = aggregateGroup(delivered, o => o.item_category).map(g => {
        const n = g.list.length;
        const ot = g.list.filter(o=>o.actual_delivery_date<=o.expected_delivery_date).length;
        const inf = g.list.filter(o=>o.quantity_received>=o.quantity_ordered).length;
        const otif = g.list.filter(o=>o.actual_delivery_date<=o.expected_delivery_date && o.quantity_received>=o.quantity_ordered).length;
        return { label: g.key, onTime: round2(ot/n*100), inFull: round2(inf/n*100), otif: round2(otif/n*100) };
      });
      renderGroupedPerf("p2-category-perf", catPerf);

      // PAGE 3
      renderBarList("p3-ranking", rows.map(r=>({label:`#${r.risk_rank} ${r.supplier_id}`, value:r.risk_score, cat:r.risk_category})), 100, it=>riskColor(it.cat), v=>fmtNum(v), true);

      document.getElementById("p3-components").innerHTML = rows.map(r => {
        const wOtif = round2((r.otif_failure_risk ?? 0) * 0.40);
        const wLate = round2((r.late_delivery_risk ?? 0) * 0.25);
        const wIncomp = round2((r.incomplete_delivery_risk ?? 0) * 0.25);
        const wDel = round2((r.delay_risk ?? 0) * 0.10);
        return `
          <div class="bar-row" title="OTIF:${wOtif} | Late:${wLate} | Incomp:${wIncomp} | Delay:${wDel}">
            <div class="bar-label">${r.supplier_id}</div>
            <div class="bar-track" style="display:flex;">
              <div style="width:${wOtif}%;background:#1B365D;" title="OTIF Failure (40%): ${wOtif}"></div>
              <div style="width:${wLate}%;background:#C0392B;" title="Late Delivery (25%): ${wLate}"></div>
              <div style="width:${wIncomp}%;background:#D68910;" title="Incomplete (25%): ${wIncomp}"></div>
              <div style="width:${wDel}%;background:#5D6D7E;" title="Delay (10%): ${wDel}"></div>
            </div>
            <div class="bar-val">${fmtNum(r.risk_score)}</div>
          </div>
        `;
      }).join("");

      renderBarList("p3-region-risk", regionGroups, 100, it=>riskColor(classifyRisk(it.value)), v=>fmtNum(v));
      const tierGroups = aggregateGroup(validRiskRows, r => r.contract_tier).map(g => ({
        label: g.key,
        value: round2(g.list.reduce((a,r)=>a+r.risk_score,0)/g.list.length)
      })).sort((a,b)=>b.value-a.value);
      renderBarList("p3-tier-risk", tierGroups, 100, it=>riskColor(classifyRisk(it.value)), v=>fmtNum(v));

      document.getElementById("p3-table").innerHTML = `
        <thead><tr>
          <th>Rank</th><th>ID</th><th>Name</th><th>Region</th><th>Specialty</th><th>Tier</th>
          <th class="num">POs</th><th class="num">Deliv.</th><th class="num">OTIF %</th>
          <th class="num">On-Time %</th><th class="num">In-Full %</th><th class="num">Delay</th>
          <th class="num">Risk Score</th><th>Risk Category</th><th>Action</th>
        </tr></thead>
        <tbody>
          ${rows.map(r => `
            <tr>
              <td>#${r.risk_rank}</td><td><strong>${r.supplier_id}</strong></td><td>${r.supplier_name}</td>
              <td>${r.region}</td><td>${r.category_specialty}</td><td>${r.contract_tier}</td>
              <td class="num">${r.total_orders}</td><td class="num">${r.delivered_orders}</td>
              <td class="num">${fmtPct(r.otif_rate_pct)}</td><td class="num">${fmtPct(r.on_time_rate_pct)}</td>
              <td class="num">${fmtPct(r.in_full_rate_pct)}</td><td class="num">${fmtNum(r.average_delay_days)} d</td>
              <td class="num"><strong>${fmtNum(r.risk_score)}</strong></td>
              <td>${riskPill(r.risk_category)}</td><td>${r.action_priority}</td>
            </tr>
          `).join("")}
        </tbody>
      `;

      renderDrilldown();
    }

    function renderDrilldown() {
      const sup = SUPPLIERS.find(s => s.supplier_id === state.drillSupplier) || SUPPLIERS[0];
      const supOrders = ORDERS.filter(o => o.supplier_id === sup.supplier_id);
      const r = computeSupplierRow(sup, supOrders);

      document.getElementById("p4-profile").innerHTML = `
        <div>
          <strong style="font-size:1.1rem;color:var(--navy);">${r.supplier_id} &mdash; ${r.supplier_name}</strong>
          <div style="font-size:0.84rem;color:var(--muted);margin-top:3px;">
            Region: <strong>${r.region}</strong> &bull;
            Specialty: <strong>${r.category_specialty}</strong> &bull;
            Contract Tier: <strong>${r.contract_tier}</strong> &bull;
            Shortfall: <strong>${fmtInt(r.total_shortfall_qty)} units</strong> &bull;
            Spend: <strong>$${fmtNum(r.total_order_value)}</strong>
          </div>
        </div>
        <div>${riskPill(r.risk_category)} <span style="margin-left:8px;font-size:0.82rem;font-weight:600;">${r.action_priority}</span></div>
      `;

      document.getElementById("p4-kpis").innerHTML = `
        <div class="kpi-card"><div class="kpi-label">Total POs</div><div class="kpi-value">${r.total_orders}</div></div>
        <div class="kpi-card"><div class="kpi-label">Delivered POs</div><div class="kpi-value">${r.delivered_orders}</div><div class="kpi-sub">${r.missing_delivery_orders} missing date</div></div>
        <div class="kpi-card warn"><div class="kpi-label">OTIF %</div><div class="kpi-value">${fmtPct(r.otif_rate_pct)}</div></div>
        <div class="kpi-card"><div class="kpi-label">On-Time %</div><div class="kpi-value">${fmtPct(r.on_time_rate_pct)}</div></div>
        <div class="kpi-card good"><div class="kpi-label">In-Full %</div><div class="kpi-value">${fmtPct(r.in_full_rate_pct)}</div></div>
        <div class="kpi-card ${r.risk_score >= 70 ? "danger" : "warn"}"><div class="kpi-label">Risk Score</div><div class="kpi-value" style="color:${riskColor(r.risk_category)};">${fmtNum(r.risk_score)}</div></div>
      `;

      renderBarList("p4-components", [
        { label: "OTIF Failure (40%)", value: r.otif_failure_risk },
        { label: "Late Delivery (25%)", value: r.late_delivery_risk },
        { label: "Incomplete (25%)", value: r.incomplete_delivery_risk },
        { label: "Delay Score (10%)", value: r.delay_risk }
      ], 100, it => it.value >= 70 ? "#C0392B" : (it.value >= 45 ? "#D68910" : "#1E8449"), fmtNum);

      const supCat = aggregateGroup(supOrders.filter(o=>o.actual_delivery_date!==""), o => o.item_category).map(g => {
        const n = g.list.length;
        return {
          label: `${g.key} (${n})`,
          onTime: round2(g.list.filter(o=>o.actual_delivery_date<=o.expected_delivery_date).length/n*100),
          inFull: round2(g.list.filter(o=>o.quantity_received>=o.quantity_ordered).length/n*100),
          otif: round2(g.list.filter(o=>o.actual_delivery_date<=o.expected_delivery_date && o.quantity_received>=o.quantity_ordered).length/n*100)
        };
      });
      renderGroupedPerf("p4-categories", supCat);

      const q = state.drillSearch.trim().toLowerCase();
      const filteredOrders = supOrders.filter(o =>
        !q ||
        o.po_id.toLowerCase().includes(q) ||
        o.item_category.toLowerCase().includes(q) ||
        o.order_status.toLowerCase().includes(q)
      );
      document.getElementById("p4-order-count").textContent = `Showing ${filteredOrders.length} of ${supOrders.length} POs`;

      document.getElementById("p4-orders-table").innerHTML = `
        <thead><tr>
          <th>PO ID</th><th>Order Date</th><th>Expected Date</th><th>Actual Date</th>
          <th>Category</th><th>Status</th><th class="num">Ordered</th><th class="num">Received</th>
          <th class="num">Shortfall</th><th class="num">Delay</th><th class="num">Order Value</th>
        </tr></thead>
        <tbody>
          ${filteredOrders.map(o => {
            const delayBadge = o.actual_delivery_date === ""
              ? `<span class="pill na">Missing Date</span>`
              : (o.delay_days > 0 ? `<span class="pill high">+${o.delay_days} d</span>` : `<span class="pill low">${o.delay_days} d</span>`);
            const sfBadge = o.quantity_shortfall > 0 ? `<span class="pill med">${fmtInt(o.quantity_shortfall)}</span>` : "0";
            return `
              <tr>
                <td><strong>${o.po_id}</strong></td><td>${o.order_date}</td><td>${o.expected_delivery_date}</td>
                <td>${o.actual_delivery_date || "<em>Missing</em>"}</td><td>${o.item_category}</td><td>${o.order_status}</td>
                <td class="num">${fmtInt(o.quantity_ordered)}</td><td class="num">${fmtInt(o.quantity_received)}</td>
                <td class="num">${sfBadge}</td><td class="num">${delayBadge}</td><td class="num">$${fmtNum(o.order_value)}</td>
              </tr>
            `;
          }).join("")}
        </tbody>
      `;
    }

    function initSlicers() {
      const populate = (id, values) => {
        const sel = document.getElementById(id);
        values.forEach(v => {
          const opt = document.createElement("option");
          opt.value = v; opt.textContent = v;
          sel.appendChild(opt);
        });
      };
      populate("f-region", [...new Set(SUPPLIERS.map(s => s.region))].sort());
      populate("f-tier", [...new Set(SUPPLIERS.map(s => s.contract_tier))].sort());
      populate("f-category", [...new Set(ORDERS.map(o => o.item_category))].sort());

      const fSup = document.getElementById("f-supplier");
      const dSup = document.getElementById("d-supplier");
      [...SUPPLIERS].sort((a,b)=>a.supplier_id.localeCompare(b.supplier_id)).forEach(s => {
        const label = `${s.supplier_id} - ${s.supplier_name} (${s.region})`;
        fSup.add(new Option(label, s.supplier_id));
        dSup.add(new Option(label, s.supplier_id));
      });
      dSup.value = state.drillSupplier;

      document.getElementById("f-region").addEventListener("change", e => { state.region = e.target.value; renderDashboard(); });
      document.getElementById("f-tier").addEventListener("change", e => { state.tier = e.target.value; renderDashboard(); });
      document.getElementById("f-category").addEventListener("change", e => { state.category = e.target.value; renderDashboard(); });
      document.getElementById("f-risk").addEventListener("change", e => { state.risk = e.target.value; renderDashboard(); });
      document.getElementById("f-supplier").addEventListener("change", e => { state.supplier = e.target.value; renderDashboard(); });
      document.getElementById("btn-reset").addEventListener("click", () => {
        state.region = "ALL"; state.tier = "ALL"; state.category = "ALL"; state.risk = "ALL"; state.supplier = "ALL";
        ["f-region","f-tier","f-category","f-risk","f-supplier"].forEach(id => { document.getElementById(id).value = "ALL"; });
        renderDashboard();
      });

      dSup.addEventListener("change", e => { state.drillSupplier = e.target.value; renderDrilldown(); });
      document.getElementById("d-search").addEventListener("input", e => { state.drillSearch = e.target.value; renderDrilldown(); });

      document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
          document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
          btn.classList.add("active");
          const pageId = btn.getAttribute("data-page");
          document.getElementById(pageId).classList.add("active");
          document.getElementById("global-slicers").style.display = pageId === "page4" ? "none" : "grid";
        });
      });
    }

    initSlicers();
    renderDashboard();
  </script>
</body>
</html>
"""


def build_interactive_dashboard(
    processed_dir: Path = PROCESSED_DIR,
    report_dir: Path = REPORT_DIR,
    powerbi_dir: Path = POWERBI_DIR,
) -> Path:
    """Embed validated supplier and PO records into a standalone 4-page HTML dashboard."""
    powerbi_dir.mkdir(parents=True, exist_ok=True)

    suppliers = pd.read_csv(processed_dir / "suppliers_cleaned.csv")
    orders = pd.read_csv(processed_dir / "purchase_orders_cleaned.csv")

    orders["actual_delivery_date"] = orders["actual_delivery_date"].fillna("")
    orders["delay_days"] = orders["delay_days"].fillna(0).astype(int)

    sup_records = suppliers[
        ["supplier_id", "supplier_name", "region", "category_specialty", "contract_tier"]
    ].to_dict(orient="records")

    order_records = orders[
        [
            "po_id",
            "supplier_id",
            "order_date",
            "expected_delivery_date",
            "actual_delivery_date",
            "quantity_ordered",
            "quantity_received",
            "quantity_shortfall",
            "order_value",
            "order_status",
            "item_category",
            "delay_days",
        ]
    ].to_dict(orient="records")

    html = HTML_TEMPLATE.replace(
        "__SUPPLIERS_JSON__", json.dumps(sup_records, separators=(",", ":"))
    ).replace(
        "__ORDERS_JSON__", json.dumps(order_records, separators=(",", ":"))
    )

    out_path = powerbi_dir / "interactive_dashboard.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Interactive dashboard generated at: {out_path}")
    return out_path


if __name__ == "__main__":
    try:
        build_interactive_dashboard()
    except Exception as exc:
        print(f"Dashboard generation error: {exc}", file=sys.stderr)
        sys.exit(1)
