.DEFAULT_GOAL := help
SHELL := /bin/bash
UV := uv run
APP ?= .
REG ?= all
BASE ?= HEAD
FM_BASE ?= origin/main
COV_MIN ?= 85
RUNS ?= 5
TEST_CPU_BUDGET ?= 240
TEST_WALL_CEILING ?= 300
PYTEST_WORKERS ?= 4
BUNDLE ?= data/synthetic/bundle-08.json
EVAL_MODEL ?= $(or $(MODEL),local/gemma4:e4b-mlx)
SAFE_ENV := env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u OPENROUTER_API_KEY -u ROUTER_API_KEY -u REFGAP_PROVIDER -u REFGAP_MODEL -u REFGAP_TLS_CERT -u REFGAP_TLS_KEY

.PHONY: help setup fmt lint type test test-run test-fast test-model bench probe check diagrams \
        lint-code lint-tests lint-style lint-structure lint-layers pii-scan secrets docs slice-check mutation \
        route regcheck verify-changed privacy-check lint-frontmatter lint-context eval eval-check label-check test-hash ai-inventory demo-check api run \
        bundle trace web-setup web-build web-lint web-test web-verify web-data web-pack-check web-e2e ds-serve ds

help: ## List targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'

setup: ## Install the locked tools and the kit with uv
	uv sync --frozen

fmt: ## Format and safe lint fixes
	$(UV) ruff format .
	$(UV) ruff check --fix .

lint: ## ruff check and format check
	$(UV) ruff check .
	$(UV) ruff format --check .

type: ## mypy strict
	$(UV) mypy

test: ## Offline tests with a coverage gate, in a CPU time budget: TEST_CPU_BUDGET seconds, TEST_WALL_CEILING seconds for a hang
	$(UV) python -m devkit_lints.time_budget --label "make test" \
	  --cpu $(TEST_CPU_BUDGET) --wall $(TEST_WALL_CEILING) -- $(MAKE) --no-print-directory test-run

