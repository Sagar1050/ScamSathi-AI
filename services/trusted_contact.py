# ========================================
# SCAMSATHI AI - TRUSTED CONTACT SERVICE
# ========================================
import sqlite3
from database.db import get_db_connection
import re
from uuid import uuid4
from datetime import datetime, timezone


# ========================================
# SUPPORTED RELATIONSHIPS
# ========================================

VALID_RELATIONSHIPS = {
    "Parent",
    "Sibling",
    "Friend",
    "Spouse",
    "Relative",
    "Guardian",
    "Other"
}


# ========================================
# VALIDATE PHONE NUMBER
# ========================================

def validate_phone(phone):

    if not isinstance(phone, str):
        return None

    phone = re.sub(r"[\s()-]", "", phone)

    # Indian mobile number

    if re.fullmatch(r"[6-9]\d{9}", phone):
        return "+91" + phone

    # Indian mobile number with country code

    if re.fullmatch(r"\+91[6-9]\d{9}", phone):
        return phone

    return None


# ========================================
# CREATE TRUSTED CONTACT
# ========================================

def create_trusted_contact(
    name,
    phone,
    relationship,
    consent=False
):

    # Validate name

    if not isinstance(name, str):
        return {"error": "Invalid contact name."}

    name = name.strip()

    if not 2 <= len(name) <= 80:
        return {
            "error": "Contact name must contain 2 to 80 characters."
        }

    # Validate phone number

    normalized_phone = validate_phone(phone)

    if normalized_phone is None:
        return {
            "error": "Enter a valid Indian mobile number."
        }

    # Validate relationship

    if (
        not isinstance(relationship, str)
        or relationship not in VALID_RELATIONSHIPS
    ):
        return {
            "error": "Select a valid relationship."
        }

    # Check user consent

    if consent is not True:
        return {
            "error": "Consent is required to register a trusted contact."
        }

    # Generate contact record

    contact = {
        "contact_id": str(uuid4()),
        "name": name,
        "phone": normalized_phone,
        "relationship": relationship,
        "consent": True,
        "verification_status": "pending",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return {
        "success": True,
        "contact": contact
    }
# ========================================
# SAVE TRUSTED CONTACT TO DATABASE
# ========================================

def save_trusted_contact(
    name,
    phone,
    relationship,
    consent=False
):

    # Validate contact details

    result = create_trusted_contact(
        name=name,
        phone=phone,
        relationship=relationship,
        consent=consent
    )

    if "error" in result:
        return result

    contact = result["contact"]

    connection = get_db_connection()

    try:

        connection.execute("""
            INSERT INTO trusted_contacts (
                contact_id,
                name,
                phone,
                relationship,
                consent,
                verification_status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            contact["contact_id"],
            contact["name"],
            contact["phone"],
            contact["relationship"],
            int(contact["consent"]),
            contact["verification_status"],
            contact["created_at"]
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Trusted contact saved successfully.",
            "contact": contact,
            "persisted": True
        }

    except sqlite3.IntegrityError:

        connection.rollback()

        existing = connection.execute(
            """
            SELECT contact_id
            FROM trusted_contacts
            WHERE phone = ?
            """,
            (contact["phone"],)
        ).fetchone()

        if existing is not None:
            return {
                "error": "This mobile number is already registered."
            }

        return {
            "error": "Unable to save contact due to a database constraint."
        }

    finally:

        connection.close()


# ========================================
# RETRIEVE ALL TRUSTED CONTACTS
# ========================================

def get_all_trusted_contacts():

    connection = get_db_connection()

    try:

        rows = connection.execute("""
            SELECT
                contact_id,
                name,
                phone,
                relationship,
                consent,
                verification_status,
                created_at
            FROM trusted_contacts
            ORDER BY created_at DESC
        """).fetchall()

        contacts = []

        for row in rows:

            contact = dict(row)

            contact["consent"] = bool(
                contact["consent"]
            )

            contacts.append(contact)

        return contacts

    finally:

        connection.close()
    # ========================================
# UPDATE TRUSTED CONTACT
# ========================================

def update_trusted_contact(
    contact_id,
    name,
    phone,
    relationship,
    consent=False
):

    # Validate updated information

    result = create_trusted_contact(
        name=name,
        phone=phone,
        relationship=relationship,
        consent=consent
    )

    if "error" in result:
        return result

    contact = result["contact"]

    connection = get_db_connection()

    try:

        # Check whether contact exists
        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute("""
            SELECT *
            FROM trusted_contacts
            WHERE contact_id = ?
        """, (contact_id,)).fetchone()

        if existing is None:

            return {
                "error": "Trusted contact not found."
            }

        # Reset verification if identity details change

        verification_status = existing[
            "verification_status"
        ]

        if (
            existing["phone"] != contact["phone"]
            or existing["name"] != contact["name"]
        ):

            verification_status = "pending"
            connection.execute("""
                UPDATE contact_invitations
                SET status = 'revoked'
                WHERE contact_id = ?
                AND status IN ('pending', 'accepted')
            """, (contact_id,))

        # Update database record

        connection.execute("""
            UPDATE trusted_contacts
            SET
                name = ?,
                phone = ?,
                relationship = ?,
                consent = ?,
                verification_status = ?
            WHERE contact_id = ?
        """, (
            contact["name"],
            contact["phone"],
            contact["relationship"],
            int(contact["consent"]),
            verification_status,
            contact_id
        ))

        connection.commit()

        return {
            "success": True,
            "message": "Trusted contact updated successfully."
        }

    except sqlite3.IntegrityError:

        connection.rollback()

        return {
            "error": "Unable to update contact. The mobile number may already be registered."
        }

    finally:

        connection.close()


# ========================================
# DELETE TRUSTED CONTACT
# ========================================

def delete_trusted_contact(contact_id):

    connection = get_db_connection()

    try:

        cursor = connection.execute("""
            DELETE FROM trusted_contacts
            WHERE contact_id = ?
        """, (contact_id,))

        if cursor.rowcount == 0:

            return {
                "error": "Trusted contact not found."
            }

        connection.commit()

        return {
            "success": True,
            "message": "Trusted contact deleted successfully."
        }

    finally:

        connection.close()