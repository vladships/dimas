#!/usr/bin/env python3
"""Initialize database with sample pipeline jobs."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.base import SessionLocal, init_db
from app.models import ETLJob
from app.pipelines import list_pipelines
from app.utils import setup_logging

# Setup logging
setup_logging()


def init_database():
    """Initialize database and create pipeline jobs."""
    print("Initializing database...")

    # Create all tables
    init_db()
    print("✓ Database tables created")

    # Create session
    session = SessionLocal()

    try:
        # Create pipeline job records
        pipelines = list_pipelines()

        for pipeline_config in pipelines:
            # Check if job already exists
            existing = session.query(ETLJob).filter_by(name=pipeline_config.name).first()

            if not existing:
                job = ETLJob(
                    name=pipeline_config.name,
                    description=pipeline_config.description,
                    source_type=pipeline_config.source_type,
                    source_resource=pipeline_config.source_resource,
                    sink_table=pipeline_config.sink_table,
                    mode=pipeline_config.mode,
                    schedule_cron=pipeline_config.schedule_cron,
                    enabled=pipeline_config.enabled,
                )
                session.add(job)
                print(f"✓ Created job: {pipeline_config.name}")
            else:
                print(f"  Job already exists: {pipeline_config.name}")

        session.commit()
        print("\n✓ Database initialization complete!")

    except Exception as e:
        session.rollback()
        print(f"\n✗ Error initializing database: {e}")
        raise

    finally:
        session.close()


if __name__ == "__main__":
    init_database()
