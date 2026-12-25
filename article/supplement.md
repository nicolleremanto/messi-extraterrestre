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
| Expected threat (xT) | Gain in the probability of scoring between the start and end zones of completed passes and carries. The zone values are estimated separately in each season on a grid of 16 × 12 zones |
| Progressions | Completed passes and carries starting beyond the first 40% of the pitch that reduce the distance to goal by at least 25% |
| Dribbles | Completed dribbles (StatsBomb); won attacking duels with a take-on (Wyscout) |

Exact thresholds are in `src/extraterrestre/features.py` and `src/extraterrestre/wyscout.py`.

## S2. Tests by tail fraction

**Table S1.** Scaled gap of the leader, primary (inclusive) test.

| Season | Measures | Tail | k | Shape | G | p |
| --- | --- | --- | --- | --- | --- | --- |
| 2015/16 | all nine | 5% | 38 | 0.21 | 2.43 | 0.34 |
| 2015/16 | all nine | 10% | 75 | 0.19 | 2.76 | 0.29 |
| 2015/16 | all nine | 20% | 150 | 0.01 | 2.68 | 0.096 |
| 2015/16 | without through balls | 5% | 38 | 0.13 | 0.83 | 0.58 |
| 2015/16 | without through balls | 10% | 75 | 0.13 | 0.84 | 0.58 |
| 2015/16 | without through balls | 20% | 150 | -0.01 | 0.81 | 0.43 |
| 2017/18 | all nine | 5% | 47 | 0.03 | 0.83 | 0.49 |
| 2017/18 | all nine | 10% | 94 | 0.06 | 0.85 | 0.51 |
| 2017/18 | all nine | 20% | 187 | 0.02 | 0.82 | 0.47 |
| 2017/18 | without through balls | 5% | 47 | -0.05 | 0.62 | 0.50 |
| 2017/18 | without through balls | 10% | 94 | 0.09 | 0.64 | 0.62 |
| 2017/18 | without through balls | 20% | 187 | 0.01 | 0.60 | 0.57 |

**Table S2.** Post hoc test for a leading group: size of the group with the clearest break and p-value corrected for the search over sizes 1 to 5.

| Season | Measures | Tail | Group size | Corrected p |
| --- | --- | --- | --- | --- |
| 2015/16 | all nine | 5% | 2 | 0.75 |
| 2015/16 | all nine | 10% | 2 | 0.67 |
| 2015/16 | all nine | 20% | 1 | 0.36 |
| 2015/16 | without through balls | 5% | 2 | 0.64 |
| 2015/16 | without through balls | 10% | 2 | 0.62 |
| 2015/16 | without through balls | 20% | 2 | 0.39 |
| 2017/18 | all nine | 5% | 2 | 0.046 |
| 2017/18 | all nine | 10% | 2 | 0.030 |
| 2017/18 | all nine | 20% | 2 | 0.020 |
| 2017/18 | without through balls | 5% | 2 | 0.034 |
| 2017/18 | without through balls | 10% | 2 | 0.057 |
| 2017/18 | without through balls | 20% | 2 | 0.028 |
| mean of both | all nine | 5% | 2 | 0.25 |
| mean of both | all nine | 10% | 2 | 0.20 |
| mean of both | all nine | 20% | 2 | 0.031 |

**Table S2b.** Ratio of the largest exceedance, or of the two largest, to the sum of the others, under an exponential tail. In 2015/16 the leader is Messi; in 2017/18, Neymar. Not corrected for multiplicity.

| Season | Tail | p, leader | p, top two |
| --- | --- | --- | --- |
| 2015/16 | 5% | 0.098 | 0.13 |
| 2015/16 | 10% | 0.043 | 0.045 |
| 2015/16 | 20% | 0.045 | 0.049 |
| 2017/18 | 5% | 0.059 | 0.011 |
| 2017/18 | 10% | 0.042 | 0.007 |
| 2017/18 | 20% | 0.046 | 0.011 |

