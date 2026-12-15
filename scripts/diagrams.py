from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from dataclasses import dataclass
from html import escape
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
OUT = ROOT / "docs" / "diagrams"
NS = "http://www.w3.org/2000/svg"
PAD = 14
TITLE_SIZE, LINE_SIZE, LINE_GAP = 13, 12, 18
STYLES = {
    "ehr": ("#8aa3b8", "#ffffff", False),
    "svc": ("#6fa784", "#ffffff", False),
    "ai": ("#b19cd0", "#f6f1fb", False),
    "ext": ("#c9d3dc", "#ffffff", False),
    "fail": ("#d68b84", "#fff6f5", True),
    "note": ("#c9d3dc", "#f7f8f9", False),
}
FONT = "system-ui, -apple-system, Segoe UI, sans-serif"
INK, MUTED, LINE, RED = "#1d1f21", "#5c6166", "#4a5560", "#b3261e"


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float
    title: str
    lines: tuple[str, ...] = ()
    style: str = "svc"


def text_width(text: str, size: int, bold: bool = False) -> float:
    return len(text) * size * (0.62 if bold else 0.58)


def padding(box: Box) -> float:
    widths = [text_width(box.title, TITLE_SIZE, True)] + [text_width(t, LINE_SIZE) for t in box.lines]
    height = TITLE_SIZE + LINE_GAP * len(box.lines)
    return min((box.w - max(widths)) / 2, (box.h - height) / 2)


def box_svg(box: Box) -> str:
    stroke, fill, dash = STYLES[box.style]
    dashed = ' stroke-dasharray="5 4"' if dash else ""
    cx = box.x + box.w / 2
    top = box.y + box.h / 2 - LINE_GAP * len(box.lines) / 2 + 4
    out = [
        f'<rect x="{box.x}" y="{box.y}" width="{box.w}" height="{box.h}" rx="8" '
        f'fill="{fill}" stroke="{stroke}"{dashed}/>',
        f'<text x="{cx}" y="{top}" text-anchor="middle" font-weight="600">{escape(box.title)}</text>',
    ]
    for i, line in enumerate(box.lines, 1):
        y = top + LINE_GAP * i
        out.append(
            f'<text x="{cx}" y="{y}" text-anchor="middle" fill="{MUTED}" font-size="{LINE_SIZE}">{escape(line)}</text>'
        )
    return "\n".join(out)


def frame(width: int, height: int, title: str, body: str) -> str:
    arrow = '<path d="M0 0L10 5L0 10z" fill="{0}"/>'
    marks = "".join(
        f'<marker id="{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse">{arrow.format(c)}</marker>'
        for n, c in (("a", LINE), ("r", RED))
    )
    return (
        f'<svg xmlns="{NS}" viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="{TITLE_SIZE}" '
        f'fill="{INK}" role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
        f'<defs>{marks}</defs>\n<rect width="{width}" height="{height}" fill="#ffffff"/>\n{body}\n</svg>\n'
    )


def paths(items: list[str], red: bool = False, dash: bool = False) -> str:
    color, mark = (RED, "r") if red else (LINE, "a")
    style = ' stroke-dasharray="6 4"' if dash or red else ""
    inner = "".join(f'<path d="{d}"/>' for d in items)
    return f'<g fill="none" stroke="{color}" stroke-width="1.6" marker-end="url(#{mark})"{style}>{inner}</g>'


def labels(items: list[tuple[float, float, str]], color: str = LINE) -> str:
    inner = "".join(f'<text x="{x}" y="{y}">{escape(t)}</text>' for x, y, t in items)
    return f'<g font-size="{LINE_SIZE}" fill="{color}">{inner}</g>'


def group(x: int, y: int, w: int, h: int, title: str, stroke: str, fill: str) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}"/>'
        f'<text x="{x + 16}" y="{y + 26}" font-weight="700" font-size="15">{escape(title)}</text>'
    )


