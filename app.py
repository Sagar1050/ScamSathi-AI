from services.safety_alert import (
    get_eligible_contacts,
    create_safety_alert,
    get_safety_alert,
    respond_to_alert,
    get_alert_status
)
from services.invitation import (
    generate_invitation,
    get_invitation,
    respond_to_invitation
)
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv
from services.hybrid_service import analyse_hybrid
from database.db import initialize_database

from services.trusted_contact import (
    save_trusted_contact,
    get_all_trusted_contacts,
    update_trusted_contact,
    delete_trusted_contact
)
import os


# ========================================
# APPLICATION CONFIGURATION
# ========================================

load_dotenv()

app = Flask(__name__)


# Secure hosted demonstration
import hmac
from flask import Response


@app.before_request
def protect_hosted_demo():
    hosted = os.getenv("RENDER") == "true"
    password = os.getenv("DEMO_PASSWORD", "")

    if not hosted and not password:
        return None

    if not password:
        return Response(
            "Demo access is not configured.",
            status=503
        )

    auth = request.authorization

    if auth and auth.type == "basic":
        valid_user = hmac.compare_digest(
            (auth.username or "").encode("utf-8"),
            b"judge"
        )

        valid_password = hmac.compare_digest(
            (auth.password or "").encode("utf-8"),
            password.encode("utf-8")
        )

        if valid_user and valid_password:
            return None

    return Response(
        "ScamSathi AI - Authorized Demo Access",
        status=401,
        headers={
            "WWW-Authenticate":
                'Basic realm="ScamSathi AI Demo"',
            "Cache-Control": "no-store"
        }
    )


initialize_database()

app.config["MAX_CONTENT_LENGTH"] = 128 * 1024


# ========================================
# HOME PAGE
# ========================================

@app.route("/")
def home():

    return render_template("index.html")

# ========================================
# TRUSTED CONTACT PAGE
# ========================================

@app.route("/trusted-contacts")
def trusted_contacts_page():
    return render_template("trusted_contacts.html")


# ========================================
# HEALTH CHECK API
# ========================================

@app.route("/api/health")
def health():

    return jsonify({

        "application": "ScamSathi AI",

        "status": "running",

        "message": "Backend is working successfully",

        "detection_engine": "Hybrid AI + Rule-Based Detection"

    })


# ========================================
# CONVERSATION ANALYSIS API
# ========================================

@app.route("/api/analyse", methods=["POST"])
def analyse():

    data = request.get_json(silent=True)

    # Validate incoming JSON

    if not isinstance(data, dict):

        return jsonify({

            "error": "Invalid JSON request."

        }), 400

    # Extract user input

    conversation = data.get("conversation", "")

    language = data.get("language", "en")

    allow_ai = data.get("allow_ai", False)

    # Validate conversation

    if not isinstance(conversation, str):

        return jsonify({

            "error": "Conversation must be text."

        }), 400

    conversation = conversation.strip()

    if len(conversation) < 10:

        return jsonify({

            "error": "Please enter at least 10 characters."

        }), 400

    if len(conversation) > 10000:

        return jsonify({

            "error": "Conversation exceeds the character limit."

        }), 400

    # Validate selected language

    if language not in ("en", "hi", "kn"):

        return jsonify({

            "error": "Unsupported language."

        }), 400

    # Validate AI consent

    if type(allow_ai) is not bool:

        return jsonify({

            "error": "Invalid AI consent value."

        }), 400

    try:

        # Execute hybrid detection engine

        result = analyse_hybrid(

            conversation=conversation,

            language=language,

            allow_ai=allow_ai

        )

        # Return analysis results

        return jsonify(result), 200

    except Exception:

        return jsonify({

            "error": "Unable to analyse the conversation."

        }), 500


# ========================================
# REQUEST SIZE ERROR HANDLER
# ========================================
# ========================================
# TRUSTED CONTACT REGISTRATION API
# ========================================
# ========================================
# CREATE TRUSTED CONTACT
# ========================================

@app.route("/api/trusted-contacts", methods=["POST"])
def register_trusted_contact():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    result = save_trusted_contact(
        name=data.get("name", ""),
        phone=data.get("phone", ""),
        relationship=data.get("relationship", ""),
        consent=data.get("consent", False)
    )

    if "error" in result:

        if result["error"] == (
            "This mobile number is already registered."
        ):
            return jsonify(result), 409

        return jsonify(result), 400

    return jsonify(result), 201


# ========================================
# READ TRUSTED CONTACTS
# ========================================

