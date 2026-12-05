# Experiment decision memo

**Decision:** Both campaigns improve conversion relative to no email under the implemented multiplicity-adjusted analysis. Do not choose a winner between campaigns from these control contrasts. Validate margin and contact costs before recommending a profitable rollout; the Mens E-Mail lower bound exceeds the illustrative +0.2 percentage-point hurdle, while the Womens E-Mail lower bound does not. This is a comparison with the hurdle, not evidence of a head-to-head creative winner.

## Evidence

- Mens E-Mail: 0.681 percentage-point conversion lift; familywise interval [0.474, 0.887]; Holm p=3.046e-13.
- Womens E-Mail: 0.311 percentage-point conversion lift; familywise interval [0.127, 0.495]; Holm p=0.0001571.

Sample-ratio-mismatch p=0.904 for the three arms versus 1:1:1; maximum absolute pre-treatment standardized difference across the audited numeric features is 0.009. These checks did not establish perfect implementation: no assignment logs, user identifiers or exposure timestamps are available.

## Measurement and inference

The unit is the released customer record. Primary metric is conversion within the publisher's two-week follow-up; compare each email with no email using intent-to-treat assignment. A pooled two-proportion z test supplies each two-sided p-value; Holm adjusts the two primary tests. Unpooled normal risk-difference intervals use Bonferroni 97.5% individual coverage for at least approximate 95% familywise coverage. Intervals and Holm tests need not invert one another exactly. Large counts support normal approximation.

Visits and spend/customer are secondary, with unadjusted descriptive intervals and no confirmatory launch claim. A separate Lin-style spend regression centers log1p(previous-year spend), includes treatment and interaction terms, and uses HC3 errors. Prior spend is a covariate, not a same-window repeat outcome; this is regression adjustment, without a promised variance reduction. Spend is revenue, not profit. No unsubscribe, latency, retention or content-quality guardrails are present. These would be necessary for a product experiment.

## Planning the next experiment

An illustrative future design assumes 1% baseline conversion, 0.2 percentage-point absolute MDE (20% relative), 80% power per comparison and conservative two-sided alpha=.025. It requires about 51,597 users per arm (154,791 total for three equal arms). This is a normal-approximation planning calculation, not observed power or a statement about the historical design. Power for simultaneously detecting both effects is not guaranteed to be 80%. Estimate traffic and enforce a fixed horizon covering the full follow-up before launching; no calendar duration can be inferred here.

A separate seeded synthetic null simulation gives 4.5% false positives at a fixed day-30 readout versus 28.4% when declaring success at any daily p<.05. It illustrates repeated-peeking risk, not results from the real experiment. A production team should fix the horizon or use a valid sequential design.

## Limits

This is a retrospective analysis plan written after the public dataset existed, not a preregistration. Random assignment is described by the publisher and cannot be independently reconstructed. Do not remove apparently duplicate rows without identifiers: distinct customers can have identical released attributes. Exploratory segments would require held-out confirmation. The dataset concerns a 2008 retail campaign; TikTok retention, recommendation metrics, network effects and modern email performance do not follow from it.
