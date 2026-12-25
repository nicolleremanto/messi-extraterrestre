---
title: "First, or apart? Testing whether a leading player is an outlier, with a replication in a second season"
author: "[Author names]"
---

**Affiliations:** [to be completed]  
**Corresponding author:** [to be completed]

## Abstract

**Background.** Every population has a leader, and every leader leads by something. Claims that an athlete is "out of this world" rarely ask whether the lead exceeds what the best member of an ordinary, heavy-tailed population would show.

**Methods.** We propose a test of the leader's gap to the runner-up, scaled by the mean excess of the other top players, with a null distribution simulated from a generalised Pareto tail and with uncertainty in the tail shape propagated. The case study is Lionel Messi. Scores average nine attacking measures. Season 2015/16 ({n1} midfielders and forwards, StatsBomb) was exploratory. The protocol was then published before any score or rank was computed for season 2017/18 ({n2} players in five complete leagues, Wyscout). Each season was also analysed under {nmv} crossed specifications.

**Results.** In 2015/16 Messi ranked first, but his gap was compatible with an ordinary leader (p = {p1}). In 2017/18 he ranked second, behind Neymar ({ney2} against {mes2} points), and none of the four pre-specified hypotheses was supported. In 2015/16 he ranked first in {mv1_90}% of per-90-minute specifications but in only {mv1_t}% per touch and {mv1_eq}% as a share of team output. In 2017/18 he was in the top two in {t2_90}% of per-90-minute specifications but in only {t2_t}% per touch. A post hoc test found a break after the *second* player in 2017/18 (corrected p = {g2}), though not in 2015/16 (p = {g1}). Simulations show that the test has little power when the tail is heavy.

**Conclusions.** Public data support "one of the two highest-ranked attacking players per 90 minutes, on this score, in both seasons", not "a statistical anomaly". Being first and being apart are different claims, and the second needs a test, a stated unit, and a second season.

**Keywords:** soccer analytics; outliers; extreme value theory; multiverse analysis; replication; player evaluation

## 1. Introduction

Statistics are routinely used to argue that an athlete is not merely the best but of a different kind. The usual evidence is a distance: so many goals more than the next player, so many standard deviations above the mean. Such distances are hard to interpret. The maximum of a sample is by construction far from its centre, and individual performance is often far from normally distributed. Across many occupations, sport included, O'Boyle and Aguinis (2012) reported distributions closer to a power law than to a bell curve, a conclusion disputed by Beck et al. (2014), who argue that those data are not representative of job performance. The shape of the tail is thus an empirical question. If it is heavy, the leader is expected to be a long way ahead, and a distance computed under a normal model exaggerates how surprising that is.

Three further problems are specific to player evaluation. First, the leader is selected *because* they lead, so part of the lead is luck that should fade in new data. Second, the result depends on choices made by the analyst: which actions count, how they are combined, and whether output is expressed per minute, per touch, or as a share of the team's. Third, soccer output is shared. A player in a dominant team receives more, and better, opportunities.

A substantial literature addresses how to value players. Passing networks (Duch et al., 2010) and action values (Decroos et al., 2019) rate individual players, expected-goals models assess the quality of chances (Mead et al., 2023), and work on the properties of metrics asks whether they discriminate, are stable, and add information (Franks et al., 2016). Lionel Messi is a recurrent case study. Hierarchical models find positive finishing effects for him (Scholtes and Karakuş, 2024), and biases of expected-goals models have been illustrated on his shots (Davis and Robberechts, 2024). Separately, extreme value theory has been applied to athletic records (Einmahl and Magnus, 2008), and tests for several outliers in exponential and Pareto tails have recently been developed (Sornette and Wei, 2026). We found no study combining these strands to ask whether the leading player of a season is an outlier. Our search was not systematic.

This paper makes three contributions. It proposes a simple calibrated test of the leader's gap, and reports its size and its limited power. It applies the test to a well-known player with the analysis plan made public before the replication data were examined. And it shows how far the answer depends on the unit in which performance is expressed. The case study was chosen because it is the most favourable one we could think of: if a claim of singularity is hard to establish for Messi, it will be hard to establish for most athletes.

## 2. Data

