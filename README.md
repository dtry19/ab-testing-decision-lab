# A/B Testing Decision Lab

**Evaluate a randomized campaign with a metric contract, power plan, integrity checks and a launch decision.**

A real randomized-test analysis using Kevin Hillstrom’s 64,000-customer MineThatData email challenge. It answers: **Does either campaign improve conversion over no email, and is the evidence sufficient for a rollout decision?**

![Analysis results](reports/experiment.png)

## What the analysis found

- Audits all **64,000 randomized customer records**, with sample-ratio-mismatch **p = 0.904** and audited numeric covariate imbalance below **0.009**.
- Reports conversion lift for two email-versus-control comparisons with **Holm-adjusted p-values** and **Bonferroni familywise confidence intervals**.
- Builds a prospective power plan, descriptive visits/revenue analysis, and HC3 covariate-adjusted spend estimates.
- A separate synthetic null simulation shows **4.5%** false positives at a fixed readout versus **28.4%** with unrestricted daily peeking.

Both campaigns improve conversion versus control under this analysis. Profitability, a direct comparison between the campaigns, and TikTok product impact remain unanswered.

## Match to the data science role

A/B testing, experiment design, statistical inference, success metrics, product decisions, Python and SQL. The project follows the job listing's decision loop: define a metric, check evidence, quantify uncertainty, and recommend a next action. It demonstrates methods on public benchmark data; transfer to a social product requires its own metric and experiment design.

## Reproduce

Python 3.11 recommended; requires `curl` for verified downloads. Run from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/fetch_data.py
python src/analyze.py
```

The walkthrough notebook additionally requires a Jupyter/IPython environment; it is optional for the pipeline.

Raw inputs are downloaded locally and excluded from Git. Every input is pinned by SHA-256 in `data/manifest.json`; unexpected source changes stop the run. No API key or paid service is required. Outputs include CSV evidence, a chart, JSON diagnostics, and a decision memo. SQLite files are rebuilt locally and ignored. GitHub Actions runs tests and the full analysis, then uploads reports; it depends on public source availability. Minor floating-point/PNG differences across platforms are possible.

## Read the work

- [`reports/decision_memo.md`](reports/decision_memo.md): evidence, recommendation and limitations.
- [`docs/METHODS.md`](docs/METHODS.md): analysis choices and product interpretation.
- [`docs/WALKTHROUGH.ipynb`](docs/WALKTHROUGH.ipynb): a report-reading notebook; the authoritative pipeline is `src/analyze.py`.
- [`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md): questions to work through before discussing the project.
- [`DATA_SOURCES.md`](DATA_SOURCES.md): provenance, citations and data terms. MIT covers code only.

This is an independent, AI-assisted portfolio analysis of historical public data. It does not claim a production deployment, employer affiliation, stakeholder adoption, or measured business impact. The author should reproduce and understand the analysis before representing it in an interview.

## Companion projects

[Product Growth Forecasting](https://github.com/dtry19/product-growth-forecasting) | [Causal Impact Benchmark](https://github.com/dtry19/causal-impact-benchmark)
