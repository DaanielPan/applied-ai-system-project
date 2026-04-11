# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

Give your model a short, descriptive name.  
Example: **VibeFinder 1.0**  

**MusicViber 1.0** — a content-based music recommender that matches songs to a listener's mood, genre, and energy preference using a weighted scoring system.

---

## 2. Intended Use  

Describe what your recommender is designed to do and who it is for. 

Prompts:  

- What kind of recommendations does it generate  
- What assumptions does it make about the user  
- Is this for real users or classroom exploration  

MusicViber suggests songs from a small catalog based on a user's stated genre, mood, energy, emotional tone, and production style preference. It assumes the user knows what they want and can describe it upfront. It is built for classroom exploration only — not for real users or production use. It is meant to show how scoring and ranking logic turn data into a recommendation.

---

## 3. How the Model Works  

Explain your scoring approach in simple language.  

Prompts:  

- What features of each song are used (genre, energy, mood, etc.)  
- What user preferences are considered  
- How does the model turn those into a score  
- What changes did you make from the starter logic  

Avoid code here. Pretend you are explaining the idea to a friend who does not program.

Every song in the catalog gets a score based on how well it matches the user's taste profile. The score has five parts: mood match (worth the most — 3.5 points if it matches, zero if not), genre match (2.5 points), and three numeric closeness checks for energy, emotional tone, and production style (each award more points the closer the song is to the user's target). All five are added up, songs are sorted highest to lowest, and the top five are returned. A perfect match scores 10.75. A song that misses on mood and genre can rarely score above 6 no matter how well its numbers align.

---

## 4. Data  

Describe the dataset the model uses.  

Prompts:  

- How many songs are in the catalog  
- What genres or moods are represented  
- Did you add or remove data  
- Are there parts of musical taste missing in the dataset  

The catalog has 20 songs across 17 genres and 16 moods. 10 came with the starter project and 10 were added to improve coverage. Most genres have only one song, which means the ranking rule has little to sort between in those categories. There are no lyrics, no artist popularity data, no listening history, and no real audio analysis — all numeric values were assigned manually. Moods like "nostalgic" and "romantic" each have only one representative, so any user requesting those moods gets no competition for the top slot.

---

## 5. Strengths  

Where does your system seem to work well  

Prompts:  

- User types for which it gives reasonable results  
- Any patterns you think your scoring captures correctly  
- Cases where the recommendations matched your intuition  

Works best for chill lofi and intense rock — both profiles produced confident, intuitive top results with large score gaps over #2. The per-rule explanation makes it clear exactly why each song ranked where it did. The system is transparent and deterministic: same inputs always produce the same output. It also degrades gracefully when no genre match exists, falling back to mood and energy rather than crashing.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

Prompts:  

- Features it does not consider  
- Genres or moods that are underrepresented  
- Cases where the system overfits to one preference  
- Ways the scoring might unintentionally favor some users  

Mood acts as a hard gate — it is so dominant (3.5 points) that a quiet folk song can beat a high-energy track for a user who asked for sad + high energy, because mood wins and the contradiction is invisible. Genre lock-in means any song outside the user's favorite genre starts 2.5 points behind, making cross-genre discovery almost impossible on a small catalog. Most genres have only one song, creating monopolies where a single track captures every profile that touches that genre. The system has no listening history, so it cannot learn that a user skips metal or replays lofi. It also favors users whose preferences match well-represented genres — a country or reggae fan gets one option no matter what.

---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

Prompts:  

- Which user profiles you tested  
- What you looked for in the recommendations  
- What surprised you  
- Any simple tests or comparisons you ran  

No need for numeric metrics unless you created some.

**Profiles tested:**

Six profiles were run — three normal and three adversarial edge cases.

