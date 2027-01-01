import secrets

from uuid import uuid4
from datetime import datetime, timedelta, timezone

from database.db import get_db_connection
from services.invitation import hash_token


# ========================================
# PREDEFINED SAFETY RESPONSES
# ========================================

SAFETY_RESPONSES = {

    "stop":
        "Please stop the transaction. I will contact you.",

    "verify":
        "Please independently verify the caller's identity.",

    "protect":
        "Do not share money, OTPs or banking information."

}


# ========================================
# GET ELIGIBLE DEMO CONTACTS
# ========================================

def get_eligible_contacts():

    connection = get_db_connection()

    try:

        rows = connection.execute("""
            SELECT DISTINCT
                c.contact_id,
                c.name,
                c.relationship

            FROM trusted_contacts c

            JOIN contact_invitations i
                ON c.contact_id = i.contact_id

            WHERE i.status = 'accepted'
                AND c.consent = 1
                AND c.name = i.contact_name
                AND c.phone = i.contact_phone

            ORDER BY c.name
        """).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


# ========================================
# CREATE SAFETY ALERT
# ========================================

def create_safety_alert(
    contact_id,
    risk_score,
    consent=False
):

    if not isinstance(contact_id, str):

        return {"error": "Invalid contact ID."}

    if consent is not True:

        return {
            "error": "Explicit alert consent is required."
        }

    if type(risk_score) is not int:

        return {"error": "Invalid risk score."}

    if not 60 <= risk_score <= 100:

        return {
            "error": "Demo alerts require a high risk score."
        }

    connection = get_db_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        invitation = connection.execute("""
            SELECT i.invitation_id

            FROM contact_invitations i

            JOIN trusted_contacts c
                ON i.contact_id = c.contact_id

            WHERE c.contact_id = ?
                AND i.status = 'accepted'
                AND c.consent = 1
                AND c.name = i.contact_name
                AND c.phone = i.contact_phone

            ORDER BY i.responded_at DESC

            LIMIT 1
        """, (contact_id,)).fetchone()

        if invitation is None:

            return {
                "error": "Contact must accept a demo invitation first."
            }

        alert_id = str(uuid4())

        token = secrets.token_urlsafe(32)

        now = datetime.now(timezone.utc)

        expires_at = now + timedelta(hours=24)

        connection.execute("""
            INSERT INTO safety_alerts (
                alert_id,
                contact_id,
                invitation_id,
                token_hash,
                risk_score,
                risk_level,
                consent,
                status,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert_id,
            contact_id,
            invitation["invitation_id"],
            hash_token(token),
            risk_score,
            "High",
            1,
            "pending",
            now.isoformat(),
            expires_at.isoformat()
        ))

        connection.commit()

        return {
            "success": True,
            "alert_id": alert_id,
            "alert_url": "/safety-alert/" + token,
            "status": "pending",
            "simulation": True,
            "message": "Demo safety alert created."
        }

    finally:

        connection.close()


# ========================================
# VALIDATE ALERT TOKEN
# ========================================

def validate_alert(connection, token):

    if not isinstance(token, str):

        return None

    if not 20 <= len(token) <= 128:

        return None

    alert = connection.execute("""
        SELECT a.*, c.name AS contact_name

        FROM safety_alerts a

        JOIN trusted_contacts c
            ON a.contact_id = c.contact_id

        JOIN contact_invitations i
            ON a.invitation_id = i.invitation_id
            AND i.contact_id = c.contact_id

        WHERE a.token_hash = ?
            AND i.status = 'accepted'
            AND c.consent = 1
            AND c.name = i.contact_name
            AND c.phone = i.contact_phone
    """, (hash_token(token),)).fetchone()

    if alert is None:

        return None

    if datetime.now(timezone.utc) >= datetime.fromisoformat(
        alert["expires_at"]
    ):

        return None

    return alert


# ========================================
# GET ALERT DETAILS
# ========================================

def get_safety_alert(token):

    connection = get_db_connection()

    try:

        alert = validate_alert(connection, token)

        if alert is None:

            return {
                "error": "Alert is invalid, expired or revoked."
            }

        return {
            "success": True,
            "contact_name": alert["contact_name"],
            "risk_score": alert["risk_score"],
            "risk_level": alert["risk_level"],
            "status": alert["status"],
            "simulation": True
        }

    finally:

        connection.close()


# ========================================
# RESPOND TO SAFETY ALERT
# ========================================

def respond_to_alert(token, response_code):

    if (
        not isinstance(response_code, str)
        or response_code not in SAFETY_RESPONSES
    ):

        return {"error": "Invalid safety response."}

    connection = get_db_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        alert = validate_alert(connection, token)

        if alert is None:

            return {
                "error": "Alert is invalid, expired or revoked."
            }

        if alert["status"] != "pending":

            return {
                "error": "This alert has already been answered."
            }

        message = SAFETY_RESPONSES[response_code]

        responded_at = datetime.now(
            timezone.utc
        ).isoformat()

        connection.execute("""
            INSERT INTO alert_responses (
                response_id,
                alert_id,
                response_message,
                responded_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            str(uuid4()),
            alert["alert_id"],
            message,
            responded_at
        ))

        connection.execute("""
            UPDATE safety_alerts
            SET status = 'acknowledged'
            WHERE alert_id = ?
        """, (alert["alert_id"],))

        connection.commit()

        return {
            "success": True,
            "status": "acknowledged",
            "response_message": message,
            "simulation": True
        }

    finally:

        connection.close()


# ========================================
# CHECK ALERT RESPONSE STATUS
# ========================================

def get_alert_status(alert_id):

    connection = get_db_connection()

    try:

        alert = connection.execute("""
            SELECT
                a.alert_id,
                a.status,
                a.expires_at,
                c.name AS contact_name,
                c.consent,
                i.status AS invitation_status,
                i.contact_name AS invited_name,
                i.contact_phone AS invited_phone,
                c.phone AS current_phone,
                r.response_message,
                r.responded_at

            FROM safety_alerts a

            JOIN trusted_contacts c
                ON a.contact_id = c.contact_id

            JOIN contact_invitations i
                ON a.invitation_id = i.invitation_id

            LEFT JOIN alert_responses r
                ON a.alert_id = r.alert_id

            WHERE a.alert_id = ?
        """, (alert_id,)).fetchone()

        if alert is None:

            return {"error": "Safety alert not found."}

        status = alert["status"]

        if status == "pending":

            if (
                alert["invitation_status"] != "accepted"
                or not alert["consent"]
                or alert["contact_name"] != alert["invited_name"]
                or alert["current_phone"] != alert["invited_phone"]
            ):

                status = "revoked"

            elif datetime.now(timezone.utc) >= datetime.fromisoformat(
                alert["expires_at"]
            ):

                status = "expired"

        return {
            "success": True,
            "alert_id": alert["alert_id"],
            "contact_name": alert["contact_name"],
            "status": status,
            "response_message": alert["response_message"],
            "responded_at": alert["responded_at"],
            "simulation": True
        }

    finally:

        connection.close()