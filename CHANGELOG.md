# Changelog

All notable changes to Thread Bot are documented here.

## [Unreleased]

### Fixed
- The NIM client now explicitly requests non-streaming JSON, limits each model to one HTTP attempt before the existing delayed primary retry/failover, and stops immediately on shared authentication/billing errors (401/402).
- The strategy Actions job now forwards the documented `NVIDIA_MODEL` and `NVIDIA_FALLBACK_MODELS` variables with defaults matching the README.
- Nvidia NIM fallbacks `openai/gpt-oss-20b` and `openai/gpt-oss-120b` reached end of life (HTTP 410, absent from the live /v1/models endpoint); default fallback is now `minimaxai/minimax-m3.1-flash` (verified present on /v1/models), and the primary model gets one extra transport retry after a 20s backoff before fallback.
- Strategy posts hardcoded `SOURCE: NEWS 1`, so the first fetched article was recorded as used and reported in `latest_sources.txt` instead of the article the pipeline actually selected. The real story stayed eligible for reuse on the next run.
- Relatable topic rotation never advanced in strategy mode, so every humor/question slot reused the same topic; once all topics were used it also restarted at the first one instead of the least recently used.
- `save_state` deduplicated `recent_post_types` and `recent_engagement_patterns`, erasing the repeat history the diversity fields exist to record, and kept the oldest occurrence of set-like history so re-used titles/URLs aged out early.
- A confidently contradicted claim was diagnosed as a `final_decision` reject and marked recoverable, triggering a pointless full pipeline retry; it is now an unrecoverable `fact_check` reject.
- The factuality gate passed weakly supported claim sets when no claim was flagged `central`; low average confidence now fails the gate.
- The typed idea decision checked hard dimensions before fact confidence and disagreed with the legacy path on low fact confidence.
- Provider diagnostics labeled the angle stage `unknown` (prefix mismatch with the real prompt), stress-test rejections were retried with a brief blaming invalid JSON, and successful runs were reported as `STAGE: unknown`.
- Article relevance matched substrings (`ai` inside `said`, `against`); it now matches whole words with simple plurals.
- `render_report` printed `POST TYPE None` for legacy runs, angle types were stored unnormalized, and the diagnostics report failed if `state/` did not exist.

### Changed
- Sequence history is capped, not deduplicated; set-like history keeps each item's latest position.
- `.gitignore` excludes the atomic-write temp file `state/*.tmp`.

## [2.3.0] — 2026-09-12 — Vesper

### Added
- Structured, sanitized pipeline diagnostics covering provider requests/responses, validation, scoring, rejection stage, and final outcome.
- Recovery for recoverable idea-gate and stress-test rejections with a stricter retry brief.
- Regression coverage for compact, punchy editorial briefs and strategy-pipeline recovery/diagnostics.

### Changed
- Strategy pipeline failures now preserve the original validation/provider cause when a retry also fails.
- Rejection errors now report the pipeline stage and reason instead of collapsing distinct failure modes into a generic validation failure.
- Editorial briefs now explicitly enforce compact Threads copy, stronger closing lines, and avoidance of generic calls to action.

### Verified
- Latest GitHub Actions workflow run passed the full `test` job, including unit tests and Python compilation.
- The same run passed the scheduled strategy job and persisted state successfully.

## [2.2.2] — 2026-09-11

### Fixed
- Added resilient parsing for valid JSON surrounded by model prose or markdown fences.
- Added one strict JSON-only retry when an LLM response is not parseable, without weakening factuality gates.

## [2.2.1] — 2026-09-11

### Fixed
- Strategy editorial instructions and relatable context are now passed as an editorial brief instead of being mixed into the source topic sent to fact checking.
- Fact checking is restricted to source-topic claims, while editorial format, hook, and audience direction are applied during angle generation and drafting.
- Added regression coverage for the source-topic/editorial-brief boundary.

## [2.2.0] — 2026-09-11

### Added
- Staged Threads content evaluation pipeline: topic, fact check, diverse angles, idea scoring, draft, quality scoring, stress tests, and final decision.
- Deterministic weighted idea and quality scores with factuality gates.
- Performance feedback storage and normalized engagement metrics for later calibration.
- `state/latest_content_evaluation.txt` evaluation artifact.

### Changed
- The scheduled strategy runner now selects and publishes only ideas that pass the content pipeline.
- `REWRITE` decisions receive a second evaluation pass and are never published as-is.
- Pull requests now execute the unit-test job without calling external content-generation APIs.

## [2.1.0] — 2026-09-03

### Added
- URL canonicalization and publication-time validation for fetched news.
- Explicit runtime validation for required secrets.
- Configurable Hugging Face image model via `HF_IMAGE_MODEL`.
- Opt-in LLM quality scoring through `ENABLE_LLM_SCORING`.
- Stronger unit coverage for URL normalization, parser metadata, duplicate sources, state schema, and source-report consistency.

### Changed
- NewsAPI authentication now uses the `X-Api-Key` header and an explicit `to` cutoff.
- The generator now requires unique news sources, valid topic tags, sequential post numbering, and consistent `TOPIC_TAG`/`SOURCE` pairs.
- Recent titles are included in generation context to reduce repeated posts.
- Only source articles actually used by generated posts enter history, and the sources report now matches the generated content.
- State schema is versioned at `2` while remaining backward-compatible with the previous history structure.
- Routine code pushes no longer trigger a complete bot execution; the workflow runs on schedule or manual dispatch.
- GitHub Actions upgraded to Node 24-compatible `checkout@v7`, `setup-python@v7`, and `upload-artifact@v7`.
- State commits occur only after a successful bot run.

### Fixed
- A source could previously be recorded in history even when the LLM never cited it.
- `latest_sources.txt` could describe candidate articles that were not actually used.
- Duplicate NEWS source markers could pass validation.
- Unknown or mismatched `TOPIC_TAG` values could pass validation.
- Article URLs with tracking parameters could evade deduplication.
- Future or malformed publication timestamps could enter the news pool.
- The previous default scoring behavior could multiply OpenRouter traffic on every generation retry.
- Repository maintenance pushes could unnecessarily launch a full content-generation run.

## [2.0.0] — 2026-08-25

See the previous release notes for the initial hardened multi-topic runner, source-grounded generation, atomic state handling, optional enrichment, and CI stabilization.
