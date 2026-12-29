# PreSurgicalAI — Implementation Plan

**User Review Required — IMPORTANT**

Exact Model & Scaling Alignment:
- During model analysis we found `scaler.pkl` contains no actionable parameters (zero means / unit variances). To avoid incorrect outputs we reverse-engineered the training subset (Kaggle Cardiovascular Disease Dataset, 54,942 samples, random_state=0, systolic_bp in [80,250], diastolic_bp in [50,140]).
- The recovered per-feature means and standard deviations MUST be hardcoded into the Flask app and used to compute exact Z-scores prior to calling the XGBoost model. Replace the placeholder arrays below with the recovered values.

---

## Repo-level changes (new / modified files)
- `app.py` (new): core Flask app and blueprint registration.
- `requirements.txt` (new): pinned deps.
- `database.db` (new): SQLite database file created at runtime.
- `static/css/*` (new/updated): `style.css`, `login.css`, `dashboard.css`, `patient.css`, `report.css`.
- `static/js/*` (new/updated): `main.js`, `validation.js`, `dashboard.js`, `patient.js`.
- `templates/*` (new/updated): `index.html`, `login.html`, `dashboard.html`, `patient.html`, `prediction.html`, `result.html`, `report.html`, `navbar.html`, `sidebar.html`, `footer.html`.
- `IMPLEMENTATION_PLAN.md` (this file)

---

## Requirements (to add to `requirements.txt`)
Flask==3.0.0
Flask-Login==0.6.3
xgboost==2.1.4
scikit-learn==1.6.1
joblib==1.5.1
pandas==2.3.2
numpy==1.26.4
reportlab==4.0.0   # for PDF generation (optional)
We recommend pinning exact patch versions when preparing production.

---

## Database schema (SQLite)
Two primary tables: `users` and `patients`.

SQL:

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  username TEXT UNIQUE,
  password TEXT,
  name TEXT
);

