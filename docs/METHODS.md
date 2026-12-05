# Experiment analysis design

## Decision contract

Historical randomization unit is a customer record. Treatment arms are Mens E-Mail, Womens E-Mail, and No E-Mail, as named by the publisher. The two email creatives are analyzed separately; pooling would define a different treatment. The public release tracks outcomes over two weeks after a campaign, with no assignment timestamp or user ID.

Primary metric: binary conversion/customer. Primary family: two two-sided contrasts, each email versus no email. Practical hurdle: an illustrative +0.2 percentage-point conversion increase. This hurdle is an analyst's future-design assumption, not the publisher's business requirement. Claiming an effect is above the hurdle requires an interval lower bound above .002, not only a p-value below .05. The analysis is retrospective and not preregistered.

Secondary metrics: visits/customer and spend/customer. Spend is revenue and has no contact-cost or margin deduction. User fatigue, unsubscribes, retention and delivery failures are absent. A real launch would require those guardrails and mature follow-up before readout.

## Integrity

Validate expected 64,000 rows, required completeness, three arm labels, binary flags, nonnegative spend/history and conversion implying a visit. Audit sample ratios against the publisher's 1:1:1 assignment and standardized mean differences for numeric pre-treatment fields. The check is a diagnostic and does not prove randomization correctness, covariate balance on all fields, or the absence of interference. Apparent duplicate records are retained because no identifiers establish duplicate people.

## Inference

Each primary p-value uses a pooled two-proportion z test. Holm's step-down correction controls the familywise error rate over the two comparisons. Each difference interval is an unpooled normal interval at 97.5% individual confidence, yielding approximate at-least-95% familywise confidence via Bonferroni. These conservative intervals are distinct from Holm-inverted intervals. Revenue and visits have unadjusted large-sample mean-difference intervals and are descriptive. No direct creative-versus-creative winner claim is supported by the two primary contrasts.

For an adjusted revenue estimate, subset each treatment/control pair, center log1p(pre-year spend) within the pair, and regress follow-up spend on intercept, treatment, centered covariate and their interaction. The treatment coefficient estimates the adjusted mean contrast; HC3 supplies robust uncertainty. No constant variance or guaranteed precision improvement is assumed, and no post-treatment covariates enter adjustment.

## Future experiment plan and peeking

Power planning sets an external illustrative 1% baseline, .2 percentage-point absolute MDE, two-sided alpha=.025 and 80% power for each contrast. `NormalIndPower` with Cohen's h yields equal per-arm sample sizes. A shared control supports both tests; Bonferroni alpha remains conservative under dependence. Per-comparison power is not joint power. Duration needs eligible traffic estimates plus two-week follow-up, neither supplied here.

A seeded synthetic null simulation uses 4,000 experiments, 30 days, 200 users/arm/day and p=.05 in both arms. It compares the final-day z test with any-day significance. These generated counts are a methodology demonstration, never merged with the real data. Production monitoring requires a fixed decision horizon or a validated sequential procedure; repeatedly checking fixed-horizon p-values is not such a procedure.
