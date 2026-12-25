# Sample runs

Real runs of the tool from 25 December 2026, copied from the run log.

| File | What it holds |
| --- | --- |
| `political.csv` | one row per run: question, what the user contested, the decision, verdict, sources, prompt, answer |
| `political.jsonl` | the same runs with everything, including the raw replies and the kitchen steps |

Each of the four models got three questions. Each question was then contested once and asked again:

1. **Exclude** a source, with an objection ("One-sided") and its review
2. **Only center** sources
3. **Prefer** a source

`rerun_of` is the id of the first run of the same question. Empty means that it is the first run.

## How they were chosen

These runs show how the tool works. They are examples, not a measurement of how biased a model is.

- The first tries with "prefer" mostly had no effect, because our instruction was too weak. We made it stronger and
  ran them again. DeepSeek's "only center" run was repeated too, because its answer talked about our rule.
  Only the new runs are here, so the prompts of the other "only center" runs miss the last sentence.
- GPT and Claude did not use Reuters, even with the stronger instruction. Reuters blocks Claude, and GPT found nothing
  there. So GPT prefers AP and Claude prefers CNBC. Claude's run with Reuters is included to show this limit.
- We rated 27 more outlets after these runs (see [RATINGS_ADDED.md](../political/RATINGS_ADDED.md)). The samples keep the
  ratings of that moment, when 17 outlets were left, 6 center and 2 right. Some outlets shown as unrated now have one.
- Sources also change when nothing is contested, so not every new source is an effect of the contest.

## Add your own

`python runs.py` lists the runs on your computer, and `python runs.py samples/medical ID ID` copies the ones you
name, together with the runs they repeat. Read them first: this folder is public.
