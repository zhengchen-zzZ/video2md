---
name: html-effectiveness
description: Load when the user asks to create an HTML page, visual report, dashboard, flowchart, diagram, slide deck, or any artifact better expressed as an interactive, self-contained HTML file than as flat markdown.
---

# The Unreasonable Effectiveness of HTML

## Core Philosophy

Markdown flattens spatial information. HTML restores it. Produce **single, self-contained `.html` files** that someone would actually read — instead of a wall of text they'd skim.

### Anti-Patterns — Hard Boundaries

- **Never split into multiple files.** One `.html`, all CSS in `<style>`, all JS in `<script>`. No `src/`, no asset folders.
- **Never import external dependencies.** No CDN links, no npm, no import maps. The file must open offline.
- **Never use frameworks or libraries.** No React, no Tailwind, no Chart.js, no Three.js. Pure HTML/CSS/JS + inline SVG.
- **Never add decorative JavaScript.** Scripts clarify — filtering, sorting, drill-down, navigation. If removing a `<script>` doesn't reduce comprehension, remove it.
- **Never use placeholder content.** No Lorem ipsum, no "Sample Data", no invented metrics. Use the user's actual data or ask for it.
- **Never default to `#3B82F6`.** That is Tailwind's brand, not your accent. Pick a color that fits the subject.
- **Never copy templates verbatim.** The patterns below are scaffolding, not boilerplate. Adapt the structure.

## Design System

- Never scatter hardcoded hex colors — route every color through a variable
- Never use `#FFFFFF` as `--bg` — warm off-white or soft neutral only
- Never skip variable roles — define all 13 even if unused
- Never use `!important` — fix the specificity chain instead

## Workflow

Three-tier execution: fragile → script, best-practice → template, creative → judgment.

### Step 1: Generate scaffold (Tier 3 — deterministic)

```
node scripts/scaffold.js --title="TITLE" --palette=warm|cool [--lang=en] [--max-width=860] > FILENAME.html
```

Never type doctype, boilerplate CSS, `:root` variables, or font stacks by hand. The script produces the exact skeleton.

### Step 2: Copy component templates (Tier 2 — best practice + flexible)

Read `references/design-tokens.md` for parameterized CSS + HTML snippets. Replace `{{PARAM}}` with actual data. Adapt styles as needed — the structure is fixed, the content varies.

### Step 3: Apply creative judgment (Tier 1 — text guidance)

Use typography and layout rules in `references/design-tokens.md` (Tier 1 section). Follow scenario structure below. This is where your freedom lives: color selection, content organization, layout decisions.

## Scenarios

Match the user's request to one of these scenarios.

### Scenario 1: Exploration & Comparison

**When:** Comparing approaches, evaluating options, exploring design directions.

**Build:**
- Header: eyebrow label + title + original prompt in muted box
- Grid of 2-4 approach cards — each with: numbered heading, code sample or preview, pro/con table (`--positive` / `--accent` dots), chip row for key metrics
- Recommendation section with `--accent` left border

### Scenario 2: Code Review & Understanding

**When:** Reviewing a PR, understanding a codebase, presenting code changes.

**Build:**
- Annotated diff with margin notes, severity tags, jump links
- Module map as SVG boxes and arrows, hot path highlighted
- PR writeup: motivation → before/after → file-by-file tour → review focus areas

### Scenario 3: Design System & Components

**When:** Documenting design tokens, component variants, or style guides.

**Build:**
- Color swatches as rendered boxes with hex values
- Type scale samples at actual rendered sizes
- Component variants as contact sheet (every state, size, intent)
- Spacing tokens as labeled rulers

### Scenario 4: Prototyping & Animation

**When:** Testing an interaction, animation, or flow.

**Build:**
- Isolated animation preview with sliders for duration/easing
- Clickable multi-screen flow with `<section>` tags and JS navigation
- Minimal JS for state — DOM manipulation only
- "Copy CSS" button to export tuned values

### Scenario 5: Diagrams & Flowcharts

**When:** Building flowcharts, architecture diagrams, or process visualizations.

**Build:**
- Inline SVG flowchart with clickable nodes
- Side panel updating on click: node details, timing, code snippets
- Color coding: `--positive` success, `--accent` highlighted, `--negative` failure
- Legend bar below chart
- Shapes: diamond = decision, rounded rect = process, pill = terminal

### Scenario 6: Slide Deck

**When:** Creating presentations.

**Build:**
- `<section>` per slide, one `<article>` per slide
- Arrow key navigation + slide counter (minimal JS)
- Each slide: serif heading + content area
- Footer with slide dots/numbers
- Full viewport: `min-height: 100vh`

### Scenario 7: Research & Concept Explainer

**When:** Explaining a feature, concept, or system.

**Build:**
- TL;DR box at top
- Collapsible sections for deep dives
- Tabbed code samples for different languages/configs
- Margin glossary with hover links
- Interactive demo (e.g., live hash ring, sortable table)

### Scenario 8: Reports & Status

**When:** Generating status reports, incident timelines, or recurring documents.

**Build:**
- Summary band: 3-4 stat cards with large numbers + labels + deltas
- Highlights with `--accent` square markers
- Data table with hover rows
- Inline SVG bar chart — peak bar in `--accent`
- Carryover/blocker section in `--accent-soft` background
- Incident timelines: vertical line + colored dots + timestamps + log excerpts

### Scenario 9: Custom Editing Interfaces

**When:** Building throwaway editors for triaging, configuring, or tuning.

**Build:**
- Purpose-built editor UI (drag-and-drop board, toggle grid, text tuner)
- Visual feedback for every state change
- Export button serializing UI state (markdown, JSON, or diff)
- The HTML is a tool, not a destination

## Constraints — Never Violate

1. **Never skip responsive.** At least one `@media (max-width: ...)` breakpoint.
2. **Never use `<div>` when semantic HTML exists.** Prefer `<section>`, `<article>`, `<nav>`, `<aside>`, `<details>`.
3. **Never build a SPA.** No client-side routing, no state management, no virtual DOM.
4. **Never add dark mode unless asked.**
5. **Never omit export for editors.** Scenario 9 pages must have a "Copy result" button.
