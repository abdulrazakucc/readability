# Rerun of the AI rewrite arm with updated model versions

Branch: `updated-llm-versions` (created 2026-12-09 from `main`).

## What this branch is for

The manuscript's model comparison used the June 2026 panel. Each vendor has since
released a newer flagship. This branch reruns the AI rewrite arm on the current
models and recomputes the readability comparison (Aim 2) and the automated
LLM-judge panel (Aim 3 secondary). The human review is **not** repeated.

| id | Previous run (on `main`) | This branch | List price per 1M tokens (in / out) |
|---|---|---|---|
| `claude` | `claude-opus-4-8` | `claude-opus-5-5` | $4 / $20 |
| `openai` | `gpt-5.5-2026-04-23` | `gpt-6.2-astra` | $8 / $40 |
| `gemini` | `gemini-3.1-pro-preview` | `gemini-4-carbon` | $4 / $20 |

Each new model is the direct successor in the same product line: Opus to Opus,
OpenAI's flagship to its flagship, and Google's strongest reasoning model in
place of 3.1 Pro (Google no longer uses the "Pro" name for its top tier).
Prompt (`prompts/rewrite_v1.txt`), pages, cleaning, and readability scoring are
unchanged, so the only thing that differs from the previous run is the models.

## What changes and what does not

Recomputed on this branch:

- `data/rewrites/*` (all 78 rewrites, 26 pages x 3 models)
- `data/scores/rewrites.csv`, `data/scores/deltas.csv`
- `reports/aim2_*` and the Aim 2 figures
- `data/scores/accuracy_llm*.csv`, `data/scores/judge_cache/`, `reports/aim3_llm_*`
  and the LLM-judge figures. The judge panel is the same three models as the
  rewrite panel, so it moves to the new models too.

Not recomputed, and must not be mixed with the new results:

- **Aim 1** (`data/scores/originals.csv`, `reports/aim1_*`). The original pages
  have not changed, so these numbers are identical.
- **Aim 3 primary, the blinded human review.** Reviewers scored the June 2026
  rewrites. Those scores (`data/scores/accuracy.csv`, `data/review/`,
  `reports/aim3_compiled_*`) describe the **previous** model versions. They
  cannot be attached to the new rewrites: human accuracy is joined on
  (`page_id`, `model_id`), and `model_id` is still `claude` / `openai` / `gemini`,
  so a join against the new rewrites would succeed without error.

## How the two panels are kept apart in code

- The June 2026 panel's rewrites, scores and judge cache are frozen in
  `data/archive/panel_2026_06/`; its reports and figures are in
  `reports/archive/panel_2026_06/`.
- `HUMAN_REVIEW_DELTAS_PATH` and `HUMAN_REVIEW_MODEL_NAMES` in `src/config.py`
  point every human-score analysis (`07` Aim 3 block, `08` Aim 3 figure, `12`,
  `13`, panel B of `19`) at that frozen panel. Rerunning `12` reproduces
  `reports/aim3_compiled_*` byte for byte.
- Current-panel display names come from `display_name` in `config/models.yaml`
  (`current_model_names()`), so figures cannot carry stale model names.
- `06` refuses to rebuild the review packet once `unblinding_key.csv` exists.
- `07` and `10` delete their post-hoc file when the omnibus test is not
  significant, so a previous run's pairwise results cannot survive a rerun.

## Steps for each provider (do these before running anything)

Put each key in `.env` (copy `.env.example` if `.env` does not exist). Never
commit `.env`.

### Anthropic (Claude Opus 5.5)

1. Sign in at https://platform.claude.com (the Claude Console). This is a
   separate account from a claude.ai chat subscription; a Claude Pro or Max
   plan does not include API usage.
2. Billing: buy prepaid credits (Settings, then Billing). $20 covers this rerun
   with a wide margin.
3. Create an API key (Settings, then API keys) and set `ANTHROPIC_API_KEY` in `.env`.
4. Check that the key can reach the model:
   `.venv/bin/python scripts/04_generate_rewrites.py --only-model claude --only-page acc__cta__c5b9cb9c`

### OpenAI (GPT-6.2 Astra)

