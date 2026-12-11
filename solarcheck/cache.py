"""
solarcheck/cache.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Cache: keep API responses on disk.

  cache_json  decorator that saves a function's result as a JSON file in cache/ and reads
              the saved file on the next call, so the API is only called once per home.

Run the demo from the repo root with:  python -m solarcheck.cache
"""

import json
import os

CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "cache")


def cache_json(func):
    """Decorator: save the result of func as JSON and reuse the saved file next time."""
    def wrapper(*args):
        """Return the saved result when there is one, otherwise call func and save it."""
        name = "_".join(str(arg) for arg in args)
        path = os.path.join(CACHE_DIR, f"{func.__name__}_{name}.json")
        if os.path.exists(path):
            with open(path) as file:
                return json.load(file)
        result = func(*args)
        with open(path, "w") as file:
            json.dump(result, file)
        return result
    return wrapper


if __name__ == "__main__":
    @cache_json
    def square(number):
        """Return the square of a number."""
        print("working it out...")
        return number * number

    print(square(12))    # works it out and saves cache/square_12.json
    print(square(12))    # reads the saved file
