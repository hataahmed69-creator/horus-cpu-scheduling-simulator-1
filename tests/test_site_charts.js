// Run with:  node tests/test_site_charts.js     (SVG chart builder used by the static site)
const assert = require('assert');
const C = require('../site/charts.js');

const items = [
  { algo: 'FCFS', label: 'FCFS', lines: ['FCFS'], value: 10.25, exact: '41/4' },
  { algo: 'SJF', label: 'SJF/SJN', lines: ['SJF/SJN'], value: 7, exact: '7' },
  { algo: 'RR', label: 'Round Robin (q=4)', lines: ['RR', '(q=4)'], value: 5.5, exact: '11/2' },
];
const svg = C.barChartSvg(items, { metric: 'WT', title: 'Average WT' });
const rects = [...svg.matchAll(/<rect class="hc-bar ([^"]*)"[^>]* y="([\d.]+)" width="[\d.]+" height="([\d.]+)"/g)]
  .map((m) => ({ cls: m[1], y: +m[2], h: +m[3] }));

const tests = {
  oneBarPerItem() { assert.strictEqual(rects.length, 3); assert.strictEqual((svg.match(/class="hc-item"/g) || []).length, 3); },
  heightsAreProportionalToValues() {
    const k = rects[0].h / items[0].value;
    rects.forEach((r, i) => assert.ok(Math.abs(r.h / items[i].value - k) < 0.05, `bar ${i}`));
    assert.ok(rects[0].h > rects[1].h && rects[1].h > rects[2].h);
  },
  lowestBarIsHighlighted() { assert.ok(rects[2].cls.includes('best') && !rects[0].cls.includes('best') && !rects[1].cls.includes('best')); },
  valuesAndNamesAreShown() {
    for (const t of ['>10.25<', '>7<', '>5.5<', '>FCFS<', '>SJF/SJN<', '>RR<', '>(q=4)<']) assert.ok(svg.includes(t), t);
    assert.ok(svg.includes('data-value="10.25"') && svg.includes('data-algo="RR"'));
    assert.ok(svg.includes('Round Robin (q=4): WT = 5.5 (11/2)'));          // tooltip text with exact fraction
  },
  axisAndAccessibility() {
    assert.ok(svg.includes('time units') && svg.includes('role="img"') && svg.includes('<desc'));
    assert.ok(svg.includes('viewBox="0 0 420 290"'));
  },
  tickStepsAreNice() {
    // hand-checked: max/4 rounded up to 1, 2, 2.5, 5 or 10 times a power of ten
    assert.deepStrictEqual([1, 5, 24, 0.9, 10.25].map((m) => C.niceStep(m)), [0.25, 2, 10, 0.25, 5]);
  },
  zeroAndSingleValues() {
    const z = C.barChartSvg([{ algo: 'A', label: 'A', lines: ['A'], value: 0, exact: '0' }], { metric: 'TAT', title: 't' });
    assert.ok(z.includes('data-value="0"') && z.includes('height="0.0"') && z.includes('>0<'));
  },
  escapesText() {
    const s = C.barChartSvg([{ algo: 'A<b>', label: 'A<b>', lines: ['A<b>'], value: 1, exact: '1' }], { metric: 'WT', title: '<t>' });
    assert.ok(!s.includes('<b>') && s.includes('&lt;b&gt;'));
  },
  emptyState() { assert.ok(C.emptyHtml('x').includes('empty-row')); },
};
for (const [n, f] of Object.entries(tests)) { f(); console.log('ok', n); }