TARGET = (
    Box(40, 86, 250, 64, "GP signs a draft referral", ("The GP can always send",), "ehr"),
    Box(40, 176, 250, 64, "Sign hook", ("CDS Hooks order-sign, assumed",), "ehr"),
    Box(40, 256, 250, 90, "FHIR R4 API", ("ServiceRequest, Patient,", "Observation, Medication"), "ehr"),
    Box(40, 360, 250, 64, "Findings card", ("Each gap with its evidence",), "ehr"),
    Box(40, 440, 250, 64, "EHR AuditEvent", ("One for each read (PDL)",), "ehr"),
    Box(388, 86, 210, 64, "Adapter", ("FHIR bundle to referral",)),
    Box(618, 86, 210, 64, "Rules and record", ("Checklist, labs, medicines",)),
    Box(388, 176, 210, 64, "Mask", ("Personal data stops here",)),
    Box(388, 266, 210, 64, "Validate", ("Each quote is in the text",)),
    Box(618, 266, 210, 64, "Merge", ("Code decides each status",)),
    Box(618, 356, 210, 62, "Rules-only result", ("degraded: true",), "fail"),
    Box(388, 440, 440, 64, "Audit line", ("IDs, codes, counts, hashes. No referral text",)),
    Box(900, 40, 250, 86, "Lab system", ("HL7 v2 to an integration", "engine, then FHIR"), "ext"),
    Box(900, 150, 250, 116, "AI Gateway", ("The only exit to a model", "Host allowlist and key", "10 s limit"), "ai"),
    Box(900, 300, 250, 64, "Model", ("Status and exact quote only",), "ai"),
    Box(900, 440, 250, 64, "Monitoring", ("Counts only",), "ext"),
)


def target() -> str:
    body = [
        group(20, 40, 290, 480, "EHR (Acme)", "#c9d3dc", "#f3f6f9"),
        group(368, 40, 480, 480, "Check service (this prototype)", "#9cc9ad", "#eef6f1"),
        *(box_svg(b) for b in TARGET),
        paths(
            [
                "M165 150V174",
                "M290 208H336V108H386",
                "M290 290H352V128H386",
                "M598 118H616",
                "M493 150V174",
                "M598 208H898",
                "M1025 266V298",
                "M900 344H493V332",
                "M598 298H616",
                "M723 150V264",
                "M618 314H608V392H292",
                "M828 300H840V472H830",
            ]
        ),
        paths(["M828 488H898", "M1025 40V26H322V316H292", "M40 300H30V472H38"], dash=True),
        paths(["M900 245H870V387H830", "M723 356V332"], red=True),
        labels([(296, 284, "GP token"), (740, 202, "masked text only"), (300, 386, "findings")]),
        labels([(560, 20, "lab results as FHIR Observation")]),
        f'<text x="878" y="300" fill="{RED}" font-size="{LINE_SIZE}" transform="rotate(90 878 300)">fallback</text>',
    ]
    return frame(1170, 540, "Target product: the referral gap check inside the EHR", "\n".join(checked(TARGET, body)))


@dataclass(frozen=True)
class Message:
    src: int
    dst: int
    label: str
    red: bool = False


@dataclass(frozen=True)
class Note:
    lane: int
    title: str
    lines: tuple[str, ...] = ()
    style: str = "note"


Step = Message | Note
LANE_TOP, HEAD_H, ROW_H, LABEL_GAP = 20, 62, 42, 8


def checked(boxes: tuple[Box, ...] | list[Box], body: list[str]) -> list[str]:
    for box in boxes:
        if padding(box) < PAD:
            raise ValueError("too little padding in the box", box.title, round(padding(box), 1), PAD)
    return body


def note_box(step: Note, x: float, y: float) -> Box:
    width = max([text_width(step.title, TITLE_SIZE, True)] + [text_width(t, LINE_SIZE) for t in step.lines])
    w = round(width + 2 * (PAD + 6))
    h = TITLE_SIZE + LINE_GAP * len(step.lines) + 2 * (PAD + 4)
    return Box(x - w / 2, y, w, h, step.title, step.lines, step.style)


def message_svg(step: Message, xs: list[float], y: float) -> tuple[str, str]:
    x1, x2 = xs[step.src], xs[step.dst]
    width = text_width(step.label, LINE_SIZE)
    if width > abs(x2 - x1) - 2 * LABEL_GAP:
        raise ValueError("the label is wider than the space between its lanes", step.label)
    end = x2 - 3 if x2 > x1 else x2 + 3
    mid, color = (x1 + x2) / 2, RED if step.red else INK
    label = (
        f'<rect x="{mid - width / 2 - 4}" y="{y - 20}" width="{width + 8}" height="16" fill="#ffffff"/>'
        f'<text x="{mid}" y="{y - 7}" text-anchor="middle" font-size="{LINE_SIZE}" fill="{color}">'
        f"{escape(step.label)}</text>"
    )
    return paths([f"M{x1} {y}H{end}"], red=step.red), label


