# GI Strictures Working Group Definitions Project — Deployable Package

Expert consensus survey (Round 1 of Modified Delphi Process) for establishing unified definitions of recurrent and refractory benign gastrointestinal strictures.

## What this package includes

- `app.py` — Flask application (Python/SQLite backend)
- `survey_schema.json` — All survey content: 7 sections, ~80 questions across participant info, outcome priorities, proposed definitions, clinical vignettes, etiology/anatomic considerations, and final agreement rating
- `templates/survey.html` — Respondent-facing survey page
- `templates/admin.html` — Admin dashboard (stats + schema editor)
- `requirements.txt` — Python dependencies (Flask, gunicorn)
- `Procfile` — Process declaration for Render/Railway
- `render.yaml` — Render blueprint for one-click deploy with persistent disk

## Survey structure

| Section | Content |
|---|---|
| Participant Information | Role, years in practice, anatomic focus, patient experience |
| Section 1 | Patient-centered outcome priorities (8 outcomes, 1–9 scale) |
| Section 2A | Refractory primary criterion — agreement + threshold alternatives |
| Section 2B | Refractory secondary criteria — 5 criteria rated individually |
| Section 2C | Recurrent stricture definition — agreement + time threshold |
| Section 3 | 5 clinical vignettes (esophageal, pyloric, colorectal, radiation-induced, patient burden) |
| Section 4 | Etiology-specific considerations (caustic, radiation, Crohn's, EoE) |
| Section 5 | Anatomic-specific considerations (esophagus vs. pylorus vs. colorectum) |
| Section 6 | Implementation and practical considerations |
| Section 7 | Final overall agreement + research/clinical utility ratings |

## Local development

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export ADMIN_KEY='your-secret-key'
python app.py
```

- Survey: http://127.0.0.1:5000/
- Admin:  http://127.0.0.1:5000/admin?key=your-secret-key
- CSV:    http://127.0.0.1:5000/admin/export.csv?key=your-secret-key

## Deploy on Render

1. Push this folder to a private GitHub repository
2. Render → New → Blueprint → connect repo → Render detects `render.yaml`
3. Render creates: Python web service + persistent disk + auto-generated `ADMIN_KEY`
4. Find your `ADMIN_KEY` under the service's Environment tab
5. Access admin at: `https://your-app.onrender.com/admin?key=YOUR_ADMIN_KEY`

## Editing survey content

Edit `survey_schema.json` directly, or use the admin dashboard schema editor and redeploy.
Question types supported: `likert9`, `single`, `multi`, `text`, `textarea`, `info`.

## CSV export

The CSV download (`/admin/export.csv?key=...`) includes one row per respondent with columns for all expert info fields plus one column per survey question ID. File: `gi_stricture_delphi_round1_responses.csv`.

## Security

Change `ADMIN_KEY` before deployment. The default value (`change-me-admin-key`) is insecure.
