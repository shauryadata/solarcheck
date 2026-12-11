"""
tests/test_cache.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Pytest case for solarcheck/cache.py.

Run from the repo root with:  pytest
"""

from solarcheck import cache


def test_cache_json_calls_the_function_once(tmp_path, monkeypatch):
    """The second call must come from the saved file, not from the function."""
    monkeypatch.setattr(cache, "CACHE_DIR", tmp_path)
    calls = []

    @cache.cache_json
    def double(number):
        """Return twice the number and remember the call."""
        calls.append(number)
        return number * 2

    assert double(4) == 8
    assert double(4) == 8
    assert calls == [4]