def sequence(title: str, lanes: tuple[tuple[str, str, str], ...], steps: tuple[Step, ...], gap: int) -> str:
    xs = [20 + gap * i + gap / 2 for i in range(len(lanes))]
    heads = [
        Box(x - (gap - 20) / 2, LANE_TOP, gap - 20, HEAD_H, t, (s,), st)
        for x, (t, s, st) in zip(xs, lanes, strict=True)
    ]
    notes: list[Box] = []
    lines: list[str] = []
    y: float = LANE_TOP + HEAD_H + 40
    for step in steps:
        if isinstance(step, Message):
            lines.extend(message_svg(step, xs, y))
            y += ROW_H
        else:
            notes.append(note_box(step, xs[step.lane], y - 14))
            y += notes[-1].h + 14
    height = round(y + 6)
    life = "".join(f'<path d="M{x} {LANE_TOP + HEAD_H}V{height - 10}"/>' for x in xs)
    body = [
        f'<g stroke="#c9d3dc" stroke-dasharray="4 4">{life}</g>',
        *lines,
        *(box_svg(b) for b in notes + heads),
    ]
    return frame(40 + gap * len(lanes), height, title, "\n".join(checked(heads + notes, body)))


FLOW_LANES = (
    ("EHR", "GP signs", "ehr"),
    ("Adapter", "FHIR to referral", "svc"),
    ("Rules", "checklist, record", "svc"),
    ("Mask", "personal data out", "svc"),
    ("AI Gateway", "one model door", "ai"),
    ("Model", "no tools", "ai"),
    ("Merge", "code decides", "svc"),
    ("Audit log", "no free text", "svc"),
)
FLOW = (
    Message(0, 1, "FHIR R4 bundle"),
    Message(1, 2, "record, checklist"),
    Message(1, 3, "referral text"),
    Message(3, 4, "masked text only"),
    Message(4, 5, "text + extract@v1"),
    Message(5, 4, "status + quote"),
    Message(4, 6, "proposals"),
    Note(6, "Validate", ("each quote is in the sent text",)),
    Message(2, 6, "rule findings, lab age"),
    Message(6, 0, "findings card, one per element"),
    Message(6, 7, "IDs, counts, hashes"),
)
FALLBACK_LANES = (
    ("EHR", "GP signs", "ehr"),
    ("Check service", "rules first", "svc"),
    ("AI Gateway", "10 s hard limit", "ai"),
    ("OpenRouter", "6 s, if chosen", "ai"),
    ("Local model", "rest of the 10 s", "ai"),
)
FALLBACK = (
    Message(0, 1, "sign: check the draft"),
    Note(1, "Rules and record check", ("code finds the gaps",)),
    Message(1, 2, "masked text"),
    Message(2, 3, "extract call"),
    Message(3, 2, "time-out, error, bad JSON", red=True),
    Note(2, "Retry, breaker", ("inside the 10 s limit",)),
    Message(2, 4, "fallback call"),
    Message(4, 2, "time-out, error, bad JSON", red=True),
    Message(2, 1, "fault, no proposals", red=True),
    Note(1, "Rules-only result", ("degraded: true",), "fail"),
    Message(1, 0, "findings card"),
    Note(0, "GP can still send", ("the send is never blocked",), "ehr"),
)
PIPELINE = (
    Box(40, 86, 260, 86, "Each commit", ("make check: the one gate", "the same command as CI")),
    Box(
        40,
        230,
        260,
        128,
        "Owner only, not in CI",
        ("make eval: real model, 5 runs", "make test-model: real model", "make mutation: slow"),
        "ai",
    ),
    Box(380, 86, 340, 86, "ci / check", ("make check: lint, types, tests", "fake model, no network, no keys")),
    Box(380, 196, 340, 86, "ci / privacy", ("make pii-scan and gitleaks", "no .env and no .docx in git")),
    Box(800, 86, 330, 64, "Squash merge to main", ("CI green and a person approves",), "ehr"),
    Box(800, 176, 330, 86, "pages workflow", ("runs ci again, then make site", "and make pii-scan on the site"), "ehr"),
    Box(800, 288, 330, 64, "GitHub Pages", ("this site",), "ext"),
)


