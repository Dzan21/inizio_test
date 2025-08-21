# tests/test_scraper.py
# Jednotkové testy: kontrola či parser vracia konzistentnú štruktúru.

import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pathlib import Path
from scraper import parse_results, clean_google_href

SAMPLE = Path(__file__).parent / "sample_google_serp.html"

def test_clean_google_href():
    href = "/url?q=https://example.com/page&sa=U&ved=123"
    assert clean_google_href(href) == "https://example.com/page"
    direct = "https://example.org/"
    assert clean_google_href(direct) == direct

def test_parse_results_from_sample():
    html = SAMPLE.read_text(encoding="utf-8")
    results = parse_results(html)
    assert isinstance(results, list)
    assert len(results) == 3
    r0 = results[0]
    assert {"position", "title", "link", "snippet"}.issubset(r0.keys())
    assert r0["position"] == 1
    assert "Example Domain" in r0["title"]
    assert r0["link"].startswith("https://example.com")

def test_positions_are_ordered():
    html = SAMPLE.read_text(encoding="utf-8")
    results = parse_results(html)
    pos = [r["position"] for r in results]
    assert pos == sorted(pos)