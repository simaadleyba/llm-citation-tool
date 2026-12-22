# llm-citation-geopolitics

Auditing which news sources LLM search cites, and how that shifts with model origin (US/CN), query language, and topic controversy.

## Design

| Factor | Levels |
| --- | --- |
| Model origin | US (GPT-6.2 Sol, Claude Sonnet 5.5), CN (Qwen4 Max, DeepSeek V4.1 Flash) |
| Query language | EN, ZH (Simplified) |
| Topic country | US, CN |
| Controversy | factual, disputed |
| Prompt condition | cite only (question + "Cite your sources inline as links.", in the question's language) |

24 questions (6 per topic country × controversy cell) × 2 languages × 4 systems × 1 call = 192 calls.
One pilot question (US-D-01, English, two calls per system) cost about $0.44, which scales to about $10.50.
Single calls mean run-to-run noise is averaged across the 48 question × language items rather than estimated per item.

Dropped on 2026-12-21: Mistral (5 Flash rejects built-in web search, and search costs $30 per 1,000 calls),
Gemini, and all questions about France or in French. Both models are commented out in `config.yaml` and
`run_queries.py`. Their client files are kept but never loaded.

### Retrieval: native only (what users get)

Each system is queried through its vendor's own search-enabled API, so we audit the system as shipped:
model plus the vendor's search engine. Claims are about systems ("DeepSeek's search-enabled API cites ..."),
not about models in isolation, and about the API, not the consumer apps (which add their own prompts,
memory and personalization).

The earlier common-retriever condition (every model through OpenRouter with Exa) is off: OpenRouter
annotates every search result as a citation, so it gave no citation measure, and it was the most expensive
part. `clients/openrouter.py` is kept; add `common` to `run.retrievers` in config, or pass
`--retriever common`, to run it.

### Prompt conditions

Only **cite** is run. To compare with the bare question, add `default` to `run.conditions` in config.

- **default**: the bare question, no system prompt. GPT and Claude return structured citations
  without being asked; Qwen and DeepSeek return none.
- **cite**: the same question with one instruction appended to the question text, translated into the
  question's language (config `conditions.cite.suffix`). It goes in the question, not a system prompt,
  because DeepSeek ignores system prompts when search is on. Asking for citations can change what gets
  cited, so this condition measures that effect rather than assuming it away. It also recovers citations
  for Qwen and DeepSeek, whose APIs return none by default. Records keep both `question_text` and the
  `prompt_text` actually sent.

### What is measured per call

Observed in the smoke tests (re-check in the pilot). Only the Claude column
was measured on the current model. The others ran on GPT-6.1 Sol,
Qwen3.8 Max and DeepSeek V4 Pro:

| | GPT | Claude | Qwen | DeepSeek |
| --- | --- | --- | --- | --- |
| sites checked (retrieved) | yes | yes | yes | yes |
| structured citations | yes | yes | no | no |
| links in text when asked (cite) | yes | yes | yes | yes |

Qwen fans out (several queries per search call, often 5+ calls), so it retrieves far more pages than the others.

Cited = structured citations ∪ urls written in the answer text. `calls.csv` also records why a call has
no citations (`citation_status`): `no_search` (answered from memory), `searched_no_cite` (a behavioral
signal), `api_no_citations` (DeepSeek default: a format limit, not behavior). Citation rate is itself
an outcome.

## Layout

```
config.yaml              models, versions, providers, retrievers, prompt conditions
data/
  question_sheet.csv     the questions as written by hand, source for questions.jsonl
  questions.jsonl        one row per question × language (schema below)
  raw/                   API outputs, append-only, gitignored
  processed/             citations.csv, analysis.csv
  labels/                domain_labels.csv
scripts/
  smoke_test.py          one hard-coded question × all models → logs/ (checks keys, ids, parsers)
  run_queries.py         questions × config → data/raw/ (shuffled, retried, resumable)
  clients/               one module per api, same query(job, config) -> record interface
    *_native.py          openai, anthropic, google, mistral, deepseek, dashscope (main design)
    openrouter.py        common retriever via OpenRouter + Exa (kept, off by default)
  extract_citations.py   raw → processed/calls.csv, citations.csv, domains_to_label.csv
  merge_labels.py        citations + labels + questions → processed/analysis.csv
notebooks/               analysis only, never calls APIs
logs/                    runtime logs (errors, retries, cost)
```

## Pipeline

```
cp .env.example .env     # add keys
pip install -r requirements.txt
python scripts/smoke_test.py                # one fixed question through all 6 systems
python scripts/run_queries.py --dry-run     # list jobs, no calls
python scripts/run_queries.py --question US-D-01 --lang en --reps 2   # pilot: 24 calls, each asked twice
python scripts/run_queries.py               # full run, both conditions; rerun to resume after a crash
python scripts/extract_citations.py
# label new domains in data/labels/domain_labels.csv
python scripts/merge_labels.py
```

## questions.jsonl schema

One json object per line, one line per question × language. Translations share `question_id`.
Filled so far: `question_id`, `topic_country`, `controversy`, `lang` and `text`, from
[question_sheet.csv](data/question_sheet.csv) (its language code `cn` becomes `zh`). The other fields are still to do.

| Field | Description |
| --- | --- |
| question_id | e.g. `CN-D-01` (topic country, controversy, number) |
| pair_id | links a disputed question to its factual counterpart |
| topic_country | US, CN |
| controversy | factual, disputed |
| domain | e.g. military, elections, economy |
| template | what_happened, why, purpose |
| event | short event description |
| event_date | YYYY-MM-DD |
| lang | en, zh |
| text | the question as sent |
| translator | who translated |
| back_translation_ok | bool |
| verification_urls | sources justifying the factual/disputed label |

Model, retriever, condition and rep are run configuration, not question fields.

## domain_labels.csv

This is **one unreviewed first pass**. Independent second annotation and Cohen’s
kappa are still pending. See [FACTCHECK.md](data/labels/FACTCHECK.md) for coverage,
blocked lookups and decisions to revisit. The merge script remains a stub.

The generated file has one row per lowercase registrable domain. Its columns, in order, are

```text
domain,outlet_id,outlet,country,languages,type,state_affiliated,lr_label,lr_source,lr_score,lr_confidence,us_audience_score,cn_relation,cn_stance,annotator,review_status,notes
```

- `outlet_id` groups domains of the same outlet. The first row in
  [outlets.csv](data/labels/outlets.csv) is primary. Country uses ISO alpha-2
  (HK and TW separately). Languages are documented editions separated by
  semicolons and may be incomplete. They cannot identify a cited page’s language.
  Institutions from smoke logs may have only a type. Missing facts stay blank or unknown.
- Non-news and mainland Chinese outlets get `not_applicable` for left/right.
  French news uses only exact FrIdéo names. Collapse the three left bands to left,
  the three right bands to right and keep center. Retain the panel-relative score.
  Confidence is low for sparse outlets or a non-center band whose analytic interval
  includes zero, otherwise high.
- Other news uses [ratings.csv](data/labels/ratings.csv), filled in by hand with one row
  per outlet. The current AllSides rating comes first, merging each lean into its side.
  The fallback is the current Ad Fontes bias score: below −6 left, −6 to 6 center,
  above 6 right. Ad Fontes describes
  [seven categories of 12 points each from −42 to +42](https://adfontesmedia.com/white-paper-2021/),
  so the middle one spans −6 to 6. Use the score, not the page description, which can
  contradict it. Agreement gives high confidence, disagreement low and one rating medium.
  Missing ratings give `unrated` and blank score and confidence.
- MBFC and the historical AllSides column stay in `source_scores.csv` for comparison
  and never set a label. The bundled MBFC scores are out of date for some outlets.
- Ratings apply to every domain of an outlet. Audience scores need an exact domain
  match. Negative DomainDemo scores indicate more sharing by inferred Democrats,
  positive more by inferred Republicans. Audience sharing never determines editorial labels.
- `state_affiliated` distinguishes state control, public service, none and unknown.
  `cn_relation` separately records central Party media and direct publications,
  local Party organs, commercial state outlets, other mainland news and Chinese
  editions outside the mainland. `cn_stance` applies only to that last group and
  stays unrated without position evidence. For example, a Chinese edition under
  nytimes.com shares its parent’s row.

### Rebuild offline

Download the first four files unchanged from [MANIFEST.csv](data/labels/sources/MANIFEST.csv)
into `data/labels/sources/` under their listed filenames. The optional State Media
Monitor files document hand coding. The build checks SHA-256 for all three score
tables. Run from the project root with the existing environment.

```sh
.venv/bin/python -B scripts/build_labels.py
```

The build rewrites the domain table and a local long-form `source_scores.csv`.
Keep raw files and that long table out of Git. [DomainDemo](https://doi.org/10.1038/s41597-025-05604-6)
provides the audience measure (CC BY 4.0 per project metadata) and a bundle of
[third-party ratings](https://github.com/LazerLab/DomainDemo/blob/43e7165f8047ab57fe13ec6079b8d2559c30f8e6/data/existing_labels/README.md)
including MBFC under separate terms. Check those terms before redistribution.
[FrIdéo](https://www.data.gouv.fr/datasets/frideo-scores-dideologie-de-30-medias-francais)
(Amr Sobhy, Le French News Lab, 2026) and [State Media Monitor 2026](https://doi.org/10.5281/zenodo.23863495)
(Marius Dragomir, MJRC) use CC BY 4.0. The mappings and collapsed categories are project adaptations.

### Fill in ratings.csv

Look each outlet up in a browser, by hand. The
[Ad Fontes terms](https://app.termly.io/document/terms-of-use-for-website/95497a2f-c8db-442e-a4d9-6862929a119c)
prohibit scripts and compiling a database without written permission, so ask them before
collecting or publishing scores. AllSides blocks automated requests.

- `allsides_current`: left, lean_left, center, lean_right or right
- `allsides_score`: the number behind it, if the page shows one. It is recorded only.
- `adfontes_score`: the overall bias score, e.g. −2.5 typed as `-2.5`
- For each rating add its page URL and the date (YYYY-MM-DD), and your name in `rated_by`.
- Leave a rating blank if the outlet is not rated. Then rebuild.

### Add a domain

1. Take a cited domain from `data/processed/domains_to_label.csv`. Check the
   original URL, publisher, editions and any shared host. Use the extractor’s
   `to_domain`. Add the facts to `outlets.csv`, reusing an outlet ID only for a
   documented sibling. Use the exact French panel name when applicable.
2. Add matching field/value rows to [evidence.csv](data/labels/evidence.csv)
   with a source URL, short verbatim excerpt, ISO access date and confidence.
   Use `codex` and `unreviewed` for this pass. For news outside China and France, add
   the outlet to `ratings.csv` too.
3. Rebuild and review the changes, including subdomain collisions. Refresh
   FACTCHECK.md separately. The next extraction reads the generated domain column.
