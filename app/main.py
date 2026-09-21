"""
Taiwan Weather GIS Dashboard - Web Application Backend (Flask)
Connects SQLite database to Leaflet GIS frontend.
Provides RESTful APIs for weather forecasts, GeoJSON, and ETL refresh.
"""
import os
import sys
import json
from flask import Flask, render_template, jsonify, request, send_from_directory
from dotenv import load_dotenv

# Ensure root directory is in sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app.database import (
    get_db_path,
    init_db,
    query_forecasts_by_location,
    query_all_locations,
    query_latest_summary,
    get_connection
)
from app.cwa import run_etl

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

# Initialize database schema on startup
load_dotenv(os.path.join(BASE_DIR, ".env"))
db_path = get_db_path()
init_db(db_path)

@app.route("/")
def index():
    """Renders the Taiwan Weather GIS Dashboard."""
    return render_template("index.html")

@app.route("/api/weather/locations", methods=["GET"])
def api_locations():
    """Returns list of all available locations."""
    try:
        locations = query_all_locations(db_path)
        return jsonify({
            "status": "success",
            "count": len(locations),
            "locations": locations
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

@app.route("/api/weather", methods=["GET"])
def api_weather():
    """
    Returns weather forecasts.
    Query parameters:
    - location: specific county name (e.g. 臺中市)
    """
    location = request.args.get("location")
    try:
        if location:
            records = query_forecasts_by_location(location, db_path)
            if not records:
                return jsonify({
                    "status": "not_found",
                    "message": f"No weather data available for location: {location}"
                }), 404
            return jsonify({
                "status": "success",
                "location": location,
                "count": len(records),
                "data": records
            })
        else:
            # Query all records
            sql = """
            SELECT id, location_name, latitude, longitude, forecast_start, forecast_end,
                   weather, min_temp, max_temp, rain_probability, source, fetched_at
            FROM weather_forecasts
            ORDER BY location_name ASC, forecast_start ASC;
            """
            with get_connection(db_path) as conn:
                rows = conn.cursor().execute(sql).fetchall()
                records = [dict(row) for row in rows]
            return jsonify({
                "status": "success",
                "count": len(records),
                "data": records
            })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

@app.route("/api/weather/summary", methods=["GET"])
def api_weather_summary():
    """Returns the most immediate forecast period for each location."""
    try:
        records = query_latest_summary(db_path)
        return jsonify({
            "status": "success",
            "count": len(records),
            "data": records
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Database error: {str(e)}"}), 500

@app.route("/api/weather/geojson", methods=["GET"])
def api_geojson():
    """Serves the Taiwan county GeoJSON boundaries."""
    geojson_path = os.path.join(BASE_DIR, "static", "data", "taiwan.geojson")
    if not os.path.exists(geojson_path):
        return jsonify({"status": "error", "message": "GeoJSON not found"}), 404
    with open(geojson_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data)

@app.route("/api/etl/refresh", methods=["POST"])
def api_etl_refresh():
    """Triggers an ETL refresh from CWA Open Data API into SQLite."""
    api_key = os.getenv("CWA_API_KEY")
    if not api_key:
        return jsonify({
            "status": "error",
            "message": "CWA_API_KEY is not configured in .env"
        }), 400
    try:
        count = run_etl(api_key, db_path)
        return jsonify({
            "status": "success",
            "message": f"Successfully updated {count} forecast records from CWA into SQLite database."
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"ETL refresh failed: {str(e)}"
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[*] Starting Taiwan Weather GIS Server on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
