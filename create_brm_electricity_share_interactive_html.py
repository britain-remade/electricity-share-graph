import base64
import json
from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent

DATA_CSV_PATH = ROOT_DIR / "raw-data" / "electricity-share" / "data_annual_1990_2024.csv"
LOGO_PATH = ROOT_DIR / "brand-assets" / "logos" / "BRM-Logo-Colour@2x.png"
OUTPUT_HTML_PATH = (
    ROOT_DIR
    / "interactive-charts"
    / "electricity-share"
    / "preview"
    / "brm_electricity_share_levels_2000_2024_index_label_style_interactive.html"
)

BR_RED = "#E8000D"
BR_NAVY = "#000032"
BR_BLACK = "#000000"
BR_WHITE = "#FFFFFF"
GRID_GREY = "#D9DDE6"
SECONDARY_LINE = "#AEB8CC"

COUNTRY_COLORS = {
    "Sweden": "#116DAA",
    "France": "#0E5BA8",
    "China": "#E12A0A",
    "United Kingdom": BR_RED,
}

SPECIAL_ORDER = ["Sweden", "France", "China", "United Kingdom"]

BACKGROUND_EXCLUSIONS = {"Iceland", "Lithuania", "Luxembourg"}


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Britain Remade Interactive Electricity Share Chart</title>
  <style>
    @font-face {
      font-family: "FS Elliot";
      src: local("FS Elliot"), local("FSElliot");
      font-weight: 400;
    }
    @font-face {
      font-family: "FS Elliot";
      src: local("FS Elliot Bold"), local("FSElliot-Bold"), local("FS Elliot");
      font-weight: 700;
    }
    :root {
      --br-red: __BR_RED__;
      --br-navy: __BR_NAVY__;
      --br-black: __BR_BLACK__;
      --grid-grey: __GRID_GREY__;
      --secondary-line: __SECONDARY_LINE__;
      --paper: __BR_WHITE__;
      --subtitle: #5b5f69;
    }
    * {
      box-sizing: border-box;
    }
    body {
      margin: 0;
      background: var(--paper);
      color: var(--br-black);
      font-family: "FS Elliot", "Helvetica Neue", Arial, sans-serif;
    }
    .page {
      max-width: 1400px;
      margin: 0 auto;
      padding: 12px 16px 16px;
    }
    .top-rule {
      width: 100%;
      height: 2px;
      background: var(--br-navy);
      margin-bottom: 10px;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 0;
    }
    .headline-block {
      flex: 1 1 auto;
      min-width: 0;
      max-width: 980px;
    }
    .headline {
      margin: 0;
      font-size: clamp(24px, 3.7vw, 44px);
      line-height: 1.01;
      font-weight: 700;
      letter-spacing: -0.035em;
    }
    .subhead {
      margin: 8px 0 0;
      font-size: clamp(16px, 1.8vw, 24px);
      line-height: 1.08;
      font-weight: 400;
      letter-spacing: -0.02em;
      color: var(--subtitle);
      max-width: 980px;
    }
    .brand {
      flex: 0 0 auto;
      width: min(238px, 18vw);
      min-width: 148px;
    }
    .brand img {
      width: 100%;
      height: auto;
      display: block;
    }
    .mobile-brand {
      display: none;
      margin-top: 8px;
    }
    .mobile-brand img {
      display: block;
      width: min(112px, 28vw);
      min-width: 72px;
      height: auto;
      margin-left: auto;
    }
    .chart-wrap {
      position: relative;
      margin-top: 0;
    }
    #chart {
      width: 100%;
      height: auto;
      display: block;
      overflow: visible;
    }
    .tooltip {
      position: absolute;
      display: none;
      min-width: 190px;
      max-width: 260px;
      pointer-events: none;
      z-index: 20;
      background: rgba(255, 255, 255, 0.98);
      border: 1px solid rgba(0, 0, 50, 0.12);
      box-shadow: 0 10px 24px rgba(0, 0, 50, 0.12);
      padding: 10px 12px;
      font-size: 14px;
      line-height: 1.25;
      color: var(--br-navy);
    }
    .tooltip-title {
      font-weight: 700;
      color: var(--br-black);
      margin-bottom: 4px;
    }
    .footer {
      margin-top: 4px;
      font-size: 12px;
      line-height: 1.35;
      color: rgba(0, 0, 50, 0.68);
    }
    @media (max-width: 980px) {
      .page {
        padding: 11px 14px 15px;
      }
      .header {
        gap: 12px;
      }
      .brand {
        width: min(210px, 22vw);
        min-width: 142px;
      }
    }
    @media (max-width: 760px) {
      .page {
        padding: 10px 12px 13px;
      }
      .top-rule {
        margin-bottom: 8px;
      }
      .header {
        gap: 10px;
        margin-bottom: 0;
      }
      .brand {
        width: min(148px, 26vw);
        min-width: 96px;
      }
      .subhead {
        margin-top: 6px;
        max-width: none;
      }
      .footer {
        margin-top: 4px;
        font-size: 11px;
      }
    }
    @media (max-height: 520px) and (orientation: landscape) {
      .page {
        padding: 8px 10px 10px;
      }
      .top-rule {
        margin-bottom: 6px;
      }
      .header {
        flex-direction: row;
        gap: 10px;
      }
      .headline {
        font-size: clamp(20px, 3vw, 30px);
      }
      .subhead {
        margin-top: 5px;
        font-size: clamp(13px, 1.8vw, 15px);
      }
      .brand {
        width: min(170px, 20vw);
        min-width: 116px;
      }
      .footer {
        margin-top: 3px;
        font-size: 10px;
      }
    }
    @media (orientation: portrait) and (max-width: 760px) {
      .page {
        padding-bottom: 14px;
      }
      .header {
        display: block;
      }
      .brand {
        display: none;
      }
      .mobile-brand {
        display: block;
      }
      .footer {
        margin-top: 6px;
      }
    }
  </style>
