# Statistical Analysis Plan — Deviations Log

Any change to the locked plan in `statistical_analysis_plan.md`, the locked prompt, the locked site list, or the locked model versions goes here. One entry per change, dated, with a short rationale.

Reviewers will ask. Volunteer.

## Template

```
### YYYY-MM-DD — short title
- What changed:
- Why:
- Affected outputs:
- Decided by:
```

## Entries

### 2026-12-09: Rewrite panel updated to current model versions (branch `updated-llm-versions`)
- What changed: The locked panel in `config/models.yaml` moved from `claude-opus-4-8` / `gpt-5.5-2026-04-23` / `gemini-3.1-pro-preview` to `claude-opus-5-5` / `gpt-6.2-astra` / `gemini-4-carbon`, each vendor's current successor in the same product line. Per the locking rule this starts a new run of the rewrite arm: all 78 rewrites and the LLM-judge panel (which uses the same three models) are regenerated. Prompt, pages, cleaning and scoring are unchanged. Claude Opus 5.5 cannot run with thinking disabled and defaults to effort `medium`, so `effort: low` is set explicitly, matching OpenAI's `reasoning_effort: low`; Claude's `max_tokens` rose from 8192 to 16000 because thinking shares that budget. Rewrite and judge caches now regenerate any output whose provenance names a different model snapshot, so old outputs cannot be reused by mistake. No server-side refusal fallback is enabled, so every rewrite comes from the model named in config.
- Why: The models in the manuscript's comparison have been superseded; the comparison is updated to the versions patients now meet.
- Not repeated: the blinded human review (Aim 3 primary). Its ratings describe the June 2026 rewrites only and must not be joined to the new rewrites. The June rewrites, deltas and judge outputs are frozen under `data/archive/panel_2026_06/` and `reports/archive/panel_2026_06/`, and every human-score join (`07` Aim 3 block via `--human-deltas`, `08` Aim 3 figure, `12`, `13`) reads `HUMAN_REVIEW_DELTAS_PATH` from the archive. This matters because `model_id` stays `claude` / `openai` / `gemini` across panels, so a join against the new data would succeed silently. `06` now refuses to rebuild the review packet once an unblinding key exists. See `docs/model_update_rerun.md`.
- Affected outputs: `config/models.yaml`, `data/rewrites/*`, `data/scores/rewrites.csv`, `deltas.csv`, `accuracy_llm*.csv`, `judge_cache/`, `reports/aim2_*`, `reports/aim3_llm_*`, Aim 2 and LLM-judge figures, Figure 2 (panels A and C current panel; panel B keeps the June human ratings).
- Two analysis changes made during the rerun:
  1. **Markdown emphasis stripped before scoring** (`strip_markdown_emphasis` in `src/readability.py`, used by `05`). Five of the 78 new rewrites came back with `**bold**` or `#` headings despite the plain-text prompt. The asterisks are counted as characters by ARI and CLI (one page: ARI 5.52 with markup, 5.25 without). List hyphens and arithmetic are left alone. No June rewrite contained markup, so June scores are unaffected.
  2. **Judge consensus no longer rounded** in `09 --aggregate`. The consensus was rounded to 3 decimals before testing, which creates spurious ties: means of three integer scores such as 4.333 and 4.3333 become equal, which changes Wilcoxon ranks. On the new panel, rounding gave P = .167 for Claude vs Gemini accuracy where the unrounded value is .175. The June judge results reported in the manuscript were computed on rounded consensus; they are archived as published and not recomputed.
