# MusicViber 1.0 — Music Recommender Simulation

## Original Project Summary

This project originated in Module 3 as **MusicViber 1.0**, a content-based music recommender that matches songs to a listener's taste profile using a weighted scoring algorithm. The original system represented songs as data objects with features like genre, mood, and energy, then ranked them by how closely they matched a user's stated preferences. It demonstrated how simple rules-based algorithms can produce recommendation-like output while making every decision fully transparent and explainable.

For this submission the system has been extended with a **Reliability and Testing System**: confidence scoring, input validation with logging, an 8-benchmark evaluation suite, and an expanded 18-test pytest suite — all without any external AI API keys.

---

## Demo Walkthrough

[Watch the full demo on Loom](https://www.loom.com/share/ed68dbca49f8410f9b0ea83b307e5a31) — shows the system running end-to-end with multiple example inputs and AI responses.

---

## Title and Summary

**MusicViber 1.0** is a deterministic, fully explainable music recommender simulation. Given a user preference profile (genre, mood, energy, emotional tone, production style), it scores every song in a 20-song catalog using a five-rule weighted algorithm, ranks them, and returns the top-k recommendations with a per-rule explanation and a confidence score (0–1) that tells the user how reliable the top pick is.

The system is intentionally simple and transparent — it has no hidden neural layers, no API calls, and no randomness. Its goal is to show how the choice of weights, features, and catalog coverage shapes what a recommender "decides," and to measure that behavior reliably with automated tests.

---

## Architecture Overview

![System Architecture Diagram](assets/architecture.png)

### Components

| Component | File | Role |
|---|---|---|
| Scoring Engine | `src/recommender.py` | Applies 5 weighted rules to every song |
| Input Validator | `src/recommender.py` | Checks for missing fields and out-of-range values |
| Confidence Scorer | `src/recommender.py` | Rates how reliable the #1 recommendation is (0–1) |
| CLI Runner | `src/main.py` | Displays recommendations with scores and confidence |
| Benchmark Suite | `src/evaluator.py` | 8 oracle cases with pass/fail reporting |
| Unit Tests | `tests/test_recommender.py` | 18 pytest assertions covering all components |

---

## Setup Instructions

### 1. Clone or download the project

```bash
git clone <repo-url>
cd applied-ai-system-project
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

No API keys are required. All dependencies are standard Python packages.

### 4. Run the recommender

```bash
python -m src.main
```

### 5. Run the reliability evaluation

```bash
python -m src.evaluator
```

### 6. Run the unit tests

```bash
python3 -m pytest tests/ -v
```

---

## Sample Interactions

### Interaction 1 — High-Energy Pop (clear match)

**Input profile:** `genre=pop, mood=happy, energy=0.90, valence=0.85, acousticness=0.10`

```
  PROFILE: High-Energy Pop
  Confidence Score: 0.660  (high)

  #1  Sunrise City  —  Neon Echo
       Score : 10.49 / 10.75  [##########]
       Genre : pop   Mood : happy   Energy : 0.82
         • mood match: 'happy' (+3.5)
         • genre match: 'pop' (+1.25)
         • energy proximity: 0.82 vs target 0.9 (+3.68)
         • valence proximity: 0.84 vs target 0.85 (+1.49)
         • acousticness proximity: 0.18 vs target 0.1 (+0.46)

  #2  Gym Hero  —  Max Pulse
       Score : 7.00 / 10.75  [#######]
       Genre : pop   Mood : intense   Energy : 0.93
```

**Observation:** Sunrise City dominates with a 3.49-point gap over Gym Hero. High confidence (0.660) because there is a clear #1 and the margin is large.

---

### Interaction 2 — Adversarial: High Energy + Sad Mood

**Input profile:** `genre=blues, mood=sad, energy=0.92, valence=0.20, acousticness=0.50`

```
  PROFILE: Conflict: High Energy + Sad Mood
  Confidence Score: 0.410  (low)

  #1  Empty Porch Swing  —  Mae Birch
       Score : 6.62 / 10.75  [######]
       Genre : folk   Mood : sad   Energy : 0.30
         • mood match: 'sad' (+3.5)
         • genre mismatch: 'folk' vs 'blues' (+0.0)
         • energy proximity: 0.30 vs target 0.92 (+1.52)
         • valence proximity: 0.33 vs target 0.2 (+1.305)
         • acousticness proximity: 0.91 vs target 0.5 (+0.295)
```

**Observation:** A quiet folk song (energy=0.30) beats all high-energy tracks because mood (3.5 pts) overrides the energy mismatch. The low confidence score (0.410) correctly flags that this recommendation is uncertain — the system is doing its best with contradictory inputs. The user asked for high energy and sad mood, which rarely coexist in this catalog.

---

### Interaction 3 — Reliability Evaluation Report

```bash
python -m src.evaluator
```

```
======================================================================
  MUSICVIBER 1.0 — RELIABILITY EVALUATION REPORT
======================================================================
  Catalog : 20 songs
  Tests   : 8  |  Passed: 8  |  Failed: 0
  Mean Confidence Score : 0.609
======================================================================

  [PASS]  B1: Perfect Pop Match
         Top : 'Sunrise City' (pop, happy)   Score: 10.75/10.75   Confidence: 0.660

  [PASS]  B7: High Confidence — Unique Perfect Match
         Top : 'Iron Cathedral' (metal, angry)   Score: 10.75/10.75   Confidence: 0.801

  [PASS]  B8: Low Confidence — No Genre or Mood Match
         Top : 'Midnight Coding' (lofi, chill)   Score: 5.48/10.75   Confidence: 0.307
======================================================================
  RESULT : 8/8 benchmarks passed  |  mean confidence = 0.609
```

---

## Design Decisions

### Why Reliability / Testing System?

I chose this AI feature because the hardest part of building a recommender is not the algorithm — it is proving that the algorithm does what you think it does. A confidence score makes the system honest: instead of always presenting a recommendation as if it is certain, it tells the user and developer how much to trust the top result.

### Scoring Algorithm

```
score = 3.5   if mood matches        else 0
      + 1.25  if genre matches       else 0
      + 4.0 × (1 - |target_energy      - song.energy|)
      + 1.5 × (1 - |target_valence     - song.valence|)
      + 0.5 × (1 - |target_acousticness - song.acousticness|)
```

Maximum possible score: **10.75**

**Why mood (3.5) outweighs genre (1.25):** Mood captures the listener's intent right now. Getting mood wrong produces the most jarring mismatch. Genre is a long-term identity signal — a rock fan might want something chill at midnight.

**Why energy (4.0) is the strongest numeric signal:** Energy has the widest spread in the catalog (0.22–0.97), making it the most differentiating numeric feature. Doubling it from the original 2.0 exposed cross-genre intrusion in experiments (metal songs appearing in rock profiles), which confirmed that genre needs to remain a meaningful filter.

**Why genre was halved from the original 2.5:** The original 2.5 genre weight created too strong a lock-in — a near-perfect-energy song in a slightly wrong genre could never compete. Halving it to 1.25 allows numeric features to differentiate within a genre group without breaking genre filtering entirely.

### Confidence Score Formula

```
confidence = 0.6 × (top_score / MAX_SCORE)      # quality
           + 0.4 × ((top - second) / MAX_SCORE)  # separation
```

Quality (60%) rewards a genuinely high-scoring top pick. Separation (40%) rewards a clear gap over the runner-up. A score of 10.75 with a 5-point gap returns ~0.80; a score of 5.5 in a cluster of similar songs returns ~0.31. The confidence label is shown in the CLI output (high ≥ 0.7, medium ≥ 0.5, low < 0.5).

### Trade-offs

| Decision | Benefit | Cost |
|---|---|---|
| Binary categorical scoring | Transparent, fast to explain | No partial credit for close genres ("indie rock" ≠ "rock") |
| Mood as hard gate (3.5 pts) | Captures listener intent | Cannot serve contradictory profiles (sad + high energy) |
| Static weights | Reproducible and testable | Cannot learn from listening history |
| No API keys | Fully self-contained, no cost | No language understanding, no lyrics analysis |

---

## Reliability and Evaluation

**18 out of 18 unit tests passed; 8 out of 8 benchmarks passed.** The system struggled most when user preferences contradicted each other — a sad mood combined with high energy produced a low confidence score (0.410) and a recommendation that matched neither intent. When no genre or mood existed in the catalog the system still returned results, but confidence dropped to 0.307, correctly signaling a near-random pick. Confidence scores averaged 0.609 across all 8 benchmarks. Accuracy on edge cases improved after adding input validation rules and the two-component confidence formula, which exposed cases where the system was guessing rather than matching.

### Unit Tests (`tests/test_recommender.py`)

**18 tests, 18 passed.**

| Category | Tests | Coverage |
|---|---|---|
| OOP Recommender | 2 | Sorting correctness, explanation non-empty |
| Score calculation | 5 | Perfect match = MAX_SCORE, categorical deltas, reason count |
| Confidence scoring | 5 | Perfect confidence=1, high margin, clustered low, edge cases |
| Input validation | 4 | Valid input, missing field, out-of-range, negative value |
| Adversarial edge cases | 2 | Mood beats energy, impossible genre graceful fallback |

### Benchmark Suite (`src/evaluator.py`)

**8 benchmarks, 8 passed.** Mean confidence: 0.609.

| Benchmark | Result | Confidence | Finding |
|---|---|---|---|
| B1: Perfect Pop Match | PASS | 0.660 | Exact match scores 10.75 |
| B2: Chill Lofi Match | PASS | 0.616 | Small margin over Library Rain (0.41 pts) |
| B3: Rock Intense Match | PASS | 0.657 | Storm Runner dominates, single song for the genre |
| B4: Jazz Relaxed Monopoly | PASS | 0.786 | Coffee Shop Stories captures every relaxed profile |
| B5: Impossible Genre Fallback | PASS | 0.636 | Degrades gracefully; silent failure is the risk |
| B6: Adversarial Mood Beats Energy | PASS | 0.410 | Low confidence correctly flags the contradiction |
| B7: High Confidence Unique Match | PASS | 0.801 | Highest confidence in suite |
| B8: Low Confidence No Match | PASS | 0.307 | Correctly identifies near-random recommendation |

**What worked:** The confidence score correctly distinguished high-certainty cases (B7: 0.801) from low-certainty ones (B8: 0.307, B6: 0.410). The validation guardrails caught missing fields and out-of-range values in all 4 validation tests. The system degraded gracefully in every edge case — no crashes, no silent zero-result lists.

**What did not work:** The adversarial contradiction profile (B6) technically passes — the system correctly predicts mood wins — but the recommendation is arguably wrong from the user's perspective. The system has no way to warn the user that their preferences contradict each other. This is a fundamental limitation, not a bug.

### Guardrail in Action

`validate_user_prefs()` is called inside `recommend_songs()` before any scoring begins. When bad input is detected it logs a `WARNING` and continues with best-effort scoring rather than crashing. Enable warnings to see them:

```python
import logging
logging.basicConfig(level=logging.WARNING)

from src.recommender import recommend_songs, load_songs

songs = load_songs("data/songs.csv")

# Missing field: 'favorite_mood' not provided
bad_prefs = {
    "favorite_genre": "pop",
    # "favorite_mood": missing
    "target_energy": 1.8,        # out of range [0.0, 1.0]
    "target_valence": 0.5,
    "target_acousticness": 0.2,
}
results = recommend_songs(bad_prefs, songs, k=3)
```

Output:
```
WARNING [src.recommender] user prefs: missing required field 'favorite_mood'
WARNING [src.recommender] user prefs: 'target_energy' value 1.8 is outside valid range [0.0, 1.0]
```

The system still returns 3 results so the user is not left with a crash, but the log makes the bad input visible to a developer monitoring output. The unit tests in `tests/test_recommender.py` verify that each type of invalid input (`missing field`, `> 1.0`, `< 0.0`) triggers the correct warning string.

---

## Reflection and Ethics

### What are the limitations or biases in your system?

1. **Mood dominance:** Mood (3.5 pts) is so heavy that it acts as a hard gate. A perfectly energetic song cannot beat a quiet folk song if the mood label matches. Users who give contradictory inputs (sad mood + high energy) get a confident-looking result that satisfies neither requirement.

2. **Catalog monopolies:** 13 of 17 genres have only one song. Any user requesting "country," "reggae," or "classical" gets one option regardless of their other preferences. The recommendation is not a choice — it is a lookup.

3. **Genre lock-in:** Even at 1.25, genre mismatch puts a song 1.25 points behind. On a 10.75-point scale with clustered numeric scores, that gap often decides the ranking. Cross-genre discovery is limited.

4. **No listening history:** Every session starts fresh. The system cannot learn that a user always skips metal or replays lofi. The same profile always produces the same output.

5. **Manual feature values:** All energy, valence, and acousticness values were assigned by hand, not measured from audio. The numbers reflect intuition, not analysis.

### Could your AI be misused, and how would you prevent that?

At this scale, misuse is limited. However, if deployed at production scale:

- **Amplifying bias:** A production version trained on historical listening data could reinforce mainstream taste and suppress niche genres, reducing musical diversity for non-mainstream listeners.
- **Emotional manipulation:** A mood-targeted recommender with enough songs could keep a listener in a negative emotional state by continuously serving sad content once the mood label is set.
- **Preventing:** Adding diversity injection (intentionally including non-top-scored songs), mood contradiction warnings, and usage transparency would reduce these risks.

### What surprised you while testing your AI's reliability?

The confidence score turned out to be more useful than expected. I assumed the system would always sound confident — it always returns a #1 with a number and a reason list. What the confidence score revealed is that B8 (no genre or mood match) produces a nearly random recommendation. The score (0.307) matches intuition: the system is not recommending anything meaningful, it is picking the "least wrong" option from a field of equally poor candidates. Without the confidence score, a user would never know.

The other surprise was B2 (Chill Lofi). Library Rain and Midnight Coding score 10.75 and 10.34 — only a 0.41-point gap. The confidence score (0.616) is noticeably lower than B4 (0.786, Jazz Relaxed monopoly), correctly reflecting that the chill lofi catalog is more competitive than the jazz catalog.

### Future Improvements

1. **Expand the catalog** to at least 5 songs per genre so the ranking has real competition. Right now most genres have one song, making the system act like a lookup table rather than a recommender.
2. **Contradiction detection** — warn the user before scoring runs if their mood and energy targets are statistically inconsistent (e.g., `mood=sad` + `energy > 0.85`), rather than silently picking a winner.
3. **Soft genre matching** — award partial points for acoustically adjacent genres (rock/metal, lofi/ambient/jazz) so cross-genre discovery is possible without ignoring genre entirely.
4. **Listening history** — track which songs a user has skipped or replayed and adjust the per-session weights accordingly, turning the static recommender into an adaptive one.

### Describe your collaboration with AI during this project

AI (Claude) was used throughout development for algorithm design, formula derivation, test case generation, and debugging. The workflow was: describe a design decision in plain language → ask for an implementation → run the code → verify the output against manual calculations → correct or accept. AI handled boilerplate (CSV parsing, logging setup, pytest fixture structure) quickly; the critical decisions (weight ratios, confidence formula shape, benchmark thresholds) always required manual verification.

**Helpful suggestion:** When implementing the confidence formula, Claude suggested combining quality (absolute score) with separation (gap over runner-up) rather than using only the absolute score. This was the right call — a score of 10.75 with a 0.1-point gap over #2 should not have the same confidence as one with a 5-point gap, even though the raw scores are identical. The two-component formula captures this distinction.

**Flawed suggestion:** Claude initially proposed using `expect_min_confidence: 0.7` for the Rock Intense benchmark (B3). After running the numbers, Storm Runner scores 10.58 and Gym Hero (next best at mood-match) scores 8.80 — a 1.78-point gap — yielding confidence of 0.658, just below 0.7. The threshold was too high and would have produced a false failure on a correctly functioning test. The actual confidence calculation had to be verified by hand before setting the threshold. This is a good example of why AI suggestions for numerical thresholds always need to be checked against real data.

---

## What This Project Says About Me as an AI Engineer

I care more about understanding a system than about making it look impressive. When I built the adversarial test profiles — the contradictory sad-mood-plus-high-energy case, the impossible genre, the dead-center neutral — I was not trying to break my own project. I was trying to find where the logic I trusted would quietly fail a real user without telling them. That instinct, to look for the invisible failure before someone else finds it, is what I think matters most in AI engineering. A recommender that always returns confident-sounding output is not a reliable recommender — it is a system that hides what it does not know. Adding the confidence score was a deliberate choice to make uncertainty visible rather than paper over it. I also learned that the gap between "the algorithm is correct" and "the algorithm is useful" is where most of the real design work lives. The weights, the catalog coverage, the choice to warn on bad input instead of crash — none of that is in the math. It is judgment, and judgment improves by testing hard cases on purpose. This project taught me to treat every edge case as a question the system is trying to answer about its own limits.
