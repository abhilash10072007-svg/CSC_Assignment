from datetime import datetime, timezone
from flask import Flask, jsonify, request, send_from_directory
from data import COURSES, CENTERS
from config import MONGODB_URI, MONGODB_DB

try:
    from pymongo import MongoClient
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=500)
    client.admin.command("ping")
    db = client[MONGODB_DB]
except Exception:
    db = None

app = Flask(__name__, static_folder="../frontend", static_url_path="/assets")
enquiries = []

@app.get("/api/courses")
def courses():
    stored = list(db.courses.find({}, {"_id": 0})) if db is not None else []
    return jsonify(stored or COURSES)

@app.get("/api/centers")
def centers():
    stored = list(db.centers.find({}, {"_id": 0})) if db is not None else []
    return jsonify(stored or CENTERS)

@app.post("/api/contact")
def contact():
    payload = request.get_json(silent=True) or {}
    required = ["name", "phone", "course_interested", "preferred_center"]
    if any(not str(payload.get(field, "")).strip() for field in required):
        return jsonify({"error":"Please complete the required fields."}), 400
    enquiry = {key: str(payload.get(key, "")).strip() for key in ["name","phone","email","course_interested","preferred_center","message"]}
    enquiry["submitted_at"] = datetime.now(timezone.utc).isoformat()
    if db is not None:
        db.enquiries.insert_one(enquiry)
    else:
        enquiries.append(enquiry)
    return jsonify({"message":"Thank you. Our team will contact you shortly."}), 201

@app.get("/")
@app.get("/<path:path>")
def site(path=""):
    if path.startswith("api/"): return jsonify({"error":"Not found"}), 404
    return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__": app.run(debug=True, port=5000)
