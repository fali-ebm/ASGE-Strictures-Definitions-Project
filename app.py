import os, json, csv, io, uuid
from datetime import datetime
from flask import Flask, request, jsonify, render_template, Response, redirect, url_for

app = Flask(__name__)

DATA_FILE = "responses.json"
ADMIN_KEY = os.environ.get("ADMIN_KEY", "admin2025gi")

def load_responses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_response(data):
    responses = load_responses()
    data["id"] = str(uuid.uuid4())
    data["submitted_at"] = datetime.utcnow().isoformat()
    responses.append(data)
    with open(DATA_FILE, "w") as f:
        json.dump(responses, f, indent=2)
    return data["id"]

@app.route("/")
def index():
    return render_template("survey.html")

@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data"}), 400
    rid = save_response(data)
    return jsonify({"success": True, "id": rid})

@app.route("/admin")
def admin():
    key = request.args.get("key", "")
    if key != ADMIN_KEY:
        return render_template("admin_login.html")
    responses = load_responses()
    return render_template("admin.html", responses=responses, count=len(responses), key=ADMIN_KEY)

@app.route("/admin/export.csv")
def export_csv():
    key = request.args.get("key", "")
    if key != ADMIN_KEY:
        return "Unauthorized", 401
    responses = load_responses()
    if not responses:
        return "No responses yet.", 200
    all_keys = set()
    for r in responses:
        all_keys.update(r.keys())
    all_keys = sorted(all_keys)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=all_keys, extrasaction='ignore')
    writer.writeheader()
    for r in responses:
        writer.writerow({k: r.get(k, "") for k in all_keys})
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=gi_stricture_responses.csv"})

@app.route("/admin/delete/<rid>")
def delete_response(rid):
    key = request.args.get("key", "")
    if key != ADMIN_KEY:
        return "Unauthorized", 401
    responses = load_responses()
    responses = [r for r in responses if r.get("id") != rid]
    with open(DATA_FILE, "w") as f:
        json.dump(responses, f, indent=2)
    return redirect(url_for("admin", key=key))

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
