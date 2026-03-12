from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

from server.session_manager import SessionManager

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:3000"])

session_manager = SessionManager()


@app.route("/start-session", methods=["POST"])
def start_session():
    data = request.get_json(silent=True)
    if not data or not data.get("session_id"):
        return jsonify({"error": "session_id is required"}), 400

    session_id = str(data["session_id"]).strip()
    if not session_id:
        return jsonify({"error": "session_id cannot be empty"}), 400

    try:
        session_manager.start(session_id)
        return jsonify({"status": "started", "session_id": session_id}), 200
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 409


@app.route("/end-session", methods=["POST"])
def end_session():
    data = request.get_json(silent=True)
    if not data or not data.get("session_id"):
        return jsonify({"error": "session_id is required"}), 400

    session_id = str(data["session_id"]).strip()

    if not session_manager.is_active():
        return jsonify({"error": "No active session"}), 404

    if session_manager.get_current_session_id() != session_id:
        return jsonify({"error": "session_id does not match active session"}), 409

    session = session_manager.end()
    duration = int((datetime.now() - session.started_at).total_seconds())

    return jsonify({
        "status": "ended",
        "session_id": session.session_id,
        "duration_seconds": duration,
        "distraction_events": session.distraction_events,
        "total_distraction_seconds": 0,
        "focus_score": 100,
    }), 200
