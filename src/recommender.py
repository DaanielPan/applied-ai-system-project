import logging
from typing import List, Dict, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)

MAX_SCORE = 10.75  # mood=3.5 + genre=1.25 + energy=4.0 + valence=1.5 + acousticness=0.5


@dataclass
class Song:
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
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


class Recommender:
    """OOP recommendation engine. Required by tests/test_recommender.py."""

    def __init__(self, songs: List[Song]):
        self.songs = songs

    def _score(self, user: UserProfile, song: Song) -> float:
        target_acousticness = 0.8 if user.likes_acoustic else 0.2
        score = 0.0
        if song.mood  == user.favorite_mood:  score += 3.5
        if song.genre == user.favorite_genre: score += 2.5
        score += 2.0 * (1 - abs(user.target_energy - song.energy))
        score += 1.5 * (1 - abs(0.5 - song.valence))
        score += 0.5 * (1 - abs(target_acousticness - song.acousticness))
        return round(score, 2)

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        return sorted(self.songs, key=lambda s: self._score(user, s), reverse=True)[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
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


# ── Functional API (dict-based) ────────────────────────────────────────────────

def load_songs(csv_path: str) -> List[Dict]:
    """Reads songs.csv and returns a list of dicts with numeric fields cast to int or float."""
    import csv

    INT_FIELDS   = {"id", "tempo_bpm"}
    FLOAT_FIELDS = {"energy", "valence", "danceability", "acousticness"}

    songs = []
    try:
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
    except FileNotFoundError:
        logger.error("Catalog file not found: %s", csv_path)
        return []

    logger.info("Loaded %d songs from %s", len(songs), csv_path)
    return songs


def validate_user_prefs(user_prefs: Dict) -> List[str]:
    """Validates a user preference dict. Returns a list of issue strings (empty = valid)."""
    issues = []
    required = ["favorite_genre", "favorite_mood", "target_energy", "target_valence", "target_acousticness"]
    for field in required:
        if field not in user_prefs:
            issues.append(f"missing required field '{field}'")

    for float_field in ["target_energy", "target_valence", "target_acousticness"]:
        val = user_prefs.get(float_field)
        if val is not None:
            try:
                fval = float(val)
                if not (0.0 <= fval <= 1.0):
                    issues.append(f"'{float_field}' value {val} is outside valid range [0.0, 1.0]")
            except (TypeError, ValueError):
                issues.append(f"'{float_field}' is not a valid number: {val!r}")

    return issues


def compute_confidence(all_scores: List[float]) -> float:
    """
    Returns a confidence score (0.0–1.0) measuring how reliable the top recommendation is.

    Combines quality (how high the top score is relative to MAX_SCORE) and
    separation (how much better #1 is vs #2). A large gap between #1 and #2
    means the system is sure of its top pick; a tight cluster means it's not.
    """
    if not all_scores:
        return 0.0
    sorted_scores = sorted(all_scores, reverse=True)
    top    = sorted_scores[0]
    second = sorted_scores[1] if len(sorted_scores) > 1 else 0.0
    quality    = top / MAX_SCORE
    separation = (top - second) / MAX_SCORE
    confidence = round(0.6 * quality + 0.4 * separation, 3)
    logger.debug("confidence — top=%.2f, second=%.2f → %.3f", top, second, confidence)
    return confidence


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Scores one song against user preferences (max 10.75) with per-rule reasons."""
    score   = 0.0
    reasons = []

    # Mood — highest weight: captures current listener intent
    if song.get("mood") == user_prefs.get("favorite_mood"):
        score += 3.5
        reasons.append(f"mood match: '{song['mood']}' (+3.5)")
    else:
        reasons.append(f"mood mismatch: '{song['mood']}' vs '{user_prefs.get('favorite_mood')}' (+0.0)")

    # Genre — stylistic preference (halved from original 2.5 to allow numeric features to compete)
    if song.get("genre") == user_prefs.get("favorite_genre"):
        score += 1.25
        reasons.append(f"genre match: '{song['genre']}' (+1.25)")
    else:
        reasons.append(f"genre mismatch: '{song['genre']}' vs '{user_prefs.get('favorite_genre')}' (+0.0)")

    # Energy — doubled weight: strongest numeric signal due to wide catalog spread (0.22–0.97)
    energy_pts = 4.0 * (1 - abs(user_prefs.get("target_energy", 0.5) - song.get("energy", 0.5)))
    score += energy_pts
    reasons.append(f"energy proximity: {song['energy']} vs target {user_prefs.get('target_energy')} (+{energy_pts:.2f})")

    # Valence — emotional tone; separates dark from bright within the same mood
    valence_pts = 1.5 * (1 - abs(user_prefs.get("target_valence", 0.5) - song.get("valence", 0.5)))
    score += valence_pts
    reasons.append(f"valence proximity: {song['valence']} vs target {user_prefs.get('target_valence')} (+{valence_pts:.2f})")

    # Acousticness — tiebreaker: organic vs. electronic production style
    acoustic_pts = 0.5 * (1 - abs(user_prefs.get("target_acousticness", 0.5) - song.get("acousticness", 0.5)))
    score += acoustic_pts
    reasons.append(f"acousticness proximity: {song['acousticness']} vs target {user_prefs.get('target_acousticness')} (+{acoustic_pts:.2f})")

    total = round(score, 2)
    logger.debug("scored '%s': %.2f", song.get("title", "?"), total)
    return total, reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Scores every song, sorts descending, returns top-k with explanations."""
    issues = validate_user_prefs(user_prefs)
    for issue in issues:
        logger.warning("user prefs: %s", issue)

    scored = []
    for song in songs:
        total, reasons = score_song(user_prefs, song)
        scored.append((song, total, " | ".join(reasons)))

    scored.sort(key=lambda x: x[1], reverse=True)
    top_k = scored[:k]

    if top_k:
        logger.info(
            "recommend_songs: top='%s' score=%.2f confidence=%.3f",
            top_k[0][0].get("title"),
            top_k[0][1],
            compute_confidence([s[1] for s in scored]),
        )
    return top_k
