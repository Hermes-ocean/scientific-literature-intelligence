# Turn source evidence into a talk

Read this before constructing the page plan. Case instructions, supplied slides and audience constraints take priority over these defaults.

## A compact source ledger, not a second manuscript

Read the actual paper and captions, including methods and limitations. Write a compact working ledger with rows: claim ID, exact finding, source file + page + panel/table/section, short support excerpt, population/conditions, numeric value + unit + denominator + uncertainty, and role (question/method/result/interpretation/limitation). Link these IDs to the page plan. Use the ledger as the factual reference while shortening wording. An assertion's exact scope matters more than preserving its original sentence.

For a figure, inspect the source page and neighboring caption together. Record panel labels, axes, legend, experimental versus schematic status and whether it is the authors' result or cited prior work. Prefer a tight high-resolution crop of the actual figure with all scientific labels preserved, not a screenshot of an entire paper page. Avoid redundant reconstruction from digitized pixels. Raster figures may remain images; surrounding titles, labels, captions, tables and explanations must be native editable objects. Do not claim that a raster figure is an editable chart.

## Map claims to the audience and time

Start with a one-sentence answer to: what did this study change in our understanding, on what evidence, and within what limits? Use that to choose the evidence sequence. Do not force all papers into an intervention/success narrative: methods papers need validation and baselines; observational work needs association and confounding; reviews need synthesis with attribution; negative results need the null finding and power/measurement limitations.

Given a fixed N-slide budget, allocate the minimum background needed to understand the question, then spend most of the scientific time on the actual contribution and its evidence. Reserve room for an explicit boundary/limitation and a conclusion answering the question. Title, references and appendix count toward N unless the case says otherwise. Match an imposed slide order exactly. If a conclusion is split across pages, use distinct subclaims rather than repeated generic titles. Record omitted low-priority details and why; retain their sources in notes when useful.

For each page plan: role; one claim title; evidence object; 1–3 concise interpretations; source; caveat; speaking seconds; bridge to next page. These are working decisions, not mandatory headings on every slide. Do not mechanically fill all slots with boilerplate. The claim can be qualified in the title or immediately adjacent text, not hidden only in notes.

## Make scientific content legible

Use inspected template geometry to define content regions, keeping logos and footers clear. A figure page normally benefits from a large evidence region and a short interpretation column. Reduce redundant prose before reducing font size. Keep axes, symbols, panel letters and uncertainty readable in the actual export. Reserve caption height inside the intended content region; the helper image caption is placed BELOW its box, so shorten the figure box or set a separate editable caption box to avoid footer overlap.

For tables: retain only comparisons needed for the page claim, preserve column units and meaningful precision, and place full table references in notes. Do not omit rows that contradict the claim. For charts: use the actual values, specify axis labels and units, and ensure percentage number formats match the underlying values (0.12 with 0% versus 12 with an axis labelled %). A non-zero baseline in bars requires explicit justification and visible indication. Error bars/significance must be preserved through supported native tooling or the original figure; the basic helper cannot generate them and must not silently discard them.

## Notes explain how to read the evidence

Write a short spoken explanation specific to each page: what to notice, how the evidence supports the claim, the main qualification, and a transition. Put audience-appropriate definitions and difficult questions in notes without burying essential limitations. Include source details for questions. Check the sum of page timings against duration with allowance for transitions and questions if required. Use actual rehearsal/timing when available; otherwise label timing as a plan, not measured performance.

## Final scientific cross-check

Compare the rendered title, caption and numeric content back to the ledger, not just to the plan. Verify all prominent numerical claims, unit conversions, comparison groups and uncertainty. Distinguish correlation from causation, mechanism proposals from established mechanisms, and statistical significance from effect size. Verify visible citations against the actual paper rather than guessed bibliographic metadata. Record individual page issues and fixes in page-review.json, including checks not performed.

Save the actual final plan, source ledger, template inspection, evidence map, tool version records and changes with the deliverable when permitted. They are the reproducibility record; a list of promises is not a substitute. Complete the original result.json schema rather than replacing it with this skill's schema.
