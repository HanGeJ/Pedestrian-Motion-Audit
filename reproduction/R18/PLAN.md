# R18 primary analysis protocol

This summary describes the plan dated 24 December 2026, recorded before the endpoint model runs. The plan was maintained by the study team without independent preregistration. The subsequent analyses are described in [the addendum](ADDENDUM.md). The [earlier plan](https://github.com/HanGeJ/Pedestrian-Motion-Audit/blob/3cb9878b7d2ba540fb7811e70487db41f2a136b4/reproduction/R18/PLAN.md) is preserved for provenance.

## Partitions and predictions

The four sources are Eindhoven, Spanish individual walks, Spanish group walks and Japanese group walks. Each window comprises eight observed positions and twelve prediction steps. Each source has two grouped outer folds. A fixed split divides each outer training set into two inner partitions. Validation loss is pooled over cross-fitted windows and seeds to select one method per outer fold. The selected procedure is refitted on the entire outer training fold. Test outcomes do not enter the history-based decisions.

Each partition and seed (42, 43 and 44) has a history-only multilayer perceptron that proposes 20 destinations and minimises the smallest Euclidean error. A classifier learns the closest-proposal labels on the training set. Each path method receives the same destination. The primary choice is the proposal with the largest classifier score. The probability-weighted medoid and the proposal closest to constant-velocity extrapolation provide sensitivity checks. The nearest proposal to the recorded endpoint and the endpoint itself serve as hindsight diagnostics.

## Comparisons

The primary paired contrast for each source is ADE of the analytical rule selected by inner validation minus ADE of D24 at the primary endpoint. Further comparisons include D6, P6, J24 and J6. The per-step distance to the convex hull bounds the benefit of mixing rules with hindsight. Results for the seven-rule subset accompany the expanded thirteen-rule analysis.

The validation comparison selects among thirteen rules and five fitted variants by minimum ADE over proposals or by ADE at a fixed proposal index. Both decisions are assessed at the shared history-selected endpoint. Primary outcomes include locked ADE and error in signed heading change at withheld times. Speed and vector velocity errors are secondary outcomes. Minimum ADE and agreement between choices are also reported.

The motion comparison uses four 1.2 s segments. A turn is eligible when both adjacent reference speeds reach 0.30 m/s. The reference excludes native samples at the prediction knots. Predictions are interpolated linearly. These observations come from different times in the same recordings.

## Uncertainty

Results average paired contributions across fitted seeds. The analysis resamples whole blocks with 20,000 common bootstrap draws and calibrates simultaneous intervals across sources and primary contrasts. The fitted models and validation choices remain fixed. Dependence can persist across sessions if a walker appears more than once. The optimisation comparison with recorded endpoints is a separate analysis.
