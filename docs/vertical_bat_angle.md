# Study 24: Vertical Bat Angle, Swing Plane & Mechanical Repeatability

## Research question

Can anatomical upper-body geometry improve estimates of marker-derived bat-axis elevation for unseen hitters and relative changes within a hitter-session? Does wrist-path plane repeatability represent distal bat-path plane repeatability? What information survives idealized 2D projection? This extends Studies 13, 17 and 23 without treating attack angle, bat orientation and trajectory plane as interchangeable.

## Run

From the repository root, activate the environment, install the repository requirements and run:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p test_vertical_bat_angle.py -v
jupyter lab
```

Open `notebooks/hitting/24_vertical_bat_angle.ipynb` and Run All. The final Version 3.1 notebook has 11 code-only cells, no Python comments and retained outputs from the reviewed real-data run. It locates the repository from the working directory; `STUDY24_ROOT` optionally overrides the root. `STUDY24_AUTO_DOWNLOAD=0` disables automatic acquisition. The default is real data; the synthetic mode is for pipeline testing only. Results and plots are regenerated under version-specific directories, leaving earlier versions intact.

## Source and reference geometry

Source: [OpenBiomechanics Dataset v1 hitting documentation](https://github.com/drivelineresearch/openbiomechanics/blob/dataset-v1/baseball_hitting/README.md), [release](https://github.com/drivelineresearch/openbiomechanics/releases/tag/dataset-v1), [data license](https://github.com/drivelineresearch/openbiomechanics/blob/main/LICENSE-DATA.md).

Required: hitting metadata, landmarks, joint angles, POI metrics, HitTrax and the extracted dynamic C3Ds from the official hitting C3D archive. Missing official archives are downloaded and checked against expected SHA-256; existing input CSVs and raw files are hashed, not presumed authenticated. The processed joint angles do not contain bat-angle measurements; no attack-angle substitution is made.

Anatomical lead side is left for right-handed hitters and right for left-handed hitters. Laboratory X points toward the mound, Y toward the right-handed box, Z upward. Left-handed Y is mirrored after anatomical selection. C3D candidates must agree on numeric athlete/session and side, frame count, time grid and wrist trajectories; ambiguous or duplicate matches are excluded. The filename swing suffix is not used as a processed ID.

The approximate directed bat axis is midpoint(Marker2, Marker3) minus Marker1. Elevation is atan2(vertical component, horizontal magnitude), positive upward. The three-marker reference requires complete near-contact coverage and passes length, rigidity and direction screens. Pair lengths and wrist proximity support the marker roles. Additional-marker rigid alignment propagates the same initial axis, so agreement checks rotational consistency, not independent centerline accuracy. Offsets of ±1 and ±2 frames at 360 Hz assess sensitivity to annotated contact. The distal midpoint is a bat-end proxy, not a calibrated sweet spot.

## Features, windows and plane measures

Primary body features cover the final 40 ms before annotated contact; 20/60/100 ms windows and alternative 8/16 Hz filtering and hand-center substitution are sensitivity analyses. The reference requires the final 100 ms, independently of the shorter feature windows. A shoulder-to-wrist elevation is computed from the directed shoulder-to-wrist vector; forearm elevation, shoulder inclination, elbow angle, wrist displacement, excursion, trajectory velocities and torso angles provide additional inputs. Hip-relative position removes hip-midpoint translation, not body rotation. No extrapolation is permitted.

Plane tilt is the angle of an SVD-fitted plane normal from vertical. Nearly collinear, nonplanar and tiny trajectories are screened. Global and hip-relative planes are evaluated on matched wrist and distal-midpoint paths. These path-plane estimates are not official Statcast swing-path tilt or the time spent in a hitting zone.

## Predictive validation and uncertainty

Five outer folds hold out whole hitters. Training-only scaling, equal-hitter weighting and inner grouped selection of Ridge regularization are used. Models compare the training population mean, shoulder-to-wrist angle, wrist kinematics, upper-body geometry, upper-body plus wrist and a torso-augmented full model. Reported location is a separate assisted benchmark. Bat-marker features are never used as inputs to body-only prediction.

Three additional randomized grouped evaluations support partition sensitivity. Absolute errors, retrospective session-centered errors, within-profile pairwise changes and a retrospective sorted-ID single-anchor comparison are distinct estimands. Sorted swing IDs do not establish chronological order. Conditional whole-hitter bootstrap intervals resample fixed held-out predictions; they do not incorporate model-refit uncertainty. Pairwise summaries pool pairs within hitter; paired within-comparison intervals weight sessions equally within hitter. Direction agreement is conditional on observed change magnitude, not a prospective threshold classifier. Pairs share swings and are dependent. Hitter omission checks summarize fixed predictions rather than retraining after every omission.

## Location and camera analysis

Individual leave-one-swing-out models assess location-conditioned variability. The official HitTrax documentation gives vertical and horizontal distances from zone center in inches, with horizontal positive toward the inside for right-handed hitters; left-handed values are sign-flipped for hitter-relative comparisons. Impact X uses the opposite inside convention, Y increases upward and Z toward the pitcher. Reported location and impact coordinates are strongly coupled, so the analysis does not establish response to independently measured incoming pitches. Matched outcome associations include multiple-testing correction and are observational.

The camera experiment projects known 3D anatomical landmarks orthographically at nominal side, oblique and rear angles. Seven configurations use exact 360 or 120 Hz sampling; reduced-rate side views include contact-aligned and randomized frame-phase variants with and without 10 mm Gaussian coordinate noise. Random phase excludes contact itself unless phase is zero. Scale and annotated contact are known. There is no realistic perspective, occlusion, camera calibration error or pose tracking. Compare matched 3D and mean benchmarks; differing feature sets prevent treating the comparison as a pure dimensionality ablation. Actual smartphone performance remains unvalidated.

## Reviewed Version 3.1 results

- 687 dynamic files examined, 655 accepted raw references, 654 retained swings from 96 hitters; 87 eligible profiles at five swings.
- Absolute hitter-held-out MAE: baseline 5.792°, shoulder-to-wrist 5.678°, wrist 4.442°, upper-body plus wrist 4.343°, full model 4.354°. Absolute incremental upper-body value is uncertain.
- Full-model retrospective centered MAE 1.523° on the primary folds. Averaged repeated held-out predictions: pairwise MAE 2.325° versus 4.363° for no change; paired improvement over wrist-only 0.445° (conditional 95% interval 0.333°–0.551°). Direction agreement 93.1% for 1,418 pairs with observed changes ≥2°, 97.0% for 693 pairs ≥5°, and 100% for 153 pairs ≥10°; exploratory conditional comparisons, not guarantees.
- Mean wrist/distal plane absolute tilt differences: 12.60° global (625 matched swings), 15.11° hip-relative (628). Within-session correlations −0.077 and −0.091; profile-SD Spearman correlations 0.055 and 0.119.
- Location-conditioned leave-one-swing-out improvement 0.726° (conditional interval 0.482°–0.995°). Four of 16 matched outcome tests pass BH q<0.05. No ideal consistency or causal benefit is established.
- Camera matched baseline 5.815°, 3D 4.307°, rear 2D 4.225°, side 120 Hz with random phase and noise 4.875° (retrospective centered MAE 1.820°). The latter improved on the baseline by 0.940° (conditional interval 0.351°–1.497°). These are simulations only.
- Rescoring fixed primary predictions at ±2 contact frames increased absolute MAE to 4.874° and 4.942°; relative prediction was less sensitive. The reference is tied to annotated contact.

## Outputs and verification

Run All writes local CSVs, `manifest.json`, `research_findings.txt` and `swing_profiles.html` under `results/vertical_bat_angle_v31/`; figures go to `figures/vertical_bat_angle_v31/`. Outputs cover eligibility, C3D matching, per-swing features, held-out predictions, model/paired metrics, repeated validation, pairwise and direction accuracy, timing and rigid-reference sensitivity, plane profiles, location audits, outcome associations, camera predictions and profiles. The HTML report offers two-swing selection, synchronized slowed motion-capture visualization and measured/estimated changes. Raw data and generated local reports/CSV files are not committed.

The reviewed local real-data notebook executed all 11 cells, retained five figures and passed all 15 unit tests. The saved notebook was inspected for code-only formatting and zero Python comment tokens. The browser interactions of the locally generated HTML report have not been independently verified. These findings are conditional on the OBP sample and measurement pipeline, not universal mechanical prescriptions or prospective video validation.
