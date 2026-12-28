# Automation

| Script | Purpose |
| :-- | :-- |
| `progress.py` | Validates `progress.json`, calculates progress and generates Markdown |
| `check_repo.py` | Checks links, SVG files and workflows, and scans for secrets and email addresses |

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
