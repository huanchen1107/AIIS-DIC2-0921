"""
Script to execute the CWA -> SQLite ETL pipeline.
Extracts live forecast from CWA, transforms data, and loads into SQLite.
"""
import os
import sys
from dotenv import load_dotenv

# Ensure root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.cwa import run_etl
from app.database import get_db_path, query_all_locations

def main():
    load_dotenv()
    api_key = os.getenv("CWA_API_KEY")
    if not api_key:
        print("[!] ERROR: CWA_API_KEY not found in .env")
        sys.exit(1)

    db_path = get_db_path()
    print(f"[*] Starting ETL pipeline to database: {db_path}")
    count = run_etl(api_key, db_path)
    locations = query_all_locations(db_path)
    print(f"[+] ETL Completed: {count} forecast records upserted across {len(locations)} locations.")

if __name__ == "__main__":
    main()
