---
description: "The site part of the reference docs: the test commands, the CLI and API reference, and the links to the long docs."
tags: [presentation, runbook]
timestamp: 2026-12-10T18:00:00Z
---

# Docs

The test commands, the CLI and the API, then the links to the long docs of each part.

## Test

{{tests}}

## CLI reference

{{cli}}

### Environment variables

Set them in `.env`. The file `.env.example` lists each one with its source.

| Variable | What it does |
|---|---|
| `AUDIT_HMAC_KEY` | The key of the patient hash in the audit line. The check does not start without it |
| `REFGAP_PROVIDER` | The route of the run. `--provider` wins over it. Default: `local` |
| `REFGAP_MODEL` | The model of the run. `--model` wins over it. Default: the `default_model` of the route. OpenRouter always needs it |
| `ROUTER_API_KEY` | The OpenRouter key, for an OpenRouter model |
| `AI_GATEWAY_API_KEY` | The company AI Gateway key, only with `models.production.yaml` and `REFGAP_PROVIDER=ai_gateway` |
| `REFGAP_LOG_LEVEL` | `debug`, `info`, `warning` or `error`. One JSON line for each event on stderr |
| `REFGAP_TRACE` | `console` prints the trace spans, without the prompt or the answer |

### Each make target

{{make}}

## API reference

The API is for tests on this computer only. It binds to 127.0.0.1, uses the local model only and has no login.

{{openapi}}

### Status codes, headers and the audit line

{{api}}

## Read more

### Idea

- [The decision: rules decide, the model only extracts](../../../../docs/adr/0001-rules-decide-model-extracts.md)
- [The eval results](../../../../eval/RESULTS.md)
- [The compiled spec and the idea scores](../../../../spec/02-compiled-spec.md)

### Run and test

- [The usage guide](../../../../docs/usage.md)
- [Change the model and use the fallback](../../../../docs/guide-models.md)
- [The test plan](../../../../docs/test-plan.md)
- [The security items of the API](../../../../src/api/TODO.md)
- [The saved demo output with the local model](../../../../site/demo)

### Architecture

- [The architecture in full](../../../../docs/architecture.md)
- [The system design](../../../../docs/system-design.md)
- [ADR 0002: the hard limit of 10 s and the target of 2 s](../../../../docs/adr/0002-model-time-limit-10s.md)
- [ADR 0007: the model choice and the local fallback](../../../../docs/adr/0007-model-choice-and-local-fallback.md)

### How I built it

- [How a change flows](../../../../CONTRIBUTING.md)
- [The changes of each release](../../../../CHANGELOG.md)
- [The agent review of the validate diffs](../../../../docs/reviews/agent-review.md)

### Practices

- [The guardrails in full](../../../../docs/guardrails.md)
- [The developer experience in full](../../../../docs/dx.md)
- [The FAQ](../../../../docs/faq.md)
