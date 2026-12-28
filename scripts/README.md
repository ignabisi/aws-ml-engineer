# Automation

| Script | Purpose |
| :-- | :-- |
| `progress.py` | Validates `progress.json`, calculates progress and generates Markdown |
| `progress-editor.html` | Edits `progress.json` in the browser, with a live preview of the profile section |
| `check_repo.py` | Checks links, SVG files and workflows, and scans for secrets and email addresses |

## Setup

Clone this repository and [the profile](https://github.com/ignabisi/ignabisi) side by
side in the same folder. There is nothing to install with `pip`.

**Windows** (PowerShell): install [Git](https://git-scm.com/) and
[Python](https://www.python.org/downloads/). If `python` is not found, use `py`.

**macOS** (Terminal): install Git with `xcode-select --install`, and Python from
[python.org](https://www.python.org/downloads/) or with `brew install python`. Use
`python3` instead of `python`. Check `python3 --version` first, because the version
that comes with Apple's tools is too old.

The commands are otherwise the same on both. `.gitattributes` keeps line endings
consistent between them.

## Dependencies

| Dependency | Needed for | Required |
| :-- | :-- | :-- |
| Python 3.11 or later, standard library only | All scripts and tests | Yes |
| Git | Version control, and listing files in `check_repo.py` | Yes |
| Web browser | `progress-editor.html` | Only for the editor |
| Node.js 18 or later | Editor tests, which are skipped without it | No |
| GitHub Actions hosted runners | CI, with Python 3.13 | Only on GitHub |
| `actions/checkout` v7.0.1 | CI, pinned to a commit | Only on GitHub |
| `actions/setup-python` v7.1.0 | CI, pinned to a commit | Only on GitHub |

Pinned actions do not update themselves. To update one, replace both the commit and
the version comment in the workflow.

## Editor

The editor holds no copy of the plan, the weights or the percentages. It reads them
from the `progress.json` you open and works offline.

- **Chrome and Edge** save directly to the file. If the file changed on disk after you
  opened it, the editor refuses to overwrite it.
- **Safari and Firefox** download a new `progress.json`. Replace the one in the
  repository with it.

It performs only basic validation. `progress.py render` validates everything.

## Calculation

```text
domain  = completed items / all items        (skills and labs count equally)
overall = sum(domain weight × domain) / 100
```

Results are rounded down to one decimal, so 100% appears only when every item is done.

## Workflow

[`ci.yml`](../.github/workflows/ci.yml) validates and tests every push and pull request
with read-only access.

Its `render` job commits regenerated Markdown after a push to `main`. This only
matters when `progress.json` was edited by hand, because `complete` and `reopen`
already regenerate the files. The job is off until the repository variable
`PROGRESS_AUTOMATION` is set to `true`. It uses the short-lived `GITHUB_TOKEN`,
limited to this repository. If branch protection blocks direct pushes to `main`,
leave it off and run `render` locally.

The profile repository reads the public `progress.json` on its own schedule. This
repository never writes to it. Changing the structure of `progress.json` means
increasing `schema_version` and updating the reader there.

## Limits

The secret scan recognizes common token formats only. Enable GitHub secret scanning
and push protection as well.
