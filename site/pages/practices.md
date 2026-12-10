---
description: "The site page of the engineering practices: the guardrails, the team situations, the signals, the developer experience and the questions of each role."
tags: [presentation, guardrails]
timestamp: 2026-12-10T15:00:00Z
---

# Engineering practices for IN-01

Five guardrails let the team use AI tools, and keep each change small, tested and owned by a person.

## Guardrails

1. **The author owns each line.** A person reviews each PR and owns the release.
2. **Small slices.** One PR has 300 changed lines or less, and one requirement.
3. **Tests first.** Each Must has a test or an eval threshold. A mutation score measures the tests.
4. **One model door.** A model call outside the gateway fails the check.
5. **No personal data.** Hooks and scans stop PII and secrets before a commit.

## The 4 team situations

| Role | Do | Worked if |
|---|---|---|
| Developer with large PRs | Talk in private first. Pair on the split of the next PR | The median PR goes below 300 lines in 4 weeks |
| Tester: who tests the tests | Another person writes the acceptance test. Run mutation tests | The mutation score stays at 80 % or more |
| UX designer: prototypes at customers | List each prototype. Pause each one with real data | No prototype with real data runs without a decision |
| Full-stack developer: a tool past the gateway | Treat it as an incident. Stop the calls. Tell security | 0 model calls outside the gateway |

## Signals

{{signals}}

## Developer experience

### Software development

- One gate command, `make check`, with one exit code.
- Outcome tests with a fake model, a fixed clock and no network.

### Agentic development

- Code decides each fact. The model only finds text.
- Evidence, not claims: each number has its command.
- Feature folders, as in a Unix tree: one feature is one folder with its code, tests, docs and `AGENTS.md`. An agent changes one folder, so a change has a small blast radius.
- A `TODO.md` in each folder collects the next improvements, with their evidence.
- No comments in code. A comment can go out of date and mislead the next agent. Names, tests and the `TODO.md` hold that text.

### Observability

- Logs and traces with codes only, never referral text.
- One random check ID across the header, the audit line and the log. A failed audit write gives no result.

### How the rules are enforced

- Hooks block a bad edit before it lands.
- Lints and tests in `make check` block a bad commit.

### How easy it is to use

- 4 tools to install, then `make setup`.
- One page, `AGENTS.md`, holds the 14 hard rules.

### The marketplace and the skills

- The kit installs the rules, hooks and skills with one command.
- Each team gets the same reviewer, tester and regulation checks.

### Context layers in AGENTS.md

- An agent reads the root rules, then only the folder it changes.
- This keeps the context small and on topic.

### Frontmatter

- Each Markdown file starts with a description, tags and a timestamp.
- An agent finds the right file from the description, without a full read.

## FAQ

{{faq}}

## Read more

- [The guardrails in full](../../docs/guardrails.md)
- [The developer experience in full](../../docs/dx.md)
- [The FAQ](../../docs/faq.md)
