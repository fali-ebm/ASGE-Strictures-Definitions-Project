# GI Strictures Working Group — Definitions Project Survey

## Deploy on Render (2 minutes)

1. **Upload to GitHub**
   - Create new repo at https://github.com/new
   - Upload ALL files in this folder to the repo root
   - `render.yaml` must be at the top level

2. **Deploy**
   - Go to https://dashboard.render.com
   - Click **New +** → **Blueprint**
   - Connect GitHub, select your repo
   - Click **Apply Blueprint**
   - Wait ~2 minutes

3. **Get your URLs**
   - Survey: `https://YOUR-APP.onrender.com`
   - Admin: `https://YOUR-APP.onrender.com/admin`
   - Find ADMIN_KEY under: Service → Settings → Environment

4. **Export responses**
   - `https://YOUR-APP.onrender.com/admin/export.csv?key=YOUR_ADMIN_KEY`

## On-page editing
- Open the survey
- Click **"✏ Edit Survey"** (bottom right)
- Edit any text, questions, or answer choices directly
- Click **"💾 Save Edits"** to save locally
- Click **"⬇ Export HTML"** to download updated survey file

## Files
- `app.py` — Flask backend
- `templates/survey.html` — Full survey interface
- `templates/admin.html` — Admin dashboard
- `requirements.txt` — Dependencies
- `render.yaml` — Render deployment config
- `responses.json` — Created automatically on first submission
