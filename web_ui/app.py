import os
import sys
import threading
from typing import Dict, Any, List
from flask import Flask, render_template, request, send_from_directory, jsonify

# Base directory for absolute paths
WEB_UI_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(WEB_UI_DIR)

# Add PROJECT_ROOT to sys.path for local imports
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import config
import automation
from logger_setup import get_logger

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(WEB_UI_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ---------------------------------------------------------------------------
# Global State Management (V4)
# ---------------------------------------------------------------------------
_state_lock = threading.Lock()
STATE: Dict[str, Any] = {
    "status": "idle", # "idle", "running", "error"
    "total": 0,
    "success": 0,
    "failed": 0,
    "skipped": 0,
    "processed": 0,
    "records": [], # List of {id, status, msg}
    "current_step": "System Ready",
    "activity_timeline": [] # List of strings
}

def add_activity(msg: str):
    """Add a user-friendly milestone to the activity timeline."""
    with _state_lock:
        STATE["activity_timeline"].append(msg)
        if len(STATE["activity_timeline"]) > 20: 
            STATE["activity_timeline"].pop(0)

def set_current_step(msg: str):
    """Set the currently active technical step."""
    with _state_lock:
        STATE["current_step"] = msg

def update_state_callback():
    """Callback passed to automation.py to sync counts to the UI state."""
    with _state_lock:
        STATE["success"] = automation._success_count
        STATE["failed"] = len(automation._failed_records)
        STATE["skipped"] = automation._skipped_count
        STATE["processed"] = STATE["success"] + STATE["failed"] + STATE["skipped"]
        STATE["records"] = list(automation._processed_records)

from profile_loader import SiteProfile

def run_automation_thread(filepath: str, dry_run: bool, headless: bool, url: str, has_login: bool, username: str = "", password: str = ""):
    """Background thread runner with V6 Enterprise Profile support."""
    global STATE
    logger = get_logger("web_v6")
    
    try:
        # 1. Reset State
        with _state_lock:
            STATE["activity_timeline"] = []
            STATE["current_step"] = "Initializing..."
            STATE["status"] = "running"
            STATE["records"] = []
        
        add_activity("🚀 Starting V6 Enterprise session")
        
        # 2. Dynamic Profile Loading (Part 1 Architecture)
        # For now, we use a single profile or match by URL if possible.
        # Defaulting to registration_site.json for this demo.
        profile_path = os.path.join(PROJECT_ROOT, "configs", "registration_site.json")
        profile = SiteProfile(profile_path)
        
        add_activity(f"📂 Profile Loaded: {profile.site_name}")
        
        # Sync old config flags (for legacy support within engine)
        config.DRY_RUN = dry_run
        config.HEADLESS = headless
        config.LOGIN_URL = url
        if has_login:
            config.LOGIN_USERNAME = username
            config.LOGIN_PASSWORD = password

        # 3. Load Records (Part 2 Smart Mapping)
        automation.reset_counts()
        valid_records, skipped_records, mapping = automation.load_records(logger, filepath, profile)
        
        with _state_lock:
            STATE["total"] = len(valid_records) + len(skipped_records)
        
        add_activity(f"📊 Excel: {len(valid_records)} valid, {len(skipped_records)} skipped")

        # 4. Processing Loop (Part 3 Fixes)
        all_to_report = valid_records + skipped_records
        
        from concurrent.futures import ThreadPoolExecutor
        futures = []
        with ThreadPoolExecutor(max_workers=config.MAX_WORKERS) as executor:
            for i, record in enumerate(all_to_report):
                f = executor.submit(
                    automation.process_record, 
                    record, i, len(all_to_report), logger, 
                    profile,
                    update_state_callback, 
                    set_current_step
                )
                futures.append(f)
        
        # Check if any threads crashed completely
        for f in futures:
            try:
                f.result()
            except Exception as e:
                logger.error(f"Worker Future Error: {e}")

        add_activity("✅ Batch processing finished")

        with _state_lock:
            STATE["status"] = "idle"
            STATE["current_step"] = "Complete"
            
    except Exception as e:
        logger.error(f"Web worker thread error: {e}")
        add_activity(f"❌ Error: {str(e)}")
        with _state_lock:
            STATE["status"] = "error"


# ---------------------------------------------------------------------------
# API Routes (V5)
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/run", methods=["POST"])
def run():
    if STATE["status"] == "running":
        return jsonify({"error": "Automation already running"}), 400

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    url = request.form.get("website_url")
    has_login = request.form.get("has_login") == "true"
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    
    dry_run = request.form.get("dry_run") == "true"
    headless = request.form.get("headless") == "true"
    
    if not url:
        return jsonify({"error": "Website URL is required"}), 400
    
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400
        
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)
    
    # Start thread V5
    thread = threading.Thread(target=run_automation_thread, args=(filepath, dry_run, headless, url, has_login, username, password))
    thread.daemon = True
    thread.start()
    
    return jsonify({"message": "Automation started"})


@app.route("/summary")
def summary():
    with _state_lock:
        return jsonify(STATE)

@app.route("/logs")
def get_logs():
    log_path = os.path.join(PROJECT_ROOT, "automation_log.txt")
    if not os.path.exists(log_path):
        return ""
    
    try:
        with open(log_path, "r", encoding="utf-8", errors="replace") as f:
            # Return last 100 lines
            lines = f.readlines()
            return "".join(lines[-100:])
    except Exception as e:
        return f"Log Read Error: {e}"


@app.route("/download-failed")
def download_failed():
    return send_from_directory(PROJECT_ROOT, config.FAILED_RECORDS_FILE, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
