"""Tests for the accuracy chart (eval/plot.py)."""

import xml.etree.ElementTree as ET

import pytest

from eval import plot
from eval.run_eval import summarize


def _rows(model, correct, total):
    base = {"type": "normal", "model": model, "requests": 4, "status": "ok", "reason": ""}
    return [dict(base, id=f"q{i}", ok=i < correct) for i in range(total)]


def test_chart_is_valid_svg_with_one_mark_and_count_per_model():
    svg = plot.draw(summarize(_rows("a", 31, 32) + _rows("b", 30, 32)), {"a": "Model <A>"})
    root = ET.fromstring(svg)  # raises if the label was not escaped
    ns = "{http://www.w3.org/2000/svg}"
    texts = [t.text for t in root.iter(ns + "text")]
    assert "Model <A>" in texts and "b" in texts  # falls back to the key without a label
    assert "31/32" in texts and "30/32" in texts
    assert len(list(root.iter(ns + "circle"))) == 2


def test_chart_refuses_to_cut_an_interval_off_the_axis():
    with pytest.raises(ValueError, match="AXIS_MIN"):
        plot.draw(summarize(_rows("a", 5, 32)), {})
