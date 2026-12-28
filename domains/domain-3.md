# Domain 3

[Overview](../README.md) · [Official outline](https://docs.aws.amazon.com/aws-certification/latest/machine-learning-engineer-associate-02/machine-learning-engineer-associate-02-domain3.html)

## Checklist

IDs match the official skill numbers. The descriptions are my own short summaries.

<!-- progress:checklist:start -->
**Deployment and Orchestration of ML and AI Workflows** — 24% of scored content

`░░░░░░░░░░░░░░░░░░░░` 0%

### 3.1 Manage deployment infrastructure

- [ ] `3.1.1` Select compute environments and deployment targets
- [ ] `3.1.2` Select orchestrators and multi-model strategies
- [ ] `3.1.3` Select inference strategies
- [ ] `3.1.4` Select foundation model deployment options
- [ ] `3.1.5` Bring externally built models into AWS
- [ ] `3.1.6` Deploy and configure agents
- [ ] `3.1.7` Configure FM deployment, hosting and resources
- [ ] `3.1.8` Apply RAG system configurations

### 3.2 Provision and configure resources

- [ ] `3.2.1` Balance on-demand and provisioned resources
- [ ] `3.2.2` Automate compute provisioning across stacks
- [ ] `3.2.3` Build and maintain containers
- [ ] `3.2.4` Run SageMaker AI endpoints inside a VPC
- [ ] `3.2.5` Deploy and host models programmatically
- [ ] `3.2.6` Choose auto scaling metrics
- [ ] `3.2.7` Create and manage Bedrock knowledge bases
- [ ] `3.2.8` Implement retrieval pipelines
- [ ] `3.2.9` Implement agent state management
- [ ] `3.2.10` Scale GPU workloads
- [ ] `3.2.11` Deploy agentic workflow infrastructure

### 3.3 Automate orchestration and CI/CD

- [ ] `3.3.1` Implement deployment strategies and rollback
- [ ] `3.3.2` Configure and troubleshoot AWS developer tools
- [ ] `3.3.3` Configure training and inference jobs
- [ ] `3.3.4` Automate testing in CI/CD pipelines
- [ ] `3.3.5` Build model retraining mechanisms
- [ ] `3.3.6` Manage model versions for audits
- [ ] `3.3.7` Manage prompts
- [ ] `3.3.8` Automate agent deployment and versioning
- [ ] `3.3.9` Test AI models and prompts
- [ ] `3.3.10` Automate deployment of fine-tuned model versions
- [ ] `3.3.11` Orchestrate RAG updates and knowledge base refreshes

### Labs

- [ ] [`lab-05`](../labs/README.md#lab-05) Containerized inference service
- [ ] [`lab-06`](../labs/README.md#lab-06) CI/CD pipeline with model versioning and rollback
- [ ] [`lab-09`](../labs/README.md#lab-09) Agent with tools, state and versioned releases

<!-- progress:checklist:end -->

## Details to cover

Points from the official outline that the short summaries above leave out:

- `3.1.2`: multi-container as well as multi-model endpoints
- `3.1.6`: how agents communicate with tools and with each other
- `3.2.2`: passing values between infrastructure stacks
- `3.2.7`: document indexing and retrieval settings
- `3.3.2`: CodeBuild, CodeCommit, CodeDeploy, CodePipeline and CodeConnections

## Notes

_No notes yet._
