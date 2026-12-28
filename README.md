# AWS ML Engineer Study Log

My study plan, labs and notes for the
[AWS Certified Machine Learning Engineer – Associate](https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/)
certification, organized around the official MLA-C02 exam guide.

## Progress

<!-- progress:overview:start -->
**Study plan progress:** `░░░░░░░░░░░░░░░░░░░░` **0%**

| Domain | Exam weight | Completed | Progress |
| :-- | --: | --: | :-- |
| [1. Data Preparation for ML and AI](domains/domain-1.md) | 28% | 0/27 | `░░░░░░░░░░░░░░░░░░░░` 0% |
| [2. ML Model and Foundation Model (FM) Development](domains/domain-2.md) | 24% | 0/29 | `░░░░░░░░░░░░░░░░░░░░` 0% |
| [3. Deployment and Orchestration of ML and AI Workflows](domains/domain-3.md) | 24% | 0/32 | `░░░░░░░░░░░░░░░░░░░░` 0% |
| [4. Operating, Monitoring, and Securing ML and AI Solutions](domains/domain-4.md) | 24% | 0/27 | `░░░░░░░░░░░░░░░░░░░░` 0% |

Last updated: not started

<!-- progress:overview:end -->

The percentage measures how much of this study plan is done. It does not estimate
the probability of passing the exam. Each domain counts its completed skills and
labs equally, and the total weights the domains as the exam does.

## Target exam

The target is **MLA-C02**. As checked on 28 December 2026, AWS sources disagree
about the transition:

- The [certification page](https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/)
  lists MLA-C01 as current, with 13 January 2027 as its last day, and offers the
  updated exam as a beta (ME1-C02).
- The [exam guide comparison](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/mla-02-comparison.html)
  gives 29 September 2026 as the start of MLA-C02.

Both point to MLA-C02 for anyone starting now. Check the certification page again
before booking.

## Roadmap

The order follows dependencies between topics. There are no target dates yet.

1. **Data foundations:** tasks 1.1 to 1.3, then `lab-01` and `lab-02`.
2. **Modeling and evaluation:** tasks 2.1 to 2.3, then `lab-03` and `lab-04`.
3. **Deployment and automation:** tasks 3.1 to 3.3, then `lab-05` and `lab-06`.
4. **Operations and security:** tasks 4.1 to 4.3, then `lab-07` and `lab-08`.
5. **Review:** revisit weak areas using the official practice material.

## Repository

- [Domain 1](domains/domain-1.md), [Domain 2](domains/domain-2.md),
  [Domain 3](domains/domain-3.md), [Domain 4](domains/domain-4.md): checklists and notes
- [Labs](labs/README.md): planned hands-on work
- [Experiments](experiments/README.md): what I tried and what I measured
- [Resources](resources/README.md): official study material

## Updating progress

Requires Python 3.11 or later. See [setup for Windows and macOS](scripts/README.md#setup).

```sh
python scripts/progress.py status              # show progress
python scripts/progress.py complete 1.1.1      # mark one or more items as done
python scripts/progress.py complete lab-01 --date 2027-01-15
python scripts/progress.py reopen 1.1.1        # undo
python scripts/progress.py render              # regenerate after editing the JSON by hand
```

To use checkboxes instead, open [`scripts/progress-editor.html`](scripts/progress-editor.html)
from your clone in a browser. It edits `progress.json` only, so run `render` afterwards.

Add `--dry-run` to `complete`, `reopen` or `render` to preview the changes. Then
commit and push:

```sh
git add -A
git commit -m "study: complete 1.1.1"
git push
```

[`progress.json`](progress.json) is the only place progress is stored. Text between
`progress` markers is generated from it, and everything else is written by hand.
See [how the automation works](scripts/README.md).

## Learning history

<!-- progress:history:start -->
_Nothing completed yet._

<!-- progress:history:end -->
