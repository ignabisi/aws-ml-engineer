# Labs

<!-- progress:labs:start -->
| Lab | Topic | Skills | Status |
| :-- | :-- | :-- | :-- |
| [`lab-01`](#lab-01) | Columnar data pipeline with quality checks | 1.1.5, 1.2.1, 1.3.1 | Planned |
| [`lab-02`](#lab-02) | Document chunking and vector search | 1.1.7, 1.2.5, 1.2.7 | Planned |
| [`lab-03`](#lab-03) | Reproducible training with experiment tracking | 2.2.3, 2.3.1 | Planned |
| [`lab-04`](#lab-04) | RAG evaluation harness | 2.1.5, 2.3.8, 2.3.9 | Planned |
| [`lab-05`](#lab-05) | Containerized inference service | 3.1.3, 3.2.3 | Planned |
| [`lab-06`](#lab-06) | CI/CD pipeline with model versioning and rollback | 3.3.1, 3.3.4, 3.3.6 | Planned |
| [`lab-07`](#lab-07) | Drift detection and monitoring dashboard | 4.1.3, 4.2.3 | Planned |
| [`lab-08`](#lab-08) | Least-privilege access review and cost guardrails | 4.2.5, 4.3.2, 4.3.3 | Planned |

<!-- progress:labs:end -->

## Before running anything on AWS

Start locally wherever possible. For work that needs an AWS account:

- Set a budget alert first, and estimate the cost in the lab's notes.
- Use temporary credentials with least privilege. Never commit them.
- Write the teardown steps before creating resources, then confirm they worked.

## Plans

### lab-01

Convert a public CSV dataset to partitioned Parquet, add quality rules, and compare
file size and query time. Runs locally first.

### lab-02

Compare chunking strategies on a small public document set, embed the chunks, and
measure retrieval recall against a hand-written query set. Runs locally first.

### lab-03

Train a small tabular model with a hyperparameter search. Track parameters, metrics
and seeds so that any run can be repeated.

### lab-04

Score retrieval and answer quality separately on a fixed question set, then compare
automatic metrics with human ratings. Reuses the index from `lab-02`.

### lab-05

Package a model as a container with health checks and structured logs. Compare
real-time and batch inference under the same load.

### lab-06

Build a pipeline that tests, versions and releases the service from `lab-05`, then
rolls back automatically when a health check fails.

### lab-07

Inject a known shift into the data, detect it, and show it on a dashboard with an
alert threshold.

### lab-08

Review the IAM policies used in earlier labs, remove unused permissions, and add
cost guardrails.
