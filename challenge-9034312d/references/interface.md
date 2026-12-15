# Drawing interface · version 1.0.0

## Minimal call and illustrative output

These invented fixtures exercise the interface only. From the Skill root, use a scratch destination.

```sh
python3 -B scripts/figure.py build examples/network.json --input examples --out /app/work/demo
python3 -B scripts/figure.py build examples/route.json examples/revision.json examples/plot.json --input examples --out /app/work/demo
python3 -B scripts/selftest.py
```

**Example only.** examples/note.txt describes a water display. The first build should create display.svg, display.source.json, display.connections.tsv, display.png, display.pdf and display.audit.json. A PDF proof is produced when supported. Expect four units, eight named interfaces, four directed lines and a return from F1.R to T1.R. The TSV recover row should reference loop, and topology.returns should witness T1 → P1 → F1. The roadmap example shows two parallel drafts feeding one review, with an acceptance exit and a return branch. The edit fixture changes one caption, Run 1 to Run 2. The plot fixture shows two sensor series. Keep fixtures and smoke results separate from formal outputs.

## Commands and files

Run `python3 -B /skills/weekly-skill/scripts/figure.py build /app/work/fig.json`. Accepts multiple specs. Defaults are --input /input, --work /app/work, --out /app/output. For scan and check give no spec. Files inside the spec resolve under --input unless absolute. Use distinct stems for separate versions and never place a supplied original at the destination. Use --source-only in work to check geometry quickly. Rerun without this switch for actual exports. Old previews from a failed run are stale. Recover by correcting the cause and rendering in a clean output subdirectory. Exit code 2 identifies an input or build failure.

Each drawing has a UTF-8 JSON spec. Set mode and name (filename stem), optional title, description, width_mm (default 180), height_mm (natural aspect if absent), dpi (300), font (SVG family stack), required_font (exact family to check), min_font_pt (review below 7) and min_stroke_pt (review below 0.35). Case requirements override defaults. width and height are minimum logical canvas dimensions for diagrams. Physical dimensions are independent. To estimate printed points use logical size × width_mm × 72 / (25.4 × viewBox width). At 180 mm, try viewBox width 1000 and type 17–21. Increase the physical plate or break a dense diagram into labeled panels if permitted.

**Provenance.** evidence maps source IDs to objects with file, locator, optional quote, optional PDF page (1-based), version and interpretation. Supply a short exact quote where useful. Normalization covers NFC and whitespace. Visual-only evidence needs page, panel, region and observed feature. Do not invent a text span. Diagram nodes, edges, groups, edit operations and custom bindings take src as one evidence ID or an array. Use the source task as evidence for required edits, and original scientific material for substantive claims. Place additional fields such as context, units, confidence or alternatives in the corresponding element records. Top-level changes, uncertainty and human_confirmation pass into the audit. Record actual confirmation only. Source file SHA-256, bindings, connectivity, row mappings, rendered metadata, warnings and output digests are in STEM.audit.json. Keep original inputs locatable for replay.

## apparatus and route

Read examples/network.json and examples/route.json as compact, runnable schema examples. A two-node **example fragment** looks like this, assuming the input actually supplies the statement.

```json
{
 "mode":"apparatus","name":"path",
 "evidence":{"m":{"file":"note.txt","locator":"line 2","quote":"tank T1 outlet O feeds pump P1 inlet I."}},
 "nodes":[
  {"id":"T1","kind":"tank","label":"Tank T1","src":"m","ports":{"O":{"side":"R","role":"out"}}},
  {"id":"P1","kind":"pump","label":"Pump P1","src":"m","ports":{"I":{"side":"L","role":"in"}}}
 ],
 "edges":[{"id":"feed","from":"T1","out":"O","to":"P1","in":"I","type":"material","src":"m"}],
 "expected":{"required":[{"from":"T1","out":"O","to":"P1","in":"I"}]}
}
```