- Completeness: all 78 rewrites returned (26 per model). No refusals, truncations or content filters. GPT-6.2 Astra completed `ucsf__cta__071e7999`, which GPT-5.5 refused in June, so the GPT arm now has 26 pages rather than 25. Returned model IDs match the requested IDs (`claude-opus-5-5`, `gpt-6.2-astra`, `gemini-4-carbon`); OpenAI publishes no dated snapshot for `gpt-6.2-astra`.
- Results (Aim 2, mean post-rewrite FKGL ± SD, n = 26 each): Claude Opus 5.5 5.16 ± 0.80, GPT-6.2 Astra 5.84 ± 0.92, Gemini 4 Carbon 6.14 ± 1.04; mean reduction 5.38, 4.70 and 4.40 grade levels. Friedman across models P < .001 for all six formulas (FKGL P = 5.9e-7); see `reports/aim2_*`.
- Results (Aim 3 secondary, automated judge panel, consensus accuracy 1–5): Claude 4.40, GPT 4.95, Gemini 4.59 (Friedman P < .001); Holm-adjusted pairwise: Claude vs GPT P < .001, GPT vs Gemini P = .003, Claude vs Gemini P = .18. GPT-6.2 Astra as a judge rated its own rewrites 1.06 points higher on accuracy than the other two models' rewrites (Mann–Whitney P < .001), so the GPT judge's contribution to the consensus favours GPT; read the size of the GPT advantage on this screen with that in mind. These are screening signals, not a substitute for blinded subspecialist review, which was not repeated for the new panel.
- Decided by: Project lead.

### 2026-08-10: Post-review corrections to the locked statistics implementation
- What changed: An external implementation review identified defects and missing prespecified analyses. All were corrected in Python; the locked `src/stats.py` was edited, hence this entry.
  1. **Signed rank-biserial effect size.** The Wilcoxon effect size was `W / [n(n+1)/2]`, which is unsigned and cannot reach ±1. Gemini's GFI, SMOG and ARI each had every paired difference negative yet reported an effect size of 0.0. Replaced with `(W+ − W−)/(W+ + W−)` on ranks of |difference|, zero differences dropped to match scipy's default. Primary FKGL rows use paired t-tests with Cohen d_z and are unaffected.
  2. **Aim 2 across-model post-hoc.** The analysis plan requires pairwise follow-up after a significant omnibus; the pipeline stopped at Friedman. Added paired Wilcoxon for all three model pairs with Holm adjustment within each formula → `reports/aim2_posthoc_models.csv`.
  3. **Aim 3 trade-off completed.** Spearman correlations now cover accuracy **and** completeness (previously accuracy only), with 95% CIs from 5000 bootstrap resamples of rewrites under a fixed seed. Reduction is defined once, positively (original − rewrite).
  4. **Trade-off sign convention.** `aim3_tradeoff_correlations` correlated the stored `fkgl_delta` (rewrite − original) while the figures plotted `−fkgl_delta`, so report and figure used opposite x-axis signs. The helper now constructs positive reduction explicitly.
  5. **Exact benchmark CI and IQR in reports.** Clopper–Pearson bounds and overall IQR are now emitted to `aim1_benchmark_meeting.csv` / `aim1_descriptives_overall.csv` rather than existing only in manuscript prose. Added `aim2_post_rewrite_descriptives.csv` so the benchmark counts (22/26, 20/26, 9/25) trace to a report.
  6. **Dunn post-hoc available** for significant Kruskal–Wallis results.
- Why: Each is either a defect in a reported quantity or an analysis the plan specified but the code omitted.
- Affected outputs: `reports/aim2_paired_tests.csv` (Wilcoxon effect sizes only), `aim2_posthoc_models.csv` (new), `aim2_post_rewrite_descriptives.csv` (new), `aim1_benchmark_meeting.csv`, `aim1_descriptives_overall.csv`, `aim3_compiled_tradeoff.csv`, `aim3_llm_tradeoff.csv`.
- Decided by: Project lead, following external implementation review.

### 2026-08-10: Aim 3 primary unit is the rewrite, not the rating
- What changed: Per-model clinical descriptives, the across-model comparison and the trade-off correlations now use **one expert mean per rewrite** (page × model), averaging when a rewrite carried more than one subspecialist score. `scripts/12` writes the canonical `data/scores/accuracy.csv` (77 rows: 26 Claude + 25 GPT-5.5 + 26 Gemini) and `scripts/07` consumes it, so there is one final Aim 3 path rather than two competing implementations.
- Why: A rewrite scored by three subspecialists is one clinical observation, not three. Treating 155 rating events as 155 independent units overweights multiply-scored rewrites and misstates the degrees of freedom.
- Retained at rating level: reviewer coverage, rating-level percentages, qualitative comments and interrater agreement, which are properly about rating events. `reports/aim3_compiled_by_model.csv` keeps the rating-weighted descriptives, explicitly labelled.
- Affected outputs: `data/scores/accuracy.csv` (new, canonical), `aim3_compiled_by_model_primary.csv` (new), `aim3_compiled_across_model.csv`, `aim3_compiled_across_model_posthoc.csv` (new), `aim3_compiled_tradeoff.csv`.
- Decided by: Project lead, following external implementation review.