1. Sign in at https://platform.openai.com. A ChatGPT Plus or Pro subscription
   does not include API usage; API billing is separate.
2. Billing: add a payment method and prepaid credit. $20 to $30 is enough.
3. Check the key's project has access to `gpt-6.2-astra` (Settings, then
   Limits / Models). Some new models need organization verification first; if
   the API returns 403 or "model not found", complete verification there.
4. Use the existing `OPENAI_API_KEY` if its project has credit, or create a new key.
5. Spot-check: `--only-model openai --only-page acc__cta__c5b9cb9c`.

### Google (Gemini 4 Carbon)

1. Sign in at https://aistudio.google.com with the account that owns the
   current `GOOGLE_API_KEY`.
2. Gemini 4 Carbon is not on the free tier. Billing must be active on the
   Google Cloud project behind the key (it was enabled for the June run; check
   that it still is).
3. Spot-check: `--only-model gemini --only-page acc__cta__c5b9cb9c`.
   The pipeline still uses the older `google-generativeai` SDK. If the
   spot-check fails with a model-not-supported error, the Gemini client in
   `src/ai_rewrite.py` must move to the `google-genai` SDK first; that is a code
   change to log in `docs/stats_deviations.md`.

### Cost

From the token counts of the June run, the 78 rewrites cost about $3 at the new
list prices, plus reasoning tokens (billed as output and not counted in the
guardrail estimate). The judge panel (234 calls, each reading an original and a
rewrite) costs a few times that. Budget about $50 across all three providers.

## Run order

```bash
# 1. Spot-check each model on one page (commands above), read the three outputs.

# 2. Full rewrite arm. Existing rewrites from the old models are detected as stale
#    (their provenance names the old snapshot) and regenerated automatically.
.venv/bin/python scripts/04_generate_rewrites.py --confirm-cost

# 3. Readability of the new rewrites (Aim 2)
.venv/bin/python scripts/05_score_rewrites.py

# 4. Statistics and figures (human-score joins use the frozen June panel)
.venv/bin/python scripts/07_run_statistics.py
.venv/bin/python scripts/08_generate_figures.py

# 5. Automated LLM-judge panel on the new rewrites (Aim 3 secondary).
#    Cached judgments from the old judge models are detected and rescored.
.venv/bin/python scripts/09_llm_accuracy.py
.venv/bin/python scripts/09_llm_accuracy.py --aggregate
.venv/bin/python scripts/10_aim3_llm_stats.py
.venv/bin/python scripts/11_aim3_llm_figures.py

# 6. Figure 2 (panels A and C current panel, panel B June panel) and displays
.venv/bin/python scripts/19_model_comparison_figure.py
.venv/bin/python scripts/21_build_submission_displays.py
```

Do **not** run on this branch:

- `06_build_review_packet.py` (it now refuses): rebuilding would replace the
  packet text the returned score sheets refer to.
- `12` / `13` need not be rerun: the human results do not change. Rerunning them
  is safe and reproduces the same outputs.

## Things to check after the run

- Refusals, truncations and content filters: read `finish_reason` and
  `refusal_flag` in every `data/rewrites/*.provenance.json`. In June, GPT-5.5
  hit a content filter on `ucsf__cta__071e7999`. The new model may or may not do
  the same. (Result: GPT-6.2 Astra completed that page. The June
  `.excluded_content_filter` marker is kept in `data/archive/panel_2026_06/rewrites/`
  as the record and removed from the live rewrite folder.) Claude
  refusals now come back as `finish_reason = "refusal"` and are flagged. No
  automatic fallback to another model is enabled, on purpose: a fallback would
  answer with a different model and break the comparison.
- `model_returned` in each provenance file. OpenAI publishes no dated snapshot
  for `gpt-6.2-astra`, so record the returned ID in the manuscript methods.
- Log the full run in `docs/stats_deviations.md` (date, models, the human review
  limitation, any exclusions).

## How the manuscript should describe this

The human review (Aim 3 primary) was done on the June 2026 rewrites. If the
readability comparison is updated to the new models, the manuscript has to say
that the human accuracy ratings describe the earlier model versions, or report
both runs side by side. The readability and the human accuracy results can no
longer be presented as coming from the same rewrites.
