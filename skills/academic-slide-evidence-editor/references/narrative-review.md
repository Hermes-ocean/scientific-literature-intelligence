# Build the talk around decisions, then validate evidence

Use this reference after reading the actual case and before making the page plan.

## Planning under fixed constraints

Record audience, duration, exact page count, required ordering, scientific scope and edit scope. Reserve time for the main result and conclusion; do not assign every section equal time. Allocate seconds per page and ensure the total fits the stated speaking time. Put derivation detail and secondary controls in notes when required pages are limited. Explicitly preserve mandatory content. A requested exact count overrides a default outline.

For each page plan write: role, one-sentence takeaway, evidence required, original source location, selected layout, speaking seconds, and transition to the next page. Use a claim title only when supported: an inconclusive study needs an inconclusive title. A useful sequence explains why the question matters, what was tested, what evidence changed understanding, and what remains uncertain. Reviews need synthesis/disagreement; experiments need controls and effect sizes; theory needs assumptions and validity limits. Do not force an unrelated template story onto the source.

## Claim-level evidence rather than page-level bibliography

Assign source records to every numerical statement, image, conclusion and table/chart data series. Preserve denominator, measurement unit, sample definition, time point, comparator, error-bar meaning and uncertainty. Distinguish absolute difference from relative percentage change. Never infer causation from observational association or equate nonsignificance with equivalence. Quote a short verified supporting excerpt or precise data-cell locator. Put caveats next to the claim or in notes with a visible qualification when necessary.

For a figure record exact panel, crop boundaries and source page. Verify the image itself, not only its caption. Retain axes, legend, scale bars and panel labels. Choose a readable panel instead of shrinking a full paper page. Redraw only from actual data, and record transformations; preserve source raster when raw values are absent. Editable text/annotations can accompany a raster without pretending that the plotted data are editable.

## Final page review

Create page-review.json as an array of records with slide, role, claim, source_check, numeric_check, visual_check, preview, edit_reason, remaining_issue and speaking_seconds. Values describe actual observations; use not_performed for checks not done. Check title fidelity, source locator, unit/denominator, figure labels, contrast, empty placeholders, footer collisions and notes quality. View every exported page. Verify the final deck after the last change, not an earlier version. Prioritize factual errors and mandatory missing content, then unreadable visuals, then style consistency.

Run evidence_gate.py only after preparing real outputs. Resolve its errors or mark the original result contract partial with precise reasons. The gate checks coverage/existence, not truth or visual appearance. Preserve the full original output_contract and exact case_id; do not replace them with the helper report. Keep the plan and input hashes so another agent can reproduce decisions.
