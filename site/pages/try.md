---
description: "The site part to run and test: install, run, and the review of the synthetic data."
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

## Run

### Check one referral with the CLI

```bash
uv run refgap check data/synthetic/bundle-08.json
```

The command writes the result as JSON. Each gap has its element, its status and the quote that proves it.

### Start the API server

The server binds to `127.0.0.1:8000`, uses the local model only and has no login. Do not expose it to a network.

Use the shell where you set the audit key in step 4 of Install:

```bash
make api
```

Keep this shell open. Stop the server with Ctrl + C.

### Send a referral in Swagger

1. Open [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in the browser.
2. Open `POST /v1/check` and select "Try it out".
3. Pick an example: 3 synthetic bundles and 2 corrupted bundles.
4. Select "Execute". The response body is the same JSON as the CLI output.

### Send a referral with curl

Use a second shell while the server runs:

```bash
curl -s -X POST 127.0.0.1:8000/v1/check -H 'content-type: application/fhir+json' --data-binary @data/synthetic/bundle-08.json
```

```bash
curl -s 127.0.0.1:8000/health
```

The first command checks one bundle. The second command tells that the server runs. It calls no model.

## Review the synthetic data

Each row is one labelled case of the last eval run. Select a filter, or select a row to see the masked referral and the record.

{{review}}

### Each eval metric

{{evals}}
