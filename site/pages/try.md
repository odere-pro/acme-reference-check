---
description: "The site page to run and test: install, run, the test commands, the CLI and API reference, and the review of the synthetic data."
tags: [presentation, runbook]
timestamp: 2026-12-10T15:00:00Z
---

# Run it and test it

Install 4 tools, then check a synthetic referral with the CLI or the API.

## Install

| Tool | Job | Link |
|---|---|---|
| Homebrew | Installs the other tools on macOS | [brew.sh](https://brew.sh) |
| uv | Installs Python and the locked packages | [docs.astral.sh/uv](https://docs.astral.sh/uv/) |
| Ollama | Runs the local model | [ollama.com](https://ollama.com) |
| gitleaks | The secret scan of `make check` | [github.com/gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) |

`git`, `make` and `openssl` come with the Xcode command line tools: `xcode-select --install`.

1. Install the tools.

   ```bash
   brew install uv ollama gitleaks
   ```

2. Start Ollama and pull the model of the check.

   ```bash
   brew services start ollama
   ```

   {{pulls}}

3. Get the repo and install the locked packages.

   ```bash
   git clone <repo URL> acme-reference-check
   cd acme-reference-check
   make setup
   ```

4. Set the audit key. The check signs each audit line with it, and it does not run without it.

   ```bash
   export AUDIT_HMAC_KEY="$(openssl rand -hex 32)"
   ```

### The models you can use

The file `models.yaml` lists each model that the gateway can call. A benchmark ran each model on the 20 synthetic cases, 5 times. The table shows only the models that pass:

- 19 of 20 cases or more with the same right answer in each run
- 8 of 40 false alarms or less
- A call p95 of 10 s or less

The 2 chains also pass, but their steps do not pass alone.

- **route:** `local` runs in Ollama on this computer. `openrouter` goes through a cloud router.
- **role:** `primary` is the default model of the check. `chain` is a model in a fallback chain. `candidate` is a model that the eval compared.
- **open_weights, maker:** where the model comes from. Production needs open weights.
- **usd_in, usd_out:** the price for each million tokens. A local model costs 0.

{{models}}

### Change the model

- **Local:** pull the model with Ollama, then set `roles.extract.primary` in `models.yaml`.
- **OpenRouter:** set `ROUTER_API_KEY` in your shell, then run `refgap check <bundle> --chain 1`. The CLI only, on synthetic data only. The API refuses a chain with a cloud step.
- After each change, run `make eval`. The output field `versions.model` names the model that answered.

### Fallback

Each step of a chain answers in turn. An error, a time-out at its switch time or a bad schema starts the next step. One limit of 10 s covers the whole check. When each step fails, the check gives the rules-only result with `degraded: true`, and the send is never blocked.

| Variable | What it does |
|---|---|
| `REFGAP_CHAIN` | The chain of `models.yaml`, for example `1`. Default: the primary model only |
| `REFGAP_LOG_LEVEL` | `debug`, `info`, `warning` or `error`. One JSON line for each event on stderr |
| `REFGAP_TRACE` | `console` prints the trace spans, without the prompt or the answer |

## Run

```bash
uv run refgap check data/synthetic/bundle-08.json
```

```bash
make api
```

Then open Swagger at `127.0.0.1:8000/docs`, select "Try it out" and pick an example bundle.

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

## Review the synthetic data

Each square is one labelled case of the last eval run. Select a filter, or select a row to see the masked referral and the record.

{{strip}}

{{review}}

### Each eval metric

{{evals}}

## Read more

- [The usage guide](../../docs/usage.md)
- [Change the model and use the fallback](../../docs/guide-models.md)
- [The test plan](../../docs/test-plan.md)
- [The security items of the API](../../src/api/TODO.md)
- [The saved demo output with the local model](../demo)
