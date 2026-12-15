# Evidence, design and revision review

## Read the work order in both directions

Make one row per required fact. Suggested columns are source path and digest, printed page/PDF index, panel or line or table range, local wording/observed geometry, interpretation, explicit/inferred/unresolved, object ID, version and check. Preserve the source's spelling, capitalization, indices, fractions, quantities, sign, units, ranges and superscripts. Keep panel numbering consistent. Record exact external identifiers supplied with materials. Model extraction is a reviewable interpretation. A located string alone cannot establish which pipe goes where.

Search original PDF extracts by figure number, component aliases, methods and caption. Render the relevant page with `pdftoppm -f N -l N -r 180 -png FILE /app/work/p` or PyMuPDF. Confirm small arrowheads, consistent legend meanings across panels and whether an inset repeats a part. Check OCR against the visible page. If body and drawing conflict, privilege only an explicitly authoritative revision, cite both and flag the specific discrepancy. A missing part, an illegible outlet name and a failed renderer are different problems.

| Source cue | Encode | Trap to check |
|---|---|---|
| Two units of the same kind | Two stable IDs with source tags | A zoomed duplicate is not a second apparatus |
| A supplied by B, via C | B → C → A if connections are established | Passive voice, invented direct bypass |
| X mounted inside Y | Boundary, inset or source-matching geometry | Proximity does not establish flow |
| Controller reads sensor | Directed information edge | Distinguish command and readback |
| Branch, junction, recycle, outlet | Explicit split/merge and each confirmed destination | A crossing with no dot is not a connector |
| Concurrent A and B prerequisite to C | Two dependencies entering C | A → B falsely serializes work |
| Conditional repeat | Gate, exact condition, return target, forward path and stop | Backwards arrow without termination context |
| Categorical values, error ranges | Actual table cells plus encoding map | Unit changes, guessed errors or re-sorted legend |

If the original evidence gives only an association or physical connection, use an undirected link. Do not introduce a pump, splitter, parameter, unit or route to close a gap. Note unknowns next to the affected record. A diagram can leave a known part disconnected with an explanation. Preserve true measured geometry only with dimensions or scale evidence. Mark inferred schematic spacing where relevant.

## Choose an appropriate graphic structure

- For **apparatus**, prioritize physical placement, attachment points, associations and balance between device detail and overall flow. If a list and narrative permit a functional block representation, use a consistent icon family and direct labels. A complex assembly, housing, positioning diagram, cutaway or section needs custom vector paths, layers, orientation and callout lines aligned to the supplied geometry. In a detail view, retain the parent ID as an explicit cross-reference. Use aligned ports or small directed connectors, separate control and material channels, and route returns on an outer track.
- For a **numbered process**, keep step text terse, preserve lettered substeps and use a backbone with aligned alternatives. State mandatory incoming prerequisites explicitly. Differentiate all-input joins from alternatives in visible labels. Give the branch condition next to the outgoing edge. Do not infer feedback from a numbered list alone.
- For a **technical roadmap**, arrange the stages across or down the plate. Use each stage heading for its objective. Show input, method, expected output and milestone as supported labels, detail text or separate nodes. Connect the actual handoff, not every adjacent stage. Differentiate prospective goals from observed outcomes. Use shared scale and style between panels. For methods with no asserted temporal order use groups instead of a forced sequence.
- For **data**, verify grouping, units, order, missingness and row counts against the raw file. Preserve column names or a reversible mapping. Check role and direction of both axes. Validate extrema, signs and at least one interior point per series by inverting the recorded axis map, v = v0 + (p − p0)(v1 − v0)/(p1 − p0). SVG y increases downwards. Original formulas, supplied summaries and their uncertainties must remain distinguishable from raw observations. Do not manufacture missing values.
- For **cross-panel explanations**, use a separate evidence link for each physical, process or conceptual relationship. Distinguish an interpretation from a measured result, association from causation and a suggested relation from an observed one. For specialized signs use a custom key and matching terminal geometry, never approximate one meaning with another.

## Preserve source and edit history

1. Inventory the supplied source tree, including views, native text, hidden definitions, dimensions, styles, group transforms, data, IDs and versions. Record protected attributes and dependencies before editing. Define the smallest requested change set. Include baseline and revised editable files and previews when both are requested. Keep the original digest even if only the revision is delivered.
2. Simple edits are reproducible by byte span in edit mode. Target the actual label or tspan. With no stable IDs, use a unique namespace-aware path plus old value or coordinates, assert one match, add a local ID on a work copy and retain the preprocessing delta. Avoid global string substitutions. Shared SVG definitions and CSS require special care. Clone a shared definition for a single-instance change, then retarget only that use. Check inherited styling in the rendered result.
3. For structural work, change the actual model, editable drawing or original plot generator. Save revised source, change log and rebuild command. Recheck all relevant constraints, row bindings, edge list, dependent labels and legend. Compare object groups and attributes outside the authorized region. If editing a native slide, preserve editable native objects and document relationships and render a real preview. When only raster material exists, call the result a reconstruction, keep the original and disclose uneditable regions. A screenshot in an SVG wrapper cannot substitute for editable content.
4. For localized changes, rasterize both versions with the same font, engine and scale. Compare pixels outside the declared change area, with a documented antialiasing margin. Investigate unexpected differences. A matching text diff alone cannot prove a visual match. Record what was actually checked and the evidence for it.

## Release checks and recovery

Run the connection table forwards and backwards. First trace each original component, port, stage and condition to the figure. Then read every terminal back to its source and check the destination from the reverse direction. Confirm distinct instances, junction degree, return path witness, exit destinations and input completeness. Review every unexpected component, free port, cycle and overlap. Check that a line crossing cannot be mistaken for a junction. Correct the source mapping before modifying the layout.

Check at intended reading size. Compare real PDF proof and PNG. Look for missing CJK glyphs, clipped titles, broken dashes, terminal gaps, label collisions, small units, low contrast and indistinguishable styles in grayscale. If a font is missing use fc-match, check actual glyph coverage, choose an allowed installed alternative and note the substitution. An RGB raster or three PDF color channels cannot prove a requested ICC profile. Verify special color, dimension and alternate format requirements independently.

When a parser or renderer fails, try the next local option and inspect the output before calling it usable. Keep successful editable work and actionable failure details. For repeatability, record exact inputs, SHA-256, tool/version, command, generated files, actual measurements, edits and remaining human review. The self-test injects a wrong port role, altered medium, missing prerequisite, stale text and class rename in scratch copies only. Keep these tests separate from real inputs. Report observed failures, checks and fixes. Only platform comparisons establish formal gains.