## S3. Leaders of single measures and subgroups

**Table S3.** The primary test applied to the leader of each measure and of subgroups, 10% tail. No correction for multiplicity.

| Season | Population | Measure | Leader | G | p |
| --- | --- | --- | --- | --- | --- |
| 2015/16 | all | goals | Zlatan Ibrahimović | 0.24 | 0.88 |
| 2015/16 | all | expected goals | Karim Benzema | 0.88 | 0.086 |
| 2015/16 | all | shots | Cristiano Ronaldo dos Santos Aveiro | 1.29 | 0.43 |
| 2015/16 | all | expected assists | Ángel Fabián Di María Hernández | 0.04 | 0.97 |
| 2015/16 | all | key passes | James David Rodríguez Rubio | 0.37 | 0.73 |
| 2015/16 | all | through balls | Lionel Andrés Messi Cuccittini | 3.58 | 0.32 |
| 2015/16 | all | expected threat | Neymar da Silva Santos Junior | 0.21 | 0.73 |
| 2015/16 | all | progressions | Lionel Andrés Messi Cuccittini | 0.28 | 0.67 |
| 2015/16 | all | dribbles | Lionel Andrés Messi Cuccittini | 1.13 | 0.52 |
| 2015/16 | Liga | composite score | Lionel Andrés Messi Cuccittini | 2.51 | 0.35 |
| 2015/16 | Ligue 1 | composite score | Ángel Fabián Di María Hernández | 0.07 | 0.97 |
| 2015/16 | Premier League | composite score | Alexis Alejandro Sánchez Sánchez | 1.14 | 0.15 |
| 2015/16 | Serie A | composite score | Dries Mertens | 0.13 | 0.80 |
| 2017/18 | all | goals | L. Messi | 0.02 | 0.97 |
| 2017/18 | all | expected goals | Cristiano Ronaldo | 1.21 | 0.54 |
| 2017/18 | all | shots | Cristiano Ronaldo | 1.78 | 0.45 |
| 2017/18 | all | expected assists | T. Müller | 0.14 | 0.87 |
| 2017/18 | all | key passes | Neymar | 0.85 | 0.54 |
| 2017/18 | all | through balls | Neymar | 0.61 | 0.66 |
| 2017/18 | all | expected threat | Neymar | 0.61 | 0.33 |
| 2017/18 | all | progressions | Neymar | 1.56 | 0.26 |
| 2017/18 | all | dribbles | Neymar | 1.05 | 0.38 |
| 2017/18 | Bundesliga | composite score | K. Coman | 0.60 | 0.21 |
| 2017/18 | Liga | composite score | L. Messi | 4.05 | 0.18 |
| 2017/18 | Ligue 1 | composite score | Neymar | 5.54 | 0.19 |
| 2017/18 | Premier League | composite score | K. De Bruyne | 0.13 | 0.82 |
| 2017/18 | Serie A | composite score | Felipe Anderson | 0.38 | 0.56 |

## S4. Specifications

**Table S4.** Share of the 111,132 specifications ranking Messi first, and share in which he is first with p < 0.05, by level of each factor.

