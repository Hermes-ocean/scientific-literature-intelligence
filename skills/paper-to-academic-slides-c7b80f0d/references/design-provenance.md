# Design reference and independent implementation

Version 1.3 consulted the locally available OpenAI Presentations skill (presentations/26.1123.11515) for general ideas about audience-oriented writing and presentation workflow. No source code, examples, prompts or complete instruction passages were copied. Its Spaces routing is not a dependency and is not imposed on the contest environment.

This entry's independently implemented PDF evidence helper reads actual PDF pages, retains source hashes, verifies page bounds and checks whether a supplied short excerpt occurs on its cited page. It explicitly separates text occurrence from scientific validity. It supports the existing claim-to-slide workflow and does not provide or infer hidden case answers.

Known boundary: PDFs with unusual reading order, scans or figures with embedded text need page-image inspection/OCR. Literal mismatch is a review signal, not proof that the source is wrong. A match cannot verify causality, statistical interpretation or omitted qualifications.

Version 1.4 reviewed https://github.com/Leo1998-Lu/ai-paper2slide-skill for source-asset selection and page-aligned narration. No contest score was verified. The PDF crop provenance and rendered-text comparison here were implemented independently.
