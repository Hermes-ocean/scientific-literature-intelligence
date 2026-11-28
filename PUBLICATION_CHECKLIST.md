# Publication checklist

Status as of 2026-11-28. This is a preparation checklist, not confirmation that a public repository exists.

| Item | Status | Evidence / next action |
|---|---|---|
| Skill package and referenced resources | Checked | `SKILL.md`, `agents/openai.yaml`, scripts, workflows, references, templates, examples, and evaluation guidance are present. |
| README, install and call instructions | Checked | Python requirement, pinned dependencies, Codex install locations, invocation, input/output shape, checks, and limits are documented. |
| Real test status | Recorded | See `out/release-preparation/final_test_results.json`; do not describe format validation as semantic proof. |
| Official contest cases | Pending | Await platform materials and run them with a fair, recorded protocol. |
| Private PDFs and notes | Excluded | No PDF/DOCX source paper files were found outside ignored `out/`. Never add Zotero originals or generated local paper notes to the public package. |
| Local outputs and caches | Excluded by ignore rules | `.gitignore` excludes `/out/`, Python caches, and virtual environments. Verify the actual staging list before publication. |
| Machine-specific paths and credentials | Scan found no matches outside `out/` | Re-run a secrets and path scan on the exact release archive before publishing. |
| Large intermediate files | None found outside `out/` | Recheck the release archive contents. |
| Git repository and staged files | Not available | This directory is not initialized as a Git repository. No `git init`, remote creation, or upload was performed. |
| GitHub URL | Pending | First line of `GITHUB_URL.txt` remains a placeholder. Replace it only after a repository is actually created. |
| Public release approval | Waiting | A maintainer should review the final package and explicitly decide whether to publish. |

Before publishing: create a clean release copy containing only intended public files; inspect its full file list; run the checks documented in README; verify no PDFs, personal notes, secrets, or local-only outputs are included; then create the repository and record its real URL.