**Exploratory season.** StatsBomb Open Data include every event of 1,517 of the 1,520 matches played in 2015/16 in the Spanish, English, Italian and French first divisions. The German league is only partly available and was excluded. The same source provides the 2018 and 2022 World Cups.

**Replication season.** Pappalardo et al. (2019) released all events of 2017/18 for five leagues (1,826 matches, Germany included) and the 2018 World Cup (64 matches), collected by Wyscout, under a CC BY 4.0 licence. We used a public mirror pinned to a fixed version.

**Population.** Midfielders and forwards with at least 900 minutes: {n1} players in 2015/16 and {n2} in 2017/18.

**Measures.** Nine quantities in three families of three, so that no family dominates: scoring (non-penalty goals, expected goals, shots), creating (expected assists, passes leading to a shot, completed through balls) and advancing the ball (expected threat, progressive passes and carries, completed dribbles). Set-piece deliveries and penalties are excluded. Each measure is expressed per 90 minutes and standardised over the population. The composite score is the unweighted mean of the nine standardised values, and is reported in points; its own standard deviation is about 0.7.

**Differences between providers.** The mirror of the Wyscout files contains no line-ups, carries or expected goals. Minutes were inferred from each player's first and last recorded action. On 150 StatsBomb matches with known minutes this rule had a mean absolute error of {vm_e} minutes and a correlation of {vm_r} with the truth. Carries were limited to annotated accelerations and won attacking duels. Expected goals came from a logistic regression on distance, angle, body part, counter-attack and free kick, each match being predicted by a model fitted without it. Because the two seasons are never pooled measure by measure, these differences affect comparability but not the validity of each season's ranking.

We could check agreement directly, since both providers covered the 2018 World Cup. For {acc_n} midfielders and forwards with at least 180 minutes, the correlation between providers was {acc_s} for the composite score, but ranged from {acc_min} (through balls) to more than 0.99 (goals) for individual measures.

## 3. Methods

### 3.1 A test of the leader's gap

Let $x_{(1)} \ge x_{(2)} \ge \dots$ be the ordered scores, and let $y_{(i)}$ be the exceedances of the top $k$ scores over the next one. Under the null hypothesis the leader belongs to the same population as the other top players, whose exceedances follow a generalised Pareto distribution with shape $\xi$. The statistic is the scaled gap

$$G = \frac{y_{(1)} - y_{(2)}}{\frac{1}{k-1}\sum_{i=2}^{k} y_{(i)}},$$

which does not depend on location or scale. We use $k$ equal to 10% of the population, with 5% and 20% as sensitivity analyses. The shape is estimated by L-moments (Hosking, 1990), equivalent to the probability-weighted moments studied for this distribution by Hosking and Wallis (1987). To reflect its uncertainty, each of 4,000 simulated samples uses a shape drawn from the basic bootstrap distribution of the estimate, truncated to [−1, 0.9].

The shape can be estimated with or without the leader. Including the leader is faithful to the null hypothesis but costs power, since a true outlier makes the tail look heavier. Excluding the leader gains power but rejects too often. The inclusive version is our primary test because it controls the error rate; the other is reported as a sensitivity analysis.

The statistic belongs to the family of ratio tests for outliers in exponential and Pareto samples, for which Sornette and Wei (2026) propose variants robust to masking and derive analytical null distributions. Ours differs in letting the shape be unknown, bounded tails included, and in propagating its uncertainty. For comparison we also report the simplest member of that family: the ratio of the largest exceedance (or the two largest) to the sum of the others, under an exponential tail (ξ = 0). It is more powerful if the tail is exponential, and rejects too often if it is heavier.

### 3.2 Size and power

We simulated populations of 75 exceedances with $\xi$ from −0.3 to 0.3 and multiplied the leader's exceedance by 1 (no anomaly), 1.5, 2 or 3. Each cell uses 400 simulations.

### 3.3 Noise and true rank

A season is a finite sample of matches. The noise in each player's score was estimated from match-to-match deviations. Scores were shrunk towards the mean by a common empirical-Bayes factor, and the probability that each player has the highest underlying score was computed from 20,000 posterior draws. To check this choice we predicted one half of each player's 2015/16 matches from the other half ({ret_n} players). For the top 5%, the mean squared error was {ret_b} without shrinkage, {ret_p} with a player-specific factor and {ret_c} with the common factor.