test-run: ## The tests of make test without the budget; no sockets, no model keys
	$(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket --cov --cov-report=term --cov-fail-under=$(COV_MIN) -q -m "not eval"

test-run test-fast: export PYTEST_ADDOPTS += -n $(PYTEST_WORKERS) --dist worksteal

test-fast: ## Offline tests, stop at the first failure, no coverage
	$(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket -x -q -m "not eval"

test-model: ## End-to-end tests with the real local model (opt-in, needs Ollama)
	$(SAFE_ENV) REFGAP_MODEL_TESTS=1 $(UV) pytest -m model src/cli/tests/test_e2e_model.py -q

bench: ## p95 of the whole check through the local API with the real model (opt-in, needs Ollama): make bench BENCH_RUNS=20
	$(SAFE_ENV) PYTHONPATH=eval $(UV) python eval/bench.py --runs $(or $(BENCH_RUNS),20)

probe: ## The daily probe: 5 golden cases through the gateway with the configured model (opt-in, uses the model). Exit 1 when a case does not give its label
	PYTHONPATH=eval $(UV) python eval/probe.py

check: lint lint-code lint-tests lint-style lint-frontmatter lint-structure trace lint-context lint-layers type test web-lint web-test pii-scan web-verify secrets docs ai-inventory ## The one gate before every commit and in CI
	@$(MAKE) --no-print-directory regcheck REG=all

lint-code: ## Kit lint: no comments in Python code and web code; no comment line other than the shebang in a tracked shell file
	$(UV) python -m devkit_lints.lint_code
	$(UV) python scripts/web_comments.py
	@files="$$(git ls-files '*.sh')"; test -z "$$files" || awk 'FNR == 1 && /^#!/ { next } /^[[:space:]]*#/ { print FILENAME ":" FNR ": comment line in shell code"; found = 1 } END { exit found }' $$files

lint-frontmatter: ## Kit lint: the front matter block of each Markdown file (hard rule 13). FM_BASE pins each timestamp
	$(UV) python -m devkit_lints.lint_frontmatter --base $(FM_BASE)

lint-context: ## Kit lints of front matter, structure (FS-01 to FS-14, file tables) and context layers (CX-01 to CX-04)
	$(UV) python -m devkit_context check

trace: ## List each Must of spec/02-compiled-spec.md with its tests (pytest.mark.req) and its intent sign-off. Exit 1 when a Must has no test or a mark has no ID in a spec file
	$(UV) python scripts/trace_musts.py

lint-structure: ## Structure lint: AGENTS.md files, tests folders, TODO.md files and their counts, the prompts folder, no old folders, no lint-style opt-out
	$(UV) python scripts/structure_lint.py

lint-layers: ## Import contracts of ADR 0003: the core does not import the boundary, only cli and api import pipeline
	$(UV) lint-imports

lint-tests: ## Kit lint: test determinism and requirement ids; each web test title starts with an R- ID
	$(UV) python -m devkit_lints.lint_tests
	$(UV) python scripts/web_trace.py

lint-style: ## Kit lint: Simplified Technical English on every Markdown file
	$(UV) python -m devkit_lints.lint_style

pii-scan: ## Kit scan: PII-shaped strings outside synthetic data (counts only)
	$(UV) python -m devkit_privacy.scan

secrets: ## gitleaks over the working tree
	@command -v gitleaks >/dev/null || { echo "secrets: gitleaks not installed"; exit 1; }
	gitleaks dir . --no-banner --redact

docs: ## Spec linter on the requirement, spec, decision and architecture files
	$(UV) python scripts/spec_lint.py --ids spec/01-requirements.md
	$(UV) python scripts/spec_lint.py --ids spec/02-compiled-spec.md
	$(UV) python scripts/spec_lint.py --decisions spec/02-decisions.md
	$(UV) python scripts/spec_lint.py --sources docs/architecture.md

slice-check: ## Kit slice check: make slice-check BASE=origin/main REPORT=1
	$(UV) python -m devkit_lints.slice_check --base $(BASE) $(if $(REPORT),--report,)

mutation: ## Kit mutation score of the app (slow, not in check)
	$(UV) python -m devkit_lints.mutation --app $(APP); rc=$$?; \
	$(UV) python -m devkit_context restore docs/mutation.md; rm -rf mutants; exit $$rc

route: ## Kit router: pick the regulation documents
	$(UV) python -m devkit_regcheck route --app $(APP)

regcheck: ## Kit regulation checks: make regcheck REG=all STRICT=1. A FAIL row exits 1
	$(UV) python -m devkit_regcheck --reg $(REG) --app $(APP) $(if $(STRICT),--strict,)

verify-changed: ## Kit verify: run the checks that match the change: make verify-changed [BASE=HEAD] [ARGS=--list|--all]
	$(UV) python -m devkit_lints.verify --base $(BASE) $(ARGS)

privacy-check: ## Kit privacy checks: PII scan, secrets, hidden files, GDPR rules (counts only)
	$(UV) python -m devkit_privacy.check

eval: ## Kit eval, opt-in, uses tokens: make eval TASK=<mod:fn> BASELINE=<mod:fn> SCORER=<mod:fn> NOTES=<mod:fn> RUNS=5
	EVAL_COMMIT=$$(git rev-parse --short HEAD) PYTHONPATH=eval $(UV) python -m devkit_evals.run --app $(APP) --task $(TASK) --runs $(RUNS) --warm-up \
	  $(if $(BASELINE),--baseline $(BASELINE),) $(if $(SCORER),--scorer $(SCORER),) $(if $(NOTES),--notes $(NOTES),) \
	  --model $(EVAL_MODEL) --route $(firstword $(subst /, ,$(EVAL_MODEL))) \
	  --models $(or $(MODELS),models.yaml)
	$(UV) python -m devkit_context restore $(APP)/eval/RESULTS.md

label-check: ## Kit label check of eval/cases.yaml
	$(UV) python -m devkit_evals.labels check --app $(APP)
	@$(UV) python -c "import yaml; c = yaml.safe_load(open('$(APP)/eval/cases.yaml'))['cases']; \
	d = sum('draft' in x['tags'] or 'draft' in x['expected'].values() for x in c); \
	s = [x['split'] for x in c]; \
	print(f'label-check: {len(c)} cases, {s.count(\"dev\")} dev, {s.count(\"test\")} test, {d} labels marked draft')"

test-hash: ## Check eval/test.sha256 against the digest of the test split
	@$(UV) python -c "from pathlib import Path; from devkit_evals.cases import held_out_digest, load_cases; \
	f = Path('$(APP)/eval/test.sha256').read_text(encoding='utf-8').strip(); \
	d = held_out_digest(load_cases(Path('$(APP)/eval')).cases); \
	print('eval/test.sha256: OK' if d == f else 'eval/test.sha256: FAILED ' + d); raise SystemExit(d != f)"

eval-check: ## Local only, never in CI: the eval-marked tests, label-check and test-hash. No model call
	$(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket -q -m eval
	@$(MAKE) --no-print-directory label-check
	@$(MAKE) --no-print-directory test-hash

run: ## Check one bundle: make run BUNDLE=data/synthetic/bundle-08.json. Local model by default; REFGAP_PROVIDER=openrouter needs REFGAP_MODEL and ROUTER_API_KEY
	@test -n "$$AUDIT_HMAC_KEY" || { echo 'AUDIT_HMAC_KEY is not set. Run: export AUDIT_HMAC_KEY="$$(openssl rand -hex 32)"' >&2; exit 3; }
	@test -n "$$AUDIT_HMAC_KEY_ID" || { echo 'AUDIT_HMAC_KEY_ID is not set. Run: export AUDIT_HMAC_KEY_ID=k-1' >&2; exit 3; }
	uv run refgap check $(BUNDLE)

api: ## Start the local test API with Swagger on 127.0.0.1:8000 (local run with basic authentication: needs AUDIT_HMAC_KEY, AUDIT_HMAC_KEY_ID, REFGAP_API_USER, REFGAP_API_PASSWORD and Ollama; optional TLS pair REFGAP_TLS_CERT and REFGAP_TLS_KEY)
	@test -n "$$REFGAP_API_USER" && test -n "$$REFGAP_API_PASSWORD" || { echo "api_auth_missing: set REFGAP_API_USER and REFGAP_API_PASSWORD" >&2; exit 2; }
	REFGAP_AUTH_MODE=basic REFGAP_API_DOCS=on uv run refgap-api

demo-check: ## Run the 5 demo steps with a fake model; exit 0 when all pass
	bash scripts/demo_check.sh

ai-inventory: ## Kit AI inventory: make ai-inventory WRITE=1
	$(UV) python -m devkit_regcheck.ai_inventory $(if $(WRITE),--write,)

diagrams: ## Write the SVG diagrams of docs/diagrams from scripts/diagrams.py
	$(UV) python scripts/diagrams.py

bundle: web-build ## Zip the repo at REF (default HEAD) with the built site of web/dist into out/bundle.zip: make bundle REF=v1.1.0
	$(UV) python scripts/site_bundle.py --ref $(or $(REF),HEAD)

web-setup: ## Install the locked web tools from web/pnpm-lock.yaml
	pnpm --dir web install --frozen-lockfile

web-data: ## Write the site data as JSON and CSV into web/src/data
	$(UV) python scripts/site_export.py

web-build: web-data ## Build the Astro site into web/dist
	pnpm --dir web run build

web-lint: ## ESLint, Stylelint, Prettier check and astro check of web/
	pnpm --dir web run lint

web-test: ## Vitest of web/ with a coverage gate of 85 percent
	pnpm --dir web test

web-verify: web-build pii-scan ## Build the site, scan the repo and web/dist for PII, then check the CSP and the inline code of each page
	$(UV) python scripts/dist_pii.py
	$(UV) python scripts/csp_check.py

web-e2e: web-build ## Playwright: axe, the CSP and Trusted Types check, the behaviours, the JS budget and the visual baselines of each page
	pnpm --dir web run e2e $(E2E_ARGS)

.PHONY: web-e2e-changed
web-e2e-changed: ## Playwright on the @page: and @ds: tags of out/plan.json: all when the plan is full or missing, none when it selects no tag
	@sel="$$($(UV) python scripts/e2e_grep.py out/plan.json)"; \
	if [ "$$sel" = "none" ]; then echo "no e2e test selected"; \
	else $(MAKE) --no-print-directory web-build && \
	  if [ "$$sel" = "all" ]; then pnpm --dir web run e2e $(E2E_ARGS); \
	  else echo "e2e grep: $$sel"; pnpm --dir web exec playwright test --grep "$$sel" $(E2E_ARGS); fi; fi

ds-serve: web-data ## Build the site, serve web/dist on 127.0.0.1 and build again after a change: make ds-serve ARGS="--once"
	node web/packages/ui/cli/cli-serve.ts $(ARGS)

ds: ## The ds command of odere_ds on web/src: make ds ARGS="list", ARGS="show Badge --json", ARGS="check". See web/packages/ui/cli/AGENTS.md
	@cd web && node packages/ui/cli/cli-ds.ts $(ARGS)

web-pack-check: ## Pack odere_ds and build a fixture app against the tarball only
	bash scripts/web_pack_check.sh

.PHONY: hooks
hooks: ## Install the git hooks of lefthook.yml in this clone: pre-commit lints the staged files, pre-push runs make verify
	$(UV) lefthook install

.PHONY: plan
plan: ## Select the tests that a change can reach into out/plan.json: make plan [BASE=origin/main] [FULL=1]
	$(UV) python scripts/select_tests.py --base $(if $(filter command line environment,$(origin BASE)),$(BASE),origin/main) $(if $(FULL),--full)

.PHONY: lint-workflows
lint-workflows: ## actionlint and zizmor (offline) on .github/workflows. CI pins both by version and SHA-256
	@command -v actionlint >/dev/null || { echo "lint-workflows: actionlint not installed"; exit 1; }
	@command -v zizmor >/dev/null || { echo "lint-workflows: zizmor not installed"; exit 1; }
	actionlint
	zizmor --offline --no-progress .github/workflows

.PHONY: test-changed web-test-changed why verify
CHANGED_BASE = $(if $(filter command line environment,$(origin BASE)),$(BASE),origin/main)
PLAN_ARGS = BASE=$(CHANGED_BASE) $(if $(FULL),FULL=1)

test-changed: ## pytest on the python list of out/plan.json; on a subset diff-cover gates the changed lines at COV_MIN: make test-changed [BASE=origin/main] [FULL=1]
	@$(MAKE) --no-print-directory plan $(PLAN_ARGS)
	@sel="$$($(UV) python scripts/verify_run.py python)"; \
	if [ "$$sel" = "full" ]; then $(MAKE) --no-print-directory test; \
	elif [ "$$sel" = "none" ]; then echo "no Python test selected"; \
	else PYTEST_ADDOPTS="$$PYTEST_ADDOPTS -n $(PYTEST_WORKERS) --dist worksteal" $(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket \
	  --cov --cov-report=term --cov-report=xml:coverage.xml --cov-fail-under=0 -q -m "not eval" $$sel; rc=$$?; \
	  if [ $$rc -eq 5 ]; then echo "no Python test collected"; exit 0; fi; \
	  test $$rc -eq 0 && $(UV) diff-cover coverage.xml --compare-branch=$(CHANGED_BASE) --fail-under=$(COV_MIN); fi

web-test-changed: ## Vitest on the web files that changed since BASE; all of Vitest when a file outside web/ selects it; skip when none; make web-test when the plan is full
	@$(MAKE) --no-print-directory plan $(PLAN_ARGS) >/dev/null
	@sel="$$($(UV) python scripts/verify_run.py vitest)"; \
	if [ "$$sel" = "full" ]; then $(MAKE) --no-print-directory web-test; \
	elif [ "$$sel" = "skip" ]; then echo "no Vitest test selected"; \
	elif [ "$$sel" = "all" ]; then echo "a file outside web/ selects Vitest: run all, no coverage gate"; pnpm --dir web exec vitest run; \
	else pnpm --dir web exec vitest run --changed $(CHANGED_BASE) --passWithNoTests; fi

why: ## Print which tests one file selects and the rule why: make why FILE=src/validate/core.py
	@test -n "$(FILE)" || { echo "why: set FILE=<path>" >&2; exit 2; }
	@$(UV) python scripts/verify_run.py why "$(FILE)" --base $(CHANGED_BASE)

verify: ## One command for agents: the cheap lints in full, the tests that the change can reach, and a table of the steps: make verify [BASE=origin/main] [FULL=1] [E2E=0]
	@$(UV) python scripts/verify_run.py run --base $(CHANGED_BASE) $(if $(FULL),--full) $(if $(filter 0,$(E2E)),--no-e2e)
