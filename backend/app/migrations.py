"""
Idempotent database schema migration helper for AgriWaste Exchange.
Safely adds missing columns to existing tables without dropping or altering existing user data.
"""
from sqlalchemy import text
from sqlalchemy.engine import Engine


COLUMN_MIGRATIONS = [
    ("users", "preferred_language", "VARCHAR(10) NOT NULL DEFAULT 'en'"),
    ("orders", "listing_id", "INTEGER"),
    ("orders", "farmer_id", "INTEGER"),
    ("orders", "offer_price_per_ton", "FLOAT"),
    ("orders", "cancellation_reason", "TEXT"),
    ("orders", "cancellation_actor_id", "INTEGER"),
    ("orders", "cancelled_at", "DATETIME"),
    ("orders", "dispute_reason", "TEXT"),
    ("transport_jobs", "tracking_active", "BOOLEAN NOT NULL DEFAULT 0"),
    ("transport_jobs", "tracking_paused", "BOOLEAN NOT NULL DEFAULT 0"),
    ("transport_jobs", "current_lat", "FLOAT"),
    ("transport_jobs", "current_lng", "FLOAT"),
    ("transport_jobs", "last_location_at", "DATETIME"),
    ("transport_jobs", "pickup_lat", "FLOAT"),
    ("transport_jobs", "pickup_lng", "FLOAT"),
    ("transport_jobs", "delivery_lat", "FLOAT"),
    ("transport_jobs", "delivery_lng", "FLOAT"),
    ("transport_jobs", "trip_started_at", "DATETIME"),
    ("transport_jobs", "driver_name", "VARCHAR(100)"),
    ("transport_jobs", "vehicle_number", "VARCHAR(50)"),
    ("farmer_profiles", "taluka", "VARCHAR(100)"),
    ("farmer_profiles", "pincode", "VARCHAR(10)"),
    ("farmer_profiles", "complete_address", "TEXT"),
    ("buyer_profiles", "district", "VARCHAR(100)"),
    ("buyer_profiles", "taluka", "VARCHAR(100)"),
    ("buyer_profiles", "pincode", "VARCHAR(10)"),
    ("orders", "pickup_verified_at", "DATETIME"),
    ("orders", "delivery_verified_at", "DATETIME"),
    ("orders", "payment_status", "VARCHAR(30) NOT NULL DEFAULT 'pending'"),
    ("orders", "payment_reference", "VARCHAR(120)"),
    ("orders", "paid_at", "DATETIME"),
]


def run_safe_migrations(engine: Engine) -> None:
    """Inspect existing SQLite/SQL tables and add missing columns safely."""
    dialect = engine.dialect.name
    with engine.begin() as conn:
        for table_name, col_name, col_def in COLUMN_MIGRATIONS:
            if dialect == "sqlite":
                table_exists = conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table' AND name=:t"),
                    {"t": table_name},
                ).fetchone()
                if not table_exists:
                    continue
                cols = [
                    row[1]
                    for row in conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
                ]
                if col_name not in cols:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}"))
            else:
                conn.execute(
                    text(f"ALTER TABLE {table_name} ADD COLUMN IF NOT EXISTS {col_name} {col_def}")
                )