- *High-Energy Pop* (genre: pop, mood: happy, energy: 0.90)
- *Chill Lofi* (genre: lofi, mood: chill, energy: 0.38)
- *Deep Intense Rock* (genre: rock, mood: intense, energy: 0.88)
- *Conflict* — high energy (0.92) paired with sad mood, to see if the system gets confused
- *Impossible Genre* — bossa nova, a genre that does not exist in the catalog
- *Dead-Center Neutral* — all numeric preferences at 0.5

**What I looked for:** Whether the top-ranked song made intuitive sense, whether the score gap between #1 and #2 was meaningful, and whether unexpected songs kept reappearing across multiple profiles.

**What surprised me:**

The biggest surprise was the *Conflict* profile. I expected some balance between high energy and sad mood. Instead the system confidently recommended Empty Porch Swing — a quiet folk song with energy of 0.30 — as #1, because the mood label matched. Mood is worth 3.5 points, which is strong enough to override any numeric feature even when the energy target is the complete opposite. The system does not know these preferences contradict each other.

The *Impossible Genre* test showed the system degrades gracefully. When no song matches the genre, it silently falls back to mood and energy matching. Coffee Shop Stories ranked first for a bossa nova user purely because it was the only relaxed-mood song with close energy. The user would never know their genre preference was ignored.

The *Dead-Center Neutral* profile showed how dominant the categorical features are. Coffee Shop Stories scored 9.23 out of 10.75 even with all numeric targets at 0.5. The mood and genre bonus (4.75 points combined) dwarfed the numeric proximity scores, meaning numbers mostly serve as tiebreakers between songs that already share genre and mood.

**Weight sensitivity test:** Energy was doubled (2.0 → 4.0) and genre was halved (2.5 → 1.25). Metal and pop songs began intruding into rock and blues profiles because close energy values could now compensate for the weaker genre filter. Rankings became less musically coherent. Original weights were restored.

---

## 8. Future Work  

Ideas for how you would improve the model next.  

Prompts:  

- Additional features or preferences  
- Better ways to explain recommendations  
- Improving diversity among the top results  
- Handling more complex user tastes  

1. **Expand the catalog** to at least 5 songs per genre so the ranking rule has real competition. Right now most genres have one song, making the system act like a lookup table instead of a recommender.
2. **Add a mood-energy compatibility check** — warn the user if their mood and energy targets are statistically inconsistent before scoring runs, instead of silently picking a winner.
3. **Soft genre matching** — group similar genres into families (rock/metal, lofi/ambient/jazz) and award partial points for near-matches so cross-genre discovery is possible without completely ignoring genre.

---

## 9. Personal Reflection  

A few sentences about your experience.  

Prompts:  

- What you learned about recommender systems  
- Something unexpected or interesting you discovered  
- How this changed the way you think about music recommendation apps  

Building this showed that a recommendation system is really just a set of rules you pick — and those rules decide everything. My system puts mood first, which felt right, but the adversarial tests showed it creates blind spots. It ignores contradictions in the user's own preferences and still gives them a confident-looking score. The weights shape the whole personality of the system. Change one number and it becomes a completely different recommender.

---

### Engineering Process Reflection

**Biggest learning moment**

When I ran the conflict profile (sad mood + high energy) and got a quiet folk song as #1. The system was not broken — it was doing exactly what I told it. A high score does not mean a good result. It just means the formula was satisfied.

**How AI tools helped, and when I double-checked**

AI tools helped with the repetitive parts — generating CSV rows, scaffolding the scoring formula, formatting the output. I had to double-check the math every time by actually running the profiles. Reading the code looked fine. Running it showed the real problems.

**What surprised me about simple algorithms feeling like recommendations**

Once the terminal showed a song name, a score bar, and bullet-pointed reasons, it stopped feeling like math and started feeling like a real suggestion. The presentation does a lot of the work. Real apps probably use the same effect.

**What I would try next**

Add listening history so the system learns from skips and replays instead of asking the user upfront. Also try making the weights adjust automatically based on what the user actually listened to, instead of staying frozen at my first guess.
