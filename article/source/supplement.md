---
title: "Supplementary material"
subtitle: "First, or apart? Testing whether a leading player is an outlier, with a replication in a second season"
---

## S1. Definitions

| Measure | Definition |
| --- | --- |
| Goals, xG, shots | Non-penalty; direct free kicks included |
| xA | Expected goals of the shots that follow the player's passes, set-piece deliveries excluded |
| Key passes | Open-play passes leading directly to a shot, goals included |
| Through balls | Completed passes tagged as through balls by the provider |
| Expected threat (xT) | Gain in the probability of scoring between the start and end zones of completed passes and carries. The zone values are estimated separately in each season on a grid of {grille} zones |
| Progressions | Completed passes and carries starting beyond the first 40% of the pitch that reduce the distance to goal by at least 25% |
| Dribbles | Completed dribbles (StatsBomb); won attacking duels with a take-on (Wyscout) |

Exact thresholds are in `src/extraterrestre/features.py` and `src/extraterrestre/wyscout.py`.

## S2. Tests by tail fraction

**Table S1.** Scaled gap of the leader, primary (inclusive) test.

{t_tests}

**Table S2.** Post hoc test for a leading group: size of the group with the clearest break and p-value corrected for the search over sizes 1 to 5.

{t_groupe}

**Table S2b.** Ratio of the largest exceedance, or of the two largest, to the sum of the others, under an exponential tail. In 2015/16 the leader is Messi; in 2017/18, Neymar. Not corrected for multiplicity.

{t_expo}

## S3. Leaders of single measures and subgroups

**Table S3.** The primary test applied to the leader of each measure and of subgroups, 10% tail. No correction for multiplicity.

{t_temoins}

## S4. Specifications

**Table S4.** Share of the {nmv} specifications ranking Messi first, and share in which he is first with p < 0.05, by level of each factor.

{t_multivers}

## S5. Size and power

**Table S5.** Rejection rates (%) at the nominal 5% level, 75 exceedances. Each cell uses 400 simulations for the primary test (Monte Carlo standard error at most 2.5 points). The liberal test excludes the leader when estimating the tail.

{t_calibration}

## S6. Agreement between providers

**Table S6.** Pearson correlation between StatsBomb and Wyscout values for the same {acc_n} midfielders and forwards at the 2018 World Cup (at least 180 minutes). StatsBomb carries are excluded, as Wyscout does not record them.

{t_accord}

Removing all carries from the 2015/16 data gives {sc1} points for Messi and {sc2} for Neymar, still first and second; the test gives p = {scp}.

## S7. Deviations from and additions to the protocol

The four hypotheses, their tests, thresholds and correction were applied as written. The following were added after the 2017/18 results had been seen:

1. the test for a leading group (Section 3.7) and its application to the mean of both seasons;
2. the comparison of providers at the 2018 World Cup;
3. the 2015/16 analysis without carries;
4. the comparison with tests assuming an exponential tail (Table S2b).

The protocol was written after the 2015/16 results and both StatsBomb World Cups had been analysed, and says so. The rarity estimate of an earlier version of this project, which extrapolated the tail of the other players without testing the leader's gap, is superseded by the present analysis.
