from datetime import datetime, timezone
import json
import os
import smtplib
from email.message import EmailMessage
from flask import Flask, jsonify, request, send_from_directory
from data import COURSES, CENTERS
from config import (
    ADMIN_TOKEN,
    MONGODB_DB,
    MONGODB_URI,
    OWNER_EMAIL,
    SMTP_FROM,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USER,
)

try:
    from pymongo import MongoClient
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=500)
    client.admin.command("ping")
    db = client[MONGODB_DB]
except Exception:
    db = None

app = Flask(__name__, static_folder="../frontend", static_url_path="/assets")
enquiries = []
ENQUIRIES_FILE = os.path.join(os.path.dirname(__file__), "enquiries.json")

def save_local_enquiry(enquiry):
    stored = []
    if os.path.exists(ENQUIRIES_FILE):
        with open(ENQUIRIES_FILE, encoding="utf-8") as file:
            stored = json.load(file)
    stored.append(enquiry)
    with open(ENQUIRIES_FILE, "w", encoding="utf-8") as file:
        json.dump(stored, file, indent=2)

def read_local_enquiries():
    if not os.path.exists(ENQUIRIES_FILE):
        return []
    with open(ENQUIRIES_FILE, encoding="utf-8") as file:
        return json.load(file)

def notify_owner(enquiry):
    if not all([OWNER_EMAIL, SMTP_HOST, SMTP_FROM]):
        return
    message = EmailMessage()
    message["Subject"] = f"New CSC enquiry from {enquiry['name']}"
    message["From"] = SMTP_FROM
    message["To"] = OWNER_EMAIL
    message.set_content("\n".join([
        "A new enquiry was submitted on the CSC website.",
        "",
        f"Name: {enquiry['name']}",
        f"Phone: {enquiry['phone']}",
        f"Email: {enquiry['email'] or 'Not provided'}",
        f"Course: {enquiry['course_interested']}",
        f"Centre: {enquiry['preferred_center']}",
        f"Message: {enquiry['message'] or 'Not provided'}",
        f"Submitted: {enquiry['submitted_at']}",
    ]))
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
        server.starttls()
        if SMTP_USER and SMTP_PASSWORD:
            server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(message)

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
        save_local_enquiry(enquiry)
    try:
        notify_owner(enquiry)
    except (OSError, smtplib.SMTPException) as error:
        app.logger.error("Enquiry saved but owner notification failed: %s", error)
        return jsonify({"message":"Your enquiry was received and saved. The team will contact you shortly."}), 201
    return jsonify({"message":"Thank you. Your enquiry was sent successfully. Our team will contact you shortly."}), 201

@app.get("/api/enquiries")
def get_enquiries():
    if not ADMIN_TOKEN or request.headers.get("X-Admin-Token") != ADMIN_TOKEN:
        return jsonify({"error": "Unauthorised"}), 401
    stored = list(db.enquiries.find({}, {"_id": 0}).sort("submitted_at", -1)) if db is not None else read_local_enquiries()[::-1]
    return jsonify(stored)

@app.get("/admin")
def admin():
    if not ADMIN_TOKEN or request.args.get("token") != ADMIN_TOKEN:
        return "Unauthorised", 401
    return send_from_directory(app.static_folder, "admin.html")

@app.get("/")
@app.get("/<path:path>")
def site(path=""):
    if path.startswith("api/"): return jsonify({"error":"Not found"}), 404
    return send_from_directory(app.static_folder, "index.html")

if __name__ == "__main__": app.run(debug=True, port=5000)