def pipeline() -> str:
    body = [
        group(20, 40, 300, 340, "This computer", "#c9d3dc", "#f3f6f9"),
        group(360, 40, 380, 340, "GitHub: each pull request", "#9cc9ad", "#eef6f1"),
        group(780, 40, 370, 340, "GitHub: main", "#c9d3dc", "#f3f6f9"),
        *(box_svg(b) for b in PIPELINE),
        paths(
            [
                "M300 129H378",
                "M340 129V239H378",
                "M720 129H760V118H798",
                "M720 239H760V118",
                "M965 150V174",
                "M965 262V286",
            ]
        ),
        labels([(310, 120, "push")]),
    ]
    return frame(1170, 400, "CI/CD: which check runs where", "\n".join(checked(PIPELINE, body)))


MODULES = (
    Box(40, 78, 350, 64, "cli", ("refgap check, exit codes",)),
    Box(430, 78, 350, 64, "api", ("local HTTP API, basic auth, TLS",)),
    Box(40, 218, 740, 64, "pipeline", ("wiring, retry and fallback chain, metrics table, service.run",)),
    Box(40, 358, 175, 64, "bundle", ("FHIR to referral",)),
    Box(228, 358, 175, 64, "audit", ("the audit line",)),
    Box(416, 358, 175, 64, "config", ("settings and policies",)),
    Box(604, 358, 175, 64, "gateway", ("one model door",), "ai"),
    Box(40, 498, 115, 64, "kernel", ("codes, clock",)),
    Box(165, 498, 115, 64, "privacy", ("the mask",)),
    Box(290, 498, 115, 64, "rules", ("checklist",)),
    Box(415, 498, 115, 64, "extract", ("model step",)),
    Box(540, 498, 115, 64, "validate", ("quote check",)),
    Box(665, 498, 115, 64, "merge", ("one finding",)),
    Box(840, 86, 290, 110, "observe", ("log events, traces, metrics", "model_step", "library: opentelemetry"), "ext"),
    Box(840, 236, 290, 110, "secure", ("host and route checks", "body limits", "basic auth, TLS pair"), "ext"),
    Box(
        840,
        386,
        290,
        110,
        "resilience",
        ("time limit, retry, backoff", "circuit breaker", "fallback helper first_good"),
        "ext",
    ),
)


def modules() -> str:
    body = [
        group(20, 40, 780, 120, "Entry points", "#c9d3dc", "#f3f6f9"),
        group(20, 180, 780, 120, "Composition root", "#9cc9ad", "#eef6f1"),
        group(20, 320, 780, 120, "Boundary", "#9cc9ad", "#eef6f1"),
        group(20, 460, 780, 120, "Core: imports no operations module", "#9cc9ad", "#eef6f1"),
        group(820, 40, 330, 540, "Operations layer (ADR 0013)", "#c9d3dc", "#f3f6f9"),
        *(box_svg(b) for b in MODULES),
        paths(["M215 142V216", "M605 142V216", "M410 282V356", "M410 422V496"]),
        paths(["M780 110H818", "M780 250H818", "M779 390H818"], dash=True),
        labels([(784, 100, "use")]),
        labels(
            [
                (840, 512, "Imports no package of this app."),
                (840, 530, "A project can copy each folder."),
                (840, 548, "Its codes are members of kernel.Code."),
                (840, 566, "kernel clocks match its Clock protocol."),
            ],
            MUTED,
        ),
    ]
    return frame(1170, 600, "Module layout: the features and the operations layer", "\n".join(checked(MODULES, body)))


CALL_LANES = (
    ("Auth middleware", "secure/auth.py", "ehr"),
    ("Composition root", "pipeline/service.py", "svc"),
    ("Fallback chain", "pipeline/wiring.py", "svc"),
    ("Retry, breaker", "resilience/", "ext"),
    ("One model door", "gateway/door.py", "ai"),
    ("Time limit", "resilience/limit.py", "ext"),
    ("Model", "gateway/clients.py", "ai"),
)
CALL = (
    Note(0, "BasicAuth.check", ("401 when wrong, no audit",)),
    Message(0, 1, "bundle"),
    Message(1, 2, "_extract"),
    Message(2, 3, "first_good, then retry"),
    Message(3, 4, "Breakers.call, extract"),
    Note(4, "Gateway.call", ("1 masked text: find_pii", "2 guard: allowed_host", "3 metrics: model_step")),
    Message(4, 5, "call_with_limit"),
    Message(5, 6, "masked text"),
    Message(6, 5, "text"),
    Message(5, 4, "answer or TimedOut"),
    Message(4, 3, "answer or fault code"),
    Note(3, "Classify the fault code", ("RETRY_TABLE", "BREAKER_FAULTS")),
    Message(3, 2, "answer or last fault"),
    Message(2, 1, "extraction or fault"),
    Note(1, "Audit line", ("pipeline/trail.py",)),
    Message(1, 0, "result"),
)
BREAKER = (
    Box(40, 110, 300, 96, "Closed", ("each call runs", "a good call clears the count")),
    Box(435, 110, 300, 96, "Open", ("each call raises CircuitOpen", "pipeline gives circuit_open"), "fail"),
    Box(830, 110, 300, 96, "Half-open", ("1 trial call runs", "the other calls raise CircuitOpen")),
    Box(
        40,
        300,
        530,
        90,
        "Code",
        ("resilience/breaker.py: Breaker, Breakers", "resilience/config.py: BreakerPolicy"),
        "note",
    ),
    Box(
        600,
        300,
        530,
        90,
        "Values and test",
        ("models.yaml resilience.breaker: faults 3, cool_s 30", "src/resilience/tests/test_breaker.py"),
        "note",
    ),
)


