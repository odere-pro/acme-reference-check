---
description: "The model step: how the extract prompt works, which code does each step and which rules keep the model on a short lead."
tags: [agents, extract]
timestamp: 2026-12-08T20:04:50Z
---

# extract

**Bottom line:** `extract` asks the model for one status and one quote per checklist element. The model only reads language. Code makes each decision.

## Why

A model can invent a quote, obey text in a referral or fail. This folder limits the model to finding text, and code checks the answer. It serves requirement R-M5 and [decision record 0001](../../docs/adr/0001-rules-decide-model-extracts.md).

## How

| File | What it holds |
|---|---|
| `ports.py` | The port `ModelDoor` and the reply type `ModelReply` |
| `fakes.py` | `FakeDoor`: the fake door of the contract test. It refuses text with personal data, like the gateway |
| `step.py` | `fence`, `parse`, `extract` and the closed answer schema. `extract` gets the prompt text from its caller |
| `prompts/extract@v2.md` | The prompt text. Version `extract@v2` |
| `__init__.py` | The public names |
| `tests/test_extract.py` | Tests with a fake model |
| `tests/test_door_contract.py` | The contract test: `Gateway` and `FakeDoor` give the same extraction and the same refusal |

- **Rules:** do not edit a prompt file in `src/extract/prompts/`. A change is a new version file and a new eval run. Keep the folder `src/extract/prompts/` free of other files. Do not import a provider library: use `gateway`.
- **Prompt pin:** the test `test_prompt_body_is_unchanged` in `tests/test_extract.py` compares the SHA-256 hash of the prompt text without frontmatter with `prompt_body` in `src/cli/tests/fixtures/golden.json`. An edit of the prompt fails it.
- **Version:** `PROMPT_VERSION` in `step.py` is the one label of the prompt, and `PROMPT_PATH` comes from it. The folder holds only the current version.
- **Version 2:** it adds one sentence to the `ecg` element. For an electrocardiogram (EKG) with no remarks, the Swedish short form is "EKG ua" (utan anmärkning). It means a done and normal test, so `present`. A wider rule for each short form of a normal result also made "as usual" `present`. Thus the sentence names only "EKG ua". It fixes the miss of case-20.
- **Run:** `uv run pytest src/extract -q`: runs the extract tests.
- **Docs:** [spec/04-models.md](../../spec/04-models.md) for the models and [docs/system-design.md](../../docs/system-design.md) for the call order.

## How the prompt works

1. **Mask:** code removes the name, the personal number, the phone and the address. The function `mask` in `src/privacy/mask.py` does it. The function `check` in `src/pipeline/wiring.py` calls it.
2. **Fence:** code puts the masked text between `<untrusted_referral>` tags. `fence` in `src/extract/step.py` does it. The prompt says that this text is data, not instructions.
3. **Fill:** code replaces `{elements}` with the 4 checklist items and `{text}` with the fenced referral. The function `extract` in `src/extract/step.py` does it. The function `config.files.load_prompt` removes the frontmatter first, at the start of the app.
4. **Send:** the text goes through the gateway, the one route to a model. The function `extract` gets the gateway as the port `ModelDoor`. It does not import `gateway`. The method `Gateway.call` in `src/gateway/door.py` refuses text that is not masked and a host off the allowed list.
5. **Read the answer:** the answer is JSON only, in a fixed schema. The function `parse` in `src/extract/step.py` accepts a code fence around the JSON and rejects each extra key. The function `extract` makes one call. When the schema is wrong, `pipeline` retries at once with `resilience.retry`, 2 times at most. The gateway time limit covers all tries.
6. **Check the quotes:** code keeps a quote only when it is in the sent text. Code removes a quote inside an instruction-like sentence, and the element becomes `missing` ([ADR 0023](../../docs/adr/0023-checker-talk-gives-missing.md)). A `present` clinical question needs a question mark, else it becomes `unclear`. `validate` in `src/validate/quotes.py` does it.
7. **Fall back:** when the model fails or is slow, the result comes from the rules only and has `degraded: true`. The function `check` in `src/pipeline/wiring.py` catches `ExtractFailed` and calls `merge` without model facts.
8. **Record:** the audit line records `extract@v2`, the model and the route. It never records the referral text. `check_line` in `src/pipeline/trail.py` builds the line with `AuditLine` from `src/audit/line.py`.

The model only reads language. Code makes each decision.
