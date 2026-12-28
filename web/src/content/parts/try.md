---
description: "The site part to run and test: install the tools and run the check with the CLI and the API."
tags: [presentation, runbook]
timestamp: 2026-12-10T15:00:00Z
---

# Run it and test it

Install 5 tools, then check a synthetic referral with the CLI or the API.

## Install

| Tool | Job | Link |
|---|---|---|
| Homebrew | Installs the other tools on macOS | [brew.sh](https://brew.sh) |
| uv | Installs Python and the locked packages | [docs.astral.sh/uv](https://docs.astral.sh/uv/) |
| Ollama | Runs the local model | [ollama.com](https://ollama.com) |
| gitleaks | The secret scan of `make check` | [github.com/gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) |
| direnv | Loads `.env` in each new terminal of the repo folder | [github.com/direnv/direnv](https://github.com/direnv/direnv) |

`git`, `make` and `openssl` come with the Xcode command line tools: `xcode-select --install`.

1. Install the tools.

   ```bash
   brew install uv ollama gitleaks direnv
   ```

2. Start Ollama and pull the model of the check.

   ```bash
   brew services start ollama
   ```

   {{pulls}}

3. Get the repo and install the locked packages.

   ```bash
   git clone https://github.com/odere-pro/acme-reference-check.git
   cd acme-reference-check
   make setup
   ```

4. Put the audit key in `.env`. `.env.example` tells the source of each value.

   > **Before you start:** The check does not run without the audit key.

   ```bash
   cp .env.example .env
   sed -i '' "s/^AUDIT_HMAC_KEY=.*/AUDIT_HMAC_KEY=$(openssl rand -hex 32)/" .env
   ```

5. Let direnv load `.env` in each new terminal.

   ```bash
   echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc
   direnv allow
   ```

### The models you can use

The file `models.yaml` lists the 4 models that the gateway can call. A benchmark of 7-8 December ran each model on the 20 synthetic cases, 5 times. A model passes with 3 conditions:

- 19 of 20 cases or more with the same right answer in each run
- 8 of 40 false alarms or less
- A call p95 of 10 s or less

- **route:** `local` runs in Ollama on this computer. `openrouter` goes through a cloud router.
- **role:** `default` is the `default_model` of its route. `listed` is a model that a run can select with `REFGAP_MODEL`. `record` is a benchmark result only.
- **open_weights, maker:** where the model comes from. Production needs open weights.
- **usd_in, usd_out:** the price for each million tokens. A local model costs 0.

{{models}}

### Change the model

- **Local:** pull the model with Ollama, then run `refgap check <bundle> --model <name>`. Or set `REFGAP_MODEL`.
- **OpenRouter:** set `ROUTER_API_KEY` in `.env`, then run `refgap check <bundle> --provider openrouter --model <name>`. The CLI only, on synthetic data only. The API refuses a cloud model. It needs a passing eval. On a fault, the local model answers.
- After each change, run `make eval`. The output field `versions.model` names the model that answered.

The architecture part shows what happens when the model fails.

## Run

### Check one referral with the CLI

Both commands do the same check:

```bash
make run BUNDLE=data/synthetic/bundle-08.json
uv run refgap check data/synthetic/bundle-08.json
```

Without `BUNDLE`, `make run` checks `bundle-08.json`. The command writes the result as JSON. Each gap has its element, its status and the quote that proves it.

### Start the API server

> **Warning:** Do not expose the server to a network. It has no login.

The server binds to `127.0.0.1:8000` and uses the local model only.

Use the shell where you set the audit key in step 4 of Install:

```bash
make api
```

Keep this shell open. Stop the server with `Ctrl + C`.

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

The second command tells that the server runs. It calls no model.
