# 7. Demo interface: Discharge readmission check

## ▶ Open the live app: **<https://exsu-500-team-8-readmission.streamlit.app/>**

Public, free, no login and nothing to install. Fully usable: every button, tab, example, upload and download works.
If nobody has opened it for a few days it shows a "wake up" screen first; press the button and wait about 30 seconds.

| Device | How to open | What you get |
|---|---|---|
| **Desktop or laptop** (Chrome, Edge, Safari, Firefox) | open the link | two columns: the form on the left, the result on the right |
| **iPad / tablet** | open the link in Safari or Chrome | the same two-column layout, sized to the screen |
| **iPhone / phone** | open the link in Safari or Chrome | one column: form first, result below it; the tabs scroll sideways |

There is one link for all three. The app detects the screen size by itself and scales to it, so there is no
separate mobile version to choose. Tip: on iPhone or iPad, tap **Share → Add to Home Screen** to open it like an app.

**Course prototype for research and educational purposes. Not a medical device. Not for clinical use.**
The app shows this notice on every tab. Never enter real patient information; all examples are made up.

## What the interface shows

A bilingual (English / French) web app for the **discharge-planning team**. It estimates a diabetic patient's
chance of being readmitted within 30 days, explains the estimate in plain words, suggests next steps, and
shows how the model was built and tested.

| Tab | For | What it does |
|---|---|---|
| **Quick risk check** | discharge nurse or physician | 8 key inputs (the rest under *More details*); the % risk; the risk group with how often such patients were really readmitted; the top 3 reasons in plain words; suggested next steps, marked as a draft for the clinical lead to approve |
| **Patient & family** | to go through together with a clinician | a 100-person picture, plain sentences and a "what helps" list; no chart, and it never says "you will be readmitted" |
| **Worklist** | care coordinator | upload a CSV (template provided) or use made-up demo patients; ranked list; choose how many the team can follow up (top X%) and see what that catches; download the list |
| **How this works** | graders and curious users | an 8-step walk-through with Back / Next, reusing the result tables and figures |

## Walk-through demo (screenshots)

All screenshots were taken on 6 Dec 2026 from the same code that runs at the public link, using the made-up
**higher-risk example**. More shots (French on iPhone) are in [`examples/`](examples/README.md).

**1. Start screen (desktop).** Title, English / Français switch, the "not for clinical use" notice, the four tabs and
two example buttons.

<img src="walkthrough/01_desktop_start.png" alt="Start screen on desktop" width="800">

**2. Quick risk check.** Press **Example: higher risk**, then **Estimate risk**. The result shows 23.3% (high risk),
where that sits against the 11% average, how often similar patients were readmitted (22 of 100), the three main reasons
and a checklist of suggested next steps.

<img src="walkthrough/02_desktop_result.png" alt="Risk result for the higher-risk example" width="800">

**3. Patient & family.** The same result in plain words for the patient: 23 of 100 people in colour, the things that
raise the chance, and what helps.

<img src="walkthrough/03_desktop_patient_family.png" alt="Patient and family view" width="800">

**4. Worklist.** Press **Use made-up demo patients** (or upload a CSV). Patients are ranked by risk; choose how many the
team can follow up (here the top 20%, which catches about 38% of readmissions) and download the list.

<img src="walkthrough/04_desktop_worklist.png" alt="Ranked worklist of made-up patients" width="800">

**5. How this works.** Eight steps, with Back / Next, from the question and the data to the results and limits.

<img src="walkthrough/05_desktop_how_it_works.png" alt="How this works, step 1" width="800">

**6. Français.** Press **Français** at the top: every label, result and explanation switches to French.

<img src="walkthrough/06_desktop_french.png" alt="The same result in French" width="800">

**7. iPad and iPhone.** Same link, scaled automatically. Checked on a real iPhone on 6 Dec 2026.

| iPad: start | iPad: result | iPhone: start | iPhone: result |
|---|---|---|---|
| <img src="walkthrough/07_ipad_start.png" alt="iPad start screen" width="200"> | <img src="walkthrough/08_ipad_result.png" alt="iPad result" width="200"> | <img src="walkthrough/07_iphone_start.png" alt="iPhone start screen" width="160"> | <img src="walkthrough/08_iphone_result.png" alt="iPhone result" width="160"> |

## How it was built

- **App:** one Python file, [`app.py`](app.py), written with [Streamlit](https://streamlit.io) (a Python library
  that turns a script into a web page). Streamlit's layout adapts to the screen width, which is why one link works on
  desktop, tablet and phone. All text is in [`i18n/strings.json`](i18n/strings.json), English and French.
- **Model:** CatBoost gradient boosting with Platt calibration, test AUROC 0.677, built by
  [`scripts/17_build_demo_model.py`](../scripts/17_build_demo_model.py) and saved in [`model/`](model/) (details in
  [`../MODEL_CARD.md`](../MODEL_CARD.md)). The app loads the saved model; it does not retrain. The report's best model
  (0.685) needs features the form does not ask for, so the interface keeps this simpler model.
- **Reasons:** the top three reasons come from SHAP values (how much each input pushed this patient's estimate up or
  down), turned into plain sentences.
- **Fairness choice:** sex, race and insurance are not asked. The estimate is averaged over how these were distributed
  in the training patients ([`model/interface_assets.json`](model/interface_assets.json), built by
  [`scripts/28_interface_assets.py`](../scripts/28_interface_assets.py)), and they are never shown as reasons.
- **Numbers on screen** (risk groups, "22 of 100", worklist capacity) come from the unseen test patients
  ([`assets/`](assets/)).
