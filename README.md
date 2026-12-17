# Can the first meeting change the second?

A consulting project for a county rice insurance team in Jiangxi, China. The question is whether changing the first-round form from opt-in to opt-out increases purchases among later households shown information on earlier decisions.

## Video Presentation

[Watch the five-minute recommendation brief](https://youtu.be/X_dxKlEo4Qk) · 4 min 59 sec · Synthetic English narration with on-screen captions.

## Streamlit dashboard

[Open the enrollment planner](https://econ5200-rice-insurance.streamlit.app/)

Change reach, the retained share of the historical effect, the minimum target, or the estimation method. The expected increment and both confidence limits scale with reach and retention. Changing the target alone changes the decision criterion.

## Adversarial Q&A

Open the [Issues tab](https://github.com/wanchenlang-max/econ5200-rice-insurance/issues) to ask about identification, inference, or the expansion rule. The closed-issue history preserves resolved discussions.

## Decision in brief

First-round opt-out increased estimated second-round take-up by **10.56 percentage points** (95% CI 3.90 to 17.23) in the informed sample. At full transfer, that represents about 106 additional buyers per 1,000 comparable later participants, with an interval of 39 to 172. The illustrative target of 50 lies inside the interval. Run a randomized pilot with a roster and independent consent checks before expanding.

## Reproduce the results

Use Python 3.12 in a fresh environment, with this directory as the working directory. The app reads the local results, so it needs no API key, network data fetch, or serialized model.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
python verify.py
python -m streamlit run app.py
```

On Windows use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell. Streamlit Community Cloud can run `app.py` from the repository root on the main branch using Python 3.12.

The verification script recalculates the estimates and compares them with the stored JSON, checks the cluster sandwich by direct residual sums, reproduces published rounded estimates, tests the two Anderson–Rubin endpoints and exercises the dashboard. Run it before regenerating the JSON to check the archived file. An informational Streamlit warning about running in bare mode can appear under AppTest.

## Files

| File | Purpose |
| --- | --- |
| social_insure.csv | All 1,410 rows, with coded village labels and no row index |
| rebuild_data.py | Optional reconstruction and content comparison from the archived public package |
| EDA.ipynb | Executed exploratory checks on assignment, missingness, balance and weights |
| analysis.py | Clustered estimates, replication, bootstrap, leave-one-out and sensitivity tests |
| results.json | Unrounded coefficients, endpoints, sample checks and the CSV digest |
| scenarios.py | Pure function for expected gains and the decision rule |
| app.py | Interactive dashboard and scenario download |
| verify.py | Numeric and Streamlit screen tests |
| requirements.txt | Pinned direct dependencies for estimation, verification and the app |

The executed notebook is readable on GitHub. To run it locally, install JupyterLab separately and open it beside the Python files. Neither Jupyter nor rdatasets is needed by the deployed app.

## Data provenance

- Jing Cai, Alain de Janvry and Elisabeth Sadoulet (2015). [Social Networks and the Decision to Insure](https://doi.org/10.1257/app.20130442). *American Economic Journal: Applied Economics*, 7(2), 81–108. See the village assignment in section II and Table 6, especially columns 5 and 6.
- [The Effect, Chapter 19](https://theeffectbook.net/ch-InstrumentalVariables.html) describes the informed second-round subsample and provides the IV specification.
- [causaldata codebook](https://vincentarelbundock.github.io/Rdatasets/doc/causaldata/social_insure.html) and [public CSV](https://vincentarelbundock.github.io/Rdatasets/csv/causaldata/social_insure.csv). The codebook calls pre_takeup_rate a prior rate. For this analysis it is the earlier round's realized village purchase share. It varies with the default. Including it as a baseline control would block part of the effect.

The extraction uses rdatasets 0.2.10, drops only the generated row index, encodes the two geographic labels sequentially in sorted order and writes up to 12 significant digits. No survey record is removed from the main comparison. To reconstruct or compare the CSV, use the same pandas version as in requirements.txt.

```bash
python -m pip install rdatasets==0.2.10
python rebuild_data.py
```

The normalized SHA-256 is `491061e68007696ad7c0b31c5a33146870f4ab71bbd1f3976adca5e82d267189`. The script refuses to replace a different CSV. See the original providers for data attribution and reuse terms.

## What is identified?

- **default** is the village's first-round buy rule. **takeup_survey** records the later household's decision. **address** is the natural village, and **village** is the larger administrative unit. **intensive** is a session indicator. The eight controls are listed in analysis.py.
- The primary estimate is 354/683 minus 300/727. CR1 inference clusters at the 166 natural villages and uses 165 degrees of freedom. The village bootstrap draws within each arm 9,999 times with seed 5200. Equal village weighting changes the estimand and uses a Welch interval.
- The adjusted exercise uses 1,378 complete cases with administrative fixed effects. The reduced form is 0.09337 (SE 0.03012). An IV ratio of 0.791 concerns the mechanism under additional restrictions. The recommendation uses assignment. The app never treats an arbitrary early purchase share as a randomized intervention.
- Selection into the second round, cross-village communication and transfer to aggregate-only disclosure remain unresolved. Unknown costs preclude a profit estimate. A 10% missing fraction in each arm with opposing worst-case outcomes could reverse the observed sign. This is a hypothetical bound.
- The project used AI assistance for code, interpretation and presentation. The separate methodology appendix documents checks. No personal identifiers or login credentials are required to run the project.