@app.route("/api/trusted-contacts", methods=["GET"])
def list_trusted_contacts():

    contacts = get_all_trusted_contacts()

    return jsonify({
        "success": True,
        "contacts": contacts,
        "total": len(contacts)
    }), 200


# ========================================
# UPDATE TRUSTED CONTACT
# ========================================

@app.route(
    "/api/trusted-contacts/<contact_id>",
    methods=["PUT"]
)
def edit_trusted_contact(contact_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    result = update_trusted_contact(
        contact_id=contact_id,
        name=data.get("name", ""),
        phone=data.get("phone", ""),
        relationship=data.get("relationship", ""),
        consent=data.get("consent", False)
    )

    if "error" in result:

        if result["error"] == "Trusted contact not found.":
            return jsonify(result), 404

        return jsonify(result), 400

    return jsonify(result), 200


# ========================================
# DELETE TRUSTED CONTACT
# ========================================

@app.route(
    "/api/trusted-contacts/<contact_id>",
    methods=["DELETE"]
)
def remove_trusted_contact(contact_id):

    result = delete_trusted_contact(contact_id)

    if "error" in result:
        return jsonify(result), 404

    return jsonify(result), 200
# ========================================
# GENERATE CONTACT INVITATION
# ========================================

@app.route(
    "/api/trusted-contacts/<contact_id>/invite",
    methods=["POST"]
)
def invite_trusted_contact(contact_id):

    result = generate_invitation(contact_id)

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 201


# ========================================
# INVITATION PAGE
# ========================================

@app.route("/invitation/<token>")
def invitation_page(token):

    return render_template("invitation.html")


# ========================================
# GET INVITATION DETAILS
# ========================================

@app.route("/api/invitations/<token>", methods=["GET"])
def invitation_details(token):

    result = get_invitation(token)

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 200


# ========================================
# RESPOND TO INVITATION
# ========================================

@app.route("/api/invitations/<token>", methods=["POST"])
def invitation_response(token):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request."
        }), 400

    result = respond_to_invitation(
        token,
        data.get("decision")
    )

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 200


# ========================================
# INVITATION PRIVACY HEADERS
# ========================================

@app.after_request
def invitation_privacy_headers(response):

    if request.path.startswith(
        ("/invitation/", "/api/invitations/")
    ) or request.path.endswith("/invite"):

        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"

    return response
# ========================================
# ELIGIBLE TRUSTED CONTACTS
# ========================================

@app.route("/api/eligible-contacts")
def eligible_contacts():

    return jsonify({
        "success": True,
        "contacts": get_eligible_contacts()
    }), 200


# ========================================
# CREATE SAFETY ALERT
# ========================================

@app.route("/api/safety-alerts", methods=["POST"])
def generate_safety_alert():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request."
        }), 400

    result = create_safety_alert(
        contact_id=data.get("contact_id"),
        risk_score=data.get("risk_score"),
        consent=data.get("consent", False)
    )

    if "error" in result:

        return jsonify(result), 400

    return jsonify(result), 201


# ========================================
# RECIPIENT ALERT PAGE
# ========================================

@app.route("/safety-alert/<token>")
def safety_alert_page(token):

    return render_template("safety_alert.html")


# ========================================
# GET ALERT DETAILS
# ========================================

@app.route("/api/safety-alerts/recipient/<token>")
def safety_alert_details(token):

    result = get_safety_alert(token)

    if "error" in result:

        return jsonify(result), 400

    return jsonify(result), 200


# ========================================
# RESPOND TO SAFETY ALERT
# ========================================

@app.route(
    "/api/safety-alerts/recipient/<token>",
    methods=["POST"]
)
def safety_alert_response(token):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request."
        }), 400

    result = respond_to_alert(
        token,
        data.get("response_code")
    )

    if "error" in result:

        return jsonify(result), 400

    return jsonify(result), 200


# ========================================
# CHECK ALERT STATUS
# ========================================

@app.route("/api/safety-alerts/status/<alert_id>")
def safety_alert_status(alert_id):

    result = get_alert_status(alert_id)

    if "error" in result:

        return jsonify(result), 404

    return jsonify(result), 200


# ========================================
# SAFETY ALERT PRIVACY HEADERS
# ========================================

@app.after_request
def safety_alert_privacy_headers(response):

    if request.path.startswith((
        "/safety-alert/",
        "/api/safety-alerts",
        "/api/eligible-contacts"
    )):

        response.headers["Cache-Control"] = "no-store"

        response.headers["Referrer-Policy"] = "no-referrer"

    return response
# ========================================
# START FLASK SERVER
# ========================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=os.getenv("FLASK_DEBUG") == "1"

    )
