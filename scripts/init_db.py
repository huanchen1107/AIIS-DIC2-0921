"""
Script to initialize the SQLite database schema for weather_forecasts.
"""
import os
import sys

# Ensure root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import init_db, get_db_path

def main():
    db_path = get_db_path()
    print(f"[*] Initializing database at: {db_path}")
    init_db(db_path)
    print("[+] Database schema successfully created/verified.")

if __name__ == "__main__":
    main()
