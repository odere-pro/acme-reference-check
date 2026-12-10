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

{{fold: The models of models.yaml}}
{{models}}
{{end}}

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

{{fold: Each make target}}
{{make}}
{{end}}

## API reference

The API is for tests on this computer only. It binds to 127.0.0.1, uses the local model only and has no login.

{{openapi}}

{{fold: Status codes, headers and the audit line}}
{{api}}
{{end}}

## Review the synthetic data

Each square is one labelled case of the last eval run. Select a filter, or select a row to see the masked referral and the record.

{{strip}}

{{review}}

{{fold: Each eval metric}}
{{evals}}
{{end}}

{{demo}}

## Read more

- [The usage guide](../../docs/usage.md)
- [The test plan](../../docs/test-plan.md)
- [The security items of the API](../../src/api/TODO.md)
