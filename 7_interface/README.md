# 7. Demo interface (optional course bonus)

A bilingual (English / French) web app for the **discharge-planning team**. It estimates a diabetic patient's
chance of being readmitted within 30 days, explains the estimate in plain words, suggests next steps, and
shows how the model was built and tested.

**Course prototype for research and educational purposes. Not a medical device. Not for clinical use.**
The app shows this notice on every tab. Never enter real patient information.

**Public link: <https://exsu-500-team-8-readmission.streamlit.app/>** (live since 6 Dec 2026; how it is hosted: [Where the public app runs](#where-the-public-app-runs)).

| Screen | For | What it does |
|---|---|---|
| **Quick risk check** | discharge nurse or physician | 8 key inputs (the rest under *More details*); the % risk; the risk group with how often such patients were really readmitted; the top 3 reasons in plain words; suggested next steps, marked as a draft for the clinical lead to approve |
| **Patient & family** | to go through together with a clinician | a 100-person picture, plain sentences and a "what helps" list; no chart, and it never says "you will be readmitted" |
| **Worklist** | care coordinator | upload a CSV (template provided) or use made-up demo patients; ranked list; choose how many the team can follow up (top X%) and see what that catches; download the list |
| **How this works** | graders and curious users | an 8-step walk-through with Back / Next, reusing the result tables and figures |

- **English / French** switch at the top. All text is in [`i18n/strings.json`](i18n/strings.json). The French was
  reviewed by hand and corrected on 6 Dec 2026 ([`i18n/FR_REVIEW.md`](i18n/FR_REVIEW.md)); a francophone
  clinician still needs to approve it before real use.
- **Sex, race and insurance are not asked.** The estimate is averaged over how these were distributed in the
  training patients ([`model/interface_assets.json`](model/interface_assets.json), built by
  [`scripts/28_interface_assets.py`](../scripts/28_interface_assets.py)), and they are never shown as reasons.
- **Works on desktop, iPad and iPhone** browsers. Screenshots: [`examples/`](examples/README.md).
- **Same model as before:** CatBoost with Platt calibration, test AUROC 0.677 ([`model/`](model/), see
  [`../MODEL_CARD.md`](../MODEL_CARD.md)). Only the interface changed.
- **Typeface:** Atkinson Hyperlegible, designed for low-vision readers, stored in [`fonts/`](fonts/) (SIL Open
  Font License), so the app does not call a font service.
- **Earlier versions** are kept unchanged in [`archive/`](archive/README.md).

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

12 headless tests (Streamlit's test harness): every string has English and French, both examples score, the
excluded "died or hospice" case is refused, the French switch works, the worklist demo and CSV upload rank
patients, and so on. Last run 6 Dec 2026: 12 passed.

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
| `examples/` | screenshots and the made-up worklist CSV |
| `REDESIGN_PROPOSAL.md` | why the app is built this way, and the team's decisions (6 Dec 2026) |
| `requirements.txt` | pinned packages (also used by Streamlit Community Cloud) |
| `archive/` | earlier versions, unchanged: v1 (Oct 2026), v2 (layout clean-up, 6 Dec 2026), the first draft of the proposal and first-draft screenshots of v3 |
