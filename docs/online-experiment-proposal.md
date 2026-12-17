# Proposed offline-to-online recommendation experiment

This is a design proposal. No A/B test, business uplift, conversion or revenue
result has been measured in this project.

## Hypothesis and readiness

Control: the frozen repeat-recency/popularity baseline selected by development
MAP. Treatment: a separately versioned classical/neural retrieval plus learned
ranking candidate. R3-R7 do not establish that this treatment beats the control;
it should pass new forward-looking offline evaluation, serving parity and latency
checks before an online rollout. Do not use the already-consumed W12 to select
or repair the treatment. Inventory, policy and UI placement must match across arms.

## Assignment and exposure

Assign eligible consenting customers1:1 using a deterministic salted hash of
customer ID and experiment ID, before recommendation exposure. Keep assignment
sticky across sessions and devices where a stable account ID exists. Define guest
handling separately to avoid unit switching. Predefine segments using historical
activity, including cold users, and check randomization balance. Analyse by
assigned customer (intention to treat); also report actual exposure and compliance
without conditioning the primary result on post-treatment engagement.

## Metrics and guardrails

Primary business metric: purchase conversion per assigned customer during a
predeclared attribution window. Define conversion, eligible population and window
before launch. Estimate the difference in customer-level conversion proportions.

Secondary metrics: revenue per assigned customer, recommended-item purchase rate,
click-through rate, distinct catalogue coverage and repeat/new-item exposure.
Clicks are engagement signals rather than proof of purchase value. Revenue is
skewed; use customer-level robust/bootstrap intervals and disclose returns/cancelled
orders and attribution rules.

Guardrails: request error rate, p95 latency, availability/stock compliance, returns,
complaints, privacy incidents and exposure concentration. Predeclare acceptable
margins with the business and operations teams. Do not invent numeric margins
without baseline measurements or a risk decision.

## Analysis, duration and stopping

Use historical conversion and a business-relevant minimum detectable effect to
plan customer counts and experiment duration; no sample-size number is claimed
without those inputs. Cover whole weekly demand cycles. Predefine a fixed horizon
and95% intervals, or use a valid sequential design if interim decisions are needed.
Daily dashboard peeking must not become repeated unadjusted significance tests.
Report absolute effect, relative effect where the control rate is nonzero,
uncertainty and guardrail outcomes. Predeclare any segment comparisons and address
multiple testing. Keep repeated sessions/purchases within the assigned customer.

Check sample-ratio mismatch, logging/exposure parity, eligibility changes, bots,
novelty effects, seasonality/promotions, cross-device contamination and inventory
interference. A recommendation may change stock available to the other arm;
acknowledge that shared-catalogue interference can limit causal interpretation.

Immediately pause or roll back for privacy/security failures, severe service
errors or stock-policy violations. Other guardrail crossings follow the
predeclared sequential or fixed-horizon decision rules. Promote a treatment only
when the primary effect is practically meaningful with adequate uncertainty and
guardrails pass. Otherwise retain control and report the negative/inconclusive
result. Deployment complexity alone is never a reason to declare a win.