### 3.4 Specifications

We crossed unit (per 90 minutes, per 100 touches, share of team output), transformation (none, square root), population (forwards; midfielders and forwards; all outfield players), minimum minutes (600, 900, 1,350), standardisation (overall, within league), tail fraction (5, 10, 20%) and all 343 subsets of measures keeping at least one per family, giving {nmv} specifications per season ({ncl} distinct rankings, since the tail fraction affects only the test). In the spirit of multiverse and specification-curve analyses (Steegen et al., 2016; Simonsohn et al., 2020), we report the full distribution. Specifications are not independent, and we attach no p-value to their count.

### 3.5 Prediction from other players

To separate persistence from regression to the mean, we regressed the 2017/18 score on the 2015/16 score among the other players present in both seasons, then located Messi relative to the 95% prediction interval. The same approach, weighted by minutes, predicts the 2018 World Cup score from the 2017/18 club score. Players were linked across providers by name, ambiguous cases being discarded.

### 3.6 Protocol

The protocol was committed to the project's public repository before any score, rank or classification was computed on the 2017/18 data ([commit b0f1ac7](https://github.com/nicolleremanto/messi-extraterrestre/commit/b0f1ac7eea2e79bd7d712be2c0b45114e4f5f5bd)). It is not an independent registration. It declares what had been seen: all of 2015/16, both World Cups in StatsBomb data, and league totals only for 2017/18. The processed table of measures per player and match was part of the same commit; it had been checked through totals, not inspected by player. It fixed four hypotheses: Messi ranks first (H1); his gap exceeds that of an ordinary leader (H2); his 2017/18 score exceeds the prediction from 2015/16 (H3); his 2018 World Cup score falls below the prediction from his club season (H4). H2 to H4 are one-sided at 5% with Holm's correction. It also fixed the wording of the conclusion for each outcome.

### 3.7 Post hoc analysis

After seeing the replication we added one analysis. Two outliers can mask each other, because the second prevents the first from standing out. We therefore computed the scaled gap after the first $r$ players for $r = 1,\dots,5$, took the smallest p-value, and corrected for the search by repeating it in each of 40,000 simulated samples. In simulations without any outlier it rejected {szg_lo} to {szg_hi}% of the time at the 5% level. This analysis was not planned and is exploratory.

## 4. Results

### 4.1 Exploratory season: first, but not demonstrably apart

Messi had the highest score in 2015/16, {mes1} points against {ney1} for Neymar. After allowing for match-to-match noise, the probability that his underlying score was the highest was {pr1}. Yet his gap was unexceptional for a leader: G = {G1}, p = {p1}, with an estimated tail shape of {xi1}. With tail fractions of 5% and 20% the p-values were {p1_05} and {p1_20}, and with the more liberal test {p1_lib}.

The verdict depends on what is assumed about the tail. If it is taken to be exponential rather than estimated, the p-value of the gap falls to {exg1} ({exg1_05} and {exg1_20} at 5% and 20% tails). A different statistic, the leader's height relative to the sum of the other exceedances, then becomes borderline significant (p = {ex1}; {ex1_05} and {ex1_20}). It does so for Neymar in 2017/18 as well (p = {ex2}). But that height test rejects an ordinary leader {exs_15}% of the time, instead of 5%, when the true shape is 0.15, and {exs_30}% when it is 0.3. With an estimated shape of {xi1}, we do not regard this as evidence of an anomaly; a reader confident in an exponential tail may.

One measure accounts for much of the lead. Without through balls Messi remained first but the test gave p = {p1_sp}. The test applied to each of the nine measures separately, and to the composite score within each league, flagged no leader of a single measure in either season (smallest p = {temoin}). Among the nine league leaders one was flagged, Coman in the Bundesliga (p = {coman10} with a 10% tail, {coman20} with 20%). With only {comank} exceedances and a fitted shape of {comanxi}, and 27 such tests in all, we read this as chance or instability of the test in small tails, and as a warning against using it there (Supplementary Table S3).

### 4.2 Replication: second

**Table 1. Pre-specified hypotheses, season 2017/18.**

