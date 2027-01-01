import secrets
import hashlib

from uuid import uuid4
from datetime import datetime, timedelta, timezone

from database.db import get_db_connection


# ========================================
# HASH INVITATION TOKEN
# ========================================

def hash_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


# ========================================
# GENERATE INVITATION
# ========================================

def generate_invitation(contact_id):

    connection = get_db_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        contact = connection.execute("""
            SELECT *
            FROM trusted_contacts
            WHERE contact_id = ?
        """, (contact_id,)).fetchone()

        if contact is None:

            return {
                "error": "Trusted contact not found."
            }

        if not contact["consent"]:

            return {
                "error": "Contact registration consent is required."
            }

        token = secrets.token_urlsafe(32)

        invitation_id = str(uuid4())

        now = datetime.now(timezone.utc)

        expires_at = now + timedelta(hours=24)

        # Revoke previous invitations

        connection.execute("""
            UPDATE contact_invitations
            SET status = 'revoked'
            WHERE contact_id = ?
            AND status IN ('pending', 'accepted')
        """, (contact_id,))

        connection.execute("""
            INSERT INTO contact_invitations (
                invitation_id,
                contact_id,
                token_hash,
                status,
                contact_name,
                contact_phone,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            invitation_id,
            contact_id,
            hash_token(token),
            "pending",
            contact["name"],
            contact["phone"],
            now.isoformat(),
            expires_at.isoformat()
        ))

        connection.commit()

        return {
            "success": True,
            "invitation_id": invitation_id,
            "invitation_url": "/invitation/" + token,
            "expires_at": expires_at.isoformat(),
            "simulation": True,
            "message": "Demo invitation generated."
        }

    finally:

        connection.close()


# ========================================
# VALIDATE INVITATION
# ========================================

def validate_invitation(connection, token):

    if not isinstance(token, str):

        return None

    if not 20 <= len(token) <= 128:

        return None

    invitation = connection.execute("""
        SELECT i.*, c.name AS current_name,
               c.phone AS current_phone,
               c.consent AS current_consent

        FROM contact_invitations i

        JOIN trusted_contacts c
            ON i.contact_id = c.contact_id

        WHERE i.token_hash = ?
    """, (hash_token(token),)).fetchone()

    if invitation is None:

        return None

    if invitation["status"] != "pending":

        return None

    expires_at = datetime.fromisoformat(
        invitation["expires_at"]
    )

    if datetime.now(timezone.utc) >= expires_at:

        return None

    if (
        invitation["contact_name"]
        != invitation["current_name"]

        or invitation["contact_phone"]
        != invitation["current_phone"]

        or not invitation["current_consent"]
    ):

        return None

    return invitation


# ========================================
# GET INVITATION DETAILS
# ========================================

def get_invitation(token):

    connection = get_db_connection()

    try:

        invitation = validate_invitation(
            connection,
            token
        )

        if invitation is None:

            return {
                "error": "Invitation is invalid, expired or already used."
            }

        return {
            "success": True,
            "contact_name": invitation["contact_name"],
            "expires_at": invitation["expires_at"],
            "simulation": True
        }

    finally:

        connection.close()


# ========================================
# ACCEPT OR DECLINE INVITATION
# ========================================

def respond_to_invitation(token, decision):

    if decision not in ("accepted", "declined"):

        return {
            "error": "Invalid invitation response."
        }

    connection = get_db_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        invitation = validate_invitation(
            connection,
            token
        )

        if invitation is None:

            return {
                "error": "Invitation is invalid, expired or already used."
            }

        connection.execute("""
            UPDATE contact_invitations
            SET status = ?,
                responded_at = ?
            WHERE invitation_id = ?
        """, (
            decision,
            datetime.now(timezone.utc).isoformat(),
            invitation["invitation_id"]
        ))

        connection.commit()

        return {
            "success": True,
            "status": decision,
            "simulation": True,
            "message": "Demo invitation " + decision + "."
        }

    finally:

        connection.close()