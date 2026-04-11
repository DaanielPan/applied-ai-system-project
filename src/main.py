"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv")

    # Finalized user profile — see README "How The System Works" for weight rationale
    user_prefs = {
        "favorite_genre":      "pop",
        "favorite_mood":       "happy",
        "target_energy":       0.80,
        "target_valence":      0.82,
        "target_acousticness": 0.20,
    }

    recommendations = recommend_songs(user_prefs, songs, k=5)

    # ── Header ──────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  MUSIC RECOMMENDER — Top 5 Results")
    print("=" * 60)
    print(f"  Profile: genre={user_prefs['favorite_genre']!r}  "
          f"mood={user_prefs['favorite_mood']!r}  "
          f"energy={user_prefs['target_energy']}")
    print("=" * 60)

    # ── Results ─────────────────────────────────────────────────────────────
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


if __name__ == "__main__":
    main()
