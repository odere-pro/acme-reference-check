---
description: "The site part of the reference docs: the tests, the CLI, the API, the ways for an agent, and the links to the long docs."
tags: [presentation, runbook]
timestamp: 2026-12-10T18:00:00Z
---

# Docs

The test commands, the CLI, the API and the ways for an agent, then the links to the long docs of each part.

## Test

{{tests}}

## CLI reference

{{cli}}

The usage guide has the [exit codes](../../../../docs/usage.md#use-the-cli) and the [environment variables](../../../../docs/usage.md#environment-variables).

### Each make target

{{make}}

## API reference

> **Warning:** Use the API for tests on this computer only.

The API binds to 127.0.0.1 and uses the local model only. Start it with `make api`, then open Swagger at `127.0.0.1:8000/docs`. Each call needs a credential, except `/health` and `/ready`. The usage guide has the [access rules and the headers](../../../../docs/usage.md#use-the-api).

{{openapi}}

### Example call

Send one synthetic bundle:

{{api_example}}

### HTTP status codes

An error holds codes only, for example `{"error_code": "bad_bundle", "reason": "not_json"}`.

{{api_statuses}}

## MCP

This project has no Model Context Protocol (MCP) server. An agent or another tool uses the check in 2 ways:

| Way | Use it when | Reference |
|---|---|---|
| CLI | The tool can run a shell command on this computer | [CLI reference](#cli-reference) |
| HTTP API | The tool can send a request to `127.0.0.1` | [API reference](#api-reference) |

The two ways give the same JSON.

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
