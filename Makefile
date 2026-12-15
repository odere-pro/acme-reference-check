.DEFAULT_GOAL := help
SHELL := /bin/bash
UV := uv run
APP ?= .
REG ?= all
BASE ?= HEAD
COV_MIN ?= 85
RUNS ?= 5
BUNDLE ?= data/synthetic/bundle-08.json
EVAL_MODEL ?= $(or $(MODEL),local/gemma4:e4b-mlx)
SAFE_ENV := env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u OPENROUTER_API_KEY -u ROUTER_API_KEY -u REFGAP_PROVIDER -u REFGAP_MODEL

.PHONY: help setup fmt lint type test test-fast test-model check diagrams \
        lint-code lint-tests lint-style lint-structure lint-layers pii-scan secrets docs slice-check mutation \
        route regcheck verify eval label-check test-hash ai-inventory demo-check api run \
        site bundle web-setup web-data web-build web-lint web-test web-verify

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

test: ## Offline tests with a coverage gate; no sockets, no model keys
	$(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket --cov --cov-report=term --cov-fail-under=$(COV_MIN) -q

test-fast: ## Offline tests, stop at the first failure, no coverage
	$(SAFE_ENV) $(UV) pytest --disable-socket --allow-unix-socket -x -q

test-model: ## End-to-end tests with the real local model (opt-in, needs Ollama)
	$(SAFE_ENV) REFGAP_MODEL_TESTS=1 $(UV) pytest -m model src/cli/tests/test_e2e_model.py -q

check: lint lint-code lint-tests lint-style lint-structure lint-layers type test web-lint web-test pii-scan web-verify secrets docs ai-inventory ## The one gate before every commit and in CI
	@$(MAKE) --no-print-directory regcheck REG=all

lint-code: ## Kit lint: no comments in Python code and web code; no comment line other than the shebang in a tracked shell file
	$(UV) python -m devkit_lints.lint_code
	$(UV) python scripts/web_comments.py
	@files="$$(git ls-files '*.sh')"; test -z "$$files" || awk 'FNR == 1 && /^#!/ { next } /^[[:space:]]*#/ { print FILENAME ":" FNR ": comment line in shell code"; found = 1 } END { exit found }' $$files

lint-structure: ## Structure lint: AGENTS.md files, tests folders, TODO.md files, the prompts folder, no old folders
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

docs: ## Spec linter on the requirement, spec, decision, architecture and slide files
	$(UV) python scripts/spec_lint.py --ids spec/01-requirements.md
	$(UV) python scripts/spec_lint.py --ids spec/02-compiled-spec.md
	$(UV) python scripts/spec_lint.py --decisions spec/02-decisions.md
	$(UV) python scripts/spec_lint.py --sources docs/architecture.md
	$(UV) python scripts/spec_lint.py --slides docs/presentation/slides.md
	$(UV) python scripts/md_frontmatter.py check

slice-check: ## Kit slice check: make slice-check BASE=origin/main REPORT=1
	$(UV) python -m devkit_lints.slice_check --base $(BASE) $(if $(REPORT),--report,)

mutation: ## Kit mutation score of the app (slow, not in check)
	$(UV) python -m devkit_lints.mutation --app $(APP); rc=$$?; \
	$(UV) python scripts/md_frontmatter.py restore docs/mutation.md; rm -rf mutants; exit $$rc

route: ## Kit router: pick the regulation documents
	$(UV) python -m devkit_regcheck route --app $(APP)

regcheck: ## Kit regulation checks: make regcheck REG=all STRICT=1. At stage scaffold a FAIL is reported, not gated
	@stage=$$(awk '/^stage:/ {print $$2}' spec/regulations.yaml); \
	$(UV) python -m devkit_regcheck --reg $(REG) --app $(APP) $(if $(STRICT),--strict,); rc=$$?; \
	if [ $$rc -eq 1 ] && [ "$$stage" = scaffold ]; then \
	  echo "regcheck: stage scaffold in spec/regulations.yaml; FAIL rows are open work, not a gate"; exit 0; fi; \
	exit $$rc

verify: ## Kit acceptance trace: requirement to test to status. STRICT=1 fails on an unapproved Must
	$(UV) python -m devkit_worklog.acceptance --app $(APP) $(if $(STRICT),--strict,)

eval: ## Kit eval, opt-in, uses tokens: make eval TASK=<mod:fn> BASELINE=<mod:fn> SCORER=<mod:fn> NOTES=<mod:fn> RUNS=5
	EVAL_COMMIT=$$(git rev-parse --short HEAD) PYTHONPATH=eval $(UV) python -m devkit_evals.run --app $(APP) --task $(TASK) --runs $(RUNS) --warm-up \
	  $(if $(BASELINE),--baseline $(BASELINE),) $(if $(SCORER),--scorer $(SCORER),) $(if $(NOTES),--notes $(NOTES),) \
	  --model $(EVAL_MODEL) --route $(firstword $(subst /, ,$(EVAL_MODEL))) \
	  --models $(or $(MODELS),models.yaml)
	$(UV) python scripts/md_frontmatter.py restore $(APP)/eval/RESULTS.md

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

run: ## Check one bundle: make run BUNDLE=data/synthetic/bundle-08.json. Local model by default; REFGAP_PROVIDER=openrouter needs REFGAP_MODEL and ROUTER_API_KEY
	@test -n "$$AUDIT_HMAC_KEY" || { echo 'AUDIT_HMAC_KEY is not set. Run: export AUDIT_HMAC_KEY="$$(openssl rand -hex 32)"' >&2; exit 3; }
	uv run refgap check $(BUNDLE)

api: ## Start the local test API with Swagger on 127.0.0.1:8000 (needs AUDIT_HMAC_KEY and Ollama)
	uv run refgap-api

demo-check: ## Run the 5 demo steps of docs/presentation/demo.md with a fake model; exit 0 when all pass
	bash scripts/demo_check.sh

ai-inventory: ## Kit AI inventory: make ai-inventory WRITE=1
	$(UV) python -m devkit_regcheck.ai_inventory $(if $(WRITE),--write,)

diagrams: ## Write the SVG diagrams of docs/diagrams from scripts/diagrams.py
	$(UV) python scripts/diagrams.py

site: ## Build the presentation site into site/ from the repo files
	$(UV) python scripts/build_site.py

bundle: ## Zip the repo at REF (default HEAD) with the built site into out/bundle.zip: make bundle REF=v1.1.0
	$(UV) python scripts/site_bundle.py --ref $(or $(REF),HEAD)

web-setup: ## Install the locked web tools from web/package-lock.json
	npm --prefix web ci

web-data: ## Write the site data as JSON and CSV into web/src/data
	$(UV) python scripts/site_export.py

web-build: web-data ## Build the Astro site into web/dist
	npm --prefix web run build

web-lint: ## ESLint, Stylelint, Prettier check and astro check of web/
	npm --prefix web run lint

web-test: ## Vitest of web/ with a coverage gate of 85 percent
	npm --prefix web test

web-verify: web-build pii-scan ## Build the site, scan for PII, then check the CSP and the inline code of each page
	$(UV) python scripts/csp_check.py