</head>
<body>
  <div class="page">
    <div class="top-rule"></div>
    <div class="header">
      <div class="headline-block">
        <h1 class="headline">Britain is still stuck in the electrification slow lane</h1>
        <p class="subhead">Electricity Share of Primary Energy Consumption, 2000-2024, OECD + China</p>
      </div>
      <div class="brand">
        <img alt="Britain Remade" src="data:image/png;base64,__LOGO_DATA__">
      </div>
    </div>

    <div class="chart-wrap" id="chart-wrap">
      <svg id="chart" viewBox="0 0 1400 620" preserveAspectRatio="xMidYMid meet" aria-label="Interactive line chart of electricity share of primary energy consumption"></svg>
      <div class="tooltip" id="tooltip"></div>
    </div>

    <div class="footer">
      Source: Our World in Data, based on Ember (2026) and Energy Institute Statistical Review of World Energy (2025). Primary energy uses the substitution method. Lithuania and Luxembourg excluded from chart backgrounds due to data artefacts. Iceland was excluded.
    </div>
    <div class="mobile-brand" aria-hidden="true">
      <img alt="Britain Remade" src="data:image/png;base64,__LOGO_DATA__">
    </div>
  </div>

  <script>
    const payload = __DATA_PAYLOAD__;

    const BR_RED = "__BR_RED__";
    const BR_NAVY = "__BR_NAVY__";
    const BR_BLACK = "__BR_BLACK__";
    const BR_WHITE = "__BR_WHITE__";
    const GRID_GREY = "__GRID_GREY__";
    const SECONDARY_LINE = "__SECONDARY_LINE__";

    const svg = document.getElementById("chart");
    const tooltip = document.getElementById("tooltip");
    const chartWrap = document.getElementById("chart-wrap");

    const yTicks = [0, 10, 20, 30, 40, 50];
    const years = payload.years;
    const xMin = years[0];
    const xMax = years[years.length - 1];
    const yMin = 0;
    const yMax = 55;
    const seriesByName = new Map(payload.series.map((series) => [series.name, series]));
    const seriesNodes = new Map();

    let selectedName = null;
    let hoverName = null;
    let currentLayout = null;
    let updateState = () => {};
    let renderFrame = null;

    function getLayout() {
      const containerWidth = Math.max(chartWrap.clientWidth || window.innerWidth || 320, 320);
      const viewportWidth = Math.max(window.innerWidth || containerWidth, containerWidth);
      const viewportHeight = Math.max(window.innerHeight || 0, 240);
      const isPortrait = viewportHeight >= viewportWidth;
      const isShortLandscape = viewportWidth > viewportHeight && viewportHeight <= 500 && viewportWidth <= 950;
      let layout;

      if (isShortLandscape) {
        layout = {
          mode: "phone-landscape",
          width: 980,
          height: 350,
          margin: { top: 10, right: 132, bottom: 42, left: 52 },
          xTicks: [2000, 2005, 2010, 2015, 2020, 2024],
          axisFontSize: 10,
          axisLabelFontSize: 11,
          labelFontSize: 9.5,
          labelPaddingX: 6,
          labelPaddingY: 3,
          labelGap: 20,
          labelMode: "inside",
          labelOffsetX: 10,
          focusLabelOffsetY: -12,
          endpointRadius: 3.3,
          otherLineWidth: 1.0,
          otherOpacity: 0.24,
          otherHitWidth: 14,
          specialHitWidth: 18,
          shortLabels: true
        };
      } else if (containerWidth <= 640 && isPortrait) {
        layout = {
          mode: "phone-portrait",
          width: 780,
          height: 860,
          margin: { top: 10, right: 18, bottom: 52, left: 56 },
          xTicks: [2000, 2010, 2024],
          axisFontSize: 10.5,
          axisLabelFontSize: 11,
          labelFontSize: 10,
          labelPaddingX: 6,
          labelPaddingY: 4,
          labelGap: 22,
          labelMode: "inside",
          labelOffsetX: 10,
          focusLabelOffsetY: -12,
          endpointRadius: 3.6,
          otherLineWidth: 1.0,
          otherOpacity: 0.24,
          otherHitWidth: 16,
          specialHitWidth: 22,
          shortLabels: true
        };
      } else if (containerWidth <= 740) {
        layout = {
          mode: "phone",
          width: 900,
          height: 540,
          margin: { top: 12, right: 18, bottom: 50, left: 58 },
          xTicks: [2000, 2010, 2024],
          axisFontSize: 11,
          axisLabelFontSize: 12,
          labelFontSize: 10,
          labelPaddingX: 6,
          labelPaddingY: 4,
          labelGap: 22,
          labelMode: "inside",
          labelOffsetX: 10,
          focusLabelOffsetY: -12,
          endpointRadius: 3.7,
          otherLineWidth: 1.0,
          otherOpacity: 0.24,
          otherHitWidth: 16,
          specialHitWidth: 22,
          shortLabels: true
        };
      } else if (containerWidth <= 980 && isPortrait) {
        layout = {
          mode: "tablet-portrait",
          width: 1100,
          height: 980,
          margin: { top: 12, right: 144, bottom: 54, left: 66 },
          xTicks: [2000, 2005, 2010, 2015, 2020, 2024],
          axisFontSize: 11,
          axisLabelFontSize: 13,
          labelFontSize: 10.5,
          labelPaddingX: 7,
          labelPaddingY: 4,
          labelGap: 26,
          labelMode: "outside",
          labelOffsetX: 16,
          focusLabelOffsetY: -15,
          endpointRadius: 4.0,
          otherLineWidth: 1.0,
          otherOpacity: 0.25,
          otherHitWidth: 13,
          specialHitWidth: 18,
          shortLabels: false
        };
      } else if (containerWidth <= 1080) {
        layout = {
          mode: "tablet",
          width: 1180,
          height: 650,
          margin: { top: 14, right: 160, bottom: 54, left: 68 },
          xTicks: [2000, 2005, 2010, 2015, 2020, 2024],
          axisFontSize: 11.5,
          axisLabelFontSize: 13,
          labelFontSize: 10.5,
          labelPaddingX: 7,
          labelPaddingY: 4,
          labelGap: 27,
          labelMode: "outside",
          labelOffsetX: 18,
          focusLabelOffsetY: -16,
          endpointRadius: 4.0,
          otherLineWidth: 1.0,
          otherOpacity: 0.26,
          otherHitWidth: 13,
          specialHitWidth: 18,
          shortLabels: false
        };
      } else {
        layout = {
          mode: "desktop",
          width: 1400,
          height: 620,
          margin: { top: 16, right: 190, bottom: 50, left: 72 },
          xTicks: [2000, 2005, 2010, 2015, 2020, 2024],
          axisFontSize: 12,
          axisLabelFontSize: 14,
          labelFontSize: 11,
          labelPaddingX: 7,
          labelPaddingY: 4,
          labelGap: 28,
          labelMode: "outside",
          labelOffsetX: 18,
          focusLabelOffsetY: -18,
          endpointRadius: 4.2,
          otherLineWidth: 1.0,
          otherOpacity: 0.26,
          otherHitWidth: 12,
          specialHitWidth: 18,
          shortLabels: false
        };
      }

      layout.plotWidth = layout.width - layout.margin.left - layout.margin.right;
      layout.plotHeight = layout.height - layout.margin.top - layout.margin.bottom;
      return layout;
    }

    function svgEl(tag, attrs = {}, parent = null) {
      const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
      Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
      if (parent) parent.appendChild(el);
      return el;
    }

    function xScale(year) {
      return currentLayout.margin.left + ((year - xMin) / (xMax - xMin)) * currentLayout.plotWidth;
    }

    function yScale(value) {
      return currentLayout.margin.top + (1 - (value - yMin) / (yMax - yMin)) * currentLayout.plotHeight;
    }

    function linePath(values) {
      let d = "";
      let drawing = false;
      values.forEach((value, index) => {
        if (value === null || Number.isNaN(value)) {
          drawing = false;
          return;
        }
        const x = xScale(years[index]).toFixed(2);
        const y = yScale(value).toFixed(2);
        d += drawing ? ` L ${x} ${y}` : `M ${x} ${y}`;
        drawing = true;
      });
      return d;
    }

    function lastPoint(series) {
      for (let i = series.values.length - 1; i >= 0; i -= 1) {
        const value = series.values[i];
        if (value !== null && !Number.isNaN(value)) {
          return { year: years[i], value };
        }
      }
      return null;
    }

    function formatPercent(value) {
      return `${value.toFixed(1)}%`;
    }

    function formatChange(value, baseValue) {
      const diff = value - baseValue;
      const sign = diff > 0 ? "+" : "";
      return `${sign}${diff.toFixed(1)}pp since 2000`;
    }

    function nearestDefinedPoint(series, svgX) {
      const ratio = Math.max(0, Math.min(1, (svgX - currentLayout.margin.left) / currentLayout.plotWidth));
      let index = Math.round(ratio * (years.length - 1));
      if (series.values[index] !== null && !Number.isNaN(series.values[index])) {
        return { year: years[index], value: series.values[index] };
      }

      for (let offset = 1; offset < years.length; offset += 1) {
        const left = index - offset;
        const right = index + offset;
        if (left >= 0 && series.values[left] !== null && !Number.isNaN(series.values[left])) {
          return { year: years[left], value: series.values[left] };
        }
        if (right < years.length && series.values[right] !== null && !Number.isNaN(series.values[right])) {
          return { year: years[right], value: series.values[right] };
        }
      }
      return null;
    }

    function activeSeries() {
      return hoverName ? seriesByName.get(hoverName) : selectedName ? seriesByName.get(selectedName) : null;
    }

    function specialStyle(kind, color) {
      if (kind === "uk") return { color, width: currentLayout.mode.startsWith("phone") ? 3.7 : 4.0 };
      return { color, width: currentLayout.mode.startsWith("phone") ? 3.1 : 3.4 };
    }

    function drawAxes(root) {
      const { margin, width, height, xTicks, axisFontSize, axisLabelFontSize } = currentLayout;

      yTicks.forEach((tick) => {
        const y = yScale(tick);
        svgEl("line", {
          x1: margin.left,
          x2: width - margin.right,
          y1: y,
          y2: y,
          stroke: GRID_GREY,
          "stroke-width": 1
        }, root);

        const label = svgEl("text", {
          x: margin.left - 14,
          y: y + 5,
          "text-anchor": "end",
          fill: BR_BLACK,
          "font-size": axisFontSize,
          "font-weight": 400
        }, root);
        label.textContent = `${tick}%`;
      });

      svgEl("line", {
        x1: margin.left,
        x2: margin.left,
        y1: margin.top,
        y2: height - margin.bottom,
        stroke: BR_BLACK,
        "stroke-width": 1
      }, root);

      xTicks.forEach((tick) => {
        const x = xScale(tick);
        const label = svgEl("text", {
          x,
          y: height - margin.bottom + 24,
          "text-anchor": tick === xTicks[0] ? "start" : tick === xTicks[xTicks.length - 1] ? "end" : "middle",
          fill: BR_BLACK,
          "font-size": axisFontSize,
          "font-weight": 700
        }, root);
        label.textContent = tick;
      });

      const axisLabelX = currentLayout.mode === "phone-portrait" ? 18 : 24;
      const axisLabelY = margin.top + currentLayout.plotHeight / 2;
      const axisLabel = svgEl("text", {
        x: axisLabelX,
        y: axisLabelY,
        fill: BR_BLACK,
        "font-size": axisLabelFontSize,
        "font-weight": 400,
        transform: `rotate(-90 ${axisLabelX} ${axisLabelY})`,
        "text-anchor": "middle"
      }, root);
      axisLabel.textContent = "Share of primary energy (%)";
    }

    function drawEndLabel(layer, text, color, x, y, options = {}) {
      const {
        anchor = "start",
        fontSize = currentLayout.labelFontSize,
        paddingX = currentLayout.labelPaddingX,
        paddingY = currentLayout.labelPaddingY
      } = options;

      const group = svgEl("g", {}, layer);
      const labelText = svgEl("text", {
        x,
        y,
        fill: BR_WHITE,
        "font-size": fontSize,
        "font-weight": 700,
        "text-anchor": anchor,
        "dominant-baseline": "middle"
      }, group);
      labelText.textContent = text.toUpperCase();

      const bbox = labelText.getBBox();
      const rect = svgEl("rect", {
        x: bbox.x - paddingX,
        y: bbox.y - paddingY,
        width: bbox.width + paddingX * 2,
        height: bbox.height + paddingY * 2,
        fill: color
      }, group);
      group.insertBefore(rect, labelText);
      return { group, bbox: rect.getBBox() };
    }

    function labelAnchor() {
      return currentLayout.labelMode === "inside" ? "end" : "start";
    }

    function labelX(point) {
      return currentLayout.labelMode === "inside"
        ? currentLayout.width - currentLayout.margin.right - 8
        : xScale(point.year) + currentLayout.labelOffsetX;
    }

    function labelText(series) {
      return currentLayout.shortLabels ? series.shortLabel : series.label;
    }

    function computeLabelPositions(definitions) {
      const positioned = definitions
        .map((definition, index) => {
          const point = lastPoint(definition.series);
          if (!point) return null;
          return {
            ...definition,
            index,
            point,
            targetY: yScale(point.value) + (definition.offsetY || 0)
          };
        })
        .filter(Boolean)
        .sort((a, b) => a.targetY === b.targetY ? a.index - b.index : a.targetY - b.targetY);

      if (!positioned.length) return [];

      const minY = currentLayout.margin.top + 12;
      const maxY = currentLayout.height - currentLayout.margin.bottom - 12;
      positioned[0].y = Math.max(positioned[0].targetY, minY);

      for (let index = 1; index < positioned.length; index += 1) {
        positioned[index].y = Math.max(positioned[index].targetY, positioned[index - 1].y + currentLayout.labelGap);
      }

      const overflow = positioned[positioned.length - 1].y - maxY;
      if (overflow > 0) {
        positioned[positioned.length - 1].y -= overflow;
        for (let index = positioned.length - 2; index >= 0; index -= 1) {
          positioned[index].y = Math.min(positioned[index].y, positioned[index + 1].y - currentLayout.labelGap);
        }
        if (positioned[0].y < minY) {
          const shift = minY - positioned[0].y;
          positioned.forEach((item) => {
            item.y += shift;
          });
        }
      }

      return positioned.map((item) => ({
        ...item,
        x: labelX(item.point),
        anchor: labelAnchor()
      }));
    }

    function showTooltip(event, series, svgX) {
      const point = nearestDefinedPoint(series, svgX) || lastPoint(series);
      if (!point) return;
      tooltip.innerHTML = `
        <div class="tooltip-title">${series.name}</div>
        <div>${point.year}: ${formatPercent(point.value)}</div>
        <div>${formatChange(point.value, series.baseValue)}</div>
      `;
      tooltip.style.display = "block";

      const wrapRect = chartWrap.getBoundingClientRect();
      let left = event.clientX - wrapRect.left + 16;
      let top = event.clientY - wrapRect.top + 16;
      requestAnimationFrame(() => {
        const tooltipRect = tooltip.getBoundingClientRect();
        if (left + tooltipRect.width > wrapRect.width - 12) {
          left = wrapRect.width - tooltipRect.width - 12;
        }
        if (top + tooltipRect.height > wrapRect.height - 12) {
          top = wrapRect.height - tooltipRect.height - 12;
        }
        tooltip.style.left = `${Math.max(12, left)}px`;
        tooltip.style.top = `${Math.max(12, top)}px`;
      });
    }

    function hideTooltip() {
      tooltip.style.display = "none";
    }

    function render() {
      currentLayout = getLayout();
      svg.setAttribute("viewBox", `0 0 ${currentLayout.width} ${currentLayout.height}`);
      svg.innerHTML = "";
      seriesNodes.clear();

      const axisLayer = svgEl("g", {}, svg);
      const otherLayer = svgEl("g", {}, svg);
      const specialLayer = svgEl("g", {}, svg);
      const focusLayer = svgEl("g", {}, svg);
      const labelLayer = svgEl("g", {}, svg);
      const interactionLayer = svgEl("g", {}, svg);

      drawAxes(axisLayer);

      payload.series.forEach((series) => {
        const d = linePath(series.values);
        if (!d) return;

        const style = series.kind === "other"
          ? { color: SECONDARY_LINE, width: currentLayout.otherLineWidth, opacity: currentLayout.otherOpacity }
          : { ...specialStyle(series.kind, series.color), opacity: 1 };

        const layer = series.kind === "other" ? otherLayer : specialLayer;
        const visible = svgEl("path", {
          d,
          fill: "none",
          stroke: style.color,
          "stroke-width": style.width,
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
          opacity: style.opacity
        }, layer);

        const hit = svgEl("path", {
          d,
          fill: "none",
          stroke: "transparent",
          "stroke-width": series.kind === "other" ? currentLayout.otherHitWidth : currentLayout.specialHitWidth,
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
          style: "pointer-events: stroke; cursor: pointer;"
        }, interactionLayer);

        hit.addEventListener("pointerenter", () => {
          hoverName = series.name;
          updateState();
        });

        hit.addEventListener("pointermove", (event) => {
          hoverName = series.name;
          const rect = svg.getBoundingClientRect();
          const svgX = ((event.clientX - rect.left) / rect.width) * currentLayout.width;
          showTooltip(event, series, svgX);
          updateState();
        });

        hit.addEventListener("pointerleave", () => {
          hoverName = null;
          hideTooltip();
          updateState();
        });

        hit.addEventListener("click", (event) => {
          selectedName = selectedName === series.name ? null : series.name;
          hoverName = selectedName ? series.name : null;
          if (selectedName) {
            const rect = svg.getBoundingClientRect();
            const svgX = ((event.clientX - rect.left) / rect.width) * currentLayout.width;
            showTooltip(event, series, svgX);
          } else {
            hideTooltip();
          }
          updateState();
        });

        seriesNodes.set(series.name, { series, visible });
      });

      const labelDefinitions = payload.labels
        .map((name) => seriesByName.get(name))
        .filter(Boolean)
        .map((series) => ({
          series,
          text: labelText(series),
          color: series.color
        }));

      computeLabelPositions(labelDefinitions).forEach((item) => {
        const pointX = xScale(item.point.year);
        const pointY = yScale(item.point.value);

        svgEl("circle", {
          cx: pointX,
          cy: pointY,
          r: currentLayout.endpointRadius,
          fill: item.color
        }, labelLayer);

        drawEndLabel(labelLayer, item.text, item.color, item.x, item.y, { anchor: item.anchor });
      });

      const focusPath = svgEl("path", {
        fill: "none",
        stroke: BR_BLACK,
        "stroke-width": 2.8,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
        opacity: 0
      }, focusLayer);

      const focusDot = svgEl("circle", {
        r: currentLayout.endpointRadius,
        fill: BR_BLACK,
        opacity: 0
      }, focusLayer);

      let focusLabel = null;

      updateState = function() {
        const current = activeSeries();

        payload.series.forEach((series) => {
          const node = seriesNodes.get(series.name);
          if (!node) return;
          const path = node.visible;
          if (series.kind === "other") {
            const opacity = current
              ? (series.name === current.name ? 0.12 : 0.12)
              : currentLayout.otherOpacity;
            path.setAttribute("opacity", current ? 0.12 : currentLayout.otherOpacity);
            path.setAttribute("stroke-width", currentLayout.otherLineWidth);
          } else {
            const style = specialStyle(series.kind, series.color);
            const isActive = current && current.name === series.name;
            path.setAttribute("stroke-width", isActive ? style.width + 0.8 : style.width);
            path.setAttribute("opacity", current && current.kind === "other" ? 0.85 : 1);
          }
        });

        if (focusLabel) {
          focusLabel.group.remove();
          focusLabel = null;
        }

        if (current && current.kind === "other") {
          const point = lastPoint(current);
          focusPath.setAttribute("d", linePath(current.values));
          focusPath.setAttribute("opacity", 1);
          focusDot.setAttribute("cx", xScale(point.year));
          focusDot.setAttribute("cy", yScale(point.value));
          focusDot.setAttribute("opacity", 1);

          const focusAnchor = labelAnchor();
          const focusX = labelX(point);
          const focusY = yScale(point.value) + currentLayout.focusLabelOffsetY;
          focusLabel = drawEndLabel(
            focusLayer,
            currentLayout.shortLabels ? current.shortLabel : current.name,
            BR_BLACK,
            focusX,
            focusY,
            { anchor: focusAnchor }
          );
        } else {
          focusPath.setAttribute("opacity", 0);
          focusDot.setAttribute("opacity", 0);
        }
      };

      updateState();
    }

    function scheduleRender() {
      if (renderFrame !== null) cancelAnimationFrame(renderFrame);
      renderFrame = requestAnimationFrame(() => {
        renderFrame = null;
        render();
      });
    }

    if (window.ResizeObserver) {
      const resizeObserver = new ResizeObserver(() => scheduleRender());
      resizeObserver.observe(chartWrap);
    }
    window.addEventListener("resize", scheduleRender);
    window.addEventListener("orientationchange", scheduleRender);

    render();
  </script>
