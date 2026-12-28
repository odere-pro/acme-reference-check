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

The usage guide has the [exit codes](../../../../docs/usage.md#use-the-cli) and the [environment variables](../../../../docs/usage.md#environment-variables).

### Each make target

{{make}}

## API reference

> **Warning:** Use the API for tests on this computer only.

The API binds to 127.0.0.1 and uses the local model only. The usage guide has the [HTTP status codes](../../../../docs/usage.md#http-status-codes), the headers and the access rules.

{{openapi}}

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

### The repo and its rules

- [How a change flows](../../../../CONTRIBUTING.md)
- [The FAQ](../../../../docs/faq.md)
