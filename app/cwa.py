"""
CWA Data Acquisition and ETL Module
Extracts raw forecast data from CWA Open Data API,
transforms and normalizes into structured records with geographic coordinates,
and provides ETL execution into SQLite database.
"""
import os
import sys
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
import requests
from dotenv import load_dotenv

# Use truststore for Windows government SSL certificate compatibility
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

# Approximate geographic center coordinates for all 22 Taiwan counties/cities
COUNTY_COORDINATES = {
    "基隆市": (25.1276, 121.7392),
    "臺北市": (25.0375, 121.5637),
    "新北市": (25.0116, 121.4658),
    "桃園市": (24.9936, 121.3010),
    "新竹市": (24.8138, 120.9675),
    "新竹縣": (24.8387, 121.0177),
    "苗栗縣": (24.5602, 120.8214),
    "臺中市": (24.1620, 120.6470),
    "彰化縣": (24.0518, 120.5161),
    "南投縣": (23.9609, 120.9719),
    "雲林縣": (23.7092, 120.4313),
    "嘉義市": (23.4800, 120.4491),
    "嘉義縣": (23.4518, 120.2559),
    "臺南市": (22.9997, 120.2270),
    "高雄市": (22.6273, 120.3014),
    "屏東縣": (22.5519, 120.5487),
    "宜蘭縣": (24.7021, 121.7377),
    "花蓮縣": (23.9871, 121.6016),
    "臺東縣": (22.7583, 121.1444),
    "澎湖縣": (23.5711, 119.5793),
    "金門縣": (24.4492, 118.3766),
    "連江縣": (26.1505, 119.9499)
}

CWA_ENDPOINT = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001"

def fetch_cwa_raw(api_key: Optional[str] = None) -> Dict[str, Any]:
    """Extract: fetch raw JSON from CWA API."""
    key = api_key or os.getenv("CWA_API_KEY")
    if not key:
        raise RuntimeError("CWA_API_KEY is not configured.")

    headers = {
        "Authorization": key,
        "Accept": "application/json"
    }
    response = requests.get(CWA_ENDPOINT, headers=headers, timeout=30)
    response.raise_for_status()
    data = response.json()

    if data.get("success") != "true":
        raise ValueError("CWA API responded with success != true")
    return data

def transform_cwa_records(raw_data: Dict[str, Any], fetch_time: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Transform: parse raw CWA JSON into structured, normalized forecast records.
    Extracts Wx, MinT, MaxT, PoP, and joins with spatial coordinates.
    """
    tz_taiwan = timezone(timedelta(hours=8))
    now_str = fetch_time or datetime.now(tz_taiwan).strftime("%Y-%m-%d %H:%M:%S")

    locations = raw_data.get("records", {}).get("location", [])
    transformed = []

    for loc in locations:
        loc_name = loc.get("locationName", "").strip()
        coords = COUNTY_COORDINATES.get(loc_name, (None, None))

        elements = {elem.get("elementName"): elem.get("time", []) for elem in loc.get("weatherElement", [])}
        wx_times = elements.get("Wx", [])
        mint_times = elements.get("MinT", [])
        maxt_times = elements.get("MaxT", [])
        pop_times = elements.get("PoP", [])

        # Process each forecast period
        for i in range(len(wx_times)):
            wx_item = wx_times[i]
            start_time = wx_item.get("startTime", "")
            end_time = wx_item.get("endTime", "")
            weather_desc = wx_item.get("parameter", {}).get("parameterName", "")

            # MinT
            mint_item = mint_times[i] if i < len(mint_times) else {}
            try:
                min_temp = float(mint_item.get("parameter", {}).get("parameterName", 0.0))
            except (ValueError, TypeError):
                min_temp = None

            # MaxT
            maxt_item = maxt_times[i] if i < len(maxt_times) else {}
            try:
                max_temp = float(maxt_item.get("parameter", {}).get("parameterName", 0.0))
            except (ValueError, TypeError):
                max_temp = None

            # PoP
            pop_item = pop_times[i] if i < len(pop_times) else {}
            pop_str = pop_item.get("parameter", {}).get("parameterName", "0")
            try:
                rain_prob = float(pop_str)
            except (ValueError, TypeError):
                rain_prob = 0.0

            transformed.append({
                "location_name": loc_name,
                "latitude": coords[0],
                "longitude": coords[1],
                "forecast_start": start_time,
                "forecast_end": end_time,
                "weather": weather_desc,
                "min_temp": min_temp,
                "max_temp": max_temp,
                "rain_probability": rain_prob,
                "source": "CWA",
                "fetched_at": now_str
            })

    return transformed

def run_etl(api_key: Optional[str] = None, db_path: Optional[str] = None) -> int:
    """Complete ETL pipeline: Extract -> Transform -> Load into SQLite."""
    from app.database import init_db, upsert_forecasts

    init_db(db_path)
    raw = fetch_cwa_raw(api_key)
    records = transform_cwa_records(raw)
    count = upsert_forecasts(records, db_path)
    return len(records)
