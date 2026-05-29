#!/usr/bin/env node
/**
 * HTML Effectiveness — Scaffold Generator (Tier 3: Deterministic)
 *
 * Usage:  node scaffold.js --title="TITLE" [--palette=warm|cool] [--lang=en] [--max-width=860]
 * Output: HTML file skeleton to stdout. Redirect to file: > output.html
 */
const args = Object.fromEntries(
  process.argv.slice(2).map(a => {
    const [k, ...v] = a.replace(/^--/, '').split('=')
    return [k, v.join('=')]
  })
)

const title = args.title || 'Untitled'
const palette = args.palette || 'warm'
const lang = args.lang || 'en'
const maxW = args['max-width'] || '860'

const P = {
  warm: {
    bg: '#FAF9F5', surface: '#FFFFFF', text: '#141413',
    textMuted: '#3D3D3A', textSecondary: '#87867F',
    accent: '#D97757', accentHover: '#B85C3E', accentSoft: '#E3DACC',
    positive: '#788C5D', negative: '#B04A3F',
    border: '#D1CFC5', borderStrong: '#E6E3DA', subtleBg: '#F0EEE6',
  },
  cool: {
    bg: '#F4F6F8', surface: '#FFFFFF', text: '#1A1D23',
    textMuted: '#3B4252', textSecondary: '#7B8794',
    accent: '#5B7FD6', accentHover: '#4564B5', accentSoft: '#D6DFEF',
    positive: '#4FA87A', negative: '#D65757',
    border: '#D8DCE2', borderStrong: '#C8CDD5', subtleBg: '#ECF0F4',
  },
}

const p = P[palette] || P.warm

process.stdout.write(`<!DOCTYPE html>
<html lang="${lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: var(--sans);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      padding: 56px 24px 120px;
    }
    .page { max-width: ${maxW}px; margin: 0 auto; }

    :root {
      --bg:             ${p.bg};
      --surface:        ${p.surface};
      --text:           ${p.text};
      --text-muted:     ${p.textMuted};
      --text-secondary: ${p.textSecondary};
      --accent:         ${p.accent};
      --accent-hover:   ${p.accentHover};
      --accent-soft:    ${p.accentSoft};
      --positive:       ${p.positive};
      --negative:       ${p.negative};
      --border:         ${p.border};
      --border-strong:  ${p.borderStrong};
      --subtle-bg:      ${p.subtleBg};

      --serif: ui-serif, Georgia, "Times New Roman", Times, serif;
      --sans:  system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --mono:  ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;

      --radius-panel: 12px;
      --radius-row: 8px;
    }
  </style>
</head>
<body>
  <div class="page">
    <!-- CONTENT -->
  </div>
</body>
</html>`)
