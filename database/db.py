# ========================================
# SCAMSATHI AI - DATABASE CONNECTION
# ========================================

import sqlite3
from pathlib import Path


# ========================================
# DATABASE LOCATION
# ========================================

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "scamsathi.db"


# ========================================
# DATABASE CONNECTION
# ========================================

def get_db_connection():

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# ========================================
# INITIALIZE DATABASE
# ========================================

def initialize_database():

    connection = get_db_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS trusted_contacts (

                contact_id TEXT PRIMARY KEY,

                name TEXT NOT NULL,

                phone TEXT NOT NULL UNIQUE,

                relationship TEXT NOT NULL,

                consent INTEGER NOT NULL
                    CHECK (consent IN (0, 1)),

                verification_status TEXT NOT NULL
                    DEFAULT 'pending'
                    CHECK (
                        verification_status IN (
                            'pending',
                            'verified',
                            'declined'
                        )
                    ),

                created_at TEXT NOT NULL

            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS contact_invitations (

                invitation_id TEXT PRIMARY KEY,

                contact_id TEXT NOT NULL,

                token_hash TEXT NOT NULL UNIQUE,

                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        status IN (
                            'pending',
                            'accepted',
                            'declined',
                            'revoked'
                        )
                    ),

                contact_name TEXT NOT NULL,

                contact_phone TEXT NOT NULL,

                created_at TEXT NOT NULL,

                expires_at TEXT NOT NULL,

                responded_at TEXT,

                FOREIGN KEY (contact_id)
                    REFERENCES trusted_contacts(contact_id)
                    ON DELETE CASCADE

            )
        """)
                # ========================================
        # SAFETY ALERTS TABLE
        # ========================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS safety_alerts (

                alert_id TEXT PRIMARY KEY,

                contact_id TEXT NOT NULL,

                invitation_id TEXT NOT NULL,

                token_hash TEXT NOT NULL UNIQUE,

                risk_score INTEGER NOT NULL
                    CHECK (risk_score BETWEEN 60 AND 100),

                risk_level TEXT NOT NULL
                    CHECK (risk_level = 'High'),

                consent INTEGER NOT NULL
                    CHECK (consent = 1),

                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        status IN (
                            'pending',
                            'acknowledged'
                        )
                    ),

                created_at TEXT NOT NULL,

                expires_at TEXT NOT NULL,

                FOREIGN KEY (contact_id)
                    REFERENCES trusted_contacts(contact_id)
                    ON DELETE CASCADE,

                FOREIGN KEY (invitation_id)
                    REFERENCES contact_invitations(invitation_id)
                    ON DELETE CASCADE

            )
        """)


        # ========================================
        # ALERT RESPONSES TABLE
        # ========================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS alert_responses (

                response_id TEXT PRIMARY KEY,

                alert_id TEXT NOT NULL UNIQUE,

                response_message TEXT NOT NULL,

                responded_at TEXT NOT NULL,

                FOREIGN KEY (alert_id)
                    REFERENCES safety_alerts(alert_id)
                    ON DELETE CASCADE

            )
        """)

        connection.commit()

    finally:

        connection.close()


# ========================================
# DIRECT EXECUTION
# ========================================

if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully.")

    print("Database location:", DATABASE_PATH)