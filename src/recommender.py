from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        """Initialises the recommender with a fixed catalog of Song objects."""
        self.songs = songs

    def _score(self, user: UserProfile, song: Song) -> float:
        """Applies the algorithm recipe to a Song dataclass object."""
        target_acousticness = 0.8 if user.likes_acoustic else 0.2
        score = 0.0
        if song.mood  == user.favorite_mood:  score += 3.5
        if song.genre == user.favorite_genre: score += 2.5
        score += 2.0 * (1 - abs(user.target_energy - song.energy))
        score += 1.5 * (1 - abs(0.5             - song.valence))   # neutral valence target
        score += 0.5 * (1 - abs(target_acousticness - song.acousticness))
        return round(score, 2)

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Returns the top-k songs sorted from highest to lowest score."""
        return sorted(self.songs, key=lambda s: self._score(user, s), reverse=True)[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Returns a human-readable explanation of why this song was recommended."""
        target_acousticness = 0.8 if user.likes_acoustic else 0.2
        lines = []

        if song.mood == user.favorite_mood:
            lines.append(f"mood match: '{song.mood}' (+3.5)")
        else:
            lines.append(f"mood '{song.mood}' does not match target '{user.favorite_mood}' (+0.0)")

        if song.genre == user.favorite_genre:
            lines.append(f"genre match: '{song.genre}' (+2.5)")
        else:
            lines.append(f"genre '{song.genre}' does not match target '{user.favorite_genre}' (+0.0)")

        energy_pts = 2.0 * (1 - abs(user.target_energy - song.energy))
        lines.append(f"energy proximity: {song.energy} vs target {user.target_energy} (+{energy_pts:.2f})")

        acoustic_pts = 0.5 * (1 - abs(target_acousticness - song.acousticness))
        lines.append(f"acousticness proximity: {song.acousticness} vs target {target_acousticness} (+{acoustic_pts:.2f})")

        return " | ".join(lines)

def load_songs(csv_path: str) -> List[Dict]:
    """Reads songs.csv and returns a list of dicts with numeric fields cast to int or float."""
    import csv

    INT_FIELDS   = {"id", "tempo_bpm"}
    FLOAT_FIELDS = {"energy", "valence", "danceability", "acousticness"}

    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for field in INT_FIELDS:
                if field in row:
                    row[field] = int(row[field])
            for field in FLOAT_FIELDS:
                if field in row:
                    row[field] = float(row[field])
            songs.append(dict(row))

    print(f"Loaded songs: {len(songs)}")
    return songs

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Scores one song against user preferences (max 10.75) and returns the total with per-rule reasons."""
    # EXPERIMENT: energy doubled (2.0 → 4.0), genre halved (2.5 → 1.25)
    # Original weights: mood=3.5, genre=2.5, energy=2.0, valence=1.5, acousticness=0.5 (max 10.0)
    # Experimental:     mood=3.5, genre=1.25, energy=4.0, valence=1.5, acousticness=0.5 (max 10.75)
    score = 0.0
    reasons = []

    # Mood match — highest weight: captures current listener intent
    if song.get("mood") == user_prefs.get("favorite_mood"):
        score += 3.5
        reasons.append(f"mood match: '{song['mood']}' (+3.5)")
    else:
        reasons.append(f"mood mismatch: '{song['mood']}' vs '{user_prefs.get('favorite_mood')}' (+0.0)")

    # Genre match — HALVED: stylistic preference is now a softer signal
    if song.get("genre") == user_prefs.get("favorite_genre"):
        score += 1.25
        reasons.append(f"genre match: '{song['genre']}' (+1.25)")
    else:
        reasons.append(f"genre mismatch: '{song['genre']}' vs '{user_prefs.get('favorite_genre')}' (+0.0)")

    # Energy proximity — DOUBLED: intensity closeness is now the strongest numeric signal
    energy_points = 4.0 * (1 - abs(user_prefs.get("target_energy", 0.5) - song.get("energy", 0.5)))
    score += energy_points
    reasons.append(f"energy proximity: {song['energy']} vs target {user_prefs.get('target_energy')} (+{energy_points:.2f})")

    # Valence proximity — separates dark from bright within same mood
    valence_points = 1.5 * (1 - abs(user_prefs.get("target_valence", 0.5) - song.get("valence", 0.5)))
    score += valence_points
    reasons.append(f"valence proximity: {song['valence']} vs target {user_prefs.get('target_valence')} (+{valence_points:.2f})")

    # Acousticness proximity — tiebreaker: organic vs. electronic
    acoustic_points = 0.5 * (1 - abs(user_prefs.get("target_acousticness", 0.5) - song.get("acousticness", 0.5)))
    score += acoustic_points
    reasons.append(f"acousticness proximity: {song['acousticness']} vs target {user_prefs.get('target_acousticness')} (+{acoustic_points:.2f})")

    return round(score, 2), reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Scores every song in the catalog, sorts by score descending, and returns the top-k results."""
    scored = []
    for song in songs:
        total_score, reasons = score_song(user_prefs, song)
        explanation = " | ".join(reasons)
        scored.append((song, total_score, explanation))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]
