"""
CLI runner for MusicViber 1.0 — Music Recommender Simulation.

Run from the project root:
    python -m src.main
"""

import logging
from pathlib import Path

from .recommender import load_songs, recommend_songs, compute_confidence

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s [%(name)s] %(message)s",
)

DATA_PATH = Path(__file__).parent.parent / "data" / "songs.csv"

PROFILES = {
    "High-Energy Pop": {
        "favorite_genre":      "pop",
        "favorite_mood":       "happy",
        "target_energy":       0.90,
        "target_valence":      0.85,
        "target_acousticness": 0.10,
    },
    "Chill Lofi": {
        "favorite_genre":      "lofi",
        "favorite_mood":       "chill",
        "target_energy":       0.38,
        "target_valence":      0.58,
        "target_acousticness": 0.80,
    },
    "Deep Intense Rock": {
        "favorite_genre":      "rock",
        "favorite_mood":       "intense",
        "target_energy":       0.88,
        "target_valence":      0.45,
        "target_acousticness": 0.10,
    },
    # ── Adversarial / edge-case profiles ──────────────────────────────────────
    "Conflict: High Energy + Sad Mood": {
        "favorite_genre":      "blues",
        "favorite_mood":       "sad",
        "target_energy":       0.92,
        "target_valence":      0.20,
        "target_acousticness": 0.50,
    },
    "Impossible Genre": {
        "favorite_genre":      "bossa nova",
        "favorite_mood":       "relaxed",
        "target_energy":       0.40,
        "target_valence":      0.65,
        "target_acousticness": 0.70,
    },
    "Dead-Center Neutral": {
        "favorite_genre":      "jazz",
        "favorite_mood":       "relaxed",
        "target_energy":       0.50,
        "target_valence":      0.50,
        "target_acousticness": 0.50,
    },
}


def run_profile(label: str, user_prefs: dict, songs: list) -> None:
    all_results  = recommend_songs(user_prefs, songs, k=len(songs))
    top5         = all_results[:5]
    all_scores   = [r[1] for r in all_results]
    confidence   = compute_confidence(all_scores)

    print("\n" + "=" * 62)
    print(f"  PROFILE: {label}")
    print("=" * 62)
    print(f"  genre={user_prefs['favorite_genre']!r}  "
          f"mood={user_prefs['favorite_mood']!r}  "
          f"energy={user_prefs['target_energy']}")
    print(f"  Confidence Score: {confidence:.3f}  "
          f"({'high' if confidence >= 0.7 else 'medium' if confidence >= 0.5 else 'low'})")
    print("=" * 62)

    for rank, (song, score, explanation) in enumerate(top5, start=1):
        bar = "#" * int(score)
        print(f"\n  #{rank}  {song['title']}  —  {song['artist']}")
        print(f"       Score : {score:.2f} / 10.75  [{bar}]")
        print(f"       Genre : {song['genre']}   Mood : {song['mood']}"
              f"   Energy : {song['energy']}")
        print("       Reasons:")
        for reason in explanation.split(" | "):
            print(f"         • {reason}")

    print("\n" + "=" * 62 + "\n")


def main() -> None:
    songs = load_songs(str(DATA_PATH))
    for label, prefs in PROFILES.items():
        run_profile(label, prefs, songs)


if __name__ == "__main__":
    main()