| Factor | Level | 2015/16 first (%) | 2015/16 first, p < 0.05 (%) | 2017/18 first (%) | 2017/18 first, p < 0.05 (%) |
| --- | --- | --- | --- | --- | --- |
| unit | per 100 touches | 25.9 | 4.1 | 1.2 | 0.0 |
| unit | per 90 minutes | 91.6 | 4.1 | 12.1 | 0.0 |
| unit | share of team output | 15.4 | 0.5 | 22.1 | 0.3 |
| transformation | none | 45.8 | 2.9 | 9.2 | 0.0 |
| transformation | square root | 42.8 | 2.9 | 14.4 | 0.2 |
| population | forwards | 43.9 | 0.7 | 18.5 | 0.1 |
| population | midfielders and forwards | 44.2 | 1.9 | 9.4 | 0.1 |
| population | all outfield players | 44.8 | 6.1 | 7.5 | 0.1 |
| minimum minutes | 600 | 41.9 | 2.5 | 10.3 | 0.1 |
| minimum minutes | 900 | 44.5 | 2.7 | 11.8 | 0.1 |
| minimum minutes | 1350 | 46.5 | 3.5 | 13.3 | 0.2 |
| standardisation | within league | 40.1 | 2.5 | 12.5 | 0.2 |
| standardisation | all | 48.5 | 3.3 | 11.1 | 0.1 |
| tail fraction | 5% | 44.3 | 1.0 | 11.8 | 0.0 |
| tail fraction | 10% | 44.3 | 1.4 | 11.8 | 0.0 |
| tail fraction | 20% | 44.3 | 6.3 | 11.8 | 0.3 |
| through balls included | no | 28.6 | 0.2 | 10.9 | 0.1 |
| through balls included | yes | 56.1 | 4.9 | 12.5 | 0.1 |

## S5. Size and power

**Table S5.** Rejection rates (%) at the nominal 5% level, 75 exceedances. Each cell uses 400 simulations for the primary test (Monte Carlo standard error at most 2.5 points). The liberal test excludes the leader when estimating the tail.

| Shape ξ | Multiple | Primary test | Liberal test |
| --- | --- | --- | --- |
| −0.3 | 1 | 4.5 | 7.0 |
| −0.3 | 1.5 | 60.0 | – |
| −0.3 | 2 | 85.2 | 97.2 |
| −0.3 | 3 | 95.2 | – |
| −0.15 | 1 | 5.0 | 5.5 |
| −0.15 | 1.5 | 38.5 | – |
| −0.15 | 2 | 66.0 | 95.2 |
| −0.15 | 3 | 84.8 | – |
| 0 | 1 | 3.2 | 8.0 |
| 0 | 1.5 | 21.2 | – |
| 0 | 2 | 36.0 | 81.5 |
| 0 | 3 | 49.8 | – |
| 0.15 | 1 | 1.5 | 10.2 |
| 0.15 | 1.5 | 6.0 | – |
| 0.15 | 2 | 11.5 | 66.2 |
| 0.15 | 3 | 16.0 | – |
| 0.3 | 1 | 0.5 | 8.8 |
| 0.3 | 1.5 | 1.8 | – |
| 0.3 | 2 | 1.5 | 50.7 |
| 0.3 | 3 | 3.5 | – |

## S6. Agreement between providers

**Table S6.** Pearson correlation between StatsBomb and Wyscout values for the same 188 midfielders and forwards at the 2018 World Cup (at least 180 minutes). StatsBomb carries are excluded, as Wyscout does not record them.

| Measure | r |
| --- | --- |
| composite score | 0.91 |
| goals | 1.00 |
| expected goals | 0.93 |
| shots | 0.98 |
| expected assists | 0.76 |
| key passes | 0.70 |
| through balls | 0.50 |
| expected threat | 0.76 |
| progressions | 0.80 |
| dribbles | 0.77 |

Removing all carries from the 2015/16 data gives 4.59 points for Messi and 2.83 for Neymar, still first and second; the test gives p = 0.30.

## S7. Deviations from and additions to the protocol

The four hypotheses, their tests, thresholds and correction were applied as written. The following were added after the 2017/18 results had been seen:

1. the test for a leading group (Section 3.7) and its application to the mean of both seasons;
2. the comparison of providers at the 2018 World Cup;
3. the 2015/16 analysis without carries;
4. the comparison with tests assuming an exponential tail (Table S2b).

The protocol was written after the 2015/16 results and both StatsBomb World Cups had been analysed, and says so. The rarity estimate of an earlier version of this project, which extrapolated the tail of the other players without testing the leader's gap, is superseded by the present analysis.