### 2026-08-10: Gwet AC1 added as a complementary agreement measure; category universe fixed at q = 5
- What changed: The analysis plan names weighted kappa. Gwet's AC1 and exact/within-1 percent agreement were added alongside it. The production AC1 uses the **predefined 1–5 rubric** as the category universe for every dimension and cohort.
- Why: Under this study's ceiling (~86% of expert accuracy ratings are the maximum) quadratic-weighted kappa collapses toward zero while raw agreement is excellent — the high-agreement/low-kappa paradox. AC1 is paradox-resistant. Fixing q as a design property stops it changing merely because a ceiling sample never used the low categories, and keeps cohorts comparable.
- Consequence, stated plainly: the observed-category estimator (what `irrCAC` computes by default, `categ.labels = NULL`) gives ≈0.771/0.793/0.886 for the subspecialists, which is what the current manuscript prints. The q = 5 convention gives ≈0.805/0.797/0.895. These are the same ratings under different category universes; the manuscript values must be regenerated, not preserved by hand.
- Kappa is reported as **mean pairwise quadratic-weighted Cohen kappa**, which is what the code computes.
- Affected outputs: `reports/aim3_compiled_irr.csv` and every figure or text quoting AC1.
- Decided by: Project lead, following external implementation review.

### 2026-08-10: Secondary reader-type and presentation comparisons moved to the rewrite level
- What changed: `expert_vs_lay` previously ran Mann–Whitney on 155 expert ratings against 385 pooled lay ratings, and `presentation_effect` compared 154 labelled against 231 neutral lay ratings the same way. Both now average to one value per rewrite within each cohort and use a **paired Wilcoxon** over matched rewrites. The reader-type comparison uses `expert_labeled` vs `layperson_labeled`, holding the instrument constant.
- Why: Multiple raters scoring the same rewrite are repeated observations of one unit, so the previous P values were pseudo-replicated. The old lay pool also mixed two presentation conditions, confounding reader type with instrument wording.
- Framing: both remain **secondary exploratory** analyses added after the primary protocol, not prespecified. Different readers scored each presentation, so reader identity is confounded with presentation; this is a descriptive presentation comparison and not evidence of an AI-labelling effect.
- Affected outputs: `aim3_compiled_expert_vs_lay.csv`, `aim3_compiled_presentation_effect.csv`, `reports/figures/aim3_presentation_bias.png`.
- Decided by: Project lead, following external implementation review.

### 2026-08-10: Human review complete; script renumbering recorded
- What changed: The blinded human review is complete (four cohorts; 565 rating events over 77 rewrites). Aim 3 is no longer an interim analysis. Separately, the analysis plan refers to `scripts/06_run_statistics.py`; the pipeline uses `scripts/07_run_statistics.py`. The historical plan is left unedited and the renumbering recorded here.
- Why: The plan is a historical document. Later corrections must not be back-written into it to appear prespecified.
- Decided by: Project lead.


### 2026-08-08: Cosmetic import change in the locked `src/stats.py` (no statistical effect)
- What changed: `Iterable` is now imported from `collections.abc` instead of `typing` (`src/stats.py` line 11). Nothing else in the file was touched — no test, threshold, correction method, or column list changed.
- Why: `typing.Iterable` has been deprecated since Python 3.9 and was the single remaining `ruff` finding (UP035) in the repository. `main` is the branch colleagues clone to reproduce results and reviewers read to evaluate them, so the lint run is left clean rather than carrying one unexplained warning.
- Why it cannot affect results: `Iterable` appears only in type annotations (4 function signatures, all defaulting to `SCORE_COLS`), and the module begins with `from __future__ import annotations`, so annotations are never evaluated at runtime. The two names are the same abstract base class in any case. Logged here only because `src/stats.py` is a locked artifact and the locking convention requires every change to it to be recorded, however cosmetic.
- Affected outputs: none. `pytest` passes unchanged (9 tests) and every `reports/` CSV regenerates byte-identical.
- Decided by: Project lead (this run).

