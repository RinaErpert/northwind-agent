"""Draw accuracy per model with its 95% Wilson interval, from the saved runs.

Usage (from the repo root):
    python -m eval.plot
Writes docs/static/images/eval_accuracy.svg. Plain SVG, so no plotting package is needed.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from eval.run_eval import RESULTS_DIR, read_jsonl, summarize
from src.llm import load_models

OUT = Path(__file__).resolve().parents[1] / "docs" / "static" / "images" / "eval_accuracy.svg"

WIDTH, ROW, TOP, BOTTOM = 720, 62, 62, 58
LEFT, RIGHT = 190, 90
AXIS_MIN = 0.5  # an interval plot, not bars, so the axis does not have to start at 0
INK, MUTED, GRID, MARK = "#191919", "#666666", "#e7e7e7", "#257de0"


def _x(p: float) -> float:
    return LEFT + (p - AXIS_MIN) / (1 - AXIS_MIN) * (WIDTH - LEFT - RIGHT)


def draw(summary: dict, labels: dict[str, str]) -> str:
    """The SVG text. `summary` comes from run_eval.summarize()."""
    low = min(entry["all"]["lo"] for entry in summary.values())
    if low < AXIS_MIN:
        raise ValueError(f"an interval starts at {low}, left of the axis: lower AXIS_MIN")
    height = TOP + ROW * len(summary) + BOTTOM
    bottom = height - BOTTOM
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" '
        'font-family="Assistant, Arial, sans-serif">',
        "<title>דיוק לכל מודל עם רווח סמך וילסון 95%</title>",
        f'<rect width="{WIDTH}" height="{height}" fill="#ffffff"/>',
        f'<text x="{WIDTH / 2}" y="30" text-anchor="middle" font-size="18" font-weight="600" '
        f'fill="{INK}">כמה תשובות נכונות נתן כל מודל</text>',
    ]
    for tick in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        x = _x(tick)
        out.append(f'<line x1="{x:.1f}" y1="{TOP}" x2="{x:.1f}" y2="{bottom}" stroke="{GRID}"/>')
        out.append(
            f'<text x="{x:.1f}" y="{bottom + 20}" text-anchor="middle" font-size="13" '
            f'fill="{MUTED}">{tick:.0%}</text>'
        )
    for i, (model, entry) in enumerate(summary.items()):
        s, y = entry["all"], TOP + ROW * i + ROW / 2
        name = escape(labels.get(model, model))
        out += [
            f'<text x="{LEFT - 16}" y="{y + 5}" text-anchor="end" font-size="15" '
            f'fill="{INK}">{name}</text>',
            f'<line x1="{_x(s["lo"]):.1f}" y1="{y}" x2="{_x(s["hi"]):.1f}" y2="{y}" '
            f'stroke="{MARK}" stroke-width="2" stroke-linecap="round"/>',
            f'<circle cx="{_x(s["c"] / s["R"]):.1f}" cy="{y}" r="6" fill="{MARK}" '
            'stroke="#ffffff" stroke-width="2"/>',
            f'<text x="{WIDTH - RIGHT + 24}" y="{y + 5}" font-size="15" '
            f'fill="{INK}">{s["c"]}/{s["R"]}</text>',
        ]
    out.append(
        f'<text x="{WIDTH / 2}" y="{height - 12}" text-anchor="middle" font-size="13" '
        f'fill="{MUTED}">הנקודה היא הדיוק שנמדד, והקו הוא רווח סמך של 95% לפי וילסון</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    summary = summarize(read_jsonl([str(RESULTS_DIR / "groq-*.jsonl")]))
    labels = {key: str(cfg.get("label", key)) for key, cfg in load_models()[1].items()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(draw(summary, labels), encoding="utf-8", newline="\n")
    print(f"saved {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
