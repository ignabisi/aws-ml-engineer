# Automation

| Script | Purpose |
| :-- | :-- |
| `progress.py` | Command line: records progress and generates Markdown |
| `study_plan.py` | Validates `progress.json`, calculates progress and writes files safely |
| `progress-editor.html` | Edits `progress.json` in the browser, with a live preview of the profile section |
| `check_repo.py` | Checks links, SVG files and workflows, and scans for secrets and email addresses |

## Setup

This repository works on its own. Clone
[the profile](https://github.com/ignabisi/ignabisi) next to it only to preview the
profile locally or to compare the files that both repositories share. There is nothing
to install with `pip`.

**Windows** (PowerShell): install [Git](https://git-scm.com/) and
[Python 3.11 or later](https://www.python.org/downloads/). If `python` is not found, use
`py`.

**macOS** (Terminal): install Git with `xcode-select --install`, and Python 3.11 or
later from [python.org](https://www.python.org/downloads/) or with `brew install python`. Use
`python3` instead of `python`. Check `python3 --version` first, because the version
that comes with Apple's tools is too old.

The commands are otherwise the same on both. `.gitattributes` keeps line endings
consistent between them.

## Dependencies

| Task | Needs |
| :-- | :-- |
| `progress.py` | Python 3.11 or later |
| `check_repo.py` | Python and Git, plus internet access with `--external` |
| `progress-editor.html` | A current browser |
| Tests | Python and Git. The editor tests also need Node.js 18 or later |
| CI | GitHub-hosted runners, `actions/checkout` v7.0.1 and `actions/setup-python` v7.1.0 |

Python uses only its standard library. Check Node.js with `node --version`: if that
fails, the editor tests are skipped locally. In CI they fail instead.

Pinned actions do not update themselves. To update one, replace both the commit and
the version comment in the workflow.

## Editor

The editor holds no copy of the plan, the weights or the percentages. It reads them
from the `progress.json` you open and works offline.

- **Chrome and Edge** save directly to the file and read it back to confirm. If the file
  changed on disk after you opened it, the editor refuses to overwrite it.
- **Safari and Firefox** download a new `progress.json`. Check that the download
  finished, then replace the one in the repository with it.

The editor applies the same validation rules as `study_plan.py`, except for the
official skill counts. An invalid file is refused, and the open one stays as it was.

## Safe updates

`complete`, `reopen` and `render` hold a lock from reading to writing, so parallel
commands wait for each other. New content goes to temporary files first, and each file
is then replaced in one step. A file that another program changed is not overwritten.

What this does not cover:

- Several files cannot be replaced as one step. If an update stops halfway, the command
  says so. Run `render`, then `check`.
- Editors and other programs ignore the lock. A change saved in the instant between the
  last check and the replacement can still be lost. The browser editor has the same limit.
- The lock may not work on network drives or synchronized folders.

## Calculation

```text
domain  = completed items / all items        (skills and labs count equally)
overall = sum(domain weight × domain) / 100
```

Results are rounded down to one decimal, so 100% appears only when every item is done.

## Shared files

`study_plan.py`, `check_repo.py`, and in `tests/` `contract.json`, `contract.py`,
`test_study_plan.py` and `test_check_repo.py` are identical in the profile repository.
That way it can validate and calculate without running code from here.

`contract.json` lists documents that must be accepted, with their results, and documents
that must be rejected. The Python code in both repositories and the editor are tested
against it. If both clones are side by side, the tests also compare the shared files.
CI has only one clone, so run the tests locally after changing any of them.

Changing the structure of `progress.json` means increasing `schema_version`, then
updating the shared files, the editor and the contract.

## Workflow

[`ci.yml`](../.github/workflows/ci.yml) runs on pull requests, on pushes to `main` and
on demand. It validates and tests with read-only access.

Its `render` job regenerates the Markdown after a push to `main`, checks the result, and
commits only the generated files. This only matters when `progress.json` was edited
without running `render`. The job is off until the repository variable
`PROGRESS_AUTOMATION` is set to `true`. It uses the short-lived `GITHUB_TOKEN`, limited
to this repository. If branch protection blocks direct pushes to `main`, leave it off
and run `render` locally.

The profile repository reads the public `progress.json` on its own schedule. This
repository never writes to it.

## Limits

The secret scan recognizes common token formats only. Enable GitHub secret scanning
and push protection as well.