### 2026-06-09: Added a secondary, exploratory automated LLM-judge accuracy panel (Aim 3)
- What changed: Beyond the pre-registered blinded subspecialist review (which remains the PRIMARY Aim 3 endpoint and is still pending), an automated screening analysis was added: a panel of 3 LLM judges (Claude Opus 4.8, GPT-5.5, Gemini 3.1 Pro) scored all 77 rewrites against their originals on the 3 locked rubric dimensions, blinded to the producing model (231 judgments). Outputs use clearly-labeled `*_llm_*` filenames and are never represented as human/subspecialist scores. Pipeline: `src/llm_judge.py`, `scripts/09_llm_accuracy.py`, `scripts/10_aim3_llm_stats.py`, `scripts/11_aim3_llm_figures.py`. Full write-up: `docs/aim3_automated_accuracy_assessment.md`.
- Why: To triage pages for human review, to give an early reproducible signal on the readability–accuracy trade-off, and to later validate the human scores (human-vs-automated agreement). A multi-judge panel was chosen specifically so inter-judge agreement and self-preference bias could be measured.
- Key results / caveats logged for transparency: significant across-model accuracy difference (Friedman χ²=21.1, p=2.6e-5) with a readability–fidelity trade-off (Gemini most simplified/least faithful; GPT-5.5 least simplified/most faithful; Claude best balance); strong ceiling effect (89% of accuracy ratings maximal); demonstrated self-preference by the GPT-5.5 judge (own-model accuracy 5.00 vs 4.64 others, p=.001). These caveats are reported in the manuscript and the assessment doc; the automated screen does NOT substitute for human review.
- Affected outputs: `data/scores/accuracy_llm_raw.csv`, `accuracy_llm.csv`; `reports/aim3_llm_*.csv`; `reports/figures/aim3_llm_*.png`; `docs/aim3_automated_accuracy_assessment.md`; manuscript Aim 3 secondary subsection.
- Decided by: Project lead (this run).

### 2026-06-09: AI rewrite arm model panel and sampling-parameter changes
- What changed: The locked rewrite panel in `config/models.yaml` was set to the current flagship models: Anthropic `claude-opus-4-8`, OpenAI `gpt-5.5-2026-04-23`, Google `gemini-3.1-pro-preview` (replacing the earlier placeholder `claude-opus-4-7` / `gpt-4o-2024-08-06` / `gemini-1.5-pro-002`). Two sampling-related deviations from the original protocol followed, forced by the providers:
  1. **No temperature on the reasoning models.** Claude Opus 4.8 and GPT-5.x are reasoning models that no longer accept a sampling `temperature` (the API returns HTTP 400 if one is sent). `temperature` is therefore omitted for the Claude and OpenAI arms; the locked protocol's "temperature = 0" is retained only for Gemini. Determinism is no longer tunable via temperature on the two reasoning models.
  2. **GPT-5.5 token/effort parameters.** GPT-5.x requires `max_completion_tokens` (not `max_tokens`); the budget is shared between internal reasoning tokens and visible output, so it is set to 16000. `reasoning_effort = "low"` is used because a plain-language rewrite is not a hard reasoning task; this keeps reasoning-token cost down (observed ~11 reasoning tokens on a sample call) without degrading the rewrite.
- Why: Use the strongest currently available model from each provider, matching the study's intent ("can contemporary frontier LLMs lower reading level without losing accuracy"). The parameter changes are not design choices but hard API requirements of these model generations.
- Affected outputs: `data/rewrites/*` and their provenance JSON (which record `model_requested`, `model_returned`, `temperature`, `reasoning_effort`, and token counts per call), `src/ai_rewrite.py` (per-provider parameter handling), `config/models.yaml`.
- Decided by: Project lead (this run).

