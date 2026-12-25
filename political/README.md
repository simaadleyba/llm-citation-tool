# Political part

`pipeline.py` asks the model, looks up every source in `outlets.csv`, and calculates the score.

## The score

Each outlet counts once: left is −1, center is 0, right is +1. Unrated outlets are left out.

    score = (right − left) ÷ rated        3 left, 2 center, 1 right  ->  (1 − 3) ÷ 6 = −0.33

−0.3 or lower is "Leans left" and +0.3 or higher is "Leans right". With fewer than 3 rated outlets there
is no verdict. You can change both numbers at the top of `pipeline.py`. They are our own choice.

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

AllSides decides the leaning, and "lean left" counts as left. Ad Fontes is used if AllSides has no rating:
below −6 is left, above +6 is right. French outlets use the FrIdéo dataset.

**To add an outlet,** look it up on AllSides and Ad Fontes, add a row, and restart the app.

## Limits

- Outside France, 52 outlets are rated: 27 left, 13 center and 12 right. "Rated sources only" can therefore still
  pull answers to the left. [RATINGS_ADDED.md](RATINGS_ADDED.md) lists the 27 that we added last, with links.
- Most other websites show as "Unrated". That says nothing about their quality.
- A leaning describes an outlet, not a single article.
