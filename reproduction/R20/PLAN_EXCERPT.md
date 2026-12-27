# R20 selection protocol and reporting criteria

This summary covers the shared-endpoint comparison in the [earlier analysis record](https://github.com/HanGeJ/Pedestrian-Motion-Audit/blob/3cb9878b7d2ba540fb7811e70487db41f2a136b4/reproduction/R20/PLAN_EXCERPT.md). The study team had inspected earlier source results before defining this comparison. There was no independent preregistration.

## Paired selection

Thirteen analytical rules and five fitted variants received a common bank of twenty endpoint proposals based on observed history. The Search policy selected methods using inner validation minima over proposals for ADE and DIME separately. The Fixed policy used the same history-selected index for both criteria. Scores were pooled over validation windows and fitted seeds. The two methods selected under each policy were evaluated at the same highest-scoring endpoint with matched seeds. A zero difference in final displacement error follows from the shared endpoint and serves as an implementation check. The forecasts were scored without alignment to the test endpoint.

## Outcomes and inference

The motion outcomes were absolute speed error, circular turning error and vector velocity error. ADE and FDE at the selected endpoint served as diagnostics. The study evaluated withheld timestamps and both directions of the EPFL comparison. Repeated views, fits and seeds were combined with the original window and identity weights. The paired group bootstrap used 20,000 draws and shared the same sampled identities across camera transfers. Each family of 24 comparisons covered four sources, three motion outcomes and two measurement settings, including ties. Simultaneous 95% intervals used the maximum standardised deviation. Direction-specific results were retained as checks. Inference was conditional on fitted models and validation choices.

## Decision rule

The criterion for general superiority required lower speed and turning errors across all four sources and the cross-view checks, simultaneous intervals for both gains above zero and no deterioration in vector velocity error. A tie imposed by construction provides no evidence for that criterion. The protocol called for reporting all outcomes, including failures, without further tuning in response to these results.