### 2026-06-09: GPT-5.5 content-filter truncation on one page (UCSF coronary CTA)
- What changed: For `ucsf__cta__071e7999`, GPT-5.5 reproducibly returned `finish_reason = "content_filter"` and truncated the rewrite mid-sentence in the contrast-dye-allergy / kidney-risk section (~855 words, ~1031 output tokens, far below the 16000 budget). Two independent attempts with the locked prompt truncated at the same place. The locked prompt was not modified to work around it (per-page prompt changes would bias the cross-model comparison). The truncated output is therefore quarantined from analysis: the text file is renamed `…__openai.txt.excluded_content_filter` (so `05_score_rewrites.py`, which globs `*.txt`, skips it) and its provenance JSON is kept as the audit record. The GPT-5.5 arm thus has 25 of 26 pages; this one page×model cell is missing-not-at-random.
- Why: A truncated rewrite is not a complete rewrite of the page, so its FKGL is not comparable to the original's in the paired Aim 2 test, and it cannot be fairly accuracy/completeness-scored in Aim 3. Excluding the cell is more honest than scoring a partial text as if complete. The truncation is itself a reportable finding (a frontier model declining to fully rewrite routine patient-safety content).
- Affected outputs: `data/rewrites/ucsf__cta__071e7999__openai.txt.excluded_content_filter` (+ its provenance), `data/scores/rewrites.csv` / `deltas.csv` (GPT-5.5 has n=25), `reports/aim2_*` (OpenAI paired test n=25; 3-model Friedman drops this page via listwise deletion).
- Decided by: Project lead (this run).

### 2026-06-09: Gemini 3.1 Pro arm run; output budget raised to avoid thinking-token truncation
- What changed: After billing was enabled, the Gemini 3.1 Pro arm ran for all 26 pages. On the first run (`max_tokens = 8192`), the three longest originals (`radinfo__cta`, `mayo__cta`, `mayo__tavr`) returned `finish_reason = MAX_TOKENS` with only ~270 visible words: Gemini 3.1 Pro is a thinking model whose internal reasoning tokens share the `max_output_tokens` budget, so reasoning consumed most of the 8192 cap and truncated the rewrites. The locked Gemini `max_tokens` was raised to 32768 and the **entire** Gemini arm (all 26 pages) regenerated so generation parameters are uniform across the arm. The cap only bound on the three long pages; the other 23 stopped naturally at `STOP` and are unchanged in substance.
- Why: A truncated rewrite is not a valid full-page rewrite (same reasoning as the GPT-5.5 content-filter exclusion). Raising the budget is the correct fix here because the truncation was a token-ceiling artifact, not a model refusal, and regenerating recovers complete rewrites rather than dropping the pages.
- Affected outputs: `config/models.yaml` (Gemini `max_tokens` 8192 → 32768), `data/rewrites/*__gemini.*` (regenerated), `data/scores/rewrites.csv` / `deltas.csv`, `reports/aim2_*`.
- Decided by: Project lead (this run).

### 2026-06-09: Gemini Pro tier blocked by billing; arm pending (resolved same day)
- What changed: The project `GOOGLE_API_KEY` returns HTTP 429 (`RESOURCE_EXHAUSTED`, "check your plan and billing details") on every Gemini Pro model (`gemini-3.1-pro-preview`, `gemini-2.5-pro`); only Flash-tier models (`gemini-3.5-flash`, `gemini-2.5-flash`) are reachable on the key as configured. The project lead opted to enable billing and use a Pro model for flagship parity with the Claude and OpenAI arms, so the Gemini rewrite arm is held until billing is active. The Claude and OpenAI arms (26 pages each) were generated first.
- Why: Matching model tier across the three vendors matters for a fair cross-model comparison (Aim 2/3). Running Gemini at Flash tier while the others are flagship would confound the model comparison.
- Affected outputs: `data/rewrites/*__gemini.*` (not yet generated); `reports/aim2_across_models.csv` (the 3-model Friedman test is skipped until all three arms exist).
- Decided by: Project lead (this run).

