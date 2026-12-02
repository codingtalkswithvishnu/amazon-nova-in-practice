# Performance, scalability and hosting

Start with the repository setup, then run from its root:

```bash
python examples/18-performance/python/benchmark.py --requests 20 --workers 2
```

Default mode uses a fictional local client, needs no AWS credentials and reports
`offline_simulated_no_model_timing`. Its durations measure local program overhead,
not Nova performance. The acceptance function checks the complete final text
against `READY`. The report retains rejected, incomplete and failed outcomes.

After configuring an approved model/profile, AWS_REGION, identity, quota and small
budget, an optional metered transport exercise is:

```bash
python examples/18-performance/python/benchmark.py --requests 5 --workers 1 --live
```

This sends five fixed-text Converse requests with maxTokens=16 and no SDK retries.
The command permits 1–100 requests and 1–8 workers. Each task is one SDK operation;
this is a finite worker-pool exercise, not an arrival-rate generator or production
load framework. Client-operation timing excludes waiting for an available worker.
Run elapsed time is measured separately for throughput. The SDK read timeout does
not cancel service-side processing or guarantee a total run deadline.

`NOVA_MODEL_ID` selects a supported approved model/profile (default:
`us.amazon.nova-lite-v1:0`). Do not use the fixed-text exercise as a quality or
capacity benchmark for documents, RAG, reasoning, voice or tool loops. Adapt a
practice copy to representative reviewed fixtures and explicit acceptance rules.
Use [the observation helper](../../src/nova_book/performance.py) to retain outcome,
stop reason, usage, service metrics, retry metadata and request ID without raw
prompts or response text. Percentiles use nearest rank and include sample counts.

Compare accepted task rate, p50/p95 duration, errors, throttles and usage together.
No-success runs have null accepted-result percentiles. Unknown usage remains
unknown. Include retrieval, guardrails, hosting and retries in feature cost.

Useful official references:

- [Runtime metrics](https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring-runtime-metrics.html)
- [Scaling and quotas](https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html)
- [Invocation logging and data capture](https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html)
- [AgentCore hosting](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html)

Ordinary Nova inference is hosted by Bedrock. Lambda, container services and
AgentCore host the surrounding application or agent; they do not increase model
quotas. This folder creates no hosting resources, alarms or production dashboard.
Chapter 18 provides the architecture and operating worksheet. No live benchmark
or cloud deployment was performed for this revision.
