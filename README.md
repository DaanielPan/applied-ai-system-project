# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

Explain your design in plain language.

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

You can include a simple diagram or bullet list if helpful.

---

Real-world recommenders like Spotify and YouTube combine two strategies: collaborative filtering, which spots patterns across millions of users to find your "taste neighborhood," and content-based filtering, which analyzes the audio and metadata of songs themselves. This simulation focuses on the content-based side — it does not know what other users listen to, but it does understand each song's sonic character. The system prioritizes mood and genre as the strongest signals of what a listener wants in the moment, then uses energy and valence as numeric refinements to distinguish between songs that share the same category but feel different in intensity or emotional tone. Every song receives a score up to 10.0, and the top-k highest-scoring songs are returned as recommendations.

### Song Features

Each `Song` object stores the following attributes drawn from `data/songs.csv`:

| Feature | Type | Role in scoring |
|---|---|---|
| `genre` | categorical | Stylistic identity — binary match scores +2.5 |
| `mood` | categorical | Listener intent right now — binary match scores +3.5 |
| `energy` | float 0–1 | Intensity proximity — up to +2.0 based on closeness to user target |
| `valence` | float 0–1 | Emotional tone — up to +1.5; separates dark from bright within same mood |
| `acousticness` | float 0–1 | Production style tiebreaker — up to +0.5 |
| `tempo_bpm` | float | Stored for context; not used in primary scoring |
| `danceability` | float 0–1 | Stored for context; not used in primary scoring |

### UserProfile Features

Each `UserProfile` stores the listener's taste preferences:

| Field | Type | Purpose |
|---|---|---|
| `favorite_genre` | string | Matched against `song.genre` for a binary score |
| `favorite_mood` | string | Matched against `song.mood` for a binary score |
| `target_energy` | float 0–1 | Compared to `song.energy` via proximity: `1 - abs(target - song)` |
| `target_valence` | float 0–1 | Compared to `song.valence` via proximity scoring |
| `target_acousticness` | float 0–1 | Compared to `song.acousticness` via proximity scoring |

### Algorithm Recipe

Each song is scored by five rules summed into a single number (max 10.0). Categorical rules are binary. Numeric rules use proximity — the closer the song's value to the user's target, the more points it earns:

```
score = 3.5   if user.favorite_mood        == song.mood        else 0
      + 2.5   if user.favorite_genre       == song.genre       else 0
      + 2.0 × (1 - |user.target_energy      - song.energy|)
      + 1.5 × (1 - |user.target_valence     - song.valence|)
      + 0.5 × (1 - |user.target_acousticness - song.acousticness|)
```

**Why mood (3.5) outweighs genre (2.5):** Mood captures current listener intent. Genre is a long-term identity signal — a rock fan might want something chill at midnight. Getting the mood wrong produces a more jarring mismatch than getting the genre wrong.

**Why energy (2.0) ranks above valence (1.5):** Energy has the widest spread in the catalog (0.22–0.97), making it the most differentiating numeric feature. Valence adds emotional nuance but is a secondary refinement.

### How Songs Are Chosen

After every song in the catalog is scored, the `Recommender` sorts all songs from highest to lowest and returns the top `k` results. Scoring and ranking are two separate steps — every song must be evaluated before any selection is made:

```
User Preferences ──┐
                    ├──► Score each song ──► Sort descending ──► Return top K
data/songs.csv  ──┘
```

### Expected Biases

- **Genre lock-in:** Genre contributes a binary +2.5, so any song outside the user's favorite genre starts with a significant disadvantage — a perfect-mood blues track still scores lower than a mediocre genre match. This limits cross-genre discovery.
- **Mood as a hard gate:** With mood at +3.5, a song that misses on mood cannot rank highly regardless of how well it matches everything else. The system has low tolerance for mood variation by design.
- **No listening history:** The system treats every session as if the user has never heard any song. It cannot learn that a user always skips metal even when it scores well on paper.

---

## Sample Terminal Output

Running `python3 src/main.py` with the default `pop / happy` profile produces:

![Terminal output showing top 5 music recommendations](images/imagelol.png)

### Stress Test — All Profiles

![Profile 1 - High-Energy Pop](images/1.png)

![Profile 2 - Chill Lofi](images/2.png)

![Profile 3 - Deep Intense Rock](images/3.png)

![Profile 4 - Adversarial: High Energy + Sad Mood](images/4.png)

![Profile 5 - Adversarial: Impossible Genre](images/5.png)

![Profile 6 - Adversarial: Dead-Center Neutral](images/6.png)

![Profile 7 - Additional Output](images/7.png)

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

**Weight shift experiment:** Energy doubled (2.0 → 4.0), genre halved (2.5 → 1.25). Metal and pop songs began appearing inside rock and blues profiles because close energy values could compensate for the weaker genre filter. Rankings became less musically coherent. Original weights restored. Conclusion: genre acts as a necessary stylistic fence — weakening it opens the wrong doors.

**Impossible genre test:** Setting `favorite_genre` to "bossa nova" (not in the catalog) showed the system never warns the user their genre preference was silently ignored. Mood match still works, but the user gets jazz with no explanation.

**Adversarial conflict test:** Pairing `mood: sad` with `energy: 0.92` produced a quiet folk song as the top recommendation. The system cannot detect that the user's own preferences contradict each other.

---

## Profile Comparison Reflections

**High-Energy Pop vs Chill Lofi**
These two profiles live at opposite ends of the catalog. Pop surfaces bright, fast, produced tracks; lofi gravitates toward quiet, acoustic, slow music. Both profiles find a clear #1 and #2 with high scores because the catalog has two solid representatives for each vibe. The system works best when multiple songs share the same genre and mood.

**Chill Lofi vs Deep Intense Rock**
The lofi profile is well served by the catalog — three songs match "chill" mood and ambient sneaks in at #3 reasonably. For rock/intense, Storm Runner wins at 9.89 but the drop to #3 is a cliff (3.62). Only one song is both rock and intense, so the system has nothing to compete with it. Catalog coverage matters more than weight tuning.

**Deep Intense Rock vs Conflict (High Energy + Sad)**
Both target high energy but opposite moods. Rock gives a clean result. The conflict profile breaks — Empty Porch Swing wins with energy 0.30 because mood is worth 3.5 points and energy cannot fight it. The system assumes mood and energy are compatible. When they contradict, mood wins and the contradiction is invisible.

**Impossible Genre vs Dead-Center Neutral**
Both end up recommending Coffee Shop Stories at #1 for different reasons. One has no genre match at all; the other matches on both mood and genre. The shared outcome reveals a catalog monopoly — one jazz/relaxed song captures every relaxed-leaning profile regardless of what the user actually asked for.

**Why does Gym Hero keep showing up for Happy Pop users?**
Think of the recommender as a judge scoring candidates on five criteria. Gym Hero passes two of them — right genre (pop) and close energy — even though its mood is "intense" not "happy." The system does not disqualify anyone. It scores everyone and ranks them. Gym Hero is one of only two pop songs in the whole catalog, so it always places near the top for pop users. The recommender does not know that "intense workout pop" and "cheerful happy pop" feel different to a real listener. It only knows both are pop and both are fast. Until the catalog grows, Gym Hero will keep following happy pop users around.

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

