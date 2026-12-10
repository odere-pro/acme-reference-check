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

### Each make target

{{make}}

## API reference

The API is for tests on this computer only. It binds to 127.0.0.1, uses the local model only and has no login.

{{openapi}}

### Status codes, headers and the audit line

{{api}}

## Read more

### Idea

- [The decision: rules decide, the model only extracts](../../docs/adr/0001-rules-decide-model-extracts.md)
- [The eval results](../../eval/RESULTS.md)
- [The compiled spec and the idea scores](../../spec/02-compiled-spec.md)

### Run and test

- [The usage guide](../../docs/usage.md)
- [The test plan](../../docs/test-plan.md)
- [The security items of the API](../../src/api/TODO.md)
- [The saved demo output with the local model](../demo)

### Architecture

- [The architecture in full](../../docs/architecture.md)
- [The system design](../../docs/system-design.md)
- [ADR 0002: the time limit of 10 s](../../docs/adr/0002-model-time-limit-10s.md)

### How I built it

- [The hours and how code measured them](../../docs/history/hours.md)
- [The AI work log, each row](../../docs/history/ai-work-log.md)
- [The tools and their approval](../../docs/history/tools.md)

### Practices

- [The guardrails in full](../../docs/guardrails.md)
- [The developer experience in full](../../docs/dx.md)
- [The FAQ](../../docs/faq.md)
