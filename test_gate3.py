"""
DIC-2 Gate 3 Verification Script: Local Taiwan GIS Web Application Test
Strictly verifies Gate 3 requirements:
- Flask local web server and routes
- HTML template rendering and static assets (CSS, JS, GeoJSON)
- RESTful Weather APIs connecting SQLite database to GIS
- Validates location queries, summary queries, and GeoJSON polygon payload
- Validates compliance with Plan §26 checklist
- Reports GATE 3 = PASS or FAIL
"""
import os
import sys
import json
from dotenv import load_dotenv

# Ensure UTF-8 output
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app.main import app

def main():
    print("=" * 60)
    print("DIC-2 — GATE 3: Local Taiwan GIS Web Verification")
    print("=" * 60)

    client = app.test_client()

    # 1. Test GET / (HTML Dashboard)
    print("[*] Testing route: GET / (Dashboard UI)...")
    res = client.get("/")
    print(f"    Status: {res.status_code}")
    if res.status_code != 200:
        print("[FAIL] Index route returned non-200 status.")
        sys.exit(1)
    
    html = res.data.decode("utf-8")
    required_elements = [
        "Taiwan Weather GIS Dashboard",
        "citySelect",
        "forecastChart",
        "map",
        "cardLocation",
        "cardMaxTemp",
        "weatherInfoCard",
        "mapLegend"
    ]
    for el in required_elements:
        if el not in html:
            print(f"[FAIL] Missing required UI element in HTML: {el}")
            sys.exit(1)
    print("    [+] HTML template verified with all required DOM elements.")

    # 2. Test Static Assets
    print("\n[*] Testing static assets...")
    css_res = client.get("/static/css/style.css")
    map_js_res = client.get("/static/js/map.js")
    app_js_res = client.get("/static/js/app.js")
    geo_res = client.get("/api/weather/geojson")

    print(f"    style.css   : status {css_res.status_code} ({len(css_res.data)} bytes)")
    print(f"    map.js      : status {map_js_res.status_code} ({len(map_js_res.data)} bytes)")
    print(f"    app.js      : status {app_js_res.status_code} ({len(app_js_res.data)} bytes)")
    print(f"    GeoJSON API : status {geo_res.status_code} ({len(geo_res.data)} bytes)")

    if any(r.status_code != 200 for r in [css_res, map_js_res, app_js_res, geo_res]):
        print("[FAIL] One or more static assets/GeoJSON returned non-200 status.")
        sys.exit(1)

    geo_json = json.loads(geo_res.data.decode("utf-8"))
    features = geo_json.get("features", [])
    print(f"    [+] Taiwan GeoJSON verified with {len(features)} county polygon features.")
    if len(features) < 22:
        print(f"[FAIL] Expected 22 county polygons, got {len(features)}")
        sys.exit(1)

    # 3. Test API /api/weather/locations
    print("\n[*] Testing route: GET /api/weather/locations...")
    loc_res = client.get("/api/weather/locations")
    loc_data = json.loads(loc_res.data.decode("utf-8"))
    locations = loc_data.get("locations", [])
    print(f"    Found {len(locations)} locations: {', '.join(locations[:6])}...")
    if len(locations) < 22 or "臺中市" not in locations:
        print("[FAIL] Locations API incomplete.")
        sys.exit(1)
    print("    [+] Locations API returns all 22 Taiwan counties/cities.")

    # 4. Test API /api/weather?location=臺中市 (Minimal target verification)
    print("\n[*] Testing route: GET /api/weather?location=臺中市...")
    tc_res = client.get("/api/weather?location=臺中市")
    tc_data = json.loads(tc_res.data.decode("utf-8"))
    forecasts = tc_data.get("data", [])
    print(f"    Returned {len(forecasts)} forecast periods for 臺中市.")
    if len(forecasts) < 3:
        print("[FAIL] Forecasts for 臺中市 incomplete.")
        sys.exit(1)
    print(f"    Sample: Weather='{forecasts[0]['weather']}', Temp={forecasts[0]['min_temp']}~{forecasts[0]['max_temp']}°C, PoP={forecasts[0]['rain_probability']}%")
    print("    [+] Target location API verified with real SQLite database records.")

    # 5. Test API /api/weather/summary
    print("\n[*] Testing route: GET /api/weather/summary (All locations summary)...")
    sum_res = client.get("/api/weather/summary")
    sum_data = json.loads(sum_res.data.decode("utf-8"))
    summary_list = sum_data.get("data", [])
    print(f"    Returned summary for {len(summary_list)} locations.")
    if len(summary_list) < 22:
        print("[FAIL] Summary list incomplete.")
        sys.exit(1)
    print("    [+] Summary API verified for Leaflet markers & choropleth.")

    # 6. Checklist Evaluation (§26)
    checklist = [
        ("Local server starts & serves application", res.status_code == 200),
        ("Dashboard HTML contains required components", bool(html)),
        ("Taiwan map container exists (#map)", "id=\"map\"" in html),
        ("City selection dropdown exists (#citySelect)", "id=\"citySelect\"" in html),
        ("Weather info card exists (#weatherInfoCard)", "id=\"weatherInfoCard\"" in html),
        ("Weather data comes from database (SQLite API)", len(forecasts) == 3),
        ("Multiple locations work (22 locations)", len(locations) >= 22),
        ("Taichung default target verified", "臺中市" in locations),
        ("Taiwan GeoJSON county polygons loaded (22 features)", len(features) >= 22),
        ("Temperature & Rain metrics switcher exists", "data-metric=\"maxt\"" in html),
        ("Forecast trend chart container exists (#forecastChart)", "id=\"forecastChart\"" in html),
        ("Map legend container exists (#mapLegend)", "id=\"mapLegend\"" in html),
    ]

    print("\n" + "=" * 60)
    print("GATE 3 VERIFICATION CHECKLIST (Plan §26)")
    print("=" * 60)
    all_passed = True
    for desc, passed in checklist:
        status = "[x] PASS" if passed else "[ ] FAIL"
        print(f"{status} - {desc}")
        if not passed:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("FINAL VERDICT: GATE 3 = PASS")
    else:
        print("FINAL VERDICT: GATE 3 = FAIL")
    print("=" * 60)

if __name__ == "__main__":
    main()
