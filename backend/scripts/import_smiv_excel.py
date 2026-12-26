#!/usr/bin/env python3
"""
Import real incident records from SMIV Region7.xlsx into the SMIV database.
Usage:
    PYTHONPATH=./backend ./backend/venv/bin/python backend/scripts/import_smiv_excel.py --replace
"""
import argparse
import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.database import SessionLocal, Base, engine, run_auto_migrations
from app.services.excel_import_service import import_excel_bytes


def main():
    parser = argparse.ArgumentParser(description="Import SMIV Region7.xlsx into database")
    parser.add_argument(
        "--file",
        default=os.path.join(os.path.dirname(BACKEND_DIR), "SMIV Region7.xlsx"),
        help="Path to SMIV Region7.xlsx",
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Delete all existing incidents before importing",
    )
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"ERROR: Excel file not found at {args.file}")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)
    run_auto_migrations()

    with open(args.file, "rb") as f:
        content = f.read()

    db = SessionLocal()
    try:
        mode = "replace" if args.replace else "append"
        res = import_excel_bytes(content, db, mode=mode)
        print(
            f"Mode={res['mode']}, Cleared={res['cleared_count']}, "
            f"Imported={res['imported_count']} (<18: {res['under18_count']}), "
            f"Total in DB={res['total_in_db']}"
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
