---
description: "The site part of the engineering practices: the guardrails, the team situations, the signals and the developer experience."
tags: [presentation, guardrails]
timestamp: 2026-12-10T15:00:00Z
---

# Engineering practices for IN-01

Five guardrails let the team use AI tools, and keep each change small, tested and owned by a person.

## Guardrails

1. **The author owns each line.** A person reviews each PR and owns the release.
2. **Small iterations.** Work goes in short steps with small commits. One PR has one requirement and 300 changed lines or less.
3. **Tests first.** Each Must has a test or an eval threshold. A mutation score measures the tests.
4. **One model door.** A model call outside the gateway fails the check.
5. **No personal data.** Hooks and scans stop PII and secrets before a commit.

## The 4 team situations

| Role | Do | Worked if |
|---|---|---|
| Senior developer with large PRs | Talk in private first. Pair on the split of the next PR | The median PR goes below 300 lines in 4 weeks |
| Tester: who tests the tests | Another person writes the acceptance test. Run mutation tests | The mutation score stays at 80 % or more |
| UX designer: prototypes at customers | List each prototype. Pause each one with real data | No prototype with real data runs without a decision |
| Full-stack developer: a tool past the gateway | Treat it as an incident. Stop the calls. Tell security | 0 model calls outside the gateway |

## Signals

{{signals}}

## Developer experience

### Software development

- **One gate:** `make check` runs each check and gives one exit code.
- **Outcome tests:** a fake model, a fixed clock and no network.

### Agentic development

- **Code before model:** code decides each fact. The model only finds text.
- **Evidence, not claims:** each number has its command.
- **Feature folders:** as in a Unix tree, one feature is one folder with its code, tests, docs and `AGENTS.md`. An agent changes one folder, so a change has a small blast radius.
- **TODO files:** a `TODO.md` in each folder collects the next improvements, with their evidence.
- **No comments in code:** a comment can go out of date and mislead the next agent. Names, tests and the `TODO.md` hold that text.

### Observability

- Logs and traces with codes only, never referral text.
- One random check ID across the header, the audit line and the log. A failed audit write gives no result.

### How the rules are enforced

- **Hooks:** block a bad edit before it lands.
- **Lints and tests:** `make check` blocks a bad commit.

### How easy it is to use

- **Short setup:** 4 tools to install, then `make setup`.
- **One rule page:** `AGENTS.md` holds the 14 hard rules.

### The marketplace and the skills

- **One install:** the kit installs the rules, hooks and skills with one command.
- **Same checks for each team:** the same reviewer, tester and regulation checks.

### Context layers in AGENTS.md

- **Layered reading:** an agent reads the root rules, then only the folder it changes.
- **Small context:** the agent reads only what is on topic.

### Frontmatter

- **Metadata first:** each Markdown file starts with a description, tags and a timestamp.
- **Fast search:** an agent finds the right file from the description, without a full read.
