# Design Tokens & Code Patterns

## Tier 1: Creative Guidance

### Typography

- **Headings** (h1, h2): `font-family: var(--serif); font-weight: 500;`
- **Body**: `font-family: var(--sans); line-height: 1.55;`
- **Code/labels**: `font-family: var(--mono); font-size: 11-12px;`
- **Eyebrows/tags**: uppercase, `letter-spacing: 0.08em`, `color: var(--text-secondary)`
- **h1**: `clamp(34px, 5vw, 48px); letter-spacing: -0.01em;`
- **h2**: `22-27px; letter-spacing: -0.01em;`

### Layout

- Page wrapper: `max-width: 860-1120px; margin: 0 auto; padding: 56px 24-32px 96-120px;`
- Cards/panels: `background: var(--surface); border: 1.5px solid var(--border); border-radius: var(--radius-panel);`
- Responsive: `@media (max-width: 720-920px)` to stack grids

## Tier 2: Component Templates

Copy the relevant snippet, replace `{{PARAM}}` with actual data, adapt styles as needed.

### Stat Card

**Params:** `{{number}}`, `{{label}}`, `{{delta}}`, `{{deltaClass}}` (positive|negative)
**Variant:** `.warn` = `border-left: 4px solid var(--accent)`

```css
.stat-card { background: var(--surface); border: 1.5px solid var(--border); border-radius: var(--radius-panel); padding: 24px; }
.stat-number { font-family: var(--serif); font-size: 44px; font-weight: 500; }
.stat-label { font-family: var(--mono); font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-secondary); margin-top: 4px; }
.stat-delta { font-family: var(--mono); font-size: 13px; margin-top: 8px; }
.stat-delta.positive { color: var(--positive); }
.stat-delta.negative { color: var(--negative); }
.stat-card.warn { border-left: 4px solid var(--accent); }
```
```html
<div class="stat-card">
  <div class="stat-number">{{number}}</div>
  <div class="stat-label">{{label}}</div>
  <div class="stat-delta {{deltaClass}}">{{delta}}</div>
</div>
```

### Data Table

**Params:** `{{headers}}`, `{{rows}}` (each row = array of cells), `{{riskClass}}` (low|med|high)

```css
.data-table { width: 100%; border-collapse: separate; border-spacing: 0; }
.data-table thead th { background: var(--subtle-bg); font-family: var(--mono); font-size: 11px; text-transform: uppercase; color: var(--text-secondary); padding: 10px 16px; text-align: left; }
.data-table tbody td { padding: 12px 16px; border-bottom: 1px solid var(--border); }
.data-table tbody tr:hover { background: var(--bg); }
.data-table tbody tr:last-child td { border-bottom: none; }
.data-table a { font-family: var(--mono); color: var(--accent); text-decoration: none; }
.risk-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.risk-dot.low { background: var(--positive); }
.risk-dot.med { background: var(--accent); }
.risk-dot.high { background: var(--negative); }
```
```html
<table class="data-table">
  <thead><tr>{{headers}}</tr></thead>
  <tbody>{{rows}}</tbody>
</table>
```

### Section Header

**Params:** `{{title}}`

```css
.section-title { font-family: var(--serif); font-size: 24px; font-weight: 500; letter-spacing: -0.01em; }
.section-rule { border: none; border-top: 1px solid var(--border); margin-top: 0; }
```
```html
<h2 class="section-title">{{title}}</h2>
<hr class="section-rule">
```

### Chip Row

**Params:** `{{chips}}` (array of label+value pairs)

```css
.chip-row { display: flex; flex-wrap: wrap; gap: 8px; }
.chip { font-family: var(--mono); font-size: 11.5px; background: var(--subtle-bg); border: 1.5px solid var(--border); border-radius: 8px; padding: 4px 10px; }
.chip strong { color: var(--text); font-weight: 600; }
```
```html
<div class="chip-row">{{chips}}</div>
```

### Bar Chart SVG

**Params:** `{{values}}` (array of {label, value, isPeak})

```css
.chart-panel { background: var(--surface); border: 1.5px solid var(--border); border-radius: var(--radius-panel); padding: 24px; }
```
```html
<div class="chart-panel">
  <svg viewBox="0 0 600 200" role="img" aria-label="{{chartTitle}}">
    <!-- Gridlines -->
    <line x1="40" y1="20" x2="40" y2="170" stroke="var(--border)" />
    <line x1="40" y1="170" x2="580" y2="170" stroke="var(--border)" />
    <!-- Bars: rx="6", fill="var(--accent-soft)", peak bar fill="var(--accent)" -->
    <!-- Axis labels: font-size="11" fill="var(--text-secondary)" -->
    {{bars}}
  </svg>
</div>
```

### Flowchart Nodes

**Params:** `{{nodes}}` (each = {id, type, label, x, y}), `{{edges}}` (each = {from, to, type})

```css
.node { cursor: pointer; }
.node text { font-family: var(--sans); font-size: 13px; fill: var(--text); }
.node.active rect { stroke: var(--accent); stroke-width: 2; }
```

Node types:
- **Process**: `<rect x="" y="" width="160" height="48" rx="8" fill="white" stroke="var(--border)" />`
- **Decision**: `<path d="M cx,cy-30 L cx+60,cy L cx,cy+30 L cx-60,cy Z" />` (diamond)
- **Terminal**: `<rect x="" y="" width="120" height="36" rx="22" fill="var(--subtle-bg)" />`

Edge types (stroke on `<line>` or `<path>`):
- Normal: `stroke="var(--text-secondary)"`
- Success: `stroke="var(--positive)"`
- Failure: `stroke="var(--negative); stroke-dasharray: 4 4"`

Arrow markers go in `<defs>`.

### Side Panel + Click

```css
.diagram-layout { display: grid; grid-template-columns: 1fr 300px; gap: 24px; }
.diagram-layout aside { position: sticky; top: 24px; background: var(--surface); border: 1.5px solid var(--border); border-radius: var(--radius-panel); padding: 20px; }
```
```js
document.querySelectorAll('.node').forEach(n => {
  n.addEventListener('click', () => {
    document.querySelectorAll('.node').forEach(x => x.classList.remove('active'))
    n.classList.add('active')
    const d = DATA[n.dataset.k]
    // populate side panel fields with d
  })
})
```

### Export Button (Scenario 9)

**Params:** `{{serialize}}` (JS expression returning string)

```css
.export-btn { font-family: var(--mono); font-size: 12px; background: var(--accent); color: white; border: none; border-radius: var(--radius-row); padding: 8px 16px; cursor: pointer; }
.export-btn:hover { background: var(--accent-hover); }
```
```html
<button class="export-btn" onclick="exportState()">Copy result</button>
```
```js
function exportState() {
  navigator.clipboard.writeText({{serialize}})
  const btn = document.querySelector('.export-btn')
  btn.textContent = 'Copied!'
  setTimeout(() => btn.textContent = 'Copy result', 2000)
}
```
