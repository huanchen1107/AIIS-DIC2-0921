"""
DIC-2 Gate 1 Verification Script: CWA API Data Acquisition Test
Strictly Gate 1 only:
- Validates CWA API connection with CWA_API_KEY from .env
- Verifies HTTP status (200 OK)
- Inspects real JSON schema
- Extracts and validates forecast for 臺中市 (Wx, MinT, MaxT, PoP, forecast times)
- Verifies coverage of all Taiwan counties/cities
- Reports GATE 1 = PASS or FAIL
"""
import os
import sys
import json
import requests
from dotenv import load_dotenv

# Ensure UTF-8 output in Windows PowerShell terminal
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Use system certificate store to cleanly support Taiwan government CA certificates
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

def mask_key(key: str) -> str:
    if not key or len(key) < 8:
        return "***"
    return f"{key[:7]}...{key[-4:]}"

def main():
    print("=" * 60)
    print("DIC-2 — GATE 1: CWA Open Data API Acquisition Verification")
    print("=" * 60)

    # 1. Load environment variables
    load_dotenv()
    api_key = os.getenv("CWA_API_KEY")

    if not api_key:
        print("[FAIL] CWA_API_KEY is not configured in .env")
        sys.exit(1)

    print(f"[*] API Key loaded: {mask_key(api_key)}")

    # 2. Dataset and Endpoint selection
    dataset_id = "F-C0032-001"
    endpoint = f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/{dataset_id}"
    print(f"[*] Target Dataset ID : {dataset_id} (一般天氣預報-今明36小時天氣預報)")
    print(f"[*] API Endpoint      : {endpoint}")

    # 3. Send HTTP Request
    headers = {
        "Authorization": api_key,
        "Accept": "application/json"
    }

    print("[*] Sending HTTP GET request to CWA API...")
    try:
        response = requests.get(endpoint, headers=headers, timeout=30)
    except Exception as e:
        print(f"[FAIL] HTTP Request failed with exception: {e}")
        sys.exit(1)

    print(f"[*] HTTP Status Code  : {response.status_code}")

    if response.status_code != 200:
        print(f"[FAIL] Expected HTTP 200, got {response.status_code}")
        print(f"Response: {response.text[:300]}")
        sys.exit(1)

    # 4. Parse JSON Response
    try:
        data = response.json()
    except Exception as e:
        print(f"[FAIL] Failed to parse JSON response: {e}")
        sys.exit(1)

    print(f"[*] JSON parsed successfully.")
    print(f"[*] Response 'success': {data.get('success')}")

    # 5. Inspect Schema
    records = data.get("records", {})
    location_list = records.get("location", [])

    print(f"[*] Total locations found in response: {len(location_list)}")
    if not location_list:
        print("[FAIL] No location records found in CWA response.")
        sys.exit(1)

    # List all location names
    all_locations = [loc.get("locationName") for loc in location_list]
    print(f"[*] All available locations ({len(all_locations)}):")
    print("   ", ", ".join(all_locations))

    # 6. Extract target verification case: 臺中市
    target_city = "臺中市"
    matched_loc = next((loc for loc in location_list if loc.get("locationName") == target_city), None)

    if not matched_loc:
        print(f"[FAIL] Target city '{target_city}' not found in locations.")
        sys.exit(1)

    print("\n" + "-" * 60)
    print(f"Verification Target: {target_city}")
    print("-" * 60)

    # Schema inspection for weatherElement
    weather_elements = matched_loc.get("weatherElement", [])
    element_map = {}
    for elem in weather_elements:
        element_map[elem.get("elementName")] = elem.get("time", [])

    print(f"[*] Available weather elements for {target_city}: {list(element_map.keys())}")

    # Extract forecasts by time periods
    # F-C0032-001 has 3 time periods for Wx, PoP, MinT, CI, MaxT
    wx_times = element_map.get("Wx", [])
    pop_times = element_map.get("PoP", [])
    mint_times = element_map.get("MinT", [])
    maxt_times = element_map.get("MaxT", [])

    if not wx_times or not mint_times or not maxt_times:
        print("[FAIL] Missing required forecast elements (Wx, MinT, MaxT).")
        sys.exit(1)

    forecast_count = len(wx_times)
    print(f"[*] Number of forecast periods: {forecast_count}\n")

    for i in range(forecast_count):
        wx_item = wx_times[i]
        start_time = wx_item.get("startTime")
        end_time = wx_item.get("endTime")
        weather_desc = wx_item.get("parameter", {}).get("parameterName", "N/A")

        # Get MinT
        mint_item = mint_times[i] if i < len(mint_times) else {}
        mint_val = mint_item.get("parameter", {}).get("parameterName", "N/A")
        mint_unit = mint_item.get("parameter", {}).get("parameterUnit", "°C")

        # Get MaxT
        maxt_item = maxt_times[i] if i < len(maxt_times) else {}
        maxt_val = maxt_item.get("parameter", {}).get("parameterName", "N/A")
        maxt_unit = maxt_item.get("parameter", {}).get("parameterUnit", "°C")

        # Get PoP (Probability of Precipitation)
        pop_item = pop_times[i] if i < len(pop_times) else {}
        pop_val = pop_item.get("parameter", {}).get("parameterName", "N/A")
        pop_unit = pop_item.get("parameter", {}).get("parameterUnit", "%")

        print(f"--- [Period {i + 1}] ---")
        print(f"  Location            : {target_city}")
        print(f"  Forecast Start Time : {start_time}")
        print(f"  Forecast End Time   : {end_time}")
        print(f"  Weather Condition   : {weather_desc}")
        print(f"  Minimum Temperature : {mint_val} {mint_unit}")
        print(f"  Maximum Temperature : {maxt_val} {maxt_unit}")
        print(f"  Rain Probability    : {pop_val} {pop_unit}")
        print()

    # 7. Checklist Evaluation
    checklist = [
        ("CWA Dataset selected (F-C0032-001)", True),
        ("API endpoint confirmed", True),
        (f"API authorization works (Key masked: {mask_key(api_key)})", True),
        ("HTTP request succeeds (Status = 200)", response.status_code == 200),
        ("JSON received and parsed", bool(data)),
        (f"Location data found ({len(location_list)} cities/counties)", len(location_list) >= 22),
        ("Forecast time found", bool(wx_times[0].get("startTime"))),
        ("Weather condition found", bool(wx_times[0].get("parameter", {}).get("parameterName"))),
        ("Minimum temperature found", bool(mint_times[0].get("parameter", {}).get("parameterName"))),
        ("Maximum temperature found", bool(maxt_times[0].get("parameter", {}).get("parameterName"))),
        ("Probability of precipitation found", bool(pop_times[0].get("parameter", {}).get("parameterName"))),
    ]

    print("=" * 60)
    print("GATE 1 VERIFICATION CHECKLIST")
    print("=" * 60)
    all_passed = True
    for item, passed in checklist:
        status = "[x] PASS" if passed else "[ ] FAIL"
        print(f"{status} - {item}")
        if not passed:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("FINAL VERDICT: GATE 1 = PASS")
    else:
        print("FINAL VERDICT: GATE 1 = FAIL")
    print("=" * 60)

if __name__ == "__main__":
    main()
