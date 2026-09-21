"""
Database Module for Taiwan Weather GIS Dashboard
Handles SQLite connection, schema initialization, upsert ETL, and queries.
"""
import os
import sqlite3
from typing import List, Dict, Any, Optional

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "weather.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS weather_forecasts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location_name TEXT NOT NULL,
    latitude REAL,
    longitude REAL,
    forecast_start TEXT NOT NULL,
    forecast_end TEXT NOT NULL,
    weather TEXT,
    min_temp REAL,
    max_temp REAL,
    rain_probability REAL,
    source TEXT DEFAULT 'CWA',
    fetched_at TEXT NOT NULL,
    UNIQUE(location_name, forecast_start, forecast_end)
);

CREATE INDEX IF NOT EXISTS idx_forecast_location ON weather_forecasts(location_name);
CREATE INDEX IF NOT EXISTS idx_forecast_start ON weather_forecasts(forecast_start);
"""

def get_db_path(custom_path: Optional[str] = None) -> str:
    path = custom_path or DEFAULT_DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    path = get_db_path(db_path)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: Optional[str] = None) -> None:
    """Creates the weather_forecasts table and indexes if they do not exist."""
    path = get_db_path(db_path)
    with get_connection(path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()

def upsert_forecasts(records: List[Dict[str, Any]], db_path: Optional[str] = None) -> int:
    """
    Inserts or updates weather forecast records using defined duplicate strategy:
    ON CONFLICT(location_name, forecast_start, forecast_end) DO UPDATE.
    """
    if not records:
        return 0

    sql = """
    INSERT INTO weather_forecasts (
        location_name, latitude, longitude, forecast_start, forecast_end,
        weather, min_temp, max_temp, rain_probability, source, fetched_at
    ) VALUES (
        :location_name, :latitude, :longitude, :forecast_start, :forecast_end,
        :weather, :min_temp, :max_temp, :rain_probability, :source, :fetched_at
    )
    ON CONFLICT(location_name, forecast_start, forecast_end) DO UPDATE SET
        latitude = excluded.latitude,
        longitude = excluded.longitude,
        weather = excluded.weather,
        min_temp = excluded.min_temp,
        max_temp = excluded.max_temp,
        rain_probability = excluded.rain_probability,
        source = excluded.source,
        fetched_at = excluded.fetched_at;
    """
    path = get_db_path(db_path)
    with get_connection(path) as conn:
        cursor = conn.cursor()
        cursor.executemany(sql, records)
        conn.commit()
        return cursor.rowcount

def query_forecasts_by_location(location_name: str, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """Query weather forecast records for a specific location."""
    sql = """
    SELECT id, location_name, latitude, longitude, forecast_start, forecast_end,
           weather, min_temp, max_temp, rain_probability, source, fetched_at
    FROM weather_forecasts
    WHERE location_name = ?
    ORDER BY forecast_start ASC;
    """
    path = get_db_path(db_path)
    with get_connection(path) as conn:
        cursor = conn.cursor()
        rows = cursor.execute(sql, (location_name,)).fetchall()
        return [dict(row) for row in rows]

def query_all_locations(db_path: Optional[str] = None) -> List[str]:
    """Get distinct list of all location names in the database."""
    sql = "SELECT DISTINCT location_name FROM weather_forecasts ORDER BY location_name ASC;"
    path = get_db_path(db_path)
    with get_connection(path) as conn:
        cursor = conn.cursor()
        rows = cursor.execute(sql).fetchall()
        return [row["location_name"] for row in rows]

def query_latest_summary(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """Query the most immediate forecast period for all locations."""
    sql = """
    SELECT w1.*
    FROM weather_forecasts w1
    INNER JOIN (
        SELECT location_name, MIN(forecast_start) as min_start
        FROM weather_forecasts
        GROUP BY location_name
    ) w2 ON w1.location_name = w2.location_name AND w1.forecast_start = w2.min_start
    ORDER BY w1.location_name ASC;
    """
    path = get_db_path(db_path)
    with get_connection(path) as conn:
        cursor = conn.cursor()
        rows = cursor.execute(sql).fetchall()
        return [dict(row) for row in rows]
