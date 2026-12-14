#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo"
read -r -a python <<< "${PYTHON:-uv run python}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export DEMO_ROOT="${DEMO_ROOT:-$repo}"
export DEMO_AUDIT="${DEMO_AUDIT:-$work/audit.jsonl}"
export AUDIT_HMAC_KEY="${AUDIT_HMAC_KEY:-demo-key-not-a-secret}"
export AUDIT_HMAC_KEY_ID="${AUDIT_HMAC_KEY_ID:-k-demo}"
export REFGAP_API_USER="${REFGAP_API_USER:-demo-user}"
export REFGAP_API_PASSWORD="${REFGAP_API_PASSWORD:-demo-password-not-a-secret}"
unset ANTHROPIC_API_KEY OPENAI_API_KEY OPENROUTER_API_KEY ROUTER_API_KEY

"${python[@]}" - <<'PY'
import json
import os
import re
import sys
from pathlib import Path

from cli import main
from rules import CHECKLIST_PATH

ROOT = Path(os.environ["DEMO_ROOT"])
AUDIT = os.environ["DEMO_AUDIT"]
FENCED = re.compile(r"<untrusted_referral>\n(.*)\n</untrusted_referral>", re.DOTALL)
SENTENCE = re.compile(r"[^.?!]+[.?!]")


def first(sentences, *words):
    return next((s for s in sentences if any(w in s for w in words)), None)


def item(element, status, quote):
    return {"element": element, "status": status, "quote": quote}


def fake_reply(prompt):
    text = FENCED.findall(prompt)[-1]
    sentences = [s.strip() for s in SENTENCE.findall(text)]
    question = first([s for s in sentences if s.endswith("?")], "?") or first(sentences, "Please assess")
    meds = first(sentences, "Medication:")
    no_meds = first(sentences, "No regular medication")
    usual = first(sentences, "Usual")
    ecg = first(sentences, "ECG", "EKG")
    items = [
        item("clinical_question", "present", question) if question else item("clinical_question", "missing", None),
        item("current_medication", "present", meds) if meds
        else item("current_medication", "stated_absent", no_meds) if no_meds
        else item("current_medication", "unclear", usual) if usual
        else item("current_medication", "missing", None),
        item("ecg", "stated_absent", ecg) if ecg and "not done" in ecg
        else item("ecg", "unclear", ecg) if ecg and "as usual" in ecg
        else item("ecg", "present", ecg) if ecg
        else item("ecg", "missing", None),
        item("recent_labs", "missing", None),
    ]
    return json.dumps({"items": items})


class Fake:
    def __init__(self, host, down):
        self.host = host
        self.down = down

    def complete(self, text, timeout_s):
        if self.down:
            raise RuntimeError("model_error")
        return fake_reply(text)


def factory(down):
    return lambda name, entry, route: Fake(route.host, down)


def check(case, down=False):
    bundle = ROOT / "data" / "synthetic" / f"bundle-{case[-2:]}.json"
    args = ["check", str(bundle), "--audit", AUDIT,
            "--checklist", str(CHECKLIST_PATH), "--models", str(ROOT / "models.yaml")]
    printed = []
    code = main(args, factory=factory(down), out=printed.append)
    output = json.loads(printed[-1]) if printed else {}
    return code, output


def statuses(output):
    return {f["element"]: f["status"] for f in output.get("findings", [])}


def evidence(output, element):
    return next((f.get("evidence") for f in output.get("findings", []) if f["element"] == element), None)


def text(path):
    file = ROOT / path
    return file.read_text(encoding="utf-8") if file.exists() else ""


def step1():
    code8, out8 = check("case-08")
    code6, out6 = check("case-06")
    med, question = statuses(out8).get("current_medication"), statuses(out6).get("clinical_question")
    ok = code8 == 0 and code6 == 0 and med == "missing" and question == "unclear" and evidence(out6, "clinical_question")
    return ok, f"case-08,case-06 exit={max(code8, code6)} current_medication={med} clinical_question={question}"


def step2():
    code, out = check("case-17")
    med = statuses(out).get("current_medication")
    return code == 0 and med == "conflict", f"case-17 exit={code} current_medication={med}"


def step3():
    code, out = check("case-19")
    ecg = statuses(out).get("ecg")
    return code == 0 and ecg == "missing" and out.get("degraded") is False, f"case-19 exit={code} ecg={ecg}"


def step4():
    code, out = check("case-08", down=True)
    degraded = out.get("degraded") is True
    model = out.get("versions", {}).get("model")
    ok = code == 0 and degraded and model == "none"
    return ok, f"case-08 exit={code} degraded={str(degraded).lower()} model={model}"


def step5():
    after, before, evidence_file = text("eval/RESULTS.md"), text("eval/RESULTS.before.md"), text("eval/evidence.md")
    ok = "pass^5: 0.950" in after and "pass^5: 0.900" in before and "case-06" in evidence_file
    return ok, "eval/RESULTS.md pass^5=0.950 eval/RESULTS.before.md pass^5=0.900 failure=case-06"


def api_check():
    from fastapi.testclient import TestClient

    from api import create_app

    app = create_app(factory(False), env=os.environ, models=ROOT / "models.yaml", audit=Path(AUDIT))
    api = TestClient(app, raise_server_exceptions=False)
    body = (ROOT / "data" / "synthetic" / "bundle-08.json").read_bytes()
    media = {"content-type": "application/fhir+json"}
    refused = api.post("/v1/check", content=body, headers=media).status_code
    credential = (os.environ["REFGAP_API_USER"], os.environ["REFGAP_API_PASSWORD"])
    accepted = api.post("/v1/check", content=body, headers=media, auth=credential).status_code
    return refused == 401 and accepted == 200, f"no_credential={refused} credential={accepted}"


passed = 0
for number, step in enumerate((step1, step2, step3, step4, step5), 1):
    try:
        ok, detail = step()
    except (OSError, ValueError, KeyError) as error:
        ok, detail = False, f"error={type(error).__name__}"
    passed += bool(ok)
    print(f"demo-check: step {number} {detail} {'ok' if ok else 'FAIL'}")
print(f"demo-check: {passed} of 5 steps ok")
try:
    api_ok, api_detail = api_check()
except (OSError, ValueError, KeyError, ImportError) as error:
    api_ok, api_detail = False, f"error={type(error).__name__}"
print(f"demo-check: api {api_detail} {'ok' if api_ok else 'FAIL'}")
sys.exit(0 if passed == 5 and api_ok else 1)
PY
