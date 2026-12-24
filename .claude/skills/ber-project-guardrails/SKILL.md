---
name: ber-project-guardrails
description: Use for any Beyond Entropy Research task that touches data, retrieval, collection, annotation, screening, sampling, dependencies, tools, plugins or git. Lists the standing project rules (V1 protection, privacy, access controls, AI-label integrity, single-annotator constraint, no staging/commits, stop conditions) that apply unless a command explicitly overrides one.
---

# Beyond Entropy standing guardrails

These rules hold in every task. A command can change one only by saying so explicitly. If a command conflicts with
one, stop and ask.

## Protected material (never modify, rename, regenerate or delete)
- All **V1** data, results, scripts, reports and frozen artefacts.
- The frozen dataset `Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv` (SHA-256 `3f9c81f0…22513b7`).
- The original annotations, and the codebook (`phase2_v1/04_codebook/…`; SP-v1 references it, never edits it).
- Existing reports and audit files. Always write to a new file or folder.

## Never open
- `stage1_pilot_reliability/PRIVATE_key_do_not_share.csv`.
- Any review key marked "do not open", for example `PAIR_REVIEW_KEY_DO_NOT_OPEN_BEFORE_LABELLING.csv`. Use hash
  checks only.

## Research integrity
- Never fabricate data, annotations, reliability, results or approvals.
- **AI-generated labels never become ground truth** and are never described as human labels.
- **Single screener and annotator (the researcher):**
  - never propose a third annotator, an adjudicator or an inter-rater study;
  - intra-rater consistency is not inter-rater reliability and proves neither objectivity nor validity.
- **Screening:** keep it blinded. Outlet, domain, URL, dates, archive status, retrieval and duplicate metadata stay
  out of anything the screener sees.
- **Keep the phases separate:**
  - V1 results stay separate from V2;
  - implementation is not validation;
  - nothing is called COMPLETE without its validation.

## Collection and access
- **No GDELT requests.**
- **Internet Archive fallback:** only for technical retrieval failures, under the approved rules (at least 5 s
  between requests, one retry, stop after 3 consecutive 429s). It must never be used to get around paywalls,
  robots.txt, subscriptions or publisher access controls.
- **No new collection, retrieval, scraping or archive requests** unless the current command authorises them.
- **Don't interfere with running processes;** check what is running before starting long jobs.

## Privacy
- Treat the researcher's personal details and project information as private. Never send them to outside services.
- Keep publisher text in git-ignored locations (`data/processed/`, `data/processed/_backups/`), never in tracked
  report folders.

## Environment and tools
- Do not modify `venv/`, `.venv/`, `.venv-1/`, `.venv-v2/` or the system Python. New tools go in their own isolated
  environment (SkillSpector: `C:\Users\abdul\.local\share\skillspector\venv`).
- **Third-party plugins, skills and MCP servers:**
  - read the README first;
  - scan with SkillSpector in local mode (`--no-llm`) before installing;
  - never install anything that reroutes Claude Code to other model providers, scrapes with copied browser logins,
    or sends project data to outside services;
  - installing anything needs the researcher's explicit go-ahead.

## Git
- Do not stage, commit or push unless the researcher explicitly asks in the current command.

## Stop conditions
- **Stop and report; do not improvise** on: a dependency conflict, a security issue, an unexpected modification to
  an existing file, or an ambiguous scope.
- **Ask only when** the decision is methodological, ambiguous, legal or access-related, or destructive. Otherwise
  proceed within the command.
- **At the command's STOP, stop.** Do not start the next phase's work: no screening, sampling, freezing, annotation or
  new audits unless asked.
