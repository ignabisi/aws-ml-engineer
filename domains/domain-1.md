# Domain 1

[Overview](../README.md) · [Official outline](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/machine-learning-engineer-associate-02-domain1.html)

## Checklist

IDs match the official skill numbers. The descriptions are my own short summaries.

<!-- progress:checklist:start -->
**Data Preparation for ML and AI** — 28% of scored content

`░░░░░░░░░░░░░░░░░░░░` 0%

### 1.1 Collect and store data

- [ ] `1.1.1` Extract data from AWS storage and database sources
- [ ] `1.1.2` Choose and configure storage for cost, performance and compliance
- [ ] `1.1.3` Troubleshoot ingestion and storage capacity issues
- [ ] `1.1.4` Ingest streaming data
- [ ] `1.1.5` Pick data formats that match access patterns
- [ ] `1.1.6` Merge data from multiple sources
- [ ] `1.1.7` Configure vector databases
- [ ] `1.1.8` Ingest and store text, image and audio data
- [ ] `1.1.9` Load data into SageMaker Feature Store

### 1.2 Transform data and engineer features

- [ ] `1.2.1` Transform data with AWS tooling
- [ ] `1.2.2` Create and manage features
- [ ] `1.2.3` Transform streaming data
- [ ] `1.2.4` Apply feature engineering techniques
- [ ] `1.2.5` Use embedding models for text and images
- [ ] `1.2.6` Apply advanced text pre-processing
- [ ] `1.2.7` Prepare documents for RAG
- [ ] `1.2.8` Mask, redact and anonymize data
- [ ] `1.2.9` Prepare data for fine-tuning, pre-training and distillation

### 1.3 Validate data quality and manage bias

- [ ] `1.3.1` Validate data quality
- [ ] `1.3.2` Label and annotate data
- [ ] `1.3.3` Identify and mitigate bias in data
- [ ] `1.3.4` Balance multimodal data distributions
- [ ] `1.3.5` Resolve class imbalance
- [ ] `1.3.6` Validate the integrity of AI training data
- [ ] `1.3.7` Clean data

### Labs

- [ ] [`lab-01`](../labs/README.md#lab-01) Columnar data pipeline with quality checks
- [ ] [`lab-02`](../labs/README.md#lab-02) Document chunking and vector search

<!-- progress:checklist:end -->

## Details to cover

Points from the official outline that the short summaries above leave out:

- `1.1.2`: how data structure affects the choice of storage
- `1.1.3`, `1.1.7`: scaling limits of ingestion and vector databases
- `1.1.5`: both reading and writing each format
- `1.2.9`: continued pre-training as well as fine-tuning and distillation
- `1.3.4`: a bias metric for each data type

## Notes

_No notes yet._
