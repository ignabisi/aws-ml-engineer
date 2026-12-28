# Agent instructions

Study log for the AWS Certified Machine Learning Engineer – Associate exam.
This file is the only source of agent instructions; `CLAUDE.md` just imports it.
If `../HANDOFF.md` exists, read it for the current state of work.

## Commands

```sh
python scripts/progress.py check
python scripts/check_repo.py
python -m unittest discover -s tests
```

Run all three before committing.

## Rules

- `progress.json` is the single source of truth. Never edit text between
  `<!-- progress:... -->` markers; run `python scripts/progress.py render`.
- Never mark an item as completed, or add results, unless the owner says it happened.
- `scripts/progress-editor.html` must not contain plan data. Its calculation must match
  `progress.py`; `tests/test_editor.py` compares them when Node.js is available.
- Do not repeat progress figures or domain weights in handwritten text.
- No exam questions, dumps or copied course material. Summarize and link instead.
- No secrets, personal data, employers or clients.
- Do not run anything against AWS, push, or publish without explicit approval.
- Python standard library only, 3.11 or later, on Windows, macOS and Linux.
- Pin GitHub Actions to full commit SHAs, and declare minimal `permissions`.
- After changing the `progress.json` structure, increase `schema_version` and update
  `tools/sync_progress.py` in the profile repository.
