import sqlite3
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )
elif DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg://", 1
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Read old SQLite database
sqlite_conn = sqlite3.connect("database.db")
sqlite_conn.row_factory = sqlite3.Row

old_records = sqlite_conn.execute("""
    SELECT application_id, applicant_name, job_role, status, date_of_birth
    FROM applications
""").fetchall()

# Insert into Neon without overwriting existing records
with engine.begin() as conn:
    for record in old_records:
        result = conn.execute(text("""
            INSERT INTO applications
            (application_id, applicant_name, job_role, status, date_of_birth)
            VALUES
            (:application_id, :applicant_name, :job_role, :status, :date_of_birth)
            ON CONFLICT (application_id) DO NOTHING
        """), {
            "application_id": record["application_id"],
            "applicant_name": record["applicant_name"],
            "job_role": record["job_role"],
            "status": record["status"],
            "date_of_birth": record["date_of_birth"]
        })

        if result.rowcount:
            print(record["application_id"], "Migrated successfully")
        else:
            print(record["application_id"], "Already exists - skipped")

sqlite_conn.close()
engine.dispose()

print("\nMigration completed!")