| Hypothesis | Criterion | Result | p | Holm p | Supported |
| --- | --- | --- | --- | --- | --- |
| H1 Messi ranks first | rank 1 | rank {rk2} of {n2} | – | – | no |
| H2 Leader's gap is exceptional | p < 0.05 | G = {G2} (leader: Neymar) | {p2} | {h2} | no |
| H3 Beats prediction from 2015/16 | p < 0.05 | {h3_o} observed, {h3_e} predicted [{h3_b}; {h3_h}] | {p3} | {h3} | no |
| H4 Below prediction at World Cup | p < 0.05 | {h4_o} observed, {h4_e} predicted [{h4_b}; {h4_h}] | {p4} | {h4} | no |

Neymar led with {ney2} points, ahead of Messi with {mes2}; the third player, De Bruyne, had {kdb2} (Table 1, Figure 1). The posterior probability of being truly first was {prn2} for Neymar and {pr2} for Messi, so their order is not settled. Neymar played {neymin} minutes against {mesmin} for Messi, and in a different league. Removing through balls did not change the order.

![**Figure 1.** Twenty highest composite scores in each season. The band covers the central 90% of each rank in simulated populations with a regular upper tail.](figures/figure_1_tails.png)

Scores were highly persistent among the {h3_n} other players observed in both seasons (r = {h3_r}). Messi did not regress more than expected, but neither did he exceed expectation (Figure 2A).

### 4.3 The World Cup

Among {h4_n} other players, club scores predicted World Cup scores (r = {h4_r}). High club scores shrink at the World Cup for most leading players, and in Wyscout data Messi's lay in the lower half of his prediction interval (Table 1, Figure 2B). In StatsBomb data, predicting from the 2015/16 season, his 2018 score fell below the 95% interval (observed {wc18_o}, predicted {wc18_e} [{wc18_b}; {wc18_h}], p = {wc18_p}), but not for 2022 (observed {wc22_o}, predicted {wc22_e}, p = {wc22_p}). The StatsBomb result for 2018 is nominally significant, exploratory and uncorrected, and it depends on one player: without Neymar, p = {wc18_ps}. Taken together, these data do not establish that Messi underperformed at World Cups by more than other leading players. He lies at the edge of the range on which each line was fitted, so the predictions are extrapolations, and Neymar, his teammate in 2015/16, is the main point near him. Without Neymar the verdicts of Table 1 are unchanged (H3: p = {h3_ps}; H4: p = {h4_ps}).

![**Figure 2.** A: 2017/18 score against 2015/16 score. B: 2018 World Cup score against 2017/18 club score. Bars are 95% prediction intervals for Messi from lines fitted without him.](figures/figure_2_predictions.png)

### 4.4 Dependence on analytical choices

In 2015/16 Messi ranked first in {mv1}% of the {nmv} specifications, but this average hides a sharp contrast (Figure 3): {mv1_90}% per 90 minutes, {mv1_t}% per 100 touches and {mv1_eq}% as a share of team output. In 2017/18 he ranked first in {mv2}%. He was in the top two in {t1}% and {t2}% of specifications respectively. In 2017/18 this share was {t2_90}% per 90 minutes and {t2_eq}% as a share of team output, but only {t2_t}% per 100 touches, where he ranked {rkt2}th with the other settings at their main values. He was both first and significantly detached (p < 0.05) in {sg1}% of specifications in 2015/16 and {sg2}% in 2017/18.

![**Figure 3.** Share of specifications in which Messi ranks first, by unit and season.](figures/figure_3_multiverse.png)

### 4.5 Power

The test kept its level, rejecting in at most {size}% of null simulations, and was conservative for heavy tails (about {size15}% at ξ = 0.15). Its power depended strongly on the tail (Figure 4). With a doubled leader's exceedance, power was {pw_m3}% for ξ = −0.3, {pw_0}% for ξ = 0 and {pw_15}% for ξ = 0.15, close to the shape estimated in 2015/16. The non-significant results above are therefore not evidence that Messi is ordinary. They show that a single season can rarely tell the difference.