CREATE TABLE IF NOT EXISTS patients (
  id INTEGER PRIMARY KEY,
  name TEXT,
  age INTEGER,
  gender TEXT,
  height REAL,
  weight REAL,
  systolic_bp REAL,
  diastolic_bp REAL,
  cholesterol INTEGER,
  glucose INTEGER,
  heart_rate REAL,
  smoking INTEGER,
  alcohol INTEGER,
  physical_activity INTEGER,
  previous_disease TEXT,
  previous_surgery TEXT,
  symptoms TEXT,
  probability REAL,
  risk_level TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

Seed: Create a default doctor user (username: `doctor`, password: `Password123`). Use a hashed password in production (this seed uses plaintext only for initial development).

---

## app.py responsibilities
- Initialize Flask app, `Flask-Login`, and DB connection.
- Create and register Blueprints:
  - `auth` (login/logout)
  - `dashboard` (overview)
  - `patients` (registration, list, detail)
  - `prediction` (prediction endpoint + async loading endpoint)
  - `reports` (PDF generation)
- Load `prediction_model.pkl` and `scaler.pkl` on startup (model via `joblib.load()` or `xgboost.Booster()` as appropriate). Note: `scaler.pkl` is present but invalid — use hardcoded means/stds for scaling.
- Implement a helper to compute feature vector, apply exact Z-score scaling, and call the model to obtain probability.

Example scaling code (replace MEANS and STDS with recovered arrays):

```python
import numpy as np

# Placeholder arrays — REPLACE with recovered values
FEATURE_MEANS = np.array([/* 16 means */])
FEATURE_STDS = np.array([/* 16 stds */])

def scale_input(x: np.ndarray) -> np.ndarray:
    # x: shape (n_features,) or (1, n_features)
    return (x - FEATURE_MEANS) / FEATURE_STDS
```

Model invocation (example for sklearn/xgboost wrapper that returns probability):

```python
prob = model.predict_proba(scaled.reshape(1, -1))[:, 1][0]
```

If `prediction_model.pkl` is a raw xgboost.Booster, use DMatrix and `bst.predict()`.

---

## Feature engineering notes
- Input features expected: the same 16 features used during training (document them explicitly in the code and templates).
- Compute BMI from `height` (meters) and `weight` (kg) as a derived feature if required by the model.
- Ensure categorical fields map to the exact encodings used during training (e.g., gender, smoking: 0/1, cholesterol categories). Add explicit mapping tables in code.

---

## Surgical Recommendation Engine
Based on model probability p:
- High Risk (p >= 0.70):
  - Tests: CBC, ECG, Blood Sugar, KFT, Troponin
  - Actions: ICU ready, reserve blood units, cardiologist & anesthesiologist review
- Medium Risk (0.35 <= p < 0.70):
  - Tests: CBC, ECG, Blood Sugar, KFT
  - Actions: Blood units (1-2), anesthesiologist clearance
- Low Risk (p < 0.35):
  - Tests: Routine CBC, Blood Sugar
  - Actions: Standard pre-op prep

Store `probability` and `risk_level` into `patients` table when a prediction completes.

---

## Frontend
- Design language: CSS variables, glassmorphism, responsive grid.
- Key templates:
  - `login.html`: glassmorphic login card with client-side validation.
  - `dashboard.html`: stat cards, Chart.js visualizations (risk breakdown, volumes).
  - `patient.html`: multi-step registration, dynamic BMI and BP helper.
  - `prediction.html` / `result.html`: transition + probability gauge and recommendations.
  - `report.html`: printable clinical AI report; include a "Print / Export PDF" button.
- JS behaviors:
  - Live field validation (`validation.js`), BMI calc (`patient.js`), charts (`dashboard.js`).

Note: If charting is used, add Chart.js to the static assets or via CDN.

---

## PDF reporting
- Use `reportlab` or `WeasyPrint` for HTML→PDF. Keep `report.html` print-friendly and use CSS `@media print` for layout.
- Include patient summary, probability, risk level, list of recommended tests/actions, and clinician signature area.

---

## Security & Production Notes
- Hash passwords with `werkzeug.security` or `bcrypt` — do not keep plaintext in production.
- Protect model files and DB from public access.
- Consider using environment variables for secret keys and config.

---

## Verification Plan
Automated:
- Lint Python files (`flake8`/`ruff`) and run basic syntax checks.
- Unit tests for `scale_input()` to ensure known raw inputs map to expected Z-scores (use the recovered means/stds as fixtures).
- Integration test that posts a sample patient payload and checks stored `probability` and `risk_level`.

Manual:
1. Start app:

```bash
python3 app.py
```

2. Visit `http://localhost:5000` and login with:
   - username: `doctor`
   - password: `Password123`
3. Navigate the sidebar, add a patient and verify:
   - BMI updates dynamically in the registration form
   - Prediction loading animation appears
   - Result page shows probability, risk-level, and recommendation list
4. Open `report.html` and use Print → Save as PDF to verify print layout.

---

## Deployment & Run (dev)
1. Install dependencies (uses system Python — no virtual environment required):

```bash
pip3 install -r requirements.txt
```

2. Run app:

```bash
python3 app.py
# or
./run.sh
```

---

## Testing notes for the exact-scaling requirement
- Because `scaler.pkl` is not reliable, add a unit test that asserts `FEATURE_MEANS` and `FEATURE_STDS` match the recovered values (store them in a guarded test fixture). This prevents accidental replacement with an incorrect scaler.
- Add a small CSV fixture with known sample(s) from the recovered training subset and assert that the saved model produces the known probabilities (within rounding tolerance).

---

## Next steps (recommended execution order)
1. Scaffold `app.py`, register blueprints, and create the DB initialization + seed logic.
2. Add `requirements.txt` and install dependencies with system Python.
3. Implement model-loading & scaling helper with placeholder arrays (add tests placeholder).
4. Create `patients` and `users` routes and templates for `login`, `patient`, and `result`.
5. Implement recommendation engine and store outputs in DB.
6. Add PDF generation and finalize CSS/JS assets.
7. Run automated verification and manual checks.

---

## Notes / Open Questions for User
- Please supply the recovered 16 feature means and stds to hardcode into `app.py` (or confirm if you want them in a secure JSON file).
- Confirm whether `prediction_model.pkl` is a scikit wrapper (`.predict_proba`) or raw `xgboost.Booster`.
- Confirm production password hashing scheme and whether the default seed user is acceptable.

---

**Audit Trail:** This plan captures the exact-scaling mitigation (hardcoded recovered parameters). Do not use the `scaler.pkl` alone for production predictions.

End of plan.