</body>
</html>
"""


def load_annual_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_CSV_PATH)
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
    df["ElecSharePct"] = pd.to_numeric(df["ElecSharePct"], errors="coerce")
    df = df.dropna(subset=["Country", "Year", "ElecSharePct"]).copy()
    df["Year"] = df["Year"].astype(int)
    df = df[(df["Year"] >= 2000) & (df["Year"] <= 2024)].copy()
    df = df[~df["Country"].isin(BACKGROUND_EXCLUSIONS)].copy()
    return df.sort_values(["Country", "Year"]).reset_index(drop=True)


def country_kind(country: str) -> str:
    if country == "United Kingdom":
        return "uk"
    if country in COUNTRY_COLORS:
        return "special"
    return "other"


def build_payload(df: pd.DataFrame) -> dict:
    years = list(range(2000, 2025))
    series_payload = []
    for country, group in df.groupby("Country", sort=True):
        value_by_year = {int(row.Year): float(row.ElecSharePct) for row in group.itertuples()}
        values = [round(value_by_year.get(year), 4) if year in value_by_year else None for year in years]
        first_value = next((value for value in values if value is not None), None)
        series_payload.append(
            {
                "name": country,
                "label": country,
                "shortLabel": "UK" if country == "United Kingdom" else country,
                "kind": country_kind(country),
                "color": COUNTRY_COLORS.get(country, SECONDARY_LINE),
                "baseValue": first_value,
                "values": values,
            }
        )

    return {
        "years": years,
        "labels": SPECIAL_ORDER,
        "series": series_payload,
    }


def logo_data_uri() -> str:
    return base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")


def render_html(payload: dict, logo_b64: str) -> str:
    return (
        HTML_TEMPLATE.replace("__DATA_PAYLOAD__", json.dumps(payload))
        .replace("__LOGO_DATA__", logo_b64)
        .replace("__BR_RED__", BR_RED)
        .replace("__BR_NAVY__", BR_NAVY)
        .replace("__BR_BLACK__", BR_BLACK)
        .replace("__BR_WHITE__", BR_WHITE)
        .replace("__GRID_GREY__", GRID_GREY)
        .replace("__SECONDARY_LINE__", SECONDARY_LINE)
    )


def main() -> None:
    df = load_annual_data()
    payload = build_payload(df)
    html = render_html(payload, logo_data_uri())
    OUTPUT_HTML_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT_HTML_PATH}")


if __name__ == "__main__":
    main()