* **Nodes.** Give each instance id, label, src. IDs start with a letter or underscore, with letters, digits, periods, underscores or hyphens thereafter. Use short stable IDs, unique across the SVG including generated suffixes and layer names. Optional step preserves the exact string or integer. detail shows a smaller second label, suitable for a documented condition or deliverable. Standard blocks accept kind, symbol, fill, stroke, w and h. Automatic icons in apparatus mode cover tank, pump, valve, mixer, filter, detector, sensor, heater, source, sink, document, milestone and decision. These are editable visual cues, not certified engineering symbols. For an unspecified unit or process omit symbol. Use junction only for a supported connection point. It draws a dot with an accessible title. Use a named box when the junction label must be visible.
* **Ports.** Optional ports maps a stable port key to side L/R/T/B and optional at (0 to 1 exclusive along the side from top or left, default 0.5), role in/out/both, medium, label and multi. Distinguish same-side ports with separate fractions. label is printed inside the box, so allow space. Omit physical identifiers when unknown. A port side can be a graphic convention if not claimed as fact. Use multi only with evidence for a shared port.
* **Connections.** Each has id, from, to, type and src. out and in reference the actual port keys. Optional medium must agree with the named ports. Optional label and condition print beside the line. Arrow style follows type. material gives a solid arrow, energy dash-dot, signal dotted, sequence a solid next-step arrow, dependency dashed open arrow, return a long-dashed reverse path, waste a discharge arrow, link an undirected connection. For a true bidirectional exchange use two evidenced paths with separate landings or a custom two-headed line. Do not infer direction from left-to-right drawing order. For unnamed endpoints, out_side and in_side override graphic anchors. Physical identifiers remain blank in the TSV.
* **Arrangement.** By default, left-to-right ranks follow forward edges. direction TB stacks ranks vertically. rank (integer) changes a node's graphical column, not its step. Override with xy [left,top]. size sets label em (19), node_width defaults to 196, gap to 110 and margin to [65,139] for a title. Allow 65+ around nodes and 120+ above titled groups. For cycles and multi-stage layouts set xy explicitly. groups is an array with id, label, members, src and optional fill and stroke. List outer groups first. Membership controls the boundary. Link physical parts separately.
* **Routing.** The router considers port direction, obstacles, path length, turns, crossings and shared segments. Leave at least 40 units of routing space and more for labels. via is a list of required [x,y] waypoints. Use a clear outer channel for returns. Set label_xy to a label center if automatic placement warns. Inspect nearby arrows and group lines. Legend and wires use one encoding table. styles maps only active types to overrides such as {"material":{"label":"物料","color":"#126982"}}. dash is an optional SVG dash string. Localize visible keys. Disable legend only when justified.
* **Independent constraints.** Optional expected fields are nodes and edges (integer counts), kinds and types (objects of counts for named categories), steps (ID → exact step), required and forbidden (each a list of direct pairs [from,to], triples [from,to,type] or objects with from, to and optional type/out/in/medium). before is a list of [earlier,later] pairs requiring a forward sequence/dependency path and no reverse path. Returns are excluded from precedence. Use only source-supported constraints. Failure stops the render. The audit reports matching edges, path witnesses, components, branch and join IDs, strongly connected regions, return paths, occupied ports and warnings.

## edit, custom and chart

**edit** uses a static UTF-8 SVG and an ordered edits array. Follow examples/revision.json. Give original, evidence and each edit's id, field (existing literal attribute or #text on a leaf), old and new as exact decoded strings, reason and src. A node P1 has P1-label, P1-label-2 for a second line, P1-body, P1-step if numbered, and P1-port-O for port O. Inspect inventory.json first. The script refuses stale values, duplicate targets, mixed content and protected attributes. It replaces only the chosen byte spans, verifies the resulting values and IDs, and records protected-region digest and byte offsets. For data or topology changes update the spec itself and rebuild dependent marks, legend, TSV and source map. See review.md.

**custom** accepts a finished static SVG at svg, e.g. /app/work/plate.svg, plus evidence and elements such as [{"id":"component-A","src":"caption","role":"inset"}]. Bind every scientific element. Use real text, viewBox, explicit physical dimensions and standard SVG namespace. Retain your native generator, data, layer/connection records and a reproducible build command. Use local static assets only. Active content or external references can be rejected. Custom geometry requires its own direction, adjacency, source and edit checks.

**chart** reads table.file with x, y and optional series using exact headers. See examples/plot.json. CSV/TSV supports header (1-based), encoding and delimiter. XLSX requires sheet and cached values. JSON uses a record list with optional path of keys or indices. For wide data make y a list of headers and omit series. where filters by exact strings. error optionally names a column of supplied symmetric magnitudes or a dictionary by wide column. plot is line, scatter or bar. Give xlabel and ylabel including units. Lines follow record order unless sort_x is true. Do not connect missing intervals. Bars are grouped with zero baseline. Optional order, colors (complete series to unique hex mapping), values and numeric xlim/ylim. The audit records raw values, source locations, legend, axis limits and SVG positions. Preserve original cells and any reshaping code for complex input.

## Runtime and maintenance

These original scripts and fixtures need no remote services. Python 3.9+ standard library suffices for diagram SVG, CSV/JSON and guarded edits. Use installed tools first. One setup for a machine permitting installs is `python3 -m pip install 'playwright>=1.40,<2' 'PyMuPDF>=1.24' 'Pillow>=10' 'openpyxl>=3.1' 'jsonschema>=4'` followed by `python3 -m playwright install chromium`. FIG_BROWSER can point to an installed Chromium executable. In a restricted runtime use available alternatives promptly. Optional system packages include inkscape, librsvg2-bin, poppler-utils, fontconfig, fonts-dejavu-core and fonts-noto-cjk. Packages and fonts retain their upstream licenses. No fonts or binaries are bundled.

The engines array can select from chrome, inkscape, rsvg-convert, cairosvg, fitz, tried in that order by default. Prefer Chromium or Inkscape for multilingual text. PyMuPDF or Poppler measures the PDF and provides a proof. Chrome reports measured text bounds. PNG has CRC and resolution checks. A font-name match is approximate. Confirm actual glyph coverage, fallback and embedding. If no renderer succeeds preserve the verified source, audit and failure details. Re-run selftest and inspect example exports after changing the router, symbols, font stack or input schema.
