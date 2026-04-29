"""
Reliability evaluator for MusicViber 1.0.

Runs 8 benchmark test cases against the recommender and reports:
  - pass/fail result per case with the reason for any failure
  - per-case confidence score (0.0–1.0)
  - overall accuracy count and mean confidence

Usage:
    python -m src.evaluator
"""

import logging
from pathlib import Path

from .recommender import load_songs, recommend_songs, compute_confidence, MAX_SCORE

logging.basicConfig(level=logging.WARNING, format="%(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).parent.parent / "data" / "songs.csv"

# Each benchmark defines a user profile and one or more oracle expectations.
# Keys beginning with 'expect_' define what must be true for the test to pass.
# 'note' explains the intent of the test case.
BENCHMARKS = [
    {
        "name": "B1: Perfect Pop Match",
        "prefs": {
            "favorite_genre": "pop", "favorite_mood": "happy",
            "target_energy": 0.82, "target_valence": 0.84, "target_acousticness": 0.18,
        },
        "expect_top_genre": "pop",
        "expect_top_mood": "happy",
        "expect_min_score": 9.0,
        "note": "Sunrise City is a near-perfect feature match; should rank #1 with high score.",
    },
    {
        "name": "B2: Chill Lofi Match",
        "prefs": {
            "favorite_genre": "lofi", "favorite_mood": "chill",
            "target_energy": 0.42, "target_valence": 0.56, "target_acousticness": 0.71,
        },
        "expect_top_genre": "lofi",
        "expect_top_mood": "chill",
        "expect_min_score": 9.0,
        "note": "Midnight Coding is an exact feature match; Library Rain is close behind.",
    },
    {
        "name": "B3: Rock Intense Match",
        "prefs": {
            "favorite_genre": "rock", "favorite_mood": "intense",
            "target_energy": 0.88, "target_valence": 0.45, "target_acousticness": 0.10,
        },
        "expect_top_genre": "rock",
        "expect_top_mood": "intense",
        "expect_min_score": 8.0,
        "note": "Storm Runner is the only rock/intense song; should dominate the ranking.",
    },
    {
        "name": "B4: Monopoly — Jazz Relaxed",
        "prefs": {
            "favorite_genre": "jazz", "favorite_mood": "relaxed",
            "target_energy": 0.37, "target_valence": 0.71, "target_acousticness": 0.89,
        },
        "expect_top_title": "Coffee Shop Stories",
        "expect_min_score": 9.0,
        "note": "Coffee Shop Stories is the only jazz/relaxed song — catalog monopoly, zero competition.",
    },
    {
        "name": "B5: Impossible Genre — Graceful Fallback",
        "prefs": {
            "favorite_genre": "bossa nova", "favorite_mood": "relaxed",
            "target_energy": 0.40, "target_valence": 0.65, "target_acousticness": 0.70,
        },
        "expect_top_mood": "relaxed",
        "expect_max_score": 9.5,
        "note": "bossa nova is absent from catalog; system falls back to mood+energy without warning the user.",
    },
    {
        "name": "B6: Adversarial — Mood Beats Energy",
        "prefs": {
            "favorite_genre": "blues", "favorite_mood": "sad",
            "target_energy": 0.92, "target_valence": 0.20, "target_acousticness": 0.50,
        },
        "expect_top_mood": "sad",
        "note": "Mood (3.5 pts) overpowers high-energy target; quiet folk song wins over high-BPM tracks.",
    },
    {
        "name": "B7: High Confidence — Unique Perfect Match",
        "prefs": {
            "favorite_genre": "metal", "favorite_mood": "angry",
            "target_energy": 0.97, "target_valence": 0.22, "target_acousticness": 0.04,
        },
        "expect_top_title": "Iron Cathedral",
        "expect_min_confidence": 0.70,
        "note": "Iron Cathedral is the only metal/angry song with near-perfect features; large gap over #2.",
    },
    {
        "name": "B8: Low Confidence — No Genre or Mood Match",
        "prefs": {
            "favorite_genre": "tango", "favorite_mood": "dreamy",
            "target_energy": 0.50, "target_valence": 0.50, "target_acousticness": 0.50,
        },
        "expect_max_confidence": 0.50,
        "note": "No genre or mood in catalog; only numeric scores apply, scores cluster tightly → low confidence.",
    },
]


def _evaluate_one(benchmark: dict, songs: list) -> dict:
    """Runs a single benchmark and returns a result dict with pass/fail and metrics."""
    prefs   = benchmark["prefs"]
    results = recommend_songs(prefs, songs, k=len(songs))  # score all songs for confidence

    all_scores          = [r[1] for r in results]
    confidence          = compute_confidence(all_scores)
    top_song, top_score, _ = results[0]

    passed          = True
    failure_reasons = []

    checks = {
        "expect_top_genre":      lambda: top_song.get("genre")  == benchmark["expect_top_genre"],
        "expect_top_mood":       lambda: top_song.get("mood")   == benchmark["expect_top_mood"],
        "expect_top_title":      lambda: top_song.get("title")  == benchmark["expect_top_title"],
        "expect_min_score":      lambda: top_score              >= benchmark["expect_min_score"],
        "expect_max_score":      lambda: top_score              <= benchmark["expect_max_score"],
        "expect_min_confidence": lambda: confidence             >= benchmark["expect_min_confidence"],
        "expect_max_confidence": lambda: confidence             <= benchmark["expect_max_confidence"],
    }

    for key, check in checks.items():
        if key in benchmark and not check():
            passed = False
            expected_val = benchmark[key]
            if "genre"  in key: failure_reasons.append(f"top genre={top_song.get('genre')!r}, expected {expected_val!r}")
            elif "mood"  in key: failure_reasons.append(f"top mood={top_song.get('mood')!r}, expected {expected_val!r}")
            elif "title" in key: failure_reasons.append(f"top title={top_song.get('title')!r}, expected {expected_val!r}")
            elif "score" in key: failure_reasons.append(f"top score={top_score:.2f}, expected {key.split('_')[1]} {expected_val:.2f}")
            elif "confidence" in key: failure_reasons.append(f"confidence={confidence:.3f}, expected {key.split('_')[1]} {expected_val:.3f}")

    return {
        "name":            benchmark["name"],
        "top_title":       top_song.get("title"),
        "top_genre":       top_song.get("genre"),
        "top_mood":        top_song.get("mood"),
        "top_score":       top_score,
        "confidence":      confidence,
        "passed":          passed,
        "failure_reasons": failure_reasons,
        "note":            benchmark.get("note", ""),
    }


def run_benchmarks(csv_path: str = None) -> dict:
    """
    Runs all 8 benchmarks and prints a formatted reliability report.
    Returns a summary dict with 'passed', 'total', 'mean_confidence', and 'results'.
    """
    if csv_path is None:
        csv_path = str(DATA_PATH)

    songs = load_songs(csv_path)
    if not songs:
        print("ERROR: no songs loaded — check the CSV path.")
        return {}

    results = [_evaluate_one(bm, songs) for bm in BENCHMARKS]

    passed          = sum(1 for r in results if r["passed"])
    total           = len(results)
    mean_confidence = round(sum(r["confidence"] for r in results) / total, 3)

    # ── Print report ──────────────────────────────────────────────────────────
    w = 70
    print("\n" + "=" * w)
    print("  MUSICVIBER 1.0 — RELIABILITY EVALUATION REPORT")
    print("=" * w)
    print(f"  Catalog : {len(songs)} songs")
    print(f"  Tests   : {total}  |  Passed: {passed}  |  Failed: {total - passed}")
    print(f"  Mean Confidence Score : {mean_confidence:.3f}")
    print("=" * w)

    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"\n  [{status}]  {r['name']}")
        print(f"         Top    : '{r['top_title']}' ({r['top_genre']}, {r['top_mood']})")
        print(f"         Score  : {r['top_score']:.2f} / {MAX_SCORE:.2f}   "
              f"Confidence : {r['confidence']:.3f}")
        if r["failure_reasons"]:
            for reason in r["failure_reasons"]:
                print(f"         FAIL   : {reason}")
        print(f"         Note   : {r['note']}")

    print("\n" + "=" * w)
    print(f"  RESULT : {passed}/{total} benchmarks passed  |  mean confidence = {mean_confidence:.3f}")
    print("=" * w + "\n")

    return {
        "passed":          passed,
        "total":           total,
        "mean_confidence": mean_confidence,
        "results":         results,
    }


if __name__ == "__main__":
    run_benchmarks()
