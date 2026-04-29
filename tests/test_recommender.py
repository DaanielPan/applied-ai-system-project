import pytest
from src.recommender import (
    Song, UserProfile, Recommender,
    score_song, recommend_songs,
    validate_user_prefs, compute_confidence,
    MAX_SCORE,
)

# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_small_recommender() -> Recommender:
    songs = [
        Song(id=1, title="Test Pop Track", artist="Test Artist",
             genre="pop", mood="happy", energy=0.8, tempo_bpm=120,
             valence=0.9, danceability=0.8, acousticness=0.2),
        Song(id=2, title="Chill Lofi Loop", artist="Test Artist",
             genre="lofi", mood="chill", energy=0.4, tempo_bpm=80,
             valence=0.6, danceability=0.5, acousticness=0.9),
    ]
    return Recommender(songs)

POP_PREFS = {
    "favorite_genre": "pop", "favorite_mood": "happy",
    "target_energy": 0.80, "target_valence": 0.75, "target_acousticness": 0.20,
}


# ── Original tests (preserved) ────────────────────────────────────────────────

def test_recommend_returns_songs_sorted_by_score():
    user = UserProfile(favorite_genre="pop", favorite_mood="happy",
                       target_energy=0.8, likes_acoustic=False)
    rec  = make_small_recommender()
    results = rec.recommend(user, k=2)
    assert len(results) == 2
    assert results[0].genre == "pop"
    assert results[0].mood  == "happy"


def test_explain_recommendation_returns_non_empty_string():
    user = UserProfile(favorite_genre="pop", favorite_mood="happy",
                       target_energy=0.8, likes_acoustic=False)
    rec  = make_small_recommender()
    explanation = rec.explain_recommendation(user, rec.songs[0])
    assert isinstance(explanation, str)
    assert explanation.strip() != ""


# ── Scoring tests ─────────────────────────────────────────────────────────────

def test_score_song_max_score_on_perfect_match():
    """A song that exactly matches every user preference scores MAX_SCORE."""
    prefs = {"favorite_genre": "pop",  "favorite_mood": "happy",
             "target_energy": 0.82,   "target_valence": 0.84, "target_acousticness": 0.18}
    song  = {"title": "X", "genre": "pop", "mood": "happy",
             "energy": 0.82, "valence": 0.84, "acousticness": 0.18}
    score, _ = score_song(prefs, song)
    assert score == pytest.approx(MAX_SCORE, abs=0.01)


def test_score_song_numeric_only_when_no_categorical_match():
    """With no mood or genre match, score equals the sum of numeric proximity components only."""
    prefs = {"favorite_genre": "pop",   "favorite_mood": "happy",
             "target_energy": 0.5, "target_valence": 0.5, "target_acousticness": 0.5}
    song  = {"title": "X", "genre": "metal", "mood": "angry",
             "energy": 0.5, "valence": 0.5, "acousticness": 0.5}
    score, _ = score_song(prefs, song)
    # All numeric targets match song exactly → 4.0 + 1.5 + 0.5 = 6.0
    assert score == pytest.approx(6.0, abs=0.01)


def test_score_song_returns_five_reason_strings():
    _, reasons = score_song(POP_PREFS, {"title": "X", "genre": "pop", "mood": "happy",
                                        "energy": 0.5, "valence": 0.5, "acousticness": 0.5})
    assert len(reasons) == 5


def test_score_song_mood_match_contributes_3_5_points():
    """Mood match adds exactly 3.5 over a mood mismatch, all else equal."""
    base = {"favorite_genre": "jazz", "favorite_mood": "happy",
            "target_energy": 0.0, "target_valence": 0.0, "target_acousticness": 0.0}
    hit  = {"title": "A", "genre": "jazz", "mood": "happy", "energy": 0.0, "valence": 0.0, "acousticness": 0.0}
    miss = {"title": "B", "genre": "jazz", "mood": "sad",   "energy": 0.0, "valence": 0.0, "acousticness": 0.0}
    s_hit,  _ = score_song(base, hit)
    s_miss, _ = score_song(base, miss)
    assert s_hit - s_miss == pytest.approx(3.5, abs=0.001)


