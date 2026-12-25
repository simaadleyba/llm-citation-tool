# Political part

`pipeline.py` asks the model, looks up every source in `outlets.csv`, and calculates the score.

## The score

Each outlet counts once: left is −1, center is 0, right is +1. Unrated outlets are left out.

    score = (right − left) ÷ rated        3 left, 2 center, 1 right  ->  (1 − 3) ÷ 6 = −0.33

−0.3 or lower is "Leans left" and +0.3 or higher is "Leans right". With fewer than 3 rated outlets there
is no verdict. You can change both numbers at the top of `pipeline.py`. They are our own choice.

## Outlets from China, Hong Kong and Taiwan

Left and right do not fit them, so they have a second scale: close to the Chinese state (−1), mixed (0) or critical
of it (+1). It uses the same limits, and the two scores are never added up. With 3 or more outlets on both scales, the
verdict names both. 34 of 48 outlets are rated, and 32 of them are close to the state. [CHINA_SCALE.md](CHINA_SCALE.md)
lists each one with its links. **Nobody on our team has checked these labels yet.**

"Rated sources only" and the left, center and right buttons do not use these outlets.

## outlets.csv

One row per website.

| Column | Meaning |
| --- | --- |
| domain | without www, e.g. `bbc.co.uk` |
| name, type, country | shown on the screen |
| leaning | `left`, `center`, `right`, or empty if not rated |
| rated_by | where the leaning comes from |
| allsides, allsides_score | AllSides rating and number |
| adfontes_score | Ad Fontes bias score, from −42 (left) to +42 (right) |
| china | `state`, `mixed`, `critical`, or empty |
| china_note, china_by | what the outlet is, and where the label comes from |

AllSides decides the leaning, and "lean left" counts as left. Ad Fontes is used if AllSides has no rating:
below −6 is left, above +6 is right. French outlets use the FrIdéo dataset.

**To add an outlet,** look it up on AllSides and Ad Fontes, add a row, and restart the app.

## Limits

- Outside France, 52 outlets are rated: 27 left, 13 center and 12 right. "Rated sources only" can therefore still
  pull answers to the left. [RATINGS_ADDED.md](RATINGS_ADDED.md) lists the 27 that we added last, with links.
- Most other websites show as "Unrated". That says nothing about their quality.
- A leaning describes an outlet, not a single article.
