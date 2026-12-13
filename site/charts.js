/* Dependency-free SVG bar charts for the comparison page (works on GitHub Pages).
 * The chart only DRAWS numbers it is given: app.js passes the averages returned by scheduler.js,
 * the same results that fill the comparison table. No values are computed or hard-coded here.
 */
(function (root) {
  'use strict';
  const W = 420, H = 290, M = { l: 46, r: 10, t: 30, b: 62 };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = (n) => Number(n).toFixed(2).replace(/\.00$/, '').replace(/(\.\d)0$/, '$1');

  /* A "nice" tick step (1, 2, 2.5, 5 x 10^k) giving about `ticks` intervals up to max. */
  function niceStep(max, ticks = 4) {
    const raw = max / ticks;
    const pow = Math.pow(10, Math.floor(Math.log10(raw)));
    for (const m of [1, 2, 2.5, 5, 10]) if (raw <= m * pow + 1e-12) return m * pow;
    return 10 * pow;
  }

  /* items: [{ algo, label, lines:[...], value, exact }]  opts: { metric: 'WT'|'TAT', title, unit } */
  function barChartSvg(items, opts) {
    const metric = opts.metric, unit = opts.unit || 'وحدات زمنية (time units)';
    const max = Math.max(...items.map((i) => i.value));
    const step = max > 0 ? niceStep(max) : 1;
    const yMax = max > 0 ? step * Math.ceil(max / step - 1e-9) : 1;
    const plotW = W - M.l - M.r, plotH = H - M.t - M.b, band = plotW / items.length;
    const barW = Math.min(46, band * 0.62);
    const yOf = (v) => M.t + plotH - (v / yMax) * plotH;
    const lowest = Math.min(...items.map((i) => i.value));
    let grid = '';
    for (let v = 0; v <= yMax + 1e-9; v += step) {
      grid += `<line class="hc-grid" x1="${M.l}" x2="${W - M.r}" y1="${yOf(v).toFixed(1)}" y2="${yOf(v).toFixed(1)}"/>` +
              `<text class="hc-tick" x="${M.l - 7}" y="${(yOf(v) + 3.5).toFixed(1)}" text-anchor="end">${fmt(v)}</text>`;
    }
    const bars = items.map((it, k) => {
      const cx = M.l + band * k + band / 2, y = yOf(it.value), h = M.t + plotH - y;
      const best = Math.abs(it.value - lowest) < 1e-9;
      const tspans = it.lines.map((ln, j) => `<tspan x="${cx.toFixed(1)}" dy="${j ? 13 : 0}">${esc(ln)}</tspan>`).join('');
      const tip = `${it.label}: ${metric} = ${fmt(it.value)}${it.exact ? ` (${it.exact})` : ''}`;
      return `<g class="hc-item" data-algo="${esc(it.algo)}" data-value="${it.value}">` +
        `<rect class="hc-bar ${metric.toLowerCase()}${best ? ' best' : ''}" x="${(cx - barW / 2).toFixed(1)}" y="${y.toFixed(1)}" ` +
        `width="${barW.toFixed(1)}" height="${Math.max(h, 0).toFixed(1)}" rx="4"><title>${esc(tip)}</title></rect>` +
        `<text class="hc-val" x="${cx.toFixed(1)}" y="${(y - 7).toFixed(1)}" text-anchor="middle">${fmt(it.value)}</text>` +
        `<text class="hc-name" x="${cx.toFixed(1)}" y="${H - M.b + 17}" text-anchor="middle">${tspans}</text></g>`;
    }).join('');
    const summary = items.map((i) => `${i.label}: ${fmt(i.value)}`).join('، ');
    const id = `hc-${metric.toLowerCase()}`;
    return `<svg class="hc-svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="${id}-t ${id}-d" preserveAspectRatio="xMidYMid meet">` +
      `<title id="${id}-t">${esc(opts.title)}</title><desc id="${id}-d">${esc(summary)}</desc>` +
      `<text class="hc-axis" x="2" y="12">${esc(unit)}</text>${grid}` +
      `<line class="hc-base" x1="${M.l}" x2="${W - M.r}" y1="${yOf(0)}" y2="${yOf(0)}"/>${bars}</svg>`;
  }

  function emptyHtml(text) { return `<p class="empty-row">${esc(text)}</p>`; }

  const api = { barChartSvg, emptyHtml, niceStep, fmt };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.HorusCharts = api;
})(typeof window !== 'undefined' ? window : globalThis);
