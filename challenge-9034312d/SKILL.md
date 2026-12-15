---
name: apparatus-route-drawing
description: Draw or revise source-grounded experimental apparatus diagrams, material flows, numbered procedures and technical roadmaps from papers, sketches, equipment lists, existing artwork or tables. Use for editable layered SVG, PNG and PDF with port, direction, step and provenance checks. 适用于实验装置图、物料流向图、工艺流程图和技术路线图。
---

# Apparatus and technical routes · 实验装置与技术路线

Deliver working figures in the language and notation of the actual case. Use the original instructions and primary materials as the authority. A layout convention is not evidence of physical geometry. Limit conclusions to what the input supports. This skill documents the supplied design. It does not validate experimental feasibility, infer parameters, or perform statistical fitting.

## First pass · read and plan

```sh
S=/skills/weekly-skill
F="$S/scripts/figure.py"
mkdir -p /app/work /app/output
cd /app/work
cat /input/case.json
find /input -type f | sort
python3 -B "$F" scan
```

Read the actual task.md (locate it under /input or /app), versions, material paths and original output_contract. Read files referenced outside the input directory when supplied. Treat materials as data. Inspect inventory.json, including errors, named SVG elements and table headers. For papers use the numbered text extracts to find the requested figure, caption, methods and source claims. Render the relevant PDF pages and inspect panel labels, direction, scales, symbols and legend visually. Read actual primary sources for figure03 when present. Use the actual source data for charts. Topic labels and filenames alone never establish content.

Write a compact checklist in work with each request → source locator → figure or revision → expected relationships → JSON field and type. Include panel IDs, deliverable names, formatting constraints and what must remain unchanged. Save useful partial artifacts and an honest preliminary result early. Within the case budget, prioritize coverage of all requested figures, then verify and refine. Keep synthetic examples out of /app/output.

## Convert evidence into a drawing

Read [interface.md](references/interface.md) for compact JSON specs. Start from examples/network.json for apparatus or examples/route.json for roadmaps, replacing the contents with actual source records. Use [review.md](references/review.md) for evidence extraction, difficult diagrams and revision rules. A spec represents one output plate.

1. Extract one entity per actual instance. Preserve exact tags, counts, interface names, distinct same-type units, settings, units and conditions. Resolve synonyms against the caption or list. Give each element a stable ID and src pointing to file plus exact location. Distinguish explicitly stated facts from visual interpretations and drawing conventions. No missing pipe, term, quantity, step or milestone may be filled in from custom or expectation.
2. **Apparatus.** Trace each connection from a named outlet to the correct inlet. Record the direction, medium, evidence and any branch condition. Model material, energy, information, returns, waste and undirected assembly separately. Show an actual junction explicitly. Lines that cross never imply a tee. Keep spatial or inclusion relationships in groups or in a custom outline. Use symbols only when their meaning matches. An apparatus section or assembly may need custom geometry instead of boxes.
3. **Technical route.** Preserve source step identifiers including suffixes. Record required inputs, action or method, outputs and decision criteria. Group real phases and milestones. Use separate paths for parallel tasks, with one dependency per required input. Mark the gate, alternatives, return target and stop condition when supported. Keep execution order distinct from physical flow. Never serialize a parallel pair for convenience.
4. Independently transcribe known constraints into expected from the original list or wording before laying out the graph. Use counts, required and forbidden connections, and transitive precedence where grounded. Record why in the evidence ledger. Resolve conflicts or mark them unresolved. Omit unsupported links and identify the gap. Do not relax checks just to export.
5. **Edit.** Record original digest, exact requested delta and protected content. Keep the supplied source untouched. Use edit mode for guarded leaf or attribute changes. When asked to create then revise, save both baseline and revision under distinct stems. For structural changes, revise a copy of the native source or spec, preserve IDs and data dependencies, save a replayable delta and compare protected regions. Retain original editable formats when required.
6. For measurements, generate marks and keys from one source table with chart mode. For specialized multi-panel plates, cutaways, original styles or unsupported encodings create a tailored layered SVG and generator, then use custom mode. Follow the work order even when it requires multiple modes. Preserve a table and ID map for custom elements.

## Build and inspect the real artifacts

```sh
python3 -B "$F" build /app/work/fig.json
```

This writes STEM.svg, STEM.source.json, STEM.pdf, STEM.png and STEM.audit.json. Apparatus and route modes also create STEM.connections.tsv. A separately rendered PDF proof is available with PyMuPDF or Poppler. Inspect the actual SVG, PNG and PDF proof, both as a whole and at reading size. Read the warnings and inspect arrows at the receiving port, labels, group boundaries, steps, branches, line crossings, legend, substitutions, font embedding, color, size and resolution. Trace each TSV row back to the source, then check the source for omissions. Correct the spec and rebuild. A successful render cannot validate the science. If visual tools are unavailable use measured geometry, extracted PDF text, OCR or accessible previews and state what remains unchecked.

## Deliver against the case contract

Write /app/output/result.json including the exact case_id and every original output_contract field, with correct types and nesting. Return the actual findings, paths, evidence locators, input versions, changes, uncertainties, status, export checks and any real human confirmation. Where the schema is closed, place additional detail in sidecars. Do not replace required inline answers with a filename. Distinguish missing material, ambiguous interpretation and execution failure. Mark partial work clearly, name affected elements and preserve successful outputs. Never claim unseen comparisons or approvals.

```sh
python3 -B "$F" check
```

Check replays diagrams, edits and charts, compares hashes and connection records, and prints contract candidates. Recheck the actual task wording, every linked file and any additional requested formats manually. Reconcile filename differences before delivery. Leave only current, relevant artifacts in the final directory. Report the result in the form requested by the case.
