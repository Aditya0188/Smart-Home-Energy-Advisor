/* ============================================================
   charts.js — Chart.js 4 chart initialisation for the Dashboard
   Called by dashboard.html via initDashboardCharts(data)
   ============================================================ */

"use strict";

// ── Colour palettes ───────────────────────────────────────────
const COLORS_RICH = [
  "#f7c948","#3b82f6","#22c55e","#ef4444","#a855f7",
  "#f97316","#06b6d4","#ec4899","#84cc16","#14b8a6",
  "#eab308","#8b5cf6","#10b981","#f43f5e","#0ea5e9",
];

const CHART_FONT = {
  family: "'Inter', system-ui, sans-serif",
  size:   12,
};

// Resolve CSS var colours (works in both dark/light mode)
function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

// ── Common defaults ───────────────────────────────────────────
function buildDefaults() {
  const gridColor  = "rgba(255,255,255,0.06)";
  const textColor  = "#8892a4";
  return { gridColor, textColor };
}

// ── PIE CHART — appliance consumption ─────────────────────────
function buildPieChart(labels, data) {
  const ctx = document.getElementById("pieChart");
  if (!ctx) return;

  // Truncate long labels for the legend
  const shortLabels = labels.map(l => l.length > 22 ? l.slice(0, 20) + "…" : l);

  return new Chart(ctx, {
    type: "doughnut",
    data: {
      labels:   shortLabels,
      datasets: [{
        data,
        backgroundColor: COLORS_RICH,
        borderColor:     "transparent",
        hoverOffset:     8,
      }],
    },
    options: {
      responsive:       true,
      maintainAspectRatio: false,
      cutout:           "62%",
      plugins: {
        legend: {
          position:   "right",
          labels: {
            font:       CHART_FONT,
            color:      "#8892a4",
            boxWidth:   12,
            padding:    10,
          },
        },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.label}: ${ctx.parsed.toFixed(1)} kWh`,
          },
        },
      },
    },
  });
}

// ── MONTHLY BAR + LINE CHART ───────────────────────────────────
function buildMonthlyChart(labels, kwh, bills) {
  const ctx = document.getElementById("monthlyChart");
  if (!ctx) return;
  const { gridColor, textColor } = buildDefaults();

  return new Chart(ctx, {
    data: {
      labels,
      datasets: [
        {
          type:            "bar",
          label:           "Consumption (kWh)",
          data:            kwh,
          backgroundColor: "rgba(247,201,72,0.7)",
          borderRadius:    6,
          yAxisID:         "y",
        },
        {
          type:            "line",
          label:           "Bill (₹)",
          data:            bills,
          borderColor:     "#ef4444",
          backgroundColor: "rgba(239,68,68,0.08)",
          borderWidth:     2,
          pointRadius:     4,
          pointBackgroundColor: "#ef4444",
          fill:            true,
          tension:         0.35,
          yAxisID:         "y1",
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { labels: { font: CHART_FONT, color: textColor } },
      },
      scales: {
        x: {
          grid:  { color: gridColor },
          ticks: { font: CHART_FONT, color: textColor },
        },
        y: {
          position: "left",
          grid:     { color: gridColor },
          ticks:    { font: CHART_FONT, color: textColor, callback: v => `${v} kWh` },
        },
        y1: {
          position: "right",
          grid:     { drawOnChartArea: false },
          ticks:    { font: CHART_FONT, color: "#ef4444", callback: v => `₹${v}` },
        },
      },
    },
  });
}

// ── HOURLY LINE CHART ─────────────────────────────────────────
function buildHourlyChart(hourlyKwh) {
  const ctx = document.getElementById("hourlyChart");
  if (!ctx) return;
  const { gridColor, textColor } = buildDefaults();

  const labels = Array.from({length: 24}, (_, i) => `${String(i).padStart(2,"0")}:00`);

  // Colour area: peak hours (18–22) orange, rest blue
  const pointColors = labels.map((_, i) => (i >= 18 && i < 22) ? "#f97316" : "#3b82f6");

  return new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label:           "kWh / hour",
        data:            hourlyKwh,
        borderColor:     "#3b82f6",
        backgroundColor: "rgba(59,130,246,0.1)",
        borderWidth:     2,
        pointRadius:     3,
        pointBackgroundColor: pointColors,
        fill:            true,
        tension:         0.4,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { font: CHART_FONT, color: textColor } },
        tooltip: { callbacks: { label: c => ` ${c.parsed.y.toFixed(2)} kWh` } },
      },
      scales: {
        x: {
          grid:  { color: gridColor },
          ticks: { font: {...CHART_FONT, size:10}, color: textColor, maxRotation: 0, autoSkip: true, maxTicksLimit: 12 },
        },
        y: {
          grid:  { color: gridColor },
          ticks: { font: CHART_FONT, color: textColor, callback: v => `${v} kWh` },
        },
      },
    },
  });
}

// ── CATEGORY HORIZONTAL BAR ───────────────────────────────────
function buildCategoryChart(labels, data) {
  const ctx = document.getElementById("categoryChart");
  if (!ctx) return;
  const { gridColor, textColor } = buildDefaults();

  return new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label:           "kWh / month",
        data,
        backgroundColor: COLORS_RICH.slice(0, labels.length),
        borderRadius:    6,
      }],
    },
    options: {
      indexAxis:   "y",
      responsive:  true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: c => ` ${c.parsed.x.toFixed(1)} kWh` } },
      },
      scales: {
        x: {
          grid:  { color: gridColor },
          ticks: { font: CHART_FONT, color: textColor },
        },
        y: {
          grid:  { display: false },
          ticks: { font: CHART_FONT, color: textColor },
        },
      },
    },
  });
}

// ── PUBLIC ENTRY POINT ────────────────────────────────────────
function initDashboardCharts(data) {
  buildPieChart     (data.appliance_labels, data.appliance_kwh);
  buildMonthlyChart (data.monthly_labels,   data.monthly_kwh, data.monthly_bill);
  buildHourlyChart  (data.hourly_kwh);
  buildCategoryChart(data.category_labels,  data.category_kwh);
}
