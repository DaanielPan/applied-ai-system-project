"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from recommender import load_songs, recommend_songs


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
    # ── Adversarial / edge-case profiles ────────────────────────────────────
    "Conflict: High Energy + Sad Mood": {
        # energy says workout, mood says heartbreak — tests whether numeric
        # features can rescue a mood mismatch
        "favorite_genre":      "blues",
        "favorite_mood":       "sad",
        "target_energy":       0.92,
        "target_valence":      0.20,
        "target_acousticness": 0.50,
    },
    "Impossible Genre": {
        # genre that does not exist in the catalog — every song gets 0 genre pts
        "favorite_genre":      "bossa nova",
        "favorite_mood":       "relaxed",
        "target_energy":       0.40,
        "target_valence":      0.65,
        "target_acousticness": 0.70,
    },
    "Dead-Center Neutral": {
        # all numeric targets at 0.5 — tests whether categorical matches
        # still dominate when numbers are maximally ambiguous
        "favorite_genre":      "jazz",
        "favorite_mood":       "relaxed",
        "target_energy":       0.50,
        "target_valence":      0.50,
        "target_acousticness": 0.50,
    },
}


def run_profile(label: str, user_prefs: dict, songs: list) -> None:
    """Runs the recommender for one profile and prints formatted results."""
    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\n" + "=" * 60)
    print(f"  PROFILE: {label}")
    print("=" * 60)
    print(f"  genre={user_prefs['favorite_genre']!r}  "
          f"mood={user_prefs['favorite_mood']!r}  "
          f"energy={user_prefs['target_energy']}")
    print("=" * 60)

    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        bar = "#" * int(score)
        print(f"\n  #{rank}  {song['title']}  —  {song['artist']}")
        print(f"       Score : {score:.2f} / 10.00  [{bar}]")
        print(f"       Genre : {song['genre']}   Mood : {song['mood']}"
              f"   Energy : {song['energy']}")
        print("       Reasons:")
        for reason in explanation.split(" | "):
            print(f"         • {reason}")

    print("\n" + "=" * 60 + "\n")


def main() -> None:
    songs = load_songs("data/songs.csv")
    for label, prefs in PROFILES.items():
        run_profile(label, prefs, songs)


if __name__ == "__main__":
    main()