def breaker() -> str:
    body = [
        *(box_svg(b) for b in BREAKER),
        paths(["M340 158H433", "M735 158H828", "M1030 206V250H190V208"]),
        paths(["M930 110V70H585V108"], red=True),
        labels([(352, 148, "3 faults"), (745, 148, "after 30 s"), (470, 268, "a good trial closes it")]),
        labels([(610, 62, "a failed trial opens it again, with a new cool-down")], RED),
    ]
    return frame(1170, 410, "Circuit breaker: the 3 states of one model", "\n".join(checked(BREAKER, body)))


TIMELINE = (
    Box(35, 120, 165, 64, "try 1", ("model_error",), "fail"),
    Box(255, 120, 165, 64, "try 2", ("model_error",), "fail"),
    Box(530, 120, 160, 64, "try 3", ("time_out",), "fail"),
    Box(700, 120, 105, 64, "try 1", ("bad_schema",), "fail"),
    Box(810, 120, 128, 64, "try 2", ("good answer",), "ai"),
    Box(
        35,
        300,
        540,
        96,
        "Code",
        (
            "resilience/retry.py: retry, Wait",
            "resilience/config.py: RetryPolicy, backoff",
            "pipeline/wiring.py: RETRY_TABLE",
        ),
        "note",
    ),
    Box(
        600,
        300,
        535,
        96,
        "Values and test",
        (
            "models.yaml resilience.retry: tries 3, base_s 0.5,",
            "factor 2, cap_s 2, min_try_s 1",
            "src/pipeline/tests/test_retry.py",
        ),
        "note",
    ),
)


def timeline() -> str:
    ticks: list[tuple[float, float, str]] = [(35 + 110 * s - 8, 272, f"{s} s") for s in range(11)]
    body = [
        group(25, 40, 670, 180, "Attempt 1: OpenRouter model, 6 s", "#c9d3dc", "#f3f6f9"),
        group(695, 40, 455, 180, "Attempt 2: local model, the rest", "#c9d3dc", "#f3f6f9"),
        *(box_svg(b) for b in TIMELINE),
        paths(["M35 250H1140"]),
        paths(["M1135 40V246"], red=True),
        labels([(196, 112, "wait 0.5 s"), (440, 112, "wait 1 s"), (770, 112, "at once")]),
        labels(ticks, MUTED),
        labels([(965, 210, "10 s limit, ADR 0002")], RED),
    ]
    return frame(1170, 420, "Retry with backoff inside the 10 s limit: one example", "\n".join(checked(TIMELINE, body)))


DIAGRAMS: dict[str, Callable[[], str]] = {
    "module-layout": modules,
    "model-call": lambda: sequence("Model call: the patterns on the path of one check", CALL_LANES, CALL, 190),
    "circuit-breaker": breaker,
    "retry-timeline": timeline,
    "target-architecture": target,
    "ci-cd": pipeline,
    "data-flow": lambda: sequence("Data flow: what crosses each line", FLOW_LANES, FLOW, 170),
    "ai-unavailable": lambda: sequence("AI unavailable: the rules-only result", FALLBACK_LANES, FALLBACK, 230),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the SVG diagrams of the repo.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, draw in DIAGRAMS.items():
        (args.out / f"{name}.svg").write_text(draw(), encoding="utf-8")
    print(f"diagrams: {len(DIAGRAMS)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