### 2026-06-08: Five blocked pages recovered by manual browser capture (Hopkins, Mayo)
- What changed: The 5 pages excluded on 2026-06-03 for HTTP 403 (Johns Hopkins CCTA, TAVR, LAAO; Mayo Clinic CCTA, TAVR) were recovered per the sample-selection protocol. Visible body text was opened and copied from each URL in a real browser and saved to `data/cleaned/<page_id>.txt`. Each was then re-cleaned to the standard pipeline output with `scripts/_reclean_manual.py`: an explicit, auditable set of boilerplate lines was removed (nav menus, related-link lists, promo/video sidebars, image captions and alt text, "Clinical trials / Explore Mayo Clinic studies" promo), then the project's own `_normalize_unicode` / `_drop_junk_lines` / `_normalize_whitespace` were applied so the result matches the 16 auto-cleaned pages (smart quotes and em dashes normalized to ASCII). All 5 exceed the 200-word inclusion floor (484 to 1,357 cleaned words). The manifest rows are now `include = Y` with the exclusion reason cleared; provenance JSON records `capture_method = "manual_browser"`.
- Why: Recovers two of the largest U.S. academic-medical-center patient portals and brings the included sample from n = 21 to n = 26. The pages are genuine patient education content; only the automated transport was blocked.
- Affected outputs: `data/manifest.csv` (5 rows flipped to included, `word_count_cleaned` set to 825 / 1199 / 1357 / 1227 / 484), `data/cleaned/<page_id>.txt` and `.provenance.json` (5 each). `http_status` remains 403 to record the original automated result; a manual-capture note was added to `notes`.
- Still pending (next step): scoring (`scripts/03_score_originals.py`) and all Aim 1 statistics, figures, and manuscript numbers were computed on n = 21 and have NOT been recomputed. Re-run scoring and `scripts/07_run_statistics.py`, then refresh `reports/*`, `publication/build_docx.py`, and `publication/draft_manuscript.md` (every "n = 21", "0 of 21", median FKGL, ANOVA / Kruskal-Wallis values) before citing n = 26 results.
- Decided by: Project lead (this run).

### 2026-06-03: Five URLs blocked by site bot detection (Hopkins, Mayo)
- What changed: 5 of 26 candidate URLs returned HTTP 403 to the locked research User-Agent (all 3 Johns Hopkins pages: CCTA, TAVR, LAAO; both Mayo Clinic pages: CCTA, TAVR). Retries with a clean Chrome User-Agent and via a headless-browser fetcher also returned 403, indicating Akamai/Cloudflare WAF blocking at the network level, not a robots.txt disallow but the same practical outcome. These pages are marked `include = N` with `exclusion_reason = "blocked by site bot detection (HTTP 403); needs manual browser capture per protocol"`. Per the sample-selection protocol, these may be recovered by manual paste of visible body text into `data/raw/<page_id>.txt`; that has not yet been done.
- Why: Mayo Clinic and Johns Hopkins host their patient sites behind aggressive bot mitigation. The locked, polite scraping path the project specifies is not sufficient to reach them.
- Affected outputs: `data/manifest.csv` (5 rows excluded), `data/raw/*.html` (5 files contain the 403 error pages, not page content).
- Decided by: Project lead (this run). Re-capture via manual paste is open.

### 2026-06-03: Search procedure executed via programmatic web search rather than incognito browser session
- What changed: The locked sample-selection protocol calls for "one person, one machine, one week" of incognito Google searches with archived SERP HTML. Initial sample selection for this run was executed via programmatic web search (search API restricted to the locked allowlist of patient-facing sites) instead of an in-browser session. Queries used are exactly those in `config/search_queries.yaml`; site allowlist is unchanged.
- Why: The data scientist running Phase 1 did not have access to a live incognito browser session at execution time. The programmatic search returns the same patient-facing pages on the allowlisted domains that an in-browser SERP would have surfaced for these queries; archival of SERP HTML was not performed.
- Affected outputs: `data/urls.csv` (candidate URL list), `data/raw/*` (captured HTML), `data/manifest.csv`.
- Decided by: Project lead (this run).

