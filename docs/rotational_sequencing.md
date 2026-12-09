# Study 25: Rotational Sequencing, Hand Speed & Exit Velocity

## Research question

How do the magnitude and timing of pelvis and torso rotation and hand movement relate to bat speed and exit velocity? Do timing variables add information beyond speed magnitudes, and can similar bat speeds arise from different rotational profiles?

This study extends the pitching sequencing, hitting uprighting, separation and hand-path studies with contact-aligned measurements and hitter-held-out validation. It is an independent observational analysis of Driveline's public OpenBiomechanics Dataset v1, not a direct replication of its segment angular-speed research.

## Setup

Open [25_rotational_sequencing.ipynb](../notebooks/hitting/25_rotational_sequencing.ipynb) and Run All with the repository requirements installed. The final Version 2 notebook contains ten code cells, no Python comments or Markdown cells, and retains executed results. It runs independently of earlier studies.

Inputs in `data/raw/hitting/`:

| File | Use |
|---|---|
| joint_velos.csv | Published forward pelvis and torso axial angular velocity |
| joint_angles.csv | Optional separation feature |
| landmarks.csv | Hand, wrist, hip and joint-center coordinates |
| metadata.csv | Swing/hitter/session identity, side, body dimensions and bat specifications |
| poi_metrics.csv | Contact, maximum and Blast bat speed; exit velocity; published comparison metrics |
| hittrax.csv | Optional incoming pitch speed for retrospective EV comparison |

Missing official Dataset v1 files are downloaded automatically. Archive SHA-256 checks are enforced during extraction; reused CSV hashes are recorded. Set `STUDY25_AUTO_DOWNLOAD=0` for local-only use and optionally `STUDY25_ROOT` to override root discovery. See [data setup](../data/README.md). No raw C3D, force-plate or video files are needed.

## Measurements

- The primary interval begins at official foot plant and ends at annotated ball contact. Velocity and landmark event times are reconciled within 0.1 ms. Missing/unordered foot events, invalid coverage and signal gaps are audited rather than imputed. Fixed final 100/150 ms windows independently require valid contact timing.
- Published positive-direction axial pelvis and torso rate maxima are measured on their native time grid with interpolated event boundaries, in degrees per second. The angles used for maximum separation are optional and do not define the primary rotation rates.
- Hand speed is the Euclidean magnitude of the time derivative of the global midpoint of the left and right hand joint centers. Lead/trail side is anatomical; hip-relative midpoint speed removes hip translation but not rotation. These are linear joint-center proxies, not hand segment angular velocity, bat speed or tracked sweet-spot velocity.
- Position signals are interpolated to a contact-aligned uniform grid with the source median sampling interval. The primary fourth-order 12 Hz Butterworth forward/backward filter is applied before numerical differentiation. Precontact signals are used, apart from possible interpolation with the sample bracketing contact. The 7/11/15-sample second-order Savitzky–Golay derivatives, 8/16 Hz filters, no added filter, wrist centers and fixed-window analyses are sensitivity definitions, not independently calibrated reference measurements.
- Peaks are sampled maxima; times are signed milliseconds relative to contact. The nearest source sample index is not a synchronized video frame. Boundary peaks are flagged within one source interval. Positive torso-minus-pelvis or hand-minus-torso lag indicates a later distal peak. Near-ties are grouped using approximately two source sample intervals; equivalent labels are canonicalized. Contiguous intervals at or above 98% of peak and across-method peak ranges describe timing sensitivity, not probabilistic confidence intervals.

## Validation and analysis

Analytical checks cover linear speed, translation, known peak timing, tie labels, boundary flags and independence from later follow-through samples. All 677 processed swing identities match the angle, velocity and landmark sources. The primary run retains 640 swings from 97 hitters; 34 retained swings have a boundary peak. There are 87 session-side profiles with at least five swings. Both fixed precontact windows retain 676 swings.

Between-hitter summaries and within-session-side regressions are separate. Within-session models center variables within the session-side and adjust for plant-to-contact duration where specified, with hitter-clustered intervals and multiple-comparison adjustment. Hitter omission and matched measurement sensitivities assess stability.

