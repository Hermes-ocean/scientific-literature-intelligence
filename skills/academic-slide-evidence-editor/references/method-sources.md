# Reference methods and independent implementation

Reviewed 2026-12-11:
- https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md : consulted its distinction between creation and editing, template preview and rendered QA.
- https://github.com/Rich627/slides-skill/blob/main/SKILL.md : consulted separation of content specification from layout and its review-sheet workflow.

No source code or passages from those skills were copied. This implementation uses the existing original Python toolkit plus independently written PDF crop provenance and review-sheet helpers. No other skill is a runtime dependency. Template constraints and scientific evidence requirements take precedence over generic presentation styling advice. Paper extraction uses the optional PyMuPDF library under its own license; users must comply with dependency licenses when redistributing.