- **French** reviewed by hand and corrected on 6 Dec 2026 ([`i18n/FR_REVIEW.md`](i18n/FR_REVIEW.md)); a francophone
  clinician still needs to approve it before real use. Every drop-down choice, including the admitting service, is
  translated, and switching language redraws the choices already selected (fixed 6 Dec 2026).
- **Typeface:** Atkinson Hyperlegible, designed for low-vision readers, stored in [`fonts/`](fonts/) (SIL Open
  Font License), so the app does not call a font service.
- **Hosting:** Streamlit Community Cloud, free, deployed from GitHub (next section).
- **Tests:** 15 automated tests (below). **Earlier versions** are kept unchanged in [`archive/`](archive/README.md).

## Where the public app runs

The public app is on **Streamlit Community Cloud** (free; decision 4 in [`REDESIGN_PROPOSAL.md`](REDESIGN_PROPOSAL.md))
at <https://exsu-500-team-8-readmission.streamlit.app/>, deployed on 6 Dec 2026 from **larichiu's fork** of this repository
(`larichiu/EXSU-500-Team-8`, branch `main`, file `7_interface/app.py`).

Why a fork: Streamlit only deploys from a repository where the GitHub account is an **admin**
([Streamlit docs](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account)).
This repository belongs to Kayla's personal account, where only the owner is an admin, so a collaborator deploys
from their own fork.

**After anything is merged into `main` here, update the live app:** open
<https://github.com/larichiu/EXSU-500-Team-8>, click **Sync fork**, then **Update branch**. Streamlit redeploys
within about a minute. Until the fork is synced, the live app shows the older version.

To deploy it again from scratch (for example if the fork is deleted):
1. Fork this repository on GitHub (**Fork**, keep "Copy the `main` branch only").
2. Go to <https://share.streamlit.io>, **Continue with GitHub**, and authorize Streamlit.
3. **Create app → Deploy a public app from GitHub**: repository = your fork, branch `main`,
   main file path `7_interface/app.py`, App URL `exsu-500-team-8-readmission` (only if the old app was deleted;
   otherwise choose another name). No secrets are needed.
4. **Deploy**, wait 3–5 minutes, then check both examples, each tab and the French switch, and open the URL in a
   private browser window to confirm it is public.

Good to know:
- The first deployment built on Python 3.14 (Streamlit's default) and works; `7_interface/requirements.txt` is the
  file it installs from.
- The app goes to sleep after some days without visitors; whoever opens the link next can wake it (about 30 s).
  It must stay reachable until **1 May 2027** for the bonus.
- Nothing typed or uploaded is stored.

## Run it on your computer

You need **Python 3.11 or 3.12** (3.12 is safest for CatBoost). No dataset is needed; the app uses the saved
model in `model/`. Git is not required.

1. **Get the files.** Download <https://github.com/kaylaarab/EXSU-500-Team-8/archive/refs/heads/main.zip>, extract
   it, and note the folder (for example `C:\Users\You\Desktop\EXSU-500-Team-8-main`). With Git: `git pull origin main`.
2. **Open a terminal in that folder** (PowerShell on Windows, Terminal on Mac):
   ```bash
   cd "path/to/EXSU-500-Team-8-main"
   ```
3. **Install and start:**
   ```bash
   python -m pip install -r 7_interface/requirements.txt
   ```
   ```bash
   python -m streamlit run 7_interface/app.py
   ```
4. The browser opens at <http://localhost:8501>. Stop with Ctrl+C.

| Message | Fix |
|---|---|
| `python` is not recognized | Install Python from <https://www.python.org/downloads/> and tick "Add python.exe to PATH"; or use `py -m pip ...` and `py -m streamlit ...` |
| `No such file` for `7_interface/...` | The terminal is in the wrong folder; `cd` into the extracted folder (it contains `README.md` and `7_interface`) |
| pip fails building `catboost`, numpy or pandas | Your Python is too new or too old; install Python 3.12 |
| Browser did not open | Open <http://localhost:8501> by hand |

**Without installing anything:** on the repository page, click **Code → Codespaces → Create codespace on main**.
The app starts by itself (setup in `../.devcontainer/`); open port **8501** from the **Ports** tab if no tab opens.
Stop the codespace when you are done so it does not use your free hours.

## Tests

```bash
python -m pytest 7_interface/test_app.py -v
```

15 headless tests (Streamlit's test harness): every string has English and French, both examples score, the
excluded "died or hospice" case is refused, the French switch works, the worklist demo and CSV upload rank
patients, French drop-downs, tables and figures show French, and so on. Last run 6 Dec 2026: 15 passed.

## Files

| Path | What it is |
|---|---|
| `app.py` | the app (v3) |
| `test_app.py` | its tests |
| `i18n/strings.json` | all interface text, English and French |
| `i18n/FR_REVIEW.md` | hand review of the French, with what was changed |
| `model/` | the saved CatBoost model, its input settings (`config.json`) and lookup tables (`interface_assets.json`) |
| `assets/` | result tables and figures shown in *How this works* |
| `fonts/` | the Atkinson Hyperlegible typeface and its licence |
| `walkthrough/` | the walk-through screenshots used in this README (desktop, iPad, iPhone) |
| `examples/` | earlier screenshots and the made-up worklist CSV |
| `REDESIGN_PROPOSAL.md` | why the app is built this way, and the team's decisions (6 Dec 2026) |
| `requirements.txt` | pinned packages (also used by Streamlit Community Cloud) |
| `archive/` | earlier versions, unchanged: v1 (Oct 2026), v2 (layout clean-up, 6 Dec 2026), the first draft of the proposal and first-draft screenshots of v3 |
