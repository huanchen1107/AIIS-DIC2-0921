# Design Document — Taiwan Weather GIS Dashboard

## 1. System Architecture

The application is structured into four cohesive layers:

1. **Data Acquisition Layer (`app/cwa.py`)**:
   - Communicates with CWA Open Data API endpoint `F-C0032-001`.
   - Utilizes Python's native `truststore` module to integrate with the Windows root certificate store, ensuring seamless TLS/SSL handshakes with Taiwan government domains (`.gov.tw`).
   - Maps each county/city to its geographic center coordinate.

2. **Data Persistence Layer (`app/database.py`)**:
   - SQLite lightweight database (`data/weather.db`).
   - Defines table `weather_forecasts` with composite unique constraint `(location_name, forecast_start, forecast_end)`.
   - Upsert strategy (`ON CONFLICT DO UPDATE`) ensures idempotency and clean updates without duplicate rows.

3. **Backend Service Layer (`app/main.py`)**:
   - Python Flask application serving RESTful endpoints:
     - `GET /api/weather/locations`: distinct locations list.
     - `GET /api/weather`: detailed forecasts with optional `location` filter.
     - `GET /api/weather/summary`: immediate forecast period for all 22 counties.
     - `GET /api/weather/geojson`: lightweight Taiwan GeoJSON polygons.
     - `POST /api/etl/refresh`: triggers live ETL into SQLite.

4. **GIS Frontend Layer (`templates/index.html`, `static/`)**:
   - **Leaflet 1.9.4**: Map rendering with dual tile layers (OpenStreetMap & CartoDB Dark Matter) and layer switcher.
   - **Choropleth GeoJSON**: Polygon rendering dynamically shaded by weather metrics (MaxT, MinT, PoP).
   - **Custom Pulse Markers**: HTML divIcon markers for all 22 Taiwan locations displaying weather emojis and temperature badges.
   - **Chart.js 4.4.2**: 36-hour temperature line trend and precipitation bar visualization.
   - **Encapsulation**: Modular IIFE architecture prevents global variable collisions.
   - **Resilience**: Local vendor bundling under `static/vendor/` avoids reliance on external CDNs.

## 2. Security & Secrets Management
- `CWA_API_KEY` is loaded exclusively from `.env` via `python-dotenv`.
- `.gitignore` strictly ignores `.env` and `*.db` files.
- `.env.example` provides the configuration template.