![**Figure 4.** Rejection rate of the primary test when the leader's exceedance is multiplied by a known factor, for five tail shapes.](figures/figure_4_power.png)

### 4.6 Post hoc: a leading pair

In 2017/18 the clearest break in the upper tail came after the second player (Figure 1). Corrected for the search over group size, p = {g2} with a 10% tail ({g2_05} at 5%, {g2_20} at 20%), and {g2_sp} without through balls. Under an exponential tail the pair also stands out (p = {exp2}, uncorrected). In 2015/16 the same analysis showed no clear break (p = {g1}). Averaging both seasons for players present in each, Messi ranked first and Neymar second, with p = {g12} for a break (range {g12_lo} to {g12_hi} across tail fractions). The evidence for a leading pair is thus suggestive, driven by the second season, and in need of independent confirmation.

## 5. Discussion

Applied to the case where a claim of singularity seemed most likely to hold, a calibrated test did not support it. Messi led the exploratory season, but by no more than the leader of an ordinary heavy-tailed population might. In a second season, with another provider and a plan fixed in advance, he came second. What survives is less spectacular but better supported: in two populations of several hundred players, two years apart and measured by different companies, he had one of the two highest scores per 90 minutes. That statement does not hold per touch.

**Being first is not being apart.** The two claims came apart in our data. In 2015/16 Messi was probably the best player on this score, with a posterior probability of {pr1}, and yet his gap was not unusual. The first statement compares two players; the second compares a player with a tail. Reports that move from one to the other without a test overstate their case.

**The unit is part of the claim.** Per-minute output rewards involvement. Per touch, or relative to the team, Messi was usually not first. No unit is the correct one. Per-minute rates credit a player for attracting the ball, which is partly a skill and partly a tactical decision; per-touch rates favour strikers who receive few but dangerous balls; team shares favour players who carry modest teams. A ranking that does not state its unit is incomplete.

**One season is not enough.** With tails as heavy as those observed, even an athlete standing twice as far above the threshold as chance would place them would usually go undetected. How heavy the tail is remains uncertain in itself: the 95% bootstrap interval for ξ is [{xi1_b}; {xi1_h}] in 2015/16 and [{xi2_b}; {xi2_h}] in 2017/18. Longer observation helps less than one might expect if it only covers the leader: what is needed is a complete comparison population over several seasons, which public data do not yet offer.

**Limitations.** The composite score covers attacking actions on the ball. It says nothing about defending, pressing or movement, and equal weights are a convention. Teams are not modelled: Neymar and Messi were teammates in 2015/16, each inflating the other's opportunities, and Neymar's 2017/18 season was played in a dominant team in another league. The Wyscout measures of carries, minutes and expected goals are reconstructions, and agreement between providers is only moderate for through balls and passes leading to a shot; a sensitivity analysis removing all carries in 2015/16 left the top two unchanged. The posterior probabilities assume normal noise and a normal prior. The replication shares players with the exploratory season and is thus a second season, not an independent population. Messi was chosen because of his reputation, which predates both seasons. Finally, the protocol was public but not registered with an independent body, and the pair analysis was devised after seeing the data, as was the comparison with an exponential tail.

**Implications.** The approach applies to any ranked population: athletes, schools, hospitals or scientists. We suggest reporting three things alongside any claim that a leader is exceptional: a test of the gap against a heavy-tailed null, its power, and the share of reasonable specifications under which the leader leads.

## 6. Conclusion

Lionel Messi was among the two highest-ranked attacking players of the leagues covered in both seasons studied, when output is expressed per 90 minutes and scoring, creating and advancing the ball count equally. The public data do not show that he was a statistical anomaly, and they are too limited to show that he was not.

## Data and code availability

Code, derived tables, protocol and tests: <https://github.com/nicolleremanto/messi-extraterrestre>. Raw data: StatsBomb Open Data (<https://github.com/statsbomb/open-data>, subject to its user agreement) and Pappalardo et al. (2019), CC BY 4.0. All results in this article are generated from `reports/article.json`.

## Declarations

**Use of artificial intelligence.** The analysis code and the draft of this manuscript were produced with the assistance of Claude (Anthropic), under the direction of the author. [The author must review the work, confirm this statement and adapt it to the journal's policy.]  
**Ethics.** The study uses public records of professional matches.  
**Funding, competing interests, author contributions.** [To be completed by the author.]

## References

