# Labs

<!-- progress:labs:start -->
| Lab | Topic | Skills | Status |
| :-- | :-- | :-- | :-- |
| [`lab-01`](#lab-01) | Columnar data pipeline with quality checks | 1.1.5, 1.2.1, 1.3.1, 1.3.7 | Planned |
| [`lab-02`](#lab-02) | Document chunking and vector search | 1.1.7, 1.1.8, 1.2.5, 1.2.7 | Planned |
| [`lab-03`](#lab-03) | Reproducible training with experiment tracking | 2.2.3, 2.2.5, 2.3.1 | Planned |
| [`lab-04`](#lab-04) | RAG evaluation harness | 2.1.5, 2.2.9, 2.3.7, 2.3.8, 2.3.9, 2.3.10 | Planned |
| [`lab-05`](#lab-05) | Containerized inference service | 3.1.3, 3.2.3, 3.2.6 | Planned |
| [`lab-06`](#lab-06) | CI/CD pipeline with model versioning and rollback | 3.3.1, 3.3.4, 3.3.6 | Planned |
| [`lab-09`](#lab-09) | Agent with tools, state and versioned releases | 3.1.6, 3.2.9, 3.2.11, 3.3.7, 3.3.8, 3.3.9 | Planned |
| [`lab-07`](#lab-07) | Drift, agent and token usage monitoring | 4.1.3, 4.1.5, 4.2.3, 4.2.8, 4.2.10 | Planned |
| [`lab-08`](#lab-08) | Least privilege, guardrails and cost controls | 4.2.5, 4.3.2, 4.3.3, 4.3.9 | Planned |

<!-- progress:labs:end -->

These are my own exercises, not AWS requirements, and they cover only part of the exam
outline. Completing one means that its criteria are met and that an entry in
[experiments](../experiments/README.md) records the evidence.

## Before running anything on AWS

Start locally wherever possible. A local run does not show that I can operate the
AWS service, so record which parts ran where. For work that needs an AWS account:

- Set a budget alert first, and estimate the cost in the lab's notes.
- Use temporary credentials with least privilege. Never commit them.
- Write the teardown steps before creating resources, then confirm they worked.

## Plans

Where a criterion needs a threshold, set it before the first run.

### lab-01

Convert a public CSV dataset to partitioned Parquet, clean it and add quality rules.

Done when:

- Size, row count and query time are recorded for both formats, over at least 5 runs.
- Every rule is tested with a row that must fail, and rejected rows are counted by reason.
- Outliers, missing values and duplicates are handled, with the reasons written down.

### lab-02

Build a vector index from a small public set of documents and images.

Done when:

- At least 3 chunk sizes are compared on 30 or more hand-written queries.
- Recall@5 and p95 latency are reported for each configuration.
- At least 10 of the queries look for an image.

### lab-03

Train a small tabular model with a hyperparameter search and experiment tracking.

Done when:

- Environment, data split, parameters and seeds are recorded for every run.
- The best configuration is repeated with 5 seeds, reporting mean and spread.
- Training and validation curves are used to explain any overfitting.

### lab-04

Compare two RAG architectures on the index from `lab-02`.

Done when:

- Retrieval and answer quality are scored separately on the same 30 or more questions.
- One NLP metric and one LLM judge are compared with my own ratings of the answers.
- At least 10 questions test bias, unsafe content or missing information.
- A repeatable check reports any drop in retrieval accuracy.

### lab-05

Package a model as a container with health checks and structured logs.

Done when:

- Real-time and batch inference process the same fixed workload.
- p95 latency, throughput, errors and estimated cost per 1,000 requests are reported.
- A scaling metric is chosen from those results, and the choice is explained.

### lab-06

Build a pipeline that tests, versions and releases the service from `lab-05`.

Done when:

- A failing test blocks a release.
- A deliberately broken release rolls back automatically, and recovery time is measured.
- Any deployed version can be traced to its code, data and model.

### lab-07

Monitor a model and the agent from `lab-09`. Do this one after `lab-09`.

Done when:

- A known data shift is detected, with the delay and false alarms measured against a baseline.
- Forced tool failures, timeouts and truncated responses each raise an alert.
- A dashboard shows tokens, tool calls and estimated cost per completed task.

### lab-08

Review access, data protection and cost controls across the earlier labs. Use sample
policies for anything that only ran locally.

Done when:

- Each policy lists the permissions it needs and why, and unused ones are removed.
- Expected denials are tested, not assumed.
- At least 20 prompts test guardrails and sensitive data masking, reporting misses and
  false positives.
- Budget alerts, which only notify, are distinguished from quotas, which limit usage.

### lab-09

Build a small agent that uses at least 2 tools and keeps state between steps.

Done when:

- A fixed set of 20 or more tasks measures completion, wrong tool calls and steps used.
- An interrupted task resumes from its saved state without repeating completed actions.
- Prompts, tools and agent are versioned together, and the previous version can be restored.
- A new version is released only if it scores at least as well on the same tasks.
