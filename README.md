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
| [3. Deployment and Orchestration of ML and AI Workflows](domains/domain-3.md) | 24% | 0/33 | `░░░░░░░░░░░░░░░░░░░░` 0% |
| [4. Operating, Monitoring, and Securing ML and AI Solutions](domains/domain-4.md) | 24% | 0/27 | `░░░░░░░░░░░░░░░░░░░░` 0% |

Last updated: not started

<!-- progress:overview:end -->

The percentage measures how much of this study plan is done. It does not estimate
the probability of passing the exam, and a checked box is not proof of hands-on skill.
[Experiments](experiments/README.md) hold that evidence. Each domain counts its completed skills and
labs equally, and the total weights the domains as the exam does.

## Target exam

I am studying for **MLA-C02**, using its
[official exam guide](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/machine-learning-engineer-associate-02.html).
Studying for it does not mean that every candidate can book it today. On 28 December
2026, the [certification page](https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/)
said:

| Exam | Status |
| :-- | :-- |
| MLA-C02 beta, also listed as ME1-C02 | Delivery began on 29 September 2026, in English only |
| MLA-C02 general availability | Registration and delivery dates to be determined |
| MLA-C01 | Two last days: 13 January 2027 for all languages, and 28 September 2026 for English |

The [exam guide comparison](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/mla-02-comparison.html)
gives 29 September 2026 as the start of MLA-C02 without mentioning the beta. Because
these sources conflict, confirm the exam code, language and date on the certification
page before booking.

## Roadmap

The order follows dependencies between topics. There are no target dates yet.

1. **Data foundations:** tasks 1.1 to 1.3, then `lab-01` and `lab-02`.
2. **Modeling and evaluation:** tasks 2.1 to 2.3, then `lab-03` and `lab-04`.
3. **Deployment and automation:** tasks 3.1 to 3.3, then `lab-05`, `lab-06`
   and `lab-09`.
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
python scripts/progress.py complete lab-01 --date 2026-12-28   # finished on an earlier date
python scripts/progress.py reopen 1.1.1        # undo
python scripts/progress.py render              # regenerate after editing the JSON by hand
```

To use checkboxes instead, open [`scripts/progress-editor.html`](scripts/progress-editor.html)
from your clone in a browser. It edits `progress.json` only, so run `render` afterwards.

Record only finished work: future dates are refused. Add `--dry-run` to `complete`, `reopen` or `render` to preview the changes. Then
commit and push:

```sh
git add progress.json README.md domains labs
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
