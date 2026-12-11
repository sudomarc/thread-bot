# Thread Bot

Automated social-content bot for current **cybersecurity, technology, AI, gaming, and internet news**. It generates source-grounded posts, optionally creates images, emails the report when Gmail works, and keeps a GitHub Actions artifact.

## Current architecture

`NewsAPI → filtering/deduplication → strategy slot → content evaluation pipeline → report/state → optional images/email`

The maintained implementation is `bot.py`. `main.py` remains a compatibility entrypoint. `strategy_runner.py` is the scheduled growth layer: it asks for **one targeted post per scheduled run** and rotates through the 30-day editorial plan. `content_engine.py` owns the staged fact-checking, angle generation, deterministic type-aware scoring, stress tests, final decision, and performance-metric normalization.

### Content evaluation pipeline

The strategy path now separates the content lifecycle:

`TOPIC → FACT CHECK → ANGLES → POST TYPE → TYPE-SPECIFIC IDEA SCORE → TOP IDEA → DRAFT → TYPE-SPECIFIC QUALITY SCORE → TYPE-SPECIFIC STRESS TEST → FINAL DECISION`

Fact status, post type, idea score, quality score, final score, and decision are stored separately. Post type is selected by the deterministic strategy layer, while Python applies the matching score and stress contract. A strong engagement score cannot override a failed factuality gate. See `docs/CONTENT_ENGINE.md` for the exact contracts and gates.

### 30-day Threads strategy

The strategy is designed from the current audience signals:

- Primary audience: AI/tech-oriented adults with strong gaming overlap.
- Core objective: turn discovery into followers, not just maximize raw views.
- Cadence: **5 targeted posts per week** at GMT/UTC times aligned with the strongest observed audience windows plus controlled test slots.
- Post types: NEWS, OPINION, ENGAGEMENT_QUESTION, DEBATE, EXPERIENCE, COMPARISON, EXPLANATION, PREDICTION, and RELATABLE. The current 20-slot strategy maps to a subset of these and records the selected type in state/evaluation metadata.
- Hook style: strong first line, short readable lines, direct questions when conversation is the goal.

### Target metrics

These are operating targets for experimentation, not guaranteed outcomes:

| Metric | 30-day target |
|---|---:|
| Views | 20,000–30,000 |
| Spectators | 12,000+ |
| New followers | 75–150 |
| Views → follower conversion | 0.3–0.6% |
| Posts | 20–25 |
| Posts above 1,000 views | 5+ |
| Posts above 5,000 views | 1–3 |

### Scheduled slots (GMT/UTC)

- Monday 18:00
- Wednesday 14:00
- Friday 18:00
- Saturday 13:00
- Sunday 16:00

The workflow runs exactly one strategy slot per scheduled execution. `state/history.json` stores the strategy cursor so the editorial sequence advances only after a successful generation.

### Editorial sequence

The first 20 successful runs cover four weeks of deliberate formats, including:

- strong AI/technology opinions
- reply-oriented questions
- concise tech/developer humor
- gaming + AI discussion
- current-news explainers
- cybersecurity takes
- broader AI observations
- follower-conversion posts aimed at builders and tech audiences

Current-news posts remain source-grounded. Relatable posts use the existing curated topic pool and avoid recent topic repetition.

## Reliability and consistency

- Searches cybersecurity, technology/AI, and gaming on every run.
- Restricts articles to a rolling 72-hour window and rejects future/invalid timestamps.
- Sends the NewsAPI key through `X-Api-Key` instead of the query string.
- Canonicalizes article URLs and removes common tracking parameters before deduplication.
- Remembers only **articles actually used by generated posts**, avoiding accidental starvation of future runs.
- Keeps `latest_sources.txt` aligned with the sources cited by the generated report.
- Requires sequential post numbering, valid source markers, unique source usage, valid topic tags, minimum current-news coverage, and gaming coverage when gaming sources are available in the base bot.
- Rejects duplicate titles and exact repeats from recent history.
- Preserves Unicode and writes state atomically.
- Treats Gmail and image generation as non-fatal enrichment channels.
- NVIDIA NIM requests use a 10-second connection timeout and a 180-second response timeout; every configured model receives one delayed retry on transport failures before the chain advances.
- The scheduled strategy pipeline is gated by factuality, idea quality, draft quality, and stress-test results. A valid but non-publishable `REWRITE` result receives up to two additional targeted evaluations; thresholds are never relaxed and the strategy cursor advances only after `PUBLISH`.

## Required secrets

Settings → Secrets and variables → Actions → **Secrets**

| Secret | Purpose |
|---|---|
| `NEWS_API_KEY` | Current news retrieval |
| `NVIDIA_API_KEY` | Nvidia NIM LLM generation |

Optional:

| Secret | Purpose |
|---|---|
| `GMAIL_USER` | Gmail sender |
| `GMAIL_APP_PASSWORD` | Gmail app password |
| `RECIPIENT_EMAIL` | Destination email |
| `HF_TOKEN` | Optional image generation |

## Optional Actions variables

| Variable | Default | Effect |
|---|---:|---|
| `IMAGE_POST_COUNT` | `0` | Optional AI images for the base bot |
| `ENABLE_LLM_SCORING` | `false` | Legacy base-bot optional scorer; scheduled strategy scoring is now always part of the content pipeline |
| `HF_IMAGE_MODEL` | `black-forest-labs/FLUX.1-schnell` | Hugging Face image model used when `HF_TOKEN` is configured |

`TOTAL_POSTS` is intentionally fixed to `1` by the strategy workflow. The base `bot.py` remains capable of multi-post generation for compatibility/local use.

### NVIDIA NIM model chain

The scheduled GitHub Actions workflow uses this fixed model order:

1. Primary: `nvidia/nemotron-3-ultra-550b-a55b`
2. Fallback: `nvidia/nemotron-3.5-super-vl-120b-a12b`
3. Fallback: `nvidia/nemotron-3.5-lightning-30b-a3b`

The workflow passes these identifiers explicitly, so older repository Actions variables cannot override the selected chain. Local runs can still override `NVIDIA_MODEL` and `NVIDIA_FALLBACK_MODELS` through environment variables.

## Workflow behavior

The strategy workflow runs the 30-day editorial sequence on five UTC slots per week. It no longer launches a full five-post generation on every daily schedule, avoiding unnecessary model/API usage and matching the planned publishing cadence.

GitHub Actions uses current Node 24-compatible action releases (`checkout@v7`, `setup-python@v7`, `upload-artifact@v7`). Tests run before the bot. Generated state is committed only after a successful run.

The strategy job passes the fixed NVIDIA NIM model chain listed above. Changes to the production model order must update the workflow, `bot.py` defaults, tests, and this documentation together.

## State files

`state/history.json` is the persistent deduplication, strategy, post-type diversity, and optional performance-feedback state. `state/latest_threads.txt` contains the publishable text. `state/latest_sources.txt` contains the sources actually used. `state/latest_content_evaluation.txt` contains the content-engine audit: facts, angles, scores, stress tests, and final decision. The workflow should archive the evaluation file together with the other state outputs.

## Performance feedback

Real post metrics can be recorded with `strategy_runner.record_performance()`. The engine stores impressions, views, likes, replies, reposts, quotes, profile visits, follows, plus normalized rates. These are diagnostic ratios, not a claim that a single metric equals "virality". No statistical learning is claimed until sufficient real observations exist.

## Safety around leaks

The bot may discuss reported leaks and legal actions, but it does not distribute leaked files, stolen credentials, piracy links, or instructions for accessing stolen material.

## Local verification

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m py_compile bot.py strategy_runner.py content_engine.py main.py
```
