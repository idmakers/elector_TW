# -*- coding: utf-8 -*-
"""
將 election_data.json 打包為完全獨立、免伺服器、支援深淺色主題的互動式台灣選舉地圖儀表板 HTML。
"""
import json
import os

OUT_DIR = r"F:\code\elec\dashboard"
ROOT_DIR = r"F:\code\elec"
DATA_JSON = os.path.join(OUT_DIR, "election_data.json")
OUT_HTML = os.path.join(OUT_DIR, "taiwan_election_map.html")
ROOT_INDEX_HTML = os.path.join(ROOT_DIR, "index.html")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>台灣 2000–2024 選舉互動地圖與區域立委三票分布</title>
<style>
  :root {
    --background: #0b1120;
    --foreground: #f1f5f9;
    --card: #111827;
    --popover: #0f172a;
    --popover-foreground: #f8fafc;
    --secondary: rgba(148, 163, 184, 0.12);
    --border: rgba(148, 163, 184, 0.24);
    --muted-foreground: #94a3b8;
    --primary: #3b82f6;
    --primary-foreground: #ffffff;
    --ring: #60a5fa;
    --dpp: #16a34a;
    --kmt: #2563eb;
    --tpp: #06b6d4;
    --pfp: #f97316;
    --npp: #eab308;
    --tsp: #e11d48;
    --ind: #8b5cf6;
    --oth: #64748b;
  }
  html[data-theme="light"] {
    --background: #f1f5f9;
    --foreground: #0f172a;
    --card: #ffffff;
    --popover: #ffffff;
    --popover-foreground: #0f172a;
    --secondary: rgba(15, 23, 42, 0.06);
    --border: rgba(15, 23, 42, 0.14);
    --muted-foreground: #475569;
    --primary: #2563eb;
    --primary-foreground: #ffffff;
    --ring: #3b82f6;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    min-height: 100%;
    font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", "Microsoft JhengHei", sans-serif);
    color: var(--foreground);
    background: var(--background);
    font-size: 13px;
    line-height: 1.45;
  }
  body {
    padding: 16px 14px 28px;
  }
  .app {
    width: 100%;
    max-width: 1120px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .panel {
    background: var(--card, rgba(24, 24, 27, 0.72));
    border: 1px solid var(--border, rgba(148, 163, 184, 0.22));
    border-radius: var(--radius, 10px);
    padding: 14px;
  }
  .controls {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .row-between {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .tabs {
    display: inline-flex;
    flex-wrap: wrap;
    gap: 4px;
    background: var(--secondary, rgba(148, 163, 184, 0.12));
    padding: 3px;
    border-radius: 8px;
  }
  .tab-btn {
    border: none;
    background: transparent;
    color: var(--muted-foreground, #94a3b8);
    padding: 6px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 12px;
    font-weight: 600;
    transition: all 0.15s;
  }
  .tab-btn.active {
    background: var(--primary, #3b82f6);
    color: var(--primary-foreground, #ffffff);
  }
  .tab-btn:hover:not(.active) {
    color: var(--foreground, #f8fafc);
  }
  .year-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 5px;
  }
  .year-pill {
    border: 1px solid var(--border, rgba(148, 163, 184, 0.25));
    background: transparent;
    color: var(--foreground, #e5e7eb);
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    font-variant-numeric: tabular-nums;
    transition: all 0.15s;
  }
  .year-pill.active {
    background: var(--primary, #3b82f6);
    border-color: var(--primary, #3b82f6);
    color: var(--primary-foreground, #ffffff);
  }
  .year-pill:disabled {
    opacity: 0.35;
    cursor: not-allowed;
  }
  .play-btn, .ghost-btn {
    border: 1px solid var(--border, rgba(148, 163, 184, 0.3));
    background: var(--secondary, rgba(148, 163, 184, 0.12));
    color: var(--foreground, #e5e7eb);
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }
  .play-btn:hover, .ghost-btn:hover {
    border-color: var(--ring, #60a5fa);
  }
  select.ctrl-select, input.ctrl-input {
    background: var(--secondary, rgba(148, 163, 184, 0.12));
    color: var(--foreground, #e5e7eb);
    border: 1px solid var(--border, rgba(148, 163, 184, 0.28));
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 12px;
    outline: none;
  }
  select.ctrl-select option {
    background: var(--popover, #1e293b);
    color: var(--popover-foreground, #f8fafc);
  }

  /* Main 2-column grid */
  .main-grid {
    display: grid;
    grid-template-columns: 310px 1fr;
    gap: 12px;
    align-items: start;
  }
  @media (max-width: 640px) {
    .main-grid {
      grid-template-columns: 1fr;
    }
  }

  /* Map container */
  .map-wrap {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .map-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }
  .map-title {
    font-size: 13px;
    font-weight: 700;
  }
  .map-svg {
    width: 100%;
    height: 410px;
    display: block;
    user-select: none;
  }
  .county-path {
    stroke: var(--background, #0f172a);
    stroke-width: 1;
    cursor: pointer;
    transition: opacity 0.15s, stroke-width 0.15s, filter 0.15s;
  }
  .county-path:hover {
    filter: brightness(1.15);
    stroke: var(--foreground, #ffffff);
    stroke-width: 1.6;
  }
  .county-path.selected {
    stroke: #facc15;
    stroke-width: 2.2;
    filter: brightness(1.12);
  }
  .inset-box {
    fill: var(--secondary, rgba(148, 163, 184, 0.08));
    stroke: var(--border, rgba(148, 163, 184, 0.35));
    stroke-width: 1;
    stroke-dasharray: 3 2;
    rx: 4;
  }
  .inset-label {
    fill: var(--muted-foreground, #94a3b8);
    font-size: 10px;
    font-weight: 600;
    pointer-events: none;
  }
  .map-tooltip {
    position: absolute;
    pointer-events: none;
    background: var(--popover, rgba(15, 23, 42, 0.96));
    color: var(--popover-foreground, #f8fafc);
    border: 1px solid var(--border, rgba(148, 163, 184, 0.35));
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 12px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
    z-index: 20;
    min-width: 165px;
    display: none;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 11px;
    color: var(--muted-foreground, #94a3b8);
    align-items: center;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .swatch {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    display: inline-block;
  }

  /* Right detail panel */
  .detail-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-width: 0;
  }
  .region-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    flex-wrap: wrap;
  }
  .region-name {
    font-size: 16px;
    font-weight: 800;
  }
  .region-sub {
    font-size: 11px;
    color: var(--muted-foreground, #94a3b8);
  }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  @media (max-width: 520px) {
    .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  }
  .kpi {
    background: var(--secondary, rgba(148, 163, 184, 0.1));
    border-radius: 8px;
    padding: 8px 10px;
  }
  .kpi-label {
    font-size: 10px;
    color: var(--muted-foreground, #94a3b8);
    margin-bottom: 2px;
  }
  .kpi-val {
    font-size: 14px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
  }
  .kpi-note {
    font-size: 10px;
    color: var(--muted-foreground, #94a3b8);
    margin-top: 1px;
  }

  /* Vote bars */
  .bar-list {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .bar-row {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .bar-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    gap: 6px;
  }
  .bar-track {
    width: 100%;
    height: 8px;
    background: var(--secondary, rgba(148, 163, 184, 0.15));
    border-radius: 999px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.25s ease;
  }
  .badge {
    display: inline-block;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    color: #fff;
  }
  .badge-outline {
    display: inline-block;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    border: 1px solid #f59e0b;
    color: #f59e0b;
    background: rgba(245, 158, 11, 0.12);
  }

  /* Trend chart */
  .chart-box {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .chart-title {
    font-size: 12px;
    font-weight: 700;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .trend-svg {
    width: 100%;
    height: 165px;
    display: block;
  }

  /* Regional Constituency Section */
  .const-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }
  .seat-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }
  .seat-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    background: var(--secondary, rgba(148, 163, 184, 0.14));
  }
  .const-list {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    max-height: 460px;
    overflow-y: auto;
    padding-right: 4px;
  }
  @media (max-width: 600px) {
    .const-list { grid-template-columns: 1fr; }
  }
  .const-card {
    background: var(--secondary, rgba(148, 163, 184, 0.08));
    border: 1px solid var(--border, rgba(148, 163, 184, 0.2));
    border-radius: 8px;
    padding: 9px 10px;
    cursor: pointer;
    transition: border-color 0.15s;
  }
  .const-card:hover {
    border-color: var(--ring, #60a5fa);
  }
  .const-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    margin-bottom: 3px;
  }
  .const-name {
    font-weight: 700;
    font-size: 12px;
  }
  .const-depts {
    font-size: 10px;
    color: var(--muted-foreground, #94a3b8);
    margin-bottom: 7px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .tri-row {
    display: grid;
    grid-template-columns: 52px 1fr 96px;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
    font-size: 11px;
  }
  .tri-label {
    color: var(--muted-foreground, #94a3b8);
    font-weight: 600;
    font-size: 10px;
  }
  .stack-bar {
    display: flex;
    height: 9px;
    border-radius: 4px;
    overflow: hidden;
    background: rgba(148, 163, 184, 0.15);
  }
  .tri-val {
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-size: 10px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .const-expand {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px dashed var(--border, rgba(148, 163, 184, 0.25));
    font-size: 11px;
    display: none;
  }
  .const-card.open .const-expand {
    display: block;
  }
  .expand-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  @media (max-width: 520px) {
    .expand-grid { grid-template-columns: 1fr; }
  }
  .expand-col-title {
    font-weight: 700;
    font-size: 10px;
    color: var(--muted-foreground, #94a3b8);
    margin-bottom: 3px;
  }
  .expand-line {
    display: flex;
    justify-content: space-between;
    gap: 4px;
    font-variant-numeric: tabular-nums;
    line-height: 1.5;
  }
  .muted { color: var(--muted-foreground, #94a3b8); }
  .num { font-variant-numeric: tabular-nums; }
</style>
</head>
<body>
<div class="app">
  <!-- Controls -->
  <div class="panel controls">
    <div class="row-between">
      <div class="tabs" id="modeTabs">
        <button class="tab-btn active" data-mode="pres">總統大選 (2000–2024)</button>
        <button class="tab-btn" data-mode="party">不分區政黨票 (2012–2024)</button>
        <button class="tab-btn" data-mode="reg">區域立委席次 (2012–2024)</button>
      </div>
      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
        <select class="ctrl-select" id="colorMetric" title="地圖著色維度">
          <option value="winner">著色：勝出陣營與領先幅度</option>
          <option value="DPP">著色：民進黨得票率</option>
          <option value="KMT">著色：國民黨得票率</option>
          <option value="TPP">著色：民眾黨得票率</option>
          <option value="turnout">著色：投票率</option>
        </select>
        <button class="ghost-btn" id="resetCountyBtn" style="display:none;">返回全台灣</button>
        <button class="ghost-btn" id="themeToggleBtn" title="切換深淺色主題">☀️ 淺色</button>
      </div>
    </div>
    <div class="row-between">
      <div class="year-bar" id="yearBar"></div>
      <button class="play-btn" id="playBtn">▶ 播放 2000–2024 演變</button>
    </div>
  </div>

  <!-- Map + County Detail -->
  <div class="main-grid">
    <div class="panel map-wrap">
      <div class="map-header">
        <span class="map-title" id="mapTitle">2024 總統大選各縣市分布</span>
        <span class="muted" style="font-size:11px;">點擊縣市下鑽檢視</span>
      </div>
      <svg id="taiwanMap" class="map-svg" viewBox="0 0 380 510" preserveAspectRatio="xMidYMid meet"></svg>
      <div class="map-tooltip" id="mapTooltip"></div>
      <div class="legend" id="mapLegend"></div>
    </div>

    <div class="detail-col">
      <div class="panel" id="detailPanel"></div>
      <div class="panel chart-box">
        <div class="chart-title">
          <span id="trendTitle">全台灣 2000–2024 總統大選得票率走勢</span>
          <span class="muted" style="font-size:10px;" id="trendNote"></span>
        </div>
        <svg id="trendChart" class="trend-svg" viewBox="0 0 460 165" preserveAspectRatio="none"></svg>
      </div>
    </div>
  </div>

  <!-- Regional Legislator + Synced Presidential & Party-List -->
  <div class="panel" id="constPanel">
    <div class="const-header">
      <div>
        <div style="font-size:14px;font-weight:800;" id="constTitle">2024 各區域立委選區分布 × 同選區總統與政黨票</div>
        <div class="muted" style="font-size:11px;" id="constSubtitle">以各選區精確村里彙總（點擊任一選區展開前四名明細）</div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
        <select class="ctrl-select" id="constYearSelect"></select>
        <select class="ctrl-select" id="constFilterCamp">
          <option value="ALL">全部陣營</option>
          <option value="SPLIT">僅看分裂投票（立委≠總統）</option>
          <option value="DPP">區域當選：民進黨</option>
          <option value="KMT">區域當選：國民黨</option>
          <option value="IND">區域當選：無黨籍/其他</option>
        </select>
        <input type="text" class="ctrl-input" id="constSearch" placeholder="搜尋選區/鄉鎮/候選人..." style="width:145px;" />
      </div>
    </div>
    <div class="seat-pills" id="seatSummary" style="margin-bottom:10px;"></div>
    <div class="const-list" id="constList"></div>
  </div>
</div>

<script>
const DATA = __ELECTION_DATA_JSON__;

const CAMP_COLOR = {
  DPP: '#16a34a',
  KMT: '#2563eb',
  TPP: '#06b6d4',
  PFP: '#f97316',
  NPP: '#eab308',
  TSP: '#e11d48',
  NP:  '#f59e0b',
  TSU: '#a16207',
  GP:  '#10b981',
  NPSU:'#9333ea',
  IND: '#8b5cf6',
  OTH: '#64748b'
};

const CAMP_LABEL = {
  DPP: '民進黨', KMT: '國民黨', TPP: '民眾黨', PFP: '親民黨',
  NPP: '時代力量', TSP: '台灣基進', NP: '新黨', TSU: '台聯',
  GP: '綠黨', NPSU: '無盟', IND: '無黨籍', OTH: '其他'
};

const MERGED_NOTE_CODES = new Set(['65000', '66000', '67000', '64000', '68000']);

const state = {
  mode: 'pres',         // 'pres' | 'party' | 'reg'
  year: 2024,
  legYear: 2024,
  colorMetric: 'winner',
  selectedCounty: null, // null = national, or countyCode e.g. '63000'
  constFilter: 'ALL',
  constQuery: '',
  expandedCids: new Set(),
  playing: false,
  timer: null
};

const fmtNum = n => (n == null ? '-' : Number(n).toLocaleString('zh-TW'));
const fmtPct = n => (n == null ? '-' : Number(n).toFixed(2) + '%');

function hexToRgba(hex, alpha) {
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  return `rgba(${r},${g},${b},${alpha})`;
}

function getCountyName(code) {
  const c = DATA.counties.find(x => x.code === code);
  return c ? c.name : '全台灣';
}

function getMapFill(code) {
  const yr = String(state.year);
  if (state.mode === 'pres') {
    const d = DATA.presidential[yr].counties[code];
    if (state.colorMetric === 'winner') {
      const alpha = Math.min(0.95, Math.max(0.32, 0.35 + (d.marginPct / 40) * 0.6));
      return hexToRgba(CAMP_COLOR[d.winner] || CAMP_COLOR.OTH, alpha);
    }
    if (state.colorMetric === 'turnout') {
      const t = Math.min(1, Math.max(0, (d.turnout - 50) / 36));
      return hexToRgba('#f59e0b', 0.22 + t * 0.75);
    }
    const cand = d.candidates.find(c => c.camp === state.colorMetric);
    const pct = cand ? cand.pct : 0;
    const t = Math.min(1, pct / 68);
    return pct === 0 ? 'rgba(148,163,184,0.18)' : hexToRgba(CAMP_COLOR[state.colorMetric], 0.18 + t * 0.8);
  }
  if (state.mode === 'party') {
    const leg = DATA.legislative[yr];
    if (!leg) return 'rgba(148,163,184,0.2)';
    const d = leg.partyList.counties[code];
    if (state.colorMetric === 'winner') {
      const alpha = Math.min(0.95, Math.max(0.32, 0.35 + (d.marginPct / 35) * 0.6));
      return hexToRgba(CAMP_COLOR[d.winner] || CAMP_COLOR.OTH, alpha);
    }
    if (state.colorMetric === 'turnout') {
      const t = Math.min(1, Math.max(0, (d.turnout - 50) / 36));
      return hexToRgba('#f59e0b', 0.22 + t * 0.75);
    }
    const pct = d.campPct[state.colorMetric] || 0;
    const t = Math.min(1, pct / 55);
    return pct === 0 ? 'rgba(148,163,184,0.18)' : hexToRgba(CAMP_COLOR[state.colorMetric], 0.18 + t * 0.8);
  }
  // mode === 'reg'
  const leg = DATA.legislative[yr];
  if (!leg) return 'rgba(148,163,184,0.2)';
  const s = leg.regional.countySeats[code];
  if (!s || s.total === 0) return 'rgba(148,163,184,0.2)';
  if (s.DPP > s.KMT && s.DPP >= (s.IND + s.NPP + s.TSP + s.OTH)) {
    return hexToRgba(CAMP_COLOR.DPP, 0.35 + (s.DPP / s.total) * 0.6);
  }
  if (s.KMT > s.DPP && s.KMT >= (s.IND + s.NPP + s.TSP + s.OTH)) {
    return hexToRgba(CAMP_COLOR.KMT, 0.35 + (s.KMT / s.total) * 0.6);
  }
  if (s.DPP === s.KMT && s.DPP > 0) {
    return '#94a3b8'; // 藍綠平手
  }
  return hexToRgba(CAMP_COLOR.IND, 0.75);
}

function buildMapOnce() {
  const svg = document.getElementById('taiwanMap');
  svg.innerHTML = '';
  const ns = 'http://www.w3.org/2000/svg';

  // 外島圖框（連江、金門、澎湖，整個框皆可點擊與 hover）
  const insets = [
    { code: '09007', x: 10, y: 14, w: 84, h: 72, label: '連江縣 (馬祖)' },
    { code: '09020', x: 10, y: 94, w: 84, h: 72, label: '金門縣' },
    { code: '10016', x: 10, y: 174, w: 84, h: 92, label: '澎湖縣' }
  ];
  insets.forEach(b => {
    const rect = document.createElementNS(ns, 'rect');
    rect.setAttribute('x', b.x);
    rect.setAttribute('y', b.y);
    rect.setAttribute('width', b.w);
    rect.setAttribute('height', b.h);
    rect.setAttribute('class', 'inset-box');
    rect.style.cursor = 'pointer';
    rect.addEventListener('click', () => {
      state.selectedCounty = (state.selectedCounty === b.code) ? null : b.code;
      renderAll();
    });
    rect.addEventListener('mousemove', e => showTooltip(e, b.code));
    rect.addEventListener('mouseleave', hideTooltip);
    svg.appendChild(rect);

    const txt = document.createElementNS(ns, 'text');
    txt.setAttribute('x', b.x + 5);
    txt.setAttribute('y', b.y + 12);
    txt.setAttribute('class', 'inset-label');
    txt.textContent = b.label;
    svg.appendChild(txt);
  });

  // 繪製 22 縣市路徑：內嵌／較小市級縣市（臺北、嘉義市、基隆、新竹市）排在最後，確保不被周圍縣市遮擋
  const topLayerCodes = new Set(['63000', '10020', '10017', '10018']);
  const orderedCounties = [
    ...DATA.counties.filter(c => !topLayerCodes.has(c.code)),
    ...DATA.counties.filter(c => topLayerCodes.has(c.code))
  ];
  orderedCounties.forEach(c => {
    const d = DATA.map.paths[c.code];
    if (!d) return;
    const p = document.createElementNS(ns, 'path');
    p.setAttribute('d', d);
    p.setAttribute('fill-rule', 'evenodd');
    p.setAttribute('data-code', c.code);
    p.setAttribute('class', 'county-path');
    p.addEventListener('click', () => {
      state.selectedCounty = (state.selectedCounty === c.code) ? null : c.code;
      renderAll();
    });
    p.addEventListener('mousemove', e => showTooltip(e, c.code));
    p.addEventListener('mouseleave', hideTooltip);
    svg.appendChild(p);
  });
}

function showTooltip(e, code) {
  const tip = document.getElementById('mapTooltip');
  const yr = String(state.year);
  const name = getCountyName(code);
  let html = `<div style="font-weight:800;margin-bottom:4px;">${name} (${yr})</div>`;

  if (state.mode === 'pres') {
    const d = DATA.presidential[yr].counties[code];
    d.candidates.slice(0, 3).forEach(c => {
      html += `<div style="display:flex;justify-content:space-between;gap:10px;">
        <span><span class="swatch" style="background:${CAMP_COLOR[c.camp] || CAMP_COLOR.OTH};margin-right:4px;"></span>${c.name}</span>
        <span class="num" style="font-weight:700;">${c.pct.toFixed(2)}%</span>
      </div>`;
    });
    html += `<div class="muted" style="margin-top:4px;font-size:11px;">投票率 ${d.turnout.toFixed(2)}% · 差 ${d.marginPct.toFixed(2)}%p</div>`;
  } else if (state.mode === 'party') {
    const d = DATA.legislative[yr].partyList.counties[code];
    d.top.slice(0, 3).forEach(p => {
      html += `<div style="display:flex;justify-content:space-between;gap:10px;">
        <span><span class="swatch" style="background:${CAMP_COLOR[p.camp] || CAMP_COLOR.OTH};margin-right:4px;"></span>${p.party}</span>
        <span class="num" style="font-weight:700;">${p.pct.toFixed(2)}%</span>
      </div>`;
    });
  } else {
    const s = DATA.legislative[yr].regional.countySeats[code];
    html += `<div>總席次：<b>${s.total}</b> 席</div>`;
    ['DPP','KMT','IND','NPP','TSP','OTH'].forEach(k => {
      if (s[k] > 0) {
        html += `<div><span class="swatch" style="background:${CAMP_COLOR[k]};margin-right:4px;"></span>${CAMP_LABEL[k]}：<b>${s[k]}</b> 席</div>`;
      }
    });
  }

  tip.innerHTML = html;
  tip.style.display = 'block';
  const wrapRect = document.querySelector('.map-wrap').getBoundingClientRect();
  let left = e.clientX - wrapRect.left + 12;
  let top = e.clientY - wrapRect.top - 10;
  if (left + 175 > wrapRect.width) left = Math.max(6, left - 185);
  if (top + 110 > wrapRect.height) top = Math.max(6, top - 90);
  tip.style.left = left + 'px';
  tip.style.top = top + 'px';
}

function hideTooltip() {
  document.getElementById('mapTooltip').style.display = 'none';
}

function renderControls() {
  // Tabs
  document.querySelectorAll('#modeTabs .tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.mode === state.mode);
  });

  // Year pills
  const bar = document.getElementById('yearBar');
  bar.innerHTML = '';
  const availableYears = state.mode === 'pres' ? DATA.presYears : DATA.legYears;
  if (!availableYears.includes(state.year)) {
    state.year = availableYears[availableYears.length - 1];
  }
  DATA.presYears.forEach(yr => {
    const btn = document.createElement('button');
    btn.className = 'year-pill' + (yr === state.year ? ' active' : '');
    btn.textContent = yr;
    const enabled = availableYears.includes(yr);
    btn.disabled = !enabled;
    if (!enabled) btn.title = '此年份資料僅含總統大選';
    btn.addEventListener('click', () => {
      state.year = yr;
      if (DATA.legYears.includes(yr)) state.legYear = yr;
      renderAll();
    });
    bar.appendChild(btn);
  });

  // Color metric select visibility
  const metricSel = document.getElementById('colorMetric');
  metricSel.disabled = state.mode === 'reg';
  metricSel.value = state.colorMetric;

  document.getElementById('resetCountyBtn').style.display = state.selectedCounty ? 'inline-block' : 'none';

  // Constituency year dropdown sync
  const cy = document.getElementById('constYearSelect');
  if (cy.options.length === 0) {
    DATA.legYears.slice().reverse().forEach(y => {
      const opt = document.createElement('option');
      opt.value = y;
      opt.textContent = `${y} 立委選區`;
      cy.appendChild(opt);
    });
  }
  cy.value = state.legYear;
}

function renderMap() {
  const modeName = state.mode === 'pres' ? '總統大選' : state.mode === 'party' ? '不分區政黨票' : '區域立委席次';
  document.getElementById('mapTitle').textContent = `${state.year} ${modeName}各縣市分布`;

  let selectedEl = null;
  document.querySelectorAll('#taiwanMap .county-path').forEach(p => {
    const code = p.getAttribute('data-code');
    p.style.fill = getMapFill(code);
    const isSel = state.selectedCounty === code;
    p.classList.toggle('selected', isSel);
    if (isSel) selectedEl = p;
  });
  if (selectedEl && selectedEl.parentNode) {
    selectedEl.parentNode.appendChild(selectedEl);
  }

  const leg = document.getElementById('mapLegend');
  if (state.mode === 'reg') {
    leg.innerHTML = `
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.DPP}"></span>民進黨優勢</span>
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.KMT}"></span>國民黨優勢</span>
      <span class="legend-item"><span class="swatch" style="background:#94a3b8"></span>藍綠平手</span>
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.IND}"></span>無黨/小黨</span>
    `;
  } else if (state.colorMetric === 'winner') {
    leg.innerHTML = `
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.DPP}"></span>民進黨</span>
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.KMT}"></span>國民黨</span>
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.PFP}"></span>親民黨/宋</span>
      <span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR.TPP}"></span>民眾黨</span>
      <span class="muted">（色深＝領先幅度）</span>
    `;
  } else if (state.colorMetric === 'turnout') {
    leg.innerHTML = `<span class="legend-item"><span class="swatch" style="background:#f59e0b"></span>投票率熱度（50%–86%）</span>`;
  } else {
    leg.innerHTML = `<span class="legend-item"><span class="swatch" style="background:${CAMP_COLOR[state.colorMetric]}"></span>${CAMP_LABEL[state.colorMetric]}得票率（色深＝比率較高）</span>`;
  }
}

function renderDetailPanel() {
  const el = document.getElementById('detailPanel');
  const yr = String(state.year);
  const code = state.selectedCounty;
  const regionName = code ? getCountyName(code) : '全台灣 (22縣市)';

  if (state.mode === 'pres') {
    const d = code ? DATA.presidential[yr].counties[code] : DATA.presidential[yr].national;
    const wColor = CAMP_COLOR[d.winner] || CAMP_COLOR.OTH;
    let bars = '';
    d.candidates.forEach(c => {
      const col = CAMP_COLOR[c.camp] || CAMP_COLOR.OTH;
      bars += `
        <div class="bar-row">
          <div class="bar-meta">
            <span><span class="badge" style="background:${col};margin-right:5px;">${c.party}</span><b>${c.name}</b></span>
            <span class="num"><b>${c.pct.toFixed(2)}%</b> <span class="muted">(${fmtNum(c.votes)} 票)</span></span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${c.pct}%;background:${col};"></div></div>
        </div>`;
    });

    el.innerHTML = `
      <div class="region-head">
        <div class="region-name">${regionName} · ${yr} 總統大選</div>
        <div class="region-sub">有效票 ${fmtNum(d.valid)} · 選舉人數 ${fmtNum(d.electors)}</div>
      </div>
      <div class="kpi-grid" style="margin:10px 0 12px;">
        <div class="kpi">
          <div class="kpi-label">領先/當選</div>
          <div class="kpi-val" style="color:${wColor};">${d.winnerName}</div>
          <div class="kpi-note">${CAMP_LABEL[d.winner] || ''}</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">最高得票率</div>
          <div class="kpi-val">${d.winnerPct.toFixed(2)}%</div>
          <div class="kpi-note">領先 +${d.marginPct.toFixed(2)}%p</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">投票率</div>
          <div class="kpi-val">${d.turnout.toFixed(2)}%</div>
          <div class="kpi-note">總票 ${fmtNum(d.total)}</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">無效票率</div>
          <div class="kpi-val">${d.invalidRate.toFixed(2)}%</div>
          <div class="kpi-note">${fmtNum(d.invalid)} 張</div>
        </div>
      </div>
      <div class="bar-list">${bars}</div>
    `;
  } else if (state.mode === 'party') {
    const d = code ? DATA.legislative[yr].partyList.counties[code] : DATA.legislative[yr].partyList.national;
    const wColor = CAMP_COLOR[d.winner] || CAMP_COLOR.OTH;
    let bars = '';
    d.top.slice(0, 5).forEach(p => {
      const col = CAMP_COLOR[p.camp] || CAMP_COLOR.OTH;
      bars += `
        <div class="bar-row">
          <div class="bar-meta">
            <span><span class="badge" style="background:${col};margin-right:5px;">${p.party}</span>${p.fullName}</span>
            <span class="num"><b>${p.pct.toFixed(2)}%</b> <span class="muted">(${fmtNum(p.votes)} 票)</span></span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, p.pct * 1.4)}%;background:${col};"></div></div>
        </div>`;
    });
    el.innerHTML = `
      <div class="region-head">
        <div class="region-name">${regionName} · ${yr} 不分區政黨票</div>
        <div class="region-sub">有效政黨票 ${fmtNum(d.valid)}</div>
      </div>
      <div class="kpi-grid" style="margin:10px 0 12px;">
        <div class="kpi">
          <div class="kpi-label">第一大黨</div>
          <div class="kpi-val" style="color:${wColor};">${d.winnerParty}</div>
          <div class="kpi-note">得票率 ${d.winnerPct.toFixed(2)}%</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">領先幅度</div>
          <div class="kpi-val">+${d.marginPct.toFixed(2)}%p</div>
          <div class="kpi-note">對比第二大黨</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">投票率</div>
          <div class="kpi-val">${d.turnout ? d.turnout.toFixed(2) + '%' : '-'}</div>
          <div class="kpi-note">不分區選票</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">無效票率</div>
          <div class="kpi-val">${d.invalidRate ? d.invalidRate.toFixed(2) + '%' : '-'}</div>
          <div class="kpi-note">${fmtNum(d.invalid)} 張</div>
        </div>
      </div>
      <div class="bar-list">${bars}</div>
    `;
  } else {
    // Regional seat overview
    const leg = DATA.legislative[yr].regional;
    const list = code ? leg.constituencies.filter(c => c.countyCode === code) : leg.constituencies;
    const counts = { DPP: 0, KMT: 0, IND: 0, NPP: 0, TSP: 0, OTH: 0 };
    let splitCount = 0;
    list.forEach(c => {
      counts[c.winner in counts ? c.winner : 'OTH']++;
      if (c.splitPres) splitCount++;
    });
    const presD = code ? DATA.presidential[yr].counties[code] : DATA.presidential[yr].national;
    const partyD = code ? DATA.legislative[yr].partyList.counties[code] : DATA.legislative[yr].partyList.national;

    let seatBars = '';
    ['DPP', 'KMT', 'IND', 'NPP', 'TSP', 'OTH'].forEach(k => {
      if (counts[k] === 0) return;
      const pct = (counts[k] / list.length * 100);
      seatBars += `
        <div class="bar-row">
          <div class="bar-meta">
            <span><span class="badge" style="background:${CAMP_COLOR[k]};margin-right:5px;">${CAMP_LABEL[k]}</span>區域立委席次</span>
            <span class="num"><b>${counts[k]} 席</b> <span class="muted">(${pct.toFixed(1)}%)</span></span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%;background:${CAMP_COLOR[k]};"></div></div>
        </div>`;
    });

    el.innerHTML = `
      <div class="region-head">
        <div class="region-name">${regionName} · ${yr} 區域立委席次分布</div>
        <div class="region-sub">共 ${list.length} 個區域選區 · 分裂投票 ${splitCount} 區</div>
      </div>
      <div class="kpi-grid" style="margin:10px 0 12px;">
        <div class="kpi">
          <div class="kpi-label">區域席次總數</div>
          <div class="kpi-val">${list.length} 席</div>
          <div class="kpi-note">綠 ${counts.DPP} · 藍 ${counts.KMT}</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">分裂投票選區</div>
          <div class="kpi-val" style="color:#f59e0b;">${splitCount} 區</div>
          <div class="kpi-note">立委≠同區總統</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">同區總統第一</div>
          <div class="kpi-val" style="color:${CAMP_COLOR[presD.winner]};">${presD.winnerName}</div>
          <div class="kpi-note">${presD.winnerPct.toFixed(2)}%</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">同區政黨票第一</div>
          <div class="kpi-val" style="color:${CAMP_COLOR[partyD.winner]};">${partyD.winnerParty}</div>
          <div class="kpi-note">${partyD.winnerPct.toFixed(2)}%</div>
        </div>
      </div>
      <div class="bar-list">${seatBars}</div>
    `;
  }
}

function renderTrendChart() {
  const svg = document.getElementById('trendChart');
  const code = state.selectedCounty;
  const regionName = code ? getCountyName(code) : '全台灣';
  document.getElementById('trendTitle').textContent = `${regionName} 2000–2024 總統大選得票率演變`;
  document.getElementById('trendNote').textContent = (code && MERGED_NOTE_CODES.has(code))
    ? '註：2000–2008 已合併升格前原縣市票數重算'
    : '點擊年份點可切換地圖';

  const years = DATA.presYears;
  const W = 460, H = 165;
  const padL = 34, padR = 16, padT = 14, padB = 26;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const xPos = idx => padL + (idx / (years.length - 1)) * plotW;
  const yPos = pct => padT + plotH - (Math.min(80, Math.max(0, pct)) / 80) * plotH;

  let out = '';
  // Grid lines 0, 20, 40, 60, 80
  [0, 20, 40, 60, 80].forEach(v => {
    const y = yPos(v);
    out += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="rgba(148,163,184,0.18)" stroke-width="1"/>`;
    out += `<text x="${padL - 5}" y="${y + 3}" text-anchor="end" fill="#94a3b8" font-size="9">${v}%</text>`;
  });

  // Selected year vertical highlight
  const activeIdx = years.indexOf(state.year);
  if (activeIdx >= 0) {
    const ax = xPos(activeIdx);
    out += `<line x1="${ax}" y1="${padT}" x2="${ax}" y2="${H - padB}" stroke="#d97706" stroke-width="1.5" stroke-dasharray="3 2" opacity="0.8"/>`;
  }

  // Series: DPP, KMT, PFP(2000,2012,2016,2020), TPP(2024)
  const seriesDefs = [
    { camp: 'DPP', color: CAMP_COLOR.DPP },
    { camp: 'KMT', color: CAMP_COLOR.KMT },
    { camp: 'PFP', color: CAMP_COLOR.PFP },
    { camp: 'TPP', color: CAMP_COLOR.TPP }
  ];

  seriesDefs.forEach(s => {
    const pts = [];
    years.forEach((yr, idx) => {
      const d = code ? DATA.presidential[String(yr)].counties[code] : DATA.presidential[String(yr)].national;
      const cand = d.candidates.find(c => c.camp === s.camp);
      if (cand) pts.push({ idx, yr, pct: cand.pct, x: xPos(idx), y: yPos(cand.pct) });
    });
    if (pts.length >= 2) {
      const dStr = pts.map((p, i) => (i === 0 ? 'M' : 'L') + `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
      out += `<path d="${dStr}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    pts.forEach(p => {
      const r = p.yr === state.year ? 4.5 : 3;
      out += `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${r}" fill="${s.color}" stroke="#0f172a" stroke-width="1" style="cursor:pointer" data-yr="${p.yr}">
        <title>${p.yr} ${CAMP_LABEL[s.camp]}：${p.pct.toFixed(2)}%</title>
      </circle>`;
    });
  });

  // X-axis labels
  years.forEach((yr, idx) => {
    const x = xPos(idx);
    const active = yr === state.year;
    out += `<text x="${x}" y="${H - 8}" text-anchor="middle" fill="${active ? '#d97706' : '#94a3b8'}" font-size="10" font-weight="${active ? '800' : '500'}" style="cursor:pointer" data-yr="${yr}">${yr}</text>`;
  });

  svg.innerHTML = out;
  svg.querySelectorAll('[data-yr]').forEach(node => {
    node.addEventListener('click', () => {
      const y = Number(node.getAttribute('data-yr'));
      state.year = y;
      if (DATA.legYears.includes(y)) state.legYear = y;
      renderAll();
    });
  });
}

function makeStackBar(items) {
  const total = items.reduce((a, b) => a + b.pct, 0);
  let html = '<div class="stack-bar">';
  items.forEach(it => {
    if (it.pct <= 0) return;
    const col = CAMP_COLOR[it.camp] || CAMP_COLOR.OTH;
    html += `<div style="width:${it.pct}%;background:${col};" title="${it.label}: ${it.pct.toFixed(2)}%"></div>`;
  });
  if (total < 99.9) {
    html += `<div style="width:${Math.max(0, 100 - total)}%;background:rgba(148,163,184,0.28);" title="其他: ${(100 - total).toFixed(2)}%"></div>`;
  }
  html += '</div>';
  return html;
}

const COUNTY_ORDER = Object.fromEntries(DATA.counties.map((c, i) => [c.code, i]));

function renderConstituencies() {
  const yr = String(state.legYear);
  const all = DATA.legislative[yr].regional.constituencies;
  const code = state.selectedCounty;
  const regionName = code ? getCountyName(code) : '全台灣 73 選區';

  document.getElementById('constTitle').textContent = `${yr} ${regionName} · 區域立委 × 同選區總統 × 同選區政黨票`;

  let list = (code ? all.filter(c => c.countyCode === code) : all.slice())
    .sort((a, b) => (COUNTY_ORDER[a.countyCode] - COUNTY_ORDER[b.countyCode]) || (a.area - b.area));

  // Seat summary before camp filter
  const counts = { DPP: 0, KMT: 0, IND: 0, NPP: 0, TSP: 0, OTH: 0 };
  let splitCnt = 0;
  list.forEach(c => {
    counts[c.winner in counts ? c.winner : 'OTH']++;
    if (c.splitPres) splitCnt++;
  });
  let pillsHtml = `<span class="seat-pill">共 ${list.length} 選區</span>`;
  ['DPP', 'KMT', 'IND', 'NPP', 'TSP', 'OTH'].forEach(k => {
    if (counts[k] > 0) {
      pillsHtml += `<span class="seat-pill"><span class="swatch" style="background:${CAMP_COLOR[k]}"></span>${CAMP_LABEL[k]} ${counts[k]}</span>`;
    }
  });
  pillsHtml += `<span class="seat-pill" style="color:#f59e0b;">⚡ 分裂投票（立委≠總統）${splitCnt} 區</span>`;
  document.getElementById('seatSummary').innerHTML = pillsHtml;

  // Apply filter & search
  if (state.constFilter === 'SPLIT') {
    list = list.filter(c => c.splitPres);
  } else if (state.constFilter === 'IND') {
    list = list.filter(c => c.winner !== 'DPP' && c.winner !== 'KMT');
  } else if (state.constFilter !== 'ALL') {
    list = list.filter(c => c.winner === state.constFilter);
  }

  const q = state.constQuery.trim().toLowerCase();
  if (q) {
    list = list.filter(c =>
      c.label.toLowerCase().includes(q) ||
      c.depts.join(' ').toLowerCase().includes(q) ||
      c.regTop.some(r => r.name.toLowerCase().includes(q))
    );
  }

  const container = document.getElementById('constList');
  if (list.length === 0) {
    container.innerHTML = `<div class="muted" style="padding:14px;">查無符合條件的區域立委選區。</div>`;
    return;
  }

  let html = '';
  list.forEach(c => {
    const isOpen = state.expandedCids.has(`${yr}-${c.id}`);
    const wCol = CAMP_COLOR[c.winner] || CAMP_COLOR.OTH;
    const pTop = c.presTop[0];
    const ptTop = c.partyTop[0];

    const regBar = makeStackBar(c.regTop.map(r => ({ camp: r.camp, pct: r.pct, label: `${r.name}(${r.party})` })));
    const presBar = makeStackBar(c.presTop.map(r => ({ camp: r.camp, pct: r.pct, label: `${r.name}(${r.party})` })));
    const partyBar = makeStackBar(c.partyTop.map(r => ({ camp: r.camp, pct: r.pct, label: r.party })));

    const deptsText = c.depts.length > 5 ? c.depts.slice(0, 5).join('、') + ` 等${c.depts.length}區` : c.depts.join('、');

    html += `
      <div class="const-card ${isOpen ? 'open' : ''}" data-cid="${yr}-${c.id}">
        <div class="const-top">
          <div class="const-name">
            <span class="badge" style="background:${wCol};margin-right:5px;">${c.winnerParty}</span>${c.label}
          </div>
          <div style="display:flex;gap:4px;align-items:center;">
            ${c.splitPres ? '<span class="badge-outline" title="區域立委當選陣營與同選區總統最高票陣營不同">分裂</span>' : ''}
            <span class="muted num" style="font-size:10px;">差 ${c.marginPct.toFixed(1)}%p</span>
          </div>
        </div>
        <div class="const-depts" title="${c.depts.join('、')}">${deptsText}</div>

        <div class="tri-row">
          <span class="tri-label">區域立委</span>
          ${regBar}
          <span class="tri-val"><b>${c.winnerName}</b> ${c.winnerPct.toFixed(1)}%</span>
        </div>
        <div class="tri-row">
          <span class="tri-label">同區總統</span>
          ${presBar}
          <span class="tri-val">${pTop.name} ${pTop.pct.toFixed(1)}%</span>
        </div>
        <div class="tri-row" style="margin-bottom:0;">
          <span class="tri-label">同區政黨</span>
          ${partyBar}
          <span class="tri-val">${ptTop.party} ${ptTop.pct.toFixed(1)}%</span>
        </div>

        <div class="const-expand">
          <div class="expand-grid">
            <div>
              <div class="expand-col-title">區域立委 (差 ${fmtNum(c.marginVotes)} 票)</div>
              ${c.regTop.map(r => `<div class="expand-line"><span><span class="swatch" style="background:${CAMP_COLOR[r.camp] || CAMP_COLOR.OTH};margin-right:3px;"></span>${r.name}</span><span>${r.pct.toFixed(2)}%</span></div>`).join('')}
            </div>
            <div>
              <div class="expand-col-title">同選區總統分布</div>
              ${c.presTop.map(r => `<div class="expand-line"><span><span class="swatch" style="background:${CAMP_COLOR[r.camp] || CAMP_COLOR.OTH};margin-right:3px;"></span>${r.name}</span><span>${r.pct.toFixed(2)}%</span></div>`).join('')}
            </div>
            <div>
              <div class="expand-col-title">同選區不分區政黨票</div>
              ${c.partyTop.map(r => `<div class="expand-line"><span><span class="swatch" style="background:${CAMP_COLOR[r.camp] || CAMP_COLOR.OTH};margin-right:3px;"></span>${r.party}</span><span>${r.pct.toFixed(2)}%</span></div>`).join('')}
            </div>
          </div>
          <div class="muted" style="margin-top:6px;font-size:10px;">
            區域有效票 ${fmtNum(c.valid)} · 廢票率 ${c.invalidRate.toFixed(2)}% · 投票率 ${c.turnout.toFixed(2)}%
          </div>
        </div>
      </div>`;
  });

  container.innerHTML = html;
  container.querySelectorAll('.const-card').forEach(card => {
    card.addEventListener('click', () => {
      const key = card.getAttribute('data-cid');
      if (state.expandedCids.has(key)) state.expandedCids.delete(key);
      else state.expandedCids.add(key);
      card.classList.toggle('open');
    });
  });
}

function renderAll() {
  renderControls();
  renderMap();
  renderDetailPanel();
  renderTrendChart();
  renderConstituencies();
}

// Event bindings
document.querySelectorAll('#modeTabs .tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    state.mode = btn.dataset.mode;
    if (state.mode !== 'pres' && !DATA.legYears.includes(state.year)) {
      state.year = state.legYear;
    }
    renderAll();
  });
});

document.getElementById('colorMetric').addEventListener('change', e => {
  state.colorMetric = e.target.value;
  renderMap();
});

document.getElementById('resetCountyBtn').addEventListener('click', () => {
  state.selectedCounty = null;
  renderAll();
});

document.getElementById('constYearSelect').addEventListener('change', e => {
  state.legYear = Number(e.target.value);
  if (state.mode !== 'pres') state.year = state.legYear;
  renderAll();
});

document.getElementById('constFilterCamp').addEventListener('change', e => {
  state.constFilter = e.target.value;
  renderConstituencies();
});

document.getElementById('constSearch').addEventListener('input', e => {
  state.constQuery = e.target.value;
  renderConstituencies();
});

document.getElementById('playBtn').addEventListener('click', () => {
  const btn = document.getElementById('playBtn');
  if (state.playing) {
    clearInterval(state.timer);
    state.playing = false;
    btn.textContent = '▶ 播放 2000–2024 演變';
    return;
  }
  state.playing = true;
  btn.textContent = '⏸ 暫停播放';
  const years = state.mode === 'pres' ? DATA.presYears : DATA.legYears;
  let idx = years.indexOf(state.year);
  state.timer = setInterval(() => {
    idx = (idx + 1) % years.length;
    state.year = years[idx];
    if (DATA.legYears.includes(state.year)) state.legYear = state.year;
    renderAll();
  }, 1300);
});

const themeBtn = document.getElementById('themeToggleBtn');
function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  themeBtn.textContent = theme === 'light' ? '🌙 深色' : '☀️ 淺色';
  try { localStorage.setItem('tw_elec_theme', theme); } catch (_) {}
}
const savedTheme = (() => { try { return localStorage.getItem('tw_elec_theme'); } catch (_) { return null; } })();
applyTheme(savedTheme || (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
themeBtn.addEventListener('click', () => {
  const cur = document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
  applyTheme(cur === 'light' ? 'dark' : 'light');
});

buildMapOnce();
renderAll();
</script>
</body>
</html>
"""


def main():
    with open(DATA_JSON, encoding="utf-8") as f:
        raw_json = f.read()
    html = HTML_TEMPLATE.replace("__ELECTION_DATA_JSON__", raw_json)
    for target_path in (OUT_HTML, ROOT_INDEX_HTML):
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Built {target_path} ({os.path.getsize(target_path):,} bytes)")


if __name__ == "__main__":
    main()
