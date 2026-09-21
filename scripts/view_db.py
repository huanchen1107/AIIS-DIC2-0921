"""
Interactive CLI viewer for weather.db SQLite database.
Prints summary statistics and formatted tables of weather forecasts.
"""
import os
import sys
import sqlite3

# Ensure UTF-8 output
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def get_db_path():
    # Check root weather.db first, then data/weather.db
    if os.path.exists("weather.db"):
        return "weather.db"
    elif os.path.exists("data/weather.db"):
        return "data/weather.db"
    return "weather.db"

def print_table(headers, rows):
    if not rows:
        print("  (No rows found)")
        return
    
    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(val if val is not None else "")))
            
    # Add padding
    col_widths = [w + 2 for w in col_widths]
    
    # Header format
    header_str = "".join(f"{h:<{col_widths[i]}}" for i, h in enumerate(headers))
    sep_str = "".join("-" * col_widths[i] for i in range(len(headers)))
    print(header_str)
    print(sep_str)
    
    # Rows
    for row in rows:
        row_str = "".join(f"{str(val if val is not None else ''):<{col_widths[i]}}" for i, val in enumerate(row))
        print(row_str)

def main():
    db_file = get_db_path()
    if not os.path.exists(db_file):
        print(f"[!] Database file '{db_file}' not found.")
        sys.exit(1)

    print(f"=== SQLite Database Inspector: {db_file} ===")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # 1. Show Tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [r[0] for r in cursor.fetchall()]
    print(f"[*] Tables in database: {tables}")

    # 2. Total Count & Date Range
    cursor.execute("""
        SELECT COUNT(*), COUNT(DISTINCT location_name), MIN(forecast_start), MAX(forecast_end), MAX(fetched_at)
        FROM weather_forecasts;
    """)
    total_records, distinct_locs, min_start, max_end, fetched = cursor.fetchone()
    print(f"[*] Total Records   : {total_records}")
    print(f"[*] Total Locations : {distinct_locs} counties/cities")
    print(f"[*] Forecast Range  : {min_start} ~ {max_end}")
    print(f"[*] Last Fetched At : {fetched}")
    print()

    # 3. Sample Data Table (Latest Forecast for Major Cities)
    sample_cities = ("臺北市", "新北市", "桃園市", "臺中市", "臺南市", "高雄市", "花蓮縣", "宜蘭縣")
    print(f"--- [即時全台主要縣市預報 (最新一期)] ---")
    
    sql = f"""
    SELECT 
        location_name AS '縣市',
        forecast_start AS '預報起始',
        weather AS '天氣現象',
        min_temp || ' ~ ' || max_temp || '°C' AS '氣溫區間',
        rain_probability || '%' AS '降雨機率',
        latitude AS '緯度',
        longitude AS '經度'
    FROM weather_forecasts
    WHERE location_name IN ({','.join('?' for _ in sample_cities)})
    GROUP BY location_name
    ORDER BY id ASC;
    """
    cursor.execute(sql, sample_cities)
    headers = [d[0] for d in cursor.description]
    rows = cursor.fetchall()
    print_table(headers, rows)
    print()

    # 4. Detail Table for 臺中市 (All 3 Forecast Periods)
    print(f"--- [臺中市 完整未來 36 小時預報 (全時段)] ---")
    sql_taichung = """
    SELECT 
        forecast_start AS '開始時間',
        forecast_end AS '結束時間',
        weather AS '天氣現象',
        min_temp AS '低溫(°C)',
        max_temp AS '高溫(°C)',
        rain_probability AS '降雨(%)'
    FROM weather_forecasts
    WHERE location_name = '臺中市'
    ORDER BY forecast_start ASC;
    """
    cursor.execute(sql_taichung)
    headers_tc = [d[0] for d in cursor.description]
    rows_tc = cursor.fetchall()
    print_table(headers_tc, rows_tc)

    conn.close()

if __name__ == "__main__":
    main()