Prediction uses repeated nested five-fold outer/four-fold inner hitter-held-out ridge regression, two seeds, training-fold scaling and tuning, and equal hitter weighting. Models on a given outcome use a common complete-case cohort. Paired intervals bootstrap held-out hitter errors conditional on fitted folds, not full retraining uncertainty. Peak-only and all-hand-speed models isolate hand information from rotation and timing; the EV context benchmark conditions on measured contact bat speed and incoming pitch speed, so it is retrospective rather than a causal mediation test.

## Reviewed Version 2 results

### Held-out contact bat speed

| Features in addition to body/bat controls | MAE (mph) |
|---|---:|
| None | 3.400 |
| Rotation | 3.192 |
| Rotation and timing | 3.193 |
| Peak hand speed | 2.776 |
| Hand speeds | 2.766 |
| Rotation and hand speeds | 2.677 |
| Rotation, hand speeds and timing | 2.712 |
| Full plus separation | 2.718 |

Peak hand speed alone reduced MAE by 0.624 mph (paired conditional 95% interval 0.330 to 0.920). Adding timing to the rotation-and-hand model produced an improvement of -0.035 mph (-0.054 to -0.018). Additional rotation information beyond hand speeds remains uncertain.

### Matched sensor cohort

The common cohort comprises 606 swings from 95 hitters. Within-session associations per 1 m/s greater peak hand midpoint speed, adjusting for duration:

| Outcome | Slope (mph) | 95% hitter-clustered interval |
|---|---:|---:|
| Contact bat speed | +3.362 | +2.305 to +4.419 |
| Published maximum bat speed | +3.322 | +2.425 to +4.218 |
| Blast bat speed | +3.266 | +1.987 to +4.546 |
| Exit velocity | +2.294 | +0.938 to +3.650 |

Peak hand speed improved matched Blast prediction by 0.378 mph (conditional 95% interval 0.129 to 0.620). The separate Blast device is useful corroboration, not ground truth for hand speed. Motion-capture-derived outcomes share measurement-system information with the predictors.

### Processing sensitivity and sequencing

| Method | Median peak hand speed (m/s) | Median contact hand speed (m/s) |
|---|---:|---:|
| Primary 12 Hz | 9.772 | 4.730 |
| No added filter | 10.037 | 6.308 |
| Local polynomial, 7 samples | 9.883 | 6.290 |
| Local polynomial, 11 samples | 9.753 | 6.349 |
| Local polynomial, 15 samples | 9.591 | 6.610 |

The local derivative methods retained positive paired predictive gains when hand features were added. No estimator is independently established as the true contact speed. Across eight plant-window methods, median pelvis/torso/hand peak ranges were 2.3/2.3/14.0 ms. Of 640 swings, hands peaked consistently later than torso in 404, earlier in 10, near-tied in 27, and method-sensitive in 199.

Two selected hitter profiles (000121 and 000209; 7 and 8 swings) average 67.156 and 67.007 mph contact bat speed despite pelvis peaks of 542.667 and 868.894 deg/s. These are deliberately selected descriptive contrasts, not evidence of physiological compensation.

The EV benchmark incorporating body/bat specifications, contact bat speed and incoming pitch speed had no clear incremental improvement from adding mechanics (-0.023 mph; conditional interval -0.164 to +0.115).

## Outputs

Run All generates `results/rotational_sequencing_v2/` with per-swing measurements, source/eligibility audits, profiles, sequence orders, association and published-metric benchmarks, held-out predictions, tuning/fold logs, model comparisons, matched measurement and endpoint sensitivities, individual timing and sensor audits, similar-speed pairs, final evidence summary and run manifest. `rotational_sequencing.html` is a local interactive report with swing selection, joint-center animation, velocity curves and comparisons.

Five figures are written to `figures/rotational_sequencing_v2/`: selected swing sequence, speed relationships, timing heatmaps, held-out models, and endpoint/timing audit. The notebook retains the reviewed executed figures and tables. Raw data and generated local files are not committed.

## Interpretation and limits

Peak hand speed is a robust descriptive and predictive feature in this sample; precise hand peak timing and contact speed are processing-sensitive. No ideal sequence, causal benefit from changing hand speed or rotation, or direct energy-transfer measurement is established. Timing ranges reflect the tested processing choices only. The analysis depends on known contact events and is not a real-time or prospectively validated estimator. Exit velocity additionally depends on collision conditions that are not fully observed. Individual profiles are useful for comparison and discussion, not prescriptive mechanical grades. The saved local execution was reviewed; the raw data were not independently rerun for publication.