def test_score_song_genre_match_contributes_1_25_points():
    """Genre match adds exactly 1.25 over a genre mismatch, all else equal."""
    base = {"favorite_genre": "pop", "favorite_mood": "sad",
            "target_energy": 0.0, "target_valence": 0.0, "target_acousticness": 0.0}
    hit  = {"title": "A", "genre": "pop",  "mood": "sad", "energy": 0.0, "valence": 0.0, "acousticness": 0.0}
    miss = {"title": "B", "genre": "rock", "mood": "sad", "energy": 0.0, "valence": 0.0, "acousticness": 0.0}
    s_hit,  _ = score_song(base, hit)
    s_miss, _ = score_song(base, miss)
    assert s_hit - s_miss == pytest.approx(1.25, abs=0.001)


# ── Confidence scoring tests ──────────────────────────────────────────────────

def test_compute_confidence_is_1_when_top_is_max_and_second_is_zero():
    assert compute_confidence([MAX_SCORE, 0.0]) == pytest.approx(1.0, abs=0.01)


def test_compute_confidence_is_high_with_large_margin():
    assert compute_confidence([10.0, 4.0]) > 0.7


def test_compute_confidence_is_low_when_scores_are_clustered():
    """No genre/mood match → scores cluster; confidence should be low."""
    scores = [5.5, 5.4, 5.3, 5.2, 5.1, 5.0, 4.9, 4.8]
    assert compute_confidence(scores) < 0.5


def test_compute_confidence_returns_zero_on_empty_list():
    assert compute_confidence([]) == 0.0


def test_compute_confidence_handles_single_score():
    # With only one score, second=0, so separation=quality → confidence=quality=top/MAX_SCORE
    expected = round(8.0 / MAX_SCORE, 3)
    assert compute_confidence([8.0]) == pytest.approx(expected, abs=0.01)


# ── Input validation tests ────────────────────────────────────────────────────

def test_validate_user_prefs_passes_on_valid_input():
    assert validate_user_prefs(POP_PREFS) == []


def test_validate_user_prefs_flags_missing_field():
    bad = {k: v for k, v in POP_PREFS.items() if k != "favorite_mood"}
    issues = validate_user_prefs(bad)
    assert any("favorite_mood" in i for i in issues)


def test_validate_user_prefs_flags_value_above_1():
    issues = validate_user_prefs({**POP_PREFS, "target_energy": 1.5})
    assert any("target_energy" in i for i in issues)


def test_validate_user_prefs_flags_negative_value():
    issues = validate_user_prefs({**POP_PREFS, "target_valence": -0.1})
    assert any("target_valence" in i for i in issues)


# ── Edge case / adversarial tests ─────────────────────────────────────────────

def test_mood_beats_energy_in_contradiction():
    """When sad mood + high energy contradict, mood (3.5 pts) should win."""
    prefs = {"favorite_genre": "blues", "favorite_mood": "sad",
             "target_energy": 0.95, "target_valence": 0.20, "target_acousticness": 0.50}
    songs = [
        {"title": "Quiet Folk",  "genre": "folk",  "mood": "sad",     "energy": 0.30, "valence": 0.30, "acousticness": 0.90},
        {"title": "High Energy", "genre": "metal", "mood": "intense", "energy": 0.95, "valence": 0.50, "acousticness": 0.10},
    ]
    results = recommend_songs(prefs, songs, k=2)
    assert results[0][0]["mood"] == "sad"


def test_impossible_genre_still_returns_k_results():
    """Requesting an absent genre should degrade gracefully and still return k songs."""
    prefs = {"favorite_genre": "tango", "favorite_mood": "chill",
             "target_energy": 0.40, "target_valence": 0.55, "target_acousticness": 0.75}
    songs = [
        {"title": "A", "genre": "lofi",  "mood": "chill", "energy": 0.42, "valence": 0.56, "acousticness": 0.71},
        {"title": "B", "genre": "indie", "mood": "happy", "energy": 0.80, "valence": 0.75, "acousticness": 0.25},
        {"title": "C", "genre": "jazz",  "mood": "chill", "energy": 0.38, "valence": 0.62, "acousticness": 0.80},
    ]
    results = recommend_songs(prefs, songs, k=3)
    assert len(results) == 3
