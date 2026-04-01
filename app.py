import csv
import io
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_file, abort

BASE_DIR = Path(__file__).resolve().parent

# Use Render persistent disk if mounted, otherwise fall back to local directory.
# The disk is mounted at /opt/render/project/src per render.yaml.
_DATA_DIR = Path('/opt/render/project/src') if Path('/opt/render/project/src').exists() else BASE_DIR
DB_PATH = _DATA_DIR / 'responses.db'
SCHEMA_PATH = BASE_DIR / 'survey_schema.json'
ADMIN_KEY = os.getenv('ADMIN_KEY', 'change-me-admin-key')

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        '''
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submitted_at TEXT NOT NULL,
            name TEXT,
            email TEXT,
            institution TEXT,
            specialty TEXT,
            role TEXT,
            metadata_json TEXT,
            answers_json TEXT NOT NULL
        )
        '''
    )
    conn.commit()
    conn.close()


def load_schema():
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def require_admin():
    provided = request.args.get('key') or request.headers.get('X-Admin-Key') or request.form.get('admin_key')
    if provided != ADMIN_KEY:
        abort(403)


@app.route('/')
def home():
    return render_template('survey.html')


@app.route('/thankyou')
def thankyou():
    return render_template('thankyou.html')


@app.route('/vignettes')
def vignettes():
    return render_template('vignettes.html')


@app.route('/admin')
def admin():
    require_admin()
    return render_template('admin.html')


@app.route('/api/schema', methods=['GET'])
def api_schema():
    return jsonify(load_schema())


@app.route('/api/schema', methods=['POST'])
def api_save_schema():
    require_admin()
    payload = request.get_json(force=True)
    with open(SCHEMA_PATH, 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return jsonify({'ok': True})


@app.route('/api/submit', methods=['POST'])
def api_submit():
    payload = request.get_json(force=True)
    expert = payload.get('expert', {})
    answers = payload.get('answers', {})
    metadata = payload.get('metadata', {})
    submitted_at = datetime.utcnow().isoformat(timespec='seconds') + 'Z'

    conn = get_db()
    conn.execute(
        '''
        INSERT INTO responses (submitted_at, name, email, institution, specialty, role, metadata_json, answers_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            submitted_at,
            expert.get('name', ''),
            expert.get('email', ''),
            expert.get('institution', ''),
            expert.get('specialty', ''),
            expert.get('role', ''),
            json.dumps(metadata, ensure_ascii=False),
            json.dumps(answers, ensure_ascii=False),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({'ok': True, 'submitted_at': submitted_at})


@app.route('/api/stats')
def api_stats():
    require_admin()
    conn = get_db()
    count = conn.execute('SELECT COUNT(*) AS c FROM responses').fetchone()['c']
    latest = conn.execute(
        'SELECT submitted_at, name, institution FROM responses ORDER BY id DESC LIMIT 5'
    ).fetchall()
    conn.close()
    return jsonify({
        'count': count,
        'latest': [dict(r) for r in latest],
    })


@app.route('/admin/export.csv')
def export_csv():
    require_admin()
    conn = get_db()
    rows = conn.execute('SELECT * FROM responses ORDER BY id').fetchall()
    conn.close()

    flattened = []
    all_answer_keys = set()
    for row in rows:
        answers = json.loads(row['answers_json']) if row['answers_json'] else {}
        all_answer_keys.update(answers.keys())
        flat = {
            'id': row['id'],
            'submitted_at': row['submitted_at'],
            'name': row['name'],
            'email': row['email'],
            'institution': row['institution'],
            'specialty': row['specialty'],
            'role': row['role'],
        }
        flat.update(answers)
        flattened.append(flat)

    headers = ['id', 'submitted_at', 'name', 'email', 'institution', 'specialty', 'role'] + sorted(all_answer_keys)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=headers, extrasaction='ignore')
    writer.writeheader()
    for row in flattened:
        writer.writerow(row)
    mem = io.BytesIO(buf.getvalue().encode('utf-8-sig'))
    mem.seek(0)
    return send_file(
        mem,
        mimetype='text/csv',
        as_attachment=True,
        download_name='gi_stricture_delphi_round1_responses.csv'
    )


# Initialise DB on startup (works for both `python app.py` and gunicorn)
init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)), debug=True)
